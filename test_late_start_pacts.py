"""The 1946 companion's pacts of 1947 to 1955 (companions/late_start_1946/docs/pacts_method.md)."""

import re
import unittest
from pathlib import Path

MOD = Path(__file__).resolve().parent / "companions" / "late_start_1946"
PARTS = {
    "events": "events",
    "pulse": "common/on_actions",
    "effects": "common/scripted_effects",
    "triggers": "common/scripted_triggers",
    "modifiers": "common/static_modifiers",
}


def script(path: Path) -> str:
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def names(text: str) -> set[str]:
    """What a file defines at its top level."""
    return set(re.findall(r"^([\w.]+) = \{", text, re.M))


def entry(text: str, name: str) -> str:
    return re.search(rf"^{re.escape(name)} = \{{(.*?)^\}}", text, re.M | re.S)[1]


class PactsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = {part: "\n".join(script(p) for p in sorted((MOD / folder).glob("*te_pact46_*.txt"))) for part, folder in PARTS.items()}
        cls.all = "\n".join(cls.text.values())
        loc = (MOD / "localization/english/te_pact46_l_english.yml").read_text(encoding="utf-8-sig")
        cls.loc = dict(re.findall(r'^ ([\w.]+):0 "(.*)"(?: #.*)?$', loc, re.M))
        cls.events = {name: entry(cls.text["events"], name) for name in re.findall(r"^(te_pact46\.\d+) = \{", cls.text["events"], re.M)}
        cls.shown = {name: body for name, body in cls.events.items() if "hidden = yes" not in body}

    def test_every_event_is_sent(self):
        self.assertEqual(set(self.events), set(re.findall(r"\bid = (te_pact46\.\d+)", self.all)))

    def test_brussels_follows_a_dunkirk_against_anyone(self):
        """That Dunkirk is a real pact, so the test for being bound already must not shut France out of Brussels."""
        for name in ("te_pact46.20", "te_pact46.22", "te_pact46.24"):
            self.assertIn("te_pact46_france_and_britain_get_on = yes", self.events[name])
            self.assertNotIn("te_pact46_france_and_britain_can_sign", self.events[name])
        self.assertNotIn("is_bound_to", entry(self.text["triggers"], "te_pact46_france_and_britain_get_on"))

    def test_nato_takes_over_the_promise_still_due(self):
        self.assertIn("remove_variable = te_pact46_promise_due", entry(self.text["effects"], "te_pact46_hand_over"))

    def test_every_event_has_a_default_and_three_open_options(self):
        for name, body in self.shown.items():
            options = re.findall(r"^\toption = \{(.*?)^\t\}", body, re.M | re.S)
            self.assertEqual([True, False, False], ["default_option = yes" in o for o in options], name)
            self.assertFalse(any("\n\t\ttrigger = {" in o for o in options), name)

    def test_history_is_likelier_than_not_and_never_sure(self):
        for name, body in self.shown.items():
            weights = [int(n) for n in re.findall(r"ai_chance = \{\s*base = (\d+)", body)]
            self.assertEqual(3, len(weights), name)
            self.assertGreaterEqual(min(weights), 1, name)
            self.assertTrue(0.5 <= weights[0] / sum(weights) <= 0.92, name)

    def test_every_text_exists_and_is_used(self):
        used = set(re.findall(r"\b(?:title|desc|flavor|name|text|custom_tooltip) = (te_pact46[\w.]+)", re.sub(r"variable = \{\s*name = \w+", "", self.all)))
        for modifier in names(self.text["modifiers"]):
            used |= {modifier, f"{modifier}_desc"}
        used |= set(re.findall(r"NAME = (te_pact46_treaty_\w+)", self.all))
        self.assertEqual(used, set(self.loc))

    def test_everything_called_is_defined(self):
        where = {part: "\n".join(script(p) for p in (MOD / PARTS[part]).glob("te_*.txt")) for part in ("effects", "triggers")}
        defined = names(where["effects"]) | names(where["triggers"])
        calls = set(re.findall(r"\b(te_(?:pact46|ecw|ls|late_start|asia46)_\w+) = (?:yes|no|\{ [A-Z]+ =)", self.all))
        self.assertEqual(set(), calls - defined)
        self.assertEqual(set(), {name for name in names(self.text["effects"]) | names(self.text["triggers"])
                                 if len(re.findall(rf"\b{name}\b", self.all)) < 2})
        given = set(re.findall(r"add_modifier = \{ name = (te_pact46_\w+)|(?:BLESSING|NAME) = (te_pact46_(?!treaty)\w+)", self.all))
        self.assertEqual(names(self.text["modifiers"]), {a or b for a, b in given})

    def test_every_variable_tested_is_set(self):
        tested = set(re.findall(r"has_(?:global_)?variable = (te_pact46_\w+)", self.all)) | set(re.findall(r"var:(te_pact46_\w+)", self.all))
        written = set(re.findall(r"set_(?:global_)?variable = (?:\{ name = )?(te_pact46_\w+)", self.all))
        self.assertEqual(set(), tested - written)

    def test_an_event_cancels_on_what_its_sender_tested(self):
        """The pulse tests an event's own trigger, so nothing is queued that would cancel at once."""
        sends = re.findall(r"limit = \{(.*?)\n\t\t\t\}\s+set_global_variable = te_pact46_sent_(\d+)", self.text["pulse"], re.S)
        self.assertEqual(8, len(sends))
        for gate, number in sends:
            own = re.search(r"\n\ttrigger = \{(.*?)\n\t\}", self.events[f"te_pact46.{number}"], re.S)[1]
            for line in (part.strip() for part in own.splitlines()):
                if line and not line.startswith(("c:", "is_subject")):
                    self.assertIn(line, gate, number)

    def test_no_great_power_is_called_into_a_war_it_did_not_choose(self):
        """Only Brussels (small countries at Europe's core), the wider Dunkirk that the AI rarely picks, and the Balkans' own
        pact bind anybody. Rio, ANZUS, Ankara and Dunkirk ask, and the likeliest answer is weapons."""
        effects = self.text["effects"]
        binding = {name for name in names(effects) if re.search(r"article = defensive_pact \}|te_late_start_give_guarantee", entry(effects, name))}
        self.assertEqual({"te_pact46_sign_dunkirk", "te_pact46_sign_bled", "te_pact46_keep_promise"}, binding)
        self.assertNotIn("USA", entry(effects, "te_pact46_keep_promise"))
        weights = [int(n) for n in re.findall(r"ai_chance = \{\s*base = (\d+)", self.events["te_pact46.50"])]
        self.assertGreater(weights[0], 2 * weights[1])
        promises = entry(effects, "te_pact46_keep_promises")
        self.assertRegex(promises, r"c:DEI \?= \{ is_subject_of = c:NET \}\s+\}\s+\}\s+te_pact46_keep_promise = \{ TAG = NET \}")

    def test_a_revolt_calls_nobody(self):
        attack = entry(self.text["triggers"], "te_pact46_is_an_attack")
        self.assertIn("is_revolutionary = no", attack)
        self.assertIn("is_secessionist = no", attack)
        self.assertIn("is_subject_of = scope:te_pact46_checked", attack)


if __name__ == "__main__":
    unittest.main()
