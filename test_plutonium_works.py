"""The Plutonium Works, plutonium and the hydrogen bomb (docs/systems/mod_systems/plutonium_works.md; owner, 2026-12-31).

Run: python3 test_plutonium_works.py
"""

import math
import re
import unittest
from pathlib import Path

from test_nuclear_delivery import constant
from test_nuclear_deterrence import block, read, strip_comments

ROOT = Path(__file__).resolve().parent
VALUES = ROOT / "common/script_values/nuclear_plutonium_values.txt"
EXTRA_VALUES = ROOT / "common/script_values/extra_script_values.txt"
TRIGGERS = ROOT / "common/scripted_triggers/nuclear_plutonium_triggers.txt"
EFFECTS = ROOT / "common/scripted_effects/nuclear_plutonium_effects.txt"
METHODS = ROOT / "common/production_methods/te_plutonium_works_pms.txt"
BUILDING = ROOT / "common/buildings/07_zz_te_plutonium_works.txt"
IDLE = ROOT / "common/static_modifiers/extra_modifiers.txt"
TYPES = ROOT / "common/modifier_type_definitions/mod_entity_modifier_types.txt"
PMS = ("pm_te_production_piles", "pm_te_production_reactors", "pm_te_automated_reprocessing")
# Vanilla's base prices, common/goods/00_goods.txt.
PRICES = {"steel": 50, "tools": 40, "lead": 40, "electricity": 30, "sulfur": 50, "explosives": 50}


def figures(path):
    """A file's text without comments or the spaces before them, for constant()."""
    return re.sub(r"[ \t]+$", "", strip_comments(read(path)), flags=re.M)


def flat(path, name):
    return " ".join(block(strip_comments(read(path)), name).split())


class TestWorks(unittest.TestCase):
    def setUp(self):
        self.methods = {pm: block(strip_comments(read(METHODS)), pm) for pm in PMS}

    def goods(self, pm):
        return {g: float(n) for g, n in re.findall(r"goods_input_(\w+)_add = ([\d.]+)", self.methods[pm])}

    def test_a_week_costs_what_the_owner_settled(self):
        import json
        prices = json.loads((ROOT / "vanilla_parsed/common/goods.json").read_text())
        text = json.dumps(prices)
        for good, price in PRICES.items():
            self.assertRegex(text, rf'"{good}": .*?"cost".*?{price}\b')
        values = figures(VALUES)
        for n, pm in enumerate(PMS, 1):
            with self.subTest(pm=pm):
                total = sum(units * PRICES[good] for good, units in self.goods(pm).items())
                self.assertEqual(total, constant(values, f"nd_pu_goods_cost_{n}"))
        self.assertEqual(constant(values, "nd_pu_goods_cost_1"), 10000)

    def test_the_ai_s_sums_read_the_methods_outputs(self):
        out = [float(re.search(r"state_te_plutonium_add = ([\d.]+)", self.methods[pm]).group(1)) for pm in PMS]
        self.assertEqual(out, [0.7, 1, 1.4])
        level = flat(VALUES, "nd_pu_ai_level_output")
        self.assertEqual([float(v) for v in re.findall(r"value = ([\d.]+)", level)], out)
        self.assertIn(f"multiply = {out[0]}", flat(VALUES, "nd_pu_ai_rate_piles"))

    def test_an_idle_works_buys_none_of_any_good(self):
        """Each line a method buys has its _mult on the idle modifier, registered, at 1 a unit."""
        idle = block(strip_comments(read(IDLE)), "te_plutonium_works_idle")
        types = strip_comments(read(TYPES))
        scaled = set(re.findall(r"goods_input_(\w+)_mult = 1\b", idle))
        for pm in PMS:
            self.assertEqual(set(self.goods(pm)), scaled, pm)
        for good in ("lead", "sulfur"):
            self.assertIn(f"goods_input_{good}_mult", types)
        self.assertIn("state_te_plutonium_add", types)

    def test_a_thousand_staff_a_level(self):
        for pm, body in self.methods.items():
            self.assertEqual(sum(int(n) for n in re.findall(r"building_employment_\w+_add = (\d+)", body)), 1000, pm)

    def test_orders_wait_for_a_third_of_the_design(self):
        self.assertIn("owner ?= { nd_pu_may_build_works = yes }", " ".join(read(BUILDING).split()))
        self.assertIn("nd_display_proj_progress_1 >= nd_pu_design_third", flat(TRIGGERS, "nd_pu_design_far_enough"))
        self.assertEqual(constant(figures(VALUES), "nd_pu_design_third"), 33)


