"""The switches a companion mod with another start date sets (te_start_date_triggers.txt) change nothing in this mod's own
start, and can_form_power_bloc holds the AI alone to its one.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def block(path, name):
    text = re.sub(r"#.*", "", (ROOT / path).read_text(encoding="utf-8-sig"))
    match = re.search(rf"^{name} = \{{\n(.*?)^\}}", text, re.S | re.M)
    assert match, name
    return " ".join(match[1].split())


class PowerBlocFounding(unittest.TestCase):
    def test_the_ai_may_found_blocs_from_the_start(self):
        body = block("common/scripted_triggers/te_start_date_triggers.txt", "te_ai_may_found_power_blocs")
        self.assertEqual(body, "always = yes")

    def test_the_rule_asks_the_switch_of_the_ai_alone(self):
        body = block("common/scripted_rules/00_scripted_rules.txt", "can_form_power_bloc")
        self.assertEqual(body, "country_can_form_power_bloc = yes "
                               "trigger_if = { limit = { is_ai = yes } te_ai_may_found_power_blocs = yes }")


class NationalUnions(unittest.TestCase):
    """The AI takes in a whole country of its own nation only where a start lets it; a player always may."""

    def test_the_ai_may_from_the_start(self):
        self.assertEqual(block("common/scripted_triggers/te_start_date_triggers.txt", "te_ai_may_found_unions"), "always = yes")

    def test_each_road_asks(self):
        self.assertIn("will_propose = { te_ai_may_found_unions = yes voluntary_union_eligible = yes",
                      block("common/diplomatic_actions/extra_diplo_actions.txt", "voluntary_union"))
        self.assertIn("OR = { is_ai = no te_ai_may_found_unions = yes }",
                      block("common/war_goal_types/te_reunify_country.txt", "te_reunify_country"))
        self.assertIn(" possible = { is_subject = no te_ai_may_found_unions = yes ",
                      block("common/ai_strategies/other.txt", "ai_strategy_irredentist"))


class BombPrograms(unittest.TestCase):
    """The AI threatens a rival's program for the bomb, or demands its end, only where a start lets it."""

    def test_the_ai_may_from_the_start(self):
        self.assertEqual(block("common/scripted_triggers/te_start_date_triggers.txt", "te_ai_may_threaten_programs"), "always = yes")

    def test_the_crisis_and_both_demands_ask(self):
        self.assertIn("AND = { te_ai_may_threaten_programs = yes nd_dispute_proliferation_by = { TARGET = $TARGET$ }",
                      block("common/scripted_triggers/nuclear_deterrence_triggers.txt", "nd_ai_would_warn"))
        for name in ("nuclear_program_pause_ai_demand_weight", "nuclear_disarmament_ai_demand_weight"):
            body = block("common/script_values/extra_script_values.txt", name)
            held = body.index("limit = { te_ai_may_threaten_programs = no } value = 0 }")
            self.assertLess(held, body.index("nuclear_program_has_programme"), name)


class SocietyEvents(unittest.TestCase):
    EVENTS = (1, 2, 3, 4, 5, 9, 10)

    def test_the_changes_are_news_in_this_mods_own_start(self):
        body = block("common/scripted_triggers/te_start_date_triggers.txt", "te_society_changes_are_news")
        self.assertEqual(body, "always = yes")

    def test_each_event_and_its_pool_entry_ask(self):
        pool = block("common/on_actions/extra_on_actions.txt", "society_technology_events_on_action")
        for number in self.EVENTS:
            name = f"society_technology_events.{number}"
            with self.subTest(event=name):
                event = block("events/society_technology_events.txt", re.escape(name))
                self.assertIn(" trigger = { te_society_changes_are_news = yes ", event)
                entry = pool[:pool.index(f"trigger_event = {{ id = {name} }}")].rsplit(" 5 = {", 1)[1]
                self.assertIn("te_society_changes_are_news = yes", entry)


if __name__ == "__main__":
    unittest.main()
