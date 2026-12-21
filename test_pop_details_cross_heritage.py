"""The pop panel shows the assimilation cultures' yearly step (gui/00_te_pop_details.gui; owner, 2026-12-20).

The define ALLOW_ASSIMILATION_REQUIRE_HERITAGE_GROUP keeps the engine from moving a pop into a culture of another
heritage group, so the mod's yearly pass does it (docs/systems/mod_systems/assimilation_cultures.md), and vanilla's
assimilation icon on the pop panel's Culture row never showed it: a Workshop player read Vietnamese and Gujarati pops
in the United States as never becoming American. The pass records the culture and the fraction on each pop it converts
(te_hc_mark_pop, test_assimilation_cultures_pass.PopRecordTest), and the mod redefines vanilla's pop_details_panel type
from a 00_ file (read before vanilla's, gotcha #30 in docs/guides/gui_modding_guide.md) with one marked block: a second
icon beside vanilla's, shown from that record when the engine is not assimilating the pop.

These tests hold the redefinition to vanilla's type plus that block (the fixture
test_fixtures/vanilla_gui/pop_details_panel.gui, held to the install where there is one), and the block to the record's
names and to a loc key that exists.
"""
import os
import re
import unittest
from pathlib import Path

from gui_test_helpers import _read, _type_body

ROOT = Path(__file__).resolve().parent
OURS = ROOT / "gui" / "00_te_pop_details.gui"
VANILLA = ROOT / "test_fixtures" / "vanilla_gui" / "pop_details_panel.gui"
EFFECTS = ROOT / "common" / "scripted_effects" / "te_assimilation_culture_effects.txt"
VALUES = ROOT / "common" / "script_values" / "te_assimilation_culture_values.txt"
LOC = ROOT / "localization" / "english"

MOD_BLOCK = re.compile(r"\n[ \t]*### MOD: Cross-heritage assimilation\n(.*?)[ \t]*### END MOD ###\n", re.S)
TOOLTIP_KEY = "te_hc_pop_joining_tt"
LANGUAGE_KEY = "te_hc_pop_language_tt"
# One greyed icon per reason te_hc_gui_blocker gives (1 to 7), each with its own tooltip.
BLOCKED_KEYS = [f"te_hc_pop_blocked_{n}_tt" for n in range(1, 8)]


def loc_value(key):
    for path in sorted(LOC.glob("*.yml")):
        m = re.search(rf'^ {key}:\d* "(.*)"$', path.read_text(encoding="utf-8-sig"), re.M)
        if m:
            return m.group(1)
    return None


class PopDetailsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = OURS.read_bytes()
        cls.ours = _type_body(_read(OURS), "pop_details_panel")
        cls.vanilla = _type_body(_read(VANILLA), "pop_details_panel")

    def test_the_fixture_is_the_installed_file(self):
        base = os.environ.get("VIC3_BASE_GAME")
        if base is None:
            try:
                import path_constants
                base = path_constants.base_game_path
            except Exception:
                base = None
        game = Path(base) / "game" / "gui" / "pop_details_panel.gui" if base else None
        if game is None or not game.is_file():
            self.skipTest("no Victoria 3 install")
        self.assertEqual(VANILLA.read_bytes(), game.read_bytes(),
                         "vanilla changed pop_details_panel.gui: copy its pop_details_panel type into "
                         "gui/00_te_pop_details.gui, keep the marked block, and replace the fixture")

    def test_one_bom(self):
        self.assertTrue(self.raw.startswith(b"\xef\xbb\xbf"))
        self.assertFalse(self.raw[3:].startswith(b"\xef\xbb\xbf"))

    def test_it_redefines_only_pop_details_panel(self):
        self.assertEqual(re.findall(r"^\ttype (\w+) = ", _read(OURS), re.M), ["pop_details_panel"])

    def test_it_is_vanillas_type_plus_one_marked_block(self):
        self.assertEqual(len(MOD_BLOCK.findall(self.ours)), 1)
        self.assertEqual(MOD_BLOCK.sub("\n", self.ours), self.vanilla)

    def test_the_constants_it_uses_are_vanillas(self):
        text = _read(OURS)
        vanilla_text = _read(VANILLA)
        for name in sorted(set(re.findall(r"@(\w+)", self.ours)) - {"money"}):
            with self.subTest(constant=name):
                ours = re.search(rf"^@{name} = (\S+)", text, re.M)
                theirs = re.search(rf"^@{name} = (\S+)", vanilla_text, re.M)
                self.assertIsNotNone(ours, f"@{name} is used but not defined in {OURS.name}")
                self.assertEqual(ours.group(1), theirs.group(1))

    def test_the_block_sits_beside_vanillas_assimilation_icon_on_the_culture_row(self):
        row = self.ours[self.ours.index('text = "CULTURE_TITLE"'):self.ours.index('text = "RELIGION_TITLE"')]
        self.assertIn("### MOD: Cross-heritage assimilation", row)
        self.assertLess(row.index("Pop.GetPopAssimilationDesc"), row.index("### MOD: Cross-heritage assimilation"))

    def test_each_icon_gates_on_the_live_values_and_hides_under_the_engines(self):
        block = MOD_BLOCK.search(self.ours).group(1)
        icons = re.findall(r'visible = "\[(.*)\]"\n(?:.*\n)*?\s*tooltip = "(\w+)"', block)
        self.assertEqual([t for _, t in icons], [TOOLTIP_KEY, LANGUAGE_KEY] + BLOCKED_KEYS)
        icons = icons[:2]
        for visible, key in icons:
            with self.subTest(tooltip=key):
                self.assertIn("Not( Pop.IsAssimilating )", visible)
                self.assertIn("ScriptValue('te_hc_gui_people'), '(CFixedPoint)0' )", visible)
                self.assertIn("AddScope( 'te_hc_state', Pop.GetState.MakeScope )", visible)
                self.assertIn("AddScope( 'te_hc_owner', Pop.GetState.GetOwner.MakeScope )", visible)
                self.assertIn("ScriptValue('te_hc_gui_lang')", visible)
        # The joining icon shows only where the language icon does not.
        self.assertIn("Not( GreaterThan_CFixedPoint(", icons[0][0])
        self.assertNotIn("Not( GreaterThan_CFixedPoint(", icons[1][0])

    def test_each_blocked_icon_reads_its_reason_and_hides_under_the_engines(self):
        block = MOD_BLOCK.search(self.ours).group(1)
        icons = dict((t, v) for v, t in re.findall(r'visible = "\[(.*)\]"\n(?:.*\n)*?\s*tooltip = "(\w+)"', block))
        values = VALUES.read_text(encoding="utf-8-sig")
        reasons = re.search(r"(?ms)^te_hc_gui_blocker = \{.*?^\}", values).group(0)
        self.assertEqual(sorted(int(v) for v in re.findall(r"^\t\t\tvalue = (\d+)$", reasons, re.M)),
                         list(range(1, 8)))
        for n, key in enumerate(BLOCKED_KEYS, 1):
            with self.subTest(key=key):
                visible = icons[key]
                self.assertIn("Not( Pop.IsAssimilating )", visible)
                self.assertIn(f"ScriptValue('te_hc_gui_blocker'), '(CFixedPoint){n}' )", visible)
                self.assertIn("AddScope( 'te_hc_state', Pop.GetState.MakeScope )", visible)
                self.assertIn("AddScope( 'te_hc_owner', Pop.GetState.GetOwner.MakeScope )", visible)
                text = loc_value(key)
                self.assertIsNotNone(text, f"{key} has no English text")
                for value in re.findall(r"ScriptValue\('(\w+)'\)", text):
                    self.assertRegex(values, rf"(?m)^{value} = \{{")

    def test_the_record_lives_on_the_state_never_on_a_pop(self):
        effects = EFFECTS.read_text(encoding="utf-8-sig")
        self.assertIn("set_variable = { name = te_hc_host_rec ", effects)
        self.assertIn("set_variable = { name = te_hc_rec_share ", effects)
        self.assertNotIn("Pop.MakeScope.Var(", self.ours)

    def test_the_tooltips_read_the_state_record_and_values_that_exist(self):
        values = VALUES.read_text(encoding="utf-8-sig")
        for key in (TOOLTIP_KEY, LANGUAGE_KEY):
            with self.subTest(key=key):
                text = loc_value(key)
                self.assertIsNotNone(text, f"{key} has no English text")
                self.assertIn("Pop.GetState.MakeScope.Var('te_hc_host_rec').GetCulture.GetName", text)
                self.assertIn("ScriptValue('te_hc_gui_people')", text)
                self.assertNotIn("Pop.MakeScope.Var(", text)
                for value in re.findall(r"ScriptValue\('(\w+)'\)", text):
                    self.assertRegex(values, rf"(?m)^{value} = \{{")


if __name__ == "__main__":
    unittest.main()
