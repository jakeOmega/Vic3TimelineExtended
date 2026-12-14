"""Private Actors chassis S1 and S2: the actor's kind, the Funds rate by kind, a movement actor's readings, its walks,
its turn and quarter, and its rows.

The chassis design, docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md §§ 7.1 to 7.6 and 8 (S1, S2). What is
pinned:

- the kind: te_pa_is_ma is `var:te_pa_kind ?= 2` and the only reader of te_pa_kind, so a firm (the field unset) reads
  as no movement actor and no firm's record changes;
- the dispatcher: te_pa_funds_year takes te_pa_ma_dues_year on a movement actor and te_pa_funds_year_firm otherwise,
  and nothing else (the in-game equivalence probe read the firm's path equal to the old text for every firm, 2026-12-01,
  so S2 deleted the old text's copy);
- dues: support x the country's GDP x te_pa_ma_dues_share, halved while suppressed, with no cap on the result. The
  owner's bound (2026-12-01): new money "as long is it is small relative to the pops total income". No script reads the
  pops' income, so the bound is held here against the wage bills one game's saves measured
  (scripts/analysis/econ_series_c480d386.json): a tenth's support takes 0.025% of GDP a year, all of it 0.25%, and
  even at the least wage share measured all of it takes under 5% of the pops' wages;
- a quarter's dues: a quarter of the year's (through the dispatcher), held to the room under the cap, never below 0;
- the condition: 1 at a fifth's rise in support since the last turn, -1 under 3% and falling, 0 otherwise and 0 with
  no last support held; the last support read only through its guarded value;
- the debug switch is 0 on main, and the sizes are named numbers;
- S2's walks: beside each of the chassis's company walks (the turn's countdown, the quarter, the rows' rebuild, the
  teardown) a walk over the country's political movements comes after it, and calls the movement actor's own turn and
  quarter where the firm's calls its own;
- the turn writes the record fields a firm's turn writes, from the movement's readings, and calls no firm's reading;
  the quarter credits dues as income (new money, no pool), and writes Connections and Standing as te_pa_accrue does;
- the rows: a movement actor's row sits on te_pa_ma_rows, never te_pa_rows; the sync copies a firm's figures under
  te_pa_is_ma = no and a movement actor's in its own branch, with its dues; the sweep and the teardown take both lists;
  the year's dues are tallied on a movement actor's record alone.

Run: .venv/bin/python -m pytest test_pa_movement_actor.py -q
"""

import json
import re
import statistics
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
MA_VALUES = "common/script_values/te_pa_ma_values.txt"
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
PV_VALUES = "common/script_values/te_pa_pv_values.txt"
CORE_TRIGGERS = "common/scripted_triggers/te_pa_core_triggers.txt"
DESIGN = "docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md"
PLAYTEST = "docs/testing/private-actors-playtest.md"
SERIES = "scripts/analysis/econ_series_c480d386.json"
MA_EFFECTS = "common/scripted_effects/te_pa_ma_effects.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
FAVOR_EFFECTS = "common/scripted_effects/te_pa_favor_effects.txt"
GEN_EFFECTS = "common/scripted_effects/te_pa_gen_effects.txt"
GEN_VALUES = "common/script_values/te_pa_gen_values.txt"


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse(rel) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + text(rel) + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (op, value) in part.items():
                yield key, op, value


def block(rel: str, name: str) -> str:
    """The body of the top-level `name = { ... }` block in the file `rel`, comments stripped."""
    source = text(rel)
    m = re.search(rf"^{re.escape(name)} = \{{", source, re.M)
    assert m, f"no {name} in {rel}"
    depth, i = 0, m.end() - 1
    while True:
        depth += {"{": 1, "}": -1}.get(source[i], 0)
        if depth == 0:
            return "\n".join(line.split("#", 1)[0] for line in source[m.end():i].splitlines())
        i += 1


def sub_block(body: str, opener: str, nth: int = 1) -> str:
    """The inside of the nth `opener {` ... `}` in body (opener like 'every_political_movement =')."""
    at = -1
    for _ in range(nth):
        at = body.index(opener, at + 1)
    i = body.index("{", at)
    depth, j = 0, i
    while True:
        depth += {"{": 1, "}": -1}.get(body[j], 0)
        if depth == 0:
            return body[i + 1:j]
        j += 1


def lines(body: str) -> list:
    return [ln.strip() for ln in body.splitlines() if ln.strip()]


def mask(source: str) -> str:
    return re.sub(r'"[^"\n]*"|#[^\n]*', lambda m: " " * len(m.group(0)), source)


class Eval:
    """A script value of the forms te_pa_ma_values.txt uses: value / add / multiply / min / max with a number, a named
    value or a reading from `env`, and if / else_if / else whose limits are comparisons of such, a trigger read from
    `env`, or an `owner = { add = X }` block read as `owner.X`."""

    def __init__(self, values: dict, env: dict):
        self.values, self.env = values, env

    def num(self, word) -> float:
        if isinstance(word, (dict, list)):
            return self.block(word)
        if re.fullmatch(r"-?\d+(\.\d+)?", word):
            return float(word)
        if word in self.env:
            return float(self.env[word])
        assert word in self.values, f"unmodeled reading {word}"
        return self.value(word)

    def value(self, name: str) -> float:
        _op, body = self.values[name]
        return self.num(body)

    def holds(self, limit) -> bool:
        for key, op, v in items(limit):
            if key == "has_variable":
                # a variable on the movement, read from env as "has_variable:<name>" (unset unless the test sets it)
                ok = bool(self.env.get("has_variable:" + v, False))
            elif v in ("yes", "no"):
                ok = bool(self.env[key]) == (v == "yes")
            else:
                a, b = self.num(key), self.num(v)
                ok = {">": a > b, ">=": a >= b, "<": a < b, "<=": a <= b, "=": a == b}[op]
            if not ok:
                return False
        return True

    def block(self, body, out: float = 0.0) -> float:
        taken = False
        for key, _op, v in items(body):
            if key == "limit":
                continue
            if key == "value":
                out = self.num(v)
            elif key == "add":
                out += self.num(v)
            elif key == "multiply":
                out *= self.num(v)
            elif key == "min":
                out = max(out, self.num(v))
            elif key == "max":
                out = min(out, self.num(v))
            elif key == "owner":
                for k2, _o2, v2 in items(v):
                    assert k2 == "add", k2
                    out += float(self.env["owner." + v2])
            elif key == "if":
                taken = self.holds(get(v, "limit"))
                if taken:
                    out = self.block(v, out)
            elif key == "else_if":
                if not taken and self.holds(get(v, "limit")):
                    taken = True
                    out = self.block(v, out)
            elif key == "else":
                if not taken:
                    out = self.block(v, out)
            else:
                raise AssertionError(f"unmodeled key {key}")
        return out


def get(node, key):
    """The value of a block's first `key = ...`."""
    return next(v for k, _o, v in items(node) if k == key)


def wage_shares() -> list:
    """The pops' wage bill a year over GDP, at each reading of the one game's saves (France, Britain, China)."""
    d = json.loads((ROOT / SERIES).read_text())
    out = []
    for tag in ("FRA", "GBR", "CHI"):
        for p in d["series"][tag]["points"]:
            s = p["slice"]
            gdp = d["gdp_yearly"].get(tag, {}).get(p["date"].split(".")[0])
            if gdp and s.get("wage_per_worker"):
                out.append(s["wage_per_worker"] * s["employed"] * 52 / gdp)
    return out


