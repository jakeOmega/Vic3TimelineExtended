"""The 1946 start's map and nation tables hold together and its game files are up to date. No game install needed."""

import csv
import importlib.util
import json
import re
import shutil
import sys
import tempfile
import unittest
import unittest.mock
from collections import Counter, defaultdict
from pathlib import Path
from unittest import mock

import conftest  # noqa: F401  (stands in for the game's paths)
from load_order_audit import load_state
from paradox_file_parser import ParadoxFileParser
from scripts.generators import culture_merges_config as cfg

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"

# What tools/build_economy.py writes. It needs SciPy, which CI does not have, so EconomyTest reads its files instead.
ECONOMY = ("pops", "population", "buildings", "production_methods")
# Written by hand, unlike everything else in the history and localization folders
BY_HAND = (
    "common/history/extra_history.txt",
    "common/history/diplomacy/te_late_start_relations.txt",
    "common/history/treaties/te_late_start_treaties.txt",
    "common/history/power_blocs/te_late_start_power_blocs.txt",
    "common/character_templates/zz_te_late_start_executives.txt",
    "localization/english/te_late_start_l_english.yml",
)
# The folders of vanilla's common/history in 1.15.3
VANILLA_HISTORY = (
    "ai buildings characters conscription countries cultures diplomacy diplomatic_plays global government_setup "
    "governments lobbies military_deployments military_formations political_movements pops population power_blocs "
    "production_methods states trade treaties"
).split()


def load_tool(name: str = "build_map"):
    spec = importlib.util.spec_from_file_location(f"late_start_{name}", MOD / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module      # dataclasses look their module up
    spec.loader.exec_module(module)
    return module


class MapTablesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = load_tool()

    def test_tables_have_no_problems(self):
        self.assertEqual([], self.build.problems())

    def test_every_province_has_one_owner(self):
        owners = self.build.ownership()
        for state, entry in self.build.load_vanilla().items():
            # Vanilla lists three of Alaska's provinces twice
            want = sorted({p for part in entry["parts"] for p in part["provinces"]})
            have = sorted(p for provinces in owners[state].values() for p in provinces)
            self.assertEqual(want, have, state)

    def test_game_files_are_current(self):
        outputs = self.build.outputs() | load_tool("build_nations").outputs() | load_tool("build_people").outputs()
        outputs |= load_tool("build_services").outputs() | load_tool("build_ages").outputs()
        for path, text in outputs.items():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), f"{path.name}: run its tool in tools/")
        written = set(outputs) | {MOD / name for name in BY_HAND}
        written |= {path for folder in ECONOMY for path in (MOD / "common" / "history" / folder).iterdir()}
        written |= set(load_tool("build_companies").FILES)      # test_late_start_companies.py says whether they are current
        for folder in ("common/history", "common/country_definitions", "common/character_templates", "localization"):
            for path in (MOD / folder).rglob("*.*"):
                self.assertIn(path, written, "nothing writes this file")

    def test_history_written_by_hand_names_countries_on_the_map(self):
        on_map = {tag.rstrip("*") for owners in self.build.ownership().values() for tag in owners}
        for name in BY_HAND[:-1]:
            text = re.sub(r"#.*", "", (MOD / name).read_text(encoding="utf-8-sig"))
            self.assertEqual(set(), set(re.findall(r"c:([A-Z]{3})\b", text)) - on_map, name)
            self.assertEqual(text.count("{"), text.count("}"), name)

    def test_vanilla_history_is_dropped_where_ours_replaces_it(self):
        metadata = json.loads((MOD / ".metadata" / "metadata.json").read_text(encoding="utf-8"))
        dropped = set(metadata["game_custom_data"]["replace_paths"])
        ours = {f"common/history/{path.name}" for path in (MOD / "common" / "history").iterdir() if path.is_dir()}
        self.assertEqual(set(), ours - dropped)
        vanilla = {f"common/history/{name}" for name in VANILLA_HISTORY}
        # These two set up any new game: every culture's fervor, and what conscripts fight with
        self.assertEqual({"common/history/cultures", "common/history/conscription"}, vanilla - dropped)


class ProblemsTest(unittest.TestCase):
    """Each mistake a region's table can hold is reported."""

    def setUp(self):
        self.build = load_tool()
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        shutil.copytree(MOD / "data", folder / "data")
        self.build.DATA = folder / "data"

    def edit(self, table: str, key: str, **values: str) -> list[str]:
        path = self.build.DATA / f"{table}.csv"
        rows = self.build.read_table(path)
        next(r for r in rows if key in r.values()).update(values)
        with path.open("w", encoding="utf-8", newline="") as f:
            out = csv.DictWriter(f, rows[0])
            out.writeheader()
            out.writerows(rows)
        return self.build.problems()

    def assert_reported(self, found: list[str], text: str):
        self.assertTrue(any(text in line for line in found), found)

    def test_unknown_owner(self):
        self.assert_reported(self.edit("states/central_america", "JAMAICA", owner="QQQ"), "QQQ owns land and is not a country")

    def test_claim_by_a_country_not_on_the_map(self):
        found = self.edit("states/central_america", "JAMAICA", claims="PRU", note="x")
        self.assert_reported(found, "claimed by PRU, which is not on the map")

    def test_claim_by_the_only_owner(self):
        found = self.edit("states/central_america", "JAMAICA", claims="GBR", note="x")
        self.assert_reported(found, "claimed by its only owner")

    def test_claim_without_a_reason(self):
        self.assert_reported(self.edit("states/central_america", "JAMAICA", claims="CUB", note=""), "no note saying why")

    def test_unknown_source(self):
        self.assert_reported(self.edit("states/central_america", "JAMAICA", sources="nope"), "cites ['nope']")

    def test_split_that_matches_nothing(self):
        self.assert_reported(self.edit("states/central_america", "JAMAICA", splits="lat>80>CUB"), "matches no province")

    def test_subject_type_the_country_type_cannot_have(self):
        self.assert_reported(self.edit("subjects/americas", "CAN", country_type="recognized"), "can't be a dominion")

    def test_pending_change_with_mistakes(self):
        path = self.build.DATA / "pending_changes" / "americas.csv"
        header = path.read_text(encoding="utf-8").splitlines()[0]
        path.write_text(f"{header}\nx,X,soon,NOWHERE,GBR,GUA,,,,,\n", encoding="utf-8")
        found = self.build.problems()
        for text in ("x: no state region NOWHERE", "x: stage is 'soon'", "x doesn't say what was under way"):
            self.assert_reported(found, text)

    def test_missing_state(self):
        self.assert_reported(self.edit("states/central_america", "JAMAICA", state="CUB"), "JAMAICA is missing")


