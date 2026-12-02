"""Missile capital ship (issue #2228): the arsenal ship, the hypersonic missile platform and the
antimatter battleship.

A large modern surface combatant on the scale of a Kirov-class battlecruiser or a notional 2030s
arsenal battleship, drawn at the length of vanilla's super-dreadnought (16.87 units, about 16 m to
the unit, so some 270 m) so the template's foam, damage decals and fires, which the fleet entity
block reuses, still fit: a long flared hull with a sheered forecastle and a raked bow, a transom
stern; a faceted bridge tower with four octagonal radar faces under a heavy integrated mast and its
radome; two raked stacks and an after mast with an air-search array; missile-cell fields forward,
along both sides amidships and aft (some 700 cells, the arsenal ship's look); a hangar and a flight
deck aft.

The three ship types share the base and differ by their attachments (``VARIANTS`` and
``gen_fleet_entities.MODELS``): three large turret positions on the centreline, two forward (the
second superfiring) and one aft facing aft, each on a barbette whose top is a ring of cell hatches
so that an empty position still reads as more missile cells; four sponsons at the corners of the
superstructure and two centreline point-defence positions for close-in guns, RAM launchers or
lasers; a helicopter spot on the flight deck.
"""

from __future__ import annotations

import math

NAME = "te_capital_modern"
# Below this share of the screen the base drops its detail faces (rails, small fittings); the
# asset's lod_percentages must say the same. Vanilla's super-dreadnought has no LODs; its
# destroyer switches first at 16.
LOD_PERCENT = [16.0]
LENGTH = 16.87
Y_BOW = -8.44
BEAM = 1.12          # deck half-breadth amidships (vanilla's hull: 1.164)
DECK = 0.62          # main deck amidships (vanilla's: 0.655, its fires burn at 0.6 to 0.8)
CAMBER = 0.02
AO_DISTANCE = 0.8
# The hull's share of the atlas against the base's (the destroyer's 0.6): its painted portholes
# and seams need the texels on a hull nearly twice the destroyer's length.
HULL_UV_DENSITY = 0.75

# Superstructure plan (y fore and aft of the 01-level deckhouse, its half-breadth, its roof)
HOUSE_F, HOUSE_A, HOUSE_W, Z01 = -2.65, 2.25, 0.80, 0.92
TOWER_F, TOWER_A, TOWER_W, TOWER_C = -2.30, -0.75, 0.60, 0.36
Y02_F, Y02_A, W02, Z02 = -0.95, 1.98, 0.48, 1.22   # the 02-level house the stacks stand on
Z_TOWER = 1.86        # tower roof
Y_HANGAR, Y_HANGAR_A, HANGAR_W, Z_HANGAR = 5.55, 6.55, 0.78, 1.02

# Big turret positions: (y, barbette radius, barbette height above the deck at the centreline).
# The second forward position superfires: at rest the mass driver's rails reach 1.81 ahead of
# their locator, 0.13 above it at their lowest, over the after end of the lower mass driver, which
# stands 0.51 above its own locator; the barbette's height leaves them some 0.05 clear.
TURRETS = {"turret_fore_01": (-5.55, 0.50, 0.07), "turret_fore_02": (-4.05, 0.52, 0.55),
           "turret_aft_01": (3.20, 0.50, 0.14)}


# --- hull lines ---------------------------------------------------------------------------

def t_at(y):
    return (y - Y_BOW) / LENGTH


def deck_z(t):
    """Deck height at the side: a sheer rising to the forecastle."""
    return DECK + 0.26 * max(0.0, 1.0 - t / 0.36) ** 2


def deck_half(t):
    if t < 0.40:
        return BEAM * math.sin(max(t, 0.0) / 0.40 * math.pi / 2) ** 0.85
    if t <= 0.80:
        return BEAM
    return BEAM - 0.20 * ((t - 0.80) / 0.20) ** 2


def waterline_half(t):
    if t < 0.48:
        return 1.0 * math.sin(max(t, 0.0) / 0.48 * math.pi / 2) ** 1.3
    if t <= 0.78:
        return 1.0
    return 1.0 - 0.12 * ((t - 0.78) / 0.22) ** 2


def keel_z(t):
    if t > 0.84:
        return -0.56 + 0.18 * ((t - 0.84) / 0.16) ** 1.5
    return -0.56


def rake(t):
    """Forward shift per unit of depth below the deck: gives the raked stem."""
    return 0.75 * (1.0 - t / 0.22) ** 2 if t < 0.22 else 0.0


def fullness(t):
    """Superellipse exponent of the underwater section: V-shaped forward, full amidships."""
    return 2.0 + 1.6 * min(1.0, t / 0.3)


def deck_at(y, x=0.0):
    """The deck's height at (x, y), camber included (the deck rises to the centreline)."""
    t = t_at(y)
    bd = max(deck_half(t), 1e-6)
    return deck_z(t) + CAMBER * max(0.0, bd - abs(x)) / BEAM


def deck_min(x0, x1, y0, y1):
    return min(deck_at(y, x) for y in (y0, (y0 + y1) / 2, y1) for x in (x0, x1))


def deck_max(x0, x1, y0, y1):
    return max(deck_at(y, x) for y in (y0, (y0 + y1) / 2, y1) for x in (x0, x1, (x0 + x1) / 2))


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
        centre = b.vert((0.0, y0, zd + CAMBER * bd / BEAM))
        rings.append((verts, centre))

    for (ra, ca), (rb, cb) in zip(rings, rings[1:]):
        # ring order (port deck edge -> keel -> starboard deck edge) x aft winds every side
        # quad outward (destroyer_modern.build_hull)
        for j in range(len(ra) - 1):
            b.face([ra[j], ra[j + 1], rb[j + 1], rb[j]], "hull", smooth=True)
        b.face([ra[0], rb[0], cb, ca], "deck", want=(0, 0, 1))
        b.face([ca, cb, rb[-1], ra[-1]], "deck", want=(0, 0, 1))
    verts, centre = rings[-1]
    b.face(verts + [centre], "hull", want=(0, 1, 0))
    obj = b.finish(NAME + "_hull")

    # second UV set: the projection the hull damage shader reads, measured on vanilla's
    # super-dreadnought hull (pdx_mesh_names.py --damage-uv, refitted without its few vertices on
    # other tiles): sides u = 0.4992 - 0.0569 y, v = 0.7003 - 0.0569 z; deck u the same and
    # v = 0.227 - 0.0569 x, in the game's v (Blender's is 1 - v). map1 first, so the atlas
    # unwrap lands on UV set 0.
    obj.data.uv_layers.new(name="map1")
    uv2 = obj.data.uv_layers.new(name="map2")
    obj.data.uv_layers.active_index = 0
    mesh = obj.data
    for poly in mesh.polygons:
        is_deck = poly.normal.z > 0.9
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            u = 0.4992 - 0.0569 * co.y
            v_pdx = 0.227 - 0.0569 * co.x if is_deck else 0.7003 - 0.0569 * co.z
            uv2.data[li].uv = (u, 1.0 - v_pdx)
    return obj


