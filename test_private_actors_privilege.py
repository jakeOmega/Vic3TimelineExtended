"""Private Actors, concessions: privilege, the host's cost, frontier trade, the old yields and the expel term (spec
docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.5, "What it yields", "A trading post
pays" and "What the host gets"; plan docs/superpowers/plans/2026-11-29-private-actors-concessions.md Task C3, with its
note of 2026-11-29: the owner's "Agreed - size against upkeep").

What is pinned here:

- a concession's privilege a quarter is its own upkeep that quarter at its strength (the strength rules' upkeep value
  before a Restrained firm's multiplier) times a multiple: 0.75 with no real property behind it, rising with the home
  investors' levels of the firm's building types in the state to 1.5 at four levels, the levels read only under a
  basis for real investment (codes 1 to 3); a balance guideline, moved deliberately;
- no basis, a protector's flag or the frontier: no privilege (P8, Review Focus 1); a trading post pays frontier
  trade at half its upkeep instead, new money under its own source (P15, Review Focus 4), and none kept quietly;
- the firm is paid at its slot's quarter through te_pa_income (source conc; a quiet one's sum also to the hidden
  tally, so the row shows it as retained earnings); the host pays only through one country modifier, Concession
  Privileges, refreshed from its own quarter (P11), removed before it is added, mirrored in the Budget Breakdown's
  Energy and Industry Programs (P12), taken by the teardown (Review Focus 5);
- the old multiplier on retained earnings is gone (te_pa_cn_funds_factor and its parts); te_pa_cn_yield stays;
- an AI host's lean to expel counts what the concession costs it, reason 5;
- the self-check cn_privilege_cost has its play-test row;
- privilege and trade are paid, and the host charged, only for a quarter whose upkeep was paid (the correction of
  2026-11-29): the quarter is priced before its upkeep is charged, the two settle together (the firm needs Funds only
  for the upkeep less what the concession pays it), retrenchment leaves a concession that pays for itself alone, and
  income and spending are still recorded whole.

Run: .venv/bin/python -m pytest test_private_actors_privilege.py -q
"""

import re
import sys
import unittest

from test_private_actors_basis import EFFECTS, ROOT, VALUES, block, get, items, parse, text, walk

sys.path.insert(0, str(ROOT))

from scripts.generators import gen_budget_breakdown  # noqa: E402

STRENGTH_VALUES = "common/script_values/te_pa_strength_values.txt"
STRENGTH_EFFECTS = "common/scripted_effects/te_pa_strength_effects.txt"
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
TRUST_EFFECTS = "common/scripted_effects/te_pa_trust_effects.txt"
MODIFIERS = "common/static_modifiers/te_pa_modifiers.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"
SEAM_PLAN = "docs/superpowers/plans/2026-11-28-private-actors-second-pass.md"
MODIFIER = "te_pa_cn_host_privileges"

OPS = ("value", "add", "subtract", "multiply", "divide", "min", "max")


def all_values() -> dict:
    out = {}
    for rel in (STRENGTH_VALUES, CORE_VALUES, VALUES):
        out.update(parse(rel))
    return out


class Model:
    """A script value's arithmetic with its if / else_if / else chains, for the forms these values use. `env` holds
    the scope's variables (absent: unset) and overrides for named values (a generated reading, the host's GDP)."""

    def __init__(self, values: dict, env: dict):
        self.values, self.env = values, env

    def term(self, v):
        if isinstance(v, (dict, list)):
            return self.run(v, 0.0)
        if v in self.env:
            return float(self.env[v])
        if re.fullmatch(r"-?[\d.]+", v):
            return float(v)
        if v.startswith("var:"):
            return float(self.env[v[4:]])
        body = self.values[v][1]
        return self.term(body)

    def holds(self, limit) -> bool:
        for key, op, value in items(limit):
            if key == "has_variable":
                ok = value in self.env
            elif key == "has_global_variable":
                ok = False
            elif key in ("NOT", "AND", "OR"):
                if key == "NOT":
                    ok = not self.holds(value)
                elif key == "AND":
                    ok = self.holds(value)
                else:
                    ok = any(self.holds({k: (o, v)}) for k, o, v in items(value))
            else:
                if key.startswith("var:"):
                    name = key[4:]
                    if name not in self.env:
                        if op != "?=":
                            raise AssertionError(f"unguarded read of {name}")
                        ok = False
                        if not ok:
                            return False
                        continue
                    have = float(self.env[name])
                elif key in self.env and value in ("yes", "no"):
                    ok = self.env[key] == (value == "yes")
                    if not ok:
                        return False
                    continue
                else:
                    have = self.term(key)
                want = self.term(value)
                ok = {"?=": have == want, "=": have == want, ">": have > want, ">=": have >= want,
                      "<": have < want, "<=": have <= want}[op]
            if not ok:
                return False
        return True

    def run(self, body, start: float) -> float:
        out, taken = start, None
        for key, _op, v in items(body):
            if key in OPS:
                t = self.term(v)
                out = {"value": lambda: t, "add": lambda: out + t, "subtract": lambda: out - t,
                       "multiply": lambda: out * t, "divide": lambda: out / t, "min": lambda: max(out, t),
                       "max": lambda: min(out, t)}[key]()
            elif key == "if":
                taken = self.holds(get(v, "limit"))
                if taken:
                    out = self.run(v, out)
            elif key == "else_if":
                if not taken and self.holds(get(v, "limit")):
                    taken = True
                    out = self.run(v, out)
            elif key == "else":
                if not taken:
                    out = self.run(v, out)
                taken = None
        return out

    def value(self, name: str) -> float:
        return self.term(name)


