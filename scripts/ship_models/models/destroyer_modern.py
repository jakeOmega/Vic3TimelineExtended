"""Modern guided-missile destroyer (issue #2228's proof of concept).

Proportions follow a flight IIA Arleigh Burke at about 16 m to the unit, kept to the
length of vanilla's destroyer (9.6 units) so the destroyer's foam and damage effects,
which the fleet entity block reuses, still fit: flared hull with a raked bow and a
transom stern; an angular deckhouse with four radar faces; a raked mast; two stacks;
forward and aft missile cells; a hangar and a flight deck.

Weapons are not part of the base: the gun and both close-in guns sit on locators and
come from ``weapons_modern`` (``te_gun_naval_127``, ``te_ciws``).
"""

from __future__ import annotations

import math

NAME = "te_destroyer_modern"
LENGTH = 9.6
Y_BOW = -4.8
CAMBER = 0.012

# Locators on the base mesh. root carries the hull (armor slot); the rest carry weapons.
LOCATORS = {
    "root": (0.0, 0.0, 0.0),
    "loc_figurehead": (0.0, -4.78, 0.63),
    "gun_fore": (0.0, -3.30, 0.489),
    "ciws_fore": (0.0, -2.14, 0.70),
    "ciws_aft": (0.0, 3.10, 0.80),
}
# Which weapon stands on which locator while the ship is baked (for ambient occlusion only).
MOUNTS = {"gun_fore": "te_gun_naval_127", "ciws_fore": "te_ciws", "ciws_aft": "te_ciws"}


# --- hull lines ---------------------------------------------------------------------------

def t_at(y):
    return (y - Y_BOW) / LENGTH


def deck_z(t):
    return 0.40 + 0.24 * max(0.0, 1.0 - t / 0.40) ** 2


def deck_half(t):
    if t < 0.42:
        return 0.58 * math.sin(max(t, 0.0) / 0.42 * math.pi / 2) ** 0.9
    if t <= 0.82:
        return 0.58
    return 0.58 - 0.06 * ((t - 0.82) / 0.18) ** 2


def waterline_half(t):
    if t < 0.5:
        return 0.50 * math.sin(max(t, 0.0) / 0.5 * math.pi / 2) ** 1.3
    if t <= 0.80:
        return 0.50
    return 0.50 - 0.04 * ((t - 0.80) / 0.20) ** 2


def keel_z(t):
    if t > 0.85:
        return -0.28 + 0.12 * ((t - 0.85) / 0.15) ** 1.5
    return -0.28


def rake(t):
    """Forward shift per unit of depth below the deck: gives the raked stem."""
    return 0.65 * (1.0 - t / 0.25) ** 2 if t < 0.25 else 0.0


def fullness(t):
    """Superellipse exponent of the underwater section: V-shaped forward, full amidships."""
    return 2.0 + 1.5 * min(1.0, t / 0.3)


def deck_at(y):
    return deck_z(t_at(y))


