"""Private Actors, pa4's two more Favor requests and the company town's employment term
(docs/superpowers/specs/2026-11-30-pa-favor-requests-design.md).

What is pinned here:

- § 1 Invest Here: the pull's second source from the one state pulse, after the slots', never doubled where the firm's
  own concession draws; the price worked from the parsed numbers under each economic system law and the state's
  holdings; its ends (the term, the state lost, private ownership ended) read by the pulse itself and by the firm's
  quarter; the state card's list made at the click behind a click-only marker; the AI's rare use; the self-check
  favor_invest_pull and its switch;
- § 2 Keep the Peace: the welfare spend through the welfare verb behind a click-only marker, the one trigger the
  strikebreaking verbs and the harsh town read, the price under each Labour Associations law (every law of the group
  is open, secret or barred), the gate on a barred law, and the AI's ask before its labor action;
- § 3 the company town's employment term in the ceiling, its hover and the firm's clear;
- the rule off and on, the firm's clear, no is_ai in a rule, every key the new script and GUI name in the loc.

Run: .venv/bin/python -m pytest test_private_actors_favor_requests.py -q
"""

import json
import math
import re
import unittest
from pathlib import Path

from test_private_actors_favor import block, code, flat, loc, numbers, read
from test_private_actors_workforce import items, parse
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
FX = "common/scripted_effects/te_pa_favor_effects.txt"
TR = "common/scripted_triggers/te_pa_favor_triggers.txt"
VA = "common/script_values/te_pa_favor_values.txt"
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
HTR = "common/scripted_triggers/te_pa_hreq_triggers.txt"
CORE = "common/scripted_effects/te_pa_core_effects.txt"
ABROAD = "common/scripted_effects/te_pa_abroad_effects.txt"
DEBUG = "common/scripted_effects/te_pa_debug_effects.txt"
WF_FX = "common/scripted_effects/te_pa_workforce_effects.txt"
WF_TR = "common/scripted_triggers/te_pa_workforce_triggers.txt"
WF_VA = "common/script_values/te_pa_workforce_values.txt"
GEN_TR = "common/scripted_triggers/te_pa_gen_triggers.txt"
GEN_PULL_FX = "common/scripted_effects/te_pa_gen_pull_effects.txt"
GEN_PULL_VA = "common/script_values/te_pa_gen_pull_values.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
STATE_GUI = "gui/te_state_panel_widgets.gui"
PLAYTEST = "docs/testing/private-actors-playtest.md"
NEW_FX = ("te_pa_fv_req_inv", "te_pa_fv_req_inv", "te_pa_fv_inv_mark", "te_pa_fv_inv_state_monthly",
          "te_pa_fv_inv_state_monthly", "te_pa_fv_inv_end", "te_pa_fv_inv_list_open", "te_pa_fv_inv_list_clear",
          "te_pa_fv_inv_rows_clear", "te_pa_fv_req_peace", "te_pa_fv_req_peace", "te_pa_fv_req_peace",
          "te_pa_fv_peace_end", "te_pa_fv_firm_quarter", "te_pa_fv_ai_inv", "te_pa_fv_ai_peace", "te_pa_fv_req2_resume",
          "te_pa_fv_req_inv", "te_pa_fv_debug_inv_read", "te_pa_fv_debug_inv_disarm")
# where the requests' monthly list, the unlist button and the rule's teardown now run (each host's own body: its
# tooltips' keys)
HOSTS = (("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly"),
         ("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown"),
         ("common/scripted_guis/te_pa_sguis.txt", "te_pa_fv_inv_unlist_sgui"))
NEW_TR = ("te_pa_fv_investing", "te_pa_fv_inv_law_directs", "te_pa_fv_inv_could", "te_pa_fv_inv_open",
          "te_pa_fv_inv_pulls_here", "te_pa_fv_inv_own_slot_draws", "te_pa_fv_inv_list_shown", "te_pa_fv_can_inv_line",
          "te_pa_fv_ai_inv_ok", "te_pa_fv_keeps_peace", "te_pa_fv_peace_free", "te_pa_fv_peace_court_barred",
          "te_pa_fv_peace_open", "te_pa_fv_can_peace_row", "te_pa_fv_ai_peace_ok")


def engine_round(x: float) -> int:
    """A script value's `round = yes` for a price (never negative): half away from zero and half up, the two readings
    the mod's tests allow for the engine (test_tax_code_scaling_modifiers.py), agree there, so 22.5 is 23. Python's
    round() takes a half to the even neighbor (22) and is not the engine's. The script's figures are fixed point, so a
    sum such as 2.3 x 15 is read at six places first (as a float it is 34.4999...)."""
    return math.floor(round(x, 6) + 0.5)


def vanilla_laws(group: str) -> set:
    laws = json.loads((ROOT / "vanilla_parsed/common/laws.json").read_text(encoding="utf-8"))
    return {k for k, v in laws.items() if isinstance(v, list) and isinstance(v[1], dict)
            and v[1].get("group") == ["=", group]}


def laws_in(trigger: str) -> set:
    return set(re.findall(r"has_law = law_type:(\w+)", block(WF_TR, trigger)))


