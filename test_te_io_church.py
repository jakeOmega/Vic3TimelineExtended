"""The Catholic Church as an organization (docs/systems/mod_systems/catholic_church.md)."""
import json
import re
import unittest

from test_te_organizations import CUSTOM, EFFECTS, GUI, LOC, MODIFIERS, ROOT, SGUIS, TRIGGERS, VALUES, block, code, read

CH_EFFECTS = code("common/scripted_effects/te_io_church_effects.txt")
CH_VALUES = code("common/script_values/te_io_church_values.txt")
CH_TRIGGERS = code("common/scripted_triggers/te_io_church_triggers.txt")
CH_SGUIS = code("common/scripted_guis/te_io_church_sguis.txt")
MOVEMENTS = code("common/script_values/zz_te_io_church_movements.txt")
EVENTS = code("events/te_io_events.txt")
PO_VALUES = code("common/script_values/te_io_pope_values.txt")
QU_VALUES = code("common/script_values/te_io_question_values.txt")
PARTS = ("grace", "gall", "pact", "gift")
RULES = {1: 6, 2: 4, 3: 5, 4: 3, 5: 5, 6: 4, 7: 3, 8: 4, 9: 4, 10: 3, 11: 3, 12: 3, 13: 3, 14: 3, 15: 3, 16: 3}


def flat(text):
    return " ".join(text.split())


class ChurchTest(unittest.TestCase):
    def test_it_is_made_once_with_every_rule(self):
        made = block(CH_EFFECTS, "te_io_ch_make")
        self.assertIn("NOT = { has_global_variable = te_io_church }", made)
        rules = {int(n): int(v) for n, v in re.findall(r"name = te_io_u_(\d+) value = (\d+)", made)}
        self.assertEqual(set(rules), set(RULES))
        for rule, value in rules.items():
            self.assertLessEqual(value, RULES[rule])
        self.assertEqual(rules[1], 6, "closed: nobody applies or is invited")
        self.assertEqual(rules[9], 3, "a subject has its own seat")
        self.assertEqual(rules[6], 1, "attacking a fellow member costs Standing, not the seat")
        self.assertIn("te_io_ch_make = yes", block(EFFECTS, "te_io_month"))

    def test_the_words_for_what_only_it_is(self):
        made = block(CH_EFFECTS, "te_io_ch_make")
        code_ = {n: int(v) for n, v in re.findall(r"name = (te_io_\w+) value = (\d+)", made)}
        self.assertIn(f"te_io_nm = {code_['te_io_nm']}", block(CUSTOM, "te_io_name"))
        self.assertIn(f"te_io_ev_nm ?= {code_['te_io_nm']}", block(CUSTOM, "te_io_ev_name"))
        self.assertIn(f"te_io_b = {code_['te_io_b']}", block(CUSTOM, "te_io_for_t"))
        self.assertIn(f"te_io_b = {code_['te_io_b']}", block(TRIGGERS, "te_io_fits"))
        self.assertIn(f"'te_io_em'), '(CFixedPoint){code_['te_io_em']}'", GUI)
        self.assertIn("te_io_seat_5", block(CUSTOM, "te_io_seat_t"))

    def test_nobody_founds_one(self):
        self.assertNotIn("te_io_pk_5", GUI + VALUES + EFFECTS)

    def test_the_month_leaves_out_what_it_never_does(self):
        month = flat(block(EFFECTS, "te_io_month"))
        self.assertIn("limit = { te_io_is_church = yes } te_io_ch_sync = yes } else = { te_io_lg_lapse = yes te_io_prune = yes", month)
        self.assertIn("limit = { te_io_is_church = yes } te_io_ch_month = yes } else = { te_io_org_month = yes }", month)
        own = block(CH_EFFECTS, "te_io_ch_month")
        for never in ("te_io_leave", "te_io_joint_month", "te_io_ai_move", "te_io_turned_month"):
            self.assertNotIn(f"{never} = yes", own)
        self.assertIn("te_io_motion_month = yes", own)

    def test_no_button_admits_expels_or_leaves(self):
        self.assertEqual(len(re.findall("te_io_is_church = no", block(SGUIS, "te_io_act_sgui"))), 2)
        self.assertIn("te_io_is_church = no", block(SGUIS, "te_io_row_sgui"))
        for name in ("te_io_can_support", "te_io_support_reaches", "te_io_has_door"):
            self.assertIn("te_io_is_church = no", block(TRIGGERS, name))

    def test_it_may_condemn_a_member_that_has_no_vote_on_it(self):
        self.assertIn("te_io_is_church = yes", block(EFFECTS, "te_io_refresh"))
        self.assertIn("te_io_is_church = no", block(code("common/scripted_triggers/te_io_triggers.txt"), "te_io_lapses"))
        self.assertIn("te_io_ch_ag", block(TRIGGERS, "te_io_threat"))
        self.assertIn("K = 5", block(TRIGGERS, "te_io_opposes"))


