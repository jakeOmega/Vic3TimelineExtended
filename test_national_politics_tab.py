"""The National Politics tab (spec docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md
§ 2.4; docs/systems/mod_systems/state_and_nation_panels.md § National Politics Tab).

* gui/politics_panel.gui is vanilla's file (test_fixtures/vanilla_gui/politics_panel.gui) with lines added inside
  `### MOD: National Politics` blocks and none taken away: the fifth tab on the strip and its content.
* The tab is in the Timeline Extended window's registry, public, always open, and its body is the one the Politics
  window mounts.
* Every key and script value the cards name exists, and the cards read the shown Country.
* The Judiciary's rows moved here from the Nation tab, which keeps the overview's box.
* The Cultural Friction card's figures restate the system's own constants, never new numbers.
* The Regional Diversity card's figures restate Regional Blocs' stored figures, weights and modifier units, and no
  GUI expression in the tab reads a state out of a variable (refused at load, "requires non const", PR #2516).
"""
import difflib
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import gen_te_systems_window as gen  # noqa: E402

OVERRIDE = ROOT / "gui" / "politics_panel.gui"
FIXTURE = ROOT / "test_fixtures" / "vanilla_gui" / "politics_panel.gui"
TAB = ROOT / "gui" / "te_national_politics_tab.gui"
NATION = ROOT / "gui" / "te_nation_tab.gui"
VALUES = ROOT / "common" / "script_values" / "te_np_values.txt"
LOC_DIR = ROOT / "localization" / "english"
MOD_OPEN = "### MOD: National Politics"
MOD_CLOSE = "### END MOD ###"


def read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def loc():
    out = {}
    for path in LOC_DIR.rglob("*_l_english.yml"):
        for m in re.finditer(r'^ ([\w.\-]+):\d* "(.*)"\s*(?:#.*)?$', read(path), re.M):
            out[m.group(1)] = m.group(2)
    return out


def code(text):
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))


class OverviewCellTest(unittest.TestCase):
    """An overview box is a sibling of the others, never inside one: it was drawn over it (PR #2769)."""

    def test_no_overview_cell_sits_inside_another(self):
        for path in sorted((ROOT / "gui").glob("*.gui")):
            depth, open_at = 0, []
            for n, line in enumerate(code(read(path)).splitlines(), 1):
                if re.match(r"\s*te_nation_ov_cell = \{", line):
                    self.assertEqual(open_at, [], "%s: an overview cell inside another (line %d of the code)"
                                     % (path.name, n))
                    open_at.append(depth)
                depth += line.count("{") - line.count("}")
                if open_at and depth <= open_at[-1]:
                    open_at.pop()


class OverrideTest(unittest.TestCase):
    """Vanilla's Politics window, with lines added inside MOD blocks and none taken away."""

    @classmethod
    def setUpClass(cls):
        cls.vanilla = FIXTURE.read_text(encoding="utf-8").splitlines()
        cls.mod = read(OVERRIDE).splitlines()

    def test_the_override_carries_the_bom_and_the_fixture_none(self):
        self.assertTrue(OVERRIDE.read_bytes().startswith(b"\xef\xbb\xbf"))
        self.assertFalse(OVERRIDE.read_bytes()[3:].startswith(b"\xef\xbb\xbf"))
        self.assertFalse(FIXTURE.read_bytes().startswith(b"\xef\xbb\xbf"), "the fixture is vanilla's bytes")

    def test_every_change_is_an_addition_inside_a_mod_block(self):
        regions, opened = [], None
        for i, line in enumerate(self.mod):
            if line.strip().startswith(MOD_OPEN):
                self.assertIsNone(opened, f"line {i + 1}: nested MOD block")
                opened = i
            elif line.strip() == MOD_CLOSE:
                self.assertIsNotNone(opened, f"line {i + 1}: END MOD without MOD")
                regions.append((opened, i))
                opened = None
        self.assertIsNone(opened, "unclosed MOD block")
        self.assertEqual(len(regions), 3, "the header, the strip's fifth tab and its content")
        inside = {i for a, b in regions for i in range(a, b + 1)}
        rest = [line for i, line in enumerate(self.mod) if i not in inside and line.strip()]
        vanilla = [line for line in self.vanilla if line.strip()]
        diff = list(difflib.unified_diff(vanilla, rest, "vanilla", "override less its MOD blocks", lineterm="", n=1))
        self.assertEqual(rest, vanilla, "\n".join(diff[:40]))

    def test_the_fifth_tab_selects_and_shows_one_key(self):
        text = code(read(OVERRIDE))
        self.assertIn("InformationPanel.SelectTab('te_np')", text)
        self.assertEqual(text.count("InformationPanel.IsTabSelected('te_np')"), 3)
        # an observer has no GetPlayer for the cards to read
        for m in re.finditer(r"IsTabSelected\('te_np'\)", text):
            line = text[text.rindex("\n", 0, m.start()):m.end()]
            self.assertIn("Not( GetMetaPlayer.IsObserver )", line)

    def test_the_content_is_the_tabs_body_full_screen(self):
        text = code(read(OVERRIDE))
        self.assertIn("te_national_politics_tab_body = {", text)
        self.assertIn('blockoverride "te_np_tab_layout"', text)
        self.assertIn("te_np_wide_sections = {}", text)
        self.assertIn('datacontext = "[GetPlayer]"', text)


