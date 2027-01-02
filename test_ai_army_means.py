"""An AI army within its means (docs/systems/mod_systems/ai.md, "An AI Army Within Its Means").

Two halves. An AI at peace that is short of money wants no more barracks than it can equip with its newest units, and the
engine closes the rest. And an AI with unit types three or more eras newer can't train the old ones. The costs and the
technologies are written out in script; these tests derive both from the unit, goods and technology data.

Run: python3 -m pytest test_ai_army_means.py -q
"""
import json
import re
import sys
import unittest
from pathlib import Path

import test_ai_conscript_refresh as refresh

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts/analysis"))
import infantry_draft_model as model  # noqa: E402

VALUES = ROOT / "common/script_values/te_ai_army_means_values.txt"
TRIGGERS = ROOT / "common/scripted_triggers/te_ai_army_means_triggers.txt"
HOOKS = ROOT / "common/on_actions/te_ai_army_means_on_actions.txt"
WISH = ROOT / "common/script_values/zz_te_ai_army_size.txt"
UNITS = ROOT / "common/combat_unit_types/extra_combat_units.txt"
# Types of these eras and older carry the gate: from Trench Infantry on a type is current enough to keep.
LAST_GATED_ERA = 3


def block(path, name):
    return refresh._norm(refresh._block(refresh._code(path), name))


class WhatAnArmyCosts(unittest.TestCase):
    def setUp(self):
        self.types = refresh.land_unit_types()
        self.groups = {}
        for unit in model.load_units():
            name = f"combat_unit_type_{unit['name']}"
            group = self.types[name][0].removeprefix("combat_unit_group_")
            self.groups.setdefault(group, []).append((unit["era"], unit["cost"], name))

    def test_each_groups_newest_type_is_priced_from_the_unit_data(self):
        for group, units in self.groups.items():
            written = re.findall(r"has_technology_researched = (\w+) \} add = ([\d.]+)",
                                 block(VALUES, f"te_ai_newest_{group}_cost"))
            expected = [(self.types[name][1][0], cost) for _, cost, name in sorted(units, reverse=True)
                        if self.types[name][1]]
            self.assertEqual([(tech, float(cost)) for tech, cost in written], expected, group)

    def test_every_land_type_belongs_to_its_groups_price(self):
        body = block(VALUES, "te_ai_unit_newest_cost")
        written = {}
        for names, group in re.findall(r"OR = \{ (.*?) \} \} add = owner\.te_ai_newest_(\w+)_cost", body):
            for name in re.findall(r"unit_type:(\w+)", names):
                written[name] = group
        self.assertEqual(written, {n: g.removeprefix("combat_unit_group_") for n, (g, _) in self.types.items()})


class WhatItMayTrain(unittest.TestCase):
    def test_a_gate_closes_on_a_type_three_eras_newer_that_the_country_can_always_train(self):
        """Each old type's technologies are those of the same-group types three eras newer that carry no gate of their own
        (Peasant Levies bars the motorized ones) and, for infantry, that a draft can raise: never a group with nothing left."""
        eras, types = refresh.tech_eras(), refresh.land_unit_types()
        code = {name: body for _, name, body in refresh._top_blocks(refresh._code(UNITS))}
        drafted = {f"combat_unit_type_{u['name']}" for u in model.load_units() if u["drafted"]}

        def gate(name):
            found = re.search(r"hidden_trigger = \{ NOT = \{ (te_ai_outgrew_\w+) = yes", refresh._norm(code.get(name, "")))
            return found and found[1]

        expected, written = {}, {}
        for name, (group, techs) in types.items():
            era = refresh.unit_era(techs, eras)
            if era > LAST_GATED_ERA:
                self.assertIsNone(gate(name), name)
                continue
            newer = {tech for other, (other_group, other_techs) in types.items()
                     if other_group == group and refresh.unit_era(other_techs, eras) >= era + refresh.ERA_GAP
                     and "can_build" not in code.get(other, "")
                     and (other in drafted or group != "combat_unit_group_infantry") for tech in other_techs}
            if newer:
                expected[name] = newer
            if trigger := gate(name):
                body = block(TRIGGERS, trigger)
                self.assertTrue(body.startswith("is_ai = yes OR = {"), "players are never gated")
                written[name] = set(re.findall(r"has_technology_researched = (\w+)", body))
        self.assertEqual(written, expected)


class WhatItWants(unittest.TestCase):
    def test_half_the_wish_is_what_it_can_pay_for(self):
        ai = json.loads((ROOT / "vanilla_parsed/defines.json").read_text(encoding="utf-8"))["NAI"]
        self.assertIn("multiply = 2", block(VALUES, "te_ai_army_means_wish"))
        self.assertEqual(float(ai["MONEY_SPENDING_MILITARY_CRITICAL_THRESHOLD"]), 0.5)

    def test_a_country_at_war_or_in_a_play_is_spared(self):
        short = block(TRIGGERS, "te_ai_army_short_of_money")
        for gate in ("is_ai = yes", "is_at_war = no", "is_diplomatic_play_committed_participant = no",
                     "is_diplomatic_play_undecided_participant = no"):
            self.assertIn(gate, short)
        self.assertIn("if = { limit = { has_variable = te_ai_army_means is_at_war = no } max = te_ai_army_means_wish }",
                      refresh._norm(refresh._code(WISH)))

    def test_the_limit_goes_when_the_trouble_does(self):
        monthly = block(HOOKS, "te_ai_army_means_monthly")
        self.assertIn("remove_variable = te_ai_army_means ", monthly[monthly.rindex("else = {"):])

    def test_script_closes_barracks_only_far_over_and_after_a_while(self):
        self.assertIn("if = { limit = { var:te_ai_army_means_months >= 3 te_ai_army_means_excess >= 1 } "
                      "te_ta_army_ai_cut = { EXCESS = te_ai_army_means_excess } }", block(HOOKS, "te_ai_army_means_monthly"))
        excess = block(VALUES, "te_ai_army_means_excess")
        self.assertTrue(excess.startswith("value = te_ai_army_barracks subtract = te_ai_army_means_wish max = {"), excess)
        self.assertIn("divide = 4", excess)


if __name__ == "__main__":
    unittest.main()
