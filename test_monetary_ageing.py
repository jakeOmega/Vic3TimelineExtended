"""The neutral rate falls as a country ages (te_mon_ageing_term, design doc §8).

Runs the real script value and the real lines of te_monetary_update_stance, and checks the
simulator's port against them (docs/audits/banking_cycle_simulation.md §33).
"""
import random
import re
import unittest
from pathlib import Path

from scripts.analysis import banking_cycle_sim as sim
from test_banking_external_tools import Script, definitions

ROOT = Path(__file__).resolve().parent
EFFECTS = 'common/scripted_effects/te_monetary_effects.txt'


def term(share, effects_run=True):
    s = Script(te_demog_effects_run=effects_run, te_demog_ms_old_share=share)
    return s.number('te_mon_ageing_term')


class AgeingTerm(unittest.TestCase):
    def test_nothing_until_a_tenth_are_old(self):
        for share in (0, 0.04, 0.085, 0.1):  # no census, 1836, France in 1900, the edge
            self.assertEqual(term(share), 0, share)

    def test_a_slope_then_a_cap(self):
        self.assertAlmostEqual(term(0.15), 0.6)
        self.assertAlmostEqual(term(0.239), 1.668)
        self.assertAlmostEqual(term(0.298), 2)
        self.assertAlmostEqual(term(0.6), 2)

    def test_only_where_the_census_has_effects(self):
        self.assertEqual(term(0.3, effects_run=False), 0)

    def test_the_simulator_agrees(self):
        for share in (0, 0.1, 0.15, 0.239, 0.298, 0.6):
            self.assertAlmostEqual(sim.ageing_term(share), term(share), msg=share)


class NeutralRate(unittest.TestCase):
    def test_taken_off_after_the_clamp_and_before_the_gap(self):
        """Before the clamp, the floor of 1 would swallow it for every slow-growing old country."""
        body = definitions(EFFECTS)['te_monetary_update_stance']
        text = re.sub(r'\s+', '', repr(body))
        subtract = text.index('te_mon_ageing_term')
        self.assertEqual(text.count('te_mon_ageing_term'), 1)
        self.assertLess(text.index("('value','=','6')"), subtract)
        self.assertLess(subtract, text.index("'te_mon_stance_gap'"))

    def test_an_old_country_goes_under_one_and_a_young_one_does_not(self):
        for share, want in ((0.05, 1.0), (0.298, -1.0)):
            cfg = sim.Config(old_share=share, era_offset=80)
            state = sim.State(growth_term=-1.5)
            sim.monetary_update_stance(cfg, state, random.Random(0), 2.0)
            self.assertAlmostEqual(state.neutral_rate, want, msg=share)


if __name__ == '__main__':
    unittest.main()
