"""Private Actors, the petition for a law or a tariff and the tariffs (docs/systems/mod_systems/private_actors.md
§ Politics at Home; plan Task 5b).

What is pinned here:

- kind law (3) is on the frame with every piece test_private_actors_moves.KindTest asks of a kind, its end event in
  the politics events file, and its ledger lines for every ask;
- every goal that can petition maps to a law or a tariff: te_pa_pt_can_ask's goals are te_pa_pt_pick's, and each
  ask writes its law, or its good and level;
- the broken-pledge check runs once a pledge: te_pa_pledge_break drops the pledge before it pays the refusal, and is
  reached only through te_pa_pledge_monthly's walk of the firms that hold one;
- the tariffs are read (the generated readings feed Cheaper Inputs, A Protected Market and A Friendly Law, whose +10
  stand-in is gone), set only behind te_pa_tariffs_settable, which defers to the Tax Code's customs option, and set
  the way the customs sync sets one;
- the record closes in every answer, the teardown and the clear take the petition, the clear takes the pledges, and
  the tariff's self-check has its play-test row;
- a pledge is kept while the rule is off (2026-11-29): the teardown records the month once and takes no pledge
  variable, and the first pulse back shifts each month-stamped one by the months off, before anything reads a pledge;
- script starts no enactment for a pledge, for an AI government either (2026-11-29: the ai_keeps_enactment
  self-check read BROKEN, the AI cancelled the law script started), and that check is retired with its row kept;
- an AI government takes up a petition for a law only when the groups in its government favor the law (the owner,
  2026-11-29): its Grant needs their stance above 0, and at 0 or below the Grant its weights give is Stand aside, for
  that stance; the player's answers have no such test, and a broken pledge costs a firm the same whoever governs;
- a tariff ask already met at the answer sets nothing, the refusal's count is stored in the event's immediate, and a
  petition for relief reads as one in the Politics section (review B, E7, C2).

The generated readings themselves (one a good a sector reads) are test_gen_private_actors.py's TariffTest.

Run: .venv/bin/python -m pytest test_private_actors_petition.py -q
"""

import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
POLITICS_EFFECTS = "common/scripted_effects/te_pa_politics_effects.txt"
POLITICS_TRIGGERS = "common/scripted_triggers/te_pa_politics_triggers.txt"
POLITICS_VALUES = "common/script_values/te_pa_politics_values.txt"
GOALS_VALUES = "common/script_values/te_pa_goals_values.txt"
MOVES_EFFECTS = "common/scripted_effects/te_pa_moves_effects.txt"
MOVES_VALUES = "common/script_values/te_pa_moves_values.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
EVENTS = "events/te_pa_politics_events.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse(rel) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + text(rel) + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (_op, value) in part.items():
                yield key, value


def walk(node):
    for key, value in items(node):
        yield key, value
        if isinstance(value, (dict, list)):
            yield from walk(value)


def block(rel: str, name: str) -> str:
    """The text of a top-level block, for order checks."""
    body = text(rel)
    start = body.index(f"\n{name} = {{")
    end = body.index("\n}", start)
    return body[start:end]


def te_pa(folder: str) -> dict:
    out = {}
    for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
        out.update(parse(path.relative_to(ROOT)))
    return out


def _loc(key: str) -> str:
    """A key's English value, from whichever file holds it."""
    for path in sorted((ROOT / "localization/english").glob("*.yml")):
        m = re.search(rf'(?m)^ {re.escape(key)}:\d* "(.*)"$', path.read_text(encoding="utf-8-sig"))
        if m:
            return m.group(1)
    raise AssertionError(f"no loc key {key}")


class KindTest(unittest.TestCase):
    def test_kind_law_is_code_3(self):
        self.assertRegex(text(MOVES_VALUES), r"(?m)^te_pa_move_code_law = 3$")
        self.assertRegex(block(MOVES_EFFECTS, "te_pa_move_end"),
                         r"var:te_pa_move_kind \?= 3 \}\s*te_pa_move_close = \{ KIND = law EVENT = te_pa\.4 \}")

    def test_the_end_event_checks_the_rule_and_names_the_sides(self):
        event = dict(items(parse(EVENTS)["te_pa.4"][1]))
        self.assertEqual(dict(items(event["trigger"])).get("te_pa_on"), "yes")
        self.assertIn("te_pa_pt_save_sides", dict(items(event["immediate"])))
        options = [v for k, v in items(parse(EVENTS)["te_pa.4"][1]) if k == "option"]
        with_sides = [o for o in options if "te_pa_pt_sides_tt" in dict(items(o))]
        self.assertEqual(len(with_sides), 2, "Take it up and Refuse show who stood for and against it")

    def test_every_ask_has_its_four_ledger_lines(self):
        custom = parse(CUSTOM_LOC)
        lines = set()
        for k, v in items(custom["te_pa_ledger_move"][1]):
            if k == "text":
                trig = dict(items(dict(items(v)).get("trigger", {})))
                lines.add((trig.get("var:te_pa_l_verb"), trig.get("var:te_pa_l_kind"), trig.get("var:te_pa_l_ask")))
        for verb in ("30", "31", "32", "33"):
            for ask in ("1", "2", "3", "4", "5", None):
                with self.subTest(verb=verb, ask=ask):
                    self.assertIn((verb, "3", ask), lines)

    def test_the_frame_copies_the_ask_onto_each_entry(self):
        log = block(MOVES_EFFECTS, "te_pa_move_log_from")
        self.assertIn("te_pa_move_note_ask = yes", log)
        note = block(MOVES_EFFECTS, "te_pa_move_note_ask")
        for var in ("ask", "law", "good", "level"):
            self.assertIn(f"name = te_pa_l_{var} value = scope:te_pa_mv_ask_firm.var:te_pa_move_{var}", note)
        # an ask left from a nomination that lost goes at the firm's next turn, unless its move is under way
        turn = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_turn")
        self.assertIn("te_pa_move_ask_clear = yes", turn)
        self.assertIn("te_pa_is_move_firm = no", turn)
        self.assertIn("var:te_pa_move_firm = scope:te_pa_firm", block(POLITICS_TRIGGERS, "te_pa_is_move_firm"))


