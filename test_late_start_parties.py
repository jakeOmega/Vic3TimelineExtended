"""The 1946 start's parties: the table holds together, and the parties written are vanilla's with ours on top. No game
install needed."""

import csv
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
        self.assertRegex(events, r"te_late_start_join_parties = yes\s+te_late_start_only_party = yes\s+te_late_start_seat_cabinets = yes")

    def test_one_party_states_have_the_cabinet_in_the_rulers_party(self):
        """Only the ruler's party is legal, so a minister outside it would govern without a party, or not at all."""
        leaders = [row for path in (MOD / "data" / "leaders").glob("*.csv") for row in csv.DictReader(path.open(encoding="utf-8"))]
        rulers = {row["tag"]: row["interest_group"] for row in leaders if "ruler" in row["roles"].split(";")}
        one_party = set()
        for path in (MOD / "common" / "history" / "countries").glob("*.txt"):
            for tag, body in re.findall(r"^\tc:(\w+) \?= \{(.*?)^\t\}", path.read_text(encoding="utf-8-sig"), re.M | re.S):
                if "law_type:law_single_party_state" in body:
                    one_party.add(tag)
        self.assertLessEqual({"RUS", "YUG", "ALB", "MGL", "PCN", "CHI", "TUR", "DOM"}, one_party)
        # Two republics that fell within the year have no rows
        for tag in sorted(one_party - {"AZB", "KUR"}):
            cabinet = self.tool.nations()[tag]["ruling"].split(";")
            self.assertIn(rulers[tag], cabinet, tag)
            self.assertEqual({self.home(tag, rulers[tag])}, {self.home(tag, group) for group in cabinet}, tag)
            self.assertIsNotNone(self.home(tag, rulers[tag]), tag)

    def test_no_country_shows_one_name_twice(self):
        """Jake's China had two parties named Kuomintang. Of two rows with one name, one shows it only while the other has no members."""
        parties = (MOD / self.tool.WEIGHTS).read_text(encoding="utf-8-sig")
        rows = {(row["tag"], row["party"]): row for row in self.tool.table()}
        twins = self.tool.namesakes()
        self.assertEqual("military", twins["CHI", "fascist"])
        shown = [(tag, row["name"]) for (tag, party), row in rows.items() if (tag, party) not in twins]
        self.assertEqual(len(shown), len(set(shown)))
        for (tag, party), first in twins.items():
            entry = parties.split(f"desc = {self.tool.loc_key(rows[tag, party])}\n")[1].split("triggered_desc")[0]
            self.assertIn(f"NOT = {{ py:{first}_party ?= {{ party_has_members = yes }} }}", entry)
            self.assertIn(f"\tc:{tag} ?= THIS", "\n".join(self.tool.name_lines(party)).split("OR = {")[1])

    def test_a_second_party_is_ended_in_a_running_campaign(self):
        effects = (MOD / "common" / "scripted_effects" / "te_late_start_cabinets.txt").read_text(encoding="utf-8-sig")
        end = effects.split("te_late_start_end_second_parties = {")[1].split("\n}\n")[0]
        self.assertIn("NOT = { has_variable = te_late_start_party_named }", end)
        self.assertIn("te_late_start_has_second_party = yes", end)
        actions = (MOD / "common" / "on_actions" / "zz_te_late_start_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(actions, r"te_late_start_end_second_parties = yes\s+te_late_start_hold_parties = yes")

    def test_the_ruling_party_is_held_in_office(self):
        """An AI drops groups its strategy is against, the ruler's too. A player is never held."""
        effects = (MOD / "common" / "scripted_effects" / "te_late_start_cabinets.txt").read_text(encoding="utf-8-sig")
        hold = effects.split("te_late_start_hold_party = {")[1].split("\n}\n")[0]
        self.assertIn("is_player = no", hold.split("add_ruling_interest_group")[0])
        self.assertIn("te_late_start_party_state = yes", hold.split("add_ruling_interest_group")[0])
        self.assertRegex(hold, r"else_if = \{\s+limit = \{ has_modifier = te_late_start_party_governs \}\s+remove_modifier")
        actions = (MOD / "common" / "on_actions" / "zz_te_late_start_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertIn("te_late_start_party_holds\n", actions.split("on_monthly_pulse = {")[1].split("\n}\n")[0])

    def test_turkey_and_china_are_asked_to_open_up(self):
        """Opening up passes the voting law and sets a date; Turkey's refusal makes its ruling party the only legal one."""
        events = (MOD / "events" / "te_votes46_events.txt").read_text(encoding="utf-8-sig")
        options = dict(re.findall(r"\toption = \{\n\t\tname = te_votes46\.(\w+\.\w)\n(.*?)\n\t\}", events, re.S))
        self.assertEqual({"1.a", "1.b", "1.c", "2.a", "2.b", "2.c"}, set(options))
        for name, option in options.items():
            opens = name[-1] != "c"
            self.assertEqual(opens, "LAW = law_type:law_universal_suffrage" in option, name)
            self.assertEqual(opens, "call_election" in option or "set_next_election_date = 1950.5.14" in option, name)
        self.assertIn("te_late_start_name_only_party = yes", options["1.c"])


if __name__ == "__main__":
    unittest.main()
