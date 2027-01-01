"""The 2026 start's parties: the table holds together, and the parties written are the ones they replace with ours on top. No
game install needed."""

import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path

import conftest  # noqa: F401  (stands in for the game's paths)
from paradox_file_parser import ParadoxFileParser

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"
# Both starts' tools have modules of these names, and one worker may run both starts' tests
SHARED = ("build_map", "build_nations", "build_people", "build_population")


def load_tool(name):
    """The tool with its own start's helpers, leaving nothing behind for the other start's tests."""
    kept = {key: sys.modules.pop(key) for key in SHARED if key in sys.modules}
    path = list(sys.path)
    try:
        spec = importlib.util.spec_from_file_location(f"modern_start_{name}", MOD / "tools" / f"{name}.py")
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        return tool
    finally:
        sys.path[:] = path
        for key in SHARED:
            sys.modules.pop(key, None)
        sys.modules.update(kept)


def parse(path):
    parser = ParadoxFileParser()
    parser.parse_file(str(path))
    return json.loads(json.dumps(parser.data))


def read(relative):
    return (MOD / relative).read_text(encoding="utf-8-sig")


class ModernStartParties(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool("build_parties")
        cls.ours = parse(MOD / cls.tool.WEIGHTS)
        cls.main = parse(REPO / cls.tool.WEIGHTS)

    def home(self, tag, group):
        return next((r["party"] for r in self.tool.table() if r["tag"] == tag and group in r["groups"].split(";")), None)

    def test_table_has_no_problems(self):
        self.assertEqual([], self.tool.problems())

    def test_game_files_are_up_to_date(self):
        for path, text in self.tool.outputs().items():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), f"{path.name}: run tools/build_parties.py")

    def test_the_big_names(self):
        names = {(r["tag"], r["party"]): r["name"] for r in self.tool.table()}
        for tag, group, name in (("USA", "petty_bourgeoisie", "Republican Party"), ("USA", "trade_unions", "Democratic Party"),
                                 ("GBR", "trade_unions", "Labour Party"), ("BHT", "petty_bourgeoisie", "Bharatiya Janata Party"),
                                 ("GER", "intelligentsia", "Christian Democratic Union"), ("CHI", "trade_unions", "Chinese Communist Party"),
                                 ("GER", "trade_unions", "Social Democratic Party"), ("FRA", "intelligentsia", "Renaissance")):
            self.assertEqual(name, names[tag, self.home(tag, group)])

    def test_nobody_living_leads_a_fascist_party_by_our_table(self):
        self.assertFalse({"fascist", "anarchist"} & {r["party"] for r in self.tool.table()})

    def test_every_minister_has_a_party_and_the_opposition_is_out(self):
        for tag in {r["tag"] for r in self.tool.table() if r["groups"]}:
            for group in self.tool.nations()[tag]["ruling"].split(";"):
                self.assertIsNotNone(self.home(tag, group), f"{tag} {group}")
        for tag, governing, against in (("USA", {"conservative"}, "liberal"), ("GBR", {"socialist"}, "conservative"),
                                        ("GER", {"conservative", "socialist"}, "populist"), ("CAN", {"liberal"}, "conservative"),
                                        ("POL", {"liberal", "agrarian"}, "conservative"), ("ISR", {"conservative", "religious"}, "liberal"),
                                        ("SAF", {"socialist", "liberal"}, "religious"), ("JAP", {"conservative"}, "liberal")):
            found = {self.home(tag, group) for group in self.tool.nations()[tag]["ruling"].split(";")}
            self.assertEqual(governing, found, tag)
            self.assertIn(against, {r["party"] for r in self.tool.table() if r["tag"] == tag and r["groups"]}, tag)

    def test_vanilla_parties_are_whole(self):
        """REPLACE drops every line it doesn't restate, and the engine says nothing."""
        vanilla = {f"{party}_party": body for party, body in self.tool.vanilla().items()}
        self.assertEqual(set(vanilla) | {f"{party}_party" for party in self.tool.MODERN}, set(self.ours))
        for key, body in vanilla.items():
            written, party = self.ours[key][1], key.removesuffix("_party")
            self.assertEqual(set(body), set(written), key)
            for field in set(body) - {"name", "available_for_interest_group", "join_weight"}:
                self.assertEqual(body[field], written[field], f"{key} {field}")
            ladder = self.tool.names(party)
            self.assertEqual(ladder, written["name"][1]["first_valid"][1]["triggered_desc"][-len(ladder):], key)
            available = dict(written["available_for_interest_group"][1])
            tied = available.pop("trigger_else_if", None)
            self.assertEqual(body["available_for_interest_group"][1], available, key)
            self.assertEqual(bool(self.tool.homes(party)), tied is not None, key)
            weight = dict(written["join_weight"][1])
            if self.tool.homes(party):
                self.assertIn("te_modern_start_party_home", json.dumps(weight["if"][-1]), key)
                weight["if"] = weight["if"][:-1]
            self.assertEqual(self.main[key][1]["join_weight"][1], weight, key)

    def test_the_main_mods_own_parties_only_gain_lines(self):
        text = read(self.tool.WEIGHTS)
        for party in self.tool.MODERN:
            start = text.index(f"REPLACE:{party}_party = {{")
            written = text[start:text.index("\n}", start) + 2].splitlines()
            left = iter(written[1:])
            main = self.tool.modern(party).splitlines()[1:]
            self.assertEqual([], [line for line in main if line not in left], party)     # each found in order
            self.assertEqual(bool(self.tool.homes(party)), any("te_modern_start_home_" in line for line in written), party)

    def test_the_else_follows_its_if(self):
        chain = r"\ttrigger_if = \{.*?^\t\t\}\n(?:\t\ttrigger_else_if = \{.*?^\t\t\}\n)?\t\ttrigger_else = \{"
        self.assertEqual(len(self.ours), len(re.findall(chain, read(self.tool.WEIGHTS), re.M | re.S)))

    def test_joined_before_parties_are_named_and_governments_seated(self):
        self.assertRegex(read("common/on_actions/zz_te_modern_start_on_actions.txt"),
                         r"te_modern_start_join_parties = yes\s+te_modern_start_only_party = yes")
        self.assertRegex(read("events/te_modern_start_nations_events.txt"),
                         r"te_modern_start_join_parties = yes\s+te_modern_start_seat_governments = yes")

    def test_one_party_states_without_a_rulers_party_get_one(self):
        self.assertRegex(read("common/on_actions/zz_te_modern_start_on_actions.txt"),
                         r"te_modern_start_only_party = yes\s+te_modern_start_only_party_left = yes")

    def test_the_us_elections_map_is_red_and_blue(self):
        self.assertRegex(read("common/history/extra_history.txt"), r"c:USA \?= \{[^}]*set_variable = te_el_red_blue")
        rows = {row["party"]: row["name"] for row in self.tool.table() if row["tag"] == "USA"}
        self.assertEqual(("Republican Party", "Democratic Party"), (rows["conservative"], rows["liberal"]))
        maps = (REPO / "common/journal_entries/te_journal_maps.txt").read_text(encoding="utf-8-sig")
        for number, color in ((4, "red"), (7, "blue")):     # ahead of the type's own branch, which would take the state first
            own = maps.index(f"te_jmap_selector = 120\n\t\t\t\tte_jmap_el_led_by = {{ C = {number} }}")
            ours = maps.index(f"te_jmap_el_red_blue = yes\n\t\t\t\tte_jmap_el_led_by = {{ C = {number} }}")
            self.assertLess(ours, own)
            self.assertIn(f'max_color = "te_jmap_el_{color}"', maps[ours:ours + 250])

    def test_britains_elections_map_has_its_parties_colors(self):
        self.assertRegex(read("common/history/extra_history.txt"), r"c:GBR \?= \{[^}]*set_variable = te_el_british_colors")
        rows = {row["party"]: row["name"] for row in self.tool.table() if row["tag"] == "GBR"}
        maps = (REPO / "common/journal_entries/te_journal_maps.txt").read_text(encoding="utf-8-sig")
        colors = (REPO / "common/named_colors/te_journal_map_colors.txt").read_text(encoding="utf-8-sig")
        for number, party, name, color in ((4, "conservative", "Conservative Party", "blue"), (7, "liberal", "Liberal Democrats", "amber"),
                                           (9, "radical", "Scottish National Party", "7"), (13, "populist", "Reform UK", "turquoise")):
            self.assertEqual(name, rows[party])
            own = maps.index(f"te_jmap_selector = 120\n\t\t\t\tte_jmap_el_led_by = {{ C = {number} }}")
            ours = maps.index(f"te_jmap_el_british = yes\n\t\t\t\tte_jmap_el_led_by = {{ C = {number} }}")
            self.assertLess(ours, own)
            self.assertIn(f'max_color = "te_jmap_el_{color}"', maps[ours:ours + 250])
            self.assertRegex(colors, rf"te_jmap_el_{color} = hsv360")
            self.assertRegex(colors, rf"te_jmap_el_{color}_pale = hsv360")


if __name__ == "__main__":
    unittest.main()
