"""Private Actors chassis: the reach test (docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md § 7.7).

A movement actor runs the firms' shared definitions with a political movement as THIS, and a read the engine supports
for a company and not for a political movement returns 0 there with no log line. So a movement actor's path is proved
here, by scripts/analysis/pa_actor_reach.py, not by a clean log:

- from the movement roots (MA_ROOTS, which each slice extends), entering only the movement's side of a kind gate
  (te_pa_is_ma), nothing reached is bound to a company: no company-only engine token, company or building type,
  per-type generated name or company-type index; no variable read on the actor that only the firm's side writes; no
  walk over companies; no timed mark on the actor (a days/months/years variable never expires on a movement);
- every walk over companies in the system is classed in the walk table (WALKS, § 7.3), and the table has no row no walk
  matches, so a builder who adds a walk classes it;
- no firm's path calls a movement actor's own definitions (te_pa_ma_*, te_pa_gen_ma_*) outside the movement's side of a
  kind gate or a political movement's scope (§ 7.7, 1);
- the classifier still classes the inventory's twenty definitions checked by hand as the hand did, and finds each kind
  of finding on the firm's code it is known to be in, so a fault that blinds it fails here.

A finding that may stand goes in ALLOW, keyed (kind, definition, what), with the reason; a row no finding uses fails.

Run: .venv/bin/python -m pytest test_pa_actor_reach.py -q (about 18 seconds: one parse of every scripted file and the
English loc, about 14 seconds, cached for the file's tests in a process).
"""

import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

import pa_actor_reach as reach  # noqa: E402

PM = "political_movement"

# The movement roots, entered with a political movement as THIS. Each slice adds its own (§ 7.7).
MA_ROOTS = {
    # S1: the Funds rate's dispatcher (its movement branch) and a movement actor's readings (§ 7.2)
    "te_pa_funds_year": PM,
    "te_pa_ma_dues_year": PM,
    "te_pa_ma_dues_quarter": PM,
    "te_pa_ma_support_value": PM,
    "te_pa_ma_home_gdp": PM,
    "te_pa_ma_cond_value": PM,
    "te_pa_gen_ma_temper_bold": PM,
    "te_pa_gen_ma_temper_force": PM,
    "te_pa_gen_ma_temper_patern": PM,
    "te_pa_gen_ma_temper_attach": PM,
    "te_pa_gen_ma_hosted": PM,
}

# (kind, definition, what) -> why it may stand.
ALLOW = {
    ("databound", "te_pa_rl_cap_raise_value", "var:te_pa_rl_cap_raise"):
        "A relief line's raise of the Funds cap, written only by the relief quarter: relief is the firm's own (chassis "
        "§ 7.5), so the field is never set on a movement actor, and te_pa_rl_cap_raise_value reads it guarded "
        "(has_variable), as 0: a movement actor's cap is five years' dues (S1, te_pa_ma_dues_quarter).",
}

