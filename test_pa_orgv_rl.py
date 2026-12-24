"""Private Actors organizations, slice D: the Reform league (docs/superpowers/specs/2026-12-01-pa-organizations-design.md
§ 10.7 "The Reform league", § 10.10's last paragraph, § 18 D).

The kit by stage and the 301 list are test_pa_orgv.py's (KIT, VERB_LISTS); the ledger's codes 444 and 445 with their
probe tiers and counters are test_pa_orgv_c.py's; the types with no locals (LC_NO_LOCALS) test_pa_locals.py's; the
generated Demand's model with the Civil Rights entry running test_pa_od_best.py's. Pinned here:

- the hosting: the design's fifteen types, the technocratic one and the corpocratic one, each a Reform league, hosted and built;
- the Boycott of a firm that funds against its Demand: its target is a firm whose open side money is against the law
  being enacted, only while that law is the league's Demand, the one that spends most, and the Union's Boycott's hit
  with the league's own line (444);
- Disobedience in the capital: the league's target state is its country's capital (the National organization's stays
  its people's states), its own line (445) and notice;
- the Civil Rights entry's exclusion: while je_civil_rights runs, the civil-rights league's Demand leaves out the
  entry's three laws (the turn drops one, the generated choice passes over them, the far end keeps the rung it had),
  and its Rally does nothing;
- the press: the league's alone, at Moderate and Militant, not banned, where the speech law allows a press; seeded
  free, stepped and bought on the strength module as a firm's, closed at the fall to Underground, under a speech law
  that bars it, at 0 and when its movement disbands; on its country's list of presses, which the firms' exposure hook
  walks, where it presses a firm spending against its Demand while that law is enacted; its fields classed; its line
  on the page.

Run: .venv/bin/python -m pytest test_pa_orgv_rl.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from test_pa_org import block

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import private_actors_config as cfg  # noqa: E402

ORG_EFFECTS = "common/scripted_effects/te_pa_org_effects.txt"
ORG_TRIGGERS = "common/scripted_triggers/te_pa_org_triggers.txt"
ORGV_EFFECTS = "common/scripted_effects/te_pa_orgv_effects.txt"
ORGV_TRIGGERS = "common/scripted_triggers/te_pa_orgv_triggers.txt"
C_EFFECTS = "common/scripted_effects/te_pa_orgv_c_effects.txt"
C_TRIGGERS = "common/scripted_triggers/te_pa_orgv_c_triggers.txt"
OSA_EFFECTS = "common/scripted_effects/te_pa_osa_effects.txt"
POL_EFFECTS = "common/scripted_effects/te_pa_politics_effects.txt"
POL_TRIGGERS = "common/scripted_triggers/te_pa_politics_triggers.txt"
POL_VALUES = "common/script_values/te_pa_politics_values.txt"
STRENGTH_EFFECTS = "common/scripted_effects/te_pa_strength_effects.txt"
GEN_TRIGGERS = "common/scripted_triggers/te_pa_gen_triggers.txt"
GEN_VALUES = "common/script_values/te_pa_gen_values.txt"
MISC_LOC = "localization/english/te_miscellaneous_l_english.yml"
CONCEPT_LOC = "localization/english/te_concepts_l_english.yml"

# The design's fifteen (§ 7.2's table, slice D) and the two types the mod added after it.
REFORM = ("movement_anti_slavery", "movement_royalist_constitutional", "movement_liberal", "movement_radical",
          "movement_positivist", "movement_utilitarian", "movement_land_reform", "movement_feminist",
          "movement_modernizer", "movement_corporatist", "movement_minority_rights", "movement_environmental",
          "movement_civil_rights", "movement_anti_war", "movement_transhumanist", "movement_technocratic",
          "movement_corpocratic")
CIVIL_RIGHTS_LAWS = ("law_multicultural", "law_minority_rights_protection", "law_minority_rights_affirmative_action")


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def flat(rel: str, name: str) -> str:
    return re.sub(r"\s+", " ", block(rel, name)).strip()


def loc_keys(rel: str) -> set:
    return set(re.findall(r"(?m)^ ([\w.]+):\d? \"", text(rel)))


class HostingTest(unittest.TestCase):
    def test_the_seventeen_types_are_reform_leagues(self):
        self.assertEqual(tuple(cfg.ORG_REFORM_D), REFORM)
        for movement in REFORM:
            with self.subTest(movement=movement):
                self.assertEqual(cfg.ORG_ARCHETYPE[movement], ("reform", None))
                self.assertIn(movement, cfg.MA_HOSTED)
                self.assertIn(movement, cfg.ORG_BUILT)

    def test_the_kind_has_its_concept_and_link(self):
        self.assertIn("concept_te_pa_org_kind_reform = {}", text("common/game_concepts/extra_concepts.txt"))
        misc, concepts = loc_keys(MISC_LOC), loc_keys(CONCEPT_LOC)
        for key in ("concept_te_pa_org_kind_reform", "te_pa_org_kind_link_reform", "te_pa_org_h_org_4"):
            self.assertIn(key, misc)
        self.assertIn("concept_te_pa_org_kind_reform_desc", concepts)
        link = flat("common/customizable_localization/te_pa_custom_loc.txt", "te_pa_org_kind_link")
        self.assertIn("trigger = { var:te_pa_r_oarch ?= 4 } localization_key = te_pa_org_kind_link_reform", link)
        names = flat("common/customizable_localization/te_pa_custom_loc.txt", "te_pa_org_h_org_c")
        self.assertIn("trigger = { var:te_pa_r_oarch ?= 4 } localization_key = te_pa_org_h_org_4", names)
        # Recognition is the league's too (§ 10.6, 302)
        recog = re.search(r"(?m)^ concept_te_pa_org_goal_recog_desc:\d? \"(.*)\"$", text(CONCEPT_LOC)).group(1)
        self.assertIn("[concept_te_pa_org_kind_reform] seeks it", recog)


class BoycottTest(unittest.TestCase):
    def test_its_target_funds_against_the_law_being_enacted(self):
        self.assertEqual(flat(ORGV_TRIGGERS, "te_pa_orgv_tgt_against"),
                         "has_variable = te_pa_init te_pa_side_on_current = yes var:te_pa_side_sign ?= -1 "
                         "te_pa_v_side_spent > 0")
        can = flat(ORGV_TRIGGERS, "te_pa_orgv_can_boycott_rl")
        for line in ("te_pa_orgv_kit_boycott_rl = yes", "te_pa_osa_holding_back = no", "te_pa_orgv_affordable = yes",
                     "te_pa_gen_od_enacting = { VAR = te_pa_org_demand }",
                     "owner = { any_company = { te_pa_orgv_tgt_against = yes } }"):
            self.assertIn(line, can)

    def test_it_picks_the_largest_spender_and_hits_with_its_own_line(self):
        do = flat(ORGV_EFFECTS, "te_pa_orgv_do_boycott_rl")
        self.assertIn("ordered_company = { limit = { te_pa_orgv_tgt_against = yes } order_by = te_pa_v_side_spent "
                      "position = 0", do)
        self.assertIn("te_pa_orgv_boycott_hit = { LINE = 444 }", do)
        self.assertLess(do.index("save_scope_as = te_pa_orgv_target"), do.index("te_pa_orgv_boycott_hit"))
        # its own local at the firm's seat, staged after the pick and before the hit, as te_pa_orgv_pick stages it
        self.assertLess(do.index("save_scope_as = te_pa_orgv_target"), do.index("te_pa_lc_stage_at = yes"))
        self.assertLess(do.index("te_pa_lc_stage_at = yes"), do.index("te_pa_orgv_boycott_hit"))
        self.assertTrue(do.endswith("te_pa_orgv_pick_clear = yes"))
        self.assertIn("te_pa_orgv_line = { OPEN = $LINE$ SECRET = $LINE$ }", flat(ORGV_EFFECTS, "te_pa_orgv_boycott_hit"))


class DisobedienceTest(unittest.TestCase):
    def test_the_league_disobeys_in_the_capital(self):
        has = flat(C_TRIGGERS, "te_pa_orgv_c_has_tgt")
        self.assertTrue(has.startswith("trigger_if = { limit = { te_pa_gen_org_arch = 4 } owner = { capital ?= { "
                                       "te_pa_orgv_c_tgt_$V$ = yes } } }"), has)
        pick = flat(C_EFFECTS, "te_pa_orgv_c_pick")
        self.assertIn("clear_saved_scope = te_pa_orgv_st_tgt if = { limit = { te_pa_gen_org_arch = 4 } owner = { "
                      "capital ?= { if = { limit = { te_pa_orgv_c_tgt_$V$ = yes } save_scope_as = te_pa_orgv_st_tgt "
                      "} } } } else_if = { limit = { te_pa_gen_org_people = 1 }", pick)
        self.assertEqual(flat(C_TRIGGERS, "te_pa_orgv_can_disobey_rl"),
                         "te_pa_gen_org_arch = 4 te_pa_orgv_can_disobey = yes")

    def test_its_line_and_notice(self):
        do = flat(C_EFFECTS, "te_pa_orgv_do_disobey_rl")
        self.assertIn("te_pa_orgv_c_pick = { V = disobey }", do)
        self.assertIn("te_pa_orgv_c_line = { OPEN = 445 SECRET = 445 HIDDEN = org }", do)
        self.assertIn("te_pa_orgv_c_notice = { KNOWN = te_pa_org_rl_disobey UNKNOWN = te_pa_org_rl_disobey "
                      "HIDDEN = org }", do)
        self.assertIn("te_pa_org_rl_disobey = {", text("common/messages/te_pa_messages.txt"))
        notes = loc_keys("localization/english/te_notifications_l_english.yml")
        for end in ("name", "desc", "tooltip"):
            self.assertIn(f"notification_te_pa_org_rl_disobey_{end}", notes)


class CivilRightsTest(unittest.TestCase):
    def test_the_exclusion_names_the_entry_and_its_laws(self):
        self.assertEqual(cfg.ORG_DEMAND_ENTRY_EXCLUDES, {"movement_civil_rights": ("je_civil_rights", CIVIL_RIGHTS_LAWS)})
        self.assertTrue(text("common/journal_entries/je_civil_rights.txt").lstrip("﻿").startswith("je_civil_rights = {"))
        numbers = [cfg.ORG_DEMAND_LAWS.index(law) + 1 for law in CIVIL_RIGHTS_LAWS]
        barred = flat(GEN_TRIGGERS, "te_pa_gen_od_entry_barred")
        self.assertIn("is_political_movement_type = movement_civil_rights owner = { has_journal_entry = "
                      "je_civil_rights }", barred)
        self.assertEqual(sorted(map(int, re.findall(r"var:\$VAR\$ \?= (\d+)", barred))), sorted(numbers))
        self.assertIn("AND = { is_political_movement_type = movement_civil_rights owner = { has_journal_entry = "
                      "je_civil_rights } }", flat(GEN_TRIGGERS, "te_pa_gen_od_entry_on"))

    def test_the_turn_the_choice_and_the_far_end_leave_them_out(self):
        turn = flat(ORGV_EFFECTS, "te_pa_orgv_turn")
        self.assertIn("te_pa_gen_od_entry_barred = { VAR = te_pa_org_demand } te_pa_gen_od_said_no = { VAR = "
                      "te_pa_org_demand } } } te_pa_drop = { VAR = te_pa_org_demand }", turn)
        self.assertIn("if = { limit = { OR = { te_pa_gen_od_entry_barred = { VAR = te_pa_org_demand } "
                      "te_pa_gen_od_said_no = { VAR = te_pa_org_demand } } } set_variable = { "
                      "name = te_pa_org_demand value = local_var:te_pa_orgv_od_near } }", turn)
        # in the generated choice (te_pa_gen_odb_*), each candidate for one of the three laws carries the bar, and no
        # other candidate; the far end's values (te_pa_gen_odf_*) carry none, since the turn puts back the rung it had
        bar = ("NOT = { AND = { is_political_movement_type = movement_civil_rights owner = { has_journal_entry = "
               "je_civil_rights } } }")
        seen = set()
        current = None
        for line in text(GEN_VALUES).splitlines():
            head = re.match(r"^(te_pa_gen_\w+) = \{", line)
            if head:
                current = head.group(1)
            m = re.search(r"any_law = \{ type = law_type:(\w+) law_is_available = yes \}", line)
            if not m or "value = " not in line or not (current or "").startswith("te_pa_gen_odb_"):
                continue
            law = m.group(1)
            with self.subTest(law=law, line=line[:80]):
                self.assertEqual(bar in line, law in CIVIL_RIGHTS_LAWS)
            seen.add(law)
        self.assertTrue(set(CIVIL_RIGHTS_LAWS) <= seen)

    def test_its_rally_does_nothing_while_the_entry_runs(self):
        self.assertIn("te_pa_gen_od_entry_on = no", flat(ORGV_TRIGGERS, "te_pa_orgv_can_rally"))


class PressTest(unittest.TestCase):
    def test_the_league_alone_holds_one_while_open(self):
        self.assertEqual(flat(ORG_TRIGGERS, "te_pa_org_press_open"),
                         "te_pa_gen_org_arch = 4 te_pa_org_open_org = yes te_pa_press_allowed = yes")
        allowed = flat(POL_TRIGGERS, "te_pa_press_allowed")
        self.assertIn("owner = { NOT = { has_law = law_type:law_outlawed_dissent } }", allowed)

    def test_its_quarter(self):
        quarter = flat(ORG_EFFECTS, "te_pa_org_quarter")
        frozen = quarter.index("limit = { te_pa_org_frozen = no }")
        self.assertLess(frozen, quarter.index("te_pa_org_press_end = yes"))
        self.assertLess(quarter.index("te_pa_org_stage_read = yes"), quarter.index("te_pa_org_press_end = yes"))
        pq = flat(ORG_EFFECTS, "te_pa_org_quarter")
        # open: the step, and its end at 0; closed: its end
        self.assertIn("if = { limit = { te_pa_org_press_open = no } te_pa_org_press_end = yes } else = { "
                      "te_pa_strength_step = { H = press } if = { limit = { te_pa_v_press <= 0 } "
                      "te_pa_org_press_end = yes } }", pq)
        # none held: seeded free at the firms' start once its wait is over, onto its country's list
        seed = pq[pq.index("else_if"):]
        for line in ("te_pa_org_press_open = yes", "te_pa_wait_over = { VAR = te_pa_press_again }",
                     "set_variable = { name = te_pa_press value = te_pa_press_start }",
                     "add_to_variable_list = { name = te_pa_presses target = scope:te_pa_press_new }"):
            self.assertIn(line, seed)
        self.assertNotIn("te_pa_spend_funds", pq)
        end = flat(ORG_EFFECTS, "te_pa_org_press_end")
        for line in ("te_pa_org_h_zero = { H = press }",
                     "set_variable = { name = te_pa_press_again value = te_pa_press_again_value }",
                     "remove_list_variable = { name = te_pa_presses target = scope:te_pa_press_gone }"):
            self.assertIn(line, end)

    def test_it_is_bought_after_the_open_body_and_trended(self):
        buy = flat(ORG_EFFECTS, "te_pa_org_buy")
        open_branch = buy[buy.index("else = {"):]
        self.assertLess(open_branch.index("te_pa_strength_buy = { H = org N = $N$ }"),
                        open_branch.index("te_pa_strength_buy = { H = press N = $N$ }"))
        self.assertEqual(buy.count("H = press"), 1)
        quarter = flat(STRENGTH_EFFECTS, "te_pa_strength_buy_quarter")
        ma = quarter[quarter.index("limit = { te_pa_is_ma = yes }"):quarter.index("else = {", quarter.index(
            "limit = { te_pa_is_ma = yes }"))]
        self.assertIn("te_pa_strength_trend = { H = press }", ma)

    def test_it_closes_at_the_fall_and_leaves_the_list_at_a_disband(self):
        move = flat(ORG_EFFECTS, "te_pa_org_holdings_move")
        fall = move[:move.index("else_if")]
        self.assertIn("te_pa_org_h_zero = { H = org }", fall)
        self.assertIn("if = { limit = { te_pa_v_press > 0 } te_pa_org_press_end = yes }", fall)
        self.assertIn("remove_list_variable = { name = te_pa_presses target = scope:te_pa_press_gone }",
                      flat(OSA_EFFECTS, "te_pa_org_suspend"))

    def test_the_list_and_the_exposure(self):
        # the presses' rebuild (te_pa_politics_quarter_start's body, written into te_pa_quarter)
        rebuild = flat("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter")
        self.assertIn("every_political_movement = { limit = { has_variable = te_pa_init te_pa_is_ma = yes "
                      "te_pa_v_press > 0 }", rebuild)
        hits = flat(POL_TRIGGERS, "te_pa_press_hits")
        # the entry's kind first: a league is never compared with the firm rolled (a movement against a company logs)
        self.assertIn("te_pa_v_press > 0 exists = scope:te_pa_expose_firm trigger_if = { limit = { te_pa_is_ma = yes } "
                      "te_pa_gen_od_enacting = { VAR = te_pa_org_demand } scope:te_pa_expose_firm = { "
                      "te_pa_orgv_tgt_against = yes } } trigger_else = { NOT = { this = scope:te_pa_expose_firm } "
                      "te_pa_press_hits_firm = yes }", hits)
        # its law at stake is its Demand: 1 held, 2 being enacted
        stake = flat(POL_VALUES, "te_pa_press_stake_weight")
        self.assertIn("if = { limit = { te_pa_is_ma = yes } if = { limit = { has_variable = te_pa_org_demand } "
                      "value = 1 } if = { limit = { te_pa_gen_od_enacting = { VAR = te_pa_org_demand } } value = 2 } }",
                      stake)

    def test_its_fields_are_classed(self):
        self.assertIn("te_pa_press", cfg.MA_MIRROR_FIELDS)
        self.assertIn("te_pa_press_again", cfg.MA_MIRROR_FIELDS)
        self.assertIn("te_pa_press_again", cfg.MA_MONTH_STAMPS)
        for part in ("ceil", "upk", "st", "q0", "price", "dy"):
            self.assertIn(f"te_pa_press_{part}", cfg.MA_DERIVED_FIELDS)
        body = flat(STRENGTH_EFFECTS, "te_pa_ct_terms_press")
        self.assertEqual(tuple(re.findall(r"T = (\w+)", body)), cfg.ORG_PRESS_CEILING_TERMS)
        for t in cfg.ORG_PRESS_CEILING_TERMS:
            self.assertIn(f"te_pa_ct_press_{t}", cfg.MA_DERIVED_FIELDS)

    def test_its_line_on_the_page(self):
        copy = flat(ORG_EFFECTS, "te_pa_org_row_copy")
        for field in ("te_pa_press", "te_pa_press_ceil", "te_pa_press_upk", "te_pa_press_dy"):
            self.assertIn(f"FROM = {field} TO = te_pa_r_{field.removeprefix('te_pa_')}", copy)
        self.assertIn("te_pa_ct_terms_press = { DO = copy }", copy)
        gui = text("gui/te_pa_movement.gui")
        holdings = gui[gui.index("type te_pa_ma_page_holdings"):]
        holdings = holdings[:holdings.index("\n\ttype ")] if "\n\ttype " in holdings else holdings
        self.assertIn("EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_oarch'), '(CFixedPoint)4' )",
                      holdings)
        self.assertIn("private_actors_icons/hold_press.dds", holdings)
        self.assertIn('tooltip = "te_pa_org_h_press_tt"', holdings)
        misc = loc_keys(MISC_LOC)
        for key in ("te_pa_org_h_press", "te_pa_org_h_press_tt", "te_pa_org_page_h_press",
                    "te_pa_org_page_h_press_none", "te_pa_ct_press_org_list"):
            self.assertIn(key, misc)
        # the league's list of the ceiling's terms leaves out the firm's note on its law at stake
        org_list = re.search(r"(?m)^ te_pa_ct_press_org_list:\d? \"(.*)\"$", text(MISC_LOC)).group(1)
        self.assertNotIn("te_pa_ct_press_stake_note", org_list)
        for t in cfg.ORG_PRESS_CEILING_TERMS:
            self.assertIn(f"'te_pa_ct_press_{t}'", org_list)


if __name__ == "__main__":
    unittest.main()