# --- locators -----------------------------------------------------------------------------

def _turret_locator(name):
    y, _, h = TURRETS[name]
    yaw = 180.0 if "aft" in name else 0.0
    return (0.0, y, round(deck_at(y) + h, 3), yaw)


_SPONSON_Z = round(Z01 + 0.03, 3)
# Sponsons at the superstructure's corners. They follow vanilla's wing casemates: the port
# (+x, "_l") ones rest turned outboard (45 forward, 135 aft) and stay put; the starboard ones
# rest at 315 and 225 and fire at 45 and -45.
SPONSONS = {"sec_fore_l": (0.66, -2.42, 45.0), "sec_fore_r": (-0.66, -2.42, 315.0),
            "sec_aft_l": (0.62, 2.06, 135.0), "sec_aft_r": (-0.62, 2.06, 225.0)}

# Locators on the base mesh, (x, y, z) or (x, y, z, yaw degrees: 180 faces aft). root carries
# the hull (armor slot); the rest carry weapons and the helicopter.
LOCATORS = {
    "root": (0.0, 0.0, 0.0),
    "loc_figurehead": (0.0, -8.40, 0.90),
    **{name: _turret_locator(name) for name in TURRETS},
    **{name: (x, y, _SPONSON_Z, yaw) for name, (x, y, yaw) in SPONSONS.items()},
    "pd_fore": (0.0, -2.48, Z01),
    "pd_aft": (0.0, 5.80, Z_HANGAR, 180.0),
    "heli_deck": (0.0, 7.35, round(deck_at(7.35), 3)),
}

# Which weapon stands on which locator while the ship is baked (its shadow goes into the atlas,
# which all three ship types share): only what all three mount, the close-in gun before the
# bridge. MOUNTS is also the default preview.
MOUNTS = {
    "pd_fore": "te_ciws",
}
# The three ship types on this base, as gen_fleet_entities.MODELS fits them at the high level
# (build_ship_model.py --preview renders each). The port sponsons' parts stay put, turned
# outboard; the helicopter stands on the flight deck of all three, but is left out of MOUNTS so
# that the shadow of a parked aircraft is not painted on the deck.
_SHARED = {"pd_fore": "te_ciws", "heli_deck": "te_helicopter"}
VARIANTS = {
    "arsenal": {
        "turret_fore_01": "te_gun_naval_127",
        "turret_aft_01": "te_gun_naval_127",
        "sec_fore_l": "te_ciws", "sec_fore_r": "te_ciws",
        "sec_aft_l": "te_ram_launcher", "sec_aft_r": "te_ram_launcher",
        "pd_aft": "te_ciws",
        **_SHARED,
    },
    "hypersonic": {
        "turret_fore_01": "te_missile_box",
        "turret_fore_02": "te_missile_box",
        "turret_aft_01": "te_missile_box",
        "sec_fore_l": "te_ciws", "sec_fore_r": "te_ciws",
        "sec_aft_l": "te_ram_launcher", "sec_aft_r": "te_ram_launcher",
        "pd_aft": "te_ciws",
        **_SHARED,
    },
    "antimatter": {
        "turret_fore_01": "te_mass_driver",
        "turret_fore_02": "te_mass_driver",
        "turret_aft_01": "te_mass_driver",
        "sec_fore_l": "te_laser_turret", "sec_fore_r": "te_laser_turret",
        "sec_aft_l": "te_laser_turret", "sec_aft_r": "te_laser_turret",
        "pd_aft": "te_laser_turret",
        **_SHARED,
    },
}


# --- helpers ------------------------------------------------------------------------------

def quad(b, pts, category, want=(0, 0, 1)):
    return b.face([b.vert(p) for p in pts], category, want=want)


def vls(b, x0, x1, y0, y1, cols, rows):
    """A missile-cell field: a low plinth that follows the deck's sheer, one strip a row of
    cells, and a grid of hatches, each one raised quad (two triangles; at map zoom a hatch's
    sides don't show, and the plinth's darker paint between the hatches draws the grid)."""
    ys = [y0 + (y1 - y0) * j / rows for j in range(rows + 1)]
    z_top = [max(deck_at(y, x0), deck_at(y, x1), deck_at(y, (x0 + x1) / 2)) + 0.025 for y in ys]
    z_lo = [min(deck_at(y, x0), deck_at(y, x1)) - 0.02 for y in ys]
    top = [(b.vert((x1, y, z)), b.vert((x0, y, z))) for y, z in zip(ys, z_top)]
    low = [(b.vert((x1, y, z)), b.vert((x0, y, z))) for y, z in zip(ys, z_lo)]
    for j in range(rows):
        (r1, l1), (r2, l2) = top[j], top[j + 1]
        b.face([r1, r2, l2, l1], "vls", want=(0, 0, 1))
        b.face([low[j][0], low[j + 1][0], r2, r1], "vls", want=(1, 0, 0))
        b.face([low[j][1], l1, l2, low[j + 1][1]], "vls", want=(-1, 0, 0))
    b.face([low[0][0], top[0][0], top[0][1], low[0][1]], "vls", want=(0, -1, 0))
    b.face([low[-1][0], low[-1][1], top[-1][1], top[-1][0]], "vls", want=(0, 1, 0))
    pitch_x = (x1 - x0) / cols
    pitch_y = (y1 - y0) / rows
    for j in range(rows):
        cy = y0 + pitch_y * (j + 0.5)
        hy = pitch_y * 0.37
        za = (z_top[j] * 0.87 + z_top[j + 1] * 0.13) + 0.004   # the strip's height under the hatch's ends
        zb = (z_top[j] * 0.13 + z_top[j + 1] * 0.87) + 0.004
        for i in range(cols):
            cx = x0 + pitch_x * (i + 0.5)
            hx = pitch_x * 0.37
            quad(b, [(cx - hx, cy - hy, za), (cx + hx, cy - hy, za), (cx + hx, cy + hy, zb), (cx - hx, cy + hy, zb)],
                 "hatch")


