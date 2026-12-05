"""Covert detection: the target's funding counter and covert efficiency as a lead (#2397, 2026-12-04).

Before #2397 the target's funding counted only through the capacity iw_funding_defense adds (+5 a level above 1),
worth about 1.5 detection points at level 5 against a rival of ~200 capacity, while the operator's funding took a
flat 3 / 8 / 13 / 19 points off; and covert efficiency was the operator's level alone, floored at 0.2, which the
era 10 and 11 technologies reach, so every detection late in the game was cut to a fifth whatever the target spent.
Now (covert_warfare_script_values.txt):

    raw    = base - stealth(our level) + share x stealth(their level) - our network + their counterintelligence
             + their network + priority
    factor = clamp(1 - (our efficiency - lead share x theirs), factor_min, factor_max)
    chance = clamp(raw x factor x multi-op scale, floor, ceiling)

The script values themselves are run here through a small evaluator (value, add, subtract, multiply, divide,
min, max, round, if / else_if / else with has_variable and comparisons, owner = { } as a no-op hop from country
scope), so these are the shipping figures, not a Python copy. `twin` is the formula from the tables in the body of
pull request #2405 (the pull request that closed #2397), and the two are held to each other.

The share is two thirds (0.66667, the nearest five-decimal value) since 2026-12-05. It shipped at 0.5 (the owner,
2026-12-04: "I might do defender at half"); told that at half two services both at 5 are close to blind to each
other, the owner asked on 2026-12-05: "What about defender at 2/3rds?". So the counter is two thirds of the
operator's table and equal funding still doesn't cancel. The half and the full mirror (1, the review's
recommendation) stay one value away, and are pinned through overrides: at 1 equal funding cancels and the base
stands.

What is pinned: the counter's table at the share and at 1, what equal funding leaves at each, the lead's factor and
its two bounds, the chance's floor and ceiling, the owner's case (Russia at funding 3 with a full network against
Byzantium at 5, 2029: 0.1% a month before, 10.8% at two thirds, 7.7% at half, 17.2% at a share of 1), the staging
and the row's breakdown reading the same values the chance adds, and the defender's displays (the Counterintelligence
row, the funding stepper's hover).

Run: python3 -m pytest test_covert_detection_counter.py -q
"""

import itertools
import math
import re
import unittest
from pathlib import Path

from test_covert_op_registry import _loc, _top_level_block

ROOT = Path(__file__).resolve().parent
VALUES = ROOT / "common/script_values/covert_warfare_script_values.txt"
EFFECTS = ROOT / "common/scripted_effects/covert_warfare_effects.txt"
WIDGET = ROOT / "gui/journal_entry_widgets/covert_operations_widget.gui"

STEALTH = {0: 0, 1: 0, 2: 3, 3: 8, 4: 13, 5: 19}
SHARE = 0.66667  # covert_ops_defender_funding_share: two thirds (2026-12-05; 0.5 on 2026-12-04)
HALF = 0.5  # the owner's first call, one value away
COUNTER = {level: SHARE * points for level, points in STEALTH.items()}  # +2 / +5.3 / +8.7 / +12.7


class NotModeled(Exception):
    pass


# ---- a small reader for Paradox script: tokens, `key op value` nodes, top-level definitions

_TOKEN = re.compile(r'"(?:[^"\\\n]|\\.)*"|[{}]|\?=|!=|<=|>=|==|[=<>]|[^\s{}=<>!?"]+')
OPS = ("=", "?=", "!=", "<", "<=", ">", ">=", "==")


def code(path):
    """The file's text with comments stripped (a # outside quotes starts one)."""
    lines = []
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        quoted = False
        for i, ch in enumerate(line):
            if ch == '"':
                quoted = not quoted
            elif ch == "#" and not quoted:
                line = line[:i]
                break
        lines.append(line)
    return "\n".join(lines)


