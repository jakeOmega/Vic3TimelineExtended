"""Arable land from state_arable_land_mult reaches state regions that several countries share.

`add_arable_land` adds to a whole state region and the engine shares it out among the states there, so
minor_events_timelineextended.1 works the amount out for the region: each part's base land times its own owner's
multiplier, less what is noted on the region. The tests run the script itself (the event's effects and the script
values it reads) on a toy map: once in a region one country holds, in shared ones, through splits and merges, and
beside the late start companion mod's own one-time version (te_late_start_add_split_land).

Run: .venv/bin/python -m pytest test_arable_land_refresh.py -q
"""
import math
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOKEN = re.compile(r'"[^"]*"|[{}]|[<>!?]=|[<>=]|[^\s{}<>=!?"]+')


def parse(text):
    """Script as a list of (key, operator, value); a value is a string or such a list."""
    text = re.sub(r'^([^"#\n]*(?:"[^"\n]*"[^"#\n]*)*)#[^\n]*', r"\1", text.lstrip("\ufeff"), flags=re.M)
    tokens = TOKEN.findall(text)

    def block(i):
        out = []
        while i < len(tokens) and tokens[i] != "}":
            key, op, i = tokens[i], tokens[i + 1], i + 2
            if tokens[i] == "{":
                value, i = block(i + 1)
            else:
                value = tokens[i]
            i += 1
            out.append((key, op, value))
        return out, i
    return block(0)[0]


def entries(path, names):
    text = (ROOT / path).read_text(encoding="utf-8-sig")
    found = {}
    for name in names:
        body = re.search(rf"^{re.escape(name)} = \{{\n.*?^\}}", text, re.M | re.S)
        found[name] = parse(body.group(0))[0][2]
    return found


VALUES = entries("common/script_values/extra_script_values.txt", [
    "te_region_arable_land_added", "te_region_arable_land_total", "te_region_arable_land_base",
    "te_region_arable_land_parts", "te_state_arable_land_added", "te_state_arable_land_wanted",
    "state_arable_land_add_script_value",
    "te_arable_land_due_value", "te_arable_land_removal_slack", "arable_land_base"])
EVENTS = entries("events/minor_events.txt", ["minor_events_timelineextended.1", "minor_events_timelineextended.11"])
IMMEDIATE = {name: dict((k, v) for k, _, v in body)["immediate"] for name, body in EVENTS.items()}


class Region:
    def __init__(self, land, *parts, rounding=None):
        """parts: (owner, share of the land). rounding: what the engine does to a part's land, if anything."""
        self.land, self.vars, self.rounding = land, {}, rounding or (lambda x: x)
        self.states = [State(self, owner, share) for owner, share in parts]


class State:
    def __init__(self, region, owner, share):
        self.region, self.owner, self.share, self.vars = region, owner, share, {}

    @property
    def arable(self):
        return self.region.rounding(self.region.land * self.share)


class Country:
    def __init__(self, name, mult=0.0):
        self.name, self.mult, self.vars = name, mult, {}


def fixed(x):
    """The engine's five decimals, cut."""
    return math.trunc(round(x * 100000, 3)) / 100000


