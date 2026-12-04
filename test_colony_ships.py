"""Colony ships: colony fleets as real fleets under Full Colonies
(docs/superpowers/specs/2026-12-04-colony-ships-design.md, PR 1: the fleet
record and Automatic dispatch). The rules as written in script: a launch under
Full fills a fleet slot, never an abstract one, at today's price and landing
month; Simple Colonies keeps the abstract path; the delta-v condition (the
owner's C-7); landing founds; the AI's orders for a colony fleet with nothing
to found (C-9); the legacy slots still land under Full."""

import math
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_launch_windows as glw  # noqa: E402
import gen_solar_sites as gss  # noqa: E402
import gen_space_fleets as gsf  # noqa: E402

SHIP_EFFECTS = ROOT / "common/scripted_effects/sr_colony_ship_effects.txt"
CF_EFFECTS = ROOT / "common/scripted_effects/sr_colony_fleet_effects.txt"
FLEET_EFFECTS = ROOT / "common/scripted_effects/sr_fleet_effects.txt"
SITE_TRIGGERS = ROOT / "common/scripted_triggers/sr_site_triggers.txt"
FLEET_VALUES = ROOT / "common/script_values/sr_fleet_values.txt"
LEGS = ROOT / "common/script_values/sr_fleet_legs_generated.txt"


def _raw(path):
    return Path(path).read_text(encoding="utf-8-sig")


def _strip(text):
    return re.sub(r"#[^\n]*", "", text)


