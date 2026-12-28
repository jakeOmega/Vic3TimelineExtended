"""Resistance under occupation (docs/systems/mod_systems/proxy_war.md, Resistance).

Holds what a mistake would hide: the record is cleared whole, an entry never outlives the switch or the war, each
modifier is added at one site and dropped before it, and the figures typed in the text are the script's.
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
    return re.search(rf'^ {re.escape(key)}:0 "(.*)"$', LOC, re.M)[1]


class TeardownTests(unittest.TestCase):
    def test_every_state_trigger_reads_the_switch(self):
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

    def test_end_clears_every_variable(self):
        used = set(re.findall(r"set_variable = (?:\{ name = )?(te_ins_\w+)", EFFECTS + BUTTONS))
        states = {"te_ins_mark", "te_ins_mark_of", "te_ins_watch"}  # timed, and the watcher's own
        cleared = set(re.findall(r"remove_variable = (te_ins_\w+)",
                                 _block(EFFECTS, "te_ins_end") + _block(EFFECTS, "te_ins_end_occupier")))
        # the posture is the occupier's standing choice, kept from war to war
        self.assertEqual(used - states - {"te_ins_posture"}, cleared)

    def test_a_posture_counts_only_while_the_occupier_pays(self):
        for name in ("te_ins_pacifies", "te_ins_takes_reprisals"):
            with self.subTest(trigger=name):
                self.assertIn("has_variable = te_ins_burden", _block(TRIGGERS, name))
        refresh = _block(EFFECTS, "te_ins_refresh_occupier")
        self.assertLess(refresh.index("name = te_ins_burden"), refresh.index("te_ins_pacifies"))

    def test_both_entries_open_at_one_level(self):
        month = _block(EFFECTS, "te_ins_month")
        self.assertEqual(month.count("var:te_ins_level >= te_ins_shows_from"), 2)
        self.assertEqual(month.count("add_journal_entry"), 2)

    def test_civil_wars_leave_no_bitter_peace(self):
        self.assertIn("is_revolutionary = no", _block(TRIGGERS, "te_ins_foreign_war"))
        self.assertIn("te_ins_foreign_war = yes", _block(EFFECTS, "te_ins_month"))


class ModifierTests(unittest.TestCase):
    def test_one_site_each_and_dropped_first(self):
        for name in re.findall(r"^(te_ins_\w+_modifier) = \{", MODIFIERS, re.M):
            with self.subTest(modifier=name):
                self.assertEqual(EFFECTS.count(f"name = {name}"), 1)
                self.assertEqual(EFFECTS.count(f"remove_modifier = {name}"), 1)
        for refresh, drop in (("te_ins_refresh_occupied", "te_ins_drop_occupied_modifiers"),
                              ("te_ins_refresh_occupier", "te_ins_drop_occupier_modifiers")):
            body = _block(EFFECTS, refresh)
            self.assertLess(body.index(drop), body.index("add_modifier"))

    def test_the_two_war_support_lines_are_per_war(self):
        for key, var in (("WAR_SUPPORT_TE_INS_OCCUPATION", "te_ins_ws_occupied"),
                         ("WAR_SUPPORT_TE_INS_FIGHTING_ON", "te_ins_ws_occupier")):
            with self.subTest(line=key):
                before = WAR_SUPPORT[:WAR_SUPPORT.index(key)]
                self.assertIn(f"is_war_participant = scope:{var}", before[-500:])


class BalanceTests(unittest.TestCase):
    def test_conquest_stays_possible(self):
        """Fully occupied costs -5 a beat in vanilla: fighting on never cancels it."""
        self.assertLess(_value("te_ins_fighting_on_full"), 5)

    def test_thresholds_are_in_order(self):
        self.assertLess(_value("te_ins_shows_from"), _value("te_ins_bitter_from"))

    def test_reprisals_floor_is_five_in_six_months(self):
        self.assertAlmostEqual(_value("te_ins_floor_monthly") * 6, 5, places=2)
        for key in ("te_ins_reprisals_now_tt", "te_ins_reprisals_change_tt"):
            self.assertIn("rises by 5", _text(key))

    def test_the_breakdown_adds_up_to_the_month_s_step(self):
        """The hover's lines are the target's terms and three more; a term the target gains needs its line."""
        bars = _read("common/scripted_progress_bars/te_resistance_progress_bars.txt")
        target = set(re.findall(r"te_ins_t_\w+", _block(VALUES, "te_ins_target_base") + _block(VALUES, "te_ins_target")))
        lines = {t for t in target if not t.startswith("te_ins_target")} | {"te_ins_b_floor", "te_ins_b_now", "te_ins_b_limit"}
        own = set(re.findall(r"value = owner\.(\w+)", _block(bars, "te_ins_resistance_bar")))
        theirs = set(re.findall(r"value = owner\.(\w+)", _block(bars, "te_ins_occupation_bar")))
        self.assertEqual(own, lines)
        self.assertEqual({t.replace("te_ins_w_", "te_ins_") for t in theirs}, lines)
        for name in theirs:
            self.assertIn(f"var:te_ins_worst_in.{name.replace('te_ins_w_', 'te_ins_')}", _block(VALUES, name))
        self.assertIn(f"{_value('te_ins_rise_max'):.0f} up, {_value('te_ins_fall_max'):.0f} down", _text("te_ins_bar_limit_tt"))

    def test_the_bar_is_put_back_each_week(self):
        for entry, side in (("je_te_resistance", "occupied"), ("je_te_occupation", "occupier")):
            self.assertIn(f"te_ins_sync_bar_{side} = yes", _block(ENTRIES, entry))

    def test_every_posture_can_be_chosen(self):
        for n, name in enumerate(("garrison", "pacification", "reprisals")):
            with self.subTest(posture=name):
                body = _block(BUTTONS, f"te_ins_{name}_button")
                self.assertIn(f"te_ins_posture_now = {n}", body)
                self.assertIn(f"NOT = {{ var:te_ins_posture ?= {n} }}", body)
                self.assertIn(f"te_ins_if_{name}", _text(f"te_ins_{name}_button_tt"))

    def test_a_posture_is_compared_with_the_one_in_force(self):
        """Owner, 2026-12-28: not only with Garrison. What it would change, and what leaving the present one saves."""
        shared = _block(EFFECTS, "te_ins_posture_tooltip")
        for now in ("te_ins_vs_garrison_tt", "te_ins_vs_pacification_tt", "te_ins_vs_reprisals_tt",
                    "te_ins_vs_pacification_saves_tt", "te_ins_vs_reprisals_saves_tt"):
            self.assertIn(now, shared)
        for n, name in enumerate(("garrison", "pacification", "reprisals")):
            with self.subTest(posture=name):
                self.assertIn(f"te_ins_posture_tooltip = {{ POSTURE = {n} NAME = {name} }}",
                              _block(BUTTONS, f"te_ins_{name}_button"))
                change = _text(f"te_ins_{name}_change_tt")
                for part in ("level", "war_support", "supply", "morale"):
                    self.assertIn(f"te_ins_d_{part}_{name}", change)
                    self.assertTrue(_block(VALUES, f"te_ins_d_{part}_{name}"))
                self.assertIn(f"name = te_ins_go_{name} ", _block(EFFECTS, "te_ins_refresh_occupier"))
                self.assertIn(f"remove_variable = te_ins_go_{name}", _block(EFFECTS, "te_ins_end_occupier"))

    def test_the_bars_name_who_sends_arms(self):
        bars = _read("common/scripted_progress_bars/te_resistance_progress_bars.txt")
        for bar, side in (("te_ins_resistance_bar", "ours"), ("te_ins_occupation_bar", "theirs")):
            for n in ("1", "2", "3", "many"):
                self.assertIn(f"te_ins_bar_arms_{side}_{n}_tt", _block(bars, bar))
                self.assertIn("te_px_from_1", _text(f"te_ins_bar_arms_{side}_{n}_tt"))

    def test_figures_in_the_text(self):
        war = _modifier("te_ins_peoples_war_modifier")
        self.assertEqual(-war["state_tax_collection_mult"], _value("te_ins_tax_full"))
        strain = _modifier("te_ins_strain_modifier")
        self.assertEqual(strain["unit_supply_consumption_mult"], _value("te_ins_strain_supply_full"))
        self.assertEqual(strain["unit_morale_recovery_mult"], _value("te_ins_strain_morale_full"))
        authority = _modifier("te_ins_pacification_modifier")["country_authority_cost_add"]
        for key in ("te_ins_pacification_now_tt", "te_ins_pacification_change_tt"):
            self.assertIn(f"It uses #R {authority:.0f}#! [concept_authority]", _text(key))
        self.assertIn(f"#G +{authority:.0f}#! [concept_authority]", _text("te_ins_vs_pacification_saves_tt"))
        self.assertIn(f"Resistance is {_value('te_ins_bitter_from'):.0f} or more", _text("je_te_occupation_costs"))


if __name__ == "__main__":
    unittest.main()
