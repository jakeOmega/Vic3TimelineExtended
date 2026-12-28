"""Work and farmland in the 1946 start: data/unemployment.csv, and the land that states shared by two countries get."""

import csv
import importlib
import re
import sys
import unittest
from collections import Counter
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


class TestBuilders(unittest.TestCase):
    def test_every_big_country_can_build(self):
        """Both Chinas had three fifths of the builders their growth asks for until the balance pass. The poorest method, iron
        frames, makes about 2 of construction a level."""
        people, asked = Counter(), Counter()
        for path in (MOD / "data" / "economy").glob("*.csv"):
            for r in rows(path):
                people[r["owner"]] += float(r["population"]) / 1000
                asked[r["owner"]] += float(r["population"]) / 1000 * 1.2 * float(r["gdp"]) / 1000
        levels = Counter()
        for path in (COMMON / "history" / "buildings").glob("*.txt"):
            tag = ""
            for part in re.split(r"(?=region_state:\w+ = \{|create_building = \{)", text(path)):
                if found := re.match(r"region_state:(\w+)", part):
                    tag = found[1]
                elif re.match(r'create_building = \{\s*building = "building_construction_sector"', part):
                    levels[tag] += sum(int(n) for n in re.findall(r"levels = (\d+)", part))
        for tag in ("CHI", "PCN", "HND", "IDN"):
            self.assertGreater(people[tag], 30, tag)
            self.assertGreater(levels[tag], 0.36 * asked[tag], tag)

    def test_the_ai_goes_by_what_a_method_earns(self):
        """China's AI moved to steel frames, which could not pay their workers. The companion had a file of its own for this
        until the main mod's PR 3129."""
        name = Path("production_method_groups") / "13_construction.txt"
        group = text(MOD.parent.parent / "common" / name).split("pmg_base_building_construction_sector = {")[1].split("\n}")[0]
        self.assertNotIn("ai_selection", group)
        self.assertFalse((COMMON / name).exists())


class TestAmericanWorkforce(unittest.TestCase):
    def test_it_fades_before_jobs_outrun_people(self):
        """Over twenty years, America had run out of workers by 1954 in two test games."""
        effect = text(COMMON / "scripted_effects" / "te_late_start_land.txt")
        self.assertIn("name = te_late_start_home_and_college months = 96 is_decaying = yes", effect)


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


class TestSmallPlaces(unittest.TestCase):
    """The engine shares a region's farmland by province, so a tiny part of a rich region has room for a crowd: the Bonin Islands'
    1,000 people became 124,000 by 1956 in the long game F."""

    # Fewer than 85,000 people and room for more than twice as many, but nobody came in game F, or people really did
    LEFT_OUT = {("EOT", "HEDJAZ"), ("RUS", "KUOPIO"), ("GBR", "LIBYAN_DESERT"), ("FRA", "LIBYAN_DESERT"), ("QTR", "ABU_DHABI")}
    LEFT_OUT |= {("EGY", "EGYPTIAN_DESERT"), ("USA", "EAST_MICRONESIA"), ("TIB", "NGARI")}

    def setUp(self):
        body = text(COMMON / "scripted_effects" / "te_late_start_land.txt").split("te_late_start_few_newcomers_places = {")[1]
        found = re.findall(r"s:STATE_(\w+)\.region_state:(\w+) \?= \{ add_modifier = te_late_start_few_newcomers \}", body)
        self.listed = [(tag, state) for state, tag in found]

    def test_places_exist_and_are_small(self):
        held = set()
        for path in (COMMON / "history" / "states").glob("*.txt"):
            for region in re.split(r"(?=s:STATE_\w+ = \{)", text(path))[1:]:
                state = re.match(r"s:STATE_(\w+)", region)[1]
                held |= {(tag, state) for tag in re.findall(r"country = c:(\w+)", region)}
        people = {}
        for path in (MOD / "data" / "economy").glob("*.csv"):
            for r in rows(path):
                shares = dict(s.split("=") for s in r["state_pops"].split(";") if s)
                for state in r["states"].split(";"):
                    people[r["owner"], state] = float(shares.get(state, r["population"]))
        self.assertEqual(36, len(set(self.listed)))
        self.assertEqual([], [place for place in self.listed if place not in held])
        # Not in the table by state: the Maldives and Paraguay's Chaco
        self.assertEqual([], [place for place in self.listed if people.get(place, 0) >= 85])

    def test_no_japanese_live_on_the_bonins(self):
        """The game makes a cultural minority movement where a fifth of a homeland state is of that people, and joins all
        of that people in the country to it. In game M four fifths of the Bonins' 1,000 people were Japanese, so America's
        300,000 Japanese had a movement, and these islands to secede with. Really none could live there until 1968."""
        kanto = text(COMMON / "history" / "pops" / "te_late_start_east_asia.txt").split("s:STATE_KANTO = {")[1]
        bonins = kanto.split("region_state:USA = {")[1].split("region_state:")[0]
        self.assertEqual(["cm_american"], re.findall(r"culture = (\w+)", bonins))

    def test_no_small_part_with_room_is_forgotten(self):
        sys.path.insert(0, str(MOD / "tools"))
        try:
            economy = importlib.import_module("build_economy")
        except ImportError as error:  # SciPy, which CI does not have
            self.skipTest(str(error))
        finally:
            sys.path.pop(0)
        farmland = text(COMMON / "scripted_effects" / "te_late_start_farmland.txt")
        added = dict(re.findall(r"s:STATE_(\w+) = \{ add_arable_land = (\d+)", farmland))
        roomy = set()
        for territory in economy.territories():
            for state, people in territory.people.items():
                land = economy.regions()[state]["arable"] + int(added.get(state, 0))
                land *= territory.share[state] * territory.growth
                if people < 85_000 and land * economy.plot(state) / 0.3 > 2 * people:
                    roomy.add((territory.owner, state))
        self.assertEqual(set(), roomy - set(self.listed) - self.LEFT_OUT)

    def test_migration_stops(self):
        modifier = text(COMMON / "static_modifiers" / "te_late_start_land_modifiers.txt").split("te_late_start_few_newcomers = {")[1]
        quota = float(re.search(r"state_migration_quota_mult = (\S+)", modifier.split("}")[0])[1])
        # The main mod's inheritance lines raise it for good, by at most their full figures, and the sum has to stay at -1 or under
        raised = re.findall(r"^(inh_\w+) = \{[^}]*?state_migration_quota_mult = (0\.\d+)",
                            text(MOD.parent.parent / "common" / "static_modifiers" / "te_inheritance_modifiers.txt"), re.M)
        lines = {name: float(more) for name, more in raised}
        self.assertIn("inh_land_hunger", lines)
        succession = max(more for name, more in lines.items() if name.endswith("_rural"))
        self.assertLessEqual(quota + lines["inh_land_hunger"] + succession, -1)
        self.assertIn("te_late_start_few_newcomers_places = yes", text(MOD / "events" / "te_late_start_land_events.txt"))


if __name__ == "__main__":
    unittest.main()
