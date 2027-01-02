"""The nuclear taboo: the tables and single-writer rules that must agree.

The taboo (docs/superpowers/archive/specs/2026-09-26-nuclear-taboo-design.md) is one
world score moved by a monthly step and by writers scattered across the
nuclear files. Nothing in the engine checks that the parts the step snapshots
are the parts the target sums, that only the writers touch the score, or that
every path that gives an arsenal up books the renunciation once. Each test
pins one of those rules.

Run: python3 -m unittest test_nuclear_taboo -v
"""

import re
import sys
import unittest
from pathlib import Path

from gui_test_helpers import history_charts
from test_nuclear_deterrence import (block, loc_keys, loc_value, option_body, read, scaling_declarations,
                                     sgui_ops, squash, strip_comments)

ROOT = Path(__file__).resolve().parent
TABOO_VALUES = ROOT / "common/script_values/nuclear_taboo_values.txt"
TABOO_EFFECTS = ROOT / "common/scripted_effects/nuclear_taboo_effects.txt"
TABOO_TRIGGERS = ROOT / "common/scripted_triggers/nuclear_taboo_triggers.txt"
TABOO_ON_ACTIONS = ROOT / "common/on_actions/nuclear_taboo_on_actions.txt"
WEAPON_EFFECTS = ROOT / "common/scripted_effects/nuclear_weapon_effects.txt"
JE = ROOT / "common/journal_entries/je_nuclear_program.txt"

# The target's parts, in the order nd_taboo_target_sum adds them.
PARTS = ["base", "tradition", "postures", "restraint", "un", "campaigns", "church", "league", "ledger"]
NEW_FILES = [TABOO_VALUES, TABOO_EFFECTS, TABOO_TRIGGERS, TABOO_ON_ACTIONS]


def script_files():
    for folder in ("common", "events"):
        yield from (ROOT / folder).rglob("*.txt")


class TestScoreCore(unittest.TestCase):
    def setUp(self):
        self.values = strip_comments(read(TABOO_VALUES))
        self.effects = strip_comments(read(TABOO_EFFECTS))
        self.on_actions = strip_comments(read(TABOO_ON_ACTIONS))

    def test_new_files_start_with_a_bom(self):
        for path in NEW_FILES:
            self.assertTrue(path.read_bytes().startswith(b"\xef\xbb\xbf"), path.name)

    def test_snapshot_writes_every_part(self):
        body = block(self.effects, "nd_taboo_snapshot")
        for part in PARTS:
            self.assertIn(f"name = nd_tb_{part} value", body, part)
        self.assertIn("name = nd_taboo_target value = nd_taboo_target_sum", body)

    def test_target_sums_exactly_the_parts(self):
        body = block(self.values, "nd_taboo_target_sum")
        self.assertEqual(re.findall(r"(?:value|add) = global_var:nd_tb_(\w+)", body), PARTS)
        self.assertIn("min = 0", body)
        self.assertIn("max = 100", body)

    def test_drift_alone_tops_out_at_55(self):
        base = float(re.search(r"(?m)^nd_taboo_base = ([\d.]+)", self.values).group(1))
        cap = float(re.search(r"(?m)^nd_taboo_tradition_cap = ([\d.]+)", self.values).group(1))
        self.assertEqual(base + cap, 55)

    def test_only_the_writers_touch_the_score(self):
        writes = re.compile(r"name = (?:nd_taboo|nd_taboo_ledger|nd_taboo_quiet_years|nd_tb_\w+)\b"
                            r"(?= (?:value|add|subtract|multiply))")
        for path in script_files():
            if path == TABOO_EFFECTS or path.name == "te_debug_nuclear_events.txt":
                continue
            text = strip_comments(read(path))
            self.assertNotRegex(text, writes, path.relative_to(ROOT).as_posix())

    def test_every_writer_waits_for_the_birth(self):
        for name in ("nd_taboo_ledger_add", "nd_taboo_ledger_add_weighted", "nd_taboo_shock"):
            body = block(self.effects, name)
            self.assertIn("has_global_variable = nd_taboo", body, name)

    def test_world_step_runs_from_the_global_pulse_under_the_rule(self):
        pulse = block(self.on_actions, "on_monthly_pulse")
        self.assertIn("nd_taboo_monthly_on_action", pulse)
        body = block(self.on_actions, "nd_taboo_monthly_on_action")
        self.assertIn("has_game_rule = nuclear_weapons_enabled", body)
        self.assertIn("nd_taboo_monthly_update = yes", body)
        self.assertNotIn("un_founded", self.on_actions)

    def test_world_step_applies_no_rooted_modifier(self):
        body = block(self.effects, "nd_taboo_monthly_update")
        self.assertNotIn("add_modifier", body)
        self.assertNotIn("root.var", body)

    def test_birth_is_called_only_in_the_world_first_branch(self):
        # M1, final-review.md: every later first device (a second, third, …
        # power's) must pass through harmlessly, leaving the birth to the
        # monthly seed for a save that predates the taboo.
        text = strip_comments(read(WEAPON_EFFECTS))
        branch_start = text.index("limit = { NOT = { has_global_variable = world_first_nuclear_weapon } }")
        branch_end = text.index("set_global_variable = { name = world_first_nuclear_weapon value = yes }")
        self.assertLess(branch_start, branch_end)
        self.assertIn("nd_taboo_birth = yes", text[branch_start:branch_end])

    def test_existing_world_is_seeded_from_the_first_device(self):
        body = block(self.effects, "nd_taboo_monthly_update")
        self.assertIn("has_global_variable = world_first_nuclear_weapon", body)
        self.assertIn("world_first_nuclear_weapon_used", body)
        self.assertIn("var:nuclear_program_first_device_year", body)
        self.assertIn("name = nd_taboo value = global_var:nd_taboo_target", body)
        update = block(self.effects, "nd_taboo_monthly_update")
        self.assertLess(update.index("has_global_variable = world_first_nuclear_weapon"), update.index("nd_taboo_snapshot = yes"))

    def test_leaderboard_runs_once_for_the_world(self):
        self.assertNotIn("update_nuclear_powers_ranking", strip_comments(read(JE)))
        self.assertIn("update_nuclear_powers_ranking = yes", block(self.effects, "nd_taboo_monthly_update"))

    def test_leaderboard_lists_what_the_world_believes(self):
        # #1366: a country that fired its last warhead must not drop off the
        # list before the world's estimate does, or the list reveals the truth.
        body = strip_comments(block(read(WEAPON_EFFECTS), "update_nuclear_powers_ranking"))
        self.assertIn("nd_believed_armed = yes", body)
        self.assertIn("nd_shown_public_estimate >= 1", body)
        self.assertIn("order_by = nd_shown_public_estimate", body)
        for truth in ("nuclear_weapon_stockpile", "nd_stockpile", "nd_display_public_estimate"):
            self.assertNotIn(truth, body)

    def test_new_loc_family_is_filed_whole(self):
        sys.path.insert(0, str(ROOT))
        import organize_loc
        for key in ("nd_taboo_possession_cost", "nd_taboo_possession_cost_desc",
                    "nd_taboo_resume_programme_desc", "nd_taboo_tt_opt_cut", "nd_taboo_bd_ledger"):
            self.assertEqual(organize_loc.categorize_key(key, set()), "MISCELLANEOUS", key)


sys.path.insert(0, str(ROOT / "scripts" / "analysis"))


class TestSimulator(unittest.TestCase):
    def setUp(self):
        import nuclear_taboo_sim as sim
        self.sim = sim
        self.c = sim.load_constants(TABOO_VALUES)

    def test_constants_come_from_the_script_file(self):
        for name in ("nd_taboo_base", "nd_taboo_tradition_cap", "nd_taboo_approach_months",
                     "nd_taboo_ledger_decay", "nd_taboo_shock_strategic", "nd_taboo_ledger_strategic",
                     "nd_taboo_clock_keep_first_use", "nd_taboo_band_hysteresis"):
            self.assertIn(name, self.c, name)

    def test_quiet_world_plateaus_at_55(self):
        series = self.sim.simulate(self.sim.SCENARIOS["quiet"], self.c, years=100)
        score, target = series[-1]
        self.assertAlmostEqual(target, 55, delta=0.01)
        self.assertAlmostEqual(score, 55, delta=0.5)

    def test_one_use_roughly_halves_a_mature_taboo(self):
        series = self.sim.simulate(self.sim.SCENARIOS["use_year_40"], self.c, years=41)
        before = series[40 * 12 - 1][1]
        after = series[40 * 12 + 1][1]
        self.assertGreater(before - after, 20)
        self.assertLess(before - after, 35)

    def test_seeded_quiet_world_starts_near_its_target(self):
        scenario = self.sim.SCENARIOS["seeded_40_years"]
        score, target = self.sim.simulate(scenario, self.c, years=1)[0]
        self.assertAlmostEqual(score, target, delta=1.1)
        self.assertGreater(score, 50)

    def test_band_events_do_not_flap(self):
        flapping = [50 + (1 if m % 2 else -1) for m in range(240)]
        events = self.sim.band_events(flapping, self.c, cooldown_months=120)
        self.assertLessEqual(len(events), 1)

    def test_band_events_respect_the_cooldown(self):
        swinging = [53 if m % 2 else 47 for m in range(240)]
        events = self.sim.band_events(swinging, self.c, cooldown_months=120)
        self.assertEqual(sorted(k for _, k in events), ["down 2", "down 2", "up 2", "up 2"])
        for key in ("up 2", "down 2"):
            months = [m for m, k in events if k == key]
            self.assertGreaterEqual(months[1] - months[0], 120)


EXTRA_EFFECTS = ROOT / "common/scripted_effects/extra_effects.txt"
DETERRENCE_EFFECTS = ROOT / "common/scripted_effects/nuclear_deterrence_effects.txt"
CRISIS_EFFECTS = ROOT / "common/scripted_effects/nuclear_crisis_effects.txt"
LOOSE_EFFECTS = ROOT / "common/scripted_effects/nuclear_loose_effects.txt"


