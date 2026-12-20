"""Private Actors, second pass: the headquarters, owned levels and Market Power (spec
docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md §§ 6.2, 6.4, 7; plan
docs/superpowers/plans/2026-11-28-private-actors-second-pass.md Task R1).

What is pinned here:

- every firm type the generator covers looks for its own headquarters, the building type ``building_<type key>``, and
  counts its owned levels there by exactly the type's building types (``num_building_assets_of_type``);
- Market Power is Hold x Reach: Hold the owned levels over the market's (at most 1) times one minus the import share,
  Reach the largest of its three parts (the tariff, the world share, the trade advantage), each 0 to 1;
- the seat stays the levels pick (where the firm's works are), and the headquarters' state is recorded beside it;
- a firm whose headquarters is not found falls back on the levels ladder and records no headquarters' state, and no
  divide in the power values can divide by zero (plan Review Focus 1);
- a firm whose main output cannot be traded has a Reach of 1; a tradeable good nobody makes or consumes reads 0 (or -1
  for the advantage) with every read guarded (Review Focus 2);
- every reader that stood for power over a market reads ``te_pa_v_power``, never ``te_pa_v_share``;
- the yearly pulse writes the world's production cache and the world factor, and the first monthly pulse with the
  rule on fills both once;
- the row carries every Market Power field of the plan's seam, and the self-checks have their play-test rows.

Run: .venv/bin/python -m pytest test_private_actors_power.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_private_actors as gen  # noqa: E402
import private_actors_config as cfg  # noqa: E402

CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
GOALS_EFFECTS = "common/scripted_effects/te_pa_goals_effects.txt"
TRUST_EFFECTS = "common/scripted_effects/te_pa_trust_effects.txt"
DEBUG_EFFECTS = "common/scripted_effects/te_pa_debug_effects.txt"
ON_ACTIONS = "common/on_actions/te_pa_on_actions.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"

# The three types the plan names, and the Market Power fields of its seam (firm variable -> row copy).
NAMED_TYPES = ("company_kouppas", "company_basic_fabrics", "company_hbc")
SEAM = {
    "te_pa_power": "te_pa_r_power", "te_pa_hold": "te_pa_r_hold", "te_pa_reach": "te_pa_r_reach",
    "te_pa_reach_tariff": "te_pa_r_reach_tariff", "te_pa_reach_world": "te_pa_r_reach_world",
    "te_pa_reach_adv": "te_pa_r_reach_adv", "te_pa_own_levels": "te_pa_r_own_levels",
    "te_pa_mkt_levels": "te_pa_r_mkt_levels", "te_pa_imp_share": "te_pa_r_imp_share",
    "te_pa_seat_hq": "te_pa_r_seat_hq", "te_pa_reach_local": "te_pa_r_reach_local",
}
# The hand-written power values, whose every divide must floor its divisor.
POWER_VALUES = ("te_pa_hold_own_ratio", "te_pa_hold_value", "te_pa_reach_tariff_value", "te_pa_reach_world_value",
                "te_pa_reach_adv_value", "te_pa_reach_value", "te_pa_power_value")
GENERATED_POWER_VALUES = ("te_pa_gen_mkt_levels", "te_pa_gen_world_share",
                          "te_pa_gen_export_adv", "te_pa_gen_imp_share", "te_pa_gen_reach_local")


def read(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse(rel) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + read(rel) + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (_op, value) in part.items():
                yield key, value


def walk(node):
    for key, value in items(node):
        yield key, value
        if isinstance(value, (dict, list)):
            yield from walk(value)


def block(text: str, name: str) -> str:
    """The body of the top-level `name = { … }` block."""
    m = re.search(rf"^{re.escape(name)} = \{{", text, re.M)
    if not m:
        raise AssertionError(f"no {name} block")
    depth, i = 0, m.end() - 1
    while True:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[m.end():i]
        i += 1


def inner(text: str, start: int) -> str:
    """The body of the `{ … }` that opens at or after `start`."""
    i = text.index("{", start)
    depth, j = 0, i
    while True:
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return text[i + 1:j]
        j += 1


def te_pa(folder: str, generated: bool = True) -> dict:
    out = {}
    for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
        if generated or "_gen_" not in path.name:
            out.update(parse(path.relative_to(ROOT)))
    return out


_DEFS = None


def definitions() -> dict:
    """Every te_pa_ script value, scripted trigger and scripted effect, by name: name -> body."""
    global _DEFS
    if _DEFS is None:
        _DEFS = {}
        for folder in ("common/script_values", "common/scripted_triggers", "common/scripted_effects"):
            for name, (_op, body) in te_pa(folder).items():
                _DEFS[name] = body
    return _DEFS


def tokens(node) -> set:
    out = set()
    for key, value in walk(node):
        out.add(key)
        if isinstance(value, str):
            out.update(re.findall(r"[A-Za-z_][\w.:]*", value))
    return {t.split(":")[-1].split(".")[0] for t in out} | out


def reaches(node, stop=("te_pa_v_power",)) -> set:
    """Every te_pa_ value, trigger or effect a block reads, through the ones it calls, not expanding `stop`."""
    defs, seen, todo = definitions(), set(), [node]
    while todo:
        for t in tokens(todo.pop()):
            if t in defs and t not in seen:
                seen.add(t)
                if t not in stop:
                    todo.append(defs[t])
    return seen


_PLAN = None


def plan():
    global _PLAN
    if _PLAN is None:
        _PLAN = gen.build_plan(gen.load_state())
    return _PLAN


def type_branch(body: str, company: str) -> str:
    """The if/else_if branch of a generated per-type dispatch for one company type."""
    m = re.search(rf"(?:if|else_if) = \{{\n\t+limit = \{{ is_company_type = company_type:{company} \}}\n", body)
    if not m:
        raise AssertionError(f"no branch for {company}")
    return inner(body, m.start())


class HeadquartersTest(unittest.TestCase):
    """§ 6.4: the generated lookup of a type's own headquarters, and the levels it owns there."""

    @classmethod
    def setUpClass(cls):
        cls.effects = read(gen.EFFECTS_OUT)
        cls.values = read(gen.VALUES_OUT)
        cls.sectors = {s.company: s for s in plan().sectors}

    def test_every_known_type_has_its_headquarters_lookup(self):
        find = block(self.effects, "te_pa_gen_hq_find")
        self.assertIn("clear_saved_scope = te_pa_hq", find.split("\n\tif = {")[0],
                      "the lookup clears the last firm's headquarters before its first pick")
        self.assertGreater(len(self.sectors), 300)
        for company in self.sectors:
            with self.subTest(company=company):
                branch = type_branch(find, company)
                self.assertTrue(company.startswith("company_"))
                # building_ + the type key, the key already starting company_ (never building_company_company_)
                self.assertEqual(branch.count(f"is_building_type = building_{company} "), 2, branch)
                self.assertIn("save_scope_as = te_pa_hq", branch)
                # the seat first, where the last turn found it, then the home country's buildings
                self.assertLess(branch.index("scope:te_pa_hq_seat ?= {"), branch.index("owner = {"))
                self.assertIn("NOT = { exists = scope:te_pa_hq }", branch)

    def test_own_levels_sum_the_types_building_types(self):
        data = gen.Data.from_state(gen.load_state())
        hold_read = block(self.effects, "te_pa_gen_hold_read")
        # the turn calls it only where the headquarters was found (te_pa_read_power)
        turn = block(read(CORE_EFFECTS), "te_pa_read_power")
        self.assertEqual(turn.count("te_pa_gen_hold_read = yes"), 1)
        self.assertGreater(turn.index("te_pa_gen_hold_read = yes"), turn.index("limit = { exists = scope:te_pa_hq }"))
        for company in NAMED_TYPES:
            with self.subTest(company=company):
                merged = [b for b in gen._names(gen._body(data.company_types, company).get("building_types"))
                          if b in data.buildings]
                self.assertTrue(merged, f"{company} has building types")
                branch = type_branch(hold_read, company)
                self.assertIn("scope:te_pa_hq = {", branch)
                named = re.findall(r'add = "num_building_assets_of_type\((\w+)\)"', branch)
                self.assertEqual(sorted(named), sorted(merged))

    def test_every_type_counts_its_market_levels_by_the_same_types(self):
        """P1 of the 2026-12-03 play-test notes and issue #2289: a building type at a time, its owned levels, its market's,
        and (where it owns any) its country's investors' levels of the type in the market and anywhere are read and handed
        to te_pa_hold_type with that type's own pair of variables, and the quarter's adding and the take and drop name the
        same types, the clear every type; the fallback te_pa_gen_mkt_levels too."""
        hold_read = block(self.effects, "te_pa_gen_hold_read")
        self.assertIn("limit = { exists = scope:te_pa_home scope:te_pa_home = { exists = market } }",
                      hold_read.split("is_company_type")[0])
        clear = block(self.effects, "te_pa_gen_hold_clear")
        add = block(self.effects, "te_pa_gen_hold_add")
        take = block(self.effects, "te_pa_gen_hold_take")
        drop = block(self.effects, "te_pa_gen_hold_drop")
        mkt = block(self.values, "te_pa_gen_mkt_levels")
        in_market = r"exists = market market = scope:te_pa_home\.market"
        owned = r'every_scope_state = \{ b:(\w+) \?= \{ add = "levels_owned_by_country\(scope:te_pa_home\)" \} \}'
        step = re.compile(
            r'set_variable = \{ name = te_pa_hm value = \{ value = 0 every_country = \{ limit = \{ ' + in_market +
            r' \} add = "country_has_building_type_levels\(bt:(\w+)\)" \} \} \}\n\t+'
            r'set_variable = \{ name = te_pa_ho value = \{ value = 0 scope:te_pa_hq = \{ add = '
            r'"num_building_assets_of_type\((\w+)\)" \} \} \}\n\t+'
            r'set_variable = \{ name = te_pa_hc value = 0 \}\n\t+'
            r'set_variable = \{ name = te_pa_hi value = 0 \}\n\t+set_variable = \{ name = te_pa_hw value = 0 \}\n\t+'
            r'if = \{\n\t+limit = \{ var:te_pa_ho > 0 \}\n\t+'
            r'set_variable = \{ name = te_pa_hc value = \{ value = 0 scope:te_pa_home = \{ ' + owned + r' \} \} \}\n\t+'
            r'set_variable = \{ name = te_pa_hi value = \{ value = var:te_pa_hc every_country = \{ limit = \{ ' + in_market +
            r' NOT = \{ this = scope:te_pa_home \} \} ' + owned + r' \} \} \}\n\t+'
            r'set_variable = \{ name = te_pa_hw value = \{ value = var:te_pa_hi every_country = \{ limit = \{ NOT = \{ AND = '
            r'\{ ' + in_market + r' \} \} \} ' + owned + r' \} \} \}\n\t+\}\n\t+'
            r'te_pa_hold_type = \{ HELD = te_pa_hh_(\w+) SUM = te_pa_hs_(\w+) HOME = te_pa_hf_(\w+) GOOD = \d+'
            r' POW = te_pa_hp_(\w+) \}')
        cleared = set(re.findall(r"te_pa_drop = \{ VAR = te_pa_hs_(\w+) \}", clear))
        for company, s in self.sectors.items():
            with self.subTest(company=company):
                branch = type_branch(hold_read, company)
                steps = step.findall(branch)
                self.assertEqual([m[0] for m in steps], list(s.buildings))
                for m in steps:
                    self.assertEqual(len(set(m)), 1, f"one type's reads and variables: {m}")
                self.assertEqual(branch.count("te_pa_hold_type = {"), len(s.buildings))
                self.assertLessEqual(set(s.buildings), cleared)
                self.assertEqual(re.findall(r"add = scope:te_pa_hold_firm\.var:te_pa_hh_(\w+) ", type_branch(add, company)),
                                 list(s.buildings))
                self.assertEqual(re.findall(r"subtract = scope:te_pa_hold_firm\.var:te_pa_hh_(\w+) ",
                                            type_branch(take, company)), list(s.buildings))
                self.assertEqual(re.findall(r"te_pa_drop = \{ VAR = te_pa_hh_(\w+) \}", type_branch(drop, company)),
                                 list(s.buildings))
                branch = type_branch(mkt, company)
                self.assertIn("every_country = {", branch)
                self.assertIn("market = scope:te_pa_home.market", branch)
                self.assertEqual(sorted(re.findall(r"country_has_building_type_levels\(bt:(\w+)\)", branch)),
                                 sorted(s.buildings))
        # the take never leaves a sum below 0, and it reads the firm's counts through the scope it saves
        self.assertIn("save_scope_as = te_pa_hold_firm", take.split("is_company_type")[0])
        for line in re.findall(r"\t\tif = \{ limit = \{ has_variable = te_pa_hh_\w+ \}.*", take):
            total = re.search(r"subtract = scope:te_pa_hold_firm\.var:te_pa_hh_(\w+) ", line).group(1)
            self.assertIn(f"owner ?= {{ if = {{ limit = {{ has_variable = te_pa_hs_{total} }}", line)
            self.assertIn(f"if = {{ limit = {{ var:te_pa_hs_{total} < 0 }} set_variable = {{ name = te_pa_hs_{total} value = 0 }}",
                          line)

    def test_the_seat_stays_with_the_works_and_records_the_headquarters(self):
        """§ 6.4 as changed while building: the seat is the first version's pick (the home state with most levels of
        its types, kept while it stays in the country), and the headquarters' state is recorded beside it."""
        seat = block(read(CORE_EFFECTS), "te_pa_read_seat")
        first = seat.index("te_pa_seat_kept = no")
        self.assertLess(first, seat.index("te_pa_gen_seat_pick = yes"))
        self.assertIn("set_variable = { name = te_pa_seat value = scope:te_pa_seat_pick }", seat)
        self.assertNotIn("te_pa_seat value = scope:te_pa_hq", seat)
        # the seat is picked before the headquarters is read, and never from it
        hq = seat.index("exists = scope:te_pa_hq }")
        self.assertLess(seat.index("te_pa_gen_seat_pick = yes"), hq)
        self.assertIn("scope:te_pa_hq = {", seat[hq:])
        self.assertIn("set_variable = { name = te_pa_hq_state value = scope:te_pa_hq_state_now }", seat)
        self.assertIn("te_pa_drop = { VAR = te_pa_hq_state }", seat)
        self.assertIn("set_variable = { name = te_pa_seat_hq value = 0 }", seat)
        one = seat.index("set_variable = { name = te_pa_seat_hq value = 1 }")
        self.assertIn("var:te_pa_seat = scope:te_pa_hq_state_now", seat[seat.rfind("limit", 0, one):one])
        # the last turn's headquarters state is where the lookup looks first (te_pa_hq_locate, which the turn and, since
        # the pa7 follow-up, the cartel's quarter call; the turn's before its main type and Market Power, issue #2490)
        locate = block(read(CORE_EFFECTS), "te_pa_hq_locate")
        self.assertIn("var:te_pa_hq_state = { save_scope_as = te_pa_hq_seat }", locate)
        self.assertNotIn("var:te_pa_seat = { save_scope_as = te_pa_hq_seat }", locate)
        self.assertNotIn("te_pa_hq_locate = yes", block(read(CORE_EFFECTS), "te_pa_read_power"))
        # the row carries the headquarters' state
        sync = block(read(CORE_EFFECTS), "te_pa_row_sync")
        self.assertIn("te_pa_copy_scope = { FIRM = te_pa_sync_firm FROM = te_pa_hq_state TO = te_pa_r_hq_state }", sync)
        # the turn reads the headquarters before the seat
        turn = block(read(CORE_EFFECTS), "te_pa_turn")
        self.assertLess(turn.index("te_pa_hq_locate = yes"), turn.index("te_pa_gen_main_pick = yes"))
        self.assertLess(turn.index("te_pa_gen_main_pick = yes"), turn.index("te_pa_gen_assess = yes"))
        self.assertLess(turn.index("te_pa_gen_assess = yes"), turn.index("te_pa_read_power = yes"))
        self.assertLess(turn.index("te_pa_read_levels = yes"), turn.index("te_pa_read_power = yes"))
        self.assertLess(turn.index("te_pa_read_power = yes"), turn.index("te_pa_read_seat = yes"))
        self.assertLess(turn.index("te_pa_read_power = yes"), turn.index("te_pa_gen_law_pick = yes"))