class Node:
    __slots__ = ("key", "op", "value", "children")

    def __init__(self, key, op=None, value=None, children=None):
        self.key, self.op, self.value, self.children = key, op, value, children

    def child(self, key):
        return next((c for c in self.children or () if c.key == key), None)

    def __repr__(self):
        if self.children is None:
            return " ".join(part for part in (self.key, self.op, self.value) if part)
        return f"{self.key} {self.op} {{ {' '.join(map(repr, self.children))} }}"


def parse(text):
    tokens = _TOKEN.findall(text)
    pos = 0

    def block():
        nonlocal pos
        nodes = []
        while pos < len(tokens):
            tok = tokens[pos]
            pos += 1
            if tok == "}":
                return nodes
            if pos < len(tokens) and tokens[pos] in OPS:
                op = tokens[pos]
                pos += 1
                if tokens[pos] == "{":
                    pos += 1
                    nodes.append(Node(tok, op, None, block()))
                else:
                    nodes.append(Node(tok, op, tokens[pos]))
                    pos += 1
            else:
                nodes.append(Node(tok))
        return nodes

    return block()


def top_level(path):
    """name -> ("block", body text) or ("scalar", value) for each top-level definition; a name twice fails, as the
    engine keeps one and drops the other without a word."""
    defs = {}
    for n in parse(code(path)):
        assert n.key not in defs, f"{Path(path).name}: {n.key} is defined twice"
        defs[n.key] = ("block", n.children) if n.children is not None else ("scalar", n.value)
    return defs


class Country:
    """One country scope: its variables, its modifiers and any script value stood in for (intelligence capacity)."""

    def __init__(self, variables=None, modifiers=None, values=None):
        self.vars = dict(variables or {})
        self.mods = dict(modifiers or {})
        self.values = dict(values or {})


class Evaluator:
    OPS = {">=": lambda a, b: a >= b, ">": lambda a, b: a > b, "<=": lambda a, b: a <= b,
           "<": lambda a, b: a < b, "=": lambda a, b: a == b, "==": lambda a, b: a == b}

    def __init__(self, path=VALUES, overrides=None):
        self.defs = top_level(path)
        self.overrides = dict(overrides or {})

    def value(self, name, c):
        if name in c.values:
            return c.values[name]
        if name in self.overrides:
            return self.overrides[name]
        form, body = self.defs[name]
        if form == "scalar":
            return float(body)
        return self.run(body, c, 0.0)

    def operand(self, n, c):
        if n.children is not None:
            return self.run(n.children, c, 0.0)
        tok = n.value
        if re.fullmatch(r"-?\d+(\.\d+)?", tok):
            return float(tok)
        if tok.startswith("var:"):
            name = tok[4:]
            if name not in c.vars:
                raise AssertionError(f"var:{name} read unguarded")
            return c.vars[name]
        if tok.startswith("modifier:"):
            return c.mods.get(tok[9:], 0.0)
        if tok in self.defs or tok in c.values or tok in self.overrides:
            return self.value(tok, c)
        raise NotModeled(tok)

    def holds(self, nodes, c):
        for n in nodes:
            if n.key == "has_variable":
                ok = n.value in c.vars
            elif n.op in self.OPS and n.children is None:
                ok = self.OPS[n.op](self.operand_token(n.key, c), self.operand_token(n.value, c))
            else:
                raise NotModeled(repr(n))
            if not ok:
                return False
        return True

    def operand_token(self, tok, c):
        return self.operand(Node("value", "=", tok), c)

    def run(self, nodes, c, total):
        chain_done = False
        for n in nodes:
            k = n.key
            if k in ("if", "else_if", "else"):
                if k == "if":
                    chain_done = False
                if chain_done:
                    continue
                limit = n.child("limit")
                if k == "else" or self.holds(limit.children, c):
                    total = self.run([x for x in n.children if x.key != "limit"], c, total)
                    chain_done = True
                continue
            chain_done = False
            if k == "value":
                total = self.operand(n, c)
            elif k == "add":
                total += self.operand(n, c)
            elif k == "subtract":
                total -= self.operand(n, c)
            elif k == "multiply":
                total *= self.operand(n, c)
            elif k == "divide":
                total /= self.operand(n, c)
            elif k == "min":
                total = max(total, self.operand(n, c))
            elif k == "max":
                total = min(total, self.operand(n, c))
            elif k == "round":
                total = math.floor(total + 0.5)
            elif k == "owner":
                total = self.run(n.children, c, total)
            else:
                raise NotModeled(k)
        return total


