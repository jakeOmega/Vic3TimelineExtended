"""Modern nuclear supercarrier (issue #2228): te_carrier_modern.

Serves ``ship_type_nuclear_supercarrier`` and ``ship_type_fleet_carrier``, told apart by what
stands on their locators (gen_fleet_entities.MODELS). Proportions follow a Nimitz with a
Ford-style island, drawn at the length of vanilla's aircraft carrier (16.1 units over the
flight deck) so the template's foam and damage effects still fit: about 20.7 m to the unit.

- A flight deck on its own slab, overhanging the hull on sponsons, with the angled landing
  deck to port and four deck-edge elevators cut into its outline (three to starboard, one to
  port aft). The deck is 3.5 wide against a real Nimitz's 3.7 at this scale (the wave's
  ceiling is about 3.6).
- A compact island to starboard, aft of amidships: flat radar faces on its chamfers, a
  bridge with outward-leaning windows, primary flight control overhanging the deck, a
  mast with a planar air-search array, yards, domes and the ensign's gaff, and the hull
  number on both sides.
- Catwalks with rails along the deck edges, weapon sponsons at the four quarters and the
  angled deck's forward end, jet-blast deflectors behind the four catapults, the landing
  signal officer's platform and the optical landing aid on the port quarter.
- The deck markings are painted by ``procedural``: the landing area (dashed centreline,
  edge line and the red and white foul line), arresting wires, the four catapult tracks,
  hazard-striped elevator outlines and tie-down points. The deck numbers are lettering
  laid flat on the deck, as text can't be painted from position.

The aircraft and weapons are attachments on locators: ``plane_01``-``plane_10`` (parking
spots for ``te_jet_fighter``, or ``te_prop_fighter`` on the fleet carrier), ``helo_01``-``02``
(``te_helicopter``), and six ``mount_*`` sponsons for RAM launchers and close-in guns. Ships
fire to starboard (vanilla's carrier turns only its starboard guns), so the port mounts are
static, as vanilla's are.
"""

from __future__ import annotations

import math

NAME = "te_carrier_modern"
# Below this share of the screen the base drops its detail faces (rails, lettering, small
# fittings); the asset's lod_percentages must say the same.
LOD_PERCENT = [16.0]

Z_FD = 1.00            # flight deck
Z_SLAB = 0.93          # underside of the flight deck slab = top of the hull
Y_DECK_BOW, Y_DECK_STERN = -8.05, 8.05
Y_STEM, Y_TRANSOM = -8.00, 7.85
HULL_LEN = Y_TRANSOM - Y_STEM

# Flight deck outline: (y, half-width) from bow to stern on each side.
PORT_EDGE = [(-8.05, 0.62), (-7.55, 0.86), (-7.0, 1.05), (-6.3, 1.18), (-5.4, 1.30), (-4.2, 1.60),
             (-2.6, 1.92), (-0.6, 1.92), (4.0, 1.28), (7.85, 1.24), (8.05, 1.20)]
STBD_EDGE = [(-8.05, 0.62), (-7.55, 0.86), (-7.0, 1.05), (-6.3, 1.18), (-5.6, 1.28), (-4.8, 1.34),
             (-4.0, 1.36), (7.85, 1.36), (8.05, 1.32)]
# Deck-edge elevators: (side, inboard |x|, outboard |x|, y0, y1); +1 port, -1 starboard.
ELEVATORS = [(-1, 0.98, 1.54, -2.55, -1.60), (-1, 0.98, 1.54, -1.25, -0.30), (-1, 0.98, 1.54, 2.65, 3.60),
             (1, 0.98, 1.52, 4.35, 5.30)]
GAP = 0.014            # between an elevator platform and the deck around it
SKIRT_Y = (-7.97, 7.83)  # the sponson skirts run between these; the slab's underside closes the ends
# Island footprint (starboard), y from fore to aft, and its levels: the body's top, the bridge's,
# the roof's. The mast stands on the roof; the ensign hangs from its gaff.
XI0, XI1, YI0, YI1 = -1.42, -0.88, 0.85, 2.25
Z_ISL1, Z_ISL2, Z_ISL3 = 1.60, 1.70, 1.82
MAST_X, MAST_Y = -1.17, 1.42
FLAG_Y, FLAG_Z = 1.60, 2.48

# The angled deck: the landing area's centreline crosses the stern edge at LAND_X and runs
# toward the port bow at LAND_DEG; LAND_HALF is half the landing area's width.
LAND_DEG, LAND_X, LAND_HALF = 8.0, -0.06, 0.50
# Catapults: (aft end, forward end) of each track.
CATS = [((-0.32, -3.40), (-0.50, -7.75)), ((0.30, -3.90), (0.48, -7.85)),
        ((0.78, 0.40), (1.30, -3.30)), ((1.30, 0.60), (1.75, -2.60))]

# Locators on the base mesh, (x, y, z) or (x, y, z, yaw degrees: 0 bow, 90 port, 180 aft).
# Weapon mounts stand on sponsons just below the deck edge; the starboard ones turn to fire
# (vanilla's carrier pattern: rest at 315/225, fire_angle +45/-45), the port ones are static.
# Parking spots face 45 degrees inboard with their tails toward the deck edge, as vanilla's
# plane_02-04 do; none stands in the landing area or on a catapult. Two planes ride the
# starboard elevators (plane_04, plane_07: centred on the platform, which lies 0.003 below
# the deck). Spacing, for a jet 0.66 across and 0.79 long turned 45 degrees: along one row
# 0.95 apart keeps the wings clear; a deck plane 0.70 aft of an elevator plane, 0.32 further
# inboard, keeps them clear too.
Z_ELEV = Z_FD - 0.003
X_ELEV = -1.24
LOCATORS = {
    "root": (0.0, 0.0, 0.0),
    "loc_figurehead": (0.0, -8.04, 0.95),
    "mount_fwd_s": (-1.34, -6.10, 0.90, 315),
    "mount_fwd_p": (1.31, -6.10, 0.90, 45),
    "mount_waist_p": (1.66, -4.40, 0.90, 45),
    "mount_aft_s1": (-1.49, 6.20, 0.90, 225),
    "mount_aft_s2": (-1.46, 7.25, 0.90, 225),
    "mount_aft_p": (1.37, 7.05, 0.90, 135),
    "plane_01": (-0.85, -6.55, Z_FD, 45),
    "plane_02": (-0.90, -5.60, Z_FD, 45),
    "plane_10": (-0.90, -4.65, Z_FD, 45),
    "plane_03": (0.85, -6.30, Z_FD, 315),
    "plane_04": (X_ELEV, -0.78, Z_ELEV, 45),
    "plane_05": (-0.90, 0.30, Z_FD, 45),
    "plane_07": (X_ELEV, 3.10, Z_ELEV, 45),
    "plane_06": (-0.92, 3.80, Z_FD, 45),
    "plane_08": (-0.92, 4.75, Z_FD, 45),
    "plane_09": (-0.92, 5.70, Z_FD, 45),
    "helo_01": (0.95, -5.10, Z_FD, 0),
    "helo_02": (-0.95, 6.75, Z_FD, 0),
}
# What stands on the locators while the ship is baked (ambient occlusion): only what both
# ship types mount. Every other mount differs between them (a RAM launcher on one, a close-in
# gun or nothing on the other), and the aircraft stay out too, as their shadows would be
# baked into a deck they don't always stand on.
_RAM, _CIWS = "te_ram_launcher", "te_ciws"
_JET, _PROP, _HELO = "te_jet_fighter", "te_prop_fighter", "te_helicopter"
MOUNTS = {"mount_aft_s2": _CIWS}
# One per ship type, its high level (gen_fleet_entities.MODELS has every level).
VARIANTS = {
    "nuclear_supercarrier": {
        **MOUNTS, "mount_fwd_s": _RAM, "mount_fwd_p": _CIWS, "mount_waist_p": _CIWS, "mount_aft_s1": _RAM,
        "mount_aft_p": _RAM,
        **{f"plane_{i:02d}": _JET for i in range(1, 11)}, "helo_01": _HELO, "helo_02": _HELO,
    },
    "fleet_carrier": {
        **MOUNTS, "mount_fwd_s": _CIWS, "mount_aft_p": _CIWS,
        **{loc: _PROP for loc in ("plane_01", "plane_02", "plane_04", "plane_06", "plane_07", "plane_08",
                                  "plane_09")},
        "helo_02": _HELO,
    },
}


