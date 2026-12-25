"""Build Works' purchase of construction (te_pa_wk_in_units) against the amounts read from saves on 2026-12-25, which
settled what the retired self-check pa_works_hq_input watched for.

Run: .venv/bin/python -m pytest test_pa_works_input.py -q
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VALUES = (ROOT / "common/script_values/te_pa_wk_values.txt").read_text(encoding="utf-8-sig")
EFFECTS = (ROOT / "common/scripted_effects/te_pa_wk_effects.txt").read_text(encoding="utf-8-sig")


def number(name: str) -> float:
    m = re.search(rf"^{name} = ([\d.]+)$", VALUES, re.M)
    assert m, name
    return float(m.group(1))


def weekly(points: float, goods_per_point: float) -> float:
    """What a headquarters buys a week: the works' points over its weeks, at the home's goods a point."""
    months = min(max(round(points / number("te_pa_wk_pts_per_month")), number("te_pa_wk_months_min")),
                 number("te_pa_wk_months_max"))
    return points * goods_per_point / (months * 4.33)


class WorksInputTest(unittest.TestCase):
    def test_the_formula(self):
        body = re.sub(r"\s+", " ", VALUES[VALUES.index("te_pa_wk_in_units = {"):VALUES.index("te_pa_wk_out_units = {")])
        self.assertEqual(body.strip(), "te_pa_wk_in_units = { value = var:te_pa_wk_pts "
                         "multiply = scope:te_pa_home.te_construction_market_goods_per_point "
                         "divide = { value = var:te_pa_wk_months multiply = 4.33 min = 1 } divide = te_pa_wk_hq_base "
                         "divide = { value = var:te_pa_wk_staff min = 0.25 } }")
        # the staffed levels are read before the amount they divide
        self.assertLess(EFFECTS.index("name = te_pa_wk_staff value"), EFFECTS.index("name = te_pa_wk_in value"))

    def test_the_amounts_read_in_saves(self):
        self.assertAlmostEqual(weekly(600, 1), 11.5, delta=0.1)
        self.assertAlmostEqual(weekly(600, 1.65), 19.1, delta=0.1)   # Massey-Harris 18.8 in 1953
        self.assertAlmostEqual(weekly(2000, 1), 19.2, delta=0.1)     # General Electric 26.7 in 1950, at about 1.39
        self.assertAlmostEqual(weekly(2000, 1.65), 31.8, delta=0.1)

    def test_the_self_check_is_retired(self):
        self.assertNotIn("te_pa_sc_wk_in", EFFECTS)
        self.assertNotIn("te_pa_wk_had_in", EFFECTS)


if __name__ == "__main__":
    unittest.main()
