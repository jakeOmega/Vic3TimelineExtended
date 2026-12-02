"""Modern amphibious assault ship (issue #2228): an LHD or LHA of the Wasp and America classes.

Drawn at the length of vanilla's troop ship (10.1 units, about 25 m to the unit), whose
foam, damage effects and decals the fleet entity block keeps: a slab-sided hull under a
full-length flight deck with a squared-off bow; an island to starboard amidships with the
bridge, primary flight control, a radar tower with four faces, a mast, a funnel and the hull
number; two deck-edge elevators over their hangar openings; a stern gate for the well deck;
sponsons for the close-in weapons; catwalks with rails along the deck edges. The flight-deck
markings (landing spots and their numbers, lineup lines, the foul line, the edge lines, the
elevator outlines) are painted in ``procedural``.

Nothing that turns or flies is part of the base. Launchers, close-in guns and lasers stand
on the ``mount_*`` locators; the static aircraft on ``air_01`` .. ``air_09``, numbered in the
order the ship types fill them as their levels rise, and the tiltrotors, which take the whole
deck's width, on the centreline at ``air_10`` .. ``air_12``. Five ship types share the model and
differ only by what they mount: their ``MODELS`` entries in gen_fleet_entities.py, and
``VARIANTS`` below for the previews.
"""

from __future__ import annotations

import math

NAME = "te_amphibious_modern"
# Below this share of the screen the base drops its detail faces (rails, lettering, small
# fittings); the asset's lod_percentages must say the same.
LOD_PERCENT = [16.0]
LENGTH = 10.10
Y_BOW = -5.10          # the flight deck's forward edge
Y_STERN = Y_BOW + LENGTH
DECK = 0.78            # the flight deck, flat from bow to stern
LIP = 0.05             # the flight deck's edge drops this far before the hull's flare starts

# The island, to starboard (-x): level 1 from the deck, level 2, then the bridge.
ISL_IN, ISL_OUT = -0.47, -0.88
ISL_FORE, ISL_AFT = -1.00, 1.12
L1_TOP, L2_TOP, BRIDGE_TOP = 1.10, 1.36, 1.58

# The landing spots on the port side of the deck, numbered 1 to 6 from the bow, and the
# parking places to starboard, forward and aft of the island.
SPOT_X = 0.26
SPOTS = [-4.10, -2.60, -1.10, 0.40, 1.90, 3.40]
PARK_X = -0.28         # a parked helicopter's rotor (radius 0.41) stays inside the deck edge
PARKING = [-3.35, 2.65, 4.15]
PARK_YAW = 30.0        # parked aircraft angled, noses toward port and the bow
# Tiltrotors (1.22 across their rotors) fit only on the centreline, clear of the island and of
# the spot line's aircraft; a type that carries one leaves the spot beside it empty.
TILT = [-2.30, 3.40, 4.45]

# Deck-edge elevators (side, y0, y1), outboard of the deck edge out to |x| = ELEV_OUT.
ELEVATORS = [(1, -0.35, 0.40), (-1, 1.55, 2.25)]
ELEV_OUT = 0.99
# Sponsons below the deck edge for the turned mounts: locator -> (side, y0, y1, z of the top).
SPONSONS = {
    "mount_bow_s": (-1, -3.95, -3.45, 0.60),
    "mount_bow_p": (1, -4.05, -3.55, 0.60),
    "mount_mid_p": (1, -2.15, -1.70, 0.62),
    "mount_mid_s": (-1, 3.00, 3.45, 0.62),
    "mount_stern_p": (1, 4.25, 4.75, 0.60),
    "mount_stern_s": (-1, 4.30, 4.80, 0.60),
}
SPONSON_OUT = 0.94

# Locators on the base mesh, (x, y, z) or (x, y, z, yaw degrees: 180 faces aft). root
# carries the hull (armor slot). The mounts on the starboard sponsons and the island train
# to starboard in battle; the port ones stay still (disabled), as vanilla's troop ship's port
# guns do. The air_* locators carry static aircraft.
LOCATORS = {
    "root": (0.0, 0.0, 0.0),
    "mount_bow_s": (-0.80, -3.70, 0.60),
    "mount_bow_p": (0.80, -3.80, 0.60),
    "mount_mid_p": (0.81, -1.93, 0.62),
    "mount_mid_s": (-0.81, 3.22, 0.62),
    "mount_stern_p": (0.80, 4.50, 0.60, 180.0),
    "mount_stern_s": (-0.80, 4.55, 0.60, 180.0),
    "mount_island_f": (-0.67, -0.80, L1_TOP),
    "mount_island_a": (-0.67, 0.97, L1_TOP, 180.0),
    "air_01": (SPOT_X, SPOTS[1], DECK),
    "air_02": (SPOT_X, SPOTS[3], DECK),
    "air_03": (SPOT_X, SPOTS[5], DECK),
    "air_04": (PARK_X, PARKING[0], DECK, PARK_YAW),
    "air_05": (SPOT_X, SPOTS[2], DECK),
    "air_06": (SPOT_X, SPOTS[4], DECK),
    "air_07": (PARK_X, PARKING[1], DECK, PARK_YAW),
    "air_08": (SPOT_X, SPOTS[0], DECK),
    "air_09": (PARK_X, PARKING[2], DECK, PARK_YAW),
    "air_10": (0.0, TILT[0], DECK),
    "air_11": (0.0, TILT[1], DECK),
    "air_12": (0.0, TILT[2], DECK),
}

# Which part stands on which locator while the ship is baked (ambient occlusion only), and
# in the default preview: on each weapon locator the part most of the types mount there, no
# aircraft (their shadows would bake onto the deck of the types that carry none there).
_RAM, _CIWS, _LASER, _GUN = "te_ram_launcher", "te_ciws", "te_laser_turret", "te_gun_naval_127"
_HELO, _JET, _TILT, _UAV = "te_helicopter", "te_jet_fighter", "te_tiltrotor", "te_uav"
MOUNTS = {"mount_bow_s": _RAM, "mount_bow_p": _RAM, "mount_mid_p": _CIWS, "mount_mid_s": _CIWS,
          "mount_stern_p": _CIWS, "mount_stern_s": _CIWS, "mount_island_f": _CIWS, "mount_island_a": _CIWS}

