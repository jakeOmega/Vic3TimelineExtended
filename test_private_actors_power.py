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
GENERATED_POWER_VALUES = ("te_pa_gen_own_levels", "te_pa_gen_mkt_levels", "te_pa_gen_world_share",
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
        own = block(self.values, "te_pa_gen_own_levels")
        self.assertIn("exists = scope:te_pa_hq", own.split("is_company_type")[0])
        for company in NAMED_TYPES:
            with self.subTest(company=company):
                merged = [b for b in gen._names(gen._body(data.company_types, company).get("building_types"))
                          if b in data.buildings]
                self.assertTrue(merged, f"{company} has building types")
                branch = type_branch(own, company)
                self.assertIn("scope:te_pa_hq = {", branch)
                named = re.findall(r'add = "num_building_assets_of_type\((\w+)\)"', branch)
                self.assertEqual(sorted(named), sorted(merged))

    def test_every_type_counts_its_market_levels_by_the_same_types(self):
        own = block(self.values, "te_pa_gen_own_levels")
        mkt = block(self.values, "te_pa_gen_mkt_levels")
        for company, s in self.sectors.items():
            with self.subTest(company=company):
                self.assertEqual(sorted(re.findall(r"num_building_assets_of_type\((\w+)\)", type_branch(own, company))),
                                 sorted(s.buildings))
                branch = type_branch(mkt, company)
                self.assertIn("every_country = {", branch)
                self.assertIn("market = scope:te_pa_home.market", branch)
                self.assertEqual(sorted(re.findall(r"country_has_building_type_levels\(bt:(\w+)\)", branch)),
                                 sorted(s.buildings))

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
        # the last turn's headquarters state is where the lookup looks first (te_pa_hq_locate, which the turn's
        # te_pa_read_power and, since the pa7 follow-up, the cartel's quarter call)
        locate = block(read(CORE_EFFECTS), "te_pa_hq_locate")
        self.assertIn("var:te_pa_hq_state = { save_scope_as = te_pa_hq_seat }", locate)
        self.assertNotIn("var:te_pa_seat = { save_scope_as = te_pa_hq_seat }", locate)
        self.assertIn("te_pa_hq_locate = yes", block(read(CORE_EFFECTS), "te_pa_read_power"))
        # the row carries the headquarters' state
        sync = block(read(CORE_EFFECTS), "te_pa_row_sync")
        self.assertIn("te_pa_copy_scope = { FIRM = te_pa_sync_firm FROM = te_pa_hq_state TO = te_pa_r_hq_state }", sync)
        # the turn reads the headquarters before the seat
        turn = block(read(CORE_EFFECTS), "te_pa_turn")
        self.assertLess(turn.index("te_pa_gen_assess = yes"), turn.index("te_pa_read_power = yes"))
        self.assertLess(turn.index("te_pa_read_position = yes"), turn.index("te_pa_read_power = yes"))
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
        order = ["te_pa_own_levels", "te_pa_mkt_levels", "te_pa_imp_share", "te_pa_hold", "te_pa_reach_tariff",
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
        # Hold: own over market levels, at most 1, times one minus the import share.
        ratio = self.ops("te_pa_hold_own_ratio")
        self.assertEqual(ratio[0], ("value", "te_pa_v_own_levels"))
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
        self.assertEqual(tariff[:2], [("value", "te_pa_v_out_tariff"), ("multiply", "te_pa_reach_tariff_step")])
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
        self.assertIn("set_variable = { name = te_pa_own_levels value = te_pa_gen_own_levels }", found)
        rest = self.read_power[m.start() + len(found):]
        fallback = inner(rest, rest.index("else = {"))
        self.assertIn("set_variable = { name = te_pa_own_levels value = te_pa_v_levels }", fallback)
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
        local = {s.output for s in plan().sectors if s.output_local}
        self.assertTrue(local)
        self.assertFalse(local & set(goods))
        for name, opening, guard in (("te_pa_gen_imp_share", "value = 0", "mg:{g} ?= {{"),
                                     ("te_pa_gen_world_share", "value = 0", "mg:{g} ?= {{"),
                                     ("te_pa_gen_export_adv", "value = -1", "sg:{g} ?= {{")):
            body = block(values, name)
            with self.subTest(value=name):
                self.assertTrue(body.strip().startswith(opening), body[:80])
                named = set(re.findall(r"var:te_pa_g_out_good \?= (\d+)", body))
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
        self.assertEqual(set(local) | set(plan().reach_goods()), {s.output for s in plan().sectors if s.output})
        body = block(values, "te_pa_gen_reach_local")
        self.assertTrue(body.strip().startswith("value = 0"))
        named = set(re.findall(r"var:te_pa_g_out_good \?= (\d+) \} value = 1", body))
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
        lines = re.findall(r"^\s*(\S+) [<>]=? te_pa_cartel_threshold_value", triggers, re.M)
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
        self.assertIn("TE_SELF_CHECK OK power_parts", power)
        self.assertIn("TE_SELF_CHECK BROKEN power_parts", power)
        self.assertIn("te_pa_debug_power = yes", block(read(CORE_EFFECTS), "te_pa_read_power"))
        seat = block(debug, "te_pa_debug_seat")
        for word in ("found=", "hq_is_seat=", "capital="):
            self.assertIn(word, seat)
        self.assertNotIn("hq_link=none", seat)
        self.assertNotIn("by_hq=", seat)
        self.assertIn("has_variable = te_pa_hq_state", seat)
        playtest = read(PLAYTEST)
        for name in ("power_parts", "firm_hq"):
            self.assertIn(f"| `{name}`", playtest)


if __name__ == "__main__":
    unittest.main()