def barbette(kit, b, y, radius, height):
    """A turret's barbette: a drum from the deck to `height` above the deck's centreline, its top
    a ring of cell hatches round a turntable, so that an empty position reads as more missile
    cells and a full one carries its turret. A superfiring one, taller than the 01 level, stands
    on a wider step whose ledge is level with the 01-level roof, a door in its after face."""
    z0 = deck_min(-radius, radius, y - radius, y + radius) - 0.02
    z1 = deck_at(y) + height
    if z1 > Z01 + 0.15:
        r_step = radius + 0.07
        z0 = deck_min(-r_step, r_step, y - r_step, y + r_step) - 0.02
        b.cylinder((0, y, z0), (0, y, Z01), r_step, r_step, 40, "wall", caps=(False, False))
        b.cylinder((0, y, Z01), (0, y, Z01 + 0.012), r_step, radius, 40, "roof", caps=(False, False))
        wall_plate(kit, b, (0, 1, 0), (0.0, y + r_step, deck_at(y + r_step) + 0.09), 0.06, 0.14, "door")
        z0 = Z01
    b.cylinder((0, y, z0), (0, y, z1 - 0.012), radius, radius, 40, "wall", caps=(False, False))
    b.cylinder((0, y, z1 - 0.012), (0, y, z1), radius + 0.012, radius + 0.012, 40, "wall", cap_category="vls",
               caps=(False, True))
    # two rings of hatches, then the turntable and its hub
    for r_mid, depth in ((radius - 0.075, 0.085), (radius - 0.175, 0.085)):
        n = int(2 * math.pi * r_mid / 0.088)
        for k in range(n):
            a0 = 2 * math.pi * (k + 0.13) / n
            a1 = 2 * math.pi * (k + 0.87) / n
            r0, r1 = r_mid - depth * 0.37, r_mid + depth * 0.37
            pts = [(r0 * math.cos(a0), y + r0 * math.sin(a0), z1 + 0.004),
                   (r1 * math.cos(a0), y + r1 * math.sin(a0), z1 + 0.004),
                   (r1 * math.cos(a1), y + r1 * math.sin(a1), z1 + 0.004),
                   (r0 * math.cos(a1), y + r0 * math.sin(a1), z1 + 0.004)]
            quad(b, pts, "hatch")
    r_tt = radius - 0.25
    b.cylinder((0, y, z1 - 0.004), (0, y, z1 + 0.008), r_tt, r_tt, 28, "dark", cap_category="hatch")
    b.cylinder((0, y, z1 + 0.008), (0, y, z1 + 0.016), r_tt * 0.45, r_tt * 0.45, 16, "door", cap_category="door")
    return z1


def stack(b, y0, y1, half_w, z0, height):
    """A raked, faceted funnel with a country-color band and twin exhaust caps."""
    plan = [(half_w, y0 + 0.06), (half_w, y1), (-half_w, y1), (-half_w, y0 + 0.06), (-half_w + 0.08, y0),
            (half_w - 0.08, y0)]
    slope, rake_ = 0.10, 0.10
    b.stacked_prism(plan, [(z0, z0 + height * 0.70, "wall"), (z0 + height * 0.70, z0 + height * 0.84, "mark"),
                           (z0 + height * 0.84, z0 + height, "wall")], slope=slope, rake=rake_,
                    top_category="dark")
    ztop = z0 + height
    yc = (y0 + y1) / 2 + rake_ * height
    half_l = (y1 - y0) / 2 - slope * height - 0.04
    for x0, x1 in ((-half_w + slope * height + 0.04, -0.02), (0.02, half_w - slope * height - 0.04)):
        b.box(x0, x1, yc - half_l, yc + half_l, ztop - 0.01, ztop + 0.035, "dark")
    return ztop, yc, half_l


def director(b, x, y, z, facing, size=1.0):
    """A fire-control director: pedestal plus a dish looking along `facing` (+1 aft, -1 fore)."""
    s = size
    b.cylinder((x, y, z - 0.01), (x, y, z + 0.07 * s), 0.035 * s, 0.03 * s, 10, "wall")
    b.cylinder((x, y, z + 0.11 * s), (x, y + 0.022 * facing * s, z + 0.11 * s), 0.06 * s, 0.054 * s, 14, "white",
               cap_category="white")


def face_panel(kit, b, plan, side, z_base, slope, zc, radius, category="panel", shift=0.0, thickness=0.014):
    """An octagonal face on wall `side` of a sloped prism, centred at height zc (a radar array)."""
    from mathutils import Vector
    n = len(plan)
    lo_a, lo_b = Vector(plan[side]), Vector(plan[(side + 1) % n])
    inset_plan = kit.inset_polygon(plan, slope * (zc - z_base))
    ia, ib = Vector(inset_plan[side]), Vector(inset_plan[(side + 1) % n])
    mid = (ia + ib) / 2 + Vector((0.0, shift))
    along = (lo_b - lo_a).normalized()
    outward = Vector((along.y, -along.x))
    up = Vector((-outward.x * slope, -outward.y * slope, 1.0)).normalized()
    u_axis = Vector((along.x, along.y, 0.0))
    centre = Vector((mid.x, mid.y, zc)) + Vector((outward.x, outward.y, 0)) * 0.002
    b.plate(centre, u_axis, up, kit.octagon(radius), thickness, category, rim_category="roof")


def deck_edge(side, y0, y1, inset=0.012, step=0.08):
    """Points along the main deck's edge on one side (+1 port, -1 starboard)."""
    n = max(2, int(abs(y1 - y0) / step) + 1)
    out = []
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1)
        t = t_at(y)
        out.append((side * (deck_half(t) - inset), y, deck_z(t)))
    return out