# The walk table (§ 7.3): every walk over companies, or over a list of them, in a Private Actors definition, by its
# definition and iterator, one class a site in the order the sites stand (a generated definition whose count follows
# its lists: (class, "*")). The classes:
#   S2         the chassis walks a movement actor too (S2 writes the sibling walk)
#   S4         the host's own walk beside it (S4)
#   S5         a shared module's walk, given a movement sibling when a movement actor joins the module (S5 or later)
#   firm       picks among firms, or the firm's own content in a shared module: no movement sibling
#   aiprobe    the AI probe's count of firms: S4 adds counterparts for movement actors, not siblings
#   own        in a module that is the firm's own (the trust, technology, the workforce, relief, abroad, rivals, the
#              generated law tooltip): stays a company walk
WALKS = {
    # S2: the chassis walks a movement actor too (§ 7.3: 6 sites in 4 definitions). te_pa_monthly's second walk, the
    # record walk, gets S4's attach walk beside it rather than a sibling.
    "te_pa_monthly": {"every_company": ["S2", "S2"]},
    "te_pa_quarter": {"every_company": ["S2"]},
    "te_pa_rows_check": {"any_company": ["S2"], "every_company": ["S2"]},
    "te_pa_teardown": {"every_company": ["S2"]},
    # S5: a shared module's walk, given a movement sibling when a movement actor joins the module (41 sites in 27
    # definitions, and the press list's walk)
    "te_pa_actions_resume": {"every_company": ["S5"]},
    "te_pa_answer_law_refuse": {"every_company": ["S5"]},
    "te_pa_camp_resume": {"every_company": ["S5"]},
    "te_pa_cards_refresh": {"every_company": ["S5"]},
    "te_pa_election_settle": {"every_company": ["S5"]},
    "te_pa_favor_resume": {"every_company": ["S5"]},
    "te_pa_fv_ai_quarter": {"any_company": ["S5", "S5", "S5"], "ordered_company": ["S5", "S5", "S5"]},
    "te_pa_fv_law_settled": {"every_company": ["S5", "S5"]},
    "te_pa_fv_sides_open": {"every_company": ["S5"]},
    "te_pa_gen_ver_check": {"every_company": ["S5", "S5", "S5", "S5"]},
    "te_pa_pol_refresh": {"every_company": ["S5"]},
    "te_pa_politics_ai_quarter": {"any_company": ["S5"], "random_company": ["S5"]},
    "te_pa_politics_monthly": {"every_company": ["S5", "S5"]},
    "te_pa_politics_resume": {"every_company": ["S5"]},
    "te_pa_politics_teardown": {"every_company": ["S5", "S5"]},
    "te_pa_politics_waits_resume": {"every_company": ["S5"]},
    "te_pa_press_rival_term": {"every_in_list:te_pa_presses": ["S5"]},
    "te_pa_presses_rebuild": {"every_company": ["S5"]},
    "te_pa_pt_close": {"every_company": ["S5"]},
    "te_pa_pt_count_against": {"every_company": ["S5"]},
    "te_pa_pt_count_against_live": {"every_company": ["S5"]},
    "te_pa_pt_monthly": {"every_company": ["S5"]},
    "te_pa_pt_top_one": {"any_company": ["S5"], "ordered_company": ["S5"]},
    "te_pa_rv_resume": {"every_company": ["S5"]},
    "te_pa_side_count_against": {"every_company": ["S5"]},
    "te_pa_side_count_for": {"every_company": ["S5"]},
    "te_pa_side_top_one": {"any_company": ["S5"], "ordered_company": ["S5"]},
    "te_pa_sides_settle": {"every_company": ["S5"]},
    # firm: picks among firms, or the firm's own content in a shared module (37 sites in 28 definitions), and the
    # walks over the cartels' and a suit's buyers' lists
    "te_pa_abroad_resume": {"every_company": ["firm"]},
    "te_pa_can_declare_suit": {"any_in_list:te_pa_cartels": ["firm"]},
    "te_pa_can_press_cartel_but_money": {"any_in_list:te_pa_cartels": ["firm"]},
    "te_pa_debug_lawtip_read": {"any_company": ["firm"]},
    "te_pa_debug_revolution_arm": {"any_company": ["firm", "firm"], "every_company": ["firm"]},
    "te_pa_debug_revolution_read": {"every_company": ["firm"]},
    "te_pa_do_declare_suit": {"ordered_in_list:te_pa_cartels": ["firm"]},
    "te_pa_do_press_cartel": {"random_in_list:te_pa_cartels": ["firm"]},
    "te_pa_favored_rival_quarter": {"any_company": ["firm"]},
    "te_pa_fv_ai_inv": {"any_company": ["firm"], "ordered_company": ["firm"]},
    "te_pa_fv_ai_peace": {"any_company": ["firm"], "ordered_company": ["firm"]},
    "te_pa_fv_inv_list_open": {"every_company": ["firm"]},
    "te_pa_fv_inv_state_monthly": {"every_company": ["firm"]},
    "te_pa_fv_rd_broken": {"every_company": ["firm"]},
    "te_pa_fv_rd_kept": {"every_company": ["firm"]},
    "te_pa_fv_req2_resume": {"every_company": ["firm"]},
    "te_pa_fv_sued": {"every_company": ["firm"], "ordered_in_list:te_pa_fv_buyers": ["firm"]},
    "te_pa_gen_ver_state": {"random_company": ["firm", "firm", "firm"]},
    "te_pa_holds_known_cartels": {"any_in_list:te_pa_cartels": ["firm"]},
    "te_pa_k_found_claimed": {"any_company": ["firm"]},
    "te_pa_k_post_line": {"random_company": ["firm"]},
    "te_pa_mvm_quarter_one": {"every_company": ["firm"]},
    "te_pa_orders_month": {"every_company": ["firm"]},
    "te_pa_press_month": {"every_company": ["firm"]},
    "te_pa_press_total_value": {"every_company": ["firm"]},
    "te_pa_protect_resume": {"every_company": ["firm"]},
    "te_pa_pt_ask_antitrust": {"any_in_list:te_pa_cartels": ["firm"]},
    "te_pa_relief_resume": {"every_company": ["firm"]},
    "te_pa_relief_teardown": {"every_company": ["firm", "firm", "firm"]},
    "te_pa_rights_resume": {"every_company": ["firm", "firm"]},
    "te_pa_sa_ai_quarter": {"every_company": ["firm"]},
    "te_pa_save_largest_cartel": {"ordered_in_list:te_pa_cartels": ["firm"]},
    "te_pa_tech_resume": {"every_company": ["firm"]},
    "te_pa_trust_resume": {"every_company": ["firm"]},
    "te_pa_workforce_resume": {"every_company": ["firm"]},
    # aiprobe: the AI probe's counts of firms (15); S4 adds te_aip_pa_ma_* counterparts
    "te_aip_pa_c_failing": {"every_company": ["aiprobe"]},
    "te_aip_pa_c_prospering": {"every_company": ["aiprobe"]},
    "te_aip_pa_c_steady": {"every_company": ["aiprobe"]},
    "te_aip_pa_firms": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_abroad": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_dominance": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_inputs": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_labor": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_law": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_market": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_none": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_survival": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_tech": {"every_company": ["aiprobe"]},
    "te_aip_pa_surv80": {"every_company": ["aiprobe"]},
    "te_aip_pa_unturned": {"every_company": ["aiprobe"]},
    # own: the firm's own modules (the trust, the charters, rivals, relief, abroad, rights, espionage, the workforce's AI)
    # and the generated law tooltip, whose site counts follow the laws
    "te_pa.5": {"ordered_company": ["own", "own", "own", "own"]},
    "te_pa_can_hire_away_but_money": {"any_company": ["own"]},
    "te_pa_can_press_war_but_money": {"any_company": ["own"]},
    "te_pa_can_stir_town_but_money": {"any_company": ["own"]},
    "te_pa_can_undercut_but_money": {"any_company": ["own"]},
    "te_pa_cartels_rebuild": {"every_company": ["own"]},
    "te_pa_cc_check": {"any_company": ["own"], "random_company": ["own"]},
    "te_pa_ch_ai_keeps": {"any_company": ["own"]},
    "te_pa_ch_count_value": {"every_company": ["own"]},
    "te_pa_ch_end_all": {"every_company": ["own"]},
    "te_pa_ch_fv_paying_value": {"every_company": ["own"]},
    "te_pa_ch_fv_unpaid_value": {"every_company": ["own"]},
    "te_pa_ch_keep_all": {"any_company": ["own"], "every_company": ["own"]},
    "te_pa_ch_monthly": {"any_company": ["own", "own"], "every_company": ["own"]},
    "te_pa_ch_sc_clean": {"any_company": ["own"]},
    "te_pa_cn_host_presses": {"any_company": ["own"]},
    "te_pa_do_hire_away": {"ordered_company": ["own"]},
    "te_pa_do_press_war": {"ordered_company": ["own"]},
    "te_pa_do_stir_town": {"ordered_company": ["own"]},
    "te_pa_do_undercut": {"ordered_company": ["own"]},
    "te_pa_gen_tip_n_against": {"every_company": ("own", "*")},
    "te_pa_gen_tip_n_for": {"every_company": ("own", "*")},
    "te_pa_gen_tip_names_against": {"ordered_company": ("own", "*")},
    "te_pa_gen_tip_names_for": {"ordered_company": ("own", "*")},
    "te_pa_gen_tip_shown": {"any_company": ("own", "*")},
    "te_pa_holds_twice_rescued": {"any_company": ["own"]},
    "te_pa_pr_ai_quarter": {"random_company": ["own"]},
    "te_pa_pr_country_defied": {"any_company": ["own"]},
    "te_pa_rd_break": {"every_company": ["own"]},
    "te_pa_relief_nominate_standing": {"every_company": ["own"]},
    "te_pa_rights_monthly": {"every_company": ["own"]},
    "te_pa_rv_clear": {"every_company": ["own"]},
    "te_pa_rv_expose_stir": {"every_company": ["own"]},
    "te_pa_rv_stirs_secretly": {"any_company": ["own"]},
    "te_pa_spy_exposed": {"every_company": ["own"]},
    "te_pa_steal_find": {"any_company": ["own"]},
    "te_pa_wf_ai_quarter": {"every_company": ["own"]},
}