class TestPlutonium(unittest.TestCase):
    def test_the_figures(self):
        values = figures(VALUES)
        for name, value in (("nd_pu_upkeep_share", 0.01), ("nd_pu_store_full", 5), ("nd_pu_store_first", 1),
                            ("nd_pu_hydrogen_part", 0.4), ("nd_pu_warheads_per_free_level", 15)):
            self.assertEqual(constant(values, name), value, name)

    def test_the_week(self):
        body = flat(EFFECTS, "nd_pu_weekly")
        self.assertIn("change_variable = { name = nd_plutonium add = { value = nd_pu_net divide = 52 } }", body)
        self.assertIn("limit = { nd_pu_builds_warheads = yes var:nd_plutonium >= nd_pu_warhead_cost } "
                      "change_variable = { name = nd_plutonium subtract = nd_pu_warhead_cost } "
                      "change_variable = { name = nuclear_weapon_stockpile add = 1 }", body)
        # A warhead is lost only for a whole warhead's worth of missed upkeep.
        self.assertIn("var:nd_pu_short >= 1 var:nuclear_weapon_stockpile >= 1", body)

    def test_called_once_after_the_programme(self):
        je = strip_comments(read(ROOT / "common/journal_entries/je_nuclear_program.txt"))
        self.assertEqual(je.count("nd_pu_weekly = yes"), 1)
        self.assertGreater(je.index("nd_pu_weekly = yes"), je.index("nuclear_program_weekly_progress = yes"))

    def test_no_new_warhead_when_held(self):
        builds = flat(TRIGGERS, "nd_pu_builds_warheads")
        for clause in ("nd_pu_stopped = no", "nd_at_arsenal_ceiling = no", "nuclear_program_ai_at_stockpile_cap = no"):
            self.assertIn(clause, builds)
        # A ceiling holds new warheads, not the plutonium that keeps the old ones.
        self.assertNotIn("ceiling", flat(TRIGGERS, "nd_pu_stopped"))

    def test_the_idle_modifier_is_replaced_not_stacked(self):
        body = flat(EFFECTS, "nd_pu_monthly")
        self.assertLess(body.index("remove_modifier = te_plutonium_works_idle"),
                        body.index("add_modifier = { name = te_plutonium_works_idle"))
        self.assertEqual(body.count("add_modifier"), 1)


