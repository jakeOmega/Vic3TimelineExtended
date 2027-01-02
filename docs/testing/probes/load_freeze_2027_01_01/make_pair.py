#!/usr/bin/env python3
"""The small variants for the load-freeze check: the same build, with and without PR 3580's change.

    make_pair.py <build variant> <installed mod folder> <out folder> <tries>

Writes plain_1..N (a note only) and fixed_1..N (the note and the one patched file), to be loaded after the build variant
that scripts/analysis/qa_build_variant.py wrote. Each number is a new fixture key, so the harness makes its fresh save
again: that is the launch that froze."""
import json
import sys
from pathlib import Path

REL = "common/scripted_effects/sr_fleet_combat_effects.txt"
UNITS = [*range(1, 10), "bs"]


def main():
    build, installed, out, tries = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4])
    source = next(p for p in (build / REL, installed / REL) if p.is_file())   # the variant holds only what differs
    text = source.read_text(encoding="utf-8-sig")
    for do in ("add_engaged", "add_fire"):
        old = "sr_bt_each_unit = { DO = %s }" % do
        if text.count(old) != 1:
            sys.exit(f"{old}: {text.count(old)} times in {source}, expected 1 (already fixed?)")
        text = text.replace(old, " ".join("sr_bt_%s = { N = %s }" % (do, n) for n in UNITS))
    meta = json.loads((build / ".metadata/metadata.json").read_text(encoding="utf-8-sig"))
    for kind in ("plain", "fixed"):
        for i in range(1, tries + 1):
            folder = out / f"{kind}_{i}"
            (folder / ".metadata").mkdir(parents=True)   # fails if it is there: a used variant is never written over
            (folder / ".metadata/metadata.json").write_text(json.dumps({**meta, "name": f"load freeze {kind} {i}"}), encoding="utf-8")
            (folder / "common/on_actions").mkdir(parents=True)
            (folder / "common/on_actions/zz_te_load_freeze_note.txt").write_text(f"# {kind} try {i}\n", encoding="utf-8-sig")
            if kind == "fixed":
                (folder / REL).parent.mkdir(parents=True)
                (folder / REL).write_text(text, encoding="utf-8-sig")
    print("made", *sorted(p.name for p in out.iterdir()), "from", source)


main()
