"""Modern naval weapon attachments, one shared texture atlas (``te_naval_weapons_modern_*``).

Each part is its own .mesh with a ``gun`` locator at the muzzle (the node the fire state's
particle event names) and its barrel or launcher face along -y, as vanilla's guns are:

- ``te_gun_naval_127``: a faceted 127 mm gun (the destroyer's).
- ``te_ciws``: a close-in weapon system, a radome over a rotary cannon.
- ``te_gun_naval_155``: a stealth 155 mm gunhouse in the manner of Zumwalt's Advanced Gun System.
- ``te_laser_turret``: a directed-energy mount, a large round beam director on a yoke.
- ``te_ram_launcher``: a 21-cell Rolling Airframe Missile box on a pedestal.
- ``te_torpedo_tubes``: a triple 324 mm tube mount (it trains outboard from its locator).
- ``te_mass_driver``: a capital twin-rail electromagnetic turret, about a vanilla
  super-dreadnought turret's size.
- ``te_missile_box``: an armoured box launcher with four large canisters, elevated.

Ships place their locators by each part's footprint after SCALE, in model units (the
destroyer is about 16 m to the unit); a changed footprint moves every ship's locators.
"""

from __future__ import annotations

import math

NAME = "te_naval_weapons_modern"
# Eight parts on one atlas: the mass driver alone has more surface than the other seven. At
# 2048 every part keeps the density the 127 mm gun and the CIWS had alone at 512 (about 345 px
# a unit); 1024 would halve it. Vanilla's 34 guns share one 2048 atlas.
ATLAS_SIZE = 2048
# Drawn larger than life, as vanilla's guns are, so they read at map zoom: the owner asked
# for more distinct turrets after the first in-game look (2026-12-01).
SCALE = {"te_gun_naval_127": 1.35, "te_ciws": 1.3, "te_gun_naval_155": 1.35, "te_laser_turret": 1.3,
         "te_ram_launcher": 1.3, "te_torpedo_tubes": 1.3, "te_mass_driver": 1.3, "te_missile_box": 1.3}
# The missile box rests elevated so it reads as a launcher; it trains with fire_angle.
BOX_ELEVATION = 12.0
BOX_PIVOT = (0.0, 0.17, 0.17)
BOX_FRONT = 0.505  # canister mouths, ahead of the pivot along the box


def _box_axes():
    a = math.radians(BOX_ELEVATION)
    d = (0.0, -math.cos(a), math.sin(a))   # along the box, toward the muzzle
    up = (0.0, math.sin(a), math.cos(a))
    return d, up


def _box_point(t, h, x=0.0):
    d, up = _box_axes()
    return tuple(BOX_PIVOT[i] + d[i] * t + up[i] * h + (x if i == 0 else 0.0) for i in range(3))


_MUZZLE = {"te_gun_naval_127": (0.0, -0.56, 0.075), "te_ciws": (0.0, -0.16, 0.115),
           "te_gun_naval_155": (0.0, -0.667, 0.095), "te_laser_turret": (0.0, -0.10, 0.17),
           "te_ram_launcher": (0.0, -0.085, 0.14), "te_torpedo_tubes": (0.0, -0.145, 0.075),
           "te_mass_driver": (0.0, -1.385, 0.17), "te_missile_box": _box_point(BOX_FRONT, 0.015)}
# mesh/pdxmesh stem: muzzle locator position, after scaling
PARTS = {name: tuple(c * SCALE[name] for c in co) for name, co in _MUZZLE.items()}


def build_gun(kit):
    b = kit.Builder()
    b.cylinder((0, 0.02, -0.02), (0, 0.02, 0.015), 0.115, 0.115, 20, "wall", cap_category="roof")
    plan = [(0.07, -0.12), (0.12, -0.02), (0.12, 0.17), (-0.12, 0.17), (-0.12, -0.02), (-0.07, -0.12)]
    b.prism(plan, 0.015, 0.14, "gun", top_category="gun", inset=0.03)
    b.cylinder((0, -0.08, 0.075), (0, -0.15, 0.075), 0.026, 0.022, 12, "gun")
    b.cylinder((0, -0.15, 0.075), (0, -0.56, 0.075), 0.016, 0.012, 12, "barrel", cap_category="dark")
    b.cylinder((0, -0.535, 0.075), (0, -0.56, 0.075), 0.0145, 0.0145, 12, "dark", caps=(False, True))
    b.box(-0.07, 0.07, 0.15, 0.20, 0.015, 0.10, "gun", inset=0.01)          # loader housing at the back
    b.box(-0.05, -0.01, 0.02, 0.08, 0.126, 0.138, "door")                    # roof hatches
    b.box(0.01, 0.05, 0.02, 0.08, 0.126, 0.138, "door")
    b.cylinder((0.07, 0.10, 0.125), (0.07, 0.10, 0.165), 0.004, 0.004, 4, "dark")  # antenna
    obj = b.finish("te_gun_naval_127")
    _scale(obj, SCALE["te_gun_naval_127"])
    return obj


