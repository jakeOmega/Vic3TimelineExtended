"""Private Actors, declared moves and the state's actions (docs/systems/mod_systems/private_actors.md § Declared Moves
and § The State's Actions; plan Task 4b).

What is pinned here:

- the frame: one move at a time and the twelve-month gap (te_pa_move_slot_open, which every kind's
  te_pa_can_declare_<kind> opens with), six months' countdown, and the clear before the fire: in every end path the
  move's variables (or the case's mark) go before any trigger_event or AI answer (plan Review Focus 3);
- every kind of petition (a te_pa_move_code_<token>) has its trigger, its declaring effect in a goal's list, its three
  answers, a branch in te_pa_move_end naming an end event with the four options (the posture's default the default
  option), an AI weight block (its lean, its reason and its withholding), and its ledger, row and notice lines; the
  posture's default covers all three postures, and only a refusal raises Grievance;
- every state action's scripted GUI has an is_valid and a cost (Lift the Levy excepted), and a button in the tab;
- the alerts' valid blocks read the rule and country variables only, and walk no list;
- the teardown reaches the move's clear and the actions' modifiers; the ledger codes sit in Task 4b's block, 30-39.

Run: .venv/bin/python -m pytest test_private_actors_moves.py -q
"""

import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
MOVES_EFFECTS = "common/scripted_effects/te_pa_moves_effects.txt"
ACTIONS_EFFECTS = "common/scripted_effects/te_pa_actions_effects.txt"
MOVES_VALUES = "common/script_values/te_pa_moves_values.txt"
ALERTS = "common/alert_types/te_pa_alerts.txt"
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
EVENTS = "events/te_pa_trust_events.txt"
# Every file of the namespace: a kind's end event sits in its chain's file (Task 5b's te_pa.4 in the politics events).
EVENT_FILES = ("events/te_pa_trust_events.txt", "events/te_pa_politics_events.txt", "events/te_pa_relief_events.txt",
               "events/te_pa_abroad_events.txt")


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


def te_pa(folder: str) -> dict:
    out = {}
    for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
        out.update(parse(path.relative_to(ROOT)))
    return out


def block(rel: str, name: str) -> str:
    """The text of a top-level block, for order checks."""
    body = text(rel)
    start = body.index(f"\n{name} = {{")
    end = body.index("\n}", start)
    return body[start:end]


def kinds() -> dict[str, int]:
    return {m.group(1): int(m.group(2))
            for m in re.finditer(r"^te_pa_move_code_(\w+) = (\d+)$", text(MOVES_VALUES), re.M)}


# The declaring verbs written into the goals list that calls them
DECLARE_HOST = {"suit": "te_pa_act", "protection": "te_pa_act"}


class FrameTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parse(MOVES_VALUES)
        cls.triggers = te_pa("common/scripted_triggers")
        cls.effects = te_pa("common/scripted_effects")

    def test_six_months_and_a_twelve_month_gap(self):
        self.assertEqual(self.values["te_pa_move_countdown"][1], "6")
        self.assertEqual(self.values["te_pa_move_gap"][1], "12")
        self.assertIn("set_variable = { name = te_pa_move_months value = te_pa_move_countdown }",
                      block(MOVES_EFFECTS, "te_pa_move_declare"))
        self.assertIn("set_variable = { name = te_pa_move_last value = te_history_month_index }",
                      block(MOVES_EFFECTS, "te_pa_move_clear"))

    def test_one_move_at_a_time(self):
        slot = dict(items(self.triggers["te_pa_move_slot_open"][1]))
        self.assertEqual(dict(items(slot["NOT"])), {"has_variable": "te_pa_move_firm"})
        self.assertIn(("te_pa_move_since", ">=", "te_pa_move_gap"),
                      [(k, op, v) for k, (op, v) in self.triggers["te_pa_move_slot_open"][1].items()])
        # The settlement declares only into an open slot.
        self.assertIn("te_pa_move_slot_open = yes", block(MOVES_EFFECTS, "te_pa_move_settle"))

    def test_every_kind_opens_with_the_slot(self):
        for token in kinds():
            with self.subTest(kind=token):
                first = next(items(self.triggers[f"te_pa_can_declare_{token}"][1]))
                self.assertEqual(first, ("te_pa_move_open", "yes"))

    def test_the_higher_goal_score_goes_first(self):
        nominate = block(MOVES_EFFECTS, "te_pa_move_nominate")
        self.assertIn("te_pa_v_move_cand_score < scope:te_pa_nom_firm.var:te_pa_move_nom_score", nominate)
        # Turns, then the countdown, then the month's settlement.
        monthly = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly")
        self.assertLess(monthly.index("te_pa_turn = yes"), monthly.index("te_pa_move_monthly = yes"))
        self.assertLess(monthly.index("te_pa_move_monthly = yes"), monthly.index("te_pa_move_settle = yes"))

    def test_the_move_is_cleared_before_its_event_fires(self):
        close = block(MOVES_EFFECTS, "te_pa_move_close")
        cleared = close.index("te_pa_move_clear = yes")
        self.assertLess(cleared, close.index("trigger_event"))
        self.assertLess(cleared, close.index("te_pa_move_ai_answer"))
        end = block(MOVES_EFFECTS, "te_pa_move_end")
        self.assertNotIn("trigger_event", end)
        self.assertIn("te_pa_move_close", end)

    def test_every_trigger_event_in_the_system_follows_its_clear(self):
        # Each effect that fires an event closes what the event reads first (the move's variables, the case's mark).
        clears = {
            "te_pa_move_close": "te_pa_move_clear = yes",
            "te_pa_case_verdict": "remove_variable = te_pa_case_end",
            # Task 9: the host's expulsion, a countdown of its own (te_pa_abroad_effects.txt)
            "te_pa_ex_end": "te_pa_ex_clear = yes",
            # Task 10 (te_pa_protect_effects.txt): a candidate protector's request is staged before it is asked; the
            # protector countdown is cleared before its end; an avenge clock's new flag goes before its question
            "te_pa_ld_seek": "set_variable = { name = te_pa_pq_n",
            "te_pa_pr_monthly": "te_pa_pp_clear = yes",
            "te_pa_gp_avenge_month": "remove_variable = te_pa_gp_new",
            # The second pass's W1: a petition answered from its box clears the move before a Rescue opens its term
            # (te_pa.101); EarlyAnswerTest pins the order in each kind's branch
            "te_pa_move_answer_now": "te_pa_move_clear = yes",
            # Issue #2202: a charter undecided under a law that forbids monopolies; te_pa.5 marked out before it fires
            "te_pa_ch_monthly": "set_variable = { name = te_pa_ch_asked value = 1 }",
            # Organizations A1b: the stage events read the organization saved before each fires (their trigger asks
            # that it exists); they answer no move, so there is none to close
            "te_pa_org_stage_notice": "save_scope_as = te_pa_org_ev_mv",
            # Organizations A2b: an organization's petition clears the move before its event, as the firms' close; the
            # talks' rounds read the organization saved before each fires (te_pa_org.10, .11), and answer no move
            "te_pa_org_pt_close": "te_pa_move_clear = yes",
            "te_pa_org_talks_gov": "save_scope_as = te_pa_org_ev_mv",
            # Organizations B1: the March's month is stamped before its event (te_pa_org.20), so its test
            # (te_pa_orgv_may_march) is closed; the regicide's events read the organization staged first (te_pa_org.30
            # to .32), and answer no move
            "te_pa_orgv_march_turn": "set_variable = { name = te_pa_org_march_month",
            "te_pa_org_regicide_answer": "te_pa_org_ev_stage = { MV = te_pa_org_ev_mv }",
            # Organizations B2: the attack's event reads the organization staged first (te_pa_org.3), and answers no
            # move; the window's notice (te_pa_org.4) follows the costs it reports, the country's copy of the author's
            # name staged before it
            "te_pa_orgv_do_deed": "te_pa_org_ev_stage = { MV = te_pa_org_ev_mv }",
            "te_pa_org_deed_verdict": "te_pa_drop = { VAR = te_pa_od_stage }",
            # The privileges spec (§ 5.6): an asked liability's actor is staged on its country before te_pa.480, which
            # reads it (its trigger asks that it still asks), and answers no move
            "te_pa_pv_ask_stage": "set_variable = { name = te_pa_pv_ask_actor value = scope:te_pa_pv_ask_on }",
            # The self-check org_local_modifier: the hidden te_pa_org.40 reads the state's figures the arm wrote before
            # it, and answers no move
            "te_pa_lc_sc_one": "set_global_variable = { name = te_pa_sc_lc_before_s",
        }
        fired = set()
        for rel in sorted((ROOT / "common/scripted_effects").glob("te_pa_*.txt")):
            for name, (_op, body) in parse(rel.relative_to(ROOT)).items():
                if any(k == "trigger_event" for k, _ in walk(body)):
                    fired.add(name)
                    self.assertIn(name, clears, f"{name} fires an event: pin what it clears first")
                    whole = block(str(rel.relative_to(ROOT)), name)
                    self.assertLess(whole.index(clears[name]), whole.index("trigger_event"), name)
        self.assertEqual(fired, set(clears))

    def test_the_posture_default_covers_every_posture(self):
        default = block(MOVES_EFFECTS, "te_pa_move_default")
        self.assertRegex(default, r"var:te_pa_posture \?= 1 \}\s*te_pa_move_grant")
        self.assertRegex(default, r"var:te_pa_posture \?= -1 \}\s*te_pa_move_refuse")
        self.assertRegex(default, r"else = \{\s*te_pa_move_stand")

    def test_only_a_refusal_raises_grievance(self):
        for name in ("te_pa_move_grant", "te_pa_move_stand", "te_pa_move_refuse"):
            raises = "name = te_pa_griev add = 1" in block(MOVES_EFFECTS, name)
            self.assertEqual(raises, name == "te_pa_move_refuse", name)
        for token in kinds():
            for shape in ("grant", "stand", "refuse"):
                name = f"te_pa_answer_{token}_{shape}"
                # a Rescue's grant clears a point (add = -1); none raises one
                self.assertNotRegex(block(KindTest._file_of(None, name), name),
                                    r"name = te_pa_griev (?:add = (?!-)|value =)")

    def test_a_major_move_is_never_secret(self):
        for rel in (MOVES_EFFECTS, ACTIONS_EFFECTS):
            self.assertNotIn("KNOWN = 0", text(rel))

    def test_the_player_setting_a_posture_marks_it_by_hand(self):
        cmd = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_cmd_set_posture")
        self.assertIn("set_variable = { name = te_pa_posture_hand value = 1 }", cmd)
        self.assertIn("set_variable = { name = te_pa_move_hand value = 1 }", cmd)


