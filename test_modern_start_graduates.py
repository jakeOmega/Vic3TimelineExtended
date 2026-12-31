"""The 2026 start's skills by graduates: the table holds together, and the rule runs after the census and keeps the country's mean. No game
install needed."""

import unittest
from pathlib import Path

import conftest  # noqa: F401  (stands in for the game's paths)
from test_modern_start_parties import load_tool, read

ROOT = Path(__file__).resolve().parent


class ModernStartGraduates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool("build_graduates")
        cls.rule = read("common/scripted_effects/te_modern_start_graduates.txt")

    def test_table_has_no_problems(self):
        self.assertEqual([], self.tool.problems())
        self.assertEqual(52, sum(row["tag"] == "USA" for row in self.tool.rows_of(self.tool.TABLE)))

    def test_game_file_is_up_to_date(self):
        for path, text in self.tool.outputs().items():
            self.assertEqual(path.read_text(encoding="utf-8-sig"), text, f"{path.name}: run tools/build_graduates.py")

    def test_the_states_the_self_check_reads_are_far_apart(self):
        share = {row["state"]: float(row["graduates"]) for row in self.tool.rows_of(self.tool.TABLE)}
        self.assertLess(share["WEST_VIRGINIA"], 0.6 * share["MASSACHUSETTS"])

    def test_it_runs_after_the_opening_census_and_the_census_runs_again(self):
        self.assertIn("id = te_modern_start_nations.16 days = 1", read("common/scripted_effects/te_modern_start_nations.txt"))
        self.assertIn("te_modern_start_graduates = yes", read("events/te_modern_start_nations_events.txt").split("te_modern_start_nations.16 = {")[1])
        self.assertLess(self.rule.index("remove_variable = te_dg_sk_year"), self.rule.index("id = te_demog_events.1"))

    def test_the_main_mods_census_steps_from_a_skill_it_finds(self):
        """The rule rests on it: a state with a skill and no year is counted, from that skill."""
        main = (ROOT / "common/scripted_effects/te_demog_skills_effects.txt").read_text(encoding="utf-8-sig")
        store = main.split("\nte_demog_sk_store_area = {")[1].split("\n}")[0]
        self.assertIn("limit = { has_variable = te_dg_sk_$A$ }", store)
        walk = main.split("\nte_demog_sk_walk_store = {")[1].split("\n}")[0]
        self.assertIn("NOT = { has_variable = te_dg_sk_year }", walk)
        for name in ("te_dg_sk_w", "te_dg_sk_month"):
            self.assertIn(f"name = {name} value", walk)


if __name__ == "__main__":
    unittest.main()
