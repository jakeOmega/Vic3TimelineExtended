"""The 1946 start's companies: the table holds together, and each gets buildings it may own. No game install needed."""

import csv
import json
import re
import shutil
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import conftest  # noqa: F401  (stands in for the game's paths)
from load_order_audit import load_state
from test_late_start_1946 import MOD, REPO, load_tool


class CompaniesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool("build_companies")
        cls.before = cls.tool.without_companies(cls.tool.written())
        cls.after = cls.tool.hand_over(cls.before)
        cls.game = load_state(str(REPO))

    def test_table_and_files_have_no_problems(self):
        self.assertEqual([], self.tool.problems())
        self.assertEqual([], self.tool.file_problems())

    def test_every_building_keeps_its_levels(self):
        def levels(files):
            return [(p.tag, p.state, p.building, p.left) for path in self.before for p in self.tool.places_in(files[path])]
        self.assertEqual(levels(self.before), levels(self.tool.without_companies({p: self.after[p] for p in self.before})))

    def test_nothing_but_owners_changes(self):
        def rest(text):
            return self.tool.BLOCK.sub(r"\1\4", text)
        for path, text in self.before.items():
            self.assertEqual(rest(text), rest(self.after[path]), path.name)

    def test_a_company_owns_enough_to_stay_open(self):
        has = self.tool.owned({p: self.after[p] for p in self.before})
        self.assertGreater(len(has), 50)
        self.assertEqual({}, {c: n for c, n in has.items() if n < self.tool.LEAST})
        founded = set(re.findall(r"add_company = company_type:company_(\w+)", self.after[self.tool.COUNTRIES]))
        self.assertEqual({name for _, name in has}, founded)

    def test_the_state_keeps_its_railways_ports_and_offices(self):
        for path in self.before:
            for m in self.tool.BLOCK.finditer(self.after[path]):
                if m[2] in self.tool.PUBLIC:
                    self.assertNotIn("company = ", m[3])

    def test_oil_companies_own_wells_abroad_unless_that_is_switched_off(self):
        def abroad(tool):
            files = tool.hand_over(self.before)
            found, land = set(), ""
            for path in self.before:
                for m in re.finditer(r'region_state:(\w+) = |company = \{ type = \w+ country = "c:(\w+)"', files[path]):
                    land = m[1] or land
                    if m[2] and m[2] != land:
                        found.add((m[2], land))
            return found, files[tool.CHECKS]
        found, checks = abroad(self.tool)
        self.assertLessEqual({("GBR", "PER"), ("GBR", "IRQ"), ("USA", "VNZ"), ("NET", "VNZ")}, found)
        self.assertIn("c:PER ?= { any_scope_building = { is_building_type = building_oil_rig levels_owned_by_country = { target = c:GBR", checks)
        self.assertIn("late_start_companies_abroad", checks)
        self.assertIn("company at home", checks)
        tool = load_tool("build_companies")
        tool.ABROAD = False
        found, checks = abroad(tool)
        self.assertEqual(set(), {pair for pair in found if tool.foreign(*pair)})
        self.assertNotIn("late_start_companies_abroad", checks)

    def test_a_second_run_is_refused(self):
        """It would give the companies a share of what is left."""
        with self.assertRaisesRegex(ValueError, "run build_economy.py first"):
            self.tool.hand_over({p: self.after[p] for p in self.before})

    def test_written_files_balance(self):
        for path in (self.tool.COUNTRIES, self.tool.CHECKS):
            self.assertEqual(self.after[path].count("{"), self.after[path].count("}"), path.name)

    def test_slots_are_the_game_s(self):
        """The technologies and laws of 1946 that let a country hold more companies."""
        found = {}
        for kind in ("Technologies", "Laws"):
            for name, entry in self.game.get_data(kind).items():
                if n := re.search(r'"country_max_companies_add": \["=", "(\d+)"', json.dumps(entry)):
                    found[name] = int(n[1])
        self.assertEqual(self.tool.SLOTS, {name: n for name, n in found.items() if name in self.tool.SLOTS})
        nations = load_tool("build_nations")
        for group in nations.GROUPS:
            for row in nations.read_rows("nations", group):
                held = nations.nation_techs(row) | set(nations.nation_laws(row).values())
                self.assertEqual(set(), held & set(found) - set(self.tool.SLOTS), row["tag"])

    def test_rosters_are_the_game_s(self):
        types = self.game.get_data("Company Types")
        for c in self.tool.picks():
            text = json.dumps(types[f"company_{c.type}"])
            for _, building, _ in c.holdings:
                self.assertIn(f'"building_{building}"', text, c.type)

    def test_new_names_replace_real_ones(self):
        known = json.loads((REPO / "vanilla_parsed" / "localization_english.json").read_text(encoding="utf-8"))
        ours = "".join(p.read_text(encoding="utf-8-sig") for p in (REPO / "localization" / "english").glob("*compan*.yml"))
        for name in re.findall(r"^ (company_\w+): ", self.after[self.tool.NAMES], re.M):
            self.assertTrue(name in known or f" {name}:" in ours, name)


