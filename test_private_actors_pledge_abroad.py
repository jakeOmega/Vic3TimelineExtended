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
        lapse, kept = month.index("te_pa_gp_line = { VERB = 137 BOTH = no }"), month.index("te_pa_gp_kept_now = yes")
        self.assertLess(lapse, kept)
        for deadline in re.finditer(r"te_history_month_index >= var:te_pa_gp_until", month):
            self.assertLess(kept, deadline.start())
        self.assertIn("te_pa_gp_monthly = yes", block(text(PROTECT_FX), "te_pa_pr_monthly"))
        self.assertIn("has_variable = te_pa_gp_until", sub(block(text(PROTECT_FX), "te_pa_pr_monthly"),
                                                           "every_company = {"))

    def test_kept_pays_and_drops(self):
        # the month's kept branch (te_pa_gp_keep's body, written into te_pa_gp_monthly)
        keep = block(text(PROTECT_FX), "te_pa_gp_monthly")
        keep = keep[keep.index("limit = { te_pa_gp_kept_now = yes }"):]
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
        lapse = block(text(PROTECT_FX), "te_pa_gp_monthly")
        self.assertIn("te_pa_gp_line = { VERB = 137 BOTH = no }", lapse)
        self.assertIn("te_pa_fv_back_drop = yes", lapse)
        self.assertLess(lapse.index("te_pa_gp_line"), lapse.index("te_pa_gp_drop = yes"))

    def test_the_favor_record_needs_the_pledge(self):
        record = block(text(FAVOR_FX), "te_pa_fv_back_record")
        self.assertIn("limit = { has_variable = te_pa_gp_until } set_variable = { name = te_pa_fv_bk_pts "
                      "value = te_pa_fv_pts_back }", record)

    def test_the_journal_month_runs_after_the_pledges(self):
        monthly = block(text(CORE), "te_pa_monthly")
        pje = monthly.index("te_pa_pje_refresh = { N = 1 }")
        self.assertLess(monthly.index("te_pa_rights_mark_declared = yes"), pje)
        self.assertLess(monthly.index("te_pa_pr_monthly = yes"), pje)

    def test_the_new_verbs_have_text(self):
        loc = text(MISC_LOC)
        for verb in (135, 137):
            self.assertTrue(re.search(rf"(?m)^ te_pa_ledger_verb_{verb}:0 \"", loc), verb)


