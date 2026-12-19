"""Private Actors, second pass: strength is bought, kept and capped (spec
docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.3; plan
docs/superpowers/plans/2026-11-28-private-actors-second-pass.md Task R2).

What is pinned here:

- the price of a point climbs 1 + (s/25)^2 and the upkeep 1 + s/25, in 1836 pounds times the world factor;
- each of the six holdings names its ceiling, base price and base upkeep and takes the one step from its quarter, and
  the first version's growth values are gone;
- buying is bounded (a fixed count of points), spends through te_pa_spend_funds as points, and stops at the ceiling,
  at half the quarter's income and at the reserve; income comes before it in the quarter;
- every spend names its use; the captured regulator is paid in Connections and never in Funds;
- a holding above its ceiling wears down and is never zeroed by it (Review Focus 3), and the cartel reads Market
  Power through the reader that falls back on the share (Review Focus 3);
- the turn rolls what its moves leave over to points only when no move open to it but for money was unaffordable;
- the row copies a secret cartel's or regulator's figures as 0;
- the QoL pass's trend: each holding's change a year at its last quarter's pace, measured over the quarter's own step
  and buying (a concession's from its last quarter's end, so a rival's take counts), held to the ceiling and to 0,
  unset on the row until measured and while secret.

Run: .venv/bin/python -m pytest test_private_actors_strength.py -q
"""

import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
STRENGTH_EFFECTS = "common/scripted_effects/te_pa_strength_effects.txt"
STRENGTH_VALUES = "common/script_values/te_pa_strength_values.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
TRUST_EFFECTS = "common/scripted_effects/te_pa_trust_effects.txt"
ABROAD_EFFECTS = "common/scripted_effects/te_pa_abroad_effects.txt"

# Each holding, its own values file and the file and effect of its quarter.
HOLDINGS = {
    "cartel": ("te_pa_trust_values.txt", "te_pa_trust_effects.txt", "te_pa_cartel_quarter"),
    "reg": ("te_pa_trust_values.txt", "te_pa_trust_effects.txt", "te_pa_reg_quarter"),
    "found": ("te_pa_trust_values.txt", "te_pa_rec_effects.txt", "te_pa_rec_q_found"),
    "press": ("te_pa_politics_values.txt", "te_pa_politics_effects.txt", "te_pa_politics_firm_quarter"),
    "lab": ("te_pa_tech_values.txt", "te_pa_tech_effects.txt", "te_pa_lab_quarter"),
    "town": ("te_pa_workforce_values.txt", "te_pa_workforce_effects.txt", "te_pa_town_quarter"),
}
# secret: a spend the state doesn't know of (second pass, the row's secrecy), on no row field.
# "rival": issue #2160, pressing a rival openly (test_private_actors_rivals.py).
USES = {"points", "upkeep", "found", "camp", "tech", "labor", "abroad", "other", "secret", "rival", "works"}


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


def common_files(folder: str):
    for path in sorted((ROOT / "common" / folder).glob("te_pa_*.txt")):
        if "_gen_" not in path.name:
            yield path


def evaluate(node, env: dict, values: dict) -> float:
    """A script value's arithmetic (value, add, subtract, multiply, divide, min, max) with names from `env`, then from
    the parsed `values` (literals or blocks)."""
    def term(v):
        if isinstance(v, (dict, list)):
            return evaluate(v, env, values)
        if v in env:
            return env[v]
        try:
            return float(v)
        except ValueError:
            body = values[v][1]
            return term(body)
    out = 0.0
    for key, v in items(node):
        if key == "value":
            out = term(v)
        elif key == "add":
            out += term(v)
        elif key == "subtract":
            out -= term(v)
        elif key == "multiply":
            out *= term(v)
        elif key == "divide":
            out /= term(v)
        elif key == "min":
            out = max(out, term(v))
        elif key == "max":
            out = min(out, term(v))
    return out


