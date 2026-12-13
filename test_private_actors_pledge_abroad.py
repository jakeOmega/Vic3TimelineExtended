"""Private Actors, the protection pledge (docs/superpowers/specs/2026-12-13-pa-pledges-abroad-design.md § 5; the owner,
2026-12-13: "If you do it well, the firm should be happy and perhaps get corporate concessions in the relevant
country", and "The goal is the treaty, but if you fail, you can avoid the negative consequences (though also not
getting the positive consequences, so it is a worse option) via the avenge option").

What is pinned here (Task 2, the record and the treaty clock):

- Back in a country is greyed until the home has researched Corporate Charters (the frontier is not gated): the
  event's option, the early-answer button and the posture's default read it;
- Back writes the pledge on the firm (te_pa_gp_*), five years to a Corporate Concessions article naming the firm,
  and marks the concession's slot for the guarantee; one pledge a firm;
- the month reads a lapse first, then the treaty, then the deadline; kept pays and drops;
- the journal entries' month runs after the pledges' months.

Run: .venv/bin/python -m pytest test_private_actors_pledge_abroad.py -q
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROTECT_FX = ROOT / "common/scripted_effects/te_pa_protect_effects.txt"
PROTECT_TR = ROOT / "common/scripted_triggers/te_pa_protect_triggers.txt"
PROTECT_VA = ROOT / "common/script_values/te_pa_protect_values.txt"
MOVES_TR = ROOT / "common/scripted_triggers/te_pa_moves_triggers.txt"
MOVES_FX = ROOT / "common/scripted_effects/te_pa_moves_effects.txt"
FAVOR_FX = ROOT / "common/scripted_effects/te_pa_favor_effects.txt"
SGUIS = ROOT / "common/scripted_guis/te_pa_sguis.txt"
EVENTS = ROOT / "events/te_pa_abroad_events.txt"
CORE = ROOT / "common/scripted_effects/te_pa_core_effects.txt"
MISC_LOC = ROOT / "localization/english/te_miscellaneous_l_english.yml"

GP_FIELDS = ("te_pa_gp_state", "te_pa_gp_host", "te_pa_gp_grantor", "te_pa_gp_until", "te_pa_gp_phase",
             "te_pa_gp_taker", "te_pa_gp_cause", "te_pa_gp_pressed", "te_pa_gp_ext", "te_pa_gp_reminded",
             "te_pa_gp_hum")


def text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def strip_comments(src: str) -> str:
    return re.sub(r"#[^\n]*", "", src)


def block(src: str, name: str) -> str:
    """The body of the top-level `name = { ... }`, comments removed, whitespace squashed."""
    m = re.search(rf"^{re.escape(name)} = \{{", src, re.M)
    assert m, name
    depth, i = 0, m.end() - 1
    for j in range(i, len(src)):
        depth += {"{": 1, "}": -1}.get(src[j], 0)
        if depth == 0:
            return re.sub(r"\s+", " ", strip_comments(src[i + 1:j]))
    raise AssertionError(name)


def sub(body: str, start: str) -> str:
    """The braced block that opens at the first `start` in body (start ends with '{')."""
    i = body.index(start) + len(start) - 1
    depth = 0
    for j in range(i, len(body)):
        depth += {"{": 1, "}": -1}.get(body[j], 0)
        if depth == 0:
            return body[i + 1:j]
    raise AssertionError(start)


def value(path: Path, name: str) -> float:
    m = re.search(rf"^{name} = ([\d.]+)\s*$", text(path), re.M)
    assert m, name
    return float(m.group(1))


class GateTest(unittest.TestCase):
    def test_back_is_gated_on_corporate_charters(self):
        open_ = block(text(PROTECT_TR), "te_pa_pr_back_open")
        self.assertIn("is_country_type = decentralized", open_)
        self.assertIn("custom_tooltip = { text = te_pa_pr_back_charters_tt scope:te_pa_home = { "
                      "has_technology_researched = corporate_charters } }", open_)
        can = block(text(MOVES_TR), "te_pa_move_can_grant")
        self.assertIn("var:te_pa_move_kind ?= 5", can)
        self.assertIn("is_country_type = decentralized", can)
        self.assertIn("custom_tooltip = { text = te_pa_pr_back_charters_tt has_technology_researched = "
                      "corporate_charters }", can)
        self.assertIn("te_pa_move_can_grant = yes", sub(block(text(SGUIS), "te_pa_move_grant_sgui"), " is_valid = {"))
        event = block(text(EVENTS), "te_pa.140")
        back = sub(event, "option = {")
        self.assertIn("name = te_pa.140.a", back)
        self.assertIn("trigger = { te_pa_pr_back_open = yes }", back)
        # the posture's default: a Favored firm's Back where Back is closed stands aside instead
        default = event[event.index("name = te_pa.140.e"):]
        self.assertIn("te_pa_pr_back_open = no", default)
        self.assertIn("te_pa_move_stand = { KIND = protection }", default)
        self.assertTrue(re.search(r"(?m)^ te_pa_pr_back_charters_tt:0 \"", text(MISC_LOC)))


class RecordTest(unittest.TestCase):
    def test_back_writes_the_record_on_the_firm(self):
        back = block(text(PROTECT_FX), "te_pa_pr_back")
        frontier = sub(back, "if = {")
        country = sub(back, "else = {")
        self.assertIn("scope:te_pa_cn_firm = { te_pa_gp_open = yes }", country)
        self.assertNotIn("te_pa_gp_open", frontier)
        self.assertNotIn("te_pa_c$N$_pledge value = te_pa_pr_pledge_until", country)
        gp_open = block(text(PROTECT_FX), "te_pa_gp_open")
        for want in ("set_variable = { name = te_pa_gp_state value = scope:te_pa_cn_state }",
                     "set_variable = { name = te_pa_gp_host value = scope:te_pa_cn_host }",
                     "set_variable = { name = te_pa_gp_until value = te_pa_gp_until_value }",
                     "set_variable = { name = te_pa_gp_phase value = 1 }",
                     "te_pa_gp_mark_slot = yes"):
            self.assertIn(want, gp_open)
        mark = block(text(PROTECT_FX), "te_pa_gp_mark_slot")
        for n in ("1", "2"):
            self.assertIn(f"te_pa_cn_slot_of = {{ N = {n} }} }} set_variable = {{ name = te_pa_c{n}_pledge "
                          f"value = scope:te_pa_cn_firm.var:te_pa_gp_until }}", mark)

    def test_five_years(self):
        self.assertEqual(value(PROTECT_VA, "te_pa_gp_treaty_months"), 60)
        self.assertEqual(value(PROTECT_VA, "te_pa_pr_pledge_years"), 10)
        until = block(text(PROTECT_VA), "te_pa_gp_until_value")
        self.assertIn("te_pa_gp_treaty_months", until)
        self.assertIn("te_history_month_index", until)

    def test_one_pledge_a_firm(self):
        self.assertIn("NOT = { has_variable = te_pa_gp_until }",
                      block(text(PROTECT_TR), "te_pa_can_declare_protection"))

    def test_the_drop_clears_every_field(self):
        drop = block(text(PROTECT_FX), "te_pa_gp_drop")
        for var in GP_FIELDS:
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", drop)
        for n in ("1", "2"):
            self.assertIn(f"te_pa_drop = {{ VAR = te_pa_c{n}_pledge }}", drop)


class MonthTest(unittest.TestCase):
    def test_the_month_reads_lapse_then_kept_first(self):
        month = block(text(PROTECT_FX), "te_pa_gp_monthly")
        lapse, kept = month.index("te_pa_gp_lapse = yes"), month.index("te_pa_gp_kept_now = yes")
        self.assertLess(lapse, kept)
        for deadline in re.finditer(r"te_history_month_index >= var:te_pa_gp_until", month):
            self.assertLess(kept, deadline.start())
        self.assertIn("te_pa_gp_monthly = yes", block(text(PROTECT_FX), "te_pa_pr_monthly"))
        self.assertIn("has_variable = te_pa_gp_until", sub(block(text(PROTECT_FX), "te_pa_pr_monthly"),
                                                           "every_company = {"))

    def test_kept_pays_and_drops(self):
        keep = block(text(PROTECT_FX), "te_pa_gp_keep")
        self.assertIn("te_pa_gp_line = { VERB = 135 BOTH = yes }", keep)
        self.assertIn("te_pa_conn_set = { TO = te_pa_conn_after_gp_kept WHY = ev }", keep)
        self.assertIn("te_pa_fv_back_kept = yes", keep)
        self.assertLess(keep.index("te_pa_pje_end = { KIND = 4 HOW = 1 }"), keep.index("te_pa_gp_drop = yes"))
        kept_now = block(text(PROTECT_TR), "te_pa_gp_kept_now")
        self.assertIn("te_pa_cn_cc_held = { HOST = scope:te_pa_gpk_host HOME = scope:te_pa_gpk_home "
                      "FIRM = scope:te_pa_gpk_firm }", kept_now)
        self.assertIn("is_subject_of = scope:te_pa_gpk_home", kept_now)
        self.assertEqual(value(ROOT / "common/script_values/te_pa_protect_values.txt", "te_pa_gp_kept_conn"), 10)

    def test_a_lapse_in_the_treaty_clock_only_on_a_change_of_hands(self):
        lapse_when = block(text(PROTECT_TR), "te_pa_gp_lapses")
        self.assertIn("NOT = { exists = scope:te_pa_gp_st_now }", lapse_when)
        self.assertIn("var:te_pa_gp_phase ?= 1 NOT = { scope:te_pa_gp_st_now = { owner ?= scope:te_pa_gp_host_now } }",
                      lapse_when)
        lapse = block(text(PROTECT_FX), "te_pa_gp_lapse")
        self.assertIn("te_pa_gp_line = { VERB = 137 BOTH = no }", lapse)
        self.assertIn("te_pa_fv_back_drop = yes", lapse)
        self.assertLess(lapse.index("te_pa_gp_line"), lapse.index("te_pa_gp_drop = yes"))

    def test_the_favor_record_needs_the_pledge(self):
        record = block(text(FAVOR_FX), "te_pa_fv_back_record")
        self.assertIn("limit = { has_variable = te_pa_gp_until } set_variable = { name = te_pa_fv_bk_pts "
                      "value = te_pa_fv_pts_back }", record)

    def test_the_journal_month_runs_after_the_pledges(self):
        monthly = block(text(CORE), "te_pa_monthly")
        pje = monthly.index("te_pa_pje_month = yes")
        self.assertLess(monthly.index("te_pa_rights_monthly = yes"), pje)
        self.assertLess(monthly.index("te_pa_pr_monthly = yes"), pje)

    def test_the_new_verbs_have_text(self):
        loc = text(MISC_LOC)
        for verb in (135, 137):
            self.assertTrue(re.search(rf"(?m)^ te_pa_ledger_verb_{verb}:0 \"", loc), verb)


if __name__ == "__main__":
    unittest.main()
