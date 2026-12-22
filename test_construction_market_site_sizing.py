"""The Construction Sites deliver the purchase, and never many times it.

In a market game the week's construction purchase is delivered by the country's Construction Sites
(te_construction_market_site, level 1): the weekly pulse gives each a throughput modifier, and a site delivers
its throughput times its staffing. The government queue spends whatever the sites deliver and the treasury pays
for it, so sizing past the purchase bills the player for construction they did not order.

Three versions:

- Until 2026-11-13 each site got its share of the purchase divided by its own staffing, and a site under 10%
  staffed got ten times its share, each value written to one country variable that every site re-read between
  pulses (a Workshop report: construction costing millions on a purchase of 50,000).
- #1770 gave every site one throughput, the purchase over the country's site levels, and took each site to be
  full within its first week. A site in fact hires a tenth of its jobs a week, one laborer of ten, whatever its
  group's hiring rates say, and most sites are removed before they fill: a country whose construction moved
  between states got a fifth of its purchase (docs/testing/ai-economy-playtest.md, "First verdict").
- Now, as the Free Market Construction mod does it: once a site has a laborer, its state takes a modifier that
  cuts the group's jobs by 90%, to the one laborer a level a site hires in its first week, so the site is fully
  staffed. The crew pass marks such a site's state, and the purchase is divided over the marked ("crewed")
  sites only. A site is marked only at 105% staffed or less: one cut while it held more laborers than the cut
  leaves jobs for waits, at no throughput, until a weekly pass finds the surplus gone. One site always stands
  in the capital and keeps its laborer, so a country never waits for a new site's first hire; it stands by
  while another site has a crew and the capital builds nothing (owner, 2026-11-14). A site that arrives with a
  state that changed hands is taken out of the count at once.

This file runs the script itself. A small interpreter executes the crew pass, the sizing, the self-checks
(common/scripted_effects/te_construction_market_update_effects.txt), the placement of sites and the hook for a
state that changes hands (te_construction_market_sector_placement_effects.txt, the on_actions) and the values
(common/script_values/te_construction_market_sector_placement_values.txt) over a model of the sites, week after
week, under each thing the engine might do with a site's surplus laborers and each order the weekly hiring and
the weekly pulse can come in. It knows only the effects and triggers these scripts use and fails on any other,
so a change to the script either runs here or says what the model lacks.

Run: python3 -m unittest test_construction_market_site_sizing -v
"""
import itertools
import math
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VALUES = ROOT / "common/script_values/te_construction_market_sector_placement_values.txt"
EFFECTS = ROOT / "common/scripted_effects/te_construction_market_update_effects.txt"
PLACEMENT = ROOT / "common/scripted_effects/te_construction_market_sector_placement_effects.txt"
DIRECT = ROOT / "common/scripted_effects/te_construction_market_direct_effects.txt"
MODIFIERS = ROOT / "common/static_modifiers/te_construction_market_modifiers.txt"
MODIFIER_TYPES = ROOT / "common/modifier_type_definitions/mod_entity_modifier_types.txt"
PMS = ROOT / "common/production_methods/te_construction_market_pms.txt"
ON_ACTIONS = ROOT / "common/on_actions/te_construction_market_on_actions.txt"
SITE = "te_construction_market_site"
THROUGHPUT = "te_construction_market_site_throughput"
CAPACITY = "te_construction_market_capacity_modifier"
CREW_MARK = "te_cm_site_crew"
CREW_MODIFIER = "te_construction_market_crew_modifier"
EMPLOYEE_MULT = "building_group_te_construction_market_bg_employee_mult"
PURCHASE = "te_construction_market_total_use_target"
# The base game's DEFAULT_MAX_HIRING_RATE: the share of its jobs a building may hire in a week. Measured on
# these sites, 2026-11-13: 119 of 168 sites under ten weeks old held exactly one laborer for each week.
HIRING_RATE = 0.1
# The script's values keep five decimals, so a share times its sites can be a hundred-thousandth over.
ROUNDING = 1e-3

TOKEN = re.compile(r'"[^"]*"|[{}]|\?=|<=|>=|!=|[=<>]|[^\s{}=<>?!"]+')
OPS = ("=", "?=", "<", ">", "<=", ">=", "!=")


def code(path):
    """A script file's text without its comments."""
    return "\n".join(line.split("#", 1)[0] for line in path.read_text(encoding="utf-8-sig").splitlines())


def parse(tokens, pos=0):
    """Items of a block as (key, op, value) in file order; value is a str or a list of items."""
    items = []
    while pos < len(tokens) and tokens[pos] != "}":
        key = tokens[pos]
        if pos + 1 >= len(tokens) or tokens[pos + 1] not in OPS:
            raise ValueError("bare token %r" % key)
        op = tokens[pos + 1]
        if tokens[pos + 2] == "{":
            value, pos = parse(tokens, pos + 3)
            pos += 1  # the closing brace
        else:
            value, pos = tokens[pos + 2], pos + 3
        items.append((key, op, value))
    return items, pos


def load(*paths):
    """{name: body} of every top-level block of the files."""
    out = {}
    for path in paths:
        items, _ = parse(TOKEN.findall(code(path)))
        out.update({key: value for key, _op, value in items if isinstance(value, list)})
    return out


def body_of(text, name):
    """The text of the top-level block `name = { ... }`, to its closing brace in column 0."""
    start = text.index("\n%s = {" % name) + 1
    return text[start:text.index("\n}", start)]


def flat(text):
    return " ".join(text.split())


def compare(left, op, right):
    return {"=": left == right, "?=": left == right, "!=": left != right, ">=": left >= right,
            "<=": left <= right, ">": left > right, "<": left < right}[op]


class Scoped:
    """Something that holds variables, some of which run out."""

    def __init__(self, world):
        self.world = world
        self.vars = {}  # name -> (value, the day it runs out or None)

    def has(self, name):
        if name not in self.vars:
            return False
        if self.vars[name][1] is not None and self.world.day >= self.vars[name][1]:
            del self.vars[name]
            return False
        return True

    def get(self, name):
        if not self.has(name):
            raise AssertionError("var:%s read while unset" % name)
        return self.vars[name][0]


class State(Scoped):
    def __init__(self, country, building=False):
        super().__init__(country.world)
        self.country = country
        self.modifiers = []  # names, one entry for each copy
        self.site = None
        self.building = building  # something is under construction here
        country.states.append(self)

    @property
    def is_capital(self):
        return self.country.capital is self


class Site:
    def __init__(self, state, level=1, laborers=0):
        assert state.site is None, "a second site in one state"
        self.state = state
        state.site = self
        self.level = level
        self.laborers = laborers
        self.capacity = None  # the capacity modifier's multiplier, or the variable it re-reads
        self.known_jobs = 10 * level  # the jobs the engine's last employment update saw

    @property
    def country(self):
        return self.state.country

    @property
    def jobs(self):
        world = self.country.world
        cut = 1.0 if world.inert_cut else 1 + sum(world.cut for name in self.state.modifiers if name == CREW_MODIFIER)
        return round(10 * self.level * cut, 6)

    @property
    def occupancy(self):
        if self.jobs <= 0:
            return math.inf if self.laborers else 0.0
        return self.laborers / self.jobs

    @property
    def crewed(self):
        return self.state.has(CREW_MARK)

    def throughput(self):
        """The engine's 1 plus the capacity modifier, whose multiplier it reads again on later ticks, off
        whichever country owns the site now."""
        if self.capacity is None:
            return 1.0
        if isinstance(self.capacity, str):
            return 1.0 + self.country.get(self.capacity)
        return 1.0 + self.capacity

    def delivers(self):
        # One point a level at full staff, times the throughput, times the staffing. Nothing here stops the
        # staffing at 100%: a site with more laborers than jobs is taken to deliver in proportion, which is
        # the case the script must never size.
        return max(0.0, self.throughput()) * self.occupancy * self.level


