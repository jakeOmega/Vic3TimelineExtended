"""Cultural Hegemony specialty variants: each takes the ordinary modifier's place at the same fit.

A variant (docs/systems/mod_systems/cultural_hegemony.md, "Variants") needs a trigger, a place in its specialty's
script value, a modifier, a declaration, an "off" gate on the ordinary declaration and its texts. A new one adds a
row to VARIANTS, and the failures are the checklist.
"""
import re
import unittest
from pathlib import Path

from test_cultural_hegemony_specialties import EFFECTS, JE, KEYS, LOC_DIR, WIDGET, block, gui_type, read

ROOT = Path(__file__).resolve().parent
TRIGGERS = ROOT / "common/scripted_triggers/ch_specialty_variant_triggers.txt"
VALUES = ROOT / "common/script_values/ch_specialty_variant_values.txt"
MODIFIERS = ROOT / "common/static_modifiers/ch_specialty_variant_modifiers.txt"
PRIZES = ROOT / "common/scripted_effects/te_world_event_effects.txt"

# specialty -> its variants, first match first
VARIANTS = {
    "cuisine": ("wine_country", "tea_ceremony", "coffeehouse", "spice_table"),
    "language": ("classical_revival", "new_tongue"),
    "faith": ("holy_see", "holy_places", "new_revelation"),
    "science": ("laureates",),
    "fashion": ("haute_couture",),
    "music": ("opera_season", "carnival_republic"),
}
ALL = [(k, i, v) for k, variants in VARIANTS.items() for i, v in enumerate(variants, 1)]


def declaration(modifier):
    return re.search(rf"\tscaling_modifiers_while_active = \{{\n\t\tmodifier = {modifier}\n.*?\n\t\}}\n", read(JE), re.S).group(0)


class VariantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loc = {}
        for path in LOC_DIR.glob("*.yml"):
            cls.loc.update(re.findall(r'(?m)^ ([\w.]+):\d* "(.*)"', read(path)))

    def test_every_file_has_exactly_these(self):
        names = sorted(v for _, _, v in ALL)
        self.assertEqual(sorted(re.findall(r"(?m)^ch_spv_is_(\w+) = \{", read(TRIGGERS))), names)
        self.assertEqual(sorted(re.findall(r"(?m)^ch_spv_(\w+)_modifier = \{", read(MODIFIERS))), names)
        self.assertEqual(sorted(re.findall(r"modifier = ch_spv_(\w+)_modifier", read(JE))), names)

    def test_every_specialty_has_a_value_that_picks_its_first_match(self):
        """ch_sp_row_write reads ch_spv_$K$ for all eighteen."""
        for k in KEYS:
            with self.subTest(key=k):
                picked = re.findall(r"limit = \{ ch_spv_is_(\w+) = yes \}\n\t\tadd = (\d+)", block(read(VALUES), f"ch_spv_{k}"))
                self.assertEqual(picked, [(v, str(i)) for i, v in enumerate(VARIANTS.get(k, ()), 1)])
        self.assertIn("name = ch_spr_variant value = scope:ch_sp_viewer.ch_spv_$K$", block(read(EFFECTS), "ch_sp_row_write"))

    def test_a_variant_and_the_ordinary_form_never_both_pay(self):
        for k in KEYS:
            gated = "multiply = 0" in declaration(f"ch_sp_{k}_modifier")
            self.assertEqual(gated, k in VARIANTS, k)
            if gated:
                self.assertRegex(declaration(f"ch_sp_{k}_modifier"),
                                 rf"has_variable = ch_sp_{k}_on\s+ch_spv_{k} > 0\s+\}}\s+multiply = 0")
        for k, i, v in ALL:
            self.assertRegex(declaration(f"ch_spv_{v}_modifier"),
                             rf"value = 0\s+if = \{{\s+limit = \{{\s+has_variable = ch_sp_{k}_on\s+ch_spv_{k} = {i}\s+\}}"
                             rf"\s+add = ch_sp_{k}_fit_value\s", v)

    def test_each_has_its_texts_and_the_panel_shows_them(self):
        widget = read(WIDGET)
        row, tiles = gui_type(widget, "ch_sp_pick_row"), gui_type(widget, "te_ch_sec_specialties")
        for k, i, v in ALL:
            with self.subTest(variant=v):
                self.assertIn(f"$ch_sp_{k}$", self.loc[f"ch_spv_{v}_full"])
                self.assertIn(f"GetStaticModifier('ch_spv_{v}_modifier')", self.loc[f"ch_spv_{v}_full"])
                self.assertIn(self.loc[f"ch_spv_{v}"], self.loc[f"ch_spv_{k}_ordinary"], "how to unlock it")
                for part, suffix in (("name", ""), ("full", "_full")):
                    self.assertIn(f"ScriptValue('ch_spv_{k}'), '(CFixedPoint){i}' ), 'ch_spv_{v}{suffix}'",
                                  self.loc[f"ch_spv_{k}_{part}"])
                    self.assertIn(f"GetVariableValue('ch_spr_variant'), '(CFixedPoint){i}' ), 'ch_spv_{v}{suffix}'",
                                  self.loc[f"ch_spv_{k}_row_{part}"])
        for k in VARIANTS:
            self.assertIn(f'text = "ch_spv_{k}_row_name"', row)
            self.assertIn(f'text = "ch_spv_{k}_name"', tiles)
            self.assertIn(f"$ch_spv_{k}_full$", self.loc[f"ch_sp_{k}_tt"])
            self.assertIn(f"$ch_spv_{k}_row_full$", self.loc[f"ch_sp_{k}_pick_tt"])

    def test_the_revival_counts_every_revived_language(self):
        """The generic revival and the constructed language are not classical ones."""
        every = set(re.findall(r"amendment_langreform_revived_\w+", read(ROOT / "common/scripted_triggers/misc_triggers.txt")))
        self.assertEqual(set(re.findall(r"amendment_langreform_\w+", block(read(TRIGGERS), "ch_spv_is_classical_revival"))), every)

    def test_the_carnival_city_is_a_fifth_of_our_arts(self):
        """Art academies and the tourism industry are all of bg_arts; the state's share is asked as five times its levels."""
        values = read(VALUES)
        self.assertIn("multiply = 5\n\tsubtract = owner.ch_spv_arts_total", block(values, "ch_spv_arts_fifth"))
        levels = set(re.findall(r"b:(building_\w+)\.level", block(values, "ch_spv_arts_levels")))
        self.assertEqual(levels, {"building_art_academy", "building_tourism_industry"})
        self.assertIn("ch_spv_arts_fifth >= 0", block(read(TRIGGERS), "ch_spv_is_carnival_republic"))

    def test_an_accepted_science_prize_is_counted(self):
        accept = block(read(PRIZES), "te_wp_accept")
        self.assertRegex(accept, r"has_role = character_role_te_scientist[\s\S]*change_variable = \{ name = te_wp_science_won add = 1 \}")
        self.assertIn("var:te_wp_science_won >= 3", block(read(TRIGGERS), "ch_spv_is_laureates"))


if __name__ == "__main__":
    unittest.main()
