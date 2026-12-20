"""Private Actors, the laws' discount on Favor (docs/systems/mod_systems/private_actors.md § Favor, "The laws'
discount"; pa5, the owner, 2026-12-01: "Another idea for a modifier - favor cost for actions. Something like
neocameralism could reduce the favor cost of asking firms to do stuff. I think this builds the right incentive
structure for that law - you are less able to restrain companies by lawsuits, but gain more from their favor.").

What is pinned here:

- the script-only type country_firm_favor_price_mult, registered and named, a lower price read as good (TypeTest);
- its two carriers, Neocameralism -0.5 and Contracted Administration -0.25, inline beside their Connections line, and
  no other law (TypeTest);
- the country's sum held to -0.9 (a guard against later carriers, not a balance figure: the owner, 2026-12-01, let
  the two laws stack to -75%) and +1, and no price below 1 Favor (HoldTest, LeastTest);
- each of the seven prices, worked by the committed script values with and without the laws: the factor comes after
  the request's own terms and their floor of half the base, before the rounding and the hold at Favor's most; the
  floor reads on the request's own terms, so a law's discount comes on top (PriceTest);
- every reader takes the one price: the buttons' rows and hovers, the greyed "cannot afford" reasons, an AI
  government's choice, the spend and the ledger's size; the hold's note reads the discounted price; the hover's line
  for the laws' part (ReaderTest);
- the PR's "Intended balance" tables: each request's range under no law, Neocameralism, Contracted Administration and
  both (-75%), and the pairing the owner described, Connections double in court and favors at half (BalanceTest).

No self-check: the read is the one #2225's Connections weight makes, a law's modifier line through modifier: on the
country, and laws' lines are known to sum.

Run: .venv/bin/python -m pytest test_private_actors_favor_price.py -q
"""

import re
import unittest
from pathlib import Path

import long_tooltip_audit
from test_private_actors_suit import Engine, Scope, carried, no_comments, top_blocks

ROOT = Path(__file__).resolve().parent
TYPES = "common/modifier_type_definitions/te_pa_favor_modifier_types.txt"
VALUES = "common/script_values/te_pa_favor_values.txt"
EFFECTS = "common/scripted_effects/te_pa_favor_effects.txt"
TRIGGERS = "common/scripted_triggers/te_pa_favor_triggers.txt"
FIELD = "country_firm_favor_price_mult"
CONN_FIELD = "country_firm_connections_in_court_mult"
NEOCAM, CONTRACTED = "law_neocameralism", "law_contracted_administration"
CARRIERS = {NEOCAM: carried("common/laws/*.txt", NEOCAM, FIELD),
            CONTRACTED: carried("common/laws/*.txt", CONTRACTED, FIELD)}
# each request's base value and the value of its own terms (te_pa_fv_<req>_against)
BASES = {"ease": "te_pa_fv_ease_base_value", "down": "te_pa_fv_down_base", "back": "te_pa_fv_back_base",
         "gov": "te_pa_fv_gov_base", "inv": "te_pa_fv_inv_base", "peace": "te_pa_fv_peace_base",
         "share": "te_pa_fv_share_base", "drop": "te_pa_fv_drop_base", "wd": "te_pa_fv_wd_base"}
LAW_SETS = {"none": (), "Neocameralism": (NEOCAM,), "Contracted Administration": (CONTRACTED,),
            "both": (NEOCAM, CONTRACTED)}


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def flat(body: str) -> str:
    return re.sub(r"\s+", " ", body).strip()


def block(rel: str, name: str) -> str:
    """A top-level block's body, comments out, flattened."""
    body = no_comments(text(rel))
    m = re.search(rf"(?m)^{name} = \{{", body)
    depth, i = 0, m.end() - 1
    for j in range(i, len(body)):
        depth += {"{": 1, "}": -1}.get(body[j], 0)
        if depth == 0:
            return flat(body[m.end():j])
    raise ValueError(name)


def engine_round(x: float) -> int:
    """The script's `round = yes` on a price, as test_private_actors_favor_requests.py reads it: half up."""
    return int(round(x, 6) + 0.5)


