"""Stealth battlecruiser (issue #2228): a Zumwalt-class design scaled up to a capital ship.

Drawn at the length of vanilla's dreadnought (15.85 units, about 16 m to the unit, so some
250 m), whose foam, damage effects and decal positions the fleet entity block keeps: a
tumblehome hull, whose flat sides lean inward above a crisp knuckle at the waterline, with a
wave-piercing inverted bow; one large faceted deckhouse in two tiers with four flush radar
apertures and a low faceted mast cap, no exposed masts or lattice; peripheral missile cells
in rows along both deck edges forward and aft; a raised step forward so the second gun fires
over the first; a hangar and a flush flight deck aft.

Weapons are not part of the base: the two forward guns, the aft gun and the two
point-defence mounts sit on locators and come from the attachment sets (``te_gun_naval_155``,
``te_ciws``, ``te_laser_turret``; the helicopter from ``aircraft_modern``).
"""

from __future__ import annotations

import math

NAME = "te_battlecruiser_modern"
# Vanilla's dreadnought has a single LOD; below this share of the screen the base drops its
# detail faces, as the destroyer's does. The asset's lod_percentages must say the same.
LOD_PERCENT = [16.0]
LENGTH = 15.85
Y_BOW = -7.95          # the forefoot at the waterline: the foremost point of an inverted bow
TUMBLE = 0.24          # inward lean of the hull sides per unit of height (about 13.5 degrees)
CAMBER = 0.02          # rise of the deck's centre line per unit of half-beam

# Locators on the base mesh, (x, y, z) or (x, y, z, yaw degrees: 180 faces aft). root carries
# the hull (armor slot); the guns face the bow except gun_aft, which faces aft over the
# flight deck; helo_deck carries the helicopter (range slot).
LOCATORS = {
    "root": (0.0, 0.0, 0.0),
    "loc_figurehead": (0.0, -7.43, 0.67),
    "gun_fore_01": (0.0, -4.65, 0.615),
    "gun_fore_02": (0.0, -3.42, 0.87),   # on the step: its barrel (0.128 up) clears gun 1's roof (0.317)
    "gun_aft": (0.0, 2.88, 1.02, 180.0),
    "pd_l": (0.40, 3.98, 1.02),
    "pd_r": (-0.40, 3.98, 1.02),
    "helo_deck": (0.0, 6.15, 0.62),
}
# Which weapon stands on which locator while the ship is baked (for ambient occlusion only):
# the medium level's, close-in guns on the point-defence mounts (the light and medium levels
# carry them; a laser's larger shadow would sit under a small gun). Aircraft never bake in:
# the range slot may be empty.
MOUNTS = {"gun_fore_01": "te_gun_naval_155", "gun_fore_02": "te_gun_naval_155", "gun_aft": "te_gun_naval_155",
          "pd_l": "te_ciws", "pd_r": "te_ciws"}
# The stealth battlecruiser at the high level, for build_ship_model.py --preview: lasers in
# place of the close-in guns, and the helicopter on the flight deck.
VARIANTS = {"stealth_battlecruiser_high": {
    "gun_fore_01": "te_gun_naval_155", "gun_fore_02": "te_gun_naval_155", "gun_aft": "te_gun_naval_155",
    "pd_l": "te_laser_turret", "pd_r": "te_laser_turret", "helo_deck": "te_helicopter"}}


# --- hull lines ---------------------------------------------------------------------------

def t_at(y):
    return (y - Y_BOW) / LENGTH


def deck_z(t):
    """Height of the deck edge: level, with a little sheer at the bow."""
    return 0.60 + 0.07 * max(0.0, 1.0 - t / 0.30) ** 2


def waterline_half(t):
    if t < 0.42:
        return 1.12 * math.sin(max(t, 0.0) / 0.42 * math.pi / 2) ** 1.15
    if t <= 0.80:
        return 1.12
    return 1.12 - 0.10 * ((t - 0.80) / 0.20) ** 2


def edge_half(t):
    """Half-beam at the deck edge: the waterline's less the tumblehome."""
    bw = waterline_half(t)
    return max(bw - TUMBLE * deck_z(t), 0.3 * bw)


def keel_z(t):
    if t > 0.86:
        return -0.62 + 0.34 * ((t - 0.86) / 0.14) ** 1.6
    return -0.62


def rake_up(t):
    """Aft shift per unit of height above the waterline: the inverted stem."""
    return 0.80 * (1.0 - t / 0.18) ** 2 if t < 0.18 else 0.0


def rake_down(t):
    """Aft shift below the waterline, times depth squared: the rounded forefoot."""
    return 1.1 * (1.0 - t / 0.18) ** 2 if t < 0.18 else 0.0


def fullness(t):
    """Superellipse exponent of the underwater section: V-shaped forward, full amidships."""
    return 2.0 + 1.8 * min(1.0, t / 0.3)


def _shift(t, z):
    if z >= 0:
        return rake_up(t) * z
    return rake_down(t) * z * z / 0.62


def _deck_table():
    rows = []
    for i in range(801):
        t = i / 800
        zd = deck_z(t)
        rows.append((Y_BOW + t * LENGTH + _shift(t, zd), edge_half(t), zd))
    return rows


DECK = _deck_table()
Y_DECK_TIP = DECK[0][0]