class TestActs(unittest.TestCase):
    def setUp(self):
        self.taboo = strip_comments(read(TABOO_EFFECTS))
        self.extra = strip_comments(read(EXTRA_EFFECTS))
        self.det = strip_comments(read(DETERRENCE_EFFECTS))
        self.crisis = strip_comments(read(CRISIS_EFFECTS))
        self.loose = strip_comments(read(LOOSE_EFFECTS))

    def test_note_use_scales_and_cuts_the_clock(self):
        # A single use is the scaled form at 1 (a salvo passes the square root
        # of its warheads, rework spec §14.3).
        self.assertIn("nd_taboo_note_use_scaled = { KIND = $KIND$ RETALIATION = $RETALIATION$ SCALE = 1 }",
                      block(self.taboo, "nd_taboo_note_use"))
        body = block(self.taboo, "nd_taboo_note_use_scaled")
        for needle in ("value = nd_taboo_shock_$KIND$", "value = nd_taboo_ledger_$KIND$",
                       "always = $RETALIATION$", "multiply = nd_taboo_clock_keep_retaliation",
                       "multiply = nd_taboo_clock_keep_first_use",
                       "nd_taboo_shock = { POINTS = global_var:nd_tb_use_shock }",
                       "nd_taboo_ledger_add = { POINTS = global_var:nd_tb_use_ledger }",
                       "name = nd_taboo_last_use_year value = year"):
            self.assertIn(needle, body)

    def test_response_strikes_are_retaliation_by_construction(self):
        for name in ("nuclear_response_strike", "nuclear_response_response_strike"):
            body = block(self.extra, name)
            self.assertIn("nd_taboo_note_use = { KIND = strategic RETALIATION = yes }", body, name)
            self.assertNotIn("RETALIATION = no", body, name)
            self.assertNotIn("nd_was_struck_by", body, name)

    def test_first_strikes_ask_whether_they_answer_a_strike(self):
        for text, name, kind in ((self.extra, "nuclear_first_strike", "strategic"),
                                 (self.det, "nd_tactical_strike_resolve", "tactical")):
            body = block(text, name)
            self.assertIn("nd_was_struck_by = { ENEMY = scope:target_country }", body, name)
            self.assertIn(f"nd_taboo_note_use = {{ KIND = {kind} RETALIATION = yes }}", body, name)
            self.assertIn(f"nd_taboo_note_use = {{ KIND = {kind} RETALIATION = no }}", body, name)

    def test_strategic_answer_is_retaliation_for_the_un_too(self):
        # #527: the strike action's answer took a first strike's UN record
        # (40 dossier points, the authority shock, a grievance, an ICC crime)
        # while the taboo booked it as retaliation. Both now follow one test,
        # and the answer is booked as nuclear_response_strike books it.
        body = block(self.extra, "nuclear_first_strike")
        test = body.index("limit = { nd_was_struck_by = { ENEMY = scope:target_country } }")
        opened = body.rindex("if = {", 0, test)
        answer = block(body[opened:], "if")
        rest = body[opened + len("if = {") + len(answer) + 1:].lstrip()
        self.assertTrue(rest.startswith("else = {"))
        first_use = block(rest, "else")
        first_strike_record = ("un_authority_actor_shock_on", "REASON = 8",
                               "POINTS = un_dos_points_first_strike",
                               "un_docket_note_grievance", "un_regime_icc_note_crime")
        for needle in first_strike_record:
            self.assertIn(needle, first_use, needle)
            self.assertNotIn(needle, answer, needle)
            # Nowhere outside the two branches either.
            self.assertEqual(body.count(needle), first_use.count(needle), needle)
        retaliation = block(self.extra, "nuclear_response_strike")
        for needle in ("un_ledger_actor_entry_unweighted_on = { PILLAR = order POINTS = -2 REASON = 10 "
                       "SUBJECT = scope:target_state }",
                       "un_dossier_record = { RECORD = nuclear POINTS = un_dos_points_retaliation }",
                       "nd_taboo_note_use = { KIND = strategic RETALIATION = yes }"):
            self.assertIn(needle, retaliation, needle)
            self.assertIn(needle, answer, needle)
        self.assertNotIn("change_infamy", answer)

    def test_dispatch_is_always_at_war(self):
        # nd_was_struck_by opens with has_war_with; every detonation site is
        # reached inside a war, or the retaliation branch could never be taken.
        for name in ("nd_dispatch_strategic_strike", "nd_dispatch_tactical_strike"):
            self.assertIn("has_war_with = scope:nd_strike_victim", block(self.det, name), name)

    def test_terror_is_not_a_use(self):
        self.assertIn("nd_taboo_ledger_add = { POINTS = nd_taboo_ledger_terror }", self.loose)
        self.assertNotIn("nd_taboo_note_use", self.loose)

    def test_threats_wear_it_down(self):
        body = block(self.crisis, "nd_crisis_open")
        self.assertIn("nd_taboo_ledger_add_weighted = { POINTS = nd_taboo_ledger_ultimatum }", body)
        self.assertIn("nd_taboo_ledger_add_weighted = { POINTS = nd_taboo_ledger_warning }", body)
        self.assertIn("nd_taboo_ledger_add_weighted = { POINTS = nd_taboo_ledger_go_public }",
                      block(self.crisis, "nd_crisis_act_go_public"))

    def test_doctrine_credit_is_the_governments_not_the_laws(self):
        # The law's binding calls the shared core alone; the government's pledge
        # (nd_set_doctrine_1) calls it and credits the taboo.
        weekly = block(self.det, "nd_weekly_update")
        shared = "nd_set_doctrine = { D = 1 OFFENSIVE = no LEAVES_NFU = no }"
        self.assertIn(shared, weekly)
        self.assertNotIn("nd_set_doctrine_1 = yes", weekly)
        self.assertIn(shared, block(self.det, "nd_set_doctrine_1"))
        self.assertIn("POINTS = nd_taboo_ledger_nfu", block(self.det, "nd_set_doctrine_1"))
        binding = weekly[weekly.index("nd_doctrine_months_before_law"):weekly.index("nd_doctrine_bound_by_law")]
        self.assertIn(shared, binding)
        self.assertNotIn("nd_taboo_ledger", binding)
        self.assertIn("POINTS = nd_taboo_ledger_offensive_doctrine", block(self.det, "nd_set_doctrine"))
        self.assertIn("POINTS = nd_taboo_ledger_repudiation", block(self.det, "nd_break_pledge_effects"))

    def test_reciprocal_standdown_strengthens_it(self):
        body = block(self.crisis, "nd_crisis_close")
        self.assertIn("var:nd_crisis_outcome_now = 3", body)
        self.assertIn("nd_taboo_ledger_add = { POINTS = nd_taboo_ledger_standdown }", body)

    def test_every_ledger_constant_is_defined(self):
        values = strip_comments(read(TABOO_VALUES))
        used = set()
        for path in script_files():
            used |= set(re.findall(r"POINTS = (nd_taboo_\w+)", strip_comments(read(path))))
        self.assertTrue(used)
        for name in used:
            self.assertRegex(values, rf"(?m)^{name} = ", name)


NUKE_ACTIONS = ROOT / "common/diplomatic_actions/nuke.txt"
DETERRENCE_VALUES = ROOT / "common/script_values/nuclear_deterrence_values.txt"


def constant(text, name):
    return float(re.search(rf"(?m)^{name} = (-?[\d.]+)", text).group(1))


class TestCosts(unittest.TestCase):
    def setUp(self):
        self.values = strip_comments(read(TABOO_VALUES))
        self.extra = strip_comments(read(EXTRA_EFFECTS))
        self.det = strip_comments(read(DETERRENCE_EFFECTS))
        self.crisis = strip_comments(read(CRISIS_EFFECTS))

    def test_old_costs_are_the_value_at_taboo_25(self):
        self.assertEqual(25 * constant(self.values, "nd_taboo_infamy_strategic_per_point"), 25)
        self.assertEqual(25 * constant(self.values, "nd_taboo_infamy_tactical_per_point"), 10)
        self.assertAlmostEqual(50 * constant(self.values, "nd_taboo_infamy_threat_per_point"), 5)

    def test_first_use_pays_before_the_taboo_falls(self):
        for text, name, kind in ((self.extra, "nuclear_first_strike", "strategic"),
                                 (self.det, "nd_tactical_strike_resolve", "tactical")):
            body = block(text, name)
            self.assertNotRegex(body, r"change_infamy = (25|10)\b", name)
            pay = body.index(f"change_infamy = nd_taboo_infamy_{kind}")
            # Read on the striker: its price, not each onlooker's.
            relations = body.index(f"value = scope:attacking_country.nd_taboo_world_relations_{kind}")
            shock = body.index(f"nd_taboo_note_use = {{ KIND = {kind} RETALIATION = no }}")
            self.assertLess(pay, shock, name)
            self.assertLess(relations, shock, name)
            answer = body.index(f"nd_taboo_note_use = {{ KIND = {kind} RETALIATION = yes }}")
            self.assertNotIn("change_infamy", body[answer - 200:answer], name)

    def test_threats_and_doctrines_pay_by_the_taboo(self):
        for text, name in ((self.crisis, "nd_crisis_preview"), (self.crisis, "nd_crisis_act_go_public"),
                           (self.det, "nd_set_doctrine")):
            body = block(text, name)
            self.assertIn("change_infamy = nd_taboo_infamy_threat", body, name)
            self.assertNotIn("change_infamy = 5", body, name)

    def test_strike_confirmations_name_the_cost(self):
        text = strip_comments(read(NUKE_ACTIONS))
        effects = re.findall(r"accept_effect = \{", text)
        self.assertEqual(len(effects), 2)
        self.assertIn("custom_tooltip = nd_taboo_tt_strike_first_use", text)
        self.assertIn("custom_tooltip = nd_taboo_tt_tactical_first_use", text)
        self.assertEqual(text.count("custom_tooltip = nd_taboo_tt_strike_answer"), 1)
        self.assertEqual(text.count("custom_tooltip = nd_taboo_tt_tactical_answer"), 1)

    def test_pressure_part_reads_the_taboo(self):
        body = block(strip_comments(read(DETERRENCE_VALUES)), "nd_yp_taboo_value")
        for needle in ("value = nd_taboo_yp_midpoint", "subtract = nd_taboo_value",
                       "multiply = nd_taboo_yp_per_point", "var:nd_crisis_public = 1",
                       "multiply = nd_taboo_yp_public_discount"):
            self.assertIn(needle, body)

    def test_cost_keys_have_loc(self):
        keys = loc_keys()
        for key in ("nd_taboo_tt_strike_first_use", "nd_taboo_tt_tactical_first_use",
                    "nd_taboo_tt_strike_answer", "nd_taboo_tt_tactical_answer", "nd_yp_taboo_line"):
            self.assertIn(key, keys, key)


NUKE_TRIGGERS = ROOT / "common/scripted_triggers/nuke_triggers.txt"
PROGRAM_CUSTOM_LOC = ROOT / "common/customizable_localization/nuclear_program_custom_loc.txt"


def enclosing_block(text, index):
    """Name of the top-level `name = {` block that contains index."""
    names = list(re.finditer(r"(?m)^(\w+) = \{", text[:index]))
    return names[-1].group(1) if names else None


