"""Cultural Friction (docs/systems/mod_systems/cultural_friction.md; the design,
docs/superpowers/specs/2026-12-07-pa-extremism-draws-design.md): the script against its Python twin,
scripts/analysis/cultural_friction_model.py.

An interpreter here runs te_fric_effects.txt and te_fric_values.txt as the engine would (value blocks in order, min and
max where they stand, variables and locals, if / else_if / else, scopes), in floats and in the engine's fixed point
(values are i64 x 1e-5, each operation cut toward zero). The culture and religion triggers it answers from the vanilla
snapshot's traits, as the engine does from the files, without the twin's distance(). Then:
- the distance table of § 4.1, from the snapshot, is the design's;
- the walk's sums, a state's flow and its guards, the country's yearly step and the four modifiers are the twin's;
- the constants, the modifiers' lines, the hooks (the walk, the on_actions, Cultural Plurality, the nativist event)
  are where the design puts them.
"""
from __future__ import annotations

import math
import random
import re
import sys
import unittest
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))
import cultural_friction_model as m  # noqa: E402

EFFECTS = ROOT / "common/scripted_effects/te_fric_effects.txt"
VALUES = ROOT / "common/script_values/te_fric_values.txt"
TRIGGERS = ROOT / "common/scripted_triggers/te_fric_triggers.txt"
MODIFIERS = ROOT / "common/static_modifiers/te_fric_modifiers.txt"
MODIFIER_TYPES = ROOT / "common/modifier_type_definitions/te_fric_modifier_types.txt"
ON_ACTIONS = ROOT / "common/on_actions/te_fric_on_actions.txt"
EVENTS = ROOT / "events/te_fric_events.txt"
DEMOG_EFFECTS = ROOT / "common/scripted_effects/te_demog_effects.txt"
PRINCIPLES = ROOT / "common/power_bloc_principles/extra_power_bloc_principles.txt"
SOCIAL_EVENTS = ROOT / "events/social_tensions_events.txt"
RULES = ROOT / "common/game_rules/extra_game_rules.txt"
FIXED_MAX = (2 ** 63 - 1) / 1e5


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def _no_comments(text: str) -> str:
    # no '#' sits inside a quoted string in these files (a debug_log line)
    return re.sub(r"#[^\n]*", "", text)


_TOKEN = re.compile(r'"[^"]*"|[{}]|[<>!?]=|[<>=]|[^\s{}=<>!?"]+')


def parse(text: str):
    """Paradox script as an ordered tree: [(key, op, value)], value a str or such a list; a bare item (an on_action's
    list) is (item, "", "")."""
    tokens = _TOKEN.findall(_no_comments(text))
    pos = 0

    def block():
        nonlocal pos
        items = []
        while pos < len(tokens) and tokens[pos] != "}":
            if pos + 1 >= len(tokens) or tokens[pos + 1] not in ("=", "<", ">", "<=", ">=", "?=", "!="):
                items.append((tokens[pos], "", ""))
                pos += 1
                continue
            key, op = tokens[pos], tokens[pos + 1]
            pos += 2
            if tokens[pos] == "{":
                pos += 1
                value = block()
                pos += 1
            else:
                value = tokens[pos]
                pos += 1
            items.append((key, op, value))
        return items

    return block()


def top(path: Path) -> dict:
    """name -> its body (a list) or its literal (a str), of every top-level entry in the file."""
    return {k: v for k, _o, v in parse(_text(path))}


def find(items, key):
    return next(v for k, _o, v in items if k == key)


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", _no_comments(text))


def block_text(path: Path, name: str) -> str:
    text = _no_comments(_text(path))
    mt = re.search(rf"^{re.escape(name)} = \{{", text, re.M)
    assert mt, name
    depth, i = 1, mt.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[mt.end():i - 1]


CULTURES, RELIGIONS = m.load_vanilla()


# ---------------------------------------------------------------------------
# The world the interpreter runs in
# ---------------------------------------------------------------------------

@dataclass(eq=False)
class Country:
    primaries: list
    state_religion: str = "protestant"
    techs: set = field(default_factory=set)
    plurality: float = 0.0
    sol: float = 10.0
    radical: float = 0.0
    loyal: float = 0.0
    is_player: bool = True
    great_power: bool = False
    states: list = field(default_factory=list)
    vars: dict = field(default_factory=dict)

    def modifier(self, name):
        assert name == "country_friction_heritage_weight_add", name
        return self.plurality


@dataclass(eq=False)
class State:
    owner: Country | None
    pops: list = field(default_factory=list)
    incorporated: bool = True
    vars: dict = field(default_factory=dict)
    modifiers: dict = field(default_factory=dict)   # name -> multiplier
    cm_base: float = 0.0                           # the state's cultural-majority multiplier from other sources

    def population(self):
        return sum(p.size for p in self.pops)


@dataclass(eq=False)
class Pop:
    culture: m.Culture
    religion: str
    size: float
    acceptance: float = 40.0


@dataclass(eq=False)
class CultureScope:
    culture: m.Culture


@dataclass(eq=False)
class ReligionScope:
    name: str


MODIFIER_LINES = {name: {k: float(v) for k, _o, v in body if k != "icon"} for name, body in top(MODIFIERS).items()}


