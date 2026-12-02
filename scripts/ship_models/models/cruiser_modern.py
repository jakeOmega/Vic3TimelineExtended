"""Modern Aegis cruiser (issue #2228): ``ship_type_networked_air_defense_cruiser`` and
``ship_type_swarm_coordination_vessel``.

Proportions follow a Ticonderoga-class cruiser at about 13 m to the unit, drawn at the length of
vanilla's light cruiser (13.33 units, the bow at y = -6.40 and the stern at +6.93 as its hull
lies) so the light cruiser's foam, damage decals and effects, which the fleet entity block keeps,
still fit. A flared hull with a raked bow and a transom stern; two angular deckhouses, the forward
one carrying the bridge and the forward and starboard radar faces under a raked lattice mast, the
after one the after and port faces under a raked pole mast with the air-search antenna; two tall
stacks offset from the centreline; 64-cell missile fields fore and aft; boats on davits amidships;
a twin hangar and a flight deck; Harpoon racks on the fantail.

Weapons and aircraft are not part of the base. Both ship types mount the forward 127 mm gun, two
close-in guns and two RAM launchers; the air-defense cruiser adds the after gun, and the swarm
coordination vessel parks drones (``te_uav``) on the flight deck and where the after gun stands,
with a helicopter on the landing spot (``VARIANTS``, and ``MODELS`` in gen_fleet_entities.py).
"""

from __future__ import annotations

import math

NAME = "te_cruiser_modern"
# Below this share of the screen (vanilla's light cruiser switches its first LOD at 16) the base
# drops its detail faces; the asset's lod_percentages must say the same.
LOD_PERCENT = [16.0]
LENGTH = 13.33
Y_BOW = -6.40
CAMBER = 0.014
HALF_BEAM = 0.67


# --- hull lines ---------------------------------------------------------------------------

def t_at(y):
    return (y - Y_BOW) / LENGTH


def deck_z(t):
    return 0.50 + 0.28 * max(0.0, 1.0 - t / 0.42) ** 2


def deck_half(t):
    if t < 0.40:
        return HALF_BEAM * math.sin(max(t, 0.0) / 0.40 * math.pi / 2) ** 0.85
    if t <= 0.80:
        return HALF_BEAM
    return HALF_BEAM - 0.05 * ((t - 0.80) / 0.20) ** 2


def waterline_half(t):
    if t < 0.5:
        return 0.58 * math.sin(max(t, 0.0) / 0.5 * math.pi / 2) ** 1.3
    if t <= 0.80:
        return 0.58
    return 0.58 - 0.05 * ((t - 0.80) / 0.20) ** 2


def keel_z(t):
    if t > 0.85:
        return -0.36 + 0.16 * ((t - 0.85) / 0.15) ** 1.5
    return -0.36


def rake(t):
    """Aft shift per unit of depth below the deck: gives the raked stem."""
    return 0.70 * (1.0 - t / 0.22) ** 2 if t < 0.22 else 0.0


def fullness(t):
    """Superellipse exponent of the underwater section: V-shaped forward, full amidships."""
    return 2.0 + 1.5 * min(1.0, t / 0.3)


def deck_at(y):
    return deck_z(t_at(y))


def half_at(y):
    return deck_half(t_at(y))


# Locators on the base mesh, (x, y, z) or (x, y, z, yaw degrees: 180 faces aft). root carries
# the hull (armor slot); the rest carry weapons and, on the swarm coordination vessel, aircraft.
# +x is port. The port close-in gun stands static, as vanilla's port wing guns do, since the
# ship fights to starboard and it would turn into its own stack.
LOCATORS = {
    "root": (0.0, 0.0, 0.0),
    "loc_figurehead": (0.0, -6.36, 0.78),
    "gun_fore": (0.0, -4.55, round(deck_at(-4.55), 3)),
    "ram_fore": (0.0, -2.90, 0.76),
    "ciws_l": (0.38, -0.70, 0.76),
    "ciws_r": (-0.38, 0.99, 0.76),
    "ram_aft": (0.0, 2.62, 0.86, 180),
    "uav_deck_l": (0.32, 3.24, 0.508),
    "uav_deck_r": (-0.32, 3.24, 0.508),
    "heli_deck": (0.0, 3.98, 0.512),
    "gun_aft": (0.0, 5.80, 0.50, 180),
}
# Which part stands on which locator while the ship is baked (ambient occlusion only): the
# mounts both ship types share. gun_aft is left out, since it carries a gun on one type and a
# drone on the other, and a gun's baked shadow would lie under the drone. te_ciws stands in for
# the RAM launcher until the attachments set has it.
MOUNTS = {
    "gun_fore": "te_gun_naval_127",
    "ram_fore": "te_ciws", "ram_aft": "te_ciws", "ciws_l": "te_ciws", "ciws_r": "te_ciws",
}
# Each ship type's mounts, for --preview (gen_fleet_entities.MODELS says what the game mounts).
# The aircraft (te_uav on gun_aft, uav_deck_l and uav_deck_r; te_helicopter on heli_deck) join
# the swarm vessel's list when the attachments set has them.
VARIANTS = {
    "air_defense": {**MOUNTS, "gun_aft": "te_gun_naval_127"},
    "swarm": dict(MOUNTS),
}