class CurvesTest(unittest.TestCase):
    """§ 6.3: the owner's table."""

    @classmethod
    def setUpClass(cls):
        cls.values = parse(STRENGTH_VALUES)

    def at(self, name, s):
        return evaluate(self.values[name][1], {"te_pa_v_st_s": s}, self.values)

    def test_point_price_table(self):
        for s, factor in ((0, 1), (25, 2), (50, 5), (75, 10), (100, 17)):
            self.assertAlmostEqual(self.at("te_pa_point_factor", s), factor, places=6)
        for s, factor in ((0, 1), (25, 2), (50, 3), (75, 4), (100, 5)):
            self.assertAlmostEqual(self.at("te_pa_upkeep_factor", s), factor, places=6)

    def test_the_named_first_guesses(self):
        text = read(STRENGTH_VALUES)
        expect = {"te_pa_point_curve_div": 25, "te_pa_upkeep_curve_div": 25, "te_pa_buy_income_share": 0.5,
                  "te_pa_buy_reserve_years": 1, "te_pa_buy_points_quarter": 3, "te_pa_over_ceiling_year": 5,
                  "te_pa_cartel_unpaid_year": 5, "te_pa_reg_base_price": 1, "te_pa_ceiling_base": 40,
                  "te_pa_ceiling_posture": 20, "te_pa_strength_calib_factor_1882": 3}
        for name, number in expect.items():
            with self.subTest(name=name):
                self.assertEqual(float(self.values[name][1]), number)
        # Every literal number in the file is named under a comment that says it is a first guess.
        for m in re.finditer(r"^(te_pa_\w+) = (-?[\d.]+)$", text, re.M):
            above = text[:m.start()].rstrip("\n").split("\n")[-6:]
            with self.subTest(name=m.group(1)):
                self.assertTrue(any(line.startswith("#") and "first guess" in line.lower() for line in above), above)
        # The header states the working: the quantiles and the assumption the first run corrects.
        header = text[:text.index("\nte_pa_")]
        for word in ("median 2,122", "75th 23,301", "95th 126,169", "te_pa_strength_calib_factor_1882",
                     "first run"):
            self.assertIn(word, header)

    def test_prices_follow_the_home_price_level(self):
        values = {}
        for fname, _e, _q in HOLDINGS.values():
            values.update(parse(f"common/script_values/{fname}"))
        for h in HOLDINGS:
            for kind in ("price", "upkeep"):
                body = values[f"te_pa_{h}_{kind}_value"][1]
                ops = [k for k, _ in items(body)]
                with self.subTest(holding=h, kind=kind):
                    self.assertEqual(dict(items(body))["value"], f"te_pa_{h}_base_{kind}")
                    self.assertIn(("multiply", "te_pa_point_factor" if kind == "price" else "te_pa_upkeep_factor"),
                                  list(items(body)))
                    if h == "reg":
                        self.assertNotIn("te_pa_price_factor_value", str(body), "Connections take no price level")
                        self.assertNotIn("te_pa_world_factor_value", str(body), "Connections take no world factor")
                    else:
                        # #2747: the home's price level, not the world factor a dominant player sets.
                        self.assertIn(("multiply", "te_pa_price_factor_value"), list(items(body)))
                        self.assertNotIn("te_pa_world_factor_value", str(body))
                    self.assertIn("multiply", ops)
        factor = list(items(self.values["te_pa_world_factor_value"][1]))
        self.assertEqual(factor[0], ("value", "1"))
        self.assertIn("global_var:te_pa_world_factor", str(factor))
        # The price factor reads the home saved for every turn, quarter and action (te_pa_price_lvl_value).
        pf = str(self.values["te_pa_price_factor_value"][1])
        self.assertIn("scope:te_pa_home", pf)
        self.assertIn("te_pa_price_lvl_value", pf)
        self.assertIn("te_pa_goods_factor_value", pf)


