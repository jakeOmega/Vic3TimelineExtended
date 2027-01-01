"""Loans and aid between governments (docs/systems/mod_systems/loans_and_aid.md).

Holds the parts a mistake would hide: the switch and every way in, both sides of every payment, how a loan ends, the
revolution's hook, and the text's figures against the script's.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _read(rel):
    return re.sub(r"#.*", "", (ROOT / rel).read_text(encoding="utf-8-sig"))


def _block(text, name):
    m = re.search(rf"^{re.escape(name)}\s*=\s*\{{", text, re.M)
    if not m:
        raise AssertionError(f"{name} not found")
    depth = 0
    for i in range(m.end() - 1, len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[m.start():i + 1]
    raise AssertionError(f"{name} is unbalanced")


TRIGGERS = _read("common/scripted_triggers/te_ln_triggers.txt")
EFFECTS = _read("common/scripted_effects/te_ln_effects.txt")
VALUES = _read("common/script_values/te_ln_values.txt")
ARTICLES = _read("common/treaty_articles/129_te_loans_and_aid.txt")
BUTTONS = _read("common/scripted_buttons/te_ln_buttons.txt")
DECISION = _read("common/decisions/te_ln_decisions.txt")
EVENTS = _read("events/te_ln_events.txt")
LOC = {}
for _file in sorted((ROOT / "localization/english").glob("te_*_l_english.yml")):
    LOC.update(re.findall(r'^ (\S+?):\d* "(.*)"', _file.read_text(encoding="utf-8-sig"), re.M))


def _value(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)\s*$", VALUES, re.M)[1])


class SwitchTests(unittest.TestCase):
    def test_the_system_is_off(self):
        self.assertRegex(_block(TRIGGERS, "te_ln_on"), r"=\s*\{\s*always = no\s*\}")

    def test_every_way_in_reads_the_switch(self):
        for article in ("te_government_loan", "te_economic_aid"):
            block = _block(ARTICLES, article)
            for part in ("visible", "possible"):
                self.assertRegex(block, rf"\t{part} = \{{\s*te_ln_on = yes")
        self.assertIn("te_ln_on = yes", _block(DECISION, "te_decision_aid_program").split("possible = {")[0])
        for name in ("te_ln_stands", "te_ln_has_business"):
            self.assertIn("te_ln_on = yes", _block(TRIGGERS, name))
        self.assertIn("te_ln_has_business = yes", _read("common/on_actions/te_ln_on_actions.txt"))

    def test_switched_off_leaves_no_record(self):
        """Every variable the effects, articles, events and buttons set on a country goes, but for one effect's scratch."""
        text = EFFECTS + ARTICLES + EVENTS + BUTTONS + DECISION
        written = set(re.findall(r"set_variable = (?:\{ name = )?(te_ln_\w+)", text))
        scratch = {v for v in written if v.startswith("te_ln_new_")} | {"te_ln_pledged"}
        cleared = set(re.findall(r"VAR = (te_ln_\w+)", _block(EFFECTS, "te_ln_clear")))
        self.assertEqual(written - scratch, cleared)
        self.assertIn("te_ln_on = no", _block(TRIGGERS, "te_ln_left_behind"))

    def test_nothing_lists_it_while_it_is_off(self):
        """No concept for the encyclopedia, and no unlock for a technology to show."""
        self.assertNotIn("unlocked_by_technologies", ARTICLES)
        for path in (ROOT / "common/game_concepts").glob("*.txt"):
            self.assertNotIn("concept_te_ln", path.read_text(encoding="utf-8-sig"))


