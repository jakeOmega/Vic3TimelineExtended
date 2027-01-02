"""When an AI government repeals one of the mod's amendments: most of it, by clout, must dislike the parent law."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
VALUES = REPO / "common/script_values/te_ai_amendment_repeal_values.txt"
TRIGGERS = REPO / "common/scripted_triggers/te_ai_amendment_repeal_triggers.txt"
# Reasons of their own, none of them a group's view of a law.
OWN_REASON = {"amendment_no_first_strike", "amendment_sanctions_act", "amendment_spoils_system"}
# Where the parent is a poor stand-in for who would undo the act.
NEARER_LAW = {"amendment_cb_inflation_targeting": "law_central_bank_independence",
              "amendment_cb_dual_mandate": "law_central_bank_independence",
              "amendment_cooperative_preference": "law_cooperative_ownership"}
CALL = re.compile(r"te_ai_government_is_against = \{ LAW = (\w+) \}")


def read(path: Path) -> str:
    return re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))


def amendments():
    for path in sorted((REPO / "common/amendments").glob("*.txt")):
        for name, body in re.findall(r"^(?:\w+:)?(amendment_\w+) = \{(.*?)^\}", read(path), re.M | re.S):
            parent = re.search(r"^\tparent = (\w+)", body, re.M)
            revoke = re.search(r"^\tai_will_revoke = \{(?:\n(.*?)^\t| ([^\n]*?) )\}$", body, re.M | re.S)
            yield name, parent and parent[1], " ".join((revoke[1] or revoke[2]).split()) if revoke else ""


class TestRepealRule(unittest.TestCase):
    def test_a_group_in_government_is_never_enough_by_itself(self):
        for name, _, revoke in amendments():
            with self.subTest(name):
                self.assertNotIn("any_interest_group", revoke)

    def test_the_rule_reads_the_parent_law(self):
        ruled = 0
        for name, parent, revoke in amendments():
            if revoke in ("", "always = no") or name in OWN_REASON:
                continue
            with self.subTest(name):
                self.assertEqual(revoke, f"te_ai_government_is_against = {{ LAW = {NEARER_LAW.get(name, parent)} }}")
            ruled += 1
        self.assertGreaterEqual(ruled, 36)

    def test_each_law_asked_about_has_its_value_and_no_other_does(self):
        asked = {law for path in [*(REPO / "common/amendments").glob("*.txt"), *(REPO / "events").glob("*.txt")]
                 for law in CALL.findall(read(path))}
        values = {}
        for law, body in re.findall(r"^te_ai_gov_against_(\w+) = \{(.*?)^\}", read(VALUES), re.M | re.S):
            self.assertNotIn(law, values)
            values[law] = " ".join(body.split())
        self.assertEqual(set(values), asked)
        for law, body in values.items():
            with self.subTest(law):
                self.assertEqual(body, "value = 0 every_interest_group = { limit = { is_in_government = yes law_stance = "
                                       f"{{ law = law_type:{law} value < neutral }} }} add = ig_clout }}")

    def test_most_of_the_government(self):
        self.assertIn("te_ai_gov_against_$LAW$ > te_ai_gov_half_clout", read(TRIGGERS))
        self.assertRegex(read(VALUES), r"te_ai_gov_half_clout = \{\s*value = te_mon_union_government_clout\s*multiply = 0.5\s*\}")


class TestNoCircles(unittest.TestCase):
    """A government mostly against an act doesn't pass it when asked, or it would repeal it again in five years."""

    ACTS = {"te_schooling_events.1.a": "law_public_schools",
            "te_schooling_events.2.a": "law_compulsory_secondary_education",
            "te_schooling_events.3.a": "law_public_schools"}

    def test_the_options_ask(self):
        text = read(REPO / "events/te_schooling_events.txt")
        for option, law in self.ACTS.items():
            with self.subTest(option):
                chance = text.split(f"name = {option}\n")[1].split("ai_chance = {")[1].split("\n\t\t}\n")[0]
                last = " ".join(chance.split("modifier = {")[-1].split())
                self.assertIn(f"te_ai_government_is_against = {{ LAW = {law} }}", last)
                self.assertTrue(last.endswith("factor = 0 }"), last)


if __name__ == "__main__":
    unittest.main()
