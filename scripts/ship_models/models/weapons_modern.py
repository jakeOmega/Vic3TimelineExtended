"""Modern naval weapon attachments: a faceted 127 mm gun and a close-in weapon system.

Each is its own .mesh with a ``gun`` locator at the muzzle (the node the fire state's
particle event names) and barrels along -y, as vanilla's guns are. Both share one small
texture atlas, ``te_naval_weapons_modern_*``, so later models can reuse them.
"""

from __future__ import annotations

NAME = "te_naval_weapons_modern"
PARTS = {
    # mesh/pdxmesh stem: muzzle locator position
    "te_gun_naval_127": (0.0, -0.56, 0.075),
    "te_ciws": (0.0, -0.16, 0.115),
}


def build_gun(kit):
    b = kit.Builder()
    b.cylinder((0, 0.02, -0.02), (0, 0.02, 0.015), 0.115, 0.115, 20, "wall", cap_category="roof")
    plan = [(0.07, -0.12), (0.12, -0.02), (0.12, 0.17), (-0.12, 0.17), (-0.12, -0.02), (-0.07, -0.12)]
    b.prism(plan, 0.015, 0.14, "gun", top_category="gun", inset=0.03)
    b.cylinder((0, -0.08, 0.075), (0, -0.15, 0.075), 0.026, 0.022, 12, "gun")
    b.cylinder((0, -0.15, 0.075), (0, -0.56, 0.075), 0.016, 0.012, 12, "barrel", cap_category="dark")
    return b.finish("te_gun_naval_127")


def build_ciws(kit):
    b = kit.Builder()
    b.cylinder((0, 0, -0.01), (0, 0, 0.05), 0.055, 0.05, 16, "wall", cap_category="roof")
    b.box(-0.035, 0.035, -0.04, 0.045, 0.05, 0.10, "gun")
    b.cylinder((0, 0.012, 0.10), (0, 0.012, 0.17), 0.038, 0.038, 16, "white", caps=(False, False))
    b.dome((0, 0.012, 0.17), 0.038, 0.03, 16, 3, "white")
    b.cylinder((0, -0.03, 0.115), (0, -0.16, 0.115), 0.014, 0.012, 10, "barrel", cap_category="dark")
    return b.finish("te_ciws")


BUILDERS = {"te_gun_naval_127": build_gun, "te_ciws": build_ciws}
