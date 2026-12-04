"""An overlord answers a demand for its subject's land (play-test notes of 2026-12-04).

The owner: "Subjects ... losing their land to decolonization or being annexed without me
having a say is frustrating", and later: "it was Oregon being annexed by the North American
Union". The owner's Byzantium saves show it: Oregon was Byzantium's dominion in 1976, holding
Washington and part of Idaho, and by 1998 both were the North American Union's and Oregon was
gone. The path was irredentism's demand (irredentism.1 option C): the demand went to Oregon
itself (irredentism.2), whose AI cedes to a much stronger demander most of the time, and the
cession of a capital or of a last state moves it directly (te_cede_state_by_treaty), so two
demands ended the country. Its overlord was never asked.

Now a demand on another country's subject goes to the subject's overlord (irredentism.14),
player and AI alike: allow the cession, or forbid it at a price (relations, the subject's
liberty desire, and the demander's diplomatic play). The saves can't tell that path from the
other one that fits, a play carrying Reunify the Nation against a subject with its own foreign
policy, which the subject faces alone; so an irredentist's play against another country's
subject now asks the overlord whether to stand by it (irredentism.15). These tests hold both,
and the other paths that could take a third party's subject, each still closed. The system
doc is docs/systems/mod_systems/irredentism.md; in-game checks in
docs/testing/irredentism-playtest.md.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOC = ROOT / "localization" / "english"


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def squeeze(text):
    return re.sub(r"\s+", " ", text).strip()


def block(text, name):
    """The body of the top-level `name = { ... }` block."""
    m = re.search(r"^" + re.escape(name) + r"\s*=\s*\{", text, re.M)
    if m is None:
        raise AssertionError(f"no block {name}")
    depth, i = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[m.end():i - 1]


def inner(text, opener):
    """The body of the first `opener` block inside text (`opener` ends in `{`)."""
    start = text.index(opener) + len(opener)
    depth, i = 1, start
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[start:i - 1]


def option(event, name):
    """The body of the option whose `name = <name>`."""
    for m in re.finditer(r"\n\toption = \{", event):
        body = inner(event[m.start():], "option = {")
        if re.search(r"\bname = " + re.escape(name) + r"\b", body):
            return body
    raise AssertionError(f"no option {name}")


def loc_keys():
    keys = {}
    for path in LOC.glob("*_l_english.yml"):
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r'\s+([\w\.\-]+):\d*\s+"(.*)"\s*(?:#.*)?$', line)
            if m:
                keys[m.group(1)] = m.group(2)
    return keys


EVENTS = strip_comments(read("events/irredentism_events.txt"))
TRIGGERS = strip_comments(read("common/scripted_triggers/irredentism_triggers.txt"))
KEYS = loc_keys()


class DemandOnASubjectGoesToItsOverlord(unittest.TestCase):
    def test_the_gate_is_another_countrys_subject(self):
        gate = squeeze(block(TRIGGERS, "irr_demand_goes_to_overlord"))
        self.assertEqual(gate, "is_subject = yes NOT = { is_subject_of = scope:irr_unifier }")

    def test_event_one_sends_the_demand_to_the_overlord(self):
        demand = option(block(EVENTS, "irredentism.1"), "irredentism.1.c")
        routed = squeeze(demand[demand.index("if = {"):])
        self.assertIn("scope:target_country = { irr_demand_goes_to_overlord = yes }", routed)
        self.assertIn("overlord = { trigger_event = { id = irredentism.14 days = 5 popup = yes } }", routed)
        # The subject's own answer is the else branch, as before for everyone else.
        to_overlord, to_target = routed.split("else = {", 1)
        self.assertNotIn("irredentism.2", to_overlord)
        self.assertIn("trigger_event = { id = irredentism.2 days = 5 }", to_target)
        self.assertIn("custom_tooltip = irredentism.1.c.overlord_tt", to_overlord)
        self.assertIn("custom_tooltip = irredentism.1.c.tt", to_target)

    def test_the_tooltip_names_the_overlord_event_one_saved(self):
        immediate = squeeze(inner(block(EVENTS, "irredentism.1"), "immediate = {"))
        self.assertIn("if = { limit = { irr_demand_goes_to_overlord = yes } "
                      "overlord = { save_scope_as = irr_target_overlord } }", immediate)
        self.assertIn("irr_target_overlord", KEYS["irredentism.1.c.overlord_tt"])

    def test_a_subject_never_answers_for_itself(self):
        trigger = squeeze(inner(block(EVENTS, "irredentism.2"), "\n\ttrigger = {"))
        self.assertIn("NOT = { irr_demand_goes_to_overlord = yes }", trigger)


class TheOverlordsAnswer(unittest.TestCase):
    def setUp(self):
        self.event = block(EVENTS, "irredentism.14")
        self.allow = option(self.event, "irredentism.14.a")
        self.forbid = option(self.event, "irredentism.14.b")

    def test_it_reaches_the_direct_overlord_while_the_state_is_the_subjects(self):
        trigger = squeeze(inner(self.event, "\n\ttrigger = {"))
        self.assertIn("is_direct_subject_of = root", trigger)
        self.assertIn("scope:irr_demanded_state = { owner = scope:target_country }", trigger)
        self.assertEqual(trigger.count("is_diplomatic_play_committed_participant = no"), 2)
        self.assertIn("is_popup = yes", self.event)
        self.assertIn('event_image = {', self.event)

    def test_allow_is_the_default_and_cedes_the_subjects_state(self):
        self.assertIn("default_option = yes", self.allow)
        self.assertNotIn("default_option", self.forbid)
        body = squeeze(self.allow)
        self.assertIn("te_cede_state_by_treaty = { STATE = scope:irr_demanded_state "
                      "GIVER = scope:target_country TAKER = scope:irr_unifier }", body)
        self.assertIn("value = irr_overlord_allow_relations", body)
        # A last state ends the subject: the option says so.
        self.assertIn("scope:target_country = { num_states < 2 } } "
                      "custom_tooltip = irredentism.14.a.last_state_tt", body)

    def test_forbid_has_a_price_and_brings_the_play(self):
        body = squeeze(self.forbid)
        self.assertIn("value = irr_overlord_forbid_relations", body)
        self.assertIn("scope:target_country = { add_modifier = { name = irr_cession_forbidden_modifier "
                      "days = normal_modifier_time is_decaying = yes } }", body)
        self.assertIn("scope:irr_unifier = { create_diplomatic_play = { target_country = scope:target_country "
                      "type = dp_return_state target_state = scope:irr_demanded_state } }", body)
        # The play is promised only where one can open.
        guard = body[body.index("if = { limit = { scope:irr_unifier = { is_diplomatic_play_committed"):]
        self.assertLess(guard.index("custom_tooltip = irredentism.14.b.tt"), guard.index("create_diplomatic_play"))

    def test_both_answers_recheck_the_demand_and_lapse_otherwise(self):
        # An answer may come three months after the event arrived (duration is in months).
        for body in (self.allow, self.forbid):
            body = squeeze(body)
            self.assertIn("if = { limit = { irr_subject_demand_stands = yes }", body)
            self.assertIn("else = { custom_tooltip = irredentism.14.lapsed_tt }", body)
        stands = squeeze(block(TRIGGERS, "irr_subject_demand_stands"))
        self.assertIn("scope:target_country ?= { is_direct_subject_of = ROOT }", stands)
        self.assertIn("scope:irr_demanded_state ?= { owner = scope:target_country }", stands)

    def test_the_subject_and_the_demander_are_told(self):
        for body, notice in ((self.allow, "irr_overlord_allowed_cession_notice"),
                             (self.forbid, "irr_overlord_forbade_cession_notice")):
            body = squeeze(body)
            self.assertIn(f"scope:target_country = {{ post_notification = {notice} }}", body)
            self.assertIn(f"scope:irr_unifier = {{ post_notification = {notice} }}", body)
            self.assertIn(f"{notice} = {{", read("common/messages/extra_messages.txt"))
            for part in ("name", "desc", "tooltip"):
                self.assertIn(f"notification_{notice}_{part}", KEYS)
        self.assertIn("save_scope_as = irr_overlord", inner(self.event, "immediate = {"))

    def test_the_ai_weighs_shared_mechanics_and_no_rule_tells_a_player(self):
        allow_ai = squeeze(inner(self.allow, "ai_chance = {"))
        forbid_ai = squeeze(inner(self.forbid, "ai_chance = {"))
        self.assertIn("irr_demander_army_ratio >= 2", allow_ai)
        self.assertIn("relations:root >= relations_threshold:friendly", allow_ai)
        self.assertIn("liberty_desire >= 50", allow_ai)
        self.assertIn("irr_demander_army_ratio <= 0.5", forbid_ai)
        self.assertIn("type = rivalry", forbid_ai)
        demand = option(block(EVENTS, "irredentism.1"), "irredentism.1.c")
        for text in (self.event, demand, block(TRIGGERS, "irr_demand_goes_to_overlord"),
                     block(TRIGGERS, "irr_subject_demand_stands")):
            self.assertNotRegex(text, r"\bis_(ai|player)\b")

    def test_text_and_values_exist(self):
        for key in ("t", "d", "f", "a", "b", "a.last_state_tt", "b.tt", "lapsed_tt"):
            self.assertIn(f"irredentism.14.{key}", KEYS)
        for key in ("irr_cession_forbidden_modifier", "irr_cession_forbidden_modifier_desc"):
            self.assertIn(key, KEYS)
        modifier = squeeze(block(strip_comments(read("common/static_modifiers/extra_modifiers.txt")),
                                 "irr_cession_forbidden_modifier"))
        self.assertRegex(modifier, r"country_liberty_desire_add = 0\.\d+")
        values = strip_comments(read("common/script_values/irredentism_values.txt"))
        self.assertRegex(values, r"(?m)^irr_overlord_allow_relations = \d+$")
        self.assertRegex(values, r"(?m)^irr_overlord_forbid_relations = -\d+$")


class AnOverlordIsToldOfAPlayAgainstItsSubject(unittest.TestCase):
    """The other way an irredentist takes a third party's subject: a play, which a subject with its own
    foreign policy faces alone and which can carry Reunify the Nation (te_reunify_country, annexing
    it whole). Vanilla tells the overlord by a feed item at most; irredentism.15 asks it."""

    def setUp(self):
        self.hook_file = strip_comments(read("common/on_actions/te_irredentism_on_actions.txt"))
        self.hook = squeeze(block(self.hook_file, "irr_play_against_subject_on_started"))
        self.event = block(EVENTS, "irredentism.15")
        self.stand = option(self.event, "irredentism.15.a")
        self.stay = option(self.event, "irredentism.15.b")

    def test_the_hook_runs_when_a_play_opens(self):
        self.assertIn("irr_play_against_subject_on_started",
                      inner(block(self.hook_file, "on_diplomatic_play_started"), "on_actions = {"))

    def test_only_an_irredentists_play_against_another_countrys_subject(self):
        self.assertIn("scope:initiator = { has_technology_researched = decolonization }", self.hook)
        self.assertIn("is_subject = yes NOT = { is_subject_of = scope:initiator }", self.hook)
        self.assertIn("any_scope_state = { is_homeland_of_country_cultures = scope:initiator "
                      "has_claim_by = scope:initiator }", self.hook)
        # The same scope names as .14, so irr_demander_army_ratio reads the initiator.
        for saved in ("save_scope_as = irr_play", "scope:initiator = { save_scope_as = irr_unifier }",
                      "save_scope_as = target_country"):
            self.assertIn(saved, self.hook)
        self.assertIn("overlord = { trigger_event = { id = irredentism.15 days = 1 popup = yes } }", self.hook)

    def test_it_reaches_an_overlord_outside_every_play(self):
        # An overlord vanilla already put in the play (a subject without its own foreign policy) never gets it.
        trigger = squeeze(inner(self.event, "\n\ttrigger = {"))
        self.assertIn("is_diplomatic_play_committed_participant = no scope:target_country = { "
                      "is_direct_subject_of = root is_diplomatic_play_committed_participant = yes }", trigger)
        self.assertIn("is_popup = yes", self.event)

    def test_standing_by_joins_the_play_on_the_subjects_side(self):
        body = squeeze(self.stand)
        self.assertIn("scope:irr_play = { add_target_backers = { root } }", body)
        self.assertIn("trigger_event = { id = irredentism.16 days = 1 }", body)
        self.assertNotIn("default_option", self.stand)

    def test_staying_out_is_the_default_and_both_recheck_the_play(self):
        self.assertIn("default_option = yes", self.stay)
        self.assertIn("value = irr_overlord_allow_relations", squeeze(self.stay))
        for body in (self.stand, self.stay):
            body = squeeze(body)
            self.assertIn("if = { limit = { irr_subject_play_stands = yes }", body)
            self.assertIn("else = { custom_tooltip = irredentism.15.lapsed_tt }", body)
        stands = squeeze(block(TRIGGERS, "irr_subject_play_stands"))
        self.assertIn("scope:target_country ?= { is_direct_subject_of = ROOT "
                      "is_diplomatic_play_committed_participant = yes }", stands)

    def test_the_ai_weighs_strength_rivalry_and_loyalty_not_who_plays(self):
        stand_ai = squeeze(inner(self.stand, "ai_chance = {"))
        self.assertTrue(stand_ai.startswith("base = 0"))
        self.assertIn("irr_demander_army_ratio <= 0.5", stand_ai)
        self.assertIn("type = rivalry", stand_ai)
        self.assertIn("liberty_desire < 25", stand_ai)
        for text in (self.event, self.hook, block(TRIGGERS, "irr_subject_play_stands")):
            self.assertNotRegex(text, r"\bis_(ai|player)\b")

    def test_the_self_check_runs_once_a_game_and_only_while_the_play_runs(self):
        check = squeeze(block(EVENTS, "irredentism.16"))
        self.assertIn("hidden = yes", check)
        self.assertIn("NOT = { has_global_variable = te_selfcheck_irr_overlord_backs_subject } "
                      "scope:target_country ?= { is_diplomatic_play_committed_participant = yes }", check)
        self.assertIn("TE_SELF_CHECK OK irr_overlord_backs_subject", check)
        self.assertIn("TE_SELF_CHECK BROKEN irr_overlord_backs_subject", check)
        self.assertIn("irr_overlord_backs_subject", (ROOT / "docs/testing/irredentism-playtest.md").read_text())

    def test_text_exists(self):
        for key in ("t", "d", "f", "a", "b", "a.tt", "b.tt", "lapsed_tt"):
            self.assertIn(f"irredentism.15.{key}", KEYS)


class OtherPathsStillSpareAThirdPartysSubject(unittest.TestCase):
    """Every other mod path that absorbs a country, checked for the Oregon case: each takes only
    an independent country, a decentralized one, or the actor's own subject."""

    def test_voluntary_union_needs_an_independent_target_or_our_own_subject(self):
        gate = squeeze(block(TRIGGERS, "voluntary_union_eligible"))
        self.assertIn("OR = { is_subject = no is_subject_of = ROOT }", gate)
        action = strip_comments(read("common/diplomatic_actions/extra_diplo_actions.txt"))
        self.assertIn("voluntary_union_eligible = yes", inner(block(action, "voluntary_union"), "possible = {"))

    def test_absorbing_a_decentralized_country_takes_only_a_decentralized_one(self):
        action = strip_comments(read("common/diplomatic_actions/extra_diplo_actions.txt"))
        possible = squeeze(inner(block(action, "voluntary_union_decentralized"), "possible = {"))
        self.assertIn("is_country_type = decentralized", possible)
        effect = squeeze(block(strip_comments(read("common/scripted_effects/extra_effects.txt")),
                               "te_ai_decentralized_absorption_effect"))
        self.assertIn("is_country_type = decentralized", effect)

    def test_colonial_collapse_and_operation_polo_take_no_subject(self):
        collapse = squeeze(block(strip_comments(read("common/scripted_effects/colonial_collapse_effects.txt")),
                                 "colonial_collapse_effect"))
        self.assertIn("is_subject = no", collapse[:collapse.index("save_scope_as = collapsing_country")])
        polo = squeeze(block(strip_comments(read("common/scripted_triggers/te_operation_polo_triggers.txt")),
                             "te_operation_polo_target"))
        self.assertIn("is_subject = no", polo)

    def test_peaceful_annexation_takes_only_our_own_subject(self):
        action = strip_comments(read("common/diplomatic_actions/extra_diplo_actions.txt"))
        self.assertIn("is_direct_subject_of = root", inner(block(action, "annex_subject_peaceful"), "potential = {"))


if __name__ == "__main__":
    unittest.main()
