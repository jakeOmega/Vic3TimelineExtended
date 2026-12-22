"""The break with the old church exiles the Devout's leader and agitators, but not the state's own offices.

The `create_new_religion` effect once exiled every Devout character, a Devout ruler,
heir, general or admiral included (#2882). `te_cr_break_with_clergy` exiles the leader
and the agitators, and excludes those four and the faith's own prophet.

No game install needed.
"""
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
EFFECTS = os.path.join(
    REPO, "common", "scripted_effects", "te_custom_religion_effects.txt")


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
        with open(EFFECTS, encoding="utf-8-sig") as fh:
            text = re.sub(r"#[^\n]*", "", fh.read())
        effect = _block(text, re.search(r"^te_cr_break_with_clergy = ", text, re.M).start())
        self.assertEqual(effect.count("exile_character"), 1)
        iterator = _block(effect, effect.index("every_scope_character = "))
        self.assertIn("exile_character = yes", iterator)
        limit = _block(iterator, iterator.index("limit = "))
        self.assertIn("interest_group = ROOT.ig:ig_devout", limit)
        self.assertIn("has_role_of_type = agitator", _block(limit, limit.index("OR = ")))
        spared = _block(limit, limit.index("NOR = "))
        for line in ("is_ruler_of_own_country = yes", "is_heir_of_own_country = yes",
                     "has_role_of_type = general", "has_role_of_type = admiral",
                     "has_variable = te_cr_prophet"):
            self.assertIn(line, spared)


if __name__ == "__main__":
    unittest.main()