def build():
    started = time.monotonic()
    m = reach.model(str(ROOT), True)     # with the loc, for the loc/GUI class
    return m, time.monotonic() - started


class ReachTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m, cls.seconds = build()

    def test_the_movement_roots_reach_nothing_bound_to_a_company(self):
        found = reach.reach_findings(self.m, MA_ROOTS)
        left = [str(f) for f in found if f.key not in ALLOW]
        self.assertEqual(left, [], "a movement actor's path reaches a company-bound read (chassis § 7.7): branch it "
                                   "on te_pa_is_ma, or list it in ALLOW with the reason it is harmless")

    def test_every_root_is_defined(self):
        for name in MA_ROOTS:
            with self.subTest(root=name):
                self.assertIsNotNone(self.m.get(name), name)

    def test_every_company_walk_is_in_the_walk_table(self):
        found = reach.check_walk_table(self.m, WALKS)
        self.assertEqual([str(f) for f in found], [], "class each new walk over companies in WALKS (chassis § 7.3)")

    def test_no_firm_path_enters_a_movement_actors_definition(self):
        found = reach.firm_side_findings(self.m)
        left = [str(f) for f in found if f.key not in ALLOW]
        self.assertEqual(left, [])

    def test_every_allowlist_row_is_used(self):
        found = reach.reach_findings(self.m, MA_ROOTS) + reach.firm_side_findings(self.m)
        _left, unused = reach.allowed(found, ALLOW)
        self.assertEqual(unused, [], "an ALLOW row no finding uses: drop it")

    def test_the_model_builds_in_good_time(self):
        """The design aims under 20 seconds; a slow machine gets twice that."""
        self.assertLess(self.seconds, 40)