class TestAI(unittest.TestCase):
    def test_the_arms_race(self):
        values = figures(EXTRA_VALUES)
        self.assertEqual(constant(values, "nuclear_ai_race_lead"), 1.1)
        self.assertEqual(constant(values, "nuclear_ai_race_reluctance_from"), 250)
        self.assertEqual(constant(values, "nuclear_ai_race_gdp_share"), 0.01)
        wish = flat(EXTRA_VALUES, "nuclear_ai_arms_race_wish")
        # The world's estimate, never the rival's true count.
        self.assertEqual(flat(EXTRA_VALUES, "nuclear_ai_race_pressure"),
                         "value = 0 if = { limit = { nd_in_arms_race = yes } "
                         "var:nd_main_rival = { add = nd_shown_public_estimate } multiply = nuclear_ai_race_lead }")
        self.assertNotIn("nd_stockpile", wish.split("nuclear_ai_race_gdp_share")[0])
        self.assertIn("limit = { nd_pu_bill_share > nuclear_ai_race_gdp_share } max = nd_stockpile", wish)
        race = flat(TRIGGERS, "nd_in_arms_race")
        self.assertEqual(race.count("country_rank >= rank_value:great_power"), 2)
        self.assertIn("nd_believed_armed = yes", race)
        self.assertTrue(flat(EXTRA_VALUES, "nuclear_ai_desired_stockpile").endswith("min = nuclear_ai_arms_race_wish"))

    def test_reluctance_grows_past_the_line_and_nothing_runs_away(self):
        """The wish is line x (2 - line / pressure) past the line: continuous there,
        under twice the line whatever the estimate, and a race of two settles."""
        wish = flat(EXTRA_VALUES, "nuclear_ai_arms_race_wish")
        self.assertTrue(wish.startswith(
            "value = nuclear_ai_race_pressure if = { limit = { nuclear_ai_race_pressure > nuclear_ai_race_line } "
            "value = nuclear_ai_race_line divide = nuclear_ai_race_pressure multiply = -1 add = 2 "
            "multiply = nuclear_ai_race_line }"), wish)
        self.assertEqual(flat(EXTRA_VALUES, "nuclear_ai_race_line"),
                         "value = nuclear_ai_race_reluctance_from multiply = nd_taboo_ai_arsenal_factor")

        def wanted(rival, line):
            pressure = 1.1 * rival
            return math.ceil(round(pressure if pressure <= line else line * (2 - line / pressure), 6))

        for line, settled in ((325, 423), (250, 326), (125, 163)):
            for error in (1, 1.5):
                arsenal = 10
                for _ in range(500):
                    arsenal = max(arsenal, wanted(arsenal * error, line))
                self.assertLessEqual(arsenal, 2 * line)
                if error == 1:
                    self.assertEqual(arsenal, settled)
        self.assertEqual([wanted(rival, 250) for rival in (200, 300, 400, 600)], [220, 311, 358, 406])

    def test_a_low_estimate_scraps_nothing_in_a_race(self):
        values = ROOT / "common/script_values/nuclear_taboo_values.txt"
        self.assertEqual(flat(values, "nd_taboo_ai_reduce_margin"),
                         "value = nd_taboo_ai_reduce_margin_calm if = { limit = { nd_in_arms_race = yes } "
                         "value = nd_taboo_ai_reduce_margin_race }")

    def test_an_ai_with_a_cap_of_0_runs_no_program(self):
        self.assertIn("var:nuclear_weapons_program_first_nuke_done = 0 } if = { limit = { nuclear_ai_stockpile_cap >= 1 } "
                      "value = nuclear_ai_first_bomb_funding } }", flat(EXTRA_VALUES, "nuclear_ai_funding_wanted"))
        self.assertIn("nuclear_ai_stockpile_cap >= 1", flat(TRIGGERS, "nd_pu_ai_orders_works"))
        step = flat(ROOT / "common/scripted_effects/nuclear_weapon_effects.txt", "nuclear_program_weekly_progress")
        self.assertIn("nd_pu_store >= nd_pu_store_first nuclear_program_ai_at_stockpile_cap = no", step)

    def test_a_race_that_ends_is_cut_back_by_degree(self):
        target = flat(ROOT / "common/script_values/nuclear_taboo_values.txt", "nd_taboo_ai_reduce_target_value")
        self.assertEqual(target, "value = nd_stockpile multiply = nd_taboo_ai_reduce_keep floor = yes "
                                 "min = nuclear_ai_desired_stockpile")

    def test_an_ai_that_builds_no_more_keeps_a_small_store(self):
        self.assertIn("limit = { OR = { nuclear_program_ai_at_stockpile_cap = yes "
                      "AND = { is_ai = yes nd_at_arsenal_ceiling = yes } } } value = nd_pu_store_first",
                      flat(VALUES, "nd_pu_store_wanted"))
        self.assertIn("value = nd_pu_store_wanted subtract = nd_pu_store min = 0", flat(VALUES, "nd_pu_run_wanted"))

    def test_a_ceiling_caps_the_arsenal_it_orders_for(self):
        self.assertIn("if = { limit = { nd_taboo_has_ceiling = yes } max = nd_taboo_effective_ceiling_value } "
                      "subtract = nd_stockpile", flat(VALUES, "nd_pu_ai_rate_wanted"))

    def test_idle_funding_cannot_be_raised(self):
        self.assertIn("nuclear_program_funding_idle = no",
                      flat(ROOT / "common/scripted_triggers/nuke_triggers.txt", "nuclear_program_possible_increase_funding"))

    def test_the_works_it_orders(self):
        orders = flat(TRIGGERS, "nd_pu_ai_orders_works")
        self.assertIn("nd_pu_levels < nd_pu_ai_levels_wanted", orders)
        self.assertIn("OR = { nd_pu_levels < 1 nd_pu_bill_share_next <= nuclear_ai_race_gdp_share }", orders)
        self.assertTrue(flat(VALUES, "nd_pu_ai_levels_wanted").endswith("min = 1 max = nd_pu_levels_max_ai"))


