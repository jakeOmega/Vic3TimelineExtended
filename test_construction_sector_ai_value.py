"""The Construction Sector's ai_value (te_construction_market_ai_values.txt): price, and the country's sector staffing.

Runs the real script values through the construction market's evaluator. Owner, 2027-01-02: cheap construction feeds
growth, so the price effect is mild; sectors nobody works in are useless, so the base goes as they empty.
"""
import unittest
from pathlib import Path

from test_construction_market_ai_purchase import _parsed
from test_construction_market_budget_step import Env

ROOT = Path(__file__).resolve().parent
PULSE = ROOT / "common/scripted_effects/te_construction_market_pulse_effects.txt"
EFFECTS = ROOT / "common/scripted_effects/te_construction_market_ai_effects.txt"
FACTORY = 1000


class SectorEnv(Env):
    """State scope. `owner ?=` reads the owner's flags and variables, which the test gives as the state's own."""

    def __init__(self, price, staffing, at_war=False):
        parsed = _parsed()
        self.memo, self.constants, self.values = {}, parsed["constants"], parsed["values"]
        self.names = {"market_goods_pricier": price - 1, "market_goods_cheaper": 1 - price}
        self.variables = {} if staffing is None else {"te_cm_sector_staffing": staffing}
        self.flags, self.triggers = {"is_at_war": at_war}, {}

    def operand(self, raw):
        return super().operand(raw.removeprefix("owner.") if isinstance(raw, str) else raw)

    def one_cond(self, key, op, val):
        if key == "owner":
            return self.cond(val)
        if key == "var:bubble_pressure" and "bubble_pressure" not in self.variables:
            return False
        return super().one_cond(key, op, val)


def score(price, staffing, **kw):
    return SectorEnv(price, staffing, **kw).value("te_construction_sector_ai_value")


class SectorValue(unittest.TestCase):
    def check(self, rows):
        for price, staffing, expected in rows:
            with self.subTest(price=price, staffing=staffing):
                self.assertAlmostEqual(score(price, staffing), expected, delta=1)

    def test_a_staffed_country_follows_the_price_mildly(self):
        self.check([(1.0, 1.0, 5000), (1.0, 0.9, 5000), (1.3, 1.0, 8000), (0.9, 1.0, 4000), (0.8, 1.0, 3000),
                    (0.5, 1.0, 0), (0.001, 1.0, 0)])

    def test_the_base_goes_as_the_sectors_empty(self):
        self.check([(1.0, 0.8, 2500), (0.9, 0.8, 2000), (1.0, 0.7, 0), (0.83, 0.54, 0), (1.0, 0.0, 0)])

    def test_a_shortage_still_draws_builders(self):
        self.check([(1.3, 0.33, 3000)])
        self.assertGreater(score(1.3, 0.33), FACTORY)

    def test_a_country_not_yet_measured_counts_as_staffed(self):
        self.assertEqual(score(1.0, None), score(1.0, 1.0))

    def test_the_brakes_never_take_it_below_nothing(self):
        self.assertAlmostEqual(score(1.0, 1.0, at_war=True), 4500, delta=1)
        self.assertEqual(score(0.8, 0.5, at_war=True), 0)


class Wiring(unittest.TestCase):
    def test_the_weekly_pulse_measures_every_market_country(self):
        pulse = PULSE.read_text(encoding="utf-8-sig")
        call = pulse.index("\t\tte_construction_sector_update_staffing = yes")
        # Outside the AI-only block: a player's investors read it too.
        self.assertLess(call, pulse.index("is_ai = yes"))
        self.assertGreater(call, pulse.index("else_if = {"))

    def test_the_measure_is_cleared_with_the_last_sector(self):
        effect = EFFECTS.read_text(encoding="utf-8-sig")
        effect = effect[effect.index("te_construction_sector_update_staffing = {"):]
        self.assertIn("te_construction_sector_country_levels > 0", effect)
        self.assertIn("remove_variable = te_cm_sector_staffing", effect)


if __name__ == "__main__":
    unittest.main()