class AskTest(unittest.TestCase):
    """Every goal that can petition maps to a law or a tariff (§ 8.4)."""

    @classmethod
    def setUpClass(cls):
        cls.triggers = parse(POLITICS_TRIGGERS)
        cls.effects = parse(POLITICS_EFFECTS)

    def test_the_goals_that_ask_and_what_each_asks_for(self):
        can_ask = block(POLITICS_TRIGGERS, "te_pa_pt_can_ask")
        goals = {int(g) for g in re.findall(r"var:te_pa_goal \?= (\d)", can_ask)}
        self.assertEqual(goals, {1, 2, 4, 6})
        pick = block(POLITICS_EFFECTS, "te_pa_pt_pick")
        branches = re.findall(r"var:te_pa_goal \?= (\d)\s*(te_pa_pt_ask_\w+) = yes\s*\}\s*"
                              r"set_variable = \{ name = te_pa_move_ask value = (\d) \}", pick)
        self.assertEqual({(int(g), ask, int(code)) for g, ask, code in branches}, {
            (1, "te_pa_pt_ask_input_tariff", 3), (1, "te_pa_pt_ask_antitrust", 4),
            (2, "te_pa_pt_ask_output_tariff", 2), (4, "te_pa_pt_ask_law", 1), (6, "te_pa_pt_ask_labor", 5)})
        # each ask the trigger allows is one the pick writes
        for _g, ask, _c in branches:
            self.assertIn(f"{ask} = yes", can_ask)

    def test_a_law_is_asked_for_only_above_the_one_being_enacted(self):
        """A reviewer's finding, 2026-11-29: with ties drawn, a firm's best law may be another of the same stance as
        the law being enacted, and a pledge for it would compete with the enactment the firm itself backs. While a law
        is being enacted the firm asks only for one it favors strictly more; with none the test is not read, so the
        common case is as before. Since #2188 the reading of the law being enacted is the firm's side on it (its
        stance, or against where the law would outlaw its cartel), so a firm whose cartel the enactment threatens may
        still ask for the law it wants."""
        ask = block(POLITICS_TRIGGERS, "te_pa_pt_ask_law")
        self.assertRegex(ask, r"trigger_if = \{\s*limit = \{ owner = \{ enacting_any_law = yes \} \}\s*"
                              r"te_pa_v_side_enacting < te_pa_v_law_best\s*\}")
        # the very law being enacted is still left out by number, and the best must favor it at all
        self.assertIn("te_pa_enacting_law_firm >= var:te_pa_g_law_best_law", ask)
        self.assertIn("te_pa_v_law_best > 0", ask)
        # both stances are the same pick's (te_pa_gen_law_pick), each 0 when unset
        goals = text("common/script_values/te_pa_goals_values.txt")
        for name, var in (("te_pa_v_law_enacting", "te_pa_g_law_enacting"), ("te_pa_v_law_best", "te_pa_g_law_best"),
                          ("te_pa_v_side_enacting", "te_pa_g_law_side_enacting")):
            self.assertIn(f"{name} = {{ value = 0 if = {{ limit = {{ has_variable = {var} }} value = var:{var} }} }}",
                          goals)

    def test_a_labor_law_is_asked_for_only_above_the_one_being_enacted(self):
        """Issue #2169, the same gap for Labor Peace's labor law (ask 5): the labor pick stores its stance on the law
        being enacted (te_pa_g_labor_enacting, the general pick's), and the ask names only a law it favors strictly
        more while a law is being enacted."""
        ask = block("common/scripted_triggers/te_pa_workforce_triggers.txt", "te_pa_pt_ask_labor")
        self.assertRegex(ask, r"trigger_if = \{\s*limit = \{ owner = \{ enacting_any_law = yes \} \}\s*"
                              r"te_pa_v_labor_enacting < te_pa_v_labor_best\s*\}")
        self.assertIn("te_pa_enacting_law_firm >= var:te_pa_g_labor_best_law", ask)
        self.assertIn("te_pa_v_labor_best > 0", ask)
        values = text("common/script_values/te_pa_workforce_values.txt")
        for name, var in (("te_pa_v_labor_enacting", "te_pa_g_labor_enacting"),
                          ("te_pa_v_labor_best", "te_pa_g_labor_best")):
            self.assertIn(f"{name} = {{ value = 0 if = {{ limit = {{ has_variable = {var} }} value = var:{var} }} }}",
                          values)
        pick = text("common/scripted_effects/te_pa_gen_effects.txt")
        self.assertIn("set_variable = { name = te_pa_g_labor_enacting value = te_pa_v_law_enacting }", pick)
        # a firm that stops seeking Labor Peace, or is cleared, drops it with the pick
        # the turn's (te_pa_workforce_turn's body, in te_pa_act) and the clear's (in te_pa_clear_firm)
        wf = "".join(text(f"common/scripted_effects/{f}") for f in
                     ("te_pa_workforce_effects.txt", "te_pa_trust_effects.txt", "te_pa_core_effects.txt"))
        self.assertEqual(wf.count("te_pa_drop = { VAR = te_pa_g_labor_enacting }"), 2)

    def test_each_ask_writes_its_law_or_its_good_and_level(self):
        pick = block(POLITICS_EFFECTS, "te_pa_pt_pick")
        parts = re.split(r"name = te_pa_move_ask value = ", pick)[1:]
        writes = {}
        for part in parts:
            code = int(part[0])
            writes[code] = set(re.findall(r"name = te_pa_move_(law|good|level) ", part.split("else_if")[0]))
        self.assertEqual(writes[1], {"law"})
        self.assertEqual(writes[4], {"law"})
        self.assertEqual(writes[2], {"good", "level"})
        self.assertEqual(writes[3], {"good", "level"})
        self.assertEqual(writes[5], {"law"})  # Task 6: Labor Peace's labor law
        self.assertIn("te_pa_gen_law_index_law_trust_busting", pick)

    def test_the_petition_needs_70_and_40_connections(self):
        values = parse(POLITICS_VALUES)
        self.assertEqual(float(values["te_pa_pt_score"][1]), 70)
        self.assertEqual(float(values["te_pa_pt_conn"][1]), 40)
        can = block(POLITICS_TRIGGERS, "te_pa_can_declare_law")
        self.assertTrue(can.split("{", 1)[1].strip().startswith("te_pa_move_open = yes"))
        for line in ("te_pa_goal_score_value >= te_pa_pt_score", "te_pa_v_conn >= te_pa_pt_conn",
                     "NOT = { has_variable = te_pa_pl_kind }", "te_pa_wait_over = { VAR = te_pa_law_again }"):
            self.assertIn(line, can)

    def test_the_declaring_verb_sits_in_the_goals_that_ask(self):
        # the goals' lists, written into te_pa_act's goal branches: Secure Inputs (1), A Protected Market (2), the
        # law (4) and Labor Peace (6)
        act = block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act")
        for goal in (1, 2, 4, 6):
            with self.subTest(goal=goal):
                m = re.search(rf"\t(?:else_)?if = \{{\n\t\tlimit = \{{ var:te_pa_goal \?= {goal} \}}\n(\t\t#[^\n]*\n)*"
                              rf"\t\tte_pa_note_short", act)
                self.assertIn("te_pa_do_declare_law = yes", act[m.start():act.index("\n\t}", m.start())])


