"""Space fleets' battles settled on contact (2026-11-25 design § 2,
docs/superpowers/specs/2026-11-25-space-fleet-clock-and-battles-design.md), run
from the script files as they are.

_FxWorld is test_space_fleets._Fx with countries: every_in_global_list and
any_in_global_list over a list of them, has_war_with = prev, this = scope:,
is_player, a while with the engine's 1,000-pass stop, the mod's own square
root (te_set_sqrt and te_sqrt's table), and stand-ins for what reads the map
(buildings, colonies, docks, the legs' tables), each named in its fixture. The
arithmetic is the engine's fixed point, cut toward zero, as _Fx's.
"""

from __future__ import annotations

import re
import unittest
from contextlib import contextmanager
from decimal import Decimal

from test_space_fleets import (COLONY_SHIP_EFFECTS, COMBAT_EFFECTS, ROOT, _Fx, _FX_SCALE, _fx_top_raw, _fxn, _raw)

PERS_EFFECTS = ROOT / "common/scripted_effects/sr_space_forces_effects.txt"
MATH_EFFECTS = ROOT / "common/scripted_effects/te_math_effects.txt"
MATH_VALUES = ROOT / "common/script_values/te_math_generated.txt"
CODE = {"earth": 1, "venus": 2, "mars": 3}


class _FxWorld(_Fx):
    STUBS = ("sr_loc_rebuild",)
    _math = None

    def __init__(self, tags, wars=(), players=(), values=None, triggers=None):
        super().__init__()
        if _FxWorld._math is None:
            from test_space_fleets import _fx_parse, _fx_tokens
            _FxWorld._math = ({k: _fx_parse(_fx_tokens(v))[0] for k, v in _fx_top_raw(_raw(MATH_VALUES)).items()},
                              _fx_top_raw(_raw(MATH_EFFECTS)))
        self.values = {**self.values, **_FxWorld._math[0]}
        self.effects = {**self.effects, **_fx_top_raw(_raw(COMBAT_EFFECTS)), **_fx_top_raw(_raw(PERS_EFFECTS)),
                        **_fx_top_raw(_raw(COLONY_SHIP_EFFECTS)), **_FxWorld._math[1]}
        self.tags = list(tags)
        self.world = {t: {} for t in self.tags}
        self.stack = []
        self.wars = {frozenset(w) for w in wars}
        self.players = set(players)
        # What reads the map, per country: (pattern, fn(tag, name)).
        self.ov_values = [(r"sr_fleet_quality|sr_fleet_readiness|sr_pers_share_value", lambda t, n: 1),
                          (r"sr_pers_per_point", lambda t, n: 100),
                          (r"te_history_month_index", lambda t, n: 25000)]
        self.ov_values = list((values or {}).items()) + self.ov_values + [(r"sr_fl_\d_leg_quarters_\w+", lambda t, n: 5)]
        # Unless a test says otherwise: no colony, dock or hostile world, no
        # battlestation or battery, and no leg a fleet may take.
        self.ov_triggers = [(r"sr_loc_held_\w+|sr_loc_port_\w+|sr_fl_\d_has_hostile_world|sr_battlestation_held|sr_has_battery"
                             r"|sr_fl_\d_may_depart_\w+|has_building|sr_fl_ai_earth_threatened", lambda t, n: False),
                            # A Space Command, unless a test says otherwise.
                            (r"sr_sc_operational", lambda t, n: True)]
        self.ov_triggers = list((triggers or {}).items()) + self.ov_triggers
        self.vars = {}
        self.events, self.dispatched, self.debris = [], [], []
        self.global_values = {}
        self.saved = {}
        # random = { chance = X ... }: each chance rolled, in percent, and the
        # roll's outcome (fn(chance) -> bool; by default it fails). A hull's roll
        # in a battle's cut (sr_fl_cut_role) apart: hull_rolls and hull_roll.
        self.rolls = []
        self.roll = lambda chance: False
        self.hull_rolls = []
        self.hull_roll = lambda chance: False

    # -- fixtures --------------------------------------------------------------
    def fleet(self, tag, n, loc, drive=1, posture=1, avoid=False, stance=None, pursue=False, **roles):
        """Slot n of tag at loc, each role (now, full) or now; its stance 1 to 4
        (avoid=True is 1, Avoid; none is Engage); pursue=True its Pursue order
        on (§ 6; off, a new fleet's, unless set)."""
        v = self.world[tag]
        v[f"sr_fl_{n}_loc"] = _fxn(CODE[loc])
        total = 0
        for k, x in roles.items():
            now, full = x if isinstance(x, tuple) else (x, x)
            v[f"sr_fl_{n}_{k}"], v[f"sr_fl_{n}_{k}_full"] = _fxn(now), _fxn(full)
            total += now
        v[f"sr_fl_{n}_drive"] = _fxn(drive)
        v[f"sr_fl_{n}_posture"] = _fxn(posture)
        if avoid or stance:
            v[f"sr_fl_{n}_stance"] = _fxn(stance or 1)
        if pursue:
            v[f"sr_fl_{n}_pursue"] = _FX_SCALE   # value = yes
        # What sr_loc_rebuild sets (stubbed): the country's strength there.
        v[f"sr_fl_at_{loc}"] = v.get(f"sr_fl_at_{loc}", 0) + _fxn(total)

    def colony_alone(self, tag, n, loc, colony, drive=1, site=None):
        """Slot n of tag at loc, a fleet of colony ships alone (no strength),
        carrying `colony` colony ship strength: in no location record but its
        own (sr_fl_cf_at_<loc>, sr_fl_note_at)."""
        v = self.world[tag]
        v[f"sr_fl_{n}_loc"] = _fxn(CODE[loc])
        v[f"sr_fl_{n}_drive"] = _fxn(drive)
        v[f"sr_fl_{n}_posture"] = _fxn(1)
        v[f"sr_fl_{n}_colony_strength"] = _fxn(colony)
        if site is not None:
            v[f"sr_fl_{n}_colony_site"] = _fxn(site)
        # Its record, as the location rebuild writes it (the generated
        # sr_fl_note_at, run: Stage 2's review, finding 1).
        with self._in(tag):
            self.run([("sr_fl_note_at", "=", [("N", "=", str(n))])])

    def strength(self, tag, n):
        with self._in(tag):
            return Decimal(self.num(f"sr_fl_{n}_strength")) / _FX_SCALE

    def var(self, tag, name):
        x = self.world[tag].get(name)
        return None if x is None else Decimal(x) / _FX_SCALE

    def battle(self, loc):
        self.locals = {}
        self.run([("sr_battle_at", "=", [("LOC", "=", loc), ("CODE", "=", str(CODE[loc]))])])

    # -- the engine, with countries -------------------------------------------
    @contextmanager
    def _in(self, tag):
        saved = self.vars
        self.stack.append(tag)
        self.vars = self.world[tag]
        try:
            yield
        finally:
            self.stack.pop()
            self.vars = saved

    def _here(self):
        return self.stack[-1] if self.stack else None

    def num(self, v):
        if isinstance(v, str):
            for pat, fn in self.ov_values:
                if re.fullmatch(pat, v):
                    return _fxn(fn(self._here(), v))
        return super().num(v)

    def calc(self, block, acc=0):
        out = []
        for item in block:
            key, _, v = item
            if key == "every_in_global_list":
                if out:
                    acc, out = super().calc(out, acc), []
                lim = next((x for k, _, x in v if k == "limit"), [])
                body = [e for e in v if e[0] not in ("variable", "limit")]
                for t in self.tags:
                    with self._in(t):
                        if self.test(lim):
                            acc = self.calc(body, acc)
            else:
                out.append(item)
        return super().calc(out, acc) if out else acc

    def cond(self, key, op, v):
        for pat, fn in self.ov_triggers:
            if re.fullmatch(pat, key):
                got = fn(self._here(), key)
                return got == (v == "yes") if v in ("yes", "no") else got
        if key == "has_war_with":
            other = self.saved[v[len("scope:"):]] if v.startswith("scope:") else self.stack[-2]
            assert v == "prev" or v.startswith("scope:"), v
            return frozenset((self.stack[-1], other)) in self.wars
        if key == "is_country_alive":
            return v == "yes"
        if key == "is_at_war":
            return any(self._here() in w for w in self.wars) == (v == "yes")
        if key == "has_global_variable_list":
            return v == "sr_fleet_powers"
        if key == "hidden_trigger":
            return self.test(v)
        if key == "this":
            assert v.startswith("scope:"), v
            return self._here() == self.saved[v[len("scope:"):]]
        if key == "is_player":
            return (self._here() in self.players) == (v == "yes")
        if key == "has_local_variable":
            return v in self.locals
        if key == "any_in_global_list":
            lim = [e for e in v if e[0] != "variable"]
            for t in self.tags:
                with self._in(t):
                    if self.test(lim):
                        return True
            return False
        return super().cond(key, op, v)

    def run(self, block):
        taken = False
        for key, op, v in block:
            if key in ("if", "else_if", "else"):
                taken = False if key == "if" else taken
                if taken or (key != "else" and not self.test(next(x for k, _, x in v if k == "limit"))):
                    continue
                taken = True
                self.run([e for e in v if e[0] != "limit"])
            elif key == "every_in_global_list":
                lim = next((x for k, _, x in v if k == "limit"), [])
                body = [e for e in v if e[0] not in ("variable", "limit")]
                for t in self.tags:
                    with self._in(t):
                        if self.test(lim):
                            self.run(body)
            elif key == "while":
                lim = next(x for k, _, x in v if k == "limit")
                body = [e for e in v if e[0] != "limit"]
                passes = 0
                while self.test(lim):
                    passes += 1
                    assert passes <= 1000, "the engine stops a while at 1,000 passes"
                    self.run(body)
            elif key == "trigger_event":
                self.events.append((self._here(), dict((k, x) for k, _, x in v)))
            elif key == "random":
                chance = Decimal(self.num(next(x for k, _, x in v if k == "chance"))) / _FX_SCALE
                body = [e for e in v if e[0] != "chance"]
                hull = body == [("change_local_variable", "=", [("name", "=", "sr_fl_gone"), ("add", "=", "1")])]
                (self.hull_rolls if hull else self.rolls).append(chance)
                if (self.hull_roll if hull else self.roll)(chance):
                    self.run(body)
            elif key == "sr_fl_dispatch":
                self.dispatched.append((self._here(), dict((k, x) for k, _, x in v)))
            elif key in ("save_temporary_scope_as", "save_scope_as"):
                self.saved[v] = self._here()
            elif key == "set_variable" and str(dict((k, x) for k, _, x in v)["value"]).startswith("scope:"):
                d = {k: x for k, _, x in v}
                self.vars[d["name"]] = self.saved[d["value"][len("scope:"):]]
            elif key == "te_debris_add":
                self.debris.append({k: self.num(x) for k, _, x in v})
            elif key == "set_global_variable":
                d = {k: x for k, _, x in v}
                self.globals.add(d["name"])
                self.global_values[d["name"]] = self.num(d["value"])
            elif key == "debug_log":
                self.logs.append((v, dict(self.global_values)))
            else:
                super().run([(key, op, v)])


def _two(**kw):
    """Two countries at war, A and B."""
    return _FxWorld(("A", "B"), wars=[("A", "B")], **kw)


def _always(*tags_names):
    """A trigger stand-in that holds for these (tag, name pattern) pairs."""
    return lambda t, n: any(t == tag and re.fullmatch(pat, n) for tag, pat in tags_names)