def operator(funding=1, eff=0.0, ic=100.0, target_funding=None, target_eff=None, target_ic=None, target_td=0.0,
             net=0.0, their_net=0.0, priority=1):
    """The operator as covert_op_refresh_detection leaves it staged for one operation."""
    v = {"iw_funding_level": funding, "iw_priority_staging": priority,
         "iw_net_strength_staging": net, "iw_tgt_net_strength_staging": their_net}
    if target_funding is not None:
        v["iw_tgt_funding_staging"] = target_funding
    if target_eff is not None:
        v["iw_tgt_eff_staging"] = target_eff
    if target_ic is not None:
        v["target_max_ic"] = target_ic
        v["target_type_defense"] = target_td
    return Country(v, {"country_covert_operation_efficiency_mult": eff}, {"intelligence_capacity_total": ic})


def twin(fo, fd, eo, et, ci=0.0, net=0.0, their=0.0, prio=1, share=SHARE, lead=1.0, fmin=0.2, fmax=1.5):
    raw = 10 - STEALTH[fo] + share * STEALTH[fd] - net * 0.05 + ci + their * 0.1 + (prio - 1) * 2
    factor = min(fmax, max(fmin, 1 - (eo - lead * et)))
    return min(50.0, max(0.1, raw * factor))


class CounterTests(unittest.TestCase):
    def setUp(self):
        self.ev = Evaluator()

    def test_constants(self):
        for name, figure in (("covert_ops_defender_funding_share", SHARE),
                             ("covert_detection_target_efficiency_share", 1),
                             ("covert_detection_efficiency_factor_min", 0.2),
                             ("covert_detection_efficiency_factor_max", 1.5),
                             ("covert_ops_detection_floor", 0.1), ("covert_ops_detection_ceiling", 50),
                             ("covert_ops_detection_base", 10)):
            self.assertEqual(self.ev.value(name, Country()), figure, name)

    def test_counter_reads_the_stealth_table_at_the_targets_level(self):
        full = Evaluator(overrides={"covert_ops_defender_funding_share": 1})
        for level, points in STEALTH.items():
            c = operator(target_funding=level)
            self.assertAlmostEqual(self.ev.value("covert_target_funding_counter", c), COUNTER[level], msg=level)
            self.assertAlmostEqual(full.value("covert_target_funding_counter", c), points, msg=level)
        # A target with no covert service: nothing staged reads as no counter.
        self.assertEqual(self.ev.value("covert_target_funding_counter", operator()), 0)

    def test_at_two_thirds_equal_funding_leaves_a_third_of_the_stealth(self):
        """Funding counts for more to the operator, so equal funding leaves a third of its stealth: both at 2 / 3 / 4 /
        5 read 9.0 / 7.3 / 5.7 / 3.7% (at half 8.5 / 6.0 / 3.5 / 0.5%, the two services close to blind at 5)."""
        half = Evaluator(overrides={"covert_ops_defender_funding_share": HALF})
        expect = {1: (10.0, 10.0), 2: (9.0, 8.5), 3: (7.3, 6.0), 4: (5.7, 3.5), 5: (3.7, 0.5)}
        for level in range(1, 6):
            c = operator(funding=level, target_funding=level, eff=0.8, target_eff=0.8, target_ic=100)
            chance = self.ev.value("covert_operation_detection_chance", c)
            self.assertAlmostEqual(chance, 10 - STEALTH[level] + SHARE * STEALTH[level], msg=level)
            self.assertEqual(round(chance, 1), expect[level][0], level)
            self.assertAlmostEqual(half.value("covert_operation_detection_chance", c), expect[level][1], msg=level)

    def test_at_a_full_share_equal_funding_cancels_and_the_base_stands(self):
        """The alternative, one value away."""
        full = Evaluator(overrides={"covert_ops_defender_funding_share": 1})
        for level in range(1, 6):
            c = operator(funding=level, target_funding=level, eff=0.8, target_eff=0.8, target_ic=100)
            self.assertAlmostEqual(full.value("covert_operation_detection_chance", c), 10.0, msg=level)

    def test_outspending_raises_and_underspending_lowers(self):
        prev = None
        for theirs in range(0, 6):
            c = operator(funding=3, target_funding=theirs, eff=0.5, target_eff=0.5, target_ic=100)
            chance = self.ev.value("covert_operation_detection_chance", c)
            if prev is not None:
                self.assertGreaterEqual(chance, prev, theirs)
            prev = chance
        self.assertAlmostEqual(prev, 10 - 8 + COUNTER[5])

    def test_whole_grid_matches_the_tables_twin(self):
        full = Evaluator(overrides={"covert_ops_defender_funding_share": 1})
        effs = ((0.0, 0.0), (0.65, 0.65), (0.8, 0.4), (1.0, 0.1), (0.3, 0.9))
        for fo, fd, (eo, et), net, their in itertools.product(range(1, 6), range(0, 6), effs, (0, 100), (0, 100)):
            c = operator(funding=fo, target_funding=fd, eff=eo, target_eff=et, target_ic=100, net=net, their_net=their)
            got = self.ev.value("covert_operation_detection_chance", c)
            self.assertAlmostEqual(got, twin(fo, fd, eo, et, net=net, their=their), places=6,
                                   msg=(fo, fd, eo, et, net, their))
            got = full.value("covert_operation_detection_chance", c)
            self.assertAlmostEqual(got, twin(fo, fd, eo, et, net=net, their=their, share=1), places=6,
                                   msg=("share 1", fo, fd, eo, et, net, their))