def build_hull(kit):
    b = kit.Builder()
    stations = 72
    n_above, n_below = 5, 7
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
        centre = b.vert((0.0, y0, zd + CAMBER * bd / HALF_BEAM))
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

    # second UV set: the projection the hull damage shader reads, as vanilla's light cruiser
    # hull has it (pdx_mesh_names.py --damage-uv): its sides are a straight side projection;
    # its deck is not, so the deck takes the best straight fit. map1 first, so the atlas
    # unwrap lands on UV set 0.
    obj.data.uv_layers.new(name="map1")
    uv2 = obj.data.uv_layers.new(name="map2")
    obj.data.uv_layers.active_index = 0
    mesh = obj.data
    for poly in mesh.polygons:
        is_deck = poly.normal.z > 0.9
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            if is_deck:
                u, v_pdx = 0.4985 - 0.0380 * co.y, 0.198 - 0.0234 * co.x
            else:
                u, v_pdx = 0.4948 - 0.0601 * co.y, 0.6753 - 0.0601 * co.z
            uv2.data[li].uv = (u, 1.0 - v_pdx)
    return obj


# --- superstructure helpers ---------------------------------------------------------------

def vls(b, x_half, y0, y1, cols, rows):
    """A missile-cell field: a raised plate with a hatch per cell."""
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


def stack(kit, b, xc, y0, y1, half_w, z0, h):
    """A tall raked stack: a band in the country's color, a sooted top and three exhaust pipes
    in a row, louvres low on both sides."""
    plan = [(xc + half_w, y0), (xc + half_w, y1), (xc - half_w, y1), (xc - half_w, y0)]
    slope, rake_ = 0.05, 0.10
    band = z0 + h - 0.24
    b.stacked_prism(plan, [(z0, band, "wall"), (band, band + 0.06, "mark"), (band + 0.06, z0 + h - 0.08, "wall"),
                           (z0 + h - 0.08, z0 + h, "dark")], slope=slope, rake=rake_, top_category="dark")
    ztop = z0 + h
    yc = (y0 + y1) / 2 + rake_ * h
    half_l = (y1 - y0) / 2 - slope * h - 0.03
    for k in (-1, 0, 1):
        y = yc + k * half_l * 0.64
        b.cylinder((xc, y, ztop - 0.02), (xc, y + 0.014, ztop + 0.10), 0.042, 0.040, 10, "dark")
    old, b.detail = b.detail, True
    for side in (1, -1):
        for z in (z0 + 0.13, z0 + 0.25):
            x = xc + side * (half_w - slope * (z - z0))
            y = (y0 + y1) / 2 + rake_ * (z - z0)
            wall_plate(kit, b, (side, 0, slope), (x, y, z), (y1 - y0) * 0.55, 0.07, "dark", rim="wall")
    b.detail = old


def director(b, x, y, z, facing, r=0.062):
    """A fire-control illuminator: pedestal plus a dish looking along `facing` (+1 aft, -1 fore)."""
    b.cylinder((x, y, z - 0.01), (x, y, z + 0.08), 0.034, 0.03, 10, "wall")
    b.cylinder((x, y, z + 0.08), (x, y, z + 0.10), 0.05, 0.05, 10, "wall")
    b.cylinder((x, y, z + 0.115 + r * 0.4), (x, y + 0.022 * facing, z + 0.115 + r * 0.4), r, r * 0.9, 14,
               "white", cap_category="white")


def spy_panel(kit, b, plan, side, z_base, slope, zc, radius=0.15):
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
    b.plate(centre, u_axis, up, kit.octagon(radius + 0.012), 0.006, "wall", rim_category="wall")
    b.plate(centre + Vector((outward.x, outward.y, 0)) * 0.006, u_axis, up, kit.octagon(radius), 0.012,
            "panel", rim_category="dark")


def deck_edge(side, y0, y1, inset=0.012, step=0.08):
    """Points along the main deck's edge on one side (+1 port, -1 starboard)."""
    n = max(2, int(abs(y1 - y0) / step) + 1)
    out = []
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1)
        t = t_at(y)
        out.append((side * (deck_half(t) - inset), y, deck_z(t)))
    return out


