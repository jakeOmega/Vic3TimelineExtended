"""Cultural share: every other country frozen at the census, our own pull live.

Evaluates the real script values in a small offline harness (unknown syntax
fails rather than being skipped) and checks the census and the on-action that
feed them. It does not prove engine behaviour; the PR lists the in-game checks.
"""
from decimal import Decimal
from pathlib import Path
import re
import unittest

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).parent
VALUES = "common/script_values/cultural_hegemony_script_values.txt"
EFFECTS = "common/scripted_effects/cultural_hegemony_effects.txt"
ON_ACTIONS = "common/on_actions/cultural_hegemony_on_actions.txt"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")


def entries(node):
    for part in node if isinstance(node, list) else [node]:
        for key, (op, value) in part.items():
            yield key, op, value


class ShareHarness:
    """The script-value subset these values use, for one country."""

    def __init__(self, raw, globals_=None, variables=None, stubs=None):
        parser = ParadoxFileParser()
        tree = parser.parse_object(parser.tokenize("{" + read(VALUES) + "}"))[0]
        self.values = {key: value for key, _, value in entries(tree)}
        self.raw = Decimal(str(raw))
        self.globals = {k: Decimal(str(v)) for k, v in (globals_ or {}).items()}
        self.variables = {k: Decimal(str(v)) for k, v in (variables or {}).items()}
        # leaf values and modifier reads given as numbers (the engine's walks)
        self.stubs = {k: Decimal(str(v)) for k, v in (stubs or {}).items()}
        self.calls = {}
        self.saved = {}  # save_temporary_value_as

    def __call__(self, name):
        self.calls[name] = self.calls.get(name, 0) + 1
        if name in self.stubs:
            return self.stubs[name]
        if name == "cultural_pull_raw":
            return self.raw
        value = self.values[name]
        return self.operand(value) if isinstance(value, str) else self.block(value)

    def operand(self, item):
        if isinstance(item, (dict, list)):
            return self.block(item)
        if item.startswith("global_var:"):
            return self.globals[item[11:]]
        if item.startswith("local_var:"):
            return self.variables[item[10:]]
        if item.startswith("var:"):
            return self.variables[item[4:]]
        if item.startswith("scope:"):
            return self.saved[item[6:]]
        if item.startswith("modifier:"):
            return self.stubs[item]
        if re.fullmatch(r"-?[\d.]+", item):
            return Decimal(item)
        return self(item)

    def limit(self, node):
        results = []
        for key, op, item in entries(node):
            if key == "has_global_variable":
                results.append(item in self.globals)
            elif key == "has_variable":
                results.append(item in self.variables)
            elif op in (">", "<", ">=", "<="):
                left, right = self.operand(key), self.operand(item)
                results.append({">": left > right, "<": left < right,
                                ">=": left >= right, "<=": left <= right}[op])
            else:
                raise AssertionError(f"unsupported trigger: {key}")
        return all(results)

    def block(self, node, acc=Decimal(0)):
        matched = None  # None outside an if-chain
        for key, _, item in entries(node):
            if key in ("if", "else_if", "else"):
                if key == "if":
                    matched = False
                if matched:
                    continue
                body = list(entries(item))
                if key == "else" or self.limit(next(v for k, _, v in body if k == "limit")):
                    matched = True
                    acc = self.block([{k: ("=", v)} for k, _, v in body if k != "limit"], acc)
                continue
            matched = None
            if key == "value":
                acc = self.operand(item)
            elif key == "add":
                acc += self.operand(item)
            elif key == "subtract":
                acc -= self.operand(item)
            elif key == "multiply":
                acc *= self.operand(item)
            elif key == "divide":
                acc /= self.operand(item)
            elif key == "min":
                acc = max(acc, self.operand(item))
            elif key == "max":
                acc = min(acc, self.operand(item))
            elif key == "round":
                acc = acc.quantize(Decimal(1))
            elif key == "save_temporary_value_as":
                self.saved[item] = acc
            else:
                raise AssertionError(f"unsupported script-value op: {key}")
        return acc