class ServicesTest(unittest.TestCase):
    """Public services, debts and gold: data/services.csv and what tools/build_services.py makes of it."""

    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool("build_services")

    def broken(self, tag: str, **values: str) -> str:
        """What the tool reports with one row changed."""
        rows = {t: dict(row) for t, row in self.tool.rows().items()}
        rows[tag].update(values)
        with mock.patch.object(self.tool, "rows", lambda: rows):
            return "\n".join(self.tool.problems())

    def test_table_has_no_problems(self):
        self.assertEqual([], self.tool.problems())

    def test_mistakes_are_reported(self):
        self.assertIn("USA: health '6' should be from 1 to 5", self.broken("USA", health="6"))
        self.assertIn("USA has no law that brings propaganda", self.broken("USA", propaganda="1"))
        self.assertIn("treasury '-95'", self.broken("GBR", treasury="-95"))
        self.assertIn("cites ['nope']", self.broken("GBR", sources="nope"))

    def test_every_service_a_country_has_starts_within_its_laws_and_technologies(self):
        for tag in self.tool.nations():
            self.assertEqual(set(self.tool.held(tag)), set(self.tool.levels(tag)), f"{tag} has a service with no column")
            for institution, level in self.tool.levels(tag).items():
                self.assertTrue(1 <= level <= self.tool.most(tag, institution), (tag, institution, level))

    def test_schools_follow_literacy(self):
        schools = {tag: self.tool.levels(tag)["institution_schools"] for tag in ("USA", "GBR", "MEX", "HND", "ETH")}
        self.assertEqual({"USA": 6, "GBR": 6, "MEX": 2, "HND": 1, "ETH": 1}, schools)

    def test_offices_needed_make_a_fifth_more_than_is_used(self):
        for tag in ("USA", "RUS", "JAP", "BEL"):
            b = self.tool.bureaucracy(tag, 100, 50)
            have = self.tool.modifiers(tag)
            made = (100 + have["country_bureaucracy_add"] + 50 * b.needed) * (1 + have["country_bureaucracy_mult"])
            used = b.used - b.offices + b.needed
            self.assertAlmostEqual(self.tool.HEADROOM, made / used, delta=0.02, msg=tag)

    def test_offices_carry_the_services(self):
        for tag in ("USA", "RUS", "GBR", "FRA", "CHI", "PCN", "JAP", "HND", "ITA", "ROM", "PHI", "PER"):
            b = self.tool.bureaucracy(tag)
            self.assertTrue(1.1 < b.made / b.used < 1.5, (tag, b.made / b.used))

    def test_only_britain_starts_past_the_debt_that_stops_construction(self):
        deep = {tag for tag, row in self.tool.rows().items() if row["treasury"] and int(row["treasury"]) <= -40}
        self.assertEqual({"GBR"}, deep)

    def test_reads_a_game_log(self):
        line = "x TE_LATE_START budget January 1, 1946 | GBR gold=0 gold_limit=9 debt=70 credit=100 income=5 expenses=6 made=3 used=2"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "debug.log"
            path.write_text(line, encoding="utf-8")
            date, figures = self.tool.read_logs([str(path)])["GBR"][0]
        self.assertEqual("January 1, 1946", date)
        self.assertEqual((70, 100, 2), (figures["debt"], figures["credit"], figures["used"]))
        effects = (MOD / "common/scripted_effects/te_late_start_effects.txt").read_text(encoding="utf-8-sig")
        for field in figures:
            self.assertIn(f"{field}=[THIS.ScriptValue('te_late_start_budget_{field}')", effects)


def blocks(folder: str):
    """(state, owner, text) for every region_state block in a history folder's files."""
    for path in sorted((MOD / "common" / "history" / folder).iterdir()):
        text = path.read_text(encoding="utf-8-sig")
        for part in re.split(r"^\ts:STATE_", text, flags=re.M)[1:]:
            state = part.split()[0]
            for inner in part.split("region_state:")[1:]:
                yield state, inner[:3], inner


