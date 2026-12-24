"""The private purchase's cap, learned from the treasury's bill (2026-12-16).

The private purchase was capped at the queued private levels times the
per-project cap (country_max_weekly_construction_progress_add). That cap is on
progress, which construction efficiency multiplies, so a full queue takes fewer
points than it. In the owner's 1994 save the 1,000 private levels took 117,000
points against 204,000 sized; the other 87,000 went to the government queue
and the treasury paid £511M a week for a purchase of 1,000 points.

The weekly pulse now reads the bill (te_construction_market_calibrate_private_cap)
and caps the private purchase at what a level was seen to take. This runs the
script values' own text through test_construction_market_budget_step's
evaluator, with the save's figures, and a weekly loop against a model of the
engine's two queues: the private queue takes at most its levels times the
points a level really takes, and the government queue takes the rest, at the
treasury's cost.

Until 2026-12-24 any week the government queue used more than it bought taught
the figure, whether or not the private queue was full. In a game from 1946 that
capped American investors at a tenth of what they could use for five years. It
now also takes a private queue that left clearly unused what was bought for it,
and a figure that is too low comes back in months.

Run: python3 -m unittest test_construction_market_private_cap -v
"""
import re
import unittest
from pathlib import Path

from test_construction_market_budget_step import Env

ROOT = Path(__file__).resolve().parent
UPDATE = ROOT / "common/scripted_effects/te_construction_market_update_effects.txt"
PULSE = ROOT / "common/scripted_effects/te_construction_market_pulse_effects.txt"
TARGET = ROOT / "common/script_values/te_construction_market_target_values.txt"

CAP = 204.16096          # the save's per-project cap (progress a week)
LEVELS = 1000


def env(variables, bill_total, bill_pool, delivered, levels=LEVELS, pool_target=1e12, price=4471.0, cap=CAP):
    names = {
        "total_expenses": 1e9 + bill_total, "fixed_expenses": 1e9,
        "income": 2e9 + bill_pool, "fixed_income": 2e9,
        "modifier:country_construction_add": delivered,
        "modifier:country_max_weekly_construction_progress_add": cap,
        "construction_queue_num_queued_private_levels": levels,
        "te_construction_market_private_spending_target": pool_target,
        "investment_pool_gross_income": 1e8,
    }
    variables = dict(variables)
    variables.setdefault("te_construction_market_price_stabilizer", price)
    return Env(names, variables, {}, {})


def bill(gov_used, private_used, delivered=None, price=5860.0):
    """env()'s three bill figures for a week's use."""
    return (gov_used + private_used) * price, private_used * price, delivered or gov_used + private_used


def calibrate(variables, e, cap=CAP):
    """te_construction_market_calibrate_private_cap, step for step. True if it learned."""
    k = {n: e.constants["TE_CONSTRUCTION_MARKET_PRIVATE_CAP_" + n]
         for n in ("FULL_SHARE", "BIG_SHARE", "FULL_WEEKS", "HOLD_SHARE")}
    share = e.value("te_construction_market_private_full_share")
    if share >= k["FULL_SHARE"]:
        variables["te_cm_private_full_weeks"] = (variables.get("te_cm_private_full_weeks", 0) + 1
                                                 + (share >= k["BIG_SHARE"]))
    else:
        variables.pop("te_cm_private_full_weeks", None)
    if variables.get("te_cm_private_full_weeks", 0) >= k["FULL_WEEKS"]:
        variables["te_cm_private_level_points"] = e.value("te_construction_market_private_level_points_measured")
        variables["te_cm_private_clean_weeks"] = 0
        del variables["te_cm_private_full_weeks"]
        return True
    if "te_cm_private_level_points" in variables and share >= k["HOLD_SHARE"]:
        variables["te_cm_private_level_points"] = e.value("te_construction_market_private_level_points_held")
        variables["te_cm_private_clean_weeks"] = variables.get("te_cm_private_clean_weeks", 0) * 0.5
    elif "te_cm_private_level_points" in variables:
        if "te_cm_private_clean_weeks" in variables:
            variables["te_cm_private_clean_weeks"] += 1
        e.variables.update(variables)
        e.memo.clear()
        variables["te_cm_private_level_points"] *= e.value("te_construction_market_private_cap_raise")
        if cap - variables["te_cm_private_level_points"] <= 0:
            del variables["te_cm_private_level_points"]
            variables.pop("te_cm_private_clean_weeks", None)
    return False


