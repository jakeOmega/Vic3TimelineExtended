"""companions/modern_start_2026: foreigners own the published part of each country's private works."""
import importlib
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"


def load_tool():
    """build_foreign_owners and the tools it imports, leaving none of them behind: the 1946 start has tools of the same names."""
    before, path = dict(sys.modules), list(sys.path)
    folders = tuple(str(p) for p in (REPO / "companions").glob("*/tools"))
    for name, module in before.items():
        if str(getattr(module, "__file__", None) or "").startswith(folders):
            del sys.modules[name]
    sys.path.insert(0, str(MOD / "tools"))
    try:
        return importlib.import_module("build_foreign_owners")
    finally:
        for name, module in list(sys.modules.items()):
            if str(getattr(module, "__file__", None) or "").startswith(folders):
                del sys.modules[name]
        sys.modules.update(before)
        sys.path[:] = path


class ForeignOwnersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool()
        cls.files = cls.tool.build_companies.written()
        cls.before = cls.tool.without(cls.files)

    def test_table_and_files_are_sound(self):
        self.assertEqual([], self.tool.problems())
        self.assertEqual([], self.tool.file_problems())
        with (MOD / "data" / "sources" / "foreign_owners.csv").open(encoding="utf-8") as handle:
            known = {line.split(",")[0] for line in handle}
        self.assertLessEqual({r["source"] for r in self.tool.build_map.read_table(self.tool.TABLE)}, known)

    def test_nothing_is_lost_or_moved(self):
        """A building keeps its levels, and a company what it had."""
        block = self.tool.build_companies.BLOCK
        for path, text in self.before.items():
            self.assertEqual(block.sub(r"\1\4", text), block.sub(r"\1\4", self.files[path]), path.name)
            for old, new in zip(block.finditer(text), block.finditer(self.files[path])):
                self.assertEqual(*(sum(int(n) for n in re.findall(r"levels = (\d+)", m[3])) for m in (old, new)), old[2])
                self.assertEqual(*(self.tool.build_companies.COMPANY.findall(m[3]) for m in (old, new)), old[2])

    def test_foreigners_own_their_part(self):
        """Within a tenth of the table in every country with a hundred levels of works, by the percent of each industry."""
        want, whole = {}, {}
        for text in self.before.values():
            tag = ""
            for m in re.finditer(rf"region_state:(\w+) = |{self.tool.build_companies.BLOCK.pattern}", text, re.S):
                tag = m[1] or tag
                if m[3] in self.tool.INDUSTRY:
                    n = sum(int(n) for _, n, _ in self.tool.DISTRICT.findall(m[4])) + sum(int(n) for _, _, n in self.tool.build_companies.COMPANY.findall(m[4]))
                    want[tag] = want.get(tag, 0) + self.tool.share(tag, m[3])[0] * n
                    whole[tag] = whole.get(tag, 0) + n
        has = self.tool.owned(self.files)
        for tag, n in whole.items():
            if n >= 100 and want[tag]:
                got = sum(k for owner, k in has[tag].items() if owner != tag)
                self.assertAlmostEqual(want[tag] / n, got / n, delta=0.1, msg=tag)
        self.assertEqual("USA", max((n, o) for o, n in has["IRE"].items())[1])

    def test_owners_sit_in_their_own_country(self):
        lands = {s: {tag.rstrip("*") for tag in owners} for s, owners in self.tool.build_map.ownership().items()}
        for text in self.files.values():
            for owner, _, state in self.tool.DISTRICT.findall(text):
                self.assertIn(owner, lands[state], state)


if __name__ == "__main__":
    unittest.main()
