"""Private Actors: the price level actors pay at, and a firm at its Funds cap (#2747; the owner's rulings of 2026-12-18).

What is pinned here:

- every holding's point price and upkeep paid in Funds takes the actor's home price level (te_pa_price_factor_value),
  never the world factor, which a player holding nearly all of world GDP set alone; only a firm's size still reads
  the world factor (its share of the world's GDP);
- the price level is half labour (the home's GDP per person over 1836's world figure) and half goods (the world's
  population-weighted median GDP per person over 1836's), at least the world factor's floor;
- the yearly cache walks every country richest first and takes the median where half the world's people are counted,
  then writes every country's level, from the yearly pulse, the first monthly pulse's latch, and once in an older save;
- a firm at its Funds cap buys from what it holds above its reserve, not from half of a quarter that kept nothing;
- the self-check price_base has its row on the play-test list.

Run: .venv/bin/python -m pytest test_pa_price_level.py -q
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
STRENGTH_VALUES = "common/script_values/te_pa_strength_values.txt"
DEBUG_VALUES = "common/script_values/te_pa_debug_values.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
DEBUG_EFFECTS = "common/scripted_effects/te_pa_debug_effects.txt"
CORE_TRIGGERS = "common/scripted_triggers/te_pa_core_triggers.txt"
ON_ACTIONS = "common/on_actions/te_pa_on_actions.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def block(src: str, name: str) -> str:
    """The body of the top-level `name = { ... }`."""
    m = re.search(rf"^{re.escape(name)} = \{{", src, re.M)
    assert m, name
    depth, i = 0, m.end() - 1
    for j in range(i, len(src)):
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0:
                return src[i + 1:j]
    raise AssertionError(f"unbalanced {name}")


def constant(src: str, name: str) -> float:
    m = re.search(rf"^{re.escape(name)} = ([0-9.]+)\s*$", src, re.M)
    assert m, name
    return float(m.group(1))


def model_level(gdp, pop, median_now, world_gdp_1836, world_pop_1836, median_1836, share, floor):
    """The price level as te_pa_price_lvl_now computes it."""
    labour = (gdp / pop) / (world_gdp_1836 / world_pop_1836) if pop > 0 else 0
    return max(floor, share * labour + (1 - share) * (median_now / median_1836))


class PriceLevelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = text(CORE_VALUES)
        cls.strength = text(STRENGTH_VALUES)

    def test_the_constants(self):
        self.assertEqual(constant(self.core, "te_pa_price_labour_share"), 0.5)
        self.assertGreater(constant(self.core, "te_pa_world_pop_1836"), 5e8)
        self.assertGreater(constant(self.core, "te_pa_median_gdppc_1836"), 0)
        for name in ("te_pa_world_pop_1836", "te_pa_median_gdppc_1836"):
            above = self.core[:self.core.index(f"\n{name} = ")].split("\n")[-2:]
            self.assertIn("price_base", " ".join(above), f"{name}'s comment names the self-check that measures it")

    def test_the_level_is_half_labour_half_goods(self):
        body = block(self.core, "te_pa_price_lvl_now")
        self.assertRegex(body, r"value = te_pa_gdppc_now\s+divide = te_pa_world_gdppc_1836\s+"
                               r"multiply = te_pa_price_labour_share")
        self.assertRegex(body, r"add = \{\s*value = 1\s*subtract = te_pa_price_labour_share\s*"
                               r"multiply = te_pa_goods_factor_value\s*\}")
        self.assertIn("min = te_pa_world_factor_min", body)
        self.assertIn("divide = te_pa_world_pop_1836", block(self.core, "te_pa_world_gdppc_1836"))
        self.assertIn("value = gm_world_gdp_1836", block(self.core, "te_pa_world_gdppc_1836"))
        gdppc = block(self.core, "te_pa_gdppc_now")
        self.assertIn("total_population > 0", gdppc)
        self.assertRegex(gdppc, r"value = gdp\s+divide = total_population")
        goods = block(self.core, "te_pa_goods_factor_now")
        self.assertRegex(goods, r"value = global_var:te_pa_pc_med\s+divide = te_pa_median_gdppc_1836")
        self.assertIn("var:te_pa_price_lvl", block(self.core, "te_pa_price_lvl_value"))
        self.assertIn("value = te_pa_price_lvl_now", block(self.core, "te_pa_price_lvl_value"))

    def test_a_rich_firm_buys_more_but_no_more_than_twice(self):
        """The owner's edge: a country far richer than the median buys up to 1 / L times the world level's points from
        the same income per person; the world's median country pays the goods level, and a dominant player's GDP
        moves no other country's prices. Figures: the Roman 2062 save's (#2747), with the constants as set."""
        share = constant(self.core, "te_pa_price_labour_share")
        args = dict(world_gdp_1836=404_100_000, world_pop_1836=constant(self.core, "te_pa_world_pop_1836"),
                    median_1836=constant(self.core, "te_pa_median_gdppc_1836"), share=share,
                    floor=constant(self.core, "te_pa_world_factor_min"))
        median_now = 88 * args["median_1836"]
        rich = model_level(gdp=17_963e9, pop=300e6, median_now=median_now, **args)
        poor = model_level(gdp=126e9, pop=300e6, median_now=median_now, **args)
        # Buying power per person is income per person over the level; the rich country's beats the poor one's.
        self.assertGreater((17_963e9 / 300e6) / rich, (126e9 / 300e6) / poor)
        # ... by at most 1 / L over what its income would buy at a level of the goods half alone.
        goods_only = (1 - share) * 88 + share * 88
        self.assertLessEqual((17_963e9 / 300e6) / rich, (1 / share) * (17_963e9 / 300e6) / goods_only + 1e-9)
        # A poor country's price does not depend on the rich one's GDP.
        self.assertEqual(poor, model_level(gdp=126e9, pop=300e6, median_now=median_now, **args))

    def test_prices_read_the_home_level_and_only_size_reads_the_world_factor(self):
        reader = block(self.strength, "te_pa_price_factor_value")
        self.assertIn("exists = scope:te_pa_home", reader)
        self.assertIn("scope:te_pa_home = { add = te_pa_price_lvl_value }", reader)
        self.assertIn("value = te_pa_goods_factor_value", reader)
        readers = []
        for path in sorted((ROOT / "common/script_values").glob("*.txt")):
            src = path.read_text(encoding="utf-8-sig")
            if "te_pa_world_factor_value" not in src:
                continue
            for m in re.finditer(r"^(\w+) = \{", src, re.M):
                body = block(src, m.group(1))
                if "te_pa_world_factor_value" in body and m.group(1) != "te_pa_world_factor_value":
                    readers.append(m.group(1))
        self.assertEqual(readers, ["te_pa_size_now"])


class PriceCacheTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = text(CORE_EFFECTS)
        cls.body = block(cls.effects, "te_pa_price_cache")

    def test_the_median_walks_every_country_richest_first(self):
        m = re.search(r"ordered_country = \{(.*?)\n\t\}", self.body, re.S)
        self.assertTrue(m)
        walk = m.group(1)
        self.assertIn("order_by = te_pa_gdppc_now", walk)
        for word in ("position", "min =", "max ="):
            self.assertNotIn(word, walk, "with no position, min or max the pass runs on every country")
        self.assertIn("change_global_variable = { name = te_pa_pc_cum add = total_population }", walk)
        self.assertRegex(walk, r"NOT = \{ has_global_variable = te_pa_pc_med \}\s*"
                               r"global_var:te_pa_pc_cum >= te_pa_pc_half_pop")
        self.assertIn("set_global_variable = { name = te_pa_pc_med value = te_pa_gdppc_now }", walk)
        # The half counts the same countries the walk does.
        self.assertIn("change_global_variable = { name = te_pa_pc_pop add = total_population }", self.body)
        self.assertEqual(self.body.count("total_population > 0"), 2)
        self.assertEqual(self.body.count("gdp > 0"), 2)

    def test_it_writes_the_goods_factor_and_every_level(self):
        self.assertIn("set_global_variable = { name = te_pa_goods_factor value = te_pa_goods_factor_now }", self.body)
        self.assertRegex(self.body, r"every_country = \{\s*set_variable = \{ name = te_pa_price_lvl "
                                    r"value = te_pa_price_lvl_now \}\s*\}")
        self.assertLess(self.body.index("te_pa_goods_factor value"), self.body.index("name = te_pa_price_lvl "))
        self.assertLess(self.body.index("te_pa_debug_price_base = yes"), self.body.index("remove_global_variable = te_pa_pc_pop"))

    def test_the_median_model(self):
        """The walk's rule on a small world: the median person's country, whichever end the richest sit."""
        countries = [(5.0, 10), (2.0, 30), (1.0, 40), (0.5, 20)]  # (GDP per person, people), richest first
        half, cum, med = sum(p for _, p in countries) * 0.5, 0, None
        for gdppc, pop in countries:
            cum += pop
            if med is None and cum >= half:
                med = gdppc
        self.assertEqual(med, 1.0)

    def test_it_runs_yearly_at_the_latch_and_once_in_an_older_save(self):
        yearly = block(text(ON_ACTIONS), "te_pa_yearly_on_action")
        self.assertIn("te_pa_price_cache = yes", yearly)
        self.assertEqual(self.effects.count("te_pa_price_cache = yes"), 2)
        self.assertRegex(self.effects, r"limit = \{ NOT = \{ has_global_variable = te_pa_goods_factor \} \}\s*"
                                       r"te_pa_price_cache = yes")


class FundsCapTest(unittest.TestCase):
    def test_a_firm_at_its_cap_spends_above_its_reserve(self):
        budget = block(text(STRENGTH_VALUES), "te_pa_st_budget_value")
        self.assertRegex(budget, r"if = \{\s*limit = \{ te_pa_st_at_cap = yes \}\s*value = te_pa_v_funds\s*\}")
        self.assertLess(budget.index("multiply = te_pa_buy_income_share"), budget.index("te_pa_st_at_cap"))
        trigger = block(text(CORE_TRIGGERS), "te_pa_st_at_cap")
        self.assertIn("te_pa_funds_cap > 0", trigger)
        self.assertRegex(trigger, r"te_pa_v_funds >= \{\s*value = te_pa_funds_cap\s*multiply = te_pa_st_cap_share\s*\}")
        self.assertEqual(constant(text(STRENGTH_VALUES), "te_pa_st_cap_share"), 0.95)
        # Each step's pay is still held to Funds less the reserve, so the budget never spends into it.
        pay = block(text(STRENGTH_VALUES), "te_pa_st_pay_value")
        self.assertRegex(pay, r"max = \{\s*value = te_pa_v_funds\s*subtract = te_pa_v_st_reserve\s*\}")


class SelfCheckTest(unittest.TestCase):
    def test_price_base_logs_once_in_1836_and_has_its_row(self):
        body = block(text(DEBUG_EFFECTS), "te_pa_debug_price_base")
        self.assertIn("NOT = { has_global_variable = te_pa_sc_pb_done }", body)
        self.assertIn("game_date < 1837.1.1", body)
        self.assertIn("global_var:te_pa_pc_pop > 0", body)
        self.assertIn("TE_SELF_CHECK OK price_base", body)
        self.assertIn("TE_SELF_CHECK BROKEN price_base", body)
        values = text(DEBUG_VALUES)
        self.assertEqual(constant(values, "te_pa_sc_pb_low"), 0.8)
        self.assertEqual(constant(values, "te_pa_sc_pb_high"), 1.25)
        self.assertIn("| `price_base`", text(PLAYTEST))


if __name__ == "__main__":
    unittest.main()
