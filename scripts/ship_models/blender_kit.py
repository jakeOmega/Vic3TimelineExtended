"""Shared Blender-side helpers for the mod's ship models (issue #2228).

Runs inside Blender (``blender -b -P blender_build.py -- ...``), never under the repo's
own Python. Geometry is built straight into a bmesh from a few measurements, so a model
is a short Python function rather than a .blend file someone has to keep in sync.

Axes: Blender's, which io_pdx_mesh converts on export. x is the beam (+x is port, as
vanilla's ``*_l_*`` locators are), y is the length with the bow at -y, z is up, and the
waterline is z = 0.

Texture work is done by baking: every face carries one of the CATEGORIES below, the
category gives a color, a roughness and two masks, and Cycles bakes them (plus ambient
occlusion) into one shared atlas. ``bake_to_dds.py`` then packs the PNGs into the four
DDS files Victoria 3's ``pdxmesh.shader`` reads.
"""

from __future__ import annotations

import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector


def srgb(r, g, b):
    """0-255 sRGB to linear floats, for emission colors that bake back to the same sRGB."""
    def lin(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b))


# name: color (sRGB 0-255), roughness, specular, metalness, country-color mask, night glow,
# grime (how far the position noise darkens and lightens the paint). Colors sit a little darker
# than real haze gray so the ship matches vanilla's palette under the game's lighting.
CATEGORIES = {
    "hull":   dict(color=(92, 96, 100),   rough=0.62, spec=0.33, metal=0.0, country=0.0, glow=0.0, grime=0.16),
    "deck":   dict(color=(54, 56, 58),    rough=0.88, spec=0.22, metal=0.0, country=0.0, glow=0.0, grime=0.18),
    "wall":   dict(color=(100, 104, 108), rough=0.60, spec=0.33, metal=0.0, country=0.0, glow=0.0, grime=0.12),
    "roof":   dict(color=(66, 68, 71),    rough=0.85, spec=0.25, metal=0.0, country=0.0, glow=0.0, grime=0.16),
    "vls":    dict(color=(52, 54, 56),    rough=0.80, spec=0.25, metal=0.0, country=0.0, glow=0.0, grime=0.12),
    "hatch":  dict(color=(88, 91, 94),    rough=0.65, spec=0.33, metal=0.0, country=0.0, glow=0.0, grime=0.10),
    "panel":  dict(color=(72, 78, 85),    rough=0.50, spec=0.36, metal=0.0, country=0.0, glow=0.0, grime=0.06),
    "dark":   dict(color=(24, 24, 25),    rough=0.92, spec=0.10, metal=0.0, country=0.0, glow=0.0, grime=0.10),
    "glass":  dict(color=(20, 28, 36),    rough=0.12, spec=0.60, metal=0.0, country=0.0, glow=0.9, grime=0.0),
    "mast":   dict(color=(112, 116, 119), rough=0.60, spec=0.33, metal=0.0, country=0.0, glow=0.0, grime=0.08),
    "mark":   dict(color=(215, 215, 215), rough=0.55, spec=0.33, metal=0.0, country=1.0, glow=0.0, grime=0.0),
    "white":  dict(color=(196, 196, 191), rough=0.55, spec=0.33, metal=0.0, country=0.0, glow=0.0, grime=0.06),
    "door":   dict(color=(82, 86, 89),    rough=0.62, spec=0.33, metal=0.0, country=0.0, glow=0.0, grime=0.10),
    "gun":    dict(color=(104, 108, 112), rough=0.55, spec=0.36, metal=0.0, country=0.0, glow=0.0, grime=0.10),
    "barrel": dict(color=(78, 81, 84),    rough=0.45, spec=0.40, metal=0.3, country=0.0, glow=0.0, grime=0.06),
    "rail":   dict(color=(150, 154, 157), rough=0.55, spec=0.33, metal=0.0, country=0.0, glow=0.0, grime=0.0),
    "orange": dict(color=(196, 92, 34),   rough=0.60, spec=0.30, metal=0.0, country=0.0, glow=0.0, grime=0.08),
}
CATEGORY_NAMES = list(CATEGORIES)