# Each ship type's mounts and aircraft at its highest level, for build_ship_model.py
# --preview. The levels and fire angles are the MODELS entries in gen_fleet_entities.py.
VARIANTS = {
    "assault": {"mount_bow_s": _RAM, "mount_stern_s": _CIWS, "mount_island_f": _CIWS, "mount_bow_p": _RAM,
                "mount_island_a": _RAM, "mount_stern_p": _CIWS,
                "air_01": _HELO, "air_02": _HELO, "air_03": _HELO, "air_04": _HELO, "air_05": _HELO,
                "air_06": _HELO, "air_07": _HELO},
    "marine": {"mount_bow_s": _RAM, "mount_stern_s": _RAM, "mount_island_f": _CIWS, "mount_island_a": _CIWS,
               "mount_bow_p": _CIWS, "mount_stern_p": _RAM, "mount_mid_s": _CIWS, "mount_mid_p": _CIWS,
               "air_01": _JET, "air_02": _HELO, "air_03": _JET, "air_04": _HELO, "air_05": _HELO,
               "air_06": _JET, "air_07": _HELO, "air_08": _JET},
    "seabase": {"mount_island_f": _CIWS, "mount_stern_s": _CIWS,
                "air_10": _TILT, "air_02": _HELO, "air_11": _TILT, "air_05": _HELO},
    "fast": {"mount_bow_s": _GUN, "air_03": _HELO},
    "orbital": {"mount_bow_s": _RAM, "mount_stern_s": _CIWS, "mount_island_f": _LASER,
                "mount_island_a": _LASER, "mount_mid_s": _LASER, "mount_bow_p": _RAM, "mount_mid_p": _LASER,
                "mount_stern_p": _CIWS,
                "air_10": _TILT, "air_02": _JET, "air_11": _TILT, "air_04": _HELO, "air_05": _UAV,
                "air_06": _JET, "air_07": _UAV, "air_08": _JET, "air_12": _TILT},
}


# --- hull lines ---------------------------------------------------------------------------

def t_at(y):
    return (y - Y_BOW) / LENGTH


def deck_half(t):
    """Half-width of the flight deck: a squared-off bow with rounded corners, then straight."""
    if t < 0.10:
        return 0.42 + 0.28 * (1.0 - (1.0 - max(t, 0.0) / 0.10) ** 2)
    return 0.70


def waterline_half(t):
    if t < 0.40:
        return 0.64 * math.sin(max(t, 0.0) / 0.40 * math.pi / 2) ** 1.2
    if t <= 0.85:
        return 0.64
    return 0.64 - 0.04 * ((t - 0.85) / 0.15) ** 2


def keel_z(t):
    """Flat keel, rising toward the transom (the well deck sits low in the stern)."""
    if t > 0.80:
        return -0.32 + 0.26 * ((t - 0.80) / 0.20) ** 1.6
    return -0.32


def rake(t):
    """Aft shift per unit of depth below the deck: the raked stem under the flight deck."""
    return 0.42 * (1.0 - t / 0.22) ** 2 if t < 0.22 else 0.0


def fullness(t):
    """Superellipse exponent of the underwater section: fine forward, boxy amidships."""
    return 2.0 + 2.5 * min(1.0, t / 0.35)


def half_at(y):
    return deck_half(t_at(y))


def build_hull(kit):
    b = kit.Builder()
    stations = 66
    n_above, n_below = 5, 6
    i_wl = n_above + 1  # the waterline's index in a station's port profile
    rings = []
    for i in range(stations):
        s = i / (stations - 1)
        t = 0.55 * s + 0.45 * (1 - math.cos(s * math.pi / 2))  # denser toward the bow
        y0 = Y_BOW + t * LENGTH
        bd, bw, zk = deck_half(t), waterline_half(t), keel_z(t)
        n, r = fullness(t), rake(t)
        zl = DECK - LIP
        prof = [(bd, DECK), (bd - 0.004, zl)]  # port side: deck edge, lip, flare, waterline, keel
        for k in range(n_above - 1, 0, -1):
            u = k / n_above
            prof.append((bw + (bd - 0.004 - bw) * u ** 0.8, zl * u))
        for k in range(n_below + 1):
            th = (math.pi / 2) * (1 - k / n_below)
            prof.append((bw * math.sin(th) ** (2 / n), zk * math.cos(th) ** (2 / n)))
        ring_xz = prof + [(-x, z) for x, z in reversed(prof[:-1])]
        verts = [b.vert((x, y0 + r * (DECK - z), z)) for x, z in ring_xz]
        centre = b.vert((0.0, y0, DECK))
        rings.append((verts, centre))

    for (ra, ca), (rb, cb) in zip(rings, rings[1:]):
        # ring order (port deck edge -> keel -> starboard deck edge) x aft winds every side
        # quad outward by construction
        for j in range(len(ra) - 1):
            b.face([ra[j], ra[j + 1], rb[j + 1], rb[j]], "hull", smooth=j > 0 and j < len(ra) - 2)
        b.face([ra[0], rb[0], cb, ca], "deck", want=(0, 0, 1))
        b.face([ca, cb, rb[-1], ra[-1]], "deck", want=(0, 0, 1))
    # the bow's face under the flight deck's forward edge: the above-water part of the first
    # station (its underwater points all lie on the stem), flat because the rake is linear
    verts, centre = rings[0]
    m = len(verts)
    b.face(verts[:i_wl + 1] + verts[m - i_wl:] + [centre], "hull", want=(0, -1, 0))
    # the transom
    verts, centre = rings[-1]
    b.face(verts + [centre], "hull", want=(0, 1, 0))
    obj = b.finish(NAME + "_hull")

    # second UV set: the side projection the hull damage shader reads. Vanilla's troop ship
    # is no straight projection (pdx_mesh_names.py --damage-uv); these are its best fits.
    # map1 first, so the atlas unwrap lands on UV set 0.
    obj.data.uv_layers.new(name="map1")
    uv2 = obj.data.uv_layers.new(name="map2")
    obj.data.uv_layers.active_index = 0
    mesh = obj.data
    for poly in mesh.polygons:
        is_deck = poly.normal.z > 0.9
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            u = 0.5218 - 0.0668 * co.y
            v_pdx = 0.3192 + 0.3151 * abs(co.x) if is_deck else 0.6656 - 0.0809 * co.z
            uv2.data[li].uv = (u, 1.0 - v_pdx)
    return obj


# --- helpers ------------------------------------------------------------------------------

def deck_edge(side, y0, y1, out=0.0, step=0.08, z=DECK):
    """Points along the flight deck's edge on one side (+1 port, -1 starboard), `out`
    outboard of it."""
    n = max(2, int(abs(y1 - y0) / step) + 1)
    pts = []
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1)
        pts.append((side * (half_at(y) + out), y, z))
    return pts


def hull_x(surface, side, y, z):
    """|x| of the hull's side at (y, z), or None off the hull."""
    loc, _ = surface.side_point(side, y, z)
    return None if loc is None else abs(loc.x)


def wall_plate(b, normal, centre, w, h, category, rim="dark", thickness=0.003):
    """A rectangular plate (door, hatch) flat on a wall whose outward normal is `normal`."""
    from mathutils import Vector
    n = Vector(normal).normalized()
    v = (Vector((0, 0, 1)) - n * n.z).normalized()
    u = v.cross(n)
    b.plate(Vector(centre) + n * 0.001, u, v,
            [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], thickness, category,
            rim_category=rim)


