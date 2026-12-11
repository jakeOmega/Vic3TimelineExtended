"""Regional Blocs slice (c3a): a bloc's privileges (plan docs/superpowers/plans/2026-12-10-pa-regional-blocs.md
§ c3). What is pinned:

- the five privileges, their codes and the aims they answer: Fiscal Autonomy (aim 1), Block Grants (aim 2), the
  Regional Veto (aim 3), Regional Control of Officials (aim 4), and the Local Police Charter;
- a unitary country's provincial lobby may hold the Regional Veto alone (the owner, 2026-12-10): every other grant's
  button carries te_rb_pv_not_lobby, and at the bloc's turn the other four lapse (840, 841, 842, 844), before its verb;
- each picker button's ledger code: grant 830 + i, revoke 835 + i, i by fis, blk, rco, veto, lpc;
- the AI grants only the privilege its aim names, only past te_rb_ai_pv_lev Leverage, and never a lobby anything but
  the Veto;
- the privileges feed the holdings' ceilings and Leverage;
- slice c3b's four liabilities, imposed only: their buttons' codes (impose 845 + i, lift 850 + i), each never beside the
  privilege it contradicts both ways, Conditional Grants' and Federal Receivership's bar on Non-Compliance, the
  Receivership's hold on every ceiling and on the Board's and Guard's state effects, Burden's Grievance at the turn;
- slice c3c's Entitled bloc: its Caucus's drag on reforms (te_rb_entitled_caucus, one refresh site, removed before
  added), its demand for a permanent fiscal settlement once in te_rb_ent_ask_years (855), conceded (856) or refused
  (857), a player's by te_pa.6 and an AI's in script, and Receivership taking a settlement back.

Run: .venv/bin/python -m pytest test_rb_grants.py -q
"""

import re
import unittest
from pathlib import Path

from test_rb_blocs import EFFECTS, top_level

ROOT = Path(__file__).resolve().parent
TRIGGERS = ROOT / "common/scripted_triggers/te_rb_triggers.txt"
SGUIS = ROOT / "common/scripted_guis/te_rb_sguis.txt"
HOLD_VALUES = ROOT / "common/script_values/te_rb_hold_values.txt"
IDS = ("fis", "blk", "rco", "veto", "lpc")
AIMS = {1: "fis", 2: "blk", 3: "veto", 4: "rco"}
LAPSE = {"fis": 840, "blk": 841, "rco": 842, "lpc": 844}


class GrantTest(unittest.TestCase):
    def setUp(self):
        self.triggers = top_level(TRIGGERS)
        self.sguis = top_level(SGUIS)
        self.effects = top_level(EFFECTS)
        self.values = top_level(HOLD_VALUES)

    def test_each_aim_is_answered_by_its_privilege(self):
        body = self.triggers["te_rb_aim_granted"]
        for aim, pv in AIMS.items():
            self.assertRegex(body, rf"var:te_rb_aim \?= {aim}\s+has_variable = te_pa_pv_{pv}\b")

    def test_a_lobby_may_be_granted_the_veto_alone(self):
        for pv in IDS:
            body = self.triggers[f"te_rb_pv_can_{pv}_row"]
            self.assertIn("te_rb_act_ours = yes", body)
            self.assertEqual("te_rb_pv_not_lobby = yes" in body, pv != "veto", pv)
            self.assertIn(f"VAR = te_pa_pv_{pv} ", body)
            self.assertIn(f"te_pa_pv_{pv}", self.triggers[f"te_rb_pv_can_un{pv}_row"])

    def test_a_lobby_loses_the_rest_at_its_turn(self):
        body = self.effects["te_rb_pv_lapse_all"]
        self.assertIn("te_rb_unitary_lobby = yes", body)
        self.assertNotIn("te_pa_pv_veto", body)
        for pv, code in LAPSE.items():
            self.assertIn(f"te_rb_pv_lapse = {{ VAR = te_pa_pv_{pv} VERB = {code} }}", body)
        turn = self.effects["te_rb_turn"]
        self.assertLess(turn.index("te_rb_pv_lapse_all"), turn.index("te_rb_verb"))

    def test_buttons_write_their_ledger_codes(self):
        for i, pv in enumerate(IDS):
            grant = self.sguis[f"te_rb_pv_{pv}_grant_sgui"]
            revoke = self.sguis[f"te_rb_pv_{pv}_revoke_sgui"]
            self.assertIn(f"te_rb_pv_can_{pv}_row = yes", grant)
            self.assertIn(f"te_rb_pv_can_un{pv}_row = yes", revoke)
            self.assertIn(f"ID = {pv} VAR = te_pa_pv_{pv} VERB = {830 + i} }}", grant)
            self.assertIn(f"ID = {pv} VAR = te_pa_pv_{pv} VERB = {835 + i} }}", revoke)
            self.assertIn("ai_is_valid = { always = no }", grant)

    def test_the_ai_grants_what_the_aim_names(self):
        body = self.effects["te_rb_pv_ai"]
        self.assertIn("var:te_rb_lev >= te_rb_ai_pv_lev", body)
        self.assertIn("te_rb_aim_granted = no", body)
        grants = re.findall(r"var:te_rb_aim \?= (\d).*?te_rb_pv_grant_set = \{ ID = (\w+)", body, re.S)
        self.assertEqual({int(a): pv for a, pv in grants}, AIMS)
        # Only the Veto comes before the lobby test.
        lobby = body.index("te_rb_unitary_lobby = no")
        self.assertLess(body.index("ID = veto"), lobby)
        for pv in ("fis", "blk", "rco"):
            self.assertGreater(body.index(f"ID = {pv}"), lobby)
        self.assertIn("te_rb_pv_ai = yes", self.effects["te_rb_ai_quarter"])

    def test_privileges_feed_ceilings_and_leverage(self):
        for h in ("rba", "rbd", "rbc", "rbg"):
            self.assertIn(f"te_pa_ct_{h}_pv_value", self.values[f"te_pa_{h}_ceiling_value"])
        self.assertIn("var:te_rb_lev_pv", self.values["te_rb_lev_raw"])
        self.assertIn("te_rb_aim_granted = yes", self.values["te_rb_lev_aim_value"])


