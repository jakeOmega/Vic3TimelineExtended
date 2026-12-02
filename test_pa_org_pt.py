"""Private Actors organizations, slice A2b: an organization's petitions, the law pledge, the talks, Call Off the Strike and
the Union's two armed verbs (docs/superpowers/specs/2026-12-01-pa-organizations-design.md § 10.2, § 10.3, § 10.4,
§ 10.8, § 21.5, § 21.17; private_actors.md § Organizations).

Each figure is evaluated from the script (te_pa_org_pt_values.txt, te_pa_orgv_values.txt and the values they read, by
test_pa_osa's evaluator) and held to a Python model written from the design's figures, so a play-test that moves one
hears of it here. Pinned:

- the Demand's law list: append-only (a save holds a law's number), each law real and in a labor group the Union's
  ideology approves of; the generated reading names each in order;
- the petition's kind on the firms' frame: its own code (7), its own country references (no firm reader compares a
  movement with a company), the frame's steps branch on them, and the firms' six kinds are untouched;
- an AI government's answer (the lean) for each ask, and that it never pledges a law its governing groups do not want;
- the talks' asks, sizes and order, a counter's price and the answer after it, and the AI's choice;
- Call Off the Strike's price and limits; Sabotage's cut and Assassinate's chance; how often each can come;
- the ledger codes' lines and the self-check's two answers.

Run: .venv/bin/python -m pytest test_pa_org_pt.py -q
"""

import itertools
import math
import re
import unittest
from pathlib import Path

import test_pa_osa as osa
from test_pa_org import block, cfg, items, parse, text

ROOT = Path(__file__).resolve().parent

PT_VALUES = "common/script_values/te_pa_org_pt_values.txt"
PT_TRIGGERS = "common/scripted_triggers/te_pa_org_pt_triggers.txt"
PT_EFFECTS = "common/scripted_effects/te_pa_org_pt_effects.txt"
ORGV_VALUES = "common/script_values/te_pa_orgv_values.txt"
ORGV_TRIGGERS = "common/scripted_triggers/te_pa_orgv_triggers.txt"
ORGV_EFFECTS = "common/scripted_effects/te_pa_orgv_effects.txt"
OSA_EFFECTS = "common/scripted_effects/te_pa_osa_effects.txt"
MOVES_EFFECTS = "common/scripted_effects/te_pa_moves_effects.txt"
MOVES_VALUES = "common/script_values/te_pa_moves_values.txt"
MOVES_TRIGGERS = "common/scripted_triggers/te_pa_moves_triggers.txt"
EVENTS = "events/te_pa_org_events.txt"
LOC_MISC = "localization/english/te_miscellaneous_l_english.yml"
LOC_EVENTS = "localization/english/te_events_l_english.yml"
LOC_NOTES = "localization/english/te_notifications_l_english.yml"

# The list as this slice shipped it: a later slice appends, never reorders or removes (a record keeps the number).
SHIPPED_DEMAND_LAWS = ("law_worker_protections", "law_compulsory_primary_school", "law_right_to_associate",
                       "law_factory_councils", "law_pro_labor_ministry_of_labor")

_CACHE: dict = {}


def values() -> dict:
    if "v" not in _CACHE:
        merged = dict(osa.values())
        for rel in (ORGV_VALUES, PT_VALUES, "common/script_values/te_pa_org_values.txt"):
            merged.update(parse(rel))
        _CACHE["v"] = merged
    return _CACHE["v"]


class PtEval(osa.OsaEval):
    def __init__(self, env: dict, laws=()):
        super().__init__(env, laws)
        self.values = values()


def val(name: str, env=None) -> float:
    return PtEval(dict(env or {})).value(name)


def fig(name: str) -> float:
    return float(values()[name][1])


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def one_line(rel: str, name: str) -> str:
    return re.sub(r"\s+", " ", block(rel, name))


# ---------------------------------------------------------------------------
# The Demand's laws (§ 21.5)
# ---------------------------------------------------------------------------


def labor_ideology_stances() -> dict:
    """The mod's ideology_labor_movement (REPLACE: in common/ideologies/modified.txt): law -> stance."""
    src = text("common/ideologies/modified.txt")
    m = re.search(r"^REPLACE:ideology_labor_movement = \{(.*?)^\}", src, re.M | re.S)
    assert m, "no ideology_labor_movement"
    out = {}
    for group, body in re.findall(r"(lawgroup_\w+) = \{([^{}]*)\}", m.group(1)):
        for law, stance in re.findall(r"(law_[\w-]+) = (\w+)", body):
            out[law] = (group, stance)
    return out


