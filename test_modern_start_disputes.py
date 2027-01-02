"""companions/modern_start_2026: the dispute events (te_dispute) are sent, answerable and have their text."""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"


def script(path):
    return re.sub(r"#.*", "", (MOD / path).read_text(encoding="utf-8-sig"))


class ModernStartDisputesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events_text = script("events/te_modern_start_dispute_events.txt")
        cls.pulse = script("common/on_actions/zz_te_modern_start_disputes_on_actions.txt")
        cls.effects = script("common/scripted_effects/te_modern_start_disputes.txt")
        cls.modifiers = set(re.findall(r"^(\w+) = \{", script("common/static_modifiers/te_modern_start_dispute_modifiers.txt"), re.M))
        cls.messages = set(re.findall(r"^(\w+) = \{", script("common/messages/te_modern_start_messages.txt"), re.M))
        cls.all = cls.events_text + cls.pulse + cls.effects
        cls.events = dict(re.findall(r"^(te_dispute\.\d+) = \{(.*?)^\}", cls.events_text, re.M | re.S))
        loc = (MOD / "localization/english/te_modern_start_disputes_l_english.yml").read_text(encoding="utf-8-sig")
        cls.loc = dict(re.findall(r'^ ([\w.]+):0 "(.*)"$', loc, re.M))

    def test_every_event_is_sent(self):
        self.assertEqual(set(self.events), set(re.findall(r"\bid = (te_dispute\.\d+)", self.all)))

    def test_the_default_answer_is_open_to_all(self):
        for name, body in self.events.items():
            options = re.findall(r"^\toption = \{(.*?)^\t\}", body, re.M | re.S)
            defaults = [o for o in options if "default_option = yes" in o]
            self.assertEqual(1, len(defaults), name)
            self.assertNotIn("\n\t\ttrigger = {", defaults[0], name)

    def test_modifiers_and_effects_match_their_uses(self):
        self.assertEqual(self.modifiers, set(re.findall(r"add_modifier = \{ name = (te_dispute_\w+)", self.all)))
        defined = set(re.findall(r"^(\w+) = \{", self.effects, re.M))
        self.assertEqual(defined, set(re.findall(r"\b(te_dispute_\w+) = yes", self.all)))

    def test_every_text_exists_and_is_used(self):
        used = set(re.findall(r"\b(?:title|desc|flavor|name|text) = (te_dispute[\w.]+)", self.events_text + self.effects))
        used -= set(re.findall(r"variable = \{\s*name = (\w+)", self.all))
        used |= self.modifiers | {f"{name}_desc" for name in self.modifiers} | {"BGV", "BGV_ADJ"}
        used |= {"movement_home_rule", "movement_home_rule_name", "movement_home_rule_short"}
        used |= {"ideology_home_rule_movement", "ideology_home_rule_movement_desc"}
        used |= {f"notification_{name}_{part}" for name in self.messages for part in ("name", "desc", "tooltip")}
        self.assertEqual(used, set(self.loc))

    def test_every_message_is_sent(self):
        self.assertEqual(self.messages, set(re.findall(r"post_notification = (\w+)", self.all)))

    def test_the_claim_can_be_dropped(self):
        """The chain rests on the map's claim: Venezuela's on the state that Guyana holds."""
        states = script("common/history/states/te_modern_start_south_america.txt")
        guayana = re.search(r"s:STATE_GUAYANA = \{(.*?)^\t\}", states, re.M | re.S)[1]
        self.assertIn("country = c:GUY", guayana)
        self.assertIn("add_claim = c:VNZ", guayana)

    def test_the_only_war_is_over_southern_yemen(self):
        self.assertEqual(self.all.count("create_diplomatic_play"), 1)
        effect = self.all.split("te_dispute_yemen_war = {", 1)[1].split("\n}", 1)[0]
        self.assertIn("target_state = s:STATE_YEMEN.region_state:SYE", effect)
        self.assertEqual(self.all.count("te_dispute_yemen_war = yes"), 1)

    def test_yemen_marches_in_january(self):
        """The first monthly pulse comes on February 1, and the event speaks of last month's fighting in December."""
        opening, month = self.pulse.split("te_modern_start_disputes_opening = {")[1].split("te_modern_start_disputes_month = {")
        self.assertIn("id = te_dispute.30 days = 1", opening)
        self.assertNotIn("te_dispute.30 ", month)

    def test_both_endings_in_yemen_ask_who_runs_the_south(self):
        self.assertIn("id = te_dispute.32", self.pulse)
        self.assertIn("id = te_dispute.32", self.effects)
        self.assertIn("name = te_dispute_yemen_people", self.events["te_dispute.30"])
        autonomy, command = self.events["te_dispute.32"].split("\toption = {")[1:]
        self.assertIn("activate_law = law_type:law_devolution", autonomy)
        self.assertIn("te_dispute_home_rule_begins = yes", command)

    def test_the_home_rule_movement_may_fight_and_can_be_satisfied(self):
        movement = script("common/political_movements/te_modern_start_home_rule_movement.txt")
        laws = {"law_type:law_federal_system", "law_type:law_devolution"}
        for block in ("creation_trigger", "disband_trigger"):
            self.assertEqual(laws, set(re.findall(r"law_type:\w+", movement.split(f"\t{block} = {{")[1].split("\n\t}")[0])), block)
        self.assertIn("has_variable = te_modern_start_home_rule", movement)
        self.assertIn("set_variable = te_reb_may_fight", self.effects)
        kinds = (REPO / "common/scripted_triggers/te_rebellion_triggers.txt").read_text(encoding="utf-8-sig")
        self.assertIn("has_variable = te_reb_may_fight", kinds.split("\nte_reb_kind_fights = {")[1].split("\n}")[0])

    def test_the_country_an_event_founds_has_a_definition_and_a_flag(self):
        for path in ("country_definitions/zz_te_modern_start_disputes.txt",
                     "coat_of_arms/coat_of_arms/zz_te_modern_start_dispute_flags.txt"):
            with self.subTest(path=path):
                text = (MOD / "common" / path).read_text(encoding="utf-8-sig")
                self.assertEqual(re.findall(r"^(\w+) = \{", text, re.M), re.findall(r"tag = (\w+)", self.all))

if __name__ == "__main__":
    unittest.main()