# --- hull lines ---------------------------------------------------------------------------

def t_at(y):
    return (y - Y_STEM) / HULL_LEN


def top_half(t):
    """Half-width of the hull at its top (under the flight deck)."""
    if t < 0.28:
        return 0.10 + 1.10 * math.sin(max(t, 0.0) / 0.28 * math.pi / 2) ** 0.75
    if t <= 0.90:
        return 1.20
    return 1.20 - 0.08 * ((t - 0.90) / 0.10) ** 2


def waterline_half(t):
    if t < 0.40:
        return 0.98 * math.sin(max(t, 0.0) / 0.40 * math.pi / 2) ** 1.1
    if t <= 0.80:
        return 0.98
    return 0.98 - 0.08 * ((t - 0.80) / 0.20) ** 2


def keel_z(t):
    if t > 0.86:
        return -0.40 + 0.22 * ((t - 0.86) / 0.14) ** 1.5
    return -0.40


def rake(t):
    """Aft shift per unit of depth below the deck: the raked stem."""
    return 0.48 * (1.0 - t / 0.12) ** 2 if t < 0.12 else 0.0


def fullness(t):
    """Superellipse exponent of the underwater section: fine forward, boxy amidships."""
    return 2.0 + 2.5 * min(1.0, t / 0.35)


def build_hull(kit):
    b = kit.Builder()
    stations = 56
    n_above, n_below = 4, 6
    rings = []
    for i in range(stations):
        s = i / (stations - 1)
        t = 0.6 * s + 0.4 * (1 - math.cos(s * math.pi / 2))  # denser toward the bow
        y0 = Y_STEM + t * HULL_LEN
        zd, bd, bw, zk = Z_SLAB, top_half(t), waterline_half(t), keel_z(t)
        n, r = fullness(t), rake(t)
        prof = []  # port side, deck edge -> waterline -> keel
        for k in range(n_above, 0, -1):
            u = k / n_above
            prof.append((bw + (bd - bw) * u ** 0.5, zd * u))
        for k in range(n_below + 1):
            th = (math.pi / 2) * (1 - k / n_below)
            prof.append((bw * math.sin(th) ** (2 / n), zk * math.cos(th) ** (2 / n)))
        ring_xz = prof + [(-x, z) for x, z in reversed(prof[:-1])]
        verts = [b.vert((x, y0 + r * (zd - z), z)) for x, z in ring_xz]
        centre = b.vert((0.0, y0, zd))
        rings.append((verts, centre))

    for (ra, ca), (rb, cb) in zip(rings, rings[1:]):
        # ring order (port top -> keel -> starboard top) x aft winds every side quad outward
        for j in range(len(ra) - 1):
            b.face([ra[j], ra[j + 1], rb[j + 1], rb[j]], "hull", smooth=True)
        # the top, hidden under the flight deck: marked as detail so it takes little of the atlas
        # (the hull has no LOD 1 to drop it from)
        b.detail = True
        b.face([ra[0], rb[0], cb, ca], "deck", want=(0, 0, 1))
        b.face([ca, cb, rb[-1], ra[-1]], "deck", want=(0, 0, 1))
        b.detail = False
    verts, centre = rings[-1]
    b.face(verts + [centre], "hull", want=(0, 1, 0))   # transom

    # bulbous bow, its after end buried in the stem
    zb = -0.24
    prev = None
    for y, r in ((-7.30, 0.15), (-7.62, 0.15), (-7.76, 0.12), (-7.84, 0.07), (-7.87, 0.0)):
        if prev is not None:
            b.cylinder((0, prev[0], zb), (0, y, zb), prev[1], r, 12, "hull", caps=(prev[0] == -7.30, False))
        prev = (y, r)
    obj = b.finish(NAME + "_hull")

    # second UV set: the side projection the hull damage shader reads, measured on vanilla's
    # hull_aircraftcarrier.mesh (pdx_mesh_names.py --damage-uv): u = 0.4948 - 0.0601 y,
    # v = 0.6753 - 0.0601 z. Its deck isn't a straight projection; the hull's top is hidden
    # under the flight deck, so the fit's line serves. map1 first, so the atlas unwrap lands
    # on UV set 0.
    obj.data.uv_layers.new(name="map1")
    uv2 = obj.data.uv_layers.new(name="map2")
    obj.data.uv_layers.active_index = 0
    mesh = obj.data
    for poly in mesh.polygons:
        is_deck = poly.normal.z > 0.9
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            if is_deck:
                u, v_pdx = 0.5032 - 0.0391 * co.y, 0.2208 - 0.0108 * co.x
            else:
                u, v_pdx = 0.4948 - 0.0601 * co.y, 0.6753 - 0.0601 * co.z
            uv2.data[li].uv = (u, 1.0 - v_pdx)
    return obj


# --- deck outline -------------------------------------------------------------------------

