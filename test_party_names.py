"""The names the mod adds to vanilla's parties (scripts/generators/gen_party_names.py).

The committed copies of vanilla's party files are held to the table of names and,
without the game, to vanilla's parties in the snapshot."""
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "scripts", "generators"))

import gen_party_names as g  # noqa: E402
import vanilla_parsed  # noqa: E402
from gen_party_join_weights import unguard_leader_read  # noqa: E402


def _json(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as file:
        return json.load(file)


def _loc(folder):
    keys = set()
    for name in os.listdir(folder):
        if name.endswith(".yml"):
            with open(os.path.join(folder, name), encoding="utf-8-sig") as file:
                keys |= set(re.findall(r"^ ([\w.]+):", file.read(), flags=re.MULTILINE))
    return keys


def _row(party, who, name, year="", when=""):
    return {"party": party, "who": who, "name": name, "from": year, "when": when, "note": ""}


class TableTest(unittest.TestCase):
    def test_the_table_has_no_problems(self):
        self.assertEqual(g.problems(g.read_table()), [])

    def test_a_row_that_can_never_show_is_a_problem(self):
        later_below = [_row("liberal", "GBR", "a", "1900"), _row("liberal", "GBR", "b", "1950")]
        self.assertEqual(g.problems(later_below), ["liberal GBR b: a row above always holds when it does"])
        self.assertEqual(g.problems(later_below[::-1]), [])
        asks_for_more = [_row("liberal", "GBR", "a", "1900", "unions"), _row("liberal", "GBR", "b", "1950")]
        self.assertEqual(g.problems(asks_for_more), [])

    def test_a_row_that_always_holds_is_a_problem(self):
        self.assertEqual(len(g.problems([_row("liberal", "GBR", "a")])), 1)

    def test_every_name_has_its_text(self):
        known = _loc(os.path.join(ROOT, "localization", "english"))
        vanilla = _json("vanilla_parsed", "localization_english.json")
        missing = [row["name"] for row in g.read_table() if row["name"] not in known and row["name"] not in vanilla]
        self.assertEqual(missing, [])

    def test_every_tag_is_a_country(self):
        names = _json("vanilla_parsed", "localization_english.json")
        self.assertEqual([row["who"] for row in g.read_table() if row["who"] not in g.WHO and row["who"] not in names], [])


class CopiesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = g.read_table()
        cls.snapshot = vanilla_parsed.decode(_json("vanilla_parsed", "common", "parties.json"))
        files = _json("vanilla_parsed", "common_files.json")["Parties"]
        cls.files = {key: name for name, keys in files.items() for key in keys}
        cls.parties = sorted({f"{row['party']}_party" for row in cls.rows})

    def _copy(self, party):
        with open(g.OUTPUT_DIR / self.files[party], encoding="utf-8-sig") as file:
            return file.read()

    def test_each_copy_has_the_tables_names_first(self):
        for party in self.parties:
            with self.subTest(party=party):
                names = "\n".join(g.name_lines(party, self.rows))
                self.assertIn(f"\t\tfirst_valid = {{\n{names}\n", self._copy(party), "run scripts/generators/gen_party_names.py")

    def test_the_rest_of_each_copy_is_vanillas(self):
        """The copy without the mod's names and its guarded reads parses to
        vanilla's party. The snapshot keeps no order across keys; the
        generator's --check does, on a machine with the game's files."""
        for party in self.parties:
            text = self._copy(party).replace("\n".join(g.name_lines(party, self.rows)) + "\n", "")
            text = "\n".join(unguard_leader_read(line) for line in text.splitlines())
            with self.subTest(party=party):
                self.assertEqual(repr(g.parse_party(text)[party]), repr(self.snapshot[party]))

    def test_the_header_names_the_snapshots_version(self):
        version = _json("vanilla_parsed", "manifest.json")["game_version"]
        for party in self.parties:
            self.assertTrue(self._copy(party).startswith(g.HEADER.format(version=version)), party)


class BritainAndAmericaTest(unittest.TestCase):
    """The names the owner asked about first."""

    def _names(self, party, who):
        return [(row["name"], row["from"], row["when"]) for row in g.read_table() if (row["party"], row["who"]) == (party, who)]

    def test_britain_has_no_tories_or_whigs_by_1870(self):
        for party, name in (("conservative", "party_conservative"), ("liberal", "party_liberal")):
            self.assertTrue(any(n == name and year <= "1870" and not when for n, year, when in self._names(party, "GBR")))

    def test_american_names_trade_places_together(self):
        self.assertEqual(self._names("conservative", "USA"), [("party_republican_party", "", "us_realigned")])
        self.assertEqual(self._names("liberal", "USA")[0], ("party_us_democrats", "", "us_realigned"))
        with open(os.path.join(ROOT, "common", "scripted_effects", "te_party_names_effects.txt"), encoding="utf-8-sig") as file:
            self.assertIn("set_variable = te_party_us_realigned", file.read())


if __name__ == "__main__":
    unittest.main()
