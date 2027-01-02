"""Monetary funds: international organizations with purpose 11 (docs/systems/mod_systems/monetary_fund.md)."""

import re
import unittest
from pathlib import Path

from test_te_io_league import CUSTOM, GUI, IO_EFFECTS, LOC, MODIFIERS, block, code, flat

ROOT = Path(__file__).resolve().parent
TRIGGERS = code("common/scripted_triggers/te_io_fund_triggers.txt")
VALUES = code("common/script_values/te_io_fund_values.txt")
EFFECTS = code("common/scripted_effects/te_io_fund_effects.txt")
BUTTONS = code("common/scripted_guis/te_io_fund_sguis.txt")
TERMS = range(1, 8)
SAVINGS = range(1, 6)
LENT = ("te_io_rf_t7", "te_io_rf_m", "te_io_rf_d", "te_io_rf_d0", "te_io_rf_o")


def figure(name):
    return float(re.search(rf"^{name} = ([\d.]+)", VALUES, re.M).group(1))


def treaty(text):
    """What a treaty's block says of its two sides, its binding period and its articles."""
    body = flat(text)
    start, end = body.index("first_country"), "target_country = scope:te_io_rf_l"
    return body[start:body.index(end, start) + len(end)]


class TermTest(unittest.TestCase):
    def test_every_term_is_opened_picked_taken_and_worded(self):
        for n in TERMS:
            self.assertTrue(block(TRIGGERS, f"te_io_rf_can_{n}"))
            self.assertIn(f"te_io_rf_pick_check = {{ N = {n} }}", block(EFFECTS, "te_io_rf_picks_check"))
            self.assertIn(f"te_io_rf_term_take = {{ N = {n} }}", block(EFFECTS, "te_io_rf_start"))
            self.assertIn(f"te_io_rf_toggle = {{ N = {n} }}", BUTTONS)
            self.assertIn(f"te_io_var_forget = {{ N = te_io_rf_x{n} }}", block(EFFECTS, "te_io_rf_ai_pick"))
            for suffix in ("", "_s", "_tt"):
                self.assertIn(f"te_io_rf_term_{n}{suffix}", LOC)
            self.assertRegex(GUI, rf"te_io_rfo?', MakeScopeValue\( '\(CFixedPoint\){n}'")
        for op in (8, 9):
            self.assertRegex(GUI, rf"te_io_rfo?', MakeScopeValue\( '\(CFixedPoint\){op}'")

    def test_the_first_five_save_money_and_one_of_them_is_due(self):
        for name, pattern in (("te_io_rf_savings_open", r"te_io_rf_can_(\d)"), ("te_io_rf_savings_picked", r"te_io_rf_on_(\d)")):
            self.assertEqual({int(n) for n in re.findall(pattern, block(VALUES, name))}, set(SAVINGS), name)
        self.assertEqual({int(n) for n in re.findall(r"has_variable = te_io_rf_x(\d)", block(EFFECTS, "te_io_rf_ai_saving"))}, set(SAVINGS))

    def test_a_term_with_a_modifier_is_put_on_and_ends_with_the_program(self):
        for n in range(1, 7):
            self.assertTrue(block(MODIFIERS, f"te_io_mod_rf{n}"))
            self.assertIn(f"te_io_rf_sync_one = {{ N = {n} }}", block(EFFECTS, "te_io_rf_sync"))
            self.assertIn(f"te_io_var_forget = {{ N = te_io_rf_t{n} }}", block(EFFECTS, "te_io_rf_end"))

    def test_the_words_give_the_modifiers_figures(self):
        said = {1: ("country_government_wages_mult", "20%"), 3: ("state_welfare_payments_mult", "50%"), 4: ("country_military_wages_mult", "25%")}
        for n, (name, text) in said.items():
            value = float(re.search(rf"{name} = (-[\d.]+)", block(MODIFIERS, f"te_io_mod_rf{n}")).group(1))
            self.assertEqual(f"{-value:.0%}", text)
            self.assertIn(text, LOC[f"te_io_rf_term_{n}_tt"])

    def test_subsidies_end_while_their_term_holds(self):
        self.assertIn("has_variable = te_io_rf_t2", code("common/scripted_effects/te_subsidy_effects.txt"))


class RightsTest(unittest.TestCase):
    def test_the_treaty_made_is_the_one_that_was_checked(self):
        """An AI would pick, and a player pay for, a term nobody can be given."""
        self.assertEqual(treaty(block(TRIGGERS, "te_io_rf_rights_fit")), treaty(block(EFFECTS, "te_io_rf_rights_give")))

    def test_it_binds_for_as_long_as_a_loan_can_run_on_time(self):
        months = (figure("te_io_rf_parts") + 1) * figure("te_io_rf_part_months") + figure("te_io_rf_repay_months")
        years = int(re.search(r"binding_period = \{ years = (\d+) \}", TRIGGERS).group(1))
        self.assertGreaterEqual(years * 12 + 12, months)

    def test_the_borrower_takes_no_lenders_place(self):
        """France, second by what it had paid in, left Belgium without rights in the first game (2027-01-02)."""
        self.assertIn("te_io_rf_top_lender = { B = te_io_rf_b }", block(TRIGGERS, "te_io_rf_rights_fit"))
        self.assertIn("te_io_rf_top_lender = { B = te_io_subj }", block(VALUES, "te_io_rf_view"))
        self.assertEqual((TRIGGERS + VALUES).count("this <= 3"), 2)

    def test_it_waits_for_the_vote_and_ends_with_the_debt(self):
        self.assertIn("te_io_rf_rights_give = yes", block(EFFECTS, "te_io_rf_adopt"))
        self.assertNotIn("te_io_rf_rights_give", block(EFFECTS, "te_io_rf_start"))
        free = block(EFFECTS, "te_io_rf_free")
        for n in (1, 2, 3):
            self.assertIn(f"te_io_rf_rights_end = {{ N = {n} }}", free)
            self.assertIn(f"set_variable = {{ name = te_io_rf_l{n} value = scope:te_io_rf_l }}", block(EFFECTS, "te_io_rf_rights_note"))

    def test_only_the_treaty_the_fund_made_is_withdrawn(self):
        end = flat(block(EFFECTS, "te_io_rf_rights_end"))
        self.assertIn("NOT = { any_scope_article = { NOT = { has_type = foreign_investment_rights } } }", end)