class Engine:
    """Enough of the engine to run te_fric_*: see the module's docstring. A read of a variable or local never set
    fails, as does a removal of one, an add_modifier on a modifier the scope already has (a same-name add stacks), and
    with truncate a value past FIXED_MAX."""

    def __init__(self, truncate=False, rule_off=False, month=1836 * 12, step_months=12):
        self.truncate, self.rule_off, self.month, self.step_months = truncate, rule_off, month, step_months
        self.effects = top(EFFECTS)
        self.values = top(VALUES)
        self.triggers = top(TRIGGERS)
        self.globals, self.logs, self.events = {}, [], []
        self.locals, self.saved = {}, {}

    # -- running ------------------------------------------------------------
    def run(self, name, this):
        """A scripted effect from an on_action or a caller's block: its own locals and saved scopes."""
        self.locals, self.saved = {}, {}
        self.effect([(name, "=", "yes")], this)

    def run_walk(self, state):
        """te_demog_walks' three calls in one walk: init, each pop, store (one set of locals, as in the walk)."""
        self.locals, self.saved = {}, {}
        self.effect([("te_fric_walk_init", "=", "yes")], state)
        for pop in state.pops:
            self.effect([("te_fric_walk_pop", "=", "yes")], pop)
        self.effect([("te_fric_walk_store", "=", "yes")], state)

    def _q(self, x):
        if not self.truncate:
            return x
        assert abs(x) <= FIXED_MAX, f"fixed-point overflow: {x:.4g}"
        return math.trunc(x * 1e5 + (1e-7 if x >= 0 else -1e-7)) / 1e5

    def effect(self, items, this):
        chain = None
        for key, op, arg in items:
            if key in ("if", "else_if", "else"):
                go, chain = self._branch(key, arg, chain, this)
                if go:
                    self.effect([i for i in arg if i[0] != "limit"], this)
                continue
            chain = None
            if key == "set_local_variable":
                self.locals[find(arg, "name")] = self._q(self.value(find(arg, "value"), this))
            elif key == "change_local_variable":
                name = find(arg, "name")
                assert name in self.locals, f"change of unset local {name}"
                for k, _o, v in arg:
                    if k in ("add", "subtract"):
                        self.locals[name] = self._q(self.locals[name] + (1 if k == "add" else -1) * self.value(v, this))
            elif key == "set_variable":
                this.vars[find(arg, "name")] = self._q(self.value(find(arg, "value"), this))
            elif key == "change_variable":
                name = find(arg, "name")
                assert name in this.vars, f"change of unset variable {name}"
                for k, _o, v in arg:
                    if k in ("add", "subtract"):
                        this.vars[name] = self._q(this.vars[name] + (1 if k == "add" else -1) * self.value(v, this))
            elif key == "remove_variable":
                assert arg in this.vars, f"removal of unset variable {arg}"
                del this.vars[arg]
            elif key == "set_global_variable":
                self.globals[find(arg, "name")] = find(arg, "value")
            elif key == "every_scope_state":
                limit = next((v for k, _o, v in arg if k == "limit"), [])
                for st in list(this.states):
                    if self.holds(limit, st):
                        self.effect([i for i in arg if i[0] != "limit"], st)
            elif key == "owner":
                self.effect(arg, this.owner)
            elif key == "save_scope_as":
                self.saved[arg] = this
            elif key == "debug_log":
                self.logs.append((this, arg.strip('"')))
            elif key == "add_modifier":
                name = find(arg, "name")
                assert name not in this.modifiers, f"{name} added twice (a same-name add stacks)"
                this.modifiers[name] = self._q(self.value(find(arg, "multiplier"), this))
            elif key == "remove_modifier":
                del this.modifiers[arg]
            elif key == "trigger_event":
                self.events.append((this, find(arg, "id"), int(find(arg, "days"))))
            elif key in self.effects and arg == "yes":
                self.effect(self.effects[key], this)
            else:
                raise AssertionError(f"effect {key}")

    def _branch(self, key, block, chain, this):
        if key == "if":
            taken = self.holds(find(block, "limit"), this)
            return taken, taken
        assert chain is not None, f"{key} without an if"
        if chain:
            return False, True
        if key == "else":
            return True, None
        taken = self.holds(find(block, "limit"), this)
        return taken, taken

    # -- triggers -----------------------------------------------------------
    def holds(self, items, this):
        return all(self._test(k, o, a, this) for k, o, a in items)

    def _test(self, key, op, arg, this):
        yes = arg == "yes"
        if key == "NOT":
            assert len(arg) == 1, "NOT with several triggers"
            return not self.holds(arg, this)
        if key == "OR":
            return any(self._test(*i, this) for i in arg)
        if key == "AND":
            return self.holds(arg, this)
        if key in self.triggers and arg in ("yes", "no"):
            return self.holds(self.triggers[key], this) == yes
        if key == "has_game_rule":
            return arg == "te_cultural_friction_disabled" and self.rule_off
        if key == "is_incorporated":
            return this.incorporated == yes
        if key == "exists":
            assert arg == "owner", arg
            return this.owner is not None
        if key == "has_variable":
            return arg in this.vars
        if key == "has_local_variable":
            return arg in self.locals
        if key == "has_global_variable":
            return arg in self.globals
        if key == "has_modifier":
            return arg in this.modifiers
        if key == "has_technology_researched":
            return arg in this.techs
        if key == "is_player":
            return this.is_player == yes
        if key == "country_rank":
            assert (op, arg) == (">=", "rank_value:great_power"), (op, arg)
            return this.great_power
        if key == "has_state_religion":
            return (this.religion == self.saved["te_fric_owner"].state_religion) == yes
        if key == "culture":
            return self.holds(arg, CultureScope(this.culture))
        if key == "religion":
            return self.holds(arg, ReligionScope(this.religion))
        if key == "owner":
            return self.holds(arg, this.owner)
        if isinstance(this, CultureScope) and arg.startswith("scope:"):
            return self._culture_test(key, this.culture, self.saved[arg[6:]])
        if isinstance(this, ReligionScope) and arg.startswith("scope:"):
            assert key == "shares_heritage_trait_with_state_religion", key
            mine = RELIGIONS.get(this.name)
            return mine is not None and mine == RELIGIONS.get(self.saved[arg[6:]].state_religion)
        a, b = self.value(key, this), self.value(arg, this)
        return {">": a > b, ">=": a >= b, "<": a < b, "<=": a <= b, "=": a == b}[op]

    @staticmethod
    def _culture_test(key, c, country):
        ps = country.primaries
        if key == "is_primary_culture_of":
            return any(c.name == p.name for p in ps)
        if key == "shares_heritage_trait_with_any_primary_culture":
            return any(c.heritage == p.heritage for p in ps)
        if key == "shares_heritage_trait_group_with_any_primary_culture":
            return c.heritage_group is not None and any(c.heritage_group == p.heritage_group for p in ps)
        if key == "shares_language_trait_with_any_primary_culture":
            return any(c.language == p.language for p in ps)
        if key == "shares_language_trait_group_with_any_primary_culture":
            return c.language_group is not None and any(c.language_group == p.language_group for p in ps)
        if key == "shares_tradition_trait_with_any_primary_culture":
            return any(c.traditions & p.traditions for p in ps)
        raise AssertionError(f"culture trigger {key}")

    # -- values -------------------------------------------------------------
    def value(self, v, this):
        return self.number(v, this) if isinstance(v, str) else self._ops(v, this, 0.0)

    def number(self, tok, this):
        if re.fullmatch(r"-?\d+(\.\d+)?", tok):
            return float(tok)
        if tok.startswith("local_var:"):
            assert tok[10:] in self.locals, f"read of unset local {tok}"
            return self.locals[tok[10:]]
        if tok.startswith("var:"):
            assert tok[4:] in this.vars, f"read of unset variable {tok}"
            return this.vars[tok[4:]]
        if tok.startswith("owner.var:"):
            assert tok[10:] in this.owner.vars, f"read of unset variable {tok}"
            return this.owner.vars[tok[10:]]
        if tok.startswith("modifier:"):
            return self._modifier(this, tok[9:])
        reads = {"total_size": lambda: this.size, "pop_acceptance": lambda: this.acceptance,
                 "state_population": lambda: this.population(), "average_sol_for_primary_cultures": lambda: this.sol,
                 "radical_fraction": lambda: this.radical, "loyalist_fraction": lambda: this.loyal,
                 "te_history_month_index": lambda: self.month, "te_demog_step_months": lambda: self.step_months}
        if tok in reads:
            return float(reads[tok]())
        if tok in self.values:
            return self.value(self.values[tok], this)
        raise AssertionError(f"unmodeled reading {tok}")

    def _modifier(self, this, name):
        if isinstance(this, Country):
            return this.modifier(name)
        assert name == "state_pop_support_movement_cultural_majority_mult", name
        return this.cm_base + sum(MODIFIER_LINES[k].get(name, 0.0) * x for k, x in this.modifiers.items())

    def _ops(self, items, this, acc):
        chain = None
        for key, _o, arg in items:
            if key in ("if", "else_if", "else"):
                go, chain = self._branch(key, arg, chain, this)
                if go:
                    acc = self._ops([i for i in arg if i[0] != "limit"], this, acc)
                continue
            chain = None
            if key == "owner":
                acc = self._ops(arg, this.owner, acc)
                continue
            if key == "value":
                acc = self.value(arg, this)
            elif key == "add":
                acc += self.value(arg, this)
            elif key == "subtract":
                acc -= self.value(arg, this)
            elif key == "multiply":
                acc *= self.value(arg, this)
            elif key == "divide":
                d = self.value(arg, this)
                assert d != 0, "division by zero"
                acc /= d
            elif key == "min":
                acc = max(acc, self.value(arg, this))
            elif key == "max":
                acc = min(acc, self.value(arg, this))
            else:
                raise AssertionError(f"value operator {key}")
            acc = self._q(acc)
        return acc