class HoldingsTest(unittest.TestCase):
    def test_every_holding_has_its_three_values_and_takes_the_step(self):
        for h, (vfile, efile, quarter) in HOLDINGS.items():
            values = parse(f"common/script_values/{vfile}")
            if h == "reg":
                # the plan names the regulator's base price and upkeep (Connections) among the strength values
                values.update(parse(STRENGTH_VALUES))
            with self.subTest(holding=h):
                for suffix in ("ceiling_value", "base_price", "base_upkeep", "price_value", "upkeep_value",
                               "unpaid_quarter", "in_conn"):
                    self.assertIn(f"te_pa_{h}_{suffix}", values)
                body = re.sub(r"#[^\n]*", "", block(read(f"common/scripted_effects/{efile}"), quarter))
                self.assertIn(f"te_pa_strength_step = {{ H = {h} }}", body)
                self.assertNotIn("te_pa_spend_funds", body, "the step pays the upkeep")
        # The first version's growth is gone, and nothing reads it.
        gone = re.compile(r"\bte_pa_(cartel|reg|found|press|lab|town|cn)_(growth_year|growth_free_year|"
                          r"growth_mos_year|growth_quarter|growth_value|after_growth|after_quarter|fast_mult)\b"
                          r"|\bte_pa_cn_str_after_growth\b|\bte_pa_cartel_cap_value\b|\bte_pa_reg_conn_quarter\b")
        for folder in ("script_values", "scripted_effects", "scripted_triggers"):
            for path in common_files(folder):
                with self.subTest(file=path.name):
                    self.assertIsNone(gone.search(path.read_text(encoding="utf-8-sig")))
        # The concession takes the same step on its slot.
        slot = block(read(ABROAD_EFFECTS), "te_pa_cn_slot_quarter")
        self.assertIn("te_pa_cn_strength_step = { N = $N$ }", slot)
        self.assertNotIn("te_pa_spend_funds", slot)
        step = block(read(STRENGTH_EFFECTS), "te_pa_cn_strength_step")
        for field in ("ceil", "price", "upk", "st"):
            self.assertIn(f"name = te_pa_c$N$_{field} value", step)
        ab = read(ABROAD_EFFECTS)
        for field in ("ceil", "price", "upk", "st"):
            self.assertIn(f"te_pa_ab_copy = {{ N = $N$ FROM = {field} TO = te_pa_ab_{field} }}", ab)
            self.assertIn(f"te_pa_drop = {{ VAR = te_pa_c$N$_{field} }}", ab)
        # Kept as they were: rivalry, Trouble and its wear, Involvement.
        for kept in ("te_pa_cn_rivalry", "te_pa_cn_trouble_value", "te_pa_cn_str_after_wear", "te_pa_cn_involve"):
            self.assertIn(kept, slot)
        # Its legal-basis ceiling term is the basis read this quarter (the Concessions track's C1; its figures are
        # test_private_actors_basis.py's), and the basis is read before the step.
        abroad = parse("common/script_values/te_pa_abroad_values.txt")
        self.assertNotIn("te_pa_ceiling_cn_legal", abroad)
        # (U3: one of the ceiling's terms, summed in te_pa_ct_cn_raw; test_private_actors_ceiling_terms.py)
        self.assertIn("add = te_pa_ct_cn_legal_value",
                      block(read("common/script_values/te_pa_abroad_values.txt"), "te_pa_ct_cn_raw"))
        self.assertLess(slot.index("te_pa_cn_basis_write = yes"), slot.index("te_pa_cn_strength_step = { N = $N$ }"))

    def test_the_step_writes_the_four_figures(self):
        step = block(read(STRENGTH_EFFECTS), "te_pa_strength_step")
        for field, value in (("ceil", "te_pa_$H$_ceiling_value"), ("upk", "te_pa_$H$_upkeep_value"),
                             ("price", "te_pa_$H$_price_value")):
            self.assertIn(f"set_variable = {{ name = te_pa_$H$_{field} value = {value} }}", step)
        self.assertIn("set_variable = { name = te_pa_$H$_st value = 0 }", step)
        unpaid = block(read(STRENGTH_EFFECTS), "te_pa_strength_unpaid")
        self.assertIn("set_variable = { name = te_pa_$H$_st value = 1 }", unpaid)
        self.assertIn("subtract = te_pa_$H$_unpaid_quarter min = 0", unpaid)
        self.assertIn("set_variable = { name = te_pa_$H$_st value = 2 }", step)
        # Each holding's end drops its figures, so the reserve and the row read none; the regulator and the foundation,
        # which no rival presses, drop only those (#2299: a pressure drop there reads names nothing sets).
        # A town and a laboratory, records of which a firm may hold several (step 3 of the holding requests), end through
        # te_pa_rec_strength_drop: the pressure goes only with the last of the kind (the review of PR #2385, B1).
        for h, (_v, efile, _q) in HOLDINGS.items():
            with self.subTest(holding=h):
                drop = {"reg": "te_pa_strength_drop_figures", "found": "te_pa_strength_drop_figures",
                        "town": "te_pa_rec_strength_drop", "lab": "te_pa_rec_strength_drop"}.get(h, "te_pa_strength_drop")
                self.assertIn(f"{drop} = {{ H = {h} }}", read(f"common/scripted_effects/{efile}"))
        self.assertIn("te_pa_strength_drop_figures = { H = $H$ }", block(read(STRENGTH_EFFECTS), "te_pa_strength_drop"))
        rec_drop = block(read("common/scripted_effects/te_pa_rec_effects.txt"), "te_pa_rec_strength_drop")
        self.assertIn("te_pa_strength_drop = { H = $H$ }", rec_drop)
        self.assertIn("te_pa_strength_drop_figures = { H = $H$ }", rec_drop)
        # The cartel's upkeep is never cut by retrenchment.
        trust = parse("common/script_values/te_pa_trust_values.txt")
        self.assertNotIn("te_pa_retrench_cuts", str(trust["te_pa_cartel_upkeep_value"][1]))
        for h in ("press", "found", "lab"):
            values = parse(f"common/script_values/{HOLDINGS[h][0]}")
            self.assertIn("te_pa_retrench_cuts", str(values[f"te_pa_{h}_upkeep_value"][1]))


class BuyingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = read(STRENGTH_EFFECTS)

    def test_buying_is_bounded(self):
        for name, pay in (("te_pa_strength_buy", "te_pa_st_pay_value"),
                          ("te_pa_strength_buy_conn", "te_pa_st_conn_pay_value"),
                          ("te_pa_cn_strength_buy", "te_pa_st_pay_value")):
            body = block(self.text, name)
            with self.subTest(effect=name):
                loop = inner(body, body.index("while = {"))
                count = re.match(r"\s*count = (\S+)\n", loop)
                self.assertIsNotNone(count, "a fixed count, no unbounded loop")
                self.assertIn(count.group(1), ("$N$", "te_pa_buy_points_quarter"))
                self.assertNotIn("limit", loop.split("\n")[1])
                self.assertIn(f"set_variable = {{ name = te_pa_st_pay value = {pay} }}", loop)
                self.assertIn("te_pa_v_st_s < te_pa_v_st_ceil", loop)
                self.assertIn("te_pa_v_st_pay > 0", loop)
                self.assertIn("value = te_pa_st_after_pay }", loop)
                if name != "te_pa_strength_buy_conn":
                    self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_v_st_pay USE = points }", loop)
        # What a step pays: the price of the room below the ceiling (a point at most), no more than the budget left and
        # no more than what it holds above the reserve.
        values = parse(STRENGTH_VALUES)
        for name, budget, reserve, held in (("te_pa_st_pay_value", "te_pa_v_st_budget", "te_pa_v_st_reserve", "te_pa_v_funds"),
                                            ("te_pa_st_conn_pay_value", "te_pa_v_st_conn_budget",
                                             "te_pa_v_st_conn_reserve", "te_pa_v_conn")):
            ops = list(items(values[name][1]))
            with self.subTest(value=name):
                self.assertEqual(ops[:2], [("value", "te_pa_v_st_amt"), ("multiply", "te_pa_st_room")])
                self.assertIn(("max", budget), ops)
                above = [v for k, v in ops if k == "max" and isinstance(v, dict)]
                self.assertEqual(dict(items(above[0])), {"value": held, "subtract": reserve})
                self.assertIn(("min", "0"), ops)

    def test_a_dear_point_is_bought_in_part(self):
        """A point that costs more than what is left of the budget is bought in part, so a firm whose half-quarter
        income is below a point's price still climbs (the median firm of the 1882 snapshot)."""
        values = parse(STRENGTH_VALUES)

        def run(env, name):
            return evaluate(values[name][1], env, values)
        env = {"te_pa_v_st_s": 30, "te_pa_v_st_ceil": 40, "te_pa_v_st_amt": 195.0, "te_pa_v_st_budget": 88.0,
               "te_pa_v_funds": 1000.0, "te_pa_v_st_reserve": 500.0}
        pay = run(env, "te_pa_st_pay_value")
        self.assertAlmostEqual(pay, 88.0)
        env["te_pa_v_st_pay"] = pay
        self.assertAlmostEqual(run(env, "te_pa_st_after_pay"), 30 + 88 / 195)
        # the reserve binds before the budget
        env.update({"te_pa_v_funds": 550.0})
        self.assertAlmostEqual(run(env, "te_pa_st_pay_value"), 50.0)
        # at the ceiling's fraction it pays for that much only, and stops at the ceiling
        env.update({"te_pa_v_st_s": 39.5, "te_pa_v_funds": 10000.0, "te_pa_v_st_budget": 1000.0})
        pay = run(env, "te_pa_st_pay_value")
        self.assertAlmostEqual(pay, 97.5)
        env["te_pa_v_st_pay"] = pay
        self.assertAlmostEqual(run(env, "te_pa_st_after_pay"), 40)
        # nothing left of the budget, or nothing above the reserve: nothing paid
        env.update({"te_pa_v_st_s": 30, "te_pa_v_st_budget": 0.0})
        self.assertEqual(run(env, "te_pa_st_pay_value"), 0)
        env.update({"te_pa_v_st_budget": 100.0, "te_pa_v_funds": 400.0})
        self.assertEqual(run(env, "te_pa_st_pay_value"), 0)

        # Every while in the file has a fixed count.
        for m in re.finditer(r"while = \{", self.text):
            self.assertRegex(inner(self.text, m.start()), r"^\s*count = ")
        # The callers' counts: three a quarter, the roll-over's bound at the turn.
        quarter = block(self.text, "te_pa_strength_buy_quarter")
        self.assertIn("te_pa_strength_buy_order = { N = te_pa_buy_points_quarter }", quarter)
        self.assertIn("te_pa_strength_buy_conn = { H = reg N = te_pa_buy_points_quarter }", quarter)
        self.assertIn("te_pa_strength_buy_order = { N = te_pa_rollover_points }", block(self.text, "te_pa_strength_rollover"))
        self.assertLessEqual(float(values["te_pa_rollover_points"][1]), 20)
        # The quarter's budget is half of its income.
        budget = list(items(values["te_pa_st_budget_value"][1]))
        self.assertEqual(budget[:2], [("value", "te_pa_st_income_quarter"), ("multiply", "te_pa_buy_income_share")])
        start = block(self.text, "te_pa_strength_quarter_start")
        self.assertIn("set_variable = { name = te_pa_st_budget value = te_pa_st_budget_value }", start)
        # The reserve: a year's upkeep of every holding paid in Funds, its concessions too.
        reserve = values["te_pa_st_reserve_value"][1]
        for h in ("cartel", "press"):
            self.assertIn(f"te_pa_v_{h}_upk", str(reserve))
        # step 3 of the holding requests: a town's, foundation's and laboratory's are every record's, else the loaded
        # one's (te_pa_rec_upk_<h>_value)
        rec_values = parse("common/script_values/te_pa_rec_values.txt")
        for h in ("found", "town", "lab"):
            self.assertIn(f"te_pa_rec_upk_{h}_value", str(reserve))
            self.assertIn(f"te_pa_v_{h}_upk", str(rec_values[f"te_pa_rec_upk_{h}_value"][1]))
            self.assertIn(f"var:te_pa_rec_{h}_upk", str(rec_values[f"te_pa_rec_upk_{h}_value"][1]))
        self.assertIn("te_pa_v_cn_upk_sum", str(reserve))
        self.assertIn(("multiply", "te_pa_buy_reserve_years"), list(items(reserve)))
        # a concession's part is what it needs of the firm's Funds, its upkeep less the quarter's pay and at least 0
        # (te_pa_cn_need), never its whole upkeep: one that pays for itself holds back nothing from the points at home
        step = block(read("common/scripted_effects/te_pa_strength_effects.txt"), "te_pa_cn_strength_step")
        self.assertIn("change_variable = { name = te_pa_cn_upk_sum add = { value = scope:te_pa_cn_state.var:te_pa_cn_need "
                      "min = 0 } }", step)
        self.assertNotIn("te_pa_cn_upk_sum add = te_pa_v_st_amt", step)
        self.assertLess(step.index("set_variable = { name = te_pa_cn_need value = te_pa_cn_settle_need_value }"),
                        step.index("te_pa_cn_upk_sum add"))
        self.assertLess(step.index("te_pa_cn_upk_sum add"), step.index("remove_variable = te_pa_cn_need"))

    def test_income_comes_before_the_holdings(self):
        walk = block(read(CORE_EFFECTS), "te_pa_quarter")
        walk = inner(walk, walk.rfind("every_company = {", 0, walk.index("te_pa_accrue = yes")))
        order = ["te_pa_accrue = yes", "te_pa_strength_quarter_start = yes", "te_pa_drop = { VAR = te_pa_rl_cap_raise }",
                 "te_pa_cartel_quarter = yes", "te_pa_politics_firm_quarter = yes", "te_pa_tech_firm_quarter = yes",
                 "te_pa_spend_funds = { AMOUNT = te_pa_arb_cost_value USE = labor }", "te_pa_strength_buy_quarter = yes",
                 "te_pa_abroad_firm_quarter = yes", "te_pa_row_sync = yes"]
        at = [walk.index(line) for line in order]
        self.assertEqual(at, sorted(at))
        self.assertEqual(walk.count("te_pa_accrue = yes"), 1)

    def test_the_goal_holding_buys_first(self):
        order = block(self.text, "te_pa_strength_buy_order")
        # the late-era holdings (te_pa_late_effects.txt): the Launch Provider first under A Technical Lead, before the
        # laboratory, the Security Contractor first under Security of Its Assets Abroad, and both last under the others
        for goal, first in ((3, "sec"), (4, "lob"), (5, "dat"), (6, "town"), (7, "lch")):
            at = order.index(f"var:te_pa_goal ?= {goal}")
            branch = inner(order, order.rfind("if = {", 0, at))
            # step 3 of the holding requests: a town, foundation and laboratory buy on each record (te_pa_rec_buy)
            buys = re.findall(r"te_pa_(?:strength|rec)_buy = \{ H = (\w+) N = \$N\$ \}", branch)
            with self.subTest(goal=goal):
                self.assertEqual(buys[0], first)
                self.assertEqual(sorted(buys), sorted(["cartel", "found", "press", "lab", "town", "lch", "sec", "lob", "dat", "off"]))
                # after the first, the late ones close every branch in their fixed order
                late = [h for h in ("lch", "sec", "lob", "dat", "off") if h != first]
                self.assertEqual(buys[-len(late):], late)
                if goal == 7:
                    self.assertEqual(buys[1], "lab")
                elif goal == 4:
                    self.assertEqual(buys[1], "press")
                elif goal == 5:
                    self.assertEqual(buys[1], "cartel")
        self.assertNotIn("H = reg", order)

    def test_every_spend_names_its_use(self):
        calls = 0
        for folder in ("scripted_effects", "scripted_triggers", "script_values"):
            for path in common_files(folder):
                text = path.read_text(encoding="utf-8-sig")
                for m in re.finditer(r"te_pa_spend_funds = \{([^{}]*)\}", text):
                    if text[m.start() - 1] == "\n":
                        continue  # its definition
                    calls += 1
                    args = dict(re.findall(r"(\w+) = (\S+)", m.group(1)))
                    with self.subTest(file=path.name, call=m.group(0)):
                        self.assertEqual(set(args), {"AMOUNT", "USE"})
                        self.assertIn(args["USE"], USES)
        self.assertGreaterEqual(calls, 20)
        spend = block(read(TRUST_EFFECTS), "te_pa_spend_funds")
        self.assertIn("change_variable = { name = te_pa_out_$USE$_acc add = var:te_pa_spend_amt }", spend)
        self.assertLess(spend.index("set_variable = { name = te_pa_out_$USE$_acc value = 0 }"),
                        spend.index("change_variable = { name = te_pa_out_$USE$_acc"), "set before change")

    def test_regulator_is_paid_in_connections(self):
        values = parse("common/script_values/te_pa_trust_values.txt")
        values.update(parse("common/script_values/te_pa_politics_values.txt"))
        values.update(parse("common/script_values/te_pa_tech_values.txt"))
        values.update(parse("common/script_values/te_pa_workforce_values.txt"))
        for h in HOLDINGS:
            with self.subTest(holding=h):
                self.assertEqual(values[f"te_pa_{h}_in_conn"][1], "1" if h == "reg" else "0")
        step = block(self.text, "te_pa_strength_step")
        conn = inner(step, step.rfind("if = {", 0, step.index("limit = { te_pa_$H$_in_conn > 0 }")))
        self.assertIn("set_variable = { name = te_pa_st_amt value = te_pa_$H$_upkeep_value }", conn)
        conn = conn[:conn.index("\n\telse = {")] if "\n\telse = {" in conn else conn
        for name, body in (("te_pa_strength_step", conn), ("te_pa_strength_buy_conn",
                                                           block(self.text, "te_pa_strength_buy_conn"))):
            with self.subTest(effect=name):
                self.assertIn("te_pa_conn_set = { TO = te_pa_conn_after_st", body)
                self.assertNotIn("te_pa_funds", body)
                self.assertNotIn("te_pa_spend_funds", body)
        # The capture costs Connections, and the regulator's old payment is gone.
        capture = block(read(TRUST_EFFECTS), "te_pa_do_capture_reg")
        self.assertIn("te_pa_conn_after_capture", capture)
        self.assertNotIn("te_pa_funds", capture)
        self.assertNotIn("te_pa_conn_after_reg", read("common/script_values/te_pa_trust_values.txt"))

    def test_above_ceiling_wears_down_never_zeroes(self):
        """Review Focus 3: a holding from the first version above its new ceiling wears down at 5 a year, floored at
        the ceiling; no branch sets a strength to 0 because of a ceiling."""
        values = parse(STRENGTH_VALUES)
        wear = list(items(values["te_pa_st_after_wear"][1]))
        self.assertEqual(wear[0], ("value", "te_pa_v_st_s"))
        cut = dict(items(dict(wear)["subtract"]))
        self.assertEqual(cut, {"value": "te_pa_over_ceiling_year", "divide": "te_pa_quarters_a_year"})
        self.assertIn(("min", "te_pa_v_st_ceil"), wear)
        for name, var in (("te_pa_strength_step", "te_pa_$H$"), ("te_pa_cn_strength_step", "te_pa_cn_w_str")):
            body = block(self.text, name)
            with self.subTest(step=name):
                at = body.index("limit = { te_pa_v_st_s > te_pa_v_st_ceil }")
                branch = inner(body, body.rfind("if = {", 0, at))
                self.assertIn(f"set_variable = {{ name = {var} value = te_pa_st_after_wear }}", branch)
        # No strength is set to 0 anywhere in the step's file.
        self.assertIsNone(re.search(r"name = te_pa_(\$H\$|cn_w_str) value = 0 \}", self.text))
        self.assertIsNone(re.search(r"max = 0\b", read(STRENGTH_VALUES)))

    def test_cartel_waits_for_the_first_power_read(self):
        """Review Focus 3: the cartel's end test and its ceiling read te_pa_v_power, whose fallback is the share."""
        quarter = block(read(TRUST_EFFECTS), "te_pa_cartel_quarter")
        self.assertEqual(re.findall(r"(\S+) < te_pa_cartel_end_value", quarter), ["te_pa_v_power"])
        self.assertLess(quarter.index("te_pa_cartel_end_value"), quarter.index("te_pa_strength_step = { H = cartel }"))
        # Issue #2160: the ceiling is the bare one less its rivals' pressure (test_private_actors_rivals.py).
        trust = parse("common/script_values/te_pa_trust_values.txt")
        self.assertEqual(list(items(trust["te_pa_cartel_ceiling_value"][1]))[0], ("value", "te_pa_cartel_ceiling_bare"))
        # U3: the bare ceiling is its terms' sum (test_private_actors_ceiling_terms.py), the first Market Power × 100.
        ceiling = list(items(trust["te_pa_cartel_ceiling_bare"][1]))
        self.assertEqual(ceiling[0], ("value", "te_pa_ct_cartel_raw"))
        self.assertEqual(list(items(trust["te_pa_ct_cartel_raw"][1]))[0], ("value", "te_pa_ct_cartel_power_value"))
        power_term = list(items(trust["te_pa_ct_cartel_power_value"][1]))
        self.assertEqual(power_term[:2], [("value", "te_pa_v_power"), ("multiply", "100")])
        power = list(items(parse("common/script_values/te_pa_core_values.txt")["te_pa_v_power"][1]))
        self.assertEqual(power[0], ("value", "te_pa_v_share"))
        # A chartered cartel stays permanent: never below its starting strength.
        self.assertIn("te_pa_v_cartel < te_pa_cartel_start", quarter)


