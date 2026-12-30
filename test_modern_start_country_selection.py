"""The 2026 start's country selection screen lists no journal entries of the 1800s.

Vanilla lists, under a country's description, every journal entry whose `is_shown_in_lobby` holds for it. The start's copy of
the file leaves that list out and is otherwise vanilla's (test_fixtures/vanilla_gui/multiplayer_lobby_types.gui, held to the
install where there is one).
"""

from __future__ import annotations

import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = "multiplayer_lobby_types.gui"
VANILLA = ROOT / "test_fixtures" / "vanilla_gui" / NAME
OURS = ROOT / "companions" / "modern_start_2026" / "gui" / NAME
START = "\t\t\t\tdivider_clean = {\n\t\t\t\t\tvisible = \"[Not(IsDataModelEmpty(Country.GetLobbyJournalEntries))]\"\n"
END = "\t\t\t\tdiplomatic_info = {\n"


class CountrySelectionTest(unittest.TestCase):
    def test_only_the_list_of_journal_entries_is_gone(self):
        vanilla = VANILLA.read_text(encoding="utf-8-sig")
        before, rest = vanilla.split(START)
        section, after = rest.split(END, 1)
        self.assertIn("LOBBY_JOURNAL_ENTRIES", section)
        ours = OURS.read_text(encoding="utf-8-sig")
        self.assertNotIn("GetLobbyJournalEntries", ours)
        header, body = ours.split(vanilla[:vanilla.index("\n") + 1])
        self.assertTrue(all(line.startswith("###") for line in header.splitlines()))
        lines = [line for line in body.splitlines() if "### MOD: 2026 start." not in line]
        expected = (before + END + after).splitlines()[1:]
        self.assertEqual([line for line in lines if line.strip()], [line for line in expected if line.strip()])

    def test_the_fixture_is_the_installed_file(self):
        base = os.environ.get("VIC3_BASE_GAME")
        if not base:
            try:
                import path_constants
                base = path_constants.base_game_path
            except Exception:
                base = ""
        installed = Path(base or "/nonexistent") / "game" / "gui" / NAME
        if not installed.is_file():
            self.skipTest("no Victoria 3 install")
        self.assertEqual(VANILLA.read_bytes(), installed.read_bytes(), "vanilla changed: copy the new file and merge it")


if __name__ == "__main__":
    unittest.main()