def hull_plate(b, surface, side, y, z, outline, category, thickness=0.003, rim=None):
    """A plate on the hull side, its axes taken from the hull's surface there."""
    from mathutils import Vector
    loc, n = surface.side_point(side, y, z)
    if loc is None:
        return
    v = (Vector((0, 0, 1)) - n * n.z).normalized()
    u = v.cross(n)
    b.plate(loc + n * 0.002, u, v, outline, thickness, category, rim_category=rim)


def rect(w, h):
    return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]


def wall_panel(kit, b, plan, side, z_base, slope, zc, half_w, half_h, category="panel"):
    """A flat radar face on wall `side` of a sloped prism, centred at height zc."""
    from mathutils import Vector
    n = len(plan)
    lo_a, lo_b = Vector(plan[side]), Vector(plan[(side + 1) % n])
    inset_plan = kit.inset_polygon(plan, slope * (zc - z_base))
    ia, ib = Vector(inset_plan[side]), Vector(inset_plan[(side + 1) % n])
    mid = (ia + ib) / 2
    along = (lo_b - lo_a).normalized()
    outward = Vector((along.y, -along.x))
    up = Vector((-outward.x * slope, -outward.y * slope, 1.0)).normalized()
    centre = Vector((mid.x, mid.y, zc)) + Vector((outward.x, outward.y, 0)) * 0.002
    b.plate(centre, Vector((along.x, along.y, 0.0)), up, rect(2 * half_w, 2 * half_h), 0.012, category,
            rim_category="wall")


def text_on_wall(b, text, side, x_wall, y_centre, z_centre, size, category, offset=0.003):
    """Lettering on a vertical wall in the plane x = x_wall facing `side` (+1 port, -1
    starboard). Reads left to right from outside, as blender_kit.text_on_hull does."""
    import bpy
    curve = bpy.data.curves.new("te_text", "FONT")
    curve.body = text
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    tmp = bpy.data.objects.new("te_text", curve)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    ev = tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = ev.to_mesh()
    verts = [b.vert((x_wall + side * offset, y_centre + side * v.co.x, z_centre + v.co.y)) for v in mesh.vertices]
    old, b.detail = b.detail, True
    for poly in mesh.polygons:
        b.face([verts[i] for i in poly.vertices], category, want=(side, 0, 0))
    b.detail = old
    ev.to_mesh_clear()
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(curve)


def director(b, x, y, z, facing):
    """A fire-control director: pedestal plus a dish looking along `facing` (+1 aft, -1 fore)."""
    b.cylinder((x, y, z - 0.01), (x, y, z + 0.06), 0.03, 0.026, 10, "wall")
    b.cylinder((x, y, z + 0.09), (x, y + 0.018 * facing, z + 0.09), 0.05, 0.045, 14, "white",
               cap_category="white")


def satcom(b, x, y, z, r=0.05):
    b.cylinder((x, y, z - 0.01), (x, y, z + 0.08), 0.022, 0.02, 8, "wall")
    b.cylinder((x, y, z + 0.08), (x, y, z + 0.10), r, r, 16, "white", caps=(True, False))
    b.dome((x, y, z + 0.10), r, r * 0.9, 16, 4, "white")


# --- superstructure -----------------------------------------------------------------------

def sponson(b, surface, side, y0, y1, z_top):
    """A platform hung on the hull side below the deck edge, braced by a sloping web."""
    z_web = z_top - 0.20
    reach = [hull_x(surface, side, y, z) for y in (y0, y1) for z in (z_top, z_web)]
    x_in = min(r for r in reach if r is not None) - 0.04
    lo, hi = sorted((side * x_in, side * SPONSON_OUT))
    b.box(lo, hi, y0, y1, z_top - 0.025, z_top, "wall", top_category="roof")
    z_lo = z_top - 0.025
    for y, want in ((y0, -1), (y1, 1)):
        b.face([b.vert((side * SPONSON_OUT, y, z_lo)), b.vert((side * x_in, y, z_lo)),
                b.vert((side * x_in, y, z_web))], "wall", want=(0, want, 0))
    b.face([b.vert((side * SPONSON_OUT, y0, z_lo)), b.vert((side * SPONSON_OUT, y1, z_lo)),
            b.vert((side * x_in, y1, z_web)), b.vert((side * x_in, y0, z_web))], "wall",
           want=(side, 0, -1))
    xh = hull_x(surface, side, y1 - 0.06, z_top + 0.03) or (x_in + 0.04)
    lo, hi = sorted((side * (xh - 0.01), side * (xh + 0.05)))
    b.box(lo, hi, y1 - 0.11, y1 - 0.02, z_top, z_top + 0.05, "wall", top_category="roof")
    return x_in


def boat(kit, b, surface, side, yc):
    """A rigid inflatable boat hung in davits beside the hull, in front of a dark recess."""
    x0 = hull_x(surface, side, yc, 0.50) or 0.68
    hull_plate(b, surface, side, yc, 0.52, rect(0.44, 0.17), "dark", thickness=0.002)
    xc = side * (x0 + 0.065)
    plan = [(xc + px, yc + py) for px, py in ((0.045, -0.12), (0.045, 0.18), (-0.045, 0.18), (-0.045, -0.12),
                                              (0.0, -0.18))]
    b.prism(plan, 0.465, 0.49, "hull", inset=-0.008, bottom=True)
    b.prism(kit.inset_polygon(plan, -0.008), 0.49, 0.515, "dark", top_category="roof")
    b.box(xc - 0.02, xc + 0.02, yc + 0.01, yc + 0.06, 0.515, 0.545, "white", top_category="white")
    old, b.detail = b.detail, True
    for dy in (-0.13, 0.13):
        b.beam((side * (x0 - 0.01), yc + dy, 0.64), (side * (x0 + 0.07), yc + dy, 0.61), 0.012, "mast")
        b.beam((xc, yc + dy, 0.61), (xc, yc + dy * 0.85, 0.515), 0.004, "dark")
    b.detail = old


def ladder(b, a, c, width=0.03, step=0.03):
    """A ladder from a to c: two stringers and rungs (detail)."""
    from mathutils import Vector
    a, c = Vector(a), Vector(c)
    d = c - a
    across = Vector((-d.y, d.x, 0.0))
    across = (across.normalized() if across.length > 1e-6 else Vector((1, 0, 0))) * (width / 2)
    old, b.detail = b.detail, True
    for sgn in (-1, 1):
        b.beam(a + across * sgn, c + across * sgn, 0.005, "rail")
    n = max(2, int(d.length / step))
    for i in range(1, n):
        p = a + d * (i / n)
        b.beam(p - across, p + across, 0.004, "rail")
    b.detail = old


