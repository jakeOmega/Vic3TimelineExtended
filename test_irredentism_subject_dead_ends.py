"""Irredentism's subject dead ends (#2358).

Three faults, each engine-silent:

* An Opportunity for Union (irredentism.3) could pick another country's subject, or a country
  of the proposer's rank or above. The Voluntary Union action refuses both
  (voluntary_union_eligible), so the offer, and the target's "we are open to it", led nowhere.
  The pick now reads irr_union_offer_target, the lasting half of that gate, which the gate
  itself calls, so the two can't drift.
* The Diaspora Calls (irredentism.1) left out the fellow-subject test every other irredentist
  path makes (is_irredentist_candidate_for), so two subjects of one overlord could demand
  states of each other. Both now read irr_target_fellow_subject.
* A demand on the demander's own subject: the subject's refusal (irredentism.2.a) promised a
  return-state play, and vanilla opens none between an overlord and its subject. The refusal
  now raises the subject's liberty desire and goes back to the overlord (irredentism.17),
  which compels the cession, as vanilla's Take State does, or lets the refusal stand.

System doc: docs/systems/mod_systems/irredentism.md; in-game checks:
docs/testing/irredentism-playtest.md.
"""
import unittest

from test_irredentism_overlord_say import (EVENTS, KEYS, TRIGGERS, ai_modifiers, block, inner,
                                           option, read, squeeze, strip_comments, weight)

VALUES = strip_comments(read("common/script_values/irredentism_values.txt"))
MESSAGES = strip_comments(read("common/messages/extra_messages.txt"))


def picks(event_id):
    """The squeezed candidate test of an event's trigger and of its immediate's pick."""
    event = block(EVENTS, event_id)
    return (squeeze(inner(inner(event, "trigger = {"), "any_country = {")),
            squeeze(inner(inner(inner(event, "immediate = {"), "random_country = {"), "limit = {")))


class AUnionIsOfferedOnlyWhereItCanBeTaken(unittest.TestCase):
    def test_the_gate_wants_an_independent_or_own_subject_of_lower_rank(self):
        gate = squeeze(block(TRIGGERS, "irr_union_offer_target"))
        self.assertIn("OR = { is_subject = no is_subject_of = ROOT }", gate)
        self.assertIn("country_rank < ROOT.country_rank", gate)

    def test_the_actions_gate_calls_it(self):
        gate = squeeze(block(TRIGGERS, "voluntary_union_eligible"))
        self.assertIn("scope:target_country = { irr_union_offer_target = yes", gate)

    def test_the_event_picks_with_it_in_trigger_and_immediate(self):
        trigger, pick = picks("irredentism.3")
        self.assertEqual(trigger, pick)
        for line in ("irr_union_offer_target = yes", "NOT = { irr_target_fellow_subject = yes }",
                     "NOT = { is_country_type = decentralized }",
                     "ROOT.relations:THIS >= relations_threshold:amicable"):
            self.assertIn(line, trigger)

    def test_the_offer_lapses_for_a_target_that_became_anothers_subject(self):
        trigger = squeeze(inner(block(EVENTS, "irredentism.4"), "trigger = {"))
        self.assertIn("OR = { is_subject = no is_subject_of = scope:irr_unifier }", trigger)


class FellowSubjectsDontPressEachOther(unittest.TestCase):
    def test_the_test_covers_both_directions(self):
        gate = squeeze(block(TRIGGERS, "irr_target_fellow_subject"))
        self.assertIn("AND = { ROOT = { is_subject = yes } is_subject_of = ROOT.overlord }", gate)
        self.assertIn("AND = { is_subject = yes overlord = { ROOT = { is_subject_of = PREV } } }", gate)

    def test_the_candidate_trigger_calls_it(self):
        gate = squeeze(block(TRIGGERS, "is_irredentist_candidate_for"))
        self.assertIn("scope:target_country = { NOT = { irr_target_fellow_subject = yes } }", gate)

    def test_the_diaspora_calls_picks_with_it_in_trigger_and_immediate(self):
        trigger, pick = picks("irredentism.1")
        self.assertEqual(trigger, pick)
        self.assertIn("NOT = { irr_target_fellow_subject = yes }", trigger)


