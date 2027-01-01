"""The League for Peace: the fifth cause of a league (docs/systems/mod_systems/leagues.md)."""

import re
import unittest

from test_te_io_league import EFFECTS as LEAGUE_EFFECTS, GUI, IO_EFFECTS, LOC, MODIFIERS, SGUIS, TRIGGERS as LEAGUE_TRIGGERS
from test_te_io_league import VALUES as LEAGUE_VALUES, block, code, flat

TRIGGERS = code("common/scripted_triggers/te_io_peace_triggers.txt")
VALUES = code("common/script_values/te_io_peace_values.txt")
EFFECTS = code("common/scripted_effects/te_io_peace_effects.txt")
HOOKS = code("common/on_actions/te_io_peace_on_actions.txt")
EVENTS = code("events/te_io_peace_events.txt")
RULES = code("common/scripted_rules/00_scripted_rules.txt")
WAR_SUPPORT = code("common/script_values/zz_te_war_support_injections.txt")
PARTS = ("lg5", "xlg5", "pmb", "pmh")


def figure(modifier, field):
    return float(re.search(rf"{field} = (-?[\d.]+)", block(MODIFIERS, modifier)).group(1))


class SeatTest(unittest.TestCase):
    def test_conduct_is_the_seat(self):
        for name in ("holds", "liked", "disliked"):
            self.assertIn(f"te_io_lg_{name}_5 = yes", block(LEAGUE_TRIGGERS, f"te_io_lg_{name}"))
        self.assertIn("var:te_io_pm_y <= te_io_lg_10_ago", block(TRIGGERS, "te_io_lg_holds_5"))

    def test_a_member_is_bound_by_the_rule_of_plays(self):
        self.assertIn("country_te_renounced_plays_bool = yes", block(MODIFIERS, "te_io_mod_pmb"))
        self.assertGreaterEqual(RULES.count("te_has_renounced_plays = no"), 2)

    def test_multipliers_and_calls_match_the_modifiers(self):
        for part in PARTS:
            with self.subTest(part=part):
                block(MODIFIERS, f"te_io_mod_{part}")
                self.assertIn(f"te_io_mult_{part} = {{ value = var:te_io_v_{part} }}", VALUES)
                self.assertIn(f"te_io_mod_{part}", LOC)
                self.assertIn(f"te_io_apply = {{ N = {part} }}", block(LEAGUE_EFFECTS, "te_io_lg_put"))
                self.assertIn(f"set_variable = {{ name = te_io_v_{part} value = 0 }}", block(LEAGUE_EFFECTS, "te_io_lg_zero"))

    def test_the_windows_figures_are_the_modifiers(self):
        shown = {name: float(re.search(r"multiply = ([\d.]+)$", flat(block(LEAGUE_VALUES, f"te_io_show_{name}")).rstrip(" }")).group(1))
                 for name in ("6_3", "push_3", "push_25")}
        self.assertEqual(figure("te_io_mod_lgl", "country_legitimacy_base_add"), shown["6_3"])
        self.assertEqual(figure("te_io_mod_xlg5", "country_prestige_mult"), -shown["push_3"] / 100)
        for field in ("country_war_support_casualties_mult", "state_pop_support_movement_anti_war_mult"):
            self.assertEqual(figure("te_io_mod_xlg5", field), shown["push_25"] / 100)

    def test_it_has_its_button_and_words(self):
        self.assertIn("te_io_lg_pick_cause = { C = 5 }", SGUIS)
        self.assertIn("te_io_lg_c_5_tt", GUI)
        for key in ("te_io_lg_c_5", "te_io_lg_c_5_tt", "te_io_nm_606"):
            self.assertIn(key, LOC)


