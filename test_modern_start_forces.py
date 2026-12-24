"""companions/modern_start_2026: armies, navies and nuclear weapons fit the map, the tables and the main mod."""
import re
import unittest
from unittest import mock

import conftest  # noqa: F401  (stands in for the game's paths)
import test_modern_start_2026 as shared
from test_modern_start_2026 import MOD, REPO

SIPRI_2026 = {"USA": 3700, "RUS": 4400, "GBR": 225, "FRA": 290, "CHI": 620, "BHT": 190, "PAK": 170, "ISR": 90, "NKO": 60}
LAUNCHERS = {"USA": 400, "RUS": 330, "CHI": 470, "NKO": 10}
AT_WAR = {"RUS", "UKR", "SUD", "RSF"}


def read(path):
    return path.read_text(encoding="utf-8-sig")


class ModernStartForcesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Not build_economy, which needs SciPy: CI has none
        with mock.patch.object(shared, "TOOLS", ("build_map", "build_nations", "build_people")):
            cls.tools = shared.load_tools()
        cls.script = read(MOD / "common" / "scripted_effects" / "te_modern_start_forces.txt")
        cls.values = read(MOD / "common" / "script_values" / "zz_te_modern_start_forces_values.txt")
        cls.fields = re.findall(r"te_modern_start_missile_field = \{ TAG = (\w+) STATE = (\w+) LEVELS = (\d+) \}", cls.script)
        cls.rows = [row for group in cls.tools["build_people"].GROUPS for row in cls.tools["build_nations"].read_rows("forces", group)]

    def test_arsenals_are_sipris(self):
        have = re.findall(r"te_modern_start_arsenal = \{ TAG = (\w+) WARHEADS = (\d+)", self.script)
        self.assertEqual(SIPRI_2026, {tag: int(warheads) for tag, warheads in have})

    def test_missile_fields_stand_on_their_countrys_land(self):
        owners = self.tools["build_map"].ownership()
        total = dict.fromkeys(LAUNCHERS, 0)
        for tag, state, levels in self.fields:
            self.assertIn(tag, {owner.rstrip("*") for owner in owners[state]}, state)
            total[tag] += 10 * int(levels)
        self.assertEqual(LAUNCHERS, total)
        self.assertEqual(len(self.fields), len({(tag, state) for tag, state, _ in self.fields}))

    def test_unfielded_warheads_are_the_rest(self):
        have = dict(re.findall(r"c:(\w+) \?= \{ set_variable = \{ name = te_modern_start_unfielded value = (\d+)", self.script))
        self.assertEqual({tag: SIPRI_2026[tag] - n for tag, n in LAUNCHERS.items()}, {tag: int(n) for tag, n in have.items()})

    def test_replaced_script_values_exist_in_the_main_mod_and_sort_after_it(self):
        main = {path.name: read(path) for path in (REPO / "common" / "script_values").glob("*.txt")}
        replaced = [name for name in re.findall(r"^(\w+) = \{", self.values, flags=re.M) if not name.startswith("te_modern_start_")]
        self.assertEqual(5, len(replaced))
        for name in replaced:
            files = [file for file, text in main.items() if re.search(rf"^{name} = ", text, flags=re.M)]
            self.assertEqual(1, len(files), name)
            self.assertLess(files[0], "zz_te_modern_start_forces_values.txt")

    def test_replaced_script_values_keep_the_main_mods_numbers(self):
        taboo = read(REPO / "common" / "script_values" / "nuclear_taboo_values.txt")
        for name in ("nd_taboo_ai_dismantle_burden", "nd_taboo_ai_dismantle_line"):
            number = re.search(rf"^{name} = ([\d.]+)", taboo, flags=re.M)[1]
            self.assertRegex(self.values, rf"{name} = \{{\n\tvalue = {re.escape(number)}\n")

    def test_armies_at_war_start_at_the_front(self):
        self.assertEqual(AT_WAR, {row["tag"] for row in self.rows if row["front"]})
        for path in ("common/history/military_deployments/te_modern_start_forces.txt", "events/te_modern_start_forces_events.txt"):
            self.assertEqual(AT_WAR, set(re.findall(r"te_modern_start_to_front = \{ TAG = (\w+) \}", read(MOD / path))), path)

    def test_every_force_names_a_source_or_says_why_not(self):
        self.assertEqual([], [f"{row['tag']} {row['name']}" for row in self.rows if not row["sources"] and not row["note"]])


if __name__ == "__main__":
    unittest.main()
