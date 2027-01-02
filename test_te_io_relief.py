"""The Red Cross: an international organization with purpose 7 (docs/systems/mod_systems/red_cross.md)."""

import re
import unittest

from test_te_io_league import CUSTOM, GUI, IO_EFFECTS, IO_TRIGGERS, LOC, MODIFIERS, SGUIS, block, code, flat

TRIGGERS = code("common/scripted_triggers/te_io_relief_triggers.txt")
VALUES = code("common/script_values/te_io_relief_values.txt")
EFFECTS = code("common/scripted_effects/te_io_relief_effects.txt")
OWN_SGUIS = code("common/scripted_guis/te_io_relief_sguis.txt")
EVENTS = code("events/te_io_events.txt")
IO_VALUES = code("common/script_values/te_io_values.txt")
AIR_VALUES = code("common/script_values/te_air_war_values.txt")
AIR_EFFECTS = code("common/scripted_effects/te_air_war_effects.txt")

PARTS = ("rcw", "rcp", "rch", "rcd", "rcg", "rcf", "rcs", "rct", "rce1", "rce2", "rce3")
KEPT = {"traditional_rules_of_war": 1, "war_crimes_forbidden": 2, "humanitarian_regulations": 3, "limited_war": 3}


def number(name):
    return float(re.search(rf"^{name} = ([\d.]+)", VALUES, re.M).group(1))


def figure(modifier, field):
    return float(re.search(rf"\b{field} = (-?[\d.]+)", block(MODIFIERS, modifier)).group(1))


class SeatTest(unittest.TestCase):
    def test_multipliers_and_calls_match_the_modifiers(self):
        zero, put = block(EFFECTS, "te_io_rc_zero"), block(EFFECTS, "te_io_rc_put")
        for part in PARTS:
            with self.subTest(part=part):
                block(MODIFIERS, f"te_io_mod_{part}")
                self.assertIn(f"te_io_mult_{part} = {{ value = var:te_io_v_{part} }}", VALUES)
                self.assertIn(f"set_variable = {{ name = te_io_v_{part} value = 0 }}", zero)
                self.assertIn(f"te_io_apply = {{ N = {part} }}", put)
                self.assertIn(f"te_io_mod_{part}", LOC)
        refresh = block(IO_EFFECTS, "te_io_refresh")
        for call in ("te_io_rc_zero", "te_io_rc_seat", "te_io_rc_put"):
            self.assertIn(f"{call} = yes", refresh)

    def test_there_is_one_and_it_stands_alone(self):
        self.assertIn("limit = { var:te_io_pk = 7 } te_io_rc_absent = yes", flat(block(IO_TRIGGERS, "te_io_pick_open")))
        pick = block(EFFECTS, "te_io_rc_pick")
        for k in (1, 2, 3, 4, 6):
            self.assertIn(f"te_io_var_forget = {{ N = te_io_pk_{k} }}", pick)
        self.assertIn("te_io_rc_unpick = yes", SGUIS)
        self.assertIn("te_io_btn_relief = yes", block(SGUIS, "te_io_found_sgui"))

    def test_rivals_and_enemies_sit_side_by_side(self):
        for trigger in ("te_io_embargo_on", "te_io_embargoed"):
            self.assertIn("scope:te_io_o = { te_io_heeds_embargoes = yes }", block(IO_TRIGGERS, trigger))
        self.assertIn("te_io_is_relief = no", block(IO_TRIGGERS, "te_io_heeds_embargoes"))
        self.assertIn("te_io_is_relief = no", block(IO_VALUES, "te_io_why_war"))
        # A vote on a seat asks how a member fights before it asks whom.
        ties = block(IO_VALUES, "te_io_op_ties")
        self.assertLess(ties.index("te_io_is_relief = yes"), ties.index("any_in_list = { variable = te_io_m has_war_with"))


class ForgivenessTest(unittest.TestCase):
    def test_it_needs_no_open_appeal(self):
        seat = flat(block(EFFECTS, "te_io_rc_seat"))
        self.assertIn("if = { limit = { te_io_brought = no } set_variable = { name = te_io_v_rcf value = te_io_rc_mercy } }", seat)

    def test_double_between_appeals_and_nothing_during_them_earns_nothing(self):
        mercy = flat(block(VALUES, "te_io_rc_mercy"))
        self.assertTrue(mercy.startswith("value = te_io_rc_giving "))    # an AI's cut for debt is in it
        self.assertIn("limit = { has_variable = te_io_rcj te_io_rc_gives = no } max = te_io_rc_record", mercy)
        # Each month of an appeal is noted once the AI has chosen, a month of nothing too.
        send = flat(block(EFFECTS, "te_io_rc_send"))
        self.assertLess(send.index("te_io_rc_ai_gives = yes"), send.index("te_io_rc_note = yes"))
        self.assertIn("limit = { te_io_brought = no NOT = { this = scope:te_io_rc_to } } te_io_rc_note = yes", send)
        # A new appeal starts a new record, before its first month is noted.
        appeal, gone = flat(block(EFFECTS, "te_io_rc_appeal")), block(EFFECTS, "te_io_rc_teardown")
        for part in ("rcq", "rcj"):
            self.assertLess(appeal.index(f"te_io_var_forget = {{ N = te_io_{part} }}"), appeal.index("te_io_rc_send = yes"))
            self.assertIn(f"te_io_var_forget = {{ N = te_io_{part} }}", gone)

    def test_the_words_give_the_real_figures(self):
        unit = figure("te_io_mod_rcf", "country_infamy_decay_mult") * 100
        self.assertIn("limit = { te_io_rc_level <= 0 } multiply = 0.5", flat(block(VALUES, "te_io_rc_mercy")))
        self.assertIn(f"multiply = {unit:g}", block(VALUES, "te_io_rc_show_mercy"))
        for button, times in (("share", 1), ("double", 2)):
            full = unit * times
            self.assertIn(f"decays #positive_value {full:g}%#! faster, or #positive_value {full / 2:g}%#! under", LOC[f"te_io_rc_btn_{button}_tt"])
            self.assertIn(f"{full:g}%#!", LOC["te_io_gives_7"])


