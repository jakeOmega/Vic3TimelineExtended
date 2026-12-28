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


class FloorTest(unittest.TestCase):
    def test_a_heavy_bloc_of_one_state_stands(self):
        """1836 Russia's Ingria bloc, one state of about 9%, dissolved and formed again while one state counted as
        under the floor (2026-12-28)."""
        c = model.run("RUS", 30)
        ingria = [b for b in c.blocs.values() if b.anchor == "STATE_INGRIA"]
        self.assertEqual([len(b.members) for b in ingria], [1])
        self.assertGreater(ingria[0].weight, model.W("floor") * c.total_w)
        self.assertFalse([line for line in c.log if ": 724 " in line])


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



class SplitTest(unittest.TestCase):
    """An oversized bloc's far region leaves as a bloc in the weakest's slot (te_rb_split_check), and a state no ring
    reaches favors the nearest anchor (te_rb_sea_read); owner, 2026-12-27: his Italy's fifth bloc held 57 of 99 states."""

    @staticmethod
    def _country(places):
        """A chain of 21 states along the equator, 2 degrees apart (cap 3); S0, S2 and S4 anchor blocs 1 to 3, and
        bloc 3 holds S4 and all beyond it, as conquests chained onto its edge would leave it."""
        regions = [f"S{i}" for i in range(21)]
        places.update({r: (0.0, 2.0 * i, 1.0) for i, r in enumerate(regions)})
        recs = [dict(region=r, owner="XXX", incorporated=True, people=100000, slaves=0, cultures={"a": 1.0},
                     levels={"bg_agriculture": 1}) for r in regions]
        adj = {f"{r}|XXX": set() for r in regions}
        for a, b in zip(regions, regions[1:]):
            adj[f"{a}|XXX"].add(f"{b}|XXX")
            adj[f"{b}|XXX"].add(f"{a}|XXX")
        c = model.Country("XXX", recs, adj)
        for s in ("S0", "S2", "S4"):
            c.make(s)
        for i, r in enumerate(regions):
            c.slot[r] = 1 if i < 2 else 2 if i < 4 else 3
        for b in c.blocs.values():
            b.since = 10
        c.year = 10
        c.bloc_means()
        return c

    def setUp(self):
        model.distance("STATE_NEW_YORK", "STATE_OHIO")  # the places are read
        self.saved = dict(model._PLACES)
        self.addCleanup(lambda: (model._PLACES.clear(), model._PLACES.update(self.saved)))

    def test_the_far_region_leaves_after_two_refreshes_and_not_again_at_once(self):
        c = self._country(model._PLACES)
        self.assertFalse(c.split())
        self.assertTrue(c.split())
        self.assertEqual(len(c.blocs), 3)
        self.assertEqual(sum("725" in x for x in c.log), 1)
        self.assertLess(max(len(b.members) for b in c.blocs.values()), 17)
        self.assertEqual(c.split_no, c.year + rb_weights.value("split_wait"))
        self.assertFalse(c.split())
        self.assertEqual(c.split_n, 0)

    def test_a_bloc_of_ordinary_size_never_splits(self):
        c = self._country(model._PLACES)
        for i in range(21):
            c.slot[f"S{i}"] = 1 + (i >= 7) + (i >= 14)
        c.blocs[2].anchor, c.blocs[3].anchor = "S10", "S17"
        c.bloc_means()
        self.assertFalse(c.split())
        self.assertFalse(c.split())

    def test_a_state_overseas_favors_the_nearer_anchor(self):
        c = self._country(model._PLACES)
        model._PLACES["S20"] = (0.0, -4.0, 1.0)
        near = model.distance("S20", "S0")
        geo = {n: c.affinity("S20", c.blocs[n], {}, near)["geo"] for n in (1, 3)}
        w = rb_weights.value
        self.assertEqual(geo[1], w("geo_none"))
        self.assertAlmostEqual(geo[3], w("geo_none") - w("sea_step") * 8)
        self.assertGreaterEqual(c.affinity("S20", c.blocs[3], {}, -999)["geo"], w("geo_none") - w("sea_max"))

    def test_no_1836_start_splits_early(self):
        for tag, c in model.countries().items():
            for _ in range(12 if c.cap() > 1 else 0):
                c.refresh()
            self.assertEqual(c.split_no, 0, tag)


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