class AvengeTest(unittest.TestCase):
    """Task 3: the avenge clock and the endings, which replace the redress (te_pa_rd_*)."""

    def test_a_loss_opens_the_firms_avenge_clock(self):
        lost = block(text(PROTECT_FX), "te_pa_pr_lost")
        self.assertIn("save_scope_as = te_pa_gp_lost_state", lost)
        self.assertIn("$CAUSE$ = { save_scope_as = te_pa_gp_taker_new }", lost)
        # only the firm's own pledge over this state, in its treaty clock (Review Focus 5: another concession's loss
        # opens nothing)
        self.assertIn("var:te_pa_c$N$_firm ?= { if = { limit = { var:te_pa_gp_state ?= scope:te_pa_gp_lost_state "
                      "var:te_pa_gp_phase ?= 1 } te_pa_gp_avenge_open = { CAUSE = $HOW$ } } }", lost)
        callers = re.findall(r"te_pa_pr_lost = \{ N = (\S+) CAUSE = (\S+) HOW = (\d) \}",
                             text(ROOT / "common/scripted_effects/te_pa_abroad_effects.txt"))
        self.assertEqual(sorted({how for _, _, how in callers}), ["1", "2", "3"])
        self.assertEqual(len(callers), 5)

    def test_no_redress_is_left(self):
        for folder in ("common", "events"):
            for path in (ROOT / folder).rglob("*.txt"):
                self.assertNotIn("te_pa_rd_", text(path), path)

    def test_the_avenge_clock_opens_without_firing_inside_a_walk(self):
        # it runs inside a rival's, a host's or a nationalizing country's walk: it writes the firm's record only and
        # leaves the event to the home's own month (te_pa_gp_new)
        opening = block(text(PROTECT_FX), "te_pa_gp_avenge_open")
        for want in ("set_variable = { name = te_pa_gp_phase value = 2 }",
                     "set_variable = { name = te_pa_gp_cause value = $CAUSE$ }",
                     "set_variable = { name = te_pa_gp_taker value = scope:te_pa_gp_taker_new }",
                     "set_variable = { name = te_pa_gp_until value = te_pa_pr_redress_until }",
                     "set_variable = { name = te_pa_gp_new value = 1 }"):
            self.assertIn(want, opening)
        for gone in ("trigger_event", "scope:te_pa_home", "te_pa_ledger_add", "save_scope_as"):
            self.assertNotIn(gone, opening)

    def test_143_closes_before_it_fires(self):
        month = block(text(PROTECT_FX), "te_pa_gp_avenge_month")
        self.assertLess(month.index("remove_variable = te_pa_gp_new"), month.index("trigger_event = { id = te_pa.143"))
        self.assertLess(month.index("save_scope_as = te_pa_gp_firm_now"), month.index("trigger_event = { id = te_pa.143"))
        event = block(text(EVENTS), "te_pa.143")
        trig = sub(event[event.index("trigger = { te_pa_on = yes"):], "trigger = {")
        self.assertIn("scope:te_pa_gp_firm_now = { var:te_pa_gp_phase ?= 2 }", trig)
        # a click after the pledge ended (the month's walk ended it meanwhile) does nothing
        self.assertIn("scope:te_pa_gp_firm_now = { if = { limit = { var:te_pa_gp_phase ?= 2 } te_pa_gp_break = yes } }",
                      event)
        for cause, key in ((1, "expelled"), (2, "driven"), (3, "nationalized"), (4, "deadline")):
            self.assertIn(f"var:te_pa_gp_cause ?= {cause} }} }} desc = te_pa.143.d_{key}", event)
            self.assertIn(f"desc = te_pa.143.f_{key}", event)
        self.assertIn("te_pa_gp_can_press = yes", event)
        self.assertIn("te_pa_gp_press = yes", event)
        self.assertIn("te_pa_gp_break = yes", event)

    def test_the_month_order(self):
        month = block(text(PROTECT_FX), "te_pa_gp_avenge_month")
        waiting = sub(month, "if = {")
        self.assertIn("var:te_pa_gp_phase ?= 3", waiting)
        # the honor (te_pa_gp_honor's body): its line, its pledge's end
        self.assertIn("limit = { te_pa_gp_acted = no } te_pa_gp_line = { VERB = 136 BOTH = yes }", waiting)
        rest = month[month.index("else_if"):]
        acted = rest.index("te_pa_gp_acted = yes")
        self.assertLess(acted, rest.index("set_variable = { name = te_pa_gp_phase value = 3 }"))
        self.assertLess(acted, rest.index("te_pa_gp_line = { VERB = 151 BOTH = yes }"))
        self.assertLess(acted, rest.index("te_history_month_index >= var:te_pa_gp_until } te_pa_gp_break = yes"))
        self.assertRegex(rest, r"var:te_pa_gp_pressed < te_history_month_index \} te_pa_gp_press_failed = yes")
        failed = block(text(PROTECT_FX), "te_pa_gp_press_failed")
        self.assertIn("te_pa_drop = { VAR = te_pa_gp_pressed }", failed)
        self.assertIn("te_pa_drop = { VAR = te_pa_pr_play_until }", failed)

    def test_the_state_changing_hands_in_the_avenge_clock_does_not_lapse(self):
        lapses = block(text(PROTECT_TR), "te_pa_gp_lapses")
        owner = lapses.index("owner ?= scope:te_pa_gp_host_now")
        self.assertLess(lapses.rindex("var:te_pa_gp_phase ?= 1", 0, owner), owner)
        self.assertEqual(lapses.count("owner ?="), 1)

    def test_a_dead_taker_lapses(self):
        # before the home has moved; once it has (phase 3), FollowupTest's Honored
        lapses = block(text(PROTECT_TR), "te_pa_gp_lapses")
        self.assertIn("var:te_pa_gp_phase ?= 2 OR = { NOT = { exists = scope:te_pa_gp_other_now } "
                      "scope:te_pa_gp_other_now = { is_country_alive = no } }", lapses)

    def test_the_endings(self):
        honor = block(text(PROTECT_FX), "te_pa_gp_avenge_month")
        self.assertIn("te_pa_gp_line = { VERB = 136 BOTH = yes }", honor)
        self.assertIn("te_pa_fv_back_drop = yes", honor)
        self.assertLess(honor.index("te_pa_pje_end = { KIND = 4 HOW = 3 }"), honor.index("te_pa_gp_drop = yes"))
        brk = block(text(PROTECT_FX), "te_pa_gp_break")
        for want in ("set_variable = { name = te_pa_pr_pb_until value = te_pa_pr_broken_until }",
                     "te_pa_bold_swing_add = { AMOUNT = te_pa_pr_swing_broken }",
                     "te_pa_conn_set = { TO = te_pa_conn_after_broken WHY = ev }",
                     "te_pa_favor_set = { BY = te_pa_fv_by_broken WHY = lost }", "te_pa_gp_line = { VERB = 152 BOTH = no }",
                     "post_notification = te_pa_pledge_broken_abroad"):
            self.assertIn(want, brk)
        self.assertLess(brk.index("te_pa_pje_end = { KIND = 4 HOW = 2 }"), brk.index("te_pa_gp_drop = yes"))
        self.assertIn("te_pa_favor_set = { BY = te_pa_fv_by_broken WHY = lost }",
                      block(text(PROTECT_FX), "te_pa_gp_break"))

    def test_a_back_after_the_loss_opens_the_avenge_clock(self):
        back_do = block(text(PROTECT_FX), "te_pa_pr_back_do")
        lost = back_do[back_do.index("else_if"):]
        self.assertIn("scope:te_pa_cn_host = { save_scope_as = te_pa_gp_taker_new }", lost)
        self.assertIn("te_pa_gp_avenge_open = { CAUSE = 3 }", lost)
        self.assertLess(lost.index("set_variable = { name = te_pa_gp_state value = scope:te_pa_cn_state }"),
                        lost.index("te_pa_gp_avenge_open"))
        # A player who backs a lost concession has just read the terms (te_pa.140.d_lost), and the loss may have been
        # an expulsion, which te_pa.143's cause 3 would misname: no te_pa.143 for them, the journal entry instead. An
        # AI home keeps the flag, which its first avenge month reads to choose whether to press.
        self.assertRegex(lost, r"te_pa_gp_avenge_open = \{ CAUSE = 3 \}\s*if = \{\s*limit = \{ owner = \{ is_ai = no \} \}"
                               r"\s*te_pa_drop = \{ VAR = te_pa_gp_new \}")

    def test_the_firms_clear_drops_the_record(self):
        self.assertIn("te_pa_gp_drop = yes", block((ROOT / "common/scripted_effects/te_pa_core_effects.txt").read_text(encoding="utf-8-sig"), "te_pa_clear_firm"))

    def test_the_rule_off_moves_the_clock_on(self):
        resume = block((ROOT / "common/scripted_effects/te_pa_core_effects.txt").read_text(encoding="utf-8-sig"), "te_pa_resume")
        self.assertIn("every_company = { limit = { has_variable = te_pa_gp_until } te_pa_month_shift = { VAR = "
                      "te_pa_gp_until } te_pa_month_shift = { VAR = te_pa_gp_pressed } }", resume)
        teardown = block((ROOT / "common/scripted_effects/te_pa_core_effects.txt").read_text(encoding="utf-8-sig"), "te_pa_teardown")
        self.assertNotIn("te_pa_gp_drop", teardown)
        self.assertNotIn("te_pa_gp_", teardown)

    def test_the_drop_takes_the_new_flag(self):
        self.assertIn("te_pa_drop = { VAR = te_pa_gp_new }", block(text(PROTECT_FX), "te_pa_gp_drop"))

    def test_verb_136_has_text(self):
        self.assertTrue(re.search(r"(?m)^ te_pa_ledger_verb_136:0 \"", text(MISC_LOC)))


