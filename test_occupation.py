"""Occupation of defeated countries (docs/systems/mod_systems/occupation.md).

Holds the parts a mistake would hide: the switch and every way in, a record that goes whole, one refresh site for the
modifiers, vanilla's war goal restated without a change, the text's figures against the script's, and the pace of Rooted.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VANILLA_GOAL = ROOT.parent / "vic3/game/common/war_goal_types/20_regime_change.txt"


def _raw(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def _read(rel):
    return re.sub(r"#.*", "", _raw(rel))


def _block(text, name):
    m = re.search(rf"^{re.escape(name)}\s*=\s*\{{", text, re.M)
    if not m:
        raise AssertionError(f"{name} not found")
    depth = 0
    for i in range(m.end() - 1, len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[m.start():i + 1]
    raise AssertionError(f"{name} is unbalanced")


TRIGGERS = _read("common/scripted_triggers/te_occupation_triggers.txt")
EFFECTS = _read("common/scripted_effects/te_occupation_effects.txt")
VALUES = _read("common/script_values/te_occupation_values.txt")
MODIFIERS = _read("common/static_modifiers/te_occupation_modifiers.txt")
BUTTONS = _read("common/scripted_buttons/te_occupation_buttons.txt")
ENTRIES = _read("common/journal_entries/je_te_occ.txt")
EVENTS = _read("events/te_occupation_events.txt")
CIVIL_WAR = _read("common/on_actions/te_civil_war_on_actions.txt")
LOC = {}
for _file in sorted((ROOT / "localization/english").glob("te_*_l_english.yml")):
    LOC.update(re.findall(r'^ (\S+?):\d* "(.*)"', _file.read_text(encoding="utf-8-sig"), re.M))


def _value(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)\s*$", VALUES, re.M)[1])


def _modifier(name, field):
    return float(re.search(rf"{field} = (-?[\d.]+)", _block(MODIFIERS, name))[1])


class SwitchTests(unittest.TestCase):
    def test_every_way_in_reads_the_switch(self):
        for name in ("te_occ_note_regime_change", "te_occ_open"):
            with self.subTest(effect=name):
                self.assertIn("te_occ_on = yes", _block(EFFECTS, name))
        for name in ("te_occ_stands", "te_occ_is_occupier", "te_occ_focus_stands"):
            with self.subTest(trigger=name):
                self.assertIn("te_occ_on = yes", _block(TRIGGERS, name))
        self.assertIn("te_occ_on = yes", _block(EVENTS, "te_occ.1"))

    def test_the_cease_fire_hook_reads_the_switch(self):
        text = _block(_read("common/scripted_effects/te_cease_fire_effects.txt"), "te_cfl_set_up_government")
        self.assertRegex(text, r"limit = \{ te_occ_on = yes \}\s*scope:te_cfl_new = \{ set_variable = \{ name = te_occ_due")

    def test_off_ends_a_running_occupation(self):
        month = _block(EFFECTS, "te_occ_month")
        self.assertRegex(month, r"limit = \{ te_occ_stands = no \}\s*te_occ_break = yes")
        self.assertIn("te_occ_stands = no", _block(ENTRIES, "je_te_occ_land"))
        self.assertIn("te_occ_is_occupier = no", _block(ENTRIES, "je_te_occ_power"))

    def test_the_pulse_costs_an_idle_country_four_tests(self):
        pulse = _block(_read("common/on_actions/te_occupation_on_actions.txt"), "te_occ_monthly_country")
        self.assertEqual(re.findall(r"limit = \{ has_variable = (\w+) \}", pulse),
                         ["te_occ_due", "te_occ_power", "te_occ_focus"])
        self.assertEqual(re.findall(r"limit = \{ is_at_war = yes \}\s*(\w+) = yes", pulse), ["te_occ_remember_laws"])
        self.assertEqual(len(re.findall(r"\w+ = yes", pulse)), 5)


class WarGoalTests(unittest.TestCase):
    @unittest.skipUnless(VANILLA_GOAL.is_file(), "the game's files aren't here")
    def test_only_the_hook_differs_from_vanillas_regime_change(self):
        def words(text):
            return re.sub(r"#.*", "", text).split()

        ours = _raw("common/war_goal_types/zz_te_regime_change.txt")
        ours = ours.replace("REPLACE:regime_change", "regime_change").replace("te_occ_note_regime_change = yes", "")
        self.assertEqual(words(ours), words(VANILLA_GOAL.read_text(encoding="utf-8-sig")))


class RecordTests(unittest.TestCase):
    AFTERWARDS = {"te_occ_result", "te_occ_ended_by", "te_occ_back_rule", "te_occ_back_vote"}
    OLD_LAWS = {"te_occ_old_rule", "te_occ_old_vote"}
    BEFORE = {"te_occ_due", "te_occ_new_bitter"}

    def test_clear_removes_every_variable_of_an_occupation(self):
        written = set()
        for text in (EFFECTS, BUTTONS, EVENTS):
            written |= set(re.findall(r"set_variable = \{ name = (te_occ_\w+)", text))
        cleared = set(re.findall(r"remove_variable = (te_occ_\w+)", _block(EFFECTS, "te_occ_clear")))
        self.assertIn("te_occ_drop_old_laws = yes", _block(EFFECTS, "te_occ_clear"))
        cleared |= set(re.findall(r"remove_variable = (te_occ_\w+)", _block(EFFECTS, "te_occ_drop_old_laws")))
        self.assertLessEqual(self.OLD_LAWS, cleared)
        self.assertEqual(written - cleared - self.AFTERWARDS - self.BEFORE, {"te_occ_focus"})
        self.assertIn("remove_variable = te_occ_focus", _block(EFFECTS, "te_occ_clear_power"))
        self.assertEqual(set(re.findall(r"remove_variable = (te_occ_\w+)", _block(EFFECTS, "te_occ_drop_due"))),
                         self.BEFORE)

    def test_the_end_reads_the_record_before_it_goes(self):
        finish = _block(EFFECTS, "te_occ_finish")
        self.assertLess(finish.index("te_occ_settlement_holds"), finish.index("te_occ_clear = yes"))
        self.assertLess(finish.index("te_occ_ended_by"), finish.index("te_occ_clear = yes"))

    def test_a_bitterness_never_outlives_its_war(self):
        opened = _block(EFFECTS, "te_occ_open")
        self.assertLess(opened.index("remove_variable = te_occ_bitter"),
                        opened.index("name = te_occ_bitter value = var:te_occ_new_bitter"))
        self.assertIn("remove_variable = te_occ_new_bitter", _block(EVENTS, "te_occ.1"))

    def test_the_settlement_is_written_in_one_place(self):
        for name in ("te_occ_open", "te_occ_accept_laws"):
            self.assertIn("te_occ_note_laws = yes", _block(EFFECTS, name))
        self.assertEqual(len(re.findall(r"set_variable = \{ name = te_occ_law_", EFFECTS)), 2)

    def test_a_third_partys_regime_change_ends_it(self):
        """The winner can't hold another country's subject, but the old settlement is gone all the same."""
        ask = _block(EFFECTS, "te_occ_ask_winner")
        self.assertRegex(ask, r"NOT = \{ te_occ_is_held_by = \{ POWER = scope:te_occ_w \} \}\s*\}\s*te_occ_break = yes")
        self.assertEqual(ask.count("te_occ_break = yes"), 3)

    def test_a_lapsed_question_changes_nothing(self):
        """No occupation begins and no subject goes free because a player missed an event."""
        for event, option in (("te_occ.1", "b"), ("te_occ.5", "c")):
            parts = _block(EVENTS, event).split("\n\toption = {")[1:]
            default = [p for p in parts if "default_option = yes" in p]
            self.assertIn(f"name = {event}.{option}", default[-1])
            self.assertFalse(any("make_independent" in p or "te_occ_open" in p for p in default))

    def test_one_reward_at_a_time(self):
        reward = _block(EFFECTS, "te_occ_leave_reward")
        for name in ("te_occ_rebuilder_modifier", "te_occ_wasted_modifier"):
            self.assertLess(reward.index(f"MODIFIER = {name}"), reward.index(f"name = {name}"))

    def test_one_old_law_is_enough_to_go_back(self):
        self.assertIn("NAND = {", _block(TRIGGERS, "te_occ_old_order_waits"))

    def test_an_occupier_can_answer_changed_laws(self):
        """A country that replaced a law sat at 0 Rooted for six years in a test game (2026-12-25)."""
        button = _block(BUTTONS, "te_occ_accept_laws_button")
        self.assertIn("te_occ_settlement_holds = no", button)
        self.assertIn("te_occ_rooted_now <= 0", button)
        self.assertIn("te_occ_accept_laws_button", _block(ENTRIES, "je_te_occ_power"))

    def test_civil_wars_and_secessions_are_told(self):
        self.assertIn("te_occ_repair_after_civil_war = yes", _block(CIVIL_WAR, "te_civil_war_on_won"))
        self.assertIn("te_occ_forget = yes", _block(CIVIL_WAR, "te_civil_war_on_secession_end"))


class FailureTests(unittest.TestCase):
    """A failed occupation brings back the old regime or a rebellion (2026-12-28)."""

    def test_the_old_laws_are_noted_before_the_goal_changes_them(self):
        note = _block(EFFECTS, "te_occ_note_regime_change")
        self.assertIn("value = var:te_occ_war_rule", note)
        self.assertNotIn("active_law", note)
        finish = _block(EFFECTS, "te_occ_finish")
        self.assertLess(finish.index("te_occ_back_rule"), finish.index("te_occ_clear = yes"))

    def test_each_result_has_a_default(self):
        event = _block(EVENTS, "te_occ.4")
        self.assertEqual(event.count("default_option = yes"), 2)
        self.assertRegex(event, r"NOT = \{ var:te_occ_result \?= 1 \}")

    def test_no_rebellion_while_rebellions_are_off(self):
        self.assertIn("te_reb_country = yes", _block(TRIGGERS, "te_occ_has_risers"))
        self.assertRegex(_block(EVENTS, "te_occ.6"),
                         r"limit = \{ te_occ_has_risers = yes \}\s*te_occ_opponents_rise = yes")
        self.assertEqual(len(re.findall(r"te_occ_opponents_rise = yes", EFFECTS + EVENTS + BUTTONS)), 1)

    def test_the_forecast_is_the_end_s_own_test(self):
        for name in ("te_occ_rooted_good", "te_occ_settlement_holds"):
            self.assertIn(name, _block(TRIGGERS, "te_occ_fc_stands"))
        for name in ("te_occ_rooted_fair", "te_occ_too_short"):
            self.assertIn(name, _block(TRIGGERS, "te_occ_fc_open") + _block(TRIGGERS, "te_occ_too_short_to_judge"))
        for block in (_block(TRIGGERS, "te_occ_fc_open"), _block(EFFECTS, "te_occ_finish")):
            self.assertIn("te_occ_too_short_to_judge = yes", block)

    def test_an_occupier_that_punished_is_judged_however_soon_it_leaves(self):
        """Stay, punish and leave in month five beat going home (2027-01-01)."""
        self.assertIn("NOT = { has_variable = te_occ_was_punished }", _block(TRIGGERS, "te_occ_too_short_to_judge"))
        self.assertIn("set_variable = te_occ_was_punished", _block(BUTTONS, "te_occ_punish_button"))
        for name in ("te_occ_open", "te_occ_clear"):
            self.assertIn("remove_variable = te_occ_was_punished", _block(EFFECTS, name))

    def test_a_revolution_against_the_occupier_s_government_is_its_failure(self):
        repair = _block(EFFECTS, "te_occ_repair_after_civil_war")
        self.assertIn("name = te_occ_wasted_modifier", repair)
        self.assertLess(repair.index("te_occ_wasted_modifier"), repair.index("te_occ_clear = yes"))

    def test_no_levy_from_a_country_in_default(self):
        self.assertIn("in_default = no", _block(TRIGGERS, "te_occ_is_levied"))
        self.assertRegex(_block(EFFECTS, "te_occ_money"), r"te_occ_is_levied = yes \}\s*add_treasury")


class ModifierTests(unittest.TestCase):
    def test_one_refresh_site_a_modifier(self):
        for name in ("te_occ_occupied_modifier", "te_occ_unrest_modifier", "te_occ_punished_modifier",
                     "te_occ_rebuilt_modifier", "te_occ_duty_modifier", "te_occ_cooperates_modifier",
                     "te_occ_obstructs_modifier"):
            with self.subTest(modifier=name):
                self.assertEqual(len(re.findall(rf"name = {name}\b", EFFECTS + EVENTS + BUTTONS)), 1)
                self.assertEqual(len(re.findall(rf"remove_modifier = {name}\b", EFFECTS)), 1)

    def test_the_marker_is_not_the_one_that_ends_pacts(self):
        block = _block(MODIFIERS, "te_occ_occupied_modifier")
        self.assertIn("country_te_renounced_plays_bool = yes", block)
        self.assertNotIn("country_disallow_aggressive_plays_bool", MODIFIERS)


class TextTests(unittest.TestCase):
    def _says(self, key, *figures):
        for figure in figures:
            with self.subTest(key=key, figure=figure):
                self.assertRegex(LOC[key], rf"(?<![\d.]){re.escape(figure)}(?![\d.])")

    def test_figures_are_the_scripts(self):
        self._says("te_occ_punish_button_tt", f"{-_value('te_occ_punish_points'):g}", "3%",
                   f"{-100 * _modifier('te_occ_punished_modifier', 'throughput_add'):g}%")
        self._says("te_occ_rebuild_button_tt", f"{_value('te_occ_rebuild_points'):g}", "2%", "1%",
                   f"{100 * _modifier('te_occ_rebuilt_modifier', 'state_construction_mult'):g}%",
                   f"{100 * _modifier('te_occ_rebuilt_modifier', 'state_devastation_decay_mult'):g}%")
        self.assertRegex(_block(VALUES, "te_occ_punish_pay"), r"multiply = 0\.03\b")
        self.assertRegex(_block(VALUES, "te_occ_rebuild_pay"), r"multiply = 0\.02\b")
        self.assertIn("divide = 1200", _block(VALUES, "te_occ_pay_cap"))
        self._says("te_occ_cooperate_button_tt", f"{_value('te_occ_cooperate_points'):g}", "25%",
                   f"{-_modifier('te_occ_cooperates_modifier', 'legitimacy_base_add'):g}")
        self.assertIn("multiply = 1.25", _block(VALUES, "te_occ_rooted_step"))
        self._says("te_occ_obstruct_button_tt", f"{-_value('te_occ_obstruct_points'):g}",
                   f"{100 * _value('te_occ_obstruct_cost') - 100:g}%",
                   f"{_modifier('te_occ_obstructs_modifier', 'legitimacy_base_add'):g}")
        self.assertEqual(_value("te_occ_wear"), 0.5)  # "half a month"
        self._says("te_occ_accept_laws_button_tt", f"{_value('te_occ_accept_cost'):g}")
        self._says("te_occ_name_day_button_tt", f"{_value('te_occ_day_points'):g}")
        self._says("te_occ.1.a_tt", f"{_value('te_occ_longest_months') / 12:g}", "0.5%", "1.5%",
                   f"{_modifier('te_occ_duty_modifier', 'country_authority_cost_add'):g}")
        for key in ("je_te_occ_land_holds", "je_te_occ_power_terms"):
            self._says(key, f"{_value('te_occ_rooted_good'):g}%", f"{_value('te_occ_rooted_fair'):g}%")

    def test_none_lasts_longer_than_it_says(self):
        self.assertEqual(_value("te_occ_latest_day") + _value("te_occ_notice_months"), _value("te_occ_longest_months"))


class PaceTests(unittest.TestCase):
    """The script's own numbers, stepped by hand (te_occ_target, te_occ_rooted_step)."""

    def _months_to(self, goal, legitimacy, course, resistance=0):
        consent = 40 - 0.3 * resistance
        rooted, month = 0.0, 0
        while rooted < goal and month < _value("te_occ_longest_months"):
            month += 1
            target = (_value("te_occ_t_base") + max(-20, min(20, (legitimacy - 50) * 0.4)) + course
                      - 0.3 * resistance * max(0, 60 - month) / 60 - min(15, max(0, month - 60) / 12 * 3))
            target = max(0, min(100, target))
            consent = min(consent + _value("te_occ_step_up"), max(consent - _value("te_occ_step_down"), target))
            rooted += consent / 30
        return month if rooted >= goal else None

    def test_the_model_is_the_scripts(self):
        self.assertIn("divide = 30", _block(VALUES, "te_occ_rooted_step"))
        self.assertIn("multiply = 0.4", _block(VALUES, "te_occ_t_standing"))
        self.assertIn("multiply = -0.3", _block(VALUES, "te_occ_t_war"))

    def test_punishing_uproots(self):
        """Rebuilt to 75 and then taxed for five years, it still gave the reward (2027-01-01)."""
        step = _block(VALUES, "te_occ_rooted_step")
        self.assertRegex(step, r"te_occ_punished = yes \}\s*value = te_occ_punish_rooted")
        self.assertLess(step.index("te_occ_punish_rooted"), step.index("te_occ_rebels_take"))
        self.assertLess(100 + 60 * _value("te_occ_punish_rooted"), _value("te_occ_rooted_good"))

    def test_rebuilding_pays_and_punishing_never_does(self):
        good, rebuild = _value("te_occ_rooted_good"), _value("te_occ_rebuild_points")
        punish = _value("te_occ_punish_points")
        self.assertTrue(48 <= self._months_to(good, 50, rebuild) <= 60)
        hold = self._months_to(good, 50, 0)
        self.assertTrue(hold is None or hold > 96)
        for legitimacy in (30, 50, 70, 100):
            self.assertIsNone(self._months_to(good, legitimacy, punish, 40))


if __name__ == "__main__":
    unittest.main()