class Game:
    def __init__(self, *regions):
        self.regions, self.globals, self.locals, self.log, self.queued = regions, {}, {}, [], []

    def read(self, expr, scope, prev=None):
        if isinstance(expr, list):
            return self.value(expr, scope)
        if expr.startswith("PREV."):
            return self.read(expr[5:], prev)
        if expr.startswith("var:"):
            return scope.vars[expr[4:]]
        if expr.startswith("local_var:"):
            return self.locals[expr[10:]]
        if expr == "arable_land":
            return scope.arable
        if expr == "modifier:state_arable_land_mult":
            return scope.owner.mult
        if expr == "THIS":
            return scope
        if expr in VALUES:
            return self.value(VALUES[expr], scope)
        return {"yes": True}.get(expr) or float(expr)

    def value(self, body, scope):
        return self.steps(body, scope, 0.0)

    def steps(self, body, scope, total):
        taken = False
        for key, _, val in body:
            if key == "value":
                total = self.read(val, scope)
            elif key == "add":
                total += self.read(val, scope)
            elif key == "subtract":
                total -= self.read(val, scope)
            elif key == "multiply":
                total = fixed(total * self.read(val, scope))
            elif key == "divide":
                total = fixed(total / self.read(val, scope))
            elif key == "min":
                total = max(total, self.read(val, scope))
            elif key == "floor":
                total = math.floor(total)
            elif key == "state_region":
                total = self.steps(val, scope.region, total)
            elif key == "every_scope_state":
                for state in self.states(scope, val):
                    total = self.steps([e for e in val if e[0] != "limit"], state, total)
            elif key in ("if", "else"):
                run = not taken if key == "else" else self.true(dict((k, v) for k, _, v in val)["limit"], scope)
                taken = run
                if run:
                    total = self.steps([e for e in val if e[0] != "limit"], scope, total)
            else:
                raise NotImplementedError(key)
        return total

    def states(self, scope, body):
        if isinstance(scope, Country):
            found = [s for r in self.regions for s in r.states if s.owner is scope]
        else:
            found = list(scope.states)
        limit = [v for k, _, v in body if k == "limit"]
        return [s for s in found if not limit or self.true(limit[0], s)]

    def true(self, body, scope):
        return all(self.test(e, scope) for e in body)

    def test(self, entry, scope):
        key, op, val = entry
        if key == "NOT":
            return not self.true(val, scope)
        if key == "OR":
            return any(self.test(e, scope) for e in val)
        if key == "has_variable":
            return val in scope.vars
        if key == "has_global_variable":
            return val in self.globals
        if key == "state_region":
            return self.true(val, scope.region)
        a, b = self.read(key, scope), self.read(val, scope)
        return {">": a > b, "<": a < b, ">=": a >= b, "<=": a <= b}[op]

    def run(self, body, scope, root, prev=None):
        taken = False
        for key, _, val in body:
            if key in ("if", "else"):
                run = not taken if key == "else" else self.true(dict((k, v) for k, _, v in val)["limit"], scope)
                taken = run
                if run:
                    self.run([e for e in val if e[0] != "limit"], scope, root, prev)
            elif key == "every_scope_state":
                for state in self.states(scope, val):
                    self.run([e for e in val if e[0] != "limit"], state, root, scope)
            elif key == "state_region":
                self.run(val, scope.region, root, scope)
            elif key == "ROOT":
                self.run(val, root, root, scope)
            elif key == "global_var:te_arable_shared_check_region":
                if "te_arable_shared_check_region" in self.globals:
                    self.run(val, self.globals["te_arable_shared_check_region"], root, scope)
            elif key in ("set_variable", "set_local_variable", "set_global_variable"):
                store = {"set_variable": getattr(scope, "vars", None), "set_local_variable": self.locals,
                         "set_global_variable": self.globals}[key]
                args = {k: v for k, _, v in val}
                store[args["name"]] = self.read(args["value"], scope, prev)
            elif key == "change_variable":
                args = {k: v for k, _, v in val}
                if "add" in args:
                    scope.vars[args["name"]] += self.read(args["add"], scope, prev)
                else:
                    scope.vars[args["name"]] *= self.read(args["multiply"], scope, prev)
            elif key == "remove_variable":
                scope.vars.pop(val)
            elif key == "remove_global_variable":
                self.globals.pop(val, None)
            elif key == "add_arable_land":
                scope.land += self.read(val, scope, prev)
            elif key == "trigger_event":
                self.queued.append((dict((k, v) for k, _, v in val)["id"], scope))
            elif key == "debug_log":
                self.log.append(val)
            elif key != "debug_log_scopes":
                raise NotImplementedError(key)

    def refresh(self, *countries):
        for country in countries:
            self.run(IMMEDIATE["minor_events_timelineextended.1"], country, country)

    def companion(self):
        """te_late_start_add_split_land (companions/late_start_1946, once, a day after a 1946 campaign opens)."""
        due = {s: math.floor(s.arable * s.owner.mult) for r in self.regions
               if len({s.owner for s in r.states}) > 1 for s in r.states if "arable_land_added" not in s.vars}
        for state, amount in due.items():
            state.region.land += max(amount, 0)
            state.vars["arable_land_added"] = amount