def slot(code, kind=1, s=50, levels=0, **more) -> dict:
    """The work variables of a loaded slot at strength s, with its strength staged for the upkeep curve, the home's
    owned levels staged as pay_write stages them, and the home at 1836's price level."""
    env = {"te_pa_cn_w_str": s, "te_pa_st_s": s, "te_pa_cn_w_kind": kind, "te_pa_cn_lv_now": levels,
           "te_pa_price_factor_value": 1}
    if code is not None:
        env["te_pa_cn_w_basis"] = code
    env.update(more)
    return env


class PrivilegeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = all_values()
        cls.effects = text(EFFECTS)

    def at(self, name, env):
        return Model(self.values, env).value(name)

    def upkeep(self, s):
        return self.at("te_pa_cn_upkeep_gross_value", slot(1, s=s))

    def test_privilege_follows_the_basis(self):
        weeks = self.at("te_pa_cn_weeks_quarter", {})
        self.assertEqual(weeks, 13)
        up = self.upkeep(50)
        for code in (1, 2, 3):
            with self.subTest(code=code):
                self.assertAlmostEqual(self.at("te_pa_cn_priv_week_value", slot(code, levels=4)) * weeks, up * 1.5)
                self.assertAlmostEqual(self.at("te_pa_cn_priv_week_value", slot(code, levels=0)) * weeks, up * 0.75)
        # a licence alone (Corporate Concessions, the open world): the base multiple, whatever is owned there
        for code in (4, 5):
            with self.subTest(code=code):
                self.assertAlmostEqual(self.at("te_pa_cn_priv_week_value", slot(code, levels=4)) * weeks, up * 0.75)
        # the levels are read only where a basis licenses real investment, and only in the quarter's pay_write
        write = block(self.effects, "te_pa_cn_slot_quarter")
        read = write.index("te_pa_gen_cn_owned_levels")
        limit = write.rindex("limit = {", 0, read)
        self.assertIn("var:te_pa_cn_w_basis >= 1", write[limit:read])
        self.assertIn("var:te_pa_cn_w_basis <= 3", write[limit:read])
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_lv_now }", write)
        mult = block(text(VALUES), "te_pa_cn_priv_mult_value")
        self.assertIn("var:te_pa_cn_w_basis <= 3", mult)
        # a Restrained firm's upkeep multiplier does not raise what the host pays
        gross = block(text(VALUES), "te_pa_cn_upkeep_gross_value")
        self.assertNotIn("te_pa_posture", gross)
        self.assertNotIn("te_pa_retrench", gross)
        self.assertIn("value = te_pa_cn_upkeep_gross_value", block(text(VALUES), "te_pa_cn_upkeep_value"))
        # under a protector's flag it yields to the protector, not the firm (te_pa_cn_tally's test)
        self.assertEqual(self.at("te_pa_cn_priv_week_value", slot(2, levels=4, te_pa_cn_w_flag=1)), 0)

    def test_no_privilege_without_a_basis(self):
        # Review Focus 1, P8: a basis that ends pays nothing, and the quarter's own reading is the one used
        for code in (None, 0):
            with self.subTest(code=code):
                self.assertEqual(self.at("te_pa_cn_priv_week_value", slot(code, levels=4)), 0)
                self.assertEqual(self.at("te_pa_cn_trade_week_value", slot(code, kind=2)), 0)
        self.assertEqual(self.at("te_pa_cn_priv_week_value", slot(2, s=0, levels=4)), 0)
        quarter = block(self.effects, "te_pa_cn_slot_quarter")
        self.assertLess(quarter.index("te_pa_cn_basis_write = yes"), quarter.index("set_variable = { name = te_pa_cn_w_pw value = te_pa_cn_priv_week_value }"))
        self.assertLess(quarter.index("set_variable = { name = te_pa_cn_w_pw value = te_pa_cn_priv_week_value }"), quarter.index("te_pa_cn_save = { N = $N$ }"))
        for body in (quarter, block(text(STRENGTH_EFFECTS), "te_pa_cn_strength_step")):
            self.assertNotIn("te_pa_cn_has_basis", body, "the saved basis is last quarter's")
        for name in ("te_pa_cn_priv_week_value", "te_pa_cn_trade_week_value", "te_pa_cn_priv_mult_value"):
            self.assertNotIn("te_pa_cn_has_basis", block(text(VALUES), name))

    def test_a_frontier_pays_trade_not_privilege(self):
        # Review Focus 4: a decentralized host has no budget to charge; its trading post pays new money
        up = self.upkeep(50)
        weeks = self.at("te_pa_cn_weeks_quarter", {})
        self.assertEqual(self.at("te_pa_cn_priv_week_value", slot(6, kind=2, levels=4)), 0)
        self.assertAlmostEqual(self.at("te_pa_cn_trade_week_value", slot(6, kind=2)) * weeks, up * 0.5)
        self.assertEqual(float(self.values["te_pa_cn_trade_mult"][1]), 0.5)
        for code in (1, 2, 3, 4, 5):
            self.assertEqual(self.at("te_pa_cn_trade_week_value", slot(code, kind=1)), 0)
        self.assertEqual(self.at("te_pa_cn_trade_week_value", slot(6, kind=2, te_pa_cn_w_flag=1)), 0)
        # well under privilege at the same strength
        self.assertLess(0.5, float(self.values["te_pa_cn_priv_mult_base"][1]))
        # kept quietly, it pays no trade (its home believes it closed, and a post would name the firm)
        write = block(self.effects, "te_pa_cn_slot_quarter")
        tw = write.index("name = te_pa_cn_w_tw value = te_pa_cn_trade_week_value")
        self.assertIn("NOT = { te_pa_cn_is_quiet = { N = $N$ } }", write[write.rindex("limit = {", 0, tw):tw])

    def test_privilege_is_sized_against_upkeep(self):
        """The owner's sizing (2026-11-29): privilege is the concession's own upkeep times its multiple. A balance
        guideline: moved deliberately, with an "Intended balance" note in the pull request."""
        base, full = (float(self.values[n][1]) for n in ("te_pa_cn_priv_mult_base", "te_pa_cn_priv_mult_full"))
        self.assertEqual((base, full, float(self.values["te_pa_cn_priv_levels_full"][1])), (0.75, 1.5, 4))
        weeks = self.at("te_pa_cn_weeks_quarter", {})
        for s in (25, 50, 100):
            up = self.upkeep(s)
            self.assertAlmostEqual(up, 20 * (1 + s / 25))
            for levels, mult in ((0, 0.75), (1, 0.9375), (2, 1.125), (4, 1.5), (9, 1.5)):
                with self.subTest(s=s, levels=levels):
                    pay = self.at("te_pa_cn_priv_week_value", slot(1, s=s, levels=levels)) * weeks
                    self.assertAlmostEqual(pay, up * mult)
            self.assertGreater(self.at("te_pa_cn_priv_week_value", slot(1, s=s, levels=4)) * weeks, up)
            self.assertLess(self.at("te_pa_cn_priv_week_value", slot(1, s=s, levels=0)) * weeks, up)
        # the home's price level (#2747) scales it as it scales the upkeep
        self.assertAlmostEqual(self.at("te_pa_cn_priv_week_value", slot(1, levels=4, te_pa_price_factor_value=3)),
                               3 * self.at("te_pa_cn_priv_week_value", slot(1, levels=4)))
        # the named first guesses
        header = text(VALUES)
        for name in ("te_pa_cn_priv_mult_base", "te_pa_cn_priv_mult_full", "te_pa_cn_priv_levels_full",
                     "te_pa_cn_trade_mult", "te_pa_cn_weeks_quarter"):
            m = re.search(rf"^{name} = ", header, re.M)
            above = header[:m.start()].rstrip("\n").split("\n")[-8:]
            self.assertTrue(any(line.startswith("#") and "first guess" in line.lower() for line in above), name)


class PayTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = text(EFFECTS)
        cls.values = all_values()

    def test_privilege_is_paid_as_concessions_income(self):
        # paid once a quarter, from the strength step that charges its upkeep (PaidQuarterTest)
        step = block(text(STRENGTH_EFFECTS), "te_pa_cn_strength_step")
        self.assertEqual(step.count("te_pa_income = { AMOUNT = te_pa_cn_priv_paid_value SRC = conc }"), 1)
        body = step
        firm = body.index("scope:te_pa_cn_firm = {")
        income = body.index("te_pa_income = { AMOUNT = te_pa_cn_priv_paid_value SRC = conc }")
        self.assertLess(firm, income)
        # a quiet slot's sum joins the hidden tally, so the row shows it as plain retained earnings
        quiet = body.index("te_pa_cn_is_quiet = { N = $N$ }")
        hid = body.index("change_variable = { name = te_pa_inc_conc_hid_acc add = te_pa_cn_priv_paid_value }")
        self.assertLess(quiet, hid)
        self.assertIn("te_pa_tally_move = { K = inc_conc_hid }", block(text(CORE_EFFECTS), "te_pa_tally_year"))
        # the quarter's weekly figure, thirteen weeks of it
        paid = block(text(VALUES), "te_pa_cn_priv_paid_value")
        self.assertIn("var:te_pa_cn_w_pw", paid)
        self.assertIn("scope:te_pa_cn_state", paid)
        self.assertIn("multiply = te_pa_cn_weeks_quarter", paid)
        self.assertIn("has_variable = te_pa_cn_w_pw", paid)
        # the work variables ride the slot (test_private_actors_basis.py's FIELDS)
        for f in ("pw", "tw"):
            self.assertIn(f"te_pa_cn_w_copy = {{ FROM = te_pa_cn_w_{f} TO = te_pa_c$N$_{f} }}",
                          block(self.effects, "te_pa_cn_save"))

    def test_trade_is_its_own_source(self):
        body = block(text(STRENGTH_EFFECTS), "te_pa_cn_strength_step")
        self.assertIn("te_pa_income = { AMOUNT = te_pa_cn_trade_paid_value SRC = trade }", body)
        paid = block(text(VALUES), "te_pa_cn_trade_paid_value")
        self.assertIn("var:te_pa_cn_w_tw", paid)
        self.assertIn("multiply = te_pa_cn_weeks_quarter", paid)
        core = text(CORE_EFFECTS)
        self.assertIn("te_pa_tally_move = { K = inc_trade }", block(core, "te_pa_tally_year"))
        self.assertIn("te_pa_copy_from = { FIRM = te_pa_sync_firm FROM = te_pa_inc_trade_y TO = te_pa_r_inc_trade }",
                      block(core, "te_pa_row_sync"))
        comment = text(TRUST_EFFECTS)
        head = comment[:comment.index("te_pa_income = {")]
        head = head[head.rindex("\n\n"):]
        self.assertIn("trade", head)
        # the seam's table names the source, so the window's plan reads it
        seam = text(SEAM_PLAN)
        row = next(line for line in seam.splitlines() if line.startswith("| `te_pa_inc_<src>_y`"))
        self.assertIn("`trade`", row)

    def test_the_host_pays_only_through_its_budget(self):
        # Review Focus 4: an empty treasury is ordinary debt; nothing takes the money another way
        quarter = block(text(CORE_EFFECTS), "te_pa_quarter")
        step = block(text(STRENGTH_EFFECTS), "te_pa_cn_strength_step")
        # the host's refresh in its quarter, and the pay in the step (whose spends are the firm's upkeep)
        parts = {"refresh": quarter[quarter.index("save_scope_as = te_pa_cn_payer"):
                                     quarter.index("add_modifier = { name = te_pa_cn_host_privileges")],
                 "te_pa_cn_host_add": block(self.effects, "te_pa_cn_host_add"),
                 "pay": step[step.index("te_pa_income = { AMOUNT = te_pa_cn_priv_paid_value SRC = conc }"):step.index("name = te_pa_inc_conc_hid_acc add")],
                 "te_pa_cn_slot_quarter": block(self.effects, "te_pa_cn_slot_quarter")}
        for name, body in parts.items():
            with self.subTest(effect=name):
                for bad in ("add_treasury", "te_pa_spend_funds", "add_investment_pool"):
                    self.assertNotIn(bad, body)
        mods = parse(MODIFIERS)
        fields = {k: v for k, _o, v in items(mods[MODIFIER][1])}
        self.assertEqual(fields.pop("icon"), "gfx/interface/icons/timed_modifier_icons/modifier_coins_negative.dds")
        self.assertEqual(fields, {"country_expenses_add": "1", "country_te_budget_expense_energy_industry_add": "1"})
        label, names = gen_budget_breakdown.SOURCES["expense"]["energy_industry"]
        self.assertIn(MODIFIER, names)
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization" / "english").glob("*.yml"))
        self.assertRegex(loc, rf'\n {MODIFIER}:0 "Concession Subsidies"')
        self.assertRegex(loc, rf'\n {MODIFIER}_desc:0 "')

    def test_the_host_modifier_follows_the_pattern(self):
        quarter = block(text(CORE_EFFECTS), "te_pa_quarter")
        body = quarter[quarter.index("save_scope_as = te_pa_cn_payer"):]
        zero = body.index("set_variable = { name = te_pa_cn_priv_wk value = 0 }")
        walk_at = body.index("every_in_global_list = {")
        self.assertLess(zero, walk_at)
        self.assertIn("variable = te_pa_concession_states", body)
        self.assertIn("limit = { owner ?= scope:te_pa_cn_payer }", body)
        self.assertIn("te_pa_cn_host_add = { N = 1 }", body)
        self.assertIn("te_pa_cn_host_add = { N = 2 }", body)
        remove = body.index(f"remove_modifier = {MODIFIER}")
        add = body.index(f"add_modifier = {{ name = {MODIFIER} multiplier = var:te_pa_cn_priv_wk }}")
        self.assertLess(walk_at, remove)
        self.assertLess(remove, add)
        self.assertIn("var:te_pa_cn_priv_wk > 0", body[body.rindex("limit = {", 0, add):add])
        # the one refresh site: no other add of it anywhere in common/ or events/
        sites = []
        for path in sorted((ROOT / "common").rglob("*.txt")) + sorted((ROOT / "events").rglob("*.txt")):
            for key, _op, value in walk(parse(path.relative_to(ROOT))):
                if key == "add_modifier" and isinstance(value, (dict, list)) and get(value, "name") == MODIFIER:
                    sites.append(path.name)
        self.assertEqual(len(sites), 1)
        # in each country's own quarter, after the Abroad rows
        self.assertLess(quarter.index("te_pa_ab_refresh = yes"), quarter.index("save_scope_as = te_pa_cn_payer"))
        # each standing slot of another home's, written lately, adds what it pays a week
        add_body = block(self.effects, "te_pa_cn_host_add")
        for needed in ("var:te_pa_c$N$_pw > 0", "var:te_pa_c$N$_str > 0", "has_variable = te_pa_c$N$_home",
                       "NOT = { var:te_pa_c$N$_home ?= scope:te_pa_cn_payer }",
                       "te_pa_cn_age_$N$ < te_pa_cn_stale_months",
                       "change_variable = { name = te_pa_cn_priv_wk add = scope:te_pa_cn_padd.var:te_pa_c$N$_pw }"):
            self.assertIn(needed, add_body)

    def test_no_walk_misses_a_state_while_the_index_is_missing(self):
        # the rule off, on and off again within a quarter: the state pulse puts the modifiers back on states the index
        # the first teardown cleared no longer lists; the host's refresh and the teardown's world walk rebuild it first
        refresh = block(text(CORE_EFFECTS), "te_pa_quarter")
        payer = refresh.index("save_scope_as = te_pa_cn_payer")
        self.assertLess(refresh.index("te_pa_cn_index_check = yes"), payer)
        self.assertLess(payer, refresh.index("every_in_global_list = {", payer))
        teardown = block(self.effects, "te_pa_abroad_teardown")
        latch = teardown.index("set_global_variable = { name = te_pa_cn_torn value = 1 }")
        check = teardown.index("te_pa_cn_index_check = yes")
        self.assertLess(latch, check)
        self.assertLess(check, teardown.index("variable = te_pa_concession_states"))
        index = block(self.effects, "te_pa_cn_index_check")
        self.assertIn("limit = { NOT = { has_global_variable_list = te_pa_concession_states } }", index)
        self.assertIn("add_to_global_variable_list = { name = te_pa_concession_states target = this }", index)

    def test_a_country_with_no_market_pays_no_privileges(self):
        # te_pa_monthly runs the quarter only for a country with a market, so the refresh never comes again for one
        # that lost every state: the charge comes off in the same guard
        monthly = block(text(CORE_EFFECTS), "te_pa_monthly")
        on = monthly.index("exists = market")
        rest = monthly[on:]
        tail = rest[rest.index("\n\telse_if = {"):]
        self.assertRegex(tail, rf"limit = \{{ has_modifier = {MODIFIER} \}}\s*remove_modifier = {MODIFIER}"
                               r"\s*te_pa_drop = \{ VAR = te_pa_cn_priv_wk \}")

    def test_the_teardown_takes_the_privileges(self):
        # Review Focus 5: the rule switched off with Concession Subsidies on a budget
        body = block(self.effects, "te_pa_abroad_teardown")
        self.assertIn(f"remove_modifier = {MODIFIER}", body)
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_priv_wk }", body)
        # the per-country part, not behind the world's once-only latch
        self.assertLess(body.index(f"remove_modifier = {MODIFIER}"), body.index("te_pa_cn_torn"))
        drop = block(self.effects, "te_pa_cn_slot_drop")
        for f in ("pw", "tw"):
            self.assertIn(f"te_pa_drop = {{ VAR = te_pa_c$N$_{f} }}", drop)


