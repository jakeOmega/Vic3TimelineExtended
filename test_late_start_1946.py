"""The 1946 start's map and nation tables hold together and its game files are up to date. No game install needed."""

import csv
import importlib.util
import json
import math
import re
import shutil
import subprocess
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
    "common/history/countries/zz_te_late_start_licenses.txt", "common/history/countries/zz_te_late_start_standing.txt", "common/history/extra_history.txt",
    "common/history/countries/zz_te_late_start_war_memories.txt",
    "common/history/diplomacy/te_late_start_relations.txt",
    "common/history/diplomacy/te_late_start_truces.txt",
    "common/history/diplomacy/te_late_start_zone_markets.txt",
    "common/history/treaties/te_late_start_treaties.txt",
    "common/history/power_blocs/te_late_start_power_blocs.txt",
    "common/character_templates/zz_te_late_start_executives.txt",
    "common/character_templates/zz_te_ecw_heirs.txt",
    "common/character_templates/zz_te_amer46_people.txt",
    "common/character_templates/te_vietnam_characters.txt",
    "localization/english/te_late_start_vietnam_l_english.yml",
    "localization/english/te_late_start_l_english.yml",
    "localization/english/replace/te_late_start_country_intros_l_english.yml",
    "localization/english/replace/te_late_start_manila_l_english.yml",
    "localization/english/te_late_start_china_l_english.yml",
    "localization/english/te_ecw_l_english.yml",
    "localization/english/te_ls_germany_l_english.yml", "localization/english/te_ls_indep_l_english.yml", "localization/english/te_ls_notes_l_english.yml",
    "localization/english/te_ls_world_l_english.yml", "localization/english/te_ls_hongkong_l_english.yml",
    "localization/english/te_late_start_titles_l_english.yml", "localization/english/te_ls_told_l_english.yml", "localization/english/te_ls_canada_l_english.yml",
    "localization/english/te_ls_terms_l_english.yml", "localization/english/te_ls_india_l_english.yml", "localization/english/te_ls_indonesia_l_english.yml",
    "localization/english/te_ls_comecon_l_english.yml", "localization/english/te_ls_orgs_l_english.yml",
    "localization/english/te_ecw_quarrels_l_english.yml",
    "localization/english/te_ecw_fifties_l_english.yml",
    "common/character_templates/te_meaf46_characters.txt",
    "common/country_definitions/zz_te_meaf46_countries.txt",
    "common/country_definitions/zz_te_annals46_countries.txt",
    "localization/english/te_annals46_l_english.yml",
    "common/character_templates/zz_te_crown46_people.txt",
    "localization/english/te_crown46_l_english.yml",
    "common/character_templates/zz_te_thaw46_people.txt",
    "localization/english/te_thaw46_l_english.yml", "localization/english/te_votes46_l_english.yml",
    "localization/english/te_meaf46_l_english.yml",
    "common/character_templates/te_asia46_characters.txt",
    "common/country_definitions/te_asia46_countries.txt",
    "localization/english/te_asia46_l_english.yml",
    "localization/english/te_amer46_l_english.yml",
    "localization/english/te_pact46_l_english.yml",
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
        outputs = self.build.outputs()
        for name in ("build_nations", "build_people", "build_services", "build_ages", "build_culture", "build_money",
                     "build_parties", "build_ties"):
            outputs |= load_tool(name).outputs()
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
        for name in (n for n in BY_HAND if n.endswith(".txt")):
            text = re.sub(r"#.*", "", (MOD / name).read_text(encoding="utf-8-sig"))
            self.assertEqual(set(), set(re.findall(r"c:([A-Z]{3})\b", text)) - on_map, name)
            self.assertEqual(text.count("{"), text.count("}"), name)

    def test_every_script_file_closes_its_braces(self):
        for folder in ("common", "events"):
            for path in (MOD / folder).rglob("*.txt"):
                text = re.sub(r'"[^"\n]*"|#.*', "", path.read_text(encoding="utf-8-sig"))
                depth = 0
                for number, line in enumerate(text.splitlines(), 1):
                    # Every entry in our files begins at the margin, so a brace left open shows at the next one
                    if re.match(r"[\w.:]+ = \{", line):
                        self.assertEqual(0, depth, f"{path.name}:{number}: the entry above isn't closed")
                    depth += line.count("{") - line.count("}")
                self.assertEqual(0, depth, path.name)

    def test_vanilla_history_is_dropped_where_ours_replaces_it(self):
        metadata = json.loads((MOD / ".metadata" / "metadata.json").read_text(encoding="utf-8"))
        dropped = set(metadata["game_custom_data"]["replace_paths"])
        ours = {f"common/history/{path.name}" for path in (MOD / "common" / "history").iterdir() if path.is_dir()}
        self.assertEqual(set(), ours - dropped)
        vanilla = {f"common/history/{name}" for name in VANILLA_HISTORY}
        # These two set up any new game: every culture's fervor, and what conscripts fight with
        self.assertEqual({"common/history/cultures", "common/history/conscription"}, vanilla - dropped)


class AmericanZoneTest(unittest.TestCase):
    """The American zone's south has no land route to Bremen, so it has a market of its own and trades through the British zone."""

    def read(self, name: str) -> str:
        return (MOD / name).read_text(encoding="utf-8-sig")

    def test_it_is_a_subject_before_it_gets_its_market(self):
        folder = MOD / "common/history/diplomacy"
        market = next(p.name for p in folder.iterdir() if "grant_own_market" in p.read_text(encoding="utf-8-sig"))
        subject = next(p.name for p in folder.iterdir() if re.search(r"country = c:GUS\s+type = puppet", p.read_text(encoding="utf-8-sig")))
        self.assertLess(subject, market)      # the game reads a folder's files in this order

    def test_transit_ends_once_the_british_zone_is_ours(self):
        self.assertIn("article = transit_rights source_country = c:GBR target_country = c:GUS",
                      self.read("common/history/treaties/te_late_start_treaties.txt"))
        joins = self.read("common/scripted_effects/te_late_start_settlements.txt").split("te_late_start_join_western_zones = {")[1].split("\n}")[0]
        self.assertLess(joins.index("annex = c:GUK"), joins.index("te_ls_leave_treaties = { WITH = c:GBR ARTICLE = transit_rights }"))
        self.assertLess(joins.index("ARTICLE = transit_rights"), joins.index("TAG = GFR"))

    def test_the_ways_to_the_sea_outlast_the_century(self):
        """An AI may leave a treaty once its binding years are over, and a landlocked country then can't trade."""
        text = self.read("common/history/treaties/te_late_start_treaties.txt")
        ends = {}
        for treaty in text.split("create_treaty = {")[1:]:
            if "article = transit_rights" in treaty or "te_late_start_treaty_swiss_fleet" in treaty:
                since, years = (re.search(rf"{key} = (?:\{{ years = )?(\d+)", treaty)[1] for key in ("entered_into_force_on", "binding_period"))
                ends[re.search(r"name = te_late_start_treaty_(\w+)", treaty)[1]] = int(since) + int(years)
        self.assertEqual(11, len(ends))
        self.assertEqual({}, {name: end for name, end in ends.items() if end <= 2000})
        # tools/build_ties.py counts the same eleven for the yearly log line
        counted = self.read("common/scripted_effects/te_late_start_ties.txt").split("te_late_start_count_ways_out = {")[1]
        self.assertEqual(len(ends), counted.count("te_late_start_count_tie = {"))
        # The American zone's treaty ends when it takes in Britain's zone, and with it Hamburg
        self.assertRegex(counted, r"limit = \{ exists = c:GUK \}\s+te_late_start_count_tie = \{ FIRST = GBR SECOND = GUS ")

    def test_only_the_overlords_reason_to_take_a_market_back_differs_from_vanilla(self):
        """After a vanilla patch (python3 vanilla_parsed.py build) this fails if Grant Own Market changed: copy it again."""
        parser = ParadoxFileParser()
        parser.parse_file(str(MOD / "common/diplomatic_actions/te_late_start_own_market.txt"), apply_directives=False)
        ours = next(entry for name, entry in parser.data.items() if name.endswith("grant_own_market"))
        vanilla = json.loads((MOD.parents[1] / "vanilla_parsed/common/diplomatic_actions.json").read_text(encoding="utf-8"))["grant_own_market"]
        ours, vanilla = (json.loads(json.dumps(entry)) for entry in (ours, vanilla))

        def target(entry):
            return entry[1]["ai"][1]["will_break"][1]["OR"][1]["AND"][1]["scope:target_country"]
        self.assertEqual({"has_port_country": ["=", "yes"]}, target(vanilla)[1])
        self.assertIn("is_in_same_market_area", json.dumps(target(ours)))
        target(ours)[1] = target(vanilla)[1]
        self.assertEqual(vanilla, ours)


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


class MoneyTest(unittest.TestCase):
    """Inflation, interest rates and currency areas: data/money.csv and what tools/build_money.py makes of it."""

    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool("build_money")

    def broken(self, tag: str, **values: str) -> str:
        """What the tool reports with one row changed."""
        rows = {t: dict(row) for t, row in self.tool.rows().items()}
        rows.setdefault(tag, dict.fromkeys(rows["USA"], "") | {"tag": tag, "inflation": "2", "rate": "2"}).update(values)
        with mock.patch.object(self.tool, "rows", lambda: rows):
            return "\n".join(self.tool.problems())

    def test_table_has_no_problems(self):
        self.assertEqual([], self.tool.problems())

    def test_mistakes_are_reported(self):
        self.assertIn("RUS has coin, gold or a plan", self.broken("RUS"))
        self.assertIn("FRA starts in hyperinflation", self.broken("FRA", inflation="60"))
        self.assertIn("AST can't be tied to CAN", self.broken("AST", peg="CAN"))
        self.assertIn("NZL can't be tied to GBR", self.broken("GBR", peg="USA"))
        self.assertIn("cites ['nope']", self.broken("GBR", sources="nope"))

    def test_every_country_with_paper_money_has_a_row(self):
        paper = set()
        for tag, row in self.tool.nations().items():
            laws = set(self.tool.build_nations.nation_laws(row).values())
            if "law_fiat_currency" in laws and "law_command_economy" not in laws:
                paper.add(tag)
        self.assertEqual(set(), paper - set(self.tool.rows()))

    def test_only_three_start_in_hyperinflation(self):
        rows = self.tool.rows()
        self.assertEqual({"HUN", "ROM", "CHI"}, {tag for tag, row in rows.items() if self.tool.inflation(row) >= 50})

    def test_reads_a_game_log(self):
        line = "x TE_LATE_START money January 1, 1946 | HUN inflation=100.0 expected=100.0 rate=3.0 tied=0 cycle=50"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "debug.log"
            path.write_text(line, encoding="utf-8")
            date, figures = self.tool.read_logs([str(path)])["HUN"][0]
        self.assertEqual("January 1, 1946", date)
        self.assertEqual((100, 3), (figures["inflation"], figures["rate"]))
        effects = (MOD / "common/scripted_effects/te_late_start_money.txt").read_text(encoding="utf-8-sig")
        for field in figures:
            self.assertIn(f"{field}=[THIS.ScriptValue('te_late_start_money_{field}')", effects)


