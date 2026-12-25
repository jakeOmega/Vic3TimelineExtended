"""Work and farmland in the 1946 start: data/unemployment.csv, and the land that states shared by two countries get."""

import csv
import re
import unittest
from pathlib import Path

MOD = Path(__file__).resolve().parent / "companions" / "late_start_1946"
COMMON = MOD / "common"


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


class TestTable(unittest.TestCase):
    def setUp(self):
        self.rows = rows(MOD / "data" / "unemployment.csv")

    def test_countries_exist_once(self):
        owners = {r["owner"] for p in (MOD / "data" / "economy").glob("*.csv") for r in rows(p)}
        tags = [r["tag"] for r in self.rows]
        self.assertEqual(len(tags), len(set(tags)))
        self.assertEqual(set(), set(tags) - owners)

    def test_figures_are_plausible(self):
        for r in self.rows:
            self.assertTrue(1 <= float(r["idle"]) <= 10, r["tag"])
            self.assertTrue(0 <= float(r["newcomers"]) < 3000, r["tag"])

    def test_sources_are_listed(self):
        keys = {r["key"] for r in rows(MOD / "data" / "sources" / "unemployment.csv")}
        cited = {k for r in self.rows for k in r["sources"].split(";") if k}
        self.assertEqual(keys, cited)

    def test_newcomers_match_the_trains(self):
        """The zones' newcomers are the sums of the routes in docs/transfers_method.md, in thousands."""
        table = text(MOD / "docs" / "transfers_method.md")
        found = {"GUK": 0, "GUS": 0, "GSV": 0}
        zones = {"British": "GUK", "American": "GUS", "Soviet": "GSV"}
        for zone, total in re.findall(r"^\| \w+ to the (\w+) zone \|[^|]*\|[^|]*\| ([\d,]+) \|", table, re.M):
            found[zones[zone]] += int(total.replace(",", "")) // 1000
        self.assertEqual(found, {r["tag"]: int(r["newcomers"]) for r in self.rows if r["tag"] in found})


class TestSharedLand(unittest.TestCase):
    def test_main_mod_gives_shared_regions_their_land(self):
        """The companion had an effect of its own for this until the main mod's PR 3050."""
        event = text(MOD.parents[1] / "events" / "minor_events.txt").split("minor_events_timelineextended.2 =")[0]
        self.assertNotRegex(event, r"NOT = \{ owner = ROOT.owner \}")
        self.assertNotIn("add_arable_land", text(COMMON / "scripted_effects" / "te_late_start_land.txt"))

    def test_events_are_sent(self):
        sent = text(COMMON / "on_actions" / "zz_te_late_start_on_actions.txt")
        self.assertIn("te_late_start_land.1 days = 1", sent)
        self.assertLess(sent.index("te_late_start_add_farmland = yes"), sent.index("te_late_start_land.1 "))


if __name__ == "__main__":
    unittest.main()
