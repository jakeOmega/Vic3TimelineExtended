# -*- coding: utf-8 -*-
"""The Standing UN Force's war-goal strike (redesign phase 7, §0.12 ruling 4)
tells the goal a play opened with from the play's type: a play opens with the
war_goal its type names. un_force_has_strikeable_goal
(common/scripted_triggers/un_force_triggers.txt) therefore lists, by hand,
which play types open with which goal. A list that drifts from the plays
would strike a play's own opening goal (unproven to leave a working play) or
leave a later goal unstruck, both engine-silent. This test reads the play
types from vanilla_parsed/common/diplomatic_plays.json and the mod's
common/diplomatic_plays/, and checks every list against them, so a vanilla
patch that adds or changes a play fails here.

Run: python3 -m unittest test_un_force_play_types -v
"""

import collections
import glob
import json
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
TRIGGERS = os.path.join(REPO, "common", "scripted_triggers", "un_force_triggers.txt")
EFFECTS = os.path.join(REPO, "common", "scripted_effects", "un_force_effects.txt")
VALUES = os.path.join(REPO, "common", "script_values", "un_force_values.txt")
NOTICES = os.path.join(REPO, "localization", "english", "te_notifications_l_english.yml")

# Goals no play is listed for on purpose: a play that opens with one is never
# struck (every formable adds such a play), and the mandate's own goal.
NEVER_STRUCK = {"unification", "unification_leadership", "te_un_mandate_restore_state"}
# Goals only a subject can hold against its overlord; the struck actor is never
# a subject (un_teeth_war_goal_surcharge leaves subjects alone).
SUBJECT_ONLY = {"independence", "increase_autonomy"}
# Goals several plays open with, each struck unless the play is one of its own (un_force_play_opens_with_*).
SEVERAL = {"annex_country", "humiliation", "return_state"}
# The war goal types whose definition carries targets_enemy_subject (vanilla's
# common/war_goal_types/; none of the mod's): their goal targets the subject,
# not its overlord, so the Force reads them against each of the host's direct
# subjects too (#2138). test_un_mandate_play_scope.py keeps the same set.
SUBJECT_GOAL_TYPES = {"liberate_subject", "transfer_subject"}


def _strip(text):
    return re.sub(r"#[^\n]*", "", text)


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return _strip(f.read())