class KindTest(unittest.TestCase):
    def test_the_kind_is_read_by_one_trigger_as_2(self):
        body = parse(CORE_TRIGGERS)["te_pa_is_ma"][1]
        self.assertEqual(list(items(body)), [("var:te_pa_kind", "?=", "2")])

    def test_nothing_else_reads_the_kind(self):
        readers = []
        for folder in ("common", "events", "gui"):
            for path in sorted((ROOT / folder).rglob("*")):
                if path.suffix not in (".txt", ".gui") or not path.is_file():
                    continue
                source = mask(path.read_text(encoding="utf-8-sig", errors="replace"))
                for m in re.finditer(r"\bte_pa_kind\b", source):
                    line = source[source.rfind("\n", 0, m.start()) + 1:source.find("\n", m.end())]
                    if re.search(r"set_variable\s*=\s*\{\s*name\s*=\s*te_pa_kind\b", line):
                        continue
                    # The chassis S4's mirror (te_pa_gen_ma_*, private_actors_config.MA_MIRROR_FIELDS) copies the kind
                    # as data, with every other lasting field, and counts it among them: no test of it.
                    if path.name.startswith("te_pa_gen_") and re.search(
                            r"te_pa_mam_kind_\$MV\$|remove_variable = te_pa_kind \}|has_variable = te_pa_kind \} add = 1",
                            line):
                        continue
                    readers.append(f"{path.relative_to(ROOT)}: {line.strip()}")
        # Phase 1's container host adds the one other reader: te_pa_is_ca, kind 3 (docs/superpowers/plans/
        # 2026-12-09-pa-container-host.md).
        self.assertEqual(readers, ["common/scripted_triggers/te_pa_core_triggers.txt: var:te_pa_kind ?= 2",
                                   "common/scripted_triggers/te_pa_core_triggers.txt: var:te_pa_kind ?= 3"])


class DispatcherTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = parse(CORE_VALUES)

    def test_the_rate_dispatches_by_kind_and_does_nothing_else(self):
        body = self.core["te_pa_funds_year"][1]
        self.assertEqual(list(items(body)), [
            ("if", "=", {"limit": ("=", {"te_pa_is_ma": ("=", "yes")}), "value": ("=", "te_pa_ma_dues_year")}),
            # Phase 1's container host: a container actor's income by its type, before the firm's else
            ("else_if", "=", {"limit": ("=", {"te_pa_is_ca": ("=", "yes")}), "value": ("=", "te_pa_ca_income_year")}),
            ("else", "=", {"value": ("=", "te_pa_funds_year_firm")}),
        ])

    def test_nothing_but_the_dispatcher_reads_the_firms_rate(self):
        """Every reader of a year's accrual reads te_pa_funds_year, so a movement actor's goes through the dispatcher;
        and the probe's copy of the old text is gone (S2, after the in-game probe read diff=0)."""
        uses = {"te_pa_funds_year_firm": [], "te_pa_funds_year_old": []}
        for folder in ("common", "events", "gui"):
            for path in sorted((ROOT / folder).rglob("*")):
                if path.suffix not in (".txt", ".gui") or not path.is_file():
                    continue
                source = mask(path.read_text(encoding="utf-8-sig", errors="replace"))
                for name in uses:
                    for m in re.finditer(r"\b" + name + r"\b", source):
                        uses[name].append(path.name)
        self.assertEqual(sorted(uses["te_pa_funds_year_firm"]), ["te_pa_core_values.txt"] * 2,
                         "its definition and the dispatcher's else")
        self.assertEqual(uses["te_pa_funds_year_old"], [], "deleted once the TE_EQ probe read diff=0 (item 432)")


class DuesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parse(MA_VALUES)
        cls.values.update({k: v for k, v in parse(CORE_VALUES).items() if k not in cls.values})
        cls.values.update({k: v for k, v in parse(PV_VALUES).items() if k not in cls.values})

    def dues(self, support: float, gdp: float, suppressed: bool = False, org_halved: bool = False,
             excl: bool = False) -> float:
        env = {"this.political_movement_support": support, "owner.gdp": gdp, "is_being_suppressed": suppressed,
               "te_pa_org_dues_halved": org_halved, "has_variable:te_pa_pv_excl": excl}
        return Eval(self.values, env).value("te_pa_ma_dues_year")

    def test_the_sizes_are_named_numbers(self):
        self.assertEqual(self.values["te_pa_ma_dues_share"], ("=", "0.0025"))
        self.assertEqual(self.values["te_pa_ma_dues_suppressed"], ("=", "0.5"))
        self.assertEqual(self.values["te_pa_ma_grow_share"], ("=", "0.2"))
        self.assertEqual(self.values["te_pa_ma_weak_support"], ("=", "0.03"))
        self.assertEqual(self.values["te_pa_ma_debug_on"], ("=", "0"), "the debug host is off on main")

    def test_dues_are_support_times_gdp_times_the_share_halved_while_suppressed(self):
        gdp = 100_000_000
        self.assertAlmostEqual(self.dues(0.1, gdp) / gdp, 0.00025)
        self.assertAlmostEqual(self.dues(1.0, gdp) / gdp, 0.0025)
        self.assertAlmostEqual(self.dues(0.1, gdp, suppressed=True) / gdp, 0.000125)
        # Organizations A1a (§ 21.15): banned, Underground or Armed halves them too, one factor, never stacked
        self.assertAlmostEqual(self.dues(0.1, gdp, org_halved=True) / gdp, 0.000125)
        # Exclusive Representation (2026-12-09): everyone its group counts pays it, x1.5
        self.assertAlmostEqual(self.dues(0.1, gdp, excl=True) / gdp, 0.000375)
        self.assertAlmostEqual(self.dues(0.1, gdp, suppressed=True, org_halved=True) / gdp, 0.000125)
        self.assertEqual(self.dues(0.0, gdp), 0)
        self.assertEqual(self.dues(0.3, 0), 0, "no country GDP, no dues")

    def test_no_cap_stands_on_the_result(self):
        """The owner's bound is on the constant: dues grow with support and GDP, and nothing holds them below."""
        body = self.values["te_pa_ma_dues_year"][1]
        self.assertNotIn("max", [k for k, _o, _v in items(body)])
        self.assertEqual([(k, v) for k, _o, v in items(body) if k in ("value", "multiply")][:3],
                         [("value", "te_pa_ma_support_value"), ("multiply", "te_pa_ma_home_gdp"),
                          ("multiply", "te_pa_ma_dues_share")])
        self.assertEqual(self.values["te_pa_ma_support_value"][1], {"value": ("=", "this.political_movement_support")})

    def test_dues_are_small_beside_the_pops_wages(self):
        """The owner's bound: small relative to the pops' total income. Their wages alone, as one game's saves measured
        them (55 readings of France, Britain and China, 1867 to 2045), against a year's dues: at the least wage share
        all the support takes under 5% of the wages and a tenth under 0.5%; at the median, under 1.5% and 0.15%."""
        shares = wage_shares()
        self.assertEqual(len(shares), 55)
        least, median = min(shares), statistics.median(shares)
        self.assertAlmostEqual(least, 0.062, places=3)
        self.assertAlmostEqual(median, 0.199, places=3)
        gdp = 1.0
        for support, at_least, at_median in ((1.0, 0.05, 0.015), (0.1, 0.005, 0.0015)):
            with self.subTest(support=support):
                self.assertLess(self.dues(support, gdp) / (least * gdp), at_least)
                self.assertLess(self.dues(support, gdp) / (median * gdp), at_median)

    def test_the_shares_are_stated_where_the_owner_will_read_them(self):
        for rel in (MA_VALUES, DESIGN):
            source = text(rel)
            with self.subTest(file=rel):
                self.assertIn("small relative to the pops total income", source)
                self.assertRegex(source, r"0\.025%")
                self.assertRegex(source, r"0\.25%")

    def test_a_quarters_dues_are_held_to_the_room_under_the_cap(self):
        body = self.values["te_pa_ma_dues_quarter"][1]
        self.assertEqual(list(items(body)), [("value", "=", "te_pa_funds_quarter"), ("max", "=", "te_pa_funds_room"),
                                             ("min", "=", "0")])

    def test_the_home_gdp_is_the_owners(self):
        env = {"owner.gdp": 12345.0}
        self.assertEqual(Eval(self.values, env).value("te_pa_ma_home_gdp"), 12345.0)


class ConditionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parse(MA_VALUES)

    def cond(self, support: float, last) -> float:
        env = {"this.political_movement_support": support}
        values = dict(self.values)
        # te_pa_ma_v_sup_last reads the field only where it is held (has_variable); model it as the field or 0
        values["te_pa_ma_v_sup_last"] = ("=", repr(float(last or 0)))
        return Eval(values, env).value("te_pa_ma_cond_value")

    def test_growing_steady_and_weakening(self):
        cases = [
            (0.12, 0.10, 1),     # a fifth's rise
            (0.119, 0.10, 0),    # short of it
            (0.50, None, 0),     # no last support held: the first turn, a hand-armed record
            (0.02, 0.025, -1),   # under 3% and falling
            (0.02, 0.015, 1),    # under 3% but up by a third: growing
            (0.025, 0.025, 0),   # under 3%, not falling
            (0.04, 0.05, 0),     # falling, above 3%
        ]
        for support, last, want in cases:
            with self.subTest(support=support, last=last):
                self.assertEqual(self.cond(support, last), want)

    def test_the_last_support_is_read_only_through_its_guarded_value(self):
        body = self.values["te_pa_ma_v_sup_last"][1]
        self.assertEqual(body, {"value": ("=", "0"), "if": ("=", {
            "limit": ("=", {"has_variable": ("=", "te_pa_ma_sup_last")}), "value": ("=", "var:te_pa_ma_sup_last")})})
        reads = []
        for folder in ("common", "events", "gui"):
            for path in sorted((ROOT / folder).rglob("*")):
                if path.suffix in (".txt", ".gui") and path.is_file():
                    source = mask(path.read_text(encoding="utf-8-sig", errors="replace"))
                    reads += [path.name for _m in re.finditer(r"var:te_pa_ma_sup_last\b", source)]
        self.assertEqual(reads, ["te_pa_ma_values.txt"])


class WalkTest(unittest.TestCase):
    """§ 7.3: a sibling walk over the country's political movements after each of the chassis's company walks."""

    def test_the_turns_countdown_walks_the_movements_after_the_firms(self):
        monthly = block(CORE_EFFECTS, "te_pa_monthly")
        firms = monthly.index("te_pa_turn = yes")
        # S4: the host's walk is the first over the movements (after the firms' record walk); the countdown the second
        second = monthly.index("every_political_movement =", monthly.index("every_political_movement =") + 1)
        walk = sub_block(monthly, "every_political_movement =", 2)
        self.assertLess(firms, second)
        self.assertLess(second, monthly.index("te_pa_quarter = yes"))
        self.assertEqual(lines(walk), [
            "limit = {",
            "has_variable = te_pa_turn_in",
            "te_pa_is_ma = yes",
            "}",
            "change_variable = { name = te_pa_turn_in add = -1 }",
            "if = {",
            "limit = { var:te_pa_turn_in <= 0 }",
            "set_variable = { name = te_pa_turn_in value = te_pa_turn_months }",
            "te_pa_ma_turn = yes",
            "}",
        ])
        # the month's own two walks (the pledges' te_pa_pje_month, written in after them, walks its own)
        own = monthly[:monthly.index("te_pa_pje_refresh = { N = 1 }")]
        self.assertEqual(own.count("every_political_movement ="), 2)

    def test_the_host_walks_the_movements_after_the_firms_records_and_before_their_turns(self):
        """S4 (§ 7.4): the host's walk attaches a hosted movement with no record and suspends, with no mirror write, a
        record whose type is no longer hosted; then the country's mirrors of types not hosted are cleared."""
        monthly = block(CORE_EFFECTS, "te_pa_monthly")
        first = monthly.index("every_political_movement =")
        self.assertLess(monthly.index("te_pa_make_record = yes"), first)
        self.assertLess(first, monthly.index("te_pa_turn = yes"))
        walk = sub_block(monthly, "every_political_movement =")
        flat = " ".join(lines(walk))
        self.assertIn("AND = { NOT = { has_variable = te_pa_init } te_pa_gen_ma_hosted = yes }", flat)
        self.assertIn("AND = { has_variable = te_pa_init te_pa_is_ma = yes te_pa_gen_ma_hosted = no }", flat)
        self.assertIn("if = { limit = { has_variable = te_pa_init } te_pa_ma_suspend = { MIRROR = no } } "
                      "else = { te_pa_ma_attach = yes }", flat)
        clear = monthly.index("te_pa_gen_ma_each_type = { DO = te_pa_gen_ma_mirror_clear }")
        self.assertLess(first, clear)
        self.assertLess(clear, monthly.index("te_pa_turn = yes"))

    def test_an_uprising_hosts_no_movement_actor_while_its_war_runs(self):
        """S4's review: either side's win merges the loser's variables into the winner, so a mirror an uprising wrote
        would reach a government that won. The host's walk is the whole body of an if that skips a country holding
        the shared civil-war layer's rebel mark (te_cw_origin), and it is the only walk that makes a record."""
        monthly = block(CORE_EFFECTS, "te_pa_monthly")
        gate = monthly.index("limit = { NOT = { has_variable = te_cw_origin } }")
        guarded = sub_block(monthly[monthly.rindex("if = {", 0, gate):], "if = {")
        walk = sub_block(guarded, "every_political_movement =")
        self.assertEqual(lines(guarded), ["limit = { NOT = { has_variable = te_cw_origin } }",
                                          "every_political_movement = {", *lines(walk), "}"])
        self.assertIn("te_pa_ma_attach = yes", walk)
        self.assertEqual(monthly.count("te_pa_ma_attach = yes"), 1)
        self.assertEqual(monthly.index("every_political_movement ="), monthly.index("every_political_movement =", gate))

    def test_the_quarter_walks_the_movements_after_the_firms_and_before_the_sweep(self):
        quarter = block(CORE_EFFECTS, "te_pa_quarter")
        # the movement actors' walk (the politics quarter's own walks, written into the quarter, come before it)
        at = quarter.rindex("every_political_movement =", 0, quarter.index("te_pa_ma_quarter_one = yes"))
        self.assertLess(quarter.index("te_pa_abroad_firm_quarter = yes"), at)
        self.assertLess(at, quarter.index("te_pa_rows_sweep = yes"))
        self.assertEqual(lines(sub_block(quarter[at:], "every_political_movement =")),
                         ["limit = {", "has_variable = te_pa_init", "te_pa_is_ma = yes", "}",
                          "te_pa_ma_quarter_one = yes"])

    def test_the_rows_are_rebuilt_swept_and_torn_down_on_both_lists(self):
        check = block(CORE_EFFECTS, "te_pa_rows_check")
        self.assertIn("NOT = { has_variable_list = te_pa_ma_rows }", check)
        self.assertIn("any_political_movement = {\n\t\t\t\thas_variable = te_pa_init\n\t\t\t\tte_pa_is_ma = yes\n\t\t\t}",
                      check)
        self.assertIn("te_pa_row_sync = yes", sub_block(check, "every_political_movement ="))
        sweep = block(CORE_EFFECTS, "te_pa_rows_sweep")
        self.assertIn("variable = te_pa_ma_rows", sweep)
        self.assertIn("remove_list_variable = { name = te_pa_ma_rows target = scope:te_pa_row_dead }", sweep)
        teardown = block(CORE_EFFECTS, "te_pa_teardown")
        self.assertIn("clear_variable_list = te_pa_ma_rows", teardown)
        # the rows' walk, after the list's clearing (the modules' teardowns, written in before it, walk their own)
        teardown = teardown[teardown.index("clear_variable_list = te_pa_ma_rows"):]
        self.assertIn("remove_variable = te_pa_row", sub_block(teardown, "every_political_movement ="))
        # the records stay, as the firms' do (the rule's off pauses, on resumes)
        for kept in ("te_pa_init", "te_pa_turn_in", "te_pa_kind", "te_pa_funds"):
            self.assertNotIn(f"remove_variable = {kept}\n", sub_block(teardown, "every_political_movement =") + "\n")