def build_hull(kit):
    b = kit.Builder()
    stations = 60
    n_above, n_below = 4, 7
    rings = []
    for i in range(stations):
        s = i / (stations - 1)
        t = 0.55 * s + 0.45 * (1 - math.cos(s * math.pi / 2))  # denser toward the bow
        y0 = Y_BOW + t * LENGTH
        zd, bd, bw, zk = deck_z(t), deck_half(t), waterline_half(t), keel_z(t)
        n, r = fullness(t), rake(t)
        prof = []  # port side, deck edge -> waterline -> keel
        for k in range(n_above, 0, -1):
            u = k / n_above
            prof.append((bw + (bd - bw) * u ** 0.8, zd * u))
        for k in range(n_below + 1):
            th = (math.pi / 2) * (1 - k / n_below)
            prof.append((bw * math.sin(th) ** (2 / n), zk * math.cos(th) ** (2 / n)))
        ring_xz = prof + [(-x, z) for x, z in reversed(prof[:-1])]
        verts = [b.vert((x, y0 + r * (zd - z), z)) for x, z in ring_xz]
        centre = b.vert((0.0, y0, zd + CAMBER * bd / 0.58))
        rings.append((verts, centre, zd, zk))

    for (ra, ca, _, _), (rb, cb, _, _) in zip(rings, rings[1:]):
        # ring order (port deck edge -> keel -> starboard deck edge) x aft already winds
        # every side quad outward; a centroid-based guess flips some at the narrow bow
        for j in range(len(ra) - 1):
            b.face([ra[j], ra[j + 1], rb[j + 1], rb[j]], "hull", smooth=True)
        b.face([ra[0], rb[0], cb, ca], "deck", want=(0, 0, 1))
        b.face([ca, cb, rb[-1], ra[-1]], "deck", want=(0, 0, 1))
    verts, centre, _, _ = rings[-1]
    b.face(verts + [centre], "hull", want=(0, 1, 0))
    obj = b.finish(NAME + "_hull")

    # second UV set: the side projection the hull damage shader reads (as vanilla's hull).
    # map1 first, so the atlas unwrap lands on UV set 0.
    obj.data.uv_layers.new(name="map1")
    uv2 = obj.data.uv_layers.new(name="map2")
    obj.data.uv_layers.active_index = 0
    mesh = obj.data
    for poly in mesh.polygons:
        is_deck = poly.normal.z > 0.9
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            u = 0.5 - co.y * 0.1035
            v_pdx = 0.31 + 0.25 * co.x if is_deck else 0.728 - 0.1 * co.z
            uv2.data[li].uv = (u, 1.0 - v_pdx)
    return obj


# --- superstructure -----------------------------------------------------------------------

def vls(b, x_half, y0, y1, cols, rows):
    z_lo = min(deck_at(y0), deck_at(y1)) - 0.02
    z_top = max(deck_at(y0), deck_at(y1)) + 0.025
    b.box(-x_half, x_half, y0, y1, z_lo, z_top, "vls")
    pitch_x = 2 * x_half / cols
    pitch_y = (y1 - y0) / rows
    for i in range(cols):
        for j in range(rows):
            cx = -x_half + pitch_x * (i + 0.5)
            cy = y0 + pitch_y * (j + 0.5)
            b.box(cx - pitch_x * 0.38, cx + pitch_x * 0.38, cy - pitch_y * 0.38, cy + pitch_y * 0.38,
                  z_top, z_top + 0.006, "hatch")


def stack(b, y0, y1, half_w, z0):
    plan = [(half_w, y0), (half_w, y1), (-half_w, y1), (-half_w, y0)]
    slope, rake_ = 0.12, 0.10
    b.stacked_prism(plan, [(z0, z0 + 0.25, "wall"), (z0 + 0.25, z0 + 0.30, "mark"),
                           (z0 + 0.30, z0 + 0.35, "wall")], slope=slope, rake=rake_, top_category="dark")
    ztop = z0 + 0.35
    yc = (y0 + y1) / 2 + rake_ * 0.35
    half_l = (y1 - y0) / 2 - slope * 0.35 - 0.03
    for x0, x1 in ((-half_w + 0.07, -0.02), (0.02, half_w - 0.07)):
        b.box(x0, x1, yc - half_l, yc + half_l, ztop - 0.01, ztop + 0.03, "dark")


def director(b, x, y, z, facing):
    """A fire-control director: pedestal plus a dish looking along `facing` (+1 aft, -1 fore)."""
    b.cylinder((x, y, z - 0.01), (x, y, z + 0.06), 0.03, 0.026, 10, "wall")
    b.cylinder((x, y, z + 0.09), (x, y + 0.018 * facing, z + 0.09), 0.05, 0.045, 14, "white",
               cap_category="white")


def spy_panel(kit, b, plan, side, z_base, slope, zc):
    """An octagonal radar face on wall `side` of a sloped prism, centred at height zc."""
    from mathutils import Vector
    n = len(plan)
    lo_a, lo_b = Vector(plan[side]), Vector(plan[(side + 1) % n])
    inset_plan = kit.inset_polygon(plan, slope * (zc - z_base))
    ia, ib = Vector(inset_plan[side]), Vector(inset_plan[(side + 1) % n])
    mid = (ia + ib) / 2
    along = (lo_b - lo_a).normalized()
    outward = Vector((along.y, -along.x))
    up = Vector((-outward.x * slope, -outward.y * slope, 1.0)).normalized()
    u_axis = Vector((along.x, along.y, 0.0))
    centre = Vector((mid.x, mid.y, zc)) + Vector((outward.x, outward.y, 0)) * 0.002
    b.plate(centre, u_axis, up, kit.octagon(0.115), 0.012, "panel", rim_category="wall")