class StandingTest(unittest.TestCase):
    def whys(self, text, name):
        return re.findall(r"te_io_why_ch\w+", block(text, name))

    def test_every_reason_is_in_the_sum_the_row_and_both_hovers(self):
        parts = self.whys(CH_VALUES, "te_io_ch_target")
        self.assertEqual(sorted(parts), sorted(re.findall(r"^(te_io_why_ch\w+) = \{", CH_VALUES + PO_VALUES + QU_VALUES, re.M)))
        self.assertEqual(parts, re.findall(r"te_io_why = \{ N = ch\w+ V = (te_io_why_ch\w+) \}", block(EFFECTS, "te_io_row")))
        for part in parts:
            name = part.removeprefix("te_io_why_")
            self.assertIn(f"GetCustom('{part}_t')", LOC["te_io_why_faith"])
            self.assertIn(f"GetCustom('te_io_our_{name}_t')", LOC["te_io_our_all"])
            self.assertIn(f"GetVariableValue('{part}')", LOC[part])
            self.assertIn(f"ScriptValue('{part}')", LOC[f"te_io_our_{name}"])

    def test_best_and_worst_stay_between_0_and_100(self):
        """What a country can add up to, with the clamp there for the rest."""
        self.assertIn("min = te_io_ch_floor", block(CH_VALUES, "te_io_ch_target"))
        self.assertIn("max = 100", block(CH_VALUES, "te_io_ch_target"))
        self.assertGreaterEqual(50 + 10 + 10 + 20 + 10, 100)  # the pope's own, a devout state that gives to the missions
        self.assertLessEqual(50 - 15 - 10 - 20 - 40, 0)

    def test_a_step_never_passes_the_target(self):
        month = flat(block(CH_EFFECTS, "te_io_ch_country_month"))
        self.assertRegex(month, r"add = 1 \} if = \{ limit = \{ var:te_io_ch_st > te_io_ch_target \}")
        self.assertRegex(month, r"add = -1 \} if = \{ limit = \{ var:te_io_ch_st < te_io_ch_target \}")

    def test_each_part_has_its_modifier_and_is_taken_off(self):
        refresh, forget = block(CH_EFFECTS, "te_io_ch_refresh"), block(CH_EFFECTS, "te_io_ch_forget")
        for part in PARTS:
            with self.subTest(part=part):
                block(MODIFIERS, f"te_io_mod_{part}")
                self.assertIn(f"te_io_mod_{part}", LOC)
                self.assertIn(f"te_io_mult_{part} = {{ value = var:te_io_v_{part} }}", CH_VALUES)
                self.assertIn(f"te_io_apply = {{ N = {part} }}", refresh)
                self.assertIn(f"te_io_ch_drop = {{ N = {part} }}", forget)

    def test_every_variable_of_a_country_goes_with_its_standing(self):
        kept = set(re.findall(r"has_variable = (te_io_ch_\w+)", CH_EFFECTS + CH_VALUES + CH_TRIGGERS)) - {"te_io_ch_lead"}
        forget = block(CH_EFFECTS, "te_io_ch_forget")
        for name in kept:
            self.assertIn(f"N = {name} }}", forget)

    def test_the_census_marks_catholic_countries_too(self):
        """One that gives up the faith keeps its Standing and pays for its concordat; and every flock is counted."""
        census = flat(block(CH_EFFECTS, "te_io_ch_census"))
        self.assertIn("if = { limit = { te_io_ch_minority = yes } set_variable = { name = te_io_ch_mn value = 1 } }", census)
        self.assertIn("OR = { te_io_ch_faithful = yes has_variable = te_io_ch_mn } } set_variable = { name = te_io_ch_n", census)

    def test_it_is_sized_where_root_is_the_country(self):
        """add_modifier reads its multiplier against ROOT."""
        callers = {m.group(1) for m in re.finditer(r"^(\w+) = \{(?:(?!^\}).)*?te_io_ch_refresh = yes", CH_EFFECTS, re.M | re.S)}
        self.assertEqual(callers, {"te_io_ch_country_month"})
        self.assertIn("te_io_ch_country_month = yes", block(EVENTS, "te_io_events.7"))
        self.assertIn("te_io_ch_refresh = yes", block(EVENTS, "te_io_events.8"))
        self.assertNotIn("te_io_ch_refresh", CH_SGUIS)
        self.assertNotIn("te_io_ch_country_month", CH_EFFECTS.replace("te_io_ch_country_month = {", ""))

    def test_the_rule_switched_off_leaves_nothing(self):
        self.assertIn("te_io_ch_teardown = yes", block(EFFECTS, "te_io_teardown"))
        down = block(CH_EFFECTS, "te_io_ch_teardown")
        for name in ("te_io_ch_forget = yes", "remove_global_variable = te_io_church", "remove_global_variable = te_io_ch_lead"):
            self.assertIn(name, down)