class RefusalTest(unittest.TestCase):
    """Refusing a petition always costs the firm Connections (the owner, 2026-11-29: "Why should a player choose to
    refuse a petition rather than stand aside? It seems it usually just adds greviance, which is typically bad. Should
    it reduce connections perhaps"). One shared value, te_pa_move_refuse_conn (10, the coordinator's size: the law's
    figure), through te_pa_conn_after_refuse, shown by te_pa_move_refuse_conn_tt; the frame's Grievance besides. A kind
    whose refusal is an outcome of its own is listed here with its reason."""

    # Refusals that cost Connections by a value of their own: protection's Forbid orders the concession out, a larger
    # step than a refusal at home (te_pa_pr_forbid_conn, 30).
    OWN_COST = {"protection": "te_pa_conn_after_forbid"}
    # Refusals that are an outcome of their own and cost no Connections: relief's Let it fail halves the firm's holdings
    # and makes every firm less bold for ten years (§ 11.2).
    OWN_OUTCOME = {"relief": "te_pa_relief_let_fail"}
    SHARED = "te_pa_conn_set = { TO = te_pa_conn_after_refuse WHY = ev }"

    @classmethod
    def setUpClass(cls):
        cls.files = {}
        for rel in sorted((ROOT / "common/scripted_effects").glob("te_pa_*.txt")):
            body = rel.read_text(encoding="utf-8-sig")
            for m in re.finditer(r"^(te_pa_answer_\w+) = \{", body, re.M):
                cls.files[m.group(1)] = str(rel.relative_to(ROOT))
        cls.loc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")

    def answer(self, token: str, shape: str) -> str:
        name = f"te_pa_answer_{token}_{shape}"
        return block(self.files[name], name)

    def loc_line(self, key: str) -> str:
        m = re.search(rf'^ {key}:0 "(.*)"', self.loc, re.M)
        self.assertIsNotNone(m, key)
        return m.group(1)

    def test_the_shared_value(self):
        values = parse(MOVES_VALUES)
        self.assertEqual(float(values["te_pa_move_refuse_conn"][1]), 10)
        after = list(items(values["te_pa_conn_after_refuse"][1]))
        self.assertEqual(after, [("value", "te_pa_v_conn"), ("subtract", "te_pa_move_refuse_conn"), ("min", "0")])
        # the law's own names read it, so the pledge broken and the law's refusal cost the same
        politics = text("common/script_values/te_pa_politics_values.txt")
        self.assertIn("te_pa_pt_refuse_conn = { value = te_pa_move_refuse_conn }", politics)
        self.assertIn("te_pa_conn_after_pt_refuse = {\n\tvalue = te_pa_conn_after_refuse\n}", politics)

    def test_every_kinds_refusal_costs_connections_or_is_its_own_outcome(self):
        for token in kinds():
            with self.subTest(kind=token):
                refuse = self.answer(token, "refuse")
                if token in self.OWN_OUTCOME:
                    self.assertIn(self.OWN_OUTCOME[token], refuse)
                    self.assertNotIn("te_pa_conn_set", refuse)
                elif token in self.OWN_COST:
                    self.assertIn(f"te_pa_conn_set = {{ TO = {self.OWN_COST[token]} WHY = ev }}", refuse)
                else:
                    # the shared cost, inside the custom_tooltip that names it
                    self.assertRegex(refuse, r"custom_tooltip = \{\s*text = te_pa_move_refuse_conn_tt\s*"
                                     + re.escape(self.SHARED) + r"\s*\}")
        self.assertLessEqual(set(self.OWN_OUTCOME) | set(self.OWN_COST), set(kinds()))

    def test_refuse_is_more_than_stand_aside_with_a_grievance(self):
        for token in ("charter", "suit", "law"):
            with self.subTest(kind=token):
                stand, refuse = self.answer(token, "stand"), self.answer(token, "refuse")
                self.assertNotIn("te_pa_conn", stand)
                self.assertIn(self.SHARED, refuse)
                # Not Now and No (the owner, 2026-12-17): Not Now's short wait leaves it open, and a put-off after
                # the first costs Grievance; No settles it for the long wait
                self.assertIn("te_pa_answer_not_now_tt", stand)
                self.assertIn("te_pa_move_not_now_until", stand)
                self.assertIn("te_pa_answer_no_tt", refuse)
                self.assertIn("te_pa_move_no_until", refuse)
        # and the frame adds the Grievance to every refusal alone
        frame = block(MOVES_EFFECTS, "te_pa_move_refuse")
        self.assertRegex(frame, r"custom_tooltip = \{\s*text = te_pa_move_griev_tt\s*"
                                r"change_variable = \{ name = te_pa_griev add = 1 \}")

    def test_the_tooltips_say_what_both_costs_mean(self):
        conn = self.loc_line("te_pa_move_refuse_conn_tt")
        self.assertIn("ScriptValue('te_pa_move_refuse_conn')", conn)
        for word in ("Connections", "law", "petition", "captured regulator"):
            self.assertIn(word, conn)
        griev = self.loc_line("te_pa_move_griev_tt")
        self.assertIn("ScriptValue('te_pa_bd_griev_points')", griev)
        for word in ("Grievance", "Boldness", "rescue", "concession", "ScriptValue('te_pa_griev_fade')|%0] of itself a year"):
            self.assertIn(word, griev.replace("#!", ""))
        self.assertNotIn("te_pa_pt_refuse_conn_tt", self.loc)
        # the petition box's early Refuse walks the same answers as the end event's option
        self.assertIn("te_pa_move_$SHAPE$ = { KIND = charter }", block(MOVES_EFFECTS, "te_pa_move_answer_now"))


