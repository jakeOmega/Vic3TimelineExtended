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


if __name__ == "__main__":
    unittest.main()