class RegistryTest(unittest.TestCase):
    def test_the_tab_is_public_and_always_open(self):
        tab = {t.key: t for t in gen.TABS}["national_politics"]
        self.assertTrue(tab.public)
        self.assertIsNone(tab.open_)
        self.assertIsNone(tab.strip)
        self.assertEqual(tab.body, "te_national_politics_tab_body")
        self.assertEqual(tab.layout, "te_np_tab_layout")
        self.assertEqual(tab.wide, "te_np_wide_sections")
        self.assertEqual(gen.NI_ORDER.index("national_politics"), gen.NI_ORDER.index("nation") + 1)
        self.assertLessEqual(len([t for t in gen.TABS if t.row == tab.row]), len(gen.SLOTS_SIX))

    def test_the_types_exist(self):
        text = read(TAB)
        for name in ("te_national_politics_tab_body", "te_np_tab_sections", "te_np_wide_sections",
                     "te_np_card_judiciary", "te_np_card_friction", "te_np_card_diversity", "te_np_overview_panel",
                     "te_national_politics_help_body", "te_national_politics_help_popup"):
            self.assertIn(f"type {name} = ", text, name)
        self.assertIn('block "te_np_tab_layout"', text)
        self.assertIn('block "te_tab_header_size"', text)


class KeysTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gui = code(read(TAB)) + code(read(OVERRIDE))
        cls.loc = loc()

    def test_every_key_exists(self):
        keys = set(re.findall(r'\b(?:text|tooltip) = "((?:te_np|te_nation|te_window_tab|te_politics_tab)\w*)"', self.gui))
        keys |= {k for k in self.loc if k.startswith("te_np_")}
        spliced = set()
        for key in list(keys):
            spliced |= set(re.findall(r"[(,] '(te_\w+)'", self.loc.get(key, "")))
            spliced |= set(re.findall(r"\$(te_\w+)(?:\|\w+)?\$", self.loc.get(key, "")))
        missing = sorted(k for k in keys | spliced if k not in self.loc)
        self.assertFalse(missing, missing)

    def test_every_script_value_exists(self):
        defined = set()
        for path in (ROOT / "common" / "script_values").glob("*.txt"):
            defined |= set(re.findall(r"^(\w+) = ", read(path), re.M))
        text = self.gui + "\n".join(v for k, v in self.loc.items() if k.startswith("te_np_"))
        used = set(re.findall(r"ScriptValue\('(\w+)'\)", text))
        self.assertTrue(used)
        self.assertFalse(sorted(used - defined), sorted(used - defined))

    def test_the_cards_read_the_shown_country(self):
        cards = read(TAB)
        body = cards[cards.index("type te_np_overview_panel"):cards.index("type te_national_politics_help_body")]
        self.assertNotIn("GetPlayer", body)
        for key, text in self.loc.items():
            if key.startswith("te_np_") and not key.startswith("te_np_how"):
                self.assertNotIn("GetPlayer", text, key)


class NationTest(unittest.TestCase):
    def test_the_judiciary_moved_here(self):
        nation = code(read(NATION))
        gov = nation[nation.index("type te_nation_section_governance = "):
                     nation.index("type te_nation_section_society = ")]
        self.assertNotIn("te_nation_row_judicial_independence", gov)
        self.assertIn('text = "te_nation_ov_jud_cap"', nation)
        card = read(TAB)
        card = card[card.index("type te_np_card_judiciary"):card.index("type te_np_card_friction")]
        self.assertIn("using = te_nation_row_judicial_independence", card)
        for value in ("te_jud_display", "te_jud_ceiling", "te_nation_judiciary_on"):
            self.assertIn(f"ScriptValue('{value}')", card)
        self.assertIn("te_window_tab_national_politics", loc()["te_nation_ov_jud_set_tt"])


