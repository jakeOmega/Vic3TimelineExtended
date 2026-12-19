"""What the firms take from the investment pool, shown where the player looks (the pa7 follow-up).

The owner, 2026-12-02: "Can we be sure that this is appropriately, clearly, and concisely explained in the UI ...
The investment pool is a critical aspect of economic growth, so the downside of reducing investment is something
players will care about." Each quarter a firm keeps back part of its dividends as Funds, and that sum leaves its
country's investment pool then (te_pa_retain_quarter). The figures (te_pa_core_values.txt):

  * a firm's: what it kept back last quarter, at that rate for a year (te_pa_row_kb_year, from its row's copy
    te_pa_r_ret_q), its cartel's rents in it (te_pa_row_kb_rent_year, te_pa_r_rent_q), and its share of the pool's
    gross income over a year (te_pa_row_kb_share);
  * the country's: all its firms together, summed as each debit lands (te_pa_kb_q, te_pa_kb_rent_q, set to 0 at the
    start of te_pa_quarter's walk), the same three (te_pa_kb_year_value, te_pa_kb_rent_year_value,
    te_pa_kb_share_value).

A share's base is the pool's gross income over a year as te_pa_funds_year_firm reads it (te_pa_pool_income_year,
which reads te_pa_home_pool_income_year: investment_pool_gross_income, weekly, x52), and a share is 0 where that
income is 0 or less, so nothing divides by it. The model below is checked against the script values, the quarter's
sums against a run of te_pa_retain_quarter, and the hovers' keys against the GUI.
"""
from __future__ import annotations

import re
import unittest

from test_private_actors_suit import Engine, Scope, block, gui_type, no_comments, text
from gui_test_helpers import pa_gui

CORE_VALUES = "common/script_values/te_pa_core_values.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
CUSTOM = "common/customizable_localization/te_pa_custom_loc.txt"
MISC = "localization/english/te_miscellaneous_l_english.yml"
CONCEPTS = "localization/english/te_concepts_l_english.yml"
WEEKS, QUARTERS = 52, 4


def model(ret_q: float, rent_q: float, weekly_income: float) -> tuple[float, float, float]:
    """A year at last quarter's rate, its rents, and its share of the pool's yearly gross income (0 at no income)."""
    year = ret_q * QUARTERS
    income = max(weekly_income * WEEKS, 0.0)
    return year, rent_q * QUARTERS, (year / income if income > 0 else 0.0)


