"""The extra choices some countries have (Jake, 2026-12-24): event options, four revived tongues, two kinds of
Antarctic station, Geothermal Fields, Regimental Chaplains and the Chief Physicist."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(rel):
    return re.sub(r"#[^\n]*", "", (ROOT / rel).read_text(encoding="utf-8-sig"))


def block(text, name):
    m = re.search(r"(?m)^" + re.escape(name) + r" = \{", text)
    assert m, name
    return text[m.end():text.index("\n}", m.end())]


def fields(body):
    return {k: float(v) for k, v in re.findall(r"(?m)^\s+(\w+) = (-?[\d.]+)\s*$", body)}


SPACE = read("common/static_modifiers/space_race_modifiers.txt")
EXTRA = read("common/static_modifiers/extra_modifiers.txt")


class EventOptions(unittest.TestCase):
    def test_the_space_choices_fly_as_the_ordinary_ones_do(self):
        for new, old in (("sr_choice_orbital_party_hero", "sr_choice_orbital_military"),
                         ("sr_choice_mars_private", "sr_choice_mars_direct")):
            self.assertEqual(fields(block(SPACE, new)), fields(block(SPACE, old)), new)

    def test_every_extra_option_is_gated_and_never_the_default(self):
        for path, name, gate in (
                ("events/space_race_events.txt", "space_race_events.80.party_hero", "sr_party_hero_open"),
                ("events/space_race_events.txt", "space_race_events.83.private", "sr_private_expedition_open"),
                ("events/environmentalism_events.txt", "environmentalism_events.5.seeds", "gw_seed_keepers_open"),
                ("events/environmentalism_events.txt", "environmentalism_events.6.nansen", "gw_nansen_open"),
                ("events/te_demog_wave_events.txt", "te_demog_wave.8.revival", "law_ministry_of_culture")):
            text = read(path)
            i = text.index(f"name = {name}\n")
            option = text[i:text.index("\n\t}\n", i)]
            self.assertIn(gate, option.split("ai_chance")[0], name)
            self.assertNotIn("default_option", option, name)

    def test_the_climate_events_wait_for_their_new_answers(self):
        text = read("events/environmentalism_events.txt")
        for n, mod in ((5, "crop_failure_seed_keepers_modifier"), (6, "climate_refugee_nansen_modifier")):
            self.assertIn(f"has_modifier = {mod}", block(text, f"environmentalism_events.{n}"))


class Antarctic(unittest.TestCase):
    KINDS = ("te_antarctic_station_modifier", "te_antarctic_station_heroic", "te_antarctic_station_whalers")

    def test_a_station_gives_one_kind_of_research(self):
        effects = read("common/scripted_effects/te_global_commons_un_effects.txt")
        for name, verb in (("te_antarctic_station_refresh", "add_modifier"),
                           ("te_antarctic_station_kind_set", "add_modifier"),
                           ("te_antarctic_station_research_off", "remove_modifier")):
            body = block(effects, name)
            for kind in self.KINDS:
                self.assertRegex(body, verb + r" = (\{ name = )?" + kind + r"\b", name)
        on = block(read("common/scripted_triggers/te_global_commons_un_triggers.txt"), "te_antarctic_station_research_on")
        self.assertEqual(set(re.findall(r"has_modifier = (\w+)", on)), set(self.KINDS))

    def test_the_kind_is_settled_before_the_station_counts(self):
        decision = block(read("common/decisions/te_global_commons_un_decisions.txt"),
                         "te_decision_open_antarctic_station")
        self.assertLess(decision.index("te_antarctic_station_kind_set = yes"),
                        decision.index("set_variable = { name = te_antarctic_station value"))


class Methods(unittest.TestCase):
    def test_geothermal_is_counted_by_the_grid_as_it_makes(self):
        made = fields(block(read("common/production_methods/extra_pms.txt"), "pm_geothermal_fields"))
        grid = read("common/script_values/power_grid_values.txt")
        self.assertIn("has_active_production_method = pm_geothermal_fields } add = %d }"
                      % made["goods_output_electricity_add"], grid)

    def test_chaplains_need_the_ministry_and_an_established_church(self):
        body = block(read("common/production_methods/barracks_training_pms.txt"), "pm_regimental_chaplains")
        laws = json.loads((ROOT / "vanilla_parsed/common/laws.json").read_text(encoding="utf-8"))
        church = {k for k, v in laws.items() if "lawgroup_church_and_state" in json.dumps(v)[:400]}
        shut = set(re.findall(r"law_\w+", body.split("disallowing_laws = {")[1].split("}")[0]))
        self.assertEqual(church - shut, {"law_state_religion", "law_caesaropapism", "law_millet_system",
                                         "law_people_of_the_book"})
        self.assertEqual(re.findall(r"law_\w+", body.split("unlocking_laws = {")[1].split("}")[0]),
                         ["law_ministry_of_religion"])


class ChiefPhysicist(unittest.TestCase):
    def test_five_percent_each_ten_at_most(self):
        self.assertEqual(fields(block(EXTRA, "te_lum_chief_physicist")),
                         {"country_nuclear_program_progress_mult": 0.05})
        effects = read("common/scripted_effects/te_lum_effects.txt")
        cap = effects.index("limit = { var:te_lum_b_phys > 2 }")
        self.assertLess(cap, effects.index("te_lum_bonus = { K = phys MOD = te_lum_chief_physicist }"))
        self.assertIn("remove_modifier = te_lum_chief_physicist", block(effects, "te_lum_country_teardown"))

    def test_who_refuses(self):
        body = block(read("common/scripted_triggers/te_lum_triggers.txt"), "te_lum_would_build")
        self.assertEqual(set(re.findall(r"ideology:(\w+)", body)),
                         {"ideology_pacifist", "ideology_humanitarian", "ideology_humanitarian_royalist"})


if __name__ == "__main__":
    unittest.main()