def deck_line(y):
    """(half-beam, height) of the main deck's edge at y."""
    if y <= DECK[0][0]:
        return 0.0, DECK[0][2]
    for (y0, h0, z0), (y1, h1, z1) in zip(DECK, DECK[1:]):
        if y <= y1:
            f = (y - y0) / (y1 - y0) if y1 > y0 else 0.0
            return h0 + (h1 - h0) * f, z0 + (z1 - z0) * f
    return DECK[-1][1], DECK[-1][2]


def deck_half(y):
    return deck_line(y)[0]


def deck_at(y, x=0.0):
    """Deck height at (x, y), camber included."""
    h, z = deck_line(y)
    return z + CAMBER * max(h - abs(x), 0.0)


def build_hull(kit):
    b = kit.Builder()
    stations = 84
    n_below = 7
    rings = []
    for i in range(stations):
        s = i / (stations - 1)
        t = 0.55 * s + 0.45 * (1 - math.cos(s * math.pi / 2))  # denser toward the bow
        y0 = Y_BOW + t * LENGTH
        zd, bd, bw, zk = deck_z(t), edge_half(t), waterline_half(t), keel_z(t)
        n = fullness(t)
        prof = [(bd, zd)]  # port side: deck edge -> knuckle at the waterline -> keel
        for k in range(n_below + 1):
            th = (math.pi / 2) * (1 - k / n_below)
            prof.append((bw * math.sin(th) ** (2 / n), zk * math.cos(th) ** (2 / n)))
        ring_xz = prof + [(-x, z) for x, z in reversed(prof[:-1])]
        verts = [b.vert((x, y0 + _shift(t, z), z)) for x, z in ring_xz]
        zc = zd + CAMBER * bd
        centre = b.vert((0.0, y0 + _shift(t, zc), zc))
        rings.append((verts, centre))

    last = 2 * (n_below + 1) - 1
    for (ra, ca), (rb, cb) in zip(rings, rings[1:]):
        # ring order (port deck edge -> keel -> starboard deck edge) x aft winds every side quad
        # outward. The sides above the waterline are flat facets, as a stealth hull's are, which
        # also keeps the knuckle and the deck edge crisp; the underwater body is smooth.
        for j in range(len(ra) - 1):
            band = j in (0, last - 1)
            b.face([ra[j], ra[j + 1], rb[j + 1], rb[j]], "hull", smooth=not band)
        b.face([ra[0], rb[0], cb, ca], "deck", want=(0, 0, 1))
        b.face([ca, cb, rb[-1], ra[-1]], "deck", want=(0, 0, 1))
    verts, centre = rings[-1]
    b.face(verts + [centre], "hull", want=(0, 1, 0))
    obj = b.finish(NAME + "_hull")

    # Second UV set: where the hull damage shader puts its decals. Vanilla's dreadnought hull
    # (pdx_mesh_names.py --damage-uv, then by island): the sides are a straight side projection,
    # u = 0.4991 - 0.0569 y and v = 0.7003 - 0.0569 z, the deck a top projection folded about
    # the centre line, u the same and v = 0.2588 + 0.0569 |x|. map1 first, so the atlas unwrap
    # lands on UV set 0.
    obj.data.uv_layers.new(name="map1")
    uv2 = obj.data.uv_layers.new(name="map2")
    obj.data.uv_layers.active_index = 0
    mesh = obj.data
    for poly in mesh.polygons:
        is_deck = poly.normal.z > 0.9
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            u = 0.4991 - 0.0569 * co.y
            v_pdx = 0.2588 + 0.0569 * abs(co.x) if is_deck else 0.7003 - 0.0569 * co.z
            uv2.data[li].uv = (u, 1.0 - v_pdx)
    return obj


# --- faceted walls ------------------------------------------------------------------------

def offset_plan(plan, dists):
    """Move each edge of a CCW plan inward by its own distance; the corners are where the moved
    edges meet. Walls lofted from a plan to its offset are planar, each at its own slope."""
    from mathutils import Vector
    n = len(plan)
    lines = []
    for i in range(n):
        a, c = Vector(plan[i]), Vector(plan[(i + 1) % n])
        d = (c - a).normalized()
        lines.append((a + Vector((-d.y, d.x)) * dists[i], d))
    out = []
    for i in range(n):
        p1, d1 = lines[i - 1]
        p2, d2 = lines[i]
        den = d1.x * d2.y - d1.y * d2.x
        if abs(den) < 1e-9:
            out.append((p2.x, p2.y))
            continue
        s = ((p2.x - p1.x) * d2.y - (p2.y - p1.y) * d2.x) / den
        q = p1 + d1 * s
        out.append((q.x, q.y))
    return out