class InvestPriceTest(unittest.TestCase):
    """§ 1: base 20; +0.5 a state with none of its building types' buildings or resources, +0.5 under Laissez-Faire,
    -0.25 under Interventionism or Dirigiste Policy (once), Grievance's tenths; floored, rounded, held to 100."""

    @classmethod
    def setUpClass(cls):
        cls.n = numbers()

    def price(self, against: float) -> int:
        n = self.n
        return min(engine_round(max(1 + against, n["te_pa_fv_mult_floor"]) * n["te_pa_fv_inv_base"]), n["te_pa_favor_max"])

    def test_the_numbers(self):
        n = self.n
        self.assertEqual((n["te_pa_fv_inv_base"], n["te_pa_fv_inv_years"]), (20, 10))
        self.assertEqual((n["te_pa_fv_inv_bare"], n["te_pa_fv_inv_laissez"], n["te_pa_fv_inv_directed"]),
                         (0.5, 0.5, -0.25))
        self.assertEqual(n["te_pa_fv_inv_on"], 1)
        # under each economic system law and the state's holdings
        self.assertEqual(self.price(0), 20)
        self.assertEqual(self.price(0.5), 30)  # Laissez-Faire, or a bare state
        self.assertEqual(self.price(1.0), 40)  # both
        self.assertEqual(self.price(-0.25), 15)  # Interventionism or Dirigiste Policy
        self.assertEqual(self.price(0.25), 25)  # a bare state under Interventionism
        # two laws worked by hand (the review, 2026-11-30): Laissez-Faire, a state holding one of its buildings,
        # Grievance 0; and Interventionism with Dirigiste Policy (one term), a bare state, Grievance 2
        griev = n["te_pa_fv_griev_step"]
        self.assertEqual(self.price(n["te_pa_fv_inv_laissez"]), 30)
        self.assertEqual(self.price(n["te_pa_fv_inv_bare"] + n["te_pa_fv_inv_directed"] + 2 * griev), 29)

    def test_the_terms(self):
        against = flat(block(VA, "te_pa_fv_inv_against"))
        self.assertIn("limit = { scope:te_pa_fv_inv_st ?= { te_pa_gen_fv_inv_holds = no } } add = te_pa_fv_inv_bare",
                      against)
        self.assertIn("limit = { owner = { has_law = law_type:law_laissez_faire } } add = te_pa_fv_inv_laissez",
                      against)
        # the two directing laws sit in different groups, so both can hold: one term, not two
        self.assertEqual(against.count("add = te_pa_fv_inv_directed"), 1)
        self.assertIn("limit = { owner = { te_pa_fv_inv_law_directs = yes } } add = te_pa_fv_inv_directed", against)
        self.assertEqual(laws_in_favor("te_pa_fv_inv_law_directs"), {"law_interventionism", "law_dirigisme"})
        self.assertIn("law_interventionism", vanilla_laws("lawgroup_economic_system"))
        self.assertIn("law_laissez_faire", vanilla_laws("lawgroup_economic_system"))
        self.assertTrue(against.endswith("add = te_pa_fv_griev_against add = te_pa_pv_entr_against"))
        full = flat(block(VA, "te_pa_fv_price_inv_full"))
        self.assertEqual(full, "value = te_pa_fv_inv_against add = 1 min = te_pa_fv_mult_floor "
                               "multiply = te_pa_fv_inv_base multiply = te_pa_fv_law_factor round = yes")
        self.assertEqual(flat(block(VA, "te_pa_fv_price_inv")),
                         "value = te_pa_fv_price_inv_full min = te_pa_fv_price_least max = te_pa_favor_max")
        # the hover's lines, one a term, the law by name
        terms = flat(block(FX, "te_pa_fv_req_inv"))
        for key in ("te_pa_fv_inv_t_base_tt", "te_pa_fv_inv_t_bare_tt", "te_pa_fv_inv_t_laissez_tt",
                    "te_pa_fv_inv_t_interv_tt", "te_pa_fv_inv_t_dirigiste_tt"):
            self.assertIn(key, terms)
        self.assertIn("te_pa_fv_cap_tt = { REQ = inv }", terms)
        strings = loc()
        self.assertIn("GetActiveLawFromGroup('lawgroup_economic_system')", strings["te_pa_fv_inv_t_laissez_tt"])
        self.assertIn("GetActiveLawFromGroup('lawgroup_antitrust')", strings["te_pa_fv_inv_t_dirigiste_tt"])


def laws_in_favor(trigger: str) -> set:
    return set(re.findall(r"has_law = law_type:(\w+)", block(TR, trigger)))


class PeacePriceTest(unittest.TestCase):
    """§ 2: base 15; +0.5 Paternalism below 0; +0.5 where strikebreaking is lawful and open, -0.25 where it is done only
    in secret or a court bars the firm; greyed where none is possible."""

    def test_every_labour_associations_law_has_one_place(self):
        group = vanilla_laws("lawgroup_labour_associations")
        self.assertEqual(len(group), 6)
        open_, secret, barred = (laws_in("te_pa_sb_open_law"), laws_in("te_pa_sb_secret_law"),
                                 laws_in("te_pa_sb_barred_law"))
        self.assertEqual(open_ | secret | barred, group)
        self.assertEqual(len(open_) + len(secret) + len(barred), len(group))
        self.assertIn("law_corporatized_unions", barred)

    def test_the_numbers_and_terms(self):
        n = numbers()
        self.assertEqual((n["te_pa_fv_peace_base"], n["te_pa_fv_peace_years"]), (15, 5))
        self.assertEqual((n["te_pa_fv_peace_patern"], n["te_pa_fv_peace_lawful"], n["te_pa_fv_peace_forbidden"]),
                         (0.5, 0.5, -0.25))
        against = flat(block(VA, "te_pa_fv_peace_against"))
        self.assertIn("limit = { te_pa_v_patern < 0 } add = te_pa_fv_peace_patern", against)
        # the law's term once: a court's bar, else the open law, else the secret one
        court = against.index("te_pa_fv_peace_court_barred = yes")
        self.assertLess(court, against.index("else_if = { limit = { owner = { te_pa_sb_open_law = yes } }"))
        self.assertLess(against.index("te_pa_sb_open_law"), against.index("te_pa_sb_secret_law"))
        self.assertTrue(against.endswith("add = te_pa_fv_griev_against add = te_pa_pv_entr_against"))

        def price(a):
            return engine_round(max(1 + a, n["te_pa_fv_mult_floor"]) * n["te_pa_fv_peace_base"])
        self.assertEqual(price(0.5 + 0.5), 30)  # an open law and an executive against paternalism
        self.assertEqual(price(0.5), 23)  # 22.5: the engine takes a half up
        self.assertEqual(price(-0.25), 11)  # Right to Associate, or a court's bar: 11.25
        self.assertEqual(price(0.5 - 0.25), 19)  # 18.75
        # Combination Acts, Paternalism below 0, Grievance 3: 34.5
        self.assertEqual(price(n["te_pa_fv_peace_lawful"] + n["te_pa_fv_peace_patern"] + 3 * n["te_pa_fv_griev_step"]), 35)

    def test_greyed_where_no_strike_can_be_broken(self):
        row = flat(block(TR, "te_pa_fv_can_peace_row"))
        self.assertIn("text = te_pa_fv_peace_law_tt te_pa_sb_barred_law = no", row)
        self.assertIn("te_pa_fv_owned_ok = yes", row)
        self.assertIn("te_pa_arbitrated = no", row)
        self.assertIn("te_pa_can_afford = { AMOUNT = te_pa_welfare_cost_value }", row)
        self.assertIn("te_pa_fv_affords = { PRICE = te_pa_fv_price_peace }", row)
        strings = loc()
        self.assertIn("GetActiveLawFromGroup('lawgroup_labour_associations')", strings["te_pa_fv_peace_law_tt"])
        for key in ("te_pa_fv_peace_t_open_tt", "te_pa_fv_peace_t_secret_tt"):
            self.assertIn("GetActiveLawFromGroup('lawgroup_labour_associations')", strings[key])


