"""The Laws tab leaves out the law groups the mod sets elsewhere (gui/00_te_laws_list.gui; owner, 2026-12-18).

The Politics panel's Laws tab lists the country's active law in every group. A law's `is_visible = { always = no }`
keeps it out of the list of laws to enact but not out of that list, so the Capture Standard (a law only because a
production method can be forbidden by a law, a technology or a principle; common/laws/te_capture_standard_laws.txt)
drew a row in Economy that could not be changed there. The mod redefines vanilla's `laws_list` type from a 00_ file
(read before vanilla's, gotcha #30 in docs/guides/gui_modding_guide.md) with one marked block: a `visible` on the row
that is false for a hidden group.

These tests hold the redefinition to vanilla's type plus that block (the fixture
test_fixtures/vanilla_gui/politics_panel_types.gui, held to the install where there is one), and each hidden group to
one whose every law is hidden and refuses enactment, so the filter can't take away a row the player could act on.
"""
import os
import re
import unittest
from pathlib import Path

from gui_test_helpers import _read, _type_body
from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
OURS = ROOT / "gui" / "00_te_laws_list.gui"
VANILLA = ROOT / "test_fixtures" / "vanilla_gui" / "politics_panel_types.gui"
LAWS = ROOT / "common" / "laws"
LAW_GROUPS = ROOT / "common" / "law_groups"

MOD_BLOCK = re.compile(r"\n[ \t]*### MOD: Hidden law groups\n(.*?)[ \t]*### END MOD ###\n", re.S)
GROUP_TERM = re.compile(r"Not\( EqualTo_string\( Law\.GetGroup\.GetKey, '(\w+)' \) \)")

HIDDEN_GROUPS = {"lawgroup_capture_standard"}


def parse(path: Path) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + path.read_text(encoding="utf-8-sig") + "}"))[0]


def squeeze(value) -> str:
    return re.sub(r"\s", "", str(value))


class LawsListTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = OURS.read_bytes()
        cls.ours = _type_body(_read(OURS), "laws_list")
        cls.vanilla = _type_body(_read(VANILLA), "laws_list")

    def test_the_fixture_is_the_installed_file(self):
        base = os.environ.get("VIC3_BASE_GAME")
        if base is None:
            try:
                import path_constants
                base = path_constants.base_game_path
            except Exception:
                base = None
        game = Path(base) / "game" / "gui" / "politics_panel_types.gui" if base else None
        if game is None or not game.is_file():
            self.skipTest("no Victoria 3 install")
        self.assertEqual(VANILLA.read_bytes(), game.read_bytes(),
                         "vanilla changed politics_panel_types.gui: copy its laws_list type into "
                         "gui/00_te_laws_list.gui, keep the marked block, and replace the fixture")

    def test_one_bom(self):
        self.assertTrue(self.raw.startswith(b"\xef\xbb\xbf"))
        self.assertFalse(self.raw[3:].startswith(b"\xef\xbb\xbf"))

    def test_it_redefines_only_laws_list(self):
        self.assertEqual(re.findall(r"^\ttype (\w+) = ", _read(OURS), re.M), ["laws_list"])

    def test_it_is_vanillas_type_plus_one_marked_block(self):
        self.assertEqual(len(MOD_BLOCK.findall(self.ours)), 1)
        self.assertEqual(MOD_BLOCK.sub("", self.ours), self.vanilla)

    def test_the_block_is_one_visible_on_the_row(self):
        block = MOD_BLOCK.search(self.ours).group(1)
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith('visible = "['), lines[0])
        # the row is the item's own vbox, which has no visible of vanilla's to clash with
        row = self.vanilla[self.vanilla.index("item = {"):self.vanilla.index("### HIGHLIGHTED BY LAWS SEARCH")]
        self.assertNotIn("visible", row)
        self.assertLess(self.ours.index("item = {"), self.ours.index("### MOD: Hidden law groups"))
        self.assertLess(self.ours.index("### END MOD ###"), self.ours.index("### HIGHLIGHTED BY LAWS SEARCH"))

    def test_the_block_names_exactly_the_hidden_groups(self):
        block = MOD_BLOCK.search(self.ours).group(1)
        self.assertEqual(set(GROUP_TERM.findall(block)), HIDDEN_GROUPS)
        self.assertEqual(len(GROUP_TERM.findall(block)), len(HIDDEN_GROUPS))

    def test_a_hidden_group_is_one_the_player_cannot_act_on_there(self):
        groups = {}
        for path in sorted(LAW_GROUPS.glob("*.txt")):
            groups.update(parse(path))
        laws = {}
        for path in sorted(LAWS.glob("*.txt")):
            for name, (_op, body) in parse(path).items():
                if isinstance(body, dict) and "group" in body:
                    laws.setdefault(body["group"][1], {})[name] = body
        for group in sorted(HIDDEN_GROUPS):
            self.assertIn(group, groups)
            self.assertTrue(laws.get(group), f"{group} has no laws")
            for name, body in laws[group].items():
                with self.subTest(law=name):
                    self.assertEqual(body.get("is_visible"), ("=", {"always": ("=", "no")}))
                    self.assertIn("can_enact", body)
                    self.assertIn("'always':('=','no')", squeeze(body["can_enact"][1]))

if __name__ == "__main__":
    unittest.main()
