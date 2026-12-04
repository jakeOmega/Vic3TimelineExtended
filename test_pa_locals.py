"""Organizations' local branches (holding requests steps 4 and 5, docs/superpowers/specs/2026-12-04-pa-holding-requests-
design.md § 4.6; common/scripted_effects/te_pa_lc_effects.txt).

The script is run, not read: the small interpreter of test_private_actors_holding_records.py executes the mod's own
scripted effects, triggers and script values on a model organization (a political movement of the labor type), its
country, a foreign country and four states. A few script values that read the engine (the laws behind the open body's
ceiling, the world's prices, the movement's support) are pinned to figures the tests name, so each assertion is worked
by hand from them; the generated dispatchers for the locals' keys (te_pa_gen_lc_do, te_pa_gen_lc_each) are run, every
other generated effect is logged.

Pinned:

- the walk (WalkTest): an organization with no local writes its count and its upkeep's sum, 0, and nothing else, so its
  quarter is the quarter before locals (the step 3 review's last trap, the equivalence for locals); each local steps once
  on its own figures, saved on its state, none left on the organization; a local whose state is now another country's,
  or that another country's organization holds, is not stepped or counted; a local worn or unpaid to 0 ends alone, the
  others standing; closed at Underground, its ceiling is 0 and it wears down;
- the count and the money (CountAndMoneyTest): the cap, 1 + support / 5% at most 6; the span on price and upkeep (half
  the open body's, x (1 + 0.5 (n - 1))); the reserve holds the locals' upkeep; buying walks each local and writes its
  trend.

Run: .venv/bin/python -m pytest test_pa_locals.py -q
"""

import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from test_batch_investment import parse_block, substitute, tokenize  # noqa: E402
import test_private_actors_holding_records as hr  # noqa: E402
from test_private_actors_holding_records import Obj, Run  # noqa: E402

ROOT = Path(os.environ.get("TE_HH_ROOT", HERE))
MV = "movement_labor"
# Generated effects the tests run (every other te_pa_gen_ effect is logged).
GEN_RUN = ("te_pa_gen_lc_do", "te_pa_gen_lc_each")
# The script values pinned: the open body's ceiling's raw sum of its laws' terms, the open body's point price and
# quarter's upkeep in pounds, the movement's support.
PINS = {"te_pa_ct_org_raw": 70.0, "te_pa_org_price_value": 100.0, "te_pa_org_upkeep_value": 20.0,
        "te_pa_ma_support_value": 0.2}


def st(name):
    """A local's state variable of the Union's key."""
    return f"te_pa_st_lc_{MV}_{name}"


class LRun(Run):
    """The holding records' interpreter with pins, the movement's type, and the locals' generated dispatchers run."""

    def __init__(self, world, pins=None):
        super().__init__(world, *hr.script())
        self.pins = dict(PINS, **(pins or {}))

    def value(self, raw, scope):
        if isinstance(raw, str) and raw in self.pins:
            pin = self.pins[raw]
            return float(pin(scope)) if callable(pin) else float(pin)
        return super().value(raw, scope)

    def one(self, key, op, val, scope):
        if key == "is_political_movement_type":
            return getattr(scope, "mvtype", None) == val
        return super().one(key, op, val, scope)

    def do(self, key, op, val, scope):
        if key in GEN_RUN:
            params = {k: v for k, _o, v in val} if isinstance(val, list) else {}
            self.calls[key] += 1
            self.effect(substitute(self.effects[key], params), scope)
            return
        super().do(key, op, val, scope)


