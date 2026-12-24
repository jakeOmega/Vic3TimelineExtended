"""``ch_set_political_model`` gives each governance principle the model the owner chose under Technocracy.

Technocracy (and Algorithmic Governance) says how a state is run, so it names the model over a monarchy or a
republic. Council Republic, Corporate State, Theocracy and Neocameralism say whose the state is, so they are never
Technocratic (owner, 2026-12-24). The branch chain is read from the script and evaluated over concrete law sets.

Run: python3 -m pytest test_political_model.py
"""

import re
import unittest
from pathlib import Path

from test_country_is_fascist import Evaluator, law_parents, parse_block
from test_law_has_law_same_group import TOKEN, code

ROOT = Path(__file__).resolve().parent
EFFECTS = ROOT / "common/scripted_effects/cultural_hegemony_effects.txt"
LOC = ROOT / "localization/english/te_miscellaneous_l_english.yml"
COMMUNIST, FASCIST, CORPORATIST, RELIGIOUS, MIXED, TECHNOCRATIC = 1, 3, 4, 8, 12, 13
EXPERT_RULE = ("law_technocracy", "law_algorithmic_governance")


class PoliticalModelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        text = code(EFFECTS)
        start = re.search(r"(?m)^ch_set_political_model = \{", text)
        cls.chain = parse_block(TOKEN.findall(text[start.end():]), 0)[0]
        flags = ("ch_government_led_by_communists", "ch_has_regressive_laws")
        # both are False here: no case below has a planned economy or a junta
        bodies = {name: ["OR", "=", "{", "}"] for name in flags}
        bodies["collective_governance_is_popular"] = ["OR", "=", "{", "}"]
        cls.evaluator = Evaluator(bodies, law_parents())

    def model(self, *laws):
        return self._run(self.chain, frozenset(laws))

    def _run(self, block, laws):
        flags = {"ch_government_led_by_the_left": False, "ch_government_led_by_fascists": False}
        for key, value in block:
            if key == "set_variable":
                return int(dict(value)["value"])
            if key in ("if", "else_if"):
                limit = next(v for k, v in value if k == "limit")
                if not self.evaluator._all(limit, laws, flags):
                    continue
            return self._run([item for item in value if item[0] != "limit"], laws)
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
                ("law_theocracy", "law_freedom_of_conscience", MIXED),
                ("law_neocameralism", "law_state_religion", MIXED),
            ):
                with self.subTest(power=power, governance=governance, church=church):
                    self.assertEqual(self.model(power, governance, church), want)

    def test_ancestral_citizenship_still_comes_first(self):
        self.assertEqual(self.model("law_technocracy", "law_theocracy", "law_state_religion", "law_ethnostate"), FASCIST)

    def test_the_legend_lists_the_models_in_the_scripts_order(self):
        text = LOC.read_text(encoding="utf-8-sig")
        order = re.findall(r"\$ch_model_(\w+)\$", re.search(r"(?m)^ ch_model_order_tt:.*$", text).group(0))
        self.assertLess(order.index("religious"), order.index("technocratic"))
        self.assertLess(order.index("technocratic"), order.index("royalist_absolutist"))


if __name__ == "__main__":
    unittest.main()