class TurnTest(unittest.TestCase):
    """§§ 7.2 and 7.5: the movement actor's own turn writes the fields a firm's turn writes, from its own readings."""

    @classmethod
    def setUpClass(cls):
        cls.turn = block(MA_EFFECTS, "te_pa_ma_turn")

    def test_it_writes_the_record_fields_a_firms_turn_writes(self):
        written = set(re.findall(r"(?:set|change|clamp)_variable = \{ name = (\w+)", self.turn))
        self.assertLessEqual({"te_pa_cond", "te_pa_ma_sup_last", "te_pa_exec", "te_pa_bold_t", "te_pa_force",
                              "te_pa_patern", "te_pa_attach", "te_pa_ma_ig", "te_pa_ig_gov", "te_pa_ig_marginal",
                              "te_pa_cycle", "te_pa_seat", "te_pa_seat_fallback", "te_pa_turns"}, written)
        # no stored record field holds the movement's type (§ 7.1), and the record's kind is never rewritten
        self.assertNotIn("te_pa_g_type", self.turn)
        self.assertNotIn("te_pa_kind", self.turn)

    def test_its_readings_are_its_own_and_none_a_firms(self):
        for own in ("te_pa_ma_cond_value", "te_pa_ma_support_value", "te_pa_gen_ma_temper_bold",
                    "te_pa_gen_ma_temper_force", "te_pa_gen_ma_temper_patern", "te_pa_gen_ma_temper_attach",
                    "ordered_supporting_character", "ordered_influenced_interest_group"):
            self.assertIn(own, self.turn)
        # (the firm's position read, te_pa_cond_value, and its wage read, te_pa_gen_wage_walk, are its turn's own)
        for firms in ("te_pa_gen_assess", "te_pa_cond_value", "te_pa_read_power", "te_pa_read_temperament",
                      "te_pa_read_seat", "te_pa_gen_wage_walk", "te_pa_gen_law_pick", "te_pa_score_goals",
                      "te_pa_choose_goal", "te_pa_act", "te_pa_relief_turn", "te_pa_politics_turn", "te_pa_rv_turn",
                      "te_pa_expose_rolls", "te_pa_notices", "te_pa_debug_turn", "executive"):
            self.assertNotRegex(self.turn, rf"\b{firms}\b")

    def test_the_condition_is_read_before_the_last_support_is_written(self):
        self.assertLess(self.turn.index("name = te_pa_cond value = te_pa_ma_cond_value"),
                        self.turn.index("name = te_pa_ma_sup_last value = te_pa_ma_support_value"))
        # a support of 0 removes the field rather than storing 0 (a variable set to 0 holds no value)
        self.assertIn("te_pa_ma_support_value > 0", self.turn)
        self.assertIn("te_pa_drop = { VAR = te_pa_ma_sup_last }", self.turn)

    def test_attachment_adds_the_culture_term_as_the_firms(self):
        firm = block(CORE_EFFECTS, "te_pa_read_temperament")
        for line in ("limit = { scope:te_pa_exec_now = { culture ?= { is_primary_culture_of = scope:te_pa_home } } }",
                     "change_variable = { name = te_pa_attach add = te_pa_attach_primary }",
                     "change_variable = { name = te_pa_attach add = te_pa_attach_foreign }",
                     "clamp_variable = { name = te_pa_attach max = 1 min = -1 }"):
            with self.subTest(line=line):
                self.assertIn(line, firm)
                self.assertIn(line, self.turn)
        self.assertLess(self.turn.index("value = te_pa_gen_ma_temper_attach"), self.turn.index("te_pa_attach_primary"))

    def test_the_voice_falls_back_on_its_groups_leader(self):
        voice = self.turn.index("ordered_supporting_character")
        self.assertIn("order_by = te_pa_ma_voice_order", self.turn)
        self.assertEqual(parse(MA_VALUES)["te_pa_ma_voice_order"][1], {"value": ("=", "popularity")})
        fallback = self.turn.index("leader ?= { save_scope_as = te_pa_exec_now }")
        self.assertLess(voice, fallback)
        self.assertLess(self.turn.index("save_scope_as = te_pa_ma_ig_now"), fallback)
        # each ordered pick is a top one that logs nothing on an empty list
        self.assertEqual(self.turn.count("check_range_bounds = no"), 2)
        self.assertEqual(lines(self.turn).count("max = 1"), 2)

    def test_the_shared_steps_in_the_firms_order(self):
        order = ["te_pa_griev_fade_year = yes", "te_pa_ai_posture = yes", "te_pa_fv_turn = yes",
                 "te_pa_strength_rollover = yes", "change_variable = { name = te_pa_turns add = 1 }",
                 "te_pa_tally_year = yes", "te_pa_row_sync = yes"]
        at = [self.turn.index(step) for step in order]
        self.assertEqual(at, sorted(at))
        self.assertTrue(lines(self.turn)[-1] == "te_pa_row_sync = yes")
        # the AI government's posture reads the group's fields, so they are written first
        self.assertLess(self.turn.index("name = te_pa_ig_marginal"), self.turn.index("te_pa_ai_posture = yes"))

    def test_favors_tariff_is_the_firms_alone(self):
        fv = block(FAVOR_EFFECTS, "te_pa_fv_turn")
        # Phase 1's container host: a container actor takes no tariff either (te_pa_is_ca = no beside the firm's test)
        m = re.search(r"if = \{\s*limit = \{\s*te_pa_is_ma = no\s*te_pa_is_ca = no\s*\}((?:.|\n)*?)\n\t\}", fv)
        self.assertIsNotNone(m, "the tariff slots under te_pa_is_ma = no and te_pa_is_ca = no")
        self.assertEqual(m.group(1).count("te_pa_fv_tariff_slot"), 3)
        self.assertEqual(fv.count("te_pa_fv_tariff_slot"), 3)