def railing(kit, b, path, height=0.05, spacing=0.12, rail_step=0.36, thickness=0.007):
    """Stanchions every `spacing` (three-sided, uncapped) joined by a mid and a top rail that
    run in longer straight lengths (`rail_step`): a capital ship has twice the destroyer's run
    of deck edge, so its rails cost a third of kit.Builder.railing's triangles a unit."""
    from mathutils import Vector
    path = [Vector(p) for p in path]
    old, b.detail = b.detail, True
    up = Vector((0, 0, height))
    for p in kit.resample(path, spacing):
        b.cylinder(p - Vector((0, 0, 0.01)), p + up, thickness / 2, thickness / 2, 3, "rail", caps=(False, False),
                   smooth=False)
    coarse = kit.resample(path, rail_step)
    for a, c in zip(coarse, coarse[1:]):
        for f in (0.5, 1.0):
            b.beam(a + up * f, c + up * f, thickness * 0.8, "rail")
    b.detail = old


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


def boat(b, x, y0, y1, z, w=0.065):
    """A rigid-hulled inflatable on chocks: grey hull, dark tubes, a small console."""
    b.prism([(x + w, y0 + 0.05), (x + w, y1), (x - w, y1), (x - w, y0 + 0.05), (x, y0)], z, z + 0.05, "door",
            top_category="dark", inset=0.01)
    b.box(x - 0.025, x + 0.025, (y0 + y1) / 2 - 0.03, (y0 + y1) / 2 + 0.03, z + 0.05, z + 0.08, "white")


def life_rafts(b, x, y0, n, z, step=0.13, r=0.024):
    for k in range(n):
        y = y0 + k * step
        b.cylinder((x, y - 0.045, z + r), (x, y + 0.045, z + r), r, r, 8, "white")


def deck_text(b, text, y_centre, size, category="white"):
    """Lettering painted flat on the deck, reading from astern (as a pilot approaching the flight
    deck sees it): the reader's right is starboard (-x), the text's up is toward the bow."""
    import bpy
    curve = bpy.data.curves.new("te_deck_text", "FONT")
    curve.body = text
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    tmp = bpy.data.objects.new("te_deck_text", curve)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    mesh = tmp.evaluated_get(depsgraph).to_mesh()
    verts = []
    for v in mesh.vertices:
        x, y = -v.co.x, y_centre - v.co.y
        verts.append(b.vert((x, y, deck_at(y, x) + 0.003)))
    old, b.detail = b.detail, True
    for poly in mesh.polygons:
        b.face([verts[i] for i in poly.vertices], category, want=(0, 0, 1))
    b.detail = old
    tmp.evaluated_get(depsgraph).to_mesh_clear()
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(curve)


# --- superstructure -----------------------------------------------------------------------

def tower_plan():
    yf, ya, w, c = TOWER_F, TOWER_A, TOWER_W, TOWER_C
    return [(w, yf + c), (w, ya - c), (w - c, ya), (-(w - c), ya), (-w, ya - c), (-w, yf + c),
            (-(w - c), yf), (w - c, yf)]


def house_plan():
    return [(HOUSE_W, HOUSE_F + 0.35), (HOUSE_W, HOUSE_A), (-HOUSE_W, HOUSE_A), (-HOUSE_W, HOUSE_F + 0.35),
            (-0.50, HOUSE_F), (0.50, HOUSE_F)]


def mast_plan():
    yf, ya, w, c = -1.85, -1.02, 0.36, 0.14
    return [(w, yf + c), (w, ya - c), (w - c, ya), (-(w - c), ya), (-w, ya - c), (-w, yf + c),
            (-(w - c), yf), (w - c, yf)]


