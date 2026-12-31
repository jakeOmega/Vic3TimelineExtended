"""Who backs Communal Child-Rearing (owner, 2026-12-31).

Ruling communists kept the family and paid for births, so a Vanguardist or
Communist leader no longer pushes the law; utopians, anarchists, feminists and
the communist movement do.
"""
import unittest

import ideology_modifications

GROUP = "lawgroup_family_reproductive_policy"
STANCES = {
    "ideology_vanguardist": "neutral",
    "ideology_communist_leader": "neutral",
    "ideology_communist_movement": "approve",
    "ideology_revolutionary_socialist_movement": "approve",
    "ideology_anarchist": "approve",
    "ideology_anarchist_movement": "approve",
    "ideology_utopian": "strongly_approve",
    "ideology_feminist": "approve",
    "ideology_feminist_ig": "approve",
    "ideology_feminist_movement": "approve",
}


class CommunalChildRearingStances(unittest.TestCase):
    def test_stances(self):
        for ideology, stance in STANCES.items():
            with self.subTest(ideology=ideology):
                laws = dict(ideology_modifications.modifications[ideology][GROUP])
                self.assertEqual(laws["law_communal_child_rearing"], stance)

    def test_vanguardist_leaders_back_births(self):
        laws = dict(ideology_modifications.modifications["ideology_vanguardist"][GROUP])
        self.assertEqual(laws["law_pro_natalist_subsidies"], "approve")


if __name__ == "__main__":
    unittest.main()
