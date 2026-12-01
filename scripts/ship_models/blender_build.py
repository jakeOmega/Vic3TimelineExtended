"""Blender entry point: build a ship model, bake its atlas, export its .mesh files.

    blender -b --factory-startup -P blender_build.py -- <target> <work_dir> <io_pdx_mesh parent> [texture size]

target: ``weapons_modern`` (build it first: the ships bake its guns' shadows) or
``destroyer_modern``. Writes into work_dir: the .mesh files, one PNG per bake pass
(``<atlas>_{albedo,props,masks,ao}.png``) for ``bake_to_dds.py``, and a .blend to inspect.
Normally run through ``build_ship_model.py``, which also converts and installs the results.
"""

import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "models")]
ARGS = sys.argv[sys.argv.index("--") + 1:]
TARGET, WORK, PDX_PARENT = ARGS[0], ARGS[1], ARGS[2]
SIZE = int(ARGS[3]) if len(ARGS) > 3 else None
sys.path.insert(0, PDX_PARENT)

import io_pdx_mesh  # noqa: E402,F401  (registers nothing in background mode; needed for the import below)
from io_pdx_mesh.pdx_blender import blender_import_export as bie  # noqa: E402

import blender_kit as kit  # noqa: E402

# (pass, non-color data, samples): the albedo takes several samples per texel so the painted
# lines (seams, window frames) are smoothed rather than stair-stepped.
PASSES = [("albedo", False, 16), ("props", True, 1), ("masks", True, 1), ("ao", True, 96)]


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()


def bake_all(objects, stem, size, procedural=None, ao_distance=0.5):
    bpy.context.scene.world.light_settings.distance = ao_distance
    for name, data, samples in PASSES:
        img = kit.new_image(f"{stem}_{name}", size, data)
        kit.bake(objects, name, img, procedural=procedural, samples=samples)
        kit.save_png(img, os.path.join(WORK, f"{stem}_{name}.png"))
        print("BUILD baked", name)


def build_weapons(size):
    import weapons_modern as W
    objects = {}
    for i, (name, fn) in enumerate(W.BUILDERS.items()):
        obj = fn(kit)
        obj.location.x = i * 1.0  # apart, so neither shadows the other in the AO bake
        objects[name] = obj
    bpy.context.view_layer.update()
    kit.unwrap_atlas(list(objects.values()))
    bake_all(list(objects.values()), W.NAME, size, ao_distance=0.15)
    for name, obj in objects.items():
        obj.location.x = 0.0
        kit.make_exportable(obj, f"LOD_Group|LOD_0|{name}_0", W.NAME)
    bpy.context.view_layer.update()
    for name, obj in objects.items():
        muzzle = kit.locator("gun", W.PARTS[name])
        kit.export(os.path.join(WORK, name + ".mesh"), [obj], [muzzle], bie)
        bpy.data.objects.remove(muzzle)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, W.NAME + ".blend"))


def build_destroyer(size):
    import destroyer_modern as M
    hull = M.build_hull(kit)
    base = M.build_base(kit, hull)
    flag = M.build_flag(kit)
    locators = [kit.locator(n, co) for n, co in M.LOCATORS.items()]

    occluders = []
    for loc_name, part in M.MOUNTS.items():
        before = set(bpy.data.objects)
        bie.import_meshfile(os.path.join(WORK, part + ".mesh"), imp_mesh=True, imp_skel=False, imp_locs=False)
        for obj in set(bpy.data.objects) - before:
            obj.location = Vector(M.LOCATORS[loc_name])
            occluders.append(obj)
    bpy.context.view_layer.update()

    kit.unwrap_atlas([hull, base], density={hull.name: 0.6})
    bake_all([hull, base], M.NAME, size, procedural=M.procedural(kit), ao_distance=0.6)
    for obj in occluders:
        bpy.data.objects.remove(obj)

    kit.make_exportable(hull, "LOD_Group|LOD_0|ship_hull_0", M.NAME)
    kit.make_exportable(base, "LOD_Group|LOD_0|ship_base_0", M.NAME)
    flag.data.materials.append(kit.pdx_material("te_flag", "standard_flag_basic"))
    flag.data.name = "LOD_Group|LOD_0|ship_flag_0"
    # LOD 1: the base without its detail faces (rails, small fittings), which only shimmer
    # once the ship is small on screen; the flag stays.
    base1 = kit.lod_copy(base, "LOD_Group|LOD_1|ship_base_1")
    flag1 = kit.lod_copy(flag, "LOD_Group|LOD_1|ship_flag_1", drop_detail=False)
    kit.export(os.path.join(WORK, M.NAME + "_hull.mesh"), [hull], [], bie)
    kit.export(os.path.join(WORK, M.NAME + "_base.mesh"), [base, flag, base1, flag1], locators, bie,
               lodperc=M.LOD_PERCENT)
    for obj in (hull, base, flag, base1):
        print("BUILD", obj.data.name, "verts", len(obj.data.vertices), "faces", len(obj.data.polygons),
              "tris", kit.tri_count(obj))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, M.NAME + ".blend"))


os.makedirs(WORK, exist_ok=True)
clear_scene()
if TARGET == "weapons_modern":
    build_weapons(SIZE or 512)
elif TARGET == "destroyer_modern":
    build_destroyer(SIZE or 2048)
else:
    raise SystemExit(f"unknown target {TARGET}")
print("BUILD DONE", TARGET)
