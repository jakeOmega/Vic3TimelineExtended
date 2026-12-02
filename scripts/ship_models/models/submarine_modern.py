"""Modern nuclear attack submarine (issue #2228): a Virginia or Seawolf class boat.

Drawn at the length of vanilla's submarine (6.20 units) so its foam, damage decals and
effects, which the fleet entity block reuses, still fit: about 18.5 m to the unit for a
115 m boat. A body of revolution 0.60 across (a little fuller than a Virginia's 10.4 m, as
vanilla's hull is fuller still), with a rounded bow, a long parallel middle body and a
tapering stern that ends in a pump-jet shroud; a tall faired sail with a fillet at its
foot and fairwater planes; cruciform stern surfaces, the horizontal pair with end plates;
masts raised on the sail. It floats as vanilla's surfaced submarine does: the hull's top
stands 0.12 above the water (vanilla's deck stands 0.105 to 0.134), so only the casing,
the sail and the upper rudder show.

Anechoic black: the ``procedural`` paints the hull and the sail a near-black gray in a
patchwork of anechoic tiles, with draft marks, missile and escape hatches and the safety
track painted rather than modelled. A country-colored band rings the top of the sail.

Three ship types share the model and differ by static fittings from
``submarine_fittings`` (``te_submarine_fittings``) on three locators: the nuclear
submarine stays clean; the stealth attack submarine takes a faceted low-observable sail
fairing and a dry-deck shelter; the autonomous swarm submarine a drone hangar module, a
pair of UUV pods and a datalink mast. The torpedo stays vanilla's meshless
``submarine_gun_torpedo_single_01_entity`` on root.
"""

from __future__ import annotations

import math

NAME = "te_submarine_modern"
# Below this share of the screen (vanilla's submarine switches its first LOD at 16) the base
# drops its detail faces; the asset's lod_percentages must say the same.
LOD_PERCENT = [16.0]
HULL_UV_DENSITY = 0.8

R = 0.30            # hull radius
ZC = -0.18          # hull axis: the top stands 0.12 above the water
Y_BOW = -3.10       # bow tip
Y_MID0 = -2.30      # bow ends, parallel middle body begins
Y_MID1 = 0.85       # stern taper begins
Y_HUB = 2.80        # taper ends at the pump-jet hub
Y_END = 3.10        # hub tip
R_HUB = 0.075

# sail: leading and trailing edge at the deck, and its top
SAIL_TOP = 0.62

# Locators on the base mesh, (x, y, z) or (x, y, z, yaw degrees). root carries the hull
# (armor slot) and vanilla's meshless torpedo entity (guns slot); the fit_* locators carry
# the static fittings that tell the three ship types apart.
LOCATORS = {
    "root": (0.0, 0.0, 0.0),
    "fit_sail": (0.0, -1.37, 0.0),
    "fit_deck_aft": (0.0, -0.50, R + ZC),
    "fit_deck_fore": (0.0, -2.08, R + ZC),
}
# The nuclear submarine mounts nothing; the shared base is baked without fittings, so no
# variant's fitting shades the others' deck.
MOUNTS: dict = {}
# One per ship type that shares the model (build_ship_model.py --preview renders each).
VARIANTS = {
    "stealth_attack": {"fit_sail": "te_submarine_lo_sail", "fit_deck_aft": "te_submarine_dry_deck"},
    "autonomous_swarm": {"fit_sail": "te_submarine_datalink_mast", "fit_deck_aft": "te_submarine_drone_hangar",
                         "fit_deck_fore": "te_submarine_uuv_pods"},
}


# --- hull lines ---------------------------------------------------------------------------

