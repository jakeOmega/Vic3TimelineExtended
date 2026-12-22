"""Founding a custom religion exiles the Devout, but not the state's own offices.

The `create_new_religion` button exiled every Devout character, a Devout ruler,
heir, general or admiral included. The exile's limit now excludes those four.

No game install needed.
"""
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
BUTTONS = os.path.join(
    REPO, "common", "scripted_buttons", "timeline_extended_scripted_buttons.txt")


def _block(text, start):
    """The balanced block whose opening brace is the first one after `start`."""
    depth = 0
    for i in range(text.index("{", start), len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    raise AssertionError("unbalanced block")


class ExileSparesOfficesTests(unittest.TestCase):
    def test_ruler_heir_and_commanders_stay(self):
        with open(BUTTONS, encoding="utf-8-sig") as fh:
            text = re.sub(r"#[^\n]*", "", fh.read())
        button = _block(text, re.search(r"^create_new_religion = ", text, re.M).start())
        self.assertEqual(button.count("exile_character"), 1)
        iterator = _block(button, button.index("every_scope_character = "))
        self.assertIn("exile_character = yes", iterator)
        limit = _block(iterator, iterator.index("limit = "))
        self.assertIn("interest_group = ROOT.ig:ig_devout", limit)
        spared = _block(limit, limit.index("NOR = "))
        for line in ("is_ruler_of_own_country = yes", "is_heir_of_own_country = yes",
                     "has_role_of_type = general", "has_role_of_type = admiral"):
            self.assertIn(line, spared)


if __name__ == "__main__":
    unittest.main()