def edge_half(chain, y):
    if y <= chain[0][0]:
        return chain[0][1]
    for (y0, h0), (y1, h1) in zip(chain, chain[1:]):
        if y <= y1:
            return h0 + (h1 - h0) * (y - y0) / (y1 - y0)
    return chain[-1][1]


def side_chain(side):
    """The deck edge on one side as (x, y) points from bow to stern, notched for the elevators."""
    chain = PORT_EDGE if side > 0 else STBD_EDGE
    notches = [(e[3] - GAP, e[4] + GAP, e[1] - GAP) for e in ELEVATORS if e[0] == side]
    ys = sorted({y for y, _ in chain} | {n[0] for n in notches} | {n[1] for n in notches})
    out = []
    for y in ys:
        h = edge_half(chain, y)
        notch = next((n for n in notches if n[0] - 1e-9 <= y <= n[1] + 1e-9), None)
        if notch is None:
            out.append((side * h, y))
        elif abs(y - notch[0]) < 1e-9:
            out += [(side * h, y), (side * notch[2], y)]
        elif abs(y - notch[1]) < 1e-9:
            out += [(side * notch[2], y), (side * h, y)]
    return out


def deck_outline():
    poly = side_chain(-1) + list(reversed(side_chain(1)))
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    return poly if area > 0 else list(reversed(poly))


def in_elevator(side, y, pad=0.0):
    return any(e[0] == side and e[3] - GAP - pad <= y <= e[4] + GAP + pad for e in ELEVATORS)


def edge_runs(side, y0, y1, step, skip):
    """Runs of deck-edge points (x, y, outward unit normal) on one side between y0 and y1,
    broken where skip(y) is true."""
    from mathutils import Vector
    chain = PORT_EDGE if side > 0 else STBD_EDGE
    ys = sorted({y for y, _ in chain if y0 < y < y1}
                | {y0 + (y1 - y0) * i / max(1, int((y1 - y0) / step)) for i in range(int((y1 - y0) / step) + 1)})
    runs, run = [], []
    for y in ys:
        if skip(y):
            if len(run) > 1:
                runs.append(run)
            run = []
            continue
        x = side * edge_half(chain, y)
        dy = 0.01
        tx = side * (edge_half(chain, y + dy) - edge_half(chain, y - dy))
        tang = Vector((tx, 2 * dy)).normalized()
        nrm = Vector((tang.y, -tang.x))
        if nrm.x * side < 0:
            nrm = -nrm
        run.append((x, y, nrm))
    if len(run) > 1:
        runs.append(run)
    return runs


def landing_frame():
    """(origin, along, across): the landing area's centreline point at the stern edge, its
    unit direction toward the port bow, and the unit vector to its port side."""
    th = math.radians(LAND_DEG)
    return (LAND_X, Y_DECK_STERN), (math.sin(th), -math.cos(th)), (math.cos(th), math.sin(th))


# --- helpers ------------------------------------------------------------------------------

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


def hull_patch(b, surface, side, y0, y1, z0, z1, category, nu=4, nv=2, offset=0.003):
    """A panel that follows the hull side (hangar openings on a flared hull): a grid of
    points cast onto the hull and lifted off it by `offset`."""
    grid = []
    for i in range(nu + 1):
        col = []
        for j in range(nv + 1):
            loc, n = surface.side_point(side, y0 + (y1 - y0) * i / nu, z0 + (z1 - z0) * j / nv)
            if loc is None:
                return
            col.append(b.vert(loc + n * offset))
        grid.append(col)
    for i in range(nu):
        for j in range(nv):
            b.face([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]], category, want=(side, 0, 0))


def text_on_plane(b, text, centre, right, up, size, category, resolution=3):
    """Lettering on a flat surface: `right` and `up` are the reader's axes (unit vectors);
    the letters face right x up. Marked as detail."""
    import bpy
    from mathutils import Vector
    curve = bpy.data.curves.new("te_text", "FONT")
    curve.body = text
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.resolution_u = resolution
    tmp = bpy.data.objects.new("te_text", curve)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    mesh = tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    c, r, u = Vector(centre), Vector(right), Vector(up)
    normal = r.cross(u)
    verts = [b.vert(c + r * v.co.x + u * v.co.y) for v in mesh.vertices]
    old, b.detail = b.detail, True
    for poly in mesh.polygons:
        b.face([verts[i] for i in poly.vertices], category, want=tuple(normal))
    b.detail = old
    tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(curve)


def spy_panel(kit, b, plan, side, z_base, slope, zc, radius):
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
    b.plate(centre, u_axis, up, kit.octagon(radius), 0.012, "panel", rim_category="wall")


def knee(b, x_hull, x_out, y0, y1, z_lo, z_hi, category):
    """A triangular bracket under a sponson: from the hull side at z_lo up to the platform's
    underside at z_hi, reaching out to x_out."""
    side = 1 if x_out > x_hull else -1
    a = [b.vert((x_hull, y, z_lo)) for y in (y0, y1)]
    h = [b.vert((x_hull, y, z_hi)) for y in (y0, y1)]
    o = [b.vert((x_out, y, z_hi)) for y in (y0, y1)]
    b.face([a[0], h[0], o[0]], category, want=(0, -1, 0))
    b.face([a[1], h[1], o[1]], category, want=(0, 1, 0))
    b.face([a[0], a[1], o[1], o[0]], category, want=(side, 0, -1))


def sponson(kit, b, surface, side, x, y, r):
    """A weapon platform at the deck edge: an octagon at z 0.86-0.90 on an arm and a knee
    from the hull, with a rail round its outer half."""
    zt = 0.90
    plat = [(x + r * math.cos(math.pi / 8 + i * math.pi / 4), y + r * math.sin(math.pi / 8 + i * math.pi / 4))
            for i in range(8)]
    b.prism(plat, zt - 0.04, zt, "hull", top_category="roof", bottom=True)
    loc, _ = surface.side_point(side, y, 0.80)
    xh = loc.x - side * 0.03 if loc is not None else side * 1.1
    b.box(min(xh, x), max(xh, x), y - r * 0.75, y + r * 0.75, zt - 0.04, zt - 0.003, "hull",
          top_category="roof", bottom=True)
    knee(b, xh, x + side * r * 0.5, y - 0.05, y + 0.05, 0.60, zt - 0.04, "hull")
    old, b.detail = b.detail, True
    ring = [(x + (r - 0.012) * math.cos(a), y + (r - 0.012) * math.sin(a), zt)
            for a in (math.radians(d) for d in range(-90, 91, 30))]
    if side < 0:
        ring = [(2 * x - px, py, pz) for px, py, pz in ring]
    b.railing(ring, height=0.04, spacing=0.07)
    b.detail = old


