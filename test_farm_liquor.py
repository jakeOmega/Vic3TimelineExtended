"""Rye farms' potato methods leave the liquor to the Food Industry's distilleries (owner, 2026-12-24).

Modern and Designed Potatoes once made 45 and 90 liquor a level, with no staff or inputs of
their own, and on a 2043 save rye farms made 92% of the world's liquor at a price no distillery
could meet (docs/systems/mod_systems/production_methods.md § "Liquor from farms and
distilleries"). These tests hold the farm's liquor near vanilla's Potatoes (10 a level) and keep
each potato method worth what the orchard beside it is worth at base prices.

Run: python3 -m pytest test_farm_liquor.py -q
"""
import os
import sys
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPO)

from test_ranch_plantation_methods import _data  # noqa: E402

GROUP = "pmg_secondary_building_rye_farm"
VANILLA = "pm_potatoes"
PAIRS = (("pm_modern_potatoes", "pm_modern_apple_orchards"),
         ("pm_designed_potatoes", "pm_designed_apple_orchards"))
MOST_LIQUOR = 1.5  # times vanilla's Potatoes


class FarmLiquorTest(unittest.TestCase):
    def test_the_potato_methods_are_the_rye_farms_liquor(self):
        """A new liquor method on the rye farm has to be weighed here too."""
        data = _data()
        makers = [m for m in data.methods(GROUP) if data.goods(m, "output").get("liquor", 0) > 0]
        self.assertEqual(makers, [VANILLA] + [potatoes for potatoes, _ in PAIRS])

    def test_later_potatoes_make_little_more_liquor_than_vanillas(self):
        data = _data()
        base = data.goods(VANILLA, "output")["liquor"]
        for potatoes, _orchard in PAIRS:
            with self.subTest(method=potatoes):
                self.assertLessEqual(data.goods(potatoes, "output")["liquor"], base * MOST_LIQUOR)

    def test_potatoes_are_worth_what_the_orchard_is(self):
        data = _data()
        for potatoes, orchard in PAIRS:
            with self.subTest(method=potatoes):
                cost, value = data.value([potatoes])
                orchard_cost, orchard_value = data.value([orchard])
                self.assertEqual(value - cost, orchard_value - orchard_cost)


if __name__ == "__main__":
    unittest.main()