def cat(name: str) -> int:
    return CATEGORY_NAMES.index(name)


# --------------------------------------------------------------------------------------
# Geometry
# --------------------------------------------------------------------------------------

def newell_normal(points):
    n = Vector((0.0, 0.0, 0.0))
    for i, a in enumerate(points):
        b = points[(i + 1) % len(points)]
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n


def inset_polygon(plan, d):
    """Offset a convex CCW polygon inward by distance d (miter joins)."""
    n = len(plan)
    out = []
    for i in range(n):
        p_prev, p, p_next = Vector(plan[i - 1]), Vector(plan[i]), Vector(plan[(i + 1) % n])
        e1 = (p - p_prev).normalized()
        e2 = (p_next - p).normalized()
        n1 = Vector((-e1.y, e1.x))
        n2 = Vector((-e2.y, e2.x))
        m = n1 + n2
        denom = 1.0 + n1.dot(n2)
        out.append(tuple(p + m * (d / denom)) if denom > 1e-6 else tuple(p + n1 * d))
    return out


class Builder:
    """Accumulates faces into one bmesh; each face carries a category and a smooth flag."""

    def __init__(self):
        self.bm = bmesh.new()
        self.detail_layer = self.bm.faces.layers.int.new("te_detail")
        self.detail = False  # while True, new faces are marked as small detail (see unwrap_atlas)

    def vert(self, co):
        return self.bm.verts.new(Vector(co))

    def face(self, verts, category, smooth=False, want=None):
        """Add a face; if `want` is given, wind it so its normal points that way."""
        if want is not None:
            n = newell_normal([v.co for v in verts])
            if n.dot(Vector(want)) < 0:
                verts = list(reversed(verts))
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = cat(category)
        f.smooth = smooth
        if self.detail:
            f[self.detail_layer] = 1
        return f

    # -- primitives -----------------------------------------------------------------

    def prism(self, plan, z0, z1, category, top_category=None, inset=0.0, shift=(0.0, 0.0),
              side_categories=None, top=True, bottom=False):
        """Extrude a CCW plan polygon from z0 to z1. The top ring is inset (sloped walls)
        and shifted (raked). Returns the top ring as (x, y, z) tuples."""
        top_plan = inset_polygon(plan, inset) if inset else list(plan)
        top_plan = [(x + shift[0], y + shift[1]) for x, y in top_plan]
        lo = [self.vert((x, y, z0)) for x, y in plan]
        hi = [self.vert((x, y, z1)) for x, y in top_plan]
        n = len(plan)
        for i in range(n):
            j = (i + 1) % n
            side = side_categories[i] if side_categories else category
            self.face([lo[i], lo[j], hi[j], hi[i]], side)
        if top:
            self.face(hi, top_category or category, want=(0, 0, 1))
        if bottom:
            self.face(lo, category, want=(0, 0, -1))
        return [(v.co.x, v.co.y, v.co.z) for v in hi]

    def stacked_prism(self, plan, bands, slope=0.0, rake=0.0, top_category="roof"):
        """A wall built in horizontal bands, e.g. wall / window strip / wall.

        bands: [(z0, z1, category or {side index: category, 'default': category}), ...]
        slope: inward inset per unit of height; rake: aft (+y) shift per unit of height.
        """
        z_base = bands[0][0]
        for k, (z0, z1, spec) in enumerate(bands):
            lo_plan = inset_polygon(plan, slope * (z0 - z_base)) if slope else list(plan)
            lo_plan = [(x, y + rake * (z0 - z_base)) for x, y in lo_plan]
            if isinstance(spec, dict):
                sides = [spec.get(i, spec["default"]) for i in range(len(plan))]
                cat0 = spec["default"]
            else:
                sides, cat0 = None, spec
            last = k == len(bands) - 1
            self.prism(lo_plan, z0, z1, cat0, top_category=top_category,
                       inset=slope * (z1 - z0), shift=(0.0, rake * (z1 - z0)),
                       side_categories=sides, top=last)

    def box(self, x0, x1, y0, y1, z0, z1, category, top_category=None, inset=0.0, bottom=False):
        plan = [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]
        return self.prism(plan, z0, z1, category, top_category=top_category, inset=inset, bottom=bottom)

    def cylinder(self, start, end, r0, r1, segments, category, cap_category=None,
                 caps=(True, True), smooth=True):
        """A (truncated) cone from `start` to `end`."""
        a, b = Vector(start), Vector(end)
        axis = (b - a).normalized()
        helper = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
        u = axis.cross(helper).normalized()
        v = axis.cross(u).normalized()
        ring_a, ring_b = [], []
        for i in range(segments):
            ang = 2 * math.pi * i / segments
            d = u * math.cos(ang) + v * math.sin(ang)
            ring_a.append(self.vert(a + d * r0))
            ring_b.append(self.vert(b + d * r1))
        for i in range(segments):
            j = (i + 1) % segments
            mid = (ring_a[i].co + ring_a[j].co + ring_b[i].co + ring_b[j].co) / 4
            self.face([ring_a[i], ring_a[j], ring_b[j], ring_b[i]], category, smooth=smooth,
                      want=mid - (a + b) / 2 - axis * axis.dot(mid - (a + b) / 2))
        if caps[0] and r0 > 0:
            self.face(ring_a, cap_category or category, want=-axis)
        if caps[1] and r1 > 0:
            self.face(ring_b, cap_category or category, want=axis)

    def dome(self, centre, radius, height, segments, rings, category):
        """An upward half-dome (radome) sitting on z = centre.z."""
        c = Vector(centre)
        prev = None
        for k in range(rings + 1):
            phi = (math.pi / 2) * k / rings
            r = radius * math.cos(phi)
            z = c.z + height * math.sin(phi)
            if k == rings:
                apex = self.vert((c.x, c.y, z))
                for i in range(segments):
                    j = (i + 1) % segments
                    self.face([prev[i], prev[j], apex], category, smooth=True,
                              want=(prev[i].co + prev[j].co) / 2 - c)
                break
            ring = [self.vert((c.x + r * math.cos(2 * math.pi * i / segments),
                               c.y + r * math.sin(2 * math.pi * i / segments), z))
                    for i in range(segments)]
            if prev is not None:
                for i in range(segments):
                    j = (i + 1) % segments
                    self.face([prev[i], prev[j], ring[j], ring[i]], category, smooth=True,
                              want=(prev[i].co + ring[j].co) / 2 - c)
            prev = ring

    def plate(self, centre, axis_u, axis_v, outline, thickness, category, rim_category=None):
        """A flat plate: `outline` is a CCW polygon in (u, v) plate coordinates; the plate's
        face looks along u x v and stands `thickness` proud of `centre`."""
        c, au, av = Vector(centre), Vector(axis_u).normalized(), Vector(axis_v).normalized()
        nrm = au.cross(av).normalized()
        back = [self.vert(c + au * u + av * v) for u, v in outline]
        front = [self.vert(c + au * u + av * v + nrm * thickness) for u, v in outline]
        self.face(front, category, want=nrm)
        n = len(outline)
        for i in range(n):
            j = (i + 1) % n
            mid = (front[i].co + front[j].co) / 2 - (c + nrm * thickness)
            self.face([back[i], back[j], front[j], front[i]], rim_category or category, want=mid)

    def beam(self, start, end, thickness, category):
        """A thin square tube from start to end (rails, stanchions, davits, antennas)."""
        self.cylinder(start, end, thickness / 2, thickness / 2, 4, category, caps=(False, False), smooth=False)

    def railing(self, path, height=0.05, spacing=0.09, thickness=0.006, rails=(0.5, 1.0), category="rail"):
        """Stanchions every `spacing` along a polyline of deck points, joined by rails at the
        given fractions of `height`. Marked as detail."""
        pts = resample([Vector(p) for p in path], spacing)
        old, self.detail = self.detail, True
        up = Vector((0, 0, height))
        for p in pts:
            self.beam(p - Vector((0, 0, 0.01)), p + up, thickness, category)
        for a, c in zip(pts, pts[1:]):
            for f in rails:
                self.beam(a + up * f, c + up * f, thickness * 0.8, category)
        self.detail = old

    def finish(self, name, merge=1e-5):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge)
        bmesh.ops.dissolve_degenerate(bm, dist=merge, edges=bm.edges)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        for c in CATEGORY_NAMES:
            mesh.materials.append(category_material(c))
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        return obj