class InvestHereTest(unittest.TestCase):
    """§ 1's build: the request, the pulse, the ends."""

    def test_the_request(self):
        req = flat(block(FX, "te_pa_fv_req_inv"))
        self.assertIn("te_pa_fv_pay = { REQ = inv }", req)
        # the self-check arms before the state is marked (a mark already there is another firm's)
        self.assertLess(req.index("NOT = { has_global_variable = te_pa_sc_fv_inv_done }"), req.index("te_pa_fv_inv_mark = yes"))
        self.assertIn("text = te_pa_fv_inv_does_tt set_variable = { name = te_pa_fv_inv_state value = "
                      "scope:te_pa_fv_inv_st } set_variable = { name = te_pa_fv_inv_until value = "
                      "te_pa_fv_inv_until_value }", req)
        self.assertIn("te_pa_fv_req_line = { VERB = 245 }", req)
        self.assertEqual(flat(block(VA, "te_pa_fv_inv_until_value")),
                         "value = te_pa_fv_inv_years multiply = 12 add = te_history_month_index")
        # one request of a kind at a time: the term is the wait, and none is open while one runs
        self.assertIn("te_pa_fv_investing = no", flat(block(TR, "te_pa_fv_inv_open")))
        self.assertIn("text = te_pa_fv_inv_already_tt scope:te_pa_fv_inv_firm ?= { te_pa_fv_investing = no }",
                      flat(block(TR, "te_pa_fv_can_inv_line")))
        self.assertEqual(flat(block(TR, "te_pa_fv_investing")), "te_pa_fv_v_inv_until > te_history_month_index")

    def test_the_pull_has_one_refresh_site_and_never_doubles(self):
        pulse = block(ABROAD, "te_pa_cn_state_monthly")
        hook = pulse.index("te_pa_fv_inv_state_monthly = yes")
        self.assertLess(pulse.index("te_pa_cn_mult_write = { N = 2 }"), hook)
        self.assertLess(hook, pulse.index("te_pa_st_post_str"))
        walk = flat(block(FX, "te_pa_fv_inv_state_monthly"))
        # no slot here: the slots' block did not clear, so this one does, before it writes
        self.assertRegex(walk, r"limit = \{ NOT = \{ has_variable = te_pa_c1_str \} NOT = \{ has_variable = "
                               r"te_pa_c2_str \} \} te_pa_gen_cn_pull_clear = yes")
        self.assertLess(walk.index("te_pa_gen_cn_pull_clear = yes"), walk.index("te_pa_gen_cn_pull_add"))
        self.assertIn("limit = { te_pa_fv_inv_pulls_here = yes } te_pa_gen_ver_firm = yes", walk)
        # its own drawing concession here stands for it
        self.assertIn("limit = { te_pa_fv_inv_own_slot_draws = yes } set_variable = { name = te_pa_st_ih_slot", walk)
        self.assertIn("else = { set_variable = { name = te_pa_st_ih_type value = scope:te_pa_ih_firm.var:te_pa_g_type }"
                      " te_pa_gen_cn_pull_add = { T = te_pa_st_ih_type V = te_pa_fv_inv_pull_value } "
                      "remove_variable = te_pa_st_ih_type }", walk)
        own = flat(block(TR, "te_pa_fv_inv_own_slot_draws"))
        for n in (1, 2):
            self.assertIn(f"var:te_pa_c{n}_firm ?= scope:te_pa_ih_firm te_pa_cn_draws = {{ N = {n} }}", own)
        # the pulse reads the term, the state and the law itself, so the pull never outlives an end
        here = flat(block(TR, "te_pa_fv_inv_pulls_here"))
        self.assertEqual(here, "te_pa_fv_investing = yes var:te_pa_fv_inv_state ?= scope:te_pa_ih_st "
                               "owner = { te_pa_private_ownership_ended = no }")
        self.assertIn("owner ?= { every_company", walk)
        self.assertIn("limit = { var:te_pa_st_ih_n ?= 0 } te_pa_drop = { VAR = te_pa_st_ih } te_pa_drop = { VAR = te_pa_st_ih_n }",
                      walk)
        # the concession's own caller passes its slot's type and pull
        self.assertIn("te_pa_gen_cn_pull_add = { T = te_pa_c$N$_type V = te_pa_cn_pull_value }",
                      block(ABROAD, "te_pa_cn_mult_write"))
        self.assertEqual(flat(block(VA, "te_pa_fv_inv_pull_value")),
                         "value = te_pa_cn_pull_full multiply = te_pa_fv_inv_pull_mult")
        self.assertEqual(numbers()["te_pa_fv_inv_pull_mult"], 0.5)

    def test_the_generated_readings(self):
        gen = read(GEN_TR)
        could = flat(block(GEN_TR, "te_pa_gen_fv_inv_could"))
        holds = flat(block(GEN_TR, "te_pa_gen_fv_inv_holds"))
        self.assertGreater(could.count("scope:te_pa_fv_inv_firm = { var:te_pa_g_type ?="), 300)
        self.assertEqual(could.count("var:te_pa_g_type ?="), holds.count("var:te_pa_g_type ?="))
        self.assertNotIn("has_building", could)
        self.assertNotIn("can_construct_building", holds)
        # a resource only for a building that stands on one
        self.assertIn("has_potential_resource = building_iron_mine", holds)
        self.assertIn("has_potential_resource = building_wheat_farm", holds)
        self.assertNotIn("has_potential_resource = building_steel_mill", holds)
        self.assertNotIn("has_potential_resource = building_port", holds)
        self.assertIn("te_pa_gen_fv_inv_could", gen)
        # the four arts and entertainment types draw nothing: no Invest Here from them
        self.assertIn("NOT = { te_pa_gen_cn_type_drawless = { VAR = te_pa_g_type } }",
                      flat(block(TR, "te_pa_fv_inv_could")))

    def test_the_resource_groups_are_vanillas(self):
        import sys
        sys.path.insert(0, str(ROOT / "scripts" / "generators"))
        import private_actors_config as cfg
        groups = json.loads((ROOT / "vanilla_parsed/common/building_groups.json").read_text(encoding="utf-8"))
        resource = {k for k, v in groups.items() if isinstance(v, list) and isinstance(v[1], dict)
                    and (v[1].get("capped_by_resources") == ["=", "yes"] or v[1].get("land_usage") == ["=", "rural"])}
        self.assertEqual(set(cfg.RESOURCE_GROUPS), resource)

    def test_the_ends(self):
        quarter = flat(block(FX, "te_pa_fv_firm_quarter"))
        self.assertLess(quarter.index("te_pa_fv_inv_end = { VERB = 248 }"), quarter.index("VERB = 247"))
        self.assertLess(quarter.index("VERB = 247"), quarter.index("VERB = 246"))
        self.assertIn("NOT = { var:te_pa_fv_inv_state ?= { owner ?= scope:te_pa_home } }", quarter)
        self.assertLess(quarter.index("te_pa_fv_peace_end = { VERB = 251 }"), quarter.index("VERB = 250"))
        self.assertIn("te_pa_fv_inv_end = { VERB = 248 }", flat(block(FX, "te_pa_fv_firm_quarter")))
        end = flat(block(FX, "te_pa_fv_inv_end"))
        self.assertIn("te_pa_drop = { VAR = te_pa_fv_inv_until } te_pa_drop = { VAR = te_pa_fv_inv_state }", end)
        # no refund: no Favor moves at an end
        for name in ("te_pa_fv_inv_end", "te_pa_fv_peace_end", "te_pa_fv_firm_quarter"):
            self.assertNotIn("te_pa_favor_set", block(FX, name))