class ConventionTest(unittest.TestCase):
    def test_each_law_keeps_what_the_page_says(self):
        level = flat(block(VALUES, "te_io_rc_level"))
        self.assertTrue(level.startswith("value = 1 "))
        self.assertIn("law_type:law_total_war } value = 0", level)
        self.assertIn("law_type:law_war_crimes_forbidden } value = 2", level)
        for law, kept in KEPT.items():
            self.assertIn(f"'law_{law}'", LOC["te_io_rc_convs_tt"])
            if kept == 3:
                self.assertIn(f"law_type:law_{law}", level.split("value = 2")[1])

    def test_pressure_is_for_the_laws_that_keep_the_convention(self):
        types = code("common/modifier_type_definitions/mod_entity_modifier_types.txt")
        for n in (1, 2, 3):
            laws = set(re.findall(r"chance_law_(\w+)_add = 0\.1\b", block(MODIFIERS, f"te_io_mod_rce{n}")))
            self.assertEqual(laws, {law for law, kept in KEPT.items() if kept >= n})
        for law in KEPT:
            name = f"country_enactment_success_chance_law_{law}_add"
            self.assertIn(f"{name} = {{", types)
            self.assertIn(name, LOC)
            self.assertIn(f"{name}_desc", LOC)

    def test_the_motion_is_wired(self):
        self.assertIn("te_io_motion = { M = 10 }", block(EFFECTS, "te_io_rc_move"))
        self.assertIn("var:te_io_mt = 10", block(IO_TRIGGERS, "te_io_about_itself"))
        self.assertIn("limit = { var:te_io_mt = 10 } te_io_rc_adopt = yes", flat(block(IO_EFFECTS, "te_io_motion_close")))
        for value in ("te_io_op_rel", "te_io_op_need"):
            self.assertIn("var:te_io_mt = 10", block(IO_VALUES, value))
        self.assertIn("var:te_io_mt <= 9", block(IO_VALUES, "te_io_op_base"))
        for n in (2, 3):
            self.assertEqual(CUSTOM.count(f"localization_key = te_io_conv_{n}_s"), 3)
            self.assertIn(f"te_io_rc_adopt_one = {{ S = {n} }}", EFFECTS)