ARTICLE = ROOT / "common/treaty_articles/104_corporate_concessions.txt"
RIGHTS_TR = ROOT / "common/scripted_triggers/te_pa_rights_triggers.txt"
PLAYTEST = ROOT / "docs/testing/private-actors-playtest.md"


class PlayTest(unittest.TestCase):
    """Task 4: Demand the Treaty presses the article for the firm, its infamy halved."""

    def test_the_demand_names_the_firm(self):
        press = block(text(PROTECT_FX), "te_pa_gp_press")
        for want in ("type = dp_default_treaty_article", "type = enforce_treaty_article",
                     "article = corporate_concessions", "company = scope:te_pa_gp_firm_now", "primary_demand = yes"):
            self.assertIn(want, press)
        self.assertLess(press.index("te_pa_gp_can_press = yes"), press.index("create_diplomatic_play"))
        # vanilla's form (00_sepoy_mutiny_scripted_effects.txt): the play first, then its article goal from play scope
        demand = press[press.index("type = dp_default_treaty_article"):]
        self.assertLess(demand.index("random_diplomatic_play"), demand.index("add_war_goal"))
        self.assertIn("is_diplomatic_play_type = dp_default_treaty_article", demand)
        hum = press[press.index("var:te_pa_gp_cause ?= 2"):]
        self.assertLess(hum.index("type = dp_humiliation"), hum.index("type = dp_default_treaty_article"))
        for gone in ("dp_give_foreign_investment_rights", "dp_open_market", "dp_make_protectorate"):
            self.assertNotIn(gone, press)
        self.assertIn("set_variable = { name = te_pa_gp_pressed value = te_history_month_index }", press)
        self.assertIn("NOT = { has_global_variable = te_pa_sc_ccd_done }", press)
        # the line waits for the play to be seen (te_pa_gp_avenge_month)
        self.assertNotIn("te_pa_gp_line", press)

    def test_the_discount_is_the_demands_own(self):
        article = text(ARTICLE)
        infamy = sub(article[article.index("\twargoal = {"):], "infamy = {")
        self.assertIn("te_pa_gp_pledged_against = { TARGET = scope:target_country }", infamy)
        self.assertIn("multiply = te_pa_gp_infamy_mult", infamy)
        self.assertEqual(value(PROTECT_VA, "te_pa_gp_infamy_mult"), 0.5)
        press = block(text(PROTECT_FX), "te_pa_gp_press")
        demand = press[press.index("else = {"):]
        self.assertNotIn("te_pa_pr_play_until", demand)
        hum = press[:press.index("else = {")]
        self.assertIn("NOT = { has_variable = te_pa_gp_hum }", hum)
        self.assertIn("set_variable = { name = te_pa_pr_play_until value = te_pa_pr_play_until }", hum)
        pledged = block(text(PROTECT_TR), "te_pa_gp_pledged_against")
        self.assertIn("has_variable = te_pa_gp_until", pledged)
        self.assertIn("var:te_pa_gp_grantor ?= $TARGET$", pledged)
        self.assertIn("var:te_pa_gp_taker ?= $TARGET$", pledged)

    def test_a_pledged_firm_wants_the_article(self):
        article = text(ARTICLE)
        filt = sub(article, "company_input_filter = {")
        self.assertRegex(filt, r"trigger_if = \{\s*limit = \{ NOT = \{ te_pa_cc_firm_pledged = yes \} \}\s*"
                               r"NOT = \{ te_pa_cc_home_invests = yes \}\s*te_pa_cc_firm_wants_in = yes")
        self.assertRegex(article, r"limit = \{\s*NOT = \{ te_pa_cc_firm_pledged = yes \}\s*"
                                  r"te_pa_cc_home_invests = yes\s*\}\s*add = \{\s*desc = \"AI_CC_INVESTS_ALREADY\"")
        self.assertRegex(article, r"OR = \{ te_pa_cc_firm_wants_in = yes te_pa_cc_firm_pledged = yes \}")
        pledged = block(text(RIGHTS_TR), "te_pa_cc_firm_pledged")
        self.assertIn("scope:te_pa_cn_firm ?= { te_pa_gp_pledged_against = { TARGET = scope:te_pa_cn_bhost } }",
                      pledged)

    def test_the_self_check_is_registered(self):
        fx = text(PROTECT_FX)
        self.assertIn("TE_SELF_CHECK OK cc_demand_play", fx)
        self.assertIn("TE_SELF_CHECK BROKEN cc_demand_play", fx)
        self.assertIn("| `cc_demand_play`", text(PLAYTEST))
        self.assertNotIn("| `play_from_script`", text(PLAYTEST))