def elevator(b, surface, side, y0, y1):
    """A deck-edge elevator in its raised position, its guide towers and the hangar opening."""
    lo, hi = sorted((side * 0.70, side * ELEV_OUT))
    b.box(lo, hi, y0, y1, DECK - 0.035, DECK, "wall", top_category="deck", bottom=True)
    for y in (y0 + 0.15, y1 - 0.15):
        b.box(lo + 0.01, hi - 0.01, y - 0.015, y + 0.015, DECK - 0.06, DECK - 0.035, "dark", bottom=True)
    for y in (y0 + 0.03, y1 - 0.03):
        x = hull_x(surface, side, y, 0.6) or 0.69
        gx0, gx1 = sorted((side * (x - 0.02), side * (x + 0.035)))
        b.box(gx0, gx1, y - 0.025, y + 0.025, 0.40, DECK - 0.035, "wall", bottom=True)
    hull_plate(b, surface, side, (y0 + y1) / 2, 0.59, rect(y1 - y0 - 0.12, 0.27), "dark", thickness=0.002,
               rim="wall")


def build_island(kit, b):
    from mathutils import Vector
    # level 1 on the deck, its outboard part over the hull side carried down by a blister
    l1 = [(ISL_IN, ISL_FORE + 0.12), (ISL_IN, ISL_AFT), (ISL_OUT, ISL_AFT), (ISL_OUT, ISL_FORE),
          (ISL_IN - 0.12, ISL_FORE)]
    b.prism(l1, DECK, L1_TOP, "wall", top_category="roof")
    b.box(ISL_OUT, -0.66, ISL_FORE, ISL_AFT, 0.50, DECK, "wall", bottom=True, top_category="wall")
    # level 2
    l2 = [(-0.51, -0.58), (-0.51, 0.80), (-0.84, 0.80), (-0.84, -0.58)]
    b.prism(l2, L1_TOP, L2_TOP, "wall", top_category="roof")
    # bridge, windows wrapping the front and both sides
    bridge = [(-0.53, -0.44), (-0.53, 0.04), (-0.81, 0.04), (-0.81, -0.44), (-0.75, -0.52), (-0.59, -0.52)]
    glass = {0: "glass", 2: "glass", 3: "glass", 4: "glass", 5: "glass", "default": "wall"}
    b.stacked_prism(bridge, [(L2_TOP, 1.45, "wall"), (1.45, 1.52, glass), (1.52, BRIDGE_TOP, "wall")],
                    slope=0.03, top_category="roof")
    b.box(-0.93, -0.45, -0.47, -0.37, 1.44, 1.46, "wall", top_category="roof", bottom=True)  # bridge wings
    # primary flight control: a glazed cab cantilevered over the deck on the island's inboard side
    prifly = [(-0.44, 0.07), (-0.44, 0.40), (-0.55, 0.40), (-0.55, 0.07)]
    b.prism(prifly, L2_TOP, 1.42, "wall", top=False, bottom=True)
    b.stacked_prism(prifly, [(1.42, 1.51, {0: "glass", 1: "glass", 3: "glass", "default": "wall"}),
                             (1.51, 1.55, "wall")], top_category="roof")
    # radar tower on the bridge roof: four flat array faces
    tower = [(-0.56, -0.42), (-0.56, -0.10), (-0.78, -0.10), (-0.78, -0.42)]
    t_slope = 0.08
    b.stacked_prism(tower, [(BRIDGE_TOP, 1.90, "wall")], slope=t_slope, top_category="roof")
    for side, (hw, hh) in ((0, (0.11, 0.08)), (1, (0.07, 0.08)), (2, (0.11, 0.08)), (3, (0.07, 0.08))):
        wall_panel(kit, b, tower, side, BRIDGE_TOP, t_slope, 1.75, hw, hh)
    b.box(-0.79, -0.55, -0.43, -0.09, 1.885, 1.90, "mast", top_category="roof")  # platform
    # pole mast with two yards, navigation radar, masthead dome, the ensign's gaff
    mx, my = -0.67, -0.25
    b.cylinder((mx, my, 1.89), (mx, my + 0.01, 2.40), 0.018, 0.009, 8, "mast")
    b.box(mx - 0.21, mx + 0.21, my - 0.006, my + 0.010, 2.07, 2.085, "mast")
    b.box(mx - 0.14, mx + 0.14, my, my + 0.014, 2.23, 2.242, "mast")
    b.cylinder((mx, my - 0.07, 1.90), (mx, my - 0.07, 1.96), 0.012, 0.012, 6, "dark")
    b.box(mx - 0.08, mx + 0.08, my - 0.078, my - 0.062, 1.96, 1.985, "dark")
    b.dome((mx, my + 0.01, 2.39), 0.028, 0.03, 10, 3, "white")
    for x in (mx - 0.20, mx + 0.20):
        b.box(x - 0.018, x + 0.018, my - 0.016, my + 0.020, 2.085, 2.12, "white")
    b.cylinder((mx, my + 0.004, 2.15), (mx, -0.04, 2.17), 0.006, 0.005, 6, "mast")
    # funnel on level 2 aft: raked, a band of the country's color, a dark cap and exhausts
    fun = [(-0.57, 0.44), (-0.57, 0.78), (-0.79, 0.78), (-0.79, 0.44)]
    f_slope, f_rake = 0.06, 0.10
    b.stacked_prism(fun, [(L2_TOP, 1.62, "wall"), (1.62, 1.66, "mark"), (1.66, 1.74, "wall")],
                    slope=f_slope, rake=f_rake, top_category="dark")
    yc = 0.61 + f_rake * (1.74 - L2_TOP)
    for x in (-0.72, -0.64):
        for dy in (-0.06, 0.06):
            b.cylinder((x, yc + dy, 1.72), (x, yc + dy + 0.012, 1.79), 0.024, 0.024, 8, "dark")
    # air-search radar aft of the tower: pedestal and a broad reflector
    b.cylinder((-0.68, 0.24, L2_TOP - 0.01), (-0.68, 0.24, 1.62), 0.028, 0.022, 8, "mast")
    b.box(-0.70, -0.66, 0.20, 0.28, 1.62, 1.68, "mast")
    b.plate(Vector((-0.68, 0.245, 1.74)), (1, 0, 0), Vector((0, 0.35, 1)).normalized(), rect(0.36, 0.12),
            0.012, "panel", rim_category="dark")
    # level 2's roof: a satellite dome and a director, outboard between bridge and funnel
    satcom(b, -0.79, 0.11, L2_TOP)
    director(b, -0.79, 0.36, L2_TOP, -1)
    # aft mast on the funnel's after end: a yard, lights and a whip
    b.cylinder((-0.68, 0.775, 1.73), (-0.68, 0.79, 2.02), 0.012, 0.007, 6, "mast")
    b.box(-0.79, -0.57, 0.778, 0.792, 1.93, 1.942, "mast")
    for x in (-0.78, -0.58):
        b.cylinder((x, 0.785, 1.942), (x, 0.785, 1.965), 0.008, 0.008, 6, "white")
    # electronic-support pods on the tower's platform corners
    for x in (-0.775, -0.565):
        for y in (-0.415, -0.105):
            b.box(x - 0.014, x + 0.014, y - 0.014, y + 0.014, 1.90, 1.935, "white")
    # ladders: deck to level 1 at the island's after face, level 1 to level 2 outboard aft,
    # bridge roof to the tower's platform
    ladder(b, (-0.56, ISL_AFT + 0.012, DECK), (-0.56, ISL_AFT + 0.012, L1_TOP + 0.04))
    ladder(b, (-0.80, 0.812, L1_TOP), (-0.80, 0.812, L2_TOP + 0.04))
    ladder(b, (-0.60, -0.08, BRIDGE_TOP), (-0.60, -0.115, 1.90))
    # flight-deck control's windows on level 1, facing the deck and the bow
    wall_plate(b, (1, 0, 0), (ISL_IN, 0.25, 0.97), 0.40, 0.05, "glass")
    wall_plate(b, (0, -1, 0), (-0.73, ISL_FORE, 0.97), 0.20, 0.04, "glass")
    # ventilation louvres on the island's outboard walls
    for y, x, z in ((-0.70, ISL_OUT, 0.98), (0.0, ISL_OUT, 0.98), (0.80, ISL_OUT, 0.98), (-0.25, -0.84, 1.24),
                    (0.65, -0.84, 1.24)):
        wall_plate(b, (-1, 0, 0), (x, y, z), 0.08, 0.05, "door")
    # the air-search radar's feed arm
    b.beam((-0.68, 0.23, 1.70), (-0.68, 0.16, 1.70), 0.008, "mast")
    b.box(-0.695, -0.665, 0.145, 0.165, 1.69, 1.715, "dark")
    # signal halyards from the yard's ends to the bridge roof
    old, b.detail = b.detail, True
    for xa, xb in ((mx - 0.21, -0.80), (mx + 0.21, -0.54)):
        b.beam((xa, my, 2.075), (xb, 0.03, BRIDGE_TOP), 0.003, "dark")
    b.detail = old
    # hull number on level 2's sides
    text_on_wall(b, "4", 1, -0.51, 0.30, 1.23, 0.22, "white")
    text_on_wall(b, "4", -1, -0.84, 0.30, 1.23, 0.22, "white")