def monthly_part(taboo, part):
    """One step of nd_taboo_country_monthly, which runs them in turn: the AI's
    arsenal review, the dismantling step, its completion, and the retirement
    down to a ceiling."""
    monthly = block(taboo, "nd_taboo_country_monthly")
    if part == "retire":
        at = monthly.index("nd_taboo_has_ceiling = yes")
        return block(monthly[monthly.rindex("else_if = {", 0, at):], "else_if")
    needle = {"review": "limit = { has_variable = nd_taboo_ai_arsenal_due }",
              "complete": "limit = { var:nd_dismantle_months_left <= 0 }"}.get(part)
    at = monthly.index(needle) if needle else monthly.rindex("limit = { nd_taboo_is_dismantling = yes }")
    return block(monthly[monthly.rindex("if = {", 0, at):], "if")


def panel_op(sguis, op):
    """The panel's effect branch for one op (the last of its two ladders)."""
    at = sguis.rindex(f"scope:op = {op} }}")
    return block(sguis[sguis.rindex("else_if = {", 0, at):], "else_if")


class TestEveryoneActive(unittest.TestCase):
    def setUp(self):
        self.det = strip_comments(read(DETERRENCE_EFFECTS))

    def test_entry_applies_to_everyone_once_the_taboo_exists(self):
        body = block(strip_comments(read(NUKE_TRIGGERS)), "nuclear_program_entry_applies")
        self.assertIn("has_global_variable = nd_taboo", body)
        self.assertIn("NOT = { is_country_type = decentralized }", body)

    def test_unarmed_cleanup_runs_from_the_entrys_own_pulses(self):
        monthly = block(self.det, "nd_monthly_update")
        unarmed = monthly[monthly.index("else = {"):]
        self.assertIn("nd_apply_posture_modifiers = yes", unarmed)
        self.assertIn("nd_clear_domestic_stance = yes", unarmed)
        # The posture's modifiers are declared on the entry and gated on the
        # arsenal; the unarmed branch only zeroes the upkeep the panel shows.
        apply = block(self.det, "nd_apply_posture_modifiers")
        self.assertIn("nd_posture_in_force = yes", apply)
        self.assertIn("set_variable = { name = nd_upkeep_weekly_cached value = 0 }", apply[apply.index("else = {"):])
        self.assertIn("nd_posture_in_force = yes",
                      scaling_declarations(strip_comments(read(JE)))["nd_upkeep_cost"][0])
        weekly = block(strip_comments(read(JE)), "on_weekly_pulse")
        self.assertIn("has_variable = nd_arsenal_record", weekly)
        # A disarmed country now keeps the entry, so its weekly clean-up runs
        # every week: taking off a modifier it no longer has would log each time.
        self.assertRegex(weekly, r"limit = \{ has_modifier = nuclear_power \}\s*remove_modifier = nuclear_power")
        self.assertNotRegex(weekly, r"value = 0\s*\}\s*remove_modifier = nuclear_power")

    def test_nothing_else_waits_for_the_entry_to_close(self):
        # With the entry active for every country, a branch that acts only
        # once the entry is gone never runs for a disarmed country. These are
        # the known ones: the two clean-up fallbacks for a world where the
        # entry never activated (the rule off, before the first warhead), and
        # custody adding a missing entry.
        allowed = {("nuclear_deterrence_effects.txt", "nd_country_monthly_cleanup"),
                   ("nuclear_custody_effects.txt", "nd_custody_after_arrival")}
        found = set()
        for path in (ROOT / "common").rglob("nuclear_*.txt"):
            text = strip_comments(read(path))
            for m in re.finditer(r"NOT = \{ has_journal_entry = je_nuclear_program \}", text):
                found.add((path.name, enclosing_block(text, m.start())))
        self.assertEqual(found, allowed)

    def test_status_line_opens_with_the_taboo(self):
        self.assertTrue(loc_value("je_nuclear_program_status_line").startswith(
            "[ROOT.GetCountry.GetCustom('nd_taboo_status_line')]"))

    def test_status_line_targets_are_accessor_free(self):
        body = block(strip_comments(read(PROGRAM_CUSTOM_LOC)), "nd_taboo_status_line")
        keys = re.findall(r"localization_key = (\w+)", body)
        self.assertEqual(keys, ["nuke_line_empty"] + [f"nd_taboo_status_{n}" for n in range(1, 6)])
        for key in keys[1:]:
            value = loc_value(key)
            for accessor in ("GetCountry", "ROOT", "JournalEntry", "GetPlayer"):
                self.assertNotIn(accessor, value, key)

    def test_band_names_exist(self):
        keys = loc_keys()
        for n in range(1, 6):
            self.assertIn(f"nd_taboo_band_{n}", keys)


TABOO_MODIFIERS = ROOT / "common/static_modifiers/nuclear_taboo_modifiers.txt"
NEW_FILES.append(TABOO_MODIFIERS)


class TestPossession(unittest.TestCase):
    def setUp(self):
        self.values = strip_comments(read(TABOO_VALUES))
        self.effects = strip_comments(read(TABOO_EFFECTS))

    def test_modifier_matches_its_display_constants(self):
        body = block(strip_comments(read(TABOO_MODIFIERS)), "nd_taboo_possession_cost")
        prestige = constant(self.values, "nd_taboo_possession_prestige_pct") / 100
        leverage = constant(self.values, "nd_taboo_possession_leverage_pct") / 100
        self.assertIn(f"country_prestige_mult = {prestige:g}", body)
        self.assertIn(f"country_leverage_generation_mult = {leverage:g}", body)

    def test_burden_is_a_product_zero_below_the_floor(self):
        burden = block(self.values, "nd_taboo_burden_value")
        self.assertIn("value = nd_taboo_factor_value", burden)
        self.assertIn("multiply = nd_taboo_arsenal_factor_value", burden)
        self.assertIn("nd_is_armed = yes", burden)
        factor = block(self.values, "nd_taboo_factor_value")
        self.assertIn("subtract = nd_taboo_burden_floor", factor)
        self.assertIn("min = 0", factor)

    def test_possession_cost_is_declared_on_the_entry(self):
        # Vanilla 1.15: the entry declares it with the live burden (country
        # root, O(1), 0 unarmed or below the floor); no pulse adds or caches it.
        declared = scaling_declarations(strip_comments(read(JE)))
        self.assertEqual(declared["nd_taboo_possession_cost"], ["value = { value = nd_taboo_burden_value }"])
        self.assertNotIn("nd_taboo_refresh_possession", self.effects)
        self.assertNotIn("nd_taboo_burden_cached", self.effects)
        self.assertIn("nd_taboo_country_monthly = yes", block(strip_comments(read(JE)), "on_monthly_pulse"))

    def test_restraint_groups_weigh_the_arsenal(self):
        dv = strip_comments(read(DETERRENCE_VALUES))
        term = block(dv, "nd_ig_term_possession_value")
        for needle in ("nd_ig_class_restraint = yes", "nd_taboo_burden_value >= nd_taboo_burden_step_full",
                       "nd_taboo_burden_value >= nd_taboo_burden_step_mild"):
            self.assertIn(needle, term)
        self.assertNotIn("nd_ig_posture_judged", term)
        self.assertIn("add = nd_ig_term_possession_value", block(dv, "nd_ig_stance_value"))
        # At Home shows it as a row of a restraint group's table (round 3).
        self.assertIn("nd_disp_ig_class = 2", block(dv, "nd_disp_ig_shows_possession"))
        self.assertIn("has_variable = nd_ig_term_possession", block(dv, "nd_disp_ig_term_possession"))
        self.assertIn("ScriptValue('nd_disp_ig_term_possession')", loc_value("nd_home_row_possession_value"))

    def test_modifier_has_loc(self):
        keys = loc_keys()
        self.assertIn("nd_taboo_possession_cost", keys)
        self.assertIn("nd_taboo_possession_cost_desc", keys)


TABOO_EVENTS = ROOT / "events/nuclear_taboo_events.txt"
NEW_FILES.append(TABOO_EVENTS)
DETERRENCE_TRIGGERS = ROOT / "common/scripted_triggers/nuclear_deterrence_triggers.txt"
DETERRENCE_SGUIS = ROOT / "common/scripted_guis/nuclear_deterrence_sguis.txt"
CUSTODY_EFFECTS = ROOT / "common/scripted_effects/nuclear_custody_effects.txt"
TREATY_ARTICLES = ROOT / "common/treaty_articles/extra_treaty_articles.txt"
DECISIONS = ROOT / "common/decisions/extra_decisions.txt"

ZEROING = "name = nuclear_weapon_stockpile value = 0"