# Paid verbs that mark no shortage of Funds: the rivals' four (issue #2160; the review's finding 5, 2026-11-30).
# F6 of the 2026-12-07 play-test feedback: the laboratory's quarter grant, which its upkeep mostly pays for
UNNOTED = {"undercut", "press_war", "hire_away", "stir_town", "lab_research"}


class RolloverTest(unittest.TestCase):
    def test_rollover_waits_on_the_shortage_mark(self):
        effects = "\n".join(p.read_text(encoding="utf-8-sig") for p in common_files("scripted_effects"))
        noted = set(re.findall(r"te_pa_note_short = \{ VERB = (\w+) \}", effects))
        twins = 0
        for path in common_files("scripted_triggers"):
            text = path.read_text(encoding="utf-8-sig")
            for m in re.finditer(r"^te_pa_can_(\w+) = \{", text, re.M):
                verb, body = m.group(1), block(text, f"te_pa_can_{m.group(1)}")
                if verb == "afford" or verb.endswith("_but_money"):
                    continue
                if "te_pa_v_funds" not in body and "te_pa_can_afford" not in body:
                    continue
                twins += 1
                with self.subTest(verb=verb):
                    lines = [line.strip() for line in body.strip().split("\n")]
                    self.assertEqual(lines[0], f"te_pa_can_{verb}_but_money = yes")
                    self.assertEqual(len(lines), 2, "the twin and the money, nothing else")
                    twin = block(text, f"te_pa_can_{verb}_but_money")
                    self.assertNotIn("te_pa_v_funds >=", twin)
                    self.assertNotIn("te_pa_can_afford", twin)
                    if verb in UNNOTED:
                        # Pressing a rival is done only with money the firm has no better use for: it never saves up
                        # for one, so its turn's roll-over goes ahead (issue #2160, test_private_actors_rivals.py).
                        self.assertNotIn(verb, noted)
                        continue
                    self.assertIn(verb, noted)
                    # Each list that tries the verb notes it first.
                    for lm in re.finditer(rf"limit = \{{ te_pa_can_{verb} = yes \}}", effects):
                        owner = [o for o in re.finditer(r"^(\w+) = \{", effects[:lm.start()], re.M)][-1]
                        body_ = effects[owner.end():lm.start()]
                        self.assertIn(f"te_pa_note_short = {{ VERB = {verb} }}", body_, owner.group(1))
        self.assertGreaterEqual(twins, 13)
        note = block(read(STRENGTH_EFFECTS), "te_pa_note_short")
        self.assertIn("te_pa_can_$VERB$_but_money = yes", note)
        self.assertIn("te_pa_can_$VERB$ = no", note)
        self.assertIn("set_variable = { name = te_pa_short_of_funds value = 1 }", note)
        # The turn clears the mark before te_pa_act and rolls over after it.
        turn = block(read(CORE_EFFECTS), "te_pa_turn")
        self.assertLess(turn.index("te_pa_short_clear = yes"), turn.index("te_pa_act = yes"))
        self.assertLess(turn.index("te_pa_act = yes"), turn.index("te_pa_strength_rollover = yes"))
        self.assertIn("te_pa_drop = { VAR = te_pa_short_of_funds }", block(read(STRENGTH_EFFECTS), "te_pa_short_clear"))
        rollover = block(read(STRENGTH_EFFECTS), "te_pa_strength_rollover")
        limit = inner(rollover, rollover.index("limit = {"))
        self.assertIn("NOT = { has_variable = te_pa_short_of_funds }", limit)
        self.assertIn("set_variable = { name = te_pa_st_reserve value = te_pa_st_reserve_value }", rollover)