class EconomyTest(unittest.TestCase):
    """The people and buildings in the game files fit the map, the tables and the game."""

    @classmethod
    def setUpClass(cls):
        cls.build = load_tool()
        cls.owners = {s: {tag.rstrip("*") for tag in o} for s, o in cls.build.ownership().items()}
        cls.game = load_state(str(REPO))

    def test_every_owned_state_has_people(self):
        for folder in ("pops", "population"):
            have = {(state, owner) for state, owner, _ in blocks(folder)}
            self.assertEqual({(s, o) for s, tags in self.owners.items() for o in tags}, have, folder)

    def test_people_add_up_to_the_tables(self):
        want, have = Counter(), Counter()
        for path in (MOD / "data" / "economy").glob("*.csv"):
            for row in self.build.read_table(path):
                want[row["owner"]] += float(row["population"]) * 1000
        for _, owner, text in blocks("pops"):
            have[owner] += sum(int(n) for n in re.findall(r" size = (\d+)", text))
        for owner, people in want.items():
            self.assertAlmostEqual(1, have[owner] / people, delta=0.01, msg=owner)

    def test_pops_have_real_cultures_and_religions(self):
        text = "".join(t for _, _, t in blocks("pops"))
        self.assertEqual(set(), set(re.findall(r"culture = (\w+)", text)) - set(self.game.get_data("Cultures")))
        self.assertEqual(set(), set(re.findall(r"religion = (\w+)", text)) - set(self.game.get_data("Religions")))

    def test_buildings_are_real_and_run_with_their_own_methods(self):
        def names(entry, key):
            entry = entry[1] if isinstance(entry, (list, tuple)) else entry
            return entry.get(key, ["=", []])[1]
        buildings, groups = self.game.get_data("Buildings"), self.game.get_data("PM Groups")
        for state, owner, text in blocks("buildings"):
            self.assertIn(owner, self.owners.get(state, ()), f"{owner} does not hold {state}")
            for part in text.split("create_building")[1:]:
                kind = re.search(r'building = "(building_\w+)"', part)[1]
                self.assertIn(kind, buildings)
                used = re.search(r"activate_production_methods = { (.*?) }", part)[1].replace('"', "").split()
                sets = [set(names(groups[g], "production_methods")) for g in names(buildings[kind], "production_method_groups")]
                self.assertEqual(set(), set(used) - set().union(*sets), f"{kind} in {state}")
                self.assertTrue(all(len(s & set(used)) <= 1 for s in sets), f"{kind} in {state}: two methods of one group")

    def test_split_states_stay_within_the_land_and_deposits_the_game_gives_them(self):
        text = "".join(p.read_text(encoding="utf-8-sig") for p in sorted((REPO / "map_data" / "state_regions").glob("*.txt")))
        held = self.build.ownership()
        for region in re.split(r"^STATE_", text, flags=re.M)[1:]:
            state = region.split()[0]
            if len(self.owners.get(state, ())) < 2:
                continue
            listed = {key: set(re.findall(r"\bx[0-9A-F]{6}\b", (re.search(rf"\b{key} = {{(.*?)}}", region, re.S) or ["", ""])[1]))
                      for key in ("provinces", "prime_land", "impassable")}

            def weight(provinces):
                return sum(5 if p in listed["prime_land"] else 1 for p in provinces if p not in listed["impassable"])
            caps = Counter()
            for kind, n in re.findall(r"(building_\w+) = (\d+)", region) + re.findall(
                    r'type = "(building_\w+)"[^}]*?discovered_amount = (\d+)', region):
                caps[kind] += int(n)
            for owner_state, owner, made in blocks("buildings"):
                if owner_state != state:
                    continue
                share = weight(p for tag, ps in held[state].items() if tag.rstrip("*") == owner for p in ps) / weight(listed["provinces"])
                for part in made.split("create_building")[1:]:
                    kind = re.search(r'building = "(building_\w+)"', part)[1]
                    if kind in caps:
                        levels = sum(int(n) for n in re.findall(r"levels = (\d+)", part))
                        self.assertLessEqual(levels, round(caps[kind] * share), f"{kind} of {owner} in {state}")

    def test_owners_of_buildings_hold_the_state_they_sit_in(self):
        for _, _, text in blocks("buildings"):
            for tag, state in re.findall(r'country = "c:(\w+)" levels = \d+ region = "STATE_(\w+)"', text):
                self.assertIn(tag, self.owners[state])

    def test_factories_run_on_methods_of_1946(self):
        """The first four test games had steel, mines and power on methods of the 1950s, which mostly fed each other."""
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common" / "history" / "buildings").glob("*.txt"))
        for late in ("pm_oil-fired_plant", "pm_electric_arc_process", "pm_chromium_substitution", "pm_continuous_casting",
                     "pm_high_pressure_hydraulic_pump", "pm_catalytic_cracking"):
            self.assertNotIn(late, text)

    def test_methods_that_need_electricity_come_back(self):
        """The game turns them off as a campaign opens, so te_late_start_power_on names each one the files use."""
        power = (MOD / "common" / "scripted_effects" / "te_late_start_power.txt").read_text(encoding="utf-8-sig")
        methods = self.game.get_data("PMs")
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common" / "history" / "buildings").glob("*.txt"))
        used = set(re.findall(r'"(pm_[\w-]+)"', text))
        electric = {name for name in used if "required_input_goods" in methods.get(name, ("", {}))[1]}
        self.assertIn("pm_electric_sewing_machines", electric)
        self.assertEqual(set(), electric - set(re.findall(r"PM = ([\w-]+)", power)))

    def test_oil_is_where_it_was_in_1946(self):
        levels = Counter()
        for _, owner, text in blocks("buildings"):
            for part in text.split("create_building")[1:]:
                if "building_oil_rig" in part:
                    levels[owner] += sum(int(n) for n in re.findall(r"levels = (\d+)", part))
        rows = {r["tag"]: r for r in self.build.read_table(MOD / "data" / "oil.csv")}
        keys = {r["key"] for r in self.build.read_table(MOD / "data" / "sources" / "oil.csv")}
        self.assertEqual(set(), {k for r in rows.values() for k in self.build.tags(r["sources"])} - keys)
        self.assertEqual(set(), set(levels) - set(rows))
        for tag in ("VNZ", "PER", "ARA", "MEX"):
            self.assertGreater(levels[tag], 0, tag)
        self.assertGreater(levels["USA"], sum(levels.values()) / 2)

    def test_every_big_country_has_the_basic_industries(self):
        """Balanced with their overlords, Britain had no builders and Japan neither coal mines nor toolmakers."""
        built = defaultdict(set)
        for _, owner, text in blocks("buildings"):
            built[owner] |= set(re.findall(r'building = "building_(\w+)"', text))
        for tag in ("USA", "RUS", "GBR", "FRA", "CHI", "JAP", "HND", "ITA", "CAN", "AST", "GUK", "GUS"):
            basic = {"construction_sector", "coal_mine", "steel_mill", "tooling_workshop", "textile_mill", "food_industry"}
            self.assertEqual(set(), basic - built[tag], tag)

    def test_every_state_that_uses_electricity_makes_some(self):
        methods = self.game.get_data("PMs")
        for state, owner, text in blocks("buildings"):
            if any("required_input_goods" in methods.get(name, ("", {}))[1] for name in re.findall(r'"(pm_[\w-]+)"', text)):
                self.assertIn("building_power_plant", text, f"{owner} in {state}")


class WarDamageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool("build_war_damage")

    def with_row(self, row: str) -> str:
        with tempfile.TemporaryDirectory() as folder:
            table = Path(folder) / "war_damage.csv"
            table.write_text(self.tool.TABLE.read_text(encoding="utf-8") + row + "\n", encoding="utf-8")
            with unittest.mock.patch.object(self.tool, "TABLE", table):
                return "\n".join(self.tool.problems())

    def test_the_table_has_no_problems_and_its_game_file_is_current(self):
        self.assertEqual([], self.tool.problems())
        for path, text in self.tool.outputs().items():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), f"{path.name}: run build_war_damage.py")

    def test_mistakes_are_reported(self):
        self.assertIn("no such state region", self.with_row("ATLANTIS,20,,Figures from memory"))
        self.assertIn("RUHR is repeated", self.with_row("RUHR,20,,Figures from memory"))
        self.assertIn("points is '0.2'", self.with_row("IOWA,0.2,,Figures from memory"))
        self.assertIn("nowhere is not in sources", self.with_row("IOWA,20,nowhere,Burned"))
        self.assertIn("doesn't say it is from memory", self.with_row("IOWA,20,,Burned"))

    def test_what_a_devastated_state_loses_is_vanillas(self):
        block = load_state(str(REPO)).get_data("Modifiers")["state_region_devastation"][1]
        self.assertEqual(-self.tool.INFRASTRUCTURE, float(block["state_infrastructure_mult"][1]))
        self.assertEqual(-self.tool.THROUGHPUT, float(block["building_throughput_add"][1]))
        self.assertEqual(self.tool.FASTER, float(block["state_devastation_decay_mult"][1]))

    def test_heavy_damage_fades_within_three_years(self):
        self.assertAlmostEqual(0, self.tool.days_until(42, 42))
        self.assertLess(self.tool.days_until(0, 100), 3.3 * 365)
        self.assertGreater(self.tool.days_until(0, 42), 365)

    def test_the_start_sets_it_and_the_bombs_aftermath(self):
        history = (MOD / "common" / "history" / "extra_history.txt").read_text(encoding="utf-8-sig")
        effects = (MOD / "common" / "scripted_effects" / "te_late_start_effects.txt").read_text(encoding="utf-8-sig")
        for name in ("te_late_start_war_damage", "te_late_start_atomic_aftermath"):
            self.assertIn(f"\t{name} = yes", history)
        self.assertLessEqual({"CHUGOKU", "KYUSHU"}, set(self.tool.devastation()))
        # The self-checks compare with the table's figure for the Ruhr
        self.assertEqual(0.42, self.tool.devastation()["RUHR"])
        self.assertIn("from 42 points", effects)


