"""The 1946 start's selection screen has no "Unique Journal Entries" list, and is otherwise vanilla's.

companions/late_start_1946/gui/00_te_late_start_selection_screen.gui redefines one vanilla template. These tests hold it
to vanilla's (the fixture test_fixtures/vanilla_gui/multiplayer_lobby_types.gui, itself held to the install where there
is one) minus that section, and hold the main mod, whose 1836 start keeps the list, to not carrying it.
"""
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OURS = ROOT / "companions" / "late_start_1946" / "gui" / "00_te_late_start_selection_screen.gui"
VANILLA = ROOT / "test_fixtures" / "vanilla_gui" / "multiplayer_lobby_types.gui"
TEMPLATE = "template multiplayer_lobby_selected_country_info"
MARK = '\t\t\t\t### MOD: no "Unique Journal Entries" section here\n\n'
SECTION_START = '\t\t\t\tdivider_clean = {\n\t\t\t\t\tvisible = "[Not(IsDataModelEmpty(Country.GetLobbyJournalEntries))]"'
SECTION_END = "\t\t\t\tdiplomatic_info = {"


def template(path):
    text = path.read_text(encoding="utf-8-sig")
    return text[text.index(TEMPLATE):].rstrip("\n")


class SelectionScreenTest(unittest.TestCase):
    def test_the_fixture_is_the_installed_file(self):
        base = os.environ.get("VIC3_BASE_GAME")
        if base is None:
            try:
                import path_constants
                base = path_constants.base_game_path
            except Exception:
                base = None
        game = Path(base) / "game" / "gui" / VANILLA.name if base else None
        if game is None or not game.is_file():
            self.skipTest("no Victoria 3 install")
        self.assertEqual(VANILLA.read_bytes(), game.read_bytes(),
                         f"vanilla changed {VANILLA.name}: copy its template into {OURS.name} again, without the "
                         "journal entries section, and replace the fixture")

    def test_one_bom_and_one_template(self):
        raw = OURS.read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        self.assertFalse(raw[3:].startswith(b"\xef\xbb\xbf"))
        self.assertEqual(re.findall(r"^(?:template|types|\t*type) .*", OURS.read_text(encoding="utf-8-sig"), re.M),
                         [TEMPLATE + " {"])

    def test_it_is_vanillas_template_without_the_section(self):
        vanilla = template(VANILLA)
        start, end = vanilla.index(SECTION_START), vanilla.index(SECTION_END)
        section = vanilla[start:end]
        self.assertIn("LOBBY_JOURNAL_ENTRIES", section)
        self.assertEqual(section.count("{"), section.count("}"))
        self.assertEqual(template(OURS), vanilla[:start] + MARK + vanilla[end:])
        self.assertNotIn("GetLobbyJournalEntries", template(OURS))

    def test_the_1836_start_keeps_the_list(self):
        for path in sorted((ROOT / "gui").rglob("*.gui")):
            self.assertNotIn(TEMPLATE, path.read_text(encoding="utf-8-sig"), path.name)


if __name__ == "__main__":
    unittest.main()