def build_base(kit):
    b = kit.Builder()

    # forecastle: breakwater and jackstaff
    z_bw = deck_at(-3.62)
    b.prism([(0.0, -3.70), (0.26, -3.56), (0.26, -3.53), (0.0, -3.67), (-0.26, -3.53), (-0.26, -3.56)],
            z_bw - 0.03, z_bw + 0.035, "wall", top_category="wall")
    b.cylinder((0, -4.74, deck_at(-4.74) - 0.01), (0, -4.71, deck_at(-4.74) + 0.16), 0.007, 0.005, 6, "mast")

    # missile cells
    vls(b, 0.24, -2.95, -2.42, 6, 6)
    vls(b, 0.27, 1.95, 2.60, 6, 8)

    # 01 level deckhouse, bow to the after stack
    lvl01 = [(0.46, -2.00), (0.46, 1.70), (-0.46, 1.70), (-0.46, -2.00), (-0.28, -2.30), (0.28, -2.30)]
    b.prism(lvl01, 0.38, 0.70, "wall", top_category="roof", inset=0.03)

    # bridge and radar block
    yf, ya, w, c = -1.96, -0.62, 0.40, 0.22
    plan = [(w, yf + c), (w, ya - c), (w - c, ya), (-(w - c), ya), (-w, ya - c), (-w, yf + c),
            (-(w - c), yf), (w - c, yf)]
    slope = 0.125
    b.stacked_prism(plan, [(0.70, 0.98, "wall"),
                           (0.98, 1.06, {5: "glass", 6: "glass", 7: "glass", "default": "wall"}),
                           (1.06, 1.18, "wall")], slope=slope, top_category="roof")
    for side in (1, 3, 5, 7):
        spy_panel(kit, b, plan, side, 0.70, slope, 0.84)
    b.box(-0.50, 0.50, -1.86, -1.72, 0.955, 0.985, "wall", top_category="roof")  # bridge wings
    director(b, 0.12, -1.55, 1.18, -1)
    director(b, -0.12, -1.55, 1.18, -1)

    # main mast, raked aft
    mast_plan = [(0.10, -1.20), (0.10, -1.00), (-0.10, -1.00), (-0.10, -1.20)]
    b.stacked_prism(mast_plan, [(1.18, 1.85, "mast")], slope=0.09, rake=0.15, top_category="mast")
    b.box(-0.14, 0.14, -1.135, -0.955, 1.53, 1.56, "mast", top_category="roof")
    b.box(-0.30, 0.30, -1.035, -1.010, 1.69, 1.715, "mast")
    b.cylinder((0, -1.0, 1.84), (0, -1.0, 1.90), 0.055, 0.05, 14, "white")
    b.cylinder((0, -1.0, 1.90), (0, -0.99, 2.28), 0.013, 0.008, 8, "mast")
    b.dome((0, -0.99, 2.27), 0.03, 0.03, 10, 3, "white")
    b.cylinder((0, -0.99, 1.72), (0, -0.70, 1.80), 0.006, 0.005, 6, "mast")  # gaff for the ensign

    # stacks, boats, after mast and directors
    stack(b, -0.42, 0.10, 0.19, 0.70)
    stack(b, 0.95, 1.40, 0.19, 0.70)
    for x in (-0.32, 0.32):
        b.prism([(x + 0.045, 0.40), (x + 0.045, 0.76), (x - 0.045, 0.76), (x - 0.045, 0.40), (x, 0.34)],
                0.70, 0.755, "door", top_category="dark", inset=0.008)
    b.cylinder((0, 1.58, 0.69), (0, 1.62, 1.34), 0.022, 0.012, 8, "mast")
    b.box(-0.16, 0.16, 1.605, 1.62, 1.19, 1.205, "mast")
    director(b, 0.25, 1.55, 0.70, 1)
    director(b, -0.25, 1.55, 0.70, 1)

    # hangar with doors, life rafts on its roof
    hangar = [(0.47, 2.68), (0.47, 3.62), (-0.47, 3.62), (-0.47, 2.68)]
    h_slope = 0.07
    b.prism(hangar, 0.38, 0.80, "wall", top_category="roof", inset=h_slope * 0.42)
    zc = 0.58
    from mathutils import Vector
    wall = Vector((0.0, -h_slope, 1.0)).normalized()
    centre = Vector((0.0, 3.62 - h_slope * (zc - 0.38) + 0.001, zc))
    for u0, u1 in ((0.03, 0.40), (-0.40, -0.03)):
        b.plate(centre, (-1, 0, 0), wall, [(u0, -0.16), (u1, -0.16), (u1, 0.16), (u0, 0.16)], 0.004,
                "door", rim_category="dark")
    for x in (-0.38, 0.38):
        for k in range(5):
            y = 2.82 + k * 0.15
            b.cylinder((x, y - 0.04, 0.825), (x, y + 0.04, 0.825), 0.022, 0.022, 8, "white")

    return b.finish(NAME + "_base")


