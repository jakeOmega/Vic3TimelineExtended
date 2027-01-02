"""Private Actors, the second pass's window track (plan docs/superpowers/plans/2026-11-28-private-actors-second-pass.md,
Tasks W1 and W2; spec docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.6): the reasons as
keywords, the petition box, the roster's row on one line, and the Private Actors window, a page a firm.

What is pinned here:

- every reason code in te_pa_goals_effects.txt's header has its keyword: a game concept with a name of one or two
  words and a _desc, reached through te_pa_reason_keyword (the row's custom loc), the sixteen of § 6.6, each on the
  codes § 6.6 gives it;
- every goal has its game concept (2026-11-29), its name spliced from the goal's own, its _desc short enough for a
  hover and linking the keywords of its own reasons, and every place that labels a goal (the row, the page's header
  and goal bars, the overview's Common Goal box) prints the link;
- the second in-game look's two leftovers: Reach's largest part is marked only while Reach prints above 0%, and the
  overview's Market Power box names a firm only while its stored figure prints above 0 (te_pa_tab_has_top), with the
  overview stored at the end of the pulse that runs the version check;
- the petition box reads the country's move live (te_pa_move_firm and the frame's other variables, the firm's posture
  through the company), never a row's copy, shows only while a move is under way, and its three buttons are the
  scripted GUIs that answer now, under the own-country guard, each with its reasons and its effect on hover;
- the roster's row is one line: no detail mounted under it, no Show Details, the petition mark read live, and the
  arrow that sets the window's client-side keys (te_pa_actor_focus, te_popup);
- the tab draws the box straight under the overview, narrow and full screen;
- the roster's two views (the owner, 2026-11-29): Compact, the one-line row, and Expanded, a card a firm with longer
  bars, Market Power and Boldness, the reading behind its goal and each holding by name with its strength over its
  ceiling; two buttons at the right of the Firms heading set the client-side key te_pa_roster_view, each view's list
  is gated at the list, the expanded one a fixedgridbox of fixed rows, and the expanded row reads only the row's copy
  and keeps every hover the compact row has (RosterViewTest);
- the window (Task W2): instanced in te_popups on te_popup = pa_actor, the firms on buttons at the left and the shown
  firm's page at the right, built only while it is the one shown; every Abroad row field the page reads is written
  (its te_pa_r_ fields are test_private_actors.py's RowsTest's); its hovers read the row; its buttons are the player's own, each state action under the holding it
  acts on; the holdings in their order with the first three shown and the rest under Show All; nothing secret shown;
- the Concessions track's C7 (ConcessionSurfacesTest): a concession's legal basis by name and hover (hidden on a row
  kept quietly), No Basis as its own status, its privilege a quarter (Unpaid in words), a trading post's frontier trade
  as new money (on the card, the Abroad rows and a Funds line), Pays for Itself, the draw of investment while it
  draws, the Abroad rows' second line, and the pledge of investment rights under the law pledge.

The frame's half (the early answer clears the move before it answers, and a cleared move can't be answered again) is
test_private_actors_moves.py's EarlyAnswerTest.

Run: .venv/bin/python -m pytest test_private_actors_window.py -q
"""
import glob
import json
import os
import re
import unittest

from gui_test_helpers import PA_GUI_FILES, pa_gui
from test_banking_layout import _all_loc, _block_from, _read, _type_body

REPO = os.path.dirname(os.path.abspath(__file__))
SGUIS = os.path.join(REPO, "common", "scripted_guis", "te_pa_sguis.txt")
CONCEPTS = os.path.join(REPO, "common", "game_concepts", "extra_concepts.txt")
CUSTOM_LOC = os.path.join(REPO, "common", "customizable_localization", "te_pa_custom_loc.txt")
GOALS_EFFECTS = os.path.join(REPO, "common", "scripted_effects", "te_pa_goals_effects.txt")

# § 6.6's keywords: the concept's key (concept_te_pa_reason_<key>), its name, and the reason codes it stands for.
KEYWORDS = {
    "input_prices": ("Input Prices", (11,)),
    "cheap_imports": ("Cheap Imports", (21,)),
    "trouble_abroad": ("Trouble Abroad", (31,)),
    "hostile_law": ("Hostile Law", (41, 42, 45, 46)),
    "friendly_law": ("Friendly Law", (43, 44)),
    "no_tariff": ("No Tariff", (47,)),
    "market_power": ("Market Power", (51,)),
    "rival_abroad": ("Rival Abroad", (52,)),
    "unrest": ("Unrest", (61,)),
    "labor_law": ("Labor Law", (62,)),
    "strike": ("Strike", (63,)),
    "harsh_town": ("Harsh Town", (64,)),
    "tech_gap": ("Technology Gap", (71,)),
    "failing": ("Failing", (81, 82, 85)),
    "slump": ("Slump", (83,)),
    "ownership_law": ("Ownership Law", (84,)),
}
SHAPES = ("grant", "stand", "refuse")
# The eight goals in code order (te_pa_goal 1-8), each a game concept concept_te_pa_goal_<g> (the owner, 2026-11-29:
# "could (should?) the goals also be concepts?").
GOALS = ("inputs", "market", "abroad", "law", "dominance", "labor", "tech", "survival")
CORE_EFFECTS = os.path.join(REPO, "common", "scripted_effects", "te_pa_core_effects.txt")
CORE_VALUES = os.path.join(REPO, "common", "script_values", "te_pa_core_values.txt")


def _no_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def _txt_block(text, name):
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert m, f"no {name}"
    return _block_from(text, m.end() - 1)


def reason_codes():
    """The reason codes te_pa_goals_effects.txt's header lists, from "Reason codes" to the first line that is not a
    comment."""
    head = _read(GOALS_EFFECTS)
    head = head[head.index("# Reason codes"):]
    lines = []
    for line in head.splitlines()[1:]:
        if not line.startswith("#"):
            break
        lines.append(line)
    codes = set()
    for line in lines:
        codes |= {int(c) for c in re.findall(r"(?:^#\s+|\s{2,})(\d{2}) [a-z]", line)}
    return codes


def custom_options(name):
    """(trigger text, localization key) for each text of a customizable localization."""
    block = _txt_block(_read(CUSTOM_LOC), name)
    out = []
    for m in re.finditer(r"text = \{", block):
        inner = _block_from(block, m.end() - 1)
        trig = re.search(r"trigger = \{", inner)
        key = re.search(r"localization_key = (\w+)", inner).group(1)
        body = _block_from(inner, trig.end() - 1).strip()[1:-1] if trig else ""
        out.append((re.sub(r"\s+", " ", body).strip(), key))
    return out


class KeywordTest(unittest.TestCase):
    """§ 6.6: a keyword of one or two words for each reason, each a game concept."""

    @classmethod
    def setUpClass(cls):
        cls.loc = _all_loc()
        cls.concepts = set(re.findall(r"(?m)^(concept_\w+) = \{", _read(CONCEPTS)))

    def test_every_reason_code_has_a_keyword_concept(self):
        codes = reason_codes()
        self.assertEqual(len(codes), 22, sorted(codes))
        self.assertEqual(codes, {c for _, cs in KEYWORDS.values() for c in cs})
        options = custom_options("te_pa_reason_keyword")
        by_code = {}
        for trig, key in options:
            m = re.fullmatch(r"var:te_pa_r_reason \?= (\d+)", trig)
            if m:
                by_code[int(m.group(1))] = key
        self.assertEqual(set(by_code), codes)
        # the last text is the fallback, with no trigger
        self.assertEqual(options[-1][0], "")
        for key, (name, cs) in KEYWORDS.items():
            concept = f"concept_te_pa_reason_{key}"
            with self.subTest(keyword=key):
                self.assertIn(concept, self.concepts)
                self.assertEqual(self.loc.get(concept), name)
                self.assertLessEqual(len(name.split()), 2)
                desc = self.loc.get(f"{concept}_desc", "")
                self.assertGreaterEqual(len(desc.split()), 30, f"{concept}_desc: the rule, enough to plan around")
                self.assertNotIn("—", desc)
                for code in cs:
                    self.assertEqual(self.loc.get(by_code[code]), f"[{concept}]", by_code[code])

    def test_the_concepts_are_the_sixteen(self):
        ours = {c for c in self.concepts if c.startswith("concept_te_pa_reason_")}
        self.assertEqual(ours, {f"concept_te_pa_reason_{k}" for k in KEYWORDS})

    def test_the_row_shows_the_keyword_and_the_reading_on_hover(self):
        # the row prints the goal alone since the owner's brief of 2026-12-12; the keyword is on its cell's hover and
        # the expanded card
        row = _type_body(pa_gui(), "te_pa_firm_row")
        self.assertIn('tooltip = "te_pa_row_goal_kw_tt"', row)
        self.assertIn("ScriptContainer.GetCustom('te_pa_reason_keyword')", self.loc["te_pa_row_goal_held_tt"])
        # the figure behind the keyword is on the cell's hover: the reason's sentence, which reads the row's figure,
        # while the firm holds a goal (te_pa_row_goal_why), a plain line while it holds none
        held = self.loc["te_pa_row_goal_held_tt"]
        self.assertIn("ScriptContainer.GetCustom('te_pa_reason_text')", held)
        self.assertIn("ScriptContainer.GetCustom('te_pa_reason_keyword')", held)
        self.assertIn("ScriptContainer.GetCustom('te_pa_row_goal_why')", self.loc["te_pa_row_goal_kw_tt"])
        why = custom_options("te_pa_row_goal_why")
        self.assertEqual(why[0], ("var:te_pa_r_goal ?= 0", "te_pa_row_goal_none_tt"))
        self.assertIn(("has_variable = te_pa_r_goal", "te_pa_row_goal_held_tt"), why)
        self.assertNotIn("[", self.loc["te_pa_row_goal_none_tt"])
        self.assertIn('tooltip = "te_pa_row_goal_kw_tt"', row)
        self.assertNotIn("te_pa_reason_keyword", row)


