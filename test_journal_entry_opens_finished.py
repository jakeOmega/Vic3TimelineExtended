"""No journal entry opens in a country whose laws already end it.

A start can give a country the laws a debate ends on, and a country founded mid-game takes its parent's. An entry
that opens there ends on its next update, with an outcome nobody played for: in the 2026 start 19 countries won the
Mental Health Crisis and 7 lost Digital Rights in the first month (2027-01-02). So no set of standing conditions (laws,
institution levels) may pass both the entry's gate and an outcome that reads nothing else.
"""

from __future__ import annotations

import itertools
import re
import unittest
from pathlib import Path

from je_multiplier_scope_audit import Node, parse_text
from test_journal_entry_shape import ROOT, child

STANDING = ("has_law", "has_law_or_variant", "institution_investment_level")
# Which of an entry's endings a shared condition takes: one of them always holds, so it stops nothing.
PICKS_AN_ENDING = re.compile(r"cr_(win|fail)_ending_now")
SKIP = {"text"}


def _text(node: Node) -> str:
    return f"{node.key}={node.value or ''}({' '.join(_text(c) for c in node.children)})"


def _leaves(nodes: list[Node]) -> set[str]:
    out: set[str] = set()
    for n in nodes:
        if n.key in STANDING:
            out.add(_text(n))
        else:
            out |= _leaves(n.children)
    return out


def _all(nodes: list[Node], held: set[str]) -> bool | None:
    values = [_value(n, held) for n in nodes if n.key not in SKIP]
    return False if False in values else None if None in values else True


def _value(node: Node, held: set[str]) -> bool | None:
    """True, False, or None for a condition that depends on more than laws and institutions."""
    if node.key in STANDING:
        return _text(node) in held
    if PICKS_AN_ENDING.fullmatch(node.key):
        return True
    if node.key in ("AND", "custom_tooltip", "hidden_trigger"):
        return _all(node.children, held)
    if node.key in ("NOT", "NAND"):
        inner = _all(node.children, held)
        return None if inner is None else not inner
    if node.key in ("OR", "NOR"):
        values = [_value(n, held) for n in node.children if n.key not in SKIP]
        inner = True if True in values else None if None in values else False
        return inner if node.key == "OR" or inner is None else not inner
    return None


def opens_finished(entry: Node) -> list[str]:
    """The sets of laws and institution levels the entry can open under that end it at once."""
    possible = child(entry, "possible")
    if possible is None:  # only script adds it, at a moment of its own choosing
        return []
    shown = child(entry, "is_shown_when_inactive")
    gate = possible.children + (shown.children if shown else [])
    found = []
    for outcome in (c for c in entry.children if c.key == "outcome"):
        trigger = child(outcome, "trigger")
        if trigger is None:
            continue
        leaves = sorted(_leaves(gate) | _leaves(trigger.children))
        if len(leaves) > 12:
            raise ValueError(f"{entry.key}: too many standing conditions to try")
        for size in range(len(leaves) + 1):
            hits = [held for held in itertools.combinations(leaves, size)
                    if _all(trigger.children, set(held)) is True and _all(gate, set(held)) is not False]
            if hits:
                found.append(" + ".join(hits[0]) or "nothing at all")
                break
    return sorted(set(found))


def _entry(body: str) -> Node:
    return parse_text("je_x = {\n" + body + "\n}\n", "j.txt")[0][0]


class OpensFinishedTest(unittest.TestCase):
    WON = "outcome = { trigger = { has_law = law_type:law_a institution_investment_level = { institution = i value >= 4 } } }"

    def test_an_open_gate_is_flagged(self):
        self.assertEqual(len(opens_finished(_entry("possible = { has_technology_researched = t }\n" + self.WON))), 1)

    def test_a_gate_that_rules_the_ending_out_passes(self):
        gate = "possible = { NAND = { has_law = law_type:law_a institution_investment_level = { institution = i value >= 4 } } }\n"
        self.assertEqual(opens_finished(_entry(gate + self.WON)), [])

    def test_a_gate_on_another_level_is_flagged(self):
        gate = "possible = { NAND = { has_law = law_type:law_a institution_investment_level = { institution = i value >= 5 } } }\n"
        self.assertEqual(len(opens_finished(_entry(gate + self.WON))), 1)

    def test_an_outcome_that_waits_on_something_else_passes(self):
        late = "outcome = { trigger = { has_law = law_type:law_a scope:journal_entry.journal_entry_age >= 3650 } }"
        self.assertEqual(opens_finished(_entry("possible = { always = yes }\n" + late)), [])

    def test_one_branch_of_an_or_is_enough(self):
        either = "outcome = { trigger = { OR = { has_law = law_type:law_a var:x >= 100 } } }"
        self.assertEqual(len(opens_finished(_entry("possible = { always = yes }\n" + either))), 1)

    def test_no_entry_opens_finished(self):
        paths = sorted(Path(ROOT).glob("common/journal_entries/*.txt")) + sorted(
            Path(ROOT).glob("companions/*/common/journal_entries/*.txt"))
        read = 0
        for path in paths:
            for entry in parse_text(path.read_text(encoding="utf-8-sig"), path.name)[0]:
                if not entry.children:
                    continue
                read += 1
                with self.subTest(file=path.name, entry=entry.key):
                    self.assertEqual(opens_finished(entry), [], "rule this out in the entry's `possible`")
        self.assertGreater(read, 100)


if __name__ == "__main__":
    unittest.main()
