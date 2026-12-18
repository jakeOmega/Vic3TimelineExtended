"""Idle capital (#2737): Overinvestment's second way in, for a pool far above GDP that the private queue
doesn't spend, and the yearly drain of the stock above GDP. Rule: docs/systems/mod_systems/construction.md
§ Excess Private Construction, "Idle capital"."""

import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
ON_ACTIONS = ROOT / "common/on_actions/extra_on_actions.txt"
VALUES = ROOT / "common/script_values/extra_script_values.txt"


def parse(path):
    parser = ParadoxFileParser()
    return parser.parse_object(parser.tokenize("{" + path.read_text(encoding="utf-8-sig") + "}"))[0]


def ops(block):
    """A script value's body as (op, argument) pairs in order."""
    items = block[1]
    items = items if isinstance(items, list) else [{k: v} for k, v in items.items()]
    return [(k, v[1]) for item in items for k, v in item.items()]


def evaluate(name, values, scope):
    """A script value of plain arithmetic, over `scope`'s triggers and the file's other values."""
    entry = values[name]
    if not isinstance(entry[1], (list, dict)):
        return float(entry[1])
    result = 0.0

    def arg(a):
        if a in scope:
            return scope[a]
        if a in values:
            return evaluate(a, values, scope)
        return float(a)

    for op, a in ops(entry):
        x = arg(a)
        if op == "value":
            result = x
        elif op == "add":
            result += x
        elif op == "subtract":
            result -= x
        elif op == "multiply":
            result *= x
        elif op == "divide":
            result /= x
        elif op == "max":
            result = min(result, x)
        elif op == "min":
            result = max(result, x)
        else:
            raise AssertionError(f"{name}: unmodelled op {op}")
    return result


def on_action_body():
    text = ON_ACTIONS.read_text(encoding="utf-8-sig")
    start = text.index("excess_private_construction_on_action = {")
    end = text.index("\n}\n", start)
    return text[start:end]


def pulse(pool, gdp, idle, values):
    """One yearly pulse of the idle-capital part of the on-action: (pool, idle, overinvested)."""
    if gdp > 0 and pool > evaluate("te_idle_pool_entry", values, {"gdp": gdp, "investment_pool": pool}):
        idle = True
    elif idle and pool <= gdp:
        idle = False
    overinvested = pool > gdp and idle
    if idle:
        pool += evaluate("te_idle_pool_drain", values, {"gdp": gdp, "investment_pool": pool})
    return pool, idle, overinvested


class IdlePoolScriptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parse(VALUES)
        cls.body = on_action_body()

    def test_entry_sets_the_episode_variable(self):
        self.assertRegex(self.body, r"gdp > 0\s+investment_pool > te_idle_pool_entry\s+\}\s+set_variable = te_idle_pool")

    def test_exit_is_overinvestments_own(self):
        self.assertRegex(self.body, r"has_variable = te_idle_pool\s+investment_pool <= gdp\s+\}\s+remove_variable = te_idle_pool")

    def test_overinvestment_has_both_ways_in(self):
        block = self.body[self.body.index("remove_modifier = overinvestment_modifier"):]
        add = block[:block.index("name = overinvestment_modifier")]
        self.assertIn("investment_pool > gdp", add)
        self.assertIn("has_variable = te_idle_pool", add)
        self.assertRegex(add, r"var:too_much_private_construction_cached > 1000")

    def test_drain_runs_while_idle(self):
        self.assertRegex(self.body, r"has_variable = te_idle_pool\s+\}\s+add_investment_pool = te_idle_pool_drain")

    def test_drain_is_a_quarter_of_the_excess_and_never_a_gain(self):
        self.assertAlmostEqual(evaluate("te_idle_pool_drain", self.values, {"gdp": 100, "investment_pool": 450}), -100)
        self.assertEqual(evaluate("te_idle_pool_drain", self.values, {"gdp": 100, "investment_pool": 40}), 0)


class IdlePoolModelTests(unittest.TestCase):
    """The pulse on the Roman game's Britain (#2737) and on ordinary pools."""

    @classmethod
    def setUpClass(cls):
        cls.values = parse(VALUES)

    def test_britain_2062_returns_to_gdp_in_24_years(self):
        gdp, pool, idle = 336.2e6, 154.08e9, False
        years = 0
        while True:
            pool, idle, overinvested = pulse(pool, gdp, idle, self.values)
            years += 1
            if not idle:
                break
            self.assertTrue(overinvested)
            self.assertLess(years, 40)
        self.assertLessEqual(pool, gdp)
        self.assertGreaterEqual(pool, 0)
        self.assertEqual(years, 25)  # 24 years of drain, and the pulse that finds it at GDP

    def test_an_ordinary_pool_is_untouched(self):
        # A pool the market spends settles near 24 weeks of gross income, a small share of GDP.
        for gdp, pool in ((336.2e6, 0.1 * 336.2e6), (1e9, 1.9e9), (1e9, -5e6)):
            self.assertEqual(pulse(pool, gdp, False, self.values), (pool, False, False))

    def test_hysteresis_between_twice_and_once_gdp(self):
        gdp = 1e9
        _, idle, _ = pulse(1.5e9, gdp, True, self.values)
        self.assertTrue(idle)  # entered above 2x, still above 1x: the episode holds
        _, idle, _ = pulse(1.5e9, gdp, False, self.values)
        self.assertFalse(idle)  # never above 2x: no episode

    def test_an_inflow_that_outruns_the_pulse_stays_bounded(self):
        # Britain's foreign profits, about 6B a year, flow in only in a year out of Overinvestment.
        gdp, pool, idle, peak = 336.2e6, 154.08e9, False, 0.0
        for _ in range(200):
            pool, idle, overinvested = pulse(pool, gdp, idle, self.values)
            if not overinvested:
                pool += 6.06e9
            peak = max(peak, pool) if _ > 30 else peak
        self.assertLess(peak, 6.06e9 + 2 * gdp)

    def test_no_gdp_never_enters(self):
        self.assertEqual(pulse(5e6, 0, False, self.values), (5e6, False, False))


if __name__ == "__main__":
    unittest.main()