def usa(**kw) -> Country:
    return Country(primaries=[CULTURES["yankee"], CULTURES["dixie"]], **kw)


def pop(name, size, religion=None, acceptance=40.0) -> Pop:
    c = CULTURES[name]
    return Pop(c, religion or c.religion, float(size), acceptance)


def close(a, b, rel):
    return abs(a - b) <= rel * max(1.0, abs(b))


# ---------------------------------------------------------------------------
# The constants and the lines
# ---------------------------------------------------------------------------

class TestConstants(unittest.TestCase):
    TWIN = {"heritage_weight": "HERITAGE_WEIGHT", "language_weight": "LANGUAGE_WEIGHT",
            "religion_weight": "RELIGION_WEIGHT", "group_share": "GROUP_SHARE", "tradition_step": "TRADITION_STEP",
            "era_step": "ERA_STEP", "min_months": "MIN_MONTHS", "guard_share": "GUARD_SHARE", "ln2": "LN2",
            "usual_half_life": "USUAL_HALF_LIFE", "generation_half_life": "GENERATION_HALF_LIFE",
            "stock_half_life_max": "STOCK_HALF_LIFE_MAX",
            "stock_half_life_per_acceptance": "STOCK_HALF_LIFE_PER_ACCEPTANCE", "rate_weight": "RATE_WEIGHT",
            "rate_scale": "RATE_SCALE", "surprise_weight": "SURPRISE_WEIGHT", "surprise_scale": "SURPRISE_SCALE",
            "stock_weight": "STOCK_WEIGHT", "stock_scale": "STOCK_SCALE", "max": "MAX", "sol_slope": "SOL_SLOPE",
            "sol_factor_min": "SOL_FACTOR_MIN", "sol_factor_max": "SOL_FACTOR_MAX", "show_min": "SHOW_MIN",
            "mood_min": "MOOD_MIN", "mood_max": "MOOD_MAX", "hard_min": "HARD_MIN", "hard_max": "HARD_MAX",
            "cm_friction_unit": "CM_FRICTION_UNIT", "cm_mood_unit": "CM_MOOD_UNIT", "cm_hard_unit": "CM_HARD_UNIT"}

    def test_the_script_and_the_twin_share_every_constant(self):
        values = top(VALUES)
        constants = {k[len("te_fric_"):]: v for k, v in values.items() if isinstance(v, str)}
        self.assertEqual(set(constants), set(self.TWIN))
        for name, twin in self.TWIN.items():
            with self.subTest(name=name):
                self.assertEqual(float(constants[name]), float(getattr(m, twin)))

    def test_the_owners_answers_stand(self):
        """Decision 6 (the owner, 2026-12-07): G at SoL Expectations' ten-year half-life, not a generation's 25;
        decision 4: Cultural Plurality a quarter off the heritage factor."""
        self.assertEqual(m.GENERATION_HALF_LIFE, 10)
        self.assertEqual(m.USUAL_HALF_LIFE, 10)
        self.assertEqual(m.PLURALITY_ADD, -0.25)

    def test_each_modifiers_cultural_majority_line_is_its_unit(self):
        """The self-check friction_support_read adds the four's lines from te_fric_cm_*_unit: the static modifiers'
        lines are the same figures, and the fascists' the design's (§ 5.1)."""
        cm, fa = "state_pop_support_movement_cultural_majority_mult", "state_pop_support_movement_fascist_mult"
        want = {"te_fric_friction": (m.CM_FRICTION_UNIT, 0.15), "te_fric_radical_mood": (m.CM_MOOD_UNIT, 0.5),
                "te_fric_loyal_mood": (-m.CM_MOOD_UNIT, -0.5), "te_fric_hard_times": (m.CM_HARD_UNIT, 0.03)}
        self.assertEqual(set(MODIFIER_LINES), set(want))
        for name, (c, f) in want.items():
            with self.subTest(name=name):
                self.assertEqual(MODIFIER_LINES[name], {cm: c, fa: f})

    def test_the_heritage_weight_modifier_is_script_only(self):
        body = flat(_text(MODIFIER_TYPES))
        self.assertIn("country_friction_heritage_weight_add = {", body)
        self.assertIn("script_only = yes", body)
        self.assertIn("add = modifier:country_friction_heritage_weight_add",
                      flat(block_text(VALUES, "te_fric_heritage_factor")))

    def test_every_cultural_plurality_tier_takes_a_quarter_off(self):
        """Decision 4 (the owner, 2026-12-07): the heritage factor 0.25 lower at every tier (tiers replace the one
        below, so each restates it)."""
        for tier in range(1, 6):
            with self.subTest(tier=tier):
                body = flat(block_text(PRINCIPLES, f"principle_cultural_plurality_{tier}"))
                member = re.search(r"member_modifier = \{(.*?)\}", body)
                self.assertIsNotNone(member)
                self.assertIn(f"country_friction_heritage_weight_add = {m.PLURALITY_ADD}", member.group(1))


