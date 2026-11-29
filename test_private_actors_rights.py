"""Private Actors, concessions: the petition for investment rights (spec
docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.5, "The petition for investment rights",
and § 7 fact 2; plan docs/superpowers/plans/2026-11-29-private-actors-concessions.md Task C5).

What is pinned here:

- kind rights is code 6 on the declared-move frame: its end event te_pa.160, its place in the AI probe's PA_KINDS,
  and its declaring verb after the law's in Cheaper Inputs' list and after the charter's in Dominance's;
- the firm asks only for its ask (C2's te_pa_cn_ask): a foreign country's state whose host could grant a basis, with
  no pledge running and the wait since a refusal over; the ask is read again before the nomination (it may be two
  years old), and a stale one is dropped;
- Grant is a pledge of three years (te_pa_rp_state, _host, _until), kept at once where a basis already stands, and
  nothing where the state is no longer a foreign country's; it reads the basis as a trigger after saving only scopes,
  so the option's and the box's tooltip walks read nothing they set and show what the click does;
- an AI government withholds a Grant it could not keep (reason 22): no basis there and no treaty it could make now;
- a concession with no basis counts toward no cap, and is its firm's ask first; a kept pledge opens no second
  concession in a state;
- the pledge is kept (any basis there, P18: line 162, Connections, the opening at once or at the next turn, P20),
  broken at its deadline (163, counted as a refusal, P21) or lapses when the state changes hands (164), in that
  order, and every ending drops the four te_pa_rp_ variables and the ask;
- an AI home's government makes the treaty from script behind a can_create_treaty identical to it (P22), binding
  for te_pa_rp_treaty_years, line 165 and the self-check rights_treaty in the same block; never a player's;
- an AI government's lean (rank, bloc, relations, the executive's group) and its reasons 18-21, each with its line;
- the lines 162-165 in the custom loc and the probe's PA_LEDGER; the host told of the petition (§ 12.2 rule 3, a
  move abroad's mark, kind 8 of te_pa_fm_kind); the firm's clear takes the pledge;
- the rule off keeps the pledge and the ask it rests on (the owner, 2026-11-29: "let's keep for now"), as a law
  pledge is kept: the teardown drops neither, and the first pulse back (te_pa_rights_resume, from te_pa_resume)
  gives the pledge's month stamps the months the rule was off, before te_pa_rights_monthly reads a pledge; a
  petition awaiting its answer goes with the rule, and the five years' wait runs on.

Run: .venv/bin/python -m pytest test_private_actors_rights.py -q
"""

import re
import unittest

from test_private_actors_basis import ROOT, block, chain, gen_ai_probe, get, items, parse, te_pa, text, walk

RIGHTS_EFFECTS = "common/scripted_effects/te_pa_rights_effects.txt"
RIGHTS_TRIGGERS = "common/scripted_triggers/te_pa_rights_triggers.txt"
RIGHTS_VALUES = "common/script_values/te_pa_rights_values.txt"
MOVES_EFFECTS = "common/scripted_effects/te_pa_moves_effects.txt"
MOVES_VALUES = "common/script_values/te_pa_moves_values.txt"
TRUST_EFFECTS = "common/scripted_effects/te_pa_trust_effects.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
MESSAGES = "common/messages/te_pa_messages.txt"
EVENTS = "events/te_pa_abroad_events.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"
PLEDGE = ["te_pa_rp_state", "te_pa_rp_host", "te_pa_rp_until", "te_pa_rp_reminded"]


def loc_keys() -> dict:
    out = {}
    for path in (ROOT / "localization" / "english").glob("*.yml"):
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r"\s*([\w.]+):\d*\s+\"(.*)\"\s*(#.*)?$", line)
            if m:
                out[m.group(1)] = m.group(2)
    return out


def custom_branches(custom: dict, key: str, var: str) -> dict:
    """A custom loc's text branches keyed by the value its trigger reads for var ('fallback' for none)."""
    out = {}
    for k, _op, value in items(custom[key][1]):
        if k != "text":
            continue
        body = {kk: vv for kk, _o, vv in items(value)}
        trigger = {kk: vv for kk, _o, vv in items(body["trigger"])} if "trigger" in body else {}
        out.setdefault(trigger.get(var, "fallback"), body["localization_key"])
    return out


class KindTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.moves = text(MOVES_EFFECTS)
        cls.values = parse(MOVES_VALUES)

    def test_rights_is_kind_6_with_its_end_event(self):
        self.assertEqual(self.values["te_pa_move_code_rights"][1], "6")
        end = block(self.moves, "te_pa_move_end")
        self.assertRegex(end, r"var:te_pa_move_kind \?= 6 \}\s*te_pa_move_close = \{ KIND = rights EVENT = te_pa\.160 \}")
        self.assertEqual(gen_ai_probe.PA_KINDS[5], "rights")
        self.assertEqual(len(gen_ai_probe.PA_KINDS), 6)

    def test_the_early_answer_takes_protections_form(self):
        now = block(self.moves, "te_pa_move_answer_now")
        start = now.index("var:te_pa_move_kind ?= 6")
        branch = now[start:now.index("else = {", start)]
        clear = branch.index("te_pa_move_clear = yes")
        self.assertLess(clear, branch.index("te_pa_row_sync = yes"))
        self.assertLess(branch.index("set_variable = { name = te_pa_move_why value = 0 }"),
                        branch.index("te_pa_move_$SHAPE$ = { KIND = rights }"))
        self.assertLess(clear, branch.index("te_pa_move_$SHAPE$ = { KIND = rights }"))

    def test_the_reasons_18_to_21_are_listed(self):
        # 17 is the law's withholding (the Standing branch, merged first), so rights' four start at 18
        listing = text(MOVES_VALUES)
        for code in (18, 19, 20, 21):
            self.assertRegex(listing, rf"#\s+{code} ")


class AskTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.triggers = parse(RIGHTS_TRIGGERS)
        cls.effects = text(RIGHTS_EFFECTS)

    def test_rights_asks_for_the_ask(self):
        body = self.triggers["te_pa_can_declare_rights"][1]
        parts = [(k, o, v) for k, o, v in items(body)]
        self.assertEqual(parts[0], ("te_pa_move_open", "=", "yes"))
        flat = {(k, v) for k, _o, v in parts if isinstance(v, str)}
        self.assertIn(("te_pa_can_open_concession_but_money", "yes"), flat)
        self.assertIn(("has_variable", "te_pa_cn_ask"), flat)
        nots = [v for k, _o, v in parts if k == "NOT"]
        self.assertIn([("has_variable", "te_pa_rp_state")], [[(k, v) for k, _o, v in items(n)] for n in nots])
        self.assertIn(("te_pa_wait_over", "=", {"VAR": ("=", "te_pa_rights_again")}),
                      [(k, o, v) for k, o, v in parts if k == "te_pa_wait_over"])
        ask = get(body, "var:te_pa_cn_ask")
        ask_parts = [(k, v) for k, _o, v in items(ask)]
        self.assertEqual(ask_parts[0], ("exists", "owner"))
        self.assertIn(("NOT", {"owner": ("=", "scope:te_pa_home")}), ask_parts)
        self.assertIn(("te_pa_cn_ask_ok", "yes"), ask_parts)
        # the ask is read null-safe
        self.assertRegex(text(RIGHTS_TRIGGERS), r"var:te_pa_cn_ask \?= \{")

    def test_the_ask_is_read_again_before_the_nomination(self):
        declare = block(self.effects, "te_pa_do_declare_rights")
        # the firm is the basis write's scope:te_pa_cn_firm, saved before the write
        self.assertLess(declare.index("save_scope_as = te_pa_cn_firm"), declare.index("te_pa_cn_basis_write = yes"))
        nominate = declare.index("te_pa_move_nominate = { KIND = rights }")
        self.assertLess(declare.index("te_pa_cn_basis_write = yes"), nominate)
        self.assertLess(declare.index("save_scope_as = te_pa_move_nom_target"), nominate)
        # only where it still has no basis and its state is still its host's
        self.assertIn("var:te_pa_cn_basis_now ?= 0", declare)
        self.assertIn("owner ?= scope:te_pa_rp_ask_host", declare)
        # a stale ask goes (a basis there: the search after the list opens there; the state changed hands)
        stale = declare[declare.index("else = {"):]
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_ask }", stale)
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_ask_host }", stale)
        self.assertGreater(declare.rindex("te_pa_drop = { VAR = te_pa_cn_basis_now }"), nominate)
        self.assertIn("te_pa_move_ask_clear = yes", declare)

    def test_rights_sits_in_both_lists(self):
        trust = text(TRUST_EFFECTS)
        inputs = block(trust, "te_pa_act_inputs")
        self.assertLess(inputs.index("te_pa_do_declare_law = yes"), inputs.index("te_pa_do_declare_rights = yes"))
        self.assertLess(inputs.index("te_pa_do_declare_rights = yes"), inputs.index("te_pa_do_press_cartel = yes"))
        dominance = block(trust, "te_pa_act_dominance")
        self.assertLess(dominance.index("te_pa_do_declare_charter = yes"),
                        dominance.index("te_pa_do_declare_rights = yes"))
        self.assertLess(dominance.index("te_pa_do_declare_rights = yes"), dominance.index("te_pa_do_form_cartel = yes"))
        effects = te_pa("common/scripted_effects")
        listed = {name for name, (_op, body) in effects.items() if name.startswith("te_pa_act_")
                  and any(k == "te_pa_do_declare_rights" for k, _o, _v in walk(body))}
        self.assertEqual(listed, {"te_pa_act_inputs", "te_pa_act_dominance"})