class RowTest(unittest.TestCase):
    def test_secret_holdings_copy_nothing(self):
        sync = block(read(CORE_EFFECTS), "te_pa_row_sync")
        values = parse(STRENGTH_VALUES)
        # pa7: a cartel is always known, so only the regulator is copied as the state knows it; the cartel's fields
        # are copied as they stand, as the open holdings' are.
        for h in ("reg",):
            for field in ("ceil", "price", "upk", "st"):
                with self.subTest(holding=h, field=field):
                    self.assertIn(f"set_variable = {{ name = te_pa_{h}_{field}_shown value = te_pa_{h}_{field}_shown_value }}",
                                  sync)
                    self.assertIn(f"te_pa_copy_from = {{ FIRM = te_pa_sync_firm FROM = te_pa_{h}_{field}_shown "
                                  f"TO = te_pa_r_{h}_{field} }}", sync)
                    shown = list(items(values[f"te_pa_{h}_{field}_shown_value"][1]))
                    self.assertEqual(shown[0], ("value", "0"))
                    branch = dict(items(dict(shown)["if"]))
                    self.assertIn(f"te_pa_{h}_known", str(branch["limit"]))
                    self.assertEqual(branch["value"], f"var:te_pa_{h}_{field}")
        for h in ("cartel", "press", "found", "town", "lab"):
            for field in ("ceil", "price", "upk", "st"):
                with self.subTest(holding=h, field=field):
                    self.assertIn(f"te_pa_copy_from = {{ FIRM = te_pa_sync_firm FROM = te_pa_{h}_{field} "
                                  f"TO = te_pa_r_{h}_{field} }}", sync)
                    self.assertNotIn(f"te_pa_{h}_{field}_shown_value", values)


