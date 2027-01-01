"""The 2026 start's pope and concordats: the table holds together, and the main mod still has what they rest on. No game install needed."""

import re
import unittest
from pathlib import Path

import conftest  # noqa: F401  (stands in for the game's paths)
from test_modern_start_parties import load_tool, read

ROOT = Path(__file__).resolve().parent


class ModernStartChurch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool("build_concordats")
        cls.ours = read("common/scripted_effects/te_modern_start_church.txt")
        cls.popes = (ROOT / "common/scripted_effects/te_io_pope_effects.txt").read_text(encoding="utf-8-sig")

    def test_table_has_no_problems(self):
        self.assertEqual([], self.tool.problems())
        self.assertIn("ITA", {row["tag"] for row in self.tool.rows_of(self.tool.TABLE)})

    def test_game_file_is_up_to_date(self):
        for path, text in self.tool.outputs().items():
            self.assertEqual(path.read_text(encoding="utf-8-sig"), text, f"{path.name}: run tools/build_concordats.py")

    def test_the_pope_is_leo_xiv_by_the_main_mods_numbers(self):
        self.assertRegex((ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig"), r'te_io_pn_314:0 "Leo XIV"')
        self.assertIn("2 Reformer", self.popes)
        # The next Leo is the fifteenth: the main mod counts this one from 2000 on
        self.assertRegex(self.popes, r"limit = \{ year >= 2000 \}\s+set_variable = \{ name = te_io_po_f3 value = 14 \}")

    def test_every_variable_of_a_pope_is_set(self):
        """Those te_io_po_become copies from a cardinal; te_io_ca_life sets the month he dies."""
        become = re.search(r"\nte_io_po_become = \{(.*?)\n\}", self.popes, re.S)[1]
        for name in set(re.findall(r"set_variable = \{ name = (\w+)", become)) - {"te_io_ca_d"}:
            self.assertIn(f"name = {name} value", self.ours)
        self.assertIn("te_io_ca_life = yes", self.ours)

    def test_the_church_is_made_after_the_store_and_the_concordats(self):
        opening = read("common/scripted_effects/te_modern_start_organizations.txt")
        self.assertLess(opening.index("te_io_store_make = yes"), opening.index("te_modern_start_church_opening = yes"))
        self.assertLess(self.ours.index("te_modern_start_concordats = yes"), self.ours.index("te_io_ch_make = yes"))


if __name__ == "__main__":
    unittest.main()