class OurOwnSubjectsRefusalComesBackToUs(unittest.TestCase):
    def setUp(self):
        self.event = block(EVENTS, "irredentism.17")
        self.refuse = option(block(EVENTS, "irredentism.2"), "irredentism.2.a")

    def test_the_gate_is_the_demanders_own_subject(self):
        self.assertEqual(squeeze(block(TRIGGERS, "irr_demand_from_own_overlord")),
                         "is_subject_of = scope:irr_unifier")

    def test_the_refusal_opens_no_play_against_an_overlords_own_subject(self):
        own = squeeze(inner(self.refuse, "if = {"))
        self.assertTrue(own.startswith("limit = { irr_demand_from_own_overlord = yes }"))
        self.assertNotIn("create_diplomatic_play", own)
        self.assertIn("add_liberty_desire = irr_refuse_overlord_liberty_desire", own)
        self.assertIn("scope:irr_unifier = { trigger_event = { id = irredentism.17 days = 1 popup = yes } }", own)
        other = squeeze(inner(self.refuse, "else = {"))
        self.assertIn("create_diplomatic_play = { target_country = ROOT type = dp_return_state", other)
        self.assertNotIn("irredentism.17", other)

    def test_the_demander_and_the_subject_are_told_before_they_choose(self):
        demand = squeeze(option(block(EVENTS, "irredentism.1"), "irredentism.1.c"))
        self.assertIn("if = { limit = { scope:target_country = { irr_demand_from_own_overlord = yes } } "
                      "custom_tooltip = irredentism.1.c.own_subject_tt } "
                      "else = { custom_tooltip = irredentism.1.c.tt }", demand)
        desc = squeeze(inner(block(EVENTS, "irredentism.2"), "desc = {"))
        self.assertIn("triggered_desc = { trigger = { irr_demand_from_own_overlord = yes } "
                      "desc = irredentism.2.d_overlord }", desc)
        self.assertIn("custom_tooltip = irredentism.2.a.overlord_tt", self.refuse)

    def test_no_demand_is_made_of_our_own_overlord(self):
        demand = option(block(EVENTS, "irredentism.1"), "irredentism.1.c")
        self.assertIn("scope:target_country = { is_diplomatic_play_committed_participant = no } "
                      "NOT = { is_subject_of = scope:target_country } }", squeeze(demand))
        # The reason: vanilla's play rules out an initiator that is the target's subject.
        import json
        plays = json.dumps(json.loads(read("vanilla_parsed/common/diplomatic_plays.json")))
        possible = plays[plays.index('"dp_return_state"'):]
        possible = possible[:possible.index('"ai_acceptance_max"')]
        self.assertIn('"is_subject_of": ["=", "scope:target_country"]', possible)

    def test_it_reaches_the_overlord_while_the_subject_holds_the_state(self):
        trigger = squeeze(inner(self.event, "trigger = {"))
        self.assertIn("scope:target_country = { is_country_alive = yes is_subject_of = root }", trigger)
        self.assertIn("scope:irr_demanded_state = { owner = scope:target_country }", trigger)

    def test_compelling_takes_the_state_at_a_price(self):
        compel = option(self.event, "irredentism.17.a")
        body = squeeze(inner(compel, "if = {"))
        self.assertTrue(body.startswith("limit = { irr_own_subject_demand_stands = yes }"))
        self.assertIn("scope:irr_demanded_state = { set_state_owner = ROOT }", body)
        self.assertIn("scope:target_country = { add_liberty_desire = irr_compel_cession_liberty_desire }", body)
        self.assertIn("change_relations = { country = scope:target_country value = irr_compel_cession_relations }",
                      body)
        self.assertIn("change_infamy = irr_compel_cession_infamy", body)
        # The subject is told while the state is still its own.
        self.assertLess(body.index("post_notification = irr_overlord_compelled_cession_notice"),
                        body.index("set_state_owner"))

    def test_the_last_state_cant_be_compelled(self):
        compel = option(self.event, "irredentism.17.a")
        self.assertEqual(squeeze(inner(compel, "trigger = {")), "scope:target_country = { num_states >= 2 }")
        stand = squeeze(option(self.event, "irredentism.17.b"))
        self.assertIn("limit = { scope:target_country = { num_states < 2 } } "
                      "custom_tooltip = irredentism.17.b.last_state_tt", stand)

    def test_letting_it_stand_is_the_default_and_takes_nothing(self):
        stand = option(self.event, "irredentism.17.b")
        self.assertIn("default_option = yes", stand)
        self.assertNotIn("default_option", option(self.event, "irredentism.17.a"))
        for word in ("set_state_owner", "add_liberty_desire", "change_relations", "create_diplomatic_play"):
            self.assertNotIn(word, stand)
        self.assertNotIn("create_diplomatic_play", self.event)

    def test_both_answers_recheck_the_demand_and_lapse_otherwise(self):
        gate = squeeze(block(TRIGGERS, "irr_own_subject_demand_stands"))
        self.assertIn("scope:target_country ?= { is_country_alive = yes is_subject_of = ROOT }", gate)
        self.assertIn("scope:irr_demanded_state ?= { owner = scope:target_country }", gate)
        for name in ("irredentism.17.a", "irredentism.17.b"):
            body = squeeze(option(self.event, name))
            self.assertIn("if = { limit = { irr_own_subject_demand_stands = yes }", body)
            self.assertIn("else = { custom_tooltip = irredentism.17.lapsed_tt }", body)

    def test_the_ai_weights_point_the_right_way(self):
        _, compel = ai_modifiers(option(self.event, "irredentism.17.a"))
        _, stand = ai_modifiers(option(self.event, "irredentism.17.b"))
        self.assertGreater(weight(compel, "liberty_desire < 25"), 0)
        self.assertLess(weight(compel, "liberty_desire >= 50"), 0)
        self.assertGreater(weight(stand, "liberty_desire >= 50"), 0)

    def test_the_price_grows_from_refusal_to_compulsion(self):
        def value(name):
            import re
            return float(re.search(r"^" + name + r" = (-?[\d.]+)$", VALUES, re.M).group(1))
        self.assertGreater(value("irr_refuse_overlord_liberty_desire"), 0)
        self.assertGreater(value("irr_compel_cession_liberty_desire"), value("irr_refuse_overlord_liberty_desire"))
        self.assertLess(value("irr_compel_cession_relations"), 0)
        self.assertGreater(value("irr_compel_cession_infamy"), 0)

    def test_text_and_notices_exist(self):
        for key in ("irredentism.1.c.own_subject_tt", "irredentism.2.d_overlord", "irredentism.2.a.overlord_tt",
                    "irredentism.17.t", "irredentism.17.d", "irredentism.17.f", "irredentism.17.a",
                    "irredentism.17.b", "irredentism.17.b.tt", "irredentism.17.b.last_state_tt",
                    "irredentism.17.lapsed_tt"):
            self.assertIn(key, KEYS)
        for notice in ("irr_overlord_compelled_cession_notice", "irr_overlord_let_refusal_stand_notice"):
            block(MESSAGES, notice)
            self.assertIn(f"post_notification = {notice}", self.event)
            for suffix in ("name", "desc", "tooltip"):
                self.assertIn(f"notification_{notice}_{suffix}", KEYS)


if __name__ == "__main__":
    unittest.main()
