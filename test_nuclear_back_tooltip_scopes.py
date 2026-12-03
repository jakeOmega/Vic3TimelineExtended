"""The World Crises Back button's tooltip reads no scope saved inside a hidden_trigger.

`nd_can_back_crisis` used to save the backer and the issuer as temporary
scopes inside a `hidden_trigger` and read them in the `custom_tooltip` clauses
after it. Plain evaluation (the button's `enabled`) kept them; the pass that
builds the button's tooltip (`ScriptedGui.IsValidTooltip`) did not. With the
cursor on Back, the game logged four script errors a frame ("Undefined event
target 'nd_bk_backer'", 27,089 lines in 148 seconds) and listed the met line
"They are under a nuclear threat from another country" as unmet, while every
clause guarded by `exists = scope:nd_bk_issuer` passed without being judged
(QA run 20261203T020753Z, 1.15.3; #2320; scripting_best_practices.md § "A
Temporary Scope Saved Inside `hidden_trigger` Is Gone When the Engine Builds
the Trigger's Tooltip").

The trigger now takes the backer as `$BACKER$` and reaches the issuer through
`$TARGET$`'s `nd_crisis_opponent` in each clause.

Run: python3 -m pytest test_nuclear_back_tooltip_scopes.py -q
"""

import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser
from test_nuclear_deterrence import block, read, strip_comments

ROOT = Path(__file__).resolve().parent
TRIGGERS = ROOT / "common/scripted_triggers/nuclear_deterrence_triggers.txt"
SGUIS = ROOT / "common/scripted_guis/nuclear_deterrence_sguis.txt"
WEAPON_EVENTS = ROOT / "events/nuclear_weapon_events.txt"
SCRIPT_DIRS = ("common", "events")

_SAVE_KEYS = {"save_temporary_scope_as", "save_scope_as"}
_SCOPE_READ = re.compile(r"\bscope:(\w+)")


def hidden_saved_scope_reads(body):
    """Names of scopes that `body` reads outside every `hidden_trigger` while
    saving them only inside one. Such a read finds nothing when the engine
    builds the trigger's tooltip.

    `body` is script text (a trigger's body, an `is_valid` block). Walks its
    tokens with a stack of block keys, so a read or a save anywhere under a
    `hidden_trigger = { }` counts as inside it."""
    tokens = ParadoxFileParser().tokenize(body)
    stack = []
    saved_inside, saved_outside, read_outside = set(), set(), set()
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        nxt = tokens[i + 1] if i + 1 < len(tokens) else None
        after = tokens[i + 2] if i + 2 < len(tokens) else None
        hidden = "hidden_trigger" in stack
        if tok == "{":
            stack.append("")  # an anonymous block, as in a list
            i += 1
            continue
        if tok == "}":
            if stack:
                stack.pop()
            i += 1
            continue
        if tok in _SAVE_KEYS and nxt is not None and nxt.endswith("=") and after is not None:
            (saved_inside if hidden else saved_outside).add(after)
            i += 3
            continue
        if not hidden:
            read_outside.update(_SCOPE_READ.findall(tok))
        if nxt is not None and nxt.endswith("=") and after == "{":
            stack.append(tok)  # `scope:x = { … }` was read just above
            i += 3
            continue
        i += 1
    return read_outside & (saved_inside - saved_outside)


def calls_of(text, name):
    """Each `name = { … }` call in `text` that is not the definition (a line
    starting at column 0), as a dict of its arguments."""
    calls = []
    for m in re.finditer(r"\b" + re.escape(name) + r"\s*=\s*\{([^{}]*)\}", text):
        if m.start() == 0 or text[m.start() - 1] == "\n":
            continue
        calls.append(dict(re.findall(r"([A-Z_]+)\s*=\s*(\S+)", m.group(1))))
    return calls


class TestHiddenSavedScopeCheck(unittest.TestCase):
    """The checker itself, on the shape that broke and on its neighbours."""

    def test_flags_the_old_shape(self):
        old = """
            hidden_trigger = {
                save_temporary_scope_as = nd_bk_backer
                $TARGET$ = { var:nd_crisis_opponent ?= { save_temporary_scope_as = nd_bk_issuer } }
            }
            custom_tooltip = {
                text = x
                exists = scope:nd_bk_issuer
                NOT = { $TARGET$ = { nd_is_guaranteed_by = { GUARANTOR = scope:nd_bk_backer } } }
            }
        """
        self.assertEqual(hidden_saved_scope_reads(old), {"nd_bk_backer", "nd_bk_issuer"})

    def test_reads_inside_the_hidden_trigger_are_fine(self):
        body = """
            hidden_trigger = { save_temporary_scope_as = a  scope:a = { always = yes } }
            custom_tooltip = { text = x  always = yes }
        """
        self.assertEqual(hidden_saved_scope_reads(body), set())

    def test_a_scope_saved_outside_too_is_not_flagged(self):
        # Not this check's question: whether a save outside hidden_trigger
        # survives the tooltip's pass is unverified (#2320).
        body = """
            save_temporary_scope_as = a
            hidden_trigger = { save_temporary_scope_as = a }
            custom_tooltip = { text = x  scope:a = { always = yes } }
        """
        self.assertEqual(hidden_saved_scope_reads(body), set())

    def test_a_chained_read_counts(self):
        body = """
            hidden_trigger = { save_temporary_scope_as = iss }
            NOT = { var:x = scope:iss.var:nd_crisis_id }
        """
        self.assertEqual(hidden_saved_scope_reads(body), {"iss"})


