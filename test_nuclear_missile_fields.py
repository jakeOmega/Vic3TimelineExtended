"""Missile Fields: a country's first fields (2026-12-19 missile fields spec § 2,
owner ruling 2026-12-19). The AI's rule places an AI's first fields, ready; a
player gets free levels to place where it chooses, which Build Level spends
first, ready at once and at no cost."""

import unittest

from test_nuclear_deterrence import ROOT, block, read, squash, strip_comments

MF_EFFECTS = ROOT / "common/scripted_effects/nuclear_missile_field_effects.txt"
WEAPON_EFFECTS = ROOT / "common/scripted_effects/nuclear_weapon_effects.txt"
DETERRENCE_EFFECTS = ROOT / "common/scripted_effects/nuclear_deterrence_effects.txt"
SGUIS = ROOT / "common/scripted_guis/nuclear_missile_field_sguis.txt"
EVENTS = ROOT / "events/nuclear_weapon_events.txt"


class FirstFieldsTest(unittest.TestCase):
    def setUp(self):
        self.mf = strip_comments(read(MF_EFFECTS))

    def test_the_ai_places_a_player_gets_free_levels(self):
        body = squash(block(self.mf, "nd_mf_first_fields"))
        self.assertEqual(body, "if = { limit = { is_ai = yes } nd_mf_place = { COUNT = nd_mf_seed_levels READY = yes } } "
                               "else = { set_variable = { name = nd_mf_free_levels value = nd_mf_seed_levels } }")

    def test_both_ways_in_give_first_fields(self):
        weekly = squash(block(self.mf, "nd_mf_weekly"))
        self.assertIn("every_country = { limit = { nd_has_icbm_leg = yes } nd_mf_first_fields = yes }", weekly)
        notices = squash(block(strip_comments(read(WEAPON_EFFECTS)), "nd_leg_notices_icbms"))
        self.assertIn("limit = { has_global_variable = nd_mf_seeded } nd_mf_first_fields = yes", notices)
        # Nothing places a player's first fields by the AI's rule any more.
        self.assertNotIn("COUNT = nd_mf_seed_levels", weekly)
        self.assertNotIn("COUNT = nd_mf_seed_levels", notices)

    def test_an_ai_takes_over_unplaced_free_levels(self):
        weekly = squash(block(self.mf, "nd_mf_weekly"))
        self.assertIn("limit = { is_ai = yes has_variable = nd_mf_free_levels } "
                      "nd_mf_place = { COUNT = var:nd_mf_free_levels READY = yes } "
                      "remove_variable = nd_mf_free_levels", weekly)

    def test_build_spends_a_free_level_first(self):
        effect = squash(block(block(strip_comments(read(SGUIS)), "nd_mf_build_sgui"), "effect"))
        self.assertTrue(effect.startswith("if = { limit = { owner = { nd_mf_free_levels_left > 0 } } "
                                          "custom_tooltip = nd_mf_build_free_tt hidden_effect = { "
                                          "nd_mf_add_level = { READY = yes } owner = { change_variable = "
                                          "{ name = nd_mf_free_levels subtract = 1 }"), effect)
        self.assertIn("else = { custom_tooltip = nd_mf_build_tt hidden_effect = { nd_mf_add_level = { READY = no } } }",
                      effect)

    def test_losing_the_leg_clears_them(self):
        body = squash(block(strip_comments(read(DETERRENCE_EFFECTS)), "nd_delivery_remove_legs"))
        self.assertIn("limit = { has_variable = nd_mf_free_levels } remove_variable = nd_mf_free_levels", body)

    def test_the_notice_says_where_to_place_them(self):
        event = squash(block(strip_comments(read(EVENTS)), "nuclear_weapon_events.35"))
        self.assertIn("trigger = { THIS = scope:nd_leg_fielder nd_mf_free_levels_left > 0 } "
                      "desc = nuclear_weapon_events.35.d_own_place", event)
        self.assertLess(event.index("d_own_place"), event.index("nuclear_weapon_events.35.d_own }"))
        self.assertIn("limit = { nd_mf_free_levels_left > 0 } custom_tooltip = nuclear_weapon_events.35.a_place_tt",
                      event)


if __name__ == "__main__":
    unittest.main()