class KindTest(unittest.TestCase):
    """A later task adds a kind by its code and these pieces (te_pa_moves_effects.txt's header)."""

    @classmethod
    def setUpClass(cls):
        cls.triggers = te_pa("common/scripted_triggers")
        cls.effects = te_pa("common/scripted_effects")
        cls.values = te_pa("common/script_values")
        cls.events = {}
        for rel in EVENT_FILES:
            cls.events.update(parse(rel))
        cls.custom = parse(CUSTOM_LOC)
        cls.end = block(MOVES_EFFECTS, "te_pa_move_end")

    def test_the_kinds_built_so_far(self):
        # Task 4b's two, Task 5b's petition for a law or a tariff (3), Task 8's for relief (4), Task 10's for
        # protection abroad (5) and the Concessions track's for investment rights abroad (6, Task C5)
        self.assertEqual(kinds(), {"charter": 1, "suit": 2, "law": 3, "relief": 4, "protection": 5, "rights": 6})

    def test_each_kind_has_its_pieces(self):
        for token, code in kinds().items():
            with self.subTest(kind=token):
                self.assertIn(f"te_pa_can_declare_{token}", self.triggers)
                # a declaring verb written into its goals list (the suit's, protection's) nominates there
                declare = f"te_pa_do_declare_{token}"
                host = declare if declare in self.effects else DECLARE_HOST[token]
                for shape in ("grant", "stand", "refuse"):
                    self.assertIn(f"te_pa_answer_{token}_{shape}", self.effects)
                self.assertIn(f"te_pa_ai_lean_{token}", self.values)
                self.assertIn(f"te_pa_ai_why_{token}", self.values)
                self.assertIn(f"te_pa_ai_withhold_{token}", self.values)
                self.assertIn(f"te_pa_move_nominate = {{ KIND = {token} }}", block(self._file_of(host), host))

    def _file_of(self, name: str) -> str:
        for rel in sorted((ROOT / "common/scripted_effects").glob("te_pa_*.txt")):
            if f"\n{name} = {{" in rel.read_text(encoding="utf-8-sig"):
                return str(rel.relative_to(ROOT))
        raise AssertionError(name)

    def test_each_declaring_verb_is_in_a_goals_list(self):
        listed = set()
        for name, (_op, body) in self.effects.items():
            if name.startswith("te_pa_act_") or name == "te_pa_act":  # goal 3's list is te_pa_act's own branch
                listed |= {k for k, _ in walk(body) if k.startswith("te_pa_do_declare_")}
                # the suit's and protection's declaring written into the list
                listed |= {f"te_pa_do_declare_{dict(v)['KIND'][1]}" for k, v in walk(body)
                           if k == "te_pa_move_nominate" and isinstance(v, dict)}
        self.assertEqual(listed, {f"te_pa_do_declare_{t}" for t in kinds()})

    def test_each_kind_ends_in_its_event_with_the_four_answers(self):
        for token, code in kinds().items():
            with self.subTest(kind=token):
                m = re.search(r"var:te_pa_move_kind \?= %d \}\s*te_pa_move_close = \{ KIND = %s EVENT = (\S+) \}"
                              % (code, token), self.end)
                self.assertIsNotNone(m, "te_pa_move_end has no branch for the kind")
                event = self.events[m.group(1)][1]
                trigger = dict(items(dict(items(event))["trigger"]))
                self.assertEqual(trigger.get("te_pa_on"), "yes")
                options = [v for k, v in items(event) if k == "option"]
                self.assertEqual(len(options), 4)
                # each answer once among the three chosen options, and the posture's default once (the default of
                # a petition for protection also stands aside where Back is closed: the 2026-12-13 pledges design)
                chosen = [[k for k, _ in walk(o)] for o in options if dict(items(o)).get("default_option") != "yes"]
                for shape in ("te_pa_move_grant", "te_pa_move_stand", "te_pa_move_refuse"):
                    self.assertEqual(sum(shape in c for c in chosen), 1, shape)
                calls = [[k for k, _ in walk(o)] for o in options]
                self.assertEqual(sum("te_pa_move_default" in c for c in calls), 1)
                defaults = [o for o in options if dict(items(o)).get("default_option") == "yes"]
                self.assertEqual(len(defaults), 1)
                self.assertIn("te_pa_move_default", [k for k, _ in walk(defaults[0])])
                self.assertNotIn("trigger", dict(items(defaults[0])))
                image = dict(items(event)).get("event_image")
                self.assertTrue(image, "a visible event needs its picture")

    def test_each_kind_has_its_lines(self):
        def keyed(key: str, var: str) -> set:
            out = set()
            for k, v in items(self.custom[key][1]):
                if k == "text":
                    trig = dict(items(dict(items(v)).get("trigger", {})))
                    out.add(trig.get(var))
            return out

        moves = []
        for k, v in items(self.custom["te_pa_ledger_move"][1]):
            if k == "text":
                trig = dict(items(dict(items(v)).get("trigger", {})))
                moves.append((trig.get("var:te_pa_l_verb"), trig.get("var:te_pa_l_kind")))
        for token, code in kinds().items():
            with self.subTest(kind=token):
                for verb in ("30", "31", "32", "33"):
                    self.assertIn((verb, str(code)), moves)
                self.assertIn(str(code), keyed("te_pa_row_move_kind", "var:te_pa_r_move_kind"))
                self.assertIn(str(code), keyed("te_pa_move_kind_now", "var:te_pa_move_kind"))

    def test_every_firm_type_has_its_charter(self):
        # Issue #2490: a type with more than one candidate main type grants by the one it was granted on (te_pa_ch_bt)
        gen = block("common/scripted_effects/te_pa_gen_effects.txt", "te_pa_gen_charter_grant")
        grants = {}
        for part in re.split(r"(?=limit = \{ is_company_type = company_type:)", gen)[1:]:
            company = re.match(r"limit = \{ is_company_type = company_type:([\w-]+) \}", part).group(1)
            grants[company] = sorted(re.findall(r"add_company_monopoly = bt:(building_\w+)", part))
        self.assertGreater(len(grants), 300)
        self.assertTrue(all(grants.values()))
        held = block("common/scripted_triggers/te_pa_gen_triggers.txt", "te_pa_gen_charter_held")
        tested = {}
        for company, building in re.findall(r"is_company_type = company_type:([\w-]+)[^\n]*\n\s*"
                                            r"company_has_building_type_monopoly = bt:(building_\w+)", held):
            tested.setdefault(company, []).append(building)
        self.assertEqual({c: sorted(b) for c, b in tested.items()}, grants)

    def test_the_ai_answers_with_its_reason(self):
        answer = block(MOVES_EFFECTS, "te_pa_move_ai_answer")
        self.assertIn("te_pa_ai_lean_posture", answer)
        self.assertIn("te_pa_ai_lean_$KIND$", answer)
        why = block(MOVES_EFFECTS, "te_pa_move_ai_why")
        self.assertIn("te_pa_ai_why_$KIND$", why)
        # a Grant the kind withholds is Stand aside (te_pa_ai_withhold_<kind>; test_private_actors_petition.AIGrantTest)
        self.assertIn("te_pa_ai_withhold_$KIND$ <= 0", answer)
        # The reason reaches the ledger entry.
        self.assertIn("name = te_pa_l_why", block(MOVES_EFFECTS, "te_pa_move_log_from"))