class MoneyTests(unittest.TestCase):
    """Every sum leaves one country and reaches another."""

    def test_both_sides_of_every_payment(self):
        # effect: (the sum that leaves, the sum that arrives)
        for effect, out, into in (
            ("te_ln_open", "scope:te_ln_debtor.var:te_ln_new_sum", "add_treasury = var:te_ln_new_sum"),
            ("te_ln_pay_off", "var:te_ln_left", "add_treasury = scope:te_ln_debtor.var:te_ln_left"),
            ("te_ln_debt_month", "te_ln_due_now", "add_treasury = scope:te_ln_debtor.te_ln_due_now"),
            ("te_ln_aid_pay", "scope:te_ln_taker.te_ln_aid_now", "add_investment_pool = te_ln_aid_now"),
        ):
            with self.subTest(effect=effect):
                block = _block(EFFECTS, effect)
                self.assertRegex(block, rf"add_treasury = \{{\s*value = {re.escape(out)}\s*multiply = -1\s*\}}")
                self.assertIn(into, block)

    def test_no_other_effect_moves_money(self):
        movers = {name for name in re.findall(r"^(te_ln_\w+) = \{", EFFECTS, re.M)
                  if re.search(r"add_treasury|add_investment_pool", _block(EFFECTS, name))}
        self.assertEqual(movers, {"te_ln_open", "te_ln_pay_off", "te_ln_debt_month", "te_ln_aid_pay"})
        for text in (ARTICLES, BUTTONS, EVENTS, DECISION):
            self.assertNotRegex(text, r"add_treasury|add_investment_pool")

    def test_the_payment_is_taken_before_the_balance_falls(self):
        month = _block(EFFECTS, "te_ln_debt_month")
        self.assertLess(month.index("add_treasury = scope:te_ln_debtor.te_ln_due_now"),
                        month.index("subtract = te_ln_principal_now"))

    def test_every_offer_can_become_a_treaty(self):
        """A program's cost is money alone, and the offer asks the engine exactly what signing asks."""
        self.assertRegex(_block(ARTICLES, "te_economic_aid"), r"\n\tcost = 0\n")
        offer = _block(EFFECTS, "te_ln_announce").replace("te_ln_candidate", "te_ln_taker")
        gates = [re.sub(r"\s+", " ", _block(re.sub(r"^\s+", "", text, flags=re.M), "can_create_treaty"))
                 for text in (offer, _block(EFFECTS, "te_ln_sign_aid"))]
        self.assertEqual(*gates)

    def test_aid_treaties_dont_stack_or_end_unpaid(self):
        """Ten treaties at the least sum would bring ten times the leverage, and a broken promise has a price."""
        aid = _block(ARTICLES, "te_economic_aid")
        self.assertIn("no_duplicate_treaty_article = { ARTICLE_TYPE = te_economic_aid }", aid)
        self.assertRegex(aid, r"on_break = \{\s*if = \{\s*limit = \{ scope:withdrawing_country = scope:article.source_country \}")
        self.assertRegex(_block(EFFECTS, "te_ln_aid_month"), r"binding_period > 0\s*remaining_binding_period <= 0")

    def test_a_lender_hears_of_a_debtor_that_is_gone(self):
        """Every other way a balance falls counts the loans again, or is a month's payment."""
        month = _block(EFFECTS, "te_ln_month")
        self.assertLess(month.index("te_ln_lost_since"), month.index("te_ln_count_lent"))
        for name in ("te_ln_record", "te_ln_close", "te_ln_longer", "te_ln_write_off"):
            self.assertIn("te_ln_count_lent = yes", _block(EFFECTS, name))

    def test_a_loan_repays_in_twenty_years(self):
        """The script's own arithmetic, stepped: 240 payments, and the total a level principal gives."""
        left, rate, months = 1_000_000.0, 5.0, _value("te_ln_months")
        part, paid, n = left / months, 0.0, 0
        while left >= 1:
            principal = min(part, left)
            paid += principal + left / 1200 * rate
            left -= principal
            n += 1
        self.assertEqual(n, 240)
        self.assertAlmostEqual(paid / 1_000_000, 1 + 0.05 / 12 * 241 / 2, places=6)


