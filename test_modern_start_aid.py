"""companions/modern_start_2026: the table of aid to Ukraine is sound and its game files are up to date."""
import re
import unittest
from unittest import mock

import conftest  # noqa: F401  (stands in for the game's paths)
import test_modern_start_2026 as shared
from test_modern_start_2026 import MOD


def read(path):
    return (MOD / path).read_text(encoding="utf-8-sig")


class ModernStartAidTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with mock.patch.object(shared, "TOOLS", ("build_map", "build_aid")):
            cls.tool = shared.load_tools()["build_aid"]

    def test_table_has_no_problems_and_the_files_are_up_to_date(self):
        self.assertEqual([], self.tool.problems())
        for path, text in self.tool.outputs().items():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), "run tools/build_aid.py")

    def test_the_eus_aid_is_shared_out_whole(self):
        rows = self.tool.build_map.read_table(self.tool.AID)
        own = sum(float(r[c] or 0) * k / 2 for r in rows
                  for c, k in (("arms_2025", 1), ("arms_2026", self.tool.TEN_MONTHS), ("budget_2025", 1), ("budget_2026", 1)))
        eu = (28.8 + 20.4 + 16.274 * 1.2) / 2
        self.assertAlmostEqual(own + eu, sum(billions for _, billions, _ in self.tool.donors()), places=3)

    def test_influence_is_given_back_for_each_treaty(self):
        treaties = read("common/history/treaties/te_modern_start_treaties_aid.txt")
        count = treaties.count("create_treaty")
        self.assertEqual(count, len(self.tool.signed()))
        self.assertIn(f"multiplier = {count} ", read("common/history/diplomacy/te_modern_start_aid_upkeep.txt"))
        self.assertRegex(read("common/static_modifiers/te_modern_start_modifiers.txt"), r"te_modern_start_aid_upkeep = \{[^}]*country_influence_add = 25\s")

    def test_names_and_the_briefings_count(self):
        loc = read("localization/english/te_modern_start_aid_l_english.yml")
        for name in set(re.findall(r"name = (\w+)", read("common/history/treaties/te_modern_start_treaties_aid.txt"))) | {"te_modern_start_aid_upkeep"}:
            self.assertIn(f" {name}:", loc)
        self.assertEqual(15, len(self.tool.signed()), "Ukraine's briefing and the player guide say fifteen partners")
        self.assertIn("Fifteen partners", read("localization/english/te_modern_start_briefings_l_english.yml"))


if __name__ == "__main__":
    unittest.main()