def wall_plate(kit, b, normal, centre, w, h, category, rim="dark", thickness=0.003):
    """A rectangular plate (door, hatch) flat on a wall whose outward normal is `normal`."""
    from mathutils import Vector
    n = Vector(normal).normalized()
    v = (Vector((0, 0, 1)) - n * n.z).normalized()
    u = v.cross(n)
    b.plate(Vector(centre) + n * 0.001, u, v,
            [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], thickness, category,
            rim_category=rim)


def hull_plate(kit, b, surface, side, y, z, outline, category, thickness=0.003, rim=None):
    """A plate on the hull side, its axes taken from the hull's surface there."""
    from mathutils import Vector
    loc, n = surface.side_point(side, y, z)
    if loc is None:
        return
    v = (Vector((0, 0, 1)) - n * n.z).normalized()
    u = v.cross(n)
    b.plate(loc + n * 0.002, u, v, outline, thickness, category, rim_category=rim)


def bulwark(b, side, y0, y1, height):
    """A thin wall standing on the deck edge (the bow's bulwark)."""
    from mathutils import Vector
    pts = [Vector(p) for p in deck_edge(side, y0, y1, inset=0.004, step=0.06)]
    up = Vector((0, 0, height))
    inner = Vector((-side * 0.008, 0, 0))
    for a, c in zip(pts, pts[1:]):
        b.face([b.vert(a), b.vert(c), b.vert(c + up), b.vert(a + up)], "hull", want=(side, 0, 0))
        b.face([b.vert(a + inner), b.vert(c + inner), b.vert(c + inner + up), b.vert(a + inner + up)], "wall",
               want=(-side, 0, 0))
        b.face([b.vert(a + up), b.vert(c + up), b.vert(c + inner + up), b.vert(a + inner + up)], "wall",
               want=(0, 0, 1))


def harpoon_rack(b, x, y, side, z0):
    """A quad Harpoon launcher: four canisters, 2 x 2, on a frame, pointing outboard to `side`
    and 30 degrees forward, raised 12 degrees."""
    from mathutils import Vector
    b.box(x - 0.09, x + 0.09, y - 0.07, y + 0.07, z0 - 0.01, z0 + 0.035, "dark")
    d = Vector((side * math.cos(math.radians(30)), -math.sin(math.radians(30)), 0.21)).normalized()
    across = Vector((-d.y, d.x, 0.0)).normalized()
    centre = Vector((x, y, z0 + 0.075))
    for a in (-0.023, 0.023):
        for dz in (-0.023, 0.023):
            c = centre + across * a + Vector((0, 0, dz))
            b.cylinder(c - d * 0.13, c + d * 0.13, 0.02, 0.02, 10, "gun", cap_category="dark")
    for s in (-0.09, 0.09):  # the frame's end rings
        c = centre + d * s
        b.box(c.x - 0.012, c.x + 0.012, c.y - 0.012, c.y + 0.012, z0 + 0.03, z0 + 0.125, "dark")


def rhib(b, x, y0, y1, z0):
    """A rigid-hulled inflatable boat on its cradle, bow forward."""
    hw = 0.085
    plan = [(x + hw, y0 + 0.13), (x + hw, y1), (x - hw, y1), (x - hw, y0 + 0.13), (x, y0)]
    b.box(x - 0.05, x + 0.05, y0 + 0.12, y0 + 0.16, z0 - 0.01, z0 + 0.04, "dark")  # cradles
    b.box(x - 0.05, x + 0.05, y1 - 0.16, y1 - 0.12, z0 - 0.01, z0 + 0.04, "dark")
    b.prism(plan, z0 + 0.03, z0 + 0.09, "dark", top_category="white", inset=0.012)
    b.box(x - 0.035, x + 0.035, y0 + 0.30, y0 + 0.40, z0 + 0.09, z0 + 0.14, "white", top_category="dark")
    b.box(x - 0.045, x + 0.045, y1 - 0.06, y1 - 0.01, z0 + 0.09, z0 + 0.11, "dark")  # outboard motor well


def octagon_plan(yf, ya, w, c):
    """A deckhouse plan with chamfered corners, CCW from the port side's forward end."""
    return [(w, yf + c), (w, ya - c), (w - c, ya), (-(w - c), ya), (-w, ya - c), (-w, yf + c),
            (-(w - c), yf), (w - c, yf)]


