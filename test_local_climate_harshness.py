"""Local Climate: Harshness, the penalty-only physical effects of each state's climate.

The owner's brief (docs/superpowers/specs/2026-12-09-unified-local-climate-design.md) and the plan that
builds it (docs/superpowers/plans/2026-12-09-unified-local-climate.md, D1-D3 and D7): Works (construction
and infrastructure), Farming and Extreme Heat, mirrored in scripts/analysis/local_climate_calibration.py.

    python3 -m pytest test_local_climate_harshness.py -q
"""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cal = load("local_climate_calibration", "scripts/analysis/local_climate_calibration.py")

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
                ("STATE_ALASKA", "state_trait_siberian_terrain", 10.0, 0.05)):
            with self.subTest(state=state):
                total = self.h(state, 1)["works"] + cal.TRAIT_RESIDUE[trait]["construction"]
                self.assertAlmostEqual(total, construction, delta=tolerance)

    def test_residue_never_exceeds_vanilla(self):
        self.assertEqual(set(cal.TRAIT_RESIDUE), set(cal.VANILLA_CLIMATE_TRAITS))
        for trait, residue in cal.TRAIT_RESIDUE.items():
            for field, value in residue.items():
                self.assertLessEqual(value, cal.VANILLA_CLIMATE_TRAITS[trait][field], (trait, field))
            self.assertEqual(residue["migration"], 0, trait)


if __name__ == "__main__":
    unittest.main()
