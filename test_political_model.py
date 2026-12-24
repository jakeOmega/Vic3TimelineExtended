"""``ch_set_political_model`` sorts law sets into the models the owner chose (2026-12-24).

Technocracy (and Algorithmic Governance) says how a state is run, so it names the model over a monarchy or a
republic. Council Republic, Corporate State, Theocracy and Neocameralism say whose the state is, so they are never
Technocratic (owner, 2026-12-24). The branch chain is read from the script and evaluated over concrete law sets.

Run: python3 -m pytest test_political_model.py
"""

import re
import unittest
from pathlib import Path

from test_country_is_fascist import FLAG_TRIGGERS, Evaluator, law_parents, parse_block, trigger_bodies
from test_law_has_law_same_group import TOKEN, code

ROOT = Path(__file__).resolve().parent
EFFECTS = ROOT / "common/scripted_effects/cultural_hegemony_effects.txt"
MISC = ROOT / "common/scripted_triggers/misc_triggers.txt"
CH_TRIGGERS = ROOT / "common/scripted_triggers/cultural_hegemony_triggers.txt"
COLLECTIVE = ROOT / "common/scripted_triggers/collective_governance_triggers.txt"
LOC = ROOT / "localization/english/te_miscellaneous_l_english.yml"
COMMUNIST, ANARCHIST, FASCIST, CORPORATIST, SOCIALIST, ABSOLUTIST, CONSTITUTIONAL = range(1, 8)
RELIGIOUS, REACTIONARY, JUNTA, LIBERAL, MIXED, TECHNOCRATIC, REPUBLICAN = range(8, 15)
CORPOCRATIC = 16
EXPERT_RULE = ("law_technocracy", "law_algorithmic_governance")


class PoliticalModelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        text = code(EFFECTS)
        start = re.search(r"(?m)^ch_set_political_model = \{", text)
        cls.chain = parse_block(TOKEN.findall(text[start.end():]), 0)[0]
        bodies = {**trigger_bodies(MISC), **trigger_bodies(COLLECTIVE)}
        bodies["ch_has_regressive_laws"] = ["OR", "=", "{", "}"]  # False: no case below has such a law
        corpocratic = trigger_bodies(CH_TRIGGERS)
        bodies["ch_is_corpocratic"] = corpocratic["ch_is_corpocratic"]
        cls.evaluator, cls.switched_off = (
            Evaluator({**bodies, "te_corpocratic_model_on": switch}, law_parents())
            for switch in (["NOT", "=", "{", "OR", "=", "{", "}", "}"], ["OR", "=", "{", "}"]))

    def model(self, *laws, left=False, fascists=False, communists=False):
        return self._run(self.chain, frozenset(laws), dict(zip(FLAG_TRIGGERS, (left, fascists, communists))))

    def _run(self, block, laws, flags):
        for key, value in block:
            if key == "set_variable":
                return int(dict(value)["value"])
            if key in ("if", "else_if"):
                limit = next(v for k, v in value if k == "limit")
                if not self.evaluator._all(limit, laws, flags):
                    continue
            return self._run([item for item in value if item[0] != "limit"], laws, flags)
        raise AssertionError("no branch set a model")

    def test_expert_rule_names_the_model_of_monarchies_and_republics(self):
        for power in EXPERT_RULE:
            for governance in ("law_monarchy", "law_social_monarchy", "law_presidential_republic",
                               "law_parliamentary_republic", "law_direct_democracy", "law_chiefdom"):
                with self.subTest(power=power, governance=governance):
                    self.assertEqual(self.model(power, governance, "law_state_religion"), TECHNOCRATIC)

    def test_principles_that_say_whose_the_state_is_keep_their_identity(self):
        for power in EXPERT_RULE:
            for governance, church, want in (
                ("law_council_republic", "law_state_atheism", COMMUNIST),
                ("law_corporate_state", "law_state_religion", CORPORATIST),
                ("law_theocracy", "law_state_religion", RELIGIOUS),
                ("law_theocracy", "law_people_of_the_book", RELIGIOUS),
                ("law_theocracy", "law_freedom_of_conscience", RELIGIOUS),
                ("law_neocameralism", "law_state_religion", CORPOCRATIC),
            ):
                with self.subTest(power=power, governance=governance, church=church):
                    self.assertEqual(self.model(power, governance, church), want)

    def test_corpocratic_is_the_state_its_shareholders_own(self):
        owned = "law_proprietary_citizenship"
        for governance in ("law_presidential_republic", "law_parliamentary_republic"):
            for vote in ("law_oligarchy", "law_wealth_voting"):
                self.assertEqual(self.model(governance, owned, vote), CORPOCRATIC)
                self.assertEqual(self.model(governance, owned, vote, "law_technocracy"), CORPOCRATIC)
                self.assertEqual(self.model(governance, vote), REPUBLICAN)
            self.assertEqual(self.model(governance, owned, "law_census_voting"), REPUBLICAN)
        self.assertEqual(self.model("law_monarchy", owned, "law_wealth_voting"), CONSTITUTIONAL)
        self.assertEqual(self.model("law_corporate_state", owned, "law_oligarchy"), CORPORATIST)
        for power in ("law_autocracy", "law_single_party_state", "law_universal_suffrage"):
            self.assertEqual(self.model("law_neocameralism", power, "law_protected_speech"), CORPOCRATIC)
        self.assertEqual(self.model("law_neocameralism", "law_ethnostate", "law_autocracy"), FASCIST)

    def test_the_switch_takes_the_model_away(self):
        on, type(self).evaluator = self.evaluator, self.switched_off
        try:
            self.assertEqual(self.model("law_neocameralism", "law_technocracy"), MIXED)
            self.assertEqual(self.model("law_neocameralism", "law_autocracy", "law_state_religion"), REACTIONARY)
            self.assertEqual(self.model("law_presidential_republic", "law_proprietary_citizenship", "law_oligarchy"),
                             REPUBLICAN)
        finally:
            type(self).evaluator = on

    def test_ancestral_citizenship_alone_is_not_fascist(self):
        elected = ("law_parliamentary_republic", "law_universal_suffrage", "law_protected_speech", "law_ethnostate")
        self.assertEqual(self.model(*elected), LIBERAL)
        self.assertEqual(self.model(*elected, fascists=True), FASCIST)
        self.assertEqual(self.model("law_monarchy", "law_landed_voting", "law_ethnostate"), CONSTITUTIONAL)
        for power in ("law_autocracy", "law_bakufu", "law_single_party_state"):
            self.assertEqual(self.model("law_monarchy", power, "law_ethnostate"), FASCIST, power)

    def test_a_republic_without_elections_is_authoritarian(self):
        for governance in ("law_presidential_republic", "law_parliamentary_republic", "law_direct_democracy"):
            for power in ("law_autocracy", "law_neo_absolutism", "law_single_party_state"):
                with self.subTest(governance=governance, power=power):
                    self.assertEqual(self.model(governance, power), REACTIONARY)
                    self.assertEqual(self.model(governance, power, "law_professional_army", "law_secret_police"), JUNTA)
            self.assertEqual(self.model(governance, "law_oligarchy"), REPUBLICAN)

    def test_a_council_republic_that_votes_is_socialist(self):
        for power in ("law_universal_suffrage", "law_labour_suffrage", "law_wealth_voting"):
            for citizenship in ("law_multicultural", "law_ethnostate"):
                self.assertEqual(self.model("law_council_republic", power, citizenship, fascists=True), SOCIALIST)
            self.assertEqual(self.model("law_council_republic", power, "law_command_economy"), COMMUNIST)
        for power in ("law_single_party_state", "law_autocracy", "law_technocracy"):
            self.assertEqual(self.model("law_council_republic", power, "law_cooperative_ownership"), COMMUNIST)
        self.assertEqual(self.model("law_council_republic", "law_anarchy"), ANARCHIST)

    def test_the_legend_lists_the_models_in_the_scripts_order(self):
        text = LOC.read_text(encoding="utf-8-sig")
        order = re.findall(r"\$ch_model_(\w+)\$", re.search(r"(?m)^ ch_model_order_tt:.*$", text).group(0))
        self.assertLess(order.index("religious"), order.index("technocratic"))
        self.assertLess(order.index("technocratic"), order.index("royalist_absolutist"))


if __name__ == "__main__":
    unittest.main()
