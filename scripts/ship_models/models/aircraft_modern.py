"""Naval aircraft for the modern ships' decks: static attachments on one shared atlas.

- ``te_helicopter``: a Seahawk-type naval helicopter, four main blades spread.
- ``te_jet_fighter``: an F-35C-type carrier fighter, wings spread.
- ``te_prop_fighter``: a Hellcat-type carrier fighter for the propeller-era fleet carrier:
  radial cowling, three-blade propeller, bubble canopy, sitting tail-down on its tailwheel.
- ``te_uav``: a medium fixed-wing drone (Hermes 450 class): long straight wing, V-tail,
  pusher propeller.
- ``te_tiltrotor``: an Osprey-type tiltrotor, nacelles up as it stands on deck.

Each is built in metres from the real aircraft's dimensions and drawn at SCALE (20 m to the
unit), one scale for all, so a fighter and a helicopter keep their true sizes against each
other. The modern carrier, kept to vanilla's carrier length of about 16 units, draws a Nimitz
at about 21 m to the unit, so its air wing is close to true size on its deck rather than the
oversized toys vanilla's carrier carries (vanilla's Bleriot is about 2.7 times life against its
carrier); on the destroyer (16 m to the unit) the helicopter, rotor included, fits inside the
flight deck. Each part's origin is the middle of its length on the deck (z = 0 at the wheels),
so a locator marks where the aircraft is parked; the nose points along -y as a gun's barrel
does, and the ``gun`` locator the build wants sits at the nose. Ships mount them with
``disabled = yes``: the entities have no fire state.
"""

from __future__ import annotations

import math

from weapons_modern import install_shared_margin

NAME = "te_naval_aircraft_modern"
# 1024: about 19 px a metre, so a roundel and a rotor blade's chord span several texels.
ATLAS_SIZE = 1024
# Contact shadows only (0.8 m): at a longer reach the rotor blades and fins, a metre or two
# over the fuselage and tailplanes, baked dark blotches onto them.
AO_DISTANCE = 0.04
METRES_PER_UNIT = 20.0
M = 1.0 / METRES_PER_UNIT
SCALE = {name: M for name in ("te_helicopter", "te_jet_fighter", "te_prop_fighter", "te_uav", "te_tiltrotor")}

# Front and back of each aircraft's footprint along its length, in metres from its nose (the
# helicopter's rotor reaches ahead of it, the tiltrotor's refuelling probe too); the part is
# centred between them.
EXTENT = {"te_helicopter": (-3.78, 15.6), "te_jet_fighter": (0.0, 15.7), "te_prop_fighter": (0.0, 10.0),
          "te_uav": (0.0, 5.75), "te_tiltrotor": (-1.3, 17.5)}

# The Hellcat sits tail-down: its level airframe is pitched nose-up about the main gear station
# and raised so the wheels stand on the deck.
PROP_PITCH = -11.0          # degrees about +x; negative lifts the nose (-y)
PROP_PIVOT_Y = 3.0
PROP_HEIGHT = 1.77          # thrust line above the deck at the pivot, metres


def prop_pose(co):
    """A point of the Hellcat's level airframe (thrust line z = 0) in its tail-down stance."""
    a = math.radians(PROP_PITCH)
    x, y, z = co
    dy = y - PROP_PIVOT_Y
    return (x, PROP_PIVOT_Y + dy * math.cos(a) - z * math.sin(a), dy * math.sin(a) + z * math.cos(a) + PROP_HEIGHT)


_NOSE = {"te_helicopter": (0.0, 0.05, 1.35), "te_jet_fighter": (0.0, 0.0, 1.95),
         "te_prop_fighter": prop_pose((0.0, 0.0, 0.0)), "te_uav": (0.0, 0.0, 0.95),
         "te_tiltrotor": (0.0, 0.0, 1.85)}
# mesh/pdxmesh stem: the nose, where the build puts the "gun" locator, in model units
PARTS = {name: (0.0, (co[1] - sum(EXTENT[name]) / 2) * M, co[2] * M) for name, co in _NOSE.items()}


install_shared_margin()  # one bake margin round all the parts (see weapons_modern)


# --- helpers ------------------------------------------------------------------------------

def _v(co):
    from mathutils import Vector
    return Vector(co)


