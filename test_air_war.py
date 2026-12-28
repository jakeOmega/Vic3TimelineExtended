"""Strategic air war (docs/systems/mod_systems/air_war.md).

Holds what a mistake would hide: every way in reads the rule, the record is cleared whole, each modifier is added at one
site and dropped before it, the aircraft weights are the units' own, and the figures typed in the text are the script's.
"""
import re
import unittest
from pathlib import Path

from test_proxy_war import _block, _read

ROOT = Path(__file__).resolve().parent
TRIGGERS = _read("common/scripted_triggers/te_air_war_triggers.txt")
EFFECTS = _read("common/scripted_effects/te_air_war_effects.txt")
VALUES = _read("common/script_values/te_air_war_values.txt")
MODIFIERS = _read("common/static_modifiers/te_air_war_modifiers.txt")
BUTTONS = _read("common/scripted_buttons/te_air_war_buttons.txt")
ENTRY = _read("common/journal_entries/je_te_air_war.txt")
EVENTS = _read("events/te_air_war_events.txt")
UNITS = _read("common/combat_unit_types/extra_combat_units.txt")
WAR_SUPPORT = _read("common/script_values/zz_te_war_support_injections.txt")
LOC = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))
STATE_VARS = {"te_aw_ind", "te_aw_rail", "te_aw_city", "te_aw_rng"}


def _value(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)\s*$", VALUES, re.M)[1])


def _modifier(name):
    return {k: float(v) for k, v in re.findall(r"^\t(\w+) = (-?[\d.]+)$", _block(MODIFIERS, name), re.M)}


def _text(key):
    return re.search(rf'^ {re.escape(key)}:0 "(.*)"$', LOC, re.M)[1]


class TeardownTests(unittest.TestCase):
    def test_every_way_in_reads_the_rule_and_the_war(self):
        self.assertIn("te_air_war_enabled", _block(TRIGGERS, "te_air_war_on"))
        for name in ("te_aw_runs", "te_aw_stands"):
            with self.subTest(trigger=name):
                body = _block(TRIGGERS, name)
                self.assertIn("te_air_war_on = yes", body)
                self.assertIn("is_at_war = yes", body)

    def test_the_rule_is_off_by_default(self):
        rules = _read("common/game_rules/extra_game_rules.txt")
        self.assertIn("default = te_air_war_disabled", _block(rules, "te_air_war_rule"))

    def test_the_concepts_stay_out_of_the_encyclopedia_with_it(self):
        off = "default = te_air_war_disabled" in _read("common/game_rules/extra_game_rules.txt")
        concepts = _read("common/game_concepts/extra_concepts.txt")
        for name in ("concept_te_aw_campaign", "concept_te_aw_strength"):
            with self.subTest(concept=name):
                self.assertEqual("shown_in_encyclopedia = no" in _block(concepts, name), off)

    def test_the_entry_ends_with_the_record(self):
        outcome = _block(ENTRY, "je_te_air_war").split("outcome = {")[1]
        self.assertIn("te_aw_stands = no", outcome)
        self.assertIn("te_aw_end = yes", outcome)

    def test_end_clears_every_country_variable(self):
        used = set(re.findall(r"(?<!global_)(?<!local_)\bset_variable = (?:\{ name = )?(te_aw_\w+)",
                              EFFECTS + BUTTONS + EVENTS))
        cleared = set(re.findall(r"remove_variable = (te_aw_\w+)", _block(EFFECTS, "te_aw_end")))
        self.assertEqual(used - STATE_VARS, cleared)

    def test_a_state_drops_its_damage_with_the_rule(self):
        body = _block(EFFECTS, "te_aw_state_month")
        self.assertIn("te_air_war_on = no", body)
        for var in STATE_VARS - {"te_aw_rng"}:
            self.assertIn(f"remove_variable = {var}", body)


class ModifierTests(unittest.TestCase):
    def test_one_site_each_and_dropped_first(self):
        names = re.findall(r"^(te_aw_\w+_modifier) = \{", MODIFIERS, re.M)
        self.assertEqual(len(names), 5)
        for name in names:
            with self.subTest(modifier=name):
                self.assertEqual(EFFECTS.count(f"name = {name}"), 1)
                self.assertEqual(EFFECTS.count(f"remove_modifier = {name}"), 1)
        for refresh, drop in (("te_aw_refresh_state", "te_aw_drop_state_modifiers"),
                              ("te_aw_refresh_country", "te_aw_drop_country_modifiers")):
            body = _block(EFFECTS, refresh)
            self.assertLess(body.index(drop), body.index("te_aw_add_losses" if "country" in refresh else "add_modifier"))

    def test_the_war_support_lines_are_per_war(self):
        for key in ("WAR_SUPPORT_TE_AW_CITIES_BOMBED", "WAR_SUPPORT_TE_AW_HARDENED"):
            with self.subTest(line=key):
                before = WAR_SUPPORT[:WAR_SUPPORT.index(key)]
                self.assertIn("is_war_participant = scope:te_aw_ws_bomber", before[-300:])