def radius(y):
    """The hull's radius at y: an elliptical bow, a parallel middle, a tapering stern and the
    pump-jet hub's cone."""
    if y <= Y_MID0:
        s = min(1.0, (Y_MID0 - y) / (Y_MID0 - Y_BOW))
        return R * max(0.0, 1.0 - s ** 2.1) ** (1 / 2.1)
    if y <= Y_MID1:
        return R
    if y <= Y_HUB:
        s = (y - Y_MID1) / (Y_HUB - Y_MID1)
        return R_HUB + (R - R_HUB) * (1.0 - s * s)
    s = min(1.0, (y - Y_HUB) / (Y_END - Y_HUB))
    return R_HUB * (1.0 - s ** 1.6) ** 0.6


def top_z(y, x=0.0):
    """Height of the hull's surface above (x, y), or the axis height where x is outside it."""
    r = radius(y)
    return ZC + math.sqrt(max(0.0, r * r - x * x))


def ring_angles(n_half=10, power=1.35):
    """Angles round the hull from the top (0) over port (+x) to the bottom and back over
    starboard: dense near the top, which shows above the water, sparse below."""
    half = [math.pi * (k / n_half) ** power for k in range(n_half + 1)]
    return half + [2 * math.pi - a for a in reversed(half[1:-1])]


def build_hull(kit):
    from mathutils import Vector
    b = kit.Builder()
    angles = ring_angles()
    bow = [Y_MID0 - (Y_MID0 - Y_BOW) * s for s in (0.985, 0.94, 0.85, 0.72, 0.56, 0.38, 0.19, 0.0)]
    stern = [Y_MID1 + (Y_HUB - Y_MID1) * s for s in (0.0, 0.30, 0.55, 0.75, 0.90, 1.0)]
    hub = [2.94, 3.05]
    stations = bow + stern + hub
    rings = []
    for y in stations:
        r = radius(y)
        rings.append((y, [b.vert((r * math.sin(a), y, ZC + r * math.cos(a))) for a in angles]))
    n = len(angles)
    for (ya, ra), (yb, rb) in zip(rings, rings[1:]):
        for j in range(n):
            k = (j + 1) % n
            quad = [ra[j], ra[k], rb[k], rb[j]]
            c = sum((v.co for v in quad), Vector()) / 4
            b.face(quad, "hull", smooth=True, want=(c.x, 0.0, c.z - ZC))
    for (y, ring), tip_y, step in ((rings[0], Y_BOW, 0.02), (rings[-1], Y_END, -0.02)):
        tip = b.vert((0.0, tip_y, ZC))
        for j in range(n):
            k = (j + 1) % n
            tri = [tip, ring[j], ring[k]]
            c = sum((v.co for v in tri), Vector()) / 3
            b.face(tri, "hull", smooth=True, want=c - Vector((0.0, y + step, ZC)))
    obj = b.finish(NAME + "_hull")

    # second UV set: the projections vanilla's submarine hull uses for its damage decals,
    # measured with pdx_mesh_names.py --damage-uv and by vertex: sides u = 0.5034 - 0.1562 y,
    # v = 0.711 - 0.15 z; the top (normal up) u = 0.4977 - 0.156 y, v = 0.270 - 0.159 x.
    # map1 first, so the atlas unwrap lands on UV set 0.
    obj.data.uv_layers.new(name="map1")
    uv2 = obj.data.uv_layers.new(name="map2")
    obj.data.uv_layers.active_index = 0
    mesh = obj.data
    for poly in mesh.polygons:
        is_top = poly.normal.z > 0.9
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            if is_top:
                u, v_pdx = 0.4977 - 0.156 * co.y, 0.270 - 0.159 * co.x
            else:
                u, v_pdx = 0.5034 - 0.1562 * co.y, 0.711 - 0.15 * co.z
            uv2.data[li].uv = (u, 1.0 - v_pdx)
    return obj


# --- base parts ---------------------------------------------------------------------------

def naca(s):
    """NACA four-digit thickness, normalised to 1 at its widest (s = 0.3), closed trailing edge."""
    s = min(max(s, 0.0), 1.0)
    return 10.0 * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s ** 2 + 0.2843 * s ** 3 - 0.1036 * s ** 4)


