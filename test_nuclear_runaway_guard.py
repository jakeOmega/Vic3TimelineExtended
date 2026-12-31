"""The nuclear programme's runaway guards and the arsenal watch (2026-11-07).

France built some 1,200 warheads in an observer game, and nothing in the log said how. The weekly step finished a
warhead for every goal its progress held. Since 2026-12-31 a warhead comes from plutonium, one a week at most, so
progress can no longer pile up into an arsenal. Each test pins one guard: the week's one warhead, the store's limit,
the AI's arsenal cap, its funding buttons, and the TE_NUCLEAR lines that say what drove an arsenal (docs/systems/mod_systems/nuclear.md, "Runaway guards and the arsenal watch").

Run: python3 test_nuclear_runaway_guard.py
"""

import re
import unittest
from pathlib import Path

from test_nuclear_deterrence import block, read, strip_comments

ROOT = Path(__file__).resolve().parent
WEAPON_EFFECTS = ROOT / "common/scripted_effects/nuclear_weapon_effects.txt"
EXTRA_VALUES = ROOT / "common/script_values/extra_script_values.txt"
LOG_VALUES = ROOT / "common/script_values/nuclear_exchange_values.txt"
TRIGGERS = ROOT / "common/scripted_triggers/nuke_triggers.txt"
BUTTONS = ROOT / "common/scripted_buttons/nuclear_program_buttons.txt"
PLUTONIUM_EFFECTS = ROOT / "common/scripted_effects/nuclear_plutonium_effects.txt"
PLUTONIUM_TRIGGERS = ROOT / "common/scripted_triggers/nuclear_plutonium_triggers.txt"
CUSTODY = ROOT / "common/scripted_effects/nuclear_custody_effects.txt"
JE = ROOT / "common/journal_entries/je_nuclear_program.txt"


class TestWeeklyStep(unittest.TestCase):
    def setUp(self):
        self.step = block(strip_comments(read(WEAPON_EFFECTS)), "nuclear_program_weekly_progress")

    def test_the_programme_makes_no_warheads_in_a_loop(self):
        self.assertNotIn("while = {", self.step)
        self.assertEqual(" ".join(self.step.split()).count("name = nuclear_weapon_stockpile add = 1"), 1)

    def test_progress_never_passes_the_goal(self):
        flat = " ".join(self.step.split())
        self.assertIn("limit = { var:nuclear_weapon_program_progress > nuclear_weapon_program_goal_value } "
                      "set_variable = { name = nuclear_weapon_program_progress value = nuclear_weapon_program_goal_value }", flat)

    def test_one_warhead_a_week_from_the_store(self):
        weekly = block(strip_comments(read(PLUTONIUM_EFFECTS)), "nd_pu_weekly")
        self.assertNotIn("while = {", weekly)
        self.assertEqual(weekly.count("change_variable = { name = nuclear_weapon_stockpile add = 1 }"), 1)
        # The limit on the store comes first, so what is left over can't become a burst.
        self.assertLess(weekly.index("set_variable = { name = nd_plutonium value = nd_pu_store_cap }"),
                        weekly.index("change_variable = { name = nuclear_weapon_stockpile add = 1 }"))

    def test_a_held_ai_is_logged_and_builds_nothing(self):
        self.assertIn("limit = { nuclear_program_ai_at_stockpile_cap = yes }", self.step)
        self.assertIn("type=ai_stockpile_cap", self.step)
        self.assertIn("remove_variable = nd_ai_cap_held", self.step)
        self.assertIn("nuclear_program_ai_at_stockpile_cap = no",
                      block(strip_comments(read(PLUTONIUM_TRIGGERS)), "nd_pu_builds_warheads"))


