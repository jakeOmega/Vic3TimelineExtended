"""Credibility as a stock, and the AI's way out of dollarization (Banking proposal item 2, #801).

te_mon_cred_stock is added to the credibility the laws set, where a bank sets its own rate:
affirming independence builds it, an override and a looser mandate spend it, and it fades
monthly. A dollarized AI re-founds its currency after ten quiet years (the owner's ruling,
2026-12-19), at the law exit's new-currency price.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(rel):
    return re.sub(r"#.*", "", (ROOT / rel).read_text(encoding="utf-8-sig"))


def block(text, name):
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert m, name
    depth = 0
    for j in range(m.end() - 1, len(text)):
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return re.sub(r"\s+", " ", text[m.end():j]).strip()
    raise AssertionError(name)


def constant(text, name):
    return float(re.search(rf"(?m)^{name} = \{{ value = (-?[\d.]+) \}}", text).group(1))


VALUES = read("common/script_values/te_monetary_script_values.txt")
EFFECTS = read("common/scripted_effects/te_monetary_credibility_effects.txt")
EVENTS = read("events/banking_cycle_events.txt")


class StockTest(unittest.TestCase):
    def test_the_figures(self):
        self.assertEqual(constant(VALUES, "te_mon_cred_stock_max"), 0.15)
        self.assertEqual(constant(VALUES, "te_mon_cred_stock_min"), -0.15)
        self.assertEqual(constant(VALUES, "te_mon_cred_stock_affirm"), 0.05)
        self.assertEqual(constant(VALUES, "te_mon_cred_stock_override"), -0.05)
        self.assertEqual(constant(VALUES, "te_mon_cred_stock_loosen"), -0.03)
        self.assertEqual(constant(VALUES, "te_mon_refound_quiet_months"), 120)
        # Half the stock gone in about six years.
        decay = constant(VALUES, "te_mon_cred_stock_decay")
        self.assertTrue(60 <= next(m for m in range(1, 400) if decay ** m <= 0.5) <= 80)

    def test_the_stock_adds_to_the_laws_credibility_where_a_bank_sets_its_rate(self):
        own = block(VALUES, "te_mon_credibility_c_own")
        self.assertIn("limit = { te_mon_cred_stock_counts = yes has_variable = te_mon_cred_stock } "
                      "add = var:te_mon_cred_stock min = 0", own)
        # In a command economy too, which has no dial: there the record is of the plan's figures (.116).
        self.assertEqual(block(read("common/scripted_triggers/te_monetary_triggers.txt"), "te_mon_cred_stock_counts"),
                         "te_mon_full_system = yes te_mon_is_metallic = no OR = { te_mon_is_command = yes "
                         "AND = { te_mon_has_dial = yes te_mon_is_state_banking = no } }")

    def test_every_change_is_clamped(self):
        body = block(EFFECTS, "te_mon_cred_stock_change")
        self.assertIn("change_variable = { name = te_mon_cred_stock add = $ADD$ } clamp_variable = { "
                      "name = te_mon_cred_stock min = te_mon_cred_stock_min max = te_mon_cred_stock_max }", body)
        everywhere = "".join(read(str(p.relative_to(ROOT))) for d in ("common", "events")
                             for p in sorted((ROOT / d).rglob("*.txt")))
        writes = re.findall(r"(?:set|change)_variable = \{ name = te_mon_cred_stock\b", re.sub(r"\s+", " ", everywhere))
        # The seed, the change and the monthly fade: nothing else writes it.
        self.assertEqual(len(writes), 3)

    def test_who_builds_and_who_spends(self):
        flat = re.sub(r"\s+", " ", EVENTS)
        self.assertIn("custom_tooltip = banking_cycle_events.16.a.cred_tt te_mon_cred_stock_change = { ADD = "
                      "te_mon_cred_stock_affirm }", flat)
        self.assertIn("custom_tooltip = banking_cycle_events.16.b.cred_tt te_mon_cred_stock_change = { ADD = "
                      "te_mon_cred_stock_override }", flat)
        # The planned and cooperative debates too, under their own words, where the record counts.
        for event in ("116", "166"):
            for option, value in (("a", "affirm"), ("b", "override")):
                self.assertIn("limit = { te_mon_cred_stock_counts = yes } custom_tooltip = "
                              f"banking_cycle_events.{event}.{option}.cred_tt te_mon_cred_stock_change = {{ ADD = "
                              f"te_mon_cred_stock_{value} }}", flat)
        settle = block(read("common/scripted_effects/te_monetary_effects.txt"), "te_monetary_settle_mandate_change")
        self.assertIn("te_mon_cred_stock_change = { ADD = te_mon_cred_stock_loosen_cost }", settle)
        self.assertEqual(block(VALUES, "te_mon_cred_stock_loosen_cost"),
                         "value = te_mon_cred_stock_loosen multiply = te_mon_mandate_loosen_steps")

    def test_the_stock_fades_each_month(self):
        body = block(EFFECTS, "te_mon_credibility_monthly")
        self.assertIn("change_variable = { name = te_mon_cred_stock multiply = te_mon_cred_stock_decay }", body)


class RefoundTest(unittest.TestCase):
    def setUp(self):
        self.body = block(EFFECTS, "te_mon_credibility_monthly")

    def test_a_quiet_month_counts_and_a_war_or_default_starts_again(self):
        self.assertIn("limit = { is_at_war = no in_default = no } change_variable = { name = "
                      "te_mon_dollarised_quiet_months add = 1 } } else = { set_variable = { name = "
                      "te_mon_dollarised_quiet_months value = 0 } }", self.body)

    def test_the_count_is_set_before_its_first_change(self):
        # change_variable does nothing to an unset variable: a country dollarized at peace never started counting.
        seed = ("limit = { has_variable = te_mon_dollarised var:te_mon_dollarised = 1 } if = { limit = { NOT = { "
                "has_variable = te_mon_dollarised_quiet_months } } set_variable = { name = "
                "te_mon_dollarised_quiet_months value = 0 } }")
        self.assertIn(seed, self.body)
        self.assertLess(self.body.index(seed), self.body.index("change_variable = { name = te_mon_dollarised_quiet_months"))

    def test_only_an_ai_refounds_and_only_after_the_quiet_years(self):
        self.assertIn("limit = { is_ai = yes var:te_mon_dollarised_quiet_months >= te_mon_refound_quiet_months } "
                      "te_mon_ai_refound_currency = yes", self.body)

    def test_it_pays_the_law_exits_price(self):
        self.assertEqual(block(EFFECTS, "te_mon_ai_refound_currency"),
                         "set_variable = { name = te_mon_dollarised value = 0 } remove_variable = "
                         "te_mon_dollarised_quiet_months te_mon_effect_new_currency = yes")

    def test_it_runs_after_the_update_under_the_full_system(self):
        hook = block(read("common/on_actions/te_monetary_on_actions.txt"), "te_monetary_monthly_on_action")
        self.assertRegex(hook, r"te_monetary_monthly_update = yes .* limit = \{ te_mon_full_system = yes \} "
                               r"te_mon_credibility_monthly = yes")

    def test_a_revolutions_winner_keeps_both(self):
        cw = read("common/scripted_effects/te_monetary_civil_war_effects.txt")
        for var in ("te_mon_cred_stock", "te_mon_dollarised_quiet_months"):
            with self.subTest(var=var):
                self.assertIn(f"te_mon_cw_take = {{ VAR = {var} }}", cw)


if __name__ == "__main__":
    unittest.main()