def store(variables, public, private, levels):
    """The weekly pulse's stores after the sizing."""
    variables["te_cm_cal_public"] = float(public)
    variables["te_cm_cal_private"] = float(private)
    variables["te_cm_cal_private_levels"] = float(levels)


def sized(public, private, levels, **more):
    """A weekly sizing behind us."""
    variables = dict(more)
    store(variables, public, private, levels)
    return variables


def engine_week(public, private_sized, true_points_per_level, gov_room=1e12, levels=LEVELS):
    """The engine's queues: private takes what it can, the government the rest (to its room)."""
    delivered = public + private_sized
    private_used = min(private_sized + 0.0, levels * true_points_per_level, delivered)
    gov_used = min(delivered - private_used, gov_room)
    return delivered, gov_used, private_used


class TheScriptShape(unittest.TestCase):
    def test_the_private_purchase_is_capped_by_the_learned_cap(self):
        text = TARGET.read_text(encoding="utf-8-sig")
        body = text[text.index("te_construction_market_private_use_target = {"):]
        body = body[:body.index("\n}\n")]
        self.assertIn("max = te_construction_market_private_queue_cap", body)
        self.assertNotIn("multiply = modifier:country_max_weekly_construction_progress_add", body)

    def test_the_pulse_calibrates_before_the_sizing_and_stores_after_it(self):
        text = PULSE.read_text(encoding="utf-8-sig")
        cal = text.index("te_construction_market_calibrate_private_cap = yes")
        size = text.index("te_construction_market_country_update_data = yes")
        store = text.index("name = te_cm_cal_public")
        self.assertLess(cal, size)
        self.assertLess(size, store)
        self.assertIn("name = te_cm_cal_private_levels", text)
        self.assertLess(size, text.index("name = te_cm_cal_private value = te_construction_market_private_use_target"))

    def test_the_mirror_follows_the_effect(self):
        text = UPDATE.read_text(encoding="utf-8-sig")
        body = text[text.index("te_construction_market_calibrate_private_cap = {"):]
        body = body[:body.index("\n}\n")]
        k = "TE_CONSTRUCTION_MARKET_PRIVATE_CAP_"
        share = "te_construction_market_private_full_share >= " + k
        order = [share + "FULL_SHARE", "te_cm_private_full_weeks add = 1", share + "BIG_SHARE",
                 "var:te_cm_private_full_weeks >= " + k + "FULL_WEEKS",
                 "te_construction_market_private_level_points_measured", share + "HOLD_SHARE",
                 "te_construction_market_private_level_points_held",
                 "name = te_cm_private_clean_weeks add = 1",
                 "multiply = te_construction_market_private_cap_raise",
                 "te_construction_market_private_level_points_gap <= 0"]
        self.assertEqual(sorted(order, key=body.index), order)
        self.assertIn("name = te_cm_private_clean_weeks multiply = 0.5", body)
        for name in order:
            self.assertIn(name, body)


    def test_the_trace_reads_only_what_exists_and_runs_at_most_once_a_year(self):
        text = UPDATE.read_text(encoding="utf-8-sig")
        body = text[text.index("te_construction_market_calibrate_private_cap = {"):]
        body = body[:body.index("\n}\n")]
        self.assertIn("name = te_cm_cal_traced value = yes days = 365", body)
        self.assertIn("NOT = { has_variable = te_cm_cal_traced }", body)
        line = next(x for x in body.splitlines() if "debug_log" in x)
        values = TARGET.read_text(encoding="utf-8-sig")
        for name in re.findall(r"ScriptValue\('(\w+)'\)", line):
            self.assertIn(f"\n{name} = {{", values)
        # The figure's own variable may be gone by then: its script value stands in.
        self.assertNotIn("te_cm_private_level_points", line)
        trace = body[body.index("has_variable = te_cm_cal_trace\n"):]
        for name in ("te_cm_cal_private", "te_cm_cal_public"):
            self.assertIn(f"has_variable = {name}\n", trace)


