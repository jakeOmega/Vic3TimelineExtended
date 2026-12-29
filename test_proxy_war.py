"""Proxy and asymmetric warfare: Send Arms (docs/systems/mod_systems/proxy_war.md).

Holds the parts a mistake would hide: every way in reads the one switch, a record is cleared before its pact is
removed, one refresh site for the client's arms, no double count with the wars of independence, and the text's
percentages are the script's.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _read(rel):
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    return re.sub(r"#.*", "", text)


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


TRIGGERS = _read("common/scripted_triggers/te_proxy_war_triggers.txt")
EFFECTS = _read("common/scripted_effects/te_proxy_war_effects.txt")
VALUES = _read("common/script_values/te_proxy_war_values.txt")
MODIFIERS = _read("common/static_modifiers/te_proxy_war_modifiers.txt")
ACTION = _block(_read("common/diplomatic_actions/te_proxy_war_actions.txt"), "te_px_arms_action")
OFFER = _block(_read("common/diplomatic_actions/te_proxy_war_actions.txt"), "te_px_offer_action")
REBELS_ACTION = _block(_read("common/diplomatic_actions/te_proxy_war_actions.txt"), "te_px_rebels_action")
EVENTS = _read("events/te_proxy_war_events.txt")


def _value(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)\s*$", VALUES, re.M)[1])


class ConditionLineTests(unittest.TestCase):
    """Each condition of an action has its own line, so the player sees which one fails (owner, 2026-12-29)."""
    CHECKS = ("te_px_free_to_arm", "te_px_outside_war_of", "te_px_no_friend_against", "te_px_may_oppose")

    def test_every_condition_says_itself(self):
        loc = "\n".join(p.read_text(encoding="utf-8-sig")
                        for p in (ROOT / "localization/english").glob("te_*.yml"))
        for name in self.CHECKS:
            block = _block(TRIGGERS, name)
            # at the check's own depth stand only lines with a text, and what is impossible anyway
            top = set(re.findall(r"^\t(\w+) =", block, re.M))
            keys = re.findall(r"text = (\w+)", block)
            with self.subTest(check=name):
                self.assertLessEqual(top, {"custom_tooltip", "hidden_trigger", "save_temporary_scope_as"})
                self.assertEqual(len(keys), len(set(keys)))
                for key in keys:
                    self.assertRegex(loc, rf'(?m)^ {key}:0 "')

    def test_the_ties_are_all_named(self):
        """te_px_stands_with is what the others read; the actions' lines must cover each of its ties."""
        ties = re.findall(r"^\t\t(\w+) =", _block(TRIGGERS, "te_px_stands_with"), re.M)
        self.assertEqual(len(ties), 6)
        for name in ("te_px_no_friend_against", "te_px_may_oppose"):
            for tie in ties:
                self.assertEqual(len(re.findall(rf"\b{tie} =", _block(TRIGGERS, name))), 1, (name, tie))

    def test_the_actions_use_them_bare(self):
        self.assertNotRegex(OFFER + ACTION + REBELS_ACTION,
                            rf"text = \w+\s+(?:{'|'.join(self.CHECKS)}) =")


class SwitchTests(unittest.TestCase):
    def test_every_way_in_reads_the_switch(self):
        potential = OFFER[OFFER.index("potential = {"):OFFER.index("possible = {")]
        self.assertIn("te_proxy_war_on = yes", potential)
        self.assertIn("te_proxy_war_on = yes", ACTION[ACTION.index("requirement_to_maintain"):])
        self.assertIn("te_proxy_war_on = yes", _block(TRIGGERS, "te_px_may_arm"))
        self.assertIn("te_proxy_war_on = yes", _block(EFFECTS, "te_px_on_civil_war"))
        self.assertIn("te_proxy_war_on = yes", _block(EVENTS, "te_px.10"))

    def test_off_ends_a_running_record_first(self):
        month = _block(EFFECTS, "te_px_month")
        self.assertLess(month.index("te_proxy_war_on = no"), month.index("te_px_settle = yes"))