def loc(rel: str) -> dict:
    out = {}
    for line in text(rel).split("\n"):
        m = re.match(r' ([\w.]+):0 "(.*)"', line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def _self_check(key, arg) -> bool:
    """An if whose limit reads the funds_retained self-check's marks (te_pa_sc_*): its arm and its read."""
    if key != "if" or not isinstance(arg, list):
        return False
    limit = next((a for k, _o, a in arg if k == "limit"), [])

    def names(node):
        for k, _o, a in node if isinstance(node, list) else []:
            yield a if isinstance(a, str) else ""
            yield from names(a)
    return any(v.startswith("te_pa_sc_") for v in names(limit))


class PoolEngine(Engine):
    """The suit's evaluator, with the investment pool's add and the quarter's side effects a retain needs."""

    def run(self, pairs, s):
        # In order, a run of ordinary statements at a time, so an if/else_if chain stays whole.
        rest = []
        for key, op, arg in pairs:
            if (key == "add_investment_pool" or key.startswith("te_pa_debug_") or key in ("te_pa_income", "te_pa_bs_note")
                    or _self_check(key, arg)):
                if rest:
                    super().run(rest, s)
                    rest = []
                if key == "add_investment_pool":
                    s.values["investment_pool"] = float(s.values.get("investment_pool", 0.0)) + self.ev(arg, s)
                # else: the self-check's reads and the year's tallies, not what this test models
            else:
                rest.append((key, op, arg))
        if rest:
            super().run(rest, s)


class ValuesTest(unittest.TestCase):
    CASES = (
        # last quarter's sum, its cartel's part, the pool's weekly gross income
        (0.0, 0.0, 1000.0),          # nothing kept back (at capacity, an empty pool, Command Economy)
        (1250.0, 0.0, 20000.0),      # no cartel
        (1250.0, 400.0, 20000.0),    # a cartel's rents in it
        (1250.0, 400.0, 0.0),        # no income now: no share, never a division by 0
        (1250.0, 400.0, -50.0),      # a negative reading counts as 0
        (85.5, 30.0, 7.5),           # small figures
    )

    def test_a_firms_figures_follow_the_model(self):
        e = Engine()
        for ret_q, rent_q, weekly in self.CASES:
            with self.subTest(ret_q=ret_q, rent_q=rent_q, income=weekly):
                country = Scope("country")
                country.values["investment_pool_gross_income"] = weekly
                firm = Scope("company", owner=country, te_pa_ret_q=ret_q, te_pa_rent_q=rent_q)
                row = Scope("container", te_pa_r_firm=firm, te_pa_r_ret_q=ret_q, te_pa_r_rent_q=rent_q)
                year, rent, share = model(ret_q, rent_q, weekly)
                self.assertAlmostEqual(e.ev("te_pa_row_kb_year", row), year, places=6)
                self.assertAlmostEqual(e.ev("te_pa_row_kb_rent_year", row), rent, places=6)
                self.assertAlmostEqual(e.ev("te_pa_row_kb_share", row), share, places=9)
                # the base is the one the Funds rate reads
                self.assertAlmostEqual(e.ev("te_pa_row_pool_income_year", row), e.ev("te_pa_pool_income_year", firm))

    def test_a_row_before_its_first_quarter_reads_0(self):
        e = Engine()
        country = Scope("country")
        country.values["investment_pool_gross_income"] = 500.0
        row = Scope("container", te_pa_r_firm=Scope("company", owner=country))
        for name in ("te_pa_row_kb_year", "te_pa_row_kb_rent_year", "te_pa_row_kb_share"):
            self.assertEqual(e.ev(name, row), 0.0, name)
        self.assertEqual(e.ev("te_pa_row_pool_income_year", Scope("container")), 0.0)

    def test_the_countrys_figures_follow_the_model(self):
        e = Engine()
        for kb_q, rent_q, weekly in self.CASES:
            with self.subTest(kb_q=kb_q, rent_q=rent_q, income=weekly):
                country = Scope("country", te_pa_kb_q=kb_q, te_pa_kb_rent_q=rent_q)
                country.values["investment_pool_gross_income"] = weekly
                year, rent, share = model(kb_q, rent_q, weekly)
                self.assertAlmostEqual(e.ev("te_pa_kb_year_value", country), year, places=6)
                self.assertAlmostEqual(e.ev("te_pa_kb_rent_year_value", country), rent, places=6)
                self.assertAlmostEqual(e.ev("te_pa_kb_share_value", country), share, places=9)
        unset = Scope("country")
        unset.values["investment_pool_gross_income"] = 100.0
        for name in ("te_pa_kb_year_value", "te_pa_kb_rent_year_value", "te_pa_kb_share_value"):
            self.assertEqual(e.ev(name, unset), 0.0, name)

    def test_the_funds_rate_reads_the_same_base(self):
        e = Engine()
        for weekly in (0.0, -10.0, 1234.5):
            country = Scope("country")
            country.values["investment_pool_gross_income"] = weekly
            firm = Scope("company", owner=country)
            self.assertAlmostEqual(e.ev("te_pa_pool_income_year", firm), max(weekly, 0.0) * WEEKS)
            self.assertAlmostEqual(e.ev("te_pa_home_pool_income_year", country), max(weekly, 0.0) * WEEKS)
        self.assertIn("value = te_pa_pool_income_year", block(CORE_VALUES, "te_pa_funds_year_firm"))

    def test_a_small_firms_funds_rate_keeps_its_digits(self):
        """The Funds rate is the pool's yearly income over the country's levels times the firm's levels, not the
        firm's share of the levels times the income: the engine stores units of 1e-5, so a share under 0.00001 was
        stored as 0 and a small firm's Funds never grew. A firm's levels past the country's count as the country's
        (the old share's ceiling of 1)."""
        e = Engine(te_pa_funds_prosperity_factor=1.0, te_pa_cartel_funds_factor=1.0, te_pa_banking_slump=0,
                   te_pa_private_ownership_ended=0)
        weekly, home = 4.0e8, 200000.0
        for levels, want_levels in ((1, 1), (3, 3), (4000, 4000), (200000, 200000), (500000, 200000)):
            with self.subTest(levels=levels):
                country = Scope("country")
                country.values["investment_pool_gross_income"] = weekly
                country.values["building_levels"] = home
                firm = Scope("company", owner=country, te_pa_levels=levels)
                self.assertAlmostEqual(e.ev("te_pa_funds_year_firm", firm), weekly * WEEKS * want_levels / home * 0.1,
                                       places=3)
        # in the engine's units the old order is 0 for the smallest firms and the new one is not
        unit = 100000
        share = int(1 / home * unit)                        # 0.00000 for a firm of one level
        self.assertEqual(share, 0)
        year = block(CORE_VALUES, "te_pa_funds_year_firm")
        self.assertLess(year.index("divide = te_pa_home_levels_floor"), year.index("multiply = te_pa_funds_levels_value"))
        self.assertNotIn("te_pa_funds_level_share", year)


class QuarterTest(unittest.TestCase):
    """The country's sums are the firms' debits: run te_pa_retain_quarter for a country's firms in turn."""

    FIRMS = (
        # what the quarter keeps back (te_pa_retain_value), the cartel's Funds factor (1: none)
        (900.0, 1.0),
        (2400.0, 1.5),
        (0.0, 2.0),      # at capacity: nothing kept back, no rents, nothing summed
        (300.0, 2.0),
    )

    def run_quarter(self, pool):
        e = PoolEngine(te_pa_private_ownership_ended=0)
        country = Scope("country", te_pa_kb_q=0.0, te_pa_kb_rent_q=0.0)
        country.values.update({"investment_pool": pool, "investment_pool_gross_income": 1000.0})
        firms = []
        for keep, factor in self.FIRMS:
            # te_pa_retain_value itself: the quarter's accrual, held to the room under the cap (none here) and to
            # what the pool holds as this firm's turn in the walk comes
            firm = Scope("company", owner=country)
            firm.values.update({"te_pa_funds_quarter": keep, "te_pa_funds_room": 1e12, "te_pa_cartel_funds_factor": factor})
            e.run(e.EFFECTS["te_pa_retain_quarter"], firm)
            firms.append(firm)
        return country, firms

    def test_the_sums_are_the_debits(self):
        # an ample pool, and one the walk empties (the later firms keep back what is left, then nothing)
        for pool in (1e9, 1000.0):
            with self.subTest(pool=pool):
                country, firms = self.run_quarter(pool)
                kept = sum(f.vars["te_pa_ret_q"] for f in firms)
                rents = sum(f.vars["te_pa_rent_q"] for f in firms)
                self.assertAlmostEqual(country.vars["te_pa_kb_q"], kept)
                self.assertAlmostEqual(country.vars["te_pa_kb_rent_q"], rents)
                self.assertAlmostEqual(pool - country.values["investment_pool"], kept)
                self.assertNotIn("te_pa_ret_amt", country.vars)
                # the rents are q (c - 1) / c of each firm's sum
                for (keep, factor), f in zip(self.FIRMS, firms):
                    self.assertAlmostEqual(f.vars["te_pa_rent_q"], f.vars["te_pa_ret_q"] * (factor - 1) / factor)
                self.assertLessEqual(country.vars["te_pa_kb_rent_q"], country.vars["te_pa_kb_q"])

    def test_the_firms_add_up_to_the_country(self):
        e = Engine()
        country, firms = self.run_quarter(1e9)
        rows = [Scope("container", te_pa_r_firm=f, te_pa_r_ret_q=f.vars["te_pa_ret_q"],
                      te_pa_r_rent_q=f.vars["te_pa_rent_q"]) for f in firms]
        for name, total in (("te_pa_row_kb_year", "te_pa_kb_year_value"),
                            ("te_pa_row_kb_rent_year", "te_pa_kb_rent_year_value"),
                            ("te_pa_row_kb_share", "te_pa_kb_share_value")):
            with self.subTest(figure=name):
                self.assertAlmostEqual(sum(e.ev(name, r) for r in rows), e.ev(total, country), places=6)

    def test_the_walk_starts_the_sums_at_0(self):
        body = no_comments(block(CORE_EFFECTS, "te_pa_quarter"))
        walk = body.index("te_pa_accrue = yes")
        for var in ("te_pa_kb_q", "te_pa_kb_rent_q"):
            self.assertLess(body.index(f"set_variable = {{ name = {var} value = 0 }}"), walk, var)

    def test_the_sums_are_added_where_the_debit_lands(self):
        body = no_comments(block(CORE_EFFECTS, "te_pa_retain_quarter"))
        hit = body.index("add_investment_pool = te_pa_retain_pool_hit")
        added = body.index("change_variable = { name = te_pa_kb_q add = var:te_pa_ret_amt }")
        self.assertLess(hit, added)
        self.assertLess(added, body.index("remove_variable = te_pa_ret_amt"))
        self.assertIn("change_variable = { name = te_pa_kb_rent_q add = scope:te_pa_ret_firm.var:te_pa_rent_q }", body)
        # te_pa_retain_quarter has one caller, the quarter's walk, so the sums are the quarter's
        callers = [m.start() for m in re.finditer(r"te_pa_retain_quarter = yes", no_comments(text(CORE_EFFECTS)))]
        self.assertEqual(len(callers), 1)

    def test_the_row_copies_the_quarters_figures(self):
        body = no_comments(block(CORE_EFFECTS, "te_pa_row_sync"))
        # in the firm's branch, before the movement actor's (whose row copies its dues)
        actor = body.index("FROM = te_pa_inc_dues_y")
        for frm, to in (("te_pa_ret_q", "te_pa_r_ret_q"), ("te_pa_rent_q", "te_pa_r_rent_q")):
            line = f"te_pa_copy_from = {{ FIRM = te_pa_sync_firm FROM = {frm} TO = {to} }}"
            self.assertEqual(body.count(line), 1, line)
            self.assertLess(body.index(line), actor, line)


class TextTest(unittest.TestCase):
    """Each hover names what it says, binds where the GUI shows it, and says nothing as the player on a public tab."""

    def test_the_hovers_are_bound(self):
        widgets = pa_gui()
        self.assertIn('tooltip = "te_pa_row_funds_tt"', gui_type("te_pa_page_currencies"))
        # the national balance sheet moved the overview's line into the firms' account (the Year in Brief): the year's
        # kept-back line, whose hover gives the explanation and the current rate
        self.assertIn('tooltip = "te_pa_bs_kb_tt"', gui_type("te_pa_brief_panel"))
        self.assertIn("[Country.GetCustom('te_pa_ov_kb_line')]", loc(MISC)["te_pa_bs_kb_tt"])
        self.assertIn('tooltip = "te_pa_chip_cartel_tt"', gui_type("te_pa_card_cartel"))
        self.assertIn('tooltip = "te_pa_aw_cartel_funds_tt"', gui_type("te_pa_card_cartel"))
        self.assertIn('tooltip = "te_pa_sum_cartel_tt"', widgets)
        misc = loc(MISC)
        self.assertIn("[ScriptContainer.GetCustom('te_pa_kb_line')]", misc["te_pa_row_funds_tt"])
        self.assertEqual(misc["te_pa_row_bar_funds_tt"], "$te_pa_row_funds_tt$")
        for key in ("te_pa_chip_cartel_tt", "te_pa_aw_cartel_funds_tt"):
            self.assertIn("[ScriptContainer.GetCustom('te_pa_cartel_pool_line')]", misc[key], key)
        self.assertIn("$te_pa_chip_cartel_tt$", misc["te_pa_sum_cartel_tt"])
        self.assertIn("[Country.GetCustom('te_pa_ov_kb_rent_part')]", misc["te_pa_bs_kb_tt"])
        # the owner, 2026-12-02: "Maybe "Investment Reduction", with that as a new concept explaining it is money they
        # would normally invest that instead goes to their Funds?" The Funds concept points at it; it ends on the
        # player's firms together (a concept has no country of its own: the player's, named by its adjective)
        concepts = loc(CONCEPTS)
        self.assertIn("[concept_te_pa_investment_reduction]", concepts["concept_te_pa_funds_desc"])
        ir = concepts["concept_te_pa_investment_reduction_desc"]
        self.assertTrue(ir.endswith("[GetPlayer.GetCustom('te_pa_kb_concept_line')]"))
        for phrase in ("would normally pay into the [concept_investment_pool]", "[concept_te_pa_funds]",
                       "last quarter", "three months", "at capacity", "is zero"):
            self.assertIn(phrase, ir)
        self.assertEqual(loc(MISC)["concept_te_pa_investment_reduction"], "Investment Reduction")
        self.assertIn("concept_te_pa_investment_reduction = {}", text("common/game_concepts/extra_concepts.txt"))

    def test_the_figure_is_called_investment_reduction(self):
        """The owner: "Kept Back reads awkwardly to me." Each text that gives the figure names it, linked."""
        misc = loc(MISC)
        for key in ("te_pa_kb_line_share", "te_pa_kb_line_plain", "te_pa_kb_line_none", "te_pa_cartel_pool_some",
                    "te_pa_cartel_pool_none", "te_pa_ov_kb_share", "te_pa_ov_kb_plain", "te_pa_ov_kb_none"):
            with self.subTest(key=key):
                self.assertEqual(misc[key].count("[concept_te_pa_investment_reduction]"), 1, misc[key])
        self.assertIn("[concept_te_pa_investment_reduction]", misc["te_pa_how_currencies"])
        self.assertIn("#b Investment Reduction#!", misc["te_pa_bs_kb_tt"])
        self.assertIn("(they keep it rather than invest it)", misc["te_pa_bs_kb_tt"])
        self.assertIn("A firm's Investment Reduction is zero once", misc["te_pa_bs_kb_tt"])
        for key, value in misc.items():
            if key.startswith("te_pa_") or key.startswith("concept_te_pa_"):
                self.assertNotIn("Kept Back", value, key)

    def test_the_custom_lines_name_their_keys(self):
        custom = no_comments(text(CUSTOM))
        misc = loc(MISC)
        for name, keys in (("te_pa_kb_line", ("te_pa_kb_line_share", "te_pa_kb_line_plain", "te_pa_kb_line_none")),
                           ("te_pa_kb_rent_part", ("te_pa_kb_rent_some", "te_pa_empty")),
                           ("te_pa_cartel_pool_line", ("te_pa_cartel_pool_some", "te_pa_cartel_pool_none")),
                           ("te_pa_ov_kb_line", ("te_pa_ov_kb_share", "te_pa_ov_kb_plain", "te_pa_ov_kb_none")),
                           ("te_pa_ov_kb_rent_part", ("te_pa_ov_kb_rent_some", "te_pa_empty")),
                           ("te_pa_kb_concept_line", ("te_pa_kb_concept_share", "te_pa_kb_concept_plain",
                                                      "te_pa_kb_concept_none"))):
            with self.subTest(custom=name):
                body = custom[custom.index(f"\n{name} = {{"):]
                body = body[:body.index("\n}\n")]
                self.assertEqual(re.findall(r"localization_key = (\w+)", body), list(keys))
                for key in keys:
                    self.assertIn(key, misc)
        # a share only where it is above 0, so the pool's 0 income never prints "0.0%"
        self.assertIn("te_pa_row_kb_share > 0", custom[custom.index("\nte_pa_kb_line = {"):])
        self.assertIn("te_pa_kb_share_value > 0", custom[custom.index("\nte_pa_ov_kb_line = {"):])
        self.assertIn("te_pa_kb_share_value > 0", custom[custom.index("\nte_pa_kb_concept_line = {"):])

    def test_a_money_figure_switches_its_format_at_1000(self):
        misc = loc(MISC)
        for fig in ("te_pa_kb_fig", "te_pa_kb_rent_fig", "te_pa_ov_kb_fig", "te_pa_ov_kb_rent_fig", "te_pa_kb_p_fig"):
            with self.subTest(figure=fig):
                self.assertIn("'(CFixedPoint)1000' ), " + f"'{fig}_n', '{fig}_k' )]", misc[fig])
                self.assertTrue(misc[f"{fig}_n"].endswith("|0]") and misc[f"{fig}_k"].endswith("|K]"))
        for key in ("te_pa_kb_line_share", "te_pa_kb_line_plain", "te_pa_kb_rent_some", "te_pa_cartel_pool_some",
                    "te_pa_ov_kb_share", "te_pa_ov_kb_plain", "te_pa_ov_kb_rent_some", "te_pa_kb_concept_share",
                    "te_pa_kb_concept_plain"):
            self.assertRegex(misc[key], r"@money!#v \$te_pa_\w+_fig\$#!", key)

    def test_the_funds_hover_names_its_capacity(self):
        """The owner, 2026-12-02: "I think it would be clearer to just call it a capacity - something like "X% of
        capacity. The capacity is 5 years' worth of funds income at today's rate, and is where the bar ends"."""
        tt = loc(MISC)["te_pa_row_funds_tt"]
        self.assertIn("#! of capacity. The capacity is #v ", tt)
        self.assertIn("and is where the bar ends.", tt)
        self.assertNotIn("the most it keeps back", tt)

    def test_the_public_text_does_not_speak_as_the_player(self):
        misc = loc(MISC)
        personal = re.compile(r"\b(you|your|yours|we|our|ours|us)\b", re.I)
        for key in ("te_pa_row_funds_tt", "te_pa_kb_line_share", "te_pa_kb_line_plain", "te_pa_kb_line_none",
                    "te_pa_kb_rent_some", "te_pa_cartel_pool_some", "te_pa_cartel_pool_none", "te_pa_ov_kb_share",
                    "te_pa_ov_kb_plain", "te_pa_ov_kb_none", "te_pa_bs_kb_tt", "te_pa_ov_kb_rent_some",
                    "te_pa_aw_cartel_funds_tt", "te_pa_aw_cartel_cut_tt", "te_pa_cut_desc", "te_pa_cartel_rents_desc",
                    "te_pa_cartel_status_unproven", "te_pa_chip_cartel_tt"):
            with self.subTest(key=key):
                self.assertIsNone(personal.search(re.sub(r"\[[^\]]*\]", "", misc[key])), misc[key])
                self.assertNotIn("GetPlayer", misc[key])
        for key in ("te_pa_kb_concept_share", "te_pa_kb_concept_plain", "te_pa_kb_concept_none"):
            with self.subTest(concept_line=key):
                self.assertIsNone(personal.search(re.sub(r"\[[^\]]*\]", "", misc[key])), misc[key])


if __name__ == "__main__":
    unittest.main()