def build_flag(kit):
    """The ensign on the gaff: two-sided grid, map1 = map2 = 0..1 with u = 0 at the hoist
    (the flag shader's wave grows along map2's u)."""
    import bmesh
    import bpy
    y_hoist, z_top, width, height = -0.70, 1.79, 0.30, 0.20
    nu, nv = 12, 8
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


def procedural(nt_kit):
    """Albedo details the flat category colors can't give: boot topping on the hull and
    the flight-deck markings."""
    def hull_albedo(nt, base):
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        out = base
        for limit, color in ((0.02, (32, 32, 34)), (-0.06, (112, 40, 34))):
            lt = nt.nodes.new("ShaderNodeMath")
            lt.operation = "LESS_THAN"
            nt.links.new(sep.outputs["Z"], lt.inputs[0])
            lt.inputs[1].default_value = limit
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            nt.links.new(lt.outputs[0], mix.inputs["Factor"])
            nt.links.new(out, mix.inputs["A"])
            mix.inputs["B"].default_value = (*nt_kit.srgb(*color), 1.0)
            out = mix.outputs["Result"]
        return out

    def deck_albedo(nt, base):
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])

        def math_node(op, a, b=None):
            m = nt.nodes.new("ShaderNodeMath")
            m.operation = op
            for idx, val in enumerate((a, b)):
                if val is None:
                    continue
                if isinstance(val, (int, float)):
                    m.inputs[idx].default_value = val
                else:
                    nt.links.new(val, m.inputs[idx])
            return m.outputs[0]

        x, y = sep.outputs["X"], sep.outputs["Y"]
        dy = math_node("SUBTRACT", y, 4.20)
        dist = math_node("SQRT", math_node("ADD", math_node("MULTIPLY", x, x), math_node("MULTIPLY", dy, dy)))
        ring = math_node("LESS_THAN", math_node("ABSOLUTE", math_node("SUBTRACT", dist, 0.36)), 0.011)
        line = math_node("MULTIPLY", math_node("LESS_THAN", math_node("ABSOLUTE", x), 0.008),
                         math_node("GREATER_THAN", y, 3.68))
        cross = math_node("MULTIPLY", math_node("LESS_THAN", math_node("ABSOLUTE", dy), 0.007),
                          math_node("LESS_THAN", math_node("ABSOLUTE", x), 0.30))
        marks = math_node("MAXIMUM", math_node("MAXIMUM", ring, line), cross)
        gate = math_node("MULTIPLY", math_node("GREATER_THAN", y, 3.64), math_node("LESS_THAN", y, 4.76))
        fac = math_node("MULTIPLY", marks, gate)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(fac, mix.inputs["Factor"])
        nt.links.new(base, mix.inputs["A"])
        mix.inputs["B"].default_value = (*nt_kit.srgb(205, 205, 198), 1.0)
        return mix.outputs["Result"]

    return {("hull", "albedo"): hull_albedo, ("deck", "albedo"): deck_albedo}
