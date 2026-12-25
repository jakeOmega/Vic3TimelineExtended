"""Price Controls and Rationing (docs/systems/mod_systems/price_controls.md).

Holds what a mistake would hide: the switch reaches everything, the record is cleared whole, each modifier is added at
one site and dropped before it, the inflation step sits where the design says, and the figures typed in the text are
the script's.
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
BUTTONS = _read("common/scripted_buttons/te_price_controls_buttons.txt")
ENTRY = _read("common/journal_entries/je_te_price_controls.txt")
EVENTS = _read("events/te_price_controls_events.txt")
MONETARY = _read("common/scripted_effects/te_monetary_effects.txt")
WAR_BUTTONS = _read("common/scripted_buttons/world_war_buttons.txt")
LOC = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))


def _value(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)\s*$", VALUES, re.M)[1])


def _text(key):
    return re.search(rf'^ {re.escape(key)}:0 "(.*)"$', LOC, re.M)[1]


class SwitchTests(unittest.TestCase):
    def test_everything_runs_behind_the_switch(self):
        self.assertIn("te_prc_on = yes", _block(TRIGGERS, "te_prc_runs"))
        for name in ("te_prc_opens", "te_prc_stands"):
            self.assertIn("te_prc_runs = yes", _block(TRIGGERS, name))
        self.assertIn("limit = { te_prc_stands = yes }", _block(EFFECTS, "te_prc_settle_inflation"))
        month = _block(EFFECTS, "te_prc_month")
        self.assertLess(month.index("te_prc_runs = no"), month.index("te_prc_begin = yes"))

    def test_the_entry_ends_with_the_record(self):
        outcome = ENTRY.split("outcome = {")[1]
        self.assertIn("te_prc_stands = no", outcome)
        self.assertIn("te_prc_end = yes", outcome)

    def test_end_clears_every_variable(self):
        used = set(re.findall(r"set_variable = \{ name = (te_prc_\w+)", EFFECTS + BUTTONS + EVENTS))
        cleared = set(re.findall(r"remove_variable = (te_prc_\w+)", _block(EFFECTS, "te_prc_end")))
        self.assertEqual(used, cleared)

    def test_rebels_keep_no_record(self):
        """So that a rebel winner inherits the old government's variables."""
        self.assertIn("is_revolutionary = no", _block(TRIGGERS, "te_prc_runs"))

    def test_world_war_rationing_gives_way(self):
        self.assertIn("te_prc_runs = no", _block(WAR_BUTTONS, "ww_wartime_rationing_button").split("ai_chance")[0])
        self.assertNotIn("te_prc_runs", _block(WAR_BUTTONS, "ww_stop_wartime_rationing_button"))


class InflationTests(unittest.TestCase):
    def test_one_call_between_headline_and_expectations(self):
        body = _block(MONETARY, "te_monetary_update_inflation")
        self.assertEqual(body.count("te_prc_settle_inflation = yes"), 1)
        call = body.index("te_prc_settle_inflation = yes")
        self.assertLess(body.index("name = te_inflation add = var:te_cost_push"), call)
        self.assertLess(call, body.index("te_mon_expectation_target"))

    def test_core_is_left_alone(self):
        self.assertNotIn("te_inflation_core", EFFECTS + EVENTS)

    def test_each_stage_holds_more(self):
        caps = [_value(f"te_prc_cap_{n}") for n in (1, 2, 3)]
        self.assertEqual(caps, sorted(caps))

    def test_an_entry_does_not_close_as_it_opens(self):
        self.assertLess(_value("te_prc_keep_inflation"), _value("te_prc_open_inflation"))


class ModifierTests(unittest.TestCase):
    def test_one_site_each_and_dropped_first(self):
        refresh = _block(EFFECTS, "te_prc_refresh")
        self.assertLess(refresh.index("te_prc_drop_modifiers"), refresh.index("add_modifier"))
        for name in ("ceilings", "rationing", "full_controls", "black_market"):
            with self.subTest(modifier=name):
                self.assertEqual(EFFECTS.count(f"name = te_prc_{name}_modifier"), 1)
                self.assertEqual(EFFECTS.count(f"remove_modifier = te_prc_{name}_modifier"), 1)
                self.assertRegex(refresh, rf"name = te_prc_{name}_modifier\s+months = 2")

    def test_every_event_modifier_has_a_term(self):
        for line in re.findall(r"add_modifier = \{[^}]*\}", EVENTS):
            self.assertIn("months = ", line)


class TextTests(unittest.TestCase):
    def test_figures_in_the_text(self):
        controls = _text("concept_te_price_controls_desc")
        for n, stage in ((1, "ceilings"), (2, "rationing"), (3, "full_controls")):
            self.assertIn(f"$te_prc_{stage}_modifier$: {_value(f'te_prc_cap_{n}'):.0f} points", controls)
            self.assertIn(f"#G {_value(f'te_prc_cap_{n}'):.0f}#!", _text("te_prc_tighten_button_tt"))
        pent = _text("concept_te_pent_up_prices_desc")
        self.assertIn(f"up to {_value('te_prc_pent_max'):.0f}%", pent)
        self.assertIn(f"fall by {1 - _value('te_prc_peace_keep'):.0%} of their size", pent)
        black = _text("concept_te_price_black_market_desc")
        waste = float(re.search(r"state_tax_waste_add = ([\d.]+)", MODIFIERS)[1])
        for figure in (f"At 50, it also adds {waste / 2:.0%} ", f"up to {_value('te_prc_black_step'):.0f} a month",
                       f"{_value('te_prc_black_base_1'):.0f} for $te_prc_ceilings_modifier$",
                       f"{_value('te_prc_black_base_2'):.0f} for $te_prc_rationing_modifier$",
                       f"{_value('te_prc_black_base_3'):.0f} for $te_prc_full_controls_modifier$",
                       f": {_value('te_prc_black_per_pent')} for each percent",
                       f"Peace: {_value('te_prc_black_peace'):.0f} more",
                       f"{_value('te_prc_black_per_police'):.0f} less for each level"):
            self.assertIn(figure, black)
        self.assertEqual(_value("te_prc_lock_days"), 90)
        for key in ("te_prc_tighten_button_tt", "te_prc_loosen_button_tt", "te_prc_lock_tt", "te_prc_loosen_event_tt"):
            self.assertIn("three months", _text(key))

    def test_event_tooltips_match_their_moves(self):
        for key, by in re.findall(r"text = (te_prc_black_\w+_tt)\s+te_prc_move_black = \{ BY = (-?\d+) \}", EVENTS):
            with self.subTest(tooltip=key):
                verb = "falls by #G" if int(by) < 0 else "rises by #R"
                self.assertIn(f"{verb} {abs(int(by))}#!", _text(key))


if __name__ == "__main__":
    unittest.main()