class GoalConceptTest(unittest.TestCase):
    """The goals as concepts (the owner, 2026-11-29; gui_style_guide.md rule 3: a game term in a label is a concept)."""

    @classmethod
    def setUpClass(cls):
        cls.loc = _all_loc()
        cls.concepts = set(re.findall(r"(?m)^(concept_\w+) = \{", _read(CONCEPTS)))
        cls.gui = _no_comments(pa_gui())

    def rendered(self, value, depth=0):
        """What a hover prints: splices and concept links by their names, formatting out."""
        self.assertLess(depth, 6)
        value = re.sub(r"\$(\w+)(?:\|[^$]*)?\$", lambda m: self.rendered(self.loc[m.group(1)], depth + 1), value)
        value = re.sub(r"\[Concept\('\w+',\s*'([^']*)'\)\]", lambda m: m.group(1), value)
        value = re.sub(r"\[(concept_\w+)\]", lambda m: self.rendered(self.loc[m.group(1)], depth + 1), value)
        return re.sub(r"#\w+ ", "", value).replace("#!", "")

    def test_every_goal_has_a_concept(self):
        ours = {c for c in self.concepts if c.startswith("concept_te_pa_goal_")}
        self.assertEqual(ours, {f"concept_te_pa_goal_{g}" for g in GOALS})
        keywords = {key: codes for key, (_, codes) in KEYWORDS.items()}
        for n, g in enumerate(GOALS, 1):
            concept = f"concept_te_pa_goal_{g}"
            with self.subTest(goal=g):
                # the name is the goal's own, written once
                self.assertEqual(self.loc[concept], f"$te_pa_goal_{n}$")
                desc = self.loc[f"{concept}_desc"]
                words = len(self.rendered(desc).split())
                self.assertGreaterEqual(words, 40, "the rule, enough to plan around (loc_style_guide.md)")
                self.assertLessEqual(words, CONCEPT_MAX_WORDS, "the loc guide's ceiling, names rendered")
                self.assertNotIn("\u2014", desc)
                # every concept it links exists, and it links the keyword of each of its own reasons (the codes
                # whose tens digit is the goal's)
                for linked in re.findall(r"\[(concept_\w+)\]|\[Concept\('(\w+)'", desc):
                    name = linked[0] or linked[1]
                    self.assertIn(name, self.loc, name)
                for key, codes in keywords.items():
                    if any(code // 10 == n for code in codes):
                        self.assertIn(f"[concept_te_pa_reason_{key}]", desc, key)

    def test_the_links(self):
        for n, g in enumerate(GOALS, 1):
            with self.subTest(goal=g):
                self.assertEqual(self.loc[f"te_pa_goal_link_{g}"], f"[concept_te_pa_goal_{g}]")
                self.assertEqual(self.loc[f"te_pa_goal_link_short_{g}"],
                                 f"[Concept('concept_te_pa_goal_{g}','$te_pa_goal_short_{n}|q$')]")

    def test_every_label_prints_the_link(self):
        # the row's goal cell, the page's header and the overview's Common Goal box, through their custom loc
        for name, var, link in (("te_pa_row_goal_short", "te_pa_r_goal", "te_pa_goal_link_short_"),
                                ("te_pa_goal_link", "te_pa_r_goal", "te_pa_goal_link_"),
                                ("te_pa_ov_goal_short", "te_pa_ov_goal", "te_pa_goal_link_short_")):
            options = custom_options(name)
            with self.subTest(custom=name):
                self.assertEqual(options[:8], [(f"var:{var} ?= {n}", f"{link}{g}") for n, g in enumerate(GOALS, 1)])
                self.assertEqual(options[8:], [("", "te_pa_goal_0")])
        row = _type_body(self.gui, "te_pa_firm_row")
        self.assertIn("text = \"[ScriptContainer.GetCustom('te_pa_row_goal_short')]\"", row)
        self.assertIn("ScriptContainer.GetCustom('te_pa_goal_link')", self.loc["te_pa_aw_goal"])
        self.assertIn("'te_pa_aw_goal'", _type_body(self.gui, "te_pa_page_header"))
        self.assertEqual(self.loc["te_pa_ov_goal_line"], "Goal: [Country.GetCustom('te_pa_ov_goal_short')]")
        self.assertIn("'te_pa_ov_goal_line'", _type_body(self.gui, "te_pa_overview_panel"))
        goals = _type_body(self.gui, "te_pa_page_goals")
        for g in GOALS:
            self.assertIn(f'text = "te_pa_goal_link_short_{g}"', goals)
        # no label prints a goal's plain name any more; the hovers' headings keep it
        self.assertNotRegex(self.gui, r'text = "te_pa_goal_(?:short_)?[1-8]"')
        self.assertNotIn("te_pa_goal_name", self.loc["te_pa_aw_goal"])
        self.assertIn("te_pa_goal_name", self.loc["te_pa_row_goal_kw_tt"])

    def test_a_link_in_a_cell_with_a_hover_is_the_keywords_shape(self):
        """The goal's link sits in a cell whose own hover gives the reading, as the keyword's does: no hover on the
        word's textbox, the cell's on the widget around it."""
        row = _type_body(self.gui, "te_pa_firm_row")
        at = row.rindex("widget = {", 0, row.index("position = { 296 0 }"))
        cell = _block_from(row, row.index("{", at))
        self.assertIn('tooltip = "te_pa_row_goal_kw_tt"', cell)
        for m in re.finditer(r"textbox = \{", cell):
            box = _block_from(cell, m.end() - 1)
            self.assertNotIn("tooltip", box)


# The terms as concepts (the owner, 2026-11-29: "holding strength and trouble, and maybe holding points - any others
# you think might be worth it?", and "looks good" to the list). Each: the key its name is spliced from (None: a name of
# its own, below), and the named values its _desc reads live, so none of their figures is written into the text.
# Holding Strength takes its points and upkeep; its ceiling is a concept of its own, since all of it in one text came
# to more than 500 characters.
TERMS = {
    "strength": (None, ("te_pa_buy_points_quarter", "te_pa_buy_income_share", "te_pa_rollover_points")),
    "ceiling": (None, ("te_pa_ceiling_base", "te_pa_ceiling_posture", "te_pa_over_ceiling_year")),
    "trouble": ("te_pa_k_l_trouble", ("te_pa_cn_t_unrest_max", "te_pa_cn_t_law_hostile", "te_pa_cn_t_law_closed",
                                      "te_pa_cn_t_gov", "te_pa_cn_t_rival", "te_pa_cn_t_host_firm", "te_pa_cn_t_expel",
                                      "te_pa_cn_bribe_cut", "te_pa_cn_force_cut", "te_pa_pr_guard_cut",
                                      "te_pa_cn_trouble_wear_line", "te_pa_ex_trouble_from", "te_pa_pr_trouble_line")),
    "funds": ("te_pa_rx_l_funds", ("te_pa_funds_rate", "te_pa_funds_cap_years")),
    "connections": ("te_pa_rx_l_conn", ("te_pa_conn_start", "te_pa_conn_decay_quarter", "te_pa_move_refuse_conn",
                                        "te_pa_stall_conn", "te_pa_speed_conn")),
    "standing": ("te_pa_rx_l_stand", ("te_pa_stand_drift_quarter", "te_pa_sa_cost_line")),
    # #2459: the level Standing drifts toward, and what a granted law or tariff petition commits the government to
    "rest_level": (None, ("te_pa_stand_neutral",)),
    "pledge": (None, ("te_pa_pl_law_months", "te_pa_pl_tariff_months", "te_pa_pl_speed_months", "te_pa_favor_broken")),
    "boldness": ("te_pa_aw_bold", ("te_pa_bd_base_points", "te_pa_ld_quiet_line", "te_pa_ld_defy_line",
                                   "te_pa_ld_protector_line", "te_pa_relief_terms_bold")),
    "grievance": ("te_pa_aw_l_bd_griev", ("te_pa_griev_restrained_years", "te_pa_bd_griev_points", "te_pa_griev_fade")),
    "market_power": ("te_pa_aw_power", ("te_pa_reach_adv_lo", "te_pa_reach_adv_hi", "te_pa_cartel_power_points")),
    "posture": ("te_pa_how_sub_posture", ("te_pa_ceiling_posture",)),
    "petition": (None, ("te_pa_move_gap", "te_pa_move_countdown", "te_pa_move_refuse_conn")),
    # the Concessions track's two (the coordinator, 2026-11-29: "the concessions branch would add two more")
    "basis": (None, ("te_pa_ceiling_cn_legal_rights", "te_pa_ceiling_cn_legal_cc", "te_pa_cn_t_no_basis")),
    "privilege": ("te_pa_aw_l_priv", ("te_pa_cn_priv_mult_base", "te_pa_cn_priv_mult_full", "te_pa_cn_priv_levels_full",
                                      "te_pa_cn_trade_mult")),
    # the third pass's Favor
    "favor": ("te_pa_rx_l_fv", ("te_pa_favor_petition_mult", "te_pa_favor_refused", "te_pa_favor_broken",
                                "te_pa_favor_fade", "te_pa_favor_rest", "te_pa_favor_grace_years")),
    # the rights track's third pass (R3): how attainable a petition for investment rights is
    "reach": (None, ("te_pa_rp_reach_min", "te_pa_rp_rank_lower", "te_pa_rp_rank_equal", "te_pa_rp_rank_higher",
                     "te_pa_rp_shelter_major", "te_pa_rp_shelter_lesser", "te_pa_rp_no_interest", "te_pa_rp_reach_hard",
                     "te_pa_rp_hard_score")),
    # the pa7 follow-up (the owner, 2026-12-02: "Maybe "Investment Reduction", with that as a new concept explaining it
    # is money they would normally invest that instead goes to their Funds?"): what a firm keeps back, which states no
    # figure of its own
    "investment_reduction": (None, ()),
    # the review of #2285 (the owner, 2026-12-02, on the Throughput hover: "I think people understand it better when we
    # define intermediate concepts, usually"): the share of a building type's levels the cartels hold, by strength,
    # which the company throughput bonus times makes the cut; it states no figure of its own
    "cartel_control": (None, ()),
    # P1 of the 2026-12-03 play-test notes and issue #2289: Hold, the levels a firm counts in its market, a concept of
    # its own since Market Power's rule and Hold's together came to more than 500 characters; it states no figure
    "hold": (None, ()),
    # issue #2490: the firm's main building type, read from the levels it owns, and the margin that moves it
    "main_type": (None, ("te_pa_main_margin_more",)),
    # F6 of the 2026-12-07 play-test feedback (the owner: "In vanilla companies do not do any research. The concept says
    # that the company does pay for its research. But what is that research?")
    "firm_research": (None, ("te_pa_research_lab_share", "te_pa_gen_research_lab_extra")),
    # the privileges spec (§ 11): a firm's and an organization's grants, and the two sums they make
    "pv_privilege": (None, ("te_pa_pv_tf_revoke_rise", "te_pa_pv_tenure_years")),
    "pv_liability": (None, ("te_pa_gen_pv_ovs_neg_favor",)),
    "pv_entr": (None, ("te_pa_favor_rest", "te_pa_fv_rest_most", "te_pa_pv_entr_price", "te_pa_pv_fallout_per_point",
                       "te_pa_bd_entr_most", "te_pa_pv_clout_ceiling", "te_pa_pv_clout_conn")),
    # the owner, 2026-12-08: Entrenchment's tenure and the state at its line were named inline in four texts
    "pv_tenure": (None, ("te_pa_pv_tf_entr_rise", "te_pa_pv_tf_revoke_rise", "te_pa_pv_tenure_years")),
    "pv_entitled": (None, ("te_pa_pv_line", "te_pa_pv_om_law_extra", "te_pa_pv_ent_liab", "te_pa_pv_ent_full",
                            "te_pa_pt_mv_support", "te_pa_pv_om_brave_most")),
    "pv_burden": (None, ("te_pa_ml_burden_least", "te_pa_ml_burden_most")),
    # the grant picker (the owner, 2026-12-08: "negotiate and imposed as concepts, so players know that they apply when
    # you do/don't have favors"): a liability's two modes, its popup's column heads
    "pv_negotiated": (None, ("te_pa_gen_pv_ovs_neg_favor",)),
    "pv_imposed": (None, ("te_pa_favor_hostile",)),
    # the owner, 2026-12-08 ("'Firm gains a procurement contract' - procurement contract should be a concept. Same for
    # others"): each grant's own, a firm's and an organization's Special Oversight one (test_pa_privileges.py holds each
    # to its grant's side and weight and to the lines that link it)
    "pv_charter": (None, ("te_pa_charter_conn",)),
    "pv_champ": (None, ("te_pa_gen_pv_champ_up_auth",)),
    "pv_seat": (None, ("te_pa_pv_seat_ceiling", "te_pa_pv_seat_conn_year", "te_pa_gen_pv_seat_up_auth")),
    "pv_proc": (None, ("te_pa_gen_pv_proc_up_auth",)),
    # the firm privileges of 2026-12-08
    "pv_rsg": (None, ("te_pa_pv_rsg_reg_ceiling", "te_pa_pv_rsg_back_value")),
    "pv_ext": (None, ("te_pa_pv_ext_cn_ceiling", "te_pa_pv_ext_cn_more", "te_pa_bd_ext_points",
                      "te_pa_gen_pv_ext_up_auth")),
    "pv_tax": (None, ("te_pa_pv_tax_funds_share",)),
    "pv_llc": (None, ("te_pa_bd_llc_points", "te_pa_gen_pv_llc_up_auth")),
    "pv_oversight": (None, ("te_pa_pv_ovs_expose", "te_pa_pv_ovs_reg_ceiling", "te_pa_pv_ovo_cell_ceiling",
                            "te_pa_gen_pv_ovs_up_bur", "te_pa_gen_pv_ovs_up_auth")),
    "pv_gold": (None, ("te_pa_pv_gold_share", "te_pa_bd_gold_points", "te_pa_gen_pv_gold_up_bur")),
    "pv_ip": (None, ("te_pa_pv_ip_research_more", "te_pa_pv_ip_ceiling", "te_pa_pv_ip_auth")),
    "pv_levy": (None, ("te_pa_levy_share",)),
    "pv_scr": (None, ("te_pa_pv_scr_cn_ceiling",)),
    "pv_util": (None, ("te_pa_pv_util_cartel_cap",)),
    "pv_lcd": (None, ()),
    "pv_pol": (None, ("te_pa_gen_pv_pol_up_auth",)),
    "pv_recog": (None, ("te_pa_ml_recog_pts", "te_pa_ceiling_org_recog", "te_pa_org_stand_recog",
                        "te_pa_osa_recog_conn", "te_pa_osa_recog_fv")),
    "pv_pat": (None, ("te_pa_pv_pat_mil", "te_pa_gen_pv_pat_up_bur", "te_pa_gen_pv_pat_up_auth")),
    "pv_media": (None, ("te_pa_pv_media_attract", "te_pa_pv_media_stand", "te_pa_gen_pv_media_up_auth")),
    "pv_thr": (None, ("te_pa_pv_media_attract", "te_pa_pv_thr_ceiling", "te_pa_gen_pv_thr_up_auth")),
    "pv_excl": (None, ("te_pa_pv_excl_ceiling", "te_pa_pv_excl_dues_mult", "te_pa_pv_excl_mil",
                       "te_pa_pv_excl_rival_ceiling")),
    "pv_fund": (None, ("te_pa_pv_fund_mil",)),
    "pv_dep": (None, ("te_pa_pv_dep_ceiling", "te_pa_pv_dep_other_ceiling")),
    "pv_adm": (None, ("te_pa_pv_adm_ceiling", "te_pa_pv_adm_conn_year", "te_pa_pv_adm_stand", "te_pa_pv_adm_mil",
                      "te_pa_pv_adm_back_value")),
    "pv_rsv": (None, ("te_pa_pv_rsv_clout_share",)),
    # the organization liabilities of 2026-12-09
    "pv_pob": (None, ("te_pa_pv_pob_conn_mult", "te_pa_gen_pv_pob_up_auth")),
    "pv_asm": (None, ("te_pa_pv_asm_ceiling", "te_pa_gen_pv_asm_up_auth")),
    "pv_frz": (None, ("te_pa_pv_frz_price_mult", "te_pa_gen_pv_frz_up_bur")),
    "pv_inj": (None, ("te_pa_gen_pv_inj_up_bur", "te_pa_gen_pv_inj_up_auth")),
    "pv_neu": (None, ("te_pa_pv_neu_stand", "te_pa_gen_pv_neu_up_bur", "te_pa_gen_pv_neu_up_auth")),
    "pv_ban": (None, ("te_pa_ml_repress_banned",)),
    # a Regional Bloc's privileges (Phase 2, slice c3a)
    "pv_fis": (None, ("te_rb_pv_fis_tax", "te_rb_pv_fis_ceil", "te_pa_gen_pv_fis_up_auth")),
    "pv_blk": (None, ("te_rb_pv_blk_share", "te_rb_pv_blk_ceil")),
    "pv_rco": (None, ("te_rb_pv_rco_ceil", "te_pa_gen_pv_rco_up_auth")),
    "pv_veto": (None, ("te_rb_pv_veto_ceil", "te_rb_pv_veto_lev", "te_pa_gen_pv_veto_up_auth")),
    "pv_lpc": (None, ("te_rb_pv_lpc_ceil", "te_rb_pv_lpc_calm", "te_pa_gen_pv_lpc_up_auth")),
    # its liabilities (slice c3b)
    "pv_icp": (None, ("te_rb_lb_icp_ceil", "te_pa_gen_pv_icp_up_bur")),
    "pv_rcl": (None, ("te_rb_lb_rcl_tax", "te_rb_lb_rcl_ceil", "te_pa_gen_pv_rcl_up_auth")),
    "pv_cgr": (None, ("te_rb_lb_cgr_lev", "te_pa_gen_pv_cgr_up_auth")),
    "pv_rcv": (None, ("te_pa_gen_pv_rcv_up_bur", "te_pa_gen_pv_rcv_up_auth")),
    # eight a side (2026-12-11)
    "pv_hrc": (None, ("te_rb_h_unitary", "te_rb_pv_hrc_ceil", "te_pa_gen_pv_hrc_up_auth")),
    "pv_sez": (None, ("te_rb_pv_sez_build", "te_rb_pv_sez_ceil", "te_pa_gen_pv_sez_up_auth", "te_pa_gen_pv_sez_up_bur")),
    "pv_min": (None, ("te_rb_pv_min_coop", "te_rb_pv_min_stand", "te_rb_pv_min_ceil", "te_pa_gen_pv_min_up_auth")),
    "pv_rap": (None, ("te_rb_lb_rap_ceil", "te_rb_lb_rap_lev", "te_pa_gen_pv_rap_up_auth")),
    "pv_apg": (None, ("te_rb_lb_apg_ceil", "te_rb_lb_apg_lev", "te_pa_gen_pv_apg_up_auth")),
    "pv_gfd": (None, ("te_rb_lb_gfd_ceil", "te_pa_gen_pv_gfd_up_auth")),
    "pv_ufm": (None, ("te_rb_lb_ufm_income", "te_pa_gen_pv_ufm_up_auth", "te_pa_gen_pv_ufm_up_bur")),
    # a Criminal Network's privileges (Phase 3, step 4a)
    "pv_trc": (None, ('te_crim_pv_trc_heat', 'te_crim_pv_trc_turf', 'te_crim_pv_trc_crk', 'te_pa_gen_pv_trc_up_auth',)),
    "pv_cor": (None, ('te_crim_pv_cor_cpl', 'te_pa_gen_pv_cor_up_auth',)),
    "pv_inf": (None, ('te_crim_pv_inf_org', 'te_crim_pv_inf_org_intel', 'te_crim_pv_inf_ex', 'te_crim_pv_inf_griev', 'te_pa_gen_pv_inf_up_auth',)),
    "pv_mch": (None, ('te_crim_pv_mch_conn_div', 'te_crim_pv_mch_legit', 'te_crim_pv_mch_cbo', 'te_pa_gen_pv_mch_up_auth',)),
    "pv_vic": (None, ('te_crim_pv_vic_heat', 'te_crim_pv_vic_tax', 'te_crim_pv_vic_inc', 'te_pa_gen_pv_vic_up_auth',)),
    "pv_len": (None, ('te_crim_pv_len_heat', 'te_crim_pv_len_ex', 'te_crim_pv_len_stand', 'te_pa_gen_pv_len_up_auth',)),
    "pv_mus": (None, ('te_crim_pv_mus_unions', 'te_crim_pv_mus_heat', 'te_crim_pv_mus_inc', 'te_pa_gen_pv_mus_up_auth',)),
    "pv_dna": (None, ('te_crim_pv_dna_conn', 'te_crim_pv_dna_ex', 'te_pa_gen_pv_dna_up_auth',)),
    # its liabilities (step 4b)
    "pv_stf": (None, ('te_crim_lb_stf_ex', 'te_pa_gen_pv_stf_up_auth',)),
    "pv_afo": (None, ('te_crim_lb_afo_inc', 'te_crim_lb_afo_launder', 'te_pa_gen_pv_afo_up_auth',)),
    "pv_wit": (None, ('te_crim_lb_wit_pros', 'te_pa_gen_pv_wit_up_auth',)),
    "pv_mcr": (None, ('te_crim_lb_mcr_cen', 'te_crim_lb_mcr_heat', 'te_crim_lb_mcr_turmoil', 'te_pa_gen_pv_mcr_up_auth',)),
    "pv_aml": (None, ('te_crim_lb_aml_cpl', 'te_crim_lb_aml_inc', 'te_pa_gen_pv_aml_up_bur',)),
    "pv_cus": (None, ('te_crim_lb_cus_cpl', 'te_crim_lb_cus_ports', 'te_pa_gen_pv_cus_up_auth',)),
    "pv_csp": (None, ('te_crim_lb_csp_shield', 'te_pa_gen_pv_csp_up_auth',)),
    "pv_acc": (None, ('te_crim_lb_acc_cbo', 'te_crim_lb_acc_ex', 'te_pa_gen_pv_acc_up_bur',)),
    # Issue #2453 (the owner's play-test note of 2026-12-08: a term only named, never explained, is as helpful as "we
    # give the firm a sproink"): an organization's militancy and holdings, named generically (its page names them by
    # kind), and a firm's four holdings beside its cartel and town, named from te_pa_holding_<h>
    # (the stage readings moved to concept_te_pa_org_stage, #2459)
    "militancy": (None, ()),
    "open_body": (None, ("te_pa_orgv_rally_reach_div", "te_pa_orgv_rally_reach_min", "te_pa_orgv_rally_reach_max",
                         "te_pa_ceiling_base", "te_pa_ceiling_org_recog")),
    "cells": (None, ("te_pa_orgv_rally_reach_div", "te_pa_orgv_rally_reach_min", "te_pa_orgv_rally_reach_max",
                     "te_pa_ceiling_cell_base", "te_pa_ceiling_cell_mil_div", "te_pa_ceiling_police_step",
                     "te_pa_ceiling_cell_home_affairs")),
    "armed_wing": (None, ("te_pa_orgv_rally_reach_div", "te_pa_orgv_rally_reach_min", "te_pa_orgv_rally_reach_max",
                          "te_pa_ceiling_arm_base", "te_pa_ceiling_arm_mil_div", "te_pa_ceiling_police_step",
                          "te_pa_org_convict_hold_months")),
    "regulator": ("te_pa_holding_reg", ("te_pa_reg_capture_conn", "te_pa_ceiling_reg_conn_div", "te_pa_ceiling_reg_admin")),
    "press": ("te_pa_holding_press", ("te_pa_press_own_cut", "te_pa_press_push", "te_pa_press_cm_extra",
                                      "te_pa_press_stand_cut", "te_pa_press_discredit")),
    "foundation": ("te_pa_holding_found", ("te_pa_found_stand_below", "te_pa_gen_found_education",
                                           "te_pa_gen_found_mortality", "te_pa_found_stand_year",
                                           "te_pa_ceiling_found_literacy", "te_pa_ceiling_found_literacy_line",
                                           "te_pa_found_taint")),
    "laboratory": ("te_pa_holding_lab", ("te_pa_gen_research_lab_extra", "te_pa_gen_lab_throughput",
                                         "te_pa_lab_strict_factor", "te_pa_ceiling_lab_ip", "te_pa_ceiling_lab_mos",
                                         "te_pa_lab_robbed")),
    # the window's holding cards (the owner, 2026-12-08: "We should ensure every type of holding has a concept
    # associated"): the cartel, the company town, the concessions and an organization's locals
    "cartel": ("te_pa_holding_cartel", ("te_pa_cartel_power_points", "te_pa_cartel_funds_extra")),
    "town": ("te_pa_holding_town", ("te_pa_gen_town_sol", "te_pa_gen_town_migration", "te_pa_gen_town_throughput",
                                    "te_pa_town_conn_year", "te_pa_town_to_mild")),
    "concession": ("te_pa_holding_concession", ("te_pa_cn_trouble_wear_line",)),
    # the late-era holdings (te_pa_late_values.txt)
    "lch": ("te_pa_holding_lch", ("te_pa_lch_launch_most", "te_pa_lch_funds_extra")),
    "sec": ("te_pa_holding_sec", ("te_pa_sec_trouble_most",)),
    "lob": ("te_pa_holding_lob", ("te_pa_lob_cm_extra",)),
    "dat": ("te_pa_holding_dat", ("te_pa_dat_power_pts", "te_pa_dat_intel_most")),
    "off": ("te_pa_holding_off", ("te_pa_off_shelter_most",)),
    "locals": ("te_pa_lc_page_title", ("te_pa_lc_support_step", "te_pa_lc_max", "te_pa_gen_lc_radicals",
                                       "te_pa_gen_lc_support")),
    # Actionable Secrecy (spec 2026-12-09-pa-subnational-criminal-corruption-design.md § 2.1): a network or armed wing we
    # know of and cannot reach, and the months an exposure Locates it for
    "unlocated": (None, ("te_pa_org_known_months",)),
}
TERM_NAMES = {"pledge": "Pledge", "rest_level": "Resting Level", "strength": "Holding Strength", "ceiling": "Ceiling", "petition": "Petition", "basis": "Legal Basis",
              "reach": "Reach", "investment_reduction": "Investment Reduction", "cartel_control": "Cartel Control",
              "hold": "Hold", "main_type": "Main Building Type", "firm_research": "Firm Research", "pv_privilege": "Privilege", "pv_liability": "Liability",
              "pv_entr": "Entrenchment", "pv_tenure": "Tenure", "pv_negotiated": "Negotiated", "pv_imposed": "Imposed", "pv_entitled": "Entitlement", "pv_burden": "Burden", "pv_charter": "Monopoly Charter",
              "pv_champ": "National Champion", "pv_seat": "Council Seat", "pv_proc": "Procurement Contract",
              "pv_rsg": "Regulatory Autonomy", "pv_ext": "Overseas Charter", "pv_tax": "Tax Exemption",
              "pv_llc": "Limited Liability", "pv_oversight": "Special Oversight", "pv_gold": "State Golden Share", "pv_ip": "Compulsory IP Licensing",
              "pv_levy": "Cartel Rent Levy", "pv_scr": "Investment Screening", "pv_util": "Public Utility",
              "pv_lcd": "Labor Consent Decree", "pv_pol": "Political Activity Bar", "pv_recog": "Legal Recognition", "pv_pat": "Patronage Appointments",
              "pv_media": "State Media Access", "pv_thr": "Media Blackout", "pv_ban": "Proscription",
              "pv_excl": "Exclusive Representation", "pv_fund": "Public Funding", "pv_dep": "Auxiliary Deputization",
              "pv_adm": "Delegated Administration", "pv_rsv": "Guaranteed Representation",
              "pv_pob": "Public-Office Ban", "pv_asm": "Assembly and Uniform Restrictions", "pv_frz": "Asset Freeze",
              "pv_inj": "Direct-Action Injunction", "pv_neu": "Political Neutrality Clause",
              "pv_fis": "Fiscal Autonomy", "pv_blk": "Development Grants", "pv_rco": "Regulatory Carve-Out",
              "pv_veto": "Regional Veto", "pv_lpc": "Local Police Control",
              "pv_icp": "Internal Market Preemption", "pv_rcl": "Revenue Clawback", "pv_cgr": "Conditional Grants",
              "pv_rcv": "Federal Receivership", "pv_hrc": "Home Rule Charter", "pv_sez": "Special Economic Zone",
              "pv_min": "Regional Affairs Ministry", "pv_rap": "Reapportionment", "pv_apg": "Appointed Governors",
              "pv_gfd": "Guard Federalization", "pv_ufm": "Unfunded Mandates",
              "pv_trc": "Informal Truce", "pv_cor": "Protected Smuggling Corridor", "pv_inf": "Informant Network",
              "pv_mch": "Political Machine Deal", "pv_vic": "Tolerated Vice Districts", "pv_len": "Leniency for Cooperation",
              "pv_mus": "Hired Muscle", "pv_dna": "Deniable Asset",
              "pv_stf": "Special Task Force", "pv_afo": "Asset Forfeiture", "pv_wit": "Witness Protection",
              "pv_mcr": "Militarized Crackdown", "pv_aml": "Anti-Money-Laundering Mandate",
              "pv_cus": "Customs Inspection Regime", "pv_csp": "Conspiracy Statute", "pv_acc": "Anti-Corruption Commission",
              "militancy": "Militancy", "open_body": "Open Body", "cells": "Secret Network", "armed_wing": "Armed Wing",
              "unlocated": "Unlocated"}
# A figure a text may still write: the scale every term runs on, and the point price's curve (one point at 50
# costs five times one at 0), which no single named value states.
# A grant's weight, which its concept states as a figure (test_pa_privileges.py holds it to the table's).
TERM_FIGURES = {"strength": {"50", "0"}, "market_power": {"25"}, **{f"pv_{g}": {"2"} for g in ("charter", "champ", "ext", "ban", "excl", "dep",
                                                                        "adm", "rsv", "fis", "veto", "rcv", "hrc", "trc",
                                                                        "mch", "mcr", "csp")},
                **{f"pv_{g}": {"1"} for g in ("seat", "proc", "rsg", "tax", "llc", "oversight", "gold", "ip", "levy",
                                              "scr", "util", "lcd", "pol",
                                              "recog", "pat", "media", "thr", "fund",
                                              "pob", "asm", "frz", "inj", "neu", "blk", "rco", "lpc",
                                              "icp", "rcl", "cgr", "sez", "min", "rap", "apg", "gfd",
                                              "ufm", "cor", "inf", "vic", "len", "mus", "dna",
                                              "stf", "afo", "wit", "aml", "cus", "acc")}}
# A fraction is a numeral in rules text (tooltip_style_guide.md rule 4): the seat's 25% less pressure for a law
# (1 minus te_pa_pv_seat_law_mult) and the contract's 0.25% of GDP cap (te_pa_pv_proc_gdp_cap) are typed figures.
TERM_FIGURES["pv_seat"] = {"1", "25"}
TERM_FIGURES["pv_proc"] = {"1", "0", "25"}
# A Private Actors concept runs to at most 120 words, the top of loc_style_guide.md's 40 to 120 for a concept, counted
# as a hover prints it (names rendered). It replaced a 500-character cap copied from long_tooltip_audit, which reads
# GUI-referenced keys and not concepts: that cap left a dozen terms packed to 495 to 499 characters, the clipped style
# tooltip_style_guide.md asks writers to leave, and a concept laid out as rule 11 asks (meaning, formula, a list of
# effects, the threshold) needs more room than that (owner, 2026-12-11, #2459).
CONCEPT_MAX_WORDS = 120
SCRIPT_VALUES_DIR = os.path.join(REPO, "common", "script_values")
VANILLA_CONCEPTS = os.path.join(REPO, "vanilla_parsed", "common", "game_concepts.json")


# U2 of the play-test notes of 2026-12-03 ("aims should be concepts. Kinds probably should as well"): an organization's
# eight aims in code order (te_pa_goal 301-308), each key its own in script (te_pa_p_o_<aim>_value), and the four kinds
# built (te_pa_gen_org_arch 1-4; the Reform league, 4, slice D's).
ORG_AIMS = (("demand", 301), ("recog", 302), ("growth", 303), ("resist", 304), ("power", 305), ("share", 306),
            ("auton", 307), ("defend", 308))
ORG_KINDS = (("union", 1), ("vanguard", 2), ("national", 3), ("reform", 4))
# The aims each kind pursues, as its concept names them: Labor's Share is the Union's alone (te_pa_p_o_share_value reads
# te_pa_gen_org_arch = 1), Power the Vanguard or paramilitary's (arch 2), Autonomy the National organization's (arch 3),
# Recognition every kind's but the Vanguard's (te_pa_osa_recognizable), and Defend Its Own only a side's (te_pa_orgv_left
# or te_pa_orgv_right, which leave out the National organization and the Reform league).
ORG_KIND_AIMS = {
    "union": {"demand", "recog", "growth", "resist", "share", "defend"},
    "vanguard": {"demand", "growth", "resist", "defend", "power"},
    "national": {"demand", "recog", "growth", "resist", "auton"},
    "reform": {"demand", "recog", "growth", "resist"},
}
ORGV_VALUES = os.path.join(REPO, "common", "script_values", "te_pa_orgv_values.txt")
ORGV_C_VALUES = os.path.join(REPO, "common", "script_values", "te_pa_orgv_c_values.txt")
ORGV_EFFECTS = os.path.join(REPO, "common", "scripted_effects", "te_pa_orgv_effects.txt")
GEN_CUSTOM_LOC = os.path.join(REPO, "common", "customizable_localization", "te_pa_gen_custom_loc.txt")


class OrgConceptTest(unittest.TestCase):
    """An organization's aims and kinds as concepts, on the goals' pattern (GoalConceptTest)."""

    @classmethod
    def setUpClass(cls):
        cls.loc = _all_loc()
        cls.concepts = set(re.findall(r"(?m)^(concept_\w+) = \{", _read(CONCEPTS)))

    def rendered(self, value, depth=0):
        """What a hover prints, as long_tooltip_audit counts it: splices and concept links by their names, formatting
        out, a data expression one character."""
        self.assertLess(depth, 6)
        value = re.sub(r"\$(\w+)(?:\|[^$]*)?\$", lambda m: self.rendered(self.loc[m.group(1)], depth + 1), value)
        value = re.sub(r"\[Concept\('\w+',\s*'([^']*)'\)\]", lambda m: m.group(1), value)
        value = re.sub(r"\[(concept_\w+)\]", lambda m: self.rendered(self.loc[m.group(1)], depth + 1), value)
        value = re.sub(r"\[[^\]]*\]", "1", value)
        return re.sub(r"#\w+ ", "", value).replace("#!", "")

    def check_desc(self, concept):
        desc = self.loc[f"{concept}_desc"]
        words = len(self.rendered(desc).split())
        self.assertGreaterEqual(words, 40, "the rule, enough to plan around (loc_style_guide.md)")
        self.assertLessEqual(words, CONCEPT_MAX_WORDS, "the loc guide's ceiling, names rendered")
        self.assertNotIn("\u2014", desc)
        for linked in re.findall(r"\[(concept_\w+)\]|\[Concept\('(\w+)'", desc):
            name = linked[0] or linked[1]
            self.assertIn(name, self.loc, name)
            self.assertNotEqual(name, concept, "a concept doesn't link itself")
        return desc

    def test_every_aim_has_a_concept(self):
        ours = {c for c in self.concepts if c.startswith("concept_te_pa_org_goal_")}
        self.assertEqual(ours, {f"concept_te_pa_org_goal_{a}" for a, _ in ORG_AIMS})
        values = _read(ORGV_VALUES) + _read(ORGV_C_VALUES)
        for aim, code in ORG_AIMS:
            with self.subTest(aim=aim):
                # the key is the aim's own in script, and the name the aim's own label, written once
                self.assertRegex(values, rf"(?m)^te_pa_p_o_{aim}_value = \{{")
                self.assertEqual(self.loc[f"concept_te_pa_org_goal_{aim}"], f"$te_pa_org_goal_{code}$")
                self.check_desc(f"concept_te_pa_org_goal_{aim}")
        # the eight codes are the turn's (te_pa_orgv_act's lists)
        act = _txt_block(_read(ORGV_EFFECTS), "te_pa_orgv_act")
        self.assertEqual(sorted({int(c) for c in re.findall(r"var:te_pa_goal \?= (\d+)", act)}), [c for _, c in ORG_AIMS])

    def test_every_kind_built_has_a_concept(self):
        ours = {c for c in self.concepts if c.startswith("concept_te_pa_org_kind_")}
        self.assertEqual(ours, {f"concept_te_pa_org_kind_{k}" for k, _ in ORG_KINDS})
        for kind, n in ORG_KINDS:
            with self.subTest(kind=kind):
                self.assertEqual(self.loc[f"concept_te_pa_org_kind_{kind}"], f"$te_pa_org_arch_{n}$")
                desc = self.check_desc(f"concept_te_pa_org_kind_{kind}")
                # it names the aims its kind pursues, each as its concept, and no other
                linked = set(re.findall(r"\[concept_te_pa_org_goal_(\w+)\]", desc))
                self.assertEqual(linked, ORG_KIND_AIMS[kind])

    def test_the_links(self):
        for aim, _ in ORG_AIMS:
            self.assertEqual(self.loc[f"te_pa_org_goal_link_{aim}"], f"[concept_te_pa_org_goal_{aim}]")
        for kind, _ in ORG_KINDS:
            self.assertEqual(self.loc[f"te_pa_org_kind_link_{kind}"], f"[concept_te_pa_org_kind_{kind}]")
        # Its Demand names its law: "Its Demand (Universal Suffrage)"
        self.assertEqual(self.loc["te_pa_org_goal_link_demand_law"],
                         "[concept_te_pa_org_goal_demand] ([ScriptContainer.GetCustom('te_pa_od_law_rdm')])")

    def test_the_page_prints_the_links(self):
        options = custom_options("te_pa_org_goal_link")
        self.assertEqual(options[0], ("var:te_pa_r_ogoal ?= 301 has_variable = te_pa_r_odemand var:te_pa_r_odemand > 0",
                                      "te_pa_org_goal_link_demand_law"))
        self.assertEqual(options[1:8], [(f"var:te_pa_r_ogoal ?= {c}", f"te_pa_org_goal_link_{a}") for a, c in ORG_AIMS[:7]])
        self.assertEqual(options[8:], [("", "te_pa_org_goal_link_defend")])
        options = custom_options("te_pa_org_kind_link")
        self.assertEqual(options, [(f"var:te_pa_r_oarch ?= {n}", f"te_pa_org_kind_link_{k}") for k, n in ORG_KINDS]
                         + [("", "te_pa_org_arch_4")])
        self.assertEqual(self.loc["te_pa_org_page_goal"], "Aim: [ScriptContainer.GetCustom('te_pa_org_goal_link')]")
        self.assertEqual(self.loc["te_pa_org_page_arch"], "Kind: [ScriptContainer.GetCustom('te_pa_org_kind_link')]")
        gui = _no_comments(pa_gui())
        self.assertIn('text = "te_pa_org_page_goal"', gui)
        self.assertIn('text = "te_pa_org_page_arch"', gui)
        # the kind hover's heading keeps the plain name
        self.assertTrue(self.loc["te_pa_org_arch_tt"].startswith("#b [ScriptContainer.GetCustom('te_pa_org_arch_c')]#!"))

    def test_the_row_carries_the_demands_law(self):
        # the row copy writes the Demand's number (0 with none: te_pa_copy_from), and the generated custom loc names
        # each law in ORG_DEMAND_LAWS by it, the fallback never shown (the line takes it only above 0)
        copy = _txt_block(_read(ORGV_EFFECTS), "te_pa_orgv_row_copy")
        self.assertIn("te_pa_copy_from = { FIRM = te_pa_sync_firm FROM = te_pa_org_demand TO = te_pa_r_odemand }", copy)
        rdm = _txt_block(_read(GEN_CUSTOM_LOC), "te_pa_od_law_rdm")
        rpt = _txt_block(_read(GEN_CUSTOM_LOC), "te_pa_od_law_rpt")
        self.assertEqual(rdm, rpt.replace("var:te_pa_r_opt_law", "var:te_pa_r_odemand"))
        self.assertGreater(rdm.count("localization_key = law_"), 10)


def _term_link(term):
    return (f"[concept_te_pa_{term}]", f"[Concept('concept_te_pa_{term}',")


class _TermTexts:
    """The loc, the concepts registered (the mod's and vanilla's), the named values and the window, and a text as a
    hover prints it."""

    @classmethod
    def setUpClass(cls):
        cls.loc = _all_loc()
        cls.concepts = set(re.findall(r"(?m)^(concept_\w+) = \{", _read(CONCEPTS)))
        with open(VANILLA_CONCEPTS, encoding="utf-8") as f:
            cls.vanilla_concepts = set(json.load(f))
        cls.values = {}
        for path in sorted(glob.glob(os.path.join(SCRIPT_VALUES_DIR, "*.txt"))):
            for m in re.finditer(r"(?m)^(\w+) = (-?[\d.]+)?", _read(path)):
                cls.values[m.group(1)] = float(m.group(2)) if m.group(2) else None
        cls.gui = _no_comments(pa_gui())

    def figure(self, name, fmt):
        """A named value as the text prints it, its literal where it has one, else three figures wide."""
        v = self.values.get(name)
        if v is None:
            return "100"
        if fmt.startswith("="):
            return f"{v * 100:+.0f}%"
        if fmt.startswith("%"):
            return f"{v * 100:.0f}%"
        return f"{v:.0f}"

    def rendered(self, value, depth=0):
        """What a hover prints: splices, concept links by their names, each named value at its figure."""
        self.assertLess(depth, 6)
        value = re.sub(r"\$(\w+)(?:\|[^$]*)?\$", lambda m: self.rendered(self.loc[m.group(1)], depth + 1), value)
        value = re.sub(r"\[Concept\('\w+',\s*'([^']*)'\)\]", lambda m: m.group(1), value)
        value = re.sub(r"\[(concept_\w+)\]", lambda m: self.rendered(self.loc[m.group(1)], depth + 1), value)
        value = re.sub(r"\[GetPlayer\.MakeScope\.ScriptValue\('(\w+)'\)\|([^\]]*)\]",
                       lambda m: self.figure(m.group(1), m.group(2)), value)
        return re.sub(r"#\w+ ", "", value).replace("#!", "")


class TermConceptTest(_TermTexts, unittest.TestCase):
    """The system's terms as concepts: each a name, spliced from the term's own label where there is one, and a _desc
    that reads its figures live and links only concepts that exist."""

    def test_every_term_has_a_concept(self):
        # the reasons, the goals and the reach's words are keywords, held to their own tests, and an organization's
        # aims and kinds are OrgConceptTest's, and a Regional Bloc's Leverage and holdings test_rb_holdings.py's
        ours = {c for c in self.concepts if c.startswith("concept_te_pa_") and
                not c.startswith(("concept_te_pa_reason_", "concept_te_pa_goal_", "concept_te_pa_reach_",
                                  "concept_te_pa_org_", "concept_te_pa_rb_"))}
        self.assertEqual(ours, {f"concept_te_pa_{t}" for t in TERMS})
        for term, (source, values) in TERMS.items():
            concept = f"concept_te_pa_{term}"
            with self.subTest(term=term):
                # the name: the term's own key, spliced, where the mod has one
                if source:
                    self.assertEqual(self.loc[concept], f"${source}$")
                    self.assertNotIn("[", self.loc[source], f"{source} is a name, so it can't be a link")
                else:
                    self.assertEqual(self.loc[concept], TERM_NAMES[term])
                desc = self.loc[f"{concept}_desc"]
                shown = self.rendered(desc)
                self.assertGreaterEqual(len(shown.split()), 40, "the rule, enough to act on")
                words = len(shown.split())
                self.assertLessEqual(words, CONCEPT_MAX_WORDS, f"the loc guide's ceiling, names rendered: {words}")
                self.assertNotIn("—", desc)
                self.assertNotRegex(shown, r"(?i)\b(we|our|us)\b")
                # every figure a named value states is read live, and the text writes none of its own
                for name in values:
                    self.assertIn(name, self.values, f"{name} is not a script value")
                    self.assertRegex(desc, rf"\[GetPlayer\.MakeScope\.ScriptValue\('{name}'\)\|[=%0]+\]", name)
                left = re.sub(r"\[[^\[\]]*\]", "", desc).replace("0 to 100", "")
                self.assertLessEqual(set(re.findall(r"\d+", left)), TERM_FIGURES.get(term, set()), left)

    def test_every_linked_concept_exists(self):
        """No text of the system links a concept that is not registered, the mod's or vanilla's."""
        known = self.concepts | self.vanilla_concepts
        for key, value in self.loc.items():
            if not key.startswith(("te_pa_", "concept_te_pa_")):
                continue
            for linked in re.findall(r"\[(concept_\w+)\]|\[Concept\('(\w+)'", value):
                name = linked[0] or linked[1]
                with self.subTest(key=key, concept=name):
                    self.assertIn(name, known)

    def test_the_market_power_keyword_points_to_the_term(self):
        desc = self.loc["concept_te_pa_reason_market_power_desc"]
        self.assertIn("[concept_te_pa_market_power]", desc)
        self.assertNotIn("Hold", desc)


# The labels' links, for the labels whose plain key is a concept's name (a label can't print its own concept).
TERM_LINKS = {"funds": "funds", "conn": "connections", "stand": "standing", "power": "market_power",
              "bold": "boldness", "griev": "grievance", "trouble": "trouble", "privilege": "privilege",
              # issue #2453: the four holding cards' names, and (the owner, 2026-12-08) the other three and the locals
              "reg": "regulator", "press": "press", "found": "foundation", "lab": "laboratory",
              "cartel": "cartel", "town": "town", "lc": "locals"}
BASIS_HOVERS = ("none", "hidden", "subject", "rights", "bloc", "cc", "open", "frontier")
HOLDINGS = ("cartel", "reg", "press", "town", "lab", "found")
# Every label that names a term, by its key, and the terms it prints as their concepts (gui_style_guide.md rule 3).
TERM_SURFACES = {
    "te_pa_ov_top_cap": ("market_power",),
    "te_pa_roster_view_compact_tt": ("posture", "favor"),
    "te_pa_roster_view_expanded_tt": ("posture", "favor", "market_power", "boldness", "grievance", "funds",
                                      "connections", "standing", "strength", "ceiling"),
    "te_pa_row_bar_funds_tt": ("funds",),
    "te_pa_row_bar_conn_tt": ("connections",),
    "te_pa_row_bar_stand_tt": ("standing",),
    "te_pa_aw_funds": ("funds",),
    "te_pa_row_conn": ("connections",),
    "te_pa_row_stand": ("standing",),
    "te_pa_aw_l_hold": ("hold",),
    "te_pa_aw_l_reach": ("market_power",),
    "te_pa_aw_l_bd_funds": ("funds",),
    "te_pa_aw_l_bd_power": ("market_power",),
    "te_pa_aw_l_point": ("strength",),
    "te_pa_aw_l_upkeep": ("strength",),
    "te_pa_aw_l_town_conn": ("connections",),
    "te_pa_aw_str_cn": ("strength",),
    "te_pa_row_posture": ("posture",),
    "te_pa_box_header": ("petition",),
    "te_pa_det_griev": ("grievance",),
    "te_pa_ab_here_row_named": ("strength", "trouble"),
    "te_pa_ab_here_row_quiet": ("strength", "trouble"),
    "te_pa_ab_out_row": ("strength", "trouble"),
    "te_pa_aw_cn_row_str": ("strength",),
    "te_pa_aw_cn_row_ceil": ("ceiling",),
    "te_pa_aw_cn_row_trouble": ("trouble",),
    "te_pa_det_concession": ("trouble",),
    "te_pa_k_str": ("strength",),
    "te_pa_chip_concession_tt": ("strength", "trouble"),
    **{f"te_pa_aw_str_{h}": ("strength",) for h in HOLDINGS},
    **{f"te_pa_aw_ceil_{h}": ("ceiling",) for h in HOLDINGS},
    **{f"te_pa_chip_{h}_tt": ("strength",) for h in HOLDINGS},
    # Legal Basis: the card's and the Abroad rows' "Basis:" lines, the row hover's no-basis line, the basis hovers'
    # headings (picked by te_pa_cn_basis_hover)
    "te_pa_aw_cn_basis": ("basis",),
    "te_pa_ab_here_line2": ("basis",),
    "te_pa_ab_out_line2": ("basis",),
    "te_pa_cn_basis_line_none": ("basis",),
    **{f"te_pa_basis_{b}_tt": ("basis",) for b in BASIS_HOVERS},
    # Privilege: the card's cell (te_pa_link_privilege or Frontier Trade), Pays for Itself, the state card's cost,
    # the Funds section's two income lines, and the Abroad rows' privilege figure
    "te_pa_aw_l_trade": ("privilege",),
    "te_pa_aw_cn_sf": ("privilege",),
    "te_pa_k_l_cost": ("privilege",),
    "te_pa_aw_l_conc": ("privilege",),
    "te_pa_cn_pay_here_cost": ("privilege",),
    "te_pa_cn_pay_out_priv": ("privilege",),
    # issue #2453: an organization's militancy on its row and page, and its holdings' hovers on its page (the lines
    # name each holding by kind, so the hover links the generic term)
    "te_pa_org_row_mil": ("militancy",),
    "te_pa_org_page_mil": ("militancy",),
    "te_pa_org_h_org_tt": ("open_body",),
    "te_pa_org_h_cell_tt": ("cells", "unlocated", "militancy"),
    "te_pa_org_h_arm_tt": ("armed_wing", "unlocated", "militancy"),
}
# The hovers cut to the firm's own figures once a concept said the rest, each by a phrase of the rule it gave.
TERM_CUTS = {
    "te_pa_row_funds_tt": "are estimated",
    "te_pa_row_conn_tt": "fades each quarter",
    "te_pa_row_stand_tt": "resting level",
    "te_pa_det_share_tt": "can set its own prices",
    "te_pa_det_bold_tt": "It rises with",
    "te_pa_det_griev_tt": "fading by",
    "te_pa_row_posture_tt": "How the state treats",
    "te_pa_roster_posture_tt": "How the state treats",
    "te_pa_box_header_tt": "may petition again",
    "te_pa_box_default_tt": "grants the petition",
    "te_pa_aw_price_tt": "climbs steeply",
    "te_pa_aw_price_reg_tt": "climbs steeply",
    "te_pa_aw_upk_tt": "Unpaid",
    "te_pa_aw_upk_reg_tt": "Unpaid",
    "te_pa_aw_reach_tt": "Hold times",
    "te_pa_ov_top_tt": "is a firm's Hold",
    "te_pa_aw_cn_row_tt": "is how badly",
    "te_pa_aw_cn_trouble_tt": "above 50",
    "te_pa_k_trouble_tt": "above 50",
    "te_pa_k_str_tt": "How far the holding",
    **{f"te_pa_aw_ceil_{h}_tt": "te_pa_aw_ceil_tail" for h in HOLDINGS + ("cn",)},
    # the concessions' hovers once Legal Basis and Privilege said the rule
    "te_pa_cn_priv_tt": "rising to",
    "te_pa_cn_trade_tt": "its upkeep times",
    "te_pa_cn_sf_tt": "retrenchment",
    "te_pa_aw_inc_trade_tt": "no government",
    "te_pa_cn_unpaid_tt": "loses strength",
    "te_pa_cn_basis_line_none": "loses strength",
    "te_pa_basis_none_tt": "A basis would come from",
    "te_pa_basis_subject_tt": "may own property",
    "te_pa_basis_rights_tt": "may own property",
    "te_pa_basis_bloc_tt": "may own property",
    "te_pa_basis_cc_tt": "not property",
    "te_pa_basis_open_tt": "licenses no property",
    "te_pa_basis_frontier_tt": "trading post",
}

class TermLinkTest(_TermTexts, unittest.TestCase):
    """Each term linked wherever a label names it, once a text, and the hovers beside those labels cut to the firm's
    own figures."""

    def test_the_links(self):
        for key, term in TERM_LINKS.items():
            with self.subTest(link=key):
                self.assertEqual(self.loc[f"te_pa_link_{key}"], f"[concept_te_pa_{term}]")

    def test_every_label_prints_the_term(self):
        for key, terms in TERM_SURFACES.items():
            text = _loc_closure(self.loc, {key})
            for term in terms:
                with self.subTest(label=key, term=term):
                    self.assertTrue(any(link in text for link in _term_link(term)), self.loc[key])
        # the labels whose plain key names the concept print its link key instead
        row = _type_body(self.gui, "te_pa_firm_row_expanded")
        for key in ("funds", "conn", "stand", "power", "bold"):
            self.assertIn(f'text = "te_pa_link_{key}"', row)
        self.assertIn('text = "te_pa_link_power"', _type_body(self.gui, "te_pa_page_power"))
        bold = _type_body(self.gui, "te_pa_page_boldness")
        self.assertIn('text = "te_pa_link_bold"', bold)
        self.assertIn('text = "te_pa_link_griev"', bold)
        state = _no_comments(_read(os.path.join(REPO, "gui", "te_state_panel_widgets.gui")))
        self.assertIn('text = "te_pa_link_trouble"', state)
        for plain in ("te_pa_rx_l_funds", "te_pa_rx_l_conn", "te_pa_rx_l_stand", "te_pa_aw_power", "te_pa_aw_bold",
                      "te_pa_aw_l_bd_griev", "te_pa_k_l_trouble"):
            self.assertNotIn(f'text = "{plain}"', self.gui + state, plain)
        # each place the term stands is in the window or on the state card, or a text one of them picks (by a
        # splice or a custom loc's branch)
        everything = self.gui + state
        picked = "\n".join(v for k, v in self.loc.items() if k.startswith("te_pa_"))
        custom = _read(os.path.join(REPO, "common", "customizable_localization", "te_pa_custom_loc.txt"))
        for key in TERM_SURFACES:
            with self.subTest(shown=key):
                self.assertTrue(f'"{key}"' in everything or f"'{key}'" in picked
                                or re.search(rf"localization_key = {key}\b", custom), key)
        # every holding card prints its name as a link (issue #2453; the owner, 2026-12-08, for the cartel, the
        # company town and the concessions), alone or with its count ("x 3": te_pa_aw_head_<h>_n, which splices the
        # link); the row's chips keep the plain name
        for h in ("cartel", "reg", "press", "town", "found", "lab", "cn"):
            with self.subTest(card=h):
                card = _type_body(self.gui, f"te_pa_card_{h}")
                name = re.search(r'blockoverride "card_name" \{[^}]*?text = "([^"]+)"', card).group(1)
                self.assertTrue(name == f"te_pa_link_{h}" or f"'te_pa_link_{h}'" in name, name)
                for key in re.findall(r"'(te_pa_aw_head_\w+)'", name):
                    self.assertIn(f"$te_pa_link_{h}$", self.loc[key])
                self.assertNotIn(f'text = "te_pa_holding_{h}"', card)
                self.assertNotIn('te_pa_aw_holding_cn', card)
        # the concession card's privilege cell prints the link key, Frontier Trade for a trading post
        row = _type_body(self.gui, "te_pa_card_cn_row")
        self.assertIn("'te_pa_aw_l_trade', 'te_pa_link_privilege' )]", row)
        self.assertNotIn("'te_pa_aw_l_priv'", self.gui)

    def test_a_term_is_linked_once_a_text(self):
        keys = list(TERM_SURFACES) + [f"concept_te_pa_{t}_desc" for t in TERMS]
        for key in keys:
            for term in TERMS:
                with self.subTest(key=key, term=term):
                    self.assertLessEqual(sum(self.loc[key].count(link) for link in _term_link(term)), 1)
        # a concept's text doesn't link itself
        for term in TERMS:
            self.assertFalse(any(link in self.loc[f"concept_te_pa_{term}_desc"] for link in _term_link(term)), term)

    def test_the_hovers_keep_the_firms_own(self):
        for key, phrase in TERM_CUTS.items():
            with self.subTest(hover=key):
                self.assertNotIn(phrase, self.loc[key])
        self.assertNotIn("te_pa_aw_ceil_tail", self.loc)


class PetitionBoxTest(unittest.TestCase):
    """§ 6.6: the petition can be answered where it is shown."""

    @classmethod
    def setUpClass(cls):
        cls.gui = pa_gui()
        cls.loc = _all_loc()
        cls.box = _type_body(cls.gui, "te_pa_petition_box")

    def _closure(self, key, depth=0):
        v = self.loc.get(key, "")
        out = [v]
        for k in re.findall(r"\$(\w+)\$", v) + re.findall(r"'(te_pa_\w+)'", v):
            if depth < 6:
                out.append(self._closure(k, depth + 1))
        return "\n".join(out)

    def test_the_petition_box_reads_live(self):
        """No binding in the box, and no loc it shows, reads a row's copy (te_pa_r_*) or a row at all."""
        keys = set(re.findall(r'\b(?:text|tooltip) = "(te_\w+)"', self.box))
        keys |= set(re.findall(r"'(te_pa_\w+)'", self.box))
        text = "\n".join([self.box] + [self._closure(k) for k in sorted(keys)])
        self.assertNotIn("te_pa_r_", text)
        self.assertNotIn("ScriptContainer", text)
        self.assertIn("te_pa_move_firm", text)
        self.assertIn("te_pa_v_move_months", text)
        self.assertIn("te_pa_move_default_now", text)
        self.assertGreater(len(keys), 8)

    def test_it_shows_while_a_move_is_under_way(self):
        self.assertIn('visible = "[Country.MakeScope.Var(\'te_pa_move_firm\').IsSet]"', self.box[:400])

    def test_the_three_buttons_answer_now(self):
        slot = self.box[self.box.index("using = te_own_country_only") - 60:]
        self.assertIn('visible = "[Not( GetMetaPlayer.IsObserver )]"', slot)
        sguis = _read(SGUIS)
        for shape in SHAPES:
            name = f"te_pa_move_{shape}_sgui"
            with self.subTest(shape=shape):
                self.assertIn(f"datacontext = \"[GetScriptedGui('{name}')]\"", slot)
                block = _no_comments(_txt_block(sguis, name))
                self.assertIn("scope = country", block)
                self.assertIn("is_shown = { te_pa_on = yes }", block)
                self.assertIn("ai_is_valid = { always = no }", block)
                if shape == "grant":
                    # Grant also needs what the request asks to be grantable (te_pa_move_can_grant: protection's
                    # Corporate Charters, the 2026-12-13 pledges design § 3)
                    self.assertRegex(block, r"is_valid = \{\s*te_pa_move_answerable = yes\s*te_pa_move_can_grant = yes\s*\}")
                else:
                    self.assertIn("is_valid = { te_pa_move_answerable = yes }", block)
                self.assertIn(f"te_pa_move_answer_now = {{ SHAPE = {shape} }}", block)
                tip = self.loc[f"te_pa_move_{shape}_btn_tt"]
                self.assertIn("ScriptedGui.IsValidTooltip( GuiScope.SetRoot( GetPlayer.MakeScope ).End )", tip)
                self.assertIn("ScriptedGui.ExecuteTooltip( GuiScope.SetRoot( GetPlayer.MakeScope ).End )", tip)
                # what the posture's default will be, read live, in the button's own tooltip
                self.assertIn("te_pa_move_default_now", self._closure(f"te_pa_move_{shape}_btn_tt"))
        self.assertEqual(slot.count("ScriptedGui.Execute( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"), 3)
        self.assertEqual(slot.count("ScriptedGui.IsValid( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"), 3)

    def test_it_says_who_asks_for_what_and_the_default(self):
        for key in ("te_pa_box_default", "te_pa_box_months"):
            self.assertIn(f'"{key}"', self.box)
        # the player's own wording, and another country's that doesn't speak as the player
        self.assertIn("SelectLocalization( Country.IsLocalPlayer, 'te_pa_box_asks', 'te_pa_box_asks_public' )", self.box)
        for key, custom in (("te_pa_box_asks", "te_pa_box_ask_text"), ("te_pa_box_asks_public", "te_pa_box_ask_public")):
            # the name without its icon, beside the box's icon widget (style rule 8, "one flag per country", for a
            # company): vanilla's GetNameNoIcon, which keeps the name's link (COMPANY_PANEL_HEADER)
            self.assertIn("Country.MakeScope.Var('te_pa_move_firm').GetCompany.GetNameNoIcon]", self.loc[key])
            self.assertNotIn("GetCompany.GetName]", self.loc[key])
            self.assertIn(f"Country.GetCustom('{custom}')", self.loc[key])
        public = custom_options("te_pa_box_ask_public")
        self.assertEqual(public[0][1], "te_pa_box_ask_record")
        # every kind's name, the Concessions track's rights (6) among them; protection (5) and rights (6) name the
        # state and its owner first, as long as the move's target is set
        self.assertEqual([k for _, k in public[1:]], [f"te_pa_move_kind_{n}" for n in range(1, 5)] +
                         ["te_pa_move_kind_5_post_public", "te_pa_move_kind_5_at_public", "te_pa_move_kind_5",
                          # the rights track's third pass: a subject's rights named with the overlord that grants them
                          "te_pa_move_kind_6_via_public",
                          "te_pa_move_kind_6_at_public", "te_pa_move_kind_6_in_public", "te_pa_move_kind_6",
                          "te_pa_move_kind_unknown"])
        # a law, a tariff or relief in the record's wording (it names the law, the good and the level), while the
        # record is this move's; the frame's wording for the rest
        ask = custom_options("te_pa_box_ask_text")
        self.assertEqual([k for _, k in ask], ["te_pa_box_ask_record", "te_pa_box_ask_kind"])
        for token in ("var:te_pa_move_kind ?= 3", "var:te_pa_move_kind ?= 4", "has_variable = te_pa_pt_ask",
                      "var:te_pa_pt_firm = var:te_pa_move_firm"):
            self.assertIn(token, ask[0][0])
        self.assertEqual(ask[1][0], "")
        self.assertEqual(self.loc["te_pa_box_ask_kind"], "[Country.GetCustom('te_pa_move_kind_now')]")
        self.assertEqual(self.loc["te_pa_box_ask_record"], "[Country.GetCustom('te_pa_pol_pt_ask_text')]")
        self.assertIn("Country.GetCustom('te_pa_move_default_now')", self.loc["te_pa_box_default"])
        self.assertIn("Country.MakeScope.ScriptValue('te_pa_v_move_months')", self.loc["te_pa_box_months"])

    def test_a_petition_abroad_says_where(self):
        # The owner, 2026-11-30: a petition for rights read only "investment rights abroad", so the player had to find
        # the state in the ledger. Protection (5) and rights (6) name the state, and the owner where it is a country's,
        # from the move's target (a state), in the player's wording (box, alerts, notice: all the player's own
        # country, so GetPlayer) and in another country's (its panel: Country).
        target = "MakeScope.Var('te_pa_move_target').GetState"
        for custom, root, suffix in (("te_pa_move_kind_now", "GetPlayer", ""), ("te_pa_box_ask_public", "Country",
                                                                               "_public")):
            with self.subTest(custom=custom):
                options = dict((k, t) for t, k in custom_options(custom))
                for key, owner in ((f"te_pa_move_kind_5_post{suffix}", False), (f"te_pa_move_kind_5_at{suffix}", True),
                                   (f"te_pa_move_kind_6_at{suffix}", True), (f"te_pa_move_kind_6_in{suffix}", False)):
                    self.assertIn(key, options)
                    self.assertIn("te_pa_move_target", options[key])
                    self.assertIn(f"[{root}.{target}.GetName]", self.loc[key])
                    self.assertEqual(f"[{root}.{target}.GetOwner.GetName]" in self.loc[key], owner, key)
                    self.assertNotIn("abroad", self.loc[key])
                # the owner is named only while it is another country's
                for key in (f"te_pa_move_kind_5_at{suffix}", f"te_pa_move_kind_6_at{suffix}"):
                    self.assertIn("NOT = { owner = root }", options[key])
        favored = self.loc["te_pa_move_kind_5_frontier_favored"]
        self.assertIn(f"[GetPlayer.{target}.GetName]", favored)

    def test_the_tab_draws_it_under_the_overview(self):
        body = _type_body(self.gui, "te_pa_tab_body")
        layout = _no_comments(body[body.index('block "te_pa_tab_layout"'):])
        sections = re.findall(r"^\t+(te_pa_\w+_panel) = \{\}", layout, re.M)
        self.assertEqual(sections[:2], ["te_pa_overview_panel", "te_pa_petition_panel"])
        wide = _type_body(self.gui, "te_pa_wide_sections")
        column = wide[wide.index('blockoverride "column_1"'):wide.index('blockoverride "column_2"')]
        # column 1, what is happening and our rules (the owner's brief of 2026-12-12): the box, the Year in Brief and
        # the QoL pass's Standing Orders, then What Our Actors Want last (the final polish of 2026-12-13), so a long
        # list never pushes the two off the screen
        self.assertEqual(re.findall(r"(te_pa_\w+_panel) = \{\}", column), ["te_pa_overview_panel",
                                                                           "te_pa_petition_panel",
                                                                           "te_pa_brief_panel",
                                                                           "te_pa_orders_panel",
                                                                           "te_pa_wants_panel"])
        panel = _type_body(self.gui, "te_pa_petition_panel")
        self.assertIn("te_pa_petition_box = {}", panel)


class RowTest(unittest.TestCase):
    """§ 6.6: a roster row on one line, with an arrow that opens the window on the firm."""

    @classmethod
    def setUpClass(cls):
        cls.gui = pa_gui()
        cls.loc = _all_loc()
        cls.row = _no_comments(_type_body(cls.gui, "te_pa_firm_row"))

    def test_the_roster_row_has_no_detail(self):
        self.assertNotIn("te_pa_firm_detail", self.row)
        self.assertNotIn("te_pa_firm_open_'", self.row)
        self.assertNotIn("te_pa_row_details", self.row)
        # one line: a fixed 480 by 44
        self.assertRegex(_type_body(self.gui, "te_pa_firm_row")[:200], r"size = \{ 480 44 \}")

    def test_the_arrow_opens_the_window_on_the_firm(self):
        self.assertIn("te_pa_firm_open_button = {", self.row)
        button = _type_body(self.gui, "te_pa_firm_open_button")
        self.assertIn("GetVariableSystem.Set( 'te_pa_actor_focus', Company.GetNameNoFormatting )", button)
        self.assertIn("GetVariableSystem.Set( 'te_popup', 'pa_actor' )", button)
        m = re.search(r"te_pa_firm_open_button = \{\s*datacontext = \"([^\"]+)\"", self.row)
        self.assertEqual(m.group(1), "[ScriptContainer.MakeScope.Var('te_pa_r_firm').GetCompany]")
        self.assertIn("te_pa_firm_open_tt", self.loc)

    def test_the_petition_mark_reads_live(self):
        """The mark shows on the row of the firm whose petition is under way: the country's te_pa_move_firm, read
        live, against the row's firm, never the row's copy of the move."""
        self.assertNotIn("te_pa_r_move_kind", self.row)
        self.assertNotIn("te_pa_r_move_months", self.row)
        self.assertIn('visible = "[Country.MakeScope.Var(\'te_pa_move_firm\').IsSet]"', self.row)
        self.assertIn("ObjectsEqual( Country.MakeScope.Var('te_pa_move_firm').GetCompany.Self, "
                      "ScriptContainer.MakeScope.Var('te_pa_r_firm').GetCompany.Self )", self.row)
        self.assertIn('tooltip = "te_pa_row_petition_tt"', self.row)
        self.assertNotIn("[", self.loc["te_pa_row_petition_tt"])   # a row's hover can't reach Country: no figures

    def test_it_keeps_the_chips_and_drops_the_bars(self):
        """The owner's brief of 2026-12-12: the currencies are what a firm acts with, not where we stand with it, so
        the compact row drops their bars for its posture, Favor and Market Power; the expanded card keeps them."""
        self.assertIn("te_pa_holding_chips = {", self.row)
        for field in ("te_pa_r_funds_fill", "te_pa_r_conn", "te_pa_r_stand"):
            self.assertNotIn(f"ScriptContainer.GetVariableValue('{field}')", self.row)
        self.assertIn('text = "te_pa_rx_fv_cell"', self.row)
        self.assertIn('tooltip = "te_pa_row_fv_tt"', self.row)
        # the roster's own hover: the window's key names the buttons beside it, which the roster has not
        self.assertIn('tooltip = "te_pa_roster_posture_tt"', self.row)
        self.assertNotIn("buttons", self.loc["te_pa_roster_posture_tt"])
        card = _type_body(self.gui, "te_pa_firm_row_expanded")
        for key in ("te_pa_row_bar_funds_tt", "te_pa_row_bar_conn_tt", "te_pa_row_bar_stand_tt"):
            self.assertIn(f'"{key}"', card)
            self.assertIn(key, self.loc)



# --- The window (Task W2) ----------------------------------------------------------------------------------------

POPUPS = os.path.join(REPO, "gui", "te_popups.gui")
ABROAD_EFFECTS = os.path.join(REPO, "common", "scripted_effects", "te_pa_abroad_effects.txt")
WINDOW_VALUES = os.path.join(REPO, "common", "script_values", "te_pa_window_values.txt")
# A card a holding, in the chips' order, the fixed order the holdings' ties fall back on.
CARDS = ("cartel", "reg", "press", "town", "lab", "found", "cn")
# The page's three columns (the owner, 2026-12-08, the second pass, to match the movement's page): the firm, its money
# and what it holds; what passes between it and the state, and where it stands; its privileges and liabilities. The
# middle in the owner's order of 2026-12-09: the actions, then political ties and patronage, then Goals, then
# Boldness, then Market Power.
COLUMNS = [["te_pa_page_header", "te_pa_page_currencies", "te_pa_page_holdings"],
           ["te_pa_page_petition", "te_pa_page_favors", "te_pa_page_privatize", "te_pa_page_firm", "te_pa_page_ties", "te_pa_page_goals",
            "te_pa_page_boldness", "te_pa_page_power"],
           ["te_pa_page_grants", "te_pa_page_recent", "te_pa_page_property"]]
# A movement's page in kind (the owner, 2026-12-09, the firm's order): its actions, its ties, its Aims, its Militancy.
MA_COLUMNS = [["te_pa_ma_page_header", "te_pa_ma_page_org", "te_pa_ma_page_currencies", "te_pa_ma_page_holdings",
               "te_pa_ma_page_locals"],
              ["te_pa_ma_page_petition", "te_pa_ma_page_requests", "te_pa_ma_page_actions", "te_pa_ma_page_ties",
               "te_pa_ma_page_aims", "te_pa_ma_page_militancy"],
              ["te_pa_ma_page_grants", "te_pa_ma_page_recent"]]
# A container actor's page (Phase 1's container host, gui/te_pa_ca.gui), read only: who it is and its currencies; the
# middle empty until a type brings a petition, requests or actions (Phase 2 and 3); its recent lines.
CA_COLUMNS = [["te_pa_ca_page_header", "te_pa_ca_page_currencies"], [], ["te_pa_ca_page_recent"]]
LEFT = COLUMNS[0] + COLUMNS[1]
RIGHT = COLUMNS[2]
# Where each of the state's actions sits (spec § 6.6, "grouped under the holding each acts on"): the card of the
# holding it acts on, or the firm's own group for an action on the firm. An Inquiry and an Audit look for what the
# state cannot see (a secret holding draws no card), and the workforce's two act on the firm's workers at its seat.
ACTION_HOME = {
    "te_pa_card_cartel": ("suit",),
    # the privileges spec (§ 11): the Levy and the Charter are grants, their buttons in the grant picker's popup
    # (gui/te_pa_grants_generated.gui), in a button slot of a shape that holds the guard and the observer test
    "te_pa_pv_popup_firm": ("levy", "lift", "charter"),
    "te_pa_card_press": ("close_press",),
    # the late-era holdings' Offshore Subsidiary, once exposed
    "te_pa_card_off": ("close_off",),
    "te_pa_card_town": ("break_town",),
    "te_pa_card_cn": ("enforce",),
    "te_pa_page_firm": ("inquiry", "audit", "troops", "arbitrate", "end_relief"),
}
POSTURES = ("favored", "tolerated", "restrained")
FOCUS = "GetVariableSystem.HasValue( 'te_pa_actor_focus', ScriptContainer.MakeScope.Var('te_pa_r_firm').GetCompany.GetNameNoFormatting )"


def _page_types():
    """The window's types in the Private Actors GUI library: every type te_pa_actor_popup draws, all the way down."""
    from gui_test_helpers import mod_types, type_closure
    types = mod_types()
    return {n: types[n] for n in type_closure({"te_pa_actor_popup"}, types) if types[n].path in PA_GUI_FILES}


def _keys_shown(text):
    """The loc keys a body shows: a text's or a tooltip's key, and each key named in a SelectLocalization."""
    keys = set(re.findall(r'\b(?:text|tooltip) = "(\w+)"', text))
    keys |= set(re.findall(r"'(te_pa_\w+)'", text))
    return keys


def _loc_closure(loc, keys, depth=8):
    """Each key's value, and those of the keys its value splices ($k$) or names ('te_pa_k'), transitively."""
    out, todo, seen = [], list(keys), set()
    while todo:
        k = todo.pop()
        if k in seen or k not in loc:
            continue
        seen.add(k)
        v = loc[k]
        out.append(v)
        todo += re.findall(r"\$(\w+)\$", v) + re.findall(r"'(te_pa_\w+)'", v)
    return "\n".join(out)


class WindowTest(unittest.TestCase):
    """§ 6.6: the Private Actors window, on the Colonies window's plan."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _no_comments(pa_gui())
        cls.loc = _all_loc()
        cls.types = _page_types()

    def test_the_window_is_instanced_in_te_popups(self):
        popups = _read(POPUPS)
        root = popups[popups.index('name = "te_popups"'):]
        self.assertEqual(_no_comments(root).count("te_pa_actor_popup = {}"), 1)
        # the header lists the value it opens on
        self.assertRegex(popups[:popups.index('name = "te_popups"')], r"###\s+pa_actor\s")
        self.assertRegex(self.gui, r"type te_pa_actor_popup = te_ui_popup \{")
        popup = _type_body(self.gui, "te_pa_actor_popup")
        self.assertRegex(popup, r'blockoverride "popup_visible" \{\s*visible = '
                                r'"\[GetVariableSystem\.HasValue\(\'te_popup\', \'pa_actor\'\)\]"\s*\}')
        self.assertRegex(popup, r'blockoverride "popup_size" \{\s*size = \{ 1840 90% \}')
        # the tab's scope-free gate and the player as Country on the body's parent; a line when the rule is off
        gate = "GetScriptedGui('te_window_private_actors_tab_sgui').IsShown( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"
        at = popup.index(f'visible = "[{gate}]"')
        parent = _block_from(popup, popup.rindex("{", 0, at))
        self.assertIn('datacontext = "[GetPlayer]"', parent)
        self.assertIn("te_pa_actor_popup_body = {}", parent)
        self.assertIn(f'visible = "[Not( {gate} )]"', popup)
        self.assertIn('text = "te_pa_aw_off"', popup)

    def test_the_firms_at_the_left(self):
        body = _type_body(self.gui, "te_pa_actor_popup_body")
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_pa_rows')]\"", body)
        self.assertRegex(body, r"te_pa_actor_switch_row = \{\s*datacontext = \"\[Scope\.GetScriptContainer\]\"")
        row = _type_body(self.gui, "te_pa_actor_switch_row")
        self.assertIn("minimumsize = { 212 44 }", row)
        # the open actor's row keeps its brightness and takes the selection frame (the GUI pass of 2026-12-18)
        self.assertNotIn("enabled =", row)
        self.assertIn(f'using = highlighted_square_selection\n\t\t\tvisible = "[{FOCUS}]"', row)
        self.assertIn("onclick = \"[GetVariableSystem.Set( 'te_pa_actor_focus', "
                      "ScriptContainer.MakeScope.Var('te_pa_r_firm').GetCompany.GetNameNoFormatting )]\"", row)
        # the petition mark, read live from the country's move, as the roster's row reads it
        self.assertIn('visible = "[Country.MakeScope.Var(\'te_pa_move_firm\').IsSet]"', row)
        self.assertIn("ObjectsEqual( Country.MakeScope.Var('te_pa_move_firm').GetCompany.Self, "
                      "ScriptContainer.MakeScope.Var('te_pa_r_firm').GetCompany.Self )", row)
        self.assertNotIn("te_pa_r_move_kind", row)

    def test_a_page_is_built_only_while_it_is_shown(self):
        """Every row's page would be read every frame otherwise: the page sits under its row's item, shown only
        while the window's focus names its firm."""
        body = _type_body(self.gui, "te_pa_actor_popup_body")
        at = body.rindex("te_pa_actor_page = {}")
        item = _block_from(body, body.rindex("{", 0, at))
        self.assertIn('datacontext = "[Scope.GetScriptContainer]"', item)
        self.assertIn(f'visible = "[{FOCUS}]"', item)
        # the QoL pass's foreign page: the one item of our own te_pa_view_rows, so it builds one page too, and our own
        # pages hide while it shows
        self.assertEqual(self.gui.count("te_pa_actor_page = {}"), 2)
        foreign = body[:body.index("te_pa_actor_page = {}")]
        self.assertIn("datamodel = \"[GetPlayer.MakeScope.GetList('te_pa_view_rows')]\"", foreign)
        own = body[body.index("te_pa_actor_page = {}"):at]
        self.assertIn("visible = \"[Not( GetVariableSystem.Exists('te_pa_actor_foreign') )]\"", own)

    def test_the_sections_in_order(self):
        page = _type_body(self.gui, "te_pa_actor_page")
        sections = re.findall(r"(te_pa_page_\w+) = \{\}", page)
        self.assertEqual(sections, LEFT + RIGHT)
        # and each in its own column: the page's three flowcontainers, in order
        columns = [re.findall(r"(te_pa_page_\w+) = \{\}", chunk) for chunk in page.split("minimumsize = { 480 -1 }")[1:]]
        self.assertEqual(columns, COLUMNS)
        # the holdings hold the cards alone: the firm's requests and the state's actions are in the middle column
        holdings = _type_body(self.gui, "te_pa_page_holdings")
        for section in ("te_pa_page_firm", "te_pa_page_grants", "te_pa_page_favors"):
            self.assertNotIn(f"{section} = {{}}", holdings)

    def test_the_petition_box_is_on_its_firms_page_only(self):
        box = _type_body(self.gui, "te_pa_page_petition")
        self.assertIn('visible = "[Country.MakeScope.Var(\'te_pa_move_firm\').IsSet]"', box)
        inner = box[box.index("ObjectsEqual("):]
        self.assertTrue(inner.startswith("ObjectsEqual( Country.MakeScope.Var('te_pa_move_firm').GetCompany.Self, "
                                         "ScriptContainer.MakeScope.Var('te_pa_r_firm').GetCompany.Self )"))
        # its hovers read the country: the player, set inside the row's item
        self.assertIn('datacontext = "[GetPlayer]"', box)
        self.assertIn("te_pa_petition_box = {}", box)
        self.assertEqual(sum(t.body.count("te_pa_petition_box = {}") for t in self.types.values()), 1)

    def test_every_abroad_field_the_page_reads_is_written(self):
        """Each te_pa_ab_ field the page reads, in its markup, the loc it shows and the window's values, is one the
        Abroad row's effects write (te_pa_ab_row_fill and the rest). Its te_pa_r_ fields are held to te_pa_row_sync by
        test_private_actors.py's RowsTest, and the plan's seam to the sync by test_private_actors_scales.py."""
        bodies = "\n".join(t.body for t in self.types.values())
        text = bodies + "\n" + _read(WINDOW_VALUES) + "\n" + _loc_closure(self.loc, _keys_shown(bodies))
        abroad = set(re.findall(r"\bTO = (te_pa_ab_\w+)", _read(ABROAD_EFFECTS)))
        abroad |= set(re.findall(r"name = (te_pa_ab_\w+)", _read(ABROAD_EFFECTS)))
        # U3: the ceiling's terms, te_pa_ab_ct_<t>, written by te_pa_ct_cn_terms = { DO = copy } in the fill, a line a
        # term in its list (te_pa_strength_effects.txt § Ceiling terms)
        strength = _read(os.path.join(REPO, "common", "scripted_effects", "te_pa_strength_effects.txt"))
        self.assertIn("te_pa_ct_cn_terms = { DO = copy N = $N$ }", _read(ABROAD_EFFECTS))
        self.assertIn("name = te_pa_ab_ct_$T$", strength)
        abroad |= {f"te_pa_ab_ct_{t}" for t in re.findall(r"te_pa_ct_cndo_\$DO\$ = \{ N = \$N\$ T = (\w+) \}", strength)}
        read = set(re.findall(r"\b(te_pa_ab_(?!out\b|here\b|row\b)\w+)", text))
        for name in ("te_pa_ab_ceil", "te_pa_ab_price", "te_pa_ab_upk", "te_pa_ab_st", "te_pa_ab_quiet"):
            self.assertIn(name, read)      # guard the parse
        for name in sorted(read):
            with self.subTest(field=name):
                self.assertIn(name, abroad)

    def test_tooltips_inside_the_page_read_the_row_only(self):
        """A hover inside a datamodel item renders with the item's datacontext alone (gotcha #24): the page's read
        its row, the company, a state or a building reached from it, a ledger line or a scripted GUI, never the
        shown Country. The petition box, whose hovers read the move, sits under a datacontext of its own
        (te_pa_page_petition) and has its own test; the window's frame and its list's heading are outside the items
        (their items are te_pa_actor_switch_row and the page), so they may read Country."""
        seen = set()
        for name, td in sorted(self.types.items()):
            if name in ("te_pa_petition_box", "te_pa_box_button", "te_pa_actor_popup", "te_pa_actor_popup_body"):
                continue
            for key in re.findall(r'\btooltip = "(\w+)"', td.body) + re.findall(
                    r'\btooltip = "\[SelectLocalization\(([^"]*)\)\]"', td.body):
                for k in re.findall(r"'?(\w+)'?", key) if "(" in key or "," in key else [key]:
                    if not (k.startswith(("te_", "PROPERTY_", "COMPANY_")) and k in self.loc):
                        continue
                    seen.add(k)
                    with self.subTest(type=name, key=k):
                        text = _loc_closure(self.loc, {k})
                        self.assertNotRegex(text, r"(?<![\w.])(Country|JournalEntry)\.")
        self.assertGreater(len(seen), 40)

    def test_page_buttons_are_own_country_only(self):
        """Every control the window holds sits under te_own_country_only (and the observer test), as a public tab's
        do; the arrow that opens it is the player's (test_te_system_tab_bodies.py's GuardTest)."""
        from gui_test_helpers import mod_types, unguarded_controls
        self.assertEqual([str(f) for f in unguarded_controls({"te_pa_actor_popup"}, mod_types())], [])
        bodies = "\n".join(t.body for t in self.types.values())
        sguis = re.findall(r"GetScriptedGui\('(\w+)'\)", bodies)
        for posture in POSTURES:
            # the button, and its stand-in while the posture is in force (te_pa_current_mark, for its hover)
            self.assertEqual(sguis.count(f"te_pa_posture_{posture}_sgui"), 2, posture)
        for shape in SHAPES:
            self.assertIn(f"te_pa_move_{shape}_sgui", sguis)
        picker = _read(os.path.join(REPO, "gui", "te_pa_grants_generated.gui"))
        for home, actions in ACTION_HOME.items():
            if home == "te_pa_pv_popup_firm":
                body = _type_body(picker, home)
                for action in actions:
                    with self.subTest(action=action, home=home):
                        at = body.index(f"datacontext = \"[GetScriptedGui('te_pa_sa_{action}_sgui')]\"")
                        self.assertEqual(body.count(f"datacontext = \"[GetScriptedGui('te_pa_sa_{action}_sgui')]\""), 1)
                        slot = body[:at][body[:at].rindex("blockoverride "):]
                        self.assertTrue(slot.startswith(('blockoverride "buttons"', 'blockoverride "slot_button"')))
                continue
            body = _type_body(self.gui, home)
            for action in actions:
                with self.subTest(action=action, home=home):
                    self.assertEqual(sguis.count(f"te_pa_sa_{action}_sgui"), 1)
                    self.assertIn(f"GetScriptedGui('te_pa_sa_{action}_sgui')", body)
                    at = body.index(f"GetScriptedGui('te_pa_sa_{action}_sgui')")
                    self.assertIn("using = te_own_country_only", body[:at])
                    self.assertIn("visible = \"[Not( GetMetaPlayer.IsObserver )]\"", body[:at])
        # every action the state has is on the page
        every = set(re.findall(r"(?m)^(te_pa_sa_\w+_sgui) = \{", _read(SGUIS)))
        self.assertEqual({f"te_pa_sa_{a}_sgui" for acts in ACTION_HOME.values() for a in acts}, every)
        # the posture's three in the header, beside the posture
        header = _type_body(self.gui, "te_pa_page_header")
        for posture in POSTURES:
            self.assertIn(f"GetScriptedGui('te_pa_posture_{posture}_sgui')", header)
            self.assertIn(f"te_pa_posture_{posture}_btn_tt", header)
        self.assertIn('text = "te_pa_row_posture"', header)

    def test_holdings_show_every_card_closed(self):
        """§ 6.6: the holdings that matter most first. A GUI cannot sort, so each holding has a place, 1 to 7
        (te_pa_page_holding_pos_<h>), and the section draws seven slots, each holding every card under a test that its
        place is the slot's: slot k draws the k-th card exactly. Every slot shows (the owner, 2026-12-08: each card
        closes to its head line, so Show All went), and each card opens on a flag of its own, closed by default."""
        hold = _type_body(self.gui, "te_pa_page_holdings")
        count = "ScriptContainer.MakeScope.ScriptValue('te_pa_row_holdings_count')"
        self.assertNotIn("te_pa_holdings_all_open", self.gui)
        self.assertNotIn("te_pa_aw_show_all", hold)
        found = set()
        for k in range(1, 8):
            m = re.search(rf"visible = \"\[GreaterThanOrEqualTo_CFixedPoint\( {re.escape(count)}, "
                          rf"'\(CFixedPoint\){k}' \)\]\"", hold)
            self.assertIsNotNone(m, f"no slot {k}")
            slot = _block_from(hold, hold.rindex("{", 0, m.start()))
            for card, h, n in re.findall(r"te_pa_card_(\w+) = \{\s*visible = \"\[EqualTo_CFixedPoint\( ScriptContainer"
                                         r"\.MakeScope\.ScriptValue\('te_pa_page_holding_pos_(\w+)'\), "
                                         r"'\(CFixedPoint\)(\d)' \)\]\"\s*\}", slot):
                self.assertEqual((h, int(n)), (card, k))
                found.add((h, k))
            self.assertEqual(slot.count("te_pa_card_"), len(CARDS))
        self.assertEqual(found, {(h, k) for h in CARDS for k in range(1, 8)})
        for h in CARDS:
            with self.subTest(card=h):
                self.assertRegex(self.gui, rf"type te_pa_card_{h} = te_pa_holding_card \{{")
                self.assert_closed_by_default(_type_body(self.gui, f"te_pa_card_{h}"), f"te_pa_hold_{h}_open")
        # an organization's locals use the same card
        self.assert_closed_by_default(_type_body(self.gui, "te_pa_ma_page_locals"), "te_pa_hold_lc_open")

    def assert_closed_by_default(self, card, flag):
        """The card's drop-down toggles its own flag, its arrow points down while the flag is unset, and its body shows
        only while it is set: the head line (name, number held, highest strength, status) always shows."""
        toggle = re.search(r'blockoverride "card_toggle" \{', card)
        self.assertIsNotNone(toggle)
        toggle = _block_from(card, toggle.end() - 1)
        self.assertIn("te_pa_expand_toggle = {", toggle)
        self.assertIn(f"onclick = \"[GetVariableSystem.Toggle('{flag}')]\"", toggle)
        self.assertIn('tooltip = "te_pa_hold_expand_tt"', toggle)
        self.assertIn(f"visible = \"[Not( GetVariableSystem.Exists('{flag}') )]\"", toggle)
        self.assertIn(f"visible = \"[GetVariableSystem.Exists('{flag}')]\"", toggle)
        body = re.search(r'blockoverride "card_body_shown" \{', card)
        self.assertIsNotNone(body)
        self.assertEqual(_block_from(card, body.end() - 1).split("{", 1)[1].strip().rstrip("}").strip(),
                         f"visible = \"[GetVariableSystem.Exists('{flag}')]\"")

    def test_the_order_is_rank_then_strength_then_the_chips(self):
        values = _read(WINDOW_VALUES)
        for h in CARDS:
            with self.subTest(holding=h):
                rank = _no_comments(_txt_block(values, f"te_pa_row_holding_rank_{h}"))
                held = "te_pa_r_cn_n" if h == "cn" else f"te_pa_r_{h}"
                # 0 unless held as the state knows it (a secret holding's strength is 0 on the row)
                first = re.search(r"limit = \{([^{}]*)\}", rank).group(1)
                self.assertIn(f"var:{held} > 0", first)
                levels = [int(v) for v in re.findall(r"\bvalue = (\d)\b", rank)]
                self.assertEqual(levels, [0, 1, 2, 3, 4] if h == "cn" else
                                 [0, 1, 2, 4] if h in ("cartel", "town") else [0, 1, 2])
                key = _no_comments(_txt_block(values, f"te_pa_page_holding_key_{h}"))
                self.assertIn(f"te_pa_row_holding_rank_{h}", key)
                self.assertIn(f"te_pa_page_order_{h}", key)
                self.assertIn("floor = yes", key)
                pos = _no_comments(_txt_block(values, f"te_pa_page_holding_pos_{h}"))
                others = [g for g in CARDS if g != h]
                self.assertEqual(re.findall(r"te_pa_page_holding_key_(\w+) > te_pa_page_holding_key_" + h, pos), others)
        # the parts of a key cannot meet: the rank's step is above the strength's (tenths, times ten) and the order's
        consts = {m.group(1): float(m.group(2)) for m in re.finditer(r"(?m)^(te_pa_page_\w+) = ([\d.]+)", values)}
        orders = sorted(consts[f"te_pa_page_order_{h}"] for h in CARDS)
        self.assertEqual(orders, list(range(1, 8)))
        self.assertGreater(consts["te_pa_page_key_rank"], 100 * consts["te_pa_page_key_tenths"] ** 2 + max(orders))
        self.assertGreater(consts["te_pa_page_key_tenths"], max(orders))

    def test_nothing_secret_is_shown(self):
        """§ 4.6: a secret holding draws no card (its rank is 0), a concession kept quietly and a ledger line still
        secret are left out, and the counts read the same tests."""
        recent = _type_body(self.gui, "te_pa_page_recent")
        self.assertIn("GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_l_known'), '(CFixedPoint)0' )",
                      recent)
        cn = _type_body(self.gui, "te_pa_card_cn")
        self.assertIn("EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_ab_quiet'), '(CFixedPoint)0' )", cn)
        values = _no_comments(_read(WINDOW_VALUES))
        self.assertIn("var:te_pa_l_known ?= 1", _txt_block(values, "te_pa_page_recent_n"))
        for name in ("te_pa_page_cn_unsound", "te_pa_page_cn_expelled", "te_pa_page_cn_above", "te_pa_page_cn_unpaid"):
            self.assertIn("var:te_pa_ab_quiet ?= 0", _txt_block(values, name))
        # a row's own count is the company's te_pa_cn_shown_n, which leaves out one kept quietly (as te_pa_r_cn_n)
        self.assertIn("var:te_pa_cn_shown_n >= 2", _txt_block(values, "te_pa_page_cn_row_many"))
        # no name of the window's values collides with the rules' (te_pa_row_*_points, te_pa_v_*)
        for name in re.findall(r"(?m)^(te_pa_\w+) = ", values):
            with self.subTest(value=name):
                self.assertTrue(name.startswith(("te_pa_page_", "te_pa_row_holding_rank_")), name)

    def test_property_is_the_engines_list(self):
        """§ 6.4: GUI alone, what the headquarters and each regional headquarters own (vanilla's
        company_hq_assets_item), nothing stored."""
        prop = _type_body(self.gui, "te_pa_page_property")
        self.assertIn('datacontext = "[ScriptContainer.MakeScope.Var(\'te_pa_r_firm\').GetCompany]"', prop)
        self.assertIn('datacontext = "[Company.GetBuilding]"', prop)
        self.assertIn('datamodel = "[Company.GetRegionalHQs]"', prop)
        assets = _type_body(self.gui, "te_pa_page_hq_assets")
        self.assertIn('datamodel = "[Building.GetBuildingAssets]"', assets)
        self.assertIn("PROPERTY_SHARE_ENTRY_LABEL", assets)
        self.assertNotIn("ScriptValue(", prop + assets)
        # collapsed, as vanilla's list is (it can run to dozens of buildings); its flag named for its default
        self.assertIn("GetVariableSystem.Toggle('te_pa_property_open')", prop)
        self.assertIn('visible = "[GetVariableSystem.Exists(\'te_pa_property_open\')]"', prop)



# Standing's resting level on the page (second pass § 6.7, the owner's four sources of 2026-11-29): the six terms in
# the page's order, each a field of the row (te_pa_r_sn_<term>), and the foundation's floor after them.
SN_TERMS = ("climate", "employ", "wage", "price", "cartel", "town")


class StandingBreakdownTest(unittest.TestCase):
    """The firm's page shows what moves Standing (the owner was told "Each would show as a line under 'Drifting
    To'"): the base, the six terms of its resting level as signed and colored figures, the foundation's floor while it
    is what holds Standing up, then where it drifts to; "Not read yet" over the terms before the firm's first quarter
    on this build; each line's hover in neutral words, since another country's firms show the same texts."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _no_comments(pa_gui())
        cls.raw = pa_gui()
        cls.loc = _all_loc()
        cls.values = _read(WINDOW_VALUES)
        cls.types = _page_types()
        cur = _type_body(cls.gui, "te_pa_page_currencies")
        cls.stand = cur[cur.index("te_pa_row_stand_tt"):]

    def test_every_standing_field_the_rules_write_is_read_by_the_page(self):
        sync = _txt_block(_read(CORE_EFFECTS), "te_pa_row_sync")
        written = set(re.findall(r"\bTO = (te_pa_r_sn_\w+|te_pa_r_wage_share)\b", sync))
        self.assertEqual(written, {f"te_pa_r_sn_{t}" for t in SN_TERMS + ("found",)} | {"te_pa_r_wage_share"})
        bodies = "\n".join(t.body for t in self.types.values())
        text = bodies + "\n" + _read(WINDOW_VALUES) + "\n" + _loc_closure(self.loc, _keys_shown(bodies))
        for name in sorted(written):
            with self.subTest(field=name):
                self.assertRegex(text, rf"(?:GetVariableValue\('|var:){name}\b")

    def test_the_lines_in_order(self):
        """The base, the six terms, the foundation, then the row that ends the section: Drifting To and Events."""
        keys = re.findall(r'text = "te_pa_aw_l_(sn_\w+|drift|events)"', self.stand)
        self.assertEqual(keys, ["sn_base"] + [f"sn_{t}" for t in SN_TERMS] + ["sn_found", "drift", "events"])
        terms = re.findall(r"te_pa_page_term = \{", self.stand)
        self.assertEqual(len(terms), 8)
        for t in ("base",) + SN_TERMS + ("found",):
            with self.subTest(term=t):
                self.assertIn(f'tooltip = "te_pa_aw_sn_{t}_tt"', self.stand)
                self.assertIn(f"te_pa_aw_sn_{t}_tt", self.loc)
                self.assertIn(f"te_pa_aw_l_sn_{t}", self.loc)
        # the base is the rules' own constant, not a typed 50
        self.assertIn("raw_text = \"[ScriptContainer.MakeScope.ScriptValue('te_pa_stand_neutral')|0]\"", self.stand)

    def test_each_term_is_signed_and_colored(self):
        """|+= colors the figure (the +: green for a rise, red for a fall) and prints a rise's plus (the =); |+ alone
        colored it and printed no plus (seen in game, 2026-11-29). The base and the floor are levels, not terms, and
        keep the row's #v."""
        for t in SN_TERMS:
            with self.subTest(term=t):
                self.assertIn(f"raw_text = \"[ScriptContainer.GetVariableValue('te_pa_r_sn_{t}')|+=1]\"", self.stand)
        self.assertIn("raw_text = \"[ScriptContainer.GetVariableValue('te_pa_r_sn_found')|0]\"", self.stand)
        self.assertIn('default_format = "#v"', _type_body(self.raw, "te_pa_page_term"))

    def test_the_foundation_shows_only_while_it_holds_standing_up(self):
        at = self.stand.index('text = "te_pa_aw_l_sn_found"')
        cell = _block_from(self.stand, self.stand.rindex("te_pa_page_term = {", 0, at) + len("te_pa_page_term = "))
        self.assertIn("visible = \"[GreaterThan_CFixedPoint( ScriptContainer.MakeScope.ScriptValue("
                      "'te_pa_page_sn_found_holds'), '(CFixedPoint)0' )]\"", cell)
        holds = _no_comments(_txt_block(self.values, "te_pa_page_sn_found_holds"))
        for line in ("te_pa_page_sn_read > 0", "var:te_pa_r_sn_found > te_pa_page_sn_rest",
                     "te_pa_page_sn_lift >= te_pa_shown_min"):
            self.assertIn(line, holds)
        lift = _no_comments(_txt_block(self.values, "te_pa_page_sn_lift"))
        self.assertIn("value = var:te_pa_r_stand_anchor", lift)
        self.assertIn("subtract = te_pa_page_sn_rest", lift)

    def test_the_resting_level_is_the_rules_sum(self):
        """The page's sum is te_pa_stand_neutral_now's: the base and the same six, held to 0-100."""
        rest = _no_comments(_txt_block(self.values, "te_pa_page_sn_rest"))
        self.assertTrue(rest.strip().startswith("{\n\tvalue = te_pa_stand_neutral\n"), rest[:60])
        self.assertEqual(sorted(re.findall(r"value = var:te_pa_r_sn_(\w+)", rest)), sorted(SN_TERMS))
        neutral = _no_comments(_txt_block(_read(CORE_VALUES), "te_pa_stand_neutral_now"))
        self.assertEqual(sorted(re.findall(r"add = te_pa_v_sn_(\w+)", neutral)), sorted(SN_TERMS))
        for clamp in ("min = 0", "max = 100"):
            self.assertIn(clamp, rest)
            self.assertIn(clamp, neutral)
        self.assertNotIn("found", rest)          # the floor is not a part of the sum

    def test_not_read_yet_before_the_first_quarter(self):
        """Every field reads 0 on a row before the firm's first quarter on this build: "Not read yet" over the terms,
        as Boldness, while the anchor (the first version's figure) shows; nothing else drawn."""
        read = _no_comments(_txt_block(self.values, "te_pa_page_sn_read"))
        for t in SN_TERMS:
            self.assertIn(f"AND = {{ has_variable = te_pa_r_sn_{t} NOT = {{ var:te_pa_r_sn_{t} = 0 }} }}", read)
        self.assertIn("AND = { has_variable = te_pa_r_sn_found var:te_pa_r_sn_found > 0 }", read)
        self.assertIn("AND = { has_variable = te_pa_r_wage_share var:te_pa_r_wage_share > 0 }", read)
        gate = "ScriptContainer.MakeScope.ScriptValue('te_pa_page_sn_read'), '(CFixedPoint)0' )"
        note = self.stand.index(f'visible = "[Not( GreaterThan_CFixedPoint( {gate} )]"')
        self.assertIn('text = "te_pa_aw_not_read"', self.stand[note:note + 300])
        at = self.stand.index(f'visible = "[GreaterThan_CFixedPoint( {gate}]"')
        terms = _block_from(self.stand, self.stand.rindex("{", 0, at))
        self.assertEqual(terms.count("te_pa_page_term = {"), 8)
        self.assertNotIn("te_pa_aw_l_drift", terms)
        # both sit inside the Standing section's own gate, shown while its drop-down is open (the owner, 2026-12-08),
        # with the anchor's row after them
        outer_at = self.stand.index("visible = \"[And( GetVariableSystem.Exists('te_pa_cur_stand_open'), "
                                    "GreaterThan_CFixedPoint( ScriptContainer.MakeScope.ScriptValue("
                                    "'te_pa_page_stand_read'), '(CFixedPoint)0' ) )]\"\n")
        outer = _block_from(self.stand, self.stand.rindex("{", 0, outer_at))
        self.assertIn(terms, outer)
        self.assertGreater(outer.index("te_pa_aw_l_drift"), outer.index(terms))

    def test_the_hovers_are_plain_and_neutral(self):
        """The same page shows another country's firms: no "we", "our" or "us"; each names its figure."""
        keys = [f"te_pa_aw_sn_{t}_tt" for t in ("base",) + SN_TERMS + ("found",)]
        keys += ["te_pa_aw_sn_wage_share", "te_pa_aw_sn_wage_none", "te_pa_aw_stand_anchor_tt"]
        for key in keys:
            with self.subTest(key=key):
                text = _loc_closure(self.loc, {key})
                self.assertNotRegex(text, r"(?i)\b(we|our|us)\b")
                self.assertNotIn("\u2014", text)
        # the wage share as a percentage, and the employment share, the firm's own figures
        self.assertIn("GetVariableValue('te_pa_r_wage_share')|%0]", self.loc["te_pa_aw_sn_wage_share"])
        self.assertIn("goes to wages", self.loc["te_pa_aw_sn_wage_share"])
        self.assertIn("ScriptValue('te_pa_page_sn_employ_share')|%0]", self.loc["te_pa_aw_sn_employ_tt"])
        self.assertIn("te_pa_r_cartel", self.loc["te_pa_aw_sn_cartel_tt"])
        self.assertIn("te_pa_r_sn_found", self.loc["te_pa_aw_sn_found_tt"])
        # the game's own names and concepts, single-sourced
        climate = self.loc["te_pa_aw_sn_climate_tt"]
        for name in ("$ig_industrialists$", "$ig_petty_bourgeoisie$", "$ig_trade_unions$", "[concept_clout]",
                     "[concept_marginalized]", "concept_interest_group"):
            self.assertIn(name, climate)
        for t, holding in (("cartel", "cartel"), ("town", "town"), ("found", "found")):
            self.assertEqual(self.loc[f"te_pa_aw_l_sn_{t}"], f"$te_pa_holding_{holding}$")
        # the employment share read back from the term: its full share over its points
        share = _no_comments(_txt_block(self.values, "te_pa_page_sn_employ_share"))
        self.assertIn("divide = te_pa_sn_employ_max", share)
        self.assertIn("multiply = te_pa_sn_employ_full", share)

# The widest figure each format prints in a fixed cell: money (|D0) to a million, a percentage to 100, a signed
# Boldness term to 40, a strength or a score to its top (100 x 1.5, the held goal's 15 and a chance of 5).
FIGURES = {"D0": "999,999", "%0": "100%", "+%0": "+100%", "=%0": "+100%", "0": "170", "+0": "+40", "+=0": "+40", "1": "99.9",
           "+1": "+99.9", "+=1": "+99.9", "2": "1.50"}

# The longest company names the game can show (2026-11-29, from vanilla 1.15.2's localization and its dynamic name
# patterns, common/dynamic_company_names/00_dynamic_company_names.txt, with the mod's tags and dynamic country names):
# "<tag> <type> of <country>" from the mod's longest tag and longest dynamic country name, and vanilla's two longest
# flavored names. Each word fits a line of the window's list, so the row grows to them. A word wider than the line
# (vanilla's "Erste Brünner Maschinenfabriks-Gesellschaft", "Österreichische Waffenfabriks-Gesellschaft", the
# adjective in "Combined Galician-Lodomerian ...") wraps only if the game breaks at its hyphen, and the row's hover
# holds it (the play-test list, item 202).
LONG_NAMES = (
    "Synthetic Fuels & Rubber Conglomerate of Union of European Socialist Republics",
    "Companhia Geral da Agricultura das Vinhas do Alto Douro",
    "Compañía de Salitres y Ferrocarril de Antofagasta",
)


def _wrap(text, per_line):
    """Greedy word wrap at per_line characters, as a textbox breaks its lines at spaces."""
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > per_line:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}" if cur else word
    if cur:
        lines.append(cur)
    return lines


