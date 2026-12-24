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


def _branch(text, limit):
    """The body of the branch whose limit is exactly `limit` (flattened text)."""
    m = re.search(rf"limit = \{{ {re.escape(limit)} \}}", text)
    assert m, f"no branch {limit}"
    depth = 1
    for i in range(m.end(), len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[m.end():i]
    raise AssertionError(f"unbalanced branch {limit}")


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
        if key == "always":
            return v == "yes"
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
        if key in ("set_variable", "set_local_variable", "set_global_variable", "change_variable",
                   "change_local_variable"):
            store = {"set_variable": self.vars, "change_variable": self.vars, "change_local_variable": self.lvars,
                     "set_local_variable": self.lvars, "set_global_variable": self.gvars}[key]
            if not isinstance(v, list):
                store[v] = 1
                return
            parts = {k: x for k, _o, x in v}
            if key in ("change_variable", "change_local_variable"):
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
        # § 14: every launch is a new fleet in the lowest empty slot, for a player
        # as for the AI; a store at Earth pays through the draw (DrawRuleTest).
        # With no empty slot it takes our lowest store's (the owner, 2026-12-05:
        # every month's progress goes aboard, so a store bigger than the cost
        # would otherwise hold every launch); StoreSlotRuleTest runs it.
        fleet = _flat(_block(self.ship, "sr_cf_store_fleet"))
        self.assertEqual(fleet, "sr_fl_find_empty = yes if = { limit = { local_var:sr_fl_n = 0 } "
                                "sr_fl_cf_find_store = yes if = { limit = { local_var:sr_fl_n > 0 } "
                                "sr_fl_by_local = { DO = cf_unstore } } } "
                                "if = { limit = { local_var:sr_fl_n > 0 } "
                                "sr_fl_cf_launch_by_local = { LOC = $LOC$ CODE = $CODE$ } }")

    def test_a_colony_ship_lands_the_month_today_s_fleet_would(self):
        launch = _flat(_block(self.ship, "sr_fl_cf_launch"))
        self.assertIn("sr_fl_create = { N = $N$ CODE = 1 }", launch)
        # § 14: it carries the world's goal, never the premium the launch spent
        self.assertIn("set_variable = { name = sr_fl_$N$_colony_strength value = local_var:sr_cf_new_goal }", launch)
        self.assertNotIn("colony_stage", launch)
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
                self.assertNotIn("sr_cf_new_stage", body)
                self.assertNotIn("STAGE", gss.cf_dispatch_call(site))
                self.assertIn(f"sr_cf_store_new = {{ LOC = {gss.fleet_location(site)} "
                              f"CODE = {gsf.LOCATIONS[[lc.key for lc in gsf.LOCATIONS].index(gss.fleet_location(site))].code} }}",
                              body)
        # § 14: the cost is spent through the draw (our stores first), before the
        # new fleet takes a slot, so a store drawn to nothing frees its own
        leg = _flat(_block(self.gen_effects, "sr_cf_dispatch"))
        self.assertIn("set_local_variable = { name = sr_cf_spend_amt value = var:sr_goal_before_colony } "
                      "sr_cf_spend = yes", leg)
        self.assertLess(leg.index("sr_cf_spend = yes"), leg.index("sr_cf_store_new"))
        self.assertNotIn("change_variable = { name = sr_progress_solar_colonization", leg)
        for name in ("sr_cf_found_now", "sr_cf_found_now_ungated"):
            with self.subTest(found_at_once=name):
                body = _flat(_block(self.gen_effects, name))
                self.assertIn("sr_cf_spend = yes", body)
                self.assertNotIn("change_variable = { name = sr_progress_solar_colonization", body)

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
                # § 14: our funds, the bar and our stores, cover the goal and the cost
                self.assertIn(f"sr_cf_funds >= sr_cf_cost_{site.key}", eligible)
                self.assertNotIn("sr_progress_solar_colonization_value", eligible)
                if site not in gss.LUNAR:
                    self.assertIn("sr_cf_slot_free_for = yes", eligible)


class FleetLocationTablesTest(unittest.TestCase):
    """gen_solar_sites' fleet locations, codes and leg bodies are gen_launch_windows.LOCATIONS',
    which gen_space_fleets reads: the Belt's and the Kuiper Belt's worlds a location each
    (2026-12-05), the rest the panel's groups."""

    def test_the_sites_tables_are_the_legs(self):
        self.assertEqual(gss.FLEET_LOCATIONS, tuple(lc.key for lc in glw.LOCATIONS))
        self.assertEqual(gss.FLEET_CODES, {lc.key: lc.code for lc in glw.LOCATIONS})
        self.assertEqual(gss.LEG_BODY, {lc.key: lc.body for lc in glw.LOCATIONS})
        self.assertEqual(gsf.FLEET_LOCATIONS, gss.FLEET_LOCATIONS)
        for site in gss.SITES:
            with self.subTest(site=site.key):
                loc = gss.fleet_location(site)
                self.assertIn(loc, gss.FLEET_LOCATIONS)
                if site.location in gss.SPLIT_LOCATIONS:
                    # Mercury has no window body (spec § 5.2): its legs are its own.
                    self.assertEqual((loc, gss.LEG_BODY[loc]), (gss.world_of(site), site.body or "mercury"))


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
            want = (f"OR = {{ NOT = {{ sr_colonies_full_enabled = yes }} AND = {{ sr_cf_reach_{gss.fleet_location(site)} = yes "
                    f"NOT = {{ sr_earth_hostile_present = yes }} sr_cf_war_clear_{gss.fleet_location(site)} = yes }} }}")
            with self.subTest(site=site.key):
                self.assertEqual(want in eligible, site not in gss.LUNAR)
        ready = _flat(_block(self.gen_triggers, "sr_cf_target_ready"))
        for site in gss.SITES:
            if site not in gss.LUNAR:
                self.assertIn(f"var:sr_cf_target = {site.index} sr_cf_targetable_{site.key} = yes "
                              "sr_cf_slot_free_for = yes "
                              f"OR = {{ NOT = {{ sr_colonies_full_enabled = yes }} "
                              f"AND = {{ sr_cf_reach_{gss.fleet_location(site)} = yes NOT = {{ sr_earth_hostile_present = yes }} "
                              f"sr_cf_war_clear_{gss.fleet_location(site)} = yes }} }}",
                              ready)

    def test_the_reach_compares_this_month_s_leg_with_the_drive_s_propellant(self):
        for loc in gss.FLEET_LOCATIONS[1:]:
            reach = _flat(_block(self.gen_triggers, f"sr_cf_reach_{loc}"))
            with self.subTest(loc=loc):
                for level, d in enumerate(self.DRIVES):
                    test = f"sr_drive_level >= {level}" if level == 3 else f"sr_drive_level = {level}"
                    self.assertIn(f"AND = {{ {test} sr_leg_dv_{d}_earth_{loc} <= sr_fl_capacity_{d} }}", reach)

    def test_what_chemical_rockets_reach(self):
        """At 13 km/s (the space-rules track, #2355) chemical rockets never reach
        a world of the Kuiper Belt or Pallas, and reach Ceres only in some months:
        the spec's "no Belt world on chemical" predates that track."""
        cap = self.capacity["chemical"]
        self.assertEqual(cap, 13)
        for loc in ("pluto", "eris", "makemake", "haumea", "sedna", "pallas"):
            self.assertGreater(min(self.dv[("chemical", "earth", loc)]), cap, loc)
        belt = self.dv[("chemical", "earth", "ceres")]
        self.assertLessEqual(min(belt), cap)
        self.assertGreater(max(belt), cap)
        # Mercury: straight from the parking orbit it is 15 to 17 km/s, never; by Venus flybys,
        # MESSENGER's route (test_launch_windows.MercuryFlybyTest), within reach in every month.
        self.assertLessEqual(max(self.dv[("chemical", "earth", "mercury")]), cap)
        for loc in ("venus", "mars", "jupiter", "saturn", "uranus", "neptune"):
            with self.subTest(loc=loc):
                self.assertLessEqual(min(self.dv[("chemical", "earth", loc)]), cap)

    def test_every_fusion_leg_is_within_reach(self):
        for loc in gss.FLEET_LOCATIONS[1:]:
            with self.subTest(loc=loc):
                self.assertLessEqual(max(self.dv[("fusion", "earth", loc)]), self.capacity["fusion"])

    def test_the_best_leg_home_and_out_is_the_month_s_minimum(self):
        for loc in gss.FLEET_LOCATIONS[1:]:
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
                # § 14: a save's ships become strength first, before any fleet lands
                self.assertLess(body.index("sr_fl_cf_points_migrate = yes"), body.index("sr_fl_tick_set"))

    def test_any_colony_fleet_founds_waits_for_an_enemy_or_waits(self):
        """Review of the colony ships PR: a fleet with no site founds too
        (LandRuleTest runs it)."""
        land = _flat(_block(self.ship, "sr_fl_cf_land_at"))
        # the loop asks again before each founding (review of Stage 3, finding 3)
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
        self.assertEqual({lc.key for lc in gsf.CLOSE_IN_LOCATIONS}, {gss.fleet_location(s) for s in gss.SITES})
        for lc in gsf.CLOSE_IN_LOCATIONS:
            loc = lc.key
            sites = [s for s in gss.SITES if gss.fleet_location(s) == loc]
            self.assertTrue(sites)
            # the location's branch of the one effect (not an effect a location)
            body = _branch(_flat(_block(self.fl_effects, "sr_fl_cf_found_here_at")), f"var:sr_fl_$N$_loc = {lc.code}")
            calls = re.findall(r"sr_fl_cf_found_claim = \{ N = \$N\$ KEY = (\w+) INDEX = (\d+) \}", body)
            with self.subTest(loc=loc):
                keys = [k for k, _ in calls]
                self.assertEqual(keys, [s.key for s in sites] * 2)
                for s in sites:
                    self.assertIn(f"sr_cf_targetable_{s.key} = yes", body)
                    # § 14: the world's goal at most the fleet's colony ship strength
                    self.assertIn(f"sr_fl_$N$_colony_strength_value >= sr_cf_goal_{s.key}", body)

    def test_the_chain_settles_the_slot_once_and_only_after_a_founding(self):
        """sr_fl_cf_found_site's two parts: the claim a world, the rest after the chain."""
        chain = _flat(_block(self.fl_effects, "sr_fl_cf_found_here_at"))
        self.assertTrue(chain.startswith("set_local_variable = { name = sr_cf_founded value = 0 }"))
        self.assertTrue(chain.endswith("if = { limit = { local_var:sr_cf_founded = 1 } sr_fl_cf_found_settle = { N = $N$ } }"))
        self.assertEqual(chain.count("sr_fl_cf_found_settle"), 1)
        claim = _flat(_block(self.ship, "sr_fl_cf_found_claim"))
        self.assertTrue(claim.startswith("set_local_variable = { name = sr_cf_founded value = 1 }"))
        self.assertEqual(_flat(_block(self.ship, "sr_fl_cf_found_site")),
                         "sr_fl_cf_found_claim = { N = $N$ KEY = $KEY$ INDEX = $INDEX$ } sr_fl_cf_found_settle = { N = $N$ }")

    def test_a_found_spends_the_goal_and_clears_an_empty_fleet(self):
        found = _flat(_block(self.ship, "sr_fl_cf_found_claim"))
        self.assertLess(found.index(gss.by_key_call("found", "$KEY$")), found.index("sr_cf_after_found = { INDEX = $INDEX$ }"))
        # the goal read before the founding, which may move the stage
        self.assertLess(found.index("name = sr_cf_found_cost value = sr_cf_goal_$KEY$"),
                        found.index(gss.by_key_call("found", "$KEY$")))
        self.assertIn("set_variable = { name = sr_fl_$N$_colony_strength value = { value = local_var:sr_cf_found_before "
                      "subtract = local_var:sr_cf_found_cost min = 0 } }", found)
        self.assertIn("limit = { sr_fl_$N$_strength < sr_fl_minimum_strength } sr_fl_clear_at = { N = $N$ }",
                      _flat(_block(self.ship, "sr_fl_cf_found_settle")))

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
        # The month first rounds a fleet's hulls whole (2026-12-05), skipping a
        # colony fleet alone, whose month is then its own.
        self.assertTrue(month.startswith("if = { limit = { sr_fl_$N$_exists = yes "
                                         "NOT = { sr_fl_$N$_colony_alone = yes } } "
                                         "sr_fl_whole_hulls_at = { N = $N$ } } "
                                         "if = { limit = { sr_fl_$N$_colony_alone = yes } "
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
        delete = orders.index("sr_fl_disband_at = { N = $N$ }")  # the player's Disband (#2387)
        self.assertLess(found, home)
        self.assertLess(home, delete)
        self.assertEqual(re.findall(r"sr_fl_dispatch = \{ N = \$N\$ LOC = (\w+)", orders), ["earth"])
        self.assertIn("sr_fl_$N$_cf_never_home = yes", orders)
        self.assertIn("AND = { var:sr_fl_$N$_loc = 1 NOT = { sr_any_site_unclaimed = yes } }", orders)

    def test_never_home_reads_the_best_month_s_leg_by_drive(self):
        for n in range(1, gsf.SLOTS + 1):
            never = _flat(_block(self.fl_triggers, f"sr_fl_{n}_cf_never_home"))
            with self.subTest(slot=n):
                self.assertIn(f"NOT = {{ sr_fl_{n}_docked = yes }}", never)
                for loc in gss.FLEET_LOCATIONS[1:]:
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
        for name in ("colony_ship_found", "colony_store_draw", "colony_points_migrated", "colony_ship_caught"):
            with self.subTest(check=name):
                self.assertIn(f"TE_SELF_CHECK OK {name}", raw)
                self.assertIn(f"TE_SELF_CHECK BROKEN {name}", raw)


# ---- Rules run on worked cases (review of the colony ships PR) ---------------------

SITE = {site.key: site for site in gss.SITES}
# The founding effects, one a shape of world (gss.FOUND), each called with the
# world's KEY; a caller with only the key reaches them through sr_site_by_key.
FOUND_NAMES = sorted(gss.FOUND.shapes())
FOUND_STUB = "|".join(FOUND_NAMES)


def _founds(w):
    """The worlds a World founded (its calls of FOUND's effects), in order."""
    return [a["KEY"] for k, a in w.calls if k in FOUND_NAMES]
LOC_CODE = {lc.key: lc.code for lc in gsf.LOCATIONS}


GOAL = gss.STAGE_GOALS


def _fleet(n, loc=None, strength=0, site=None, **more):
    """Slot n's variables: where it is (a location's key), its colony ship
    strength (§ 14: progress points), its site's key."""
    out = {}
    if loc:
        out[f"sr_fl_{n}_loc"] = LOC_CODE[loc]
    if strength:
        out[f"sr_fl_{n}_colony_strength"] = strength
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
            w = World(_fleet(1, "earth", strength=900), over=_readings({"sr_fl_1_strength": strength}))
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
                **_fleet(4, "earth", refit_until=200), **_fleet(5, "earth", strength=450),
                "sr_fl_6_dest": 3, **_fleet(7, "earth"), **_fleet(8, "earth"), **_fleet(9, "earth")}
        strength = {1: 0.5, 2: 2, 3: 5, 4: 1, 5: 9, 6: 0.6, 7: 3, 8: 4, 9: 2.5}
        table = {f"sr_fl_{n}_strength": x for n, x in strength.items()}
        table.update({"sr_fl_has_free_slot": False, "sr_solar_colonization_running": True,
                      "sr_progress_solar_colonization_value": 1000, "sr_colonization_goal_stage_1": 10,
                      "te_history_month_index": 100, "sr_cf_any_wants_slot": True, "sr_colonies_full_enabled": True})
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
    """§ 14: a founding uses the world's goal in colony ship strength and the
    rest stays aboard (the owner: "if a fleet has 1000 before, it'll have 200
    after"); a fleet left with less than 1 is cleared alone or unloaded as an
    escort; a programme fleet's errand ends at any founding."""

    STUB = FOUND_STUB + r"|sr_cf_after_found|sr_cf_note_diverted|sr_fl_clear_at"

    def _found(self, vars, key, strength=0, landing=False):
        table = {"sr_fl_1_strength": strength, "sr_colonies_contested_enabled": True, "is_player": True,
                 "sr_landing_site_factor": 0.75}
        if landing:
            vars = {**vars, gss.LANDING_SITES[key]: 1}
        w = World(vars, over=_readings(table), stub=self.STUB)
        return w.run("sr_fl_cf_found_site", N=1, KEY=key, INDEX=SITE[key].index)

    def test_its_own_world_ends_the_errand_and_keeps_the_rest(self):
        w = self._found(_fleet(1, "mars", strength=1000, site="valles_marineris"), "valles_marineris")
        self.assertEqual(_founds(w), ["valles_marineris"])
        self.assertEqual(w.called("sr_cf_after_found"), [{"INDEX": str(SITE["valles_marineris"].index)}])
        self.assertEqual(w.vars["sr_fl_1_colony_strength"], 1000 - GOAL[1])
        self.assertNotIn("sr_fl_1_colony_site", w.vars)
        self.assertEqual(w.called("sr_cf_note_diverted"), [])
        self.assertNotIn("sr_cf_notice_left", w.vars)

    def test_another_world_is_a_diversion_and_says_what_is_left(self):
        """Review of Stage 3: founding any world ends a programme fleet's errand.
        § 14: a fleet of 600 bound for Olympus Mons that founds Valles Marineris
        (450) keeps 150, and the notice says so. (The case was a Mercury fleet
        founding Venus until the two became locations of their own, 2026-12-05:
        no location now holds worlds of two stages.)"""
        w = self._found(_fleet(1, "mars", strength=600, site="olympus_mons"), "valles_marineris")
        self.assertEqual(len(w.called("sr_cf_note_diverted")), 1)
        self.assertNotIn("sr_fl_1_colony_site", w.vars)
        self.assertEqual(w.vars["sr_fl_1_colony_strength"], 150)
        self.assertEqual(w.vars["sr_cf_notice_left"], 150)
        # its own world's goal exactly: nothing left, nothing to say
        w = self._found(_fleet(1, "mars", strength=GOAL[1], site="olympus_mons"), "valles_marineris")
        self.assertNotIn("sr_cf_notice_left", w.vars)

    def test_exactly_the_goal_clears_a_lone_fleet_and_unloads_an_escort(self):
        w = self._found(_fleet(1, "mars", strength=GOAL[1]), "valles_marineris")
        self.assertEqual(w.called("sr_fl_clear_at"), [{"N": "1"}])
        w = self._found(_fleet(1, "mars", strength=GOAL[1], site="valles_marineris"), "valles_marineris", strength=2)
        self.assertEqual(w.called("sr_fl_clear_at"), [])
        for gone in ("colony_strength", "colony_site"):
            self.assertNotIn(f"sr_fl_1_{gone}", w.vars)

    def test_the_moon_landing_s_site_uses_225(self):
        moon = next(s for s in gss.SITES if s.stage == 0 and s.key in gss.LANDING_SITES)
        w = self._found(_fleet(1, "earth", strength=450), moon.key, landing=True)
        self.assertEqual(w.vars["sr_fl_1_colony_strength"], 450 - GOAL[0] * 0.75)
        self.assertEqual(GOAL[0] * 0.75, 225)

    def test_the_self_check_logs_the_figures_once(self):
        w = self._found(_fleet(1, "mars", strength=1000), "valles_marineris")
        logs = [text for kind, text in w.events if kind == "log"]
        self.assertEqual(len(logs), 1)
        self.assertIn("TE_SELF_CHECK OK colony_ship_found", logs[0])
        self.assertEqual((w.gvars["sr_cf_log_found_before"], w.gvars["sr_cf_log_found_after"],
                          w.gvars["sr_cf_log_found_cost"]), (1000, 1000 - GOAL[1], GOAL[1]))
        w.run("sr_fl_cf_found_site", N=1, KEY="olympus_mons", INDEX=SITE["olympus_mons"].index)
        self.assertEqual(len([1 for kind, _t in w.events if kind == "log"]), 1)
        # a founding that took other than the goal is BROKEN: here a stub that
        # leaves the strength as it was
        w = World(_fleet(1, "mars", strength=1000), lvars={"sr_cf_found_goal": GOAL[1], "sr_cf_found_cost": GOAL[1],
                                                           "sr_cf_found_before": 1000})
        w.run("sr_cf_found_cost_check", N=1, INDEX=SITE["valles_marineris"].index)
        self.assertIn("TE_SELF_CHECK BROKEN colony_ship_found", w.events[-1][1])

    def test_the_self_check_reads_the_goal_apart_from_what_was_taken(self):
        """The review of § 14 (N1): the check compares the fall in strength with
        the goal read on its own before the founding, not with the figure the
        founding took, so a founding that took the wrong figure is BROKEN: here
        the Moon Landing's site founded at the undiscounted 300, its goal 225."""
        moon = next(s for s in gss.SITES if s.stage == 0 and s.key in gss.LANDING_SITES)
        for taken, verdict in ((225, "OK"), (300, "BROKEN")):
            w = World(_fleet(1, "earth", strength=450 - taken),
                      lvars={"sr_cf_found_goal": 225, "sr_cf_found_cost": taken, "sr_cf_found_before": 450})
            w.run("sr_cf_found_cost_check", N=1, INDEX=moon.index)
            with self.subTest(taken=taken):
                self.assertIn(f"TE_SELF_CHECK {verdict} colony_ship_found", w.events[-1][1])
                self.assertEqual(w.gvars["sr_cf_log_found_cost"], 225)
        # the founding reads the check's goal before it founds, and apart from its own cost
        found = _flat(_block(_strip(_raw(SHIP_EFFECTS)), "sr_fl_cf_found_claim"))
        self.assertLess(found.index("name = sr_cf_found_goal value = sr_cf_goal_$KEY$"),
                        found.index(gss.by_key_call("found", "$KEY$")))
        check = _flat(_block(_strip(_raw(SHIP_EFFECTS)), "sr_cf_found_cost_check"))
        self.assertNotIn("sr_cf_found_cost ", check.replace("sr_cf_found_cost_logged", ""))


class MonthRuleTest(unittest.TestCase):
    def _month(self, docked, fully, loc="mars", site=None, level=0, drive=0):
        table = {"sr_fl_1_strength_full": 0, "sr_fl_1_marines_value": 0, "sr_fl_1_docked": docked,
                 "sr_fl_1_refills_fully": fully, "sr_fl_1_dv_capacity": 10, "sr_drive_level": level,
                 "sr_colonies_full_enabled": True}
        w = World(_fleet(1, loc, strength=450, site=site, dv=2, drive=drive), over=_readings(table),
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
                self.assertEqual(w.vars["sr_fl_1_drive"], 0)

    def test_a_store_at_earth_takes_our_newest_drive(self):
        """§ 14: a fleet of colony ships alone at Earth with no site takes our
        newest drive each month, its propellant full at that drive's capacity;
        not one away, nor a programme fleet."""
        w = self._month(True, True, loc="earth", level=2)
        self.assertEqual((w.vars["sr_fl_1_drive"], w.vars["sr_fl_1_dv"]), (2, 10))
        for why, kw in (("away", dict(loc="mars")), ("a programme fleet", dict(loc="earth", site="valles_marineris"))):
            with self.subTest(why=why):
                w = self._month(False, False, level=2, **kw)
                self.assertEqual(w.vars["sr_fl_1_drive"], 0)


class NeverHomeRuleTest(unittest.TestCase):
    """The AI deletes a colony fleet that can never come home: its propellant
    below the leg home's best month at its own drive, away from a dock."""

    LEVELS = ((0, "chemical"), (1, "fusion"), (2, "torch"), (3, "antimatter"), (4, "antimatter"))

    def test_each_drive_reads_its_own_best_leg_home(self):
        legs = _raw(LEGS)
        for loc in gss.FLEET_LOCATIONS[1:]:
            for level, drive in self.LEVELS:
                best = float(re.search(rf"(?m)^sr_leg_dv_best_{drive}_{loc}_earth = \{{ value = ([\d.]+) \}}",
                                       legs).group(1))
                for dv, never in ((best - 0.01, True), (best + 0.01, False)):
                    w = World(_fleet(1, loc, strength=450),
                              over=_readings({"sr_fl_1_drive_value": level, "sr_fl_1_dv_value": dv}))
                    with self.subTest(loc=loc, level=level, dv=dv):
                        self.assertEqual(w.call_trigger("sr_fl_1_cf_never_home"), never)
        w = World(_fleet(1, "pluto", strength=450),
                  over=_readings({"sr_fl_1_drive_value": 0, "sr_fl_1_dv_value": 0, "sr_fl_1_docked": True}))
        self.assertFalse(w.call_trigger("sr_fl_1_cf_never_home"))


class UnclaimedRuleTest(Texts):
    def test_the_ai_deletes_at_earth_only_with_no_world_left(self):
        """§ 14: any remainder is worth keeping while a world is left, since the
        draw can use any amount (the stage-by-stage lists went)."""
        self.assertNotIn("sr_cf_unclaimed_upto_", self.gen_triggers)
        orders = _flat(_block(self.ship, "sr_fl_ai_cf_orders_at"))
        self.assertIn("AND = { var:sr_fl_$N$_loc = 1 NOT = { sr_any_site_unclaimed = yes } }", orders)
        for site in gss.SITES:
            claimed = {f"sr_colony_{s.key}": 1 for s in gss.SITES if s is not site}
            with self.subTest(site=site.key):
                on = World(gvars=claimed, over=_readings({"te_solar_expansion_on": True}))
                self.assertTrue(on.call_trigger("sr_any_site_unclaimed"))
                # One of the solar expansion's sites counts only while it is on.
                off = World(gvars=claimed, over=_readings({"te_solar_expansion_on": False}))
                self.assertEqual(off.call_trigger("sr_any_site_unclaimed"), not gss.in_expansion(site))
        self.assertFalse(World(gvars={f"sr_colony_{s.key}": 1 for s in gss.SITES}).call_trigger("sr_any_site_unclaimed"))


class SlotRuleTest(unittest.TestCase):
    """§ 14 and the owner's every month's progress aboard (2026-12-05): with
    every slot taken, a world beyond the Moon still launches while a store of
    ours waits at Earth, whatever it holds, since the launch takes its slot
    (StoreSlotRuleTest); with no store there, no slot (hold 2). The cost no
    longer decides it: a store bigger than any launch would otherwise hold
    every launch while the other eight slots are full."""

    def _slot_for(self, vars, free=False, full=True):
        table = {"sr_colonies_full_enabled": full, "sr_fl_has_free_slot": free}
        w = World(vars, over=_readings(table))
        return w.call_trigger("sr_cf_slot_free_for")

    def test_a_free_slot_or_a_store(self):
        self.assertTrue(self._slot_for({}, free=True))
        self.assertFalse(self._slot_for({}))
        for strength in (1, 200, 450, 451, 5000):
            with self.subTest(store=strength):
                self.assertTrue(self._slot_for(_fleet(3, "earth", strength=strength)))
        self.assertFalse(self._slot_for(_fleet(3, "earth", strength=200, site="ceres")), "a programme fleet is no store")
        self.assertFalse(self._slot_for(_fleet(3, "mars", strength=200)), "a fleet away is no store")
        self.assertTrue(self._slot_for({**_fleet(2, "earth", strength=900), **_fleet(6, "earth", strength=100)}))

    def test_simple_reads_its_six_slots(self):
        vars = {f"sr_cf_{n}_site": 1 for n in range(1, 7)}
        self.assertFalse(self._slot_for({**vars, **_fleet(3, "earth", strength=100)}, full=False))
        del vars["sr_cf_4_site"]
        self.assertTrue(self._slot_for(vars, full=False))


class StoreSlotRuleTest(unittest.TestCase):
    """The owner's every month's progress aboard (2026-12-05): a launch takes the
    lowest empty slot; with none, our lowest store at Earth gives up its slot,
    and what it holds after the draw goes back to the bar, to go aboard again
    the first month a slot is free (sr_cf_store_fleet, sr_fl_cf_unstore_at)."""

    def _launch(self, vars, bar=0):
        launched, cleared = [], []

        def clear(world, args):
            cleared.append(int(args["N"]))
            for v in [v for v in world.vars if v.startswith(f"sr_fl_{args['N']}_")]:
                world.vars.pop(v)
        w = World({**vars, "sr_progress_solar_colonization": bar},
                  over=_readings({"sr_colonies_full_enabled": True}),
                  on_call={"sr_fl_clear_at": clear,
                           "sr_fl_cf_launch": lambda world, a: launched.append(int(a["N"]))})
        w.run("sr_cf_store_fleet", LOC="ceres", CODE=LOC_CODE["ceres"])
        return w, launched, cleared

    def test_an_empty_slot_first(self):
        vars = {**_fleet(1, "mars", strength=0), **_fleet(3, "earth", strength=150)}
        w, launched, cleared = self._launch(vars, bar=20)
        self.assertEqual((launched, cleared), ([2], []))
        self.assertEqual((w.vars["sr_fl_3_colony_strength"], w.vars["sr_progress_solar_colonization"]), (150, 20))

    def test_with_none_the_lowest_store_s_slot_and_its_rest_to_the_bar(self):
        warfleets = {k: v for n in (1, 2, 4, 5, 6, 7, 8, 9) for k, v in _fleet(n, "mars").items()}
        vars = {**warfleets, **_fleet(3, "earth", strength=150), **_fleet(9, "earth", strength=700)}
        w, launched, cleared = self._launch(vars, bar=20)
        self.assertEqual((launched, cleared), ([3], [3]))
        self.assertEqual(w.vars["sr_progress_solar_colonization"], 170)
        self.assertEqual(w.vars["sr_fl_9_colony_strength"], 700)
        # an unset bar starts at 0
        w2 = World({**warfleets, **_fleet(3, "earth", strength=150)}, over=_readings({"sr_colonies_full_enabled": True}),
                   stub="sr_fl_clear_at|sr_fl_cf_launch")
        w2.run("sr_cf_store_fleet", LOC="ceres", CODE=LOC_CODE["ceres"])
        self.assertEqual(w2.vars["sr_progress_solar_colonization"], 150)

    def test_no_slot_and_no_store_launches_nothing(self):
        warfleets = {k: v for n in range(1, 10) for k, v in _fleet(n, "mars").items()}
        w, launched, cleared = self._launch(warfleets, bar=20)
        self.assertEqual((launched, cleared, w.vars["sr_progress_solar_colonization"]), ([], [], 20))


class DrawRuleTest(unittest.TestCase):
    """§ 14: a launch's cost is drawn from our stores at Earth first, in slot
    order, each giving what it holds or what is left, whichever is less, then
    from the bar; a store drawn to nothing is cleared, freeing its slot. A fleet
    with warships, one with a site, or one away is no store. A player's store
    is drawn as the AI's."""

    def _spend(self, vars, bar, cost, full=True):
        cleared = []

        def clear(world, args):
            cleared.append(int(args["N"]))
            for v in [v for v in world.vars if v.startswith(f"sr_fl_{args['N']}_")]:
                world.vars.pop(v)
        w = World({**vars, "sr_progress_solar_colonization": bar}, lvars={"sr_cf_spend_amt": cost},
                  over=_readings({"sr_colonies_full_enabled": full}), on_call={"sr_fl_clear_at": clear})
        w.run("sr_cf_spend")
        return w, cleared

    def test_the_worked_example(self):
        """Ceres off its window, cost 630: a store of 200 and a bar of 500. The
        store goes to nothing and is cleared; the bar keeps 70."""
        w, cleared = self._spend(_fleet(2, "earth", strength=200), 500, 630)
        self.assertEqual(cleared, [2])
        self.assertAlmostEqual(w.vars["sr_progress_solar_colonization"], 70)

    def test_stores_in_slot_order_then_the_bar(self):
        vars = {**_fleet(3, "earth", strength=300), **_fleet(5, "earth", strength=400), **_fleet(7, "earth", strength=100)}
        w, cleared = self._spend(vars, 50, 500)
        self.assertEqual(cleared, [3])
        self.assertEqual((w.vars["sr_fl_5_colony_strength"], w.vars["sr_fl_7_colony_strength"]), (200, 100))
        self.assertEqual(w.vars["sr_progress_solar_colonization"], 50)
        # more in the stores than the cost: the bar keeps all of it
        w, cleared = self._spend(_fleet(4, "earth", strength=1000), 80, 450)
        self.assertEqual((cleared, w.vars["sr_fl_4_colony_strength"], w.vars["sr_progress_solar_colonization"]),
                         ([], 550, 80))

    def test_only_stores_are_drawn(self):
        for why, vars in (("an escort", _fleet(4, "earth", strength=300, strength_full=1)),
                          ("a programme fleet at Earth", _fleet(4, "earth", strength=300, site="ceres")),
                          ("away from Earth", _fleet(4, "mars", strength=300)),
                          ("in flight", {"sr_fl_4_colony_strength": 300, "sr_fl_4_dest": 3})):
            w = World({**vars, "sr_progress_solar_colonization": 1000}, lvars={"sr_cf_spend_amt": 450},
                      over=_readings({"sr_colonies_full_enabled": True, "sr_fl_4_strength": 2 if why == "an escort" else 0}),
                      stub="sr_fl_clear_at")
            w.run("sr_cf_spend")
            with self.subTest(why=why):
                self.assertEqual(w.vars["sr_fl_4_colony_strength"], 300)
                self.assertEqual(w.vars["sr_progress_solar_colonization"], 550)
        # under Simple no store is read
        w, cleared = self._spend(_fleet(4, "earth", strength=300), 1000, 450, full=False)
        self.assertEqual((cleared, w.vars["sr_progress_solar_colonization"]), ([], 550))

    def test_a_store_pays_whole_points(self):
        """A premium makes a fractional cost; the store pays whole points and the
        bar takes back the fraction, so the total is the cost and the store stays
        whole."""
        w, _ = self._spend(_fleet(1, "earth", strength=1000), 100, 630.4)
        self.assertEqual(w.vars["sr_fl_1_colony_strength"], 369)
        self.assertAlmostEqual(w.vars["sr_progress_solar_colonization"], 100.6)
        self.assertAlmostEqual((1000 - 369) + (100 - 100.6), 630.4)

    def test_the_self_check_once(self):
        w, _ = self._spend(_fleet(2, "earth", strength=200), 500, 630)
        logs = [text for kind, text in w.events if kind == "log"]
        self.assertEqual(len(logs), 1)
        self.assertIn("TE_SELF_CHECK OK colony_store_draw", logs[0])
        # no store: nothing to check, nothing logged (a degenerate input)
        w, _ = self._spend({}, 700, 630)
        self.assertEqual([k for k, _t in w.events], [])

    def test_the_console_launch_leaves_the_bar_as_it_was(self):
        """The console's launch (te_debug_space_race.3) adds only what the bar
        will pay, since the launch draws our stores first (the review of § 14,
        N5: it added the whole cost, so a store's share came from nothing)."""
        def dispatch(world, a):
            world.lvars["sr_cf_spend_amt"] = 450
            world.effect("sr_cf_spend", "=", "yes")
        # (Full or Simple, the store before, the store after); the bar stays at 100
        for full, store, left in ((True, 200, 0), (True, 600, 150), (False, 200, 200)):
            w = World({"sr_progress_solar_colonization": 100, **_fleet(2, "earth", strength=store)},
                      over=_readings({"sr_colonies_full_enabled": full}, sr_cf_targetable_=True, sr_cf_departs_=True,
                                     sr_cf_cost_=450),
                      on_call={"sr_cf_dispatch": dispatch}, stub="sr_fl_clear_at")
            w.run("sr_cf_debug_dispatch_first")
            with self.subTest(full=full, store=store):
                self.assertEqual(w.vars["sr_progress_solar_colonization"], 100)
                self.assertEqual(w.vars["sr_fl_2_colony_strength"], left)

    def test_the_self_check_s_broken_cases(self):
        """The review of § 14 (N2): the check reads the stores' total and the bar
        before and after. BROKEN when the two falls don't add up to the cost (a
        clamp), or when the bar paid while a store was left (the order: the
        stores pay first). The bar taking back a fraction is no fault."""
        def check(store_before, bar_before, cost, store_after, bar_after):
            vars = {"sr_progress_solar_colonization": bar_after}
            if store_after:
                vars.update(_fleet(2, "earth", strength=store_after))
            w = World(vars, lvars={"sr_cf_spend_store_before": store_before, "sr_cf_spend_bar_before": bar_before,
                                   "sr_cf_spend_amt": cost},
                      over=_readings({"sr_colonies_full_enabled": True}))
            w.run("sr_cf_store_draw_check")
            return w.events[-1][1].split()[1]
        self.assertEqual(check(200, 500, 630, 0, 70), "OK")
        self.assertEqual(check(1000, 100, 630.4, 369, 100.6), "OK", "the bar takes back a fraction")
        self.assertEqual(check(450, 100, 450.4, 0, 99.6), "OK", "the bar pays a fraction once the stores are empty")
        self.assertEqual(check(200, 500, 630, 0, 500), "BROKEN", "the store's 200 went nowhere")
        self.assertEqual(check(200, 500, 630, 200, 500), "BROKEN", "nothing paid")
        self.assertEqual(check(1000, 500, 450, 1000, 50), "BROKEN", "the bar paid while a store was left")
        self.assertEqual(check(300, 500, 450, 100, 250), "BROKEN", "the bar paid part while a store was left")

    def test_the_launch_carries_the_goal(self):
        """The premium is spent, never carried: the new fleet holds the goal."""
        w = World(lvars={"sr_cf_new_goal": 450, "sr_cf_new_arrive": 30, "sr_cf_new_site": 7},
                  over=_readings({"sr_fl_3_dv_capacity": 10}),
                  stub="sr_fl_create|sr_fl_cf_send")
        w.vars["sr_fl_3_depart"] = 100
        w.on_call["sr_fl_cf_send"] = lambda world, a: None
        w.run("sr_fl_cf_launch", N=3, LOC="ceres", CODE=LOC_CODE["ceres"])
        self.assertEqual(w.vars["sr_fl_3_colony_strength"], 450)


class FundsRuleTest(unittest.TestCase):
    """§ 14: our funds for an Automatic launch are the bar and every store's
    strength; an escort's, a programme fleet's and one away don't count."""

    def test_the_bar_and_the_stores(self):
        vars = {"sr_progress_solar_colonization": 120, **_fleet(1, "earth", strength=200),
                **_fleet(2, "earth", strength=300), **_fleet(3, "earth", strength=999, site="ceres"),
                **_fleet(4, "mars", strength=999), **_fleet(5, "earth", strength=999)}
        w = World(vars, over=_readings({"sr_fl_5_strength": 2, "sr_colonies_full_enabled": True}))
        self.assertEqual(w.num("sr_cf_store_total"), 500)
        self.assertEqual(w.num("sr_cf_funds"), 620)
        self.assertEqual(w.num("sr_cf_first_store_value"), 200)
        self.assertEqual(World({}, over=_readings({"sr_colonies_full_enabled": True})).num("sr_cf_first_store_value"), 0)

    def test_simple_counts_no_store(self):
        """The review of § 14 (F1): stores exist only under Full Colonies. A
        fleet left waiting at Earth when the rule goes to Simple is no store
        there: the funds are the bar alone, as the spend draws no store under
        Simple. Otherwise the funds counted the store, a launch went ahead and
        the bar paid it all, falling below 0."""
        vars = {"sr_progress_solar_colonization": 0, **_fleet(2, "earth", strength=1000)}
        for full, store in ((True, 1000), (False, 0)):
            w = World(vars, over=_readings({"sr_colonies_full_enabled": full}))
            with self.subTest(full=full):
                self.assertFalse(w.call_trigger("sr_fl_2_cf_store") and not full)
                self.assertEqual(w.num("sr_cf_store_total"), store)
                self.assertEqual(w.num("sr_cf_funds"), store)
                self.assertEqual(w.num("sr_cf_first_store_value"), store)
                self.assertEqual(w.call_trigger("sr_fl_cf_any_store"), full)

    def test_a_launch_never_takes_the_bar_below_zero(self):
        """Every launch the funds allow (each world's eligibility and its arm of
        sr_cf_target_ready test sr_cf_funds >= sr_cf_cost_<key>) leaves the bar
        at 0 or more, under Full and under Simple, whatever waits at Earth."""
        stores = ({}, _fleet(2, "earth", strength=1000), {**_fleet(1, "earth", strength=200), **_fleet(4, "earth", strength=151)},
                  _fleet(3, "earth", strength=300, strength_full=1))
        for full in (True, False):
            for vars in stores:
                for bar in (0, 70, 450, 1000.5):
                    for cost in (225, 300, 450, 450.4, 630, 1350.7):
                        w = World({**vars, "sr_progress_solar_colonization": bar}, lvars={"sr_cf_spend_amt": cost},
                                  over=_readings({"sr_colonies_full_enabled": full,
                                                  "sr_fl_3_strength": 2 if "sr_fl_3_strength_full" in vars else 0}),
                                  stub="sr_fl_clear_at")
                        if w.num("sr_cf_funds") < cost:
                            continue
                        w.run("sr_cf_spend")
                        with self.subTest(full=full, stores=sorted(vars), bar=bar, cost=cost):
                            self.assertGreaterEqual(w.vars["sr_progress_solar_colonization"], -1e-9)

    def test_a_debt_never_holds_the_colony_ships_already_built(self):
        """The owner, 2026-12-05: a setback's debt is "an amount you need to make
        before any new colony ships are made". The ships at Earth still pay a
        launch: the funds count the bar from 0, and the draw takes the stores
        first, so the debt is no deeper after."""
        vars = {"sr_progress_solar_colonization": -120, **_fleet(2, "earth", strength=600)}
        w = World(vars, lvars={"sr_cf_spend_amt": 450}, over=_readings({"sr_colonies_full_enabled": True}),
                  stub="sr_fl_clear_at")
        self.assertEqual(w.num("sr_cf_funds"), 600)
        w.run("sr_cf_spend")
        self.assertEqual((w.vars["sr_fl_2_colony_strength"], w.vars["sr_progress_solar_colonization"]), (150, -120))
        w = World({"sr_progress_solar_colonization": -120, **_fleet(2, "earth", strength=400)},
                  over=_readings({"sr_colonies_full_enabled": True}))
        self.assertLess(w.num("sr_cf_funds"), 450)

    def test_a_store_waits_out_simple_and_pays_when_full_returns(self):
        """Game rules change mid-game (the owner: off pauses, on resumes): under
        Simple a store at Earth keeps its strength and a launch takes the bar
        alone; when Full returns the store pays the next launch first."""
        w = World({"sr_progress_solar_colonization": 500, **_fleet(2, "earth", strength=1000)},
                  lvars={"sr_cf_spend_amt": 450}, over=_readings({"sr_colonies_full_enabled": False}),
                  stub="sr_fl_clear_at")
        self.assertEqual(w.num("sr_cf_funds"), 500)
        w.run("sr_cf_spend")
        self.assertEqual((w.vars["sr_fl_2_colony_strength"], w.vars["sr_progress_solar_colonization"]), (1000, 50))
        w.over = _readings({"sr_colonies_full_enabled": True})
        self.assertEqual(w.num("sr_cf_funds"), 1050)
        w.run("sr_cf_spend")
        self.assertEqual((w.vars["sr_fl_2_colony_strength"], w.vars["sr_progress_solar_colonization"]), (550, 50))


class EtaRuleTest(unittest.TestCase):
    """Colony Fleets' arrival estimate (sr_eta_months_solar_colonization): the
    months until the bar's goal is paid. Under Full our stores at Earth count,
    under either dispatch, since every month's progress goes aboard them (the
    owner, 2026-12-05) and the next launch draws them first; a setback's debt
    counts against them; under Simple no fleet is a store (the review of § 14,
    F1)."""

    def _eta(self, full, hand, bar=100, store=200):
        vars = {"sr_progress_solar_colonization": bar, **_fleet(2, "earth", strength=store)}
        if hand:
            vars["sr_cf_by_hand"] = 1
        w = World(vars, over=_readings({"sr_colonies_full_enabled": full, "sr_solar_colonization_goal": 450,
                                        "sr_pace_rate_solar_colonization": 10}))
        return w.num("sr_eta_months_solar_colonization")

    def test_the_stores_count_under_full(self):
        self.assertEqual(self._eta(full=True, hand=False), (450 - 100 - 200) / 10)
        self.assertEqual(self._eta(full=True, hand=True), (450 - 100 - 200) / 10)
        self.assertEqual(self._eta(full=False, hand=False), (450 - 100) / 10)
        self.assertEqual(self._eta(full=True, hand=False, bar=-50), (450 + 50 - 200) / 10)
        self.assertEqual(self._eta(full=True, hand=False, bar=0, store=900), 0)
        self.assertEqual(self._eta(full=False, hand=True), (450 - 100) / 10)
        # a store past the goal: nothing left to wait for
        self.assertEqual(self._eta(full=True, hand=False, store=900), 0)


class LandRuleTest(unittest.TestCase):
    """Stage 3's arrival rule (Finding B2 before it), in colony ship strength
    (§ 14): a programme fleet at its location founds its own world, then every
    other world there its strength covers, each using its goal; an AI's fleet
    with no site founds what it may there; a player's fleet with no site founds
    nothing by itself (Found is the player's); any waits while an enemy fleet is
    there; a programme fleet with nothing there to found loses its site and is
    told of once."""

    def _world(self, vars, free, player=True, enemy=False):
        free = set(free)
        on_call = {name: (lambda world, args: free.discard(args["KEY"])) for name in FOUND_NAMES}
        over = _readings({"is_player": player, "is_ai": not player, "sr_fl_1_enemy_here": enemy,
                          "sr_colonies_contested_enabled": True},
                         sr_cf_targetable_=lambda name: name[len("sr_cf_targetable_"):] in free)
        return World(vars, over=over, on_call=on_call,
                     stub=r"sr_cf_after_found|sr_fl_clear_at|sr_cf_note_diverted"), free

    def _founded(self, w):
        return _founds(w)

    def test_a_player_s_fleet_with_no_site_waits_for_found(self):
        for vars, free in ((_fleet(1, "mars", strength=900), {"olympus_mons"}),
                           (_fleet(1, "earth", strength=450), {"shackleton"})):
            w, left = self._world(vars, free)
            for _tick in range(3):
                w.run("sr_fl_cf_land_at", N=1)
            with self.subTest(loc=vars["sr_fl_1_loc"]):
                self.assertEqual(self._founded(w), [])
                self.assertEqual(left, free)
                self.assertEqual(w.vars["sr_fl_1_colony_strength"], vars["sr_fl_1_colony_strength"])
                self.assertEqual(w.events, [])

    def test_an_ai_fleet_with_no_site_founds_what_is_free(self):
        w, free = self._world(_fleet(1, "mars", strength=900), {"olympus_mons"}, player=False)
        w.run("sr_fl_cf_land_at", N=1)
        self.assertEqual(self._founded(w), ["olympus_mons"])
        self.assertEqual(w.vars["sr_fl_1_colony_strength"], 900 - GOAL[1])
        self.assertEqual(w.events[-1][0], "log")      # the self-check's OK line, once a game
        self.assertNotIn(("event", "space_race_events.92"), w.events)
        # a world there comes free: the next tick founds it with what is left
        free.add("hellas_planitia")
        w.calls.clear()
        w.run("sr_fl_cf_land_at", N=1)
        self.assertEqual(self._founded(w), ["hellas_planitia"])
        self.assertEqual(w.called("sr_fl_clear_at"), [{"N": "1"}])

    def test_its_own_world_first_then_the_others_for_the_ai_alone(self):
        """Review of Stage 3, finding 3: the loop asks again before each founding
        whether the fleet founds by itself. The first founding ends a programme
        fleet's errand, so a player's strength left aboard waits for Found; an
        AI's founds on while it covers a goal."""
        for player, want, left in ((True, ["utopia_planitia"], 1350 - GOAL[1]),
                                   (False, ["utopia_planitia", "valles_marineris"], 1350 - 2 * GOAL[1])):
            w, _ = self._world(_fleet(1, "mars", strength=1350, site="utopia_planitia"),
                               {"valles_marineris", "utopia_planitia"}, player=player)
            w.run("sr_fl_cf_land_at", N=1)
            with self.subTest(player=player):
                self.assertEqual(self._founded(w), want)
                self.assertEqual(w.vars["sr_fl_1_colony_strength"], left)
                self.assertNotIn("sr_fl_1_colony_site", w.vars)
                self.assertEqual(w.called("sr_cf_note_diverted"), [])
                self.assertEqual(w.events.count(("event", "space_race_events.92")), 0)

    def test_a_diversion_sends_one_notice_and_ends_the_errand(self):
        """Review of Stage 3, finding 3: a programme fleet whose world was taken
        founds another there and is told of that once; the strength left aboard
        sends no waiting notice in the same pass (both .92s showed its text)."""
        w, _ = self._world(_fleet(1, "mars", strength=900, site="utopia_planitia"), {"valles_marineris"})
        del w.stub
        w.stub = re.compile(r"sr_cf_after_found|sr_fl_clear_at")
        name = gss.FOUND.name(SITE["valles_marineris"])
        w.on_call[name] = lambda world, args, old=w.on_call[name]: (
            None if args["KEY"] == "valles_marineris" else old(world, args))
        w.run("sr_fl_cf_land_at", N=1)
        self.assertEqual(self._founded(w), ["valles_marineris"])
        self.assertEqual(w.events.count(("event", "space_race_events.92")), 1)
        self.assertIn("sr_cf_notice_founded", w.vars)
        self.assertEqual(w.vars["sr_cf_notice_left"], 900 - GOAL[1])
        self.assertNotIn("sr_cf_notice_waiting", w.vars)
        self.assertNotIn("sr_fl_1_colony_site", w.vars)

    def test_only_worlds_its_strength_covers(self):
        """§ 14: a world's goal at most the fleet's strength. Mercury's goal
        (600): one short founds nothing; exactly the goal founds it."""
        goal = GOAL[SITE["mercury"].stage]
        for strength, want in ((goal - 1, []), (goal, ["mercury"])):
            w, _ = self._world(_fleet(1, "mercury", strength=strength), {"mercury"}, player=False)
            w.run("sr_fl_cf_land_at", N=1)
            with self.subTest(strength=strength):
                self.assertEqual(self._founded(w), want)

    def test_at_earth_a_free_moon_site_is_founded_by_the_ai(self):
        w, _ = self._world(_fleet(1, "earth", strength=GOAL[0]), {"shackleton"}, player=False)
        w.run("sr_fl_cf_land_at", N=1)
        self.assertEqual(self._founded(w), ["shackleton"])

    def test_an_enemy_fleet_there_holds_it_with_no_notice(self):
        w, _ = self._world({**_fleet(1, "mars", strength=450, site="valles_marineris"), "sr_fl_1_cf_wait": 5},
                           {"valles_marineris"}, enemy=True)
        w.run("sr_fl_cf_land_at", N=1)
        self.assertEqual(self._founded(w), [])
        self.assertEqual(w.events, [])
        self.assertEqual(w.vars["sr_fl_1_colony_site"], SITE["valles_marineris"].index)
        self.assertNotIn("sr_fl_1_cf_wait", w.vars)

    def test_a_programme_fleet_with_nothing_to_found_is_told_of_once(self):
        for player in (True, False):
            w, _ = self._world(_fleet(1, "mars", strength=450, site="valles_marineris"), set(), player=player)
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
        vars = {**_fleet(1, "jupiter", strength=525, site="ganymede", cf_wait=3, cf_held=3, cf_prey=3),
                "sr_fl_dest_pick_1": LOC_CODE["earth"]}
        w = World(vars, over=_readings({"sr_fl_1_may_depart_earth": True}), stub="sr_fl_dispatch")
        w.run("sr_fl_go_at", N=1)
        self.assertEqual(w.called("sr_fl_dispatch"), [{"N": "1", "LOC": "earth", "CODE": str(LOC_CODE["earth"])}])
        for k in self.MARKS:
            self.assertNotIn(f"sr_fl_1_{k}", w.vars)
        # it lands at Earth with a Moon world free: no founding by itself, no notice
        w.vars["sr_fl_1_loc"] = LOC_CODE["earth"]
        free = {"shackleton"}
        land = World(w.vars, over=_readings({"is_player": True, "is_ai": False, "sr_colonies_contested_enabled": True},
                                            sr_cf_targetable_=lambda name: name[len("sr_cf_targetable_"):] in free),
                     stub=FOUND_STUB + r"|sr_cf_after_found|sr_fl_clear_at|sr_cf_note_diverted")
        land.run("sr_fl_cf_land_at", N=1)
        self.assertEqual(_founds(land), [])
        self.assertEqual((land.events, land.vars["sr_fl_1_colony_strength"]), ([], 525))
        # nor is it in Ganymede's inbound record while it flies
        flying = World({**_fleet(1, strength=525), "sr_fl_1_dest": 1, "sr_fl_1_arrive": 40},
                       stub="sr_cf_note_inbound_by_index")
        flying.run("sr_fl_cf_note_at", N=1)
        self.assertEqual(flying.called("sr_cf_note_inbound_by_index"), [])

    def test_go_refused_or_a_warfleet_changes_nothing_else(self):
        vars = {**_fleet(1, "jupiter", strength=525, site="ganymede"), "sr_fl_dest_pick_1": LOC_CODE["earth"]}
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
        w = World({**_fleet(1, "mars", strength=450, site="olympus_mons"),
                   **_fleet(2, "mars", strength=450, site="ceres")}, over=over)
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
            w = World(_fleet(1, "mars", strength=450),
                      over=_readings({"sr_fl_1_can_found": True, "te_history_month_index": 10, "is_ai": ai}))
            w.run("sr_cf_ship_wait_check", N=1)
            with self.subTest(ai=ai):
                self.assertEqual("sr_fl_1_cf_wait" in w.vars, marked)

    def test_a_fleet_that_can_t_found_loses_its_mark(self):
        w = World({**_fleet(1, "mars", strength=450), "sr_fl_1_cf_wait": 3},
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
                 "sr_progress_solar_colonization_value": 1000, "sr_route_limit_months": 100,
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

    def test_every_belt_world_flies_its_own_leg_through_its_own_window(self):
        """The Belt's worlds a fleet location each (2026-12-05): a colony ship bound
        for Vesta flies Vesta's legs, so under every setting its window binds, as
        Ceres's does; none rides another world's leg (sr_cf_dispatch_leg is gone)."""
        self.assertNotIn("sr_cf_dispatch_leg", _raw(ROOT / gss.EFFECTS_OUT))
        for key in ("ceres", "vesta", "psyche", "pallas", "hygiea"):
            self.assertEqual(gss.LEG_BODY[gss.fleet_location(SITE[key])], SITE[key].body)
            for full in (True, False):
                over = _readings({"sr_colonies_full_enabled": full, f"sr_launch_target_cost_{key}": 99,
                                  "sr_launch_never": 99})
                with self.subTest(site=key, full=full):
                    self.assertFalse(World(over=over).call_trigger(f"sr_cf_departs_{key}"))
            self.assertIn(f"sr_cf_dispatch = {{ KEY = {key} ", gss.cf_dispatch_call(SITE[key]))
            self.assertIn(f"LOC = {key} CODE = {LOC_CODE[key]} }}", gss.cf_dispatch_call(SITE[key]))


class HoldRuleTest(unittest.TestCase):
    """Finding C: Colony Fleets names what holds our next colony ship under Full,
    read live: an enemy fleet at Earth (1), no slot (2), a target never in reach
    on our drive (3), out of reach this month (4). § 14 and the owner's every
    month's progress aboard (2026-12-05): a store at Earth of any size gives
    its slot to the launch, so only all nine slots taken with no store there
    holds it (hold 2)."""

    def _hold(self, target=None, full=True, enemy=False, free=True, vars=None, **extra):
        table = {"sr_colonies_full_enabled": full, "sr_solar_colonization_running": True,
                 "sr_earth_hostile_present": enemy, "sr_cf_has_free_slot": free,
                 "sr_drive_level": 0, "is_at_war": False, **extra}
        vars = dict(vars or {})
        if target:
            vars["sr_cf_target"] = SITE[target].index
        return World(vars, over=_readings(table, sr_cf_cost_=450, sr_cf_targetable_=True)).num("sr_cf_hold_value")

    def test_worked_cases(self):
        self.assertEqual(self._hold(), 0)
        self.assertEqual(self._hold("valles_marineris", enemy=True), 1)
        self.assertEqual(self._hold(enemy=True), 1)
        self.assertEqual(self._hold("shackleton", enemy=True), 0)
        self.assertEqual(self._hold("valles_marineris", free=False), 2)
        self.assertEqual(self._hold(free=False), 2)
        self.assertEqual(self._hold("shackleton", free=False), 0)
        # a store at Earth gives its slot to the launch, whatever it holds
        for strength, hold in ((200, 0), (450, 0), (451, 0), (900, 0)):
            with self.subTest(store=strength):
                store = _fleet(3, "earth", strength=strength)
                self.assertEqual(self._hold(free=False, vars=store), hold)
                self.assertEqual(self._hold("valles_marineris", free=False, vars=store,
                                            sr_leg_dv_chemical_earth_mars=12), hold)
        # chemical rockets: 13 km/s, Eris's best month 17.5
        self.assertEqual(self._hold("eris"), 3)
        self.assertEqual(self._hold("sedna", sr_drive_level=1, sr_leg_dv_fusion_earth_sedna=20), 0)
        self.assertEqual(self._hold("sedna", sr_drive_level=1, sr_leg_dv_fusion_earth_sedna=61), 4)
        self.assertEqual(self._hold("ceres", sr_leg_dv_chemical_earth_ceres=14), 4)
        self.assertEqual(self._hold("ceres", sr_leg_dv_chemical_earth_ceres=12), 0)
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
        eris = {"is_at_war": True, "sr_loc_ai_enemy_fleets_eris": 3, "sr_loc_hostile_inbound_strength_eris": 0,
                "sr_cf_fast_enemy_bound": True, "sr_loc_tied_eris": False}
        self.assertEqual(self._hold("eris", **eris), 3)
        # the Moon: no fleet goes, so no hold (decision D2)
        self.assertEqual(self._hold("shackleton", **{**war, "sr_loc_ai_enemy_fleets_earth": 3}), 0)

    def test_by_hand_names_its_own_two_holds(self):
        """Stage 3: By Hand holds while Earth is hostile to a colony fleet (an
        enemy fleet, or an enemy's Orbital Battlestation alone: 6) and, § 14,
        with no store at Earth and no empty slot (7); the reach and war holds of
        Automatic don't apply."""
        hand = {"sr_cf_earth_hostile": False, "sr_cf_any_targetable": True, "sr_cf_load_room": True}
        w = lambda **x: World({"sr_cf_by_hand": 1}, over=_readings({"sr_colonies_full_enabled": True,  # noqa: E731
                                                                     "sr_solar_colonization_running": True, **hand, **x}))
        self.assertEqual(w().num("sr_cf_hold_value"), 0)
        self.assertEqual(w(sr_cf_earth_hostile=True).num("sr_cf_hold_value"), 6)
        self.assertEqual(w(sr_cf_load_room=False).num("sr_cf_hold_value"), 7)
        self.assertEqual(w(sr_cf_load_room=False, sr_cf_any_targetable=False).num("sr_cf_hold_value"), 0)
        # the battlestation alone holds By Hand (sr_cf_earth_hostile, not sr_earth_hostile_present)
        earth = _block(_strip(_raw(ROOT / "common/script_values/space_race_values.txt")), "sr_cf_hold_value")
        self.assertIn("limit = { sr_cf_earth_hostile = yes }\n\t\t\tvalue = 6", earth)
        # room: an empty slot, or a store at Earth of any size; a programme fleet is no store
        for why, vars, free, room in (("an empty slot", {}, True, True), ("no slot", {}, False, False),
                                      ("a store", _fleet(4, "earth", strength=2000), False, True),
                                      ("a programme fleet", _fleet(4, "earth", strength=450, site="ceres"), False, False),
                                      ("a store away", _fleet(4, "mars", strength=450), False, False)):
            with self.subTest(room=why):
                w = World(vars, over=_readings({"sr_fl_has_free_slot": free, "sr_colonies_full_enabled": True}))
                self.assertEqual(w.call_trigger("sr_cf_load_room"), room)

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
        return World(_fleet(1, "mars", strength=900, site="valles_marineris"),
                     stub="sr_fl_dispatch|sr_fl_disband_at")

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
        self.assertEqual(w.called("sr_fl_disband_at"), [])

    def test_no_way_home_it_waits_while_a_world_here_is_foundable(self):
        # Stage 2's review (the owner's C-9: delete only when neither is ever
        # possible): an enemy's presence is temporary, so a fleet that can't go
        # home but has a world here it may found once the enemy leaves stays.
        w = self._world()
        self._month(w, 100, home=False)
        for month in (106, 130):
            self._month(w, month, home=False)
            self.assertEqual(w.called("sr_fl_disband_at"), [])
            self.assertNotIn("sr_fl_1_colony_site", w.vars)
        # With no world here it may found, and no way home ever: disbanded (#2387).
        self._month(w, 131, home=False, site_here=False)
        self.assertEqual(w.called("sr_fl_disband_at"), [{"N": "1"}])

    def test_it_waits_rather_than_fly_home_into_a_hostile_earth(self):
        # Stage 2's review: an enemy fleet at Earth, or an enemy's Orbital
        # Battlestation, catches every colony fleet there.
        w = self._world()
        self._month(w, 100, earth_hostile=True)
        self._month(w, 106, earth_hostile=True)
        self.assertEqual(w.called("sr_fl_dispatch"), [])
        self.assertEqual(w.called("sr_fl_disband_at"), [])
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
            if name in ("is_ai", "sr_fl_1_has_site_here", "sr_colonies_contested_enabled"):
                return True
            if name == "is_player":
                return False
            if name == "sr_fl_1_strength":
                return 3
            if name == "sr_fl_1_enemy_here":
                return enemy
            return None

        def found(world, args):
            free.pop()
            world.run("sr_fl_cf_found_site", N=1, KEY="valles_marineris", INDEX=SITE["valles_marineris"].index)
        vars = _fleet(1, loc, strength=900, site=site, cf_held=3)
        w = World(vars, over=over, on_call={"sr_fl_cf_found_here_at": found},
                  stub=FOUND_STUB + r"|sr_cf_after_found|sr_cf_note_diverted|sr_fl_clear_at|sr_fl_dispatch")
        return w.run("sr_fl_ai_cf_orders_at", N=1)

    def test_nothing_to_found_it_drops_its_colony_ships(self):
        for why, kw in (("no world here", dict(free=())), ("an enemy here", dict(free=("x",), enemy=True)),
                        ("a programme site", dict(free=(), site="valles_marineris"))):
            with self.subTest(why=why):
                w = self._run(**kw)
                for gone in ("colony_strength", "colony_site", "cf_held"):
                    self.assertNotIn(f"sr_fl_1_{gone}", w.vars)
                self.assertEqual(w.vars["sr_fl_1_loc"], LOC_CODE["mars"])
                self.assertEqual((w.called("sr_fl_clear_at"), w.called("sr_fl_dispatch")), ([], []))

    def test_a_world_here_it_founds_then_drops_the_rest(self):
        w = self._run(free=("x",))
        self.assertEqual(len(w.called("sr_fl_cf_found_here_at")), 1)
        self.assertEqual(_founds(w).count("valles_marineris"), 1)
        self.assertNotIn("sr_fl_1_colony_strength", w.vars)
        self.assertEqual(w.called("sr_fl_clear_at"), [])


class SendClearsMarksRuleTest(unittest.TestCase):
    """Stage 2's review (finding 5): a colony fleet sent on (a reused fleet at
    Earth) leaves its last location's wait marks behind, so it meets its next
    enemy with the AI's six months and the self-check's month whole."""

    def test_the_marks_go(self):
        vars = {**_fleet(1, "earth", strength=450), "sr_fl_1_cf_held": 90, "sr_fl_1_cf_prey": 95}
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
                 "sr_progress_solar_colonization_value": 1000, "sr_route_limit_months": 100,
                 "is_at_war": False, **extra}
        return _readings(table, sr_cf_targetable_=lambda n: n.endswith("_ceres"), sr_cf_departs_=True,
                         sr_cf_goal_=1, sr_cf_cost_=1, sr_transit_months_=1, sr_cf_reach_=True)

    def test_worked_cases(self):
        self.assertTrue(World(over=self._over()).call_trigger("sr_cf_any_wants_slot"))
        self.assertFalse(World(over=self._over(sr_progress_solar_colonization_value=0)).call_trigger(
            "sr_cf_any_wants_slot"))
        self.assertFalse(World(over=self._over(sr_earth_hostile_present=True)).call_trigger("sr_cf_any_wants_slot"))
        self.assertFalse(World(over=self._over(is_at_war=True, sr_loc_ai_enemy_fleets_ceres=1,
                                               sr_loc_hostile_inbound_strength_ceres=0,
                                               sr_cf_fast_enemy_bound=True, sr_loc_tied_ceres=False)).call_trigger(
            "sr_cf_any_wants_slot"))
        # The Moon's worlds take no slot: one only there wants none.
        over = _readings({"sr_colonies_full_enabled": True, "sr_progress_solar_colonization_value": 1000,
                          "sr_route_limit_months": 100},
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
        for loc in gss.FLEET_LOCATIONS[1:]:
            with self.subTest(loc=loc):
                self.assertIn(f"sr_cf_fast_enemy_bound = {{ CODE = {gss.location_code(loc)} }}",
                              _flat(raw[f"sr_cf_war_clear_{loc}"]))

    def test_every_location_beyond_earth_has_one(self):
        for loc in gss.FLEET_LOCATIONS[1:]:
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
        w = World(_fleet(1, "mars", strength=450, drive=1))
        self._check(w, 10, True)
        self.assertEqual(w.vars["sr_fl_1_cf_prey"], 10)
        self._check(w, 10, True)   # the same month, a later tick: not yet
        self.assertFalse([t for k, t in w.events if k == "log"])
        self._check(w, 11, True)
        self.assertTrue(any(k == "log" and "BROKEN colony_ship_caught" in t for k, t in w.events))

    def test_no_longer_exposed_loses_its_mark(self):
        w = World(_fleet(1, "mars", strength=450, drive=1))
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


class LoadRuleTest(unittest.TestCase):
    """The owner, 2026-12-05: "make the colony fleets under full always spawn
    into a fleet rather than waiting for the bar to fill", every month. Under
    Full, under either dispatch, each month every whole point on the bar goes
    aboard our lowest store at Earth (a fleet of colony ships alone with no
    site), else a new one in the lowest empty slot (§ 14: a point of progress is
    a point of colony ship strength). It holds while Earth is hostile to a
    colony fleet (an enemy fleet, or an enemy's Orbital Battlestation alone),
    with no store and no empty slot, with nothing to target, or with the bar
    below a point (a setback's debt included), and keeps the progress on the
    bar meanwhile, to go aboard whole when the hold lifts."""

    STUB = "sr_fl_strip_military_at|sr_launch_note_held"

    def _world(self, progress, vars=None, hand=True, hostile=False, free=True, targetable=True, **over):
        table = {"sr_cf_earth_hostile": hostile, "sr_fl_has_free_slot": free,
                 "sr_cf_any_targetable": targetable, "sr_drive_level": 0, "sr_colonies_full_enabled": True,
                 **{f"sr_fl_{n}_dv_capacity": 10 for n in range(1, 10)}, **over}
        created = {"sr_fl_create": lambda w, a: w.vars.update({f"sr_fl_{a['N']}_loc": int(a["CODE"]),
                                                                f"sr_fl_{a['N']}_drive": table["sr_drive_level"]})}
        mode = {"sr_cf_by_hand": 1} if hand else {}
        return World({**mode, "sr_progress_solar_colonization": progress, **(vars or {})},
                     over=_readings(table), stub=self.STUB, on_call=created)

    def test_every_whole_point_loads_into_one_store(self):
        for hand in (True, False):
            with self.subTest(by_hand=hand):
                w = self._world(1000.5, hand=hand)
                w.run("sr_cf_load_month")
                self.assertAlmostEqual(w.vars["sr_progress_solar_colonization"], 0.5)
                self.assertEqual((w.vars["sr_fl_1_loc"], w.vars["sr_fl_1_colony_strength"]), (LOC_CODE["earth"], 1000))
                self.assertEqual(len(w.called("sr_fl_create")), 1)
                # a new store is colony ships alone, whatever sr_fl_create gives a new fleet
                self.assertEqual(w.called("sr_fl_strip_military_at"), [{"N": "1"}])
                self.assertEqual(w.vars["sr_fl_1_dv"], 10)
                self.assertNotIn("sr_fl_1_colony_site", w.vars)
                self.assertEqual(w.called("sr_launch_note_held"), [])
                # next month's progress joins it, with every slot taken
                w.vars["sr_progress_solar_colonization"] += 37
                w.over = self._world(0, free=False).over
                w.run("sr_cf_load_month")
                self.assertEqual(w.vars["sr_fl_1_colony_strength"], 1037)
                self.assertAlmostEqual(w.vars["sr_progress_solar_colonization"], 0.5)
                self.assertNotIn("sr_fl_2_loc", w.vars)

    def test_below_a_point_loads_nothing(self):
        for bar in (0, 0.9, -120):
            for hand in (True, False):
                with self.subTest(bar=bar, by_hand=hand):
                    w = self._world(bar, hand=hand)
                    w.run("sr_cf_load_month")
                    self.assertEqual(w.vars["sr_progress_solar_colonization"], bar)
                    self.assertNotIn("sr_fl_1_loc", w.vars)
                    # By Hand has no launch to note a held bar; Automatic's launch notes its own
                    self.assertEqual(w.called("sr_launch_note_held"), [{}] if hand else [])

    def test_the_lowest_store_takes_the_load(self):
        vars = {**_fleet(3, "earth", strength=300), **_fleet(6, "earth", strength=300)}
        w = self._world(450, vars)
        w.run("sr_cf_load_month")
        self.assertEqual((w.vars["sr_fl_3_colony_strength"], w.vars["sr_fl_6_colony_strength"]), (750, 300))
        self.assertEqual(w.called("sr_fl_create"), [])
        # a programme fleet at Earth, an escort, or a fleet away is no store: a new one
        for why, fleet, strength in (("a programme fleet", _fleet(3, "earth", strength=300, site="ceres"), 0),
                                     ("an escort", _fleet(3, "earth", strength=300), 2),
                                     ("away", _fleet(3, "mars", strength=300), 0)):
            with self.subTest(why=why):
                w = self._world(450, fleet, sr_fl_3_strength=strength)
                w.run("sr_cf_load_month")
                self.assertEqual(w.vars["sr_fl_3_colony_strength"], 300)
                self.assertEqual(w.vars["sr_fl_1_colony_strength"], 450)

    def test_a_store_takes_our_newest_drive_with_each_load(self):
        """§ 14: a store holds no drive of its own; with each load (and each
        month) it takes ours, its propellant full."""
        w = self._world(450, _fleet(2, "earth", strength=300, drive=0, dv=1), free=False, sr_drive_level=2)
        w.run("sr_cf_load_month")
        self.assertEqual((w.vars["sr_fl_2_colony_strength"], w.vars["sr_fl_2_drive"], w.vars["sr_fl_2_dv"]),
                         (750, 2, 10))

    def test_the_holds_keep_progress_and_it_loads_after(self):
        for why, over in (("an enemy fleet or battlestation at Earth", dict(hostile=True)),
                          ("no slot and no store", dict(free=False)),
                          ("nothing to target", dict(targetable=False))):
            with self.subTest(why=why):
                w = self._world(1400, **over)
                w.run("sr_cf_load_month")
                self.assertEqual(w.vars["sr_progress_solar_colonization"], 1400)
                self.assertNotIn("sr_fl_1_loc", w.vars)
                self.assertEqual(w.called("sr_launch_note_held"), [{}])
                # the hold lifts: all of it goes aboard at once
                w.over = self._world(0).over
                w.run("sr_cf_load_month")
                self.assertEqual((w.vars["sr_fl_1_colony_strength"], w.vars["sr_progress_solar_colonization"]),
                                 (1400, 0))
        # the battlestation alone (sr_cf_earth_hostile, which sr_earth_hostile_present misses)
        self.assertIn("NOT = { sr_cf_earth_hostile = yes }", _flat(_block(_strip(_raw(SHIP_EFFECTS)), "sr_cf_load_month")))

    def test_the_load_is_not_the_goal(self):
        """The goal no longer sizes the load: a goal of 225 or 800 loads the same."""
        for goal in (225, 800):
            with self.subTest(goal=goal):
                w = self._world(460, sr_solar_colonization_goal=goal)
                w.run("sr_cf_load_month")
                self.assertEqual((w.vars["sr_fl_1_colony_strength"], w.vars["sr_progress_solar_colonization"]), (460, 0))
        self.assertNotIn("sr_solar_colonization_goal", _block(_strip(_raw(SHIP_EFFECTS)), "sr_cf_load_month"))

    def test_the_month_and_the_ai(self):
        """The launch month loads under Full alone, under either dispatch, before
        the launch; Automatic then launches, By Hand doesn't; the AI never uses By
        Hand and drops it if it inherits it."""
        stub = "sr_cf_load_month|sr_cf_dispatch_target|sr_launch_note_held|sr_cf_pick_auto|sr_fl_cf_points_migrate"
        for ai, full, hand, loads, launches in ((False, True, True, True, False), (False, True, False, True, True),
                                               (False, False, True, False, True), (True, True, True, True, True)):
            vars = {"sr_cf_target": 1, **({"sr_cf_by_hand": 1} if hand else {})}
            w = World(vars, stub=stub,
                      over=_readings({"is_ai": ai, "sr_colonies_full_enabled": full, "sr_launches_barred": False,
                                      "sr_cf_target_ready": True}))
            w.run("sr_cf_launch_month")
            with self.subTest(ai=ai, full=full, by_hand=hand):
                self.assertEqual(bool(w.called("sr_cf_load_month")), loads)
                self.assertEqual("sr_cf_by_hand" in w.vars, hand and not ai)
                self.assertEqual(bool(w.called("sr_cf_dispatch_target")), launches)
                if loads and launches:
                    names = [k for k, _a in w.calls]
                    self.assertLess(names.index("sr_cf_load_month"), names.index("sr_cf_dispatch_target"))
        # barred: nothing loads, nothing launches
        w = World({"sr_cf_target": 1}, stub=stub, over=_readings({"is_ai": False, "sr_colonies_full_enabled": True,
                                                                  "sr_launches_barred": True}))
        w.run("sr_cf_launch_month")
        self.assertEqual((w.called("sr_cf_load_month"), w.called("sr_launch_note_held")), ([], [{}]))


class ByHandDisplayRuleTest(unittest.TestCase):
    """What Colony Fleets says of our stores (§ 14). Under By Hand our lowest
    store takes each load and the others await orders; under Automatic a store
    waits to be drawn by the next launch; a fleet that won't found by itself
    never reads that it waits for the enemy to leave."""

    CUSTOM = ROOT / "common/customizable_localization/sr_fleets_generated_custom_loc.txt"

    def _when(self, vars, n=1, **table):
        body = _parse(_block(_strip(_raw(self.CUSTOM)), f"sr_fl_{n}_cf_when"))
        w = World(vars, over=_readings({"is_ai": False, f"sr_fl_{n}_has_site_here": False,
                                        "sr_colonies_full_enabled": True, **table}))
        for key, _op, v in body:
            if key != "text":
                continue
            trig = [c for c in v if c[0] == "trigger"]
            if not trig or w.holds(trig[0][2]):
                return dict((k, x) for k, _o, x in v if k == "localization_key")["localization_key"]

    def test_a_fleet_s_status(self):
        at_earth, waiting, loading, enemy = (
            "je_space_race_widget_cf_fleet_at_earth", "je_space_race_widget_cf_fleet_waiting",
            "je_space_race_widget_cf_fleet_loading", "je_space_race_widget_cf_fleet_enemy")
        two = {**_fleet(2, "earth", strength=450), **_fleet(5, "earth", strength=300), "sr_cf_by_hand": 1}
        self.assertEqual(self._when(two, n=2), loading)
        self.assertEqual(self._when(two, n=5), waiting)
        for why, vars, table, want in (
                ("By Hand, a store", {**_fleet(1, "earth", strength=450), "sr_cf_by_hand": 1}, {}, loading),
                ("Automatic, a store", _fleet(1, "earth", strength=900), {}, at_earth),
                ("an escort at Earth", _fleet(1, "earth", strength=900), {"sr_fl_1_strength": 2}, waiting),
                ("a player's fleet with no site under an enemy", _fleet(1, "mars", strength=450),
                 {"sr_fl_1_has_site_here": True, "sr_fl_1_enemy_here": True}, waiting),
                ("a programme fleet under an enemy", _fleet(1, "mars", strength=450, site="valles_marineris"),
                 {"sr_fl_1_has_site_here": True, "sr_fl_1_enemy_here": True}, enemy)):
            with self.subTest(why=why):
                self.assertEqual(self._when(vars, **table), want)

    def test_the_load_row_and_the_store_row(self):
        gui = _strip(_raw(ROOT / "gui/journal_entry_widgets/space_race_widget.gui"))
        rows = re.findall(r"te_sr_cf_dest_row = \{\s*blockoverride \"dest_row\" \{\s*visible = \"([^\"]+)\"\s*tooltip = \"(\w+)\"", gui)
        by_tip = dict((tip, vis) for vis, tip in rows)
        hand0 = "ScriptValue('sr_disp_cf_by_hand'), '(CFixedPoint)0'"
        for tip in ("je_space_race_widget_cf_destination_auto", "je_space_race_widget_cf_destination_auto_contested"):
            self.assertIn(hand0, by_tip[tip])
        self.assertIn("ScriptValue('sr_disp_cf_by_hand'), '(CFixedPoint)1'", by_tip["je_space_race_widget_cf_destination_load"])
        self.assertNotIn("je_space_race_widget_cf_destination_hand", by_tip)
        self.assertIn("visible = \"[GreaterThan_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue("
                      "'sr_disp_cf_store_total'), '(CFixedPoint)0' )]\"\n\t\t\t\ttooltip = \"je_space_race_widget_cf_store_tt\"",
                      gui)
        # By Hand reads 1 under Full alone: under Simple the setting is kept and does nothing
        for full, want in ((True, 1), (False, 0)):
            w = World({"sr_cf_by_hand": 1}, over=_readings({"sr_colonies_full_enabled": full}))
            self.assertEqual(w.num("sr_disp_cf_by_hand"), want)

    def test_the_bar_s_goal_is_the_same_under_both(self):
        """§ 14: the bar fills to the same goal under By Hand as under
        Automatic: the load is the goal, the Moon Landing's discount included."""
        goal = gss.STAGE_GOALS
        moon = next(s for s in gss.SITES if s.stage == 0 and s.key in gss.LANDING_SITES)
        base = {"sr_colonies_full_enabled": True, "sr_colonies_contested_enabled": True}
        vars = {"sr_cf_target": moon.index, gss.LANDING_SITES[moon.key]: 1}
        over = _readings({**base, "sr_landing_site_factor": 0.75}, sr_cf_targetable_=True)
        for hand in ({}, {"sr_cf_by_hand": 1}):
            with self.subTest(by_hand=bool(hand)):
                self.assertEqual(World({**vars, **hand}, over=over).num("sr_solar_colonization_goal"), goal[0] * 0.75)
                w = World(hand, gvars={"sr_colonization_stage": 4}, over=_readings(base))
                self.assertEqual(w.num("sr_solar_colonization_goal"), goal[4])
        self.assertEqual(World(over=_readings({"sr_landing_site_factor": 0.75})).num("sr_disp_cf_landing_goal"),
                         goal[0] * 0.75)


class FullDisplayRuleTest(unittest.TestCase):
    """The owner, 2026-12-05: under Full every month's progress goes aboard, so
    the bar "isn't really relevant anymore": the overview's row counts our
    colony ships at Earth with the bar (held progress) toward the next colony,
    and Colony Fleets shows "how many colony ships founding a colony in various
    places costs", and a setback's debt."""

    GUI = ROOT / "gui/journal_entry_widgets/space_race_widget.gui"
    LOC = ROOT / "localization/english/te_journal_entries_l_english.yml"
    # Each Founding a Colony row: its stage and the fleet locations it names.
    ROWS = (("moon", 0, {"earth"}), ("mars", 1, {"mars", "ceres", "vesta", "psyche", "pallas", "hygiea"}),
            ("jupiter", 2, {"venus", "jupiter"}), ("saturn", 3, {"mercury", "saturn"}),
            ("uranus", 4, {"uranus", "neptune"}), ("kuiper", 5, {"pluto", "eris", "makemake", "haumea", "sedna"}))

    @classmethod
    def setUpClass(cls):
        cls.gui = _strip(_raw(cls.GUI))
        cls.loc = dict(re.findall(r'^ (\w+):0 "(.*)"$', _raw(cls.LOC), re.M))

    def test_the_cost_table_is_the_stages(self):
        by_stage = {}
        for site in gss.SITES:
            by_stage.setdefault(site.stage, set()).add(gss.fleet_location(site))
        self.assertEqual({stage: locs for _k, stage, locs in self.ROWS}, by_stage)
        keys = re.findall(r'text = "je_space_race_widget_cf_cost_(\w+)_figure"', self.gui)
        self.assertEqual(keys, ["moon", "landing", *[k for k, _s, _l in self.ROWS][1:]])
        for key, stage, _locs in self.ROWS:
            with self.subTest(row=key):
                self.assertIn(f"ScriptValue('sr_colonization_goal_stage_{stage}')",
                              self.loc[f"je_space_race_widget_cf_cost_{key}_figure"])
        self.assertIn("ScriptValue('sr_disp_cf_landing_goal')", self.loc["je_space_race_widget_cf_cost_landing_figure"])
        self.assertEqual(dict(re.findall(r"sr_colonization_goal_stage_(\d) = \{ value = (\d+) \}",
                                         _raw(ROOT / "common/script_values/sr_sites_generated.txt"))),
                         {str(k): str(v) for k, v in gss.STAGE_GOALS.items()})
        # the table under Full alone; the landing row once we named a site
        table = self.gui[self.gui.index("je_space_race_widget_cf_costs_tt") - 400:]
        self.assertIn("ScriptValue('sr_disp_colonies_full'), '(CFixedPoint)1'", table[:400])
        for named, want in ((True, 1), (False, 0)):
            w = World({"sr_moon_site_tranquility": 1} if named else {})
            self.assertEqual(w.num("sr_disp_cf_landing_site"), want)

    def test_the_debt_row(self):
        for full, bar, debt in ((True, -120, 120), (True, 50, 0), (True, None, 0), (False, -120, 0)):
            vars = {} if bar is None else {"sr_progress_solar_colonization": bar}
            with self.subTest(full=full, bar=bar):
                self.assertEqual(World(vars, over=_readings({"sr_colonies_full_enabled": full})).num("sr_disp_cf_debt"),
                                 debt)
        self.assertIn("ScriptValue('sr_disp_cf_debt'), '(CFixedPoint)0'", self.gui)

    def test_held_progress(self):
        vars = {"sr_progress_solar_colonization": 30, **_fleet(2, "earth", strength=400),
                **_fleet(4, "mars", strength=999)}
        for full, held in ((True, 430), (False, 30)):
            with self.subTest(full=full):
                w = World(vars, over=_readings({"sr_colonies_full_enabled": full, "sr_solar_colonization_goal": 450}))
                self.assertEqual(w.num("sr_colonization_progress_held"), held)
                self.assertAlmostEqual(w.num("sr_disp_progress_frac_solar_colonization"), held / 450)
        w = World({"sr_progress_solar_colonization": -100, **_fleet(2, "earth", strength=400)},
                  over=_readings({"sr_colonies_full_enabled": True}))
        self.assertEqual(w.num("sr_colonization_progress_held"), 300)

    def test_the_overview_row(self):
        card = self.gui[self.gui.index('text = "[SelectLocalization( EqualTo_CFixedPoint( Country.MakeScope.ScriptValue('
                                       "'sr_disp_colonies_full'), '(CFixedPoint)1' ), 'je_space_race_widget_ov_colony_ships_label'"):]
        self.assertIn("'je_space_race_widget_reward_solar_colonization_full'", card)
        self.assertEqual(self.loc["je_space_race_widget_ov_colony_ships_label"], "Colony Ships")
        self.assertIn("ScriptValue('sr_colonization_progress_held')",
                      self.loc["je_space_race_widget_progress_solar_colonization"])
        self.assertIn("$je_space_race_widget_reward_solar_colonization$",
                      self.loc["je_space_race_widget_reward_solar_colonization_full"])

    def test_staged_in_orbit_reads_held_progress(self):
        """Staged in Orbit, the line for a full bar waiting on a launch window,
        counts the colony ships at Earth under Full; under By Hand nothing waits
        for a window, so it never shows."""
        base = {"sr_solar_colonization_running": True, "sr_any_site_unclaimed": True,
                "sr_solar_colonization_goal": 450, "sr_colonies_full_enabled": True}
        vars = {"sr_progress_solar_colonization": 10, **_fleet(2, "earth", strength=890)}
        for hand, shown in ((False, 1), (True, 0)):
            with self.subTest(by_hand=hand):
                w = World({**vars, **({"sr_cf_by_hand": 1} if hand else {})}, over=_readings(base))
                self.assertEqual(w.num("sr_launch_staged_shown"), shown)
                self.assertEqual(w.num("sr_launch_staged_fleets"), 2)
        w = World({"sr_progress_solar_colonization": 10, **_fleet(2, "earth", strength=400)}, over=_readings(base))
        self.assertEqual(w.num("sr_launch_staged_shown"), 0)

    def test_the_events_ask_for_held_progress(self):
        """The flavor events that need some progress first read held progress,
        so under Full, where the bar is nearly always empty, they still fire."""
        events = _strip(_raw(ROOT / "events/space_race_events.txt"))
        self.assertNotIn("var:sr_progress_solar_colonization", events)
        self.assertEqual(len(re.findall(r"sr_colonization_progress_held >= ", events)), 12)


class FoundByHandRuleTest(unittest.TestCase):
    """§ 3.4 in colony ship strength (§ 14): Found founds the world picked at
    the fleet's location if the world is unclaimed, not in ruins, open to our
    programme, its goal at most the fleet's strength, and no enemy fleet is
    there. It uses the world's goal; the rest stays aboard, and nothing comes
    back to the bar."""

    def _world(self, vars, pick, enemy=False, open_=True, **over):
        """The real founding (sr_fl_cf_found_site), with the claim and its
        trailer stubbed and the slot's clear run as the engine's: a fleet left
        below the minimum strength clears every variable of the slot."""
        founded = []
        on_call = {name: (lambda w, a: founded.append(a["KEY"])) for name in FOUND_NAMES}
        on_call["sr_fl_clear_at"] = lambda w, a: [w.vars.pop(v) for v in list(w.vars) if v.startswith(f"sr_fl_{a['N']}_")]
        table = {"scope:op": 1, "scope:pick": SITE[pick].index, "sr_colonies_contested_enabled": True,
                 "sr_fl_1_enemy_here": enemy, "sr_fl_minimum_strength": 0.05, "is_player": True,
                 "sr_landing_site_factor": 0.75, **over}
        w = World({"sr_progress_solar_colonization": 0, **vars}, on_call=on_call,
                  stub=r"sr_cf_after_found|sr_cf_note_diverted", over=_readings(table, sr_cf_targetable_=open_))
        return w, founded

    def test_worked_cases(self):
        vm = SITE["valles_marineris"]
        g = GOAL[vm.stage]
        cases = {
            "exactly the goal: founded, the fleet gone": (_fleet(1, "mars", strength=g), {}, ["valles_marineris"], None),
            "the owner's example, 1000: 200 left of an 800 world's; here 1000 - 450": (
                _fleet(1, "mars", strength=1000), {}, ["valles_marineris"], 1000 - g),
            "a programme fleet at its own world": (_fleet(1, "mars", strength=g, site="valles_marineris"), {},
                                                   ["valles_marineris"], None),
            "one short: refused": (_fleet(1, "mars", strength=g - 1), {}, [], g - 1),
            "under an enemy fleet: refused": (_fleet(1, "mars", strength=g), {"enemy": True}, [], g),
            "a world not open to us: refused": (_fleet(1, "mars", strength=g), {"open_": False}, [], g),
            "elsewhere: refused": (_fleet(1, "ceres", strength=2 * g), {}, [], 2 * g),
        }
        for why, (vars, kw, founded_want, left) in cases.items():
            with self.subTest(why=why):
                w, founded = self._world(vars, "valles_marineris", **kw)
                w.run("sr_fl_by_op", DO="found_pick")
                self.assertEqual(founded, founded_want)
                self.assertEqual(w.vars.get("sr_fl_1_colony_strength"), left)
                self.assertEqual(w.vars["sr_progress_solar_colonization"], 0)
        # the Moon Landing's site uses 225
        moon = next(s for s in gss.SITES if s.stage == 0 and s.key in gss.LANDING_SITES)
        w, founded = self._world({**_fleet(1, "earth", strength=GOAL[0]), gss.LANDING_SITES[moon.key]: 1}, moon.key)
        w.run("sr_fl_by_op", DO="found_pick")
        self.assertEqual(founded, [moon.key])
        self.assertEqual(w.vars["sr_fl_1_colony_strength"], GOAL[0] - GOAL[0] * 0.75)

    def test_the_popup_names_each_refusal(self):
        vm = SITE["valles_marineris"]
        w, _ = self._world(_fleet(1, "mars", strength=GOAL[vm.stage] - 1), "valles_marineris", enemy=True,
                           open_=False, sr_cf_pick_unclaimed=True, sr_cf_pick_unruined=True)
        self.assertEqual(_refusals(w, "sr_fleet_found_on_sgui"),
                         ["sr_fl_req_found_afford_tt", "sr_fl_req_found_open_tt", "sr_fl_req_no_enemy_here_tt"])
        w, _ = self._world(_fleet(1, "mars", strength=GOAL[vm.stage]), "valles_marineris",
                           sr_cf_pick_unclaimed=True, sr_cf_pick_unruined=True)
        self.assertEqual(_refusals(w, "sr_fleet_found_on_sgui"), [])
        # Found on the page: greyed under an enemy fleet, with no world to found, or no ships
        w, _ = self._world(_fleet(1, "mars", strength=GOAL[vm.stage]), "valles_marineris", enemy=True,
                           sr_fl_1_has_site_here=True)
        self.assertEqual(_refusals(w, "sr_fleet_found_sgui"), ["sr_fl_req_no_enemy_here_tt"])

    def test_the_popup_shows_what_the_click_uses(self):
        """The popup's Uses figure is the goal the founding reads."""
        row = "\n".join(gsf._found_row(1, SITE["venus"]))
        self.assertIn("JournalEntry.GetCountry.MakeScope.ScriptValue('sr_cf_goal_venus')", row)
        self.assertNotIn("cf_ship_goal", row)
        found = _flat(_block(_strip(_raw(SHIP_EFFECTS)), "sr_fl_cf_found_claim"))
        self.assertIn("name = sr_cf_found_cost value = sr_cf_goal_$KEY$", found)
        hand = _flat(_block(_strip(_raw(SHIP_EFFECTS)), "sr_fl_cf_found_by_hand"))
        self.assertIn("sr_fl_$N$_colony_strength_value >= sr_cf_goal_$KEY$", hand)
        self.assertNotIn("sr_progress_solar_colonization", hand)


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
                         {"sr_cf_notice_target", "sr_cf_notice_founded", "sr_cf_notice_waiting",
                          "sr_cf_notice_left"})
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


class MigrationRuleTest(unittest.TestCase):
    """§ 14: a game saved between #2374 and this change holds colony ships as a
    count and a stage. Once a game every slot of every fleet power turns its
    count times its stage's goal into colony ship strength; the count and the
    stage go. The self-check logs OK when any slot held ships, and BROKEN a
    month later if a count or a stage is still there."""

    def _world(self, vars, month=100):
        w = World(vars, on_call={"every_in_global_list":
                                 lambda world, a: world.effect("sr_fl_each_slot", "=", a["sr_fl_each_slot"])})
        self._month(w, month)
        return w

    def _month(self, w, month):
        def over(name):
            if name == "te_history_month_index":
                return month
            if name == "any_in_global_list":
                return w.call_trigger("sr_fl_any_legacy_colony")
            return None
        w.over = over

    def _logs(self, w):
        return [text for kind, text in w.events if kind == "log"]

    def test_each_stage_s_ships_become_their_goal(self):
        for stage, goal in GOAL.items():
            with self.subTest(stage=stage):
                w = self._world({"sr_fl_2_colony": 3, "sr_fl_2_colony_stage": stage, "sr_fl_2_loc": 1})
                w.run("sr_fl_cf_points_migrate")
                self.assertEqual(w.vars["sr_fl_2_colony_strength"], 3 * goal)
                self.assertNotIn("sr_fl_2_colony", w.vars)
                self.assertNotIn("sr_fl_2_colony_stage", w.vars)

    def test_the_worked_cases(self):
        vars = {
            # a programme fleet in flight: one ship of its world's stage
            "sr_fl_1_colony": 1, "sr_fl_1_colony_stage": 1, "sr_fl_1_dest": 3, "sr_fl_1_colony_site": 1,
            # By Hand's three Mars ships at Earth
            "sr_fl_4_colony": 3, "sr_fl_4_colony_stage": 1, "sr_fl_4_loc": 1,
            # a count with no stage: stage 0's goal
            "sr_fl_6_colony": 2, "sr_fl_6_loc": 1,
            # a stage with no count: the stage goes
            "sr_fl_8_colony_stage": 4, "sr_fl_8_loc": 1,
        }
        w = self._world(vars)
        w.run("sr_fl_cf_points_migrate")
        self.assertEqual((w.vars["sr_fl_1_colony_strength"], w.vars["sr_fl_4_colony_strength"],
                          w.vars["sr_fl_6_colony_strength"]), (GOAL[1], 3 * GOAL[1], 2 * GOAL[0]))
        self.assertEqual(w.vars["sr_fl_1_colony_site"], 1)
        self.assertNotIn("sr_fl_8_colony_strength", w.vars)
        self.assertFalse(w.call_trigger("sr_fl_any_legacy_colony"))
        logs = self._logs(w)
        self.assertEqual(len(logs), 1)
        self.assertIn("TE_SELF_CHECK OK colony_points_migrated", logs[0])
        self.assertEqual((w.gvars["sr_cf_log_mig_slots"], w.gvars["sr_cf_log_mig_strength"]),
                         (3, GOAL[1] + 3 * GOAL[1] + 2 * GOAL[0]))
        self.assertEqual(w.gvars["sr_cf_points_migrated"], 100)

    def test_it_runs_once_and_checks_once(self):
        w = self._world({"sr_fl_4_colony": 3, "sr_fl_4_colony_stage": 1, "sr_fl_4_loc": 1})
        w.run("sr_fl_cf_points_migrate")
        before = dict(w.vars)
        # the same month, a later tick: nothing
        w.run("sr_fl_cf_points_migrate")
        self.assertEqual(w.vars, before)
        self.assertEqual(len(self._logs(w)), 1)
        # a later month: the check, clean, logs nothing more
        self._month(w, 101)
        w.run("sr_fl_cf_points_migrate")
        self.assertIn("sr_cf_points_migrated_checked", w.gvars)
        self.assertEqual(len(self._logs(w)), 1)
        # strength stays put however often it runs; a count put back is not converted again
        w.vars["sr_fl_4_colony"] = 1
        self._month(w, 140)
        w.run("sr_fl_cf_points_migrate")
        self.assertEqual(w.vars["sr_fl_4_colony_strength"], 3 * GOAL[1])

    def test_broken_a_month_later_if_a_count_is_left(self):
        w = self._world({"sr_fl_4_colony": 3, "sr_fl_4_colony_stage": 1, "sr_fl_4_loc": 1})
        w.run("sr_fl_cf_points_migrate")
        w.vars["sr_fl_7_colony_stage"] = 2
        self._month(w, 100)
        w.run("sr_fl_cf_points_migrate")
        self.assertEqual(len(self._logs(w)), 1)
        self._month(w, 101)
        w.run("sr_fl_cf_points_migrate")
        self.assertIn("TE_SELF_CHECK BROKEN colony_points_migrated", self._logs(w)[-1])
        w.run("sr_fl_cf_points_migrate")
        self.assertEqual(len(self._logs(w)), 2)

    def test_no_ships_logs_nothing(self):
        w = self._world({"sr_fl_3_loc": 1})
        w.run("sr_fl_cf_points_migrate")
        self.assertEqual(self._logs(w), [])
        self.assertEqual(w.gvars["sr_cf_points_migrated"], 100)

    def test_a_count_of_none_leaves_no_strength(self):
        """A slot whose count is 0 carries no strength after: every reader tests
        at least 1, so a 0 left behind would do nothing, but the slot's record
        stays clean (the review's mutation U)."""
        w = self._world({"sr_fl_5_colony": 0, "sr_fl_5_colony_stage": 2, "sr_fl_5_loc": 1})
        w.run("sr_fl_cf_points_migrate")
        for name in ("colony", "colony_stage", "colony_strength"):
            self.assertNotIn(f"sr_fl_5_{name}", w.vars)

    LEGACY = {"sr_fl_1_loc": 1, "sr_fl_1_colony": 2, "sr_fl_1_colony_stage": 1, "sr_fl_1_drive": 1, "sr_fl_1_dv": 5}

    def _slot_world(self, vars, table, stub):
        """A world where every_in_global_list walks our country alone, and
        sr_fl_each_slot's month runs slot 1's (the others are empty)."""
        cleared = []

        def each_slot(world, a):
            if a["DO"] == "month":
                world.effect("sr_fl_month_at", "=", [("N", "=", "1")])
            else:
                world.effects(world.script.body("effect", "sr_fl_each_slot", (("DO", a["DO"]),)))
        on_call = {"every_in_global_list": lambda world, a: world.effect("sr_fl_each_slot", "=", a["sr_fl_each_slot"]),
                   "sr_fl_each_slot": each_slot,
                   "sr_fl_clear_at": lambda world, a: cleared.append(a["N"])}
        over = _readings({"te_history_month_index": 100, "sr_fl_minimum_strength": 0.05, "sr_fl_1_strength_full": 0,
                          "sr_pers_per_point": 1, "sr_pers_per_battalion": 1, "sr_fl_1_marines_value": 0,
                          "sr_fl_1_marine_capacity": 0, "any_in_global_list": False, **table})
        return World(vars, over=over, stub=stub, on_call=on_call), cleared

    def test_a_country_month_before_the_fleets_month_keeps_an_old_slot(self):
        """The review of § 14 (F2): a country's monthly pulse runs on its own
        30-day timer, so after loading it can come before the fleets' first
        month or tick, the migration's other two call sites. An old slot (a
        count and a stage, no strength) read as no colony ships and below the
        minimum strength, and its month cleared it. The country month now
        migrates first, so the slot is a fleet of colony ships alone."""
        stub = ("sr_sc_one_per_nation|sr_fl_join_powers|sr_pers_migrate_once|sr_sc_month|sr_reserve_auto_step"
                "|sr_fl_upkeep_refresh|sr_fl_ws_refresh|sr_orbital_superiority_refresh|sr_pers_close"
                "|sr_loc_refresh_snapshot|sr_fl_leave_powers|sr_fl_cf_month_at|sr_pers_note_lost")
        w, cleared = self._slot_world(dict(self.LEGACY), {"sr_pers_marines_first_on": False, "is_ai": False,
                                                          "is_player": False, "sr_fleet_power": True,
                                                          "sr_colonies_full_enabled": True}, stub)
        w.run("sr_fl_country_month")
        self.assertEqual(cleared, [])
        self.assertEqual(w.vars["sr_fl_1_colony_strength"], 2 * GOAL[1])
        self.assertNotIn("sr_fl_1_colony", w.vars)
        self.assertEqual(w.called("sr_fl_cf_month_at"), [{"N": "1"}])
        names = [k for k, _a in w.calls]
        self.assertLess(names.index("sr_fl_join_powers"), names.index("sr_fl_cf_points_migrate"))
        self.assertLess(names.index("sr_fl_cf_points_migrate"), names.index("sr_reserve_auto_step"))
        self.assertIn("TE_SELF_CHECK OK colony_points_migrated", self._logs(w)[0])

    def test_the_launch_month_migrates_before_a_load(self):
        """The programme's month reads our stores (By Hand's load, Automatic's
        draw): under Full it migrates first, so an old By Hand stack takes the
        month's load rather than a new store starting beside it. Under Simple
        it waits for Full (the fleets are paused there)."""
        table = {"is_ai": False, "sr_launches_barred": False, "sr_solar_colonization_goal": 450,
                 "sr_cf_earth_hostile": False, "sr_fl_has_free_slot": True, "sr_cf_any_targetable": True,
                 "sr_drive_level": 1, "sr_cf_best_score": 0, "sr_cf_no_score": 0,
                 **{f"sr_fl_{n}_dv_capacity": 10 for n in range(1, 10)}}
        for full in (True, False):
            vars = {**self.LEGACY, "sr_cf_by_hand": 1, "sr_progress_solar_colonization": 450}
            w, _cleared = self._slot_world(vars, {**table, "sr_colonies_full_enabled": full},
                                           "sr_fl_strip_military_at|sr_launch_note_held|sr_fl_create")
            w.run("sr_cf_launch_month")
            with self.subTest(full=full):
                if full:
                    self.assertEqual(w.vars["sr_fl_1_colony_strength"], 2 * GOAL[1] + 450)
                    self.assertEqual(w.called("sr_fl_create"), [])
                else:
                    self.assertEqual((w.vars["sr_fl_1_colony"], w.vars["sr_progress_solar_colonization"]), (2, 450))
                    self.assertNotIn("sr_cf_points_migrated", w.gvars)


class LegacyNamesTest(unittest.TestCase):
    """§ 14 leaves no colony ship count, stage, ship goal, refund, reuse or
    By Hand stage anywhere the game reads, but in the migration and the slot's
    clear (gen_space_fleets.LEGACY_COLONY_VARS). The list is the colony points
    design's § 7, every name it removed (the review of § 14, N9)."""

    GONE = re.compile(
        # variables: the count and the stage (sr_fl_<n>_colony, _colony_stage), the battle's chance
        r"sr_fl_(?:\d|\$N\$)_colony(?:_value|_stage(?:_value)?)?\b|sr_bt_cf_chance"
        # generated by gen_space_fleets: the ship goal, the pick's stage test, the By Hand stack,
        # Transfer's stage test, the stage form of cf_any_site, the slot for a location and stage
        r"|cf_ship_goal|pick_stage_ok|cf_hand_stack|xf_stage_ok|cf_any_site|sr_cf_slot_for_\w+_\d"
        # generated by gen_solar_sites: the pick's stage lists, By Hand's stage, goal and room,
        # the unclaimed lists by stage, the idle-at-Earth test
        r"|sr_cf_pick_stage_upto_|sr_cf_hand_\w+|sr_cf_unclaimed_upto_|cf_idle_at_earth|sr_cf_new_stage"
        # effects: reuse, its finders, By Hand's stack and its two steps, Found's refund
        r"|sr_fl_cf_reuse|sr_fl_cf_find_reuse|sr_fl_cf_find_hand_stack|sr_fl_cf_hand_add_at|sr_fl_cf_hand_new_at"
        r"|sr_fl_cf_found_refund"
        # hand-written triggers and values
        r"|sr_fl_cf_outpaced|sr_cf_battle_loss_chance"
        # GUI: the page's stage tile, Found's stage and its refund column
        r"|fp_colony_stage|\bfs_stage\b|fo_col_refund"
        # loc: Built for Stage, Transfer's and Found's stage refusals, the one-ship battle lines,
        # By Hand's Next Ship row
        r"|fw_colony_stage|sr_fl_xf_stage_tt|sr_fl_req_found_stage_tt|sr_battle_colony_one_(?:kept|lost)_tt"
        r"|je_space_race_widget_cf_next_hand|je_space_race_widget_cf_destination_hand")
    ALLOWED = ("sr_fl_cf_migrate_at", "sr_fl_any_legacy_colony", "sr_fl_clear_at")

    def test_no_old_names(self):
        paths = [p for d in ("common", "events", "gui") for p in (ROOT / d).rglob("*")
                 if p.suffix in (".txt", ".gui") and ("sr_" in p.name or "space_race" in p.name)]
        paths += sorted((ROOT / "localization/english").glob("*.yml"))
        self.assertGreater(len(paths), 20)
        for path in paths:
            text = _strip(_raw(path)) if path.suffix != ".yml" else _raw(path)
            for name in self.ALLOWED:
                m = re.search(rf"(?m)^{name}\s*=\s*\{{", text)
                if m:
                    body = _block(text, name)
                    text = text[:m.start()] + text[m.end() + len(body) + 1:]
            with self.subTest(path=path.name):
                self.assertEqual(sorted(set(self.GONE.findall(text)))[:5], [])

    def test_the_bar_s_goal_has_no_by_hand_branch(self):
        """§ 7: the By Hand branch of sr_solar_colonization_goal went; the bar
        fills to the same goal under either dispatch."""
        goal = _block(_strip(_raw(ROOT / "common/script_values/space_race_values.txt")), "sr_solar_colonization_goal")
        self.assertNotIn("sr_cf_by_hand", goal)

    def test_the_legacy_names_are_cleared(self):
        clear = _flat(_block(_strip(_raw(ROOT / gsf.EFFECTS_OUT)), "sr_fl_clear_at"))
        for name in gsf.LEGACY_COLONY_VARS:
            self.assertIn(f"sr_fl_$N$_{name}", clear)


if __name__ == "__main__":
    unittest.main()
