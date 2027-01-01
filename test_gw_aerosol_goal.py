"""Geoengineering's temperature to hold (te_geoengineering_politics_on).

Design: docs/superpowers/specs/2026-12-24-geoengineering-politics-design.md. The
script values are run as written, with the switch forced on, against a Python
model of the rule: each deployer flies only while the world is warmer than its
goal, the aerosols hide at most 2 °C, and the efforts pay for exactly the haze
that flies. Nothing in the engine would notice a bill that pays for a haze
nobody flies, or a goal button whose hover promises another temperature.
"""

import itertools
import math
import re
import unittest
from pathlib import Path

from test_seabed_script import strip_comments
from test_space_race_soft_cap import _parse
from test_tax_code_rule import load

ROOT = Path(__file__).resolve().parent
GOAL = "common/script_values/gw_aerosol_goal_values.txt"
AEROSOL = "common/script_values/global_warming_aerosol_values.txt"
EFFECTS = "common/scripted_effects/global_warming_effects.txt"
TRIGGERS = "common/scripted_triggers/global_warming_triggers.txt"
SWITCH = "te_geoengineering_politics_on"
GOALS = (0.5, 1.0, 1.5, 2.0, 2.5, 3.0)
CAP = 2.0
PER_DEGREE = 2.6e9      # the GDP whose fleet hides a degree


