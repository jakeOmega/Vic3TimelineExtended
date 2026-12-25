"""companions/modern_start_2026: every country has a ruler, a flag and a sourced government."""
import csv
import re
import struct
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"
DATA = MOD / "data"


def table(folder):
    return [row for path in sorted((DATA / folder).glob("*.csv"))
            for row in csv.DictReader(path.read_text(encoding="utf-8-sig").splitlines())]


class ModernStartNations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nations = {row["tag"]: row for row in table("nations")}
        cls.leaders = table("leaders")
        cls.flags = table("flags")
        cls.sources = {row["key"] for row in table("sources")}

    def test_every_country_has_one_ruler(self):
        rulers = [row["tag"] for row in self.leaders if "ruler" in row["roles"].split(";")]
        self.assertEqual(sorted(rulers), sorted(self.nations))

    def test_everyone_is_an_adult_with_a_known_source(self):
        for row in self.leaders:
            with self.subTest(row["tag"], name=row["last"]):
                born = tuple(int(part) for part in row["born"].split("."))
                self.assertLessEqual(born, (2008, 1, 1))
                keys = set(row["sources"].split(";"))
                self.assertTrue(keys - {""})
                self.assertLessEqual(keys, self.sources)

    def test_sources_of_governments_are_listed(self):
        for tag, row in self.nations.items():
            self.assertLessEqual({key for key in row["sources"].split(";") if key}, self.sources, tag)

    def test_elections_come_after_the_start(self):
        for tag, row in self.nations.items():
            if row["election"]:
                self.assertGreater(tuple(int(part) for part in row["election"].split(".")), (2026, 1, 1), tag)

    def test_flags_script_matches_the_table(self):
        path = MOD / "common/coat_of_arms/coat_of_arms/zz_te_modern_start_flags_2026.txt"
        found = dict(re.findall(r'^(\w+) = \{.*?texture = "([^"]+)"', path.read_text(encoding="utf-8-sig"), re.S | re.M))
        wanted = {key: f"te_modern_start_flag_{row['picture'].removesuffix('.svg').replace('+', '_')}.dds"
                  for row in self.flags for key in row["coats_of_arms"].split()}
        self.assertEqual(found, wanted, "run tools/build_flags.py")
        self.assertLessEqual({row["tag"] for row in self.flags}, set(self.nations))

    def test_flag_textures_are_whole(self):
        folder = MOD / "gfx/coat_of_arms/textured_emblems"
        wanted = {f"te_modern_start_flag_{row['picture'].removesuffix('.svg').replace('+', '_')}.dds" for row in self.flags}
        self.assertEqual({path.name for path in folder.iterdir()}, wanted)
        size = 128 + sum(((max(1, 384 >> n) + 3) // 4) * ((max(1, 256 >> n) + 3) // 4) * 16 for n in range(9))
        for name in wanted:
            data = (folder / name).read_bytes()
            self.assertEqual((data[:4], data[84:88], len(data)), (b"DDS ", b"DXT5", size), name)
            self.assertEqual(struct.unpack("<2I", data[12:20]), (256, 384), name)


if __name__ == "__main__":
    unittest.main()