class EarlyAnswerTest(unittest.TestCase):
    """The second pass, Task W1 (spec § 6.6, plan Review Focus 5): a petition answered from its box, at any point in
    the countdown. te_pa_move_answer_now saves the firm and the target, clears the move first (as te_pa_move_close does
    before it fires the event), and then runs, kind by kind, what the end event's option runs: the frame's answer with
    the same kind, the same reason (0, a player's own) and what the event's immediate stages, opening the second event
    where the option does."""

    SHAPES = ("grant", "stand", "refuse")

    @classmethod
    def setUpClass(cls):
        cls.now = block(MOVES_EFFECTS, "te_pa_move_answer_now")
        cls.events = {}
        for rel in EVENT_FILES:
            cls.events.update({k: v[1] for k, v in parse(rel).items()})
        cls.end = block(MOVES_EFFECTS, "te_pa_move_end")

    def branch(self, code: int) -> str:
        m = re.search(r"limit = \{ var:te_pa_move_kind \?= %d \}" % code, self.now)
        self.assertIsNotNone(m, f"te_pa_move_answer_now has no branch for kind {code}")
        start = self.now.rfind("if = {", 0, m.start())
        depth, i = 0, self.now.index("{", start)
        while True:
            depth += {"{": 1, "}": -1}.get(self.now[i], 0)
            if depth == 0:
                return self.now[start:i + 1]
            i += 1

    def end_event(self, token: str, code: int) -> str:
        m = re.search(r"var:te_pa_move_kind \?= %d \}\s*te_pa_move_close = \{ KIND = %s EVENT = (\S+) \}"
                      % (code, token), self.end)
        return m.group(1)

    def test_answer_now_clears_before_it_answers(self):
        # the firm and the target saved before anything clears them
        saved = self.now.index("var:te_pa_move_firm = { save_scope_as = te_pa_mv_firm }")
        self.assertLess(self.now.index("save_scope_as = te_pa_home"), saved)
        self.assertLess(self.now.index("var:te_pa_move_target ?= { save_scope_as = te_pa_mv_target }"),
                        self.now.index("te_pa_move_clear = yes"))
        for token, code in kinds().items():
            with self.subTest(kind=token):
                body = self.branch(code)
                cleared = body.index("te_pa_move_clear = yes")
                answer = body.index(f"te_pa_move_$SHAPE$ = {{ KIND = {token} }}")
                self.assertLess(cleared, answer)
                if "trigger_event" in body:
                    self.assertLess(cleared, body.index("trigger_event"))
                # the reason is the player's own, as each option sets it
                self.assertLess(body.index("set_variable = { name = te_pa_move_why value = 0 }"), answer)
                # the same answers the end event's three options call
                event = self.events[self.end_event(token, code)]
                calls = {k for o in (v for k, v in items(event) if k == "option") for k, _ in walk(o)}
                for shape in self.SHAPES:
                    self.assertIn(f"te_pa_move_{shape}", calls)
        # nothing answers before a clear: every frame answer in the effect sits after the first clear
        first = self.now.index("te_pa_move_clear = yes")
        for m in re.finditer(r"te_pa_move_(?:\$SHAPE\$|grant|stand|refuse) = \{", self.now):
            self.assertLess(first, m.start())

    def test_what_the_events_immediates_stage(self):
        # te_pa.4 (law): the sides for the tooltips and the firms a refusal pays; Take it up and Refuse show the sides
        law = self.branch(3)
        self.assertIn("te_pa_pt_save_sides = yes", law)
        self.assertIn("set_variable = { name = te_pa_pt_n_other value = te_pa_pt_count_against }", law)
        self.assertIn("te_pa_pt_sides_tt = yes", law)
        immediate = dict(items(self.events["te_pa.4"]))["immediate"]
        self.assertIn("te_pa_pt_save_sides", [k for k, _ in walk(immediate)])
        # te_pa.100 (relief): the line's cost as it stands, for its tooltips and te_pa.101's
        relief = self.branch(4)
        self.assertIn("set_variable = { name = te_pa_rl_ev_cost value = te_pa_rl_quote_mv_value }", relief)

    def test_a_rescue_opens_its_term_as_the_option_does(self):
        relief = self.branch(4)
        opens = relief.index("trigger_event = { id = te_pa.101 popup = yes }")
        self.assertLess(relief.index("scope:te_pa_mv_firm = { te_pa_relief_terms_open = yes }"), opens)
        self.assertLess(relief.index("set_variable = { name = te_pa_rl_terms_firm value = scope:te_pa_mv_firm }"),
                        opens)
        self.assertIn("te_pa_move_shape_$SHAPE$ > 0", relief)    # only a Rescue names a term
        option = text("events/te_pa_relief_events.txt")
        option = option[option.index("name = te_pa.100.a"):option.index("name = te_pa.100.b")]
        self.assertIn("te_pa_relief_terms_open = yes", option)
        self.assertIn("trigger_event = { id = te_pa.101 popup = yes }", option)
        values = parse(MOVES_VALUES)
        self.assertEqual({s: values[f"te_pa_move_shape_{s}"][1] for s in self.SHAPES},
                         {"grant": "1", "stand": "0", "refuse": "-1"})

    def test_a_cleared_move_cannot_be_answered_again(self):
        # the buttons need a move under way, the country's own firm's
        sguis = parse(SGUIS)
        answerable = block("common/scripted_triggers/te_pa_moves_triggers.txt", "te_pa_move_answerable")
        self.assertIn("has_variable = te_pa_move_firm", answerable)
        self.assertIn("owner = root", answerable)
        self.assertIn("has_variable = te_pa_init", answerable)
        for shape in self.SHAPES:
            body = dict(items(sguis[f"te_pa_move_{shape}_sgui"][1]))
            # a Grant is also gated by te_pa_move_can_grant (protection's Back needs Corporate Charters)
            want = {"te_pa_move_answerable": "yes"}
            if shape == "grant":
                want["te_pa_move_can_grant"] = "yes"
            self.assertEqual(dict(items(body["is_valid"])), want)
            effect = dict(items(body["effect"]))
            self.assertEqual(list(effect), ["te_pa_move_answer_now"])
            self.assertEqual(dict(items(effect["te_pa_move_answer_now"])), {"SHAPE": shape})
        # the effect itself does nothing once the move is cleared (a second Execute finds none)
        guard = self.now.index("has_variable = te_pa_move_firm")
        self.assertLess(guard, self.now.index("save_scope_as = te_pa_home"))
        # the clear takes the move's firm, and the countdown ends nothing without one
        self.assertIn("VAR = te_pa_move_firm }", block(MOVES_EFFECTS, "te_pa_move_clear"))
        monthly = block(MOVES_EFFECTS, "te_pa_move_monthly")
        self.assertLess(monthly.index("has_variable = te_pa_move_firm"), monthly.index("te_pa_move_end = yes"))
        self.assertNotIn("te_pa_move_close", monthly)

    def test_the_self_check_has_its_lines_and_row(self):
        debug = text("common/scripted_effects/te_pa_debug_effects.txt")
        for verdict in ("OK", "BROKEN"):
            self.assertIn(f"TE_SELF_CHECK {verdict} petition_answered_early", debug)
        playtest = (ROOT / "docs/testing/private-actors-playtest.md").read_text(encoding="utf-8")
        self.assertIn("| `petition_answered_early`", playtest)
        # armed by the early answer before its clear (it reads the months left), marked by any end after it, read at
        # the country's monthly pulse
        self.assertLess(self.now.index("te_pa_debug_early_arm = yes"), self.now.index("te_pa_move_clear = yes"))
        self.assertIn("te_pa_debug_early_closed = yes", block(MOVES_EFFECTS, "te_pa_move_close"))
        self.assertIn("te_pa_debug_early_read = yes", block("common/scripted_effects/te_pa_debug_effects.txt",
                                                            "te_pa_debug_monthly"))