def _dy(s, q0, ceil, values):
    """te_pa_st_dy_value worked by hand from its parsed body: the change times four, held to its bounds, rounded."""
    env = {"te_pa_v_st_s": s, "te_pa_v_st_q0": q0, "te_pa_v_st_ceil": ceil, "te_pa_quarters_a_year": 4,
           "te_pa_st_dy_to_ceil": ceil - s, "te_pa_st_dy_to_zero": -s}

    def num(x):
        return env[x] if x in env else float(x)

    def holds(limit):
        for key, value in items(limit):
            a, b = num(key), num(value[1] if isinstance(value, tuple) else value)
            if not (a > b):
                return False
        return True

    def run(body, v):
        took = False
        for key, value in items(body):
            if key == "value":
                v = num(value)
            elif key == "subtract":
                v -= num(value)
            elif key == "multiply":
                v *= num(value)
            elif key == "min":
                v = max(v, num(value))
            elif key == "max":
                v = min(v, num(value))
            elif key == "round":
                v = float(round(v))
            elif key == "if":
                took = False
                if holds(dict(items(value))["limit"]):
                    v, took = run(value, v)[0], True
            elif key == "else_if":
                if not took and holds(dict(items(value))["limit"]):
                    v, took = run(value, v)[0], True
            elif key == "else":
                if not took:
                    v = run(value, v)[0]
                took = False
        return v, took

    return run(values["te_pa_st_dy_value"][1], 0.0)[0]