MOVES_VA = ROOT / "common/script_values/te_pa_moves_values.txt"
CUSTOM_LOC = ROOT / "common/customizable_localization/te_pa_custom_loc.txt"


class AiTest(unittest.TestCase):
    """Task 5: AI homes promise only what they can deliver (spec § 11)."""

    def test_an_ai_promises_only_what_it_can_deliver(self):
        withhold = block(text(MOVES_VA), "te_pa_ai_withhold_protection")
        self.assertIn("scope:te_pa_cn_host = { NOT = { is_country_type = decentralized } }", withhold)
        self.assertRegex(withhold, r"scope:te_pa_home = \{ NOT = \{ has_technology_researched = corporate_charters \} \} "
                                   r"\} value = 24")
        self.assertRegex(withhold, r"te_pa_cc_treaty_ok = no scope:te_pa_home = \{ te_pa_gp_ai_presses = no \} \} "
                                   r"value = 25")
        # a pledge its home would keep at once (the host its subject, or the article in force) withholds nothing
        self.assertIn("NOT = { scope:te_pa_cn_host = { is_subject_of = scope:te_pa_home } }", withhold)
        self.assertIn("NOT = { te_pa_cn_cc_held = { HOST = scope:te_pa_cn_host HOME = scope:te_pa_home "
                      "FIRM = scope:te_pa_gp_firm_now } }", withhold)
        stage = block(text(MOVES_FX), "te_pa_move_ai_stage")
        prot = stage[stage.index("te_pa_move_code_protection"):]
        for want in ("te_pa_pr_target_load = yes", "save_scope_as = te_pa_gp_firm_now",
                     "scope:te_pa_cn_state ?= { te_pa_rp_grantor_save = yes }",
                     "scope:te_pa_rp_grantor ?= { save_scope_as = te_pa_gp_other_now }"):
            self.assertIn(want, prot)
        misc = text(MISC_LOC)
        loc = text(CUSTOM_LOC)
        for code in (24, 25):
            self.assertTrue(re.search(rf"(?m)^ te_pa_why_{code}:0 \" \(", misc), code)
            self.assertRegex(loc, rf"trigger = \{{ var:te_pa_l_why \?= {code} \}}\s*localization_key = te_pa_why_{code}")

    def test_an_ai_signs_with_an_ai_grantor(self):
        fx = text(PROTECT_FX)
        opening = block(fx, "te_pa_gp_open")
        self.assertRegex(opening, r"scope:te_pa_home = \{ is_ai = yes \} exists = scope:te_pa_rp_grantor \} "
                                  r"scope:te_pa_rp_grantor = \{ save_scope_as = te_pa_gp_other_now \} "
                                  r"te_pa_gp_ai_treaty = yes")
        monthly = block(fx, "te_pa_gp_monthly")
        ai = monthly[monthly.index("limit = { scope:te_pa_home = { is_ai = yes } }"):]
        self.assertRegex(ai, r"limit = \{ scope:te_pa_gp_other_now \?= \{ is_ai = yes \} \} te_pa_gp_ai_treaty = yes")
        treaty = block(fx, "te_pa_gp_ai_treaty")
        self.assertLess(treaty.index("te_pa_cc_treaty_ok = yes"), treaty.index("create_treaty"))
        # the keeping is read the next month, once the article is in force (te_pa_gp_kept_now)
        self.assertNotIn("te_pa_gp_monthly", treaty)
        ok = block(text(RIGHTS_TR), "te_pa_cc_treaty_ok")
        self.assertEqual(sub(treaty, "create_treaty = {"), sub(ok, "can_create_treaty = {"))
        for want in ("article = corporate_concessions", "company = scope:te_pa_gp_firm_now",
                     "binding_period = { years = 5 }", "is_draft = no"):
            self.assertIn(want, ok)
        self.assertIn("is_ai = yes", ok)
        self.assertIn("NOT = { te_pa_cn_cc_own = { HOST = scope:te_pa_gp_other_now HOME = scope:te_pa_home "
                      "FIRM = scope:te_pa_gp_firm_now } }", ok)

    def test_an_ai_presses_a_player_host_in_the_last_year(self):
        monthly = block(text(PROTECT_FX), "te_pa_gp_monthly")
        ai = monthly[monthly.index("limit = { scope:te_pa_home = { is_ai = yes } }"):]
        self.assertRegex(ai, r"limit = \{ te_pa_gp_left_value <= te_pa_gp_ai_press_months "
                             r"scope:te_pa_gp_other_now \?= \{ is_ai = no \} "
                             r"scope:te_pa_home = \{ te_pa_gp_ai_presses = yes te_pa_gp_ai_free_to_press = yes \} \} te_pa_gp_press = yes")
        self.assertEqual(value(PROTECT_VA, "te_pa_gp_ai_press_months"), 12)

    def test_an_ai_in_the_avenge_clock_presses_or_breaks(self):
        month = block(text(PROTECT_FX), "te_pa_gp_avenge_month")
        self.assertIn("else_if = { limit = { scope:te_pa_home = { te_pa_gp_ai_presses = no } } te_pa_gp_break = yes }",
                      month)
        self.assertRegex(month, r"is_ai = yes te_pa_gp_ai_presses = yes te_pa_gp_ai_free_to_press = yes \} \} "
                                r"save_scope_as = te_pa_gp_firm_now if = \{ "
                                r"limit = \{ scope:te_pa_home = \{ te_pa_gp_can_press = yes \} \} te_pa_gp_press = yes")

    def test_a_treaty_clock_press_unseen_goes(self):
        monthly = block(text(PROTECT_FX), "te_pa_gp_monthly")
        self.assertIn("has_variable = te_pa_gp_pressed var:te_pa_gp_pressed < te_history_month_index "
                      "te_pa_gp_acted = no } te_pa_gp_press_failed = yes", monthly)