class PledgeTest(unittest.TestCase):
    def test_a_broken_pledge_is_dropped_before_it_is_paid(self):
        body = block(POLITICS_EFFECTS, "te_pa_pledge_break")
        drop = body.index("te_pa_pledge_drop = yes")
        for later in ("name = te_pa_griev add = 1", "te_pa_conn_after_pt_refuse", "te_pa_pledge_line"):
            self.assertLess(drop, body.index(later), later)
        self.assertIn("te_pa_drop = { VAR = te_pa_pl_kind }", block(POLITICS_EFFECTS, "te_pa_pledge_drop"))

    def test_the_check_runs_once_a_pledge_from_one_walk(self):
        effects = te_pa("common/scripted_effects")
        callers = {name for name, (_op, body) in effects.items()
                   if any(k == "te_pa_pledge_break" for k, _ in walk(body))}
        self.assertEqual(callers, {"te_pa_pledge_law_monthly", "te_pa_pledge_monthly"})
        monthly = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly")
        self.assertRegex(monthly, r"limit = \{ has_variable = te_pa_pl_kind \}\s*te_pa_pledge_monthly = yes")
        # one branch a month: the law's and the tariff's checks are if / else_if chains, so a month breaks a
        # pledge at most once, and the drop removes the kind the walk needs
        for name in ("te_pa_pledge_law_monthly", "te_pa_pledge_monthly"):
            body = block(POLITICS_EFFECTS, name)
            self.assertEqual(body.count("te_pa_pledge_break"), 1, name)

    def test_the_pledge_terms(self):
        values = parse(POLITICS_VALUES)
        self.assertEqual(float(values["te_pa_pl_law_months"][1]), 60)
        self.assertEqual(float(values["te_pa_pl_tariff_months"][1]), 60)
        # the refusal's Connections are every kind's since 2026-11-29 (test_private_actors_moves.py's RefusalTest)
        self.assertEqual(text(POLITICS_VALUES).count("te_pa_pt_refuse_conn = { value = te_pa_move_refuse_conn }"), 1)
        self.assertEqual(float(values["te_pa_pt_other_conn"][1]), 5)

    def test_no_enactment_is_started_from_script(self):
        # 2026-11-29, the owner's call on the ai_keeps_enactment fallback: an AI government cancelled within three
        # months the enactment script started for a pledge (BROKEN ... now=1 same=0 passed=0 country=USA), so script
        # starts none. The pledge stands: kept when the law is enacted, broken at the deadline when it is not.
        for folder in ("common", "events"):
            for path in (ROOT / folder).rglob("te_pa_*.txt"):
                body = path.read_text(encoding="utf-8-sig")
                with self.subTest(path=path.name):
                    self.assertNotIn("start_enactment", body)
                    self.assertNotIn("te_pa_pledge_start", body)
                    self.assertNotIn("te_pa_pl_started", body)
        take = block(POLITICS_EFFECTS, "te_pa_answer_law_grant")
        self.assertNotIn("is_ai", take)
        law = block(POLITICS_EFFECTS, "te_pa_pledge_law_monthly")
        self.assertNotIn("is_ai = yes", law)
        # begun when the law is being enacted (whoever started it), kept when in force, broken at the deadline (every
        # actor's rule since 2026-12-11: test_private_actors_pledge_je.py's RuleTest)
        self.assertLess(law.index("te_pa_pl_firm_law_enacting = yes"), law.index("te_pa_pledge_break = { VERB = 54 }"))
        self.assertIn("IN_FORCE = te_pa_pl_firm_law_in_force", law)

    def test_the_free_speed_keeps_its_own_count(self):
        speed = block(POLITICS_EFFECTS, "te_pa_pledge_speed")
        self.assertIn("add_law_progress = te_pa_speed_progress", speed)
        self.assertIn("te_pa_pl_speed_month", speed)
        for limit in ("te_pa_speed_month", "te_pa_speed_law_month", "te_pa_conn"):
            self.assertNotRegex(speed, rf"name = {limit} ")

    def test_every_answer_closes_the_record(self):
        for shape in ("grant", "stand", "refuse"):
            body = block(POLITICS_EFFECTS, f"te_pa_answer_law_{shape}")
            with self.subTest(shape=shape):
                # the third pass's laws track: the answer starts the country's wait between law petitions first
                # (te_pa_pt_law_answered, which reads the record's ask), then the record closes
                self.assertRegex(body, r"hidden_effect = \{\s*scope:te_pa_home = \{\s*te_pa_pt_law_answered = yes\s*"
                                       r"te_pa_pt_close = yes\s*\}\s*\}")
                self.assertNotIn("te_pa_griev", body)  # the frame's refusal gives Grievance
        refuse = block(POLITICS_EFFECTS, "te_pa_answer_law_refuse")
        self.assertIn("te_pa_conn_set = { TO = te_pa_conn_after_refuse WHY = ev }", refuse)
        self.assertIn("te_pa_conn_after_pt_other", refuse)