class ArableLandRefresh(unittest.TestCase):
    def test_a_region_one_country_holds_gets_base_times_mult(self):
        a = Country("A", 0.1)
        for land in (7, 40, 375, 553):
            with self.subTest(land=land):
                a.mult, total = 0.0, 0
                region = Region(land, (a, 1.0))
                game = Game(region)
                for step in (0.10, 0.15, 0.30, 0.30, 1.20, 0.30, 0.50):
                    a.mult = round(a.mult + step, 2)
                    total = land + math.floor(land * a.mult + 1e-6)
                    for _ in range(3):
                        game.refresh(a)
                        self.assertEqual(region.land, total)
                a.mult = 0.25
                game.refresh(a)
                self.assertEqual(region.land, land + math.floor(land * 0.25))

    def test_a_shared_region_gets_each_parts_land_times_its_owners_mult(self):
        a, b = Country("A", 0.5), Country("B", 0.1)
        region = Region(400, (a, 0.75), (b, 0.25))
        game = Game(region)
        for order in ((a, b), (b, a), (a, b, a)):
            game.refresh(*order)
            self.assertEqual(region.land, 400 + 300 * 0.5 + 100 * 0.1)

    def test_a_merge_and_a_split_neither_lose_nor_repeat_the_land(self):
        a, b = Country("A", 0.5), Country("B", 0.5)
        region = Region(400, (a, 0.5), (b, 0.5))
        game = Game(region)
        game.refresh(a, b)
        self.assertEqual(region.land, 600)
        # B's part joins A's, and its state's variables go with it
        region.states = [State(region, a, 1.0)]
        game.refresh(a)
        self.assertEqual(region.land, 600)
        region.states = [region.states[0], State(region, b, 0.3)]
        region.states[0].share = 0.7
        game.refresh(a, b)
        self.assertEqual(region.land, 600)

    def test_an_older_saves_notes_are_kept(self):
        """A region held whole in a save from before the change, some since split, counts what it has had."""
        a, b = Country("A", 0.25), Country("B", 0.25)
        whole, split = Region(500, (a, 1.0)), Region(500, (a, 0.6), (b, 0.4))
        whole.states[0].vars["arable_land_added"] = split.states[0].vars["arable_land_added"] = 100
        Game(whole, split).refresh(a, b)
        self.assertEqual((whole.land, split.land), (500, 500))

    def test_no_land_twice_beside_the_late_start_companion(self):
        for first in ("companion", "mod", "one owner, companion, the other"):
            with self.subTest(first=first):
                a, b = Country("A", 0.55), Country("B", 0.55)
                region = Region(400, (a, 0.75), (b, 0.25))
                game = Game(region)
                if first == "companion":
                    game.companion()
                elif first == "mod":
                    game.refresh(a, b)
                    game.companion()
                else:
                    game.refresh(a)
                    game.companion()
                game.refresh(a, b)
                self.assertEqual(region.land, 620)

    def test_rounded_parts_settle(self):
        """If the engine rounds a part's land, the amount due wobbles: the land must settle, near its exact figure."""
        for rounding in (math.floor, round):
            for land, shares, mult in ((40, [.33, .31, .2, .06, .05, .02, .01, .02], .55), (335, [.19] * 5 + [.05], 2.35),
                                       (21, [.5, .5], 3.9), (10, [.32, .22, .16, .13, .17], 4.2)):
                with self.subTest(rounding=rounding.__name__, land=land):
                    owners = [Country(str(i), mult) for i in range(len(shares))]
                    region = Region(land, *zip(owners, shares), rounding=rounding)
                    game, seen = Game(region), []
                    for _ in range(30):
                        game.refresh(*owners)
                        seen.append(region.land)
                    self.assertEqual(len(set(seen[10:])), 1, seen)
                    self.assertLess(abs(seen[-1] - land * (1 + mult)), len(shares) * (1 + mult) + 1)

    def test_a_large_fall_takes_land_back_in_a_shared_region(self):
        a, b = Country("A", 1.0), Country("B", 1.0)
        region = Region(400, (a, 0.75), (b, 0.25))
        game = Game(region)
        game.refresh(a, b)
        region.states[0].owner = Country("C", 0.0)
        game.refresh(b)
        self.assertEqual(region.land, 500)

    def test_the_panels_base_is_the_states_share_of_the_natural_land(self):
        a, b = Country("A", 0.5), Country("B", 0.5)
        region = Region(400, (a, 0.75), (b, 0.25))
        game = Game(region)
        game.refresh(a, b)
        self.assertEqual([game.read("arable_land_base", s) for s in region.states], [300, 100])

    def test_the_self_check_reads_a_shared_region_once(self):
        for lands, verdict in ((True, "OK"), (False, "BROKEN")):
            with self.subTest(verdict=verdict):
                a, b = Country("A", 0.5), Country("B", 0.5)
                region = Region(400, (a, 0.75), (b, 0.25))
                game = Game(region)
                game.refresh(a, b)
                game.refresh(a, b)
                self.assertEqual([e[0] for e in game.queued], ["minor_events_timelineextended.11"])
                if not lands:
                    region.land = 400
                game.run(IMMEDIATE["minor_events_timelineextended.11"], a, a)
                self.assertIn(f"TE_SELF_CHECK {verdict} arable_shared_region", game.log[0])


if __name__ == "__main__":
    unittest.main()