def build_base(kit, hull):
    b = kit.Builder()
    surface = kit.Surface(hull)

    build_island(kit, b)
    for side, y0, y1 in ELEVATORS:
        elevator(b, surface, side, y0, y1)
    for side, y0, y1, z in SPONSONS.values():
        sponson(b, surface, side, y0, y1, z)

    # the well deck's stern gate in the transom, with two doors above it
    from mathutils import Vector
    b.plate(Vector((0.0, Y_STERN + 0.001, 0.22)), (-1, 0, 0), (0, 0, 1), rect(0.62, 0.36), 0.006, "door",
            rim_category="dark")
    for x in (-0.48, 0.48):
        b.plate(Vector((x, Y_STERN + 0.001, 0.58)), (-1, 0, 0), (0, 0, 1), rect(0.05, 0.11), 0.003, "door",
                rim_category="dark")
    for x in (-0.20, -0.10, 0.0, 0.10, 0.20):
        b.plate(Vector((x, Y_STERN + 0.001, 0.50)), (-1, 0, 0), (0, 0, 1), rect(0.06, 0.035), 0.003, "glass",
                rim_category="dark")
    b.plate(Vector((0.36, Y_STERN + 0.001, 0.34)), (-1, 0, 0), (0, 0, 1), kit.octagon(0.035), 0.003, "dark")
    # vehicle side port, starboard aft
    hull_plate(b, surface, -1, 3.85, 0.32, rect(0.50, 0.24), "door", thickness=0.004, rim="dark")
    # boat bay on the port quarter: two rigid inflatable boats in their davits
    for yc in (1.80, 2.30):
        boat(kit, b, surface, 1, yc)

    # catwalks along the deck edges, broken by the island, the elevators and the sponsons
    catwalks = {1: [(-4.55, -4.12), (-3.48, -2.22), (-1.63, -0.40), (0.45, 4.20)],
                -1: [(-4.55, -4.00), (-3.40, -1.05), (1.17, 1.50), (2.30, 2.95), (3.50, 4.25)]}
    z_cw = DECK - 0.035
    for side, spans in catwalks.items():
        for y0, y1 in spans:
            pts = deck_edge(side, y0, y1, step=0.10, z=z_cw)
            outer = [Vector(p) + Vector((side * 0.065, 0, 0)) for p in pts]
            inner = [Vector(p) - Vector((side * 0.01, 0, 0)) for p in pts]
            for a, c, d, e in zip(inner, inner[1:], outer[1:], outer):
                b.face([b.vert(a), b.vert(c), b.vert(d), b.vert(e)], "dark", want=(0, 0, 1))
                b.face([b.vert(e), b.vert(d), b.vert(d - Vector((0, 0, 0.008))), b.vert(e - Vector((0, 0, 0.008)))],
                       "wall", want=(side, 0, 0))
            b.railing([tuple(p - Vector((side * 0.006, 0, 0))) for p in outer], height=0.045, spacing=0.08)

    # ---- detail ----------------------------------------------------------------------
    # Faces built while b.detail is True are small fittings: LOD 1 drops them and the atlas
    # gives them little room. Parts big enough to read from afar are built with it False.
    b.detail = True

    # safety nets under the bow's edge and across the stern
    bow_edge = ([(p[0], p[1], DECK) for p in reversed(deck_edge(1, Y_BOW, -4.55, step=0.06))]
                + [(p[0], p[1], DECK) for p in deck_edge(-1, Y_BOW, -4.55, step=0.06)])
    for a, c in zip(bow_edge, bow_edge[1:]):
        a, c = Vector(a), Vector(c)
        if (a - c).length < 1e-4:
            continue
        out = _outward((a + c) / 2) * 0.06 + Vector((0, 0, -0.015))
        b.face([b.vert(a), b.vert(c), b.vert(c + out), b.vert(a + out)], "dark", want=(0, 0, 1))
    a, c = Vector((-0.70, Y_STERN, DECK)), Vector((0.70, Y_STERN, DECK))
    out = Vector((0, 0.06, -0.015))
    b.face([b.vert(a), b.vert(c), b.vert(c + out), b.vert(a + out)], "dark", want=(0, 0, 1))

    # rails: sponsons, island roofs
    for loc, (side, y0, y1, z) in SPONSONS.items():
        xo = side * (SPONSON_OUT - 0.008)
        xi = side * (hull_x(surface, side, y0, z) or 0.66)
        xj = side * (hull_x(surface, side, y1, z) or 0.66)
        b.railing([(xi, y0 + 0.008, z), (xo, y0 + 0.008, z), (xo, y1 - 0.008, z), (xj, y1 - 0.008, z)],
                  height=0.04, spacing=0.06)
    r1 = 0.012
    b.railing([(ISL_IN - r1, -0.58, L1_TOP), (ISL_IN - r1, ISL_FORE + 0.12, L1_TOP),
               (ISL_IN - 0.12, ISL_FORE + r1, L1_TOP), (ISL_OUT + r1, ISL_FORE + r1, L1_TOP),
               (ISL_OUT + r1, -0.58, L1_TOP)], height=0.04, spacing=0.06)
    b.railing([(ISL_IN - r1, 0.80, L1_TOP), (ISL_IN - r1, ISL_AFT - r1, L1_TOP),
               (ISL_OUT + r1, ISL_AFT - r1, L1_TOP), (ISL_OUT + r1, 0.80, L1_TOP)], height=0.04, spacing=0.06)
    for side_x in (ISL_IN - r1, ISL_OUT + r1):
        b.railing([(side_x, -0.58, L1_TOP), (side_x, 0.80, L1_TOP)], height=0.04, spacing=0.08)
    b.railing([(-0.52, 0.04, L2_TOP), (-0.52, 0.07, L2_TOP)], height=0.04)
    b.railing([(-0.522, 0.41, L2_TOP), (-0.522, 0.79, L2_TOP), (-0.56, 0.79, L2_TOP)], height=0.04, spacing=0.06)
    b.railing([(-0.83, 0.05, L2_TOP), (-0.83, 0.79, L2_TOP), (-0.56, 0.79, L2_TOP)], height=0.04, spacing=0.06)
    top = kit.inset_polygon([(-0.53, -0.44), (-0.53, 0.04), (-0.81, 0.04), (-0.81, -0.44), (-0.75, -0.52),
                             (-0.59, -0.52)], 0.03 * (BRIDGE_TOP - L2_TOP) + 0.012)
    b.railing([(x, y, BRIDGE_TOP) for x, y in top + top[:1]], height=0.035, spacing=0.06)
    b.railing([(-0.93, -0.42, 1.46), (-0.83, -0.42, 1.46)], height=0.035)
    b.railing([(-0.51, -0.42, 1.46), (-0.45, -0.42, 1.46)], height=0.035)
    b.railing([(-0.785, -0.425, 1.90), (-0.555, -0.425, 1.90), (-0.555, -0.095, 1.90), (-0.785, -0.095, 1.90),
               (-0.785, -0.425, 1.90)], height=0.03, spacing=0.06)

    # doors on the island's sides
    for y in (-0.62, -0.05, 0.55):
        wall_plate(b, (1, 0, 0), (ISL_IN, y, DECK + 0.065), 0.05, 0.12, "door")
    for y in (-0.40, 0.60):
        wall_plate(b, (-1, 0, 0), (ISL_OUT, y, DECK + 0.065), 0.05, 0.12, "door")
    for y in (-0.30, 0.55):
        wall_plate(b, (1, 0, 0), (-0.51, y, L1_TOP + 0.065), 0.05, 0.12, "door")
    # searchlights on the bridge wings, whips on the island
    for x in (-0.91, -0.47):
        b.cylinder((x, -0.40, 1.46), (x, -0.40, 1.49), 0.010, 0.010, 6, "dark")
        b.cylinder((x, -0.41, 1.505), (x, -0.43, 1.505), 0.016, 0.016, 8, "white")
    for (x, y, z, dx, h) in ((-0.86, 1.05, L1_TOP, -0.05, 0.40), (-0.49, 1.05, L1_TOP, 0.04, 0.34),
                             (-0.83, 0.74, L2_TOP, -0.05, 0.36), (-0.79, -0.98, L1_TOP, -0.03, 0.28)):
        b.beam((x, y, z), (x + dx, y, z + h), 0.007, "mast")

    for side in (1, -1):
        # anchors in their hawse pockets, hull number, draft marks
        hull_plate(b, surface, side, -4.50, 0.52, kit.octagon(0.045), "dark")
        hull_plate(b, surface, side, -4.50, 0.52, [(-0.007, -0.034), (0.007, -0.034), (0.007, 0.028),
                                                   (-0.007, 0.028)], "barrel", thickness=0.008)
        hull_plate(b, surface, side, -4.50, 0.487, [(-0.03, -0.007), (0.03, -0.007), (0.03, 0.005),
                                                    (-0.03, 0.005)], "barrel", thickness=0.008)
        kit.text_on_hull(b, surface, "4", side, -4.05, 0.40, 0.24, "white")
        for y in (-4.35, 4.88):
            for z in (0.03, 0.09, 0.15, 0.21):
                hull_plate(b, surface, side, y, z, rect(0.024, 0.008), "white", thickness=0.002)
        # doors along the hull at the gallery level
        for y in (-2.90, -1.30, 0.90, 2.60, 3.80):
            if side < 0 and -1.05 < y < 1.17:
                continue
            hull_plate(b, surface, side, y, 0.62, rect(0.05, 0.10), "door", rim="dark")
        # ventilation louvres low on the hull, mooring chocks fore and aft
        for y in ((-3.2, -2.6, -1.55, 2.9, 3.4) if side > 0 else (-3.0, -2.2, -0.4, 0.6, 2.4)):
            hull_plate(b, surface, side, y, 0.42, rect(0.09, 0.05), "door", rim="dark")
        for y in (-4.72, 4.08):
            hull_plate(b, surface, side, y, 0.66, [(0.03 * math.cos(a * math.pi / 4), 0.018 * math.sin(a * math.pi / 4))
                                                   for a in range(8)], "dark", thickness=0.004, rim="wall")
        # fuel and fire stations on the catwalks
        for y in ((-2.5, -1.0, 0.8, 3.4) if side > 0 else (-3.0, -1.3, 2.5, 3.7)):
            h = half_at(y)
            lo, hi = sorted((side * (h + 0.012), side * (h + 0.045)))
            b.box(lo, hi, y - 0.03, y + 0.03, DECK - 0.035, DECK - 0.005, "wall", top_category="white")
        # whip antennas on the catwalks, lowered outboard for flight operations
        for y in ((-3.0, -0.9, 1.5, 3.0) if side > 0 else (-2.8, -1.6, 2.6, 3.9)):
            x = side * (half_at(y) + 0.06)
            b.beam((x, y, DECK - 0.03), (x + side * 0.30, y + 0.02, DECK + 0.06), 0.008, "mast")

    # accommodation ladder stowed on the port side
    hull_plate(b, surface, 1, -1.0, 0.36, [(-0.36, -0.06), (0.36, 0.02), (0.36, 0.05), (-0.36, -0.03)], "wall",
               thickness=0.012, rim="dark")

    # life-raft canisters in racks hung on the hull side below the catwalks, two rows
    b.detail = False
    racks = {1: (-3.00, -2.45, -1.20, 0.75, 1.20, 2.80, 3.65), -1: (-3.20, -2.60, -1.60, 2.65, 3.85)}
    for side, ys in racks.items():
        for yc in ys:
            x0 = hull_x(surface, side, yc, 0.64) or 0.69
            lo, hi = sorted((side * (x0 - 0.02), side * (x0 + 0.06)))
            b.box(lo, hi, yc - 0.16, yc + 0.16, 0.615, 0.63, "wall", bottom=True)
            for dy in (-0.10, 0.0, 0.10):
                for zc, dx in ((0.652, 0.032), (0.697, 0.022)):
                    xc = side * (x0 + dx)
                    b.cylinder((xc, yc + dy - 0.042, zc), (xc, yc + dy + 0.042, zc), 0.022, 0.022, 8,
                               "white", cap_category="white")

    # flight-deck vehicles, in the lane beside the island that no aircraft's spot reaches:
    # the crash crane, two tow tractors
    x, y = -0.36, -0.55
    b.box(x - 0.06, x + 0.06, y - 0.12, y + 0.10, DECK, DECK + 0.06, "orange", top_category="orange")
    b.box(x - 0.05, x + 0.05, y + 0.02, y + 0.10, DECK + 0.06, DECK + 0.10, "orange", top_category="orange")
    b.box(x - 0.045, x + 0.045, y + 0.095, y + 0.102, DECK + 0.065, DECK + 0.095, "glass")
    b.beam((x, y - 0.06, DECK + 0.07), (x, y - 0.34, DECK + 0.20), 0.022, "orange")
    b.beam((x, y - 0.34, DECK + 0.20), (x, y - 0.34, DECK + 0.10), 0.005, "dark")
    x, y = -0.33, 0.25  # fire truck alongside the island
    b.box(x - 0.035, x + 0.035, y - 0.08, y + 0.08, DECK, DECK + 0.05, "white", top_category="white")
    b.box(x - 0.033, x + 0.033, y - 0.075, y - 0.03, DECK + 0.05, DECK + 0.07, "white", top_category="white")
    b.box(x - 0.03, x + 0.03, y - 0.082, y - 0.076, DECK + 0.05, DECK + 0.066, "glass")
    b.box(x - 0.02, x + 0.02, y - 0.06, y - 0.045, DECK + 0.07, DECK + 0.078, "glass")
    for (x, y) in ((-0.26, -0.13), (-0.27, 1.45)):
        b.box(x - 0.035, x + 0.035, y - 0.06, y + 0.06, DECK, DECK + 0.035, "orange", top_category="orange")
        b.box(x - 0.03, x + 0.03, y + 0.01, y + 0.05, DECK + 0.035, DECK + 0.055, "orange", top_category="dark")

    return b.finish(NAME + "_base")


