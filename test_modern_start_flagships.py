"""companions/modern_start_2026: the company flagships standing in 2026 fit their table, the map and the main mod."""
import importlib
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"


def load_tool():
    """build_flagships and the tools it imports, leaving none of them behind: the 1946 start has tools of the same names."""
    before, path = dict(sys.modules), list(sys.path)
    folders = [str(p) for p in (REPO / "companions").glob("*/tools")]
    for name, module in before.items():
        if str(getattr(module, "__file__", None) or "").startswith(tuple(folders)):
            del sys.modules[name]
    sys.path.insert(0, str(MOD / "tools"))
    try:
        return importlib.import_module("build_flagships")
    finally:
        for name, module in list(sys.modules.items()):
            if str(getattr(module, "__file__", None) or "").startswith(tuple(folders)):
                del sys.modules[name]
        sys.modules.update(before)
        sys.path[:] = path


tool = load_tool()


def read(path):
    return re.sub(r"#.*", "", (MOD / path).read_text(encoding="utf-8-sig"))


class ModernStartFlagshipsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.history = read("common/history/buildings/te_modern_start_flagships.txt")
        cls.checks = read("common/on_actions/zz_te_modern_start_flagships_on_actions.txt")

    def test_the_table_has_no_problems_and_files_match(self):
        self.assertEqual([], tool.problems())
        for path, text in tool.outputs().items():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), path.name)

    def test_each_flagship_belongs_to_a_company_founded_in_that_country(self):
        placed = re.findall(r'region_state:(\w+) = {\s+create_building = {\s+building = "(\w+)"\s+'
                            r'add_ownership = { company = { type = company_(\w+) country = "c:(\w+)" levels = 1 } }', self.history)
        self.assertEqual(self.history.count("create_building"), len(placed))
        self.assertEqual(len(placed), len({building for _, building, _, _ in placed}))
        for land, building, company, owner in placed:
            self.assertEqual((land, land), (owner, tool.founded()[company]), building)

    def test_every_flagship_placed_is_checked(self):
        placed = set(re.findall(r'building = "(\w+)"', self.history))
        self.assertEqual(placed, set(re.findall(r"has_building = (\w+)", self.checks)))
        self.assertIn(f"all {len(placed)} stand", self.checks)

    def test_flagships_need_no_technology(self):
        """The game builds nothing from history whose technology the owner lacks."""
        buildings = tool.blocks("buildings/company_buildings.txt")
        for row in tool.standing():
            self.assertNotIn("unlocking_technologies", buildings[tool.flagships()[row["company"]][0]], row["company"])

    def test_a_wrong_row_is_reported(self):
        apple = next(r for r in tool.rows() if r["company"] == "apple")
        others = [r for r in tool.rows() if r is not apple]
        for changed, said in ((others, "say whether the flagship of apple stands"), ([*others, apple, apple], "apple is listed twice"),
                              ([*others, apple | {"state": "BAVARIA"}], "USA holds nothing in BAVARIA"),
                              ([*others, apple | {"stands": "no"}], "apple has a state if its flagship stands"),
                              ([*others, apple | {"company": "no_such"}], "no_such has no flagship")):
            with mock.patch.object(tool, "rows", lambda changed=changed: changed):
                self.assertTrue(any(said in line for line in tool.problems()), said)


if __name__ == "__main__":
    unittest.main()
