"""Resistance under occupation (docs/systems/mod_systems/proxy_war.md, Resistance).

Holds what a mistake would hide: the record is cleared whole, an entry never outlives the switch or the war, each
modifier is added at one site and dropped before it, a breakdown adds up, and the figures typed in the text are the
script's.
"""
import re
import unittest
from pathlib import Path

from test_proxy_war import _block, _read

ROOT = Path(__file__).resolve().parent
TRIGGERS = _read("common/scripted_triggers/te_resistance_triggers.txt")
EFFECTS = _read("common/scripted_effects/te_resistance_effects.txt")
VALUES = _read("common/script_values/te_resistance_values.txt")
MODIFIERS = _read("common/static_modifiers/te_resistance_modifiers.txt")
BUTTONS = _read("common/scripted_buttons/te_resistance_buttons.txt")
ENTRIES = _read("common/journal_entries/je_te_resistance.txt")
WAR_SUPPORT = _read("common/script_values/zz_te_war_support_injections.txt")
LOC = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))


def _value(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)\s*$", VALUES, re.M)[1])


def _modifier(name):
    return {k: float(v) for k, v in re.findall(r"^\t(\w+) = (-?[\d.]+)$", _block(MODIFIERS, name), re.M)}


def _text(key):
    return re.search(rf'^ {re.escape(key)}:0 "(.*?)"(?: #.*)?$', LOC, re.M)[1]


POSTURES = ("front", "pacification", "reprisals", "harsh", "neglected")
BARS = _read("common/scripted_progress_bars/te_resistance_progress_bars.txt")
PULSE = _read("common/on_actions/te_resistance_on_actions.txt")
GAR_VALUES = _read("common/script_values/te_garrison_values.txt")
REB_VALUES = _read("common/script_values/te_rebellion_values.txt")


def _terms():
    """A state's terms, as its target adds them up."""
    base = _block(VALUES, "te_ins_st_base") + _block(VALUES, "te_ins_st_target")
    return set(re.findall(r"= te_ins_st_(\w+)", base)) - {"base", "floor"}



class ColonyTests(unittest.TestCase):
    def test_rebels_get_nothing_twice(self):
        """A colony's rebels have their own package: Resistance only costs the empire."""
        self.assertNotIn("decol_iw_metropole", _block(TRIGGERS, "te_ins_runs"))
        for name in ("te_ins_own_weight", "te_ins_fighting_on"):
            with self.subTest(value=name):
                self.assertIn("has_variable = decol_iw_metropole", _block(VALUES, name))
        self.assertIn("multiplier = te_ins_own_weight", _block(EFFECTS, "te_ins_refresh_occupied"))
        self.assertIn("var:decol_iw_arms_mult", _block(VALUES, "te_ins_c_arms"))

class NativeCountryTests(unittest.TestCase):
    def test_no_entry_for_a_decentralized_country(self):
        """It can't hold one: each add logged an error a month in the 1836 game of 2026-12-30."""
        for name in ("te_resistance_effects", "te_rebellion_effects"):
            text = _read(f"common/scripted_effects/{name}.txt")
            guards = re.findall(r"NOT = \{ is_country_type = decentralized \}\s+"
                                r"NOT = \{ has_journal_entry = (\w+) \}\s+\}\s+add_journal_entry = \{ type = (\w+) \}", text)
            self.assertEqual(len(guards), text.count("add_journal_entry ="), name)
            for asked, added in guards:
                self.assertEqual(asked, added)