def _mod_company_names(loc):
    """The name of every company type the mod defines."""
    names = {}
    for path in sorted(glob.glob(os.path.join(REPO, "common", "company_types", "*.txt"))):
        for key in re.findall(r"(?m)^(company_\w+)\s*=\s*\{", _read(path)):
            if key in loc:
                names[key] = loc[key]
    return names


# Each holding card's effect figures (style rule 5: green good for the country whose page it is, red bad, whatever
# the direction; neither keeps the row's #v): the yield, the sign written before it, its color code ("" for neither)
# and its format. Every te_pa_row_* yield is a size, 0 or more, so the sign is written, not printed.
SIGNS = {
    "te_pa_row_cartel_cut": ("-", "#R", "%0"),         # the cartel's cut to throughput across the country
    "te_pa_row_cartel_funds": ("+", "#R", "%0"),       # the rents it adds to the firm's Funds
    "te_pa_row_reg_cut": ("-", "#R", "%0"),            # the regulator's cut to its cartel's exposure
    "te_pa_row_press_cut": ("-", "#R", "0"),           # the press's cut to its own firm's exposure
    "te_pa_row_press_push": ("+", "#G", "0"),          # its push on its rivals' exposure
    "te_pa_row_press_cm": ("+", "", "%0"),             # its campaign money: the firm's, neither
    "te_pa_row_town_tp": ("+", "#G", "%0"),            # a harsh town's throughput
    "te_pa_row_town_conn": ("+", "", "1"),             # a town's Connections: the firm's, neither
    "te_pa_row_town_sol": ("-", "#G", "%0"),           # a mild town's radicals and loyalists from SoL changes
    "te_pa_row_town_migration": ("+", "#G", "%0"),     # a mild town's migration pull
    "te_pa_row_lab_research": ("+", "#G", "%0"),       # a laboratory's research
    "te_pa_row_lab_tp": ("+", "#G", "%0"),             # its throughput across the country
    "te_pa_row_found_education": ("+", "#G", "%0"),    # a foundation's education access
    "te_pa_row_found_mortality": ("-", "#G", "%0"),    # its lower mortality
}


