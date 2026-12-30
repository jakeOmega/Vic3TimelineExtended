"""Write the companion mod as the game needs it: its files, and its text in every language of the main mod.

The game shows raw keys, not English, for a key the player's language lacks, so this script writes a copy of each
English file for the ten other languages, with the main mod's own generator (scripts/generators/gen_non_english_loc.py).
A language with a translation memory in i18n/ gets its translations swapped in, and English where a line has none or its
English has changed since (i18n/README.md). Nothing it writes is committed: run it again after any change.

Usage, from anywhere in the repository:
    python3 companions/late_start_1946/tools/build_mod.py OUT          # OUT becomes the mod folder
    python3 companions/late_start_1946/tools/build_mod.py --tar FILE   # a .tar.gz holding late_start_1946/
    python3 companions/late_start_1946/tools/build_mod.py OUT --into FOLDER   # what deploy.sh runs, see below

scripts/deploy.sh ships this mod too: it writes OUT in build/ and copies that to FOLDER, beside the main mod's folder.
With --into, a FOLDER that holds something else is refused before anything is written.

An OUT that already holds this mod is brought up to date, and files that are gone from the source are removed from it.
Any other folder that isn't empty is refused.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tarfile
import tempfile

MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(os.path.dirname(MOD))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts", "generators"))
import gen_non_english_loc as loc  # noqa: E402

SHIPPED = (".metadata", "common", "events", "gui", "localization")
METADATA = os.path.join(".metadata", "metadata.json")
THUMBNAIL = "thumbnail.png"  # the main mod's, with a ribbon


class BuildError(ValueError):
    """The output folder is not one this script may write to."""


def _name(folder: str) -> str | None:
    try:
        with open(os.path.join(folder, METADATA), encoding="utf-8-sig") as fh:
            return json.load(fh)["name"]
    except (OSError, ValueError, KeyError):
        return None


def _title(folder: str) -> str | None:
    """The mod's name without its state: "(Alpha)" replaced "(test)", and a folder written before that is still ours."""
    name = _name(folder)
    return name and name.split(" (")[0]


def _files(root: str) -> list[str]:
    return [os.path.relpath(os.path.join(folder, name), root)
            for folder, _, names in os.walk(root) for name in names]


def load_overlays() -> dict:
    """This mod's translations, {language: Overlay}."""
    i18n = os.path.join(REPO_ROOT, "scripts", "i18n")
    if i18n not in sys.path:
        sys.path.insert(0, i18n)
    import translate_loc

    with translate_loc.companion(os.path.basename(MOD)):
        return loc.load_overlays()


def check_ours(out: str) -> None:
    """Refuse a folder that holds something other than this mod."""
    if os.path.isdir(out) and os.listdir(out) and _title(out) != _title(MOD):
        raise BuildError(f"{out} is not empty and holds something other than this mod")


def build(out: str) -> int:
    """Make `out` the mod folder. Returns how many files it holds."""
    check_ours(out)
    planned = set()
    for top in SHIPPED:
        for rel in _files(os.path.join(MOD, top)):
            rel = os.path.join(top, rel)
            target = os.path.join(out, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(MOD, rel), target)
            planned.add(rel)
    shutil.copy2(os.path.join(MOD, THUMBNAIL), os.path.join(out, THUMBNAIL))
    planned.add(THUMBNAIL)
    english = os.path.join(MOD, "localization", "english")
    loc.build(english_dir=english, out_dir=os.path.join(out, "localization"), overlays=load_overlays())
    for rel in loc.iter_english_files(english):
        planned.update(os.path.join("localization", loc.output_relpath(rel, language)) for language in loc.LANGUAGES)
    for rel in _files(out):
        if rel not in planned:
            os.remove(os.path.join(out, rel))
    return len(planned)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    where = parser.add_mutually_exclusive_group(required=True)
    where.add_argument("out", nargs="?", help="the mod folder to write")
    where.add_argument("--tar", metavar="FILE", help="write a .tar.gz instead")
    parser.add_argument("--into", metavar="FOLDER", help="where OUT is copied next: refuse if it isn't this mod's")
    args = parser.parse_args(argv)
    try:
        if args.into:
            check_ours(args.into)
        if args.tar:
            with tempfile.TemporaryDirectory() as folder:
                staged = os.path.join(folder, "late_start_1946")
                count = build(staged)
                with tarfile.open(args.tar, "w:gz") as archive:
                    archive.add(staged, arcname="late_start_1946")
        else:
            count = build(args.out)
    except (BuildError, loc.LocSourceError) as exc:
        print(f"build_mod: {exc}", file=sys.stderr)
        return 1
    print(f"build_mod: {count} files, English and {len(loc.LANGUAGES)} other languages -> {args.tar or args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