class ClassifierTest(unittest.TestCase):
    """The classifier's own regression: the inventory's twenty definitions checked by hand
    (/home/jakef/src/.vic3te-wave/scratch/pa6/inventory/report.md, outside the repository), and a finding of each kind
    from a root in the firm's code that is known to hold it."""

    @classmethod
    def setUpClass(cls):
        cls.m, _ = build()

    HAND = {
        "te_pa_cmv_clear_one": "neutral", "te_pa_debug_early_arm": "neutral", "te_pa_camp_to_petition": "neutral",
        "te_pa_debug_momentum_arm": "neutral", "te_pa_view_keep": "neutral", "te_pa_gen_ver_stale": "neutral",
        "te_pa_case_pressable": "neutral", "te_pa_sa_half": "neutral", "te_pa_sc_mom_min": "neutral",
        "te_pa_clear_before_removal": "transitive", "te_pa_pr_defy_verdict": "transitive",
        "te_pa_ex_end": "transitive", "te_pa_lab_quarter": "transitive", "te_pa_ch_ai_keeps": "walker",
        "te_pa_ch_fv_paying_value": "walker", "te_pa_rival_firm": "direct", "te_pa_p_survival_value": "direct",
        "te_pa_gen_seat_levels_company_tycho_manufacturing": "direct", "te_pa_answer_suit_stand": "loc",
        "te_pa_fv_refused": "loc",
    }

    def test_the_twenty_definitions_checked_by_hand(self):
        for name, want in self.HAND.items():
            with self.subTest(name=name):
                self.assertEqual(self.m.get(name).cls, want)

    def test_each_kind_of_finding_is_found_where_it_is(self):
        cases = {
            "direct": "te_pa_funds_year_firm",          # the firm's rate reads a company's prosperity
            "walker": "te_pa_press_total_value",        # walks the country's firms
            "timed": "te_pa_case_begin",                # te_pa_case_press_fresh, a day, on the firm sued
            "databound": "te_pa_v_power",               # Market Power, written by the firm's turn alone
        }
        for kind, root in cases.items():
            with self.subTest(kind=kind, root=root):
                found = reach.reach_findings(self.m, {root: PM})
                self.assertIn(kind, {f.kind for f in found}, [str(f) for f in found][:5])
                self.assertTrue(all(f.chain[0] == root for f in found if f.kind == kind))


if __name__ == "__main__":
    unittest.main()
