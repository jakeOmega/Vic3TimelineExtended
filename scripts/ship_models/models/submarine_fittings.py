"""Static fittings that tell apart the three ship types on the modern submarine (#2228).

Each is its own .mesh, built about the ``te_submarine_modern`` locator it rests on, with
z = 0 at that locator (the sail's foot for ``fit_sail``, the top of the casing for
``fit_deck_aft`` and ``fit_deck_fore``); parts reach below it into the round hull. They
attach with ``disabled = yes`` (no states), so the ``gun`` locator every attachment set
writes at its muzzle position is unused. All share one small atlas,
``te_submarine_fittings_*``.

- ``te_submarine_lo_sail`` (stealth attack submarine, ``fit_sail``): a faceted,
  inward-sloping low-observable fairing that encloses the base's round sail; the masts
  pass through its roof and the fairwater planes through its walls.
- ``te_submarine_dry_deck`` (stealth attack submarine, ``fit_deck_aft``): a dry-deck
  shelter, the swimmer-delivery hangar a special-operations boat carries behind its sail.
- ``te_submarine_drone_hangar`` (autonomous swarm submarine, ``fit_deck_aft``): a low
  payload module with six launch hatches, two orange UUVs on cradles and a recovery
  A-frame.
- ``te_submarine_uuv_pods`` (autonomous swarm submarine, ``fit_deck_fore``): two
  strapped-on UUV pods either side of the casing, forward of the sail.
- ``te_submarine_datalink_mast`` (autonomous swarm submarine, ``fit_sail``): a tall
  datalink mast with a radome, standing above the sail's other masts.

The colors are the kit's categories (an attachment set has no ``procedural``): ``vls``
(52, 54, 56) is the nearest to the base's anechoic coat (50, 52, 55).
"""

from __future__ import annotations

import math

NAME = "te_submarine_fittings"
ATLAS_SIZE = 512
AO_DISTANCE = 0.12

# Where the base's hull is, for parts that must reach into it (submarine_modern's R, ZC and
# its locators' heights): the casing top is z = 0 at the deck locators.
R = 0.30
AXIS_BELOW_DECK = 0.30          # the hull axis lies this far below the deck locators


def deck_drop(x):
    """How far the round hull's surface falls below the casing top at x off the centreline."""
    return R - math.sqrt(max(0.0, R * R - x * x))


# --- helpers (copied from submarine_modern; the kit lacks a lofted ring and a pod) ----------

def loft(b, rings, categories, smooth=False, top_category=None):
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


def body_of_revolution(b, x, z, stations, segments, category, cap_category=None):
    """A body along y about (x, ., z): stations [(y, r)] from nose to tail, r = 0 at a tip."""
    from mathutils import Vector
    rings = []
    for y, r in stations:
        if r <= 0:
            rings.append([b.vert((x, y, z))])
        else:
            rings.append([b.vert((x + r * math.sin(2 * math.pi * i / segments), y,
                                  z + r * math.cos(2 * math.pi * i / segments))) for i in range(segments)])
    for k in range(len(stations) - 1):
        ya, yb, ra, rb = stations[k][0], stations[k + 1][0], rings[k], rings[k + 1]
        if len(ra) == 1 and len(rb) == 1:
            continue
        for i in range(segments):
            j = (i + 1) % segments
            if len(ra) == 1:
                face = [ra[0], rb[i], rb[j]]
            elif len(rb) == 1:
                face = [ra[i], ra[j], rb[0]]
            else:
                face = [ra[i], ra[j], rb[j], rb[i]]
            c = sum((v.co for v in face), Vector()) / len(face)
            b.face(face, category, smooth=True, want=(c.x - x, 0.0, c.z - z) if len(face) == 4
                   else c - Vector((x, (ya + yb) / 2, z)))
    for ring, want in ((rings[0], (0, -1, 0)), (rings[-1], (0, 1, 0))):
        if len(ring) > 1:
            b.face(ring, cap_category or category, want=want)


def ring_band(b, x, z, y0, y1, r, segments, category):
    """A thin raised band round a body of revolution (a strap, a door rim)."""
    b.cylinder((x, y0, z), (x, y1, z), r, r, segments, category, caps=(False, False))


# --- the fittings -------------------------------------------------------------------------

