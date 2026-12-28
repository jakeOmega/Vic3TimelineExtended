"""The mod's fix for vanilla's South American national identity entries, and the signal to remove it.

Vanilla opens the first entry to any South American country with a Spanish-speaking primary culture, but its effects
and events know eleven republics by tag. The South American Union ran the chain with nothing to change and sent its
neighbors "Genesis of the  culture" with the names blank (owner's game, 2026-12-28).
common/journal_entries/te_fix_south_american_identity.txt restates both entries with te_has_south_american_identity.

Vanilla is read from the committed vanilla_parsed/ snapshot, so after a vanilla patch this fails when vanilla changes
either entry: rebuild the copy from the new text, or, where vanilla now keeps other countries out itself, delete the
file, the trigger and the row in docs/vanilla/vanilla_known_bugs.md, "Vanilla bugs the mod fixes".

Run: python3 -m unittest test_vanilla_south_american_identity_fix -v
"""

import copy
import json
import re
import unittest
from pathlib import Path

from je_test_helpers import outcome
from test_tax_code_rule import load, plain
from test_vanilla_je_replacements import drop_outcome, remove

ROOT = Path(__file__).resolve().parent
FIX = "common/journal_entries/te_fix_south_american_identity.txt"
FIRST = "je_south_american_national_identity_emergence"
SECOND = "je_south_american_national_identity"
GATE = {"te_has_south_american_identity": "yes"}


def tags(node):
    """Every country tag a parsed block tests with `c:TAG ?= this`."""
    return set(re.findall(r"c:([A-Z]{3})\b", json.dumps(node)))


class SouthAmericanIdentityFixTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vanilla = plain(json.loads((ROOT / "vanilla_parsed/common/journal_entries.json").read_text(encoding="utf-8")))
        cls.mod = load(FIX)

    def test_each_entry_is_vanillas_but_for_the_gate(self):
        self.assertEqual(set(self.mod), {f"REPLACE:{FIRST}", f"REPLACE:{SECOND}"})
        for name in (FIRST, SECOND):
            mine = copy.deepcopy(self.mod[f"REPLACE:{name}"])
            self.assertEqual(drop_outcome(mine, "invalid")["trigger"], {"NOT": GATE})
            gated = mine["is_shown_when_inactive"] if name == FIRST else outcome(mine, "complete")["trigger"]
            remove(gated, "hidden_trigger", GATE)
            self.assertEqual(mine, self.vanilla[name], name)

    def test_the_gate_names_the_countries_vanilla_handles(self):
        first = self.vanilla[FIRST]
        republics = tags(first["immediate"])
        self.assertEqual(republics, tags(self.vanilla[SECOND]["immediate"]))
        unions = tags(first["is_shown_when_inactive"])
        self.assertEqual(unions, tags(outcome(first, "fail")["trigger"]))
        gate = load("common/scripted_triggers/formable_gating_triggers.txt")["te_has_south_american_identity"]
        self.assertEqual(tags(gate), republics | unions)
        self.assertNotIn("SAM", tags(gate))

    def test_the_1946_companion_still_replaces_the_first_entry(self):
        """Of two REPLACEs the later file wins, and files sort by name."""
        retired = ROOT / "companions/late_start_1946/common/journal_entries/te_late_start_retired_entries.txt"
        self.assertIn(f"REPLACE:{FIRST} = {{", retired.read_text(encoding="utf-8-sig"))
        self.assertLess(Path(FIX).name, retired.name)

    def test_the_fix_is_listed(self):
        self.assertIn(Path(FIX).name, (ROOT / "docs/vanilla/vanilla_known_bugs.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
