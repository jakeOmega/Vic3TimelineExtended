"""Price Controls and Rationing (docs/systems/mod_systems/price_controls.md).

Holds what a mistake would hide: the switch reaches everything, inflation itself is never written, only the price band
reads what people pay, the record is cleared whole, each modifier is added at one site, and the figures typed in the
text are the script's.
"""
import re
import unittest
from pathlib import Path

from test_proxy_war import _block, _read

ROOT = Path(__file__).resolve().parent
TRIGGERS = _read("common/scripted_triggers/te_price_controls_triggers.txt")
EFFECTS = _read("common/scripted_effects/te_price_controls_effects.txt")
VALUES = _read("common/script_values/te_price_controls_values.txt")
MODIFIERS = _read("common/static_modifiers/te_price_controls_modifiers.txt")
EVENTS = _read("events/te_price_controls_events.txt")
MONETARY = _read("common/scripted_effects/te_monetary_effects.txt")
WAR_BUTTONS = _read("common/scripted_buttons/world_war_buttons.txt")
SGUIS = _read("common/scripted_guis/te_monetary_sguis.txt")
LOC = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))


def _value(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)\s*$", VALUES, re.M)[1])


def _text(key):
    return re.search(rf'^ {re.escape(key)}:0 "(.*)"$', LOC, re.M)[1]


class SwitchTests(unittest.TestCase):
    def test_everything_runs_behind_the_switch(self):
        self.assertIn("te_prc_on = yes", _block(TRIGGERS, "te_prc_runs"))
        self.assertIn("te_prc_on = yes", _block(VALUES, "te_prc_crime"))
        self.assertIn("te_prc_runs = yes", _block(SGUIS, "banking_mon_shows_price_controls"))
        month = _block(EFFECTS, "te_prc_month")
        self.assertLess(month.index("te_prc_runs = yes"), month.index("te_prc_ai_choose = yes"))
        self.assertIn("te_prc_end = yes", month.rsplit("else = {", 1)[1])

    def test_no_stage_is_chosen_where_the_system_does_not_run(self):
        """Each caller of te_prc_choose_stage asks te_prc_runs, or needs a record, which only a chosen stage starts."""
        for op in (15, 16):
            valid = SGUIS.split(f"limit = {{ scope:op = {op} }}")[1].split("trigger_else")[0]
            self.assertIn("te_prc_runs = yes", valid)
        impose = _block(WAR_BUTTONS, "ww_wartime_rationing_button").split("effect = {")[1]
        self.assertLess(impose.index("te_prc_sets_war_rationing = yes"), impose.index("te_prc_choose_stage"))
        self.assertIn("te_prc_runs = yes", _block(TRIGGERS, "te_prc_sets_war_rationing"))

    def test_rebels_keep_no_record(self):
        """So that a rebel winner inherits the old government's variables."""
        for line in ("is_revolutionary = no", "is_secessionist = no"):
            self.assertIn(line, _block(TRIGGERS, "te_prc_runs"))

    def test_controls_can_be_lifted_before_the_cycle_starts(self):
        valid = _block(SGUIS, "banking_mon_control_sgui").split("\tis_valid = {")[1]
        self.assertRegex(valid, r"^(?:\s*#[^\n]*)*\s*trigger_if = \{\s*limit = \{\s*NOT = \{\s*AND = \{\s*exists = scope:op\s*scope:op = 15\s")

    def test_the_war_entrys_own_rationing_gives_way(self):
        self.assertIn("remove_modifier = ww_wartime_rationing_modifier", _block(EFFECTS, "te_prc_set_stage"))

    def test_only_controls_lifted_in_peace_return_for_a_war(self):
        self.assertRegex(_block(TRIGGERS, "te_prc_unlocked"),
                         r"te_prc_controlled = no\s+has_variable = te_prc_lifted_in_peace\s+te_prc_great_war = yes")
        for name in ("te_prc_set_stage", "te_prc_end"):
            self.assertRegex(_block(EFFECTS, name), r"te_prc_great_war = no \}\s+set_variable = \{ name = te_prc_lifted_in_peace")

    def test_controls_ended_from_outside_cannot_return_at_once(self):
        end = _block(EFFECTS, "te_prc_end")
        self.assertLess(end.index("te_prc_lock days = te_prc_return_days"), end.index("remove_variable = te_prc_stage"))