def narrow_bake_margin(kit, px):
    """Work around a shared-tooling bleed (as submarine_modern.narrow_bake_margin): kit.bake's
    16 px margin, applied per object, paints over the islands of parts baked earlier."""
    defaults = list(kit.bake.__defaults__)
    defaults[-1] = px
    kit.bake.__defaults__ = tuple(defaults)


def build_lo_sail(kit):
    """A faceted fairing round the base's sail (fit_sail sits at the sail's mid-chord, z = 0
    at the water): chined walls sloping in, a flat roof, a country-colored band."""
    narrow_bake_margin(kit, 2)          # the pack gap at 512 px is 2
    b = kit.Builder()

    def plan(port):
        """A CCW plan from its port half, nose to tail (x, y)."""
        return port + [(-x, y) for x, y in reversed(port[1:-1])]

    # each ring stays clear of the base's sail at its height (its fillet, its band at 0.545 to
    # 0.58 and its top at 0.62): the forward facet is placed by the sail's NACA thickness
    rings = [
        (0.07, plan([(0, -0.52), (0.100, -0.30), (0.125, -0.12), (0.125, 0.24), (0.080, 0.35), (0, 0.41)])),
        (0.20, plan([(0, -0.46), (0.088, -0.28), (0.110, -0.10), (0.110, 0.22), (0.070, 0.33), (0, 0.38)])),
        (0.575, plan([(0, -0.36), (0.058, -0.22), (0.075, -0.08), (0.075, 0.18), (0.045, 0.27), (0, 0.31)])),
        (0.605, plan([(0, -0.352), (0.056, -0.218), (0.073, -0.08), (0.073, 0.178), (0.044, 0.266),
                      (0, 0.305)])),
        (0.66, plan([(0, -0.34), (0.053, -0.215), (0.070, -0.08), (0.070, 0.175), (0.042, 0.26), (0, 0.30)])),
    ]
    loft(b, rings, ["vls", "vls", "mark", "vls"], top_category="deck")
    # a flush hatch and the bridge's cover on the roof
    b.box(-0.022, 0.022, -0.27, -0.21, 0.66, 0.664, "hatch")
    b.box(-0.03, 0.03, 0.05, 0.11, 0.66, 0.663, "dark")
    return b.finish("te_submarine_lo_sail")


def build_dry_deck(kit):
    """A dry-deck shelter on a saddle: a cylinder with a domed forward end and an outer door
    aft (fit_deck_aft, z = 0 at the top of the casing)."""
    b = kit.Builder()
    r, zc, y0, y1, seg = 0.078, 0.088, -0.30, 0.30, 16
    # saddle, down into the hull
    b.prism([(0.058, -0.26), (0.058, 0.26), (-0.058, 0.26), (-0.058, -0.26)], -0.035, zc - 0.02, "vls",
            inset=0.008, top=False)
    # hull: forward dome, cylinder, aft door
    dome = [(y0 - r * 0.75 * math.cos(a), r * math.sin(a)) for a in (0.0, math.pi / 6, math.pi / 3)]
    stations = [(y0 - r * 0.75, 0.0)] + dome[1:] + [(y0, r), (y1, r)]
    body_of_revolution(b, 0.0, zc, stations, seg, "vls")
    b.cylinder((0, y1, zc), (0, y1 + 0.012, zc), r + 0.004, r + 0.004, seg, "dark", caps=(False, False))
    b.cylinder((0, y1 + 0.012, zc), (0, y1 + 0.03, zc), r * 0.96, r * 0.55, seg, "hatch", caps=(False, True))
    # frames round the shelter and the door's hinge
    for y in (-0.12, 0.08):
        ring_band(b, 0.0, zc, y, y + 0.012, r + 0.003, seg, "deck")
    b.box(-0.025, 0.025, y1 - 0.01, y1 + 0.03, zc + r - 0.005, zc + r + 0.012, "dark")
    # access trunk and its hatch on top, forward
    b.cylinder((0, -0.20, zc + r - 0.01), (0, -0.20, zc + r + 0.010), 0.026, 0.026, 10, "vls",
               cap_category="hatch")
    return b.finish("te_submarine_dry_deck")