class FiguresTest(unittest.TestCase):
    def figure(self, part, field):
        return float(re.search(rf"{field} = (-?[\d.]+)", block(MODIFIERS, f"te_io_mod_{part}")).group(1))

    def test_the_texts_figures_are_the_modifiers(self):
        legit, devout = "country_legitimacy_base_add", "interest_group_ig_devout_approval_add"
        self.assertEqual((self.figure("grace", legit), self.figure("grace", devout)), (5, 3))
        self.assertEqual((self.figure("gall", legit), self.figure("gall", devout)), (-5, -3))
        self.assertIn("up to #positive_value +5#! and #positive_value +3#! at 100", LOC["te_io_gives_5"])
        self.assertIn("down to #negative_value -5#! and #negative_value -3#! at 0", LOC["te_io_gives_5"])
        self.assertIn("multiply = 5", block(CH_VALUES, "te_io_ch_show_legit"))
        self.assertIn("multiply = 3", block(CH_VALUES, "te_io_ch_show_devout"))
        self.assertEqual(self.figure("pact", "country_authority_cost_add"), 50)
        for name, first, council in (("cost", 50, 10), ("gain", 10, 5)):
            self.assertEqual(re.findall(r"value = (\d+)", block(CH_VALUES, f"te_io_ch_pact_{name}")), [str(first), str(council)])
            self.assertIn(f"ScriptValue('te_io_ch_pact_{name}')", LOC["te_io_ch_btn_sign_tt"])
        self.assertIn("divide = 50", block(CH_VALUES, "te_io_ch_pact_share"))
        self.assertEqual(self.figure("gift", "country_expenses_add"), 1)
        self.assertEqual(self.figure("xfth", "country_prestige_mult"), -0.05)
        self.assertEqual(self.figure("xfth", "country_war_support_battles_decrease_mult"), 0.2)
        for key in ("te_io_acts_5", "te_io_btn_act_tt"):
            self.assertRegex(LOC[key], r"5%#!.*\[concept_prestige\]")
            self.assertIn("20%#! more [concept_war_support]", LOC[key])

    def test_what_a_broken_concordat_costs(self):
        self.assertIn("te_io_ch_blame = { V = 20 }", block(CH_EFFECTS, "te_io_ch_country_month"))
        self.assertIn("te_io_ch_blame = { V = 15 }", block(CH_EFFECTS, "te_io_ch_renounce"))
        self.assertRegex(LOC["te_io_ch_btn_sign_tt"], r"20#! Standing\..* within ten years costs #negative_value 15#!")
        self.assertIn("#negative_value 15#!", LOC["te_io_ch_end_bound"])
        self.assertIn("#negative_value 20#!", LOC["notification_te_io_msg_concordat_desc"])
        self.assertIn("add = 10", block(CH_VALUES, "te_io_ch_co_left"))
        self.assertIn("add = -0.25", block(CH_EFFECTS, "te_io_ch_country_month"))
        self.assertIn("fading by 3 a year", LOC["te_io_our_chblame"])

    def test_a_council_frees_the_concordat_from_the_two_laws(self):
        """Nothing in ordinary play holds one yet: a later start calls the effect."""
        keeps = flat(block(CH_TRIGGERS, "te_io_ch_keeps"))
        before, after = keeps.split("AND = {")[1:]
        self.assertIn("NOT = { has_global_variable = te_io_ch_council }", before)
        for law in ("law_state_religion", "law_religious_schools"):
            self.assertIn(law, before)
            self.assertNotIn(law, after)
        self.assertIn("NOT = { has_law_or_variant = law_type:law_state_atheism }", after)
        self.assertIn("name = te_io_ch_council", block(CH_EFFECTS, "te_io_ch_hold_council"))
        for name, law, free in (("vow", "vow_law", "vow_free"), ("breach", "breach_law", "breach_free"),
                                ("broke", "broke_law", "broke_free"), ("need_law", "need_law_two", "need_law_free")):
            body = flat(block(CUSTOM, f"te_io_ch_{name}_t"))
            self.assertRegex(body, rf"has_global_variable = te_io_ch_council \}} localization_key = te_io_ch_{free} .*te_io_ch_{law}")
            self.assertTrue(LOC[f"te_io_ch_{law}"] and LOC[f"te_io_ch_{free}"])

    def test_grace_and_gall_are_1_at_the_ends_and_never_both(self):
        def tenths(st):
            return (round((st - 50) / 5) / 10 if st > 50 else 0, round((50 - st) / 5) / 10 if st < 50 else 0)

        self.assertEqual([tenths(s) for s in (0, 50, 75, 100)], [(0, 1), (0, 0), (0.5, 0), (1, 0)])
        for name in ("te_io_ch_grace", "te_io_ch_gall"):
            self.assertIn("divide = 5 round = yes divide = 10", flat(block(CH_VALUES, name)))