def loft(b, stations, segments, category, glass=None, caps=(True, True), cap_category=None):
    """A fuselage: superellipse sections (y, z centre, half width, half height above, below,
    exponent) from nose to tail, joined by quads wound outward by construction. glass:
    (y0, y1, a0, a1): faces whose middle lies between y0 and y1 at a section angle between a0
    and a1 degrees (0 port, 90 top, 180 starboard) are glazed."""
    rings = []
    for st in stations:
        y, zc, hw, hu, hd = st[:5]
        p = st[5] if len(st) > 5 else 2.0
        ring = []
        for i in range(segments):
            a = 2 * math.pi * i / segments
            c, s = math.cos(a), math.sin(a)
            x = hw * math.copysign(abs(c) ** (2 / p), c)
            z = zc + (hu if s >= 0 else hd) * math.copysign(abs(s) ** (2 / p), s)
            ring.append(b.vert((x, y, z)))
        rings.append((ring, zc))
    for (ra, za), (rb, zb) in zip(rings, rings[1:]):
        for i in range(segments):
            j = (i + 1) % segments
            cat_ = category
            if glass:
                mid = (ra[i].co + ra[j].co + rb[i].co + rb[j].co) / 4
                ang = math.degrees(math.atan2(mid.z - (za + zb) / 2, mid.x)) % 360
                if glass[0] <= mid.y <= glass[1] and glass[2] <= ang <= glass[3]:
                    cat_ = "glass"
            b.face([ra[i], rb[i], rb[j], ra[j]], cat_, smooth=True)
    if caps[0]:
        b.face(rings[0][0], cap_category or category, want=(0, -1, 0))
    if caps[1]:
        b.face(rings[-1][0], cap_category or category, want=(0, 1, 0))


def slab(b, origin, u, v, outline, thickness, category, rim=None):
    """A two-sided flat part (wing, fin, blade): `outline` in (u, v) coordinates from
    `origin`, `thickness` across u x v."""
    o, u, v = _v(origin), _v(u).normalized(), _v(v).normalized()
    n = u.cross(v).normalized()
    top = [b.vert(o + u * a + v * c + n * (thickness / 2)) for a, c in outline]
    bot = [b.vert(o + u * a + v * c - n * (thickness / 2)) for a, c in outline]
    b.face(top, category, want=n)
    b.face(bot, category, want=-n)
    centre = sum((p.co for p in top), _v((0, 0, 0))) / len(top)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        out = (top[i].co + top[j].co) / 2 - centre
        out -= n * out.dot(n)
        b.face([bot[i], bot[j], top[j], top[i]], rim or category, want=out)


def wing(b, plan, z, thickness, category, rim=None):
    """A flat horizontal surface from a plan [(x, y), ...]."""
    slab(b, (0, 0, z), (1, 0, 0), (0, 1, 0), plan, thickness, category, rim)


def fin(b, x, outline_yz, thickness, category, cant=0.0, root_z=0.0):
    """A vertical surface in the plane x, outline [(y, height above root_z)], canted outboard
    by `cant` degrees (toward +x for x > 0)."""
    s = 1.0 if x >= 0 else -1.0
    c = math.radians(cant)
    slab(b, (x, 0, root_z), (0, 1, 0), (s * math.sin(c), 0, math.cos(c)), outline_yz, thickness, category)


def blades(b, centre, normal, count, radius, chord, thickness, category, start=0.0, root=0.0, tip=None,
           taper=1.0):
    """Rotor or propeller blades as thin plates about `centre`, in the plane across `normal`;
    `start` turns the first blade (degrees), `tip` paints the outer `tip[0]` metres `tip[1]`."""
    n = _v(normal).normalized()
    helper = _v((0, 0, 1)) if abs(n.z) < 0.9 else _v((0, -1, 0))
    e1 = helper.cross(n).normalized()
    e2 = n.cross(e1).normalized()
    for k in range(count):
        a = math.radians(start + 360.0 * k / count)
        u = e1 * math.cos(a) + e2 * math.sin(a)
        v = n.cross(u)
        c0, c1 = chord / 2, chord * taper / 2
        end = radius - (tip[0] if tip else 0.0)
        slab(b, centre, u, v, [(root, -c0), (end, -c0 + (c0 - c1) * (end - root) / (radius - root)),
                               (end, c0 - (c0 - c1) * (end - root) / (radius - root)), (root, c0)],
             thickness, category)
        if tip:
            slab(b, centre, u, v, [(end, -c1), (radius, -c1), (radius, c1), (end, c1)], thickness, tip[1])