FOIL_S = [0.012, 0.04, 0.09, 0.16, 0.25, 0.36, 0.50, 0.65, 0.80, 0.92, 1.0]


def foil_plan(le, te, half, te_half=0.006):
    """A CCW plan (x, y) of a symmetric foil from leading edge y=le to trailing edge y=te."""
    chord = te - le
    port = [(max(half * naca(s), te_half), le + chord * s) for s in FOIL_S]
    return [(0.0, le)] + port + [(-x, y) for x, y in reversed(port)]


def loft(b, rings, categories, smooth=True, top_category=None):
    """Join plan rings [(z, plan)] (equal lengths, CCW, rising) with walls; band k takes
    categories[k]. A top cap closes the last ring when top_category is given."""
    verts = [[b.vert((x, y, z)) for x, y in plan] for z, plan in rings]
    for k, (ra, rb) in enumerate(zip(verts, verts[1:])):
        n = len(ra)
        for i in range(n):
            j = (i + 1) % n
            b.face([ra[i], ra[j], rb[j], rb[i]], categories[k], smooth=smooth)
    if top_category:
        b.face(verts[-1], top_category, want=(0, 0, 1))
    return verts


def foil(b, le_root, te_root, le_tip, te_tip, t_root, t_tip, normal, category, smooth=False):
    """A thin lifting surface: hexagonal section (sharp edges fore and aft) lofted from root
    to tip; `normal` is the thickness direction."""
    from mathutils import Vector
    nrm = Vector(normal).normalized()
    section = [(0.0, 0.0), (0.15, 1.0), (0.65, 1.0), (1.0, 0.0), (0.65, -1.0), (0.15, -1.0)]
    rings = []
    for le, te, t in ((Vector(le_root), Vector(te_root), t_root), (Vector(le_tip), Vector(te_tip), t_tip)):
        rings.append([b.vert(le + (te - le) * f + nrm * (g * t / 2)) for f, g in section])
    (ra, rb) = rings
    mid_root = (Vector(le_root) + Vector(te_root)) / 2
    mid_tip = (Vector(le_tip) + Vector(te_tip)) / 2
    span = (mid_tip - mid_root).normalized()
    for i in range(6):
        j = (i + 1) % 6
        quad = [ra[i], ra[j], rb[j], rb[i]]
        c = sum((v.co for v in quad), Vector()) / 4
        axis_pt = mid_root + span * span.dot(c - mid_root)
        b.face(quad, category, smooth=smooth, want=c - axis_pt)
    b.face(ra, category, want=-span)
    b.face(rb, category, want=span)


def revolve(b, profile, segments, category, y_axis_z=ZC, smooth=True):
    """A closed (r, y) profile turned about the hull's axis (the pump-jet shroud)."""
    from mathutils import Vector
    rc = sum(p[0] for p in profile) / len(profile)
    yc = sum(p[1] for p in profile) / len(profile)
    rings = []
    for r, y in profile:
        rings.append([b.vert((r * math.sin(2 * math.pi * i / segments), y,
                              y_axis_z + r * math.cos(2 * math.pi * i / segments))) for i in range(segments)])
    m = len(profile)
    for p in range(m):
        q = (p + 1) % m
        (r0, y0), (r1, y1) = profile[p], profile[q]
        dr, dy = (r0 + r1) / 2 - rc, (y0 + y1) / 2 - yc
        for i in range(segments):
            j = (i + 1) % segments
            a = 2 * math.pi * (i + 0.5) / segments
            want = Vector((math.sin(a) * dr, dy, math.cos(a) * dr))
            b.face([rings[p][i], rings[p][j], rings[q][j], rings[q][i]], category, smooth=smooth, want=want)


def on_axis(y):
    from mathutils import Vector
    return Vector((0.0, y, ZC))