ABROAD_EFFECTS = "common/scripted_effects/te_pa_abroad_effects.txt"
ABROAD_TRIGGERS = "common/scripted_triggers/te_pa_abroad_triggers.txt"
ABROAD_VALUES = "common/script_values/te_pa_abroad_values.txt"


class NoBasisTest(unittest.TestCase):
    """A concession with no legal basis must not lock its firm out (the reviewers', 2026-11-29). The cap of two
    counted every concession, so a firm whose two read No Basis (any save from before this track, a subject broken
    free, a treaty ended) could neither search nor petition for the eight or so years they take to wear down; and the
    search skips a state the firm holds, so its ask could never name the place it most wants a basis in."""

    @classmethod
    def setUpClass(cls):
        cls.abroad = text(ABROAD_EFFECTS)
        cls.triggers = text(ABROAD_TRIGGERS)
        cls.values = parse(ABROAD_VALUES)
        cls.effects = text(RIGHTS_EFFECTS)

    def test_the_cap_counts_the_concessions_on_a_basis(self):
        room = block(self.triggers, "te_pa_can_open_concession_but_money")
        self.assertIn("te_pa_v_cn_based_n < te_pa_cn_max_firm", room)
        self.assertNotIn("te_pa_v_cn_n", room)
        based = [(k, v) for k, _o, v in items(self.values["te_pa_v_cn_based_n"][1])]
        self.assertEqual(based[0], ("value", "0"))
        # the tally's count, or every concession where the quarter has not tallied them yet
        self.assertEqual(get(get(self.values["te_pa_v_cn_based_n"][1], "if"), "value"), "var:te_pa_cn_based_n")
        self.assertEqual(get(get(self.values["te_pa_v_cn_based_n"][1], "else_if"), "value"), "var:te_pa_cn_n")
        # the quarter tallies it anew, under the slot's basis this quarter (saved before the tally)
        quarter = block(self.abroad, "te_pa_abroad_firm_quarter")
        self.assertLess(quarter.index("set_variable = { name = te_pa_cn_based_n value = 0 }"),
                        quarter.index("every_in_global_list"))
        tally = block(self.abroad, "te_pa_cn_tally")
        self.assertRegex(tally, r"limit = \{ scope:te_pa_cn_tally_state = \{ te_pa_cn_has_basis = \{ N = \$N\$ \} \} \}"
                                r"\s*change_variable = \{ name = te_pa_cn_based_n add = 1 \}")
        slot = block(self.abroad, "te_pa_cn_slot_quarter")
        self.assertLess(slot.index("te_pa_cn_save = { N = $N$ }"), slot.index("te_pa_cn_tally = { N = $N$ }"))
        # an opening counts at once, on its basis; the firm's clear drops it
        opened = block(self.abroad, "te_pa_cn_open")
        self.assertRegex(opened, r"limit = \{ var:te_pa_cn_basis_now > 0 \}\s*scope:te_pa_cn_firm = \{")
        self.assertIn("change_variable = { name = te_pa_cn_based_n add = 1 }", opened)
        self.assertLess(opened.index("te_pa_cn_based_n add = 1"), opened.index("remove_variable = te_pa_cn_basis_now"))
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_based_n }", block(self.abroad, "te_pa_cn_drop_firm"))

    def test_a_concession_with_no_basis_is_the_firms_ask(self):
        slot = block(self.abroad, "te_pa_cn_slot_quarter")
        self.assertLess(slot.index("te_pa_cn_tally = { N = $N$ }"), slot.index("te_pa_cn_held_ask_try = { N = $N$ }"))
        try_ = block(self.abroad, "te_pa_cn_held_ask_try")
        limit = try_[try_.index("limit = {"):try_.index("save_scope_as")]
        for needed in ("var:te_pa_c$N$_basis ?= 0", "te_pa_cn_ask_ok = yes", "NOT = { te_pa_cn_is_quiet = { N = $N$ } }",
                       "NOT = { var:te_pa_c$N$_answer ?= -1 }",
                       "var:te_pa_c$N$_str > scope:te_pa_cn_firm.var:te_pa_cn_hask_best"):
            self.assertIn(needed, limit)
        # the strongest, once the walk is done; staged before it, dropped after
        quarter = block(self.abroad, "te_pa_abroad_firm_quarter")
        walk = quarter.index("every_in_global_list")
        self.assertLess(quarter.index("set_variable = { name = te_pa_cn_hask_best value = 0 }"), walk)
        self.assertLess(quarter.index("clear_saved_scope = te_pa_cn_hask_pick"), walk)
        self.assertLess(walk, quarter.index("te_pa_cn_held_ask_write = yes"))
        self.assertLess(quarter.index("te_pa_cn_held_ask_write = yes"), quarter.index("te_pa_cn_drop_firm = yes"))
        write = block(self.abroad, "te_pa_cn_held_ask_write")
        for line in ("set_variable = { name = te_pa_cn_ask value = scope:te_pa_cn_hask_pick }",
                     "set_variable = { name = te_pa_cn_ask_host value = scope:te_pa_cn_hask_pick.owner }",
                     "set_variable = { name = te_pa_cn_ask_held value = 1 }"):
            self.assertIn(line, write)
        # none such left: an ask the quarter wrote goes, and only that one
        gone = write[write.index("else_if = {"):]
        self.assertIn("limit = { var:te_pa_cn_ask_held ?= 1 }", gone)
        for var in ("te_pa_cn_ask", "te_pa_cn_ask_host", "te_pa_cn_ask_held"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", gone)
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_hask_best }", write)

    def test_the_search_leaves_a_held_ask_alone(self):
        search = block(self.abroad, "te_pa_do_open_concession")
        start = search.index("te_pa_gen_cn_search = yes")
        ask = search[start:search.index("remove_variable = te_pa_cn_best")]
        sets = ask.index("set_variable = { name = te_pa_cn_ask value = scope:te_pa_cn_ask_pick }")
        drops = ask.index("te_pa_drop = { VAR = te_pa_cn_ask }")
        self.assertIn("NOT = { var:te_pa_cn_ask_held ?= 1 }", ask[:sets])
        self.assertIn("limit = { NOT = { var:te_pa_cn_ask_held ?= 1 } }", ask[sets:drops])
        self.assertNotRegex(ask, r"\n\telse = \{", "no branch writes over a held ask")

    def test_the_held_ask_goes_with_the_ask(self):
        for name, path in (("te_pa_rights_done", RIGHTS_EFFECTS), ("te_pa_do_declare_rights", RIGHTS_EFFECTS),
                           ("te_pa_abroad_clear", ABROAD_EFFECTS)):
            with self.subTest(effect=name):
                self.assertIn("te_pa_drop = { VAR = te_pa_cn_ask_held }", block(text(path), name))

    def test_a_kept_pledge_opens_no_second_concession_in_a_state(self):
        opened = block(self.effects, "te_pa_rights_open")
        guard = opened.index("limit = { NOT = { scope:te_pa_cn_pick = { te_pa_cn_holds_firm = yes } } }")
        # the wait goes, and the opening is tried, only where the firm holds nothing there
        self.assertLess(guard, opened.index("te_pa_drop = { VAR = te_pa_cn_again }"))
        self.assertLess(guard, opened.index("te_pa_cn_open = yes"))
        self.assertLess(opened.index("scope:te_pa_rp_st = { save_scope_as = te_pa_cn_pick }"), guard)
        # and te_pa_cn_site_ok, the opening's own test, never takes a state the firm holds
        site = block(self.triggers, "te_pa_cn_site_ok")
        self.assertIn("NOT = { te_pa_cn_holds_firm = yes }", site)


class GrantTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = text(RIGHTS_EFFECTS)
        cls.parsed = parse(RIGHTS_EFFECTS)
        cls.values = parse(RIGHTS_VALUES)

    def test_grant_is_a_pledge(self):
        grant = block(self.effects, "te_pa_answer_rights_grant")
        body = self.parsed["te_pa_answer_rights_grant"][1]
        # the state and its host saved, and the scopes its bases read, before any branch
        self.assertLess(grant.index("save_scope_as = te_pa_rp_st"), grant.index("te_pa_cn_basis_scopes = yes"))
        self.assertLess(grant.index("save_scope_as = te_pa_rp_host_now"), grant.index("te_pa_cn_basis_scopes = yes"))
        self.assertLess(grant.index("save_scope_as = te_pa_cn_firm"), grant.index("te_pa_cn_basis_scopes = yes"))
        self.assertLess(grant.index("te_pa_cn_basis_scopes = yes"), grant.index("if = {"))
        for scope in ("te_pa_cn_bstate", "te_pa_cn_bhost"):
            self.assertLess(grant.index(f"clear_saved_scope = {scope}"), grant.index("te_pa_cn_basis_scopes = yes"))
        # nothing staged: the walk reads the basis as the click does (WalkTest)
        self.assertNotIn("te_pa_cn_basis_write", grant)
        self.assertNotIn("te_pa_cn_basis_now", grant)
        branches = chain(body)
        self.assertEqual(len(branches), 2, "a moot grant, a grant that keeps at once, else the pledge")
        moot, stands = branches
        # no foreign country's state any more: nothing pledged, the moot reason
        self.assertEqual(get(moot[0], "te_pa_rp_host_ok"), "no")
        self.assertIn(("set_variable", {"name": ("=", "te_pa_move_why"), "value": ("=", "16")}),
                      [(k, v) for k, _o, v in walk(moot[1])])
        # a basis already there: kept at once, read as a trigger
        self.assertEqual(stands[0], {"scope:te_pa_rp_st": ("=", {"te_pa_cn_basis_any": ("=", "yes")})})
        self.assertIn("te_pa_rights_keep", [k for k, _o, _v in walk(stands[1])])
        # otherwise the pledge, three years on, in its tooltip
        rest = grant[grant.index("\n\telse = {"):]
        self.assertIn("text = te_pa_rp_pledge_tt", rest)
        for name, value in (("te_pa_rp_state", "scope:te_pa_rp_st"), ("te_pa_rp_host", "scope:te_pa_rp_host_now"),
                            ("te_pa_rp_until", "te_pa_rp_until_value")):
            self.assertIn(f"set_variable = {{ name = {name} value = {value} }}", rest)
        self.assertLess(rest.index("text = te_pa_rp_pledge_tt"), rest.index("name = te_pa_rp_state"))
        self.assertEqual(self.values["te_pa_rp_years"][1], "3")
        until = [(k, v) for k, _o, v in items(self.values["te_pa_rp_until_value"][1])]
        self.assertEqual(until, [("value", "te_pa_rp_years"), ("multiply", "te_pa_months_a_year"),
                                 ("add", "te_history_month_index")])

    def test_the_host_must_still_be_a_foreign_country(self):
        ok = [(k, v) for k, _o, v in items(parse(RIGHTS_TRIGGERS)["te_pa_rp_host_ok"][1])]
        self.assertEqual(ok[0], ("exists", "scope:te_pa_rp_host_now"))
        self.assertIn(("NOT", {"this": ("=", "scope:te_pa_home")}),
                      [(k, v) for k, _o, v in items(get(parse(RIGHTS_TRIGGERS)["te_pa_rp_host_ok"][1],
                                                         "scope:te_pa_rp_host_now"))])

    def test_stand_waits_and_refuse_costs_connections_too(self):
        for shape in ("stand", "refuse"):
            with self.subTest(shape=shape):
                body = block(self.effects, f"te_pa_answer_rights_{shape}")
                self.assertRegex(body, r"custom_tooltip = \{\s*text = te_pa_answer_wait_tt\s*set_variable = \{ name = "
                                       r"te_pa_rights_again value = te_pa_move_again_until \}")
                self.assertNotIn("te_pa_griev", body)
                self.assertNotIn("te_pa_rp_", body.replace("te_pa_rp_stand_tt", "").replace("te_pa_rp_refuse_tt", ""))
        self.assertNotIn("te_pa_conn", block(self.effects, "te_pa_answer_rights_stand"))
        # every refusal's Connections (RefusalTest in test_private_actors_moves.py), the cost a broken pledge has too,
        # so "counts as a refusal" in the pledge's texts means one thing
        refuse = block(self.effects, "te_pa_answer_rights_refuse")
        self.assertRegex(refuse, r"custom_tooltip = \{\s*text = te_pa_move_refuse_conn_tt\s*"
                                 r"te_pa_conn_set = \{ TO = te_pa_conn_after_refuse WHY = ev \}\s*\}")
        brk = block(self.effects, "te_pa_rights_break")
        self.assertIn("te_pa_conn_set = { TO = te_pa_conn_after_pt_refuse WHY = ev }", brk)
        politics = text("common/script_values/te_pa_politics_values.txt")
        self.assertIn("te_pa_conn_after_pt_refuse = {\n\tvalue = te_pa_conn_after_refuse\n}", politics)
        loc = loc_keys()
        for key in ("te_pa_row_rights_pledge_tt", "notification_te_pa_rights_broken_desc"):
            with self.subTest(key=key):
                self.assertIn("ScriptValue('te_pa_pt_refuse_conn')", loc[key])


class PledgeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = text(RIGHTS_EFFECTS)
        cls.parsed = parse(RIGHTS_EFFECTS)
        cls.values = parse(RIGHTS_VALUES)

    def test_the_month_walks_the_pledges(self):
        monthly = block(self.effects, "te_pa_rights_monthly")
        self.assertRegex(monthly, r"every_company = \{\s*limit = \{\s*has_variable = te_pa_rp_state\s*owner = root\s*\}"
                                  r"\s*te_pa_rights_pledge_monthly = yes")
        core = text(CORE_EFFECTS)
        pulse = block(core, "te_pa_monthly")
        self.assertLess(pulse.index("te_pa_politics_monthly = yes"), pulse.index("te_pa_rights_monthly = yes"))
        self.assertLess(pulse.index("te_pa_move_settle = yes"), pulse.index("te_pa_rights_monthly = yes"))

    def test_the_pledge_is_kept_broken_or_lapses(self):
        month = block(self.effects, "te_pa_rights_pledge_monthly")
        # lapse first, then keep, then break, then the reminder
        lapse = month.index("te_pa_rights_lapse = yes")
        keep = month.index("te_pa_rights_keep = yes")
        brk = month.index("te_pa_rights_break = yes")
        remind = month.index("post_notification = te_pa_rights_due")
        self.assertLess(lapse, keep)
        self.assertLess(keep, brk)
        self.assertLess(brk, remind)
        self.assertIn("te_pa_rp_stands = no", month[:lapse])
        # the keep reads the basis fresh: any basis (P18)
        self.assertLess(month.index("te_pa_cn_basis_write = yes"), keep)
        self.assertIn("var:te_pa_cn_basis_now > 0", month[month.index("te_pa_cn_basis_write = yes"):keep])
        self.assertIn("te_history_month_index >= var:te_pa_rp_until", month[keep:brk])
        self.assertIn("set_variable = { name = te_pa_rp_reminded value = 1 }", month[brk:])
        self.assertIn("is_ai = no", month[brk:])
        self.assertIn("te_pa_rp_left_value <= te_pa_rp_due_months", month[brk:])
        stands = [(k, v) for k, _o, v in items(parse(RIGHTS_TRIGGERS)["te_pa_rp_stands"][1])]
        self.assertEqual(stands[:2], [("exists", "scope:te_pa_rp_st"), ("exists", "scope:te_pa_rp_host_now")])
        self.assertEqual(stands[2], ("scope:te_pa_rp_st", {"owner": ("?=", "scope:te_pa_rp_host_now")}))

    def test_an_ai_home_tries_the_treaty_each_month(self):
        month = block(self.effects, "te_pa_rights_pledge_monthly")
        first_read = month.index("te_pa_cn_basis_write = yes")
        call = month.index("te_pa_rights_ai_treaty = yes")
        keep = month.index("te_pa_rights_keep = yes")
        # after the lapse, with no basis there yet, before the keep reads the basis again
        self.assertLess(month.index("te_pa_rights_lapse = yes"), first_read)
        self.assertLess(first_read, call)
        self.assertLess(call, keep)
        guard = month[month.rindex("limit = {", 0, call):call]
        self.assertIn("scope:te_pa_home = { is_ai = yes }", guard)
        self.assertIn("scope:te_pa_rp_st = { var:te_pa_cn_basis_now ?= 0 }", guard)
        again = month.index("te_pa_cn_basis_write = yes", call)
        self.assertLess(again, keep, "a treaty made now keeps the pledge now")

    def test_every_ending_drops_the_pledge_and_the_ask(self):
        done = block(self.effects, "te_pa_rights_done")
        self.assertIn("te_pa_rp_drop = yes", done)
        for var in ("te_pa_cn_ask", "te_pa_cn_ask_host"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", done)
        drop = block(self.effects, "te_pa_rp_drop")
        self.assertEqual(re.findall(r"te_pa_drop = \{ VAR = (\w+) \}", drop), PLEDGE)
        for name, verb in (("te_pa_rights_keep", 162), ("te_pa_rights_break", 163), ("te_pa_rights_lapse", 164)):
            with self.subTest(ending=name):
                body = block(self.effects, name)
                # the pledge goes first, so an ending runs once a pledge
                self.assertLess(body.index("te_pa_rights_done = yes"), body.index(f"VERB = {verb}"))

    def test_the_ask_goes_only_when_it_is_the_pledges_own(self):
        # a newer search that pointed the ask at another host keeps it; the same host, or nothing to compare, drops it
        done = block(self.effects, "te_pa_rights_done")
        body = self.parsed["te_pa_rights_done"][1]
        self.assertEqual([k for k, _o, _v in items(body)], ["te_pa_rp_drop", "if"])
        branch = get(body, "if")
        cases = sorted((k, o, str(v)) for k, o, v in items(get(get(branch, "limit"), "OR")))
        self.assertEqual(cases, sorted([("NOT", "=", str({"has_variable": ("=", "te_pa_cn_ask_host")})),
                                        ("NOT", "=", str({"exists": ("=", "scope:te_pa_rp_host_now")})),
                                        ("var:te_pa_cn_ask_host", "?=", "scope:te_pa_rp_host_now")]))
        self.assertEqual(sorted(re.findall(r"te_pa_drop = \{ VAR = (\w+) \}", done)),
                         ["te_pa_cn_ask", "te_pa_cn_ask_held", "te_pa_cn_ask_host"])
        # every caller has the pledge's host saved: the Grant's keep, and the month's keep, break and lapse
        grant = block(self.effects, "te_pa_answer_rights_grant")
        self.assertLess(grant.index("save_scope_as = te_pa_rp_host_now"), grant.index("te_pa_rights_keep = yes"))
        month = block(self.effects, "te_pa_rights_pledge_monthly")
        self.assertLess(month.index("var:te_pa_rp_host ?= { save_scope_as = te_pa_rp_host_now }"),
                        month.index("te_pa_rights_lapse = yes"))

    def test_a_kept_pledge_reads_the_site_again(self):
        # the ask may be years old: the opening reads te_pa_cn_site_has again, with the firm's type's buildings
        opened = block(self.effects, "te_pa_rights_open")
        pick = opened[opened.index("scope:te_pa_cn_pick = {", opened.index("te_pa_can_open_concession = yes")):]
        pick = pick[:pick.index("te_pa_v_funds")]
        self.assertIn("te_pa_cn_site_ok = yes", pick)
        self.assertIn("te_pa_gen_cn_site_has = yes", pick)
        # the generated trigger is the search's test for each type: its number (te_pa_gen_assess's te_pa_g_type) to
        # the MAIN and IN te_pa_gen_cn_search passes that type
        gen_fx = (ROOT / "common/scripted_effects/te_pa_gen_effects.txt").read_text(encoding="utf-8-sig")
        gen_tr = (ROOT / "common/scripted_triggers/te_pa_gen_triggers.txt").read_text(encoding="utf-8-sig")
        number = dict(re.findall(r"limit = \{ is_company_type = company_type:([\w-]+) \}\n\t\t# [^\n]*\n"
                                 r"\t\tset_variable = \{ name = te_pa_g_known value = 1 \}\n"
                                 r"\t\tset_variable = \{ name = te_pa_g_type value = (\d+) \}", gen_fx))
        search = block(gen_fx, "te_pa_gen_cn_search")
        wants = {number[c]: (m, i) for c, m, i in re.findall(
            r"is_company_type = company_type:([\w-]+) \}\n\t\tte_pa_cn_search_sites = \{ MAIN = (\w+) IN = (\w+) \}",
            search)}
        has = block(gen_tr, "te_pa_gen_cn_site_has")
        got = {n: (m, i) for n, m, i in re.findall(
            r"AND = \{ scope:te_pa_cn_firm = \{ var:te_pa_g_type \?= (\d+) \} "
            r"te_pa_cn_site_has = \{ MAIN = (\w+) IN = (\w+) \} \}", has)}
        self.assertGreater(len(wants), 100)
        self.assertEqual(len(wants), search.count("te_pa_cn_search_sites = {"))
        self.assertEqual(got, wants)

    def test_kept_writes_its_line_pays_and_opens(self):
        keep = block(self.effects, "te_pa_rights_keep")
        self.assertIn("te_pa_rights_line = { VERB = 162 }", keep)
        self.assertIn("te_pa_conn_set = { TO = te_pa_conn_after_rp_kept WHY = ev }", keep)
        self.assertIn("te_pa_rights_open = yes", keep)
        self.assertEqual(self.values["te_pa_rp_kept_conn"][1], "10")
        after = [(k, v) for k, _o, v in items(self.values["te_pa_conn_after_rp_kept"][1])]
        self.assertEqual(after, [("value", "te_pa_v_conn"), ("add", "te_pa_rp_kept_conn"), ("max", "100")])
        opened = block(self.effects, "te_pa_rights_open")
        # P20: the wait since its last look goes, so a firm that cannot open now looks at its next turn
        drop = opened.index("te_pa_drop = { VAR = te_pa_cn_again }")
        self.assertLess(drop, opened.index("te_pa_can_open_concession = yes"))
        self.assertIn("te_pa_cn_site_ok = yes", opened)
        self.assertIn("te_pa_cn_host_closed = { HOME = scope:te_pa_home }", opened)
        self.assertIn("te_pa_v_funds >= te_pa_cn_open_need_value", opened)
        spend = opened.index("te_pa_spend_funds = { AMOUNT = te_pa_cn_open_cost_value USE = abroad }")
        self.assertLess(spend, opened.index("te_pa_cn_open = yes"))
        self.assertLess(opened.index("set_variable = { name = te_pa_cn_open_paid value = var:te_pa_spend_amt }"),
                        opened.index("te_pa_cn_open = yes"))
        self.assertIn("set_variable = { name = te_pa_cn_again value = te_pa_cn_again_until }", opened[spend:])
        self.assertIn("scope:te_pa_rp_st = { save_scope_as = te_pa_cn_pick }", opened)

    def test_broken_counts_as_a_refusal(self):
        brk = block(self.effects, "te_pa_rights_break")
        self.assertIn("change_variable = { name = te_pa_griev add = 1 }", brk)
        self.assertIn("te_pa_conn_set = { TO = te_pa_conn_after_pt_refuse WHY = ev }", brk)
        self.assertIn("te_pa_rights_line = { VERB = 163 }", brk)
        self.assertIn("post_notification = te_pa_rights_broken", brk)
        self.assertIn("set_variable = { name = te_pa_rights_again value = te_pa_move_again_until }", brk)
        self.assertIn("is_ai = no", brk[:brk.index("post_notification")])
        lapse = block(self.effects, "te_pa_rights_lapse")
        self.assertNotIn("te_pa_griev", lapse)
        self.assertIn("te_pa_rights_line = { VERB = 164 }", lapse)

    def test_the_messages_exist(self):
        messages = parse(MESSAGES)
        loc = loc_keys()
        for name in ("te_pa_rights_due", "te_pa_rights_broken"):
            self.assertIn(name, messages)
            for part in ("name", "desc", "tooltip"):
                self.assertIn(f"notification_{name}_{part}", loc)


class TreatyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parsed = parse(RIGHTS_EFFECTS)
        cls.effects = text(RIGHTS_EFFECTS)
        cls.values = parse(RIGHTS_VALUES)

    def test_the_ai_treaty_is_guarded(self):
        body = self.parsed["te_pa_rights_ai_treaty"][1]
        branch = get(body, "if")
        self.assertEqual([(k, v) for k, _o, v in items(get(branch, "limit"))], [("te_pa_rp_treaty_ok", "yes")])
        guard = get(parse(RIGHTS_TRIGGERS)["te_pa_rp_treaty_ok"][1], "can_create_treaty")
        made = get(branch, "create_treaty")
        self.assertEqual(guard, made, "keep the create_treaty identical to te_pa_rp_treaty_ok's can_create_treaty")
        fields = {k: v for k, _o, v in items(made)}
        self.assertEqual(fields["first_country"], "scope:te_pa_rp_host_now")
        self.assertEqual(fields["second_country"], "scope:te_pa_home")
        self.assertEqual(fields["is_draft"], "no")
        self.assertEqual(get(fields["binding_period"], "years"), self.values["te_pa_rp_treaty_years"][1])
        self.assertEqual(self.values["te_pa_rp_treaty_years"][1], "5")
        articles = fields["articles_to_create"]
        self.assertEqual(len(articles) if isinstance(articles, list) else 1, 1, "one article")
        art = {k: v for k, _o, v in items(articles)}
        self.assertEqual(art, {"article": "foreign_investment_rights", "source_country": "scope:te_pa_rp_host_now",
                               "target_country": "scope:te_pa_home"})
        # the line and the self-check's arming in the same block, after the treaty
        whole = block(self.effects, "te_pa_rights_ai_treaty")
        self.assertLess(whole.index("create_treaty = {"), whole.index("te_pa_rights_line = { VERB = 165 }"))
        self.assertLess(whole.index("create_treaty = {"), whole.index("te_pa_debug_rt_arm = yes"))
        self.assertIn("# Keep identical to the can_create_treaty in te_pa_rp_treaty_ok", whole)
        self.assertIn("# Keep identical to the create_treaty in te_pa_rights_ai_treaty", text(RIGHTS_TRIGGERS))

    def test_never_a_treaty_with_a_players_government(self):
        # P22: a player's government negotiates its own treaties, so script never puts one in force on it, whichever
        # side the player is: the home's Grant calls the treaty for an AI home only (below), and the guard asks the
        # host to be an AI's before the engine's gates are read; nor with a host closed to the home or at war with it
        ok = [(k, v) for k, _o, v in items(parse(RIGHTS_TRIGGERS)["te_pa_rp_treaty_ok"][1])]
        self.assertEqual(ok[0], ("exists", "scope:te_pa_rp_host_now"))
        self.assertEqual(ok[1][0], "scope:te_pa_rp_host_now")
        host = [(k, v) for k, _o, v in items(ok[1][1])]
        self.assertEqual(host[0], ("is_ai", "yes"))
        self.assertIn(("NOT", {"te_pa_cn_host_closed": ("=", {"HOME": ("=", "scope:te_pa_home")})}), host)
        self.assertIn(("NOT", {"has_war_with": ("=", "scope:te_pa_home")}), host)
        self.assertEqual(ok[-1][0], "can_create_treaty", "the engine's gates read last")


class WithholdTest(unittest.TestCase):
    """An AI that cannot deliver does not promise (the reviewers', 2026-11-29). te_pa_ai_withhold_rights was 0, so an
    AI home took up a petition whenever its lean said so, tried the treaty once and, where the engine refused it, held
    a pledge that broke three years on (Grievance, Connections, the five years' wait). Now its Grant is Stand aside,
    reason 22, unless a basis stands there already or it could make the treaty now."""

    @classmethod
    def setUpClass(cls):
        cls.values = parse(RIGHTS_VALUES)
        cls.effects = text(RIGHTS_EFFECTS)
        cls.moves = text(MOVES_EFFECTS)

    def test_the_withholding_names_reason_22_where_it_cannot_deliver(self):
        body = self.values["te_pa_ai_withhold_rights"][1]
        self.assertEqual(list(items(body))[0], ("value", "=", "0"))
        branch = get(body, "if")
        self.assertEqual([(k, v) for k, _o, v in items(get(branch, "limit"))], [
            ("te_pa_rp_host_ok", "yes"),
            ("NOT", {"scope:te_pa_rp_st": ("=", {"te_pa_cn_basis_any": ("=", "yes")})}),
            ("te_pa_rp_treaty_ok", "no"),
        ])
        self.assertEqual(get(branch, "value"), "22")
        # the moves file keeps the four kinds that withhold nothing, not this one
        self.assertNotRegex(text(MOVES_VALUES), r"(?m)^te_pa_ai_withhold_rights = ")
        listing = text(MOVES_VALUES)
        self.assertRegex(listing, r"#\s+22 no investment rights treaty it could sign with the host now")
        self.assertIn("Later tasks add theirs from 23.", listing)

    def test_the_answer_saves_what_the_withholding_reads_first(self):
        answer = block(self.moves, "te_pa_move_ai_answer")
        first = re.search(r"te_pa_move_ai_answer = \{\s*(\S+ = \{ KIND = \$KIND\$ \})", answer)
        self.assertEqual(first.group(1), "te_pa_move_ai_stage = { KIND = $KIND$ }")
        stage = block(self.moves, "te_pa_move_ai_stage")
        self.assertRegex(stage, r"limit = \{\s*te_pa_move_code_\$KIND\$ >= te_pa_move_code_rights\s*"
                                r"te_pa_move_code_\$KIND\$ <= te_pa_move_code_rights\s*\}\s*te_pa_rights_ai_scopes = yes")
        scopes = block(self.effects, "te_pa_rights_ai_scopes")
        for line in ("save_scope_as = te_pa_cn_firm", "save_scope_as = te_pa_rp_st",
                     "owner ?= { save_scope_as = te_pa_rp_host_now }", "te_pa_cn_basis_scopes = yes"):
            self.assertIn(line, scopes)
        # saves only: nothing staged for a script value to read back
        self.assertNotIn("set_variable", scopes)
        for scope in ("te_pa_rp_st", "te_pa_rp_host_now", "te_pa_cn_bstate", "te_pa_cn_bhost"):
            self.assertLess(scopes.index(f"clear_saved_scope = {scope}"), scopes.index("scope:te_pa_mv_target ?= {"))

    def test_reason_21_has_its_words(self):
        loc = loc_keys()
        self.assertEqual(loc["te_pa_why_22"], " (no investment rights treaty it could sign with the host now)")
        whys = custom_branches(parse(CUSTOM_LOC), "te_pa_ledger_why", "var:te_pa_l_why")
        self.assertEqual(whys.get("22"), "te_pa_why_22")

    def test_the_treaty_is_for_an_ai_home_only(self):
        callers = set()
        for rel in sorted((ROOT / "common").rglob("*.txt")) + sorted((ROOT / "events").glob("*.txt")):
            body = rel.read_text(encoding="utf-8-sig")
            if "te_pa_rights_ai_treaty = yes" in body:
                callers.add(rel.name)
        self.assertEqual(callers, {"te_pa_rights_effects.txt"})
        grant = block(self.effects, "te_pa_answer_rights_grant")
        call = grant.index("te_pa_rights_ai_treaty = yes")
        self.assertRegex(grant[:call], r"limit = \{ scope:te_pa_home = \{ is_ai = yes \} \}\s*$")
        # the Grant, and each month of an AI home's pledge (PledgeTest.test_an_ai_home_tries_the_treaty_each_month)
        self.assertEqual(self.effects.count("te_pa_rights_ai_treaty = yes"), 2)
        month = block(self.effects, "te_pa_rights_pledge_monthly")
        call = month.index("te_pa_rights_ai_treaty = yes")
        self.assertIn("scope:te_pa_home = { is_ai = yes }", month[month.rindex("limit = {", 0, call):call])


class LeanTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parse(RIGHTS_VALUES)
        cls.text = text(RIGHTS_VALUES)

    def test_the_ai_lean_terms(self):
        lean = [(k, v) for k, _o, v in items(self.values["te_pa_ai_lean_rights"][1])]
        self.assertEqual(lean, [("value", "te_pa_ai_rp_rank"), ("add", "te_pa_ai_rp_bloc"),
                                ("add", "te_pa_ai_rp_rel"), ("add", "te_pa_ai_rp_ig")])
        sizes = {name: float(self.values[name][1]) for name in
                 ("te_pa_ai_rp_rank_step", "te_pa_ai_rp_bloc_step", "te_pa_ai_rp_cordial_step",
                  "te_pa_ai_rp_poor_step", "te_pa_ai_rp_ig_step")}
        self.assertEqual(sizes, {"te_pa_ai_rp_rank_step": 0.5, "te_pa_ai_rp_bloc_step": 0.5,
                                 "te_pa_ai_rp_cordial_step": 0.25, "te_pa_ai_rp_poor_step": -0.5,
                                 "te_pa_ai_rp_ig_step": 0.25})
        rank = block(self.text, "te_pa_ai_rp_rank")
        self.assertIn("country_rank < scope:te_pa_home.country_rank", rank)
        self.assertIn("multiply = -1", rank)
        self.assertIn("is_in_same_power_bloc = scope:te_pa_home", block(self.text, "te_pa_ai_rp_bloc"))
        rel = block(self.text, "te_pa_ai_rp_rel")
        self.assertIn("scope:te_pa_home.relations:this >= relations_threshold:cordial", rel)
        self.assertIn("scope:te_pa_home.relations:this <= relations_threshold:poor", rel)
        self.assertIn("var:te_pa_ig_gov ?= 1", block(self.text, "te_pa_ai_rp_ig"))
        # every read of the host is null-safe: the state may have gone
        for name in ("te_pa_ai_rp_rank", "te_pa_ai_rp_bloc", "te_pa_ai_rp_rel"):
            self.assertIn("scope:te_pa_mv_target ?= { owner ?= {", block(self.text, name))

    def test_the_reason_is_the_term_that_pointed_the_answer(self):
        why = block(self.text, "te_pa_ai_why_rights")
        self.assertEqual(sorted(set(re.findall(r"value = (\d+)", why))), ["18", "19", "20", "21"])
        # toward Grant the largest positive term, away the most negative
        self.assertIn("te_pa_ai_lean_rights >= 0", why)
        self.assertIn("te_pa_ai_lean_rights < 0", why)


class LinesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.custom = parse(CUSTOM_LOC)
        cls.loc = loc_keys()

    def test_rights_has_its_lines(self):
        lines = custom_branches(self.custom, "te_pa_ledger_line", "var:te_pa_l_verb")
        tiers = {162: "outcome", 163: "outcome", 164: "state", 165: "outcome"}
        for code, tier in tiers.items():
            with self.subTest(code=code):
                self.assertEqual(lines.get(str(code)), f"te_pa_ledger_verb_{code}")
                self.assertIn(f"te_pa_ledger_verb_{code}", self.loc)
                self.assertEqual(gen_ai_probe.PA_LEDGER[code][0], tier)
        whys = custom_branches(self.custom, "te_pa_ledger_why", "var:te_pa_l_why")
        for code in (18, 19, 20, 21):
            with self.subTest(why=code):
                self.assertEqual(whys.get(str(code)), f"te_pa_why_{code}")
                self.assertIn(f"te_pa_why_{code}", self.loc)

    def test_the_kind_is_named_wherever_the_others_are(self):
        for key, var in (("te_pa_row_move_kind", "var:te_pa_r_move_kind"), ("te_pa_move_kind_now", "var:te_pa_move_kind"),
                         ("te_pa_box_ask_public", "var:te_pa_move_kind")):
            with self.subTest(custom=key):
                branches = custom_branches(self.custom, key, var)
                self.assertIn("6", branches)
                self.assertIn(branches["6"], self.loc)
        for verb in (30, 31, 32, 33):
            self.assertIn(f"te_pa_ledger_move_{verb}_6", self.loc)

    def test_an_old_line_names_the_host_it_was_about(self):
        # the lines that name the host read it from the entry (te_pa_l_host, stored as the line is written), never
        # from the state's owner now, so a line stays true once the state changes hands
        for key in ("te_pa_ledger_move_30_6", "te_pa_ledger_verb_165"):
            with self.subTest(key=key):
                self.assertIn("ScriptContainer.MakeScope.Var('te_pa_l_host').GetCountry.GetName", self.loc[key])
                self.assertNotIn("GetOwner", self.loc[key])
        for code in (30, 31, 32, 33):
            self.assertNotIn("GetOwner", self.loc[f"te_pa_ledger_move_{code}_6"])
        for code in range(160, 166):
            self.assertNotIn("GetOwner", self.loc[f"te_pa_ledger_verb_{code}"])
        effects = text(RIGHTS_EFFECTS)
        line = block(effects, "te_pa_rights_line")
        self.assertLess(line.index("te_pa_ledger_add = { VERB = $VERB$ KNOWN = 1 }"),
                        line.index("scope:te_pa_l_new = { set_variable = { name = te_pa_l_host value = scope:te_pa_rp_host_now } }"))
        self.assertIn("exists = scope:te_pa_rp_host_now", line)
        log = block(text("common/scripted_effects/te_pa_moves_effects.txt"), "te_pa_move_log_from")
        kind = log.index("set_variable = { name = te_pa_l_kind value = $CODE$ }")
        host = log.index("scope:te_pa_l_new = { set_variable = { name = te_pa_l_host value = scope:te_pa_mv_target.owner } }")
        self.assertLess(kind, host)
        guard = log[log.rindex("limit = {", 0, host):host]
        for needed in ("var:te_pa_l_kind >= te_pa_move_code_rights", "var:te_pa_l_kind <= te_pa_move_code_rights",
                       "exists = scope:te_pa_mv_target.owner"):
            self.assertIn(needed, guard)
        self.assertLess(guard.index("te_pa_move_code_rights"), guard.index("exists = scope:te_pa_mv_target.owner"),
                        "the kind first, so no other kind's target is asked for an owner")
        # inside the writer's own guard: the tooltip walk, which makes no entry, never reaches it
        self.assertLess(log.index("limit = { exists = scope:te_pa_l_new }"), host)

    def test_the_pledge_tooltip_gives_its_years_and_its_bases(self):
        tip = self.loc["te_pa_rp_pledge_tt"]
        self.assertIn("ScriptValue('te_pa_rp_years')", tip)
        self.assertIn("ScriptValue('te_pa_rp_kept_conn')", tip)
        self.assertIn("refusal", tip)
        self.assertIn("te_pa_mv_target", tip)


class HostToldTest(unittest.TestCase):
    """§ 12.2 rule 3, as the petition for protection: a declared move abroad is shown to those it concerns. A
    government pressed to seek rights in a country is something that country should see coming (a deviation the plan
    did not list; the move abroad's mark takes kind 8, since 6 and 7 are a protector's countdown and an expulsion)."""

    @classmethod
    def setUpClass(cls):
        cls.effects = text(RIGHTS_EFFECTS)
        cls.custom = parse(CUSTOM_LOC)
        cls.loc = loc_keys()

    def test_the_host_is_told_once_a_move(self):
        mark = block(self.effects, "te_pa_rights_mark_declared")
        self.assertIn("var:te_pa_move_kind ?= 6", mark)
        self.assertIn("te_pa_fm_mark_all = { KIND = 8 }", mark)
        self.assertLess(mark.index("set_variable = { name = te_pa_rights_marked value = 1 }"),
                        mark.index("te_pa_fm_mark_all"))
        self.assertIn("remove_variable = te_pa_rights_marked", mark)
        monthly = block(self.effects, "te_pa_rights_monthly")
        self.assertLess(monthly.index("te_pa_rights_mark_declared = yes"), monthly.index("every_company"))

    def test_the_mark_has_its_text(self):
        fm = self.custom["te_pa_fm_kind_now"][1]
        keys = []
        for k, _o, v in items(fm):
            if k == "text":
                body = {kk: vv for kk, _oo, vv in items(v)}
                keys.append((body.get("trigger"), body["localization_key"]))
        named = [key for trig, key in keys if trig and get(trig, "var:te_pa_fm_kind") == "8"]
        self.assertEqual(named, ["te_pa_fm_text_8_host", "te_pa_fm_text_8"])
        # both before the fallback, which is the protector's countdown's
        self.assertIsNone(keys[-1][0])
        for key in named:
            self.assertIn(key, self.loc)


class EventTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = parse(EVENTS)
        cls.loc = loc_keys()

    def test_the_end_event_names_the_firm_the_host_and_the_state(self):
        event = self.events["te_pa.160"][1]
        image = get(event, "event_image")
        # te_pa.4's picture, reused: the system's other petition to its own government
        self.assertIn(("video", "europenorthamerica_capitalists_meeting"),
                      [(k, v.strip('"')) for k, _o, v in items(image)])
        trigger = [(k, v) for k, _o, v in items(get(event, "trigger"))]
        self.assertEqual(trigger[0], ("te_pa_on", "yes"))
        self.assertLessEqual({("exists", "scope:te_pa_mv_firm"), ("exists", "scope:te_pa_mv_target")}, set(trigger))
        desc = self.loc["te_pa.160.d"]
        for part in ("SCOPE.sCompany('te_pa_mv_firm')", "SCOPE.sState('te_pa_mv_target').GetName",
                     "SCOPE.sState('te_pa_mv_target').GetOwner.GetName"):
            self.assertIn(part, desc)
        for suffix in ("t", "d", "d_ours", "f", "a", "b", "c", "e"):
            self.assertIn(f"te_pa.160.{suffix}", self.loc)


# What the rule off keeps of a rights pledge (the owner, 2026-11-29: "let's keep for now"): the pledge's four variables
# and the ask it rests on (C2's), and the months stamped among them, which the first pulse back shifts.
RIGHTS_KEPT = set(PLEDGE) | {"te_pa_cn_ask", "te_pa_cn_ask_host"}
RIGHTS_MONTHS = {"te_pa_rp_until"}


class TeardownTest(unittest.TestCase):
    def test_the_clear_takes_the_pledge(self):
        core = text(CORE_EFFECTS)
        self.assertIn("te_pa_rights_teardown = yes", block(core, "te_pa_teardown"))
        self.assertIn("te_pa_rights_clear = yes", block(core, "te_pa_clear_firm"))
        effects = text(RIGHTS_EFFECTS)
        clear = block(effects, "te_pa_rights_clear")
        self.assertIn("te_pa_rp_drop = yes", clear)
        self.assertIn("te_pa_drop = { VAR = te_pa_rights_again }", clear)


class RightsKeptTest(unittest.TestCase):
    """The rule off keeps a rights pledge as it keeps a law pledge (PledgeKeptTest in test_private_actors_petition.py):
    the teardown takes the petition's mark and nothing of the pledge or its ask; the first pulse back shifts each
    month-stamped pledge variable by the months off, before the month reads a pledge; the wait runs on."""

    @classmethod
    def setUpClass(cls):
        cls.effects = te_pa("common/scripted_effects")

    def reach(self, start: str) -> set:
        seen, todo = set(), [start]
        while todo:
            name = todo.pop()
            if name in seen or name not in self.effects:
                continue
            seen.add(name)
            todo.extend(k for k, _op, _v in walk(self.effects[name][1]) if k in self.effects)
        return seen

    def test_the_teardown_keeps_the_pledge_and_its_ask(self):
        reached = self.reach("te_pa_teardown")
        self.assertIn("te_pa_rights_teardown", reached)
        self.assertNotIn("te_pa_rp_drop", reached)
        self.assertNotIn("te_pa_rights_done", reached)
        gone = set()
        for name in reached:
            gone |= {v for k, _op, v in walk(self.effects[name][1]) if k in ("VAR", "remove_variable")}
        self.assertFalse(gone & RIGHTS_KEPT, "kept: the pledge's four variables and the ask")
        # the five years' wait runs on, as the law's own wait does
        self.assertNotIn("te_pa_rights_again", gone)
        teardown = block(text(RIGHTS_EFFECTS), "te_pa_rights_teardown")
        # the petition's mark goes: a petition awaiting its answer is a declared move, which goes with the rule
        self.assertIn("te_pa_drop = { VAR = te_pa_rights_marked }", teardown)
        self.assertNotIn("every_company", teardown)
        self.assertIn("te_pa_move_clear", self.reach("te_pa_actions_teardown"))

    def test_the_resume_shifts_every_month_stamp_and_nothing_else(self):
        # what script stamps with a month index: te_history_month_index itself, or a value that adds to it
        values = te_pa("common/script_values")
        from_month = {name for name, (_op, body) in values.items()
                      if any(k in ("value", "add") and v == "te_history_month_index" for k, _o, v in items(body))}
        self.assertIn("te_pa_rp_until_value", from_month)
        stamped = set()
        for _name, (_op, body) in self.effects.items():
            for k, _op2, v in walk(body):
                if k == "set_variable" and isinstance(v, (dict, list)):
                    sv = {kk: vv for kk, _o, vv in items(v)}
                    if str(sv.get("name", "")).startswith("te_pa_rp_") and (
                            sv.get("value") == "te_history_month_index" or sv.get("value") in from_month):
                        stamped.add(sv["name"])
        self.assertEqual(stamped, RIGHTS_MONTHS)
        resume = self.effects["te_pa_rights_resume"][1]
        shifted = {dict((kk, vv) for kk, _o, vv in items(v))["VAR"] for k, _op, v in walk(resume)
                   if k == "te_pa_month_shift"}
        self.assertEqual(shifted, RIGHTS_MONTHS)
        self.assertLessEqual(RIGHTS_MONTHS, RIGHTS_KEPT)
        body = block(text(RIGHTS_EFFECTS), "te_pa_rights_resume")
        self.assertNotIn("set_variable", body)
        self.assertNotIn("te_pa_drop", body)
        self.assertIn("limit = { has_variable = te_pa_rp_state }", body)

    def test_the_resume_runs_under_the_politics_line_before_the_month(self):
        resume = block(text(CORE_EFFECTS), "te_pa_resume")
        self.assertLess(resume.index("save_scope_as = te_pa_home"), resume.index("te_pa_rights_resume = yes"))
        self.assertLess(resume.index("te_pa_politics_resume = yes"), resume.index("te_pa_rights_resume = yes"))
        callers = {name for name, (_op, body) in self.effects.items()
                   if any(k == "te_pa_rights_resume" for k, _o, _v in walk(body))}
        self.assertEqual(callers, {"te_pa_resume"})
        monthly = block(text(CORE_EFFECTS), "te_pa_monthly")
        on = monthly[monthly.index("else_if"):]
        self.assertLess(on.index("te_pa_resume = yes"), on.index("te_pa_rights_monthly = yes"))
        # the pledge is read only by the month, which comes after the resume
        readers = {name for name, (_op, body) in self.effects.items()
                   if any(k == "te_pa_rights_pledge_monthly" for k, _o, _v in walk(body))}
        self.assertEqual(readers, {"te_pa_rights_monthly"})


class SelfCheckTest(unittest.TestCase):
    def test_rights_treaty_has_its_lines_and_row(self):
        effects = text(RIGHTS_EFFECTS)
        for verdict in ("OK", "BROKEN"):
            self.assertIn(f"TE_SELF_CHECK {verdict} rights_treaty", effects)
        read = block(effects, "te_pa_debug_rt_read")
        self.assertIn("has_type = foreign_investment_rights", read)
        self.assertIn("source_country = scope:te_pa_sc_rt_host_now", read)
        self.assertIn("target_country = scope:te_pa_sc_rt_home_now", read)
        self.assertIn("te_pa_debug_rt_read = yes", block(effects, "te_pa_rights_monthly"))
        arm = block(effects, "te_pa_debug_rt_arm")
        self.assertIn("NOT = { has_global_variable = te_pa_sc_rt_done }", arm)
        playtest = (ROOT / PLAYTEST).read_text(encoding="utf-8")
        self.assertIn("| `rights_treaty`", playtest)

    def test_rights_treaty_says_nothing_of_a_degenerate_case_and_re_arms(self):
        """The home gone, or at the later read the host gone, the two at war or one the other's subject: no verdict,
        and the check waits for the next treaty (armed no longer, never done). Read at once too, so a treaty in force
        at its making is OK whatever ends it within the month."""
        effects = text(RIGHTS_EFFECTS)
        parsed = parse(RIGHTS_EFFECTS)
        arm = block(effects, "te_pa_debug_rt_arm")
        self.assertLess(arm.index("set_global_variable = { name = te_pa_sc_rt_month"),
                        arm.index("scope:te_pa_home = { te_pa_debug_rt_read = yes }"))
        disarm = block(effects, "te_pa_debug_rt_disarm")
        for name in ("armed", "host", "home", "month"):
            self.assertIn(f"remove_global_variable = te_pa_sc_rt_{name}", disarm)
        self.assertNotIn("te_pa_sc_rt_done", disarm)
        done = block(effects, "te_pa_debug_rt_done")
        self.assertIn("set_global_variable = { name = te_pa_sc_rt_done value = 1 }", done)
        self.assertIn("te_pa_debug_rt_disarm = yes", done)
        armed = chain(get(parsed["te_pa_debug_rt_read"][1], "if"))
        self.assertEqual(len(armed), 2, "the home gone, else the home's own read")
        gone, home = armed

        def does(body):
            return [k for k, _o, _v in items(body) if k != "limit"]
        self.assertEqual(gone[0], {"NOT": ("=", {"global_var:te_pa_sc_rt_home": ("?=", {"is_country_alive": ("=", "yes")})})})
        self.assertEqual(does(gone[1]), ["te_pa_debug_rt_disarm"])
        self.assertEqual(home[0], {"global_var:te_pa_sc_rt_home": ("?=", "this")})
        verdicts = chain(home[1])
        self.assertEqual(len(verdicts), 2, "OK whenever the article is there, else the later read")
        ok, later = verdicts
        self.assertIn("te_pa_debug_rt_done", does(ok[1]))
        self.assertIn("TE_SELF_CHECK OK rights_treaty", str(ok[1]))
        self.assertEqual(later[0], {"te_pa_sc_rt_since": (">=", "te_pa_sc_rt_months")})
        degenerate, broken = get(later[1], "if"), get(later[1], "else")
        cases = flat_text(get(get(degenerate, "limit"), "OR"))
        for case in ("NOT = { exists = scope:te_pa_sc_rt_host_now }",
                     "scope:te_pa_sc_rt_host_now = { is_country_alive = no }",
                     "has_war_with = scope:te_pa_sc_rt_host_now", "is_subject_of = scope:te_pa_sc_rt_host_now",
                     "scope:te_pa_sc_rt_host_now = { is_subject_of = scope:te_pa_sc_rt_home_now }"):
            self.assertIn(case, cases)
        self.assertEqual(does(degenerate), ["te_pa_debug_rt_disarm"])
        self.assertIn("te_pa_debug_rt_done", does(broken))
        self.assertIn("TE_SELF_CHECK BROKEN rights_treaty", str(broken))


def flat_text(node) -> str:
    """A parsed block as one line of script, its children in parse order."""
    out = []
    for k, o, v in items(node):
        out.append(f"{k} {o} {{ {flat_text(v)} }}" if isinstance(v, (dict, list)) else f"{k} {o} {v}")
    return " ".join(out)


class WalkTest(unittest.TestCase):
    """R4: an effect a tooltip walks reads back nothing it staged in the same walk. Grant once read a basis it staged,
    behind has_variable, so the walk (which writes no variable) always took the pledge's branch and Take it up's hover
    promised three years where the click kept the pledge at once. It now reads the basis as a trigger after saving
    only scopes (te_pa_cn_basis_scopes; the walk runs save_scope_as), so the hover says what the click does."""

    def test_the_walk_reads_the_basis_as_the_click_does(self):
        effects = te_pa("common/scripted_effects")
        triggers = te_pa("common/scripted_triggers")
        grant = effects["te_pa_answer_rights_grant"][1]

        def reach(name, seen):
            if name in seen:
                return
            seen.add(name)
            body = (effects.get(name) or triggers.get(name) or (None, None))[1]
            if body is None:
                return
            for k, _o, _v in walk(body):
                if k in effects or k in triggers:
                    reach(k, seen)
        # what the Grant runs before its branches and what the stands branch's limit reads: no variable written
        before = [(k, v) for k, _o, v in items(grant) if k not in ("if", "else_if", "else")]
        reached = set()
        for k, v in before:
            for kk, _o, _v in walk({k: ("=", v)}):
                if kk in effects or kk in triggers:
                    reach(kk, reached)
        reach("te_pa_cn_basis_any", reached)
        for name in reached:
            body = (effects.get(name) or triggers.get(name))[1]
            with self.subTest(reached=name):
                self.assertFalse([k for k, _o, _v in walk(body) if k in ("set_variable", "change_variable")],
                                 "nothing staged before the branch the hover shows")
        self.assertIn("te_pa_cn_basis_scopes", reached)
        self.assertNotIn("te_pa_cn_basis_write", reached)


if __name__ == "__main__":
    unittest.main()