class QuarterTest(unittest.TestCase):
    """§ 8, S2: dues as income, and Connections and Standing as te_pa_accrue writes them."""

    @classmethod
    def setUpClass(cls):
        cls.quarter = block(MA_EFFECTS, "te_pa_ma_quarter_one")

    def test_dues_are_the_quarters_income_from_no_pool(self):
        self.assertIn("set_variable = { name = te_pa_ret_q value = te_pa_ma_dues_quarter }", self.quarter)
        self.assertIn("te_pa_income = { AMOUNT = te_pa_v_ret_q SRC = dues }", self.quarter)
        self.assertLess(self.quarter.index("te_pa_income ="), self.quarter.index("te_pa_strength_quarter_start = yes"))
        self.assertNotIn("investment_pool", self.quarter)
        self.assertNotIn("te_pa_retain_quarter", self.quarter)

    def test_connections_are_accrued_as_the_firms(self):
        accrue = lines(block(CORE_EFFECTS, "te_pa_accrue"))
        start = accrue.index("set_variable = { name = te_pa_conn_new value = te_pa_conn_after_quarter }")
        end = accrue.index("remove_variable = te_pa_conn_new")
        conn = accrue[start:end + 1]
        mine = lines(self.quarter)
        at = mine.index(conn[0])
        self.assertEqual(mine[at:at + len(conn)], conn)

    def test_standing_drifts_to_its_anchor_with_no_terms_and_the_age_and_grievance_as_the_firms(self):
        self.assertIn("set_variable = { name = te_pa_stand_anchor_now value = te_pa_stand_anchor }", self.quarter)
        self.assertIn("set_variable = { name = te_pa_stand value = te_pa_stand_after_quarter }", self.quarter)
        self.assertNotIn("te_pa_sn_", self.quarter)  # no standing terms (the firm's, written in te_pa_accrue)
        self.assertNotIn("te_pa_favored_rival_quarter", self.quarter)
        accrue = lines(block(CORE_EFFECTS, "te_pa_accrue"))
        tail = accrue[accrue.index("change_variable = { name = te_pa_age_q add = 1 }"):]
        mine = lines(self.quarter)
        at = mine.index(tail[0])
        self.assertEqual(mine[at:at + len(tail)], tail)

    def test_the_strength_quarter_then_the_row(self):
        at = [self.quarter.index(s) for s in ("te_pa_strength_quarter_start = yes", "te_pa_strength_buy_quarter = yes",
                                             "te_pa_row_sync = yes")]
        self.assertEqual(at, sorted(at))
        self.assertTrue(lines(self.quarter)[-1] == "te_pa_row_sync = yes")


class RowsTest(unittest.TestCase):
    """§ 7.6: a movement actor's row sits on its own list, and the sync copies a firm's figures for a firm alone."""

    @classmethod
    def setUpClass(cls):
        cls.make = block(CORE_EFFECTS, "te_pa_row_make")
        cls.sync = block(CORE_EFFECTS, "te_pa_row_sync")

    def test_the_list_is_the_kind(self):
        m = re.search(r"if = \{\s*limit = \{ te_pa_is_ma = yes \}\s*(.*?)\n\t\t\}\s*"
                      r"else_if = \{\s*limit = \{ te_pa_is_ca = yes \}\s*(.*?)\n\t\t\}\s*else = \{\s*(.*?)\n\t\t\}",
                      self.make, re.S)
        self.assertIsNotNone(m)
        self.assertIn("add_to_variable_list = { name = te_pa_ma_rows target = scope:te_pa_row_new }", m.group(1))
        # Phase 1's container host: a container actor's row on its own list
        self.assertIn("add_to_variable_list = { name = te_pa_ca_rows target = scope:te_pa_row_new }", m.group(2))
        self.assertIn("add_to_variable_list = { name = te_pa_rows target = scope:te_pa_row_new }", m.group(3))
        self.assertEqual(self.make.count("add_to_variable_list"), 3)

    def test_a_firms_figures_are_copied_for_a_firm_alone(self):
        firm_end = self.sync.index("\n\telse = {")
        firm, movement = self.sync[:firm_end], self.sync[firm_end:]
        # Phase 1's container host: the shown figures' gate holds a container actor out too, and its row is its own
        # branch (te_pa_ca_row_copy) before the firm's
        self.assertEqual(len(re.findall(r"limit = \{\s*te_pa_is_ma = no\s*te_pa_is_ca = no\s*\}", firm)), 1)
        self.assertEqual(firm.count("limit = { te_pa_is_ma = no }"), 1)
        self.assertRegex(firm, r"if = \{\s*limit = \{ te_pa_is_ca = yes \}\s*te_pa_ca_row_copy = yes\s*\}\s*"
                               r"else_if = \{\s*limit = \{ te_pa_is_ma = no \}")
        # S4: the one movement gate is the mirror's write at the sync's end, after the movement branch
        self.assertEqual(self.sync.count("te_pa_is_ma = yes"), 1)
        mirror = self.sync.index("limit = { te_pa_is_ma = yes }")
        self.assertLess(self.sync.index("TO = te_pa_r_fv_fade"), mirror)
        self.assertIn("te_pa_gen_ma_type_do = { DO = te_pa_gen_ma_mirror_write }", self.sync[mirror:])
        # Market Power and its parts, the secret holdings' figures, the concessions, the firm holdings' trend and the
        # rivals' part: the firm's side only (§ 7.6)
        for firms in ("te_pa_rv_row_prep", "TO = te_pa_r_power", "te_pa_reg_shown", "TO = te_pa_r_cn_n",
                      "te_pa_reg_dy_shown", "TO = te_pa_r_rv_cartel", "te_pa_bd_write", "te_pa_watch_write",
                      "TO = te_pa_r_goal"):
            with self.subTest(firms=firms):
                self.assertIn(firms, firm)
                self.assertNotIn(firms, movement)
        # the movement actor's row: its dues beside its other income, and its own figures
        for mine in ("set_variable = { name = te_pa_r_firm value = scope:te_pa_sync_firm }",
                     "FROM = te_pa_inc_dues_y TO = te_pa_r_inc_dues", "FROM = te_pa_funds TO = te_pa_r_funds",
                     "FROM = te_pa_cond TO = te_pa_r_cond", "FROM = te_pa_exec TO = te_pa_r_exec",
                     "FROM = te_pa_fv TO = te_pa_r_fv"):
            with self.subTest(mine=mine):
                self.assertIn(mine, movement)
        # what precedes the gates is shared: the row made, the Funds bar's fill
        shared = self.sync[:self.sync.index("limit = { te_pa_is_ma = no }")]
        self.assertIn("te_pa_row_make = yes", shared)
        self.assertIn("name = te_pa_funds_fill value = te_pa_funds_fill_value", shared)

    def test_each_copy_the_movement_branch_repeats_stands_in_the_firms_branch_too(self):
        """The movement branch repeats 32 of the firm's copy lines (Funds, Connections, Standing, Favor and their
        years). The firm tests that hold te_pa_row_sync by a line's presence anywhere in it (test_private_actors_funds.py
        TallyTest, test_private_actors_favor.py, test_private_actors.py RowsTest and the rest) would pass with the firm's
        own line gone and the movement's left, so each line the movement branch holds, but its dues, its support, its
        group and its open acts, stands in the firm's branch too."""
        firm_end = self.sync.index("\n\telse = {")
        firm, movement = self.sync[:firm_end], self.sync[firm_end:]
        own = {"te_pa_copy_from = { FIRM = te_pa_sync_firm FROM = te_pa_inc_dues_y TO = te_pa_r_inc_dues }",
               # the chassis S3: its support at its last turn, which its page shows
               "te_pa_copy_from = { FIRM = te_pa_sync_firm FROM = te_pa_ma_sup_last TO = te_pa_r_ma_sup }",
               # playtest notes U1: the group it speaks for (a firm's ties are te_pa_ties_row's)
               "te_pa_copy_scope = { FIRM = te_pa_sync_firm FROM = te_pa_ma_ig TO = te_pa_r_ma_ig }",
               # Actionable Secrecy's follow-up: an organization's open acts, its page's Acts line
               "set_variable = { name = te_pa_r_out_acts value = scope:te_pa_sync_firm.te_pa_org_out_acts_value }",
               # nukes step 4: an organization could carry a loose-warhead plot (no firm can)
               "set_variable = { name = te_pa_r_nk_plot value = 1 }",
               "set_variable = { name = te_pa_r_nk_plot value = 0 }"}
        repeated = [ln for ln in lines(movement) if ln.startswith(("te_pa_copy_", "set_variable")) and ln not in own]
        self.assertGreater(len(repeated), 20)
        firm_lines = set(lines(firm))
        self.assertEqual([ln for ln in repeated if ln not in firm_lines], [],
                         "a copy the movement actor's row makes that the firm's branch no longer makes")

    def test_the_dues_tally_is_a_movement_actors_alone(self):
        tally = block(CORE_EFFECTS, "te_pa_tally_year")
        m = re.search(r"if = \{\s*limit = \{ te_pa_is_ma = yes \}\s*te_pa_tally_move = \{ K = inc_dues \}\s*\}", tally)
        self.assertIsNotNone(m)
        self.assertEqual(tally.count("inc_dues"), 1)

    def test_nothing_but_the_rows_script_names_the_movement_rows_yet(self):
        """In script, the rows' side names their list, S3's count (te_pa_ma_values.txt's te_pa_ma_tab_n, and beside it
        the overview's movement line, te_pa_ov_ma_*) and S4's suspend, which takes a row off it (te_pa_ma_effects.txt);
        so the Firms roster and the firms' boxes read te_pa_rows alone. In the GUI (whose names sit in expressions, which mask
        blanks), S3's te_pa_ma_* types name it, and no firm type but the window's body, which holds the movement
        actors' pages beside the firms' and picks its "choose" note by it."""
        users = set()
        for folder in ("common", "events", "gui"):
            for path in sorted((ROOT / folder).rglob("*")):
                if path.suffix in (".txt", ".gui") and path.is_file():
                    if re.search(r"\bte_pa_ma_rows\b", mask(path.read_text(encoding="utf-8-sig", errors="replace"))):
                        users.add(path.name)
        self.assertEqual(users, {"te_pa_core_effects.txt", "te_pa_ma_values.txt", "te_pa_ma_effects.txt"})
        # the GUI names it inside its expressions, which mask blanks: read it with the comments alone cut
        gui = re.sub(r"#[^\n]*", "", pa_gui(ROOT))
        named = set()
        for m in re.finditer(r"(?m)^\ttype (\w+) = ", gui):
            end = gui.find("\n\ttype ", m.end())
            if re.search(r"\bte_pa_ma_rows\b", gui[m.end():end if end > 0 else len(gui)]):
                named.add(m.group(1))
        # and the grant picker's popup (te_pa_pv_popup), which reads the shown actor's row as the window's body does,
        # and What Our Actors Want (te_pa_wants_panel), which lists the organizations pressing an aim under the firms
        # (the polish brief of 2026-12-12), and Organizations Abroad (te_pa_fb_act_popup), which lists another
        # country's organizations with Fund and Undermine (2026-12-13)
        self.assertEqual(
            {n for n in named if not n.startswith("te_pa_ma_")},
            {"te_pa_actor_popup_body", "te_pa_pv_popup", "te_pa_wants_panel", "te_pa_fb_act_popup"},
        )