def wheel(b, x, y, r, width, category="dark"):
    b.cylinder((x - width / 2, y, r), (x + width / 2, y, r), r, r, 10, category)


def strut(b, a, c, thickness=0.12, category="gun"):
    b.cylinder(a, c, thickness / 2, thickness / 2, 6, category)


def disc(b, centre, normal, along, r, category="mark", segments=12, thickness=0.02):
    n = _v(normal).normalized()
    u = _v(along)
    u = (u - n * u.dot(n)).normalized()
    v = n.cross(u)
    b.plate(centre, u, v, [(r * math.cos(2 * math.pi * i / segments), r * math.sin(2 * math.pi * i / segments))
                           for i in range(segments)], thickness, category)


def panel(b, centre, normal, along, w, h, category, thickness=0.02):
    n = _v(normal).normalized()
    u = _v(along)
    u = (u - n * u.dot(n)).normalized()
    v = n.cross(u)
    b.plate(centre, u, v, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], thickness, category)


def finish(b, name):
    """Finish a part built in metres from its nose: centre it on its EXTENT, scale to units."""
    from mathutils import Matrix
    obj = b.finish(name)
    centre = sum(EXTENT[name]) / 2
    obj.data.transform(Matrix.Scale(SCALE[name], 4) @ Matrix.Translation((0.0, -centre, 0.0)))
    return obj


# --- Seahawk ------------------------------------------------------------------------------

def build_helicopter(kit):
    """MH-60R proportions: 15.3 m fuselage, 16.4 m four-blade rotor, the tail rotor on the
    starboard side of a swept pylon, a stabilator, main wheels on stub sponsons and a tail wheel
    under the boom, a torpedo on each weapons pylon, a sensor turret under the nose."""
    b = kit.Builder()
    loft(b, [(0.0, 1.35, 0.15, 0.15, 0.15), (0.5, 1.37, 0.70, 0.55, 0.55, 2.2), (1.5, 1.50, 1.05, 0.85, 0.75, 2.6),
             (2.8, 1.62, 1.18, 1.0, 0.85, 3.2), (6.8, 1.62, 1.18, 1.0, 0.85, 3.2), (8.2, 1.85, 0.80, 0.70, 0.55, 2.8),
             (9.8, 2.10, 0.42, 0.42, 0.32, 2.4), (13.0, 2.30, 0.28, 0.32, 0.22, 2.2),
             (14.6, 2.40, 0.22, 0.28, 0.18, 2.2)],
         16, "wall", glass=(0.3, 2.7, 15, 165))
    # engine and gearbox fairing, exhausts
    loft(b, [(2.4, 2.50, 0.05, 0.05, 0.05), (3.2, 2.60, 0.85, 0.55, 0.30, 3.0), (7.0, 2.60, 0.85, 0.55, 0.30, 3.0),
             (8.6, 2.35, 0.30, 0.25, 0.15, 2.4)], 12, "wall")
    for s in (1, -1):
        b.cylinder((s * 0.75, 6.3, 2.75), (s * 1.05, 7.0, 2.85), 0.22, 0.2, 8, "dark")
        panel(b, (s * 0.86, 4.4, 2.7), (s, 0, 0.4), (0, 1, 0), 1.4, 0.35, "dark")  # intake grilles
    # rotor: mast, hub, four spread blades with light tips
    b.cylinder((0, 4.4, 3.1), (0, 4.4, 3.75), 0.28, 0.24, 10, "gun")
    b.cylinder((0, 4.4, 3.68), (0, 4.4, 3.95), 0.62, 0.55, 12, "dark")
    blades(b, (0, 4.4, 3.86), (0, 0, 1), 4, 8.18, 0.53, 0.07, "dark", start=0.0, root=0.4, tip=(0.6, "white"))
    # tail: swept pylon, tail rotor on the starboard side, stabilator
    fin(b, 0.0, [(12.4, 2.1), (14.4, 2.1), (15.6, 4.9), (14.9, 4.95)], 0.42, "wall")
    b.cylinder((-0.2, 15.05, 4.05), (-0.5, 15.05, 4.05), 0.16, 0.16, 8, "dark")
    blades(b, (-0.45, 15.05, 4.05), (-1, 0, 0), 4, 1.67, 0.22, 0.04, "dark", start=45.0, root=0.12,
           tip=(0.2, "white"))
    wing(b, [(-2.2, 13.8), (2.2, 13.8), (2.2, 14.75), (-2.2, 14.75)], 2.45, 0.12, "wall")
    # landing gear: main wheels on stub sponsons, tail wheel under the boom
    for s in (1, -1):
        b.box(min(s * 0.9, s * 1.45), max(s * 0.9, s * 1.45), 2.5, 3.5, 0.85, 1.15, "wall", inset=0.05)
        strut(b, (s * 1.45, 3.0, 0.36), (s * 1.2, 3.0, 0.95), 0.16)
        wheel(b, s * 1.45, 3.0, 0.36, 0.26)
    strut(b, (0, 10.55, 0.24), (0, 10.3, 1.82), 0.14)
    wheel(b, 0.0, 10.55, 0.22, 0.36)
    # cabin door (starboard), windows, weapons pylons with torpedoes, sensor turret
    panel(b, (-1.18, 4.7, 1.5), (-1, 0, 0), (0, 1, 0), 1.7, 1.25, "door")
    panel(b, (-1.185, 4.4, 1.85), (-1, 0, 0), (0, 1, 0), 0.5, 0.4, "glass")
    for y in (4.0, 5.6):
        panel(b, (1.185, y, 1.9), (1, 0, 0), (0, 1, 0), 0.5, 0.42, "glass")
    for s in (1, -1):
        b.box(min(s * 1.05, s * 1.95), max(s * 1.05, s * 1.95), 6.0, 6.8, 1.75, 1.95, "wall")
        b.cylinder((s * 1.85, 5.0, 1.45), (s * 1.85, 7.7, 1.45), 0.17, 0.15, 8, "white")
        strut(b, (s * 1.85, 6.4, 1.6), (s * 1.85, 6.4, 1.78), 0.1)
    b.cylinder((0, 0.95, 0.88), (0, 0.95, 0.62), 0.22, 0.2, 10, "dark")
    # roundel on each side of the boom, an antenna on top
    for s in (1, -1):
        disc(b, (s * 0.37, 11.2, 2.15), (s, 0, 0), (0, 1, 0), 0.33)
    strut(b, (0, 7.6, 2.55), (0, 8.2, 3.0), 0.05, "dark")
    return finish(b, "te_helicopter")