class DemandLawsTest(unittest.TestCase):
    def test_append_only(self):
        self.assertEqual(tuple(cfg.ORG_DEMAND_LAWS[:len(SHIPPED_DEMAND_LAWS)]), SHIPPED_DEMAND_LAWS)
        self.assertEqual(len(set(cfg.ORG_DEMAND_LAWS)), len(cfg.ORG_DEMAND_LAWS))

    def test_each_is_a_labor_law_the_union_wants(self):
        stances = labor_ideology_stances()
        laws = osa.law_names()
        for law in cfg.ORG_DEMAND_LAWS:
            with self.subTest(law=law):
                self.assertIn(law, laws)
                group, stance = stances[law]
                self.assertIn(group, cfg.LABOR_LAW_GROUPS)
                self.assertIn(stance, ("approve", "strongly_approve"))

    def test_the_generated_reading_numbers_them_in_order(self):
        gen = block("common/script_values/te_pa_gen_values.txt", "te_pa_gen_od_law_n")
        got = re.findall(r"this = law_type:(law_[\w-]+) \} add = (\d+)", gen)
        self.assertEqual(got, [(law, str(n)) for n, law in enumerate(cfg.ORG_DEMAND_LAWS, 1)])

    def test_the_demand_pressure_needs_a_listed_law(self):
        # § 10.6's Demand reads 0 where its movement's most desired law is not one it may petition for
        body = one_line(ORGV_VALUES, "te_pa_p_o_demand_value")
        self.assertIn("te_pa_gen_od_law_n > 0", body)


# ---------------------------------------------------------------------------
# The petition's kind on the firms' frame (§ 10.4, § 21.5)
# ---------------------------------------------------------------------------


class KindTest(unittest.TestCase):
    def test_its_own_code(self):
        self.assertEqual(fig("te_pa_move_code_org"), 7)
        firms = {k: v for k, (_o, v) in parse(MOVES_VALUES).items() if k.startswith("te_pa_move_code_")}
        self.assertNotIn("te_pa_move_code_org", firms)
        self.assertNotIn("7", {str(v) for v in firms.values()})

    def test_its_own_references(self):
        # no firm reader of te_pa_move_firm / te_pa_move_cand ever holds a movement: the petition is te_pa_move_org,
        # the candidate te_pa_move_ocand, and nothing here writes the firms' two
        for rel in (PT_EFFECTS, OSA_EFFECTS, ORGV_EFFECTS):
            src = text(rel)
            with self.subTest(file=rel):
                self.assertNotRegex(src, r"name = te_pa_move_(firm|cand) ")
        declare = one_line(PT_EFFECTS, "te_pa_org_pt_declare")
        self.assertIn("name = te_pa_move_org value = var:te_pa_move_ocand", declare)
        self.assertIn("name = te_pa_move_kind value = te_pa_move_code_org", declare)

    def test_the_frame_branches_on_them(self):
        self.assertIn("te_pa_org_pt_none = yes", one_line(MOVES_TRIGGERS, "te_pa_move_slot_open"))
        self.assertIn("NOT = { has_variable = te_pa_move_org }", one_line(PT_TRIGGERS, "te_pa_org_pt_none"))
        self.assertIn("has_variable = te_pa_move_org } te_pa_org_pt_monthly = yes",
                      one_line(MOVES_EFFECTS, "te_pa_move_monthly"))
        self.assertIn("has_variable = te_pa_move_ocand } te_pa_org_pt_settle = yes",
                      one_line(MOVES_EFFECTS, "te_pa_move_settle"))
        self.assertIn("te_pa_move_org", one_line(MOVES_EFFECTS, "te_pa_move_clear"))
        for var in ("te_pa_move_ocand", "te_pa_move_ocand_ask"):
            self.assertIn(var, one_line(MOVES_EFFECTS, "te_pa_move_cand_clear"))

    def test_a_petition_waits_its_turn_and_lands_on_no_frozen_organization(self):
        may = one_line(PT_TRIGGERS, "te_pa_org_pt_may")
        for line in ("te_pa_org_frozen = no", "te_pa_org_pt_v_again <= te_history_month_index",
                     "te_pa_org_talks_running = no", "owner = { te_pa_move_slot_open = yes }"):
            self.assertIn(line, may)
        for ask in ("demand", "recog", "terms"):
            self.assertIn("te_pa_org_pt_may = yes", one_line(PT_TRIGGERS, f"te_pa_orgv_can_{ask}"))
        self.assertIn("te_pa_org_frozen = no", one_line(PT_EFFECTS, "te_pa_org_pt_monthly"))
        self.assertIn("owner = { te_pa_pt_law_gap_over = yes }", one_line(PT_TRIGGERS, "te_pa_orgv_can_demand"))
        self.assertIn("te_pa_osa_terms_waited = yes", one_line(PT_TRIGGERS, "te_pa_orgv_can_terms"))

    def test_the_event_clears_the_move_first(self):
        close = block(PT_EFFECTS, "te_pa_org_pt_close")
        self.assertLess(close.index("te_pa_move_clear = yes"), close.index("trigger_event"))
        now = block(PT_EFFECTS, "te_pa_org_pt_answer_now")
        self.assertLess(now.index("te_pa_move_clear = yes"), now.index("te_pa_org_pt_$SHAPE$ = yes"))

    def test_a_wait_of_five_years(self):
        self.assertEqual(fig("te_pa_org_pt_wait_months"), 60)
        for shape in ("stand", "refuse"):
            self.assertIn("te_pa_org_pt_again", one_line(PT_EFFECTS, f"te_pa_org_pt_{shape}"))


