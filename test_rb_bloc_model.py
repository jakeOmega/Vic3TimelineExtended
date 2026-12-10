"""The Regional Blocs offline model (scripts/analysis/rb_bloc_model.py): the 1836 United States reads North, South
and West, with every unincorporated state in a bloc, none an anchor, and the weights the script reads are the model's
(scripts/generators/data/rb_weights.py). Plan docs/superpowers/plans/2026-12-10-pa-regional-blocs.md, Task a1.

Run: .venv/bin/python -m pytest test_rb_bloc_model.py -q
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts/analysis"))
sys.path.insert(0, str(ROOT / "scripts/generators/data"))

import rb_bloc_model as model  # noqa: E402
import rb_weights  # noqa: E402


class UnitedStatesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.us = model.run("USA", refreshes=12)

    def test_north_south_and_west(self):
        self.assertEqual(model.check_us(self.us), [])

    def test_every_state_is_in_a_bloc(self):
        self.assertEqual([s for s in self.us.s if not self.us.slot.get(s)], [])


class WorldTest(unittest.TestCase):
    def test_no_country_holds_more_than_the_cap_or_an_unincorporated_anchor(self):
        cap = rb_weights.value("cap_max")
        for tag, c in model.countries().items():
            for _ in range(3):
                c.refresh()
            with self.subTest(tag=tag):
                self.assertLessEqual(len(c.blocs), cap)
                for b in c.blocs.values():
                    self.assertTrue(c.s[b.anchor]["incorporated"], b.anchor)


if __name__ == "__main__":
    unittest.main()
