"""Shared intelligence: international organizations with purpose 9 (docs/systems/mod_systems/shared_intelligence.md)."""

import re
import unittest

from test_te_io_league import CUSTOM, GUI, IO_EFFECTS, IO_TRIGGERS, LOC, MODIFIERS, SGUIS, block, code, flat

TRIGGERS = code("common/scripted_triggers/te_io_intel_triggers.txt")
VALUES = code("common/script_values/te_io_intel_values.txt")
EFFECTS = code("common/scripted_effects/te_io_intel_effects.txt")
IO_VALUES = code("common/script_values/te_io_values.txt")
COVERT = code("common/scripted_effects/covert_warfare_effects.txt")
AMOUNTS = code("common/script_values/te_treaty_amount_values.txt")
AMOUNT_MODIFIERS = code("common/static_modifiers/te_treaty_amount_modifiers.txt")
SHIELD = code("common/scripted_effects/treaty_article_effects.txt")


def number(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)", VALUES, re.M).group(1))


def figures(text, name):
    return {k: float(v) for k, v in re.findall(r"(country_\w+) = (-?[\d.]+)", block(text, name))}


class SeatTest(unittest.TestCase):
    def test_it_gives_what_the_pact_gave(self):
        given = figures(MODIFIERS, "te_io_mod_int")
        self.assertEqual(given, figures(AMOUNT_MODIFIERS, "te_ta_intelligence_sharing"))
        capacity = given["country_intelligence_capacity_add"]
        self.assertIn(f"multiply = {capacity:g}", block(VALUES, "te_io_si_capacity"))
        self.assertIn(f"multiply = {capacity:g}", block(VALUES, "te_io_show_9_12"))
        self.assertIn(f"multiply = {capacity:g}", block(VALUES, "te_io_si_ours_12"))

    def test_no_member_counts_its_own_gain(self):
        """Or two members would raise each other every month."""
        self.assertIn("subtract = var:te_io_si_ic", block(AMOUNTS, "te_ta_intelligence_own"))
        self.assertIn("name = te_io_si_ic value = te_io_si_capacity", block(EFFECTS, "te_io_si_put"))
        self.assertIn("te_io_var_forget = { N = te_io_si_ic }", block(EFFECTS, "te_io_si_put"))

    def test_the_gain_by_hand(self):
        def gain(others, own=1.0, strength=1.0):
            known = sum(share * level for share, level in others)
            return round(known / (known + 1) * strength * own * 20) / 20
        self.assertEqual(gain([(1, 1)]), 0.5)
        self.assertEqual(gain([(1, 0.5)]), 0.35)
        self.assertEqual(gain([(1, 1)], own=0.5), 0.25)
        self.assertGreater(gain([(1, 1), (0.5, 1), (0.3, 1)]), gain([(1, 1), (0.5, 1)]))
        body = flat(block(VALUES, "te_io_si_gain"))
        self.assertIn("value = te_io_si_others divide = { value = te_io_si_others add = 1 }", body)
        self.assertIn("multiply = te_io_si_level multiply = 20 round = yes divide = 20", body)

    def test_the_refresh_sets_it(self):
        refresh = block(IO_EFFECTS, "te_io_refresh")
        self.assertIn("name = te_io_v_int value = 0", refresh)
        for call in ("te_io_si_seat", "te_io_si_put"):
            self.assertIn(f"{call} = yes", refresh)

    def test_a_seat_asks_for_the_ministry_and_the_rule(self):
        self.assertIn("te_io_is_intel = yes } } te_io_si_service = yes", flat(block(IO_TRIGGERS, "te_io_may_sit")))
        self.assertIn("te_io_si_lapse = yes", block(IO_EFFECTS, "te_io_prune"))
        self.assertIn("te_io_is_intel = yes te_covert_warfare_on = no", flat(block(IO_EFFECTS, "te_io_month")))
        self.assertIn("te_io_btn_intel = yes", block(SGUIS, "te_io_found_sgui"))

    def test_it_stands_alone(self):
        pick = block(EFFECTS, "te_io_si_pick")
        for k in (1, 2, 3, 4, 6, 7, 8):
            self.assertIn(f"te_io_var_forget = {{ N = te_io_pk_{k} }}", pick)
        for name, short in (("league", "lg"), ("relief", "rc"), ("joint", "jp")):
            self.assertIn("te_io_var_forget = { N = te_io_pk_9 }",
                          block(code(f"common/scripted_effects/te_io_{name}_effects.txt"), f"te_io_{short}_pick"))
        self.assertIn("te_io_var_forget = { N = te_io_pk_9 }", block(SGUIS, "te_io_pick_sgui"))

    def test_the_price_is_the_texts(self):
        price = flat(block(IO_VALUES, "te_io_price"))
        self.assertIn("te_io_is_intel = yes } } add = 60 }", price)
        self.assertIn("60#! [concept_influence]", LOC["te_io_seat_9"])
        self.assertIn("60#! for shared intelligence", LOC["te_io_join_tt"])

    def test_its_names_keep_off_a_companions(self):
        base = flat(block(IO_VALUES, "te_io_name_base"))
        self.assertIn("multiply = 100 if = { limit = { OR = { te_io_is_intel = yes te_io_is_agency = yes } } add = 200 }", base)
        for n in (*range(1101, 1106), 1109, 1110):
            self.assertIn(f"te_io_nm_{n}", LOC)

    def test_no_new_pact_while_it_stands_in(self):
        article = block(code("common/treaty_articles/extra_treaty_articles.txt"), "intelligence_sharing_pact")
        self.assertRegex(article, r"possible = \{\s*te_io_si_no_pact = yes")
        self.assertIn("NAND = { te_io_on = yes te_covert_warfare_on = yes }", flat(block(TRIGGERS, "te_io_si_no_pact")))


