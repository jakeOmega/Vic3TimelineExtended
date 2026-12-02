"""Modern guided-missile destroyer (issue #2228's proof of concept).

Proportions follow a flight IIA Arleigh Burke at about 16 m to the unit, kept to the
length of vanilla's destroyer (9.6 units) so the destroyer's foam and damage effects,
which the fleet entity block reuses, still fit: flared hull with a raked bow and a
transom stern; an angular deckhouse with four radar faces; a raked mast; two stacks;
forward and aft missile cells; a hangar and a flight deck.

Weapons and aircraft are not part of the base, so one base serves three ship types, told apart
by what stands on its locators (``VARIANTS``, and ``MODELS`` in gen_fleet_entities.py). All three
mount the 127 mm gun forward. The guided missile ship (``ship_type_guided_missile_ship``) has a
close-in gun before the bridge and one on the hangar; the ASW destroyer
(``ship_type_asw_destroyer``) has them too, and adds triple torpedo tubes on the main deck
either side of the after missile cells and a helicopter on the flight deck; the pulsed laser
escort (``ship_type_pulsed_laser_escort``) mounts a laser turret on each close-in gun's place.
The parts come from ``weapons_modern`` and ``aircraft_modern``.
"""

from __future__ import annotations

import math

NAME = "te_destroyer_modern"
# Below this share of the screen (vanilla's destroyer switches its first LOD at 16) the base
# drops its detail faces; the asset's lod_percentages must say the same.
LOD_PERCENT = [16.0]
LENGTH = 9.6
Y_BOW = -4.8
CAMBER = 0.012

# Locators on the base mesh, (x, y, z) or (x, y, z, yaw degrees: 180 faces aft). root
# carries the hull (armor slot); the rest carry weapons and, on the ASW destroyer, the
# helicopter, all facing the bow. +x is port. ciws_fore and ciws_aft carry a laser turret on
# the pulsed laser escort. The torpedo tubes stand on the open main deck between the after
# missile cells and the rails, resting fore and aft as a destroyer's Mk 32 tubes do; the
# starboard set trains outboard to fire, its muzzle over the side. The helicopter stands on
# the painted landing circle (y 4.20), its rotor 0.10 clear of the hangar's after face.
LOCATORS = {
    "root": (0.0, 0.0, 0.0),
    "loc_figurehead": (0.0, -4.78, 0.63),
    "gun_fore": (0.0, -3.30, 0.489),
    "ciws_fore": (0.0, -2.14, 0.70),
    "ciws_aft": (0.0, 3.10, 0.80),
    "tube_l": (0.38, 2.20, 0.404),
    "tube_r": (-0.38, 2.20, 0.404),
    "heli_deck": (0.0, 4.20, 0.411),
}
# Which part stands on which locator while the ship is baked (ambient occlusion only): the
# mounts all three ship types share. The close-in guns' places carry lasers on the laser escort,
# so neither part's shadow is baked under them.
MOUNTS = {"gun_fore": "te_gun_naval_127"}
# Each ship type's mounts, for --preview (gen_fleet_entities.MODELS says what the game mounts).
_CIWS_PAIR = {"ciws_fore": "te_ciws", "ciws_aft": "te_ciws"}
VARIANTS = {
    "guided_missile": {**MOUNTS, **_CIWS_PAIR},
    "asw": {**MOUNTS, **_CIWS_PAIR, "tube_l": "te_torpedo_tubes", "tube_r": "te_torpedo_tubes",
            "heli_deck": "te_helicopter"},
    "laser": {**MOUNTS, "ciws_fore": "te_laser_turret", "ciws_aft": "te_laser_turret"},
}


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