def build_base(kit, hull):
    from mathutils import Vector
    b = kit.Builder()
    surface = kit.Surface(hull)

    # forecastle: jackstaff
    z = deck_at(-6.33)
    b.cylinder((0, -6.33, z - 0.01), (0, -6.30, z + 0.20), 0.008, 0.005, 6, "mast")

    # missile cells, 64 a field
    vls(b, 0.26, -4.08, -3.36, 8, 8)
    vls(b, 0.26, 4.62, 5.30, 8, 8)

    # 01 level: forward deckhouse, a narrower waist with the boats beside it, after deckhouse
    lvl01 = [(0.50, -2.70), (0.50, -0.30), (-0.50, -0.30), (-0.50, -2.70), (-0.30, -3.15), (0.30, -3.15)]
    b.prism(lvl01, 0.44, 0.76, "wall", top_category="roof", inset=0.03)
    b.box(-0.34, 0.34, -0.32, 0.64, 0.44, 0.76, "wall", top_category="roof", inset=0.02)
    aft01 = [(0.50, 0.62), (0.50, 2.20), (-0.50, 2.20), (-0.50, 0.62)]
    b.prism(aft01, 0.44, 0.76, "wall", top_category="roof", inset=0.03)

    # forward radar house: forward and starboard faces; pilothouse and wings above
    fplan = octagon_plan(-2.62, -1.12, 0.42, 0.16)
    slope = 0.10
    b.stacked_prism(fplan, [(0.76, 1.30, "wall")], slope=slope, top_category="roof")
    spy_panel(kit, b, fplan, 6, 0.76, slope, 1.02)  # forward
    spy_panel(kit, b, fplan, 4, 0.76, slope, 1.02)  # starboard
    pplan = octagon_plan(-2.50, -1.82, 0.34, 0.10)
    b.stacked_prism(pplan, [(1.30, 1.40, "wall"),
                            (1.40, 1.48, {4: "glass", 5: "glass", 6: "glass", 7: "glass", 0: "glass",
                                          "default": "wall"}),
                            (1.48, 1.56, "wall")], slope=0.08, top_category="roof")
    b.box(-0.58, 0.58, -2.42, -2.24, 1.375, 1.40, "wall", top_category="roof")  # bridge wings
    for side in (1, -1):
        b.box(side * 0.54 - 0.04, side * 0.54 + 0.04, -2.42, -2.24, 1.40, 1.43, "wall")  # wing cabs' screens
    # electronic-warfare housings on sponsons, both sides
    for side in (1, -1):
        def span(a, c):
            return min(side * a, side * c), max(side * a, side * c)
        b.box(*span(0.36, 0.50), -1.58, -1.34, 1.18, 1.21, "wall")
        b.box(*span(0.40, 0.49), -1.56, -1.36, 1.21, 1.33, "wall", top_category="roof")
        b.box(*span(0.49, 0.497), -1.54, -1.38, 1.23, 1.31, "dark")

    # foremast: a lattice tripod raked aft, with yards, the surface-search radar and a topmast
    legs = [Vector((0.17, -1.66, 1.30)), Vector((-0.17, -1.66, 1.30)), Vector((0.0, -1.30, 1.30))]
    apex = Vector((0.0, -1.42, 2.52))
    for leg in legs:
        b.beam(leg, apex, 0.026, "mast")
    for f in (0.28, 0.52, 0.74):
        pts = [leg + (apex - leg) * f for leg in legs]
        for a, c in zip(pts, pts[1:] + pts[:1]):
            b.beam(a, c, 0.012, "mast")
    for f0, f1 in ((0.0, 0.28), (0.28, 0.52), (0.52, 0.74)):
        for i in range(3):
            a = legs[i] + (apex - legs[i]) * f0
            c = legs[(i + 1) % 3] + (apex - legs[(i + 1) % 3]) * f1
            b.beam(a, c, 0.009, "mast")
    zp = 1.30 + (2.52 - 1.30) * 0.74
    yp = -1.66 + (-1.42 + 1.66) * 0.74
    b.box(-0.13, 0.13, yp - 0.16, yp + 0.10, zp - 0.012, zp + 0.008, "mast", top_category="roof")  # platform
    b.cylinder((0, yp - 0.10, zp), (0, yp - 0.10, zp + 0.04), 0.014, 0.014, 6, "dark")
    b.box(-0.12, 0.12, yp - 0.112, yp - 0.088, zp + 0.04, zp + 0.075, "dark")  # surface-search antenna
    b.cylinder(tuple(apex), (0, -1.38, 3.08), 0.016, 0.008, 8, "mast")  # topmast
    b.box(-0.34, 0.34, -1.405, -1.385, 2.62, 2.64, "mast")
    b.box(-0.22, 0.22, -1.395, -1.375, 2.86, 2.875, "mast")
    for x in (-0.33, 0.33):
        b.box(x - 0.02, x + 0.02, -1.41, -1.38, 2.64, 2.68, "white")
    b.dome((0, -1.38, 3.06), 0.032, 0.03, 10, 3, "white")
    director(b, 0.24, -1.30, 1.30, -1)
    director(b, -0.24, -1.30, 1.30, -1)

    # stacks, offset from the centreline as on the ships of the class
    stack(kit, b, -0.06, -1.00, -0.40, 0.17, 0.76, 0.76)
    stack(kit, b, 0.06, 0.72, 1.26, 0.17, 0.76, 0.70)
    # ventilator housings on the waist's roof
    for x0, x1, y0, y1 in ((-0.22, -0.08, -0.16, 0.08), (0.08, 0.22, 0.20, 0.44)):
        b.box(x0, x1, y0, y1, 0.755, 0.84, "wall", top_category="roof", inset=0.008)

    # boats on cradles beside the waist
    for side in (1, -1):
        rhib(b, side * 0.505, -0.24, 0.46, 0.50)

    # after radar house: after and port faces; the main mast with the air-search antenna
    aplan = octagon_plan(1.32, 2.16, 0.40, 0.14)
    b.stacked_prism(aplan, [(0.76, 1.28, "wall")], slope=slope, top_category="roof")
    spy_panel(kit, b, aplan, 2, 0.76, slope, 1.04)  # after
    spy_panel(kit, b, aplan, 0, 0.76, slope, 1.04)  # port
    b.cylinder((0, 1.80, 1.27), (0, 1.94, 2.62), 0.034, 0.016, 10, "mast")
    b.box(-0.13, 0.13, 1.60, 1.86, 1.76, 1.785, "mast", top_category="roof")  # radar platform
    b.cylinder((0, 1.70, 1.785), (0, 1.70, 1.84), 0.02, 0.02, 8, "dark")
    for k, (a, c) in enumerate(((-0.25, -0.09), (-0.09, 0.09), (0.09, 0.25))):  # air-search antenna, curved
        yk = 1.665 + (0.0 if k == 1 else 0.018)
        b.box(a, c, yk - 0.008, yk + 0.008, 1.84, 2.02, "mast")
    b.box(-0.26, 0.26, 1.68, 1.70, 1.835, 1.845, "dark")
    b.box(-0.28, 0.28, 1.905, 1.925, 2.25, 2.27, "mast")  # yard
    b.cylinder((0, 1.89, 2.13), (0, 2.24, 2.20), 0.006, 0.005, 6, "mast")  # gaff for the ensign
    b.dome((0, 1.94, 2.61), 0.026, 0.026, 10, 3, "white")
    director(b, 0.20, 2.00, 1.28, 1)
    director(b, -0.20, 2.00, 1.28, 1)
    for x in (-0.25, 0.25):  # satellite-communication domes
        b.cylinder((x, 1.50, 1.27), (x, 1.50, 1.34), 0.024, 0.02, 8, "wall")
        b.cylinder((x, 1.50, 1.34), (x, 1.50, 1.37), 0.06, 0.06, 16, "white", caps=(True, False))
        b.dome((x, 1.50, 1.37), 0.06, 0.055, 16, 4, "white")

    # twin hangar with doors; the flight deck runs from its after face to the after missile cells
    hangar = [(0.52, 2.18), (0.52, 2.95), (-0.52, 2.95), (-0.52, 2.18)]
    h_slope = 0.07
    b.prism(hangar, 0.44, 0.86, "wall", top_category="roof", inset=h_slope * 0.42)
    zc = 0.64
    wall = Vector((0.0, -h_slope, 1.0)).normalized()
    centre = Vector((0.0, 2.95 - h_slope * (zc - 0.44) + 0.001, zc))
    for u0, u1 in ((0.03, 0.42), (-0.42, -0.03)):
        b.plate(centre, (-1, 0, 0), wall, [(u0, -0.17), (u1, -0.17), (u1, 0.17), (u0, 0.17)], 0.004,
                "door", rim_category="dark")
    for x in (-0.42, 0.42):  # life-raft canisters on the hangar roof
        for k in range(5):
            y = 2.30 + k * 0.13
            b.cylinder((x, y - 0.04, 0.885), (x, y + 0.04, 0.885), 0.024, 0.024, 8, "white")

    # ---- detail ----------------------------------------------------------------------
    # Faces built while b.detail is True are small fittings: LOD 1 drops them and the atlas
    # gives them little room (blender_kit.unwrap_atlas). Parts big enough to read from afar
    # are built with it False.
    b.detail = True

    for side in (1, -1):
        # bow bulwark, lifelines along the main deck, flight-deck safety nets, lifelines aft
        bulwark(b, side, -6.30, -5.85, 0.045)
        b.railing(deck_edge(side, -5.85, 2.95, step=0.12), spacing=0.11)
        pts = [Vector(p) for p in deck_edge(side, 2.96, 4.52, inset=0.0, step=0.12)]
        out = Vector((side * 0.07, 0, -0.018))
        for a, c in zip(pts, pts[1:]):
            b.face([b.vert(a), b.vert(c), b.vert(c + out), b.vert(a + out)], "dark", want=(0, 0, 1))
        b.railing(deck_edge(side, 4.52, 6.90, step=0.12), spacing=0.11)
        # bollards
        for y in (-5.30, -3.10, 0.55, 1.90, 4.70, 6.45):
            x = side * (half_at(y) - 0.08)
            for dy in (-0.028, 0.028):
                b.cylinder((x, y + dy, deck_at(y) - 0.005), (x, y + dy, deck_at(y) + 0.028), 0.012, 0.012, 8,
                           "dark")
        # anchor windlasses and their cables to the hawse pipes
        zc = deck_at(-5.50)
        b.cylinder((side * 0.08, -5.50, zc - 0.01), (side * 0.08, -5.50, zc + 0.035), 0.032, 0.028, 12, "dark")
        b.beam((side * 0.08, -5.50, zc + 0.006), (side * 0.09, -5.84, deck_at(-5.84) + 0.006), 0.013, "dark")
        b.cylinder((side * 0.09, -5.84, deck_at(-5.84) - 0.005), (side * 0.09, -5.84, deck_at(-5.84) + 0.004),
                   0.018, 0.018, 10, "dark")
        # anchor in its hawse pocket, hull number, draft marks
        hull_plate(kit, b, surface, side, -5.72, 0.60, kit.octagon(0.045), "dark")
        hull_plate(kit, b, surface, side, -5.72, 0.60, [(-0.007, -0.034), (0.007, -0.034), (0.007, 0.028),
                                                        (-0.007, 0.028)], "barrel", thickness=0.008)
        hull_plate(kit, b, surface, side, -5.72, 0.566, [(-0.03, -0.007), (0.03, -0.007), (0.03, 0.005),
                                                         (-0.03, 0.005)], "barrel", thickness=0.008)
        kit.text_on_hull(b, surface, "56", side, -5.02, 0.44, 0.20, "white")
        for y in (-5.60, 6.72):
            for z in (0.03, 0.10, 0.17, 0.24):
                hull_plate(kit, b, surface, side, y, z, [(-0.014, -0.005), (0.014, -0.005), (0.014, 0.005),
                                                         (-0.014, 0.005)], "white", thickness=0.002)
        # doors on the deckhouse, waist, hangar and radar-house sides
        for y in (-2.35, -1.55, -0.62, 0.90, 1.70):
            wall_plate(kit, b, (side, 0, 0.094), (side * 0.485, y, 0.60), 0.055, 0.14, "door")
        wall_plate(kit, b, (side, 0, 0.06), (side * 0.333, 0.56, 0.60), 0.055, 0.14, "door")
        for y in (-1.95, -0.95, 1.30, 2.05):  # ventilation louvres
            wall_plate(kit, b, (side, 0, 0.094), (side * 0.481, y, 0.66), 0.11, 0.05, "dark", rim="wall")
        # the ventilator housing on this side of the waist: louvres on its outboard face
        wall_plate(kit, b, (side, 0, 0.094), (side * 0.216, -0.04 if side < 0 else 0.32, 0.80), 0.16, 0.04, "dark",
                   rim="wall")
        for y in (2.42, 2.78):
            wall_plate(kit, b, (side, 0, 0.07), (side * 0.507, y, 0.62), 0.055, 0.14, "door")
        wall_plate(kit, b, (side, 0, 0.10), (side * 0.405, -1.42 if side < 0 else -1.90, 0.88), 0.055, 0.14,
                   "door")
        # davits over the boats, whip antennas on the deckhouse sides
        for y in (-0.12, 0.36):
            b.beam((side * 0.33, y, 0.76), (side * 0.33, y, 0.88), 0.014, "rail")
            b.beam((side * 0.33, y, 0.88), (side * 0.52, y, 0.86), 0.014, "rail")
            b.beam((side * 0.515, y, 0.86), (side * 0.505, y, 0.60), 0.004, "dark")
        for (x0, y0, z0, h) in ((0.47, -2.55, 0.76, 0.40), (0.47, -0.45, 0.76, 0.46), (0.47, 1.25, 0.76, 0.40),
                                (0.49, 2.88, 0.86, 0.34)):
            b.beam((side * x0, y0, z0), (side * (x0 + 0.06), y0, z0 + h), 0.008, "mast")

        # chaff launchers by the forward stack, Harpoon racks on the fantail
        b.detail = False
        x = side * 0.37
        b.box(x - 0.035, x + 0.035, -1.06, -0.98, 0.75, 0.79, "dark")
        for dy in (-0.022, 0.0, 0.022):
            b.cylinder((x, -1.02 + dy, 0.785), (x + side * 0.03, -1.02 + dy, 0.83), 0.009, 0.009, 6, "barrel",
                       cap_category="dark")
        harpoon_rack(b, side * 0.38, 6.30, side, 0.50)
        b.detail = True

    # stern: lifeline across the transom, ensign staff
    bd = deck_half(t_at(6.90))
    b.railing([(-bd + 0.012, 6.90, 0.50), (bd - 0.012, 6.90, 0.50)], spacing=0.11)
    b.cylinder((0, 6.86, 0.49), (0, 6.88, 0.66), 0.006, 0.004, 6, "mast")

    # lifelines on the 01 level, the waist, the radar houses and the hangar roof
    roof = kit.inset_polygon(lvl01, 0.04)
    z = 0.76
    for side in (1, -1):
        b.railing([(side * roof[0][0], -0.32, z), (side * roof[0][0], roof[0][1], z),
                   (side * roof[5][0], roof[5][1], z), (0.0, roof[5][1], z)], spacing=0.10)
        b.railing([(side * 0.30, -0.30, z), (side * 0.30, 0.62, z)], spacing=0.10)
        b.railing([(side * 0.46, 0.64, z), (side * 0.46, 2.17, z)], spacing=0.10)
    for plan_, z_base, z_top in ((fplan, 0.76, 1.30), (aplan, 0.76, 1.28)):
        top = kit.inset_polygon(plan_, slope * (z_top - z_base) + 0.015)
        b.railing([(x, y, z_top) for x, y in top + top[:1]], height=0.045, spacing=0.10)
    htop = kit.inset_polygon(hangar, h_slope * 0.42 + 0.015)
    b.railing([(x, y, 0.86) for x, y in htop + htop[:1]], height=0.045, spacing=0.10)
    for side in (1, -1):
        b.railing([(side * 0.35, -2.43, 1.40), (side * 0.57, -2.43, 1.40)], height=0.04, spacing=0.10)
    b.detail = False

    return b.finish(NAME + "_base")