class StateCardTest(unittest.TestCase):
    """§ 1's button: the state's own card, a line a firm, made at the click."""

    def test_the_list_is_made_at_the_click_only(self):
        open_ = flat(block(FX, "te_pa_fv_inv_list_open"))
        self.assertTrue(open_.startswith("set_variable = te_pa_ih_click if = { limit = { has_variable = "
                                         "te_pa_ih_click } remove_variable = te_pa_ih_click"))
        self.assertIn("create_container = { tags = { te_pa_fv_inv } parent = scope:te_pa_fv_inv_st "
                      "save_scope_as = te_pa_ih_new }", open_)
        # Invest Here is the list's kind 1 (P3's holdings on request are 2 to 5, te_pa_hreq_effects.txt)
        self.assertIn("AND = { root = { var:te_pa_hr_k ?= 1 } te_pa_fv_inv_could = yes }", open_)
        clear = flat(block(FX, "te_pa_fv_inv_list_clear"))
        self.assertIn("every_in_list = { list = te_pa_ih_gone destroy_container = yes }", clear)
        rows = flat(block(FX, "te_pa_fv_inv_rows_clear"))
        self.assertLess(rows.index("add_to_temporary_list = te_pa_ih_gone"), rows.index("clear_variable_list"))
        # Invest Here's own states (and since P3 the holding requests' states); no per-frame walk of the firms (no
        # is_valid on the list's button)
        sgui = flat(block(SGUIS, "te_pa_fv_inv_list_sgui"))
        self.assertIn("is_shown = { te_pa_hr_section_shown = yes }", sgui)
        self.assertIn("te_pa_fv_inv_list_shown = yes", flat(block(HTR, "te_pa_hr_section_shown")))
        self.assertNotRegex(sgui, r"(?<!ai_)is_valid")
        self.assertIn("owner = root", flat(block(TR, "te_pa_fv_inv_list_shown")))
        self.assertIn("te_pa_fv_inv_on > 0", flat(block(TR, "te_pa_fv_inv_list_shown")))
        self.assertIn("has_variable = te_pa_ih_open", flat(block(CORE, "te_pa_monthly")))

    def test_the_card(self):
        gui = read(STATE_GUI)
        card = gui[gui.index("type te_state_pa_card = flowcontainer {"):gui.index("type te_state_pa_inv = ")]
        self.assertIn("te_state_pa_inv = {}", card)
        self.assertIn("GetScriptedGui('te_pa_fv_inv_list_sgui').IsShown", card.splitlines()[1])
        inv = gui[gui.index("type te_state_pa_inv = "):gui.index("type te_state_pa_line = ")]
        self.assertIn("ObjectsEqual( State.GetOwner, GetPlayer.Self )", inv)
        self.assertIn("Not( GetMetaPlayer.IsObserver )", inv)
        self.assertIn("AddScope( 'te_pa_ih_line', ScriptContainer.MakeScope )", inv)
        self.assertIn("datamodel = \"[State.MakeScope.GetList('te_pa_st_ih_rows')]\"", inv)
        self.assertIn("tooltip = \"te_pa_fv_inv_btn_tt\"", inv)
        # 28 + 6 + 236 + 4 + 236 = 510; 270 + 4 + 236 = 510
        line = inv[inv.index("type te_state_pa_inv_line"):]
        self.assertEqual([int(w) for w in re.findall(r"size = \{ (\d+) 28 \}", line)][:5], [28, 28, 6, 236, 4])
        self.assertIn("size = { 270 28 }", inv)

    def test_the_row_button_gives_its_reasons(self):
        line = flat(block(TR, "te_pa_fv_can_inv_line"))
        for key in ("te_pa_posture_ours_tt", "te_pa_fv_inv_state_ours_tt", "te_pa_fv_inv_could_tt",
                    "te_pa_fv_inv_already_tt", "te_pa_fv_affords_tt"):
            self.assertIn(f"text = {key}", line)
        self.assertIn("te_pa_fv_owned_ok = yes", line)
        self.assertIn("var:te_pa_ih_firm ?= { save_temporary_scope_as = te_pa_fv_inv_firm }", line)
        strings = loc()
        self.assertIn("ScriptedGui.IsValidTooltip", strings["te_pa_fv_inv_btn_tt"])
        self.assertIn("ScriptedGui.ExecuteTooltip", strings["te_pa_fv_inv_btn_tt"])
        self.assertIn("te_pa_fv_act_price_inv", strings["te_pa_fv_pay_inv_tt"])