class LoanTest(unittest.TestCase):
    def test_what_is_lent_is_taken_from_the_cash_and_owed(self):
        part = block(EFFECTS, "te_io_rf_pay_part")
        for line in ("add_treasury = scope:te_io_rf_sum", "name = te_io_rf_d add = scope:te_io_rf_sum", "name = te_io_rf_k subtract = scope:te_io_rf_sum"):
            self.assertIn(line, part)

    def test_a_repayment_goes_from_the_debt_to_the_cash(self):
        repay = block(EFFECTS, "te_io_rf_repay")
        for line in ("N = te_io_wd V = scope:te_io_rf_sum", "name = te_io_rf_d subtract = scope:te_io_rf_sum", "name = te_io_rf_k add = scope:te_io_rf_sum"):
            self.assertIn(line, repay)

    def test_a_debt_paid_is_forgotten(self):
        free = block(EFFECTS, "te_io_rf_free")
        for name in LENT:
            self.assertIn(f"te_io_var_forget = {{ N = {name} }}", free)

    def test_a_loan_repaid_on_time_costs_what_it_says(self):
        """Six halves of a year and ten more at 3%: the last installment clears it, and it never reaches the cap."""
        months, interest, debt, lent, top = figure("te_io_rf_part_months"), figure("te_io_rf_interest"), 1.0, 1.0, 0.0
        for month in range(1, int(figure("te_io_rf_parts") * months) + 1):
            debt *= 1 + interest
            if month % months == 0:
                debt, lent = debt + 1, lent + 1
            top = max(top, debt / lent)
        left = figure("te_io_rf_repay_months")
        while left > 0:
            debt *= 1 + interest
            debt -= debt / left
            left -= 1
        self.assertAlmostEqual(debt, 0)
        self.assertLess(top, figure("te_io_rf_debt_most"))
        self.assertAlmostEqual(interest * 12, 0.03)
        self.assertIn("3% interest a year", LOC["te_io_rf_line_tt"])


class VoteTest(unittest.TestCase):
    def test_the_motion_is_moved_settled_judged_and_worded(self):
        self.assertEqual(re.findall(r"te_io_sa_move = \{ C = (\d+) \}", EFFECTS), ["18"])
        self.assertIn("var:te_io_ms ?= 18", VALUES)
        for effect in ("te_io_rf_adopt = yes", "te_io_rf_refuse = yes"):
            self.assertIn(effect, IO_EFFECTS)
        for kind, ms in (("te_io_mt", "te_io_ms"), ("te_io_ev_mt", "te_io_ev_ms"), ("te_io_aqm", "te_io_aqn")):
            self.assertRegex(CUSTOM, rf"var:{kind} \?= 11 var:{ms} \?= 18")

    def test_a_rescue_that_waited_is_put_to_the_vote_later(self):
        self.assertIn("te_io_rf_waits = yes", IO_EFFECTS)
        self.assertIn("te_io_rf_put_next = yes", IO_EFFECTS)


class HookTest(unittest.TestCase):
    def test_the_first_part_can_come_before_an_ai_declares_bankruptcy(self):
        on_action = block(code("common/on_actions/te_io_on_actions.txt"), "te_io_fund_on_country_default")
        days = int(re.search(r"te_io_events\.17 days = (\d+)", flat(on_action)).group(1))
        self.assertLess(days, 30)

    def test_a_fund_lives_on_dues_and_its_page_reads_no_scope(self):
        self.assertIn("te_io_rule_fill = { N = 15 D = 2 }", block(EFFECTS, "te_io_rf_rules"))
        for name in re.findall(r"^(te_io_rf_\w+_t) = \{", CUSTOM, re.M):
            self.assertNotIn("scope:", block(CUSTOM, name), name)

    def test_its_button_on_the_founding_page_stays_pressed(self):
        self.assertIn("has_variable = te_io_pk_11", block(VALUES, "te_io_pk_11_now"))
        self.assertIn("te_io_pk_11_now", GUI)

    def test_every_name_it_calls_exists(self):
        """An unknown value reads 0 and an unknown trigger is skipped, both without a word."""
        defined = set()
        for path in (ROOT / "common").rglob("te_*.txt"):
            defined |= set(re.findall(r"^(\w+) = ", path.read_text(encoding="utf-8-sig"), re.M))
        text = TRIGGERS + VALUES + EFFECTS + BUTTONS
        named = set(re.findall(r"(?<![:\w])(te_io_\w+) = (?:yes|no|\{ [A-Z]+ =)", text)) | set(re.findall(r"\tvalue = (te_io_\w+)", VALUES))
        named |= set(re.findall(r"\b(?:add|subtract|multiply|divide|max) = (te_io_\w+)(?![\w:])", text))
        self.assertEqual(sorted(named - defined), [])

    def test_its_self_checks_run_once(self):
        for name in ("te_selfcheck_io_fund", "te_selfcheck_io_fund_rights"):
            self.assertIn(f"NOT = {{ has_global_variable = {name} }}", EFFECTS)
            self.assertIn(f"set_global_variable = {{ name = {name} value = yes }}", EFFECTS)


if __name__ == "__main__":
    unittest.main()