def build_base(kit, hull):
    from mathutils import Vector
    b = kit.Builder()
    surface = kit.Surface(hull)

    # forecastle: jackstaff at the stem, low vents (nothing tall: the forward turret's rails
    # reach over this deck)
    b.cylinder((0, -8.36, deck_at(-8.36) - 0.01), (0, -8.33, deck_at(-8.36) + 0.26), 0.009, 0.006, 6, "mast")

    # missile cells: before the forward turret, between the second turret and the bridge,
    # along both sides amidships, and under the after turret
    vls(b, -0.32, 0.32, -7.02, -6.30, 8, 8)
    vls(b, -0.80, 0.80, -3.42, -2.78, 20, 7)
    for side in (1, -1):
        x0, x1 = sorted((side * 0.86, side * 1.04))
        vls(b, x0, x1, -1.90, 1.80, 2, 42)
    vls(b, -0.80, 0.80, 3.95, 5.30, 20, 15)

    # barbettes of the three big positions
    for name, (y, radius, h) in TURRETS.items():
        barbette(kit, b, y, radius, h)

    # 01-level deckhouse, bridge tower and its four radar faces
    zd = deck_min(-HOUSE_W, HOUSE_W, HOUSE_F, HOUSE_A) - 0.02
    hp = house_plan()
    b.prism(hp, zd, Z01, "wall", top_category="roof")
    plan = tower_plan()
    slope = 0.10
    b.stacked_prism(plan, [(Z01, 1.60, "wall"),
                           (1.60, 1.70, {5: "glass", 6: "glass", 7: "glass", "default": "wall"}),
                           (1.70, Z_TOWER, "wall")], slope=slope, top_category="roof")
    for side in (1, 3, 5, 7):
        face_panel(kit, b, plan, side, Z01, slope, 1.31, 0.225, thickness=0.02)
    b.box(-0.80, 0.80, -2.08, -1.92, 1.565, 1.60, "wall", top_category="roof")  # bridge wings, under the windows
    for x in (0.74, -0.74):
        b.box(x - 0.05, x + 0.05, -2.08, -1.92, 1.60, 1.70, "glass", top_category="roof")
        b.cylinder((x, -2.0, 1.70), (x, -2.0, 1.725), 0.022, 0.022, 8, "dark")     # searchlights
        b.cylinder((x, -2.0, 1.725), (x, -2.03, 1.745), 0.026, 0.026, 8, "white")
    director(b, 0.20, -1.95, Z_TOWER, -1)
    director(b, -0.20, -1.95, Z_TOWER, -1)

    # integrated mast on the tower: a faceted pyramid with four small arrays, its radome on top
    mp = mast_plan()
    m_slope = 0.11
    b.stacked_prism(mp, [(Z_TOWER, 2.20, "mast"), (2.20, 2.25, "dark"), (2.25, 2.72, "mast")], slope=m_slope,
                    rake=0.04, top_category="roof")
    ledge = kit.inset_polygon(mp, m_slope * (2.40 - Z_TOWER) - 0.035)                # a platform round the mast
    b.prism([(x, y + 0.04 * (2.40 - Z_TOWER)) for x, y in ledge], 2.38, 2.40, "roof", top_category="roof",
            bottom=True)
    for side in (1, 3, 5, 7):
        face_panel(kit, b, mp, side, Z_TOWER, m_slope, 2.06, 0.075, shift=0.0)
    yc_m = -1.435 + 0.04 * (2.72 - Z_TOWER)
    b.cylinder((0, yc_m, 2.70), (0, yc_m, 2.80), 0.11, 0.11, 16, "mast")
    b.cylinder((0, yc_m, 2.80), (0, yc_m, 2.92), 0.165, 0.165, 24, "white", caps=(True, False))
    b.dome((0, yc_m, 2.92), 0.165, 0.15, 24, 5, "white")
    pole_y = yc_m + 0.22  # aft of the radome
    b.cylinder((0, pole_y, 2.62), (0, pole_y + 0.02, 3.45), 0.016, 0.009, 8, "mast")  # pole mast
    b.box(-0.30, 0.30, pole_y - 0.0125 + 0.012, pole_y + 0.0125 + 0.012, 3.18, 3.20, "mast")  # yard
    b.dome((0, pole_y + 0.02, 3.44), 0.03, 0.03, 10, 3, "white")

    # stacks; between them the after mast on its deckhouse, carrying the air-search array
    b.box(-W02, W02, Y02_F, Y02_A, Z01 - 0.01, Z02, "wall", top_category="roof", inset=0.015)
    s1 = stack(b, -0.42, 0.24, 0.27, Z02 - 0.01, 0.42)
    s2 = stack(b, 1.30, 1.92, 0.25, Z02 - 0.01, 0.38)
    am = [(0.17, 0.58), (0.17, 0.94), (-0.17, 0.94), (-0.17, 0.58)]
    b.stacked_prism(am, [(Z02, 2.20, "mast")], slope=0.06, top_category="mast")
    ledge = kit.inset_polygon(am, 0.06 * (1.72 - Z02) - 0.05)                         # platform with ESM domes
    b.prism(ledge, 1.70, 1.72, "roof", top_category="roof", bottom=True)
    for x in (0.17, -0.17):
        b.cylinder((x, 0.61, 1.72), (x, 0.61, 1.77), 0.03, 0.03, 10, "white", caps=(False, False))
        b.dome((x, 0.61, 1.77), 0.03, 0.03, 10, 3, "white")
    b.box(-0.15, 0.15, 0.65, 0.87, 2.18, 2.22, "mast", top_category="roof")
    b.cylinder((0, 0.76, 2.22), (0, 0.76, 2.28), 0.045, 0.045, 10, "dark")
    b.box(-0.38, 0.38, 0.745, 0.785, 2.29, 2.56, "panel")                               # air-search array
    b.box(-0.40, 0.40, 0.735, 0.795, 2.28, 2.30, "dark")
    b.box(-0.40, 0.40, 0.735, 0.795, 2.55, 2.57, "dark")
    b.box(-0.30, 0.30, 0.755, 0.775, 1.90, 1.92, "mast")                                 # yard
    b.cylinder((0, 0.89, 2.02), (0, 1.45, 2.16), 0.007, 0.006, 6, "mast")               # gaff for the ensign
    director(b, 0.28, 0.95, 1.22, 1)
    director(b, -0.28, 0.95, 1.22, 1)

    # sponsons at the superstructure's corners, for the close-in mounts
    for name, (x, y, _yaw) in SPONSONS.items():
        b.cylinder((x, y, Z01 - 0.10), (x, y, _SPONSON_Z), 0.17, 0.17, 20, "wall", cap_category="roof")
        b.cylinder((x, y, Z01 - 0.16), (x, y, Z01 - 0.10), 0.06, 0.17, 20, "wall", caps=(True, False))
    b.cylinder((0, -2.48, Z01 - 0.005), (0, -2.48, Z01 + 0.005), 0.12, 0.12, 20, "roof")

    # boats under davits beside the forward stack; rafts along the 01 level
    for side in (1, -1):
        boat(b, side * 0.62, -0.50, 0.10, Z01 + 0.02, w=0.08)
        life_rafts(b, side * 0.70, 0.40, 6, Z01)

    # hangar with doors, the flight deck behind it
    hangar = [(HANGAR_W, Y_HANGAR), (HANGAR_W, Y_HANGAR_A), (-HANGAR_W, Y_HANGAR_A), (-HANGAR_W, Y_HANGAR)]
    h_slope = 0.06
    zh = deck_min(-HANGAR_W, HANGAR_W, Y_HANGAR, Y_HANGAR_A) - 0.02
    b.prism(hangar, zh, Z_HANGAR, "wall", top_category="roof", inset=h_slope * (Z_HANGAR - zh))
    zc = (deck_at(Y_HANGAR_A) + Z_HANGAR) / 2 - 0.03
    wall = Vector((0.0, -h_slope, 1.0)).normalized()
    centre = Vector((0.0, Y_HANGAR_A - h_slope * (zc - zh) + 0.001, zc))
    for u0, u1 in ((0.04, 0.42), (-0.42, -0.04)):
        b.plate(centre, (-1, 0, 0), wall, [(u0, -0.16), (u1, -0.16), (u1, 0.16), (u0, 0.16)], 0.004,
                "door", rim_category="dark")
    for side in (1, -1):
        life_rafts(b, side * 0.66, 5.95, 4, Z_HANGAR)
    # boat crane on the hangar, its jib stowed forward
    b.cylinder((0.58, 5.70, Z_HANGAR - 0.005), (0.58, 5.70, Z_HANGAR + 0.10), 0.04, 0.032, 10, "wall")
    b.beam((0.58, 5.70, Z_HANGAR + 0.09), (0.66, 5.22, Z_HANGAR + 0.30), 0.03, "wall")
    # flight-control cab on the hangar's after face
    z_cab = Z_HANGAR - 0.06
    b.box(0.44, 0.68, Y_HANGAR_A - h_slope * (z_cab - zh) - 0.02, Y_HANGAR_A + 0.05, z_cab - 0.10, z_cab + 0.02,
          "wall", top_category="roof", bottom=True)
    wall_plate(kit, b, (0, 1, 0), (0.56, Y_HANGAR_A + 0.05, z_cab - 0.035), 0.20, 0.06, "glass")
    b.cylinder((0, 5.80, Z_HANGAR - 0.005), (0, 5.80, Z_HANGAR + 0.008), 0.13, 0.13, 20, "roof")
    director(b, 0.40, 6.30, Z_HANGAR, 1, 0.9)
    director(b, -0.40, 6.30, Z_HANGAR, 1, 0.9)

    # ---- detail ----------------------------------------------------------------------
    # Faces built while b.detail is True are small fittings: LOD 1 drops them and the atlas
    # gives them little room (blender_kit.unwrap_atlas). Parts big enough to read from afar
    # are built with it False.
    b.detail = True

    for side in (1, -1):
        # lifelines along the main deck to the hangar, safety nets along the flight deck
        railing(kit, b, deck_edge(side, -8.22, Y_HANGAR + 0.05, step=0.10))
        pts = [Vector(p) for p in deck_edge(side, Y_HANGAR_A, 8.43, inset=0.0, step=0.12)]
        out = Vector((side * 0.07, 0, -0.018))
        for a, c in zip(pts, pts[1:]):
            b.face([b.vert(a), b.vert(c), b.vert(c + out), b.vert(a + out)], "dark", want=(0, 0, 1))
        # bollards, ventilators
        for y in (-7.75, -6.05, -4.8, -2.55, 2.45, 3.8, 5.0):
            x = side * (deck_half(t_at(y)) - 0.09)
            for dy in (-0.03, 0.03):
                b.cylinder((x, y + dy, deck_at(y, x) - 0.005), (x, y + dy, deck_at(y, x) + 0.03), 0.013, 0.013,
                           8, "dark")
        for x, y in ((0.72, -4.95), (0.66, -3.70), (0.66, 2.55), (0.66, 3.85)):
            x *= side
            z = deck_at(y, x)
            b.cylinder((x, y, z - 0.005), (x, y, z + 0.05), 0.022, 0.022, 8, "wall")
            b.cylinder((x, y, z + 0.05), (x, y, z + 0.07), 0.04, 0.03, 10, "wall")
        # anchor windlasses and their cables to the hawse pipes
        zc = deck_at(-7.40, 0.16)
        zp = deck_at(-7.80, 0.13)
        b.cylinder((side * 0.16, -7.40, zc - 0.01), (side * 0.16, -7.40, zc + 0.035), 0.035, 0.03, 12, "dark")
        b.beam((side * 0.16, -7.40, zc + 0.008), (side * 0.13, -7.80, zp + 0.008), 0.015, "dark")
        b.cylinder((side * 0.13, -7.80, zp - 0.005), (side * 0.13, -7.80, zp + 0.005), 0.02, 0.02, 10, "dark")
        # anchor in its hawse pocket, hull number, draft marks
        hull_plate(kit, b, surface, side, -7.62, 0.66, kit.octagon(0.06), "dark")
        hull_plate(kit, b, surface, side, -7.62, 0.66, [(-0.007, -0.03), (0.007, -0.03), (0.007, 0.045),
                                                        (-0.007, 0.045)], "barrel", thickness=0.01)
        hull_plate(kit, b, surface, side, -7.62, 0.66, [(-0.044, -0.008), (-0.032, -0.042), (0.032, -0.042),
                                                        (0.044, -0.008), (0.026, -0.026), (-0.026, -0.026)],
                   "barrel", thickness=0.01)
        kit.text_on_hull(b, surface, "64", side, -6.70, 0.46, 0.30, "white")
        for y in (-7.70, 8.20):
            for z in (0.05, 0.13, 0.21, 0.29):
                hull_plate(kit, b, surface, side, y, z, [(-0.018, -0.006), (0.018, -0.006), (0.018, 0.006),
                                                         (-0.018, 0.006)], "white", thickness=0.002)
        # doors: deckhouse ends, tower, hangar
        for y in (-2.12, 2.02):
            wall_plate(kit, b, (side, 0, 0), (side * HOUSE_W, y, deck_at(y, HOUSE_W) + 0.09), 0.06, 0.14, "door")
        wall_plate(kit, b, (side, 0, slope), (side * (TOWER_W - slope * 0.08), -1.35, Z01 + 0.08), 0.06, 0.14,
                   "door")
        for y in (0.33, 1.20):
            wall_plate(kit, b, (side, 0, 0.048), (side * (W02 - 0.048 * 0.09), y, Z01 + 0.08), 0.06, 0.14, "door")
        # replenishment kingposts on the 01 level
        b.beam((side * 0.70, 1.25, Z01 - 0.01), (side * 0.70, 1.25, Z01 + 0.52), 0.03, "mast")
        b.beam((side * 0.70, 1.25, Z01 + 0.50), (side * 0.84, 1.25, Z01 + 0.50), 0.02, "mast")
        b.beam((side * 0.70, 1.25, Z01 + 0.06), (side * 0.80, 1.25, Z01 + 0.42), 0.016, "mast")
        zdoor = deck_at(5.8, HANGAR_W) + 0.09
        wall_plate(kit, b, (side, 0, h_slope), (side * (HANGAR_W - h_slope * (zdoor - zh)), 5.80, zdoor), 0.06,
                   0.14, "door")
        # chaff launchers by the bridge
        b.detail = False
        x = side * 0.44
        b.box(x - 0.04, x + 0.04, -2.22, -2.14, Z01 - 0.005, Z01 + 0.04, "dark")
        for dy in (-0.02, 0.0, 0.02):
            b.cylinder((x, -2.18 + dy, Z01 + 0.035), (x + side * 0.04, -2.18 + dy, Z01 + 0.09), 0.01, 0.01, 6,
                       "barrel", cap_category="dark")
        # satellite-communication domes on the 01 level beside the after stack
        x = side * 0.60
        b.cylinder((x, 1.55, Z01 - 0.01), (x, 1.55, Z01 + 0.14), 0.03, 0.026, 8, "wall")
        b.cylinder((x, 1.55, Z01 + 0.14), (x, 1.55, Z01 + 0.18), 0.07, 0.07, 16, "white", caps=(True, False))
        b.dome((x, 1.55, Z01 + 0.18), 0.07, 0.065, 16, 4, "white")
        # boat davits and whip antennas
        b.detail = True
        for y in (-0.40, 0.02):
            b.beam((side * 0.75, y, Z01), (side * 0.75, y, Z01 + 0.22), 0.014, "rail")
            b.beam((side * 0.75, y, Z01 + 0.22), (side * 0.58, y, Z01 + 0.22), 0.014, "rail")
        for (x0, y0, z0, h) in ((0.62, -0.68, Z01, 0.50), (0.38, 0.50, Z02, 0.42), (0.70, 6.45, Z_HANGAR, 0.40),
                                (0.76, -1.95, Z01, 0.44), (0.40, 1.60, Z02, 0.36), (0.68, 5.62, Z_HANGAR, 0.34)):
            b.beam((side * x0, y0, z0), (side * (x0 + 0.07), y0, z0 + h), 0.008, "mast")

    # flight-deck safety net across the stern
    t_end = t_at(8.43)
    bd = deck_half(t_end)
    a, c = Vector((-bd, 8.43, deck_z(t_end))), Vector((bd, 8.43, deck_z(t_end)))
    out = Vector((0, 0.07, -0.018))
    b.face([b.vert(a), b.vert(c), b.vert(c + out), b.vert(a + out)], "dark", want=(0, 0, 1))

    # lifelines on the 01 level (round the deckhouse, outside the tower), tower roof, hangar roof,
    # after deckhouse roof
    roof = kit.inset_polygon(hp, 0.03)
    railing(kit, b, [(x, y, Z01) for x, y in roof + roof[:1]], height=0.045, spacing=0.11)
    top = kit.inset_polygon(plan, slope * (Z_TOWER - Z01) + 0.02)
    railing(kit, b, [(x, y, Z_TOWER) for x, y in top + top[:1]], height=0.045, spacing=0.11)
    htop = kit.inset_polygon(hangar, h_slope * (Z_HANGAR - zh) + 0.02)
    railing(kit, b, [(x, y, Z_HANGAR) for x, y in htop + htop[:1]], height=0.045, spacing=0.11)
    atop = kit.inset_polygon([(W02, Y02_F), (W02, Y02_A), (-W02, Y02_A), (-W02, Y02_F)], 0.035)
    railing(kit, b, [(x, y, Z02) for x, y in atop], height=0.04, spacing=0.11)  # open at the tower
    deck_text(b, "64", 8.06, 0.30)
    wall_plate(kit, b, (0, 1, 0), (0.0, 8.43, 0.30), 0.50, 0.20, "door")                # stern gate
    b.box(-0.07, 0.07, -7.68, -7.58, deck_at(-7.63) - 0.01, deck_at(-7.63) + 0.015, "door")  # bow hatch

    # mast fittings: navigation radar, electronic-support pods, yardarm lights
    b.detail = False
    b.box(-0.07, 0.07, yc_m - 0.56, yc_m - 0.30, 2.47, 2.49, "mast", top_category="roof")  # off the mast's face
    b.cylinder((0, yc_m - 0.47, 2.49), (0, yc_m - 0.47, 2.52), 0.014, 0.014, 6, "dark")
    b.box(-0.17, 0.17, yc_m - 0.48, yc_m - 0.46, 2.52, 2.55, "dark")
    for x in (-0.28, 0.28):
        b.box(x - 0.022, x + 0.022, pole_y - 0.01, pole_y + 0.035, 3.20, 3.24, "white")
    # stack exhaust pipes
    for ztop, yc, half_l in (s1, s2):
        for x in (-0.14, -0.06, 0.06, 0.14):
            b.cylinder((x, yc, ztop + 0.02), (x, yc + 0.012, ztop + 0.07), 0.025, 0.025, 8, "dark")
    b.detail = False

    return b.finish(NAME + "_base")


