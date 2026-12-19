"""Safe-haven inflow (Banking proposal item 4).

Flight from a distressed sovereign already moves its own exchange rate (te_mon_fx_term_premium).
te_monetary_refresh_safe_haven sends that money to the havens: the GDP-weighted sum of every
non-haven's positive cyclical premium, at the flight term's 1.5 points per pp, over the havens'
GDP, to a cap. The share is one term in the exchange-rate target and one declared modifier on the
banking entry (a lower premium, some bubble pressure).
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(rel):
    return re.sub(r"#.*", "", (ROOT / rel).read_text(encoding="utf-8-sig"))


def block(text, name):
    m = re.search(rf"(?m)^{name} = \{{", text)
    assert m, name
    depth, i = 0, m.end() - 1
    for j in range(i, len(text)):
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return re.sub(r"\s+", " ", text[i + 1:j]).strip()
    raise AssertionError(name)


def constant(text, name):
    return float(re.search(rf"(?m)^{name} = \{{ value = ([\d.]+) \}}", text).group(1))


VALUES = read("common/script_values/te_monetary_fx_script_values.txt")
EFFECTS = read("common/scripted_effects/te_monetary_fx_effects.txt")
TRIGGERS = read("common/scripted_triggers/te_monetary_triggers.txt")
STATIC = read("common/static_modifiers/extra_modifiers.txt")
ENTRY = read("common/journal_entries/je_banking.txt")


class TermTest(unittest.TestCase):
    def test_the_target_adds_the_haven_term(self):
        self.assertIn("add = te_mon_fx_term_premium add = te_mon_fx_term_haven", block(VALUES, "te_mon_fx_target_value"))

    def test_the_term_reads_the_inflow_and_is_zero_without_it(self):
        self.assertEqual(block(VALUES, "te_mon_fx_term_haven"),
                         "value = 0 if = { limit = { te_mon_fx_floats = yes has_variable = te_mon_haven_inflow } "
                         "add = var:te_mon_haven_inflow }")

    def test_the_inflow_conserves_the_flight_at_its_own_weight(self):
        body = block(VALUES, "te_mon_haven_inflow_value")
        self.assertIn("add = global_var:te_mon_flight_gdp_m multiply = te_mon_fx_premium_weight "
                      "divide = global_var:te_mon_haven_gdp_m max = te_mon_fx_haven_cap", body)
        self.assertEqual(block(VALUES, "te_mon_flight_weighted"),
                         "value = te_mon_world_rate_weight multiply = var:te_premium_cyclical")

    def test_the_figures(self):
        self.assertEqual(constant(VALUES, "te_mon_fx_haven_cap"), 10)
        self.assertEqual(constant(VALUES, "te_mon_haven_premium_max"), 1)
        # A tenth of the world's GDP at a 2pp premium, the havens two fifths of it: 0.75 points.
        weight = constant(VALUES, "te_mon_fx_premium_weight")
        self.assertAlmostEqual(min(0.1 * 2 * weight / 0.4, 10), 0.75)


class PassTest(unittest.TestCase):
    def setUp(self):
        self.body = block(EFFECTS, "te_monetary_refresh_safe_haven")

    def test_it_zeroes_last_months_havens_before_it_sums(self):
        self.assertLess(self.body.index("set_variable = { name = te_mon_haven_inflow value = 0 }"),
                        self.body.index("change_global_variable = { name = te_mon_flight_gdp_m"))

    def test_a_haven_is_never_also_a_source(self):
        source = self.body[self.body.index("var:te_premium_cyclical > 0"):]
        self.assertIn("te_mon_is_safe_haven = no", source[:200])

    def test_it_runs_after_the_world_gdp_under_the_full_system(self):
        hook = block(read("common/on_actions/te_monetary_on_actions.txt"), "te_monetary_world_monthly_on_action")
        self.assertRegex(hook, r"limit = \{ te_mon_full_system = yes \}.*te_monetary_refresh_anchored_gdp = yes "
                               r"te_monetary_refresh_safe_haven = yes")

    def test_a_haven_is_a_great_power_with_its_own_undistressed_money(self):
        body = block(TRIGGERS, "te_mon_is_safe_haven")
        for line in ("country_rank >= rank_value:great_power", "te_mon_is_command = no", "te_mon_is_anchored = no",
                     "te_mon_is_dollarised = no", "var:te_premium_cyclical < te_mon_haven_premium_max",
                     "te_banking_cycle_running = yes banking_cycle_is_recession = yes"):
            with self.subTest(line=line):
                self.assertIn(line, body)


class EntryTest(unittest.TestCase):
    def test_the_modifier(self):
        self.assertEqual(block(STATIC, "banking_safe_haven_inflow"),
                         "icon = gfx/interface/icons/timed_modifier_icons/modifier_coins_positive.dds "
                         "country_risk_premium_add = -0.001 country_bubble_pressure_monthly_add = 0.05")

    def test_the_entry_declares_it_from_the_inflow(self):
        flat = re.sub(r"\s+", " ", ENTRY)
        self.assertIn("modifier = banking_safe_haven_inflow value = { value = 0 if = { limit = { te_mon_full_system = yes "
                      "has_variable = te_mon_haven_inflow has_variable = finance_cycle_value } "
                      "add = var:te_mon_haven_inflow } }", flat)

    def test_the_exchange_rate_tooltip_lists_the_term(self):
        loc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        line = next(ln for ln in loc.splitlines() if ln.startswith(" banking_dash_mon_fx_tt:"))
        self.assertIn("ScriptValue('te_mon_fx_term_haven')", line)


if __name__ == "__main__":
    unittest.main()