class FavorEngine(Engine):
    """The suit test's evaluator, with a saved scope read inside a script value (scope:te_pa_act_firm ?= { ... }, the
    hovers' figures)."""

    def run_value(self, pairs, s, v):
        rest = []
        for pair in pairs:
            key, op, arg = pair
            if key.startswith("scope:"):
                v = super().run_value(rest, s, v)
                rest = []
                target = self.saved.get(key[6:])
                if target is not None:
                    v = super().run_value(arg, target, v)
                elif op != "?=":
                    raise KeyError(key)
            else:
                rest.append(pair)
        return super().run_value(rest, s, v)


def country(laws=(), mult=None):
    """A country holding these laws, its modifier sum the carriers' (or mult, where given)."""
    c = Scope("country")
    c.laws = set(laws)
    c.values[f"modifier:{FIELD}"] = sum(CARRIERS.get(law, 0.0) for law in laws) if mult is None else mult
    c.values[f"modifier:{CONN_FIELD}"] = sum(carried("common/laws/*.txt", law, CONN_FIELD) for law in laws)
    return c


def firm(owner, req=None, against=0.0, base=None, fv=0.0):
    """A firm of that country, a request's own terms standing for themselves (te_pa_fv_<req>_against), and for Ease
    the Cartel its base (te_pa_fv_ease_base_value, 20 to 60 by the cartel's strength)."""
    f = Scope("company")
    f.owner = owner
    f.values["te_pa_v_fv"] = fv
    if req:
        f.values[f"te_pa_fv_{req}_against"] = against
    if base is not None:
        f.values["te_pa_fv_ease_base_value"] = base
    return f


def expected(base: float, against: float, factor: float) -> int:
    """The price in Python: base x max(1 + against, the floor) x the laws' factor, rounded, held to 1 and Favor's
    most."""
    return min(max(engine_round(max(1 + against, 0.5) * base * factor), 1), 100)


class TypeTest(unittest.TestCase):

    def test_the_type_is_registered_and_named(self):
        body = text(TYPES)
        self.assertTrue((ROOT / TYPES).read_bytes().startswith(b"\xef\xbb\xbf"))
        start = body.index(f"\n{FIELD} = {{")
        entry = body[start:body.index("\n}", start)]
        for need in ("color = bad", "percent = yes", "decimals = 0", "script_only = yes",
                     "game_data = { ai_value = 0 }"):
            self.assertIn(need, entry)
        loc, _ = long_tooltip_audit.load_mod_loc(ROOT)
        self.assertEqual(loc[FIELD].value, "Favor Price of Requests to Firms")
        desc = loc[f"{FIELD}_desc"].value
        for need in ("[concept_te_pa_favor]", "Invest Here", "own terms", "less than 1", "double"):
            self.assertIn(need, desc)
        # the court's types stay in their own file (each header true), this one in its own
        self.assertNotIn(FIELD, text("common/modifier_type_definitions/te_pa_court_modifier_types.txt"))

    def test_the_two_laws_carry_it(self):
        self.assertEqual(CARRIERS, {NEOCAM: -0.5, CONTRACTED: -0.25})
        laws = text("common/laws/extra_laws.txt")
        for law in CARRIERS:
            with self.subTest(law=law):
                # the mod's own laws, inline, never through an INJECT or a REPLACE
                self.assertIn(f"\n{law} = {{", laws)
                self.assertNotIn(f"INJECT:{law} = {{", laws)
                self.assertEqual(len(top_blocks("common/laws/*.txt")[law]), 1)
                # beside its Connections line, in the one modifier block
                modifier = re.search(r"\bmodifier = \{[^{}]*\}", top_blocks("common/laws/*.txt")[law][0]).group(0)
                self.assertIn(f"{FIELD} = ", modifier)
                self.assertIn(f"{CONN_FIELD} = ", modifier)
        # no other law: the Invest Here price has its own terms for the economic system laws (te_pa_fv_inv_against)
        others = {law for law, bodies in top_blocks("common/laws/*.txt").items()
                  if law not in CARRIERS and any(f"{FIELD} = " in b for b in bodies)}
        self.assertEqual(others, set())