class AgesTest(unittest.TestCase):
    """The people of each age and sex (tools/build_ages.py), and the main mod's census reading them."""

    @classmethod
    def setUpClass(cls):
        cls.build = load_tool("build_ages")
        cls.text = cls.build.OUT.read_text(encoding="utf-8-sig")

    def test_tables_have_no_problems(self):
        self.assertEqual([], self.build.problems())

    def test_the_main_mod_has_the_file_this_one_replaces(self):
        self.assertTrue((REPO / self.build.OUT.relative_to(MOD)).exists())

    def test_the_soviet_union_is_the_one_counted_after_the_war(self):
        """Russia's statistics office, after Andreev, Darsky and Kharkova: 74.4 million men and 96.2 million women at the
        start of 1946, 28.5 and 28.7 million of them under 16; 10.2 million more women than men aged 20 to 39."""
        republics = "RUS UKR BLR MDA LTU LVA EST KAZ UZB TKM TJK KGZ GEO ARM AZE".split()
        women, men = ([sum(self.build.un()[c][sex][i] for c in republics) / 1000 for i in range(4, 100)] for sex in (0, 1))
        self.assertAlmostEqual(sum(men), 74.4, delta=1)
        self.assertAlmostEqual(sum(women), 96.2, delta=1.5)
        self.assertAlmostEqual(sum(men[:16]), 28.5, delta=0.5)
        self.assertAlmostEqual(sum(women[:16]), 28.7, delta=0.5)
        self.assertAlmostEqual(sum(women[20:40]) - sum(men[20:40]), 10.2, delta=0.6)

    def test_going_back_four_years(self):
        """With nobody dying the people of 1950 are four years younger; with a tenth dying a year, that many more."""
        people = [float(100 - a) for a in range(101)]
        born, start = self.build.BORN_SINCE, self.build.back(people, [1.0] * 101)
        self.assertEqual(people[:self.build.OLDEST + 1 + born], start)
        dying = self.build.back(people, [0.9 ** a for a in range(101)])
        self.assertEqual(people[:born], dying[:born])
        self.assertAlmostEqual(people[24] / 0.9 ** 4, dying[born + 20])

    def test_mistakes_in_a_place(self):
        rows = [*self.build.places(), {"owner": "FRA", "states": "WALES", "countries": "XYZ", "note": ""}]
        with unittest.mock.patch.object(self.build, "places", lambda: rows):
            found = self.build.problems()
        self.assertEqual(2, len(found), found)

    def seed(self, state: str, owner: str, year: int):
        """The main mod's own census seed on this file, in a small copy of the engine."""
        from test_demographics_registry import _engine_for, _raw_blocks

        import demographics_model as model

        text = re.sub(r"owner = \{ c:([A-Z]{3}) \?= this \}", lambda m: f"always = {'yes' if m[1] == owner else 'no'}",
                      _raw_blocks([self.build.OUT])["te_demog_start_ring"])
        inputs = model.Inputs(sol=14, literacy=0.8, urban_share=0.4)
        engine = _engine_for(inputs, year, 1_000_000.0, effects={"te_demog_start_ring": text}, place=(f"STATE_{state}", None))
        engine.call("te_demog_seed")
        return engine, inputs, model

    def test_the_census_takes_them(self):
        for state, owner in (("KIEV", "RUS"), ("OHIO", "USA"), ("ICELAND", "DEN"), ("GUAYANA", "NET"), ("ANHALT", "GSV")):
            with self.subTest(state=state, owner=owner):
                engine, inputs, model = self.seed(state, owner, 1946)
                women, men = self.build.shape(self.build.groups()[self.build.countries_of(owner, state)])
                scale = 1_000_000 / self.build.TOTAL
                for age in range(self.build.OLDEST + 1):
                    slot, i = (1946 - age) % 300, age + self.build.BORN_SINCE
                    self.assertAlmostEqual(engine.vars[f"te_dg_f{slot}"], women[i] * scale, delta=0.2)
                    self.assertAlmostEqual(engine.vars[f"te_dg_m{slot}"], men[i] * scale, delta=0.2)
                kept = [k for k in engine.vars if re.fullmatch(r"te_dg_f\d+", k)]
                self.assertEqual(self.build.OLDEST + 1, len(kept), "nobody born in the future or past the oldest age")

    def test_a_state_founded_later_and_one_past_the_table(self):
        engine, inputs, model = self.seed("PUNJAB", "PAK", 1947)
        women, men = self.build.shape(self.build.groups()[self.build.countries_of("HND", "PUNJAB")])
        first = self.build.BORN_SINCE - 1      # the children born in 1946 are its youngest
        ring = model.seed(inputs, 1947, 1_000_000.0, {"f": women[first:], "m": men[first:], "years": 1})
        for age, f, m in ring.by_age()[:self.build.OLDEST + 2]:
            self.assertAlmostEqual(engine.vars[f"te_dg_f{(1947 - age) % 300}"], f, delta=0.5, msg=age)
            self.assertAlmostEqual(engine.vars[f"te_dg_m{(1947 - age) % 300}"], m, delta=0.5, msg=age)
        engine, _, _ = self.seed("PUNJAB", "PAK", 1951)
        self.assertEqual(0, engine.locals["te_dg_given"])


class MergedCulturesTest(unittest.TestCase):
    """The cultures that had become one by 1946 are one everywhere, and the main mod's culture merges are told so."""

    @classmethod
    def setUpClass(cls):
        cls.build = load_tool()
        cls.rows = cls.build.read_table(MOD / "data" / "merged_cultures.csv")

    def test_the_table_takes_every_core_culture_of_its_merges_and_no_other(self):
        for key in {r["merge"] for r in self.rows}:
            merge = cfg.merge_by_key(key)
            core = {c for part in merge.core for c in part.cultures} - {merge.result}
            self.assertEqual(core, {r["culture"] for r in self.rows if r["merge"] == key}, key)
            self.assertEqual({merge.result}, {r["result"] for r in self.rows if r["merge"] == key}, key)

    def test_the_start_marks_each_as_switched(self):
        text = (MOD / "common" / "history" / "extra_history.txt").read_text(encoding="utf-8-sig")
        calls = re.findall(r"te_late_start_merged_culture = { MERGE = (\w+) CULTURE = (\w+) RESULT = (\w+) }", text)
        self.assertEqual([(r["merge"], r["culture"], r["result"]) for r in self.rows], calls)

    def test_nobody_has_an_old_culture(self):
        old = "|".join(r["culture"] for r in self.rows)
        for folder in ("history/pops", "character_templates"):
            for path in (MOD / "common" / folder).iterdir():
                self.assertEqual([], re.findall(rf"culture = (?:cu:)?(?:{old})\b", path.read_text(encoding="utf-8-sig")), path.name)

    def test_a_homeland_is_the_merged_cultures_too(self):
        merged = self.build.merged_cultures()
        for path in (MOD / "common" / "history" / "states").iterdir():
            for state in re.split(r"^\ts:STATE_", path.read_text(encoding="utf-8-sig"), flags=re.M)[1:]:
                homelands = re.findall(r"add_homeland = cu:(\w+)", state)
                self.assertEqual(len(homelands), len(set(homelands)), state.split()[0])
                self.assertLessEqual({merged[c] for c in homelands if c in merged}, set(homelands), state.split()[0])

    def test_a_merged_person_keeps_the_faith_of_the_old_culture(self):
        people = load_tool("build_people")
        self.assertEqual(("cm_german", "catholic"), people.people_of("south_german", ""))
        self.assertEqual(("cm_german", "protestant"), people.people_of("south_german", "protestant"))
        self.assertEqual(("cm_german", ""), people.people_of("north_german", ""))
        self.assertEqual(("afro_american", ""), people.people_of("afro_american", ""))