# --- F-35C ----------------------------------------------------------------------------------

def build_jet(kit):
    """F-35C proportions: 15.7 m long, 13.1 m span; a blended fuselage with intakes beside the
    cockpit, a one-piece canopy, a broad trapezoidal wing, twin canted fins, stabilators, the
    engine nozzle, a tricycle gear with twin nose wheels and a tailhook."""
    b = kit.Builder()
    body = "mast"
    loft(b, [(0.0, 1.95, 0.06, 0.06, 0.06), (1.2, 1.98, 0.38, 0.36, 0.40, 2.2), (2.8, 2.05, 0.62, 0.55, 0.55, 2.4),
             (4.4, 2.12, 0.95, 0.62, 0.60, 2.8), (5.6, 2.15, 1.50, 0.62, 0.62, 3.2), (8.0, 2.18, 1.62, 0.58, 0.62, 3.6),
             (11.0, 2.22, 1.50, 0.52, 0.55, 3.6), (13.2, 2.25, 1.05, 0.48, 0.50, 3.0),
             (14.6, 2.28, 0.72, 0.55, 0.55, 2.4)], 16, body)
    loft(b, [(2.3, 2.50, 0.05, 0.05, 0.05), (3.0, 2.55, 0.40, 0.42, 0.10), (4.3, 2.58, 0.46, 0.56, 0.10),
             (5.6, 2.55, 0.36, 0.40, 0.10), (6.6, 2.50, 0.06, 0.05, 0.05)], 12, "glass")
    b.cylinder((0, 14.5, 2.28), (0, 15.7, 2.28), 0.6, 0.5, 14, "barrel", cap_category="dark")
    # intakes: a box on each flank with a dark mouth
    for s in (1, -1):
        x0, x1 = sorted((s * 0.95, s * 1.6))
        b.box(x0, x1, 4.8, 7.4, 1.72, 2.48, body, inset=0.12)
        panel(b, (s * 1.27, 4.8, 2.1), (0, -1, 0), (1, 0, 0), 0.6, 0.72, "dark")
    wing(b, [(1.4, 6.2), (6.55, 9.7), (6.55, 11.0), (1.4, 11.9), (-1.4, 11.9), (-6.55, 11.0), (-6.55, 9.7),
             (-1.4, 6.2)], 2.05, 0.22, body)
    for s in (1, -1):
        wing(b, [(s * 1.0, 12.6), (s * 3.4, 14.4), (s * 3.4, 15.4), (s * 1.0, 15.6)], 2.22, 0.15, body)
        fin(b, s * 0.95, [(11.0, 0.0), (14.0, 0.0), (14.9, 1.98), (13.4, 1.98)], 0.12, body, cant=22.0, root_z=2.5)
    # landing gear and tailhook
    strut(b, (0, 2.6, 1.55), (0, 2.5, 0.32), 0.16)
    for s in (1, -1):
        wheel(b, s * 0.17, 2.5, 0.32, 0.18)
        strut(b, (s * 1.35, 9.0, 1.65), (s * 1.6, 9.1, 0.42), 0.2)
        wheel(b, s * 1.6, 9.1, 0.42, 0.28)
        panel(b, (s * 1.25, 9.0, 1.58), (0, 0, -1), (0, 1, 0), 1.0, 0.06, body, thickness=0.5)  # gear door
    strut(b, (0, 13.0, 1.78), (0, 15.0, 1.45), 0.09, "dark")
    for s in (1, -1):  # a roundel on each wing
        disc(b, (s * 4.4, 10.0, 2.16), (0, 0, 1), (0, 1, 0), 0.5)
    return finish(b, "te_jet_fighter")