LIABS = ("icp", "rcl", "cgr", "rcv")
EXCLUDES = {"icp": "rco", "rcl": "fis"}


class LiabilityTest(unittest.TestCase):
    def setUp(self):
        self.triggers = top_level(TRIGGERS)
        self.sguis = top_level(SGUIS)
        self.effects = top_level(EFFECTS)
        self.values = top_level(HOLD_VALUES)

    def test_buttons_write_their_ledger_codes(self):
        for i, lb in enumerate(LIABS):
            imp = self.sguis[f"te_rb_lb_{lb}_imp_sgui"]
            lift = self.sguis[f"te_rb_lb_{lb}_lift_sgui"]
            self.assertIn(f"te_rb_lb_can_{lb}_imp_row = yes", imp)
            self.assertIn(f"te_rb_lb_can_{lb}_lift_row = yes", lift)
            self.assertIn(f"ID = {lb} VAR = te_pa_pv_{lb} VERB = {845 + i} }}", imp)
            self.assertIn(f"VAR = te_pa_pv_{lb} VERB = {850 + i} }}", lift)

    def test_any_bloc_may_bear_one_and_none_twice(self):
        for lb in LIABS:
            body = self.triggers[f"te_rb_lb_can_{lb}_imp_row"]
            self.assertIn("te_rb_act_ours = yes", body)
            self.assertNotIn("te_rb_pv_not_lobby", body)
            self.assertIn(f"VAR = te_pa_pv_{lb} ", body)

    def test_each_is_never_beside_the_privilege_it_contradicts(self):
        for lb, pv in EXCLUDES.items():
            self.assertIn(f"VAR = te_pa_pv_{pv} ", self.triggers[f"te_rb_lb_can_{lb}_imp_row"])
            self.assertIn(f"VAR = te_pa_pv_{lb} ", self.triggers[f"te_rb_pv_can_{pv}_row"])

    def test_two_bar_non_compliance(self):
        bars = self.triggers["te_rb_lb_bars_mr"]
        self.assertIn("te_pa_pv_cgr", bars)
        self.assertIn("te_pa_pv_rcv", bars)
        self.assertIn("te_rb_lb_bars_mr = no", self.effects["te_rb_verb"])
        # Receivership ends a running one as it is imposed
        self.assertIn("te_pa_drop = { VAR = te_pa_rb_mr_m }", self.effects["te_rb_lb_set"])

    def test_receivership_takes_every_ceiling(self):
        for h in ("rba", "rbd", "rbc", "rbg"):
            body = self.values[f"te_pa_ct_{h}_pv_value"]
            self.assertIn(f"has_variable = te_pa_pv_rcv }} value = 0 subtract = te_pa_ct_{h}_base_value "
                          f"subtract = te_pa_ct_{h}_law_value", body)
        slot = self.effects["te_rb_hold_slot"]
        self.assertEqual(slot.count("NOT = { has_variable = te_pa_pv_rcv }"), 2)

    def test_the_others_take_their_share(self):
        self.assertIn("subtract = te_rb_lb_icp_ceil", self.values["te_pa_ct_rbd_pv_value"])
        self.assertIn("subtract = te_rb_lb_rcl_ceil", self.values["te_pa_ct_rba_pv_value"])
        self.assertIn("subtract = te_rb_lb_cgr_lev", self.values["te_rb_lev_pv_value"])
        self.assertIn("add_modifier = { name = te_rb_lb_rcl_states }", self.effects["te_rb_state_pulse"])

    def test_burden_brings_grievance_at_the_turn(self):
        self.assertIn("te_pa_pv_burden_griev_value", self.effects["te_rb_lb_turn"])
        self.assertIn("te_rb_lb_turn = yes", self.effects["te_rb_turn"])


