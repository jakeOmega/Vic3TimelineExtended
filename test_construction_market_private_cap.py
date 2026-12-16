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

Run: python3 -m unittest test_construction_market_private_cap -v
"""
import unittest
from pathlib import Path

from test_construction_market_budget_step import Env

ROOT = Path(__file__).resolve().parent
UPDATE = ROOT / "common/scripted_effects/te_construction_market_update_effects.txt"
PULSE = ROOT / "common/scripted_effects/te_construction_market_pulse_effects.txt"
TARGET = ROOT / "common/script_values/te_construction_market_target_values.txt"

CAP = 204.16096          # the save's per-project cap (progress a week)
LEVELS = 1000


def env(variables, bill_total, bill_pool, delivered, levels=LEVELS, pool_target=1e12, price=4471.0):
    names = {
        "total_expenses": 1e9 + bill_total, "fixed_expenses": 1e9,
        "income": 2e9 + bill_pool, "fixed_income": 2e9,
        "modifier:country_construction_add": delivered,
        "modifier:country_max_weekly_construction_progress_add": CAP,
        "construction_queue_num_queued_private_levels": levels,
        "te_construction_market_private_spending_target": pool_target,
        "investment_pool_gross_income": 1e12,
    }
    variables = dict(variables)
    variables.setdefault("te_construction_market_price_stabilizer", price)
    return Env(names, variables, {}, {})


def calibrate(variables, e):
    """te_construction_market_calibrate_private_cap, step for step."""
    if ("te_cm_cal_public" in variables and variables.get("te_cm_cal_private_levels", 0) >= 1
            and e.value("te_construction_market_bill_total") > 0
            and e.value("te_construction_market_private_spill") > 0):
        variables["te_cm_private_level_points"] = e.value("te_construction_market_private_level_points_measured")
    elif "te_cm_private_level_points" in variables:
        variables["te_cm_private_level_points"] *= e.constants["TE_CONSTRUCTION_MARKET_PRIVATE_CAP_PROBE"]
        if CAP - variables["te_cm_private_level_points"] <= 0:
            del variables["te_cm_private_level_points"]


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

    def test_the_mirror_follows_the_effect(self):
        text = UPDATE.read_text(encoding="utf-8-sig")
        body = text[text.index("te_construction_market_calibrate_private_cap = {"):]
        for name in ("te_construction_market_private_spill > 0", "te_construction_market_bill_total > 0",
                     "te_construction_market_private_level_points_measured",
                     "multiply = TE_CONSTRUCTION_MARKET_PRIVATE_CAP_PROBE",
                     "te_construction_market_private_level_points_gap <= 0"):
            self.assertIn(name, body)


class TheOwnersSave(unittest.TestCase):
    """1994.5.22: bill £1,195.68M, pool repaid £684.51M, about 205,000 points delivered."""

    def setUp(self):
        self.vars = {"te_cm_cal_public": 1000.0, "te_cm_cal_private_levels": 1000.0}
        self.e = env(self.vars, 1195.68e6, 684.51e6, 205000.0)

    def test_the_government_bill_is_the_budget_line(self):
        self.assertAlmostEqual(self.e.value("te_construction_market_bill_government") / 1e6, 511.17, places=2)

    def test_the_government_queue_used_about_eighty_seven_thousand_points(self):
        self.assertAlmostEqual(self.e.value("te_construction_market_government_points_used"), 87645, delta=50)
        self.assertGreater(self.e.value("te_construction_market_private_spill"), 80000)

    def test_a_level_is_seen_to_take_about_a_hundred_and_sixteen_points(self):
        calibrate(self.vars, self.e)
        self.assertAlmostEqual(self.vars["te_cm_private_level_points"], 116.2, delta=0.5)
        e = env(self.vars, 0, 0, 0)
        self.assertAlmostEqual(e.value("te_construction_market_private_queue_cap"), 116200, delta=500)
        self.assertAlmostEqual(e.value("te_construction_market_private_use_target"), 116200, delta=500)


class WeeklyLoop(unittest.TestCase):
    def run_weeks(self, true_k, public=1000.0, weeks=30, price=5860.0, pool_points=204000.0):
        variables, gov = {}, []
        bill = None
        for _ in range(weeks):
            if bill is not None:
                calibrate(variables, env(variables, *bill))
            e = env(variables, 0, 0, 0, pool_target=pool_points * 4471.0)
            private = e.value("te_construction_market_private_use_target")
            variables["te_cm_cal_public"] = public
            variables["te_cm_cal_private_levels"] = float(LEVELS)
            delivered, gov_used, private_used = engine_week(public, private, true_k)
            bill = ((gov_used + private_used) * price, private_used * price, delivered)
            gov.append(gov_used)
        return variables, gov

    def test_a_full_private_queue_stops_costing_the_treasury(self):
        variables, gov = self.run_weeks(true_k=117.4)
        self.assertGreater(gov[0], 80000)                       # the save's week, before the fix learns
        late = gov[10:]
        self.assertLess(sum(late) / len(late), 1000 * 1.05 + 117.4 * LEVELS * 0.01)
        self.assertLess(max(late), 1000 + 117.4 * LEVELS * 0.025)
        self.assertAlmostEqual(variables.get("te_cm_private_level_points", CAP), 117.4, delta=2.5)

    def test_a_queue_that_is_not_full_learns_nothing(self):
        variables, gov = self.run_weeks(true_k=CAP, pool_points=50000.0)
        self.assertNotIn("te_cm_private_level_points", variables)
        self.assertTrue(all(abs(g - 1000) < 1 for g in gov))

    def test_the_cap_climbs_back_when_levels_take_more(self):
        variables, _ = self.run_weeks(true_k=117.4)
        # The queue's levels now take the whole per-project cap (a new efficiency technology, say).
        bill = None
        for _ in range(200):
            if bill is not None:
                calibrate(variables, env(variables, *bill))
            e = env(variables, 0, 0, 0, pool_target=204000.0 * 4471.0)
            private = e.value("te_construction_market_private_use_target")
            delivered, gov_used, private_used = engine_week(1000.0, private, CAP)
            bill = ((gov_used + private_used) * 5860.0, private_used * 5860.0, delivered)
        self.assertNotIn("te_cm_private_level_points", variables)

    def test_spill_into_a_government_queue_with_no_room_never_starves_the_private_queue(self):
        # Points nobody used are delivered but not billed, so the split reads the private queue's share high:
        # what it learns can be too loose (no cost: unused points are not billed), never too tight.
        variables = {"te_cm_cal_public": 1000.0, "te_cm_cal_private_levels": 1000.0}
        delivered, gov_used, private_used = engine_week(1000.0, 204000.0, 117.4, gov_room=1000.0)
        calibrate(variables, env(variables, (gov_used + private_used) * 5860.0, private_used * 5860.0, delivered))
        self.assertGreaterEqual(variables.get("te_cm_private_level_points", CAP), 117.4)


if __name__ == "__main__":
    unittest.main()
