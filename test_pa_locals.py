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
  trend;
- the state modifier (ModifierTest): the state pulse applies one copy at the local's strength over 100 while its
  organization is open, none while it is closed (by its quarter or at once by its stage's change), none while its
  movement is gone; a local whose state is another country's ends, its modifier with it, unless the uprising against
  its holder holds the state in a civil war; the rule off takes every modifier and keeps the locals, and the pulse puts
  them back; where the uprising won, the winner takes the loser's locals in its states onto its own index; a deleted
  state leaves the index;
- the fall's cells (FallCellsTest, the owner's answers of 2026-12-05): each local that ends in a fall rolls once at 50
  while the cells are open; one that goes over adds a quarter of its strength to the cells, past their ceiling up to
  100, and writes 474, the others 473; the module then wears the cells down to the ceiling; nothing but a fall rolls;
- the verbs (VerbTest): where its own local stands at the state a verb lands in (the target firm's seat), the verb's
  reach is the larger of the local's and the open body's, plus 0.25, and as before where none stands or the
  organization is hidden; a firm's strikebreaking presses its local at the firm's seat in place of its open body, up to
  the cap, and the open body where no local stands; a local's pressure fades at the turn and goes at 0;
- its own verb (OwnVerbTest): at its turn, while open, under its cap and with half a year's dues, it opens a local for a
  quarter's dues in the incorporated state with a harsh company town and the most turmoil, else the most populous
  incorporated state, never a second of its own in one state; its first local must be full before its second, and from
  two on fewer than te_pa_rec_build_at_once (2) may still be building; a local worn to 0 writes its closing line;
- the self-check org_local_modifier (SelfCheckTest): armed once at the first local to take its modifier, read three
  days later (te_pa_org.40): OK where both sums moved by the lines times the multiplier, BROKEN where the engine applied
  nothing, never armed at a multiplier of 0, and once a game;
- Open a Local Here (RequestTest): the spec's two prices (21 in the most populous state, 28 at a twentieth of its
  people), each term (will, site, past the cap) and the floor; the request pays the price in Favor, spends no Funds,
  opens the local at once and writes 472; it is refused closed, frozen, abroad, where a local stands, or without the
  Favor; the request is keyed by archetype (StandInTest: a stand-in Reform league gets its key once its archetype holds
  locals, with no other change; a Vanguard type never gets the request).

Run: .venv/bin/python -m pytest test_pa_locals.py -q
"""

import math
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from test_batch_investment import substitute  # noqa: E402
import test_private_actors_holding_records as hr  # noqa: E402
from test_private_actors_holding_records import Obj, Run  # noqa: E402

ROOT = Path(os.environ.get("TE_HH_ROOT", HERE))
MV = "movement_labor"
# Generated effects the tests run (every other te_pa_gen_ effect is logged).
GEN_RUN = ("te_pa_gen_lc_do", "te_pa_gen_lc_each", "te_pa_gen_lc_refresh", "te_pa_gen_lc_remove_all")
# The script values pinned: the open body's ceiling's raw sum of its laws' terms, the open body's point price and
# quarter's upkeep in pounds, the movement's support.
PINS = {"te_pa_ct_org_raw": 70.0, "te_pa_org_price_value": 100.0, "te_pa_org_upkeep_value": 20.0,
        "te_pa_ma_support_value": 0.2, "te_pa_funds_year": 400.0,
        # the engine's state readings, from the model state's own figures
        "turmoil": lambda s: s.vars.get("_turmoil", 0.0), "state_population": lambda s: s.vars.get("_pop", 0.0)}


# The steps of the organization's and the country's own pulses that sit beside the locals' part and reach no local (the
# callers the tests enter through: te_pa_org_quarter, te_pa_org_buy, te_pa_org_stage_set, te_pa_org_suspend,
# te_pa_state_monthly, te_pa_osa_teardown, te_pa_repair_after_civil_war, te_pa_orgv_turn, te_pa_org_turn,
# te_pa_orgv_unname, te_pa_cards_refresh): logged, not run, so each test's figures are the locals' alone.
QUIET = frozenset({
    "te_pa_ca_seat", "te_pa_cn_state_monthly", "te_pa_gen_found_apply", "te_pa_gen_ma_each_slot",
    "te_pa_gen_ma_each_type", "te_pa_gen_ver_state", "te_pa_k_cn_line", "te_pa_k_crim_lines", "te_pa_k_firm_lines",
    "te_pa_k_orphan_line", "te_pa_k_state_clear", "te_pa_move_clear", "te_pa_org_found", "te_pa_org_h_quarter",
    "te_pa_org_link_clear", "te_pa_org_link_quarter", "te_pa_org_mil_write", "te_pa_org_pt_drop",
    "te_pa_org_stage_log", "te_pa_org_stage_notice",
    "te_pa_org_took_power_note", "te_pa_orgv_act", "te_pa_orgv_c_state_monthly", "te_pa_orgv_c_turn",
    "te_pa_orgv_choose_goal", "te_pa_orgv_cw_unname", "te_pa_orgv_march_turn", "te_pa_orgv_mark_state_monthly",
    "te_pa_orgv_rv_fade", "te_pa_orgv_sabot_state_monthly", "te_pa_orgv_strike_state_monthly", "te_pa_orgv_suspend",
    "te_pa_orgv_unname_one", "te_pa_osa_em_costs_clear", "te_pa_osa_protect_state_monthly", "te_pa_osa_quarter",
    "te_pa_pv_media_clear", "te_pa_resume_world", "te_pa_rv_tally", "te_pa_wf_state_monthly"})


def st(name):
    """A local's state variable of the Union's key."""
    return f"te_pa_st_lc_{MV}_{name}"


class LRun(Run):
    """The holding records' interpreter with pins, the movement's type, and the locals' generated dispatchers run."""

    def __init__(self, world, pins=None, quiet=True):
        super().__init__(world, *hr.script())
        self.pins = dict(PINS, **(pins or {}))
        self.queued = []                # events queued, by id
        self.locals = {}                # the effect's local variables (set before each read: te_pa_state_monthly)
        self.engine_applies = True
        self.engine_skips = set()       # modifier lines the model engine leaves out of its sums (one line broken)
        self.empty_orders = 0           # ordered walks run over an empty list
        self.root = None                # root, where a test names it (a scripted GUI's country)
        self.roll = lambda chance: False    # a random = { chance } effect's roll: none passes unless a test says so
        self.chances = []               # each roll's chance, in the order rolled
        self.quiet = QUIET if quiet else frozenset()    # the callers' other steps, logged (QUIET)

    def value(self, raw, scope):
        # a scope's modifier sum: its base (_base_<name>) and each copy's lines (UNITS) times its multiplier, unless the
        # model engine applies none (engine_applies off: the self-check's BROKEN)
        if isinstance(raw, str) and raw.startswith("modifier:") and isinstance(scope, Obj):
            name = raw[len("modifier:"):]
            total = scope.vars.get(f"_base_{name}", 0.0)
            if self.engine_applies and name not in self.engine_skips:
                total += sum(m * UNITS.get(mod, {}).get(name, 0.0) for mod, m in mods(scope))
            return round(total, 6)
        if isinstance(raw, str) and raw.startswith("local_var:"):
            return self.locals.get(raw[len("local_var:"):])
        if raw == "root" and self.root is not None:
            return self.root
        if isinstance(raw, str) and raw in self.pins:
            pin = self.pins[raw]
            return float(pin(scope)) if callable(pin) else float(pin)
        return super().value(raw, scope)

    def apply_ops(self, acc, ops, scope):
        # what the base interpreter lacks in a value: owner = { ... }, every_scope_state = { limit ... }, round = yes
        out = []
        for key, op, val in ops:
            if key == "owner" and isinstance(val, list):
                if out:
                    acc, out = super().apply_ops(acc, out, scope), []
                if isinstance(scope.owner, Obj):
                    acc = self.apply_ops(acc, val, scope.owner)
            elif key == "every_scope_state" and isinstance(val, list):
                if out:
                    acc, out = super().apply_ops(acc, out, scope), []
                lim = next((v for k, _o, v in val if k == "limit"), [])
                for o in self.w.states.values():
                    if o.owner is scope and self.cond(lim, o):
                        acc = self.apply_ops(acc, [x for x in val if x[0] != "limit"], o)
            elif key == "round" and val == "yes":
                if out:
                    acc, out = super().apply_ops(acc, out, scope), []
                acc = float(math.floor(acc + 0.5))
            else:
                out.append((key, op, val))
        return super().apply_ops(acc, out, scope) if out else acc

    def one(self, key, op, val, scope):
        if key == "is_political_movement_type":
            return getattr(scope, "mvtype", None) == val
        if key == "has_modifier":
            return any(m[0] == val for m in mods(scope))
        if key == "any_scope_state":
            return any(o.owner is scope and self.cond(val, o) for o in self.w.states.values())
        if key == "is_incorporated":
            return (scope.vars.get("_inc", 1.0) == 1.0) == (val == "yes")
        return super().one(key, op, val, scope)

    def do(self, key, op, val, scope):
        # inside a caller only: a test that runs one of them by name runs it
        if self.depth and (key in self.quiet or (key == "te_pa_strength_buy" and self.quiet and isinstance(val, list)
                                                 and dict(self.fields(val)).get("H") != "lc")):
            self.log.append((key, repr(val), getattr(scope, "name", None)))
            return
        if key in GEN_RUN:
            params = {k: v for k, _o, v in val} if isinstance(val, list) else {}
            self.calls[key] += 1
            self.effect(substitute(self.effects[key], params), scope)
            return
        # a scope's modifiers, a copy each: a same-name add_modifier stacks, a remove_modifier takes every copy
        if key == "add_modifier":
            f = self.fields(val)
            mult = self.value(f["multiplier"], scope) if "multiplier" in f else 1.0
            mods(scope).append((f["name"], round(mult, 6)))
            return
        if key == "remove_modifier":
            scope.mods = [m for m in mods(scope) if m[0] != val]
            return
        if key in ("set_local_variable", "change_local_variable"):
            f = self.fields(val)
            self.locals[f["name"]] = (self.value(f["value"], scope) if key == "set_local_variable"
                                      else self.locals[f["name"]] + self.value(f["add"], scope))
            return
        if key == "change_global_variable":
            f = self.fields(val)
            self.w.glob.vars[f["name"]] += self.value(f["add"], scope)
            return
        if key == "trigger_event":
            self.queued.append(self.fields(val)["id"])
            return
        if key == "remove_global_variable":
            self.w.glob.vars.pop(val, None)
            return
        if key == "random":
            # the fall's roll for each local (te_pa_lc_fall_one): its chance read, the body run where the test's roll
            # passes
            chance = self.num(self.fields(val)["chance"], scope)
            self.chances.append(chance)
            if self.roll(chance):
                self.effect([x for x in val if x[0] not in ("chance", "modifier")], scope)
            return
        if key == "clamp_variable":
            f = self.fields(val)
            v = scope.vars.get(f["name"], 0.0)
            if "max" in f:
                v = min(v, self.value(f["max"], scope))
            if "min" in f:
                v = max(v, self.value(f["min"], scope))
            scope.vars[f["name"]] = float(v)
            return
        if key == "ordered_scope_state":
            f = self.fields(val)
            lim = next((v for k, _o, v in val if k == "limit"), [])
            got = [o for o in self.w.states.values() if o.owner is scope and self.cond(lim, o)]
            got = sorted(got, key=lambda o: -self.num(f["order_by"], o))[:1]
            if not got:
                self.empty_orders += 1          # the engine logs "Given position was bigger than the list"
            for o in got:
                self.effect([x for x in val if x[0] not in ("limit", "order_by", "position", "check_range_bounds")], o)
            return
        if key == "every_scope_state":
            lim = next((v for k, _o, v in val if k == "limit"), [])
            for o in list(self.w.states.values()):
                if o.owner is scope and self.cond(lim, o):
                    self.effect([x for x in val if x[0] != "limit"], o)
            return
        if key == "save_scope_value_as":
            f = self.fields(val)
            self.saved[f["name"]] = self.value(f["value"], scope)
            return
        if key == "every_political_movement":
            # the country's movements (a local's end counts its organization again, te_pa_lc_end)
            lim = next((v for k, _o, v in val if k == "limit"), [])
            for m in list(getattr(self.w, "movements", [self.w.mv])):
                if m.owner is scope and self.cond(lim, m):
                    self.effect([x for x in val if x[0] != "limit"], m)
            return
        super().do(key, op, val, scope)