class AIGrantTest(unittest.TestCase):
    """An AI government takes up a petition for a law only when it favors the law (a designer's call, 2026-11-29). Script
    starts no enactment for a pledge, and nothing else moves an AI toward the law it pledged, so an AI's Grant of a
    law its government didn't favor came to a broken pledge: in the first run both of the AI law grants still in the
    ledgers were a Favored firm's default (reason 1), and neither was kept. The test belongs in the AI's own choice
    of answer and nowhere else (the owner's standing rule: asymmetric outcomes from shared mechanics, not is_ai)."""

    def test_an_ais_grant_of_a_law_needs_the_stance_above_0(self):
        held = block(POLITICS_VALUES, "te_pa_ai_withhold_law")
        self.assertRegex(held, r"\{\s*value = 0\s*if = \{")
        limit = re.search(r"limit = \{(.*?)\n\t\t\}", held, re.S).group(1)
        # a law ask only (1, 4 and 5: te_pa_pt_asks_law), and the governing groups' stance the lean reads
        self.assertIn("owner = { te_pa_pt_asks_law = yes }", limit)
        self.assertIn("te_pa_ai_pt_stance_value <= 0", limit)
        # the reason it stands aside: the governing groups' stance on what it asks (te_pa_why_5)
        self.assertRegex(held, r"\}\s*value = 5\s*\}")
        self.assertIn("(the governing groups' stance", _loc("te_pa_why_5"))
        # the stance is the lean's own term: the groups in government, a quarter step a point
        stance = block(POLITICS_VALUES, "te_pa_ai_pt_stance_value")
        self.assertIn("is_in_government = yes", stance)
        self.assertIn("te_pa_ai_pt_stance_value", block(POLITICS_VALUES, "te_pa_ai_lean_law"))
        asks = block(POLITICS_TRIGGERS, "te_pa_pt_asks_law")
        self.assertEqual(re.findall(r"var:te_pa_pt_ask \?= (\d)", asks), ["1", "4", "5"])

    def test_an_ais_grant_of_a_law_its_ai_will_do_rules_out_is_stand_aside(self):
        """A reviewer's finding and the coordinator's call, 2026-11-29: an AI country enacts no law whose ai_will_do
        is false (vanilla's Mercantilism under Protectionism or Free Trade), so a Grant of one is a broken pledge every
        time. Where the stance alone would not hold it back, it stands aside for reason 17."""
        held = block(POLITICS_VALUES, "te_pa_ai_withhold_law")
        stance_at = held.index("te_pa_ai_pt_stance_value <= 0")
        rules_at = held.index("te_pa_gen_law_n_ai_rules_out = { VAR = te_pa_pt_law }")
        self.assertLess(stance_at, rules_at, "the stance's reason first: where both hold, 5 is true too")
        ruled = held[held.index("else_if = {"):]
        self.assertRegex(ruled, r"limit = \{\s*owner = \{\s*te_pa_pt_asks_law = yes\s*"
                                r"te_pa_gen_law_n_ai_rules_out = \{ VAR = te_pa_pt_law \}\s*\}\s*\}\s*value = 17\s*\}")
        # its words in the ledger, and the code's line in the list of reasons
        self.assertEqual(_loc("te_pa_why_17"), " (a law its government would not enact now)")
        reasons = text("common/customizable_localization/te_pa_custom_loc.txt")
        self.assertRegex(reasons, r"trigger = \{ var:te_pa_l_why \?= 17 \}\s*localization_key = te_pa_why_17")
        self.assertIn("#   17 a law the government's own rule for enacting it (its ai_will_do)", text(MOVES_VALUES))
        # the dispatch is generated from the mirrors (test_gen_private_actors.py holds each to the law's ai_will_do)
        generated = text("common/scripted_triggers/te_pa_gen_triggers.txt")
        self.assertIn("te_pa_gen_law_n_ai_rules_out = {", generated)
        self.assertIn("te_pa_gen_law_ai_will_law_mercantilism = no", generated)

    def test_at_0_or_below_the_grant_is_stand_aside(self):
        answer = block(MOVES_EFFECTS, "te_pa_move_ai_answer")
        branches = re.findall(r"(?:if|else_if|else) = \{", answer)
        # Not Now and No (2026-12-17): before the last branch, a government that has put the same thing off twice
        # says No (reason 26)
        self.assertEqual(branches[:5], ["if = {", "else_if = {", "else_if = {", "else_if = {", "else = {"])
        self.assertIn("te_pa_move_ai_tired = { KIND = $KIND$ }", answer)
        grant_at = answer.index("te_pa_move_grant = { KIND = $KIND$ }")
        withheld_at = answer.index("te_pa_move_stand = { KIND = $KIND$ }")
        refuse_at = answer.index("te_pa_move_refuse = { KIND = $KIND$ }")
        self.assertLess(grant_at, withheld_at)
        self.assertLess(withheld_at, refuse_at)
        grant = answer[:grant_at]
        self.assertRegex(grant, r"limit = \{\s*var:te_pa_ai_lean >= te_pa_ai_grant_line\s*"
                                r"te_pa_ai_withhold_\$KIND\$ <= 0\s*\}")
        withheld = answer[grant_at:withheld_at]
        self.assertRegex(withheld, r"else_if = \{\s*limit = \{ var:te_pa_ai_lean >= te_pa_ai_grant_line \}")
        self.assertIn("set_variable = { name = te_pa_move_why value = te_pa_ai_withhold_$KIND$ }", withheld)
        self.assertNotIn("te_pa_move_refuse", withheld)
        # every kind has its value; the law's, rights', the charter's and protection's withhold (rights': WithholdTest
        # in test_private_actors_rights.py; the charter's, the privileges spec § 10: test_pa_privileges.py;
        # protection's, the 2026-12-13 pledges design § 11: test_private_actors_pledge_abroad.py), the others nothing
        values = te_pa("common/script_values")
        for token in ("charter", "suit", "law", "relief", "protection", "rights"):
            with self.subTest(kind=token):
                self.assertIn(f"te_pa_ai_withhold_{token}", values)
        for token in ("suit", "relief"):
            self.assertRegex(text(MOVES_VALUES), rf"(?m)^te_pa_ai_withhold_{token} = 0$")

    def test_the_players_path_has_no_such_test(self):
        """The withholding is read in te_pa_move_ai_answer alone: the player's answers (the end event's options, the
        petition box's buttons, the default a lapsed event gives) grant whatever the groups think."""
        readers = set()
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("te_pa_*.txt")):
                body = path.read_text(encoding="utf-8-sig")
                for m in re.finditer(r"te_pa_ai_withhold_", body):
                    line = body[body.rfind("\n", 0, m.start()) + 1:body.find("\n", m.start())]
                    if line.lstrip().startswith("#") or re.match(r"te_pa_ai_withhold_\w+ = ", line):
                        continue
                    top = re.findall(r"(?m)^(\w+) = \{", body[:m.start()])
                    readers.add(top[-1] if top else path.name)
        self.assertEqual(readers, {"te_pa_move_ai_answer"})
        for name in ("te_pa_move_grant", "te_pa_move_default", "te_pa_move_answer_now"):
            with self.subTest(effect=name):
                self.assertNotIn("te_pa_ai_pt_stance_value", block(MOVES_EFFECTS, name))
                self.assertNotIn("te_pa_ai_withhold", block(MOVES_EFFECTS, name))
        grant = block(POLITICS_EFFECTS, "te_pa_answer_law_grant")
        for word in ("is_ai", "te_pa_ai_", "stance"):
            self.assertNotIn(word, grant)
        # te_pa.4's Take it up runs the same grant for a player's answer, untested
        event = text(EVENTS)
        self.assertIn("te_pa_move_grant = { KIND = law }", event)
        self.assertNotIn("te_pa_ai_withhold", event)

    def test_the_break_costs_are_the_same_value_for_both(self):
        """A broken pledge counts as a refusal for every government: Grievance +1 and the refusal's Connections, with
        no is_ai but the player's notice, and the refusal's size one value for both."""
        brk = block(POLITICS_EFFECTS, "te_pa_pledge_break")
        self.assertIn("change_variable = { name = te_pa_griev add = 1 }", brk)
        self.assertIn("te_pa_conn_set = { TO = te_pa_conn_after_pt_refuse WHY = ev }", brk)
        self.assertEqual(brk.count("is_ai"), 1)
        notice = brk[brk.index("is_ai"):]
        self.assertTrue(notice.startswith("is_ai = no }"), notice[:40])
        self.assertIn("post_notification = te_pa_pledge_broken", notice)
        self.assertNotIn("te_pa_griev", notice)
        self.assertNotIn("te_pa_conn", notice)
        after = block(POLITICS_VALUES, "te_pa_conn_after_pt_refuse")
        self.assertNotIn("is_ai", after)
        self.assertIn("te_pa_conn_after_refuse", after)     # every kind's refusal's (te_pa_moves_values.txt)
        self.assertNotRegex(text(POLITICS_VALUES), r"(?m)^te_pa_pt_refuse_conn_ai\b")
        # the deadline's break is the same branch for both; the one is_ai there is the player's reminder, after it
        law = block(POLITICS_EFFECTS, "te_pa_pledge_law_monthly")
        self.assertEqual(law.count("is_ai"), 1)
        self.assertLess(law.index("te_pa_pledge_break = { VERB = 54 }"), law.index("is_ai = no"))
        self.assertIn("post_notification = te_pa_pledge_due", law[law.index("is_ai = no"):])

