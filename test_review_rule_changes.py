"""Four rule changes of 2027-01-01 (owner): cardinals told once a month, satellites for members of a space agency, one honor
for each standard, no warheads after taking the arsenal apart in a civil war until it is over."""
import unittest

from test_te_io_league import IO_EFFECTS, block, code, flat

EFFECTS = "common/scripted_effects/"
TRIGGERS = "common/scripted_triggers/"


class RuleChangeTest(unittest.TestCase):
    def test_cardinals_are_told_once_a_month(self):
        for name, var in (("question", "te_io_qu_wt"), ("pope", "te_io_po_wt")):
            effects, triggers = code(f"{EFFECTS}te_io_{name}_effects.txt"), code(f"{TRIGGERS}te_io_{name}_triggers.txt")
            self.assertIn(f"NOT = {{ has_variable = {var} }}", triggers)
            self.assertEqual(effects.count(f"set_variable = {{ name = {var} value = 1 }}"), 1)
            # The month's turn and the end of it all.
            self.assertGreaterEqual(effects.count(f"te_io_var_forget = {{ N = {var} }}"), 2)

    def test_the_popes_word_sways_the_others_once_a_council(self):
        effects = code(EFFECTS + "te_io_question_effects.txt")
        self.assertIn("NOT = { has_variable = te_io_qu_sw }", block(effects, "te_io_qu_back"))
        self.assertIn("te_io_var_forget = { N = te_io_qu_sw }", effects)

    def test_an_agencys_members_keep_their_satellites(self):
        trigger = flat(block(code(TRIGGERS + "te_orbital_debris_triggers.txt"), "te_sat_has_program"))
        self.assertIn("te_io_sa_shares = yes", trigger)
        self.assertIn("te_io_is_agency = yes save_temporary_scope_as = te_io_o te_io_sa_hosted = yes", flat(block(code(TRIGGERS + "te_io_agency_triggers.txt"), "te_io_sa_shares")))
        month = block(code(EFFECTS + "te_satellite_effects.txt"), "te_sat_monthly")
        self.assertIn("te_sat_has_program = yes", month)
        self.assertNotIn("sr_has_space_program", month)

    def test_a_standard_honors_its_owner_once(self):
        put = flat(block(IO_EFFECTS, "te_io_standard_put"))
        self.assertIn("NOT = { has_variable = te_io_hb_$S$ }", put)
        self.assertEqual(IO_EFFECTS.count("add_modifier = { name = te_io_standard_bearer"), 1)
        for s in range(1, 6):
            self.assertIn(f"te_io_var_forget = {{ N = te_io_hb_{s} }}", IO_EFFECTS)

    def test_no_warheads_until_the_civil_war_is_over(self):
        stopped = flat(block(code(TRIGGERS + "nuclear_plutonium_triggers.txt"), "nd_pu_stopped"))
        self.assertIn("has_variable = nd_cw_gave_up nd_in_civil_war = yes", stopped)
        self.assertIn("name = nd_cw_gave_up value = 1", block(code(EFFECTS + "nuclear_custody_effects.txt"), "nd_cw_dismantle_as"))
        self.assertIn("remove_variable = nd_cw_gave_up", code(EFFECTS + "nuclear_deterrence_effects.txt"))


if __name__ == "__main__":
    unittest.main()