def build_drone_hangar(kit):
    """A low payload module: sloped faces, six launch hatches, two orange UUVs on cradles
    and a recovery A-frame over its after end (fit_deck_aft, z = 0 at the top of the casing)."""
    from mathutils import Vector
    b = kit.Builder()
    top = 0.068
    plan = [(0.085, -0.46), (0.115, -0.38), (0.115, 0.40), (0.085, 0.46), (-0.085, 0.46), (-0.115, 0.40),
            (-0.115, -0.38), (-0.085, -0.46)]
    b.prism(plan, -0.04, top, "vls", top_category="deck", inset=0.035)
    # launch hatches, two rows of three
    for x in (-0.042, 0.042):
        for y in (-0.26, -0.14, -0.02):
            b.plate(Vector((x, y, top)), (1, 0, 0), (0, 1, 0),
                    [(-0.028, -0.045), (0.028, -0.045), (0.028, 0.045), (-0.028, 0.045)], 0.004, "dark",
                    rim_category="hatch")
    # two UUVs on cradles aft
    for x in (-0.042, 0.042):
        for y in (0.12, 0.30):
            b.box(x - 0.018, x + 0.018, y - 0.012, y + 0.012, top - 0.002, top + 0.016, "dark")
        zc = top + 0.040
        body_of_revolution(b, x, zc, [(0.06, 0.0), (0.075, 0.017), (0.10, 0.025), (0.32, 0.025),
                                      (0.36, 0.014), (0.375, 0.0)], 8, "orange")
        b.beam((x, 0.355, zc), (x, 0.355, zc + 0.03), 0.010, "dark")          # tail fin
    # recovery A-frame over the after end
    z_top = top + 0.13
    for x in (-0.07, 0.07):
        b.beam((x, 0.395, top - 0.004), (x * 0.8, 0.45, z_top), 0.012, "mast")
    b.beam((-0.062, 0.45, z_top), (0.062, 0.45, z_top), 0.012, "mast")
    b.beam((0.0, 0.45, z_top), (0.0, 0.45, z_top - 0.05), 0.006, "dark")
    return b.finish("te_submarine_drone_hangar")


def build_uuv_pods(kit):
    """Two strapped-on UUV pods either side of the casing (fit_deck_fore, z = 0 at the top
    of the casing)."""
    b = kit.Builder()
    r = 0.034
    for side in (1, -1):
        x = side * 0.088
        zc = -deck_drop(x) + r * 0.80
        body_of_revolution(b, x, zc, [(-0.25, 0.0), (-0.235, r * 0.55), (-0.20, r * 0.92), (-0.16, r),
                                      (0.17, r), (0.22, r * 0.62), (0.24, 0.0)], 8, "vls")
        b.cylinder((x, -0.252, zc), (x, -0.244, zc), r * 0.3, r * 0.3, 6, "hatch")   # nose cap
        for y in (-0.10, 0.10):
            ring_band(b, x, zc, y, y + 0.014, r + 0.003, 8, "dark")
        b.beam((x, 0.21, zc + r * 0.5), (x + side * 0.02, 0.235, zc + r * 0.95), 0.008, "vls")  # fin
    return b.finish("te_submarine_uuv_pods")


def build_datalink_mast(kit):
    """A tall datalink mast with a radome on top, between the sail's other masts (fit_sail:
    the sail's top is at z = 0.62)."""
    b = kit.Builder()
    y = 0.085                       # between the multifunction mast and the electronic-support mast
    b.cylinder((0, y, 0.60), (0, y, 0.96), 0.016, 0.012, 8, "dark")
    b.box(-0.06, 0.06, y - 0.006, y + 0.006, 0.88, 0.894, "dark")              # yard
    for x in (-0.055, 0.055):
        b.cylinder((x, y, 0.894), (x, y, 0.93), 0.008, 0.006, 6, "panel")       # antenna pods
    b.cylinder((0, y, 0.96), (0, y, 0.985), 0.038, 0.038, 14, "hatch", caps=(True, False))
    b.dome((0, y, 0.985), 0.038, 0.034, 14, 3, "hatch")
    return b.finish("te_submarine_datalink_mast")


BUILDERS = {
    "te_submarine_lo_sail": build_lo_sail,
    "te_submarine_dry_deck": build_dry_deck,
    "te_submarine_drone_hangar": build_drone_hangar,
    "te_submarine_uuv_pods": build_uuv_pods,
    "te_submarine_datalink_mast": build_datalink_mast,
}
# mesh name: the "gun" locator every attachment set writes; static fittings never fire.
PARTS = {name: (0.0, 0.0, 0.0) for name in BUILDERS}
