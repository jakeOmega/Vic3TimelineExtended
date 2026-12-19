"""The basins' grades (deep sea mining item 2, 2026-12-18): the script's
leans, roll and reads against seabed_model's, the spread kept small, and the
grade hidden from a country until it has surveyed the basin."""
import os
import random
import re
import sys
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REPO, "scripts", "analysis"))

import seabed_model as m  # noqa: E402
from test_seabed_script import AI_VALUES, EFFECTS, MODIFIERS, VALUES, block, literal, read, strip_comments  # noqa: E402


class GradeScriptTest(unittest.TestCase):
    def test_leans_match_the_model(self):
        text = read(VALUES)
        for b in m.BASINS:
            self.assertEqual(float(literal(text, f"te_seabed_trait_lean_{b}")), m.TRAIT_LEAN[b], b)

    def test_the_roll_is_minus_to_plus_trait_roll(self):
        body = strip_comments(block(read(EFFECTS), "te_seabed_roll_trait"))
        vals = sorted(int(v) for v in re.findall(r"name = te_seabed_trait_\$B\$ value = (-?\d+)", body))
        self.assertEqual(vals, list(range(-m.TRAIT_ROLL, m.TRAIT_ROLL + 1)))
        self.assertIn("add = te_seabed_trait_lean_$B$", body)

    def test_the_spread_stays_small(self):
        # Royalties and the holding fee value a level at a fixed output value,
        # so a basin may not stray far from it.
        worst = max(abs(m.TRAIT_LEAN[b]) + m.TRAIT_ROLL for b in m.BASINS)
        self.assertLessEqual(worst, 15)

    def test_rolled_once_and_revealed_for_every_basin(self):
        effects = strip_comments(read(EFFECTS))
        for b in m.BASINS:
            self.assertIn(f"te_seabed_roll_trait = {{ B = {b} }}", effects)
            self.assertIn(f"te_seabed_reveal_trait = {{ B = {b} }}", effects)
        monthly = strip_comments(block(read(EFFECTS), "te_seabed_global_monthly"))
        self.assertIn("NOT = { has_global_variable = te_seabed_traits_rolled }", monthly)

    def test_the_ai_reads_only_the_known_grade(self):
        ai = strip_comments(read(AI_VALUES))
        for b in m.BASINS:
            body = block(ai, f"te_seabed_ai_lease_request_value_{b}")
            self.assertIn(f"add = te_seabed_grade_known_{b}", body)
            self.assertNotIn("global_var:te_seabed_trait", body)
            known = block(strip_comments(read(VALUES)), f"te_seabed_grade_known_{b}")
            self.assertIn(f"has_variable = te_seabed_surveyed_{b}", known)

    def test_modifiers_are_unit_throughput_one_per_sign(self):
        mods = read(MODIFIERS)
        self.assertIn("building_throughput_add = 1", block(mods, "te_seabed_basin_grade_rich"))
        self.assertIn("building_throughput_add = -1", block(mods, "te_seabed_basin_grade_poor"))


class GradeModelTest(unittest.TestCase):
    def test_rolls_stay_in_band(self):
        rng = random.Random(7)
        for _ in range(500):
            t = m.roll_traits(rng)
            for b in m.BASINS:
                self.assertLessEqual(abs(t[b] - m.TRAIT_LEAN[b]), m.TRAIT_ROLL)

    def test_hidden_until_surveyed(self):
        traits = {b: 4 for b in m.BASINS}
        c = m.Country(cid=1, tech=False)
        m.reveal_traits(c, {"pacific"}, {})
        self.assertEqual(m.grade_known(c, traits, "pacific"), 0)   # coast but no technology
        c.tech = True
        m.reveal_traits(c, {"pacific"}, {})
        self.assertEqual(m.grade_known(c, traits, "pacific"), 4)
        self.assertEqual(m.grade_known(c, traits, "arctic"), 0)
        m.reveal_traits(c, set(), {"arctic": 1})                    # a first licence there
        self.assertEqual(m.grade_known(c, traits, "arctic"), 4)


if __name__ == "__main__":
    unittest.main()