class RecordTests(unittest.TestCase):
    def test_clear_removes_everything_begin_and_the_month_set(self):
        written = set()
        for name in ("te_px_begin", "te_px_month"):
            body = _block(EFFECTS, name)
            written |= set(re.findall(r"set_variable = \{ name = (te_px_\w+) value", body))
        cleared = set(re.findall(r"remove_variable = (te_px_\w+)", _block(EFFECTS, "te_px_clear_record")))
        self.assertEqual(written, cleared)

    def test_record_is_cleared_before_the_pact_goes(self):
        end = _block(EFFECTS, "te_px_end_quietly")
        self.assertLess(end.index("te_px_clear_record"), end.index("remove_diplomatic_pact"))

    def test_begin_writes_the_record_before_the_pact_and_the_event(self):
        by_event = _block(EFFECTS, "te_px_arm")
        self.assertLess(by_event.index("te_px_begin"), by_event.index("create_diplomatic_pact"))
        begin = _block(EFFECTS, "te_px_begin")
        self.assertLess(begin.index("name = te_px_client"), begin.index("trigger_event"))

    def test_one_refresh_site(self):
        self.assertEqual(EFFECTS.count("name = te_px_foreign_arms_modifier"), 1)


class ConsentTests(unittest.TestCase):
    """The client says yes before it is armed, since it will owe for it (owner, 2026-12-28)."""

    def test_the_menu_s_action_asks(self):
        self.assertIn("requires_approval = yes", OFFER)
        self.assertNotRegex(OFFER, r"\spact = \{")
        self.assertRegex(ACTION, r"selectable = \{\s+always = no\s")

    def test_only_a_yes_makes_the_pact(self):
        self.assertEqual(EFFECTS.count("te_px_begin = yes"), 1)
        self.assertIn("te_px_begin = yes", _block(EFFECTS, "te_px_arm"))
        self.assertIn("is_player = yes", _block(EFFECTS, "te_px_arm_by_event"))
        self.assertEqual(EVENTS.count("te_px_arm = {"), 1)
        self.assertIn("te_px_arm = {", _block(EVENTS, "te_px.6"))

    def test_the_influence_asked_for_is_the_pact_s(self):
        self.assertIn(f"cost = {_value('te_px_pact_influence'):g}\n", ACTION)


class RebelsTests(unittest.TestCase):
    """Arm the Rebels: a second pact with a record of its own."""

    def test_both_switches_gate_it(self):
        both = _block(TRIGGERS, "te_px_rebels_on")
        self.assertIn("te_proxy_war_on = yes", both)
        self.assertIn("te_reb_on = yes", both)
        for part in ("selectable = {", "potential = {", "requirement_to_maintain = {"):
            with self.subTest(part=part):
                self.assertIn("te_px_rebels_on = yes", REBELS_ACTION[REBELS_ACTION.index(part):][:200])
        for effect in ("te_px_rb_month", "te_px_rb_read", "te_px_rb_watch_month"):
            with self.subTest(effect=effect):
                self.assertIn("te_px_rebels_on", _block(EFFECTS, effect))

    def test_clear_removes_the_whole_record(self):
        written = set()
        for name in ("te_px_rb_begin", "te_px_rb_month"):
            written |= set(re.findall(r"set_variable = \{ name = (te_px_rb_\w+) value", _block(EFFECTS, name)))
        cleared = set(re.findall(r"remove_variable = (te_px_rb_\w+)", _block(EFFECTS, "te_px_rb_clear")))
        self.assertEqual(written, cleared)

    def test_record_is_cleared_before_the_pact_goes(self):
        end = _block(EFFECTS, "te_px_rb_end_quietly")
        self.assertLess(end.index("te_px_rb_clear"), end.index("remove_diplomatic_pact"))

    def test_backers_are_told_before_the_movement_lets_go(self):
        joins = _block(_read("common/scripted_effects/te_rebellion_effects.txt"), "te_reb_joins_uprising")
        self.assertLess(joins.index("te_px_rb_follow"), joins.index("te_reb_let_go"))

    def test_the_answer_reads_arms_after_they_are_counted(self):
        read = _block(_read("common/scripted_effects/te_rebellion_effects.txt"), "te_reb_read_movement")
        self.assertLess(read.index("name = te_reb_abroad"), read.index("te_px_rb_read = yes"))

    def test_one_arming_at_a_time(self):
        self.assertIn("NOT = { has_variable = te_px_rb_mv }", _block(TRIGGERS, "te_px_free_to_arm"))
        arm = _read("events/decolonization_events.txt")
        option = arm[arm.index("name = decolonization_events.74.b"):][:700]
        self.assertIn("NOT = { has_variable = te_px_rb_mv }", option)