def jet_blast_deflector(b, aft, fwd):
    """A raised deflector panel just aft of a catapult's start, leaning aft."""
    from mathutils import Vector
    a, f = Vector((*aft, 0.0)), Vector((*fwd, 0.0))
    back = (a - f).normalized()
    across = Vector((-back.y, back.x, 0.0))
    p = a + back * 0.14 + Vector((0, 0, Z_FD))
    rise = (back * 0.045 + Vector((0, 0, 0.065)))
    up = rise.normalized()
    if across.cross(up).dot(-back) < 0:   # the panel's face looks forward, at the aircraft
        across = -across
    b.plate(p + up * rise.length / 2, across, up,
            [(-0.17, -rise.length / 2), (0.17, -rise.length / 2), (0.17, rise.length / 2),
             (-0.17, rise.length / 2)], 0.012, "roof", rim_category="dark")
    for s in (-0.12, 0.0, 0.12):   # hydraulic struts behind it
        base = p + back * 0.07 + across * s
        b.beam(base, p + across * s + rise * 0.7, 0.008, "dark")


# --- superstructure -----------------------------------------------------------------------

ISLAND_SLOPE = 0.06


def island_plan():
    c = 0.15
    return [(XI1, YI0 + c), (XI1, YI1 - c), (XI1 - c, YI1), (XI0 + c, YI1), (XI0, YI1 - c), (XI0, YI0 + c),
            (XI0 + c, YI0), (XI1 - c, YI0)]


def build_island(kit, b):
    from mathutils import Vector
    plan = island_plan()
    slope = ISLAND_SLOPE
    z0 = Z_FD - 0.01
    # the island body, with a band of windows across its front on the third level
    front = {5: "glass", 6: "glass", 7: "glass", "default": "wall"}
    b.stacked_prism(plan, [(z0, 1.30, "wall"), (1.30, 1.34, front), (1.34, Z_ISL1, "wall")], slope=slope,
                    top_category="roof")
    for side in (1, 3, 5, 7):   # radar faces on the chamfers: fore and aft, both sides
        spy_panel(kit, b, plan, side, z0, slope, 1.47, 0.105)
    # bridge: windows leaning outward, then the flag level
    plan_b = kit.inset_polygon(plan, slope * (Z_ISL1 - z0))
    lean = -0.35
    b.stacked_prism(plan_b, [(Z_ISL1, Z_ISL2, {4: "wall", "default": "glass"})], slope=lean, top_category="roof")
    plan_c = kit.inset_polygon(plan_b, lean * (Z_ISL2 - Z_ISL1))
    b.stacked_prism(plan_c, [(Z_ISL2, Z_ISL3, "wall")], slope=0.04, top_category="roof")
    # primary flight control, overhanging the deck at the island's after port corner
    pri = [(XI1 + 0.06, 1.78), (XI1 + 0.06, 2.18), (XI1 - 0.17, 2.18), (XI1 - 0.17, 1.78)]
    b.stacked_prism(pri, [(Z_ISL3, Z_ISL3 + 0.08, {2: "wall", "default": "glass"}),
                          (Z_ISL3 + 0.08, Z_ISL3 + 0.12, "wall")], slope=-0.15, top_category="roof")
    b.box(pri[2][0], pri[0][0], pri[0][1], pri[1][1], Z_ISL3 - 0.012, Z_ISL3 + 0.002, "wall", bottom=True)
    z_pri = Z_ISL3 + 0.12

    # mast: a tapered tower on the roof, platform, planar air-search array, yards, top
    mx, my = MAST_X, MAST_Y
    zm = Z_ISL3
    mast = [(mx + 0.085, my - 0.085), (mx + 0.085, my + 0.085), (mx - 0.085, my + 0.085), (mx - 0.085, my - 0.085)]
    b.stacked_prism(mast, [(zm, zm + 0.88, "mast")], slope=0.03, rake=0.03, top_category="mast")
    zp = zm + 0.30
    b.box(mx - 0.14, mx + 0.14, my - 0.22, my + 0.16, zp - 0.025, zp, "mast", top_category="roof")
    b.cylinder((mx, my - 0.16, zp), (mx, my - 0.18, zp + 0.06), 0.022, 0.022, 8, "dark")
    tilt = math.radians(15)
    b.plate(Vector((mx, my - 0.20, zp + 0.16)), (1, 0, 0), (0, math.sin(tilt), math.cos(tilt)),
            [(-0.16, -0.11), (0.16, -0.11), (0.16, 0.11), (-0.16, 0.11)], 0.022, "panel", rim_category="dark")
    b.cylinder((mx + 0.10, my + 0.12, zp), (mx + 0.10, my + 0.12, zp + 0.05), 0.035, 0.035, 12, "white",
               caps=(False, False))   # data-link radome on the platform's after corner
    b.dome((mx + 0.10, my + 0.12, zp + 0.05), 0.035, 0.03, 12, 3, "white")
    zy = zm + 0.62
    b.box(mx - 0.28, mx + 0.28, my + 0.01, my + 0.035, zy, zy + 0.02, "mast")
    b.box(mx - 0.18, mx + 0.18, my + 0.02, my + 0.045, zy + 0.14, zy + 0.16, "mast")
    for x in (mx - 0.25, mx + 0.25):   # electronic-support pods on the yard ends
        b.box(x - 0.02, x + 0.02, my - 0.01, my + 0.055, zy - 0.045, zy, "white")
    zt = zm + 0.88
    b.cylinder((mx, my + 0.026, zt), (mx, my + 0.026, zt + 0.06), 0.058, 0.052, 14, "white")   # TACAN
    b.cylinder((mx, my + 0.026, zt + 0.06), (mx, my + 0.03, zt + 0.42), 0.012, 0.007, 8, "mast")
    b.dome((mx, my + 0.03, zt + 0.41), 0.026, 0.026, 10, 3, "white")
    b.cylinder((mx, my + 0.05, FLAG_Z + 0.025), (mx, FLAG_Y + 0.40, FLAG_Z + 0.09), 0.006, 0.005, 6,
               "mast")   # gaff for the ensign
    # satellite-communication domes and fire-control directors on the roof
    for y in (YI0 + 0.16, YI1 - 0.22):
        x = XI0 + 0.13
        b.cylinder((x, y, Z_ISL3 - 0.005), (x, y, Z_ISL3 + 0.045), 0.055, 0.055, 16, "white", caps=(True, False))
        b.dome((x, y, Z_ISL3 + 0.045), 0.055, 0.055, 16, 4, "white")
    for x in (XI1 - 0.11, XI0 + 0.30):
        y = YI0 + 0.12
        b.cylinder((x, y, Z_ISL3 - 0.005), (x, y, Z_ISL3 + 0.045), 0.025, 0.022, 8, "wall")
        b.cylinder((x, y + 0.01, Z_ISL3 + 0.075), (x, y - 0.012, Z_ISL3 + 0.075), 0.04, 0.036, 12, "white",
                   cap_category="white")
    # exhaust vents for the ship's diesel generators, aft on the roof
    b.box(XI0 + 0.24, XI0 + 0.36, YI1 - 0.30, YI1 - 0.12, Z_ISL3 - 0.005, Z_ISL3 + 0.07, "wall", top_category="dark")

    # bridge wings at the navigation bridge, both sides, forward
    for side in (1, -1):
        x_wall = (XI1 if side > 0 else XI0) - side * slope * (Z_ISL1 - z0)
        xa, xb = sorted((x_wall - side * 0.02, x_wall + side * 0.10))
        b.box(xa, xb, YI0 + 0.04, YI0 + 0.30, Z_ISL1 - 0.02, Z_ISL1, "wall", top_category="roof", bottom=True)

    # ---- island detail ----
    b.detail = True
    for side in (1, -1):
        x_wall = (XI1 if side > 0 else XI0) - side * slope * (Z_ISL1 - z0)
        xo = x_wall + side * 0.088
        b.railing([(xo - side * 0.08, YI0 + 0.052, Z_ISL1), (xo, YI0 + 0.052, Z_ISL1), (xo, YI0 + 0.288, Z_ISL1),
                   (xo - side * 0.08, YI0 + 0.288, Z_ISL1)], height=0.035, spacing=0.06)
    for y in (YI0 + 0.30, YI1 - 0.40):   # doors onto the deck
        wall_plate(kit, b, (1, 0, slope), (XI1 - slope * 0.06 + 0.001, y, Z_FD + 0.06), 0.05, 0.11, "door")
    wall_plate(kit, b, (-1, 0, slope), (XI0 + slope * 0.06 - 0.001, YI0 + 0.70, Z_FD + 0.06), 0.05, 0.11, "door")
    # hull number on both sides
    for side in (1, -1):
        x = (XI1 if side > 0 else XI0) - side * slope * 0.20
        up = Vector((-side * slope, 0, 1)).normalized()
        text_on_plane(b, "82", (x + side * 0.004, (YI0 + YI1) / 2 + 0.05, 1.19), (0, side, 0), up, 0.32, "white")
    # lifelines round the roofs and the mast platform; vulture's row
    top = kit.inset_polygon(plan_c, 0.04 * (Z_ISL3 - Z_ISL2) + 0.015)
    b.railing([(x, y, Z_ISL3) for x, y in top + top[:1]], height=0.04, spacing=0.08)
    ring = kit.inset_polygon(pri, -0.15 * 0.12 + 0.012)
    b.railing([(x, y, z_pri) for x, y in ring + ring[:1]], height=0.035, spacing=0.08)
    b.railing([(mx - 0.13, my - 0.21, zp), (mx + 0.13, my - 0.21, zp), (mx + 0.13, my + 0.15, zp),
               (mx - 0.13, my + 0.15, zp), (mx - 0.13, my - 0.21, zp)], height=0.03, spacing=0.06)
    # whip antennas from the roof corners, dipoles hanging from the yards
    for (x0, y0, dx) in ((XI1 - 0.03, YI0 + 0.25, 0.05), (XI1 - 0.03, YI1 - 0.45, 0.05),
                         (XI0 + 0.03, YI0 + 0.25, -0.05), (XI0 + 0.03, YI1 - 0.10, -0.05),
                         (XI0 + 0.03, YI0 + 0.75, -0.06)):
        b.beam((x0, y0, Z_ISL3), (x0 + dx, y0, Z_ISL3 + 0.36), 0.006, "mast")
    for x in (mx - 0.20, mx - 0.12, mx + 0.12, mx + 0.20):
        b.beam((x, my + 0.02, zy), (x, my + 0.02, zy - 0.10), 0.005, "mast")
    b.detail = False


