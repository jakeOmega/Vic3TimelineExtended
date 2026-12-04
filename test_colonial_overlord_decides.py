"""A player's AI subject lets no colony go without its overlord's word (2026-12-04).

The owner's play-test note: "Subjects losing land to decolonization, being
annexed without player say is annoying". While an AI subject's overlord is a
player (`decol_overlord_decides`):

1. its three release buttons ask the overlord (`decol_ask_overlord`,
   decolonization_events.405) instead of opening their decision, and weigh 0
   while a request is out or for two years after a refusal;
2. the release options of .1, .3, .9, .13 and .75 weigh 0 (the civil-war
   hold's places, the new line just before it);
3. a declaration of independence (.70) goes to the overlord (.70.e, .406),
   whose answer runs .70's own effects for the subject; .13 does not fire
   below a bar of 40, where it is a declaration of its own;
4. the overlord is spared the liberation contagion for its own subject's
   release.

A subject of an AI overlord, and a subject a person plays, behave as before.
The in-game half (the popups, the hold's exits) is on the play-test list,
docs/testing/colonial-holdings-playtest.md.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _read(*parts):
    text = (ROOT.joinpath(*parts)).read_text(encoding="utf-8-sig")
    return re.sub(r"#[^\n]*", "", text)


def _close(text, open_idx):
    depth = 0
    for i in range(open_idx, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    raise AssertionError("unbalanced braces")


def _def(text, name):
    m = re.compile(r"^" + re.escape(name) + r"\s*=\s*\{", re.M).search(text)
    if m is None:
        raise AssertionError(f"{name} not defined")
    return text[m.end():_close(text, m.end() - 1)]


def _block(text, name, start=0):
    m = re.compile(r"(?<![\w.:$])" + re.escape(name) + r"\s*=\s*\{").search(text, start)
    if m is None:
        raise AssertionError(f"{name} not found")
    return text[m.end():_close(text, m.end() - 1)]


def _norm(text):
    return " ".join(text.split())


def _options(event_body):
    for m in re.finditer(r"(?<![\w.:$])option\s*=\s*\{", event_body):
        body = event_body[m.end():_close(event_body, m.end() - 1)]
        yield re.search(r"name\s*=\s*(\S+)", body).group(1), body


TRIGGERS = _read("common", "scripted_triggers", "colonial_empire_triggers.txt")
BUTTONS = _read("common", "scripted_buttons", "colonial_empire_buttons.txt")
EVENTS = _read("events", "decolonization_events.txt")
EFFECTS = _read("common", "scripted_effects", "decolonization.txt")
WAR_EFFECTS = _read("common", "scripted_effects", "decolonization_war_effects.txt")
DECIDES = "decol_overlord_decides = yes"
CIVIL_WAR = "colonial_ai_holds_colonies_in_civil_war = yes"


class WhoDecidesTests(unittest.TestCase):
    def test_an_ai_subject_of_a_player(self):
        self.assertEqual(_norm(_def(TRIGGERS, "decol_overlord_decides")),
                         "is_ai = yes is_subject = yes overlord ?= { is_player = yes }")

    def test_the_buttons_wait_for_an_answer_and_after_a_refusal(self):
        self.assertEqual(_norm(_def(TRIGGERS, "decol_overlord_holds_releases")),
                         "decol_overlord_decides = yes OR = { has_variable = decol_overlord_asked "
                         "has_variable = decol_overlord_forbade }")


class ButtonTests(unittest.TestCase):
    # The state test each decision's own pick adds (colonial_empire_effect_*).
    BUTTONS = {"ce_release_colonial_territory": ("1", "is_decolonization_eligible_state",
                                                 "colonial_empire_effect_release_territory"),
               "ce_planned_decolonization": ("2", "is_decolonization_eligible_state",
                                             "colonial_empire_effect_planned_decolonization"),
               "ce_round_table_conference": ("3", "colonial_state_round_table_ready",
                                             "colonial_empire_effect_round_table")}

    def test_each_button_asks_instead_of_opening(self):
        for button, (kind, ready, helper) in self.BUTTONS.items():
            with self.subTest(button=button):
                effect = _norm(_block(_def(BUTTONS, button), "effect"))
                self.assertEqual(effect, "if = { limit = { %s } decol_ask_overlord = { KIND = %s READY = %s } } "
                                         "else = { %s = yes }" % (DECIDES, kind, ready, helper))

    def test_each_button_weighs_zero_while_it_waits(self):
        # The two holds are the weight's last two terms, the civil war's last
        # (test_colonial_civil_war_hold.py), so no term after them lifts a zero.
        for button in self.BUTTONS:
            with self.subTest(button=button):
                chance = _norm(_block(_def(BUTTONS, button), "ai_chance"))
                self.assertTrue(chance.endswith(
                    "if = { limit = { decol_overlord_holds_releases = yes } multiply = 0 } "
                    "if = { limit = { %s } multiply = 0 }" % CIVIL_WAR), button)


class RequestTests(unittest.TestCase):
    def test_the_request_goes_to_the_overlord(self):
        ask = _norm(_def(EFFECTS, "decol_ask_overlord"))
        self.assertIn("set_variable = { name = decol_overlord_asked value = $KIND$ days = 60 }", ask)
        self.assertIn("save_scope_as = decol_asking_subject", ask)
        self.assertIn("ordered_scope_state = { limit = { is_decolonization_eligible_state = yes $READY$ = yes } "
                      "order_by = state_population max = 1 save_scope_as = decol_asked_state }", ask)
        # The pick reads no variable the effect has just written (tooltip_walk_variable_audit).
        self.assertNotIn("var:decol_overlord_asked", ask)
        self.assertIn("overlord = { trigger_event = { id = decolonization_events.405 popup = yes } }", ask)
        # No colony left to name: no request, and no hold.
        self.assertIn("else = { remove_variable = decol_overlord_asked }", ask)

    def test_allowed_opens_the_decision_it_asked_for(self):
        allow = _norm(_def(EFFECTS, "decol_overlord_allow"))
        for kind, possible, helper in (("2", "colonial_empire_possible_planned_decolonization",
                                        "colonial_empire_effect_planned_decolonization"),
                                       ("3", "colonial_empire_possible_round_table",
                                        "colonial_empire_effect_round_table"),
                                       ("1", "colonial_empire_possible_release_territory",
                                        "colonial_empire_effect_release_territory")):
            with self.subTest(kind=kind):
                self.assertIn("limit = { var:decol_overlord_asked ?= %s %s = yes } remove_variable = "
                              "decol_overlord_asked %s = yes" % (kind, possible, helper), allow)

    def test_forbidden_costs_the_subject_and_waits_two_years(self):
        forbid = _norm(_def(EFFECTS, "decol_overlord_forbid"))
        self.assertIn("set_variable = { name = decol_overlord_forbade days = 730 }", forbid)
        self.assertIn("add_modifier = { name = decol_release_forbidden_modifier days = normal_modifier_time "
                      "is_decaying = yes }", forbid)
        self.assertIn("if = { limit = { has_journal_entry = je_colonial_empire } add_modifier = { name = "
                      "colonial_stability_negative_event days = 150 } }", forbid)
        modifiers = _read("common", "static_modifiers", "extra_modifiers.txt")
        self.assertIn("country_liberty_desire_add = 0.10", _def(modifiers, "decol_release_forbidden_modifier"))

    def test_the_event_allows_by_default(self):
        event = _def(EVENTS, "decolonization_events.405")
        options = dict(_options(event))
        self.assertIn("default_option = yes", options["decolonization_events.405.a"])
        self.assertIn("scope:decol_asking_subject = { decol_overlord_allow = yes }",
                      _norm(options["decolonization_events.405.a"]))
        self.assertIn("scope:decol_asking_subject = { decol_overlord_forbid = yes }",
                      _norm(options["decolonization_events.405.b"]))
        self.assertIn('event_image = { texture = "gfx/event_pictures/colonial_flag_lowering.dds" }', event)


class EventOptionTests(unittest.TestCase):
    def _events(self):
        for m in re.finditer(r"^(decolonization_events\.\d+)\s*=\s*\{", EVENTS, re.M):
            yield m.group(1), EVENTS[m.end():_close(EVENTS, m.end() - 1)]

    def test_every_held_release_reads_who_decides_too(self):
        held = set()
        for _, body in self._events():
            for name, option in _options(body):
                chance = _norm(_block(option, "ai_chance")) if "ai_chance" in option else ""
                if chance.endswith("modifier = { trigger = { %s } factor = 0 }" % CIVIL_WAR):
                    held.add(name)
                    self.assertTrue(chance.endswith("modifier = { trigger = { %s } factor = 0 } modifier = { "
                                                    "trigger = { %s } factor = 0 }" % (DECIDES, CIVIL_WAR)), name)
        for name in ("1.c", "1.d_neo", "3.a", "3.c", "9.c", "9.e", "13.a", "13.c", "75.a"):
            self.assertIn("decolonization_events." + name, held)

    def test_13_leaves_its_declaration_to_70(self):
        trigger = _norm(_block(_def(EVENTS, "decolonization_events.13"), "trigger"))
        self.assertIn("OR = { decol_iw_bar_below_40 = no decol_overlord_decides = no }", trigger)


class DeclarationTests(unittest.TestCase):
    def test_70_goes_to_the_overlord(self):
        options = dict(_options(_def(EVENTS, "decolonization_events.70")))
        for letter, effect in (("a", "decol_iw_choice_concede"), ("b", "decol_iw_choice_negotiate"),
                               ("c", "decol_iw_choice_fight")):
            with self.subTest(option=letter):
                option = _norm(options["decolonization_events.70." + letter])
                self.assertTrue(_norm(_block(option, "ai_chance")).endswith(
                    "modifier = { trigger = { %s } factor = 0 }" % DECIDES))
                self.assertTrue(option.endswith("%s = yes" % effect))
        await_ = _norm(options["decolonization_events.70.e"])
        self.assertEqual(await_, "name = decolonization_events.70.e trigger = { %s } ai_chance = { base = 100 } "
                                 "decol_iw_ask_overlord = yes" % DECIDES)
        ask = _norm(_def(WAR_EFFECTS, "decol_iw_ask_overlord"))
        self.assertEqual(ask, "save_scope_as = decol_iw_subject set_variable = { name = decol_offer_pending days = 30 } "
                              "overlord = { trigger_event = { id = decolonization_events.406 popup = yes } }")

    def test_each_answer_ends_the_lock(self):
        for effect in ("decol_iw_choice_concede", "decol_iw_choice_negotiate", "decol_iw_choice_fight"):
            with self.subTest(effect=effect):
                self.assertTrue(_norm(_def(WAR_EFFECTS, effect)).endswith("decol_iw_after_choice = yes"))

    def test_the_overlord_answers_with_the_same_effects(self):
        event = _def(EVENTS, "decolonization_events.406")
        options = dict(_options(event))
        for letter, effect in (("a", "decol_iw_choice_concede"), ("b", "decol_iw_choice_negotiate"),
                               ("c", "decol_iw_choice_fight")):
            with self.subTest(option=letter):
                option = _norm(options["decolonization_events.406." + letter])
                self.assertIn("custom_tooltip = decolonization_events.406.%s_tt" % letter, option)
                self.assertIn("hidden_effect = { scope:decol_iw_subject = { %s = yes } }" % effect, option)
        self.assertIn("default_option = yes", options["decolonization_events.406.a"])
        self.assertIn("scope:decol_iw_subject = { decol_iw_has_free_slot = yes }",
                      _norm(_block(options["decolonization_events.406.c"], "trigger")))


class ContagionTests(unittest.TestCase):
    def test_the_overlord_is_spared(self):
        contagion = _norm(_block(_def(EFFECTS, "decol_path_contagion"), "limit"))
        self.assertIn("NOT = { any_subject_or_below = { this = scope:decolonizing_parent } }", contagion)


if __name__ == "__main__":
    unittest.main()