class World:
    """An organization (the Union of a country HOM), HOM's states A, B, C, a foreign country FOR and its state D."""

    def __init__(self):
        self.glob = Obj("world", "world")
        self.home = Obj("country", "HOM")
        self.abroad = Obj("country", "FOR")
        self.states = {n: Obj("state", n, owner=self.home) for n in ("A", "B", "C")}
        self.states["D"] = Obj("state", "D", owner=self.abroad)
        self.mv = Obj("movement", "UNION", owner=self.home)
        self.mv.mvtype = MV
        self.mv.vars.update({"te_pa_init": 1.0, "te_pa_stage": 1.0, "te_pa_funds": 10000.0,
                             "te_pa_org": 40.0})
        self.firm = self.mv            # the interpreter's stubs read the actor's figures
        self.containers = []
        self.month = 2400

    def local(self, state, strength, by=None, **fields):
        """A local of the Union's key in state (a name), of strength, held by by (default HOM), on by's index."""
        s = self.states[state]
        by = by or self.home
        s.vars.update({st("str"): float(strength), st("by"): by})
        for k, v in fields.items():
            s.vars[st(k)] = float(v)
        by.lists.setdefault("te_pa_lc_states", []).append(s)
        return s


def runner(world, pins=None):
    run = LRun(world, pins)
    run.saved["te_pa_home"] = world.home
    return run


def org_vars(world):
    return {k: v for k, v in world.mv.vars.items() if k.startswith(("te_pa_lc", "te_pa_ct_lc"))}


class WalkTest(unittest.TestCase):

    def test_no_local_the_quarter_writes_its_count_and_nothing_else(self):
        w = World()
        before = {o.name: dict(o.vars) for o in (w.home, *w.states.values())}
        mv_before = dict(w.mv.vars)
        run = runner(w)
        run.run("te_pa_lc_quarter = yes", w.mv)
        self.assertEqual(org_vars(w), {"te_pa_lc_n": 0.0, "te_pa_lc_cap": 5.0, "te_pa_lc_upk_sum": 0.0})
        self.assertEqual({k: v for k, v in w.mv.vars.items()
                          if k not in ("te_pa_lc_n", "te_pa_lc_cap", "te_pa_lc_upk_sum")},
                         mv_before)
        self.assertEqual({o.name: dict(o.vars) for o in (w.home, *w.states.values())}, before)
        self.assertEqual(run.calls["te_pa_strength_step"], 0)

    def test_each_local_steps_once_on_its_own_figures(self):
        w = World()
        a = w.local("A", 30)
        b = w.local("B", 50, rv=12)
        steps = []
        run = runner(w)
        run.on_call = lambda name, params, scope: steps.append((params.get("H"), scope.vars.get("te_pa_lc"))) \
            if name == "te_pa_strength_step" else None
        run.run("te_pa_lc_quarter = yes", w.mv)
        self.assertEqual(steps, [("lc", 30.0), ("lc", 50.0)])
        self.assertEqual(w.mv.vars["te_pa_lc_n"], 2.0)
        # each paid its upkeep: half the open body's 20, x the span at two (1.5) = 15
        for s in (a, b):
            self.assertEqual(s.vars[st("upk")], 15.0)
            self.assertEqual(s.vars[st("price")], 75.0)
            self.assertEqual(s.vars[st("st")], 0.0)
        self.assertEqual(w.mv.vars["te_pa_funds"], 10000.0 - 30.0)
        self.assertEqual(w.mv.vars["te_pa_lc_upk_sum"], 30.0)
        # the ceiling is the open body's before pressure (70), less this local's own pressure
        self.assertEqual(a.vars[st("ceil")], 70.0)
        self.assertEqual(b.vars[st("ceil")], 58.0)
        self.assertEqual((b.vars[st("ct_body")], b.vars[st("ct_rivals")]), (70.0, -12.0))
        self.assertEqual(a.vars[st("q0")], 30.0)
        # nothing of a local is left on the organization outside the walk
        self.assertEqual(org_vars(w), {"te_pa_lc_n": 2.0, "te_pa_lc_cap": 5.0, "te_pa_lc_upk_sum": 30.0})
        self.assertFalse(w.home.lists.get("te_pa_lc_wk"))

    def test_a_local_not_ours_is_neither_stepped_nor_counted(self):
        w = World()
        w.local("A", 30)
        taken = w.local("B", 50)
        taken.owner = w.abroad                    # the state is now another country's: the state pulse's to end
        other = w.local("C", 40, by=w.abroad)     # another country's organization's local, on our index by a fault
        run = runner(w)
        run.run("te_pa_lc_quarter = yes", w.mv)
        self.assertEqual(w.mv.vars["te_pa_lc_n"], 1.0)
        self.assertEqual(run.calls["te_pa_strength_step"], 1)
        self.assertNotIn(st("upk"), taken.vars)
        self.assertNotIn(st("upk"), other.vars)

    def test_a_local_unpaid_to_zero_ends_alone(self):
        w = World()
        w.mv.vars["te_pa_funds"] = 0.0
        weak = w.local("A", 1)
        strong = w.local("B", 60)
        run = runner(w)
        run.run("te_pa_lc_quarter = yes", w.mv)
        self.assertEqual([k for k in weak.vars if k.startswith("te_pa_st_lc_")], [])
        self.assertEqual(w.home.lists["te_pa_lc_states"], [strong])
        self.assertGreater(strong.vars[st("str")], 0)
        self.assertEqual(strong.vars[st("st")], 1.0)          # unpaid, and worn by the unpaid rate
        self.assertEqual(strong.vars[st("by")], w.home)

    def test_closed_at_underground_its_ceiling_is_zero_and_it_wears_down(self):
        w = World()
        w.mv.vars["te_pa_stage"] = 3.0
        s = w.local("A", 40)
        run = runner(w)
        run.run("te_pa_lc_quarter = yes", w.mv)
        self.assertEqual(s.vars[st("ceil")], 0.0)
        self.assertLess(s.vars[st("str")], 40.0)
        self.assertEqual(s.vars[st("st")], 2.0)


