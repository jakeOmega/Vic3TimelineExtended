"""The road to self-government (docs/systems/mod_systems/decolonization.md, "The Road to
Self-Government"): the switch, the hooks in the Colonial Empire, and figures stated twice."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRIGGERS = "common/scripted_triggers/te_self_government_triggers.txt"
EFFECTS = "common/scripted_effects/te_self_government_effects.txt"
VALUES = "common/script_values/te_self_government_values.txt"
MODIFIERS = "common/static_modifiers/te_self_government_modifiers.txt"
EVENTS = "events/te_self_government_events.txt"
CE_TRIGGERS = "common/scripted_triggers/colonial_empire_triggers.txt"
WAR_TRIGGERS = "common/scripted_triggers/decolonization_war_triggers.txt"
DECOL_EVENTS = "events/decolonization_events.txt"
BUTTONS = "common/scripted_buttons/colonial_empire_buttons.txt"


def _read(path):
    text = (ROOT / path).read_text(encoding="utf-8-sig")
    return re.sub(r"#[^\n]*", "", text)


def _block(path, name):
    text = _read(path)
    start = re.search(rf"^{re.escape(name)} = \{{", text, re.M)
    assert start, f"{name} not in {path}"
    depth = 0
    for i in range(start.end() - 1, len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[start.start() : i + 1]
    raise AssertionError(f"{name} never closes")


class Switch(unittest.TestCase):
    def test_every_hook_reads_the_switch(self):
        self.assertIn("te_sg_on = yes", _block(TRIGGERS, "te_sg_runs"))
        for name in ("te_sg_state_kept", "te_sg_subject_kept", "te_sg_ai_takes_road", "te_sg_target_free"):
            self.assertIn("te_sg_runs = yes", _block(TRIGGERS, name), name)
        self.assertIn("te_sg_runs = yes", _block(VALUES, "te_sg_un_share"))

    def test_a_save_with_the_switch_off_ends_its_promises(self):
        pulse = _read("common/on_actions/te_self_government_on_actions.txt")
        self.assertRegex(pulse, r"trigger = \{\s+OR = \{\s+has_variable = te_sg_open")
        self.assertRegex(pulse, r"limit = \{ te_sg_runs = no \}\s+te_sg_close = yes")


class Hooks(unittest.TestCase):
    def test_a_promised_territory_is_passed_over(self):
        for name in ("decol_iw_can_declare", "decol_wave_candidate"):
            self.assertIn("te_sg_state_kept = no", _block(WAR_TRIGGERS, name), name)
        for name in ("decol_ai_subject_to_free", "decol_ai_subject_to_raise"):
            self.assertIn("te_sg_subject_kept = no", _block(CE_TRIGGERS, name), name)
        for n, line in ((1, "te_sg_subject_kept = no"), (3, "te_sg_subject_kept = no"),
                        (9, "te_sg_state_kept = no"), (13, "te_sg_state_kept = no")):
            # once in the event's trigger and once in its pick
            self.assertEqual(_block(DECOL_EVENTS, f"decolonization_events.{n}").count(line), 2, n)

    def test_ai_release_buttons_weigh_nothing_on_the_road(self):
        for name in ("ce_release_colonial_territory", "ce_planned_decolonization", "ce_round_table_conference"):
            self.assertRegex(_block(BUTTONS, name), r"limit = \{ te_sg_ai_takes_road = yes \}\s+multiply = 0", name)

    def test_the_bar_and_the_panel_read_the_same_exemption(self):
        values = _read("common/script_values/colonial_empire_values.txt")
        # the AI's count; the bar's weight by people and the panel's row
        self.assertEqual(values.count("colonial_state_low_acceptance_weighs = yes"), 1)
        self.assertEqual(values.count("colonial_state_acceptance_weighs = yes"), 2)
        for name in ("colonial_state_low_acceptance_weighs", "colonial_state_acceptance_weighs"):
            self.assertIn("te_sg_state_has_ministers = no", _block(CE_TRIGGERS, name), name)
        self.assertNotIn("colonial_state_low_acceptance_colony = yes", values)

    def test_no_secured_empire_while_a_promise_is_open(self):
        entry = _read("common/journal_entries/je_colonial_empire.txt")
        self.assertRegex(
            entry, r"NOT = \{ has_variable = te_sg_open \} \}\s+change_variable = \{ name = colonial_at_100_months add = 1 \}"
        )

    def test_the_winner_of_a_revolution_keeps_the_promises(self):
        self.assertIn(
            "te_sg_after_civil_war = yes",
            _block("common/scripted_effects/decolonization.txt", "decol_repair_after_civil_war"),
        )


class Record(unittest.TestCase):
    def test_refresh_runs_once_in_the_ais_month(self):
        # a second run in one effect would stack the renewed modifiers
        for name in ("te_sg_promise_territory", "te_sg_promise_subject", "te_sg_after_promise", "te_sg_ai_month"):
            self.assertNotIn("te_sg_refresh", _block(EFFECTS, name), name)
        self.assertEqual(_block(EFFECTS, "te_sg_month").count("te_sg_refresh = yes"), 1)

    def test_every_variable_of_the_record_is_cleared(self):
        cleared = _block(EFFECTS, "te_sg_clear_record") + _block(EFFECTS, "te_sg_clear_state")
        for name in ("seat", "ministers", "left", "total", "by", "trust", "put_off", "asked", "relief"):
            self.assertIn(f"remove_variable = te_sg_{name}\n", cleared, name)

    def test_the_ais_pick_never_reaches_the_days_event(self):
        body = _block(EFFECTS, "te_sg_day_comes")
        first_event = body.index("trigger_event")
        for name in ("te_sg_place", "te_sg_land"):
            self.assertLess(body.index(f"clear_saved_scope = {name}"), first_event)

    def test_every_option_of_the_promise_ends_the_pending_decision(self):
        event = _block(EVENTS, "te_self_government.1")
        self.assertEqual(event.count("option = {") - event.count("default_option = {"), event.count("decol_offer_clear = yes"))


    def test_the_day_waits_for_the_months_refresh(self):
        self.assertEqual(
            _block(EFFECTS, "te_sg_day_comes").count("trigger_event = { id = te_self_government.2 days = 1 }"), 2
        )

    def test_a_civil_war_keeps_the_record(self):
        # neither the lost seats' tidying nor the close
        self.assertIn("colonial_in_own_civil_war = no", _block(EFFECTS, "te_sg_month"))
        self.assertIn("colonial_in_own_civil_war = no", _block(EFFECTS, "te_sg_refresh"))
        self.assertEqual(_block(EFFECTS, "te_sg_after_civil_war").count("var:te_sg_by ?= scope:te_cw_loser"), 4)

    def test_what_leaves_us_keeps_no_date(self):
        month = _block(EFFECTS, "te_sg_month")
        self.assertLess(month.index("te_sg_take_over_seat = yes"), month.index("te_sg_drop_lost = yes"))
        self.assertIn("te_sg_drop_lost = yes", _block(EFFECTS, "te_sg_close"))
        self.assertIn("overlord ?= { has_variable = te_sg_open }", _block(TRIGGERS, "te_sg_subject_kept"))
        promise = _block(EFFECTS, "te_sg_promise_subject")
        self.assertLess(promise.index("te_sg_clear_land = yes"), promise.index("name = te_sg_left"))
        takeover = _block(EFFECTS, "te_sg_take_over_seat")
        for name in ("left", "total", "trust", "put_off", "relief"):
            self.assertRegex(takeover, rf"set_variable = (\{{ name = )?te_sg_{name}\b")

    def test_breaking_a_promise_repays_what_it_spared(self):
        body = _block(EFFECTS, "te_sg_break")
        self.assertEqual(body.count("te_sg_move_bar"), 1)
        self.assertLess(body.index("VALUE = te_sg_break_total"), body.index("te_sg_clear_territory = yes"))
        self.assertIn("te_sg_spare = yes", _block(EFFECTS, "te_sg_month"))

    def test_promising_alone_holds_nothing_up(self):
        self.assertIn("var:te_sg_count_waiting ?= 0", _block(CE_TRIGGERS, "colonial_empire_holds_no_territory"))

    def test_the_day_waits_for_wars_and_overlords(self):
        self.assertIn("has_war_with = root", _block(TRIGGERS, "te_sg_subject_is_due"))
        self.assertRegex(_block(EFFECTS, "te_sg_month"), r"te_sg_days_wait = no \}\s+te_sg_day_comes = yes")

    def test_an_empire_letting_go_is_no_federation(self):
        for path in ("iron_fist", "civilizing_mission"):
            act = _block("common/decisions/extra_decisions.txt", f"imperial_federation_act_{path}")
            self.assertIn("NOT = { has_variable = te_sg_open }", act)

    def test_the_subject_is_told(self):
        for effect, notice in (("te_sg_promise_subject", "promised"), ("te_sg_put_off_now", "put_off"), ("te_sg_break", "broken")):
            self.assertIn(f"post_notification = te_sg_{notice}_notice", _block(EFFECTS, effect))

    def test_a_promised_subject_is_not_annexed(self):
        self.assertIn(
            "te_sg_subject_kept = no",
            _block("common/diplomatic_actions/extra_diplo_actions.txt", "annex_subject_peaceful"),
        )


class AiPace(unittest.TestCase):
    def test_a_begun_empire_goes_on_without_pressure(self):
        self.assertRegex(
            _block(TRIGGERS, "te_sg_ai_promises_now"),
            r"OR = \{\s+has_variable = te_sg_open\s+te_sg_ai_pressed = yes\s+\}",
        )
        self.assertRegex(_block(VALUES, "te_sg_ai_interval"), r"te_sg_ai_pressed = no \}\s+multiply = 3")

    def test_a_shaken_empire_uses_the_trusteeship_where_it_can(self):
        month = _block(EFFECTS, "te_sg_ai_month")
        self.assertRegex(
            month,
            r"te_sg_can_use_trust = yes\s+\}\s+scope:te_sg_place = \{ set_variable = te_sg_trust_asked \}\s+"
            r"te_sg_promise_territory = \{ MONTHS = 120 \}",
        )
        self.assertEqual(month.count("MONTHS = 60"), 1)

    def test_the_ai_promises_no_outpost(self):
        self.assertIn("te_sg_is_outpost = no", _block(TRIGGERS, "te_sg_ai_state_next"))
        month = _block(EFFECTS, "te_sg_ai_month")
        self.assertEqual(month.count("te_sg_ai_state_next = yes"), 2)
        self.assertNotIn("te_sg_state_can_be_promised", month)

    def test_log_lines_name_only_their_own_scope(self):
        for line in re.findall(r'debug_log = "TE_SG[^"]*"', _read(EFFECTS)):
            self.assertNotIn("[SCOPE.", line)
            self.assertNotIn("[ROOT.", line)


class Figures(unittest.TestCase):
    def test_calm_is_one_figure(self):
        step = re.search(r"te_sg_calm_step = (\S+)", _read(VALUES)).group(1)
        self.assertIn(f"political_movement_radicalism_add = {step}\n", _block(MODIFIERS, "te_sg_promised_modifier"))

    def test_the_texts_name_the_scripts_figures(self):
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        values = _read(VALUES)

        def text(key):
            return re.search(rf'^ {key}:\d* "(.*)"$', loc, re.M).group(1)

        self.assertIn("#R " + re.search(r"te_sg_break_bar = -(\d+)", values).group(1) + "#!", text("te_sg_break_tt"))
        self.assertIn("#R " + re.search(r"te_sg_put_off_bar = -(\d+)", values).group(1) + "#!", text("te_sg_put_off_tt"))
        for years in (5, 10, 15):
            self.assertIn(f"#G +{years}#!", text(f"te_sg_promise_{years}_tt"))


if __name__ == "__main__":
    unittest.main()