EVENTS = ROOT / "events/te_pa_pv_events.txt"


class EntitledTest(unittest.TestCase):
    def setUp(self):
        self.triggers = top_level(TRIGGERS)
        self.effects = top_level(EFFECTS)

    def test_entitled_reads_the_line(self):
        self.assertIn("te_pa_gen_pv_entr_value >= te_pa_pv_line", self.triggers["te_rb_entitled"])
        asks = self.triggers["te_rb_ent_asks"]
        for need in ("te_rb_entitled = yes", "NOT = { has_variable = te_rb_fc_perm }",
                     "NOT = { has_variable = te_pa_pv_rcv }", "te_rb_ent_age >= te_rb_ent_ask_months"):
            self.assertIn(need, asks)

    def test_the_caucus_drag_has_one_refresh_site(self):
        hits = [n for n, b in self.effects.items() if "name = te_rb_entitled_caucus" in b]
        self.assertEqual(hits, ["te_rb_drag_refresh"])
        body = self.effects["te_rb_drag_refresh"]
        self.assertLess(body.index("MODIFIER = te_rb_entitled_caucus"), body.index("name = te_rb_entitled_caucus"))
        self.assertIn("MODIFIER = te_rb_entitled_caucus", self.effects["te_rb_teardown"])

    def test_the_demand(self):
        check = self.effects["te_rb_ent_check"]
        self.assertIn("te_rb_ent_asks = yes", check)
        self.assertIn("VERB = 855", check)
        self.assertIn("var:te_rb_lev >= te_rb_ent_ai_lev", check)
        self.assertIn("trigger_event = { id = te_pa.6 }", check)
        self.assertIn("te_rb_ent_check = yes", self.effects["te_rb_turn"])
        self.assertIn("VERB = 856", self.effects["te_rb_ent_concede"])
        self.assertIn("set_variable = { name = te_rb_fc_perm value = 1 }", self.effects["te_rb_ent_concede"])
        self.assertIn("VERB = 857", self.effects["te_rb_ent_refuse"])
        self.assertIn("has_variable = te_rb_fc_perm", self.triggers["te_rb_fc_on"])

    def test_the_event_answers_it(self):
        src = EVENTS.read_text(encoding="utf-8-sig")
        body = src[src.index("te_pa.6 = {"):]
        self.assertIn("te_rb_ent_concede = yes", body)
        self.assertIn("te_rb_ent_refuse = yes", body)
        self.assertIn("te_pa_drop = { VAR = te_rb_ent_ask }", body)

    def test_receivership_takes_a_settlement_back(self):
        self.assertIn("te_pa_drop = { VAR = te_rb_fc_perm }", self.effects["te_rb_lb_set"])



# Eight a side (2026-12-11, docs/superpowers/specs/2026-12-11-rb-grants-eight-design.md): three privileges and four
# liabilities more, their codes in the bloc's room of 764 to 780 (grant 764 + i, revoke 767 + i, the zone's lapse 770,
# impose 773 + i, lift 777 + i), each new liability never beside the privilege it contradicts, both ways.
NEW_PV = ("hrc", "sez", "min")
NEW_LB = ("rap", "apg", "gfd", "ufm")
NEW_EXCLUDES = {"rap": "veto", "apg": "hrc", "gfd": "lpc"}
VALUES = ROOT / "common/script_values/te_rb_values.txt"