class ButtonsTest(unittest.TestCase):
    def test_every_button_is_answered(self):
        sent = {int(n) for n in re.findall(r"'te_io_cho', MakeScopeValue\( '\(CFixedPoint\)(\d)'", GUI)}
        self.assertEqual(sent, {1, 2, 3, 4})
        body = block(CH_SGUIS, "te_io_ch_sgui")
        for op in (1, 2, 3):
            self.assertIn(f"scope:te_io_cho = {op}", body)
            self.assertIn(f"scope:te_io_cho ?= {op}", body)
        self.assertIn("ai_is_valid = { always = no }", body)

    def test_every_refusal_and_pick_has_words(self):
        for key in re.findall(r"text = (te_io_\w+)", CH_TRIGGERS):
            self.assertIn(key, LOC)

    def test_the_rules_are_hidden_on_its_page(self):
        page = GUI[GUI.index("type te_io_org_page ="):GUI.index("type te_io_found_page =")]
        # The strength and the two of the rules; since 2027-01-01 also the facts without the Church's hover and the Wants to Stay head.
        self.assertEqual(page.count("ScriptValue('te_io_is_faith'), '(CFixedPoint)0'"), 5)
        self.assertEqual(page.count("ScriptValue('te_io_is_faith'), '(CFixedPoint)1'"), 13)  # two more since 2027-01-01: the facts with their hover, and the Standing head  # three here, five of test_te_io_pope.py, three of test_te_io_questions.py


class MovementsTest(unittest.TestCase):
    NAME = "movement_radicalism_poor_papal_relations"

    def test_vanillas_reading_is_kept_for_who_has_no_standing(self):
        """Vanilla's value restated: this fails when a patch changes it, and the copy needs the same change."""
        vanilla = json.loads(read("vanilla_parsed/common/script_values.json"))[self.NAME][1]
        self.assertEqual(vanilla["value"], ["=", "0"])

        def written(node):
            if isinstance(node, dict):
                return " ".join(f"{k} {op} {written(v)}" for k, (op, v) in node.items())
            return node

        def braces(text):
            return re.sub(r"[{}\s]+", " ", text).strip()

        own = block(MOVEMENTS, self.NAME)
        self.assertIn(braces(written(vanilla["if"][1])), braces(own.replace("NOT = { owner ?= { has_variable = te_io_ch_st } }", "", 1)))

    def test_the_hovers_figure_is_the_values(self):
        """A quarter at 0, nothing at 50, a quarter off at 100."""
        self.assertEqual(len(re.findall(r"divide = 100\s+multiply = 0\.5", MOVEMENTS)), 2)
        self.assertIn("multiply = 0.5", block(CH_VALUES, "te_io_ch_show_radical"))
        for key in re.findall(r'desc = "(TE_\w+)"', MOVEMENTS):
            self.assertIn(key, LOC)

    def test_the_file_sorts_after_vanillas(self):
        self.assertTrue((ROOT / "common/script_values/zz_te_io_church_movements.txt").exists())


if __name__ == "__main__":
    unittest.main()
