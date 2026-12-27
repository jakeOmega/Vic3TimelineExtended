"""Cultural Hegemony's Soft Power and placed institutes (docs/systems/mod_systems/cultural_hegemony.md § Soft
Power): the stock is filled monthly and capped, every act pays what its gate asks, one of each runs at a time, and
an institute is its pact."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VALUES = ROOT / "common/script_values/ch_soft_power_values.txt"
MAIN_VALUES = ROOT / "common/script_values/cultural_hegemony_script_values.txt"
EFFECTS = ROOT / "common/scripted_effects/ch_soft_power_effects.txt"
MAIN_EFFECTS = ROOT / "common/scripted_effects/cultural_hegemony_effects.txt"
SPECIALTY_EFFECTS = ROOT / "common/scripted_effects/ch_specialty_effects.txt"
TRIGGERS = ROOT / "common/scripted_triggers/ch_soft_power_triggers.txt"
ACTIONS = ROOT / "common/diplomatic_actions/ch_soft_power_actions.txt"
SGUIS = ROOT / "common/scripted_guis/ch_soft_power_sguis.txt"
MODIFIERS = ROOT / "common/static_modifiers/ch_soft_power_modifiers.txt"
JE = ROOT / "common/journal_entries/je_cultural_hegemony.txt"
WIDGET = ROOT / "gui/journal_entry_widgets/cultural_hegemony_widget.gui"

TARGET_ACTS = {"charm": "ch_charm_offensive_action", "champion": "ch_champion_movement_action",
               "scholarships": "ch_scholarships_action", "court": "ch_court_bloc_member_action"}
SELF_ACTS = ("renaissance", "rehabilitation", "rally", "festival", "accord")   # the scripted GUI's ops 1 to 5
# The bloc acts do more than pay and start the clock, in one effect each that the panel and the AI share.
BLOC_ACTS = ("festival", "accord")
INSTITUTE = "ch_cultural_institute_action"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def block(text, name):
    return re.search(rf"(?ms)^{re.escape(name)} = \{{.*?^\}}", text).group(0)


class StockTests(unittest.TestCase):
    def test_income_is_the_base_plus_the_share(self):
        values = read(VALUES)
        self.assertRegex(values, r"(?m)^ch_soft_power_income_base = 2$")
        income = block(values, "ch_soft_power_income_full")
        self.assertIn("add = var:ch_total", income)
        # Art, Tourism and Digital Culture pay through a modifier, so their tooltips show it.
        self.assertIn("add = modifier:country_ch_soft_power_income_add", income)
        mods = read(ROOT / "common/static_modifiers/ch_specialty_modifiers.txt")
        carriers = sorted(m.group(1) for m in re.finditer(r"(?ms)^ch_sp_(\w+)_modifier = \{.*?^\}", mods)
                          if "country_ch_soft_power_income_add = 1" in m.group(0))
        self.assertEqual(carriers, ["art", "digital", "tourism"])
        self.assertRegex(income, r"limit = \{ has_variable = ch_signature \}\n\t\tmultiply = 2")
        self.assertRegex(income, r"limit = \{ infamy > ch_soft_power_infamy_line \}\n\t\tmultiply = 0\.5")

    def test_the_cap_is_three_years_of_income_and_at_least_a_hundred(self):
        values = read(VALUES)
        self.assertRegex(values, r"(?m)^ch_soft_power_cap_months = 36$")
        self.assertRegex(values, r"(?m)^ch_soft_power_cap_min = 100$")
        self.assertRegex(block(values, "ch_soft_power_cap"),
                         r"value = ch_soft_power_income_full\n\tmultiply = ch_soft_power_cap_months\n\tmin = ch_soft_power_cap_min")

    def test_a_full_stock_earns_nothing_and_income_never_passes_the_cap(self):
        monthly = block(read(EFFECTS), "ch_soft_power_monthly")
        self.assertRegex(monthly, r"limit = \{ var:ch_soft_power < ch_soft_power_cap \}\n\t\t\tchange_variable = \{ name = ch_soft_power add = ch_soft_power_income \}")
        self.assertIn("set_variable = { name = ch_soft_power value = ch_soft_power_cap }", monthly)
        self.assertIn("limit = { has_journal_entry = je_cultural_hegemony }", monthly)

    def test_without_the_ministry_income_halves_and_the_cap_and_acts_do_not_change(self):
        values = read(VALUES)
        self.assertRegex(values, r"(?m)^ch_soft_power_no_ministry_mult = 0\.5$")
        self.assertRegex(block(values, "ch_soft_power_income"),
                         r"value = ch_soft_power_income_full\n\tif = \{\n\t\tlimit = \{ NOT = \{ has_law = law_type:law_ministry_of_culture \} \}\n"
                         r"\t\tmultiply = ch_soft_power_no_ministry_mult")
        for text in (block(values, "ch_soft_power_income_full"), block(values, "ch_soft_power_cap"),
                     read(TRIGGERS), read(EFFECTS)):
            self.assertNotIn("has_law = law_type:law_ministry_of_culture", text)

    def test_the_monthly_update_runs_it(self):
        self.assertIn("ch_soft_power_monthly = yes", block(read(MAIN_EFFECTS), "ch_monthly_country_update"))


class ActTests(unittest.TestCase):
    def test_each_target_act_pays_what_its_gate_asks_and_starts_its_clock(self):
        actions, values = read(ACTIONS), read(VALUES)
        gate = block(read(TRIGGERS), "ch_possible_soft_power_target_act")
        self.assertIn("var:ch_soft_power >= ch_cost_$KEY$_target", gate)
        self.assertIn("NOT = { has_variable = ch_act_$KEY$_target }", gate)
        for key, action in TARGET_ACTS.items():
            with self.subTest(act=key):
                body = block(actions, action)
                self.assertIn(f"ch_possible_soft_power_target_act = {{ KEY = {key} }}", body)
                self.assertIn(f"change_variable = {{ name = ch_soft_power subtract = ch_cost_{key}_target }}", body)
                self.assertIn(f"set_variable = {{ name = ch_act_{key}_target value = scope:target_country days = ch_act_days }}", body)
                self.assertNotIn("\tpact = {", body, "an act, not a standing pact")
                cost = block(values, f"ch_cost_{key}_target")
                self.assertRegex(cost, rf"value = ch_cost_{key}\n\tdivide = ch_reach_into_target")
                self.assertIn("multiply = ch_cost_institute_discount", cost)

    def test_each_act_on_ourselves_pays_what_its_gate_asks(self):
        gate = block(read(TRIGGERS), "ch_possible_soft_power_act")
        self.assertIn("var:ch_soft_power >= ch_cost_$ACT$", gate)
        self.assertIn("NOT = { has_variable = ch_act_$ACT$ }", gate)
        act = block(read(EFFECTS), "ch_soft_power_act")
        self.assertIn("change_variable = { name = ch_soft_power subtract = ch_cost_$ACT$ }", act)
        self.assertIn("set_variable = { name = ch_act_$ACT$ value = yes days = ch_act_days }", act)
        sgui = block(read(SGUIS), "ch_soft_power_sgui")
        for op, name in enumerate(SELF_ACTS, 1):
            self.assertRegex(sgui, rf"scope:op = {op} \}}\n\t\t\tch_possible_soft_power_act = \{{ ACT = {name} \}}")
            if name in BLOC_ACTS:
                self.assertRegex(sgui, rf"scope:op = {op} \}}\n\t\t\tch_soft_power_{name} = yes")
                self.assertIn(f"ch_soft_power_act = {{ ACT = {name} }}", block(read(EFFECTS), f"ch_soft_power_{name}"))
            else:
                self.assertRegex(sgui, rf"scope:op = {op} \}}\n\t\t\tch_soft_power_act = \{{ ACT = {name} \}}")
            self.assertRegex(read(VALUES), rf"(?m)^ch_cost_{name} = \d+$")
            self.assertIn(f"'(CFixedPoint){op}'", re.search(r"(?ms)^\ttype te_ch_sec_softpower = .*?^\t\}", read(WIDGET)).group(0))

    def test_rehabilitation_does_the_same_for_the_player_and_the_ai(self):
        """Its infamy cut and modifier are written at both callers (two scripted effects fewer)."""
        cut = "change_infamy = ch_rehabilitation_infamy_change\n"
        self.assertEqual(read(SGUIS).count(cut), 1)
        self.assertEqual(read(EFFECTS).count(cut), 1)
        for text in (read(SGUIS), read(EFFECTS)):
            self.assertIn("add_modifier = { name = ch_rehabilitation years = 5 }", text)

    def test_rehabilitation_removes_a_flat_amount_and_never_more_than_we_have(self):
        self.assertRegex(read(VALUES), r"(?m)^ch_rehabilitation_infamy = 10$")
        self.assertEqual(block(read(VALUES), "ch_rehabilitation_infamy_change").split()[3:-1],
                         "value = infamy max = ch_rehabilitation_infamy multiply = -1".split())
        loc = read(ROOT / "localization/english/te_journal_entries_l_english.yml")
        self.assertIn("Up to #v 10#! infamy goes at once.", loc)

    def test_a_renaissance_halves_the_benchmark_and_doubles_establishment(self):
        self.assertRegex(block(read(MAIN_VALUES), "cultural_hegemony_benchmark_mult"),
                         r"limit = \{ has_variable = ch_act_renaissance \}\n\t\t\tmultiply = ch_renaissance_benchmark_mult")
        self.assertRegex(read(VALUES), r"(?m)^ch_renaissance_benchmark_mult = 0\.5$")
        census = block(read(SPECIALTY_EFFECTS), "ch_sp_census_one")
        self.assertEqual(census.count("change_variable = { name = ch_sp_$K$_est add = ch_sp_est_step }"), 2)

    def test_timed_modifiers_are_removed_before_they_are_added(self):
        """A same-name add_modifier stacks."""
        for text in (read(ACTIONS), read(SGUIS), read(EFFECTS)):
            for name in re.findall(r"add_modifier = \{ name = (\w+) years = 5 \}", text):
                # The removal may sit in a hidden_effect beside a custom_tooltip (the bloc's copy).
                self.assertRegex(text, rf"limit = \{{ has_modifier = {name} \}}\n\t+remove_modifier = {name}\n"
                                       rf"(?:\t+\}}\n)+(?:\t+custom_tooltip = \{{\n\t+text = \w+\n)?"
                                       rf"\t+add_modifier = \{{ name = {name} ", name)


class BlocActTests(unittest.TestCase):
    """The Bloc Cultural Festival and the Cultural Accord (owner, 2026-12-20)."""

    def test_costs_and_the_accords_wait(self):
        values = read(VALUES)
        self.assertRegex(values, r"(?m)^ch_cost_festival = 200$")
        self.assertRegex(values, r"(?m)^ch_cost_accord = 400$")
        self.assertRegex(values, r"(?m)^ch_act_accord_days = 3650$")
        self.assertIn("set_variable = { name = ch_act_accord value = yes days = ch_act_accord_days }",
                      block(read(EFFECTS), "ch_soft_power_accord"))

    def test_the_accord_stays_under_the_mandate_cap(self):
        defines = read(ROOT / "common/defines/extra_defines.txt")
        cap = re.search(r"MAX_MANDATES = (\d+)", defines).group(1)
        self.assertRegex(read(VALUES), rf"(?m)^ch_accord_mandate_max = {cap}$")
        extra = block(read(TRIGGERS), "ch_act_accord_extra")
        self.assertIn("is_power_bloc_leader = yes", extra)
        self.assertIn("num_mandates < ch_accord_mandate_max", extra)
        self.assertIn("add_power_bloc_mandate = 1", block(read(EFFECTS), "ch_soft_power_accord"))

    def test_the_festival_lands_on_the_bloc_and_the_capital(self):
        festival = block(read(EFFECTS), "ch_soft_power_festival")
        self.assertIn("add_modifier = { name = ch_bloc_festival years = 5 }", festival)
        self.assertIn("add_modifier = { name = ch_festival_capital years = 2 }", festival)
        self.assertIn("is_in_power_bloc = yes", block(read(TRIGGERS), "ch_act_festival_extra"))
        mods = read(MODIFIERS)
        self.assertIn("power_bloc_mandate_progress_mult = 0.25", block(mods, "ch_bloc_festival"))
        self.assertIn("state_migration_pull_mult = 0.25", block(mods, "ch_festival_capital"))


class CostTextTests(unittest.TestCase):
    """An act's tooltips print the Soft Power it will cost, not the formula (owner, 2026-12-27)."""

    def test_each_act_prints_the_cost_it_charges(self):
        actions = read(ACTIONS)
        loc = read(ROOT / "localization/english/te_miscellaneous_l_english.yml")
        for key in ("institute", "charm", "champion", "scholarships", "court"):
            cost = f"ch_cost_{key}_target"
            self.assertIn(f"change_variable = {{ name = ch_soft_power subtract = {cost} }}", actions)
            for tooltip in (f"ch_act_{key}_pay_tt", f"ch_act_{key}_target_cost_tt"):
                line = re.search(rf'(?m)^ {tooltip}:0 "(.*)"', loc).group(1)
                self.assertIn(f"[SCOPE.ScriptValue('{cost}')|0]", line, tooltip)
                self.assertNotIn("divided", line, tooltip)


