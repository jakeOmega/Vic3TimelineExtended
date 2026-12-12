"""Local Climate: Harshness, the penalty-only physical effects of each state's climate.

The owner's brief (docs/superpowers/specs/2026-12-09-unified-local-climate-design.md) and the plan that
builds it (docs/superpowers/plans/2026-12-09-unified-local-climate.md, D1-D3 and D7): Works (construction
and infrastructure), Farming and Extreme Heat, mirrored in scripts/analysis/local_climate_calibration.py.

    python3 -m pytest test_local_climate_harshness.py -q
"""
import importlib.util
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cal = load("local_climate_calibration", "scripts/analysis/local_climate_calibration.py")
gen = load("gen_local_climate", "scripts/generators/gen_local_climate.py")
VALUES = ROOT / "common" / "script_values" / "local_climate_values.txt"

HEARTLANDS = ("STATE_HOME_COUNTIES", "STATE_ILE_DE_FRANCE", "STATE_OHIO", "STATE_ILLINOIS", "STATE_MOSCOW",
              "STATE_NEW_CASTILE", "STATE_COLORADO", "STATE_SVEALAND")
ALL_ERAS = tuple(range(1, 14))
KEYS = ("works_cold", "works_dry", "works", "farm_cold", "farm_dry", "stress", "farm")


class Mirror(unittest.TestCase):
    """The Python mirror of D1-D3 against the climate record."""

    @classmethod
    def setUpClass(cls):
        cls.c = cal.load_constants()
        cls.schedule = cal.relief_schedule()
        cls.rows = cal._load_rows()

    def h(self, state, era, warming=0.0):
        return cal.harshness(self.rows[state], era, self.c, self.schedule, warming)

    def test_temperate_heartlands_unharsh_in_1836(self):
        for state in HEARTLANDS:
            with self.subTest(state=state):
                h = self.h(state, 1)
                self.assertLess(h["works"], 0.5)
                self.assertLess(h["farm"], 0.5)

    def test_semi_arid_costs_nothing(self):
        for state, row in self.rows.items():
            if row.aridity >= 2:
                continue
            for era in ALL_ERAS:
                h = self.h(state, era)
                self.assertEqual((h["works_dry"], h["farm_dry"]), (0, 0), (state, era))

    def test_subarctic_eases_with_cold_relief(self):
        for state in ("STATE_YAKUTSK", "STATE_NUNAVUT", "STATE_YUKON_TERRITORY"):
            with self.subTest(state=state):
                self.assertGreater(self.h(state, 3)["works"], 2)
                self.assertEqual(self.h(state, 10)["works"], 0)

    def test_deserts_survive_era_6(self):
        for state in ("STATE_SAHARA", "STATE_NEJD", "STATE_ARIZONA"):
            with self.subTest(state=state):
                self.assertGreaterEqual(self.h(state, 6)["works"], 4)
                self.assertGreaterEqual(self.h(state, 7)["farm"], 0.55 * self.h(state, 1)["farm"])

    def test_heat_stress_zero_in_1836(self):
        for state in self.rows:
            for warming in (0.0, -0.5):
                self.assertEqual(self.h(state, 1, warming)["stress"], 0, (state, warming))

    def test_heat_stress_ignores_relief(self):
        early, late = self.h("STATE_DELHI", 1, 3.0), self.h("STATE_DELHI", 13, 3.0)
        self.assertGreater(early["stress"], 0)
        self.assertAlmostEqual(early["stress"], late["stress"], places=9)
        self.assertAlmostEqual(early["farm"], late["farm"], places=9)

    def test_highlands_spared_basins_hit(self):
        for state in ("STATE_CUNDINAMARCA", "STATE_ECUADOR", "STATE_MEXICO"):
            self.assertEqual(self.h(state, 13, 4.0)["stress"], 0, state)
        for state in ("STATE_BASRA", "STATE_SINDH", "STATE_DELHI"):
            self.assertGreaterEqual(self.h(state, 13, 4.0)["stress"], 9, state)
        self.assertGreaterEqual(self.h("STATE_BEIJING", 13, 4.0)["stress"], 6)

    def test_cold_farming_eases_with_warming(self):
        cold = [self.h("STATE_YUKON_TERRITORY", 1, w)["farm_cold"] for w in (0.0, 1.0, 2.0, 3.0, 4.0)]
        self.assertTrue(all(a > b for a, b in zip(cold, cold[1:])), cold)

    def test_harshness_is_penalty_only(self):
        for state in self.rows:
            for era in ALL_ERAS:
                for warming in (-1.0, 0.0, 1.1, 2.0, 3.0, 4.0):
                    h = self.h(state, era, warming)
                    for key in KEYS:
                        self.assertGreaterEqual(h[key], 0, (state, era, warming, key))

    def test_works_has_no_heat(self):
        # A hot, wet or semi-arid region with no frost in 1836: nothing in Works may follow its heat.
        for state, row in self.rows.items():
            winter_1836 = row.winter_mean_c - self.c["te_climate_normals_warming"] * cal.amplification(row.latitude, self.c)
            if row.aridity >= 2 or winter_1836 < 0:
                continue
            for era in ALL_ERAS:
                self.assertEqual(self.h(state, era, 4.0)["works"], 0, (state, era))

    def test_trait_table_matches_vanilla_ballpark(self):
        for state, trait, construction, tolerance in (
                ("STATE_SAHARA", "state_trait_sahara_desert", 25.0, 0.5),
                ("STATE_NEJD", "state_trait_arabian_desert", 25.0, 0.5),
                ("STATE_YUKON_TERRITORY", "state_trait_northern_canadian_terrain", 21.2, 0.5),
                ("STATE_YAKUTSK", "state_trait_siberian_terrain", 25.0, 0.05),
                # Its record is Fairbanks in the interior (owner, 2026-12-09), not the Sitka coast.
                ("STATE_ALASKA", "state_trait_siberian_terrain", 18.8, 0.5)):
            with self.subTest(state=state):
                total = self.h(state, 1)["works"] + cal.TRAIT_RESIDUE[trait]["construction"]
                self.assertAlmostEqual(total, construction, delta=tolerance)

    def test_residue_never_exceeds_vanilla(self):
        self.assertEqual(set(cal.TRAIT_RESIDUE), set(cal.VANILLA_CLIMATE_TRAITS))
        for trait, residue in cal.TRAIT_RESIDUE.items():
            for field, value in residue.items():
                self.assertLessEqual(value, cal.VANILLA_CLIMATE_TRAITS[trait][field], (trait, field))
            self.assertEqual(residue["migration"], 0, trait)