# ---------------------------------------------------------------------------
# An AI government's answer (§ 21.5)
# ---------------------------------------------------------------------------


def lean_model(ask, stance=0, ig_gov=False, stage=1, hostile=0, terms_value=50):
    if ask == 1:
        out = stance * 0.25
    elif ask == 2:
        out = 1 if (ig_gov or (stage == 2 and hostile <= 0)) else -1
    else:
        out = (terms_value - 50) / 25
    return clamp(out, -1.5, 1.5)


class AiAnswerTest(unittest.TestCase):
    def lean(self, ask, stance=0, ig_gov=False, stage=1, hostile=0, terms_value=50):
        env = {"var:te_pa_org_pt_ask": ask, "te_pa_gen_od_gov_stance": stance, "te_pa_v_stage": stage,
               "te_pa_org_pt_demand_hostile_n": hostile, "te_pa_org_terms_value": terms_value,
               "te_pa_org_terms_line": 50}
        if ig_gov:
            env["var:te_pa_ig_gov"] = 1
        return val("te_pa_org_pt_ai_lean", env)

    def test_the_lean_for_each_ask(self):
        for stance in range(-8, 9):
            self.assertAlmostEqual(self.lean(1, stance=stance), lean_model(1, stance=stance))
        for ig_gov, stage, hostile in itertools.product((False, True), (1, 2), (0, 1, 2)):
            self.assertEqual(self.lean(2, ig_gov=ig_gov, stage=stage, hostile=hostile),
                             lean_model(2, ig_gov=ig_gov, stage=stage, hostile=hostile))
        for tv in range(-20, 131, 5):
            self.assertAlmostEqual(self.lean(3, terms_value=tv), lean_model(3, terms_value=tv))

    def test_it_never_pledges_a_law_its_government_does_not_want(self):
        # the AI's answer grants a Demand only where it can be given and the governing groups' stance is above 0
        body = one_line(PT_EFFECTS, "te_pa_org_pt_ai_answer")
        self.assertIn("te_pa_org_pt_grantable = yes", body)
        self.assertIn("NOT = { AND = { var:te_pa_org_pt_ask ?= 1 te_pa_gen_od_gov_stance <= 0 } }", body)
        # withheld, it stands aside with its reason (17)
        self.assertIn("name = te_pa_org_pt_why value = 17", body)

    def test_the_reasons(self):
        for ask, code in ((1, 5), (2, 300), (3, 301)):
            self.assertEqual(val("te_pa_org_pt_ai_why_code", {"var:te_pa_org_pt_ask": ask}), code)
        cl = text("common/customizable_localization/te_pa_org_pt_custom_loc.txt")
        for code in (1, 5, 17, 300, 301):
            self.assertIn(f"var:te_pa_l_why ?= {code} }}\n\t\tlocalization_key = te_pa_why_{code}", cl)