class EvenFightTest(unittest.TestCase):
    """Two equal fleets at Mars, both engaging: the square law in steps of
    sr_bt_k until each has lost half of what it brought (§ 2.4, an even fight
    breaks in about 14 steps), within the tick."""

    def setUp(self):
        self.w = _two(values={r"sr_fl_\d_leg_quarters_\w+": lambda t, n: 5},
                      triggers={r"sr_fl_\d_may_depart_earth": lambda t, n: True})
        self.w.fleet("A", 1, "mars", war=100)
        self.w.fleet("B", 1, "mars", posture=2, war=100)
        self.w.battle("mars")

    def test_both_break_at_half_in_about_fourteen_steps(self):
        for tag in "AB":
            with self.subTest(country=tag):
                self.assertLessEqual(self.w.strength(tag, 1), 50)
                self.assertGreater(self.w.strength(tag, 1), 40)
        self.assertGreaterEqual(self.w.locals["sr_bt_steps"], _fxn(12))
        self.assertLessEqual(self.w.locals["sr_bt_steps"], _fxn(16))

    def test_each_broken_fleet_leaves_for_the_nearest_dock(self):
        self.assertEqual(sorted((t, d["N"], d["LOC"]) for t, d in self.w.dispatched), [("A", "1", "earth"), ("B", "1", "earth")])

    def test_the_battle_figures_are_cleared(self):
        for tag in "AB":
            left = [k for k in self.w.world[tag] if "_bt_" in k or k.startswith("sr_bt_")]
            self.assertEqual(left, [], tag)

    def test_war_support_and_the_stamp(self):
        for tag in "AB":
            # Equal shares lost: neither's is larger, so each reads it lost.
            self.assertEqual(self.w.var(tag, "sr_ws_battle"), Decimal("-0.1"))
        self.assertIn("sr_loc_battle_mars", self.w.globals)
        self.assertEqual(self.w.debris, [])   # debris only at Earth

    def test_the_self_check_logs_ok(self):
        self.assertIn("sr_bt_ok_logged", self.w.globals)
        self.assertTrue(any("TE_SELF_CHECK OK fleet_battle" in line for line, _ in self.w.logs))


class UnevenFightTest(unittest.TestCase):
    """2:1: the weaker breaks, the stronger stays and pays about a tenth (§ 3).
    Players both, so each keeps Engage (an AI's loser would avoid, § 5.1)."""

    def test_two_to_one(self):
        w = _two(players=["A", "B"], values={r"sr_fl_\d_leg_quarters_\w+": lambda t, n: 5},
                 triggers={r"sr_fl_\d_may_depart_earth": lambda t, n: True})
        w.fleet("A", 1, "mars", war=200)
        w.fleet("B", 1, "mars", posture=2, war=100)
        w.battle("mars")
        self.assertLessEqual(w.strength("B", 1), 50)
        # About a tenth (§ 3): the continuous square law's 9.9%, 11.4% in steps of 0.05.
        self.assertGreater(w.strength("A", 1), 176)
        self.assertEqual([(t, d["N"]) for t, d in w.dispatched], [("B", "1")])
        self.assertEqual(w.var("A", "sr_ws_battle"), Decimal("0.1"))
        self.assertEqual(w.var("B", "sr_ws_battle"), Decimal("-0.1"))

    def test_the_square_law_shares_fire_by_strength(self):
        """A against B and C, its allies' enemies but not at war with each
        other: A's fire splits between them by strength, theirs all on A."""
        w = _FxWorld(("A", "B", "C"), wars=[("A", "B"), ("A", "C")])
        w.fleet("A", 1, "mars", war=100)
        w.fleet("B", 1, "mars", posture=2, war=60)
        w.fleet("C", 1, "mars", posture=2, war=20)
        # One step by hand: the setup and the first step of sr_battle_run.
        w.locals = {}
        w.run([("set_local_variable", "=", [("name", "=", "sr_cb_code"), ("value", "=", "3")])])
        for t in "ABC":
            with w._in(t):
                w.run(_parse("set_variable = { name = sr_bt_before value = 0 } set_variable = { name = sr_bt_lost value = 0 } "
                             "set_variable = { name = sr_bt_dead value = 0 } set_variable = { name = sr_bt_present value = yes } "
                             "set_local_variable = { name = sr_bt_held value = 0 } set_local_variable = { name = sr_bt_units value = 0 } "
                             "sr_fl_bt_setup_at = { N = 1 } set_variable = { name = sr_bt_s value = 0 } "
                             "set_variable = { name = sr_bt_f value = 0 } set_variable = { name = sr_bt_qr value = 1 } "
                             "sr_fl_bt_ready_at = { N = 1 }"))
        w.run(_parse("set_local_variable = { name = sr_bt_steps value = 0 } set_local_variable = { name = sr_bt_debris value = 0 } "
                     "set_local_variable = { name = sr_bt_ends value = 0 } set_local_variable = { name = sr_bt_battle value = 0 } "
                     "sr_bt_step = yes"))
        k = Decimal("0.05")
        # A: 100 x k x (60/100 + 20/100) = 4; B: 60 x k x 100/80 = 3.75; C: 20 x k x 100/80 = 1.25.
        self.assertEqual(w.strength("A", 1), 100 - 100 * k * Decimal("0.8"))
        self.assertEqual(w.strength("B", 1), 60 - 60 * k * Decimal("1.25"))
        self.assertEqual(w.strength("C", 1), 20 - 20 * k * Decimal("1.25"))
        # A's fire dealt out exactly: B's and C's losses sum to k x its fire.
        self.assertEqual(80 - w.strength("B", 1) - w.strength("C", 1), 100 * k)


class WhoFightsTest(unittest.TestCase):
    """§ 2.3: both engage, they fight; neither, no battle; one engages: it
    catches the other if at least as fast, or if the other is tied there."""

    def _run(self, a_drive=1, b_drive=1, b_avoid=False, a_avoid=False, b_posture=2, held_b=False, hostile_world_b=False):
        triggers = {}
        if held_b:
            triggers[r"sr_loc_held_mars"] = _always(("B", r"sr_loc_held_mars"))
        if hostile_world_b:
            triggers[r"sr_fl_1_has_hostile_world"] = _always(("B", r"sr_fl_1_has_hostile_world"))
        # Players: an AI would set its own Engage or Avoid (AiTest).
        w = _two(players=["A", "B"], triggers=triggers)
        w.fleet("A", 1, "mars", drive=a_drive, avoid=a_avoid, war=100)
        w.fleet("B", 1, "mars", drive=b_drive, posture=b_posture, avoid=b_avoid, war=100)
        w.battle("mars")
        return w.strength("A", 1) < 100 or w.strength("B", 1) < 100

    def test_the_rule(self):
        cases = {
            "both engage": (dict(), True),
            "neither engages": (dict(a_avoid=True, b_avoid=True), False),
            "a faster avoider gets away": (dict(a_drive=1, b_drive=2, b_avoid=True), False),
            "an avoider no faster is caught": (dict(a_drive=2, b_drive=2, b_avoid=True), True),
            "a slower avoider is caught": (dict(a_drive=2, b_drive=1, b_avoid=True), True),
            "an avoider tied by its colony is caught": (dict(a_drive=1, b_drive=3, b_avoid=True, held_b=True), True),
            "an avoider closing in is caught": (dict(a_drive=1, b_drive=3, b_avoid=True, b_posture=3), True),
            "an avoider interdicting is caught": (dict(a_drive=1, b_drive=3, b_avoid=True, b_posture=4), True),
            "an avoider blockading is caught": (dict(a_drive=1, b_drive=3, b_avoid=True, hostile_world_b=True), True),
            "an avoider standing off elsewhere gets away": (dict(a_drive=1, b_drive=3, b_avoid=True), False),
        }
        for name, (kw, fights) in cases.items():
            with self.subTest(case=name):
                self.assertEqual(self._run(**kw), fights)

    def test_rapid_response_alone_is_faster_than_its_drive_s_other_fleets(self):
        # Both torch (2); B all rapid response: pace 2.5 (its drive and half a level, since
        # 2026-12-05: its own drive at twice the delta-V), so it slips A.
        w = _two(players=["A", "B"])
        w.fleet("A", 1, "mars", drive=2, war=100)
        w.fleet("B", 1, "mars", drive=2, avoid=True, rapid=100)
        w.battle("mars")
        self.assertEqual(w.strength("B", 1), 100)

    def test_rapid_response_alone_is_slower_than_the_next_drive(self):
        # A torch (2) with Pursue on, B fusion (1) all rapid response: pace 1.5, so when B breaks, A
        # is strictly faster and runs it down. Until 2026-12-05 B flew a drive ahead (pace 2, tied
        # with A) and got away.
        w = _two(players=["A", "B"])
        w.fleet("A", 1, "mars", drive=2, pursue=True, war=400)
        w.fleet("B", 1, "mars", drive=1, posture=2, rapid=100)
        w.battle("mars")
        self.assertLess(w.strength("B", 1), Decimal("0.05"))


class EarthTest(unittest.TestCase):
    """At Earth everyone is tied; the Orbital Battlestation fights for its
    owner and never breaks; the batteries fire once a tick before the battle."""

    def test_the_battlestation_fights_until_its_strength_is_gone_and_never_breaks(self):
        w = _two(values={r"sr_battlestation_fire": lambda t, n: 50, r"sr_battlestation_full": lambda t, n: 100},
                 triggers={r"sr_battlestation_held": _always(("A", r"sr_battlestation_held"))})
        w.world["A"]["sr_battlestation_strength"] = _fxn(100)
        w.fleet("B", 1, "earth", avoid=True, war=100)
        w.battle("earth")
        # B, at Earth and avoiding, is caught all the same, and breaks.
        self.assertLessEqual(w.strength("B", 1), 50)
        self.assertLess(w.var("A", "sr_battlestation_strength"), 100)
        self.assertGreater(w.var("A", "sr_battlestation_strength"), 0)
        # B was at Earth, a dock: it stays.
        self.assertEqual(w.dispatched, [])
        # Debris at Earth from every point lost.
        self.assertEqual(len(w.debris), 1)

    def test_the_batteries_fire_a_quarter_of_a_month_s(self):
        w = _two(values={r"sr_battery_fire": lambda t, n: 100, r"sr_battery_fire_kinetic": lambda t, n: 40},
                 triggers={r"sr_has_battery": _always(("A", r"sr_has_battery"))})
        w.fleet("B", 1, "earth", war=60)
        w.fleet("B", 2, "earth", war=40)
        w.battle("earth")
        # 100 x 0.1 x 0.25 = 2.5, shared 60:40; no fleet of A's, so no battle.
        self.assertEqual(w.strength("B", 1), Decimal("58.5"))
        self.assertEqual(w.strength("B", 2), Decimal("39"))
        self.assertEqual(w.locals["sr_bt_battle"], 0)
        # Kinetic debris: 40 x 0.25 x sr_battery_debris_low.
        self.assertIn({"LOW": _fxn("0.2"), "HIGH": 0}, w.debris)
        self.assertEqual(w.var("A", "sr_ws_battle"), Decimal("0.1"))

    def test_a_player_hit_by_the_batteries_alone_is_told_once_a_month(self):
        w = _two(players=["B"], values={r"sr_battery_fire": lambda t, n: 100, r"sr_battery_fire_kinetic": lambda t, n: 0},
                 triggers={r"sr_has_battery": _always(("A", r"sr_has_battery"))})
        w.fleet("B", 1, "earth", war=100)
        w.battle("earth")
        self.assertEqual([t for t, e in w.events], ["B"])
        self.assertIn("sr_battle_report_wait", w.world["B"])
        w.battle("earth")
        self.assertEqual([t for t, e in w.events], ["B"])