class SignTest(unittest.TestCase):
    """The first look in game (2026-11-29): "Education 6%" green and "Mortality 3%" white on the card, "-3%" red on
    the state card, both good for the player. Every effect figure carries its sign and the color of what it does to
    the country whose page or state it is on."""

    @classmethod
    def setUpClass(cls):
        # comments kept: a figure's color code starts with "#", which _no_comments would cut
        cls.gui = pa_gui()
        cls.state = _read(os.path.join(REPO, "gui", "te_state_panel_widgets.gui"))

    def test_every_card_figure_is_signed_and_colored(self):
        cards = "\n".join(_type_body(self.gui, f"te_pa_card_{h}") for h in CARDS)
        shown = set(re.findall(r"ScriptValue\('(te_pa_row_\w+)'\)\|", cards))
        self.assertEqual(shown, set(SIGNS))
        for name, (sign, color, fmt) in SIGNS.items():
            with self.subTest(figure=name):
                body = f"{sign}[ScriptContainer.MakeScope.ScriptValue('{name}')|{fmt}]"
                want = f"{color} {body}#!" if color else body
                raws = re.findall(rf'raw_text = "([^"]*\b{name}\b[^"]*)"', cards)
                self.assertTrue(raws, name)
                for raw in raws:
                    self.assertEqual(raw, want)

    def test_each_yield_is_a_size(self):
        """The sign is written, so each yield must be 0 or more: its strength times positive unit yields."""
        values = "\n".join(_read(os.path.join(REPO, "common", "script_values", f)) for f in (
            "te_pa_trust_values.txt", "te_pa_workforce_values.txt", "te_pa_politics_values.txt",
            "te_pa_tech_values.txt"))
        for name in SIGNS:
            with self.subTest(figure=name):
                block = _no_comments(_txt_block(values, name))
                self.assertNotIn("-1", block)
                self.assertNotRegex(block, r"subtract")

    def test_the_state_card_is_green_and_signed(self):
        """Every figure the state card shows is good for the state's owner, so both are green, signed by the format
        (te_pa_card_values.txt stores what lowers what the state wants lower negative)."""
        line = _type_body(self.state, "te_state_pa_line")
        for v in ("v1", "v2"):
            with self.subTest(figure=v):
                self.assertIn(f"raw_text = \"#G [ScriptContainer.GetVariableValue('te_pa_k_{v}')|=%0]#!\"", line)
        self.assertNotIn("|+%0]", line)
        card_values = _no_comments(_read(os.path.join(REPO, "common", "script_values", "te_pa_card_values.txt")))
        for name in ("te_pa_k_found_v2", "te_pa_k_town_sol"):
            self.assertIn("multiply = -1", _txt_block(card_values, name))