class KeepThePeaceTest(unittest.TestCase):
    """§ 2's build: the welfare spend, the one gate the strikebreaking verbs read, the town."""

    def test_the_request(self):
        req = flat(block(FX, "te_pa_fv_req_peace"))
        self.assertIn("te_pa_fv_pay = { REQ = peace }", req)
        self.assertIn("text = te_pa_fv_peace_does_tt set_variable = { name = te_pa_fv_peace_until value = "
                      "te_pa_fv_peace_until_value }", req)
        self.assertIn("te_pa_fv_req_line = { VERB = 249 }", req)
        self.assertIn("text = te_pa_fv_peace_welfare_tt set_variable = te_pa_fv_click if = { limit = { has_variable = "
                      "te_pa_fv_click } remove_variable = te_pa_fv_click te_pa_do_welfare = yes }", req)
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_welfare_cost_value USE = labor }",
                      flat(block(WF_FX, "te_pa_do_welfare")))
        self.assertEqual(flat(block(TR, "te_pa_fv_keeps_peace")), "te_pa_fv_v_peace_until > te_history_month_index")
        self.assertEqual(flat(block(TR, "te_pa_fv_peace_free")), "te_pa_fv_keeps_peace = no")

    def test_no_strike_broken_and_no_harsh_town(self):
        self.assertIn("te_pa_fv_peace_free = yes", flat(block(WF_TR, "te_pa_can_strikebreak_but_money")))
        # the review's finding 3: past the debt's drop, nothing runs in the term (no town founded, hardened or grown,
        # and a harsh town's welfare turns kept)
        town = parse(WF_FX)["te_pa_town_from_strikebreak"][1]
        self.assertEqual([k for k, _ in items(town)], ["te_pa_drop", "if"])
        self.assertEqual(dict(items(town))["te_pa_drop"], {"VAR": ("=", "te_pa_sb_town_owed")})
        gate = dict(items(dict(items(town))["if"]))
        self.assertEqual(gate["limit"], {"te_pa_fv_peace_free": ("=", "yes")})
        inner = flat(block(WF_FX, "te_pa_town_from_strikebreak"))
        inner = inner[inner.index("limit = { te_pa_fv_peace_free = yes }"):]
        # step 3 of the holding requests: a town it holds is hardened and grown by te_pa_town_grow_strikebreak, called
        # only inside the gate
        self.assertEqual((Path(__file__).resolve().parent / WF_FX).read_text(encoding="utf-8-sig")
                         .count("te_pa_town_grow_strikebreak = yes"), 2)
        self.assertIn("te_pa_town_grow_strikebreak = yes", inner)
        inner += " " + flat(block(WF_FX, "te_pa_town_grow_strikebreak"))
        for verb in ("te_pa_town_make_harsh = yes te_pa_ledger_firm = { VERB = 66 }",
                     "te_pa_town_make_harsh = yes te_pa_town_found = { VERB = 65 }",
                     "te_pa_drop = { VAR = te_pa_town_welfare_n }",
                     "set_variable = { name = te_pa_town value = te_pa_town_after_verb }"):
            self.assertIn(verb, inner)
        self.assertEqual(inner.count("te_pa_fv_peace_free"), 1)
        # the strikebreaking verbs all read te_pa_can_strikebreak: the open turn and the secret one alike
        self.assertIn("te_pa_can_strikebreak_but_money = yes", flat(block(WF_TR, "te_pa_can_strikebreak")))
        # closed to strikebreaking, its turn gives welfare where it can pay
        self.assertIn("te_pa_can_strikebreak = no", flat(block(WF_TR, "te_pa_can_welfare_but_money")))

    def test_offered_as_the_design_says(self):
        open_ = flat(block(TR, "te_pa_fv_peace_open"))
        for part in ("te_pa_seat_at_root = yes", "te_pa_sb_barred_law = no",
                     "te_pa_can_afford = { AMOUNT = te_pa_welfare_cost_value }", "te_pa_arbitrated = no",
                     "te_pa_fv_keeps_peace = no", "te_pa_private_ownership_ended = no"):
            self.assertIn(part, open_)


class AITest(unittest.TestCase):
    """F4 for the two: the same effects, no is_ai in a rule, Invest Here rarely, Keep the Peace before troops."""

    def test_the_hooks(self):
        ai = flat(block(FX, "te_pa_fv_ai_quarter"))
        self.assertLess(ai.index("te_pa_fv_req_gov = yes"), ai.index("te_pa_fv_ai_inv = yes"))
        self.assertLess(ai.index("te_pa_fv_ai_inv = yes"), ai.rindex("clear_saved_scope = te_pa_act_firm"))
        wf = flat(block(WF_FX, "te_pa_wf_ai_quarter"))
        self.assertTrue(wf.startswith("if = { limit = { is_ai = yes } te_pa_fv_ai_peace = yes every_company"))

    def test_invest_here_is_rare(self):
        n = numbers()
        # 45 since 2026-12-01 (60 before: no firm of the 1900 run reached it, the highest 41)
        self.assertEqual((n["te_pa_fv_ai_inv_favor"], n["te_pa_fv_ai_calm_months"]), (45, 12))
        inv = flat(block(FX, "te_pa_fv_ai_inv"))
        self.assertTrue(inv.startswith("if = { limit = { exists = scope:te_pa_act_firm } set_variable = { name = "
                                       "te_pa_ai_fv_last"))
        self.assertIn("te_pa_fv_ai_since >= te_pa_fv_ai_calm_months", inv)
        self.assertIn("capital = { save_scope_as = te_pa_fv_inv_st }", inv)
        self.assertIn("order_by = te_pa_v_fv", inv)
        self.assertIn("name = te_pa_fv_why value = 245", inv)
        self.assertIn("te_pa_fv_req_inv = yes", inv)
        ok = flat(block(TR, "te_pa_fv_ai_inv_ok"))
        self.assertTrue(ok.startswith("te_pa_v_fv >= te_pa_fv_ai_inv_favor te_pa_fv_inv_open = yes"))

    def test_keep_the_peace_before_troops(self):
        peace = flat(block(FX, "te_pa_fv_ai_peace"))
        self.assertIn("order_by = te_pa_gen_seat_own_levels", peace)
        self.assertIn("name = te_pa_fv_why value = 246", peace)
        self.assertIn("set_variable = { name = te_pa_wf_ai_done value = 1 }", peace)
        self.assertIn("te_pa_fv_ai_since > 0", peace)
        self.assertTrue(flat(block(TR, "te_pa_fv_ai_peace_ok")).startswith("te_pa_wf_ai_target = yes"))

    def test_no_is_ai_in_a_rule(self):
        for rel, names in ((FX, NEW_FX), (TR, NEW_TR)):
            for name in names:
                with self.subTest(name=name):
                    self.assertNotIn("is_ai", block(rel, name))