class AiTest(unittest.TestCase):
    """§ 2.7: an AI engages where its strength x fire is at least the enemy's."""

    def test_the_weaker_ai_avoids_and_the_stronger_engages(self):
        w = _two(players=[])
        w.fleet("A", 1, "mars", drive=2, war=100)
        w.fleet("B", 1, "mars", drive=1, war=60)
        w.battle("mars")
        # B, weaker, avoids, but A is faster: caught, and as an avoider it
        # breaks off at a quarter lost (§ 5.1). A engages.
        self.assertNotIn("sr_fl_1_stance", w.world["A"])
        self.assertEqual(w.var("B", "sr_fl_1_stance"), 1)
        self.assertLessEqual(w.strength("B", 1), 45)
        self.assertGreater(w.strength("B", 1), 40)

    def test_a_player_s_setting_is_its_own(self):
        w = _two(players=["B"])
        w.fleet("A", 1, "mars", war=100)
        w.fleet("B", 1, "mars", war=10)
        w.battle("mars")
        self.assertNotIn("sr_fl_1_stance", w.world["B"])


class AiDefendTest(unittest.TestCase):
    """§ 2.7: sr_fl_ai_defend_location (LOC, CODE) on the win test. B's 100
    warships are bound for Mars, where A holds a colony; A's free fleets at
    Earth can reach it."""

    def _defend(self, *ours, at_mars=0, earth_threat=False):
        w = _two(triggers={r"sr_fl_ai_threatened_mars": lambda t, n: True, r"sr_icpt_interdicts_at": lambda t, n: False,
                           r"sr_fl_ai_earth_threatened": lambda t, n: earth_threat})
        # A slot's gates hold for a fleet at Earth (as may_depart's own has_variable does).
        w.ov_triggers.insert(0, (r"sr_fl_\d_ai_free|sr_fl_\d_ai_reaches_mars|sr_fl_\d_may_depart_mars",
                                 lambda t, n: w.world[t].get(f"sr_fl_{n[6]}_loc") == _fxn(CODE["earth"])))
        w.fleet("B", 1, "mars", war=100)
        del w.world["B"]["sr_fl_1_loc"]
        w.world["B"]["sr_fl_1_dest"] = _fxn(CODE["mars"])
        for n, strength in enumerate(ours, 1):
            w.fleet("A", n, "earth", war=strength)
        if at_mars:
            w.fleet("A", len(ours) + 1, "mars", war=at_mars)
        with w._in("A"):
            w.locals = {}
            w.run(_parse(f"sr_fl_ai_defend_location = {{ LOC = mars CODE = {CODE['mars']} }}"))
        return sorted(int(d["N"]) for t, d in w.dispatched)

    def test_the_strongest_alone_if_it_wins(self):
        self.assertEqual(self._defend(150, 60), [1])

    def test_together_if_only_together_they_win(self):
        self.assertEqual(self._defend(60, 60), [1, 2])

    def test_none_if_even_together_they_lose(self):
        self.assertEqual(self._defend(40, 40), [])

    def test_nothing_while_already_winning(self):
        self.assertEqual(self._defend(150, at_mars=120), [])

    def test_strongest_first_only_as_many_as_win(self):
        # 60 alone loses to 100; 60 and 50 win; 40 stays.
        self.assertEqual(self._defend(60, 50, 40), [1, 2])

    def test_fleets_at_earth_stay_while_earth_is_threatened(self):
        self.assertEqual(self._defend(150, 60, earth_threat=True), [])

    def test_more_when_ours_there_would_lose(self):
        # 50 there and 60 free: 110 against 100.
        self.assertEqual(self._defend(60, at_mars=50), [1])


class ReviewFixesTest(unittest.TestCase):
    """The review of #2069."""

    def test_battlestations_alone_exchange_a_quarter_month_s_fire_once_a_tick(self):
        bs = {r"sr_battlestation_fire": lambda t, n: 50, r"sr_battlestation_full": lambda t, n: 125}
        w = _two(values=bs, triggers={r"sr_battlestation_held": lambda t, n: True})
        for tag in "AB":
            w.world[tag]["sr_battlestation_strength"] = _fxn(125)
        w.battle("earth")
        self.assertEqual(w.locals["sr_bt_steps"], _fxn(1))
        # The other's 50 fire x 0.1 x 0.25: a quarter of a month's, as the
        # batteries', not sixty steps (which left each at 5.76).
        for tag in "AB":
            self.assertEqual(w.var(tag, "sr_battlestation_strength"), Decimal("123.75"))
        self.assertNotIn("sr_bt_broken_logged", w.globals)
        self.assertNotIn("sr_bt_ok_logged", w.globals)

    def test_a_fleet_destroyed_no_longer_counts_as_paired(self):
        """A fleet destroyed keeps the pair mark of its last step (sr_bt_engaged
        sets it only for a unit still in), so sr_fl_bt_count_at asks it be in:
        otherwise, once every fleet is gone, two battlestations would go on
        exchanging full steps to the ceiling rather than stop (found with § 6,
        2026-12-02; a broken fleet, which kept the mark too, now stays in)."""
        w = _two(players=["A"])
        w.fleet("A", 1, "earth", war=100)
        for still_in, counted in ((True, 1), (False, 0)):
            with self.subTest(still_in=still_in), w._in("A"):
                w.vars["sr_fl_1_bt_p"] = _FX_SCALE
                if still_in:
                    w.vars["sr_fl_1_bt_in"] = _FX_SCALE
                else:
                    w.vars.pop("sr_fl_1_bt_in", None)
                w.locals = {"sr_bt_fleet_pairs": 0}
                w.run(_parse("sr_fl_bt_count_at = { N = 1 }"))
                self.assertEqual(w.locals["sr_bt_fleet_pairs"], _fxn(counted))

    def test_a_fleet_keeps_the_battle_going_beside_a_battlestation(self):
        bs = {r"sr_battlestation_fire": lambda t, n: 50, r"sr_battlestation_full": lambda t, n: 100}
        w = _two(values=bs, triggers={r"sr_battlestation_held": _always(("A", r"sr_battlestation_held"))})
        w.world["A"]["sr_battlestation_strength"] = _fxn(100)
        w.fleet("B", 1, "earth", war=100)
        w.battle("earth")
        self.assertGreater(w.locals["sr_bt_steps"], _fxn(1))
        self.assertLessEqual(w.strength("B", 1), 50)

    def test_every_battle_figure_is_cleared_for_battery_and_battlestation_owners(self):
        bs = {r"sr_battlestation_fire": lambda t, n: 50, r"sr_battlestation_full": lambda t, n: 100,
              r"sr_battery_fire": lambda t, n: 100, r"sr_battery_fire_kinetic": lambda t, n: 0}
        w = _two(values=bs, triggers={r"sr_battlestation_held": _always(("A", r"sr_battlestation_held")),
                                      r"sr_has_battery": _always(("A", r"sr_has_battery"))})
        w.world["A"]["sr_battlestation_strength"] = _fxn(100)
        w.fleet("B", 1, "earth", war=100)
        w.battle("earth")
        for tag in "AB":
            left = [k for k in w.world[tag] if "_bt_" in k or k.startswith("sr_bt_")]
            self.assertEqual(left, [], tag)

    def test_without_a_space_command_an_ai_keeps_its_setting(self):
        w = _two(players=[], triggers={r"sr_sc_operational": _always(("A", r"sr_sc_operational"))})
        w.fleet("A", 1, "mars", war=100)
        w.fleet("B", 1, "mars", war=60)
        w.battle("mars")
        # B, weaker, would avoid; with no Space Command it keeps Engage and fights.
        self.assertNotIn("sr_fl_1_stance", w.world["B"])
        self.assertLessEqual(w.strength("B", 1), 30)

    def test_one_report_a_tick_a_battle_taking_over_the_batteries(self):
        vals = {r"sr_battery_fire": lambda t, n: 100, r"sr_battery_fire_kinetic": lambda t, n: 0}
        w = _two(players=["B"], values=vals, triggers={r"sr_has_battery": _always(("A", r"sr_has_battery"))})
        w.fleet("B", 1, "earth", war=100)
        w.fleet("B", 2, "mars", war=100)
        w.fleet("A", 1, "mars", war=100)
        w.battle("earth")
        w.battle("mars")
        self.assertEqual([t for t, e in w.events], ["B"])
        self.assertEqual(w.var("B", "sr_battle_loc"), CODE["mars"])
        self.assertEqual(w.var("B", "sr_battle_count"), 2)

    def test_the_figures_add_up_until_the_report_opens(self):
        w = _two(players=["A"])
        w.fleet("A", 1, "mars", war=100)
        w.fleet("B", 1, "mars", war=100)
        w.battle("mars")
        first = w.var("A", "sr_battle_lost")
        self.assertEqual(w.events[0][1]["days"], "1")
        # The report opens: it takes the sums, and the next one waits a month.
        for name in [k for k in w.world["A"] if k.startswith("sr_battle_") and k != "sr_battle_report_wait"]:
            del w.world["A"][name]
        w.fleet("A", 2, "venus", war=100)
        w.fleet("B", 2, "venus", war=100)
        w.battle("venus")
        self.assertEqual([e["days"] for _, e in w.events], ["1", "30"])
        second = w.var("A", "sr_battle_lost")
        w.fleet("A", 3, "earth", war=100)
        w.fleet("B", 3, "earth", war=100)
        w.battle("earth")
        self.assertEqual(len(w.events), 2)
        self.assertGreater(first, 0)
        self.assertEqual(w.var("A", "sr_battle_lost"), 2 * second)
        self.assertEqual(w.var("A", "sr_battle_count"), 2)

    def test_an_avoid_fleet_lands_on_station(self):
        from test_space_fleets import _block, _strip
        import gen_space_fleets as gsf
        arrival = _block(_strip(_raw(ROOT / gsf.EFFECTS_OUT)), "sr_fl_arrival_posture_at")
        self.assertRegex(arrival, r"else = \{\s*if = \{ limit = \{ sr_fl_\$N\$_avoiding = yes \} "
                                  r"set_variable = \{ name = sr_fl_\$N\$_posture value = 1 \} \}\s*"
                                  r"else = \{ set_variable = \{ name = sr_fl_\$N\$_posture value = 2 \} \}")