class HoldTest(unittest.TestCase):

    def test_the_sum_is_held_to_minus_half_and_one(self):
        e = FavorEngine()
        self.assertEqual((e.VALUES["te_pa_fv_law_price_min"], e.VALUES["te_pa_fv_law_price_max"]), ("-0.9", "1"))
        # the guard is commented as one
        self.assertIn("te_pa_fv_law_price_min is a guard, not a balance figure", text(VALUES))
        for laws, mult, extra in (((), None, 0.0), ((NEOCAM,), None, -0.5), ((CONTRACTED,), None, -0.25),
                                  ((NEOCAM, CONTRACTED), None, -0.75), ((), -2.0, -0.9), ((), -0.95, -0.9),
                                  ((), 0.4, 0.4), ((), 3.0, 1.0)):
            c = country(laws, mult)
            f = firm(c)
            with self.subTest(laws=laws, mult=mult):
                self.assertAlmostEqual(e.ev("te_pa_fv_law_price_extra", c), extra)
                self.assertAlmostEqual(e.ev("te_pa_fv_law_factor", f), 1 + extra)
                self.assertAlmostEqual(e.ev("te_pa_fv_law_part", f), extra)


class LeastTest(unittest.TestCase):
    """No request costs less than 1 Favor (te_pa_fv_price_least), so the laws' discount never rounds one to nothing.
    At the guard (-0.9) the cheapest request a floor could reach is 10 x 0.5 x 0.1 = 0.5, the rounding's edge; the
    carriers today reach -0.75, where the cheapest is 1.25. The hover says so where the hold bites."""

    def test_the_least_is_1_and_held_after_the_rounding(self):
        e = FavorEngine()
        self.assertEqual(e.VALUES["te_pa_fv_price_least"], "1")
        for req in BASES:
            with self.subTest(request=req):
                self.assertEqual(block(VALUES, f"te_pa_fv_price_{req}"),
                                 f"value = te_pa_fv_price_{req}_full min = te_pa_fv_price_least max = te_pa_favor_max")
        # at the guard, Stand Down at its floor (5 x 0.1 = 0.5) is 1, never 0
        f = firm(country((), -5.0), "down", -0.9)
        self.assertAlmostEqual(e.ev("te_pa_fv_law_factor", f), 0.1)
        self.assertEqual(e.ev("te_pa_fv_price_down", f), 1)
        # a factor below the guard (a fixed-point slip, or a guard moved) rounds to 0, and the hold makes it 1
        f = firm(country(), "drop", -0.9)
        f.values["te_pa_fv_law_factor"] = 0.05
        self.assertEqual(e.ev("te_pa_fv_price_drop_full", f), 0)
        self.assertEqual(e.ev("te_pa_fv_price_drop", f), 1)
        self.assertEqual(e.ev("te_pa_fv_by_drop", f), -1)

    def test_the_hover_says_so_where_it_bites(self):
        e = FavorEngine()
        cap = block(EFFECTS, "te_pa_fv_cap_tt")
        self.assertIn("if = { limit = { te_pa_fv_price_$REQ$_full < te_pa_fv_price_least } "
                      "custom_tooltip = te_pa_fv_least_tt }", cap)
        # after the laws' line, before the hold at Favor's most
        self.assertLess(cap.index("te_pa_fv_t_law_more_tt"), cap.index("te_pa_fv_least_tt"))
        self.assertLess(cap.index("te_pa_fv_least_tt"), cap.index("te_pa_favor_max"))
        loc, _ = long_tooltip_audit.load_mod_loc(ROOT)
        self.assertIn("ScriptValue('te_pa_fv_price_least')|0", loc["te_pa_fv_least_tt"].value)
        f = firm(country(), "drop", -0.9)
        f.values["te_pa_fv_law_factor"] = 0.05
        self.assertTrue(e.one("te_pa_fv_price_drop_full", "<", "te_pa_fv_price_least", f))
        for laws in ((), (NEOCAM, CONTRACTED)):
            f = firm(country(laws), "drop", 0.0)
            with self.subTest(laws=laws):
                self.assertFalse(e.one("te_pa_fv_price_drop_full", "<", "te_pa_fv_price_least", f))