class ConcessionsCardTest(unittest.TestCase):
    """The first look in game: a firm with one concession read its summary, its row's figures and its ceiling in
    sentences, and its status on a line of its own. The summary shows with two or more, each row has the card's own
    strength row with its ceiling as a line, and the status word is at the card's head as every card's is."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _no_comments(pa_gui())
        cls.loc = _all_loc()
        cls.card = _type_body(cls.gui, "te_pa_card_cn")
        cls.row = _type_body(cls.gui, "te_pa_card_cn_row")

    def test_two_or_more_for_the_summary(self):
        two = "GreaterThanOrEqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_cn_n'), '(CFixedPoint)2' )"
        shown = _block_from(self.card, self.card.index("{", self.card.index('blockoverride "card_strength_shown"')))
        self.assertIn(f'visible = "[{two}]"', shown)
        effects = _block_from(self.card, self.card.index("{", self.card.index('blockoverride "card_effects"')))
        self.assertIn(f'visible = "[{two}]"', effects)
        self.assertIn('text = "te_pa_det_concession"', effects)
        base = _type_body(self.gui, "te_pa_holding_card")
        self.assertIn('block "card_strength_shown" {}', base)

    def test_the_status_word_is_at_the_head(self):
        status = _block_from(self.card, self.card.index("{", self.card.index('blockoverride "card_status"')))
        for key in ("te_pa_aw_status_action", "te_pa_aw_status_trouble", "te_pa_aw_status_above",
                    "te_pa_aw_status_unpaid"):
            self.assertIn(f"'{key}'", status)
        self.assertLess(status.index("te_pa_page_cn_above"), status.index("te_pa_page_cn_unpaid"))
        # the row names its own only with two or more (the head can't say whose it is); an expulsion always
        many = "GreaterThan_CFixedPoint( ScriptContainer.MakeScope.ScriptValue('te_pa_page_cn_row_many'), '(CFixedPoint)0' )"
        self.assertIn(many, self.row)
        self.assertIn("'te_pa_aw_cn_row_expel'", self.row)

    def test_each_row_is_a_cards_rows(self):
        self.assertIn("value = \"[FixedPointToFloat( ScriptContainer.GetVariableValue('te_pa_ab_str') )]\"", self.row)
        mark = _block_from(self.row, self.row.index("{", self.row.index("te_pa_page_mark = {")))
        self.assertIn("ScriptContainer.GetVariableValue('te_pa_ab_ceil')", mark)
        self.assertIn('tooltip = "te_pa_aw_ceil_cn_tt"', mark)
        for key in ("te_pa_aw_cn_row_name", "te_pa_aw_cn_row_trouble", "te_pa_aw_cn_row_str", "te_pa_aw_cn_row_ceil",
                    "te_pa_aw_l_point", "te_pa_aw_l_upkeep", "te_pa_aw_money_not_read"):
            self.assertIn(f'text = "{key}"', self.row)
            self.assertIn(key, self.loc)
        self.assertIn("te_pa_ab_ceil", self.loc["te_pa_aw_ceil_cn_tt"])
        # no sentence of figures left: the old row's two lines are gone
        for key in ("te_pa_aw_cn_row", "te_pa_aw_cn_row_money"):
            self.assertNotIn(f'"{key}"', self.gui)

    def test_the_row_fits(self):
        from test_private_actors_tab import UNITS, _Budget
        budget = type("B", (_Budget, unittest.TestCase), {"runTest": lambda self: None})()
        budget.setUpClass()
        head = _block_from(self.row, self.row.index("{", self.row.index("widget = {")))
        self.assertIn("size = { 464 22 }", head)
        # the QoL pass: the state's name, then its arrow (4 + 20); the Trouble cell gave the arrow its room
        self.assertIn("max_width = 300", head)
        self.assertIn("te_pa_state_goto = {", head)
        self.assertIn("max_width = 126", head)
        self.assertLessEqual(300 + 4 + 20 + 126, 464)
        # a land state's name (the longest, vanilla's, is under 30 letters)
        self.assertLessEqual(30 * UNITS["row"] * 1.1, 300)
        budget.fits("te_pa_aw_cn_row_trouble", 126, "row", "100")
        for need in ("minimumsize = { 130 22 }", "size = { 136 22 }", "minimumsize = { 122 22 }",
                     "minimumsize = { 58 22 }"):
            self.assertIn(need, self.row)
        # the QoL pass: the bar gave 64 to the trend, "+12/yr" at its widest
        self.assertEqual(130 + 6 + 136 + 6 + 122 + 6 + 58, 464)
        budget.fits("te_pa_aw_cn_row_str", 130, "row", "100")
        budget.fits("te_pa_aw_cn_row_ceil", 122, "row", "100")
        budget.fits("te_pa_aw_dy_cn", 58, "row", "-12")
        budget.fits("te_pa_aw_dy_flat", 58, "row")
        # the summary is a card line, which wraps
        self.assertIn("multiline = yes", _type_body(self.gui, "te_pa_card_line"))


class WindowWidthTest(unittest.TestCase):
    """Every fixed cell on the window fits its longest text (style guide rule 3), and each row of cells sums to its
    column: 480 a column, 464 inside a card."""

    @classmethod
    def setUpClass(cls):
        from test_private_actors_tab import UNITS, _Budget
        cls.budget = type("B", (_Budget, unittest.TestCase), {"runTest": lambda self: None})()
        cls.budget.setUpClass()
        cls.units = UNITS
        cls.gui = _no_comments(pa_gui())

    def fits(self, key, width, font="row", number="99"):
        with self.subTest(key=key, width=width):
            self.budget.fits(key, width, font, number)

    def raw_fits(self, raw, width):
        """A raw_text figure: its unit and the widest its format prints."""
        shown = re.sub(r"\[[^\[\]]*\|([^\]]+)\]", lambda m: FIGURES[m.group(1)], raw)
        shown = re.sub(r"@\w+!", "£", shown)
        shown = re.sub(r"#[A-Za-z]+ ", "", shown).replace("#!", "")      # a color code prints nothing
        need = len(shown) * self.units["row"] * 1.1
        with self.subTest(raw=raw):
            self.assertLessEqual(need, width, f"{raw!r} shows {shown!r}: {need:.0f} in {width}")

    def cells(self, block):
        """Each text key a blockoverride of that name gives, over the window's types."""
        return sorted(set(re.findall(rf'blockoverride "{block}" \{{\s*(?:tooltip = "\w+"\s*)?text = "(\w+)"',
                                     self.gui)))

    def test_the_window_holds_its_columns(self):
        popup = _type_body(self.gui, "te_pa_actor_popup")
        self.assertIn("size = { 1840 90% }", popup)
        body = _type_body(self.gui, "te_pa_actor_popup_body")
        self.assertIn("minimumsize = { 212 -1 }", body)
        self.assertIn("minimumsize = { 1500 -1 }", body)
        # a container actor's page (Phase 1's container host) holds the same three columns
        for name in ("te_pa_actor_page", "te_pa_ma_page", "te_pa_ca_page"):
            page = _type_body(self.gui, name)
            with self.subTest(page=name):
                self.assertIn("spacing = 30", page)
                self.assertEqual(page.count("minimumsize = { 480 -1 }"), 3)
        self.assertEqual(480 + 30 + 480 + 30 + 480, 1500)
        # pa7 (the owner, 2026-12-02): two scroll boxes in the window's 1770 inside its margins (2 x 35), each with
        # its margins (2 x 10) and vanilla's scrollbar of 8 (core.gui's vertical_scrollbar, min_width 8). The 14
        # that stood between the list and the page in one scroll box is now the list's margin, its bar and the page's
        # margin, 28.
        self.assertIn("size = { 240 -1 }", body)
        self.assertEqual(10 + 212 + 10 + 8, 240)
        self.assertLessEqual(240 + (10 + 1500 + 10 + 8) + 70, 1840)
        # sized for a 1920 x 1080 screen (the owner, 2026-12-08), with room to spare for a drag
        self.assertLess(1840, 1920)

    def test_the_firms_list(self):
        """212: 4, the icon 28, 4, the name 150, 4, the mark 18, 4. The name wraps rather than ending in "..." (style
        rule 3), and the row grows to it: a container sizes the button (resizeparent, vanilla's
        add_wargoal_type_item), at least 44 tall, the two lines at 17 the roster's row holds."""
        row = _type_body(self.gui, "te_pa_actor_switch_row")
        self.assertNotRegex(row, r"\bsize = \{ 212 ")                 # no fixed height
        self.assertIn("resizeparent = yes", row)
        self.assertIn("minimumsize = { 212 44 }", row)
        self.assertIn("maximumsize = { 212 -1 }", row)
        self.assertIn("position = { 4 0 }", row)
        self.assertIn("size = { 28 28 }", row)
        self.assertIn("position = { 36 0 }", row)
        name = _block_from(row, row.index("{", row.index("textbox = {")))
        self.assertIn("multiline = yes", name)
        self.assertIn("maximumsize = { 150 -1 }", name)
        self.assertIn("using = te_pa_fontsize_row", name)
        self.assertIn("raw_text = \"[Company.GetNameNoFormatting]\"", name)
        self.assertIn("position = { 190 0 }", row)
        self.assertIn("size = { 18 18 }", row)
        self.assertEqual(4 + 28 + 4 + 150 + 4 + 18 + 4, 212)
        # the hover gives the name whole
        self.assertIn('tooltip = "te_pa_aw_switch_tt"', row[:row.index("container = {")])
        self.assertIn("GetCompany.GetNameNoFormatting", self.budget.loc["te_pa_aw_switch_tt"])
        # two lines at 17 hold the name the first look elided; the longest the game can show takes more lines, each
        # word on a line (the row grows to them)
        per_line = 150 / (self.units["row"] * 1.1)
        self.assertEqual(len(_wrap("East Roman Plantations Inc.", per_line)), 2)
        names = list(LONG_NAMES) + list(_mod_company_names(self.budget.loc).values())
        self.assertGreater(len(names), 50)
        for name in names:
            with self.subTest(name=name):
                lines = _wrap(name, per_line)
                self.assertTrue(all(len(line) <= per_line for line in lines), lines)
        self.fits("te_pa_roster_header", 130, "heading")
        self.fits("te_pa_roster_count", 74)

    def test_the_header(self):
        head = _type_body(self.gui, "te_pa_page_header")
        # the posture's cell: its icon 24, 4, its word 164
        self.assertIn("size = { 192 28 }", head)
        self.assertIn("size = { 164 28 }", head)
        self.assertIn("fontsize_min = 15", head)
        self.assertEqual(24 + 4 + 164, 192)
        for posture in POSTURES:
            self.assertIn(f"private_actors_icons/posture_{posture}.dds", head)
        self.assertIn("size = { 284 28 }", head)
        self.assertEqual(head.count("size = { 92 28 }"), 3)
        # each button's text and its "in force" mark's (te_pa_current_mark)
        self.assertEqual(head.count("max_width = 84"), 6)
        self.assertEqual(head.count("te_pa_current_mark = {"), 3)
        self.assertEqual(192 + 4 + 284, 480)
        self.assertEqual(3 * 92 + 2 * 4, 284)
        for posture in POSTURES:
            self.fits(f"te_pa_posture_{posture}_btn", 84)
        for posture in ("Favored", "Tolerated", "Restrained"):
            with self.subTest(posture=posture):
                # at its smallest, 15 of the row's 17
                self.assertLessEqual(len(f"Posture: {posture}") * self.units["row"] * 15 / 17 * 1.1, 164)
        # the name between the icon and the map button (One Firm's, 2026-12-07): icon 40, 8, name 395, 8, button 29
        self.assertIn("maximumsize = { 395 44 }", head)
        self.assertIn("te_jmap_fp_map_button = {}", head)
        self.assertEqual(40 + 8 + 395 + 8 + 29, 480)
        self.fits("te_pa_row_exec_none", 480)
        self.fits("te_pa_det_seat_none", 480)

    def test_the_standing_orders_row(self):
        """Playtest notes P6, the second step: the override's row under the posture, its label in the posture's 192
        cell (shrinking to 15 before it elides) and its two buttons, 140 each, in the posture's buttons' 284."""
        row = _type_body(self.gui, "te_pa_ord_row")
        self.assertIn("size = { 192 28 }", row)
        self.assertIn("fontsize_min = 15", row)
        # each button, and the stand-in that shows in its place while its setting is in force (te_pa_current_mark)
        self.assertEqual(row.count("size = { 140 28 }"), 4)
        self.assertEqual(row.count("max_width = 132"), 4)
        self.assertEqual(2 * 140 + 4, 284)
        for key in ("te_pa_ord_follow_btn", "te_pa_ord_exempt_btn"):
            self.fits(key, 132)
        # all three: with the posture set by hand neither button is pressed, so the label alone says what is in force
        for key in ("te_pa_page_ord_follow", "te_pa_page_ord_exempt", "te_pa_page_ord_hand"):
            with self.subTest(key=key):
                shown = self.budget.shown(key)
                # at its smallest, 15 of the row's 17
                self.assertLessEqual(len(shown) * self.units["row"] * 15 / 17 * 1.1, 192, shown)

    def test_the_political_ties(self):
        """Playtest notes U1: the section's lines are the column's width; an interest group's name is read live, so
        each is held at the longest vanilla name, Petty Bourgeoisie."""
        ties = _type_body(self.gui, "te_pa_page_ties")
        for k in (1, 2, 3):
            self.assertIn(f"'(CFixedPoint){k - 1}' )]\"\n\t\t\ttooltip = \"te_pa_ties_pat_{k}_tt\"", ties)
        for key in ("te_pa_ties_exec", "te_pa_ties_exec_none", "te_pa_ties_own", "te_pa_ties_own_none",
                    "te_pa_ties_pat_1", "te_pa_ties_pat_2", "te_pa_ties_pat_3", "te_pa_ties_bet", "te_pa_ties_pat_none",
                    "te_pa_org_page_ig", "te_pa_org_page_ig_none"):
            with self.subTest(key=key):
                shown = self.budget.shown(key).replace("99", "Petty Bourgeoisie", 1)
                self.assertLessEqual(len(shown) * self.units["row"] * 1.1, 480, shown)
        self.fits("te_pa_ties_header", 300, font="heading")

    def test_the_cells(self):
        for name, label, value, width in (("te_pa_page_kv", 136, 100, 236), ("te_pa_card_kv", 136, 92, 228)):
            body = _type_body(self.gui, name)
            with self.subTest(cell=name):
                self.assertIn(f"size = {{ {width} 22 }}", body)
                self.assertIn(f"max_width = {label}", body)
                self.assertIn(f"max_width = {value}", body)
                self.assertEqual(label + value, width)
        self.assertEqual(2 * 236 + 8, 480)
        self.assertEqual(2 * 228 + 8, 464)
        labels = self.cells("kv_label")
        self.assertGreaterEqual(len(labels), 30)
        for key in labels:
            self.fits(key, 136)
        # the figures from the file as it stands: a color code starts with "#", which _no_comments would cut
        raws = sorted(set(re.findall(r'blockoverride "kv_value" \{\s*raw_text = "([^"]+)"', pa_gui())))
        self.assertGreater(len(raws), 30)
        for raw in raws:
            self.raw_fits(raw, 92)

    def test_the_meters_and_bars(self):
        meter = _type_body(self.gui, "te_pa_page_meter")
        # the currency's icon 20, 4, its text 168, in a cell of 192
        self.assertIn("size = { 192 22 }", meter)
        self.assertIn("maximumsize = { 168 22 }", meter)
        self.assertEqual(20 + 4 + 168, 192)
        self.assertIn("size = { 280 22 }", meter)
        self.assertEqual(192 + 8 + 280, 480)
        self.fits("te_pa_aw_funds", 168, number="9,999,999")
        self.fits("te_pa_row_conn", 168, number="100")
        self.fits("te_pa_row_stand", 168, number="100")
        for name in ("te_pa_page_bar_row", "te_pa_page_signed_row"):
            body = _type_body(self.gui, name)
            with self.subTest(row=name):
                self.assertIn("maximumsize = { 190 22 }", body)
                self.assertIn("size = { 220 22 }", body)
                self.assertIn("58", body)
        self.assertEqual(190 + 6 + 220 + 6 + 58, 480)
        for key in self.cells("bar_label"):
            self.fits(key, 190)
        # a percentage and the largest part's flag, 18, share the figure's 58
        self.assertLessEqual(len("100%") * self.units["row"] * 1.1 + 18, 58)
        self.assertLessEqual(len("+40") * self.units["row"] * 1.1, 58)
        goal = _type_body(self.gui, "te_pa_page_goal_row")
        # the held tick 20, the goal's icon 20, its name 150, its bar 216, its score 58, 4 between
        self.assertIn("size = { 20 22 }", goal)
        self.assertIn("size = { 20 20 }", goal)
        self.assertIn("maximumsize = { 150 22 }", goal)
        self.assertIn("size = { 216 22 }", goal)
        self.assertIn("maximumsize = { 58 22 }", goal)
        self.assertEqual(20 + 20 + 150 + 216 + 58 + 4 * 4, 480)
        for g in GOALS:
            self.fits(f"te_pa_goal_link_short_{g}", 150)     # the goal's concept link, under its short name
        self.fits("te_pa_det_score_head", 180)
        for key in ("te_pa_aw_income", "te_pa_aw_spending"):
            self.fits(key, 236)

    def test_the_standing_terms(self):
        """Standing's term cells, two to a row's width like te_pa_page_kv but with a longer label: 176 and 60."""
        body = _type_body(self.gui, "te_pa_page_term")
        self.assertIn("size = { 236 22 }", body)
        self.assertIn("max_width = 176", body)
        self.assertIn("max_width = 60", body)
        self.assertEqual(176 + 60, 236)
        labels = sorted(set(re.findall(r'blockoverride "term_label" \{\s*text = "(\w+)"', self.gui)))
        self.assertEqual(len(labels), 8)
        for key in labels:
            self.fits(key, 176)
        raws = sorted(set(re.findall(r'blockoverride "term_value" \{\s*raw_text = "([^"]+)"', pa_gui())))
        self.assertEqual(len(raws), 8)
        for raw in raws:
            self.raw_fits(raw, 60)

    def test_the_card(self):
        card = _type_body(self.gui, "te_pa_holding_card")
        self.assertIn("margin = { 8 6 }", card)
        self.assertIn("minimumsize = { 480 -1 }", card)
        # the head line (the owner, 2026-12-08: the card closes to it): the drop-down 20, 2, the icon 24, 4, the name 170,
        # the number held and highest strength 122, the status 122 at the right
        self.assertIn("size = { 464 28 }", card)
        head = card[card.index("size = { 464 28 }"):card.index('block "card_body_shown"')]
        self.assertIn("position = { 22 0 }", head)
        self.assertIn("position = { 50 0 }", head)
        self.assertIn("position = { 220 0 }", head)
        self.assertEqual(re.findall(r"max_width = (\d+)", head), ["170", "122", "122"])
        self.assertEqual(head.count("using = te_pa_fontsize_row"), 3)
        self.assertNotIn("te_pa_fontsize_heading", head)
        self.assertEqual(_type_body(self.gui, "te_pa_expand_toggle").count("size = { 20 22 }"), 1)
        self.assertLessEqual(20 + 2, 22)
        self.assertLessEqual(22 + 24 + 4, 50)
        self.assertLessEqual(50 + 170, 220)
        self.assertEqual(220 + 122 + 122, 464)
        self.assertIn("maximumsize = { 130 22 }", card)
        self.assertIn("size = { 136 22 }", card)
        self.assertIn("maximumsize = { 122 22 }", card)
        self.assertIn("maximumsize = { 58 22 }", card)
        # the QoL pass's trend beside the ceiling: the bar gave it 64
        self.assertEqual(130 + 6 + 136 + 6 + 122 + 6 + 58, 464)
        self.fits("te_pa_aw_dy_flat", 58)
        for h in HOLDINGS:
            self.fits(f"te_pa_aw_dy_{h}", 58, number="-12")
        line = _type_body(self.gui, "te_pa_card_line")
        self.assertIn("maximumsize = { 464 -1 }", line)
        def keys(body, block):
            text = re.search(rf'blockoverride "{block}" \{{[^{{}}]*?text = "([^"]+)"', body).group(1)
            # a SelectLocalization's two keys, after its test (which names the field it reads)
            return re.findall(r"'(te_pa_\w+)'", text.split("),", 1)[-1]) or [text]

        heads = {h: _type_body(self.gui, f"te_pa_card_{h}") for h in CARDS}
        heads["lc"] = _type_body(self.gui, "te_pa_ma_page_locals")
        for h, body in heads.items():
            # the name, alone or with its count at two figures ("Laboratories x 12")
            for key in keys(body, "card_name"):
                self.fits(key, 170)
            # "Strength 100", or "Strongest 100" while two or more are held
            for key in keys(body, "card_head_figure"):
                self.fits(key, 122, number="100")
        for h in CARDS:
            body = heads[h]
            strength = re.search(r'blockoverride "card_strength_text" \{\s*tooltip = "\w+"\s*text = "(\w+)"', body)
            self.fits(strength.group(1), 130, number="100")
            ceiling = re.search(r'blockoverride "card_ceiling_text" \{[^{}]*text = "(\w+)"', body)
            # a home holding's "N of M held" (step 3) at two figures: a cap of 100 would need a third of the world's
            # GDP in one firm's profit for towns and foundations, all of it for laboratories (te_pa_rec_max_<h>)
            self.fits(ceiling.group(1), 122, number="99" if h in ("town", "lab", "found") else "100")
        for key in ("te_pa_aw_status_action", "te_pa_aw_status_trouble", "te_pa_aw_status_above",
                    "te_pa_aw_status_unpaid"):
            self.fits(key, 122)

    def test_the_buttons(self):
        for name, width, text in (("te_pa_card_button", 228, 220), ("te_pa_action_button", 236, 228)):
            body = _type_body(self.gui, name)
            with self.subTest(button=name):
                self.assertIn(f"size = {{ {width} 28 }}", body)
                self.assertIn(f"max_width = {text}", body)
            for action in re.findall(rf"{name} = \{{[^{{}}]*?GetScriptedGui\('te_pa_sa_(\w+)_sgui'\)", self.gui):
                self.fits(f"te_pa_sa_{action}_btn", text)
        self.assertEqual(2 * 228 + 8, 464)
        self.assertEqual(2 * 236 + 8, 480)
        for key in ("te_pa_roster_show_all", "te_pa_ma_roster_show_all", "te_pa_aw_show_fewer"):
            self.fits(key, 148)

    def test_the_property_line(self):
        assets = _type_body(self.gui, "te_pa_page_hq_assets")
        self.assertIn("size = { 480 28 }", assets)
        self.assertIn("size = { 26 26 }", assets)
        self.assertIn("maximumsize = { 348 26 }", assets)
        self.assertIn("maximumsize = { 94 26 }", assets)
        self.assertEqual(26 + 6 + 348 + 6 + 94, 480)
        prop = _type_body(self.gui, "te_pa_page_property")
        self.assertIn("size = { 480 38 }", prop)