class TheOwnersSave(unittest.TestCase):
    """1994.5.22: bill £1,195.68M, pool repaid £684.51M, about 205,000 points delivered."""

    def setUp(self):
        self.vars = sized(1000.0, 204160.96, 1000.0)
        self.e = env(self.vars, 1195.68e6, 684.51e6, 205000.0)

    def test_the_government_bill_is_the_budget_line(self):
        self.assertAlmostEqual(self.e.value("te_construction_market_bill_government") / 1e6, 511.17, places=2)

    def test_the_government_queue_used_about_eighty_seven_thousand_points(self):
        self.assertAlmostEqual(self.e.value("te_construction_market_government_points_used"), 87645, delta=50)
        self.assertGreater(self.e.value("te_construction_market_private_spill"), 80000)

    def test_a_level_is_seen_to_take_about_a_hundred_and_sixteen_points(self):
        self.assertFalse(calibrate(self.vars, self.e))
        self.assertTrue(calibrate(self.vars, self.e))       # over a quarter unused: two weeks are enough
        self.assertAlmostEqual(self.vars["te_cm_private_level_points"], 116.2, delta=0.5)
        e = env(self.vars, 0, 0, 0)
        self.assertAlmostEqual(e.value("te_construction_market_private_queue_cap"), 116200, delta=500)
        self.assertAlmostEqual(e.value("te_construction_market_private_use_target"), 116200, delta=500)


def run_weeks(true_k, variables=None, weeks=40, public=1000.0, pool_points=204000.0, levels=LEVELS,
              cap=CAP, excess=0.0):
    """Week by week: public, pool_points and levels may be functions of the week.
    excess: points delivered past the purchases, which the government queue takes."""
    variables = {} if variables is None else variables
    at = lambda x, w: x(w) if callable(x) else x
    splits, gov, figures, private_used = [], [], [], []
    for w in range(weeks):
        n, buy = at(levels, w), at(public, w)
        if splits:
            calibrate(variables, env(variables, *bill(*splits[-1]), levels=n, cap=cap), cap)
        e = env(variables, 0, 0, 0, levels=n, pool_target=at(pool_points, w) * 4471.0, cap=cap)
        private = e.value("te_construction_market_private_use_target")
        store(variables, buy, private, min(n, 1000))
        used = min(private, n * true_k)
        splits.append((buy + private + excess - used, used, buy + private + excess))
        gov.append(splits[-1][0] - buy)
        private_used.append(used)
        figures.append(variables.get("te_cm_private_level_points"))
    return variables, gov, figures, private_used


class WeeklyLoop(unittest.TestCase):
    def test_a_full_private_queue_stops_costing_the_treasury(self):
        full = 117.4 * LEVELS
        variables, gov, _, used = run_weeks(117.4, weeks=80)
        self.assertGreater(gov[0], 80000)                       # the save's week, before the fix learns
        late = gov[10:]
        self.assertLess(sum(late) / len(late), full * 0.02)
        self.assertLess(max(late), full * 0.05)
        self.assertGreater(min(used[10:]), full * 0.97)
        self.assertAlmostEqual(variables.get("te_cm_private_level_points", CAP), 117.4, delta=5)

    def test_a_queue_that_is_not_full_learns_nothing(self):
        variables, gov, _, _ = run_weeks(CAP, pool_points=50000.0)
        self.assertNotIn("te_cm_private_level_points", variables)
        self.assertTrue(all(abs(g) < 1 for g in gov))

    def test_the_cap_climbs_back_within_months_when_levels_take_more(self):
        variables, _, _, _ = run_weeks(117.4)
        variables, _, _, _ = run_weeks(CAP, variables, weeks=22)
        self.assertNotIn("te_cm_private_level_points", variables)
        self.assertNotIn("te_cm_private_clean_weeks", variables)

    def test_spill_into_a_government_queue_with_no_room_never_starves_the_private_queue(self):
        # Points nobody used are delivered but not billed, so the split reads the private queue's share high:
        # what it learns can be too loose (no cost: unused points are not billed), never too tight.
        variables = sized(1000.0, 204000.0, 1000.0)
        delivered, gov_used, private_used = engine_week(1000.0, 204000.0, 117.4, gov_room=1000.0)
        calibrate(variables, env(variables, *bill(gov_used, private_used, delivered)))
        self.assertGreaterEqual(variables.get("te_cm_private_level_points", CAP), 117.4)