# The pledge's and the backing's variables, deliberately kept across a rule-off (the owner, 2026-11-29: "let's keep
# for now"); the month-stamped ones among them get the months the rule was off back when it comes on again.
PLEDGE_KEPT = {"te_pa_pl_kind", "te_pa_pl_law", "te_pa_pl_good", "te_pa_pl_level", "te_pa_pl_dir", "te_pa_pl_until",
               "te_pa_pl_begun", "te_pa_pl_speed_month", "te_pa_pl_reminded", "te_pa_pl_set_month", "te_pa_pl_back",
               "te_pa_pl_back_until"}
PLEDGE_MONTHS = {"te_pa_pl_until", "te_pa_pl_set_month", "te_pa_pl_speed_month", "te_pa_pl_back_until"}


class PledgeKeptTest(unittest.TestCase):
    """A pledge is kept while the rule is off (2026-11-29): the teardown records the month and takes nothing of a
    pledge or a backing; the first pulse back shifts each month-stamped pledge variable by the months off, before
    anything reads a pledge."""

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
            todo.extend(k for k, _ in walk(self.effects[name][1]) if k in self.effects)
        return seen

    def test_the_teardown_keeps_every_pledge_variable(self):
        reached = self.reach("te_pa_teardown")
        self.assertNotIn("te_pa_pledge_drop", reached)
        gone = set()
        for name in reached:
            gone |= {v for k, v in walk(self.effects[name][1]) if k in ("VAR", "remove_variable")}
        self.assertFalse(gone & PLEDGE_KEPT, "kept: te_pa_pl_kind, te_pa_pl_until and the rest of the pledge")
        # the ask and the petition's record still go; a firm disbanded still drops its pledge and its backing
        teardown = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown")
        self.assertIn("te_pa_pt_close = yes", teardown)
        self.assertIn("te_pa_move_ask_clear = yes", teardown)
        clear = block(POLITICS_EFFECTS, "te_pa_politics_clear")
        for line in ("te_pa_pledge_drop = yes", "te_pa_drop = { VAR = te_pa_pl_back }",
                     "te_pa_drop = { VAR = te_pa_pl_back_until }"):
            self.assertIn(line, clear)

    def test_the_resume_shifts_every_month_stamp_and_nothing_else(self):
        # what script stamps with a month index: set to te_history_month_index, or to a value that starts from it
        values = te_pa("common/script_values")
        from_month = {name for name, (_op, body) in values.items()
                      if isinstance(body, (dict, list)) and dict(items(body)).get("value") == "te_history_month_index"}
        stamped = set()
        for _name, (_op, body) in self.effects.items():
            for k, v in walk(body):
                if k == "set_variable" and isinstance(v, (dict, list)):
                    sv = dict(items(v))
                    if str(sv.get("name", "")).startswith("te_pa_pl_") and (
                            sv.get("value") == "te_history_month_index" or sv.get("value") in from_month):
                        stamped.add(sv["name"])
        self.assertEqual(stamped, PLEDGE_MONTHS)
        # te_pa_politics_resume's body, written into te_pa_resume: its own shifts
        resume = self.effects["te_pa_resume"][1]
        shifted = {dict(items(v))["VAR"] for k, v in walk(resume) if k == "te_pa_month_shift"}
        shifted = {s for s in shifted if s.startswith("te_pa_pl_")}
        self.assertEqual(shifted, PLEDGE_MONTHS)
        self.assertLessEqual(PLEDGE_MONTHS, PLEDGE_KEPT)
        body = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_resume")
        body = body[body.index("has_variable = te_pa_pl_kind"):body.index("te_pa_actions_resume = yes")]
        self.assertNotIn("set_variable", body)
        self.assertNotIn("te_pa_drop", body)
        self.assertRegex(body, r"has_variable = te_pa_pl_kind\s*has_variable = te_pa_pl_back\s*\}")
        # the helper adds the country's gap to a variable the firm holds, nothing to one it lacks
        shift = block(CORE_EFFECTS, "te_pa_month_shift")
        self.assertIn("limit = { has_variable = $VAR$ }", shift)
        self.assertIn("change_variable = { name = $VAR$ add = scope:te_pa_home.var:te_pa_off_gap }", shift)
        core = text(CORE_EFFECTS)
        for name in ("te_pa_resume", "te_pa_month_shift"):
            header = core[:core.index(f"\n{name} = {{")]
            header = header[header.rindex("\n}") if "\n}" in header else 0:]
            with self.subTest(header=name):
                self.assertIn("te_pa_<section>_resume", header)
        resume_top = block(CORE_EFFECTS, "te_pa_resume")
        self.assertLess(resume_top.index("save_scope_as = te_pa_home"), resume_top.index("has_variable = te_pa_pl_kind"))

    def test_the_gap_is_the_months_off_and_zero_in_the_same_month(self):
        gap = block(CORE_VALUES, "te_pa_off_gap_value")
        self.assertIn("value = te_history_month_index", gap)
        self.assertIn("subtract = var:te_pa_off_month", gap)
        self.assertIn("min = 0", gap)
        # off and on again in the same month: the index less itself, 0; never a negative shift

    def test_the_month_off_is_recorded_once(self):
        teardown = block(CORE_EFFECTS, "te_pa_teardown")
        self.assertRegex(teardown, r"limit = \{ NOT = \{ has_variable = te_pa_off_month \} \}\s*"
                                   r"set_variable = \{ name = te_pa_off_month value = te_history_month_index \}")
        self.assertEqual(text(CORE_EFFECTS).count("name = te_pa_off_month value"), 1)
        # te_pa_teardown itself runs once a rule-off: behind te_pa_q_in, which it removes
        monthly = block(CORE_EFFECTS, "te_pa_monthly")
        off = monthly[:monthly.index("else_if")]
        self.assertRegex(off, r"has_variable = te_pa_q_in \}\s*te_pa_teardown = yes")

    def test_the_resume_runs_before_anything_reads_a_pledge(self):
        monthly = block(CORE_EFFECTS, "te_pa_monthly")
        on = monthly[monthly.index("else_if"):]
        resume = on.index("te_pa_resume = yes")
        self.assertLess(on.index("save_scope_as = te_pa_home"), resume)
        self.assertLess(on.index("set_variable = { name = te_pa_off_gap value = te_pa_off_gap_value }"), resume)
        for later in ("te_pa_gen_ver_check = yes", "te_pa_rows_check = yes", "te_pa_turn = yes",
                      "te_pa_quarter = yes", "NOT = { has_global_variable = te_pa_sc_tariff_done }", "has_variable = te_pa_move_firm"):
            with self.subTest(later=later):
                self.assertLess(resume, on.index(later))
        self.assertLess(resume, on.index("remove_variable = te_pa_off_month"))
        self.assertLess(resume, on.index("remove_variable = te_pa_off_gap"))
        # te_pa_pledge_monthly is reached only through te_pa_politics_monthly, which comes after the resume
        callers = {name for name, (_op, body) in self.effects.items()
                   if any(k == "te_pa_pledge_monthly" for k, _ in walk(body))}
        self.assertEqual(callers, {"te_pa_monthly"})        # te_pa_politics_monthly's body, written into it
        self.assertEqual({name for name, (_op, body) in self.effects.items()
                          if any(k == "te_pa_resume" for k, _ in walk(body))}, {"te_pa_monthly"})


