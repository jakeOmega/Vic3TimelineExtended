# -*- coding: utf-8 -*-
"""A Space Race milestone is frozen, not wiped, when its country falls below
major power (owner, 2026-12-18; system improvement proposals, Space race 1).

Every milestone's entry has can_deactivate = yes and a `possible` that asks for
the rank, so a running milestone below major power drops back to an inactive
record. The monthly cleanup used to clear an inactive milestone's progress,
funding and approach; sr_freeze_or_cleanup_milestone_base now keeps them while
the record is held, and clears only a milestone with no record.

Pinned here:
- the cleanup sends the six single-goal milestones through the freeze, and
  Solar System Colonization (its bar wraps at every colony) through the old
  cleanup;
- the frozen branch keeps progress, funding and approach and drops only the
  running marker and the rivals offset; the other branch is the old cleanup;
- each entry's `immediate` keeps the progress and funding it finds, and its goal
  subtracts the progress, so a re-activated record fills from where it stood;
- each entry says it is frozen first in its status_desc, and Suborbital Flight
  stays shown below the rank while frozen, as sr_reentry_due_suborbital
  restates.
"""

import re
import unittest

from je_test_helpers import entry_text, field
from test_space_race_reentry import _block, _defn, _norm, _read, _raw

JE_RAW = _raw("common", "journal_entries", "je_space_race.txt")
EFFECTS = _read("common", "scripted_effects", "space_race_effects.txt")
TRIGGERS = _read("common", "scripted_triggers", "space_race_triggers.txt")
LOC = _raw("localization", "english", "te_journal_entries_l_english.yml")

SIX = ("suborbital", "orbital", "moon_landing", "probe", "mars_landing", "interstellar_probe")


def _entry(m):
    return re.sub(r"#[^\n]*", "", entry_text(JE_RAW, f"je_space_race_{m}"))


class CleanupTests(unittest.TestCase):
    def test_six_milestones_go_through_the_freeze(self):
        body = _defn(EFFECTS, "sr_cleanup_inactive_space_race_milestones")
        frozen = re.findall(r"sr_freeze_or_cleanup_milestone_base = \{ MILESTONE = (\w+)\s*\}", body)
        self.assertEqual(sorted(frozen), sorted(SIX))
        old = re.findall(r"sr_cleanup_milestone_if_inactive_base = \{ MILESTONE = (\w+)\s*\}", body)
        self.assertEqual(old, ["solar_colonization"])

    def test_the_frozen_branch_keeps_the_programme(self):
        base = _defn(EFFECTS, "sr_freeze_or_cleanup_milestone_base")
        frozen = base[:base.index("else = {")]
        self.assertIn("has_inactive_journal_entry = je_space_race_$MILESTONE$", _norm(_block(frozen, "limit")))
        for kept in ("sr_progress_", "sr_funding_", "sr_safe_", "sr_ambitious_"):
            self.assertNotIn(f"remove_variable = {kept}$MILESTONE$", frozen, kept)
        self.assertIn("remove_variable = sr_active_$MILESTONE$", frozen)
        other = _block(base, "else")
        self.assertIn("sr_cleanup_milestone_if_inactive_base = { MILESTONE = $MILESTONE$ }", _norm(other))


class EntryTests(unittest.TestCase):
    def test_reactivation_keeps_progress_and_funding(self):
        for m in SIX:
            with self.subTest(m=m):
                imm = _norm(field(_entry(m), "immediate"))
                self.assertIn(f"if = {{ limit = {{ NOT = {{ has_variable = sr_progress_{m} }} }}", imm)
                self.assertIn(f"if = {{ limit = {{ NOT = {{ has_variable = sr_funding_{m} }} }}", imm)
                goal = _norm(field(_entry(m), "goal_add_value"))
                self.assertIn(f"subtract = sr_progress_{m}_value", goal)

    def test_status_says_frozen_first(self):
        for m in SIX:
            with self.subTest(m=m):
                status = field(_entry(m), "status_desc")
                first = _norm(_block(status, "triggered_desc"))
                self.assertIn(f"desc = je_space_race_{m}_frozen_status", first)
                self.assertIn(f"has_variable = sr_progress_{m}", first)
                self.assertIn(f" je_space_race_{m}_frozen_status:0 ", LOC)

    def test_suborbital_stays_shown_while_frozen(self):
        frozen_or = "OR = { is_great_or_major_power = yes has_variable = sr_progress_suborbital }"
        self.assertIn(frozen_or, _norm(field(_entry("suborbital"), "is_shown_when_inactive")))
        self.assertIn(frozen_or, _norm(_defn(TRIGGERS, "sr_reentry_due_suborbital")))


if __name__ == "__main__":
    unittest.main()