# --- Hellcat -----------------------------------------------------------------------------

def build_prop_fighter(kit):
    """F6F Hellcat proportions: 10.2 m long, 13.1 m span, a 4.0 m three-blade propeller; a deep
    radial cowling, a bubble canopy, a low wing with dihedral outer panels and squared tips, the
    tail-down stance on wide main gear and a tail wheel."""
    b = kit.Builder()
    body = "panel"
    loft(b, [(0.35, 0.0, 0.62, 0.62, 0.68, 2.0), (0.6, -0.02, 0.72, 0.70, 0.80, 2.0),
             (1.8, -0.02, 0.74, 0.72, 0.84, 2.1), (2.6, 0.02, 0.70, 0.74, 0.78, 2.2),
             (4.4, 0.08, 0.62, 0.78, 0.72, 2.4), (6.2, 0.12, 0.48, 0.62, 0.55, 2.4),
             (8.3, 0.18, 0.28, 0.45, 0.32, 2.2), (9.9, 0.25, 0.08, 0.15, 0.10, 2.0)],
         16, body, cap_category="dark")
    b.cylinder((0, 0.30, 0.0), (0, 0.42, 0.0), 0.66, 0.70, 16, "gun", caps=(False, False))  # cowl lip
    b.cylinder((0, 0.02, 0.0), (0, 0.40, 0.0), 0.06, 0.26, 10, "dark")                       # hub
    blades(b, (0, 0.28, 0.0), (0, -1, 0), 3, 2.0, 0.30, 0.05, "dark", start=90.0, root=0.15, tip=(0.2, "orange"),
           taper=0.75)
    loft(b, [(3.5, 0.70, 0.05, 0.05, 0.05), (3.9, 0.72, 0.36, 0.40, 0.05), (4.8, 0.72, 0.38, 0.46, 0.05),
             (5.6, 0.70, 0.30, 0.32, 0.05), (6.4, 0.66, 0.06, 0.06, 0.05)], 12, "glass")
    for s in (1, -1):  # exhaust stubs behind the cowl
        b.box(min(s * 0.62, s * 0.78), max(s * 0.62, s * 0.78), 1.9, 2.3, -0.35, -0.15, "dark")
    # wing: flat centre section, outer panels with 7.5 degrees of dihedral, squared tips
    wing(b, [(1.7, 2.17), (1.7, 4.62), (-1.7, 4.62), (-1.7, 2.17)], -0.55, 0.30, body)
    dihedral = math.radians(7.5)
    for s in (1, -1):
        slab(b, (s * 1.7, 0, -0.55), (s * math.cos(dihedral), 0, math.sin(dihedral)), (0, 1, 0),
             [(0, 2.17), (4.7, 2.55), (4.83, 2.75), (4.83, 3.95), (4.7, 4.1), (0, 4.62)], 0.24, body)
        tip = (s * (1.7 + 4.0 * math.cos(dihedral)), 3.0, -0.55 + 4.0 * math.sin(dihedral) + 0.12)
        disc(b, tip, (0, 0, 1), (0, 1, 0), 0.45)  # roundel on each wing
    wing(b, [(0.3, 8.4), (2.45, 8.9), (2.45, 9.65), (0.3, 9.95), (-0.3, 9.95), (-2.45, 9.65), (-2.45, 8.9),
             (-0.3, 8.4)], 0.25, 0.14, body)
    fin(b, 0.0, [(8.0, 0.35), (9.95, 0.35), (9.95, 1.9), (9.6, 2.25), (9.1, 2.3), (8.7, 1.5)], 0.14, body)
    for s in (1, -1):
        disc(b, (s * 0.52, 6.6, 0.05), (s, 0, 0), (0, 1, 0), 0.32)
    # tail-down stance: pitch the airframe nose-up, then stand the gear on the deck
    for v in b.bm.verts:
        v.co = prop_pose(tuple(v.co))
    for s in (1, -1):
        top = prop_pose((s * 1.75, 3.0, -0.68))
        axle = (s * 1.95, top[1] - 0.15, 0.42)
        strut(b, top, axle, 0.16)
        wheel(b, axle[0], axle[1], 0.42, 0.2)
        b.box(min(s * 1.82, s * 2.08), max(s * 1.82, s * 2.08), axle[1] - 0.25, axle[1] + 0.3, 0.45, 1.0, body)
    tail = prop_pose((0.0, 8.6, -0.12))
    strut(b, tail, (0.0, tail[1] + 0.1, 0.17), 0.1)
    wheel(b, 0.0, tail[1] + 0.1, 0.17, 0.1)
    return finish(b, "te_prop_fighter")