# ---------------------------------------------------------------------------
# Distance (§ 4.1) and the era factor (§ 4.2)
# ---------------------------------------------------------------------------

class TestDistance(unittest.TestCase):
    def test_the_design_table_from_the_snapshot(self):
        """§ 4.1's worked examples: the United States in 1836 (Yankee and Dixie, Protestant), era factor 1. A patch
        that moves a trait fails here."""
        rows = m.distance_rows(["yankee", "dixie"], "protestant", 1.0, [n for n, _d in m.DESIGN_TABLE])
        for (name, *_rest, d), (_n, want) in zip(rows, m.DESIGN_TABLE):
            with self.subTest(culture=name):
                self.assertAlmostEqual(d, want, places=9)

    def test_at_half_the_heritage_the_han_read_08_and_the_british_01(self):
        rows = dict((r[0], r[-1]) for r in m.distance_rows(["yankee", "dixie"], "protestant", 0.5, ["han", "british"]))
        self.assertAlmostEqual(rows["han"], 0.8, places=9)
        self.assertAlmostEqual(rows["british"], 0.1, places=9)

    def test_the_era_factor(self):
        self.assertEqual(m.heritage_factor(), 1.0)
        self.assertEqual(m.heritage_factor({"civil_rights_movement"}), 0.75)
        self.assertEqual(m.heritage_factor({"civil_rights_movement", "social_justice_movements"}), 0.5)
        self.assertEqual(m.heritage_factor({"civil_rights_movement", "social_justice_movements"}, -0.25), 0.25)
        self.assertEqual(m.heritage_factor({"social_justice_movements"}, -2.0), 0.0)
        for techs, plurality in ((set(), 0.0), ({"civil_rights_movement"}, 0.0), (set(m.ERA_TECHS), -0.25),
                                 (set(m.ERA_TECHS), -2.0)):
            with self.subTest(techs=techs, plurality=plurality):
                c = usa(techs=techs, plurality=plurality)
                self.assertAlmostEqual(Engine().number("te_fric_heritage_factor", c),
                                       m.heritage_factor(techs, plurality), places=9)

    def test_the_two_technologies_exist(self):
        """The mod's eras 7 and 9 (§ 4.2)."""
        for tech, era in zip(m.ERA_TECHS, (7, 9)):
            with self.subTest(tech=tech):
                self.assertTrue(block_text(ROOT / f"common/technology/technologies/era_{era}.txt", tech))

    def test_the_walk_sums_size_times_distance_over_the_newcomers(self):
        """te_fric_walk_init and te_fric_walk_pop over random states of random cultures and religions, against the
        twin's distance: W = sum of size x d, A = sum of size x d x acceptance. A pop of a primary culture adds
        nothing, whatever its religion."""
        rng = random.Random(11)
        names = sorted(CULTURES)
        religions = sorted(RELIGIONS)
        for trial in range(60):
            primaries = [CULTURES[n] for n in rng.sample(names, rng.choice((1, 2, 3)))]
            country = Country(primaries=primaries, state_religion=rng.choice(religions),
                              techs=set(rng.sample(m.ERA_TECHS, rng.randint(0, 2))),
                              plurality=rng.choice((0.0, m.PLURALITY_ADD)))
            state = State(country)
            country.states.append(state)
            for _ in range(rng.randint(1, 12)):
                c = rng.choice(names + [p.name for p in primaries])
                rel = rng.choice((CULTURES[c].religion or "protestant", rng.choice(religions), country.state_religion))
                state.pops.append(pop(c, rng.randint(1, 400_000), rel, rng.uniform(0, 100)))
            era = m.heritage_factor(country.techs, country.plurality)
            w = sum(p.size * m.distance(p.culture, primaries, p.religion, country.state_religion, RELIGIONS, era)
                    for p in state.pops)
            a = sum(p.size * p.acceptance * m.distance(p.culture, primaries, p.religion, country.state_religion,
                                                       RELIGIONS, era) for p in state.pops)
            for truncate in (False, True):
                eng = Engine(truncate=truncate)
                state.vars = {"te_dg_walk_pop": state.population()}
                eng.run_walk(state)
                with self.subTest(trial=trial, truncate=truncate):
                    tol = 1e-9 if not truncate else 1e-4
                    self.assertTrue(close(state.vars["te_fr_w"], w, tol), (state.vars["te_fr_w"], w))
                    self.assertTrue(close(state.vars["te_fr_a"], a, tol), (state.vars["te_fr_a"], a))


