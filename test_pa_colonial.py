"""Private Actors: the colonial hooks, step 1 (the systems-integration scoping's colonial points 1, 2 and 5; the owner's
go-ahead, 2026-12-11; docs/systems/mod_systems/private_actors.md § The Colonial Empire).

Each quarter every firm and organization's share of the Colonial Empire's stability bar is kept on it (te_pa_ce_term,
te_pa_ce_side) and summed on its country (te_pa_ce_ind, te_pa_ce_imp), which the bar's two leaves read. Pinned here:

- the imperial side is read off the parsed ideologies, the movements' own and their leaders' (te_pa_gen_org_imperial);
- the quarter's wiring: the sums zeroed before the walks, each firm and organization adding, held to the caps after;
- the bar's two lines, the widget's row and each actor page's line (the rule for every hook: both ends);
- the drain's arithmetic, against the script's constants.

Run: .venv/bin/python -m pytest test_pa_colonial.py -q
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import private_actors_config as cfg  # noqa: E402


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8-sig")


def body(relative: str, name: str) -> str:
    return read(relative).split(f"\n{name} = {{", 1)[1].split("\n}", 1)[0]


def constant(name: str) -> float:
    return float(re.search(rf"(?m)^{name} = (-?[\d.]+)$", read("common/script_values/te_pa_ce_values.txt")).group(1))


def loc() -> dict:
    out = {}
    for path in (ROOT / "localization" / "english").glob("*.yml"):
        out.update(dict(re.findall(r'^ ([\w.]+):\d* "(.*)"', path.read_text(encoding="utf-8-sig"), re.M)))
    return out


CORE = "common/scripted_effects/te_pa_core_effects.txt"
CE = "common/scripted_effects/te_pa_ce_effects.txt"
OC = "common/scripted_effects/te_pa_orgv_c_effects.txt"


class ImperialTest(unittest.TestCase):
    def test_the_imperial_types(self):
        text = body("common/script_values/te_pa_gen_values.txt", "te_pa_gen_org_imperial")
        types = set(re.findall(r"is_political_movement_type = (\w+)", text))
        # the jingoist leader's movements, the pro-slavery movement's colonial ideology, the modernizers' plutocrats
        self.assertEqual(types, {"movement_reactionary", "movement_cultural_majority", "movement_bonapartist",
                                 "movement_meiji_restorationist", "movement_cossack", "movement_pro_slavery",
                                 "movement_modernizer"})
        self.assertEqual(cfg.CE_IMPERIAL_LAWS, ("law_colonial_exploitation", "law_colonial_resettlement"))


class WiringTest(unittest.TestCase):
    def test_the_quarter(self):
        quarter = body(CORE, "te_pa_quarter")
        start, firm = quarter.index("set_variable = { name = te_pa_ce_ind_acc value = 0 }"), quarter.index("set_variable = { name = te_pa_ce_side value = 3 }")
        end = quarter.index("te_pa_ce_end = yes")
        self.assertLess(start, quarter.rfind("every_company = {", 0, firm))
        self.assertLess(start, firm)
        self.assertLess(quarter.index("te_pa_ca_quarter = yes"), end)
        ma = body("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_quarter_one")
        self.assertLess(ma.index("te_pa_ce_org_add = yes"), ma.rindex("te_pa_row_sync = yes"))
        self.assertIn("remove_variable = te_pa_ce_ind", body(CORE, "te_pa_teardown"))

    def test_the_row_copy_beside_the_policies(self):
        text = read(CORE)
        self.assertEqual(text.count("te_pa_ce_row_copy = yes"), 2, "the firm's and the organization's syncs")
        for m in re.finditer(r"te_pa_ce_row_copy = yes", text):
            self.assertIn("te_pa_gen_ps_row_copy = yes", text[m.start() - 80:m.start()])

    def test_the_sums_are_capped(self):
        end = body(CE, "te_pa_ce_end")
        self.assertIn("min = te_pa_ce_ind_min max = 0", end)
        self.assertIn("min = 0 max = te_pa_ce_imp_cap", end)
        self.assertEqual(constant("te_pa_ce_ind_min"), -1)
        self.assertEqual(constant("te_pa_ce_imp_cap"), 0.5)

    def test_the_culture_is_read_at_the_turn(self):
        # the organizations' identity rule: the people are read only as a test's value, at the turn
        turn = body("common/scripted_effects/te_pa_orgv_c_effects.txt", "te_pa_orgv_c_turn")
        self.assertIn("te_pa_gen_org_people = 1", turn)
        read_ = body("common/scripted_effects/te_pa_orgv_c_effects.txt", "te_pa_orgv_c_turn")
        self.assertIn("is_homeland = scope:te_pa_orgv_mv.culture", read_)
        self.assertIn("te_jmap_ce_colony = yes", read_)
        self.assertIn("te_pa_ce_col_people", cfg.MA_MIRROR_FIELDS)
        for field in ("te_pa_ce_term", "te_pa_ce_side"):
            self.assertIn(field, cfg.MA_DERIVED_FIELDS)


class BarTest(unittest.TestCase):
    VALUES = "common/script_values/colonial_empire_values.txt"

    def test_two_lines_on_the_bar(self):
        bar = read("common/scripted_progress_bars/extra_progress_bars.txt")
        for leaf, key in (("independence_orgs", "colonial_independence_orgs_tt"),
                          ("colonial_interest", "colonial_colonial_interest_tt")):
            self.assertIn(f'desc = "{key}"\n\t\t\tvalue = owner.colonial_stability_term_{leaf}', bar)
            self.assertIn(key, loc())
        self.assertLess(bar.index("colonial_stability_term_colonial_interest"), bar.index("colonial_drift_cap_tt"))

    def test_the_leaves_and_the_group(self):
        self.assertIn("value = te_pa_ce_ind_country", body(self.VALUES, "colonial_stability_term_independence_orgs"))
        self.assertIn("value = te_pa_ce_imp_country", body(self.VALUES, "colonial_stability_term_colonial_interest"))
        group = body(self.VALUES, "colonial_stability_drift_actors")
        self.assertIn("colonial_stability_term_independence_orgs", group)
        self.assertIn("colonial_stability_term_colonial_interest", group)
        for total in ("colonial_stability_drift_uncapped", "colonial_stability_drift_uncapped_display"):
            self.assertIn("add = colonial_stability_drift_actors", body(self.VALUES, total))

    def test_the_widget_row(self):
        gui = read("gui/journal_entry_widgets/colonial_empire_widget.gui")
        self.assertIn('text = "je_colonial_empire_drift_actors"', gui)
        self.assertIn('tooltip = "je_colonial_empire_drift_actors_tt"', gui)


class ActorSideTest(unittest.TestCase):
    def test_each_page_draws_its_line(self):
        movement = read("gui/te_pa_movement.gui")
        for side, tt in ((1, "te_pa_ce_line_ind_tt"), (2, "te_pa_ce_line_imp_tt")):
            self.assertIn(f"GetVariableValue('te_pa_r_ce_side'), '(CFixedPoint){side}' )", movement)
            self.assertIn(f'tooltip = "{tt}"', movement)
        window = read("gui/te_pa_window.gui")
        self.assertEqual(window.count('tooltip = "te_pa_ce_line_firm_tt"'), 2, "the summary and the details")
        keys = loc()
        self.assertIn("te_pa_r_ce_term", keys["te_pa_ce_line"])
        for name in ("te_pa_ce_ind_militant", "te_pa_ce_ind_underground", "te_pa_ce_ind_armed"):
            self.assertIn(f"ScriptValue('{name}')", keys["te_pa_ce_line_ind_tt"])


class DrainTest(unittest.TestCase):
    """te_pa_ce_ind_value, modelled: nothing while Moderate; by stage, half at strength 0, full at 100."""

    def model(self, stage: int, strength: float) -> float:
        if stage < 2:
            return 0.0
        base = {2: constant("te_pa_ce_ind_militant"), 3: constant("te_pa_ce_ind_underground"),
                4: constant("te_pa_ce_ind_armed")}[min(stage, 4)]
        floor = constant("te_pa_ce_ind_floor")
        factor = min(max(strength / 100, 0), 1) * (1 - floor) + floor
        return -base * factor

    def test_readings(self):
        for stage, strength, want in ((1, 100, 0), (2, 100, -0.1), (2, 0, -0.05), (3, 50, -0.15), (4, 100, -0.4),
                                      (4, 0, -0.2)):
            with self.subTest(stage=stage, strength=strength):
                self.assertAlmostEqual(self.model(stage, strength), want)

    def test_the_script_has_the_models_shape(self):
        text = body("common/script_values/te_pa_ce_values.txt", "te_pa_ce_ind_value")
        self.assertIn("limit = { te_pa_v_stage >= 2 }", text)
        self.assertIn("multiply = te_pa_ce_strength_factor", text)
        self.assertIn("multiply = -1", text)
        factor = body("common/script_values/te_pa_ce_values.txt", "te_pa_ce_strength_factor")
        self.assertIn("add = te_pa_ce_ind_floor", factor)



class ProgrammesTest(unittest.TestCase):
    """Colonial step 2 (the scoping doc's colonial points 2 and 3): the three programmes as standing policy toward
    the actors. Assimilation and the firms' stances are policy-stance rows scaled by the level; the Garrison's
    Exposure and the Investment's second Grievance fade act on independence organizations directly."""

    ROWS = {"colonial_investment": "colonial_invest_strength", "colonial_assimilation": "colonial_assim_strength",
            "colonial_garrison": "colonial_garrison_strength"}

    def rows(self):
        return {row.id: row for row in cfg.POLICY_STANCES if row.system == "colonial_empire"}

    def test_the_three_rows(self):
        rows = self.rows()
        self.assertEqual(set(rows), set(self.ROWS))
        for rid, scale in self.ROWS.items():
            self.assertEqual(rows[rid].scale, scale)
        signs = {rid: {(k, key): w for k, key, w in row.terms} for rid, row in rows.items()}
        # Investment for, Assimilation neutral (no firm term), Garrison mixed: for under threat, against otherwise
        self.assertEqual(signs["colonial_investment"], {("flag", "colonial_firm"): 2})
        self.assertEqual(signs["colonial_assimilation"], {("flag", "independence"): -2})
        self.assertEqual(signs["colonial_garrison"], {("flag", "colonial_firm_threatened"): 1,
                                                      ("flag", "colonial_firm_safe"): -1,
                                                      ("flag", "independence"): -1})

    def test_flags_read_the_side_the_quarter_wrote(self):
        self.assertIn("var:te_pa_ce_side ?= 1", cfg.PS_FLAGS["independence"][1])
        self.assertIn("var:te_pa_ce_side ?= 3", cfg.PS_FLAGS["colonial_firm"][1])
        self.assertIn("te_pa_ce_ind_hid_n", cfg._CE_THREAT)
        self.assertIn(cfg._CE_THREAT, cfg.PS_FLAGS["colonial_firm_threatened"][1])
        self.assertIn(f"NOT = {{ {cfg._CE_THREAT} }}", cfg.PS_FLAGS["colonial_firm_safe"][1])

    def test_the_stance_is_scaled_by_the_level(self):
        values = read("common/script_values/te_pa_gen_values.txt")
        for rid, scale in self.ROWS.items():
            text = body("common/script_values/te_pa_gen_values.txt", f"te_pa_gen_ps_{rid}")
            self.assertIn(f"owner ?= {{ multiply = {scale} }}", text)
            self.assertIn(f"add = te_pa_gen_ps_s_{rid}", text)
        self.assertIn("\nte_pa_gen_ps_s_colonial_investment = {", values)

    def test_in_force_needs_the_entry(self):
        for name in ("te_pa_ce_invest_on", "te_pa_ce_garrison_on", "te_pa_ce_assim_on"):
            text = body("common/scripted_triggers/te_pa_ce_triggers.txt", name)
            self.assertIn("has_journal_entry = je_colonial_empire", text)
            self.assertIn(">= 1", text)

    def test_the_hidden_count(self):
        start = body(CORE, "te_pa_quarter")
        self.assertIn("te_pa_ce_ind_hid_acc value = 0", start)
        add = body(CE, "te_pa_ce_org_add")
        self.assertIn("limit = { te_pa_v_stage >= 3 }", add)
        self.assertIn("name = te_pa_ce_ind_hid_n value = var:te_pa_ce_ind_hid_acc", body(CE, "te_pa_ce_end"))
        self.assertIn("remove_variable = te_pa_ce_ind_hid_n", body(CORE, "te_pa_teardown"))

    def test_garrison_exposure(self):
        expose = body("common/script_values/te_pa_osa_values.txt", "te_pa_org_expose_value")
        self.assertIn("add = te_pa_osa_expose_garrison_term", expose)
        self.assertLess(expose.index("te_pa_osa_expose_garrison_term"), expose.index("min = 0"))
        term = body("common/script_values/te_pa_osa_values.txt", "te_pa_osa_expose_garrison_term")
        self.assertIn("var:te_pa_ce_side ?= 1", term)
        self.assertIn("te_pa_ce_garrison_on = yes", term)
        self.assertIn("\nte_pa_ce_garrison_expose = 5\n", read("common/script_values/te_pa_osa_values.txt"))

    def test_investment_fade_at_the_turn(self):
        turn = body("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_turn")
        self.assertLess(turn.index("te_pa_griev_fade_year = yes"), turn.index("var:te_pa_ce_side ?= 1"))
        fade = body("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_turn")
        self.assertIn("var:te_pa_ce_side ?= 1", fade)
        self.assertIn("multiply = te_pa_ce_invest_keep", fade)
        # the full programme nearly doubles the shared 5% fade (0.95 x 0.95: 9.75% a year), so a Grievance of 10 is
        # about 3.6 after ten years against 6.0 without it
        full = constant("te_pa_ce_invest_fade")
        self.assertEqual(full, 0.05)
        self.assertAlmostEqual(10 * (0.95 * (1 - full)) ** 10, 3.58, places=2)

    def test_both_ends_show_it(self):
        keys = loc()
        for prog, rid in (("invest", "colonial_investment"), ("garrison", "colonial_garrison"),
                          ("assimilation", "colonial_assimilation")):
            self.assertIn(f"$te_pa_gen_ps_sys_{rid}$", keys[f"je_colonial_empire_tt_{prog}"])
        self.assertIn("$te_pa_ce_prog_garrison_sys$", keys["je_colonial_empire_tt_garrison"])
        self.assertIn("$te_pa_ce_prog_invest_sys$", keys["je_colonial_empire_tt_invest"])
        ind = keys["te_pa_ce_line_ind_tt"]
        self.assertIn("te_pa_ce_garrison_expose_now", ind)
        self.assertIn("te_pa_ce_invest_fade_now", ind)
        self.assertIn("te_pa_ce_garrison_expose", keys["te_pa_osa_expose_tt"])
        self.assertIn("te_pa_ps_sys_tail_level", keys["te_pa_gen_ps_sys_colonial_garrison"])


class ExitTest(unittest.TestCase):
    """Colonial step 3a, the neocolonial exit: at a peaceful release (decol_path_legacy) a firm's holdings in the
    states the new country took are kept as concessions there, under Neocolonialism on the vanilla treaty."""

    def test_called_from_the_peaceful_release_alone(self):
        legacy = body("common/scripted_effects/decolonization.txt", "decol_path_legacy")
        self.assertTrue(legacy.rstrip().endswith("te_pa_ce_exit = yes"))
        self.assertNotIn("te_pa_ce_exit", body("common/scripted_effects/decolonization_war_effects.txt",
                                                "decol_iw_aftermath_bloody"))

    def test_gated_by_the_rule(self):
        self.assertIn("te_pa_on = yes", body(CE, "te_pa_ce_exit"))

    def test_the_four_holdings(self):
        exit_ = body(CE, "te_pa_ce_exit")
        holds = body("common/scripted_triggers/te_pa_ce_triggers.txt", "te_pa_ce_exit_holds")
        for var in ("te_pa_hq_state", "te_pa_seat", "te_pa_found_state", "te_pa_town_state"):
            self.assertIn(f"te_pa_ce_exit_at = {{ HOLD = {var} }}", exit_)
            self.assertIn(f"var:{var} ?= {{ owner ?= scope:te_pa_ce_new }}", holds)
        # the flag that sets the start and the line is taken off again, and the opening costs nothing
        self.assertLess(exit_.index("set_variable = te_pa_ce_exiting"), exit_.index("te_pa_ce_exit_at"))
        self.assertIn("remove_variable = te_pa_ce_exiting", exit_)
        self.assertIn("name = te_pa_cn_open_paid value = 0", exit_)

    def test_one_a_state_where_a_slot_is_free(self):
        at = body(CE, "te_pa_ce_exit_at")
        for test in ("owner ?= scope:te_pa_ce_new", "te_pa_cn_free_slot = yes",
                     "NOT = { te_pa_cn_slot_of = { N = 1 } }", "NOT = { te_pa_cn_slot_of = { N = 2 } }"):
            self.assertIn(test, at)
        self.assertIn("te_pa_cn_open = yes", at)

    def test_the_treaty_under_neocolonialism(self):
        exit_ = body(CE, "te_pa_ce_exit")
        treaty = exit_.index("impose_neocolonial_investment_trade_treaty")
        self.assertLess(treaty, exit_.index("every_company"))  # signed before the openings read the basis
        self.assertIn("has_law = law_type:law_neocolonialism", exit_)
        self.assertIn("NOT = { te_pa_cn_rights_own = { HOST = scope:te_pa_ce_new HOME = scope:decolonizing_parent } }",
                      exit_)
        self.assertIn("FIRST = scope:decolonizing_parent", exit_)
        self.assertIn("SECOND = scope:te_pa_ce_new", exit_)

    def test_the_start_and_the_line(self):
        self.assertIn("\nte_pa_ce_exit_str = 30\n", read("common/script_values/te_pa_ce_values.txt"))
        start = body("common/script_values/te_pa_abroad_values.txt", "te_pa_cn_open_start")
        self.assertIn("has_variable = te_pa_ce_exiting", start)
        self.assertIn("value = te_pa_ce_exit_str", start)
        abroad = "common/scripted_effects/te_pa_abroad_effects.txt"
        self.assertIn("value = te_pa_cn_open_start }", body(abroad, "te_pa_cn_write_new"))
        log = body(abroad, "te_pa_cn_open_log")
        self.assertIn("VERB = 122", log)
        self.assertIn("VERB = 120", log)
        self.assertIn("te_pa_ledger_verb_122", read("common/customizable_localization/te_pa_custom_loc.txt"))
        keys = loc()
        self.assertIn("as a concession", keys["te_pa_ledger_verb_122"])
        self.assertIn("$law_neocolonialism$", keys["te_pa_ce_line_firm_tt"])


class WarTest(unittest.TestCase):
    """Colonial step 3b: an Armed independence organization makes a declaration more likely, its colony the likeliest
    to rise, and fights beside its people's rebels; it is defeated with them or stands down when they go free."""

    def test_the_pool_and_its_cap(self):
        pool = read("common/on_actions/extra_on_actions.txt")
        at = pool.index("add = te_pa_ce_iw_pool_add")
        self.assertLess(pool.rindex("decol_iw_bar_below_40 = yes", 0, at), at)
        self.assertLess(at, pool.index("trigger_event = { id = decolonization_events.70 }", at))
        value = body("common/script_values/te_pa_ce_values.txt", "te_pa_ce_iw_pool_add")
        self.assertIn("te_pa_on = yes", value)
        self.assertIn("max = te_pa_ce_iw_pool_cap", value)
        self.assertEqual((constant("te_pa_ce_iw_pool_each"), constant("te_pa_ce_iw_pool_cap")), (10, 20))

    def test_the_homeland_rises_first(self):
        read_ = body("common/scripted_effects/te_pa_orgv_c_effects.txt", "te_pa_orgv_c_turn")
        self.assertIn("set_variable = { name = te_pa_ce_armed_home days = 400 }", read_)
        self.assertLess(read_.index("te_pa_v_stage >= 4"), read_.index("te_pa_ce_armed_home"))
        order = body("common/script_values/decolonization_war_values.txt", "decol_iw_rise_order")
        self.assertIn("has_variable = te_pa_ce_armed_home", order)
        self.assertIn("add = te_pa_ce_iw_rise_add", order)

    def test_joining(self):
        month = body("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_month")
        self.assertLess(month.index("has_variable = te_pa_ce_iw_rebels"), month.index("te_pa_org_in_uprising = yes"))
        # its two, and the independence war's month's own (te_pa_orgv_c_iw_month's body, written into it)
        self.assertEqual(month.count("NOT = { has_variable = te_pa_ce_iw_rebels }"), 3)
        join = body(OC, "te_pa_orgv_c_iw_join")
        for test in ("country_has_primary_culture = scope:te_pa_org_mv.culture", "is_country_alive = yes",
                     "name = te_pa_org_cw value = 1", "VERB = 446", "change_variable = { name = te_pa_ce_iw_wing"):
            self.assertIn(test, join)
        gate = body("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_month")
        self.assertIn("var:te_pa_ce_side ?= 1", gate)
        self.assertIn("te_pa_v_stage >= 4", gate)
        self.assertIn("te_pa_ce_iw_rebels", cfg.ORG_RECORD_LASTING)

    def test_the_ends(self):
        gate = body("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_month")
        free = gate.index("remove_variable = te_pa_ce_iw_rebels")
        self.assertLess(gate.index("var:te_pa_ce_iw_rebels ?= { is_country_alive = yes }"), free)
        self.assertLess(free, gate.index("te_pa_org_uprising_lost = yes"))
        self.assertIn("var:decol_iw_metropole ?= scope:te_pa_home",
                      body("common/scripted_triggers/te_pa_ce_triggers.txt", "te_pa_ce_iw_fighting"))
        down = body("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_month")
        for test in ("te_pa_org_stage_set = { TO = 1 WHY = 4 }", "te_pa_org_h_zero = { H = arm }",
                     "name = te_pa_griev value = 0", "VERB = 448", "remove_variable = te_pa_org_cw"):
            self.assertIn(test, down)
        lost = body("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_uprising_lost")
        self.assertIn("VERB = 447", lost)
        self.assertIn("VERB = 367", lost)

    def test_the_wing_modifier(self):
        war = "common/scripted_effects/decolonization_war_effects.txt"
        refresh = body(war, "decol_iw_refresh_fighters")
        self.assertIn("multiplier = te_pa_ce_iw_wing_mult", refresh)
        self.assertIn("te_pa_on = yes", refresh)
        clear = body(war, "decol_iw_clear_slot")
        self.assertIn("remove_modifier = te_pa_ce_iw_wing_modifier", clear)
        self.assertIn("remove_variable = te_pa_ce_iw_wing", clear)
        self.assertIn("max = te_pa_ce_iw_wing_cap", body("common/script_values/te_pa_ce_values.txt",
                                                           "te_pa_ce_iw_wing_mult"))
        mod = body("common/static_modifiers/extra_modifiers.txt", "te_pa_ce_iw_wing_modifier")
        self.assertIn("unit_offense_mult = 0.05", mod)
        keys = loc()
        for k in ("te_pa_ce_iw_wing_modifier", "te_pa_ce_iw_wing_modifier_desc", "te_pa_ledger_verb_446",
                  "te_pa_ledger_verb_447", "te_pa_ledger_verb_448"):
            self.assertIn(k, keys)
        self.assertIn("declaration of independence more likely", keys["colonial_independence_orgs_tt"])


if __name__ == "__main__":
    unittest.main()