class PeopleTest(unittest.TestCase):
    """The tables of leaders and forces hold together, and each mistake in a row is reported."""

    TRUMAN = {"tag": "USA", "first": "Harry S.", "last": "Truman", "roles": "ruler;ig_leader", "born": "1884.5.8", "female": "",
              "culture": "dixie", "religion": "", "interest_group": "trade_unions", "ideology": "reformer", "traits": "direct",
              "home": "MISSOURI", "sources": "", "note": ""}
    ARMY = {"tag": "USA", "name": "Army", "kind": "army", "base": "VIRGINIA", "men": "500", "mix": "armor=10;aircraft=20",
            "ships": "", "raised": "OHIO=3;TEXAS", "commander": "", "sources": "", "note": ""}

    @classmethod
    def setUpClass(cls):
        cls.people = load_tool("build_people")

    def test_tables_have_no_problems(self):
        self.assertEqual([], self.people.problems())

    def test_mistakes_in_a_leader(self):
        self.assertEqual([], self.people.leader_problems(self.TRUMAN))
        for column, value, said in (("roles", "king", "no role"), ("born", "1884", "is not a date"), ("culture", "texan", "no culture"),
                                    ("ideology", "democrat", "no ideology"),
                                    ("ideology", "agrarian", "not a person's"), ("traits", "honest", "no trait"),
                                    ("interest_group", "voters", "no interest group"), ("home", "MISSOURA", "no state")):
            found = self.people.leader_problems(self.TRUMAN | {column: value})
            self.assertTrue(any(said in line for line in found), (column, found))

    def test_a_ruler_the_game_would_replace_is_reported(self):
        self.assertEqual([], self.people.ruler_problems([self.TRUMAN]))
        self.assertTrue(self.people.ruler_problems([self.TRUMAN | {"roles": "ruler"}]))
        king = self.TRUMAN | {"tag": "ARA", "roles": "ruler"}
        self.assertEqual([], self.people.ruler_problems([king]))
        self.assertTrue(self.people.ruler_problems([king | {"roles": "ruler;ig_leader"}]))

    def test_the_army_law_limits_a_states_barracks(self):
        self.assertEqual((5, 100), (self.people.barracks_limit("LAO"), self.people.barracks_limit("CHI")))

    def test_mistakes_in_an_army(self):
        self.assertEqual([], self.people.force_problems(self.ARMY))
        for column, value, said in (("base", "ONTARIO", "holds no land"), ("raised", "", "name the states"), ("men", "many", "is not a number"),
                                    ("mix", "cavalry=5", "no kind of unit"), ("kind", "navy", "not army or fleet")):
            found = self.people.force_problems(self.ARMY | {column: value})
            self.assertTrue(any(said in line for line in found), (column, found))

    def test_battalions_are_left_to_bring_their_own_barracks(self):
        for path in (MOD / "common" / "history" / "buildings").glob("*.txt"):
            self.assertNotIn("building_barrack", path.read_text(encoding="utf-8-sig"), path.name)

    def test_an_army_is_shared_out_whole(self):
        units = self.people.battalions(self.ARMY)
        self.assertEqual(100, sum(units.values()))
        self.assertEqual(75, sum(n for (state, _), n in units.items() if state == "OHIO"))
        self.assertEqual(20, sum(n for (_, unit), n in units.items() if "aircraft" in unit))