# --- drone -----------------------------------------------------------------------------------

def build_uav(kit):
    """A Hermes 450-class drone: 6.1 m long, 10.5 m span; a bulbous satcom nose, a sensor ball,
    a high straight wing, a V-tail and a two-blade pusher propeller."""
    b = kit.Builder()
    body = "mast"
    loft(b, [(0.0, 0.95, 0.06, 0.06, 0.06), (0.4, 0.98, 0.30, 0.30, 0.25, 2.2), (1.2, 1.02, 0.36, 0.38, 0.30, 2.4),
             (3.2, 1.05, 0.32, 0.32, 0.28, 2.4), (5.0, 1.10, 0.18, 0.20, 0.16, 2.2), (5.6, 1.12, 0.10, 0.10, 0.10)],
         12, body)
    wing(b, [(0.3, 2.3), (5.25, 2.55), (5.25, 3.0), (0.3, 3.2), (-0.3, 3.2), (-5.25, 3.0), (-5.25, 2.55),
             (-0.3, 2.3)], 1.36, 0.12, body)
    vee = math.radians(40.0)
    for s in (1, -1):
        slab(b, (s * 0.08, 4.55, 1.18), (s * math.cos(vee), 0, math.sin(vee)), (0, 1, 0),
             [(0, 0), (1.3, 0.35), (1.3, 0.85), (0, 1.0)], 0.06, body)
        disc(b, (s * 3.9, 2.8, 1.43), (0, 0, 1), (0, 1, 0), 0.3)
    b.cylinder((0, 5.5, 1.12), (0, 5.8, 1.12), 0.09, 0.04, 8, "dark")
    blades(b, (0, 5.68, 1.12), (0, 1, 0), 2, 0.78, 0.13, 0.03, "dark", start=20.0, root=0.05)
    b.cylinder((0, 0.95, 0.74), (0, 0.95, 0.52), 0.19, 0.18, 10, "dark")
    panel(b, (0, 0.76, 0.6), (0, -1, 0), (1, 0, 0), 0.14, 0.1, "glass", thickness=0.03)
    strut(b, (0, 0.75, 0.72), (0, 0.72, 0.13), 0.06)
    wheel(b, 0.0, 0.72, 0.13, 0.08)
    for s in (1, -1):
        strut(b, (s * 0.2, 2.9, 0.8), (s * 0.62, 2.95, 0.17), 0.06)
        wheel(b, s * 0.62, 2.95, 0.17, 0.09)
    strut(b, (0, 1.6, 1.38), (0, 1.9, 1.7), 0.04, "dark")  # antenna
    return finish(b, "te_uav")


# --- Osprey ------------------------------------------------------------------------------------