class Country(Scoped):
    def __init__(self, world, purchase=50.0, ai=True):
        super().__init__(world)
        self.purchase = purchase
        self.ai = ai
        self.states = []
        self.capital = State(self)
        world.countries.append(self)

    @property
    def sites(self):
        return [state.site for state in self.states if state.site is not None]

    def site(self, building=True, **kwargs):
        """A site in a state of its own, where something is being built."""
        return Site(State(self, building=building), **kwargs)

    def delivered(self):
        return sum(site.delivers() for site in self.sites)


class World:
    """The sites of some countries, the script files, and the engine's part: hiring and letting go.

    surplus: what the engine does with laborers above a site's jobs. "at_once" lets them go the moment the
    jobs are cut, "weekly" at the next weekly employment update, "late" at the one after that, "never" not
    at all. The first game on the crew (1947) showed "late": a cut site took one more laborer at the next
    update and was back at one of one an update later.
    late_hire: the update after a cut still hires for the jobs the site had before it (seen in that game:
    ten of twelve sites held two laborers on one job a week after their cut).
    inert_cut: the state's modifier does not change the jobs.
    labor: laborers a site can find in a week."""

    def __init__(self, surplus="late", late_hire=True, inert_cut=False, labor=1000):
        self.effects = load(EFFECTS, PLACEMENT)
        # One block of the on_actions file: the rest is lists of names, which are not key = value.
        hook = body_of(code(ON_ACTIONS), "te_construction_market_on_state_owner_change") + "\n}"
        self.on_actions = {key: value for key, _op, value in parse(TOKEN.findall(hook))[0]}
        self.values = load(VALUES)
        self.cut = float(re.search(r"%s\s*=\s*(-[\d.]+)" % EMPLOYEE_MULT,
                                   body_of(code(MODIFIERS), CREW_MODIFIER)).group(1))
        self.surplus, self.late_hire, self.inert_cut, self.labor = surplus, late_hire, inert_cut, labor
        self.day = 0
        self.globals = {}
        self.countries = []
        self.log = []
        self.errors = []

    # ------------------------------------------------------------ the engine
    def shed(self):
        for country in self.countries:
            for site in country.sites:
                if site.laborers > site.jobs:
                    site.laborers = max(0, math.floor(site.jobs + 1e-9))

    def employment(self):
        """The weekly employment update: surplus laborers go, and a site hires up to a tenth of its jobs."""
        for country in self.countries:
            for site in country.sites:
                jobs = site.jobs
                if self.surplus == "weekly" or (self.surplus == "late" and site.known_jobs == jobs):
                    site.laborers = min(site.laborers, max(0, math.floor(jobs + 1e-9)))
                # With late_hire the update hires for the jobs it saw last time, a cut made since included.
                seen = site.known_jobs if self.late_hire else jobs
                room = math.floor(seen + 1e-9) - site.laborers
                may = math.floor(HIRING_RATE * seen + 1e-9)
                site.laborers += max(0, min(room, may, self.labor))
                site.known_jobs = jobs

    def run(self, name, scope):
        Run(self).effect(self.effects[name], scope)
        if self.surplus == "at_once":
            self.shed()

    def pulse(self, country):
        """te_construction_market_on_weekly_pulse, a market game's part: the sizing, then the capital's site."""
        self.run("te_construction_market_country_update_data", ("country", country))
        self.run("te_construction_market_ensure_site", ("country", country))

    def button(self, country):
        self.run("te_construction_market_apply_per_site_modifier", ("country", country))

    def week(self, hiring_first=True, days=7):
        """Seven days with one employment update and one pulse for every country, in either order."""
        self.day += days
        if hiring_first:
            self.employment()
        for country in self.countries:
            self.pulse(country)
        if not hiring_first:
            self.employment()

    def start_construction(self, state):
        state.building = True
        self.run("te_construction_market_state_on_start", ("state", state))

    def end_construction(self, state):
        state.building = False
        self.run("te_construction_market_state_on_end", ("state", state))

    def change_owner(self, state, country):
        """The state goes to another country with everything in it, and on_state_owner_change fires."""
        assert not state.is_capital
        state.country.states.remove(state)
        state.country = country
        country.states.append(state)
        hook = {key: value for key, _op, value in self.on_actions["te_construction_market_on_state_owner_change"]}
        run = Run(self)
        if run.trigger(hook["trigger"], ("state", state)):
            run.effect(hook["effect"], ("state", state))

    def lines(self, name):
        return [line for line in self.log if " %s " % name in line]


def value_of_global(raw):
    try:
        return float(raw)
    except ValueError:
        return True