def build_flag(kit):
    """The ensign on the main mast's gaff: two-sided grid, map1 = map2 = 0..1 with u = 0 at the
    hoist (the flag shader's wave grows along map2's u)."""
    import bmesh
    import bpy
    y_hoist, z_top, width, height = 2.24, 2.19, 0.36, 0.24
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


# Flight deck: from the hangar's after face to the after missile cells, the landing spot on it.
FD_Y0, FD_Y1, FD_SPOT, FD_RADIUS = 2.96, 4.52, 3.98, 0.42


def procedural(nt_kit):
    """Albedo details the flat category colors can't give: boot topping, plate seams and
    weathering on the hull, the flight-deck markings and tie-downs, wall seams, window frames."""
    def sep_position(nt):
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        return sep

    def math_node(nt, op, a, b=None):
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

    def mix_color(nt, fac, base, color):
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(fac, mix.inputs["Factor"])
        nt.links.new(base, mix.inputs["A"])
        mix.inputs["B"].default_value = (*nt_kit.srgb(*color), 1.0)
        return mix.outputs["Result"]

    def scale(nt, base, k):
        sc = nt.nodes.new("ShaderNodeVectorMath")
        sc.operation = "SCALE"
        nt.links.new(base, sc.inputs[0])
        nt.links.new(k, sc.inputs["Scale"])
        return sc.outputs[0]

    def hull_albedo(nt, base):
        sep = sep_position(nt)
        out = base
        for limit, color in ((0.02, (32, 32, 34)), (-0.06, (112, 40, 34))):
            out = mix_color(nt, math_node(nt, "LESS_THAN", sep.outputs["Z"], limit), out, color)
        return out

    def deck_albedo(nt, base):
        sep = sep_position(nt)
        x, y = sep.outputs["X"], sep.outputs["Y"]
        dy = math_node(nt, "SUBTRACT", y, FD_SPOT)
        dist = math_node(nt, "SQRT", math_node(nt, "ADD", math_node(nt, "MULTIPLY", x, x),
                                               math_node(nt, "MULTIPLY", dy, dy)))
        ring = math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", dist, FD_RADIUS)),
                         0.012)
        line = math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", x), 0.009)
        cross = math_node(nt, "MULTIPLY", math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", dy), 0.008),
                          math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", x), 0.34))
        # the deck-edge lines bounding the landing area
        edge = math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE",
                                                   math_node(nt, "SUBTRACT", math_node(nt, "ABSOLUTE", x), 0.56)),
                         0.008)
        marks = math_node(nt, "MAXIMUM", math_node(nt, "MAXIMUM", ring, line), math_node(nt, "MAXIMUM", cross, edge))
        gate = math_node(nt, "MULTIPLY", math_node(nt, "GREATER_THAN", y, FD_Y0 + 0.02),
                         math_node(nt, "LESS_THAN", y, FD_Y1 - 0.03))
        return mix_color(nt, math_node(nt, "MULTIPLY", marks, gate), base, (205, 205, 198))

    def lines(nt, base, coord_fn, period_scale, width, shade):
        """Darken `base` where frac(coord * period_scale + 0.5) < width (the half period keeps
        a coordinate of 0, a flat roof's along_wall, off the line)."""
        sep = sep_position(nt)
        coord = coord_fn(nt, sep)
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "MULTIPLY_ADD"
        nt.links.new(coord, m.inputs[0])
        m.inputs[1].default_value = period_scale
        m.inputs[2].default_value = 0.5
        lt = math_node(nt, "LESS_THAN", math_node(nt, "FRACT", m.outputs[0]), width)
        k = nt.nodes.new("ShaderNodeMath")  # 1 - lt * (1 - shade)
        k.operation = "MULTIPLY_ADD"
        nt.links.new(lt, k.inputs[0])
        k.inputs[1].default_value = shade - 1.0
        k.inputs[2].default_value = 1.0
        return scale(nt, base, k.outputs[0])

    def axis(name):
        return lambda nt, sep: sep.outputs[name]

    def along_wall(nt, sep):
        """Distance along a wall, whatever way it faces: position . (-ny, nx). A flat roof
        (normal straight up) reads 0."""
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nrm = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], nrm.inputs[0])
        return math_node(nt, "SUBTRACT", math_node(nt, "MULTIPLY", sep.outputs["Y"], nrm.outputs["X"]),
                         math_node(nt, "MULTIPLY", sep.outputs["X"], nrm.outputs["Y"]))

    def hull_detail(nt, base):
        out = lines(nt, base, axis("Z"), 6.0, 0.07, 0.86)        # strakes, about 2 m apart
        out = lines(nt, out, axis("Y"), 1.3, 0.02, 0.86)         # plate butts
        sep = sep_position(nt)
        grime = nt.nodes.new("ShaderNodeMapRange")              # sea staining above the waterline
        nt.links.new(sep.outputs["Z"], grime.inputs["Value"])
        grime.inputs["From Min"].default_value = 0.02
        grime.inputs["From Max"].default_value = 0.13
        grime.inputs["To Min"].default_value = 0.72
        grime.inputs["To Max"].default_value = 1.0
        return hull_albedo(nt, scale(nt, out, grime.outputs[0]))

    def wall_detail(nt, base):
        out = lines(nt, base, axis("Z"), 10.0, 0.03, 0.88)
        return lines(nt, out, along_wall, 3.4, 0.012, 0.88)

    def glass_detail(nt, base):
        frame = nt.nodes.new("ShaderNodeRGB")
        frame.outputs[0].default_value = (*nt_kit.srgb(84, 88, 92), 1.0)
        sep = sep_position(nt)
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "MULTIPLY_ADD"
        nt.links.new(along_wall(nt, sep), m.inputs[0])
        m.inputs[1].default_value = 10.0  # about 1.3 m panes
        m.inputs[2].default_value = 0.5
        lt = math_node(nt, "LESS_THAN", math_node(nt, "FRACT", m.outputs[0]), 0.24)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(lt, mix.inputs["Factor"])
        nt.links.new(base, mix.inputs["A"])
        nt.links.new(frame.outputs[0], mix.inputs["B"])
        return mix.outputs["Result"]

    def panel_detail(nt, base):
        """The radar face's array of elements: a fine grid."""
        out = lines(nt, base, axis("Z"), 22.0, 0.10, 0.86)
        return lines(nt, out, along_wall, 22.0, 0.10, 0.86)

    def door_detail(nt, base):
        return lines(nt, base, axis("Z"), 60.0, 0.25, 0.86)

    def deck_detail(nt, base):
        out = deck_albedo(nt, base)
        # tie-down points on the flight deck: dots on a grid
        sep = sep_position(nt)
        prod = None
        for name in ("X", "Y"):
            lt = math_node(nt, "LESS_THAN", math_node(nt, "FRACT", math_node(nt, "MULTIPLY", sep.outputs[name], 12.0)),
                           0.13)
            prod = lt if prod is None else math_node(nt, "MULTIPLY", prod, lt)
        gate = math_node(nt, "MULTIPLY", math_node(nt, "GREATER_THAN", sep.outputs["Y"], FD_Y0 + 0.02),
                         math_node(nt, "LESS_THAN", sep.outputs["Y"], FD_Y1 - 0.03))
        k = nt.nodes.new("ShaderNodeMath")
        k.operation = "MULTIPLY_ADD"
        nt.links.new(math_node(nt, "MULTIPLY", prod, gate), k.inputs[0])
        k.inputs[1].default_value = -0.45
        k.inputs[2].default_value = 1.0
        return scale(nt, out, k.outputs[0])

    return {("hull", "albedo"): hull_detail, ("deck", "albedo"): deck_detail, ("wall", "albedo"): wall_detail,
            ("glass", "albedo"): glass_detail, ("door", "albedo"): door_detail, ("panel", "albedo"): panel_detail}