class SecondLookTest(unittest.TestCase):
    """The second in-game look's two leftovers (2026-11-29): Reach's mark on a part of 0%, and the overview's Market
    Power box reading "Highest: 0" over a firm's name on a save from before it read Market Power."""

    @classmethod
    def setUpClass(cls):
        cls.window = _read(WINDOW_VALUES)
        cls.core = _read(CORE_VALUES)
        cls.gui = _no_comments(pa_gui())

    def test_the_shown_floor(self):
        self.assertRegex(self.core, r"(?m)^te_pa_shown_min = 0\.01$")

    def test_reachs_mark_waits_for_a_reach_above_0(self):
        for part in ("tariff", "world", "adv"):
            with self.subTest(part=part):
                body = _txt_block(self.window, f"te_pa_page_reach_{part}_top")
                self.assertIn("var:te_pa_r_reach >= te_pa_shown_min", body)
                self.assertIn(f"var:te_pa_r_reach_{part} > 0", body)
                self.assertIn(f"ScriptValue('te_pa_page_reach_{part}_top')", self.gui)

    def test_the_market_power_box_names_a_firm_only_with_its_figure(self):
        body = _txt_block(self.core, "te_pa_tab_has_top")
        for line in ("has_variable = te_pa_ov_top", "has_variable = te_pa_ov_top_power",
                     "var:te_pa_ov_top_power >= te_pa_shown_min"):
            self.assertIn(line, body)
        # the box's figure and its hover both read it
        self.assertIn("ScriptValue('te_pa_tab_has_top')", _type_body(self.gui, "te_pa_overview_panel"))
        self.assertIn("ScriptValue('te_pa_tab_has_top')", _all_loc()["te_pa_ov_top_tt"])

    def test_the_overview_is_stored_after_the_version_check(self):
        """te_pa_monthly runs the version check first and stores the overview last, after the turns and the quarter,
        so the pulse that re-reads a save's firms after an update leaves the overview right."""
        monthly = _no_comments(_txt_block(_read(CORE_EFFECTS), "te_pa_monthly"))
        at = monthly.index("te_pa_ov_refresh = yes")
        for earlier in ("te_pa_gen_ver_check = yes", "te_pa_turn = yes", "te_pa_quarter = yes"):
            self.assertLess(monthly.index(earlier), at, earlier)


# The Concessions track's C7 (plan docs/superpowers/plans/2026-11-29-private-actors-concessions.md; spec § 6.5): the
# legal basis by code (te_pa_cn_basis_code; -1 on a row kept quietly, P24), each with its name and its hover.
BASES = {-1: "hidden", 0: "none", 1: "subject", 2: "rights", 3: "bloc", 4: "cc", 5: "open", 6: "frontier"}
CN_TRIGGERS = os.path.join(REPO, "common", "scripted_triggers", "te_pa_abroad_triggers.txt")


def _custom_branches(name):
    """A custom loc's branches keyed by the number its first trigger compares, 'fallback' for none."""
    out = {}
    for trig, key in custom_options(name):
        m = re.search(r"\?= (-?\d+)", trig)
        out.setdefault(int(m.group(1)) if m else "fallback", key)
    return out