# ---------------------------------------------------------------------------
# The pledge (§ 10.4, § 10.7)
# ---------------------------------------------------------------------------


class PledgeTest(unittest.TestCase):
    def test_the_figures(self):
        self.assertEqual((fig("te_pa_org_pl_months"), fig("te_pa_org_pl_kept_fv"), fig("te_pa_org_pl_broke_fv"),
                          fig("te_pa_org_pl_broke_griev"), fig("te_pa_org_pl_kept_recent")), (24, 30, 30, 1, 3))

    def test_kept_counts_as_not_shut_out_for_three_months(self):
        self.assertIn("te_pa_org_pl_kept_lately = yes", one_line("common/scripted_triggers/te_pa_org_triggers.txt",
                                                                 "te_pa_org_not_shut"))
        for month, kept in ((1000, True), (998, True), (997, False), (None, False)):
            env = {"te_history_month_index": 1000}
            if month is not None:
                env["var:te_pa_org_pl_kept_month"] = month
            got = val("te_pa_org_pl_v_kept", env) > val("te_pa_org_pl_kept_since", env)
            self.assertEqual(got, kept, month)

    def test_nothing_enacts_the_law(self):
        for rel in (PT_EFFECTS, OSA_EFFECTS, ORGV_EFFECTS):
            code = "\n".join(ln.split("#", 1)[0] for ln in text(rel).splitlines())
            self.assertNotIn("activate_law", code, rel)
            self.assertNotIn("start_enactment", code, rel)

    def test_a_frozen_organizations_deadline_waits(self):
        month = one_line(OSA_EFFECTS, "te_pa_osa_month")
        self.assertIn("te_pa_org_pl_until", month)


# ---------------------------------------------------------------------------
# The talks (§ 10.8)
# ---------------------------------------------------------------------------


def asks_model(banned=False, demand_open=False, recognizes=False, convict_value=0.0, restrained=False):
    """The asks it states, (code, size), largest first, at most three; the order fixed on a tie (lift, demand,
    recognition, amnesty, posture)."""
    sizes = [(4, 20 if banned else 0), (1, 15 if demand_open else 0), (2, 15 if recognizes else 0),
             (5, max(0.0, -convict_value)), (6, 5 if restrained else 0)]
    stated = [(c, s) for c, s in sizes if s > 0]
    stated.sort(key=lambda cs: -cs[1])
    return stated[:3]