class Frustum:
    """A deckhouse block: a CCW plan at z0 lofted to z1, edge i leaning inward by dists[i]
    over the height (a flat wall at its own slope)."""

    def __init__(self, plan, z0, z1, dists):
        self.plan, self.z0, self.z1, self.dists = plan, z0, z1, dists

    def plan_at(self, z):
        f = (z - self.z0) / (self.z1 - self.z0)
        return offset_plan(self.plan, [d * f for d in self.dists])

    def build(self, b, bands=None, top_category="roof", top=True):
        """bands: [(z_lo, z_hi, category or {edge: category, 'default': category})]."""
        bands = bands or [(self.z0, self.z1, "wall")]
        n = len(self.plan)
        for za, zb, spec in bands:
            lo = [b.vert((x, y, za)) for x, y in self.plan_at(za)]
            hi = [b.vert((x, y, zb)) for x, y in self.plan_at(zb)]
            for i in range(n):
                j = (i + 1) % n
                c = spec.get(i, spec["default"]) if isinstance(spec, dict) else spec
                b.face([lo[i], lo[j], hi[j], hi[i]], c)
        if top:
            b.face([b.vert((x, y, self.z1)) for x, y in self.plan_at(self.z1)], top_category, want=(0, 0, 1))
        return self

    def wall(self, edge, s, z):
        """(point, outward normal) on wall `edge`, at fraction s along it and height z."""
        from mathutils import Vector
        p = self.plan_at(z)
        a, c = Vector(p[edge]), Vector(p[(edge + 1) % len(p)])
        pt = a + (c - a) * s
        d = (c - a).normalized()
        k = self.dists[edge] / (self.z1 - self.z0)
        return Vector((pt.x, pt.y, z)), Vector((d.y, -d.x, k)).normalized()


def wall_plate(b, point, normal, w, h, category, rim="dark", thickness=0.003, outline=None):
    """A flat plate (door, hatch, aperture) on a wall whose outward normal is `normal`."""
    from mathutils import Vector
    n = Vector(normal).normalized()
    v = (Vector((0, 0, 1)) - n * n.z).normalized()
    u = v.cross(n)
    outline = outline or [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    b.plate(Vector(point) + n * 0.001, u, v, outline, thickness, category, rim_category=rim)


def aperture(b, fr, edge, s, z, size):
    """A flush radar array on a deckhouse face: a frame, then the array panel inside it."""
    from mathutils import Vector
    p, n = fr.wall(edge, s, z)
    wall_plate(b, p, n, size + 0.04, size + 0.04, "wall", rim="wall", thickness=0.004)
    wall_plate(b, Vector(p) + n * 0.004, n, size, size, "panel", rim="dark", thickness=0.004)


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


def deck_plate(b, x, y, w, l, category, rim=None, thickness=0.003):
    """A flush plate lying on the deck (a hatch, a recess, a marking panel)."""
    z = deck_at(y, x)
    b.plate((x, y, z - 0.001), (1, 0, 0), (0, 1, 0), rect(w, l), thickness, category, rim_category=rim)


def deck_edge(side, y0, y1, inset=0.008, step=0.08):
    """Points along the main deck's edge on one side (+1 port, -1 starboard)."""
    n = max(2, int(abs(y1 - y0) / step) + 1)
    out = []
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1)
        h, z = deck_line(y)
        out.append((side * max(h - inset, 0.0), y, z))
    return out


# --- superstructure -----------------------------------------------------------------------

def pvls(b, side, y0, y1, pitch=0.19, cell=0.083):
    """Peripheral missile cells: four-cell modules set into the deck edge, the Zumwalt's
    signature, from y0 to y1 on one side."""
    n = int((y1 - y0) / pitch)
    for i in range(n):
        yc = y0 + pitch * (i + 0.5)
        x_out = min(deck_half(yc - cell), deck_half(yc + cell)) - 0.03
        x_in = x_out - 2 * cell - 0.012
        z = deck_at(yc, x_out)
        zt = z + 0.03
        lo, hi = sorted((side * x_in, side * x_out))
        b.box(lo, hi, yc - cell - 0.006, yc + cell + 0.006, z - 0.03, zt, "vls")
        for cx in (x_in + 0.006 + cell / 2, x_out - 0.006 - cell / 2):
            for cy in (yc - cell / 2, yc + cell / 2):
                h = cell * 0.40
                b.box(side * cx - h, side * cx + h, cy - h, cy + h, zt, zt + 0.006, "hatch")
                old, b.detail = b.detail, True  # the hatch's hinge, on its inboard edge
                xh = side * (cx - h + 0.006)
                b.box(min(xh, xh - side * 0.008), max(xh, xh - side * 0.008), cy - h * 0.7, cy + h * 0.7,
                      zt + 0.006, zt + 0.011, "dark")
                b.detail = old


def mooring_pocket(b, side, y, length=0.16):
    """A recess at the deck edge with a pair of bollards and a fairlead: fittings kept below the
    deck line on a stealth ship."""
    x = side * (deck_half(y) - 0.075)
    deck_plate(b, x, y, 0.09, length, "dark", rim="dark", thickness=0.002)
    z = deck_at(y, x)
    for dy in (-length * 0.25, length * 0.25):
        b.cylinder((x, y + dy, z - 0.005), (x, y + dy, z + 0.022), 0.011, 0.011, 8, "barrel", cap_category="dark")
    xe = side * (deck_half(y) - 0.02)
    deck_plate(b, xe, y, 0.03, 0.05, "dark", thickness=0.002)


HAWSE_Y = (-6.75, -6.05, -5.55, -0.40, 2.10, 7.45)   # mooring fairleads, with their rust streaks
ANCHOR_Y, ANCHOR_Z = -6.55, 0.44