# Plan D1-D3's constants, as Task 1 set them (percent, or stress points).
HARSHNESS = {
    "te_climate_works_cold_knee": 10, "te_climate_works_cold_per_degree": 0.6, "te_climate_works_cold_max": 15,
    "te_climate_works_dry_scarce": 10, "te_climate_farm_cold_knee": 10, "te_climate_farm_cold_per_degree": 1,
    "te_climate_farm_cold_max": 25, "te_climate_farm_dry_scarce": 15, "te_climate_farm_water_relief_share": 0.6,
    "te_climate_stress_start": 27, "te_climate_stress_linear": 1, "te_climate_stress_quadratic": 0.15,
    "te_climate_stress_farm_per_point": 3.5, "te_climate_refresh_step": 0.25,
    "te_climate_stress_mortality_per_point": 1.5, "te_climate_stress_sol_per_point": 0.25,
}
# script value -> the mirror's key
SCRIPT_KEYS = {"te_climate_works_penalty": "works", "te_climate_farm_penalty": "farm",
               "te_climate_heat_stress": "stress"}


class ScriptMatchesMirror(unittest.TestCase):
    """local_climate_values.txt's Harshness values compute what harshness() computes, for every row, era 1-13 and
    felt anomaly -1 to 4 °C (the brief's acceptance: the ScriptValues mirror over eras 1-13 and 0-4 °C)."""

    ERAS = tuple(range(1, 14))
    WARMING = (-1.0, 0.0, 1.1, 2.0, 3.0, 4.0)

    @classmethod
    def setUpClass(cls):
        from test_local_climate_comfort import ScriptValues, carrier_sums
        cls.sv = ScriptValues(VALUES)
        cls.c, cls.s = cal.load_constants(), cal.relief_schedule()
        cls.sums = {era: carrier_sums(era) for era in cls.ERAS}

    def env(self, row, era, warming, has_record=1):
        from test_local_climate_comfort import record_env
        return {**record_env(row, has_record), **self.sums[era], "temperature_anomaly_display": warming}

    def test_every_row_matches_the_mirror(self):
        from test_local_climate_comfort import neutral_row
        worst = (0.0, None)
        for row in gen.load_rows() + [neutral_row()]:
            for era in self.ERAS:
                for warming in self.WARMING:
                    env = self.env(row, era, warming)
                    mirror = cal.harshness(row, era, self.c, self.s, warming)
                    for sv, key in SCRIPT_KEYS.items():
                        got = self.sv.read(sv, env)
                        if abs(got - mirror[key]) > worst[0]:
                            worst = (abs(got - mirror[key]), (row.state, era, warming, sv, got, mirror[key]))
        self.assertLess(worst[0], 1e-6, worst[1])

    def test_no_record_no_harshness_in_script(self):
        from test_local_climate_comfort import neutral_row
        row = neutral_row()
        for era in (1, 13):
            env = self.env(row, era, 4.0, has_record=0)
            for sv in SCRIPT_KEYS:
                self.assertEqual(self.sv.read(sv, env), 0.0, (sv, era))

    def test_constants_match_script(self):
        constants = cal.load_constants(VALUES)
        self.assertEqual({k: constants.get(k) for k in HARSHNESS}, HARSHNESS)
        self.assertEqual(set(cal.HARSHNESS_CONSTANTS), set(HARSHNESS))

    def test_tile_values_read_the_applied_variables(self):
        from test_local_climate_comfort import neutral_row
        env = self.env(neutral_row(), 1, 0.0)
        for sv in ("te_climate_works_now", "te_climate_farm_now", "te_climate_stress_now",
                   "te_climate_stress_mortality_now"):
            self.assertEqual(self.sv.read(sv, dict(env)), 0.0, f"{sv} unset")
        env.update({"var:te_climate_works_applied": 7.5, "var:te_climate_farm_applied": 12.0,
                    "var:te_climate_stress_applied": 4.0})
        self.assertEqual(self.sv.read("te_climate_works_now", env), 7.5)
        self.assertEqual(self.sv.read("te_climate_farm_now", env), 12.0)
        self.assertEqual(self.sv.read("te_climate_stress_now", env), 4.0)
        self.assertEqual(self.sv.read("te_climate_stress_mortality_now", env), 6.0)


