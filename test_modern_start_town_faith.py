"""The 2026 start's town clergy: the table holds together, and the opening keeps each state's own method. No game install needed."""

import unittest

import conftest  # noqa: F401  (stands in for the game's paths)
from test_modern_start_parties import load_tool, read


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


if __name__ == "__main__":
    unittest.main()