class TestExits(unittest.TestCase):
    def setUp(self):
        self.taboo = strip_comments(read(TABOO_EFFECTS))
        self.triggers = strip_comments(read(TABOO_TRIGGERS))
        self.custody = strip_comments(read(CUSTODY_EFFECTS))
        self.det = strip_comments(read(DETERRENCE_EFFECTS))

    def test_renunciation_is_idempotent_and_read_before_zeroing(self):
        body = block(self.taboo, "nd_taboo_note_renunciation")
        self.assertRegex(body, r"NOT = \{\s*AND = \{\s*has_variable = nd_renounced\s*nd_is_armed = no\s*\}\s*\}")
        self.assertIn("$WARHEADS$ > 0", body)
        self.assertIn("name = nd_renounced value = year", body)
        call = "nd_taboo_note_renunciation = { WARHEADS = nd_stockpile }"
        for name in ("nd_bp_accept", "nd_cw_dismantle_as"):
            b = block(self.custody, name)
            self.assertLess(b.index(call), b.index(ZEROING), name)
        on_entry = block(block(strip_comments(read(TREATY_ARTICLES)), "nuclear_disarmament"), "on_entry_into_force")
        self.assertLess(on_entry.index(call), on_entry.index("nd_treaty_disarm_begin = yes"))
        complete = monthly_part(self.taboo, "complete")
        self.assertLess(complete.index("nd_taboo_note_renunciation = { WARHEADS = var:nd_dismantle_start_stock }"),
                        complete.index(ZEROING))

    def test_dismantling_pauses_through_a_civil_war(self):
        # I1, final-review.md: spec §5.2 forbids dismantling through a civil
        # war, so the monthly step must ask nd_in_civil_war, not just at the
        # start.
        step = monthly_part(self.taboo, "step")
        self.assertIn("nd_in_civil_war = yes", step)

    def test_completion_credits_only_what_it_retired(self):
        complete = monthly_part(self.taboo, "complete")
        retired_call = "nd_taboo_note_renunciation = { WARHEADS = var:nd_dismantle_retired }"
        fallback_call = "nd_taboo_note_renunciation = { WARHEADS = var:nd_dismantle_start_stock }"
        self.assertIn(retired_call, complete)
        self.assertIn(fallback_call, complete)
        self.assertLess(complete.index(retired_call), complete.index(ZEROING))
        self.assertLess(complete.index(fallback_call), complete.index(ZEROING))
        # The retired count is set to 0 at the start and accumulated each
        # month, so it is never absent for a dismantling begun after this fix.
        self.assertIn("name = nd_dismantle_retired value = 0", block(self.taboo, "nd_taboo_dismantle_begin"))
        step = monthly_part(self.taboo, "step")
        self.assertIn("name = nd_dismantle_retired add = var:nd_tb_retire", step)

    def test_last_warhead_loc_reads_what_was_retired(self):
        # nuclear_taboo.20.d must not read nd_dismantle_start_stock any more
        # (I1): a civil war mid-dismantle can leave the two counts different.
        text = loc_value("nuclear_taboo.20.d")
        self.assertIn("Var('nd_dismantle_retired')", text)
        self.assertNotIn("nd_dismantle_start_stock", text)

    def test_every_ceiling_change_refreshes_the_hold(self):
        sguis = strip_comments(read(DETERRENCE_SGUIS))
        for op in (60, 61, 62, 64, 65, 66):  # lower, raise, lift, halt the dismantling, the shift steps
            self.assertIn("nd_taboo_refresh_held = yes", panel_op(sguis, op), op)
        self.assertIn("nd_taboo_refresh_held = yes", block(self.taboo, "nd_taboo_dismantle_start"))
        refresh = block(self.taboo, "nd_taboo_refresh_held")
        self.assertIn("nd_taboo_programme_should_be_held = yes", refresh)
        self.assertIn("remove_modifier = nd_taboo_programme_held", refresh)
        monthly = block(self.taboo, "nd_taboo_country_monthly")
        self.assertEqual(monthly.count("nd_taboo_refresh_held = yes"), 1)
        self.assertNotIn("nd_taboo_refresh_held", monthly_part(self.taboo, "complete"))
        self.assertNotIn("nd_taboo_refresh_possession", monthly_part(self.taboo, "complete"))

    def test_exits_go_through_the_custody_ledger(self):
        for name in ("step", "retire", "complete"):
            body = monthly_part(self.taboo, name)
            self.assertIn("nd_ledger_refresh = yes", body, name)
            self.assertNotIn("loose", body, name)

    def test_panel_ops(self):
        sguis = strip_comments(read(DETERRENCE_SGUIS))
        for part in ("is_valid", "effect"):
            ops = sgui_ops(sguis, "nd_posture_sgui", part)
            for op in range(60, 67):
                self.assertIn(op, ops, f"{part} lacks op {op}")

    def test_readiness_stays_in_storage_while_dismantling(self):
        gate = block(strip_comments(read(DETERRENCE_TRIGGERS)), "nd_can_set_readiness")
        self.assertRegex(gate, r"OR = \{\s*nd_taboo_is_dismantling = no\s*var:nd_readiness_target > \$R\$\s*\}")
        self.assertIn("nd_taboo_is_dismantling = yes", block(self.det, "nd_weekly_update"))

    def test_renounced_state_is_rebuilt_from_its_variable(self):
        monthly = block(self.taboo, "nd_taboo_country_monthly")
        self.assertIn("has_variable = nd_renounced_locked", monthly)
        self.assertIn("add_modifier = { name = nd_taboo_renounced }", monthly)
        mods = strip_comments(read(TABOO_MODIFIERS))
        self.assertIn("country_nuclear_disarmament_bool = yes", block(mods, "nd_taboo_renounced"))
        self.assertIn("country_nuclear_program_pause_bool = yes", block(mods, "nd_taboo_programme_held"))

    def test_breakout_is_booked_once(self):
        monthly = block(self.taboo, "nd_taboo_country_monthly")
        self.assertIn("POINTS = nd_taboo_ledger_breakout", monthly)
        self.assertIn("remove_variable = nd_renounced", monthly)

    def test_resume_decision(self):
        body = block(strip_comments(read(DECISIONS)), "nd_taboo_resume_programme")
        self.assertIn("has_modifier = nd_taboo_renounced", body)
        self.assertIn("remove_modifier = nd_taboo_renounced", body)
        self.assertIn("nd_taboo_ai_would_resume = yes", body)
        # I2, final-review.md: a renouncer without the standing to run a
        # programme is warned that Resume only ends the renunciation.
        self.assertIn("nd_taboo_has_programme_standing = no", body)
        self.assertIn("nd_taboo_tt_resume_no_standing", body)

    def test_resume_needs_standing(self):
        nuke_triggers = strip_comments(read(NUKE_TRIGGERS))
        run = block(nuke_triggers, "nuclear_program_can_run_programme")
        self.assertIn("nd_taboo_has_programme_standing = yes", run)
        self.assertIn("modifier:country_receiving_nuclear_program_aid_bool = yes", run)
        standing = block(self.triggers, "nd_taboo_has_programme_standing")
        self.assertIn("country_rank >= rank_value:great_power", standing)
        self.assertIn("country_rank = rank_value:major_power", standing)
        self.assertIn("has_technology_researched = ICBMs", standing)
        would_resume = block(self.triggers, "nd_taboo_ai_would_resume")
        self.assertIn("nd_taboo_has_programme_standing = yes", would_resume)

    def test_resume_no_standing_key_has_loc(self):
        self.assertIn("nd_taboo_tt_resume_no_standing", loc_keys())

    def test_programme_status_reports_the_hold(self):
        body = block(strip_comments(read(WEAPON_EFFECTS)), "nuclear_program_refresh_state_effect")
        five = body.index("name = nuclear_program_last_status value = 5")
        four = body.index("name = nuclear_program_last_status value = 4")
        three = body.index("name = nuclear_program_last_status value = 3")
        self.assertLess(five, four)
        self.assertLess(four, three)

    def test_last_warhead_event(self):
        events = strip_comments(read(TABOO_EVENTS))
        body = block(events, "nuclear_taboo.20")
        self.assertIn("name = nd_taboo_renunciation_prestige", body)
        self.assertIn("name = nd_taboo_renounce_mult value = nd_taboo_renounce_mult_value", block(body, "immediate"))
        self.assertIn("trigger_event = { id = nuclear_taboo.20 }", monthly_part(self.taboo, "complete"))

    def test_exit_keys_have_loc(self):
        keys = loc_keys()
        for key in ("nd_taboo_renounced", "nd_taboo_renounced_desc", "nd_taboo_programme_held",
                    "nd_taboo_programme_held_desc", "nd_taboo_renunciation_prestige",
                    "nd_taboo_renunciation_prestige_desc", "nd_taboo_resume_programme",
                    "nd_taboo_resume_programme_desc", "nuclear_taboo.20.t", "nuclear_taboo.20.d",
                    "nuclear_taboo.20.f", "nuclear_taboo.20.a", "nuclear_program_status_held",
                    "nuclear_program_status_dismantling", "nuclear_program_rate_note_held"):
            self.assertIn(key, keys, key)
        for text in (read(TABOO_EFFECTS), read(TABOO_TRIGGERS)):
            for key in re.findall(r"text = (nd_taboo_tt_\w+)", text):
                self.assertIn(key, keys, key)

    def test_renounced_status_precedes_disarmed(self):
        # I3, final-review.md: a country that gave the bomb up of its own
        # accord must not be told, permanently and in red, that a settlement
        # or the NPT disarmed it.
        custom = strip_comments(read(PROGRAM_CUSTOM_LOC))
        body = block(custom, "nuclear_program_status_line")
        renounced_at = body.index("localization_key = nuclear_program_status_renounced")
        disarmed_at = body.index("localization_key = nuclear_program_status_disarmed")
        self.assertLess(renounced_at, disarmed_at)
        trigger = body[body.rfind("trigger", 0, renounced_at):renounced_at]
        self.assertIn("has_modifier = nd_taboo_renounced", trigger)
        self.assertIn("nuclear_program_status_renounced", loc_keys())

    def test_dismantling_runs_its_full_length(self):
        values = strip_comments(read(TABOO_VALUES))
        this_month = block(values, "nd_taboo_dismantle_this_month_value")
        # #528: paced against the whole schedule (start stock x months
        # elapsed / total, less what is already retired), capped at the
        # stock, and the last month takes the rest. The stock / months-left
        # floor retired nothing for the first half of a small schedule.
        self.assertIn("multiply = var:nd_dismantle_start_stock", this_month)
        self.assertIn("divide = nd_taboo_dismantle_total_months_value", this_month)
        self.assertIn("subtract = var:nd_dismantle_retired", this_month)
        self.assertIn("round = yes", this_month)
        self.assertIn("max = nd_stockpile", this_month)
        last = this_month[this_month.index("var:nd_dismantle_months_left <= 1"):]
        self.assertIn("value = nd_stockpile", last[: last.index("}", last.index("}") + 1)])
        total = block(values, "nd_taboo_dismantle_total_months_value")
        self.assertIn("value = var:nd_dismantle_start_stock", total)
        self.assertIn("max = nd_taboo_dismantle_max_months", total)
        self.assertNotRegex(values, r"(?m)^nd_taboo_dismantle_per_month_value = ")
        step = monthly_part(self.taboo, "step")
        complete = monthly_part(self.taboo, "complete")
        self.assertIn(complete, step)
        guard = block(complete, "limit")
        self.assertIn("var:nd_dismantle_months_left <= 0", guard)
        self.assertNotIn("nd_stockpile", guard)
        leftover = re.compile(r"(?<![\w])nd_dismantle_per_month\b")
        for path in script_files():
            self.assertNotRegex(strip_comments(read(path)), leftover, path.name)


EXTRA_VALUES = ROOT / "common/script_values/extra_script_values.txt"
PROGRAM_BUTTONS = ROOT / "common/scripted_buttons/nuclear_program_buttons.txt"


