"""Private Actors: the firms' account, the national balance sheet (te_pa_brief_effects.txt § The firms' account;
the owner, 2026-12-18: "we should do this, for sure"). Its kinds table held to the places a kind is written: its
writers, the roll (the country's and each firm's), the row's copy, the tab's line and its text; the net's sum; and
the two overview lines it replaced gone from the overview."""

import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))


def _read(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as f:
        return f.read()


def _no_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def _body(text, name):
    """The braced body of the top-level (or first) definition NAME in TEXT."""
    m = re.search(r"(?m)^\s*%s = (?:\w+ )?\{" % re.escape(name), text)
    assert m, name
    depth, i = 0, m.end() - 1
    for j in range(i, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i + 1:j]
    raise AssertionError(name)


EFFECTS = _read("common", "scripted_effects", "te_pa_brief_effects.txt")
VALUES = _read("common", "script_values", "te_pa_brief_values.txt")
TAB = _read("gui", "te_pa_tab.gui")
LOC = _read("localization", "english", "te_miscellaneous_l_english.yml")
LOC_KEYS = set(re.findall(r"(?m)^ (\w+):0 ", LOC))

# K: (file, the call that writes it), every writer of the kind
KINDS = {
    "kb": [("te_pa_core_effects.txt", "te_pa_bs_note = { K = kb AMOUNT = var:te_pa_ret_q }")],
    "tx": [("te_pa_pv_effects.txt", "te_pa_bs_pv_note_$ID$ = yes"),
           ("te_pa_brief_effects.txt", "te_pa_bs_note = { K = tx AMOUNT = var:te_pa_pv_tax_credit }")],
    "pay": [("te_pa_relief_effects.txt", "te_pa_bs_note = { K = pay AMOUNT = var:te_pa_rl_credit }"),
            ("te_pa_brief_effects.txt", "te_pa_bs_note = { K = pay AMOUNT = var:te_pa_pv_proc_credit }")],
    "levy": [("te_pa_core_effects.txt", "te_pa_bs_note = { K = levy AMOUNT = var:te_pa_spend_amt }")],
    "rs": [("te_pa_tech_effects.txt", "te_pa_bs_note = { K = rs AMOUNT = var:te_pa_rs_amt }")],
    "wk": [("te_pa_wk_effects.txt", "te_pa_bs_note = { K = wk AMOUNT = 1 }")],
    "off": [("te_pa_late_effects.txt", "te_pa_bs_note = { K = off AMOUNT = var:te_pa_off_q }")],
}


class KindsTest(unittest.TestCase):
    def test_each_kind_is_written_rolled_copied_and_shown(self):
        roll = _body(EFFECTS, "te_pa_bs_roll")
        firm = _body(EFFECTS, "te_pa_bs_firm_roll")
        copy = _body(EFFECTS, "te_pa_bs_row_copy")
        for k, writers in KINDS.items():
            with self.subTest(kind=k):
                for path, call in writers:
                    self.assertIn(call, _no_comments(_read("common", "scripted_effects", path)), path)
                self.assertIn("te_pa_bs_roll_one = { K = %s }" % k, roll)
                self.assertIn("te_pa_bs_roll_one = { K = %s }" % k, firm)
                self.assertIn("FROM = te_pa_bs_%s TO = te_pa_r_bs_%s" % (k, k), copy)
                self.assertIn('text = "te_pa_bs_%s"' % k, TAB)
                self.assertIn('tooltip = "te_pa_bs_%s_tt"' % k, TAB)
                self.assertIn("te_pa_bs_%s" % k, LOC_KEYS)
                self.assertIn("te_pa_bs_%s_tt" % k, LOC_KEYS)
                self.assertIn("te_pa_bs_fig_%s = {" % k, VALUES)
                self.assertIn("var:te_pa_bs_%s" % k, _body(VALUES, "te_pa_bs_any_value"))

    def test_the_levy_and_the_golden_share_both_count(self):
        core = _no_comments(_read("common", "scripted_effects", "te_pa_core_effects.txt"))
        self.assertEqual(core.count("te_pa_bs_note = { K = levy AMOUNT = var:te_pa_spend_amt }"), 2)

    def test_a_grant_the_treasury_pays_has_its_note(self):
        # te_pa_pv_pay_settle is called with these IDs; each has its own note effect
        ids = set(re.findall(r"te_pa_pv_pay_settle = \{ ID = (\w+) \}",
                             _read("common", "scripted_effects", "te_pa_pv_effects.txt")
                             + _read("common", "scripted_effects", "te_pa_core_effects.txt")))
        self.assertEqual(ids, {"tax", "proc"})
        for i in ids:
            with self.subTest(id=i):
                self.assertIn("te_pa_bs_pv_note_%s = {" % i, EFFECTS)

    def test_the_note_counts_firms_only_onto_their_owner(self):
        note = _no_comments(_body(EFFECTS, "te_pa_bs_note"))
        self.assertIn("te_pa_is_ma = no", note)
        self.assertIn("te_pa_is_ca = no", note)
        self.assertIn("local_var:te_pa_bs_amt > 0", note)
        self.assertIn("owner = {", note)
        self.assertEqual(note.count("te_pa_brief_inc = { VAR = te_pa_bs_$K$_n AMOUNT = local_var:te_pa_bs_amt }"), 2)


class RollTest(unittest.TestCase):
    def test_it_rolls_with_the_brief(self):
        roll = _no_comments(_body(EFFECTS, "te_pa_brief_roll"))
        self.assertIn("te_pa_bs_roll = yes", roll)
        # before the period moves on
        self.assertLess(roll.index("te_pa_bs_roll = yes"), roll.index("change_variable = { name = te_pa_br_period"))
        self.assertIn("te_pa_bs_firm_roll = yes", _body(EFFECTS, "te_pa_bs_roll"))
        self.assertIn("te_pa_bs_row_copy = { FIRM = te_pa_bs_firm }", _body(EFFECTS, "te_pa_bs_firm_roll"))
        core = _read("common", "scripted_effects", "te_pa_core_effects.txt")
        self.assertIn("te_pa_bs_row_copy = { FIRM = te_pa_sync_firm }", _body(core, "te_pa_row_sync"))

    def test_the_net_is_paid_in_less_kept_back_and_paid_out(self):
        net = " ".join(_body(VALUES, "te_pa_bs_net_value").split())
        self.assertIn("add = var:te_pa_bs_levy", net)
        for k in ("kb", "tx", "pay"):
            self.assertIn("subtract = var:te_pa_bs_%s" % k, net)
        self.assertNotIn("te_pa_bs_rs", net)
        self.assertNotIn("te_pa_bs_wk", net)


class TabTest(unittest.TestCase):
    def test_it_lives_in_the_year_in_brief(self):
        panel = _body(re.sub(r"(?m)^\t+type ", "type ", TAB), "type te_pa_brief_panel")
        self.assertIn("ScriptValue('te_pa_bs_shown_value')", panel)
        self.assertIn('text = "te_pa_bs_net"', panel)
        self.assertIn("GetList('te_pa_rows')", panel)
        self.assertIn("GetVariableValue('te_pa_r_bs_any')", panel)
        self.assertIn('tooltip = "te_pa_bs_firm_tt"', panel)
        # the overview's keep-back and research lines it replaced are gone from the overview
        overview = _body(re.sub(r"(?m)^\t+type ", "type ", TAB), "type te_pa_overview_panel")
        self.assertNotIn("te_pa_ov_kb_line", overview)
        self.assertNotIn('text = "te_pa_ov_rs"', overview)

    def test_its_text(self):
        for key in ("te_pa_bs_sub", "te_pa_bs_intro", "te_pa_bs_intro_tt", "te_pa_bs_net", "te_pa_bs_net_tt",
                    "te_pa_bs_lab", "te_pa_bs_lab_tt", "te_pa_bs_firm", "te_pa_bs_firm_tt"):
            with self.subTest(key=key):
                self.assertIn(key, LOC_KEYS)
        # the moved lines' current figures stay in the hovers
        self.assertRegex(LOC, r"(?m)^ te_pa_bs_kb_tt:0 .*te_pa_ov_kb_line")
        self.assertRegex(LOC, r"(?m)^ te_pa_bs_rs_tt:0 .*\$te_pa_ov_rs\$")
        # money prints through the switch (gui_modding_guide.md § Format Specifiers)
        for fig in ("te_pa_bs_kb_fig", "te_pa_bs_net_fig", "te_pa_bs_f_net_fig", "te_pa_bs_f_kb_fig"):
            with self.subTest(fig=fig):
                self.assertRegex(LOC, rf"(?m)^ {fig}:0 .*'\(CFixedPoint\)1000' \), '{fig}_n', '{fig}_k'")


if __name__ == "__main__":
    unittest.main()