class TestOldSavesAndStarts(unittest.TestCase):
    def test_the_migration_runs_once_and_gives_each_arsenal_works(self):
        body = flat(EFFECTS, "nd_pu_migrate")
        self.assertTrue(body.startswith("set_global_variable = nd_pu_migrated"))
        self.assertIn("limit = { nd_is_armed = yes nd_pu_levels < 1 }", body)
        self.assertIn("divide = nd_pu_warheads_per_free_level ceiling = yes min = 1", body)
        gate = " ".join(strip_comments(read(ROOT / "common/on_actions/nuclear_plutonium_on_actions.txt")).split())
        self.assertIn("NOT = { has_global_variable = nd_pu_migrated } } nd_pu_migrate = yes", gate)

    def test_both_starts_place_their_own(self):
        for path in ("companions/late_start_1946/common/history/extra_history.txt",
                     "companions/modern_start_2026/common/scripted_effects/te_modern_start_forces.txt"):
            self.assertIn("set_global_variable = nd_pu_migrated", strip_comments(read(ROOT / path)), path)


class TestProgramEvents(unittest.TestCase):
    """An event before the first bomb moves its plutonium as well as its design."""

    EFFECTS = ROOT / "common/scripted_effects/te_event_agency_d_effects.txt"

    def test_a_setback_takes_the_same_share_of_both(self):
        body = flat(self.EFFECTS, "nw_prolif_progress_setback")
        self.assertIn("name = nuclear_weapon_program_progress subtract = $AMOUNT$", body)
        self.assertIn("var:nuclear_weapons_program_first_nuke_done ?= 0 } change_variable = "
                      "{ name = nd_plutonium subtract = { value = $AMOUNT$ divide = 100 } } "
                      "if = { limit = { var:nd_plutonium < 0 } set_variable = { name = nd_plutonium value = 0 } }", body)

    def test_a_gain_makes_plutonium_only_in_a_works(self):
        body = flat(self.EFFECTS, "nw_program_progress_gain")
        self.assertIn("name = nuclear_weapon_program_progress add = $AMOUNT$", body)
        self.assertIn("nd_pu_levels >= 1 } change_variable = { name = nd_plutonium add =", body)

    def test_events_change_progress_only_through_the_two_effects(self):
        events = (ROOT / "events/nuclear_weapon_events.txt").read_text(encoding="utf-8-sig")
        self.assertNotIn("name = nuclear_weapon_program_progress", events)

    def test_a_frozen_program_is_offered_no_gain(self):
        may = flat(ROOT / "common/scripted_triggers/nuke_triggers.txt", "nuclear_program_may_advance")
        for name in ("country_nuclear_program_pause_bool", "country_nuclear_disarmament_bool"):
            self.assertIn(f"NOT = {{ modifier:{name} = yes }}", may)
        events = (ROOT / "events/nuclear_weapon_events.txt").read_text(encoding="utf-8-sig")
        options = [part for part in events.split("\toption = {") if "nw_program_progress_gain" in part]
        self.assertEqual(len(options), 2)
        for option in options:
            self.assertIn("nuclear_program_may_advance = yes", option)

    def test_the_alert_waits_for_half_the_plutonium(self):
        step = flat(ROOT / "common/scripted_effects/nuclear_weapon_effects.txt", "nuclear_program_weekly_progress")
        self.assertIn("var:nuclear_weapon_program_progress >= 75 nd_pu_store >= 0.5", step)


if __name__ == "__main__":
    unittest.main()
