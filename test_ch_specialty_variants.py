"""Cultural Hegemony specialty variants: each takes the ordinary modifier's place at the same fit.

A variant (docs/systems/mod_systems/cultural_hegemony.md, "Variants") needs a trigger, a place in its specialty's
script value, a modifier, a declaration, an "off" gate on the ordinary declaration and its texts. A new one adds a
row to VARIANTS, and the failures are the checklist.
"""
import json
import re
import unittest
from pathlib import Path

from test_cultural_hegemony_specialties import EFFECTS, JE, KEYS, LOC_DIR, WIDGET, block, gui_type, read
from test_grand_monument_registry import BUILT, LANDMARKS

ROOT = Path(__file__).resolve().parent
TRIGGERS = ROOT / "common/scripted_triggers/ch_specialty_variant_triggers.txt"
VALUES = ROOT / "common/script_values/ch_specialty_variant_values.txt"
MODIFIERS = ROOT / "common/static_modifiers/ch_specialty_variant_modifiers.txt"
CONCEPTS = ROOT / "common/game_concepts/extra_concepts.txt"
CENSUS = ROOT / "common/scripted_effects/cultural_hegemony_effects.txt"
EVENTS = ROOT / "common/scripted_effects/ch_world_event_effects.txt"
ON_ACTIONS = ROOT / "common/on_actions/cultural_hegemony_on_actions.txt"
CUSTOM_LOC = ROOT / "common/customizable_localization/cultural_hegemony_custom_loc.txt"
PRIZES = ROOT / "common/scripted_effects/te_world_event_effects.txt"

