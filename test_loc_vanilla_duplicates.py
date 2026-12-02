"""No mod localization key outside `replace/` may be one vanilla defines (log triage 2026-11-29).

A key the mod defines in an ordinary loc file that vanilla's loc also defines logs at every launch,

    [pdx_localize.cpp:199]: Duplicate localization key. Key 'building_banana_plantation_throughput_add' is defined
    in both 'localization/english/modifiers_l_english.yml' and 'localization/english/te_pa_generated_l_english.yml'.

and which text the player sees is left to the load order. The mod's own text for a vanilla key goes in
`localization/english/replace/`, the one folder whose keys override. The case found: a generator that names the
modifier types it registers, and one of them (banana plantations' throughput) has a name in vanilla's loc though no
vanilla definition registers its type. Fix a failure by moving the key to `replace/` when the mod means to change
vanilla's text, or by dropping it (a generator: skip a key the vanilla snapshot holds).
"""
import json
import os
import unittest
from pathlib import Path

from mod_state import iter_loc_files, iter_loc_lines

ROOT = Path(__file__).resolve().parent
VANILLA_LOC = ROOT / "vanilla_parsed" / "localization_english.json"
MOD_LOC = ROOT / "localization" / "english"


def shadowed_keys(mod_loc: Path, vanilla: dict) -> dict:
    """{key: file name} for each key of an ordinary mod loc file (not under `replace/`) that vanilla defines."""
    found = {}
    for path in iter_loc_files(str(mod_loc)):
        with open(path, encoding="utf-8-sig", errors="replace") as handle:
            text = handle.read()
        for key, _value in iter_loc_lines(text):
            if key in vanilla:
                found[key] = os.path.basename(path)
    return found


class VanillaDuplicateTest(unittest.TestCase):
    def test_no_ordinary_mod_key_is_one_vanilla_defines(self):
        vanilla = json.loads(VANILLA_LOC.read_text(encoding="utf-8"))
        self.assertGreater(len(vanilla), 100000)
        self.assertEqual(shadowed_keys(MOD_LOC, vanilla), {})

    def test_the_walk_finds_a_shadowed_key_and_skips_replace(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            loc = Path(tmp)
            (loc / "replace").mkdir()
            (loc / "a_l_english.yml").write_text('﻿l_english:\n vanilla_key:0 "Ours"\n te_key:0 "New"\n',
                                                 encoding="utf-8")
            (loc / "replace" / "b_l_english.yml").write_text('﻿l_english:\n other_vanilla_key:0 "Ours"\n',
                                                             encoding="utf-8")
            found = shadowed_keys(loc, {"vanilla_key": "Theirs", "other_vanilla_key": "Theirs"})
        self.assertEqual(found, {"vanilla_key": "a_l_english.yml"})


if __name__ == "__main__":
    os.chdir(ROOT)
    unittest.main()