class TestBackGate(unittest.TestCase):
    def setUp(self):
        self.triggers = strip_comments(read(TRIGGERS))
        self.body = block(self.triggers, "nd_can_back_crisis")

    def test_no_clause_reads_a_scope_saved_in_a_hidden_trigger(self):
        self.assertEqual(hidden_saved_scope_reads(self.body), set())

    def test_reads_no_saved_scope_at_all(self):
        # Every scope the clauses read comes in as an argument: whether a
        # save outside hidden_trigger survives the tooltip's pass is not known,
        # so the gate builds on none.
        self.assertNotIn("save_temporary_scope_as", self.body)
        self.assertNotIn("save_scope_as", self.body)
        self.assertNotRegex(self.body, r"\bscope:")

    def test_backer_reaches_the_targets_triggers(self):
        self.assertIn("NOT = { $TARGET$ = { nd_is_guaranteed_by = { GUARANTOR = $BACKER$ } } }", self.body)
        self.assertIn("NOT = { $TARGET$ = { is_direct_subject_of = $BACKER$ } }", self.body)

    def test_issuer_read_through_the_target(self):
        # The clauses that sat behind `exists = scope:nd_bk_issuer` are judged
        # in the tooltip: each reaches the issuer as the target's opponent.
        for needle in ("NOT = { $TARGET$ = { var:nd_crisis_opponent ?= $BACKER$ } }",
                       "var:nd_crisis_opponent ?= { has_war_with = $BACKER$ }",
                       "var:nd_crisis_opponent ?= { is_diplomatic_play_enemy_of = $BACKER$ }"):
            self.assertIn(needle, self.body)

    def test_withdrawn_line_reads_the_targets_own_id(self):
        # The crisis's id from the target's record, which the crisis line
        # holds equal to the issuer's. Through the issuer, the panel's
        # $TARGET$ (itself scope:x.var:y) would make a chain of three var:
        # links, which nothing in the mod or the base game uses.
        self.assertIn("NOT = { var:nd_backing_withdrawn_id = $TARGET$.var:nd_crisis_id }", self.body)
        self.assertNotRegex(self.body, r"\$TARGET\$\.var:\w+\.var:")

    def test_every_clause_is_a_custom_tooltip(self):
        # A bare clause would be drawn with the engine's own text and read
        # line by line, where a sibling guard does not hold.
        children = []
        depth = 0  # block() gives the body without its outer braces
        for line in strip_comments(self.body).splitlines():
            stripped = line.strip()
            if depth == 0 and stripped:
                children.append(stripped.split()[0])
            depth += line.count("{") - line.count("}")
        self.assertGreaterEqual(len(children), 9, children)
        self.assertEqual(set(children), {"custom_tooltip"}, children)

    def test_crisis_line_reads_the_pair_from_the_target(self):
        clause = self.body[self.body.index("text = nd_tt_back_crisis_running"):]
        clause = clause[:clause.index("custom_tooltip")]
        self.assertIn("nd_is_crisis_target = yes", clause)
        self.assertIn("nd_is_crisis_owner = yes", clause)
        self.assertIn("var:nd_crisis_opponent ?= $TARGET$", clause)
        self.assertIn("var:nd_crisis_id = $TARGET$.var:nd_crisis_id", clause)

    def test_every_caller_passes_what_the_trigger_uses(self):
        params = set(re.findall(r"\$([A-Z_]+)\$", self.body))
        self.assertEqual(params, {"TARGET", "BACKER"})
        calls = []
        for top in SCRIPT_DIRS:
            for path in sorted((ROOT / top).rglob("*.txt")):
                text = strip_comments(read(path))
                if "nd_can_back_crisis" not in text:
                    continue
                for args in calls_of(text, "nd_can_back_crisis"):
                    calls.append((path.relative_to(ROOT).as_posix(), args))
        self.assertGreaterEqual(len(calls), 3, calls)
        for where, args in calls:
            self.assertEqual(set(args), params, where)

    def test_each_caller_names_its_backer(self):
        # The panel and the alert read the gate in ROOT, the backer; the AI's
        # gate saves its own scope first, as a hidden button and an ai_chance
        # show no tooltip.
        self.assertIn("nd_can_back_crisis = { TARGET = scope:nd_wc_row_issuer.var:nd_crisis_opponent BACKER = ROOT }",
                      strip_comments(read(SGUIS)))
        self.assertIn("nd_can_back_crisis = { TARGET = scope:proliferating_country BACKER = ROOT }",
                      strip_comments(read(WEAPON_EVENTS)))
        ai = block(self.triggers, "nd_ai_would_back")
        self.assertRegex(ai, r"^\s*save_temporary_scope_as = nd_ab_backer\s")
        self.assertIn("nd_can_back_crisis = { TARGET = $TARGET$ BACKER = scope:nd_ab_backer }", ai)
        self.assertEqual(hidden_saved_scope_reads(ai), set())


if __name__ == "__main__":
    unittest.main()