def _block(text, name):
    m = re.search(r"^" + re.escape(name) + r"\s*=\s*\{", text, re.M)
    if m is None:
        raise AssertionError(f"{name} not found")
    depth, i = 0, m.end() - 1
    for j in range(i, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
    raise AssertionError(f"{name} unbalanced")


def _squash(text):
    return re.sub(r"\s+", " ", text)


def _opening_goals():
    """{play type: the war goal it opens with}, the mod's over vanilla's."""
    with open(os.path.join(REPO, "vanilla_parsed", "common", "diplomatic_plays.json"), encoding="utf-8") as f:
        vanilla = json.load(f)
    plays = {}
    for name, entry in vanilla.items():
        body = entry[1] if isinstance(entry, list) else entry
        if isinstance(body, dict) and "war_goal" in body:
            goal = body["war_goal"]
            plays[name] = goal[1] if isinstance(goal, list) else goal
    for path in sorted(glob.glob(os.path.join(REPO, "common", "diplomatic_plays", "*.txt"))):
        text = _read(path)
        for m in re.finditer(r"^(?:REPLACE:)?(\w+)\s*=\s*\{", text, re.M):
            goal = re.search(r"\bwar_goal\s*=\s*(\w+)", _block(text[m.start():].replace("REPLACE:", "", 1), m.group(1)))
            if goal:
                plays[m.group(1)] = goal.group(1)
    return plays


class PlayTypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plays = _opening_goals()
        cls.by_goal = collections.defaultdict(set)
        for play, goal in cls.plays.items():
            cls.by_goal[goal].add(play)
        triggers = _read(TRIGGERS)
        cls.strikeable = _block(triggers, "un_force_has_strikeable_goal")
        cls.one = re.findall(r"un_force_goal_strikeable = \{ TYPE = (\w+) PLAY = (\w+) \}", cls.strikeable)
        cls.one_on_subject = re.findall(r"un_force_goal_strikeable_on_subject = \{ TYPE = (\w+) PLAY = (\w+) \}",
                                        cls.strikeable)
        cls.held = set(re.findall(r"un_force_goal_held = \{ TYPE = (\w+) \}", cls.strikeable))
        cls.annexation = set(re.findall(r"is_diplomatic_play_type = (\w+)",
                                        _block(triggers, "un_force_play_opens_with_annexation")))
        cls.humiliation = set(re.findall(r"is_diplomatic_play_type = (\w+)",
                                         _block(triggers, "un_force_play_opens_with_humiliation")))
        # vanilla 1.15's dp_return_state_to_subject made return_state a goal of several plays
        cls.return_state = set(re.findall(r"is_diplomatic_play_type = (\w+)",
                                          _block(triggers, "un_force_play_opens_with_return_state")))

    def test_the_plays_were_read(self):
        self.assertIn("dp_conquer_state", self.plays)
        self.assertEqual(self.plays["dp_te_un_mandate_restore_state"], "te_un_mandate_restore_state")

    def test_each_single_play_type_opens_with_its_goal_and_is_the_only_one(self):
        for goal, play in self.one:
            with self.subTest(goal=goal):
                self.assertEqual(self.by_goal[goal], {play})

    def test_the_annexation_and_humiliation_lists_are_every_play_that_opens_with_them(self):
        self.assertEqual(self.annexation, self.by_goal["annex_country"])
        self.assertEqual(self.humiliation, self.by_goal["humiliation"])
        self.assertEqual(self.return_state, self.by_goal["return_state"])
        self.assertTrue(SEVERAL <= self.held)

    def test_the_always_struck_goals_open_no_play(self):
        for goal in self.held - SEVERAL:
            with self.subTest(goal=goal):
                self.assertEqual(self.by_goal.get(goal, set()), set())

    def test_every_opening_goal_is_classified(self):
        listed = {goal for goal, _ in self.one} | self.held
        for goal in self.by_goal:
            with self.subTest(goal=goal):
                self.assertTrue(goal in listed or goal in NEVER_STRUCK | SUBJECT_ONLY, goal)

    def test_the_effect_strikes_the_same_goals(self):
        effects = _read(EFFECTS)
        one = set(re.findall(r"un_force_strike_goal_type = \{ TYPE = (\w+) PLAY = (\w+) \}", effects))
        self.assertEqual(one, set(self.one))
        held = set(re.findall(r"un_force_strike_goal = \{ TYPE = (\w+) \}", effects))
        self.assertEqual(held, self.held)
        on_subject = set(re.findall(r"un_force_strike_subject_goal_type = \{ TYPE = (\w+) PLAY = (\w+) \}", effects))
        self.assertEqual(on_subject, set(self.one_on_subject))

    def test_every_struck_goal_that_targets_a_subject_is_read_on_the_hosts_subjects(self):
        # #2138: a liberate_subject or transfer_subject goal targets one of the host's subjects, so the read
        # against the play's target alone never found it. Each is read both ways, with the same opening play.
        struck = {goal: play for goal, play in self.one}
        expected = {(goal, struck[goal]) for goal in SUBJECT_GOAL_TYPES if goal in struck}
        self.assertEqual(expected, {("liberate_subject", "dp_liberate_subject"),
                                    ("transfer_subject", "dp_transfer_subject")})
        self.assertEqual(set(self.one_on_subject), expected)

    def test_the_subject_read_walks_the_targets_direct_subjects(self):
        triggers = _read(TRIGGERS)
        self.assertEqual(_squash(_block(triggers, "un_force_goal_strikeable_on_subject")),
                         "{ NOT = { is_diplomatic_play_type = $PLAY$ } un_force_goal_held_on_subject = { TYPE = $TYPE$ } }")
        self.assertEqual(_squash(_block(triggers, "un_force_goal_held_on_subject")),
                         "{ has_play_goal = $TYPE$ target ?= { any_direct_subject = { "
                         "save_temporary_scope_as = un_fgs_subject_t scope:actor = { "
                         "play_participant_has_war_goal_of_type_against = { type = $TYPE$ "
                         "target = scope:un_fgs_subject_t } } } } }")

    def test_the_subject_goal_types_are_every_one_that_targets_a_subject(self):
        # vanilla_parsed has no war_goal_types, so the set is kept by hand: the mod defines none with
        # targets_enemy_subject, and the UN mandate's test keeps the same set.
        for path in glob.glob(os.path.join(REPO, "common", "war_goal_types", "*.txt")):
            with self.subTest(path=os.path.basename(path)):
                self.assertNotIn("targets_enemy_subject", _read(path))
        import test_un_mandate_play_scope
        self.assertEqual(SUBJECT_GOAL_TYPES, test_un_mandate_play_scope.SUBJECT_GOAL_TYPES)



class StrikeLoopTests(unittest.TestCase):
    """remove_war_goal takes the initiator's first goal of a type, whatever it
    targets, so one call per type left a second goal of the type against the
    host, and every goal against it when one against the host's ally came first
    (#1892). The strike repeats the call while one against the host is left."""

    @classmethod
    def setUpClass(cls):
        effects = _read(EFFECTS)
        cls.effects = _squash(effects)
        cls.typed = _squash(_block(effects, "un_force_strike_goal_type"))
        cls.goal = _squash(_block(effects, "un_force_strike_goal"))
        cls.on_subject = _squash(_block(effects, "un_force_strike_subject_goal_type"))

    def test_a_typed_strike_skips_the_play_it_opens_and_loops_like_the_rest(self):
        self.assertIn("if = { limit = { NOT = { is_diplomatic_play_type = $PLAY$ } } "
                      "un_force_strike_goal = { TYPE = $TYPE$ } }", self.typed)
        self.assertNotIn("remove_war_goal", self.typed)

    def test_the_strike_repeats_while_a_goal_against_the_host_is_left(self):
        held = "un_force_goal_held_against = { TYPE = $TYPE$ TARGET = scope:un_force_strike_target }"
        self.assertIn("if = { limit = { " + held + " }", self.goal)
        self.assertIn("while = { count = 30 if = { limit = { " + held + " } "
                      "remove_war_goal = { who = scope:actor type = $TYPE$ }", self.goal)
        self.assertEqual(_squash(_block(_read(TRIGGERS), "un_force_goal_held_against")),
                         "{ has_play_goal = $TYPE$ scope:actor = { "
                         "play_participant_has_war_goal_of_type_against = { type = $TYPE$ target = $TARGET$ } } }")

    def test_the_subject_strike_loops_over_the_hosts_subjects_and_puts_the_host_back(self):
        # #2138: each subject in turn is the strike target, then the host again for the types after it.
        self.assertEqual(self.on_subject,
                         "{ if = { limit = { NOT = { is_diplomatic_play_type = $PLAY$ } } "
                         "save_temporary_scope_as = un_force_strike_play "
                         "scope:un_force_protected = { every_direct_subject = { "
                         "save_temporary_scope_as = un_force_strike_target "
                         "scope:un_force_strike_play = { un_force_strike_goal = { TYPE = $TYPE$ } } } } "
                         "scope:un_force_protected = { save_temporary_scope_as = un_force_strike_target } } }")
        self.assertNotIn("remove_war_goal", self.on_subject)

    def test_the_protected_country_is_saved_before_any_strike(self):
        # un_strike_goals_self_check reads the play test against it after the loop.
        strikes = self.effects[self.effects.index("un_force_strike_war_goals = {"):]
        self.assertLess(strikes.index("target ?= { save_scope_as = un_force_protected }"),
                        strikes.index("scope:un_force_protected = { save_temporary_scope_as = un_force_strike_target }"))
        self.assertLess(strikes.index("scope:un_force_protected = { save_temporary_scope_as = un_force_strike_target }"),
                        strikes.index("un_force_strike_goal_type = {"))

    def test_the_collateral_gets_its_surcharge_back_after_a_clean_loop(self):
        # #1896: a goal against another country that the loop took had paid the
        # doubled surcharge; without the refund an AI re-adding it paid each time.
        loop_end = self.goal.index("un_strike_chk_calls add = 1 } } } }")
        refund = self.goal.index("change_infamy = { value = un_force_collateral_refund_value multiply = -1 }")
        check = self.goal.index("un_strike_goals_self_check")
        self.assertLess(loop_end, refund)
        self.assertLess(refund, check, "the self-check drops the count the refund reads")
        self.assertIn("scope:actor = { if = { limit = { var:un_strike_chk_calls > 1 "
                      "un_strike_goals_loop_clean = { TYPE = $TYPE$ TARGET = scope:un_force_strike_target } } "
                      "change_infamy", self.goal)
        self.assertEqual(self.effects.count("change_infamy"), 1)

    def test_the_refund_is_the_doubled_surcharge_for_each_call_but_one(self):
        value = _squash(_block(_read(VALUES), "un_force_collateral_refund_value"))
        self.assertEqual(value, "{ value = var:un_strike_chk_calls subtract = 1 "
                                "multiply = un_war_surcharge_value multiply = 2 min = 0 }")

    def test_the_notice_says_the_infamy_comes_back(self):
        with open(NOTICES, encoding="utf-8-sig") as f:
            line = next(x for x in f if x.lstrip().startswith("notification_un_force_war_goal_struck_notice_desc:"))
        self.assertIn("may have gone with them, and if so the [concept_infamy] we paid for it has been returned", line)

    def test_no_call_outside_the_loop(self):
        self.assertEqual(self.effects.count("remove_war_goal"), 1)

    def test_the_loop_is_counted_for_the_self_check(self):
        order = [self.goal.index(x) for x in (
            "scope:actor = { set_variable = { name = un_strike_chk_calls value = 0 } }",
            "while = {",
            "remove_war_goal",
            "scope:actor = { change_variable = { name = un_strike_chk_calls add = 1 } }",
            "un_strike_goals_self_check = { STRIKE = force TYPE = $TYPE$ TARGET = scope:un_force_strike_target }")]
        self.assertEqual(order, sorted(order))


if __name__ == "__main__":
    unittest.main()