class FinalReviewTest(unittest.TestCase):
    """The whole-branch review's fixes (2026-12-13)."""

    def test_the_drop_takes_only_its_own_slots_mark(self):
        # Important 1: two firms of one home in one state each hold a slot; one pledge's end left the other's guarantee
        drop = block(text(PROTECT_FX), "te_pa_gp_drop")
        self.assertLess(drop.index("save_scope_as = te_pa_cn_firm"), drop.index("var:te_pa_gp_state ?= {"))
        for n in ("1", "2"):
            self.assertIn(f"if = {{ limit = {{ te_pa_cn_slot_of = {{ N = {n} }} }} "
                          f"te_pa_drop = {{ VAR = te_pa_c{n}_pledge }} }}", drop)

    def test_a_nationalization_petition_waits_for_the_running_pledge(self):
        # Important 2: one pledge a firm, on the nationalization's petition too, or Back overwrites the record
        self.assertIn("NOT = { has_variable = te_pa_gp_until }",
                      block(text(PROTECT_TR), "te_pa_pr_can_nat_petition"))

    def test_back_shows_greyed_with_its_reason(self):
        # Important 3: an option with a trigger is hidden unless it is shown as unavailable
        back = sub(block(text(EVENTS), "te_pa.140"), "option = {")
        self.assertIn("name = te_pa.140.a", back)
        self.assertIn("show_as_unavailable = { always = yes }", back)

    def test_a_delay_halves_everything_keeping_pays(self):
        # Important 4: te_pa_pje_extend_tt says what keeping earns is halved, for every kind
        conn = block(text(ROOT / "common/script_values/te_pa_protect_values.txt"), "te_pa_conn_after_gp_kept")
        self.assertIn("if = { limit = { has_variable = te_pa_gp_ext } multiply = te_pa_pl_ext_fv_mult }", conn)
        self.assertLess(conn.index("te_pa_gp_kept_conn"), conn.index("te_pa_v_conn"))
        fv = block(text(ROOT / "common/script_values/te_pa_favor_values.txt"), "te_pa_fv_pts_basis_due")
        self.assertIn("if = { limit = { has_variable = te_pa_rp_ext } multiply = te_pa_pl_ext_fv_mult }", fv)
        keep = block(text(ROOT / "common/scripted_effects/te_pa_rights_effects.txt"), "te_pa_rights_keep")
        self.assertLess(keep.index("te_pa_fv_petition_paid = { PTS = te_pa_fv_pts_basis_due }"), keep.index("te_pa_rights_done = yes"))

    def test_a_treaty_clock_press_seen_is_logged_and_told(self):
        # Important 5: § 12.2 rule 5, a play out of this system says who pressed for it, in the treaty clock too
        monthly = block(text(PROTECT_FX), "te_pa_gp_monthly")
        treaty = monthly[monthly.index("limit = { var:te_pa_gp_phase ?= 1 } if"):monthly.index("te_pa_gp_avenge_month = yes")]
        self.assertIn("has_variable = te_pa_gp_pressed var:te_pa_gp_pressed < te_history_month_index "
                      "te_pa_gp_acted = yes } te_pa_drop = { VAR = te_pa_gp_pressed } "
                      "te_pa_gp_line = { VERB = 151 BOTH = yes } te_pa_gp_note = yes", treaty)

    def test_a_concluded_entry_keeps_its_kind_for_its_title(self):
        # Re-graded minor 3: the title reads te_pa_pje_kind_<N> through custom loc; the outcome must not blank it
        pje = text(ROOT / "common/scripted_effects/te_pa_pledge_je_effects.txt")
        self.assertNotIn("te_pa_drop = { VAR = te_pa_pje_kind_$N$ }", block(pje, "te_pa_pje_clear"))
        self.assertNotIn("te_pa_pje_kind_", block(pje, "te_pa_pje_close"))
        opened = block(pje, "te_pa_pje_open")
        self.assertLess(opened.index("te_pa_pje_clear = { N = $N$ }"),
                        opened.index("set_variable = { name = te_pa_pje_kind_$N$ value = $KIND$ }"))


