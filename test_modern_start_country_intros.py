"""companions/modern_start_2026: the paragraph about each country on the selection screen exists, fits and agrees with the start."""
import csv
import re
import unittest
from pathlib import Path

MOD = Path(__file__).resolve().parent / "companions" / "modern_start_2026"
INTROS = MOD / "localization" / "english" / "replace" / "te_modern_start_country_intros_l_english.yml"
MONTHS = "January February March April May June July August September October November December".split()


def rows(pattern):
    for path in sorted((MOD / "data").glob(pattern)):
        with path.open(encoding="utf-8-sig", newline="") as handle:
            yield from csv.DictReader(handle)


class ModernStartCountryIntrosTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = INTROS.read_text(encoding="utf-8-sig")
        cls.intros = dict(re.findall(r'^ (\w+)_FLAVOR_TEXT: "([^"]+)"$', cls.text, re.M))

    def test_every_country_has_one_of_its_own(self):
        """The screen shows vanilla's paragraph about 1836 for a tag that has none here."""
        self.assertEqual(len(re.findall(r"^ \w+_FLAVOR_TEXT:", self.text, re.M)), len(self.intros))
        owners = set()
        for row in rows("states/*.csv"):
            parts = [row["owner"], *(part.rsplit(">", 1)[1] for part in row["splits"].split(";") if ">" in part)]
            owners.update(part.strip().strip("*") for part in parts)
        self.assertGreater(len(owners), 200)
        self.assertEqual(owners | {"GENERIC"}, set(self.intros))

    def test_they_are_as_long_as_the_1946_ones_and_end_on_a_question(self):
        for tag, text in self.intros.items():
            self.assertLessEqual(len(text), 400, tag)
            self.assertTrue(text.endswith("?"), tag)
            self.assertNotRegex(text, r"[$\[\]#]", tag)

    def test_no_living_leader_is_named(self):
        """The start's rule for real people: they hold their offices, and no text of ours speaks about them by name."""
        last = {}
        for row in rows("leaders/*.csv"):
            if row["last"] not in ("King", "Emperor", "Crown Prince"):
                last.setdefault(row["tag"], set()).add(row["last"])
        for tag, text in self.intros.items():
            for name in last.get(tag, ()):
                self.assertNotRegex(text, rf"\b{re.escape(name)}\b", tag)

    def test_election_dates(self):
        """A date given for a coming election is the start's own."""
        elections = {row["tag"]: row["election"] for row in rows("nations/*.csv")}
        dated = {tag: re.search(r"election[^.?]*? on ((?:%s) \d+)|election is set for ((?:%s) \d+)" % ("|".join(MONTHS), "|".join(MONTHS)),
                                text) for tag, text in self.intros.items()}
        found = {tag: match[1] or match[2] for tag, match in dated.items() if match and tag in
                 ("BGD", "COS", "NEP", "SIA", "SWE", "ZMB")}
        self.assertEqual(6, len(found))
        for tag, day in found.items():
            month, number = day.split()
            self.assertEqual(f"2026.{MONTHS.index(month) + 1}.{number}", elections[tag], tag)


if __name__ == "__main__":
    unittest.main()