class TeardownTests(unittest.TestCase):
    def test_every_country_trigger_reads_the_switch(self):
        for name in ("te_ins_runs", "te_ins_stands", "te_ins_is_occupier"):
            with self.subTest(trigger=name):
                body = _block(TRIGGERS, name)
                self.assertIn("te_proxy_war_on = yes", body)
                self.assertIn("is_at_war = yes", body)

    def test_entries_end_with_the_record(self):
        for entry, trigger, end in (("je_te_resistance", "te_ins_stands", "te_ins_end"),
                                    ("je_te_occupation", "te_ins_is_occupier", "te_ins_end_occupier")):
            with self.subTest(entry=entry):
                outcome = _block(ENTRIES, entry).split("outcome = {")[1]
                self.assertIn(f"{trigger} = no", outcome)
                self.assertIn(f"{end} = yes", outcome)

    def test_the_ends_clear_every_variable(self):
        used = set(re.findall(r"set_variable = (?:\{\s*name = )?(te_ins_\w+)(?!\$)\b", EFFECTS + BUTTONS))
        cleared = set(re.findall(r"remove_variable = (te_ins_\w+)",
                                 _block(EFFECTS, "te_ins_end") + _block(EFFECTS, "te_ins_end_occupier")))
        # temporary: removed by the effect that writes them
        for name, where in (("te_ins_s_most", "te_ins_find_occupier"), ("te_ins_most", "te_ins_sum_up"),
                            ("te_ins_sum", "te_ins_sum_up"), ("te_ins_people", "te_ins_sum_up"),
                            ("te_ins_worst", "te_ins_refresh_occupier"), ("te_ins_mp_left", "te_ins_mp_raise"),
                            ("te_ins_mp_raised", "te_ins_mp_after"), ("te_ins_mp_built", "te_ins_mp_after"),
                            ("te_ins_mp_owed", "te_ins_mp_after"), ("te_ins_gain", "te_ins_leave_rifles")):
            self.assertIn(f"remove_variable = {name}", _block(EFFECTS, where))
            cleared.add(name)
        # what outlasts the war: the standing choices, the rifles, how a state was taken, and timed marks
        lasting = {"te_ins_posture", "te_ins_mp_order", "te_ins_rifles", "te_ins_taken", "te_ins_rise", "te_ins_watch",
                   "te_ins_province_checked"}
        self.assertEqual(used - lasting, cleared)

    def test_a_state_that_changes_hands_forgets(self):
        """A lost state is out of te_ins_end's reach, so what its month writes runs out by itself."""
        month = "".join(_block(EFFECTS, n) for n in ("te_ins_state_month", "te_ins_find_occupier", "te_ins_state_occupied"))
        for line in re.findall(r"set_variable = \{ name = (te_ins_s\w*) [^\n]*", month):
            if line != "te_ins_s_most":
                self.assertRegex(month, rf"name = {line} value = .* days = te_ins_keep_days")
        self.assertIn("remove_variable = te_ins_s_floor", _block(EFFECTS, "te_ins_watch_month"))

    def test_civil_wars_leave_nothing_bitter(self):
        self.assertIn("is_revolutionary = no", _block(TRIGGERS, "te_ins_foreign_war"))
        self.assertIn("te_ins_foreign_war = yes", _block(EFFECTS, "te_ins_state_month"))

    def test_the_two_sides_keep_their_own_list(self):
        """A country can be occupied and occupy in one war."""
        self.assertNotRegex(_block(EFFECTS, "te_ins_count_holdings"), r"te_ins_list\b")
        self.assertNotRegex(_block(EFFECTS, "te_ins_end_occupier"), r"te_ins_list\b")
        self.assertIn("te_ins_held_list", _block(EFFECTS, "te_ins_count_state"))

    def test_military_police_go_home(self):
        self.assertIn("has_variable = te_ins_mp_raised", PULSE)
        after = _block(EFFECTS, "te_ins_mp_after")
        self.assertIn("te_ins_mp_missing <= 0", after)
        self.assertIn("te_ins_mp_ordered = no", after)
        self.assertIn("has_variable = te_ins_mp_built", after)


class ModifierTests(unittest.TestCase):
    def test_one_site_each_and_dropped_first(self):
        for name in re.findall(r"^(te_ins_\w+_modifier) = \{", MODIFIERS, re.M):
            with self.subTest(modifier=name):
                self.assertEqual(EFFECTS.count(f"name = {name}"), 1)
                self.assertEqual(EFFECTS.count(f"remove_modifier = {name}"), 1)
        for refresh, drop in (("te_ins_refresh_occupied", "te_ins_drop_occupied_modifiers"),
                              ("te_ins_refresh_state", "te_ins_drop_state_modifiers"),
                              ("te_ins_refresh_occupier", "te_ins_drop_occupier_modifiers")):
            body = _block(EFFECTS, refresh)
            self.assertLess(body.index(drop), body.index("add_modifier"))

    def test_the_two_war_support_lines_are_per_war(self):
        for key, var in (("WAR_SUPPORT_TE_INS_OCCUPATION", "te_ins_ws_occupied"),
                         ("WAR_SUPPORT_TE_INS_FIGHTING_ON", "te_ins_ws_occupier")):
            with self.subTest(line=key):
                before = WAR_SUPPORT[:WAR_SUPPORT.index(key)]
                self.assertIn(f"is_war_participant = scope:{var}", before[-500:])