class SettlementsTest(unittest.TestCase):
    """The events for the settlements left open in 1946 are sent, have their text and call effects that exist."""

    @classmethod
    def setUpClass(cls):
        def read(path):
            return re.sub(r"#.*", "", (MOD / path).read_text(encoding="utf-8-sig"))
        cls.events = read("events/te_late_start_events.txt")
        cls.pulse = read("common/on_actions/zz_te_late_start_on_actions.txt")
        cls.effects = "".join(read(f"common/scripted_effects/{p.name}") for p in (MOD / "common" / "scripted_effects").iterdir())
        cls.triggers = "".join(read(f"common/scripted_triggers/{p.name}") for p in (MOD / "common" / "scripted_triggers").iterdir())
        cls.loc = (MOD / "localization" / "english" / "te_late_start_l_english.yml").read_text(encoding="utf-8-sig")

    def test_every_event_is_sent(self):
        events = set(re.findall(r"^(te_late_start\.\d+) = {", self.events, re.M))
        self.assertEqual(events, set(re.findall(r"\bid = (te_late_start\.\d+)", self.pulse + self.events + self.effects)))

    def test_every_text_exists(self):
        # A variable's name is no text
        script = re.sub(r"\b(?:set|change)_variable = {\s*name = \w+", "", self.events + self.effects)
        wanted = set(re.findall(r"\b(?:title|desc|flavor|name|custom_tooltip) = (te_late_start[\w.]+)", script))
        modifiers = {"te_late_start_army_overruled", "te_late_start_empty_farms", "te_late_start_newcomers_unhoused"}
        self.assertEqual(set(), {k for k in wanted | modifiers if f" {k}:" not in self.loc})

    def test_every_effect_and_trigger_called_exists(self):
        called = set(re.findall(r"\b(te_late_start_\w+) = (?:yes|{ TAG)", self.events + self.pulse + self.effects + self.triggers))
        self.assertEqual(set(), called - set(re.findall(r"^(te_late_start_\w+) = {", self.effects + self.triggers, re.M)))

    def test_provinces_moved_by_an_event_are_in_their_state(self):
        owners = load_tool().ownership()
        for state, provinces in re.findall(r"s:STATE_(\w+) = {\s*set_owner_of_provinces = {[^}]*?provinces = { ([^}]*) }", self.effects):
            self.assertLessEqual(set(provinces.split()), set().union(*owners[state].values()), state)


