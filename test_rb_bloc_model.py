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


class CompassTest(unittest.TestCase):
    """A bloc is named for a side of the country before a diagonal (owner, 2026-12-23)."""

    def test_the_united_states_reads_north_south_and_west(self):
        got = model.bloc_compass(model.run("USA"))
        self.assertEqual(got, {"STATE_NEW_YORK": "N", "STATE_VIRGINIA": "S", "STATE_OHIO": "W"})

    def test_two_diagonal_halves_are_north_and_south(self):
        self.assertEqual(model.compass({"a": (3, -2.5), "b": (-3, 2.5)}), {"a": "N", "b": "S"})

    def test_a_country_that_runs_east_to_west_is_split_that_way(self):
        self.assertEqual(model.compass({"a": (2.2, -5), "b": (-2.2, 5)}), {"a": "W", "b": "E"})

    def test_a_side_another_bloc_holds_is_left_to_it(self):
        # b lies due south, so a, southwest of the centre, takes west; with a western bloc too it stays southwestern
        self.assertEqual(model.compass({"a": (-3, -3), "b": (-6, 0)})["a"], "W")
        self.assertEqual(model.compass({"a": (-3, -3), "b": (-6, 0), "c": (0, -6)})["a"], "SW")

    def test_no_two_diagonal_blocs_take_one_side(self):
        got = model.compass({"nw": (4, -4), "ne": (3, 3), "sw": (-3, -3), "se": (-4, 4)})
        self.assertEqual(len(set(got.values())), 4)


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

    def test_no_seed_lighter_than_the_floor_share(self):
        """The 1836 Russian Dobrudja (0.02% of Russia) seeded a bloc of itself and Sakhalin (owner, 2026-12-11)."""
        least = rb_weights.value("seed_min_share")
        for tag, c in model.countries().items():
            if not c.cap():
                continue
            c.refresh()
            with self.subTest(tag=tag):
                for b in c.blocs.values():
                    self.assertGreaterEqual(c.s[b.anchor]["w"], least * c.total_w, b.anchor)
        rus = model.run("RUS", refreshes=1)
        self.assertNotIn("STATE_DOBRUDJA", [b.anchor for b in rus.blocs.values()])


class OverseasTest(unittest.TestCase):
    """An unincorporated state that no bloc reaches over its country's land joins none (te_rb_score)."""

    def test_an_island_colony_joins_no_bloc(self):
        def rec(region, inc=True, people=100000):
            return dict(region=region, owner="XXX", incorporated=inc, people=people, slaves=0,
                        cultures={"a": 1.0}, levels={"bg_agriculture": 1})
        regions = [f"S{i}" for i in range(16)]
        recs = [rec(r) for r in regions] + [rec("ISLAND", inc=False), rec("FRONTIER", inc=False)]
        adj = {r: set() for r in regions + ["ISLAND", "FRONTIER"]}
        for a, b in zip(regions, regions[1:]):
            adj[a].add(b)
            adj[b].add(a)
        adj["S15"].add("FRONTIER")
        adj["FRONTIER"].add("S15")
        # A neighbour that another country owns is no land link: ISLAND touches only YYY's part of S0.
        adj = {f"{k}|XXX": {f"{n}|XXX" for n in v} for k, v in adj.items()}
        adj["ISLAND|XXX"].add("S0|YYY")
        c = model.Country("XXX", recs, adj)
        for _ in range(3):
            c.refresh()
        self.assertTrue(c.blocs)
        self.assertEqual(c.slot["ISLAND"], 0)
        self.assertNotEqual(c.slot["FRONTIER"], 0)
        self.assertTrue(all(c.slot[r] for r in regions))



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



class KinTest(unittest.TestCase):
    """Heritage weighs how alike cultures and faiths are, from their traits alone (owner, 2026-12-11)."""

    def test_the_same_is_whole(self):
        self.assertEqual(model.kin("cultures", "mashriqi", "mashriqi"), 1.0)

    def test_kin_cultures_count_in_part(self):
        w = rb_weights.value
        # one heritage and one language trait in common
        self.assertAlmostEqual(model.kin("cultures", "north_german", "south_german"),
                               min(w("kin_heritage") + w("kin_language"), w("kin_max")))
        self.assertLess(model.kin("cultures", "north_german", "south_german"), 1.0)

    def test_unlike_cultures_count_for_little(self):
        self.assertLess(model.kin("cultures", "turkish", "mashriqi"),
                        model.kin("cultures", "north_german", "south_german"))

    def test_sister_faiths_count_in_part(self):
        self.assertAlmostEqual(model.kin("religions", "catholic", "protestant"), rb_weights.value("kin_rel_heritage"))
        self.assertAlmostEqual(model.kin("religions", "sunni", "shiite"), rb_weights.value("kin_rel_heritage"))
        self.assertLess(model.kin("religions", "sunni", "orthodox"), model.kin("religions", "sunni", "shiite"))


if __name__ == "__main__":
    unittest.main()