class StateTests(unittest.TestCase):
    def test_every_term_is_averaged_and_shown(self):
        """The bars' lines are the states' terms, averaged, and three more; the row's hover lists them too."""
        terms = _terms()
        self.assertEqual(len(terms), 13)
        averaged = set(re.findall(r"te_ins_add_average = \{ TERM = (\w+) \}", _block(EFFECTS, "te_ins_count_averages")))
        self.assertLessEqual(terms | {"held_up", "step", "target"} | {f"if_{p}" for p in POSTURES}, averaged)
        for where in ("te_ins_reset_averages", "te_ins_sum_up", "te_ins_end"):
            for term in averaged:
                self.assertRegex(_block(EFFECTS, where), rf"te_ins_a_{term}\b|TERM = {term} ")
        lines = terms | {"held_up", "level", "limit"}
        own = set(re.findall(r"value = owner\.te_ins_a_(\w+)_now", _block(BARS, "te_ins_resistance_bar")))
        theirs = set(re.findall(r"value = owner\.te_ins_w_a_(\w+)", _block(BARS, "te_ins_occupation_bar")))
        self.assertEqual(own, lines)
        self.assertEqual(theirs, lines)
        limit = set(re.findall(r"subtract = te_ins_a_(\w+)_now", _block(VALUES, "te_ins_a_limit_now")))
        self.assertEqual(limit, terms | {"held_up"})
        for term in terms | {"held_up"}:
            self.assertIn(f"te_ins_st_{term}'", _text("te_ins_row_tt"))
        limits = f"{_value('te_ins_rise_max'):.0f} up, {_value('te_ins_fall_max'):.0f} down"
        self.assertIn(limits, _text("te_ins_bar_limit_tt"))
        self.assertIn(limits.replace(",", " or"), _text("te_ins_row_tt"))

    def test_the_bar_is_put_back_each_week(self):
        for entry, side in (("je_te_resistance", "occupied"), ("je_te_occupation", "occupier")):
            self.assertIn(f"te_ins_sync_bar_{side} = yes", _block(ENTRIES, entry))

    def test_arms_spread_from_last_month_s_figures(self):
        """A second pass in one month would carry them two states inland."""
        spread = _block(EFFECTS, "te_ins_spread_arms")
        self.assertLess(spread.index("name = te_ins_s_was"), spread.index("name = te_ins_s_arms "))
        self.assertIn("order_by = te_ins_st_arms_was", _block(VALUES, "te_ins_st_arms_beside"))

    def test_the_decree_is_its_own_figure(self):
        points = re.search(r"state_te_resistance_add = (\d+)", _read("common/decrees/te_resistance_decrees.txt"))[1]
        self.assertEqual(points, "15")
        self.assertIn("modifier:state_te_resistance_add", _block(VALUES, "te_ins_st_decree"))


