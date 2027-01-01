"""companions/modern_start_2026: the log goes on after the first year, and the cut in the draft ends with its war."""
import re
import unittest

import conftest  # noqa: F401  (stands in for the game's paths)
from test_modern_start_2026 import MOD


def read(path):
    return path.read_text(encoding="utf-8-sig")


class ModernStartLaterYearsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = read(MOD / "common" / "scripted_effects" / "te_modern_start_later_years.txt")
        cls.pulse = read(MOD / "common" / "on_actions" / "zz_te_modern_start_later_years_on_actions.txt")
        cls.all = "\n".join(read(path) for path in (MOD / "common" / "scripted_effects").glob("*.txt"))

    def test_everything_it_calls_is_there(self):
        called = re.findall(r"^\t+(te_modern_start_\w+) = (?:yes|\{ TAG)", self.effects, flags=re.M)
        self.assertGreaterEqual(len(called), 12)
        triggers = read(MOD / "common" / "scripted_triggers" / "te_modern_start_later_years_triggers.txt")
        there = set(re.findall(r"^(\w+) = \{", self.all + "\n" + triggers, flags=re.M))
        self.assertEqual(set(), set(called) - there)

    def test_it_starts_where_the_first_year_ends(self):
        economy = read(MOD / "common" / "on_actions" / "zz_te_modern_start_economy_on_actions.txt")
        self.assertIn("game_date < 2027.1.2", economy)
        self.assertIn("game_date >= 2027.1.15", self.pulse)

    def test_the_log_changes_nothing_of_the_game(self):
        for change in ("add_modifier", "add_treasury", "add_war_war_support", "set_variable", "trigger_event", "create_"):
            self.assertNotIn(change, self.effects.split("# No scope, each month.")[0] + self.pulse)

    def test_the_draft_follows_each_war_with_its_own_share(self):
        """Held on past its five years at the size the start gave it."""
        setup = read(MOD / "common" / "scripted_effects" / "te_modern_start_forces.txt")
        given = {tag: float(share or 1) for tag, share in re.findall(
            r"c:(\w+) \?= \{\s+add_modifier = \{ name = te_modern_start_men_already_called(?: multiplier = ([\d.]+))? days = 1826 \}", setup)}
        follows = {tag: (enemy, float(share)) for tag, enemy, share in re.findall(
            r"te_modern_start_draft_follows_one = \{ TAG = (\w+) ENEMY = (\w+) SHARE = ([\d.]+) \}", self.pulse)}
        self.assertEqual(4, len(given))
        self.assertEqual(given, {tag: share for tag, (_, share) in follows.items()})
        for tag, (enemy, _) in follows.items():
            self.assertEqual(tag, follows[enemy][0])

    def test_the_front_line_is_the_first_years(self):
        lines = re.findall(r'debug_log = "TE_MODERN_START front \$TAG\$ \[[^\n]*', self.all)
        self.assertEqual(2, len(lines))
        self.assertEqual(1, len(set(lines)))


    def test_help_to_the_fronts_goes_on_where_the_first_years_stops(self):
        forces = read(MOD / "common" / "on_actions" / "zz_te_modern_start_forces_on_actions.txt")
        self.assertRegex(forces, r"limit = \{ game_date < 2028\.1\.1 \}\s+te_modern_start_fronts_resolve = yes")
        self.assertRegex(self.pulse, r"te_modern_start_fronts_go_on = \{\s+trigger = \{ game_date >= 2028\.1\.1 \}")
        pairs = r"_one = \{ TAG = (\w+) ENEMY = (\w+)", r"front_goes_on = \{ TAG = (\w+) ENEMY = (\w+)"
        self.assertEqual(*(set(re.findall(pair, self.pulse)) for pair in pairs))


    def test_influence_for_aid_follows_the_treaties(self):
        upkeep = read(MOD / "common" / "history" / "diplomacy" / "te_modern_start_aid_upkeep.txt")
        self.assertNotIn("days", upkeep)
        count = re.search(r"multiplier = (\d+)", upkeep)[1]
        self.assertIn(f"name = te_modern_start_aid_counted value = {count} }}", self.effects)
        self.assertIn(f"max = {count}\n", read(MOD / "common" / "script_values" / "te_modern_start_later_years_values.txt"))


    def test_sudans_static_front_is_held_before_it_runs_out(self):
        """730 days from January 1, 2026 end on December 31, 2027."""
        setup = read(MOD / "common" / "scripted_effects" / "te_modern_start_forces.txt")
        self.assertEqual({"SUD", "RSF"}, set(re.findall(r"c:(\w+) \?= \{ add_modifier = \{ name = te_modern_start_static_front days = 730 \}", setup)))
        self.assertEqual({"SUD", "RSF"}, set(re.findall(r"te_modern_start_static_front_follows = \{ TAG = (\w+)", self.pulse)))
        self.assertIn("game_date >= 2027.11.1", self.effects)


    def test_no_date_unties_the_euros_currencies(self):
        """Each of them ran out of its binding years long ago; the rest still bind."""
        treaties = read(MOD / "common" / "history" / "treaties" / "te_modern_start_money_treaties.txt")
        ends = {}
        for area, year, years in re.findall(r"name = te_modern_start_treaty_(\w+).*?entered_into_force_on = (\d+)\..*?years = (\d+)", treaties, flags=re.S):
            ends.setdefault(area, set()).add(int(year) + int(years))
        self.assertLess(max(ends.pop("euro_peg")), 2026)
        self.assertGreater(min(min(years) for years in ends.values()), 2026)
        self.assertEqual(23, treaties.count("te_modern_start_treaty_euro_peg"))


if __name__ == "__main__":
    unittest.main()