# ---------------------------------------------------------------------------
# A state's flow (§ 4.3) and its guards
# ---------------------------------------------------------------------------

def walk(eng, state, births=0.0, deaths=0.0):
    state.vars.update({"te_dg_walk_pop": state.population(), "te_dg_eb": births, "te_dg_ed": deaths})
    eng.run_walk(state)


class TestFlow(unittest.TestCase):
    def setUp(self):
        self.country = usa()
        self.state = State(self.country, [pop("yankee", 900_000), pop("irish", 50_000)])
        self.country.states.append(self.state)

    def test_the_first_reading_makes_no_flow_and_a_year_later_one_does(self):
        eng = Engine()
        walk(eng, self.state, 20_000, 10_000)
        self.assertNotIn("te_fr_fl", self.state.vars)
        self.assertEqual(self.state.vars["te_fr_m"], eng.month)
        prev = m.Reading(self.state.vars["te_fr_w"], self.state.vars["te_fr_a"], self.state.vars["te_fr_p"],
                         self.state.vars["te_fr_m"])
        self.state.pops[1].size = 70_000
        eng.month += 12
        walk(eng, self.state, 20_000, 10_000)
        want, guarded = m.state_flow(prev, 70_000 * 0.65, self.state.population(), 20_000, 10_000, 12)
        self.assertFalse(guarded)
        self.assertAlmostEqual(self.state.vars["te_fr_fl"], want, places=6)
        # the weighted newcomers grew by 20,000 x 0.65, less their natural growth (10,000 over 970,000 people)
        self.assertAlmostEqual(want, 70_000 * 0.65 - 50_000 * 0.65 * (1 + 10_000 / 970_000), places=6)

    def test_a_young_reading_is_kept_and_makes_no_flow(self):
        """Fast mode's and the console's walks (§ 11): a reading under eleven months old stays, so a year's flow
        isn't doubled."""
        eng = Engine()
        walk(eng, self.state)
        first = dict(self.state.vars)
        self.state.pops[1].size = 60_000
        eng.month += 6
        walk(eng, self.state)
        self.assertNotIn("te_fr_fl", self.state.vars)
        for k in ("te_fr_w", "te_fr_a", "te_fr_p", "te_fr_m"):
            self.assertEqual(self.state.vars[k], first[k])
        eng.month += 6
        walk(eng, self.state)
        self.assertAlmostEqual(self.state.vars["te_fr_fl"], 10_000 * 0.65, places=6)

    def test_flows_wait_on_the_state_and_add_up(self):
        eng = Engine()
        walk(eng, self.state)
        for size in (55_000, 61_000):
            self.state.pops[1].size = size
            eng.month += 12
            walk(eng, self.state)
        self.assertAlmostEqual(self.state.vars["te_fr_fl"], 11_000 * 0.65, places=6)

    def test_a_change_of_primary_cultures_counts_as_none_and_logs_a_line(self):
        """U3: a year's weighted flow past a quarter of the people is a formation or a law, not migration."""
        eng = Engine()
        walk(eng, self.state)
        self.country.primaries = [CULTURES["irish"]]
        eng.month += 12
        walk(eng, self.state)
        self.assertNotIn("te_fr_fl", self.state.vars)
        self.assertNotIn("te_fr_lg", self.state.vars)
        lines = [t for _s, t in eng.logs if t.startswith("TE_INFO friction_guard")]
        self.assertEqual(len(lines), 1)
        # and the reading is the new one: next year's flow is migration again
        self.assertAlmostEqual(self.state.vars["te_fr_w"], 900_000 * m.distance(
            CULTURES["yankee"], [CULTURES["irish"]], "protestant", "protestant", RELIGIONS), places=6)

    def test_a_state_that_changes_hands_starts_again(self):
        eng = Engine()
        walk(eng, self.state)
        self.state.vars["te_fr_fl"] = 5.0
        eng.run("te_fric_on_owner_change", self.state)
        for k in ("te_fr_w", "te_fr_a", "te_fr_p", "te_fr_m", "te_fr_fl"):
            self.assertNotIn(k, self.state.vars)
        eng.run("te_fric_on_owner_change", self.state)   # and nothing to clear is no error

    def test_outside_the_count_the_readings_go(self):
        """A state not incorporated, or the rule switched off: its readings and flow go, and the walk sums nothing."""
        for setup in ("unincorporated", "rule_off"):
            with self.subTest(setup=setup):
                eng = Engine()
                walk(eng, self.state)
                self.state.vars["te_fr_fl"] = 5.0
                if setup == "unincorporated":
                    self.state.incorporated = False
                else:
                    eng.rule_off = True
                eng.month += 12
                walk(eng, self.state)
                self.assertFalse({k for k in self.state.vars if k.startswith("te_fr_")})
                self.state.incorporated = True

    def test_the_flow_self_check_logs_once_and_ok(self):
        """U1, friction_flow_bounded: the first state whose people grew by arrivals of more than 1% and whose
        newcomers weigh 5% or more; the weighted flow is within the people's own."""
        eng = Engine()
        other = State(self.country, [pop("yankee", 500_000), pop("han", 100_000, "confucian")])
        self.country.states.append(other)
        for st in (self.state, other):
            walk(eng, st, 10_000, 8_000)
        self.state.pops[1].size = 80_000
        other.pops[1].size = 150_000
        eng.month += 12
        for st in (self.state, other):
            walk(eng, st, 10_000, 8_000)
        checks = [t for _s, t in eng.logs if "friction_flow_bounded" in t]
        self.assertEqual(len(checks), 1)
        self.assertTrue(checks[0].startswith("TE_SELF_CHECK OK friction_flow_bounded"), checks[0])
        self.assertIn("te_fric_u1_done", eng.globals)
        self.assertFalse({k for k in self.state.vars if k.startswith("te_fr_u1")})

    def test_the_flow_self_check_waits_for_a_state_that_grew(self):
        eng = Engine()
        walk(eng, self.state)
        eng.month += 12
        walk(eng, self.state)   # no growth: no reading of the check
        self.assertNotIn("te_fric_u1_done", eng.globals)
        self.assertFalse([t for _s, t in eng.logs if "friction_flow_bounded" in t])