class StanceTest(unittest.TestCase):
    """2026-11-25 design § 5.1: four stances. Avoid and Hit and Run break off at
    a quarter lost, Engage at half, Fight to the Last never; Avoid alone
    doesn't seek the fight. Both sides players, so each keeps its stance."""

    def _fight(self, a, b=3, war_a=100, war_b=100, drive_a=1):
        w = _two(players=["A", "B"], values={r"sr_fl_\d_leg_quarters_\w+": lambda t, n: 5},
                 triggers={r"sr_fl_\d_may_depart_earth": lambda t, n: True})
        w.fleet("A", 1, "mars", drive=drive_a, stance=a, war=war_a)
        w.fleet("B", 1, "mars", posture=2, stance=b, war=war_b)
        w.battle("mars")
        return w

    def test_hit_and_run_breaks_at_a_quarter(self):
        w = self._fight(2)
        self.assertLessEqual(w.strength("A", 1), 75)
        self.assertGreater(w.strength("A", 1), 70)
        # B, at Engage, fought on and didn't break.
        self.assertGreater(w.strength("B", 1), 70)
        self.assertEqual([(t, d["N"]) for t, d in w.dispatched], [("A", "1")])

    def test_avoid_caught_breaks_at_a_quarter(self):
        w = self._fight(1)
        self.assertLessEqual(w.strength("A", 1), 75)
        self.assertGreater(w.strength("A", 1), 70)

    def test_avoid_escapes_a_slower_engager(self):
        w = self._fight(1, drive_a=2)
        self.assertEqual(w.strength("A", 1), 100)
        self.assertEqual(w.strength("B", 1), 100)

    def test_fight_to_the_last_never_breaks(self):
        w = self._fight(4)
        # B breaks at half; A, never breaking, fights it there and stays.
        self.assertLessEqual(w.strength("B", 1), 50)
        self.assertGreater(w.strength("A", 1), 40)
        self.assertEqual([(t, d["N"]) for t, d in w.dispatched], [("B", "1")])

    def test_fight_to_the_last_is_destroyed_rather_than_break(self):
        w = self._fight(4, war_a=40)
        self.assertLess(w.strength("A", 1), Decimal("0.05"))
        self.assertGreater(w.strength("B", 1), 85)
        self.assertEqual(w.dispatched, [])

    def test_two_that_never_break_reach_the_ceiling_quietly(self):
        w = self._fight(4, 4)
        self.assertEqual(w.locals["sr_bt_steps"], _fxn(60))
        self.assertFalse(any("BROKEN" in line for line, _ in w.logs))
        for tag in "AB":
            with self.subTest(country=tag):
                self.assertLess(w.strength(tag, 1), 10)
                self.assertGreater(w.strength(tag, 1), Decimal("0.05"))

    def test_the_card_steps_and_the_page_sets(self):
        w = _two(players=["A"])
        w.fleet("A", 1, "mars", war=100)
        seen = []
        with w._in("A"):
            for _ in range(4):
                self.assertTrue(w.click("sr_fleet_stance_sgui", op=1))
                seen.append(w.vars.get("sr_fl_1_stance"))
            self.assertEqual(seen, [_fxn(4), _fxn(1), _fxn(2), None])
            self.assertTrue(w.click("sr_fleet_set_stance_sgui", op=1, pick=4))
            self.assertEqual(w.vars.get("sr_fl_1_stance"), _fxn(4))
            # The stance in force is lit, not a button.
            self.assertFalse(w.click("sr_fleet_set_stance_sgui", op=1, pick=4))
            self.assertTrue(w.click("sr_fleet_set_stance_sgui", op=1, pick=3))
            self.assertNotIn("sr_fl_1_stance", w.vars)


class RetreatTest(unittest.TestCase):
    """§ 5.2 (owner, 2026-11-25): a fleet broken at a dock leaves for another,
    and stays only where it has none it can reach. B breaks at Mars."""

    def _broken_at_mars(self, port_mars=True, earth_open=True):
        departs = _always(("B", r"sr_fl_1_may_depart_earth")) if earth_open else (lambda t, n: False)
        w = _two(players=["A", "B"], values={r"sr_fl_\d_leg_quarters_\w+": lambda t, n: 5},
                 triggers={r"sr_loc_port_mars": _always(("B", r"sr_loc_port_mars")) if port_mars else (lambda t, n: False),
                           r"sr_fl_\d_may_depart_earth": departs})
        w.fleet("A", 1, "mars", war=200)
        w.fleet("B", 1, "mars", war=100)
        w.battle("mars")
        return [(t, d["N"], d["LOC"]) for t, d in w.dispatched]

    def test_broken_at_its_spaceport_it_goes_home(self):
        self.assertEqual(self._broken_at_mars(), [("B", "1", "earth")])

    def test_broken_at_its_spaceport_with_nowhere_else_it_stays(self):
        self.assertEqual(self._broken_at_mars(earth_open=False), [])

    def test_broken_at_earth_it_leaves_for_a_spaceport(self):
        w = _two(players=["A", "B"], values={r"sr_fl_\d_leg_quarters_\w+": lambda t, n: 5},
                 triggers={r"sr_loc_port_mars": _always(("B", r"sr_loc_port_mars")),
                           r"sr_fl_\d_may_depart_mars": _always(("B", r"sr_fl_1_may_depart_mars"))})
        w.fleet("A", 1, "earth", war=200)
        w.fleet("B", 1, "earth", war=100)
        w.battle("earth")
        self.assertEqual([(t, d["N"], d["LOC"]) for t, d in w.dispatched], [("B", "1", "mars")])

    def test_the_gate_is_where_it_may_depart_for(self):
        from test_space_fleets import _block, _strip
        import gen_space_fleets as gsf
        retreat = _block(_strip(_raw(ROOT / gsf.EFFECTS_OUT)), "sr_fl_retreat_at")
        self.assertIn("limit = { has_variable = sr_fl_$N$_bt_broke }", retreat)
        self.assertNotIn("docked", retreat)
        # may_depart is never where the fleet is, so the dock it is at is out.
        may = _block(_strip(_raw(ROOT / gsf.TRIGGERS_OUT)), "sr_fl_1_may_depart_mars")
        self.assertIn("NOT = { var:sr_fl_1_loc = 3 }", may)


class FriendsTest(unittest.TestCase):
    """§ 5.3: the AI counts its friends' fleets (powers at peace with it at war
    with its enemy) in its win tests. A and C, AIs, are both at war with B."""

    def _world(self, players=()):
        return _FxWorld(("A", "B", "C", "D"), wars=[("A", "B"), ("C", "B")], players=players)

    def test_together_they_engage(self):
        w = self._world(players=["B"])
        w.fleet("A", 1, "mars", war=60)
        w.fleet("C", 1, "mars", war=60)
        w.fleet("B", 1, "mars", war=100)
        w.battle("mars")
        # Each alone loses to B (60 x 60 < 100 x 100); together (120 x 120) they win.
        self.assertNotIn("sr_fl_1_stance", w.world["A"])
        self.assertNotIn("sr_fl_1_stance", w.world["C"])

    def test_the_other_side_sees_them_together(self):
        w = self._world(players=["A", "C"])
        w.fleet("A", 1, "mars", war=60)
        w.fleet("C", 1, "mars", war=60)
        w.fleet("B", 1, "mars", war=100)
        w.battle("mars")
        self.assertEqual(w.var("B", "sr_fl_1_stance"), 1)

    def test_a_power_at_peace_with_all_is_no_friend(self):
        w = self._world(players=["B"])
        w.fleet("A", 1, "mars", war=60)
        w.fleet("D", 1, "mars", war=200)
        w.fleet("B", 1, "mars", war=100)
        w.battle("mars")
        self.assertEqual(w.var("A", "sr_fl_1_stance"), 1)

    def _defend(self, w):
        """A's defence of its Mars colony against B's 100 bound there; A's 150
        free at Earth. The fixtures add the rest."""
        w.ov_triggers.insert(0, (r"sr_fl_ai_threatened_mars", lambda t, n: True))
        w.ov_triggers.insert(0, (r"sr_fl_ai_earth_threatened", lambda t, n: False))
        w.ov_triggers.insert(0, (r"sr_fl_\d_ai_free|sr_fl_\d_ai_reaches_mars|sr_fl_\d_may_depart_mars",
                                 lambda t, n: w.world[t].get(f"sr_fl_{n[6]}_loc") == _fxn(CODE["earth"])))
        w.fleet("B", 1, "mars", war=100)
        del w.world["B"]["sr_fl_1_loc"]
        w.world["B"]["sr_fl_1_dest"] = _fxn(CODE["mars"])
        w.fleet("A", 1, "earth", war=150)
        with w._in("A"):
            w.locals = {}
            w.run(_parse(f"sr_fl_ai_defend_location = {{ LOC = mars CODE = {CODE['mars']} }}"))
        self.assertFalse([t for t in w.tags if "sr_fc_foe" in w.world[t]])
        return w

    def test_an_ally_in_another_war_is_no_friend_there(self):
        # The review of #2073's case: C is at war with E, not with B, whose fleet
        # is the one coming. C's 120 at Mars won't fight it: A defends.
        w = _FxWorld(("A", "B", "C", "E"), wars=[("A", "B"), ("A", "E"), ("C", "E")])
        w.ov_triggers.insert(0, (r"sr_icpt_interdicts_at", lambda t, n: False))
        w.fleet("C", 1, "mars", war=120)
        w.fleet("E", 1, "venus", war=10)
        w = self._defend(w)
        self.assertEqual([(t, d["N"]) for t, d in w.dispatched], [("A", "1")])

    def test_an_interdicting_power_is_never_a_friend_there(self):
        # C is at war with B but interdicts A at Mars: on theirs (100 + 120), not
        # on ours, so A's 150 alone can't win and nothing is sent.
        w = _FxWorld(("A", "B", "C"), wars=[("A", "B"), ("C", "B")])
        w.ov_triggers.insert(0, (r"sr_icpt_interdicts_at", _always(("C", r"sr_icpt_interdicts_at"))))
        w.fleet("C", 1, "mars", war=120)
        w = self._defend(w)
        self.assertEqual(w.locals["sr_fl_ts"], _fxn(220))
        self.assertEqual(w.locals["sr_fl_os"], 0)
        self.assertEqual(w.dispatched, [])

    def test_the_defence_counts_a_friend_there(self):
        w = self._world()
        w.ov_triggers.insert(0, (r"sr_fl_ai_threatened_mars", lambda t, n: True))
        w.ov_triggers.insert(0, (r"sr_icpt_interdicts_at|sr_fl_ai_earth_threatened", lambda t, n: False))
        w.ov_triggers.insert(0, (r"sr_fl_\d_ai_free|sr_fl_\d_ai_reaches_mars|sr_fl_\d_may_depart_mars",
                                 lambda t, n: w.world[t].get(f"sr_fl_{n[6]}_loc") == _fxn(CODE["earth"])))
        w.fleet("B", 1, "mars", war=100)
        del w.world["B"]["sr_fl_1_loc"]
        w.world["B"]["sr_fl_1_dest"] = _fxn(CODE["mars"])
        w.fleet("A", 1, "earth", war=150)
        w.fleet("C", 1, "mars", war=120)
        with w._in("A"):
            w.locals = {}
            w.run(_parse(f"sr_fl_ai_defend_location = {{ LOC = mars CODE = {CODE['mars']} }}"))
        # C's 120 at Mars already beats B's 100: A sends nothing.
        self.assertEqual(w.dispatched, [])