class PriceTest(unittest.TestCase):

    def test_the_factor_sits_after_the_floor_and_before_the_round(self):
        for req, base in BASES.items():
            full = block(VALUES, f"te_pa_fv_price_{req}_full")
            with self.subTest(request=req):
                self.assertEqual(full, f"value = te_pa_fv_{req}_against add = 1 min = te_pa_fv_mult_floor "
                                       f"multiply = {base} multiply = te_pa_fv_law_factor round = yes")
                self.assertEqual(block(VALUES, f"te_pa_fv_price_{req}"),
                                 f"value = te_pa_fv_price_{req}_full min = te_pa_fv_price_least max = te_pa_favor_max")
        self.assertEqual(block(VALUES, "te_pa_fv_law_factor"), "value = 1 owner = { add = te_pa_fv_law_price_extra }")

    def test_each_price_with_and_without_the_laws(self):
        e = FavorEngine()
        # (request, base, own terms): the plain price, terms raising it, terms lowering it, terms the hold catches
        cases = [("ease", 40, 0), ("ease", 20, -0.25), ("ease", 60, 2.0), ("ease", 60, 1.5),
                 ("down", 10, 0), ("down", 10, 1.0), ("back", 15, 0), ("back", 15, 3.5), ("back", 15, 6.0),
                 ("gov", 15, 1.0), ("gov", 15, 2.0), ("inv", 20, -0.25), ("inv", 20, 1.0),
                 ("peace", 15, -0.25), ("peace", 15, 1.0), ("drop", 10, 0), ("drop", 10, 1.0)]
        for label, laws in LAW_SETS.items():
            factor = 1 + max(sum(CARRIERS.get(law, 0.0) for law in laws), -0.9)
            for req, base, against in cases:
                f = firm(country(laws), req, against, base if req == "ease" else None)
                want = expected(base, against, factor)
                with self.subTest(laws=label, request=req, against=against):
                    self.assertEqual(e.ev(f"te_pa_fv_price_{req}", f), want)
                    self.assertEqual(e.ev(f"te_pa_fv_by_{req}", f), -want)

    def test_the_worked_prices(self):
        """Figures worked by hand: Ease at strength 50 (base 40) under Trust Busting 30, under Neocameralism 15, under
        Contracted Administration 23 (22.5, rounded up), under both 8 (7.5); Back This Law from a firm strongly against
        the law, all its money secret, 75, 38, 56 and 19; a chartered cartel at strength 100 with Dominance (180) held
        at 100 without a law, 90 under Neocameralism (no longer held), 100 under Contracted Administration (135, held),
        45 under both."""
        e = FavorEngine()
        for req, base, against, prices in (("ease", 40, -0.25, (30, 15, 23, 8)), ("back", 15, 4.0, (75, 38, 56, 19)),
                                           ("ease", 60, 2.0, (100, 90, 100, 45))):
            for (label, laws), want in zip(LAW_SETS.items(), prices):
                f = firm(country(laws), req, against, base if req == "ease" else None)
                with self.subTest(request=req, laws=label):
                    self.assertEqual(e.ev(f"te_pa_fv_price_{req}", f), want)

    def test_the_floor_reads_on_the_requests_own_terms(self):
        """A request whose own terms fell below the floor costs half its base, and the laws' discount comes on top:
        under -50% a quarter of it, under both laws an eighth. No request's own terms reach the floor today (the lowest
        is -0.25, Grievance never lowers a price), so this reads a hypothetical -0.9."""
        e = FavorEngine()
        for laws, want in (((), 20), ((NEOCAM,), 10), ((CONTRACTED,), 15), ((NEOCAM, CONTRACTED), 5)):
            f = firm(country(laws), "ease", -0.9, 40)
            with self.subTest(laws=laws):
                self.assertEqual(e.ev("te_pa_fv_price_ease", f), want)
        # Stand Down at its floor of 5: 2.5 under Neocameralism, rounded to 3; 1.25 under both, rounded to 1
        for laws, want in (((NEOCAM,), 3), ((NEOCAM, CONTRACTED), 1)):
            f = firm(country(laws), "down", -0.9)
            with self.subTest(laws=laws):
                self.assertEqual(e.ev("te_pa_fv_price_down", f), want)
        # the requests' lowest own terms (te_pa_fv_<req>_against's only negative terms) sit above the floor
        numbers = {k: float(v) for k, v in e.VALUES.items() if isinstance(v, str) and re.fullmatch(r"-?[\d.]+", v)}
        negatives = [v for k, v in numbers.items() if re.fullmatch(r"te_pa_fv_(ease|inv|peace)_(unlawful|directed|forbidden)", k)]
        self.assertEqual(sorted(negatives), [-0.25, -0.25, -0.25])
        self.assertGreater(1 + min(negatives), numbers["te_pa_fv_mult_floor"])