# ---------------------------------------------------------------------------
# The country's yearly step (§§ 4.3-4.7)
# ---------------------------------------------------------------------------

def random_world(rng, n_states):
    country = usa(sol=rng.uniform(5, 25))
    for _ in range(n_states):
        st = State(country, [pop("yankee", rng.randint(200_000, 3_000_000)),
                             pop("irish", rng.randint(0, 300_000), acceptance=rng.uniform(0, 100)),
                             pop("han", rng.randint(0, 200_000), "confucian", acceptance=rng.uniform(0, 100)),
                             pop("british", rng.randint(0, 200_000), acceptance=rng.uniform(0, 100))])
        country.states.append(st)
    return country


def twin_year(c_prev, readings, country, births, deaths, month):
    """The twin's walk for each state, then its step: what the engine's walks and the country's pulse do in a year."""
    era = m.heritage_factor(country.techs, country.plurality)
    flow, n_flows, n_readings, sum_w, sum_a = 0.0, 0, 0, 0.0, 0.0
    for i, st in enumerate(country.states):
        if not st.incorporated:
            continue
        w = sum(p.size * m.distance(p.culture, country.primaries, p.religion, country.state_religion, RELIGIONS, era)
                for p in st.pops)
        a = sum(p.size * p.acceptance * m.distance(p.culture, country.primaries, p.religion, country.state_religion,
                                                   RELIGIONS, era) for p in st.pops)
        readings[i], fs, _guarded = m.walk_store(readings.get(i), w, a, st.population(), month, births[i], deaths[i])
        sum_w += readings[i].w
        sum_a += readings[i].a
        n_readings += 1
        if fs is not None:
            flow += fs
            n_flows += 1
    people = sum(st.population() for st in country.states if st.incorporated)
    return m.country_step(c_prev, flow, n_flows, n_readings, sum_w, sum_a, people, country.sol)


FIGURES = {"te_fr_f": "f", "te_fr_b": "b", "te_fr_s": "s", "te_fr_sp": "sp", "te_fr_acc": "acc", "te_fr_g": "g",
           "te_fr_gp": "gp", "te_fr_x": "x", "te_fr_sm": "sm", "te_fr_xe": "xe"}


class TestCountryStep(unittest.TestCase):
    def run_years(self, seed, truncate, years=12):
        rng = random.Random(seed)
        country = random_world(rng, rng.randint(1, 5))
        eng = Engine(truncate=truncate)
        readings, twin = {}, None
        out = []
        hi, lump = rng.choice(((1.08, 20_000), (1.15, 60_000)))
        for _year in range(years):
            births = [rng.uniform(0, 0.04) * st.population() for st in country.states]
            deaths = [rng.uniform(0, 0.03) * st.population() for st in country.states]
            for st, b, d in zip(country.states, births, deaths):
                walk(eng, st, b, d)
            eng.run("te_fric_country_yearly", country)
            twin = twin_year(twin, readings, country, births, deaths, eng.month)
            out.append((dict(country.vars), twin))
            # next year: arrivals and departures, a moving standard of living
            for st in country.states:
                for p in st.pops[1:]:
                    # arrivals at the world's pace (mostly under X's cap, where an error would hide), some departures
                    p.size = max(0.0, p.size * rng.uniform(0.9, hi) + rng.choice((0, 0, rng.randint(0, lump))))
                st.pops[0].size *= rng.uniform(0.99, 1.03)
            country.sol += rng.uniform(-2, 1.5)
            eng.month += 12
        return out

    def test_the_script_is_the_twin_in_floats(self):
        for seed in range(25):
            for year, (got, twin) in enumerate(self.run_years(seed, truncate=False)):
                for var, attr in FIGURES.items():
                    want = getattr(twin, attr)
                    with self.subTest(seed=seed, year=year, var=var):
                        if want is None:
                            self.assertNotIn(var, got)
                        else:
                            self.assertTrue(close(got[var], want, 1e-9), (got.get(var), want))

    def test_the_script_is_the_twin_in_fixed_point(self):
        for seed in range(25):
            for year, (got, twin) in enumerate(self.run_years(seed, truncate=True)):
                for var, attr in FIGURES.items():
                    want = getattr(twin, attr)
                    with self.subTest(seed=seed, year=year, var=var):
                        if want is None:
                            self.assertNotIn(var, got)
                        else:
                            self.assertTrue(close(got[var], want, 2e-3), (got.get(var), want))

    def test_a_large_country_holds_in_fixed_point(self):
        """Fifty states of 20 million, a fifth of them newcomers: no figure leaves the engine's range."""
        country = usa()
        for _ in range(50):
            country.states.append(State(country, [pop("yankee", 16_000_000), pop("han", 4_000_000, "confucian",
                                                                                 acceptance=100)]))
        eng = Engine(truncate=True)
        for _year in range(3):
            for st in country.states:
                walk(eng, st, 600_000, 300_000)
                st.pops[1].size *= 1.05
            eng.run("te_fric_country_yearly", country)
            eng.month += 12
        self.assertLessEqual(country.vars["te_fr_xe"], m.MAX)

    def test_the_first_years(self):
        """§ 4.7: the first walk gives readings and no flow, so f is 0 and B waits; the stock starts at 0 and G at the
        first P, so nothing jumps; B starts in the first full year of flows."""
        country = usa(sol=12.0)
        st = State(country, [pop("yankee", 1_000_000), pop("irish", 100_000)])
        country.states.append(st)
        eng = Engine()
        walk(eng, st)
        eng.run("te_fric_country_yearly", country)
        self.assertEqual(country.vars["te_fr_f"], 0)
        self.assertNotIn("te_fr_b", country.vars)
        self.assertEqual(country.vars["te_fr_s"], 0)
        self.assertEqual(country.vars["te_fr_g"], 12.0)
        self.assertEqual(country.vars["te_fr_gp"], 0)
        self.assertEqual(country.vars["te_fr_sm"], 1)
        self.assertEqual(country.vars["te_fr_xe"], 0)
        st.pops[1].size = 120_000
        eng.month += 12
        walk(eng, st)
        eng.run("te_fric_country_yearly", country)
        self.assertEqual(country.vars["te_fr_b"], country.vars["te_fr_f"])
        self.assertGreater(country.vars["te_fr_f"], 0)

    def test_a_partial_first_year_doesnt_start_the_usual_level(self):
        """In the year the readings start, a state whose walk comes after its owner's step has no flow yet: B waits
        for the first year every state with a reading gives one, so the next year's full flow isn't a surprise."""
        country = usa()
        a = State(country, [pop("yankee", 1_000_000), pop("irish", 100_000)])
        b = State(country, [pop("yankee", 1_000_000), pop("irish", 100_000)])
        country.states += [a, b]
        eng = Engine()
        walk(eng, a)
        eng.month += 12
        walk(eng, a)          # a's second walk: a flow
        walk(eng, b)          # b's first: a reading, no flow
        eng.run("te_fric_country_yearly", country)
        self.assertNotIn("te_fr_b", country.vars)
        eng.month += 12
        walk(eng, a)
        walk(eng, b)
        eng.run("te_fric_country_yearly", country)
        self.assertIn("te_fr_b", country.vars)

    def test_the_rule_off_clears_the_country(self):
        country = usa()
        st = State(country, [pop("yankee", 1_000_000), pop("irish", 100_000)])
        country.states.append(st)
        eng = Engine()
        for _ in range(3):
            walk(eng, st)
            eng.run("te_fric_country_yearly", country)
            st.pops[1].size += 20_000
            eng.month += 12
        self.assertTrue(set(FIGURES) <= set(country.vars))
        eng.rule_off = True
        eng.run("te_fric_country_yearly", country)
        self.assertFalse({k for k in country.vars if k.startswith("te_fr_")})

    def test_the_log_line_for_the_player_and_the_great_powers(self):
        for player, gp, want in ((True, False, 1), (False, True, 1), (False, False, 0)):
            with self.subTest(player=player, gp=gp):
                country = usa(is_player=player, great_power=gp)
                country.states.append(State(country, [pop("yankee", 1_000_000)]))
                eng = Engine()
                walk(eng, country.states[0])
                eng.run("te_fric_country_yearly", country)
                lines = [t for _s, t in eng.logs if t.startswith("TE_FRICTION ")]
                self.assertEqual(len(lines), want)
        # the twin's log reader reads the line's shape
        fields = re.findall(r"(\w+)=\[", flat(block_text(EFFECTS, "te_fric_country_step")))
        self.assertEqual(fields, ["tag", "f", "B", "s", "acc", "X", "gap", "m", "Xe", "date"])
        sample = ("TE_FRICTION tag=USA f=4.00 B=2.50 s=100.0 acc=35.0 X=0.710 gap=-1.00 m=1.100 Xe=0.781 "
                  "date=1850.1.1")
        self.assertEqual(m.read_log(sample)["USA"][0]["Xe"], 0.781)

    def test_the_design_cases(self):
        """§ 4.5's three cases of X."""
        self.assertAlmostEqual(m.x_value(2, 2, 50), 0.31, places=6)
        self.assertAlmostEqual(m.x_value(4, 2.5, 100), 0.71, places=6)
        self.assertEqual(m.x_value(28, 8, 450), 3)
        self.assertEqual(m.sol_factor(5), 0.5)
        self.assertEqual(m.sol_factor(-5), 1.5)
        self.assertEqual(m.sol_factor(-20), 1.5)
        self.assertAlmostEqual(m.stock_rate(0), math.log(2) / 25, places=4)
        self.assertAlmostEqual(m.stock_rate(100), math.log(2) / 15, places=4)