def build_ciws(kit):
    b = kit.Builder()
    b.cylinder((0, 0, -0.01), (0, 0, 0.05), 0.055, 0.05, 16, "wall", cap_category="roof")
    b.box(-0.035, 0.035, -0.04, 0.045, 0.05, 0.10, "gun")
    b.cylinder((0, 0.012, 0.10), (0, 0.012, 0.17), 0.038, 0.038, 16, "white", caps=(False, False))
    b.dome((0, 0.012, 0.17), 0.038, 0.03, 16, 3, "white")
    b.cylinder((0, -0.03, 0.115), (0, -0.16, 0.115), 0.014, 0.012, 10, "barrel", cap_category="dark")
    b.cylinder((0, -0.10, 0.115), (0, -0.115, 0.115), 0.018, 0.018, 10, "dark")  # barrel clamp
    b.box(0.035, 0.065, -0.03, 0.03, 0.055, 0.11, "gun")                          # ammunition drum
    b.box(-0.03, 0.03, 0.045, 0.075, 0.0, 0.09, "gun")                           # electronics cabinet
    obj = b.finish("te_ciws")
    _scale(obj, SCALE["te_ciws"])
    return obj



# --- one margin for the whole atlas ------------------------------------------------------------

def install_shared_margin():
    """Replace blender_kit.bake, inside Blender, with one that grows a single margin round
    every part's texels.

    Blender bakes the selected objects one after another into the shared image and grows each
    object's margin (16 px) over every texel that object does not own, so a part baked later
    paints its margin over the islands of parts baked before it wherever they lie within 16 px:
    the packer leaves islands only 0.004 of the atlas apart (2 px at 512, 8 px at 2048). The
    aircraft atlas came out mostly margin fill. This bake marks the empty texels with alpha 0,
    bakes with no margin, then grows the margin itself, once, from all the parts' texels. A
    workaround for the shared kit; nothing outside the attachment sets uses it."""
    try:
        import bpy
        import blender_kit as kit
    except ImportError:  # imported outside Blender (build_ship_model.py --preview)
        return
    import numpy as np
    if getattr(kit.bake, "te_shared_margin", False):
        return
    original = kit.bake

    def bake(objects, pass_name, image, procedural=None, samples=1, margin=16):
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.render.bake.margin = 0
        used = {slot.material.name[4:] for o in objects for slot in o.material_slots
                if slot.material and slot.material.name.startswith("cat_")}
        for c in used:
            kit._rewire(kit.category_material(c), pass_name, c, image, procedural)
        w, h = image.size
        image.pixels.foreach_set(np.zeros(w * h * 4, dtype=np.float32))
        bpy.ops.object.select_all(action="DESELECT")
        for o in objects:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        bpy.ops.object.bake(type="AO" if pass_name == "ao" else "EMIT", margin=0, use_clear=False)
        px = np.empty(w * h * 4, dtype=np.float32)
        image.pixels.foreach_get(px)
        px = px.reshape(h, w, 4)
        known = px[..., 3] > 0.5
        share = float(known.mean())
        print("BUILD baked texels", pass_name, round(share, 3))
        if not 0.02 < share < 0.98:  # the bake did not mark its texels: fall back to the kit's
            print("BUILD shared margin unavailable, kit bake used")
            original(objects, pass_name, image, procedural=procedural, samples=samples, margin=margin)
            return
        rgb = px[..., :3]
        for _ in range(margin):
            kp = np.pad(known, 1)
            rp = np.pad(rgb, ((1, 1), (1, 1), (0, 0)))
            acc = np.zeros_like(rgb)
            cnt = np.zeros((h, w), dtype=np.float32)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dy or dx:
                        k = kp[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
                        acc += rp[1 + dy:1 + dy + h, 1 + dx:1 + dx + w] * k[..., None]
                        cnt += k
            grow = ~known & (cnt > 0)
            rgb[grow] = acc[grow] / cnt[grow][:, None]
            known |= grow
        px[..., 3] = 1.0
        image.pixels.foreach_set(px.ravel())

    bake.te_shared_margin = True
    kit.bake = bake


install_shared_margin()


# --- helpers -------------------------------------------------------------------------------

def _v(co):
    from mathutils import Vector
    return Vector(co)


def _panel(b, centre, normal, along, w, h, category, thickness=0.002, rim=None):
    """A w x h plate standing `thickness` proud of a wall: `normal` faces out of the wall,
    `along` is the plate's width direction (projected onto the wall)."""
    n = _v(normal).normalized()
    u = _v(along)
    u = (u - n * u.dot(n)).normalized()
    v = n.cross(u)
    b.plate(centre, u, v, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)],
            thickness, category, rim_category=rim)