class Run:
    """One execution of an effect."""

    def __init__(self, world):
        self.world = world

    # ------------------------------------------------------------ values
    def value(self, token, scope):
        kind, target = scope[0], scope[1]
        if isinstance(token, list):
            total = 0.0
            for key, _op, value in token:
                if key == "value":
                    total = self.value(value, scope)
                elif key == "add":
                    total += self.value(value, scope)
                elif key == "subtract":
                    total -= self.value(value, scope)
                elif key == "divide":
                    total /= self.value(value, scope)
                elif key == "if":
                    limit = next(v for k, _o, v in value if k == "limit")
                    if self.trigger(limit, scope):
                        total = self.value([("value", "=", repr(total))] + [i for i in value if i[0] != "limit"],
                                           scope)
                elif key == "every_scope_building":
                    limit = next((v for k, _o, v in value if k == "limit"), [])
                    for site in target.sites:
                        if self.trigger(limit, ("building", site)):
                            total = self.value([("value", "=", repr(total))] + [i for i in value if i[0] != "limit"],
                                               ("building", site))
                else:
                    raise AssertionError("the model does not know the value key %r" % key)
            return round(total, 5)
        if token == PURCHASE:
            return target.purchase
        if token == "level":
            assert kind == "building", "level read outside a building"
            return float(target.level)
        if token == "modifier:country_construction_add":
            assert kind == "country"
            return target.delivered()
        if token.startswith("var:"):
            return target.get(token[4:])
        if token in self.world.values:
            assert kind == "country", "%s read outside a country" % token
            return self.value(self.world.values[token], scope)
        if token == "yes":
            return True
        return float(token)

    # ------------------------------------------------------------ triggers
    def trigger(self, items, scope):
        return all(self.one(key, op, value, scope) for key, op, value in items)

    def one(self, key, op, value, scope):
        kind, target = scope[0], scope[1]
        if key == "NOT":
            return not any(self.one(k, o, v, scope) for k, o, v in value)
        if key == "OR":
            return any(self.one(k, o, v, scope) for k, o, v in value)
        if key == "AND":
            return self.trigger(value, scope)
        if key == "occupancy":
            assert kind == "building", "occupancy read outside a building"
            return compare(target.occupancy, op, float(value))
        if key == "level":
            assert kind == "building", "level read outside a building"
            return compare(target.level, op, float(value))
        if key == "is_building_type":
            assert kind in ("building", "construction")
            return kind == "building" and value == SITE
        if key == "is_ai":
            assert kind == "country"
            return target.ai == (value == "yes")
        if key == "has_variable":
            assert kind in ("country", "state"), "a %s has no variables" % kind
            return target.has(value)
        if key == "has_global_variable":
            return value in self.world.globals
        if key == "has_modifier":
            if kind == "building":
                assert value == CAPACITY
                return target.capacity is not None
            raise AssertionError("has_modifier on a %s: it does not see a modifier added or removed earlier "
                                 "in the same effect, so the crew's state lives in variables" % kind)
        if key == "state":
            assert kind == "building", "state link outside a building"
            return self.trigger(value, ("state", target.state))
        if key == "owner":
            assert kind in ("building", "state"), "owner link in a %s" % kind
            return self.trigger(value, ("country", target.country))
        if key == "capital":
            assert kind == "country"
            return self.trigger(value, ("state", target.capital))
        if key == "exists":
            assert (kind, value) in (("country", "capital"), ("state", "owner")), "exists = %s in a %s" % (value, kind)
            return (target.capital if kind == "country" else target.country) is not None
        if key == "is_capital":
            assert kind == "state"
            return target.is_capital == (value == "yes")
        if key == "has_building":
            assert kind == "state" and value == SITE
            return target.site is not None
        if key == "te_free_market_construction_on":
            return value == "yes"
        if key == "is_under_construction":
            assert kind in ("building", "construction")
            return (kind == "construction") == (value == "yes")
        if key == "any_scope_building":
            if kind == "country":
                return any(self.trigger(value, ("building", site)) for site in target.sites)
            assert kind == "state"
            # A state's buildings: its site, and whatever is being built there.
            things = ([("building", target.site)] if target.site else []) + \
                ([("construction", None)] if target.building else [])
            return any(self.trigger(value, thing) for thing in things)
        if key.startswith("var:"):
            if not target.has(key[4:]):
                if op == "?=":
                    return False
                raise AssertionError("var:%s compared while unset" % key[4:])
            return compare(target.get(key[4:]), op, self.value(value, scope))
        if key in self.world.values or key == PURCHASE:
            return compare(self.value(key, scope), op, self.value(value, scope))
        raise AssertionError("the model does not know the trigger %r" % key)

    # ------------------------------------------------------------ effects
    def effect(self, items, scope):
        kind, target = scope[0], scope[1]
        taken = True  # whether the last if / else_if of this block ran
        for key, _op, value in items:
            if key == "if":
                taken = self.trigger(next(v for k, _o, v in value if k == "limit"), scope)
                if taken:
                    self.effect([i for i in value if i[0] != "limit"], scope)
            elif key == "else_if":
                if not taken:
                    taken = self.trigger(next(v for k, _o, v in value if k == "limit"), scope)
                    if taken:
                        self.effect([i for i in value if i[0] != "limit"], scope)
            elif key == "else":
                if not taken:
                    self.effect(value, scope)
                taken = True
            elif key == "every_scope_building":
                assert kind == "country"
                limit = next((v for k, _o, v in value if k == "limit"), [])
                for site in list(target.sites):
                    if self.trigger(limit, ("building", site)):
                        self.effect([i for i in value if i[0] != "limit"], ("building", site))
            elif key == "state":
                assert kind == "building", "state link outside a building"
                self.effect(value, ("state", target.state))
            elif key == "owner":
                assert kind in ("building", "state"), "owner link in a %s" % kind
                self.effect(value, ("country", target.country))
            elif key == "capital":
                assert kind == "country"
                self.effect(value, ("state", target.capital))
            elif key == "b:%s" % SITE:
                assert kind == "state" and target.site is not None, "b: link to a site that is not there"
                self.effect(value, ("building", target.site))
            elif key == "create_building":
                fields = {k: v for k, _o, v in value}
                assert kind == "state" and fields == {"building": SITE, "level": "1"}
                if target.site is not None:
                    self.world.errors.append("create_building over a standing site adds a level")
                else:
                    Site(target)
            elif key == "remove_building":
                assert kind == "state" and value == SITE
                if target.site is None:
                    self.world.errors.append("remove_building of a site that is not there")
                target.site = None
            elif key == "remove_global_variable":
                self.world.globals.pop(value, None)
            elif key == "set_variable":
                assert kind in ("country", "state"), "a %s has no variables" % kind
                if isinstance(value, str):
                    target.vars[value] = (True, None)
                else:
                    fields = {k: v for k, _o, v in value}
                    amount = self.value(fields["value"], scope) if "value" in fields else True
                    until = self.world.day + int(fields["days"]) if "days" in fields else None
                    target.vars[fields["name"]] = (amount, until)
            elif key == "change_variable":
                fields = {k: v for k, _o, v in value}
                target.vars[fields["name"]] = (target.get(fields["name"]) + float(fields["add"]), None)
            elif key == "remove_variable":
                assert kind in ("country", "state"), "a %s has no variables" % kind
                if not target.has(value):
                    self.world.errors.append("remove_variable of unset %s" % value)
                target.vars.pop(value, None)
            elif key == "set_global_variable":
                fields = {k: v for k, _o, v in value} if isinstance(value, list) else {"name": value}
                # days: only the ten-year hold on construction_site_unstaffed's line, modeled in log_hold_over.
                self.world.globals[fields["name"]] = value_of_global(fields["value"]) if "value" in fields else True
            elif key == "change_global_variable":
                fields = {k: v for k, _o, v in value}
                self.world.globals[fields["name"]] += float(fields["add"])
            elif key == "remove_global_variable":
                assert value in self.world.globals, "remove_global_variable of unset %s" % value
                del self.world.globals[value]
            elif key == "add_modifier":
                fields = {k: v for k, _o, v in value}
                if kind == "state":
                    target.modifiers.append(fields["name"])
                elif kind == "building":
                    assert fields["name"] == CAPACITY
                    if target.capacity is not None:
                        self.world.errors.append("a second copy of the capacity modifier")
                    multiplier = fields["multiplier"]
                    # The engine keeps the expression and reads it again on later ticks.
                    target.capacity = multiplier[len("owner.var:"):] if multiplier.startswith("owner.var:") \
                        else float(multiplier)
                # A country's modifier (the private share) is not part of this model.
            elif key == "remove_modifier":
                if kind == "state":
                    if value not in target.modifiers:
                        self.world.errors.append("remove_modifier of absent %s" % value)
                    else:
                        target.modifiers.remove(value)
                elif kind == "building":
                    assert value == CAPACITY
                    if target.capacity is None:
                        self.world.errors.append("remove_modifier of an absent capacity modifier")
                    target.capacity = None
            elif key == "debug_log":
                self.world.log.append(value.strip('"'))
            elif key == "debug_log_scopes":
                pass
            elif key in self.world.effects and value == "yes":
                self.effect(self.world.effects[key], scope)
            else:
                raise AssertionError("the model does not know the effect %r" % key)


ORDERS = (True, False)  # the weekly hiring before the weekly pulse, and after it
SURPLUS = ("at_once", "weekly", "late", "never")
# How long a site may take from its first laborer to being counted: the cut, the laborer it takes after
# the cut, the update that lets that one go, and the weekly pass that then finds it at one of one.
SETTLE = 5


def worlds(surpluses=SURPLUS, **kwargs):
    """Every way the engine might treat a surplus, with and without the hire after a cut, in both orders."""
    for surplus, late_hire, hiring_first in itertools.product(surpluses, (True, False), ORDERS):
        yield "%s%s" % (surplus, ", a hire after the cut" if late_hire else ""), hiring_first, \
            World(surplus=surplus, late_hire=late_hire, **kwargs)


def shedding_worlds(**kwargs):
    """The worlds in which the engine does let a surplus go, sooner or later: a site then settles."""
    return worlds(surpluses=("at_once", "weekly", "late"), **kwargs)


