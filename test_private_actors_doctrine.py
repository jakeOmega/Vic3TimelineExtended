"""The posture doctrine (private_actors.md § The State's Actions, "The posture doctrine").

A third standing order: the government picks a doctrine (None, Hands Off, Trust-Busting, National Champions, Corporatist
Bargain or Custom) and each month every firm that follows the standing orders takes the posture its rules give. These
tests pin the rules, the presets, the order of the month, the exceptions and the popup's wiring.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EFFECTS = "common/scripted_effects/te_pa_actions_effects.txt"
TRIGGERS = "common/scripted_triggers/te_pa_actions_triggers.txt"
VALUES = "common/script_values/te_pa_actions_values.txt"
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
CORE = "common/scripted_effects/te_pa_core_effects.txt"
TAB = "gui/te_pa_tab.gui"
LOC_DIR = ROOT / "localization" / "english"


def read(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def block(text: str, name: str) -> str:
    m = re.search(rf"^{re.escape(name)} = \{{", text, re.M)
    if not m:
        raise AssertionError(f"{name} not found")
    depth, i = 0, m.end() - 1
    while True:
        c = text[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[m.start(): i + 1]
        i += 1


def number(text: str, name: str) -> float:
    m = re.search(rf"^{re.escape(name)} = (-?[\d.]+)", text, re.M)
    if not m:
        raise AssertionError(f"{name} not a constant")
    return float(m.group(1))


def loc_keys() -> set:
    keys = set()
    for f in LOC_DIR.glob("*_l_english.yml"):
        keys.update(re.findall(r"^ ([\w.]+):\d* \"", f.read_text(encoding="utf-8-sig"), re.M))
    return keys


class RulesTest(unittest.TestCase):
    def test_restraining_rules_come_first(self):
        month = block(read(EFFECTS), "te_pa_doc_month")
        self.assertLess(month.index("te_pa_doc_restrains = yes"), month.index("te_pa_doc_favors = yes"))
        self.assertIn("te_pa_doc_put = { POSTURE = -1 VERB = 16 }", month)
        self.assertIn("te_pa_doc_put = { POSTURE = 1 VERB = 14 }", month)
        self.assertIn("te_pa_doc_put = { POSTURE = 0 VERB = 15 }", month)

    def test_the_rules_read_the_firm(self):
        trig = read(TRIGGERS)
        restrains = block(trig, "te_pa_doc_restrains")
        for var, read_ in (("te_pa_dr_cartel", "te_pa_holds_cartel = yes"),
                           ("te_pa_dr_big", "te_pa_v_power >= te_pa_doc_big_line"),
                           ("te_pa_dr_marg", "var:te_pa_ig_marginal ?= 1")):
            self.assertIn(var, restrains)
            self.assertIn(read_, restrains)
        favors = block(trig, "te_pa_doc_favors")
        for var, read_ in (("te_pa_dr_champ", "te_pa_v_power >= te_pa_doc_champ_line"),
                           ("te_pa_dr_gov", "var:te_pa_ig_gov ?= 1")):
            self.assertIn(var, favors)
            self.assertIn(read_, favors)

    def test_only_a_player_and_only_followers(self):
        governs = block(read(TRIGGERS), "te_pa_doc_governs")
        self.assertIn("is_ai = no", governs)
        self.assertIn("te_pa_ord_exempt_now = no", governs)
        self.assertIn("NOT = { has_variable = te_pa_doc_hand }", governs)
        self.assertIn("is_ai = no", block(read(EFFECTS), "te_pa_doc_month"))

    def test_a_change_is_marked_and_shown(self):
        put = block(read(EFFECTS), "te_pa_doc_put")
        self.assertIn("NOT = { var:te_pa_posture ?= $POSTURE$ }", put)
        self.assertLess(put.index("clear_saved_scope = te_pa_l_new"), put.index("te_pa_set_posture"))
        self.assertLess(put.index("te_pa_set_posture"), put.index("te_pa_ord_mark = yes"))
        self.assertIn("te_pa_row_sync = yes", put)

    def test_the_month_runs_before_the_other_orders(self):
        core = read(CORE)
        self.assertLess(core.index("te_pa_doc_month = yes"), core.index("te_pa_orders_month = yes"))


class PresetsTest(unittest.TestCase):
    def test_the_presets(self):
        cmd = block(read(EFFECTS), "te_pa_doc_cmd_set")
        values = read(VALUES)
        self.assertEqual(number(values, "te_pa_doc_tb_big"), 40)
        self.assertEqual(number(values, "te_pa_doc_nc_champ"), 30)
        # every preset starts from no rules, then writes its own
        rules = ("te_pa_dr_cartel", "te_pa_dr_big", "te_pa_dr_marg", "te_pa_dr_champ", "te_pa_dr_gov")
        for r in rules:
            self.assertIn(f"te_pa_drop = {{ VAR = {r} }}", cmd)
        tb = cmd[cmd.index("scope:pick = 2"):cmd.index("scope:pick = 3")]
        self.assertIn("te_pa_dr_cartel value = 1", tb)
        self.assertIn("te_pa_dr_big value = te_pa_doc_tb_big", tb)
        nc = cmd[cmd.index("scope:pick = 3"):cmd.index("scope:pick = 4")]
        self.assertIn("te_pa_dr_champ value = te_pa_doc_nc_champ", nc)
        cb = cmd[cmd.index("scope:pick = 4"):]
        self.assertIn("te_pa_dr_gov value = 1", cb)
        self.assertIn("te_pa_dr_marg value = 1", cb)
        # Custom keeps the rules; None lifts the doctrine and the hand marks
        custom = cmd[cmd.index("scope:pick = 5"):cmd.index("else = {")]
        self.assertNotIn("te_pa_drop", custom)
        none = cmd[cmd.index("scope:pick = 0"):cmd.index("scope:pick = 5")]
        self.assertIn("te_pa_drop = { VAR = te_pa_doc }", none)
        self.assertIn("te_pa_drop = { VAR = te_pa_doc_hand }", none)

    def test_a_rule_changed_by_hand_makes_it_custom(self):
        cmd = block(read(EFFECTS), "te_pa_dr_cmd")
        self.assertTrue(cmd.split("\n")[1].strip() == "set_variable = { name = te_pa_doc value = 5 }")
        for op in (1, 2, 3, 10, 11, 12, 13):
            self.assertIn(f"scope:pick = {op}", cmd)
        step = block(read(EFFECTS), "te_pa_dr_step_by")
        self.assertIn("max = te_pa_dr_most", step)
        self.assertIn("min = te_pa_dr_step", step)
        # a step down from the first step drops the rule, read before any write
        self.assertIn("te_pa_dr_big_now <= te_pa_dr_step", cmd)
        self.assertIn("te_pa_dr_champ_now <= te_pa_dr_step", cmd)


class HandTest(unittest.TestCase):
    def test_a_hand_posture_takes_the_firm_out(self):
        cmd = block(read(CORE), "te_pa_cmd_set_posture")
        self.assertLess(cmd.index("te_pa_doc_governs = yes"), cmd.index("te_pa_set_posture"))
        self.assertIn("set_variable = { name = te_pa_doc_hand value = 1 }", cmd)
        sguis = read(SGUIS)
        for x in ("favored", "tolerated", "restrained"):
            self.assertIn("te_pa_posture_doc_hand_tt", block(sguis, f"te_pa_posture_{x}_sgui"))

    def test_follow_hands_it_back(self):
        self.assertIn("te_pa_drop = { VAR = te_pa_doc_hand }", block(read(EFFECTS), "te_pa_ord_cmd_follow"))
        self.assertIn("te_pa_doc_hand_now = yes", block(read(TRIGGERS), "te_pa_ord_follow_row"))
        self.assertIn("te_pa_doc_hand_now = yes", block(read(VALUES), "te_pa_ord_row_exempt"))


class PopupTest(unittest.TestCase):
    def test_the_popup_is_mounted_and_opened(self):
        self.assertIn("te_pa_doc_popup = {}", read("gui/te_popups.gui"))
        tab = read(TAB)
        self.assertIn("GetVariableSystem.Set( 'te_popup', 'pa_doctrine' )", tab)
        self.assertIn("GetVariableSystem.HasValue('te_popup', 'pa_doctrine')", tab)

    def test_every_choice_and_op_has_a_control(self):
        tab = read(TAB)
        doc = tab[tab.index("type te_pa_doc_popup"):]
        for n in range(6):
            self.assertIn(f"ScriptedGui.Execute( GuiScope.SetRoot( GetPlayer.MakeScope )"
                          f".AddScope( 'pick', MakeScopeValue( '(CFixedPoint){n}' ) ).End )", doc)
        self.assertEqual(doc.count("datacontext = \"[GetScriptedGui('te_pa_doc_sgui')]\""), 12)
        for op in (1, 2, 3):
            self.assertIn(f"GetScriptedGui('te_pa_dr_sgui').Execute( GuiScope.SetRoot( GetPlayer.MakeScope )"
                          f".AddScope( 'pick', MakeScopeValue( '(CFixedPoint){op}' ) ).End )", doc)
        for op in (10, 11, 12, 13):
            self.assertIn(f"ScriptedGui.Execute( GuiScope.SetRoot( GetPlayer.MakeScope )"
                          f".AddScope( 'pick', MakeScopeValue( '(CFixedPoint){op}' ) ).End )", doc)

    def test_never_the_ais(self):
        sguis = read(SGUIS)
        for name in ("te_pa_doc_sgui", "te_pa_dr_sgui"):
            self.assertIn("ai_is_valid = { always = no }", block(sguis, name))

    def test_the_text_is_there(self):
        keys = loc_keys()
        tab = read(TAB)
        doc = tab[tab.index("type te_pa_doc_choice"):tab.index("type te_private_actors_help_popup")]
        used = set(re.findall(r'"(te_pa_d[or]_\w+)"', doc))
        used |= set(re.findall(r"'(te_pa_d[or]_\w+)'", doc)) - {"te_pa_doc_sgui", "te_pa_dr_sgui", "te_pa_doc_now",
                                                               "te_pa_dr_big_now", "te_pa_dr_champ_now"}
        self.assertTrue(used)
        for k in sorted(used):
            self.assertIn(k, keys, k)
        custom = block(read("common/customizable_localization/te_pa_custom_loc.txt"), "te_pa_doc_name")
        for k in re.findall(r"localization_key = (\w+)", custom):
            self.assertIn(k, keys, k)



class PetitionSwitchTest(unittest.TestCase):
    """The owner's call of 2026-12-19: the doctrine may also answer petitions, as an opt-in switch, off by default."""

    MOVES = "common/scripted_effects/te_pa_moves_effects.txt"

    def test_the_switch_needs_the_doctrine_to_govern(self):
        t = block(read(TRIGGERS), "te_pa_doc_answers")
        self.assertIn("owner = { has_variable = te_pa_doc_pt }", t)
        self.assertIn("te_pa_doc_governs = yes", t)

    def test_the_end_asks_the_player_only_without_it(self):
        close = block(read(self.MOVES), "te_pa_move_close")
        self.assertRegex(close, r"is_ai = no\s*scope:te_pa_mv_firm = \{ te_pa_doc_answers = no \}\s*\}\s*"
                                r"trigger_event = \{ id = \$EVENT\$ popup = yes \}")
        ai = close[close.index("else = {"):]
        self.assertIn("te_pa_move_ai_answer = { KIND = $KIND$ }", ai)
        self.assertIn("post_notification = te_pa_move_doc_answered", ai)

    def test_the_switch_is_no_rule(self):
        sgui = block(read(SGUIS), "te_pa_doc_pt_sgui")
        self.assertIn("te_pa_dr_flip = { VAR = te_pa_doc_pt }", sgui)
        self.assertNotIn("te_pa_doc value", sgui)
        self.assertIn("ai_is_valid = { always = no }", sgui)
        self.assertIn("GetScriptedGui('te_pa_doc_pt_sgui')", read(TAB))

    def test_off_by_default(self):
        for rel in ("common/history", "common/on_actions", "events"):
            for f in (ROOT / rel).rglob("*.txt"):
                self.assertNotIn("name = te_pa_doc_pt ", f.read_text(encoding="utf-8-sig", errors="ignore"), f)

    def test_its_text_is_there(self):
        keys = loc_keys()
        for k in ("te_pa_doc_pop_pt", "te_pa_doc_pt", "te_pa_doc_pt_tt", "te_pa_doc_pt_does_tt",
                  "notification_te_pa_move_doc_answered_name", "notification_te_pa_move_doc_answered_desc",
                  "notification_te_pa_move_doc_answered_tooltip"):
            self.assertIn(k, keys)


if __name__ == "__main__":
    unittest.main()