class AQueueThatIsNotFull(unittest.TestCase):
    """The late-start project's sixteenth game, 1946 to 1952."""
    US_CAP = 50.0

    def test_the_united_states_in_january_1947_learns_nothing(self):
        variables = sized(217.0, 171.0, 32, te_cm_private_level_points=5.36, te_cm_private_clean_weeks=3)
        e = env(variables, *bill(303.0, 170.0), levels=32, cap=self.US_CAP)
        self.assertGreater(e.value("te_construction_market_private_spill"), 70)     # what taught it before
        self.assertFalse(calibrate(variables, e, self.US_CAP))
        self.assertGreater(variables["te_cm_private_level_points"], 5.36)

    def test_a_delivery_larger_than_the_purchases_never_teaches_a_figure(self):
        variables, _, figures, _ = run_weeks(34.0, weeks=60, public=217.0, pool_points=171.0, levels=32,
                                             cap=self.US_CAP, excess=85.0)
        self.assertEqual(set(figures), {None})

    def test_an_old_saves_wrong_figure_is_gone_within_half_a_year(self):
        # No te_cm_private_clean_weeks: learned before the count existed.
        for figure in (5.36, 5.0):
            _, _, figures, _ = run_weeks(self.US_CAP, {"te_cm_private_level_points": figure}, weeks=30,
                                         public=217.0, pool_points=171.0, levels=32, cap=self.US_CAP, excess=85.0)
            self.assertIsNone(figures[26])

    def test_an_old_saves_right_figure_costs_a_short_spill(self):
        full = 117.4 * LEVELS
        _, gov, _, _ = run_weeks(117.4, {"te_cm_private_level_points": 116.2}, weeks=40)
        self.assertLess(max(gov), full * 0.35)
        self.assertLess(max(gov[8:]), full * 0.05)

    def test_france_one_private_level_and_no_government_purchase(self):
        # At the floor, a tenth of a cap of 40, with two grid stations taking whatever lands on them.
        _, _, figures, used = run_weeks(28.0, {"te_cm_private_level_points": 4.0}, weeks=60, public=0.0,
                                        pool_points=5000.0, levels=1, cap=40.0, excess=3.0)
        self.assertGreater(used[25], 27)
        self.assertGreater(min(f if f is not None else 40.0 for f in figures[25:]), 27)

    def test_a_level_finished_in_the_week_does_not_teach_the_floor(self):
        # One level queued at the sizing, done within the week: nothing left to learn from.
        variables = sized(0.0, 40.0, 1)
        self.assertFalse(calibrate(variables, env(variables, *bill(37.0, 3.0), levels=0, cap=40.0), 40.0))
        # Four of five done: the points are the remaining level's.
        variables = sized(0.0, 200.0, 5)
        e = env(variables, *bill(165.0, 35.0), levels=1, cap=40.0)
        self.assertAlmostEqual(e.value("te_construction_market_private_level_points_measured"), 34.65, places=2)


# The late-start project's TE_CM_PRIVATE_CAP lines, the United States: bought_private, before, used_private,
# bought_public, before, used_public, levels_sized, levels_now, level_points; the per-project cap by run.
US_LINES = {
    "1947": (49.99, """1054.0 1055.1 980.6 1097.9 959.1 1171.2 124 120 8.09
                       970.8 1054.0 782.7 1153.8 1097.9 1292.4 120 113 8.17
                       923.3 970.8 992.3 1236.5 1153.8 1116.2 113 112 8.25
                       924.3 923.3 963.8 1288.0 1236.5 1194.6 112 112 8.33
                       933.6 924.3 921.8 916.5 1288.0 928.3 112 106 8.41
                       892.4 933.6 904.5 885.3 916.5 873.1 106 106 8.50"""),
    "1948": (49.99, """1998.8 2201.3 1856.3 1170.4 1081.8 1248.3 173 165 11.13
                       1837.7 1998.8 1781.5 1239.1 1170.4 1231.3 165 156 11.24
                       1754.9 1837.7 1736.5 1258.1 1239.1 1276.6 156 153 11.36
                       1738.3 1754.9 1686.5 1444.4 1258.1 1431.3 153 152 11.47
                       1744.2 1738.3 1728.7 1442.3 1444.4 1457.9 152 155 11.59
                       1796.4 1744.2 1779.9 1277.6 1442.3 1294.1 155 156 11.70"""),
    "1952": (59.99, """6360.1 6380.5 6332.1 262.6 237.1 290.7 311 326 20.15
                       6331.0 6360.1 6304.9 840.0 262.6 866.1 326 332 20.35
                       6322.0 6331.0 6164.3 840.0 840.0 809.1 332 358 20.56
                       6305.9 6322.0 6420.6 960.0 840.0 845.3 358 346 20.76
                       6153.8 6305.9 5960.4 452.7 960.0 467.4 346 364 20.97
                       6186.2 6153.8 6122.9 354.8 452.7 418.1 364 346 21.18"""),
}