class TiesTest(unittest.TestCase):
    """Relations, pacts and guarantees: data/ties and what tools/build_ties.py makes of it."""

    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool("build_ties")

    def broken(self, name: str, find: dict[str, str], **values: str) -> str:
        """What the tool reports with one row of a table changed."""
        real = self.tool.table
        rows = [dict(row) for row in real(name)]
        next(row for row in rows if find.items() <= row.items()).update(values)
        with mock.patch.object(self.tool, "table", lambda which: rows if which == name else real(which)):
            return "\n".join(self.tool.problems())

    def test_tables_have_no_problems(self):
        self.assertEqual([], self.tool.problems())

    def test_mistakes_are_reported(self):
        greece = {"giver": "GBR", "receiver": "GRE"}
        self.assertIn("CAN is a subject", self.broken("commitments", greece, receiver="CAN"))
        self.assertIn("cites ['nope']", self.broken("commitments", greece, sources="nope"))
        self.assertIn("have no source", self.broken("commitments", greece, sources=""))
        self.assertIn("have two rows", self.broken("commitments", greece, receiver="TUR"))
        self.assertIn("bind beyond the start", self.broken("commitments", greece, months="12"))
        self.assertIn("on bad terms", self.broken("commitments", greece, receiver="ALB"))
        self.assertIn("has it otherwise", self.broken("commitments", {"receiver": "POR"}, since="1373.6.16"))
        self.assertIn("no row for te_late_start_treaty_soviet_polish",
                      self.broken("commitments", {"receiver": "POL"}, receiver="FIN"))
        self.assertIn("XXX is not on the map", self.broken("camps", {"camp": "nordic"}, members="DEN;XXX"))
        self.assertIn("relations of '101'", self.broken("relations", {"first": "USA", "second": "GBR"}, value="101"))

    def test_a_row_of_its_own_beats_the_camp(self):
        stands = self.tool.relations()
        self.assertEqual(-20, stands["POL", "CZH"])
        self.assertEqual(-20, stands["IRQ", "ARA"])       # both in the Arab League
        self.assertEqual(70, stands["GBR", "SAF"])        # an Ally and a Dominion: the better of the two
        self.assertEqual(len(stands), len({frozenset(pair) for pair in stands}))

    def test_every_treaty_is_named_and_counted(self):
        names = (MOD / "localization/english/te_late_start_l_english.yml").read_text(encoding="utf-8-sig")
        checks = self.tool.render_checks()
        for path in (MOD / "common/history/treaties").iterdir():
            for treaty in self.tool.written_treaties(path):
                self.assertIn(f" {treaty['name']}:0", names)
                self.assertTrue(treaty["articles"], treaty["name"])
                if set(treaty["articles"]) != {"host_power_bloc_embassy"}:
                    article = self.tool.counted(treaty)
                    self.assertIn(f"FIRST = {treaty['first']} SECOND = {treaty['second']} ARTICLE = {article} ", checks)

    def test_the_help_against_blocs_ends_before_nato_asks(self):
        text = (MOD / "events/te_late_start_events.txt").read_text(encoding="utf-8-sig")
        asked = set(re.findall(r"te_late_start_invite_to_nato = \{ TAG = (\w+) \}", text))
        self.assertIn("NOR", asked)
        for row in self.tool.table("commitments"):
            if row["aloof"] and row["receiver"] in asked:
                self.assertLessEqual(int(row["aloof"]), 36, row["receiver"])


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
        owned = defaultdict(str)
        for _, owner, text in blocks("buildings"):
            owned[owner] += text
        for late in ("pm_oil-fired_plant", "pm_electric_arc_process", "pm_chromium_substitution", "pm_continuous_casting",
                     "pm_high_pressure_hydraulic_pump", "pm_permanent_press"):
            self.assertEqual([], [owner for owner, text in owned.items() if late in text], late)
        # America was a step ahead (AHEAD in tools/build_economy.py), so its AI has less to gain by switching
        for new, old in (("pm_catalytic_cracking", ""), ("pm_modern_automobile_production", "pm_mass_automobile_production"),
                         ("pm_centralized_traffic_control", "pm_diesel_trains"), ("pm_kraft_pulping", "pm_bleached_paper"),
                         ("pm_electrified_rotary_drilling_rigs", "pm_combustion_derricks"),
                         ("pm_dragline_excavators_iron_mine", "")):
            self.assertEqual(["USA"], [owner for owner, text in owned.items() if f'"{new}"' in text], new)
            if old:
                self.assertNotIn(f'"{old}"', owned["USA"])

    def test_methods_that_need_electricity_come_back(self):
        """The game turns them off as a campaign opens, so te_late_start_power_on names each one the files use."""
        power = (MOD / "common" / "scripted_effects" / "te_late_start_power.txt").read_text(encoding="utf-8-sig")
        methods = self.game.get_data("PMs")
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common" / "history" / "buildings").glob("*.txt"))
        used = set(re.findall(r'"(pm_[\w-]+)"', text))
        electric = {name for name in used if "required_input_goods" in methods.get(name, ("", {}))[1]}
        self.assertIn("pm_electric_sewing_machines", electric)
        self.assertEqual(set(), electric - set(re.findall(r"PM = ([\w-]+)", power)))

    def test_electricity_goes_only_where_the_plan_has_it(self):
        """te_late_start_power_on gives a whole country a method only if all its buildings of the kind are to run on electricity."""
        text = (MOD / "common" / "scripted_effects" / "te_late_start_power.txt").read_text(encoding="utf-8-sig")
        text = text.partition("te_late_start_power_on = {")[2]
        wide, here = defaultdict(set), defaultdict(set)
        for state, tag, inner in re.findall(r"\n\t(?:s:STATE_(\w+)\.region_state|c):(\w+) \?= \{(.*?)\n\t\}", text, re.S):
            pairs = set(re.findall(r"BUILDING = (\w+) PM = ([\w-]+)", inner))
            (here[tag, state] if state else wide[tag]).update(pairs)
        groups = {}
        for group in self.game.get_data("PM Groups").values():
            names = set(group[1]["production_methods"][1])
            groups |= dict.fromkeys(names, names)
        checked, wrong = 0, []
        for state, tag, inner in blocks("buildings"):
            for part in inner.split("create_building")[1:]:
                building = re.search(r'building = "(\w+)"', part)[1]
                own = set(re.findall(r'"([\w-]+)"', part.partition("activate_production_methods")[2].partition("}")[0]))
                for name in (pm for b, pm in wide[tag] if b == building):
                    checked += 1
                    if name not in own and not any((building, pm) in here[tag, state] for pm in own & groups[name]):
                        wrong.append((tag, state, building, name))
        self.assertGreater(checked, 500)
        self.assertEqual([], wrong)

    def test_no_building_is_given_a_method_twice(self):
        """A method given to a building that runs it is listed twice, and the building works and employs twice over. So every
        switch goes through te_late_start_run_on_here, which asks first, and no history file makes one."""
        found = []
        for path in sorted((MOD / "common").rglob("*.txt")) + sorted((MOD / "events").glob("*.txt")):
            text = re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))
            found += [path.name for _ in re.finditer(r"\b(?:te_)?activate_production_method = \{", text)]
        self.assertEqual(["te_late_start_effects.txt"], found)
        effects = (MOD / "common" / "scripted_effects" / "te_late_start_effects.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(effects, r"te_late_start_run_on_here = \{\s+if = \{\s+limit = \{\s+any_scope_building = \{\s+"
                                  r"is_building_type = \$BUILDING\$\s+NOT = \{ has_active_production_method = \$PM\$ \}")

    def test_every_country_with_towns_says_how_they_run(self):
        power = (MOD / "common" / "scripted_effects" / "te_late_start_power.txt").read_text(encoding="utf-8-sig")
        towns = power.partition("te_late_start_power_on = {")[0]
        self.assertGreater(len(re.findall(r"^\tc:\w+ \?= \{", towns, re.M)), 90)
        methods = self.game.get_data("PMs")
        for name in set(re.findall(r"PM = ([\w-]+)", towns)):
            self.assertNotIn("required_input_goods", methods[name][1])

    def test_oil_is_where_it_was_in_1946(self):
        levels = Counter()
        for _, owner, text in blocks("buildings"):
            for part in text.split("create_building")[1:]:
                if "building_oil_rig" in part:      # an electrified rig drills as much as 1.6 with combustion derricks
                    each = 1.6 if "pm_electrified_rotary_drilling_rigs" in part else 1
                    levels[owner] += each * sum(int(n) for n in re.findall(r"levels = (\d+)", part))
        rows = {r["tag"]: r for r in self.build.read_table(MOD / "data" / "oil.csv")}
        keys = {r["key"] for r in self.build.read_table(MOD / "data" / "sources" / "oil.csv")}
        self.assertEqual(set(), {k for r in rows.values() for k in self.build.tags(r["sources"])} - keys)
        self.assertEqual(set(), set(levels) - set(rows))
        for tag in ("VNZ", "PER", "ARA", "MEX"):
            self.assertGreater(levels[tag], 0, tag)
        self.assertGreater(levels["USA"], sum(levels.values()) / 2)

    def test_oil_rigs_stand_on_the_fields_of_1946(self):
        """data/oil_fields.csv: its countries have rigs, and oil found, in those states and nowhere else."""
        rows = self.build.read_table(MOD / "data" / "oil_fields.csv")
        keys = {r["key"] for r in self.build.read_table(MOD / "data" / "sources" / "oil.csv")}
        self.assertEqual(set(), {k for r in rows for k in self.build.tags(r["sources"])} - keys)
        fields = {(r["tag"], r["state"]): float(r["thousand_barrels"]) for r in rows}
        tags = {tag for tag, _ in fields}
        built, found = Counter(), set()
        for state, owner, text in blocks("buildings"):
            if owner in tags:
                if "force_resource_discovery = building_oil_rig" in text:
                    found.add((owner, state))
                for part in text.split("create_building")[1:]:
                    if "building_oil_rig" in part:
                        built[owner, state] += sum(int(n) for n in re.findall(r"levels = (\d+)", part))
        self.assertEqual(set(fields), set(built))
        self.assertEqual(set(fields), found)
        most = {tag: max((s for t, s in fields if t == tag), key=lambda s: fields[tag, s]) for tag in tags}
        for tag, state in most.items():
            self.assertEqual(built[tag, state], max(n for (t, _), n in built.items() if t == tag), tag)

    def test_the_known_works_stand(self):
        """data/works.csv: each names a real country, state, building and source, and is in the files."""
        built = Counter()
        for state, owner, text in blocks("buildings"):
            for part in text.split("create_building")[1:]:
                building = re.search(r'building = "building_(\w+)"', part)[1]
                built[owner, building, state] += sum(int(n) for n in re.findall(r"levels = (\d+)", part))
        keys = {r["key"] for r in self.build.read_table(MOD / "data" / "sources" / "works.csv")}
        for row in self.build.read_table(MOD / "data" / "works.csv"):
            place = row["tag"], row["building"], row["state"]
            self.assertGreaterEqual(built[place], int(row["levels"]), place)
            self.assertLessEqual(set(self.build.tags(row["sources"])), keys, place)

    def test_rubber_grows_where_it_did_in_1946(self):
        """data/rubber.csv: every plantation is one of its rows, and Malaya has about half of them."""
        built = Counter()
        for state, owner, text in blocks("buildings"):
            for part in text.split("create_building")[1:]:
                if "building_rubber_plantation" in part:
                    built[owner, state] += sum(int(n) for n in re.findall(r"levels = (\d+)", part))
        rows = {(r["tag"], r["state"]): r for r in self.build.read_table(MOD / "data" / "rubber.csv")}
        keys = {r["key"] for r in self.build.read_table(MOD / "data" / "sources" / "rubber.csv")}
        self.assertEqual(set(), {k for r in rows.values() for k in self.build.tags(r["sources"])} - keys)
        self.assertEqual(set(rows), set(built))
        real = sum(float(r["kilotonnes"]) for r in rows.values())
        for place, row in rows.items():
            self.assertAlmostEqual(float(row["kilotonnes"]) / real, built[place] / sum(built.values()), delta=0.03, msg=place)
        self.assertGreater(built["GBR", "MALAYA"], 0.4 * sum(built.values()))

    def test_real_output_is_sourced_and_adds_up(self):
        rows = self.build.read_table(MOD / "data" / "real_output.csv")
        keys = [r["key"] for r in self.build.read_table(MOD / "data" / "sources" / "real_output.csv")]
        self.assertEqual(sorted(keys), sorted({k for r in rows for k in self.build.tags(r["sources"])}))
        on_map = set().union(*self.owners.values())
        for good in {r["good"] for r in rows}:
            mine = [r for r in rows if r["good"] == good]
            named = [r for r in mine if r["country"] != "World"]
            world, = (r for r in mine if r["country"] == "World")
            with self.subTest(good=good):
                self.assertEqual(1, len({r["unit"] for r in mine}))
                tags = [t for r in named for t in self.build.tags(r["tags"])]
                self.assertEqual(len(tags), len(set(tags)))
                self.assertEqual(set(), set(tags) - on_map)
                self.assertTrue(all(r["tags"] for r in named))
                # The report judges each good by one year, so every country needs a figure for it
                full = [y for y in ("1946", "1947") if all(r[y] for r in mine)]
                self.assertTrue(full)
                for year in full:
                    self.assertLessEqual(sum(float(r[year]) for r in named), float(world[year]) * 1.001)

    def test_cars_are_made_where_they_were(self):
        """Balanced country by country, the plan gave America 39% of the world's car factories, and it made half the cars
        instead of four fifths."""
        levels = Counter()
        for _, owner, text in blocks("buildings"):
            for part in text.split("create_building")[1:]:
                if '"building_automotive_industry"' in part:
                    each = 1.5 if "pm_modern_automobile_production" in part else 1
                    levels[owner] += each * sum(int(n) for n in re.findall(r"levels = (\d+)", part))
        self.assertGreater(levels["USA"], 0.55 * sum(levels.values()))

    @unittest.skipUnless(importlib.util.find_spec("scipy"), "build_economy.py needs SciPy, which CI does not have")
    def test_shares_of_output_are_set_beside_the_real_ones(self):
        tool = load_tool("estimate_economy")

        def country(tag, levels):
            mill = tool.Group(tag, "building_steel_mill", (), levels, {"steel": 10.0, "coal": -5.0})
            return tool.Country(tag, tag, 1e6, [mill])
        row = {"good": "steel", "estimate": "", "1946": ""}
        rows = [{**row, "country": "World", "tags": "", "1947": "200"},
                {**row, "country": "United States", "tags": "USA", "1947": "120"},
                {**row, "country": "Germany", "tags": "GUK;GUS", "1947": "40", "estimate": "yes"}]
        found = tool.compare({t: country(t, n) for t, n in (("USA", 4), ("GUK", 1), ("GUS", 1), ("BRZ", 2))}, rows)
        self.assertEqual(["United States", "Germany", "Everyone else"], [c.country for c in found])
        self.assertEqual([("1947", 0.5, 0.6), ("1947", 0.25, 0.2), ("1947", 0.25, 0.2)],
                         [(c.year, c.ours, round(c.expected, 6)) for c in found])
        self.assertEqual(["BRZ"], found[-1].tags)

    def test_small_countries_make_what_they_sold(self):
        """Balanced without exports, Denmark bought for a fifth of its income and sold almost nothing."""
        rows = {r["tag"]: r for r in self.build.read_table(MOD / "data" / "exports.csv")}
        keys = {r["key"] for r in self.build.read_table(MOD / "data" / "sources" / "exports.csv")}
        self.assertEqual(keys, {k for r in rows.values() for k in self.build.tags(r["sources"])})
        goods = {part.split("=")[0] for r in rows.values() for part in self.build.tags(r["goods"])}
        self.assertEqual(set(), goods - set(load_state(str(REPO)).get_data("Goods")))
        levels = Counter()
        for _, owner, text in blocks("buildings"):
            for part in text.split("create_building")[1:]:
                name = re.search(r'building = "building_(\w+)"', part)[1]
                levels[owner, name] += sum(int(n) for n in re.findall(r"levels = (\d+)", part))
        for tag, maker in (("SWI", "tooling_workshop"), ("DEN", "livestock_ranch"), ("SWE", "paper_mill"), ("FIN", "paper_mill"),
                           ("IRE", "livestock_ranch"), ("ICL", "fishing_wharf"), ("LUX", "steel_mill"), ("URU", "livestock_ranch")):
            self.assertGreater(levels[tag, maker], 0, f"{tag} {maker}")
            self.assertGreater(levels[tag, "trade_center"], 0, tag)

    def test_ports_have_a_shipyard_behind_them(self):
        """Without any steamers a port hires nobody and buys none: a dozen countries' ports stood idle for years."""
        levels = Counter()
        for _, owner, text in blocks("buildings"):
            for part in text.split("create_building")[1:]:
                name = re.search(r'building = "building_(\w+)"', part)[1]
                levels[owner, name] += sum(int(n) for n in re.findall(r"levels = (\d+)", part))
        for tag in ("NOR", "GRE", "BUL", "CLM", "CUB", "IRE", "POL", "POR", "SIA", "SKO", "GUK", "PHI", "JAP"):
            self.assertGreater(levels[tag, "port"], 0, tag)
            self.assertGreater(levels[tag, "shipyard"], 0, tag)
        # Half of 720 ports stood idle in the twenty-fifth game, 13 of Norway's 15 among them
        self.assertGreaterEqual(levels["NOR", "port"], 5)
        self.assertLess(sum(n for (_, name), n in levels.items() if name == "port"), 620)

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


class TruceTest(unittest.TestCase):
    """The truces of the war just over (te_late_start_truces.txt)."""

    def test_each_pair_once_and_no_subject_with_its_own_overlord(self):
        folder = MOD / "common/history/diplomacy"
        text = {p.name: p.read_text(encoding="utf-8-sig") for p in folder.glob("*.txt")}
        pairs = []
        for name in ("te_late_start_relations.txt", "te_late_start_truces.txt"):
            for tag, block in re.findall(r"^\tc:(\w+) \?= \{\n(.*?)^\t\}", text[name], re.M | re.S):
                pairs += [frozenset((tag, other)) for other in re.findall(r"create_bidirectional_truce = \{ country = c:(\w+)", block)]
        self.assertGreater(len(pairs), 80)
        self.assertEqual(len(pairs), len(set(pairs)))
        subjects = set()
        for name, script in text.items():
            if "subjects" in name:
                for tag, block in re.findall(r"^\tc:(\w+) \?= \{(.*?)^\t\}", script, re.M | re.S):
                    subjects |= {frozenset((tag, other)) for other in re.findall(r"country = c:(\w+)", block)}
        self.assertIn(frozenset(("USA", "JAP")), subjects)
        self.assertEqual(set(), subjects & set(pairs))
        self.assertIn(frozenset(("FIN", "RUS")), pairs)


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

    def test_old_age_waits_for_the_real_date(self):
        """The engine draws a natural death as it makes a character: Gandhi's was February 1946 in the twenty-third test game."""
        undated = {"Smit", "Kim", "McKenna", "Magalhães Correia", "Roberts", "Tun", "van Oyen", "Stalin"}
        rows = [r for g in self.people.GROUPS for r in self.people.build_nations.read_rows("leaders", g)]
        old = [r for r in rows if int(r["born"].split(".")[0]) <= 1892]
        self.assertGreater(len(old), 200)
        bare = {r["last"] for r in old if (r["tag"], r["first"], r["last"]) not in self.people.lifespans()}
        self.assertLessEqual(bare, undated)
        days = {r["last"]: self.people.kept_alive(r) for r in old}
        self.assertEqual(days["Truman"], 9751)          # December 26, 1972, less 105
        self.assertGreater(days["Gandhi"], 365 + 730)   # past the event that has him shot
        self.assertEqual(days["Stalin"], 0)             # te_ecw.78 decides

    def test_tables_have_no_problems(self):
        self.assertEqual([], self.people.problems())

    def test_a_wing_stands_for_every_air_base(self):
        text = self.people.air_wing_script()
        countries = re.findall(r"\n\t\tc:(\w+) \?= \{\n(.*?)\n\t\t\}", text, re.S)
        self.assertEqual([r["tag"] for r in self.people.air_wings()], [tag for tag, _ in countries])
        for tag, block in countries:
            levels = sum(int(n) for n in re.findall(r"LEVELS = (\d+)", block))
            bombers, interceptors = map(float, re.search(r"BOMBERS = ([\d.]+) INTERCEPTORS = ([\d.]+)", block).groups())
            self.assertAlmostEqual(levels, bombers + interceptors, msg=tag)
        self.assertIn("limit = { te_air_war_on = yes }", text)
        self.assertEqual("pm_air_base_jets", self.people.air_crew("USA"))
        self.assertEqual("pm_air_base", self.people.air_crew("RUS"))

    def test_mistakes_in_the_air_wings(self):
        row = {"tag": "FIN", "bases": "UUSIMAA=1", "industry": "0", "railways": "0", "sources": "", "note": ""}
        for change, said in (({}, None), ({"tag": "CHI"}, "no technology"), ({"bases": "TEXAS=1"}, "holds no land"),
                             ({"bases": "UUSIMAA=0.5"}, "whole number"), ({"industry": "80", "railways": "40"}, "percentages"),
                             ({"sources": "nobody"}, "no source")):
            with unittest.mock.patch.object(self.people, "air_wings", lambda change=change: [row | change]):
                found = self.people.air_wing_problems()
            self.assertEqual(said is None, not found, (change, found))
            self.assertTrue(said is None or any(said in line for line in found), (change, found))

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

    def test_the_african_national_congress_agitates_from_outside_the_parties(self):
        rows = [r for r in self.people.build_nations.read_rows("leaders", "africa") if r["roles"] == "agitator"]
        self.assertEqual({"SAF"}, {r["tag"] for r in rows})
        text = (MOD / "common" / "character_templates" / "te_late_start_africa.txt").read_text(encoding="utf-8-sig")
        for row in rows:
            block = text.split(f"te_late_start_SAF_{self.people.key(row['first'] + ' ' + row['last'])} = {{")[1].split("\n}")[0]
            self.assertIn("is_agitator = yes", block)
            self.assertNotIn("ig_leader", block)

    def test_the_army_law_limits_a_states_barracks(self):
        self.assertEqual((5, 100), (self.people.barracks_limit("LAO"), self.people.barracks_limit("CHI")))

    def test_mistakes_in_an_army(self):
        self.assertEqual([], self.people.force_problems(self.ARMY))
        for column, value, said in (("base", "ONTARIO", "holds no land"), ("raised", "", "name the states"), ("men", "many", "is not a number"),
                                    ("mix", "cavalry=5", "no kind of unit"), ("kind", "navy", "not army or fleet")):
            found = self.people.force_problems(self.ARMY | {column: value})
            self.assertTrue(any(said in line for line in found), (column, found))

    def test_the_powers_field_both_kinds_of_tank(self):
        """Both unlock with one technology, so an army has light ones only where its row says so."""
        found = {}
        for group in ("americas", "europe"):
            for row in self.people.build_nations.read_rows("forces", group):
                if row["kind"] == "army":
                    for (_, unit), n in self.people.battalions(row).items():
                        army = found.setdefault((row["tag"], row["name"]), {})
                        army[unit] = army.get(unit, 0) + n
        light, heavy = "combat_unit_type_light_tanks", "combat_unit_type_heavy_tank"
        for tag in ("RUS", "USA", "GBR", "FRA"):
            self.assertTrue(any(a.get(light) and a.get(heavy) for (t, _), a in found.items() if t == tag), tag)
        for (tag, name), army in found.items():
            if tag == "RUS":        # enough for the main mod's combined arms bonuses
                self.assertGreaterEqual(army[light], 0.05 * sum(army.values()), name)

    def test_no_modern_army_opens_short_of_infantry(self):
        """The main mod's minimum with Combined Arms is 40% infantry and marines; the engine wants half, heavy tanks included."""
        for group in ("americas", "europe", "east_asia", "south_asia_pacific"):
            for row in self.people.build_nations.read_rows("forces", group):
                if row["kind"] != "army":
                    continue
                army = {}
                for (_, unit), n in self.people.battalions(row).items():
                    army[unit] = army.get(unit, 0) + n
                foot = sum(n for unit, n in army.items() if "infantry" in unit or "marines" in unit)
                total = sum(army.values())
                self.assertGreaterEqual(foot, 0.4 * total, row["name"])
                self.assertGreaterEqual(foot + army.get("combat_unit_type_heavy_tank", 0), 0.5 * total, row["name"])

    def test_mistakes_in_a_fleet(self):
        fleet = self.ARMY | {"kind": "fleet", "men": "", "mix": "", "raised": "", "ships": "fleet_carrier=1;escort=12"}
        self.assertEqual([], self.people.force_problems(fleet))
        self.assertEqual({"ship_type_fleet_carrier": 1, "ship_type_asw_destroyer": 2}, self.people.fleet(fleet))
        for ships, said in (("carrier=1", "no kind of ship"), ("", "no ships")):
            self.assertTrue(any(said in line for line in self.people.force_problems(fleet | {"ships": ships})), ships)
        colombia = fleet | {"tag": "CLM", "base": next(iter(self.people.lands()["CLM"])), "ships": "fleet_carrier=1"}
        self.assertTrue(any("allows no ship" in line for line in self.people.force_problems(colombia)))

    def test_mistakes_in_ship_names(self):
        ship = {"tag": "FRA", "fleet": "French Navy", "kind": "battleship", "name": "Richelieu", "flagship": "yes"}
        other = ship | {"name": "Jean Bart"}
        for ships, said in (([ship], None), ([ship, other], "are named, but the fleet has 1"), ([ship, other], "2 flagships"),
                            ([ship, ship], "listed twice"), ([ship | {"fleet": "Navy"}], "no such fleet"),
                            ([ship | {"kind": "yacht"}], "'yacht' are named"),
                            ([ship | {"kind": "transport"}], "no type of ship that can be a flagship")):
            table = {}
            for row in ships:
                table.setdefault((row["tag"], row["fleet"]), []).append(row)
            with mock.patch.object(self.people, "ship_names", return_value=table):
                found = self.people.ship_name_problems()
            self.assertTrue(any(said in line for line in found) if said else not found, (said, found))

    def test_mistakes_in_ship_designs(self):
        for name, slot, module, said in (
                ("yacht", "guns", "utility_mod_sonar_suite", "no ship type"),
                ("ship_of_the_line", "armor", "ship_mod_ship_of_the_line_armor_light", "a first design already"),
                ("asw_destroyer", "guns", "utility_mod_sonar_suite", "takes no"),
                ("fleet_carrier", "utility_1", "utility_mod_surface_search_radar", "can build fleet_carrier but not")):
            with mock.patch.object(self.people, "ship_designs", return_value={name: {slot: module}}):
                self.assertTrue(any(said in line for line in self.people.design_problems()), said)

    def test_every_ship_of_the_table_is_written_once(self):
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common" / "history" / "military_formations").glob("*.txt"))
        written = sum(map(int, re.findall(r"ship = { type = ship_type:\w+ count = (\d+) }", text))) + text.count("create_ship = {")
        fleets = [row for g in self.people.GROUPS for row in self.people.build_nations.read_rows("forces", g) if row["kind"] == "fleet"]
        self.assertEqual(sum(sum(self.people.fleet(row).values()) for row in fleets), written)
        self.assertEqual(sum(map(len, self.people.ship_names().values())), text.count("create_ship = {"))

    def test_a_save_is_read_by_country_and_design(self):
        save = """
country_manager={
\tdatabase={
7={
\tdefinition="USA"
}
}
}
ship_templates_manager={
\tdatabase={
0={
\ttype=ship_type_super_dreadnought
\tcountry=7
\tordinal_number=1
\tversions={ 4 }
}
\t}
\tversions={
\t\tdatabase={
4={
\tinfo={
\t\tmodifications={ ship_mod_super_dreadnought_armor_medium utility_mod_range_finder }
\t}
}
}
}
}
ship_manager={
\tdatabase={
0=none
1={
\tname={
\t\tte_late_start_uss_missouri
\t}
\tversion=4
}
2={
\tversion=4
}
}
}
script_container_manager={
}
"""
        ships, names, designs = load_tool("read_fleets").read_fleets(save)
        self.assertEqual(({"USA": {"super_dreadnought #1": 2}}, {"USA": {"te_late_start_uss_missouri": 1}}), (ships, names))
        self.assertIn("utility_mod_range_finder", designs["USA"]["super_dreadnought #1"])

    def test_battalions_are_left_to_bring_their_own_barracks(self):
        for path in (MOD / "common" / "history" / "buildings").glob("*.txt"):
            self.assertNotIn("building_barrack", path.read_text(encoding="utf-8-sig"), path.name)

    def test_an_army_is_shared_out_whole(self):
        units = self.people.battalions(self.ARMY)
        self.assertEqual(100, sum(units.values()))
        self.assertEqual(75, sum(n for (state, _), n in units.items() if state == "OHIO"))
        self.assertEqual(20, sum(n for (_, unit), n in units.items() if "aircraft" in unit))


class CultureTest(unittest.TestCase):
    """The famous people, hosts, specialties and monuments of 1946, and each mistake a row can hold."""

    EINSTEIN = {"tag": "USA", "state": "NEW_JERSEY", "first": "Albert", "last": "Einstein", "job": "physicist", "since": "1905-11",
                "born": "1879.3.14", "female": "", "culture": "ashkenazi", "religion": "jewish", "ideology": "pacifist",
                "traits": "erudite;direct", "laureate": "1921", "note": ""}

    @classmethod
    def setUpClass(cls):
        cls.culture = load_tool("build_culture")
        read = {name: re.sub(r"#.*", "", (MOD / "common" / name).read_text(encoding="utf-8-sig")) for name in (
            "scripted_effects/te_late_start_culture.txt", "scripted_effects/te_late_start_culture_tables.txt",
            "on_actions/zz_te_late_start_culture_on_actions.txt")}
        cls.effects, cls.tables, cls.on_actions = read.values()

    def test_tables_have_no_problems(self):
        self.assertEqual([], self.culture.problems())

    def test_mistakes_in_a_luminary(self):
        self.assertEqual([], self.culture.luminary_problems(self.EINSTEIN))
        for column, value, said in (("state", "SVEALAND", "holds nothing"), ("job", "economist", "no job"), ("born", "1879", "is not a date"),
                                    ("since", "1946-01", "not a month before"), ("culture", "swiss", "no culture"),
                                    ("religion", "deist", "no religion"), ("ideology", "agrarian", "not a person's"),
                                    ("traits", "genius", "no trait"), ("laureate", "1950", "still to come")):
            found = self.culture.luminary_problems(self.EINSTEIN | {column: value})
            self.assertTrue(any(said in line for line in found), (column, found))
        champion = self.EINSTEIN | {"job": "athlete", "since": "1936-01"}
        self.assertTrue(any("retires" in line for line in self.culture.luminary_problems(champion)))

    def test_mistakes_in_specialties(self):
        for tag, chosen, said in (("ARA", "faith;art", "2 specialties in 1 slots"), ("BRZ", "music=0.4", "close music"),
                                  ("RUS", "faith", "close faith"), ("USA", "chess", "no specialty"), ("USA", "art=2", "not between")):
            found = self.culture.specialty_problems({"tag": tag, "specialties": chosen})
            self.assertTrue(any(said in line for line in found), (tag, found))

    def test_every_landmark_of_the_main_mod_is_accounted_for(self):
        self.assertGreater(len(self.culture.landmarks()), 90)
        self.assertGreater(len(self.culture.sites()), 45)
        keys = {row["key"]: row["place"] for row in self.culture.monuments()}
        self.assertLessEqual(set(self.culture.landmarks()) | set(self.culture.sites()), set(keys))
        placed = re.findall(r"gm_seed_landmark = \{ KEY = (\w+)", self.tables)
        self.assertEqual(len(placed), len(set(placed)))
        self.assertEqual({key for key, place in keys.items() if place == "stands"}, set(placed))

    def test_a_monument_to_a_fallen_order_starts_as_heritage(self):
        """The mark comes first: the seeding's own refresh would open a contest before any later line."""
        kept = {key for state, tag, key, where, who in re.findall(
            r"te_late_start_landmark_heritage = \{ STATE = (\w+) TAG = (\w+) \}\n"
            r"\tgm_seed_landmark = \{ KEY = (\w+) STATE = (\w+) TAG = (\w+) ", self.tables) if (state, tag) == (where, who)}
        self.assertEqual(self.tables.count("te_late_start_landmark_heritage = {"), len(kept))
        self.assertLessEqual({"alexander_column", "temple_of_heaven", "topkapi_palace", "lion_of_saint_mark"}, kept)
        self.assertFalse({"golestan_palace", "tomb_of_william_the_silent", "washington_monument", "parthenon"} & kept)

    def test_a_heritage_monument_stands_alone_in_its_state(self):
        rows = [*self.culture.monuments(), {**self.culture.monument("parthenon"), "key": "other", "state": "BEIJING", "tag": "CHI"}]
        with mock.patch.object(self.culture, "monuments", lambda: rows):
            self.assertTrue(any("temple_of_heaven: starts as heritage" in line for line in self.culture.monument_problems()))

    def test_the_monuments_check_names_the_part_that_failed(self):
        check = self.effects[self.effects.index("te_late_start_selfcheck_monuments = {"):]
        triggers = (MOD / "common" / "scripted_triggers" / "te_late_start_culture.txt").read_text(encoding="utf-8-sig")
        parts = re.findall(r"(?m)^(te_late_start_\w+) = \{", triggers)
        self.assertEqual(4, len(parts))
        for part in parts:
            self.assertRegex(check, rf"{part} = yes[\s\S]*{part} = no \}}\n\t\t\tdebug_log = \"TE_SELF_CHECK BROKEN late_start_monuments ")

    def test_the_main_mods_own_seeding_is_marked_as_done(self):
        history = (MOD / "common" / "history" / "extra_history.txt").read_text(encoding="utf-8-sig")
        for mark in ("gm_landmarks_seeded", "gm_landmarks_seeded_2"):
            self.assertIn(f"\tset_global_variable = {mark}\n", history)
            self.assertIn(f"remove_global_variable = {mark}\n", self.effects)

    def test_the_culture_effects_called_exist(self):
        effects = "".join(path.read_text(encoding="utf-8-sig") for folder in (REPO / "common", MOD / "common")
                          for kind in ("scripted_effects", "scripted_triggers") for path in (folder / kind).glob("*.txt"))
        made = set(re.findall(r"(?m)^(\w+) = \{", effects))
        script = self.effects + self.tables + self.on_actions
        called = set(re.findall(r"\b((?:te_late_start|te_we|te_lum|gm)_\w+) = (?:yes|\{ (?:TAG|KEY|STATE|K|CODE|LANDMARK|MONTH) )", script))
        self.assertGreater(len(called), 20)
        self.assertEqual(set(), called - made - {"te_late_start_culture"})

    def test_the_main_mods_effects_we_call_survive_its_deploy(self):
        """deploy.sh writes an effect with one caller into that caller, so its name is gone in the game."""
        gone = set(subprocess.run([sys.executable, "scripts/flatten_scripted_effects.py", "--names"], cwd=REPO, check=True,
                                  capture_output=True, text=True).stdout.split())
        self.assertGreater(len(gone), 500)
        for path in [*(MOD / "common").rglob("*.txt"), *(MOD / "events").rglob("*.txt")]:
            text = re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))
            self.assertEqual(set(), gone & set(re.findall(r"\b(\w+) = (?:yes|\{)", text)), path.name)

    def test_the_next_games_and_cup_fall_when_they_did(self):
        """A host's timer drops by one each monthly pulse, the first on February 1, 1946."""
        for event, year, month in (("games", 1948, 8), ("cup", 1950, 7)):
            timer = int(re.search(rf"E = {event} TIMER = (\d+)", self.effects)[1])
            self.assertEqual(year * 12 + month, self.culture.START + timer, event)
        prize = int(re.search(r"te_wp_timer value = (\d+)", self.effects)[1])
        self.assertEqual(1946 * 12 + 12, self.culture.START + prize)


class AlreadyInTheWorldTest(unittest.TestCase):
    """What the main mod would found, or see for the first time, though the world of 1946 had it already."""

    def test_hiroshima_was_the_first_nuclear_strike(self):
        """The main mod's strikes announce a first in history while the mark is missing, and its entry says that none ever fell."""
        history = (MOD / "common/history/extra_history.txt").read_text(encoding="utf-8-sig")
        self.assertIn("\tset_global_variable = { name = world_first_nuclear_weapon_used value = yes }\n", history)
        self.assertIn("\tset_global_variable = { name = nd_taboo_last_use_year value = 1945 }\n", history)
        strikes = (REPO / "common/scripted_effects/extra_effects.txt").read_text(encoding="utf-8-sig")
        self.assertIn("NOT = { has_global_variable = world_first_nuclear_weapon_used }", strikes)
        entry = (REPO / "common/customizable_localization/nuclear_program_custom_loc.txt").read_text(encoding="utf-8-sig")
        self.assertIn("has_global_variable = nd_taboo_last_use_year", entry)

    def test_the_world_court_comes_with_the_united_nations(self):
        """Whoever founds it: the Court is set where the founding members join, not where America founds."""
        pulse = (MOD / "common/on_actions/zz_te_late_start_on_actions.txt").read_text(encoding="utf-8-sig")
        joining = pulse[pulse.index("\nte_late_start_united_nations = {"):].split("limit = {\n\t\t\t\tgame_date < 1947.1.1\n\t\t\t\thas_global_variable = un_founded\n")[1]
        self.assertLess(joining.index("set_global_variable = un_agency_icj\n"), joining.index("te_late_start_join_un = {"))
        court = (REPO / "common/scripted_effects/un_justice_effects.txt").read_text(encoding="utf-8-sig")
        self.assertIn("set_global_variable = un_agency_icj\n", court)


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
        script = re.sub(r"\w*_variable\w* = {\s*name = \w+", "", self.events + self.effects)
        wanted = set(re.findall(r"\b(?:title|desc|flavor|name|custom_tooltip) = (te_late_start[\w.]+)", script))
        modifiers = {"te_late_start_army_overruled", "te_late_start_empty_farms", "te_late_start_newcomers_unhoused",
                     "te_late_start_price_controls", "te_late_start_pound_kept"}
        self.assertEqual(set(), {k for k in wanted | modifiers if f" {k}:" not in self.loc})

    def test_every_effect_and_trigger_called_exists(self):
        called = set(re.findall(r"\b(te_late_start_\w+) = (?:yes|{ TAG)", self.events + self.pulse + self.effects + self.triggers))
        self.assertEqual(set(), called - set(re.findall(r"^(te_late_start_\w+) = {", self.effects + self.triggers, re.M)))

    def test_investors_live_in_land_their_country_keeps(self):
        """East Bengal had a third of India's firms and its trade center, and Mozambique Portugal's: they left with the land."""
        files = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common" / "history" / "buildings").glob("*.txt"))
        for tag, seat in (("HND", "BOMBAY"), ("POR", "ESTREMADURA")):
            seats = set(re.findall(rf'"building_financial_district" country = "c:{tag}" levels = \d+ region = "STATE_(\w+)"', files))
            self.assertEqual(seats, {seat}, tag)

    def test_iran_answers_the_promise_of_northern_oil(self):
        """Only the bargain makes the promise, each answer settles it, and Moscow hears of each."""
        def event(n):
            return self.events.split(f"\nte_late_start.{n} = {{")[1].split("\n}")[0]
        promise = "set_global_variable = { name = te_late_start_north_oil value = 1 }"
        self.assertEqual(1, self.events.count(promise))
        self.assertIn(promise, event(1).split("name = te_late_start.1.e")[1].split("\n\t}")[0])
        self.assertEqual(2, event(1).count("te_late_start_leave_iran = yes"))
        self.assertRegex(self.pulse, r"te_late_start_north_oil_waits = yes[\s\S]{0,120}id = te_late_start\.36 ")
        answers = re.findall(r"te_late_start_north_oil value = (\d) \}\s+c:RUS \?= \{ trigger_event = \{ id = te_late_start\.(\d+)", event(36))
        self.assertEqual([("3", "37"), ("2", "38"), ("4", "37")], answers)
        fifties = (MOD / "events/te_ecw_fifties_events.txt").read_text(encoding="utf-8-sig")
        self.assertIn("te_late_start_close_northern_company = yes", fifties.split("\nte_ecw.76 = {")[1].split("\n}")[0])

    def test_trieste_keeps_its_garrison_until_the_question_returns(self):
        """Freed in 1947, the city had an uprising in 1951 that still stood in January 1956 (the long game D)."""
        first, second = (self.events.split(f"\nte_late_start.{n} = {{")[1].split("\n}")[0] for n in (3, 35))
        self.assertIn("set_global_variable = te_late_start_trieste_waits", first)
        self.assertNotIn("make_independent", first)
        self.assertIn("c:ITA = { annex = c:TRE }", second)
        self.assertRegex(self.pulse, r"has_global_variable = te_late_start_trieste_waits[\s\S]{0,400}id = te_late_start\.35 ")
        waits = self.triggers.split("te_awaits_scripted_settlement = {")[1]
        self.assertRegex(waits, r"te_late_start_trieste_waits\s+NOT = { has_global_variable = te_late_start_sent_35 }")

    def test_provinces_moved_by_an_event_are_in_their_state(self):
        owners = load_tool().ownership()
        for state, provinces in re.findall(r"s:STATE_(\w+) = {\s*set_owner_of_provinces = {[^}]*?provinces = { ([^}]*) }", self.effects):
            self.assertLessEqual(set(provinces.split()), set().union(*owners[state].values()), state)


class FormationsTest(unittest.TestCase):
    """The unions the AI has to wait for are copies of vanilla's, so a patch that changes vanilla's has to reach them."""

    def test_only_the_lines_for_the_ai_differ_from_vanilla(self):
        vanilla = json.loads((REPO / "vanilla_parsed" / "common" / "country_formation.json").read_text(encoding="utf-8"))
        parser = ParadoxFileParser()
        parser.parse_file(str(MOD / "common" / "country_formation" / "zz_te_late_start_formations.txt"))
        ours = json.loads(json.dumps(parser.data))
        for tag in ("GER", "ITA", "SCA", "YUG"):
            with self.subTest(tag):
                mine, theirs = dict(ours[tag][1]), dict(vanilla[tag][1])
                self.assertNotEqual(mine.pop("ai_will_do"), theirs.pop("ai_will_do"))
                candidate = mine["can_be_formation_candidate"][1]
                if tag == "SCA":
                    self.assertEqual(["=", "no"], candidate.pop("is_ai"))
                else:
                    self.assertEqual(["=", {"is_ai": ["=", "no"], "te_ai_may_found_unions": ["=", "yes"]}], candidate.pop("OR"))
                if tag == "GER":
                    self.assertEqual(["=", {"NOT": ["=", {"c:LUX": ["?=", "this"]}]}], mine.pop("potential"))
                    self.assertEqual(["=", {"has_modifier": ["=", "te_ls_occupation_statute"]}], candidate.pop("NOT"))
                if tag == "ITA":
                    self.assertEqual(["?=", "this"], mine["potential"][1]["NOR"][1].pop("c:TRE"))
                self.assertEqual(theirs, mine)


class YugoslavMergeTest(unittest.TestCase):
    """How long the Yugoslav merge takes from the start's own pops (docs/systems_method.md, "Yugoslavia")."""

    CORE = ("serb", "croat", "bosniak")
    SOURCES = 0.30  # Public Schools, Radio, Film and the first level of the Ministry of Culture

    @classmethod
    def setUpClass(cls):
        def read(path):
            return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))
        cls.pops = {}
        for state, owner, text in blocks("pops"):
            if owner == "YUG":
                for culture, size in re.findall(r"culture = (\w+)[^}]*size = (\d+)", text):
                    cls.pops[state, culture] = cls.pops.get((state, culture), 0) + int(size)
        cls.literacy = {state: float(re.search(r"LITERACY = ([\d.]+)", text)[1])
                        for state, owner, text in blocks("population") if owner == "YUG"}
        cls.homes = {}
        for path in (MOD / "common/history/states").glob("*.txt"):
            for part in re.split(r"^\ts:STATE_", read(path), flags=re.M)[1:]:
                for culture in re.findall(r"add_homeland = cu:(\w+)", part):
                    cls.homes.setdefault(culture, set()).add(part.split()[0])
        laws = read(REPO / "common/laws/extra_laws.txt")
        cls.law = {name: float(re.search(rf"^{name} = \{{.*?country_culture_merge_speed_mult = ([-\d.]+)", laws, re.M | re.S)[1])
                   for name in ("law_federal_system", "law_devolution", "law_multilingual_federalism")}
        cls.modifiers = read(MOD / "common/static_modifiers/te_late_start_modifiers.txt")
        cls.war = float(re.search(r"te_late_start_war_memories = \{[^}]*speed_mult = ([-\d.]+)", cls.modifiers)[1])
        cls.values = {k: float(v) for k, v in re.findall(
            r"^(te_cm_\w+) = ([\d.]+)", read(REPO / "common/script_values/te_culture_merge_values.txt"), re.M)}

    def years(self, speed, parts):
        """Years from January 1947 to the last switch. speed(t): the modifier, t years after January 1946."""
        v, pops, result, switched = self.values, {k: n for k, n in self.pops.items() if k[1] in parts}, {}, set()
        for t in range(1, 200):
            pace = v["te_cm_base_rate"] * (1 + v["te_cm_urban_weight"] * min(0.35, 0.12 + 0.006 * t))
            pace *= max(v["te_cm_speed_floor"], 1 + speed(t))
            for (state, culture), n in pops.items():
                part = pace * (v["te_cm_literacy_base"] + min(0.97, self.literacy[state] + 0.01 * t))
                part *= 1 if state in self.homes[culture] else v["te_cm_diaspora_factor"]
                pops[state, culture] -= n * part
                result[state] = result.get(state, 0) + n * part
            left = {c: sum(n for (s, _), n in pops.items() if s in self.homes[c]) for c in parts}
            won = {c: sum(result.get(s, 0) for s in self.homes[c]) for c in parts}
            for culture in [c for c in parts if c not in switched]:
                if won[culture] >= v["te_cm_switch_share"] * (won[culture] + left[culture]):
                    switched.add(culture)
                    for (state, other), n in pops.items():
                        if other == culture:
                            result[state] = result.get(state, 0) + n
                            pops[state, other] = 0
            if len(switched) == len(parts):
                return t
        raise AssertionError("never")

    def speed(self, laws, ministry=0.0):
        return lambda t: (self.SOURCES + 0.1 * (t >= 6) + self.war * max(0, 1 - t / 30)
                          + (sum(map(self.law.get, laws)) if t >= 4 else self.start) + ministry * (t >= 4))

    def test_the_first_generation_is_hard_and_a_player_can_shorten_it(self):
        self.start = self.law["law_federal_system"] + self.law["law_multilingual_federalism"]
        for parts in (self.CORE, self.CORE + ("slovene",)):
            as_it_starts = self.years(self.speed(("law_federal_system", "law_multilingual_federalism")), parts)
            unitary = self.years(self.speed(("law_multilingual_federalism",), 0.10), parts)
            one_nation = self.years(self.speed((), 0.10), parts)
            self.assertTrue(36 <= as_it_starts <= 48, as_it_starts)
            self.assertLess(unitary, as_it_starts - 5)
            self.assertTrue(20 <= one_nation < unitary, one_nation)

    def test_on_the_first_day_it_stays_clear_of_the_floor(self):
        first_day = 1 + self.SOURCES + self.law["law_federal_system"] + self.law["law_multilingual_federalism"] + self.war
        self.assertGreater(first_day, self.values["te_cm_speed_floor"])

    def test_the_memories_fade_over_thirty_years_and_a_civil_wars_winner_keeps_them(self):
        history = (MOD / "common/history/countries/zz_te_late_start_war_memories.txt").read_text(encoding="utf-8-sig")
        self.assertIn("add_modifier = { name = te_late_start_war_memories months = 360 is_decaying = yes }", history)
        self.assertIn("set_variable = { name = te_late_start_remembers_war value = 1 }", history)
        pulse = (MOD / "common/on_actions/zz_te_late_start_on_actions.txt").read_text(encoding="utf-8-sig")
        rungs = re.findall(r"game_date < (\d+)\.7\.1 \}\s+add_modifier = \{ name = te_late_start_war_memories months = (\d+) "
                           r"multiplier = ([\d.]+) is_decaying = yes", pulse)
        self.assertEqual(6, len(rungs))
        for year, months, strength in rungs:
            # A rung's middle is two and a half years before its end; the term then runs out in January 1976
            self.assertAlmostEqual(1976, int(year) - 2 + int(months) / 12, delta=0.6)
            self.assertAlmostEqual(int(months) / 360, float(strength), delta=0.01)