def build_base(kit, hull):
    from mathutils import Vector
    b = kit.Builder()
    surface = kit.Surface(hull)

    # flight deck slab and its elevators
    # The slab has no underside of its own: the skirts below close the overhang along both
    # sides, the hull closes the rest, and only the strips past the stem and the transom need
    # a face (an underside the size of the deck would take as much of the atlas as the deck).
    outline = deck_outline()
    b.prism(outline, Z_SLAB, Z_FD, "hull", top_category="deck")
    yb, ys = SKIRT_Y
    for y0, y1 in ((Y_DECK_BOW, yb), (ys, Y_DECK_STERN)):
        quad = [(-edge_half(STBD_EDGE, y0), y0), (edge_half(PORT_EDGE, y0), y0), (edge_half(PORT_EDGE, y1), y1),
                (-edge_half(STBD_EDGE, y1), y1)]
        b.face([b.vert((x, y, Z_SLAB)) for x, y in quad], "hull", want=(0, 0, -1))
    for side, x_in, x_out, y0, y1 in ELEVATORS:
        xa, xb = sorted((side * x_in, side * x_out))
        b.box(xa, xb, y0, y1, Z_FD - 0.042, Z_FD - 0.003, "hull", top_category="deck", bottom=True)
        # hangar opening in the hull side behind it
        hull_patch(b, surface, side, y0 + 0.06, y1 - 0.06, 0.50, 0.86, "dark")

    # sponson skirts: the overhang's underside, from the deck edge down to the hull side
    bow_ends = []
    for side in (1, -1):
        def skip(y, side=side):
            return in_elevator(side, y)
        for run in edge_runs(side, SKIRT_Y[0], SKIRT_Y[1], 0.25, skip):
            tops, bots, roots = [], [], []
            for x, y, _ in run:
                loc_top, _n = surface.side_point(side, y, Z_SLAB - 0.005)
                if loc_top is None:
                    continue
                over = abs(x) - abs(loc_top.x)
                zb = max(0.55, Z_SLAB - 0.55 * max(over, 0.0))
                loc_bot, _n = surface.side_point(side, y, zb)
                while loc_bot is None and zb < Z_SLAB - 0.02:   # past the raked stem: meet it higher up
                    zb += 0.02
                    loc_bot, _n = surface.side_point(side, y, zb)
                if loc_bot is None:
                    continue
                tops.append(b.vert((x, y, Z_SLAB)))
                bots.append(b.vert(loc_bot - Vector((side * 0.004, 0, 0))))
                roots.append(b.vert((loc_top.x - side * 0.004, y, Z_SLAB)))
            for i in range(len(tops) - 1):
                b.face([tops[i], tops[i + 1], bots[i + 1], bots[i]], "hull", want=(side, 0, -1))
            if tops:
                b.face([tops[0], bots[0], roots[0]], "hull", want=(0, -1, 0))
                b.face([tops[-1], bots[-1], roots[-1]], "hull", want=(0, 1, 0))
            if run[0][1] <= SKIRT_Y[0] + 1e-6 and tops:
                bow_ends.append((tops[0].co.copy(), bots[0].co.copy()))
    # the bow between the two skirts' forward ends
    if len(bow_ends) == 2:
        (tp, bp), (ts, bs) = bow_ends
        b.face([b.vert(tp), b.vert(ts), b.vert(bs), b.vert(bp)], "hull", want=(0, -1, 0))

    # weapon sponsons
    for name in ("mount_fwd_s", "mount_fwd_p", "mount_waist_p", "mount_aft_s1", "mount_aft_s2", "mount_aft_p"):
        x, y = LOCATORS[name][:2]
        sponson(kit, b, surface, 1 if x > 0 else -1, x, y, 0.15)

    build_island(kit, b)

    # jet-blast deflectors behind the catapults
    for aft, fwd in CATS:
        jet_blast_deflector(b, aft, fwd)

    # optical landing aid and the landing signal officer's platform, port quarter
    xe = edge_half(PORT_EDGE, 5.95)
    b.box(xe - 0.06, xe + 0.02, 5.89, 6.01, Z_FD - 0.01, Z_FD + 0.05, "wall", top_category="roof")
    b.box(xe - 0.05, xe + 0.01, 6.01, 6.016, Z_FD + 0.012, Z_FD + 0.04, "glass")   # the lens, facing aft
    xe = edge_half(PORT_EDGE, 6.70)
    b.box(xe - 0.02, xe + 0.16, 6.55, 6.85, Z_FD - 0.035, Z_FD - 0.02, "hull", top_category="roof", bottom=True)
    b.box(xe + 0.13, xe + 0.16, 6.55, 6.85, Z_FD - 0.02, Z_FD + 0.03, "wall", top_category="roof")

    # anchors in their hawse pockets, draft marks, the fantail opening
    for side in (1, -1):
        hull_plate(kit, b, surface, side, -7.15, 0.62, kit.octagon(0.05), "dark")
        hull_plate(kit, b, surface, side, -7.15, 0.62, [(-0.008, -0.04), (0.008, -0.04), (0.008, 0.03),
                                                         (-0.008, 0.03)], "barrel", thickness=0.008)
        hull_plate(kit, b, surface, side, -7.15, 0.585, [(-0.034, -0.008), (0.034, -0.008), (0.034, 0.005),
                                                          (-0.034, 0.005)], "barrel", thickness=0.008)
    wall_plate(kit, b, (0, 1, 0), (0.0, Y_TRANSOM + 0.002, 0.68), 1.20, 0.30, "dark", rim="hull")
    # underway replenishment stations: recesses in the hull side below the deck edge
    for side, ys in ((1, (3.55, 6.15)), (-1, (-4.30, 4.35, 5.55))):
        for y in ys:
            hull_patch(b, surface, side, y - 0.16, y + 0.16, 0.60, 0.80, "dark", nu=2, nv=1)

    # ---- detail ----------------------------------------------------------------------
    # Faces built while b.detail is True are small fittings: LOD 1 drops them and the atlas
    # gives them little room (blender_kit.unwrap_atlas).
    b.detail = True
    for side in (1, -1):
        for y in (-7.45, 7.55):
            for z in (0.03, 0.09, 0.15, 0.21):
                hull_plate(kit, b, surface, side, y, z, [(-0.016, -0.005), (0.016, -0.005), (0.016, 0.005),
                                                         (-0.016, 0.005)], "white", thickness=0.002)

    # catwalks below the deck edge, with lifelines; broken at the elevators, the island and
    # the weapon sponsons
    mounts = [(1 if LOCATORS[n][0] > 0 else -1, LOCATORS[n][1]) for n in LOCATORS if n.startswith("mount_")]
    for side in (1, -1):
        def skip(y, side=side):
            if in_elevator(side, y, pad=0.01):
                return True
            if side < 0 and YI0 - 0.04 <= y <= YI1 + 0.04:
                return True
            return any(s == side and abs(y - my) < 0.21 for s, my in mounts)
        for run in edge_runs(side, -7.30, 7.95, 0.14, skip):
            zc = Z_SLAB + 0.005
            inner = [Vector((x, y, zc)) for x, y, _ in run]
            outer = [Vector((x, y, zc)) + Vector((n.x, n.y, 0)) * 0.055 for x, y, n in run]
            for i in range(len(run) - 1):
                b.face([b.vert(inner[i]), b.vert(inner[i + 1]), b.vert(outer[i + 1]), b.vert(outer[i])], "dark",
                       want=(0, 0, 1))
                lo = Vector((0, 0, -0.02))
                b.face([b.vert(outer[i]), b.vert(outer[i + 1]), b.vert(outer[i + 1] + lo), b.vert(outer[i] + lo)],
                       "hull", want=(side, 0, 0))
            b.railing([tuple(p - Vector((n.x, n.y, 0)) * 0.006) for p, (_, _, n) in zip(outer, run)],
                      height=0.06, spacing=0.14)

    # painted deck-edge line, laid on the deck
    for side in (1, -1):
        def skip(y, side=side):
            return in_elevator(side, y, pad=0.02)
        for run in edge_runs(side, -7.95, 7.98, 0.5, skip):
            pts = [(Vector((x, y, Z_FD + 0.002)) - Vector((n.x, n.y, 0)) * 0.03, n) for x, y, n in run]
            for (p, n), (q, m) in zip(pts, pts[1:]):
                w, wq = Vector((n.x, n.y, 0)) * 0.009, Vector((m.x, m.y, 0)) * 0.009
                b.face([b.vert(p - w), b.vert(q - wq), b.vert(q + wq), b.vert(p + w)], "white", want=(0, 0, 1))

    # deck numbers: at the bow between the catapults, and at the landing area's after end,
    # both reading from astern (the landing pilot's view)
    text_on_plane(b, "82", (0.0, -7.18, Z_FD + 0.002), (-1, 0, 0), (0, -1, 0), 0.95, "white", resolution=5)
    (lx, ly), (ax, ay), (cx, cy) = landing_frame()
    a = 0.85
    text_on_plane(b, "82", (lx + ax * a, ly + ay * a, Z_FD + 0.002), (ay, -ax, 0), (ax, ay, 0), 0.70, "white",
                  resolution=5)

    # folding whip antennas along the deck edges, leaning outboard
    for side, ys in ((1, (-6.80, -5.00, -3.60, 0.40, 2.40, 3.80, 6.30)),
                     (-1, (-7.00, -4.40, -3.40, -0.15, 2.40, 4.55, 5.30, 7.70))):   # clear of the parked aircraft
        chain = PORT_EDGE if side > 0 else STBD_EDGE
        for y in ys:
            x = side * (edge_half(chain, y) + 0.03)
            b.beam((x, y, Z_SLAB - 0.02), (x + side * 0.08, y, Z_SLAB + 0.32), 0.008, "mast")

    # the crash crane, parked forward of the elevators, and deck tractors by the island
    b.detail = False
    b.box(-1.21, -1.03, -3.17, -2.95, Z_FD - 0.002, Z_FD + 0.07, "orange", top_category="orange")
    b.box(-1.21, -1.12, -3.25, -3.17, Z_FD - 0.002, Z_FD + 0.09, "orange", top_category="orange")
    b.box(-1.205, -1.125, -3.255, -3.245, Z_FD + 0.05, Z_FD + 0.085, "glass")
    b.beam((-1.10, -3.05, Z_FD + 0.07), (-1.06, -3.55, Z_FD + 0.24), 0.03, "orange")
    b.beam((-1.06, -3.55, Z_FD + 0.24), (-1.06, -3.56, Z_FD + 0.10), 0.006, "dark")
    for x, y, yaw in ((-0.62, 0.95, 20), (-0.66, 2.30, -15), (-0.58, -0.20, 80)):
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        pl = [(x + c * dx - s * dy, y + s * dx + c * dy) for dx, dy in ((0.03, -0.05), (0.03, 0.05), (-0.03, 0.05),
                                                                         (-0.03, -0.05))]
        b.prism(pl, Z_FD - 0.002, Z_FD + 0.03, "orange", top_category="orange")
    b.detail = False

    return b.finish(NAME + "_base")