class TariffTest(unittest.TestCase):
    def test_the_pressures_read_the_tariffs(self):
        inputs = block(GOALS_VALUES, "te_pa_p_inputs_value")
        self.assertIn("add = te_pa_p_inputs_tariff", inputs)
        market = block(GOALS_VALUES, "te_pa_p_market_value")
        self.assertIn("add = te_pa_p_market_tariff", market)
        self.assertIn("te_pa_v_out_tariff <= 0", block(GOALS_VALUES, "te_pa_p_market_tariff"))
        # Task 2's +10 for any imported output is replaced by the stance on the tariffs in force
        want = block(GOALS_VALUES, "te_pa_p_law_tariff_want")
        self.assertIn("te_pa_v_out_tariff <= 0", want)
        self.assertIn("te_pa_tariff_on_inputs", want)
        self.assertIn("max = te_pa_p_law_tariff_max", want)
        for reader in ("te_pa_v_in1_tariff", "te_pa_v_in2_tariff", "te_pa_v_out_tariff"):
            body = block(GOALS_VALUES, reader)
            self.assertIn("te_pa_tariffs_bite = yes", body, reader)

    def test_the_stake_reads_the_tariffs_not_the_trade_policy(self):
        pick = block(POLITICS_EFFECTS, "te_pa_stake_pick")
        first, second = pick.split("else_if", 2)[:2]
        self.assertIn("te_pa_tariff_on_inputs > 0", first)
        self.assertIn("te_pa_v_out_tariff <= 0", second)
        self.assertNotIn("te_pa_trade_protective", first + second)

    def test_a_tariff_is_set_in_one_place_behind_the_customs_option(self):
        sets = []
        for path in sorted((ROOT / "common").rglob("te_pa_*.txt")):
            body = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))
            if re.search(r"\bset_(?:import|export)_tariff_level\b", body):
                sets.append(path.relative_to(ROOT).as_posix())
        self.assertEqual(sets, [POLITICS_EFFECTS])
        setter = block(POLITICS_EFFECTS, "te_pa_tariff_set_good")
        self.assertEqual(len(re.findall(r"set_import_tariff_level = \{ goods = g:\$GOOD\$ level = \w+ \}", setter)), 4)
        code = re.sub(r"#[^\n]*", "", text(POLITICS_EFFECTS))
        self.assertEqual(code.count("set_import_tariff_level"), 4, "te_pa_tariff_set_good's four levels, nowhere else")
        settable = block(POLITICS_TRIGGERS, "te_pa_tariffs_settable")
        self.assertIn("NOT = { te_tax_customs_on = yes }", settable)
        self.assertIn("te_tax_owns_market = yes", settable)
        # each caller of the generated set is behind it
        self.assertIn("te_pa_tariffs_settable = yes", block(POLITICS_TRIGGERS, "te_pa_pt_tariff_takeable"))
        self.assertIn("te_pa_tariffs_settable = yes", block(POLITICS_TRIGGERS, "te_pa_pl_tariff_reassert"))
        take = block(POLITICS_EFFECTS, "te_pa_pt_take_tariff")
        self.assertLess(take.index("te_pa_pt_tariff_takeable = yes"), take.index("te_pa_gen_tariff_set"))
        # the tariff's month (te_pa_pledge_tariff_monthly's body), its branch of the pledge's month
        monthly = block(POLITICS_EFFECTS, "te_pa_pledge_monthly")
        monthly = re.sub(r"#[^\n]*", "", monthly[monthly.index("var:te_pa_pl_kind ?= 2"):])
        self.assertLess(monthly.index("te_pa_tariffs_settable = no"), monthly.index("te_pa_pl_tariff_reassert"))
        self.assertLess(monthly.index("te_pa_pl_tariff_reassert = yes"), monthly.index("te_pa_gen_tariff_set"))