MODIFIERS = ROOT / "common" / "static_modifiers" / "local_climate_modifiers.txt"
EFFECTS = ROOT / "common" / "scripted_effects" / "local_climate_effects.txt"
ON_ACTIONS = ROOT / "common" / "on_actions" / "local_climate_on_actions.txt"
EFFECT = "te_update_local_climate_modifier"
ICON = "icon = gfx/interface/icons/timed_modifier_icons/modifier_system.dds"
# Each Harshness modifier, its fields per unit, the variable its multiplier reads and its apply gate (plan D4).
HARSH_MODIFIERS = {
    "local_climate_works": ("state_construction_mult = -0.01 state_infrastructure_mult = -0.01",
                            "te_climate_works_applied", "0.5"),
    "local_climate_farming": ("building_group_bg_agriculture_throughput_add = -0.01 "
                              "building_group_bg_plantations_throughput_add = -0.01 "
                              "building_group_bg_ranching_throughput_add = -0.005",
                              "te_climate_farm_applied", "0.5"),
    "local_climate_heat_stress": ("state_mortality_mult = 0.015 state_death_cause_chr_mult = 0.015 "
                                  "state_standard_of_living_add = -0.25",
                                  "te_climate_stress_applied", "0.35"),
}
WARMING_APPLIED = "te_climate_warming_applied"


def text_of(path):
    import re
    return re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))