def build_flag(kit):
    """The ensign on the after mast's gaff: two-sided grid, map1 = map2 = 0..1 with u = 0 at the
    hoist (the flag shader's wave grows along map2's u)."""
    import bmesh
    import bpy
    y_hoist, z_top, width, height = 0.95, 2.03, 0.42, 0.28
    nu, nv = 12, 8
    bm = bmesh.new()
    uv1 = bm.loops.layers.uv.new("map1")
    uv2 = bm.loops.layers.uv.new("map2")
    for side, dx in ((1, 0.001), (-1, -0.001)):
        grid = [[bm.verts.new((dx, y_hoist + width * i / nu, z_top - height + height * j / nv))
                 for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv):
                q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                if side < 0:
                    q.reverse()
                f = bm.faces.new(q)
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


# --- painted details ----------------------------------------------------------------------

def procedural(nt_kit):
    """Albedo details the flat category colors can't give: boot topping, plate seams and sea
    staining on the hull, panel lines on the walls, window frames, the flight-deck markings and
    its tie-down grid. Lines are wider than the destroyer's: the atlas spreads the same 2048
    pixels over a ship nearly twice as long."""

    def pos(nt):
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

    def mix(nt, fac, base, color):
        m = nt.nodes.new("ShaderNodeMix")
        m.data_type = "RGBA"
        nt.links.new(fac, m.inputs["Factor"])
        nt.links.new(base, m.inputs["A"])
        m.inputs["B"].default_value = (*nt_kit.srgb(*color), 1.0)
        return m.outputs["Result"]

    def scale(nt, base, k):
        out = nt.nodes.new("ShaderNodeVectorMath")
        out.operation = "SCALE"
        nt.links.new(base, out.inputs[0])
        nt.links.new(k, out.inputs["Scale"])
        return out.outputs[0]

    def lines(nt, base, coord, period_scale, width, shade):
        """Darken `base` where frac(coord * period_scale + 0.5) < width (the half period keeps
        a coordinate of 0, a flat roof's along_wall, off the line)."""
        fr = math_node(nt, "FRACT", _madd(nt, coord, period_scale, 0.5))
        lt = math_node(nt, "LESS_THAN", fr, width)
        k = _madd(nt, lt, shade - 1.0, 1.0)
        return scale(nt, base, k)

    def _madd(nt, a, b, c):
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = "MULTIPLY_ADD"
        nt.links.new(a, m.inputs[0])
        m.inputs[1].default_value = b
        m.inputs[2].default_value = c
        return m.outputs[0]

    def along_wall(nt, sep):
        """Distance along a wall, whatever way it faces: position . (-ny, nx). A flat roof
        (normal straight up) reads 0."""
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nrm = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], nrm.inputs[0])
        a = math_node(nt, "MULTIPLY", sep.outputs["Y"], nrm.outputs["X"])
        c = math_node(nt, "MULTIPLY", sep.outputs["X"], nrm.outputs["Y"])
        return math_node(nt, "SUBTRACT", a, c)

    def hull_detail(nt, base):
        sep = pos(nt)
        out = lines(nt, base, sep.outputs["Z"], 7.0, 0.09, 0.86)          # strakes, 0.143 apart
        out = lines(nt, out, sep.outputs["Y"], 1.1, 0.016, 0.86)          # plate butts
        grime = nt.nodes.new("ShaderNodeMapRange")                        # sea staining above the waterline
        nt.links.new(sep.outputs["Z"], grime.inputs["Value"])
        grime.inputs["From Min"].default_value = 0.03
        grime.inputs["From Max"].default_value = 0.16
        grime.inputs["To Min"].default_value = 0.72
        grime.inputs["To Max"].default_value = 1.0
        out = scale(nt, out, grime.outputs[0])
        # rows of scuttles in the forward and after hull, clear of the hull number
        z, y = sep.outputs["Z"], sep.outputs["Y"]
        dots = math_node(nt, "LESS_THAN", math_node(nt, "FRACT", _madd(nt, y, 11.0, 0.5)), 0.30)
        for z0, z1, y0, y1 in ((0.485, 0.515, -6.30, -3.40), (0.455, 0.485, 4.55, 7.95)):
            inside = math_node(nt, "MULTIPLY",
                               math_node(nt, "MULTIPLY", math_node(nt, "GREATER_THAN", z, z0),
                                         math_node(nt, "LESS_THAN", z, z1)),
                               math_node(nt, "MULTIPLY", math_node(nt, "GREATER_THAN", y, y0),
                                         math_node(nt, "LESS_THAN", y, y1)))
            out = mix(nt, math_node(nt, "MULTIPLY", inside, dots), out, (34, 36, 38))
        for limit, color in ((0.03, (32, 32, 34)), (-0.08, (112, 40, 34))):  # boot topping, antifouling
            out = mix(nt, math_node(nt, "LESS_THAN", sep.outputs["Z"], limit), out, color)
        return out

    def wall_detail(nt, base):
        sep = pos(nt)
        out = lines(nt, base, sep.outputs["Z"], 8.0, 0.10, 0.88)
        return lines(nt, out, along_wall(nt, sep), 3.0, 0.035, 0.88)

    def glass_detail(nt, base):
        sep = pos(nt)
        fr = math_node(nt, "FRACT", _madd(nt, along_wall(nt, sep), 12.0, 0.5))
        frame = math_node(nt, "LESS_THAN", fr, 0.26)
        return mix(nt, frame, base, (84, 88, 92))

    def door_detail(nt, base):
        sep = pos(nt)
        return lines(nt, base, sep.outputs["Z"], 55.0, 0.25, 0.86)

    def deck_detail(nt, base):
        sep = pos(nt)
        x, y = sep.outputs["X"], sep.outputs["Y"]
        # flight deck: landing circle, centreline, athwartships line, then tie-down dots
        dy = math_node(nt, "SUBTRACT", y, 7.35)
        dist = math_node(nt, "SQRT", math_node(nt, "ADD", math_node(nt, "MULTIPLY", x, x),
                                               math_node(nt, "MULTIPLY", dy, dy)))
        ring = math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", dist, 0.50)), 0.018)
        line = math_node(nt, "MULTIPLY", math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", x), 0.014),
                         math_node(nt, "GREATER_THAN", y, 6.62))
        cross = math_node(nt, "MULTIPLY", math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", dy), 0.012),
                          math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", x), 0.42))
        marks = math_node(nt, "MAXIMUM", math_node(nt, "MAXIMUM", ring, line), cross)
        flight = math_node(nt, "MULTIPLY", math_node(nt, "GREATER_THAN", y, 6.58), math_node(nt, "LESS_THAN", y, 8.40))
        out = mix(nt, math_node(nt, "MULTIPLY", marks, flight), base, (205, 205, 198))
        dots = None
        for coord in (x, y):
            d = math_node(nt, "LESS_THAN", math_node(nt, "FRACT", math_node(nt, "MULTIPLY", coord, 9.0)), 0.16)
            dots = d if dots is None else math_node(nt, "MULTIPLY", dots, d)
        k = _madd(nt, math_node(nt, "MULTIPLY", dots, flight), -0.45, 1.0)
        out = scale(nt, out, k)
        # elsewhere: faint deck-plate seams across the ship
        seams = math_node(nt, "LESS_THAN", math_node(nt, "FRACT", _madd(nt, y, 2.2, 0.5)), 0.03)
        return scale(nt, out, _madd(nt, math_node(nt, "MULTIPLY", seams, math_node(nt, "LESS_THAN", y, 6.58)),
                                     -0.12, 1.0))

    def vls_detail(nt, base):
        """Module boundaries: every eight cells a darker joint, so a field reads as launchers."""
        sep = pos(nt)
        out = lines(nt, base, sep.outputs["Y"], 2.8, 0.06, 0.7)
        return lines(nt, out, sep.outputs["X"], 6.25, 0.06, 0.7)

    return {("hull", "albedo"): hull_detail, ("deck", "albedo"): deck_detail, ("wall", "albedo"): wall_detail,
            ("glass", "albedo"): glass_detail, ("door", "albedo"): door_detail, ("vls", "albedo"): vls_detail}