def share(raw, globals_=None, variables=None):
    return ShareHarness(raw, globals_, variables)("cultural_pull_total")


def world(raw, globals_=None, variables=None):
    return ShareHarness(raw, globals_, variables)("ch_global_raw_display")


CENSUS = {"ch_cached_global_raw": 769, "ch_census_own_raw": 1}


def art(production, world, mult=0, exports=0, world_exports=1, market=None):
    """cultural_pull_from_art and the named values it was written from, at a
    country's fine-art production and the world's, and its market's exports
    and the world's. The market makes what the country makes unless given."""
    stubs = {
        "country_fine_art_production": production,
        "global_fine_art_production": world,
        "market_fine_art_production": production if market is None else market,
        "market_fine_art_exports": exports,
        "global_fine_art_exports": world_exports,
        "modifier:country_cultural_hegemony_art_mult": mult,
    }
    new = ShareHarness(0, stubs=stubs)
    got = new("cultural_pull_from_art")
    old = ShareHarness(0, stubs=stubs)
    terms = old("cultural_pull_from_art_production_term") + old("cultural_pull_from_art_export_term")
    want = max(terms * (1 + Decimal(str(mult))), Decimal(0))
    return got, want, new.calls


class CulturalShareTests(unittest.TestCase):
    def test_before_the_first_census_there_is_no_share(self):
        self.assertEqual(share(500), 0)
        self.assertEqual(world(500), 0)

    def test_on_census_day_the_share_is_raw_over_the_census_total(self):
        self.assertAlmostEqual(share(700, CENSUS, {"ch_raw_at_census": 700}), Decimal(700) / 769 * 100)
        self.assertEqual(world(700, CENSUS, {"ch_raw_at_census": 700}), 769)

    def test_growth_after_the_census_counts_against_the_others_frozen(self):
        # The reported case: 1074.9 of a world total of 769 read as 100%.
        got = share(Decimal("1074.9"), CENSUS, {"ch_raw_at_census": 700})
        self.assertAlmostEqual(got, Decimal("1074.9") / (69 + Decimal("1074.9")) * 100)
        self.assertLess(got, 100)
        self.assertEqual(world(Decimal("1074.9"), CENSUS, {"ch_raw_at_census": 700}), 1144)

    def test_a_country_absent_from_the_census_adds_to_the_full_total(self):
        self.assertAlmostEqual(share(31, CENSUS), Decimal(31) / 800 * 100)

    def test_a_save_from_before_the_change_keeps_the_old_formula_until_its_recount(self):
        old = {"ch_cached_global_raw": 769}
        self.assertEqual(share(Decimal("1074.9"), old), 100)
        self.assertAlmostEqual(share(300, old), Decimal(300) / 769 * 100)
        self.assertEqual(world(300, old), 769)

    def test_the_denominator_never_falls_below_one(self):
        tiny = {"ch_cached_global_raw": 1, "ch_census_own_raw": 1}
        self.assertEqual(share(0, tiny, {"ch_raw_at_census": Decimal("0.5")}), 0)
        self.assertEqual(ShareHarness(0, tiny, {"ch_raw_at_census": 2})("ch_world_raw_others"), 0)

    def test_the_share_is_raw_over_the_live_world_total(self):
        # cultural_pull_total writes ch_world_raw_live out with the raw pull saved; the two must agree, the
        # denominator's floor of 1 included (a raw pull of 0.2 against a census total of 1)
        cases = [
            (Decimal("1074.9"), CENSUS, {"ch_raw_at_census": 700}),
            (31, CENSUS, {}),
            (300, {"ch_cached_global_raw": 769}, {}),
            (Decimal("0.2"), {"ch_cached_global_raw": 1, "ch_census_own_raw": 1}, {"ch_raw_at_census": Decimal("0.5")}),
            (Decimal("0.2"), {"ch_cached_global_raw": Decimal("0.4"), "ch_census_own_raw": 1}, {}),
        ]
        for raw, globals_, variables in cases:
            harness = ShareHarness(raw, globals_, variables)
            want = min(max(Decimal(str(raw)) / harness("ch_world_raw_live") * 100, Decimal(0)), Decimal(100))
            self.assertEqual(ShareHarness(raw, globals_, variables)("cultural_pull_total"), want, (raw, globals_))

    def test_the_share_reads_the_raw_pull_once(self):
        harness = ShareHarness(Decimal("1074.9"), CENSUS, {"ch_raw_at_census": 700})
        harness("cultural_pull_total")
        self.assertEqual(harness.calls["cultural_pull_raw"], 1)

    def test_art_pull_equals_the_named_share_cap_on_both_sides_of_the_threshold(self):
        # early game, the production below the cap (a small world: share 40%, 75%,
        # 20%); late game, the cap below it: share 2%, 20% (below the threshold),
        # 33% (on it), 60% and 95% (on the curve); with and without the modifier hook
        cases = [(2, 5), (3, 4), (Decimal("0.5"), Decimal("2.5")),
                 (2, 100), (20, 100), (330, 1000), (600, 1000), (95, 100), (5000, 9000)]
        for production, world in cases:
            for mult in (0, Decimal("0.25"), -2):
                # no exports; half the output exported into a larger world trade;
                # a dominant exporter, on the curve; a shared market's slice
                for exports, world_exports, market in (
                        (0, 1, None), (Decimal(production) / 2, Decimal(production) * 4, None),
                        (production, Decimal(production) * Decimal("1.2"), None),
                        (production, production, Decimal(production) * 3)):
                    got, want, _ = art(production, world, mult, exports, world_exports, market)
                    self.assertEqual(got, want, (production, world, mult, exports, world_exports, market))

    def test_art_counts_production_at_half_and_exports_in_full(self):
        # 20% of the world's art, none exported: half the old term (20)
        self.assertEqual(art(20, 100)[0], Decimal(10))
        # all of it exported, the same 20% of the world's exports: one and a half times
        self.assertEqual(art(20, 100, exports=20, world_exports=100)[0], Decimal(30))
        # a member that makes a quarter of its market's art takes a quarter of its exports
        self.assertEqual(art(20, 100, exports=40, world_exports=100, market=80)[0], Decimal(20))

    def test_the_named_export_values_agree_with_the_term(self):
        stubs = {"country_fine_art_production": 600, "market_fine_art_production": 600,
                 "market_fine_art_exports": 500, "global_fine_art_exports": 1000}
        harness = ShareHarness(0, stubs=stubs)
        self.assertEqual(harness("country_fine_art_exports"), Decimal(500))
        self.assertEqual(harness("country_art_export_share_pct"), Decimal(50))
        # 50% on the curve: 33 + 17 / (1 + 0.0439 * 17)
        cap = 33 + Decimal(17) / (1 + Decimal("0.04390") * 17)
        self.assertEqual(harness("cultural_pull_from_art_export_term"), cap)

    def test_the_audience_bonus_is_full_at_a_tenth_of_the_world_outside_us(self):
        def bonus(kin, own):
            harness = ShareHarness(0, variables={"ch_aud_sum": kin}, stubs={"ch_population_share": own})
            return harness("ch_audience_from_sum")
        self.assertEqual(bonus(0, "0.05"), Decimal(0))
        self.assertEqual(bonus("0.045", "0.1"), Decimal("0.125"))  # 5% of the rest: half
        self.assertEqual(bonus("0.3", "0.1"), Decimal("0.25"))     # capped
        # the raw pull multiplies by it beside the modifier hook
        raw = re.search(r"(?ms)^cultural_pull_raw = \{.*?^\}", read(VALUES)).group(0)
        self.assertIn("add = modifier:country_cultural_pull_mult\n\t\tadd = ch_audience_mult", raw)

    def test_the_census_counts_the_audience_before_the_raw_pull_and_the_lingua_franca_after_the_ranks(self):
        census = re.search(r"(?ms)^ch_yearly_global_update = \{.*?^\}", read(EFFECTS)).group(0)
        store = census.index("name = ch_audience value = ch_audience_from_sum")
        raw = census.index("name = ch_raw_at_census value = cultural_pull_raw")
        self.assertLess(store, raw)
        self.assertLess(census.index("name = ch_ranked_total"), census.index("name = ch_lf_progress"))
        # the audience is effect script in the census: a script value's root is
        # the event's, so the home country is a saved scope
        audience = census[census.index("save_temporary_scope_as = ch_aud_home"):store]
        self.assertNotIn("root", audience.lower())
        self.assertIn("NOT = { this = scope:ch_aud_home }", audience)
        # both are inline: the scripted-effect count is near its warning line
        self.assertNotRegex(read(EFFECTS), r"(?m)^ch_census_\w+ = \{")

    def test_reach_scales_the_benchmark_and_never_past_its_maximum(self):
        values = read(VALUES)
        benchmark = re.search(r"(?ms)^cultural_hegemony_benchmark_mult = \{.*?^\}", values).group(0)
        self.assertRegex(benchmark, r"(?s)multiply = ch_benchmark_reach\n.*?multiply = ch_sp_sig_benchmark_mult\n\t\t\}\n\t\tmax = cultural_hegemony_foreign_benchmark_max")
        # reach is measured from the candidate the census saves, and read back stored
        reach = re.search(r"(?ms)^ch_reach_from_src = \{.*?^\}", values).group(0)
        self.assertNotIn("root", reach.lower())
        self.assertIn("limit = { exists = scope:ch_reach_src }", reach)
        stored = re.search(r"(?ms)^ch_benchmark_reach = \{.*?^\}", values).group(0)
        self.assertIn("add = var:ch_bm_reach", stored)
        for tie in ("language", "language_group", "heritage", "religion", "bloc", "subject", "protectionism"):
            self.assertIn(f"add = ch_reach_{tie}\n", reach)
        constants = {k: Decimal(v) for k, v in re.findall(r"(?m)^(ch_reach_\w+|ch_lf_\w+) = (-?[\d.]+)$", values)}
        # language is the largest tie (owner, 2026-12-18)
        ties = [v for k, v in constants.items() if k.startswith("ch_reach_") and k not in ("ch_reach_base", "ch_reach_floor")]
        self.assertEqual(max(ties), constants["ch_reach_language"])
        # the concept states the figures
        concept = re.search(r'(?m)^ concept_ch_reach_desc:0 "(.*)"$',
                            read("localization/english/te_concepts_l_english.yml")).group(1)
        for text, key in (("×0.6", "ch_reach_base"), ("language: +0.5", "ch_reach_language"),
                          ("group only: +0.2", "ch_reach_language_group"), ("heritage: +0.1", "ch_reach_heritage"),
                          ("religion: +0.1", "ch_reach_religion"), ("+0.15", "ch_reach_bloc"),
                          ("+0.25", "ch_reach_subject")):
            self.assertIn(text, concept)
            self.assertIn(str(constants[key]).lstrip("-"), text)
        self.assertIn("up to +0.3", concept)
        self.assertEqual(constants["ch_lf_progress_max"] * constants["ch_lf_reach_per_point"], Decimal("0.3"))

    def test_each_country_measures_itself_against_its_own_benchmark_power(self):
        # spec § 5: of the five leading powers, the one whose share times its reach here is largest
        effects = read(EFFECTS)
        body = effects[effects.index("ch_yearly_global_update = {"):]
        pick = body[body.index("ch_bm_try"):body.index("ch_board_rebuild = yes")]
        before = body[:body.index("ch_board_rebuild = yes")]
        for rank in range(1, 6):
            self.assertIn(f"global_var:ch_rank_{rank}", before)
        self.assertIn("ch_reach_from_src", before)
        for name in ("ch_benchmark_power", "ch_bm_share", "ch_bm_reach"):
            self.assertRegex(pick, rf"set_variable = \{{\s*name = {name}\b")
        values = read(VALUES)
        benchmark = re.search(r"(?ms)^cultural_hegemony_benchmark_mult = \{.*?^\}", values).group(0)
        self.assertIn("has_variable = ch_bm_share", benchmark)
        self.assertIn("var:ch_bm_share", benchmark)
        self.assertNotIn("ch_top_cultural_pull", benchmark)

    def test_the_benchmark_powers_model_is_the_one_that_gains_support(self):
        effects = read(EFFECTS)
        body = effects[effects.index("ch_yearly_global_update = {"):]
        loop = body[body.index("var:ch_benchmark_power ?= global_var:ch_rank_1"):body.index("ch_fire_model_change_events = yes")]
        self.assertIn("var:ch_benchmark_power = { save_scope_as = cultural_hegemon }", loop)
        # and the world's leader is the saved scope again for what follows
        self.assertRegex(loop, r"(?s)exists = global_var:ch_rank_1 \}\s*global_var:ch_rank_1 = \{ save_scope_as = cultural_hegemon \}\s*\}\s*$")

    def test_nothing_in_the_system_grants_fine_art_trade_advantage(self):
        # exports feed pull, so pull must not raise exports (owner, 2026-12-18)
        modifiers = read("common/static_modifiers/extra_modifiers.txt")
        effect = re.search(r"(?ms)^cultural_hegemony_effect = \{.*?^\}", modifiers).group(0)
        self.assertNotIn("trade_advantage", effect)
        self.assertNotIn("trade_advantage_fine_art", read(VALUES))

    def test_art_pull_reads_each_walk_once(self):
        _, _, calls = art(600, 1000)
        self.assertEqual(calls["country_fine_art_production"], 1)
        self.assertEqual(calls["global_fine_art_production"], 1)
        self.assertEqual(calls["global_fine_art_exports"], 1)
        self.assertEqual(calls["market_fine_art_production"], 1)
        self.assertEqual(calls["market_fine_art_exports"], 1)

    def test_census_stores_each_countrys_pull_before_ranking_and_model_totals(self):
        effects = read(EFFECTS)
        body = effects[effects.index("ch_yearly_global_update = {"):]
        sweep = re.search(
            r"(?s)every_country = \{.*?name = ch_audience value = ch_audience_from_sum \}\s*"
            r"remove_local_variable = ch_aud_sum\s*"
            r"set_variable = \{ name = ch_raw_at_census value = cultural_pull_raw \}\s*"
            r"change_global_variable = \{ name = ch_census_raw_sum add = var:ch_raw_at_census \}", body)
        self.assertIsNotNone(sweep)
        cached = body.index("set_global_variable = { name = ch_cached_global_raw value = global_var:ch_census_raw_sum }")
        marker = body.index("set_global_variable = { name = ch_census_own_raw value = yes }")
        self.assertLess(sweep.start(), cached)
        self.assertLess(cached, marker)
        self.assertLess(marker, body.index("ordered_country = {"))
        self.assertLess(marker, body.index("ch_finish_model_bucket = { MODEL = communist }"))
        self.assertNotIn("global_raw_cultural_pull", read(VALUES) + effects)

    def test_a_save_without_the_marker_recounts_at_the_next_monthly_pulse(self):
        on_actions = read(ON_ACTIONS)
        monthly = on_actions[on_actions.index("ch_monthly_pulse_on_action = {"):]
        force = re.search(
            r"limit = \{\s*NOT = \{ has_global_variable = ch_census_own_raw \}\s*has_global_variable = ch_ldr_lock\s*\}"
            r"\s*remove_global_variable = ch_ldr_lock", monthly)
        self.assertIsNotNone(force)
        self.assertLess(force.start(), monthly.index("ch_yearly_global_update = yes"))


if __name__ == "__main__":
    unittest.main()