def build_flag(kit):
    """The ensign on the island's gaff: two-sided grid, map1 = map2 = 0..1 with u = 0 at the
    hoist (the flag shader's wave grows along map2's u)."""
    import bmesh
    import bpy
    x0, y_hoist, z_top, width, height = MAST_X, FLAG_Y, FLAG_Z, 0.34, 0.22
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

class _Nodes:
    """A little arithmetic over shader nodes, for markings painted from position."""

    def __init__(self, nt):
        self.nt = nt
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        self.x, self.y, self.z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]

    def m(self, op, *args):
        node = self.nt.nodes.new("ShaderNodeMath")
        node.operation = op
        for i, v in enumerate(args):
            if isinstance(v, (int, float)):
                node.inputs[i].default_value = v
            else:
                self.nt.links.new(v, node.inputs[i])
        return node.outputs[0]

    def lin(self, ax, ay, c):
        """ax * x + ay * y + c."""
        return self.m("ADD", self.m("MULTIPLY_ADD", self.x, ax, c), self.m("MULTIPLY", self.y, ay))

    def band(self, v, centre, half):
        return self.m("LESS_THAN", self.m("ABSOLUTE", self.m("SUBTRACT", v, centre)), half)

    def within(self, v, lo, hi):
        return self.m("MULTIPLY", self.m("GREATER_THAN", v, lo), self.m("LESS_THAN", v, hi))

    def all(self, *facs):
        out = facs[0]
        for f in facs[1:]:
            out = self.m("MULTIPLY", out, f)
        return out

    def any(self, *facs):
        out = facs[0]
        for f in facs[1:]:
            out = self.m("MAXIMUM", out, f)
        return out

    def stripes(self, v, per_unit, duty):
        return self.m("LESS_THAN", self.m("FRACT", self.m("MULTIPLY", v, per_unit)), duty)

    def noise(self, u, v, scale, lo, hi, detail=6.0):
        """Noise over the plane (u, v), mapped so that lo..hi in the noise becomes 0..1."""
        comb = self.nt.nodes.new("ShaderNodeCombineXYZ")
        self.nt.links.new(u, comb.inputs[0])
        self.nt.links.new(v, comb.inputs[1])
        tex = self.nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = detail
        self.nt.links.new(comb.outputs[0], tex.inputs["Vector"])
        mr = self.nt.nodes.new("ShaderNodeMapRange")
        self.nt.links.new(tex.outputs["Fac"], mr.inputs["Value"])
        mr.inputs["From Min"].default_value = lo
        mr.inputs["From Max"].default_value = hi
        return mr.outputs[0]

    def paint(self, base, fac, color, kit):
        mix = self.nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        self.nt.links.new(fac, mix.inputs["Factor"])
        self.nt.links.new(base, mix.inputs["A"])
        mix.inputs["B"].default_value = (*kit.srgb(*color), 1.0)
        return mix.outputs["Result"]

    def shade(self, base, fac, amount):
        """Darken base by `amount` (0..1) where fac is 1."""
        k = self.m("MULTIPLY_ADD", fac, -amount, 1.0)
        sc = self.nt.nodes.new("ShaderNodeVectorMath")
        sc.operation = "SCALE"
        self.nt.links.new(base, sc.inputs[0])
        self.nt.links.new(k, sc.inputs["Scale"])
        return sc.outputs[0]


