"""Private Actors chassis: the reach test (docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md § 7.7).

A movement actor runs the firms' shared definitions with a political movement as THIS, and a read the engine supports
for a company and not for a political movement returns 0 there with no log line. So a movement actor's path is proved
here, by scripts/analysis/pa_actor_reach.py, not by a clean log:

- from the movement roots (MA_ROOTS, which each slice extends: a definition, or a walk's body in one, named
  <definition>@<iterator>#<n>), entering only the movement's side of a kind gate (te_pa_is_ma), nothing reached is
  bound to a company: no company-only engine token, company or building type,
  per-type generated name or company-type index; no variable read on the actor that only the firm's side writes; no
  walk over companies; no timed mark on the actor (a days/months/years variable never expires on a movement);
- every walk over companies in the system is classed in the walk table (WALKS, § 7.3), and the table has no row no walk
  matches, so a builder who adds a walk classes it; each walk classed S2 has its sibling over the country's political
  movements beside it, and the sibling's body is a movement root;
- no firm's path calls a movement actor's own definitions (te_pa_ma_*, te_pa_gen_ma_*) outside the movement's side of a
  kind gate or a political movement's scope (§ 7.7, 1);
- the classifier still classes the inventory's twenty definitions checked by hand as the hand did, and finds each kind
  of finding on the firm's code it is known to be in, so a fault that blinds it fails here;
- (the chassis S3, § 7.6) what a player reads of a movement actor, the text the reach and the GUI types that draw one
  (MA_GUI_ROOTS) reach, says no "firm" or "company" and reads no company, and those types read no company (TextTest,
  shown to fail on a planted key).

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
    # S2: a movement actor's own turn and quarter (te_pa_ma_effects.txt), and the bodies of the five sibling walks
    # (§ 7.3), each rooted as <definition>@<iterator>#<n>, so what a walk does to the movement before the call is held
    # too (the turn's countdown, the rows' rebuild, the teardown's)
    "te_pa_ma_turn": PM,
    "te_pa_ma_quarter_one": PM,
    "te_pa_monthly@every_political_movement#1": PM,
    "te_pa_quarter@every_political_movement#1": PM,
    "te_pa_rows_check@any_political_movement#1": PM,
    "te_pa_rows_check@every_political_movement#1": PM,
    "te_pa_teardown@every_political_movement#1": PM,
}

# (kind, definition, what) -> why it may stand.
ALLOW = {
    ("databound", "te_pa_rl_cap_raise_value", "var:te_pa_rl_cap_raise"):
        "A relief line's raise of the Funds cap, written only by the relief quarter: relief is the firm's own (chassis "
        "§ 7.5), so the field is never set on a movement actor, and te_pa_rl_cap_raise_value reads it guarded "
        "(has_variable), as 0: a movement actor's cap is five years' dues (S1, te_pa_ma_dues_quarter).",
    # S2. The record's marker and its goal, which a movement actor's record gets from S4's attach (te_pa_ma_attach,
    # § 7.4: te_pa_init, and te_pa_goal at 0); until then only a hand-armed record holds them. S4's roots write both, so
    # these two rows go unused then and the test asks for their removal.
    ("databound", "te_pa_quarter@every_political_movement#1", "var:te_pa_init"):
        "The movement walks' limit (has_variable = te_pa_init): the record's marker, which S4's attach writes on a "
        "movement actor and nothing before it does, so on main the walks find none (§ 8, S2).",
    ("databound", "te_aip_pa_ledger", "var:te_pa_goal"):
        "A movement actor holds no goal until S4's attach writes te_pa_goal 0 and S5 brings its goals (codes from 301). "
        "Every read on its path is guarded: the AI probe's (has_variable, te_aip_pa_ledger) and the strength module's "
        "buying order (var:te_pa_goal ?= N, te_pa_strength_buy_order), whose fixed order a goalless actor takes.",
    # S2. The strength module's quarter and the roll-over (te_pa_ma_quarter_one, te_pa_ma_turn) read what only a firm's
    # own modules write. Each read is guarded and reads 0 or nothing on a movement actor, which holds no holding, no
    # concession and no verb until S5.
    ("databound", "te_pa_v_cn_upk_sum", "var:te_pa_cn_upk_sum"):
        "What a firm's concessions need of its Funds (te_pa_cn_strength_step): read through its guarded value, and only "
        "behind te_pa_v_cn_n > 0 in te_pa_st_reserve_value. A movement actor holds no concession (chassis § 7.5: "
        "abroad is the firm's own), so the reserve reads none.",
    ("databound", "te_pa_strength_rollover", "var:te_pa_short_of_funds"):
        "The turn's shortage mark (te_pa_note_short), set only in a firm's verb lists: read as has_variable. A movement "
        "actor takes no verb until S5, so it is never short and its roll-over runs, buying nothing while it holds no "
        "holding (te_pa_strength_buy reads each holding's strength above 0 first).",
    # S2. Standing's neutral value in force (te_pa_stand_anchor, te_pa_stand_after_quarter) sums the firm's six terms
    # through their guarded values (te_pa_v_sn_<term>). A movement actor's Standing drifts to its base (chassis § 7.5:
    # "Standing at its base (no terms)"): each reads 0, so its anchor is te_pa_stand_neutral, 50. S5 writes labor's terms
    # through the same fields, and these rows go unused then.
    ("databound", "te_pa_v_sn_cartel", "var:te_pa_sn_cartel"):
        "A firm's cartel term of Standing (te_pa_stand_terms_write): guarded, 0 on a movement actor, which holds no cartel.",
    ("databound", "te_pa_v_sn_climate", "var:te_pa_sn_climate"):
        "A firm's political-climate term of Standing: guarded, 0 on a movement actor until S5 writes labor's (the design's "
        "§ 7.5: the climate term turned round, for one).",
    ("databound", "te_pa_v_sn_employ", "var:te_pa_sn_employ"):
        "A firm's employment term of Standing (its seat's employment): guarded, 0 on a movement actor.",
    ("databound", "te_pa_v_sn_price", "var:te_pa_sn_price"):
        "A firm's price term of Standing (its good's price): guarded, 0 on a movement actor, which makes no good.",
    ("databound", "te_pa_v_sn_town", "var:te_pa_sn_town"):
        "A firm's company town term of Standing: guarded, 0 on a movement actor, which holds no town.",
    ("databound", "te_pa_v_sn_wage", "var:te_pa_sn_wage"):
        "A firm's wage term of Standing (the wage share at its works): guarded, 0 on a movement actor, which has no works.",
}

# The GUI types that draw a movement actor (the chassis S3, gui/te_pa_widgets.gui): the tab's section (its rows, and
# their arrow), the window's list, a page (its Recent among it) and a ledger line, which the tab's ledger and the page
# draw by the entry's kind. The text check reads them and every type they draw. Each slice that adds a type a movement
# actor's row, page or ledger line draws adds it here.
MA_GUI_ROOTS = (
    "te_pa_ma_roster_panel",
    "te_pa_ma_actor_list",
    "te_pa_ma_page",
    "te_pa_ma_ledger_row",
)

# ("text", "text set", loc key) -> why its wording may stand where a movement actor's is read. Empty: every key the
# text set holds is the movement's own or says nothing of firms (S3).
TEXT_ALLOW: dict = {}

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
    # S2: the chassis walks a movement actor too (§ 7.3: 6 sites in 4 definitions; S2 wrote five siblings, each a root
    # in MA_ROOTS, test_each_s2_walk_has_its_movement_sibling). te_pa_monthly's first walk, the record walk, gets S4's
    # attach walk beside it rather than a sibling; its second, the turn's countdown, has S2's.
    "te_pa_monthly": {"every_company": ["S4", "S2"]},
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
                self.assertTrue(reach.root_defined(self.m, name), name)

    def test_every_company_walk_is_in_the_walk_table(self):
        found = reach.check_walk_table(self.m, WALKS)
        self.assertEqual([str(f) for f in found], [], "class each new walk over companies in WALKS (chassis § 7.3)")

    def test_each_s2_walk_has_its_movement_sibling(self):
        """§ 7.3: each company walk the table classes S2 has a walk over the country's political movements of the same
        form in its definition (an every_company an every_political_movement, an any_company an
        any_political_movement), and each such sibling's body is a movement root, so the reach holds it."""
        movement = reach.movement_walks(self.m)
        for name, row in WALKS.items():
            for it, classes in row.items():
                if not isinstance(classes, list) or "S2" not in classes:
                    continue
                sibling = it.replace("_company", "_political_movement")
                want = classes.count("S2")
                with self.subTest(definition=name, iterator=it):
                    self.assertGreaterEqual(movement.get(name, {}).get(sibling, 0), want)
                    for n in range(1, want + 1):
                        self.assertIn(f"{name}@{sibling}#{n}", MA_ROOTS)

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

    def test_a_write_counts_only_on_the_side_of_the_gate_the_reach_walks(self):
        """The data-bound rule (reach_findings) passes a read only when the reach itself writes the variable, not when
        it entered a definition that writes it somewhere (the chassis S3, S2's review): te_pa_row_sync is entered on a
        movement's path, and the fields only its firm branch writes are not written there."""
        r = reach.Reach(self.m, "movement")
        r.run(MA_ROOTS)
        self.assertIn("te_pa_row_sync", r.reached)
        self.assertIn("te_pa_r_inc_dues", r.writes)
        for firms in ("te_pa_r_power", "te_pa_r_goal", "te_pa_r_cn_n"):
            with self.subTest(field=firms):
                self.assertNotIn(firms, r.writes)