class PostureTests(unittest.TestCase):
    def test_every_posture_can_be_chosen_and_compared(self):
        """Owner, 2026-12-28: with the one in force, not only with the first."""
        shared = _block(EFFECTS, "te_ins_versus_tooltip")
        for n, name in enumerate(POSTURES):
            with self.subTest(posture=name):
                body = _block(BUTTONS, f"te_ins_{name}_button")
                self.assertIn(f"te_ins_posture_now = {n}", body)
                self.assertIn(f"NOT = {{ var:te_ins_posture ?= {n} }}", body)
                self.assertIn(f"te_ins_posture_tooltip = {{ POSTURE = {n} NAME = {name} }}", body)
                self.assertIn(f"scripted_button = te_ins_{name}_button", ENTRIES)
                self.assertIn(f"te_ins_if_{name}", _text(f"te_ins_{name}_button_tt"))
                self.assertIn(f"te_ins_vs_{name}_tt", shared)
                self.assertTrue(_text(f"te_ins_{name}_costs_tt"))
                self.assertTrue(_text(f"je_te_occupation_status_{name}"))
                for part in ("level", "war_support", "supply", "morale"):
                    self.assertIn(f"te_ins_d_{part}_{name}", _text(f"te_ins_{name}_change_tt"))
                    self.assertTrue(_block(VALUES, f"te_ins_d_{part}_{name}"))

    def test_the_two_mixed_ones_do_what_they_say(self):
        self.assertIn("te_ins_posture_now = 3", _block(TRIGGERS, "te_ins_reprisals_next"))
        self.assertIn("te_ins_posture_now = 4", _block(TRIGGERS, "te_ins_pacified_next"))
        text = _text("te_ins_harsh_button_tt")
        self.assertIn(f"#v {_value('te_ins_harsh_from'):.0f}#!", text)
        self.assertIn(f"#v {_value('te_ins_harsh_until'):.0f}#!", text)

    def test_no_relief_in_default(self):
        self.assertIn("in_default = no", _block(TRIGGERS, "te_ins_pacified_next"))

    def test_the_money_arrives(self):
        """What the occupier pays the occupied government gets, by one figure."""
        pay = _block(EFFECTS, "te_ins_pay_relief")
        self.assertEqual(pay.count("add_treasury"), 2)
        self.assertEqual(pay.count("multiply = te_ins_relief_monthly"), 2)
        self.assertEqual(pay.count("multiply = -1"), 1)

    def test_an_occupier_pays_from_the_first_state(self):
        """A posture works in a state at once, so its bill can't wait for the page (test game, 2026-12-29)."""
        month = _block(EFFECTS, "te_ins_month")
        self.assertGreater(month.index("te_ins_start_occupiers = yes"), month.index("te_ins_open_entry = yes"))
        gate = month[month.index("te_ins_shows_share"):month.index("te_ins_start_occupiers")]
        self.assertEqual(gate.count("{"), gate.count("}") - 2)  # its own if and limit are closed: no gate on the start
        start = _block(EFFECTS, "te_ins_start_occupiers")
        self.assertLess(start.index("te_ins_refresh_occupier = yes"), start.index("te_ins_shows_share"))
        self.assertNotIn("limit", start[:start.index("te_ins_refresh_occupier = yes")])  # a new state counts at once

    def test_the_order_counts_garrisons_still_filling(self):
        """It built 18,000 for 8,400 while they filled (test game, 2026-12-29)."""
        self.assertIn("subtract = te_ins_mp_spare_full", _block(EFFECTS, "te_ins_mp_raise"))
        self.assertNotIn("occupancy", _block(VALUES, "te_ins_mp_spare_full"))

    def test_the_averages_follow_the_occupier(self):
        refresh = _block(EFFECTS, "te_ins_refresh_occupier")
        self.assertLess(refresh.index("te_ins_mp_count"), refresh.index("te_ins_recount"))
        self.assertLess(refresh.index("te_ins_recount"), refresh.rindex("te_ins_count_holdings"))
        peace = _block(EFFECTS, "te_ins_peace")
        self.assertLess(peace.index("te_ins_watch_month"), peace.index("te_ins_refresh_occupier"))

    def test_a_button_counts_out_of_its_own_tooltip(self):
        self.assertIn("te_px.12", _block(EFFECTS, "te_ins_take_posture"))
        self.assertNotIn("te_ins_refresh_occupier", _block(EFFECTS, "te_ins_take_posture"))