class ForecastTest(unittest.TestCase):
    """§ 5.4: the battle forecast, the square law's ratio of ours to theirs
    (strength x fire) and the winner's loss while the loser loses half."""

    def _judge(self, os_, of, ts, tf):
        w = _two()
        w.locals = {f"sr_fl_{k}": _fxn(x) for k, x in (("os", os_), ("of", of), ("ts", ts), ("tf", tf))}
        with w._in("A"):
            w.run(_parse("sr_fc_judge = yes"))
            self.assertNotIn("sr_fc_rest", w.vars)
        return int(w.locals["sr_fc_tier"] // _FX_SCALE), float(Decimal(w.locals["sr_fc_loss"]) / _FX_SCALE)

    def test_the_tiers_and_the_loss(self):
        for (os_, of, ts, tf), (tier, loss) in (((200, 200, 100, 100), (1, 0.0986)),   # 4:1, the 2:1 fight's 9.9%
                                                 ((150, 100, 100, 100), (2, 0.2929)),   # 1.5: 1 - sqrt(0.5)
                                                 ((100, 50, 100, 100), (3, 0.2094)),    # 0.5: their loss
                                                 ((50, 50, 100, 100), (4, 0.0982)),     # 0.25
                                                 ((0, 0, 100, 100), (4, 0.0)),
                                                 ((100, 100, 0, 0), (0, 0.0))):
            with self.subTest(ours=(os_, of), theirs=(ts, tf)):
                got = self._judge(os_, of, ts, tf)
                self.assertEqual(got[0], tier)
                # te_sqrt's table is good to about 0.004 near 1: half a point of
                # a loss the hover gives in whole percent.
                self.assertAlmostEqual(got[1], loss, delta=0.005)

    def test_the_destination_popup_counts_this_fleet_and_friends(self):
        w = _FxWorld(("A", "B", "C"), wars=[("A", "B"), ("C", "B")])
        w.fleet("A", 1, "earth", war=60)
        w.fleet("C", 1, "mars", war=60)
        w.fleet("B", 1, "mars", war=100)
        with w._in("A"):
            w.locals = {}
            w.scopes = {"op": _fxn(1)}
            w.run(_parse("sr_fl_by_op = { DO = fc_slot }"))
        self.assertEqual(w.var("A", "sr_fc_tier_mars"), 2)   # 120 x 120 against 100 x 100
        self.assertEqual(w.var("A", "sr_fc_os_mars"), 120)
        self.assertEqual(w.var("A", "sr_fc_ts_mars"), 100)
        self.assertEqual(w.var("A", "sr_fc_tier_venus"), 0)
        self.assertNotIn("sr_fc_tier_earth", w.world["A"])

    def test_the_popup_leaves_out_an_ally_in_another_war(self):
        w = _FxWorld(("A", "B", "C", "E"), wars=[("A", "B"), ("A", "E"), ("C", "E")])
        w.fleet("A", 1, "earth", war=60)
        w.fleet("C", 1, "mars", war=60)
        w.fleet("B", 1, "mars", war=100)
        w.fleet("E", 1, "venus", war=10)
        with w._in("A"):
            w.locals = {}
            w.scopes = {"op": _fxn(1)}
            w.run(_parse("sr_fl_by_op = { DO = fc_slot }"))
        self.assertEqual(w.var("A", "sr_fc_os_mars"), 60)
        self.assertEqual(w.var("A", "sr_fc_tier_mars"), 3)
        self.assertFalse([t for t in w.tags if "sr_fc_foe" in w.world[t]])

    def test_battlestations_count_at_earth(self):
        vals = {r"sr_battlestation_full": lambda t, n: 50, r"sr_battlestation_fire": lambda t, n: 50}
        w = _two(values=vals, triggers={r"sr_battlestation_held": _always(("B", r"sr_battlestation_held"))})
        w.fleet("A", 1, "earth", war=60)
        w.fleet("B", 1, "earth", war=10)
        with w._in("A"):
            w.locals = {}
            w.run(_parse("sr_fc_sums_earth = yes"))
        self.assertEqual(w.locals["sr_fl_ts"], _fxn(60))
        self.assertEqual(w.locals["sr_fl_os"], _fxn(60))
        w.world["B"]["sr_battlestation_strength"] = _fxn(20)
        with w._in("A"):
            w.run(_parse("sr_fc_sums_earth = yes"))
        self.assertEqual(w.locals["sr_fl_ts"], _fxn(30))

    def test_the_two_alerts_keep_their_own(self):
        w = _two()
        w.fleet("A", 1, "earth", war=200)
        w.fleet("B", 1, "mars", war=100)
        w.fleet("B", 2, "earth", war=100)
        with w._in("A"):
            w.locals = {}
            w.run(_parse("sr_fc_note_alert = { CODE = 3 WHO = loc }"))
            w.run(_parse("sr_fc_note_alert = { CODE = 1 WHO = earth }"))
            self.assertEqual(w.vars["sr_fc_alert_tier_loc"], _fxn(5))
            self.assertEqual(w.vars["sr_fc_alert_tier_earth"], _fxn(1))
            w.run(_parse("sr_fc_clear_alert = { WHO = earth }"))
            self.assertEqual(w.vars["sr_fc_alert_tier_loc"], _fxn(5))
            self.assertNotIn("sr_fc_alert_tier_earth", w.vars)

    def test_the_alert_with_nothing_of_ours_there(self):
        w = _two()
        w.fleet("B", 1, "mars", war=100)
        with w._in("A"):
            w.locals = {}
            w.run(_parse("sr_fc_note_alert = { CODE = 3 WHO = loc }"))
        self.assertEqual(w.var("A", "sr_fc_alert_tier_loc"), 5)

    def test_the_wiring(self):
        from test_space_fleets import _block, _strip
        events = _strip(_raw(ROOT / "events/space_race_events.txt"))
        loc = _raw(ROOT / "localization/english/te_events_l_english.yml")
        for eid, code, who in (("100", "var:sr_fl_alert_loc", "loc"), ("111", "1", "earth")):
            with self.subTest(event=eid):
                body = _block(events, f"space_race_events.{eid}")
                self.assertIn(f"sr_fc_note_alert = {{ CODE = {code} WHO = {who} }}", body)
                self.assertIn(f"sr_fc_clear_alert = {{ WHO = {who} }}", body)
                desc = next(l for l in loc.split("\n") if l.startswith(f" space_race_events.{eid}.d:"))
                self.assertEqual(len(re.findall(rf"sr_disp_fc_alert_tier_{who}'", desc)), 5)
                self.assertNotIn("sr_disp_fc_alert_tier'", desc)
        rows = _raw(ROOT / "gui/journal_entry_widgets/sr_fleets_generated_rows.gui")
        self.assertIn("GetScriptedGui('sr_fleet_pick_sgui').Execute(", rows)


def _one_step(w, units, broke=()):
    """The setup of sr_battle_run for these (tag, slot) units at Mars, the
    (tag, slot) units in `broke` marked broken as a step's break leaves them,
    then one step (sr_bt_step)."""
    w.locals = {}
    w.run(_parse("set_local_variable = { name = sr_cb_code value = 3 } set_local_variable = { name = sr_bt_steps value = 0 } "
                 "set_local_variable = { name = sr_bt_debris value = 0 } set_local_variable = { name = sr_bt_ends value = 0 } "
                 "set_local_variable = { name = sr_bt_battle value = 0 } set_local_variable = { name = sr_bt_run_down value = 0 }"))
    for t in sorted({t for t, _ in units}):
        with w._in(t):
            w.run(_parse("set_variable = { name = sr_bt_before value = 0 } set_variable = { name = sr_bt_lost value = 0 } "
                         "set_variable = { name = sr_bt_dead value = 0 } set_variable = { name = sr_bt_present value = yes } "
                         "set_local_variable = { name = sr_bt_held value = 0 } set_local_variable = { name = sr_bt_units value = 0 } "
                         "set_variable = { name = sr_bt_s value = 0 } set_variable = { name = sr_bt_f value = 0 } "
                         "set_variable = { name = sr_bt_qr value = 1 }"))
            for tag, n in units:
                if tag == t:
                    w.run(_parse(f"sr_fl_bt_setup_at = {{ N = {n} }} sr_fl_bt_ready_at = {{ N = {n} }}"))
    for t, n in broke:
        w.world[t][f"sr_fl_{n}_bt_broke"] = _FX_SCALE
    w.run(_parse("sr_bt_step = yes"))


class PursuitTest(unittest.TestCase):
    """2026-11-25 design § 6 (the owner, 2026-12-02): a fleet that breaks stays
    in the battle as a target while an enemy fleet with Pursue on, engaging and
    not broken itself, is strictly faster; it fires back at three-quarters; the
    steps go on until it is destroyed, the pursuer breaks or leaves, or the
    ceiling. Players both, unless said, so each keeps its orders."""

    def _fight(self, drive_a=2, drive_b=1, pursue=True, war_a=200, war_b=100, stance_a=None, stance_b=None,
               loc="mars", players=("A", "B")):
        """A against B at loc. B may retreat to Earth from Mars, and from Earth
        to its Spaceport at Mars."""
        if loc == "earth":
            triggers = {r"sr_loc_port_mars": _always(("B", r"sr_loc_port_mars")),
                        r"sr_fl_\d_may_depart_mars": _always(("B", r"sr_fl_1_may_depart_mars"))}
        else:
            triggers = {r"sr_fl_\d_may_depart_earth": _always(("B", r"sr_fl_1_may_depart_earth"))}
        w = _two(players=list(players), values={r"sr_fl_\d_leg_quarters_\w+": lambda t, n: 5}, triggers=triggers)
        w.fleet("A", 1, loc, drive=drive_a, stance=stance_a, pursue=pursue, war=war_a)
        w.fleet("B", 1, loc, drive=drive_b, posture=2, stance=stance_b, war=war_b)
        w.battle(loc)
        return w

    def test_a_faster_pursuer_runs_down_a_broken_fleet(self):
        w = self._fight()
        self.assertLess(w.strength("B", 1), Decimal("0.05"))
        self.assertGreater(w.strength("A", 1), 150)
        self.assertLess(w.locals["sr_bt_steps"], _fxn(60))
        self.assertEqual(w.locals["sr_bt_run_down"], _fxn(1))
        # Destroyed, not broken: no retreat, and the battle's ends count its break once.
        self.assertEqual(w.dispatched, [])
        self.assertEqual(w.locals["sr_bt_ends"], _fxn(1))
        # Counted as destroyed, as today: war support's rout on both sides.
        self.assertEqual(w.var("A", "sr_ws_battle"), Decimal("0.25"))
        self.assertEqual(w.var("B", "sr_ws_battle"), Decimal("-0.25"))
        self.assertIn("sr_bt_pursuit_logged", w.globals)
        self.assertTrue(any("TE_SELF_CHECK OK fleet_pursuit" in line for line, _ in w.logs))
        for tag in "AB":
            left = [k for k in w.world[tag] if "_bt_" in k or k.startswith("sr_bt_")]
            self.assertEqual(left, [], tag)

    def test_pursue_off_lets_it_go(self):
        w = self._fight(pursue=False)
        self.assertLessEqual(w.strength("B", 1), 50)
        self.assertGreater(w.strength("B", 1), 40)
        self.assertEqual([(t, d["N"], d["LOC"]) for t, d in w.dispatched], [("B", "1", "earth")])
        self.assertEqual(w.locals["sr_bt_run_down"], 0)
        self.assertNotIn("sr_bt_pursuit_logged", w.globals)

    def test_a_pursuer_no_faster_can_t_follow(self):
        for drive_a, why in ((1, "equal"), (0, "slower")):
            with self.subTest(pace=why):
                w = self._fight(drive_a=drive_a)
                self.assertGreater(w.strength("B", 1), 40)
                self.assertEqual([(t, d["N"]) for t, d in w.dispatched], [("B", "1")])

    def test_rapid_response_alone_pursues_its_drive_s_other_fleets(self):
        # Both fusion (1); A all rapid response: pace 1.5, so it follows B.
        w = _two(players=["A", "B"])
        w.fleet("A", 1, "mars", drive=1, pursue=True, rapid=400)
        w.fleet("B", 1, "mars", drive=1, posture=2, war=100)
        w.battle("mars")
        self.assertLess(w.strength("B", 1), Decimal("0.05"))

    def test_avoid_never_pursues(self):
        # A1, slow, breaks B; A2, faster, has Pursue on but avoids: B gets away.
        w = _two(players=["A", "B"], values={r"sr_fl_\d_leg_quarters_\w+": lambda t, n: 5},
                 triggers={r"sr_fl_\d_may_depart_earth": _always(("B", r"sr_fl_1_may_depart_earth"))})
        w.fleet("A", 1, "mars", drive=1, war=200)
        w.fleet("A", 2, "mars", drive=3, avoid=True, pursue=True, war=100)
        w.fleet("B", 1, "mars", drive=1, posture=2, war=100)
        w.battle("mars")
        self.assertGreater(w.strength("B", 1), 40)
        self.assertEqual(w.strength("A", 2), 100)
        self.assertEqual([(t, d["N"]) for t, d in w.dispatched], [("B", "1")])

    def test_fight_to_the_last_is_never_pursued(self):
        # It never breaks, so Pursue changes nothing: the same fight either way.
        on = self._fight(stance_b=4)
        off = self._fight(stance_b=4, pursue=False)
        for tag in "AB":
            self.assertEqual(on.strength(tag, 1), off.strength(tag, 1))
        self.assertEqual(on.locals["sr_bt_run_down"], 0)

    def test_at_earth_a_slower_engager_doesn_t_pursue(self):
        # At Earth both are tied, so the battle starts whatever the pace; once B
        # breaks, only a strictly faster pursuer follows it (§ 6, rule 5).
        slow = self._fight(drive_a=1, drive_b=2, loc="earth")
        self.assertGreater(slow.strength("B", 1), 40)
        self.assertEqual([(t, d["N"], d["LOC"]) for t, d in slow.dispatched], [("B", "1", "mars")])
        fast = self._fight(drive_a=2, drive_b=1, loc="earth")
        self.assertLess(fast.strength("B", 1), Decimal("0.05"))
        self.assertEqual(fast.dispatched, [])

    def test_the_pursued_fleet_fires_at_three_quarters_and_the_pursuer_fights_on(self):
        """One step, B1 broken: A's pursuer shares its fire between B1 (pursued)
        and B2 (unbroken) by strength, pairs being per fleet; B1 fires at 0.75."""
        w = _two(players=["A", "B"])
        w.fleet("A", 1, "mars", drive=2, pursue=True, war=100)
        w.fleet("B", 1, "mars", drive=1, posture=2, war=40)
        w.fleet("B", 2, "mars", drive=1, posture=2, war=60)
        _one_step(w, [("A", 1), ("B", 1), ("B", 2)], broke=[("B", 1)])
        k = Decimal("0.05")
        # B1: 40 x k x 100/100; B2: 60 x k x 100/100.
        self.assertEqual(w.strength("B", 1), 40 - 40 * k)
        self.assertEqual(w.strength("B", 2), 60 - 60 * k)
        # A: k x (0.75 x 40 + 60) = 4.5, where at the full rate it would be 5.
        self.assertEqual(w.strength("A", 1), 100 - k * (Decimal("0.75") * 40 + 60))
        self.assertEqual(w.var("B", "sr_fl_1_bt_f"), 30)

    def test_two_broken_fleets_never_fight(self):
        w = _two(players=["A", "B"])
        w.fleet("A", 1, "mars", drive=2, pursue=True, war=100)
        w.fleet("B", 1, "mars", drive=1, posture=2, war=100)
        _one_step(w, [("A", 1), ("B", 1)], broke=[("A", 1), ("B", 1)])
        self.assertEqual(w.locals["sr_bt_pairs"], 0)
        self.assertEqual(w.strength("A", 1), 100)

    def test_the_ai_pursues_on_a_clear_win(self):
        """§ 6, rule 4: an AI with a Space Command sets Pursue on where its side's
        strength x fire is at least sr_fc_clear (3) times the enemy's, and off
        otherwise; whether it can follow is the pace's. B, a player, keeps Engage."""
        cases = {
            # (A's warships, A's drive): (A's Pursue, B run down)
            "R 4, faster": ((200, 2), (True, True)),
            "R 4, no faster": ((200, 1), (True, False)),
            "R 2.25, faster": ((150, 2), (False, False)),
        }
        for name, ((war_a, drive_a), (pursues, run_down)) in cases.items():
            with self.subTest(case=name):
                w = self._fight(drive_a=drive_a, war_a=war_a, pursue=not pursues, players=("B",))
                self.assertEqual("sr_fl_1_pursue" in w.world["A"], pursues)
                self.assertNotIn("sr_fl_1_stance", w.world["A"])   # it engages
                self.assertEqual(w.strength("B", 1) < Decimal("0.05"), run_down)

    def test_without_a_space_command_an_ai_keeps_its_pursue(self):
        # Neither turned on (a clear win, faster) nor off (already on): the order stays as it was.
        for on in (False, True):
            with self.subTest(pursue=on):
                w = _two(players=["B"], triggers={r"sr_sc_operational": lambda t, n: False})
                w.fleet("A", 1, "mars", drive=2, war=200, pursue=on)
                w.fleet("B", 1, "mars", drive=1, posture=2, war=100)
                w.battle("mars")
                self.assertEqual("sr_fl_1_pursue" in w.world["A"], on)
                if on:
                    self.assertLess(w.strength("B", 1), Decimal("0.05"))
                else:
                    self.assertGreater(w.strength("B", 1), 20)

    def test_the_forecast_s_hover_says_a_broken_fleet_can_be_pursued(self):
        """Rule 7: the forecast's arithmetic stays (it reckons the loser's loss at
        a break); its hover says pursuit can cost more."""
        import gen_space_fleets as gsf
        loc = _raw(ROOT / "localization/english/te_journal_entries_l_english.yml")
        self.assertEqual(len(gsf.LOCATIONS), 18)
        for lc in gsf.LOCATIONS:
            with self.subTest(location=lc.key):
                line = next(l for l in loc.split("\n") if l.startswith(f" je_space_race_widget_fc_{lc.key}_tt:"))
                self.assertTrue(line.endswith('\\n$sr_fc_pursuit_note$"'), line[-80:])

    def test_the_toggle(self):
        w = _two(players=["A"])
        w.fleet("A", 1, "mars", war=100)
        with w._in("A"):
            self.assertTrue(w.click("sr_fleet_pursue_sgui", op=1))
            self.assertEqual(w.vars.get("sr_fl_1_pursue"), _FX_SCALE)
            self.assertTrue(w.click("sr_fleet_pursue_sgui", op=1))
            self.assertNotIn("sr_fl_1_pursue", w.vars)
        # Only with a Space Command: without one a fleet keeps what it had.
        w = _two(players=["A"], triggers={r"sr_sc_operational": lambda t, n: False})
        w.fleet("A", 1, "mars", war=100)
        with w._in("A"):
            self.assertFalse(w.click("sr_fleet_pursue_sgui", op=1))
            self.assertNotIn("sr_fl_1_pursue", w.vars)


class PursuitCeilingTest(unittest.TestCase):
    """§ 6: fleet_battle's BROKEN counts a pursued fleet at the fire it fires,
    three-quarters, so a pursuit the ceiling cuts short is BROKEN only where the
    fire is real. A1 (slow, strong) breaks B; A2 (faster, Fight to the Last, so
    left out of the sums, and of assault carriers, whose fire is a quarter of
    their strength) pursues it until the ceiling."""

    def _cut(self, carriers, **b_roles):
        w = _two(players=["A", "B"])
        w.fleet("A", 1, "mars", drive=1, war=3000)
        w.fleet("A", 2, "mars", drive=2, stance=4, pursue=True, carrier=carriers)
        w.fleet("B", 1, "mars", drive=1, posture=2, **b_roles)
        w.battle("mars")
        self.assertEqual(w.locals["sr_bt_steps"], _fxn(60))
        # Broken at half of its 2,000 and pursued since, it is still there.
        self.assertLess(w.strength("B", 1), 900)
        self.assertGreater(w.strength("B", 1), 100)
        self.assertEqual(w.locals["sr_bt_run_down"], 0)
        return w

    def test_a_pursuit_cut_with_reduced_fire_is_no_broken(self):
        # Siege ships fire at half their strength: BROKEN's threshold at the full
        # rate, 0.375 at three-quarters.
        w = self._cut(1000, siege=2000)
        self.assertNotIn("sr_bt_broken_logged", w.globals)

    def test_a_pursuit_cut_with_real_fire_is_broken(self):
        # Warships fire at their strength: 0.75 at three-quarters, still half or more.
        w = self._cut(2000, war=2000)
        self.assertIn("sr_bt_broken_logged", w.globals)


class CeilingTest(unittest.TestCase):
    """Fleets with almost no fire (tenders on tenders) reach the step ceiling
    without settling, and that is no BROKEN: their fire is far below half their
    strength."""

    def test_tenders_reach_the_ceiling_quietly(self):
        w = _two()
        w.fleet("A", 1, "mars", tender=100)
        w.fleet("B", 1, "mars", tender=100)
        w.battle("mars")
        self.assertEqual(w.locals["sr_bt_steps"], _fxn(60))
        self.assertNotIn("sr_bt_broken_logged", w.globals)
        self.assertGreater(w.strength("A", 1), 50)


class WiringTest(unittest.TestCase):
    """§ 2.2: the battle on every tick, after the landings and the location
    records; the siege only on the 1st, after the battle."""

    @classmethod
    def setUpClass(cls):
        from test_space_fleets import FLEET_EFFECTS, _block, _strip
        cls.block = staticmethod(_block)
        cls.fleet = _strip(_raw(FLEET_EFFECTS))
        cls.combat = _strip(_raw(COMBAT_EFFECTS))

    def test_every_tick_fights_after_the_landings(self):
        for name in ("sr_fl_global_month", "sr_fl_tick_step"):
            with self.subTest(step=name):
                body = self.block(self.fleet, name)
                order = ["sr_fl_each_slot = { DO = arrive }", "sr_loc_rebuild = yes", "sr_battle_global_tick = yes",
                         "sr_fl_tick_alerts = yes"]
                idx = [body.index(x) for x in order]
                self.assertEqual(idx, sorted(idx))
        month = self.block(self.fleet, "sr_fl_global_month")
        self.assertLess(month.index("sr_battle_global_tick = yes"), month.index("sr_combat_global_monthly = yes"))
        self.assertNotIn("sr_combat_global_monthly", self.block(self.fleet, "sr_fl_tick_step"))

    def test_every_location_has_its_battle(self):
        tick = self.block(self.combat, "sr_battle_global_tick")
        import gen_space_fleets as gsf
        self.assertEqual(re.findall(r"sr_battle_at = \{ LOC = (\w+) CODE = (\d+) \}", tick),
                         [(lc.key, str(lc.code)) for lc in gsf.LOCATIONS])
        self.assertEqual(len(gsf.LOCATIONS), 18)

    def test_the_siege_has_no_fleet_against_fleet_losses(self):
        at = self.block(self.combat, "sr_combat_at")
        for gone in ("sr_cb_hostile_r", "sr_cb_e1", "sr_cb_l1", "sr_cb_battle_record", "sr_cb_battery_gather", "sr_fleet_k"):
            self.assertNotIn(gone, at)
        self.assertIn("sr_cb_each_world_$LOC$ = { DO = losses }", at)
        self.assertIn("sr_cb_worlds_after_$LOC$ = yes", at)

    def test_the_step_is_bounded(self):
        run = self.block(self.combat, "sr_battle_run")
        self.assertRegex(run, r"while = \{\s*limit = \{\s*local_var:sr_bt_pairs > 0\s*local_var:sr_bt_steps < sr_bt_max_steps")
        values = _raw(ROOT / "common/script_values/sr_fleet_values.txt")
        for name, want in (("sr_bt_k", "0.05"), ("sr_bt_max_steps", "60"), ("sr_bt_break_share", "0.5"),
                           ("sr_battery_tick_share", "0.25"), ("sr_fl_ai_engage_margin", "1")):
            self.assertRegex(values, rf"(?m)^{name} = \{{ value = {re.escape(want)} \}}")

    def test_the_report_is_once_a_month(self):
        record = self.block(self.combat, "sr_bt_record")
        self.assertIn("set_variable = { name = sr_battle_report_wait value = yes days = 31 }", record)
        self.assertIn("set_variable = { name = sr_battle_report_wait value = yes days = 60 }", record)
        self.assertIn("trigger_event = { id = space_race_events.101 days = 30 }", record)
        self.assertIn("trigger_event = { id = space_race_events.101 days = 1 }", record)


def _lost(w, tag, n, aboard, joined=100):
    """The colony ship strength an escort loses (§ 14): the share of the
    strength it joined with that it lost, of its colony ship strength, rounded
    to a whole point."""
    return int((1 - w.strength(tag, n) / joined) * aboard + Decimal("0.5"))


class ColonyShipsInBattleTest(unittest.TestCase):
    """Colony ships design § 3.5, in colony ship strength (§ 14): a fleet
    carrying colony ships loses the same share of its colony ship strength as
    of the strength it joined the battle with, rounded to a whole point, with
    no roll; all of it when it is destroyed (below sr_fl_minimum_strength).
    Players both, so each keeps its stance."""

    def _fight(self, aboard, stance=None, war_a=100, war_b=100, drive_a=1, site=None):
        w = _two(players=["A", "B"], values={r"sr_fl_\d_leg_quarters_\w+": lambda t, n: 5},
                 triggers={r"sr_fl_\d_may_depart_earth": lambda t, n: True})
        w.fleet("A", 1, "mars", drive=drive_a, stance=stance, war=war_a)
        w.world["A"]["sr_fl_1_colony_strength"] = _fxn(aboard)
        if site is not None:
            w.world["A"]["sr_fl_1_colony_site"] = _fxn(site)
        w.fleet("B", 1, "mars", posture=2, war=war_b)
        w.battle("mars")
        return w

    def test_an_even_fight_costs_the_share_of_strength_lost(self):
        for aboard in (2, 3, 300, 450, 1000):
            w = self._fight(aboard)
            lost = _lost(w, "A", 1, aboard)
            with self.subTest(aboard=aboard):
                # Broken at about half: about half its colony ship strength.
                self.assertLessEqual(w.strength("A", 1), 50)
                self.assertGreater(w.strength("A", 1), 40)
                self.assertEqual(w.rolls, [])
                self.assertEqual(w.var("A", "sr_battle_cf_aboard"), aboard)
                self.assertEqual(w.var("A", "sr_battle_cf_lost"), lost)
                self.assertEqual(w.var("A", "sr_fl_1_colony_strength"), aboard - lost)
                self.assertIsNone(w.var("B", "sr_battle_cf_aboard"))
        w = self._fight(1000)
        self.assertGreater(w.var("A", "sr_battle_cf_lost"), 500)
        self.assertLess(w.var("A", "sr_battle_cf_lost"), 600)

    def test_hit_and_run_costs_a_quarter(self):
        w = self._fight(1000, stance=2)
        self.assertGreater(w.strength("A", 1), 70)
        lost = _lost(w, "A", 1, 1000)
        self.assertGreater(lost, 200)
        self.assertLess(lost, 300)
        self.assertEqual(w.var("A", "sr_fl_1_colony_strength"), 1000 - lost)
        self.assertEqual(w.rolls, [])

    def test_destroyed_it_loses_it_all(self):
        w = self._fight(1350, stance=4, war_a=20)
        self.assertLess(w.strength("A", 1), Decimal("0.05"))
        self.assertNotIn("sr_fl_1_colony_strength", w.world["A"])
        self.assertEqual(w.var("A", "sr_battle_cf_lost"), 1350)
        self.assertEqual(w.rolls, [])

    def test_its_last_point_lost_it_is_a_warfleet_again(self):
        # One point aboard, about half lost: rounded, the point goes.
        w = self._fight(1, war_a=100)
        self.assertGreater(w.strength("A", 1), 40)
        self.assertEqual(w.var("A", "sr_battle_cf_lost"), 1)
        for k in ("colony_strength", "colony_site", "cf_wait", "cf_held", "cf_prey"):
            self.assertNotIn(f"sr_fl_1_{k}", w.world["A"])

    def test_a_broken_escort_gives_up_its_site(self):
        # Stage 2's review: retreated to Earth, it no longer reports reaching
        # its world; with strength left it is a fleet with no site.
        w = self._fight(900, site=12)
        self.assertIn(("A", "1"), [(t, d["N"]) for t, d in w.dispatched])
        self.assertIn("sr_fl_1_colony_strength", w.world["A"])
        self.assertNotIn("sr_fl_1_colony_site", w.world["A"])
        # The winner, not broken, keeps its site.
        w = self._fight(900, site=12, war_a=200, war_b=100)
        self.assertEqual(w.var("A", "sr_fl_1_colony_site"), 12)

    def test_no_fight_no_loss(self):
        # A faster Avoid gets away: no pair, nothing lost, no report.
        w = self._fight(900, stance=1, drive_a=2)
        self.assertEqual(w.strength("A", 1), 100)
        self.assertEqual(w.var("A", "sr_fl_1_colony_strength"), 900)
        self.assertIsNone(w.var("A", "sr_battle_cf_aboard"))

    def test_the_figures_are_cleared(self):
        w = self._fight(900)
        for tag in "AB":
            self.assertFalse([k for k in w.world[tag] if k.startswith("sr_bt_") or "_bt_" in k], tag)


class LossRoundTest(unittest.TestCase):
    """§ 14 (replacing Stage 2's whole ships and a chance of one more): the
    share of colony ship strength lost, rounded to a whole point, for worked
    cases, from sr_fl_bt_cf_loss_at alone."""

    def _loss(self, aboard, lost_share):
        w = _FxWorld(("A",))
        w.fleet("A", 1, "mars", war=100 - lost_share * 100)
        a = w.world["A"]
        a["sr_fl_1_colony_strength"] = _fxn(aboard)
        a["sr_fl_1_bt_cf"] = _fxn(100)
        w.locals = {}
        with w._in("A"):
            w.run(_parse("sr_fl_bt_cf_loss_at = { N = 1 }"))
        return w

    def test_worked_cases(self):
        # (strength aboard, share of strength lost): strength lost
        cases = {(450, Decimal("0.265")): 119, (450, Decimal("0.512")): 230, (1000, Decimal("0.25")): 250,
                 (800, Decimal("0.1")): 80, (2, Decimal("0.75")): 2, (2, Decimal("0.25")): 1,
                 (1, Decimal("0.4")): 0, (1, Decimal("0.5")): 1, (5, Decimal("0.1")): 1,
                 (450, Decimal("1")): 450, (1350, Decimal("1")): 1350}
        for (aboard, share), lost in cases.items():
            with self.subTest(aboard=aboard, share=share):
                w = self._loss(aboard, share)
                self.assertEqual(w.rolls, [])
                self.assertEqual(w.var("A", "sr_bt_cf_lost"), lost)
                self.assertEqual(w.var("A", "sr_bt_cf_aboard"), aboard)
                left = aboard - lost
                if left >= 1:
                    self.assertEqual(w.var("A", "sr_fl_1_colony_strength"), left)
                else:
                    self.assertNotIn("sr_fl_1_colony_strength", w.world["A"])

    def test_no_roll(self):
        loss = _fx_top_raw(_raw(COMBAT_EFFECTS))["sr_fl_bt_cf_loss_at"]
        self.assertNotIn("random", loss)
        self.assertIn("round = yes", loss)
        self.assertNotRegex(_raw(ROOT / "common/script_values/sr_fleet_values.txt"), r"(?m)^sr_cf_battle_loss_chance")


class EarthEscortTest(unittest.TestCase):
    """Stage 2's review (finding 1, M2): at Earth the ground batteries fire
    before the battle, and an escort's colony ships pay for that fire too: its
    share is measured against the strength it joined with, before them."""

    def test_the_batteries_fire_counts(self):
        w = _two(players=["B"], values={r"sr_battery_fire": lambda t, n: 400, r"sr_battery_fire_kinetic": lambda t, n: 0},
                 triggers={r"sr_has_battery": _always(("A", r"sr_has_battery"))})
        w.fleet("B", 1, "earth", war=100)
        w.world["B"]["sr_fl_1_colony_strength"] = _fxn(450)
        w.battle("earth")
        # 400 x 0.1 x 0.25 = 10 lost of 100: 450 x 0.1 = 45 colony ship strength.
        self.assertEqual(w.strength("B", 1), 90)
        self.assertEqual(w.rolls, [])
        self.assertEqual(w.var("B", "sr_battle_cf_aboard"), 450)
        self.assertEqual(w.var("B", "sr_battle_cf_lost"), 45)
        self.assertEqual(w.var("B", "sr_fl_1_colony_strength"), 405)


class ColonyRecordTest(unittest.TestCase):
    """Stage 2's review (finding 1, M1 and M4): the location rebuild gives a
    fleet of colony ships alone its own record, sr_fl_cf_at_<loc>, and no
    other; an escort carrying colony ships is in the armed record instead; the
    country's clear removes the record."""

    def test_the_record_is_set_and_cleared(self):
        w = _FxWorld(("A",))
        w.colony_alone("A", 2, "mars", 450)
        a = w.world["A"]
        self.assertIn("sr_fl_cf_at_mars", a)
        self.assertNotIn("sr_fl_at_mars", a)
        with w._in("A"):
            w.run(_parse("sr_loc_clear_country = yes"))
        self.assertNotIn("sr_fl_cf_at_mars", a)

    def test_an_escort_is_in_the_armed_record(self):
        w = _FxWorld(("A",))
        w.fleet("A", 1, "mars", war=10)
        a = w.world["A"]
        a["sr_fl_1_colony_strength"] = _fxn(900)
        w.STUBS = w.STUBS + ("sr_loc_add_present",)   # the armed records (global figures)
        w.locals = {}
        with w._in("A"):
            w.run(_parse("sr_fl_note_at = { N = 1 }"))
        self.assertNotIn("sr_fl_cf_at_mars", a)
        self.assertIn("sr_loc_add_present", w.calls)


class CaughtTest(unittest.TestCase):
    """Colony ships design § 3.5 (Stage 2): a fleet of colony ships alone is
    caught, after a battle tick at its location, by a unit of a power at war
    with it still in the battle, not broken, that engages and is at least as
    fast, or that engages it where it is tied (Earth, or a world of its
    country's there), whatever the pace: the battle's pair rule for an Avoid
    unit. Caught, it loses every ship; no one gains them."""

    def _run(self, loc="mars", prey_drive=1, enemy_drive=1, enemy_stance=None, war=True, held=False,
             players=("A", "B"), site=None, enemy=True, bs=False):
        triggers = {}
        if held:
            triggers[r"sr_loc_held_mars"] = _always(("A", r"sr_loc_held_mars"))
        values = {}
        if bs:
            triggers[r"sr_battlestation_held"] = _always(("B", r"sr_battlestation_held"))
            values = {r"sr_battlestation_fire": lambda t, n: 50, r"sr_battlestation_full": lambda t, n: 100}
        w = _FxWorld(("A", "B"), wars=[("A", "B")] if war else [], players=players, values=values, triggers=triggers)
        w.colony_alone("A", 2, loc, 1350, drive=prey_drive, site=site)
        if enemy:
            w.fleet("B", 1, loc, drive=enemy_drive, stance=enemy_stance, war=100)
        if bs:
            w.world["B"]["sr_battlestation_strength"] = _fxn(100)
        w.battle(loc)
        return w

    def caught(self, w):
        return "sr_fl_2_colony_strength" not in w.world["A"]

    def test_the_rule(self):
        cases = {
            "an engaging enemy as fast catches it": (dict(), True),
            "an engaging enemy faster catches it": (dict(prey_drive=1, enemy_drive=2), True),
            "a slower enemy doesn't": (dict(prey_drive=2, enemy_drive=1), False),
            "where it is tied, a slower enemy catches it": (dict(prey_drive=2, enemy_drive=1, held=True), True),
            "at Earth, a slower enemy catches it": (dict(loc="earth", prey_drive=3, enemy_drive=1), True),
            "an enemy on Avoid doesn't": (dict(enemy_stance=1), False),
            "an enemy on Avoid doesn't, even at Earth": (dict(loc="earth", enemy_stance=1), False),
            # An AI sets its own Engage or Avoid in each battle (§ 2.7): with
            # nothing there to fight back, it engages.
            "an AI enemy engages it whatever its stance": (dict(enemy_stance=1, players=("A",)), True),
            "an enemy on Hit and Run catches it": (dict(enemy_stance=2), True),
            "with no war, no one catches it": (dict(war=False), False),
            "the Orbital Battlestation catches it at Earth": (dict(loc="earth", enemy=False, bs=True, prey_drive=3), True),
        }
        for name, (kw, want) in cases.items():
            with self.subTest(name):
                self.assertEqual(self.caught(self._run(**kw)), want)

    def test_an_enemy_of_another_catches_nothing(self):
        # B fights C at Mars; A, at peace with B, has its colony fleet there.
        w = _FxWorld(("A", "B", "C"), wars=[("B", "C")], players=["A", "B", "C"])
        w.colony_alone("A", 2, "mars", 900)
        w.fleet("B", 1, "mars", war=200)
        w.fleet("C", 1, "mars", posture=2, war=100)
        w.battle("mars")
        # C breaks; B, unbroken and engaging, is no enemy of A's.
        self.assertLessEqual(w.strength("C", 1), 50)
        self.assertGreater(w.strength("B", 1), 100)
        self.assertEqual(w.var("A", "sr_fl_2_colony_strength"), 900)

    def test_a_broken_enemy_catches_nothing(self):
        # B breaks against A's warfleet; A's colony fleet, as fast, is not caught.
        w = _two(players=["A", "B"], values={r"sr_fl_\d_leg_quarters_\w+": lambda t, n: 5},
                 triggers={r"sr_fl_\d_may_depart_earth": lambda t, n: True})
        w.fleet("A", 1, "mars", war=200)
        w.colony_alone("A", 2, "mars", 900)
        w.fleet("B", 1, "mars", posture=2, war=100)
        w.battle("mars")
        self.assertLessEqual(w.strength("B", 1), 50)
        self.assertEqual(w.var("A", "sr_fl_2_colony_strength"), 900)

    def test_caught_the_slot_is_cleared_and_the_player_told(self):
        w = self._run(site=12)
        a = w.world["A"]
        self.assertFalse([k for k in a if k.startswith("sr_fl_2_")])
        self.assertEqual(w.var("A", "sr_cf_notice_caught"), 1350)
        self.assertEqual(w.var("A", "sr_cf_notice_loc"), 3)
        self.assertEqual(a["sr_cf_notice_enemy"], "B")
        # Stage 3: the caught notice's own site and due mark, apart from a waiting or
        # diverted notice's, so one month's two notices don't overwrite each other
        self.assertEqual(w.var("A", "sr_cf_notice_caught_target"), 12)
        self.assertNotIn("sr_cf_notice_target", a)
        self.assertIn("sr_cf_notice_caught_due", a)
        self.assertIn(("A", {"id": "space_race_events.92", "days": "1"}), w.events)
        # No one gains the ships, and no crew is booked dead.
        self.assertFalse([k for k in w.world["B"] if "colony" in k])
        self.assertNotIn("sr_pers_lost_month", a)
        # Without a site, the notice names none.
        w = self._run()
        self.assertNotIn("sr_cf_notice_caught_target", w.world["A"])
        # An AI is told nothing.
        w = self._run(players=("B",))
        self.assertTrue(self.caught(w))
        self.assertNotIn("sr_cf_notice_caught", w.world["A"])
        self.assertEqual([e for e in w.events if e[1]["id"] == "space_race_events.92"], [])

    def test_the_self_check_logs_ok_once_with_both_paces(self):
        w = self._run(prey_drive=1, enemy_drive=2)
        self.assertIn("sr_cf_caught_ok_logged", w.globals)
        line, figures = next((x for x in w.logs if "TE_SELF_CHECK OK colony_ship_caught" in x[0]))
        self.assertEqual(figures["sr_cf_log_prey_pace"], _fxn(1))
        self.assertEqual(figures["sr_cf_log_catcher_pace"], _fxn(2))
        self.assertEqual(figures["sr_cf_log_caught_ships"], _fxn(1350))
        # Not caught: no line.
        w = self._run(prey_drive=2, enemy_drive=1)
        self.assertFalse([x for x in w.logs if "colony_ship_caught" in x[0]])


class CaughtNoticeTotalsTest(unittest.TestCase):
    """Stage 2's review (finding 9): two fleets of colony ships alone caught
    before the notice is read make one notice, with the totals."""

    def test_two_caught_one_notice(self):
        w = _FxWorld(("A", "B"), wars=[("A", "B")], players=("A",))
        w.colony_alone("A", 2, "mars", 1350, site=12)
        w.colony_alone("A", 3, "mars", 900)
        w.fleet("B", 1, "mars", war=100)
        w.battle("mars")
        a = w.world["A"]
        self.assertNotIn("sr_fl_2_colony_strength", a)
        self.assertNotIn("sr_fl_3_colony_strength", a)
        self.assertEqual(w.var("A", "sr_cf_notice_caught"), 2250)
        self.assertEqual(w.var("A", "sr_cf_notice_caught_fleets"), 2)
        self.assertEqual(len([e for e in w.events if e[1]["id"] == "space_race_events.92"]), 1)


class CaughtCheckRunTest(unittest.TestCase):
    """The self-check colony_ship_caught's BROKEN line, run unstubbed (Stage 2's
    review, finding 1's M3 and finding 8): only a power at war with the colony
    fleet's owner counts, and a location where the owner has an armed fleet of
    its own is skipped."""

    def _world(self, wars=(("A", "B"),), own_fleet=False):
        month = [10]
        w = _FxWorld(("A", "B"), wars=wars, values={r"te_history_month_index": lambda t, n: month[0]})
        w.colony_alone("A", 2, "mars", 450)
        w.fleet("B", 1, "mars", war=100)
        if own_fleet:
            w.fleet("A", 1, "mars", war=10)
        return w, month

    def _check(self, w):
        w.locals = {}
        with w._in("A"):
            w.run(_parse("sr_cf_caught_check = { N = 2 }"))

    def _broken(self, w):
        return [x for x in w.logs if "BROKEN colony_ship_caught" in x[0]]

    def test_at_war_a_month_exposed_is_broken(self):
        w, month = self._world()
        self._check(w)
        self.assertEqual(w.var("A", "sr_fl_2_cf_prey"), 10)
        self.assertFalse(self._broken(w))
        month[0] = 11
        self._check(w)
        self.assertTrue(self._broken(w))

    def test_at_peace_nothing(self):
        w, month = self._world(wars=())
        self._check(w)
        month[0] = 11
        self._check(w)
        self.assertNotIn("sr_fl_2_cf_prey", w.world["A"])
        self.assertFalse(self._broken(w))

    def test_an_armed_fleet_of_its_own_there_skips_it(self):
        w, month = self._world(own_fleet=True)
        self._check(w)
        month[0] = 11
        self._check(w)
        self.assertNotIn("sr_fl_2_cf_prey", w.world["A"])
        self.assertFalse(self._broken(w))
        # A mark set before the fleet came goes.
        w, month = self._world()
        self._check(w)
        w.fleet("A", 1, "mars", war=10)
        self._check(w)
        self.assertNotIn("sr_fl_2_cf_prey", w.world["A"])

    def test_in_flight_the_mark_goes(self):
        w, month = self._world()
        self._check(w)
        a = w.world["A"]
        del a["sr_fl_2_loc"]
        a["sr_fl_2_dest"] = _fxn(1)
        self._check(w)
        self.assertNotIn("sr_fl_2_cf_prey", a)


class FastEnemyTest(unittest.TestCase):
    """Stage 2's review (finding 4): the programme's war hold reads a fleet of a
    power at war with us at the location or on its way there that is at least
    as fast as our drive (sr_cf_fast_enemy_bound): a slower one holds nothing."""

    def _fast(self, drive_level=1, enemy_drive=1, in_flight=False, colony_alone=False, war=True, code=3):
        w = _FxWorld(("A", "B"), wars=[("A", "B")] if war else [],
                     values={r"sr_drive_level": lambda t, n: drive_level})
        if colony_alone:
            w.colony_alone("B", 1, "mars", 450, drive=enemy_drive)
        else:
            w.fleet("B", 1, "mars", drive=enemy_drive, war=10)
        if in_flight:
            b = w.world["B"]
            del b["sr_fl_1_loc"]
            b["sr_fl_1_dest"] = _fxn(3)
        with w._in("A"):
            return w.cond("sr_cf_fast_enemy_bound", "=", [("CODE", "=", str(code))])

    def test_worked_cases(self):
        self.assertFalse(self._fast(drive_level=2, enemy_drive=1), "a slower enemy holds nothing")
        self.assertTrue(self._fast(drive_level=1, enemy_drive=1), "an enemy as fast holds")
        self.assertTrue(self._fast(drive_level=0, enemy_drive=2), "a faster one holds")
        self.assertTrue(self._fast(drive_level=0, enemy_drive=0), "on chemical rockets, any enemy holds")
        self.assertTrue(self._fast(drive_level=3, enemy_drive=3), "antimatter against antimatter")
        self.assertTrue(self._fast(in_flight=True), "one on its way there holds")
        self.assertFalse(self._fast(code=2), "one elsewhere holds nothing here")
        self.assertFalse(self._fast(in_flight=True, code=2), "nor one bound elsewhere")
        self.assertFalse(self._fast(colony_alone=True), "a fleet of colony ships alone catches nothing")
        self.assertFalse(self._fast(war=False), "a power at peace with us holds nothing")


class EarthHostileTest(unittest.TestCase):
    """Stage 2's review (finding 6): Earth is hostile to a colony fleet where an
    enemy fleet is there or an enemy holds an Orbital Battlestation."""

    def test_an_enemy_battlestation_counts(self):
        def hostile(war=True, held=True, enemy_fleets=0):
            w = _FxWorld(("A", "B"), wars=[("A", "B")] if war else [],
                         values={r"sr_loc_ai_enemy_fleets_earth": lambda t, n: enemy_fleets},
                         triggers={r"sr_battlestation_held": _always(("B", r"sr_battlestation_held")) if held
                                   else (lambda t, n: False)})
            with w._in("A"):
                return w.cond("sr_cf_earth_hostile", "=", "yes")
        self.assertTrue(hostile())
        self.assertFalse(hostile(war=False))
        self.assertFalse(hostile(held=False))
        self.assertTrue(hostile(held=False, enemy_fleets=5))


def _parse(text):
    from test_space_fleets import _fx_parse, _fx_tokens
    return _fx_parse(_fx_tokens(text))[0]


if __name__ == "__main__":
    unittest.main()