def resample(points, spacing):
    """Points every `spacing` along a polyline, both ends included."""
    out = [points[0]]
    carry = 0.0
    for a, b in zip(points, points[1:]):
        seg = (b - a).length
        d = spacing - carry
        while d <= seg:
            out.append(a + (b - a) * (d / seg))
            d += spacing
        carry = seg - (d - spacing)
    if (out[-1] - points[-1]).length > spacing * 0.3:
        out.append(points[-1])
    return out


class Surface:
    """Ray casts against a built object (the hull), to put plates and lettering on it."""

    def __init__(self, obj):
        from mathutils.bvhtree import BVHTree
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        self.tree = BVHTree.FromBMesh(bm)
        bm.free()

    def side_point(self, side, y, z):
        """(location, normal) of the hull side at (y, z); side +1 is port (+x), -1 starboard."""
        hit = self.tree.ray_cast(Vector((side * 3.0, y, z)), Vector((-side, 0.0, 0.0)), 10.0)
        if hit[0] is None:
            return None, None
        return hit[0], hit[1]


def text_on_hull(b, surface, text, side, y_centre, z_centre, size, category, offset=0.004):
    """Lettering on a hull side, each vertex projected onto the hull. Reads left to right
    from outside the ship."""
    curve = bpy.data.curves.new("te_text", "FONT")
    curve.body = text
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    tmp = bpy.data.objects.new("te_text", curve)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    mesh = tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    right = side  # seen from port (+x) the viewer's right is +y (aft); from starboard, -y
    verts = []
    for v in mesh.vertices:
        loc, nrm = surface.side_point(side, y_centre + right * v.co.x, z_centre + v.co.y)
        verts.append(None if loc is None else b.vert(loc + nrm * offset))
    old, b.detail = b.detail, True
    for poly in mesh.polygons:
        vs = [verts[i] for i in poly.vertices]
        if None not in vs:
            b.face(vs, category, want=(side, 0, 0))
    b.detail = old
    tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(curve)