class Modifier(unittest.TestCase):
    """The three Harshness modifiers and their refresh (plan D4, D5)."""

    def test_static_modifiers(self):
        from test_local_climate_comfort import squash, top_block
        text = MODIFIERS.read_text(encoding="utf-8-sig")
        for name, (fields, _, _) in HARSH_MODIFIERS.items():
            self.assertEqual(squash(top_block(text, name) or ""), f"{ICON} {fields}", name)

    def test_tile_mortality_matches_the_modifier(self):
        self.assertEqual(cal.load_constants()["te_climate_stress_mortality_per_point"], 1.5)
        self.assertIn("state_mortality_mult = 0.015", HARSH_MODIFIERS["local_climate_heat_stress"][0])

    def refresh(self):
        from test_local_climate_comfort import squash, top_block
        return squash(top_block(EFFECTS.read_text(encoding="utf-8-sig"), EFFECT) or "")

    def test_refresh_applies_each_above_its_gate(self):
        body = self.refresh()
        for name, (_, var, gate) in HARSH_MODIFIERS.items():
            with self.subTest(modifier=name):
                remove = f"remove_modifier_if_exists_effect = {{ MODIFIER = {name} }}"
                store = f"set_variable = {{ name = {var} value = "
                apply = (f"if = {{ limit = {{ var:{var} > {gate} }} "
                         f"add_modifier = {{ name = {name} multiplier = var:{var} }} }}")
                self.assertEqual(body.count(remove), 1)
                self.assertEqual(body.count(store), 1)
                self.assertEqual(body.count(apply), 1)
                self.assertLess(body.index(remove), body.index(apply))
                self.assertLess(body.index(store), body.index(apply))
        self.assertIn("set_variable = { name = te_climate_works_applied value = te_climate_works_penalty }", body)
        self.assertIn("set_variable = { name = te_climate_stress_applied value = te_climate_heat_stress }", body)
        self.assertIn(f"set_variable = {{ name = {WARMING_APPLIED} value = temperature_anomaly_display }}", body)

    def test_refresh_reads_heat_stress_once(self):
        """Farming is stored from the stress just stored, which is te_climate_farm_penalty's own formula: evaluating
        te_climate_farm_penalty would compute the heat stress a second time."""
        from test_local_climate_comfort import values_body
        body = self.refresh()
        self.assertIn("set_variable = { name = te_climate_farm_applied value = { value = te_climate_farm_cold_dry "
                      "add = { value = var:te_climate_stress_applied multiply = te_climate_stress_farm_per_point } } }",
                      body)
        self.assertLess(body.index("name = te_climate_stress_applied"), body.index("name = te_climate_farm_applied"))
        self.assertEqual(values_body("te_climate_farm_penalty"),
                         "value = te_climate_farm_cold_dry add = { value = te_climate_heat_stress "
                         "multiply = te_climate_stress_farm_per_point }")

    def test_refresh_never_removes_variables(self):
        import re
        names = [var for _, var, _ in HARSH_MODIFIERS.values()] + [WARMING_APPLIED]
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("*.txt")):
                text = text_of(path)
                for var in names:
                    self.assertIsNone(re.search(rf"remove_variable\s*=\s*(\{{\s*name\s*=\s*)?{var}\b", text),
                                      (path.name, var))

    def test_monthly_pass_catches_up_on_drift(self):
        from test_local_climate_comfort import squash, top_block
        body = squash(top_block(ON_ACTIONS.read_text(encoding="utf-8-sig"), "local_climate_first_on_action") or "")
        # an older save's state gains the Map Room's change-since-1836 stores (2026-12-11) within a month too
        self.assertEqual(body, f"trigger = {{ OR = {{ NOT = {{ has_variable = {WARMING_APPLIED} }} "
                               "NOT = { has_variable = te_climate_farm_change } "
                               "te_climate_warming_drift >= te_climate_refresh_step } } "
                               f"effect = {{ {EFFECT} = yes }}")

    def test_drift_is_two_sided_and_zero_unset(self):
        from test_local_climate_comfort import ScriptValues
        sv = ScriptValues(VALUES)
        self.assertEqual(sv.read("te_climate_warming_drift", {"temperature_anomaly_display": 2.0}), 0.0)
        for felt, want in ((1.3, 0.3), (0.7, 0.3), (1.0, 0.0)):
            env = {"temperature_anomaly_display": felt, f"var:{WARMING_APPLIED}": 1.0}
            self.assertAlmostEqual(sv.read("te_climate_warming_drift", env), want, places=9)

    def test_modifier_loc(self):
        from test_local_climate_comfort import loc_value
        for name, label in (("local_climate_works", "Local Climate"), ("local_climate_farming", "Local Climate"),
                            ("local_climate_heat_stress", "Extreme Heat")):
            with self.subTest(modifier=name):
                self.assertEqual(loc_value(name), label)
                self.assertIn("[concept_local_climate]", loc_value(f"{name}_desc") or "")