class EfficiencyLeadTests(unittest.TestCase):
    def setUp(self):
        self.ev = Evaluator()

    def factor(self, ours, theirs):
        return self.ev.value("covert_detection_efficiency_factor", operator(eff=ours, target_eff=theirs))

    def test_equal_efficiency_is_one(self):
        for e in (0.0, 0.3, 0.65, 0.8, 1.2):
            self.assertAlmostEqual(self.factor(e, e), 1.0, msg=e)

    def test_a_lead_lowers_it_to_the_floor(self):
        self.assertAlmostEqual(self.factor(0.8, 0.4), 0.6)
        self.assertAlmostEqual(self.factor(1.0, 0.2), 0.2)
        self.assertAlmostEqual(self.factor(1.2, 0.0), 0.2)

    def test_a_target_ahead_raises_it_to_the_cap(self):
        self.assertAlmostEqual(self.factor(0.3, 0.6), 1.3)
        self.assertAlmostEqual(self.factor(0.0, 0.9), 1.5)

    def test_unstaged_reads_as_our_level(self):
        # The funding buttons' tooltips walk the refresh writing nothing: the factor must still evaluate.
        self.assertAlmostEqual(self.ev.value("covert_detection_efficiency_factor", operator(eff=0.65)), 0.35)


class SoftCapTests(unittest.TestCase):
    """Never impossible, never certain (CLAUDE.md, Design defaults)."""

    def setUp(self):
        self.ev = Evaluator()

    def test_the_best_hidden_operation_sits_on_the_floor(self):
        c = operator(funding=5, eff=1.2, target_funding=0, target_eff=0.0, target_ic=10, net=100)
        self.assertEqual(self.ev.value("covert_operation_detection_chance", c), 0.1)

    def test_against_a_full_defender(self):
        # The best an operator can do against a level-5 defender: its own 5, a full network, the largest lead. At
        # two thirds, 10 - 19 + 12.7 - 5 is below zero (at half 10 - 19 + 9.5 - 5), so it reaches the floor even at
        # equal efficiency; at a share of 1 the lead's floor holds it at (10 - 5) x 0.2.
        c = operator(funding=5, eff=1.2, target_funding=5, target_eff=0.0, target_ic=10, net=100)
        self.assertEqual(self.ev.value("covert_operation_detection_chance", c), 0.1)
        equal = operator(funding=5, eff=0.8, target_funding=5, target_eff=0.8, target_ic=10, net=100)
        self.assertEqual(self.ev.value("covert_operation_detection_chance", equal), 0.1)
        full = Evaluator(overrides={"covert_ops_defender_funding_share": 1})
        self.assertAlmostEqual(full.value("covert_operation_detection_chance", c), (10 - 5) * 0.2)

    def test_the_worst_exposed_operation_sits_on_the_ceiling(self):
        c = operator(funding=1, eff=0.0, ic=50, target_funding=5, target_eff=1.0, target_ic=500, target_td=50,
                     their_net=100, priority=3)
        self.assertEqual(self.ev.value("covert_operation_detection_chance", c), 50)


