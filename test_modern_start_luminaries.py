"""companions/modern_start_2026: its scientists, artists, stars and astronauts, and the heads of the armed forces."""
import csv
import re
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"
DATA = MOD / "data"


def read(path):
    return list(csv.DictReader(path.read_text(encoding="utf-8-sig").splitlines()))


def script(name):
    return re.sub(r"#.*", "", (MOD / "common" / name).read_text(encoding="utf-8-sig"))


class ModernStartLuminaries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.people = read(DATA / "luminaries.csv")
        cls.leaders = [row for path in sorted((DATA / "leaders").glob("*.csv")) for row in read(path)]
        cls.table = script("scripted_effects/te_modern_start_luminaries_table.txt")
        cls.events = script("scripted_effects/te_modern_start_world_events_table.txt")
        cls.placing = script("scripted_effects/te_modern_start_luminaries.txt")

    def test_table_is_right_and_the_game_files_are_current(self):
        tool = MOD / "tools" / "build_luminaries.py"
        run = subprocess.run([sys.executable, str(tool), "--check"], capture_output=True, text=True, cwd=REPO, timeout=300)
        self.assertEqual((run.returncode, run.stdout.strip()), (0, "ok"), run.stdout + run.stderr)

    def test_everyone_has_a_known_source(self):
        known = {row["key"] for row in read(DATA / "sources" / "luminaries.csv")}
        for row in self.people:
            self.assertTrue(set(row["sources"].split(";")) <= known, row["last"])
            self.assertRegex(row["note"], r"Wikidata Q\d+", row["last"])

    def test_everyone_is_left_alone_right_after_they_are_made(self):
        made = re.findall(r"te_lum_real = \{[^}]*\}\s*(\w+) = yes", self.table)
        self.assertEqual(made, ["te_modern_start_luminary_left_alone"] * len(self.people))

    def test_no_public_stand_quarrel_or_departure_uses_them(self):
        alone = self.placing.split("te_modern_start_luminary_left_alone = {")[1].split("\n}")[0]
        self.assertIn("name = te_lum_st_n value = te_lum_stand_most", alone)
        self.assertIn("name = te_wp_plain value = yes", alone)
        self.assertNotIn("te_wp_done", alone)
        laureate = self.placing.split("te_modern_start_laureate = {")[1].split("\n}")[0]
        self.assertIn("name = te_wp_done value = yes", laureate)
        # The lines of the main mod this rests on
        stand = (REPO / "common/scripted_triggers/te_lum_triggers.txt").read_text(encoding="utf-8-sig")
        self.assertIn("var:te_lum_st_n < te_lum_stand_most", stand)
        prize = (REPO / "common/scripted_triggers/te_world_event_triggers.txt").read_text(encoding="utf-8-sig")
        self.assertIn("NOT = { has_variable = te_wp_done }", prize)
        self.assertRegex(prize, r"te_wp_awkward = \{\s*NOT = \{ has_variable = te_wp_plain \}")
        told = (REPO / "events/te_world_prize_events.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(told, r"2\.f_plain\s*trigger = \{ scope:te_wp_w \?= \{ has_variable = te_wp_plain \} \}")
        moves = (REPO / "common/scripted_effects/te_lum_effects.txt").read_text(encoding="utf-8-sig")
        self.assertIn("var:te_lum_here > te_lum_new_since", moves)

    def test_nobody_is_picked_for_a_weapons_program(self):
        text = script("character_templates/te_modern_start_luminaries.txt")
        self.assertEqual(set(re.findall(r"ideology = (\w+)", text)), {"ideology_humanitarian"})
        build = (REPO / "common/scripted_triggers/te_lum_triggers.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(build, r"te_lum_would_build = \{[^}]*NOR = \{[^}]*ideology:ideology_humanitarian\b")

    def test_the_self_check_asks_for_fewer_than_are_placed(self):
        least = int(re.search(r"count >= (\d+)", self.placing)[1])
        self.assertLess(least, len(self.people))
        self.assertGreater(least, 0.9 * len(self.people))

    def test_the_nobel_prize_stands_and_passes_over_its_winners(self):
        script_text = script("scripted_effects/te_modern_start_world_events.txt")
        self.assertIn("name = te_wp_founded value = 22751", script_text)
        # The timer drops by one each monthly pulse, the first on February 1, 2026
        self.assertEqual(int(re.search(r"te_wp_timer value = (\d+)", script_text)[1]), 11)
        self.assertEqual(re.findall(r"c:(\w+) \?= \{ te_modern_start_ruler_has_prize", script_text), ["ETH", "BGD", "TLS"])
        rulers = {(r["tag"], r["last"]) for r in self.leaders if "ruler" in r["roles"]}
        self.assertLessEqual({("ETH", "Ahmed"), ("BGD", "Yunus"), ("TLS", "Ramos-Horta")}, rulers)
        laureates = [r for r in self.people if r["laureate"]]
        self.assertEqual(self.table.count("te_modern_start_laureate = yes"), len(laureates))
        self.assertEqual(self.events.count("WHO = scope:te_modern_start_lum_"), len(laureates))
        for who in re.findall(r"WHO = scope:(\w+)", self.events):
            self.assertIn(f"save_scope_as = {who} }}", self.table)

    def test_the_next_hosts_are_those_already_chosen(self):
        hosts = re.findall(r"next_host = \{ TAG = (\w+) E = (\w+) TIMER = (\d+) \}", self.events)
        self.assertEqual({(tag, kind, *divmod(2026 * 12 + int(months), 12)) for tag, kind, months in hosts},
                         {("USA", "cup", 2026, 5), ("USA", "games", 2028, 6), ("ARA", "fair", 2030, 9)})

    def test_every_event_has_a_known_source_and_the_records_fit(self):
        known = {row["key"] for row in read(DATA / "sources" / "luminaries.csv")}
        for row in read(DATA / "world_events.csv"):
            self.assertIn(row["sources"], known, row["held"])
        # The main mod keeps 60 records
        self.assertLess(len(re.findall(r"te_modern_start_past_(?:winner|prize|host) = \{ TAG", self.events)), 60)

    def test_1945_is_remembered_only_after_the_years_of_restraint_are_counted(self):
        effect = script("scripted_effects/te_modern_start_world_events.txt").split("te_modern_start_remember_1945 = {")[1]
        self.assertLess(effect.index("has_global_variable = nd_taboo"), effect.index("set_global_variable"))
        seed = (REPO / "common/scripted_effects/nuclear_taboo_effects.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(seed, r"NOT = \{ has_global_variable = world_first_nuclear_weapon_used \}")

    def test_the_main_mods_effects_we_call_survive_its_deploy(self):
        """deploy.sh writes an effect with one caller into that caller, so its name is gone in the game."""
        gone = set(subprocess.run([sys.executable, "scripts/flatten_scripted_effects.py", "--names"], cwd=REPO, check=True,
                                  capture_output=True, text=True).stdout.split())
        text = script("scripted_effects/te_modern_start_world_events.txt")
        self.assertEqual(set(), gone & set(re.findall(r"\b(\w+) = (?:yes|\{)", text)))

    def test_one_head_of_the_armed_forces_a_country(self):
        chiefs = [row for row in self.leaders if {"general", "admiral"} & set(row["roles"].split(";"))]
        self.assertEqual([tag for tag, n in Counter(row["tag"] for row in chiefs).items() if n > 1], [])
        for row in chiefs:
            self.assertEqual((row["interest_group"], row["ideology"], row["traits"]), ("armed_forces", "moderate", ""), row["tag"])


if __name__ == "__main__":
    unittest.main()
