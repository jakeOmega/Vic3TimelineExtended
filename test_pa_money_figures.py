"""Private Actors: a pound figure in its text prints K/M, never in full digits.

The owner (2026-12-08): "I'd like to try to use |K formatting more often for anything that can be a very large number.
Especially when it gets into the millions or billions, it is easy to miss a digit and get charged 10x more than you
think." A sum read as 116226285 takes counting; 116M does not. Two forms hold:

- a figure on a GUI row or tooltip (its data context is the row) splices a switch key, ``$te_pa_fig_<name>$``, that
  prints a figure under 1,000 whole and a larger one as |K, since |K alone prints 80 as 0.08K and 0 as 0.00K
  (scripting_best_practices.md, "`|K` Abbreviates Every Figure, Zero Included"); the switch's branches need the widget's
  data context, so
- a figure in a tooltip a script prints (an event option's custom tooltip, ROOT) and a ledger verb take plain |K.

A figure's own small branch (a key ending ``_n`` or ``_small``) is the one place ``|0`` stays.

Run: .venv/bin/python -m pytest test_pa_money_figures.py -q
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KEY = re.compile(r'^\s*([A-Za-z0-9_]+):\d+ "(.*)"\s*$')
MONEY_FIGURE = re.compile(r"@money!(?:#\w+ )?\[([^\[\]]+)\|([+=\-0-9DKv]+)\]")
WHOLE = {"0", "1", "2", "D", "D0", "D1", "D2"}


def pa_keys() -> dict:
    keys = {}
    for path in sorted((ROOT / "localization" / "english").glob("te_*.yml")):
        for line in path.read_text(encoding="utf-8-sig").split("\n"):
            m = KEY.match(line)
            if m and m.group(1).startswith("te_pa"):
                keys[m.group(1)] = m.group(2)
    return keys


class MoneyFiguresTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.keys = pa_keys()

    def test_no_pound_figure_prints_in_full_digits(self):
        bad = []
        for key, value in self.keys.items():
            if key.endswith(("_n", "_small")):
                continue
            for expr, fmt in MONEY_FIGURE.findall(value):
                if fmt in WHOLE:
                    bad.append(f"{key}: [{expr}|{fmt}]")
        self.assertEqual(bad, [], "a pound figure takes |K, or $te_pa_fig_<name>$ where it can be under 1,000 "
                                  "(test_pa_money_figures.py)")

    def test_each_switch_has_its_two_branches(self):
        used = set()
        for value in self.keys.values():
            used.update(re.findall(r"\$(te_pa_fig_[A-Za-z0-9_]+|te_pa_pvgen_[A-Za-z0-9_]+_fig)\$", value))
        self.assertTrue(used, "no switch is used")
        for name in sorted(used):
            with self.subTest(name=name):
                self.assertIn(name, self.keys)
                switch = self.keys[name]
                self.assertIn(f"'{name}_n', '{name}_k'", switch)
                self.assertIn("'(CFixedPoint)1000'", switch)
                self.assertTrue(self.keys[f"{name}_k"].endswith("|K]"), name)
                self.assertRegex(self.keys[f"{name}_n"], r"\|[01]\]$", name)


if __name__ == "__main__":
    unittest.main()