class OwnersCaseTests(unittest.TestCase):
    """Russia's Incite Colonial Autonomy against Byzantium, the owner's 2029 save (issue #2397): Russia at funding 3
    with a full network inside Byzantium, capacity 197.34 and covert efficiency 0.80 or more (its stored factor was
    the floor); Byzantium at funding 5, capacity 232.72, ideological defense -20, efficiency 0.80 from technology.
    The capacities are the save's (the container's iw_tgt_ic, and the operator's capacity its stored
    counterintelligence term, +1.169, implies): the rounded 233 and 197 give +1.218, which tips two thirds from 10.8%
    to 10.9%."""

    def setUp(self):
        self.ev = Evaluator()
        self.russia = operator(funding=3, eff=0.80, ic=197.34, target_funding=5, target_eff=0.80, target_ic=232.72,
                               target_td=-20, net=100)

    def test_before_it_ran_at_the_floor(self):
        before = Evaluator(overrides={"covert_ops_defender_funding_share": 0,
                                      "covert_detection_target_efficiency_share": 0})
        self.assertEqual(before.value("covert_operation_detection_chance", self.russia), 0.1)

    def test_after_byzantiums_funding_counts(self):
        ci = ((232.72 - 20) / 197.34 - 1) * 15
        self.assertAlmostEqual(ci, 1.169, places=3)
        chance = self.ev.value("covert_operation_detection_chance", self.russia)
        self.assertAlmostEqual(chance, 10 - 8 + SHARE * 19 - 5 + ci)
        self.assertAlmostEqual(round(chance, 1), 10.8)
        # About 9 months in expectation, where the floor gave 83 years.
        self.assertLess(100 / chance, 9.3)
        # At half (the owner's first call): 7.7%, about 13 months. At a share of 1 (the review's): 17.2%, about six.
        half = Evaluator(overrides={"covert_ops_defender_funding_share": HALF})
        self.assertAlmostEqual(round(half.value("covert_operation_detection_chance", self.russia), 1), 7.7)
        full = Evaluator(overrides={"covert_ops_defender_funding_share": 1})
        self.assertAlmostEqual(round(full.value("covert_operation_detection_chance", self.russia), 1), 17.2)