def mast(b, y, z0, z1, r, category="dark", segments=6, x=0.0):
    b.cylinder((x, y, z0), (x, y, z1), r, r * 0.9, segments, category)


def narrow_bake_margin(kit, px):
    """Work around a shared-tooling bleed: blender_kit.bake bakes all the objects that share
    an atlas with a 16 px margin, and Blender applies the margin per object, so each object's
    margin paints over the islands of the objects baked before it (the fittings' orange UUVs
    bled onto the faceted sail). unwrap_atlas packs islands 0.004 of the atlas apart, so a
    margin no wider than that gap stays out of its neighbours. Changes kit.bake's default
    for this Blender run only (one target per run)."""
    defaults = list(kit.bake.__defaults__)
    defaults[-1] = px
    kit.bake.__defaults__ = tuple(defaults)


def build_base(kit, hull):
    from mathutils import Vector
    narrow_bake_margin(kit, 6)          # the pack gap at 2048 px is 8
    b = kit.Builder()

    # sail: a fillet flares its foot into the hull; a country-colored band rings its top
    rings = [
        (0.08, foil_plan(-1.80, -1.04, 0.085)),
        (0.135, foil_plan(-1.725, -1.06, 0.068)),
        (0.20, foil_plan(-1.68, -1.075, 0.060)),
        (0.545, foil_plan(-1.655, -1.085, 0.056)),
        (0.58, foil_plan(-1.653, -1.087, 0.0553)),
        (SAIL_TOP, foil_plan(-1.652, -1.088, 0.055)),
    ]
    loft(b, rings, ["wall", "wall", "wall", "mark", "wall"], top_category="roof")

    # fairwater planes, a third of the way down the sail
    z = 0.42
    for side in (1, -1):
        foil(b, (side * 0.046, -1.545, z), (side * 0.046, -1.395, z), (side * 0.20, -1.505, z),
             (side * 0.20, -1.415, z), 0.018, 0.010, (0, 0, 1), "wall")

    # stern surfaces: cruciform, the horizontal pair with end plates (as a Virginia's)
    for phi, d_tip in ((0.0, 0.32), (math.pi, 0.29), (math.pi / 2, 0.30), (-math.pi / 2, 0.30)):
        er = Vector((math.sin(phi), 0.0, math.cos(phi)))
        et = Vector((math.cos(phi), 0.0, -math.sin(phi)))
        y_le, y_te, y_le_tip = 2.28, 2.66, 2.45
        foil(b, on_axis(y_le) + er * (radius(y_le) - 0.02), on_axis(y_te) + er * (radius(y_te) - 0.02),
             on_axis(y_le_tip) + er * d_tip, on_axis(y_te) + er * d_tip, 0.028, 0.016, et, "wall")
        if abs(math.sin(phi)) > 0.5:
            x = math.copysign(d_tip - 0.002, math.sin(phi))
            foil(b, (x, 2.43, ZC - 0.06), (x, 2.665, ZC - 0.06), (x, 2.46, ZC + 0.06), (x, 2.665, ZC + 0.06),
                 0.014, 0.014, (1, 0, 0), "wall")

    # pump-jet shroud round the hub
    revolve(b, [(0.128, 2.74), (0.140, 2.81), (0.131, 2.97), (0.118, 3.07), (0.111, 3.07), (0.114, 2.97),
                (0.120, 2.81)], 16, "wall")

    # wide-aperture sonar arrays: three flat panels a side, astride the waterline
    theta = math.acos((0.0 - ZC) / R)
    for side in (1, -1):
        n = Vector((side * math.sin(theta), 0.0, math.cos(theta)))
        up = Vector((-side * math.cos(theta), 0.0, math.sin(theta)))
        for yc in (-1.65, -0.70, 0.25):
            centre = Vector((side * R * math.sin(theta), yc, ZC + R * math.cos(theta))) - n * 0.004
            b.plate(centre, (0, side, 0), up, [(-0.31, -0.042), (0.31, -0.042), (0.31, 0.042), (-0.31, 0.042)],
                    0.010, "vls")

    # bridge cockpit at the sail's forward top
    b.box(-0.024, 0.024, -1.618, -1.552, SAIL_TOP - 0.004, SAIL_TOP + 0.003, "dark")

    # masts raised on the sail: two photonics masts, a multifunction mast with a radome,
    # an electronic-support mast
    mast(b, -1.50, SAIL_TOP - 0.01, 0.80, 0.016)
    b.cylinder((0, -1.50, 0.80), (0, -1.50, 0.84), 0.022, 0.020, 8, "dark", cap_category="roof")
    b.box(-0.012, 0.012, -1.528, -1.518, 0.808, 0.832, "panel")             # the sensor window
    mast(b, -1.42, SAIL_TOP - 0.01, 0.75, 0.014)
    b.box(-0.016, 0.016, -1.44, -1.40, 0.75, 0.785, "dark", top_category="roof")
    b.box(-0.010, 0.010, -1.442, -1.438, 0.757, 0.778, "panel")
    mast(b, -1.33, SAIL_TOP - 0.01, 0.84, 0.012)
    b.cylinder((0, -1.33, 0.84), (0, -1.33, 0.86), 0.024, 0.024, 10, "dark", caps=(True, False))
    b.dome((0, -1.33, 0.86), 0.024, 0.02, 10, 2, "dark")
    mast(b, -1.24, SAIL_TOP - 0.01, 0.79, 0.010)
    b.cylinder((0, -1.24, 0.79), (0, -1.24, 0.82), 0.018, 0.016, 8, "dark", cap_category="roof")

    # ---- detail ----------------------------------------------------------------------
    # Faces built while b.detail is True are small fittings: LOD 1 drops them.
    b.detail = True
    # whip antenna and the ensign staff at the sail's after end
    b.beam((0, -1.18, SAIL_TOP - 0.01), (0, -1.18, 0.95), 0.006, "dark")
    b.beam((0, -1.115, SAIL_TOP - 0.01), (0, -1.115, 0.83), 0.006, "mast")
    # retractable cleats and a capstan on the casing
    for y, x0 in ((-2.76, 0.07), (-0.25, 0.08), (0.65, 0.08)):
        for side in (1, -1):
            x = side * x0
            z0 = top_z(y, x)
            b.box(x - 0.010, x + 0.010, y - 0.022, y + 0.022, z0 - 0.008, z0 + 0.010, "dark")
    zc = top_z(-2.88)
    b.cylinder((0, -2.88, zc - 0.012), (0, -2.88, zc + 0.008), 0.020, 0.017, 10, "dark")
    # a stern light on the upper rudder's tip
    b.cylinder((0, 2.56, ZC + 0.318), (0, 2.56, ZC + 0.335), 0.006, 0.006, 6, "white")
    b.detail = False

    return b.finish(NAME + "_base")