class AnswerReadsTest(unittest.TestCase):
    """Fixes from review B (B4, B10) and E7 / C2: what an answer and the tab read at the answer."""

    def test_an_ask_already_met_sets_nothing(self):
        # B4: Take it up checks the level first and sets no tariff, nor a pledge, where the ask is already met
        take = block(POLITICS_EFFECTS, "te_pa_pt_take_tariff")
        met = take.index("te_pa_pt_tariff_met = yes")
        self.assertLess(met, take.index("te_pa_pt_tariff_takeable = yes"))
        self.assertLess(met, take.index("te_pa_gen_tariff_set"))
        branch = take[met:take.index("else_if")]
        self.assertIn("custom_tooltip = te_pa_pt_tariff_met_tt", branch)
        self.assertNotIn("set_variable", branch)
        trigger = block(POLITICS_TRIGGERS, "te_pa_pt_tariff_met")
        self.assertIn("var:te_pa_pt_ask ?= 2\n\t\t\tte_pa_gen_tariff_pt >= te_pa_v_pt_level", trigger)
        self.assertIn("var:te_pa_pt_ask ?= 3\n\t\t\tte_pa_gen_tariff_pt <= te_pa_v_pt_level", trigger)
        # the reading is generated over the record's good, as the staged te_pa_gen_tariff_n is over te_pa_tf_good
        generated = text("common/script_values/te_pa_gen_values.txt")
        reading = generated[generated.index("\nte_pa_gen_tariff_pt = {"):]
        reading = reading[:reading.index("\n}")]
        staged = generated[generated.index("\nte_pa_gen_tariff_n = {"):]
        staged = staged[:staged.index("\n}")]
        self.assertEqual(reading.count("var:te_pa_pt_good ?="), staged.count("var:te_pa_tf_good ?="))
        # an AI government's Grant runs the same effect; a relief tariff already met is rescued with the line
        self.assertIn("te_pa_pt_take_tariff = yes", block(POLITICS_EFFECTS, "te_pa_answer_law_grant"))
        self.assertIn("te_pa_move_grant = { KIND = $KIND$ }", block(MOVES_EFFECTS, "te_pa_move_ai_answer"))
        self.assertIn("te_pa_pt_tariff_met = no",
                      block("common/scripted_triggers/te_pa_relief_triggers.txt", "te_pa_relief_tariff_takeable"))

    def test_the_refusals_count_is_stored_where_the_event_scope_is(self):
        # B10: counted in te_pa.4's immediate (scope:te_pa_mv_firm in reach), printed from a variable, dropped at close
        events = text(EVENTS)
        immediate = events[events.index("immediate = {"):]
        immediate = immediate[:immediate.index("\n\t}")]
        self.assertIn("set_variable = { name = te_pa_pt_n_other value = te_pa_pt_count_against }", immediate)
        loc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        line = next(ln for ln in loc.splitlines() if ln.startswith(" te_pa_pt_refuse_others_tt:"))
        self.assertIn("ScriptValue('te_pa_pol_pt_n_other')", line)
        self.assertNotIn("te_pa_pt_count_against", line)
        self.assertIn("te_pa_drop = { VAR = te_pa_pt_n_other }", block(POLITICS_EFFECTS, "te_pa_pt_close"))

    def test_a_relief_petition_reads_as_one_in_the_politics_section(self):
        # E7 / C2: ask 6 has its text; kind 4 has its own hover and no sides
        custom = text(CUSTOM_LOC)
        ask = custom[custom.index("te_pa_pol_pt_ask_text = {"):]
        ask = ask[:ask.index("\n}")]
        self.assertIn("trigger = { var:te_pa_pt_ask ?= 6 }\n\t\tlocalization_key = te_pa_pol_pt_ask_relief", ask)
        opened = block(POLITICS_EFFECTS, "te_pa_pt_open")
        self.assertIn("set_variable = { name = te_pa_pt_kind value = var:te_pa_move_kind }", opened)
        self.assertIn("te_pa_drop = { VAR = te_pa_pt_kind }", block(POLITICS_EFFECTS, "te_pa_pt_close"))
        self.assertIn("te_pa_pol_pt_relief = { value = 0 if = { limit = { var:te_pa_pt_kind ?= 4 } value = 1 } }",
                      text(POLITICS_VALUES))
        gui = pa_gui(ROOT)
        petition = gui[gui.index('text = "te_pa_pol_pt_sub"'):gui.index('text = "te_pa_pol_money_sub"')]
        relief = "Country.MakeScope.ScriptValue('te_pa_pol_pt_relief')"
        not_relief = f"[Not( GreaterThan_CFixedPoint( {relief}, '(CFixedPoint)0' ) )]"
        is_relief = f"[GreaterThan_CFixedPoint( {relief}, '(CFixedPoint)0' )]"
        # the QoL pass's cross-links: each line is a te_pa_linked_line, its text and hover in "linked_text"
        for vis, tip in ((not_relief, "te_pa_pol_pt_tt"), (is_relief, "te_pa_pol_pt_relief_tt")):
            self.assertRegex(petition, re.escape(f'visible = "{vis}"') + r'\s*blockoverride "linked_text" \{\s*'
                             + re.escape(f'tooltip = "{tip}"'))
        sides = petition[petition.index('text = "te_pa_pol_pt_months"'):]
        self.assertLess(sides.index(f'visible = "{not_relief}"'), sides.index('text = "te_pa_pol_pt_for"'))


