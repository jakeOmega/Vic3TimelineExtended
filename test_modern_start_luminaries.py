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

    def test_no_public_stand_prize_or_departure_uses_them(self):
        alone = self.placing.split("te_modern_start_luminary_left_alone = {")[1].split("\n}")[0]
        self.assertIn("name = te_lum_st_n value = te_lum_stand_most", alone)
        self.assertIn("name = te_wp_done value = yes", alone)
        # The three lines of the main mod this rests on
        stand = (REPO / "common/scripted_triggers/te_lum_triggers.txt").read_text(encoding="utf-8-sig")
        self.assertIn("var:te_lum_st_n < te_lum_stand_most", stand)
        prize = (REPO / "common/scripted_triggers/te_world_event_triggers.txt").read_text(encoding="utf-8-sig")
        self.assertIn("NOT = { has_variable = te_wp_done }", prize)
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

    def test_one_head_of_the_armed_forces_a_country(self):
        chiefs = [row for row in self.leaders if row["roles"] in ("general", "admiral")]
        self.assertEqual([tag for tag, n in Counter(row["tag"] for row in chiefs).items() if n > 1], [])
        for row in chiefs:
            self.assertEqual((row["interest_group"], row["ideology"], row["traits"]), ("armed_forces", "moderate", ""), row["tag"])


if __name__ == "__main__":
    unittest.main()