class RuleClearAndSurfacesTest(unittest.TestCase):

    def test_the_rule_off_and_on(self):
        core = read(CORE)
        teardown = flat(code(core[core.index("te_pa_fv_teardown = yes") + len("te_pa_fv_teardown = yes"):]))
        self.assertTrue(teardown.startswith("if = { limit = { has_global_variable_list = te_pa_ih_states } "
                                            "every_in_global_list = { variable = te_pa_ih_states"))
        self.assertIn("te_pa_fv_req2_resume = yes", flat(block(CORE, "te_pa_resume")))
        resume = flat(block(FX, "te_pa_fv_req2_resume"))
        for var in ("te_pa_fv_inv_until", "te_pa_fv_peace_until"):
            self.assertIn(f"te_pa_month_shift = {{ VAR = {var} }}", resume)
        down = flat(block(CORE, "te_pa_teardown"))
        self.assertIn("every_in_global_list = { variable = te_pa_ih_states te_pa_gen_cn_pull_clear = yes }", down)
        self.assertIn("te_pa_fv_inv_list_clear = yes", down)

    def test_the_clear_and_the_row(self):
        clear = flat(block(FX, "te_pa_favor_clear"))
        sync = flat(block(CORE, "te_pa_row_sync")) if "te_pa_row_sync = {" in read(CORE) else read(CORE)
        for var in ("te_pa_fv_inv_state", "te_pa_fv_inv_until", "te_pa_fv_peace_until"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", clear)
            self.assertIn(f"FROM = {var} TO = te_pa_r_{var[6:]}", sync)

    def test_the_favors_card(self):
        gui = pa_gui(ROOT)
        card = gui[gui.index("type te_pa_page_favors"):gui.index("type te_pa_page_firm")]
        self.assertIn("GetScriptedGui('te_pa_fv_peace_sgui')", card)
        self.assertIn("te_pa_fv_row_inv_left", card)
        self.assertIn("te_pa_fv_row_peace_left", card)
        sgui = flat(block(SGUIS, "te_pa_fv_peace_sgui"))
        self.assertIn("is_valid = { te_pa_fv_can_peace_row = yes }", sgui)
        self.assertIn("ai_is_valid = { always = no }", sgui)

    def test_every_key_has_loc(self):
        strings = loc()
        keys = set()
        for rel, name in [(FX, n) for n in NEW_FX] + [(TR, n) for n in NEW_TR] + list(HOSTS):
            body = code(block(rel, name))
            keys |= set(re.findall(r"custom_tooltip = (\w+)", body))
            keys |= set(re.findall(r"text = (\w+)", body))
        keys |= {"te_pa_fv_pay_inv_tt", "te_pa_fv_pay_peace_tt", "te_pa_fv_inv_list_does_tt"}
        gui = pa_gui(ROOT) + read(STATE_GUI)
        keys |= {k for k in re.findall(r'(?:text|tooltip) = "(te_(?:pa_fv|state_pa_inv)\w*)"', gui)}
        self.assertGreater(len(keys), 30)
        for key in sorted(keys):
            with self.subTest(key=key):
                self.assertIn(key, strings)
        for n in range(245, 252):
            self.assertIn(f"te_pa_ledger_verb_{n}", strings)
            self.assertIn(f"localization_key = te_pa_ledger_verb_{n}", read(CUSTOM_LOC))


class TownEmploymentTest(unittest.TestCase):
    """§ 3: +20 x min(share / 0.5, 1), share the firm's levels in the state its town stands in over that state's
    levels: the seat's share for a town at its seat, as before; its share where it stands for a town elsewhere (P3, the
    holding requests' design § 3.8)."""

    def test_the_term(self):
        n = numbers(WF_VA)
        self.assertEqual((n["te_pa_town_employ_max"], n["te_pa_town_employ_full"]), (20, 0.5))
        value = flat(block(WF_VA, "te_pa_town_employ_value"))
        self.assertEqual(value, "value = te_pa_gen_town_own_levels divide = { value = te_pa_town_st_levels min = 1 } "
                                "divide = te_pa_town_employ_full min = 0 max = 1 multiply = te_pa_town_employ_max")
        # the town's state counted as Standing counts the seat (te_pa_sn_seat_levels), so a town at its seat reads
        # what it read before: the same walk, the same buildings left out, on the town's state for the seat
        town_levels = flat(block(WF_VA, "te_pa_town_st_levels"))
        seat_levels = flat(block("common/script_values/te_pa_core_values.txt", "te_pa_sn_seat_levels"))
        self.assertEqual(town_levels.replace("var:te_pa_town_state ?=", "var:te_pa_seat ?="), seat_levels)
        gen = read("common/script_values/te_pa_gen_values.txt")
        own = gen[gen.index("te_pa_gen_seat_own_levels = {"):]
        own = own[:own.index("\n}") + 2]
        town = gen[gen.index("te_pa_gen_town_own_levels = {"):]
        town = town[:town.index("\n}") + 2]
        self.assertEqual(town.replace("var:te_pa_town_state ?=", "var:te_pa_seat ?=").replace("te_pa_gen_town_own",
                                                                                               "te_pa_gen_seat_own"),
                         own)
        # the ceiling is its bare ceiling less its rivals' pressure (issue #2160, te_pa_rv_cut_town); the term is one of
        # the bare ceiling's terms (U3), and the law's cap takes what the others, the term included, bring above it, so
        # a capped harsh town stays capped
        self.assertEqual(flat(block(WF_VA, "te_pa_town_ceiling_value")),
                         "value = te_pa_town_ceiling_bare subtract = te_pa_rv_cut_town")
        self.assertEqual(flat(block(WF_VA, "te_pa_ct_town_employ_value")), "value = te_pa_v_town_emp")
        self.assertIn("add = te_pa_ct_town_employ_value", flat(block(WF_VA, "te_pa_ct_town_raw")))
        law = flat(block(WF_VA, "te_pa_ct_town_law_value"))
        self.assertIn("value = te_pa_town_cap_law subtract = te_pa_ct_town_base_value subtract = "
                      "te_pa_ct_town_posture_value subtract = te_pa_ct_town_employ_value max = 0", law)
        quarter = flat(block(WF_FX, "te_pa_town_quarter"))
        self.assertLess(quarter.index("name = te_pa_town_emp value = te_pa_town_employ_value"),
                        quarter.index("te_pa_strength_step = { H = town }"))
        # written for every town, wherever it stands (the holding requests' review, finding 5): no test of the seat
        self.assertNotIn("te_pa_town_seat_t", quarter)
        self.assertNotRegex(quarter, r"\?= var:")
        self.assertIn("te_pa_drop = { VAR = te_pa_town_emp }", flat(block(WF_FX, "te_pa_town_drop")))
        # the hover reads it as the ceiling's employment term (U3), so the row no longer copies te_pa_town_emp itself
        self.assertNotIn("TO = te_pa_r_town_emp", read(CORE))
        self.assertIn("te_pa_r_ct_town_employ", loc()["te_pa_aw_ceil_town_tt"])
        self.assertIn("te_pa_r_ct_town_employ", loc()["te_pa_ct_town_employ"])

    def test_a_worked_example(self):
        def term(own, seat):
            return min(max(own / max(seat, 1) / 0.5, 0), 1) * 20
        self.assertEqual(term(10, 40), 10)
        self.assertEqual(term(20, 40), 20)
        self.assertEqual(term(40, 40), 20)
        self.assertEqual(term(0, 0), 0)


class SelfCheckTest(unittest.TestCase):
    """favor_invest_pull: armed alone on a state, read two months on, a fallback named."""

    def test_the_check(self):
        self.assertIn("te_pa_fv_debug_inv_read = yes", flat(block(DEBUG, "te_pa_debug_monthly")))
        arm = flat(block(FX, "te_pa_fv_req_inv"))
        for part in ("NOT = { has_variable = te_pa_c1_str }", "NOT = { has_variable = te_pa_c2_str }",
                     "NOT = { has_variable = te_pa_st_ih }"):
            self.assertIn(part, arm)
        read_ = block(FX, "te_pa_fv_debug_inv_read")
        self.assertIn("TE_SELF_CHECK OK favor_invest_pull", read_)
        self.assertIn("TE_SELF_CHECK BROKEN favor_invest_pull", read_)
        self.assertIn("te_pa_fv_sc_inv_age >= 2", flat(read_))
        self.assertIn("var:te_pa_st_ih_n ?= 1", flat(read_))
        gen = flat(block(GEN_PULL_VA, "te_pa_gen_fv_inv_pull_read"))
        self.assertTrue(gen.startswith("value = 0 if = { limit = { global_var:te_pa_sc_fv_inv_type ?= "))
        self.assertIn("te_pa_gen_cn_pull_to = { G = bg_agriculture V = $V$ }", read(GEN_PULL_FX))
        self.assertIn("`favor_invest_pull`", read(PLAYTEST))



class ReviewFixesTest(unittest.TestCase):
    """The independent review of 2026-11-30 (PR #2198): what each of its findings fixed, held by structure where the
    parser can read it."""

    def test_no_troops_to_a_firm_keeping_the_peace(self):
        # finding 1: an AI government sends no troops to a firm keeping the peace at its request, in any quarter of the
        # term (it arbitrates instead), and asks no firm whose harsh town it means to break
        wf = parse(WF_TR)
        troops = dict(items(wf["te_pa_wf_ai_troops"][1]))
        self.assertEqual(troops["te_pa_fv_keeps_peace"], "no")
        self.assertEqual(troops["te_pa_sa_can_troops"], "yes")
        # the arbitration branch reads no term, so the firm is still taken up by the third branch
        self.assertNotIn("te_pa_fv_keeps_peace", block(WF_TR, "te_pa_wf_ai_arbitrates"))
        ok = parse(TR)["te_pa_fv_ai_peace_ok"][1]
        self.assertEqual([k for k, _ in items(ok)][:2], ["te_pa_wf_ai_target", "te_pa_wf_ai_breaks"])
        self.assertEqual(dict(items(ok))["te_pa_wf_ai_breaks"], "no")
        # the player's own Send Troops reads no term: a player may still, at the usual Favor cost
        self.assertNotIn("te_pa_fv_keeps_peace", block(WF_TR, "te_pa_sa_can_troops"))
        self.assertNotIn("te_pa_fv_keeps_peace", block(WF_TR, "te_pa_sa_can_troops_row"))
        item = read(PLAYTEST)
        item = item[item.index("375. **An AI government.**"):item.index("376. ")]
        self.assertIn("No troops are sent to a firm keeping the peace, in any quarter of its five years", flat(item))

    def test_the_could_self_check(self):
        # finding 2: favor_invest_could counts at the click, once a game, the holders and those the engine's
        # can_construct_building reads true for; inline in the list's click, so the branch adds no scripted effect
        open_ = flat(block(FX, "te_pa_fv_inv_list_open"))
        marker = open_.index("limit = { has_variable = te_pa_ih_click }")
        start = open_.index("limit = { NOT = { has_global_variable = te_pa_sc_fv_could_done } } "
                            "set_global_variable = { name = te_pa_sc_fv_could_h value = 0 } "
                            "set_global_variable = { name = te_pa_sc_fv_could_c value = 0 }")
        walk = open_.index("every_company")
        holds = open_.index("scope:te_pa_fv_inv_st ?= { te_pa_gen_fv_inv_holds = yes } } "
                            "change_global_variable = { name = te_pa_sc_fv_could_h add = 1 }")
        could = open_.index("limit = { scope:te_pa_fv_inv_st ?= { te_pa_gen_fv_inv_could = yes } } "
                            "change_global_variable = { name = te_pa_sc_fv_could_c add = 1 }")
        ok = open_.index("limit = { global_var:te_pa_sc_fv_could_c > 0 }")
        broken = open_.index("limit = { global_var:te_pa_sc_fv_could_h >= te_pa_fv_sc_could_min }")
        self.assertEqual(sorted([marker, start, walk, holds, could, ok, broken]),
                         [marker, start, walk, holds, could, ok, broken])
        self.assertEqual(open_.count("set_global_variable = { name = te_pa_sc_fv_could_done value = 1 }"), 2)
        self.assertEqual(numbers()["te_pa_fv_sc_could_min"], 3)
        self.assertNotIn("te_pa_fv_debug_could", read(FX))
        body = block(FX, "te_pa_fv_inv_list_open")
        for verdict in ("TE_SELF_CHECK OK favor_invest_could", "TE_SELF_CHECK BROKEN favor_invest_could"):
            line = body[body.index(verdict):]
            line = line[:line.index("\n")]
            self.assertIn("india_values.txt", line)
            self.assertIn("british_dictates.txt", line)
        self.assertIn("Fallback:", body[body.index("TE_SELF_CHECK BROKEN"):])
        self.assertIn("| `favor_invest_could` (pa4's Invest Here) |", read(PLAYTEST))

    def test_the_type_lists_agree(self):
        # finding 9: the firm types Invest Here offers (te_pa_gen_fv_inv_could), less the four that draw nothing, are
        # exactly the types the pull reaches (te_pa_gen_cn_pull_add) and the self-check reads, so no firm pays for a
        # pull that goes nowhere
        could = {int(n) for n in re.findall(r"var:te_pa_g_type \?= (\d+)", block(GEN_TR, "te_pa_gen_fv_inv_could"))}
        holds = {int(n) for n in re.findall(r"var:te_pa_g_type \?= (\d+)", block(GEN_TR, "te_pa_gen_fv_inv_holds"))}
        drawless = {int(n) for n in re.findall(r"\?= (\d+)", block(GEN_TR, "te_pa_gen_cn_type_drawless"))}
        pulled = {int(n) for n in re.findall(r"var:\$T\$ \?= (\d+)", block(GEN_PULL_FX, "te_pa_gen_cn_pull_add"))}
        read_ = {int(n) for n in re.findall(r"te_pa_sc_fv_inv_type \?= (\d+)", block(GEN_PULL_VA, "te_pa_gen_fv_inv_pull_read"))}
        self.assertGreater(len(could), 300)
        self.assertEqual(len(drawless), 4)
        self.assertLessEqual(drawless, could)
        self.assertEqual(could, holds)
        self.assertEqual(could - drawless, pulled)
        self.assertEqual(pulled, read_)

    def test_the_self_check_reads_its_state_through_a_guard(self):
        # finding 5: a state merged away after arming is read through ?=
        read_ = flat(block(FX, "te_pa_fv_debug_inv_read"))
        self.assertNotIn("global_var:te_pa_sc_fv_inv_state = {", read_)
        self.assertEqual(read_.count("global_var:te_pa_sc_fv_inv_state ?= {"), 2)

    def test_the_line_saves_its_scopes_before_the_reasons_that_read_them(self):
        # The review's finding 6 asked for the saves inside the first two reasons. Nothing in vanilla or in the mod
        # saves a scope inside a custom_tooltip and reads it after the block; vanilla saves it bare, before the
        # custom_tooltip that reads it (00_character_interactions.txt, most_desired_law). Were a save inside not to
        # reach, every firm's button would be greyed for good, so the saves stay first and at the top level.
        line = parse(TR)["te_pa_fv_can_inv_line"][1]
        tops = [k for k, _ in items(line)]
        self.assertEqual(tops[0], "scope:te_pa_ih_line")
        self.assertLessEqual(set(tops[1:]), {"custom_tooltip", "te_pa_fv_owned_ok", "trigger_if"})
        flat_line = flat(block(TR, "te_pa_fv_can_inv_line"))
        saves = ("scope:te_pa_ih_line ?= { var:te_pa_ih_firm ?= { save_temporary_scope_as = te_pa_fv_inv_firm } "
                 "var:te_pa_ih_state ?= { save_temporary_scope_as = te_pa_fv_inv_st } }")
        self.assertIn(saves, flat_line)
        self.assertLess(flat_line.index(saves), flat_line.index("custom_tooltip"))
        for reason in re.findall(r"custom_tooltip = \{[^{}]*(?:\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}[^{}]*)*\}", flat_line):
            self.assertNotIn("save_temporary_scope_as", reason)

    def test_the_welfare_text_says_what_the_spend_does(self):
        # finding 7: the spend founds or grows a company town (te_pa_welfare_paid runs te_pa_town_from_welfare), and the
        # welfare in place of strikebreaking is a Labor Peace firm's (only te_pa_act_labor breaks strikes or pays it)
        self.assertIn("clear_saved_scope = te_pa_town_pick", block(WF_FX, "te_pa_welfare_paid"))
        strings = loc()
        self.assertIn("company town", strings["te_pa_fv_peace_welfare_tt"])
        does = strings["te_pa_fv_peace_does_tt"]
        self.assertIn("[concept_te_pa_goal_labor]", does)
        self.assertNotIn("its own turn gives its workers welfare instead", does)
        dispatch = flat(code(read("common/scripted_effects/te_pa_trust_effects.txt")))
        self.assertEqual(dispatch.count("te_pa_note_short = { VERB = welfare }"), 1)
        self.assertTrue(dispatch[:dispatch.index("te_pa_note_short = { VERB = welfare }")].endswith("limit = { var:te_pa_goal ?= 6 } "))

if __name__ == "__main__":
    unittest.main()
