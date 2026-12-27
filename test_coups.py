"""Coups and Recognition (docs/systems/mod_systems/coups_recognition.md).

Static checks on the script: the switch ships off and every way in reads it, an
army coup runs through the base game's own, one place sets the refusal's modifier,
the AI's two scores leave room for asking, and the texts give the script's figures.

Run: python3 test_coups.py
"""
import glob
import os
import re
import unittest
from itertools import combinations

REPO = os.path.dirname(os.path.abspath(__file__))


def _read(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as handle:
        return re.sub(r"#[^\n\"]*(?=\n|$)", "", handle.read())


def _blocks(text):
    """Top-level `name = { ... }` bodies and `name = value` lines."""
    found = {}
    for match in re.finditer(r"^([\w.]+) = (\{)?", text, re.M):
        if not match.group(2):
            found[match.group(1)] = text[match.end():].split("\n", 1)[0].strip()
            continue
        found[match.group(1)] = text[match.end():text.index("\n}", match.end())]
    return found


TRIGGERS = _blocks(_read("common", "scripted_triggers", "te_coups_triggers.txt"))
VALUES = _blocks(_read("common", "script_values", "te_coups_values.txt"))
EFFECTS = _blocks(_read("common", "scripted_effects", "te_coups_effects.txt"))
ON_ACTIONS = _blocks(_read("common", "on_actions", "te_coups_on_actions.txt"))
ACTIONS = _blocks(_read("common", "diplomatic_actions", "te_coups_actions.txt"))
EVENTS = _blocks(_read("events", "te_coups_events.txt"))


def _loc(key):
    for path in glob.glob(os.path.join(REPO, "localization", "english", "*.yml")):
        with open(path, encoding="utf-8-sig") as handle:
            match = re.search(rf'^ {key}:\d* "(.*)"', handle.read(), re.M)
        if match:
            return match.group(1)
    raise KeyError(key)


class TestSwitch(unittest.TestCase):
    def test_ships_off(self):
        self.assertEqual(TRIGGERS["te_coup_on"].split(), ["always", "=", "no"])

    def test_every_way_in_reads_the_switch(self):
        self.assertIn("te_coup_on = yes", TRIGGERS["te_coup_may_start"])
        self.assertIn("te_coup_on = yes", TRIGGERS["te_rec_in_question"])
        self.assertRegex(EFFECTS["te_rec_open"], r"^\s*if = \{\s*limit = \{ te_coup_on = yes \}")
        self.assertRegex(ON_ACTIONS["te_coup_monthly"], r"trigger = \{ te_coup_may_start = yes")
        self.assertRegex(ON_ACTIONS["te_rec_monthly"], r"trigger = \{\s*te_coup_on = yes")
        self.assertIn("te_coup_on = yes", ACTIONS["te_rec_refuse_action"].split("potential")[0])
        self.assertIn("te_rec_in_question = yes", ACTIONS["te_rec_ask_action"].split("potential")[0])

    def test_the_covert_hook_reads_it(self):
        self.assertRegex(_read("common", "scripted_effects", "covert_warfare_effects.txt"),
                         r"limit = \{ te_coup_on = yes \}\s*set_variable = \{ name = te_coup_paid value = ROOT days = 45 \}")


class TestCoup(unittest.TestCase):
    def test_the_base_games_waits_hold(self):
        # create_coup_from_character removes the cooldown, so it must be read first.
        for name in ("je_ip4_coup", "coup_event_active", "coup_cooldown_var", "coup_immunity"):
            self.assertIn(name, TRIGGERS["te_coup_may_start"])

    def test_it_is_the_base_games_coup(self):
        self.assertIn("create_coup_from_character", EFFECTS["te_coup_begin"])

    def test_every_reason_has_a_chance_a_pick_and_a_text(self):
        reasons = re.findall(r"^\t\t(\w+ = [\w]+)$", TRIGGERS["te_coup_has_reason"], re.M)
        self.assertEqual(len(reasons), 5)
        for reason in reasons:
            self.assertIn(f"limit = {{ {reason} }}", VALUES["te_coup_chance"])
            self.assertIn(f"trigger = {{ {reason} }}", EFFECTS["te_coup_begin"])
        self.assertEqual(sorted(re.findall(r"name = te_coup_reason value = (\d)", EFFECTS["te_coup_begin"])),
                         ["1", "2", "3", "4", "5"])
        self.assertEqual(len(re.findall(r"desc = te_coup\.1\.d_", EVENTS["te_coup.1"])), 5)

    def test_the_text_gives_the_chance(self):
        self.assertIn("5% a month to move, up to 15%", _loc("concept_te_army_coup_desc"))
        self.assertRegex(VALUES["te_coup_chance"], r"max = 15\b")
        self.assertEqual(set(re.findall(r"add = (\d+)", VALUES["te_coup_chance"])), {"5"})


class TestRecognition(unittest.TestCase):
    def test_one_place_sets_the_modifier(self):
        count = 0
        for folder in ("common", "events"):
            for path in glob.glob(os.path.join(REPO, folder, "**", "*.txt"), recursive=True):
                with open(path, encoding="utf-8-sig") as handle:
                    count += len(re.findall(r"add_modifier = \{\s*name = te_rec_refused\b", handle.read()))
        self.assertEqual(count, 1)
        self.assertIn("months = 2", EFFECTS["te_rec_refresh"])

    def test_a_single_party_state_does_not_miss_the_vote(self):
        self.assertIn("NOT = { has_law_or_variant = law_type:law_single_party_state }", TRIGGERS["te_rec_misses_vote"])

    def test_no_forced_year(self):
        # A forced pact outlives its requirements.
        self.assertNotIn("forced_duration", ACTIONS["te_rec_refuse_action"])

    def test_every_ending_settles(self):
        for ending in ("manual_break_effect", "auto_break_effect"):
            self.assertIn("name = te_rec_settled target = ROOT", ACTIONS["te_rec_refuse_action"].split(ending)[1])
        self.assertIn("name = te_rec_settled target = scope:target_country", ACTIONS["te_rec_ask_action"])

    def test_the_text_gives_the_figures(self):
        text = _loc("concept_te_new_government_desc")
        for part in ("great power: 3", "major power: 2", "country: 1, and 3 for all", "10 at most", "5 at most"):
            self.assertIn(part, text)
        self.assertRegex(VALUES["te_rec_points"], r"max = 10\b[\s\S]*max = 5\b")
        self.assertRegex(VALUES["te_rec_small_refusals"], r"max = 3\b")


class TestAI(unittest.TestCase):
    CAUSES = ("te_rec_on_bad_terms", "te_rec_other_camp", "te_rec_misses_vote", "te_rec_owed_property")
    HALF = "te_rec_backs_other_half"

    def _weight(self, body, trigger):
        return int(re.search(trigger + r" = [\s\S]*?(?:add|value) = (-?\d+)", body).group(1))

    def setUp(self):
        wish = VALUES["te_rec_wish"]
        accept = ACTIONS["te_rec_ask_action"].split("accept_score")[1]
        self.wish = {c: self._weight(wish, c) for c in (*self.CAUSES, self.HALF)}
        self.accept = {c: self._weight(accept, c) for c in (*self.CAUSES, self.HALF)}
        self.wish_base = int(re.search(r"value = (-?\d+)", wish).group(1))
        self.accept_base = int(re.search(r"value = (\d\d+)", accept).group(1))
        self.lift = int(VALUES["te_rec_lift_below"])

    def test_two_causes_refuse_and_one_does_not(self):
        for cause in self.CAUSES:
            self.assertLessEqual(self.wish_base + self.wish[cause], 0, cause)
        for pair in combinations(self.CAUSES, 2):
            self.assertGreater(self.wish_base + sum(self.wish[c] for c in pair), 0, pair)
        self.assertGreater(self.wish_base + self.wish[self.HALF], 0)
        self.assertLess(self.wish_base, self.lift)

    def test_asking_works_against_two_causes_only(self):
        for pair in combinations(self.CAUSES, 2):
            self.assertGreater(self.accept_base + sum(self.accept[c] for c in pair), 0, pair)
        for three in combinations(self.CAUSES, 3):
            self.assertLessEqual(self.accept_base + sum(self.accept[c] for c in three), 0, three)
        self.assertLess(self.accept_base + self.accept[self.HALF], 0)


if __name__ == "__main__":
    unittest.main()