def build_flag(kit):
    """The ensign on its staff at the sail's after end: two-sided grid, map1 = map2 = 0..1
    with u = 0 at the hoist (the flag shader's wave grows along map2's u)."""
    import bmesh
    import bpy
    y_hoist, z_top, width, height = -1.112, 0.825, 0.20, 0.13
    nu, nv = 8, 4
    bm = bmesh.new()
    uv1 = bm.loops.layers.uv.new("map1")
    uv2 = bm.loops.layers.uv.new("map2")
    for side, dx in ((1, 0.001), (-1, -0.001)):
        grid = [[bm.verts.new((dx, y_hoist + width * i / nu, z_top - height + height * j / nv))
                 for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv):
                quad = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                if side < 0:
                    quad.reverse()
                f = bm.faces.new(quad)
                for loop in f.loops:
                    co = loop.vert.co
                    uv = ((co.y - y_hoist) / width, (co.z - (z_top - height)) / height)
                    loop[uv1].uv = uv
                    loop[uv2].uv = uv
    bm.normal_update()
    for f in bm.faces:
        if f.normal.x * (1 if f.verts[0].co.x > 0 else -1) < 0:
            f.normal_flip()
    mesh = bpy.data.meshes.new(NAME + "_flag")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(NAME + "_flag", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


# --- painted detail -----------------------------------------------------------------------

ANECHOIC = (46, 48, 51)     # the hull's and the sail's coat: near-black, a little lifted for the game's light
TILE = 0.055                # anechoic tile pitch, about a metre


def procedural(nt_kit):
    """Anechoic tiles over hull, sail and fins; on the hull also the draft marks, the missile
    and escape hatches, and the safety track; the sail's top and the cockpit stay plain."""

    def node(nt, kind, op=None, inputs=()):
        n = nt.nodes.new(kind)
        if op:
            n.operation = op
        for idx, val in enumerate(inputs):
            if val is None:
                continue
            if isinstance(val, (int, float)):
                n.inputs[idx].default_value = val
            else:
                nt.links.new(val, n.inputs[idx])
        return n

    def math_(nt, op, a, b=None, c=None):
        return node(nt, "ShaderNodeMath", op, (a, b, c)).outputs[0]

    def position(nt):
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        return sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]

    def scale(nt, color, factor):
        out = nt.nodes.new("ShaderNodeVectorMath")
        out.operation = "SCALE"
        nt.links.new(color, out.inputs[0])
        if isinstance(factor, (int, float)):
            out.inputs["Scale"].default_value = factor
        else:
            nt.links.new(factor, out.inputs["Scale"])
        return out.outputs[0]

    def mix(nt, fac, a, rgb):
        m = nt.nodes.new("ShaderNodeMix")
        m.data_type = "RGBA"
        nt.links.new(fac, m.inputs["Factor"])
        nt.links.new(a, m.inputs["A"])
        m.inputs["B"].default_value = (*nt_kit.srgb(*rgb), 1.0)
        return m.outputs["Result"]

    def recolor(nt, base, rgb, reference):
        """Swap a category's flat color for rgb, keeping the grime the kit multiplied in."""
        ref = nt_kit.srgb(*reference)
        new = nt_kit.srgb(*rgb)
        k = sum(new) / sum(ref)
        return scale(nt, base, k)

    def band(nt, coord, period, width):
        """1 on thin lines across coord every `period`, 0 elsewhere."""
        fr = math_(nt, "FRACT", math_(nt, "MULTIPLY_ADD", coord, 1.0 / period, 0.5))
        return math_(nt, "LESS_THAN", fr, width / period)

    def tiles(nt, base, c1, c2):
        """Anechoic tiles on two surface coordinates: thin dark seams and a slightly
        different shade per tile."""
        seams = math_(nt, "MAXIMUM", band(nt, c1, TILE, 0.0035), band(nt, c2, TILE, 0.0035))
        cell = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(math_(nt, "FLOOR", math_(nt, "MULTIPLY_ADD", c1, 1.0 / TILE, 0.5)), cell.inputs[0])
        nt.links.new(math_(nt, "FLOOR", math_(nt, "MULTIPLY_ADD", c2, 1.0 / TILE, 0.5)), cell.inputs[1])
        noise = nt.nodes.new("ShaderNodeTexWhiteNoise")
        noise.noise_dimensions = "3D"
        nt.links.new(cell.outputs[0], noise.inputs["Vector"])
        shade = math_(nt, "MULTIPLY_ADD", noise.outputs["Value"], 0.11, 0.93)   # 0.93 .. 1.04 per tile
        shade = math_(nt, "MULTIPLY", shade, math_(nt, "MULTIPLY_ADD", seams, -0.18, 1.0))
        return scale(nt, base, shade)

    def disc(nt, x, y, cx, cy, r):
        dx = math_(nt, "SUBTRACT", x, cx)
        dy = math_(nt, "SUBTRACT", y, cy)
        d = math_(nt, "SQRT", math_(nt, "ADD", math_(nt, "MULTIPLY", dx, dx), math_(nt, "MULTIPLY", dy, dy)))
        return d

    def hull_albedo(nt, base):
        x, y, z = position(nt)
        out = recolor(nt, base, ANECHOIC, nt_kit.CATEGORIES["hull"]["color"])
        # tiles laid along the hull and round it (arc length from the top)
        arc = math_(nt, "MULTIPLY", math_(nt, "ARCTAN2", x, math_(nt, "SUBTRACT", z, ZC)), R)
        out = tiles(nt, out, y, arc)
        top = math_(nt, "GREATER_THAN", z, 0.06)
        # hatches: lighter steel discs with a dark rim (twelve missile tubes forward, the
        # escape trunks and the weapons-shipping hatch)
        lighter = None
        rims = None
        spots = [(sx * 0.047, -2.66 + 0.085 * k, 0.026) for k in range(6) for sx in (1, -1)]
        spots += [(0.0, -1.95, 0.036), (0.0, 0.12, 0.030), (0.0, 0.55, 0.040), (0.0, 1.15, 0.036)]
        for cx, cy, r in spots:
            d = disc(nt, x, y, cx, cy, r)
            inside = math_(nt, "LESS_THAN", d, r)
            rim = math_(nt, "LESS_THAN", math_(nt, "ABSOLUTE", math_(nt, "SUBTRACT", d, r)), 0.0045)
            lighter = inside if lighter is None else math_(nt, "MAXIMUM", lighter, inside)
            rims = rim if rims is None else math_(nt, "MAXIMUM", rims, rim)
        lighter = math_(nt, "MULTIPLY", lighter, top)
        rims = math_(nt, "MULTIPLY", rims, top)
        out = scale(nt, out, math_(nt, "MULTIPLY_ADD", lighter, 0.30, 1.0))
        out = scale(nt, out, math_(nt, "MULTIPLY_ADD", rims, -0.55, 1.0))
        # the safety track along the casing's top
        track = math_(nt, "MULTIPLY", math_(nt, "LESS_THAN", math_(nt, "ABSOLUTE", x), 0.0045),
                      math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", z, 0.10),
                            math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", y, -2.45),
                                  math_(nt, "LESS_THAN", y, 1.20))))
        out = scale(nt, out, math_(nt, "MULTIPLY_ADD", track, 0.45, 1.0))
        # draft marks near the bow and the stern: white ticks every 0.03 up the waterline
        ticks = band(nt, math_(nt, "ADD", z, 0.10), 0.03, 0.010)
        zone = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", z, -0.045), math_(nt, "LESS_THAN", z, 0.085))
        marks = None
        for ym in (-2.52, 1.62):
            near = math_(nt, "LESS_THAN", math_(nt, "ABSOLUTE", math_(nt, "SUBTRACT", y, ym)), 0.016)
            marks = near if marks is None else math_(nt, "MAXIMUM", marks, near)
        marks = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", marks, ticks), zone)
        return mix(nt, marks, out, (196, 196, 190))

    def wall_albedo(nt, base):
        x, y, z = position(nt)
        out = recolor(nt, base, ANECHOIC, nt_kit.CATEGORIES["wall"]["color"])
        return tiles(nt, out, y, z)

    def roof_albedo(nt, base):
        return recolor(nt, base, (44, 46, 49), nt_kit.CATEGORIES["roof"]["color"])

    def matte(nt, base):
        """The anechoic coat is rubber: rougher and less specular than painted steel."""
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = (0.84, 0.22, 0.0, 1.0)   # roughness, specular, metalness
        return rgb.outputs[0]

    return {("hull", "albedo"): hull_albedo, ("wall", "albedo"): wall_albedo, ("roof", "albedo"): roof_albedo,
            ("hull", "props"): matte, ("wall", "props"): matte}
