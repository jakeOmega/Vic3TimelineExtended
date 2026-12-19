"""An overlord has a say over its subject's land (play-test notes of 2026-12-04).

The owner: "Subjects ... losing their land to decolonization or being annexed without me
having a say is frustrating", and later: "it was Oregon being annexed by the North American
Union". The owner's Byzantium saves: Oregon was Byzantium's dominion in 1976, holding
Washington and part of Idaho, and by 1998 both were the North American Union's and Oregon was
gone. Two paths fit, and the saves can't tell them apart:

* irredentism's demand (irredentism.1 option C, then irredentism.2 on Oregon itself), whose AI
  cedes to a much stronger demander most of the time, a capital or last state moving directly
  (te_cede_state_by_treaty), with no word to the overlord. Now the subject still answers, and a
  cession it agrees to goes to its overlord (irredentism.14): allow, or forbid at a price
  (relations, the subject's liberty desire, the demander's play; doubled where no play can
  open). Both have a say, and no player check decides who.
* a play carrying Reunify the Nation against a subject with its own foreign policy, which the
  subject faces alone. Now an irredentist's play against another country's subject asks the
  overlord whether to stand by it (irredentism.15), with a once-a-game self-check (.16).

These tests pin that behaviour (the review of 2026-12-04 mutated the first version and five of
six mutations passed): the routing, each guard, the AI weights' directions, the self-check's
verdict branches, and the other paths that could take a third party's subject, each still
closed. System doc: docs/systems/mod_systems/irredentism.md; in-game checks:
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


def ai_modifiers(opt):
    """(squeezed trigger, add) for each modifier of an option's ai_chance, and its base."""
    chance = inner(opt, "ai_chance = {")
    base = float(re.search(r"\bbase = (-?[\d.]+)", chance).group(1))
    mods = []
    for m in re.finditer(r"\bmodifier = \{", chance):
        body = inner(chance[m.start():], "modifier = {")
        trig = squeeze(inner(body, "trigger = {"))
        add = float(re.search(r"\badd = (-?[\d.]+)", body).group(1))
        mods.append((trig, add))
    return base, mods


def weight(mods, needle):
    """The add of the one modifier whose trigger holds `needle`."""
    found = [add for trig, add in mods if needle in trig]
    if len(found) != 1:
        raise AssertionError(f"{len(found)} modifiers hold {needle!r}")
    return found[0]


class TheSubjectAnswersAndItsOverlordConsents(unittest.TestCase):
    def setUp(self):
        self.demand = option(block(EVENTS, "irredentism.1"), "irredentism.1.c")
        self.answer = block(EVENTS, "irredentism.2")
        self.refuse = option(self.answer, "irredentism.2.a")
        self.cede = option(self.answer, "irredentism.2.b")

    def test_the_gate_is_another_countrys_subject(self):
        gate = squeeze(block(TRIGGERS, "irr_demand_goes_to_overlord"))
        self.assertEqual(gate, "is_subject = yes NOT = { is_subject_of = scope:irr_unifier }")

    def test_every_demand_goes_to_the_target_first(self):
        body = squeeze(self.demand)
        self.assertIn("scope:target_country = { trigger_event = { id = irredentism.2 days = 5 } }", body)
        self.assertNotIn("irredentism.14", body)
        self.assertIn("custom_tooltip = irredentism.1.c.tt", body)

    def test_the_overlord_line_shows_only_with_a_saved_overlord(self):
        body = squeeze(self.demand)
        self.assertIn("if = { limit = { exists = scope:irr_target_overlord scope:target_country = { "
                      "irr_demand_goes_to_overlord = yes } } custom_tooltip = irredentism.1.c.overlord_tt }", body)
        immediate = squeeze(inner(block(EVENTS, "irredentism.1"), "immediate = {"))
        self.assertIn("if = { limit = { irr_demand_goes_to_overlord = yes } "
                      "overlord = { save_scope_as = irr_target_overlord } }", immediate)
        self.assertIn("irr_target_overlord", KEYS["irredentism.1.c.overlord_tt"])

    def test_a_subject_answers_the_demand_itself(self):
        trigger = squeeze(inner(self.answer, "\n\ttrigger = {"))
        self.assertNotIn("irr_demand_goes_to_overlord", trigger)
        self.assertIn("default_option = yes", self.refuse)
        self.assertIn("type = dp_return_state", squeeze(self.refuse))
        immediate = squeeze(inner(self.answer, "immediate = {"))
        self.assertIn("if = { limit = { irr_demand_goes_to_overlord = yes } "
                      "overlord = { save_scope_as = irr_target_overlord } }", immediate)

    def test_a_subjects_cession_goes_to_its_overlord(self):
        body = squeeze(self.cede)
        to_overlord, own = body.split("else = {", 1)
        self.assertIn("if = { limit = { irr_demand_goes_to_overlord = yes exists = scope:irr_target_overlord }", to_overlord)
        self.assertIn("custom_tooltip = irredentism.2.b.overlord_tt", to_overlord)
        self.assertIn("scope:irr_target_overlord = { trigger_event = { id = irredentism.14 days = 1 popup = yes } }",
                      to_overlord)
        self.assertNotIn("te_cede_state_by_treaty", to_overlord)
        self.assertIn("te_cede_state_by_treaty = { STATE = scope:irr_demanded_state GIVER = ROOT "
                      "TAKER = scope:irr_unifier }", own)