# specialty -> its variants, first match first
VARIANTS = {
    "cuisine": ("wine_country", "tea_ceremony", "coffeehouse", "spice_table", "fast_food_empire"),
    "language": ("classical_revival", "new_tongue"),
    "faith": ("holy_see", "holy_places", "new_revelation"),
    "science": ("laureates",),
    "fashion": ("haute_couture", "porcelain_road"),
    "music": ("opera_season", "carnival_republic", "songs_of_the_diaspora"),
    "art": ("treasures",),
    "tourism": ("pilgrim_road",),
    "finance": ("discreet_banking",),
    "commerce": ("free_port",),
    "industry": ("heroes_of_labor",),
    "ideology": ("beacon_of_liberty",),
    "prosperity": ("land_of_opportunity",),
    "sport": ("hosts_of_the_games",),
    "cinema": ("happiest_place",),
    "digital": ("home_of_the_console",),
    "space": ("cosmonauts_smile",),
}
# the forms one country has at a time, picked at the census by ch_spv_score_<name>
ONE_HOLDER = ("treasures", "discreet_banking", "free_port", "heroes_of_labor", "land_of_opportunity", "hosts_of_the_games",
              "fast_food_empire", "porcelain_road", "songs_of_the_diaspora")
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
                # the condition and the bonuses are a concept, which the unlock lists link for a form not held yet
                desc = self.loc[f"concept_ch_spv_{v}_desc"]
                self.assertIn(f"$ch_sp_{k}$", desc)
                self.assertIn(f"GetStaticModifier('ch_spv_{v}_modifier')", desc)
                self.assertIn(f"$concept_ch_spv_{v}_desc$", self.loc[f"ch_spv_{v}_full"])
                self.assertEqual(self.loc[f"concept_ch_spv_{v}"], self.loc[f"ch_spv_{v}"])
                self.assertIn(f"\nconcept_ch_spv_{v} = {{}}\n", read(CONCEPTS))
                for part, suffix in (("name", ""), ("full", "_full")):
                    self.assertIn(f"ScriptValue('ch_spv_{k}'), '(CFixedPoint){i}' ), 'ch_spv_{v}{suffix}'",
                                  self.loc[f"ch_spv_{k}_{part}"])
                    self.assertIn(f"GetVariableValue('ch_spr_variant'), '(CFixedPoint){i}' ), 'ch_spv_{v}{suffix}'",
                                  self.loc[f"ch_spv_{k}_row_{part}"])
        for k in VARIANTS:
            self.assertIn(f'text = "ch_spv_{k}_row_name"', row)
            # Digital Culture's tile has a shorter name for its ordinary form
            tile = "tile" if k == "digital" else "name"
            self.assertIn(f'text = "ch_spv_{k}_{tile}"', tiles)
            self.assertIn(f"$ch_spv_{k}_full$", self.loc[f"ch_sp_{k}_tt"])
            self.assertIn(f"'ch_spv_{k}_ordinary'", self.loc[f"ch_spv_{k}_full"])
            self.assertIn(f"'ch_spv_{k}_row_ordinary'", self.loc[f"ch_spv_{k}_row_full"])
            for v in VARIANTS[k]:
                self.assertIn(f"[concept_ch_spv_{v}]\\n$ch_spv_{v}_reqs_panel$", self.loc[f"ch_spv_{k}_ordinary"])
                self.assertIn(f"[concept_ch_spv_{v}]\\n$ch_spv_{v}_reqs_row$", self.loc[f"ch_spv_{k}_row_ordinary"])

    def test_each_condition_is_shown_met_or_not(self):
        """ch_spv_ok_<form>_<n> repeats the trigger's conditions, and the texts mark each one."""
        def flat(text):
            return re.sub(r"\s+", " ", re.sub(r"#.*", "", text)).strip()

        def body(text, name):
            inner = block(text, name)
            return flat(inner[inner.index("{") + 1:].rstrip().removesuffix("}"))

        triggers, values = read(TRIGGERS), read(VALUES)
        for _, _, v in ALL:
            with self.subTest(form=v):
                asked = body(triggers, f"ch_spv_{'may' if v in ONE_HOLDER else 'is'}_{v}")
                shown, n = [], 1
                while re.search(rf"(?m)^ch_spv_ok_{v}_{n} = ", values):
                    part = body(values, f"ch_spv_ok_{v}_{n}")
                    shown.append(re.fullmatch(r"value = 0 if = \{ limit = \{ (.*) \} add = 1 \}", part).group(1))
                    self.assertIn(f"ScriptValue('ch_spv_ok_{v}_{n}')", self.loc[f"ch_spv_{v}_reqs_panel"])
                    n += 1
                entry = ["has_journal_entry = je_cultural_hegemony"] if v in ONE_HOLDER else []
                self.assertEqual(asked, " ".join(entry + shown))

    def test_a_row_shows_the_player_and_the_panel_its_country(self):
        for key, text in self.loc.items():
            if re.fullmatch(r"ch_spv_\w+_panel", key):
                self.assertNotIn("GetPlayer", text, key)
                row = key.removesuffix("_panel") + "_row"
                self.assertEqual(re.sub(r"\bCountry\.(?=MakeScope|GetName|GetCustom)", "GetPlayer.", text).replace("_panel'", "_row'"),
                                 self.loc[row], key)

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

    def test_a_form_with_one_holder_is_picked_at_the_census(self):
        triggers, values, census = read(TRIGGERS), read(VALUES), block(read(CENSUS), "ch_yearly_global_update")
        self.assertEqual(tuple(re.findall(r"ch_spv_pick = \{ V = (\w+) \}", census)), ONE_HOLDER)
        self.assertGreater(census.index("ch_spv_pick"), census.index("ch_sp_census_one = { K = space }"))
        self.assertLess(census.index("ch_spv_pick"), census.index("ch_sp_ai_choose"))
        self.assertEqual(sorted(re.findall(r"(?m)^ch_spv_may_(\w+) = \{", triggers)), sorted(ONE_HOLDER))
        self.assertEqual(sorted(re.findall(r"(?m)^ch_spv_score_(\w+) = \{", values)), sorted(ONE_HOLDER))
        for v in ONE_HOLDER:
            with self.subTest(form=v):
                holder = block(triggers, f"ch_spv_is_{v}")
                self.assertIn(f"has_variable = ch_spv_holds_{v}", holder)
                self.assertIn(f"ch_spv_may_{v} = yes", holder)
                self.assertIn("has_journal_entry = je_cultural_hegemony", block(triggers, f"ch_spv_may_{v}"))
                self.assertIn(f"global_var:ch_spv_holder_{v}", block(values, f"ch_spv_held_{v}"))
                self.assertIn("$ch_spv_one_holder$", self.loc[f"concept_ch_spv_{v}_desc"])
                held = self.loc[f"ch_spv_{v}_held_panel"]
                self.assertIn(f"'ch_spv_{v}_held_panel'", self.loc[f"ch_spv_{v}_reqs_panel"])
                for read_out in (f"'ch_spv_holder_{v}'", f"'ch_spv_shown_{v}'", f"'ch_spv_lead_{v}'", f"'ch_spv_need_{v}'"):
                    self.assertIn(read_out, held)

    def test_the_holder_changes_only_after_two_counts(self):
        pick = block(read(EFFECTS), "ch_spv_pick")
        self.assertRegex(pick, r"global_var:ch_spv_top >= \{\s+value = global_var:ch_spv_now\s+multiply = ch_spv_rival_lead\s+\}")
        self.assertRegex(pick, r"value = var:ch_spv_rival_\$V\$\s+add = 11\s+\}\s+\}\s+remove_variable = ch_spv_rival_\$V\$\s+"
                               r"remove_variable = ch_spv_holds_\$V\$")
        self.assertIn("ch_spv_rival_lead = 1.25", read(VALUES))
        self.assertIn("25% more at two yearly recounts in a row", self.loc["ch_spv_one_holder"])

    def test_the_ancient_monuments_are_those_built_by_500(self):
        listed = re.findall(r"var:\$LANDMARK\$ = flag:(\w+)", block(read(TRIGGERS), "ch_spv_ancient_landmark"))
        self.assertEqual(listed, sorted(lm.key for lm in LANDMARKS if BUILT.get(lm.key, 9999) <= 500))

    def test_every_religion_has_one_holy_place_and_the_panel_names_it(self):
        places = re.findall(r"country_has_state_religion = rel:(\w+)\n\t\t\tch_spv_holds_place = \{ PLACE = (STATE_\w+) \}",
                            block(read(TRIGGERS), "ch_spv_is_pilgrim_road"))
        vanilla = set(json.loads(read(ROOT / "vanilla_parsed/common/religions.json")))
        self.assertEqual({r for r, _ in places}, vanilla - {"animist", "atheist"})
        self.assertEqual(len({r for r, _ in places}), len(places))
        named = block(read(CUSTOM_LOC), "ch_spv_holy_place")
        for religion, state in places:
            self.assertRegex(named, rf"country_has_state_religion = rel:{religion} \}}\s+localization_key = ch_spv_holy_place_{religion}\n")
            self.assertEqual(self.loc[f"ch_spv_holy_place_{religion}"], f"${state}$")

    def test_the_company_forms_know_every_prestige_good(self):
        goods = json.loads(read(ROOT / "vanilla_parsed/common/prestige_goods.json"))
        for form, base in (("fast_food_empire", "groceries"), ("porcelain_road", "porcelain")):
            listed = set(re.findall(r"can_potentially_produce_prestige_goods = (\w+)", block(read(TRIGGERS), f"ch_spv_may_{form}")))
            known = {k for k, v in goods.items() if f'"base_good": ["=", "{base}"]' in json.dumps(v)}
            self.assertEqual(listed, known, form)

    def test_wars_and_hostings_are_counted(self):
        opened = block(read(ON_ACTIONS), "ch_spv_war_opened")
        self.assertEqual(opened.count("set_variable = { name = ch_spv_war_month value = te_history_month_index }"), 3)
        self.assertIn("NOT = { this = scope:ch_spv_attacked }", opened)
        self.assertIn("ch_spv_peace_years >= 30", block(read(TRIGGERS), "ch_spv_may_discreet_banking"))
        self.assertIn("change_variable = { name = ch_we_$E$_times add = 1 }", read(EVENTS))
        for event in ("games", "cup"):
            self.assertIn(f"add = var:ch_we_{event}_times", block(read(VALUES), "ch_spv_score_hosts_of_the_games"))


if __name__ == "__main__":
    unittest.main()