class CovertTest(unittest.TestCase):
    def test_both_sides_networks_are_lent_before_the_chance_is_read(self):
        body = flat(block(COVERT, "covert_op_refresh_detection"))
        chance = body.index("name = iw_detect_staging value")
        for w, t, v in (("iw_operator", "iw_det_tgt", "iw_net_strength_staging"), ("iw_det_tgt", "iw_operator", "iw_tgt_net_strength_staging")):
            call = body.index(f"te_io_si_lend = {{ W = scope:{w} T = scope:{t} V = {v} }}")
            self.assertLess(body.index(f"name = {v} value = 0"), call)
            self.assertLess(call, chance)
        self.assertLess(body.index("name = te_io_si_wt value = 0"), chance)
        self.assertIn("remove_variable = te_io_si_wt", body)
        self.assertIn("remove_variable = iw_det_watch_staging", body)

    def test_two_members_of_one_pool_lend_nothing_against_each_other(self):
        lend = flat(block(EFFECTS, "te_io_si_lend"))
        self.assertIn("NOT = { te_io_si_fellow = { C = $T$ } }", lend)
        self.assertIn("NOT = { te_io_si_fellow = { C = $W$ } }", lend)

    def test_a_catch_reaches_the_pool(self):
        self.assertIn("te_io_si_burned = { T = $TARGET$ }", block(COVERT, "covert_op_burn"))
        burned = block(EFFECTS, "te_io_si_burned")
        self.assertLess(burned.index("te_io_si_watch = yes"), burned.index("te_io_part = yes"))
        self.assertEqual(code("events/covert_warfare_events.txt").count("te_io_si_burned_tt"), 2)

    def test_every_pool_of_the_target_watches(self):
        """Two pools, or two catches, each keep a watch of their own, which a revolution's winner takes over."""
        burned = flat(block(EFFECTS, "te_io_si_burned"))
        self.assertIn("every_in_list = { variable = te_io_in limit = { te_io_is_intel = yes } save_scope_as = te_io_o te_io_si_watch = yes", burned)
        self.assertIn("name = te_io_si_al target = scope:te_io_si_w", block(TRIGGERS, "te_io_si_watched"))
        self.assertIn("te_io_si_repair_after_civil_war = yes", code("common/on_actions/te_civil_war_on_actions.txt"))

    def test_the_shield_weighs_members_like_partners(self):
        body = block(SHIELD, "update_intel_sharing_defense")
        self.assertEqual(body.count("intel_shield_candidate = yes"), 2)
        self.assertLess(body.index("te_io_si_shield = yes"), body.index("name = intel_shield_mult value"))
        self.assertIn("intel_shield_candidate = yes", block(EFFECTS, "te_io_si_shield"))

    def test_a_found_network_is_deep_enough_to_lose_that_much(self):
        self.assertGreaterEqual(number("te_io_si_deep"), number("te_io_si_find_loss"))


class WordsTest(unittest.TestCase):
    def test_the_texts_give_the_figures(self):
        line = LOC["te_io_si_line_tt"]
        self.assertIn(f"+{number('te_io_si_alert'):g}#!", line)
        self.assertIn(f"+{number('te_io_si_alert'):g}#!", LOC["te_io_acts_9"])
        self.assertIn(f"{number('te_io_si_deep'):g}#! or more", line)
        self.assertIn(f"loses #positive_value {number('te_io_si_find_loss'):g}#!", line)
        self.assertEqual(number("te_io_si_lent"), 0.5)
        self.assertEqual(number("te_io_si_guarded"), 0.5)
        self.assertIn("target = scope:te_io_si_a days = 730 }", block(EFFECTS, "te_io_si_watch"))
        self.assertEqual(number("te_io_si_leak_days"), 730)

    def test_an_unfound_network_is_never_told(self):
        """te_io_si_b and the rest are gone by the time a page is drawn."""
        hunt = block(EFFECTS, "te_io_si_hunt")
        for name in ("b", "bn", "bt", "bc"):
            self.assertIn(f"te_io_var_forget = {{ N = te_io_si_{name} }}", hunt)
            self.assertNotIn(f"'te_io_si_{name}'", GUI + CUSTOM)

    def test_the_page_has_both_settings(self):
        for name in ("half", "all"):
            self.assertIn(f'text = "te_io_si_btn_{name}"', GUI)
        for name in ("te_io_si_leak_t", "te_io_si_ours_t"):
            for key in re.findall(r"localization_key = (\w+)", block(CUSTOM, name)):
                self.assertIn(key, LOC)


if __name__ == "__main__":
    unittest.main()