class StateActionsTest(unittest.TestCase):
    # Task 8's End the Relief Line (end_relief) sits on its own row in the firm's group on its page (te_pa_page_firm),
    # under the same guards
    ACTIONS = ("inquiry", "suit", "audit", "levy", "lift", "charter", "close_press", "end_relief", "close_off")
    # the grant picker's (the Levy and the Charter are grants, their buttons in its popup)
    PICKED = ("levy", "lift", "charter")
    # Task 5a's Close the Press costs through te_pa_sa_close_press_cost (te_pa_sa_cost, or nothing for a Restrained
    # firm's press under Censorship)
    COSTS = ("te_pa_sa_cost", "te_pa_charter_cost", "te_pa_sa_close_press_cost")

    @classmethod
    def setUpClass(cls):
        cls.sguis = parse(SGUIS)
        cls.gui = pa_gui(ROOT)
        cls.picker = text("gui/te_pa_grants_generated.gui")

    def test_every_action_has_a_scripted_gui_with_is_valid_and_its_cost(self):
        for action in self.ACTIONS:
            name = f"te_pa_sa_{action}_sgui"
            with self.subTest(action=action):
                body = dict(items(self.sguis[name][1]))
                self.assertIn("is_valid", body)
                self.assertEqual(dict(items(body["ai_is_valid"])), {"always": "no"})
                costs = [k for k, _ in walk(body["effect"]) if k in self.COSTS]
                if action == "lift":
                    self.assertEqual(costs, [], "lifting the levy costs nothing")
                else:
                    self.assertEqual(len(costs), 1, "an action's cost")
                self.assertIn("custom_tooltip", [k for k, _ in items(body["effect"])])
                self.assertIn(f"GetScriptedGui('{name}')", self.gui + self.picker)

    def test_the_buttons_sit_under_the_own_country_guard(self):
        # the second pass (Task W2): on the firm's page in the Private Actors window, each under the holding it acts
        # on or in the firm's own group, and every control the window holds under te_own_country_only
        # (test_private_actors_window.py's WindowTest)
        from gui_test_helpers import mod_types, unguarded_controls
        self.assertEqual([str(f) for f in unguarded_controls({"te_pa_actor_popup"}, mod_types())], [])
        for action in self.ACTIONS:
            with self.subTest(action=action):
                if action in self.PICKED:
                    # the grant picker's popup (test_pa_privileges.py's PickerGuiTest): a button slot of a shape that
                    # holds the guard and the observer test
                    at = self.picker.index(f"datacontext = \"[GetScriptedGui('te_pa_sa_{action}_sgui')]\"")
                    slot = self.picker[:at][self.picker[:at].rindex("blockoverride "):]
                    self.assertTrue(slot.startswith(('blockoverride "buttons"', 'blockoverride "slot_button"')))
                    continue
                before = self.gui[:self.gui.index(f"GetScriptedGui('te_pa_sa_{action}_sgui')")]
                guard = before.rindex("using = te_own_country_only")
                self.assertGreater(guard, before.rindex("\ttype "))
                self.assertIn("Not( GetMetaPlayer.IsObserver )", before[guard:])

    def test_the_costs_scale_with_standing_and_are_bounded(self):
        values = parse("common/script_values/te_pa_actions_values.txt")
        self.assertEqual(values["te_pa_sa_backers_max"][1], "4")
        self.assertLessEqual(float(values["te_pa_sa_radicals_max"][1]), 0.05)  # vanilla's medium_radicals
        share = dict(items(values["te_pa_sa_cost_share"][1]))
        self.assertEqual(share["value"], "te_pa_v_stand")
        self.assertEqual((share["min"], share["max"]), ("0", "1"))
        cost = block(ACTIONS_EFFECTS, "te_pa_sa_cost")
        self.assertIn("te_pa_sa_backers_apply = { SIZE = $SIZE$ }", cost)
        self.assertIn("add_loyalists_in_state", cost)  # a hated firm is popular to break

    def test_a_hated_firm_pays_loyalists_once_a_year(self):
        # Impose and Lift have no wait, so each pair of clicks won loyalists again (2027-01-01)
        cost = block(ACTIONS_EFFECTS, "te_pa_sa_cost")
        self.assertRegex(cost, r"NOT = \{ scope:te_pa_act_firm = \{ has_variable = te_pa_sa_loyal_wait \} \}\s*\}\s*"
                               r"add_loyalists_in_state = \{[^}]*\}\s*scope:te_pa_act_firm = \{ "
                               r"set_variable = \{ name = te_pa_sa_loyal_wait value = 1 days = 365 \} \}")
        self.assertEqual(cost.count("add_loyalists_in_state"), 1)
        # the hover says so instead of promising them
        self.assertIn("custom_tooltip = te_pa_sa_no_loyalists_tt", cost[cost.index("else_if = {"):])
        self.assertIn("te_pa_drop = { VAR = te_pa_sa_loyal_wait }", block(ACTIONS_EFFECTS, "te_pa_actions_clear"))

    def test_the_backers_cost_is_a_ladder_of_literals(self):
        # Review A's 5: a timed modifier's multiplier is read again after the effect, when scope:te_pa_act_firm is
        # gone; a script value that reads it would then read 0. So the size picks a rung, and each rung is a literal.
        cost = block(ACTIONS_EFFECTS, "te_pa_sa_cost")
        self.assertNotIn("multiplier", cost)
        ladder = block(ACTIONS_EFFECTS, "te_pa_sa_backers_apply")
        rungs = re.findall(r"multiplier = (\S+)", ladder)
        # whole points (the owner's screenshot, 2026-11-29: a half point printed "-0"); under half a point nothing,
        # and te_pa_sa_cost says the move costs no approval (test_private_actors_suit.py's OutcomeTest)
        self.assertEqual(rungs, ["4", "3", "2", "1"])
        self.assertEqual(float(rungs[0]), float(parse("common/script_values/te_pa_actions_values.txt")
                                                   ["te_pa_sa_backers_max"][1]))
        self.assertEqual(len(re.findall(r"te_pa_sa_backers_\$SIZE\$ >= ", ladder)), len(rungs))
        self.assertLess(ladder.index("remove_modifier_if_exists_effect = { MODIFIER = te_pa_sa_backers }"),
                        ladder.index("add_modifier"))
        # No timed te_pa_ modifier anywhere reads a saved scope through its multiplier.
        for path in sorted((ROOT / "common/scripted_effects").glob("te_pa_*.txt")):
            body = path.read_text(encoding="utf-8-sig")
            for m in re.finditer(r"add_modifier = \{([^{}]*)\}", body):
                if "days" in m.group(1) or "months" in m.group(1):
                    mult = re.search(r"multiplier = (\S+)", m.group(1))
                    with self.subTest(file=path.name, modifier=m.group(1).strip()[:60]):
                        self.assertTrue(mult is None or re.fullmatch(r"[\d.]+|te_pa_pr_forbid_backers", mult.group(1)))

    def test_a_timed_modifier_is_never_removed_bare(self):
        # The owner's game, 2026-11-29: Grant a Charter's hover walked `remove_modifier = te_pa_charter_resented` on a
        # group that held none and logged an error each frame it was up (743 lines). Every removal of a modifier the
        # system adds with a term goes behind its test (remove_modifier_if_exists_effect), a hidden one too: a
        # hidden_effect hides the line and still runs.
        def code(text):
            out = []
            for line in text.splitlines():
                quoted = False
                for i, ch in enumerate(line):
                    if ch == '"':
                        quoted = not quoted
                    elif ch == "#" and not quoted:
                        line = line[:i]
                        break
                out.append(line)
            return "\n".join(out)

        def braced(text, start):
            depth = 0
            for i in range(start, len(text)):
                depth += {"{": 1, "}": -1}.get(text[i], 0)
                if depth == 0:
                    return text[start:i + 1]
            return text[start:]

        paths = [path for folder in ("common/scripted_effects", "common/scripted_guis", "common/on_actions",
                                     "common/journal_entries", "events")
                 for path in sorted((ROOT / folder).glob("te_pa*.txt"))]
        bodies = {str(path.relative_to(ROOT)): code(path.read_text(encoding="utf-8-sig")) for path in paths}
        self.assertGreater(len(bodies), 15)
        timed = set()
        for body in bodies.values():
            for m in re.finditer(r"\badd_modifier = \{", body):
                added = braced(body, m.end() - 1)
                if re.search(r"\b(days|weeks|months|years) = |\bis_decaying\b", added):
                    timed.add(re.search(r"\bname = (\S+)", added).group(1))
        # the third pass's Favor's scandal is untimed, its end month a variable (the dynamic-modifier pattern)
        # organizations A1b: the approval costs of Recognize, Ban, Offer Terms and Sweep on the hostile groups, and the
        # legitimacy of a Sweep and of terms with an organization that attacked civilians (te_pa_osa_effects.txt)
        self.assertEqual(timed, {"te_pa_charter_resented", "te_pa_sa_backers", "te_pa_troops_unions",
                                 "te_pa_troops_industrialists", "te_pa_bloodshed_blame",
                                 "te_pa_osa_recog_cost", "te_pa_osa_ban_cost", "te_pa_osa_terms_cost",
                                 "te_pa_osa_sweep_cost", "te_pa_osa_sweep_legit", "te_pa_osa_terms_legit",
                                 # organizations A2b: a Union's Sabotage at its target firm's seat (te_pa_orgv_effects.txt)
                                 "te_pa_org_sabotaged",
                                 # organizations B1: an Attack's and a Sabotage of infrastructure's marks on a state, the
                                 # March's costs and the shock of a head of state killed (te_pa_orgv_b_effects.txt)
                                 "te_pa_org_attacked", "te_pa_org_sabotaged_infra", "te_pa_org_march_policed",
                                 "te_pa_org_march_forbidden", "te_pa_org_regicide_shock",
                                 # organizations C: Disobedience's and a Parallel Administration's marks on a state
                                 # (te_pa_orgv_c_effects.txt)
                                 "te_pa_org_disobey", "te_pa_org_parallel",
                                 # organizations B2: an attack on civilians' unrest in its state and, where let be, the
                                 # groups' approval and the patron's blame (te_pa_orgv_b2_effects.txt)
                                 "te_pa_org_unrest", "te_pa_org_deed_ig_cost", "te_pa_org_patron_blame",
                                 # foreign backing PR 3: barring a hegemon's open backing (te_pa_fb_effects.txt)
                                 "te_pa_ob_bar_backlash"})
        guarded = 0
        for name, body in bodies.items():
            for m in re.finditer(r"\bremove_modifier = (\S+)", body):
                with self.subTest(file=name, modifier=m.group(1)):
                    self.assertNotIn(m.group(1), timed)
            guarded += len(re.findall(r"remove_modifier_if_exists_effect = \{ MODIFIER = (?:%s) \}" % "|".join(timed),
                                      body))
        self.assertGreaterEqual(guarded, 10)

    def test_actions_on_a_holding_need_one_the_state_knows_of(self):
        # pa7: a suit and a levy need a cartel the state can prove; a charter, which makes it lawful, any cartel
        # (a cartel is always known).
        triggers = te_pa("common/scripted_triggers")
        for name in ("te_pa_sa_suable", "te_pa_sa_can_levy"):
            keys = [k for k, _ in walk(triggers[name][1])]
            self.assertIn("te_pa_holds_proven_cartel", keys, name)
            self.assertNotIn("te_pa_holds_cartel", keys, name)
        keys = [k for k, _ in walk(triggers["te_pa_sa_can_charter"][1])]
        self.assertIn("te_pa_holds_cartel", keys)
        self.assertNotIn("te_pa_holds_proven_cartel", keys)

    def test_the_inquiry_is_a_term_in_the_exposure_hook(self):
        hook = block("common/script_values/te_pa_trust_values.txt", "te_pa_expose_hook_value")
        self.assertIn("add = te_pa_inquiry_term", hook)

    def test_the_levy_moves_money_once(self):
        # second pass § 6.1: the firm pays from its Funds and the treasury receives the sum the spend took
        levy = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter")
        spend, take, pay = (levy.index("te_pa_spend_funds = { AMOUNT = te_pa_levy_quarter_value USE = other }"),
                            levy.index("te_pa_levy_take value = scope:te_pa_levy_firm.var:te_pa_spend_amt"),
                            levy.index("add_treasury = var:te_pa_levy_take"))
        self.assertLess(spend, take)
        self.assertLess(take, pay)
        self.assertNotIn("investment_pool", levy)

    def test_the_ai_acts_once_a_quarter(self):
        quarter = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter")
        self.assertIn("te_pa_sa_ai_quarter = yes", quarter)
        ai = block(ACTIONS_EFFECTS, "te_pa_sa_ai_quarter")
        self.assertIn("is_ai = yes", ai)
        self.assertIn("te_pa_sa_ai_done", ai)