class PowerTest(unittest.TestCase):
    """§ 6.2: Power = Hold x Reach, each 0 to 1."""

    @classmethod
    def setUpClass(cls):
        cls.values = parse(CORE_VALUES)
        cls.text = read(CORE_VALUES)
        cls.read_power = block(read(CORE_EFFECTS), "te_pa_read_power")

    def ops(self, name):
        return list(items(self.values[name][1]))

    def clamped(self, name):
        ops = self.ops(name)
        self.assertIn(("min", "0"), ops, name)
        self.assertIn(("max", "1"), ops, name)

    def test_the_named_first_guesses(self):
        # te_pa_reach_adv_hi is no first guess: the owner set it against a game's readings (the test below)
        for name, number in (("te_pa_reach_adv_lo", -0.10),
                             ("te_pa_reach_tariff_step", 0.3334), ("te_pa_reach_closed", 1)):
            with self.subTest(name=name):
                self.assertEqual(float(self.values[name][1]), number)
                # its comment, which may cover the pair it opens, says it is a first guess
                above = self.text[:self.text.index(f"\n{name} = ")].split("\n")[-4:]
                self.assertTrue(any(line.startswith("#") and "first guess" in line for line in above), above)

    def test_power_is_hold_times_reach(self):
        # The turn writes each part from its value, the parts before what is made of them.
        order = ["te_pa_own_levels", "te_pa_mkt_levels", "te_pa_held_levels", "te_pa_imp_share", "te_pa_hold",
                 "te_pa_reach_tariff",
                 "te_pa_reach_world", "te_pa_reach_adv", "te_pa_reach", "te_pa_power"]
        at = [self.read_power.index(f"name = {v} value = ") for v in order]
        self.assertEqual(at, sorted(at))
        for var, value in (("te_pa_hold", "te_pa_hold_value"), ("te_pa_reach", "te_pa_reach_value"),
                           ("te_pa_power", "te_pa_power_value"), ("te_pa_imp_share", "te_pa_gen_imp_share"),
                           ("te_pa_mkt_levels", "te_pa_gen_mkt_levels"),
                           ("te_pa_reach_tariff", "te_pa_reach_tariff_value"),
                           ("te_pa_reach_world", "te_pa_reach_world_value"),
                           ("te_pa_reach_adv", "te_pa_reach_adv_value")):
            self.assertIn(f"set_variable = {{ name = {var} value = {value} }}", self.read_power)
        # Power: Hold times Reach.
        self.assertEqual(self.ops("te_pa_power_value")[:2], [("value", "te_pa_v_hold"), ("multiply", "te_pa_v_reach")])
        self.clamped("te_pa_power_value")
        # Reach: the largest of the three parts (min = X raises the value to X).
        reach = self.ops("te_pa_reach_value")
        self.assertEqual(reach[:3], [("value", "te_pa_v_reach_tariff"), ("min", "te_pa_v_reach_world"),
                                     ("min", "te_pa_v_reach_adv")])
        self.clamped("te_pa_reach_value")
        # Hold: the levels it holds (P1: by type, held to the market and shared out) over the market's, at most 1,
        # times one minus the import share.
        ratio = self.ops("te_pa_hold_own_ratio")
        self.assertEqual(ratio[0], ("value", "te_pa_v_held_levels"))
        divide = dict(items(dict(ratio)["divide"]))
        self.assertEqual(divide["value"], "te_pa_v_mkt_levels")
        self.clamped("te_pa_hold_own_ratio")
        hold = self.ops("te_pa_hold_value")
        self.assertEqual(hold[0], ("value", "te_pa_hold_own_ratio"))
        cut = list(items(dict(hold)["multiply"]))
        self.assertEqual(cut[:2], [("value", "1"), ("subtract", "te_pa_v_imp_share")])
        self.assertIn(("min", "0"), cut)
        self.assertIn(("max", "1"), cut)
        self.clamped("te_pa_hold_value")
        # Reach's three parts, each 0 to 1.
        for name in ("te_pa_reach_tariff_value", "te_pa_reach_world_value", "te_pa_reach_adv_value"):
            self.clamped(name)
        tariff = self.ops("te_pa_reach_tariff_value")
        # issue #2490: the run-time main output's tariff, not the goal-facing out slot's
        self.assertEqual(tariff[:2], [("value", "te_pa_v_main_tariff"), ("multiply", "te_pa_reach_tariff_step")])
        closed = dict(tariff)["if"]
        self.assertIn("law_type:law_isolationism", str(dict(items(closed))["limit"]))
        self.assertIn("has_law_or_variant", str(dict(items(closed))["limit"]))
        self.assertEqual(dict(items(closed))["value"], "te_pa_reach_closed")
        world = self.ops("te_pa_reach_world_value")
        self.assertEqual(world[0], ("value", "te_pa_v_reach_world"))
        adv = self.ops("te_pa_reach_adv_value")
        self.assertEqual(adv[:2], [("value", "te_pa_gen_export_adv"), ("subtract", "te_pa_reach_adv_lo")])
        span = list(items(dict(adv)["divide"]))
        self.assertEqual(span[:2], [("value", "te_pa_reach_adv_hi"), ("subtract", "te_pa_reach_adv_lo")])

    def test_the_world_share_part_is_the_square_root_of_the_share(self):
        """The owner, 2026-11-29: "I do wonder if the World Share maybe should be nonlinear, with 100 at 100% of global
        supply, and maybe 50 at 25% of supply - so maybe something like sqrt(global supply) * 100?" The turn keeps the
        share on the firm, takes its root with the mod's te_set_sqrt into the part, then holds the part to 0-1."""
        self.assertNotIn("te_pa_reach_world_full", self.values)
        share = self.read_power.index("set_variable = { name = te_pa_world_share value = te_pa_gen_world_share }")
        root = self.read_power.index("te_set_sqrt = { IN = var:te_pa_world_share OUT = te_pa_reach_world }")
        held = self.read_power.index("set_variable = { name = te_pa_reach_world value = te_pa_reach_world_value }")
        self.assertLess(share, root)
        self.assertLess(root, held)
        self.assertLess(held, self.read_power.index("name = te_pa_reach value = "))
        # a local good keeps no share (its parts are not read)
        at = self.read_power.index("limit = { var:te_pa_reach_local ?= 1 }")
        local = self.read_power[at:self.read_power.index("else = {", at)]
        self.assertIn("te_pa_drop = { VAR = te_pa_world_share }", local)
        self.assertEqual(self.ops("te_pa_reach_world_value"), [("value", "te_pa_v_reach_world"), ("min", "0"),
                                                               ("max", "1")])
        # the mod's root: te_set_sqrt sets the input, stores te_sqrt and removes the input
        sqrt = block(read("common/scripted_effects/te_math_effects.txt"), "te_set_sqrt")
        self.assertIn("set_variable = { name = $OUT$ value = te_sqrt }", sqrt)
        self.assertIn("te_sqrt = {", read("common/script_values/te_math_generated.txt"))

    def test_trade_advantage_reads_full_only_rarely(self):
        """The owner, 2026-11-29: "I'm also thinking we may want an offset (50 requires more than par). My thinking is
        that full should be rare - it implies a lot of market power." The coordinator's first ends: nothing at -0.10,
        a third at par, half at +0.05, full at +0.20. Read against a game on 2026-11-29 (a year on from the owner's 1936
        save, 170 firms with a raw reading) that left 9 full and 19 at a half or more, and the owner, shown it: "Sure,
        let's bump to 30%". So nothing at -0.10, a quarter at par, half at +0.10, full at +0.30: 5 full, 14 a half or
        more."""
        lo, hi = float(self.values["te_pa_reach_adv_lo"][1]), float(self.values["te_pa_reach_adv_hi"][1])
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0, "par must read less than full")
        self.assertEqual((lo, hi), (-0.10, 0.30))
        self.assertAlmostEqual((0 - lo) / (hi - lo), 1 / 4)
        self.assertAlmostEqual(lo + (hi - lo) / 2, 0.10)
        above = self.text[:self.text.index("\nte_pa_reach_adv_lo = ")]
        self.assertIn("full should be rare", above[-1200:])
        self.assertIn("bump to", above[-1200:])
        self.assertIn("The lower end is still a first guess", above[-1200:])
        par = self.ops("te_pa_reach_adv_at_par")
        self.assertEqual(par[:2], [("value", "0"), ("subtract", "te_pa_reach_adv_lo")])
        self.clamped("te_pa_reach_adv_at_par")

    def test_the_raw_readings_are_kept_for_the_hovers_and_the_scan(self):
        # the trade advantage only where the generator read one (its -1 is none), the world share for a tradeable good;
        # neither for a local good; the row copies each, unset while the firm has none
        adv = self.read_power.index("set_variable = { name = te_pa_export_adv value = te_pa_gen_export_adv }")
        guard = self.read_power.rindex("limit = { te_pa_gen_export_adv > -1 }", 0, adv)
        self.assertLess(self.read_power.index("name = te_pa_reach_adv value = te_pa_reach_adv_value"), guard)
        self.assertIn("te_pa_drop = { VAR = te_pa_export_adv }", self.read_power[adv:])
        at = self.read_power.index("limit = { var:te_pa_reach_local ?= 1 }")
        local = self.read_power[at:self.read_power.index("else = {", at)]
        for var in ("te_pa_world_share", "te_pa_export_adv"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", local)
        sync = block(read(CORE_EFFECTS), "te_pa_row_sync")
        for var in ("te_pa_world_share", "te_pa_export_adv"):
            self.assertIn(f"te_pa_copy_scope = {{ FIRM = te_pa_sync_firm FROM = {var} TO = te_pa_r_{var[6:]} }}", sync)

    def test_the_two_hovers_print_the_firms_own_reading(self):
        loc = read("localization/english/te_miscellaneous_l_english.yml")

        def line(key):
            m = re.search(rf'^ {key}:0 "(.*)"', loc, re.M)
            self.assertIsNotNone(m, key)
            return m.group(1)

        adv = line("te_pa_aw_reach_adv_tt")
        for name in ("te_pa_reach_adv_lo", "te_pa_reach_adv_hi", "te_pa_reach_adv_at_par"):
            self.assertIn(f"ScriptValue('{name}')", adv)
        self.assertIn("[SelectLocalization( ScriptContainer.HasVariable('te_pa_r_export_adv'), 'te_pa_aw_reach_adv_now', "
                      "'te_pa_aw_reach_now_unread' )]", adv)
        self.assertIn("GetVariableValue('te_pa_r_export_adv')|+%0]", line("te_pa_aw_reach_adv_now"))
        world = line("te_pa_aw_reach_world_tt")
        self.assertIn("[SelectLocalization( ScriptContainer.HasVariable('te_pa_r_world_share'), "
                      "'te_pa_aw_reach_world_now', 'te_pa_aw_reach_now_unread' )]", world)
        self.assertIn("GetVariableValue('te_pa_r_world_share')|%1]", line("te_pa_aw_reach_world_now"))
        self.assertEqual(line("te_pa_aw_reach_now_unread"), "Now: not read yet.")

    def test_the_reader_falls_back_on_the_share(self):
        ops = self.ops("te_pa_v_power")
        self.assertEqual(ops[0], ("value", "te_pa_v_share"))
        branch = dict(items(dict(ops)["if"]))
        self.assertIn("has_variable", dict(items(branch["limit"])))
        self.assertEqual(branch["value"], "var:te_pa_power")
        for var in SEAM:
            if var in ("te_pa_power", "te_pa_seat_hq"):
                continue
            with self.subTest(reader=f"te_pa_v_{var[6:]}"):
                reader = dict(self.ops(f"te_pa_v_{var[6:]}"))
                self.assertEqual(reader["value"], "0")
                self.assertEqual(dict(items(reader["if"]))["value"], f"var:{var}")

    def test_no_headquarters_falls_back(self):
        """Review Focus 1: no headquarters (a new company, one in a state that left, a type the generator doesn't
        know) reads today's ladder and a seat that is not the headquarters', and no divide can be by zero."""
        m = re.search(r"if = \{\n\t\tlimit = \{ exists = scope:te_pa_hq \}\n", self.read_power)
        self.assertIsNotNone(m)
        found = inner(self.read_power, m.start())
        self.assertIn("te_pa_gen_hold_read = yes", found)
        for var, tmp in (("te_pa_own_levels", "te_pa_hr_own"), ("te_pa_mkt_levels", "te_pa_hr_mkt"),
                         ("te_pa_held_levels", "te_pa_hr_held"), ("te_pa_in_levels", "te_pa_hr_in"),
                         ("te_pa_inv_levels", "te_pa_hr_inv")):
            self.assertIn(f"set_variable = {{ name = {var} value = var:{tmp} }}", found)
        self.assertIn("te_pa_hold_read_drop = yes", found)
        rest = self.read_power[m.start() + len(found):]
        fallback = inner(rest, rest.index("else = {"))
        self.assertIn("set_variable = { name = te_pa_own_levels value = te_pa_v_levels }", fallback)
        self.assertIn("set_variable = { name = te_pa_mkt_levels value = te_pa_gen_mkt_levels }", fallback)
        # the ladder held to the market's levels, as the ratio's max held it before; its last counts dropped
        self.assertIn("set_variable = { name = te_pa_held_levels value = { value = var:te_pa_own_levels "
                      "max = var:te_pa_mkt_levels } }", fallback)
        # its last counts taken out of its country's sums, then dropped (the review of #2337: a sum out of step)
        self.assertLess(fallback.index("te_pa_gen_hold_take = yes"), fallback.index("te_pa_gen_hold_drop = yes"))
        clear_firm = block(read(CORE_EFFECTS), "te_pa_clear_firm")
        self.assertLess(clear_firm.index("te_pa_gen_hold_take = yes"), clear_firm.index("te_pa_gen_hold_drop = yes"))
        self.assertLess(clear_firm.index("te_pa_gen_hold_take = yes"), clear_firm.index("remove_variable = te_pa_init"))
        seat = block(read(CORE_EFFECTS), "te_pa_read_seat")
        found = seat.index("limit = { exists = scope:te_pa_hq_state_now }")
        no_hq = seat[found:]
        self.assertIn("te_pa_drop = { VAR = te_pa_hq_state }", no_hq[no_hq.index("else = {"):])
        # seat_hq is 0 unless the headquarters was found and is the seat
        self.assertLess(seat.index("set_variable = { name = te_pa_seat_hq value = 0 }"),
                        seat.index("set_variable = { name = te_pa_seat_hq value = 1 }"))
        # Every divide in the power values, hand-written and generated, floors its divisor.
        bodies = {name: self.values[name][1] for name in POWER_VALUES}
        gen_values = parse(gen.VALUES_OUT)
        bodies.update({name: gen_values[name][1] for name in GENERATED_POWER_VALUES})
        divides = 0
        for name, body in bodies.items():
            for key, value in walk(body):
                if key == "divide":
                    divides += 1
                    with self.subTest(value=name):
                        self.assertIsInstance(value, (dict, list), f"{name}: divide = {value} has no floor")
                        floor = dict(items(value)).get("min")
                        self.assertIsNotNone(floor, f"{name}: a divide with no min")
                        self.assertGreater(float(floor), 0)
        self.assertGreaterEqual(divides, 5)

    def test_untraded_good_reads_zero_not_error(self):
        """Review Focus 2: a tradeable good nobody makes or consumes (a new good early on) reads 0 for its import and
        world share and -1 for its advantage, each read guarded; none of them reads a local or an untradeable good,
        whose maker's Reach is 1 instead (test_an_untradeable_output_has_full_reach)."""
        values = read(gen.VALUES_OUT)
        goods = plan().reach_goods()
        self.assertTrue(goods)
        self.assertNotIn("gold", goods)
        local = {m.good for m in plan().mains.values() if m.local}
        self.assertTrue(local)
        self.assertFalse(local & set(goods))
        for name, opening, guard in (("te_pa_gen_imp_share", "value = 0", "mg:{g} ?= {{"),
                                     ("te_pa_gen_world_share", "value = 0", "mg:{g} ?= {{"),
                                     ("te_pa_gen_export_adv", "value = -1", "sg:{g} ?= {{")):
            body = block(values, name)
            with self.subTest(value=name):
                self.assertTrue(body.strip().startswith(opening), body[:80])
                named = set(re.findall(r"var:te_pa_g_main_good \?= (\d+)", body))
                self.assertEqual(named, {str(plan().good_index(g)) for g in goods})
                for g in goods:
                    self.assertIn(guard.format(g=g), body)
                for g in local | {"gold"}:
                    self.assertNotIn(f"mg:{g} ", body)
                    self.assertNotIn(f"sg:{g} ", body)
                self.assertIn("market ?= {" if name != "te_pa_gen_export_adv" else "capital ?= {", body)
        imports = block(values, "te_pa_gen_imp_share")
        self.assertIn("market_goods_consumption > 0", imports)
        self.assertIn("divide = { value = market_goods_consumption min = 1 }", imports)
        # issue #2740: net imports, so a market that makes most of a good and trades it both ways is not read as
        # importing all it consumes
        self.assertIn("value = market_goods_imports subtract = market_goods_exports min = 0 divide =", imports)
        world = block(values, "te_pa_gen_world_share")
        for g in goods:
            self.assertIn(f"has_global_variable = te_pa_wp_{g} global_var:te_pa_wp_{g} > 0", world)
            self.assertIn(f"divide = {{ value = global_var:te_pa_wp_{g} min = 1 }}", world)


    def test_an_untradeable_output_has_full_reach(self):
        """§ 6.2 as changed while building: a firm whose main output is local or untradeable (electricity, services,
        transportation, gold) has no world price to take: te_pa_reach_local 1, Reach 1, its three parts not read."""
        values = read(gen.VALUES_OUT)
        local = plan().local_outputs()
        self.assertTrue(local)
        self.assertIn("gold", local)
        self.assertTrue({s.output for s in plan().sectors if s.output_local} <= set(local))
        self.assertFalse(set(local) & set(plan().reach_goods()))
        # issue #2490: every good a candidate main type makes, since the main output is read at run time
        self.assertEqual(set(local) | set(plan().reach_goods()), set(plan().main_goods()))
        body = block(values, "te_pa_gen_reach_local")
        self.assertTrue(body.strip().startswith("value = 0"))
        named = set(re.findall(r"var:te_pa_g_main_good \?= (\d+) \} value = 1", body))
        self.assertEqual(named, {str(plan().good_index(g)) for g in local})
        # The turn writes it before Reach, and with it the three parts are not read.
        at = self.read_power.index("set_variable = { name = te_pa_reach_local value = te_pa_gen_reach_local }")
        self.assertLess(at, self.read_power.index("name = te_pa_reach value = "))
        m = re.search(r"if = \{\n\t\tlimit = \{ var:te_pa_reach_local \?= 1 \}\n", self.read_power)
        self.assertIsNotNone(m)
        local_branch = inner(self.read_power, m.start())
        for part in ("te_pa_reach_tariff", "te_pa_reach_world", "te_pa_reach_adv"):
            self.assertIn(f"set_variable = {{ name = {part} value = 0 }}", local_branch)
            self.assertNotIn(f"{part}_value", local_branch)
        # Reach is 1 for it, after the largest of the parts.
        reach = self.ops("te_pa_reach_value")
        branch = dict(items(dict(reach)["if"]))
        self.assertIn("te_pa_v_reach_local", str(branch["limit"]))
        self.assertEqual(branch["value"], "1")
        keys = [k for k, _ in reach]
        self.assertLess(keys.index("if"), len(keys) - 2)
        self.assertGreater(keys.index("if"), 2)


# ---------------------------------------------------------------------------------------------------------------------
# P1 of the 2026-12-03 play-test notes, Hold by type, shared out, and issue #2289, the count in the market: a model of
# te_pa_hold_type, te_pa_hold_sums_rebuild, te_pa_hold_seed and te_pa_gen_hold_take, the script pinned to it below.
# ---------------------------------------------------------------------------------------------------------------------
class HoldFirm:
    """A firm: by building type, its owned levels (worldwide, as num_building_assets_of_type reads them) and its
    country's investors' levels of the type in its market and anywhere (levels_owned_by_country); and the counts it kept
    at its last turn (te_pa_hh_<t>). With no investors' figures given, they are its own levels, all in the market."""

    def __init__(self, own: dict, inv_in: dict = None, inv_world: dict = None):
        self.own, self.held = dict(own), {}
        self.inv_in = dict(inv_in) if inv_in is not None else dict(own)
        self.inv_world = dict(inv_world) if inv_world is not None else dict(self.inv_in)


def in_market(o: float, inv_in: float, inv_world: float) -> float:
    """te_pa_hold_type's te_pa_hin: the owned levels split in and out of the market as the country's investors' are."""
    return min(inv_in / inv_world * o, o) if inv_world > 0 else o


def hold_turn(firm: HoldFirm, sums: dict, market: dict) -> dict:
    """te_pa_gen_hold_read with te_pa_hold_type, a type at a time: the count in the market; h = min(that, market); the
    country's sum takes h in place of the firm's last count, never below h; the count is shared out, h x m / S, where
    the sum passes the market. Returns the sums (te_pa_hr_own, _in, _held, _mkt) and the per-type shared counts."""
    out = {"own": 0.0, "in": 0.0, "held": 0.0, "mkt": 0.0, "by_type": {}}
    for t, o in firm.own.items():
        m = market[t]
        hin = in_market(o, firm.inv_in.get(t, 0), firm.inv_world.get(t, 0)) if o > 0 else o
        h = min(hin, m)
        s = max(sums.get(t, 0) + h - firm.held.get(t, 0), h)
        sums[t] = s
        firm.held[t] = h
        x = m / max(s, 1) * h if s > m else h
        out["own"] += o
        out["in"] += hin
        out["held"] += x
        out["mkt"] += m
        out["by_type"][t] = x
    return out


def hold_take(firm: HoldFirm, sums: dict) -> None:
    """te_pa_gen_hold_take then te_pa_gen_hold_drop: its last counts out of its country's sums, at least 0, then
    dropped."""
    for t, h in firm.held.items():
        if t in sums:
            sums[t] = max(0.0, sums[t] - h)
    firm.held = {}


def hold_rebuild(firms, sums: dict) -> None:
    """te_pa_hold_sums_rebuild: every type's sum dropped (te_pa_gen_hold_clear), then each firm's last counts added."""
    sums.clear()
    for f in firms:
        for t, h in f.held.items():
            sums[t] = sums.get(t, 0) + h


def hold_seed(firms, sums: dict, market: dict) -> None:
    """te_pa_hold_seed: each firm's counts read once, the readings dropped."""
    for f in firms:
        hold_turn(f, sums, market)


def hold_value(reading: dict, imp_share: float = 0.0) -> float:
    """te_pa_hold_value: the levels held over the market's, at most 1, times one minus the import share."""
    return min(1.0, reading["held"] / max(reading["mkt"], 1)) * (1 - imp_share)


def old_hold_value(firm: HoldFirm, market: dict, imp_share: float = 0.0) -> float:
    """Hold before P1: the worldwide owned levels over the market's, the ratio at most 1."""
    own, mkt = sum(firm.own.values()), sum(market[t] for t in firm.own)
    return min(1.0, own / max(mkt, 1)) * (1 - imp_share)


class HoldByTypeTest(unittest.TestCase):
    """P1 of the 2026-12-03 play-test notes ("All 15 of my companies in 2020 want Dominance due to Market Power, even
    when they share their sector with another company") and issue #2289: Hold counts, type by type, the levels a firm
    owns in its market (its owned levels split in and out of the market as its country's investors' levels of the type
    are), held to its market's levels of the type, and where the country's firms that run a type own more of it between
    them than the market holds, each one's count is scaled by the market's levels over their sum."""

    def test_the_worked_example(self):
        """The PR's example. Market: 100 levels of type t, 50 of type u. Firm A runs t and u and owns 80 of t and 70 of
        u; firm B runs t and owns 50 of it. The country's investors own 70 of u, 60 in the market and 10 outside it
        (A's ten levels abroad outside the market). A's count of u in the market is 70 x 60 / 70 = 60, held to the
        market's 50; t: S = 130, so A holds 80 x 100 / 130 = 61.5 and B 38.5. A's Hold is (61.5 + 50) / 150 = 0.74 (1.0
        before: 150 / 150); B's 0.38 (0.5 before). Between them they hold the market's 100 of t, as one firm owning both
        would."""
        market = {"t": 100, "u": 50}
        a = HoldFirm({"t": 80, "u": 70}, inv_in={"t": 130, "u": 60}, inv_world={"t": 130, "u": 70})
        b = HoldFirm({"t": 50}, inv_in={"t": 130}, inv_world={"t": 130})
        sums = {}
        hold_seed([a, b], sums, market)
        self.assertEqual(sums, {"t": 130, "u": 50})
        ra, rb = hold_turn(a, sums, market), hold_turn(b, sums, market)
        self.assertAlmostEqual(ra["in"], 80 + 60)
        self.assertAlmostEqual(ra["by_type"]["t"], 80 * 100 / 130)
        self.assertAlmostEqual(ra["by_type"]["u"], 50)
        self.assertAlmostEqual(hold_value(ra), (80 * 100 / 130 + 50) / 150)
        self.assertAlmostEqual(round(hold_value(ra), 2), 0.74)
        self.assertAlmostEqual(hold_value(rb), 50 / 130)
        self.assertAlmostEqual(ra["by_type"]["t"] + rb["by_type"]["t"], 100)
        self.assertEqual(old_hold_value(a, market), 1.0)
        self.assertEqual(old_hold_value(b, market), 0.5)

    def test_levels_outside_the_market_no_longer_count(self):
        """Issue #2289, Basic Fabrics' cotton in the owner's 2020 save (the ownership records decoded): 1,844 plantations
        worldwide, 263 in a market of 765. Byzantium's investors own 277 in the market and 1,858 anywhere, so the count
        in the market is 1,844 x 277 / 1,858 = 275, not the 765 the cap alone read."""
        market = {"cotton": 765}
        f = HoldFirm({"cotton": 1844}, inv_in={"cotton": 277}, inv_world={"cotton": 1858})
        r = hold_turn(f, {}, market)
        self.assertAlmostEqual(r["in"], 1844 * 277 / 1858)
        self.assertLess(abs(r["held"] - 263), 15)
        self.assertEqual(old_hold_value(f, market), 1.0)
        self.assertAlmostEqual(hold_value(r), 1844 * 277 / 1858 / 765)

    def test_the_count_in_the_market_never_passes_the_owned_count(self):
        for o, i, w in ((100, 0, 100), (100, 50, 100), (100, 100, 100), (100, 120, 110), (0, 10, 20), (40, 5, 0)):
            with self.subTest(own=o, inv_in=i, inv_world=w):
                got = in_market(o, i, w)
                self.assertLessEqual(got, o)
                self.assertGreaterEqual(got, 0)
        # no investors' figure (a read that fails): the owned count, as the first build of P1 read it
        self.assertEqual(in_market(40, 5, 0), 40)

    def test_levels_abroad_never_count_past_the_markets_levels_of_their_type(self):
        """One firm alone, its levels all in the market by its country's investors' reading: its count of a type above
        the market's no longer fills its other types."""
        market = {"t": 100, "u": 100}
        f = HoldFirm({"t": 150, "u": 0})
        r = hold_turn(f, {}, market)
        self.assertEqual(r["held"], 100)
        self.assertEqual(hold_value(r), 0.5)
        self.assertEqual(old_hold_value(f, market), 0.75)

    def test_a_firm_within_its_market_reads_as_before(self):
        for own, market in (({"t": 40, "u": 10}, {"t": 100, "u": 50}), ({"t": 100}, {"t": 100}), ({"t": 0}, {"t": 0})):
            with self.subTest(own=own):
                f = HoldFirm(own)
                self.assertAlmostEqual(hold_value(hold_turn(f, {}, market), 0.2), old_hold_value(f, market, 0.2))

    def test_firms_sharing_a_type_never_hold_more_than_the_market_between_them(self):
        """For any counts and either turn order, once the sums hold both firms' counts (the seed, or a quarter's
        rebuild), the two hold between them exactly what one firm owning both counts would: min(their sum, the
        market's); before P1 they read up to twice the market."""
        m = 100
        for oa in (0, 30, 60, 100, 150):
            for ob in (0, 30, 60, 100, 150):
                for order in ("ab", "ba"):
                    with self.subTest(a=oa, b=ob, order=order):
                        market = {"t": m}
                        a, b = HoldFirm({"t": oa}), HoldFirm({"t": ob})
                        sums = {}
                        hold_seed([a, b], sums, market)
                        got = {}
                        for name in order:
                            firm = a if name == "a" else b
                            got[name] = hold_turn(firm, sums, market)["by_type"]["t"]
                        together = got["a"] + got["b"]
                        self.assertLessEqual(together, m + 1e-9)
                        self.assertAlmostEqual(together, min(min(oa, m) + min(ob, m), m), places=6)
                        self.assertLessEqual(got["a"], min(oa, m) + 1e-9)
                        self.assertLessEqual(got["b"], min(ob, m) + 1e-9)

    def test_the_quarter_rebuild_drops_a_firm_gone(self):
        market = {"t": 100}
        a, b, c = HoldFirm({"t": 60}), HoldFirm({"t": 60}), HoldFirm({"t": 60})
        sums = {}
        hold_seed([a, b, c], sums, market)
        self.assertEqual(sums["t"], 180)
        hold_rebuild([a, b], sums)  # c disbanded
        self.assertEqual(sums["t"], 120)
        self.assertAlmostEqual(hold_turn(a, sums, market)["by_type"]["t"], 50)

    def test_a_firm_cleared_between_turns_leaves_the_sum_at_once(self):
        """The review of #2337: a firm disbanded between two turns took its count with it only at the next quarter, so
        a peer's turn in that window was shared against it and kept the reading a year. te_pa_clear_firm now takes it
        out (te_pa_gen_hold_take), as the turn does for a firm found with no headquarters."""
        market = {"t": 100}
        a, b, c = HoldFirm({"t": 60}), HoldFirm({"t": 60}), HoldFirm({"t": 60})
        sums = {}
        hold_seed([a, b, c], sums, market)
        hold_take(c, sums)
        self.assertEqual(sums["t"], 120)
        self.assertAlmostEqual(hold_turn(a, sums, market)["by_type"]["t"], 50)
        # the take never leaves a sum below 0 (a sum already rebuilt without the firm)
        d = HoldFirm({"t": 60})
        d.held["t"] = 90
        sums = {"t": 30}
        hold_take(d, sums)
        self.assertEqual(sums["t"], 0)

    def test_a_type_whose_last_firm_has_gone_keeps_no_sum(self):
        """The review of #2337: the quarter's zeroing reached only the types a live firm runs, so a type whose last firm
        had gone kept its old sum, and a new firm on it shared against a phantom. The clear drops every type's sum."""
        market = {"t": 100}
        old = HoldFirm({"t": 90})
        sums = {}
        hold_turn(old, sums, market)
        hold_rebuild([], sums)  # old gone without a take (an engine-side removal)
        self.assertNotIn("t", sums)
        new = HoldFirm({"t": 70})
        self.assertEqual(hold_turn(new, sums, market)["by_type"]["t"], 70)

    def test_a_sum_out_of_step_never_reads_below_the_firms_own_count(self):
        """A sum the quarter has not yet rebuilt (a civil war's winner, a firm's count dropped) is held to at least the
        firm's own count, so a count is never scaled up past it."""
        market = {"t": 100}
        f = HoldFirm({"t": 80})
        f.held["t"] = 90  # a last count the sum no longer holds
        sums = {"t": 10}
        r = hold_turn(f, sums, market)
        self.assertEqual(sums["t"], 80)
        self.assertEqual(r["by_type"]["t"], 80)

    def test_a_market_that_changes_reads_a_little_over_until_each_turn(self):
        """The review of #2337: a market that grows (a customs union joined) leaves a peer's last count held to the old,
        smaller market, so the two read more than the market together until the peer's own turn re-reads. Inherent to
        reading the others' last counts; each firm's next turn sets it right."""
        a, b = HoldFirm({"t": 500}), HoldFirm({"t": 300})
        sums = {}
        hold_seed([a, b], sums, {"t": 100})
        market = {"t": 600}
        hold_rebuild([a, b], sums)
        gb = hold_turn(b, sums, market)["by_type"]["t"]
        ga = hold_turn(a, sums, market)["by_type"]["t"]
        self.assertGreater(ga + gb, 600)
        gb = hold_turn(b, sums, market)["by_type"]["t"]
        self.assertAlmostEqual(ga + gb, 600)

    def test_the_script_is_the_model(self):
        effects = read(CORE_EFFECTS)
        step = block(effects, "te_pa_hold_type")
        lines = [ln.strip() for ln in step.split("\n") if ln.strip() and not ln.strip().startswith("#")]
        code = "\n".join(lines)
        # the count in the market: owned x investors' in-market / investors' anywhere, the owned count with none
        self.assertIn("set_variable = { name = te_pa_hin value = var:te_pa_ho }\nif = {\nlimit = { var:te_pa_hw > 0 }\n"
                      "set_variable = { name = te_pa_hin value = { value = var:te_pa_hi divide = var:te_pa_hw multiply = "
                      "var:te_pa_ho max = var:te_pa_ho } }", code)
        self.assertIn("limit = { var:te_pa_hw < te_pa_hold_inv_line }\nchange_variable = { name = te_pa_hold_inv_short "
                      "add = 1 }", code)
        # h = min(in the market, market)
        self.assertIn("set_variable = { name = te_pa_hh value = var:te_pa_hin }\nif = {\nlimit = { var:te_pa_hin > "
                      "var:te_pa_hm }\nset_variable = { name = te_pa_hh value = var:te_pa_hm }", code)
        # the country's sum takes h in place of the firm's last count, never below h
        owner = inner(step, step.index("owner = {"))
        self.assertIn("change_variable = { name = $SUM$ add = scope:te_pa_hold_firm.var:te_pa_hh }", owner)
        self.assertIn("limit = { scope:te_pa_hold_firm = { has_variable = $HELD$ } }", owner)
        self.assertIn("change_variable = { name = $SUM$ subtract = scope:te_pa_hold_firm.var:$HELD$ }", owner)
        self.assertIn("limit = { var:$SUM$ < scope:te_pa_hold_firm.var:te_pa_hh }", owner)
        self.assertIn("set_variable = { name = $SUM$ value = scope:te_pa_hold_firm.var:te_pa_hh }", owner)
        self.assertLess(owner.index("add = scope:te_pa_hold_firm.var:te_pa_hh"), owner.index("subtract ="))
        self.assertLess(owner.index("subtract ="), owner.index("var:$SUM$ < "))
        # the firm keeps h (unscaled: what the sums add), then reads the sum back (from -1, so a failed read shows as
        # sum_low) and shares out
        keep = step.index("set_variable = { name = $HELD$ value = var:te_pa_hh }")
        unset = step.index("set_variable = { name = te_pa_hsum value = -1 }")
        back = step.index("set_variable = { name = te_pa_hsum value = owner.var:$SUM$ }")
        share = step.index("limit = { var:te_pa_hsum > var:te_pa_hm }")
        self.assertLess(step.index("owner = {"), keep)
        self.assertLess(keep, unset)
        self.assertLess(unset, back)
        self.assertLess(back, share)
        # the review of #2337: a set_variable with the value block, not change_variable with a block operand
        self.assertNotIn("change_variable = { name = te_pa_hh multiply", step)
        self.assertIn("set_variable = { name = te_pa_hshare value = { value = var:te_pa_hm divide = { value = "
                      "var:te_pa_hsum min = 1 } multiply = var:te_pa_hh } }", step[share:])
        flat = step.index("change_variable = { name = te_pa_hold_share_flat add = 1 }")
        self.assertIn("var:te_pa_hshare >= var:te_pa_hh", step[share:flat])
        self.assertIn("var:te_pa_hsum > te_pa_hold_share_line", step[share:flat])
        self.assertLess(flat, step.index("set_variable = { name = te_pa_hh value = var:te_pa_hshare }"))
        for tmp, var in (("te_pa_hr_own", "te_pa_ho"), ("te_pa_hr_in", "te_pa_hin"), ("te_pa_hr_held", "te_pa_hh"),
                         ("te_pa_hr_mkt", "te_pa_hm"), ("te_pa_hr_inv", "te_pa_hw")):
            at = step.index(f"change_variable = {{ name = {tmp} add = var:{var} }}")
            self.assertLess(share, at)
        values = parse(CORE_VALUES)
        self.assertEqual(dict(items(values["te_pa_hold_inv_line"][1])),
                         {"value": "var:te_pa_ho", "subtract": "0.5"})
        self.assertEqual(dict(items(values["te_pa_hold_share_line"][1])),
                         {"value": "var:te_pa_hm", "multiply": "1.01", "add": "1"})
        # the generated read starts its sums at 0, the turn keeps them, the seed drops them
        hold_read = block(read(gen.EFFECTS_OUT), "te_pa_gen_hold_read")
        head = hold_read.split("is_company_type")[0]
        self.assertIn("save_scope_as = te_pa_hold_firm", head)
        for var in ("te_pa_hr_own", "te_pa_hr_in", "te_pa_hr_held", "te_pa_hr_mkt", "te_pa_hr_inv", "te_pa_hold_capped",
                    "te_pa_hold_shared", "te_pa_hold_sum_low", "te_pa_hold_inv_short", "te_pa_hold_share_flat"):
            self.assertIn(f"set_variable = {{ name = {var} value = 0 }}", head)
        drop = block(effects, "te_pa_hold_read_drop")
        for var in ("te_pa_hr_own", "te_pa_hr_in", "te_pa_hr_held", "te_pa_hr_mkt", "te_pa_hr_inv"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", drop)
        seed = block(effects, "te_pa_hold_seed")
        self.assertIn("te_pa_hq_locate = yes", seed)
        self.assertLess(seed.index("te_pa_gen_hold_read = yes"), seed.index("te_pa_hold_read_drop = yes"))
        self.assertIn("set_variable = { name = te_pa_hs_seeded value = 1 }", seed)
        self.assertNotIn("te_pa_own_levels", seed)
        self.assertNotIn("te_pa_held_levels", seed)
        # the rebuild drops every type's sum before adding any firm's counts
        rebuild = block(effects, "te_pa_hold_sums_rebuild")
        self.assertLess(rebuild.index("te_pa_gen_hold_clear = yes"), rebuild.index("te_pa_gen_hold_add = yes"))
        self.assertEqual(rebuild.count("every_company = {"), 1)
        clear = block(read(gen.EFFECTS_OUT), "te_pa_gen_hold_clear")
        every_type = {b for s in plan().sectors for b in s.buildings}
        self.assertEqual(set(re.findall(r"te_pa_drop = \{ VAR = te_pa_hs_(\w+) \}", clear)), every_type)

    def test_the_seed_comes_before_the_turns_and_the_rebuild_first_in_the_quarter(self):
        effects = read(CORE_EFFECTS)
        monthly = block(effects, "te_pa_monthly")
        seed = monthly.index("te_pa_hold_seed = yes")
        self.assertIn("NOT = { has_variable = te_pa_hs_seeded }", monthly[monthly.rfind("if = {", 0, seed):seed])
        self.assertLess(seed, monthly.index("te_pa_turn = yes"))
        self.assertLess(monthly.index("te_pa_make_record = yes"), seed)
        quarter = block(effects, "te_pa_quarter")
        self.assertLess(quarter.index("te_pa_hold_sums_rebuild = yes"), quarter.index("te_pa_accrue = yes"))

    def test_the_row_and_the_hover_show_what_hold_counts(self):
        sync = block(read(CORE_EFFECTS), "te_pa_row_sync")
        first = sync.index("te_pa_copy_from = { FIRM = te_pa_sync_firm FROM = te_pa_own_levels TO = te_pa_r_held_levels }")
        held_to = sync.index("set_variable = { name = te_pa_r_held_levels value = scope:te_pa_sync_firm.var:te_pa_mkt_levels }")
        then = sync.index("set_variable = { name = te_pa_r_held_levels value = scope:te_pa_sync_firm.var:te_pa_held_levels }")
        self.assertLess(first, held_to)
        self.assertLess(held_to, then)
        self.assertIn("set_variable = { name = te_pa_r_in_levels value = scope:te_pa_sync_firm.var:te_pa_in_levels }", sync)
        values = parse(CORE_VALUES)
        reader = list(items(values["te_pa_v_held_levels"][1]))
        self.assertEqual(reader[0], ("value", "te_pa_v_own_levels"))
        ifs = [dict(items(v)) for k, v in reader if k == "if"]
        self.assertEqual(ifs[0]["max"], "var:te_pa_mkt_levels")
        self.assertEqual(ifs[1]["value"], "var:te_pa_held_levels")
        loc = read("localization/english/te_miscellaneous_l_english.yml")
        hover = next(ln for ln in loc.split("\n") if ln.startswith(" te_pa_aw_hold_tt:"))
        for field in ("te_pa_r_held_levels", "te_pa_r_mkt_levels", "te_pa_r_imp_share", "te_pa_r_own_levels",
                      "te_pa_r_in_levels"):
            self.assertIn(f"GetVariableValue('{field}')", hover)
        self.assertLess(hover.index("te_pa_r_held_levels"), hover.index("te_pa_r_own_levels"))
        # the review of #2337: the firms share a type only where together they own more of it than the market has
        self.assertIn("together own more of a building type than the market has", hover)
        # issue #2289: Hold's rule is its own concept, the levels in the market split as the investors' are
        concept = next(ln for ln in read("localization/english/te_concepts_l_english.yml").split("\n")
                       if ln.startswith(" concept_te_pa_hold_desc:"))
        for words in ("split in and out of the market as its country's investors' levels", "never counts more of a type",
                      "together own more of a type than the market has"):
            self.assertIn(words, concept)
        self.assertIn("[concept_te_pa_hold]", next(ln for ln in read("localization/english/te_concepts_l_english.yml")
                                                    .split("\n") if ln.startswith(" concept_te_pa_market_power_desc:")))


def blend(types) -> dict:
    """The owner's rule of 2026-12-19, by hand: each type (held levels h, market levels m, the good's import share i
    and Reach r) gives Hold h / m x (1 - i) and Power Hold x Reach; the firm's Hold, Reach and Power are their averages
    weighted by h."""
    held = sum(t[0] for t in types)
    if held <= 0:
        return {"hold": 0.0, "reach": 0.0, "power": 0.0}
    rows = [(h, min(1.0, h / max(m, 1) * (1 - i)), r) for h, m, i, r in types]
    return {"hold": sum(h * hd for h, hd, _ in rows) / held, "reach": sum(h * r for h, _, r in rows) / held,
            "power": sum(h * hd * r for h, hd, r in rows) / held}


class TypePowerTest(unittest.TestCase):
    """Market Power by building type (the owner, 2026-12-19, choosing "Blend Hold and Reach per type"): each type's
    Hold x Reach on the good it makes, averaged by the levels held, so moving the main type moves nothing."""

    @classmethod
    def setUpClass(cls):
        cls.effects = read(CORE_EFFECTS)
        cls.values = read(CORE_VALUES)
        cls.gen = read("common/scripted_effects/te_pa_gen_effects.txt")
        cls.plan = plan()

    def test_each_type_reads_the_good_it_makes(self):
        hold_read = block(self.gen, "te_pa_gen_hold_read")
        calls = re.findall(r"te_pa_hold_type = \{ HELD = te_pa_hh_(\w+) SUM = \S+ HOME = \S+ GOOD = (\d+) POW = "
                           r"te_pa_hp_(\w+) \}", hold_read)
        self.assertTrue(calls)
        for b, good, pow_b in calls:
            with self.subTest(building=b):
                self.assertEqual(b, pow_b)
                self.assertEqual(int(good), self.plan.type_good_index(b))
        # a flagship or a type that makes no good reads the main output (0)
        self.assertIn("0", {g for _, g, _ in calls})
        # the main output's number is kept around the walk and put back after it
        self.assertLess(hold_read.index("te_pa_type_power_start = yes"), hold_read.index("te_pa_hold_type = {"))
        self.assertGreater(hold_read.index("te_pa_type_power_end = yes"), hold_read.rindex("te_pa_hold_type = {"))
        self.assertIn("te_pa_drop = { VAR = te_pa_hp_", block(self.gen, "te_pa_gen_hold_drop"))

    def test_the_type_power_effect(self):
        body = block(self.effects, "te_pa_type_power")
        self.assertIn("limit = { var:te_pa_hh > 0 }", body)
        self.assertIn("set_variable = { name = te_pa_g_main_good value = var:te_pa_tp_g }", body)
        self.assertIn("set_variable = { name = te_pa_tp_hold value = te_pa_type_hold_value }", body)
        self.assertIn("limit = { te_pa_gen_reach_local >= 1 }", body)
        self.assertIn("te_set_sqrt = { IN = var:te_pa_tp_world OUT = te_pa_tp_world }", body)
        for total, part in (("te_pa_hr_pw", "var:$POW$"), ("te_pa_hr_hw", "var:te_pa_tp_hold"),
                            ("te_pa_hr_rw", "var:te_pa_tp_reach")):
            self.assertIn(f"change_variable = {{ name = {total} add = {{ value = var:te_pa_hh multiply = {part} }} }}", body)
        # the owner's tariff staging is kept and put back
        self.assertLess(body.index("te_pa_tp_tf value = var:te_pa_tf_good"), body.index("te_pa_type_reach_value"))
        self.assertGreater(body.index("value = var:te_pa_tp_tf }"), body.index("te_pa_type_reach_value"))
        end = block(self.effects, "te_pa_type_power_end")
        self.assertIn("set_variable = { name = te_pa_g_main_good value = var:te_pa_tp_main }", end)
        self.assertIn("te_pa_type_power = { GOOD = $GOOD$ POW = $POW$ }", block(self.effects, "te_pa_hold_type"))

    def test_the_type_values(self):
        hold = block(self.values, "te_pa_type_hold_value")
        for part in ("value = var:te_pa_hh", "divide = { value = var:te_pa_hm min = 1 }",
                     "subtract = te_pa_gen_imp_share"):
            self.assertIn(part, hold)
        reach = block(self.values, "te_pa_type_reach_value")
        for part in ("value = te_pa_type_tariff_value", "min = { value = var:te_pa_tp_world min = 0 max = 1 }",
                     "min = te_pa_reach_adv_value"):
            self.assertIn(part, reach)
        tariff = block(self.values, "te_pa_type_tariff_value")
        self.assertIn("add = te_pa_gen_tariff_n", tariff)
        self.assertIn("multiply = te_pa_reach_tariff_step", tariff)
        self.assertIn("value = te_pa_reach_closed", tariff)

    def test_read_power_writes_the_blend(self):
        body = block(self.effects, "te_pa_read_power")
        for part in ("te_pa_bl_hold value = { value = var:te_pa_hr_hw divide = var:te_pa_hr_held",
                     "te_pa_bl_reach value = { value = var:te_pa_hr_rw divide = var:te_pa_hr_held",
                     "te_pa_bl_power value = { value = var:te_pa_hr_pw divide = var:te_pa_hr_held",
                     "set_variable = { name = te_pa_power value = { value = var:te_pa_bl_power add = te_pa_dat_power_add"):
            self.assertIn(part, body)
        # the blend is read before the sums are dropped, and written after the main output's parts
        self.assertLess(body.index("te_pa_bl_power value"), body.index("te_pa_hold_read_drop = yes"))
        self.assertLess(body.index("name = te_pa_power value = te_pa_power_value"), body.index("var:te_pa_blend ?= 1"))
        self.assertIn("te_pa_drop = { VAR = te_pa_hr_pw }", block(self.effects, "te_pa_hold_read_drop"))

    def test_the_model(self):
        # one type: the old Hold x Reach
        one = blend([(40, 100, 0.2, 0.5)])
        self.assertAlmostEqual(one["power"], 0.4 * 0.8 * 0.5)
        # the owner's example: 500 levels of a local good's type (Reach 1) and 400 of a traded one; the main type no
        # longer matters, and more levels of the traded type move Power toward its own reading, never past either
        base = blend([(500, 550, 0.0, 1.0), (400, 800, 0.1, 0.3)])
        more = blend([(500, 550, 0.0, 1.0), (650, 800, 0.1, 0.3)])
        local_only = blend([(500, 550, 0.0, 1.0)])["power"]
        traded_only = blend([(650, 800, 0.1, 0.3)])["power"]
        self.assertGreater(base["power"], 0)
        self.assertLessEqual(min(local_only, traded_only), more["power"])
        self.assertLessEqual(more["power"], max(local_only, traded_only))
        self.assertEqual(blend([])["power"], 0.0)


class DominanceEaseTest(unittest.TestCase):
    """P1's option (a) (the owner, 2026-12-04: "this is a good idea too - they have achieved their goal so will attempt
    to improve their condition in other ways"): while a firm holds a cartel, Dominance's pressure times one less the
    cartel's strength over its ceiling, at least 0."""

    @staticmethod
    def factor(strength, ceiling, ease=1.0):
        if strength <= 0:
            return 1.0
        f = 1 - (strength / ceiling) * ease if ceiling > 0 else 1 - ease
        return min(1.0, max(0.0, f))

    def test_the_value_is_the_model(self):
        goals = parse("common/script_values/te_pa_goals_values.txt")
        self.assertEqual(goals["te_pa_p_dom_cartel_ease"][1], "1")
        body = block(read("common/script_values/te_pa_goals_values.txt"), "te_pa_p_dom_cartel_factor")
        self.assertIn("limit = { te_pa_v_cartel > 0 }", body)
        self.assertIn("limit = { te_pa_cartel_ceiling_value > 0 }", body)
        self.assertRegex(body, r"subtract = \{\s*value = te_pa_v_cartel\s*divide = te_pa_cartel_ceiling_value\s*"
                               r"multiply = te_pa_p_dom_cartel_ease\s*\}")
        self.assertIn("min = 0", body)
        self.assertIn("max = 1", body)
        dom = list(items(goals["te_pa_p_dominance_value"][1]))
        keys = [k for k, _ in dom]
        self.assertLess(keys.index("add"), keys.index("multiply"))
        self.assertEqual(next(v for k, v in dom if k == "multiply"), "te_pa_p_dom_cartel_factor")
        # then a Public Utility designation's (the firm liabilities of 2026-12-08)
        self.assertEqual([v for k, v in dom if k == "multiply"], ["te_pa_p_dom_cartel_factor", "te_pa_pv_util_dom_value"])
        self.assertLess(keys.index("multiply"), keys.index("if"))
        # the plain sentence on the goal's hover on the firm's page (the goal's concept is at the 500 characters the
        # long-tooltip audit allows)
        hover = next(ln for ln in read("localization/english/te_miscellaneous_l_english.yml").split("\n")
                     if ln.startswith(" te_pa_aw_goal_5_tt:"))
        self.assertIn("When its [Concept('concept_te_pa_cartel','cartel')] stands at its "
                      "[Concept('concept_te_pa_ceiling','ceiling')], the firm turns from Dominance to its other goals.",
                      hover)

    def test_the_factor(self):
        self.assertEqual(self.factor(0, 60), 1)
        self.assertEqual(self.factor(60, 60), 0)
        self.assertEqual(self.factor(75, 60), 0)  # above a ceiling that fell
        self.assertAlmostEqual(self.factor(30, 60), 0.5)
        self.assertEqual(self.factor(10, 0), 0)  # no ceiling at all

    def test_the_held_goal_damps_a_flip_back(self):
        """A firm leaves Dominance when its weighted pressure plus the held goal's 15 falls under the best other goal's,
        and comes back only when it passes the other's plus 15: a band of 30 points of weighted pressure, which the
        two goals' chances (±5 each) can't cross. Off Dominance its cartel keeps paying its upkeep and buying points
        (second in te_pa_strength_buy_order), so it only climbs further into the band."""
        held, chance = 15, 5
        for pw in (80, 100, 115, 145):
            for other in (40, 60, 75):
                with self.subTest(dominance=pw, other=other):
                    leave = 1 - (other - held) / pw   # strength over ceiling past which it leaves Dominance
                    back = 1 - (other + held) / pw    # under which it comes back
                    self.assertGreater(leave - back, 2 * chance / pw)
                    self.assertAlmostEqual((leave - back) * pw, 2 * held)
        buy = block(read("common/scripted_effects/te_pa_strength_effects.txt"), "te_pa_strength_buy_order")
        for goal in ("4", "6", "7"):
            branch = buy[buy.index(f"var:te_pa_goal ?= {goal}"):]
            branch = branch[:branch.index("}\n\telse")]
            self.assertIn("te_pa_strength_buy = { H = cartel N = $N$ }", branch)


class ReadersTest(unittest.TestCase):
    """§ 6.2: Market Power replaces the share wherever the share stood for power over a market."""

    def assert_power(self, what: str, node):
        read_ = reaches(node)
        self.assertIn("te_pa_v_power", read_, f"{what} reads no Market Power")
        self.assertNotIn("te_pa_v_share", read_, f"{what} still reads the share")

    def test_share_no_longer_decides_power(self):
        defs = definitions()
        for name in ("te_pa_p_dominance_value", "te_pa_cartel_ceiling_value", "te_pa_sa_ai_target",
                     "te_pa_bd_power_value", "te_pa_can_form_cartel", "te_pa_can_expand"):
            with self.subTest(reader=name):
                self.assert_power(name, defs[name])
        # te_pa_cartel_threshold_value is the line: every test against it in the trust's triggers reads power.
        triggers = read("common/scripted_triggers/te_pa_trust_triggers.txt")
        lines = re.findall(r"^\s*(\S+) [<>]=? te_pa_cartel_(?:threshold|form_line)_value", triggers, re.M)
        self.assertGreaterEqual(len(lines), 2)
        self.assertEqual(set(lines), {"te_pa_v_power"})
        # The cartel's end test, in its quarter.
        quarter = block(read(TRUST_EFFECTS), "te_pa_cartel_quarter")
        self.assertEqual(re.findall(r"(\S+) < te_pa_cartel_end_value", quarter), ["te_pa_v_power"])
        # The threshold notice: its line and the size its ledger line carries.
        notices = block(read(CORE_EFFECTS), "te_pa_notices")
        self.assertIn("te_pa_v_power >= te_pa_gen_big_share", notices)
        self.assertIn("save_scope_value_as = { name = te_pa_l_size value = te_pa_v_power }", notices)
        self.assertNotIn("te_pa_share", notices)
        # Reason 51 carries the firm's Market Power.
        reason = block(read(GOALS_EFFECTS), "te_pa_reason_write")
        at = reason.index("name = te_pa_reason value = 51")
        self.assertIn("set_variable = { name = te_pa_reason_val value = te_pa_v_power }", reason[at:at + 200])
        self.assertIn("te_pa_p_dom_rival > te_pa_p_dom_power", reason)
        # Dominance's pressure is Market Power x te_pa_p_dom_scale (100: test_private_actors.py pins it).
        dom = list(items(parse("common/script_values/te_pa_goals_values.txt")["te_pa_p_dom_power"][1]))
        self.assertEqual(dom, [("value", "te_pa_v_power"), ("multiply", "te_pa_p_dom_scale")])
        # The antitrust laws' big and small firm (the notice's line) read it too.
        for name in ("big", "small"):
            with self.subTest(condition=name):
                self.assertIn("te_pa_v_power", cfg.CONDITIONS[name])
                self.assertNotIn("te_pa_share", cfg.CONDITIONS[name])
        # No hand-written reader of the share is left but Market Power's fallback and the firm_share self-check,
        # which tests the share's own reading.
        allowed = {"te_pa_v_power", "te_pa_debug_share"}
        for path in sorted((ROOT / "common").rglob("te_pa_*.txt")):
            if "_gen_" in path.name:
                continue
            text = path.read_text(encoding="utf-8-sig")
            for m in re.finditer(r"\bte_pa_v_share\b", text):
                if re.match(r"te_pa_v_share = \{", text[m.start():]) and text[m.start() - 1] == "\n":
                    continue  # its definition
                with self.subTest(file=path.name, reader=_owner(text, m.start())):
                    self.assertIn(_owner(text, m.start()), allowed)

    def test_the_row_carries_the_seam(self):
        sync = block(read(CORE_EFFECTS), "te_pa_row_sync")
        for var, row in SEAM.items():
            with self.subTest(field=row):
                self.assertIn(f"te_pa_copy_from = {{ FIRM = te_pa_sync_firm FROM = {var} TO = {row} }}", sync)


def _owner(text: str, at: int) -> str:
    """The top-level block a position sits in."""
    m = None
    for m in re.finditer(r"^(\w+) = \{", text[:at], re.M):
        pass
    return m.group(1) if m else ""


class WorldCachesTest(unittest.TestCase):
    """The world's production of each good a sector makes, and how many times richer the world is than in 1836."""

    def test_the_yearly_pulse_writes_the_world_caches(self):
        on_actions = parse(ON_ACTIONS)
        effect = dict(items(on_actions["te_pa_yearly_on_action"][1]))["effect"]
        keys = [k for k, _ in items(effect)]
        self.assertIn("te_pa_gen_world_prod_cache", keys)
        written = [dict(items(v))["name"] for k, v in items(effect) if k == "set_global_variable"]
        self.assertIn("te_pa_world_factor", written)
        self.assertIn("te_pa_world_cached", written)
        factor = next(dict(items(v)) for k, v in items(effect)
                      if k == "set_global_variable" and dict(items(v))["name"] == "te_pa_world_factor")
        self.assertEqual(factor["value"], "te_pa_world_factor_now")
        # The first monthly pulse with the rule on fills both once, as it does the technology cache: a latch on the
        # version, so a mod update that adds a good refills it too.
        monthly = block(read(CORE_EFFECTS), "te_pa_monthly")
        m = re.search(r"limit = \{ te_pa_gen_ver_stale_global = \{ VAR = te_pa_world_cached \} \}", monthly)
        self.assertIsNotNone(m)
        latch = inner(monthly, monthly.rfind("if = {", 0, m.start()))
        self.assertIn("te_pa_gen_world_prod_cache = yes", latch)
        self.assertIn("set_global_variable = { name = te_pa_world_factor value = te_pa_world_factor_now }", latch)
        self.assertIn("set_global_variable = { name = te_pa_world_cached value = te_pa_gen_version }", latch)
        self.assertLess(monthly.index("te_pa_world_cached"), monthly.index("every_company"),
                        "the caches are filled before any firm's turn reads them")

    def test_the_cache_writes_every_good_read(self):
        cache = block(read(gen.EFFECTS_OUT), "te_pa_gen_world_prod_cache")
        goods = plan().reach_goods()
        written = re.findall(r"set_global_variable = \{ name = te_pa_wp_(\w+) value = ", cache)
        self.assertEqual(written, goods)
        for g in goods:
            self.assertIn(f"name = te_pa_wp_{g} value = {{ value = 0 every_market = {{ mg:{g} ?= "
                          "{ add = market_goods_production } } }", cache)

    def test_the_world_factor(self):
        values = parse(CORE_VALUES)
        ops = list(items(values["te_pa_world_factor_now"][1]))
        self.assertEqual(ops[0], ("value", "1"))
        branch = dict(items(dict(ops)["if"]))
        self.assertIn("global_gdp_script_value", str(branch["limit"]))
        self.assertEqual(branch["value"], "global_gdp_script_value")
        self.assertEqual(dict(items(branch["divide"]))["value"], "gm_world_gdp_1836")
        self.assertIn(("min", "te_pa_world_factor_min"), ops)


class SelfChecksTest(unittest.TestCase):
    def test_power_parts_and_firm_hq(self):
        debug = read(DEBUG_EFFECTS)
        power = block(debug, "te_pa_debug_power")
        self.assertIn("exists = scope:te_pa_hq", power)
        for word in ("own=", "market=", "tariff=", "world=", "advantage=", "raw_advantage="):
            self.assertIn(word, power)
        # P1 of the 2026-12-03 play-test notes: Hold by type. Re-armed (a new once-a-game marker); over_market counts the
        # types held to the market's levels (for the record: levels abroad pass them by right), and the verdict reads
        # whether a count held to the market ever passed it (held_over) and whether the country's sum read back
        # (sum_low).
        self.assertIn("NOT = { has_global_variable = te_pa_sc_pw2_done }", power)
        self.assertNotIn("te_pa_sc_pw_done ", power)
        for word in ("held=", "over_market=", "shared=", "held_over=", "sum_low="):
            self.assertIn(word, power)
        # The review of #2337: the counter is the second version's own, so a save part-way through the first sample
        # starts afresh; a type shared out whose count did not fall is BROKEN (share_flat).
        self.assertNotRegex(power, r"te_pa_sc_pw_n\b")
        self.assertIn("limit = { NOT = { has_global_variable = te_pa_sc_pw2_n } }", power)
        ok = power[power.index("limit = {", power.index("global_var:te_pa_sc_pw2_n >= te_pa_sc_sample")):
                   power.index("TE_SELF_CHECK OK power_parts")]
        self.assertIn("global_var:te_pa_sc_pw_held_over <= 0", ok)
        self.assertIn("global_var:te_pa_sc_pw_sum_low <= 0", ok)
        self.assertIn("global_var:te_pa_sc_pw_flat <= 0", ok)
        self.assertIn("change_global_variable = { name = te_pa_sc_pw_flat add = var:te_pa_hold_share_flat }", power)
        self.assertIn("share_flat=", power)
        self.assertNotIn("te_pa_sc_pw_over <= 0", ok)
        self.assertIn("change_global_variable = { name = te_pa_sc_pw_over add = var:te_pa_hold_capped }", power)
        self.assertIn("limit = { te_pa_v_held_levels > te_pa_sc_pw_held_cap }", power)
        self.assertIn("TE_SELF_CHECK OK power_parts", power)
        self.assertIn("TE_SELF_CHECK BROKEN power_parts", power)
        self.assertIn("te_pa_debug_power = yes", block(read(CORE_EFFECTS), "te_pa_read_power"))
        seat = block(debug, "te_pa_debug_seat")
        for word in ("found=", "hq_is_seat=", "capital="):
            self.assertIn(word, seat)
        self.assertNotIn("hq_link=none", seat)
        self.assertNotIn("by_hq=", seat)
        self.assertIn("has_variable = te_pa_hq_state", seat)
        # Issue #2289: hold_in_market, the count in the market against the worldwide count, at every turn after
        # power_parts; firms that own levels of their types in a market that has some.
        inm = block(debug, "te_pa_debug_in_market")
        for cond in ("NOT = { has_global_variable = te_pa_sc_im_done }", "exists = scope:te_pa_hq",
                     "te_pa_v_own_levels >= 1", "te_pa_v_mkt_levels >= 1"):
            self.assertIn(cond, inm[:inm.index("if = {", inm.index("limit") + 5)])
        ok = inm[inm.index("limit = {", inm.index("global_var:te_pa_sc_im_n >= te_pa_sc_sample")):
                 inm.index("TE_SELF_CHECK OK hold_in_market")]
        for cond in ("global_var:te_pa_sc_im_over <= 0", "global_var:te_pa_sc_im_short <= 0",
                     "global_var:te_pa_sc_im_read >= 1"):
            self.assertIn(cond, ok)
        self.assertIn("limit = { var:te_pa_in_levels > te_pa_sc_im_in_cap }", inm)
        self.assertIn("TE_SELF_CHECK BROKEN hold_in_market", inm)
        turn = block(read(CORE_EFFECTS), "te_pa_read_power")
        self.assertLess(turn.index("te_pa_debug_power = yes"), turn.index("te_pa_debug_in_market = yes"))
        dv = parse("common/script_values/te_pa_debug_values.txt")
        self.assertEqual(dict(items(dv["te_pa_sc_im_in_cap"][1])), {"value": "te_pa_v_own_levels", "add": "0.01"})
        playtest = read(PLAYTEST)
        for name in ("power_parts", "firm_hq", "hold_in_market"):
            self.assertIn(f"| `{name}`", playtest)


if __name__ == "__main__":
    unittest.main()