def harpoon_rack(b, y, side):
    """Four canisters, 2 x 2, pointing outboard to `side` and raised 12 degrees."""
    z0 = 0.82
    b.box(-0.10, 0.10, y - 0.05, y + 0.05, 0.80, z0, "dark")
    for dy in (-0.022, 0.022):
        for dz in (0.0, 0.044):
            b.cylinder((-side * 0.10, y + dy, z0 + 0.02 + dz), (side * 0.13, y + dy, z0 + 0.069 + dz),
                       0.019, 0.019, 10, "gun", cap_category="dark")


def build_base(kit, hull):
    b = kit.Builder()
    surface = kit.Surface(hull)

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

    # ---- detail ----------------------------------------------------------------------
    # Faces built while b.detail is True are small fittings: LOD 1 drops them and the atlas
    # gives them little room (blender_kit.unwrap_atlas). Parts big enough to read from afar
    # are built with it False.
    from mathutils import Vector
    b.detail = True

    for side in (1, -1):
        # bow bulwark, then lifelines along the main deck to the hangar's after face
        bulwark(b, side, -4.74, -4.20, 0.04)
        b.railing(deck_edge(side, -4.20, 3.60))
        # flight-deck safety nets, sloping outboard
        pts = [Vector(p) for p in deck_edge(side, 3.62, 4.78, inset=0.0, step=0.1)]
        out = Vector((side * 0.06, 0, -0.015))
        for a, c in zip(pts, pts[1:]):
            b.face([b.vert(a), b.vert(c), b.vert(c + out), b.vert(a + out)], "dark", want=(0, 0, 1))
        # bollards
        for y in (-4.0, -3.0, -1.4, 0.6, 2.2, 4.2):
            x = side * (deck_half(t_at(y)) - 0.07)
            for dy in (-0.025, 0.025):
                b.cylinder((x, y + dy, deck_at(y) - 0.005), (x, y + dy, deck_at(y) + 0.025), 0.011, 0.011, 8,
                           "dark")
        # anchor windlasses and their cables to the hawse pipes
        zc = deck_at(-4.05)
        b.cylinder((side * 0.07, -4.05, zc - 0.01), (side * 0.07, -4.05, zc + 0.03), 0.028, 0.024, 12, "dark")
        b.beam((side * 0.07, -4.05, zc + 0.006), (side * 0.085, -4.42, deck_at(-4.42) + 0.006), 0.012, "dark")
        b.cylinder((side * 0.085, -4.42, deck_at(-4.42) - 0.005), (side * 0.085, -4.42, deck_at(-4.42) + 0.004),
                   0.016, 0.016, 10, "dark")
        # anchor in its hawse pocket, hull number, draft marks
        hull_plate(kit, b, surface, side, -4.18, 0.47, kit.octagon(0.04), "dark")
        hull_plate(kit, b, surface, side, -4.18, 0.47, [(-0.006, -0.03), (0.006, -0.03), (0.006, 0.025),
                                                        (-0.006, 0.025)], "barrel", thickness=0.007)
        hull_plate(kit, b, surface, side, -4.18, 0.44, [(-0.026, -0.006), (0.026, -0.006), (0.026, 0.004),
                                                        (-0.026, 0.004)], "barrel", thickness=0.007)
        kit.text_on_hull(b, surface, "71", side, -3.72, 0.35, 0.15, "white")
        for y in (-4.28, 4.62):
            for z in (0.03, 0.09, 0.15, 0.21):
                hull_plate(kit, b, surface, side, y, z, [(-0.012, -0.004), (0.012, -0.004), (0.012, 0.004),
                                                         (-0.012, 0.004)], "white", thickness=0.002)
        # doors on the deckhouse, hangar and bridge sides
        for y in (-1.45, -0.35, 0.55, 1.45):
            wall_plate(kit, b, (side, 0, 0.094), (side * 0.4516, y, 0.47), 0.05, 0.12, "door")
        for y in (2.80, 3.45):
            wall_plate(kit, b, (side, 0, 0.07), (side * 0.464, y, 0.47), 0.05, 0.12, "door")
        wall_plate(kit, b, (side, 0, 0.125), (side * 0.385, -1.25, 0.78), 0.05, 0.12, "door")
        # chaff launchers by the bridge, torpedo tubes on the after deck
        b.detail = False
        x = side * 0.33
        b.box(x - 0.03, x + 0.03, -1.925, -1.875, 0.69, 0.73, "dark")
        for dy in (-0.015, 0.0, 0.015):
            b.cylinder((x, -1.90 + dy, 0.725), (x + side * 0.03, -1.90 + dy, 0.77), 0.008, 0.008, 6, "barrel",
                       cap_category="dark")
        b.cylinder((side * 0.42, 1.82, 0.39), (side * 0.42, 1.82, 0.43), 0.022, 0.018, 8, "dark")
        for dy, dz in ((-0.015, 0.0), (0.015, 0.0), (0.0, 0.026)):
            b.cylinder((side * 0.35, 1.86 + dy, 0.445 + dz), (side * 0.52, 1.78 + dy, 0.445 + dz), 0.012, 0.012,
                       8, "gun", cap_category="dark")
        # boat davits, satellite-communication domes, whip antennas
        b.detail = True
        for y in (0.42, 0.70):
            b.beam((side * 0.40, y, 0.70), (side * 0.40, y, 0.86), 0.012, "rail")
            b.beam((side * 0.40, y, 0.86), (side * 0.30, y, 0.86), 0.012, "rail")
        x = side * 0.32
        b.detail = False
        b.cylinder((x, 1.12, 0.69), (x, 1.12, 0.80), 0.025, 0.022, 8, "wall")
        b.cylinder((x, 1.12, 0.80), (x, 1.12, 0.83), 0.055, 0.055, 16, "white", caps=(True, False))
        b.dome((x, 1.12, 0.83), 0.055, 0.05, 16, 4, "white")
        b.detail = True
        for (x0, y0, z0, h) in ((0.42, -0.45, 0.70, 0.42), (0.43, 1.30, 0.70, 0.36), (0.42, 3.55, 0.80, 0.34)):
            b.beam((side * x0, y0, z0), (side * (x0 + 0.06), y0, z0 + h), 0.007, "mast")

    # flight-deck safety net across the stern
    t_end = t_at(4.78)
    bd = deck_half(t_end)
    a, c = Vector((-bd, 4.78, deck_z(t_end))), Vector((bd, 4.78, deck_z(t_end)))
    out = Vector((0, 0.06, -0.015))
    b.face([b.vert(a), b.vert(c), b.vert(c + out), b.vert(a + out)], "dark", want=(0, 0, 1))

    # lifelines on the 01 level, the bridge roof and the hangar roof
    roof = kit.inset_polygon(lvl01, 0.04)  # (0.42,-1.99) (0.42,1.66) (-0.42,1.66) (-0.42,-1.99) (-0.26,-2.27) ...
    z = 0.70
    for side in (1, -1):
        b.railing([(side * roof[0][0], -0.55, z), (side * roof[0][0], roof[1][1], z), (0.0, roof[1][1], z)])
        b.railing([(side * roof[0][0], -1.70, z), (side * roof[0][0], roof[0][1], z),
                   (side * roof[5][0], roof[5][1], z), (0.0, roof[5][1], z)])
    top = kit.inset_polygon(plan, slope * 0.48 + 0.015)
    b.railing([(x, y, 1.18) for x, y in top + top[:1]], height=0.045)
    htop = kit.inset_polygon(hangar, h_slope * 0.42 + 0.015)
    b.railing([(x, y, 0.80) for x, y in htop + htop[:1]], height=0.045)

    # between the stacks: a small deckhouse carrying two Harpoon racks
    b.detail = False
    b.box(-0.22, 0.22, 0.24, 0.86, 0.69, 0.80, "wall", top_category="roof", inset=0.01)
    harpoon_rack(b, 0.40, 1)
    harpoon_rack(b, 0.70, -1)

    # mast: lower yard, navigation radar, electronic-support pods on the upper yard
    b.box(-0.22, 0.22, -1.08, -1.058, 1.44, 1.458, "mast")
    b.box(-0.05, 0.05, -1.27, -1.14, 1.395, 1.41, "mast", top_category="roof")
    b.cylinder((0, -1.22, 1.41), (0, -1.22, 1.43), 0.012, 0.012, 6, "dark")
    b.box(-0.13, 0.13, -1.232, -1.212, 1.43, 1.455, "dark")
    for x in (-0.30, 0.30):
        b.box(x - 0.018, x + 0.018, -1.04, -1.005, 1.715, 1.75, "white")
    # stack exhaust pipes
    for yc in (-0.16 + 0.035, 1.175 + 0.035):
        for x in (-0.11, -0.05, 0.05, 0.11):
            b.cylinder((x, yc, 1.06), (x, yc + 0.01, 1.10), 0.022, 0.022, 8, "dark")
    b.detail = False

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

    def lines(nt, base, coord_fn, period_scale, width, shade):
        """Darken `base` where frac(coord * period_scale + 0.5) < width (the half period keeps
        a coordinate of 0, a flat roof's along_wall, off the line)."""
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        coord = coord_fn(nt, sep)
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "MULTIPLY_ADD"
        nt.links.new(coord, m.inputs[0])
        m.inputs[1].default_value = period_scale
        m.inputs[2].default_value = 0.5
        fr = nt.nodes.new("ShaderNodeMath")
        fr.operation = "FRACT"
        nt.links.new(m.outputs[0], fr.inputs[0])
        lt = nt.nodes.new("ShaderNodeMath")
        lt.operation = "LESS_THAN"
        nt.links.new(fr.outputs[0], lt.inputs[0])
        lt.inputs[1].default_value = width
        k = nt.nodes.new("ShaderNodeMath")  # 1 - lt * (1 - shade)
        k.operation = "MULTIPLY_ADD"
        nt.links.new(lt.outputs[0], k.inputs[0])
        k.inputs[1].default_value = shade - 1.0
        k.inputs[2].default_value = 1.0
        out = nt.nodes.new("ShaderNodeVectorMath")
        out.operation = "SCALE"
        nt.links.new(base, out.inputs[0])
        nt.links.new(k.outputs[0], out.inputs["Scale"])
        return out.outputs[0]

    def axis(name):
        return lambda nt, sep: sep.outputs[name]

    def along_wall(nt, sep):
        """Distance along a wall, whatever way it faces: position . (-ny, nx). A flat roof
        (normal straight up) reads 0."""
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nrm = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], nrm.inputs[0])
        a = nt.nodes.new("ShaderNodeMath")
        a.operation = "MULTIPLY"
        nt.links.new(sep.outputs["Y"], a.inputs[0])
        nt.links.new(nrm.outputs["X"], a.inputs[1])
        c = nt.nodes.new("ShaderNodeMath")
        c.operation = "MULTIPLY"
        nt.links.new(sep.outputs["X"], c.inputs[0])
        nt.links.new(nrm.outputs["Y"], c.inputs[1])
        d = nt.nodes.new("ShaderNodeMath")
        d.operation = "SUBTRACT"
        nt.links.new(a.outputs[0], d.inputs[0])
        nt.links.new(c.outputs[0], d.inputs[1])
        return d.outputs[0]

    def hull_detail(nt, base):
        out = lines(nt, base, axis("Z"), 9.0, 0.035, 0.84)       # strakes
        out = lines(nt, out, axis("Y"), 1.6, 0.010, 0.86)        # plate butts
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        grime = nt.nodes.new("ShaderNodeMapRange")              # sea staining above the waterline
        nt.links.new(sep.outputs["Z"], grime.inputs["Value"])
        grime.inputs["From Min"].default_value = 0.02
        grime.inputs["From Max"].default_value = 0.11
        grime.inputs["To Min"].default_value = 0.72
        grime.inputs["To Max"].default_value = 1.0
        sc = nt.nodes.new("ShaderNodeVectorMath")
        sc.operation = "SCALE"
        nt.links.new(out, sc.inputs[0])
        nt.links.new(grime.outputs[0], sc.inputs["Scale"])
        return hull_albedo(nt, sc.outputs[0])

    def wall_detail(nt, base):
        out = lines(nt, base, axis("Z"), 12.0, 0.03, 0.88)
        return lines(nt, out, along_wall, 4.0, 0.012, 0.88)

    def glass_detail(nt, base):
        frame = nt.nodes.new("ShaderNodeRGB")
        frame.outputs[0].default_value = (*nt_kit.srgb(84, 88, 92), 1.0)
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        d = along_wall(nt, sep)
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "MULTIPLY_ADD"
        nt.links.new(d, m.inputs[0])
        m.inputs[1].default_value = 15.0
        m.inputs[2].default_value = 0.5
        fr = nt.nodes.new("ShaderNodeMath")
        fr.operation = "FRACT"
        nt.links.new(m.outputs[0], fr.inputs[0])
        lt = nt.nodes.new("ShaderNodeMath")
        lt.operation = "LESS_THAN"
        nt.links.new(fr.outputs[0], lt.inputs[0])
        lt.inputs[1].default_value = 0.24
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(lt.outputs[0], mix.inputs["Factor"])
        nt.links.new(base, mix.inputs["A"])
        nt.links.new(frame.outputs[0], mix.inputs["B"])
        return mix.outputs["Result"]

    def door_detail(nt, base):
        return lines(nt, base, axis("Z"), 70.0, 0.25, 0.86)

    def deck_detail(nt, base):
        out = deck_albedo(nt, base)
        # tie-down points on the flight deck: dots on a grid
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        prod = None
        for name in ("X", "Y"):
            m = nt.nodes.new("ShaderNodeMath")
            m.operation = "MULTIPLY"
            nt.links.new(sep.outputs[name], m.inputs[0])
            m.inputs[1].default_value = 14.0
            fr = nt.nodes.new("ShaderNodeMath")
            fr.operation = "FRACT"
            nt.links.new(m.outputs[0], fr.inputs[0])
            lt = nt.nodes.new("ShaderNodeMath")
            lt.operation = "LESS_THAN"
            nt.links.new(fr.outputs[0], lt.inputs[0])
            lt.inputs[1].default_value = 0.13
            if prod is None:
                prod = lt.outputs[0]
            else:
                mm = nt.nodes.new("ShaderNodeMath")
                mm.operation = "MULTIPLY"
                nt.links.new(prod, mm.inputs[0])
                nt.links.new(lt.outputs[0], mm.inputs[1])
                prod = mm.outputs[0]
        gate = nt.nodes.new("ShaderNodeMath")
        gate.operation = "GREATER_THAN"
        nt.links.new(sep.outputs["Y"], gate.inputs[0])
        gate.inputs[1].default_value = 3.66
        g2 = nt.nodes.new("ShaderNodeMath")
        g2.operation = "MULTIPLY"
        nt.links.new(prod, g2.inputs[0])
        nt.links.new(gate.outputs[0], g2.inputs[1])
        k = nt.nodes.new("ShaderNodeMath")
        k.operation = "MULTIPLY_ADD"
        nt.links.new(g2.outputs[0], k.inputs[0])
        k.inputs[1].default_value = -0.45
        k.inputs[2].default_value = 1.0
        sc = nt.nodes.new("ShaderNodeVectorMath")
        sc.operation = "SCALE"
        nt.links.new(out, sc.inputs[0])
        nt.links.new(k.outputs[0], sc.inputs["Scale"])
        return sc.outputs[0]

    return {("hull", "albedo"): hull_detail, ("deck", "albedo"): deck_detail, ("wall", "albedo"): wall_detail,
            ("glass", "albedo"): glass_detail, ("door", "albedo"): door_detail}