class AlertsTest(unittest.TestCase):
    LIST_KEYS = re.compile(r"^(?:any|every|ordered|random)_|_list$|^has_variable_list$|^is_target_in_variable_list$")

    def test_two_alerts_yellow_and_red(self):
        alerts = parse(ALERTS)
        # Task 10's third, a move abroad shown to those it concerns (§ 12.2 rule 3); organizations A1b's two (the
        # organizations design § 16): one Armed (red), one gone underground in the last three months (yellow)
        # organizations A2b's two, an organization's petition, yellow and red as the firms' (the alert's text names a
        # firm, so the organization's petition has its own pair)
        # organizations B2's, an attack on civilians' six-month window with nothing done yet, red (§ 16)
        self.assertEqual(set(alerts), {"te_pa_move_pending", "te_pa_move_due", "te_pa_move_abroad",
                                       "te_pa_org_armed", "te_pa_org_underground", "te_pa_org_pt_pending",
                                       "te_pa_org_pt_due", "te_pa_org_deed"})
        self.assertEqual(dict(items(alerts["te_pa_org_deed"][1]))["color"], "red")
        self.assertEqual(dict(items(alerts["te_pa_move_pending"][1]))["color"], "yellow")
        self.assertEqual(dict(items(alerts["te_pa_move_due"][1]))["color"], "red")
        self.assertEqual(dict(items(alerts["te_pa_org_underground"][1]))["color"], "yellow")
        self.assertEqual(dict(items(alerts["te_pa_org_armed"][1]))["color"], "red")

    def test_valid_reads_variables_only_and_walks_no_list(self):
        values = te_pa("common/script_values")
        for name, (_op, body) in parse(ALERTS).items():
            valid = dict(items(body))["valid"]
            with self.subTest(alert=name):
                first = next(items(valid))
                self.assertEqual(first, ("te_pa_on", "yes"))
                for key, _value in walk(valid):
                    self.assertIsNone(self.LIST_KEYS.search(key), key)
                    self.assertIn(key, {"te_pa_on", "has_variable", "OR", "var:te_pa_move_hand",
                                        "te_pa_v_move_months", "var:te_pa_fm_home", "var:te_pa_fm_prot",
                                        "var:te_pa_fm_state", "owner", "var:te_pa_c_deed_acted"}, key)
                reader = [k for k, _ in walk(values["te_pa_v_move_months"][1])]
                self.assertFalse([k for k in reader if self.LIST_KEYS.search(k)])

    def test_the_teardown_clears_the_alerts_condition(self):
        teardown = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown")
        self.assertIn("te_pa_move_clear = yes", teardown)
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_pa_sa_backers }", block("common/scripted_effects/te_pa_core_effects.txt",
                                                             "te_pa_teardown"))
        clear = block(MOVES_EFFECTS, "te_pa_move_clear")
        for var in ("te_pa_move_firm", "te_pa_move_months", "te_pa_move_hand", "te_pa_move_kind"):
            self.assertIn(f"VAR = {var} }}", clear)

    def test_each_alert_has_its_own_painted_icon(self):
        """Until 2026-11-30 the petition alert and the move abroad borrowed the picture of vanilla's free company
        slot alert, so the top bar could not tell the three apart (the owner: "It'd be worth knowing at a glance if
        you have a free company slot or a petition pending"). Each alert now draws the icon painted for it, named for
        the alert. CI checks out without gfx/, so the file is held to what git tracks."""
        import subprocess

        seen = set()
        for name, (_op, body) in parse(ALERTS).items():
            texture = dict(items(body))["texture"].strip('"')
            with self.subTest(alert=name):
                self.assertEqual(
                    texture, f"gfx/interface/icons/private_actors_icons/{name.removeprefix('te_pa_')}.dds")
                tracked = subprocess.run(["git", "ls-files", "--error-unmatch", texture], cwd=ROOT,
                                         capture_output=True).returncode == 0
                self.assertTrue(tracked or (ROOT / texture).is_file(), f"{texture} is not in the repository")
                self.assertNotIn(texture, seen, "two alerts share one picture")
                seen.add(texture)
        # the three moves' and organizations A1b's two (an organization under arms, one gone underground), and A2b's
        # two (an organization's petition, pending and due), and B2's (an attack on civilians' window)
        self.assertEqual(len(seen), 8)