class TheOverlordsConsent(unittest.TestCase):
    def setUp(self):
        self.event = block(EVENTS, "irredentism.14")
        self.allow = option(self.event, "irredentism.14.a")
        self.forbid = option(self.event, "irredentism.14.b")

    def test_it_reaches_the_direct_overlord_while_both_live_and_the_state_is_the_subjects(self):
        trigger = squeeze(inner(self.event, "\n\ttrigger = {"))
        self.assertIn("scope:target_country = { is_country_alive = yes is_direct_subject_of = root", trigger)
        self.assertIn("scope:irr_unifier = { is_country_alive = yes", trigger)
        self.assertIn("scope:irr_demanded_state = { owner = scope:target_country }", trigger)
        self.assertEqual(trigger.count("is_diplomatic_play_committed_participant = no"), 2)
        self.assertIn("is_popup = yes", self.event)
        self.assertIn("event_image = {", self.event)

    def test_allow_is_the_default_and_cedes_the_subjects_state(self):
        self.assertIn("default_option = yes", self.allow)
        self.assertNotIn("default_option", self.forbid)
        body = squeeze(self.allow)
        self.assertIn("te_cede_state_by_treaty = { STATE = scope:irr_demanded_state "
                      "GIVER = scope:target_country TAKER = scope:irr_unifier }", body)
        self.assertIn("value = irr_overlord_allow_relations", body)
        self.assertIn("scope:target_country = { num_states < 2 } } "
                      "custom_tooltip = irredentism.14.a.last_state_tt", body)

    def test_forbid_brings_the_play_where_one_can_open(self):
        body = squeeze(self.forbid)
        guard = "if = { limit = { scope:irr_unifier = { is_diplomatic_play_committed_participant = no } " \
                "scope:target_country = { is_diplomatic_play_committed_participant = no } }"
        play, no_play = body[body.index(guard):].split("else = { custom_tooltip = irredentism.14.b.no_play_tt", 1)
        self.assertIn("value = irr_overlord_forbid_relations", play)
        self.assertIn("scope:irr_unifier = { create_diplomatic_play = { target_country = scope:target_country "
                      "type = dp_return_state target_state = scope:irr_demanded_state } }", play)
        self.assertLess(play.index("custom_tooltip = irredentism.14.b.tt"), play.index("create_diplomatic_play"))
        # The notice says a play has opened: only where it has, and after it.
        self.assertLess(play.index("create_diplomatic_play"), play.index("irr_overlord_forbade_cession_notice"))
        self.assertNotIn("irr_overlord_forbade_cession_notice ", no_play)
        # Where none can open, the price doubles: no free forbid by waiting.
        self.assertIn("value = irr_overlord_forbid_unopposed_relations", no_play)
        self.assertIn("name = irr_cession_forbidden_modifier multiplier = 2", no_play)
        self.assertIn("irr_overlord_forbade_cession_no_play_notice", no_play)
        self.assertNotIn("create_diplomatic_play", no_play)

    def test_the_resentment_never_stacks(self):
        body = squeeze(self.forbid)
        self.assertLess(body.index("remove_modifier = irr_cession_forbidden_modifier"),
                        body.index("add_modifier = { name = irr_cession_forbidden_modifier"))

    def test_both_answers_recheck_the_demand_and_lapse_otherwise(self):
        for body in (self.allow, self.forbid):
            body = squeeze(body)
            self.assertIn("if = { limit = { irr_subject_demand_stands = yes }", body)
            self.assertIn("else = { custom_tooltip = irredentism.14.lapsed_tt }", body)
        stands = squeeze(block(TRIGGERS, "irr_subject_demand_stands"))
        for check in ("exists = scope:irr_unifier", "scope:irr_unifier = { is_country_alive = yes }",
                      "scope:target_country ?= { is_country_alive = yes is_direct_subject_of = ROOT }",
                      "scope:irr_demanded_state ?= { owner = scope:target_country }"):
            self.assertIn(check, stands)

    def test_the_subject_and_the_demander_are_told(self):
        for notice in ("irr_overlord_allowed_cession_notice", "irr_overlord_forbade_cession_notice",
                       "irr_overlord_forbade_cession_no_play_notice"):
            body = squeeze(self.allow + self.forbid)
            self.assertIn(f"scope:target_country = {{ post_notification = {notice} }}", body)
            self.assertIn(f"scope:irr_unifier = {{ post_notification = {notice} }}", body)
            self.assertIn(f"{notice} = {{", read("common/messages/extra_messages.txt"))
            for part in ("name", "desc", "tooltip"):
                self.assertIn(f"notification_{notice}_{part}", KEYS)
        self.assertIn("save_scope_as = irr_overlord", inner(self.event, "immediate = {"))

    def test_the_ai_weights_point_the_right_way(self):
        _, allow = ai_modifiers(self.allow)
        _, forbid = ai_modifiers(self.forbid)
        self.assertGreater(weight(allow, "irr_demander_army_ratio >= 2"), 0)
        self.assertGreater(weight(allow, "irr_demander_army_ratio >= 4"), 0)
        self.assertGreater(weight(allow, "relations_threshold:friendly"), 0)
        self.assertGreater(weight(allow, "liberty_desire >= 50"), 0)
        self.assertGreater(weight(forbid, "irr_demander_army_ratio <= 0.5"), 0)
        self.assertGreater(weight(forbid, "type = rivalry"), 0)
        self.assertLess(weight(forbid, "irr_demander_army_ratio >= 2"), 0)
        # The subject's capital or last state: the cession would dismember or end it.
        last = weight(forbid, "is_capital = yes")
        self.assertGreaterEqual(last, 4)
        self.assertIn("scope:target_country = { num_states < 2 }",
                      [t for t, a in forbid if "is_capital = yes" in t][0])

    def test_no_rule_tells_a_player(self):
        for text in (self.event, option(block(EVENTS, "irredentism.2"), "irredentism.2.b"),
                     block(TRIGGERS, "irr_demand_goes_to_overlord"), block(TRIGGERS, "irr_subject_demand_stands")):
            self.assertNotRegex(text, r"\bis_(ai|player)\b")

    def test_text_and_values_exist(self):
        for key in ("t", "d", "f", "a", "b", "a.last_state_tt", "b.tt", "b.no_play_tt", "lapsed_tt"):
            self.assertIn(f"irredentism.14.{key}", KEYS)
        self.assertIn("irredentism.2.b.overlord_tt", KEYS)
        for key in ("irr_cession_forbidden_modifier", "irr_cession_forbidden_modifier_desc"):
            self.assertIn(key, KEYS)
        modifier = squeeze(block(strip_comments(read("common/static_modifiers/extra_modifiers.txt")),
                                 "irr_cession_forbidden_modifier"))
        self.assertRegex(modifier, r"country_liberty_desire_add = 0\.\d+")
        values = strip_comments(read("common/script_values/irredentism_values.txt"))
        def value(name):
            return int(re.search(r"(?m)^" + name + r" = (-?\d+)$", values).group(1))
        self.assertGreater(value("irr_overlord_allow_relations"), 0)
        self.assertLess(value("irr_overlord_forbid_unopposed_relations"), value("irr_overlord_forbid_relations"))
        self.assertLess(value("irr_overlord_forbid_relations"), 0)