class TrendTest(unittest.TestCase):
    """The QoL pass's holding deltas: the card's "+3/yr" beside the strength and the ceiling."""

    @classmethod
    def setUpClass(cls):
        cls.text = read(STRENGTH_EFFECTS)
        cls.values = parse(STRENGTH_VALUES)

    def dy(self, s, q0, ceil):
        return _dy(s, q0, ceil, self.values)

    def test_the_pace_and_its_bounds(self):
        # buying two points a quarter, well below the ceiling: eight a year
        self.assertEqual(self.dy(32, 30, 60), 8)
        # bought to the ceiling this quarter: it stays there
        self.assertEqual(self.dy(60, 58, 60), 0)
        # two points short of the ceiling at three a quarter: two more this year, then it stops
        self.assertEqual(self.dy(58, 55, 60), 2)
        # unpaid at five a year
        self.assertEqual(self.dy(38.75, 40, 60), -5)
        # above its ceiling, worn down: five a year, but no lower than the ceiling
        self.assertEqual(self.dy(50.75, 52, 40), -5)
        self.assertEqual(self.dy(41, 42.25, 40), -1)
        # no ceiling read yet (a save's holding before its first quarter): only the floor holds it
        self.assertEqual(self.dy(2.75, 4, 0), -3)
        # nothing moved
        self.assertEqual(self.dy(45, 45, 60), 0)

    def test_the_step_marks_the_start_and_the_quarter_ends_it(self):
        step = block(self.text, "te_pa_strength_step")
        first = step.strip().splitlines()[0:3]
        self.assertTrue(any("name = te_pa_$H$_q0 value = te_pa_v_$H$" in line for line in first), first)
        buy = block(self.text, "te_pa_strength_buy_quarter")
        guarded = inner(buy, buy.index("if = {"))
        for h in HOLDINGS:
            with self.subTest(holding=h):
                # step 3 of the holding requests: a town's, foundation's and laboratory's on each record (te_pa_rec_trend)
                call = (f"te_pa_rec_trend = {{ H = {h} }}" if h in ("found", "town", "lab")
                        else f"te_pa_strength_trend = {{ H = {h} }}")
                self.assertIn(call, buy)
                # after the buying and outside the retrenching guard: a retrenching firm's holdings decay, and say so
                self.assertNotIn(call, guarded)
                self.assertGreater(buy.index(call), buy.index("te_pa_strength_buy_conn"))
        trend = block(self.text, "te_pa_strength_trend")
        self.assertIn("name = te_pa_$H$_dy value = te_pa_st_dy_value", trend)
        self.assertIn("remove_variable = te_pa_$H$_q0", trend)
        drop = block(self.text, "te_pa_strength_drop_figures")
        for field in ("q0", "dy"):
            self.assertIn(f"te_pa_drop = {{ VAR = te_pa_$H$_{field} }}", drop)

    def test_a_concession_measures_from_its_last_quarter(self):
        trend = block(self.text, "te_pa_cn_trend")
        self.assertIn("var:te_pa_c$N$_prev", trend)
        self.assertIn("name = te_pa_c$N$_dy value = te_pa_st_dy_value", trend)
        self.assertIn("name = te_pa_c$N$_prev value = te_pa_v_st_s", trend)
        abroad = read(ABROAD_EFFECTS)
        quarter = block(abroad, "te_pa_cn_slot_quarter")
        # its start is the quarter's first reading, its trend taken after the wear and the save
        self.assertLess(quarter.index("te_pa_cn_load"), quarter.index("name = te_pa_cn_w_q0"))
        self.assertLess(quarter.index("te_pa_cn_save = { N = $N$ }"), quarter.index("te_pa_cn_trend = { N = $N$ }"))
        self.assertLess(quarter.index("te_pa_cn_str_after_wear"), quarter.index("te_pa_cn_trend = { N = $N$ }"))
        drop = block(abroad, "te_pa_cn_slot_drop")
        for field in ("dy", "prev"):
            self.assertIn(f"te_pa_drop = {{ VAR = te_pa_c$N$_{field} }}", drop)
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_w_q0 }", block(abroad, "te_pa_cn_unload"))
        fill = block(abroad, "te_pa_ab_row_fill")
        self.assertIn("te_pa_ab_copy = { N = $N$ FROM = dy TO = te_pa_ab_dy }", fill)

    def test_the_row_holds_it_unset_until_measured_and_while_secret(self):
        sync = block(read(CORE_EFFECTS), "te_pa_row_sync")
        # pa7: only the regulator can be secret; a cartel's trend is copied as it stands
        for h in ("reg",):
            with self.subTest(holding=h):
                # unset while secret or not yet measured, else the trend as it stands
                self.assertRegex(sync, rf"te_pa_drop = \{{ VAR = te_pa_{h}_dy_shown \}}\s*if = \{{\s*limit = \{{\s*"
                                       rf"var:te_pa_{h}_known \?= 1\s*has_variable = te_pa_{h}_dy\s*\}}\s*"
                                       rf"set_variable = \{{ name = te_pa_{h}_dy_shown value = var:te_pa_{h}_dy \}}")
                self.assertIn(f"te_pa_copy_scope = {{ FIRM = te_pa_sync_firm FROM = te_pa_{h}_dy_shown "
                              f"TO = te_pa_r_{h}_dy }}", sync)
        for h in ("cartel", "press", "found", "town", "lab"):
            with self.subTest(holding=h):
                self.assertIn(f"te_pa_copy_scope = {{ FIRM = te_pa_sync_firm FROM = te_pa_{h}_dy TO = te_pa_r_{h}_dy }}",
                              sync)


if __name__ == "__main__":
    unittest.main()