def _disc(b, centre, normal, along, r, segments, category, thickness=0.002, rim=None):
    """A round plate (cell mouth, lens, cover) standing proud of a face."""
    n = _v(normal).normalized()
    u = _v(along)
    u = (u - n * u.dot(n)).normalized()
    v = n.cross(u)
    ring = [(r * math.cos(2 * math.pi * i / segments), r * math.sin(2 * math.pi * i / segments))
            for i in range(segments)]
    b.plate(centre, u, v, ring, thickness, category, rim_category=rim)


def _annulus(b, centre, normal, r_in, r_out, segments, category):
    """A flat ring facing `normal` (a hood's lip, a rail's collar seen end-on)."""
    c, n = _v(centre), _v(normal).normalized()
    helper = _v((0, 0, 1)) if abs(n.z) < 0.9 else _v((1, 0, 0))
    u = n.cross(helper).normalized()
    v = n.cross(u)
    inner = [b.vert(c + (u * math.cos(2 * math.pi * i / segments) + v * math.sin(2 * math.pi * i / segments)) * r_in)
             for i in range(segments)]
    outer = [b.vert(c + (u * math.cos(2 * math.pi * i / segments) + v * math.sin(2 * math.pi * i / segments)) * r_out)
             for i in range(segments)]
    for i in range(segments):
        j = (i + 1) % segments
        b.face([inner[i], inner[j], outer[j], outer[i]], category, want=n)


def _obox(b, centre, d, up, half_len, half_w, half_h, category, front_category=None):
    """A box turned to the frame (d along, x across, up), centred on `centre`."""
    c, d, up = _v(centre), _v(d).normalized(), _v(up).normalized()
    x = _v((1, 0, 0))
    corners = {}
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                corners[i, j, k] = b.vert(c + d * (i * half_len) + x * (j * half_w) + up * (k * half_h))
    faces = [  # (axis, sign): the four corners of that face
        ((0, -1), [(-1, -1, -1), (-1, 1, -1), (-1, 1, 1), (-1, -1, 1)]),
        ((0, 1), [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)]),
        ((1, -1), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
        ((1, 1), [(-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)]),
        ((2, -1), [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)]),
        ((2, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]),
    ]
    axes = (d, x, up)
    for (axis, sign), keys in faces:
        cat_ = front_category if (axis, sign) == (0, 1) and front_category else category
        b.face([corners[k] for k in keys], cat_, want=axes[axis] * sign)


# --- the 155 mm stealth gun ------------------------------------------------------------------

