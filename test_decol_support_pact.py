"""Support Colonial Empire: an overlord's pact with a subject's colonial empire (2026-12-04).

The owner's note, replying to the release-request change: "maybe we should also add a diplomatic
pact under overlord actions to support their colonial empire (maybe increase their colonial
stability, costs the overlord reduced infamy decay, money, and if they have it active, colonial
stability". The action is common/diplomatic_actions/decol_support_colonial_empire.txt; the design
and its numbers are in docs/systems/mod_systems/decolonization.md § Support Colonial Empire.

These tests hold:

1. the action's shape: an overlord action the subject approves, shown only on a direct subject
   whose Colonial Empire entry runs, ended by the rule, the release and the entry's end, with a
   year's wait after a break and the ramp reset on signing;
2. the modifiers: every key is an engine or mod modifier type, and the upkeep is a Budget line;
3. the two stability terms, each in the bar once and in the uncapped total through its group;
4. the one refresh site, the only place the two cost modifiers are added;
5. teardown: everything the support does reads decol_support_received, which needs the rule, the
   entry, the overlord and peace; the refresh runs whatever the rule, so the costs come off;
6. the AI: every score line has a desc, no is_ai, and the release interplay reads the support;
7. the self-check for the one engine read nobody has seen work;
8. the arithmetic: the weekly cost of a worked subject, the term by rank and ramp, the gate's
   each condition and both AI scores against the engine's break line, run on the files' own text.

The in-game half is on the play-test list, docs/testing/colonial-holdings-playtest.md.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ACTION_NAME = "decol_support_colonial_empire"


def _raw(*parts):
    return (ROOT.joinpath(*parts)).read_text(encoding="utf-8-sig")


def _read(*parts):
    return re.sub(r"#[^\n]*", "", _raw(*parts))


def _close(text, open_idx):
    depth = 0
    for i in range(open_idx, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    raise AssertionError("unbalanced braces")


def _def(text, name):
    m = re.compile(r"^" + re.escape(name) + r"\s*=\s*\{", re.M).search(text)
    if m is None:
        raise AssertionError(f"{name} not defined")
    return text[m.end():_close(text, m.end() - 1)]


def _block(text, name, start=0):
    m = re.compile(r"(?<![\w.:$])" + re.escape(name) + r"\s*=\s*\{").search(text, start)
    if m is None:
        raise AssertionError(f"{name} not found")
    return text[m.end():_close(text, m.end() - 1)]


def _blocks(text, name):
    out = []
    for m in re.compile(r"(?<![\w.:$])" + re.escape(name) + r"\s*=\s*\{").finditer(text):
        out.append(text[m.end():_close(text, m.end() - 1)])
    return out


def _norm(text):
    return " ".join(text.split())


ACTION_FILE = _read("common", "diplomatic_actions", f"{ACTION_NAME}.txt")
ACTION = _def(ACTION_FILE, ACTION_NAME)
PACT = _block(ACTION, "pact")
AI = _block(ACTION, "ai")
TRIGGERS = _read("common", "scripted_triggers", "decol_support_triggers.txt")
EFFECTS = _read("common", "scripted_effects", "decol_support_effects.txt")
VALUES = _read("common", "script_values", "decol_support_values.txt")
MODIFIERS = _read("common", "static_modifiers", "decol_support_modifiers.txt")
CE_VALUES = _read("common", "script_values", "colonial_empire_values.txt")
BARS = _read("common", "scripted_progress_bars", "extra_progress_bars.txt")
BUTTONS = _read("common", "scripted_buttons", "colonial_empire_buttons.txt")
EVENTS = _read("events", "decolonization_events.txt")
ON_ACTIONS = _read("common", "on_actions", "extra_on_actions.txt")


# --- A small evaluator for the script values and triggers these tests run ---
# It reads the files' own text, so a changed operation (a lost divide, a
# condition dropped from a gate) changes the figure the test computes. Script
# values: value / add / subtract / multiply / divide / min (a floor) / max (a
# ceiling), and if / else_if / else on the running value. Triggers: AND, OR,
# NOT and numeric comparisons; every other clause is looked up, by its text,
# in the facts a test supplies, and an unknown one fails the test.
_TOKEN = re.compile(r'"[^"]*"|[<>!?]=|[<>=]|\{|\}|[^\s{}=<>!?"]+')
_OPS = {"=", "?=", "<", "<=", ">", ">=", "!="}


def _parse(text):
    tokens = _TOKEN.findall(text)
    pos = 0

    def block():
        nonlocal pos
        out = []
        while pos < len(tokens) and tokens[pos] != "}":
            key = tokens[pos]
            pos += 1
            if pos < len(tokens) and tokens[pos] in _OPS:
                op = tokens[pos]
                pos += 1
                if tokens[pos] == "{":
                    pos += 1
                    val = block()
                    pos += 1
                else:
                    val = tokens[pos]
                    pos += 1
                out.append((key, op, val))
            else:
                out.append((key, None, None))
        return out

    return block()


def _render(statements):
    parts = []
    for key, op, val in statements:
        if op is None:
            parts.append(key)
        elif isinstance(val, list):
            parts.append(f"{key} {op} {{ {_render(val)} }}")
        else:
            parts.append(f"{key} {op} {val}")
    return " ".join(parts)


DEFS = {k: v for k, _, v in _parse(VALUES) + _parse(CE_VALUES)}
DEFS.update({k: v for k, _, v in _parse(TRIGGERS)})
BREAK_THRESHOLD = float(json.loads(_raw("vanilla_parsed", "defines.json"))["NAI"]["DIPLO_PROPOSAL_BREAK_THRESHOLD"])


def _num(token, env, facts):
    if isinstance(token, list):
        return _value(token, env, facts)
    try:
        return float(token)
    except ValueError:
        pass
    if token in env:
        return env[token]
    return _num(DEFS[token], env, facts)


def _value(block, env, facts, start=0.0):
    v = start
    matched = False
    for key, _, val in block:
        if key in ("if", "else_if", "else"):
            if key == "if":
                matched = False
            elif matched:
                continue
            body = [st for st in val if st[0] != "limit"]
            if key != "else":
                limit = [st[2] for st in val if st[0] == "limit"][0]
                if not _trigger(limit, env, facts):
                    continue
            matched = True
            v = _value(body, env, facts, v)
        elif key == "value":
            v = _num(val, env, facts)
        elif key == "add":
            v += _num(val, env, facts)
        elif key == "subtract":
            v -= _num(val, env, facts)
        elif key == "multiply":
            v *= _num(val, env, facts)
        elif key == "divide":
            v /= _num(val, env, facts)
        elif key == "min":
            v = max(v, _num(val, env, facts))
        elif key == "max":
            v = min(v, _num(val, env, facts))
        elif key != "desc":
            raise AssertionError(f"the evaluator does not know {key}")
    return v


def _trigger(block, env, facts):
    for key, op, val in block:
        if key == "OR":
            ok = any(_trigger([st], env, facts) for st in val)
        elif key == "AND":
            ok = _trigger(val, env, facts)
        elif key == "NOT":
            ok = not _trigger(val, env, facts)
        elif op in ("<", "<=", ">", ">="):
            a, b = _num(key, env, facts), _num(val, env, facts)
            ok = {"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[op]
        else:
            text = _render([(key, op, val)])
            if text not in facts:
                raise KeyError(f"no fact for: {text}")
            ok = facts[text]
        if not ok:
            return False
    return True


def _script_files():
    for top in ("common", "events"):
        for path in sorted((ROOT / top).rglob("*.txt")):
            yield path, re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))


class ActionShapeTests(unittest.TestCase):
    def test_an_overlord_action_the_subject_approves(self):
        self.assertIn("overlord", _norm(_block(ACTION, "groups")).split())
        self.assertRegex(ACTION, r"requires_approval\s*=\s*yes")
        self.assertRegex(ACTION, r"should_notify_third_parties\s*=\s*no")
        self.assertRegex(PACT, r"maintenance_paid_by\s*=\s*first_country")

    def test_reuses_vanilla_support_regimes_picture(self):
        self.assertIn('texture = "gfx/interface/icons/diplomatic_action_icons/support_regime.dds"', ACTION)

    def test_only_on_a_direct_subject(self):
        self.assertIn("is_direct_subject_of = root", _norm(_block(ACTION, "potential")))

    def test_the_requirements_end_it_with_the_rule_the_subject_and_the_entry(self):
        reqs = [_norm(r) for r in _blocks(PACT, "requirement_to_maintain")]
        joined = " | ".join(reqs)
        self.assertIn("has_game_rule = decolonization_enabled", joined)
        self.assertIn("is_direct_subject_of = root", joined)
        self.assertIn("has_journal_entry = je_colonial_empire", joined)
        self.assertIn("NOT = { has_war_with = scope:target_country }", joined)
        for req in reqs:
            with self.subTest(requirement=req[:60]):
                self.assertIn("custom_tooltip", req, "each requirement names itself to the player")

    def test_a_break_by_either_side_bars_the_pair_for_a_while(self):
        # The mark goes on the subject and names the overlord, whichever side
        # the engine makes root when the pact is broken; possible reads it for
        # the pair (review of #2371).
        breaking = _norm(_block(PACT, "manual_break_effect"))
        self.assertIn("if = { limit = { scope:target_country = { is_direct_subject_of = root } } "
                      "scope:target_country = { set_variable = { name = decol_support_broken value = root "
                      "days = decol_support_break_cooldown_days } } }", breaking)
        self.assertIn("else_if = { limit = { is_direct_subject_of = scope:target_country } "
                      "set_variable = { name = decol_support_broken value = scope:target_country "
                      "days = decol_support_break_cooldown_days } }", breaking)
        self.assertIn("NOT = { var:decol_support_broken ?= root }", _norm(_block(ACTION, "possible")))

    def test_two_sided_like_vanillas_support_regime(self):
        # Vanilla's approval pacts leave is_two_sided_pact unset; a one-sided
        # pact may hide it from the subject or stop it breaking it.
        self.assertNotIn("is_two_sided_pact", ACTION)

    def test_signing_starts_the_ramp_from_nothing(self):
        accepted = _norm(_block(ACTION, "accept_effect"))
        self.assertIn("set_variable = { name = decol_support_months value = 0 }", accepted)
        self.assertIn("custom_tooltip = decol_support_terms_subject_tt", accepted)
        self.assertIn("custom_tooltip = decol_support_terms_overlord_tt", accepted)

    def test_a_decline_holds_the_ai_back(self):
        self.assertIn("decol_support_declined", _block(ACTION, "decline_effect"))
        self.assertIn("NOT = { has_variable = decol_support_declined }", _norm(_block(AI, "will_propose")))

    def test_the_pact_type_is_read_where_the_action_is(self):
        held = _norm(_def(TRIGGERS, "decol_support_pact_held"))
        self.assertIn(f"type = {ACTION_NAME}", held)
        self.assertIn("who = prev", held)


class ModifierTests(unittest.TestCase):
    def _known_types(self):
        known = set(json.loads(_raw("vanilla_parsed", "common", "modifier_types.json")))
        for path in (ROOT / "common" / "modifier_type_definitions").glob("*.txt"):
            known.update(re.findall(r"(?m)^(\w+)\s*=\s*\{", path.read_text(encoding="utf-8-sig")))
        return known

    def test_every_modifier_key_is_a_type(self):
        known = self._known_types()
        for name in ("decol_support_upkeep_modifier", "decol_support_reputation_modifier",
                     "decol_support_loyalty_modifier"):
            body = _def(MODIFIERS, name)
            keys = [k for k in re.findall(r"(?m)^\s*(\w+)\s*=", body) if k != "icon"]
            self.assertTrue(keys, name)
            for key in keys:
                with self.subTest(modifier=name, key=key):
                    self.assertIn(key, known)

    def test_the_costs_have_the_right_sign(self):
        self.assertIn("country_expenses_add = 1", _norm(_def(MODIFIERS, "decol_support_upkeep_modifier")))
        self.assertIn("country_te_budget_expense_colonial_add = 1",
                      _norm(_def(MODIFIERS, "decol_support_upkeep_modifier")))
        self.assertIn("country_infamy_decay_mult = -0.01",
                      _norm(_def(MODIFIERS, "decol_support_reputation_modifier")))

    def test_the_upkeep_is_a_budget_line(self):
        gen = _raw("scripts", "generators", "gen_budget_breakdown.py")
        colonial = re.search(r'"colonial": \("Colonial Development", \(([^)]*)\)\)', gen)
        self.assertIsNotNone(colonial)
        self.assertIn('"decol_support_upkeep_modifier"', colonial.group(1))


class StabilityTermTests(unittest.TestCase):
    LEAVES = ("colonial_stability_term_overlord_support", "colonial_stability_term_support_given")

    def test_each_leaf_is_in_the_bar_once(self):
        bar = _norm(_def(BARS, "colonial_stability_bar"))
        for leaf in self.LEAVES:
            with self.subTest(leaf=leaf):
                self.assertEqual(bar.count(f"value = owner.{leaf} "), 1)

    def test_each_leaf_is_in_the_support_group_and_the_totals(self):
        group = _norm(_def(CE_VALUES, "colonial_stability_drift_support"))
        for leaf in self.LEAVES:
            with self.subTest(leaf=leaf):
                self.assertIn(leaf, group)
        for total in ("colonial_stability_drift_uncapped", "colonial_stability_drift_uncapped_display"):
            with self.subTest(total=total):
                self.assertIn("add = colonial_stability_drift_support", _norm(_def(CE_VALUES, total)))

    def test_the_subjects_term_needs_the_support_to_count(self):
        body = _norm(_def(CE_VALUES, "colonial_stability_term_overlord_support"))
        self.assertIn("limit = { decol_support_received = yes }", body)
        self.assertIn("add = decol_support_term_value", body)

    def test_the_overlords_term_is_a_cost(self):
        self.assertLess(float(re.search(r"(?m)^decol_support_given_term = (\S+)", VALUES).group(1)), 0)
        self.assertGreater(float(re.search(r"(?m)^decol_support_full_term = (\S+)", VALUES).group(1)), 0)
        body = _norm(_def(CE_VALUES, "colonial_stability_term_support_given"))
        self.assertIn("decol_support_given_count_value", body)
        self.assertIn("multiply = decol_support_given_term", body)

    def test_a_lesser_overlord_gives_less_and_nobody_is_barred(self):
        major = float(re.search(r"(?m)^decol_support_rank_factor_major = (\S+)", VALUES).group(1))
        minor = float(re.search(r"(?m)^decol_support_rank_factor_minor = (\S+)", VALUES).group(1))
        self.assertTrue(0 < minor < major < 1)
        self.assertNotIn("country_rank", _norm(_block(ACTION, "potential")))
        self.assertNotIn("country_rank", _norm(_block(ACTION, "possible")))


class RefreshTests(unittest.TestCase):
    def test_one_call_site(self):
        calls = [path.name for path, text in _script_files()
                 for _ in re.finditer(r"\bdecol_support_refresh\s*=\s*yes", text)]
        self.assertEqual(calls, ["extra_on_actions.txt"])
        self.assertIn("decol_support_refresh = yes", _def(ON_ACTIONS, "decolonization_events_on_action"))

    def test_only_the_refresh_adds_the_modifiers(self):
        for path, text in _script_files():
            for m in re.finditer(r"add_modifier\s*=\s*\{", text):
                body = _norm(text[m.end():_close(text, m.end() - 1)])
                if "decol_support_" in body:
                    with self.subTest(file=path.name):
                        self.assertEqual(path.name, "decol_support_effects.txt")

    def test_it_removes_before_it_adds(self):
        body = _def(EFFECTS, "decol_support_refresh")
        for name in ("decol_support_upkeep_modifier", "decol_support_reputation_modifier"):
            with self.subTest(modifier=name):
                removed = body.index(f"MODIFIER = {name}")
                added = body.index(f"name = {name}")
                self.assertLess(removed, added)

    def test_it_counts_only_support_that_counts(self):
        body = _norm(_def(EFFECTS, "decol_support_refresh"))
        self.assertIn("every_direct_subject = { limit = { decol_support_received = yes }", body)
        self.assertIn("clamp_variable = { name = decol_support_months min = 0 max = decol_support_ramp_months }",
                      body)


class LibertyDesireTests(unittest.TestCase):
    """The subject's lower liberty desire (owner, 2026-12-15): "Can we make 'Support Colonial
    Empire' reduce liberty desire of your subject?" At vanilla Support Regime's -0.1 a week."""

    def test_the_modifier_lowers_liberty_desire(self):
        self.assertIn("country_liberty_desire_add = -0.01",
                      _norm(_def(MODIFIERS, "decol_support_loyalty_modifier")))

    def test_the_weekly_figure_matches_vanillas_support_regime(self):
        values = _read("common", "script_values", "decol_support_values.txt")
        self.assertRegex(values, r"(?m)^decol_support_liberty_desire_weekly = 0\.1$")
        vanilla = json.dumps(json.loads(_raw("vanilla_parsed", "common", "diplomatic_actions.json")))
        self.assertIn('"country_liberty_desire_add": ["=", "-0.1"]', vanilla)

    def test_each_counted_subject_gets_it_for_a_limited_time(self):
        body = _norm(_def(EFFECTS, "decol_support_refresh"))
        loop = body[body.index("every_direct_subject = { limit = { decol_support_received = yes }"):]
        removed = loop.index("MODIFIER = decol_support_loyalty_modifier")
        added = loop.index("add_modifier = { name = decol_support_loyalty_modifier "
                           "multiplier = decol_support_liberty_desire_multiplier days = 45 }")
        self.assertLess(removed, added)

    def test_a_subject_whose_support_stops_counting_loses_it(self):
        body = _norm(_def(EFFECTS, "decol_support_refresh"))
        self.assertIn("limit = { has_modifier = decol_support_loyalty_modifier "
                      "decol_support_received = no } remove_modifier = decol_support_loyalty_modifier",
                      body)

    def test_the_tooltip_states_it(self):
        loc = _raw("localization", "english", "te_diplomacy_l_english.yml")
        line = next(ln for ln in loc.splitlines() if ln.startswith(" decol_support_terms_subject_tt:"))
        self.assertIn("decol_support_liberty_desire_weekly", line)
        self.assertIn("concept_liberty_desire", line)


class TeardownTests(unittest.TestCase):
    def test_the_support_counts_only_with_the_rule_the_entry_the_overlord_and_peace(self):
        body = _norm(_def(TRIGGERS, "decol_support_received"))
        for clause in ("has_game_rule = decolonization_enabled", "is_subject = yes",
                       "has_journal_entry = je_colonial_empire", "decol_support_pact_held = yes",
                       "NOT = { has_war_with = prev }"):
            with self.subTest(clause=clause):
                self.assertIn(clause, body)

    GATE_CLAUSES = ("has_variable = decol_support_given_count",
                    "has_modifier = decol_support_upkeep_modifier",
                    "has_modifier = decol_support_reputation_modifier",
                    "any_direct_subject = { decol_support_pact_held = yes }",
                    # The self-check's mark: without it a pact the read cannot
                    # see opens no pass, and BROKEN never prints (review of #2371).
                    "any_direct_subject = { var:decol_support_signed ?= prev }")

    def test_each_condition_opens_the_monthly_pass(self):
        gate = DEFS["decol_support_refresh_due"]
        for clause in self.GATE_CLAUSES:
            with self.subTest(clause=clause):
                facts = {c: c == clause for c in self.GATE_CLAUSES}
                self.assertTrue(_trigger(gate, {}, facts))
        self.assertFalse(_trigger(gate, {}, {c: False for c in self.GATE_CLAUSES}))

    def test_the_self_check_reads_the_mark_the_gate_admits(self):
        self.assertIn("var:decol_support_signed ?= prev", _norm(_def(EFFECTS, "decol_support_refresh")))
        self.assertIn("set_variable = { name = decol_support_signed value = root days = 62 }",
                      _norm(_block(ACTION, "accept_effect")))

    def test_the_refresh_runs_whatever_the_rule(self):
        gate = _norm(_def(TRIGGERS, "decol_support_refresh_due"))
        self.assertNotIn("has_game_rule", gate)
        on_action = _def(ON_ACTIONS, "decolonization_events_on_action")
        call = on_action.index("decol_support_refresh = yes")
        self.assertIn("decol_support_refresh_due = yes", on_action[max(0, call - 120):call])

    def test_no_support_takes_the_costs_and_the_count_away(self):
        body = _norm(_def(EFFECTS, "decol_support_refresh"))
        self.assertIn("else_if = { limit = { has_variable = decol_support_given_count } "
                      "remove_variable = decol_support_given_count }", body)

    def test_a_gone_pact_takes_its_ramp(self):
        body = _norm(_def(EFFECTS, "decol_support_refresh"))
        self.assertIn("has_variable = decol_support_months decol_support_pact_held = no } "
                      "remove_variable = decol_support_months", body)


class AiTests(unittest.TestCase):
    def test_every_score_line_has_a_desc(self):
        for score in ("propose_score", "accept_score"):
            body = _block(AI, score)
            adds = list(re.finditer(r"(?<![\w.:$])add\s*=\s*\{", body))
            self.assertTrue(adds, score)
            for m in adds:
                inner = body[m.end():_close(body, m.end() - 1)]
                with self.subTest(score=score, line=_norm(inner)[:50]):
                    self.assertRegex(inner, r'desc\s*=\s*"\w+"')

    def test_no_is_ai(self):
        for name, text in (("action", ACTION_FILE), ("triggers", TRIGGERS), ("effects", EFFECTS),
                           ("values", VALUES)):
            with self.subTest(file=name):
                self.assertNotIn("is_ai", text)

    def test_the_ai_offers_only_what_it_can_afford(self):
        body = _norm(_block(AI, "will_propose"))
        self.assertIn("in_default = no", body)
        self.assertIn("net_fixed_income > decol_support_offer_weekly_cost", body)
        self.assertIn("modifier:country_infamy_decay_mult > decol_support_ai_infamy_decay_floor", body)
        self.assertIn("colonial_empire_live_bar < decol_support_ai_offer_below", body)

    def test_the_offer_and_break_lines_do_not_flip(self):
        offer = float(re.search(r"(?m)^decol_support_ai_offer_below = (\S+)", VALUES).group(1))
        recovered = float(re.search(r"(?m)^decol_support_ai_recovered_bar = (\S+)", VALUES).group(1))
        floor = float(re.search(r"(?m)^decol_support_ai_own_bar_floor = (\S+)", VALUES).group(1))
        own_break = float(re.search(r"(?m)^decol_support_ai_own_bar_break = (\S+)", VALUES).group(1))
        self.assertGreater(recovered, offer)
        self.assertGreater(floor, own_break)

    def test_a_supported_subject_asks_less_for_releases(self):
        buttons = [m for m in re.finditer(r"multiply = decol_support_ai_release_factor", BUTTONS)]
        self.assertEqual(len(buttons), 3)
        factor = float(re.search(r"(?m)^decol_support_ai_release_factor = (\S+)", VALUES).group(1))
        self.assertTrue(0 < factor < 1, "a weight, not a lock")

    def test_a_supported_subject_takes_its_release_options_less(self):
        # The nine options the overlord's hold and the civil war's hold weigh 0
        # (test_colonial_overlord_decides.EventOptionTests), each halved under
        # support, just before those holds.
        line = ("modifier = { trigger = { decol_support_received = yes } factor = 0.5 } "
                "modifier = { trigger = { decol_overlord_decides = yes } factor = 0 }")
        self.assertEqual(_norm(EVENTS).count(line), 9)

    def test_no_dormant_weights_in_the_overlords_popups(self):
        # .405 and .406 reach only a player overlord, who chooses: a weight for
        # the support there would never apply (review of #2371).
        for event in ("decolonization_events.405", "decolonization_events.406"):
            with self.subTest(event=event):
                self.assertNotIn("decol_support", _def(EVENTS, event))


class AiBreakTests(unittest.TestCase):
    """The engine breaks a pact only when the breaker's acceptance, as if asked,
    is at or below DIPLO_PROPOSAL_BREAK_THRESHOLD (-100), and only once will_break
    holds. These run both scores and will_break for the documented cases."""

    ATTITUDES = ("domineering", "protective")

    def _subject(self, liberty_desire, bar, attitude=None):
        env = {"liberty_desire": liberty_desire, "colonial_empire_live_bar": bar}
        facts = {"is_direct_subject_of = scope:actor": True,
                 "is_direct_subject_of = scope:target_country": True,
                 "scope:target_country = { is_direct_subject_of = root }": False,
                 "decol_support_ai_overlord_would_break = { SUBJECT = scope:target_country }": False}
        for kind in self.ATTITUDES:
            facts[f"has_attitude = {{ who = scope:actor attitude = {kind} }}"] = kind == attitude
        score = _value(_parse(_block(AI, "accept_score")), env, facts)
        breaks = _trigger(_parse(_block(AI, "will_break")), env, facts)
        return score, breaks

    def _overlord(self, would_break):
        facts = {"is_direct_subject_of = scope:actor": False,
                 "is_direct_subject_of = scope:target_country": False,
                 "scope:target_country = { is_direct_subject_of = root }": True,
                 "decol_support_ai_overlord_would_break = { SUBJECT = scope:actor }": would_break,
                 "decol_support_ai_overlord_would_break = { SUBJECT = scope:target_country }": would_break}
        env = {"liberty_desire": 0}
        score = _value(_parse(_block(AI, "accept_score")), env, facts)
        breaks = _trigger(_parse(_block(AI, "will_break")), env, facts)
        return score, breaks

    def test_a_subject_that_wants_out_breaks_even_a_failing_empires_pact(self):
        ld = _num("decol_support_ai_subject_break_ld", {}, {})
        for bar in (5, 20, 50, 95):
            with self.subTest(bar=bar):
                score, breaks = self._subject(ld, bar)
                self.assertTrue(breaks)
                self.assertLessEqual(score, BREAK_THRESHOLD)

    def test_a_content_subject_keeps_it_and_accepts_it(self):
        for ld, bar, attitude in ((10, 15, None), (40, 20, None), (60, 95, "domineering"), (74, 95, None)):
            with self.subTest(liberty_desire=ld, bar=bar, attitude=attitude):
                score, breaks = self._subject(ld, bar, attitude)
                self.assertFalse(breaks, "will_break holds only from the named liberty desire")
        score, _ = self._subject(10, 15)
        self.assertGreater(score, 0, "a failing empire with a loyal subject accepts the offer")

    def test_the_overlord_breaks_only_for_its_reasons(self):
        score, breaks = self._overlord(True)
        self.assertTrue(breaks)
        self.assertLessEqual(score, BREAK_THRESHOLD - 100, "well below the line, not on it")
        score, breaks = self._overlord(False)
        self.assertFalse(breaks)
        self.assertGreater(score, BREAK_THRESHOLD)


class ArithmeticTests(unittest.TestCase):
    def test_the_weekly_cost_of_a_worked_subject(self):
        # Colonies making 52M a year: 10% a year is 5.2M, 100k a week.
        env = {"var:colonial_dev_colonial_gdp": 52_000_000, "gdp": 1_000_000_000}
        cost = _num("decol_support_weekly_cost", env, {"has_variable = colonial_dev_colonial_gdp": True})
        self.assertAlmostEqual(cost, 100_000, places=2)
        # No cache yet: the floor, 1% of the subject's GDP.
        cost = _num("decol_support_weekly_cost", env, {"has_variable = colonial_dev_colonial_gdp": False})
        self.assertAlmostEqual(cost, 1_000_000_000 * 0.01 * 0.10 / 52, places=2)

    def _term(self, rank, months):
        facts = {"overlord ?= { country_rank >= rank_value:great_power }": rank == "great",
                 "overlord ?= { country_rank >= rank_value:major_power }": rank in ("great", "major"),
                 "has_variable = decol_support_months": months is not None}
        env = {"var:decol_support_months": months or 0}
        return _num("decol_support_term_value", env, facts)

    def test_the_subjects_term_by_rank_and_ramp(self):
        self.assertAlmostEqual(self._term("great", 6), 0.5)
        self.assertAlmostEqual(self._term("great", 3), 0.25)
        self.assertAlmostEqual(self._term("major", 6), 0.375)
        self.assertAlmostEqual(self._term("minor", 6), 0.25)
        self.assertAlmostEqual(self._term("great", 9), 0.5, msg="the ramp stops at its end")
        self.assertAlmostEqual(self._term("great", None), 0.0)

    def test_the_overlords_term_per_empire(self):
        given = _num("colonial_stability_term_support_given",
                     {"var:decol_support_given_count": 3}, {"has_variable = decol_support_given_count": True})
        self.assertAlmostEqual(given, -0.6)

    def test_the_infamy_decay_is_capped(self):
        # 25% an empire, at most 75%: below -100% the engine's behaviour is
        # unknown, and vanilla's largest single source is -33% (review of #2371).
        pct = _num("decol_support_infamy_decay_pct", {}, {})
        cap = _num("decol_support_infamy_decay_cap_pct", {}, {})
        self.assertEqual((pct, cap), (25, 75))
        body = _norm(_def(EFFECTS, "decol_support_refresh"))
        self.assertIn("if = { limit = { local_var:decol_support_decay > decol_support_infamy_decay_cap_pct } "
                      "set_local_variable = { name = decol_support_decay value = decol_support_infamy_decay_cap_pct } }",
                      body)
        self.assertLess(body.index("decol_support_infamy_decay_cap_pct"),
                        body.index("name = decol_support_reputation_modifier multiplier"))


class SelfCheckTests(unittest.TestCase):
    def test_once_a_game_with_both_verdicts(self):
        body = _def(EFFECTS, "decol_support_refresh")
        self.assertIn("set_global_variable = te_sc_decol_support_pact", body)
        self.assertIn("TE_SELF_CHECK OK decol_support_pact", body)
        self.assertIn("TE_SELF_CHECK BROKEN decol_support_pact", body)
        self.assertIn("has_variable = decol_support_signed", _def(EFFECTS, "decol_support_refresh"))

    def test_listed_on_the_play_test_list(self):
        self.assertIn("decol_support_pact", _raw("docs", "testing", "colonial-holdings-playtest.md"))


if __name__ == "__main__":
    unittest.main()
