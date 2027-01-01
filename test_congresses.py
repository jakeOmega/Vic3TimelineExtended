"""Congresses and the Berlin Conference (docs/systems/mod_systems/congresses.md).

Static checks: the switch ships off and the only hook reads it, this build changes
nothing a game keeps, the meeting knows nothing of Africa, and whatever the draft
sets it also clears.

Run: python3 test_congresses.py
"""
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))


def _read(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as handle:
        return re.sub(r"#[^\n\"]*(?=\n|$)", "", handle.read())


def _blocks(text):
    return {
        match.group(1): text[match.end():text.index("\n}", match.end())]
        for match in re.finditer(r"^(\w+) = \{", text, re.M)
    }


TRIGGERS = _blocks(_read("common", "scripted_triggers", "te_congress_triggers.txt"))
EFFECTS = _blocks(_read("common", "scripted_effects", "te_congress_effects.txt"))
ON_ACTIONS = _blocks(_read("common", "on_actions", "te_congress_on_actions.txt"))
VALUES_TEXT = _read("common", "script_values", "te_congress_values.txt")
ALL_EFFECTS = "\n".join(EFFECTS.values())


class TestSwitch(unittest.TestCase):
    def test_ships_off(self):
        self.assertEqual(TRIGGERS["te_bc_on"].split(), ["always", "=", "no"])

    def test_the_month_reads_the_switch_first(self):
        self.assertRegex(ON_ACTIONS["te_bc_month_on_action"], r"trigger = \{\s*te_bc_on = yes")

    def test_it_meets_once(self):
        self.assertIn("NOT = { has_global_variable = te_bc_held }", TRIGGERS["te_bc_ripe"])
        self.assertIn("set_global_variable = te_bc_held", EFFECTS["te_bc_draft"])


class TestLogOnly(unittest.TestCase):
    def test_no_effect_that_moves_anything(self):
        for name in ("set_state_owner", "add_claim", "remove_claim", "change_relations", "add_modifier",
                     "add_treasury", "trigger_event", "create_", "add_journal_entry", "set_relations", "add_prestige",
                     "set_owner", "post_notification"):
            self.assertNotIn(name, ALL_EFFECTS)


class TestMeeting(unittest.TestCase):
    def test_it_knows_nothing_of_africa(self):
        for source in (EFFECTS, TRIGGERS):
            for name, body in source.items():
                if name.startswith("te_cong_"):
                    code = re.sub(r'"[^"]*"', "", body)
                    self.assertNotRegex(code, r"te_bc_|saharan", name)


class TestClearing(unittest.TestCase):
    def test_all_it_sets_is_cleared(self):
        cleared = EFFECTS["te_bc_clear"]
        for kind in ("variable", "global_variable"):
            names = set(re.findall(r"\bset_%s = (?:\{ name = )?(\w+)" % kind, ALL_EFFECTS)) - {"te_bc_held"}
            self.assertTrue(names)
            for name in names:
                self.assertRegex(cleared, r"\bremove_%s = %s\b" % (kind, name))
            for name in re.findall(r"\badd_to_%s_list = \{ name = (\w+)" % kind, ALL_EFFECTS):
                self.assertRegex(cleared, r"\bclear_%s_list = %s\b" % (kind, name))

    def test_picks_take_one(self):
        for body in EFFECTS.values():
            for match in re.finditer(r"ordered_\w+ = \{", body):
                head = body[match.end():body.index("max =", match.end()) + 8]
                self.assertEqual(head.count("ordered_"), 0)


class TestFigures(unittest.TestCase):
    def test_every_figure_named_exists(self):
        defined = set(re.findall(r"^(te_\w+) = ", VALUES_TEXT, re.M)) | set(TRIGGERS) | set(EFFECTS) | set(ON_ACTIONS)
        logged = re.findall(r"ScriptValue\('(\w+)'\)", ALL_EFFECTS)
        self.assertTrue(logged)
        self.assertEqual([name for name in logged if name not in defined], [])


if __name__ == "__main__":
    unittest.main()
