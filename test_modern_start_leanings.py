"""The 2026 start's leanings of the American states: the table holds together, and the interest groups' pull is the main mod's with
one term more. No game install needed."""

import tempfile
import unittest

import conftest  # noqa: F401  (stands in for the game's paths)
from test_modern_start_parties import MOD, REPO, load_tool, read


class ModernStartLeanings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool("build_leanings")

    def test_table_has_no_problems(self):
        self.assertEqual([], self.tool.problems())

    def test_game_files_are_up_to_date(self):
        for path, text in self.tool.outputs().items():
            self.assertEqual(path.read_text(encoding="utf-8-sig"), text, f"{path.name}: run tools/build_leanings.py")

    def test_the_pull_is_the_main_mods_with_one_term_more(self):
        ours, main = read(self.tool.WEIGHTS), (REPO / self.tool.WEIGHTS).read_text(encoding="utf-8-sig")
        for group in ("ig_petty_bourgeoisie", "ig_trade_unions"):
            self.assertEqual(1, ours.count(self.tool.term(group)))
            ours = ours.replace(self.tool.term(group), "")
        self.assertTrue(ours.endswith(main))

    def test_the_groups_it_moves_are_in_the_two_parties(self):
        rows = {row["party"]: row["groups"].split(";") for row in load_tool("build_parties").table() if row["tag"] == "USA"}
        self.assertIn("petty_bourgeoisie", rows["conservative"])
        self.assertEqual({f"ig_{group}" for group in rows["liberal"]}, {self.tool.GROUPS[n] for n in self.tool.DEMOCRATS})

    def test_a_leaning_moves_a_state_both_ways(self):
        pops = [(5, 5, 10, 10, 0, 30, 10, 30)]
        self.assertAlmostEqual(0.4, self.tool.democratic(pops, 1))
        self.assertGreater(self.tool.democratic(pops, 2), 0.6)
        self.assertLess(self.tool.democratic(pops, 0.5), 0.25)

    def test_a_fit_finds_the_leaning_and_a_save_with_it_gives_the_same(self):
        row = {"state": "UTAH", "democratic": "60", "republican": "40", "leaning": "2.00"}
        pops = [(500, 500, 1000, 1000, 0, 3000, 1000, 3000)]
        left = self.tool.fitted(row, [{"UTAH": pops}])
        self.assertAlmostEqual(0.6, self.tool.democratic(pops, left), places=3)
        led = [(500, 500, 1000, 1000, 0, 1500, 1000, 6000)]     # the same people, had the table's leaning of 2 pulled them
        self.assertAlmostEqual(left, self.tool.fitted(row, [{"UTAH": led}], leanings=True), places=2)

    def test_service_workers_are_left_out_of_a_save(self):
        head = 'pops={\n1={\n\tlocation=7\n'
        tail = '}\ncountry_manager={\n3={\n\tdefinition="USA"\n}\nstates={\n7={\n\tcountry=3\n\tregion="STATE_UTAH"\n}\n'
        for line in ("{ 5=20 7=30 }", "{ 5=20 7=30 8=4 }"):
            with tempfile.NamedTemporaryFile("w", suffix=".v3") as save:
                save.write(f"{head}\tinterest_group_support_array={line}\n{tail}")
                save.flush()
                self.assertEqual({"UTAH": [(0, 0, 0, 0, 0, 20, 0, 30)]}, self.tool.support(save.name), line)

    def test_history_sets_the_leanings(self):
        self.assertIn("te_modern_start_us_leanings = yes", read("common/history/extra_history.txt"))
        self.assertEqual(51, (MOD / self.tool.EFFECTS).read_text(encoding="utf-8-sig").count("region_state:USA ?="))


if __name__ == "__main__":
    unittest.main()
