# -*- coding: utf-8 -*-
"""A negotiated amount prints what it comes to, not a rule for working it out.

Several treaty articles are agreed in basis points of GDP, in percent of cover
or in aid levels. The Add dialog, the draft row and the signed row show the
real figure for the two countries (owner, 2026-12-27): TE_ARTICLE_QUANTITY_
WORTH and the rows' own keys, read through te_treaty_amount_display_values.txt.
Loc multiplies each script value by the amount, so nothing in the engine ties
the display to the charge. These tests do: they work both out from the script
and compare them.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def script_values(*rels):
    """name -> body (or bare number) of each top-level script value."""
    out = {}
    for rel in rels:
        text = re.sub(r"#[^\n]*", "", read(rel))
        for m in re.finditer(r"^(\w+) = (?:\{ value = ([-\d.]+) \}|\{(.*?)^\}|([-\d.]+))",
                             text, re.M | re.S):
            out[m.group(1)] = next(g for g in m.groups()[1:] if g is not None).strip()
    return out


VALUES = script_values(
    "common/script_values/te_treaty_amount_display_values.txt",
    "common/script_values/te_monetary_arrangement_script_values.txt",
    "common/script_values/te_ln_values.txt",
)
ENGINE = {"gdp": 0.0, "te_mon_scaled_debt_premium": 0.0}


def tokens(body):
    return re.findall(r'"[^"]*"|[{}]|[<>=?!]+|[^\s{}=<>?!]+', body)


def parse(toks):
    out = []
    while toks and toks[0] != "}":
        key = toks.pop(0)
        toks.pop(0)  # the operator
        if toks[0] == "{":
            toks.pop(0)
            val = parse(toks)
            toks.pop(0)
        else:
            val = toks.pop(0)
        out.append((key, val))
    return out


def number(token, env):
    """A literal, an engine figure, a variable or another script value."""
    if isinstance(token, list):
        return run(token, env)
    try:
        return float(token)
    except ValueError:
        pass
    token = token.replace('"', "")
    if token in env:
        return env[token]
    body = VALUES[token]
    return float(body) if re.fullmatch(r"[-\d.]+", body) else run(parse(tokens(body)), env)


def holds(limit, env):
    """Only `has_variable`, `var:x = n` and `var:x >= n` are met here."""
    for key, val in limit:
        if key == "has_variable":
            if f"var:{val}" not in env:
                return False
        elif key.startswith("var:"):
            if env.get(key) != float(val):
                return False
        else:
            raise AssertionError(f"unknown trigger {key}")
    return True


def run(body, env):
    v = 0.0
    for key, val in body:
        if key == "if":
            if holds(dict(val)["limit"], env):
                v = apply(v, [kv for kv in val if kv[0] != "limit"], env)
        elif key == "else_if":
            continue
        else:
            v = apply(v, [(key, val)], env)
    return v


def apply(v, steps, env):
    for key, val in steps:
        n = number(val, env)
        v = {"value": lambda: n, "add": lambda: v + n, "subtract": lambda: v - n,
             "multiply": lambda: v * n, "divide": lambda: v / n,
             "min": lambda: max(v, n), "max": lambda: min(v, n)}[key]()
    return v


def value(name, **env):
    return number(name, {k.replace("var_", "var:"): float(x) for k, x in env.items()})


class DisplayMatchesTheChargeTests(unittest.TestCase):
    GDP = 40_000_000.0

    def test_swap_line_size(self):
        limit = value("te_mon_swap_line_limit", gdp=self.GDP, var_te_mon_swap_size_bp=350)
        self.assertAlmostEqual(350 * value("te_ta_show_gdp_bp", gdp=self.GDP), limit)

    def test_provider_premium(self):
        # te_mon_arr_swap_cost_to_root: the cut x the GDP ratio x the size factor.
        ratio = (value("te_ta_show_gdp_billions", gdp=self.GDP)
                 * value("te_ta_show_per_billion", gdp=4 * self.GDP))
        self.assertAlmostEqual(ratio, 0.25)
        charged = (value("te_mon_swap_premium_cut")
                   * value("te_mon_swap_size_factor", var_te_mon_swap_size_bp=350) * ratio)
        self.assertAlmostEqual(350 * value("te_ta_show_swap_premium_bp") * ratio, charged)

    def test_receivership_payment(self):
        bp = value("te_mon_receivership_bp_or_default", var_te_mon_receivership_bp=20)
        self.assertAlmostEqual(20 * value("te_ta_show_gdp_bp", gdp=self.GDP), self.GDP * bp / 10000)
        self.assertRegex(VALUES["te_mon_receivership_take_share"], r"divide = 10000")

    def test_guarantee_call(self):
        # te_mon_lolr_honour_cost is read after the call is counted.
        for past in range(0, 6):
            env = {"var_te_mon_lolr_calls": past} if past else {}
            charged = value("te_mon_lolr_honour_cost", gdp=self.GDP, var_te_mon_lolr_calls=past + 1)
            with self.subTest(past=past):
                self.assertAlmostEqual(100 * value("te_ta_show_lolr_call_pct", gdp=self.GDP, **env), charged)

    def test_guarantee_relief(self):
        env = {"te_mon_scaled_debt_premium": 3.0}
        self.assertAlmostEqual(100 * value("te_ta_show_relief_pct", **env), value("te_mon_lolr_relief", **env))

    def test_loan_first_payment(self):
        total = 500 * value("te_ta_show_gdp_bp", gdp=self.GDP)
        rate = value("te_ln_rate_asked", var_te_rate_paid_pts=5)
        due = value("te_ln_due_now", var_te_ln_left=total, var_te_ln_rate=rate,
                    var_te_ln_part=total / value("te_ln_months"))
        shown = (500 * value("te_ta_show_gdp_millions", gdp=self.GDP)
                 * value("te_ta_show_loan_first_payment", var_te_rate_paid_pts=5))
        self.assertAlmostEqual(shown, due)

    def test_economic_aid(self):
        body = VALUES["te_ln_aid_now"].split()
        self.assertEqual(body[:6], ["value", "=", "gdp", "divide", "=", "120000"])
        self.assertAlmostEqual(value("te_ta_show_gdp_bp_month", gdp=self.GDP), self.GDP / 120000)

    def test_aid_levels(self):
        modifiers = read("common/static_modifiers/te_treaty_amount_modifiers.txt")
        for institution in ("schools", "health_system", "police"):
            with self.subTest(institution=institution):
                mult = float(re.search(
                    rf"country_institution_cost_institution_{institution}_mult = ([\d.]+)", modifiers).group(1))
                body = VALUES[f"te_ta_show_aid_levels_{institution}"]
                self.assertIn(f"institution_investment_level(institution_{institution})", body)
                self.assertIn(f"multiply = -{mult}", body)


class WorthLocTests(unittest.TestCase):
    KEYS = ("TE_ARTICLE_QUANTITY_WORTH", "TE_TREATY_DRAFT_SELECTED_QUANTITY", "TE_ARTICLE_QUANTITY_ROW_UNIT")

    @classmethod
    def setUpClass(cls):
        cls.loc = dict(re.findall(r'^ (\w+):\d* "(.*)"\s*$',
                                  read("localization/english/te_miscellaneous_l_english.yml"), re.M))

    def test_gui_shows_it_in_all_three_places(self):
        for gui, line in (("right_click_menu.gui", 'text = "TE_ARTICLE_QUANTITY_WORTH"'),
                          ("treaty_draft_panel.gui", 'tooltip = "TE_ARTICLE_QUANTITY_ROW_TT"'),
                          ("treaty_panel.gui", 'tooltip = "TE_ARTICLE_QUANTITY_WORTH_SIGNED"')):
            with self.subTest(gui=gui):
                self.assertIn(line, read(f"gui/{gui}"))

    def test_every_article_agreed_in_a_share_has_a_worth(self):
        # Each article whose unit is a share, a percent of cover or a level that costs a share.
        unit = self.loc["TE_ARTICLE_QUANTITY_UNIT"]
        shares = re.findall(r"HasType\('(\w+)'\), 'TE_ARTICLE_QUANTITY_UNIT_(?:BASIS_POINTS|PERCENT_COVER)'", unit)
        self.assertIn("swap_line", shares)
        for key in ("TE_ARTICLE_QUANTITY_WORTH", "TE_ARTICLE_QUANTITY_WORTH_SIGNED"):
            for article in shares + ["education_aid", "healthcare_aid", "security_aid"]:
                with self.subTest(key=key, article=article):
                    self.assertIn(f"HasType('{article}')", self.loc[key])

    def test_branches_and_values_exist(self):
        seen = [k for k in self.loc if k.startswith(("TE_ARTICLE_QUANTITY_WORTH", "TE_ARTICLE_QUANTITY_ROW"))]
        self.assertGreater(len(seen), 30)
        for key in seen + ["TE_TREATY_DRAFT_SELECTED_QUANTITY", "TE_TREATY_SELECTED_QUANTITY"]:
            with self.subTest(key=key):
                for branch in re.findall(r"'(TE_[A-Z_]+)'", self.loc[key]):
                    self.assertIn(branch, self.loc)
                for name in re.findall(r"ScriptValue\('(\w+)'\)", self.loc[key]):
                    self.assertIn(name, VALUES)

    def test_signed_twin_reads_the_same_figures(self):
        for key, text in self.loc.items():
            if not key.startswith("TE_ARTICLE_QUANTITY_WORTH_") or f"{key}_SIGNED" not in self.loc:
                continue
            if key.endswith("UN_SUPPORT"):  # the draft waits for a state; a signed one has it
                continue
            if key.endswith("GOVERNMENT_LOAN"):  # paid once, at signing: see the next test
                continue
            twin = (text.replace("ArticleDraft.GetFirstOrSource", "Article.GetFirstOrSourceCountry")
                    .replace("ArticleDraft.GetSecondOrTarget", "Article.GetSecondOrTargetCountry")
                    .replace("ArticleDraft.", "Article."))
            with self.subTest(key=key):
                self.assertEqual(self.loc[f"{key}_SIGNED"], twin)

    def test_a_signed_loan_is_not_priced_again(self):
        """The sum and the rate are fixed at signing. Worked out from today's GDP and rate, a
        signed loan would show figures nobody agreed to, so its text points at the entry."""
        text = self.loc["TE_ARTICLE_QUANTITY_WORTH_GOVERNMENT_LOAN_SIGNED"]
        self.assertNotIn("ScriptValue", text)
        self.assertIn("$je_te_government_loans$", text)

    def test_no_formula_is_left_in_the_articles_text(self):
        concepts = read("localization/english/te_concepts_l_english.yml")
        for article in ("swap_line", "lender_of_last_resort", "debt_receivership", "te_government_loan"):
            with self.subTest(article=article):
                text = re.search(rf'^ {article}_effects_desc:\d* "(.*)"', concepts, re.M).group(1)
                self.assertNotRegex(text, r"[÷×]|1/240")


if __name__ == "__main__":
    unittest.main()