class ProblemsTest(unittest.TestCase):
    """Each mistake the table can hold is reported."""

    def setUp(self):
        self.tool = load_tool("build_companies")
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        self.tool.DATA = folder
        shutil.copytree(MOD / "data" / "sources", folder / "sources")
        self.rows = self.tool.build_map.read_table(MOD / "data" / "companies.csv")

    def problems(self, company: str, **values: str) -> str:
        next(r for r in self.rows if r["type"] == company).update(values)
        with (self.tool.DATA / "companies.csv").open("w", encoding="utf-8", newline="") as f:
            out = csv.DictWriter(f, self.rows[0])
            out.writeheader()
            out.writerows(self.rows)
        return "\n".join(self.tool.problems())

    def test_table_as_it_is(self):
        self.assertEqual("", self.problems("us_steel"))

    def test_mistakes(self):
        for values, text in (
                ({"headquarters": "BAVARIA"}, "USA does not hold BAVARIA"),
                ({"holdings": "textile_mill=10"}, "can't own textile_mill"),
                ({"holdings": "QQQ:steel_mill=10"}, "QQQ owns no land"),
                ({"holdings": "steel_mill=101"}, "101% of USA's steel_mill"),
                ({"size": "0", "strategy": "0"}, "under 50"),
                ({"founded": "1961.1.1"}, "founded 1961"),
                ({"sources": "nowhere"}, "unknown source nowhere"),
                ({"type": "general_motors"}, "general_motors is not a company type")):
            with self.subTest(values):
                self.setUp()
                self.assertIn(text, self.problems("us_steel", **values))

    def test_too_many(self):
        for r in self.rows:
            if r["type"] in ("united_fruit", "pfizer"):
                r["status"] = "pick"
        self.assertIn("USA has 8 companies and room for 7", self.problems("us_steel"))


class ShareOutTest(unittest.TestCase):
    """Who gets what, on made-up buildings."""

    def share(self, **levels: int) -> Counter:
        tool = load_tool("build_companies")
        places = [tool.Place("SWE", state, building, "", n) for name, n in levels.items() for state, _, building in [name.partition("__")]]
        return {name: dict(Counter({p.state: n for p in places for c, n in p.sold if c.type == name}))
                for name in tool.share_out(places)}

    def test_home_first(self):
        self.assertEqual({"lkab": {"NORRLAND": 20, "SVEALAND": 12}}, self.share(NORRLAND__iron_mine=20, SVEALAND__iron_mine=20))

    def test_a_small_trade_goes_to_its_largest_firm(self):
        self.assertEqual({"lkab": {"SVEALAND": 5}}, self.share(SVEALAND__iron_mine=5))

    def test_too_little_for_a_company(self):
        self.assertEqual({}, self.share(NORRLAND__iron_mine=4))