WHITE, RED, YELLOW, BLACK, SLOT, TRACK = ((205, 205, 198), (168, 42, 34), (206, 168, 44), (30, 30, 31),
                                          (22, 22, 23), (78, 80, 83))


def procedural(nt_kit):
    """Albedo details the flat category colors can't give: the flight deck's markings, the
    hull's boot topping, plate seams and window frames."""

    def deck_detail(nt, base):
        n = _Nodes(nt)
        # weathering: patchy, streaked fore and aft, as aircraft and tractors wear the non-skid
        patches = n.noise(n.m("MULTIPLY", n.x, 3.0), n.m("MULTIPLY", n.y, 0.6), 2.5, 0.45, 0.75)
        out = n.shade(base, patches, 0.12)
        # tie-down points on a grid
        dots = n.all(n.stripes(n.x, 12.0, 0.12), n.stripes(n.y, 12.0, 0.12))
        out = n.shade(out, dots, 0.30)

        (lx, ly), (ax, ay), (cx, cy) = landing_frame()
        along = n.lin(ax, ay, -(ax * lx + ay * ly))      # 0 at the stern edge, growing to the bow
        across = n.lin(cx, cy, -(cx * lx + cy * ly))     # + to port
        a_end = (Y_DECK_STERN - (-1.35)) / math.cos(math.radians(LAND_DEG))
        land = n.within(along, 0.02, a_end)
        # touchdown wear along the centreline, then the arresting wires
        def tent(v, centre, half):
            return n.m("MAXIMUM", n.m("SUBTRACT", 1.0, n.m("MULTIPLY", n.m("ABSOLUTE", n.m("SUBTRACT", v, centre)),
                                                          1.0 / half)), 0.0)
        wear = n.all(tent(along, 2.9, 1.7), tent(across, 0.0, 0.40))
        out = n.shade(out, wear, 0.30)
        # tyre marks streaked along the landing axis
        skids = n.all(n.within(along, 0.8, 4.6), n.band(across, 0.0, 0.30),
                      n.noise(n.m("MULTIPLY", along, 0.4), n.m("MULTIPLY", across, 14.0), 3.0, 0.55, 0.72))
        out = n.shade(out, skids, 0.22)
        wires = n.all(n.any(*(n.band(along, a, 0.007) for a in (2.30, 2.62, 2.94, 3.26))),
                      n.band(across, 0.0, LAND_HALF - 0.02))
        out = n.paint(out, wires, SLOT, nt_kit)
        centre = n.all(n.band(across, 0.0, 0.011), n.stripes(along, 2.6, 0.55),
                       n.within(along, 0.02, a_end + 1.0))
        port_line = n.all(n.band(across, LAND_HALF, 0.013), land)
        foul = n.all(n.band(across, -LAND_HALF, 0.015), land)
        out = n.paint(out, n.any(centre, port_line), WHITE, nt_kit)
        out = n.paint(out, foul, WHITE, nt_kit)
        out = n.paint(out, n.all(foul, n.stripes(along, 3.0, 0.5)), RED, nt_kit)

        # catapult tracks: a lighter track plate, the shuttle slot, white edge lines
        for (x0, y0), (x1, y1) in CATS:
            dx, dy = x1 - x0, y1 - y0
            ln = math.hypot(dx, dy)
            ux, uy = dx / ln, dy / ln
            a = n.lin(ux, uy, -(ux * x0 + uy * y0))
            s = n.lin(-uy, ux, -(-uy * x0 + ux * y0))
            on = n.within(a, -0.02, ln)
            # exhaust soot on the deck behind the jet-blast deflector
            out = n.shade(out, n.all(n.within(a, -0.60, -0.16), n.band(s, 0.0, 0.15)), 0.22)
            out = n.paint(out, n.all(on, n.band(s, 0.0, 0.045)), TRACK, nt_kit)
            out = n.paint(out, n.all(on, n.band(s, 0.0, 0.009)), SLOT, nt_kit)
            edges = n.any(n.band(s, 0.058, 0.007), n.band(s, -0.058, 0.007))
            out = n.paint(out, n.all(on, edges), WHITE, nt_kit)
            # the launch position: a short yellow bar across the aft end
            out = n.paint(out, n.all(n.band(a, 0.10, 0.010), n.band(s, 0.0, 0.10)), YELLOW, nt_kit)

        # hazard-striped elevator outlines
        hazard = None
        for side, x_in, x_out, y0, y1 in ELEVATORS:
            xa, xb = sorted((side * x_in, side * x_out))
            inside = n.all(n.within(n.x, xa, xb), n.within(n.y, y0, y1))
            core = n.all(n.within(n.x, xa + 0.03, xb - 0.03), n.within(n.y, y0 + 0.03, y1 - 0.03))
            ring = n.m("SUBTRACT", inside, core)
            hazard = ring if hazard is None else n.any(hazard, ring)
        out = n.paint(out, hazard, YELLOW, nt_kit)
        diag = n.stripes(n.m("ADD", n.x, n.y), 8.0, 0.5)
        out = n.paint(out, n.all(hazard, diag), BLACK, nt_kit)

        # a yellow taxi line from the bow round the island's port side to the stern
        taxi = n.all(n.band(n.x, -0.62, 0.008), n.within(n.y, -4.6, 7.6))
        return n.paint(out, taxi, YELLOW, nt_kit)

    def hull_albedo(nt, base):
        n = _Nodes(nt)
        # a row of scuttles along the gallery deck, on the upright hull sides only
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nrm = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], nrm.inputs[0])
        upright = n.m("LESS_THAN", n.m("ABSOLUTE", nrm.outputs["Z"]), 0.35)
        rows = n.any(n.band(n.z, 0.80, 0.013), n.band(n.z, 0.70, 0.013))
        scuttles = n.all(rows, n.stripes(n.m("ADD", n.y, 0.03), 4.0, 0.18), n.band(n.y, 0.4, 6.6), upright)
        out = n.paint(base, scuttles, (34, 36, 38), nt_kit)
        out = n.paint(out, n.m("LESS_THAN", n.z, 0.02), (32, 32, 34), nt_kit)
        return n.paint(out, n.m("LESS_THAN", n.z, -0.06), (112, 40, 34), nt_kit)

    def lines(nt, base, coord_fn, period_scale, width, shade):
        """Darken `base` where frac(coord * period_scale + 0.5) < width (the half period keeps
        a coordinate of 0, a flat roof's along_wall, off the line)."""
        n = _Nodes(nt)
        coord = coord_fn(nt, n)
        fr = n.m("FRACT", n.m("MULTIPLY_ADD", coord, period_scale, 0.5))
        return n.shade(base, n.m("LESS_THAN", fr, width), 1.0 - shade)

    def axis(name):
        return lambda nt, n: getattr(n, name.lower())

    def along_wall(nt, n):
        """Distance along a wall, whatever way it faces: position . (-ny, nx). A flat roof
        (normal straight up) reads 0."""
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nrm = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], nrm.inputs[0])
        return n.m("SUBTRACT", n.m("MULTIPLY", n.y, nrm.outputs["X"]), n.m("MULTIPLY", n.x, nrm.outputs["Y"]))

    def hull_detail(nt, base):
        out = lines(nt, base, axis("Z"), 9.0, 0.035, 0.86)       # strakes
        out = lines(nt, out, axis("Y"), 1.2, 0.010, 0.86)        # plate butts
        n = _Nodes(nt)
        grime = nt.nodes.new("ShaderNodeMapRange")              # sea staining above the waterline
        nt.links.new(n.z, grime.inputs["Value"])
        grime.inputs["From Min"].default_value = 0.02
        grime.inputs["From Max"].default_value = 0.12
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
        n = _Nodes(nt)
        fr = n.m("FRACT", n.m("MULTIPLY_ADD", along_wall(nt, n), 15.0, 0.5))
        return n.paint(base, n.m("LESS_THAN", fr, 0.24), (84, 88, 92), nt_kit)

    def door_detail(nt, base):
        return lines(nt, base, axis("Z"), 70.0, 0.25, 0.86)

    return {("hull", "albedo"): hull_detail, ("deck", "albedo"): deck_detail, ("wall", "albedo"): wall_detail,
            ("glass", "albedo"): glass_detail, ("door", "albedo"): door_detail}