def build_gun_155(kit):
    """Zumwalt's AGS: a tall faceted gunhouse whose walls slope in hard, a gun shield and a
    vertical slot on the sloped front, a long thin barrel with a bore evacuator."""
    b = kit.Builder()
    b.cylinder((0, 0.03, -0.02), (0, 0.03, 0.015), 0.165, 0.165, 24, "wall", cap_category="roof")
    plan = [(0.085, -0.20), (0.165, -0.10), (0.165, 0.18), (0.12, 0.215),
            (-0.12, 0.215), (-0.165, 0.18), (-0.165, -0.10), (-0.085, -0.20)]
    b.prism(plan, 0.015, 0.06, "gun", inset=0.01, top=False)
    upper = kit.inset_polygon(plan, 0.01)
    top = b.prism(upper, 0.06, 0.175, "gun", top_category="gun", inset=0.058)
    # the knuckle between the two slopes, a dark seam that catches the eye at map zoom
    seam = kit.inset_polygon(plan, 0.0105)
    for (x0, y0), (x1, y1) in zip(seam, seam[1:] + seam[:1]):
        b.beam((x0, y0, 0.06), (x1, y1, 0.06), 0.006, "dark")
    # vertical slot the barrel elevates in, on the sloped front face
    slope = 0.058 / 0.115
    nrm = (0.0, -1.0, slope)
    zc = 0.125
    _panel(b, (0.0, -0.19 + slope * (zc - 0.06), zc), nrm, (1, 0, 0), 0.03, 0.10, "dark")
    # gun shield, barrel, bore evacuator, muzzle
    b.box(-0.042, 0.042, -0.225, -0.15, 0.055, 0.135, "gun", inset=0.008)
    b.cylinder((0, -0.225, 0.095), (0, -0.25, 0.095), 0.028, 0.024, 14, "gun")
    b.cylinder((0, -0.25, 0.095), (0, -0.667, 0.095), 0.019, 0.0145, 14, "barrel", cap_category="dark")
    b.cylinder((0, -0.37, 0.095), (0, -0.44, 0.095), 0.0245, 0.0235, 14, "barrel")
    b.cylinder((0, -0.64, 0.095), (0, -0.667, 0.095), 0.0168, 0.0168, 14, "dark", caps=(False, True))
    # sloped side panels and roof fittings
    side_slope = 0.058 / 0.115
    for s in (1, -1):
        for y in (-0.02, 0.10):
            zp = 0.115
            xp = s * (0.155 - side_slope * (zp - 0.06))
            _panel(b, (xp, y, zp), (s, 0, side_slope), (0, 1, 0), 0.085, 0.07, "panel")
    xs = [p[0] for p in top]
    ys = [p[1] for p in top]
    z = top[0][2]
    b.box(min(xs) + 0.03, max(xs) - 0.03, max(ys) - 0.10, max(ys) - 0.02, z, z + 0.025, "gun", inset=0.006)
    b.box(-0.05, -0.012, -0.06, 0.01, z, z + 0.007, "door")
    b.box(0.012, 0.05, -0.06, 0.01, z, z + 0.007, "door")
    b.cylinder((0.06, 0.12, z + 0.025), (0.06, 0.12, z + 0.06), 0.004, 0.004, 4, "dark")  # antenna
    b.cylinder((-0.06, 0.13, z + 0.025), (-0.06, 0.13, z + 0.04), 0.012, 0.012, 10, "white")  # sensor
    obj = b.finish("te_gun_naval_155")
    _scale(obj, SCALE["te_gun_naval_155"])
    return obj


# --- the laser ---------------------------------------------------------------------------