def build_tiltrotor(kit):
    """V-22 proportions: 17.5 m long, 25.8 m across the rotors, two 11.6 m three-blade
    proprotors on nacelles turned up; a boxy fuselage with gear sponsons, a high wing with
    a slight forward sweep, an H-tail, the refuelling probe and a twin-wheel nose gear."""
    b = kit.Builder()
    body = "wall"
    loft(b, [(0.0, 1.85, 0.15, 0.15, 0.15), (0.8, 1.95, 0.85, 0.75, 0.80, 2.2), (2.4, 2.20, 1.30, 1.10, 1.15, 2.6),
             (4.2, 2.40, 1.45, 1.30, 1.35, 3.6), (12.0, 2.40, 1.45, 1.30, 1.35, 3.6), (14.2, 2.80, 1.15, 0.95, 0.85, 3.0),
             (16.4, 3.15, 0.55, 0.50, 0.30, 2.4), (17.4, 3.30, 0.20, 0.20, 0.15)],
         16, body, glass=(0.4, 2.6, 25, 155))
    for s in (1, -1):  # gear sponsons
        x0, x1 = sorted((s * 1.3, s * 2.25))
        b.box(x0, x1, 4.8, 11.2, 0.75, 2.0, body, inset=0.15)
    wing(b, [(7.0, 6.3), (7.0, 8.8), (0.0, 9.5), (-7.0, 8.8), (-7.0, 6.3), (0.0, 7.0)], 3.95, 0.35, body)
    loft(b, [(6.0, 3.60, 0.3, 0.10, 0.10), (7.0, 3.75, 1.0, 0.35, 0.20, 2.6), (9.6, 3.75, 1.0, 0.35, 0.20, 2.6),
             (11.0, 3.60, 0.3, 0.15, 0.10)], 10, body)
    for s in (1, -1):  # nacelles up, spinners, proprotors
        x = s * 7.0
        b.cylinder((x, 7.6, 2.5), (x, 7.6, 6.0), 0.85, 0.75, 14, body)
        b.cylinder((x, 7.6, 2.5), (x, 7.6, 2.8), 0.7, 0.85, 14, "dark", caps=(True, False))
        b.cylinder((x, 7.6, 6.0), (x, 7.6, 6.55), 0.72, 0.28, 12, "gun", cap_category="dark")
        blades(b, (x, 7.6, 6.3), (0, 0, 1), 3, 5.8, 0.8, 0.08, "dark", start=30.0 if s > 0 else 90.0, root=0.5,
               tip=(0.5, "white"), taper=0.7)
        panel(b, (x + s * 0.8, 7.6, 4.6), (s, 0, 0), (0, 0, 1), 0.9, 0.5, "dark")  # exhaust grille
        disc(b, (s * 2.25, 8.0, 1.4), (s, 0, 0), (0, 1, 0), 0.42)
    # H-tail
    wing(b, [(-2.8, 15.3), (2.8, 15.3), (2.8, 17.0), (-2.8, 17.0)], 3.55, 0.18, body)
    for s in (1, -1):
        fin(b, s * 2.8, [(14.8, 2.5), (17.0, 2.5), (17.5, 5.3), (16.3, 5.3)], 0.14, body)
    # gear, refuelling probe, cabin windows, side door
    strut(b, (0, 1.9, 1.2), (0, 1.9, 0.32), 0.16)
    for s in (1, -1):
        wheel(b, s * 0.18, 1.9, 0.32, 0.18)
        wheel(b, s * 1.8, 8.0, 0.45, 0.36)
        strut(b, (s * 1.8, 8.0, 0.45), (s * 1.8, 8.0, 0.8), 0.18)
        for y in (5.6, 7.4, 10.4):
            panel(b, (s * 1.45, y, 2.75), (s, 0, 0), (0, 1, 0), 0.45, 0.4, "glass")
    panel(b, (1.46, 3.4, 2.1), (1, 0, 0), (0, 1, 0), 1.0, 1.5, "door")
    strut(b, (-0.55, 2.6, 2.75), (-0.85, -1.3, 2.75), 0.14, "dark")
    return finish(b, "te_tiltrotor")


# Build order sets each part's place in the AO bake (one unit apart along x): the widest,
# the tiltrotor, goes last beside the narrow drone.
BUILDERS = {"te_helicopter": build_helicopter, "te_jet_fighter": build_jet, "te_prop_fighter": build_prop_fighter,
            "te_uav": build_uav, "te_tiltrotor": build_tiltrotor}
