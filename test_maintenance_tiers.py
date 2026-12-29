"""The construction-maintenance tiers: one rate per group (pmg_maintenance,
_light, _heavy, _intensive), the mines' equipment-driven group (_mine), the
method-driven group of power plants, railways and ports (_graded), every tier
switched off by the no-maintenance settings of free_market_construction_rule,
and every group hidden in the PM panels (docs/systems/mod_systems/construction.md,
"Maintenance tiers")."""
import json
import os
import re
import sys
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REPO, "scripts", "generators"))

import gen_mine_coproducts  # noqa: E402

# Mines that run their own copy of a family's equipment groups (#1419): token -> the
# family they copy, e.g. "bauxite" -> "iron".
COPIED_FROM = {mine.token.removesuffix("_mine"): mine.family.removesuffix("_mine")
               for mine in gen_mine_coproducts.MINES}

# group -> (its PM, construction input per level)
TIERS = {
    "pmg_maintenance_light": ("pm_maintenance_light", 0.05),
    "pmg_maintenance": ("pm_maintenance", 0.1),
    "pmg_maintenance_heavy": ("pm_maintenance_heavy", 0.15),
    "pmg_maintenance_intensive": ("pm_maintenance_intensive", 0.2),
}
MINE_GROUP = "pmg_maintenance_mine"
MINE_PMS = ["pm_maintenance_traditional", "pm_maintenance_mechanized_mine"]
MINE_TYPES = ["coal", "iron", "lead", "sulfur", "gold", "copper"]
# Discoverable mines that run one of those mines' equipment groups, picks and shovels
# included, so they take the same group. The tech metals mines (no hand-worked method)
# stay on pmg_maintenance_light.
DISCOVERABLE_ON_MINE_GROUP = ["manganese", "chromium", "specialty_alloy_metal", "bauxite",
                              "precious_minor_base_metal", "graphite", "phosphate", "potash",
                              "industrial_mineral_salt"]
TECH_METALS_MINES = ["lithium", "nickel_cobalt", "rare_earth_metals", "platinum_group_metals"]
GRADED_GROUP = "pmg_maintenance_graded"
GRADED_PMS = ["pm_maintenance_graded_light", "pm_maintenance_graded_standard", "pm_maintenance_graded_heavy"]
GRADED_RATES = [0.05, 0.1, 0.15]
# building -> (its base group, {base method: tier index}); a method not listed is light
GRADED_BUILDINGS = {
    "building_power_plant": ("pmg_base_building_power_plant", {
        "pm_oil-fired_plant": 1, "pm_modern_coal-fired_plant": 1, "pm_modern_oil-fired_plant": 1}),
    "building_railway": ("pmg_base_building_railway", {
        "pm_electric_trains": 1, "pm_electric_trains_principle_transport_3": 1,
        "pm_diesel_trains": 1, "pm_diesel_trains_principle_transport_3": 1,
        "pm_centralized_traffic_control": 1, "pm_containerized_cargo": 2,
        "pm_automated_loading_and_unloading": 2, "pm_autonomous_trains": 2,
        "pm_vactrain_freight": 2,
        "pm_centralized_traffic_control_principle_transport_3": 1,
        "pm_containerized_cargo_principle_transport_3": 2,
        "pm_automated_loading_and_unloading_principle_transport_3": 2,
        "pm_autonomous_trains_principle_transport_3": 2,
        "pm_vactrain_freight_principle_transport_3": 2}),
    "building_port": ("pmg_base_building_port", {
        "pm_modern_port": 1, "pm_container_ports": 2, "pm_global_ports": 2, "pm_magnetic_drive_ports": 2}),
}
# Railway base methods with a Transport principle variant: all but pm_early_trains.
RAILWAY_VARIANT_BASES = ["pm_steam_trains", "pm_electric_trains", "pm_diesel_trains",
                         "pm_centralized_traffic_control", "pm_containerized_cargo",
                         "pm_automated_loading_and_unloading", "pm_autonomous_trains", "pm_vactrain_freight"]