class LedgerTest(unittest.TestCase):
    def test_task_4bs_codes_sit_in_its_block(self):
        # 18 and 19 are the chassis's lapse lines (te_pa_move_lapse, te_pa_ledger_effects.txt's block): a suit whose
        # target is dissolved lapses from te_pa_actions_clear.
        for rel in (MOVES_EFFECTS, ACTIONS_EFFECTS):
            verbs = {int(v) for v in re.findall(r"\bVERB = (\d+)", text(rel))}
            self.assertTrue(verbs)
            # 14 to 16 are the chassis's posture lines, which the posture doctrine writes (te_pa_doc_month)
            allowed = set(range(30, 40)) | {18, 19} | ({14, 15, 16} if rel == ACTIONS_EFFECTS else set())
            self.assertLessEqual(verbs, allowed, rel)

    def test_the_charter_self_check_has_its_row(self):
        playtest = (ROOT / "docs/testing/private-actors-playtest.md").read_text(encoding="utf-8")
        self.assertIn("| `charter_monopoly`", playtest)
        debug = text("common/scripted_effects/te_pa_debug_effects.txt")
        self.assertIn("TE_SELF_CHECK OK charter_monopoly", debug)
        self.assertIn("TE_SELF_CHECK BROKEN charter_monopoly", debug)



class ReviewFixesTest(unittest.TestCase):
    """The fixes after review A (3, 7) and review E (4, 6, 8, 9) in the frame and the state's actions."""

    TRUST = "common/scripted_effects/te_pa_trust_effects.txt"

    def test_a_charter_is_granted_only_while_it_still_stands(self):
        # A3: the answer re-reads the cartel six months on, as the suit's does; moot, nothing is granted or paid.
        grant = block(self.TRUST, "te_pa_answer_charter_grant")
        self.assertIn("limit = { te_pa_charter_grantable = yes }", grant)
        self.assertLess(grant.index("te_pa_charter_grantable"), grant.index("te_pa_charter_grant = yes"))
        self.assertLess(grant.index("te_pa_charter_grant = yes"), grant.index("else = {"))
        self.assertLess(grant.index("te_pa_charter_cost = yes"), grant.index("else = {"))
        self.assertIn("custom_tooltip = te_pa_answer_charter_moot_tt", grant)
        self.assertIn("name = te_pa_move_why value = 16", grant)
        grantable = block("common/scripted_triggers/te_pa_trust_triggers.txt", "te_pa_charter_grantable")
        for needed in ("te_pa_holds_cartel = yes", "te_pa_cartel_banned = no",
                       "NOT = { has_variable = te_pa_charter }"):
            self.assertIn(needed, grantable)
        self.assertIn("name = te_pa_move_why value = 16", block(self.TRUST, "te_pa_answer_suit_grant"))
        # The moot line comes before the kinds' own, so a moot grant never reads as granted.
        move = block(CUSTOM_LOC, "te_pa_ledger_move")
        self.assertLess(move.index("te_pa_ledger_move_31_moot"), move.index("te_pa_ledger_move_31_1"))
        self.assertIn("var:te_pa_l_why ?= 16", move)

    def test_a_move_abroad_that_ends_early_takes_its_marks(self):
        """#2250: a mark (te_pa_fm_*) ran its own six months whatever became of the move, so the alert counted down
        a move already answered. Each of the three ends clears the marks of its firm and kind, before it drops the
        firm's name, and hidden, since the home's answer is a button with a tooltip."""
        ends = (
            (MOVES_EFFECTS, "te_pa_move_clear", "te_pa_move_firm", ("5", "8")),
            ("common/scripted_effects/te_pa_protect_effects.txt", "te_pa_pp_clear", "te_pa_pp_firm", ("6",)),
            ("common/scripted_effects/te_pa_abroad_effects.txt", "te_pa_ex_clear", "te_pa_ex_firm", ("7",)),
        )
        for rel, name, firm, kinds in ends:
            with self.subTest(effect=name):
                body = block(rel, name)
                walk = body[body.index("hidden_effect = {"):body.index("te_pa_fm_clear = yes")]
                self.assertIn(f"var:{firm} ?= {{ save_scope_as = te_pa_fm_end_firm }}", walk)
                self.assertIn("exists = scope:te_pa_fm_end_firm", walk)
                self.assertIn("var:te_pa_fm_firm ?= scope:te_pa_fm_end_firm", walk)
                self.assertEqual(tuple(re.findall(r"var:te_pa_fm_kind \?= (\d)", walk)), kinds)
                self.assertLess(body.index("te_pa_fm_clear = yes"), body.index(f"te_pa_drop = {{ VAR = {firm} }}"))
        # the marks' kinds as they are written: protection 5 and 6, an expulsion 7, investment rights 8
        written = set()
        for path in sorted((ROOT / "common" / "scripted_effects").glob("te_pa_*.txt")):
            written |= set(re.findall(r"te_pa_fm_mark_all = \{ KIND = (\d) \}", path.read_text(encoding="utf-8-sig")))
        self.assertEqual(written, {"5", "6", "7", "8"})

    def test_a_cleared_firm_ends_what_names_it(self):
        # A7, E9: one clear path for a firm's moves: a suit against it lapses with its own line, a candidate naming
        # it goes, and the marks of a move abroad naming it go from every country.
        clear = block(ACTIONS_EFFECTS, "te_pa_actions_clear")
        # a petition's target can be a state: a firm's record is asked for before the comparison, which would log
        for var in ("te_pa_suit_view", "te_pa_move_target", "te_pa_move_cand_target"):
            self.assertRegex(clear, rf"var:{var} \?= \{{\s*has_variable = te_pa_init\s*this = scope:te_pa_cleared_firm\s*\}}")
        self.assertIn("te_pa_move_lapse = { VERB = 18 }", clear)
        self.assertIn("var:te_pa_fm_firm ?= scope:te_pa_cleared_firm", clear)
        self.assertIn("te_pa_fm_clear = yes", clear)
        lapse = block(MOVES_EFFECTS, "te_pa_move_lapse")
        self.assertLess(lapse.index("te_pa_move_log_from = { VERB = $VERB$"), lapse.index("te_pa_move_clear = yes"))
        self.assertIn("clear_saved_scope = te_pa_mv_target", lapse)  # no target: the one a suit named is going
        verbs = {m.group(1): m.group(2) for m in re.finditer(r"var:te_pa_l_verb \?= (\d+) \}\s*localization_key = (\w+)",
                                                             block(CUSTOM_LOC, "te_pa_ledger_line"))}
        self.assertEqual((verbs["18"], verbs["19"]), ("te_pa_ledger_verb_18", "te_pa_ledger_verb_19"))

    def test_grant_a_charter_waits_for_the_firms_own_petition(self):
        # E4: granted unasked while its petition runs, the charter would be paid for twice.
        row = block("common/scripted_triggers/te_pa_actions_triggers.txt", "te_pa_sa_can_charter_row")
        tip = row[row.index("te_pa_sa_charter_pending_tt"):]
        self.assertIn("var:te_pa_move_kind ?= 1", tip)
        self.assertIn("NOT = { this = root.var:te_pa_move_firm }", tip)

    def test_the_printed_chance_leaves_a_secret_regulator_out(self):
        # E6: the ledger's chance and the roll differ only by a regulator the state can't see.
        # The firm's influence is the term that differs (the owner's new chance, 2026-11-29:
        # test_private_actors_suit.py's ChanceTest evaluates both).
        values = text("common/script_values/te_pa_actions_values.txt")
        shown = block("common/script_values/te_pa_actions_values.txt", "te_pa_case_chance_shown_value")
        rolled = block("common/script_values/te_pa_actions_values.txt", "te_pa_case_chance_value")
        self.assertIn("add = te_pa_case_influence_shown_term", shown)
        self.assertNotIn("te_pa_case_influence_term", shown)
        self.assertIn("add = te_pa_case_influence_term", rolled)
        shown_term = block("common/script_values/te_pa_actions_values.txt", "te_pa_case_influence_shown_term")
        rolled_term = block("common/script_values/te_pa_actions_values.txt", "te_pa_case_influence_term")
        self.assertIn("value = te_pa_reg_shown_value", shown_term)
        self.assertNotIn("te_pa_v_reg", shown_term)
        self.assertIn("value = te_pa_v_reg", rolled_term)
        self.assertIn("te_pa_case_chance_part", values)
        self.assertIn("value = te_pa_case_chance_shown_value", block(ACTIONS_EFFECTS, "te_pa_case_begin"))
        self.assertIn("chance = te_pa_case_chance_value", block(ACTIONS_EFFECTS, "te_pa_case_verdict"))
        for path in sorted((ROOT / "common/scripted_effects").glob("te_pa_*.txt")):
            with self.subTest(file=path.name):
                self.assertNotIn("name = te_pa_l_size value = te_pa_case_chance_value",
                                 path.read_text(encoding="utf-8-sig"))

    def test_arbitrate_copies_the_row_after_its_cost(self):
        # E8: the Connections cost is taken after the action's own sync, so the cost syncs again.
        cost = block("common/scripted_effects/te_pa_workforce_effects.txt", "te_pa_arb_cost")
        self.assertLess(cost.index("te_pa_conn_set = { TO = te_pa_conn_after_arb WHY = ev }"), cost.index("te_pa_row_sync = yes"))



