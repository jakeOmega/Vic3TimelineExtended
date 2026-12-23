"""The 1946 start's map tables cover the whole map and its game files are up to date. No game install needed."""

import csv
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"


def load_tool():
    spec = importlib.util.spec_from_file_location("late_start_build_map", MOD / "tools" / "build_map.py")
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
        outputs = self.build.outputs()
        for path, text in outputs.items():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), f"{path.name}: run build_map.py")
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


if __name__ == "__main__":
    unittest.main()
