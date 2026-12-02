"""The committed `docs/engine/iterator_targets_summary.txt` (#2240).

`engine_docs_render.py` writes it beside the other summaries: each iterator
(`any_<x>` from triggers.log, `every_` / `random_` / `ordered_<x>` from
effects.log) with its Supported Targets, the scope its block runs in. CI has no
engine dump, so the committed file is what an offline tool reads; the Private
Actors reach test (`scripts/analysis/pa_actor_reach.py`) types an iterator's
inner scope from it.

Run: .venv/bin/python -m pytest test_iterator_targets_summary.py -q
"""

import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(ROOT, "docs", "engine")
sys.path.insert(0, os.path.join(ROOT, "scripts", "analysis"))

import pa_actor_reach as reach  # noqa: E402

PREFIXES = ("any", "every", "random", "ordered")
ITERATOR = re.compile(r"^(?:any|every|random|ordered)_\w+$")
VERSION = re.compile(r"\(engine docs ([\w.\-]+)\)")

# The iterators whose target is not their name with a leading `scope_` and a
# region's `_in_<region>` dropped, as 1.15.3's effects.log and triggers.log
# give them: the hand table the reach test carried before this file existed.
# `province` is the dump's own reading: the engine registers the province
# iterators from a province with a state as target, though they walk a state's
# provinces (docs/guides/scripting_best_practices.md, "War Support Hook (1.14):
# INJECT into a Vanilla Script Value, and Five War-Scope Gotchas").
IRREGULAR = {
    "active_law": "law", "active_party": "party", "cobelligerent_in_diplo_play": "country",
    "cobelligerent_in_war": "country", "combat_unit": "new_combat_unit",
    "country_strategic_region": "strategic_region", "decentralized_country": "country",
    "diplomatically_relevant_country": "country", "direct_subject": "country", "enemy_in_diplo_play": "country",
    "enemy_in_war": "country", "in_hierarchy": "country", "influenced_interest_group": "interest_group",
    "lobby_member": "interest_group", "member": "interest_group", "neighbouring_state": "state",
    "overlord_or_above": "country", "owned_country": "country", "participant": "country",
    "possible_amendment_type": "amendment_type", "potential_party": "party", "power_bloc_member": "country",
    "preferred_law": "law", "primary_culture": "culture", "province": "state", "releasable_state": "state",
    "rival_country": "country", "rivaling_country": "country", "scope_admiral": "character", "scope_ally": "country",
    "scope_army": "military_formation", "scope_article": "treaty_article",
    "scope_article_option": "treaty_article_options", "scope_fleet": "military_formation",
    "scope_general": "character", "scope_held_interest_marker": "interest_marker", "scope_homeland_state": "state",
    "scope_initiator_ally": "country", "scope_je_involved": "country", "scope_play_involved": "country",
    "scope_politician": "character", "scope_regional_hqs": "building",
    "scope_regional_objective": "ai_regional_objective", "scope_target_ally": "country",
    "scope_violate_sovereignty_interested_parties": "country", "scope_violate_sovereignty_wars": "war",
    "sea_node_adjacent_state": "state", "strategic_objective": "state", "subject_of_subject": "country",
    "subject_or_below": "country", "supporting_character": "character", "valid_mass_migration_culture": "culture",
    "war_participant": "country",
}


def _read(name: str) -> tuple[str, list[str]]:
    """(the file's first line, its rows)."""
    with open(os.path.join(ENGINE, name), encoding="utf-8-sig") as f:
        lines = f.read().splitlines()
    return lines[0], [line for line in lines if line and not line.startswith("#")]


def _targets() -> dict:
    return dict(row.split("|", 1) for row in _read("iterator_targets_summary.txt")[1])


class CommittedIteratorTargetsTests(unittest.TestCase):
    def test_rows_are_iterators_with_a_target(self):
        for row in _read("iterator_targets_summary.txt")[1]:
            with self.subTest(row=row):
                name, sep, targets = row.partition("|")
                self.assertEqual(sep, "|")
                self.assertRegex(name, ITERATOR)
                self.assertRegex(targets, r"^[a-z_]+(?:,[a-z_]+)*$")

    def test_holds_the_irregular_iterators(self):
        self.assertEqual(len(IRREGULAR), 53)
        rows = _targets()
        for suffix, target in IRREGULAR.items():
            for prefix in PREFIXES:
                with self.subTest(iterator=f"{prefix}_{suffix}"):
                    self.assertEqual(rows.get(f"{prefix}_{suffix}"), target)

    def test_every_row_is_a_command_of_the_summaries(self):
        """Rendered from the same dump: an iterator the effect and trigger
        summaries do not list would be a stale file."""
        names = set()
        for summary in ("effects_summary.txt", "triggers_summary.txt"):
            names |= {row.split("|")[1] for row in _read(summary)[1]}
        self.assertEqual(sorted(set(_targets()) - names), [])

    def test_same_dump_version_as_the_summaries(self):
        versions = {
            name: VERSION.search(_read(name)[0])
            for name in ("iterator_targets_summary.txt", "effects_summary.txt", "triggers_summary.txt")
        }
        self.assertTrue(all(versions.values()), versions)
        self.assertEqual(len({m.group(1) for m in versions.values()}), 1, versions)


class ReachReadsTheFileTests(unittest.TestCase):
    def test_the_reach_types_an_iterator_from_the_file(self):
        engine = reach.load_engine()
        self.assertEqual(engine.iterator_target("any_active_law"), "law")
        self.assertEqual(engine.iterator_target("every_scope_regional_hqs"), "building")
        self.assertEqual(engine.iterator_target("ordered_combat_unit"), "new_combat_unit")
        self.assertEqual(engine.iterator_target("random_supporting_character"), "character")
        self.assertEqual(engine.iterator_target("every_country_in_europe"), "country")
        self.assertEqual(engine.iterator_target("every_company"), "company")
        # No Supported Targets in the dump: the reach types a list walk from the list.
        self.assertEqual(engine.iterator_target("every_in_list"), "?")


if __name__ == "__main__":
    unittest.main()