class AirBaseTests(unittest.TestCase):
    BUILDING = _read("common/buildings/05_zz_te_air_base.txt")
    METHOD = _read("common/production_methods/te_air_base_pms.txt")

    def test_hidden_with_the_rule_and_built_by_governments(self):
        body = _block(self.BUILDING, "building_air_base")
        self.assertRegex(body, r"potential = \{\s*te_air_war_on = yes\s*\}")
        self.assertIn("te_aw_may_build_base = yes", body)
        self.assertRegex(body, r"can_build_private = \{\s*always = no\s*\}")

    def test_the_dead_match_the_staff(self):
        soldiers, officers = (int(re.search(rf"building_employment_{t}_add = (\d+)", self.METHOD)[1])
                              for t in ("soldiers", "officers"))
        self.assertEqual(soldiers + officers, 1000)
        kill = _block(EFFECTS, "te_aw_kill_crews_here")
        self.assertIn(f"value = {soldiers // 10} pop_type = soldiers", kill)
        self.assertIn(f"value = {officers // 10} pop_type = officers", kill)

    def test_the_base_buys_nothing(self):
        """The raids pay for fuel already, and a fuel input would need an emissions and a capture group."""
        self.assertNotIn("goods_input", self.METHOD)

    def test_one_figure_for_the_battalions_a_level_serves(self):
        served = float(re.search(r"state_te_aw_base_add = (\d+)", self.METHOD)[1])
        self.assertEqual(served, _value("te_aw_per_level"))
        self.assertIn(f"serves #v {served:.0f}#! battalions", _text("building_air_base_desc"))
        self.assertEqual(_value("te_aw_unbased_mult"), 0.5)  # "half strength" in the texts

    def test_every_aircraft_needs_a_base(self):
        units = r"combat_unit_type_\w+"
        self.assertEqual(set(re.findall(units, _block(VALUES, "te_aw_battalions"))),
                         set(re.findall(units, _block(VALUES, "te_aw_force_now"))))


class InfamyTests(unittest.TestCase):
    def test_cities_alone_cost_infamy_and_less_than_fades(self):
        """Infamy fades by 5 a year (BASE_YEARLY_INFAMY_DECAY_RATE), so bombing alone never makes a country infamous."""
        self.assertLess(_value("te_aw_infamy_per_effort") * _value("te_aw_effort_max") * 12, 5)
        self.assertEqual(EFFECTS.count("change_infamy"), 1)
        for key in ("te_aw_industry_button_tt", "te_aw_rail_button_tt"):
            self.assertIn("costs no [concept_infamy]", _text(key))
        self.assertNotIn("costs no [concept_infamy]", _text("te_aw_cities_button_tt"))


class DisarmamentTests(unittest.TestCase):
    def test_treaties_and_collapse_take_the_base_with_the_military_base(self):
        for path in ("common/treaty_articles/107_dmz_and_disarmament.txt",
                     "common/scripted_effects/treaty_article_effects.txt",
                     "common/scripted_effects/extra_effects.txt",
                     "common/scripted_triggers/te_treaty_ai_demand_triggers.txt"):
            text = _read(path)
            for verb in ("has_building", "remove_building"):
                with self.subTest(file=path, verb=verb):
                    self.assertEqual(text.count(f"{verb} = building_air_base"),
                                     text.count(f"{verb} = building_military_base"))

    def test_none_is_built_in_a_demilitarized_zone(self):
        body = _block(_read("common/buildings/05_zz_te_air_base.txt"), "building_air_base")
        self.assertIn("NOT = { has_variable = has_demilitarized_zone }", body)


class BalanceTests(unittest.TestCase):
    def test_strength_counts_each_aircraft_by_its_offense(self):
        offense = {}
        for name in re.findall(r"^(combat_unit_type_\w+)\s*=\s*\{", UNITS, re.M):
            body = _block(UNITS, name)
            if "combat_unit_group_aircraft" in body:
                offense[name] = float(re.search(r"unit_offense_add = ([\d.]+)", body)[1])
        body = _block(VALUES, "te_aw_force_now")
        weights = {n: float(w or 1) for n, w in
                   re.findall(r'unit_type:(combat_unit_type_\w+)\)"(?: multiply = ([\d.]+))?', body)}
        self.assertEqual(set(weights), set(offense))
        first = offense["combat_unit_type_bomber_aircraft"]
        for name, weight in weights.items():
            with self.subTest(unit=name):
                self.assertAlmostEqual(weight, offense[name] / first, delta=0.02 * weight)
        away = _modifier("te_aw_away_modifier")
        for name in offense:
            for side in ("offense", "defense"):
                self.assertIn(f"unit_{name}_{side}_mult", away)

    def test_figures_in_the_text(self):
        industry = _modifier("te_aw_industry_damage_modifier")["building_group_bg_manufacturing_throughput_add"]
        rail = _modifier("te_aw_rail_damage_modifier")["state_infrastructure_mult"]
        away = _modifier("te_aw_away_modifier")["unit_combat_unit_type_bomber_aircraft_offense_mult"]
        self.assertIn(f"#G {-industry:.0%}#!", _text("te_aw_industry_button_tt"))
        self.assertIn(f"#G {-rail:.0%}#!", _text("te_aw_rail_button_tt"))
        self.assertIn(f"#R {-away:.0%}#!", _text("te_aw_more_button_tt"))
        self.assertIn(f"#G {-away:.0%}#!", _text("te_aw_less_button_tt"))
        self.assertIn(f"#G {1 - _value('te_aw_shelter_mult'):.0%}#!", _text("te_aw.1.a_tt"))
        self.assertIn(f"{_value('te_aw_region_share'):.0%} of its damage", _text("concept_te_aw_campaign_desc"))
        self.assertIn("value = 1.25", _block(VALUES, "te_aw_home_share"))
        self.assertIn("#G 25%#! more", _text("te_aw_home_button_tt"))

    def test_bombed_cities_harden_after_eight_months(self):
        body = _block(VALUES, "te_aw_terror_support")
        step = float(re.search(r"multiply = ([\d.]+)", body)[1])
        start = float(re.search(r"subtract = ([\d.]+)", body)[1])
        self.assertEqual(start / step, 8)
        self.assertIn("After eight months", _text("te_aw_cities_button_tt"))


if __name__ == "__main__":
    unittest.main()