class ReaderTest(unittest.TestCase):

    def test_the_hold_reads_the_discounted_price(self):
        """The note "held to its most" shows where the discounted price is above 100, not where the undiscounted one
        is: a chartered cartel at strength 100 with Dominance (180) is held without a law, not under Neocameralism
        (90), and still under Contracted Administration (135)."""
        e = FavorEngine()
        cap = block(EFFECTS, "te_pa_fv_cap_tt")
        self.assertIn("if = { limit = { te_pa_fv_price_$REQ$_full > te_pa_favor_max } custom_tooltip = te_pa_fv_cap_tt }",
                      cap)
        for laws, held in (((), True), ((NEOCAM,), False), ((CONTRACTED,), True)):
            f = firm(country(laws), "ease", 2.0, 60)
            with self.subTest(laws=laws):
                self.assertEqual(e.one("te_pa_fv_price_ease_full", ">", "te_pa_favor_max", f), held)

    def test_the_hovers_line_for_the_laws(self):
        e = FavorEngine()
        cap = block(EFFECTS, "te_pa_fv_cap_tt")
        # first the laws' part, only where it is not 0, then the hold, in the order the price is worked
        self.assertTrue(cap.startswith("if = { limit = { te_pa_fv_law_part < 0 } custom_tooltip = te_pa_fv_t_law_less_tt } "
                                       "else_if = { limit = { te_pa_fv_law_part > 0 } custom_tooltip = "
                                       "te_pa_fv_t_law_more_tt }"))
        self.assertLess(cap.index("te_pa_fv_t_law_less_tt"), cap.index("te_pa_fv_price_$REQ$_full"))
        # every request's terms end with Grievance, then this (Mend Fences, priced by the point, has neither: its own test)
        effects = no_comments(text(EFFECTS)) + no_comments(text("common/scripted_guis/te_pa_sguis.txt"))
        for req in BASES:
            with self.subTest(request=req):
                self.assertEqual(flat(effects).count(f"te_pa_fv_griev_tt = yes te_pa_fv_cap_tt = {{ REQ = {req} }}"), 1)
        loc, _ = long_tooltip_audit.load_mod_loc(ROOT)
        self.assertIn("#v [SCOPE.ScriptValue('te_pa_fv_act_law_less')|%0]#! less under our laws",
                      loc["te_pa_fv_t_law_less_tt"].value)
        self.assertIn("#v [SCOPE.ScriptValue('te_pa_fv_act_law_more')|%0]#! more under our laws",
                      loc["te_pa_fv_t_law_more_tt"].value)
        # the figures, read from the firm the request acts on
        for laws, part, less in (((), 0.0, 0.0), ((NEOCAM,), -0.5, 0.5), ((CONTRACTED,), -0.25, 0.25),
                                 ((NEOCAM, CONTRACTED), -0.75, 0.75)):
            f = firm(country(laws))
            e.saved["te_pa_act_firm"] = f
            with self.subTest(laws=laws):
                self.assertAlmostEqual(e.ev("te_pa_fv_law_part", f), part)
                self.assertAlmostEqual(e.ev("te_pa_fv_act_law_less", Scope("country")), less)
                self.assertAlmostEqual(e.ev("te_pa_fv_act_law_more", Scope("country")), -less)
                self.assertEqual(e.one("te_pa_fv_law_part", "<", "0", f), part < 0)
                self.assertFalse(e.one("te_pa_fv_law_part", ">", "0", f))
        # a law that raised the price would say so the other way
        f = firm(country((), 0.5))
        e.saved["te_pa_act_firm"] = f
        self.assertTrue(e.one("te_pa_fv_law_part", ">", "0", f))
        self.assertAlmostEqual(e.ev("te_pa_fv_act_law_more", Scope("country")), 0.5)

    def test_every_reader_takes_the_one_price(self):
        """The buttons' hovers (the row's and the walk's figures), the greyed "cannot afford" reasons, an AI
        government's three choosers, the spend and the ledger's size all read te_pa_fv_price_<req>."""
        e = FavorEngine()
        triggers = flat(no_comments(text(TRIGGERS)))
        prices = set(re.findall(r"te_pa_fv_affords = \{ PRICE = (\w+) \}", triggers))
        # Mend Fences reads its one price too, priced by the point outside BASES (test_private_actors_mend_fences.py)
        self.assertEqual(prices, {f"te_pa_fv_price_{req}" for req in BASES} | {"te_pa_fv_price_mend"})
        for name, req in (("te_pa_fv_ai_back_ok", "back"), ("te_pa_fv_ai_down_ok", "down"),
                          ("te_pa_fv_ai_ease_ok", "ease"), ("te_pa_fv_ai_gov_ok", "gov"),
                          ("te_pa_fv_ai_inv_ok", "inv"), ("te_pa_fv_ai_peace_ok", "peace")):
            with self.subTest(ai=name):
                self.assertIn(f"te_pa_fv_affords = {{ PRICE = te_pa_fv_price_{req} }}", block(TRIGGERS, name))
        # the spend stages the price for the ledger's line and spends it, signed
        self.assertEqual(block(EFFECTS, "te_pa_fv_pay"),
                         "set_variable = { name = te_pa_fv_paid value = te_pa_fv_price_$REQ$ } custom_tooltip = { "
                         "text = te_pa_fv_pay_$REQ$_tt te_pa_favor_set = { BY = te_pa_fv_by_$REQ$ WHY = spent } }")
        self.assertIn("save_scope_value_as = { name = te_pa_l_size value = te_pa_fv_v_paid }",
                      block(EFFECTS, "te_pa_fv_req_line"))
        # the figures: a firm holding 12 Favor asked to Invest Here in a state where the price's own terms are 0
        # (20): it cannot pay without a law, can under Neocameralism (10), cannot under Contracted Administration (15),
        # can under both (5)
        affords = Engine.substitute(Engine().TRIGGERS["te_pa_fv_affords"], {"PRICE": "te_pa_fv_price_inv"})
        for laws, ok in (((), False), ((NEOCAM,), True), ((CONTRACTED,), False), ((NEOCAM, CONTRACTED), True)):
            f = firm(country(laws), "inv", 0.0, fv=12)
            e.saved["te_pa_act_firm"] = f
            row = Scope("container", te_pa_r_firm=f)
            with self.subTest(laws=laws):
                self.assertEqual(e.trig(affords, f), ok)
                price = e.ev("te_pa_fv_price_inv", f)
                self.assertEqual(e.ev("te_pa_fv_act_price_inv", Scope("country")), price)
        # the Favors card's rows, live from the firm
        for req in ("ease", "down", "back", "gov", "peace", "drop"):
            f = firm(country((NEOCAM,)), req, 1.0, 40 if req == "ease" else None)
            row = Scope("container", te_pa_r_firm=f)
            with self.subTest(row=req):
                self.assertEqual(e.ev(f"te_pa_fv_row_price_{req}", row), e.ev(f"te_pa_fv_price_{req}", f))
                self.assertLess(e.ev(f"te_pa_fv_row_price_{req}", row),
                                e.ev(f"te_pa_fv_price_{req}", firm(country(), req, 1.0, 40 if req == "ease" else None)))

    def test_the_ai_invest_threshold_is_a_favor_level_and_stays(self):
        """te_pa_fv_ai_inv_favor (45) is which firm an AI government asks, the one with the most Favor among those at
        45 or more; whether it can pay is the price's own test beside it. The discount leaves it: a firm at 45 under
        Neocameralism pays 8 to 20 for Invest Here and keeps the rest."""
        self.assertEqual(Engine().VALUES["te_pa_fv_ai_inv_favor"], "45")
        ok = block(TRIGGERS, "te_pa_fv_ai_inv_ok")
        self.assertIn("te_pa_v_fv >= te_pa_fv_ai_inv_favor", ok)
        self.assertIn("te_pa_fv_affords = { PRICE = te_pa_fv_price_inv }", ok)