class NeverMoreThanThePurchase(unittest.TestCase):
    """The requirement that outranks the rest: whatever the engine does, no week delivers a multiple of the
    purchase. A site waiting for its first laborer may add its level's tenth of a point when it hires."""

    def watch(self, world, country, weeks, hiring_first, slack=0.0, press=()):
        slack += HIRING_RATE  # the capital's site, when it takes its own first laborer
        for week in range(weeks):
            world.day += 7
            steps = [world.employment, lambda: world.pulse(country)]
            for step in (steps if hiring_first else steps[::-1]):
                step()
                self.assertLessEqual(country.delivered(), country.purchase + slack + ROUNDING,
                                     "week %d, surplus %s, hiring first %s" % (week, world.surplus, hiring_first))
            if week in press:
                world.day += 1
                world.button(country)
                self.assertLessEqual(country.delivered(), country.purchase + slack + ROUNDING, "after the button")
                world.day -= 1
        self.assertEqual(world.errors, [])

    def test_new_sites_beside_an_established_one(self):
        for surplus, hiring_first, world in worlds():
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                country = Country(world)
                country.site()
                self.watch(world, country, SETTLE, hiring_first)
                for _ in range(5):
                    country.site()
                # Five sites each taking their first laborer of ten: a tenth of a point each, not a share each.
                self.watch(world, country, SETTLE + 1, hiring_first, slack=5 * HIRING_RATE)
                if world.surplus != "never":  # where the engine never lets a surplus go, nothing settles this soon
                    self.assertAlmostEqual(country.delivered(), country.purchase, places=3)

    def test_a_save_from_before_the_crew(self):
        # Every site holds up to ten laborers on its ten jobs and carries the old sizing's modifier.
        for surplus, hiring_first, world in worlds():
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                country = Country(world, purchase=120.0)
                for laborers in (10, 10, 7, 4, 2, 1, 0):
                    site = country.site(laborers=laborers)
                    site.capacity = "te_cm_capacity_mult"
                country.vars["te_cm_capacity_mult"] = (120.0 / 7 - 1, None)  # #1770: the purchase over all levels
                self.watch(world, country, 14, hiring_first, slack=HIRING_RATE, press=(0, 1, 5))

    def test_a_direct_games_staff_on_a_market_site(self):
        # A level-1 site kept through the switch back to the market holds a sector's workforce on ten jobs.
        for surplus, hiring_first, world in worlds():
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                country = Country(world)
                country.site(laborers=4800)
                country.site(laborers=1)
                # From the first pass that sees it. What such a site delivers before that, at the engine's
                # own throughput, is the switch's business (te_direct_construction_revert_all).
                world.pulse(country)
                world.employment()
                self.watch(world, country, 12, hiring_first)

    def test_a_site_that_hires_twice_before_it_is_cut(self):
        # Two laborers on the one job the cut leaves: 200% staffed.
        for surplus, hiring_first, world in worlds():
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                country = Country(world)
                country.site(laborers=2)
                self.watch(world, country, 6, hiring_first)

    def test_sites_of_several_levels(self):
        for surplus, hiring_first, world in worlds():
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                country = Country(world)
                country.site(level=7)
                country.site(level=2, laborers=3)  # three of twenty: more than its first hires
                country.site(level=5, laborers=1)  # one of fifty: fewer
                self.watch(world, country, 12, hiring_first, slack=3 * HIRING_RATE * 7)

    def test_a_cut_that_does_nothing(self):
        # The unverified engine fact: the state's modifier may not change a site's jobs on 1.15.1.
        for surplus, hiring_first, world in worlds(inert_cut=True):
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                country = Country(world)
                for laborers in (0, 0, 3, 10):
                    country.site(laborers=laborers)
                self.watch(world, country, 14, hiring_first, slack=2 * HIRING_RATE)

    def test_a_site_over_its_jobs_is_never_sized(self):
        # Seen at a pass, a site above 105% carries no share: its throughput is -100% until it is back.
        world = World()
        country = Country(world)
        site = country.site()
        for _ in range(SETTLE):
            world.week()
        self.assertTrue(site.crewed)
        site.laborers = 3
        world.pulse(country)
        self.assertFalse(site.crewed)
        self.assertEqual(site.delivers(), 0)
        self.assertEqual(world.errors, [])