def _outward(p):
    """Horizontal outward direction at a point on the bow's deck edge."""
    from mathutils import Vector
    if abs(p.x) < 0.38:
        return Vector((0, -1, 0))
    return Vector((math.copysign(0.8, p.x), -0.6, 0)).normalized()


def build_flag(kit):
    """The ensign on the mast's gaff: two-sided grid, map1 = map2 = 0..1 with u = 0 at the
    hoist (the flag shader's wave grows along map2's u)."""
    import bmesh
    import bpy
    x0, y_hoist, z_top, width, height = -0.67, -0.04, 2.15, 0.34, 0.22
    nu, nv = 12, 8
    bm = bmesh.new()
    uv1 = bm.loops.layers.uv.new("map1")
    uv2 = bm.loops.layers.uv.new("map2")
    for side, dx in ((1, 0.001), (-1, -0.001)):
        grid = [[bm.verts.new((x0 + dx, y_hoist + width * i / nu, z_top - height + height * j / nv))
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
        if f.normal.x * (1 if f.verts[0].co.x > x0 else -1) < 0:
            f.normal_flip()
    mesh = bpy.data.meshes.new(NAME + "_flag")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(NAME + "_flag", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


# --- painted details ----------------------------------------------------------------------

# seven-segment digits for the deck's spot numbers
_SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
             "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def digit_boxes(text, cx, cy, h, w, s, gap=0.04):
    """(x, y, half-x, half-y) boxes painting `text` on the deck, read from astern: the digits'
    up is the bow (-y) and their right is starboard (-x)."""
    boxes = []
    n = len(text)
    for k, ch in enumerate(text):
        u0 = (k - (n - 1) / 2) * (w + gap)
        for seg in _SEGMENTS[ch]:
            u, v, hu, hv = {
                "a": (0.0, h / 2 - s / 2, w / 2, s / 2), "d": (0.0, -h / 2 + s / 2, w / 2, s / 2),
                "g": (0.0, 0.0, w / 2, s / 2),
                "f": (-w / 2 + s / 2, h / 4, s / 2, h / 4), "b": (w / 2 - s / 2, h / 4, s / 2, h / 4),
                "e": (-w / 2 + s / 2, -h / 4, s / 2, h / 4), "c": (w / 2 - s / 2, -h / 4, s / 2, h / 4),
            }[seg]
            boxes.append((cx - (u0 + u), cy - v, hu, hv))
    return boxes


class _Paint:
    """Shader-node arithmetic on the baked point's position, for painted markings."""

    def __init__(self, nt, srgb):
        self.nt, self.srgb = nt, srgb
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        self.x, self.y, self.z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]

    def m(self, op, a, b=None, c=None):
        node = self.nt.nodes.new("ShaderNodeMath")
        node.operation = op
        for idx, val in enumerate((a, b, c)):
            if val is None:
                continue
            if isinstance(val, (int, float)):
                node.inputs[idx].default_value = val
            else:
                self.nt.links.new(val, node.inputs[idx])
        return node.outputs[0]

    def near(self, c, centre, half):
        """1 where |c - centre| < half."""
        return self.m("LESS_THAN", self.m("ABSOLUTE", self.m("SUBTRACT", c, centre)), half)

    def box(self, cx, cy, hx, hy):
        return self.m("MULTIPLY", self.near(self.x, cx, hx), self.near(self.y, cy, hy))

    def ring(self, cx, cy, r, half_w):
        dx = self.m("SUBTRACT", self.x, cx)
        dy = self.m("SUBTRACT", self.y, cy)
        d = self.m("SQRT", self.m("ADD", self.m("MULTIPLY", dx, dx), self.m("MULTIPLY", dy, dy)))
        return self.near(d, r, half_w)

    def union(self, socks):
        out = socks[0]
        for s in socks[1:]:
            out = self.m("MAXIMUM", out, s)
        return out

    def mix(self, base, fac, rgb):
        mix = self.nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        self.nt.links.new(fac, mix.inputs["Factor"])
        self.nt.links.new(base, mix.inputs["A"])
        mix.inputs["B"].default_value = (*self.srgb(*rgb), 1.0)
        return mix.outputs["Result"]

    def scale(self, base, k):
        out = self.nt.nodes.new("ShaderNodeVectorMath")
        out.operation = "SCALE"
        self.nt.links.new(base, out.inputs[0])
        if isinstance(k, (int, float)):
            out.inputs["Scale"].default_value = k
        else:
            self.nt.links.new(k, out.inputs["Scale"])
        return out.outputs[0]


def procedural(nt_kit):
    """Albedo details the flat category colors can't give: the flight-deck markings, boot
    topping and plating on the hull, wall seams, window frames, and the deck vehicles' yellow."""
    srgb = nt_kit.srgb

    def deck_detail(nt, base):
        p = _Paint(nt, srgb)
        white = []
        # deck-edge lines (from where the bow's corners have widened) and the foul line
        edge = p.m("MULTIPLY", p.near(p.m("ABSOLUTE", p.x), 0.655, 0.009), p.m("GREATER_THAN", p.y, -4.42))
        white.append(p.m("MULTIPLY", edge, p.m("LESS_THAN", p.y, Y_STERN - 0.04)))
        # the centreline, dashed (0.23 of each 0.33), and the foul line inboard of the parking
        centre = p.m("MULTIPLY", p.near(p.x, -0.02, 0.009), p.near(p.y, 0.0, 4.75))
        dash = p.m("LESS_THAN", p.m("FRACT", p.m("MULTIPLY", p.y, 3.0)), 0.7)
        white.append(p.m("MULTIPLY", centre, dash))
        white.append(p.m("MULTIPLY", p.near(p.x, -0.15, 0.010), p.near(p.y, 0.0, 4.75)))
        for k, ys in enumerate(SPOTS):
            white.append(p.ring(SPOT_X, ys, 0.22, 0.011))
            white.append(p.box(SPOT_X, ys - 0.01, 0.009, 0.40))                  # lineup line
            white.append(p.box(SPOT_X + 0.01, ys, 0.25, 0.008))                  # touchdown line
            for bx in digit_boxes(str(k + 1), SPOT_X, ys - 0.63, 0.20, 0.12, 0.032):
                white.append(p.box(*bx))
        for bx in digit_boxes("4", 0.0, -4.78, 0.34, 0.20, 0.05):              # hull number, bow
            white.append(p.box(*bx))
        out = p.mix(base, p.union(white), (205, 205, 198))
        # elevator outlines, in yellow
        yellow = []
        for side, y0, y1 in ELEVATORS:
            cx, cy = side * (0.70 + ELEV_OUT) / 2, (y0 + y1) / 2
            hx, hy = (ELEV_OUT - 0.70) / 2, (y1 - y0) / 2
            yellow.append(p.m("SUBTRACT", p.box(cx, cy, hx + 0.001, hy + 0.001), p.box(cx, cy, hx - 0.022, hy - 0.022)))
        out = p.mix(out, p.union(yellow), (196, 168, 58))
        # tie-down points: dots on a grid
        dots = p.m("MULTIPLY", p.m("LESS_THAN", p.m("FRACT", p.m("MULTIPLY", p.x, 12.0)), 0.14),
                   p.m("LESS_THAN", p.m("FRACT", p.m("MULTIPLY", p.y, 12.0)), 0.14))
        return p.scale(out, p.m("MULTIPLY_ADD", dots, -0.40, 1.0))

    def hull_detail(nt, base):
        p = _Paint(nt, srgb)
        out = lines(nt, base, "Z", 9.0, 0.035, 0.84)        # strakes
        out = lines(nt, out, "Y", 1.4, 0.010, 0.86)         # plate butts
        grime = nt.nodes.new("ShaderNodeMapRange")          # sea staining above the waterline
        nt.links.new(p.z, grime.inputs["Value"])
        grime.inputs["From Min"].default_value = 0.02
        grime.inputs["From Max"].default_value = 0.11
        grime.inputs["To Min"].default_value = 0.72
        grime.inputs["To Max"].default_value = 1.0
        out = p.scale(out, grime.outputs[0])
        for limit, color in ((0.02, (32, 32, 34)), (-0.06, (112, 40, 34))):   # boot topping, antifouling
            out = p.mix(out, p.m("LESS_THAN", p.z, limit), color)
        return out

    def lines(nt, base, axis, period_scale, width, shade, coord=None):
        """Darken `base` where frac(coord * period_scale + 0.5) < width."""
        p = _Paint(nt, srgb)
        c = coord if coord is not None else {"X": p.x, "Y": p.y, "Z": p.z}[axis]
        fr = p.m("FRACT", p.m("MULTIPLY_ADD", c, period_scale, 0.5))
        return p.scale(base, p.m("MULTIPLY_ADD", p.m("LESS_THAN", fr, width), shade - 1.0, 1.0))

    def along_wall(nt):
        """Distance along a wall, whatever way it faces: position . (-ny, nx)."""
        p = _Paint(nt, srgb)
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nrm = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], nrm.inputs[0])
        return p.m("SUBTRACT", p.m("MULTIPLY", p.y, nrm.outputs["X"]), p.m("MULTIPLY", p.x, nrm.outputs["Y"]))

    def wall_detail(nt, base):
        out = lines(nt, base, "Z", 12.0, 0.03, 0.88)
        return lines(nt, out, None, 4.0, 0.012, 0.88, coord=along_wall(nt))

    def glass_detail(nt, base):
        p = _Paint(nt, srgb)
        fr = p.m("FRACT", p.m("MULTIPLY_ADD", along_wall(nt), 15.0, 0.5))
        return p.mix(base, p.m("LESS_THAN", fr, 0.24), (84, 88, 92))

    def door_detail(nt, base):
        return lines(nt, base, "Z", 70.0, 0.25, 0.86)

    def panel_detail(nt, base):
        """Radar array faces: darker than the walls, with a fine grid of elements."""
        out = p_scale(nt, base, 0.78)
        out = lines(nt, out, "Z", 45.0, 0.14, 0.80)
        return lines(nt, out, None, 45.0, 0.14, 0.80, coord=along_wall(nt))

    def p_scale(nt, base, k):
        return _Paint(nt, srgb).scale(base, k)

    def hull_ports(nt, base):
        """hull_detail plus rows of small square ports under the deck edge, in groups."""
        out = hull_detail(nt, base)
        p = _Paint(nt, srgb)
        side = p.m("GREATER_THAN", p.m("ABSOLUTE", p.x), 0.30)
        cols = p.m("LESS_THAN", p.m("FRACT", p.m("MULTIPLY", p.y, 9.0)), 0.24)
        ports = []
        for z0, groups in ((0.69, ((-4.25, -3.25), (-3.05, -2.25), (-1.45, -0.55), (0.55, 1.45), (2.45, 2.95))),
                           (0.505, ((-3.85, -2.35), (2.55, 3.00), (3.60, 4.60)))):
            rows = p.near(p.z, z0, 0.012)
            spans = p.union([p.near(p.y, (a + c) / 2, (c - a) / 2) for a, c in groups])
            ports.append(p.m("MULTIPLY", p.m("MULTIPLY", rows, spans), cols))
        return p.mix(out, p.m("MULTIPLY", p.union(ports), side), (30, 34, 38))

    def yellow(nt, base):
        """The kit has no yellow and this model no orange: its vehicles take the yellow."""
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = (*srgb(178, 150, 44), 1.0)
        return rgb.outputs[0]

    return {("deck", "albedo"): deck_detail, ("hull", "albedo"): hull_ports, ("wall", "albedo"): wall_detail,
            ("glass", "albedo"): glass_detail, ("door", "albedo"): door_detail, ("orange", "albedo"): yellow,
            ("panel", "albedo"): panel_detail}
