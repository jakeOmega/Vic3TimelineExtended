"""The least bureaucracy an institution level costs (common/defines/extra_defines.txt; owner, 2027-01-01).

Vanilla charges at least 10 a level, the price for a million people, which put the 2026 start's smallest countries in
default. The mod charges at least 1, and its own copies of the figure have to match. The reasons and the numbers:
docs/systems/mod_systems/ai.md, "Service costs follow the population under a million".
"""

import re
import unittest
from pathlib import Path

from vanilla_parsed import vanilla_define

ROOT = Path(__file__).resolve().parent
FLOOR = "MINIMUM_INVESTMENT_COST"


def _script(path):
    return re.sub(r"#[^\n]*", "", (ROOT / path).read_text(encoding="utf-8-sig"))


class InstitutionCostFloor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        block = re.search(r"(?ms)^NPolitics\s*=\s*\{(.*?)^\}", _script("common/defines/extra_defines.txt"))[1]
        cls.floor = float(re.search(rf"(?m)^\s*{FLOOR}\s*=\s*([\d.]+)", block)[1])

    def test_the_define_lowers_vanillas(self):
        self.assertEqual(float(vanilla_define("NPolitics", FLOOR)), 10)
        self.assertEqual(self.floor, 1)
        # The rate the cost follows above the floor
        self.assertEqual(float(vanilla_define("NPolitics", "STATE_BUREAUCRACY_POP_MULTIPLE")), 100000)

    def test_the_mods_copies_match(self):
        grants = _script("common/script_values/te_pa_pv_values.txt")
        self.assertEqual(float(re.search(r"(?m)^te_pa_pv_bur_unit_min = ([\d.]+)", grants)[1]), self.floor)
        ai = re.search(r"(?ms)^te_ai_new_institution_bureaucracy = \{(.*?)^\}", _script("common/script_values/te_ai_coverage_values.txt"))[1]
        self.assertEqual(float(re.search(r"min = ([\d.]+)", ai)[1]), self.floor)


if __name__ == "__main__":
    unittest.main()
