"""The AI's counterintelligence floor (#2406).

An AI that could pay held no covert funding at peace unless it was a great power with a rival, so most large
economies never caught an operation against them. `covert_ai_funding_floor` is the lowest level the AI's monthly
rule (je_covert_warfare) leaves a solvent service at: by rank, by what a lesser country has to lose, and a level
more after an exposure on its soil.

The value runs through test_covert_detection_counter's evaluator, with the rank test and the two scripted
triggers stood in for; the triggers and the rule's place in the pulse are held by text.
"""
import re
import unittest

from test_covert_detection_counter import VALUES, Country, Evaluator, code
from test_covert_funding_hold import JE
from test_covert_op_registry import _top_level_block

ROOT = VALUES.parents[2]
TRIGGERS = ROOT / "common/scripted_triggers/covert_warfare_triggers.txt"
RANKS = {"great_power": 6, "major_power": 5, "minor_power": 4}


class FloorEvaluator(Evaluator):
    """Adds what the floor reads beyond variables: the country's rank and the two triggers, each a stand-in."""

    def holds(self, nodes, c):
        rest = []
        for n in nodes:
            if n.key == "country_rank":
                rank = RANKS[n.value.removeprefix("rank_value:")]
                if not self.OPS[n.op](c.values["rank"], rank):
                    return False
            elif n.key in ("covert_ai_has_stakes", "covert_ai_alerted"):
                if c.values[n.key] != (n.value == "yes"):
                    return False
            else:
                rest.append(n)
        return super().holds(rest, c)


def country(rank, stakes=False, alerted=False):
    return Country(values={"rank": RANKS[rank], "covert_ai_has_stakes": stakes, "covert_ai_alerted": alerted})


class FloorTests(unittest.TestCase):
    def setUp(self):
        self.ev = FloorEvaluator()

    def floor(self, *a, **k):
        return self.ev.value("covert_ai_funding_floor", country(*a, **k))

    def test_the_floor_by_rank(self):
        self.assertEqual(self.floor("great_power"), 3)
        self.assertEqual(self.floor("major_power"), 2)
        self.assertEqual(self.floor("minor_power"), 0)

    def test_a_lesser_country_with_something_to_lose(self):
        self.assertEqual(self.floor("minor_power", stakes=True), 2)
        # Rank already covers it above.
        self.assertEqual(self.floor("major_power", stakes=True), 2)
        self.assertEqual(self.floor("great_power", stakes=True), 3)

    def test_an_exposure_raises_it_a_level(self):
        self.assertEqual(self.floor("great_power", alerted=True), 4)
        self.assertEqual(self.floor("major_power", alerted=True), 3)
        self.assertEqual(self.floor("minor_power", stakes=True, alerted=True), 3)
        # Level 1 adds no counter: an alerted country with nothing else goes to the first level that does.
        self.assertEqual(self.floor("minor_power", alerted=True), 2)

    def test_never_deep_state(self):
        ev = FloorEvaluator(overrides={"iw_ai_funding_alert_raise": 3})
        self.assertEqual(ev.value("covert_ai_funding_floor", country("great_power", alerted=True)), 4)
        self.assertLess(self.ev.value("iw_ai_funding_floor_max", country("great_power")),
                        self.ev.value("iw_funding_level_max", country("great_power")))

    def test_each_part_turns_off_at_zero(self):
        off = {"iw_ai_funding_floor_great_power": 0, "iw_ai_funding_floor_major_power": 0,
               "iw_ai_funding_floor_stakes": 0, "iw_ai_funding_alert_raise": 0, "iw_ai_funding_alert_floor": 0}
        ev = FloorEvaluator(overrides=off)
        for rank in RANKS:
            self.assertEqual(ev.value("covert_ai_funding_floor", country(rank, stakes=True, alerted=True)), 0)


