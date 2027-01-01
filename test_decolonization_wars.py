# -*- coding: utf-8 -*-
"""Wars of independence (decolonization_events.70-.80, 2026-10-24).

A colony that declares independence can be let go, negotiated with or fought;
a fight is a war of reconquest whose goal never self-enforces. The engine logs
nothing when a goal grows a mirror, a record outlives its war, or a deferred
legacy runs early, so the wiring is pinned here
(docs/superpowers/archive/specs/2026-10-24-colonial-criteria-and-independence-wars-design.md
§ 4; mod_systems/decolonization.md § Wars of Independence).
"""

import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))


def _raw(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as f:
        return f.read()


def _read(*parts):
    return re.sub(r"#[^\n]*", "", _raw(*parts))


def _close(text, open_brace):
    depth = 0
    for i in range(open_brace, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    raise AssertionError("unclosed block")


def _block(text, name, start=0):
    """The first ``name = { ... }`` block, at any depth."""
    m = re.compile(r"(?<![\w.:$])" + re.escape(name) + r"\s*=\s*\{").search(text, start)
    if m is None:
        raise AssertionError(f"{name} not found")
    return text[m.end():_close(text, m.end() - 1)]


def _def(text, name):
    """A top-level definition (an effect, trigger, event or value), never a call site."""
    m = re.compile(r"(?m)^" + re.escape(name) + r"\s*=\s*\{").search(text)
    if m is None:
        raise AssertionError(f"{name} is not defined")
    return text[m.end():_close(text, m.end() - 1)]


EFFECTS = _read("common", "scripted_effects", "decolonization_war_effects.txt")
DECOL = _read("common", "scripted_effects", "decolonization.txt")
TRIGGERS = _read("common", "scripted_triggers", "decolonization_war_triggers.txt")
EVENTS = _read("events", "decolonization_events.txt")
PLAY = _read("common", "diplomatic_plays", "te_colonial_war_play.txt")
GOAL = _read("common", "war_goal_types", "te_colonial_reconquest.txt")
REBEL_GOAL = _read("common", "war_goal_types", "te_colonial_independence.txt")
UN_TRIGGERS = _read("common", "scripted_triggers", "un_force_triggers.txt")
UN_EFFECTS = _read("common", "scripted_effects", "un_force_effects.txt")
WAR_SUPPORT = _read("common", "script_values", "zz_te_war_support_injections.txt")
ON_ACTIONS = _read("common", "on_actions", "extra_on_actions.txt")
CIVIL_WAR = _read("common", "on_actions", "te_civil_war_on_actions.txt")
VALUES = _read("common", "script_values", "colonial_empire_values.txt")
WAR_VALUES = _read("common", "script_values", "decolonization_war_values.txt")
MODIFIERS = _read("common", "static_modifiers", "extra_modifiers.txt")
BAR = _read("common", "scripted_progress_bars", "extra_progress_bars.txt")


def _loc_keys():
    keys = set()
    folder = os.path.join(REPO, "localization", "english")
    for name in os.listdir(folder):
        if name.endswith(".yml"):
            keys |= set(re.findall(r"(?m)^ ([\w.\-]+):\d* \"", _raw("localization", "english", name)))
    return keys


class GoalAndPlayTests(unittest.TestCase):
    def test_the_goal_never_self_enforces(self):
        goal = _def(GOAL, "te_colonial_reconquest")
        self.assertIn("kind = annex_country", goal)
        self.assertNotIn("mirrored_wargoal", goal)
        self.assertRegex(_block(goal, "infamy"), r"^\s*value = 0\s*$")
        self.assertIn("set_variable = decol_iw_won_1", _block(goal, "on_enforced"))
        for block in ("possible", "valid"):
            with self.subTest(block=block):
                body = _block(goal, block)
                self.assertIn("var:decol_iw_metropole ?= root", body)
                self.assertIn("NOT = { has_variable = decol_iw_conceded }", body)

    def test_the_play_is_script_only_and_against_our_rebels(self):
        play = _def(PLAY, "dp_te_colonial_war")
        self.assertIn("war_goal = te_colonial_reconquest", play)
        self.assertIn("selectable_in_lens = { always = no }", play)
        self.assertIn("add_infamy_for_starting_initiator_wargoals = no", play)
        self.assertIn("initiator_can_add_war_goals = no", play)
        self.assertIn("target_can_add_war_goals = no", play)
        self.assertIn("var:decol_iw_metropole ?= root", _block(play, "possible"))
        self.assertNotIn("allow_negotiated_peace = no", play)

    def test_the_rebels_goal_never_self_enforces(self):
        goal = _def(REBEL_GOAL, "te_colonial_independence")
        self.assertIn("kind = custom", goal)
        self.assertIn("contestion_type = control_all_own_states", goal)
        self.assertNotIn("mirrored_wargoal", goal)
        self.assertRegex(_block(goal, "infamy"), r"^\s*value = 0\s*$")
        self.assertIn("is_significant_demand = yes", _block(goal, "ai"))
        for block in ("possible", "valid"):
            with self.subTest(block=block):
                self.assertIn("var:decol_iw_metropole ?= scope:target_country", _block(goal, block))

    def test_the_rebels_play_is_script_only_and_against_their_metropole(self):
        play = _def(PLAY, "dp_te_independence_war")
        self.assertIn("war_goal = te_colonial_independence", play)
        self.assertIn("selectable_in_lens = { always = no }", play)
        self.assertIn("add_infamy_for_starting_initiator_wargoals = no", play)
        self.assertIn("add_infamy_for_starting_target_wargoals = no", play)
        self.assertIn("initiator_can_add_war_goals = no", play)
        self.assertIn("target_can_add_war_goals = no", play)
        self.assertIn("var:decol_iw_metropole ?= scope:target_country", _block(play, "possible"))
        self.assertNotIn("allow_negotiated_peace = no", play)

    def test_the_rebels_open_the_war_with_our_goal_as_our_demand(self):
        # It opens as a war: with weeks to run, rebels who expected to lose
        # backed down and the Fight was won unfought (2027-01-01).
        opening = _def(EFFECTS, "decol_iw_open_war")
        create = _block(_block(opening, "scope:decol_iw_target"), "create_diplomatic_play")
        self.assertIn("type = dp_te_independence_war", create)
        self.assertIn("target_country = scope:decol_iw_self", create)
        self.assertIn("war = yes", create)
        self.assertNotIn("initiator", create)
        demand = _block(create, "add_war_goal")
        for line in ("holder = scope:decol_iw_self", "type = te_colonial_reconquest",
                     "target_country = scope:decol_iw_target", "primary_demand = yes"):
            with self.subTest(line=line):
                self.assertIn(line, demand)
        # A second call cannot open a second play.
        self.assertIn("NOT = { decol_iw_slot_has_play = { N = $N$ } }", opening)

    def test_the_rebels_have_an_army_before_the_war_opens(self):
        # Two territories with no Barracks fought two months with no army.
        opening = _def(EFFECTS, "decol_iw_open_war")
        self.assertLess(opening.index("decol_iw_arm_rebels = yes"), opening.index("create_diplomatic_play"))
        arm = _def(EFFECTS, "decol_iw_arm_rebels")
        self.assertEqual(re.findall(r"TYPE = (\w+)", arm),
                         ["squad_infantry", "trench_infantry", "skirmish_infantry", "line_infantry",
                          "irregular_infantry"])
        raised = _def(EFFECTS, "decol_iw_raise_first_army")
        self.assertEqual(re.findall(r"army_size < (\d+)", raised), re.findall(r"count = (\d+)", raised))

    def test_the_war_is_looked_for_again_until_it_is_seen(self):
        body = _def(EVENTS, "decolonization_events.71")
        self.assertIn("trigger_event = { id = decolonization_events.71 days = 3 }", body)
        for n in "123":
            self.assertIn(f"decol_iw_slot_war_due = {{ N = {n} }}", body)

    def test_a_running_play_holds_the_record(self):
        settle = _def(EFFECTS, "decol_iw_settle_slot")
        hold = settle.index("decol_iw_slot_has_play = { N = $N$ }")
        # Only before a war: the play may outlive it, and a lost war settles.
        self.assertRegex(settle, r"AND = \{\s*NOT = \{ has_variable = decol_iw_war_\$N\$ \}\s*"
                                 r"decol_iw_slot_has_play = \{ N = \$N\$ \}\s*\}")
        self.assertLess(hold, settle.index("decol_iw_end_unstarted = { N = $N$ }"))
        self.assertIn("set_variable = { name = decol_iw_pending_$N$ days = 60 }", _def(EFFECTS, "decol_iw_open_slot"))
        has_play = _def(TRIGGERS, "decol_iw_slot_has_play")
        self.assertIn("is_diplomatic_play_type = dp_te_independence_war", has_play)
        self.assertIn("is_diplomatic_play_type = dp_te_colonial_war", has_play)

    def test_the_war_start_check_tells_its_cases_apart(self):
        # Re-armed (_v3): an earlier build's check may have fired in a save.
        for name, reason in (("decol_iw_settle_slot", "reason=still_a_play"),
                             ("decol_iw_end_won", "reason=won_unfought"),
                             ("decol_iw_end_unstarted", "reason=no_play_no_war")):
            with self.subTest(effect=name):
                body = _def(EFFECTS, name)
                self.assertIn("te_selfcheck_decol_iw_war_started_v3", body)
                self.assertIn(reason, body)
        self.assertNotIn("has_global_variable = te_selfcheck_decol_iw_war_started }", EFFECTS)
        self.assertIn("te_selfcheck_decol_iw_play_created", _def(EFFECTS, "decol_iw_open_war"))
        # A player who backs down chooses to let them go: only an AI is read.
        self.assertIn("is_ai = yes", _def(EFFECTS, "decol_iw_end_unstarted"))

    def test_the_un_force_knows_the_rebels_play(self):
        self.assertIn("un_force_goal_strikeable = { TYPE = te_colonial_independence PLAY = dp_te_independence_war }",
                      _def(UN_TRIGGERS, "un_force_has_strikeable_goal"))
        self.assertIn("un_force_strike_goal_type = { TYPE = te_colonial_independence PLAY = dp_te_independence_war }",
                      _def(UN_EFFECTS, "un_force_strike_war_goals"))


class DeferralTests(unittest.TestCase):
    def test_a_fought_declaration_defers_the_legacy(self):
        path = _def(DECOL, "apply_decolonization_path")
        self.assertRegex(path, r"limit = \{ scope:decolonizing_parent \?= \{ has_variable = decol_iw_forming \} \}\s*"
                               r"decol_iw_rebels_formed = yes\s*\}\s*else = \{\s*decol_path_legacy = yes")
        # The contagion runs either way: the declaration is what inspires.
        self.assertIn("has_journal_entry = je_colonial_empire", path)
        # .15 only for a country that is not fighting us.
        self.assertRegex(path, r"NOT = \{ scope:decolonizing_parent \?= \{ has_variable = decol_iw_forming \} \}\s*\}"
                               r"\s*trigger_event = \{ id = decolonization_events\.81 days = 7 \}")
        self.assertIn("decol_mark_former_colony", _def(DECOL, "decol_path_legacy"))

    def test_the_fight_sets_and_clears_the_flag_around_the_release(self):
        fight = _def(EFFECTS, "decol_iw_fight")
        self.assertLess(fight.index("set_variable = decol_iw_forming"), fight.index("form_decolonized_country = yes"))
        self.assertLess(fight.index("form_decolonized_country = yes"), fight.index("remove_variable = decol_iw_forming"))
        self.assertIn("trigger_event = { id = decolonization_events.71 days = 1 }", fight)

    def test_a_lost_war_is_a_bloody_exit(self):
        bloody = _def(EFFECTS, "decol_iw_aftermath_bloody")
        for line in ("decol_mark_former_colony = { OVERLORD = scope:decolonizing_parent }",
                     "name = bloody_decolonization_legacy_modifier", "value = -50",
                     "activate_law = law_type:law_autocracy", "activate_law = law_type:law_outlawed_dissent",
                     "activate_law = law_type:law_minority_rights_discrimination"):
            with self.subTest(line=line):
                self.assertIn(line, bloody)
        lost = _def(EVENTS, "decolonization_events.73")
        self.assertIn("decol_iw_aftermath_bloody = yes", lost)
        self.assertIn("trigger_event = { id = decolonization_events.81 days = 7 }", lost)  # opens .15 (#1596)


class RecordTests(unittest.TestCase):
    SLOT_VARS = None

    @classmethod
    def setUpClass(cls):
        names = set(re.findall(r"\bdecol_iw_[a-z_]+?_\$N\$", EFFECTS + TRIGGERS))
        cls.SLOT_VARS = sorted(n.replace("_$N$", "") for n in names)

    def test_every_record_variable_is_cleared(self):
        clear = _def(EFFECTS, "decol_iw_clear_slot")
        cleared = set(re.findall(r"remove_variable = (decol_iw_[a-z_]+)_\$N\$", clear))
        self.assertTrue(self.SLOT_VARS)
        self.assertEqual(sorted(set(self.SLOT_VARS) - cleared), [])

    def test_three_records_everywhere(self):
        for name in ("decol_iw_monthly", "decol_iw_start_wars", "decol_iw_count_backers", "decol_iw_open_all_talks",
                     "decol_iw_settle_won_now"):
            with self.subTest(effect=name):
                pass  # pinned a helper since inlined
        self.assertEqual(re.findall(r"decol_iw_slot_free = \{ N = (\d) \}", _def(TRIGGERS, "decol_iw_has_free_slot")),
                         ["1", "2", "3"])

    def test_the_settle_runs_whatever_the_entry(self):
        pool = _def(ON_ACTIONS, "decolonization_events_on_action")
        settle = pool.index("save_scope_as = decol_iw_self")
        self.assertLess(settle, pool.index("random_list"))
        self.assertIn("decol_iw_any_record = yes", pool[:settle])
        self.assertIn("is_country_alive = yes", pool)
        self.assertIn("decol_iw_secession_on_action", _def(CIVIL_WAR, "on_secession_start"))

    def test_a_revolution_rebuilds_the_home_front(self):
        self.assertIn("decol_iw_refresh_home_front = yes", _def(DECOL, "decol_repair_after_civil_war"))

    def test_each_modifier_has_one_refresh_site(self):
        for modifier, site in (("decol_iw_home_front_modifier", "decol_iw_refresh_home_front"),
                               ("decol_iw_fighters_modifier", "decol_iw_refresh_fighters"),
                               ("decol_iw_foreign_arms_modifier", "decol_iw_refresh_fighters"),
                               ("decol_iw_allied_arms_modifier", "decol_iw_refresh_allied_arms")):
            with self.subTest(modifier=modifier):
                adds = re.findall(r"name = " + modifier + r"\b", EFFECTS + EVENTS)
                self.assertEqual(len(adds), 1)
                body = _def(EFFECTS, site)
                self.assertLess(body.index("remove_modifier = " + modifier), body.index("name = " + modifier))


class BarAndWarSupportTests(unittest.TestCase):
    def test_the_bar_has_the_term(self):
        self.assertIn("owner.colonial_stability_term_independence_war", BAR)
        self.assertIn("add = colonial_stability_term_independence_war",
                      _def(VALUES, "colonial_stability_drift_domestic"))
        leaf = _def(VALUES, "colonial_stability_term_independence_war")
        self.assertIn("decol_iw_bar_drain_per_war", leaf)
        self.assertNotRegex(leaf, r"multiply = -?\d")

    def test_the_war_support_lines_carry_loc(self):
        keys = _loc_keys()
        lines = re.findall(r'desc = "(WAR_SUPPORT_TE_DECOL_\w+)"', WAR_SUPPORT)
        self.assertEqual(sorted(set(lines)), ["WAR_SUPPORT_TE_DECOL_COLONIAL_WAR", "WAR_SUPPORT_TE_DECOL_CONDEMNED",
                                              "WAR_SUPPORT_TE_DECOL_FOREIGN_ARMS", "WAR_SUPPORT_TE_DECOL_INDEPENDENCE",
                                              "WAR_SUPPORT_TE_DECOL_SETTLERS"])
        for key in lines:
            with self.subTest(key=key):
                self.assertIn(key, keys)
        # No every_country in a script value run per country, per war, per beat.
        self.assertNotIn("every_country", WAR_SUPPORT)


class PanelTests(unittest.TestCase):
    def test_a_row_per_record_on_the_rebels_capital(self):
        gui = _read("gui", "journal_entry_widgets", "colonial_empire_widget.gui")
        for n in (1, 2, 3):
            with self.subTest(record=n):
                self.assertRegex(gui, r"te_ce_war_row = \{\s*blockoverride \"row_visible\" \{\s*visible = \"\[EqualTo_CFixedPoint\( "
                                      r"Country\.MakeScope\.ScriptValue\('decol_iw_disp_slot_" + str(n)
                                      + r"'\), '\(CFixedPoint\)1' \)\]\"\s*\}\s*blockoverride \"row_context\" \{\s*datacontext = "
                                      r"\"\[Country\.MakeScope\.Var\('decol_iw_state_" + str(n) + r"'\)\.GetState\]\"")
        sgui = _def(_read("common", "scripted_guis", "colonial_empire_sguis.txt"), "colonial_empire_open_talks_sgui")
        self.assertIn("saved_scopes = { ce_state }", sgui)
        self.assertIn("decol_iw_state_can_open_talks = yes", _block(sgui, "is_valid"))
        self.assertIn("custom_tooltip = CE_WAR_OPEN_TALKS_TT", _block(sgui, "effect"))
        # Talks drop our goal, which only a territory's rebels' war has.
        self.assertIn("var:decol_iw_kind_$N$ = 1", _def(TRIGGERS, "decol_iw_slot_can_open_talks"))
        self.assertIn("var:decol_iw_kind_$N$ = 1", _block(_def(EFFECTS, "decol_iw_open_talks"), "limit"))


class EventTests(unittest.TestCase):
    def test_fight_needs_a_free_record_and_nothing_else(self):
        declaration = _def(EVENTS, "decolonization_events.70")
        fight = declaration[declaration.index("name = decolonization_events.70.c"):]
        trigger = _block(fight, "trigger")
        self.assertIn("decol_iw_has_free_slot = yes", trigger)
        self.assertNotIn("authority", trigger)

    def test_intervention_is_guarded(self):
        guard = _def(TRIGGERS, "decol_iw_can_intervene")
        for line in ("is_at_war = no", "NOT = { is_in_same_power_bloc = scope:decol_iw_gp_metropole }",
                     "NOT = { has_treaty_alliance_with = { TARGET = scope:decol_iw_gp_metropole } }",
                     "NOT = { has_treaty_defensive_pact_with = { TARGET = scope:decol_iw_gp_metropole } }",
                     "NOT = { has_truce_with = scope:decol_iw_gp_metropole }",
                     "NOT = { is_subject_of = scope:decol_iw_gp_metropole }",
                     "has_diplomatic_pact = { who = scope:decol_iw_gp_metropole type = rivalry }"):
            with self.subTest(line=line):
                self.assertIn(line, guard)
        intervene = _def(EVENTS, "decolonization_events.74")
        intervene = intervene[intervene.index("name = decolonization_events.74.c"):]
        self.assertIn("decol_iw_can_intervene = yes", _block(intervene, "trigger"))

    def test_arms_grow_as_the_root_of_the_backers_weights(self):
        """Uncapped (owner, 2026-10-28): the fourth backer's arms counted for nothing at a cap of three,
        and a second pro-colonial backer's for nothing at all. Each counts by its economy against the
        colonial power's, from 0.25 to 4."""
        weight = _def(WAR_VALUES, "decol_iw_backer_weight")
        self.assertIn("value = gdp", weight)
        self.assertIn("value = scope:decol_iw_arms_metropole.gdp", weight)
        self.assertIn("min = decol_iw_backer_weight_min", weight)
        self.assertIn("max = decol_iw_backer_weight_max", weight)
        self.assertRegex(WAR_VALUES, r"(?m)^decol_iw_backer_weight_min = 0\.25$")
        self.assertRegex(WAR_VALUES, r"(?m)^decol_iw_backer_weight_max = 4$")
        for kind, backer_var, site in (("arms", "decol_iw_arming", "decol_iw_refresh_fighters"),
                                       ("allied_arms", "decol_iw_allied_arming", "decol_iw_refresh_allied_arms")):
            with self.subTest(kind=kind):
                total = _def(WAR_VALUES, f"decol_iw_{kind}_weight_sum")
                self.assertIn(f"var:{backer_var} ?= scope:decol_iw_arms_recipient", total)
                self.assertIn("decol_iw_backer_weight", total)
                self.assertNotIn("max", total)
                refresh = _def(EFFECTS, site)
                sqrt = f"te_set_sqrt = {{ IN = var:decol_iw_{kind}_weight OUT = decol_iw_{kind}_mult }}"
                self.assertIn(f"name = decol_iw_{kind}_weight value = decol_iw_{kind}_weight_sum", refresh)
                self.assertIn(sqrt, refresh)
                self.assertLess(refresh.index(sqrt), refresh.index(f"multiplier = var:decol_iw_{kind}_mult\n"))
        self.assertNotIn("decol_iw_max_backers", WAR_VALUES + EFFECTS)
        clear = _def(EFFECTS, "decol_iw_clear_slot")
        for var in ("decol_iw_arms_weight", "decol_iw_arms_mult"):
            with self.subTest(var=var):
                self.assertIn(f"remove_variable = {var}\n", clear)

    def test_allied_arms_fade_and_end(self):
        """One backer's allied arms fade in a straight line over two years, as the decaying modifier did."""
        total = _def(WAR_VALUES, "decol_iw_allied_arms_weight_sum")
        self.assertEqual(total.count("multiply = decol_iw_allied_arms_fade"), 2)
        self.assertRegex(WAR_VALUES, r"(?m)^decol_iw_allied_arms_months = 24$")
        begin = _def(EFFECTS, "decol_iw_begin_allied_arming")
        self.assertLess(begin.index("name = decol_iw_allied_arming value = scope:decol_iw_gp_metropole"),
                        begin.index("decol_iw_refresh_allied_arms = yes"))
        month = _def(EFFECTS, "decol_iw_allied_backer_monthly")
        self.assertLess(month.index("add = -1"), month.index("remove_variable = decol_iw_allied_arming"))
        self.assertLess(month.index("remove_variable = decol_iw_allied_arming"),
                        month.index("decol_iw_refresh_allied_arms = yes"))
        self.assertIn("decol_iw_allied_backer_monthly = yes", _def(ON_ACTIONS, "decolonization_events_on_action"))
        self.assertIn("NOT = { has_variable = decol_iw_allied_arming }",
                      _block(_def(EVENTS, "decolonization_events.79"), "trigger"))

    def test_the_arms_tooltips_show_the_arms_with_ours(self):
        """The effects' own lines showed the modifiers removed and added back at today's figure."""
        loc = _raw("localization", "english", "te_events_l_english.yml")
        for event, option, nxt, recipient, kind, modifier, begin in (
                ("74", "b", "c", "decol_iw_gp_rebels", "arms", "decol_iw_foreign_arms_modifier",
                 "decol_iw_begin_arming"),
                ("79", "a", "b", "decol_iw_gp_metropole", "allied_arms", "decol_iw_allied_arms_modifier",
                 "decol_iw_begin_allied_arming")):
            with self.subTest(event=event):
                body = _def(EVENTS, f"decolonization_events.{event}")
                self.assertIn(f"decol_iw_value_arms_offer = {{ RECIPIENT = scope:{recipient} KIND = {kind} "
                              f"MODIFIER = {modifier} WEIGHT = decol_iw_backer_weight }}", _block(body, "immediate"))
                arms = body[body.index(f"name = decolonization_events.{event}.{option}"):
                            body.index(f"name = decolonization_events.{event}.{nxt}")]
                self.assertIn(f"hidden_effect = {{ {begin} = yes }}", arms)
                self.assertNotRegex(re.sub(r"hidden_effect = \{[^{}]*\}", "", arms), begin + r"\b")
                self.assertNotIn("add_modifier", arms)
                guard = _block(arms, "if")
                self.assertIn(f"var:decol_iw_offer_for ?= scope:{recipient}", guard)
                self.assertIn(f"custom_tooltip = decolonization_events.{event}.{option}_arms_tt", guard)
                line = re.search(rf"(?m)^ decolonization_events\.{event}\.{option}_arms_tt:0 (.*)$", loc).group(1)
                for var in ("decol_iw_offer_with", "decol_iw_offer_now", "decol_iw_offer_weight"):
                    self.assertIn(f"ROOT.GetCountry.MakeScope.Var('{var}')", line)
        offer = _def(EFFECTS, "decol_iw_value_arms_offer")
        self.assertIn("te_set_sqrt = { IN = var:decol_iw_offer_sum OUT = decol_iw_offer_with }", offer)
        self.assertIn("multiply = decol_iw_$KIND$_unit", offer)

    def test_the_tooltip_units_are_the_modifiers(self):
        for kind, modifier in (("arms", "decol_iw_foreign_arms_modifier"),
                               ("allied_arms", "decol_iw_allied_arms_modifier")):
            unit = float(re.search(rf"(?m)^decol_iw_{kind}_unit = ([0-9.]+)", WAR_VALUES).group(1))
            body = _def(MODIFIERS, modifier)
            for field in ("unit_offense_mult", "unit_defense_mult"):
                with self.subTest(modifier=modifier, field=field):
                    self.assertEqual(float(re.search(field + r" = ([0-9.]+)", body).group(1)), unit)

    def test_the_collapse_is_a_wave(self):
        for event in ("decolonization_events.201", "decolonization_events.204"):
            with self.subTest(event=event):
                body = _def(EVENTS, event)
                self.assertIn("decol_wave_start = yes", body)
                self.assertNotIn("form_decolonized_country", body)
                self.assertNotIn("colonial_empire_clear_path_months", body)
        self.assertIn("colonial_empire_clear_path_months = yes", _def(EFFECTS, "decol_wave_end"))
        step = _def(EFFECTS, "decol_wave_step")
        self.assertIn("trigger_event = { id = decolonization_events.77 days = 60 }", step)
        self.assertIn("order_by = decol_iw_rise_order", step)

    def test_a_reconquered_territory_waits_ten_years_in_the_wave_too(self):
        """Order Restored (.72) promises no declaration from the territory for ten years (decol_declared).
        The wave's step read only is_decolonization_eligible_state, so a territory won back during a
        collapse declared again at the next step: .72's large radicals made it the likeliest to rise
        (a 1932 Singapore game, 2026-11-12: Suzhou won back on May 18, declared again in June)."""
        cooldown = "NOT = { has_variable = decol_declared }"
        for trigger in ("decol_iw_can_declare", "decol_wave_candidate"):
            with self.subTest(trigger=trigger):
                self.assertIn(cooldown, _def(TRIGGERS, trigger))
        step = _def(EFFECTS, "decol_wave_step")
        # Two in the first three's step; the test, the pick and the notice in the step past them.
        self.assertEqual(step.count("decol_wave_candidate = yes"), 5)
        self.assertNotIn("is_decolonization_eligible_state", step)
        won = _def(EVENTS, "decolonization_events.72")
        self.assertIn("set_variable = { name = decol_declared days = 3650 }", won)

    def test_the_lands_that_rose_with_a_reconquered_territory_wait_ten_years_too(self):
        """A Fight's rebels form with the territory and the neighboring states where their people are at
        home, and .72 marked only the capital (owner, 2026-11-13: every state that comes back gets the ten
        years). The other states are marked at the Fight with the record's capital, and .72 quiets the ones
        that are ours again."""
        fight = _def(EFFECTS, "decol_iw_fight")
        self.assertLess(fight.index("decol_iw_open_record = { KIND = 1 }"),
                        fight.index("scope:decol_iw_slot_capital = { set_variable = { name = decol_iw_rose_count value = 0 } }"))
        mark = _def(EFFECTS, "decol_iw_fight")
        self.assertIn("scope:decol_iw_slot_rebels = {", mark)
        self.assertIn("NOT = { this = scope:decol_iw_slot_capital }", _block(mark, "every_scope_state"))
        self.assertIn("set_variable = { name = decol_iw_rose_with value = scope:decol_iw_slot_capital }", mark)
        # The capital is what the record stores and .72 reads back as scope:decol_iw_end_state.
        self.assertIn("set_variable = { name = decol_iw_state_$N$ value = scope:decol_iw_slot_capital }",
                      _def(EFFECTS, "decol_iw_open_slot"))
        # Fights only: a secession's or a colonial subject's record sets no mark.
        for effect in ("decol_iw_open_record", "decol_iw_open_slot", "decol_iw_on_secession_start",
                       "decol_iw_track_subject_wars"):
            with self.subTest(effect=effect):
                self.assertNotIn("decol_iw_rose_with", _def(EFFECTS, effect))
                self.assertNotIn("decol_iw_fight", _def(EFFECTS, effect))

        won = _def(EVENTS, "decolonization_events.72")
        quiet = _block(won, "custom_tooltip", won.index("text = decolonization_events.72.declared_neighbors_tt") - 40)
        self.assertIn("limit = { var:decol_iw_rose_with ?= scope:decol_iw_end_state }", quiet)
        self.assertIn("set_variable = { name = decol_declared days = 3650 }", quiet)
        self.assertIn("remove_variable = decol_iw_rose_with", quiet)
        self.assertIn("decolonization_events.72.declared_neighbors_tt", _loc_keys())
        # The self-check counts the marks before the tooltip's block removes them.
        self.assertLess(won.index("decol_iw_check_rose_with = yes"),
                        won.index("text = decolonization_events.72.declared_neighbors_tt"))

        # The record's end sweeps only the rebels' own states. Its capital block runs before .72's option,
        # while the capital is ours again, so it must leave the capital's count for .72's self-check.
        clear = _def(EFFECTS, "decol_iw_clear_slot")
        rebels = _block(clear, "var:decol_iw_rebels_$N$ ?")
        self.assertIn("remove_variable = decol_iw_rose_with", rebels)
        self.assertNotIn("decol_iw_rose_count", _block(clear, "var:decol_iw_state_$N$ ?"))

        check = _def(EFFECTS, "decol_iw_check_rose_with")
        self.assertIn("NOT = { has_global_variable = te_selfcheck_decol_iw_rose_with }", check)
        self.assertIn("var:decol_iw_rose_count > 0", check)
        self.assertIn("TE_SELF_CHECK OK decol_iw_rose_with_kept", check)
        self.assertIn("TE_SELF_CHECK BROKEN decol_iw_rose_with_kept", check)


class SelfCheckNameTests(unittest.TestCase):
    """A saved scope's name printed blank in a ``debug_log`` while script read the scope fine (#1729;
    ``.claude/skills/log-triage/lessons.md`` § "A blank or null name for a saved scope"). The self-checks
    name the rebels from inside their own scope, as ``THIS``. The metropole in the two-name lines stays a
    saved scope's name: inside the rebels' scope ``THIS`` is the rebels, ROOT's accessor is unread in this
    mod's logs, and a bad accessor drops the whole line (lessons.md § "A self-check line the engine can't
    render"), where a saved scope's name is at worst blank."""

    SELF_CHECK = re.compile(r'debug_log = "TE_SELF_CHECK[^"]*"')

    def test_no_self_check_names_the_rebels_by_a_saved_scope(self):
        lines = self.SELF_CHECK.findall(EFFECTS)
        self.assertTrue(lines)
        for line in lines:
            with self.subTest(line=line[:70]):
                self.assertNotIn("sCountry('decol_iw_month_rebels')", line)
                self.assertNotIn("sCountry('decol_iw_end_rebels')", line)

    def test_rebels_print_from_their_own_scope(self):
        for effect, scope in (("decol_iw_war_month", "decol_iw_month_rebels"),
                              ("decol_iw_settle_slot", "decol_iw_end_rebels")):
            body = _def(EFFECTS, effect)
            inside = "".join(m.group(0) + _block(body, f"scope:{scope}", m.start())
                             for m in re.finditer(rf"scope:{scope}\s*=\s*\{{", body))
            lines = [ln for ln in self.SELF_CHECK.findall(body) if "rebels=" in ln]
            with self.subTest(effect=effect):
                self.assertTrue(lines)
                for line in lines:
                    self.assertIn(line, inside)
                    self.assertIn("rebels=[THIS.GetCountry.GetNameNoFormatting]", line)


if __name__ == "__main__":
    unittest.main()