# Equipment PMs from the condensing engine pump on: the ones that make a mine mechanized.
MECHANIZED_STEMS = ["condensing_engine_pump", "diesel_pump", "high_pressure_hydraulic_pump",
                    "continuous_miners", "smart_miners"]
HIDING_GUI = ["production_methods.gui", "building_details_panel.gui",
              "building_browser_panel.gui", "goods_state_panel.gui"]
TOP_LEVEL = re.compile(r"^(?:[A-Z_]+:)?(\w+) = \{", re.M)


def _read(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as f:
        return f.read()


def _top_level_blocks(text):
    """{name: body} for each unindented `name = {` entry (REPLACE:/INJECT:
    prefixes dropped). Entries in these files end at the next unindented key."""
    marks = [(m.start(), m.end(), m.group(1)) for m in TOP_LEVEL.finditer(text)]
    blocks = {}
    for i, (_, end, name) in enumerate(marks):
        stop = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        blocks.setdefault(name, "")
        blocks[name] += text[end:stop]
    return blocks


def _buildings():
    blocks = {}
    for fn in ("01_zz_te_industry.txt", "03_zz_te_mines.txt", "05_zz_te_military_base.txt",
               "06_zz_te_clean_power.txt", "07_zz_te_government.txt", "08_zz_te_grand_monuments.txt",
               "08_zz_te_tourism.txt", "11_zz_te_infrastructure.txt", "extra_buildings.txt",
               "te_construction_market_site.txt"):
        for name, body in _top_level_blocks(_read("common", "buildings", fn)).items():
            blocks[name] = blocks.get(name, "") + body
    return blocks


def _group_methods(group):
    """A PM group's methods: vanilla's (the committed snapshot) plus the mod's INJECTs,
    or the mod's own list for a group it creates or replaces."""
    text = _read("common", "production_method_groups", "extra_pm_groups.txt")
    mod = re.search(rf"(?m)^(REPLACE_OR_CREATE:|REPLACE:|INJECT:)?{re.escape(group)} = \{{(.*?)^\}}", text, re.S)
    methods = []
    if mod is None or mod.group(1) == "INJECT:":
        with open(os.path.join(REPO, "vanilla_parsed", "common", "pm_groups.json"), encoding="utf-8") as f:
            methods = list(json.load(f)[group][1]["production_methods"][1])
    if mod is not None:
        listed = re.search(r"production_methods = \{(.*?)\}", mod.group(2), re.S)
        if listed:
            methods += listed.group(1).split()
    return methods


def _rule_settings():
    rule = _top_level_blocks(_read("common", "game_rules", "extra_game_rules.txt"))[
        "free_market_construction_rule"]
    settings = {}
    for m in re.finditer(r"^\t(free_market_construction_\w+) = \{(.*?)^\t\}", rule, re.M | re.S):
        settings[m.group(1)] = set(re.findall(r"flag = ((?:disable|force)_\w+)", m.group(2)))
    return settings


class MaintenanceTiers(unittest.TestCase):
    def test_each_group_is_one_rate_plus_no_maintenance(self):
        groups = _top_level_blocks(_read("common", "production_method_groups", "extra_pm_groups.txt"))
        pms = _top_level_blocks(_read("common", "production_methods", "extra_pms.txt"))
        for group, (pm, rate) in TIERS.items():
            with self.subTest(group=group):
                listed = re.search(r"production_methods = \{(.*?)\}", groups[group], re.S).group(1).split()
                self.assertEqual(listed, [pm, "pm_no_maintenance"])
                self.assertIn("is_hidden_when_unavailable = yes", pms[pm])
                value = re.search(r"goods_input_construction_add = ([\d.]+)", pms[pm])
                self.assertIsNotNone(value, f"{pm} has no construction input")
                self.assertAlmostEqual(float(value.group(1)), rate)

    def test_a_building_takes_at_most_one_tier(self):
        for name, body in _buildings().items():
            found = [g for g in list(TIERS) + [MINE_GROUP, GRADED_GROUP] if re.search(rf"(?m)^\s*{g}\s*$", body)]
            with self.subTest(building=name):
                self.assertLessEqual(len(found), 1, found)

    def test_mine_group_follows_the_equipment(self):
        groups = _top_level_blocks(_read("common", "production_method_groups", "extra_pm_groups.txt"))
        pms = _top_level_blocks(_read("common", "production_methods", "extra_pms.txt"))
        listed = re.search(r"production_methods = \{(.*?)\}", groups[MINE_GROUP], re.S).group(1).split()
        self.assertEqual(listed, MINE_PMS + ["pm_no_maintenance"])
        # free method first (the default and the fallback) and swapping to the paid one
        self.assertIn("replacement_if_valid = pm_maintenance_mechanized_mine", pms[MINE_PMS[0]])
        self.assertNotIn("goods_input_construction_add", pms[MINE_PMS[0]])
        paid = pms[MINE_PMS[1]]
        self.assertAlmostEqual(float(re.search(r"goods_input_construction_add = ([\d.]+)", paid).group(1)), 0.05)
        listed = re.search(r"unlocking_production_methods = \{(.*?)\}", paid, re.S).group(1)
        unlocked = re.sub(r"#[^\n]*", "", listed).split()
        # the vanilla mines' pumps, and the copies of them that mines on those families run
        on_mine_group = [t for t, family in COPIED_FROM.items() if family in MINE_TYPES]
        expected = [f"pm_{s}_building_{t}_mine" for t in MINE_TYPES + on_mine_group for s in MECHANIZED_STEMS]
        self.assertCountEqual(unlocked, expected)
        # every unlocking PM is a real method: vanilla's, or one this mod defines
        with open(os.path.join(REPO, "vanilla_parsed", "common", "pms.json"), encoding="utf-8") as f:
            known = set(json.load(f))
        known |= set(_top_level_blocks(_read("common", "production_methods", "extra_pms.txt")))
        known |= set(_top_level_blocks(_read("common", "production_methods", "mine_coproduct_generated_pms.txt")))
        for pm in unlocked:
            with self.subTest(pm=pm):
                self.assertIn(pm, known)
        # the vanilla mines use it (copper since 1.15), and each of their equipment groups lists those PMs
        buildings = _buildings()
        for t in MINE_TYPES:
            with self.subTest(mine=t):
                self.assertRegex(buildings[f"building_{t}_mine"], rf"(?m)^\s*{MINE_GROUP}\s*$")
        # so do the discoverable mines on those equipment groups, whose mechanized methods
        # are the same PMs; the tech metals mines, with their own all-mechanized group, don't
        for t in DISCOVERABLE_ON_MINE_GROUP:
            with self.subTest(mine=t):
                body = buildings[f"building_{t}_mine"]
                self.assertRegex(body, rf"(?m)^\s*{MINE_GROUP}\s*$")
                equipment = re.search(r"pmg_mining_equipment_building_(\w+)_mine", body).group(1)
                self.assertIn(COPIED_FROM.get(equipment, equipment), MINE_TYPES)
        for t in TECH_METALS_MINES:
            with self.subTest(mine=t):
                body = buildings[f"building_{t}_mine"]
                self.assertRegex(body, r"(?m)^\s*pmg_maintenance_light\s*$")
                self.assertEqual(COPIED_FROM[t], "tech_metals")
                self.assertIn(f"pmg_mining_equipment_building_{t}_mine", body)

    def test_graded_group_follows_the_base_method(self):
        groups = _top_level_blocks(_read("common", "production_method_groups", "extra_pm_groups.txt"))
        pms = _top_level_blocks(_read("common", "production_methods", "extra_pms.txt"))
        listed = re.search(r"production_methods = \{(.*?)\}", groups[GRADED_GROUP], re.S).group(1).split()
        self.assertEqual(listed, GRADED_PMS + ["pm_no_maintenance"])
        unlocks = []
        for pm, rate in zip(GRADED_PMS, GRADED_RATES):
            body = pms[pm]
            with self.subTest(pm=pm):
                self.assertIn("is_hidden_when_unavailable = yes", body)
                self.assertAlmostEqual(float(re.search(r"goods_input_construction_add = ([\d.]+)", body).group(1)), rate)
                self.assertNotIn("replacement_if_valid", body)
            block = re.search(r"unlocking_production_methods = \{(.*?)\}", body, re.S)
            unlocks.append(set(re.sub(r"#[^\n]*", "", block.group(1)).split()) if block else set())
        buildings = _buildings()
        covered = set()
        for building, (base_group, tiers) in GRADED_BUILDINGS.items():
            with self.subTest(building=building):
                self.assertRegex(buildings[building], rf"(?m)^\s*{GRADED_GROUP}\s*$")
            for method in _group_methods(base_group):
                tier = tiers.get(method, 0)
                # exactly one tier fits: none leaves the building without a maintenance
                # method, two leave the cheaper one on offer
                with self.subTest(building=building, method=method):
                    self.assertEqual([i for i, held in enumerate(unlocks) if method in held], [tier])
                covered.add(method)
        # nothing in the lists that isn't one of these buildings' base methods
        self.assertEqual(set().union(*unlocks), covered)
        # a Transport principle variant pays what its base method pays
        for base in RAILWAY_VARIANT_BASES:
            variant = base + "_principle_transport_3"
            tiers = GRADED_BUILDINGS["building_railway"][1]
            with self.subTest(variant=variant):
                self.assertEqual(tiers.get(variant, 0), tiers.get(base, 0))

    def test_no_replacement_chains(self):
        """A method whose replacement_if_valid target has one of its own comes back on offer when the
        last of the three is valid (scripting_best_practices.md, "Never chain")."""
        with open(os.path.join(REPO, "vanilla_parsed", "common", "pms.json"), encoding="utf-8") as f:
            nexts = {name: pm[1]["replacement_if_valid"][1] for name, pm in json.load(f).items()
                     if isinstance(pm[1], dict) and "replacement_if_valid" in pm[1]}
        self.assertTrue(nexts)
        folder = os.path.join(REPO, "common", "production_methods")
        for fn in sorted(os.listdir(folder)):
            if fn.endswith(".txt"):
                for name, body in _top_level_blocks(_read("common", "production_methods", fn)).items():
                    target = re.search(r"(?m)^\treplacement_if_valid = (\S+)", body)
                    if target:
                        nexts[name] = target.group(1)
        chained = {name for name, target in nexts.items() if target in nexts}
        # the garrison's equipment is being reworked; nothing else may chain
        self.assertEqual({name for name in chained if not name.startswith("pm_garrison")}, set())

    def test_assignments(self):
        expected = {
            "pmg_maintenance_light": ["building_trade_center", "building_art_academy",
                                      "building_state_youth_centers", "building_software_industry",
                                      "building_lithium_mine"],
            "pmg_maintenance": ["building_steel_mill", "building_motor_industry",
                                "building_skyscraper", "building_construction_sector",
                                "building_public_housing"],
            "pmg_maintenance_heavy": ["building_highway", "building_airport",
                                      "building_network_infrastructure", "building_hydro_plant",
                                      "building_renewable_energy_plant", "building_oil_rig"],
            "pmg_maintenance_intensive": ["building_nuclear_plant", "building_fusion_plant",
                                          "building_ocean_mine", "building_space_mine",
                                          "building_space_resort"],
        }
        buildings = _buildings()
        for group, names in expected.items():
            for name in names:
                with self.subTest(building=name):
                    self.assertRegex(buildings[name], rf"(?m)^\s*{group}\s*$")

    def test_no_maintenance_settings_switch_every_tier_off(self):
        settings = _rule_settings()
        pm_keys = [pm for pm, _ in TIERS.values()] + MINE_PMS + GRADED_PMS
        for setting in ("free_market_construction_no_maintenance", "free_market_construction_disabled"):
            with self.subTest(setting=setting):
                self.assertIn("force_pm_no_maintenance", settings[setting])
                for pm in pm_keys:
                    self.assertIn(f"disable_{pm}", settings[setting])
        for setting in ("free_market_construction_enabled", "free_market_construction_no_ai_retooling",
                        "free_market_construction_no_retooling"):
            with self.subTest(setting=setting):
                self.assertIn("disable_pm_no_maintenance", settings[setting])
                for pm in pm_keys:
                    self.assertNotIn(f"disable_{pm}", settings[setting])

    def test_rule_switch_moves_every_maintenance_building(self):
        """te_construction_rule_no_maintenance_state moves each building type with a
        maintenance group onto No Maintenance on the day a setting that forces it takes
        effect. A type it leaves out runs a disabled method until the engine's weekly
        tick, buying the construction good a direct game cannot make
        (docs/systems/mod_systems/construction.md, "Free Market Construction off")."""
        groups = list(TIERS) + [MINE_GROUP, GRADED_GROUP]
        carriers = set()
        for path in sorted(os.listdir(os.path.join(REPO, "common", "buildings"))):
            if not path.endswith(".txt"):
                continue
            text = re.sub(r"#[^\n]*", "", _read("common", "buildings", path))
            for name, body in _top_level_blocks(text).items():
                if any(re.search(rf"(?<![\w]){g}(?![\w])", body) for g in groups):
                    carriers.add(name)
        effects = _top_level_blocks(_read("common", "scripted_effects",
                                          "te_construction_market_direct_effects.txt"))
        listed = re.findall(r"BUILDING = (\w+) PM = pm_no_maintenance",
                            effects["te_construction_rule_no_maintenance_state"])
        self.assertGreater(len(carriers), 70)
        self.assertEqual(len(listed), len(set(listed)), "a building type listed twice")
        self.assertEqual(sorted(set(listed)), sorted(carriers))

    def test_rule_switch_moves_every_forced_direct_method(self):
        """Every method the disabled setting forces is a target of the switch. Not Build Works' empty twin: every company's
        headquarters is a building type of its own, and until the engine's weekly tick moves it each buys 0.01."""
        forced = {flag.removeprefix("force_") for flag in _rule_settings()["free_market_construction_disabled"]
                  if flag.startswith("force_")}
        effects = _read("common", "scripted_effects", "te_construction_market_direct_effects.txt")
        targets = set(re.findall(r"\b(?:PM|TO) = (\w+)", effects))
        self.assertEqual(forced - targets, {"pm_te_pa_works_none"})

    def test_every_group_is_hidden_in_the_pm_panels(self):
        for fn in HIDING_GUI:
            text = _read("gui", fn)
            base = text.count("'pmg_maintenance')")
            self.assertGreater(base, 0, fn)
            for group in list(TIERS) + [MINE_GROUP, GRADED_GROUP]:
                if group != "pmg_maintenance":
                    with self.subTest(gui=fn, group=group):
                        self.assertEqual(text.count(f"'{group}')"), base)

    def test_names_are_localized(self):
        loc = _read("localization", "english", "te_production_methods_l_english.yml")
        for group, (pm, _) in TIERS.items():
            if group != "pmg_maintenance":
                self.assertIn(f" {group}:0 ", loc)
                self.assertIn(f" {pm}:0 ", loc)
                self.assertIn(f" {pm}_desc:0 ", loc)
        self.assertIn(f" {MINE_GROUP}:0 ", loc)
        self.assertIn(f" {GRADED_GROUP}:0 ", loc)
        for pm in MINE_PMS + GRADED_PMS:
            self.assertIn(f" {pm}:0 ", loc)
            self.assertIn(f" {pm}_desc:0 ", loc)


if __name__ == "__main__":
    unittest.main()
