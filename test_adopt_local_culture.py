"""te_rules_only_other_peoples_land (common/scripted_triggers/homeland_triggers.txt)
decides which countries may swap their primary cultures for their capital's:
the adopt_local_culture decision, which the AI takes as soon as it can, and
decolonization_events.4. Israel, Comoros and Nauru lost their own cultures to
the decision in January 2026, and an Israel founded in the 1946 start, where
Jews are 31% of Palestine, would have too."""

import json
import re
import unittest
from pathlib import Path

from test_nuclear_deterrence import block, read, strip_comments

ROOT = Path(__file__).resolve().parent
TRIGGER = "te_rules_only_other_peoples_land"


def flat(text):
    return " ".join(text.split())


class TestAdoptLocalCulture(unittest.TestCase):
    def setUp(self):
        text = strip_comments(read(ROOT / "common/scripted_triggers/homeland_triggers.txt"))
        self.trigger = flat(block(text, TRIGGER))

    def test_trigger_asks_land_people_and_homeland(self):
        self.assertEqual(
            self.trigger.strip("{} "),
            "is_country_alive = yes "
            "NOT = { any_scope_state = { is_homeland_of_country_cultures = ROOT } } "
            "primary_cultures_percent_country = { target_country = ROOT value < 0.5 } "
            "any_scope_homeland_state = { exists = owner",
        )

    def test_every_swap_for_the_capitals_cultures_asks_it(self):
        decisions = strip_comments(read(ROOT / "common/decisions/extra_decisions.txt"))
        decision = block(decisions, "adopt_local_culture")
        self.assertIn(f"{TRIGGER} = yes", block(decision, "is_shown"))
        events = strip_comments(read(ROOT / "events/decolonization_events.txt"))
        event = block(events, "decolonization_events.4")
        self.assertIn(f"{TRIGGER} = yes", block(event, "trigger"))
        pool = strip_comments(read(ROOT / "common/on_actions/extra_on_actions.txt"))
        entry = pool[: pool.index("id = decolonization_events.4 ")].rsplit("trigger = {", 1)[1]
        self.assertIn(f"{TRIGGER} = yes", entry)

    def test_israels_cultures_have_no_homeland_in_any_start(self):
        """If a start gives them one outside Israel's land, the trigger no
        longer protects an Israel under half Jewish."""
        starts = {"1836": set()}
        states = json.loads(read(ROOT / "vanilla_parsed/history/states.json"))
        for file in states.values():
            for state in file.values():
                starts["1836"].update(state.get("homelands", []))
        for name in ("late_start_1946", "modern_start_2026"):
            starts[name] = set()
            for path in (ROOT / "companions" / name / "common/history/states").glob("*.txt"):
                starts[name].update(re.findall(r"add_homeland = cu:(\w+)", read(path)))
        for name, homelands in starts.items():
            with self.subTest(start=name):
                self.assertIn("british", homelands)
                self.assertFalse(homelands & {"ashkenazi", "sephardic"})


if __name__ == "__main__":
    unittest.main()