class EightASideTest(unittest.TestCase):
    def setUp(self):
        self.triggers = top_level(TRIGGERS)
        self.sguis = top_level(SGUIS)
        self.effects = top_level(EFFECTS)
        self.hold = top_level(HOLD_VALUES)
        self.values = top_level(VALUES)

    def test_buttons_write_their_ledger_codes(self):
        for i, pv in enumerate(NEW_PV):
            self.assertIn(f"ID = {pv} VAR = te_pa_pv_{pv} VERB = {764 + i} }}", self.sguis[f"te_rb_pv_{pv}_grant_sgui"])
            self.assertIn(f"ID = {pv} VAR = te_pa_pv_{pv} VERB = {767 + i} }}", self.sguis[f"te_rb_pv_{pv}_revoke_sgui"])
        for i, lb in enumerate(NEW_LB):
            self.assertIn(f"ID = {lb} VAR = te_pa_pv_{lb} VERB = {773 + i} }}", self.sguis[f"te_rb_lb_{lb}_imp_sgui"])
            self.assertIn(f"VAR = te_pa_pv_{lb} VERB = {777 + i} }}", self.sguis[f"te_rb_lb_{lb}_lift_sgui"])

    def test_a_lobby_may_hold_the_charter_and_the_ministry_but_not_the_zone(self):
        for pv in NEW_PV:
            body = self.triggers[f"te_rb_pv_can_{pv}_row"]
            self.assertEqual("te_rb_pv_not_lobby = yes" in body, pv == "sez", pv)
        lapse = self.effects["te_rb_pv_lapse_all"]
        self.assertIn("te_rb_pv_lapse = { VAR = te_pa_pv_sez VERB = 770 }", lapse)
        self.assertNotIn("te_pa_pv_hrc", lapse)
        self.assertNotIn("te_pa_pv_min", lapse)

    def test_each_new_liability_is_never_beside_its_privilege(self):
        for lb, pv in NEW_EXCLUDES.items():
            self.assertIn(f"VAR = te_pa_pv_{pv} ", self.triggers[f"te_rb_lb_can_{lb}_imp_row"])
            self.assertIn(f"VAR = te_pa_pv_{lb} ", self.triggers[f"te_rb_pv_can_{pv}_row"])

    def test_the_charter_and_the_zone_answer_aims(self):
        body = self.triggers["te_rb_aim_granted"]
        self.assertRegex(body, r"var:te_rb_aim \?= 3\s+has_variable = te_pa_pv_hrc\b")
        self.assertRegex(body, r"var:te_rb_aim \?= 2\s+has_variable = te_pa_pv_sez\b")

    def test_their_effects_reach_the_holdings_and_the_bloc(self):
        self.assertIn("te_pa_pv_hrc", self.hold["te_pa_ct_rba_pv_value"])
        self.assertIn("te_pa_pv_apg", self.hold["te_pa_ct_rba_pv_value"])
        self.assertIn("te_pa_pv_sez", self.hold["te_pa_ct_rbd_pv_value"])
        self.assertIn("te_pa_pv_min", self.hold["te_pa_ct_rbc_pv_value"])
        self.assertIn("te_pa_pv_rap", self.hold["te_pa_ct_rbc_pv_value"])
        self.assertIn("te_pa_pv_gfd", self.hold["te_pa_ct_rbg_pv_value"])
        for lb in ("rap", "apg"):
            self.assertIn(f"te_pa_pv_{lb}", self.hold["te_rb_lev_pv_value"])
        self.assertIn("te_pa_pv_apg", self.values["te_rb_coop_now"])
        self.assertIn("te_rb_pv_min_coop", self.values["te_rb_coop_now"])
        self.assertIn("te_rb_lb_ufm_income", self.values["te_rb_income_year"])
        self.assertIn("add_modifier = { name = te_rb_pv_sez_states }", self.effects["te_rb_state_pulse"])
        self.assertIn("has_variable = te_pa_pv_gfd", self.effects["te_rb_sa_enforce"])
        self.assertIn("te_rb_rl_hr", self.effects["te_rb_coop_one"])


if __name__ == "__main__":
    unittest.main()
