"""companions/modern_start_2026: armies, navies and nuclear weapons fit the map, the tables and the main mod."""
import json
import re
import unittest
from unittest import mock

import conftest  # noqa: F401  (stands in for the game's paths)
import test_modern_start_2026 as shared
from test_modern_start_2026 import MOD, REPO

SIPRI_2026 = {"USA": 3700, "RUS": 4400, "GBR": 225, "FRA": 290, "CHI": 620, "BHT": 190, "PAK": 170, "ISR": 90, "NKO": 60}
REAL_PER_WARHEAD = 30
WARHEADS = {tag: round(real / REAL_PER_WARHEAD) for tag, real in SIPRI_2026.items()}
MISSILES = {"USA": 10, "RUS": 10, "CHI": 20, "NKO": 10}
AT_WAR = {"RUS", "UKR", "SUD", "RSF"}


def read(path):
    return path.read_text(encoding="utf-8-sig")


class ModernStartForcesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Not build_economy, which needs SciPy: CI has none
        with mock.patch.object(shared, "TOOLS", ("build_map", "build_nations", "build_people", "build_supply_ships")):
            cls.tools = shared.load_tools()
        cls.script = read(MOD / "common" / "scripted_effects" / "te_modern_start_forces.txt")
        cls.values = read(MOD / "common" / "script_values" / "zz_te_modern_start_forces_values.txt")
        cls.fields = re.findall(r"te_modern_start_missile_field = \{ TAG = (\w+) STATE = (\w+) LEVELS = (\d+) \}", cls.script)
        cls.rows = [row for group in cls.tools["build_people"].GROUPS for row in cls.tools["build_nations"].read_rows("forces", group)]

    def test_arsenals_are_sipris_to_scale(self):
        have = re.findall(r"te_modern_start_arsenal = \{ TAG = (\w+) WARHEADS = (\d+)", self.script)
        self.assertEqual(WARHEADS, {tag: int(warheads) for tag, warheads in have})
        checked = re.findall(r"c:(\w+) \?= \{ var:nuclear_weapon_stockpile = (\d+) ", self.script)
        self.assertEqual(WARHEADS, {tag: int(warheads) for tag, warheads in checked})

    def test_missile_fields_stand_on_their_countrys_land(self):
        owners = self.tools["build_map"].ownership()
        total = dict.fromkeys(MISSILES, 0)
        for tag, state, levels in self.fields:
            self.assertIn(tag, {owner.rstrip("*") for owner in owners[state]}, state)
            total[tag] += 10 * int(levels)
        self.assertEqual(MISSILES, total)
        checked = re.findall(r"c:(\w+) \?= \{ nd_mf_capacity = (\d+) \}", self.script)
        self.assertEqual(MISSILES, {tag: int(n) for tag, n in checked})
        self.assertEqual(len(self.fields), len({(tag, state) for tag, state, _ in self.fields}))

    def test_unfielded_warheads_are_the_rest(self):
        have = dict(re.findall(r"c:(\w+) \?= \{ set_variable = \{ name = te_modern_start_unfielded value = (\d+)", self.script))
        self.assertEqual({tag: WARHEADS[tag] - n for tag, n in MISSILES.items() if WARHEADS[tag] > n}, {tag: int(n) for tag, n in have.items()})

    def test_replaced_script_values_exist_in_the_main_mod_and_sort_after_it(self):
        main = {path.name: read(path) for path in (REPO / "common" / "script_values").glob("*.txt")}
        replaced = [name for name in re.findall(r"^(\w+) = \{", self.values, flags=re.M) if not name.startswith("te_modern_start_")]
        self.assertEqual(6, len(replaced))
        for name in replaced:
            files = [file for file, text in main.items() if re.search(rf"^{name} = ", text, flags=re.M)]
            self.assertEqual(1, len(files), name)
            self.assertLess(files[0], "zz_te_modern_start_forces_values.txt")

    def test_ai_adds_a_twentieth_a_year_and_at_most_half_before_2036(self):
        cap = re.search(r"^nuclear_ai_stockpile_cap = \{\n(.*?)^\}", self.values, flags=re.M | re.S)[1]
        self.assertRegex(cap, r"\thas_variable = te_modern_start_arsenal\s+game_date < 2036\.1\.1\s+\}\s+max = \{\s+"
                              r"value = year\s+subtract = 2026\s+multiply = 0\.05\s+add = 1\s+max = 1\.5\s+"
                              r"multiply = var:te_modern_start_arsenal\s+floor = yes\s+\}")
        # The review never trims below what the cap lets it build.
        line = re.search(r"^nd_taboo_ai_reduce_line_value = \{\n(.*?)^\}", self.values, flags=re.M | re.S)[1]
        self.assertIn("min = nuclear_ai_stockpile_cap", line)

    def test_nobody_opens_with_a_warhead_s_plutonium(self):
        hydrogen = set(re.findall(r"c:(\w+) \?= \{ set_variable = \{ name = nd_hydrogen_fielded", self.script))
        stores = re.findall(r"te_modern_start_plutonium = \{ TAG = (\w+) .* STORE = ([\d.]+) \}", self.script)
        self.assertEqual(set(WARHEADS), {tag for tag, _ in stores})
        for tag, store in stores:
            self.assertLess(float(store), 0.4 if tag in hydrogen else 1, tag)

    def test_replaced_script_values_keep_the_main_mods_numbers(self):
        taboo = read(REPO / "common" / "script_values" / "nuclear_taboo_values.txt")
        for name in ("nd_taboo_ai_dismantle_burden", "nd_taboo_ai_dismantle_line"):
            number = re.search(rf"^{name} = ([\d.]+)", taboo, flags=re.M)[1]
            self.assertRegex(self.values, rf"{name} = \{{\n\tvalue = {re.escape(number)}\n")

    def test_ai_does_not_strike_first(self):
        """The hold rests on the main mod's countdowns: their names, and where the AI's judgment and the event read them."""
        opening = self.script.split("te_modern_start_forces_opening = {")[1].split("\n}")[0]
        effects = read(REPO / "common" / "scripted_effects" / "nuclear_deterrence_effects.txt")
        triggers = read(REPO / "common" / "scripted_triggers" / "nuclear_deterrence_triggers.txt")
        for name, reader in (("nd_monopoly_window_months", "nd_monopoly_window_eligible"),
                             ("nd_first_use_cooldown", "nd_ai_first_use_open")):
            self.assertIn(f"set_variable = {{ name = {name} value = te_modern_start_no_first_use_months }}", opening)
            self.assertIn(f"nd_tick_countdown = {{ VAR = {name} }}", effects)
            body = re.search(rf"^{reader} = \{{\n(.*?)^\}}", triggers, flags=re.M | re.S)[1]
            self.assertRegex(body, rf"NOT = \{{\s*has_variable = {name}\s*\}}")

    def test_ai_threat_trigger_is_the_main_mods_with_the_hold_added(self):
        """The copy has to follow the main mod's trigger, and be read before it: the first definition of a trigger wins."""
        name = "00_a_te_modern_start_nuclear_triggers.txt"
        self.assertLess(name, "nuclear_deterrence_triggers.txt")
        body = re.compile(r"^nd_ai_would_warn = \{\n.*?^\}", flags=re.M | re.S)
        main = body.search(read(REPO / "common" / "scripted_triggers" / "nuclear_deterrence_triggers.txt"))[0]
        copy = body.search(read(MOD / "common" / "scripted_triggers" / name))[0]
        added = re.compile(r"\t+# Added: .*\n\t+te_modern_start_may_threaten_over_war = \{ TARGET = \$TARGET\$ \}\n")
        self.assertEqual(2, len(added.findall(copy)))
        self.assertEqual(main, added.sub("", copy))
        self.assertEqual(main.count("nd_dispute_war_with"), 2, "a third branch over a war needs the hold too")

    def test_armies_at_war_draft_on_their_own_scale(self):
        held = re.findall(r"c:(\w+) \?= \{\s+add_modifier = \{ name = te_modern_start_men_already_called", self.script)
        self.assertEqual(AT_WAR, set(held))

    def test_draft_is_cut_below_what_technologies_add(self):
        """Modifiers add up, so a cut to a fifth has to outweigh the technologies' bonus as well."""
        techs = json.dumps(json.loads(read(REPO / "vanilla_parsed" / "common" / "technologies.json")))
        bonus = sum(float(x) for x in re.findall(r'"state_conscription_rate_mult": \["=", "([\d.]+)"\]', techs))
        modifiers = read(MOD / "common" / "static_modifiers" / "te_modern_start_modifiers.txt")
        cut = float(re.search(r"state_conscription_rate_mult = (-[\d.]+)", modifiers)[1])
        self.assertAlmostEqual(0.2, (1 + bonus + cut) / (1 + bonus))

    def test_battles_and_goals_are_slower_than_vanillas(self):
        vanilla = json.loads(read(REPO / "vanilla_parsed" / "defines.json"))
        text = read(MOD / "common" / "defines" / "zz_te_modern_start_defines.txt")
        for group, name in (("NMilitary", "BATTLE_LETHALITY_MIN"), ("NMilitary", "BATTLE_LETHALITY_MAX"),
                            ("NMilitary", "MIN_MANPOWER_CASUALTY_PER_ROUND"), ("NWar", "DEFAULT_WAR_GOAL_ENFORCEMENT_FILL_PER_WEEK")):
            block = re.search(rf"^{group} = \{{\n(.*?)^\}}", text, flags=re.M | re.S)[1]
            ours = float(re.search(rf"^\t{name} = ([\d.]+)", block, flags=re.M)[1])
            self.assertAlmostEqual(float(vanilla[group][name]) / 5, ours, msg=name)

    def test_irredentism_trigger_is_the_main_mods_with_the_wait_added(self):
        name = "00_a_te_modern_start_irredentism_triggers.txt"
        self.assertLess(name, "irredentism_triggers.txt")
        body = re.compile(r"^irredentist_unifier_can_act = \{\n.*?^\}", flags=re.M | re.S)
        main = body.search(read(REPO / "common" / "scripted_triggers" / "irredentism_triggers.txt"))[0]
        copy = body.search(read(MOD / "common" / "scripted_triggers" / name))[0]
        added = re.compile(r"\t# Added: .*\n\tOR = \{\n\t\tis_ai = no\n\t\tte_ai_may_found_unions = yes\n\t\}\n")
        self.assertEqual(1, len(added.findall(copy)))
        self.assertEqual(main, added.sub("", copy))

    def test_the_hold_on_first_use_is_kept_up(self):
        keep = self.script.split("te_modern_start_keep_nuclear_hold = {")[1].split("\n}")[0]
        self.assertIn("is_ai = yes", keep)
        for name in ("nd_monopoly_window_months", "nd_first_use_cooldown"):
            self.assertIn(f"set_variable = {{ name = {name} value = 12 }}", keep)
        pulse = "".join(read(p) for p in (MOD / "common/on_actions").glob("zz_te_modern_start_forces*.txt"))
        self.assertLess(pulse.index("te_modern_start_forces_check = yes"), pulse.index("te_modern_start_keep_nuclear_hold = yes"))

    def test_armies_at_war_start_at_the_front(self):
        self.assertEqual(AT_WAR, {row["tag"] for row in self.rows if row["front"]})
        for path in ("common/history/military_deployments/te_modern_start_forces.txt", "events/te_modern_start_forces_events.txt"):
            self.assertEqual(AT_WAR, set(re.findall(r"te_modern_start_to_front = \{ TAG = (\w+) \}", read(MOD / path))), path)

    def test_every_navy_opens_with_supply_ships_and_a_shipyard(self):
        tool = self.tools["build_supply_ships"]
        self.assertEqual([], tool.problems())
        for path, text in tool.outputs().items():
            self.assertEqual(text, read(path), "run tools/build_supply_ships.py")
        table = read(tool.GAME_FILE)
        yards = set(re.findall(r"te_modern_start_navy_yard = \{ TAG = (\w+)", table))
        self.assertEqual({row["tag"] for row in self.rows if row["kind"] == "fleet"}, set(re.findall(r"te_modern_start_supply = \{ TAG = (\w+)", table)))
        self.assertEqual(set(tool.fleets()) - tool.builders(), yards)
        self.assertIn("USA", tool.builders())

    def test_supply_ships_carry_what_the_table_reckons_with(self):
        types = json.loads((REPO / "vanilla_parsed" / "common" / "ship_types.json").read_text(encoding="utf-8"))
        self.assertEqual(["=", str(self.tools["build_supply_ships"].CARRIES)],
                         types["ship_type_supply_ship"][1]["modifier"][1]["ship_supply_capacity_add"])

    def test_every_force_names_a_source_or_says_why_not(self):
        self.assertEqual([], [f"{row['tag']} {row['name']}" for row in self.rows if not row["sources"] and not row["note"]])


if __name__ == "__main__":
    unittest.main()
