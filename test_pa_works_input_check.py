"""Build Works' self-check pa_works_hq_input (#2760): armed only where the input goes on a headquarters that had none,
and a market whose other buyers swamp the input gives no verdict.

Run: .venv/bin/python -m pytest test_pa_works_input_check.py -q
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EFFECTS = "common/scripted_effects/te_pa_wk_effects.txt"
DEBUG_VALUES = "common/script_values/te_pa_debug_values.txt"


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def block(src: str, name: str) -> str:
    m = re.search(rf"^{re.escape(name)} = \{{", src, re.M)
    assert m, name
    depth = 0
    for j in range(m.end() - 1, len(src)):
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0:
                return src[m.end():j]
    raise AssertionError(name)


def verdict(before: float, after: float, want: float, n: int, tries: int = 5) -> str:
    """The check's rule, as te_pa_wk_sc_input writes it."""
    d, half = after - before, want * 0.5
    if half <= d <= 10 * want:
        return "OK"
    if -half < d < half:
        return "BROKEN"
    return "INCONCLUSIVE" if n >= tries else "swamped"


class WorksInputCheckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = text(EFFECTS)
        cls.check = block(cls.effects, "te_pa_wk_sc_input")
        cls.monthly = block(cls.effects, "te_pa_wk_monthly")

    def test_armed_only_where_the_input_is_new(self):
        # The flag is read before te_pa_wk_hq_off drops the headquarters it names.
        self.assertLess(self.monthly.index("te_pa_wk_had_in value = 1"), self.monthly.index("te_pa_wk_hq_off = yes"))
        self.assertRegex(self.monthly, r"limit = \{ has_variable = te_pa_wk_hq \}\s*"
                                       r"set_local_variable = \{ name = te_pa_wk_had_in value = 1 \}")
        arm = self.check[self.check.index("else_if"):]
        arm = arm[arm.rindex("else_if"):]
        self.assertIn("local_var:te_pa_wk_had_in ?= 0", arm)
        # Only in a market small enough to show it: January 1948 read BROKEN for 12.56 among 5,265 orders.
        self.assertIn("market_goods_buy_orders <= te_pa_sc_wk_in_market", arm)
        self.assertRegex(text(DEBUG_VALUES), re.compile(r"^te_pa_sc_wk_in_market = 500$", re.M))

    def test_three_ways(self):
        for name in ("TE_SELF_CHECK OK pa_works_hq_input", "TE_SELF_CHECK BROKEN pa_works_hq_input",
                     "TE_SELF_CHECK INCONCLUSIVE pa_works_hq_input", "TE_PA_INFO pa_works_hq_input swamped"):
            self.assertIn(name, self.check)
        self.assertIn("global_var:te_pa_sc_wk_in_n >= te_pa_sc_wk_in_tries", self.check)
        self.assertRegex(text(DEBUG_VALUES), re.compile(r"^te_pa_sc_wk_in_tries = 5$", re.M))
        # Only a verdict ends it; a swamped reading leaves the count for the next.
        self.assertEqual(self.check.count("set_global_variable = { name = te_pa_sc_wk_in_done_v4 value = 1 }"), 3)

    def test_the_readings_of_2026_12_18_give_no_verdict(self):
        # #2760's two readings: other buyers fell 13 and 7 times the input.
        self.assertEqual(verdict(2614.26, 2377.98, 18.05, 1), "swamped")
        self.assertEqual(verdict(2494.98, 2362.87, 18.05, 1), "swamped")
        self.assertEqual(verdict(2494.98, 2362.87, 18.05, 5), "INCONCLUSIVE")
        self.assertEqual(verdict(1000, 1010, 18.05, 1), "OK")
        # 2026-12-23: a purchase multiplied by the headquarters' staffed levels read OK
        self.assertEqual(verdict(246.91, 849.39, 7.69, 1), "swamped")
        self.assertIn("global_var:te_pa_sc_wk_in_d <= te_pa_sc_wk_in_most", self.check)
        self.assertRegex(text(DEBUG_VALUES), r"te_pa_sc_wk_in_most = \{ value = global_var:te_pa_sc_wk_in_want multiply = 10 \}")
        self.assertEqual(verdict(1000, 1002, 18.05, 1), "BROKEN")
        self.assertEqual(verdict(1000, 992, 18.05, 1), "BROKEN")


if __name__ == "__main__":
    unittest.main()