# ---------------------------------------------------------------------------
# What it moves (§ 5)
# ---------------------------------------------------------------------------

class TestSupport(unittest.TestCase):
    def refresh(self, xe=None, gap=None, radical=0.0, loyal=0.0, truncate=False, eng=None, state=None):
        country = usa(radical=radical, loyal=loyal)
        if xe is not None:
            country.vars["te_fr_xe"] = xe
        if gap is not None:
            country.vars["te_fr_gp"] = gap
        state = state or State(country)
        state.owner = country
        country.states.append(state)
        eng = eng or Engine(truncate=truncate)
        eng.run("te_fric_state_refresh", state)
        return state, eng

    def test_the_four_against_the_twin(self):
        rng = random.Random(5)
        for trial in range(300):
            xe = rng.choice((None, 0.0, 0.04, 0.05, rng.uniform(0, 3)))
            gap = rng.choice((None, 0.0, -0.09, -0.1, rng.uniform(-8, 8)))
            radical, loyal = rng.random() * rng.choice((0, 1)), rng.random() * rng.choice((0, 1))
            for truncate in (False, True):
                state, _eng = self.refresh(xe, gap, radical, loyal, truncate)
                mods, cm = m.support(xe, radical, loyal, gap)
                with self.subTest(trial=trial, truncate=truncate):
                    self.assertEqual(set(state.modifiers), set(mods))
                    for k, v in mods.items():
                        self.assertTrue(close(state.modifiers[k], v, 1e-4 if truncate else 1e-9))
                    self.assertTrue(close(state.vars["te_fr_cmm"], cm, 1e-4 if truncate else 1e-9))

    def test_each_refresh_replaces_the_last(self):
        state, eng = self.refresh(xe=2.0, gap=-3.0, radical=0.4)
        state.owner.vars["te_fr_xe"] = 0.5
        eng.run("te_fric_state_refresh", state)
        self.assertEqual(state.modifiers["te_fric_friction"], 0.5)

    def test_the_rule_off_or_an_unincorporated_state_takes_them_off(self):
        for setup in ("rule_off", "unincorporated"):
            with self.subTest(setup=setup):
                state, eng = self.refresh(xe=2.0, gap=-3.0, radical=0.4)
                self.assertTrue(state.modifiers)
                if setup == "rule_off":
                    eng.rule_off = True
                else:
                    state.incorporated = False
                eng.run("te_fric_state_refresh", state)
                self.assertEqual(state.modifiers, {})
                self.assertNotIn("te_fr_cmm", state.vars)
                eng.run("te_fric_state_refresh", state)   # and again, nothing to take off

    def test_the_support_self_check_arms_and_gives_its_verdict(self):
        """U2, friction_support_read: at the first refresh with X_eff 0.2 or more whose part moved by 0.05, the
        multiplier wanted is the one before less the last part plus this one; te_fric.1 a week later on the owner
        reads it again."""
        state = State(None, cm_base=0.2)
        state, eng = self.refresh(xe=0.1, state=state)                       # X_eff too small: no reading
        self.assertNotIn("te_fric_u2_done", eng.globals)
        state.owner.vars["te_fr_xe"] = 1.5
        state.owner.radical = 0.3
        eng.run("te_fric_state_refresh", state)
        self.assertIn("te_fric_u2_done", eng.globals)
        want = 0.2 + 1.5 * m.CM_FRICTION_UNIT + 0.3 * m.CM_MOOD_UNIT
        self.assertAlmostEqual(state.vars["te_fr_u2_want"], want, places=9)
        self.assertEqual([(s, e, d) for s, e, d in eng.events], [(state.owner, "te_fric.1", 7)])
        # the event's immediate, a week later
        immediate = find(top(EVENTS)["te_fric.1"], "immediate")
        eng.locals = {}
        eng.effect(immediate, state.owner)
        verdict = [t for _s, t in eng.logs if "friction_support_read" in t and "START" not in t]
        self.assertEqual(len(verdict), 1)
        self.assertTrue(verdict[0].startswith("TE_SELF_CHECK OK friction_support_read"), verdict[0])
        self.assertFalse({k for k in state.vars if k.startswith("te_fr_u2")})
        # once a game
        state.owner.vars["te_fr_xe"] = 3.0
        eng.run("te_fric_state_refresh", state)
        self.assertEqual(len(eng.events), 1)

    def test_the_verdict_names_a_broken_read(self):
        state = State(None, cm_base=0.0)
        state, eng = self.refresh(xe=2.0, state=state)
        state.cm_base = 0.4   # another line moved in the week
        eng.locals = {}
        eng.effect(find(top(EVENTS)["te_fric.1"], "immediate"), state.owner)
        self.assertTrue(any(t.startswith("TE_SELF_CHECK BROKEN friction_support_read") for _s, t in eng.logs))

    def test_the_organizations_term(self):
        for xe, kind, want in ((None, True, 0), (1.0, False, 0), (1.0, True, 7), (2.5, True, 17.5), (3, True, 21),
                               (4, True, 21)):
            self.assertEqual(m.org_term(xe, kind), want)
        values = flat(_text(ROOT / "common/script_values/te_pa_org_values.txt"))
        self.assertIn(f"te_pa_ml_friction_pts = {m.ORG_TERM_PTS}", values)
        self.assertIn(f"te_pa_ml_friction_max = {m.ORG_TERM_MAX}", values)