LEDGER_EFFECTS = "common/scripted_effects/te_pa_ledger_effects.txt"
LEDGER_VALUES = "common/script_values/te_pa_ledger_values.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
MA_EMPTY = "Not( IsDataModelEmpty( Country.MakeScope.GetList('te_pa_ma_rows') ) )"
IS_MA = "ScriptContainer.MakeScope.ScriptValue('te_pa_l_is_ma_value')"


def gui_type(name: str) -> str:
    """The body of `type name = ...` in the Private Actors GUI library, comments stripped."""
    source = mask(pa_gui(ROOT))
    m = re.search(rf"(?m)^\ttype {re.escape(name)} = \w+ \{{", source)
    assert m, f"no type {name}"
    depth, i = 0, m.end() - 1
    while True:
        depth += {"{": 1, "}": -1}.get(source[i], 0)
        if depth == 0:
            return pa_gui(ROOT)[m.end():i]
        i += 1


class LedgerKindTest(unittest.TestCase):
    """The chassis S3 (§ 7.6): a movement actor's ledger entry carries its kind, and its turn writes its own lines."""

    def test_an_entry_by_a_movement_actor_carries_its_kind(self):
        add = block(LEDGER_EFFECTS, "te_pa_ledger_add")
        # the actor's fields are written by te_pa_ledger_actor_fields (the Year in Brief's leaders share it), called
        # inside the new entry, after its actor: a rewritten entry keeps the field its actor gave it
        call = add.index("te_pa_ledger_actor_fields = yes")
        self.assertLess(add.index("name = te_pa_l_actor value = scope:te_pa_l_actor"), call)
        self.assertLess(call, add.index("scope:te_pa_l_replace = {"))
        add = block(LEDGER_EFFECTS, "te_pa_ledger_actor_fields")
        m = re.search(r"if = \{\s*limit = \{ scope:te_pa_l_actor \?= \{ te_pa_is_ma = yes \} \}\s*"
                      r"set_variable = \{ name = te_pa_l_akind value = 2 \}\s*\}", add)
        self.assertIsNotNone(m)
        # Phase 1's container host: a container actor's entry carries kind 3 and its type, read -1 by the value
        self.assertEqual(add.count("te_pa_l_akind"), 2)
        self.assertRegex(add, r"else_if = \{\s*limit = \{ scope:te_pa_l_actor \?= \{ te_pa_is_ca = yes \} \}\s*"
                              r"set_variable = \{ name = te_pa_l_akind value = 3 \}")
        value = block(LEDGER_VALUES, "te_pa_l_is_ma_value")
        self.assertIn("if = { limit = { var:te_pa_l_akind ?= 2 } value = 1 }", value)
        self.assertIn("else_if = { limit = { var:te_pa_l_akind ?= 3 } value = -1 }", value)
        self.assertIn("value = 0", value)

    def test_the_turn_writes_weakening_and_no_line_for_a_new_voice(self):
        turn = block(MA_EFFECTS, "te_pa_ma_turn")
        weak = re.search(r"if = \{\s*limit = \{\s*te_pa_ma_cond_value < 0\s*NOT = \{ var:te_pa_cond \?= -1 \}\s*\}\s*"
                         r"te_pa_ledger_firm = \{ VERB = 343 \}\s*\}", turn)
        self.assertIsNotNone(weak)
        # read against the last turn's condition, before this turn's is written
        self.assertLess(weak.start(), turn.index("set_variable = { name = te_pa_cond value = te_pa_ma_cond_value }"))
        # The soak of 2026-12-02: a new voice writes no ledger line (344's lines were 1,399 of the 2,729 movement lines
        # the 1900 ledgers kept); the code stays reserved, with its text, and the row and the page show the voice
        self.assertNotIn("VERB = 344", turn)
        self.assertNotIn("te_pa_ma_exec_was", text(MA_EFFECTS))

    def test_a_record_new_or_restored_has_no_voice_until_its_first_turn(self):
        # S4's review: the voice is not mirrored, and attach drops it before either branch, on a restored record as on
        # a new one; the mirror's effects never name it
        attach = block(MA_EFFECTS, "te_pa_ma_attach")
        branch = attach.index("limit = { has_variable = te_pa_init }")
        for field in ("te_pa_exec",):
            with self.subTest(field=field):
                self.assertLess(attach.index(f"te_pa_drop = {{ VAR = {field} }}"), branch)
                # the read through its wrapper (A2b's review: only where a mirror of the type is held or the
                # movement carries a record's fields, te_pa_ma_mirror_read_held)
                self.assertGreater(attach.index(f"te_pa_drop = {{ VAR = {field} }}"),
                                   attach.index("te_pa_gen_ma_type_do = { DO = te_pa_ma_mirror_read_held }"))
                for name in ("te_pa_gen_ma_mirror_write", "te_pa_gen_ma_mirror_read", "te_pa_gen_ma_mirror_clear",
                             "te_pa_gen_ma_cw_restore"):
                    self.assertNotIn(field, block(GEN_EFFECTS, name))
                self.assertNotIn(field, block(GEN_VALUES, "te_pa_gen_ma_fields_set"))
        for axis in ("bold_t", "force", "patern", "attach"):
            self.assertLess(attach.index(f"set_variable = {{ name = te_pa_{axis} value = 0 }}"), branch)

    def test_each_chassis_line_has_its_text(self):
        line = block(CUSTOM_LOC, "te_pa_ledger_line")
        for verb in range(340, 345):
            with self.subTest(verb=verb):
                self.assertIn(f"trigger = {{ var:te_pa_l_verb ?= {verb} }}\n\t\tlocalization_key = "
                              f"te_pa_ledger_verb_{verb}", line)
        # the fallback stays last
        self.assertGreater(line.index("te_pa_ledger_verb_unknown"), line.index("te_pa_ledger_verb_344"))