class TextTest(unittest.TestCase):
    """§ 7.6, the chassis S3: what a player reads of a movement actor says no "firm" or "company" and reads no company.
    The text set is the loc fields the movement reach walks, the ledger lines of the verbs it writes, and the keys the
    GUI types that draw a movement actor (MA_GUI_ROOTS and the types they draw) name, followed through splices, named
    keys, GetCustom and concept links. A key whose wording may stand goes in TEXT_ALLOW with the reason."""

    @classmethod
    def setUpClass(cls):
        import gui_test_helpers as g
        cls.m, _ = build()
        cls.loc = g.load_loc()
        cls.tset = reach.text_set(cls.m, MA_ROOTS, MA_GUI_ROOTS, cls.loc)

    def test_a_movement_actors_text_says_no_firm(self):
        found = reach.text_findings(self.m, MA_ROOTS, MA_GUI_ROOTS, self.loc, self.tset)
        left = [str(f) for f in found if f.key not in TEXT_ALLOW]
        self.assertEqual(left, [], "a movement actor's text names a firm or reads a company: give the movement its own "
                                   "key (a te_pa_ma_* widget, or a line switched by the entry's kind), reword the shared "
                                   "key, or list it in TEXT_ALLOW with the reason")
        _left, unused = reach.allowed(found, TEXT_ALLOW)
        self.assertEqual(unused, [], "a TEXT_ALLOW row no finding uses: drop it")

    def test_no_widget_that_draws_a_movement_actor_reads_a_company(self):
        """S2's review, point 4: a company read on a movement returns nothing, with no log line."""
        self.assertEqual([str(f) for f in reach.gui_company_reads(self.m, MA_GUI_ROOTS)], [])

    def test_the_set_holds_the_rows_page_and_ledger_lines(self):
        for key in ("te_pa_ma_row_dues", "te_pa_ma_page_posture_tt", "te_pa_ma_ledger_row_named",
                    "te_pa_ma_ledger_row_gone", "te_pa_ma_roster_header", "te_pa_ma_inc_dues_tt",
                    # the verbs a movement actor's path writes: the AI's posture (shared), weakening, a new voice
                    "te_pa_ledger_verb_14", "te_pa_ledger_verb_15", "te_pa_ledger_verb_16", "te_pa_ledger_verb_343",
                    "te_pa_ledger_verb_344", "te_pa_ledger_ma_voice_named",
                    # shared keys the page draws, and what they splice
                    "te_pa_aw_recent_none", "te_pa_ledger_row_tt", "te_pa_ledger_row_ago_tt", "te_pa_posture_favored"):
            with self.subTest(key=key):
                self.assertIn(key, self.tset)
        # switched by kind: the firm's ledger row and its verbs are no movement actor's
        for key in ("te_pa_ledger_row_named", "te_pa_ledger_row_gone", "te_pa_ledger_row_unknown", "te_pa_ledger_verb_1",
                    "te_pa_ledger_verb_9", "te_pa_aw_pick", "te_pa_row_funds_tt"):
            with self.subTest(switched=key):
                self.assertNotIn(key, self.tset)
        self.assertGreater(len(self.tset), 70)

    def test_a_firm_word_planted_in_the_set_fails(self):
        """The check is shown to fail: a firm's word or a company read planted in a key of each source (a verb the turn
        writes, a shared verb, the movement's ledger row, a shared label the page draws, a key one splices) is found;
        the same planted in the firm's own ledger row, which a movement actor's line no longer draws, is not."""
        planted = {
            "te_pa_ledger_verb_343": "is weakening, as a failing firm does",
            "te_pa_ledger_verb_14": "is now $te_pa_posture_favored$ by the state, as its companies are",
            "te_pa_ma_ledger_row_named": "#b [ScriptContainer.MakeScope.Var('te_pa_l_actor').GetCompany.GetName]#!",
            "te_pa_aw_recent_none": "Nothing recorded of the firm lately.",
            "te_pa_posture_restrained": "Restrained, as a firm",
        }
        for key, text in planted.items():
            with self.subTest(planted=key):
                loc = dict(self.loc)
                loc[key] = text
                found = reach.text_findings(self.m, MA_ROOTS, MA_GUI_ROOTS, loc)
                self.assertIn(key, {f.what for f in found})
        loc = dict(self.loc)
        loc["te_pa_ledger_row_gone"] = "#b A dissolved firm#! (a firm's line alone)"
        self.assertNotIn("te_pa_ledger_row_gone", {f.what for f in reach.text_findings(self.m, MA_ROOTS, MA_GUI_ROOTS,
                                                                                         loc)})

    def test_every_form_of_a_company_read_or_a_link_is_followed(self):
        """S3's review: the forms the first check let through are found. In loc, a company read through the loc's own
        form (SCOPE.sCompany), a concept linked as [Concept('concept_x', ...)] (its description is read), and an
        inline hover (#tooltippable;tooltip:<key>, plain and with the tooltip tag), each planted in a different key a
        movement's page draws, the hovered or linked key one that names firms. In the markup, FancyTooltip_Company in a
        type that draws a movement actor, and a scripted GUI's ExecuteTooltip whose lines name firms."""
        import dataclasses
        import gui_test_helpers as g
        loc = dict(self.loc)
        planted = {   # key planted -> its text, the key the check must find
            "te_pa_ma_page_griev_tt": ("Grievance [SCOPE.sCompany('te_pa_mv_firm').GetName]", "te_pa_ma_page_griev_tt"),
            "te_pa_ma_page_fv": ("[Concept('concept_te_pa_favor','Favor')]: #v 1#!", "concept_te_pa_favor_desc"),
            "te_pa_ma_page_stand": ("#tooltippable;tooltip:te_pa_how_posture Standing#!: #v 1#!", "te_pa_how_posture"),
            "te_pa_ma_page_conn": ("#tooltippable;tooltip:[GetPlayer.GetTooltipTag],te_pa_aw_pick Connections#!",
                                   "te_pa_aw_pick"),
        }
        for key, (text, _found) in planted.items():
            loc[key] = text
        found = {f.what for f in reach.text_findings(self.m, MA_ROOTS, MA_GUI_ROOTS, loc)}
        for key, (_text, want) in planted.items():
            with self.subTest(planted=key):
                if want != key:   # a hovered or linked key the set did not hold before
                    self.assertNotIn(want, self.tset)
                self.assertIn(want, found)
        types = g.mod_types()
        types["te_pa_ma_row"] = dataclasses.replace(
            types["te_pa_ma_row"], body=types["te_pa_ma_row"].body + "\ntooltipwidget = { FancyTooltip_Company = {} }\n")
        types["te_pa_ma_page_header"] = dataclasses.replace(
            types["te_pa_ma_page_header"], body=types["te_pa_ma_page_header"].body
            + "\ntooltip = \"[GetScriptedGui('te_pa_sa_inquiry_sgui').ExecuteTooltip( GuiScope.SetRoot( GetPlayer.MakeScope"
              " ).End )]\"\n")
        self.assertIn(("gui_company", "gui:te_pa_ma_row", "FancyTooltip_Company"),
                      {f.key for f in reach.gui_company_reads(self.m, MA_GUI_ROOTS, types)})
        tset = reach.text_set(self.m, MA_ROOTS, MA_GUI_ROOTS, self.loc, types)
        self.assertIn("te_pa_sa_inquiry_does_tt",
                      {f.what for f in reach.text_findings(self.m, MA_ROOTS, MA_GUI_ROOTS, self.loc, tset)})
        # the templates the movement's markup uses are read with it
        self.assertIn("template:te_pa_fontsize_row", reach.ma_gui_bodies(str(self.m.root), MA_GUI_ROOTS))