# ---------------------------------------------------------------------------
# The hooks
# ---------------------------------------------------------------------------

class TestHooks(unittest.TestCase):
    def test_the_walk_calls_each_hook_beside_the_map_rooms(self):
        walk_body = flat(block_text(DEMOG_EFFECTS, "te_demog_walks"))
        for part in ("init", "pop", "store"):
            with self.subTest(part=part):
                self.assertEqual(walk_body.count(f"te_fric_walk_{part} = yes"), 1)
                self.assertIn(f"te_jmap_walk_{part} = yes te_fric_walk_{part} = yes", walk_body)

    def test_the_on_actions(self):
        body = top(ON_ACTIONS)
        for pulse, action, effect in (("on_yearly_pulse_country", "te_fric_country_yearly_on_action",
                                       "te_fric_country_yearly"),
                                      ("on_yearly_pulse_state", "te_fric_state_yearly_on_action",
                                       "te_fric_state_refresh"),
                                      ("on_state_owner_change", "te_fric_owner_change_on_action",
                                       "te_fric_on_owner_change")):
            with self.subTest(pulse=pulse):
                self.assertIn((action, "", ""), find(body[pulse], "on_actions"))
                self.assertEqual(find(body[action], "effect"), [(effect, "=", "yes")])

    def test_the_rule(self):
        rule = flat(block_text(RULES, "cultural_friction_rule"))
        self.assertIn("default = te_cultural_friction_enabled", rule)
        self.assertIn("te_cultural_friction_disabled = {", rule)
        self.assertEqual(flat(block_text(TRIGGERS, "te_fric_on")).strip(),
                         "NOT = { has_game_rule = te_cultural_friction_disabled }")

    def test_the_nativist_event_has_a_second_path(self):
        """Package 4 (decision 10): social_tensions_events.12's nativist sentiment, a discriminatory law or the Rural
        Folk at 10% clout, has a second path, friction (X_eff) of 1 or more. A pop below half acceptance stays required
        on both, since the description speaks of "our discriminated communities"."""
        trigger = find(top(SOCIAL_EVENTS)["social_tensions_events.12"], "trigger")
        self.assertEqual([k for k, _o, _v in trigger], ["NOR", "any_scope_state", "OR"])
        sentiment = find(trigger, "OR")
        self.assertEqual(sentiment[-1], ("te_fric_high", "=", "yes"))
        self.assertEqual([k for k, _o, _v in sentiment].count("has_law"), 6)
        self.assertEqual(flat(block_text(TRIGGERS, "te_fric_high")).strip(),
                         f"has_variable = te_fr_xe var:te_fr_xe >= {m.EVENT_MIN}")

    def test_the_organizations_read_only_the_stored_figure(self):
        """The identity bar (§ 8.1): outside its own files, script reads friction only as owner.var:te_fr_xe or, in a
        country, var:te_fr_xe (te_fric_high)."""
        own = {EFFECTS.name, VALUES.name, TRIGGERS.name, EVENTS.name}
        for path in sorted(list((ROOT / "common").rglob("*.txt")) + list((ROOT / "events").glob("*.txt"))):
            if path.name in own:
                continue
            reads = set(re.findall(r"te_fr_\w+", _no_comments(path.read_text(encoding="utf-8-sig",
                                                                                errors="replace"))))
            with self.subTest(file=path.name):
                self.assertLessEqual(reads, {"te_fr_xe"})


if __name__ == "__main__":
    unittest.main()