class TransfersTest(unittest.TestCase):
    """The transfers of Germans (common/scripted_effects/te_late_start_transfers.txt), run month by month on the people the
    start gives each country."""

    @classmethod
    def setUpClass(cls):
        folder = MOD / "common" / "scripted_effects"
        cls.text = (folder / "te_late_start_transfers.txt").read_text(encoding="utf-8-sig")
        cls.routes = ParadoxFileParser()
        cls.routes.parse_file(str(folder / "te_late_start_transfers.txt"))
        cls.routes = cls.routes.data["te_late_start_transfer_month"][1]["if"]
        cls.germans = Counter()
        for path in (MOD / "common" / "history" / "pops").iterdir():
            for owner, pops in re.findall(r"region_state:(\w+) = {(.*?)\n\t\t}", path.read_text(encoding="utf-8-sig"), re.S):
                cls.germans[owner] += sum(int(n) for n in re.findall(r"culture = cm_german .*?size = (\d+)", pops))
        values = (MOD / "common" / "script_values" / "te_late_start_transfer_values.txt").read_text(encoding="utf-8-sig")
        cls.least = int(re.search(r"te_late_start_transfer_least = { value = (\d+) }", values)[1])

    def holds(self, block: dict, date: tuple, extended: dict, any_of: bool = False) -> bool:
        """extended: the zones whose power lets the trains go on, and the people they may still take"""
        found = []
        for key, value in block.items():
            for operator, x in value if isinstance(value[0], (list, tuple)) else [value]:
                if key == "game_date":
                    limit = tuple(int(n) for n in x.split("."))
                    found.append(date >= limit if operator == ">=" else date < limit)
                elif key in ("OR", "AND"):
                    found.append(self.holds(x, date, extended, key == "OR"))
                else:       # a zone whose trains go on
                    self.assertEqual({"te_late_start_trains_go_on"}, set(x))
                    found.append(extended.get(key[2:], 0) > 0 and date < (1947, 11, 15))
        return any(found) if any_of else all(found)

    def run_months(self, planned=None, share=1):
        left, moved = Counter(self.germans), Counter()
        for month in range(2, 36):      # March 1946, after the first decisions, on
            date = (1946 + month // 12, month % 12 + 1, 1)
            for _, block in self.routes:
                route = {k: v[1] for k, v in block["te_late_start_transfer_route"][1].items()}
                sender, zone = route["FROM"], route["TO"]
                extended = {z: n - sum(moved[r] for r in moved if r[1] == z) for z, n in (planned or {}).items()}
                if left[sender] > self.least and self.holds(block["limit"][1], date, extended):
                    moved[sender, zone] += int(route["PEOPLE"]) * share
                    left[sender] -= int(route["PEOPLE"]) * share
        return left, moved

    def test_as_many_move_as_did(self):
        left, moved = self.run_months()
        for route, people in {("CZH", "GUS"): 1_300_000, ("CZH", "GSV"): 800_000, ("POL", "GUK"): 1_192_788,
                              ("POL", "GSV"): 427_822 + 529_661, ("HUN", "GUS"): 170_000, ("HUN", "GSV"): 54_000}.items():
            self.assertAlmostEqual(people, moved[route], delta=people * 0.02, msg=route)
        for sender, people in (("CZH", 300_000), ("POL", 150_000), ("HUN", 225_000)):
            self.assertAlmostEqual(people, left[sender], delta=15_000, msg=sender)

    def test_trains_that_go_on_bring_no_more_than_was_planned(self):
        left, moved = self.run_months({"GUS": 2_250_000, "GUK": 1_500_000})
        self.assertGreater(moved["CZH", "GUS"], 1_400_000)
        self.assertLessEqual(moved["CZH", "GUS"], 1_750_000)
        self.assertGreater(moved["POL", "GUK"], 1_300_000)
        self.assertLess(moved["POL", "GUK"], 1_500_000 + 119_000)
        self.assertGreater(min(left[s] for s in ("CZH", "POL", "HUN")), 0)

    def test_half_leaves_the_other_half(self):
        left, _ = self.run_months(share=0.5)
        self.assertGreater(left["CZH"], 1_000_000)
        self.assertGreater(left["POL"], 1_000_000)

    def test_the_self_checks_figures(self):
        """te_late_start_check_transfers looks in December 1946, after that month's trains"""
        left, moved = Counter(self.germans), Counter()
        for month in range(2, 12):
            for _, block in self.routes:
                route = {k: v[1] for k, v in block["te_late_start_transfer_route"][1].items()}
                if self.holds(block["limit"][1], (1946, month + 1, 1), {}):
                    moved[route["TO"]] += int(route["PEOPLE"])
                    left[route["FROM"]] -= int(route["PEOPLE"])
        self.assertAlmostEqual(300_000, left["CZH"], delta=30_000)
        self.assertAlmostEqual(1_500_000, moved["GUS"], delta=50_000)
        self.assertAlmostEqual(1_200_000, moved["GSV"], delta=50_000)

    def test_the_main_mods_mover_takes_what_we_give_it(self):
        main = (REPO / "common" / "scripted_effects" / "te_demog_refuge_effects.txt").read_text(encoding="utf-8-sig")
        body = main[main.index("\nte_demog_rf_move = {"):main.index("\n}\n", main.index("\nte_demog_rf_move = {"))]
        body = re.sub(r"#.*", "", body)
        values = (REPO / "common" / "script_values" / "te_demog_refuge_values.txt").read_text(encoding="utf-8-sig")
        part = values[values.index("te_demog_rf_pop_part = {"):].split("\n}")[0]
        set_there = set(re.findall(r"set_local_variable = { name = (\w+)", body))
        needed = set(re.findall(r"change_local_variable = { name = (\w+)", body)) | set(re.findall(r"local_var:(\w+)", body + part))
        ours = set(re.findall(r"set_local_variable = { name = (\w+)", self.text))
        self.assertLessEqual(needed - set_there, ours)
        scopes = set(re.findall(r"scope:(\w+)", body))
        self.assertLessEqual(scopes, set(re.findall(r"save_temporary_scope_as = (\w+)", self.text)))


class NationsTest(unittest.TestCase):
    """What a country starts with follows from its row, and each mistake in a row is reported."""

    USA = {"tag": "USA", "profile": "western_democracy", "laws": "homesteading", "production": "6", "military": "6",
           "society": "6", "techs": "", "ruling": "trade_unions", "election": "1948.11.2", "sources": "", "note": ""}

    @classmethod
    def setUpClass(cls):
        cls.nations = load_tool("build_nations")

    def problems_with(self, **values: str) -> list[str]:
        return self.nations.nation_problems(self.USA | values)

    def assert_reported(self, found: list[str], text: str):
        self.assertTrue(any(text in line for line in found), found)

    def test_a_law_from_another_part_of_the_world_is_reported(self):
        for law in ("peasant_proprietorship", "manorialism", "factory_councils"):
            self.assert_reported(self.problems_with(laws=law), f"law_{law}")

    def test_every_profile_is_whole_and_consistent(self):
        groups = {law["group"] for law in self.nations.laws().values()} - self.nations.SPECIAL_LAWGROUPS
        for name, held in self.nations.profiles().items():
            with self.subTest(name):
                self.assertEqual(groups, set(held))
                for group, law in held.items():
                    self.assertEqual(group, self.nations.laws()[law]["group"])
                self.assertEqual([], self.nations.law_problems(held))

    def test_tables_have_no_problems(self):
        self.assertEqual([], self.nations.problems())

    def test_a_good_row_has_no_problems(self):
        self.assertEqual([], self.problems_with())

    def test_levels_give_whole_eras_then_part_of_the_next(self):
        eras = {t: v[0] for t, v in self.nations.technologies().items()}
        for level, latest in (("5", 5), ("5.5", 6), ("6", 6)):
            row = self.USA | {c: level for c in self.nations.CATEGORIES}
            known = self.nations.nation_techs(row)
            self.assertEqual(latest, max(eras[t] for t in known))
            self.assertLessEqual({t for t, era in eras.items() if era <= int(float(level))}, known)
            self.assertEqual([], self.nations.nation_problems(row))

    def test_exceptions_add_and_take_away(self):
        known = self.nations.nation_techs(self.USA | {"techs": "-nuclear_weapons;transistors"})
        self.assertNotIn("nuclear_weapons", known)
        self.assertIn("transistors", known)

    def test_mistakes_in_a_country(self):
        self.assert_reported(self.problems_with(profile="republic"), "no law profile")
        self.assert_reported(self.problems_with(laws="free_money"), "no such law or technology: free_money")
        self.assert_reported(self.problems_with(techs="warp_drive"), "no such law or technology: warp_drive")
        self.assert_reported(self.problems_with(laws="factory_councils"), "is barred by")
        self.assert_reported(self.problems_with(military="7.5"), "military level")
        self.assert_reported(self.problems_with(techs="-rocketry"), "nuclear_weapons needs rocketry")
        self.assert_reported(self.problems_with(ruling="farmers"), "no interest group")
        self.assert_reported(self.problems_with(election="1945.11.2"), "isn't a date after the start")

    def test_populations_known_by_state(self):
        def found(state_pops: str) -> list[str]:
            row = {"states": "", "population": "100", "state_pops": state_pops}
            return self.nations.known_population_problems(row, {"OHIO", "IOWA"}, "x")
        self.assertEqual([], found("OHIO=60;IOWA=40"))
        self.assert_reported(found("OHIO:60"), "write state_pops as")
        self.assert_reported(found("TEXAS=60"), "names TEXAS")
        self.assert_reported(found("OHIO=60;IOWA=50"), "add up to more")


if __name__ == "__main__":
    unittest.main()