class TheCrew(unittest.TestCase):
    """What a site goes through."""

    def test_a_new_site_is_fully_staffed_within_weeks_and_stays_so(self):
        for surplus, hiring_first, world in shedding_worlds():
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                country = Country(world)
                site = country.site()
                for _ in range(SETTLE):
                    world.week(hiring_first)
                self.assertEqual((site.laborers, site.jobs), (1, 1))
                self.assertTrue(site.crewed)
                self.assertAlmostEqual(country.delivered(), country.purchase, places=3)
                self.assertEqual(site.state.modifiers, [CREW_MODIFIER])
                for _ in range(10):
                    world.week(hiring_first)
                    world.button(country)
                self.assertEqual(site.state.modifiers, [CREW_MODIFIER])  # never a second copy
                self.assertEqual((site.laborers, site.jobs), (1, 1))
                self.assertAlmostEqual(country.delivered(), country.purchase, places=3)
                self.assertEqual(world.errors, [])

    def test_the_laborer_that_arrives_after_the_cut_is_waited_out(self):
        # The first game on the crew, 1947: ten of twelve sites held two laborers on one job a week after
        # their cut, were counted, and delivered twice their share. A site is now counted only once a weekly
        # pass after the cut finds it at 105% staffed or less.
        for hiring_first in ORDERS:
            with self.subTest(hiring_first=hiring_first):
                world = World(surplus="late", late_hire=True)
                country = Country(world)
                country.capital = None  # so that nothing else carries the purchase
                site = country.site()
                seen_two = False
                for week in range(SETTLE):
                    world.day += 7
                    steps = [world.employment, lambda: world.pulse(country)]
                    for step in (steps if hiring_first else steps[::-1]):
                        step()
                        seen_two = seen_two or site.laborers == 2
                        if site.laborers != 1 or site.jobs != 1:
                            self.assertFalse(site.crewed, "week %d: counted at %s of %s" % (week, site.laborers, site.jobs))
                        self.assertLessEqual(country.delivered(), country.purchase + ROUNDING)
                self.assertTrue(seen_two)
                self.assertTrue(site.crewed)
                self.assertAlmostEqual(country.delivered(), country.purchase, places=3)

    def test_before_the_cut_a_site_would_take_ten_weeks(self):
        # What the cut is for. With the modifier doing nothing a site hires its one laborer in ten a week.
        world = World(inert_cut=True)
        country = Country(world)
        site = country.site()
        for week in range(1, 11):
            world.week()
            self.assertEqual(site.laborers, week)
        self.assertEqual(site.occupancy, 1.0)

    def test_a_site_that_loses_its_laborer_hires_again(self):
        # A cut site holds one job and may hire a tenth of a laborer a week: nothing. With no laborer the
        # cut goes, it has ten jobs, and it hires one.
        for surplus, hiring_first, world in shedding_worlds():
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                country = Country(world)
                site = country.site()
                for _ in range(SETTLE):
                    world.week(hiring_first)
                self.assertTrue(site.crewed)
                site.laborers = 0
                world.employment()
                self.assertEqual(site.laborers, 0)  # stuck while the cut stands
                for _ in range(SETTLE + 1):
                    world.week(hiring_first)
                self.assertEqual((site.laborers, site.jobs), (1, 1))
                self.assertTrue(site.crewed)
                self.assertEqual(world.errors, [])

    def test_a_site_that_cannot_hire_is_never_marked(self):
        world = World(labor=0)
        country = Country(world)
        site = country.site()
        for _ in range(6):
            world.week()
        self.assertFalse(site.crewed)
        self.assertEqual(site.state.modifiers, [])
        self.assertEqual(country.delivered(), 0)

    def test_an_old_saves_sites_are_cut_and_counted_once_the_surplus_is_gone(self):
        # Owner, 2026-11-13: the engine lets the laborers above a cut site's jobs go. It does, an
        # employment update or two later (the first game on the crew).
        for surplus, hiring_first, world in shedding_worlds():
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                country = Country(world, purchase=80.0)
                sites = [country.site(laborers=laborers) for laborers in (10, 8, 5, 3, 2)]
                world.week(hiring_first)
                # Cut at the first pulse, and not counted while they may hold more laborers than jobs.
                self.assertTrue(all(site.state.modifiers == [CREW_MODIFIER] for site in sites))
                self.assertFalse(any(site.crewed for site in sites))
                # Nothing but the tenth of a point of the capital's new site, if it has hired by now.
                self.assertLessEqual(country.delivered(), HIRING_RATE)
                for _ in range(SETTLE):
                    world.week(hiring_first)
                self.assertTrue(all(site.crewed and (site.laborers, site.jobs) == (1, 1) for site in sites))
                self.assertAlmostEqual(country.delivered(), 80.0, places=3)
                lines = world.lines("construction_site_surplus")
                self.assertEqual(len([line for line in lines if line.startswith("TE_SELF_CHECK")]), 1, lines)
                self.assertTrue(lines[0].startswith("TE_SELF_CHECK OK construction_site_surplus"))
                self.assertEqual(world.errors, [])

    def test_a_mark_the_first_build_left_without_a_cut_is_taken_up_again(self):
        # The build of 2026-11-13 gave up on a surplus after one week: the cut came off and the site was
        # marked 3 with te_cm_site_crew_nocut, which nothing sets any more. Such a site is cut again.
        world = World()
        country = Country(world, purchase=80.0)
        sites = [country.site(laborers=laborers) for laborers in (9, 5)]
        for site in sites:
            site.state.vars[CREW_MARK] = (3.0, None)
            site.state.vars["te_cm_site_crew_nocut"] = (1.0, None)
            site.capacity = "te_cm_capacity_mult"
        country.vars["te_cm_capacity_mult"] = (39.0, None)
        for _ in range(SETTLE):
            world.week()
            self.assertLessEqual(country.delivered(), 80.0 + ROUNDING + HIRING_RATE)
        self.assertTrue(all(site.crewed and (site.laborers, site.jobs) == (1, 1) for site in sites))
        self.assertAlmostEqual(country.delivered(), 80.0, places=3)
        self.assertEqual(world.errors, [])

    def test_if_the_engine_never_lets_the_surplus_go_the_cut_comes_off_in_the_end(self):
        for hiring_first in ORDERS:
            with self.subTest(hiring_first=hiring_first):
                world = World(surplus="never", late_hire=False)
                country = Country(world, purchase=80.0)
                country.capital = None
                sites = [country.site(laborers=laborers) for laborers in (10, 5, 3)]
                for _ in range(12):
                    world.week(hiring_first)
                    self.assertLessEqual(country.delivered(), 80.0 + ROUNDING)
                # Uncut, on their ten jobs, counted, and filling at one laborer a week as before the crew.
                self.assertTrue(all(site.state.modifiers == [] and site.crewed for site in sites))
                lines = [line for line in world.lines("construction_site_surplus") if line.startswith("TE_SELF_CHECK")]
                self.assertEqual(len(lines), 1, lines)
                self.assertTrue(lines[0].startswith("TE_SELF_CHECK BROKEN construction_site_surplus"))
                for _ in range(9):
                    world.week(hiring_first)
                    self.assertLessEqual(country.delivered(), 80.0 + ROUNDING)
                self.assertEqual([site.laborers for site in sites], [10, 10, 10])
                self.assertAlmostEqual(country.delivered(), 80.0, places=3)
                self.assertEqual(world.errors, [])

    def test_the_purchase_buttons_read_nothing_off_a_site(self):
        # A button can size the sites the day after a cut, before the engine has done anything about it.
        world = World(surplus="weekly")
        country = Country(world, purchase=80.0)
        sites = [country.site(laborers=laborers) for laborers in (5, 1)]
        world.week()
        for day in range(1, 7):
            world.day += 1
            world.button(country)
            self.assertFalse(sites[0].crewed, "day %d" % day)
            self.assertEqual(world.lines("construction_site_surplus"), [])
            self.assertEqual(world.lines("construction_site_crew"), [])
        self.assertEqual(world.errors, [])

    def test_a_site_cut_by_a_button_is_not_read_before_an_employment_update(self):
        # The button cuts a site that took its first laborer since the weekly pass. The next weekly pass
        # may come before the engine's employment update has, and would count the site with its second
        # laborer still to arrive.
        world = World(surplus="late", late_hire=True)
        country = Country(world)
        country.capital = None
        site = country.site()
        world.day += 7
        world.pulse(country)       # no laborer yet
        world.employment()         # its first
        world.day += 1
        world.button(country)      # cut, a day after the weekly pass
        self.assertEqual(site.state.modifiers, [CREW_MODIFIER])
        world.day += 6
        world.pulse(country)       # the weekly pass, before that week's employment update
        self.assertFalse(site.crewed)
        world.employment()         # the second laborer arrives
        self.assertEqual(site.laborers, 2)
        self.assertLessEqual(country.delivered(), ROUNDING)
        for _ in range(SETTLE):
            world.week(hiring_first=False)
            self.assertLessEqual(country.delivered(), country.purchase + ROUNDING)
        self.assertTrue(site.crewed)