def anchor(kit, b, surface, side):
    """The anchor drawn home in its flush pocket: shank, stock, ring and a crescent crown."""
    hull_plate(b, surface, side, ANCHOR_Y, ANCHOR_Z, kit.octagon(0.058), "dark", thickness=0.002)
    parts = [rect(0.012, 0.070), [(-0.024, 0.024), (0.024, 0.024), (0.024, 0.031), (-0.024, 0.031)],
             kit.octagon(0.008)]
    outer = [(0.040 * math.cos(math.radians(a)), -0.012 + 0.040 * math.sin(math.radians(a)))
             for a in range(200, 341, 20)]
    inner = [(0.029 * math.cos(math.radians(a)), -0.010 + 0.029 * math.sin(math.radians(a)))
             for a in range(340, 199, -20)]
    parts.append(outer + inner)
    offsets = [(0.0, 0.0), (0.0, 0.0), (0.0, 0.040), (0.0, 0.0)]
    for outline, (du, dv) in zip(parts, offsets):
        hull_plate(b, surface, side, ANCHOR_Y, ANCHOR_Z, [(u + du, v + dv) for u, v in outline], "barrel",
                   thickness=0.006)


def roof_rail(kit, b, fr, z, inset=0.016, keep=None):
    """Folding stanchions round a deckhouse roof; `keep` limits them to the points it accepts
    (where the roof runs into a taller block)."""
    from mathutils import Vector
    top = kit.inset_polygon(fr.plan_at(z), inset)
    pts = kit.resample([Vector((x, y, z)) for x, y in top + top[:1]], 0.02)
    if keep is None:
        b.railing(pts, height=0.050, spacing=0.09)
        return
    flags = [keep(p) for p in pts]
    if all(flags):
        b.railing(pts, height=0.050, spacing=0.09)
        return
    start = flags.index(False)  # walk the loop from a dropped point, so no run is split in two
    pts, flags = pts[start:] + pts[:start], flags[start:] + flags[:start]
    run = []
    for p, ok in zip(pts + [None], flags + [False]):
        if ok:
            run.append(p)
            continue
        if len(run) > 1:
            b.railing(run, height=0.050, spacing=0.09)
        run = []