def octagon(radius):
    return [(radius * math.cos(math.pi / 8 + i * math.pi / 4),
             radius * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]


def locator(name, co, yaw_deg=0.0, parent=None):
    """A locator at co, turned yaw_deg about the vertical: 0 faces the bow (-y), 90 port,
    180 aft, as vanilla turns its aft and wing guns' locators. An attachment rests along
    its locator, and its fire_angle counts from there (vanilla's aft guns fire at -90)."""
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = "PLAIN_AXES"
    obj.empty_display_size = 0.1
    obj.location = Vector(co)
    obj.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    bpy.context.scene.collection.objects.link(obj)
    return obj


# --------------------------------------------------------------------------------------
# Materials and baking
# --------------------------------------------------------------------------------------

_MATERIALS: dict[str, bpy.types.Material] = {}


def category_material(name):
    """One material per category; its node tree is rewired for each bake pass."""
    if name not in _MATERIALS:
        mat = bpy.data.materials.new("cat_" + name)
        _MATERIALS[name] = mat
    return _MATERIALS[name]


def _rewire(mat, pass_name, category, image, procedural):
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    spec = CATEGORIES[category]
    if pass_name == "ao":
        shader = nt.nodes.new("ShaderNodeBsdfDiffuse")
        nt.links.new(shader.outputs[0], out.inputs["Surface"])
    else:
        emit = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(emit.outputs[0], out.inputs["Surface"])
        if pass_name == "albedo":
            color = (*srgb(*spec["color"]), 1.0)
        elif pass_name == "props":
            color = (spec["rough"], spec["spec"], spec["metal"], 1.0)
        else:  # masks
            color = (spec["country"], spec["glow"], 0.0, 1.0)
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = color
        socket = rgb.outputs[0]
        if pass_name == "albedo" and spec["grime"]:
            socket = _grime(nt, socket, spec["grime"])
        if procedural and (category, pass_name) in procedural:
            socket = procedural[(category, pass_name)](nt, socket)
        nt.links.new(socket, emit.inputs["Color"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    nt.nodes.active = tex
    tex.select = True


def _grime(nt, color, amount):
    """Multiply a color by large, faint blotches plus vertical streaks, from position noise."""
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    blotch = nt.nodes.new("ShaderNodeTexNoise")
    blotch.inputs["Scale"].default_value = 2.5
    blotch.inputs["Detail"].default_value = 3.0
    nt.links.new(geo.outputs["Position"], blotch.inputs["Vector"])
    stretch = nt.nodes.new("ShaderNodeVectorMath")  # streaks: fine across, long downwards
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (14.0, 14.0, 0.8)
    nt.links.new(geo.outputs["Position"], stretch.inputs[0])
    streak = nt.nodes.new("ShaderNodeTexNoise")
    streak.inputs["Scale"].default_value = 3.0
    nt.links.new(stretch.outputs[0], streak.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"  # blotch * 0.6 + streak * 0.4 ... built in two steps
    nt.links.new(blotch.outputs["Fac"], mix.inputs[0])
    mix.inputs[1].default_value = 0.6
    s2 = nt.nodes.new("ShaderNodeMath")
    s2.operation = "MULTIPLY"
    nt.links.new(streak.outputs["Fac"], s2.inputs[0])
    s2.inputs[1].default_value = 0.4
    nt.links.new(s2.outputs[0], mix.inputs[2])
    # factor = 1 + (noise - 0.5) * 2 * amount
    f = nt.nodes.new("ShaderNodeMath")
    f.operation = "MULTIPLY_ADD"
    nt.links.new(mix.outputs[0], f.inputs[0])
    f.inputs[1].default_value = 2 * amount
    f.inputs[2].default_value = 1 - amount
    out = nt.nodes.new("ShaderNodeVectorMath")
    out.operation = "SCALE"
    nt.links.new(color, out.inputs[0])
    nt.links.new(f.outputs[0], out.inputs["Scale"])
    return out.outputs[0]


# The gap pack_islands leaves between UV islands, as a share of the atlas side (unwrap_atlas).
PACK_MARGIN = 0.004


def bake(objects, pass_name, image, procedural=None, samples=1, margin=16):
    """Bake one pass of every object into image, then pad round all their texels at once.

    Blender bakes the selected objects one after another and pads each object's islands over
    every texel that object does not own, so a margin wider than the gap the packer leaves
    between islands (PACK_MARGIN: 2 px at 512, 8 at 2048) lets a later object's padding paint
    over the islands of the objects baked before it: the submarine's orange drones smeared
    over its fittings, and the aircraft atlas came out mostly padding. So Blender bakes with
    no margin onto a cleared image whose empty texels keep alpha 0, and the margin is grown
    here, `margin` px out from every object's texels together."""
    import numpy as np
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.render.bake.margin = 0
    used = set()
    for o in objects:
        for slot in o.material_slots:
            if slot.material and slot.material.name.startswith("cat_"):
                used.add(slot.material.name[4:])
    for c in used:
        _rewire(category_material(c), pass_name, c, image, procedural)
    w, h = image.size
    image.pixels.foreach_set(np.zeros(w * h * 4, dtype=np.float32))
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.bake(type="AO" if pass_name == "ao" else "EMIT", margin=0, use_clear=False)
    px = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    known = px[..., 3] > 0.5
    share = float(known.mean())
    print("BUILD baked texels", pass_name, round(share, 3))
    if not 0.02 < share < 0.98:
        raise RuntimeError(f"the {pass_name} bake marked {share:.3f} of the atlas as baked: "
                           "it no longer writes alpha, so the margin can't be grown")
    rgb = px[..., :3]
    for _ in range(margin):
        kp = np.pad(known, 1)
        rp = np.pad(rgb, ((1, 1), (1, 1), (0, 0)))
        acc = np.zeros_like(rgb)
        cnt = np.zeros((h, w), dtype=np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy or dx:
                    k = kp[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
                    acc += rp[1 + dy:1 + dy + h, 1 + dx:1 + dx + w] * k[..., None]
                    cnt += k
        grow = ~known & (cnt > 0)
        if not grow.any():
            break
        rgb[grow] = acc[grow] / cnt[grow][:, None]
        known |= grow
    px[..., 3] = 1.0
    image.pixels.foreach_set(px.ravel())


def new_image(name, size, data):
    img = bpy.data.images.new(name, size, size, alpha=False)
    img.colorspace_settings.name = "Non-Color" if data else "sRGB"
    return img


def save_png(image, path):
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()


# --------------------------------------------------------------------------------------
# UVs
# --------------------------------------------------------------------------------------

def unwrap_atlas(objects, density=None, margin=PACK_MARGIN, angle=50.0, detail_scale=0.15):
    """Smart-project every object into one shared UV layout (layer 0), equalise texel
    density, scale each object's islands by density[name] (default 1) and each detail
    face (Builder.detail) by detail_scale about its own centre, then pack."""
    density = density or {}
    for o in objects:
        if not o.data.uv_layers:
            o.data.uv_layers.new(name="map1")
        o.data.uv_layers.active_index = 0
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.0,
                             area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    for o in objects:
        f = density.get(o.name, 1.0)
        bm = bmesh.from_edit_mesh(o.data)
        uv = bm.loops.layers.uv[0]
        detail = bm.faces.layers.int.get("te_detail")
        for face in bm.faces:
            for loop in face.loops:
                loop[uv].uv *= f
            if detail is not None and face[detail]:
                centre = sum((loop[uv].uv for loop in face.loops), Vector((0, 0))) / len(face.loops)
                for loop in face.loops:
                    loop[uv].uv = centre + (loop[uv].uv - centre) * detail_scale
        bmesh.update_edit_mesh(o.data)
    bpy.ops.uv.pack_islands(rotate=True, margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")


# --------------------------------------------------------------------------------------
# Export
# --------------------------------------------------------------------------------------

def pdx_material(name, shader="standard"):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat["shader"] = shader  # io_pdx_mesh's PDX_SHADER key: marks the mesh for export
    return mat


def make_exportable(obj, mesh_name, material_name, shader="standard"):
    """Collapse the bake categories to one PDX material and name the mesh data the way
    the .asset's meshsettings will (``LOD_Group|LOD_0|<x>_0``)."""
    bm = bmesh.new()  # the exporter's tangent pass takes tris and quads only
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="EAR_CLIP")
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.materials.clear()
    obj.data.materials.append(pdx_material(material_name, shader))
    obj.data.polygons.foreach_set("material_index", [0] * len(obj.data.polygons))
    obj.data.name = mesh_name


def export(path, objects, locators, bie, lodperc=None):
    """Write the selected objects and locators to a .mesh. lodperc: the screen-size percentages
    (of the bounding sphere) below which LOD 1, 2 ... take over, as vanilla's meshes carry."""
    if lodperc:
        bpy.context.scene["pdx_lodperc"] = list(lodperc)
    elif "pdx_lodperc" in bpy.context.scene:
        del bpy.context.scene["pdx_lodperc"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in list(objects) + list(locators):
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bie.export_meshfile(path, exp_mesh=True, exp_skel=False, exp_locs=bool(locators), exp_selected=True)
    print("KIT exported", path, os.path.getsize(path), "bytes")


def lod_copy(obj, name, drop_detail=True):
    """A copy of a finished object, UVs and materials shared, without its detail faces."""
    copy = obj.copy()
    copy.data = obj.data.copy()
    copy.data.name = name
    copy.name = name
    bpy.context.scene.collection.objects.link(copy)
    if drop_detail:
        bm = bmesh.new()
        bm.from_mesh(copy.data)
        layer = bm.faces.layers.int.get("te_detail")
        if layer is not None:
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[layer]], context="FACES")
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(copy.data)
        bm.free()
    return copy


def tri_count(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def to_matrix(co, yaw_deg=0.0):
    return Matrix.Translation(Vector(co)) @ Matrix.Rotation(math.radians(yaw_deg), 4, "Z")