class TheCapitalsSite(unittest.TestCase):
    """One site always stands in the capital and keeps its laborer (owner, 2026-11-14)."""

    def settled(self, world, hiring_first=True, purchase=50.0):
        country = Country(world, purchase=purchase)
        for _ in range(SETTLE):
            world.week(hiring_first)
        site = country.capital.site
        self.assertIsNotNone(site)
        self.assertTrue(site.crewed)
        self.assertAlmostEqual(country.delivered(), purchase, places=3)
        return country

    def test_a_country_gets_its_capital_site_from_the_weekly_pulse(self):
        for surplus, hiring_first, world in shedding_worlds():
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                self.settled(world, hiring_first)
                self.assertEqual(world.errors, [])

    def test_construction_that_moves_from_state_to_state_never_pauses_a_one_site_country(self):
        # The case this is for. Until 2026-11-14 the capital's site went when construction started elsewhere,
        # and the country built nothing until the new state's site had hired: a week or two at every move.
        # A new site now takes longer still to be counted, and it costs nothing.
        for surplus, hiring_first, world in shedding_worlds():
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                country = self.settled(world, hiring_first)
                capital = country.capital.site
                for move in range(4):
                    state = State(country)
                    world.start_construction(state)
                    self.assertIs(country.capital.site, capital)  # it stays
                    for week in range(SETTLE):
                        world.day += 7
                        steps = [world.employment, lambda: world.pulse(country)]
                        for step in (steps if hiring_first else steps[::-1]):
                            step()
                            self.assertGreaterEqual(country.delivered(), country.purchase - ROUNDING,
                                                    "move %d, week %d" % (move, week))
                            self.assertLessEqual(country.delivered(), country.purchase + HIRING_RATE + ROUNDING)
                    # The new site has its crew and carries the purchase; the capital's stands by.
                    self.assertTrue(state.site.crewed)
                    self.assertTrue(country.capital.has("te_cm_site_standby"))
                    self.assertEqual(capital.delivers(), 0)
                    self.assertEqual((capital.laborers, capital.jobs), (1, 1))  # ready all the same
                    world.end_construction(state)
                    self.assertIsNone(state.site)
                    # The one gap left: the capital's site comes off standby at the next weekly pass.
                    world.day += 7
                    world.pulse(country)
                    self.assertFalse(country.capital.has("te_cm_site_standby"))
                    self.assertAlmostEqual(country.delivered(), country.purchase, places=3)
                self.assertEqual(world.errors, [])

    def test_the_capitals_site_works_while_the_capital_builds(self):
        world = World()
        country = self.settled(world)
        other = State(country)
        world.start_construction(other)
        country.capital.building = True
        for _ in range(SETTLE):
            world.week()
        self.assertFalse(country.capital.has("te_cm_site_standby"))
        self.assertAlmostEqual(country.capital.site.delivers(), country.purchase / 2, places=3)
        self.assertAlmostEqual(country.delivered(), country.purchase, places=3)
        country.capital.building = False
        world.week()
        self.assertTrue(country.capital.has("te_cm_site_standby"))
        self.assertAlmostEqual(other.site.delivers(), country.purchase, places=3)

    def test_it_does_not_stand_by_for_a_site_that_has_no_crew(self):
        # "Other valid sites": a new state's site with no laborer is not one.
        world = World(labor=0)
        country = Country(world)
        capital = Site(country.capital, laborers=1)
        world.week()
        other = State(country)
        world.start_construction(other)
        for _ in range(3):
            world.week()
            self.assertFalse(other.site.crewed)
            self.assertFalse(country.capital.has("te_cm_site_standby"))
            self.assertAlmostEqual(capital.delivers(), country.purchase, places=3)

    def test_a_capital_that_moves_leaves_no_standby_behind(self):
        world = World()
        country = self.settled(world)
        other = State(country)
        world.start_construction(other)
        for _ in range(SETTLE):
            world.week()
        old = country.capital
        self.assertTrue(old.has("te_cm_site_standby"))
        country.capital = State(country)
        for _ in range(SETTLE + 1):
            world.week()
        # The old capital's site is a site like any other; the new capital has its own, standing by.
        self.assertFalse(old.has("te_cm_site_standby"))
        self.assertTrue(country.capital.site.crewed)
        self.assertTrue(country.capital.has("te_cm_site_standby"))
        self.assertAlmostEqual(country.delivered(), country.purchase, places=3)
        self.assertEqual(world.errors, [])

    def test_a_downsized_capital_site_comes_back(self):
        world = World()
        country = self.settled(world)
        country.capital.site = None  # the player, or the AI, downsized it: the crew's mark stays on the state
        world.week()
        self.assertIsNotNone(country.capital.site)
        self.assertFalse(country.capital.site.crewed)  # placed without the old one's crew
        for _ in range(SETTLE):
            world.week()
        self.assertTrue(country.capital.site.crewed)
        self.assertAlmostEqual(country.delivered(), country.purchase, places=3)
        self.assertEqual(world.errors, [])


class AStateChangesHands(unittest.TestCase):
    """on_state_owner_change: a site that arrives with a state is out of its new owner's count at once."""

    def pair(self, world, hiring_first=True):
        giver, taker = Country(world, purchase=60.0), Country(world, purchase=40.0)
        states = [State(giver), State(giver), State(taker)]
        for state in states:
            world.start_construction(state)
        for _ in range(SETTLE + 1):
            world.week(hiring_first)
        for country in (giver, taker):
            self.assertAlmostEqual(country.delivered(), country.purchase, places=3)
        return giver, taker, states

    def test_the_new_owner_never_gets_more_than_it_bought(self):
        for surplus, hiring_first, world in shedding_worlds():
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                giver, taker, states = self.pair(world, hiring_first)
                # Both arrive crewed, fully staffed, and carrying a throughput that now reads the taker's
                # variable: left alone they would triple what the taker gets.
                for state in states[:2]:
                    world.change_owner(state, taker)
                    self.assertLessEqual(taker.delivered(), taker.purchase + ROUNDING)
                self.assertFalse(any(state.site.crewed for state in states[:2]))
                self.assertEqual([state.site.delivers() for state in states[:2]], [0, 0])
                for week in range(3):
                    world.day += 7
                    steps = [world.employment, lambda: world.pulse(taker), lambda: world.pulse(giver)]
                    for step in (steps if hiring_first else steps[1:] + steps[:1]):
                        step()
                        self.assertLessEqual(taker.delivered(), taker.purchase + ROUNDING)
                # From the taker's next weekly pass they are three sites sharing its purchase.
                self.assertTrue(all(state.site.crewed for state in states))
                self.assertAlmostEqual(states[0].site.delivers(), taker.purchase / 3, places=3)
                self.assertAlmostEqual(taker.delivered(), taker.purchase, places=3)
                # The giver has its capital's site, which comes off standby at its own next pass.
                self.assertAlmostEqual(giver.delivered(), giver.purchase, places=3)
                self.assertEqual(world.errors, [])

    def test_an_idle_site_does_not_come_along(self):
        # Nothing is being built in the state and it is not its new owner's capital: no site is needed there.
        world = World()
        giver, taker, states = self.pair(world)
        states[0].building = False
        world.change_owner(states[0], taker)
        self.assertIsNone(states[0].site)
        self.assertFalse(states[0].has(CREW_MARK))
        self.assertEqual(states[0].modifiers, [])
        self.assertEqual(world.errors, [])

    def test_a_state_that_arrives_without_its_variables_is_cut_again(self):
        # Whether a state keeps its modifiers and variables through a transfer is not known. If it loses
        # both, the site arrives with one laborer on ten jobs: counted at the next pass, and cut the pass after.
        world = World()
        giver, taker, states = self.pair(world)
        states[0].vars.clear()
        states[0].modifiers.clear()
        world.change_owner(states[0], taker)
        self.assertLessEqual(taker.delivered(), taker.purchase + ROUNDING)
        for _ in range(SETTLE + 1):
            world.week()
            self.assertLessEqual(taker.delivered(), taker.purchase + ROUNDING)
        self.assertEqual((states[0].site.laborers, states[0].site.jobs), (1, 1))
        self.assertAlmostEqual(taker.delivered(), taker.purchase, places=3)