def build_laser(kit):
    """A directed-energy mount: a drum-shaped beam director with a large round aperture,
    carried on a yoke, a tracking sensor beside it and a cooling unit behind."""
    b = kit.Builder()
    b.cylinder((0, 0, -0.02), (0, 0, 0.05), 0.095, 0.088, 20, "wall", cap_category="roof")
    b.prism(kit.octagon(0.084), 0.05, 0.09, "gun", inset=0.008)
    for s in (1, -1):  # yoke arms and trunnion caps
        x0, x1 = (0.074, 0.094) if s > 0 else (-0.094, -0.074)
        b.box(x0, x1, -0.035, 0.035, 0.085, 0.19, "gun", inset=0.004)
        b.cylinder((s * 0.094, 0, 0.17), (s * 0.104, 0, 0.17), 0.026, 0.026, 12, "dark")
    zc = 0.17
    b.cylinder((0, 0.075, zc), (0, -0.075, zc), 0.066, 0.07, 24, "gun", cap_category="gun")
    b.cylinder((0, -0.075, zc), (0, -0.098, zc), 0.072, 0.075, 24, "gun", caps=(False, False))  # hood
    _annulus(b, (0, -0.0755, zc), (0, -1, 0), 0.054, 0.072, 24, "dark")
    _disc(b, (0, -0.0755, zc), (0, -1, 0), (1, 0, 0), 0.054, 24, "glass", thickness=0.0015)
    for k in range(4):  # cooling ribs round the drum
        y = 0.055 - 0.032 * k
        b.cylinder((0, y, zc), (0, y - 0.008, zc), 0.073, 0.073, 24, "barrel", caps=(False, False))
    # tracking sensor on the starboard arm, with its window forward
    b.box(-0.128, -0.096, -0.05, 0.025, 0.15, 0.20, "gun", inset=0.003)
    _panel(b, (-0.112, -0.05, 0.176), (0, -1, 0), (1, 0, 0), 0.022, 0.03, "glass", thickness=0.0015)
    # cooling unit behind the yoke, vents on top, a conduit to the drum
    b.box(-0.055, 0.055, 0.04, 0.125, 0.09, 0.145, "gun", inset=0.005)
    for k in range(4):
        _panel(b, (0.0, 0.055 + 0.018 * k, 0.145), (0, 0, 1), (1, 0, 0), 0.08, 0.008, "dark")
    b.cylinder((0.03, 0.10, 0.145), (0.03, 0.05, 0.20), 0.008, 0.008, 6, "dark")
    b.cylinder((0.0, 0.0, zc + 0.07), (0.0, 0.0, zc + 0.10), 0.003, 0.003, 4, "dark")  # antenna
    obj = b.finish("te_laser_turret")
    _scale(obj, SCALE["te_laser_turret"])
    return obj


# --- Rolling Airframe Missile -------------------------------------------------------------

def build_ram(kit):
    """Mk 49 style: a pedestal, a yoke, and a 21-cell launcher box whose front face shows
    the cells; two sensor fairings on top."""
    b = kit.Builder()
    b.cylinder((0, 0, -0.01), (0, 0, 0.03), 0.066, 0.06, 16, "wall", cap_category="roof")
    b.cylinder((0, 0, 0.03), (0, 0, 0.082), 0.042, 0.035, 12, "gun", cap_category="gun")
    b.box(-0.076, 0.076, -0.03, 0.03, 0.075, 0.093, "gun")
    for s in (1, -1):
        x0, x1 = (0.062, 0.076) if s > 0 else (-0.076, -0.062)
        b.box(x0, x1, -0.03, 0.03, 0.093, 0.168, "gun")
        b.cylinder((s * 0.076, 0, 0.14), (s * 0.084, 0, 0.14), 0.016, 0.016, 10, "dark")
    b.box(-0.06, 0.06, -0.08, 0.07, 0.095, 0.188, "gun", inset=0.002)
    pitch_x, pitch_z = 0.0158, 0.0265
    for row in range(3):
        z = 0.141 + (row - 1) * pitch_z
        off = 0.25 * pitch_x if row == 1 else -0.25 * pitch_x  # the middle row sits half a cell over
        for col in range(7):
            x = (col - 3) * pitch_x + off
            _disc(b, (x, -0.08, z), (0, -1, 0), (1, 0, 0), 0.0068, 8, "dark", thickness=0.002)
    for s in (1, -1):  # sensor fairings
        b.cylinder((s * 0.038, -0.07, 0.188), (s * 0.038, 0.02, 0.188), 0.014, 0.012, 10, "white",
                   caps=(True, True))
    b.box(-0.03, 0.03, 0.07, 0.10, 0.11, 0.17, "gun")  # umbilical box at the back
    obj = b.finish("te_ram_launcher")
    _scale(obj, SCALE["te_ram_launcher"])
    return obj


# --- torpedo tubes -----------------------------------------------------------------------

