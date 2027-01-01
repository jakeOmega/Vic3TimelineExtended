"""The neutral rate's growth term (te_monetary_yearly_growth_snapshot) reads whole years only.

Each country's yearly pulse falls on its own day, so a baseline taken at game start made the
first reading cover part of a year. Runs the real effect.
"""
import unittest

from test_banking_external_tools import Script, definitions

EFFECTS = 'common/scripted_effects/te_monetary_effects.txt'


class GrowthTerm(unittest.TestCase):
    def setUp(self):
        self.script = Script()
        self.script.effects.update(definitions(EFFECTS))

    def pulse(self, gdp):
        self.script.inputs['te_mon_gdp_current'] = gdp
        self.script.effect('te_monetary_yearly_growth_snapshot')
        return self.script.vars['te_mon_growth_term']

    def test_the_first_pulse_only_takes_the_baseline(self):
        self.assertEqual(self.pulse(100), 0)
        self.assertEqual(self.script.vars['te_mon_gdp_last_year'], 100)

    def test_later_pulses_read_a_year(self):
        self.pulse(100)
        self.assertAlmostEqual(self.pulse(104), 0.5)
        self.assertAlmostEqual(self.pulse(104), -0.5)
        self.assertAlmostEqual(self.pulse(208), 1.5)

    def test_a_zero_baseline_leaves_the_term(self):
        self.pulse(0)
        self.assertEqual(self.pulse(100), 0)
        self.assertAlmostEqual(self.pulse(104), 0.5)

    def test_nothing_else_takes_a_baseline_off_the_yearly_pulse(self):
        self.assertNotIn('te_mon_gdp_last_year', repr(definitions(EFFECTS)['te_monetary_init_variables']))


if __name__ == '__main__':
    unittest.main()