class TheSelfChecks(unittest.TestCase):
    def test_the_crew_check_says_whether_the_cut_took(self):
        for inert, verdict in ((False, "OK"), (True, "BROKEN")):
            for hiring_first in ORDERS:
                with self.subTest(inert=inert, hiring_first=hiring_first):
                    world = World(inert_cut=inert)
                    country = Country(world)
                    country.site()
                    country.site()
                    for _ in range(8):
                        world.week(hiring_first)
                    lines = world.lines("construction_site_crew")
                    self.assertEqual(len(lines), 1, lines)  # once a game
                    self.assertTrue(lines[0].startswith("TE_SELF_CHECK %s construction_site_crew" % verdict))

    def test_the_crew_check_does_not_read_a_site_of_several_levels(self):
        # A level-5 site cut at one laborer of fifty sits at one of five: a fifth staffed with the cut working.
        world = World()
        country = Country(world)
        country.capital = None  # no capital, so no capital site for the check to read instead
        country.site(level=5, laborers=1)
        for _ in range(4):
            world.week()
        self.assertEqual(world.lines("construction_site_crew"), [])

    def test_the_surplus_check_is_silent_when_the_cut_does_nothing(self):
        # With the cut not taking, a site that held five laborers reads six of ten a week later: that says
        # nothing about what the engine does with a surplus, and the crew check is the one that reports it.
        world = World(inert_cut=True)
        country = Country(world)
        country.site(laborers=5)
        for _ in range(4):
            world.week()
        self.assertEqual(world.lines("construction_site_surplus"), [])

    def test_the_delivery_check_reads_a_full_week(self):
        for hiring_first in ORDERS:
            with self.subTest(hiring_first=hiring_first):
                world = World()
                country = Country(world, purchase=100.0)
                country.site()
                country.site()
                for _ in range(12):
                    world.week(hiring_first)
                lines = world.lines("construction_site_delivery")
                self.assertEqual(len(lines), 1, lines)
                self.assertTrue(lines[0].startswith("TE_SELF_CHECK OK construction_site_delivery"))

    def test_the_delivery_check_is_once_a_game_and_for_ai_countries(self):
        world = World()
        player = Country(world, purchase=100.0, ai=False)
        player.site()
        for _ in range(10):
            world.week()
        self.assertEqual(world.lines("construction_site_delivery"), [])
        for _ in range(2):
            Country(world, purchase=100.0).site()
        for _ in range(14):
            world.week()
        self.assertEqual(len(world.lines("construction_site_delivery")), 1)

    def test_a_week_in_which_a_crewed_site_went_or_lost_its_laborer_decides_nothing(self):
        for what in ("removed", "emptied"):
            with self.subTest(what=what):
                world = World()
                country = Country(world, purchase=100.0)
                sites = [country.site(), country.site()]
                for _ in range(12):  # until the sites are counted and the country has stored its purchase
                    world.week()
                    if country.has("te_cm_chk_target"):
                        break
                self.assertEqual(world.lines("construction_site_delivery"), [])
                self.assertTrue(country.has("te_cm_chk_target"))
                self.assertTrue(all(site.crewed for site in sites))
                if what == "removed":
                    # te_construction_market_state_on_end_market: the building goes, then the crew.
                    country.sites.remove(sites[1])
                    world.run("te_construction_market_clear_crew", ("state", sites[1].state))
                else:
                    sites[1].laborers = 0
                world.day += 7
                world.pulse(country)
                # Half the purchase was delivered that week, and it is not called BROKEN.
                self.assertEqual(world.lines("construction_site_delivery"), [])
                for _ in range(10):
                    world.week()
                lines = world.lines("construction_site_delivery")
                self.assertEqual(len(lines), 1)
                self.assertTrue(lines[0].startswith("TE_SELF_CHECK OK"))

    def test_the_delivery_check_says_broken_when_the_sites_are_sized_wrong(self):
        world = World()
        country = Country(world, purchase=100.0)
        country.site()
        for _ in range(12):
            world.week()
            if country.has("te_cm_chk_target"):
                break
        self.assertTrue(country.has("te_cm_chk_target"))
        # The yardstick is the stored purchase: a sizing that gave the sites half of it is BROKEN.
        country.vars["te_cm_capacity_mult"] = (49.0, None)
        world.week()
        lines = world.lines("construction_site_delivery")
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("TE_SELF_CHECK BROKEN construction_site_delivery"))

    def test_a_game_whose_sites_never_get_a_crew_gets_a_verdict(self):
        # With no crewed site anywhere the delivery check never arms, so that failure would give no line.
        world = World(labor=0)
        country = Country(world, purchase=100.0)
        country.site()
        for week in range(1, 11):
            world.week()
            self.assertEqual(len(world.lines("construction_site_unstaffed")), 1 if week >= 8 else 0, week)
        self.assertEqual(world.lines("construction_site_delivery"), [])

    def test_a_stall_is_still_seen_after_the_delivery_check_has_read(self):
        # #1787: the check used to stop at the delivery verdict, so it never spoke after a game's first years.
        world = World()
        fine = Country(world, purchase=100.0)
        fine.site()
        for _ in range(12):
            world.week()
        self.assertEqual(len(world.lines("construction_site_delivery")), 1)
        self.assertEqual(world.lines("construction_site_unstaffed"), [])
        world.labor = 0
        first, second = Country(world, purchase=100.0), Country(world, purchase=100.0)
        first.site()
        second.site()
        small = Country(world, purchase=39.0)
        small.site()
        for _ in range(30):
            world.week()
        # One line while the ten-year hold lasts, though both stay stalled; the second is counted for the next line.
        self.assertEqual(len(world.lines("construction_site_unstaffed")), 1)
        self.assertEqual(world.globals["te_cm_site_stalls"], 1)
        del world.globals["te_cm_site_stall_logged"]  # ten years on
        third = Country(world, purchase=100.0)
        third.site()
        for _ in range(8):
            world.week()
        self.assertEqual(len(world.lines("construction_site_unstaffed")), 2)
        self.assertNotIn("te_cm_site_stalls", world.globals)
        self.assertEqual(world.errors, [])

    def test_the_count_starts_over_once_a_site_has_a_crew(self):
        world = World(labor=0)
        country = Country(world, purchase=100.0)
        country.site()
        for _ in range(2):
            world.week()
        self.assertEqual(country.get("te_cm_chk_skips"), 2)
        world.labor = 1000
        for _ in range(20):
            world.week()
        self.assertFalse(country.has("te_cm_chk_skips"))
        self.assertEqual(world.lines("construction_site_unstaffed"), [])

    def test_no_such_verdict_in_a_game_that_works(self):
        for surplus, hiring_first, world in shedding_worlds():
            with self.subTest(surplus=surplus, hiring_first=hiring_first):
                for _ in range(3):
                    Country(world, purchase=100.0).site()
                for _ in range(14):
                    world.week(hiring_first)
                self.assertEqual(world.lines("construction_site_unstaffed"), [])
                self.assertEqual(world.errors, [])


class TheNumbers(unittest.TestCase):
    def test_the_cut_leaves_exactly_the_first_weeks_hires(self):
        market = body_of(code(PMS), "pm_te_construction_market_base")
        jobs = float(re.search(r"level_scaled\s*=\s*\{\s*building_employment_laborers_add\s*=\s*([\d.]+)\s*\}",
                               market).group(1))
        cut = float(re.search(r"%s\s*=\s*(-[\d.]+)" % EMPLOYEE_MULT,
                              body_of(code(MODIFIERS), CREW_MODIFIER)).group(1))
        # A building hires a tenth of its jobs a week; the cut must leave exactly that many jobs, or the site
        # is under-staffed (too few cut) or holds more laborers than jobs (too many).
        self.assertAlmostEqual(jobs * (1 + cut), jobs * HIRING_RATE, places=6)
        self.assertGreaterEqual(jobs * HIRING_RATE, 1)  # at least one whole laborer to hire
        self.assertEqual(jobs, 10)  # the model above places a site with ten jobs a level
        # The engine ignores a modifier name nothing registers.
        self.assertRegex(code(MODIFIER_TYPES), r"(?m)^%s\s*=\s*\{" % EMPLOYEE_MULT)

    def test_the_job_attractiveness_stays_on_the_market_method(self):
        pms = code(PMS)
        market = body_of(pms, "pm_te_construction_market_base")
        self.assertRegex(market, r"unscaled\s*=\s*\{\s*building_job_attractiveness_mult\s*=\s*5\s*\}")
        # Not the direct methods: there the site is a sector with a real workforce.
        self.assertEqual(pms.count("building_job_attractiveness_mult"), 1)

    def test_the_values_read_no_staffing(self):
        # Owner, 2026-11-13: no scaling with employment. The values count the sites the crew pass has marked.
        text = code(VALUES)
        self.assertNotIn("occupancy", text)
        self.assertNotIn("has_employee_slots_filled", text)
        self.assertIn("has_variable = %s" % CREW_MARK, text)

    def test_crewed_sites_of_any_level_deliver_the_purchase(self):
        for levels, purchase in itertools.product(((1,), (1, 1), (7,), (7, 1), (1,) * 5), (0.5, 50.0, 5000.0)):
            with self.subTest(levels=levels, purchase=purchase):
                world = World()
                country = Country(world, purchase=purchase)
                for level in levels:
                    country.site(level=level)
                for _ in range(SETTLE + 1):
                    world.week()
                self.assertAlmostEqual(country.delivered(), purchase, places=2)

    def test_no_site_and_no_purchase(self):
        world = World()
        country = Country(world)
        world.week()
        self.assertEqual(country.get("te_cm_capacity_mult"), 0)
        nothing = Country(world, purchase=0.0)
        nothing.site()
        for _ in range(SETTLE):
            world.week()
        # No purchase: throughput -100%, so the site delivers, and buys, nothing.
        self.assertEqual(nothing.delivered(), 0)


