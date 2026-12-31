"""The 1946 start's parties: the table holds together, and the parties written are vanilla's with ours on top. No game
install needed."""

import json
import re
import unittest

import conftest  # noqa: F401  (stands in for the game's paths)
from paradox_file_parser import ParadoxFileParser
from test_late_start_1946 import MOD, REPO, load_tool


def parse(path):
    parser = ParadoxFileParser()
    parser.parse_file(str(path))
    return json.loads(json.dumps(parser.data))


class PartiesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool("build_parties")
        cls.ours = parse(MOD / cls.tool.WEIGHTS)
        cls.main = parse(REPO / cls.tool.WEIGHTS)
        cls.vanilla = {f"{party}_party": body for party, body in cls.tool.vanilla().items()}

    def home(self, tag, group):
        return next((r["party"] for r in self.tool.table() if r["tag"] == tag and group in r["groups"].split(";")), None)

    def test_table_has_no_problems(self):
        self.assertEqual([], self.tool.problems())

    def test_labor_is_where_it_was(self):
        self.assertEqual(["socialist", "liberal", "communist"], [self.home(tag, "trade_unions") for tag in ("GBR", "USA", "FRA")])
        names = {(r["tag"], r["party"]): r["name"] for r in self.tool.table()}
        self.assertEqual("Labour Party", names["GBR", "socialist"])
        self.assertEqual(("Democratic Party", "Republican Party"), (names["USA", "liberal"], names["USA", "conservative"]))

    def test_the_government_and_opposition_of_two_party_countries_are_apart(self):
        for tag, ruling, against in (("GBR", "socialist", "landowners"), ("USA", "liberal", "industrialists"),
                                     ("CAN", "liberal", "landowners"), ("NZL", "socialist", "petty_bourgeoisie")):
            cabinet = self.tool.nations()[tag]["ruling"].split(";")
            self.assertEqual({ruling}, {self.home(tag, group) for group in cabinet}, tag)
            self.assertNotEqual(ruling, self.home(tag, against), tag)

    def test_every_party_is_vanillas_but_for_what_we_add(self):
        """REPLACE drops every line it doesn't restate, and the engine says nothing."""
        self.assertEqual(set(self.vanilla), set(self.ours))
        for key, body in self.vanilla.items():
            written = self.ours[key][1]
            self.assertEqual(set(body), set(written), key)
            for field in set(body) - {"name", "available_for_interest_group", "join_weight"}:
                self.assertEqual(body[field], written[field], f"{key} {field}")
            ladder = self.tool.names(key.removesuffix("_party"))
            self.assertEqual(ladder, written["name"][1]["first_valid"][1]["triggered_desc"][-len(ladder):], key)
            available = dict(written["available_for_interest_group"][1])
            tied = available.pop("trigger_else_if", None)
            self.assertEqual(body["available_for_interest_group"][1], available, key)
            self.assertEqual(bool(self.tool.homes(key.removesuffix("_party"))), tied is not None, key)

    def test_countries_without_a_row_keep_the_main_mods_names(self):
        """Spain and Portugal have no rows, and their parties came after 1946."""
        text = json.dumps(self.ours["socialist_party"][1]["name"])
        self.assertIn("te_party_socialist", text)
        self.assertIn("c:POR", text)

    def test_join_weight_is_the_main_mods_and_one_term(self):
        for key, (_, body) in self.main.items():
            weight, written = body["join_weight"][1], dict(self.ours[key][1]["join_weight"][1])
            if self.tool.homes(key.removesuffix("_party")):
                self.assertIn("te_ls_party_home", json.dumps(written["if"][-1]), key)
                written["if"] = written["if"][:-1]
            self.assertEqual(weight, written, key)

    def test_the_else_follows_its_if(self):
        text = (MOD / self.tool.WEIGHTS).read_text(encoding="utf-8-sig")
        chain = r"\ttrigger_if = \{.*?^\t\t\}\n(?:\t\ttrigger_else_if = \{.*?^\t\t\}\n)?\t\ttrigger_else = \{"
        self.assertEqual(len(self.vanilla), len(re.findall(chain, text, re.M | re.S)))

    def test_moved_before_the_cabinets_are_seated(self):
        """A party governs whole."""
        events = (MOD / "events" / "te_late_start_events.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(events, r"te_late_start_join_parties = yes\s+te_late_start_seat_cabinets = yes")


if __name__ == "__main__":
    unittest.main()
