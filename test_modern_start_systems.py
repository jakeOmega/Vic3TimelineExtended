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

    def test_the_food_reserve_stands(self):
        self.assertIn("set_global_variable = un_inst_food_reserve", block(self.effects, "te_modern_start_seed_un"))
        self.assertIn("has_global_variable = un_inst_food_reserve", read(REPO / "common/scripted_triggers/un_economy_triggers.txt"))

    def test_the_development_fund_stands_and_is_logged(self):
        self.assertIn("set_global_variable = un_inst_development_fund", block(self.effects, "te_modern_start_seed_un"))
        self.assertIn("has_global_variable = un_inst_development_fund", read(REPO / "common/scripted_triggers/un_economy_triggers.txt"))
        # What the log line reads is the main mod's
        written = read(REPO / "common/scripted_effects/un_economy_effects.txt")
        for name in ("un_dev_fund_grant", "un_dev_fund_contributors", "un_dev_fund_recipients"):
            self.assertIn(f"name = {name} value", written)
        self.assertIn("un_dev_fund_pot_weekly_value = {", read(REPO / "common/script_values/un_economy_values.txt"))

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

    def test_players_see_the_security_council_from_the_first_day(self):
        self.assertIn("set_variable = un_permanent_member_modifier_on", self.effects)
        self.assertRegex(block(self.effects, "te_modern_start_systems_opening"),
                         r"limit = \{ te_united_nations_on = yes \}\s+un_p5_display_refresh = yes")

    def test_the_three_canals_are_open(self):
        """An artificial strait opens only with its building, and only its owner may hold the land on both sides."""
        canals = read(MOD / "common/history/buildings/te_modern_start_canals.txt")
        states = "".join(read(path) for path in (MOD / "common/history/states").glob("*.txt"))
        # The two shores of canal_suez, canal_panama and canal_kiel in vanilla's common/strait_definitions
        for key, state, tag, shores in (("suez", "SINAI", "EGY", ("xC01060", "x8ED45E")), ("panama", "PANAMA", "PNM", ("xD0EF40", "x910E14")),
                                        ("kiel", "SCHLESWIG_HOLSTEIN", "GER", ("x804160", "xBFCC21"))):
            with self.subTest(key):
                self.assertRegex(canals, rf's:STATE_{state} = \{{\s*region_state:{tag} = \{{\s*create_building = \{{\s*'
                                         rf'building = "building_{key}_canal"\s*add_ownership = \{{ country = \{{ country = "c:{tag}" levels = 1')
                here = re.search(rf"^\ts:STATE_{state} = \{{\n(.*?)^\t\}}", states, re.M | re.S)[1]
                land = re.search(rf"country = c:{tag}\s*owned_provinces = \{{([^}}]*)\}}", here)[1].split()
                self.assertLessEqual(set(shores), set(land))
        self.assertIn("te_modern_start_selfcheck_canals = yes", block(self.effects, "te_modern_start_systems_opening"))


if __name__ == "__main__":
    unittest.main()
