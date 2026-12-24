#!/usr/bin/env python3
"""Write this checkout's build as a variant mod folder, to try it in a `game_qa` session without deploying it.

    .venv/bin/python scripts/analysis/qa_build_variant.py /mnt/c/vic3te-data/variants/build
    .venv/bin/python scripts/analysis/qa_build_variant.py /mnt/c/vic3te-data/variants/build \\
        --switches /mnt/c/vic3te-data/variants/switches --on te_leg_on --on te_ct_on
    python3 -m game_qa start ... --add-mod 'C:\\vic3te-data\\variants\\build' --add-mod 'C:\\vic3te-data\\variants\\switches'

The game reads one file per path, a later mod's over an earlier one's, so the variant holds only the files whose
contents differ from the installed mod's (`mod_deploy_target`, or --installed), as `deploy.sh` would ship them:
scripted effects flattened, English text only (another language keeps the installed text). A file the installed mod has
and the build does not is covered by an empty one, or the old copy would still load; --installed must therefore be the
folder the session loads. Nothing outside the folders named is written, and the installed mod is only read.

`--on NAME` (repeatable) writes a second folder, --switches, with each file that defines the scripted trigger NAME as
`always = no`, that line turned to yes. Load it after the build. The build alone is what a player would get.

An output folder must be new, empty, or one this script made, which is then replaced.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FOLDERS = ("common", "events", "gui", "localization/english", "gfx", "map_data")
MARKER = "Written by scripts/analysis/qa_build_variant.py"
BOM = b"\xef\xbb\xbf"
EMPTY = {
    ".txt": BOM + b"# Not in this build (qa_build_variant.py).\n",
    ".gui": BOM + b"# Not in this build (qa_build_variant.py).\n",
    ".yml": BOM + b"l_english:\n",
}
SWITCHES = Path("common/scripted_triggers")


class VariantError(Exception):
    """Nothing usable was written; the message says why."""


def shipped(root: Path) -> dict[str, Path]:
    """{path in the mod: file} for what a deploy ships of `root`, English text only."""
    found: dict[str, Path] = {}
    for folder in FOLDERS:
        for path in (root / folder).rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc" and path.name != ".DS_Store":
                found[path.relative_to(root).as_posix()] = path
    return found


def flattened(repo: Path, out: Path) -> dict[str, Path]:
    """The files the deploy step rewrites, staged in `out`."""
    done = subprocess.run([sys.executable, str(repo / "scripts" / "flatten_scripted_effects.py"), "--out", str(out),
                           "--list"], capture_output=True, text=True, check=True)
    return {rel: out / rel for rel in done.stdout.split("\n") if rel}


def same(a: Path, b: Path) -> bool:
    return a.stat().st_size == b.stat().st_size and a.read_bytes() == b.read_bytes()


def plan(build: dict[str, Path], installed: dict[str, Path]) -> tuple[list[str], list[str]]:
    """(the build's files the installed mod lacks or holds otherwise, the installed files the build lacks). Paths are
    compared in any letter case, as Windows does."""
    there = {rel.lower(): path for rel, path in installed.items()}
    ours = {rel.lower() for rel in build}
    changed = sorted(rel for rel, path in build.items()
                     if rel.lower() not in there or not same(path, there[rel.lower()]))
    return changed, sorted(rel for rel in installed if rel.lower() not in ours)


def switched_on(files: dict[str, Path], names: list[str]) -> dict[str, bytes]:
    """{path: the file with each trigger of `names` in it turned on}. Each is one definition reading `always = no`."""
    out: dict[str, bytes] = {}
    for name in names:
        opens = re.compile(rb"^(" + re.escape(name.encode()) + rb"\s*=\s*\{\s*always\s*=\s*)(\w+)(\s*\})", re.M)
        hits = [(rel, data, match) for rel, path in sorted(files.items())
                if Path(rel).parent == SWITCHES and rel.endswith(".txt")
                for data in [out.get(rel) or path.read_bytes()] for match in opens.finditer(data)]
        if len(hits) != 1:
            raise VariantError(f"{name}: {len(hits)} definitions that read only `always = ...`, not one")
        rel, data, match = hits[0]
        if match[2] != b"no":
            raise VariantError(f"{name} is `always = {match[2].decode()}` already ({rel})")
        out[rel] = data[:match.start(2)] + b"yes" + data[match.end(2):]
    return out


def supported() -> str:
    """The game version the mod's own metadata names."""
    meta = json.loads((REPO / ".metadata" / "metadata.json").read_text(encoding="utf-8-sig"))
    return meta.get("supported_game_version", "")


def claim(folder: Path) -> None:
    """`folder` made and empty, or VariantError for one that holds anything this script did not write."""
    meta = folder / ".metadata" / "metadata.json"
    if folder.exists() and any(folder.iterdir()):
        if not (meta.is_file() and MARKER in meta.read_text(encoding="utf-8-sig")):
            raise VariantError(f"{folder} is not empty and this script did not make it: name a new folder")
        shutil.rmtree(folder)
    folder.mkdir(parents=True, exist_ok=True)


def write(folder: Path, name: str, files: dict[str, Path | bytes]) -> None:
    claim(folder)
    meta = {"name": name, "id": "", "version": "1.0", "supported_game_version": supported(), "short_description": MARKER,
            "tags": [], "relationships": [], "game_custom_data": {"multiplayer_synchronized": True}}
    # The marker first: a run cut short can then be repeated into the same folder.
    (folder / ".metadata").mkdir()
    (folder / ".metadata" / "metadata.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    for rel, content in files.items():
        target = folder / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content if isinstance(content, bytes) else content.read_bytes())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path, help="the folder for the build's changed files")
    ap.add_argument("--installed", type=Path, help="the installed mod it loads over (default: mod_deploy_target)")
    ap.add_argument("--on", action="append", default=[], metavar="NAME", help="a scripted trigger to turn on")
    ap.add_argument("--switches", type=Path, help="the folder for the files --on changes")
    args = ap.parse_args(argv)
    if bool(args.on) != bool(args.switches):
        ap.error("--on and --switches go together")
    installed = args.installed
    if installed is None:
        sys.path.insert(0, str(REPO))
        import path_constants
        installed = Path(path_constants.mod_deploy_target)
    try:
        if not (installed / ".metadata" / "metadata.json").is_file():
            raise VariantError(f"{installed} holds no mod")
        outs = [folder.resolve() for folder in (args.out, args.switches) if folder]
        for i, folder in enumerate(outs):
            for other in (installed.resolve(), REPO, *outs[:i]):
                if folder == other or other in folder.parents or folder in other.parents:
                    raise VariantError(f"{folder} and {other} must be apart")
        with tempfile.TemporaryDirectory() as tmp:
            build = {**shipped(REPO), **flattened(REPO, Path(tmp))}
            changed, gone = plan(build, shipped(installed))
            bare = [rel for rel in gone if Path(rel).suffix not in EMPTY]
            switches = switched_on(build, args.on)
            write(args.out, "te_qa_build", {**{rel: build[rel] for rel in changed},
                                            **{rel: EMPTY[Path(rel).suffix] for rel in gone if rel not in bare}})
            if args.switches:
                write(args.switches, "te_qa_switches", dict(switches))
    except (VariantError, subprocess.CalledProcessError, OSError) as why:
        print(why, file=sys.stderr)
        return 1
    print(f"{args.out}: {len(changed)} files of the build, {len(gone) - len(bare)} emptied")
    for rel in gone:
        print(f"  {'left as installed' if rel in bare else 'emptied'}: {rel}")
    if args.switches:
        print(f"{args.switches}: {', '.join(args.on)} on, in {len(switches)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
