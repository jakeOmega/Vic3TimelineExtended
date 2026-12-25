"""The AI's navy goal: vanilla's whole script value, with the mod's income per ship and its cap by the fleet.

common/script_values/zz_te_ai_navy_size.txt restates vanilla's
wanted_navy_size_script_value and reads the 5,000 of weekly income behind each
ship from te_ai_navy_income_per_ship, which grows with warship technology. The
copy has to be a bare definition, sort after vanilla's file, and be vanilla's in
full: an INJECT into the army's twin left every AI wanting no army.

Vanilla is read from the committed vanilla_parsed/ snapshot. After a vanilla
patch changes the value, restate the new one from the game's
common/script_values/ai_script_values.txt.

Run: python3 -m unittest test_ai_navy_size -v
"""

import json
import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
SCRIPT_VALUES = ROOT / "common/script_values"
OURS = SCRIPT_VALUES / "zz_te_ai_navy_size.txt"
NAME = "wanted_navy_size_script_value"
PER_SHIP = "te_ai_navy_income_per_ship"
CAP = "te_ai_navy_goal_cap"
# The last technologies of the base game's own navies come before the first step.
FIRST_STEP = "battleship_tech"


def ours():
    parser = ParadoxFileParser()
    parser.parse_file(str(OURS), apply_directives=False)
    return json.loads(json.dumps(parser.data))


def income_per_ship(techs):
    value = ours()[PER_SHIP][1]
    total = float(value["value"][1])
    for _, step in value["if"]:
        if step["limit"][1]["has_technology_researched"][1] in techs:
            total *= float(step["multiply"][1])
    return total


class AiNavySizeTest(unittest.TestCase):
    def test_the_copy_is_vanillas_but_for_the_income_per_ship(self):
        value = ours()[NAME]
        # Ours, after vanilla's last line: the cap.
        cap = value[1]["if"].pop()
        self.assertEqual(cap[1]["limit"][1]["has_technology_researched"][1], FIRST_STEP)
        self.assertEqual(cap[1]["max"][1], CAP)
        text = json.dumps(value)
        self.assertEqual(text.count(f'"{PER_SHIP}"'), 1)
        vanilla = json.loads((ROOT / "vanilla_parsed/common/script_values.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(text.replace(f'"{PER_SHIP}"', '"5000"')), vanilla[NAME],
                         "vanilla's value changed: restate it")

    def test_a_navy_before_battleships_is_vanillas(self):
        self.assertEqual(income_per_ship(set()), 5000)
        self.assertEqual(income_per_ship({"ironclad_tech", "pre_dreadnought_tech", "dreadnought_tech"}), 5000)

    def test_the_cap_leaves_a_country_without_ships_what_the_trim_does(self):
        cap = ours()[CAP][1]
        self.assertEqual(cap["value"][1], "navy_size")
        parser = ParadoxFileParser()
        parser.parse_file(str(SCRIPT_VALUES / "te_military_staffing_values.txt"), apply_directives=False)
        keep = parser.data["te_mil_sailors_keep"][1]
        self.assertEqual(int(cap["add"][1]) * 1000, int(keep["add"][1]))

    def test_every_step_is_a_technology_and_asks_for_more_income(self):
        steps = [(s["limit"][1]["has_technology_researched"][1], float(s["multiply"][1]))
                 for _, s in ours()[PER_SHIP][1]["if"]]
        self.assertEqual(steps[0][0], FIRST_STEP)
        known = set(json.loads((ROOT / "vanilla_parsed/common/technologies.json").read_text(encoding="utf-8")))
        for path in (ROOT / "common/technology/technologies").glob("*.txt"):
            known |= set(re.findall(r"^(\w+)\s*=\s*\{", path.read_text(encoding="utf-8-sig"), re.M))
        for tech, factor in steps:
            with self.subTest(tech):
                self.assertIn(tech, known)
                self.assertGreater(factor, 1)

    def test_the_copy_is_read_after_vanillas(self):
        self.assertGreater(OURS.name, "ai_script_values.txt")

    def test_nothing_else_defines_or_injects_it(self):
        holders = [p.name for p in SCRIPT_VALUES.glob("*.txt")
                   if re.search(rf"^(?:\w+:)?{NAME}\s*=", p.read_text(encoding="utf-8-sig"), re.M)]
        self.assertEqual(holders, [OURS.name])


if __name__ == "__main__":
    unittest.main()
