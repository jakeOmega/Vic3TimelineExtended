"""Render a ship assembled from Paradox .mesh parts, the way a fleet_entities block assembles it.

blender -b --factory-startup -P preview.py -- <spec.json>

Written by build_ship_model.py --preview, which also writes the spec:
spec = {
  "out": "<dir>",                       # PNGs land here
  "io_pdx_mesh_parent": "<dir>",        # the folder holding the io_pdx_mesh package
  "tint": [r, g, b],                    # stand-in country color for the color mask (optional)
  "parts": [
    {"mesh": "<.mesh>", "asset": "<.asset>", "pdxmesh": "<pdxmesh name>", "base": true},
    {"mesh": ..., "asset": ..., "pdxmesh": ..., "at": "<locator on the base>"}
  ],
  "views": ["side", "top", "three_quarter", "bow", "close"]   # optional
}
Only LOD 0 is kept; flag and rope sub-meshes are dropped (they need the CoA and alpha shaders).
"""
import json
import math
import os
import re
import sys

import bpy
from mathutils import Vector

spec = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
sys.path.insert(0, spec["io_pdx_mesh_parent"])
import io_pdx_mesh  # noqa: E402,F401
from io_pdx_mesh.pdx_blender import blender_import_export as bie  # noqa: E402

OUT = spec["out"]
os.makedirs(OUT, exist_ok=True)
TINT = spec.get("tint", [0.55, 0.12, 0.10])


def block_after(text, start):
    """Return the text of the {...} block whose opening brace is at or after `start`."""
    i = text.index("{", start)
    depth = 0
    for j in range(i, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i + 1:j]
    raise ValueError("unbalanced braces")


def asset_textures(asset_path, pdxmesh_name):
    """meshsettings name -> {diffuse, normal, properties, colormask} for one pdxmesh block."""
    text = open(asset_path, encoding="utf-8-sig").read()
    text = re.sub(r"#[^\n]*", "", text)
    for m in re.finditer(r"pdxmesh\s*=\s*\{", text):
        body = block_after(text, m.start())
        if re.search(r'name\s*=\s*"%s"' % re.escape(pdxmesh_name), body.split("meshsettings")[0]):
            out = {}
            for ms in re.finditer(r"meshsettings\s*=\s*\{", body):
                msb = block_after(body, ms.start())
                name = re.search(r'name\s*=\s*"([^"]+)"', msb).group(1)
                tex = {}
                for key, slot in (("texture_diffuse", "diffuse"), ("texture_normal", "normal"),
                                  ("texture_specular", "properties")):
                    mm = re.search(r'%s\s*=\s*"([^"]+)"' % key, msb)
                    if mm:
                        tex[slot] = mm.group(1)
                cm = re.search(r'texture\s*=\s*\{\s*file\s*=\s*"([^"]+)"\s*index\s*=\s*6', msb)
                if cm:
                    tex["colormask"] = cm.group(1)
                out[name] = tex
            return out
    raise KeyError(f"{pdxmesh_name} not in {asset_path}")


def load_image(path, data=False):
    if not os.path.isfile(path):
        print("PREVIEW missing texture", path)
        return None
    img = bpy.data.images.load(path, check_existing=True)
    if data:
        img.colorspace_settings.is_data = True
    return img


def make_material(name, tex, folder):
    mat = bpy.data.materials.new(name)
    try:
        mat.use_nodes = True
    except Exception:
        pass
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    diffuse = load_image(os.path.join(folder, tex["diffuse"])) if "diffuse" in tex else None
    if diffuse is None:
        bsdf.inputs["Base Color"].default_value = (0.5, 0.5, 0.5, 1)
        return mat
    dn = nt.nodes.new("ShaderNodeTexImage")
    dn.image = diffuse
    color_out = dn.outputs["Color"]
    if "colormask" in tex:
        cimg = load_image(os.path.join(folder, tex["colormask"]), data=True)
        if cimg is not None:
            cn = nt.nodes.new("ShaderNodeTexImage")
            cn.image = cimg
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(cn.outputs["Color"], sep.inputs["Color"])
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            nt.links.new(sep.outputs["Red"], mix.inputs["Factor"])
            nt.links.new(color_out, mix.inputs["A"])
            mix.inputs["B"].default_value = (*TINT, 1.0)
            color_out = mix.outputs["Result"]
    nt.links.new(color_out, bsdf.inputs["Base Color"])
    if "properties" in tex:
        pimg = load_image(os.path.join(folder, tex["properties"]), data=True)
        if pimg is not None:
            pn = nt.nodes.new("ShaderNodeTexImage")
            pn.image = pimg
            nt.links.new(pn.outputs["Alpha"], bsdf.inputs["Roughness"])
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(pn.outputs["Color"], sep.inputs["Color"])
            nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    return mat


