"""Regional Blocs slice (c3a): a bloc's privileges (plan docs/superpowers/plans/2026-12-10-pa-regional-blocs.md
§ c3). What is pinned:

- the five privileges, their codes and the aims they answer: Fiscal Autonomy (aim 1), Block Grants (aim 2), the
  Regional Veto (aim 3), Regional Control of Officials (aim 4), and the Local Police Charter;
- a unitary country's provincial lobby may hold the Regional Veto alone (the owner, 2026-12-10): every other grant's
  button carries te_rb_pv_not_lobby, and at the bloc's turn the other four lapse (840, 841, 842, 844), before its verb;
- each picker button's ledger code: grant 830 + i, revoke 835 + i, i by fis, blk, rco, veto, lpc;
- the AI grants only the privilege its aim names, only past te_rb_ai_pv_lev Leverage, and never a lobby anything but
  the Veto;
- the privileges feed the holdings' ceilings and Leverage.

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


if __name__ == "__main__":
    unittest.main()