class AnOverlordIsAskedAboutAPlayAgainstItsSubject(unittest.TestCase):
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
        trigger = squeeze(inner(block(self.hook_file, "irr_play_against_subject_on_started"), "trigger = {"))
        self.assertIn("scope:initiator = { has_technology_researched = decolonization }", trigger)
        self.assertIn("is_subject = yes NOT = { is_subject_of = scope:initiator }", trigger)
        self.assertIn("any_scope_state = { is_homeland_of_country_cultures = scope:initiator "
                      "has_claim_by = scope:initiator }", trigger)
        # A quarrel between two subjects of one overlord is not a third party's claim; the test
        # comes after the target's own, so that its overlord is set.
        same = "scope:initiator = { NOT = { is_subject_of = scope:target.overlord } }"
        self.assertGreater(trigger.index(same), trigger.index("is_subject = yes"))

    def test_the_overlord_is_asked_or_told(self):
        for saved in ("save_scope_as = irr_play", "scope:initiator = { save_scope_as = irr_unifier }",
                      "save_scope_as = target_country"):
            self.assertIn(saved, self.hook)
        self.assertIn("overlord = { if = { limit = { is_diplomatic_play_committed_participant = no } "
                      "trigger_event = { id = irredentism.15 days = 1 popup = yes } } "
                      "else = { post_notification = irr_play_against_subject_notice } }", self.hook)
        for part in ("name", "desc", "tooltip"):
            self.assertIn(f"notification_irr_play_against_subject_notice_{part}", KEYS)

    def test_it_reaches_an_overlord_outside_every_play(self):
        trigger = squeeze(inner(self.event, "\n\ttrigger = {"))
        for check in ("exists = scope:irr_play", "exists = scope:irr_unifier", "exists = scope:target_country"):
            self.assertIn(check, trigger)
        self.assertIn("is_diplomatic_play_committed_participant = no scope:target_country = { "
                      "is_direct_subject_of = root is_diplomatic_play_committed_participant = yes }", trigger)
        self.assertIn("is_popup = yes", self.event)

    def test_standing_by_joins_the_play_on_the_subjects_side(self):
        body = squeeze(self.stand)
        self.assertIn("scope:irr_play = { add_target_backers = { root } }", body)
        self.assertIn("trigger_event = { id = irredentism.16 days = 1 }", body)
        self.assertNotIn("default_option", self.stand)
        # The cases the self-check can't read are recorded before the overlord joins.
        record = "if = { limit = { irr_backing_check_degenerate = yes } " \
                 "set_variable = { name = irr_backing_check_skip days = 5 } }"
        self.assertLess(body.index(record), body.index("add_target_backers"))
        degenerate = squeeze(block(TRIGGERS, "irr_backing_check_degenerate"))
        for case in ("is_diplomatic_play_undecided_participant = yes", "has_type = alliance",
                     "is_in_same_power_bloc = scope:irr_unifier", "has_truce_with = scope:irr_unifier"):
            self.assertIn(case, degenerate)

    def test_staying_out_is_the_default_and_both_recheck_the_play(self):
        self.assertIn("default_option = yes", self.stay)
        # No goodwill for walking away from a quarrel the overlord made by forbidding.
        self.assertIn("if = { limit = { scope:target_country = { NOT = { has_modifier = "
                      "irr_cession_forbidden_modifier } } } change_relations = { country = scope:irr_unifier "
                      "value = irr_overlord_allow_relations } }", squeeze(self.stay))
        for body in (self.stand, self.stay):
            body = squeeze(body)
            self.assertIn("if = { limit = { irr_subject_play_stands = yes }", body)
            self.assertIn("else = { custom_tooltip = irredentism.15.lapsed_tt }", body)
        stands = squeeze(block(TRIGGERS, "irr_subject_play_stands"))
        for check in ("exists = scope:irr_play", "scope:irr_play = { is_war = no }", "exists = scope:irr_unifier",
                      "scope:irr_unifier = { is_country_alive = yes }",
                      "scope:target_country ?= { is_country_alive = yes is_direct_subject_of = ROOT "
                      "is_diplomatic_play_committed_participant = yes }"):
            self.assertIn(check, stands)

    def test_the_ai_weights_point_the_right_way(self):
        base, stand = ai_modifiers(self.stand)
        self.assertEqual(base, 0)
        # It forbade the cession that led here: it stands by, strongly.
        self.assertGreaterEqual(weight(stand, "has_modifier = irr_cession_forbidden_modifier"), 5)
        self.assertGreater(weight(stand, "irr_demander_army_ratio <= 0.5"), 0)
        self.assertGreater(weight(stand, "type = rivalry"), 0)
        self.assertGreater(weight(stand, "liberty_desire < 25"), 0)
        self.assertLess(weight(stand, "has_type = alliance"), 0)
        _, stay = ai_modifiers(self.stay)
        self.assertGreater(weight(stay, "irr_demander_army_ratio >= 2"), 0)
        self.assertGreater(weight(stay, "liberty_desire >= 50"), 0)
        for text in (self.event, self.hook, block(TRIGGERS, "irr_subject_play_stands")):
            self.assertNotRegex(text, r"\bis_(ai|player)\b")

    def test_the_self_check_reads_the_overlord_on_the_subjects_side(self):
        check = block(EVENTS, "irredentism.16")
        self.assertIn("hidden = yes", check)
        trigger = squeeze(inner(check, "trigger = {"))
        for guard in ("NOT = { has_global_variable = te_selfcheck_irr_overlord_backs_subject }",
                      "NOT = { has_variable = irr_backing_check_skip }", "exists = scope:irr_play",
                      "scope:irr_play = { is_war = no }",
                      "scope:target_country ?= { is_diplomatic_play_committed_participant = yes }"):
            self.assertIn(guard, trigger)
        body = squeeze(inner(check, "immediate = {"))
        # OK only in the branch that finds the overlord among the target's allies in this play.
        self.assertRegex(body, r'if = \{ limit = \{ scope:irr_play = \{ any_scope_target_ally = \{ this = ROOT \} '
                               r'\} \} debug_log = "TE_SELF_CHECK OK irr_overlord_backs_subject')
        self.assertRegex(body, r'else = \{ debug_log = "TE_SELF_CHECK BROKEN irr_overlord_backs_subject')
        self.assertEqual(body.count("TE_SELF_CHECK OK"), 1)
        self.assertEqual(body.count("TE_SELF_CHECK BROKEN"), 1)
        self.assertIn("irr_overlord_backs_subject", (ROOT / "docs/testing/irredentism-playtest.md").read_text())

    def test_text_exists(self):
        for key in ("t", "d", "f", "a", "b", "a.tt", "b.tt", "lapsed_tt"):
            self.assertIn(f"irredentism.15.{key}", KEYS)
        self.assertIn("claims lands of its own culture", KEYS["irredentism.15.d"])


class OtherPathsStillSpareAThirdPartysSubject(unittest.TestCase):
    """Every other mod path that absorbs a country, checked for the Oregon case: each takes only
    an independent country, a decentralized one, or the actor's own subject."""

    def test_voluntary_union_needs_an_independent_target_or_our_own_subject(self):
        gate = squeeze(block(TRIGGERS, "voluntary_union_eligible"))
        self.assertIn("scope:target_country = { irr_union_offer_target = yes", gate)
        self.assertIn("OR = { is_subject = no is_subject_of = ROOT }",
                      squeeze(block(TRIGGERS, "irr_union_offer_target")))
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
