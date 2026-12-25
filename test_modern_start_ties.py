"""companions/modern_start_2026: the table of relations is sound and its game file is up to date."""
import re
import unittest
from unittest import mock

import conftest  # noqa: F401  (stands in for the game's paths)
import test_modern_start_2026 as shared
from test_modern_start_2026 import MOD


class ModernStartTiesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with mock.patch.object(shared, "TOOLS", ("build_map", "build_ties")):
            cls.tool = shared.load_tools()["build_ties"]

    def test_table_has_no_problems_and_the_file_is_up_to_date(self):
        self.assertEqual([], self.tool.problems())
        self.assertEqual(self.tool.script(), self.tool.RELATIONS.read_text(encoding="utf-8-sig"), "run tools/build_ties.py")

    def test_no_pair_is_set_twice(self):
        pairs = []
        for path in (MOD / "common" / "history" / "diplomacy").glob("*.txt"):
            for first, body in re.findall(r"^\tc:(\w+) \?= \{(.*?)^\t\}", path.read_text(encoding="utf-8-sig"), re.M | re.S):
                pairs += [frozenset((first, second)) for second in re.findall(r"set_relations = \{ country = c:(\w+)", body)]
        self.assertGreater(len(pairs), 600)
        self.assertEqual(len(pairs), len(set(pairs)))

    def test_allies_are_not_on_bad_terms(self):
        stands = {frozenset(pair): value for pair, value in self.tool.relations().items()}
        for path in (MOD / "common" / "history" / "treaties").glob("te_modern_start_treaties*.txt"):
            text = path.read_text(encoding="utf-8-sig")
            for a, b, body in re.findall(r"first_country = c:(\w+)\s+second_country = c:(\w+)(.*?)^\t\}", text, re.M | re.S):
                if "defensive_pact" in body:
                    self.assertGreaterEqual(stands.get(frozenset((a, b)), 0), 0, f"{a} and {b}")


if __name__ == "__main__":
    unittest.main()
