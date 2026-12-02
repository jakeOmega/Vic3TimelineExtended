#!/usr/bin/env python3
"""Build one of the mod's ship models end to end and install it under gfx/ (issue #2228).

    .venv/bin/python scripts/ship_models/build_ship_model.py <target> [--preview] [--size N]

A target is a module in scripts/ship_models/models/ with a row in TARGETS below
(blender_build.py's docstring says what a module must define). For each it: fetches
io_pdx_mesh at a pinned commit and patches it (once, into the work folder); runs Blender
headless on blender_build.py, which builds the geometry, bakes the texture atlas and
exports the .mesh files; packs the bakes into DDS with bake_to_dds.py; copies meshes and
textures into the target's folder under gfx/models/military/navy_modular/. ``--preview``
then renders the assembled ship (attachments on their locators) to PNGs in the work folder.

The .asset files and the fleet entity block are written by hand and by
scripts/generators/gen_fleet_entities.py; this script never touches them.

Needs Blender 4.2 or later: ``VIC3_BLENDER`` or ``blender_exe`` in paths.local.json, else
it looks for blender on PATH and under /mnt/*/blender*/ and Program Files. A Windows
blender.exe run from WSL works; paths are converted with wslpath. The work folder is
``VIC3_SHIP_MODEL_WORK`` or ``ship_model_work_dir`` in paths.local.json, else
``.ship_model_build/`` in the repo (gitignored).

The pipeline, its pitfalls and how to add a model: docs/guides/ship_models.md.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import importlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
NAVY = REPO / "gfx" / "models" / "military" / "navy_modular"

IO_PDX_REPO = "ross-g/io_pdx_mesh"
IO_PDX_COMMIT = "2249e35f80a1cc04ba4c2b8e4c650f36b18085db"  # master after 0.91, 2024-09-24
# Blender 5 / Python 3.13 fixes, plus a quadratic vertex lookup that made a 30k-vertex
# export take minutes. (file, old, new); each old must occur exactly once.
IO_PDX_PATCHES = [
    ("__init__.py", "from imp import reload\n", "from importlib import reload\n"),
    ("pdx_blender/blender_import_export.py",
     "    unique_verts = set()\n",
     "    unique_verts = set()\n    vert_index = {}  # vic3te patch: O(1) lookup in place of export_verts.index()\n"),
    ("pdx_blender/blender_import_export.py",
     "                    i = export_verts.index(new_vert)\n",
     "                    i = vert_index[new_vert]\n"),
    ("pdx_blender/blender_import_export.py",
     "                export_verts.append(new_vert)\n",
     "                export_verts.append(new_vert)\n"
     "                vert_index.setdefault(new_vert, len(export_verts) - 1)\n"),
    ("pdx_blender/blender_import_export.py",
     '    new_shader.shadow_method = "CLIP"\n    new_shader.blend_method = "CLIP"\n',
     '    for _attr in ("shadow_method", "blend_method"):  # vic3te patch: gone from Material in Blender 5\n'
     "        try:\n"
     '            setattr(new_shader, _attr, "CLIP")\n'
     "        except (AttributeError, TypeError):\n"
     "            pass\n"),
    ("pdx_blender/blender_import_export.py",  # the object's LOD switches, as vanilla's meshes carry
     '    object_xml = Xml.SubElement(root_xml, "object")\n',
     '    object_xml = Xml.SubElement(root_xml, "object")\n'
     '    if bpy.context.scene.get("pdx_lodperc"):  # vic3te patch: set by blender_kit.export\n'
     '        object_xml.set("lodperc", [float(x) for x in bpy.context.scene["pdx_lodperc"]])\n'),
    ("pdx_data.py",  # ... and the writer, which wrote only each shape's "lod", writes it
     "        datastring += writeObject(object_xml, current_depth)\n",
     "        datastring += writeObject(object_xml, current_depth)\n"
     '        if object_xml.get("lodperc") is not None:  # vic3te patch\n'
     '            datastring += writeProperty("lodperc", object_xml.get("lodperc"))\n'),
]

# target (module in models/): its atlas stem, its folder under NAVY, the .mesh files the
# build installs, and the attachment sets it mounts (built first when missing, for the AO
# bake). A ship's atlas is its NAME and its meshes are <NAME>_base and <NAME>_hull.
TARGETS = {
    "weapons_modern": dict(atlas="te_naval_weapons_modern", folder="te_weapons_modern",
                           meshes=["te_gun_naval_127", "te_ciws", "te_gun_naval_155", "te_laser_turret",
                                   "te_ram_launcher", "te_torpedo_tubes", "te_mass_driver", "te_missile_box"],
                           needs=[]),
    "aircraft_modern": dict(atlas="te_naval_aircraft_modern", folder="te_aircraft_modern",
                            meshes=["te_helicopter", "te_jet_fighter", "te_prop_fighter", "te_uav", "te_tiltrotor"],
                            needs=[]),
    "destroyer_modern": dict(atlas="te_destroyer_modern", folder="te_destroyer_modern",
                             meshes=["te_destroyer_modern_base", "te_destroyer_modern_hull"],
                             needs=["weapons_modern"]),
    "cruiser_modern": dict(atlas="te_cruiser_modern", folder="te_cruiser_modern",
                           meshes=["te_cruiser_modern_base", "te_cruiser_modern_hull"],
                           needs=["weapons_modern", "aircraft_modern"]),
    "capital_modern": dict(atlas="te_capital_modern", folder="te_capital_modern",
                           meshes=["te_capital_modern_base", "te_capital_modern_hull"],
                           needs=["weapons_modern", "aircraft_modern"]),
    "submarine_fittings": dict(atlas="te_submarine_fittings", folder="te_submarine_fittings",
                               meshes=["te_submarine_lo_sail", "te_submarine_dry_deck", "te_submarine_drone_hangar",
                                       "te_submarine_uuv_pods", "te_submarine_datalink_mast"], needs=[]),
    "submarine_modern": dict(atlas="te_submarine_modern", folder="te_submarine_modern",
                             meshes=["te_submarine_modern_base", "te_submarine_modern_hull"],
                             needs=["submarine_fittings"]),
    "battlecruiser_modern": dict(atlas="te_battlecruiser_modern", folder="te_battlecruiser_modern",
                                 meshes=["te_battlecruiser_modern_base", "te_battlecruiser_modern_hull"],
                                 needs=["weapons_modern", "aircraft_modern"]),
    "amphibious_modern": dict(atlas="te_amphibious_modern", folder="te_amphibious_modern",
                              meshes=["te_amphibious_modern_base", "te_amphibious_modern_hull"],
                              needs=["weapons_modern", "aircraft_modern"]),
    "carrier_modern": dict(atlas="te_carrier_modern", folder="te_carrier_modern",
                           meshes=["te_carrier_modern_base", "te_carrier_modern_hull"],
                           needs=["weapons_modern", "aircraft_modern"]),
}


def local_paths() -> dict:
    p = REPO / "paths.local.json"
    if not p.exists():  # a worktree may not carry its own copy
        main = subprocess.run(["git", "-C", str(REPO), "worktree", "list", "--porcelain"],
                              capture_output=True, text=True).stdout.split("\n")[0].removeprefix("worktree ")
        p = Path(main) / "paths.local.json"
    return json.loads(p.read_text()) if p.exists() else {}


def find_blender() -> str:
    cfg = os.environ.get("VIC3_BLENDER") or local_paths().get("blender_exe")
    if cfg:
        return cfg
    on_path = shutil.which("blender")
    if on_path:
        return on_path
    found = sorted(glob.glob("/mnt/*/blender*/**/blender.exe", recursive=True)
                   + glob.glob("/mnt/c/Program Files/Blender Foundation/*/blender.exe"))
    if found:
        return found[-1]
    sys.exit("No Blender found: set VIC3_BLENDER or blender_exe in paths.local.json")


def native(path: Path, blender: str) -> str:
    """The path as the Blender binary will see it (Windows form for a .exe under WSL)."""
    if blender.lower().endswith(".exe"):
        return subprocess.run(["wslpath", "-w", str(path)], capture_output=True, text=True,
                              check=True).stdout.strip()
    return str(path)


def work_dir() -> Path:
    cfg = os.environ.get("VIC3_SHIP_MODEL_WORK") or local_paths().get("ship_model_work_dir")
    work = Path(cfg) if cfg else REPO / ".ship_model_build"
    work.mkdir(parents=True, exist_ok=True)
    return work


def ensure_io_pdx_mesh(work: Path) -> Path:
    parent = work / "vendor"
    pkg = parent / "io_pdx_mesh"
    stamp = pkg / ".vic3te_patched"
    version = IO_PDX_COMMIT + " " + hashlib.sha256(repr(IO_PDX_PATCHES).encode()).hexdigest()[:12]
    if stamp.exists() and stamp.read_text().strip() == version:
        return parent
    if pkg.exists():
        shutil.rmtree(pkg)
    url = f"https://codeload.github.com/{IO_PDX_REPO}/tar.gz/{IO_PDX_COMMIT}"
    print("fetching", url)
    with urllib.request.urlopen(url, timeout=60) as resp:
        data = resp.read()
    pkg.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        members = []
        for m in tar.getmembers():
            parts = m.name.split("/", 1)
            if len(parts) == 2 and parts[1]:
                m.name = parts[1]
                members.append(m)
        tar.extractall(pkg, members=members, filter="data")
    for rel, old, new in IO_PDX_PATCHES:
        f = pkg / rel
        text = f.read_text(encoding="utf-8")
        if text.count(old) != 1:
            sys.exit(f"io_pdx_mesh patch no longer applies to {rel}: {old.strip()[:60]!r}")
        f.write_text(text.replace(old, new), encoding="utf-8", newline="")
    stamp.write_text(version + "\n")
    return parent


def run_blender(blender: str, script: Path, args: list[str], log: Path) -> None:
    cmd = [blender, "-b", "--factory-startup", "-P", native(script, blender), "--", *args]
    with open(log, "w", encoding="utf-8") as fh:
        proc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, timeout=1800)
    text = log.read_text(encoding="utf-8", errors="replace")
    if proc.returncode != 0 or "Traceback" in text:
        print(text[-4000:])
        sys.exit(f"Blender failed on {script.name}; full log: {log}")


def build(target: str, blender: str, work: Path, vendor: Path, size: int | None) -> None:
    spec = TARGETS[target]
    args = [target, native(work, blender), native(vendor, blender)] + ([str(size)] if size else [])
    log = work / f"{target}.log"
    run_blender(blender, HERE / "blender_build.py", args, log)
    if f"BUILD DONE {target}" not in log.read_text(encoding="utf-8", errors="replace"):
        sys.exit(f"Blender stopped before finishing {target}; see {log}")
    sys.path.insert(0, str(HERE))
    import bake_to_dds
    out = NAVY / spec["folder"]
    bake_to_dds.main(work, spec["atlas"], out)
    for mesh in spec["meshes"]:
        shutil.copyfile(work / f"{mesh}.mesh", out / f"{mesh}.mesh")
        print(f"installed {out / (mesh + '.mesh')} ({(out / (mesh + '.mesh')).stat().st_size // 1024} KB)")


def find_part(part: str) -> Path:
    """The installed .mesh of an attachment, in whichever of the mod's folders holds it."""
    hits = sorted(NAVY.glob(f"te_*/{part}.mesh"))
    if len(hits) != 1:
        sys.exit(f"expected one {part}.mesh under {NAVY}/te_*/, found {len(hits)}")
    return hits[0]


