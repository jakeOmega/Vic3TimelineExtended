"""The AI's wanted army size: vanilla's whole script value, then the mod's cap.

common/script_values/zz_te_ai_army_size.txt restates vanilla's
wanted_army_size_script_value and caps it at a Forced Disarmament limit. When an
INJECT held the cap alone, AI countries let their armies go (2026-12-23), so the
copy has to be a bare definition that sorts after vanilla's file, and has to be
vanilla's in full.

Vanilla is read from the committed vanilla_parsed/ snapshot. After a vanilla
patch changes the value, restate the new one from the game's
common/script_values/ai_script_values.txt, keeping the cap last.

Run: python3 -m unittest test_ai_army_size -v
"""

import json
import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
SCRIPT_VALUES = ROOT / "common/script_values"
OURS = SCRIPT_VALUES / "zz_te_ai_army_size.txt"
NAME = "wanted_army_size_script_value"
FLOOR = ["=", {
    "limit": ["=", {"has_variable": ["=", "te_ai_army_floor"]}],
    "min": ["=", "var:te_ai_army_floor"],
}]
CEILING = ["=", {
    "limit": ["=", {"has_variable": ["=", "te_ai_army_ceiling"]}],
    "max": ["=", "var:te_ai_army_ceiling"],
}]
CAP = ["=", {
    "limit": ["=", {"has_variable": ["=", "te_ta_army_limit"]}],
    "max": ["=", "var:te_ta_army_limit"],
}]


def ours():
    parser = ParadoxFileParser()
    parser.parse_file(str(OURS), apply_directives=False)
    return json.loads(json.dumps(parser.data))


class AiArmySizeTest(unittest.TestCase):
    def test_the_copy_is_vanillas_with_the_floor_the_ceiling_and_the_cap_added(self):
        value = ours()[NAME]
        self.assertEqual(value[1]["if"].pop(), CAP, "the cap is the last `if`")
        self.assertEqual(value[1]["if"].pop(), CEILING, "a script's own ceiling comes before it")
        self.assertEqual(value[1]["if"].pop(), FLOOR, "and a script's own floor before that")
        vanilla = json.loads((ROOT / "vanilla_parsed/common/script_values.json").read_text(encoding="utf-8"))
        self.assertEqual(value, vanilla[NAME], "vanilla's value changed: restate it")

    def test_the_cap_is_the_last_step(self):
        text = re.sub(r"\s+", " ", OURS.read_text(encoding="utf-8-sig"))
        self.assertTrue(text.rstrip().endswith(
            "if = { limit = { has_variable = te_ta_army_limit } max = var:te_ta_army_limit } }"))

    def test_the_copy_is_read_after_vanillas(self):
        files = json.loads((ROOT / "vanilla_parsed/common_files.json").read_text(encoding="utf-8"))
        self.assertIn("ai_script_values.txt", json.dumps(files))
        self.assertGreater(OURS.name, "ai_script_values.txt")

    def test_nothing_else_defines_or_injects_it(self):
        holders = [p.name for p in SCRIPT_VALUES.glob("*.txt")
                   if re.search(rf"^(?:\w+:)?{NAME}\s*=", p.read_text(encoding="utf-8-sig"), re.M)]
        self.assertEqual(holders, [OURS.name])


if __name__ == "__main__":
    unittest.main()
