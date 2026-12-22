# -*- coding: utf-8 -*-
"""Visa Waiver and UN Mission Support (#546).

What these hold is what could go wrong without a sign: the tourism bonus must
come from all of a country's waivers together and stay capped, a waiver must
end under Closed Borders or in war, money must never count as a contributor,
an agreement must be tied to one mission, and standing must come from a year's
payment and the mission's success, never from signing.
docs/systems/mod_systems/treaties.md § "Visa Waiver and UN Mission Support".
"""

import unittest

from test_treaty_amounts import EVENT, MODIFIERS, VALUES, block, read, strip_comments, value_of

VISA = strip_comments(read("common/treaty_articles/125_visa_waiver.txt"))
SUPPORT = strip_comments(read("common/treaty_articles/126_un_mission_support.txt"))
MISSION_VALUES = strip_comments(read("common/script_values/un_mission_values.txt"))
MISSION_EFFECTS = strip_comments(read("common/scripted_effects/un_mission_effects.txt"))
TOURISM = strip_comments(read("common/script_values/tourism.txt"))


class VisaWaiverTests(unittest.TestCase):
    def test_partners_are_summed_before_the_curve(self):
        self.assertIn("add = gdp", block(VALUES, "te_visa_partner_share = {"))
        bonus = block(VALUES, "te_visa_tourism_bonus = {")
        self.assertIn("multiply = te_visa_tourism_cap", bonus)
        self.assertNotIn("every_", bonus)
        cap, half = (float(value_of(n, VALUES)) for n in ("te_visa_tourism_cap", "te_visa_partner_half"))
        # The texts: +10% at a tenth of the world's GDP, never +20%.
        self.assertAlmostEqual(cap * 0.1 / (0.1 + half), 0.10)
        self.assertAlmostEqual(cap, 0.20)

    def test_one_refresh_site(self):
        self.assertIn("name = te_visa_tourism value = te_visa_tourism_bonus", EVENT)
        self.assertIn("remove_variable = te_visa_tourism", EVENT)
        self.assertIn("add = tourism_throughput_from_visa_waivers",
                      block(TOURISM, "total_tourism_throughput_bonus_percent = {"))

    def test_closed_borders_and_war_end_it(self):
        self.assertEqual(VISA.count("requirement_to_maintain = {"), 2)
        self.assertIn("law_closed_borders", block(VISA, "requirement_to_maintain = {"))
        self.assertIn("NOT = { has_war_with = scope:second_country }", VISA)


class MissionSupportTests(unittest.TestCase):
    def test_the_host_is_the_source_and_the_donor_pays(self):
        # A state input lists the source's states.
        self.assertIn("owner = root", block(SUPPORT, "state_valid_trigger = {"))
        self.assertIn("maintenance_paid_by = target_country", SUPPORT)
        self.assertIn("target_country ?= root", block(VALUES, "te_ta_un_support_paid_sum = {"))
        self.assertIn("country_expenses_add = 1", block(MODIFIERS, "te_ta_un_support_paid = {"))
        self.assertLess(EVENT.index("remove_modifier = te_ta_un_support_paid"),
                        EVENT.index("name = te_ta_un_support_paid multiplier"))

    def test_the_donor_gains_a_little_influence_over_the_host(self):
        self.assertIn("country_treaty_leverage_generation_add = 100", block(SUPPORT, "source_modifier = {"))
        self.assertNotIn("target_modifier", SUPPORT)
        self.assertIn("max_target_involvement = 500", SUPPORT)
        self.assertIn("target_involvement_applies_to = source_country", SUPPORT)

    def test_money_strengthens_but_is_no_contributor(self):
        self.assertIn("add = un_mission_funding_bonus", block(MISSION_VALUES, "un_mission_strength_value = {"))
        for name in ("un_mission_strength_heads", "un_mission_contributor_count"):
            self.assertNotIn("funding", block(MISSION_VALUES, f"{name} = {{"))
        self.assertIn("multiply = un_mission_funding_cap", block(MISSION_VALUES, "un_mission_funding_bonus = {"))

    def test_bound_to_one_mission(self):
        self.assertIn("target = scope:article.input_state.var:un_msn_here", SUPPORT)
        self.assertIn("un_mission_support_begin = yes", SUPPORT)

    def test_standing_comes_from_success_after_a_year(self):
        reward = block(MISSION_EFFECTS, "un_mission_support_reward = {")
        for line in ("LIST = un_ms_new", "un_mission_served_by = { WHO = PREV }",
                     "input_quantity >= scope:un_ms_award_floor", "REASON = 47"):
            with self.subTest(line=line):
                self.assertIn(line, reward)
        self.assertNotIn("un_standing_gain", SUPPORT)
        self.assertNotIn("un_standing_gain", block(MISSION_EFFECTS, "un_mission_support_begin = {"))
        self.assertIn("un_mission_support_reward = yes", block(MISSION_EFFECTS, "un_mission_outcome_succeeded = {"))


if __name__ == "__main__":
    unittest.main()