class LoanTests(unittest.TestCase):
    def test_the_article_works_once(self):
        """Renegotiable, it would lend the sum again."""
        flags = _block(ARTICLES, "te_government_loan").split("flags = {")[1].split("}")[0].split()
        self.assertIn("is_one_time", flags)
        self.assertNotIn("can_be_renegotiated", flags)

    def test_closing_drops_all_a_record_sets(self):
        close = _block(EFFECTS, "te_ln_close")
        for var in ("lender", "left", "sum", "age", "rate", "part", "wait", "extended"):
            self.assertRegex(close, rf"(remove_variable = |VAR = )te_ln_{var}\b")

    def test_a_lender_that_is_gone_is_never_paid(self):
        month = _block(EFFECTS, "te_ln_debt_month")
        self.assertLess(month.index("te_ln_lender_lives = no"), month.index("add_treasury"))
        for button in ("te_ln_pay_off_button", "te_ln_terms_button", "te_ln_repudiate_button"):
            self.assertIn("te_ln_lender_lives = yes", _block(BUTTONS, button))

    def test_no_loan_is_repudiated_while_it_is_young(self):
        """Borrow a tenth of GDP and refuse to repay it the same day (2027-01-01)."""
        self.assertEqual(_value("te_ln_young_months"), 24)  # "at least two years ago"
        self.assertIn("var:te_ln_age >= te_ln_young_months", _block(TRIGGERS, "te_ln_may_repudiate"))
        self.assertIn("te_ln_may_repudiate = yes", _block(BUTTONS, "te_ln_repudiate_button").split("possible = {")[1])
        self.assertIn("name = te_ln_age value = 0", _block(EFFECTS, "te_ln_record"))
        month = _block(EFFECTS, "te_ln_debt_month")
        self.assertLess(month.index("name = te_ln_age add = 1"), month.index("te_ln_lender_lives = no"))

    def test_a_debt_in_default_stops_growing(self):
        most = _value("te_ln_most_owed")
        self.assertIn(f"#v {most * 100:.0f}%#!", LOC["te_government_loan_effects_desc"])
        self.assertIn(f"#v {most * 100:.0f}%#!", LOC["te_ln.2.d"])
        self.assertRegex(_block(EFFECTS, "te_ln_debt_month"), r"in_default = yes \}\s*change_variable = \{ name = te_ln_left add = te_ln_interest_kept \}")
        self.assertIn("multiply = te_ln_most_owed", _block(VALUES, "te_ln_interest_kept"))

    def test_a_revolution_carries_the_debts(self):
        self.assertIn("te_ln_repair_after_civil_war = yes", _read("common/on_actions/te_civil_war_on_actions.txt"))
        self.assertIn("set_variable = { name = te_ln_lender value = scope:te_ln_winner }",
                      _block(EFFECTS, "te_ln_repair_after_civil_war"))


class TextTests(unittest.TestCase):
    def test_figures_match_the_script(self):
        self.assertIn(f"over #v {_value('te_ln_months') / 12:.0f}#! years", LOC["te_government_loan_effects_desc"])
        self.assertIn(f"{_value('te_ln_lent_share_max') * 100:.0f}%", LOC["te_ln_lender_room_tt"])
        self.assertIn(f"{_value('te_ln_aid_debt_ceiling') * 100:.0f}%", LOC["te_ln_donor_can_pay_tt"])
        self.assertIn(f"{_value('te_ln_program_share_max') * 100:.0f}%", LOC["te_decision_aid_program_tt"])
        self.assertEqual(_value("te_ln_months_more"), 60)  # "five more years"
        for option, percent in (("a", "2.5%"), ("b", "1.5%")):
            bp = re.search(r"te_ln_announce = \{ WHO = \w+ BP = (\d+)", EVENTS.split(f"name = te_ln.10.{option}")[1])[1]
            self.assertEqual(float(percent[:-1]) * 100, int(bp))
            self.assertIn(percent, LOC[f"te_ln.10.{option}_tt"])

    def test_every_text_key_exists(self):
        keys = set(re.findall(r'(?:text|name|desc|title|flavor) = "?((?:te_ln|TE_LN)[\w.]*)"?',
                              ARTICLES + BUTTONS + EVENTS + DECISION + TRIGGERS + EFFECTS))
        keys = {k for k in keys if k.endswith("_tt") or k.startswith("TE_LN") or k.startswith("te_ln_ai") or "te_ln." in k}
        self.assertGreater(len(keys), 30)
        for message in re.findall(r"^(te_ln_\w+) = \{", _read("common/messages/te_ln_messages.txt"), re.M):
            keys |= {f"notification_{message}_{part}" for part in ("name", "desc", "tooltip")}
        self.assertEqual(sorted(keys - LOC.keys()), [])


if __name__ == "__main__":
    unittest.main()