class WarTest(unittest.TestCase):
    def test_who_opens_a_war_is_kept_with_no_league_about(self):
        """One founded later must know: the two hooks ask for the rule alone."""
        for hook in ("te_io_pm_month_on_action", "te_io_pm_war_begun"):
            self.assertNotIn("te_io_store", block(HOOKS, hook))

    def test_a_civil_war_and_a_bid_for_freedom_are_no_attack(self):
        attack = block(TRIGGERS, "te_io_pm_attack")
        for line in ("is_revolutionary = no", "is_secessionist = no"):
            self.assertEqual(attack.count(line), 2)
        self.assertIn("NOT = { is_subject_of = scope:te_io_pm_tt }", attack)

    def test_a_campaign_needs_a_war_its_target_opened_and_ends_with_it(self):
        self.assertIn("te_io_pm_cause = yes", block(LEAGUE_TRIGGERS, "te_io_lg_target"))
        self.assertIn("te_io_act_end = yes", block(EFFECTS, "te_io_pm_month"))
        self.assertIn("is_war_participant = ROOT.var:te_io_pm_w", WAR_SUPPORT)

    def test_warheads_are_a_cause_for_a_campaign_too(self):
        cause = block(TRIGGERS, "te_io_pm_cause")
        self.assertIn("has_variable = te_io_pm_w", cause)
        self.assertIn("nd_is_armed = yes", cause)
        # An armed country that has opened no war holds the seat, and can be a target all the same.
        target = flat(block(LEAGUE_TRIGGERS, "te_io_lg_target"))
        self.assertIn("te_io_pm_cause = yes } trigger_else = { te_io_lg_holds = no }", target)
        self.assertIn("var:te_io_ad ?= { te_io_pm_cause = no }", flat(block(EFFECTS, "te_io_pm_month")))

    def test_the_unarmed_members_strengthen_the_taboo(self):
        taboo = code("common/script_values/nuclear_taboo_values.txt")
        part = block(VALUES, "te_io_pm_taboo")
        self.assertIn("nd_is_armed = no", part)
        self.assertIn("max = nd_taboo_league_cap", part)
        self.assertIn("value = te_io_pm_taboo", block(taboo, "nd_taboo_part_league_value"))
        self.assertIn("global_var:nd_tb_league", block(taboo, "nd_taboo_target_sum"))

    def test_a_second_war_outlasts_the_first(self):
        self.assertIn("var:te_io_pm_w ?= { has_war_with = scope:te_io_pm_us }", block(EFFECTS, "te_io_pm_war_note"))
        over = flat(block(EFFECTS, "te_io_pm_wars_over"))
        self.assertLess(over.index("remove_variable = te_io_pm_w"), over.index("random_diplomatic_play = { limit = { is_war = yes"))
        self.assertIn("te_io_pm_attack = yes", over)

    def test_it_neither_closes_nor_has_a_tide(self):
        self.assertIn("te_io_is_peace = no", block(LEAGUE_TRIGGERS, "te_io_lg_can_win"))
        self.assertIn("te_io_is_peace = no", block(LEAGUE_VALUES, "te_io_lg_tide"))


class CongressTest(unittest.TestCase):
    def test_a_late_answer_changes_nothing(self):
        """An event may be answered a month after it came."""
        for effect in ("te_io_pm_come", "te_io_pm_stay_away"):
            self.assertRegex(flat(block(EFFECTS, effect)), r"^if = \{ limit = \{ te_io_pm_sits = yes \}")
        self.assertIn("te_io_pm_open_still = yes", block(EFFECTS, "te_io_pm_call"))

    def test_the_play_ends_only_when_both_come(self):
        self.assertEqual(EFFECTS.count("end_play = yes"), 1)
        come = flat(block(EFFECTS, "te_io_pm_come"))
        self.assertRegex(come, r"has_variable = te_io_pm_sa has_variable = te_io_pm_sb .*end_play = yes")

    def test_the_words_give_the_real_figures(self):
        def pct(m):
            return f"{figure(m, 'country_prestige_mult') * 100:+g}%"
        self.assertIn(pct("te_io_pm_hosted"), LOC["te_io_pm_call_tt"])
        self.assertIn(pct("te_io_pm_failed"), LOC["te_io_pm_call_tt"])
        self.assertIn(pct("te_io_pm_kept"), LOC["te_io_pm_come_tt"])
        self.assertIn(f"{figure('te_io_pm_kept', 'interest_group_ig_armed_forces_approval_add'):g}#!", LOC["te_io_pm_come_tt"])
        self.assertIn(pct("te_io_pm_refused"), LOC["te_io_pm_away_tt"])
        self.assertIn(f"{figure('te_io_pm_refused', 'interest_group_ig_intelligentsia_approval_add'):g}#!", LOC["te_io_pm_away_tt"])
        self.assertIn(f"+{figure('te_io_pm_refused', 'country_war_support_casualties_mult') * 100:g}%", LOC["te_io_pm_away_tt"])
        most = re.search(r"max = (\d+)", block(VALUES, "te_io_pm_honor")).group(1)
        self.assertIn(f"up to #positive_value {most}%", LOC["te_io_pm_line_tt"])

    def test_the_teardown_forgets_the_wars(self):
        gone = block(LEAGUE_EFFECTS, "te_io_lg_teardown")
        for name in ("te_io_pm_y", "te_io_pm_w"):
            self.assertIn(f"te_io_var_forget = {{ N = {name} }}", gone)
        self.assertIn("te_io_pm_month = yes", block(IO_EFFECTS, "te_io_org_month"))

    def test_the_first_event_waits_in_a_relay(self):
        """The play may not be readable on the day it opens, and a false trigger then would drop the event for good."""
        self.assertIn("id = te_io_peace_events.5 days = 3", block(EFFECTS, "te_io_pm_crisis"))
        self.assertNotIn("\ttrigger = {", block(EVENTS, "te_io_peace_events.5"))


if __name__ == "__main__":
    unittest.main()
