"""Climate Dislocation: the adapted-temperature model (plan 2026-12-09, D6; Task 7).

A country's T_adapted chases the felt anomaly at a yearly rate (0.05, doubled by Climate Adaptation); the gap between
them, capped at 2.0 °C, scales gw_climate_dislocation. scripts/analysis/climate_dislocation_model.py is the model and
prints the plan's § Evidence tables; test_climate_dislocation_script (Task 8) holds the script to it.

    python3 -m pytest test_climate_dislocation.py -q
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


model = load("climate_dislocation_model", "scripts/analysis/climate_dislocation_model.py")
COLD_REGIONS = ("STATE_YUKON_TERRITORY", "STATE_OB", "STATE_NUNAVUT", "STATE_YAKUTSK", "STATE_UPPER_YENISEYSK")


class Model(unittest.TestCase):

    def test_constants(self):
        self.assertEqual((model.RATE_BASE, model.RATE_ADAPTATION, model.GAP_MAX, model.MIN_GAP),
                         (0.05, 0.05, 2.0, 0.01))
        self.assertEqual(model.EFFECTS, {"throughput": 4, "farms": 15, "construction": 5, "infrastructure": 5})

    def test_exponential_convergence(self):
        """At a constant felt anomaly the gap shrinks by the rate each year: 0.95 a year at the base rate."""
        t_adapted = 0.0
        for n in range(1, 31):
            t_adapted = model.step(t_adapted, 1.0, model.RATE_BASE)
            self.assertAlmostEqual(1.0 - t_adapted, 0.95 ** n, places=9)

    def test_adaptation_doubles_the_rate(self):
        rate = model.RATE_BASE + model.RATE_ADAPTATION
        self.assertAlmostEqual(rate, 0.1, places=12)
        base, adapted = 0.0, 0.0
        for n in range(1, 6):
            base = model.step(base, 1.0, model.RATE_BASE)
            adapted = model.step(adapted, 1.0, rate)
            self.assertAlmostEqual(1.0 - adapted, 0.9 ** n, places=9)
        self.assertAlmostEqual(1.0 - base, 0.774, places=3)
        self.assertAlmostEqual(1.0 - adapted, 0.590, places=3)

    def test_two_sided(self):
        """A fall in the felt anomaly dislocates too: the gap is absolute, and closes as the adapted figure falls."""
        t_adapted = 2.0
        self.assertAlmostEqual(model.scale(t_adapted, 1.0), 1.0, places=12)
        last = model.scale(t_adapted, 1.0)
        for _ in range(30):
            t_adapted = model.step(t_adapted, 1.0, model.RATE_BASE)
            now = model.scale(t_adapted, 1.0)
            self.assertLess(now, last)
            last = now

    def test_gap_cap(self):
        self.assertEqual(model.scale(0.0, 3.2), 2.0)

    def test_unset_or_rule_off_is_zero(self):
        self.assertEqual(model.scale(None, 2.5), 0)
        self.assertEqual(model.scale(0.0, 2.5, rule_on=False), 0)
        self.assertEqual(model.scale(1.0, 1.005), 0)  # under MIN_GAP

    def test_step_clamps_the_rate(self):
        self.assertEqual(model.step(0.0, 2.0, 1.7), 2.0)
        self.assertEqual(model.step(0.5, 2.0, -0.3), 0.5)

    def test_no_free_boom_in_a_rapid_ramp(self):
        """The brief's acceptance: a cold region's farms gain from warming only once it slows. Under the rapid path at
        the base rate the net farm effect stays at or below its 2015 level to 2035, and has gained 1.5 points by 2075."""
        for state in COLD_REGIONS:
            net = model.net_farm(state, model.PATHS["rapid"], model.RATE_BASE)
            with self.subTest(state=state):
                for year in range(2016, 2036):
                    self.assertLessEqual(net[year] - net[2015], 0.0, year)
                self.assertGreaterEqual(net[2075] - net[2015], 1.5)

    def test_shock_tail(self):
        """A termination shock dislocates for decades: the gap is still over 1.2 °C three years on and fades by 2100."""
        run = model.simulate(model.PATHS["shock"], model.RATE_BASE)
        self.assertGreaterEqual(run[2063][1], 1.2)
        self.assertLessEqual(run[2080][1], 0.65)
        self.assertLessEqual(run[2100][1], 0.25)

    def test_adaptation_is_visibly_faster(self):
        rate = model.RATE_BASE + model.RATE_ADAPTATION
        for path, year, share in (("steady", 2060, 0.6), ("shock", 2080, 0.5)):
            base = model.simulate(model.PATHS[path], model.RATE_BASE)[year][1]
            adapted = model.simulate(model.PATHS[path], rate)[year][1]
            with self.subTest(path=path):
                self.assertLess(adapted, share * base)

    def test_paths_match_the_evidence(self):
        """The plan's § Evidence figures, so a change to a path or a rate shows in the plan's numbers."""
        rate = model.RATE_BASE + model.RATE_ADAPTATION
        for path, year, base, adapted in (("steady", 2015, 0.32, 0.18), ("steady", 2060, 0.57, 0.30),
                                          ("steady", 2100, 0.19, 0.03), ("rapid", 2045, 0.85, 0.49),
                                          ("rapid", 2070, 0.38, 0.08), ("shock", 2063, 1.37, 1.20),
                                          ("shock", 2070, 1.01, 0.62), ("shock", 2080, 0.61, 0.22),
                                          ("shock", 2100, 0.22, 0.03)):
            with self.subTest(path=path, year=year):
                self.assertAlmostEqual(model.simulate(model.PATHS[path], model.RATE_BASE)[year][1], base, delta=0.006)
                self.assertAlmostEqual(model.simulate(model.PATHS[path], rate)[year][1], adapted, delta=0.006)


if __name__ == "__main__":
    unittest.main()