class SystemsTest(unittest.TestCase):
    """The main mod's empires, spies and expected living standards start as docs/systems_method.md says."""

    @classmethod
    def setUpClass(cls):
        def read(path):
            return re.sub(r"#.*", "", (MOD / "common" / path).read_text(encoding="utf-8-sig"))
        cls.effects = read("scripted_effects/te_late_start_systems.txt")
        cls.pulse = read("on_actions/zz_te_late_start_on_actions.txt")
        cls.values = read("script_values/te_late_start_expectations.txt")
        nations = load_tool("build_nations")
        cls.rows = {r["tag"]: r for p in (MOD / "data" / "nations").glob("*.csv") for r in load_tool().read_table(p)}
        cls.known = {tag: nations.nation_techs(row) for tag, row in cls.rows.items()}
        cls.laws = {tag: nations.nation_laws(row) for tag, row in cls.rows.items()}

    def test_laws_go_by_the_name_a_player_reads(self):
        """Forced Heirship is law_equal_inheritance and Capital Fleet law_professional_navy (docs/nations_method.md)."""
        def holders(law):
            return {tag for tag, laws in self.laws.items() if f"law_{law}" in laws.values()}
        self.assertEqual({"USA", "GBR", "FRA", "ARG", "BRZ", "CHL"}, holders("professional_navy"))
        self.assertEqual({"RUS"}, holders("jeune_ecole"))
        self.assertEqual({"JAP", "TNG"}, holders("primogeniture"))
        self.assertLessEqual({"USA", "GBR", "CAN", "MEX", "SIA", "LIB"}, holders("free_testation"))
        self.assertLessEqual({"FRA", "RUS", "EGY", "PER", "BRZ"}, holders("equal_inheritance"))
        inland = {"AFG", "AUS", "BHU", "BOL", "CZH", "ETH", "HUN", "LAO", "LUX", "MGL", "NEP", "PRG", "RHS", "SWI", "TIB"}
        self.assertLessEqual(inland, holders("merchant_navy"))

    def test_three_countries_have_their_standing(self):
        """The Soviet Union opens above Britain, and Italy below a major power (docs/systems_method.md, "Standing")."""
        history = (MOD / "common/history/countries/zz_te_late_start_standing.txt").read_text(encoding="utf-8-sig")
        modifiers = (MOD / "common/static_modifiers/te_late_start_modifiers.txt").read_text(encoding="utf-8-sig")
        given = dict(re.findall(r"c:(\w+) \?= \{ add_modifier = \{ name = (\w+) months", history))
        mult = {tag: float(re.search(rf"^{name} = \{{.*?country_prestige_mult = ([-\d.]+)", modifiers, re.M | re.S)[1])
                for tag, name in given.items()}
        self.assertEqual({"RUS", "GBR", "ITA"}, set(mult))
        # The first day of Jake's game of December 27, 2026: prestige, and what technology adds to it
        after = {tag: seen / (1 + tech) * (1 + tech + mult[tag])
                 for tag, seen, tech in (("RUS", 3548, 0.5), ("GBR", 3956, 0.5), ("ITA", 627, 0.3))}
        self.assertGreater(after["RUS"], 1.05 * after["GBR"])
        self.assertLess(after["ITA"], 0.9 * 576)  # a major power needs 2.5 times the average, and keeps its rank at 0.9 of that

    def test_a_lost_colony_and_suez_cost_prestige(self):
        """Ten colonies, each Britain's or a subject's on the first day in a part of half a million people or more, and each once.
        Suez costs more than any of them (docs/systems_method.md, "Standing")."""
        effects = (MOD / "common/scripted_effects/te_ls_standing.txt").read_text(encoding="utf-8-sig")
        watched = re.findall(r"te_ls_watch_colony = \{ LAND = STATE_(\w+) COLONY = (\w+) POINTS = (\d+) FRIENDLY = (\d+) \}", effects)
        self.assertEqual((10, 10), (len({land for land, *_ in watched}), len({name for _, name, *_ in watched})))
        states = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/states").glob("*.txt"))
        british = {"GBR", "HND", "BUR", "CEY", "SUD"}
        for land, name, points, friendly in watched:
            owners = re.findall(r"country = c:(\w+)", re.search(rf"\ts:STATE_{land} = \{{.*?\n\t\}}", states, re.S)[0])
            self.assertTrue(british & set(owners), name)
            self.assertLess(int(friendly), int(points), name)
        suez = (MOD / "events/te_meaf46_suez_events.txt").read_text(encoding="utf-8-sig")
        self.assertGreater(max(int(n) for n in re.findall(r"te_ls_pay_for_suez = \{ POINTS = (\d+) \}", suez)), max(int(p) for _, _, p, _ in watched))
        modifiers = (MOD / "common/static_modifiers/te_late_start_modifiers.txt").read_text(encoding="utf-8-sig")
        for name in ("te_late_start_empire_lost", "te_late_start_after_suez"):
            self.assertRegex(modifiers, rf"(?m)^{name} = \{{\n\ticon = \S+\n\tcountry_prestige_mult = -0\.01\n\}}")

    def test_the_plan_knows_what_each_building_costs(self):
        """Every building the plan can weigh it can also order, at the cost its definition has (docs/economy_method.md, "The plan")."""
        effects = (MOD / "common/scripted_effects/te_ls_plan.txt").read_text(encoding="utf-8-sig")
        values = (MOD / "common/script_values/te_ls_plan.txt").read_text(encoding="utf-8-sig")
        weighed = re.findall(r"te_ls_plan_weigh = \{ BUILDING = (\w+) \}", effects)
        self.assertEqual(weighed, re.findall(r"te_ls_plan_order_level = \{ BUILDING = (\w+) \}", effects))
        self.assertEqual(len(set(weighed)), len(weighed))
        said = {name: int(cost) for names, cost in re.findall(r"limit = \{\n((?:(?!limit).)*?)\n\t\t\}\n\t\tvalue = (\d+)", values, re.S)
                for name in re.findall(r"is_building_type = (\w+)", names)}
        self.assertLessEqual(set(said), set(weighed))
        classes = {"low": 200, "medium": 400, "high": 600, "very_high": 800, "super_high": 2000}
        vanilla = json.loads((REPO / "vanilla_parsed/common/buildings.json").read_text(encoding="utf-8"))
        mod = "\n".join(p.read_text(encoding="utf-8-sig") for p in sorted((REPO / "common/buildings").glob("*.txt")))
        for name in weighed:
            blocks = re.findall(rf"^(?:\w+:)?{name} = \{{\n(.*?)^\}}", mod, re.M | re.S)
            ours = re.search(r"^\trequired_construction = construction_cost_(\w+)", "".join(blocks), re.M)
            cost = ours[1] if ours else vanilla[name][1]["required_construction"][1].removeprefix("construction_cost_")
            with self.subTest(name):
                self.assertEqual(classes[cost], said.get(name, 600))

    def test_the_soviet_bonus_fades_before_it_would_end(self):
        """Given for 120 months on January 1, 1946, it must still be there on the pulse that puts the fading one in its place."""
        effects = (MOD / "common/scripted_effects/te_ls_standing.txt").read_text(encoding="utf-8-sig")
        self.assertIn("game_date >= 1955.12.1\n", effects)
        self.assertLess(effects.index("remove_modifier = te_late_start_took_berlin"),
                        effects.index("add_modifier = { name = te_late_start_took_berlin months = 120 is_decaying = yes }"))

    def test_british_building_licenses_end_in_november_1954(self):
        """Whole to 1951, then fading over what is left of their months (docs/economy_method.md, "British building licenses")."""
        history = (MOD / "common/history/countries/zz_te_late_start_licenses.txt").read_text(encoding="utf-8-sig")
        effects = (MOD / "common/scripted_effects/te_ls_licenses.txt").read_text(encoding="utf-8-sig")
        whole = int(re.search(r"te_late_start_building_licenses months = (\d+) \}", history)[1])
        fading = int(re.search(r"te_late_start_building_licenses months = (\d+) is_decaying = yes", effects)[1])
        november_1954 = (1954 - 1946) * 12 + 10
        self.assertEqual(whole, november_1954)
        self.assertIn("game_date >= 1951.1.1\n", effects)
        self.assertEqual((1951 - 1946) * 12 + fading, november_1954)
        self.assertLess(effects.rindex("remove_modifier = te_late_start_building_licenses"),
                        effects.index("add_modifier = { name = te_late_start_building_licenses"))

    def test_rebellions_under_way_have_their_movement_and_land(self):
        """Each rebel movement is made on day one and seated in February, on land the country holds."""
        begun = re.findall(r"te_late_start_rebellion_of = \{ TAG = (\w+) CULTURE = (\w+) STATE = STATE_(\w+)", self.effects)
        made = re.findall(r"te_late_start_rebel_people = \{ TAG = (\w+) CULTURE = (\w+)", self.effects)
        self.assertEqual([("RUS", "ukrainian"), ("RUS", "lithuanian")], made)
        self.assertEqual(made, [(tag, culture) for tag, culture, _ in begun])
        lands = load_tool("build_people").lands()
        for tag, state in [(tag, state) for tag, _, state in begun] + [("POL", "LESSER_POLAND")]:
            self.assertIn(state, lands[tag])
        self.assertIn("te_late_start_rebel_movements = yes", self.pulse)
        self.assertRegex(self.pulse, r"limit = \{ te_reb_on = yes \}\s+te_late_start_rebellions_begin = yes")
        # the main mod sends a movement home after six calm months, and these start calm
        self.assertEqual(["-24", "-24", "-12"], re.findall(r"ANGER = \d+ CALM = (-\d+)", self.effects))
        main = (REPO / "common/scripted_effects/te_rebellion_effects.txt").read_text(encoding="utf-8-sig")
        self.assertIn("var:te_reb_calm >= 6", main)
        self.assertIn("te_late_start_check_rebellions_last = yes", self.pulse)
        states = {f"STATE_{s}" for held in lands.values() for s in held}
        told = set(re.findall(r"te_late_start_told_here = \{ STATE = (\w+)", self.effects))
        self.assertEqual(10, len(told))
        self.assertEqual(set(), told - states)

    def test_the_start_date_file_has_every_trigger_of_the_file_it_replaces(self):
        path = "common/scripted_triggers/te_start_date_triggers.txt"
        main, ours = ((root / path).read_text(encoding="utf-8-sig") for root in (REPO, MOD))
        names = re.findall(r"^(\w+) = \{", main, re.M)
        self.assertIn("te_awaits_scripted_settlement", names)
        self.assertEqual(names, re.findall(r"^(\w+) = \{", ours, re.M))

    def test_plans_to_dominate_are_dropped_too(self):
        """The Soviet Union attacked Sweden in April 1952 to make it a protectorate."""
        text = (MOD / "common/scripted_effects/te_late_start_conquest.txt").read_text(encoding="utf-8-sig")
        for goal in ("conquer", "dominate"):
            self.assertIn(f"has_secret_goal = {{ who = scope:te_late_start_prey secret_goal = {goal} }}", text)

    def test_controls_keep_dear_money_from_starving_lending(self):
        """Britain's fixed 2% sent its prices down 10% a year from 1949 to 1955."""
        text = (MOD / "common/scripted_effects/te_late_start_money.txt").read_text(encoding="utf-8-sig")
        hold, end = (text.split(f"\n{name} = {{")[1].split("\n}")[0]
                     for name in ("te_late_start_hold_money", "te_late_start_end_controls"))
        self.assertIn("var:te_mon_stance_gap > 0", hold)
        self.assertIn("name = te_basket_avg value = var:te_basket_index", hold)
        self.assertIn("var:te_inflation_core < 0", end)

    def test_a_players_bank_is_held_and_settled_like_an_ais(self):
        """Players opened with the rate in hand: one left at its low 1946 figure brings crash after crash."""
        text = re.sub(r"#.*", "", (MOD / "common/scripted_effects/te_late_start_money.txt").read_text(encoding="utf-8-sig"))
        self.assertNotIn("te_mon_delegated", text)
        hold, end = (text.split(f"\n{name} = {{")[1].split("\n}")[0]
                     for name in ("te_late_start_hold_money", "te_late_start_end_controls"))
        self.assertNotIn("is_player", hold)
        self.assertEqual(2, hold.count("te_late_start_rate_by_hand = no"))
        self.assertEqual(2, end.count("var:te_late_start_controls_end = 1\n\t\t\tte_late_start_rate_by_hand = no"))
        main = (REPO / "common/scripted_effects/te_monetary_effects.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(main, r"NOT = \{ has_variable = te_mon_delegated \} \}\s+set_variable = \{ name = te_mon_delegated value = 1 \}")

    def test_one_party_rulers_stand_no_early_vote(self):
        """A campaign seated another ruler in place of each of these in the long test games."""
        for tag, year in {"RUS": 1954, "MGL": 1954, "CHI": 1954, "YUG": 1953, "DOM": 1952, "TUR": 1950}.items():
            self.assertGreaterEqual(int(self.rows[tag]["election"].split(".")[0]), year, tag)

    def test_wars_our_events_offer_respect_a_renunciation(self):
        """create_diplomatic_play asks no rule, so a country bound by Renunciation of War must not see the option. China's and
        Vietnam's wars are over their own country, so they don't ask."""
        for file, options in {
            "te_ecw_events": ["te_ecw.26.b"], "te_ecw_quarrels_events": ["te_ecw.33.c"], "te_ecw_korea_events": ["te_ecw.53.a"],
            "te_meaf46_palestine_events": ["te_meaf46.1.a"],
            "te_asia46_india_events": ["te_asia46.20.c", "te_asia46.21.c", "te_asia46.31.b", "te_asia46.33.c"],
        }.items():
            text = (MOD / f"events/{file}.txt").read_text(encoding="utf-8-sig")
            for option in options:
                body = text.split(f"\t\tname = {option}\n")[1].split("\n\t}")[0]
                self.assertRegex(body, r"^\t\ttrigger = \{\s+te_has_renounced_plays = no", option)

    def test_superpowers_go_home_from_other_peoples_civil_wars(self):
        """America and the Soviet Union fought over Yugoslavia's civil war from July 1949 to May 1950."""
        text = (MOD / "common/scripted_effects/te_late_start_conquest.txt").read_text(encoding="utf-8-sig")
        effect = text.split("te_late_start_keep_superpowers_apart = {")[1]
        self.assertEqual({"dp_revolution", "dp_secession"}, set(re.findall(r"is_diplomatic_play_type = (\w+)", effect)))
        for side in ("initiator", "target"):
            self.assertIn(f"te_late_start_backers_go_home = {{ SIDE = {side} }}", effect)
        pulse = (MOD / "common/on_actions/zz_te_late_start_on_actions.txt").read_text(encoding="utf-8-sig")
        quiet = pulse.split("te_late_start_quiet_borders = {")[1].split("\n}")[0]
        self.assertIn("te_late_start_keep_superpowers_apart = yes", quiet)

    def test_wars_of_this_mod_are_not_among_the_conquests_dropped(self):
        def read(path):
            return re.sub(r"#.*", "", (MOD / path).read_text(encoding="utf-8-sig"))
        may_fight = re.findall(r"te_late_start_both_among = { A = (\w+) B = (\w+) }",
                               read("common/scripted_triggers/te_late_start_triggers.txt"))
        for pair in [("CHI", "PCN"), ("NKO", "SKO"), ("FRA", "VNM"), ("HND", "PAK"), ("PER", "AZB")]:
            self.assertIn(pair, may_fight)
        event = read("events/te_late_start_events.txt").split("te_late_start.32 = {")[1]
        hurried = set(re.findall(r"is_diplomatic_play_type = (dp_\w+)", event.split("set_war = yes")[0]))
        openers = {m[1] for name in ("te_late_start_china", "te_ecw_korea_effects", "te_vietnam_effects")
                   for m in re.finditer(r"type = (dp_\w+).*?te_late_start\.32 days = 1",
                                        read(f"common/scripted_effects/{name}.txt"), re.S)}
        self.assertEqual(hurried, openers)

    def test_replaced_vanilla_events_are_read_after_vanillas(self):
        """The game keeps the copy it reads last: a folder's files come before those beside it, and those run from Z to A."""
        stubs = [p for p in (MOD / "events").rglob("*.txt") if "retired_events" in p.name]
        self.assertEqual([MOD / "events/00_te_late_start_retired_events.txt"], stubs)
        self.assertEqual(32, stubs[0].read_text(encoding="utf-8-sig").count("always = no"))

    def test_remembered_living_standards_follow_the_incomes(self):
        with (MOD / "data" / "prewar_incomes.csv").open(encoding="utf-8") as f:
            wanted = {r["tag"]: round(0.6 * 17 * math.log(float(r["income_1938"]) / float(r["income_after"])) / math.log(23), 1)
                      for r in csv.DictReader(f)}
        found = re.findall(r"limit = { c:(\w+) \?= this }\s*add = ([\d.]+)", self.values)
        self.assertEqual(wanted, {tag: float(amount) for tag, amount in found})
        self.assertLessEqual(set(wanted), set(self.rows))

    def test_empires_given_a_stability_have_the_entrys_technology(self):
        shaken = set(re.findall(r"te_late_start_shake_empire = { TAG = (\w+)", self.pulse))
        self.assertEqual({"GBR", "FRA", "NET"}, shaken)
        self.assertEqual(shaken | {"USA"}, {tag for tag, known in self.known.items() if "decolonization" in known})

    def test_the_peoples_of_frances_colonies_open_lower(self):
        """Not those of the four old colonies, citizens since 1848; docs/systems_method.md, "The peoples of France's colonies"."""
        start = re.search(r"te_late_start_colonial_peoples_start = (-?\d+)",
                          (MOD / "common/script_values/te_late_start_values.txt").read_text(encoding="utf-8-sig"))
        self.assertEqual("-15", start[1])
        body = re.search(r"^te_late_start_colonial_peoples = \{(.*?)^\}", self.effects, re.M | re.S)[1]
        self.assertEqual({"WEST_INDIES", "GUAYANA", "INDIAN_OCEAN_TERRITORY"}, set(re.findall(r"state_region = s:STATE_(\w+)", body)))
        opening = self.pulse[self.pulse.index("te_late_start_selfcheck_start = {"):self.pulse.index("te_late_start_selfcheck_month = {")]
        self.assertIn("te_late_start_colonial_peoples = yes", opening)
        self.assertIn("te_late_start_check_colonial_peoples = yes", self.pulse)
        # It takes back what separation of church and state gives, so France has that law and the other empires don't
        separated = {tag for tag in ("FRA", "GBR", "NET", "BEL") if "law_total_separation" in self.laws[tag].values()}
        self.assertEqual({"FRA"}, separated)

    def test_every_service_with_a_network_has_its_law(self):
        services = set(re.findall(r"te_late_start_(?:plant_network|train_spies) = { TAG = (\w+)", self.effects))
        targets = set(re.findall(r"te_late_start_plant_network = { TAG = \w+ TARGET = (\w+)", self.effects))
        self.assertLessEqual(services | targets, set(self.rows))
        for tag in services:
            self.assertIn("law_ministry_of_intelligence_and_security", self.laws[tag].values(), tag)

    def test_the_rocket_head_start_meets_the_technologys_requirements(self):
        for tag in re.findall(r"c:(\w+) \?= { te_late_start_learn_guidance", self.effects):
            self.assertLessEqual({"rocketry", "radar"}, self.known[tag], tag)
            self.assertNotIn("inertial_navigation_systems", self.known[tag], tag)
        for zone in ("GUS", "GUK", "GFR", "GSV"):
            self.assertNotIn("rocketry", self.known[zone], zone)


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