class TestAI(unittest.TestCase):
    def setUp(self):
        self.values = strip_comments(read(TABOO_VALUES))
        self.taboo = strip_comments(read(TABOO_EFFECTS))
        self.dtrig = strip_comments(read(DETERRENCE_TRIGGERS))
        self.det = strip_comments(read(DETERRENCE_EFFECTS))

    def test_factor_endpoints_match_the_spec(self):
        c = lambda n: constant(self.values, n)  # noqa: E731
        self.assertEqual(1 + c("nd_taboo_ai_use_boost"), 2)
        self.assertAlmostEqual(1 - c("nd_taboo_ai_use_cut"), 0.3)
        self.assertEqual(c("nd_taboo_ai_use_pivot") + c("nd_taboo_ai_use_span_high"), 100)
        self.assertAlmostEqual(1 + c("nd_taboo_ai_arsenal_boost"), 1.3)
        self.assertAlmostEqual(1 - c("nd_taboo_ai_arsenal_cut"), 0.5)
        self.assertEqual(c("nd_taboo_ai_arsenal_pivot") + c("nd_taboo_ai_arsenal_span_high"), 100)

    def test_use_is_gated_by_the_taboo(self):
        body = block(self.dtrig, "nd_ai_first_use_open")
        self.assertRegex(body, r"OR = \{\s*nd_taboo_price_value < nd_taboo_ai_survival_only_line\s*"
                               r"nd_enemy_threatens_existence = \{ ENEMY = \$ENEMY\$ \}\s*\}")
        self.assertRegex(body, r"ruler_is_cautious = no\s*nd_enemy_threatens_existence = \{ ENEMY = \$ENEMY\$ \}"
                               r"\s*nd_taboo_price_value < nd_taboo_ai_loosen_line")
        text = strip_comments(read(NUKE_ACTIONS))
        self.assertEqual(text.count("multiply = nd_taboo_ai_use_factor"), 2)

    def test_coercion_is_gated_by_the_taboo(self):
        body = block(self.dtrig, "nd_ai_would_issue_ultimatum")
        self.assertIn("nd_taboo_value < nd_taboo_ai_coercion_line", body)
        self.assertIn("nd_dispute_guarantee_against = { TARGET = $TARGET$ }", body)

    def test_doctrine_weights_read_the_taboo(self):
        body = block(self.det, "nd_ai_review_posture")
        self.assertIn("add = nd_taboo_ai_nfu_weight", body)
        self.assertIn("add = nd_taboo_ai_flexible_penalty", body)
        self.assertEqual(body.count("add = nd_taboo_ai_offensive_bonus"), 2)
        self.assertEqual(body.count("multiply = nd_taboo_ai_offensive_damping"), 2)

    def test_arsenal_and_programme_read_the_taboo(self):
        self.assertIn("multiply = nd_taboo_ai_arsenal_factor",
                      block(strip_comments(read(EXTRA_VALUES)), "nuclear_ai_peacetime_stockpile"))
        self.assertIn("nd_taboo_ai_restrains_programme = yes",
                      block(strip_comments(read(PROGRAM_BUTTONS)), "increase_funding_nuclear_program"))
        accept = block(block(strip_comments(read(TREATY_ARTICLES)), "nuclear_disarmament"), "inherent_accept_score")
        self.assertIn("value = nd_taboo_ai_accept_burden_value", accept)
        self.assertIn("value = nd_taboo_ai_accept_taboo_value", accept)

    def test_arsenal_review_runs_before_the_one_refresh(self):
        self.assertIn("set_variable = nd_taboo_ai_arsenal_due", block(self.det, "nd_ai_review_posture"))
        monthly = block(self.taboo, "nd_taboo_country_monthly")
        self.assertLess(monthly.index(monthly_part(self.taboo, "review")), monthly.index("nd_taboo_refresh_held = yes"))
        review = monthly_part(self.taboo, "review")
        self.assertNotIn("nd_taboo_refresh_held", review)
        self.assertIn("nd_taboo_dismantle_begin = yes", review)
        self.assertIn("nd_taboo_dismantle_stop = yes", review)
        self.assertIn("chance = 20", review)

    def test_arsenal_review_reduces_and_lifts(self):
        review = monthly_part(self.taboo, "review")
        reduce_at = review.index("set_variable = { name = nd_warhead_ceiling value = nd_taboo_ai_reduce_target_value }")
        reduce_guard = review[review.rfind("limit", 0, reduce_at):reduce_at]
        self.assertIn("nd_taboo_burden_value > 0", reduce_guard)
        self.assertIn("nd_stockpile > nd_taboo_ai_reduce_line_value", reduce_guard)
        lift_at = review.index("remove_variable = nd_warhead_ceiling")
        lift_guard = review[review.rfind("limit", 0, lift_at):lift_at]
        self.assertIn("var:nd_warhead_ceiling < nuclear_ai_desired_stockpile", lift_guard)
        self.assertIn("multiply = nd_taboo_ai_reduce_margin",
                      block(strip_comments(read(TABOO_VALUES)), "nd_taboo_ai_reduce_line_value"))

    def test_ai_ceiling_marker_gates_the_lift(self):
        # M2, final-review.md: the Lift branch must undo only a ceiling the
        # review itself set (or any ceiling at war), not a player's own cut
        # through a band event.
        review = monthly_part(self.taboo, "review")
        self.assertIn("set_variable = nd_ai_ceiling_from_review", review)
        lift_at = review.index("remove_variable = nd_warhead_ceiling")
        lift_guard = review[review.rfind("limit", 0, lift_at):lift_at]
        self.assertRegex(lift_guard, r"OR = \{\s*has_variable = nd_ai_ceiling_from_review\s*is_at_war = yes\s*\}")

    def test_ceiling_marker_cleared_by_every_other_writer(self):
        sguis = strip_comments(read(DETERRENCE_SGUIS))
        for op in (60, 61, 62, 65, 66):  # lower, raise, lift, the shift steps
            self.assertIn("remove_variable = nd_ai_ceiling_from_review", panel_op(sguis, op), op)
        for name, body in (("complete", monthly_part(self.taboo, "complete")),
                           ("nd_taboo_opt_cut_arsenal", block(self.taboo, "nd_taboo_opt_cut_arsenal"))):
            self.assertIn("nd_ai_ceiling_from_review", body, name)

    def test_retaliation_is_exempt_from_the_taboo_factor(self):
        # M4, final-review.md; spec §8.1 "Retaliation unaffected": the taboo
        # governs restraint, not whether a second strike answers a first.
        text = strip_comments(read(NUKE_ACTIONS))
        for name in ("nuke_diplo_action", "tactical_nuke_diplo_action"):
            ai = block(block(text, name), "ai")
            chance = block(ai, "evaluation_chance")
            i = chance.index("multiply = nd_taboo_ai_use_factor")
            guard = chance[chance.rfind("limit", 0, i):i]
            self.assertIn("nd_was_struck_by = { ENEMY = scope:target_country }", guard, name)
            self.assertRegex(guard, r"NOT = \{\s*AND = \{", name)

    def test_ai_keys_have_loc(self):
        keys = loc_keys()
        for key in ("nd_taboo_ai_accept_burden", "nd_taboo_ai_accept_taboo"):
            self.assertIn(key, keys, key)


CRISIS_EVENTS = ROOT / "events/nuclear_crisis_events.txt"


class TestAnswerableEnemy(unittest.TestCase):
    """From a taboo of 30 the AI strikes an enemy able to answer first only to
    disarm it or in a war for its survival it is losing, and that a tenth as
    often (owner, 2026-12-02). Retaliation is exempt."""

    def setUp(self):
        self.values = strip_comments(read(TABOO_VALUES))
        self.dtrig = strip_comments(read(DETERRENCE_TRIGGERS))
        self.nuke = strip_comments(read(NUKE_ACTIONS))

    def test_the_line_and_the_factor(self):
        self.assertEqual(constant(self.values, "nd_taboo_ai_answerable_line"), 30)
        self.assertEqual(constant(self.values, "nd_taboo_ai_last_resort_factor"), 0.1)

    def test_the_restraint_and_its_ways_out(self):
        self.assertEqual(squash(block(self.dtrig, "nd_ai_answer_restrains")),
                         "nd_taboo_price_value >= nd_taboo_ai_answerable_line"
                         " NOT = { nd_was_struck_by = { ENEMY = $ENEMY$ } }"
                         " nd_faces_retaliation_from = { ENEMY = $ENEMY$ }")
        self.assertEqual(squash(block(self.dtrig, "nd_ai_last_resort_against")),
                         "nd_enemy_threatens_existence = { ENEMY = $ENEMY$ }"
                         " nd_is_losing_war_to = { ENEMY = $ENEMY$ }")
        self.assertEqual(squash(block(self.dtrig, "nd_ai_could_disarm")),
                         "has_variable_list = nd_ai_disarmable"
                         " is_target_in_variable_list = { name = nd_ai_disarmable target = $ENEMY$ }")
        gate = squash(block(self.dtrig, "nd_ai_first_use_open"))
        restraint = ("OR = { NOT = { nd_ai_answer_restrains = { ENEMY = $ENEMY$ } }"
                     " nd_ai_could_disarm = { ENEMY = $ENEMY$ }"
                     " nd_ai_last_resort_against = { ENEMY = $ENEMY$ } }")
        self.assertIn(restraint, gate)
        # A first-use condition: inside the branch retaliation bypasses.
        judged = squash(block(self.dtrig, "nd_ai_nuclear_use_justified"))
        self.assertLess(judged.index("nd_was_struck_by"), judged.index("nd_ai_first_use_open = { ENEMY = $ENEMY$ }"))
        self.assertLess(gate.index("NOT = { has_variable = nd_first_use_cooldown }"), gate.index(restraint))

    def test_a_strike_that_cannot_disarm_takes_only_the_last_resort(self):
        tactical = squash(block(block(self.nuke, "tactical_nuke_diplo_action"), "will_propose"))
        self.assertIn("OR = { NOT = { nd_ai_answer_restrains = { ENEMY = scope:target_country } }"
                      " nd_ai_last_resort_against = { ENEMY = scope:target_country } }", tactical)
        self.assertNotIn("nd_ai_could_disarm", tactical)
        events = strip_comments(read(CRISIS_EVENTS))
        for option in ("nuclear_crisis.4.g", "nuclear_crisis.7.a"):
            chance = squash(block(option_body(events, option), "ai_chance"))
            self.assertIn("modifier = { trigger = { nd_ai_answer_restrains = { ENEMY = scope:nd_target }"
                          " NOT = { nd_ai_last_resort_against = { ENEMY = scope:nd_target } } } factor = 0 }",
                          chance, option)

    def test_a_last_resort_is_a_tenth_as_likely(self):
        strategic = squash(block(block(block(self.nuke, "nuke_diplo_action"), "ai"), "evaluation_chance"))
        self.assertIn("if = { limit = { exists = scope:target_country"
                      " nd_ai_answer_restrains = { ENEMY = scope:target_country }"
                      " NOT = { nd_ai_could_disarm = { ENEMY = scope:target_country } } }"
                      " multiply = nd_taboo_ai_last_resort_factor }", strategic)
        tactical = squash(block(block(block(self.nuke, "tactical_nuke_diplo_action"), "ai"), "evaluation_chance"))
        self.assertIn("if = { limit = { exists = scope:target_country"
                      " nd_ai_answer_restrains = { ENEMY = scope:target_country } }"
                      " multiply = nd_taboo_ai_last_resort_factor }", tactical)

    def test_a_disarming_strike_is_a_forces_salvo(self):
        self.assertEqual(squash(block(self.dtrig, "nd_ai_strike_must_disarm")),
                         "nd_ai_answer_restrains = { ENEMY = $ENEMY$ } nd_ai_could_disarm = { ENEMY = $ENEMY$ }")
        values = strip_comments(read(DETERRENCE_VALUES))
        mission = squash(block(values, "nd_ai_salvo_mission_value"))
        self.assertEqual(mission.count("nd_ai_strike_must_disarm = { ENEMY = scope:nd_sv_enemy }"), 2)
        self.assertIn("NOT = { nd_ai_strike_must_disarm = { ENEMY = scope:nd_sv_enemy } }",
                      mission[mission.rindex("if = {"):])
        size = squash(block(values, "nd_ai_salvo_size_value"))
        self.assertIn("nd_ai_strike_must_disarm = { ENEMY = scope:nd_sv_enemy } } max = nd_ai_disarm_need", size)

    def test_existence_is_not_threatened_by_a_war_we_are_winning(self):
        body = squash(block(self.dtrig, "nd_enemy_threatens_existence"))
        self.assertTrue(body.startswith("save_temporary_scope_as = nd_ete_self $ENEMY$ = {"), body[:80])
        self.assertTrue(body.endswith("NOT = { nd_is_losing_war_to = { ENEMY = scope:nd_ete_self } } }"), body[-90:])
        # The Rules of War exception keeps its own test, the goal alone, as its
        # law text says.
        self.assertIn("nd_fighting_for_existence = yes", block(self.dtrig, "nd_war_law_exception"))
        self.assertNotIn("nd_is_losing_war_to", block(self.dtrig, "nd_fighting_for_existence"))