class IndependenceWarTests(unittest.TestCase):
    def test_rebels_share_one_root(self):
        refresh = _block(EFFECTS, "te_px_refresh_client")
        self.assertIn("NOT = { has_variable = decol_iw_metropole }", refresh)
        self.assertIn("decol_iw_refresh_fighters = yes", refresh)
        total = _block(_read("common/script_values/decolonization_war_values.txt"), "decol_iw_arms_weight_sum")
        self.assertIn("var:te_px_client ?= scope:decol_iw_arms_recipient", total)

    def test_nobody_arms_through_both(self):
        self.assertIn("NOT = { has_variable = decol_iw_arming }", _block(TRIGGERS, "te_px_free_to_arm"))
        arm = _read("events/decolonization_events.txt")
        option = arm[arm.index("name = decolonization_events.74.b"):][:700]
        self.assertIn("NOT = { has_variable = te_px_client }", option)

    def test_the_event_makes_the_ordinary_pact(self):
        """One of .74's two options shows: the old arming with the switch off, Send Arms with it on."""
        body = _block(_read("events/decolonization_events.txt"), "decolonization_events.74")
        old = body[body.index("name = decolonization_events.74.b"):body.index("name = decolonization_events.74.f_arm")]
        new = body[body.index("name = decolonization_events.74.f_arm"):body.index("name = decolonization_events.74.c")]
        self.assertIn("te_proxy_war_on = no", old)
        self.assertIn("te_px_may_arm = { CLIENT = scope:decol_iw_gp_rebels }", new)
        self.assertIn("te_px_arm_by_event = { CLIENT = scope:decol_iw_gp_rebels }", new)
        self.assertNotIn("decol_iw_begin_arming", new)

    def test_months_before_the_declaration_carry_over(self):
        war = _read("common/scripted_effects/decolonization_war_effects.txt")
        self.assertIn("te_px_rb_follow = yes", _block(war, "decol_iw_fight"))
        self.assertIn("var:te_px_patron ?= scope:decol_iw_note_metropole", _block(war, "decol_iw_war_begins"))

    def test_the_hunt_reaches_a_colonys_arms(self):
        fighters = _block(_read("common/scripted_effects/decolonization_war_effects.txt"), "decol_iw_refresh_fighters")
        self.assertIn("multiply = te_px_hunted_factor", fighters)

    def test_the_colonial_power_is_no_client(self):
        self.assertIn("decol_iw_metropole ?= scope:te_px_t_client", _block(TRIGGERS, "te_px_can_be_client"))


class NumberTests(unittest.TestCase):
    def test_the_arms_unit_is_the_modifiers(self):
        body = _block(MODIFIERS, "te_px_foreign_arms_modifier")
        self.assertEqual({float(x) for x in re.findall(r"unit_\w+_mult = ([\d.]+)", body)}, {_value("te_px_arms_unit")})

    def test_an_obligation_needs_less_than_a_full_stake(self):
        self.assertLess(_value("te_px_stake_obligation_months"), _value("te_px_stake_full_months"))
        self.assertLess(_value("te_px_gratitude_opposed"), _value("te_px_gratitude_aligned"))

    def test_figures_written_in_the_text(self):
        loc = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))

        def text(key):
            return re.search(rf'^ {re.escape(key)}:0 "(.*)"$', loc, re.M)[1]

        self.assertIn("lose 3% [concept_prestige]", text("te_px.2.b_tt"))
        self.assertIn("country_prestige_mult = -0.03", _block(MODIFIERS, "te_px_defied_modifier"))
        self.assertIn("relations fall by 30", text("te_px.2.b_tt"))
        self.assertIn("lose 3% [concept_prestige]", text("te_px.4.b_tt"))
        self.assertIn("relations fall by 30", text("te_px.4.b_tt"))
        self.assertIn("value = -30", _block(EVENTS, "te_px.5"))
        self.assertIn("te_reb_act_event add = -4", _block(EVENTS, "te_px.5"))
        for key in ("te_px.4.b_tt", "te_px.5.b_tt"):
            self.assertRegex(text(key), r"falls by #[GR] 4%#!")
        self.assertIn("value = -30", _block(EVENTS, "te_px.3"))
        self.assertIn("fall by 20", text("te_px_break_tt"))
        self.assertIn("value = -20", _block(EFFECTS, "te_px_pact_ended_backer"))


if __name__ == "__main__":
    unittest.main()