class Tile(unittest.TestCase):
    """The tile's Building, Farming and Extreme heat rows (plan Task 4): each reads what the last refresh applied,
    and its hover splices every figure it quotes from the script, so a retune can't leave the text stale."""

    @staticmethod
    def gt(value, threshold):
        return f"GreaterThan_CFixedPoint(State.MakeScope.ScriptValue('{value}'), '(CFixedPoint){threshold}')"

    @staticmethod
    def rows(label):
        from test_local_climate_comfort import tile_rows
        return [(gate, row) for gate, row in tile_rows() if f'"{label}"' in row]

    def test_harshness_rows_read_applied(self):
        from test_local_climate_comfort import loc_value
        for key, value, digits, sign in (("te_state_climate_works_value", "te_climate_works_now", 0, "-"),
                                         ("te_state_climate_farm_value", "te_climate_farm_now", 0, "-"),
                                         ("te_state_climate_heat_stress_value", "te_climate_stress_mortality_now", 1,
                                          "+")):
            self.assertEqual(loc_value(key), f"#R {sign}[State.MakeScope.ScriptValue('{value}')|{digits}]%#!", key)
        for label, text in (("TE_STATE_CLIMATE_ROW_WORKS", "Building"), ("TE_STATE_CLIMATE_ROW_FARM", "Farming"),
                            ("TE_STATE_CLIMATE_ROW_HEAT_STRESS", "Extreme heat")):
            self.assertEqual(loc_value(label), text)

    def test_rows_wait_for_the_first_refresh(self):
        """Building and Farming show a red figure past the modifier's gate and None under it, each with the same
        hover, from the state's first Harshness refresh; until then the Comfort row's Pending speaks for the tile."""
        from test_local_climate_comfort import HAS_RECORD, values_body
        self.assertEqual(values_body("te_climate_harshness_shown"),
                         "value = 0 if = { limit = { has_variable = te_climate_warming_applied } value = 1 }")
        shown = f"And({HAS_RECORD}, {self.gt('te_climate_harshness_shown', 0)})"
        for label, value, key, tooltip in (
                ("TE_STATE_CLIMATE_ROW_WORKS", "te_climate_works_now", "te_state_climate_works_value",
                 "te_state_climate_works_tt"),
                ("TE_STATE_CLIMATE_ROW_FARM", "te_climate_farm_now", "te_state_climate_farm_value",
                 "te_state_climate_farm_tt")):
            with self.subTest(row=label):
                rows = self.rows(label)
                self.assertEqual(len(rows), 2)
                past = self.gt(value, 0.5)
                figure = [gate for gate, row in rows if f'"{key}"' in row]
                none = [gate for gate, row in rows if '"te_state_climate_comfort_none"' in row]
                self.assertEqual((len(figure), len(none)), (1, 1))
                self.assertIn(f"And({shown}, {past})", figure[0])
                self.assertIn(f"And({shown}, Not({past}))", none[0])
                for _, row in rows:
                    self.assertIn(f'tooltip = "{tooltip}"', row)

    def test_heat_row_gates_on_points(self):
        """Extreme heat shows only past local_climate_heat_stress's own gate, 0.35 points (0.5% mortality)."""
        from test_local_climate_comfort import HAS_RECORD
        rows = self.rows("TE_STATE_CLIMATE_ROW_HEAT_STRESS")
        self.assertEqual(len(rows), 1)
        shown = f"And({HAS_RECORD}, {self.gt('te_climate_harshness_shown', 0)})"
        self.assertIn(f"And({shown}, {self.gt('te_climate_stress_now', 0.35)})", rows[0][0])
        self.assertIn('"te_state_climate_heat_stress_value"', rows[0][1])
        self.assertIn('tooltip = "te_state_climate_heat_stress_tt"', rows[0][1])

    def test_hovers_splice_their_figures(self):
        from test_local_climate_comfort import loc_value, values_body
        spliced = {
            "te_state_climate_works_tt": ("works_now", "works_cold", "works_dry", "frost", "relief_cold",
                                          "relief_water", "works_cold_knee", "works_cold_per_degree",
                                          "works_cold_max", "works_dry_scarce", "refresh_step"),
            "te_state_climate_farm_tt": ("farm_now", "farm_cold", "farm_dry", "farm_heat", "frost",
                                         "farm_cold_knee", "farm_cold_per_degree", "farm_cold_max",
                                         "farm_dry_scarce", "refresh_step"),
            "te_state_climate_heat_stress_tt": ("stress_now", "heat_index_eff", "heat_index_1836", "stress_start",
                                                "stress_mortality_now", "stress_sol_now", "stress_farm_per_point"),
        }
        for key, values in spliced.items():
            text = loc_value(key) or ""
            for value in values:
                self.assertIn(f"State.MakeScope.ScriptValue('te_climate_{value}')", text, (key, value))
        self.assertIn("[concept_construction]", loc_value("te_state_climate_works_tt"))
        self.assertIn("[concept_infrastructure]", loc_value("te_state_climate_works_tt"))
        self.assertIn("Ranches lose half", loc_value("te_state_climate_farm_tt"))
        self.assertIn("[concept_sol]", loc_value("te_state_climate_heat_stress_tt"))
        self.assertIn("Air conditioning", loc_value("te_state_climate_heat_stress_tt"))
        self.assertEqual(values_body("te_climate_farm_heat"),
                         "value = te_climate_heat_stress multiply = te_climate_stress_farm_per_point")
        self.assertEqual(values_body("te_climate_stress_sol_now"),
                         "value = te_climate_stress_now multiply = te_climate_stress_sol_per_point")
        # The hover's standard-of-living figure is the modifier's, per point.
        self.assertEqual(cal.load_constants()["te_climate_stress_sol_per_point"], 0.25)
        self.assertIn("state_standard_of_living_add = -0.25", HARSH_MODIFIERS["local_climate_heat_stress"][0])

    def test_concept_names_the_rows(self):
        from test_local_climate_comfort import loc_value
        concept = loc_value("concept_local_climate_desc")
        for row in ("Building", "Farming", "Extreme heat"):
            self.assertIn(row, concept)