def build_base(kit, hull):
    from mathutils import Vector
    b = kit.Builder()
    surface = kit.Surface(hull)

    # raised step forward: the second gun fires over the first
    step = Frustum([(0.50, -3.72), (0.50, -2.45), (-0.50, -2.45), (-0.50, -3.72), (-0.30, -4.06), (0.30, -4.06)],
                   0.57, 0.87, [0.06, 0.0, 0.06, 0.12, 0.12, 0.12]).build(b, top_category="deck")

    # peripheral missile cells along both deck edges, forward and beside the hangar
    for side in (1, -1):
        pvls(b, side, -5.36, -2.72)
        pvls(b, side, 2.62, 4.30)

    # deckhouse, lower tier: a long faceted block whose sides keep the hull's lean
    dh1 = Frustum([(0.86, -1.90), (0.86, 2.45), (-0.86, 2.45), (-0.86, -1.90), (-0.30, -2.64), (0.30, -2.64)],
                  0.57, 1.25, [0.163, 0.06, 0.163, 0.30, 0.42, 0.30])
    dh1.build(b, [(0.57, 1.21, "wall"), (1.21, 1.25, "roof")])
    # upper tier: bridge and radar block, its four corners carrying the arrays
    dh2_plan = [(0.62, -1.44), (0.62, 0.18), (0.34, 0.60), (-0.34, 0.60), (-0.62, 0.18), (-0.62, -1.44),
                (-0.25, -2.00), (0.25, -2.00)]
    dh2 = Frustum(dh2_plan, 1.25, 1.86, [0.146, 0.20, 0.15, 0.20, 0.146, 0.22, 0.30, 0.22])
    windows = {5: "glass", 6: "glass", 7: "glass", "default": "wall"}
    dh2.build(b, [(1.25, 1.66, "wall"), (1.66, 1.73, windows), (1.73, 1.86, "wall")])
    for edge, s in ((1, 0.5), (3, 0.5), (5, 0.5), (7, 0.5)):
        aperture(b, dh2, edge, s, 1.44, 0.29)
    # mast cap: low, faceted, with flush apertures; the band shows the country's color
    cap = Frustum([(0.20, -0.95), (0.20, -0.12), (0.0, 0.02), (-0.20, -0.12), (-0.20, -0.95), (0.0, -1.12)],
                  1.86, 2.10, [0.09, 0.10, 0.10, 0.09, 0.10, 0.10])
    cap.build(b, [(1.86, 1.91, "mark"), (1.91, 2.10, "wall")])
    for edge in (0, 3):
        for s in (0.30, 0.70):
            p, n = cap.wall(edge, s, 2.01)
            wall_plate(b, p, n, 0.10, 0.07, "panel", rim="dark")
    for edge in (1, 2, 4, 5):
        p, n = cap.wall(edge, 0.5, 2.01)
        wall_plate(b, p, n, 0.05, 0.05, "glass", rim="dark")
    b.cylinder((0, 0.05, 1.85), (0, 0.05, 2.42), 0.008, 0.006, 6, "mast")  # ensign staff

    # exhaust housing on the lower tier's roof, its louvred outlets flush with the top
    Frustum([(0.34, 0.80), (0.34, 2.00), (-0.34, 2.00), (-0.34, 0.80)], 1.24, 1.40,
        [0.05, 0.05, 0.05, 0.05]).build(b)
    for x0, x1 in ((0.04, 0.24), (-0.24, -0.04)):
        b.box(x0, x1, 0.92, 1.88, 1.40, 1.405, "dark")
    # hangar: lower, behind the deckhouse; its roof carries the aft gun and the point defence
    hangar = Frustum([(0.72, 2.30), (0.72, 4.35), (-0.72, 4.35), (-0.72, 2.30)], 0.57, 1.02,
                     [0.108, 0.02, 0.108, 0.0]).build(b)
    p, n = hangar.wall(1, 0.5, 0.775)
    for u0, u1 in ((0.012, 0.46), (-0.46, -0.012)):
        wall_plate(b, Vector(p) + Vector((-(u0 + u1) / 2, 0, 0)), n, u1 - u0, 0.33, "door", rim="dark")

    # ---- detail ----------------------------------------------------------------------
    # Faces built while b.detail is True are small fittings: LOD 1 drops them and the atlas
    # gives them little room (blender_kit.unwrap_atlas). Parts big enough to read from afar
    # are built with it False.
    b.detail = True

    # lower tier: doors, flush antenna panels, a vent grille per side
    for side, edge in ((1, 0), (-1, 2)):
        for s in (0.08, 0.30, 0.62, 0.88):
            sp = s if side > 0 else 1 - s
            p, n = dh1.wall(edge, sp, 0.69)
            wall_plate(b, p, n, 0.065, 0.14, "door")
        for s, z, w, h in ((0.18, 0.98, 0.16, 0.08), (0.45, 1.05, 0.10, 0.10), (0.75, 0.96, 0.22, 0.06)):
            sp = s if side > 0 else 1 - s
            p, n = dh1.wall(edge, sp, z)
            wall_plate(b, p, n, w, h, "panel", rim="dark", thickness=0.002)
        p, n = dh1.wall(edge, 0.52 if side > 0 else 0.48, 0.80)
        wall_plate(b, p, n, 0.18, 0.08, "dark", rim="wall", thickness=0.002)
        # upper tier sides: flush apertures for communications and electronic warfare
        e2 = 0 if side > 0 else 4
        for s, z, w, h in ((0.25, 1.45, 0.12, 0.12), (0.62, 1.40, 0.18, 0.07), (0.85, 1.55, 0.08, 0.08)):
            sp = s if side > 0 else 1 - s
            p, n = dh2.wall(e2, sp, z)
            wall_plate(b, p, n, w, h, "panel", rim="dark", thickness=0.002)
        p, n = dh2.wall(e2, 0.45 if side > 0 else 0.55, 1.34)
        wall_plate(b, p, n, 0.065, 0.14, "door")
        # hangar side doors and the boat bay's flush door
        e3 = 0 if side > 0 else 2
        for s in (0.35, 0.78):
            sp = s if side > 0 else 1 - s
            p, n = hangar.wall(e3, sp, 0.69)
            wall_plate(b, p, n, 0.065, 0.14, "door")
    # front faces: access doors at the foot of the deckhouse and of the step
    p, n = dh1.wall(4, 0.5, 0.69)
    wall_plate(b, p, n, 0.065, 0.14, "door")
    p, n = step.wall(4, 0.5, 0.70)
    wall_plate(b, p, n, 0.10, 0.06, "door")
    # sill under the bridge windows, and mullions between the panes (geometry: a painted frame
    # this narrow smears at the atlas's texel size)
    for edge in (5, 6, 7):
        for s in (0.25, 0.75):
            p, n = dh2.wall(edge, s, 1.645)
            wall_plate(b, p, n, 0.05, 0.012, "dark", rim="dark", thickness=0.006)
        a, c = dh2.plan_at(1.695)[edge], dh2.plan_at(1.695)[(edge + 1) % len(dh2_plan)]
        panes = max(2, round(math.dist(a, c) / 0.11))
        for k in range(panes + 1):
            p, n = dh2.wall(edge, k / panes, 1.695)
            wall_plate(b, p, n, 0.018, 0.07, "wall", rim="wall", thickness=0.004)

    # louvres over the exhaust outlets
    for x0, x1 in ((0.04, 0.24), (-0.24, -0.04)):
        for k in range(12):
            y = 0.96 + k * 0.08
            b.beam(((x0 + 0.005), y, 1.412), ((x1 - 0.005), y, 1.412), 0.012, "wall")
    # life-raft canisters in racks on the lower tier's roof, beside the exhaust housing
    for x in (0.55, -0.55):
        b.box(x - 0.045, x + 0.045, 0.82, 1.98, 1.24, 1.255, "dark")
        for k in range(6):
            y = 0.90 + k * 0.19
            b.cylinder((x, y - 0.065, 1.285), (x, y + 0.065, 1.285), 0.03, 0.03, 12, "white")
    # deckhouse roof hatches
    for x, y in ((0.40, -0.90), (-0.40, -0.90), (0.0, 2.20)):
        b.box(x - 0.06, x + 0.06, y - 0.05, y + 0.05, 1.25, 1.256, "hatch")

    # folding stanchions round the gun step (open where it meets the deckhouse), the lower
    # tier's roof and the hangar roof (open where it meets the lower tier)
    roof_rail(kit, b, step, 0.87, keep=lambda p: p[1] < -2.50)
    roof_rail(kit, b, dh1, 1.25)
    roof_rail(kit, b, hangar, 1.02, keep=lambda p: p[1] > 2.46)
    # lower tier: replenishment-at-sea bays, recessed, each with its receiving bar and padeye
    for side, edge in ((1, 0), (-1, 2)):
        for s in (0.40, 0.80):
            sp = s if side > 0 else 1 - s
            p, n = dh1.wall(edge, sp, 0.86)
            wall_plate(b, p, n, 0.20, 0.22, "vls", rim="dark", thickness=0.002)
            base = Vector(p) + n * 0.004
            b.beam(base + Vector((0, -0.08, 0.07)), base + Vector((0, 0.08, 0.07)), 0.014, "rail")
            wall_plate(b, base + Vector((0, 0, -0.04)), n, 0.04, 0.05, "door", rim="dark", thickness=0.008)
    # aft face of the lower tier, over the hangar roof: hangar-control windows and a door
    for s in (0.34, 0.42, 0.50, 0.58, 0.66):
        p, n = dh1.wall(1, s, 1.16)
        wall_plate(b, p, n, 0.07, 0.045, "glass", rim="dark")
    p, n = dh1.wall(1, 0.17, 1.095)
    wall_plate(b, p, n, 0.065, 0.13, "door")
    # hangar aft face beside the doors: flight-control windows
    for s in (0.06, 0.94):
        p, n = hangar.wall(1, s, 0.86)
        wall_plate(b, p, n, 0.06, 0.05, "glass", rim="dark")
    # upper tier roof: flush hatches and an infrared window
    for x, y, w, l, c in ((0.36, -1.10, 0.12, 0.10, "hatch"), (-0.36, -1.10, 0.12, 0.10, "hatch"),
                          (0.0, 0.25, 0.16, 0.08, "hatch"), (0.30, 0.05, 0.08, 0.08, "glass")):
        b.box(x - w / 2, x + w / 2, y - l / 2, y + l / 2, 1.86, 1.866, c)

    for side in (1, -1):
        # mooring fittings in recesses, their fairleads in the hull below the deck edge
        for y in (-6.75, -6.05, -5.55, 7.45):
            mooring_pocket(b, side, y)
        for y in HAWSE_Y:
            outline = [(0.035 * math.cos(a * math.pi / 6), 0.016 * math.sin(a * math.pi / 6)) for a in range(12)]
            hull_plate(b, surface, side, y, deck_line(y)[1] - 0.07, outline, "dark", thickness=0.003)
        # anchor in its flush pocket on the bow
        anchor(kit, b, surface, side)
        # flush side doors, and vents near the deck edge
        for y in (-0.80, 1.60):
            hull_plate(b, surface, side, y, 0.40, rect(0.075, 0.12), "door", thickness=0.003, rim="dark")
        for y in (-2.30, 0.50, 3.10):
            hull_plate(b, surface, side, y, 0.53, rect(0.12, 0.028), "dark", thickness=0.002, rim="dark")
        # hull number, low visibility, and draft marks at bow and stern
        kit.text_on_hull(b, surface, "102", side, -4.95, 0.34, 0.20, "dark")
        for y in (-7.25, 7.62):
            for z in (0.03, 0.09, 0.15, 0.21, 0.27):
                hull_plate(b, surface, side, y, z, rect(0.026, 0.009), "white", thickness=0.002)
        # boat bay doors in the sides under the flight deck, and the hull's flush apertures
        hull_plate(b, surface, side, 5.35, 0.34, rect(0.62, 0.26), "door", thickness=0.003, rim="dark")
        for y in (-3.6, -1.2, 1.4):
            hull_plate(b, surface, side, y, 0.48, rect(0.12, 0.05), "panel", thickness=0.002, rim="dark")
        # folding stanchions along the deck edge, bow to the flight deck
        b.railing(deck_edge(side, -6.90, 4.35), height=0.055, spacing=0.09)
        # flight-deck safety nets, sloping outboard, and edge lights
        pts = [Vector(p) for p in deck_edge(side, 4.35, 7.88, inset=0.0, step=0.1)]
        out = Vector((side * 0.07, 0, -0.02))
        for a, c in zip(pts, pts[1:]):
            b.face([b.vert(a), b.vert(c), b.vert(c + out), b.vert(a + out)], "dark", want=(0, 0, 1))
        for k in range(9):
            y = 4.55 + k * 0.40
            x = side * (deck_half(y) - 0.03)
            deck_plate(b, x, y, 0.025, 0.025, "white", thickness=0.004)
    # round the bow: the two rails meet at the stem
    b.railing(deck_edge(-1, -6.90, Y_DECK_TIP + 0.06, step=0.05) + deck_edge(1, Y_DECK_TIP + 0.06, -6.90, step=0.05),
              height=0.055, spacing=0.09)

    # flush deck hatches forward and by the guns
    for x, y, w, l in ((0.0, -6.35, 0.12, 0.10), (0.0, -5.95, 0.10, 0.08), (0.20, -3.95, 0.08, 0.10),
                       (-0.20, -3.95, 0.08, 0.10), (0.0, 4.48, 0.30, 0.06)):
        deck_plate(b, x, y, w, l, "hatch", rim="dark", thickness=0.004)
    # stern: the boat ramp door in the transom, a towed-array port, a stern light
    b.plate(Vector((0.0, 7.902, 0.30)), (-1, 0, 0), (0, 0, 1), rect(0.80, 0.30), 0.004, "door", rim_category="dark")
    b.plate(Vector((0.0, 7.902, 0.08)), (-1, 0, 0), (0, 0, 1), rect(0.08, 0.06), 0.004, "dark")
    b.plate(Vector((0.0, 7.902, 0.53)), (-1, 0, 0), (0, 0, 1), rect(0.03, 0.02), 0.004, "white")
    # safety net across the stern
    bd = deck_half(7.88)
    a, c = Vector((-bd, 7.88, deck_line(7.88)[1])), Vector((bd, 7.88, deck_line(7.88)[1]))
    out = Vector((0, 0.07, -0.02))
    b.face([b.vert(a), b.vert(c), b.vert(c + out), b.vert(a + out)], "dark", want=(0, 0, 1))
    b.detail = False

    return b.finish(NAME + "_base")