class ExpelReasonTest(unittest.TestCase):
    """An AI host can name the cost as its reason to expel (reason 5), and the cost alone never makes it declare. The
    reason needs the cost part strictly above the law's, Trouble's, relations' and its own firm's parts, and the
    declaration a lean strictly above te_pa_ex_line (te_pa_ex_ai_quarter's te_pa_ex_best starts there). At a cap of 0.5
    the rest then summed to under 0.5 and the lean to under 1: reason 5 was unreachable."""

    @classmethod
    def setUpClass(cls):
        cls.values = all_values()

    def num(self, name):
        return float(self.values[name][1])

    def test_reason_5_is_reachable_and_the_cost_alone_passes_no_line(self):
        line, cap = self.num("te_pa_ex_line"), self.num("te_pa_ex_cost_max")
        start, per = self.num("te_pa_ex_trouble_from"), self.num("te_pa_ex_trouble_per")
        law, gov, firm, rank = (self.num(n) for n in ("te_pa_ex_law_term", "te_pa_ex_gov_term", "te_pa_ex_firm_term",
                                                       "te_pa_ex_rank_term"))
        # each part's values (Trouble 0 to 100 a point at a time), as te_pa_ex_*_part read them
        troubles = [(t - start) * per for t in range(0, 101)]
        costs = [cap * i / 100 for i in range(0, 101)]
        reachable = []
        for tr in troubles:
            for lw in (0, law):
                for gv in (0, gov):
                    for fm in (0, firm):
                        for rk in (0, rank):
                            for c in costs:
                                lean = tr + lw + gv + fm + rk + c
                                if lean > line and c > max(lw, tr, gv, fm):
                                    reachable.append((tr, lw, gv, fm, rk, c))
        self.assertTrue(reachable, "an AI host could never name the cost as its reason")
        # the plainest: Trouble 65 and the cost in full, nothing else
        self.assertIn(((65 - start) * per, 0, 0, 0, 0, cap), [tuple(round(x, 9) for x in r) for r in reachable])
        # the cost alone (every other part 0, Trouble at 50) stays at or under the line
        self.assertLessEqual(cap, line)
        # and the order the declaration reads the reasons in: 5 first, strictly above each other part
        declare = block(text(EFFECTS), "te_pa_ex_declare_ai")
        limit = declare[declare.index("limit = {"):declare.index("te_pa_ex_declare = { N = $N$ WHY = 5 }")]
        self.assertEqual(sorted(re.findall(r"te_pa_ex_cost_part > (\w+)", limit)),
                         ["te_pa_ex_firm_part", "te_pa_ex_gov_part", "te_pa_ex_law_part", "te_pa_ex_trouble_part"])
        best = block(text(CORE_EFFECTS), "te_pa_quarter")
        self.assertIn("set_variable = { name = te_pa_ex_best value = te_pa_ex_line }", best)
        self.assertIn("limit = { var:te_pa_ex_try > scope:te_pa_ex_host.var:te_pa_ex_best }", text(EFFECTS))


