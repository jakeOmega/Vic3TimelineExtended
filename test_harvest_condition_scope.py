"""has_harvest_condition is asked of a state region, never of a state.

The trigger takes a state region. Asked of a state it logs "Wrong scope for trigger" and reads false, so whatever it
gates never happens: heat and storms never cut a power grid's lines, and a 2026 test game logged 1,372 errors
(te_grid_weather_effect, 2026-12-31). Every use in the mod must sit directly inside a `state_region` scope, with
nothing but AND, OR, NOT and the like between.

Run: python3 -m unittest test_harvest_condition_scope -v
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRIGGER = "has_harvest_condition"
LOGIC = {"AND", "OR", "NOT", "NOR", "NAND", "limit", "trigger", "hidden_trigger", "custom_tooltip", "trigger_if",
         "trigger_else_if", "trigger_else"}
_TOKEN = re.compile(r'"[^"\n]*"|#[^\n]*|[{}]|[^\s{}=<>?!"#]+|[=<>?!]+')


def scopes(text):
    """(line, scope) of each use: the nearest enclosing block that isn't plain logic."""
    stack, last, found = [], "", []
    for match in _TOKEN.finditer(text):
        token = match.group()
        if token[0] in "#=<>?!":
            continue
        if token == "{":
            stack.append(last)
        elif token == "}":
            stack.pop()
        elif token == TRIGGER:
            scope = next((name for name in reversed(stack) if name not in LOGIC), "")
            found.append((text.count("\n", 0, match.start()) + 1, scope))
        last = token
    return found


class HarvestConditionScopeTest(unittest.TestCase):
    def test_every_use_is_in_a_state_region(self):
        seen, wrong = 0, []
        for folder in ("common", "events", "companions"):
            for path in sorted((ROOT / folder).rglob("*.txt")):
                text = path.read_text(encoding="utf-8-sig", errors="replace")
                if TRIGGER not in text:
                    continue
                for line, scope in scopes(text):
                    seen += 1
                    if scope.split(".")[-1] != "state_region" and not scope.startswith("s:"):
                        wrong.append(f"{path.relative_to(ROOT)}:{line} is read in `{scope}`")
        self.assertGreater(seen, 0)
        self.assertEqual(wrong, [], "wrap it in state_region = { ... }")

    def test_the_check_catches_a_state_scope(self):
        bad = "x = { if = { limit = { OR = { has_harvest_condition = heatwave } } } }"
        good = "x = { limit = { ROOT.state_region = { OR = { has_harvest_condition = heatwave } } } }"
        self.assertEqual(scopes(bad), [(1, "if")])
        self.assertEqual(scopes(good), [(1, "ROOT.state_region")])


if __name__ == "__main__":
    unittest.main()