class StagingTests(unittest.TestCase):
    """The roll reads iw_detect; the row's breakdown reads iw_det_*: both come from the same staged values."""

    def setUp(self):
        self.block = _top_level_block(code(EFFECTS) + "\n", "covert_op_refresh_detection = {")

    def test_target_funding_and_efficiency_are_staged_before_the_chance(self):
        chance = self.block.index("value = covert_operation_detection_chance")
        for staged in ("name = iw_tgt_eff_staging value = PREV.modifier:country_covert_operation_efficiency_mult",
                       "name = iw_tgt_funding_staging value = 0",
                       "name = iw_tgt_funding_staging value = scope:iw_det_tgt.var:iw_funding_level"):
            self.assertLess(self.block.index(staged), chance, staged)
        # The funding read is guarded: a target with no covert service has no variable.
        guard = self.block.index("limit = { scope:iw_det_tgt = { has_variable = iw_funding_level } }")
        self.assertLess(guard, self.block.index("scope:iw_det_tgt.var:iw_funding_level"))

    def test_the_breakdown_stages_the_values_the_chance_adds(self):
        values = code(VALUES)
        chance = _top_level_block(values + "\n", "covert_operation_detection_chance = {")
        self.assertIn("add = covert_target_funding_counter", chance)
        self.assertIn("multiply = covert_detection_efficiency_factor", chance)
        self.assertIn("name = iw_det_tgt_fund_staging value = covert_target_funding_counter", self.block)
        self.assertIn("name = iw_det_eff_staging value = covert_detection_efficiency_factor", self.block)
        self.assertIn("name = iw_tgt_eff_pct_staging value = covert_target_efficiency_pct", self.block)

    def guard(self):
        """The body of the `if` that copies the staged terms onto the container, and nothing after it."""
        limit = "limit = { scope:iw_operator = { has_variable = iw_detect_staging } }"
        start = self.block.rindex("if = {", 0, self.block.index(limit))
        depth, i = 0, start
        while True:
            depth += {"{": 1, "}": -1}.get(self.block[i], 0)
            i += 1
            if depth == 0 and self.block[i - 1] == "}":
                return self.block[start:i]

    def test_copies_and_removals(self):
        guarded = self.guard()
        for var, staged in (("iw_det_tgt_fund", "iw_det_tgt_fund_staging"), ("iw_tgt_eff", "iw_tgt_eff_pct_staging"),
                            ("iw_our_eff", "iw_our_eff_pct_staging"), ("iw_det_eff", "iw_det_eff_staging"),
                            ("iw_det_fund", "iw_det_fund_staging"), ("iw_detect", "iw_detect_staging")):
            line = f"set_variable = {{ name = {var} value = scope:iw_operator.var:{staged} }}"
            # Inside the guard, and only there: a copy outside it reads an unset variable in the funding buttons'
            # tooltip walk.
            self.assertIn(line, guarded, var)
            self.assertEqual(self.block.count(line), 1, var)
        for staged in ("iw_tgt_funding_staging", "iw_tgt_eff_staging", "iw_det_tgt_fund_staging",
                       "iw_tgt_eff_pct_staging", "iw_our_eff_pct_staging"):
            self.assertIn(f"remove_variable = {staged}", self.block, staged)
        self.assertIn("name = iw_our_eff_pct_staging value = covert_our_efficiency_pct", self.block)

    def test_the_targets_efficiency_is_staged_whatever_its_funding(self):
        """The efficiency read sits beside the funding `if`, not in it: a target with no covert service (no funding
        variable) still has its efficiency counted, so the factor is the lead form, not our level alone."""
        funding_if = self.block.index("limit = { scope:iw_det_tgt = { has_variable = iw_funding_level } }")
        start = self.block.rindex("if = {", 0, funding_if)
        depth, i = 0, start
        while True:
            depth += {"{": 1, "}": -1}.get(self.block[i], 0)
            i += 1
            if depth == 0 and self.block[i - 1] == "}":
                break
        inside = self.block[start:i]
        staged = "name = iw_tgt_eff_staging value = PREV.modifier:country_covert_operation_efficiency_mult"
        self.assertNotIn("iw_tgt_eff_staging", inside)
        self.assertEqual(self.block.count(staged), 1)
        # And what that buys: a target with efficiency but no service gives the lead form.
        ev = Evaluator()
        c = operator(funding=3, eff=0.8, target_eff=0.8, target_funding=0, target_ic=100)
        self.assertAlmostEqual(ev.value("covert_detection_efficiency_factor", c), 1.0)
        self.assertAlmostEqual(ev.value("covert_operation_detection_chance", c), 10 - 8)

    def test_breakdown_rows_recompose_the_chance(self):
        """The row's table: base - stealth + their funding - our network + ci + their network + priority, times the
        factor. Each term from its own staged value, summed, equals the chance (inside the floor and ceiling)."""
        ev = Evaluator()
        for fo, fd, eo, et, ic, net, their, prio in (
                (3, 5, 0.8, 0.8, 233, 100, 0, 1), (1, 0, 0.65, 0.5, 150, 30, 60, 2), (2, 4, 0.3, 0.6, 120, 0, 100, 3)):
            c = operator(funding=fo, eff=eo, ic=100, target_funding=fd, target_eff=et, target_ic=ic, net=net,
                         their_net=their, priority=prio)
            terms = (ev.value("covert_detection_base_display", c)
                     - ev.value("covert_ops_funding_detection_reduction_display", c)
                     + ev.value("covert_target_funding_counter", c)
                     - ev.value("covert_net_detect_reduction", c)
                     + ev.value("target_counterintelligence_penalty", c)
                     + ev.value("covert_net_catch_penalty", c)
                     + ev.value("covert_op_priority_detect_penalty", c)) * ev.value("covert_detection_efficiency_factor", c)
            self.assertAlmostEqual(min(50, max(0.1, terms)), ev.value("covert_operation_detection_chance", c))