EVENTS_LOC = ROOT / "localization/english/te_events_l_english.yml"
JE_LOC = ROOT / "localization/english/te_journal_entries_l_english.yml"


def loc_line(path: Path, key: str) -> str:
    m = re.search(rf'^ {re.escape(key)}:0 "(.*)"$', text(path), re.M)
    assert m, key
    return m.group(1)


class FollowupTest(unittest.TestCase):
    """The whole-branch review's deferred minors, fixed after #2608 (2026-12-13)."""

    def test_a_subject_taker_hands_the_pledge_to_its_overlord(self):
        # A subject host that expels or nationalizes can't grant the article: the pledge deals with its top overlord,
        # as the deadline's grantor already is (te_pa_rp_grants_itself). A rival's home (cause 2) is humiliated itself.
        opened = block(text(PROTECT_FX), "te_pa_gp_avenge_open")
        redirect = ("if = { limit = { NOT = { var:te_pa_gp_cause ?= 2 } scope:te_pa_gp_taker_new ?= { "
                    "te_pa_rp_grants_itself = no } } set_variable = { name = te_pa_gp_taker value = "
                    "scope:te_pa_gp_taker_new.top_overlord } } else = { set_variable = { name = te_pa_gp_taker "
                    "value = scope:te_pa_gp_taker_new } }")
        self.assertIn(redirect, opened)
        self.assertLess(opened.index("name = te_pa_gp_cause value"), opened.index(redirect))

    def test_a_subject_takers_alert_names_who_acted_and_who_answers(self):
        ev = block(text(EVENTS), "te_pa.143")
        for cause, key in ((1, "expelled"), (3, "nationalized")):
            variant = (f"triggered_desc = {{ trigger = {{ scope:te_pa_gp_firm_now = {{ var:te_pa_gp_cause ?= {cause} }} "
                       f"scope:te_pa_gp_st_now ?= {{ owner ?= {{ is_subject = yes NOT = {{ this = scope:te_pa_gp_other_now }} }} }} }} "
                       f"desc = te_pa.143.d_{key}_subject }}")
            self.assertIn(variant, ev)
            self.assertLess(ev.index(variant), ev.index(f"desc = te_pa.143.d_{key} "))
            line = loc_line(EVENTS_LOC, f"te_pa.143.d_{key}_subject")
            self.assertTrue(line.startswith("[SCOPE.sState('te_pa_gp_st_now').GetOwner.GetName] has"), line)
            self.assertIn("would still keep the pledge", line)

    def test_a_pledge_kept_in_the_avenge_clock_is_logged_with_its_grantor(self):
        # After a drive-out the taker is the rival's home; the treaty that keeps the pledge comes from the state's grantor
        keep = block(text(PROTECT_FX), "te_pa_gp_monthly")
        regrant = ("if = { limit = { NOT = { var:te_pa_gp_phase ?= 1 } } clear_saved_scope = te_pa_rp_grantor "
                   "scope:te_pa_gp_st_now ?= { te_pa_rp_grantor_save = yes } clear_saved_scope = te_pa_gp_other_now "
                   "scope:te_pa_rp_grantor ?= { save_scope_as = te_pa_gp_other_now } }")
        self.assertIn(regrant, keep)
        self.assertLess(keep.index(regrant), keep.index("te_pa_gp_line = { VERB = 135"))

    def test_a_taker_gone_after_the_home_moved_is_honored(self):
        # Phase 3 (the home has moved, waiting on the war or play): the taker annexed in it ends Honored, not lapsed
        lapses = block(text(PROTECT_TR), "te_pa_gp_lapses")
        self.assertIn("AND = { var:te_pa_gp_phase ?= 2 OR = { NOT = { exists = scope:te_pa_gp_other_now } "
                      "scope:te_pa_gp_other_now = { is_country_alive = no } } }", lapses)
        self.assertNotIn("NOT = { var:te_pa_gp_phase ?= 1 }", lapses)
        self.assertIn("scope:te_pa_gp_other_now = { is_country_alive = yes NOT = { this = scope:te_pa_home }",
                      block(text(PROTECT_FX), "te_pa_gp_line"))

    def test_a_favored_firm_without_charters_is_told_it_stands_aside(self):
        ev = block(text(EVENTS), "te_pa.140")
        default = ev[ev.index("name = te_pa.140.e"):]
        self.assertIn("te_pa_pr_back_open = no } custom_tooltip = te_pa_pr_default_closed_tt scope:te_pa_mv_firm = {",
                      default)
        self.assertIn("$corporate_charters$", loc_line(MISC_LOC, "te_pa_pr_default_closed_tt"))

    def test_every_lost_concessions_text_says_a_treaty_still_keeps_it(self):
        self.assertIn("would still keep the pledge", loc_line(EVENTS_LOC, "te_pa.143.d_driven"))
        for n in range(1, 7):
            self.assertIn("would still keep the pledge", loc_line(JE_LOC, f"je_te_pa_pledge_{n}_protect_avenge"))


if __name__ == "__main__":
    unittest.main()