class InflationTests(unittest.TestCase):
    def test_inflation_itself_is_never_written(self):
        self.assertNotRegex(EFFECTS + EVENTS, r"name = te_inflation")

    def test_one_call_before_the_price_band(self):
        body = _block(MONETARY, "te_monetary_update_inflation")
        self.assertEqual(body.count("te_prc_month = yes"), 1)
        call = body.index("te_prc_month = yes")
        self.assertLess(body.index("te_mon_expectation_target"), call)
        self.assertLess(call, body.index("te_mon_band_test_deflation }"))

    def test_only_the_band_reads_what_people_pay(self):
        body = _block(MONETARY, "te_monetary_update_inflation")
        self.assertEqual(body.count("te_prc_paid < te_mon_band_test_"), 5)
        self.assertEqual(len(re.findall(r"^[^#\n]*te_prc_paid\b", MONETARY, re.M)), 5)
        self.assertNotIn("var:te_inflation < te_mon_band_test_", MONETARY)

    def test_a_country_without_a_record_pays_plain_inflation(self):
        paid = _block(VALUES, "te_prc_paid")
        self.assertLess(paid.index("add = var:te_inflation"), paid.index("has_variable = te_prc_stage"))
        self.assertLess(paid.index("has_variable = te_prc_stage"), paid.index("te_prc_held"))

    def test_controls_earn_no_wage_dividend(self):
        self.assertIn("te_prc_controlled = no", _block(MONETARY, "te_monetary_apply_wage_dividend"))

    def test_the_ai_gets_out_in_peacetime(self):
        """Peacetime ceilings last only while Pent-up Prices fall by a point a year or more, so they end."""
        wants = _block(VALUES, "te_prc_ai_stage")
        peace = wants[wants.rindex("else_if"):]
        self.assertIn("te_prc_paid_at_1 >=", peace)
        self.assertIn("add = te_prc_ai_falling", peace)
        self.assertGreater(_value("te_prc_ai_falling"), 0)
        self.assertIn("te_prc_paid_at_0 >= te_mon_band_edge_very_high", peace)

    def test_letting_pent_up_prices_out_costs_something(self):
        """At the High band's rate a point, or switching controls off and on would beat holding them."""
        release = _block(MODIFIERS, "te_prc_release_modifier")
        high = _block(_read("common/static_modifiers/extra_modifiers.txt"), "te_inflation_band_high")
        for key in ("state_tax_waste_add", "state_capitalists_investment_pool_efficiency_mult",
                    "state_shopkeepers_investment_pool_efficiency_mult"):
            per = [float(re.search(rf"{key} = (-?[\d.]+)", block)[1]) for block in (release, high)]
            self.assertAlmostEqual(per[0] * _value("te_prc_cap_1"), per[1])  # 5 points

class RecordTests(unittest.TestCase):
    def test_end_clears_the_record(self):
        used = set(re.findall(r"set_variable = \{ name = (te_prc_\w+)", EFFECTS + EVENTS))
        cleared = set(re.findall(r"remove_variable = (te_prc_\w+)", _block(EFFECTS, "te_prc_end")
                                 + _block(EFFECTS, "te_prc_drop_event_modifiers")))
        self.assertEqual(used - cleared, {"te_prc_lock", "te_prc_ev_evade", "te_prc_ev_goods"})

    def test_what_outlives_the_record_is_timed_and_a_civil_war_ends_it(self):
        repaired = set(re.findall(r"remove_variable = (te_prc_\w+)", _block(EFFECTS, "te_prc_repair_after_civil_war")))
        timed = set(re.findall(r"set_variable = \{ name = (te_prc_\w+) [^}]*days = ", EFFECTS + EVENTS))
        self.assertEqual(timed, repaired)

    def test_modifiers_are_added_at_one_site_and_once_a_month(self):
        refresh = _block(EFFECTS, "te_prc_refresh")
        self.assertLess(refresh.index("te_prc_drop_modifiers"), refresh.index("add_modifier"))
        for name in ("ceilings", "rationing", "release"):
            with self.subTest(modifier=name):
                self.assertEqual(EFFECTS.count(f"name = te_prc_{name}_modifier"), 1)
                self.assertRegex(EFFECTS, rf"name = te_prc_{name}_modifier\s+months = 2")
        self.assertNotIn("te_prc_refresh", _block(EFFECTS, "te_prc_set_stage"))
        self.assertNotIn("te_prc_choose_stage", _block(EFFECTS, "te_prc_ai_choose"))

    def test_what_an_event_left_ends_with_the_controls(self):
        """In the first test game a colony kept Raids on Traders, and their authority, after its controls had ended."""
        self.assertRegex(_block(EFFECTS, "te_prc_refresh"), r"else = \{\s*te_prc_drop_event_modifiers = yes")
        self.assertIn("te_prc_drop_event_modifiers = yes", _block(EFFECTS, "te_prc_end"))
        dropped = _block(EFFECTS, "te_prc_drop_event_modifiers")
        added = set(re.findall(r"add_modifier = \{ name = (\w+)", EVENTS))
        self.assertEqual(len(added), 4)
        for name in added:
            self.assertIn(f"\t\tremove_modifier = {name}\n", dropped)
        self.assertIn("remove_variable = te_prc_leak_event", dropped)
        # An option taken after the end would add them again.
        self.assertEqual(EVENTS.count("cancellation_trigger = { te_prc_controlled = no }"), 2)

    def test_every_event_modifier_has_a_term(self):
        for line in re.findall(r"add_modifier = \{[^}]*\}", EVENTS):
            self.assertRegex(line, r"years = \d")