class MovementGuiTest(unittest.TestCase):
    """The chassis S3 (§ 7.6): the movement actors' own section, list, page and ledger line, shown only while one
    exists; the firm's widgets draw no movement actor's line."""

    def test_each_section_shows_only_while_a_movement_actor_exists(self):
        for name in ("te_pa_ma_roster_panel", "te_pa_ma_actor_list"):
            with self.subTest(section=name):
                body = gui_type(name)
                self.assertIn(f'visible = "[{MA_EMPTY}]"', body)
                if name == "te_pa_ma_actor_list":
                    self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_pa_ma_rows')]\"", body)
        # S4: the tab's section draws the first five rows, and the rest while Show All is open and there are more
        roster = gui_type("te_pa_ma_roster_panel")
        self.assertIn("datamodel = \"[DataModelFirst( Country.MakeScope.GetList('te_pa_ma_rows'), '(int32)5' )]\"",
                      roster)
        self.assertIn("datamodel = \"[DataModelSkipFirst( Country.MakeScope.GetList('te_pa_ma_rows'), '(int32)5' )]\"",
                      roster)
        self.assertIn("visible = \"[And( GetVariableSystem.Exists('te_pa_ma_all_open'), GreaterThanOrEqualTo_int32( "
                      "GetDataModelSize( Country.MakeScope.GetList('te_pa_ma_rows') ), '(int32)6' ) )]\"", roster)
        self.assertIn("onclick = \"[GetVariableSystem.Toggle('te_pa_ma_all_open')]\"", roster)
        self.assertIn("'te_pa_ma_roster_show_all'", roster)
        popup = gui_type("te_pa_actor_popup_body")
        self.assertIn("te_pa_ma_actor_list = {}", popup)
        # under the firms (the polish brief of 2026-12-12: Firms, Organizations, Regional Blocs)
        self.assertLess(popup.index('text = "te_pa_roster_header"'), popup.index("te_pa_ma_actor_list = {}"))
        pages = popup[popup.index("te_pa_ma_rows"):]
        self.assertIn("GetPoliticalMovement.GetNameNoFormatting )", pages)
        self.assertIn("te_pa_ma_page = {}", pages)

    def test_the_ledger_draws_a_line_by_its_kind(self):
        panel = gui_type("te_pa_ledger_panel")
        firm = f"EqualTo_CFixedPoint( {IS_MA}, '(CFixedPoint)0' )"
        movement = f"GreaterThan_CFixedPoint( {IS_MA}, '(CFixedPoint)0' )"
        self.assertLess(panel.index(firm), panel.index("te_pa_ledger_row = {}"))
        self.assertLess(panel.index("te_pa_ledger_row = {}"), panel.index(movement))
        self.assertLess(panel.index(movement), panel.index("te_pa_ma_ledger_row = {}"))
        self.assertIn(firm, gui_type("te_pa_page_recent"))
        self.assertIn(movement, gui_type("te_pa_ma_page_recent"))

    def test_a_movement_actor_is_named_by_its_movement(self):
        """The owner, 2026-12-01: a movement actor is called by its movement's own vanilla name ("sounds good!")."""
        for name in ("te_pa_ma_row", "te_pa_ma_switch_row", "te_pa_ma_page_header"):
            with self.subTest(type=name):
                body = gui_type(name)
                self.assertIn("PoliticalMovement.GetNameNoFormatting", body)
                self.assertIn("PoliticalMovement.GetTexture", body)
                self.assertNotIn("Company", body)
        for name in ("te_pa_ma_row", "te_pa_ma_page_header"):
            body = gui_type(name)
            self.assertIn("InformationPanelBar.OpenPoliticalMovementPanel( PoliticalMovement.AccessSelf )", body)
            self.assertIn("FancyTooltip_PoliticalMovement = {}", body)
        loc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        self.assertIn("te_pa_ma_ledger_row_named:0 \"#b [ScriptContainer.MakeScope.Var('te_pa_l_actor')"
                      ".GetPoliticalMovement.GetNameNoFormatting]#!", loc)

    def test_an_organizations_petition_is_marked_on_its_rows(self):
        """Show outstanding petitions (2026-12-11): the tab's row and the window's list mark the organization whose
        petition is under way, read live from the country's te_pa_move_org (outer test first, so a country with no
        organization's petition reads no movement), matched by name, the window's focus key, as the firm's rows
        match te_pa_move_firm."""
        outer = "visible = \"[Country.MakeScope.Var('te_pa_move_org').IsSet]\""
        match = ("EqualTo_string( Country.MakeScope.Var('te_pa_move_org').GetPoliticalMovement.GetNameNoFormatting, "
                 "ScriptContainer.MakeScope.Var('te_pa_r_firm').GetPoliticalMovement.GetNameNoFormatting )")
        for name, tip in (("te_pa_ma_row", "te_pa_ma_row_petition_tt"),
                          ("te_pa_ma_switch_row", "te_pa_ma_aw_petition_mark_tt")):
            with self.subTest(type=name):
                body = gui_type(name)
                self.assertIn(outer, body)
                self.assertIn(match, body)
                self.assertLess(body.index(outer), body.index(match))
                self.assertIn("private_actors_icons/petition.dds", body)
                self.assertIn(f'tooltip = "{tip}"', body)
                self.assertNotIn("te_pa_r_opt_ask", body)
        loc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        for tip in ("te_pa_ma_row_petition_tt", "te_pa_ma_aw_petition_mark_tt"):
            self.assertIn(f" {tip}:0 ", loc)
        # the window's list row on the firm's grid: 4 + 28 + 4 + 150 + 4 + 18 + 4
        switch = gui_type("te_pa_ma_switch_row")
        self.assertEqual(4 + 28 + 4 + 150 + 4 + 18 + 4, 212)
        self.assertIn("maximumsize = { 150 -1 }", switch)
        self.assertIn("position = { 190 0 }", switch)

    def test_the_row_shows_its_dues_and_fits(self):
        row = gui_type("te_pa_ma_row")
        self.assertIn("'te_pa_ma_row_dues', 'te_pa_ma_row_dues_small'", row)
        self.assertIn("te_pa_ma_cond_name", row)
        # the owner's brief of 2026-12-12, on the firm's grid: icon 28, 4, name 124, 4, standing 84, 4, stage 92, 4,
        # aim 90, 2, petition mark 18, 2, arrow 24; a bare movement's condition takes the stage's and the aim's 186
        self.assertEqual(28 + 4 + 124 + 4 + 84 + 4 + 92 + 4 + 90 + 2 + 18 + 2 + 24, 480)
        for at in ("position = { 32 0 }", "position = { 160 0 }", "position = { 248 0 }", "position = { 344 0 }",
                   "position = { 436 0 }", "position = { 456 0 }"):
            self.assertIn(at, row)
        self.assertNotIn("te_pa_row_bar", row)
        self.assertIn("size = { 186 44 }", row)
        self.assertEqual(row.count("max_width = 186"), 2)
        # the cells that shrink before they elide, measured in the game's EBGaramond-Medium at 17 (2026-12-02):
        # "Trades Confederation" 146.4 and "Workers' Defense Corps" the longest name (toward 12 in 124), "In the
        # Uprising" 103.2 (toward 14 in 92), the aims to "Defend Its Own" (toward 13 in 90)
        # the polish brief of 2026-12-12: a name wraps to two lines (124 by 44), but an organization's keeps one line
        # while its chips sit under it; the aim, "Demand: <law>", shrinks toward 11
        self.assertEqual(row.count("size = { 124 22 }"), 1)
        self.assertEqual(row.count("maximumsize = { 124 44 }"), 2)
        self.assertIn("size = { 92 22 }\n\t\t\t\tfontsize_min = 14", row)
        # the final polish of 2026-12-13: a law demand stacks "Demand" (and its chips) over the law's name
        self.assertIn("size = { 90 22 }\n\t\t\t\tfontsize_min = 13", row)
        self.assertIn('text = "te_pa_org_row_demand_word"', row)
        self.assertIn("GetCustom('te_pa_od_law_rdm')", row)
        self.assertIn("te_pa_org_goal_row", row)
        from test_private_actors_tab import _Budget
        budget = type("B", (_Budget, unittest.TestCase), {"runTest": lambda self: None})()
        budget.setUpClass()
        longest = max((budget.shown(k) for k in budget.loc if k.startswith("te_pa_org_chips_")
                       and not k.endswith("_tt")), key=len)
        self.assertEqual(longest, "Recognized, Unlocated")
        stages = [budget.shown(k) for k in ("te_pa_org_stage_1", "te_pa_org_stage_2", "te_pa_org_stage_3",
                                            "te_pa_org_stage_4", "te_pa_org_stage_cw")]
        self.assertEqual(max(stages, key=len), "In the Uprising")
        names = [budget.shown(f"te_pa_oname_{n}") for n in range(1, 9)]
        self.assertEqual(max(names, key=len), "Workers' Defense Corps")
        aims = [budget.shown(f"te_pa_org_goal_{n}") for n in range(301, 309)]
        self.assertEqual(max(aims, key=len), "Defend Its Own")
        self.assertIn("text = \"te_pa_org_row_name\"", row)
        # where we stand, in the firm's cell, with the movement's own hovers (no concept of the firms')
        self.assertIn('tooltip = "te_pa_ma_row_posture_tt"', row)
        self.assertIn('tooltip = "te_pa_ma_row_fv_tt"', row)
        self.assertIn('text = "te_pa_ma_page_fv"', row)
        # its aim and its holdings, each with the page's hover
        self.assertIn("ScriptContainer.GetCustom('te_pa_org_goal_row')", row)
        chips = gui_type("te_pa_org_row_chips")
        for h in ("org", "cell", "arm", "press"):
            self.assertIn(f'tooltip = "te_pa_org_row_h_{h}_tt"', chips)
        for key, width, font, number in (("te_pa_ma_row_dues", 186, "row", "999.9K"),
                                          ("te_pa_ma_row_dues_small", 186, "row", "999"),
                                          ("te_pa_ma_cond_weakening", 186, "row", "99"),
                                          ("te_pa_ma_roster_header", 166, "heading", "99"),
                                          ("te_pa_ma_l_dues", 136, "row", "99"),
                                          ("te_pa_ma_l_upkeep", 136, "row", "99"),
                                          ("te_pa_ma_l_acts", 136, "row", "99"),
                                          ("te_pa_aw_l_camp", 136, "row", "99"),
                                          ("te_pa_ma_page_funds", 192, "row", "999,999"),
                                          ("te_pa_ma_page_conn", 192, "row", "100"),
                                          ("te_pa_ma_page_cond", 236, "row", "Weakening"),
                                          ("te_pa_ma_page_support", 236, "row", "100%")):
            with self.subTest(key=key):
                budget.fits(key, width, font, number)