PROGRAM_SGUIS = ROOT / "common/scripted_guis/nuclear_program_sguis.txt"
PROGRAM_GUI = ROOT / "gui/journal_entry_widgets/nuclear_program_widget.gui"


class TestPanel(unittest.TestCase):
    def setUp(self):
        self.sguis = strip_comments(read(PROGRAM_SGUIS))
        self.gui = read(PROGRAM_GUI)

    def test_handlers_are_display_only_and_drawn(self):
        for name in ("nd_taboo_exists_sgui", "nd_taboo_breakdown_sgui", "nd_taboo_breaker_sgui"):
            body = block(self.sguis, name)
            self.assertIn("is_valid = { always = no }", body, name)
            self.assertIn("ai_is_valid = { always = no }", body, name)
            self.assertIn(name, self.gui, name)

    def test_breakdown_prints_every_part_and_the_target(self):
        body = block(self.sguis, "nd_taboo_breakdown_sgui")
        for part in PARTS:
            self.assertIn(f"custom_tooltip_no_bullet = nd_taboo_bd_{part}", body, part)
            self.assertIn(f"GetGlobalVariable('nd_tb_{part}')", loc_value(f"nd_taboo_bd_{part}"), part)
        self.assertIn("custom_tooltip_no_bullet = nd_taboo_bd_target", body)

    def test_chart_records_and_draws_both_series(self):
        record = block(strip_comments(read(TABOO_EFFECTS)), "nd_taboo_country_monthly")
        # the yearly store (te_history_yearly_effects.txt): the taboo's lowest month a year, the target's last
        self.assertIn("te_history_record_yearly_min = { METRIC = nd_taboo VALUE = global_var:nd_taboo }", record)
        self.assertIn("te_history_record_yearly = { METRIC = nd_taboo_tgt VALUE = global_var:nd_taboo_target }", record)
        self.assertIn("has_global_variable = nd_taboo", block(strip_comments(read(TABOO_EFFECTS)), "nd_taboo_country_monthly"))
        # each chart is its generated wrapper's (gen_te_history_charts.py)
        charts = history_charts(self.gui[self.gui.index("nd_taboo_hist_closed"):])
        self.assertEqual(len(charts), 2)
        for metric, chart in zip(("nd_taboo", "nd_taboo_tgt"), charts):
            self.assertIn(f"ScriptContainer.HasVariable( 'te_hist_v_{metric}' )", chart, metric)
            self.assertIn('blockoverride "marker_pips" {}', chart, metric)

    def test_custom_loc_targets_have_loc(self):
        keys = loc_keys()
        custom = strip_comments(read(PROGRAM_CUSTOM_LOC))
        targets = re.findall(r"localization_key = ((?:nd_taboo|nuclear_program)_\w+)", custom)
        self.assertTrue(targets)
        for key in targets:
            self.assertIn(key, keys, key)

    def test_every_panel_key_has_loc(self):
        keys = loc_keys()
        drawn = set(re.findall(r'(?:text|tooltip) = "((?:je_nuclear_program_widget_taboo|nd_taboo)_\w+)"', self.gui))
        drawn |= set(re.findall(r"Localize\( '((?:je_nuclear_program_widget_taboo|nd_taboo)_\w+)' \)", self.gui))
        self.assertTrue(drawn)
        for key in drawn:
            self.assertIn(key, keys, key)




class TestTabooBreaker(unittest.TestCase):
    """A country's own first uses don't make its next one cheaper (owner, 2026-12-12).

    A first use was charged at the taboo and then knocked it down at once, so
    single strikes one after another got cheaper until the taboo hit 0 and
    every warhead after was free. A first use now opens a run: for a year from
    its last first use, the country pays the taboo before the run began
    (nd_taboo_price_value). Each rule below is one the engine would let slip
    without a word.
    """

    def setUp(self):
        self.values = strip_comments(read(TABOO_VALUES))
        self.taboo = strip_comments(read(TABOO_EFFECTS))
        self.trig = strip_comments(read(TABOO_TRIGGERS))

    def test_the_run_is_a_rolling_year_read_on_the_date(self):
        self.assertEqual(constant(self.values, "nd_taboo_breaker_days"), 365)
        self.assertEqual(squash(block(self.values, "nd_taboo_breaker_cutoff")),
                         "value = game_date subtract = nd_taboo_breaker_days")
        self.assertEqual(squash(block(self.trig, "nd_taboo_breaker_live")),
                         "has_variable = nd_taboo_breaker_price has_variable = nd_taboo_breaker_last_use"
                         " var:nd_taboo_breaker_last_use > nd_taboo_breaker_cutoff")
        self.assertEqual(squash(block(self.trig, "nd_taboo_breaker_priced")),
                         "nd_taboo_breaker_live = yes var:nd_taboo_breaker_price > nd_taboo_value")

    def test_the_price_is_the_higher_of_the_score_and_the_run(self):
        self.assertEqual(squash(block(self.values, "nd_taboo_price_value")),
                         "value = nd_taboo_value if = { limit = { nd_taboo_breaker_priced = yes }"
                         " value = var:nd_taboo_breaker_price }")

    def test_use_costs_read_the_price_and_threats_the_score(self):
        for name in ("nd_taboo_infamy_strategic", "nd_taboo_infamy_tactical",
                     "nd_taboo_world_relations_strategic"):
            body = block(self.values, name)
            self.assertIn("value = nd_taboo_price_value", body, name)
            self.assertNotIn("nd_taboo_value", body, name)
        self.assertIn("value = nd_taboo_world_relations_strategic",
                      block(self.values, "nd_taboo_world_relations_tactical"))
        self.assertIn("value = nd_taboo_value", block(self.values, "nd_taboo_infamy_threat"))

    def test_a_first_use_stamps_the_run_before_the_shock(self):
        body = block(self.taboo, "nd_taboo_note_use_scaled")
        first_use = body.index("multiply = nd_taboo_clock_keep_first_use")
        answer = body.index("multiply = nd_taboo_clock_keep_retaliation")
        mark = body.index("set_variable = { name = nd_taboo_breaker_price value = nd_taboo_price_value }")
        self.assertEqual(body.count("name = nd_taboo_breaker_price value = nd_taboo_price_value"), 1)
        self.assertLess(answer, first_use)
        self.assertLess(first_use, mark)
        self.assertLess(mark, body.index("nd_taboo_shock = { POINTS = global_var:nd_tb_use_shock }"))

    def test_the_stamp_takes_the_price_first_and_no_timer(self):
        body = squash(block(self.taboo, "nd_taboo_note_use_scaled"))
        price = body.index("set_variable = { name = nd_taboo_breaker_price value = nd_taboo_price_value }")
        date = body.index("set_variable = { name = nd_taboo_breaker_last_use value = game_date }")
        self.assertLess(price, date)
        # The rule reads the date: a timer would drop a stamp a later use
        # meant to keep, unless removed first.
        self.assertNotRegex(body, r"\b(days|months|years) =")

    def test_the_monthly_half_drops_a_lapsed_run(self):
        body = squash(block(self.taboo, "nd_taboo_country_monthly"))
        self.assertIn("if = { limit = { has_variable = nd_taboo_breaker_last_use"
                      " var:nd_taboo_breaker_last_use <= nd_taboo_breaker_cutoff }"
                      " remove_variable = nd_taboo_breaker_last_use }", body)
        self.assertIn("if = { limit = { has_variable = nd_taboo_breaker_price"
                      " NOT = { has_variable = nd_taboo_breaker_last_use } }"
                      " remove_variable = nd_taboo_breaker_price }", body)

    def test_world_relations_are_read_on_the_striker(self):
        # Inside every_country the scope is the onlooker, whose own run would
        # set the price. Every read outside the script values goes through a
        # scope link, or a value stored on the striker (the salvo's).
        bare = re.compile(r"value = (nd_taboo_world_relations_\w+|nd_salvo_world_relations)\b")
        for path in script_files():
            if path.name in ("nuclear_taboo_values.txt", "nuclear_deterrence_values.txt"):
                continue
            text = strip_comments(read(path))
            for m in bare.finditer(text):
                line = text[text.rfind("\n", 0, m.start()) + 1:text.find("\n", m.end())]
                self.assertNotIn("change_relations", line, f"{path.name}: {line.strip()}")

    def test_previews_name_the_run_price(self):
        sites = ((strip_comments(read(NUKE_ACTIONS)), "nd_taboo_tt_strike_first_use"),
                 (strip_comments(read(NUKE_ACTIONS)), "nd_taboo_tt_tactical_first_use"),
                 (strip_comments(read(ROOT / "events/nuclear_weapon_events.txt")), "nd_taboo_tt_strike_first_use"))
        for text, key in sites:
            self.assertIn(f"if = {{ limit = {{ nd_taboo_breaker_priced = yes }} custom_tooltip = {key}_breaker }}"
                          f" else = {{ custom_tooltip = {key} }}", squash(text), key)
        for key in ("nd_taboo_tt_strike_first_use_breaker", "nd_taboo_tt_tactical_first_use_breaker"):
            text = loc_value(key)
            self.assertIn("ScriptValue('nd_taboo_price_value')", text, key)
            self.assertIn("[concept_taboo_breaker]", text, key)

    def test_ai_use_decisions_read_the_price(self):
        self.assertNotIn("nd_taboo_value", block(self.values, "nd_taboo_ai_use_factor"))
        self.assertIn("nd_taboo_price_value", block(self.values, "nd_taboo_ai_use_factor"))
        dtrig = strip_comments(read(DETERRENCE_TRIGGERS))
        for name in ("nd_ai_first_use_open", "nd_ai_answer_restrains"):
            body = block(dtrig, name)
            self.assertNotIn("nd_taboo_value", body, name)
            self.assertIn("nd_taboo_price_value", body, name)

    def test_panel_row_and_concept(self):
        gui = read(PROGRAM_GUI)
        row = gui[gui.index("nd_taboo_breaker_sgui"):]
        row = row[:row.index("je_nuclear_program_widget_taboo_breaker_tt")]
        self.assertIn("je_nuclear_program_widget_taboo_breaker_value", row)
        self.assertIn("nd_taboo_breaker_priced = yes", block(strip_comments(read(PROGRAM_SGUIS)), "nd_taboo_breaker_sgui"))
        for key in ("je_nuclear_program_widget_taboo_breaker_value", "je_nuclear_program_widget_taboo_breaker_tt"):
            self.assertIn("ScriptValue('nd_taboo_breaker_days_left')", loc_value(key), key)
        self.assertIn("concept_taboo_breaker = {}", read(ROOT / "common/game_concepts/extra_concepts.txt"))
        self.assertIn("within the past year", loc_value("concept_taboo_breaker_desc"))


