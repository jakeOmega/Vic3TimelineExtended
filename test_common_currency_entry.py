# -*- coding: utf-8 -*-
"""Entry to a bloc's common currency: years in the bloc, public support and the opt-out (2026-12-31).

Runs the real script in test_monetary_union_leader's interpreter. What the engine would not say if it broke: an
opted-out member still counted as a holdout, a support term with its sign turned round, a start's survey figure that
does not read back, an amendment left without its promise, and a figure in the text that is not the script's.
"""

import unittest

from test_monetary_union_leader import UNION_EFFECTS, Country, Script, definitions, english, field, union

AMENDMENT = "amendment_common_currency_opt_out"


class World(Script):
    """The union's world, with the few engine reads these values add as facts of the country."""

    def test(self, key, op, val, scope, root):
        if key == "tenure_in_current_power_bloc_years":
            return getattr(scope, "years", 0) >= float(val)
        return super().test(key, op, val, scope, root)

    def number(self, value, scope, root):
        if value == "power_bloc.num_power_bloc_members":
            return len(scope.bloc.members)
        if isinstance(value, str) and value.startswith("power_bloc.power_bloc_leader.var:"):
            return scope.bloc.leader.vars[value.rsplit(":", 1)[1]]
        return super().number(value, scope, root)


class EntryTest(unittest.TestCase):
    def setUp(self):
        self.s = World()
        self.s.stub_values.update(te_mon_union_support_politics=0, te_mon_credibility_c_own=0.4)
        self.s.stub_triggers.update({name: lambda scope: False for name in (
            "te_mon_is_command", "te_mon_is_dollarised", "te_mon_is_on_currency_board", "te_mon_has_anchor_peg",
            "te_mon_union_leader_is_liked", "te_mon_union_leader_is_disliked", "te_mon_union_leader_is_pressing")})
        self.leader = union(2)
        self.member = Country("member", 1e9, te_mon_union_member=0, te_mon_anchor_kind=0, te_inflation=2)
        self.member.bloc = self.leader.bloc
        self.leader.bloc.members.append(self.member)
        self.leader.vars["te_inflation"] = 2
        self.leader.vars["te_mon_union_adopters"] = 0

    def check(self, name):
        return self.s.check(self.s.triggers[name], self.member, self.member)

    def value(self, name):
        return self.s.number(name, self.member, self.member)

    def test_two_years_in_the_bloc(self):
        for years, met in ((0, False), (1, False), (2, True), (9, True)):
            self.member.years = years
            self.assertEqual(self.check("te_mon_union_years_met"), met)
        self.assertIn("#v 2#! years", english()["te_mon_union_req_years_tt"])
        for gate in ("te_mon_union_can_adopt", "te_mon_union_criteria_met"):
            self.assertIn("te_mon_union_years_met", str(self.s.triggers[gate]))

    def test_an_opt_out_ends_holding_out(self):
        self.assertTrue(self.check("te_mon_union_is_holdout"))
        self.s.run("te_mon_union_give_opt_out", self.member)
        self.assertFalse(self.check("te_mon_union_is_holdout"))
        self.assertFalse(self.check("te_mon_union_is_pressed"))

    def test_support_is_even_when_nothing_moves_it(self):
        self.assertEqual(self.value("te_mon_union_support"), 50)
        self.assertEqual(self.value("te_mon_union_adopt_radicals"), 0)

    def test_each_term_pulls_its_own_way(self):
        self.s.stub_values["te_mon_credibility_c_own"] = 0.7        # an independent central bank
        self.assertAlmostEqual(self.value("te_mon_union_support_own_money"), -15)
        self.s.stub_values["te_mon_credibility_c_own"] = 0.25
        self.member.vars["te_inflation"] = 11
        self.assertAlmostEqual(self.value("te_mon_union_support_own_money"), 17.5)
        self.leader.vars["te_inflation"] = 11
        self.assertAlmostEqual(self.value("te_mon_union_support_leader_money"), -10)
        self.leader.vars["te_inflation"] = 100
        self.assertAlmostEqual(self.value("te_mon_union_support_leader_money"), -30)
        others = len(self.leader.bloc.members) - 1
        self.leader.vars["te_mon_union_adopters"] = 1
        self.assertAlmostEqual(self.value("te_mon_union_support_peers"), 15 / others)
        for years, points in ((4, 0), (5, 5), (15, 10)):
            self.member.years = years
            self.assertEqual(self.value("te_mon_union_support_years"), points)

    def test_support_stays_between_none_and_all(self):
        for lean, support in ((-60, 0), (60, 100)):
            self.s.stub_values["te_mon_union_support_politics"] = lean / 2
            self.member.vars["te_mon_union_lean"] = lean
            self.assertEqual(self.value("te_mon_union_support"), support)

    def test_radicals_by_degree(self):
        self.member.vars["te_mon_union_lean"] = -10
        self.assertAlmostEqual(self.value("te_mon_union_adopt_radicals"), 0.02)
        self.member.vars["te_mon_union_lean"] = -50
        self.assertAlmostEqual(self.value("te_mon_union_adopt_radicals"), 0.10)

    def test_a_starts_survey_reads_back(self):
        # set_variable's math block, evaluated as the effect does.
        self.s.stub_values["te_mon_union_support_politics"] = 7
        body = field(self.s.effects["te_mon_union_set_support"][0][2], "value")
        for survey in (30, 57, 72):
            filled = [(k, op, str(survey) if v == "$TO$" else v) for k, op, v in body]
            self.member.vars["te_mon_union_lean"] = self.s.value(filled, self.member, self.member)
            self.assertAlmostEqual(self.value("te_mon_union_support"), survey)

    def test_the_text_states_the_scripts_figures(self):
        loc = english()
        self.assertEqual(self.value("te_mon_union_lean_refused"), -10)
        self.assertEqual(self.value("te_mon_union_lean_exit"), -20)
        self.assertEqual(self.value("te_mon_union_opt_cooldown_duration"), 60)
        self.assertAlmostEqual(12 * self.value("te_mon_union_lean_fade"), 2, delta=0.05)
        self.assertEqual(self.value("te_mon_union_lean_fade"), -self.value("te_mon_union_lean_fade_neg"))
        modifier = dict((k, v) for k, _, v in field(
            definitions("common/amendments/te_common_currency_opt_out.txt")[AMENDMENT], "modifier"))
        self.assertEqual(modifier, {"country_influence_mult": "-0.05"})
        self.assertIn("#R 5%#! less", loc["te_mon_union_ask_opt_out_effect_tt"])
        self.assertIn("#v 20#! points", loc["te_mon_union_leave_effect_tt"])
        self.assertIn("by 2 points a year", loc["concept_banking_currency_support_desc"])

    def test_the_promise_and_the_amendment_go_together(self):
        effects = definitions(UNION_EFFECTS)
        self.assertIn("te_mon_union_sync_opt_out", str(effects["te_monetary_update_union"]))
        for name in ("te_mon_effect_union_drop_opt_out", "te_mon_union_sync_opt_out"):
            self.assertIn("te_mon_union_remove_opt_out_amendment", str(effects[name]))
        self.assertIn("te_mon_union_remove_opt_out_amendment",
                      str(definitions("common/scripted_effects/te_monetary_rule_switch_effects.txt")["te_monetary_leave_full_system"]))

    def test_a_start_that_hands_over_the_currency_overrules_nobody(self):
        effects = definitions(UNION_EFFECTS)
        self.assertNotIn("radicals", str(effects["te_mon_effect_union_adopt"]))
        self.assertEqual(str(effects["te_monetary_update_union"]).count("'te_mon_effect_union_adopt_radicals'"),
                         str(effects["te_monetary_update_union"]).count("'te_mon_effect_union_adopt'"))


if __name__ == "__main__":
    unittest.main()
