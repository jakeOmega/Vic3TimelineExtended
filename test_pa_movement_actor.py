"""Private Actors chassis S1: the actor's kind, the Funds rate by kind, and a movement actor's readings.

The chassis design, docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md §§ 7.1, 7.2 and 8 (S1). What is pinned:

- the kind: te_pa_is_ma is `var:te_pa_kind ?= 2` and the only reader of te_pa_kind, so a firm (the field unset) reads
  as no movement actor and no firm's record changes;
- the dispatcher: te_pa_funds_year takes te_pa_ma_dues_year on a movement actor and te_pa_funds_year_firm otherwise,
  and nothing else; te_pa_funds_year_old, kept for the in-game equivalence probe, is the firm's body word for word;
- dues: support x the country's GDP x te_pa_ma_dues_share, halved while suppressed, with no cap on the result. The
  owner's bound (2026-12-01): new money "as long is it is small relative to the pops total income". No script reads the
  pops' income, so the bound is held here against the wage bills one game's saves measured
  (scripts/analysis/econ_series_c480d386.json): a tenth's support takes 0.025% of GDP a year, all of it 0.25%, and
  even at the least wage share measured all of it takes under 5% of the pops' wages;
- a quarter's dues: a quarter of the year's (through the dispatcher), held to the room under the cap, never below 0;
- the condition: 1 at a fifth's rise in support since the last turn, -1 under 3% and falling, 0 otherwise and 0 with
  no last support held; the last support read only through its guarded value;
- the debug switch is 0 on main, and the sizes are named numbers.

Run: .venv/bin/python -m pytest test_pa_movement_actor.py -q
"""

import json
import re
import statistics
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
MA_VALUES = "common/script_values/te_pa_ma_values.txt"
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
CORE_TRIGGERS = "common/scripted_triggers/te_pa_core_triggers.txt"
DESIGN = "docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md"
PLAYTEST = "docs/testing/private-actors-playtest.md"
SERIES = "scripts/analysis/econ_series_c480d386.json"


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
            if v in ("yes", "no"):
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
                    if not re.search(r"set_variable\s*=\s*\{\s*name\s*=\s*te_pa_kind\b", line):
                        readers.append(f"{path.relative_to(ROOT)}: {line.strip()}")
        self.assertEqual(readers, ["common/scripted_triggers/te_pa_core_triggers.txt: var:te_pa_kind ?= 2"])


class DispatcherTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = parse(CORE_VALUES)

    def test_the_rate_dispatches_by_kind_and_does_nothing_else(self):
        body = self.core["te_pa_funds_year"][1]
        self.assertEqual(list(items(body)), [
            ("if", "=", {"limit": ("=", {"te_pa_is_ma": ("=", "yes")}), "value": ("=", "te_pa_ma_dues_year")}),
            ("else", "=", {"value": ("=", "te_pa_funds_year_firm")}),
        ])

    def test_the_probes_copy_is_the_firms_body(self):
        self.assertEqual(self.core["te_pa_funds_year_old"], self.core["te_pa_funds_year_firm"])

    def test_nothing_but_the_dispatcher_reads_the_firms_rate_or_the_copy(self):
        """Every reader of a year's accrual reads te_pa_funds_year, so a movement actor's goes through the dispatcher;
        the copy is read by nothing in the mod (the probe's setup is the harness's)."""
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
        self.assertEqual(uses["te_pa_funds_year_old"], ["te_pa_core_values.txt"], "its definition only")


class DuesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parse(MA_VALUES)
        cls.values.update({k: v for k, v in parse(CORE_VALUES).items() if k not in cls.values})

    def dues(self, support: float, gdp: float, suppressed: bool = False) -> float:
        env = {"this.political_movement_support": support, "owner.gdp": gdp, "is_being_suppressed": suppressed}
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


class PlaytestTest(unittest.TestCase):
    def test_the_slices_in_game_checks_are_listed(self):
        source = text(PLAYTEST)
        for item, words in ((432, "TE_EQ te_pa_funds_year"), (433, "pa6s1_ma"), (434, "pops total income")):
            with self.subTest(item=item):
                m = re.search(rf"^{item}\. (.*?)(?=^\d+\. |^### |\Z)", source, re.M | re.S)
                self.assertIsNotNone(m, item)
                self.assertIn(words, m.group(1))


if __name__ == "__main__":
    unittest.main()