# empty the factory scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()

base_locators = {}
for part in spec["parts"]:
    before = set(bpy.data.objects)
    bie.import_meshfile(part["mesh"], imp_mesh=True, imp_skel=False, imp_locs=True, join_materials=True)
    new = [o for o in bpy.data.objects if o not in before]
    textures = asset_textures(part["asset"], part["pdxmesh"])
    folder = os.path.dirname(part["asset"])
    holder = bpy.data.objects.new("part_" + part["pdxmesh"], None)
    bpy.context.scene.collection.objects.link(holder)
    for o in new:
        if o.type != "MESH":
            if part.get("base"):
                base_locators[o.name] = o
            else:
                bpy.data.objects.remove(o)
            continue
        dn = o.data.name
        keep = ("LOD_0" in dn or "LOD_" not in dn) and "flag" not in dn and "ropes" not in dn
        if not keep:
            bpy.data.objects.remove(o)
            continue
        # asset names use "LOD_Group|LOD_0|x"; the importer flattened "|" to "_"
        match = None
        def norm(n):
            return re.sub(r"\.\d{3}$", "", n.replace("|", "_"))
        for ms_name, tex in textures.items():
            if norm(ms_name) == norm(dn):
                match = tex
        if match is None:
            print("PREVIEW no meshsettings for", dn, "in", list(textures))
            match = {}
        o.data.materials.clear()
        o.data.materials.append(make_material("prev_" + dn, match, folder))
        o.parent = holder
    at = part.get("at")
    if at:
        loc = base_locators.get(at)
        if loc is None:
            print("PREVIEW missing locator", at)
        else:
            holder.matrix_world = loc.matrix_world.copy()
            if part.get("yaw"):
                holder.rotation_euler.z += math.radians(part["yaw"])

for name in sorted(base_locators):
    print("PREVIEW locator", name, tuple(round(v, 3) for v in base_locators[name].matrix_world.translation))

# bounds of every mesh, for camera framing
pts = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centre = (lo + hi) / 2
length = hi.y - lo.y
print("PREVIEW bounds", tuple(round(v, 3) for v in lo), tuple(round(v, 3) for v in hi))

scene = bpy.context.scene
for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        continue
print("PREVIEW engine", scene.render.engine)
try:
    scene.eevee.taa_render_samples = 32
except AttributeError:
    pass
scene.view_settings.view_transform = "Standard"

world = bpy.data.worlds.new("prev_world")
scene.world = world
try:
    world.use_nodes = True
except Exception:
    pass
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.62, 0.70, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(140))
scene.collection.objects.link(sun)

# a sea plane at the hull's waterline (y = 0 in game space)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0.0))
sea = bpy.context.active_object
sea_mat = bpy.data.materials.new("sea")
sea_mat.diffuse_color = (0.10, 0.22, 0.30, 1)
try:
    sea_mat.use_nodes = True
    sea_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.17, 0.24, 1)
    sea_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
except Exception:
    pass
sea.data.materials.append(sea_mat)
if not spec.get("sea", True):
    bpy.data.objects.remove(sea)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


VIEWS = {
    # name: (location, target, ortho scale or None, resolution)
    "side": ((25, centre.y, centre.z), centre, length * 1.08, (1800, 640)),
    "top": ((centre.x, centre.y, 25), centre, length * 1.08, (1800, 520)),
    "three_quarter": ((length * 0.75, -length * 0.85, length * 0.55), centre, None, (1600, 1000)),
    "stern_quarter": ((-length * 0.75, length * 0.85, length * 0.5), centre, None, (1600, 1000)),
    "bow": ((1.6, centre.y - length * 0.55, 1.4), (0.0, centre.y - length * 0.36, 0.45), None, (1600, 1000)),
    "close": ((length * 0.33, -length * 0.25, length * 0.30), (centre.x, centre.y - length * 0.05, centre.z * 0.8), None, (1600, 1000)),
}
for name in spec.get("views", list(VIEWS)):
    loc, target, ortho, res = VIEWS[name]
    cam.location = Vector(loc)
    if name == "top":
        cam.rotation_euler = (0, 0, math.radians(90))
    else:
        look_at(cam, target)
    if ortho:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho
    else:
        cam.data.type = "PERSP"
        cam.data.lens = 50
    cam.data.clip_end = 200
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW wrote", scene.render.filepath)
