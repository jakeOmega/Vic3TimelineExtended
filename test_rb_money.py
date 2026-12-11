"""Regional blocs' public money (2026-12-11, step 1 of the agreed spending design,
https://claude.ai/artifact/3GFhzEiztR82iK75U3GAdW; docs/systems/mod_systems/private_actors.md § Regional Blocs,
"Public money"): what a bloc's states pay in against what national spending puts back, measured at the yearly
refresh and shown on the bloc's page. Nothing reads it yet; step 2 adds the effects."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators" / "data"))
import rb_weights  # noqa: E402

EFFECTS = ROOT / "common" / "scripted_effects" / "te_rb_effects.txt"
VALUES = ROOT / "common" / "script_values" / "te_rb_hold_values.txt"
GUI = ROOT / "gui" / "te_pa_ca.gui"
LOC = ROOT / "localization" / "english" / "te_miscellaneous_l_english.yml"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def block(text, name):
    m = re.search(r"(?m)^" + re.escape(name) + r" = \{\n(.*?)\n\}", text, re.S)
    assert m, name
    return m.group(1)


class WeightsTest(unittest.TestCase):
    def test_the_agreed_figures(self):
        want = {"pm_w_gov": 1.0, "pm_w_other": 0.75, "pm_w_monument": 0.5, "pm_decay": 0.8, "pm_stock": 0.7,
                "pm_fis_mult": 0.9, "pm_rcl_mult": 1.05, "pm_blk_add": 0.25, "pm_min_share": 0.05}
        for key, val in want.items():
            self.assertEqual(rb_weights.value(key), val, key)


class MeasureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fx = read(EFFECTS)
        cls.sv = read(VALUES)

    def test_states_then_blocs_then_the_store(self):
        body = block(self.fx, "te_rb_refresh")
        self.assertLess(body.index("te_rb_profile_all = yes"), body.index("te_rb_pm_states = yes"))
        self.assertLess(body.index("DO = te_rb_pm_bloc"), body.index("DO = te_rb_store"))

    def test_growth_is_against_the_last_refresh_and_never_a_negative_backlog(self):
        body = block(self.fx, "te_rb_pm_states")
        self.assertIn("subtract = var:te_rb_pm_last", body)
        self.assertIn("multiply = te_rb_pm_decay", body)
        self.assertRegex(body, r"var:te_rb_pm_rec < 0 \}\s*set_variable = \{ name = te_rb_pm_rec value = 0 \}")

    def test_a_state_that_changes_hands_starts_again(self):
        body = block(self.fx, "te_rb_state_clear")
        for var in ("te_rb_pm_pub", "te_rb_pm_last", "te_rb_pm_grow", "te_rb_pm_rec"):
            self.assertIn("VAR = %s }" % var, body)

    def test_the_stock_counts_staffed_government_funded_levels(self):
        body = block(self.sv, "te_rb_pm_pub_value")
        self.assertIn("is_government_funded = yes", body)
        self.assertIn("multiply = occupancy", body)
        own = block(self.sv, "te_rb_pm_own_value")
        self.assertIn("is_government_funded = no", own)
        self.assertIn("multiply = country_ownership_fraction", own)

    def test_the_fiscal_grants_move_what_it_pays_in(self):
        body = block(self.sv, "te_rb_pm_c_value")
        for name in ("te_pa_pv_fis", "te_rb_fc_on", "te_pa_pv_rcl", "te_pa_pv_ufm"):
            self.assertIn(name, body)
        self.assertIn("te_pa_pv_blk", block(self.sv, "te_rb_pm_s_value"))


class PageTest(unittest.TestCase):
    def test_every_figure_the_page_reads_is_copied_to_the_row(self):
        fx = read(EFFECTS)
        copy = block(fx, "te_rb_ca_row_copy")
        shown = set(re.findall(r"te_pa_r_rb_pm_\w+", read(LOC))) | set(re.findall(r"te_pa_r_rb_pm_\w+", read(GUI)))
        self.assertTrue(shown)
        for field in shown:
            self.assertIn("TO = %s }" % field, copy, field)

    def test_the_card_sits_after_what_it_does_to_us(self):
        gui = read(GUI)
        self.assertLess(gui.index("\t\t\tte_pa_ca_page_rb_fx = {"), gui.index("\t\t\tte_pa_ca_page_rb_money = {"))

    def test_each_state_shows_its_real_taxes_and_spending(self):
        loc = read(LOC)
        self.assertIn("$te_pa_ca_rb_state_money_tt$", loc)
        self.assertIn("State.GetTaxationRevenue", loc)
        self.assertIn("State.GetGovernmentExpenses", loc)


if __name__ == "__main__":
    unittest.main()