def preview(target: str, blender: str, work: Path, vendor: Path) -> None:
    """Render the assembled ship: base, hull on root, each attachment on its locator. The
    module's MOUNTS go to preview/<target>/; each entry of its optional VARIANTS
    ({variant: {locator: attachment}}, one per ship type that shares the model but mounts
    different parts) goes to preview/<target>/<variant>/."""
    sys.path.insert(0, str(HERE / "models"))
    model = importlib.import_module(target)
    if hasattr(model, "BUILDERS"):
        print("--preview renders ships only; build a ship that mounts these parts")
        return
    runs = [("", model.MOUNTS)] + list(getattr(model, "VARIANTS", {}).items())
    for variant, mounts in runs:
        render_ship(target, model, mounts, variant, blender, work, vendor)


def render_ship(target, model, mounts: dict, variant: str, blender: str, work: Path, vendor: Path) -> None:
    ship = NAVY / TARGETS[target]["folder"]
    asset = native(ship / f"{model.NAME}.asset", blender)
    parts = [
        dict(mesh=native(ship / f"{model.NAME}_base.mesh", blender), asset=asset,
             pdxmesh=f"{model.NAME}_base_mesh", base=True),
        dict(mesh=native(ship / f"{model.NAME}_hull.mesh", blender), asset=asset,
             pdxmesh=f"{model.NAME}_hull_mesh", at="root"),
    ]
    for loc, part in mounts.items():
        mesh = find_part(part)
        (part_asset,) = mesh.parent.glob("*.asset")
        parts.append(dict(mesh=native(mesh, blender), asset=native(part_asset, blender),
                          pdxmesh=f"{part}_mesh", at=loc))
    out = work / "preview" / target / variant if variant else work / "preview" / target
    stem = f"{target}_{variant}" if variant else target
    spec_path = work / f"preview_{stem}.json"
    spec_path.write_text(json.dumps(dict(out=native(out, blender), parts=parts,
                                         io_pdx_mesh_parent=native(vendor, blender)), indent=1))
    run_blender(blender, HERE / "preview.py", [native(spec_path, blender)], work / f"preview_{stem}.log")
    print("previews in", out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("target", choices=sorted(TARGETS))
    ap.add_argument("--preview", action="store_true", help="render the assembled ship afterwards")
    ap.add_argument("--size", type=int, help="atlas size in pixels (default: the target's own)")
    ap.add_argument("--no-build", action="store_true",
                    help="skip the build and render the installed files (with --preview)")
    a = ap.parse_args()
    blender = find_blender()
    work = work_dir()
    vendor = ensure_io_pdx_mesh(work)
    if not a.no_build:
        for need in TARGETS[a.target]["needs"]:
            if not all((work / f"{m}.mesh").exists() for m in TARGETS[need]["meshes"]):
                build(need, blender, work, vendor, None)
        build(a.target, blender, work, vendor, a.size)
    if a.preview:
        preview(a.target, blender, work, vendor)


if __name__ == "__main__":
    main()