class OldYieldsTest(unittest.TestCase):
    GONE = ("te_pa_cn_funds_factor", "te_pa_cn_funds_full", "te_pa_ret_conc_value", "te_pa_ret_conc_hid_value",
            "te_pa_conc_hid_q")

    def test_the_old_yields_are_gone(self):
        pattern = re.compile(r"\b(" + "|".join(self.GONE) + r")\b")
        for folder in ("common", "events", "gui"):
            for path in sorted((ROOT / folder).rglob("*.*")):
                if path.suffix not in (".txt", ".gui"):
                    continue
                with self.subTest(file=path.name):
                    self.assertIsNone(pattern.search(path.read_text(encoding="utf-8-sig")))
        retain = block(text(CORE_EFFECTS), "te_pa_retain_quarter")
        self.assertEqual(re.findall(r"te_pa_income = \{ AMOUNT = (\S+) SRC = (\w+) \}", retain),
                         [("te_pa_ret_rent_value", "rent"), ("te_pa_ret_own_value", "ret")])
        self.assertNotIn("inc_conc_hid", retain)
        # A firm's Funds rate, moved under te_pa_funds_year's dispatch by kind (the chassis design § 7.2, pa6 S1).
        year = block(text(CORE_VALUES), "te_pa_funds_year_firm")
        self.assertIn("multiply = te_pa_cartel_funds_factor", year)
        rent = block(text(CORE_VALUES), "te_pa_ret_rent_value")
        self.assertNotIn("divide", rent.split("multiply", 1)[0])
        own = block(text(CORE_VALUES), "te_pa_ret_own_value")
        self.assertIn("subtract = te_pa_ret_rent_value", own)
        self.assertNotIn("conc", own)
        # the yield the Boldness term reads stays
        self.assertIn("te_pa_v_cn_yield", block(text("common/script_values/te_pa_protect_values.txt"),
                                                 "te_pa_bd_cn_value"))


class ExpelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = all_values()

    def test_the_expel_lean_counts_the_cost(self):
        lean = block(text(VALUES), "te_pa_ex_lean_value")
        self.assertIn("add = te_pa_ex_cost_part", lean)
        self.assertEqual(float(self.values["te_pa_ex_cost_max"][1]), 0.75)
        self.assertEqual(float(self.values["te_pa_ex_cost_per_gdp"][1]), 500)

        def part(pw, gdp):
            env = {"te_pa_ex_host_gdp": gdp}
            if pw is not None:
                env["te_pa_cn_w_pw"] = pw
            return Model(self.values, env).value("te_pa_ex_cost_part")

        # a concession costing a thousandth of the host's GDP a year leans it the most; nothing for none
        self.assertAlmostEqual(part(1000 / 52, 1_000_000), 0.5)
        self.assertAlmostEqual(part(100 / 52, 1_000_000), 0.05)
        self.assertAlmostEqual(part(1e6, 1_000_000), 0.75)
        self.assertEqual(part(None, 1_000_000), 0)
        self.assertEqual(part(0, 1_000_000), 0)
        gdp = block(text(VALUES), "te_pa_ex_host_gdp")
        self.assertIn("scope:te_pa_cn_host ?= { add = gdp }", gdp)
        self.assertIn("min = 1", gdp)
        # reason 5 where it is the largest part, ties kept by the older reasons
        declare = block(text(EFFECTS), "te_pa_ex_declare_ai")
        first = declare.index("te_pa_ex_declare = { N = $N$ WHY = 5 }")
        limit = declare[declare.index("limit = {"):first]
        for other in ("te_pa_ex_law_part", "te_pa_ex_trouble_part", "te_pa_ex_gov_part", "te_pa_ex_firm_part"):
            self.assertIn(f"te_pa_ex_cost_part > {other}", limit)
        self.assertLess(first, declare.index("WHY = 2"))
        custom = parse(CUSTOM_LOC)
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization" / "english").glob("*.yml"))
        for container, var, key in (("te_pa_ledger_ex_why", "te_pa_l_ex_why", "te_pa_ex_why_5"),
                                    ("te_pa_ex_why_now", "te_pa_ex_why", "te_pa_ex_why_note_5")):
            branches = [dict((k, v) for k, _o, v in items(b)) for k, _o, b in items(custom[container][1])
                        if k == "text"]
            hit = [b for b in branches if "trigger" in b and dict((k, (o, v)) for k, o, v in items(b["trigger"]))
                   .get(f"var:{var}") == ("?=", "5")]
            self.assertEqual(len(hit), 1, container)
            self.assertEqual(hit[0]["localization_key"], key)
            self.assertRegex(loc, rf'\n {key}:0 "[^"]+"')


