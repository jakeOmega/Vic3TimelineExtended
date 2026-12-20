"""A script value's `round = yes` gives a signed 32-bit whole number: past 2,147,483,647 it wraps, silently (read in
game, 2026-12-20; docs/guides/scripting_best_practices.md, "A Large Number Wraps"). So no value that is a sum of money
rounds it whole; one that divides by a step first may."""

import glob
import os
import re
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
MONEY = re.compile(r"\b(gdp|income|investment_pool|gold_reserves\w*|covert_operations_cost_scale|covert_operation_cost_mult"
                   r"|covert_disp_cost_per_level|ch_program_funding_(?:total_)?cost_mult)\b")


def bodies():
    for path in sorted(glob.glob(os.path.join(ROOT, "common", "script_values", "*.txt"))):
        with open(path, encoding="utf-8-sig") as fh:
            text = re.sub(r"#[^\n]*", "", fh.read())
        for m in re.finditer(r"(?m)^(\w+)\s*=\s*\{", text):
            depth = 0
            for end in range(m.end() - 1, len(text)):
                depth += (text[end] == "{") - (text[end] == "}")
                if depth == 0:
                    break
            yield os.path.basename(path), m.group(1), text[m.end():end]


def rounds_money(body):
    m = re.search(r"\b(?:round|floor|ceiling)\s*=\s*yes", body)
    return bool(m and MONEY.search(body[:m.start()]) and not re.search(r"\bdivide\s*=", body[:m.start()]))


class MoneyRoundingTest(unittest.TestCase):
    def test_the_check_sees_the_bug(self):
        self.assertTrue(rounds_money("value = gdp multiply = 0.03 round = yes"))
        self.assertFalse(rounds_money("value = gdp divide = 1000 round = yes multiply = 1000"))
        self.assertFalse(rounds_money("value = gdp multiply = 0.03"))

    def test_no_value_rounds_money_whole(self):
        found = [f"{path}: {name}" for path, name, body in bodies() if rounds_money(body)]
        self.assertEqual(found, [])

    def test_the_swap_line_divides_gdp_first(self):
        body = next(b for _, name, b in bodies() if name == "te_mon_swap_line_limit")
        self.assertLess(body.index("divide = 10000"), body.index("multiply = te_mon_swap_size_bp_or_default"))


if __name__ == "__main__":
    unittest.main()
