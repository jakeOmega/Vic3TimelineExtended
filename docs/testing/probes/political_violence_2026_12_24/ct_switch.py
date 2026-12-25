#!/usr/bin/env python3
"""Write the variant folder that lets a setup turn Political Violence off in a running game.

    python3 docs/testing/probes/political_violence_2026_12_24/ct_switch.py BUILD_FOLDER OUT_FOLDER

No harness verb changes a game rule in an entered game, so te_ct_on also asks for a global variable (ct_off.txt sets
it, ct_on.txt removes it). BUILD_FOLDER is qa_build_variant.py's, whose metadata is copied; load OUT_FOLDER after it.
"""
import shutil
import sys
from pathlib import Path

REL = Path("common/scripted_triggers/te_ct_triggers.txt")
RULE = "\tNOT = { has_game_rule = te_political_violence_disabled }\n"
ASK = "\tNOT = { has_global_variable = te_qa_ct_off }\n"


def main(build: Path, out: Path) -> None:
    source = Path(__file__).resolve().parents[4] / REL
    text = source.read_bytes().decode("utf-8")
    if text.count(RULE) != 1:
        raise SystemExit(f"{source}: te_ct_on does not read the game rule as expected")
    if out.exists():
        raise SystemExit(f"{out} is there already: name a new folder")
    (out / REL).parent.mkdir(parents=True)
    (out / REL).write_bytes(text.replace(RULE, RULE + ASK).encode("utf-8"))
    (out / ".metadata").mkdir()
    shutil.copy(build / ".metadata/metadata.json", out / ".metadata/metadata.json")
    print(f"{out}: te_ct_on also reads te_qa_ct_off")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