class AuthorityTests(unittest.TestCase):
    def test_the_ai_takes_no_authority_it_lacks(self):
        for name in ("te_prc_raids_modifier", "te_prc_requisition_modifier"):
            cost = re.search(rf"{name} = \{{[^}}]*country_authority_cost_add = (\d+)", MODIFIERS).group(1)
            option = EVENTS[EVENTS.index(f"name = {name} "):].split("option = {")[0]
            self.assertRegex(option, rf"trigger = \{{ authority < {cost} \}}\s*factor = 0\s")


class TextTests(unittest.TestCase):
    def test_figures_in_the_text(self):
        controls = _text("concept_te_price_controls_desc")
        for n, stage in ((1, "ceilings"), (2, "rationing")):
            cap = f"{_value(f'te_prc_cap_{n}'):.0f}"
            self.assertIn(f"$te_prc_{stage}_modifier$: up to {cap} points", controls)
            self.assertIn(f"{_value(f'te_prc_leak_{n}'):.0%} under $te_prc_{stage}_modifier$", controls)
            self.assertIn(f"up to #v {cap}#! points of inflation above #v {_value('te_prc_floor'):.0f}%#!",
                          _text(f"te_prc_to_{stage}_tt"))
        for figure in (f"above {_value('te_prc_floor'):.0f}%", f"{_value('te_prc_leak_peace'):.0%} more, unless",
                       f"{_value('te_prc_leak_per_police'):.0%} less for each level",
                       f"never below {_value('te_prc_leak_least'):.0%} or above {_value('te_prc_leak_most'):.0%}"):
            self.assertIn(figure, controls)
        self.assertEqual((_value("te_prc_lock_days"), _value("te_prc_return_days")), (90, 365))
        for key in ("te_prc_to_ceilings_tt", "te_prc_to_rationing_tt", "te_prc_lock_tt", "te_prc_loosen_event_tt"):
            self.assertIn("three months", _text(key))
        for key in ("te_prc_to_none_tt", "te_prc_lock_tt", "te_prc_loosen_event_tt"):
            self.assertIn("year", _text(key))
        self.assertIn(f"up to {_value('te_prc_release_max'):.0f} points", _text("concept_te_pent_up_prices_desc"))

    def test_event_tooltips_match_their_figures(self):
        found = re.findall(r"text = (te_prc_leak_\w+_tt)\s+set_variable = \{ name = te_prc_leak_event value = (\S+) "
                           r"days = (\d+) \}", EVENTS)
        self.assertEqual(len(found), 2)
        for key, by, days in found:
            with self.subTest(tooltip=key):
                verb = "up to #G {}%#! lower" if float(by) < 0 else "up to #R {}%#! higher"
                self.assertIn(verb.format(round(abs(float(by)) * 100)) + " for two years", _text(key))
                self.assertEqual(days, "730")


if __name__ == "__main__":
    unittest.main()
