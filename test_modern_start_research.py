"""companions/modern_start_2026: the research countries have begun is sound and its game file is up to date."""
import json
import unittest
from unittest import mock

import conftest  # noqa: F401  (stands in for the game's paths)
import test_modern_start_2026 as shared
from test_modern_start_2026 import MOD


class ModernStartResearchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with mock.patch.object(shared, "TOOLS", ("build_map", "build_nations", "build_research")):
            cls.tool = shared.load_tools()["build_research"]

    def problems_with(self, **changes):
        """What the tool says once the first row is changed."""
        table = self.tool.build_map.read_table

        def changed(path):
            rows = table(path)
            return [{**rows[0], **changes}, *rows[1:]] if path == self.tool.RESEARCH else rows
        with mock.patch.object(self.tool.build_map, "read_table", changed):
            return "\n".join(self.tool.problems())

    def test_table_has_no_problems_and_the_file_is_up_to_date(self):
        self.assertEqual([], self.tool.problems())
        for path, text in self.tool.outputs().items():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), "run tools/build_research.py")

    def test_points_are_a_share_of_the_eras_cost(self):
        points = {(tag, tech): n for tag, tech, _, n in self.tool.grants()}
        self.assertEqual(320_000, points["USA", "ai_agents"])
        self.assertEqual(135_000, points["SKO", "generative_ai"])

    def test_the_check_allows_for_the_penalty_on_a_technology_ahead_of_its_time(self):
        """In the thirtieth test game it called twelve rows missing that were there: the trigger's share counts the penalty."""
        defines = json.loads((self.tool.REPO / "vanilla_parsed/defines.json").read_text(encoding="utf-8"))
        self.assertIn(f"'TECH_AHEAD_OF_TIME_PENALTY_FACTOR': '{self.tool.PENALTY}'", str(defines))
        self.assertAlmostEqual(0.4, self.tool.share_shown("USA", "ai_agents", 40))                  # lacks nothing of era 10
        self.assertAlmostEqual(0.4 / 1.5, self.tool.share_shown("CHI", "advanced_fission", 40))     # lacks two military ones
        text = self.tool.outputs()[self.tool.EFFECTS]
        self.assertIn("technology = ai_agents progress >= 0.390 ", text)
        self.assertEqual(2, text.count("technology = advanced_fission progress >= 0.257 "))         # China and Russia

    def test_a_row_the_game_would_ignore_is_refused(self):
        self.assertIn("needs generative_ai first", self.problems_with(tag="FRA", technology="ai_agents"))
        self.assertIn("opens with it", self.problems_with(tag="FRA", technology="machine_learning"))
        self.assertIn("isn't between", self.problems_with(percent="90"))
        self.assertIn("source is missing", self.problems_with(sources=""))

    def test_a_row_that_is_nearly_done_is_refused(self):
        with mock.patch.dict(self.tool.PACE, SKO=10_000):
            self.assertIn("SKO generative_ai: less than 1 year", "\n".join(self.tool.problems()))

    def test_it_runs_as_the_campaign_opens_and_is_checked_in_february(self):
        text = (MOD / "common/on_actions/zz_te_modern_start_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertEqual(1, text.count("te_modern_start_research_opening = yes"))
        self.assertEqual(1, text.count("te_modern_start_research_check = yes"))


if __name__ == "__main__":
    unittest.main()