class PaidQuarterTest(unittest.TestCase):
    """A concession pays its firm privilege (a trading post its frontier trade), and its host is charged, only for a
    quarter whose upkeep was paid; the two settle together, so one whose privilege covers its upkeep keeps itself
    (the correction of 2026-11-29: a firm that has stopped keeping a concession up collects nothing from it)."""

    @classmethod
    def setUpClass(cls):
        cls.values = all_values()
        cls.effects = text(EFFECTS)
        cls.step = block(text(STRENGTH_EFFECTS), "te_pa_cn_strength_step")
        cls.quarter = block(cls.effects, "te_pa_cn_slot_quarter")

    def at(self, name, env):
        return Model(self.values, env).value(name)

    def priced(self, code, levels=0, kind=1, s=50):
        """The quarter as pay_write prices it and the step charges it: upkeep, privilege and trade a week, and what
        the firm needs in Funds to keep it."""
        env = slot(code, kind=kind, s=s, levels=levels)
        upk = self.at("te_pa_cn_upkeep_gross_value", env)
        pw = self.at("te_pa_cn_priv_week_value", env)
        tw = self.at("te_pa_cn_trade_week_value", env)
        need = self.at("te_pa_cn_settle_need_value", {"te_pa_st_amt": upk, "te_pa_cn_w_pw": pw, "te_pa_cn_w_tw": tw})
        return upk, pw, tw, need

    def test_the_quarter_is_priced_before_its_upkeep_is_charged(self):
        order = [self.quarter.index(x) for x in ("te_pa_cn_basis_write = yes", "set_variable = { name = te_pa_cn_w_pw value = te_pa_cn_priv_week_value }",
                                                 "te_pa_cn_strength_step = { N = $N$ }", "te_pa_cn_save = { N = $N$ }")]
        self.assertEqual(order, sorted(order))
        self.assertNotIn("te_pa_income = { AMOUNT = te_pa_cn_priv_paid_value SRC = conc }", self.quarter)
        # the step: what the firm needs staged, the pay before the spend, under the test that it can settle
        need = self.step.index("name = te_pa_cn_need value = te_pa_cn_settle_need_value")
        pay = self.step.index("save_scope_as = te_pa_cn_state")
        spend = self.step.index("te_pa_spend_funds = { AMOUNT = te_pa_v_st_amt USE = upkeep }")
        self.assertLess(need, pay)
        self.assertLess(pay, spend)
        limit = self.step[self.step.rindex("limit = {", 0, pay):pay]
        self.assertIn("var:te_pa_c$N$_upk > 0", limit)
        self.assertIn("scope:te_pa_cn_firm = { te_pa_v_funds >= scope:te_pa_cn_state.var:te_pa_cn_need }", limit)
        self.assertIn("remove_variable = te_pa_cn_need", self.step)
        # pay_write prices it at the strength the quarter starts at, the one the step charges the upkeep at
        write = block(self.effects, "te_pa_cn_slot_quarter")
        self.assertIn("set_variable = { name = te_pa_st_s value = te_pa_v_cn_w_str }", write)
        self.assertIn("set_variable = { name = te_pa_st_s value = te_pa_v_cn_w_str }",
                      self.step[:self.step.index("te_pa_cn_upkeep_value")])

    def test_an_unpaid_quarter_pays_nothing(self):
        # the spend failed (no Funds for its share, or retrenchment's upkeep of 0): no pay was made, and the slot
        # writes its privilege and trade 0, so its host is charged nothing at its refresh
        spent = self.step.index("limit = { scope:te_pa_cn_firm = { var:te_pa_spent ?= 1 } }")
        unpaid = self.step[self.step.index("else = {", spent):]
        unpaid = unpaid[:unpaid.index("}\n\t}") + 1]
        for line in ("set_variable = { name = te_pa_cn_w_str value = te_pa_cn_str_after_decay }",
                     "set_variable = { name = te_pa_c$N$_st value = 1 }",
                     "set_variable = { name = te_pa_cn_w_pw value = 0 }",
                     "set_variable = { name = te_pa_cn_w_tw value = 0 }"):
            with self.subTest(line=line):
                self.assertIn(line, unpaid)
        self.assertIn("var:te_pa_c$N$_pw > 0", block(self.effects, "te_pa_cn_host_add"))
        # a cut concession's upkeep is 0 (te_pa_cn_upkeep_value), which the pay's test refuses before it pays
        upkeep = block(text(VALUES), "te_pa_cn_upkeep_value")
        self.assertIn("var:te_pa_cn_w_unpaid ?= 1", upkeep)
        # a licence at the base multiple with no Funds: it needs a quarter of its upkeep, so nothing is paid
        upk, _pw, _tw, need = self.priced(4, levels=4)
        self.assertAlmostEqual(need, upk * 0.25)
        self.assertGreater(need, 0, "Funds at 0 are below it: the pay's test fails, and so the quarter is unpaid")
        # the cn_privilege_cost self-check arms on the host's sum of what its slots pay, so never on an unpaid one
        self.assertIn("var:te_pa_cn_priv_wk >= 1", block(text(CORE_EFFECTS), "te_pa_quarter"))

    def test_a_concession_that_covers_its_upkeep_keeps_itself(self):
        weeks = self.at("te_pa_cn_weeks_quarter", {})
        for s in (25, 50, 100):
            with self.subTest(s=s):
                upk, pw, tw, need = self.priced(1, levels=4, s=s)
                # four owned levels: privilege at 1.5 times its upkeep, so Funds at 0 pay for it
                self.assertLessEqual(need, 0)
                self.assertGreaterEqual(0 + pw * weeks + tw * weeks, upk)
                self.assertAlmostEqual(need, upk - pw * weeks)
        # a trading post at half its upkeep needs the other half in Funds, a licence at 0.75 the other quarter: with
        # that much in hand, the pay made first leaves the whole upkeep to spend
        weeks = self.at("te_pa_cn_weeks_quarter", {})
        for code, kind, share in ((6, 2, 0.5), (5, 1, 0.75), (1, 1, 0.75)):
            with self.subTest(code=code):
                upk, pw, tw, need = self.priced(code, kind=kind)
                self.assertAlmostEqual((pw + tw) * weeks, upk * share)
                self.assertAlmostEqual(need + (pw + tw) * weeks, upk)
                self.assertGreater(need, 0)
        # the mark retrenchment reads: 1 only where the quarter's pay covers the upkeep
        top = self.step[:self.step.index("limit = { var:te_pa_cn_w_basis ?= 0 }")]
        self.assertIn("set_variable = { name = te_pa_c$N$_sf value = 0 }", top)
        mark = self.step.index("set_variable = { name = te_pa_c$N$_sf value = 1 }")
        limit = self.step[self.step.rindex("limit = {", 0, mark):mark]
        self.assertIn("var:te_pa_c$N$_upk > 0", limit)
        self.assertIn("var:te_pa_cn_need <= 0", limit)

    def test_retrenchment_leaves_a_self_funding_concession_alone(self):
        weak = block(self.effects, "te_pa_cn_weak_try")
        test = weak[:weak.index("save_scope_as = te_pa_cn_weak")]
        self.assertIn("NOT = { var:te_pa_c$N$_sf ?= 1 }", test)
        # a costly one can still be taken: the weakest of those it pays for out of its Funds
        self.assertIn("var:te_pa_c$N$_str < scope:te_pa_cn_firm.var:te_pa_cn_best", test)
        self.assertIn("NOT = { var:te_pa_c$N$_unpaid ?= 1 }", test)
        # nor counted as one the hook may cut (te_pa_retrench_has_concession reads the count)
        tally = block(self.effects, "te_pa_cn_tally")
        paid = tally[tally.rindex("limit = {", 0, tally.index("name = te_pa_cn_paid_n add = 1")):]
        paid = paid[:paid.index("change_variable")]
        self.assertIn("NOT = { scope:te_pa_cn_tally_state = { var:te_pa_c$N$_sf ?= 1 } }", paid)
        # the mark rides the slot: dropped with it and named in the header
        self.assertIn("te_pa_drop = { VAR = te_pa_c$N$_sf }", block(self.effects, "te_pa_cn_slot_drop"))
        self.assertIn("te_pa_c<N>_sf", self.effects[:self.effects.index("te_pa_do_open_concession = {")])

    def test_income_and_spending_stay_gross(self):
        pay = self.step
        self.assertIn("te_pa_income = { AMOUNT = te_pa_cn_priv_paid_value SRC = conc }", pay)
        self.assertIn("te_pa_income = { AMOUNT = te_pa_cn_trade_paid_value SRC = trade }", pay)
        # the whole upkeep is spent: the staged amount is the slot's upkeep, never netted against the pay
        self.assertIn("set_variable = { name = te_pa_st_amt value = var:te_pa_c$N$_upk }", self.step)
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_v_st_amt USE = upkeep }", self.step)
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_v_st_amt USE = secret }", self.step)
        self.assertEqual(set(re.findall(r"te_pa_spend_funds = \{ AMOUNT = (\S+)", self.step)), {"te_pa_v_st_amt"})
        self.assertNotIn("name = te_pa_st_amt value = te_pa_cn_settle_need_value", self.step)
        # what the firm needs is the upkeep less the same products the pay credits (thirteen weeks of each)
        env = {"te_pa_st_amt": 40, "te_pa_cn_w_pw": 2, "te_pa_cn_w_tw": 1}
        self.assertAlmostEqual(self.at("te_pa_cn_settle_need_value", env), 40 - 2 * 13 - 1 * 13)
        self.assertAlmostEqual(self.at("te_pa_cn_settle_need_value", {"te_pa_st_amt": 40}), 40)
        need = block(text(VALUES), "te_pa_cn_settle_need_value")
        self.assertEqual(need.count("multiply = te_pa_cn_weeks_quarter"), 2)