TRAITS_DIR = ROOT / "common" / "state_traits"
TRAIT_INJECTIONS = TRAITS_DIR / "te_climate_trait_injections.txt"
# Each D7 field and the modifier type that carries it; VANILLA_CLIMATE_TRAITS and TRAIT_RESIDUE hold positive
# percent penalties, so a field's engine value is minus a hundredth of the figure.
TRAIT_FIELDS = {"construction": "state_construction_mult", "infrastructure": "state_infrastructure_mult",
                "farms": "building_group_bg_agriculture_throughput_add",
                "plantations": "building_group_bg_plantations_throughput_add",
                "ranching": "building_group_bg_ranching_throughput_add", "migration": "state_migration_pull_mult"}


def _block_after(text, start):
    """The body of the brace block that opens at or after `start`."""
    i = text.index("{", start) + 1
    depth, j = 1, i
    while depth:
        c = text[j]
        if c == "#":
            j = text.index("\n", j)
            continue
        depth += {"{": 1, "}": -1}.get(c, 0)
        j += 1
    return text[i:j - 1]


def trait_blocks(path, prefix=""):
    """{trait: {modifier key: value}} for each `<prefix>state_trait_X = { modifier = { ... } }` in a file."""
    text = path.read_text(encoding="utf-8-sig")
    out = {}
    for m in re.finditer(rf"(?m)^{re.escape(prefix)}(state_trait_\w+)\s*=\s*\{{", text):
        body = _block_after(text, m.start())
        mod = re.search(r"\bmodifier\s*=\s*\{", body)
        lines = _block_after(body, mod.start()) if mod else ""
        out[m.group(1)] = {k: float(v) for k, v in re.findall(r"(\w+)\s*=\s*(-?[\d.]+)", lines)}
    return out


