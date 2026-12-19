"""The AI's withdrawal from costly recurring treaty articles (Treaties 2, 2026-12-18).

Once a year an AI country leaves at most one treaty whose aid, swap or lender lines no longer earn their keep
(events/te_treaty_ai_events.txt). These tests hold the pieces together: every costly line is a directed article
whose source pays its upkeep, has a branch in te_tw_line_need_met naming the reason it was signed, and the yearly
pulse reaches the event. docs/systems/mod_systems/treaties.md § "AI Withdrawal From Costly Lines".

    python3 test_treaty_ai_withdrawal.py
"""
import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
TRIGGERS = ROOT / "common" / "scripted_triggers" / "te_treaty_ai_withdrawal_triggers.txt"
VALUES = ROOT / "common" / "script_values" / "te_treaty_ai_withdrawal_values.txt"
EVENTS = ROOT / "events" / "te_treaty_ai_events.txt"
ON_ACTIONS = ROOT / "common" / "on_actions" / "te_treaty_ai_on_actions.txt"

TW_COSTLY_LINES = {
    "development_assistance", "education_aid", "healthcare_aid", "security_aid", "science_aid", "science_aid_2",
    "crisis_resolution", "nuclear_program_aid", "swap_line", "lender_of_last_resort",
}
MONEY_LINES = {"swap_line", "lender_of_last_resort"}


def unwrap(value):
    while isinstance(value, tuple) and len(value) == 2 and value[0] in ("=", "?="):
        value = value[1]
    return value


def articles():
    out = {}
    for path in sorted((ROOT / "common" / "treaty_articles").glob("*.txt")):
        parser = ParadoxFileParser()
        parser.parse_file(str(path), apply_directives=False)
        for name, body in parser.data.items():
            body = unwrap(body)
            if isinstance(body, dict):
                out[name] = body
    return out


def block(text, name):
    start = re.search(rf"^{name} = \{{", text, re.M)
    assert start, name
    depth, i = 0, start.end() - 1
    for j in range(i, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
    raise AssertionError(name)


def has_types(text):
    return set(re.findall(r"has_type = (\w+)", text))


class CostlyLinesTest(unittest.TestCase):
    def setUp(self):
        self.text = TRIGGERS.read_text(encoding="utf-8-sig")
        self.articles = articles()

    def test_list_matches(self):
        self.assertEqual(has_types(block(self.text, "te_tw_is_costly_line")), TW_COSTLY_LINES)
        self.assertEqual(has_types(block(self.text, "te_tw_is_money_line")), MONEY_LINES)

    def test_each_line_is_directed_and_paid_by_its_source(self):
        for name in sorted(TW_COSTLY_LINES):
            with self.subTest(article=name):
                self.assertIn(name, self.articles)
                body = self.articles[name]
                self.assertEqual(unwrap(body.get("kind")), "directed")
                self.assertEqual(unwrap(body.get("maintenance_paid_by")), "source_country")

    def test_each_line_has_a_reason(self):
        need = block(self.text, "te_tw_line_need_met")
        named = has_types(need)
        # The two money lines share one branch through te_tw_is_money_line.
        if "te_tw_is_money_line = yes" in need:
            named |= MONEY_LINES
        self.assertEqual(named, TW_COSTLY_LINES)

    def test_alliances_are_never_left(self):
        rule = block(self.text, "te_tw_treaty_withdrawable")
        self.assertIn("remaining_binding_period <= 0", rule)
        self.assertIn("is_enforced = no", rule)
        self.assertTrue({"alliance", "defensive_pact"} <= has_types(rule))


class WiringTest(unittest.TestCase):
    def test_pulse_reaches_event(self):
        on_actions = ON_ACTIONS.read_text(encoding="utf-8-sig")
        self.assertIn("on_yearly_pulse_country", on_actions)
        self.assertIn("te_treaty_ai.1", on_actions)
        events = EVENTS.read_text(encoding="utf-8-sig")
        self.assertIn("te_treaty_ai.1 = {", events)
        self.assertIn("is_ai = yes", block(events, r"te_treaty_ai\.1"))
        self.assertIn("max = 1", block(events, r"te_treaty_ai\.1"))

    def test_player_is_warned_before_withdrawal(self):
        triggers = TRIGGERS.read_text(encoding="utf-8-sig")
        self.assertIn("te_tw_recipient_was_warned = yes", block(triggers, "te_tw_treaty_withdrawable"))
        events = EVENTS.read_text(encoding="utf-8-sig")
        first = block(events, r"te_treaty_ai\.1")
        self.assertIn("add_to_variable_list = { name = te_tw_warned", first)
        self.assertIn("id = te_treaty_ai.3", first)
        renew = block(events, r"te_treaty_ai\.3")
        self.assertIn("remove_list_variable = { name = te_tw_warned target = root }", renew)

    def test_warning_below_threshold(self):
        values = VALUES.read_text(encoding="utf-8-sig")
        warn = int(re.search(r"(?m)^te_tw_warn_threshold = (\d+)", values).group(1))
        withdraw = int(re.search(r"(?m)^te_tw_withdraw_threshold = (\d+)", values).group(1))
        self.assertLess(warn, withdraw)

    def test_values_defined(self):
        values = VALUES.read_text(encoding="utf-8-sig")
        for name in ("te_tw_withdraw_threshold", "te_tw_withdraw_score", "te_tw_partner_score",
                     "te_tw_paid_lines_to_sc_partner"):
            self.assertRegex(values, rf"(?m)^{name} = ")


if __name__ == "__main__":
    unittest.main()
