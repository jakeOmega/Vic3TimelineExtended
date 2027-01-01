"""Source-capture coverage, validity, costs and regeneration regressions."""

from decimal import Decimal
from pathlib import Path
import unittest

import gen_law_consistency as law_gen
import pm_carbon_capture as capture
import pm_emissions as emissions
from test_building_emissions import body, parsed, scalar, workforce

ROOT = Path(__file__).resolve().parent


class CaptureGeneratorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.state = emissions.load_state(ROOT)
        cls.methods = cls.state.mod_parsers["PMs"].data
        cls.groups = cls.state.mod_parsers["PM Groups"].data
        cls.catalog, cls.attachments, cls.exceptions = capture.capture_catalog(cls.state)

    def test_all_fuel_consumers_are_captured_or_explicitly_exempt(self):
        exempt = {(b, g, m) for b, g, m, _ in self.exceptions}
        for building, value in self.state.mod_parsers["Buildings"].data.items():
            for group in body(emissions.unwrap(value), "production_method_groups"):
                if group.startswith(capture.PREFIX):
                    continue
                for pm in body(emissions.unwrap(self.groups[group]), "production_methods"):
                    if not any(capture.fuel_recipe(self.methods[pm], pm)):
                        continue
                    with self.subTest(building=building, group=group, pm=pm):
                        if (building, group, pm) not in exempt:
                            self.assertIn(capture.PREFIX + group.removeprefix("pmg_"), self.attachments[building])
                            classes = self.catalog[group][0]
                            self.assertIn(pm, classes[capture.fuel_recipe(self.methods[pm], pm)])

    def choices(self, source, pm, technologies, mandate=False, law=None):
        """Capture controls a building running source method `pm` may select
        (`law`: one more law in force, such as a Capture Standard)."""
        group = capture.PREFIX + source.removeprefix("pmg_")
        valid = []
        for name in body(emissions.unwrap(self.groups[group]), "production_methods"):
            method = emissions.unwrap(self.methods[name])
            forbidden = emissions.unwrap(method.get("disallowing_laws", []))
            if mandate and capture.MANDATE in forbidden:
                continue
            if law and law in forbidden:
                continue
            gate = body(method, "unlocking_production_methods") if "unlocking_production_methods" in method else []
            needs = body(method, "unlocking_technologies") if "unlocking_technologies" in method else []
            if (not gate or pm in gate) and set(needs) <= technologies:
                valid.append(name)
        return valid

    def test_every_source_method_has_a_valid_mandated_choice(self):
        # A Tier-II-researched owner must have a valid choice for every source
        # PM, including zero-fuel/feedstock variants and alternative boilers.
        for source, (classes, exempt, _, _) in self.catalog.items():
            source_pms = body(emissions.unwrap(self.groups[source]), "production_methods")
            for pm in source_pms:
                valid = self.choices(source, pm, {"carbon_capture_and_storage"}, mandate=True)
                with self.subTest(source=source, pm=pm):
                    self.assertEqual(len(valid), 1)
                    self.assertIn("_na_" if pm in exempt else "_2_", valid[0])
            self.assertEqual(set(source_pms), set(exempt) | {p for names in classes.values() for p in names})

    def test_each_capture_standard_leaves_its_own_tier_and_up(self):
        # Capture Standard n (te_capture_standard_laws.txt) forbids No Carbon
        # Capture and every tier below n. With the technologies through tier n,
        # each source method keeps a valid choice: tier n and above, or Not
        # Applicable where nothing burns.
        techs = [tier[3] for tier in capture.TIERS]
        for n, law in enumerate(capture.STANDARDS, start=1):
            known = set(techs[:n])
            for source, (classes, exempt, _, _) in self.catalog.items():
                for pm in body(emissions.unwrap(self.groups[source]), "production_methods"):
                    valid = self.choices(source, pm, known, law=law)
                    with self.subTest(law=law, source=source, pm=pm):
                        if pm in exempt:
                            self.assertEqual(len(valid), 1)
                            self.assertIn("_na_", valid[0])
                        else:
                            self.assertEqual([v.split("_")[3] for v in valid], [str(n)])

    def test_no_capture_and_not_applicable_are_never_offered_together(self):
        # Without the mandate, an exempt source method offers only "Capture Not
        # Applicable"; an eligible one offers "No Carbon Capture" and its tiers.
        researched = {tech for _, _, _, tech in capture.TIERS}
        for source, (_, exempt, _, _) in self.catalog.items():
            token = source.removeprefix("pmg_")
            none, na = "pm_no_carbon_capture_" + token, "pm_carbon_capture_na_" + token
            for pm in body(emissions.unwrap(self.groups[source]), "production_methods"):
                with self.subTest(source=source, pm=pm):
                    for technologies in (set(), researched):
                        valid = self.choices(source, pm, technologies)
                        if pm in exempt:
                            self.assertEqual(valid, [na])
                        else:
                            self.assertEqual(valid[0], none)
                            self.assertEqual(len(valid), 1 + len(capture.TIERS) * bool(technologies))
                            self.assertNotIn(na, valid)

    def test_automation_and_process_controls_are_independent(self):
        self.assertEqual(len(self.attachments["building_steel_mill"]), 2)
        self.assertEqual(len(self.attachments["building_arms_industry"]), 2)
        self.assertEqual(self.attachments["building_arms_industry"][1], self.attachments["building_artillery_foundry"][1])

    def test_stationary_mine_pumps_but_not_mobile_excavators(self):
        source = "pmg_steam_automation_building_iron_mine"
        classes, exempt, _, _ = self.catalog[source]
        self.assertIn("pm_steam_donkey_mine", classes[(Decimal(4), Decimal(0))])
        self.assertIn("pm_dragline_excavators_iron_mine", exempt)

    def test_coal_mine_pumps_and_donkey_are_stationary_capture_sources(self):
        # Their coal is netted from the output, not listed as an input.
        building = "building_coal_mine"
        self.assertIn("pmg_carbon_capture_mining_equipment_building_coal_mine", self.attachments[building])
        self.assertIn("pmg_carbon_capture_steam_automation_building_coal_mine", self.attachments[building])
        pumps = self.catalog["pmg_mining_equipment_building_coal_mine"][0]
        self.assertEqual(pumps[(Decimal(10), Decimal(0))], ["pm_atmospheric_engine_pump_building_coal_mine"])
        self.assertEqual(pumps[(Decimal(15), Decimal(0))], ["pm_condensing_engine_pump_building_coal_mine"])
        classes, exempt, _, _ = self.catalog["pmg_steam_automation_building_coal_mine"]
        self.assertEqual(classes[(Decimal(3), Decimal(0))], ["pm_steam_donkey_building_coal_mine"])
        self.assertIn("pm_dragline_excavators_coal_mine", exempt)

    def test_graphite_mine_copies_buy_the_coal_they_burn(self):
        # The Graphite Mine runs its own copy of the Coal Mine's groups
        # (gen_mine_coproducts.py), which lists the netted coal as an input, so
        # the same fuel classes are captured in its own groups.
        building = "building_graphite_mine"
        self.assertIn("pmg_carbon_capture_mining_equipment_building_graphite_mine", self.attachments[building])
        self.assertIn("pmg_carbon_capture_steam_automation_building_graphite_mine", self.attachments[building])
        self.assertNotIn("pmg_carbon_capture_mining_equipment_building_coal_mine", self.attachments[building])
        pumps = self.catalog["pmg_mining_equipment_building_graphite_mine"][0]
        self.assertEqual(pumps[(Decimal(10), Decimal(0))], ["pm_atmospheric_engine_pump_building_graphite_mine"])
        self.assertEqual(pumps[(Decimal(15), Decimal(0))], ["pm_condensing_engine_pump_building_graphite_mine"])
        classes, exempt, _, _ = self.catalog["pmg_steam_automation_building_graphite_mine"]
        self.assertEqual(classes[(Decimal(3), Decimal(0))], ["pm_steam_donkey_building_graphite_mine"])
        self.assertIn("pm_dragline_excavators_graphite_mine", exempt)

    def test_feedstock_transport_and_synthetic_fuel_exceptions(self):
        for building in ("building_port", "building_railway", "building_airport", "building_wheat_farm",
                         "building_synthetics_plant_oil", "building_synthetics_plant_rubber",
                         "building_synthetics_plant_silk", "building_standard_oil_refinery"):
            self.assertNotIn(building, self.attachments)
        self.assertIn("pm_houseware_plastics", self.catalog["pmg_base_building_glassworks"][1] if
                      "pmg_base_building_glassworks" in self.catalog else capture.EXCLUDED_METHODS)

    def test_reserve_hub_is_neither_a_source_nor_a_listed_exception(self):
        # Its oil is stockpiled: emissions exempt it, so there is no stack to capture
        # and nothing to explain in the report's exception table.
        hub = self.methods["pm_st_res_hub_reserve"]
        self.assertTrue(capture.workforce(hub)["goods_input_oil_add"])
        self.assertEqual(capture.fuel_recipe(hub, "pm_st_res_hub_reserve"), (Decimal(0), Decimal(0)))
        self.assertNotIn("building_strategic_reserve_hub", self.attachments)
        self.assertNotIn("building_strategic_reserve_hub", {b for b, _, _, _ in self.exceptions})
        self.assertNotIn("pm_st_res_hub_reserve",
                         {pm for classes, exempt, _, _ in self.catalog.values()
                          for pm in (*exempt, *(p for names in classes.values() for p in names))})

    def test_capture_cuts_never_exceed_gross(self):
        generated = parsed(capture.METHODS)
        shares = emissions.burned_shares(self.groups)
        tiers = 0
        for name, value in generated.items():
            method = emissions.unwrap(value)
            if "state_modifiers" not in method:
                continue
            tiers += 1
            mirror = body(body(method, "state_modifiers"), "workforce_scaled")
            self.assertNotIn("state_carbon_capture_add", mirror)
            credit = -scalar(mirror, emissions.STATE_MODIFIER)
            self.assertGreater(credit, 0)
            self.assertNotIn("building_greenhouse_gas_emissions_add", workforce(method))
            self.assertNotIn("goods_input_coal_add", workforce(method))
            self.assertNotIn("goods_input_oil_add", workforce(method))
            for pm in body(method, "unlocking_production_methods"):
                gross = emissions.recipe_emissions(self.methods[pm], {"coal": Decimal(2), "oil": Decimal("1.74")},
                                                   netted=emissions.netted_fuel(pm, self.methods[pm]),
                                                   burned=shares.get(pm, Decimal(1)))
                self.assertLessEqual(credit, gross)
                energy_loss = Decimal(body(workforce(method), "goods_output_electricity_add")) if "goods_output_electricity_add" in workforce(method) else 0
                if energy_loss:
                    self.assertGreater(Decimal(body(capture.workforce(self.methods[pm]), "goods_output_electricity_add")) + energy_loss, 0)
            self.assertTrue(any(k.startswith("goods_input_") for k in workforce(method)))
        self.assertEqual(tiers, 510)

    def test_modern_coal_tier_two_costs_follow_design_anchors(self):
        pm = self.methods["pm_carbon_capture_2_base_building_power_plant_coal20_oil0"]
        mirror = body(body(emissions.unwrap(pm), "state_modifiers"), "workforce_scaled")
        self.assertEqual(scalar(mirror, emissions.STATE_MODIFIER), Decimal("-2.00"))
        # 20 coal since #1405 (25 before: -2.50, -12, 5 / 6 / 7).
        expected = {"goods_output_electricity_add": "-9",
                    "goods_input_engines_add": "4", "goods_input_steel_add": "5", "goods_input_fertilizer_add": "5"}
        for key, value in expected.items():
            self.assertEqual(scalar(workforce(pm), key), Decimal(value))

    def test_tiny_emitters_pay_costs_and_keep_fractional_capture(self):
        costs = capture.operating_costs((Decimal(0), Decimal("0.1")), Decimal("0.25"))
        self.assertGreater(costs["goods_input_electricity_add"], 0)
        self.assertGreater(costs["goods_input_engines_add"], 0)

    def test_capture_and_its_cost_follow_the_burned_share(self):
        # 220 oil a level, a fifth of it burned: half of 7.66, at a fifth of the cost.
        method = emissions.unwrap(self.methods["pm_carbon_capture_2_fertilizer_production_coal0_oil220"])
        mirror = body(body(method, "state_modifiers"), "workforce_scaled")
        self.assertEqual(scalar(mirror, emissions.STATE_MODIFIER), Decimal("-3.83"))
        costs = capture.operating_costs((Decimal(0), Decimal(44)), Decimal("0.50"), concentrated=True)
        self.assertEqual({key: scalar(workforce(method), key) for key in costs}, costs)

    def test_building_injects_only_target_vanilla_and_owned_buildings_are_amended(self):
        injects = parsed(capture.BUILDINGS)
        for key in injects:
            self.assertTrue(key.startswith("INJECT:"))
            self.assertIn(key.removeprefix("INJECT:"), self.state.base_parsers["Buildings"].data)
        self.assertNotIn("INJECT:building_aerospace_industry", injects)
        self.assertNotIn("INJECT:building_generic_foundry_complex", injects)
        for building, added in self.attachments.items():
            actual = body(emissions.unwrap(self.state.mod_parsers["Buildings"].data[building]), "production_method_groups")
            self.assertEqual(len(actual), len(set(actual)))
            self.assertTrue(set(added) <= set(actual))

    def test_generation_is_current_and_preserves_building_fields(self):
        output, _ = capture.plan_outputs(self.state, ROOT)
        for relative, text in output.items():
            self.assertEqual((ROOT / relative).read_text(encoding="utf-8-sig"), text, relative)
        block = 'building_example = {\n\tproduction_method_groups = {\n\t\tpmg_original\n\t}\n\tpossible = { text = "brace{#}" }\n}\n'
        added = [capture.PREFIX + "example"]
        result = capture._with_groups(block, added)
        self.assertEqual(capture._with_groups(result, added), result)
        self.assertIn('possible = { text = "brace{#}" }', result)
        self.assertEqual(capture._with_groups(result, []), block)

    def test_market_credit_reads_state_once_in_location_market(self):
        market = body(body(parsed("common/script_values/extra_script_values.txt"), "market_carbon_capture_script_value"), "market")
        countries = body(market, "every_scope_country")
        state = body(countries, "every_scope_state")
        credit = body(state, "subtract")
        self.assertEqual(body(credit, "value"), "modifier:state_atmospheric_carbon_capture_add")
        self.assertEqual(body(credit, "divide"), "gw_emission_display_scale")
        self.assertNotIn("multiply", credit)

    def test_phaseout_technology_is_rechecked_for_held_law_only(self):
        law = {"unlocking_laws": [], "disallowing_laws": [], "unlocking_technologies": ["carbon_capture_and_storage"]}
        clause = law_gen._violation_clause(law, "", "law_managed_fossil_phaseout")
        self.assertIn("NOT = { has_technology_researched = carbon_capture_and_storage }", clause)
        self.assertEqual(law_gen._violation_clause(law, "", "law_other_legacy"), "")
        script = (ROOT / "common/scripted_effects/extra_law_consistency_generated.txt").read_text(encoding="utf-8-sig")
        step = law_gen.group_section(script, "lawgroup_resource_transition")
        self.assertIn("NOT = { has_technology_researched = carbon_capture_and_storage }", step)


if __name__ == "__main__":
    unittest.main()
