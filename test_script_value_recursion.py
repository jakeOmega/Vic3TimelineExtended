"""No script value may reach itself through the values it reads.

A script value that names itself, directly or through a chain of other script
values, recurses until the game's stack overflows: EXCEPTION_STACK_OVERFLOW,
no log line. te_np_fric_mood read itself in its dead zone and crashed the game
the moment the National Politics tab drew it (2026-12-10).
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPT_VALUES = ROOT / "common" / "script_values"

# Words in a value's body that name a variable, a saved scope or a modifier, not
# a script value: a variable may share a script value's name.
_NOT_A_READ = re.compile(
    r"(?:\b(?:var|local_var|global_var|scope)\s*:\s*|"
    r"\b(?:has_variable|has_local_variable|has_global_variable|name)\s*=\s*)\w+"
)
_TOP = re.compile(r"^(\w+)\s*=\s*\{", re.M)
_WORD = re.compile(r"\b(\w+)\b")


def _strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def parse_bodies(text):
    """Each top-level block's name and body (the text between its braces)."""
    text = _strip_comments(text)
    bodies = {}
    for m in _TOP.finditer(text):
        i, depth = m.end(), 1
        while depth and i < len(text):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
            i += 1
        bodies[m.group(1)] = text[m.end():i - 1]
    return bodies


def find_cycles(bodies):
    """Every cycle of script values reading script values, each once."""
    names = set(bodies)
    reads = {
        k: set(_WORD.findall(_NOT_A_READ.sub("", body))) & names
        for k, body in bodies.items()
    }
    state, cycles = {}, []

    def visit(name, path):
        if state.get(name) == 1:
            cycles.append(path[path.index(name):] + [name])
            return
        if state.get(name) == 2:
            return
        state[name] = 1
        for other in sorted(reads[name]):
            visit(other, path + [name])
        state[name] = 2

    old = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old, 100000))
    try:
        for name in sorted(bodies):
            visit(name, [])
    finally:
        sys.setrecursionlimit(old)
    return cycles


class FindCyclesTests(unittest.TestCase):
    def test_a_value_that_reads_itself(self):
        bodies = parse_bodies("a = {\n\tvalue = 1\n\tif = { limit = { a > 0 } value = 0 }\n}\n")
        self.assertEqual(find_cycles(bodies), [["a", "a"]])

    def test_a_chain_back_to_its_start(self):
        bodies = parse_bodies("a = { value = b }\nb = { value = c }\nc = { add = a }\n")
        self.assertEqual(find_cycles(bodies), [["a", "b", "c", "a"]])

    def test_a_variable_of_the_same_name_is_not_a_read(self):
        text = ("a = { value = 0 if = { limit = { has_variable = a } value = var:a } }\n"
                "b = { value = scope:b }\n"
                "c = { value = 1 } # c = { value = c }\n")
        self.assertEqual(find_cycles(parse_bodies(text)), [])

    def test_the_dead_zone_split_in_two(self):
        text = ("raw = { value = 0 add = x }\n"
                "mood = { value = raw if = { limit = { raw < 1 } value = 0 } }\n")
        self.assertEqual(find_cycles(parse_bodies(text)), [])


class ModScriptValuesTest(unittest.TestCase):
    def test_no_script_value_reaches_itself(self):
        bodies = {}
        for path in sorted(SCRIPT_VALUES.glob("*.txt")):
            bodies.update(parse_bodies(path.read_text(encoding="utf-8-sig", errors="replace")))
        self.assertGreater(len(bodies), 1000)
        cycles = find_cycles(bodies)
        self.assertEqual(
            cycles, [],
            "These script values read themselves and would overflow the game's "
            "stack (a crash with no log line): "
            + "; ".join(" -> ".join(c) for c in cycles),
        )


if __name__ == "__main__":
    unittest.main()