def _text(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")


def _loc(key):
    for path in sorted((ROOT / "localization/english").glob("*_l_english.yml")):
        m = re.search(rf'(?m)^ {re.escape(key)}:\d+ "(.*)"', path.read_text(encoding="utf-8-sig"))
        if m:
            return m.group(1)
    raise AssertionError(f"no loc for {key}")


def _bodies(path):
    return {key: body for key, _, body in _parse(_text(path))}


class World:
    """A fail-closed evaluator of the script values, for one country in one
    world: `given` fixes values the engine or another file supplies."""

    COMPARE = {"<": lambda a, b: a < b, ">": lambda a, b: a > b, "<=": lambda a, b: a <= b,
               ">=": lambda a, b: a >= b, "=": lambda a, b: a == b}
    VALUES = {**_bodies(AEROSOL), **_bodies(GOAL)}

    def __init__(self, warming, globals_=None, variables=None, dust=0.0, switch=True, given=None):
        self.globals = dict(globals_ or {})
        if dust:
            self.globals["gw_g_reflector_nuclear"] = dust
        self.vars = dict(variables or {})
        self.switch = switch
        self.given = {"gw_unmasked_temperature": warming, "gw_aerosol_goods_factor": 1.0,
                      "gw_aerosol_set_price": 1000.0, **(given or {})}

    def number(self, token):
        if isinstance(token, list):
            return self.run(token)
        try:
            return float(token)
        except ValueError:
            pass
        if token.startswith("var:"):
            return float(self.vars[token[4:]])       # KeyError: an unguarded read
        if token.startswith("global_var:"):
            return float(self.globals[token[11:]])
        if token in self.given:
            return float(self.given[token])
        return self.number(self.VALUES[token])

    def holds(self, body):
        for key, op, value in body:
            if key == "has_variable":
                ok = value in self.vars
            elif key == "has_global_variable":
                ok = value in self.globals
            elif key == "has_journal_entry":
                ok = True
            elif key == SWITCH:
                ok = self.switch == (value == "yes")
            elif key == "gw_policy_aerosol_injection_active":
                ok = ("gw_aerosol_injection_policy" in self.vars) == (value == "yes")
            elif key == "gw_country_in_monsoon_region":
                ok = self.given.get(key, False) == (value == "yes")
            elif key == "capital":
                ok = self.holds(value)
            else:
                ok = self.COMPARE[op](self.number(key), self.number(value))
            if not ok:
                return False
        return True

    def run(self, body):
        x, taken = 0.0, False
        for key, _, value in body:
            if key in ("if", "else_if", "else"):
                if key == "if":
                    taken = False
                if taken:
                    continue
                limit = [v for k, _, v in value if k == "limit"]
                if limit and not self.holds(limit[0]):
                    continue
                taken = True
                x = self.steps(x, [t for t in value if t[0] != "limit"])
            else:
                x = self.steps(x, [(key, "=", value)])
        return x

    def steps(self, x, body):
        for key, _, value in body:
            if key == "value":
                x = self.number(value)
            elif key == "add":
                x += self.number(value)
            elif key == "subtract":
                x -= self.number(value)
            elif key == "multiply":
                x *= self.number(value)
            elif key == "divide":
                x /= self.number(value)              # ZeroDivisionError: an unguarded one
            elif key == "min":
                x = max(x, self.number(value))
            elif key == "max":
                x = min(x, self.number(value))
            elif key == "round":
                x = float(math.floor(x + 0.5 + 1e-9))
            elif key == "ceiling":
                x = float(math.ceil(x - 1e-9))
            elif key == "floor":
                x = float(math.floor(x + 1e-9))
            else:
                raise AssertionError(f"unknown step {key}")
        return x


def _fleets(capacities):
    """The counts' globals for six capacities in degrees."""
    return {f"gw_g_aerosol_capacity_{i}": c for i, c in enumerate(capacities, 1)}


def _efforts(world):
    """gw_aerosol_store_effort_effect as each call runs it."""
    effect = _text(EFFECTS)
    body = effect[effect.index("gw_aerosol_store_effort_effect = {"):]
    body = body[body.index("value = {") :]
    body = body[: body.index("\n\t\t}") + 4]
    calls = re.findall(r"gw_aerosol_store_effort_effect = \{ N = (\d) ABOVE = ([\d.]+) AT = ([\d.]+) \}", effect)
    out = []
    for n, above, at in calls:
        script = body.replace("$N$", n).replace("$ABOVE$", above).replace("$AT$", at)
        out.append(world.run(_parse(script)[0][2]))
    return out


def _step(warming, capacities, dust=0.0):
    """One monthly step: the target, the settled temperature and the efforts."""
    world = World(warming, _fleets(capacities), dust=dust)
    world.globals["gw_g_aerosol_target"] = world.number("gw_aerosol_target_value")
    world.globals["gw_g_aerosol_settled"] = world.number("gw_aerosol_settled_value")
    efforts = _efforts(world)
    for i, e in enumerate(efforts, 1):
        world.globals[f"gw_g_aerosol_effort_{i}"] = e
    return world, world.globals["gw_g_aerosol_target"], world.globals["gw_g_aerosol_settled"], efforts


GRID = [(t, caps) for t in (0.0, 0.4, 1.0, 1.23, 2.0, 2.77, 3.0, 4.5)
        for caps in itertools.product((0.0, 0.31, 1.4), repeat=6) if sum(caps)][::5]


class TargetTest(unittest.TestCase):
    def test_the_grid_against_the_model(self):
        for warming, caps in GRID:
            _, target, settled, efforts = _step(warming, caps)
            reach = [min(sum(caps[: i + 1]), warming - g) for i, g in enumerate(GOALS)]
            model = min(CAP, max(0.0, *reach))
            where = (warming, caps)
            self.assertAlmostEqual(target, model, delta=0.0051, msg=where)
            self.assertAlmostEqual(settled, warming - target, places=6, msg=where)
            # The bill pays for exactly the haze that flies.
            self.assertAlmostEqual(sum(e * c for e, c in zip(efforts, caps)), target, delta=0.011, msg=where)
            for goal, cap, effort in zip(GOALS, caps, efforts):
                self.assertTrue(0 <= effort <= 1, where)
                if cap and goal > settled + 0.01:
                    self.assertEqual(effort, 0, where)       # content with the world: standing by
            flying = [g for g, c in zip(GOALS, caps) if c]
            if target:
                self.assertGreaterEqual(settled, min(flying) - 0.0051, where)

    def test_the_lowest_goal_that_can_be_reached_sets_the_temperature(self):
        # A cold-loving two degrees against a mild three: the first flies alone.
        _, target, settled, efforts = _step(3.0, (0, 1.9, 0, 0, 0, 1.0))
        self.assertEqual((target, settled), (1.9, 1.1))
        self.assertEqual((efforts[1], efforts[5]), (1, 0))

    def test_the_cap_is_shared_by_the_classes_short_of_their_goal(self):
        _, target, settled, efforts = _step(4.5, (3.0, 1.0, 0, 0, 0, 0))
        self.assertEqual((target, settled), (2.0, 2.5))
        self.assertEqual(efforts[:2], [0.5, 0.5])

    def test_dust_spares_the_fleet(self):
        """A nuclear war's dust hides warming too, so the haze has less to do."""
        _, target, settled, _ = _step(3.0, (0, 0, 2.0, 0, 0, 0), dust=1.0)
        self.assertEqual((target, settled), (0.5, 1.5))

    def test_the_mask_is_not_read(self):
        """The target can't chase its own effect."""
        for name in ("gw_aerosol_goal_target_value", "gw_aerosol_settled_value", "gw_aerosol_goal_warming"):
            self.assertNotIn("gw_aerosol_mask", str(World.VALUES[name]))


def _fly(world):
    """The step's last part: the country's share, stored for the month."""
    world.vars["gw_aerosol_effort"] = world.number("gw_aerosol_effort_value")


class CountryTest(unittest.TestCase):
    def test_a_goal_raised_between_the_step_and_the_purchase_flies_nothing_free(self):
        """The haze is counted on the 1st and the goods are bought on the country's own day."""
        world, *_ = _step(3.0, (0, 1.0, 0, 0, 0, 0))
        world.vars.update(gw_aerosol_goal=2, gw_aerosol_injection_policy=1)
        world.given["gdp"] = PER_DEGREE
        _fly(world)
        self.assertAlmostEqual(world.number("gw_aerosol_sets_wanted"), 500)
        world.vars["gw_aerosol_goal"] = 6                                    # stands by from the next step
        self.assertAlmostEqual(world.number("gw_aerosol_sets_wanted"), 500)
        del world.vars["gw_aerosol_injection_policy"], world.vars["gw_aerosol_goal"]
        self.assertAlmostEqual(world.number("gw_aerosol_sets_wanted"), 500)  # ended: the month is owed
        del world.vars["gw_aerosol_effort"]
        self.assertEqual(world.number("gw_aerosol_sets_wanted"), 0)

    def test_with_the_switch_off_an_ended_month_is_owed_too(self):
        """Live play: repealed before the country's own day and adopted again before the 1st."""
        world = World(3.0, {"gw_g_aerosol_target": 1.0}, {"gw_aerosol_injection_policy": 1}, switch=False,
                      given={"gdp": PER_DEGREE, "gw_aerosol_world_capacity": 2.0, "gw_aerosol_target": 1.0})
        _fly(world)
        flying = world.number("gw_aerosol_sets_wanted")
        self.assertAlmostEqual(flying, 250)   # half its fleet, as the other half of the world's
        del world.vars["gw_aerosol_injection_policy"]
        world.given["gw_aerosol_world_capacity"] = 0                         # nobody else flies
        self.assertAlmostEqual(world.number("gw_aerosol_sets_wanted"), flying)
        del world.vars["gw_aerosol_effort"]
        self.assertEqual(world.number("gw_aerosol_sets_wanted"), 0)
        step = _text(EFFECTS).split("gw_aerosol_goal_step_effect = {\n", 1)[1].split("\n}", 1)[0]
        self.assertIn("\n\tevery_country = {\n\t\tlimit = { gw_policy_aerosol_injection_active = yes }\n"
                      "\t\tset_variable = { name = gw_aerosol_effort", step)   # outside the switch

    def test_the_step_stores_and_drops_the_effort(self):
        step = _text(EFFECTS).split("gw_aerosol_goal_step_effect = {\n", 1)[1].split("\n}", 1)[0]
        store = step.index("name = gw_aerosol_effort value = gw_aerosol_effort_value")
        drop = step.index("remove_variable = gw_aerosol_effort")
        self.assertLess(step.index("N = 6"), store)
        self.assertLess(store, drop)
        self.assertLess(drop, step.index("gw_aerosol_deployer_month_effect"))

    def test_a_wind_down_starts_from_todays_effort(self):
        """Not its square: the effort stays as flown until the next step."""
        world, *_ = _step(2.0, (0, 0, 1.0, 0, 0, 0))
        world.vars.update(gw_aerosol_goal=3)
        _fly(world)
        world.vars["gw_aerosol_wind"] = world.number("gw_aerosol_own_effort")
        self.assertAlmostEqual(world.number("gw_aerosol_own_effort"), 0.5)
        after, *_ = _step(2.0, (0, 0, 1.0 * world.number("gw_aerosol_weight"), 0, 0, 0))
        after.vars.update(world.vars)
        _fly(after)
        self.assertAlmostEqual(after.number("gw_aerosol_own_effort"), 0.5)

    def test_the_goods_follow_the_effort(self):
        world, *_ = _step(2.0, (0, 0, 2.0, 0, 0, 0))
        world.vars["gw_aerosol_goal"] = 3
        world.given["gdp"] = 2 * PER_DEGREE
        self.assertEqual(world.number("gw_aerosol_cost_now_value"), 0)       # no policy, no goods
        world.vars["gw_aerosol_injection_policy"] = 1
        _fly(world)
        self.assertAlmostEqual(world.number("gw_aerosol_own_effort"), 0.25)
        self.assertAlmostEqual(world.number("gw_aerosol_sets_wanted"), 250)  # half a degree
        self.assertAlmostEqual(world.number("gw_aerosol_cost_now_value"), 250000)

    def test_with_the_switch_off_the_fleets_share_the_haze_and_its_bill(self):
        world = World(3.0, {"gw_g_aerosol_capacity": 4.0}, switch=False)
        world.globals["gw_g_aerosol_target"] = world.number("gw_aerosol_target_value")
        self.assertEqual(world.globals["gw_g_aerosol_target"], CAP)
        world.vars["gw_aerosol_injection_policy"] = 1
        world.given["gdp"] = 3 * PER_DEGREE
        self.assertAlmostEqual(world.number("gw_aerosol_sets_wanted"), 750)  # three quarters of two degrees
        # Two degrees' warming for one country alone, and the hover of one that would join.
        alone = World(1.5, {"gw_g_aerosol_capacity": 0.0}, switch=False, given={"gdp": 3 * PER_DEGREE})
        self.assertEqual(alone.number("gw_aerosol_own_effort"), 0)
        self.assertAlmostEqual(alone.number("gw_aerosol_join_degrees"), 1.5)
        self.assertAlmostEqual(alone.number("gw_aerosol_join_cost"), 750000)

    def test_the_hover_is_what_happens(self):
        """gw_aerosol_settled_if_<k> against a step run with the country there."""
        others = (0.3, 0, 0.6, 0, 0, 0.4)
        own = 0.8
        for warming in (1.2, 2.4, 3.6):
            for now, then in itertools.product(range(1, 7), repeat=2):
                caps = list(others)
                caps[now - 1] += own
                world, *_ = _step(warming, caps)
                world.vars.update(gw_aerosol_counted_class=now, gw_aerosol_counted=own)
                world.given["gdp"] = own * PER_DEGREE
                moved = list(others)
                moved[then - 1] += own
                self.assertAlmostEqual(world.number(f"gw_aerosol_settled_if_{then}"), _step(warming, moved)[2],
                                       delta=0.0051, msg=(warming, now, then))

    def test_adopting_flies_and_an_older_haze_keeps_its_climate(self):
        for warming in (1.0, 1.3, 1.5, 2.2, 3.4, 5.0):
            goal = World(warming).number("gw_aerosol_default_class") / 2
            self.assertLess(goal, warming)
        # T 2.2 under a 1.0 haze settles at 1.2: the goal is 1.0, not the default 2.0.
        world = World(2.2, {"gw_g_aerosol_target": 1.0})
        self.assertEqual(world.number("gw_aerosol_seed_class"), 2)

    def test_the_wind_down_ends_after_its_years(self):
        world, *_ = _step(3.0, (0, 0.9, 0, 0, 0, 0))
        world.vars["gw_aerosol_goal"] = 2
        _fly(world)
        step = world.number("gw_aerosol_wind_step_value")
        world.vars.update(gw_aerosol_wind_step=step, gw_aerosol_wind=world.number("gw_aerosol_own_effort"))
        years = World.VALUES["gw_aerosol_wind_years"]
        self.assertEqual(world.number("gw_aerosol_wind_years_left"), float(years))
        months = 0
        while world.vars["gw_aerosol_wind"] > 1e-9:
            world.vars["gw_aerosol_wind"] -= step
            months += 1
        self.assertEqual(months, 12 * int(years))
        self.assertIn(f"#v {years}#! years", _loc("gw_aerosol_wind_down_tt"))

    def test_preferences_follow_the_capitals_record(self):
        for heat, winter, monsoon, pref in ((30.4, 14, False, 1.0), (27.6, 4, False, 1.5), (25.4, 5, False, 2.0),
                                            (25.7, -7, False, 2.5), (33.9, 14, True, 1.5)):
            world = World(3.0, given={"te_climate_heat_index": heat, "te_climate_winter_mean": winter,
                                      "gw_country_in_monsoon_region": monsoon})
            self.assertEqual(world.number("gw_aerosol_pref_value"), pref, heat)


class ObjectionTest(unittest.TestCase):
    def test_the_gap_reads_the_felt_climate_without_the_dust(self):
        world = World(3.0, {"gw_g_aerosol_mask": 2.5}, {"gw_aerosol_pref": 2.5}, dust=1.0)
        self.assertAlmostEqual(world.number("gw_aerosol_cold_gap"), 1.0)     # 1.5 of haze: felt 1.5

    def test_a_country_objects_only_to_what_the_haze_did(self):
        """A 1 °C world is too cold for a country that prefers 2.5 °C, haze or no haze."""
        thin = World(1.0, {"gw_g_aerosol_mask": 0.1}, {"gw_aerosol_pref": 2.5})
        self.assertAlmostEqual(thin.number("gw_aerosol_cold_gap"), 1.6)
        self.assertAlmostEqual(thin.number("gw_aerosol_haze_gap"), 0.1)
        deep = World(3.0, {"gw_g_aerosol_mask": 1.5}, {"gw_aerosol_pref": 2.5})
        self.assertAlmostEqual(deep.number("gw_aerosol_haze_gap"), 1.0)
        objects = _text(TRIGGERS).split("\ngw_aerosol_objects_to_haze = {", 1)[1].split("\n}", 1)[0]
        self.assertIn("gw_aerosol_haze_gap >= gw_aerosol_objection_min_gap", objects)
        self.assertIn("value = gw_aerosol_haze_gap", _text(GOAL).split("gw_aerosol_objection_loss = {", 1)[1])

    def test_the_figures_in_the_hover(self):
        values = load(GOAL)
        self.assertIn(f"#v {values['gw_aerosol_objection_min_gap']} °C#!", _loc("gw_aerosol_state_tt"))
        self.assertIn(f"#R {-int(values['gw_aerosol_objection_per_degree'])}#!", _loc("gw_aerosol_state_tt"))
        self.assertIn("The goods it flies on cost about", _loc("gw_aerosol_state_tt"))

    def test_one_charge_a_year_never_at_a_click(self):
        text = _text(EFFECTS)
        self.assertEqual(text.count("value = gw_aerosol_objection_loss"), 1)
        year = text[text.index("gw_aerosol_objections_year_effect = {"):]
        year = year[: year.index("\n}")]
        self.assertIn("NOT = { THIS = scope:gw_aerosol_deployer }", year)
        self.assertIn("remove_variable = gw_aerosol_flown", year)


class WiringTest(unittest.TestCase):
    def test_the_switch_is_one_trigger(self):
        self.assertIn(load(TRIGGERS)[SWITCH], ({"always": "no"}, {"always": "yes"}))

    def test_off_the_target_and_the_objections_are_the_old_ones(self):
        world = World(3.0, {**_fleets((0,) * 6), "gw_g_aerosol_capacity": 1.0}, switch=False)
        self.assertEqual(world.number("gw_aerosol_target_value"), 1.0)
        text = _text(EFFECTS)
        update = text[text.index("gw_aerosol_update_mask_effect = {"):]
        update = update[: update.index("\n}")]
        self.assertRegex(update, r"gw_aerosol_deployers > 0\s*te_geoengineering_politics_on = no")

    def test_the_effort_calls_are_the_goals(self):
        calls = re.findall(r"gw_aerosol_store_effort_effect = \{ N = (\d) ABOVE = ([\d.]+) AT = ([\d.]+) \}",
                           _text(EFFECTS))
        self.assertEqual([(int(n), float(a), float(b)) for n, a, b in calls],
                         [(i, g + 0.006, g - 0.006) for i, g in enumerate(GOALS, 1)])
        for i, goal in enumerate(GOALS, 1):
            self.assertIn(f"{goal}", _loc(f"gw_aerosol_goal_{i}"))
            self.assertIn(f"#v {goal} °C#!", _loc(f"gw_aerosol_goal_{i}_tt"))

    def test_the_step_order(self):
        text = _text(EFFECTS)
        update = text[text.index("gw_aerosol_update_mask_effect = {"):]
        self.assertLess(update.index("name = gw_g_aerosol_target value"), update.index("gw_aerosol_goal_step_effect"))
        step = text[text.index("gw_aerosol_goal_step_effect = {\n"):]
        step = step[: step.index("\n}")]
        order = [step.index(x) for x in ("gw_g_aerosol_settled", "N = 6", "gw_aerosol_objections_year_effect",
                                         "gw_aerosol_deployer_month_effect")]
        self.assertEqual(order, sorted(order))


class TreatyTest(unittest.TestCase):
    """end_aerosol_injection and consent_aerosol_injection (te_aerosol_injection.txt) are read live."""

    @classmethod
    def setUpClass(cls):
        def text(path):
            return " ".join(strip_comments((ROOT / path).read_text(encoding="utf-8-sig")).split())
        cls.triggers = text("common/scripted_triggers/global_warming_triggers.txt")
        cls.effects = text("common/scripted_effects/global_warming_effects.txt")
        cls.articles = text("common/treaty_articles/te_aerosol_injection.txt")

    def test_a_ban_bars_adopting_and_choosing_a_goal(self):
        for name in ("gw_possible_aerosol_injection", "gw_possible_aerosol_goal"):
            body = self.triggers.split(f" {name} = {{", 1)[1].split(" } gw_", 1)[0]
            self.assertIn("text = gw_cond_aerosol_no_ban gw_aerosol_bound_to_end = no", body, name)

    def test_a_ban_winds_down_once_and_the_ai_cannot_call_it_off(self):
        month = self.effects.split("gw_aerosol_deployer_month_effect = { if", 1)[1]
        self.assertIn("is_ai = yes gw_aerosol_winding = yes gw_aerosol_bound_to_end = no", month)
        self.assertIn("NOT = { has_variable = gw_aerosol_wind_bound } gw_aerosol_bound_to_end = yes", month)
        step = month.index("name = gw_aerosol_wind_step value = gw_aerosol_ban_step_value")
        self.assertLess(step, month.index("name = gw_aerosol_wind value = gw_aerosol_own_effort"))

    def test_consent_stops_the_january_loss_and_the_demand(self):
        self.assertIn("NOT = { gw_aerosol_consents_to = { FLIER = scope:gw_aerosol_deployer } }", self.effects)
        self.assertIn("NOT = { scope:other_country = { gw_aerosol_consents_to = { FLIER = ROOT } } }", self.articles)

    def test_the_events_wait_for_the_switch_and_a_paid_bill_ends_the_objection(self):
        events = " ".join(strip_comments((ROOT / "events/te_geoengineering_events.txt")
                                         .read_text(encoding="utf-8-sig")).split())
        flies = self.triggers.split(" gw_haze_flier_flies = {", 1)[1]
        self.assertTrue(flies.strip().startswith("te_geoengineering_politics_on = yes"))
        self.assertEqual(events.count("trigger = { gw_haze_flier_flies = yes"), 2)
        self.assertEqual(events.count("trigger = { te_geoengineering_politics_on = yes"), 1)
        self.assertIn("scope:gw_haze_claimant = { add_treasury = scope:gw_haze_bill gw_haze_accept_effect = yes", events)
        objects = self.triggers.split(" gw_aerosol_objects_to_haze = {", 1)[1]
        self.assertIn("NOT = { has_variable = gw_haze_accepted }", objects[:600])

    def test_a_ban_binds_the_signers_subjects(self):
        self.assertIn("OR = { gw_aerosol_signed_ban = yes any_overlord_or_above = { gw_aerosol_signed_ban = yes } }", self.triggers)
        self.assertIn("gw_aerosol_signed_ban = no } if = { limit = { gw_aerosol_own_effort > 0 } "
                      "post_notification = gw_aerosol_bound_by_overlord_notice } "
                      "else = { post_notification = gw_aerosol_ended_by_overlord_notice }", self.effects)
        # Only the signer's own treaty keeps the article open to renegotiation.
        self.assertIn("OR = { gw_policy_aerosol_injection_active = yes gw_aerosol_signed_ban = yes }", self.articles)

    def test_the_events_test_again_when_due(self):
        """A country may have accepted the haze, consented or begun to fly its own while the event waited."""
        events = " ".join(strip_comments(_text("events/te_geoengineering_events.txt")).split())
        self.assertIn("gw_haze_flier_flies = yes gw_haze_rains_may_fail = yes }", events)
        self.assertIn("gw_aerosol_objects_to_haze = yes NOT = { gw_aerosol_consents_to = { FLIER = scope:gw_haze_flier } } }",
                      events)
        self.assertIn("gw_haze_rains_may_fail = yes", self.effects)
        rains = self.triggers.split(" gw_haze_rains_may_fail = {", 1)[1].split(" } gw_", 1)[0]
        for line in ("has_variable = gw_haze_accepted", "gw_policy_aerosol_injection_active = yes",
                     "FLIER = scope:gw_haze_flier"):
            self.assertIn(line, rains)

    def test_a_flier_gets_one_bill_and_hears_of_a_protest(self):
        bill = self.effects.split(" gw_haze_send_bill_effect = {", 1)[1]
        self.assertTrue(bill.strip().startswith("if = { limit = { gw_haze_flier_can_be_billed = yes }"))
        self.assertEqual(_text("events/te_geoengineering_events.txt").count("post_notification = gw_haze_protest_notice"), 2)

    def test_both_articles_hide_behind_the_switch(self):
        shown = "visible = { te_geoengineering_politics_on = yes has_game_rule = global_warming_enabled }"
        self.assertEqual(self.articles.count(shown), 2)


if __name__ == "__main__":
    unittest.main()