class ConcessionSurfacesTest(unittest.TestCase):
    """What the concessions track built shows where a player reads a concession: its legal basis, a concession with
    none, its privilege and its host's cost, a trading post's frontier trade (new money), the draw of investment, a
    concession that pays for itself, and the pledge of investment rights on the firm's page."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _no_comments(pa_gui())
        cls.loc = _all_loc()
        cls.fx = _no_comments(_read(ABROAD_EFFECTS))
        cls.fill = _txt_block(cls.fx, "te_pa_ab_row_fill")
        cls.card = _type_body(cls.gui, "te_pa_card_cn")
        cls.row = _type_body(cls.gui, "te_pa_card_cn_row")
        cls.abroad = _type_body(cls.gui, "te_pa_abroad_panel")
        cls.values = _no_comments(_read(WINDOW_VALUES))

    def rendered(self, key, depth=0):
        """A key's text with its splices resolved (vanilla's names included), data and formatting left in."""
        self.assertLess(depth, 6, key)
        v = self.loc[key]
        v = re.sub(r"\[(concept_\w+)\]",
                   lambda m: self.rendered(m.group(1), depth + 1) if m.group(1) in self.loc else m.group(0), v)
        return re.sub(r"\$(\w+)(?:\|[^$]*)?\$",
                      lambda m: self.rendered(m.group(1), depth + 1) if m.group(1) in self.loc else m.group(0), v)

    def test_the_row_carries_the_basis_privilege_trade_and_draw(self):
        for field in ("basis", "pw", "tw", "sf"):
            with self.subTest(field=field):
                # each set to 0 first, so a row from a slot the first version made reads 0, then the slot's own
                self.assertIn(f"set_variable = {{ name = te_pa_ab_{field} value = 0 }}", self.fill)
                self.assertIn(f"te_pa_ab_copy = {{ N = $N$ FROM = {field} TO = te_pa_ab_{field} }}", self.fill)
                self.assertLess(self.fill.index(f"name = te_pa_ab_{field} value = 0"),
                                self.fill.index(f"FROM = {field} TO = te_pa_ab_{field}"))
        # the ceiling's legal term, from the rules' own value read against the row's basis
        self.assertIn("set_variable = { name = te_pa_cn_w_basis value = var:te_pa_ab_basis }", self.fill)
        self.assertIn("set_variable = { name = te_pa_ab_legal value = te_pa_cn_legal_value }", self.fill)
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_w_basis }", self.fill)
        self.assertLess(self.fill.index("te_pa_ab_legal value = te_pa_cn_legal_value"),
                        self.fill.index("te_pa_drop = { VAR = te_pa_cn_w_basis }"))
        # the draw: only while the slot draws (te_pa_cn_draws), in a country, of a type that draws for some group;
        # the slot's strength over 100 times the unit, as the state pulse applies it
        draw = self.fill[self.fill.index("name = te_pa_ab_draw value = 0"):]
        self.assertIn("te_pa_cn_draws = { N = $N$ }", draw)
        self.assertIn("var:te_pa_c$N$_kind ?= 1", draw)
        self.assertIn("NOT = { te_pa_gen_cn_type_drawless = { VAR = te_pa_c$N$_type } }", draw)
        self.assertRegex(draw, r"value = scope:te_pa_ab_row_state\.var:te_pa_c\$N\$_str\s+divide = te_pa_cn_max\s+"
                               r"multiply = te_pa_gen_concession_draw")

    def test_the_basis_has_a_name_per_code(self):
        names = _custom_branches("te_pa_cn_basis_name")
        self.assertEqual({k: v for k, v in names.items() if k != "fallback"},
                         {code: f"te_pa_basis_{word}" for code, word in BASES.items()})
        self.assertEqual(names["fallback"], "te_pa_basis_none")
        hovers = _custom_branches("te_pa_cn_basis_hover")
        # the rights track's third pass (R1): Investment Rights from the host's top overlord names it, before the
        # host's own
        self.assertEqual({k: v for k, v in hovers.items() if k != "fallback"},
                         {code: f"te_pa_basis_{word}_via_tt" if code == 2 else f"te_pa_basis_{word}_tt"
                          for code, word in BASES.items()})
        self.assertIn("Var('te_pa_ab_via').GetCountry.GetName", self.loc["te_pa_basis_rights_via_tt"])
        fill = _txt_block(_read(os.path.join(REPO, "common", "scripted_effects", "te_pa_abroad_effects.txt")),
                          "te_pa_ab_row_fill")
        via = fill[fill.index("te_pa_drop = { VAR = te_pa_ab_via }"):]
        for needed in ("var:te_pa_ab_basis ?= 2",
                       "NOT = { te_pa_cn_rights_own = { HOST = scope:te_pa_ab_row_state.owner HOME = scope:te_pa_ab_via_home } }",
                       "te_pa_cn_rights_via_overlord = { HOST = scope:te_pa_ab_row_state.owner HOME = scope:te_pa_ab_via_home }",
                       "name = te_pa_ab_via value = scope:te_pa_ab_row_state.owner.top_overlord"):
            self.assertIn(needed, via)
        for code, word in BASES.items():
            with self.subTest(basis=word):
                self.assertIn(f"te_pa_basis_{word}", self.loc)
                tt = self.loc[f"te_pa_basis_{word}_tt"]
                self.assertNotIn("—", tt)
        # the names are the game's own where it has them, spliced, never retyped
        for word, key in (("subject", "concept_subject"), ("rights", "foreign_investment_rights"),
                          ("bloc", "concept_power_bloc"), ("cc", "corporate_concessions"), ("open", "globalization")):
            self.assertEqual(self.loc[f"te_pa_basis_{word}"], f"${key}$", word)
        # the line on the firm's card names it, and the ceiling's legal term is in the row's hover
        self.assertIn("GetCustom('te_pa_cn_basis_name')", self.loc["te_pa_aw_cn_basis"])
        self.assertIn('text = "te_pa_aw_cn_basis"', self.row)
        self.assertIn('tooltip = "te_pa_cn_basis_tt"', self.row)
        self.assertIn("GetCustom('te_pa_cn_basis_hover')", self.loc["te_pa_cn_basis_tt"])
        # the row's hover: a line by code, the ceiling's legal term with any basis
        lines = _custom_branches("te_pa_cn_basis_line")
        self.assertEqual(set(lines), {-1, 0, "fallback"})
        self.assertIn("te_pa_ab_legal", self.loc[lines["fallback"]])
        self.assertIn("GetCustom('te_pa_cn_basis_name')", self.loc[lines["fallback"]])
        for key in ("te_pa_ab_row_named_tt", "te_pa_ab_row_quiet_tt"):
            self.assertIn("GetCustom('te_pa_cn_basis_line')", self.loc[key], key)
        # the Abroad section's rows each say it on a second line
        for line in ("te_pa_ab_here_line2", "te_pa_ab_out_line2"):
            self.assertIn(f'text = "{line}"', self.abroad)
            self.assertIn("GetCustom('te_pa_cn_basis_name')", self.loc[line])

    def test_a_concession_without_a_basis_says_so(self):
        # its status word, at the card's head and on its row, apart from Unpaid
        self.assertEqual(self.loc["te_pa_aw_status_no_basis"], "No Basis")
        status = _block_from(self.card, self.card.index("{", self.card.index('blockoverride "card_status"')))
        self.assertIn("'te_pa_aw_status_no_basis'", status)
        self.assertLess(status.index("te_pa_page_cn_no_basis"), status.index("te_pa_page_cn_above"))
        no_basis = _txt_block(self.values, "te_pa_page_cn_no_basis")
        self.assertIn("var:te_pa_ab_st ?= 3", no_basis)
        self.assertIn("var:te_pa_ab_quiet ?= 0", no_basis)
        unsound = _txt_block(self.values, "te_pa_page_cn_unsound")
        self.assertIn("var:te_pa_ab_st ?= 3", unsound)
        # the row's red line (with two or more, as Unpaid's) says No Basis, not Unpaid
        at = self.row.index("'te_pa_aw_status_no_basis'")
        line = _block_from(self.row, self.row.rindex("te_pa_card_line = {", 0, at) + len("te_pa_card_line = "))
        self.assertIn("EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_ab_st'), '(CFixedPoint)3' ), "
                      "'te_pa_aw_status_no_basis'", line)
        # its basis line says None, and its hover its own Trouble; what would give one is the Legal Basis concept's,
        # linked in the hover's heading, by the game's own names
        self.assertEqual(_custom_branches("te_pa_cn_basis_hover")[0], "te_pa_basis_none_tt")
        tt = self.rendered("te_pa_basis_none_tt")
        self.assertIn("te_pa_cn_t_no_basis", tt)
        self.assertIn("[concept_te_pa_basis]", self.loc["te_pa_basis_none_tt"])
        rule = self.rendered("concept_te_pa_basis_desc")
        for name in ("Investment Rights", "Corporate Concessions", "Subject", "Power Bloc", "Globalization"):
            self.assertIn(name, rule)
        self.assertIn("te_pa_cn_t_no_basis", rule)
        # no figure for what it is not paid: the yield row hides
        yields = _block_from(self.row, self.row.rindex("flowcontainer = {", 0, self.row.index("te_pa_cn_pay_tt"))
                             + len("flowcontainer = "))
        self.assertIn("Not( EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_ab_st'), '(CFixedPoint)3' ) )",
                      yields)

    def test_the_card_shows_the_privilege(self):
        pay = _txt_block(self.values, "te_pa_page_cn_pay_q")
        self.assertIn("var:te_pa_ab_pw", pay)
        self.assertIn("var:te_pa_ab_tw", pay)
        self.assertIn("multiply = te_pa_cn_weeks_quarter", pay)
        self.assertIn("'te_pa_link_privilege'", self.row)
        self.assertIn("'te_pa_aw_l_trade'", self.row)
        self.assertIn("'te_pa_aw_cn_pay_value'", self.row)
        # in K/M through the small-figure switch (test_pa_money_figures.py), which reads the same value
        self.assertIn("$te_pa_fig_page_cn_pay_q$", self.loc["te_pa_aw_cn_pay_value"])
        self.assertIn("ScriptValue('te_pa_page_cn_pay_q')|K", self.loc["te_pa_fig_page_cn_pay_q_k"])
        # unpaid: the word, never a bare 0
        self.assertIn("'te_pa_aw_cn_unpaid_value'", self.row)
        value = self.row[self.row.index("'te_pa_aw_cn_unpaid_value'") - 300:self.row.index("'te_pa_aw_cn_unpaid_value'")]
        self.assertIn("EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_ab_st'), '(CFixedPoint)1' )", value)
        self.assertIn("Unpaid", self.rendered("te_pa_aw_cn_unpaid_value"))
        # the hover: this concession's pay; how it is sized, from the live values, and what the firm needs Funds for,
        # are the Privilege concept's
        branches = _custom_branches("te_pa_cn_pay_hover")
        self.assertIn("te_pa_cn_priv_tt", branches.values())
        priv = self.loc["te_pa_cn_priv_tt"]
        # each figure in K/M through its small-figure switch (test_pa_money_figures.py), which reads the same value
        for name in ("te_pa_page_cn_pay_q", "te_pa_ab_pw"):
            fig = "te_pa_fig_" + name[len("te_pa_"):]
            self.assertIn(f"${fig}$", priv, name)
            self.assertIn(f"ScriptValue('{name}')" if not name.startswith("te_pa_ab_") else f"('{name}')",
                          self.loc[fig], name)
        self.assertIn("$te_pa_cn_host_privileges$", priv)
        rule = self.loc["concept_te_pa_privilege_desc"]
        for name in ("te_pa_cn_priv_mult_base", "te_pa_cn_priv_mult_full", "te_pa_cn_priv_levels_full",
                     "te_pa_cn_trade_mult"):
            self.assertIn(f"ScriptValue('{name}')", rule, name)
        for words in ("upkeep", "$te_pa_cn_host_privileges$", "[concept_te_pa_funds] only for the rest"):
            self.assertIn(words, rule)
        self.assertIn("te_pa_cn_unpaid_tt", branches.values())
        # the host's Abroad row shows the privilege as its cost, a week, as its budget does
        self.assertIn("$te_pa_fig_ab_pw$", self.loc["te_pa_cn_pay_here_cost"])
        self.assertIn("a week", self.loc["te_pa_cn_pay_here_cost"])
        self.assertIn("GetCustom('te_pa_cn_pay_here')", self.loc["te_pa_ab_here_line2"])
        self.assertIn("GetCustom('te_pa_cn_pay_out')", self.loc["te_pa_ab_out_line2"])
        here = [k for _, k in custom_options("te_pa_cn_pay_here")]
        out = [k for _, k in custom_options("te_pa_cn_pay_out")]
        self.assertIn("te_pa_cn_pay_here_unpaid", here)
        self.assertIn("te_pa_cn_pay_out_unpaid", out)
        self.assertIn("te_pa_cn_pay_out_priv", out)
        self.assertIn("te_pa_cn_pay_out_trade", out)

    def test_a_concession_that_pays_for_itself_says_so(self):
        at = self.row.index('text = "te_pa_aw_cn_sf"')
        box = _block_from(self.row, self.row.rindex("textbox = {", 0, at) + len("textbox = "))
        self.assertIn("EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_ab_sf'), '(CFixedPoint)1' )", box)
        self.assertIn('tooltip = "te_pa_cn_sf_tt"', box)
        self.assertEqual(self.loc["te_pa_aw_cn_sf"], "[Concept('concept_te_pa_privilege','Pays for Itself')]")
        # the hover: its own pay and upkeep; what it means, the concept
        tt = self.loc["te_pa_cn_sf_tt"]
        self.assertIn("$te_pa_fig_page_cn_pay_q$", tt)
        self.assertIn("$te_pa_fig_ab_upk$", tt)
        self.assertIn("ScriptValue('te_pa_page_cn_pay_q')", self.loc["te_pa_fig_page_cn_pay_q"])
        self.assertIn("GetVariableValue('te_pa_ab_upk')", self.loc["te_pa_fig_ab_upk"])
        rule = self.loc["concept_te_pa_privilege_desc"]
        self.assertIn("Pays for Itself", rule)
        self.assertIn("retrenchment", rule)

    def test_frontier_trade_is_named_new_money(self):
        currencies = _type_body(self.gui, "te_pa_page_currencies")
        self.assertIn('tooltip = "te_pa_aw_inc_trade_tt"', currencies)
        self.assertIn('text = "te_pa_aw_l_trade"', currencies)
        self.assertIn("ScriptContainer.GetVariableValue('te_pa_r_inc_trade')|D0", currencies)
        self.assertIn("new money", self.loc["concept_te_pa_privilege_desc"])
        self.assertEqual(self.loc["te_pa_aw_l_trade"], "[Concept('concept_te_pa_privilege','Frontier Trade')]")
        # after the concessions' privilege, and the funds section reads it as income
        self.assertLess(currencies.index("te_pa_r_inc_conc"), currencies.index("te_pa_r_inc_trade"))
        self.assertIn("AND = { has_variable = te_pa_r_inc_trade var:te_pa_r_inc_trade > 0 }",
                      _txt_block(self.values, "te_pa_page_funds_read"))
        # a trading post's own figure on its Abroad row: new money too, and on the card its week's and quarter's
        self.assertIn("new money", self.loc["te_pa_cn_pay_out_trade"])
        self.assertIn("$te_pa_fig_ab_tw$", self.loc["te_pa_cn_trade_tt"])
        self.assertIn("GetVariableValue('te_pa_ab_tw')", self.loc["te_pa_fig_ab_tw"])

    def test_a_quiet_concession_hides_its_basis(self):
        at = self.fill.index("limit = { var:te_pa_ab_quiet ?= 1 }")
        hide = _block_from(self.fill, self.fill.rindex("if = {", 0, at))
        self.assertIn("set_variable = { name = te_pa_ab_basis value = -1 }", hide)
        # its legal term goes with it (it would say what kind of basis stands)
        self.assertIn("set_variable = { name = te_pa_ab_legal value = 0 }", hide)
        # after the quiet mark is written, and after the basis and its legal term are read
        self.assertLess(self.fill.index("name = te_pa_ab_quiet value = 1"), at)
        self.assertLess(self.fill.index("FROM = basis TO = te_pa_ab_basis"), at)
        self.assertLess(self.fill.index("te_pa_ab_legal value = te_pa_cn_legal_value"), at)
        # its host still sees its cost: the privilege is copied whatever the row
        self.assertNotIn("te_pa_ab_pw", hide)
        self.assertIn("FROM = pw TO = te_pa_ab_pw", self.fill)
        for key in ("te_pa_basis_hidden", "te_pa_basis_hidden_tt", "te_pa_cn_basis_line_hidden"):
            for field in ("te_pa_ab_firm", "te_pa_ab_home", "te_pa_ab_prot", "te_pa_k_firm", "te_pa_k_home"):
                self.assertNotIn(field, self.loc[key], key)
        self.assertEqual(_custom_branches("te_pa_cn_basis_line")[-1], "te_pa_cn_basis_line_hidden")
        # no draw either: te_pa_cn_draws reads the quiet mark
        self.assertIn("NOT = { te_pa_cn_is_quiet = { N = $N$ } }",
                      _txt_block(_no_comments(_read(CN_TRIGGERS)), "te_pa_cn_draws"))

    def test_the_draw_on_the_card(self):
        at = self.row.index('tooltip = "te_pa_cn_draw_tt"')
        cell = _block_from(self.row, self.row.rindex("te_pa_card_kv = {", 0, at) + len("te_pa_card_kv = "))
        self.assertIn("GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_ab_draw'), '(CFixedPoint)0' )",
                      cell)
        self.assertIn("raw_text = \"#G [ScriptContainer.GetVariableValue('te_pa_ab_draw')|=%0]#!\"", _type_body(
            pa_gui(), "te_pa_card_cn_row"))
        self.assertIn('text = "te_pa_aw_l_draw"', cell)
        tt = self.loc["te_pa_cn_draw_tt"]
        self.assertIn("GetCustom('te_pa_cn_draw_groups')", tt)
        self.assertIn("ScriptValue('te_pa_gen_concession_draw')", tt)
        self.assertIn("construction", tt.lower())

    def test_the_old_yields_are_gone_from_the_text(self):
        for key in ("te_pa_ab_header_tt", "te_pa_aw_cn_row_tt", "te_pa_chip_concession_tt", "te_pa_ab_line_country",
                    "te_pa_ab_line_frontier"):
            with self.subTest(key=key):
                text = self.loc[key]
                self.assertNotIn("output", text)
                self.assertNotIn("throughput", text)
                self.assertNotIn("pays the firm Funds", text)
                self.assertNotIn("pays its firm Funds", text)
        # the privileges spec's package 0: the host's payment is a subsidy ("privilege" is a grant's now)
        self.assertIn("subsidy", self.loc["te_pa_chip_concession_tt"])
        self.assertIn("subsidy", self.loc["te_pa_ab_header_tt"])

    def test_the_rights_pledge_shows_on_the_firms_page(self):
        goals = _type_body(self.gui, "te_pa_page_goals")
        at = goals.index('text = "te_pa_det_rights_pledge"')
        # the QoL pass: a te_pa_linked_line, its state's arrow at its end
        line = _block_from(goals, goals.rindex("te_pa_linked_line = {", 0, at) + len("te_pa_linked_line = "))
        self.assertIn("Var('te_pa_r_rp_state').GetState", line)
        self.assertIn("visible = \"[ScriptContainer.HasVariable('te_pa_r_rp_state')]\"", line)
        self.assertIn('tooltip = "te_pa_row_rights_pledge_tt"', line)
        # after the law pledge's line, under the goals
        self.assertLess(goals.index('text = "te_pa_det_pledge"'), at)
        sync = _no_comments(_txt_block(_read(CORE_EFFECTS), "te_pa_row_sync"))
        for frm, to in (("te_pa_rp_state", "te_pa_r_rp_state"), ("te_pa_rp_host", "te_pa_r_rp_host")):
            self.assertIn(f"te_pa_copy_scope = {{ FIRM = te_pa_sync_firm FROM = {frm} TO = {to} }}", sync)
        self.assertIn("te_pa_copy_from = { FIRM = te_pa_sync_firm FROM = te_pa_rp_left TO = te_pa_r_rp_left }", sync)
        self.assertIn("set_variable = { name = te_pa_rp_left value = te_pa_rp_left_value }", sync)
        text = self.loc["te_pa_det_rights_pledge"]
        for field in ("te_pa_r_rp_host", "te_pa_r_rp_state", "te_pa_r_rp_left"):
            self.assertIn(field, text)
        tt = self.rendered("te_pa_row_rights_pledge_tt")
        for name in ("Investment Rights", "te_pa_rp_kept_conn", "te_pa_pt_refuse_conn", "te_pa_r_rp_left"):
            self.assertIn(name, tt)
        self.assertIn("refused", tt)
        # the rights track's third pass (R4): the ways it could be kept, named with the grantor where the host's
        # overlord grants its rights (te_pa_rp_row_ways), and the reach in a word on the line (te_pa_rp_row_word)
        self.assertIn("GetCustom('te_pa_rp_row_ways')", self.loc["te_pa_row_rights_pledge_tt"])
        for key in ("te_pa_rp_row_ways_host", "te_pa_rp_row_ways_via"):
            ways = self.rendered(key)
            for needed in ("investment rights treaty", "Corporate Concessions", "Subject", "Power Bloc",
                           "Diplomatic Play"):
                self.assertIn(needed, ways, key)
        self.assertIn("te_pa_r_rp_grantor", self.loc["te_pa_rp_row_ways_via"])
        self.assertIn("GetCustom('te_pa_rp_row_word')", text)
        self.assertIn("GetCustom('te_pa_rp_row_via')", text)
        for frm, to in (("te_pa_rp_grantor", "te_pa_r_rp_grantor"), ("te_pa_rp_shelter", "te_pa_r_rp_shelter")):
            self.assertIn(f"te_pa_copy_scope = {{ FIRM = te_pa_sync_firm FROM = {frm} TO = {to} }}", sync)
        self.assertIn("te_pa_copy_from = { FIRM = te_pa_sync_firm FROM = te_pa_rp_word TO = te_pa_r_rp_word }", sync)

    def test_the_surfaces_fit(self):
        from test_private_actors_tab import UNITS, _Budget
        budget = type("B", (_Budget, unittest.TestCase), {"runTest": lambda self: None})()
        budget.setUpClass()
        for key in ("te_pa_aw_l_priv", "te_pa_link_privilege", "te_pa_aw_l_trade", "te_pa_aw_l_draw"):
            budget.fits(key, 136, "row")
        for key in ("te_pa_aw_cn_unpaid_value", "te_pa_aw_cn_pay_none"):
            budget.fits(key, 92, "row")
        budget.fits("te_pa_aw_cn_pay_value", 92, "row", "999,999")
        budget.fits("te_pa_aw_status_no_basis", 150, "row")
        # the basis line: the name 300 and the mark 156, with 8 between
        self.assertIn("maximumsize = { 300 22 }", self.row)
        self.assertIn("maximumsize = { 156 22 }", self.row)
        self.assertEqual(300 + 8 + 156, 464)
        for word in BASES.values():
            with self.subTest(basis=word):
                text = budget.shown("te_pa_aw_cn_basis").replace("99", budget.shown(f"te_pa_basis_{word}"))
                self.assertLessEqual(len(text) * UNITS["row"] * 1.1, 300, text)
        budget.fits("te_pa_aw_cn_sf", 156, "row")


# --- The roster's two views (the owner, 2026-11-29) ---------------------------------------------------------------

# The expanded row's types: the row, its currency cell, its chips' lines and a chip.
EXPANDED = ("te_pa_firm_row_expanded", "te_pa_rx_currency", "te_pa_rx_chips", "te_pa_rx_chip")
VIEW_KEY = "te_pa_roster_view"
# Each holding's compact chip and the expanded chip in its place: the strength the row copies, as the state knows it.
CHIP_FIELDS = {"cartel": "te_pa_r_cartel", "reg": "te_pa_r_reg", "press": "te_pa_r_press", "town": "te_pa_r_town",
               "lab": "te_pa_r_lab", "found": "te_pa_r_found", "concession": "te_pa_r_cn_n"}
# The late-era holdings: one compact chip for all of them (visible while any is held, its hover listing each), and no
# expanded chip, since the expanded row's three lines are full (their cards on the firm's page show them).
LATE_CHIP_FIELDS = {"lch": "te_pa_r_lch", "sec": "te_pa_r_sec", "lob": "te_pa_r_lob", "dat": "te_pa_r_dat",
                    "off": "te_pa_r_off"}
# The expanded chips' three lines, each grouped so its widest chips fit the 472 inside the row.
CHIP_LINES = (("cartel", "press", "concession"), ("reg", "town"), ("lab", "found"))
ROW_H = 210


def _instances(body, type_name):
    """The body of each instance of a type in a block, in order."""
    return [_block_from(body, m.end() - 1) for m in re.finditer(rf"\b{type_name} = \{{", body)]


def _head(block):
    """A block's own properties: its text up to its first child block (a vector's braces are on its line)."""
    m = re.search(r'(?:\b\w+ = |blockoverride "\w+" )\{[ \t]*\n', block[1:])
    return block[:m.start() + 1] if m else block


def _names_of(custom):
    """The names a generated customizable localization prints (te_pa_gen_custom_loc.txt), splices resolved."""
    loc = _all_loc()
    text = _read(os.path.join(REPO, "common", "customizable_localization", "te_pa_gen_custom_loc.txt"))
    block = _txt_block(text, custom)
    out = []
    for key in re.findall(r"localization_key = (\w+)", block):
        out.append(re.sub(r"\$(\w+)\$", lambda m: loc.get(m.group(1), m.group(0)), loc[key]))
    return out


def _code(text):
    """GUI markup without its comments, keeping a `#` inside a string (a raw_text's "#R ...#!")."""
    out = []
    for line in text.split("\n"):
        quoted = False
        for i, ch in enumerate(line):
            if ch == '"':
                quoted = not quoted
            elif ch == "#" and not quoted:
                line = line[:i]
                break
        out.append(line)
    return "\n".join(out)


class RosterViewTest(unittest.TestCase):
    """The roster in two views (the owner, 2026-11-29: "a compressed view (same as current) and an expanded view
    (larger height per actor, allowing for larger views of the 3 bars and the holdings)"): two buttons at the right of
    the Firms heading set the client-side key te_pa_roster_view, and each view's list is built only while it is the
    one chosen. The compact row is the one-line row RowTest holds."""

    @classmethod
    def setUpClass(cls):
        cls.raw = _code(pa_gui())
        cls.gui = _no_comments(pa_gui())
        cls.loc = _all_loc()
        cls.roster = _type_body(cls.gui, "te_pa_roster_panel")
        cls.row = _type_body(cls.raw, "te_pa_firm_row_expanded")
        cls.bodies = "\n".join(_type_body(cls.raw, t) for t in EXPANDED)

    def test_the_heading_has_the_two_buttons(self):
        self.assertIn("te_pa_roster_heading = {}", self.roster)
        self.assertNotIn("te_pa_heading = {", self.roster)
        head = _type_body(self.gui, "te_pa_roster_heading")
        self.assertIn('text = "te_pa_roster_header"', head)
        self.assertIn('text = "te_pa_roster_count"', head)
        buttons = _instances(head, "te_pa_view_button")
        self.assertEqual(len(buttons), 2)
        compact, expanded = buttons
        # each sets the key; the one in force is drawn pressed (the GUI pass of 2026-12-18: greyed, it read as
        # unavailable), and neither is disabled
        self.assertIn(f"onclick = \"[GetVariableSystem.Set( '{VIEW_KEY}', 'compact' )]\"", compact)
        self.assertIn(f"down = \"[Not( GetVariableSystem.HasValue( '{VIEW_KEY}', 'expanded' ) )]\"", compact)
        self.assertIn(f"onclick = \"[GetVariableSystem.Set( '{VIEW_KEY}', 'expanded' )]\"", expanded)
        self.assertIn(f"down = \"[GetVariableSystem.HasValue( '{VIEW_KEY}', 'expanded' )]\"", expanded)
        self.assertNotIn("enabled =", compact + expanded)
        for button, view in ((compact, "compact"), (expanded, "expanded")):
            with self.subTest(view=view):
                self.assertIn(f'text = "te_pa_roster_view_{view}"', button)
                self.assertIn(f'tooltip = "te_pa_roster_view_{view}_tt"', button)
                self.assertEqual(self.loc[f"te_pa_roster_view_{view}"], view.capitalize())
                self.assertIn(f"$te_pa_roster_view_{view}$", self.loc[f"te_pa_roster_view_{view}_tt"])
        # a view's button opens nothing and runs no scripted GUI: another country's tab shows it too
        self.assertNotIn("ScriptedGui", head)
        self.assertNotIn("te_own_country_only", head)

    def test_each_list_is_gated_at_the_list(self):
        """The compact list while the key is unset or compact, the expanded while it is expanded, each gated on the
        container that holds its datamodel, so the view not chosen builds no row; neither row reads the key."""
        lists = [_block_from(self.roster, m.end() - 1) for m in re.finditer(r"\bflowcontainer = \{", self.roster)]
        compact = [b for b in lists if "te_pa_firm_row = {" in b and VIEW_KEY in _head(b)]
        expanded = [b for b in lists if "te_pa_firm_row_expanded = {" in b and VIEW_KEY in _head(b)]
        self.assertEqual(len(compact), 1)
        self.assertEqual(len(expanded), 1)
        self.assertIn(f"visible = \"[And( Not( GetVariableSystem.HasValue( '{VIEW_KEY}', 'expanded' ) ), "
                      f"Not( GetVariableSystem.Exists('te_pa_roster_closed') ) )]\"", _head(compact[0]))
        self.assertIn(f"visible = \"[And( GetVariableSystem.HasValue( '{VIEW_KEY}', 'expanded' ), "
                      f"Not( GetVariableSystem.Exists('te_pa_roster_closed') ) )]\"", _head(expanded[0]))
        # the owner, 2026-12-13: each view shows the five largest, the rest under Show All (N)
        for view in (compact[0], expanded[0]):
            self.assertIn("datamodel = \"[DataModelFirst( Country.MakeScope.GetList('te_pa_rows'), '(int32)5' )]\"",
                          view)
            self.assertIn("datamodel = \"[DataModelSkipFirst( Country.MakeScope.GetList('te_pa_rows'), '(int32)5' )]\"",
                          view)
            self.assertIn("visible = \"[And( GetVariableSystem.Exists('te_pa_all_open'), GreaterThanOrEqualTo_int32( "
                          "GetDataModelSize( Country.MakeScope.GetList('te_pa_rows') ), '(int32)6' ) )]\"", view)
            self.assertNotIn("datamodel = \"[Country.MakeScope.GetList('te_pa_rows')]\"", view)
        self.assertIn("onclick = \"[GetVariableSystem.Toggle('te_pa_all_open')]\"", self.roster)
        self.assertIn("visible = \"[And( GreaterThan_int32( GetDataModelSize( Country.MakeScope.GetList('te_pa_rows') ), "
                      "'(int32)5' ), Not( GetVariableSystem.Exists('te_pa_roster_closed') ) )]\"", self.roster)
        self.assertIn("'te_pa_roster_show_all'", self.roster)
        self.assertIn("te_pa_tab_firms", self.loc["te_pa_roster_show_all"])
        self.assertNotIn("te_pa_firm_row = {", expanded[0])
        self.assertNotIn("te_pa_firm_row_expanded", compact[0])
        for name in ("te_pa_firm_row",) + EXPANDED:
            with self.subTest(type=name):
                self.assertNotIn(VIEW_KEY, _type_body(self.gui, name))

    def test_the_expanded_list_is_a_fixed_grid(self):
        """A fixedgridbox of fixed rows, as vanilla's long lists are: the rows scrolled out of view are skipped
        (gotcha #54), and the list's values are worked out ten times a second at most."""
        at = self.roster.index("te_pa_firm_row_expanded = {")
        grid_at = self.roster.rindex("fixedgridbox = {", 0, at)
        grid = _block_from(self.roster, self.roster.index("{", grid_at))
        self.assertIn("te_pa_firm_row_expanded = {", grid)
        self.assertIn("datamodel = \"[DataModelFirst( Country.MakeScope.GetList('te_pa_rows'), '(int32)5' )]\"", grid)
        self.assertIn("max_update_rate = 10", grid)
        self.assertIn("addcolumn = 480", grid)
        self.assertIn(f"addrow = {ROW_H + 6}", grid)
        self.assertRegex(grid, r"te_pa_firm_row_expanded = \{\s*datacontext = \"\[Scope\.GetScriptContainer\]\"")
        self.assertIn(f"size = {{ 480 {ROW_H} }}", self.row[:200])

    def test_the_expanded_row_reads_only_what_the_sync_writes(self):
        """Every te_pa_r_ field the expanded row reads, in its markup and in the loc it shows, is one te_pa_row_sync
        writes on the row; every value it reads is the row's (the window's and the tab's readers)."""
        sync = _txt_block(_read(CORE_EFFECTS), "te_pa_row_sync")
        written = set(re.findall(r"\bTO = (te_pa_r_\w+)", sync)) | set(re.findall(r"name = (te_pa_r_\w+)", sync))
        # the privileges spec: the sync's te_pa_gen_pv_row_copy writes the grants card's fields and Favor's resting level
        self.assertIn("te_pa_gen_pv_row_copy = yes", sync)
        pv_copy = _txt_block(_read("common/scripted_effects/te_pa_gen_effects.txt"), "te_pa_gen_pv_row_copy")
        written |= set(re.findall(r"name = (te_pa_r_\w+)", pv_copy))
        text = self.bodies + "\n" + _loc_closure(self.loc, _keys_shown(self.bodies))
        read = set(re.findall(r"\b(te_pa_r_\w+)", text))
        for name in ("te_pa_r_funds", "te_pa_r_conn", "te_pa_r_stand", "te_pa_r_stand_anchor", "te_pa_r_cartel_ceil",
                     "te_pa_r_cartel_st", "te_pa_r_cn_n", "te_pa_r_ladder_bold"):
            self.assertIn(name, read)      # guard the parse
        for name in sorted(read):
            with self.subTest(field=name):
                self.assertIn(name, written)
        values = _read(WINDOW_VALUES) + _read(CORE_VALUES)
        for name in sorted(set(re.findall(r"ScriptValue\('(\w+)'\)", self.bodies))):
            with self.subTest(value=name):
                self.assertRegex(values, rf"(?m)^{name} = ")
                self.assertTrue(name.startswith(("te_pa_page_", "te_pa_row_")), name)

    def test_it_keeps_every_hover_of_the_compact_row(self):
        for hover in ("FancyTooltip_Company = {}", 'tooltip = "te_pa_row_goal_kw_tt"', 'tooltip = "te_pa_row_petition_tt"',
                      'tooltip = "te_pa_row_bar_funds_tt"', 'tooltip = "te_pa_row_bar_conn_tt"',
                      'tooltip = "te_pa_row_bar_stand_tt"', "te_pa_firm_open_button = {"):
            with self.subTest(hover=hover):
                self.assertIn(hover, self.bodies)
        # the petition mark read live, and the arrow under the own-country guard, as the compact row's
        self.assertIn("ObjectsEqual( Country.MakeScope.Var('te_pa_move_firm').GetCompany.Self, "
                      "ScriptContainer.MakeScope.Var('te_pa_r_firm').GetCompany.Self )", self.row)
        arrow_at = self.row.index("te_pa_firm_open_button = {")
        self.assertIn("using = te_own_country_only", self.row[self.row.rindex("widget = {", 0, arrow_at):arrow_at])
        self.assertIn("OpenCompanyPanel( Company.Self )", self.row)
        # the name whole on its hover, as the window's list gives it
        self.assertIn('tooltip = "te_pa_aw_switch_tt"', self.row)

    def test_every_chip_has_its_compact_chips_hover(self):
        """A chip in place of each compact chip: shown on the same test (the strength the row copies, 0 while the
        state doesn't know of it), with the same hover; no chip the compact row doesn't have."""
        compact = _type_body(self.gui, "te_pa_holding_chips")
        chips = _instances(_type_body(self.gui, "te_pa_rx_chips"), "te_pa_rx_chip")
        self.assertEqual(len(chips), len(CHIP_FIELDS))
        self.assertEqual(len(_instances(compact, "te_pa_holding_chip")), len(CHIP_FIELDS) + 1)
        late = [c for c in _instances(compact, "te_pa_holding_chip") if 'tooltip = "te_pa_chip_late_tt"' in c]
        self.assertEqual(len(late), 1)
        hover = _all_loc()["te_pa_chip_late_tt"]
        for h, field in LATE_CHIP_FIELDS.items():
            with self.subTest(holding=h):
                self.assertIn(f"GetVariableValue('{field}')", _head(late[0]))
                self.assertIn(f"'te_pa_chip_late_{h}'", hover)
        for h, field in CHIP_FIELDS.items():
            shown = f"visible = \"[GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('{field}'), '(CFixedPoint)0' )]\""
            hover = f'tooltip = "te_pa_chip_{h}_tt"'
            with self.subTest(holding=h):
                ours = [c for c in chips if hover in c]
                self.assertEqual(len(ours), 1)
                self.assertIn(shown, _head(ours[0]))
                theirs = [c for c in _instances(compact, "te_pa_holding_chip") if hover in c]
                self.assertIn(shown, theirs[0])
        # each line in its order, shown while one of its chips is
        lines = _type_body(self.gui, "te_pa_rx_chips")
        self.assertEqual(lines.count('visible = "[Or( GreaterThan_CFixedPoint('), len(CHIP_LINES))
        order = [re.search(r'tooltip = "te_pa_chip_(\w+)_tt"', c).group(1) for c in chips]
        self.assertEqual(tuple(order), tuple(h for line in CHIP_LINES for h in line))

    def test_a_chips_figure_is_its_strength_over_its_ceiling(self):
        """Strength over ceiling ("91/85"), red while the holding stands above its ceiling or went unpaid last quarter
        (te_pa_r_<h>_st, as a card's status); the strength alone while no ceiling is read (a firm before its first
        quarter on this build); the concessions their count."""
        chips = _instances(_type_body(self.raw, "te_pa_rx_chips"), "te_pa_rx_chip")
        for h in ("cartel", "reg", "press", "town", "lab", "found"):
            chip = next(c for c in chips if f'tooltip = "te_pa_chip_{h}_tt"' in c)
            st = f"ScriptContainer.GetVariableValue('te_pa_r_{h}_st')"
            ceil = f"ScriptContainer.GetVariableValue('te_pa_r_{h}_ceil')"
            strength = f"[ScriptContainer.GetVariableValue('te_pa_r_{h}')|0]"
            with self.subTest(holding=h):
                self.assertIn(f'text = "te_pa_holding_{h}"', chip)
                boxes = _instances(chip, "textbox")
                alarm = [b for b in boxes if f"GreaterThan_CFixedPoint( {st}, '(CFixedPoint)0' )" in _head(b)
                         and "And(" not in _head(b)]
                self.assertEqual(len(alarm), 1)
                self.assertIn(f'raw_text = "#R {strength}/[{ceil}|0]#!"', alarm[0])
                plain = [b for b in boxes if f"EqualTo_CFixedPoint( {st}, '(CFixedPoint)0' )" in _head(b)]
                self.assertEqual(len(plain), 2)
                self.assertIn(f'raw_text = "#v {strength}/[{ceil}|0]#!"', plain[0])
                self.assertIn(f"GreaterThan_CFixedPoint( {ceil}, '(CFixedPoint)0' )", _head(plain[0]))
                self.assertIn(f'raw_text = "#v {strength}#!"', plain[1])
                self.assertIn(f"Not( GreaterThan_CFixedPoint( {ceil}, '(CFixedPoint)0' ) )", _head(plain[1]))
        cn = next(c for c in chips if 'tooltip = "te_pa_chip_concession_tt"' in c)
        self.assertIn('text = "te_pa_aw_holding_cn"', cn)
        self.assertIn("raw_text = \"#v [ScriptContainer.GetVariableValue('te_pa_r_cn_n')|0]#!\"", cn)
        # a firm with none prints nothing there (the owner's brief of 2026-12-12: no filler)
        self.assertNotIn("te_pa_rx_no_holdings", self.row)
        self.assertNotIn("te_pa_rx_no_holdings", self.loc)

    def test_the_currencies_and_the_figures(self):
        """The three currencies, each its label and figure (the owner's brief of 2026-12-12: "Funds absolute,
        Connections and Standing slim"): Funds the money itself with no bar, Connections and Standing each over a slim
        bar of 0 to 100; Standing also where it drifts to while that is read and a point or more away. The headline
        strip: Market Power and Boldness, or "Not read yet" before the firm's first turn on this build, as the page
        says over Market Power's parts, then Grievance through the page's loc line, which tests 0 alone."""
        cells = _instances(self.row, "te_pa_rx_currency")
        self.assertEqual(len(cells), 3)
        for cell, label in zip(cells, ("funds", "conn", "stand")):
            with self.subTest(currency=label):
                # the label is its concept's link (TermLinkTest)
                self.assertIn(f'text = "te_pa_link_{label}"', cell)
        self.assertIn('blockoverride "cur_bar" {}', cells[0])
        self.assertNotIn("value =", cells[0])
        for cell, field in zip(cells[1:], ("te_pa_r_conn", "te_pa_r_stand")):
            with self.subTest(bar=field):
                self.assertIn(f"value = \"[FixedPointToFloat( ScriptContainer.GetVariableValue('{field}') )]\"", cell)
                self.assertIn("max = 100", cell)
        self.assertIn("'te_pa_rx_funds', 'te_pa_rx_funds_small'", cells[0])
        self.assertIn("ScriptValue('te_pa_page_stand_drifts')", cells[2])
        self.assertIn("'te_pa_rx_stand_drift', 'te_pa_rx_stand'", cells[2])
        self.assertIn("|K]", self.loc["te_pa_rx_funds"])
        self.assertIn("te_pa_r_stand_anchor", self.loc["te_pa_rx_stand_drift"])
        drifts = _no_comments(_txt_block(_read(WINDOW_VALUES), "te_pa_page_stand_drifts"))
        for line in ("has_variable = te_pa_r_stand_anchor", "var:te_pa_r_stand_anchor > 0",
                     "te_pa_page_stand_gap >= 1", "te_pa_page_stand_gap <= -1"):
            self.assertIn(line, drifts)
        cur = _type_body(self.gui, "te_pa_rx_currency")
        # the bar 6 thick under its 22 of label, 2 between
        self.assertIn("size = { 150 30 }", cur)
        self.assertIn("position = { 0 24 }\n\t\t\t\tsize = { 150 6 }", cur)
        self.assertIn('block "cur_bar" {', cur)
        self.assertEqual(22 + 2 + 6, 30)
        # Market Power and Boldness, read; else Not read yet
        read = "GreaterThan_CFixedPoint( ScriptContainer.MakeScope.ScriptValue('te_pa_page_power_read'), '(CFixedPoint)0' )"
        self.assertIn(f'visible = "[{read}]"', self.row)
        self.assertIn(f'visible = "[Not( {read} )]"', self.row)
        self.assertIn('text = "te_pa_aw_not_read"', self.row)
        for label, hover in (("te_pa_link_power", "te_pa_det_share_tt"), ("te_pa_link_bold", "te_pa_det_bold_tt"),
                             ("te_pa_link_griev", "te_pa_det_griev_tt")):
            self.assertIn(f'text = "{label}"', self.row)
            self.assertIn(f'tooltip = "{hover}"', self.row)
        self.assertIn("ScriptValue('te_pa_row_power_points')|0]", self.row)
        self.assertIn("GetVariableValue('te_pa_r_ladder_bold')|0]", self.row)
        self.assertIn('text = "te_pa_rx_griev"', self.row)
        self.assertIn("'te_pa_det_griev_none', 'te_pa_det_griev_n'", self.loc["te_pa_rx_griev"])

    def test_the_goal_and_its_reading(self):
        """The intent on two lines: the goal's concept link and the reading behind it (the reason's keyword, a concept
        link, and its sentence), the compact goal cell's hover (te_pa_row_goal_kw_tt) on the cell and no hover on the
        words' textboxes; the goal alone while it holds none, so an idle firm prints no filler."""
        intent = self.loc["te_pa_rx_intent"]
        self.assertIn("[ScriptContainer.GetCustom('te_pa_row_goal_short')]", intent)
        self.assertIn("[ScriptContainer.GetCustom('te_pa_row_goal_why')]", intent)
        at = self.row.index('text = "te_pa_rx_intent"')
        cell = _block_from(self.row, self.row.index("{", self.row.rindex("widget = {", 0, at)))
        self.assertIn('tooltip = "te_pa_row_goal_kw_tt"', _head(cell))
        boxes = _instances(cell, "textbox")
        self.assertEqual(len(boxes), 2)
        for box in boxes:
            self.assertNotIn("tooltip", box)
        goal = "GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_goal'), '(CFixedPoint)0' )"
        self.assertIn(f'visible = "[{goal}]"', boxes[0])
        self.assertIn(f'visible = "[Not( {goal} )]"', boxes[1])
        self.assertIn("text = \"[ScriptContainer.GetCustom('te_pa_row_goal_short')]\"", boxes[1])

    def test_the_width_budget(self):
        """Every cell fits its longest text in the 480 of both layouts (the window's column and the full screen's
        are 520 with 480 inside), and each line of cells sums to the 472 inside the row's margins."""
        from test_private_actors_tab import UNITS, _Budget
        budget = type("B", (_Budget, unittest.TestCase), {"runTest": lambda self: None})()
        budget.setUpClass()
        per = UNITS["row"] * 1.1
        row = self.row
        # the head: the icon 36 at 4, the name 270 at 46, the posture's icon 16 at 320, Favor 86 at 340, the mark 18
        # at 430, the arrow 24 at 452 (the owner's brief of 2026-12-12: icon, name, posture, Favor, arrow)
        for x, w in ((4, 36), (46, 270), (340, 86), (430, 18), (452, 24)):
            self.assertRegex(row, rf"position = \{{ {x} [45] \}}\s*size = \{{ {w} ")
        self.assertIn("position = { 320 4 }", row)
        self.assertIn("size = { 16 26 }", _type_body(self.gui, "te_pa_rx_posture"))
        self.assertLessEqual(46 + 270, 320)
        self.assertLessEqual(320 + 16, 340)
        self.assertLessEqual(340 + 86, 430)
        self.assertLessEqual(len("Favor 100") * per, 86)
        self.assertLessEqual(452 + 24, 476)
        # the headline strip at 46, 32: Market Power 142, Boldness 142, Grievance 130, 8 between; Not read yet 292
        self.assertIn("position = { 46 32 }", row)
        self.assertIn("size = { 142 22 }", _type_body(self.gui, "te_pa_rx_headline"))
        self.assertIn("size = { 130 22 }", row)
        self.assertIn("size = { 292 22 }", row)
        self.assertEqual(142 + 8 + 142, 292)
        self.assertLessEqual(46 + 142 + 8 + 142 + 8 + 130, 476)
        head = _type_body(self.gui, "te_pa_rx_headline")
        self.assertIn("max_width = 114", head)
        self.assertIn("max_width = 40", head)
        for label in ("power", "bold", "griev"):
            budget.fits(f"te_pa_link_{label}", 114, "row")
        # each label beside its figure: "Market Power 100", "Boldness 100", "Grievance 12.5"
        for label, figure, w in (("Market Power", "100", 142), ("Boldness", "100", 142), ("Grievance", "12.5", 130)):
            self.assertLessEqual((len(label) + len(figure)) * per, w)
        self.assertLessEqual(len("None") * per, 40)       # Grievance's figure at 0
        self.assertLessEqual(4 * per, 40)                 # a figure to 100.0
        budget.fits("te_pa_aw_not_read", 292, "row")
        # the name: one line of 270, at 17 down to 12 before it elides; most names fit at 17 (and every one at 12),
        # and the whole name is on its hover
        self.assertIn("fontsize_min = 12", row)
        self.assertLessEqual(len("United Eastern Thrace Paper Producers") * per * 12 / 17, 270)
        # the reading: two lines of 472 for every reason, with any good the game names and any law of 30 letters or
        # fewer; the few longer laws (the two labor ministries, two banking laws, the guilds) may take a third line
        # on a law reason, which elides, the whole reading on the cell's hover
        per_line = 472 / per
        goods = _names_of("te_pa_row_reason_good")
        laws = _names_of("te_pa_row_reason_law")
        self.assertGreater(len(goods), 50)
        self.assertGreater(len(laws), 40)
        self.assertLessEqual(len([law for law in laws if len(law) > 30]), 5)
        for code in sorted(reason_codes()):
            kw = next(name for key, (name, codes) in KEYWORDS.items() if code in codes)
            raw = self.loc[f"te_pa_reason_{code}"]
            names = goods if "reason_good" in raw else [law for law in laws if len(law) <= 30] if "reason_law" in raw \
                else [""]
            for name in names:
                text = raw.replace("[ScriptContainer.GetCustom('te_pa_row_reason_good')]", name)
                text = text.replace("[ScriptContainer.GetCustom('te_pa_row_reason_law')]", name)
                text = re.sub(r"\[[^\[\]]*\]", "100%", text)
                lines = _wrap(f"{kw}: {text}.", per_line)
                if len(lines) > 2:
                    with self.subTest(code=code, name=name):
                        self.fail(lines)
        self.assertIn("maximumsize = { 472 44 }", row)
        reading = _block_from(row, row.index("{", row.rindex("textbox = {", 0, row.index("te_pa_rx_intent"))))
        self.assertIn("elide = right", reading)
        self.assertIn("ScriptContainer.GetCustom('te_pa_row_goal_why')", self.loc["te_pa_row_goal_kw_tt"])
        # the currencies: three cells of 150 with 8 between; each label and figure side by side within its cell
        self.assertLessEqual(3 * 150 + 2 * 8, 472)
        for x in (0, 158, 316):
            self.assertIn(f"position = {{ {x} 0 }}", row)
        cur = _type_body(self.gui, "te_pa_rx_currency")
        self.assertIn("max_width = 104", cur)
        self.assertIn("max_width = 76", cur)
        for label in ("funds", "conn", "stand"):
            budget.fits(f"te_pa_link_{label}", 104, "row")
        budget.fits("te_pa_rx_funds", 76, "row", "999.9M")
        budget.fits("te_pa_rx_funds_small", 76, "row", "999")
        budget.fits("te_pa_rx_conn", 76, "row", "100")
        # the drift shows only a point or more away, so its two figures never both print 100: "100 → 99" at most
        self.assertLessEqual(len("100 → 99") * per, 76)
        for label, figure in (("Funds", "£999.9M"), ("Connections", "100"), ("Standing", "100 → 99")):
            with self.subTest(cell=label):
                self.assertLessEqual((len(label) + len(figure)) * per, 150)
        # the holdings: three lines of chips in the 472, each chip its icon 20, 3, its name, 3, its figure
        chips_type = _type_body(self.gui, "te_pa_rx_chip")
        self.assertIn("size = { 20 20 }", chips_type)
        self.assertIn("spacing = 3", chips_type)
        self.assertIn("max_width = 170", chips_type)
        figure = _block_from(self.gui, self.gui.index("{", self.gui.index("template te_pa_rx_chip_figure")))
        self.assertIn("max_width = 66", figure)
        self.assertGreaterEqual(_type_body(self.raw, "te_pa_rx_chips").count("using = te_pa_rx_chip_figure"), 19)
        self.assertLessEqual(len("100/100") * per, 66)
        lines = _type_body(self.gui, "te_pa_rx_chips")
        self.assertIn("spacing = 8", lines)
        names = {h: budget.shown(f"te_pa_holding_{h}") for h in ("cartel", "reg", "press", "town", "lab", "found")}
        names["concession"] = budget.shown("te_pa_aw_holding_cn")
        figures = {h: "100/100" for h in names}
        figures["concession"] = "165"
        for line in CHIP_LINES:
            need = sum(20 + 3 + len(names[h]) * per + 3 + len(figures[h]) * per for h in line) + 8 * (len(line) - 1)
            with self.subTest(line=line):
                self.assertLessEqual(need, 472, f"{line}: {need:.0f}")
        for h, name in names.items():
            with self.subTest(name=name):
                self.assertLessEqual(len(name) * per, 170)
        # the lines: three of 22 with 2 between in the region of 70, from 138 to the row's 2 under them
        self.assertIn("position = { 4 138 }\n\t\t\tsize = { 472 70 }", row)
        self.assertEqual(138 + 3 * 22 + 2 * 2 + 2, ROW_H)
        # the card's five parts: the head (26), the headline strip (22), the intent (44), the resources (30), the
        # holdings (70)
        self.assertIn("position = { 4 58 }\n\t\t\tsize = { 472 44 }", row)
        self.assertIn("position = { 4 104 }\n\t\t\tsize = { 472 30 }", row)
        self.assertEqual(4 + 26 + 2 + 22 + 4 + 44 + 2 + 30 + 4 + 70 + 2, ROW_H)
        # the heading: "Firms" at the left, the count in its slot of 92 at 204, the buttons 88 + 4 + 88 at 300
        head = _type_body(self.gui, "te_pa_roster_heading")
        self.assertIn("position = { 204 0 }", head)
        self.assertIn("size = { 92 30 }", head)
        self.assertIn("position = { 300 3 }", head)
        self.assertEqual(300 + 88 + 4 + 88, 480)
        button = _type_body(self.gui, "te_pa_view_button")
        self.assertIn("size = { 88 24 }", button)
        self.assertIn("max_width = 80", button)
        for view in ("compact", "expanded"):
            budget.fits(f"te_pa_roster_view_{view}", 80, "row")
        budget.fits("te_pa_roster_header", 200, "heading")
        budget.fits("te_pa_roster_count", 92, "row")

    def test_the_new_texts_are_plain_and_neutral(self):
        """Another country's tab shows the same rows: no "we", "our" or "us", no em dash, and each hover under the
        long-tooltip audit's 500."""
        keys = ["te_pa_roster_view_compact", "te_pa_roster_view_expanded", "te_pa_roster_view_compact_tt",
                "te_pa_roster_view_expanded_tt", "te_pa_rx_l_funds", "te_pa_rx_l_conn", "te_pa_rx_l_stand",
                "te_pa_link_funds", "te_pa_link_conn", "te_pa_link_stand", "te_pa_link_power", "te_pa_link_bold",
                "te_pa_rx_funds", "te_pa_rx_funds_small", "te_pa_rx_conn", "te_pa_rx_stand", "te_pa_rx_stand_drift",
                "te_pa_rx_no_holdings"]
        for key in keys:
            with self.subTest(key=key):
                text = _loc_closure(self.loc, {key})
                self.assertNotRegex(text, r"(?i)\b(we|our|us)\b")
                self.assertNotIn("—", text)
                self.assertLess(len(text), 500)


LIBRARY = os.path.join(REPO, "gui", "te_widget_library.gui")


def _blocks(text, opener):
    """Every block opened by `opener` (e.g. 'scrollarea = {'), braces included, in order."""
    out, at = [], 0
    while (i := text.find(opener, at)) >= 0:
        out.append(_block_from(text, i + len(opener) - 1))
        at = i + len(opener)
    return out


class ScrollBoxTest(unittest.TestCase):
    """pa7, the owner's item 1 of 2026-12-02: "it'd be nice to have the firms list on the left on a different scrollbox
    than the main section. If I scroll down so see the Favors area of a firm with a lot of holdings, the top firms in
    the list can scroll off the view." The window's list and its page each scroll by themselves."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _no_comments(pa_gui())
        cls.body = _type_body(cls.gui, "te_pa_actor_popup_body")
        cls.boxes = _blocks(cls.body, "scrollarea = {")

    def test_the_shell_lets_a_popup_replace_its_scrollarea(self):
        """te_ui_popup's one scrollarea sits in a block of its own, popup_scroll, holding popup_list as before, so every
        other popup scrolls as it did and this one puts two scrollareas in its place."""
        shell = _type_body(_no_comments(_read(LIBRARY)), "te_ui_popup")
        self.assertEqual(shell.count('block "popup_scroll"'), 1)
        scroll = _block_from(shell, shell.index("{", shell.index('block "popup_scroll"')))
        self.assertEqual(scroll.count("scrollarea = {"), 1)
        self.assertIn('block "popup_list"', scroll)
        self.assertNotIn('block "popup_footer"', scroll)

    def test_the_window_puts_two_scroll_boxes_in_its_place(self):
        popup = _type_body(self.gui, "te_pa_actor_popup")
        self.assertIn('blockoverride "popup_scroll"', popup)
        self.assertNotIn('blockoverride "popup_list"', popup)
        self.assertRegex(self.body, r"^\s*layoutpolicy_horizontal = expanding\s*layoutpolicy_vertical = expanding")
        self.assertEqual(len(self.boxes), 2)
        for box in self.boxes:
            with self.subTest(box=box[:60]):
                self.assertIn("layoutpolicy_vertical = expanding", box)
                self.assertIn("scrollbarpolicy_horizontal = always_off", box)
                self.assertIn("scrollbaralign_vertical = right", box)
                self.assertRegex(box, r"scrollbar_vertical = \{\s*using = vertical_scrollbar\s*\}")
                self.assertIn("scrollwidget = {", box)
        lst, page = self.boxes
        # the list a fixed 240, the page the rest
        self.assertIn("size = { 240 -1 }", lst)
        self.assertIn("layoutpolicy_horizontal = fixed", lst)
        self.assertIn("layoutpolicy_horizontal = expanding", page)

    def test_the_list_scrolls_apart_from_the_page(self):
        lst, page = self.boxes
        # the container actors' list (Phase 1's container host) with the others
        for needle in ("te_pa_ma_actor_list = {}", "te_pa_ca_actor_list = {}", 'text = "te_pa_roster_header"',
                       "te_pa_actor_switch_row = {"):
            with self.subTest(needle=needle):
                self.assertIn(needle, lst)
                self.assertNotIn(needle, page)
        # the rows' datamodel feeds both: the list's buttons and, under the focus test, the pages
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_pa_rows')]\"", lst)
        for needle in ("te_pa_actor_page = {}", "te_pa_ma_page = {}", "te_pa_ca_page = {}", "te_pa_aw_pick",
                       "te_pa_aw_foreign"):
            with self.subTest(needle=needle):
                self.assertIn(needle, page)
                self.assertNotIn(needle, lst)
        self.assertEqual(page.count("te_pa_actor_page = {}"), 2)        # our own and the foreign one

    def test_the_gate_and_the_off_line(self):
        """The tab's gate and the player as Country stay on the parent of the body, and the rule off shows its one line
        in the window's room, not in a scroll box of its own."""
        popup = _type_body(self.gui, "te_pa_actor_popup")
        scroll = _block_from(popup, popup.index("{", popup.index('blockoverride "popup_scroll"')))
        gate = "GetScriptedGui('te_window_private_actors_tab_sgui').IsShown( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"
        on = _block_from(scroll, scroll.index("hbox = {") + len("hbox = {") - 1)
        self.assertIn(f'visible = "[{gate}]"', on)
        self.assertIn('datacontext = "[GetPlayer]"', on)
        self.assertIn("te_pa_actor_popup_body = {}", on)
        off = _block_from(scroll, scroll.index("vbox = {") + len("vbox = {") - 1)
        self.assertIn(f'visible = "[Not( {gate} )]"', off)
        self.assertIn('text = "te_pa_aw_off"', off)


SUMMARY_LINES = (
    # (what, its text key, its hover key): the owner's five, in the owner's order (2026-12-02: "1. Favors 2. (known)
    # Cartel strength ... 3. Market power 4. Boldness 5. Grievance"), less Favor since the polish brief of 2026-12-12
    # ("Remove Favor from the top summary/header"; its home is the currencies)
    ("cartel", "te_pa_sum_cartel", "te_pa_sum_cartel_tt"),
    ("power", "te_pa_sum_power", "te_pa_det_share_tt"),
    ("bold", "te_pa_sum_bold", "te_pa_det_bold_tt"),
    ("griev", "te_pa_det_griev", "te_pa_det_griev_tt"),
)


class SummaryTest(unittest.TestCase):
    """pa7, the owner's item 2 of 2026-12-02: "It'd be nice to add a few of the most critical pieces of info for forms
    to the top summary, so they can be viewed without scrolling ... (fulle breakdown, details, actions, etc. stay where
    they are): 1. Favors 2. (known) Cartel strength - impacts the throughput of their buildings, probably the most
    important bonus companies provide 3. Market power 4. Boldness 5. Grievance"."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _no_comments(pa_gui())
        cls.loc = _all_loc()
        cls.summary = _type_body(cls.gui, "te_pa_page_summary")

    def test_it_heads_the_page(self):
        """In the page's head, after who the firm is, its posture and its goal, before the Watch line, so it reads
        without scrolling whatever the Watch line holds; the sections stay as they were."""
        head = _type_body(self.gui, "te_pa_page_header")
        self.assertEqual(head.count("te_pa_page_summary = {}"), 1)
        at = head.index("te_pa_page_summary = {}")
        self.assertLess(head.index("te_pa_aw_goal"), at)
        self.assertLess(at, head.index("te_pa_watch_head"))
        page = _type_body(self.gui, "te_pa_actor_page")
        self.assertLess(page.index("te_pa_page_header = {}"), page.index("te_pa_page_currencies = {}"))
        # the sections keep their own figures and hovers
        for key in ("te_pa_row_fv_tt", "te_pa_det_share_tt", "te_pa_det_bold_tt", "te_pa_det_griev_tt"):
            self.assertGreaterEqual(self.gui.count(f'"{key}"'), 2, key)

    def test_the_lines_in_the_owners_order(self):
        at = [self.summary.index(text) for _, text, _ in SUMMARY_LINES]
        self.assertEqual(at, sorted(at))
        for what, text, tip in SUMMARY_LINES:
            with self.subTest(line=what):
                self.assertIn(text, self.loc)
                self.assertIn(tip, self.loc)
                self.assertIn(tip, self.summary)

    def test_each_hover_is_its_sections(self):
        """The cartel's hover is its card's name hover with a pointer to the card; Market Power's, Boldness's and
        Grievance's are their sections' own. Favor is not in the summary (the polish brief of 2026-12-12)."""
        self.assertIn("$te_pa_chip_cartel_tt$", self.loc["te_pa_sum_cartel_tt"])
        self.assertIn("$te_pa_sum_cartel_card$", self.loc["te_pa_sum_cartel_tt"])
        self.assertIn("Holdings", self.loc["te_pa_sum_cartel_card"])
        self.assertNotIn("te_pa_page_meter = {", self.summary)
        self.assertNotIn("cur_favor.dds", self.summary)
        self.assertNotIn("te_pa_row_fv", self.summary)
        cards = _type_body(self.gui, "te_pa_card_cartel")
        self.assertIn("te_pa_chip_cartel_tt", cards)

    def test_meters_where_the_sections_have_them(self):
        """A bar for the cartel (its ceiling a line) and Boldness (the ladder's three lines); Market Power and
        Grievance are a figure alone, as their sections give them."""
        self.assertEqual(self.summary.count("gold_progressbar_horizontal = {"), 2)      # the cartel's and Boldness's
        self.assertIn("te_pa_r_cartel_ceil", self.summary)
        for line in ("quiet", "defy", "protector"):
            self.assertIn(f"te_pa_ld_{line}_line", self.summary)
        lines = _blocks(self.summary, "te_pa_sum_line = {")
        self.assertEqual(len(lines), 5)        # Market Power, Boldness before it is read, Grievance, Policies,
        # the Colonial Empire
        self.assertNotIn("progressbar", "".join(lines))

    def test_a_firm_with_no_cartel_says_so(self):
        self.assertIn("te_pa_sum_cartel_none", self.summary)
        self.assertIn("te_pa_sum_cartel_none_tt", self.summary)
        self.assertIn("None", self.loc["te_pa_sum_cartel_none"])
        bar = self.summary[self.summary.index('blockoverride "sum_bar"'):]
        self.assertIn("visible = \"[GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_cartel'), "
                      "'(CFixedPoint)0' )]\"", bar)

    def test_the_proof_word(self):
        """"Unproven" beside the strength while the cartel is illegal and the state holds no proof (te_pa_r_cartel_proven
        0, which the row sync writes), never for a lawful cartel (review, 2026-12-02: its proof mark waits for its
        quarter), never on a row the sync has not reached on this build (the field unset), never without a cartel. One
        row value, te_pa_row_cartel_unproven, is the test the summary, the card and the status line read."""
        at = self.summary.index('text = "te_pa_cartel_unproven"')
        box = _block_from(self.summary, self.summary.rindex("textbox = {", 0, at) + len("textbox = {") - 1)
        self.assertIn("GreaterThan_CFixedPoint( ScriptContainer.MakeScope.ScriptValue('te_pa_row_cartel_unproven'), "
                      "'(CFixedPoint)0' )", box)
        self.assertNotIn("te_pa_r_cartel_proven", box)
        values = open(os.path.join(REPO, "common/script_values/te_pa_trust_values.txt"), encoding="utf-8-sig").read()
        value = values[values.index("\nte_pa_row_cartel_unproven = {"):]
        value = value[:value.index("\n}\n")]
        for needed in ("has_variable = te_pa_r_cartel", "var:te_pa_r_cartel > 0", "var:te_pa_r_cartel_proven ?= 0",
                       "NOT = { var:te_pa_r_cartel_open ?= 1 }", "NOT = { var:te_pa_r_charter ?= 1 }"):
            self.assertIn(needed, value)
        gui = pa_gui()
        self.assertEqual(gui.count("ScriptContainer.MakeScope.ScriptValue('te_pa_row_cartel_unproven')"), 2)
        self.assertNotIn("GetVariableValue('te_pa_r_cartel_proven')", gui)
        status = open(os.path.join(REPO, "common/customizable_localization/te_pa_custom_loc.txt"), encoding="utf-8-sig").read()
        status = status[status.index("\nte_pa_cartel_status = {"):]
        status = status[:status.index("\n}\n")]
        self.assertLess(status.index("te_pa_cartel_status_open"), status.index("te_pa_row_cartel_unproven > 0"))
        self.assertIn('tooltip = "te_pa_sum_unproven_tt"', box)
        self.assertIn("te_pa_cartel_unproven", self.loc)
        self.assertIn("$te_pa_cartel_unproven$", self.loc["te_pa_sum_unproven_tt"])
        # the hover names the mechanism: no suit, the standing order, how proof is found
        tip = self.loc["te_pa_sum_unproven_tt"]
        for word in ("proof", "court", "Bring Suits", "inquiry"):
            self.assertIn(word, tip)

    def test_not_read_yet(self):
        """Market Power and Boldness before the firm's first turn on this build: "Not read yet", as their sections."""
        self.assertIn("te_pa_page_power_read", self.summary)
        self.assertIn("te_pa_page_bold_read", self.summary)
        for key in ("te_pa_sum_power_unread", "te_pa_sum_bold_unread"):
            self.assertIn("Not read yet", self.loc[key])

    def test_the_cells_fit(self):
        """te_pa_page_meter's cells: icon 20, 4, text 168, in 192; 8; the bar's 280, the cartel's 196, 8 and the proof
        word's 76. A line with no bar: its text 456 from 24."""
        row = _type_body(self.gui, "te_pa_sum_row")
        self.assertIn("size = { 192 22 }", row)
        self.assertIn("maximumsize = { 168 22 }", row)
        self.assertIn("size = { 280 22 }", row)
        self.assertIn("spacing = 8", row)
        self.assertEqual(20 + 4 + 168, 192)
        self.assertEqual(192 + 8 + 280, 480)
        self.assertIn("size = { 196 22 }", self.summary)
        self.assertIn("position = { 204 0 }", self.summary)
        self.assertIn("maximumsize = { 76 22 }", self.summary)
        self.assertEqual(196 + 8 + 76, 280)
        line = _type_body(self.gui, "te_pa_sum_line")
        self.assertIn("size = { 480 22 }", line)
        self.assertIn("max_width = 456", line)
        self.assertEqual(24 + 456, 480)
        from test_private_actors_tab import _Budget
        budget = type("B", (_Budget, unittest.TestCase), {"runTest": lambda self: None})()
        budget.setUpClass()
        for key in ("te_pa_row_fv", "te_pa_sum_cartel", "te_pa_sum_cartel_none", "te_pa_sum_bold", "te_pa_sum_power",
                    "te_pa_det_griev"):
            with self.subTest(key=key):
                budget.fits(key, 168, "row", "100")
        for key in ("te_pa_sum_power_unread", "te_pa_sum_bold_unread"):
            with self.subTest(key=key):
                budget.fits(key, 456, "row")
        budget.fits("te_pa_cartel_unproven", 76, "row")

    def test_the_hovers_read_the_row(self):
        """Every key the summary shows reads the row, a value on it or a concept, never the shown Country (gotcha #24;
        WindowTest's test_tooltips_inside_the_page_read_the_row_only walks the summary with the rest of the page)."""
        keys = set(re.findall(r"'(te_pa_\w+)'", self.summary)) | set(re.findall(r'"(te_pa_\w+)"', self.summary))
        keys = {k for k in keys if k in self.loc}
        self.assertGreaterEqual(len(keys), 14)
        for key in sorted(keys):
            with self.subTest(key=key):
                self.assertNotRegex(_loc_closure(self.loc, {key}), r"(?<![\w.])(Country|JournalEntry)\.")

    def test_an_organizations_page_in_kind(self):
        """An organization's page heads with its Grievance, militancy and stage; its Favor is in its currencies alone
        (the polish brief of 2026-12-12: no Favor in the header), and so is a bloc's. The cartel, Market Power and
        Boldness are a firm's."""
        head = _type_body(self.gui, "te_pa_ma_page_header")
        self.assertIn("te_pa_ma_page_griev", head)
        for name in ("te_pa_ma_page_header", "te_pa_ca_page_header"):
            with self.subTest(header=name):
                self.assertNotIn("te_pa_page_meter = {", _type_body(self.gui, name))
                self.assertNotIn("cur_favor.dds", _type_body(self.gui, name))



class PageLayoutTest(unittest.TestCase):
    """The owner's notes of 2026-12-09 on the actor window: the middle column reordered (the actions, then political
    ties and patronage, then Goals or Aims, then Boldness or Militancy, then Market Power); Goals, Aims, Market Power,
    Boldness and Militancy each closed by default to a head line, as the currencies and the holdings were on
    2026-12-08; and the middle and right columns start level with the posture, so the name heads the page."""

    # Each closing section: its type, its flag, its drop-down's hover, what shows while it is closed and what only
    # while it is open.
    SECTIONS = (
        ("te_pa_page_goals", "te_pa_goals_open", "te_pa_goals_expand_tt", (),
         ("te_pa_det_position_sub", "te_pa_det_griev", "te_pa_det_pledge", "te_pa_det_retrench")),
        ("te_pa_page_power", "te_pa_power_open", "te_pa_power_expand_tt", ("te_pa_det_share", "te_pa_aw_not_read"),
         ("te_pa_aw_l_hold", "te_pa_aw_l_reach", "te_pa_aw_reach_local", "te_pa_aw_l_reach_tariff")),
        ("te_pa_page_boldness", "te_pa_bold_open", "te_pa_terms_expand_tt", ("te_pa_aw_l_bd_total",),
         ("te_pa_aw_l_bd_base", "te_pa_link_griev", "te_pa_aw_l_bd_favor", "te_pa_aw_l_bd_pv")),
        ("te_pa_ma_page_aims", "te_pa_ma_aims_open", "te_pa_aims_expand_tt", ("te_pa_aw_not_read",), ()),
        ("te_pa_ma_page_militancy", "te_pa_ma_mil_open", "te_pa_terms_expand_tt", ("te_pa_aw_l_bd_total",),
         ("te_pa_org_l_ml_base", "te_pa_org_l_ml_temper", "te_pa_org_l_ml_convict")),
    )

    @classmethod
    def setUpClass(cls):
        cls.gui = _no_comments(pa_gui())
        cls.loc = _all_loc()

    def columns(self, name):
        """The page's three column blocks, in order."""
        page = _type_body(self.gui, name)
        found, at = [], 0
        while True:
            at = page.find("flowcontainer = {", at)
            if at < 0:
                return found
            block = _block_from(page, at)
            found.append(block)
            at += len(block)

    def test_the_columns_in_order(self):
        for name, prefix, expected in (("te_pa_actor_page", "te_pa_page_", COLUMNS),
                                       ("te_pa_ma_page", "te_pa_ma_page_", MA_COLUMNS),
                                       ("te_pa_ca_page", "te_pa_ca_page_", CA_COLUMNS)):
            with self.subTest(page=name):
                got = [re.findall(rf"({prefix}\w+) = \{{\}}", c) for c in self.columns(name)]
                self.assertEqual(got, expected)

    def test_the_middle_and_right_start_level_with_the_posture(self):
        """Columns 2 and 3 take a top margin of the head's name cell, its spacing, the rule under the name and the
        spacing again, so their first section starts level with the posture's row (the firm's) or line (a movement's);
        column 1 takes none."""
        for page, header in (("te_pa_actor_page", "te_pa_page_header"), ("te_pa_ma_page", "te_pa_ma_page_header"),
                             ("te_pa_ca_page", "te_pa_ca_page_header")):
            with self.subTest(page=page):
                head = _type_body(self.gui, header)
                spacing = int(re.search(r"\bspacing = (\d+)", head).group(1))
                name_cell = re.search(r"widget = \{[^{}]*?size = \{ 480 (\d+) \}", head)
                rule = re.search(r"divider_clean = \{\s*blockoverride \"size\" \{\s*size = \{ 480 (\d+) \}", head)
                self.assertIsNotNone(name_cell)
                self.assertIsNotNone(rule)
                # the name cell, then the rule, then the posture: nothing else above it
                self.assertLess(name_cell.start(), rule.start())
                self.assertEqual(head.count("divider_clean = {"), 1)
                offset = int(name_cell.group(1)) + spacing + int(rule.group(1)) + spacing
                self.assertEqual(offset, 54)
                margins = [re.findall(r"^\t*margin_top = (\d+)", c.split("{", 1)[1].split("{", 1)[0], re.M)
                           for c in self.columns(page)]
                self.assertEqual(margins, [[], [str(offset)], [str(offset)]])

    def test_each_section_closes_to_its_head(self):
        for name, flag, tooltip, shown, opened in self.SECTIONS:
            with self.subTest(section=name):
                body = _type_body(self.gui, name)
                # rule 7: a section that starts closed names its flag _open
                self.assertTrue(flag.endswith("_open"))
                self.assertIn(tooltip, self.loc)
                heading = _block_from(body, body.index("te_pa_heading = {"))
                toggle = _block_from(heading, heading.index('blockoverride "heading_toggle" {'))
                self.assertIn("te_pa_expand_toggle = {", toggle)
                self.assertIn(f"onclick = \"[GetVariableSystem.Toggle('{flag}')]\"", toggle)
                self.assertIn(f'tooltip = "{tooltip}"', toggle)
                self.assertIn(f"visible = \"[Not( GetVariableSystem.Exists('{flag}') )]\"", toggle)
                self.assertIn(f"visible = \"[GetVariableSystem.Exists('{flag}')]\"", toggle)
                # the name moves right of the drop-down (20, and 8 as a currency's meter has)
                self.assertRegex(heading, r'blockoverride "heading_text" \{\s*position = \{ (28|58) 0 \}')
                rest = body.replace(heading, "")
                # the block each test on the flag shows, outside the heading
                gated = [_block_from(rest, rest.rindex("{", 0, m.start()))
                         for m in re.finditer(rf"visible = \"\[[^\"]*GetVariableSystem\.Exists\('{flag}'\)", rest)]
                self.assertTrue(gated)
                for key in opened:
                    self.assertTrue(any(f'"{key}"' in g for g in gated), key)
                for key in shown:
                    self.assertIn(f'"{key}"', rest)
                    self.assertFalse(any(f'"{key}"' in g for g in gated), key)
        # a section that opens its whole body has its flag tested once, the drop-down's twice
        self.assertEqual(_type_body(self.gui, "te_pa_page_boldness").count("te_pa_bold_open"), 5)
        self.assertEqual(_type_body(self.gui, "te_pa_ma_page_militancy").count("te_pa_ma_mil_open"), 4)

    def test_goals_and_aims_close_to_the_held_row(self):
        """Closed, the firm's Goals show the goal it holds and its Aims the aim it holds: each row shows while the
        flag is set or it is the held one; an aim's row, as before, only for an aim its kind weighs."""
        goals = _type_body(self.gui, "te_pa_page_goals")
        rows = re.findall(r"te_pa_page_goal_row = \{\s*visible = \"([^\"]+)\"", goals)
        self.assertEqual(rows, [f"[Or( GetVariableSystem.Exists('te_pa_goals_open'), EqualTo_CFixedPoint( "
                                f"ScriptContainer.GetVariableValue('te_pa_r_goal'), '(CFixedPoint){n}' ) )]"
                                for n in range(1, 9)])
        aims = _type_body(self.gui, "te_pa_ma_page_aims")
        rows = re.findall(r"te_pa_page_goal_row = \{\s*visible = \"([^\"]+)\"", aims)
        self.assertEqual(len(rows), 8)
        for row, (aim, code) in zip(rows, re.findall(r"te_pa_r_p_o_(\w+)'\), '\(CFixedPoint\)0' \) \), "
                                                     r"EqualTo_CFixedPoint\( ScriptContainer\.GetVariableValue\("
                                                     r"'te_pa_r_ogoal'\), '\(CFixedPoint\)(\d+)'", aims)):
            with self.subTest(aim=aim):
                self.assertEqual(row, f"[Or( And( GetVariableSystem.Exists('te_pa_ma_aims_open'), "
                                      f"GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_p_o_{aim}'), "
                                      f"'(CFixedPoint)0' ) ), EqualTo_CFixedPoint( ScriptContainer.GetVariableValue("
                                      f"'te_pa_r_ogoal'), '(CFixedPoint){code}' ) )]")
                held = _block_from(aims, aims.rindex("te_pa_page_goal_row = {", 0, aims.index(row)))
                self.assertIn(f"EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_ogoal'), "
                              f"'(CFixedPoint){code}' )", held.split('blockoverride "goal_held"', 1)[1])


if __name__ == "__main__":
    unittest.main()