class DisplayTests(unittest.TestCase):
    def setUp(self):
        self.loc = _loc()
        self.ev = Evaluator()

    def test_row_breakdown_shows_both_new_inputs(self):
        table = self.loc["je_iw_op_row_det_table"]
        self.assertIn("GetVariableValue('iw_det_tgt_fund')", table)
        self.assertIn("GetVariableValue('iw_tgt_eff')", table)
        # Our efficiency from the same refresh as the factor and theirs, not read live (PR #2405's review).
        self.assertIn("GetVariableValue('iw_our_eff')", table)
        self.assertNotIn("covert_detection_efficiency_pct_display", table)
        # A container refreshed before the newest term has the older ones but not it: it shows the pending text
        # until the next refresh rather than a 0 that is not in its chance.
        self.assertIn("HasVariable('iw_our_eff')", self.loc["je_iw_op_row_detection_tt"])

    def test_each_row_line_reads_its_own_term(self):
        """Each label of the breakdown sits on the line that prints its own variable, and on no other."""
        lines = self.loc["je_iw_op_row_det_table"].strip('"').split("\\n")
        expect = {
            "Base:": "ScriptValue('covert_detection_base_display')",
            "Their counterintelligence:": "GetVariableValue('iw_det_ci')",
            "Their network inside our service:": "GetVariableValue('iw_det_their_net')",
            "Our network there:": "GetVariableValue('iw_det_net')",
            "[concept_funding_stealth]:": "GetVariableValue('iw_det_fund')",
            "Their [concept_covert_funding]:": "GetVariableValue('iw_det_tgt_fund')",
            "Priority:": "GetVariableValue('iw_det_prio')",
            "[concept_covert_efficiency]:": "GetVariableValue('iw_det_eff')",
        }
        terms = set(expect.values())
        for label, term in expect.items():
            mine = [line for line in lines if line.startswith(label)]
            self.assertEqual(len(mine), 1, label)
            self.assertIn(term, mine[0], label)
            for other in terms - {term}:
                self.assertNotIn(other, mine[0], (label, other))
        ours = [line for line in lines if line.lstrip().startswith("our ")]
        self.assertEqual(len(ours), 1)
        self.assertLess(ours[0].index("iw_our_eff"), ours[0].index("iw_tgt_eff"))

    def test_counterintelligence_row(self):
        widget = WIDGET.read_text(encoding="utf-8-sig")
        ci = widget[widget.index("type te_covert_sec_counterintel"):]
        for key in ("je_iw_ci_counter_tt", "je_iw_ci_counter_label", "je_iw_ci_counter"):
            self.assertIn(f'"{key}"', ci[:ci.index("je_iw_ci_economic_label")], key)
            self.assertIn(key, self.loc, key)
        self.assertIn("ScriptValue('covert_funding_counter_display')", self.loc["je_iw_ci_counter"])
        for n in range(2, 6):
            self.assertIn(f"ScriptValue('covert_funding_counter_at_{n}')", self.loc["je_iw_ci_counter_tt"], n)

    def test_stepper_hovers(self):
        self.assertIn("covert_funding_counter_at_next_up", self.loc["iw_increase_funding_effect_tt"])
        self.assertIn("covert_funding_counter_at_next_down", self.loc["iw_decrease_funding_effect_tt"])

    def test_defender_display_values(self):
        for level, points in COUNTER.items():
            us = Country({"iw_funding_level": level})
            self.assertAlmostEqual(self.ev.value("covert_funding_counter_display", us), points, msg=level)
            up = COUNTER[min(5, level + 1)]
            down = COUNTER[max(0, level - 1)]
            self.assertAlmostEqual(self.ev.value("covert_funding_counter_at_next_up", us), up, msg=level)
            self.assertAlmostEqual(self.ev.value("covert_funding_counter_at_next_down", us), down, msg=level)
        for n in range(2, 6):
            self.assertAlmostEqual(self.ev.value(f"covert_funding_counter_at_{n}", Country()), COUNTER[n], msg=n)
        # What the hovers print at |1.
        self.assertEqual([round(self.ev.value(f"covert_funding_counter_at_{n}", Country()), 1) for n in range(2, 6)],
                         [2.0, 5.3, 8.7, 12.7])

    def test_defender_display_values_follow_the_share(self):
        """Every display of the counter is the share times the table: at 1 they all read the full table."""
        full = Evaluator(overrides={"covert_ops_defender_funding_share": 1})
        for level, points in STEALTH.items():
            us = Country({"iw_funding_level": level})
            self.assertAlmostEqual(full.value("covert_funding_counter_display", us), points, msg=level)
            self.assertAlmostEqual(full.value("covert_funding_counter_at_next_up", us), STEALTH[min(5, level + 1)],
                                   msg=level)
            self.assertAlmostEqual(full.value("covert_funding_counter_at_next_down", us), STEALTH[max(0, level - 1)],
                                   msg=level)
            self.assertAlmostEqual(full.value("covert_target_funding_counter", operator(target_funding=level)),
                                   points, msg=level)
        for n in range(2, 6):
            self.assertAlmostEqual(full.value(f"covert_funding_counter_at_{n}", Country()), STEALTH[n], msg=n)

    def test_counter_points_print_one_decimal(self):
        """At two thirds the counter shows 2.0 / 5.3 / 8.7 / 12.7 (at half 1.5 / 4.0 / 6.5 / 9.5): every printed figure
        of it carries |1, not |0."""
        names = r"(?:ScriptValue\('covert_funding_counter_\w+'\)|GetVariableValue\('iw_det_tgt_fund'\))"
        keys = ("je_iw_op_row_det_table", "je_iw_ci_counter", "je_iw_ci_counter_tt", "iw_increase_funding_effect_tt",
                "iw_decrease_funding_effect_tt", "concept_funding_stealth_desc", "concept_operation_detection_desc")
        for key in keys:
            found = re.findall(names + r"\|(\w+)\]", self.loc[key])
            self.assertTrue(found, key)
            self.assertEqual(set(found), {"1"}, key)

    def test_our_efficiency_shown_as_a_percent(self):
        self.assertAlmostEqual(self.ev.value("covert_our_efficiency_pct", operator(eff=0.8)), 80)

    def test_target_efficiency_shown_as_a_percent(self):
        self.assertAlmostEqual(self.ev.value("covert_target_efficiency_pct", operator(target_eff=0.65)), 65)
        self.assertEqual(self.ev.value("covert_target_efficiency_pct", operator()), 0)


if __name__ == "__main__":
    unittest.main()