class AfterwardsTests(unittest.TestCase):
    def test_a_taken_state_s_garrison_reads_how_it_was_taken(self):
        self.assertIn("te_ins_st_hold_mult", _block(GAR_VALUES, "te_gar_war_share"))
        self.assertEqual(_value("te_ins_mark_days") // 30, 3)
        hold = _block(VALUES, "te_ins_st_hold_mult")
        self.assertIn("divide = 200", hold)  # half at 0, all of it at 100
        self.assertIn("add = 0.5", hold)

    def test_a_rising_within_the_year(self):
        self.assertIn("te_ins_rise", _block(REB_VALUES, "te_reb_start_chance"))
        self.assertIn("te_ins_st_start_ground", _block(REB_VALUES, "te_reb_start_held"))
        self.assertEqual(_value("te_ins_rise_days"), 365)

    def test_thresholds_are_in_order(self):
        self.assertLess(_value("te_ins_bitter_from"), _value("te_ins_rises_from"))


class CultureTests(unittest.TestCase):
    """The occupier's culture (te_ins_st_culture): its figures, as the text gives them."""

    def test_the_text_s_figures(self):
        text = _text("concept_te_resistance_desc")
        self.assertIn(f"takes off up to {_value('te_ins_culture_most'):.0f}:", text)
        self.assertIn(f"and {_value('te_ins_culture_institute'):.0f} more", text)

    def test_with_kin_no_more_than_kin_alone(self):
        self.assertIn("multiply = -40", _block(VALUES, "te_ins_st_kin"))
        self.assertIn("add = 40", _block(VALUES, "te_ins_st_culture_room"))
        self.assertIn("max = te_ins_st_culture_room", _block(VALUES, "te_ins_st_culture_points"))

    def test_the_reach_is_the_occupier_s(self):
        month = _block(EFFECTS, "te_ins_state_occupied")
        self.assertLess(month.index("scope:te_ins_e = { save_scope_as = ch_reach_src }"),
                        month.index("te_ins_st_culture_now"))
        self.assertIn("te_cultural_hegemony_on = yes", _block(VALUES, "te_ins_st_culture_now"))

    def test_an_institute_is_remembered_through_the_war(self):
        """War closes the pact, so the owner's month keeps the host on a list while they fight."""
        soft = _read("common/scripted_effects/ch_soft_power_effects.txt")
        self.assertIn("ch_institute_note_war_hosts = yes", _block(soft, "ch_soft_power_monthly"))
        note = _block(soft, "ch_institute_note_war_hosts")
        self.assertIn("has_war_with = scope:ch_institute_owner", note)
        self.assertIn("name = ch_institute_war_hosts ", _block(TRIGGERS, "te_ins_had_institute"))


class BalanceTests(unittest.TestCase):
    def test_conquest_stays_possible(self):
        """Fully occupied costs -5 a beat in vanilla: fighting on never cancels it."""
        self.assertLess(_value("te_ins_fighting_on_full"), 5)

    def test_reprisals_floor_is_five_in_six_months(self):
        self.assertAlmostEqual(_value("te_ins_floor_monthly") * 6, 5, places=2)
        self.assertIn("rises by #v 5#!, up to 50", _text("te_ins_reprisals_button_tt"))
        self.assertEqual(_value("te_ins_floor_max"), 50)

    def test_the_bars_name_who_sends_arms(self):
        for bar, side in (("te_ins_resistance_bar", "ours"), ("te_ins_occupation_bar", "theirs")):
            for n in ("1", "2", "3", "many"):
                self.assertIn(f"te_ins_bar_arms_{side}_{n}_tt", _block(BARS, bar))
                self.assertIn("te_px_from_1", _text(f"te_ins_bar_arms_{side}_{n}_tt"))

    def test_figures_in_the_text(self):
        war = _modifier("te_ins_peoples_war_modifier")
        self.assertEqual(war["unit_provinces_lost_mult"], _value("te_ins_lost_full"))
        self.assertEqual(war["battle_defense_owned_province_mult"], _value("te_ins_defense_full"))
        strain = _modifier("te_ins_strain_modifier")
        self.assertEqual(strain["unit_supply_consumption_mult"], _value("te_ins_strain_supply_full"))
        self.assertEqual(strain["unit_morale_recovery_mult"], _value("te_ins_strain_morale_full"))
        self.assertEqual(_modifier("te_ins_pacification_modifier")["country_authority_cost_add"],
                         _value("te_ins_authority_full"))
        unrest = _modifier("te_ins_unrest_modifier")
        self.assertIn(f"#R {-unrest['state_tax_collection_mult']:.0%}#! less tax", _text("je_te_resistance_terms"))
        self.assertIn(f"#R {unrest['state_turmoil_effects_mult']:.0%}#! worse", _text("je_te_resistance_terms"))
        pacify = _text("te_ins_pacification_button_tt")
        self.assertIn(f"#v {-_value('te_ins_pacification_points'):.0f}#!", pacify)
        self.assertIn(f"#v {-_value('te_ins_pacification_neglected'):.0f}#!", pacify)
        reprisals = _text("te_ins_reprisals_button_tt")
        self.assertIn(f"#v {-_value('te_ins_reprisals_points'):.0f}#!", reprisals)
        self.assertIn(f"#v {_value('te_ins_near_points'):.0f}#!", reprisals)
        self.assertIn(f"by #v {-_value('te_ins_police_points'):.0f}#!", _text("je_te_occupation_police"))
        self.assertEqual(_value("te_ins_mp_ratio"), 0.01)
        self.assertIn("one soldier for every 100 people", _text("te_ins_police_start_tt"))
        for key in ("concept_te_resistance_desc", "te_ins_row_after"):
            self.assertIn(f"From {_value('te_ins_bitter_from'):.0f} it stays bitter for five years", _text(key))
            self.assertIn(f"rom {_value('te_ins_rises_from'):.0f} it may rebel within the year", _text(key))


if __name__ == "__main__":
    unittest.main()