class SelfCheckTest(unittest.TestCase):
    def test_the_self_check_has_its_row(self):
        effects = text(EFFECTS)
        self.assertIn("TE_SELF_CHECK OK cn_privilege_cost", effects)
        self.assertIn("TE_SELF_CHECK BROKEN cn_privilege_cost", effects)
        refresh = block(text(CORE_EFFECTS), "te_pa_quarter")
        arm = refresh.index("set_global_variable = { name = te_pa_sc_cnp_armed value = 1 }")
        self.assertLess(arm, refresh.index(f"remove_modifier = {MODIFIER}"))
        armer = refresh[refresh.rindex("limit = {", 0, arm):arm]
        self.assertIn(f"NOT = {{ has_modifier = {MODIFIER} }}", armer, "a first application, or before is stale")
        self.assertIn("var:te_pa_cn_priv_wk >= 1", armer)
        self.assertIn("te_pa_cn_priv_debug_read = yes", block(text(CORE_EFFECTS), "te_pa_monthly"))
        reader = block(effects, "te_pa_cn_priv_debug_read")
        for word in ("owned=", "of=", "levels=", "want=", "before=", "after="):
            self.assertIn(word, reader)
        self.assertIn("modifier:country_te_budget_expense_energy_industry_add",
                      block(text(VALUES), "te_pa_cn_priv_mirror_read"))
        # the owned-levels count (fact 5) gathered where the levels are read
        self.assertIn("has_global_variable = te_pa_sc_cnp_lv_wait", block(effects, "te_pa_cn_slot_quarter"))
        self.assertRegex(text(PLAYTEST), r"\| `cn_privilege_cost`")

    def test_the_line_says_when_it_tested_no_owned_levels(self):
        # OK means the budget line alone; its word levels_read says whether fact 5 was tested at all: yes with owned
        # above 0, untested at 0, after which the first slot to read owned levels logs a TE_PA_INFO line
        effects = text(EFFECTS)
        body = parse(EFFECTS)["te_pa_cn_priv_debug_read"][1]
        branches = [(k, v) for k, _o, v in items(get(get(get(body, "if"), "else_if"), "else"))
                    if k in ("if", "else_if", "else") and "cn_privilege_cost" in str(v)]
        self.assertEqual([k for k, _v in branches], ["if", "else_if", "else"])
        (_, yes), (_, untested), (_, broken) = branches
        line = "global_var:te_pa_sc_cnp_after"
        self.assertEqual(get(yes, "limit"), {line: (">=", "te_pa_cn_priv_check_line"),
                                             "global_var:te_pa_sc_cnp_owned": (">", "0")})
        self.assertEqual(get(untested, "limit"), {line: (">=", "te_pa_cn_priv_check_line")})
        self.assertIn("TE_SELF_CHECK OK cn_privilege_cost levels_read=yes ", get(yes, "debug_log"))
        self.assertIn("TE_SELF_CHECK OK cn_privilege_cost levels_read=untested ", get(untested, "debug_log"))
        self.assertIn("TE_SELF_CHECK BROKEN cn_privilege_cost ", get(broken, "debug_log"))
        self.assertEqual(get(untested, "set_global_variable"), {"name": ("=", "te_pa_sc_cnp_lv_wait"), "value": ("=", "1")})
        seen = block(effects, "te_pa_cn_slot_quarter")
        info = seen[:seen.index("TE_PA_INFO cn_privilege_cost_levels")]
        for needed in ("has_global_variable = te_pa_sc_cnp_lv_wait", "var:te_pa_cn_lv_now > 0",
                       "remove_global_variable = te_pa_sc_cnp_lv_wait"):
            self.assertIn(needed, info)
        self.assertIn("levels_read=untested", text(PLAYTEST))
        self.assertIn("TE_PA_INFO cn_privilege_cost_levels", text(PLAYTEST))


if __name__ == "__main__":
    unittest.main()