class TalksTest(unittest.TestCase):
    def test_each_asks_size(self):
        base = {"te_pa_ml_repress_banned": 20, "te_pa_org_terms_demand": 15, "te_pa_ml_recog_pts": 15,
                "te_pa_ml_repress_restrained": 5}
        self.assertEqual(val("te_pa_org_talks_ask_lift", dict(base, **{"var:te_pa_org_banned": 1})), 20)
        self.assertEqual(val("te_pa_org_talks_ask_lift", base), 0)
        self.assertEqual(val("te_pa_org_talks_ask_recog", dict(base, te_pa_osa_terms_recognizes=True)), 15)
        self.assertEqual(val("te_pa_org_talks_ask_recog", dict(base, te_pa_osa_terms_recognizes=False)), 0)
        for conv in (0, -5, -15):
            self.assertEqual(val("te_pa_org_talks_ask_amnesty", dict(base, te_pa_ml_convict_value=conv)), -conv)
        self.assertEqual(val("te_pa_org_talks_ask_posture", dict(base, **{"var:te_pa_posture": -1})), 5)
        self.assertEqual(val("te_pa_org_talks_ask_posture", dict(base, **{"var:te_pa_posture": 0})), 0)

    def test_the_counter_and_the_answer(self):
        self.assertEqual((fig("te_pa_org_talks_counter_fv"), fig("te_pa_org_talks_drop_cost"),
                          fig("te_pa_org_talks_pen_step")), (10, 10, 15))
        for d1, d2, pen, tv in itertools.product((False, True), (False, True), (None, 15, 30), (40, 60, 80)):
            env = {"te_pa_org_terms_value": tv}
            if d1:
                env["var:te_pa_org_talks_d1"] = 1
            if d2:
                env["var:te_pa_org_talks_d2"] = 2
            if pen:
                env["var:te_pa_org_talks_pen"] = pen
            want = tv - 10 * d1 - 10 * d2 - (pen or 0)
            self.assertEqual(val("te_pa_org_talks_answer_value", env), want)

    def test_the_rounds(self):
        tick = one_line(PT_EFFECTS, "te_pa_org_talks_tick")
        self.assertIn("te_pa_org_talks_answer_value >= te_pa_org_terms_line", tick)
        self.assertIn("te_pa_org_talks_round >= 3", tick.replace("var:", ""))
        # a counter never drops the last ask, and at most two are dropped
        counterable = one_line(PT_TRIGGERS, "te_pa_org_talks_counterable")
        self.assertIn("has_variable = te_pa_org_talks_a2", counterable)
        self.assertIn("NOT = { has_variable = te_pa_org_talks_d2 }", one_line(PT_TRIGGERS, "te_pa_org_talks_droppable"))

    def test_the_ai_chooses_in_this_order(self):
        branches = [(k, [kk for kk, _o, _x in items(v) if kk != "limit"]) for k, _o, v in
                     items(parse(PT_EFFECTS)["te_pa_org_talks_ai"][1])]
        self.assertEqual(branches, [("if", ["te_pa_org_talks_break_off"]), ("else_if", ["te_pa_org_talks_accept"]),
                                    ("else_if", ["te_pa_org_talks_counter"]), ("else", ["te_pa_org_talks_break_off"])])
        ai = one_line(PT_EFFECTS, "te_pa_org_talks_ai")
        self.assertLess(ai.index("te_pa_org_talks_foe_governs = yes"), ai.index("te_pa_org_talks_ai_accepts = yes"))
        self.assertEqual(fig("te_pa_org_talks_ai_hostile_most"), 1)
        # it accepts whole where its Demand is not asked, or few governing groups stand against the law
        accepts = one_line(PT_TRIGGERS, "te_pa_org_talks_ai_accepts")
        self.assertIn("NOT = { te_pa_org_talks_keeps = { A = 1 } }", accepts)
        self.assertIn("te_pa_org_talks_hostile_n <= te_pa_org_talks_ai_hostile_most", accepts)

    def test_break_off_costs(self):
        self.assertEqual((fig("te_pa_org_talks_break_griev"), fig("te_pa_org_talks_break_outrage")), (1, 5))
        brk = one_line(PT_EFFECTS, "te_pa_org_talks_break_off")
        self.assertIn("te_pa_org_terms_break = { VERB = 396 NOTE = no }", brk)

    def test_the_settlement_grants_what_was_kept(self):
        settle = one_line(OSA_EFFECTS, "te_pa_org_terms_settle")
        for piece in ("te_pa_org_pl_take = { LAW = te_pa_org_demand }", "te_pa_org_talks_close = yes"):
            self.assertIn(piece, settle)


# ---------------------------------------------------------------------------
# Call Off the Strike (§ 10.2)
# ---------------------------------------------------------------------------


class CallOffTest(unittest.TestCase):
    def test_the_price(self):
        for mil in range(0, 101, 10):
            for griev in range(0, 11, 2):
                env = {"te_pa_v_mil": mil, "te_pa_v_griev": griev}
                self.assertEqual(val("te_pa_ofv_price_calloff", env), osa.price_model(15, mil, griev), (mil, griev))

    def test_once_a_year_and_six_months_without_a_strike(self):
        self.assertIn("te_pa_ofv_calloff_waited = yes", one_line(PT_TRIGGERS, "te_pa_ofv_can_calloff"))
        self.assertIn("te_pa_ofv_v_calloff <= te_pa_osa_since_12", one_line(PT_TRIGGERS, "te_pa_ofv_calloff_waited"))
        self.assertEqual(fig("te_pa_ofv_calloff_bar_months"), 6)
        self.assertIn("te_pa_ofv_v_calloff <= te_pa_ofv_calloff_bar_since",
                      one_line(ORGV_TRIGGERS, "te_pa_orgv_can_strike"))

    def test_it_ends_the_strike_and_eases_the_entry(self):
        body = one_line(PT_EFFECTS, "te_pa_ofv_calloff")
        self.assertEqual(body.count("te_pa_strike_ease = yes"), 2)
        self.assertIn("te_pa_row_sync = yes", body)