def build_flag(kit):
    """The ensign on the staff aft of the mast cap: two-sided grid, map1 = map2 = 0..1 with
    u = 0 at the hoist (the flag shader's wave grows along map2's u)."""
    import bmesh
    import bpy
    y_hoist, z_top, width, height = 0.06, 2.40, 0.42, 0.28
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


# --- painted detail -----------------------------------------------------------------------

def procedural(nt_kit):
    """Albedo details the flat category colors can't give: the darker radar-absorbent finish,
    plate seams and composite panel lines, the boot topping, the flight-deck markings."""

    def geo_xyz(nt):
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        return sep

    def math_node(nt, op, *vals):
        m = nt.nodes.new("ShaderNodeMath")
        m.operation = op
        for idx, val in enumerate(vals):
            if isinstance(val, (int, float)):
                m.inputs[idx].default_value = val
            else:
                nt.links.new(val, m.inputs[idx])
        return m.outputs[0]

    def scale(nt, color, k):
        sc = nt.nodes.new("ShaderNodeVectorMath")
        sc.operation = "SCALE"
        nt.links.new(color, sc.inputs[0])
        if isinstance(k, (int, float)):
            sc.inputs["Scale"].default_value = k
        else:
            nt.links.new(k, sc.inputs["Scale"])
        return sc.outputs[0]

    def paint(nt, base, fac, rgb):
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(fac, mix.inputs["Factor"])
        nt.links.new(base, mix.inputs["A"])
        mix.inputs["B"].default_value = (*nt_kit.srgb(*rgb), 1.0)
        return mix.outputs["Result"]

    def lines(nt, base, coord, period_scale, width, shade):
        """Darken `base` where frac(coord * period_scale + 0.5) < width."""
        fr = math_node(nt, "FRACT", math_node(nt, "MULTIPLY_ADD", coord, period_scale, 0.5))
        lt = math_node(nt, "LESS_THAN", fr, width)
        return scale(nt, base, math_node(nt, "MULTIPLY_ADD", lt, shade - 1.0, 1.0))

    def along_wall(nt, sep):
        """Distance along a wall, whatever way it faces: position . (-ny, nx)."""
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nrm = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], nrm.inputs[0])
        return math_node(nt, "SUBTRACT", math_node(nt, "MULTIPLY", sep.outputs["Y"], nrm.outputs["X"]),
                         math_node(nt, "MULTIPLY", sep.outputs["X"], nrm.outputs["Y"]))

    # the radar-absorbent finish: hull and deckhouse darker than the destroyer's gray, so the ship
    # sits with vanilla's dark capital ships (a linear 0.62 is about 0.80 in sRGB)
    def mottle(nt, a, b_, c, amount):
        """Each plate (cell of the seam grid) a shade lighter or darker than its neighbours."""
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        for i, sock in enumerate((a, b_, c)):
            nt.links.new(sock, comb.inputs[i])
        wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
        wn.noise_dimensions = "3D"
        nt.links.new(comb.outputs[0], wn.inputs["Vector"])
        return math_node(nt, "MULTIPLY_ADD", wn.outputs["Value"], 2 * amount, 1.0 - amount)

    def cell(nt, coord, period_scale):
        return math_node(nt, "FLOOR", math_node(nt, "MULTIPLY_ADD", coord, period_scale, 0.5))

    def hull_detail(nt, base):
        sep = geo_xyz(nt)
        side = math_node(nt, "SIGN", sep.outputs["X"])
        out = scale(nt, base, math_node(nt, "MULTIPLY", mottle(nt, cell(nt, sep.outputs["Y"], 2.0),
                                                                cell(nt, sep.outputs["Z"], 7.0), side, 0.035), 0.62))
        out = lines(nt, out, sep.outputs["Z"], 7.0, 0.030, 0.83)       # strakes
        out = lines(nt, out, sep.outputs["Y"], 2.0, 0.012, 0.83)       # plate butts
        grime = nt.nodes.new("ShaderNodeMapRange")                     # sea staining over the waterline
        nt.links.new(sep.outputs["Z"], grime.inputs["Value"])
        grime.inputs["From Min"].default_value = 0.02
        grime.inputs["From Max"].default_value = 0.14
        grime.inputs["To Min"].default_value = 0.74
        grime.inputs["To Max"].default_value = 1.0
        out = scale(nt, out, grime.outputs[0])
        # rust weeping from the fairleads and the anchor pocket, fading downward
        streak = None
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 40.0
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
        for y0, z0, w in [(y, deck_line(y)[1] - 0.085, 0.016) for y in HAWSE_Y] + [(ANCHOR_Y, ANCHOR_Z - 0.06, 0.022)]:
            near = math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", sep.outputs["Y"], y0)), w)
            fade = nt.nodes.new("ShaderNodeMapRange")
            nt.links.new(sep.outputs["Z"], fade.inputs["Value"])
            fade.inputs["From Min"].default_value = z0 - 0.26
            fade.inputs["From Max"].default_value = z0
            band = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", near, fade.outputs[0]),
                             math_node(nt, "LESS_THAN", sep.outputs["Z"], z0))
            streak = band if streak is None else math_node(nt, "MAXIMUM", streak, band)
        streak = math_node(nt, "MULTIPLY", streak, math_node(nt, "MULTIPLY_ADD", noise.outputs["Fac"], 0.6, 0.2))
        out = paint(nt, out, streak, (88, 62, 48))
        out = paint(nt, out, math_node(nt, "LESS_THAN", sep.outputs["Z"], 0.02), (30, 30, 32))   # boot topping
        return paint(nt, out, math_node(nt, "LESS_THAN", sep.outputs["Z"], -0.07), (92, 38, 34))

    def wall_detail(nt, base):
        sep = geo_xyz(nt)
        along = along_wall(nt, sep)
        k = mottle(nt, cell(nt, along, 3.2), cell(nt, sep.outputs["Z"], 8.0), math_node(nt, "SIGN", sep.outputs["X"]),
                   0.03)
        out = scale(nt, base, math_node(nt, "MULTIPLY", k, 0.64))
        out = lines(nt, out, sep.outputs["Z"], 8.0, 0.035, 0.80)       # composite panel joints
        return lines(nt, out, along, 3.2, 0.014, 0.80)

    def roof_detail(nt, base):
        sep = geo_xyz(nt)
        out = lines(nt, base, sep.outputs["X"], 4.0, 0.02, 0.85)
        return lines(nt, out, sep.outputs["Y"], 3.0, 0.015, 0.85)

    def door_detail(nt, base):
        sep = geo_xyz(nt)
        return lines(nt, base, sep.outputs["Z"], 60.0, 0.25, 0.86)

    def panel_detail(nt, base):
        """Radar and antenna arrays: a fine grid of tiles."""
        sep = geo_xyz(nt)
        out = lines(nt, base, sep.outputs["Z"], 40.0, 0.12, 0.88)
        return lines(nt, out, along_wall(nt, sep), 40.0, 0.12, 0.88)

    def deck_detail(nt, base):
        sep = geo_xyz(nt)
        x, y = sep.outputs["X"], sep.outputs["Y"]
        ax = math_node(nt, "ABSOLUTE", x)
        fdeck = math_node(nt, "MULTIPLY", math_node(nt, "GREATER_THAN", y, 4.40), math_node(nt, "LESS_THAN", y, 7.86))
        # deck plating seams, then the flight deck's non-skid, darker than the forecastle's
        out = lines(nt, base, y, 2.0, 0.012, 0.88)
        out = lines(nt, out, x, 3.0, 0.016, 0.90)
        out = scale(nt, out, math_node(nt, "MULTIPLY_ADD", fdeck, -0.18, 1.0))
        dy = math_node(nt, "SUBTRACT", y, LOCATORS["helo_deck"][1])
        dist = math_node(nt, "SQRT", math_node(nt, "ADD", math_node(nt, "MULTIPLY", x, x), math_node(nt, "MULTIPLY", dy, dy)))
        ring = math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", dist, 0.50)), 0.014)
        centre = math_node(nt, "MULTIPLY", math_node(nt, "LESS_THAN", ax, 0.010), math_node(nt, "GREATER_THAN", y, 4.62))
        cross = math_node(nt, "MULTIPLY", math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", dy), 0.010),
                          math_node(nt, "LESS_THAN", ax, 0.66))
        foul = math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", y, 4.62)), 0.010)
        edge = math_node(nt, "MULTIPLY", math_node(nt, "GREATER_THAN", ax, 0.785), math_node(nt, "LESS_THAN", ax, 0.805))
        marks = math_node(nt, "MAXIMUM", math_node(nt, "MAXIMUM", ring, centre), math_node(nt, "MAXIMUM", cross, edge))
        out = paint(nt, out, math_node(nt, "MULTIPLY", marks, fdeck), (206, 206, 198))
        out = paint(nt, out, math_node(nt, "MULTIPLY", foul, fdeck), (196, 160, 40))
        # tie-down points on the flight deck: dots on a grid
        dots = math_node(nt, "MULTIPLY",
                         math_node(nt, "LESS_THAN", math_node(nt, "FRACT", math_node(nt, "MULTIPLY", x, 10.0)), 0.12),
                         math_node(nt, "LESS_THAN", math_node(nt, "FRACT", math_node(nt, "MULTIPLY", y, 10.0)), 0.12))
        return scale(nt, out, math_node(nt, "MULTIPLY_ADD", math_node(nt, "MULTIPLY", dots, fdeck), -0.45, 1.0))

    return {("hull", "albedo"): hull_detail, ("wall", "albedo"): wall_detail, ("roof", "albedo"): roof_detail,
            ("deck", "albedo"): deck_detail, ("door", "albedo"): door_detail,
            ("panel", "albedo"): panel_detail}
