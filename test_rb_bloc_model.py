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



class FaithTest(unittest.TestCase):
    """A bloc's faith (te_rb_profile_religion, the model's faith()): the one that sets it apart, not its largest. The
    1836 Ottoman Baghdad bloc's Sunni outnumber its Shia, but are as common in the rest of the empire (owner,
    2026-12-11: faith counts in heritage)."""

    @classmethod
    def setUpClass(cls):
        cls.tur = model.run("TUR", refreshes=3)

    def test_the_baghdad_bloc_reads_its_shia(self):
        bloc = next(b for b in self.tur.blocs.values() if b.anchor == "STATE_BAGHDAD")
        self.assertEqual(bloc.religion, "shiite")

    def test_a_bloc_of_the_country_s_faith_reads_it(self):
        bloc = next(b for b in self.tur.blocs.values() if b.anchor == "STATE_ANKARA")
        self.assertEqual(bloc.religion, "sunni")

    def test_the_snapshot_holds_each_state_s_faiths(self):
        snap = model.load()
        self.assertTrue(all(r.get("religions") for r in snap.values()))


if __name__ == "__main__":
    unittest.main()
