"""companions/modern_start_2026: the UN, climate, space and the other systems fit their tables and the main mod."""
import csv
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"
TOOL = MOD / "tools" / "build_systems.py"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def block(text, name):
    """The body of a top-level `name = { }`."""
    return re.search(rf"^{name} = {{$(.*?)^}}", text, re.M | re.S)[1]


class ModernStartSystemsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = read(MOD / "common/scripted_effects/te_modern_start_systems_records.txt")
        cls.effects = read(MOD / "common/scripted_effects/te_modern_start_systems.txt")

    def test_written_files_match_the_tables(self):
        run = subprocess.run([sys.executable, str(TOOL), "--check"], capture_output=True, text=True, timeout=60)
        self.assertEqual(0, run.returncode, run.stdout + run.stderr)

    def test_conventions_are_the_main_mods(self):
        ratified = block(read(REPO / "common/scripted_effects/un_vote_effects.txt"), "un_apply_ratified_conventions")
        known = set(re.findall(r"has_global_variable = (un_agency_\w+)\s+NOT = { has_variable = (un_\w+_modifier_on) }", ratified))
        ours = set(re.findall(r"set_global_variable = (un_agency_\w+)\n(?:(?!set_global_variable).)*?set_variable = (un_\w+_modifier_on)",
                              self.records, re.S))
        self.assertEqual(14, len(ours))
        self.assertLessEqual(ours, known)

    def test_permanent_members_belong(self):
        five = set(re.findall(r"c:(\w+) \?= {\s*(?:set_variable = un_headquarters_modifier_on\s*)?te_modern_start_permanent_seat", self.effects))
        self.assertEqual({"USA", "RUS", "CHI", "GBR", "FRA"}, five)
        outside = block(self.records, "te_modern_start_un_records").split("set_variable = un_member_modifier_on")[0]
        self.assertFalse(five & set(re.findall(r"c:(\w+)", outside)))

    def test_outsiders_carry_the_main_mods_mark(self):
        mark = "un_unrecognized_government"
        self.assertIn(mark, block(read(REPO / "common/scripted_triggers/un_membership_triggers.txt"), "un_government_unrecognized"))
        marked = block(self.records, "te_modern_start_un_records").split(f"set_variable = {mark}")
        self.assertEqual(2, len(marked))
        self.assertEqual(15, len(re.findall(r"c:\w+", marked[0].split("set_variable = un_member_modifier_on")[1])))

    def test_marks_and_milestones_are_read_by_the_main_mod(self):
        script = "".join(read(p) for folder in ("common/scripted_effects", "common/scripted_triggers", "common/journal_entries",
                                                "common/on_actions", "common/script_values")
                         for p in (REPO / folder).glob("*.txt"))
        marks = set(re.findall(r"name = (\w+) value = yes", block(self.records, "te_modern_start_country_marks")))
        marks |= {"sr_completed_" + m for m in re.findall(r"MILESTONE = (\w+)", self.effects)}
        marks |= {"gw_t_adapted", "gw_t_warm_gap_last", "gw_g_emis_prev", "gw_g_global_emis", "gw_mild_event_fired", "gw_moderate_event_fired",
                  "colonial_empire_completed", "decol_collapse_grace", "un_igo_age", "un_hq_country", "sol_expectations_shift"}
        for name in marks:
            self.assertRegex(script, rf"\b{name}\b", name)

    def test_renewable_policies_are_in_the_economy_plan(self):
        """The plan builds fewer wind and solar plants where the policy makes each give more, by the main mod's own figures."""
        rows = list(csv.DictReader((MOD / "data/systems/renewable_policies.csv").open(encoding="utf-8")))
        self.assertEqual(len(rows), len({r["tag"] for r in rows}))
        for r in rows:
            self.assertTrue(r["scheme"] and r["sources"].startswith("https://"), r["tag"])
        marked = block(self.records, "te_modern_start_country_marks").split("set_variable = { name = gw_renewable_investment_policy")[0]
        self.assertEqual({r["tag"] for r in rows}, set(re.findall(r"c:(\w+)", marked.rsplit("limit = {", 1)[1])))
        modifier = block(read(REPO / "common/static_modifiers/extra_modifiers.txt"), "renewable_investment_modifier")
        theirs = {b: float(x) for b, x in re.findall(r"^\s*(building_(?!group_)\w+)_throughput_add = (-?[\d.]+)", modifier, re.M)}
        ours = re.search(r"^CLIMATE_POLICY = {(.*)}", read(MOD / "tools/build_economy.py"), re.M)[1]
        self.assertEqual(theirs, {b: float(x) for b, x in re.findall(r'"(\w+)": (-?[\d.]+)', ours)})

    def test_first_year_emissions_are_what_the_ai_reads(self):
        counted = block(self.effects, "te_modern_start_count_emissions")
        self.assertIn("gw_snapshot_country_emissions_effect = yes", counted)
        snapshot = block(read(REPO / "common/scripted_effects/global_warming_effects.txt"), "gw_snapshot_country_emissions_effect")
        for name in ("gw_disp_country_emis", "gw_capture_cost_pct"):
            self.assertIn(f"name = {name}", snapshot)
        share = block(read(REPO / "common/script_values/global_warming_ai_values.txt"), "gw_ai_capture_standard_share")
        for name in ("var:gw_disp_country_emis", "global_var:gw_g_global_emis"):
            self.assertIn(name, share)
        self.assertNotIn("greenhouse_gas_emissions", counted, "this must not warm the world")
        # GDP reads low in the opening months, so the cost is counted again up to the day it is checked
        month = block(read(MOD / "common/on_actions/zz_te_modern_start_systems_on_actions.txt"), "te_modern_start_systems_month")
        self.assertIn("game_date < 2026.4.15", month)
        self.assertLess(month.index("te_modern_start_count_emissions = yes"), month.index("te_modern_start_selfcheck_emissions = yes"))
        self.assertRegex(month, r"has_game_rule = global_warming_enabled\s+game_date >= 2026\.4\.1\s")

    def test_emissions_are_the_main_mods_times_one_factor(self):
        """The add-on replaces the main mod's formula, so a change there has to be brought over."""
        def lines(path):
            body = re.sub(r"#.*", "", block(read(path), "gw_state_greenhouse_gas_emissions"))
            return " ".join(body.split())
        ours = lines(MOD / "common/script_values/zz_te_modern_start_systems.txt")
        factor = "multiply = { value = 1 owner = { value = te_modern_start_carbon } } "
        self.assertEqual(1, ours.count(factor))
        self.assertLess(ours.index("gw_state_household_greenhouse_gas_emissions"), ours.index(factor))
        self.assertLess(ours.index(factor), ours.index("state_atmospheric_carbon_capture_add"))
        self.assertEqual(lines(REPO / "common/script_values/extra_script_values.txt"), ours.replace(factor, ""))

    def test_emission_factors_leave_the_worlds_total_alone(self):
        rows = list(csv.DictReader((MOD / "data/systems/emissions.csv").open(encoding="utf-8")))
        named = [tag for r in rows for tag in r["countries"].split()]
        self.assertEqual(len(named), len(set(named)))
        self.assertEqual(1, sum(not r["countries"] for r in rows))
        written = {float(x) for x in re.findall(r"^\t+value = ([\d.]+)$", read(MOD / "common/script_values/te_modern_start_carbon_values.txt"), re.M)}
        total = 0
        for r in rows:
            factor = round(float(r["real_share"]) / float(r["game_share"]), 2)
            self.assertIn(factor, written, r["who"])
            total += factor * float(r["game_share"])
        self.assertAlmostEqual(100, total, delta=1)
        union = next(set(r["countries"].split()) for r in rows if r["who"] == "European Union")
        blocs = read(MOD / "common/history/power_blocs/te_modern_start_power_blocs.txt")
        self.assertEqual(union, set(re.findall(r"c:([A-Z]{3})\b", blocs)))

    def test_each_treaty_has_a_name_and_two_countries(self):
        treaties = read(MOD / "common/history/treaties/te_modern_start_treaties_other.txt")
        loc = read(MOD / "localization/english/te_modern_start_systems_l_english.yml")
        pairs = re.findall(r"name = (\w+)\s+first_country = c:(\w+)\s+second_country = c:(\w+)", treaties)
        self.assertEqual(treaties.count("create_treaty"), len(pairs))
        self.assertEqual(len(pairs), len({frozenset(p[1:]) for p in pairs}))
        self.assertEqual({p[0] for p in pairs} | {"te_modern_start_treaty_transit"}, set(re.findall(r"^ (\w+):", loc, re.M)))

    def test_landlocked_countries_have_a_way_to_the_sea(self):
        with (MOD / "data/systems/transit.csv").open(encoding="utf-8", newline="") as f:
            rows = {row["tag"]: row["through"].split() for row in csv.DictReader(f)}
        bloc = read(next((MOD / "common/history/power_blocs").glob("*.txt")))
        junior = set(re.findall(r"member = c:(\w+)", bloc)) - {"GER"}
        self.assertGreater(len(junior), 20)
        for tag, through in rows.items():
            self.assertNotIn(through[-1], rows, f"{tag}'s route ends in a landlocked country")
            self.assertFalse(junior & {tag, *through}, f"{tag}: the game refuses transit through a junior of a customs union")
            for near, far in zip(through, through[1:]):
                # Uzbekistan borders Kazakhstan, though its own goods go another way
                if (near, far) != ("UZB", "KAZ"):
                    self.assertIn(far, rows[near], f"{near} can't pass {tag}'s goods on to {far}")
        treaties = read(MOD / "common/history/treaties/te_modern_start_treaties_transit.txt")
        self.assertEqual(sum(map(len, rows.values())), treaties.count("article = transit_rights"))


if __name__ == "__main__":
    unittest.main()