WAR_SUPPORT = ROOT / "common/script_values/zz_te_war_support_injections.txt"
HARDENING = [1, 2, 3, 4]
ERODING = [5, 6, 7, 8]


class TestBandEvents(unittest.TestCase):
    def setUp(self):
        self.taboo = strip_comments(read(TABOO_EFFECTS))
        self.values = strip_comments(read(TABOO_VALUES))
        self.events = strip_comments(read(TABOO_EVENTS))

    def test_band_check_uses_hysteresis_and_cooldown(self):
        self.assertIn("add = nd_taboo_band_hysteresis", block(self.values, "nd_taboo_up_threshold_value"))
        self.assertIn("subtract = nd_taboo_band_hysteresis", block(self.values, "nd_taboo_down_threshold_value"))
        self.assertIn("subtract = nd_taboo_event_cooldown_years", block(self.values, "nd_taboo_cooldown_cutoff_year"))
        trig = strip_comments(read(TABOO_TRIGGERS))
        self.assertIn("nd_taboo_value >= nd_taboo_up_threshold_value", block(trig, "nd_taboo_band_up_due"))
        self.assertIn("nd_taboo_value <= nd_taboo_down_threshold_value", block(trig, "nd_taboo_band_down_due"))
        self.assertIn("nd_taboo_cooldown_cutoff_year", block(trig, "nd_taboo_event_ready"))
        update = block(self.taboo, "nd_taboo_monthly_update")
        self.assertLess(update.index("add = nd_taboo_step_value"), update.index("nd_taboo_band_check = yes"))

    def test_every_band_event_is_fired_once_per_crossing(self):
        fired = re.findall(r"nd_taboo_fire_band_event = \{ N = (\d) EVENT = nuclear_taboo\.(\d) \}", self.taboo)
        self.assertEqual(sorted((int(n), int(e)) for n, e in fired), [(n, n) for n in range(1, 9)])

    def test_every_event_serves_armed_and_unarmed(self):
        for n in HARDENING + ERODING:
            body = block(self.events, f"nuclear_taboo.{n}")
            self.assertIn("nd_is_armed = yes", body, n)
            self.assertIn("nd_is_armed = no", body, n)
            self.assertIn("event_image", body, n)

    def test_options_never_write_the_score(self):
        for needle in ("nd_taboo_ledger_add", "nd_taboo_shock", "nd_taboo_note_use", "name = nd_taboo "):
            self.assertNotIn(needle, self.events, needle)
        for name in ("nd_taboo_opt_cut_arsenal", "nd_taboo_opt_stand_firm", "nd_taboo_opt_hold_line",
                     "nd_taboo_opt_champion", "nd_taboo_opt_keep_quiet", "nd_taboo_opt_seek_protector",
                     "nd_taboo_opt_modernise", "nd_taboo_opt_shelters"):
            body = block(self.taboo, name)
            for needle in ("nd_taboo_ledger_add", "nd_taboo_shock"):
                self.assertNotIn(needle, body, name)

    def test_cut_refreshes_the_hold(self):
        self.assertIn("nd_taboo_refresh_held = yes", block(self.taboo, "nd_taboo_opt_cut_arsenal"))

    def test_cut_option_does_not_raise_a_lower_ceiling(self):
        # M3, final-review.md: every copy of "Cut our arsenal in half" must
        # carry the ceiling guard.
        marks = [m.start() for m in re.finditer(r"name = nd_taboo_opt_cut\b", self.events)]
        self.assertEqual(len(marks), 4)
        for i in marks:
            window = self.events[i:i + 400]
            self.assertRegex(window, r"NOT = \{\s*AND = \{\s*has_variable = nd_warhead_ceiling\s*"
                                      r"var:nd_warhead_ceiling <= nd_taboo_half_arsenal_value\s*\}\s*\}")

    def test_firm_and_modernise_exclude_a_dismantling_country(self):
        # M3, final-review.md: "Our deterrent is not negotiable" and
        # "Modernise the arsenal" read oddly for a country taking its
        # arsenal apart.
        firm_marks = [m.start() for m in re.finditer(r"name = nd_taboo_opt_firm\b", self.events)]
        self.assertEqual(len(firm_marks), 4)
        for i in firm_marks:
            self.assertIn("nd_taboo_is_dismantling = no", self.events[i:i + 200])
        modernise_marks = [m.start() for m in re.finditer(r"name = nd_taboo_opt_modernise\b", self.events)]
        self.assertEqual(len(modernise_marks), 4)
        for i in modernise_marks:
            self.assertIn("nd_taboo_is_dismantling = no", self.events[i:i + 200])

    def test_civil_defence(self):
        ws = strip_comments(read(WAR_SUPPORT))
        self.assertIn("has_modifier = nd_taboo_civil_defence", ws)
        self.assertIn('desc = "WAR_SUPPORT_TE_CIVIL_DEFENCE"', ws)
        self.assertIn("multiplier = root.var:nd_taboo_civil_defence_cost_cached", block(self.taboo, "nd_taboo_opt_shelters"))
        self.assertNotIn("remove_variable = nd_taboo_civil_defence_cost_cached", self.taboo + self.events)
        for n in ERODING:
            immediate = block(block(self.events, f"nuclear_taboo.{n}"), "immediate")
            self.assertIn("name = nd_taboo_civil_defence_cost_cached", immediate, n)
        # The wardens in money, the shelters in goods: 12 steel and 10 tools, 1,000 at base price.
        method = read(ROOT / "common/production_methods/te_seat_of_government_pms.txt")
        purchase = block(strip_comments(read(ROOT / "common/static_modifiers/extra_modifiers.txt")), "te_seat_shelter_purchase")
        total = 0
        for good, base in (("steel", 50), ("tools", 40)):
            units = (float(re.search(rf"goods_input_{good}_add = (\d+)", method).group(1))
                     * float(re.search(rf"goods_input_{good}_mult = (\d+)", purchase).group(1)))
            self.assertIn(f"nd_taboo_shelter_{good} = {{ value = nd_taboo_shelter_sets multiply = {units:g} }}", self.values)
            total += units * base
        self.assertEqual(total, 1000)

    def test_option_numbers_match_their_constants(self):
        for key, name in (("nd_taboo_tt_protector", "nd_taboo_protector_relations"),
                          ("nd_taboo_tt_quiet_relations", "nd_taboo_quiet_relations"),
                          ("nd_taboo_tt_modernise", "nd_taboo_modernise_reliability"),
                          ("nd_taboo_tt_modernise", "nd_taboo_modernise_survivability")):
            n = abs(int(constant(self.values, name)))
            self.assertIn(str(n), loc_value(key), key)

    def test_event_keys_have_loc(self):
        keys = loc_keys()
        for n in HARDENING + ERODING:
            for suffix in ("t", "d", "f"):
                self.assertIn(f"nuclear_taboo.{n}.{suffix}", keys)
        for key in set(re.findall(r"name = (nd_taboo_opt_\w+)", self.events)):
            self.assertIn(key, keys, key)
        for key in ("nd_taboo_norm_champion", "nd_taboo_norm_champion_desc", "nd_taboo_civil_defence",
                    "nd_taboo_civil_defence_desc", "WAR_SUPPORT_TE_CIVIL_DEFENCE"):
            self.assertIn(key, keys, key)


ARMS_ARTICLE = ROOT / "common/treaty_articles/117_nuclear_arms_limitation.txt"


