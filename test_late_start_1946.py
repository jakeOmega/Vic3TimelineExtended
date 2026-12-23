"""The 1946 start's map and nation tables hold together and its game files are up to date. No game install needed."""

import csv
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"


def load_tool(name: str = "build_map"):
    spec = importlib.util.spec_from_file_location(f"late_start_{name}", MOD / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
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
        outputs = self.build.outputs() | load_tool("build_nations").outputs()
        for path, text in outputs.items():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), f"{path.name}: run its tool in tools/")
        for folder in ("common/history", "common/country_definitions", "localization"):
            for path in (MOD / folder).rglob("*.*"):
                self.assertIn(path, outputs, "nothing writes this file")

    def test_vanilla_history_is_dropped_where_ours_replaces_it(self):
        metadata = json.loads((MOD / ".metadata" / "metadata.json").read_text(encoding="utf-8"))
        folders = {f"common/history/{path.name}" for path in (MOD / "common" / "history").iterdir()}
        self.assertEqual(folders, set(metadata["game_custom_data"]["replace_paths"]))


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


class NationsTest(unittest.TestCase):
    """What a country starts with follows from its row, and each mistake in a row is reported."""

    USA = {"tag": "USA", "profile": "western_democracy", "laws": "", "production": "6", "military": "6",
           "society": "6", "techs": "", "ruling": "trade_unions", "election": "1948.11.2", "sources": "", "note": ""}

    @classmethod
    def setUpClass(cls):
        cls.nations = load_tool("build_nations")

    def problems_with(self, **values: str) -> list[str]:
        return self.nations.nation_problems(self.USA | values)

    def assert_reported(self, found: list[str], text: str):
        self.assertTrue(any(text in line for line in found), found)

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
