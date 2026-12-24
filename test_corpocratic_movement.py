"""The Corpocratic Movement (2026-12-24): a movement for Neocameralism and Proprietary Citizenship that a corpocratic
cultural power makes likely. docs/systems/mod_systems/cultural_hegemony.md § The Corpocratic Movement has the design.

It is the Technocratic Movement's twin (test_technocratic_movement.py works its formula through), so these tests hold
what differs: the ideology, the two demands, the one switch that also turns the model off, and that every script value
and trigger is the twin's with the Corpocratic model's share and code in place of the Technocratic one's.
"""
import re
import unittest

from test_technocratic_movement import (ALLOWLIST, CH_DOC, CH_EFFECTS, GUIDE, IDEOLOGIES, MOVEMENTS, ROOT, TRIGGERS,
                                        VALUES, entries, field, flat, loc_keys, shape, top)

CC_VALUES = ROOT / "common/script_values/te_corpocratic_movement_values.txt"
CC_TRIGGERS = ROOT / "common/scripted_triggers/te_corpocratic_movement_triggers.txt"
SWITCH = ROOT / "common/scripted_triggers/cultural_hegemony_triggers.txt"


def as_twin(node):
    """A block of the Technocratic Movement's, renamed to what the Corpocratic Movement's should be."""
    return (str(shape(node)).replace("te_tcm_", "te_ccm_").replace("technocratic", "corpocratic")
            .replace("'global_var:ch_rank_1_ideology', '?=', '13'", "'global_var:ch_rank_1_ideology', '?=', '16'"))


class IdeologyTests(unittest.TestCase):
    def test_it_wants_two_laws_and_approves_of_no_other(self):
        ideology = top(IDEOLOGIES, "ideology_corpocratic_movement")
        wanted = set()
        for group in ("lawgroup_governance_principles", "lawgroup_citizenship"):
            for law, _, stance in entries(field(ideology, group)):
                if stance in ("approve", "strongly_approve"):
                    wanted.add((law, stance))
        self.assertEqual(wanted, {("law_neocameralism", "strongly_approve"),
                                  ("law_proprietary_citizenship", "strongly_approve")})
        self.assertEqual({k for k, _, _ in entries(ideology)},
                         {"icon", "lawgroup_governance_principles", "lawgroup_citizenship"})

    def test_a_republic_is_no_grievance(self):
        # a republic can be Corpocratic itself (ch_is_corpocratic)
        stances = {k: v for k, _, v in entries(field(top(IDEOLOGIES, "ideology_corpocratic_movement"),
                                                     "lawgroup_governance_principles"))}
        self.assertEqual(stances["law_presidential_republic"], "neutral")
        self.assertEqual(stances["law_parliamentary_republic"], "neutral")


class MovementTests(unittest.TestCase):
    def setUp(self):
        self.block = top(MOVEMENTS, "movement_corpocratic")

    def test_the_models_switch_takes_the_movement_away(self):
        self.assertIsNotNone(top(SWITCH, "te_corpocratic_model_on"))
        self.assertEqual(field(field(self.block, "creation_trigger"), "te_corpocratic_model_on"), "yes")
        disband = field(field(self.block, "disband_trigger"), "OR")
        self.assertEqual(shape(disband), (("te_ccm_demand_met", "=", "yes"), ("te_corpocratic_model_on", "=", "no")))

    def test_forms_with_corporate_charters_until_both_laws_are_in_force(self):
        creation = field(self.block, "creation_trigger")
        self.assertEqual(field(creation, "has_technology_researched"), "corporate_charters")
        self.assertEqual(field(field(creation, "NOT"), "te_ccm_demand_met"), "yes")
        self.assertEqual(shape(top(CC_TRIGGERS, "te_ccm_demand_met")), (
            ("has_law_or_variant", "=", "law_type:law_neocameralism"),
            ("has_law_or_variant", "=", "law_type:law_proprietary_citizenship")))

    def test_its_leaders_are_corporate(self):
        self.assertEqual(field(self.block, "ideology"), "ideology_corpocratic_movement")
        self.assertIn("ideology_corporate", str(field(self.block, "character_ideologies")))
        self.assertIsNotNone(top(IDEOLOGIES, "ideology_corporate"))

    def test_nothing_of_the_twins_is_left(self):
        text = flat(self.block)
        self.assertNotIn("te_tcm_", text)
        self.assertNotIn("echnocratic", text)
        self.assertNotIn("is_ai", text)
        self.assertEqual(field(field(field(self.block, "secession"), "possible"), "always"), "no")

    def test_post_defeat_damping_at_movement_scope(self):
        factors = list(entries(field(self.block, "additional_radicalism_factors")))
        self.assertEqual(factors[-1], ("add", "=", "movement_radicalism_suppressed_after_civil_war"))


class TwinTests(unittest.TestCase):
    def test_the_script_values_are_the_twins(self):
        for name in ("base_weight", "min_share", "max_share", "weight_per_share_point", "weight_per_benchmark",
                     "tech_step", "pop_floor", "pop_per_share_point"):
            with self.subTest(value=name):
                self.assertEqual(top(CC_VALUES, f"te_ccm_{name}"), top(VALUES, f"te_tcm_{name}"))
        for name in ("creation_weight", "pop_example_mult"):
            with self.subTest(value=name):
                self.assertEqual(str(shape(top(CC_VALUES, f"te_ccm_{name}"))), as_twin(top(VALUES, f"te_tcm_{name}")))
        tech = flat(top(CC_VALUES, "te_ccm_tech_mult"))
        for t in ("corporate_management", "modern_financial_instruments", "marketing_research"):
            self.assertIn(t, tech)

    def test_the_counting_triggers_read_the_corpocratic_model(self):
        for name in ("model_counts", "leader_pull_counts"):
            with self.subTest(trigger=name):
                self.assertEqual(str(shape(top(CC_TRIGGERS, f"te_ccm_{name}"))),
                                 as_twin(top(TRIGGERS, f"te_tcm_{name}")))


class HegemonyTests(unittest.TestCase):
    def test_the_corpocratic_model_pushes_on_it_first(self):
        text = CH_EFFECTS.read_text(encoding="utf-8-sig")
        body = re.search(r"scope:cultural_hegemon = \{ var:ch_model = 16 \} \}\s*"
                         r"ch_apply_primary_or_fallback_movement_pressure = \{(.*?)\}", text, re.S).group(1)
        self.assertIn("PRIMARY = movement_corpocratic", body)
        self.assertEqual(body.count("= movement_anti_communist"), 2)


class TextAndDocsTests(unittest.TestCase):
    def test_loc_keys(self):
        keys = loc_keys()
        for key in ("movement_corpocratic", "movement_corpocratic_name", "movement_corpocratic_short",
                    "ideology_corpocratic_movement", "ideology_corpocratic_movement_desc",
                    "TE_CORPOCRATIC_MODEL_ABROAD", "TE_LAW_COMMAND_ECONOMY",
                    "state_pop_support_movement_corpocratic_mult"):
            with self.subTest(key=key):
                self.assertTrue(keys.get(key))

    def test_the_shared_icon_is_allowed(self):
        self.assertIn("  - ideology_corpocratic_movement\n", ALLOWLIST.read_text(encoding="utf-8"))

    def test_the_docs_describe_it(self):
        self.assertIn("## The Corpocratic Movement", CH_DOC.read_text(encoding="utf-8"))
        self.assertIn("| Corpocratic Movement |", GUIDE.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
