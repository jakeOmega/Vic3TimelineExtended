"""War Aid (docs/systems/mod_systems/war_aid.md).

Holds what a mistake would hide: the mark gives back the influence money_transfer costs, the sums keep to its bounds, one
effect alone signs payments, the end of a war leaves nothing behind, and a 2026 Ukraine is helped as designed.
"""
import re
import unittest

from test_proxy_war import _block, _read

EFFECTS = _read("common/scripted_effects/te_wa_effects.txt")
VALUES = _read("common/script_values/te_wa_values.txt")
ARTICLES = _read("common/treaty_articles/136_war_aid.txt")
TRANSFER = _read("common/treaty_articles/05_transfer_money.txt")
EVENTS = _read("events/te_wa_events.txt")


def num(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)$", VALUES, re.M).group(1))


def need(left, gap, military, other, hope=1.0):
    """te_wa_need_now, a week."""
    weeks = left / gap
    share = (num("te_wa_weeks_from") - weeks) / (num("te_wa_weeks_from") - num("te_wa_weeks_full"))
    return min(gap * max(0, min(1, share)), max(0, military * num("te_wa_cap_share") - other)) * hope


class Payments(unittest.TestCase):
    def test_the_mark_gives_back_the_influence(self):
        cost = re.search(r"\bcost = (\d+)", TRANSFER).group(1)
        self.assertIn(f"country_influence_add = {cost}", _block(ARTICLES, "te_war_aid_payment"))

    def test_least_is_money_transfers(self):
        self.assertRegex(TRANSFER, rf"quantity_min_value = \{{\s*value = {num('te_wa_least'):.0f}\b")

    def test_an_ai_giver_stays_under_money_transfers_most(self):
        self.assertLess(num("te_wa_income_share"), 1 / 4)

    def test_one_effect_makes_payments(self):
        self.assertEqual(EFFECTS.count("article = money_transfer"), 1)
        self.assertIn("article = money_transfer", _block(EFFECTS, "te_wa_sign"))

    def test_an_ai_payer_keeps_the_treaty(self):
        """money_transfer scores minus a 25th of the sum to its source, at most about three times over."""
        mark = _block(ARTICLES, "te_war_aid_payment")
        divide = float(re.search(r"value = fixed_income\s+divide = (\d+)", mark).group(1))
        self.assertGreater(1 / divide, num("te_wa_income_share") / 25 * 3)

    def test_a_payment_of_the_right_size_stays(self):
        self.assertGreater(num("te_wa_grow"), 1)
        self.assertLess(num("te_wa_shrink"), 1)
        self.assertGreater(num("te_wa_shrink"), 0)


class Ends(unittest.TestCase):
    def test_settling_clears_the_defender(self):
        settle = _block(EFFECTS, "te_wa_settle")
        on_giver = {"te_wa_room", "te_wa_sends", "te_wa_order", "te_wa_sending", "te_wa_log_ties"}
        names = set(re.findall(r"set_variable = (?:\{ )?(?:name = )?(te_wa_\w+)", EFFECTS + EVENTS))
        names |= set(re.findall(r"set_variable = \{\s*name = (te_wa_\w+)", EFFECTS))
        for name in sorted(names - on_giver):
            self.assertIn(f"remove_variable = {name}", settle)
        for name in set(re.findall(r"add_to_variable_list = \{ name = (te_wa_\w+)", EFFECTS)):
            self.assertIn(f"clear_variable_list = {name}", settle)

    def test_a_player_pays_only_a_pledge(self):
        room = _block(VALUES, "te_wa_room_now")
        self.assertRegex(room, r"limit = \{ is_player = yes \}\s*add = te_wa_pledge_now")


class Ties(unittest.TestCase):
    def test_weak_ties_give_nothing(self):
        none, full = num("te_wa_ties_none"), num("te_wa_ties_full")
        self.assertGreaterEqual(none, 10, "one shared organization alone is not a reason to pay")
        self.assertGreater(full, none)
        self.assertIn("subtract = te_wa_ties_none", _block(VALUES, "te_wa_points"))

    def test_paying_does_not_feed_itself(self):
        mark = re.sub(r"#.*", "", _block(ARTICLES, "te_war_aid_payment"))
        self.assertNotIn("relations_progress_per_day", mark)

    def test_a_neighbor_gives_only_if_it_fears_the_attacker(self):
        self.assertNotIn("is_adjacent_to_country", _block(VALUES, "te_wa_ties"))
        self.assertLess(num("te_wa_border_cold"), 0)

    def test_two_governments_of_one_country_get_none(self):
        receive = _block(_read("common/scripted_triggers/te_wa_triggers.txt"), "te_wa_can_receive")
        self.assertRegex(receive, r"capital \?= \{ is_target_of_wargoal = scope:te_mw_self \}")


class Ukraine2026(unittest.TestCase):
    """Modern Day's December 2026: £ thousand a week, with the army rule's low and high guess."""

    def test_it_is_helped_before_it_breaks(self):
        for gap, military in ((1036, 1820), (1590, 2250)):
            with self.subTest(gap=gap):
                got = need(30500, gap, military, 547)
                self.assertGreater(got, 600)
                self.assertLess(got, gap)
                self.assertLessEqual(got + 547, military * 0.667 + 1)

    def test_two_years_of_credit_need_nothing(self):
        self.assertEqual(need(104_000, 1000, 3000, 0), 0)
        self.assertEqual(need(26_000, 1000, 3000, 0), 1000)


if __name__ == "__main__":
    unittest.main()
