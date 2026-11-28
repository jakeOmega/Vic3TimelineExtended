"""The AI chooses production methods by profit (common/defines/extra_defines.txt; owner, 2026-11-28).

NAI PRODUCTION_METHOD_PRODUCED_VALUE_FACTOR and PRODUCTION_METHOD_EMPLOYMENT_CHANGE_FACTOR are 0, and
PRODUCTION_METHOD_PROFIT_FACTOR is left at vanilla's. The vanilla figures the comments and the doc quote are pinned to
the snapshot, so a vanilla patch that moves them fails here. Evidence and limits:
docs/systems/mod_systems/construction.md, "The AI chooses methods by profit".

Run: python3 -m pytest test_ai_method_choice.py -q
"""

import re
import unittest
from pathlib import Path

from vanilla_parsed import vanilla_define

ROOT = Path(__file__).resolve().parent
DEFINES = ROOT / "common/defines/extra_defines.txt"
DOC = ROOT / "docs/systems/mod_systems/construction.md"
PLAYTEST = ROOT / "docs/testing/ai-economy-playtest.md"
ZEROED = {"PRODUCTION_METHOD_PRODUCED_VALUE_FACTOR": 0.25, "PRODUCTION_METHOD_EMPLOYMENT_CHANGE_FACTOR": 2.0}


def _nai():
    code = re.sub(r"#[^\n]*", "", DEFINES.read_text(encoding="utf-8-sig"))
    start = re.search(r"(?m)^NAI = \{", code).end()
    return code[start:code.index("\n}", start)]


class MethodChoice(unittest.TestCase):
    def test_the_two_factors_are_zero_once_each(self):
        for key in ZEROED:
            with self.subTest(define=key):
                self.assertEqual([float(v) for v in re.findall(rf"\b{key} = (\S+)", _nai())], [0.0])

    def test_profit_is_left_at_vanillas(self):
        self.assertNotIn("PRODUCTION_METHOD_PROFIT_FACTOR", _nai())
        self.assertEqual(float(vanilla_define("NAI", "PRODUCTION_METHOD_PROFIT_FACTOR")), 1.0)

    def test_vanillas_figures_are_the_ones_quoted(self):
        text = DEFINES.read_text(encoding="utf-8-sig")
        for key, value in ZEROED.items():
            with self.subTest(define=key):
                self.assertEqual(float(vanilla_define("NAI", key)), value)
                self.assertRegex(text, rf"{key} = 0\t+# vanilla {value}\b")

    def test_documented(self):
        self.assertIn("**The AI chooses methods by profit**", DOC.read_text(encoding="utf-8"))
        self.assertIn("## The AI chooses methods by profit", PLAYTEST.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