class ScriptTest(unittest.TestCase):
    """What the game refused as it loaded the sixteenth test game, and says only in its log."""

    @classmethod
    def setUpClass(cls):
        files = [*(MOD / "common").rglob("*.txt"), *(MOD / "events").glob("*.txt")]
        cls.text = {f.name: re.sub(r"#.*", "", f.read_text(encoding="utf-8-sig")) for f in files}

    def test_modifiers_given_by_name_exist(self):
        """A parameter hides the name from the engine's own check: the first Asian events gave one that nobody had made."""
        def text(root: Path, pattern: str) -> str:
            return "\n".join(f.read_text(encoding="utf-8-sig") for f in sorted(root.glob(pattern)))
        made = {name for root in (MOD, MOD.parents[1])
                for name in re.findall(r"^(\w+) = \{", text(root, "common/static_modifiers/*.txt"), re.M)}
        given = set(re.findall(r"\bMODIFIER = (\w+)", text(MOD, "events/*.txt") + text(MOD, "common/**/*.txt")))
        self.assertTrue(given)
        self.assertEqual(set(), given - made)

    def test_geographic_regions_exist(self):
        known = set(json.loads((REPO / "vanilla_parsed" / "localization_english.json").read_text(encoding="utf-8")))
        for path in (REPO / "common" / "geographic_regions").glob("*.txt"):
            known |= set(re.findall(r"^(geographic_region_\w+)", path.read_text(encoding="utf-8-sig"), re.M))
        for name, text in self.text.items():
            self.assertEqual(set(), set(re.findall(r"\bgeographic_region_\w+", text)) - known, name)

    def test_every_country_has_an_intro_of_its_own(self):
        """The country selection screen shows vanilla's paragraph about 1836 for a tag that has none here."""
        path = MOD / "localization" / "english" / "replace" / "te_late_start_country_intros_l_english.yml"
        text = path.read_text(encoding="utf-8-sig")
        intros = dict(re.findall(r'^ (\w+)_FLAVOR_TEXT: "(.+)"$', text, re.M))
        self.assertEqual(len(re.findall(r"_FLAVOR_TEXT:", text)), len(intros))
        owners = set()
        for table in (MOD / "data" / "states").glob("*.csv"):
            with table.open(encoding="utf-8-sig", newline="") as handle:
                for row in csv.DictReader(handle):
                    parts = [row["owner"], *(part.rsplit(">", 1)[1] for part in row["splits"].split(";") if ">" in part)]
                    owners.update(part.strip().strip("*") for part in parts)
        self.assertGreater(len(owners), 90)
        self.assertEqual(owners | {"GENERIC"}, set(intros))

    def test_no_dollar_sign_in_the_text(self):
        """The game reads one as the start of $another_key$."""
        for path in (MOD / "localization" / "english").glob("*.yml"):
            for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
                self.assertNotIn("$", re.sub(r"\$[A-Za-z_][\w|+=%-]*\$", "", line), f"{path.name}:{number}")

    def test_each_sent_flag_is_set_in_one_place(self):
        """The loan to Britain shared its flag with the transfers of Germans, which set it first, so it was never offered."""
        found = re.findall(r"set_global_variable = (?:\{ name = )?(\w+_sent_\w+)", "\n".join(self.text.values()))
        self.assertGreater(len(found), 10)
        self.assertEqual(set(), {name for name in found if found.count(name) > 1})

    def test_a_refused_question_comes_back_once(self):
        """Each caller of te_late_start_ask_once_more names a flag and a wait that the question's own pulse reads."""
        script = "\n".join(self.text.values())
        calls = re.findall(r"te_late_start_ask_once_more = \{ WHAT = (\w+) SENT = (\w+) \}", script)
        self.assertEqual(["bonn", "canal_base", "gold", "korea", "nato", "north", "palestine", "zones"], sorted(what for what, _ in calls))
        # A button may bring a question back sooner (te_meaf46_raid_button)
        pulses = "\n".join(text for name, text in self.text.items() if "_buttons" not in str(name))
        for what, sent in calls:
            with self.subTest(what):
                # One limit block tests both the flag and the two years
                limits = [block for block in pulses.split("limit = {") if f"NOT = {{ has_global_variable = {sent} }}" in block]
                self.assertEqual(1, len(limits))
                before = limits[0].split(f"set_global_variable = {sent}\n")[0]
                self.assertIn(f"NOT = {{ has_global_variable = te_late_start_later_{what} }}", before)
                # The event has a second text
                self.assertIn(f"trigger = {{ has_global_variable = te_late_start_refused_{what} }}", script)

    def test_a_still_front_ends_no_war(self):
        """War support drains by itself, so each of these sides wins some back in its war's own month."""
        effects = MOD / "common" / "scripted_effects"
        for name, month, hold in (
            ("te_vietnam_effects.txt", "te_vietnam_war_month", "te_vietnam_hills_hold"),
            ("te_vietnam_effects.txt", "te_vietnam_war_month", "te_vietnam_paris_holds"),
            ("te_meaf46_effects.txt", "te_meaf46_war_month", "te_meaf46_israel_holds"),
        ):
            with self.subTest(hold):
                text = (effects / name).read_text(encoding="utf-8-sig")
                body = text.split(f"\n{month} = {{")[1].split("\n}")[0]
                self.assertIn(f"{hold} = yes", body)
                self.assertIn("add_war_war_support", text.split(f"\n{hold} = {{")[1].split("\n}")[0])

    def test_relations_are_not_read_through_a_tag(self):
        for name, text in self.text.items():
            self.assertNotRegex(text, r"relations:c:", f"{name}: write c:TAG ?= {{ relations:root ... }}")

    def test_visible_outcomes_have_a_color(self):
        for name, text in self.text.items():
            for outcome in re.findall(r"\n\toutcome = \{\n(.*?)\n\t\}", text, re.S):
                self.assertTrue("color = " in outcome or "hidden" in outcome, f"{name}: {outcome[:80]}")