def build_torpedo(kit):
    """A Mk 32 style triple mount: three tubes, two below and one above, in two clamp frames
    on a training pedestal; muzzle doors forward, breech doors aft."""
    b = kit.Builder()
    b.cylinder((0, 0.0, -0.01), (0, 0.0, 0.03), 0.042, 0.04, 12, "wall", cap_category="roof")
    b.box(-0.05, 0.05, -0.035, 0.045, 0.03, 0.041, "gun")
    tubes = [(0.0235, 0.063), (-0.0235, 0.063), (0.0, 0.103)]
    for x, z in tubes:
        b.cylinder((x, 0.09, z), (x, -0.13, z), 0.021, 0.021, 12, "gun", caps=(False, False))
        b.cylinder((x, -0.13, z), (x, -0.142, z), 0.0225, 0.0225, 12, "gun", cap_category="dark")
        b.cylinder((x, 0.09, z), (x, 0.106, z), 0.0235, 0.018, 12, "hatch", cap_category="dark")
    for y in (-0.085, 0.035):  # clamp frames
        b.box(-0.049, 0.049, y - 0.005, y + 0.005, 0.039, 0.127, "gun")
    b.cylinder((0.05, -0.02, 0.045), (0.05, -0.02, 0.10), 0.004, 0.004, 4, "dark")  # training handle
    obj = b.finish("te_torpedo_tubes")
    _scale(obj, SCALE["te_torpedo_tubes"])
    return obj


# --- mass driver ---------------------------------------------------------------------------

def build_mass_driver(kit):
    """A capital ship's twin-rail electromagnetic gun: a broad faceted gunhouse, two square
    rail barrels with insulating collars and a glowing bore channel, capacitor housings and
    radiator fins on the roof."""
    b = kit.Builder()
    b.cylinder((0, 0.04, -0.03), (0, 0.04, 0.03), 0.40, 0.40, 32, "wall", cap_category="roof")
    plan = [(0.26, -0.42), (0.385, -0.24), (0.385, 0.40), (0.30, 0.50),
            (-0.30, 0.50), (-0.385, 0.40), (-0.385, -0.24), (-0.26, -0.42)]
    b.prism(plan, 0.03, 0.11, "gun", inset=0.012, top=False)
    upper = kit.inset_polygon(plan, 0.012)
    top = b.prism(upper, 0.11, 0.30, "gun", top_category="gun", inset=0.075)
    seam = kit.inset_polygon(plan, 0.0125)
    for (x0, y0), (x1, y1) in zip(seam, seam[1:] + seam[:1]):
        b.beam((x0, y0, 0.11), (x1, y1, 0.11), 0.010, "dark")
    zc = 0.17
    # armoured embrasure the rails leave through
    b.box(-0.25, 0.25, -0.475, -0.33, 0.085, 0.255, "gun", inset=0.012)
    for x in (-0.13, 0.13):
        # each rail barrel: two housings with the bore's slit between them on both sides
        b.box(x - 0.05, x + 0.05, -1.385, -0.40, zc + 0.012, zc + 0.055, "gun")
        b.box(x - 0.05, x + 0.05, -1.385, -0.40, zc - 0.055, zc - 0.012, "gun")
        b.box(x - 0.038, x + 0.038, -1.38, -0.40, zc - 0.012, zc + 0.012, "glass")
        for y in (-0.62, -0.86, -1.10):  # clamps
            b.box(x - 0.057, x + 0.057, y - 0.022, y + 0.022, zc - 0.062, zc + 0.062, "barrel")
        b.box(x - 0.062, x + 0.062, -1.395, -1.35, zc - 0.067, zc + 0.067, "dark")  # muzzle frame
        _panel(b, (x, -1.395, zc), (0, -1, 0), (1, 0, 0), 0.07, 0.05, "glass", thickness=0.0015)
    # a brace tying the two rails at mid-length
    b.box(-0.09, 0.09, -0.86, -0.82, zc - 0.03, zc + 0.03, "gun")
    # roof: capacitor housings, radiator fins, a sensor dome, a rangefinder, hatches
    z = top[0][2]
    for s in (1, -1):
        x0, x1 = (0.07, 0.25) if s > 0 else (-0.25, -0.07)
        b.box(x0, x1, 0.12, 0.38, z, z + 0.06, "gun", inset=0.01)
        for k in range(6):
            x = x0 + 0.02 + k * 0.028
            b.box(x - 0.005, x + 0.005, 0.14, 0.36, z + 0.06, z + 0.095, "barrel")
    b.box(-0.05, 0.05, 0.16, 0.40, z, z + 0.035, "dark")  # cable trunk between the housings
    b.dome((0.20, -0.12, z), 0.055, 0.05, 16, 4, "white")
    b.cylinder((-0.20, -0.08, z), (-0.20, -0.08, z + 0.03), 0.03, 0.03, 12, "gun")
    b.cylinder((-0.28, -0.08, z + 0.05), (-0.12, -0.08, z + 0.05), 0.018, 0.018, 10, "gun", cap_category="glass")
    b.box(-0.21, -0.19, -0.09, -0.07, z + 0.03, z + 0.05, "gun")
    b.box(-0.06, 0.06, -0.20, -0.08, z, z + 0.008, "door")
    for s in (1, -1):  # side access doors on the sloped walls
        slope = 0.075 / 0.19
        zp = 0.20
        xp = s * (0.373 - slope * (zp - 0.11))
        for y in (-0.05, 0.20):
            _panel(b, (xp, y, zp), (s, 0, slope), (0, 1, 0), 0.10, 0.11, "panel")
    obj = b.finish("te_mass_driver")
    _scale(obj, SCALE["te_mass_driver"])
    return obj


