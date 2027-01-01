"""A bloc member's way to its leader's blessing for a Voluntary Union.

The peace gate asks a unifier that doesn't lead its bloc for its leader's approval. The union's
own request (irredentism.8) is raised by the target and goes to the target's leader, so a member
whose kin is outside its bloc was never able to get one, though the tooltip named it. A blessing
for a war of reunification (irredentism.7, the Seek Blessing for Reunification action) now covers
the union too.

System doc: docs/systems/mod_systems/irredentism.md.
"""
import unittest

from test_irredentism_overlord_say import EVENTS, TRIGGERS, block, read, squeeze


class AWarBlessingCoversAUnion(unittest.TestCase):
    def test_the_unifiers_side_of_the_peace_gate_reads_it(self):
        gate = squeeze(block(TRIGGERS, "irredentist_bloc_check_peace"))
        unifier, target = gate.split("text = te_irredentist_bloc_check_peace_target_tt")
        self.assertIn("var:irredentist_war_approval = scope:target_country", unifier)
        self.assertNotIn("irredentist_war_approval", target)

    def test_the_leaders_yes_writes_it(self):
        self.assertIn("name = irredentist_war_approval value = scope:target_country",
                      squeeze(block(EVENTS, "irredentism.7")))

    def test_the_gates_tooltip_names_the_action(self):
        loc = read("localization/english/te_miscellaneous_l_english.yml")
        line = next(x for x in loc.splitlines() if "te_irredentist_bloc_check_peace_unifier_tt:" in x)
        self.assertIn("$irr_seek_war_blessing$", line)


if __name__ == "__main__":
    unittest.main()
