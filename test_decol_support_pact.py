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
7. the self-check for the one engine read nobody has seen work.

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

    def test_a_break_bars_a_new_pact_for_a_while(self):
        breaking = _norm(_block(PACT, "manual_break_effect"))
        self.assertIn("name = decol_support_broken days = decol_support_break_cooldown_days", breaking)
        self.assertIn("NOT = { has_variable = decol_support_broken }", _norm(_block(ACTION, "possible")))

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
        for name in ("decol_support_upkeep_modifier", "decol_support_reputation_modifier"):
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


class TeardownTests(unittest.TestCase):
    def test_the_support_counts_only_with_the_rule_the_entry_the_overlord_and_peace(self):
        body = _norm(_def(TRIGGERS, "decol_support_received"))
        for clause in ("has_game_rule = decolonization_enabled", "is_subject = yes",
                       "has_journal_entry = je_colonial_empire", "decol_support_pact_held = yes",
                       "NOT = { has_war_with = prev }"):
            with self.subTest(clause=clause):
                self.assertIn(clause, body)

    def test_the_refresh_runs_whatever_the_rule(self):
        gate = _norm(_def(TRIGGERS, "decol_support_refresh_due"))
        self.assertNotIn("has_game_rule", gate)
        for clause in ("has_variable = decol_support_given_count",
                       "has_modifier = decol_support_upkeep_modifier",
                       "has_modifier = decol_support_reputation_modifier"):
            with self.subTest(clause=clause):
                self.assertIn(clause, gate)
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

    def test_a_supporting_overlord_holds_on_harder(self):
        forbid = _norm(_block(EVENTS, "decolonization_events.405"))
        self.assertIn("scope:decol_asking_subject = { decol_support_received = yes }", forbid)
        fight = _norm(_block(EVENTS, "decolonization_events.406"))
        self.assertIn("scope:decol_iw_subject = { decol_support_received = yes }", fight)


class SelfCheckTests(unittest.TestCase):
    def test_once_a_game_with_both_verdicts(self):
        body = _def(EFFECTS, "decol_support_selfcheck")
        self.assertIn("set_global_variable = te_sc_decol_support_pact", body)
        self.assertIn("TE_SELF_CHECK OK decol_support_pact", body)
        self.assertIn("TE_SELF_CHECK BROKEN decol_support_pact", body)
        self.assertIn("decol_support_selfcheck = yes", _def(EFFECTS, "decol_support_refresh"))

    def test_listed_on_the_play_test_list(self):
        self.assertIn("decol_support_pact", _raw("docs", "testing", "colonial-holdings-playtest.md"))


if __name__ == "__main__":
    unittest.main()