# --- armoured box launcher -----------------------------------------------------------------

def build_missile_box(kit):
    """An armoured box launcher (the Tomahawk ABL's kind) for four large canisters: a training
    base, trunnion pillars at the rear, the box elevated BOX_ELEVATION degrees with the canister
    mouths and their covers showing at the front, an elevating ram beneath."""
    b = kit.Builder()
    d, up = _box_axes()
    b.cylinder((0, 0.06, -0.02), (0, 0.06, 0.04), 0.175, 0.17, 24, "wall", cap_category="roof")
    b.box(-0.17, 0.17, -0.15, 0.27, 0.04, 0.07, "gun", inset=0.01)
    for s in (1, -1):
        x0, x1 = (0.145, 0.175) if s > 0 else (-0.175, -0.145)
        b.box(x0, x1, 0.10, 0.25, 0.065, 0.20, "gun", inset=0.004)
    b.cylinder((-0.185, BOX_PIVOT[1], BOX_PIVOT[2]), (0.185, BOX_PIVOT[1], BOX_PIVOT[2]), 0.032, 0.032, 12, "dark")
    half_len, half_w, half_h, mid = 0.275, 0.14, 0.095, 0.195
    _obox(b, _box_point(mid, 0.015), d, up, half_len, half_w, half_h, "gun")
    for t in (0.0, 0.17, 0.34):  # armour bands round the box
        _obox(b, _box_point(t, 0.015), d, up, 0.012, half_w + 0.008, half_h + 0.008, "gun")
    front = mid + half_len
    for sx in (-1, 1):
        for sh in (-1, 1):
            c0 = _box_point(front - 0.02, 0.015 + sh * 0.047, sx * 0.068)
            c1 = _box_point(BOX_FRONT, 0.015 + sh * 0.047, sx * 0.068)
            b.cylinder(c0, c1, 0.054, 0.054, 16, "gun", cap_category="white")
            ring = tuple(c1[i] - d[i] * 0.004 for i in range(3))
            b.cylinder(ring, c1, 0.057, 0.057, 16, "dark", caps=(False, False))
    for s in (1, -1):  # access doors on the sides
        for t in (0.09, 0.26):
            c = _box_point(t, 0.015, s * (half_w + 0.0005))
            _panel(b, c, (s, 0, 0), d, 0.13, 0.11, "panel")
    rear = _box_point(mid - half_len - 0.03, 0.015)
    _obox(b, rear, d, up, 0.03, 0.10, 0.06, "gun")  # rear cable housing
    foot = (0.0, -0.08, 0.07)
    ram_top = _box_point(0.24, 0.015 - half_h)
    b.cylinder(foot, ram_top, 0.02, 0.016, 10, "barrel")
    b.cylinder(foot, (0.0, -0.08, 0.09), 0.03, 0.03, 10, "gun")
    obj = b.finish("te_missile_box")
    _scale(obj, SCALE["te_missile_box"])
    return obj


def _scale(obj, factor):
    from mathutils import Matrix
    obj.data.transform(Matrix.Scale(factor, 4))


# Build order sets each part's place in the AO bake (one unit apart along x): the mass driver
# sits between two narrow parts so nothing shadows a neighbour.
BUILDERS = {"te_gun_naval_127": build_gun, "te_ciws": build_ciws, "te_gun_naval_155": build_gun_155,
            "te_laser_turret": build_laser, "te_ram_launcher": build_ram, "te_torpedo_tubes": build_torpedo,
            "te_mass_driver": build_mass_driver, "te_missile_box": build_missile_box}