class TheAmericanLines(unittest.TestCase):
    def weeks(self, year):
        cap, text = US_LINES[year]
        for line in text.splitlines():
            bp, bp0, up, bg, bg0, ug, n0, n, k = map(float, line.split())
            yield cap, n, up, ug, k, {
                "te_cm_cal_private": bp, "te_cm_cal_public": bg, "te_cm_cal_private_levels": n0}

    def test_the_bill_is_the_same_weeks_as_the_purchase(self):
        # So the calibration compares it with the last sizing alone.
        for year in US_LINES:
            for line in US_LINES[year][1].splitlines():
                bp, bp0, up, bg, bg0, ug = map(float, line.split()[:6])
                if not 0.75 < bg / bg0 < 1.33:
                    self.assertLess(abs(ug - bg) * 2, abs(ug - bg0), line)

    def test_the_queue_was_not_full(self):
        # A full queue can't use more than it is taken to use; this one used more than was bought for it.
        self.assertTrue(any(up > v["te_cm_cal_private"] for _, _, up, _, _, v in self.weeks("1947")))
        self.assertTrue(any(up > v["te_cm_cal_private"] for _, _, up, _, _, v in self.weeks("1952")))

    def test_none_of_the_three_runs_teaches_a_figure(self):
        for year in US_LINES:
            state = {}
            for cap, n, up, ug, _, stored in self.weeks(year):
                state.update(stored)
                self.assertFalse(calibrate(state, env(state, *bill(ug, up), levels=n, cap=cap), cap), year)
                self.assertNotIn("te_cm_private_level_points", state)

    def test_a_figure_already_learned_from_a_swing_climbs_on(self):
        for year in US_LINES:
            state = {}
            for cap, n, up, ug, k, stored in self.weeks(year):
                state.setdefault("te_cm_private_level_points", k)
                state.setdefault("te_cm_private_clean_weeks", 0)
                state.update(stored)
                calibrate(state, env(state, *bill(ug, up), levels=n, cap=cap), cap)
            first = float(US_LINES[year][1].split()[8])
            self.assertGreater(state["te_cm_private_level_points"], first * 0.98, year)

    def test_a_wrong_figure_doubles_within_a_year_under_the_same_swings(self):
        # The 18 weeks' swings (private use over private purchase), in order, again and again, on a queue
        # with room. That is harsher than the game: a third of the weeks were logged because they looked full.
        # The pool wanted 1.3 to 2 times what the figure allowed.
        swings = [up / v["te_cm_cal_private"] for y in US_LINES for _, _, up, _, _, v in self.weeks(y)]
        cap, state, figures = 50.0, {"te_cm_private_level_points": 8.09, "te_cm_private_clean_weeks": 0}, []
        store(state, 1000.0, 120 * 8.09, 120)
        for w in range(52):
            private = 120 * state.get("te_cm_private_level_points", cap)
            store(state, 1000.0, private, 120)
            used = private * swings[w % len(swings)]
            self.assertFalse(calibrate(state, env(state, *bill(1000.0 + private - used, used), levels=120, cap=cap), cap))
            figures.append(state.get("te_cm_private_level_points"))
        self.assertGreater(figures[-1] or cap, 8.09 * 2)


class BritishIndia(unittest.TestCase):
    """The only country with a figure in the late-start project's game of 1946 to 1954 (June 26, 1952)."""

    def test_points_never_delivered_do_not_count_as_left_unused(self):
        # 1,109.8 points bought, 1,063.7 delivered; the next weeks' use followed the purchase.
        variables = sized(9.4, 1100.4, 49)
        e = env(variables, *bill(11.2, 1052.5), levels=53, cap=49.99)
        self.assertGreater(e.value("te_construction_market_private_spill"), 0)
        self.assertGreater(e.value("te_construction_market_private_shortfall"), 45)
        self.assertLess(e.value("te_construction_market_private_full_share"), 0.01)
        for _ in range(6):
            self.assertFalse(calibrate(variables, e, 49.99))
        self.assertNotIn("te_cm_private_level_points", variables)


if __name__ == "__main__":
    unittest.main()
