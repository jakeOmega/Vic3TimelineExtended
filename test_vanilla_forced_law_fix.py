"""The mod's fix for the AI's check on a law another country imposes, and the signal to remove it.

Vanilla's ai_has_reasons_to_not_oppose_law compares `imposed_law`, a law, with `scope:law.type`, a law type. The
comparison fails and logs an error each time, so a forced law never counted as a reason not to oppose it (112 errors
in a 1946 start's twenty years, 2026-12-31). common/scripted_triggers/00_a_te_vanilla_forced_law_fix.txt restates the
trigger with that line put right.

Vanilla is read from the committed vanilla_parsed/ snapshot, so after a vanilla patch this fails when vanilla changes
the trigger: rebuild the copy from the new text, or, where vanilla now compares law with law, delete the file, the row
in docs/vanilla/vanilla_known_bugs.md, "Vanilla bugs the mod fixes", and the entry in docs/audits/mod_known_noise.md.

Run: python3 -m unittest test_vanilla_forced_law_fix -v
"""

import json
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
FIX = ROOT / "common/scripted_triggers/00_a_te_vanilla_forced_law_fix.txt"
NAME = "ai_has_reasons_to_not_oppose_law"
SISTER = "ai_has_enact_weight_modifier_journal_entries"
FAULTY, FIXED = '"imposed_law": ["?=", "scope:law.type"]', '"imposed_law": ["?=", "scope:law"]'


class ForcedLawFixTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vanilla = json.loads((ROOT / "vanilla_parsed/lookup/scripted_triggers.json").read_text(encoding="utf-8"))
        parser = ParadoxFileParser()
        parser.parse_file(str(FIX))
        cls.mod = parser.data

    def test_the_copy_is_vanillas_but_for_the_one_line(self):
        """Operators included: `?=`, `>` and `>=` all matter here."""
        self.assertEqual(set(self.mod), {NAME})
        vanilla = json.dumps(self.vanilla[NAME]["body"])
        self.assertEqual(vanilla.count(FAULTY), 1, "vanilla no longer has the faulty comparison: remove the fix")
        self.assertEqual(json.loads(json.dumps(self.mod[NAME])), json.loads(vanilla.replace(FAULTY, FIXED)))

    def test_vanillas_sister_trigger_compares_law_with_law(self):
        self.assertIn('"scope:law": ["=", "imposed_law"]', json.dumps(self.vanilla[SISTER]["body"]))

    def test_the_copy_is_read_before_vanillas(self):
        """The first bare definition of a scripted trigger wins, and files sort by name."""
        self.assertLess(FIX.name, self.vanilla[NAME]["file"])

    def test_the_fix_is_listed(self):
        self.assertTrue(FIX.name in (ROOT / "docs/vanilla/vanilla_known_bugs.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
