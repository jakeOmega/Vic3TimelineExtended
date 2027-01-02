"""Cease-fire lines and divided countries (docs/systems/mod_systems/cease_fire_lines.md).

Holds the parts a mistake would hide: the switch and every way in, the record both countries carry, one refresh site
for the modifiers, the order in which an armistice ends a war, and the text's figures against the script's.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _raw(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def _read(rel):
    return re.sub(r"#.*", "", _raw(rel))


def _block(text, name):
    m = re.search(rf"^{re.escape(name)}\s*=\s*\{{", text, re.M)
    if not m:
        raise AssertionError(f"{name} not found")
    depth = 0
    for i in range(m.end() - 1, len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[m.start():i + 1]
    raise AssertionError(f"{name} is unbalanced")


TRIGGERS = _read("common/scripted_triggers/te_cease_fire_triggers.txt")
EFFECTS = _read("common/scripted_effects/te_cease_fire_effects.txt")
VALUES = _read("common/script_values/te_cease_fire_values.txt")
MODIFIERS = _read("common/static_modifiers/te_cease_fire_modifiers.txt")
BUTTONS = _read("common/scripted_buttons/te_cease_fire_buttons.txt")
ENTRY = _read("common/journal_entries/je_te_cease_fire.txt")
EVENTS = _read("events/te_cease_fire_events.txt")
ACTION = _read("common/diplomatic_actions/te_cease_fire_actions.txt")
LOC = {}
for _file in sorted((ROOT / "localization/english").glob("te_*_l_english.yml")):
    LOC.update(re.findall(r'^ (\S+?):\d* "(.*)"', _file.read_text(encoding="utf-8-sig"), re.M))


def _value(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)\s*$", VALUES, re.M)[1])


class SwitchTests(unittest.TestCase):
    def test_every_way_in_reads_the_switch(self):
        self.assertIn("te_cease_fire_on = yes", _block(ACTION, "te_cfl_armistice_action").split("possible = {")[0])
        self.assertIn("te_cease_fire_on = yes", _block(EFFECTS, "te_cfl_stop_war"))
        self.assertIn("te_cease_fire_on = yes", _block(TRIGGERS, "te_cfl_stands"))

    def test_off_ends_a_running_line(self):
        month = _block(EFFECTS, "te_cfl_month")
        self.assertLess(month.index("te_cfl_stands = no"), month.index("te_cfl_step = yes"))
        self.assertIn("te_cfl_stands = no", _block(ENTRY, "je_te_cease_fire_line"))

    def test_the_pulse_costs_a_country_without_a_line_one_test(self):
        pulse = _read("common/on_actions/te_cease_fire_on_actions.txt")
        self.assertRegex(pulse, r"limit = \{ has_variable = te_cfl_other \}\s*te_cfl_month = yes")

    def test_no_visible_event_fires_without_a_line(self):
        for n in (1, 2, 3, 5, 7, 10):
            with self.subTest(event=n):
                self.assertIn("te_cfl_stands = yes", _block(EVENTS, f"te_cfl.{n}"))


class RecordTests(unittest.TestCase):
    TIMED_WHILE_SIGNING = {"te_cfl_moved", "te_cfl_to", "te_cfl_bill", "te_cfl_pending", "te_cfl_cede",
                           "te_cfl_held", "te_cfl_set_up", "te_cfl_mixed", "te_cfl_entry_added",
                           "te_cfl_refund", "te_cfl_paid", "te_cfl_took"}

    def test_clear_removes_every_variable_of_a_line(self):
        written = set()
        for text in (EFFECTS, BUTTONS, EVENTS):
            written |= set(re.findall(r"set_variable = \{ name = (te_cfl_\w+)", text))
            written |= set(re.findall(r"set_variable = (te_cfl_\w+)", text))
        cleared = set(re.findall(r"remove_variable = (te_cfl_\w+)", _block(EFFECTS, "te_cfl_clear")))
        self.assertEqual(written - cleared - self.TIMED_WHILE_SIGNING, set())
        self.assertIn("te_cfl_held", cleared)
        self.assertIn("te_cfl_mixed", cleared)

    def test_a_shift_and_a_step_write_both_sides(self):
        self.assertIn("te_cfl_mirror_tension = yes", _block(EFFECTS, "te_cfl_shift"))
        step = _block(EFFECTS, "te_cfl_step")
        other = step[step.index("scope:te_cfl_y = {"):]
        for name in ("te_cfl_tension", "te_cfl_months", "te_cfl_quiet"):
            self.assertIn(f"name = {name} value = scope:te_cfl_x.var:{name}", other)

    def test_a_civil_wars_winner_is_repaired_before_the_uprisings(self):
        won = _block(_read("common/on_actions/te_civil_war_on_actions.txt"), "te_civil_war_on_won")
        self.assertIn("te_cfl_repair_after_civil_war = yes", won)
        repair = _block(EFFECTS, "te_cfl_repair_after_civil_war")
        for name in ("te_cfl_gap", "te_cfl_fresh", "te_cfl_asked", "te_cfl_posture_lock"):
            self.assertIn(f"remove_variable = {name}\n", repair)


class ArmisticeTests(unittest.TestCase):
    def test_the_land_is_marked_before_the_war_ends(self):
        stop = _block(EFFECTS, "te_cfl_sign")
        self.assertLess(stop.rindex("te_cfl_keep_marks = {"), stop.index("end_play = yes"))
        self.assertLess(stop.index("end_play = yes"), stop.index("te_cfl.91"))

    def test_a_capital_never_changes_hands(self):
        self.assertIn("is_capital = no", _block(TRIGGERS, "te_cfl_state_would_go"))
        self.assertIn("is_capital = no", _block(TRIGGERS, "te_cfl_holds_land_of"))

    def test_only_the_two_signers_trade_land(self):
        """An ally was never asked, so nothing of its own may change hands."""
        signing = EFFECTS[:EFFECTS.index("te_cfl_draw_line = {")]
        for name in re.findall(r"^(te_cfl_\w+) = \{", signing, re.M):
            if "te_cfl_to" in _block(EFFECTS, name):
                self.assertNotIn("every_country", _block(EFFECTS, name), name)
        self.assertRegex(signing, r"te_cfl_mark_land = \{ OWNER = scope:te_cfl_a HOLDER = scope:te_cfl_b \}")
        self.assertRegex(signing, r"te_cfl_mark_land = \{ OWNER = scope:te_cfl_b HOLDER = scope:te_cfl_a \}")

    def test_a_un_order_gives_the_land_back(self):
        self.assertIn("te_cfl_ordered_out_of", _block(TRIGGERS, "te_cfl_state_would_go"))
        ordered = _block(TRIGGERS, "te_cfl_ordered_out_of")
        self.assertIn("var:un_cf_victim ?= $VICTIM$", ordered)
        # and what it took from another defender in that war, which the UN's own test doesn't see
        self.assertIn("is_on_defending_side = $VICTIM$", ordered)

    def test_what_is_shown_weighed_and_moved_is_one_test(self):
        for text, name in ((EFFECTS, "te_cfl_mark_land"), (EFFECTS, "te_cfl_show_trade"),
                           (VALUES, "te_cfl_people_lost"), (VALUES, "te_cfl_sign_infamy")):
            self.assertIn("te_cfl_state_would_go", _block(text, name))

    def test_allies_get_a_truce(self):
        stop = _block(EFFECTS, "te_cfl_sign")
        self.assertLess(stop.rindex("te_cfl_note_foes"), stop.index("end_play = yes"))
        self.assertIn("te_cfl_truce_for_all = yes", _block(EFFECTS, "te_cfl_draw_line"))

    def test_a_world_war_ends_only_through_its_own_peace(self):
        """Asked when the offer is made and again when it is signed: a power can be drawn in between."""
        possible = ACTION[ACTION.index("possible = {"):ACTION.index("accept_effect = {")]
        self.assertIn("te_cfl_is_world_war = yes", possible)
        self.assertIn("te_cfl_is_world_war = no", _block(EFFECTS, "te_cfl_stop_war"))
        # a belligerent that is no longer a great power has only the mark of its side
        war = _block(TRIGGERS, "te_cfl_is_world_war")
        self.assertIn("LATCH = ww_fought_as_defender", war)
        self.assertIn("LATCH = ww_fought_as_aggressor", war)

    def test_who_must_agree(self):
        ally = _block(TRIGGERS, "te_cfl_must_agree")
        self.assertIn("country_rank >= $SIGNER$.country_rank", ally)
        self.assertIn("is_holder_of_wargoal_in_war = scope:te_cfl_t_ally", ally)
        # its overlord, whoever has the larger army, and an equal that holds land of the enemy (edge cases, 2027-01-01)
        self.assertIn("$SIGNER$ = { is_subject_of = scope:te_cfl_t_ally }", ally)
        self.assertIn("army_power_projection > $SIGNER$.army_power_projection", ally)
        self.assertIn("any_scope_state = { controller ?= scope:te_cfl_t_ally }", ally)
        # an overlord speaks for its subjects: fourteen British colonies had a veto in the test game
        self.assertIn("overlord = { NOT = { has_war_with = $ENEMY$ } }", ally)
        for text, name in ((TRIGGERS, "te_cfl_waits_for_ally"), (EFFECTS, "te_cfl_stop_war")):
            block = _block(text, name)
            self.assertIn("{ SIGNER = scope:te_cfl_a ENEMY = scope:te_cfl_b }", block)
            self.assertIn("{ SIGNER = scope:te_cfl_b ENEMY = scope:te_cfl_a }", block)
        self.assertIn("te_cfl.13 popup = yes", _block(EFFECTS, "te_cfl_ask_side"))

    def test_no_veto_against_a_un_order(self):
        """Also one that comes while an ally thinks it over, or after an ally refused."""
        for name in ("te_cfl_waits_for_ally", "te_cfl_still_asked", "te_cfl_ally_in_the_way"):
            self.assertIn("NOT = { te_cfl_un_orders_it", _block(TRIGGERS, name))
        possible = ACTION[ACTION.index("te_cfl_need_no_veto_tt"):ACTION.index("accept_effect = {")]
        self.assertIn("te_cfl_un_orders_it", possible)

    def test_an_ally_that_is_gone_holds_nothing_up(self):
        """Who must agree is asked again each time the armistice looks for a signature."""
        self.assertIn("te_cfl_must_agree", _block(TRIGGERS, "te_cfl_holds_out"))
        for name in ("te_cfl_waits_for_ally", "te_cfl_still_asked"):
            self.assertIn("te_cfl_holds_out", _block(TRIGGERS, name))
        stop = _block(EFFECTS, "te_cfl_stop_war")
        self.assertLess(stop.index("te_cfl_waits_for_ally = yes"), stop.index("te_cfl_sign = yes"))

    def test_the_land_is_what_the_two_agreed_on(self):
        """Marked when the offer is taken, so a signer gains nothing by advancing while an ally thinks it over."""
        begin = _block(EFFECTS, "te_cfl_begin_signing")
        self.assertEqual(begin.count("te_cfl_mark_land = {"), 2)
        self.assertLess(begin.index("te_cfl_drop_marks = yes"), begin.index("te_cfl_mark_land = {"))
        self.assertNotIn("te_cfl_mark_land", _block(EFFECTS, "te_cfl_sign"))
        self.assertNotIn("set_variable = { name = te_cfl_to", _block(EFFECTS, "te_cfl_keep_marks"))

    def test_the_offer_outlives_the_question(self):
        """A month to answer, and the signers' own record has to be there when the answer comes."""
        months = int(re.search(r"duration = (\d+)", _block(EVENTS, "te_cfl.13"))[1])
        days = [int(d) for d in re.findall(r"name = te_cfl_pending value = \S+ days = (\d+)", ACTION)]
        self.assertEqual(len(days), 2)
        self.assertGreaterEqual(min(days), 31 * months + 7)
        marks = int(re.search(r"name = te_cfl_to value = \S+ days = (\d+)", EFFECTS)[1])
        self.assertGreater(marks, max(days) + 5)
        refuse = EVENTS[EVENTS.index("name = te_cfl.13.b"):]
        self.assertIn("default_option = yes", refuse[:60])

    def test_every_way_out_frees_both_signers(self):
        lapse = _block(EFFECTS, "te_cfl_offer_lapses")
        self.assertEqual(lapse.count("remove_variable = te_cfl_pending"), 2)
        self.assertIn("te_cfl_drop_marks = yes", lapse)
        self.assertEqual(_block(EFFECTS, "te_cfl_stop_war").count("te_cfl_offer_lapses = yes"), 3)
        self.assertIn("te_cfl_offer_lapses = yes", _block(EFFECTS, "te_cfl_ally_refuses"))

    def test_a_long_war_alone_wins_no_ally(self):
        self.assertNotIn("te_cfl_w_year", _block(VALUES, "te_cfl_ally_wish"))
        # a goal nobody has marched on reads as stalled from the first month
        self.assertRegex(_block(VALUES, "te_cfl_ally_wish"),
                         r"te_cfl_war_stalled = \{ OTHER = scope:te_cfl_enemy \}\s*"
                         r"te_cfl_war_lasts = \{ OTHER = scope:te_cfl_enemy MONTHS = te_cfl_goal_months \}")

    def test_the_tension_s_terms_add_up_on_screen(self):
        """A figure on screen is cut off, not rounded, so each term is a whole number; and a rise is bad, so red."""
        terms = re.findall(r"add = (te_cfl_t_\w+)", _block(VALUES, "te_cfl_target"))
        text = LOC["je_te_cease_fire_line_terms"]
        for name in ["te_cfl_t_base", *terms]:
            self.assertIn(f"ScriptValue('{name}')|=-0]", text)
        for name in terms:
            body = _block(VALUES, name)
            if "divide = " in body:
                self.assertRegex(body, r"divide = -\d+\s*round = yes", name)

    def test_the_months_are_read_guarded(self):
        """The entry's buttons are weighed once more after a line has ended (two errors in the test game)."""
        guard = _block(VALUES, "te_cfl_months_now")
        self.assertIn("limit = { has_variable = te_cfl_months }", guard)
        for text in (TRIGGERS, EFFECTS, EVENTS, BUTTONS, VALUES.replace(guard, "")):
            self.assertNotRegex(re.sub(r"scope:te_cfl_x\.var:te_cfl_months", "", text), r"var:te_cfl_months\b")

    def test_an_accepted_offer_asks_again_whether_it_stands(self):
        """An answer can come three months after the question."""
        for n in (1, 2, 3, 7, 10, 12):
            with self.subTest(event=n):
                self.assertIn("te_cfl_lapsed_tt", _block(EVENTS, f"te_cfl.{n}"))

    def test_nobody_breaks_an_armistice_before_two_years(self):
        self.assertIn("te_cfl_break_wait", _block(TRIGGERS, "te_cfl_near_war"))
        self.assertIn("te_cfl_break_wait", _block(BUTTONS, "te_cfl_break_button"))

    def test_a_puppet_can_not_open_the_play(self):
        self.assertIn("aggressive_diplomatic_plays_permitted = yes", _block(TRIGGERS, "te_cfl_can_demand"))

    def test_a_late_answer_is_about_the_same_line(self):
        for n in (1, 2, 7, 10):
            with self.subTest(event=n):
                self.assertIn("te_cfl_line_with = { THEM = scope:te_cfl_them }", _block(EVENTS, f"te_cfl.{n}"))

    def test_a_small_puppet_does_not_halve_a_large_conquest(self):
        """The refund goes by the share of the people handed over, read before they go."""
        refund = _block(VALUES, "te_cfl_government_infamy")
        self.assertIn("te_cfl_kin_held", refund)
        self.assertIn("te_cfl_held_people", refund)
        setup = _block(EFFECTS, "te_cfl_set_up_government")
        self.assertLess(setup.index("value = te_cfl_government_infamy"), setup.index("create_dynamic_country = {"))
        self.assertIn("change_infamy = te_cfl_refund_due", setup)
        self.assertIn("remove_variable = te_cfl_refund", setup)

    def test_nothing_is_signed_while_a_play_runs_between_the_two(self):
        self.assertIn("any_diplomatic_play", _block(TRIGGERS, "te_cfl_line_with"))

    def test_the_protector_gets_no_notice_of_its_own_choice(self):
        setup = _block(EFFECTS, "te_cfl_set_up_government")
        self.assertLess(setup.index("te_cfl_shelve = yes"), setup.index("te_cfl_open_line = {"))

    def test_infamy_weighs_no_more_than_the_land_costs(self):
        """A country at 80 infamy that gains nothing has nothing to fear from signing."""
        self.assertRegex(_block(VALUES, "te_cfl_w_infamy"),
                         r"min = \{\s*value = te_cfl_sign_infamy\s*multiply = -1\s*\}")

    def test_the_ai_counts_the_protectors_army(self):
        self.assertIn("overlord.army_power_projection", _block(VALUES, "te_cfl_army_across"))
        needed = _block(VALUES, "te_cfl_ai_army_needed")
        self.assertIn("value = te_cfl_army_across", needed)
        self.assertIn("te_cfl_sworn_to", needed)

    def test_a_broken_line_frees_the_victims_organization(self):
        """An organization asks no member that has a truce with the attacker, so theirs end before the play opens."""
        self.assertIn("NOT = { has_truce_with = scope:te_io_att }",
                      _block(_read("common/scripted_triggers/te_io_triggers.txt"), "te_io_callable"))
        broken = _block(EFFECTS, "te_cfl_break")
        self.assertLess(broken.index("end_truce = scope:te_cfl_x"), broken.index("create_diplomatic_play"))
        self.assertIn("variable = te_io_m", _block(VALUES, "te_cfl_ai_army_needed"))
        for text in (_block(BUTTONS, "te_cfl_break_button"), _block(EVENTS, "te_cfl.3")):
            self.assertIn("te_cfl_break_allies_tt", text)

    def test_no_rising_is_an_interstate_war(self):
        self.assertIn("te_cfl_is_rising = no", _block(TRIGGERS, "te_cfl_is_war_of"))
        rising = _block(TRIGGERS, "te_cfl_is_rising")
        for play in ("dp_revolution", "dp_secession", "dp_independence", "dp_te_independence_war",
                     "dp_unify_russia", "dp_balkan_war",
                     "dp_te_colonial_uprising"):
            self.assertRegex(rising, rf"\b{play}\b")

    def test_another_war_s_goal_keeps_the_land(self):
        """An armistice that moved it would void the goal of a country that isn't asked."""
        self.assertRegex(_block(TRIGGERS, "te_cfl_state_would_go"), r"NOT = \{\s*te_cfl_wanted_by_third = ")
        third = _block(TRIGGERS, "te_cfl_wanted_by_third")
        self.assertIn("NOT = { is_war_participant = $TAKER$ }", third)
        self.assertIn("is_target_of_wargoal", third)

    def test_two_wars_between_the_pair_stop_the_offer(self):
        possible = ACTION[ACTION.index("possible = {"):ACTION.index("accept_effect = {")]
        for text in (possible, _block(EFFECTS, "te_cfl_stop_war")):
            self.assertRegex(text, r"NOT = \{\s*te_cfl_two_wars = ")

    def test_infamy_is_paid_once(self):
        """Noted while the war goal is there, shown and billed by the same test."""
        sign = _block(EFFECTS, "te_cfl_sign")
        self.assertIn("te_cfl_goal_paid_for", _block(EFFECTS, "te_cfl_keep_marks"))
        self.assertLess(sign.rindex("te_cfl_keep_marks"), sign.index("end_play = yes"))
        self.assertRegex(_block(EFFECTS, "te_cfl_take_land"),
                         r"NOT = \{ has_variable = te_cfl_paid \} \}\s*\}\s*change_variable = \{ name = te_cfl_bill")
        self.assertRegex(_block(VALUES, "te_cfl_sign_infamy"), r"NOT = \{\s*te_cfl_goal_paid_for = ")

    def test_a_divided_people_keeps_its_line(self):
        draw = _block(EFFECTS, "te_cfl_draw_line")
        self.assertEqual(draw.count("te_cfl_keeps_older_line"), 2)
        self.assertLess(draw.index("te_cfl_truce_for_all = yes"), draw.index("te_cfl_keeps_older_line"))
        none = _block(EFFECTS, "te_cfl_sign_without_line")
        self.assertNotIn("te_cfl_open_line", none)
        self.assertEqual(none.count("te_cfl_forget_signing"), 2)
        # and the offer says which of the two it is
        show = _block(EFFECTS, "te_cfl_show_line")
        for key in ("te_cfl_line_kept_tt", "te_cfl_line_lost_tt"):
            self.assertIn(key, show)
            self.assertIn(key, LOC)

    def test_a_gift_to_a_subject_ends_no_line(self):
        self.assertEqual(_block(TRIGGERS, "te_cfl_something_left").count("te_cfl_subject_holds_land = yes"), 2)
        self.assertIn("every_subject_or_below", _block(EFFECTS, "te_cfl_clear"))

    def test_a_war_that_ends_a_line_is_announced(self):
        for text in (_block(EFFECTS, "te_cfl_month"), ENTRY):
            self.assertIn("te_cfl_end_fallen_line = yes", text)
        self.assertIn("te_cfl_war_notice", _block(EFFECTS, "te_cfl_end_fallen_line"))

    def test_an_ai_asks_only_an_ai_that_would_agree(self):
        offer = _block(TRIGGERS, "te_cfl_ai_would_offer")
        self.assertEqual(offer.count("te_cfl_ai_wish > 0"), 2)
        self.assertIn("te_cfl_ai_would_offer = yes", ACTION)
        # the wish is read from both chairs, so it names neither
        self.assertNotIn("scope:target_country", _block(VALUES, "te_cfl_ai_wish"))

    def test_a_year_of_deadlock_is_enough_for_little_land_but_never_for_a_quarter_of_the_country(self):
        def wish(years, lost):
            return (_value("te_cfl_w_base") + _value("te_cfl_w_stalemate") + years * _value("te_cfl_w_year")
                    - lost - 2 * max(lost - 10, 0))
        self.assertLessEqual(wish(0, 0), 0)
        self.assertGreater(wish(1, 3), 0)
        self.assertLess(wish(1, 10), 0)
        self.assertGreater(wish(2, 10), 0)
        self.assertLess(wish(4, 25), 0)
        self.assertLess(wish(2, 0) + _value("te_cfl_w_ahead"), 0)

    def test_the_side_that_holds_its_goal_can_call_the_front_dead(self):
        """Its goal is occupied, so has_stalled_wargoal_held_by is false for it, and no armistice came in 24 years."""
        for text in (_block(VALUES, "te_cfl_ai_wish"), ACTION[ACTION.index("accept_score = {"):]):
            self.assertRegex(text, r"OR = \{\s*te_cfl_war_stalled = \{[^}]*\}\s*te_cfl_war_still = \{[^}]*\}\s*\}")
        still = _block(TRIGGERS, "te_cfl_war_still")
        self.assertEqual(still.count("var:te_cfl_still >= te_cfl_still_months"), 2)  # both sides' fronts
        self.assertIn("te_cfl_watch_front = yes", _read("common/on_actions/te_cease_fire_on_actions.txt"))

    def test_the_log_leaves_no_variable(self):
        log = _block(_read("common/scripted_effects/te_cease_fire_log_effects.txt"), "te_cfl_log_wish")
        self.assertEqual(set(re.findall(r"name = (te_cfl_log_\w+)", log)),
                         set(re.findall(r"remove_variable = (te_cfl_log_\w+)", log)))

    def test_every_notice_has_its_texts(self):
        for key in set(re.findall(r"post_notification = (te_cfl_\w+)", EFFECTS)):
            for part in ("name", "desc", "tooltip"):
                self.assertIn(f"notification_{key}_{part}", LOC)

    def test_every_tooltip_has_a_text(self):
        for text in (ACTION, EFFECTS, BUTTONS, EVENTS):
            for key in re.findall(r"(?:custom_tooltip|text) = (te_cfl\w*_tt)\b", text):
                self.assertIn(key, LOC)

    def test_an_armistice_is_no_cheaper_than_a_conquest(self):
        self.assertEqual(_value("te_cfl_infamy_share"), 1)

    def test_the_offer_and_the_answer_weigh_the_same_things(self):
        score = ACTION[ACTION.index("accept_score = {"):]
        wish = _block(VALUES, "te_cfl_ai_wish")
        weights = set(re.findall(r"\bte_cfl_w_\w+", VALUES)) - {"te_cfl_w_ally"}  # an ally that is asked starts from its own
        self.assertEqual(set(re.findall(r"\bte_cfl_w_\w+", score)), weights)
        self.assertEqual(set(re.findall(r"\bte_cfl_w_\w+", wish)), weights)
        self.assertEqual(score.count("te_cfl_w_year"), wish.count("te_cfl_w_year"))

    def test_every_reason_has_a_text(self):
        for key in re.findall(r'desc = "(TE_CFL_\w+)"', ACTION):
            self.assertIn(key, LOC)