class BalanceTest(unittest.TestCase):
    """The PR's "Intended balance" tables."""

    # Each request's own terms at their lowest and highest, Grievance aside (te_pa_favor_values.txt): (base low, own
    # terms low), (base high, own terms high).
    EXTREMES = {
        "ease": ((20, -0.25), (60, 2.0)),      # unlawful at strength 0; lawful, chartered, Dominance at strength 100
        "down": ((10, 0.0), (10, 1.0)),        # stance -1; strongly against, or its cartel at stake
        "back": ((15, 0.0), (15, 4.0)),        # a law it is for; strongly against with all its money secret
        "gov": ((15, 0.0), (15, 2.0)),         # a friendly group; a hostile one with all the money secret
        "inv": ((20, -0.25), (20, 1.0)),       # Interventionism or Dirigiste Policy; a bare state under Laissez-Faire
        "peace": ((15, -0.25), (15, 1.0)),     # a court bars it, or Right to Associate; Paternalism below 0, law open
        "drop": ((10, 0.0), (10, 1.0)),        # any petition; a petition for relief
    }
    RANGES = {  # none, Neocameralism, Contracted Administration, both (-75%)
        "ease": ((15, 100), (8, 90), (11, 100), (4, 45)),
        "down": ((10, 20), (5, 10), (8, 15), (3, 5)),
        "back": ((15, 75), (8, 38), (11, 56), (4, 19)),
        "gov": ((15, 45), (8, 23), (11, 34), (4, 11)),
        "inv": ((15, 40), (8, 20), (11, 30), (4, 10)),
        "peace": ((11, 30), (6, 15), (8, 23), (3, 8)),
        "drop": ((10, 20), (5, 10), (8, 15), (3, 5)),
    }

    def test_the_ranges(self):
        e = FavorEngine()
        for req, ((lo_base, lo), (hi_base, hi)) in self.EXTREMES.items():
            for (label, laws), want in zip(LAW_SETS.items(), self.RANGES[req]):
                got = tuple(e.ev(f"te_pa_fv_price_{req}",
                                 firm(country(laws), req, a, b if req == "ease" else None))
                            for b, a in ((lo_base, lo), (hi_base, hi)))
                with self.subTest(request=req, laws=label):
                    self.assertEqual(got, want)

    def test_the_pairing(self):
        """The owner's pairing: under Neocameralism a firm's Connections count double in court and its favors cost
        half; with Contracted Administration as well, Connections stay at double (their own cap) and favors cost a
        quarter. (Weight of Connections, factor on a request's price.)"""
        e = FavorEngine()
        table = {"none": (1.0, 1.0), "Neocameralism": (2.0, 0.5), "Contracted Administration": (1.5, 0.75),
                 "both": (2.0, 0.25), "Oligarchy": (1.5, 1.0)}
        sets = dict(LAW_SETS, Oligarchy=("law_oligarchy",))
        for label, (weight, factor) in table.items():
            f = firm(country(sets[label]))
            with self.subTest(laws=label):
                self.assertAlmostEqual(e.ev("te_pa_case_conn_weight_value", f), weight)
                self.assertAlmostEqual(e.ev("te_pa_fv_law_factor", f), factor)


if __name__ == "__main__":
    unittest.main()
