"""Systems merged behind an `always = no` switch stay out of the encyclopedia until the switch goes on.

The encyclopedia lists every game concept that doesn't say `shown_in_encyclopedia = no`, whatever a system's switch
says, so a player would read about rebellions or price controls the game doesn't have. The test holds both ways: a
switch turned on asks for the lines to come out again.
"""
import re
import unittest

from test_proxy_war import _block, _read

# switch: the file that defines it, and its concepts' names after "concept_te_"
SYSTEMS = {
    "te_ops_on": ("te_one_party_triggers.txt", r"hold_on_power|party_rival|backing_\w+|ops_\w+"),
    "te_reb_on": ("te_rebellion_triggers.txt", r"rebellion\w*|reb_\w+|unwilling_people"),
    "te_proxy_war_on": ("te_proxy_war_triggers.txt", r"resistance"),
    "te_prc_on": ("te_price_controls_triggers.txt", r"price_controls|pent_up_prices|prc_\w+"),
    "te_spr_on": ("te_superpower_triggers.txt", r"spr_\w+|non_alignment"),
    "te_cease_fire_on": ("te_cease_fire_triggers.txt", r"cease_fire\w*|cfl_\w+"),
    "te_coup_on": ("te_coups_triggers.txt", r"army_coup|new_government"),
    "te_ct_on": ("te_ct_triggers.txt", r"ct_\w+"),
    "te_fai_on": ("te_fai_triggers.txt", r"fai_\w+"),
    "te_leg_on": ("te_legislature_triggers.txt", r"legislature"),
    "te_occ_on": ("te_occupation_triggers.txt", r"occupation\w*|occ_\w+"),
}
# Behind game rules, off by default. A concept can't read a rule, so these systems have none.
RULE_GATED = r"concept_te_(?:nz|io)_\w+"
FILES = ("common/game_concepts/extra_concepts.txt", "common/game_concepts/te_price_controls_concepts.txt",
         "common/game_concepts/te_fai_concepts.txt")


def _concepts():
    out = {}
    for rel in FILES:
        text = _read(rel)
        for name in re.findall(r"^(concept_\w+)\s*=", text, re.M):
            out[name] = _block(text, name)
    return out


class HiddenWhileOffTests(unittest.TestCase):
    def test_the_encyclopedia_follows_each_switch(self):
        concepts = _concepts()
        for switch, (rel, names) in SYSTEMS.items():
            off = "always = no" in _block(_read(f"common/scripted_triggers/{rel}"), switch)
            mine = {n: b for n, b in concepts.items() if re.fullmatch(f"concept_te_(?:{names})", n)}
            if switch not in ("te_cease_fire_on", "te_occ_on"):  # they have none so far
                self.assertTrue(mine, f"{switch}: no concept found, so the names above are out of date")
            for name, body in mine.items():
                with self.subTest(switch=switch, concept=name):
                    self.assertEqual("shown_in_encyclopedia = no" in body, off)

    def test_rule_gated_systems_add_no_concept(self):
        self.assertEqual([n for n in _concepts() if re.fullmatch(RULE_GATED, n)], [])

    def test_no_loading_tip_names_a_system_that_is_off(self):
        for name, body in _concepts().items():
            if "shown_in_encyclopedia = no" in body:
                self.assertNotIn("is_loading_tip = yes", body, name)


if __name__ == "__main__":
    unittest.main()