class TestArmsControl(unittest.TestCase):
    def setUp(self):
        self.taboo = strip_comments(read(TABOO_EFFECTS))
        self.values = strip_comments(read(TABOO_VALUES))

    def test_article_shape(self):
        self.assertTrue(ARMS_ARTICLE.read_bytes().startswith(b"\xef\xbb\xbf"))
        body = block(strip_comments(read(ARMS_ARTICLE)), "nuclear_arms_limitation")
        self.assertIn("kind = mutual", body)
        self.assertRegex(body, r"required_inputs = \{\s*quantity\s*\}")
        self.assertNotIn("country_treaty_leverage_generation_add", body)
        self.assertIn("quantity_input_value", body)

    def test_the_ceiling_cannot_float_above_the_arsenals(self):
        # Owner call, 2026-09-27: a ceiling far above any arsenal binds nobody
        # yet would earn full restraint credit, so the input tops out a quarter
        # above the larger party's arsenal (at least the floor).
        body = block(strip_comments(read(ARMS_ARTICLE)), "nuclear_arms_limitation")
        self.assertIn("value = nd_taboo_arms_quantity_cap_value", block(body, "quantity_max_value"))
        self.assertIn("max = nd_taboo_arms_quantity_cap_value", block(body, "quantity_input_value"))
        cap = block(self.values, "nd_taboo_arms_quantity_cap_value")
        self.assertIn("value = nd_taboo_arms_larger_arsenal_value", cap)
        self.assertIn("multiply = nd_taboo_arms_quantity_headroom", cap)
        self.assertIn("min = nd_taboo_arms_quantity_floor", cap)
        larger = block(self.values, "nd_taboo_arms_larger_arsenal_value")
        self.assertIn("scope:other_country.nd_stockpile", larger)
        self.assertIn("scope:target_country.nd_stockpile", larger)
        self.assertNotIn("nd_taboo_arms_quantity_max", self.values + strip_comments(read(ARMS_ARTICLE)))

    def test_only_a_treaty_can_make_an_exit_free(self):
        body = block(self.taboo, "nd_taboo_refresh_treaty_ceiling")
        self.assertIn("has_type = nuclear_arms_limitation", body)
        self.assertIn("scope:nd_tb_article.input_quantity", body)
        self.assertIn("var:nd_tb_new_ceiling > var:nd_treaty_ceiling", body)
        self.assertIn("exists = var:nd_treaty_ceiling_partner", body)
        self.assertIn("POINTS = nd_taboo_ledger_walkout", body)
        # The unilateral ceiling never shields a walk-out.
        self.assertNotIn("nd_warhead_ceiling", body)
        # The old ceiling is read (to decide the booking) before it is overwritten.
        self.assertLess(body.index("POINTS = nd_taboo_ledger_walkout"), body.index("name = nd_treaty_ceiling value"))

    def test_the_lowest_ceiling_binds(self):
        eff = block(self.values, "nd_taboo_effective_ceiling_value")
        self.assertIn("var:nd_treaty_ceiling < var:nd_warhead_ceiling", eff)
        held = block(strip_comments(read(TABOO_TRIGGERS)), "nd_taboo_programme_should_be_held")
        self.assertIn("nd_stockpile >= nd_taboo_effective_ceiling_value", held)
        self.assertIn("nd_taboo_has_ceiling = yes", held)
        retire = block(self.values, "nd_taboo_retire_this_month_value")
        self.assertIn("subtract = nd_taboo_effective_ceiling_value", retire)
        self.assertIn("nd_taboo_has_ceiling = yes", retire)
        monthly = block(self.taboo, "nd_taboo_country_monthly")
        self.assertLess(monthly.index("nd_taboo_refresh_treaty_ceiling = yes"), monthly.index("nd_taboo_refresh_held = yes"))
        self.assertIn("nd_stockpile > nd_taboo_effective_ceiling_value", monthly)

    def test_bound_countries_count_once_in_restraint(self):
        self.assertIn("has_variable = nd_treaty_ceiling", block(self.values, "nd_taboo_arms_control_weight_value"))
        self.assertIn("value = nd_taboo_arms_control_weight_value", block(self.values, "nd_taboo_part_restraint_value"))

    def test_evaluation_chance_is_root_only_possible_checks_the_partner(self):
        article = strip_comments(read(ARMS_ARTICLE))
        self.assertNotIn("other_country", block(article, "evaluation_chance"))
        self.assertIn("scope:other_country", block(article, "possible"))

    def test_ai_acceptance_weighs_growth_and_parity(self):
        article = strip_comments(read(ARMS_ARTICLE))
        accept = block(article, "inherent_accept_score")
        self.assertIn("nd_taboo_ai_arms_growth_value", accept)
        self.assertIn("nd_taboo_ai_arms_parity_value", accept)
        self.assertIn("scope:article.input_quantity", block(self.values, "nd_taboo_ai_arms_growth_value"))
        self.assertIn("scope:article.input_quantity", block(self.values, "nd_taboo_ai_arms_parity_value"))

    def test_quantity_input_value_reads_the_safe_accessor(self):
        article = strip_comments(read(ARMS_ARTICLE))
        self.assertNotIn("var:nuclear_weapon_stockpile", block(article, "quantity_input_value"))

    def test_panel_shows_a_treaty_ceiling(self):
        custom = strip_comments(read(PROGRAM_CUSTOM_LOC))
        self.assertIn("localization_key = nd_taboo_arsenal_treaty", block(custom, "nd_taboo_arsenal_status"))

    def test_article_keys_have_loc(self):
        keys = loc_keys()
        for key in ("nuclear_arms_limitation", "nuclear_arms_limitation_desc",
                    "nuclear_arms_limitation_effects_desc", "nuclear_arms_limitation_article_short_desc",
                    "nd_taboo_arms_party_tt", "nd_taboo_arms_quantity_tt", "nd_taboo_ai_arms_base",
                    "nd_taboo_ai_arms_militarist", "nd_taboo_arms_other_party_tt", "nd_taboo_ai_arms_growth",
                    "nd_taboo_ai_arms_parity", "nd_taboo_ai_arms_lopsided", "nd_taboo_ai_arms_unfinished",
                    "nd_taboo_arsenal_treaty"):
            self.assertIn(key, keys, key)


UN_DOCKET = ROOT / "common/scripted_effects/un_docket_effects.txt"
UN_VOTE_EVENTS = ROOT / "events/un_vote_events.txt"
UN_EVENTS = ROOT / "events/un_events.txt"


class TestUN(unittest.TestCase):
    def setUp(self):
        self.values = strip_comments(read(TABOO_VALUES))
        self.taboo = strip_comments(read(TABOO_EFFECTS))

    def test_un_part_needs_a_un_and_reads_the_three_conventions(self):
        body = block(self.values, "nd_taboo_part_un_value")
        for needle in ("has_global_variable = un_founded", "has_global_variable = un_agency_iaea",
                       "has_global_variable = un_agency_cppnm", "has_global_variable = un_agency_tpnw",
                       "global_var:un_authority", "max = nd_taboo_un_cap"):
            self.assertIn(needle, body)

    def test_un_cap_never_binds_the_three_conventions(self):
        # Owner ruling (§0.12 item 8): the ban adds up to 6 beside the NPT's 8
        # and the CPPNM's 4, so the cap must leave all three their full weight.
        import nuclear_taboo_sim as sim
        c = sim.load_constants(TABOO_VALUES)
        self.assertEqual(c["nd_taboo_un_tpnw_weight"], 6)
        full = c["nd_taboo_un_npt_weight"] + c["nd_taboo_un_cppnm_weight"] + c["nd_taboo_un_tpnw_weight"]
        self.assertGreaterEqual(c["nd_taboo_un_cap"], full)
        scenario = sim.Scenario("all three at full authority", un_authority=100, npt=True, cppnm=True, tpnw=True)
        self.assertEqual(sim._un_part(c, scenario), full)

    def test_ban_ceiling_is_its_own_and_the_lowest_binds(self):
        # The ban never writes nd_treaty_ceiling, which the treaty refresh
        # rebuilds from the articles every month, and it joins the effective
        # ceiling and the hold through its own variable.
        refresh = block(self.taboo, "nd_taboo_country_monthly")
        self.assertNotIn("nd_treaty_ceiling", refresh)
        self.assertIn("name = nd_tpnw_ceiling value = nd_taboo_ban_ceiling_now_value", refresh)
        monthly = block(self.taboo, "nd_taboo_country_monthly")
        self.assertLess(monthly.index("set_variable = { name = nd_tpnw_base value = nd_stockpile }"), monthly.index("nd_taboo_refresh_held = yes"))
        self.assertIn("nd_taboo_ban_ceiling_binds = yes", block(self.values, "nd_taboo_effective_ceiling_value"))
        self.assertIn("has_variable = nd_tpnw_ceiling",
                      block(strip_comments(read(TABOO_TRIGGERS)), "nd_taboo_has_ceiling"))

    def test_verdict_waits_on_a_nuclear_grievance(self):
        docket = strip_comments(read(UN_DOCKET))
        i = docket.index("un_docket_take_up_grievance = { KIND = nuclear CAUSE = 1 FOUND = scope:un_dkt_found_nuclear }")
        self.assertIn("name = nd_taboo_verdict_pending value = 1 days = 730", docket[i:i + 400])

    def test_every_condemnation_outcome_books_the_verdict(self):
        option = block(strip_comments(read(UN_VOTE_EVENTS)), "un_vote.2")
        self.assertEqual(option.count("nd_taboo_verdict = { PASSED = yes }"), 1)
        self.assertEqual(option.count("nd_taboo_verdict = { PASSED = no }"), 2)
        self.assertEqual(option.count("remove_variable = nd_taboo_verdict_pending"), 3)

    def test_verdict_prints_what_it_does(self):
        body = block(self.taboo, "nd_taboo_verdict")
        self.assertEqual(body.count("custom_tooltip = {"), 2)
        self.assertIn("text = nd_taboo_tt_verdict_passed", body)
        self.assertIn("text = nd_taboo_tt_verdict_failed", body)

    def test_cooperation_reaches_past_drift(self):
        import nuclear_taboo_sim as sim
        c = sim.load_constants(TABOO_VALUES)
        score, target = sim.simulate(sim.SCENARIOS["cooperative"], c, years=100)[-1]
        self.assertGreater(target, 80)

    def test_un_keys_have_loc(self):
        keys = loc_keys()
        for key in ("nd_taboo_bd_un", "nd_taboo_tt_verdict_passed", "nd_taboo_tt_verdict_failed"):
            self.assertIn(key, keys, key)

    def test_failed_branch_keeps_its_topic_guard(self):
        option = block(strip_comments(read(UN_VOTE_EVENTS)), "un_vote.2")
        i = option.index("custom_tooltip = un_vote_failed_tt")
        j = option.index("nd_taboo_verdict", i)
        failed_block = option[i:j]
        self.assertIn("has_tag = un_topic_condemn", failed_block)

    def test_every_verdict_block_is_bound_to_the_nuclear_grievance(self):
        option = block(strip_comments(read(UN_VOTE_EVENTS)), "un_vote.2")
        self.assertEqual(option.count("has_tag = un_res_nuclear_grievance"), 3)

    def test_a_nuclear_use_can_be_condemned_through_the_cooldown(self):
        # Owner call, 2026-09-27: the condemn topic's worldwide cooldown must
        # not keep a nuclear use from the Assembly's verdict.
        event = block(strip_comments(read(UN_EVENTS)), "un_events.2")
        option_a = event[event.index("name = un_events.2.a"):event.index("name = un_events.2.b")]
        self.assertIn("trigger = { un_docket_appeal_may_condemn = yes }", option_a)
        docket = strip_comments(read(ROOT / "common/scripted_triggers/un_docket_triggers.txt"))
        gate = block(block(docket, "un_docket_appeal_may_condemn"), "OR")
        self.assertIn("NOT = { un_resolution_topic_on_cooldown = { TOPIC = condemn } }", gate)
        self.assertIn("un_docket_cause_is = { CAUSE = 1 }", gate)
        self.assertIn("nd_taboo_tt_condemn_open", loc_keys())


if __name__ == "__main__":
    unittest.main()