class RuleTests(unittest.TestCase):
    """Where the floor sits in the AI's monthly branch."""

    def setUp(self):
        self.pulse = code(JE)

    def test_the_floor_is_inside_the_staged_branch(self):
        stage = self.pulse.index("covert_funding_stage_raise = yes")
        floor = self.pulse.index("set_variable = { name = iw_funding_level value = covert_ai_funding_floor }")
        cap = self.pulse.index("set_variable = { name = iw_funding_level value = covert_agency_funding_cap }")
        record = self.pulse.index("covert_funding_record_if_raised = yes")
        # Staged before, capped by the early unlock and recorded after: a raise to the floor is held like any.
        self.assertLess(stage, floor)
        self.assertLess(floor, cap)
        self.assertLess(cap, record)
        # After every branch that picks a level, so it only ever raises.
        last_branch = self.pulse.rindex("set_variable = { name = iw_funding_level value = 0 }", 0, floor)
        self.assertGreater(last_branch, stage)
        self.assertEqual(len(re.findall(r"value = covert_ai_funding_floor\b", self.pulse)), 1)

    def test_the_floor_only_raises_and_spares_a_country_in_trouble(self):
        floor = self.pulse.index("set_variable = { name = iw_funding_level value = covert_ai_funding_floor }")
        start = self.pulse.rindex("\t\t\t\tif = {", 0, floor)
        limit = self.pulse[start:floor]
        self.assertIn("var:iw_funding_level < covert_ai_funding_floor", limit)
        nor = limit[limit.index("NOR = {"):]
        for term in ("in_default = yes", "has_modifier = declared_bankruptcy", "taking_loans = yes",
                     "weeks_until_bankruptcy < iw_ai_funding_bankruptcy_weeks"):
            self.assertIn(term, nor)

    def test_the_rule_is_the_ais_alone(self):
        # The detection formula reads funding the same for every country; only who sets the level differs.
        values = code(VALUES)
        self.assertEqual(len(re.findall(r"\bcovert_ai_funding_floor\b", values)), 1)
        self.assertNotIn("is_player", _top_level_block(values + "\n", "covert_ai_funding_floor = {"))

    def test_a_raise_asks_for_its_bureaucracy(self):
        """What the country pays for is last month's level (or a held raise), never the level just wanted:
        counting that one, the cap let every raise through and cut it a month later."""
        values = code(VALUES) + "\n"
        staffed = _top_level_block(values, "covert_ai_funding_staffed = {")
        self.assertIn("add = covert_ai_funding_paid_level", staffed)
        self.assertNotIn("covert_funding_charged_level", staffed)
        ev = Evaluator()
        now = {"iw_funding_level_before": 1, "iw_funding_level": 3}
        self.assertEqual(ev.value("covert_ai_funding_paid_level", Country(variables=now)), 1)
        self.assertEqual(ev.value("covert_ai_funding_paid_level", Country(variables={"iw_funding_level": 2})), 2)
        self.assertEqual(ev.value("covert_ai_funding_paid_level", Country()), 0)
        # Read while the staged level is still set, and logged before the cut overwrites what was wanted.
        cut = self.pulse.index("set_variable = { name = iw_funding_level value = covert_ai_funding_staffed }")
        self.assertLess(self.pulse.index("TE_COVERT_FUNDING short_of_bureaucracy"), cut)
        self.assertLess(cut, self.pulse.index("covert_funding_record_if_raised = yes"))


class TriggerTests(unittest.TestCase):
    def setUp(self):
        self.text = code(TRIGGERS) + "\n"

    def test_stakes_are_what_the_severe_operations_need(self):
        stakes = _top_level_block(self.text, "covert_ai_has_stakes = {")
        self.assertIn("sr_colonies_contested_enabled = yes", stakes)
        self.assertIn("sr_life_has_colony = { MIN = sr_free_colony_minimum }", stakes)
        self.assertIn("nuclear_program_is_proliferating = yes", stakes)
        # The same tests the operations' own `possible` makes of a target.
        actions = code(ROOT / "common/diplomatic_actions/covert_operations.txt")
        self.assertIn("scope:target_country = { sr_life_has_colony = { MIN = sr_free_colony_minimum } }", actions)
        self.assertIn("scope:target_country = { nuclear_program_is_proliferating = yes }", actions)

    def test_alerted_reads_the_exposure_record_and_the_watch_list(self):
        alerted = _top_level_block(self.text, "covert_ai_alerted = {")
        self.assertRegex(alerted, r"has_variable = iw_last_exposed_age\s+var:iw_last_exposed_age < "
                                  r"iw_ai_funding_alert_months")
        self.assertRegex(alerted, r"has_variable_list = iw_known_ops\s+any_in_list = \{\s+variable = iw_known_ops")
        self.assertIn("NOT = { has_tag = iw_known_counterintel_support }", alerted)
        # The record is written by the burn and aged monthly for every country.
        effects = code(ROOT / "common/scripted_effects/covert_warfare_effects.txt")
        self.assertIn("set_variable = { name = iw_last_exposed_age value = 0 }", effects)
        on_actions = code(ROOT / "common/on_actions/covert_warfare_on_actions.txt")
        self.assertIn("change_variable = { name = iw_last_exposed_age add = 1 }", on_actions)


if __name__ == "__main__":
    unittest.main()
