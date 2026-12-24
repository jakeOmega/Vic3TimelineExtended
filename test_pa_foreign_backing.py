"""Private Actors: foreign backing, PR 1 (the cross-system scoping's foreign-backing step; design
https://claude.ai/artifact/Dpa8iPpaUoiAAmLrBsvC1C; docs/systems/mod_systems/private_actors.md § Foreign Backing).

Fund a Foreign Organization is covert operation code 18 (its covert wiring is test_covert_op_registry.py's row). Pinned
here, the Private Actors side:

- the month's write from the operation's pulse, and its pick of the organization (best-aligned, a choice kept, the
  switch that starts over);
- the quarter's money and the militancy term `foreign`, both read from one test of a current backing;
- exposure: the mark written before the burn, ledger 477, and the watched operation's 478;
- the page: unexplained income while unknown, the backer once known, the mark's months;
- the record's fields classed for the mirror.

PR 2 adds Undermine (code 19); PR 3 the hegemon's open backing (the programme Sponsor Kindred Organizations) and the
host's Bar Foreign Funding; PR 4 what the foreign-backed mark costs, the AI host and the Year in Brief.

Run: .venv/bin/python -m pytest test_pa_foreign_backing.py -q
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


def loc() -> dict:
    out = {}
    for path in (ROOT / "localization" / "english").glob("*.yml"):
        if path.name.startswith("te_unused"):
            continue
        out.update(dict(re.findall(r'^ ([\w.]+):\d* "(.*)"', path.read_text(encoding="utf-8-sig"), re.M)))
    return out


FB_E = "common/scripted_effects/te_pa_fb_effects.txt"
FB_T = "common/scripted_triggers/te_pa_fb_triggers.txt"
FB_V = "common/script_values/te_pa_fb_values.txt"
CW_E = "common/scripted_effects/covert_warfare_effects.txt"
CW_EV = "events/covert_warfare_events.txt"
ACTIONS = "common/diplomatic_actions/covert_operations.txt"


class OperationTest(unittest.TestCase):
    def test_the_pulse_writes_each_established_operation(self):
        apply = body(CW_E, "covert_ops_apply_all_phase_effects")
        self.assertRegex(apply, r"has_tag = iw_op_fund_org\s*covert_op_is_established = yes\s*\}\s*"
                                r"te_pa_fb_op_month = \{ K = fb VERB = 478 \}")

    def test_the_month_writes_backer_multiplier_and_month(self):
        month = body(FB_E, "te_pa_fb_op_month")
        for line in ("set_variable = { name = te_pa_$K$_by value = root }",
                     "set_variable = { name = te_pa_$K$_mult value = scope:te_pa_fb_m }",
                     "set_variable = { name = te_pa_$K$_month value = te_history_month_index }",
                     "save_scope_value_as = { name = te_pa_fb_m value = covert_op_effect_mult }"):
            self.assertIn(line, month)
        # a gone or taken organization makes it pick again
        self.assertIn("te_pa_fb_pick = { K = $K$ }", month)

    def test_the_action_names_the_best_aligned(self):
        action = read(ACTIONS).split("\ncovert_fund_org_action = {", 1)[1].split("\n}\n", 1)[0]
        self.assertIn("te_pa_on = yes", action.split("possible = {")[0])
        self.assertIn("scope:target_country = { te_pa_fb_has_fundable = yes }", action)
        self.assertIn("scope:iw_new_op = { te_pa_fb_pick = { K = fb } }", action)
        pick = body(FB_E, "te_pa_fb_pick")
        self.assertIn("order_by = te_pa_$K$_score", pick)
        self.assertIn("exists = scope:te_pa_fb_chosen", pick)

    def test_switching_starts_over(self):
        switch = body(FB_E, "te_pa_fb_launch")
        self.assertIn("set_variable = { name = iw_duration value = 0 }", switch)
        self.assertIn("covert_op_refresh_phase = yes", switch)
        self.assertIn("set_variable = { name = iw_fb_org value = scope:te_pa_fb_chosen }", switch)
        # the old organization's record lapses at once
        self.assertIn("te_pa_drop = { VAR = te_pa_$K$_month }", switch)

    def test_fundable_excludes_own_and_others_backed(self):
        t = body(FB_T, "te_pa_fb_fundable")
        self.assertIn("te_pa_osa_live = yes", t)
        self.assertIn("NOT = { owner = root }", t)
        self.assertIn("NOT = { var:te_pa_fb_by = root }", t)
        # never one root undermines (PR 2)
        self.assertIn("var:te_pa_ub_by = root", t)


class QuarterTest(unittest.TestCase):
    def test_money_and_militancy_read_one_test(self):
        q = body(FB_E, "te_pa_fb_quarter")
        self.assertIn("limit = { te_pa_fb_current = yes }", q)
        self.assertIn("te_pa_income = { AMOUNT = te_pa_fb_funds_quarter SRC = other }", q)
        term = body("common/script_values/te_pa_org_values.txt", "te_pa_ml_foreign_value")
        self.assertIn("limit = { te_pa_fb_current = yes }", term)
        self.assertIn("max = te_pa_ml_foreign_max", term)
        self.assertRegex(read("common/script_values/te_pa_org_values.txt"), r"(?m)^te_pa_ml_foreign_max = 12$")
        self.assertIn("foreign", cfg.ORG_MIL_TERMS)

    def test_the_quarter_runs_before_militancy(self):
        q = body("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_quarter_one")
        self.assertLess(q.index("te_pa_fb_quarter = yes"), q.index("te_pa_org_quarter"))

    def test_the_size(self):
        self.assertRegex(read(FB_V), r"(?m)^te_pa_fb_gdp_share = 0\.00025$")
        year = body(FB_V, "te_pa_fb_funds_year")
        for part in ("value = te_pa_ma_home_gdp", "multiply = te_pa_fb_gdp_share", "multiply = var:te_pa_fb_mult"):
            self.assertIn(part, year)


class ExposureTest(unittest.TestCase):
    def test_the_mark_is_written_before_the_burn(self):
        ev = read(CW_EV)
        after = ev[ev.index("covert_warfare.1 = {"):ev.index("covert_warfare.2 = {")]
        mark = after.index("te_pa_fb_exposed = { TARGET = scope:detected_by_country }")
        self.assertLess(mark, after.index("covert_op_burn = { TYPE = fund_org"))
        self.assertIn("var:iw_burned_type_code ?= 18", after[mark - 120:mark])

    def test_exposure_marks_and_logs(self):
        e = body(FB_E, "te_pa_fb_exposed")
        self.assertIn("set_variable = { name = te_pa_fb_marked value = te_pa_fb_marked_until }", e)
        self.assertIn("te_pa_ledger_add = { VERB = 477 KNOWN = 1 }", e)
        self.assertIn("te_pa_l_country value = scope:te_pa_fb_backer", e)
        self.assertRegex(read(FB_V), r"(?m)^te_pa_fb_marked_years = 10$")

    def test_a_watched_operation_is_known(self):
        month = body(FB_E, "te_pa_fb_op_month")
        self.assertIn("var:iw_known ?= 1", month)
        self.assertIn("te_pa_ledger_add = { VERB = $VERB$ KNOWN = 1 }", month)

    def test_ledger_lines(self):
        text = loc()
        custom = read("common/customizable_localization/te_pa_custom_loc.txt")
        for verb in (477, 478):
            self.assertIn(f"te_pa_ledger_verb_{verb}", text)
            self.assertIn("te_pa_l_country", text[f"te_pa_ledger_verb_{verb}"])
            self.assertIn(f"localization_key = te_pa_ledger_verb_{verb}", custom)


class PageTest(unittest.TestCase):
    def test_lines(self):
        gui = read("gui/te_pa_movement.gui")
        for key in ("te_pa_org_page_fb_hidden", "te_pa_org_page_fb_known", "te_pa_org_page_fb_marked"):
            self.assertIn(f'text = "{key}"', gui)
        text = loc()
        self.assertIn("Unexplained income", text["te_pa_org_page_fb_hidden"])
        self.assertIn("te_pa_r_fb_by", text["te_pa_org_page_fb_known"])

    def test_row_copies(self):
        row = body("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_row_copy")
        for field in ("te_pa_r_fb_year", "te_pa_r_fb_known", "te_pa_r_fb_by", "te_pa_r_fb_marked", "te_pa_r_ml_foreign"):
            self.assertIn(f"name = {field}" if field in ("te_pa_r_fb_by", "te_pa_r_fb_marked") else f"TO = {field}", row)


class FieldsTest(unittest.TestCase):
    def test_classed(self):
        for f in ("te_pa_fb_by", "te_pa_fb_mult", "te_pa_fb_month", "te_pa_fb_year", "te_pa_fb_known"):
            self.assertIn(f, cfg.MA_DERIVED_FIELDS)
        self.assertIn("te_pa_fb_marked", cfg.MA_MIRROR_FIELDS)
        self.assertIn("te_pa_fb_marked", cfg.MA_MONTH_STAMPS)


UB_ACTION = "\ncovert_undermine_org_action = {"


class UndermineTest(unittest.TestCase):
    """PR 2: Undermine a Foreign Organization, covert operation code 19, the mirror."""

    def action(self) -> str:
        return read(ACTIONS).split(UB_ACTION, 1)[1].split("\n}\n", 1)[0]

    def test_the_pulse_writes_each_established_operation(self):
        apply = body(CW_E, "covert_ops_apply_all_phase_effects")
        self.assertRegex(apply, r"has_tag = iw_op_undermine_org\s*covert_op_is_established = yes\s*\}\s*"
                                r"te_pa_fb_op_month = \{ K = ub VERB = 449 \}")

    def test_the_action_picks_by_its_own_score(self):
        action = self.action()
        self.assertIn("te_pa_on = yes", action.split("possible = {")[0])
        self.assertIn("scope:target_country = { te_pa_ub_has_fundable = yes }", action)
        self.assertIn("scope:iw_new_op = { te_pa_fb_pick = { K = ub } }", action)
        self.assertIn("CODE = 19", action)
        score = body(FB_V, "te_pa_ub_score")
        for part in ("te_pa_ub_model_clash = yes", "te_pa_ub_subject_indep = yes", "value = te_pa_v_stage"):
            self.assertIn(part, score)

    def test_undermine_excludes_own_funded_and_others_undermined(self):
        t = body(FB_T, "te_pa_ub_fundable")
        self.assertIn("NOT = { owner = root }", t)
        self.assertIn("var:te_pa_fb_by = root", t)
        self.assertIn("NOT = { var:te_pa_ub_by = root }", t)

    def test_the_quarter_drains_and_presses(self):
        q = body(FB_E, "te_pa_fb_quarter")
        self.assertIn("limit = { te_pa_ub_current = yes }", q)
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_ub_drain_quarter_value USE = other }", q)
        self.assertIn("te_pa_rv_set = { H = org TO = te_pa_ub_rv_after WHY = in }", q)
        self.assertIn("te_pa_rv_set = { H = cell TO = te_pa_ub_rv_after WHY = in }", q)
        drain = body(FB_V, "te_pa_ub_drain_quarter_value")
        self.assertIn("max = te_pa_v_funds", drain)
        self.assertRegex(read(FB_V), r"(?m)^te_pa_ub_rv_pts = 5$")

    def test_exposure_term(self):
        org_v = "common/script_values/te_pa_org_values.txt"
        term = body(org_v, "te_pa_ub_expose_term")
        self.assertIn("limit = { te_pa_ub_current = yes }", term)
        self.assertIn("max = te_pa_ub_expose_max", term)
        self.assertRegex(read(org_v), r"(?m)^te_pa_ub_expose_max = 20$")
        self.assertIn("add = te_pa_ub_expose_term",
                      body("common/script_values/te_pa_osa_values.txt", "te_pa_org_expose_value"))

    def test_caught_hardens_the_organization(self):
        ev = read(CW_EV)
        after = ev[ev.index("covert_warfare.1 = {"):ev.index("covert_warfare.2 = {")]
        hit = after.index("te_pa_ub_exposed = { TARGET = scope:detected_by_country }")
        self.assertLess(hit, after.index("covert_op_burn = { TYPE = undermine_org"))
        self.assertIn("var:iw_burned_type_code ?= 19", after[hit - 120:hit])
        e = body(FB_E, "te_pa_ub_exposed")
        self.assertIn("te_pa_orgv_outrage = { TO = te_pa_ub_outrage_after }", e)
        self.assertIn("change_variable = { name = te_pa_griev add = te_pa_ub_griev }", e)
        self.assertIn("te_pa_ledger_add = { VERB = 479 KNOWN = 1 }", e)
        self.assertRegex(read(FB_V), r"(?m)^te_pa_ub_outrage = 10$")

    def test_ledger_and_page(self):
        text = loc()
        custom = read("common/customizable_localization/te_pa_custom_loc.txt")
        for verb in (479, 449):
            self.assertIn("te_pa_l_country", text[f"te_pa_ledger_verb_{verb}"])
            self.assertIn(f"localization_key = te_pa_ledger_verb_{verb}", custom)
        gui = read("gui/te_pa_movement.gui")
        for key in ("te_pa_org_page_ub_hidden", "te_pa_org_page_ub_known"):
            self.assertIn(f'text = "{key}"', gui)
        row = body("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_row_copy")
        for field in ("TO = te_pa_r_ub_year", "TO = te_pa_r_ub_known", "name = te_pa_r_ub_by"):
            self.assertIn(field, row)

    def test_classed(self):
        for f in ("te_pa_ub_by", "te_pa_ub_mult", "te_pa_ub_month", "te_pa_ub_year", "te_pa_ub_known"):
            self.assertIn(f, cfg.MA_DERIVED_FIELDS)

    def test_switch_and_let_go_cover_both(self):
        sg = read("common/scripted_guis/covert_warfare_sguis.txt")
        self.assertIn("te_pa_fb_launch = { K = ub TYPE = undermine_org ACTION = covert_undermine_org_action CODE = 19 }", sg)
        self.assertIn("te_pa_fb_launch = { K = fb TYPE = fund_org ACTION = covert_fund_org_action CODE = 18 }", sg)
        self.assertIn("has_tag = iw_op_undermine_org", body("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_suspend"))


CH_E = "common/scripted_effects/cultural_hegemony_effects.txt"
CH_T = "common/scripted_triggers/cultural_hegemony_triggers.txt"


class OpenBackingTest(unittest.TestCase):
    """PR 3: the hegemon's open backing is the cultural programme Sponsor Kindred Organizations (Jake's decision,
    2026-12-12: a programme the hegemon funds, never automatic), and the host can bar it."""

    def test_eligibility(self):
        t = body(FB_T, "te_pa_ob_eligible")
        for clause in ("global_var:ch_rank_1 = { ch_active_sponsor_orgs = yes }",
                       "NOT = { owner = global_var:ch_rank_1 }", "owner = { ch_trails_hegemon = yes }",
                       "te_pa_fb_model_match = { WHO = global_var:ch_rank_1 }", "has_variable = te_pa_ob_barred",
                       "has_variable = te_pa_org_banned", "has_variable = te_pa_pv_frz"):
            self.assertIn(clause, t)
        self.assertIn("te_pa_fb_model_match = { WHO = root }", read(FB_V))

    def test_the_quarter_pays_and_records(self):
        q = body(FB_E, "te_pa_fb_quarter")
        self.assertIn("limit = { te_pa_ob_eligible = yes }", q)
        self.assertIn("te_pa_income = { AMOUNT = te_pa_ob_funds_quarter_value SRC = other }", q)
        self.assertIn("set_variable = { name = te_pa_ob_by value = global_var:ch_rank_1 }", q)
        self.assertIn("te_pa_drop = { VAR = te_pa_ob_by }", q)
        v = body(FB_V, "te_pa_ob_funds_year_value")
        self.assertIn("var:ch_benchmark_applied", v)

    def test_the_programme(self):
        self.assertIn("set_variable = { name = ch_sponsor_orgs_on value = yes }", body(CH_E, "ch_effect_sponsor_orgs"))
        self.assertIn("remove_variable = ch_sponsor_orgs_on", body(CH_E, "ch_effect_disable_sponsor_orgs"))
        self.assertIn("remove_variable = ch_sponsor_orgs_on", body(CH_E, "ch_shut_down_programmes"))
        self.assertIn("te_pa_on = yes", body(CH_T, "ch_active_sponsor_orgs"))
        je = read("common/journal_entries/je_cultural_hegemony.txt")
        for button in ("ch_sponsor_orgs_button", "ch_disable_sponsor_orgs_button"):
            self.assertIn(f"scripted_button = {button}", je)
            self.assertIn(f"\n{button} = {{", read("common/scripted_buttons/cultural_hegemony_buttons.txt"))
        self.assertIn("ch_active_sponsor_orgs = yes", body(CH_E, "ch_set_display_state"))

    def test_bar(self):
        e = body(FB_E, "te_pa_ob_bar")
        for clause in ("set_variable = { name = te_pa_ob_barred value = te_pa_ob_barred_until }",
                       "te_pa_ob_backlash = yes", "te_pa_ledger_firm = { VERB = 494 }",
                       "te_pa_drop = { VAR = te_pa_ob_by }", "te_pa_row_sync = yes"):
            self.assertIn(clause, e)
        b = body(FB_E, "te_pa_ob_backlash")
        for clause in ("name = te_pa_ob_bar_backlash", "te_pa_gen_org_arch = 4", "value = te_pa_ob_bar_relations"):
            self.assertIn(clause, b)
        self.assertRegex(read(FB_V), r"(?m)^te_pa_ob_bar_years = 10$")
        self.assertIn("IS = te_pa_ob_backed_now",
                      body("common/scripted_triggers/te_pa_osa_triggers.txt", "te_pa_osa_obar_row"))
        self.assertIn("te_pa_ob_bar = yes", body("common/scripted_guis/te_pa_osa_sguis.txt", "te_pa_osa_obar_sgui"))
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_pa_ob_bar_backlash }",
                      read("common/scripted_effects/te_pa_osa_effects.txt"))

    def test_page_ledger_and_fields(self):
        text = loc()
        self.assertIn("te_pa_l_country", text["te_pa_ledger_verb_494"])
        self.assertIn("localization_key = te_pa_ledger_verb_494",
                      read("common/customizable_localization/te_pa_custom_loc.txt"))
        gui = read("gui/te_pa_movement.gui")
        for key in ("te_pa_org_page_ob", "te_pa_org_page_ob_barred", "te_pa_osa_obar_btn"):
            self.assertIn(f'"{key}"', gui)
        row = body("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_row_copy")
        for field in ("te_pa_r_ob_year", "te_pa_r_ob_by", "te_pa_r_ob_barred"):
            self.assertIn(field, row)
        for f in ("te_pa_ob_by", "te_pa_ob_year"):
            self.assertIn(f, cfg.MA_DERIVED_FIELDS)
        self.assertIn("te_pa_ob_barred", cfg.MA_MIRROR_FIELDS)
        self.assertIn("te_pa_ob_barred", cfg.MA_MONTH_STAMPS)


class MarkCostTest(unittest.TestCase):
    """PR 4: what the foreign-backed mark costs, the open backing ended by force, the AI host, the Year in Brief."""

    def test_the_mark(self):
        t = body(FB_T, "te_pa_fb_marked_now")
        self.assertIn("var:te_pa_fb_marked > te_history_month_index", t)
        self.assertRegex(read(FB_V), r"(?m)^te_pa_fb_marked_cut = 0.5$")

    def test_a_ban_costs_half(self):
        e = body("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_osa_ban")
        half = e.split("text = te_pa_osa_ban_cost_tt", 1)[1]
        self.assertIn("te_pa_fb_marked_now = yes", half.split("multiplier = 0.5", 1)[0])
        self.assertIn("te_pa_ob_end_by_force = yes", e)
        values = read("common/script_values/te_pa_osa_values.txt")
        self.assertIn("multiply = te_pa_fb_marked_cut", body("common/script_values/te_pa_osa_values.txt",
                                                             "te_pa_fv_by_oban"))
        self.assertIn("add = te_pa_fb_marked_cut", values.split("\nte_pa_osa_bans_costing = {", 1)[1].split("\n}", 1)[0])

    def test_a_freeze_costs_half(self):
        sg = read("common/scripted_guis/te_pa_sguis.txt")
        self.assertIn("te_pa_pv_impose_coerced = { ID = frz VAR = te_pa_pv_frz VERB = 604 KIND = orgfrz }", sg)
        e = body("common/scripted_effects/te_pa_pv_effects.txt", "te_pa_pv_coerce_cost_orgfrz")
        for clause in ("te_pa_fb_marked_now = yes", "te_pa_pv_griev_add = { BY = te_pa_fb_marked_cut }",
                       "BY = te_pa_fv_by_hostile_cut", "SIZE = half", "te_pa_pv_coerce_cost_org = yes",
                       "te_pa_ob_end_by_force = yes"):
            self.assertIn(clause, e)

    def test_open_backing_ended_by_force(self):
        e = body(FB_E, "te_pa_ob_end_by_force")
        self.assertIn("te_pa_ob_backlash = yes", e)
        self.assertNotIn("te_pa_ob_barred", e)
        self.assertIn("te_pa_ob_backlash = yes", body(FB_E, "te_pa_ob_bar"))
        b = body(FB_E, "te_pa_ob_backlash")
        self.assertLess(b.index("remove_modifier_if_exists_effect = { MODIFIER = te_pa_ob_bar_backlash }"),
                        b.index("name = te_pa_ob_bar_backlash"))

    def test_the_ai_host(self):
        e = body("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_org_ai_open")
        ban = e.split("te_pa_osa_ban = yes", 1)[0]
        self.assertIn("te_pa_fb_marked_now = yes", ban)
        self.assertIn("te_pa_ob_ai_bars = yes", e)
        t = body(FB_T, "te_pa_ob_ai_bars")
        self.assertIn("type = rivalry", t)
        self.assertIn("has_war_with = scope:te_pa_home", t)

    def test_the_brief(self):
        note = body("common/scripted_effects/te_pa_brief_effects.txt", "te_pa_brief_note_count")
        self.assertIn("te_pa_brief_count = { K = fb }", note)
        self.assertIn("te_pa_brief_roll_one = { K = fb CODE = 14 }",
                      read("common/scripted_effects/te_pa_brief_effects.txt"))
        self.assertNotIn("our", loc()["te_pa_brief_line_fb"].lower().split())


ACT_GUI = "gui/te_pa_movement.gui"


class AbroadPopupTest(unittest.TestCase):
    """Organizations Abroad (Jake, 2026-12-13): Fund and Undermine from a foreign organization's own row, and a picker
    on the operation's row in place of Another Organization."""

    def test_buttons_hold_the_actions_gates(self):
        # te_pa_fb_op_possible is the actions' possible after their first line, word for word but the type's names
        possible = body(FB_T, "te_pa_fb_op_possible")
        actions = read(ACTIONS)
        for action, cap in (("covert_fund_org_action", "covert_op_capacity_fund_org_tt"),
                            ("covert_undermine_org_action", "covert_op_capacity_undermine_org_tt")):
            block = actions.split(f"\n{action} = {{", 1)[1].split("\n}\n", 1)[0]
            gate = block.split("\tpossible = {", 1)[1].split("\n\t}\n", 1)[0]
            rest = gate.split("iw_funding_not_zero_tt", 1)[1]
            want = possible.replace("$ACTION$", action).replace("$CAP_TT$", cap).replace("$TARGET$",
                                                                                         "scope:target_country")
            # one tab less deep in the trigger than in the action's possible: compare the words
            self.assertEqual(want.split("iw_funding_not_zero_tt", 1)[1].split(), rest.split(), action)
        ready = body(FB_T, "te_pa_fb_launch_ready")
        self.assertIn("te_pa_fb_op_possible = { ACTION = $ACTION$ CAP_TT = $CAP_TT$ TARGET = var:te_pa_fb_view_cty }",
                      ready)
        self.assertIn("can_afford_diplomatic_action = { target = var:te_pa_fb_view_cty type = $ACTION$ }", ready)

    def test_launch_starts_as_the_lens_does(self):
        launch = body(FB_E, "te_pa_fb_launch")
        self.assertIn("type = $ACTION$", launch)
        self.assertIn("covert_op_start = { TYPE = $TYPE$ DEFENSE_MOD = country_covert_defense_ideological_add "
                      "CODE = $CODE$ }", launch)
        self.assertIn("scope:iw_new_op ?= { te_pa_fb_pick = { K = $K$ } }", launch)
        self.assertIn("save_scope_as = te_pa_fb_chosen", launch)
        # an operation already running there turns to the organization
        self.assertIn("set_variable = { name = iw_fb_org value = scope:te_pa_fb_chosen }", launch)

    def test_no_cycle_left(self):
        for path in ("common/scripted_guis/covert_warfare_sguis.txt",
                     "gui/journal_entry_widgets/covert_operations_widget.gui", FB_E, FB_T):
            text = read(path)
            self.assertNotIn("te_pa_fb_next", text, path)
            self.assertNotIn("te_pa_ub_next_sgui", text, path)

    def test_the_popup_and_its_ways_in(self):
        gui = read(ACT_GUI)
        self.assertEqual(gui.count("te_pa_fb_row_button = {}"), 2)
        self.assertEqual(gui.count("using = te_player_acts_abroad"), 2)
        self.assertIn("GetScriptedGui('te_pa_fb_launch_sgui')", gui)
        self.assertIn("GetScriptedGui('te_pa_ub_launch_sgui')", gui)
        self.assertIn("te_pa_fb_act_popup = {}", read("gui/te_popups.gui"))
        widget = read("gui/journal_entry_widgets/covert_operations_widget.gui")
        self.assertIn("GetScriptedGui('te_pa_fb_view_op_sgui')", widget)
        self.assertIn("GetVariableSystem.Set( 'te_popup', 'pa_fb_act' )", widget)

    def test_the_content_fits_the_window(self):
        # Its text and rows, the window's margins (2 x 35), the list's (2 x 10) and a scrollbar.
        # At 660 against 610 of content the Undermine buttons were cut off (Jake, 2026-12-17).
        gui = read(ACT_GUI)
        popup = gui.split("type te_pa_fb_act_popup = te_ui_popup {", 1)[1].split("\n\ttype ", 1)[0]
        row = gui.split("type te_pa_fb_act_row = flowcontainer {", 1)[1].split("\n\ttype ", 1)[0]
        window = int(re.search(r'blockoverride "popup_size" \{\s*size = \{ (\d+) \d+ \}', popup).group(1))
        widths = [int(w) for w in re.findall(r"minimumsize = \{ (\d+) -1 \}", popup)]
        widths.append(int(re.search(r"minimumsize = \{ (\d+) \d+ \}", row).group(1)))
        self.assertLessEqual(max(widths) + 2 * 35 + 2 * 10 + 16, window)

    def test_every_key_exists(self):
        keys = set()
        for path in (ROOT / "localization" / "english").glob("*.yml"):
            keys |= set(re.findall(r"(?m)^ ([\w.]+):\d* ", path.read_text(encoding="utf-8-sig")))
        texts = read(ACT_GUI) + read("gui/journal_entry_widgets/covert_operations_widget.gui") + read(FB_T) + read(FB_E)
        named = set(re.findall(r'"(te_pa_(?:fb|ub)_(?:act|launch)\w*)"', texts))
        named |= set(re.findall(r"text = (te_pa_(?:fb|ub)_\w+_tt)", texts))
        named |= set(re.findall(r"custom_tooltip = (te_pa_(?:fb|ub)_\w+_tt)", texts))
        named = {k.replace("$K$", k2) for k in named for k2 in ("fb", "ub")}
        self.assertTrue(named)
        for key in named:
            self.assertIn(key, keys)


if __name__ == "__main__":
    unittest.main()