# The generated local modifier's lines (te_pa_gen_modifiers.txt), for the model engine's modifier sums.
UNITS = {f"te_pa_local_{MV}": {"state_radicals_from_political_movements_mult": -0.1,
                               f"state_pop_support_{MV}_mult": 0.2}}


def mods(scope):
    if not hasattr(scope, "mods"):
        scope.mods = []
    return scope.mods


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


def state_pulse(run, state):
    """The state's month (te_pa_state_monthly), with the rule on (a game rule's read)."""
    triggers = run.triggers
    run.triggers = dict(triggers, te_pa_on=[("always", "=", "yes")])
    try:
        run.run("te_pa_state_monthly = yes", state)
    finally:
        run.triggers = triggers


def org_vars(world):
    return {k: v for k, v in world.mv.vars.items() if k.startswith(("te_pa_lc", "te_pa_ct_lc"))}


class WalkTest(unittest.TestCase):

    def test_no_local_the_quarter_writes_its_count_and_nothing_else(self):
        w = World()
        before = {o.name: dict(o.vars) for o in (w.home, *w.states.values())}
        mv_before = dict(w.mv.vars)
        run = runner(w)
        run.run("te_pa_org_quarter = yes", w.mv)
        self.assertEqual(org_vars(w), {"te_pa_lc_n": 0.0, "te_pa_lc_open_n": 0.0, "te_pa_lc_cap": 5.0,
                                       "te_pa_lc_upk_sum": 0.0})
        # (te_pa_org_shut_since: the organization's own shut-out stamp, written in the quarter beside the locals' part)
        self.assertEqual({k: v for k, v in w.mv.vars.items()
                          if k not in ("te_pa_lc_n", "te_pa_lc_open_n", "te_pa_lc_cap", "te_pa_lc_upk_sum",
                                       "te_pa_org_shut_since")},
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
        run.run("te_pa_org_quarter = yes", w.mv)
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
        self.assertEqual(org_vars(w), {"te_pa_lc_n": 2.0, "te_pa_lc_open_n": 2.0, "te_pa_lc_cap": 5.0,
                                       "te_pa_lc_upk_sum": 30.0})
        self.assertFalse(w.home.lists.get("te_pa_lc_wk"))

    def test_a_local_not_ours_is_neither_stepped_nor_counted(self):
        w = World()
        w.local("A", 30)
        taken = w.local("B", 50)
        taken.owner = w.abroad                    # the state is now another country's: the state pulse's to end
        other = w.local("C", 40, by=w.abroad)     # another country's organization's local, on our index by a fault
        run = runner(w)
        run.run("te_pa_org_quarter = yes", w.mv)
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
        run.run("te_pa_org_quarter = yes", w.mv)
        self.assertEqual([k for k in weak.vars if k.startswith("te_pa_st_lc_")], [])
        self.assertEqual(w.home.lists["te_pa_lc_states"], [strong])
        self.assertGreater(strong.vars[st("str")], 0)
        self.assertEqual(strong.vars[st("st")], 1.0)          # unpaid, and worn by the unpaid rate
        self.assertEqual(strong.vars[st("by")], w.home)
        # the count after the quarter is of the locals standing, the upkeep's sum theirs (the review's L5)
        self.assertEqual((w.mv.vars["te_pa_lc_n"], w.mv.vars["te_pa_lc_upk_sum"]), (1.0, strong.vars[st("upk")]))

    def test_closed_at_underground_its_ceiling_is_zero_and_it_wears_down(self):
        w = World()
        w.mv.vars["te_pa_stage"] = 3.0
        s = w.local("A", 40)
        run = runner(w)
        run.run("te_pa_org_quarter = yes", w.mv)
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
        run.run("te_pa_org_quarter = yes", w.mv)
        w.mv.vars.update({"te_pa_st_budget": 1000.0, "te_pa_st_reserve": 0.0})
        run.run("te_pa_org_buy = { N = 2 }", w.mv)
        self.assertEqual(a.vars[st("str")], 32.0)            # two points, each 75 at the span of two
        self.assertEqual(b.vars[st("str")], 70.0)            # to its ceiling, half a point
        self.assertEqual(w.mv.vars["te_pa_st_budget"], 1000.0 - 150.0 - 37.5)
        self.assertGreater(a.vars[st("dy")], 0.0)            # the strength module's trend, from its step's start
        self.assertNotIn(st("q0"), a.vars)
        self.assertNotIn("te_pa_lc_buy_n", w.mv.vars)
        self.assertEqual(org_vars(w), {"te_pa_lc_n": 2.0, "te_pa_lc_open_n": 2.0, "te_pa_lc_cap": 5.0,
                                       "te_pa_lc_upk_sum": 30.0})


MOD = f"te_pa_local_{MV}"


class ModifierTest(unittest.TestCase):

    def pulse(self, run, state):
        state_pulse(run, state)

    def test_one_copy_at_its_strength_over_100_while_open(self):
        w = World()
        a = w.local("A", 40)
        run = runner(w)
        run.run("te_pa_org_quarter = yes", w.mv)
        self.assertEqual(a.vars[st("mult")], 0.4)
        self.assertNotIn("te_pa_lc_mult", w.mv.vars)
        for _ in range(3):
            self.pulse(run, a)
        self.assertEqual(mods(a), [(MOD, 0.4)])
        # the generated modifier's two lines and their sizes (§ 9 decision 14)
        text = (ROOT / "common/static_modifiers/te_pa_gen_modifiers.txt").read_text(encoding="utf-8-sig")
        block = text[text.index(f"{MOD} = {{"):]
        block = block[:block.index("}")]
        self.assertIn("state_radicals_from_political_movements_mult = -0.1", block)
        self.assertIn(f"state_pop_support_{MV}_mult = 0.2", block)

    def test_none_while_closed_and_off_within_the_month_of_the_stage(self):
        # a local an organization holds while closed (Underground) has no multiplier; the stage's change
        # (te_pa_org_stage_set) puts it on, within the month, once the organization comes into the open
        w = World()
        w.mv.vars.update({"te_pa_stage": 3.0, "te_pa_lc_n": 1.0})      # its quarter's count
        a = w.local("A", 40, mult=0.0)
        run = runner(w)
        self.pulse(run, a)
        self.assertEqual(mods(a), [])
        run.run("te_pa_org_stage_set = { TO = 2 WHY = 0 }", w.mv)
        self.assertEqual(a.vars[st("mult")], 0.4)
        self.assertEqual(a.vars[st("str")], 40.0)            # the stage moves nothing else of the local
        self.pulse(run, a)
        self.assertEqual(mods(a), [(MOD, 0.4)])
        # and off within the month where it closes again: its locals end with its open body
        run.run("te_pa_org_stage_set = { TO = 3 WHY = 0 }", w.mv)
        self.pulse(run, a)
        self.assertEqual(mods(a), [])
        # banned: none at its quarter
        w = World()
        a = w.local("A", 40)
        run = runner(w)
        run.run("te_pa_org_quarter = yes", w.mv)
        self.pulse(run, a)
        self.assertEqual(mods(a), [(MOD, 0.4)])
        w.mv.vars["te_pa_org_banned"] = 1.0
        run.run("te_pa_org_quarter = yes", w.mv)
        self.pulse(run, a)
        self.assertEqual(mods(a), [])

    def test_none_while_its_movement_is_gone(self):
        w = World()
        a = w.local("A", 40)
        run = runner(w)
        run.run("te_pa_org_quarter = yes", w.mv)
        self.pulse(run, a)
        run.run("te_pa_org_suspend = yes", w.mv)
        self.pulse(run, a)
        self.assertEqual(mods(a), [])
        self.assertEqual(a.vars[st("str")], 40.0)            # the local waits
        self.assertIn(a, w.home.lists["te_pa_lc_states"])

    def test_a_state_another_country_took_ends_it_but_an_uprising_holds_it(self):
        w = World()
        a = w.local("A", 40)
        b = w.local("B", 30)
        run = runner(w)
        run.run("te_pa_org_quarter = yes", w.mv)
        self.pulse(run, a)
        self.pulse(run, b)
        a.owner = w.abroad                                   # conquered
        rebels = Obj("country", "REB")
        rebels.vars["te_cw_origin"] = w.home
        b.owner = rebels                                     # held by the uprising against HOM
        self.pulse(run, a)
        self.pulse(run, b)
        self.assertEqual((mods(a), [k for k in a.vars if k.startswith("te_pa_st_lc_")]), ([], []))
        self.assertEqual(mods(b), [])
        self.assertEqual(b.vars[st("str")], 30.0)
        self.assertEqual(w.home.lists["te_pa_lc_states"], [b])

    def test_held_by_the_uprising_it_waits_with_no_multiplier(self):
        # the review's L1: the organization's walks skip a state its country does not hold, so the local's multiplier
        # goes to 0 at the state's pulse, and a state retaken takes no modifier until the local's next quarter
        w = World()
        b = w.local("B", 30)
        run = runner(w)
        run.run("te_pa_org_quarter = yes", w.mv)
        self.pulse(run, b)
        self.assertEqual(mods(b), [(MOD, 0.3)])
        rebels = Obj("country", "REB")
        rebels.vars["te_cw_origin"] = w.home
        b.owner = rebels
        self.pulse(run, b)
        self.assertEqual((mods(b), b.vars[st("mult")], b.vars[st("str")]), ([], 0.0, 30.0))
        b.owner = w.home                                     # retaken
        self.pulse(run, b)
        self.assertEqual(mods(b), [])
        run.run("te_pa_org_quarter = yes", w.mv)
        self.pulse(run, b)
        self.assertEqual(len(mods(b)), 1)

    def test_a_local_the_pulse_ends_leaves_its_count_right_at_once(self):
        # the review's L5: the count, read by the span and the request's price over the cap, and the reserve's upkeep
        w = World()
        a = w.local("A", 40)
        b = w.local("B", 30)
        run = runner(w)
        run.run("te_pa_org_quarter = yes", w.mv)
        self.assertEqual((w.mv.vars["te_pa_lc_n"], w.mv.vars["te_pa_lc_upk_sum"]), (2.0, 30.0))
        a.owner = w.abroad                                   # conquered
        self.pulse(run, a)
        self.assertEqual((w.mv.vars["te_pa_lc_n"], w.mv.vars["te_pa_lc_upk_sum"]), (1.0, b.vars[st("upk")]))
        # a local the count had already left out (its state held by the uprising) ends with no second take-off
        rebels = Obj("country", "REB")
        b.owner = rebels                                     # held by an uprising not against HOM: it ends
        self.pulse(run, b)
        self.assertEqual(w.mv.vars["te_pa_lc_n"], 0.0)

    def test_the_rule_off_takes_the_modifiers_and_keeps_the_locals(self):
        w = World()
        a = w.local("A", 40)
        b = w.local("B", 30)
        run = runner(w)
        run.run("te_pa_org_quarter = yes", w.mv)
        self.pulse(run, a)
        self.pulse(run, b)
        kept = {s.name: dict(s.vars) for s in (a, b)}
        run.run("te_pa_osa_teardown = yes", w.home)
        self.assertEqual((mods(a), mods(b)), ([], []))
        self.assertEqual({s.name: dict(s.vars) for s in (a, b)}, kept)
        self.assertEqual(w.home.lists["te_pa_lc_states"], [a, b])
        self.pulse(run, a)                                   # the rule back on: the state pulse
        self.assertEqual(mods(a), [(MOD, 0.4)])

    def test_where_the_uprising_won_the_winner_takes_the_locals(self):
        w = World()
        a = w.local("A", 40)
        winner = Obj("country", "WIN")
        winner.vars["te_cw_rebels_won"] = 1.0                # the uprising's side won (te_civil_war_effects.txt)
        for s in w.states.values():
            if s.owner is w.home:
                s.owner = winner
        run = runner(w)
        run.saved["te_cw_loser"] = w.home
        run.run("te_pa_repair_after_civil_war = yes", winner)
        self.assertIs(a.vars[st("by")], winner)
        self.assertEqual(winner.lists["te_pa_lc_states"], [a])
        run.run("te_pa_repair_after_civil_war = yes", winner)           # a second repair adds no second entry
        self.assertEqual(winner.lists["te_pa_lc_states"], [a])

    def test_a_deleted_state_leaves_the_index(self):
        w = World()
        a = w.local("A", 40)
        b = w.local("B", 30)
        b.alive = False
        run = runner(w)
        run.visit_dead = True
        run.run("te_pa_lc_prune = yes", w.home)
        self.assertEqual(w.home.lists["te_pa_lc_states"], [a])

    def test_an_end_takes_its_modifier(self):
        w = World()
        w.mv.vars["te_pa_funds"] = 0.0
        a = w.local("A", 1)
        run = runner(w)
        a.vars[st("mult")] = 0.01
        self.pulse(run, a)
        self.assertEqual(mods(a), [(MOD, 0.01)])
        run.run("te_pa_org_quarter = yes", w.mv)
        self.assertEqual(mods(a), [])
        self.assertEqual(w.home.lists["te_pa_lc_states"], [])


# The fall's lines (te_pa_lc_fall_one): 473 a local closed, 474 a local gone over to the organization's secret cells.
FALL_LINES = ("473", "474")


def ledger(run):
    """The ledger codes the run writes, in order (te_pa_ledger_add and te_pa_ledger_firm are logged, not run)."""
    lines = []
    run.on_opaque = lambda key, val, scope: lines.append(dict(run.fields(val)).get("VERB")) \
        if key in ("te_pa_ledger_add", "te_pa_ledger_firm") else None
    return lines


class FallTest(unittest.TestCase):
    """The review's F1 (decision: the locals end at the fall, as the open body is zeroed): when its organization falls
    from the open stages to Underground or Armed, or is banned, every local it holds ends at once, each with its line
    (473, or 474 where it goes over to the cells: FallCellsTest), wherever it stands (a state the uprising against its
    country holds too); the count, the open count and the
    upkeep's sum are 0 at once and nothing is paid after. A movement merely gone (the suspend) is no fall. A ceiling that
    drops but stays above 0 wears a local down in the ordinary way."""

    def world(self):
        w = World()
        a = w.local("A", 40, mult=0.4, upk=15)
        b = w.local("B", 30, mult=0.3, upk=15)
        rebels = Obj("country", "REB")
        rebels.vars["te_cw_origin"] = w.home
        c = w.local("C", 20, mult=0.2, upk=15)
        c.owner = rebels                                     # held by the uprising against HOM: it waits, and falls too
        w.mv.vars.update({"te_pa_lc_n": 2.0, "te_pa_lc_open_n": 2.0, "te_pa_lc_upk_sum": 30.0})
        run = runner(w)
        for s in (a, b, c):
            state_pulse(run, s)
        self.assertEqual((mods(a), mods(b), mods(c)), ([(MOD, 0.4)], [(MOD, 0.3)], []))
        return w, (a, b, c), run

    def assert_none_left(self, w, locs, lines):
        for s in locs:
            self.assertEqual(([k for k in s.vars if k.startswith("te_pa_st_lc_")], mods(s)), ([], []), s.name)
        # one fall line a local (473 closed, or 474 gone over to the cells), never 471's "worn down to nothing"
        self.assertEqual(len([v for v in lines if v in FALL_LINES]), 3)
        self.assertNotIn("471", lines)
        self.assertFalse(w.home.lists.get("te_pa_lc_states"))
        self.assertEqual(org_vars(w), {"te_pa_lc_n": 0.0, "te_pa_lc_open_n": 0.0, "te_pa_lc_upk_sum": 0.0})

    def test_the_fall_ends_every_local_at_once(self):
        for to in (3, 4):
            with self.subTest(to=to):
                w, locs, run = self.world()
                lines = ledger(run)
                run.run(f"te_pa_org_stage_set = {{ TO = {to} WHY = 1 }}", w.mv)
                self.assertEqual(w.mv.vars["te_pa_stage"], float(to))
                self.assert_none_left(w, locs, lines)
                # the state cards' lines at the cards' next refresh, which a fall by its readings meets in the same
                # quarter (te_pa_quarter refreshes after the movements' quarters), not from the movement's path
                self.assertEqual(run.calls["te_pa_cards_refresh"], 0)
                # nothing paid after: the quarter steps no local and spends nothing on locals
                funds, steps = w.mv.vars["te_pa_funds"], run.calls["te_pa_strength_step"]
                run.run("te_pa_org_quarter = yes", w.mv)
                self.assertEqual((w.mv.vars["te_pa_funds"], run.calls["te_pa_strength_step"]), (funds, steps))
                self.assertEqual(w.mv.vars["te_pa_lc_upk_sum"], 0.0)

    def test_a_ban_and_its_lift_leave_none(self):
        w, locs, run = self.world()
        lines = ledger(run)
        run.run("te_pa_osa_ban = yes", w.mv)                 # Moderate: Underground at once (WHY 2)
        self.assertEqual(w.mv.vars["te_pa_stage"], 3.0)
        self.assert_none_left(w, locs, lines)
        run.run("te_pa_osa_lift = yes", w.mv)
        run.run("te_pa_org_stage_set = { TO = 2 WHY = 1 }", w.mv)
        self.assert_none_left(w, locs, lines)

    def test_a_fall_with_no_local_writes_nothing(self):
        w = World()
        run = runner(w)
        lines = ledger(run)
        run.run("te_pa_org_stage_set = { TO = 3 WHY = 1 }", w.mv)
        self.assertFalse({"471", *FALL_LINES} & set(lines))
        self.assertEqual(run.chances, [])
        self.assertEqual(org_vars(w), {"te_pa_lc_n": 0.0, "te_pa_lc_open_n": 0.0, "te_pa_lc_upk_sum": 0.0})

    def test_the_cards_follow_at_the_refresh_the_card_system_makes(self):
        # a fall by its readings comes in the movements' quarters, which te_pa_quarter runs before its card refresh;
        # a player's Ban refreshes them at its click (te_pa_osa_ban_sgui); the Map Room reads the state's own record
        core = (ROOT / "common/scripted_effects/te_pa_core_effects.txt").read_text(encoding="utf-8-sig")
        quarter = core[core.index("\nte_pa_quarter = {"):]
        quarter = quarter[:quarter.index("\n}\n")]
        self.assertLess(quarter.index("te_pa_ma_quarter_one = yes"), quarter.index("te_pa_cards_refresh = yes"))
        sgui = (ROOT / "common/scripted_guis/te_pa_osa_sguis.txt").read_text(encoding="utf-8-sig")
        ban = sgui[sgui.index("\nte_pa_osa_ban_sgui = {"):]
        ban = ban[:ban.index("\n}\n")]
        self.assertLess(ban.index("te_pa_osa_ban = yes"), ban.index("te_pa_cards_refresh_click = yes"))

    def test_a_ban_that_moves_no_stage_ends_them_too(self):
        w, locs, run = self.world()
        w.mv.vars["te_pa_org_cw"] = 1.0                      # its movement's uprising holds its stage (te_pa_org_frozen)
        lines = ledger(run)
        run.run("te_pa_osa_ban = yes", w.mv)
        self.assertEqual(w.mv.vars["te_pa_stage"], 1.0)
        self.assert_none_left(w, locs, lines)

    def test_a_movement_gone_is_no_fall(self):
        w, locs, run = self.world()
        lines = ledger(run)
        run.run("te_pa_org_suspend = yes", w.mv)
        self.assertFalse({"471", *FALL_LINES} & set(lines))
        self.assertEqual(run.chances, [])
        for s in locs:
            self.assertEqual(s.vars[st("mult")], 0.0)
        self.assertEqual(w.home.lists["te_pa_lc_states"], list(locs))

    def test_a_lower_ceiling_above_zero_wears_it_in_the_ordinary_way(self):
        w = World()
        s = w.local("A", 40)
        run = runner(w, {"te_pa_ct_org_raw": 30.0})
        lines = ledger(run)
        run.run("te_pa_org_quarter = yes", w.mv)
        self.assertEqual(s.vars[st("ceil")], 30.0)
        self.assertLess(s.vars[st("str")], 40.0)
        self.assertGreater(s.vars[st("str")], 30.0)
        self.assertEqual(lines, [])


class FallCellsTest(unittest.TestCase):
    """The owner's answer of 2026-12-05 to the fall's decision ("fine, but perhaps locals should have a chance of
    spawning the cells or whatever they are called here"; te_pa_lc_fall_one). The locals still end at the fall. Each, as
    it ends, rolls once at te_pa_lc_fall_cell_chance (50) while the organization's secret cells are open. A local that
    goes over adds te_pa_lc_fall_cell_share (a quarter) of its strength to the cells and writes 474; one that does not
    writes 473. The gain passes the cells' ceiling where it comes to it, up to 100, the strength module's top (the
    owner, 2026-12-05: "they are already organized when they go underground, but the police then break them up if they
    can"), and the module then wears the cells down toward the ceiling at 5 a year. A fall to Underground, a fall to
    Armed and a ban each roll; a ban while the uprising holds the organization at Moderate, its cells closed, rolls
    nothing. Nothing but a fall rolls."""

    def world(self, org=40.0, cell_raw=60.0, strengths=(40, 60, 20)):
        """The Union, Moderate, its open body at org, its locals in A, B and C at strengths (40, 60 and 20); the cells'
        ceiling's raw sum of its terms pinned at cell_raw (0 at Moderate, where the cells are closed)."""
        w = World()
        w.mv.vars["te_pa_org"] = org
        locs = tuple(w.local(n, s, mult=s / 100, upk=15) for n, s in zip("ABC", strengths))
        w.mv.vars.update({"te_pa_lc_n": 3.0, "te_pa_lc_open_n": 0.0, "te_pa_lc_upk_sum": 45.0})
        run = runner(w, {"te_pa_ct_cell_raw": cell_raw})
        return w, locs, run

    @staticmethod
    def rolls(run, *passes):
        it = iter(passes)
        run.roll = lambda chance: next(it)

    def test_the_two_numbers_are_named(self):
        w, _locs, run = self.world()
        self.assertEqual(run.value("te_pa_lc_fall_cell_chance", w.mv), 50.0)
        self.assertEqual(run.value("te_pa_lc_fall_cell_share", w.mv), 0.25)

    def test_each_local_rolls_once_and_one_gone_over_adds_a_quarter_of_its_strength(self):
        w, locs, run = self.world()
        self.assertEqual(run.value("te_pa_cell_ceiling_value", w.mv), 0.0)      # closed at Moderate
        self.rolls(run, True, False, True)
        lines = ledger(run)
        run.run("te_pa_org_stage_set = { TO = 3 WHY = 1 }", w.mv)
        self.assertEqual(run.chances, [50.0, 50.0, 50.0])
        # the fall's half of the open body (20), then A's quarter (10) and C's (5), under the ceiling of 60 read at
        # Underground; B stays out
        self.assertEqual(w.mv.vars["te_pa_cell"], 35.0)
        self.assertEqual(lines, ["474", "473", "474", "361"])
        for s in locs:
            self.assertEqual([k for k in s.vars if k.startswith("te_pa_st_lc_")], [], s.name)
        self.assertNotIn("te_pa_lc_fall_over", w.mv.vars)
        self.assertNotIn("te_pa_lc_fall_str", w.mv.vars)

    def test_a_fall_to_underground_a_fall_to_armed_and_a_ban_each_roll(self):
        for how in ("te_pa_org_stage_set = { TO = 3 WHY = 1 }", "te_pa_org_stage_set = { TO = 4 WHY = 1 }",
                    "te_pa_osa_ban = yes"):
            with self.subTest(how):
                w, _locs, run = self.world()
                self.rolls(run, True, True, True)
                lines = ledger(run)
                run.run(how, w.mv)
                # one roll a local: the ban's second call of the fall (te_pa_lc_fall_click) finds none left
                self.assertEqual(run.chances, [50.0, 50.0, 50.0])
                self.assertEqual(w.mv.vars["te_pa_cell"], 20.0 + 10.0 + 15.0 + 5.0)
                self.assertEqual(lines.count("474"), 3)

    def test_it_passes_the_ceiling_and_stops_at_100(self):
        w, _locs, run = self.world(cell_raw=30.0)
        self.rolls(run, True, True, True)
        run.run("te_pa_org_stage_set = { TO = 3 WHY = 1 }", w.mv)
        self.assertEqual(run.value("te_pa_cell_ceiling_value", w.mv), 30.0)
        self.assertEqual(w.mv.vars["te_pa_cell"], 50.0)                        # 20 + 10 + 15 + 5, past the 30
        w, _locs, run = self.world(org=100.0, strengths=(100, 100, 100))
        self.rolls(run, True, True, True)
        run.run("te_pa_org_stage_set = { TO = 3 WHY = 1 }", w.mv)
        self.assertEqual(w.mv.vars["te_pa_cell"], 100.0)                       # 50 + 25 x 3 = 125, held at 100

    def test_cells_the_falls_half_put_above_the_ceiling_still_gain(self):
        w, _locs, run = self.world(org=80.0, cell_raw=30.0)
        self.rolls(run, True, True, True)
        lines = ledger(run)
        run.run("te_pa_org_stage_set = { TO = 3 WHY = 1 }", w.mv)
        self.assertEqual(w.mv.vars["te_pa_cell"], 70.0)                        # half of 80, then 10 + 15 + 5
        self.assertEqual(lines.count("474"), 3)

    def test_above_the_ceiling_the_module_wears_the_cells_down(self):
        # the police break them up if they can: 5 a year above the ceiling (te_pa_over_ceiling_year), none bought
        w, _locs, run = self.world(cell_raw=30.0)
        self.rolls(run, True, True, True)
        run.run("te_pa_org_stage_set = { TO = 3 WHY = 1 }", w.mv)
        for _quarter in range(4):
            run.run("te_pa_org_h_quarter = { H = cell }", w.mv)
        self.assertEqual((w.mv.vars["te_pa_cell"], w.mv.vars["te_pa_cell_st"]), (45.0, 2.0))

    def test_none_go_over_and_the_cells_are_the_falls_alone(self):
        w, _locs, run = self.world()
        self.rolls(run, False, False, False)
        lines = ledger(run)
        run.run("te_pa_org_stage_set = { TO = 3 WHY = 1 }", w.mv)
        self.assertEqual(w.mv.vars["te_pa_cell"], 20.0)
        self.assertEqual(lines, ["473", "473", "473", "361"])

    def test_a_ban_that_moves_no_stage_with_the_cells_closed_rolls_nothing(self):
        w, _locs, run = self.world()
        w.mv.vars["te_pa_org_cw"] = 1.0                      # its movement's uprising holds it at Moderate
        self.rolls(run)                                      # a roll would raise StopIteration
        lines = ledger(run)
        run.run("te_pa_osa_ban = yes", w.mv)
        self.assertEqual(w.mv.vars["te_pa_stage"], 1.0)
        self.assertEqual(run.chances, [])
        self.assertNotIn("te_pa_cell", w.mv.vars)
        self.assertEqual(lines.count("473"), 3)

    def test_nothing_but_a_fall_rolls(self):
        # a local worn to nothing (471), a state another country took (no line), a movement gone (no line)
        w = World()
        w.mv.vars["te_pa_funds"] = 0.0
        w.local("A", 1)
        run = runner(w)
        self.rolls(run)
        lines = ledger(run)
        run.run("te_pa_org_quarter = yes", w.mv)
        self.assertEqual(lines, ["471"])
        w2, locs, run2 = self.world()
        self.rolls(run2)
        locs[0].owner = w2.abroad
        state_pulse(run2, locs[0])
        run2.run("te_pa_org_suspend = yes", w2.mv)
        self.assertEqual((run.chances, run2.chances), ([], []))
        self.assertNotIn("te_pa_cell", w2.mv.vars)


class VerbTest(unittest.TestCase):

    def world_with_firm(self):
        w = World()
        firm = Obj("company", "FIRM", owner=w.home)
        firm.vars["te_pa_seat"] = w.states["A"]
        return w, firm

    def reach(self, w, firm, run=None):
        run = run or runner(w)
        run.saved["te_pa_orgv_target"] = firm
        run.run("te_pa_lc_stage_at = yes", w.mv)
        got = run.value("te_pa_orgv_reach_now", w.mv)
        run.run("te_pa_orgv_pick_clear = yes", w.mv)
        self.assertNotIn("te_pa_lc_at_str", w.mv.vars)
        return round(got, 6)

    def test_the_larger_reach_plus_a_quarter_where_its_local_stands(self):
        for local, org, reach in ((75, 40, 1.75), (20, 40, 1.05), (100, 10, 1.75), (5, 5, 0.45)):
            with self.subTest(local=local, org=org):
                w, firm = self.world_with_firm()
                w.mv.vars["te_pa_org"] = float(org)
                w.mv.vars["te_pa_lc_n"] = 1.0
                w.local("A", local)
                self.assertEqual(self.reach(w, firm), reach)

    def test_as_before_where_none_stands_or_it_is_hidden(self):
        w, firm = self.world_with_firm()
        w.mv.vars["te_pa_lc_n"] = 1.0
        w.local("B", 75)                                     # not at the seat
        self.assertEqual(self.reach(w, firm), 0.8)
        w, firm = self.world_with_firm()
        w.mv.vars.update({"te_pa_lc_n": 1.0, "te_pa_stage": 3.0, "te_pa_cell": 25.0})
        w.local("A", 75)
        self.assertEqual(self.reach(w, firm), 0.5)           # its network's reach, 25 / 50
        w, firm = self.world_with_firm()
        w.mv.vars["te_pa_lc_n"] = 1.0
        w.local("A", 75, by=w.abroad)                        # not its own
        self.assertEqual(self.reach(w, firm), 0.8)

    def sb(self, w, firm, known=1, run=None):
        """A firm's strikebreaking through the hook (te_pa_orgv_sb_hit), as te_pa_org_hit_sb_open or _secret calls it."""
        run = run or runner(w)
        run.saved["te_pa_hit_firm"] = firm
        run.run(f"te_pa_orgv_sb_hit = {{ KNOWN = {known} }}", w.mv)
        self.assertFalse({"te_pa_lc_sb_done", "te_pa_lc_sb_rest", "te_pa_lc_sb_known"} & set(w.mv.vars))
        return run

    def test_strikebreaking_presses_its_local_at_the_seat_while_below_the_cap(self):
        # the review's L2 (decision): the local takes the press while its pressure is below the cap; at the cap the
        # press falls through to the open body, so a local is no shield
        w, firm = self.world_with_firm()
        a = w.local("A", 50)
        run = runner(w)
        for want in (5.0, 10.0, 15.0, 20.0, 25.0, 30.0):
            self.sb(w, firm, run=run)
            self.assertEqual((a.vars[st("rv")], w.mv.vars.get("te_pa_rv_org")), (want, None))
        self.sb(w, firm, run=run)
        self.assertEqual((a.vars[st("rv")], w.mv.vars.get("te_pa_rv_org")), (30.0, 5.0))
        self.assertIs(w.mv.vars["te_pa_rv_org_by"], firm)
        # each press joined the organization's year's tally of pressure taken, the local's and the open body's
        self.assertEqual(w.mv.vars["te_pa_rv_org_in_acc"], 35.0)
        # none at the seat: the open body takes it all
        w, firm = self.world_with_firm()
        b = w.local("B", 50)
        self.sb(w, firm)
        self.assertNotIn(st("rv"), b.vars)
        self.assertEqual(w.mv.vars["te_pa_rv_org"], 5.0)

    def test_a_press_that_crosses_the_cap_spills_the_rest_onto_the_open_body(self):
        w, firm = self.world_with_firm()
        a = w.local("A", 50, rv=28)
        self.sb(w, firm, known=0)
        self.assertEqual((a.vars[st("rv")], w.mv.vars["te_pa_rv_org"]), (30.0, 3.0))
        self.assertEqual((w.mv.vars["te_pa_rv_org_by"], w.mv.vars["te_pa_rv_org_known"]), (firm, 0.0))
        self.assertEqual(w.mv.vars["te_pa_rv_org_in_acc"], 5.0)

    def test_the_locals_press_has_its_author_which_goes_with_it(self):
        w, firm = self.world_with_firm()
        a = w.local("A", 50)
        w.mv.vars["te_pa_lc_n"] = 1.0
        run = self.sb(w, firm, known=0)
        self.assertEqual((a.vars[st("rv_by")], a.vars[st("rv_known")]), (firm, 0.0))
        run.run("te_pa_org_turn = yes", w.mv)               # 5, faded to 0: its author goes with it
        self.assertFalse({st("rv"), st("rv_by"), st("rv_known")} & set(a.vars))
        # a firm dissolved no longer stands as a local's author (te_pa_orgv_unname)
        run = self.sb(w, firm)
        run.saved["te_pa_rv_gone"] = firm
        run.run("te_pa_orgv_unname = yes", w.home)
        self.assertNotIn(st("rv_by"), a.vars)
        self.assertEqual(a.vars[st("rv")], 5.0)
        # the end takes them all
        self.sb(w, firm, run=run)
        run.saved["te_pa_lc_by"] = w.home
        run.run("te_pa_lc_end = { MV = movement_labor }", a)
        self.assertEqual([k for k in a.vars if k.startswith("te_pa_st_lc_")], [])

    def test_boycott_and_strike_scale_by_the_local_where_it_stands(self):
        # Boycott's step and the strike's points read te_pa_orgv_reach_now, which takes the local at the seat (the
        # review's F2: test_pa_orgv tests only the case with no local)
        w, firm = self.world_with_firm()
        w.mv.vars.update({"te_pa_org": 40.0, "te_pa_lc_n": 1.0, "te_pa_stage": 2.0})
        w.local("A", 75)
        run = runner(w)
        run.saved["te_pa_orgv_target"] = firm
        run.run("te_pa_lc_stage_at = yes", w.mv)
        self.assertAlmostEqual(run.value("te_pa_orgv_boycott_step_value", w.mv), 5 * 1.75)
        self.assertAlmostEqual(run.value("te_pa_orgv_strike_pts_value", w.mv), 20 * 1.75)

    def test_its_pressure_fades_at_the_turn(self):
        w = World()
        a = w.local("A", 50, rv=12)
        w.mv.vars["te_pa_lc_n"] = 1.0
        run = runner(w)
        for want in (7.0, 2.0, None):
            run.run("te_pa_org_turn = yes", w.mv)
            self.assertEqual(a.vars.get(st("rv")), want)
        self.assertEqual(a.vars[st("str")], 50.0)


class OwnVerbTest(unittest.TestCase):

    def world(self):
        w = World()
        for name, pop, turmoil in (("A", 100.0, 0.2), ("B", 300.0, 0.5), ("C", 200.0, 0.1)):
            w.states[name].vars.update({"_pop": pop, "_turmoil": turmoil})
        return w

    def turn(self, w, pins=None):
        run = runner(w, pins)
        lines = []
        run.on_opaque = lambda key, val, scope: lines.append(dict(run.fields(val)).get("VERB")) \
            if key == "te_pa_ledger_add" else None
        run.run("te_pa_orgv_turn = yes", w.mv)
        return run, lines

    def opened(self, w):
        return [s.name for s in w.states.values() if st("str") in s.vars]

    def test_it_opens_where_a_harsh_town_meets_the_most_turmoil(self):
        w = self.world()
        w.states["A"].vars["te_pa_st_town_harsh"] = 1.0
        w.states["C"].vars["te_pa_st_town_harsh"] = 1.0
        _run, lines = self.turn(w)
        c = w.states["C"]
        self.assertEqual(self.opened(w), ["A"])                       # A's turmoil 0.2 over C's 0.1; B has no town
        a = w.states["A"]
        self.assertEqual((a.vars[st("str")], a.vars[st("by")], a.vars[st("mult")]), (10.0, w.home, 0.1))
        self.assertNotIn(st("ceil"), a.vars)                          # building: no ceiling yet
        self.assertEqual(w.home.lists["te_pa_lc_states"], [a])
        self.assertEqual(w.mv.vars["te_pa_funds"], 10000.0 - 100.0)   # a quarter's dues, 400 / 4
        self.assertEqual((w.mv.vars["te_pa_lc_n"], w.mv.vars["te_pa_lc_open_n"]), (1.0, 1.0))
        self.assertEqual(lines, ["470"])
        self.assertNotIn(st("str"), c.vars)

    def test_else_the_most_populous_incorporated_state(self):
        w = self.world()
        w.states["B"].vars["_inc"] = 0.0                              # the most populous, not incorporated
        run, _lines = self.turn(w)
        self.assertEqual(self.opened(w), ["C"])
        self.assertEqual(run.empty_orders, 0)                         # no harsh town: its ordered pick is not run
        # the most populous already holding one (full, so a second may open): the next, never the same state again
        w = self.world()
        w.local("B", 70, ceil=70)
        self.turn(w, {"te_pa_ma_support_value": 0.5})
        self.assertEqual((w.states["B"].vars[st("str")], w.states["C"].vars.get(st("str"))), (70.0, 10.0))
        # with every incorporated state holding one, none
        w = self.world()
        for n in ("A", "B", "C"):
            w.local(n, 70, ceil=70)
        run, lines = self.turn(w, {"te_pa_ma_support_value": 0.5})
        self.assertEqual((lines, run.empty_orders), ([], 0))

    def test_the_gates(self):
        cases = (
            ("closed at Underground", {"te_pa_stage": 3.0}, {}, []),
            ("banned", {"te_pa_org_banned": 1.0}, {}, []),
            ("under half a year's dues", {"te_pa_funds": 199.0}, {}, []),
            ("at its cap", {}, {"te_pa_ma_support_value": 0.0}, [("A", 70, 70)]),
            ("its first not yet full", {}, {}, [("A", 69, 70)]),
            ("its first with no ceiling yet", {}, {}, [("A", 10, None)]),
            ("two building of two", {}, {}, [("A", 30, 70), ("C", 10, None)]),
        )
        for name, mv, pins, locals_ in cases:
            with self.subTest(name):
                w = self.world()
                w.mv.vars.update(mv)
                for state, strength, ceil in locals_:
                    w.local(state, strength, **({"ceil": ceil} if ceil is not None else {}))
                before = set(self.opened(w))
                _run, lines = self.turn(w, pins)
                self.assertEqual(set(self.opened(w)), before)
                self.assertEqual(lines, [])
        # it opens with its first full, and with one of two still building
        for locals_ in ([("A", 70, 70)], [("A", 70, 70), ("C", 10, None)]):
            with self.subTest(locals_=locals_):
                w = self.world()
                for state, strength, ceil in locals_:
                    w.local(state, strength, **({"ceil": ceil} if ceil is not None else {}))
                _run, lines = self.turn(w)
                self.assertEqual(lines, ["470"])
                self.assertEqual(len(self.opened(w)), len(locals_) + 1)

    def test_a_local_worn_to_nothing_writes_its_line(self):
        w = World()
        w.mv.vars["te_pa_funds"] = 0.0
        w.local("A", 1)
        run = runner(w)
        lines = []
        run.on_opaque = lambda key, val, scope: lines.append(dict(run.fields(val)).get("VERB")) \
            if key == "te_pa_ledger_add" else None
        run.run("te_pa_org_quarter = yes", w.mv)
        self.assertEqual(lines, ["471"])


class SelfCheckTest(unittest.TestCase):

    def months(self, w, states, n, engine=True, skips=(), run=None, hold=False):
        """n state pulses of each state in turn, each arm read three days on (hold: not the first month's); the debug lines logged."""
        run = run or runner(w)
        run.engine_applies = engine
        run.engine_skips = set(skips)
        logs = []
        run.on_opaque = lambda key, val, scope: logs.append(val) if key == "debug_log" else None
        for i in range(n):
            for s in states:
                state_pulse(run, s)
                if i or not hold:
                    self.read(run)
        return logs

    def read(self, run):
        """The country event the arm queued (te_pa_org.40), three days after the pulse."""
        armed = run.w.glob.vars.get("te_pa_sc_lc_st")
        if "te_pa_org.40" in run.queued and armed is not None:
            run.queued.clear()
            run.run("te_pa_gen_lc_each = { DO = te_pa_lc_sc_read }", armed)

    def test_ok_where_both_sums_move(self):
        w = World()
        a = w.local("A", 40, mult=0.4)
        a.vars["_base_state_radicals_from_political_movements_mult"] = 0.05
        logs = self.months(w, [a], 3)
        self.assertEqual(len(logs), 1)
        self.assertIn("TE_SELF_CHECK OK org_local_modifier", logs[0])
        self.assertEqual(w.glob.vars.get("te_pa_sc_lc_done"), 1.0)
        self.assertFalse({k for k in w.glob.vars if k.startswith("te_pa_sc_lc_") and k != "te_pa_sc_lc_done"})

    def test_broken_only_on_a_third_miss_in_a_row(self):
        # something else may move a sum in the three days, so a miss logs RETRY and the next local is read again
        w = World()
        a = w.local("A", 40, mult=0.4)
        b = w.local("B", 30, mult=0.3)
        c = w.local("C", 20, mult=0.2)
        for s, want in ((a, "RETRY"), (b, "RETRY"), (c, "BROKEN")):
            self.assertNotIn("te_pa_sc_lc_done", w.glob.vars)
            logs = self.months(w, [s], 2, engine=False)
            self.assertEqual(len(logs), 1)
            self.assertIn(f"TE_SELF_CHECK {want} org_local_modifier", logs[0])
        self.assertEqual(self.months(w, [a, b, c], 2, engine=False), [])          # once a game

    def test_what_moves_a_sum_later_in_the_month_is_no_miss(self):
        # the 2026 start's game of 2026-12-30: a radicals sum 0.5 higher a month on logged a miss
        w = World()
        a = w.local("A", 10, mult=0.1)
        run = runner(w)
        logs = self.months(w, [a], 1, run=run)
        a.vars["_base_state_radicals_from_political_movements_mult"] = 0.5
        logs += self.months(w, [a], 1, run=run)
        self.assertEqual(len(logs), 1)
        self.assertIn("TE_SELF_CHECK OK", logs[0])

    def test_an_arm_never_read_goes_at_the_next_pulse(self):
        # its owner gone before the event, or a save from before the event existed
        w = World()
        a = w.local("A", 40, mult=0.4)
        b = w.local("B", 30, mult=0.3)
        run = runner(w)
        self.assertEqual(self.months(w, [a], 1, run=run, hold=True), [])
        self.assertIs(w.glob.vars["te_pa_sc_lc_st"], a)
        state_pulse(run, a)
        self.assertNotIn("te_pa_sc_lc_st", w.glob.vars)
        state_pulse(run, b)
        self.assertIs(w.glob.vars["te_pa_sc_lc_st"], b)

    def test_a_miss_then_a_pass_is_ok(self):
        w = World()
        a = w.local("A", 40, mult=0.4)
        b = w.local("B", 30, mult=0.3)
        logs = self.months(w, [a], 2, engine=False) + self.months(w, [b], 2)
        got = [x.strip('"').split(" org_local")[0] for x in logs]
        self.assertEqual(got, ["TE_SELF_CHECK RETRY", "TE_SELF_CHECK OK"])
        self.assertNotIn("te_pa_sc_lc_miss", w.glob.vars)

    def test_one_line_unapplied_is_a_miss(self):
        # the review's L4 (c): each line's tolerance holds on its own (the radicals' as the support's)
        for line in ("state_radicals_from_political_movements_mult", f"state_pop_support_{MV}_mult"):
            with self.subTest(line):
                w = World()
                a = w.local("A", 40, mult=0.4)
                logs = self.months(w, [a], 2, skips=[line])
                self.assertEqual(len(logs), 1)
                self.assertIn("TE_SELF_CHECK RETRY", logs[0])

    def test_never_armed_at_zero(self):
        w = World()
        a = w.local("A", 40, mult=0.0)
        self.assertEqual(self.months(w, [a], 3), [])
        self.assertNotIn("te_pa_sc_lc_st", w.glob.vars)

    def test_a_local_ended_outside_the_pulse_lets_the_arm_go(self):
        # the review's L4 (b): the state pulse no longer reads a state with no local, so the end clears its arm
        w = World()
        w.mv.vars["te_pa_funds"] = 0.0
        a = w.local("A", 1, mult=0.01)
        b = w.local("B", 60, mult=0.6, upk=0)
        run = runner(w)
        self.months(w, [a], 1, run=run, hold=True)
        self.assertIs(w.glob.vars["te_pa_sc_lc_st"], a)
        run.run("te_pa_org_quarter = yes", w.mv)               # A, unpaid, ends at its quarter
        self.assertNotIn(st("str"), a.vars)
        self.assertNotIn("te_pa_sc_lc_st", w.glob.vars)
        self.months(w, [b], 1, run=run, hold=True)
        self.assertIs(w.glob.vars["te_pa_sc_lc_st"], b)


    def test_another_keys_local_in_the_armed_state_leaves_the_arm_alone(self):
        # slice D: Reform leagues hold locals too, so the state pulse runs every key's step at a state. The arm names
        # its key: a league's local in the Union's armed state (its organization not open, so no modifier of its own)
        # neither reads the Union's arm nor lets it go.
        w = World()
        a = w.local("A", 40, mult=0.4)
        a.vars["_base_state_radicals_from_political_movements_mult"] = 0.05
        self.league(w, a, 0.0)
        run = runner(w)
        self.assertEqual(self.months(w, [a], 1, run=run, hold=True), [])
        self.assertIs(w.glob.vars["te_pa_sc_lc_st"], a)
        self.assertEqual(w.glob.vars.get(f"te_pa_sc_lc_key_{MV}"), 1.0)
        logs = []
        run.on_opaque = lambda key, val, scope: logs.append(val) if key == "debug_log" else None
        self.read(run)
        self.assertEqual(len(logs), 1)
        self.assertIn("TE_SELF_CHECK OK org_local_modifier", logs[0])
        self.assertFalse({k for k in w.glob.vars if k.startswith("te_pa_sc_lc_") and k != "te_pa_sc_lc_done"})

    def test_never_armed_beside_another_local_with_a_modifier(self):
        # the other's radicals line moves the same sum
        w = World()
        a = w.local("A", 40, mult=0.4)
        self.league(w, a, 0.3)
        self.assertEqual(self.months(w, [a], 2), [])
        self.assertNotIn("te_pa_sc_lc_st", w.glob.vars)

    @staticmethod
    def league(w, state, mult):
        key = "movement_liberal"
        state.vars.update({f"te_pa_st_lc_{key}_str": 30.0, f"te_pa_st_lc_{key}_by": w.home,
                           f"te_pa_st_lc_{key}_mult": mult})


class RequestTest(unittest.TestCase):

    def world(self, mil=20.0, griev=0.0, stage=1.0, harsh=None):
        w = World()
        # New York (A) the most populous incorporated state; Vermont (B) a twentieth of it; C between
        for name, pop in (("A", 2000.0), ("B", 100.0), ("C", 1000.0)):
            w.states[name].vars["_pop"] = pop
        if harsh:
            w.states[harsh].vars["te_pa_st_town_harsh"] = 1.0
        w.mv.vars.update({"te_pa_mil": mil, "te_pa_griev": griev, "te_pa_stage": stage, "te_pa_fv": 60.0})
        return w

    def price(self, w, state, pins=None):
        run = runner(w, pins)
        run.saved["te_pa_lc_rq_st"] = w.states[state]
        return run.value("te_pa_lc_rq_price", w.mv)

    def test_the_specs_two_prices(self):
        w = self.world()
        self.assertEqual(self.price(w, "A"), 21.0)        # 15 x (1 + 20/50)
        self.assertEqual(self.price(w, "B"), 28.0)        # 15 x (1 + 0.4 + 0.5 x (1 - 1/20)) = 28.125

    def test_each_term(self):
        self.assertEqual(self.price(self.world(harsh="B"), "B"), 21.0)               # a harsh town: no site term
        self.assertEqual(self.price(self.world(stage=2.0), "A"), 29.0)               # Militant: will 0.5, 15 x 1.9
        w = self.world()
        w.mv.vars["te_pa_funds"] = 50.0                                              # could not pay a quarter's dues
        self.assertEqual(self.price(w, "A"), 29.0)
        w = self.world()
        w.mv.vars["te_pa_lc_n"] = 5.0                                                # its cap at 20% support is 5
        self.assertEqual(self.price(w, "A"), 29.0)                                   # the sixth: + 0.5
        w.mv.vars["te_pa_lc_n"] = 6.0
        self.assertEqual(self.price(w, "A"), 36.0)                                   # the seventh: + 1.0
        w = self.world()
        w.mv.vars["te_pa_funds"] = 150.0                                             # a quarter's dues, not half a year's
        self.assertEqual(self.price(w, "A"), 29.0)                                   # the own verb could not open one
        w = self.world(mil=0.0, griev=0.0)
        w.mv.vars["te_pa_griev"] = -20.0                                             # (a floor: never below half)
        self.assertEqual(self.price(w, "A"), 8.0)                                    # 15 x 0.5 = 7.5, rounded

    def ask(self, w, state):
        """The button's gates for state, and where they hold, its click (the scripted GUI's effect, on the Union's row,
        test_pa_locals_surfaces.py's model)."""
        import test_pa_locals_surfaces as sf
        w.movements = [w.mv]
        run = sf.runner(w)
        sf.asked(run, w, state, w.mv)
        lines = []
        run.on_opaque = lambda key, val, scope: lines.append(dict(run.fields(val)).get("VERB")) \
            if key == "te_pa_ledger_add" else None
        ok = run.cond([("te_pa_lc_rq_can", "=", "yes")], w.mv)
        if ok:
            run.run(sf.sgui_effect(), w.home)
        return ok, lines

    def test_it_pays_in_favor_and_opens_at_once(self):
        w = self.world()
        ok, lines = self.ask(w, "B")
        self.assertTrue(ok)
        self.assertEqual(w.mv.vars["te_pa_fv"], 60.0 - 28.0)
        self.assertEqual(w.mv.vars["te_pa_funds"], 10000.0)                         # no Funds: the government asked
        b = w.states["B"]
        self.assertEqual((b.vars[st("str")], b.vars[st("by")]), (10.0, w.home))
        self.assertEqual(w.home.lists["te_pa_lc_states"], [b])
        self.assertEqual(w.mv.vars["te_pa_lc_n"], 1.0)
        self.assertEqual(lines, ["472"])

    def test_the_refusals(self):
        cases = (("closed", {"te_pa_stage": 3.0}, "A"), ("banned", {"te_pa_org_banned": 1.0}, "A"),
                 ("short of Favor", {"te_pa_fv": 20.0}, "A"), ("abroad", {}, "D"))
        for name, mv, state in cases:
            with self.subTest(name):
                w = self.world()
                w.mv.vars.update(mv)
                ok, lines = self.ask(w, state)
                self.assertFalse(ok)
        w = self.world()
        w.local("A", 40)
        self.assertFalse(self.ask(w, "A")[0])                                         # one local of its own here


def callers(callee):
    """The scripted effects (by name) whose bodies call callee, read from the tree the model runs (TE_HH_ROOT)."""
    effects, _triggers, _values = hr.script()

    def calls(items):
        return any(k == callee or (isinstance(v, list) and calls(v)) for k, _o, v in items)
    return {name for name, body in effects.items() if calls(body)}


class WiringTest(unittest.TestCase):
    """The review's F2: each place the locals hook into the organization's machinery, pinned by its caller, and where
    the model can run the caller, by what the caller then does to a local. Each test fails with its call removed."""

    CALLS = {
        "te_pa_lc_stage_at": {"te_pa_orgv_pick", "te_pa_orgv_do_boycott_rl"},     # the league's own pick (slice D)
        "te_pa_lc_prune": {"te_pa_lc_quarter_mv"},
        "te_pa_lc_fall": {"te_pa_org_holdings_move", "te_pa_osa_ban"},
        "te_pa_lc_fall_one": {"te_pa_lc_fall_mv"},
        "te_pa_org_cell_take_local": {"te_pa_lc_fall_one"},
    }

    def test_each_hook_has_its_caller(self):
        for callee, want in self.CALLS.items():
            with self.subTest(callee):
                self.assertEqual(callers(callee), want)

    def test_the_organizations_quarter_steps_its_locals(self):
        w = World()
        a = w.local("A", 30)
        run = runner(w)
        run.run("te_pa_org_quarter = yes", w.mv)
        self.assertEqual((a.vars.get(st("ceil")), w.mv.vars.get("te_pa_lc_n")), (70.0, 1.0))
        # frozen by its movement's uprising: no step
        w = World()
        a = w.local("A", 30)
        w.mv.vars["te_pa_org_cw"] = 1.0
        runner(w).run("te_pa_org_quarter = yes", w.mv)
        self.assertNotIn(st("ceil"), a.vars)

    def test_the_organizations_buying_buys_its_locals_points(self):
        w = World()
        a = w.local("A", 30)
        run = runner(w)
        run.run("te_pa_org_quarter = yes", w.mv)
        w.mv.vars.update({"te_pa_st_budget": 1000.0, "te_pa_st_reserve": 0.0})
        run.run("te_pa_org_buy = { N = 2 }", w.mv)
        self.assertEqual(a.vars[st("str")], 32.0)

    def test_a_stage_change_saves_each_locals_multiplier_again(self):
        w = World()
        a = w.local("A", 40, mult=0.9)                       # a stale multiplier, as a local could carry
        w.mv.vars["te_pa_lc_n"] = 1.0
        runner(w).run("te_pa_org_stage_set = { TO = 2 WHY = 1 }", w.mv)
        self.assertEqual(a.vars[st("mult")], 0.4)

    def test_the_state_pulse_applies_the_modifier(self):
        w = World()
        a = w.local("A", 40, mult=0.4)
        run = runner(w)
        run.triggers = dict(run.triggers, te_pa_on=[("always", "=", "yes")])     # the rule on (a game rule's read)
        state_pulse(run, a)
        self.assertEqual(mods(a), [(MOD, 0.4)])

    def test_the_turn_fades_its_locals_pressure(self):
        w = World()
        a = w.local("A", 50, rv=12)
        w.mv.vars["te_pa_lc_n"] = 1.0
        runner(w).run("te_pa_org_turn = yes", w.mv)
        self.assertEqual(a.vars[st("rv")], 7.0)

    def test_the_quarter_prunes_a_deleted_state(self):
        w = World()
        a = w.local("A", 40)
        b = w.local("B", 30)
        b.alive = False
        run = runner(w)
        run.visit_dead = True
        run.run("te_pa_org_quarter = yes", w.mv)
        self.assertEqual(w.home.lists["te_pa_lc_states"], [a])


class StandInTest(unittest.TestCase):
    """The request is keyed by archetype: slice D's Reform league, hosted, holds locals and may be asked for one (its
    line in LC_ARCHETYPES, the owner's § 9 decision 13), each of its types with its own movement's attraction modifier
    registered, but for the minority rights league (LC_NO_LOCALS); and a Vanguard type, given locals, never gets the
    request."""

    def test_the_league_holds_locals_and_a_vanguard_type_no_request(self):
        import test_private_actors_trust as trust      # its plan, built once a process (the mod's state, loaded)
        gen = trust.gen
        cfg = gen.cfg
        plan = trust.plan()
        self.assertIn("reform", cfg.LC_ARCHETYPES)
        leagues = [m for m in cfg.MA_HOSTED if cfg.ORG_ARCHETYPE.get(m) and cfg.ORG_ARCHETYPE[m][0] == "reform"]
        self.assertEqual(sorted(leagues), sorted(cfg.ORG_REFORM_D))
        triggers = gen.render_lc_triggers(plan)
        modifiers = gen.render_lc_modifiers(plan)
        # the minority rights league holds none (LC_NO_LOCALS: its movement's attraction acts by kind of people)
        self.assertEqual(cfg.LC_NO_LOCALS, ("movement_minority_rights",))
        for league in cfg.LC_NO_LOCALS:
            self.assertNotIn(league, gen.lc_keys(plan))
            self.assertNotIn(f"te_pa_local_{league} = {{", modifiers)
        for league in [m for m in leagues if m not in cfg.LC_NO_LOCALS]:
            with self.subTest(league=league):
                self.assertIn(league, gen.lc_keys(plan))
                self.assertIn(league, gen.lc_request_keys(plan))
                self.assertIn(f"is_political_movement_type = {league}", triggers)
                # the request is barred by its own local in the state, not by the Union's
                self.assertIn(f"scope:te_pa_lc_rq_st = {{ NOT = {{ has_variable = te_pa_st_lc_{league}_str }} }}",
                              triggers)
                self.assertIn(f"te_pa_local_{league} = {{", modifiers)
                # its movement's own attraction, a registered type (slice D registers the environmental and
                # technocratic movements': the generator refuses a local whose modifier would support nothing)
                self.assertIn(gen.MOVEMENT_SUPPORT.format(league), plan.registered)
        vanguard = next(m for m in cfg.MA_HOSTED if m in cfg.ORG_ARCHETYPE and cfg.ORG_ARCHETYPE[m][0] == "vanguard")
        self.assertNotIn(vanguard, gen.lc_keys(plan))
        saved = cfg.LC_ARCHETYPES
        try:
            cfg.LC_ARCHETYPES = (*cfg.LC_ARCHETYPES, "vanguard")
            self.assertIn(vanguard, gen.lc_keys(plan))
            self.assertNotIn(vanguard, gen.lc_request_keys(plan))
        finally:
            cfg.LC_ARCHETYPES = saved


if __name__ == "__main__":
    unittest.main()
