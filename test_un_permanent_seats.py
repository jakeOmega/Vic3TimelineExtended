"""Who may hold a permanent seat on the UN Security Council, and in what order.

A great power comes first; a major power takes a seat no great power stands for
(owner, 2026-12-30: a world of three great powers left two seats empty for good),
and makes way only for a great power. The 1946 start seats the five of 1945
whoever founded the UN.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRIGGERS = "common/scripted_triggers/un_permanent_member_triggers.txt"
COMPANION = "companions/late_start_1946/common/"


def block(path, name):
    """The top-level block `name` of a script file, comments and layout taken out."""
    text = re.sub(r"#[^\n]*", "", (ROOT / path).read_text(encoding="utf-8-sig"))
    found = re.search(rf"^{name} = \{{.*?^\}}", text, re.M | re.S)
    assert found, f"{name} is not in {path}"
    return " ".join(found.group(0).split())


class SeatRuleTest(unittest.TestCase):
    def test_a_major_power_may_stand_for_a_seat(self):
        self.assertIn("country_rank >= rank_value:major_power", block(TRIGGERS, "un_permanent_seat_candidate"))

    def test_every_great_power_comes_before_any_major_power(self):
        value = block("common/script_values/un_ladder_values.txt", "un_seat_order_value")
        self.assertIn("value = prestige if = { limit = { country_rank >= rank_value:great_power } add = 1000000 }", value)

    def test_every_pick_uses_the_seat_order(self):
        """The monthly fill, the chamber's line, an expulsion's successor and "next in line" must agree."""
        for path, name in (("common/scripted_effects/un_seat_effects.txt", "un_seat_fill_one"),
                           ("common/scripted_effects/un_chamber_display_effects.txt", "un_chamber_council_in_line"),
                           ("events/un_vote_events.txt", "un_vote.2")):
            picks = re.findall(r"un_permanent_seat_candidate = yes(?:(?!order_by).)*order_by = (\w+)", block(path, name))
            self.assertEqual(picks[-1:], ["un_seat_order_value"], f"{name} in {path}")
        self.assertIn("un_seat_order_value > prev.un_seat_order_value", block(TRIGGERS, "un_expulsion_next_in_line"))

    def test_a_major_power_makes_way_only_for_a_great_power(self):
        lost = block(TRIGGERS, "un_permanent_member_eligibility_lost")
        self.assertIn("NOT = { country_rank >= rank_value:major_power }", lost)
        self.assertIn("un_permanent_seats_vacant <= 0 any_country = { country_rank >= rank_value:great_power "
                      "un_permanent_seat_candidate = yes }", lost)
        # One newcomer, one seat: only the overdue holder with the least prestige goes
        self.assertIn("un_permanent_member_overdue = yes prestige < prev.prestige", lost)


class LateStartSeatsTest(unittest.TestCase):
    def setUp(self):
        self.pulse = block(COMPANION + "on_actions/zz_te_late_start_on_actions.txt", "te_late_start_united_nations")

    def test_the_five_are_seated_whoever_founds_it(self):
        join = self.pulse[self.pulse.index("game_date < 1947.1.1 has_global_variable = un_founded"):]
        self.assertFalse(join.split("}")[0].count("te_late_start_un_founded"))
        for tag in ("USA", "GBR", "FRA", "RUS", "CHI"):
            self.assertIn(f"te_late_start_join_un = {{ TAG = {tag} SEAT = yes }}", join)
        self.assertEqual(join.count("SEAT = yes"), 5)

    def test_nobody_founds_it_before_america(self):
        start = block(COMPANION + "on_actions/zz_te_late_start_on_actions.txt", "te_late_start_selfcheck_start")
        self.assertIn("te_late_start_hold_un_founding = yes", start)
        hold = block(COMPANION + "scripted_effects/te_late_start_settlements.txt", "te_late_start_hold_un_founding")
        self.assertIn("un_refounding_cooldown", hold)
        # The founding control still reads it, and the founding lifts it
        self.assertIn("NOT = { has_global_variable = un_refounding_cooldown }",
                      block("common/scripted_buttons/un_buttons.txt", "un_found_button"))
        self.assertIn("remove_global_variable = un_refounding_cooldown", self.pulse)

    def test_no_seat_is_given_twice_or_past_the_fifth(self):
        join = block(COMPANION + "scripted_effects/te_late_start_settlements.txt", "te_late_start_join_un")
        self.assertIn("NOT = { is_un_permanent_member = yes } un_permanent_seats_vacant > 0", join)


if __name__ == "__main__":
    unittest.main()