class FrictionFiguresTest(unittest.TestCase):
    """The card restates te_fric_values.txt's constants, never a number of its own."""

    def test_the_values_use_the_systems_constants(self):
        values = read(VALUES)
        self.assertNotRegex(values, r"te_fr_(?!xe\b)\w+", "outside its own files, script reads only te_fr_xe")
        self.assertIn("te_fric_show_surprise = {", read(ROOT / "common" / "script_values" / "te_fric_values.txt"))
        for const in ("te_fric_rate_weight", "te_fric_rate_scale", "te_fric_stock_weight", "te_fric_stock_scale",
                      "te_fric_cm_friction_unit", "te_fric_cm_mood_unit", "te_fric_cm_hard_unit",
                      "te_fric_mood_min", "te_fric_mood_max", "te_fric_hard_min", "te_fric_hard_max",
                      "te_fric_show_min", "te_pa_ml_friction_pts", "te_pa_ml_friction_max"):
            self.assertIn(const, values)

    def test_the_fascist_friction_line_is_half_the_majoritys(self):
        mods = read(ROOT / "common" / "static_modifiers" / "te_fric_modifiers.txt")
        block = mods[mods.index("te_fric_friction = {"):mods.index("te_fric_radical_mood = {")]
        cm = float(re.search(r"cultural_majority_mult = ([\d.]+)", block).group(1))
        fa = float(re.search(r"fascist_mult = ([\d.]+)", block).group(1))
        self.assertAlmostEqual(fa / cm, 0.5)
        self.assertIn("multiply = 0.5", read(VALUES)[read(VALUES).index("te_np_fric_fa_friction"):])
        # the other three give both movements the same
        for name in ("te_fric_radical_mood", "te_fric_loyal_mood", "te_fric_hard_times"):
            block = mods[mods.index(f"{name} = {{"):]
            block = block[:block.index("}")]
            self.assertEqual(re.search(r"cultural_majority_mult = (-?[\d.]+)", block).group(1),
                             re.search(r"fascist_mult = (-?[\d.]+)", block).group(1), name)


class DiversityFiguresTest(unittest.TestCase):
    """The Regional Diversity card restates slice b's figures, never a number of its own."""

    @classmethod
    def setUpClass(cls):
        cls.values = read(VALUES)
        cls.mods = read(ROOT / "common" / "static_modifiers" / "extra_modifiers.txt")

    def _unit(self, name):
        return float(re.search(rf"^{name} = (-?[\d.]+)", self.values, re.M).group(1))

    def _mod(self, modifier, field):
        block = self.mods[self.mods.index(f"{modifier} = {{"):]
        block = block[:block.index("}")]
        return float(re.search(rf"{field} = (-?[\d.]+)", block).group(1))

    def test_the_units_are_the_modifiers(self):
        for unit, modifier, field in (
                ("te_np_div_bur_unit", "te_rb_unitary_drag", "country_bureaucracy_mult"),
                ("te_np_div_rad_unit", "te_rb_unitary_drag", "political_movement_radicalism_add"),
                ("te_np_div_out_tax_unit", "te_rb_outlier", "state_tax_capacity_mult"),
                ("te_np_div_out_cost_unit", "te_rb_outlier", "state_bureaucracy_population_base_cost_factor_mult"),
                ("te_np_div_rel_tax_unit", "te_rb_member_relief", "state_tax_capacity_mult")):
            with self.subTest(unit=unit):
                self.assertEqual(self._unit(unit), self._mod(modifier, field))

    def test_each_law_row_uses_the_weights_table(self):
        for law in ("unitary", "federal", "devolution", "feudal"):
            block = self.values[self.values.index(f"te_np_div_under_{law} = {{"):]
            block = block[:block.index("}")]
            self.assertIn(f"multiply = te_rb_law_{law}", block)

    def test_the_card_reads_stored_figures(self):
        for var in ("te_rb_div", "te_rb_drag", "te_rb_relief", "te_rb_giveback"):
            self.assertIn(f"value = var:{var}", self.values)

    def test_no_state_from_a_variable_in_a_gui_expression(self):
        self.assertNotRegex(code(read(TAB)), r"Var\('[\w]+'\)\.(?:GetValue\.)?GetState")


class ViolenceCardTest(unittest.TestCase):
    """Political Violence's card (counterterrorism.md § The Panel): the entry's own panel for the player's country,
    the bare meters for another's, and nothing before the entry has opened."""

    def test_the_card(self):
        card = code(read(TAB))
        card = card[card.index("type te_np_card_violence = "):card.index("type te_national_politics_help_body = ")]
        self.assertIn("ScriptValue('te_np_ct_state')", card.split("te_nation_header", 1)[0])
        own, other = card.split('visible = "[Not( Country.IsLocalPlayer )]"')
        self.assertIn("te_ct_panel = {}", own[own.index("using = te_own_country_only"):])
        self.assertNotIn("te_ct_panel", other)
        for meter in ("threat", "fear", "resent"):
            self.assertIn(f"te_ct_meter_{meter} = {{}}", other)
        self.assertIn("'help_political_violence'", own)

    def test_the_gate_follows_the_entrys_variable(self):
        """te_ct_open sets the Threat and te_ct_close clears it, so the card comes and goes with the entry."""
        value = read(VALUES)
        value = value[value.index("te_np_ct_state = {"):]
        self.assertIn("te_ct_on = yes", value)
        self.assertIn("has_variable = te_ct_threat", value)
        effects = read(ROOT / "common" / "scripted_effects" / "te_ct_effects.txt")
        opened = effects[effects.index("te_ct_open = {"):effects.index("te_ct_month = {")]
        self.assertIn("set_variable = { name = te_ct_threat ", opened)
        closed = effects[effects.index("te_ct_close = {"):]
        self.assertRegex(closed, r"remove_variable = te_ct_threat\b")


if __name__ == "__main__":
    unittest.main()