class PartyRuleTest(unittest.TestCase):
    """Communist parties in power want to rule alone (docs/nations_method.md, "Communist parties in power")."""

    COOPERATIVES = "law_cooperative_ownership"
    VETOED = {COOPERATIVES: "te_late_start_keeps_the_plan", "law_protected_speech": "te_late_start_party_is_firm",
              **dict.fromkeys(("law_right_of_assembly", "law_labour_suffrage", "law_universal_suffrage", "law_census_voting",
                               "law_wealth_voting", "law_landed_voting"), "te_late_start_party_is_firm"),
              **dict.fromkeys(("law_state_eugenics_program", "law_feudal_contracts"), "te_ecw_is_communist"),
              "law_communal_child_rearing": "te_late_start_stalin_rules",
              **dict.fromkeys(("law_interventionism", "law_laissez_faire"), "te_ecw_zone_keeps_its_plan")}

    @staticmethod
    def leaders() -> list[dict[str, str]]:
        found = []
        for name in ("europe", "east_asia"):
            with (MOD / f"data/leaders/{name}.csv").open(encoding="utf-8", newline="") as table:
                found += csv.DictReader(table)
        return found

    def test_the_heads_of_ruling_parties_want_single_party_rule(self):
        leaders = self.leaders()
        self.assertEqual([], [r["last"] for r in leaders if r["tag"] == "RUS" and r["ideology"] == "communist_leader"])
        party = {"RUS", "YUG", "ALB", "MGL", "PCN"}
        rulers = {r["tag"]: r["ideology"] for r in leaders if r["tag"] in party and "ruler" in r["roles"].split(";")}
        self.assertEqual({tag: "vanguardist" for tag in party}, rulers)

    def test_vanilla_still_has_the_views_this_rests_on(self):
        ideologies = json.loads((REPO / "vanilla_parsed/common/ideologies.json").read_text(encoding="utf-8"))
        power = {name: ideologies[f"ideology_{name}"][1]["lawgroup_distribution_of_power"][1]
                 for name in ("communist_leader", "vanguardist")}
        self.assertEqual("disapprove", power["communist_leader"]["law_single_party_state"][1])
        self.assertEqual("strongly_approve", power["vanguardist"]["law_single_party_state"][1])

    def test_the_veto_replaces_no_other(self):
        """INJECT would take the place of an ai_will_do that vanilla or the main mod has."""
        laws = json.loads((REPO / "vanilla_parsed/common/laws.json").read_text(encoding="utf-8"))
        ours = (MOD / "common/laws/zz_te_late_start_laws.txt").read_text(encoding="utf-8-sig")
        texts = {path.name: path.read_text(encoding="utf-8-sig") for path in (REPO / "common/laws").glob("*.txt")}
        self.assertEqual(set(self.VETOED), set(re.findall(r"^INJECT:(\w+) = \{", ours, re.M)))
        for law, trigger in self.VETOED.items():
            with self.subTest(law):
                self.assertIn(f"INJECT:{law} = {{\n\tai_will_do = {{\n\t\tNOT = {{ {trigger} = yes }}\n", ours)
                self.assertNotIn("ai_will_do", laws[law][1] if law in laws else [])
                self.assertTrue(law in laws or any(re.search(rf"^{law} = \{{", text, re.M) for text in texts.values()))
                for name, text in texts.items():
                    self.assertNotIn(f"\nREPLACE:{law} = {{", text, name)      # a REPLACE anywhere would drop the INJECT
                    for held in re.findall(rf"^(?:\w+:)?{law} = \{{.*?^\}}", text, re.S | re.M):
                        self.assertNotIn("ai_will_do", held, name)

    def test_vanilla_still_has_the_views_that_free_speech(self):
        """The unions want it, the Nomenklatura doesn't, and a Vanguardist has no view that would stop the AI."""
        ideologies = json.loads((REPO / "vanilla_parsed/common/ideologies.json").read_text(encoding="utf-8"))
        speech = {name: ideologies[f"ideology_{name}"][1].get("lawgroup_free_speech") for name in ("egalitarian", "managerial", "vanguardist")}
        self.assertEqual("strongly_approve", speech["egalitarian"][1]["law_protected_speech"][1])
        self.assertEqual("strongly_disapprove", speech["managerial"][1]["law_protected_speech"][1])
        self.assertIsNone(speech["vanguardist"])

    def test_an_heir_keeps_his_own_views(self):
        """The party's rule for new leaders runs as he takes the group, so the mark comes first."""
        effects = (MOD / "common/scripted_effects/te_ecw_fifties_effects.txt").read_text(encoding="utf-8-sig")
        seat = effects.split("te_ecw_seat_heir = {")[1].split("\n}")[0]
        self.assertLess(seat.index("set_variable = te_late_start_own_views"), seat.index("set_as_interest_group_leader = yes"))
        actions = (MOD / "common/on_actions/zz_te_late_start_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertIn("NOT = { has_variable = te_late_start_own_views }", actions.split("\nte_late_start_party_appoints = {")[1].split("\n}")[0])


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