# ---------------------------------------------------------------------------
# The Union's armed verbs (§ 10.3, § 10.7)
# ---------------------------------------------------------------------------


def reach(arm):
    return clamp(arm / 50, 0.2, 1.5)


def assn_model(ha, police, arm):
    out = max(0.0, 50 - 5 * ha - 15 * police) * reach(arm)
    return float(math.floor(min(95.0, out) + 0.5))


class ArmedVerbTest(unittest.TestCase):
    def test_sabotage_cut(self):
        for arm in (0, 10, 25, 50, 75, 100):
            env = {"te_pa_v_arm": arm}
            self.assertAlmostEqual(val("te_pa_orgv_sabot_cut_value", env), 15 * reach(arm))
        self.assertEqual(fig("te_pa_orgv_sabot_floor"), 1)

    def test_assassinate_chance(self):
        for ha, police, arm in itertools.product(range(0, 6), (False, True), (0, 25, 50, 75, 100)):
            env = {"te_pa_v_arm": arm, "te_pa_org_home_affairs_level": ha, "te_pa_orgv_secret_police": police}
            self.assertEqual(val("te_pa_orgv_assn_chance", env), assn_model(ha, police, arm), (ha, police, arm))

    def test_how_often(self):
        # once in five years, and a 10% roll at a turn (a yearly turn): at most one attempt in five years
        self.assertEqual((fig("te_pa_orgv_assn_years_months"), fig("te_pa_orgv_assn_roll")), (60, 10))
        self.assertIn("te_pa_orgv_v_assn <= te_pa_orgv_assn_since", one_line(ORGV_TRIGGERS, "te_pa_orgv_can_assassinate"))

    def test_at_armed_alone(self):
        for verb in ("sabotage", "assassinate"):
            self.assertEqual(one_line(ORGV_TRIGGERS, f"te_pa_orgv_kit_{verb}").strip(" {}"), "te_pa_v_stage = 4")

    def test_the_executive_is_mortal_and_let_go_first(self):
        self.assertIn("is_immortal = no", one_line(ORGV_TRIGGERS, "te_pa_orgv_tgt_assn"))
        kill = block(ORGV_EFFECTS, "te_pa_orgv_assn_kill")
        self.assertLess(kill.index("te_pa_exec"), kill.index("kill_character"))

    def test_the_self_check_can_fail(self):
        read = block(ORGV_EFFECTS, "te_pa_orgv_selfcheck_assn_read")
        self.assertIn("TE_SELF_CHECK OK org_assassin_exec", read)
        self.assertIn("TE_SELF_CHECK BROKEN org_assassin_exec", read)
        self.assertIn("te_pa_orgv_victim", read)


# ---------------------------------------------------------------------------
# The ledger and the text
# ---------------------------------------------------------------------------

CODES = (386, 390, 391, 392, 393, 394, 395, 396, 397, 398, 399, 405, 406, 407, 408, 409, 410, 411)


class LedgerTest(unittest.TestCase):
    def test_each_code_has_its_line(self):
        cl = text("common/customizable_localization/te_pa_custom_loc.txt")
        loc = text(LOC_MISC)
        for n in CODES:
            with self.subTest(code=n):
                self.assertIn(f"var:te_pa_l_verb ?= {n} }}\n\t\tlocalization_key = te_pa_ledger_verb_{n}", cl)
                self.assertRegex(loc, rf"(?m)^ te_pa_ledger_verb_{n}:0 \"")

    def test_a_secret_lines_text_names_no_author_and_no_unknown_notice_names_one(self):
        notes = text(LOC_NOTES)
        for key in ("te_pa_org_sabotage_unknown", "te_pa_org_assn_unknown"):
            for part in ("name", "desc"):
                line = re.search(rf"(?m)^ notification_{key}_{part}:0 \"(.*)\"$", notes).group(1)
                self.assertNotIn("te_pa_note_mv", line, key)

    def test_the_events_keys(self):
        ev = text(EVENTS)
        loc = text(LOC_EVENTS)
        for key in sorted(set(re.findall(r"\b(te_pa_org\.(?:5|10|11)\.\w+)", ev))):
            with self.subTest(key=key):
                self.assertRegex(loc, rf"(?m)^ {re.escape(key)}:0 \"")


if __name__ == "__main__":
    unittest.main()