def injected():
    """Every mod INJECT into a vanilla state trait, summed across the mod's state-trait files."""
    total = {}
    for path in sorted(TRAITS_DIR.glob("*.txt")):
        for trait, fields in trait_blocks(path, "INJECT:").items():
            for key, value in fields.items():
                total.setdefault(trait, {}).setdefault(key, 0.0)
                total[trait][key] += value
    return total


class Traits(unittest.TestCase):
    """D7: the nine vanilla climate traits hand their climate to Local Climate. INJECTs sum with vanilla's modifier
    block (scripting_best_practices.md, "CONFIRMED: an INJECT: block sums"), so each carries residue - vanilla."""

    def test_inject_nets_to_the_residue(self):
        inject = injected()
        for trait, vanilla in cal.VANILLA_CLIMATE_TRAITS.items():
            for field, key in TRAIT_FIELDS.items():
                with self.subTest(trait=trait, field=field):
                    net = -vanilla[field] / 100 + inject.get(trait, {}).get(key, 0.0)
                    self.assertAlmostEqual(net, -cal.TRAIT_RESIDUE[trait][field] / 100, places=9)

    def test_migration_pull_cancelled(self):
        inject = injected()
        for trait in ("state_trait_northern_canadian_terrain", "state_trait_siberian_terrain"):
            self.assertEqual(-cal.VANILLA_CLIMATE_TRAITS[trait]["migration"] / 100
                             + inject[trait]["state_migration_pull_mult"], 0.0, trait)

    def test_only_climate_traits_touched(self):
        new = trait_blocks(TRAIT_INJECTIONS, "INJECT:")
        self.assertEqual(set(new), set(cal.VANILLA_CLIMATE_TRAITS) - {"state_trait_atacama_desert"})
        for trait, fields in new.items():
            self.assertLessEqual(set(fields), set(TRAIT_FIELDS.values()), trait)
            self.assertNotIn(0.0, fields.values(), f"{trait}: a zero line would show as +0%")
        for trait, fields in injected().items():
            if trait not in cal.VANILLA_CLIMATE_TRAITS:
                self.assertFalse(set(fields) & set(TRAIT_FIELDS.values()), trait)

    def test_pinned_vanilla_matches_the_game(self):
        game = Path(os.environ.get("VIC3_BASE_GAME") or "/nonexistent") / "game" / "common" / "state_traits"
        if not game.is_dir():
            from path_constants import base_game_path
            game = Path(base_game_path) / "game" / "common" / "state_traits"
        if not game.is_dir():
            self.skipTest("needs the game")
        found = {}
        for path in sorted(game.glob("*.txt")):
            found.update({t: f for t, f in trait_blocks(path).items() if t in cal.VANILLA_CLIMATE_TRAITS})
        self.assertEqual(set(found), set(cal.VANILLA_CLIMATE_TRAITS))
        for trait, vanilla in cal.VANILLA_CLIMATE_TRAITS.items():
            for field, key in TRAIT_FIELDS.items():
                self.assertAlmostEqual(found[trait].get(key, 0.0), -vanilla[field] / 100, places=9, msg=(trait, field))


BANDS = ("global_warming_tropics", "global_warming_high_latitudes")
RETIRED_FIELDS = ("state_mortality_mult", "state_death_cause_chr_mult", "state_standard_of_living_add",
                  "building_group_bg_agriculture_throughput_add", "building_throughput_add")