class AppealTest(unittest.TestCase):
    def test_a_sized_modifier_waits_for_the_countrys_own_event(self):
        self.assertIn("te_io_rc_feel = yes", block(EVENTS, "te_io_events.10"))
        self.assertNotIn("te_io_rc_feel = yes", EFFECTS + IO_EFFECTS)

    def test_the_reliefs_size_is_on_the_state_it_is_read_on(self):
        """In game (2026-12-31) the size came out as none: inside a state it is read on the state, not on ROOT."""
        feel = flat(block(EFFECTS, "te_io_rc_feel"))
        put = feel.index("set_variable = { name = te_io_v_rcm value = owner.var:te_io_v_rcm }")
        self.assertLess(put, feel.index("add_modifier = { name = te_io_rc_relief"))
        gone = flat(block(EFFECTS, "te_io_rc_unfeel"))
        self.assertLess(gone.index("remove_modifier = te_io_rc_relief"), gone.index("remove_variable = te_io_v_rcm"))

    def test_every_cause_has_a_test_and_a_word(self):
        for n in range(1, 6):
            block(TRIGGERS, f"te_io_rc_struck_{n}")
            self.assertIn(f"te_io_rc_struck_{n} = yes", block(TRIGGERS, "te_io_rc_struck"))
            self.assertIn(f"te_io_rc_kind_{n}", LOC)
            if n > 1:  # famine is what is left
                self.assertIn(f"te_io_rc_kind = {{ K = {n} }}", block(EFFECTS, "te_io_rc_appeal"))

    def test_an_end_leaves_nothing_behind(self):
        gone = block(EFFECTS, "te_io_rc_close")
        for part in ("rca", "rct", "rck", "rcn", "rcw", "rcm"):
            self.assertIn(f"te_io_var_forget = {{ N = te_io_{part} }}", gone)
        self.assertIn("te_io_rc_unfeel = yes", gone)
        self.assertIn("te_io_rc_unfeel = yes", block(EFFECTS, "te_io_rc_teardown"))
        self.assertIn("te_io_rc_teardown = yes", block(IO_EFFECTS, "te_io_teardown"))

    def test_an_ai_gives_by_its_debt_and_not_its_gold(self):
        self.assertIn("value = var:te_io_rcl } if = { limit = { is_player = no } multiply = te_io_sa_means }", flat(block(VALUES, "te_io_rc_giving")))
        need = block(IO_VALUES, "te_io_op_cost")    # a league's campaign
        self.assertIn("value = te_io_sa_means subtract = 1 multiply = 60", flat(need))
        self.assertNotIn("gold_reserves", EFFECTS + VALUES + need)

    def test_an_ai_looks_again_each_month_at_whom_it_helps(self):
        send = block(EFFECTS, "te_io_rc_send")
        self.assertLess(send.index("te_io_rc_ai_gives = yes"), send.index("name = te_io_rcm"))

    def test_the_page_asks_nothing_of_who_pays_nothing(self):
        self.assertIn("te_io_rc_asked_now = yes", block(VALUES, "te_io_rc_share_now"))
        # The sentence on what we give is gone: the pressed button says it, so the value behind it has the seat test.
        self.assertIn("limit = { te_io_rc_own_seat_now = yes }", flat(block(VALUES, "te_io_rc_giving_pressed")))
        gui = code("gui/te_organizations.gui")
        self.assertEqual(gui.count("ScriptValue('te_io_rc_giving_pressed')"), 3)
        self.assertNotIn("ScriptValue('te_io_rc_giving')", gui)

    def test_the_share_and_the_need_add_up(self):
        """A flood of a million among half a billion is met in full by a fifth of the cap; a famine of 100 million isn't."""
        def met(struck, members=500e6, level=1):
            asked = struck * number("te_io_rc_need") / members
            return min(1, level * min(asked, number("te_io_rc_most")) / asked)
        self.assertEqual(met(1e6), 1)
        self.assertEqual(met(5e6), 1)
        self.assertAlmostEqual(met(100e6), 0.05)
        self.assertAlmostEqual(met(100e6, level=2), 0.1)


class WordsTest(unittest.TestCase):
    def test_the_words_give_the_real_figures(self):
        self.assertIn(f"{number('te_io_rc_most') / 10:g}%", LOC["te_io_seat_7"])
        line, convs = LOC["te_io_rc_line_tt"], LOC["te_io_rc_convs_tt"]
        self.assertIn(f"up to #positive_value {-figure('te_io_rc_relief', 'state_mortality_mult') * 100:g}%#!", line)
        self.assertIn(f"multiply = {-figure('te_io_rc_relief', 'state_mortality_mult') * 100:g}\n", block(VALUES, "te_io_rc_show_deaths"))
        self.assertIn(f"+{figure('te_io_mod_rch', 'country_prestige_add'):g}#!", line)
        self.assertEqual((number("te_io_rc_months"), number("te_io_rc_gap"), number("te_io_rc_grace")), (12, 6, 5))
        self.assertIn("days = 1095", EFFECTS)
        self.assertIn(f"costs it #negative_value {-figure('te_io_mod_rcs', 'country_prestige_mult') * 100:g}%", convs)
        self.assertIn(f"+{figure('te_io_mod_rct', 'country_infamy_generation_mult') * 100:g}%", convs)
        self.assertIn(f"+{(number('te_io_rc_bombs') - 1) * 100:g}%", convs)
        for button, times in (("share", 1), ("double", 2)):
            self.assertIn(f"+{figure('te_io_mod_rcg', 'country_prestige_mult') * 100 * times:g}%", LOC[f"te_io_rc_btn_{button}_tt"])
        self.assertAlmostEqual(figure("te_io_mod_rcw", "unit_recovery_rate_add") * 100, 3)
        self.assertAlmostEqual(figure("te_io_mod_rcp", "country_war_support_battles_decrease_mult") * 100, -10)
        self.assertIn("10%#! less war support", LOC["te_io_gives_7"])

    def test_a_member_pays_for_bombing_cities(self):
        self.assertIn("limit = { te_io_rc_member = yes } multiply = te_io_rc_bombs", flat(block(AIR_VALUES, "te_aw_cities_infamy")))
        self.assertIn("te_io_rc_accuse = yes", block(AIR_EFFECTS, "te_aw_raid"))

    def test_the_buttons_are_answered(self):
        sent = {int(n) for n in re.findall(r"'te_io_rco', MakeScopeValue\( '\(CFixedPoint\)(\d)'", GUI)}
        self.assertEqual(sent, {1, 2, 3, 4})
        self.assertIn("scope:te_io_rco = 4", OWN_SGUIS)
        for name in ("none", "share", "double", "move"):
            self.assertIn(f"te_io_rc_btn_{name}_tt", LOC)


if __name__ == "__main__":
    unittest.main()
