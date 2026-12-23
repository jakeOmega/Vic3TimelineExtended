"""`var:x = { value = ... }` in a trigger opens the variable's scope and is always true; it does not compare
(docs/guides/scripting_best_practices.md). Compare with >= and <=, or against a variable that holds the figure."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOKEN = re.compile(r'#[^\n]*|"[^"\n]*"|[{}]|[<>!?]=|[=<>]|[^\s{}=<>!?#"]+|\n')
MATH = {"value", "add", "subtract", "multiply", "divide", "min", "max", "modulo"}
LINK = re.compile(r"(^|\.)(var|global_var|local_var):[\w$]+$")
TRIGGER = {"limit", "trigger", "possible", "potential", "visible", "is_shown", "is_valid", "filter", "trigger_if",
           "trigger_else_if", "trigger_else"}
VALUE = MATH | {"multiplier", "ai_value", "weight", "modifier"}
EFFECT = {"if", "else_if", "else", "effect", "immediate", "option"}


def always_true(text, all_triggers=False):
    """(line, left side) of every such block that stands where a trigger is read."""
    tokens, line = [], 1
    for match in TOKEN.finditer(text):
        token = match.group(0)
        if token == "\n":
            line += 1
        elif token[0] != "#":
            tokens.append((token, line))
    found, stack = [], []
    for i, (token, at) in enumerate(tokens):
        if token == "{":
            key = tokens[i - 2][0] if i >= 2 and tokens[i - 1][0] in ("=", "?=") else ""
            ahead = [t for t, _ in tokens[i + 1:i + 3]]
            if LINK.search(key) and len(ahead) == 2 and ahead[0] in MATH and ahead[1] == "=":
                nearest = next((k for k in reversed(stack) if k in TRIGGER | VALUE | EFFECT), None)
                if nearest in TRIGGER or (nearest is None and all_triggers):
                    found.append((at, key))
            stack.append(key)
        elif token == "}" and stack:
            stack.pop()
    return found


class VarEqualsValueBlockTest(unittest.TestCase):
    def test_the_scan_sees_the_form(self):
        bad = "x = { if = { limit = {\n var:a = {\n value = 5 } } } }"
        self.assertEqual(always_true(bad), [(2, "var:a")])
        self.assertEqual(always_true(bad.replace("var:a =", "var:a >=")), [])
        self.assertEqual(always_true("v = { if = { limit = { exists = var:a } var:a = { add = b } } }"), [])
        self.assertEqual(always_true("t = { global_var:a.var:b = { value = 5 } }", True), [(1, "global_var:a.var:b")])

    def test_no_trigger_in_the_mod_uses_it(self):
        bad = []
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("*.txt")):
                text = path.read_text(encoding="utf-8-sig")
                bad += [f"{path.relative_to(ROOT)}:{at} {key}"
                        for at, key in always_true(text, "scripted_triggers" in path.parts)]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