class TheScriptAsText(unittest.TestCase):
    """What the model above does not run: the walk's shape, and where the crew is cleared."""

    def setUp(self):
        self.text = code(EFFECTS)
        self.body = body_of(self.text, "te_construction_market_apply_per_site_modifier")

    def test_every_site_reads_one_country_value(self):
        # One value, written once before the walk that adds the modifier: a per-site value in a shared
        # country variable let every site re-read the last site's between pulses.
        self.assertEqual(len(re.findall(r"name\s*=\s*te_cm_capacity_mult", self.body)), 1)
        self.assertLess(self.body.index("te_construction_market_site_crew = yes"),
                        self.body.index("te_cm_capacity_mult"))
        self.assertLess(self.body.index("te_cm_capacity_mult"), self.body.rindex("every_scope_building"))
        self.assertRegex(self.body, r"value\s*=\s*%s\b" % THROUGHPUT)
        self.assertRegex(self.body, r"multiplier\s*=\s*owner\.var:te_cm_capacity_mult")
        # The engine re-evaluates the multiplier expression on later ticks.
        self.assertNotIn("remove_variable = te_cm_capacity_mult", self.body)

    def test_the_crews_state_is_never_asked_of_has_modifier(self):
        # has_modifier does not see a modifier added or removed earlier in the same effect.
        for name in ("te_construction_market_site_crew", "te_construction_market_clear_crew",
                     "te_construction_market_site_crew", "te_construction_market_remove_crew_cut"):
            self.assertNotIn("has_modifier", body_of(self.text, name), name)
        self.assertNotIn("has_modifier = %s" % CREW_MODIFIER, code(DIRECT))
        self.assertNotIn("has_modifier = %s" % CREW_MODIFIER, code(PLACEMENT))
        # The modifier and its variable go on and come off in one place each.
        self.assertEqual(self.text.count("name = %s" % CREW_MODIFIER), 1)
        self.assertEqual(self.text.count("remove_modifier = %s" % CREW_MODIFIER), 1)

    def test_no_building_is_removed_or_made_by_the_crew_pass(self):
        # The other mod resets an over-staffed site by removing and re-creating it inside the walk over the
        # country's buildings. This one only moves a state's modifier and variables.
        for name in ("te_construction_market_site_crew", "te_construction_market_clear_crew",
                     "te_construction_market_apply_per_site_modifier"):
            body = body_of(self.text, name)
            self.assertNotIn("remove_building", body, name)
            self.assertNotIn("create_building", body, name)

    def test_the_crew_goes_wherever_a_site_goes(self):
        # The modifier sits on the state and cuts the whole building group, so a state must not keep it
        # after its site: the next site there would start with one job, and in a direct game the site is a
        # sector in the same group, which the cut would run at full output on a tenth of its workers.
        placement = code(PLACEMENT)
        for match in re.finditer(r"remove_building = %s\b" % SITE, placement):
            self.assertRegex(placement[match.end():match.end() + 60], r"^\s*te_construction_market_clear_crew = yes")
        self.assertRegex(flat(body_of(placement, "te_construction_market_place_site")),
                         r"^te_construction_market_place_site = \{ te_construction_market_clear_crew = yes ")
        # The recalc after a border change: a site it makes, or makes again at level 1, starts without a crew,
        # and every site it places in a capital goes through te_construction_market_place_site.
        recalc = flat(body_of(self.text, "te_construction_market_country_update_sites"))
        self.assertIn("if = { limit = { NOT = { has_building = %s } } te_construction_market_clear_crew = yes } "
                      "else_if = { limit = { NOT = { b:%s.level = 1 } } te_construction_market_clear_crew = yes } "
                      "te_construction_market_set_specified_level = {" % (SITE, SITE), recalc)
        self.assertNotIn("create_building", recalc)
        direct = code(DIRECT)
        self.assertRegex(flat(body_of(direct, "te_direct_construction_convert_state")),
                         r"^te_direct_construction_convert_state = \{ te_construction_market_clear_crew = yes ")
        # Every state of every country on the switch to direct construction, not only the converted ones.
        self.assertIn("every_scope_state = { te_construction_market_clear_crew = yes } every_scope_state = { "
                      "limit = { any_scope_building = {",
                      flat(body_of(direct, "te_direct_construction_convert_all")))
        # And the switch's self-check counts a state that kept it, by the variable.
        self.assertIn("limit = { te_free_market_construction_off = yes has_variable = te_cm_site_crew_cut } "
                      "change_global_variable = { name = te_dc_check_stale add = 1 }",
                      flat(body_of(direct, "te_direct_construction_switch_self_check")))

    def test_a_site_kept_through_the_switch_back_to_the_market_is_made_new(self):
        # Whatever its level: a kept site holds its direct tier's workforce on the market method's ten jobs,
        # at the engine's own throughput, until the first weekly pass sees it (480 points from 4,800 laborers).
        revert = flat(body_of(code(DIRECT), "te_direct_construction_revert_all"))
        self.assertIn("every_scope_state = { limit = { has_building = %s } remove_building = %s "
                      "te_construction_market_place_site = yes }" % (SITE, SITE), revert)
        self.assertNotIn("b:%s.level > 1" % SITE, revert)

    def test_the_owner_change_hook_is_a_market_games(self):
        # In a direct game the site is the sector and goes with its state like any building.
        hook = flat(body_of(code(ON_ACTIONS), "te_construction_market_on_state_owner_change"))
        self.assertIn("trigger = { te_free_market_construction_on = yes has_building = %s exists = owner }" % SITE,
                      hook)
        self.assertIn("on_state_owner_change = { on_actions = { te_construction_market_on_state_owner_change } }",
                      flat(code(ON_ACTIONS)))

    def test_the_delivery_check_reads_before_the_sizing_and_arms_after_it(self):
        pulse = flat(body_of(self.text, "te_construction_market_country_update_data"))
        self.assertRegex(pulse, r"te_cm_site_delivery_selfcheck = yes .*"
                                r"set_variable = te_cm_weekly_pass "
                                r"te_construction_market_apply_per_site_modifier = yes "
                                r"remove_variable = te_cm_weekly_pass .*"
                                r"te_cm_site_delivery_selfcheck_arm = yes")
        # A marker of its own: a game that had the first version's verdict gets this check too.
        self.assertNotIn("te_cm_site_delivery_check_done", self.text)


if __name__ == "__main__":
    unittest.main()
