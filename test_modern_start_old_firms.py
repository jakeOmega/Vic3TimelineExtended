"""companions/modern_start_2026: the large old companies have their own bonus from the first day, and lose it by its causes only."""
import importlib
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"


def load_tool():
    """build_old_firms and the tools it imports, leaving none of them behind: the 1946 start has tools of the same names."""
    before, path = dict(sys.modules), list(sys.path)
    folders = tuple(str(p) for p in (REPO / "companions").glob("*/tools"))
    for name, module in before.items():
        if str(getattr(module, "__file__", None) or "").startswith(folders):
            del sys.modules[name]
    sys.path.insert(0, str(MOD / "tools"))
    try:
        return importlib.import_module("build_old_firms")
    finally:
        for name, module in list(sys.modules.items()):
            if str(getattr(module, "__file__", None) or "").startswith(folders):
                del sys.modules[name]
        sys.modules.update(before)
        sys.path[:] = path


tool = load_tool()


def read(path):
    return re.sub(r"#.*", "", (MOD / path).read_text(encoding="utf-8-sig"))


class ModernStartOldFirmsTest(unittest.TestCase):
    def test_the_table_has_no_problems_and_files_match(self):
        self.assertEqual([], tool.problems() + tool.size_problems())
        for path, text in tool.outputs().items():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), path.name)

    def test_each_modifier_is_the_company_s_own_bonus(self):
        """Read from the written file, so that a change to a company in the main mod shows here."""
        written = {m[1]: m[2] for m in re.finditer(r"^te_modern_start_old_firm_(\w+) = \{(.*?)^\}",
                                                   read("common/static_modifiers/te_modern_start_old_firms.txt"), re.M | re.S)}
        self.assertEqual(set(tool.thriving()), set(written))
        for company, text in written.items():
            given = {k: tool.amount(v) for k, v in re.findall(r"(\w+) = (-?[\w.]+)$", text, re.M)}
            self.assertEqual(tool.bonuses()[company], given, company)

    def test_what_the_main_mod_adds_to_a_vanilla_company_counts(self):
        google, ford = tool.bonuses()["google"], tool.bonuses()["ford_motor"]
        self.assertEqual(0.2, google["goods_output_digital_assets_mult"])
        self.assertEqual(0.15, ford["building_motor_industry_throughput_add"])
        self.assertTrue(any(k.startswith("state_building_ford") for k in ford))

    def test_bonuses_of_one_country_add_up(self):
        self.assertAlmostEqual(0.45, tool.given()["USA"]["goods_output_digital_assets_mult"])

    def test_the_stand_in_ends_by_its_causes_only(self):
        month = read("common/scripted_effects/te_modern_start_old_firms.txt").split("te_modern_start_old_firm_month = {")[1]
        self.assertEqual(4, month.count("remove_modifier = te_modern_start_old_firm_$C$"))
        for cause in ("NOT = { has_company = company_type:company_$C$ }", "company_is_prosperous = yes", "company_prosperity >= 98",
                      "company_prosperity < 75 var:te_modern_start_months_stuck >= 6"):
            self.assertIn(cause, month)
        self.assertNotIn("game_date", month)

    def test_a_wrong_row_is_reported(self):
        row = dict(tool.rows()[0])
        for wrong, said in (({"company": "nobody"}, "isn't a company this start founds"), ({"thrives": "maybe"}, "needs yes or no"),
                            ({"basis": ""}, "needs yes or no")):
            with mock.patch.object(tool, "rows", return_value=[row | wrong]):
                self.assertTrue(any(said in p for p in tool.problems()), wrong)
        with mock.patch.object(tool, "rows", return_value=tool.rows()[1:]):
            self.assertTrue(any("has no row" in p for p in tool.size_problems()))


if __name__ == "__main__":
    unittest.main()