class HomeFirstTest(unittest.TestCase):
    """A company founded after January 1, 1946 is kept for its home until the year it was founded (te_company_home_first)."""

    @classmethod
    def setUpClass(cls):
        text = (REPO / "common/company_types/extra_companies_flavored.txt").read_text(encoding="utf-8-sig")
        cls.companies = {}
        for head, name, body in re.findall(r"((?:^#[^\n]*\n)+)^company_(\w+) = \{\n(.*?)^\}", text, re.M | re.S):
            years = [] if "Oblique ref" in head else re.findall(r"\((\d{4})[),;]", head)  # a novel's year isn't a founding
            rule = re.search(r"^\tattainable = \{\n\t\tte_company_home_first = \{ HOME = (\w+) UNTIL = (\d{4})\.1\.1 \}", body, re.M)
            seat = re.search(r"preferred_headquarters = \{(.*?)\}", body, re.S)
            cls.companies[name] = (int(years[0]) if years else None, rule and rule.groups(), re.sub("#.*", "", seat[1]).split() if seat else [])
        cls.text = text

    def test_every_real_company_of_the_future_has_it(self):
        ruled = {name for name, (_, rule, _) in self.companies.items() if rule}
        self.assertEqual(len(ruled), self.text.count("te_company_home_first"))
        # Sony is of May 1946. BHP's comment gives the merger of 2001, but the firm is of 1885 and starts in Australia.
        self.assertEqual({name for name, (year, _, _) in self.companies.items() if year and year > 1946} - {"bhp_group"}, ruled)

    def test_until_the_year_in_its_comment(self):
        for name, (year, rule, _) in self.companies.items():
            if rule:
                with self.subTest(name):
                    self.assertEqual(1967 if name == "hyundai" else year, int(rule[1]))

    def test_home_is_its_seat_and_somebody_governs_it_in_1946(self):
        states = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/states").glob("*.txt"))
        for name, (_, rule, seat) in self.companies.items():
            if rule:
                with self.subTest(name):
                    self.assertIn(rule[0], seat)
                    region = re.search(rf"^\ts:{rule[0]} = \{{(.*?)^\t\}}", states, re.M | re.S)[1]
                    parts = region.split("create_state")[1:]
                    self.assertTrue([p for p in parts if "state_type = unincorporated" not in p])

    def test_no_stranger_starts_with_one(self):
        picks = {r["type"] for r in csv.DictReader((MOD / "data/companies.csv").open(encoding="utf-8")) if r["status"] == "pick"}
        self.assertEqual(set(), picks & {name for name, (_, rule, _) in self.companies.items() if rule})

    def test_only_this_start_turns_it_on(self):
        path = "common/scripted_triggers/te_start_date_triggers.txt"
        for root, answer in ((REPO, "no"), (REPO / "companions/modern_start_2026", "no"), (MOD, "yes")):
            self.assertRegex((root / path).read_text(encoding="utf-8-sig"), rf"te_start_keeps_companies_home = \{{\s+always = {answer}\s+\}}")


class GermanFirmsTest(unittest.TestCase):
    """Volkswagen and Bayer are founded again if West Germany loses them as it annexes the British zone."""

    def setUp(self):
        folder = MOD / "common/scripted_effects"
        self.germany = (folder / "te_ls_germany.txt").read_text(encoding="utf-8-sig")
        self.joins = (folder / "te_late_start_settlements.txt").read_text(encoding="utf-8-sig") \
            .split("te_late_start_join_western_zones = {")[1].split("\n}")[0]
        self.calls = re.findall(r"te_ls_found_again = \{ FIRM = (\w+) STATE = (\w+) PLANT = (\w+) FOUNDED = ([\d.]+) \}", self.germany)

    def test_it_happens_around_the_annexation_and_before_the_french_zone(self):
        order = [self.joins.index(s) for s in ("te_ls_british_zone_firms_before", "annex = c:GUK",
                                               "te_ls_british_zone_firms_after", "annex = c:GFR")]
        self.assertEqual(sorted(order), order)

    def test_they_are_the_british_zones_own_firms(self):
        start = (MOD / "common/history/countries/zz_te_late_start_companies.txt").read_text(encoding="utf-8-sig")
        zone = start.split("c:GUK ?= {")[1].split("\n\t}")[0]
        rows = re.findall(r"company:company_(\w+) = \{\s+set_company_establishment_date = ([\d.]+)\s+set_company_state_region = s:(\w+)", zone)
        known = {(firm, state, date) for firm, date, state in rows}
        self.assertEqual({"volkswagen", "bayer"}, {firm for firm, *_ in self.calls})
        for firm, state, plant, date in self.calls:
            self.assertIn((firm, state, date), known)
            self.assertIn(f"set_variable = te_ls_had_{firm} }}", self.germany)

    def test_they_get_a_plant_they_may_own_and_enough_levels(self):
        types = load_tool("build_companies")
        self.assertIn(f"levels = {types.LEAST} }}", self.germany.split("te_ls_found_again = {\n")[1])
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (REPO / "common/company_types").glob("*.txt"))
        vanilla = json.dumps(json.loads((REPO / "vanilla_parsed/common/company_types.json").read_text(encoding="utf-8")))
        for firm, _, plant, _ in self.calls:
            self.assertTrue(re.search(rf"company_{firm} = \{{.*?{plant}", text, re.S) or plant in vanilla.split(f'"company_{firm}"')[1][:6000])


if __name__ == "__main__":
    unittest.main()