class ModifierTests(unittest.TestCase):
    def test_the_monthly_modifiers_have_one_refresh_site(self):
        everything = EFFECTS + BUTTONS + EVENTS
        for name in ("te_cfl_fortified_modifier", "te_cfl_held_land_modifier"):
            self.assertEqual(len(re.findall(rf"add_modifier = \{{ name = {name}\b", everything)), 1)
            self.assertIn(name, _block(EFFECTS, "te_cfl_refresh"))
            self.assertIn(name, _block(EFFECTS, "te_cfl_drop_modifiers"))


class TextTests(unittest.TestCase):
    def _mod(self, block, key):
        return float(re.search(rf"\b{key} = (-?[\d.]+)", _block(MODIFIERS, block))[1])

    def test_figures_typed_in_the_text_are_the_scripts(self):
        fort = LOC["te_cfl_fortify_button_tt"]
        self.assertIn(f"+{self._mod('te_cfl_fortified_modifier', 'battle_defense_owned_province_mult'):.0%}", fort)
        self.assertIn(f"#R {self._mod('te_cfl_fortified_modifier', 'country_authority_cost_add'):.0f}#!", fort)
        keep = LOC["te_cfl.2.a_tt"]
        self.assertIn(f"{-self._mod('te_cfl_held_land_modifier', 'state_tax_collection_mult'):.0%}#! less tax", keep)
        self.assertIn(f"{self._mod('te_cfl_held_land_modifier', 'state_turmoil_effects_mult'):.0%}#! worse", keep)
        self.assertEqual(_value("te_cfl_asked_days"), 365)
        self.assertEqual(_value("te_cfl_posture_days"), 365)
        self.assertRegex(_block(EFFECTS, "te_cfl_recognize"), r"create_bidirectional_truce = \{[^}]*months = 120")
        self.assertRegex(_block(EFFECTS, "te_cfl_break"), r"change_relations = \{[^}]*value = -30")

    def test_each_shift_has_its_text(self):
        for way, n in re.findall(r"te_cfl_shift = \{ WAY = (\w+) N = (\d+) \}", EVENTS + BUTTONS):
            self.assertIn(f"te_cfl_tension_{way}_{n}", LOC)

    def test_every_event_key_exists(self):
        for key in re.findall(r"\b(?:title|desc|flavor|name) = (te_cfl\.\d+\.\w+)", EVENTS):
            self.assertIn(key, LOC)


if __name__ == "__main__":
    unittest.main()
