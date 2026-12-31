"""Business Services: twelve industries can buy services from the town centers of their state (owner, 2026-12-31).

docs/systems/mod_systems/production_methods.md, section "Business services". These hold the rule for the figures:
a contract pays while services are cheap and stops paying where they are scarce, nothing opens before era 6, and the
default buys nothing, so an early game is untouched.

Run: python3 -m pytest test_business_services.py -q
"""
import unittest

from scripts.analysis.business_services_model import BASE, GROUP, TIERS, Methods, bought_at, price

FIRST_ERA = 6
BREAK_EVEN = (39, 52)           # what a unit of services can cost before the contract loses money, main good at base
EARNS = (0.035, 0.135)          # what it adds at base prices to the best main method open when it opens


class BusinessServicesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = Methods()

    def contracts(self):
        for building in self.m.industries():
            for tier in TIERS:
                yield building, f"pm_{tier}_{building}"

    def test_twelve_industries_each_with_its_own_group(self):
        self.assertEqual(len(self.m.industries()), 12)
        for building in self.m.industries():
            group = GROUP + building[len("building_"):]
            with self.subTest(building=building):
                self.assertEqual(self.m.groups_of(building).count(group), 1)
                self.assertEqual(self.m.in_group(group),
                                 ["pm_no_business_services", *(f"pm_{t}_{building}" for t in TIERS)])

    def test_the_default_changes_nothing(self):
        self.assertEqual(self.m.goods("pm_no_business_services"), {})

    def test_nothing_opens_before_era_six(self):
        for building, name in self.contracts():
            with self.subTest(method=name):
                self.assertGreaterEqual(self.m.era(name), FIRST_ERA)

    def test_a_contract_buys_services_and_makes_more_of_the_main_good(self):
        for building, name in self.contracts():
            goods = self.m.goods(name)
            main = {g for pm in self.m.in_group(self.m.groups_of(building)[0]) for g, n in self.m.goods(pm).items() if n > 0}
            with self.subTest(method=name):
                self.assertLess(goods.pop("services"), 0)
                self.assertEqual(len(goods), 1)
                (good, amount), = goods.items()
                self.assertGreater(amount, 0)
                self.assertIn(good, main)

    def test_it_stops_paying_where_services_are_scarce(self):
        for _, name in self.contracts():
            goods = self.m.goods(name)
            worth = sum(self.m.price[g] * n for g, n in goods.items() if n > 0) / -goods["services"]
            with self.subTest(method=name):
                self.assertTrue(BREAK_EVEN[0] <= worth <= BREAK_EVEN[1], worth)

    def test_it_adds_a_little_at_base_prices(self):
        for building, name in self.contracts():
            main = self.m.in_group(self.m.groups_of(building)[0])
            best = max(self.m.earned(pm) for pm in main if self.m.era(pm) <= self.m.era(name) + 1)
            with self.subTest(method=name):
                self.assertTrue(EARNS[0] <= self.m.earned(name) / best <= EARNS[1], self.m.earned(name) / best)

    def test_each_tier_buys_more(self):
        for building in self.m.industries():
            bought = [-self.m.goods(f"pm_{t}_{building}")["services"] for t in TIERS]
            with self.subTest(building=building):
                self.assertEqual(bought, sorted(set(bought)))

    def test_the_model_reads_a_price_both_ways(self):
        for p in (5, 20, BASE, 45, 59):
            self.assertAlmostEqual(price(1, bought_at(p)), p, places=6)


if __name__ == "__main__":
    unittest.main()