def _system(path: Path) -> str:
    """The system a file belongs to: te_pa_relief_values.txt and te_pa_relief_effects.txt are both relief's."""
    return re.sub(r"_(values|effects|events)$", "", path.stem[len("te_pa_"):])


class ReasonCodeTest(unittest.TestCase):
    """No two reasons share a code. The Standing branch and the Concessions branch both took 17 on 2026-11-29 (a law
    its government would not enact now; the state's rank against the host), and nothing failed until the merge; the
    rights petition's moved up by one. One code, one meaning: the code list in te_pa_moves_values.txt names each code
    once and in order, te_pa_ledger_why turns each into words of its own, and every value or effect that writes a code
    (te_pa_ai_why_<kind>, te_pa_ai_withhold_<kind>, a literal te_pa_move_why) is one system's, but for the frame's 0
    and 1 and the moot 16 that several kinds share by design."""

    SHARED = {0, 1, 16}
    # Codes with no words of their own: 0 says nothing, and 16's line is te_pa_ledger_move_31_moot.
    WORDLESS = {0, 16}
    # One reason in two kinds' terms, two codes by design: the executive's interest group in government, the
    # protection petition's (15) and the rights petition's (21).
    SAME_WORDS = ({15, 21},)

    @classmethod
    def setUpClass(cls):
        values = text(MOVES_VALUES)
        start = values.index("# Why an answer was given")
        end = values.index("# Later tasks add theirs from", start)
        cls.listed = [int(c) for c in re.findall(r"(?:^#\s+|\s{2,})(\d+) (?=[a-z])", values[start:end], re.M)]
        cls.next_free = int(re.search(r"# Later tasks add theirs from (\d+)\.", values[end:]).group(1))
        why = next(v for k, v in items(parse(CUSTOM_LOC)) if k == "te_pa_ledger_why")
        cls.branches = []
        for k, v in items(why):
            if k != "text":
                continue
            body = dict(items(v))
            code = None
            if "trigger" in body:
                code = int(dict(items(body["trigger"]))["var:te_pa_l_why"])
            cls.branches.append((code, body["localization_key"]))
        cls.loc = {}
        for path in sorted((ROOT / "localization" / "english").glob("*.yml")):
            for m in re.finditer(r'(?m)^ (te_pa_why_\w+):0 "(.*)"$', path.read_text(encoding="utf-8-sig")):
                cls.loc[m.group(1)] = m.group(2)
        # who writes each code: the kinds' script values, and the effects and events that set one outright
        cls.writers = {}
        for path in sorted((ROOT / "common" / "script_values").glob("te_pa_*.txt")):
            for name, body in items(parse(path.relative_to(ROOT))):
                if not re.fullmatch(r"te_pa_ai_(why|withhold)_\w+", name):
                    continue
                found = [body] if not isinstance(body, (dict, list)) else [v for k, v in walk(body) if k == "value"]
                for v in found:
                    if isinstance(v, str) and v.isdigit():
                        cls.writers.setdefault(int(v), set()).add((_system(path), name))
        for folder in ("common/scripted_effects", "events"):
            for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
                for m in re.finditer(r"name = te_pa_move_why value = (\d+)\b", path.read_text(encoding="utf-8-sig")):
                    cls.writers.setdefault(int(m.group(1)), set()).add((_system(path), path.name))

    def test_the_list_names_each_code_once_in_order(self):
        doubled = sorted({c for c in self.listed if self.listed.count(c) > 1})
        self.assertEqual(doubled, [], "a code listed twice")
        # the codes run 0 up, and the next free follows; the third pass's Favor keeps its own block, 200 up
        self.assertEqual([c for c in self.listed if c < 200], list(range(self.next_free)),
                         "the codes run 0 up, and the next free follows")
        # pa4's two requests (Invest Here, Keep the Peace) take codes from their reserved ledger range, 245 up; P3's
        # holdings on request theirs, 463 up, as their ledger verbs are
        self.assertEqual([c for c in self.listed if c >= 200], [200, 201, 202, 203, 245, 246, 463, 464],
                         "the Favor's block")

    def test_each_code_has_words_of_its_own(self):
        codes = [c for c, _key in self.branches if c is not None]
        self.assertEqual(sorted({c for c in codes if codes.count(c) > 1}), [], "two branches for one code")
        self.assertEqual(self.branches[-1][0], None, "the fallback last")
        for code, key in self.branches:
            if code is not None:
                self.assertEqual(key, f"te_pa_why_{code}")
        self.assertEqual(set(codes), set(self.listed) - self.WORDLESS)
        by_text = {}
        for c in codes:
            by_text.setdefault(self.loc[f"te_pa_why_{c}"], set()).add(c)
        same = [shared for shared in by_text.values() if len(shared) > 1]
        self.assertEqual(sorted(map(sorted, same)), sorted(map(sorted, self.SAME_WORDS)), "two codes with the same words")

    def test_each_code_is_one_systems(self):
        self.assertTrue(self.writers)
        self.assertLessEqual(set(self.writers), set(self.listed), "a code written that the list does not name")
        for code, who in sorted(self.writers.items()):
            if code in self.SHARED:
                continue
            with self.subTest(code=code):
                self.assertEqual(len({system for system, _name in who}), 1, sorted(who))
        # the rights petition's and the law's withholding stay apart, as the merge left them
        self.assertEqual({s for s, _n in self.writers[17]}, {"politics"})
        self.assertEqual({s for s, _n in self.writers[22]}, {"rights"})
        for code in (18, 19, 20, 21):
            self.assertEqual({s for s, _n in self.writers[code]}, {"rights"}, code)


if __name__ == "__main__":
    unittest.main()
