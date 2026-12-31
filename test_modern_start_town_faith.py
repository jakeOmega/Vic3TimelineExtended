"""The 2026 start's town clergy: the table holds together, and the opening keeps each state's own method. No game install needed."""

import re
import unittest
from pathlib import Path

import conftest  # noqa: F401  (stands in for the game's paths)
from test_modern_start_parties import load_tool, read

ROOT = Path(__file__).resolve().parent


class ModernStartTownFaith(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool("build_town_faith")

    def test_table_has_no_problems(self):
        self.assertEqual([], self.tool.problems())

    def test_game_file_is_up_to_date(self):
        for path, text in self.tool.outputs().items():
            self.assertEqual(path.read_text(encoding="utf-8-sig"), text, f"{path.name}: run tools/build_town_faith.py")

    def test_the_line_parts_the_states_the_self_check_reads(self):
        devout = {(row["tag"], row["state"]) for row in self.tool.devout()}
        self.assertIn(("USA", "UTAH"), devout)
        self.assertNotIn(("USA", "VERMONT"), devout)
        self.assertEqual(51, sum(row["tag"] == "USA" for row in self.tool.rows_of(self.tool.TABLE)))

    def test_states_choose_before_the_power_comes_on(self):
        """te_modern_start_power_on would put the country's own method back."""
        for path in ("common/scripted_effects/te_modern_start_nations.txt", "events/te_modern_start_nations_events.txt"):
            text = read(path)
            self.assertEqual(text.count("te_modern_start_power_on = yes"), text.count(
                "te_modern_start_town_faith = yes\n\tte_modern_start_power_on = yes".replace("\n\t", "\n" + ("\t\t" if "events" in path else "\t"))))
        self.assertIn("NOT = { var:te_modern_start_keep_off ?= flag:$PM$ }", read("common/scripted_effects/te_modern_start_effects.txt"))

    def test_clergy_are_counted_as_the_main_mod_counts_them(self):
        """The opening census comes before these towns hire. The count has to be the main mod's own."""
        ours = read("common/scripted_effects/te_modern_start_town_faith.txt")
        main = (ROOT / "common/scripted_effects/te_demog_skills_effects.txt").read_text(encoding="utf-8-sig")
        rule = re.search(r"is_pop_type = clergymen\s+is_employed = yes\s+(NOT = \{ pop_employment_building_group = \w+ \})\s+\}\s+change_local_variable = \{ name = te_sk_towncl", main)
        self.assertIn(rule[1], ours)
        self.assertLess(ours.index("name = te_sk_cw add"), ours.index("te_ig_attraction_refresh = yes"))
        self.assertIn("local_var:te_sk_cw", (ROOT / "common/scripted_effects/te_ig_attraction_effects.txt").read_text(encoding="utf-8-sig"))
        self.assertIn("te_modern_start_town_clergy = yes", read("common/on_actions/zz_te_modern_start_on_actions.txt"))


if __name__ == "__main__":
    unittest.main()
