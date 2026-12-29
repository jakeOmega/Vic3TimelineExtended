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
               "scholarships": "ch_scholarships_action", "court": "ch_court_bloc_member_action",
               "cover": "ch_institute_cover_action", "mediation": "ch_offer_mediation_action"}
SELF_ACTS = ("renaissance", "rehabilitation", "rally", "festival", "accord",   # the scripted GUI's ops 1 to 5
             "language", "conversation", "treasure")   # 6 to 8
# These do more than pay and start the clock, in one effect each that the panel and the AI share.
OWN_EFFECT_ACTS = ("festival", "accord", "conversation", "treasure")
# World Campaign: ops 9 to 12, the act's causes 1 to 4 and what each needs.
CAUSES = ("colonial", "colonial", "nuclear", "nuclear")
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
        self.assertRegex(block(values, "ch_soft_power_income_gross"),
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

    def test_the_ai_makes_no_friendly_act_toward_a_country_it_works_against(self):
        gate = block(read(TRIGGERS), "ch_ai_hostile_to_target")
        for attitude in ("antagonistic", "belligerent", "domineering", "rebellious"):
            self.assertIn(f"attitude = {attitude} }}", gate)
        self.assertIn("type = damage_relations is_initiator = yes", gate)
        self.assertIn("type = rivalry", gate)
        hostile = {TARGET_ACTS["champion"], TARGET_ACTS["cover"]}
        for action in {INSTITUTE, *TARGET_ACTS.values()}:
            with self.subTest(action=action):
                body = block(read(ACTIONS), action)
                chooses = body[body.index("will_propose = {"):body.index("propose_score = {")]
                self.assertEqual("ch_ai_hostile_to_target = no" in chooses, action not in hostile)

    def test_the_ai_closes_an_institute_in_a_country_it_works_against(self):
        body = block(read(ACTIONS), INSTITUTE)
        breaks = body[body.index("will_break = {"):body.index("propose_score = {")]
        self.assertIn("influence < 0", breaks)
        self.assertIn("ch_ai_hostile_to_target = yes", breaks)
        self.assertIn("NOT = { ch_cover_in = { TARGET = scope:target_country } }", breaks)
        # an overlord's institute in its own subject works against liberty desire
        self.assertRegex(block(read(TRIGGERS), "ch_ai_hostile_to_target"),
                         r"attitude = domineering \}\s+NOT = \{ scope:target_country = \{ is_subject_of = root \} \}")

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
            if name in OWN_EFFECT_ACTS:
                self.assertRegex(sgui, rf"scope:op = {op} \}}\n\t\t\tch_soft_power_{name} = yes")
                self.assertIn(f"ch_soft_power_act = {{ ACT = {name} }}", block(read(EFFECTS), f"ch_soft_power_{name}"))
            else:
                self.assertRegex(sgui, rf"scope:op = {op} \}}\n\t\t\tch_soft_power_act = \{{ ACT = {name} \}}")
            self.assertRegex(read(VALUES), rf"(?m)^ch_cost_{name} = \d+$")
            self.assertIn(f"'(CFixedPoint){op}'", re.search(r"(?ms)^\ttype te_ch_sec_softpower = .*?^\t\}", read(WIDGET)).group(0))

    def test_the_panel_prints_the_time_left_on_each_act(self):
        """Every act stores the day its clock ends for as long as the clock runs, and the panel reads it."""
        values, actions, effects = read(VALUES), read(ACTIONS), read(EFFECTS)
        section = re.search(r"(?ms)^\ttype te_ch_sec_softpower = .*?^\t\}", read(WIDGET)).group(0)
        loc = read(ROOT / "localization/english/te_journal_entries_l_english.yml")
        self.assertIn("set_variable = { name = ch_act_$ACT$_ends value = ch_act_end_day days = ch_act_days }",
                      block(effects, "ch_soft_power_act"))
        for name in ("accord", "treasure"):   # their own, longer clocks
            self.assertIn(f"set_variable = {{ name = ch_act_{name}_ends value = ch_act_{name}_end_day days = ch_act_{name}_days }}",
                          block(effects, f"ch_soft_power_{name}"))
            self.assertIn(f"add = ch_act_{name}_days", block(values, f"ch_act_{name}_end_day"))
        for name in SELF_ACTS + ("campaign",):
            with self.subTest(act=name):
                left = block(values, f"ch_act_{name}_months_left")
                self.assertIn(f"has_variable = ch_act_{name}\n", left)
                self.assertIn(f"add = var:ch_act_{name}_ends", left)
                button = (f"text = \"[SelectLocalization( GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue('ch_act_{name}"
                          f"_months_left'), '(CFixedPoint)0' ), 'ch_act_left_{name}', 'ch_act_btn_begin' )]\"")
                self.assertEqual(section.count(button), len(CAUSES) if name == "campaign" else 1)
        for key, action in TARGET_ACTS.items():
            with self.subTest(act=key):
                self.assertIn(f"set_variable = {{ name = ch_act_{key}_ends value = ch_act_end_day days = ch_act_days }}",
                              block(actions, action))
                self.assertIn(f"has_variable = ch_act_{key}_target\n", block(values, f"ch_act_{key}_months_left"))
                self.assertRegex(loc, rf"(?m)^ je_ch_softpower_running_{key}:0 .*'ch_act_left_{key}', 'te_tt_blank'")
        # each button names the act its op begins
        for op, name in enumerate(SELF_ACTS + ("campaign",) * len(CAUSES), 1):
            self.assertRegex(section, rf"tooltip = [^\n]*'\(CFixedPoint\){op}'[^\n]*\n\t+text = [^\n]*'ch_act_left_{name}'")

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
        for key in ("institute", "charm", "champion", "scholarships", "court", "cover", "mediation"):
            cost = f"ch_cost_{key}_target"
            self.assertIn(f"change_variable = {{ name = ch_soft_power subtract = {cost} }}", actions)
            for tooltip in (f"ch_act_{key}_pay_tt", f"ch_act_{key}_target_cost_tt"):
                line = re.search(rf'(?m)^ {tooltip}:0 "(.*)"', loc).group(1)
                self.assertIn(f"[SCOPE.ScriptValue('{cost}')|0]", line, tooltip)
                self.assertNotIn("divided", line, tooltip)


def number(text, name):
    return float(re.search(rf"(?m)^{name} = (-?[\d.]+)$", text).group(1))


class NewActTests(unittest.TestCase):
    """The six acts of 2026-12-27."""

    def setUp(self):
        self.values, self.effects = read(VALUES), read(EFFECTS)
        self.misc = read(ROOT / "localization/english/te_miscellaneous_l_english.yml")
        self.je = read(ROOT / "localization/english/te_journal_entries_l_english.yml")

    def loc(self, key):
        return re.search(rf'(?m)^ {key}:0 "(.*)"$', self.je + "\n" + self.misc).group(1)

    def test_a_campaigns_four_causes_share_one_clock_and_one_price(self):
        sgui = block(read(SGUIS), "ch_soft_power_sgui")
        panel = re.search(r"(?ms)^\ttype te_ch_sec_softpower = .*?^\t\}", read(WIDGET)).group(0)
        for cause, kind in enumerate(CAUSES, 1):
            op = cause + 8
            self.assertRegex(sgui, rf"scope:op = {op} \}}\n\t\t\tch_possible_soft_power_act = \{{ ACT = campaign \}}\n"
                                   rf"\t\t\tch_campaign_cause_open = \{{ CAUSE = {kind} \}}")
            self.assertRegex(sgui, rf"scope:op = {op} \}}\n\t\t\tch_soft_power_campaign = \{{ CAUSE = {cause} \}}")
            self.assertIn(f"'(CFixedPoint){op}'", panel)
            self.assertIn(f"je_ch_softpower_act_campaign_{cause}", panel)
        body = block(self.effects, "ch_soft_power_campaign")
        self.assertIn("ch_soft_power_act = { ACT = campaign }", body)
        self.assertIn("set_variable = { name = ch_campaign_cause value = $CAUSE$ days = ch_act_days }", body)

    def test_opposite_causes_subtract_and_the_result_is_capped(self):
        month = block(self.effects, "ch_campaign_monthly")
        for kind in ("colonial", "nuclear"):
            self.assertIn(f"name = ch_campaign_{kind} add = var:ch_total", month)
            self.assertIn(f"name = ch_campaign_{kind} subtract = var:ch_total", month)
            effect = block(self.values, f"ch_campaign_{kind}_effect")
            self.assertIn(f"multiply = ch_campaign_{kind}_per_point", effect)
            self.assertIn(f"max = ch_campaign_{kind}_cap", effect)
        # against colonialism lowers the bar; banning the bomb raises the taboo
        self.assertLess(number(self.values, "ch_campaign_colonial_per_point"), 0)
        self.assertGreater(number(self.values, "ch_campaign_nuclear_per_point"), 0)
        # the zeroing stands outside the rule, so a rule switched off mid-game ends every campaign's effect
        self.assertLess(month.index("name = ch_campaign_nuclear value = 0"), month.index("te_cultural_hegemony_on = yes"))
        colonial = read(ROOT / "common/script_values/colonial_empire_values.txt")
        cap = number(self.values, "ch_campaign_colonial_cap")
        self.assertEqual(number(colonial, "colonial_pillar_campaigns_max"), cap)
        self.assertEqual(number(colonial, "colonial_pillar_campaigns_min"), -cap)
        self.assertIn(f"#v {cap:g}#!", self.loc("je_colonial_empire_drift_campaigns_tt"))

    def test_each_branch_of_the_conversation_is_the_formula(self):
        base, per = number(self.values, "ch_conversation_base"), number(self.values, "ch_conversation_per_power")
        body = block(self.effects, "ch_soft_power_conversation")
        branches = re.findall(r"ch_conversation_powers >= (\d) \}\n\t\tadd_enactment_modifier = "
                              r"\{ name = ch_national_conversation multiplier = (\d+) \}", body)
        self.assertEqual([(int(n), int(m)) for n, m in branches], [(n, base + per * n) for n in (5, 4, 3, 2, 1)])
        self.assertRegex(body, rf"else = \{{\n\t\tadd_enactment_modifier = \{{ name = ch_national_conversation multiplier = {base:g} \}}")
        self.assertIn("country_law_enactment_success_add = 0.01", block(read(MODIFIERS), "ch_national_conversation"))
        powers = block(self.values, "ch_conversation_powers")
        for rank in range(1, 6):
            self.assertIn(f"global_var:ch_rank_{rank} = {{ has_law = PREV.currently_enacting_law.type }}", powers)

    def test_a_treasure_is_its_states_modifier_and_counts_with_the_monuments(self):
        self.assertIn("limit = { has_modifier = ch_world_treasure }\n\t\t\t\tadd = ch_treasure_pull",
                      block(read(MAIN_VALUES), "cultural_pull_from_monuments"))
        self.assertIn("NOT = { has_modifier = ch_world_treasure }", block(read(TRIGGERS), "ch_treasure_candidate"))
        body = block(self.effects, "ch_soft_power_treasure")
        self.assertIn("set_variable = { name = ch_act_treasure value = yes days = ch_act_treasure_days }", body)
        self.assertIn("limit = { ch_treasure_candidate = yes }", body)

    def test_a_language_campaign_moves_the_lingua_francas_step(self):
        step = block(read(MAIN_VALUES), "ch_lf_step")
        for name in ("ch_lf_step_up", "ch_lf_step_down", "ch_lf_campaign_step_up", "ch_lf_campaign_step_down"):
            self.assertIn(f"add = {name}\n", step)
        main = read(MAIN_VALUES)
        # a speaker's campaign holds the decline off exactly; the leader's side doubles it
        self.assertEqual(number(main, "ch_lf_campaign_step_down"), -number(main, "ch_lf_step_down"))
        census = block(read(MAIN_EFFECTS), "ch_yearly_global_update")
        self.assertEqual(census.count("name = ch_lf_progress add = ch_lf_step }"), 2)
        self.assertIn('text = "je_ch_lingua_franca"', read(WIDGET))

    def test_cover_needs_our_own_institute_and_falls_with_it(self):
        gate = block(read(TRIGGERS), "ch_cover_in")
        self.assertIn(f"type = {INSTITUTE} is_initiator = yes", gate)
        covert = read(ROOT / "common/script_values/covert_warfare_script_values.txt")
        self.assertIn("subtract = ch_cover_detect_points", block(covert, "covert_operation_detection_chance"))
        effects = read(ROOT / "common/scripted_effects/covert_warfare_effects.txt")
        self.assertIn("subtract = ch_cover_upkeep_saving", block(effects, "covert_refresh_priority_cost"))
        events = read(ROOT / "events/covert_warfare_events.txt")
        caught = events[events.index("limit = { ch_cover_in = { TARGET = scope:detected_by_country } }"):][:1200]
        for part in (f"type = {INSTITUTE}", "remove_variable = ch_act_cover_target", "value = ch_cover_blown_stock"):
            self.assertIn(part, caught)
        text = self.loc("ch_act_cover_effect_tt")
        for shown in (number(self.values, "ch_cover_detect_reduction"), number(self.values, "ch_cover_blown_loss"),
                      -number(self.values, "ch_cover_blown_relations"), 100 * number(self.values, "ch_cover_upkeep_saving")):
            self.assertRegex(text, rf"#[GR] {shown:g}%?#!")

    def test_mediation_drains_both_and_pays_on_peace(self):
        hook = block(read(ROOT / "common/script_values/zz_te_war_support_injections.txt"), "war_support_from_journal_entries")
        self.assertIn('value = ch_mediation_war_support\n\t\t\tdesc = "WAR_SUPPORT_TE_MEDIATION"', hook)
        action = block(read(ACTIONS), TARGET_ACTS["mediation"])
        self.assertEqual(action.count("set_variable = { name = ch_mediated_with"), 2)
        monthly = block(self.effects, "ch_soft_power_monthly")
        self.assertIn("NOT = { has_war_with = PREV.var:ch_mediation_foe }", monthly)
        self.assertIn("value = ch_mediation_stock", monthly)
        self.assertIn("remove_variable = ch_mediated_with", monthly)
        text = self.loc("ch_act_mediation_effect_tt")
        self.assertIn(f"#v {-number(self.values, 'ch_mediation_war_support'):g}#!", text)
        self.assertIn(f"#G {number(self.values, 'ch_mediation_refund'):g}#!", text)

    def test_every_price_in_the_panel_is_the_price_charged(self):
        for name in ("language", "conversation", "treasure", "campaign"):
            cost = f"{number(self.values, 'ch_cost_' + name):g}"
            self.assertIn(cost, self.loc(f"ch_act_{name}_cost_tt"))
            self.assertIn(cost, self.loc(f"ch_act_{name}_effect_tt"))
            row = "campaign_1" if name == "campaign" else name
            self.assertIn(f"Costs #v {cost}#!", self.loc(f"je_ch_softpower_act_{row}_tt"))


class InstituteTests(unittest.TestCase):
    def test_an_institute_is_a_pact_that_takes_influence(self):
        body = block(read(ACTIONS), INSTITUTE)
        self.assertRegex(body, r"\tpact = \{\n\t\tcost = 50\n")
        self.assertIn("change_variable = { name = ch_soft_power subtract = ch_cost_institute_target }", body)
        for kept in ("has_law = law_type:law_ministry_of_culture", "NOT = { has_war_with = scope:target_country }",
                     "NOT = { ch_active_cultural_protectionism = yes }"):
            self.assertGreaterEqual(body.count(kept), 2, f"{kept}: to open and to keep")

    def test_the_count_is_read_from_the_pacts(self):
        count = block(read(VALUES), "ch_institute_count_value")
        self.assertIn("first_country = prev", count)
        self.assertIn(f"is_diplomatic_action_type = {INSTITUTE}", count)

    def test_upkeep_rises_with_each_institute_past_the_free_ones(self):
        """Jake, 2026-12-28: no hard limit; with 3 free, 2 a month at four, 5 at five, 9 at six."""
        values = read(VALUES)
        self.assertRegex(values, r"(?m)^ch_institute_upkeep_step = 0\.5$")

        def run(name, count, free):
            total = 0.0
            for op, arg in re.findall(r"(?m)^\t(\w+) = (\S+)$", block(values, name)):
                arg = {"ch_institute_count_value": count, "ch_institute_count_next": count + 1,
                       "ch_institute_free": free, "ch_institute_upkeep_step": 0.5}.get(arg) if arg[0] == "c" else float(arg)
                total = {"value": arg, "add": total + arg, "subtract": total - arg,
                         "multiply": total * arg, "min": max(total, arg)}[op]
            return total

        self.assertEqual([run("ch_institute_upkeep", n, 3) for n in range(8)], [0, 0, 0, 0, 2, 5, 9, 14])
        self.assertEqual([run("ch_institute_upkeep_next", n, 3) for n in range(7)], [0, 0, 0, 2, 5, 9, 14])
        self.assertNotIn("ch_institute_free", block(read(ACTIONS), INSTITUTE), "a soft limit, never a gate")

    def test_upkeep_comes_off_the_income_and_not_the_cap(self):
        values = read(VALUES)
        self.assertIn("value = ch_soft_power_income_gross\n\tsubtract = ch_institute_upkeep\n", block(values, "ch_soft_power_income"))
        self.assertNotIn("upkeep", block(values, "ch_soft_power_cap"))

    def test_debt_closes_the_newest_at_a_years_income_and_the_ais_at_once(self):
        effects, values = read(EFFECTS), read(VALUES)
        self.assertRegex(block(effects, "ch_soft_power_monthly"),
                         r"limit = \{ ch_soft_power_income < 0 \}\s+change_variable = \{ name = ch_soft_power add = ch_soft_power_income \}"
                         r"[^{}]*if = \{\s+limit = \{\s+var:ch_soft_power < 0\s+OR = \{\s+is_ai = yes"
                         r"\s+ch_soft_power_debt >= ch_soft_power_debt_limit\s+\}\s+\}\s+ch_soft_power_close_newest = yes")
        self.assertRegex(block(values, "ch_soft_power_debt_limit"), r"value = ch_soft_power_income_gross\n\tmin = 1\n\tmultiply = 12")
        self.assertRegex(block(values, "ch_soft_power_debt_share"), r"divide = ch_soft_power_debt_limit\n\tmax = 1")
        penalty = block(read(MODIFIERS), "ch_soft_power_debt_penalty")
        for line in ("country_infamy_generation_mult = 1\n", "country_infamy_decay_mult = -0.5\n",
                     "country_improve_relations_speed_mult = -0.5\n"):
            self.assertIn(line, penalty)

    def test_the_hosts_list_is_rewritten_in_order_and_never_edited(self):
        record = block(read(EFFECTS), "ch_institute_record")
        self.assertNotIn("remove_list_variable", record)
        self.assertLess(record.rindex("clear_variable_list"),
                        record.index("add_to_variable_list = { name = ch_institute_hosts target = scope:target_country }"))
        self.assertIn("ch_institute_record = yes", block(read(ACTIONS), INSTITUTE))

    def test_no_clamp_clears_a_debt(self):
        for path in ("common/scripted_effects/ch_world_event_effects.txt", "events/te_lum_stand_events.txt"):
            text = read(ROOT / path)
            for at in re.finditer(r"clamp_variable = \{ name = ch_soft_power min = 0", text):
                self.assertIn("var:ch_soft_power > 0", text[max(0, at.start() - 420):at.start()], path)
        self.assertRegex(block(read(VALUES), "ch_cover_blown_stock"), r"min = \{\s+value = ch_soft_power_value\s+max = 0")

    def test_the_ai_keeps_half_its_income(self):
        self.assertRegex(block(read(ACTIONS), INSTITUTE),
                         r"ch_soft_power_income_next >= \{\s+value = ch_soft_power_income_gross\s+multiply = 0\.5")

    def test_free_institutes_are_two_and_one_more_at_levels_three_and_five(self):
        """The law's and the institution's own modifier, so both show it (Jake, 2026-12-28)."""
        free = block(read(VALUES), "ch_institute_free")
        self.assertIn("value = modifier:country_ch_institutes_free_add\n\tfloor = yes", free)
        law = block(read(ROOT / "common/laws/extra_laws.txt"), "law_ministry_of_culture")
        institution = block(read(ROOT / "common/institutions/extra_institutions.txt"), "institution_ministry_of_culture")
        base, step = (float(re.search(r"country_ch_institutes_free_add = ([\d.]+)", b).group(1)) for b in (law, institution))
        self.assertEqual([int(base + step * level) for level in range(1, 6)], [2, 2, 3, 3, 4])

    def test_each_standing_institute_adds_to_the_pull_multiplier(self):
        self.assertRegex(read(JE), r"modifier = ch_institutes_standing\n\t\tvalue = \{\n\t\t\tvalue = ch_institute_count_value\n")
        self.assertRegex(block(read(MODIFIERS), "ch_institutes_standing"), r"country_cultural_pull_mult = 0\.03")

    def test_an_institute_in_our_own_subject_lowers_its_liberty_desire(self):
        self.assertIn("country_liberty_desire_add = -0.05", block(read(MODIFIERS), "ch_institute_loyalty"))
        here = block(read(TRIGGERS), "ch_overlord_institute_here")
        self.assertRegex(here, rf"overlord \?= \{{\s*has_diplomatic_pact = \{{ who = PREV type = {INSTITUTE} is_initiator = yes \}}")
        refresh = block(read(EFFECTS), "ch_institute_loyalty_refresh")
        self.assertIn("NOT = { has_modifier = ch_institute_loyalty }", refresh)
        self.assertIn("remove_modifier = ch_institute_loyalty", refresh)
        self.assertRegex(block(read(ACTIONS), INSTITUTE),
                         r"is_direct_subject_of = root \} \}\n\t+custom_tooltip = \{ text = ch_institute_effect_subject_tt")
        loc = read(ROOT / "localization/english/te_diplomacy_l_english.yml")
        self.assertRegex(loc, r"(?m)^ ch_institute_effect_subject_tt:0 .*#G 0\.05#!")

    def test_the_leaders_institute_raises_its_reach_here(self):
        reach = block(read(MAIN_VALUES), "ch_reach_from_src")
        self.assertRegex(reach, rf"who = scope:ch_reach_src\n\t\t\t\t\ttype = {INSTITUTE}\n\t\t\t\t\}}\n\t\t\t\}}\n\t\t\tadd = ch_institute_reach")


if __name__ == "__main__":
    unittest.main()