class PlaytestTest(unittest.TestCase):
    def test_the_slices_in_game_checks_are_listed(self):
        source = text(PLAYTEST)
        for item, words in ((432, "TE_EQ te_pa_funds_year"), (433, "pa6s1_ma"), (434, "pops total income"),
                            (435, "pa6s2_read"), (436, "attach_raw"), (437, "on_firms=2"), (438, "te_pa_ma_rows"),
                            # S3: the lines' kind, the section, the window, the ledger, the firms unchanged, the read
                            (439, "akind=2"), (440, "Movements"), (441, "Voice:"), (442, "A disbanded movement"),
                            (443, "firms are unchanged"), (444, "GetCompany.IsValid"),
                            # S4: the soak, the firms against the last run, the hooks, attach, suspend and re-attach,
                            # the planted year off, main afterwards, real disbanding, the capped section
                            (445, "fixture --until 1900"), (446, "extract_1900.json"), (447, "ma_hooks_read"),
                            (448, "mirror_match"), (449, "ma_mirror_round_trip"), (450, "attached_moved_12_off"),
                            (451, "debug=2"), (452, "ma_revolution"), (453, "Show All")):
            with self.subTest(item=item):
                m = re.search(rf"^{item}\. (.*?)(?=^\d+\. |^### |\Z)", source, re.M | re.S)
                self.assertIsNotNone(m, item)
                self.assertIn(words, m.group(1))


if __name__ == "__main__":
    unittest.main()