class TestAiCap(unittest.TestCase):
    def test_cap_is_twice_the_wish(self):
        body = block(strip_comments(read(EXTRA_VALUES)), "nuclear_ai_stockpile_cap")
        self.assertIn("value = nuclear_ai_peacetime_stockpile", body)
        self.assertIn("multiply = 2", body)
        # An arms race may ask for more (test_plutonium_works.py).
        self.assertGreater(body.index("min = nuclear_ai_arms_race_wish"), body.index("multiply = 2"))

    def test_the_trigger_holds_only_an_ai(self):
        body = block(strip_comments(read(TRIGGERS)), "nuclear_program_ai_at_stockpile_cap")
        self.assertIn("is_ai = yes", body)
        self.assertIn("has_variable = nuclear_weapon_stockpile", body)
        self.assertIn("var:nuclear_weapon_stockpile >= nuclear_ai_stockpile_cap", body)


class TestFirstBombUrgency(unittest.TestCase):
    """Until its first bomb an AI funds what the threat calls for (owner 2026-12-31)."""

    def test_the_buttons_hold_the_funding_at_the_urgency(self):
        text = strip_comments(read(BUTTONS))
        up = block(block(text, "increase_funding_nuclear_program"), "ai_chance")
        at = up.index("limit = { nuclear_program_ai_funded = yes }")
        self.assertIn("multiply = 0", up[at:])
        self.assertGreater(at, up.rindex("add ="))
        down = block(block(text, "decrease_funding_nuclear_program"), "ai_chance")
        at = down.index("limit = { nuclear_program_ai_overfunded = yes }")
        self.assertIn("value = 100", down[at:])
        self.assertGreater(at, down.rindex("add ="))

    def test_a_friend_with_the_bomb_means_one_step(self):
        value = " ".join(block(strip_comments(read(ROOT / "common/script_values/extra_script_values.txt")),
                               "nuclear_ai_first_bomb_funding").split())
        order = [value.index(part) for part in (
            "value = 1000", "nuclear_program_another_has_bomb = yes } value = 1 ",
            "nuclear_program_friend_has_bomb = no nd_has_plausible_attacker = yes } value = 2",
            "nuclear_program_faces_armed_enemy = yes } value = 3")]
        self.assertEqual(order, sorted(order))


class TestArsenalWatch(unittest.TestCase):
    def test_the_watch_runs_weekly_before_the_ledger(self):
        je = strip_comments(read(JE))
        self.assertLess(je.index("set_variable = { name = nd_log_next_milestone value = 50 }"), je.index("nd_ledger_refresh = yes"))
        self.assertGreater(je.index("set_variable = { name = nd_log_next_milestone value = 50 }"), je.index("nuclear_program_weekly_progress = yes"))

    def test_the_watch_logs_and_doubles(self):
        je = strip_comments(read(JE))
        at = je.index("set_variable = { name = nd_log_next_milestone value = 50 }")
        body = block(je[je.rindex("if = {", 0, je.rindex("limit = { has_variable = nuclear_weapon_stockpile }", 0, at)):], "if")
        self.assertIn("type=arsenal_milestone", body)
        self.assertIn("change_variable = { name = nd_log_next_milestone multiply = 2 }", body)
        self.assertIn("custody_total=[THIS.ScriptValue('nd_log_custody_total_value')|0]", body)

    def test_every_log_value_exists(self):
        values = strip_comments(read(LOG_VALUES)) + strip_comments(read(EXTRA_VALUES))
        effects = strip_comments(read(WEAPON_EFFECTS)) + strip_comments(read(CUSTODY)) + strip_comments(read(JE))
        names = set(re.findall(r"ScriptValue\('(nd_log_\w+|nuclear_ai_\w+)'\)", effects))
        self.assertIn("nd_log_innovation", names)
        for name in names:
            with self.subTest(value=name):
                self.assertRegex(values, rf"(?m)^{name} = ")

    def test_custody_counts_every_arrival(self):
        custody = strip_comments(read(CUSTODY))
        self.assertEqual(custody.count("change_variable = { name = nd_log_custody_total add ="), 2)
        self.assertEqual(custody.count("set_variable = { name = nd_log_custody_total value = 0 }"), 2)
        self.assertIn("warheads=[SCOPE.ScriptValue('nd_log_custody_moving')|0]", custody)


if __name__ == "__main__":
    unittest.main()