class KindCompareTest(unittest.TestCase):
    """S3's review: the engine logs "Left side and right side during comparison were of different types (left was
    'political_movement', right was 'company')" at each comparison of a movement with a company (read in game on
    2026-12-01, 192 lines in a few seconds from te_pa_page_recent_n, which a firm's page reads every frame, once a
    movement actor's lines were in the ledger). In a walk over the ledger a line's actor is compared only after its kind
    (te_pa_l_akind) or a firm-only verb is tested, and its target only after its verb (pa_actor_reach's
    ledger_compare_findings)."""

    def test_no_ledger_line_is_compared_across_kinds(self):
        self.assertEqual([str(f) for f in reach.ledger_compare_findings(ROOT)], [])

    def test_the_comparison_seen_in_game_is_found(self):
        seen = ("te_pa_page_recent_n = {\n\tvalue = 0\n\tvar:te_pa_r_firm = {\n\t\towner = {\n\t\t\tevery_in_list = {\n"
                "\t\t\t\tvariable = te_pa_ledger_view\n\t\t\t\tlimit = {\n\t\t\t\t\tvar:te_pa_l_known ?= 1\n"
                "\t\t\t\t\tNOT = { has_variable = te_pa_l_gone }\n\t\t\t\t\tvar:te_pa_l_actor ?= root.var:te_pa_r_firm\n"
                "\t\t\t\t}\n\t\t\t\tadd = 1\n\t\t\t}\n\t\t}\n\t}\n}\n")
        found = reach.ledger_compare_findings(ROOT, {"common/script_values/planted.txt": seen})
        self.assertEqual([(f.what, f.where) for f in found], [("te_pa_l_actor", "te_pa_page_recent_n")])
        # guarded by the line's kind, or by a verb only a firm writes, it passes; by a shared posture verb it does not
        for guard, finds in (("var:te_pa_l_akind ?= 2", False), ("NOT = { has_variable = te_pa_l_akind }", False),
                             ("var:te_pa_l_verb ?= 126", False), ("var:te_pa_l_verb ?= 15", True)):
            with self.subTest(guard=guard):
                text = seen.replace("var:te_pa_l_actor ?=", guard + "\n\t\t\t\t\tvar:te_pa_l_actor ?=")
                self.assertEqual(bool(reach.ledger_compare_findings(ROOT, {"common/x.txt": text})), finds)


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
