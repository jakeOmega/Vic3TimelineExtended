"""AI rules that were so strict the AI hardly ever used the system behind them (2027-01-01 review)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def flat(path):
    text = (ROOT / path).read_text(encoding="utf-8-sig")
    return re.sub(r"\s+", " ", re.sub(r"#.*", "", text))


def block(text, name):
    start = text.index(f" {name} = {{") + len(name) + 5
    depth, i = 1, start
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[start:i - 1].strip()


class RarelyUsedSystems(unittest.TestCase):
    def test_arms_limitation_weighs_shares_not_warheads(self):
        values = flat("common/script_values/nuclear_taboo_values.txt")
        growth = block(values, "nd_taboo_ai_arms_growth_value")
        self.assertIn("divide = { value = nuclear_ai_desired_stockpile min = 1 }", growth)
        self.assertIn("divide = { value = nd_stockpile min = 1 }", block(values, "nd_taboo_ai_arms_parity_value"))
        article = flat("common/treaty_articles/117_nuclear_arms_limitation.txt")
        self.assertIn("NOT = { has_variable = nd_treaty_ceiling }", block(article, "evaluation_chance"))

    def test_a_large_arsenal_is_not_cut_for_a_small_one(self):
        values = flat("common/script_values/nuclear_taboo_values.txt")
        number = {k: float(v) for k, v in re.findall(r"(nd_taboo_arms_ai_\w+) = (-?[\d.]+)", values)}

        def score(ours, theirs, rival=False):
            weighed = theirs * (number["nd_taboo_arms_ai_rival_factor"] if rival else 1)
            share = weighed / (ours * number["nd_taboo_arms_ai_peer_share"])
            return max(0, 1 - share) * number["nd_taboo_arms_ai_lopsided_weight"]

        most = (number["nd_taboo_arms_ai_base"] + number["nd_taboo_arms_ai_burden_weight"]
                + 50 * number["nd_taboo_arms_ai_taboo_weight"])
        self.assertLess(most + score(123, 8), 0)  # the United States and Britain, 2026
        self.assertEqual(score(123, 62), 0)
        self.assertEqual(score(123, 31, rival=True), 0)
        article = block(flat("common/treaty_articles/117_nuclear_arms_limitation.txt"), "inherent_accept_score")
        self.assertIn("value = nd_taboo_ai_arms_lopsided_value", article)
        self.assertIn("value = nd_taboo_ai_arms_again_value", article)
        again = block(values, "nd_taboo_ai_arms_again_value")
        self.assertIn("scope:article.input_quantity < var:nd_treaty_ceiling", again)
        self.assertIn("nd_taboo_arms_other_party_is_ai = yes } value = nd_taboo_arms_ai_again }", again)
        self.assertLessEqual(number["nd_taboo_arms_ai_again"], -1000)
        self.assertLess(score(123, 8) * number["nd_taboo_arms_ai_between_ais"], -800)
        whole = flat("common/treaty_articles/117_nuclear_arms_limitation.txt")
        self.assertIn("limit = { has_variable = nd_treaty_ceiling } min = var:nd_treaty_ceiling",
                      block(whole, "quantity_input_value"))
        lopsided = block(values, "nd_taboo_ai_arms_lopsided_value")
        self.assertIn("limit = { nd_taboo_arms_cut_value > 0 }", lopsided)

    def test_a_mandated_ai_turns_to_its_war(self):
        create = block(flat("common/scripted_effects/un_mandate_effects.txt"), "un_mandate_create")
        self.assertLess(create.index("name = un_mandate_current"), create.index("set_strategy = ai_strategy_un_mandate"))
        self.assertIn("is_ai = yes is_at_war = no", create)

    def test_a_law_s_backers_in_government_count_beside_the_ruler(self):
        laws = flat("common/laws/extra_laws.txt")
        for law, ideologies in (("law_neocameralism", ["corporate"]),
                                ("law_algorithmic_governance", ["optimist_transhumanist", "positivist", "technocratic"])):
            will = block(block(laws, law), "ai_will_do")
            self.assertIn("is_in_government = yes is_powerful = yes", will, law)
            group = will[will.index("any_interest_group"):]
            self.assertEqual(re.findall(r"ideology:ideology_(\w+)", group), ideologies, law)

    def test_the_ai_pledges_any_grain_the_food_reserve_can_draw(self):
        values = flat("common/script_values/un_economy_values.txt")
        pledge = block(values, "un_food_reserve_pledge_ai_chance")
        self.assertIn("limit = { un_food_reserve_holds_grain = yes } add = 25", pledge)
        self.assertIn("un_fr_ai_needs_grain = { PRICE = 0.25 } } add = -50", pledge)
        self.assertIn("un_fr_ai_needs_grain = { PRICE = 0.5 } } add = 40",
                      block(values, "un_food_reserve_withdraw_ai_chance"))
        needs = block(flat("common/scripted_triggers/un_economy_triggers.txt"), "un_fr_ai_needs_grain")
        self.assertIn("any_scope_state = { has_famine = yes }", needs)

    def test_crackdowns_end_when_the_law_no_longer_discriminates(self):
        buttons = flat("common/scripted_buttons/civil_rights_buttons.txt")
        for name in ("cr_remove_suppression_crackdown", "cr_remove_segregationist_consolidation"):
            self.assertIn("has_discriminatory_minority_law = no } add = 30", block(buttons, name), name)
        start = block(block(buttons, "cr_suppression_crackdown"), "ai_chance")
        self.assertEqual(start.count("discriminatory_minority_law = yes"), start.count("add ="))

    def test_a_bloc_leader_saves_for_the_accord(self):
        actions = flat("common/diplomatic_actions/ch_soft_power_actions.txt")
        self.assertEqual(actions.count("will_propose = {"), actions.count("ch_ai_saves_for_accord = no"))
        for path in ("ch_soft_power_effects.txt", "ch_world_event_effects.txt"):
            self.assertIn("ch_ai_saves_for_accord = no", flat("common/scripted_effects/" + path), path)

    def test_an_occupier_pays_from_reserves_too(self):
        carry = block(flat("common/scripted_triggers/te_resistance_triggers.txt"), "te_ins_ai_can_carry")
        self.assertTrue(carry.startswith("OR = { net_fixed_income > $PAY$"))
        self.assertIn("scaled_gold_reserves >=", carry)

    def test_the_ai_integrates_subjects_slowly_and_never_a_player(self):
        action = block(flat("common/diplomatic_actions/extra_diplo_actions.txt"), "annex_subject_peaceful")
        will = block(action, "will_propose")
        self.assertIn("scope:target_country = { is_player = no", will)
        self.assertIn("NOT = { has_variable = te_ai_integrated_lately }", will)
        effect = block(action, "accept_effect")
        self.assertIn("limit = { is_ai = yes } hidden_effect = { set_variable = { name = te_ai_integrated_lately", effect)
        self.assertLess(effect.index("te_ai_integrated_lately"), effect.index("annex = scope:target_country"))


if __name__ == "__main__":
    unittest.main()