def _block(text, name):
    m = re.search(rf"(?m)^{re.escape(name)}\s*=\s*\{{", text)
    assert m, f"no block {name}"
    depth = 0
    for i in range(m.end() - 1, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[m.end():i]
    raise AssertionError(f"unbalanced {name}")


def _flat(text):
    return " ".join(text.split())


# ---- A small evaluator of the script these tests read ------------------------------
# Triggers, script values and effects as the engine reads them, for the forms
# the colony ships' script uses: enough to run a rule on a worked case rather
# than match its text. A name a case doesn't model is an error, never a guess;
# a case sets engine readings and deep values in `over` and stubs effects it
# only records.

_OPS = {"=", "?=", "<", "<=", ">", ">=", "!="}
_TOKEN = re.compile(r'"[^"]*"|[{}]|\?=|<=|>=|!=|[<>=]|[^\s{}=<>!?"]+')
_COMMENT = re.compile(r'"[^"]*"|#[^\n]*')
_SCRIPT_DIRS = {"trigger": "common/scripted_triggers", "effect": "common/scripted_effects",
                "value": "common/script_values"}


def _parse(text):
    toks = _TOKEN.findall(text)

    def block(i):
        out = []
        while i < len(toks):
            t = toks[i]
            if t == "}":
                return out, i + 1
            if i + 1 < len(toks) and toks[i + 1] in _OPS:
                op = toks[i + 1]
                if toks[i + 2] == "{":
                    val, i = block(i + 3)
                else:
                    val, i = toks[i + 2], i + 3
                out.append((t, op, val))
            else:
                out.append((t, None, None))
                i += 1
        return out, i
    return block(0)[0]


def _limit(body):
    return next((x for k, _o, x in body if k == "limit"), [])


class Script:
    """Every top-level definition in the space race's scripted triggers, effects
    and script values, by name; each body parsed on use, its $PARAM$s replaced."""

    _cache = None

    @classmethod
    def load(cls):
        if cls._cache is None:
            cls._cache = cls()
        return cls._cache

    def __init__(self):
        self.raw = {kind: {} for kind in _SCRIPT_DIRS}
        for kind, folder in _SCRIPT_DIRS.items():
            for path in sorted((ROOT / folder).glob("*.txt")):
                if not (path.name.startswith(("sr_", "space_race"))):
                    continue
                text = _COMMENT.sub(lambda m: m.group(0) if m.group(0).startswith('"') else "",
                                    path.read_text(encoding="utf-8-sig"))
                for m in re.finditer(r"(?m)^([\w$]+)\s*=\s*\{", text):
                    depth = 0
                    for i in range(m.end() - 1, len(text)):
                        depth += {"{": 1, "}": -1}.get(text[i], 0)
                        if depth == 0:
                            break
                    self.raw[kind][m.group(1)] = text[m.end():i]
        self.parsed = {}

    def body(self, kind, name, args=()):
        key = (kind, name, args)
        if key not in self.parsed:
            text = self.raw[kind][name]
            for k, v in args:
                text = text.replace(f"${k}$", v)
            assert "$" not in text, f"{name} left a parameter unset: {args}"
            self.parsed[key] = _parse(text)
        return self.parsed[key]


class World:
    """One country's variables, the globals and an effect's locals, with what a
    case models by hand (`over`: name to a bool or a number, or a function of
    the name giving one or None) and the effects it stubs (`stub`: a regex, or a
    dict of name to a function run on the call). Effects called are recorded."""

    def __init__(self, vars=None, gvars=None, over=None, stub=None, on_call=None, lvars=None):
        self.script = Script.load()
        self.vars, self.gvars, self.lvars = dict(vars or {}), dict(gvars or {}), dict(lvars or {})
        self.over = over or {}
        self.stub = re.compile(stub) if isinstance(stub, str) else stub
        self.on_call = on_call or {}
        self.calls, self.events = [], []

    def _over(self, name):
        if callable(self.over):
            return self.over(name)
        return self.over.get(name)

    # values
    def num(self, word):
        if isinstance(word, list):
            return self.value(word)
        if re.fullmatch(r"-?\d+(\.\d+)?", word):
            return float(word)
        for prefix, store in (("var:", self.vars), ("local_var:", self.lvars), ("global_var:", self.gvars)):
            if word.startswith(prefix):
                assert word[len(prefix):] in store, f"unset {word} read"
                return float(store[word[len(prefix):]])
        o = self._over(word)
        if o is not None:
            return float(o)
        assert word in self.script.raw["value"], f"unmodeled value {word}"
        return self.value(self.script.body("value", word))

    def value(self, body, out=0.0):
        taken = False
        for key, _op, v in body:
            if key == "limit":
                continue
            if key == "if":
                taken = self.holds(_limit(v))
                if taken:
                    out = self.value(v, out)
                continue
            if key in ("else_if", "else"):
                if not taken and (key == "else" or self.holds(_limit(v))):
                    taken = True
                    out = self.value(v, out)
                continue
            if key in ("floor", "ceiling", "round"):
                out = {"floor": math.floor, "ceiling": math.ceil, "round": round}[key](out)
                continue
            x = self.num(v)
            if key == "value":
                out = x
            elif key == "add":
                out += x
            elif key == "subtract":
                out -= x
            elif key == "multiply":
                out *= x
            elif key == "divide":
                out /= x
            elif key == "min":
                out = max(out, x)
            elif key == "max":
                out = min(out, x)
            else:
                raise AssertionError(f"unmodeled value key {key}")
        return out

    # triggers
    def holds(self, body):
        return all(self.cond(k, op, v) for k, op, v in body)

    def call_trigger(self, name, args=()):
        o = self._over(name)
        if o is not None:
            return bool(o)
        assert name in self.script.raw["trigger"], f"unmodeled trigger {name}"
        return self.holds(self.script.body("trigger", name, args))

    def cond(self, key, op, v):
        if key == "AND":
            return self.holds(v)
        if key == "OR":
            return any(self.cond(*c) for c in v)
        if key == "NOT":
            assert len(v) == 1, "NOT of several terms"
            return not self.cond(*v[0])
        if key == "NOR":
            return not any(self.cond(*c) for c in v)
        if key in ("hidden_trigger",):
            return self.holds(v)
        if key == "custom_tooltip":
            return self.holds([c for c in v if c[0] != "text"]) if isinstance(v, list) else True
        if key == "has_variable":
            return v in self.vars
        if key == "has_global_variable":
            return v in self.gvars
        if key == "has_local_variable":
            return v in self.lvars
        if op == "?=":
            name = key.split(":", 1)[1]
            store = {"var": self.vars, "local_var": self.lvars, "global_var": self.gvars}[key.split(":", 1)[0]]
            return name in store and float(store[name]) == self.num(v)
        if isinstance(v, list) and op != "=":
            # A comparison with a value block (x >= { value = y add = 1 }).
            a, b = self.num(key), self.value(v)
            return {"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b, "!=": a != b}[op]
        if isinstance(v, list):
            return self.call_trigger(key, tuple((k, x) for k, _o, x in v))
        if v in ("yes", "no"):
            return self.call_trigger(key) == (v == "yes")
        a, b = self.num(key), self.num(v)
        return {"=": a == b, "<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b, "!=": a != b}[op]

    # effects
    def run(self, name, **args):
        self.effect(name, "=", [(k, "=", str(v)) for k, v in args.items()] if args else "yes")
        return self

    def effects(self, body):
        taken = False
        for key, op, v in body:
            if key == "if":
                taken = self.holds(_limit(v))
                if taken:
                    self.effects(v)
                continue
            if key in ("else_if", "else"):
                if not taken and (key == "else" or self.holds(_limit(v))):
                    taken = True
                    self.effects(v)
                continue
            self.effect(key, op, v)

    def effect(self, key, op, v):
        if key == "limit":
            return
        if key == "hidden_effect":
            return self.effects(v)
        if key == "while":
            for _ in range(50):
                if not self.holds(_limit(v)):
                    return
                self.effects(v)
            raise AssertionError("a while ran 50 times")
        if key in ("custom_tooltip", "debug_log"):
            if key == "debug_log":
                self.events.append(("log", v))
            return
        if key == "trigger_event":
            self.events.append(("event", dict((k, x) for k, _o, x in v)["id"]))
            return
        if key in ("set_variable", "set_local_variable", "set_global_variable", "change_variable"):
            store = {"set_variable": self.vars, "change_variable": self.vars,
                     "set_local_variable": self.lvars, "set_global_variable": self.gvars}[key]
            if not isinstance(v, list):
                store[v] = 1
                return
            parts = {k: x for k, _o, x in v}
            if key == "change_variable":
                old = store[parts["name"]]
                for k, _o, x in v:
                    if k == "add":
                        old += self.num(x)
                    elif k == "subtract":
                        old -= self.num(x)
                    elif k == "multiply":
                        old *= self.num(x)
                store[parts["name"]] = old
            else:
                val = parts.get("value", "yes")
                store[parts["name"]] = 1 if val == "yes" else self.num(val)
            return
        if key in ("remove_variable", "remove_global_variable", "remove_local_variable"):
            store = {"remove_variable": self.vars, "remove_global_variable": self.gvars,
                     "remove_local_variable": self.lvars}[key]
            assert v in store, f"{key} of unset {v}"
            del store[v]
            return
        args = tuple((k, x) for k, _o, x in v) if isinstance(v, list) else ()
        self.calls.append((key, dict(args)))
        if key in self.on_call:
            self.on_call[key](self, dict(args))
            return
        if self.stub is not None and self.stub.fullmatch(key):
            return
        assert key in self.script.raw["effect"], f"unmodeled effect {key}"
        self.effects(self.script.body("effect", key, args))

    def called(self, name):
        return [a for k, a in self.calls if k == name]


class Texts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ship = _strip(_raw(SHIP_EFFECTS))
        cls.cf = _strip(_raw(CF_EFFECTS))
        cls.fleet = _strip(_raw(FLEET_EFFECTS))
        cls.site_triggers = _strip(_raw(SITE_TRIGGERS))
        cls.gen_effects = _strip(_raw(ROOT / gss.EFFECTS_OUT))
        cls.gen_triggers = _strip(_raw(ROOT / gss.TRIGGERS_OUT))
        cls.fl_effects = _strip(_raw(ROOT / gsf.EFFECTS_OUT))
        cls.fl_triggers = _strip(_raw(ROOT / gsf.TRIGGERS_OUT))
        cls.legs = _strip(_raw(LEGS))


class LaunchTest(Texts):
    def test_full_fills_a_fleet_slot_and_simple_the_abstract_ones(self):
        store = _flat(_block(self.cf, "sr_cf_store_new"))
        self.assertTrue(store.startswith("if = { limit = { sr_colonies_full_enabled = yes } "
                                         "sr_cf_store_fleet = { LOC = $LOC$ CODE = $CODE$ } }"))
        # under Simple the six abstract slots, first free first, as before (§ 4)
        self.assertEqual(re.findall(r"sr_cf_fill_slot = \{ N = (\d) \}", store), [str(n) for n in range(1, 7)])
        fleet = _flat(_block(self.ship, "sr_cf_store_fleet"))
        # a colony fleet waiting at Earth goes first, for a player as for the AI
        # (review of the colony ships PR: ReuseRuleTest runs it)
        self.assertTrue(fleet.startswith("sr_fl_cf_find_reuse = { LOC = $LOC$ CODE = $CODE$ }"))
        self.assertNotIn("is_ai", fleet)
        self.assertLess(fleet.index("sr_fl_cf_find_reuse"), fleet.index("sr_fl_find_empty = yes"))
        self.assertIn("sr_fl_cf_launch_by_local = { LOC = $LOC$ CODE = $CODE$ }", fleet)

    def test_a_colony_ship_lands_the_month_today_s_fleet_would(self):
        launch = _flat(_block(self.ship, "sr_fl_cf_launch"))
        self.assertIn("sr_fl_create = { N = $N$ CODE = 1 }", launch)
        self.assertIn("set_variable = { name = sr_fl_$N$_colony value = 1 }", launch)
        self.assertIn("set_variable = { name = sr_fl_$N$_colony_stage value = local_var:sr_cf_new_stage }", launch)
        self.assertIn("set_variable = { name = sr_fl_$N$_dv value = sr_fl_$N$_dv_capacity }", launch)
        # the landing tick: tick 0 of the month the abstract fleet would land
        self.assertIn("name = sr_fl_$N$_arrive value = { value = local_var:sr_cf_new_arrive multiply = 4 }", launch)
        self.assertLess(launch.index("sr_fl_cf_send"), launch.index("name = sr_fl_$N$_arrive"))
        send = _flat(_block(self.ship, "sr_fl_cf_send"))
        self.assertIn("set_variable = { name = sr_fl_$N$_colony_site value = local_var:sr_cf_new_site }", send)
        self.assertIn("sr_fl_dispatch = { N = $N$ LOC = $LOC$ CODE = $CODE$ }", send)

    def test_the_price_is_today_s_and_the_dispatch_passes_where(self):
        for site in gss.SITES:
            if site in gss.LUNAR:
                continue
            body = _flat(gss.effect_body(self.gen_effects, gss.cf_dispatch_call(site)))
            with self.subTest(site=site.key):
                self.assertIn(f"value = sr_cf_cost_{site.key}", body)
                self.assertIn(f"set_local_variable = {{ name = sr_cf_new_goal value = sr_cf_goal_{site.key} }}", body)
                self.assertIn(f"set_local_variable = {{ name = sr_cf_new_stage value = {site.stage} }}", body)
                self.assertIn(f"sr_cf_store_new = {{ LOC = {site.location} "
                              f"CODE = {gsf.LOCATIONS[[lc.key for lc in gsf.LOCATIONS].index(site.location)].code} }}",
                              body)

    def test_a_slot_is_free_among_the_nine_under_full(self):
        free = _flat(_block(self.site_triggers, "sr_cf_has_free_slot"))
        self.assertIn("AND = { sr_colonies_full_enabled = yes sr_fl_has_free_slot = yes }", free)
        self.assertIn("AND = { NOT = { sr_colonies_full_enabled = yes }", free)

    def test_the_enemy_hold_is_in_eligibility_not_the_launch_month(self):
        """The coordinator's D2: an enemy fleet at Earth holds every world beyond
        the Moon (in its eligibility, EligibilityRuleTest), not the Moon's."""
        month = _flat(_block(self.cf, "sr_cf_launch_month"))
        self.assertNotIn("sr_earth_hostile_present", month)
        for site in gss.SITES:
            eligible = _flat(_block(self.gen_triggers, f"sr_cf_eligible_{site.key}"))
            with self.subTest(site=site.key):
                self.assertEqual("NOT = { sr_earth_hostile_present = yes }" in eligible, site not in gss.LUNAR)

    def test_reuse_refunds_the_ship_s_own_goal(self):
        """Review of Stage 3, finding 3: the ship's own stage goal back (the
        world's until then), the ship relabelled to the world's stage, and only
        a lone ship (or an AI's stack) reused."""
        reuse = _flat(_block(self.ship, "sr_fl_cf_reuse"))
        self.assertIn("change_variable = { name = sr_progress_solar_colonization add = sr_fl_$N$_cf_ship_goal }", reuse)
        self.assertIn("set_variable = { name = sr_fl_$N$_colony_stage value = local_var:sr_cf_new_stage }", reuse)
        self.assertLess(reuse.index("sr_fl_$N$_cf_ship_goal"), reuse.index("name = sr_fl_$N$_colony_stage"))
        find = _flat(_block(self.fl_effects, "sr_fl_cf_find_reuse"))
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertIn(f"sr_fl_{n}_cf_idle_at_earth = yes", find)
                self.assertIn(f"sr_fl_{n}_colony_stage_value >= local_var:sr_cf_new_stage", find)
                self.assertIn(f"OR = {{ sr_fl_{n}_colony_value = 1 is_ai = yes }}", find)


class ReachTest(Texts):
    """The owner's C-7: "today's rule, as long as the trip is possible with the
    fleets' delta-v". A world beyond the Moon is eligible under Full only while
    a lone colony ship's propellant covers this month's leg from Earth."""

    DRIVES = ("chemical", "fusion", "torch", "antimatter")

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        values = _raw(FLEET_VALUES)
        cls.capacity = {d: float(re.search(rf"sr_fl_capacity_{d} = \{{ value = ([\d.]+) \}}", values).group(1))
                        for d in cls.DRIVES}
        drives = {d.key: d for d in glw.DRIVES}
        cls.dv = {}  # (drive, a, b) -> every month's figure
        for p in glw.plan_legs():
            for d in cls.DRIVES:
                cls.dv[(d, p.a, p.b)] = [float(glw._dv_text(drives[d], v)) for v in p.dv[d].values()]

    def test_the_drives_are_the_levels(self):
        self.assertEqual(gss.REACH_DRIVES, self.DRIVES)
        self.assertEqual([d.key for d in glw.DRIVES][:4], list(self.DRIVES))

    def test_every_world_beyond_the_moon_needs_the_reach_under_full(self):
        for site in gss.SITES:
            eligible = _flat(_block(self.gen_triggers, f"sr_cf_eligible_{site.key}"))
            want = (f"OR = {{ NOT = {{ sr_colonies_full_enabled = yes }} AND = {{ sr_cf_reach_{site.location} = yes "
                    f"NOT = {{ sr_earth_hostile_present = yes }} sr_cf_war_clear_{site.location} = yes }} }}")
            with self.subTest(site=site.key):
                self.assertEqual(want in eligible, site not in gss.LUNAR)
        ready = _flat(_block(self.gen_triggers, "sr_cf_target_ready"))
        for site in gss.SITES:
            if site not in gss.LUNAR:
                self.assertIn(f"var:sr_cf_target = {site.index} sr_cf_targetable_{site.key} = yes "
                              f"sr_cf_slot_for_{site.location}_{site.stage} = yes OR = {{ NOT = {{ sr_colonies_full_enabled = yes }} "
                              f"AND = {{ sr_cf_reach_{site.location} = yes NOT = {{ sr_earth_hostile_present = yes }} "
                              f"sr_cf_war_clear_{site.location} = yes }} }}",
                              ready)

    def test_the_reach_compares_this_month_s_leg_with_the_drive_s_propellant(self):
        for loc in gss.LOCATIONS[1:]:
            reach = _flat(_block(self.gen_triggers, f"sr_cf_reach_{loc}"))
            with self.subTest(loc=loc):
                for level, d in enumerate(self.DRIVES):
                    test = f"sr_drive_level >= {level}" if level == 3 else f"sr_drive_level = {level}"
                    self.assertIn(f"AND = {{ {test} sr_leg_dv_{d}_earth_{loc} <= sr_fl_capacity_{d} }}", reach)

    def test_what_chemical_rockets_reach(self):
        """At 13 km/s (the space-rules track, #2355) chemical rockets never reach
        the Kuiper Belt, and reach the Asteroid Belt only in some months: the
        spec's "no Belt world on chemical" predates that track."""
        cap = self.capacity["chemical"]
        self.assertEqual(cap, 13)
        self.assertGreater(min(self.dv[("chemical", "earth", "kuiper")]), cap)
        belt = self.dv[("chemical", "earth", "asteroids")]
        self.assertLessEqual(min(belt), cap)
        self.assertGreater(max(belt), cap)
        for loc in ("inner", "mars", "jupiter", "saturn", "uranus", "neptune"):
            with self.subTest(loc=loc):
                self.assertLessEqual(min(self.dv[("chemical", "earth", loc)]), cap)

    def test_every_fusion_leg_is_within_reach(self):
        for loc in gss.LOCATIONS[1:]:
            with self.subTest(loc=loc):
                self.assertLessEqual(max(self.dv[("fusion", "earth", loc)]), self.capacity["fusion"])

    def test_the_best_leg_home_and_out_is_the_month_s_minimum(self):
        for loc in gss.LOCATIONS[1:]:
            for d in self.DRIVES:
                for a, b in ((loc, "earth"), ("earth", loc)):
                    with self.subTest(leg=(a, b), drive=d):
                        m = re.search(rf"(?m)^sr_leg_dv_best_{d}_{a}_{b} = \{{ value = ([\d.]+) \}}", self.legs)
                        self.assertIsNotNone(m)
                        self.assertAlmostEqual(float(m.group(1)), min(self.dv[(d, a, b)]), places=6)


class LandingTest(Texts):
    def test_the_landing_pass_runs_each_tick_after_the_records_and_before_battles(self):
        for name in ("sr_fl_global_month", "sr_fl_tick_step"):
            body = _block(self.fleet, name)
            with self.subTest(effect=name):
                self.assertLess(body.index("sr_loc_rebuild = yes"), body.index("sr_fl_cf_land_all = yes"))
                self.assertLess(body.index("sr_fl_cf_land_all = yes"), body.index("sr_battle_global_tick = yes"))

    def test_any_colony_fleet_founds_waits_for_an_enemy_or_waits(self):
        """Review of the colony ships PR: a fleet with no site founds too
        (LandRuleTest runs it)."""
        land = _flat(_block(self.ship, "sr_fl_cf_land_at"))
        # the loop asks again before each ship (review of Stage 3, finding 3)
        self.assertIn("while = { limit = { sr_fl_$N$_carries_colony = yes sr_fl_$N$_can_found = yes "
                      "sr_fl_cf_founds_itself = { N = $N$ } } sr_fl_cf_found_here_at = { N = $N$ } }", land)
        self.assertIn("limit = { sr_fl_$N$_cf_programme = yes NOT = { sr_fl_$N$_enemy_here = yes } } "
                      "sr_fl_cf_note_waiting = { N = $N$ } remove_variable = sr_fl_$N$_colony_site", land)
        for n in range(1, gsf.SLOTS + 1):
            can = _flat(_block(self.fl_triggers, f"sr_fl_{n}_can_found"))
            with self.subTest(slot=n):
                self.assertIn(f"sr_fl_{n}_has_site_here = yes", can)
                self.assertIn(f"NOT = {{ sr_fl_{n}_enemy_here = yes }}", can)

    def test_found_tries_its_own_world_first_then_the_location_s_in_order(self):
        # every location with worlds, Earth (the Moon's) included
        self.assertEqual({lc.key for lc in gsf.CLOSE_IN_LOCATIONS}, {s.location for s in gss.SITES})
        for lc in gsf.CLOSE_IN_LOCATIONS:
            loc = lc.key
            sites = [s for s in gss.SITES if s.location == loc]
            self.assertTrue(sites)
            body = _flat(_block(self.fl_effects, f"sr_cf_found_any_{loc}"))
            calls = re.findall(r"sr_fl_cf_found_site = \{ N = \$N\$ KEY = (\w+) INDEX = (\d+) \}", body)
            with self.subTest(loc=loc):
                keys = [k for k, _ in calls]
                self.assertEqual(keys, [s.key for s in sites] * 2)
                for s in sites:
                    self.assertIn(f"sr_cf_targetable_{s.key} = yes", body)
                    self.assertIn(f"sr_fl_$N$_colony_stage_value >= {s.stage}", body)

    def test_a_found_spends_a_ship_and_clears_an_empty_fleet(self):
        found = _flat(_block(self.ship, "sr_fl_cf_found_site"))
        self.assertLess(found.index("sr_site_found_$KEY$ = yes"), found.index("sr_cf_after_found = { INDEX = $INDEX$ }"))
        self.assertIn("change_variable = { name = sr_fl_$N$_colony subtract = 1 }", found)
        self.assertIn("limit = { sr_fl_$N$_strength < sr_fl_minimum_strength } sr_fl_clear_at = { N = $N$ }", found)

    def test_programme_fleets_count_in_the_inbound_record_in_months_rounded_up(self):
        rebuild = _flat(_block(self.cf, "sr_cf_rebuild_inbound"))
        self.assertIn("sr_fl_each_slot = { DO = cf_note }", rebuild)
        note = _flat(_block(self.ship, "sr_fl_cf_note_at"))
        self.assertIn("value = { value = var:sr_fl_$N$_arrive add = 3 divide = 4 floor = yes }", note)
        self.assertIn("sr_cf_note_inbound_by_index = yes", note)

    def test_the_legacy_slots_still_land_under_full(self):
        arrivals = _block(self.cf, "sr_cf_global_arrivals")
        self.assertNotIn("sr_colonies_full_enabled", arrivals)


class AloneTest(Texts):
    def test_a_fleet_of_colony_ships_alone_has_a_month_of_its_own(self):
        month = _flat(_block(self.fleet, "sr_fl_month_at"))
        self.assertTrue(month.startswith("if = { limit = { sr_fl_$N$_colony_alone = yes } "
                                         "sr_fl_cf_month_at = { N = $N$ } }"))
        own = _block(self.ship, "sr_fl_cf_month_at")
        for absent in ("sr_fl_supply_month_at", "refit_until", "_repair"):
            self.assertNotIn(absent, own)

    def test_it_needs_no_strength_or_space_command_to_leave(self):
        for n in range(1, gsf.SLOTS + 1):
            depart = _flat(_block(self.fl_triggers, f"sr_fl_{n}_may_depart_mars"))
            with self.subTest(slot=n):
                self.assertIn(f"OR = {{ sr_fl_{n}_strength >= sr_fl_minimum_strength sr_fl_{n}_colony_alone = yes }}",
                              depart)
                self.assertIn(f"OR = {{ sr_sc_operational = yes sr_fl_{n}_colony_alone = yes }}", depart)

    def test_it_is_in_no_location_record(self):
        note = _flat(_block(self.fl_effects, "sr_fl_note_at"))
        self.assertEqual(note.count("NOT = { sr_fl_$N$_colony_alone = yes }"), 2)


class AiTest(Texts):
    """The owner (C-9 for the AI): "I'd recommend they found if they can,
    return to earth if not. If neither is possible, just delete the fleet for
    AI", where "neither is possible" means never possible."""

    def test_found_else_home_else_delete_and_never_another_world(self):
        orders = _flat(_block(self.ship, "sr_fl_ai_cf_orders_at"))
        found = orders.index("limit = { sr_fl_$N$_can_found = yes }")
        home = orders.index("sr_fl_dispatch = { N = $N$ LOC = earth CODE = 1 }")
        delete = orders.index("sr_fl_clear_at = { N = $N$ }")
        self.assertLess(found, home)
        self.assertLess(home, delete)
        self.assertEqual(re.findall(r"sr_fl_dispatch = \{ N = \$N\$ LOC = (\w+)", orders), ["earth"])
        self.assertIn("sr_fl_$N$_cf_never_home = yes", orders)
        self.assertIn("NOT = { sr_fl_$N$_cf_any_site = yes }", orders)

    def test_never_home_reads_the_best_month_s_leg_by_drive(self):
        for n in range(1, gsf.SLOTS + 1):
            never = _flat(_block(self.fl_triggers, f"sr_fl_{n}_cf_never_home"))
            with self.subTest(slot=n):
                self.assertIn(f"NOT = {{ sr_fl_{n}_docked = yes }}", never)
                for loc in gss.LOCATIONS[1:]:
                    self.assertIn(f"sr_leg_dv_best_chemical_{loc}_earth", never)

    def test_every_ai_picker_skips_colony_fleets(self):
        for name in ("sr_fl_ai_send_garrisons", "sr_fl_ai_home_at"):
            with self.subTest(effect=name):
                self.assertIn("ai_military = yes", _block(self.fl_effects, name))
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertIn(f"sr_fl_{n}_ai_military = yes", _block(self.fl_triggers, f"sr_fl_{n}_ai_free"))
        self.assertIn("sr_fl_$N$_ai_military = yes",
                      _block(_strip(_raw(ROOT / "common/scripted_effects/sr_fleet_combat_effects.txt")),
                             "sr_fl_ai_recall_at"))

    def test_the_review_gives_the_orders_and_frees_a_slot(self):
        review = _block(self.fleet, "sr_fl_ai_review")
        self.assertIn("sr_fl_each_slot = { DO = ai_cf_orders }", review)
        self.assertIn("sr_fl_ai_free_slot = yes", review)


class SelfCheckTest(Texts):
    def test_both_lines(self):
        raw = _raw(SHIP_EFFECTS)
        self.assertIn("TE_SELF_CHECK OK colony_ship_found", raw)
        self.assertIn("TE_SELF_CHECK BROKEN colony_ship_found", raw)


# ---- Rules run on worked cases (review of the colony ships PR) ---------------------

SITE = {site.key: site for site in gss.SITES}
LOC_CODE = {lc.key: lc.code for lc in gsf.LOCATIONS}


def _fleet(n, loc=None, colony=0, stage=0, site=None, **more):
    """Slot n's variables: where it is (a location's key), its colony ships, their
    stage, its site's key."""
    out = {}
    if loc:
        out[f"sr_fl_{n}_loc"] = LOC_CODE[loc]
    if colony:
        out[f"sr_fl_{n}_colony"] = colony
        out[f"sr_fl_{n}_colony_stage"] = stage
    if site:
        out[f"sr_fl_{n}_colony_site"] = SITE[site].index
    out.update({f"sr_fl_{n}_{k}": v for k, v in more.items()})
    return out


def _readings(table=None, **rules):
    """`over` for a World: the table's names, then each prefix rule (a name's
    start to its reading), then no fleet strength and no enemy anywhere."""
    table = dict(table or {})

    def over(name):
        if name in table:
            return table[name]
        for start, reading in rules.items():
            if name.startswith(start):
                return reading(name) if callable(reading) else reading
        if re.fullmatch(r"sr_fl_\d_strength", name):
            return 0
        if re.fullmatch(r"sr_fl_\d_(enemy_here|closing_at_earth|docked)", name):
            return False
        return None
    return over


class AloneRuleTest(unittest.TestCase):
    def test_a_fleet_of_only_colony_ships_and_the_ai_s_warfleet(self):
        for strength, alone, military in ((0, True, False), (0.04, True, False), (0.05, False, False), (3, False, False)):
            w = World(_fleet(1, "earth", colony=2, stage=1), over=_readings({"sr_fl_1_strength": strength}))
            with self.subTest(strength=strength):
                self.assertEqual(w.call_trigger("sr_fl_1_colony_alone"), alone)
                self.assertEqual(w.call_trigger("sr_fl_1_ai_military"), military)
                self.assertTrue(w.call_trigger("sr_fl_1_carries_colony"))
        w = World(_fleet(1, "earth"), over=_readings({"sr_fl_1_strength": 3}))
        self.assertFalse(w.call_trigger("sr_fl_1_colony_alone"))
        self.assertTrue(w.call_trigger("sr_fl_1_ai_military"))


class AiFreeSlotRuleTest(unittest.TestCase):
    """The AI's weakest idle warfleet at Earth merges into its strongest there:
    not one away, in flight, refitting or carrying colony ships."""

    def test_the_weakest_idle_warfleet_joins_the_strongest(self):
        vars = {**_fleet(1, "mars"), **_fleet(2, "earth"), **_fleet(3, "earth"),
                **_fleet(4, "earth", refit_until=200), **_fleet(5, "earth", colony=1, stage=1),
                "sr_fl_6_dest": 3, **_fleet(7, "earth"), **_fleet(8, "earth"), **_fleet(9, "earth")}
        strength = {1: 0.5, 2: 2, 3: 5, 4: 1, 5: 9, 6: 0.6, 7: 3, 8: 4, 9: 2.5}
        table = {f"sr_fl_{n}_strength": x for n, x in strength.items()}
        table.update({"sr_fl_has_free_slot": False, "sr_solar_colonization_running": True,
                      "sr_progress_solar_colonization_value": 1000, "sr_colonization_goal_stage_1": 10,
                      "te_history_month_index": 100, "sr_cf_any_wants_slot": True})
        w = World(vars, over=_readings(table), stub="sr_fl_ai_merge_all").run("sr_fl_ai_free_slot")
        self.assertEqual(w.called("sr_fl_ai_merge_all"), [{"N": "2", "M": "3"}])
        # a free slot: nothing merges
        table["sr_fl_has_free_slot"] = True
        w = World(vars, over=_readings(table), stub="sr_fl_ai_merge_all").run("sr_fl_ai_free_slot")
        self.assertEqual(w.called("sr_fl_ai_merge_all"), [])
        # Stage 2: no world the programme would launch for but for the slot (Stage
        # 1's merge ran with nothing able to launch): nothing merges
        table.update({"sr_fl_has_free_slot": False, "sr_cf_any_wants_slot": False})
        w = World(vars, over=_readings(table), stub="sr_fl_ai_merge_all").run("sr_fl_ai_free_slot")
        self.assertEqual(w.called("sr_fl_ai_merge_all"), [])


class FoundRuleTest(unittest.TestCase):
    STUB = r"sr_site_found_\w+|sr_cf_after_found|sr_cf_note_diverted|sr_fl_clear_at"

    def _found(self, vars, key, strength=0):
        w = World(vars, over=_readings({"sr_fl_1_strength": strength}), stub=self.STUB)
        return w.run("sr_fl_cf_found_site", N=1, KEY=key, INDEX=SITE[key].index)

    def test_its_own_world_ends_the_errand(self):
        w = self._found(_fleet(1, "mars", colony=2, stage=1, site="valles_marineris"), "valles_marineris")
        self.assertEqual(w.called("sr_site_found_valles_marineris"), [{}])
        self.assertEqual(w.called("sr_cf_after_found"), [{"INDEX": str(SITE["valles_marineris"].index)}])
        self.assertEqual(w.vars["sr_fl_1_colony"], 1)
        self.assertNotIn("sr_fl_1_colony_site", w.vars)
        self.assertEqual(w.called("sr_cf_note_diverted"), [])

    def test_another_world_is_a_diversion_and_ends_the_errand(self):
        """Review of Stage 3: founding any world ends a programme fleet's errand
        (until then a diversion kept the site, and a waiting notice followed)."""
        w = self._found(_fleet(1, "mars", colony=2, stage=1, site="olympus_mons"), "valles_marineris")
        self.assertEqual(len(w.called("sr_cf_note_diverted")), 1)
        self.assertNotIn("sr_fl_1_colony_site", w.vars)

    def test_the_last_ship_clears_a_lone_fleet_and_leaves_an_escort(self):
        w = self._found(_fleet(1, "mars", colony=1, stage=1), "valles_marineris")
        self.assertEqual(w.called("sr_fl_clear_at"), [{"N": "1"}])
        w = self._found(_fleet(1, "mars", colony=1, stage=1, site="valles_marineris"), "valles_marineris", strength=2)
        self.assertEqual(w.called("sr_fl_clear_at"), [])
        for gone in ("colony", "colony_stage", "colony_site"):
            self.assertNotIn(f"sr_fl_1_{gone}", w.vars)


class MonthRuleTest(unittest.TestCase):
    def _month(self, docked, fully):
        table = {"sr_fl_1_strength_full": 0, "sr_fl_1_marines_value": 0, "sr_fl_1_docked": docked,
                 "sr_fl_1_refills_fully": fully, "sr_fl_1_dv_capacity": 10}
        w = World(_fleet(1, "mars", colony=1, stage=1, dv=2), over=_readings(table),
                  stub="sr_fl_strip_military_at|sr_pers_note_lost|sr_cf_ship_wait_check|sr_cf_caught_check")
        return w.run("sr_fl_cf_month_at", N=1)

    def test_it_sheds_any_military_part_and_refuels_at_a_dock(self):
        for docked, fully, dv in ((False, False, 2), (True, False, 4.5), (True, True, 10)):
            w = self._month(docked, fully)
            with self.subTest(docked=docked, fully=fully):
                self.assertEqual(w.called("sr_fl_strip_military_at"), [{"N": "1"}])
                self.assertAlmostEqual(w.vars["sr_fl_1_dv"], dv)
                self.assertEqual(w.called("sr_cf_ship_wait_check"), [{"N": "1"}])
                self.assertEqual(w.called("sr_cf_caught_check"), [{"N": "1"}])


class NeverHomeRuleTest(unittest.TestCase):
    """The AI deletes a colony fleet that can never come home: its propellant
    below the leg home's best month at its own drive, away from a dock."""

    LEVELS = ((0, "chemical"), (1, "fusion"), (2, "torch"), (3, "antimatter"), (4, "antimatter"))

    def test_each_drive_reads_its_own_best_leg_home(self):
        legs = _raw(LEGS)
        for loc in gss.LOCATIONS[1:]:
            for level, drive in self.LEVELS:
                best = float(re.search(rf"(?m)^sr_leg_dv_best_{drive}_{loc}_earth = \{{ value = ([\d.]+) \}}",
                                       legs).group(1))
                for dv, never in ((best - 0.01, True), (best + 0.01, False)):
                    w = World(_fleet(1, loc, colony=1, stage=1),
                              over=_readings({"sr_fl_1_drive_value": level, "sr_fl_1_dv_value": dv}))
                    with self.subTest(loc=loc, level=level, dv=dv):
                        self.assertEqual(w.call_trigger("sr_fl_1_cf_never_home"), never)
        w = World(_fleet(1, "kuiper", colony=1, stage=1),
                  over=_readings({"sr_fl_1_drive_value": 0, "sr_fl_1_dv_value": 0, "sr_fl_1_docked": True}))
        self.assertFalse(w.call_trigger("sr_fl_1_cf_never_home"))


class UnclaimedRuleTest(Texts):
    def test_each_stage_s_list_is_the_worlds_of_that_stage_or_lower(self):
        for stage in range(0, 6):
            body = _block(self.gen_triggers, f"sr_cf_unclaimed_upto_{stage}")
            listed = set(re.findall(r"NOT = \{ has_global_variable = sr_colony_(\w+) \}", body))
            with self.subTest(stage=stage):
                self.assertEqual(listed, {s.key for s in gss.SITES if s.stage <= stage})
                for site in gss.SITES:
                    claimed = {f"sr_colony_{s.key}": 1 for s in gss.SITES if s is not site}
                    w = World(gvars=claimed)
                    self.assertEqual(w.call_trigger(f"sr_cf_unclaimed_upto_{stage}"), site.stage <= stage, site.key)


class ReuseRuleTest(unittest.TestCase):
    """Finding B1: any Automatic launch, a player's as the AI's, sends a colony
    fleet waiting at Earth with no site in place of a new one, when its ships'
    stage and propellant serve; it pays back the new ship's price."""

    STUB = "sr_fl_cf_reuse|sr_fl_cf_launch|sr_fl_find_empty"

    def _store(self, vars, ai, depart=True, **extra):
        table = {"is_ai": ai, "sr_fl_4_may_depart_mars": depart, "is_at_war": False, **extra}
        w = World(vars, over=_readings(table), stub=self.STUB, lvars={"sr_cf_new_stage": 1})
        return w.run("sr_cf_store_fleet", LOC="mars", CODE=LOC_CODE["mars"])

    def test_a_waiting_fleet_goes_first_for_a_player_and_the_ai(self):
        for ai in (False, True):
            with self.subTest(ai=ai):
                w = self._store(_fleet(4, "earth", colony=1, stage=2), ai)
                self.assertEqual(w.called("sr_fl_cf_reuse"), [{"N": "4", "LOC": "mars", "CODE": str(LOC_CODE["mars"])}])
                self.assertEqual(w.called("sr_fl_find_empty"), [])

    def test_only_one_that_serves(self):
        for why, vars, depart in (("stage too low", _fleet(4, "earth", colony=1, stage=0), True),
                                  ("the leg is beyond it", _fleet(4, "earth", colony=1, stage=2), False),
                                  ("it has a site", _fleet(4, "earth", colony=1, stage=2, site="ceres"), True),
                                  ("a player's stack of two", _fleet(4, "earth", colony=2, stage=2), True),
                                  ("it is away", _fleet(4, "mars", colony=1, stage=2), True)):
            with self.subTest(why=why):
                w = self._store(vars, False, depart)
                self.assertEqual(w.called("sr_fl_cf_reuse"), [])
                self.assertEqual(w.called("sr_fl_find_empty"), [{}])

    def test_not_one_an_enemy_bound_there_outpaces(self):
        """Stage 3: an Automatic launch sends no reused fleet that an enemy fleet
        at the location or bound there would catch at the fleet's own drive
        (sr_fl_cf_outpaced): the new ship would fly at ours, the reused one at its own."""
        for war, bound, reused in ((False, True, True), (True, False, True), (True, True, False)):
            with self.subTest(war=war, bound=bound):
                w = self._store(_fleet(4, "earth", colony=1, stage=2), False, is_at_war=war,
                                sr_cf_enemy_pace_bound=bound, sr_fl_4_drive_value=0)
                self.assertEqual(bool(w.called("sr_fl_cf_reuse")), reused)
        body = _flat(_block(_strip(_raw(ROOT / "common/scripted_triggers/sr_fleet_triggers.txt")), "sr_fl_cf_outpaced"))
        for pace in range(4):
            self.assertIn(f"sr_cf_enemy_pace_bound = {{ CODE = $CODE$ PACE = {pace} }}", body)
        self.assertIn("sr_fl_$N$_drive_value >= 3", body)

    def test_an_ai_s_stack_may_go(self):
        """An AI that inherits a player's stack has no other orders for it, so
        its next launch sends it; the ships left found there (LandRuleTest)."""
        w = self._store(_fleet(4, "earth", colony=2, stage=2), True)
        self.assertEqual(len(w.called("sr_fl_cf_reuse")), 1)

    def test_reuse_pays_back_the_ship_s_own_goal_and_takes_the_world_s_stage(self):
        """Review of Stage 3, finding 3: the ship's own stage goal comes back
        (until then the world's), and the ship is the world's stage from then
        on, so the total paid is the world's cost and Found's refund reads it.
        A stage-2 ship (525) reused for a stage-1 world (450, no premium):
        525 paid to build it, 450 spent by the launch, 525 back."""
        goal = gss.STAGE_GOALS
        w = World({**_fleet(4, "earth", colony=1, stage=2), "sr_progress_solar_colonization": 1000 - goal[1]},
                  lvars={"sr_cf_new_goal": goal[1], "sr_cf_new_stage": 1}, stub="sr_fl_cf_send",
                  on_call={"sr_fl_cf_send": lambda world, args: world.vars.update({"sr_fl_4_arrive": 40})})
        w.run("sr_fl_cf_reuse", N=4, LOC="mars", CODE=LOC_CODE["mars"])
        self.assertEqual(w.vars["sr_progress_solar_colonization"], 1000 - goal[1] + goal[2])
        self.assertEqual(goal[2] + (goal[1] - goal[2]), goal[1])
        self.assertEqual(w.vars["sr_fl_4_colony_stage"], 1)
        self.assertEqual(w.num("sr_fl_4_cf_ship_goal"), goal[1])
        self.assertEqual(w.lvars["sr_cf_new_arrive"], 10)


class SlotRuleTest(unittest.TestCase):
    """Finding E: with every slot taken, a world beyond the Moon still launches
    when a colony fleet waiting at Earth may go in the new one's place; the
    same test as the reuse (sr_fl_cf_find_reuse), so no launch spends progress
    with no fleet to fill."""

    def _slot_for(self, vars, free=False, depart=True):
        table = {"sr_colonies_full_enabled": True, "sr_fl_has_free_slot": free, "sr_fl_3_may_depart_mars": depart,
                 "is_at_war": False, "is_ai": False}
        return World(vars, over=_readings(table)).call_trigger("sr_cf_slot_for_mars_1")

    def test_a_free_slot_or_a_fleet_that_serves(self):
        self.assertTrue(self._slot_for({}, free=True))
        self.assertFalse(self._slot_for({}))
        self.assertTrue(self._slot_for(_fleet(3, "earth", colony=1, stage=1)))
        self.assertFalse(self._slot_for(_fleet(3, "earth", colony=1, stage=0)))
        self.assertFalse(self._slot_for(_fleet(3, "earth", colony=1, stage=1), depart=False))
        self.assertFalse(self._slot_for(_fleet(3, "earth", colony=1, stage=1, site="ceres")))
        self.assertFalse(self._slot_for(_fleet(3, "earth", colony=2, stage=1)), "a player's stack waits for orders")
        w = World(_fleet(3, "earth", colony=1, stage=1),
                  over=_readings({"sr_colonies_full_enabled": True, "sr_fl_has_free_slot": False,
                                  "sr_fl_3_may_depart_mars": True, "sr_fl_3_strength": 2, "is_at_war": False,
                                  "is_ai": False}))
        self.assertFalse(w.call_trigger("sr_cf_slot_for_mars_1"), "an escorted fleet is no reuse")

    def test_simple_reads_its_six_slots(self):
        w = World({f"sr_cf_{n}_site": 1 for n in range(1, 7)}, over=_readings({"sr_colonies_full_enabled": False}))
        self.assertFalse(w.call_trigger("sr_cf_slot_for_mars_1"))
        del w.vars["sr_cf_4_site"]
        self.assertTrue(w.call_trigger("sr_cf_slot_for_mars_1"))


class LandRuleTest(unittest.TestCase):
    """Stage 3's arrival rule (Finding B2 before it): a programme fleet at its
    location founds its own world, then every other world there its ships may
    found, one a ship; an AI's fleet with no site founds what it may there; a
    player's fleet with no site founds nothing by itself (Found is the
    player's); any waits while an enemy fleet is there; a programme fleet with
    nothing there to found loses its site and is told of once."""

    def _world(self, vars, free, player=True, enemy=False):
        free = set(free)
        on_call = {f"sr_site_found_{k}": (lambda world, args, k=k: free.discard(k)) for k in SITE}
        over = _readings({"is_player": player, "is_ai": not player, "sr_fl_1_enemy_here": enemy},
                         sr_cf_targetable_=lambda name: name[len("sr_cf_targetable_"):] in free)
        return World(vars, over=over, on_call=on_call,
                     stub=r"sr_cf_after_found|sr_fl_clear_at|sr_cf_note_diverted"), free

    def _founded(self, w):
        return [k[len("sr_site_found_"):] for k, _a in w.calls if k.startswith("sr_site_found_")]

    def test_a_player_s_fleet_with_no_site_waits_for_found(self):
        for vars, free in ((_fleet(1, "mars", colony=2, stage=1), {"olympus_mons"}),
                           (_fleet(1, "earth", colony=1, stage=1), {"shackleton"})):
            w, left = self._world(vars, free)
            for _tick in range(3):
                w.run("sr_fl_cf_land_at", N=1)
            with self.subTest(loc=vars["sr_fl_1_loc"]):
                self.assertEqual(self._founded(w), [])
                self.assertEqual(left, free)
                self.assertEqual(w.vars["sr_fl_1_colony"], vars["sr_fl_1_colony"])
                self.assertEqual(w.events, [])

    def test_an_ai_fleet_with_no_site_founds_what_is_free(self):
        w, free = self._world(_fleet(1, "mars", colony=2, stage=1), {"olympus_mons"}, player=False)
        w.run("sr_fl_cf_land_at", N=1)
        self.assertEqual(self._founded(w), ["olympus_mons"])
        self.assertEqual(w.vars["sr_fl_1_colony"], 1)
        self.assertEqual(w.events[-1][0], "log")      # the self-check's OK line, once a game
        self.assertNotIn(("event", "space_race_events.92"), w.events)
        # a world there comes free: the next tick founds it with the last ship
        free.add("hellas_planitia")
        w.calls.clear()
        w.run("sr_fl_cf_land_at", N=1)
        self.assertEqual(self._founded(w), ["hellas_planitia"])
        self.assertEqual(w.called("sr_fl_clear_at"), [{"N": "1"}])

    def test_its_own_world_first_then_the_others_for_the_ai_alone(self):
        """Review of Stage 3, finding 3: the loop asks again before each ship
        whether the fleet founds by itself. The first founding ends a programme
        fleet's errand, so a player's ships left aboard wait for Found; an AI's
        found on. (Stage 3 as first built founded them all for a player too; a
        programme fleet of a player's now carries one ship, so this is the
        defensive case.)"""
        for player, want, left in ((True, ["utopia_planitia"], 2), (False, ["utopia_planitia", "valles_marineris"], 1)):
            w, _ = self._world(_fleet(1, "mars", colony=3, stage=1, site="utopia_planitia"),
                               {"valles_marineris", "utopia_planitia"}, player=player)
            w.run("sr_fl_cf_land_at", N=1)
            with self.subTest(player=player):
                self.assertEqual(self._founded(w), want)
                self.assertEqual(w.vars["sr_fl_1_colony"], left)
                self.assertNotIn("sr_fl_1_colony_site", w.vars)
                self.assertEqual(w.called("sr_cf_note_diverted"), [])
                self.assertEqual(w.events.count(("event", "space_race_events.92")), 0)

    def test_a_diversion_sends_one_notice_and_ends_the_errand(self):
        """Review of Stage 3, finding 3: a programme fleet whose world was taken
        founds another there and is told of that once; the ships left aboard
        send no waiting notice in the same pass (both .92s showed its text)."""
        w, _ = self._world(_fleet(1, "mars", colony=2, stage=1, site="utopia_planitia"), {"valles_marineris"})
        del w.stub
        w.stub = re.compile(r"sr_cf_after_found|sr_fl_clear_at")
        w.on_call["sr_site_found_valles_marineris"] = lambda world, args: None
        w.run("sr_fl_cf_land_at", N=1)
        self.assertEqual(self._founded(w), ["valles_marineris"])
        self.assertEqual(w.events.count(("event", "space_race_events.92")), 1)
        self.assertIn("sr_cf_notice_founded", w.vars)
        self.assertNotIn("sr_cf_notice_waiting", w.vars)
        self.assertNotIn("sr_fl_1_colony_site", w.vars)

    def test_only_worlds_of_its_stage_or_lower(self):
        w, _ = self._world(_fleet(1, "inner", colony=1, stage=2), {"mercury"}, player=False)
        w.run("sr_fl_cf_land_at", N=1)
        self.assertEqual(self._founded(w), [])
        self.assertEqual(w.events, [])

    def test_at_earth_a_free_moon_site_is_founded_by_the_ai(self):
        w, _ = self._world(_fleet(1, "earth", colony=1, stage=1), {"shackleton"}, player=False)
        w.run("sr_fl_cf_land_at", N=1)
        self.assertEqual(self._founded(w), ["shackleton"])

    def test_an_enemy_fleet_there_holds_it_with_no_notice(self):
        w, _ = self._world({**_fleet(1, "mars", colony=1, stage=1, site="valles_marineris"), "sr_fl_1_cf_wait": 5},
                           {"valles_marineris"}, enemy=True)
        w.run("sr_fl_cf_land_at", N=1)
        self.assertEqual(self._founded(w), [])
        self.assertEqual(w.events, [])
        self.assertEqual(w.vars["sr_fl_1_colony_site"], SITE["valles_marineris"].index)
        self.assertNotIn("sr_fl_1_cf_wait", w.vars)

    def test_a_programme_fleet_with_nothing_to_found_is_told_of_once(self):
        for player in (True, False):
            w, _ = self._world(_fleet(1, "mars", colony=1, stage=1, site="valles_marineris"), set(), player=player)
            for _tick in range(3):
                w.run("sr_fl_cf_land_at", N=1)
            with self.subTest(player=player):
                self.assertNotIn("sr_fl_1_colony_site", w.vars)
                self.assertEqual(w.events.count(("event", "space_race_events.92")), 1 if player else 0)
                if player:
                    self.assertEqual(w.vars["sr_cf_notice_target"], SITE["valles_marineris"].index)


class GoTakesInHandRuleTest(unittest.TestCase):
    """Review of Stage 3, finding 1: the player's Go ends a programme fleet's
    errand (sr_fl_cf_drop_errand), so a fleet sent elsewhere founds nowhere by
    itself, is in no inbound record and waits for Found. The programme's own
    launch and the AI's orders dispatch without it."""

    MARKS = ("colony_site", "cf_wait", "cf_held", "cf_prey")

    def test_a_programme_fleet_sent_home_waits_for_found_at_earth(self):
        vars = {**_fleet(1, "jupiter", colony=1, stage=2, site="ganymede", cf_wait=3, cf_held=3, cf_prey=3),
                "sr_fl_dest_pick_1": LOC_CODE["earth"]}
        w = World(vars, over=_readings({"sr_fl_1_may_depart_earth": True}), stub="sr_fl_dispatch")
        w.run("sr_fl_go_at", N=1)
        self.assertEqual(w.called("sr_fl_dispatch"), [{"N": "1", "LOC": "earth", "CODE": str(LOC_CODE["earth"])}])
        for k in self.MARKS:
            self.assertNotIn(f"sr_fl_1_{k}", w.vars)
        # it lands at Earth with a Moon world free: no founding by itself, no notice
        w.vars["sr_fl_1_loc"] = LOC_CODE["earth"]
        free = {"shackleton"}
        land = World(w.vars, over=_readings({"is_player": True, "is_ai": False},
                                            sr_cf_targetable_=lambda name: name[len("sr_cf_targetable_"):] in free),
                     stub=r"sr_site_found_\w+|sr_cf_after_found|sr_fl_clear_at|sr_cf_note_diverted")
        land.run("sr_fl_cf_land_at", N=1)
        self.assertEqual([k for k, _a in land.calls if k.startswith("sr_site_found_")], [])
        self.assertEqual((land.events, land.vars["sr_fl_1_colony"]), ([], 1))
        # nor is it in Ganymede's inbound record while it flies
        flying = World({**_fleet(1, colony=1, stage=2), "sr_fl_1_dest": 1, "sr_fl_1_arrive": 40},
                       stub="sr_cf_note_inbound_by_index")
        flying.run("sr_fl_cf_note_at", N=1)
        self.assertEqual(flying.called("sr_cf_note_inbound_by_index"), [])

    def test_go_refused_or_a_warfleet_changes_nothing_else(self):
        vars = {**_fleet(1, "jupiter", colony=1, stage=2, site="ganymede"), "sr_fl_dest_pick_1": LOC_CODE["earth"]}
        w = World(vars, over=_readings({"sr_fl_1_may_depart_earth": False}), stub="sr_fl_dispatch")
        w.run("sr_fl_go_at", N=1)
        self.assertEqual((w.called("sr_fl_dispatch"), w.vars["sr_fl_1_colony_site"]), ([], SITE["ganymede"].index))

    def test_only_the_player_s_go_drops_it(self):
        text = _strip(_raw(ROOT / "common/scripted_effects/sr_fleets_generated.txt"))
        go = _flat(_block(text, "sr_fl_go_at"))
        self.assertEqual(go.count("sr_fl_cf_drop_errand = { N = $N$ }"), len(gsf.LOCATIONS))
        for name in ("sr_fl_dispatch", "sr_fl_cf_send", "sr_fl_ai_cf_orders_at"):
            effects = _strip(_raw(SHIP_EFFECTS)) + _strip(_raw(ROOT / "common/scripted_effects/sr_fleet_effects.txt"))
            with self.subTest(effect=name):
                self.assertNotIn("sr_fl_cf_drop_errand", _flat(_block(effects, name)))
        sgui = _flat(_block(_strip(_raw(SGUIS)), "sr_fleet_go_sgui"))
        self.assertIn("if = { limit = { sr_fl_op_check = { TEST = cf_programme } } custom_tooltip = sr_fl_go_programme_tt }", sgui)


class WaitCheckRuleTest(unittest.TestCase):
    """Finding G: the self-check's wait mark is each slot's own, so one slot's
    founding doesn't clear another's."""

    def test_a_slot_that_could_found_for_two_months_is_broken(self):
        month = {"te_history_month_index": 10}
        table = {"sr_fl_1_can_found": True, "sr_fl_2_can_found": True}
        over = _readings(table, te_history_month_index=lambda _n: month["te_history_month_index"])
        w = World({**_fleet(1, "mars", colony=1, stage=1, site="olympus_mons"),
                   **_fleet(2, "mars", colony=1, stage=1, site="ceres")}, over=over)
        w.run("sr_cf_ship_wait_check", N=1)
        self.assertEqual(w.vars["sr_fl_1_cf_wait"], 10)
        # slot 2 founds: slot 1's mark stays
        w.lvars["sr_cf_land_slot"] = 2
        w.run("sr_cf_ship_found_ok", N=2)
        self.assertEqual(w.vars["sr_fl_1_cf_wait"], 10)
        month["te_history_month_index"] = 12
        w.run("sr_cf_ship_wait_check", N=1)
        self.assertTrue(any(kind == "log" and "BROKEN colony_ship_found" in text for kind, text in w.events))
        self.assertIn("sr_cf_ship_found2_broken_logged", w.gvars)

    def test_a_player_s_fleet_with_no_site_is_never_marked(self):
        """Stage 3: such a fleet waits for its player's Found, so sitting where it
        may found is no fault of the landing pass; the AI's still is."""
        for ai, marked in ((False, False), (True, True)):
            w = World(_fleet(1, "mars", colony=1, stage=1),
                      over=_readings({"sr_fl_1_can_found": True, "te_history_month_index": 10, "is_ai": ai}))
            w.run("sr_cf_ship_wait_check", N=1)
            with self.subTest(ai=ai):
                self.assertEqual("sr_fl_1_cf_wait" in w.vars, marked)

    def test_a_fleet_that_can_t_found_loses_its_mark(self):
        w = World({**_fleet(1, "mars", colony=1, stage=1), "sr_fl_1_cf_wait": 3},
                  over=_readings({"sr_fl_1_can_found": False, "te_history_month_index": 10}))
        w.run("sr_cf_ship_wait_check", N=1)
        self.assertNotIn("sr_fl_1_cf_wait", w.vars)


class EligibilityRuleTest(unittest.TestCase):
    """The coordinator's D1 and D2. D2: an enemy fleet at Earth holds a colony
    ship for a world beyond the Moon, not the Moon's. D1: under Full a world of
    the Asteroid Belt whose leg is read from another body launches on the
    location's reach alone, with no window of its own; under Simple and Races
    Only it keeps its window."""

    def _over(self, full=True, enemy=False, **extra):
        table = {"sr_colonies_full_enabled": full, "sr_earth_hostile_present": enemy,
                 "sr_progress_solar_colonization_value": 1000, "sr_cf_horizon_months": 100,
                 "sr_cf_has_free_slot": True, "is_at_war": False, **extra}
        return _readings(table, sr_cf_targetable_=True, sr_cf_departs_=True, sr_cf_goal_=1, sr_cf_cost_=1,
                         sr_transit_months_=1, sr_cf_reach_=True)

    def test_an_enemy_at_earth_holds_all_but_the_moon(self):
        for key in ("valles_marineris", "shackleton", "ceres", "sedna"):
            for enemy in (False, True):
                w = World(over=self._over(enemy=enemy))
                with self.subTest(site=key, enemy=enemy):
                    self.assertEqual(w.call_trigger(f"sr_cf_eligible_{key}"),
                                     not enemy or SITE[key] in gss.LUNAR)
        # under Simple an enemy fleet at Earth holds nothing here
        w = World(over=self._over(full=False, enemy=True))
        self.assertTrue(w.call_trigger("sr_cf_eligible_valles_marineris"))

    def test_belt_worlds_off_the_location_s_leg_have_no_window_under_full(self):
        riders = {s.key for s in gss.SITES if gss.rides_location_leg(s)}
        self.assertEqual(riders, {"vesta", "psyche", "pallas", "hygiea"})
        for key in sorted(riders | {"ceres"}):
            for full in (True, False):
                over = _readings({"sr_colonies_full_enabled": full, f"sr_launch_target_cost_{key}": 99,
                                  "sr_launch_never": 99})
                with self.subTest(site=key, full=full):
                    self.assertEqual(World(over=over).call_trigger(f"sr_cf_departs_{key}"), full and key in riders)
            if key not in riders:
                continue
            for full in (True, False):
                table = {"sr_colonies_full_enabled": full, f"sr_cf_arrival_{key}": 30, f"sr_cf_goal_{key}": 40,
                         f"sr_cf_cost_{key}": 40}
                w = World({"sr_progress_solar_colonization": 100}, over=_readings(table),
                          stub="sr_cf_store_new|sr_launch_window_gate_check")
                call = re.search(rf"sr_cf_dispatch_leg = \{{ KEY = {key} [^}}]*\}}",
                                 _raw(ROOT / gss.EFFECTS_OUT)).group(0)
                args = dict(re.findall(r"(\w+) = (\w+)", call.split("{", 1)[1]))
                w.run("sr_cf_dispatch_leg", **args)
                with self.subTest(dispatch=key, full=full):
                    self.assertEqual(len(w.called("sr_launch_window_gate_check")), 0 if full else 1)
                    self.assertEqual(w.vars["sr_progress_solar_colonization"], 60)
                    self.assertEqual(w.called("sr_cf_store_new"), [{"LOC": "asteroids", "CODE": str(LOC_CODE["asteroids"])}])


class HoldRuleTest(unittest.TestCase):
    """Finding C: Colony Fleets names what holds our next colony ship under Full,
    read live: an enemy fleet at Earth (1), no slot (2), a target never in reach
    on our drive (3), out of reach this month (4)."""

    def _hold(self, target=None, full=True, enemy=False, free=True, idle=False, **extra):
        table = {"sr_colonies_full_enabled": full, "sr_solar_colonization_running": True,
                 "sr_earth_hostile_present": enemy, "sr_cf_has_free_slot": free,
                 "sr_fl_cf_any_idle_at_earth": idle, "sr_drive_level": 0, "is_at_war": False, **extra}
        vars = {"sr_cf_target": SITE[target].index} if target else {}
        return World(vars, over=_readings(table)).num("sr_cf_hold_value")

    def test_worked_cases(self):
        self.assertEqual(self._hold(), 0)
        self.assertEqual(self._hold("valles_marineris", enemy=True), 1)
        self.assertEqual(self._hold(enemy=True), 1)
        self.assertEqual(self._hold("shackleton", enemy=True), 0)
        self.assertEqual(self._hold("valles_marineris", free=False), 2)
        self.assertEqual(self._hold(free=False), 2)
        self.assertEqual(self._hold(free=False, idle=True), 0)
        self.assertEqual(self._hold("shackleton", free=False), 0)
        # chemical rockets: 13 km/s, the Kuiper Belt's best month 14.5
        self.assertEqual(self._hold("sedna"), 3)
        self.assertEqual(self._hold("sedna", sr_drive_level=1, sr_leg_dv_fusion_earth_kuiper=20), 0)
        self.assertEqual(self._hold("sedna", sr_drive_level=1, sr_leg_dv_fusion_earth_kuiper=61), 4)
        self.assertEqual(self._hold("ceres", sr_leg_dv_chemical_earth_asteroids=14), 4)
        self.assertEqual(self._hold("ceres", sr_leg_dv_chemical_earth_asteroids=12), 0)
        self.assertEqual(self._hold("valles_marineris", full=False, enemy=True, free=False), 0)
        # Stage 2 (§ 5): an enemy fleet at the target's location or bound there (5),
        # named after never in reach (3) and before out of reach this month (4)
        # Since the stage's review a soft hold: an enemy fleet there or bound there that
        # is at least as fast as our drive (sr_cf_fast_enemy_bound), or any where our
        # colony ties the ship (sr_loc_tied_<loc>)
        war = {"is_at_war": True, "sr_loc_ai_enemy_fleets_mars": 0, "sr_loc_hostile_inbound_strength_mars": 0,
               "sr_leg_dv_chemical_earth_mars": 12, "sr_cf_fast_enemy_bound": False, "sr_loc_tied_mars": False}
        fast = {**war, "sr_loc_ai_enemy_fleets_mars": 3, "sr_cf_fast_enemy_bound": True}
        self.assertEqual(self._hold("valles_marineris", **war), 0)
        self.assertEqual(self._hold("valles_marineris", **fast), 5)
        self.assertEqual(self._hold("valles_marineris", **{**war, "sr_loc_hostile_inbound_strength_mars": 2,
                                                           "sr_cf_fast_enemy_bound": True}), 5)
        # a slower enemy fleet there holds nothing; where our colony ties the ship it does
        self.assertEqual(self._hold("valles_marineris", **{**war, "sr_loc_ai_enemy_fleets_mars": 3}), 0)
        self.assertEqual(self._hold("valles_marineris", **{**war, "sr_loc_ai_enemy_fleets_mars": 3,
                                                           "sr_loc_tied_mars": True}), 5)
        self.assertEqual(self._hold("valles_marineris", **{**fast, "is_at_war": False}), 0)
        self.assertEqual(self._hold("valles_marineris", **{**war, "sr_leg_dv_chemical_earth_mars": 14}), 4)
        self.assertEqual(self._hold("valles_marineris", **{**fast, "sr_leg_dv_chemical_earth_mars": 14}), 5)
        kuiper = {"is_at_war": True, "sr_loc_ai_enemy_fleets_kuiper": 3, "sr_loc_hostile_inbound_strength_kuiper": 0,
                  "sr_cf_fast_enemy_bound": True, "sr_loc_tied_kuiper": False}
        self.assertEqual(self._hold("sedna", **kuiper), 3)
        # the Moon: no fleet goes, so no hold (decision D2)
        self.assertEqual(self._hold("shackleton", **{**war, "sr_loc_ai_enemy_fleets_earth": 3}), 0)

    def test_by_hand_names_its_own_two_holds(self):
        """Stage 3: By Hand holds while Earth is hostile to a colony fleet (an
        enemy fleet, or an enemy's Orbital Battlestation alone: 6) and with no
        slot and no colony fleet of the ship's stage waiting at Earth (7); the
        reach and war holds of Automatic don't apply."""
        hand = {"sr_cf_earth_hostile": False, "sr_cf_hand_stage": 1, "sr_cf_hand_has_room": True}
        w = lambda **x: World({"sr_cf_by_hand": 1}, over=_readings({"sr_colonies_full_enabled": True,  # noqa: E731
                                                                     "sr_solar_colonization_running": True, **hand, **x}))
        self.assertEqual(w().num("sr_cf_hold_value"), 0)
        self.assertEqual(w(sr_cf_earth_hostile=True).num("sr_cf_hold_value"), 6)
        self.assertEqual(w(sr_cf_hand_has_room=False).num("sr_cf_hold_value"), 7)
        self.assertEqual(w(sr_cf_hand_has_room=False, sr_cf_hand_stage=-1).num("sr_cf_hold_value"), 0)
        # the battlestation alone holds By Hand (sr_cf_earth_hostile, not sr_earth_hostile_present)
        earth = _block(_strip(_raw(ROOT / "common/script_values/space_race_values.txt")), "sr_cf_hold_value")
        self.assertIn("limit = { sr_cf_earth_hostile = yes }\n\t\t\tvalue = 6", earth)

    def test_the_line_names_each_hold(self):
        custom = _flat(_block(_strip(_raw(ROOT / "common/customizable_localization/sr_site_custom_loc.txt")),
                              "sr_cf_hold_why"))
        self.assertEqual(re.findall(r"sr_cf_hold_value = (\d) \} localization_key = (\w+)", custom),
                         [("1", "sr_cf_hold_enemy"), ("2", "sr_cf_hold_slots"), ("3", "sr_cf_hold_never"),
                          ("5", "sr_cf_hold_war"), ("6", "sr_cf_hold_hand_earth"), ("7", "sr_cf_hold_hand_slots")])
        self.assertTrue(custom.endswith("text = { localization_key = sr_cf_hold_month }"))


# ---- Stage 2: battles and being caught (colony ships design §§ 3.5, 5) ------------------

class AiEnemyWaitRuleTest(unittest.TestCase):
    """The AI's programme fleet of colony ships alone, waiting under an enemy
    fleet, keeps its site for sr_cf_ai_enemy_wait_months (6) from the month
    first seen so; then it gives up its site and takes C-9's orders: found if
    it can, else home, else delete (found there treated as never possible)."""

    def _month(self, w, month, enemy=True, home=True, never_home=True, site_here=True, earth_hostile=False):
        table = {"sr_fl_1_enemy_here": enemy, "sr_fl_1_can_found": False, "te_history_month_index": month,
                 "sr_fl_1_may_depart_earth": home, "sr_fl_1_cf_never_home": never_home,
                 "sr_fl_1_has_site_here": site_here, "sr_cf_earth_hostile": earth_hostile}
        w.over = _readings(table)
        w.calls.clear()
        return w.run("sr_fl_ai_cf_orders_at", N=1)

    def _world(self):
        return World(_fleet(1, "mars", colony=2, stage=1, site="valles_marineris"),
                     stub="sr_fl_dispatch|sr_fl_clear_at")

    def test_it_waits_six_months_then_goes_home(self):
        w = self._world()
        self._month(w, 100)
        self.assertEqual(w.vars["sr_fl_1_cf_held"], 100)
        for month in (101, 105):
            self._month(w, month)
            self.assertIn("sr_fl_1_colony_site", w.vars)
            self.assertEqual(w.called("sr_fl_dispatch"), [])
        self._month(w, 106)
        self.assertNotIn("sr_fl_1_colony_site", w.vars)
        self.assertEqual(w.called("sr_fl_dispatch"), [{"N": "1", "LOC": "earth", "CODE": "1"}])
        self.assertEqual(w.called("sr_fl_clear_at"), [])

    def test_no_way_home_it_waits_while_a_world_here_is_foundable(self):
        # Stage 2's review (the owner's C-9: delete only when neither is ever
        # possible): an enemy's presence is temporary, so a fleet that can't go
        # home but has a world here it may found once the enemy leaves stays.
        w = self._world()
        self._month(w, 100, home=False)
        for month in (106, 130):
            self._month(w, month, home=False)
            self.assertEqual(w.called("sr_fl_clear_at"), [])
            self.assertNotIn("sr_fl_1_colony_site", w.vars)
        # With no world here it may found, and no way home ever: deleted.
        self._month(w, 131, home=False, site_here=False)
        self.assertEqual(w.called("sr_fl_clear_at"), [{"N": "1"}])

    def test_it_waits_rather_than_fly_home_into_a_hostile_earth(self):
        # Stage 2's review: an enemy fleet at Earth, or an enemy's Orbital
        # Battlestation, catches every colony fleet there.
        w = self._world()
        self._month(w, 100, earth_hostile=True)
        self._month(w, 106, earth_hostile=True)
        self.assertEqual(w.called("sr_fl_dispatch"), [])
        self.assertEqual(w.called("sr_fl_clear_at"), [])
        self._month(w, 107)
        self.assertEqual(w.called("sr_fl_dispatch"), [{"N": "1", "LOC": "earth", "CODE": "1"}])

    def test_in_flight_the_mark_goes(self):
        w = self._world()
        self._month(w, 100)
        self.assertIn("sr_fl_1_cf_held", w.vars)
        del w.vars["sr_fl_1_loc"]
        w.vars["sr_fl_1_dest"] = 1
        self._month(w, 101)
        self.assertNotIn("sr_fl_1_cf_held", w.vars)

    def test_the_enemy_gone_the_mark_goes(self):
        w = self._world()
        self._month(w, 100)
        self._month(w, 103, enemy=False)
        self.assertNotIn("sr_fl_1_cf_held", w.vars)
        self.assertIn("sr_fl_1_colony_site", w.vars)
        # Back again: six months from then.
        self._month(w, 104)
        self._month(w, 109)
        self.assertIn("sr_fl_1_colony_site", w.vars)
        self._month(w, 110)
        self.assertNotIn("sr_fl_1_colony_site", w.vars)

    def test_the_wait_is_six_months(self):
        values = _raw(ROOT / "common/script_values/sr_fleet_values.txt")
        self.assertRegex(values, r"(?m)^sr_cf_ai_enemy_wait_months = \{ value = 6 \}")


class AiEscortRuleTest(unittest.TestCase):
    """Review of Stage 3, finding 5: an AI that inherits a player's escort
    carrying colony ships founds here with them if it can; otherwise the colony
    ships go and the fleet is a warfleet again, so its warships take the AI's
    orders (sr_fl_<n>_ai_military). Its strength is kept."""

    def _run(self, free, enemy=False, loc="mars", site=None):
        free = set(free)

        def over(name):
            if name == "sr_fl_1_can_found":
                return bool(free) and not enemy
            if name in ("is_ai", "sr_fl_1_has_site_here"):
                return True
            if name == "sr_fl_1_strength":
                return 3
            if name == "sr_fl_1_enemy_here":
                return enemy
            return None

        def found(world, args):
            free.pop()
            world.run("sr_fl_cf_found_site", N=1, KEY="valles_marineris", INDEX=SITE["valles_marineris"].index)
        vars = _fleet(1, loc, colony=2, stage=1, site=site, cf_held=3)
        w = World(vars, over=over, on_call={"sr_fl_cf_found_here_at": found},
                  stub=r"sr_site_found_\w+|sr_cf_after_found|sr_cf_note_diverted|sr_fl_clear_at|sr_fl_dispatch")
        return w.run("sr_fl_ai_cf_orders_at", N=1)

    def test_nothing_to_found_it_drops_its_colony_ships(self):
        for why, kw in (("no world here", dict(free=())), ("an enemy here", dict(free=("x",), enemy=True)),
                        ("a programme site", dict(free=(), site="valles_marineris"))):
            with self.subTest(why=why):
                w = self._run(**kw)
                for gone in ("colony", "colony_stage", "colony_site", "cf_held"):
                    self.assertNotIn(f"sr_fl_1_{gone}", w.vars)
                self.assertEqual(w.vars["sr_fl_1_loc"], LOC_CODE["mars"])
                self.assertEqual((w.called("sr_fl_clear_at"), w.called("sr_fl_dispatch")), ([], []))

    def test_a_world_here_it_founds_then_drops_the_rest(self):
        w = self._run(free=("x",))
        self.assertEqual(len(w.called("sr_fl_cf_found_here_at")), 1)
        self.assertEqual(len(w.called("sr_site_found_valles_marineris")), 1)
        self.assertNotIn("sr_fl_1_colony", w.vars)
        self.assertEqual(w.called("sr_fl_clear_at"), [])


class SendClearsMarksRuleTest(unittest.TestCase):
    """Stage 2's review (finding 5): a colony fleet sent on (a reused fleet at
    Earth) leaves its last location's wait marks behind, so it meets its next
    enemy with the AI's six months and the self-check's month whole."""

    def test_the_marks_go(self):
        vars = {**_fleet(1, "earth", colony=1, stage=1), "sr_fl_1_cf_held": 90, "sr_fl_1_cf_prey": 95}
        w = World(vars, lvars={"sr_cf_new_site": 12}, stub="sr_fl_dispatch").run(
            "sr_fl_cf_send", N=1, LOC="mars", CODE=3)
        self.assertNotIn("sr_fl_1_cf_held", w.vars)
        self.assertNotIn("sr_fl_1_cf_prey", w.vars)
        self.assertEqual(w.vars["sr_fl_1_colony_site"], 12)
        self.assertEqual(w.called("sr_fl_dispatch"), [{"N": "1", "LOC": "mars", "CODE": "3"}])


class WantsSlotRuleTest(unittest.TestCase):
    """The AI's merge to free a slot (sr_fl_ai_free_slot) waits for a world
    beyond the Moon its programme would launch for but for the slot: every
    term of the eligibility but the slot's."""

    def _over(self, **extra):
        table = {"sr_colonies_full_enabled": True, "sr_earth_hostile_present": False,
                 "sr_progress_solar_colonization_value": 1000, "sr_cf_horizon_months": 100,
                 "is_at_war": False, **extra}
        return _readings(table, sr_cf_targetable_=lambda n: n.endswith("_ceres"), sr_cf_departs_=True,
                         sr_cf_goal_=1, sr_cf_cost_=1, sr_transit_months_=1, sr_cf_reach_=True)

    def test_worked_cases(self):
        self.assertTrue(World(over=self._over()).call_trigger("sr_cf_any_wants_slot"))
        self.assertFalse(World(over=self._over(sr_progress_solar_colonization_value=0)).call_trigger(
            "sr_cf_any_wants_slot"))
        self.assertFalse(World(over=self._over(sr_earth_hostile_present=True)).call_trigger("sr_cf_any_wants_slot"))
        self.assertFalse(World(over=self._over(is_at_war=True, sr_loc_ai_enemy_fleets_asteroids=1,
                                               sr_loc_hostile_inbound_strength_asteroids=0,
                                               sr_cf_fast_enemy_bound=True, sr_loc_tied_asteroids=False)).call_trigger(
            "sr_cf_any_wants_slot"))
        # The Moon's worlds take no slot: one only there wants none.
        over = _readings({"sr_colonies_full_enabled": True, "sr_progress_solar_colonization_value": 1000,
                          "sr_cf_horizon_months": 100},
                         sr_cf_targetable_=lambda n: SITE[n[len("sr_cf_targetable_"):]] in gss.LUNAR,
                         sr_cf_departs_=True, sr_cf_goal_=1, sr_cf_cost_=1, sr_transit_months_=1, sr_cf_reach_=True)
        self.assertFalse(World(over=over).call_trigger("sr_cf_any_wants_slot"))


class WarGateRuleTest(unittest.TestCase):
    """§ 5: the programme sends no colony ship to a location where a fleet of a
    power at war with us, there or on its way, would catch it: since the stage's
    review a soft hold, "a better drive slips past". It holds for an enemy fleet
    at least as fast as our drive (sr_cf_fast_enemy_bound, run in
    test_space_fleet_battle.FastEnemyTest), or for any enemy fleet where our
    colony ties the ship (sr_loc_tied_<loc>); at peace nothing is read."""

    def test_worked_cases(self):
        def clear(**t):
            t = {"sr_loc_ai_enemy_fleets_mars": 0, "sr_loc_hostile_inbound_strength_mars": 0,
                 "sr_cf_fast_enemy_bound": False, "sr_loc_tied_mars": False, **t}
            return World(over=_readings(t)).call_trigger("sr_cf_war_clear_mars")
        self.assertTrue(clear(is_at_war=False, sr_loc_ai_enemy_fleets_mars=5, sr_cf_fast_enemy_bound=True))
        self.assertTrue(clear(is_at_war=True))
        # a slower enemy there or bound there: clear
        self.assertTrue(clear(is_at_war=True, sr_loc_ai_enemy_fleets_mars=0.5))
        self.assertTrue(clear(is_at_war=True, sr_loc_hostile_inbound_strength_mars=3))
        # one at least as fast (equal pace included): held
        self.assertFalse(clear(is_at_war=True, sr_loc_ai_enemy_fleets_mars=0.5, sr_cf_fast_enemy_bound=True))
        # where our colony ties the ship, any enemy there or bound there holds it
        self.assertFalse(clear(is_at_war=True, sr_loc_tied_mars=True, sr_loc_ai_enemy_fleets_mars=0.5))
        self.assertFalse(clear(is_at_war=True, sr_loc_tied_mars=True, sr_loc_hostile_inbound_strength_mars=3))
        self.assertTrue(clear(is_at_war=True, sr_loc_tied_mars=True))

    def test_each_location_reads_its_own_code(self):
        raw = Script.load().raw["trigger"]
        for loc in gss.LOCATIONS[1:]:
            with self.subTest(loc=loc):
                self.assertIn(f"sr_cf_fast_enemy_bound = {{ CODE = {gss.location_code(loc)} }}",
                              _flat(raw[f"sr_cf_war_clear_{loc}"]))

    def test_every_location_beyond_earth_has_one(self):
        for loc in gss.LOCATIONS[1:]:
            with self.subTest(loc=loc):
                self.assertIn(f"sr_cf_war_clear_{loc}", Script.load().raw["trigger"])


class CaughtCheckRuleTest(unittest.TestCase):
    """The self-check colony_ship_caught's BROKEN line: a fleet of colony ships
    alone that an enemy fleet would catch two months running (the caught pass
    after each battle tick should have reached it)."""

    def _check(self, w, month, exposed):
        w.over = _readings({"te_history_month_index": month, "any_in_global_list": exposed,
                            "sr_loc_held_mars": False})
        return w.run("sr_cf_caught_check", N=1)

    def test_two_months_exposed_is_broken(self):
        w = World(_fleet(1, "mars", colony=1, stage=1, drive=1))
        self._check(w, 10, True)
        self.assertEqual(w.vars["sr_fl_1_cf_prey"], 10)
        self._check(w, 10, True)   # the same month, a later tick: not yet
        self.assertFalse([t for k, t in w.events if k == "log"])
        self._check(w, 11, True)
        self.assertTrue(any(k == "log" and "BROKEN colony_ship_caught" in t for k, t in w.events))

    def test_no_longer_exposed_loses_its_mark(self):
        w = World(_fleet(1, "mars", colony=1, stage=1, drive=1))
        self._check(w, 10, True)
        self._check(w, 11, False)
        self.assertNotIn("sr_fl_1_cf_prey", w.vars)
        self.assertFalse([t for k, t in w.events if k == "log"])

    def test_the_catcher_test_is_the_pair_rule_for_an_avoid_unit(self):
        def catcher(strength=1, stance=3, pace=1, prey_pace=1, tied=0, loc=3):
            w = World({"sr_fl_1_loc": loc}, lvars={"sr_cf_prey_loc": 3, "sr_cf_prey_pace": prey_pace,
                                                    "sr_cf_prey_tied": tied},
                      over=_readings({"sr_fl_1_strength": strength, "sr_fl_1_stance_value": stance,
                                      "sr_fl_1_pace": pace}))
            return w.call_trigger("sr_fl_cf_catcher_at", (("N", "1"),))
        self.assertTrue(catcher())
        self.assertTrue(catcher(pace=2))
        self.assertFalse(catcher(prey_pace=2))
        self.assertTrue(catcher(prey_pace=2, tied=1))
        self.assertFalse(catcher(stance=1))
        self.assertFalse(catcher(strength=0.01))
        self.assertFalse(catcher(loc=4))


class CaughtTextTest(Texts):
    def test_the_lines_and_the_notice(self):
        raw = _raw(SHIP_EFFECTS)
        self.assertIn("TE_SELF_CHECK OK colony_ship_caught", raw)
        self.assertIn("TE_SELF_CHECK BROKEN colony_ship_caught", raw)
        caught = _flat(_block(self.ship, "sr_cf_caught_at"))
        # No one gains the ships, and the colony ships book no one dead.
        self.assertNotIn("sr_pers_lost", caught.replace("sr_fl_cf_shed_military_at", ""))
        self.assertIn("trigger_event = { id = space_race_events.92 days = 1 }", caught)
        self.assertIn("sr_fl_clear_at = { N = $N$ }", caught)
        self.assertIn("sr_cf_caught_check = { N = $N$ }", _flat(_block(self.ship, "sr_fl_cf_month_at")))



# ---- Stage 3: By Hand and Found (colony ships design §§ 3.1, 3.4, 6) -------------------

SGUIS = ROOT / "common/scripted_guis/sr_fleet_sguis.txt"


def _refusals(w, sgui):
    """The scripted GUI's is_valid, as the engine lists it: each custom_tooltip
    that fails, by its text; a hidden_trigger that fails refuses with no line."""
    body = _parse(_block(_block(_strip(_raw(SGUIS)), sgui).replace("\n\t", "\n"), "is_valid"))
    out = []
    for key, _op, v in body:
        if key == "custom_tooltip":
            if not w.holds([c for c in v if c[0] != "text"]):
                out.append(dict((k, x) for k, _o, x in v if k == "text")["text"])
        elif not w.cond(key, _op, v):
            out.append(f"<{key}>")
    return out


class ByHandRuleTest(unittest.TestCase):
    """§ 3.1: under By Hand a colony ship goes up at Earth once progress covers
    the goal of its stage (our target's, else the lowest stage we may target),
    one a month, into our colony fleet of that stage waiting at Earth, else a
    new fleet; it holds while Earth is hostile to a colony fleet (an enemy
    fleet, or an enemy's Orbital Battlestation alone), with no room, or with
    nothing to target, and keeps the progress staged meanwhile."""

    STUB = "sr_fl_strip_military_at|sr_launch_note_held"

    def _world(self, progress, vars=None, stage=1, hostile=False, free=True, **over):
        table = {"sr_cf_hand_stage": stage, "sr_cf_earth_hostile": hostile, "sr_earth_hostile_present": False,
                 "sr_fl_has_free_slot": free, "sr_drive_level": 0, **{f"sr_fl_{n}_dv_capacity": 10 for n in range(1, 10)},
                 **over}
        created = {"sr_fl_create": lambda w, a: w.vars.update({f"sr_fl_{a['N']}_loc": int(a["CODE"])})}
        return World({"sr_cf_by_hand": 1, "sr_progress_solar_colonization": progress, **(vars or {})},
                     over=_readings(table), stub=self.STUB, on_call=created)

    def test_a_ship_at_the_goal_of_its_stage_stacking_at_earth(self):
        goal = gss.STAGE_GOALS
        w = self._world(goal[1] + 10)
        w.run("sr_cf_build_by_hand")
        self.assertEqual(w.vars["sr_progress_solar_colonization"], 10)
        self.assertEqual((w.vars["sr_fl_1_loc"], w.vars["sr_fl_1_colony"], w.vars["sr_fl_1_colony_stage"]),
                         (LOC_CODE["earth"], 1, 1))
        self.assertEqual(w.vars["sr_fl_1_dv"], 10)
        self.assertNotIn("sr_fl_1_colony_site", w.vars)
        # the next month's ship of that stage joins it, with every slot taken
        w.vars["sr_progress_solar_colonization"] = goal[1]
        w.over = _readings({"sr_cf_hand_stage": 1, "sr_cf_earth_hostile": False, "sr_fl_has_free_slot": False,
                            "sr_drive_level": 0})
        w.run("sr_cf_build_by_hand")
        self.assertEqual((w.vars["sr_fl_1_colony"], w.vars["sr_progress_solar_colonization"]), (2, 0))
        self.assertNotIn("sr_fl_2_loc", w.vars)
        # a ship of another stage goes up in a fleet of its own
        w.vars["sr_progress_solar_colonization"] = goal[2]
        w.over = _readings({"sr_cf_hand_stage": 2, "sr_cf_earth_hostile": False, "sr_fl_has_free_slot": True,
                            "sr_fl_2_dv_capacity": 10, "sr_drive_level": 0})
        w.run("sr_cf_build_by_hand")
        self.assertEqual((w.vars["sr_fl_2_colony"], w.vars["sr_fl_2_colony_stage"]), (1, 2))
        self.assertEqual(w.vars["sr_fl_1_colony"], 2)

    def test_each_stage_s_price_is_its_goal(self):
        for stage, goal in gss.STAGE_GOALS.items():
            with self.subTest(stage=stage):
                self.assertEqual(self._world(0, stage=stage).num("sr_cf_hand_goal"), goal)
                w = self._world(goal - 1, stage=stage)
                w.run("sr_cf_build_by_hand")
                self.assertEqual(w.vars["sr_progress_solar_colonization"], goal - 1)
                self.assertEqual(w.called("sr_launch_note_held"), [{}])

    def test_the_holds_keep_progress(self):
        for why, over in (("an enemy fleet or battlestation at Earth", dict(hostile=True)),
                          ("no slot and no stack", dict(free=False)),
                          ("nothing to target", dict(stage=-1))):
            with self.subTest(why=why):
                w = self._world(5000, **over)
                w.run("sr_cf_build_by_hand")
                self.assertEqual(w.vars["sr_progress_solar_colonization"], 5000)
                self.assertNotIn("sr_fl_1_loc", w.vars)
                self.assertEqual(w.called("sr_launch_note_held"), [{}])
        # the battlestation alone (sr_cf_earth_hostile, which sr_earth_hostile_present misses)
        self.assertIn("NOT = { sr_cf_earth_hostile = yes }", _flat(_block(_strip(_raw(SHIP_EFFECTS)), "sr_cf_build_by_hand")))
        # a stack with its stage's ships leaves room with every slot taken; one with a site does not
        w = self._world(5000, _fleet(4, "earth", colony=1, stage=1, site="ceres"), free=False)
        self.assertFalse(w.call_trigger("sr_cf_hand_has_room"))
        w = self._world(5000, _fleet(4, "earth", colony=1, stage=1), free=False)
        self.assertTrue(w.call_trigger("sr_cf_hand_has_room"))
        w = self._world(5000, _fleet(4, "earth", colony=1, stage=0), free=False)
        self.assertFalse(w.call_trigger("sr_cf_hand_has_room"))

    def test_a_stack_takes_ships_only_at_earth_on_our_drive_now(self):
        """Review of Stage 3, findings 2 and 6 C: a new ship joins its stage's fleet
        only while that fleet waits at Earth and flies our drive now. A fleet of
        colony ships alone never refits, so a ship on a newer drive starts a fleet
        of its own; one at Jupiter is no stack. The room the hold line reads is
        the same test."""
        goal = gss.STAGE_GOALS[1]
        for why, fleet, level in (("an older drive", _fleet(4, "earth", colony=1, stage=1, drive=0), 1),
                                  ("away from Earth", _fleet(4, "jupiter", colony=1, stage=1, drive=0), 0)):
            with self.subTest(why=why):
                w = self._world(goal, fleet, free=False, sr_drive_level=level)
                self.assertFalse(w.call_trigger("sr_cf_hand_has_room"))
                w.run("sr_cf_build_by_hand")
                self.assertEqual((w.vars["sr_fl_4_colony"], w.vars["sr_progress_solar_colonization"]), (1, goal))
                w = self._world(goal, fleet, free=True, sr_drive_level=level)
                w.run("sr_cf_build_by_hand")
                self.assertEqual((w.vars["sr_fl_4_colony"], w.vars["sr_fl_1_colony"]), (1, 1))
        w = self._world(goal, _fleet(4, "earth", colony=1, stage=1, drive=1), free=False, sr_drive_level=1)
        w.run("sr_cf_build_by_hand")
        self.assertEqual(w.vars["sr_fl_4_colony"], 2)

    def test_the_stage_is_the_target_s_or_the_lowest_open(self):
        ceres, olympus = SITE["ceres"], SITE["olympus_mons"]
        w = World({"sr_cf_target": ceres.index}, over=_readings({}, sr_cf_targetable_=True))
        self.assertEqual(w.num("sr_cf_hand_stage"), ceres.stage)
        w = World({}, over=_readings({}, sr_cf_targetable_=lambda n: n.endswith(("_ceres", "_olympus_mons"))))
        self.assertEqual(w.num("sr_cf_hand_stage"), min(ceres.stage, olympus.stage))
        w = World({}, over=_readings({}, sr_cf_targetable_=False))
        self.assertEqual(w.num("sr_cf_hand_stage"), -1)

    def test_the_month_and_the_ai(self):
        """The launch month builds by hand under Full alone, after the bar; the AI
        never uses By Hand and drops it if it inherits it."""
        stub = "sr_cf_build_by_hand|sr_cf_dispatch_target|sr_launch_note_held|sr_cf_pick_auto"
        for ai, full, built in ((False, True, True), (False, False, False), (True, True, False)):
            w = World({"sr_cf_by_hand": 1, "sr_cf_target": 1}, stub=stub,
                      over=_readings({"is_ai": ai, "sr_colonies_full_enabled": full, "sr_launches_barred": False,
                                      "sr_cf_target_ready": True}))
            w.run("sr_cf_launch_month")
            with self.subTest(ai=ai, full=full):
                self.assertEqual(bool(w.called("sr_cf_build_by_hand")), built)
                self.assertEqual("sr_cf_by_hand" in w.vars, not ai)
                self.assertEqual(bool(w.called("sr_cf_dispatch_target")), not built)


class ByHandDisplayRuleTest(unittest.TestCase):
    """Review of Stage 3, finding 4: what Colony Fleets says under By Hand.
    (a) A fleet waiting at Earth under By Hand, or a stack of two or more under
    Automatic, awaits orders; a lone ship under Automatic waits for the next
    launch; a fleet that won't found by itself never reads that it waits for
    the enemy to leave. (b) With no target, By Hand's row replaces "chosen at
    launch". (c) The bar's goal is the next ship's price."""

    CUSTOM = ROOT / "common/customizable_localization/sr_fleets_generated_custom_loc.txt"

    def _when(self, vars, **table):
        body = _parse(_block(_strip(_raw(self.CUSTOM)), "sr_fl_1_cf_when"))
        w = World(vars, over=_readings({"is_ai": False, "sr_fl_1_has_site_here": False, **table}))
        for key, _op, v in body:
            if key != "text":
                continue
            trig = [c for c in v if c[0] == "trigger"]
            if not trig or w.holds(trig[0][2]):
                return dict((k, x) for k, _o, x in v if k == "localization_key")["localization_key"]

    def test_a_fleet_s_status(self):
        at_earth, waiting, enemy = ("je_space_race_widget_cf_fleet_at_earth", "je_space_race_widget_cf_fleet_waiting",
                                    "je_space_race_widget_cf_fleet_enemy")
        for why, vars, table, want in (
                ("By Hand, one ship at Earth", {**_fleet(1, "earth", colony=1, stage=1), "sr_cf_by_hand": 1}, {}, waiting),
                ("Automatic, a stack at Earth", _fleet(1, "earth", colony=2, stage=1), {}, waiting),
                ("Automatic, one ship at Earth", _fleet(1, "earth", colony=1, stage=1), {}, at_earth),
                ("a player's fleet with no site under an enemy", _fleet(1, "mars", colony=1, stage=1),
                 {"sr_fl_1_has_site_here": True, "sr_fl_1_enemy_here": True}, waiting),
                ("a programme fleet under an enemy", _fleet(1, "mars", colony=1, stage=1, site="valles_marineris"),
                 {"sr_fl_1_has_site_here": True, "sr_fl_1_enemy_here": True}, enemy)):
            with self.subTest(why=why):
                self.assertEqual(self._when(vars, **table), want)

    def test_the_next_ship_row_under_by_hand(self):
        gui = _strip(_raw(ROOT / "gui/journal_entry_widgets/space_race_widget.gui"))
        rows = re.findall(r"te_sr_cf_dest_row = \{\s*blockoverride \"dest_row\" \{\s*visible = \"([^\"]+)\"\s*tooltip = \"(\w+)\"", gui)
        by_tip = dict((tip, vis) for vis, tip in rows)
        hand0 = "ScriptValue('sr_disp_cf_by_hand'), '(CFixedPoint)0'"
        for tip in ("je_space_race_widget_cf_destination_auto", "je_space_race_widget_cf_destination_auto_contested"):
            self.assertIn(hand0, by_tip[tip])
        self.assertIn("ScriptValue('sr_disp_cf_by_hand'), '(CFixedPoint)1'", by_tip["je_space_race_widget_cf_destination_hand"])
        # By Hand reads 1 under Full alone: under Simple the setting is kept and does nothing
        for full, want in ((True, 1), (False, 0)):
            w = World({"sr_cf_by_hand": 1}, over=_readings({"sr_colonies_full_enabled": full}))
            self.assertEqual(w.num("sr_disp_cf_by_hand"), want)

    def test_the_bar_s_goal_is_the_next_ship_s_price(self):
        goal = gss.STAGE_GOALS
        moon = next(s for s in gss.SITES if s.stage == 0)
        base = {"sr_colonies_full_enabled": True, "sr_colonies_contested_enabled": True}
        # the landing site as target: Automatic's goal carries the discount, By Hand's ship doesn't
        vars = {"sr_cf_target": moon.index, f"sr_moon_site_{moon.key}": 1}
        over = _readings({**base, "sr_landing_site_factor": 0.75}, sr_cf_targetable_=True)
        self.assertEqual(World(vars, over=over).num("sr_solar_colonization_goal"), goal[0] * 0.75)
        self.assertEqual(World({**vars, "sr_cf_by_hand": 1}, over=over).num("sr_solar_colonization_goal"), goal[0])
        # no target: the lowest open stage's goal, not the global stage's
        over = _readings(base, sr_cf_targetable_=lambda n: n.endswith("_europa"))
        w = World({"sr_cf_by_hand": 1}, gvars={"sr_colonization_stage": 4}, over=over)
        self.assertEqual(w.num("sr_solar_colonization_goal"), goal[SITE["europa"].stage])
        # nothing to target: the global stage's, as before
        w = World({"sr_cf_by_hand": 1}, gvars={"sr_colonization_stage": 4}, over=_readings(base, sr_cf_targetable_=False))
        self.assertEqual(w.num("sr_solar_colonization_goal"), goal[4])


class FoundByHandRuleTest(unittest.TestCase):
    """§ 3.4: Found founds the world picked at the fleet's location with one
    colony ship, if the world is unclaimed, not in ruins, of the ships' stage or
    an earlier one, open to our programme, and no enemy fleet is there; the bar
    gets back what the ship was worth (its stage's goal) past the world's own
    goal, never below 0, and nothing at a programme fleet's own world."""

    def _world(self, vars, pick, enemy=False, open_=True, **over):
        """The real founding (sr_fl_cf_found_site), with the claim and its
        trailer stubbed and the slot's clear run as the engine's: the last ship
        of a fleet below the minimum strength clears every variable of the slot,
        its stage too (review of Stage 3, finding 6 A: a stub that never cleared
        the slot let the refund be read after the founding)."""
        founded = []
        on_call = {f"sr_site_found_{k}": (lambda w, a, k=k: founded.append(k)) for k in SITE}
        on_call["sr_fl_clear_at"] = lambda w, a: [w.vars.pop(v) for v in list(w.vars) if v.startswith(f"sr_fl_{a['N']}_")]
        table = {"scope:op": 1, "scope:pick": SITE[pick].index, "sr_colonies_contested_enabled": True,
                 "sr_fl_1_enemy_here": enemy, "sr_fl_minimum_strength": 0.05, **over}
        w = World({"sr_progress_solar_colonization": 0, **vars}, on_call=on_call,
                  stub=r"sr_cf_after_found|sr_cf_note_diverted", over=_readings(table, sr_cf_targetable_=open_))
        return w, founded

    def test_worked_cases(self):
        goal = gss.STAGE_GOALS
        vm = SITE["valles_marineris"]
        cases = {
            "a ship of the world's stage: nothing back": (_fleet(1, "mars", colony=2, stage=vm.stage), {}, ["valles_marineris"], 0),
            "a later stage's ship: the difference": (_fleet(1, "mars", colony=2, stage=vm.stage + 1), {},
                                                     ["valles_marineris"], goal[vm.stage + 1] - goal[vm.stage]),
            # A programme fleet's ship is of its own world's stage (a launch builds it so, a
            # reuse relabels it), so its own world returns nothing by the one rule; until the
            # review of Stage 3 a rule of its own returned nothing here for a later stage's ship.
            "the programme's own world: nothing back": (_fleet(1, "mars", colony=1, stage=vm.stage, site="valles_marineris"),
                                                        {}, ["valles_marineris"], 0),
            "a programme fleet's ship of a later stage: the difference, as any": (
                _fleet(1, "mars", colony=1, stage=vm.stage + 1, site="valles_marineris"), {}, ["valles_marineris"],
                goal[vm.stage + 1] - goal[vm.stage]),
            "an earlier stage's ship: refused": (_fleet(1, "mars", colony=1, stage=vm.stage - 1), {}, [], 0),
            "under an enemy fleet: refused": (_fleet(1, "mars", colony=1, stage=vm.stage), {"enemy": True}, [], 0),
            "a world not open to us: refused": (_fleet(1, "mars", colony=1, stage=vm.stage), {"open_": False}, [], 0),
            "elsewhere: refused": (_fleet(1, "asteroids", colony=1, stage=vm.stage + 1), {}, [], 0),
        }
        for why, (vars, kw, founded_want, back) in cases.items():
            with self.subTest(why=why):
                w, founded = self._world(vars, "valles_marineris", **kw)
                w.run("sr_fl_by_op", DO="found_pick")
                self.assertEqual(founded, founded_want)
                self.assertEqual(w.vars["sr_progress_solar_colonization"], back)
        # the refund is read before the founding takes the ship: the last ship's founding clears the slot
        w, _ = self._world(_fleet(1, "mars", colony=1, stage=vm.stage + 1), "valles_marineris")
        w.run("sr_fl_by_op", DO="found_pick")
        self.assertNotIn("sr_fl_1_colony_stage", w.vars)
        self.assertEqual(w.vars["sr_progress_solar_colonization"], goal[vm.stage + 1] - goal[vm.stage])
        # the landing site's discount comes back too: a Moon ship founding it
        moon = next(s for s in gss.SITES if s.stage == 0)
        w, founded = self._world({**_fleet(1, "earth", colony=1, stage=0), f"sr_moon_site_{moon.key}": 1}, moon.key,
                                 sr_landing_site_factor=0.75)
        w.run("sr_fl_by_op", DO="found_pick")
        self.assertEqual(founded, [moon.key])
        self.assertEqual(w.vars["sr_progress_solar_colonization"], goal[0] * 0.25)

    def test_the_popup_names_each_refusal(self):
        vm = SITE["valles_marineris"]
        w, _ = self._world(_fleet(1, "mars", colony=1, stage=vm.stage - 1), "valles_marineris", enemy=True,
                           open_=False, sr_cf_pick_unclaimed=True, sr_cf_pick_unruined=True)
        self.assertEqual(_refusals(w, "sr_fleet_found_on_sgui"),
                         ["sr_fl_req_found_stage_tt", "sr_fl_req_found_open_tt", "sr_fl_req_no_enemy_here_tt"])
        w, _ = self._world(_fleet(1, "mars", colony=1, stage=vm.stage), "valles_marineris")
        self.assertEqual(_refusals(w, "sr_fleet_found_on_sgui"), [])
        # Found on the page: greyed under an enemy fleet, with no world to found, or no ships
        w, _ = self._world(_fleet(1, "mars", colony=1, stage=vm.stage), "valles_marineris", enemy=True,
                           sr_fl_1_has_site_here=True)
        self.assertEqual(_refusals(w, "sr_fleet_found_sgui"), ["sr_fl_req_no_enemy_here_tt"])

    def test_the_popup_shows_what_the_click_pays(self):
        """Review of Stage 3, finding 3: the popup's Returns figure and the
        refund read the same two values, with no case of their own."""
        refund = _flat(_block(_strip(_raw(SHIP_EFFECTS)), "sr_fl_cf_found_refund"))
        self.assertEqual(refund, "set_local_variable = { name = sr_cf_refund value = { value = sr_fl_$N$_cf_ship_goal "
                                 "subtract = sr_cf_goal_$KEY$ min = 0 } }")
        row = "\n".join(gsf._found_row(1, SITE["venus"]))
        self.assertIn("Max_CFixedPoint( '(CFixedPoint)0', Subtract_CFixedPoint( "
                      "JournalEntry.GetCountry.MakeScope.ScriptValue('sr_fl_1_cf_ship_goal'), "
                      "JournalEntry.GetCountry.MakeScope.ScriptValue('sr_cf_goal_venus') ) )", row)

    def test_no_refund_on_landing_or_for_the_ai(self):
        """Found alone refunds: the landing pass (a programme fleet's, an AI's) does not."""
        land = _flat(_block(_strip(_raw(SHIP_EFFECTS)), "sr_fl_cf_land_at"))
        self.assertNotIn("sr_fl_cf_found_refund", land)
        self.assertEqual(len(re.findall(r"sr_fl_cf_found_refund = \{ N =", _strip(_raw(SHIP_EFFECTS)))), 1)


class NoticeSplitTest(Texts):
    """Stage 2's carry-over: the caught notice's variables are its own, apart
    from the waiting and diverted notices', and the .92 its first caught fleet
    triggered shows it (sr_cf_notice_caught_due, claimed in immediate), so a
    caught notice and a waiting or diverted one pending together each show once."""

    CAUGHT = ("sr_cf_notice_caught", "sr_cf_notice_caught_fleets", "sr_cf_notice_caught_target",
              "sr_cf_notice_loc", "sr_cf_notice_enemy", "sr_cf_notice_caught_due")

    def test_each_notice_clears_its_own(self):
        clear = _flat(_block(self.cf, "sr_cf_clear_notice"))
        clear_caught = _flat(_block(self.cf, "sr_cf_clear_notice_caught"))
        self.assertEqual(set(re.findall(r"remove_variable = (\w+)", clear_caught)), set(self.CAUGHT))
        self.assertEqual(set(re.findall(r"remove_variable = (\w+)", clear)),
                         {"sr_cf_notice_target", "sr_cf_notice_founded", "sr_cf_notice_waiting"})
        for name, text in (("sr_cf_note_diverted", self.cf), ("sr_cf_note_lost", self.cf),
                           ("sr_fl_cf_note_waiting", self.ship)):
            with self.subTest(effect=name):
                self.assertNotRegex(_flat(_block(text, name)), r"remove_variable = sr_cf_notice_(caught|loc|enemy)")
        caught = _flat(_block(self.ship, "sr_cf_caught_at"))
        self.assertNotRegex(caught, r"sr_cf_notice_(target|founded|waiting)\b")
        self.assertIn("set_variable = { name = sr_cf_notice_caught_due value = yes }", caught)

    def test_the_event_shows_the_caught_text_by_its_claim(self):
        events = _strip(_raw(ROOT / "events/space_race_events.txt"))
        body = _block(events, "space_race_events.92")
        top = body.replace("\n\t", "\n")
        immediate = _flat(_block(top, "immediate"))
        self.assertIn("remove_variable = sr_cf_notice_caught_due", immediate)
        self.assertIn("save_scope_value_as = { name = sr_cf_show_caught value = yes }", immediate)
        rest = top.replace(_block(top, "immediate"), "").replace(_block(top, "trigger"), "")
        # past its trigger and immediate, the event reads the claim, never the variable
        self.assertNotRegex(rest, r"has_variable = sr_cf_notice_caught\s")
        self.assertGreaterEqual(rest.count("exists = scope:sr_cf_show_caught"), 6)
        after = _flat(_block(top, "after"))
        self.assertEqual(after, "if = { limit = { exists = scope:sr_cf_show_caught } sr_cf_clear_notice_caught = yes } "
                                "else = { sr_cf_clear_notice = yes }")
        loc = _raw(ROOT / "localization/english/te_events_l_english.yml")
        line = re.search(r"(?m)^ space_race_events\.92\.d_caught:0 .*$", loc).group(0)
        self.assertIn("sr_cf_notice_caught_target_name", line)


if __name__ == "__main__":
    unittest.main()