class SelfCheckTest(unittest.TestCase):
    def test_the_two_probes_have_their_lines_and_rows(self):
        # (the probe's read sits in the month, te_pa_monthly)
        debug = text("common/scripted_effects/te_pa_debug_effects.txt")
        playtest = text(PLAYTEST)
        self.assertIn("TE_SELF_CHECK OK tariff_from_script", debug + text(POLITICS_EFFECTS) + text("common/scripted_effects/te_pa_core_effects.txt"))
        self.assertIn("TE_SELF_CHECK BROKEN tariff_from_script", debug + text(POLITICS_EFFECTS) + text("common/scripted_effects/te_pa_core_effects.txt"))
        self.assertIn("| `tariff_from_script`", playtest)
        # probe 13 is retired (2026-11-29): nothing arms it, its row records what it found and the fallback taken
        self.assertNotIn("ai_keeps_enactment", debug)
        self.assertNotIn("te_pa_sc_enact", text("common/script_values/te_pa_debug_values.txt"))
        row = next(line for line in playtest.splitlines() if line.startswith("| `ai_keeps_enactment`"))
        for needed in ("2026-11-29", "TE_SELF_CHECK BROKEN ai_keeps_enactment now=1 same=0 passed=0 country=USA",
                       "retired"):
            self.assertIn(needed, row)
        # probe 14's read comes before any pledge's re-assert in the month
        monthly = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly")
        self.assertLess(monthly.index("NOT = { has_global_variable = te_pa_sc_tariff_done }"),
                        monthly.index("te_pa_pledge_monthly"))

    def test_the_tariff_check_counts_a_level_beyond_the_ask_as_held(self):
        # 2026-11-29: the check asked for the level itself, so a tariff the government moved further the firm's way,
        # which the pledge counts as kept (te_pa_pt_tariff_met), read BROKEN. It records the ask and reads the
        # shortfall that way; both lines print it.
        debug = "common/scripted_effects/te_pa_debug_effects.txt"
        arm, read = block(debug, "te_pa_debug_tariff_arm"), block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly")
        self.assertIn("set_global_variable = { name = te_pa_sc_tariff_ask value = var:te_pa_pt_ask }", arm)
        self.assertIn("limit = { te_pa_sc_tariff_short < te_pa_sc_size_tolerance }", read)
        self.assertEqual(read.count("tariff_from_script ask=[GetGlobalVariable('te_pa_sc_tariff_ask')"), 2)
        self.assertIn("remove_global_variable = te_pa_sc_tariff_ask", read)
        short = block("common/script_values/te_pa_debug_values.txt", "te_pa_sc_tariff_short")
        self.assertIn("value = te_pa_sc_tariff_gap", short)
        self.assertRegex(short, r"te_pa_sc_tariff_ask \?= 2\s+global_var:te_pa_sc_tariff_later >= global_var:te_pa_sc_tariff_want")
        self.assertRegex(short, r"te_pa_sc_tariff_ask \?= 3\s+global_var:te_pa_sc_tariff_later <= global_var:te_pa_sc_tariff_want")
        # the same directions as the pledge's own reading of a met ask
        met = block("common/scripted_triggers/te_pa_politics_triggers.txt", "te_pa_pt_tariff_met")
        self.assertRegex(met, r"var:te_pa_pt_ask \?= 2\s+te_pa_gen_tariff_pt >= te_pa_v_pt_level")
        self.assertRegex(met, r"var:te_pa_pt_ask \?= 3\s+te_pa_gen_tariff_pt <= te_pa_v_pt_level")

    def test_an_ai_government_that_moves_the_tariff_back_is_no_broken(self):
        # 2026-12-22 (GBR 1872, ask 3 want 0 now 0 month 1 ai 1): the set took and the AI changed it within the month,
        # which the pledge answers by setting it again. The check logs one info line and waits for the next pledge.
        read = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly")
        moved = read[read.index("TE_SELF_CHECK OK tariff_from_script"):read.index("TE_SELF_CHECK BROKEN tariff_from_script")]
        self.assertRegex(moved, r"global_var:te_pa_sc_tariff_ai = 1\s+"
                                r"global_var:te_pa_sc_tariff_now = global_var:te_pa_sc_tariff_want")
        self.assertIn("remove_global_variable = te_pa_sc_tariff_done", moved)
        self.assertIn("TE_PA_INFO tariff_ai_moved", moved)

    def test_task_5bs_codes_have_their_lines(self):
        custom = text(CUSTOM_LOC)
        for code in range(50, 58):
            with self.subTest(code=code):
                self.assertIn(f"var:te_pa_l_verb ?= {code} }}", custom)
        self.assertIn("te_pa_ai_lean_law", parse(POLITICS_VALUES))
        self.assertIn("te_pa_ai_why_law", parse(POLITICS_VALUES))


if __name__ == "__main__":
    unittest.main()