class InstituteTests(unittest.TestCase):
    def test_an_institute_is_a_pact_that_takes_influence(self):
        body = block(read(ACTIONS), INSTITUTE)
        self.assertRegex(body, r"\tpact = \{\n\t\tcost = 50\n")
        self.assertIn("ch_institute_count_value < ch_institute_slots", body)
        self.assertIn("change_variable = { name = ch_soft_power subtract = ch_cost_institute_target }", body)
        for kept in ("has_law = law_type:law_ministry_of_culture", "NOT = { has_war_with = scope:target_country }",
                     "NOT = { ch_active_cultural_protectionism = yes }"):
            self.assertGreaterEqual(body.count(kept), 2, f"{kept}: to open and to keep")

    def test_the_count_is_read_from_the_pacts(self):
        count = block(read(VALUES), "ch_institute_count_value")
        self.assertIn("first_country = prev", count)
        self.assertIn(f"is_diplomatic_action_type = {INSTITUTE}", count)

    def test_slots_are_two_and_one_more_at_levels_three_and_five(self):
        slots = block(read(VALUES), "ch_institute_slots")
        self.assertIn("add = 2", slots)
        self.assertEqual(re.findall(r"value >= (\d)", slots), ["3", "5"])

    def test_each_standing_institute_adds_to_the_pull_multiplier(self):
        self.assertRegex(read(JE), r"modifier = ch_institutes_standing\n\t\tvalue = \{\n\t\t\tvalue = ch_institute_count_value\n")
        self.assertRegex(block(read(MODIFIERS), "ch_institutes_standing"), r"country_cultural_pull_mult = 0\.03")

    def test_the_leaders_institute_raises_its_reach_here(self):
        reach = block(read(MAIN_VALUES), "ch_reach_from_src")
        self.assertRegex(reach, rf"who = scope:ch_reach_src\n\t\t\t\t\ttype = {INSTITUTE}\n\t\t\t\t\}}\n\t\t\t\}}\n\t\t\tadd = ch_institute_reach")


if __name__ == "__main__":
    unittest.main()