class CountAndMoneyTest(unittest.TestCase):

    def test_the_cap_is_one_and_a_local_each_five_percent_at_most_six(self):
        for support, cap in ((0.0, 1), (0.049, 1), (0.05, 2), (0.15, 4), (0.2, 5), (0.25, 6), (0.6, 6)):
            with self.subTest(support=support):
                w = World()
                self.assertEqual(runner(w, {"te_pa_ma_support_value": support}).value("te_pa_lc_cap_value", w.mv),
                                 cap)

    def test_the_span_makes_each_of_n_cost_more(self):
        for n, span in ((1, 1.0), (2, 1.5), (4, 2.5), (6, 3.5)):
            with self.subTest(n=n):
                w = World()
                w.mv.vars["te_pa_lc_n"] = float(n)
                run = runner(w)
                self.assertEqual(run.value("te_pa_lc_price_value", w.mv), 100.0 * 0.5 * span)
                self.assertEqual(run.value("te_pa_lc_upkeep_value", w.mv), 20.0 * 0.5 * span)

    def test_the_reserve_holds_the_locals_upkeep(self):
        w = World()
        w.mv.vars.update({"te_pa_org_upk": 20.0, "te_pa_lc_upk_sum": 30.0})
        self.assertEqual(runner(w).value("te_pa_org_upk_sum", w.mv), 50.0)

    def test_buying_walks_each_local_and_writes_its_trend(self):
        w = World()
        a = w.local("A", 30)
        b = w.local("B", 69.5)
        run = runner(w)
        run.run("te_pa_lc_quarter = yes", w.mv)
        w.mv.vars.update({"te_pa_st_budget": 1000.0, "te_pa_st_reserve": 0.0})
        run.run("te_pa_lc_buy = { N = 2 }", w.mv)
        self.assertEqual(a.vars[st("str")], 32.0)            # two points, each 75 at the span of two
        self.assertEqual(b.vars[st("str")], 70.0)            # to its ceiling, half a point
        self.assertEqual(w.mv.vars["te_pa_st_budget"], 1000.0 - 150.0 - 37.5)
        self.assertGreater(a.vars[st("dy")], 0.0)            # the strength module's trend, from its step's start
        self.assertNotIn(st("q0"), a.vars)
        self.assertNotIn("te_pa_lc_buy_n", w.mv.vars)
        self.assertEqual(org_vars(w), {"te_pa_lc_n": 2.0, "te_pa_lc_cap": 5.0, "te_pa_lc_upk_sum": 30.0})


if __name__ == "__main__":
    unittest.main()
