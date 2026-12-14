"""Regional blocs' directives (2026-12-11, step 3 of the agreed spending and Authority design,
https://claude.ai/artifact/3GFhzEiztR82iK75U3GAdW; docs/systems/mod_systems/private_actors.md § Regional Blocs,
"Directives"): four decrees, each at a bloc's seat, whose Authority is the decree's own cost, and whose effects are
read bloc-wide off te_rb_dir."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators" / "data"))
import rb_weights  # noqa: E402

DECREES = ROOT / "common" / "decrees" / "te_rb_decrees.txt"
EFFECTS = ROOT / "common" / "scripted_effects" / "te_rb_effects.txt"
TRIGGERS = ROOT / "common" / "scripted_triggers" / "te_rb_triggers.txt"
VALUES = ROOT / "common" / "script_values" / "te_rb_hold_values.txt"
SGUIS = ROOT / "common" / "scripted_guis" / "te_rb_sguis.txt"
MODIFIERS = ROOT / "common" / "static_modifiers" / "extra_modifiers.txt"
CUSTOM = ROOT / "common" / "customizable_localization" / "te_pa_custom_loc.txt"
GUI = ROOT / "gui" / "te_pa_ca.gui"
LOC_DIR = ROOT / "localization" / "english"

DIRS = [(1, "pat", "patronage"), (2, "dev", "development"), (3, "com", "commissioner"), (4, "gar", "garrison")]
COSTS = {"pat": 50, "dev": 75, "com": 100, "gar": 100}


def read(path):
    return path.read_text(encoding="utf-8-sig")


def block(text, name):
    m = re.search(r"(?m)^" + re.escape(name) + r" = \{\n(.*?)\n\}", text, re.S)
    assert m, name
    return m.group(1)


def loc_keys():
    keys = set()
    for p in LOC_DIR.glob("*.yml"):
        keys.update(re.findall(r"(?m)^ (\w+):", read(p)))
    return keys


class DecreeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dec = read(DECREES)

    def test_each_is_a_seat_decree_at_the_agreed_cost(self):
        for _, d, name in DIRS:
            with self.subTest(directive=name):
                body = block(self.dec, f"decree_te_rb_{name}")
                self.assertIn(f"cost = {COSTS[d]}", body)
                self.assertEqual(rb_weights.value(f"dir_{d}_cost"), COSTS[d])
                self.assertIn(f"te_rb_dir_seat_fits = {{ D = {d} }}", body)
                # the AI issues them from te_rb_ai_quarter, never from the engine's decree weights
                self.assertRegex(body, r"ai_weight = \{\s*value = 0\s*\}")

    def test_the_seat_and_the_fit(self):
        trig = read(TRIGGERS)
        seat = block(trig, "te_rb_dir_seat_fits")
        self.assertIn("has_variable = te_rb_is_anchor", seat)
        self.assertIn("te_pa_on = yes", seat)
        for n in range(1, 6):
            self.assertIn(f"owner.var:te_rb_b{n} ?= {{ te_rb_dir_fits_$D$ = yes }}", seat)
        self.assertIn("has_variable = te_pa_pv_apg", block(trig, "te_rb_dir_fits_com"))
        gar = block(trig, "te_rb_dir_fits_gar")
        self.assertIn("te_rb_mr_on = yes", gar)
        self.assertIn("te_rb_dir_gar_lev", gar)
        self.assertIn("var:te_rb_dir ?= 3", block(trig, "te_rb_lb_bars_mr"))


class EffectsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fx = read(EFFECTS)
        cls.sv = read(VALUES)

    def test_the_agreed_figures(self):
        want = {"dir_pat_rest": 10, "dir_pat_fade": 0.05, "dir_pat_lev": 5, "dir_dev_build": 0.1, "dir_dev_favor": 1.5,
                "dir_dev_aim": 0.5, "dir_dev_rival": 0.25, "dir_com_lev": 15, "dir_com_rba": 20, "dir_com_tax": 0.05,
                "dir_com_griev": 0.25, "dir_gar_rbg": 30, "dir_gar_calm": 0.25, "dir_gar_mr": 0.5,
                "dir_gar_griev": 0.5, "dir_gar_lev": 30}
        for key, val in want.items():
            self.assertEqual(rb_weights.value(key), val, key)

    def test_the_state_modifiers_match_the_weights(self):
        mods = read(MODIFIERS)
        self.assertIn(f"state_construction_mult = {rb_weights.value('dir_dev_build')}", block(mods, "te_rb_dir_dev_states"))
        self.assertIn(f"state_tax_capacity_mult = {rb_weights.value('dir_com_tax')}", block(mods, "te_rb_dir_com_states"))
        self.assertIn(f"state_turmoil_effects_mult = -{rb_weights.value('dir_gar_calm')}",
                      block(mods, "te_rb_dir_gar_states"))
        pulse = block(self.fx, "te_rb_state_pulse")
        for d in ("dev", "com", "gar"):
            with self.subTest(directive=d):
                self.assertIn(f"remove_modifier_if_exists_effect = {{ MODIFIER = te_rb_dir_{d}_states }}", pulse)
                self.assertIn(f"add_modifier = {{ name = te_rb_dir_{d}_states }}", pulse)
        self.assertIn("add_modifier = { name = te_rb_noncompliance multiplier = te_rb_dir_gar_mr }", pulse)

    def test_the_bloc_reads(self):
        self.assertIn("var:te_rb_lev_dir", block(self.sv, "te_rb_lev_raw"))
        self.assertIn("te_rb_lev_dir_value", block(self.fx, "te_rb_lev_write"))
        self.assertIn("te_rb_dir_com_rba", block(self.sv, "te_pa_ct_rba_pv_value"))
        self.assertIn("te_rb_dir_gar_rbg", block(self.sv, "te_pa_ct_rbg_pv_value"))
        self.assertIn("te_rb_dir_favor_factor", self.sv.split("te_rb_pm_favor_value = ", 1)[1].split("\n", 1)[0])
        self.assertIn("te_rb_dir_aim2_factor", self.sv.split("te_rb_p_aim2 = ", 1)[1].split("\n", 1)[0])
        # Federal Patronage, at the bloc's own turn: Grievance's second fade and Favor's drift to its higher level
        turn = block(self.fx, "te_rb_turn")
        self.assertIn("change_variable = { name = te_pa_griev multiply = te_rb_dir_pat_keep }", turn)
        self.assertIn("te_pa_favor_set = { BY = te_rb_dir_pat_drift_value WHY = earned }", turn)
        self.assertIn("te_rb_dir_pat_fade", block(self.sv, "te_rb_dir_pat_keep"))
        self.assertIn("te_rb_dir_pat_level = { value = te_pa_fv_rest_value add = te_rb_dir_pat_rest }", self.sv)

    def test_it_is_synced_moved_and_ended(self):
        self.assertIn("te_rb_dir_sync = yes", block(self.fx, "te_rb_quarter"))
        move = block(self.fx, "te_rb_anchor_move")
        self.assertLess(move.index("te_rb_dir_sync = yes"), move.index("te_rb_dir_strip = yes"))
        self.assertTrue(move.rstrip().endswith("te_rb_dir_put = yes"))
        self.assertIn("te_rb_dir_strip = yes", block(self.fx, "te_rb_end"))
        self.assertIn("change_variable = { name = te_pa_griev multiply = te_rb_dir_pat_keep }", block(self.fx, "te_rb_turn"))
        self.assertIn("te_rb_dir_ai = yes", block(self.fx, "te_rb_quarter"))
        self.assertIn("NOT = { has_global_variable = te_rb_sc_dir_done }", block(self.fx, "te_rb_self_checks"))
        strip = block(self.fx, "te_rb_dir_strip")
        for _, _, name in DIRS:
            self.assertIn(f"remove_decree = decree_te_rb_{name}", strip)
            self.assertIn(f"add_decree = decree_te_rb_{name}", block(self.fx, "te_rb_dir_put"))

    def test_the_ledger_lines(self):
        custom = read(CUSTOM)
        for v in range(729, 735):
            with self.subTest(verb=v):
                self.assertIn(f"VERB = {v}", self.fx)
                self.assertIn(f"localization_key = te_pa_ledger_verb_{v}", custom)


class PageTest(unittest.TestCase):
    def test_the_buttons_and_their_text(self):
        sguis = read(SGUIS)
        gui = read(GUI)
        keys = loc_keys()
        for n, d, name in DIRS:
            with self.subTest(directive=name):
                body = block(sguis, f"te_rb_dir_{d}_sgui")
                self.assertIn("saved_scopes = { te_pa_row }", body)
                self.assertIn("ai_is_valid = { always = no }", body)
                self.assertIn(f"te_rb_can_dir = {{ D = {d} }}", body)
                self.assertIn(f"te_rb_dir_issue = {{ D = {n} COST = te_rb_dir_{d}_cost }}", body)
                self.assertIn(f"GetScriptedGui('te_rb_dir_{d}_sgui')", gui)
                for key in (f"decree_te_rb_{name}", f"decree_te_rb_{name}_desc", f"te_rb_dir_{d}_effects",
                            f"te_rb_dir_{d}_btn", f"te_rb_dir_{d}_btn_tt", f"te_rb_dir_{d}_does_tt",
                            f"te_rb_dir_auth_{d}_tt", f"te_rb_dir_fits_{d}_tt"):
                    self.assertIn(key, keys)
        self.assertIn("te_rb_dir_withdraw = yes", block(sguis, "te_rb_dir_withdraw_sgui"))
        for key in ("te_pa_ca_rb_dir_head", "te_pa_ca_rb_dir", "te_pa_ca_rb_dir_tt", "te_pa_ca_rb_dir_none",
                    "te_pa_ca_rb_dir_none_tt", "te_rb_dir_one_tt", "te_rb_dir_seat_tt", "te_rb_dir_none_tt"):
            self.assertIn(key, keys)

    def test_the_row_carries_it(self):
        fx = read(EFFECTS)
        self.assertIn("FROM = te_rb_dir TO = te_pa_r_rb_dir", fx)
        self.assertIn("FROM = te_rb_lev_dir TO = te_pa_r_rb_lev_dir", fx)


if __name__ == "__main__":
    unittest.main()
