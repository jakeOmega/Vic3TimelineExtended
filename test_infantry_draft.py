"""Drafted men serve as infantry from Guided Missiles on (docs/systems/mod_systems/war.md, "Infantry Draft")."""
import re
import unittest
from pathlib import Path

from scripts.analysis import infantry_draft_model as model

ROOT = Path(__file__).resolve().parent
RULE = "country_can_only_conscript_peasants_bool = yes"


def text(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig")


class TestInfantryDraft(unittest.TestCase):
    def test_guided_missiles_carries_the_rule(self):
        body = re.search(r"^guided_missiles = \{(.*?)^\}", text("common/technology/technologies/era_7.txt"), re.S | re.M)[1]
        self.assertIn(RULE, body)

    def test_only_infantry_and_marines_can_be_drafted(self):
        marked = {u["name"]: u["group"] for u in model.load_units() if u["drafted"]}
        self.assertEqual(set(marked.values()), {"infantry", "marines"})
        newest = model.draft(model.load_units(), 13)["name"]
        self.assertEqual(newest, "armored_infantry")
        self.assertNotIn("mechanized_infantry", marked)

    def test_the_refresh_leaves_the_newest_drafted_types_alone(self):
        rule = text("common/scripted_triggers/te_ai_conscript_refresh_triggers.txt")
        spared = re.search(r"te_ai_conscript_unit_stale = \{.*?NOT = \{(.*?)\n\t\}", rule, re.S)[1]
        self.assertIn(f"modifier:{RULE}", spared)
        units = [u for u in model.load_units() if u["drafted"]]
        newest = {max((u for u in units if u["group"] == g), key=lambda u: u["era"])["name"] for g in ("infantry", "marines")}
        self.assertEqual(set(re.findall(r"unit_type:combat_unit_type_(\w+)", spared)), newest)

    def test_an_ai_that_drafts_asks_for_infantry_only(self):
        # Seen in game 2027-01-01: asked for a group the draft can't supply, the AI drafts nobody.
        block = re.search(r"\tcombat_unit_group_weights = \{.*?\n\t\}", text("common/ai_strategies/edited_default_strategy.txt"), re.S)[0]
        gate = "if = {\n\t\t\t\tlimit = { te_ai_drafts_infantry_only = yes }\n\t\t\t\tmultiply = 0\n\t\t\t}\n\t\t}"
        for group in model.GROUPS:
            body = re.search(rf"combat_unit_group_{group} = \{{.*?\n\t\t\}}", block, re.S)[0]
            self.assertEqual(body.endswith(gate), group != "infantry", group)
        trigger = text("common/scripted_triggers/te_infantry_draft_triggers.txt")
        self.assertIn("has_technology_researched = guided_missiles", trigger)

    def test_the_weights_and_the_table_are_current(self):
        block = re.search(r"\tcombat_unit_group_weights = \{.*?\n\t\}", text("common/ai_strategies/edited_default_strategy.txt"), re.S)[0]
        for group, weight in zip(model.GROUPS, model.WEIGHTS):
            body = re.search(rf"combat_unit_group_{group} = \{{(.*?)\n\t\t\}}", block, re.S)[1]
            steps = re.findall(r"^\t{3,4}(value|add|subtract) = (\d+)", body, re.M)
            self.assertEqual(sum(-int(n) if kind == "subtract" else int(n) for kind, n in steps), weight, group)
        self.assertIn(model.table(), text("docs/systems/mod_systems/war.md"))


if __name__ == "__main__":
    unittest.main()