PANEL_KEYS = ("gw_cond_penalty_tt", "gw_how_penalty", "gw_how_penalty_2", "je_world_climate_reason",
              "global_warming_desc")


def script_value_bodies():
    """{name: body text} for every top-level script value in common/script_values (a block or a constant)."""
    out = {}
    for path in sorted((ROOT / "common" / "script_values").glob("*.txt")):
        text = path.read_text(encoding="utf-8-sig")
        for m in re.finditer(r"(?m)^(\w+)\s*=\s*(\{|-?[\d.]+)", text):
            out[m.group(1)] = _block_after(text, m.start()) if m.group(2) == "{" else m.group(2)
    return out


class Retired(unittest.TestCase):
    """Task 6: the latitude bands retire; Climate Warming keeps the weather, and the state harms are Local Climate's
    (plan § Field ownership, D9)."""

    def test_world_modifier_keeps_only_global_lines(self):
        from test_local_climate_comfort import top_block
        body = top_block(ROOT.joinpath("common", "static_modifiers", "extra_modifiers.txt")
                         .read_text(encoding="utf-8-sig"), "global_warming") or ""
        fields = set(re.findall(r"(?m)^\s*(\w+)\s*=", body))
        self.assertFalse(fields & set(RETIRED_FIELDS), sorted(fields & set(RETIRED_FIELDS)))
        self.assertIn("state_harvest_condition_wildfire_duration_mult = 0.5", body)

    def test_no_band_refresh_remains(self):
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("*.txt")):
                text = path.read_text(encoding="utf-8-sig")
                for band in BANDS:
                    self.assertIsNone(re.search(rf"add_modifier\s*=\s*\{{\s*name\s*=\s*{band}\b", text),
                                      (path.name, band))
                self.assertIsNone(re.search(r"(?m)^gw_regional_\w+\s*=", text), path.name)

    def test_old_save_strip(self):
        """A save from before this carries a band on its states: the refresh takes it off before the state's first
        Harshness application, at the head of the effect, so no pulse can re-add or race it. It leaves the old
        gw_regional_* variables, inert, since removing a variable nothing sets logs "used but never set"."""
        from test_local_climate_comfort import squash
        body = Modifier().refresh()
        strip = ("if = { limit = { NOT = { has_variable = te_climate_warming_applied } } "
                 + " ".join(f"remove_modifier_if_exists_effect = {{ MODIFIER = {band} }}" for band in BANDS) + " }")
        self.assertTrue(body.startswith(strip), body[:300])
        self.assertNotIn("gw_regional", body)
        for path in sorted((ROOT / "common" / "on_actions").glob("*.txt")):
            text = squash(path.read_text(encoding="utf-8-sig"))
            for band in BANDS:
                self.assertNotIn(f"MODIFIER = {band}", text, path.name)

    def test_no_latitude_gate_on_state_warming(self):
        """Every script value the five Local Climate modifiers' stored figures read, followed through, gates on no
        tropic and on no latitude literal: a state's warming comes from its own record."""
        bodies = script_value_bodies()
        seen, todo = set(), set(re.findall(r"\w+", Modifier().refresh())) & set(bodies)
        while todo:
            name = todo.pop()
            seen.add(name)
            todo |= (set(re.findall(r"\w+", bodies[name])) & set(bodies)) - seen
        self.assertIn("te_climate_heat_stress", seen)
        for name in sorted(seen):
            self.assertNotIn("in_tropics", bodies[name], name)
            # A sign test (te_climate_abs_latitude's < 0) is no gate; a band's edge (23.4, 55) is.
            self.assertIsNone(re.search(r"latitude\w*\s*[<>]=?\s*-?(?!0\b)\d", bodies[name]), name)

    def test_panel_text_names_no_band(self):
        from test_local_climate_comfort import loc_value
        for key in PANEL_KEYS:
            text = loc_value(key) or ""
            self.assertTrue(text, key)
            for word in ("Tropical Warming", "High-Latitude", "global_warming_tropics", "global_warming_high_latitudes",
                         "gw_regional"):
                self.assertNotIn(word, text, key)


if __name__ == "__main__":
    unittest.main()
