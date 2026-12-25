"""One-Party Leadership (docs/systems/mod_systems/one_party_leadership.md).

Static checks on the script: the switch ships off and every way in reads it,
the entry's end clears what its start set, each change of leader goes through
the helper that marks the new one, and the figures the texts give are the
script's own.

Run: python3 test_one_party.py
"""
import glob
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))


def _read(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as handle:
        return re.sub(r"#[^\n\"]*(?=\n|$)", "", handle.read())


def _blocks(text):
    """Top-level `name = { ... }` bodies and `name = value` lines."""
    found = {}
    for match in re.finditer(r"^([\w.]+) = (\{)?", text, re.M):
        if not match.group(2):
            found[match.group(1)] = text[match.end():].split("\n", 1)[0].strip()
            continue
        found[match.group(1)] = text[match.end():text.index("\n}", match.end())]
    return found


TRIGGERS = _blocks(_read("common", "scripted_triggers", "te_one_party_triggers.txt"))
VALUES = _blocks(_read("common", "script_values", "te_one_party_values.txt"))
EFFECTS = _blocks(_read("common", "scripted_effects", "te_one_party_effects.txt"))
MODIFIERS = _blocks(_read("common", "static_modifiers", "te_one_party_modifiers.txt"))
BUTTONS = _blocks(_read("common", "scripted_buttons", "te_one_party_buttons.txt"))
ON_ACTIONS = _blocks(_read("common", "on_actions", "te_one_party_on_actions.txt"))
ENTRY = _read("common", "journal_entries", "je_te_one_party.txt")
EVENTS = _blocks(_read("events", "te_one_party_events.txt"))
ALL_SCRIPT = "\n".join([*EFFECTS.values(), *BUTTONS.values(), *EVENTS.values(), *ON_ACTIONS.values(), ENTRY])


def _loc():
    texts = {}
    for path in glob.glob(os.path.join(REPO, "localization", "english", "*.yml")):
        with open(path, encoding="utf-8-sig") as handle:
            for match in re.finditer(r'^ ([\w.]+):\d* "(.*)"', handle.read(), re.M):
                texts[match.group(1)] = match.group(2)
    return texts


class TestSwitch(unittest.TestCase):
    def test_ships_off(self):
        self.assertEqual(TRIGGERS["te_ops_on"].split(), ["always", "=", "no"])

    def test_every_way_in_reads_the_switch(self):
        self.assertIn("te_ops_on = yes", TRIGGERS["te_ops_applies"])
        self.assertIn("te_ops_applies = yes", TRIGGERS["te_ops_runs"])
        self.assertRegex(ENTRY, r"possible = \{\s*te_ops_applies = yes")
        self.assertRegex(ENTRY, r"is_shown_when_inactive = \{\s*te_ops_applies = yes")
        for name, body in ON_ACTIONS.items():
            if name.startswith("te_ops_"):
                self.assertRegex(body, r"trigger = \{\s*te_ops_(on|runs) = yes", name)

    def test_nothing_outside_calls_in(self):
        ours = {os.path.join(REPO, *p.split("/")) for p in (
            "common/scripted_triggers/te_one_party_triggers.txt", "common/script_values/te_one_party_values.txt",
            "common/scripted_effects/te_one_party_effects.txt", "common/static_modifiers/te_one_party_modifiers.txt",
            "common/scripted_buttons/te_one_party_buttons.txt", "common/on_actions/te_one_party_on_actions.txt",
            "common/journal_entries/je_te_one_party.txt", "common/scripted_progress_bars/te_one_party_progress_bars.txt",
            "events/te_one_party_events.txt")}
        # The shared civil-war repair, a no-op without a record (TestState).
        shared = "te_ops_repair_after_civil_war = yes"
        for folder in ("common", "events"):
            for path in glob.glob(os.path.join(REPO, folder, "**", "*.txt"), recursive=True):
                if path not in ours:
                    with open(path, encoding="utf-8-sig") as handle:
                        text = handle.read()
                    if path.endswith("te_civil_war_on_actions.txt"):
                        self.assertEqual(text.count(shared), 1)
                        text = text.replace(shared, "")
                    # An armistice reports the land it cost; the effect asks te_ops_runs itself
                    if path.endswith("te_cease_fire_effects.txt"):
                        text = text.replace("te_ops_land_given_up = yes", "")
                    self.assertNotRegex(text, r"te_ops_|te_one_party\.", path)
        self.assertRegex(EFFECTS["te_ops_land_given_up"], r"^\s*if = \{\s*limit = \{ te_ops_runs = yes \}")


class TestState(unittest.TestCase):
    def test_the_end_clears_what_was_set(self):
        self.assertIn("te_ops_drop_timers = yes", EFFECTS["te_ops_close"])
        cleared = "".join(EFFECTS[n] for n in ("te_ops_close", "te_ops_drop_timers", "te_ops_clear_rival", "te_ops_clear_leader_marks",
                                               "te_ops_plot_ends", "te_ops_plot_done",
                                               "te_ops_stop_rewards")) + EVENTS["te_one_party.11"]
        written = set(re.findall(r"set_variable = (?:\{ name = )?(te_ops_\w+)", ALL_SCRIPT))
        self.assertGreater(len(written), 10)
        for name in sorted(written):
            self.assertIn(f"remove_variable = {name}", cleared, name)

    def test_a_rebel_winner_keeps_no_timer(self):
        """A timed variable inherited in a civil war may never run out, and te_ops_awaiting stops the pulse."""
        repair = EFFECTS["te_ops_repair_after_civil_war"]
        self.assertIn("var:te_cw_rebels_won ?= 1", repair)
        self.assertIn("te_ops_drop_timers = yes", repair)
        dropped = EFFECTS["te_ops_drop_timers"] + EFFECTS["te_ops_plot_done"]
        self.assertIn("te_ops_plot_done = yes", dropped)
        timed = set(re.findall(r"set_variable = \{ name = (te_ops_\w+|coup_event_active) (?:value = \S+ )?days = ", ALL_SCRIPT))
        self.assertGreater(len(timed), 5)
        for name in sorted(timed):
            self.assertIn(f"remove_variable = {name}", dropped, name)

    def test_no_timed_modifier_outlives_the_entry(self):
        """Some run for five years, so a switch turned off, or a party-state's end, would leave them behind."""
        self.assertIn("te_ops_forget_congress = yes", EFFECTS["te_ops_close"])
        self.assertIn("te_ops_stop_rewards = yes", EFFECTS["te_ops_close"])
        gone = "".join(EFFECTS[n] for n in ("te_ops_close", "te_ops_clear_rival", "te_ops_forget_congress"))
        added = set(re.findall(r"add_modifier = \{ name = (te_ops_\w+)", ALL_SCRIPT))
        self.assertGreater(len(added), 10)
        for name in sorted(added - {"te_ops_rewarded"}):
            self.assertIn(f"MODIFIER = {name} ", gone, name)

    def test_only_a_war_goal_makes_a_war_won_or_lost(self):
        won, lost = ON_ACTIONS["te_ops_won_war_on_action"], ON_ACTIONS["te_ops_lost_war_on_action"]
        self.assertIn("exists = scope:benefitted_from_wargoal", won)
        self.assertIn("NOT = { has_variable = te_nz_got }", won)
        self.assertIn("exists = scope:victim_of_wargoal", lost)
        self.assertIn("NOT = { scope:enemy_country ?= { has_variable = te_nz_got } }", lost)

    def test_the_self_check_asks_for_the_character_seated(self):
        """The pulse marks whoever rules, so the mark would let the check pass when the change failed."""
        self.assertIn("te_ops_check_who value = scope:$WHO$", EFFECTS["te_ops_look_later"])
        check = EVENTS["te_one_party.11"]
        self.assertEqual(check.count("var:te_ops_check_who ?= { is_ruler_of_own_country = yes }"), 2)
        self.assertNotIn("te_ops_leads", check)

    def test_a_commander_who_leaves_loses_the_reward(self):
        self.assertIn("add_modifier = { name = te_ops_rewarded months = 2 }", EFFECTS["te_ops_reward_commanders"])
        self.assertIn("te_ops_reward_commanders = yes", EFFECTS["te_ops_month"])

    def test_personal_rule_ends_under_collective_governance(self):
        month = EFFECTS["te_ops_month"]
        self.assertRegex(month, r"law_direct_democracy\s*\}\s*te_ops_leave_personal_rule = yes\s*"
                                r"set_variable = \{ name = te_ops_style value = 0 \}")

    def test_only_the_ruler_keeps_the_mark(self):
        self.assertRegex(EFFECTS["te_ops_month"], r"has_variable = te_ops_leads\s*is_ruler_of_own_country = no\s*\}\s*"
                                                  r"remove_variable = te_ops_leads")

    def test_a_vote_is_dropped_when_its_winner_is_gone(self):
        self.assertRegex(EVENTS["te_one_party.6"], r"NOT = \{ ruler \?= scope:te_ops_new \}")

    def test_the_notice_is_held_back_before_a_ruler_is_seated(self):
        for name, body in {**EFFECTS, **EVENTS}.items():
            if "set_character_as_ruler = yes" in body and name != "te_one_party.13":  # the return is meant to be seen
                before = body[:body.index("set_character_as_ruler = yes")]
                for mark in ("hide_ruler_change_notification", "keep_current_ruler_var"):
                    self.assertIn(f"name = {mark} days", before, name)

    def test_the_end_takes_modifiers_with_a_cost(self):
        for name, body in MODIFIERS.items():
            timed = re.search(rf"name = {name} (multiplier|months|years)", ALL_SCRIPT)
            if timed and re.search(r"country_(expenses|authority_cost)_add", body):
                self.assertIn(f"MODIFIER = {name} ", EFFECTS["te_ops_close"] + EFFECTS["te_ops_clear_rival"], name)

    def test_authority_is_taken_as_a_cost(self):
        for name, body in MODIFIERS.items():
            self.assertNotRegex(body, r"country_authority_add = -", name)

    def test_each_new_ruler_is_marked(self):
        for name, body in {**EFFECTS, **EVENTS}.items():
            if "set_character_as_ruler = yes" in body and name not in ("te_ops_keep_leader", "te_one_party.13"):
                self.assertRegex(body, r"te_ops_new_leader = |te_ops_succeed = yes", name)

    def test_every_leader_change_hides_no_death(self):
        # A death's relay must not depend on who rules the day it is queued.
        self.assertIn("id = te_one_party.9 days = 3", ON_ACTIONS["te_ops_death_on_action"])
        self.assertIn("te_ops_own_succession", EVENTS["te_one_party.9"])

    def test_delayed_events_have_no_trigger_they_could_fail(self):
        for number in (8, 9, 11, 13):
            self.assertNotRegex(EVENTS[f"te_one_party.{number}"], r"(?m)^\ttrigger = ")


class TestVanillaCoup(unittest.TestCase):
    """The army side runs through the base game's coup, never beside it."""

    def test_nothing_starts_while_a_coup_is_open(self):
        self.assertIn("te_ops_coup_on = yes", TRIGGERS["te_ops_busy"])
        self.assertRegex(EFFECTS["te_ops_month_rival"], r"limit = \{ te_ops_busy = yes \}")
        for button in ("te_ops_purge_button", "te_ops_give_office_button"):
            self.assertIn("te_ops_busy = no", BUTTONS[button])

    def test_an_army_rival_starts_vanillas_coup(self):
        self.assertIn("create_coup_from_character", EFFECTS["te_ops_rival_strikes"])

    def test_a_new_leader_only_loses_backing(self):
        self.assertNotRegex(EFFECTS["te_ops_new_leader"], r"name = te_ops_(party|army|police) value")
        self.assertIn("clamp_variable", EFFECTS["te_ops_cap"])


class TestFigures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loc = _loc()

    def test_hold_weights_add_up(self):
        weights = [float(x) for x in re.findall(r"multiply = ([\d.]+)", VALUES["te_ops_hold"])]
        self.assertAlmostEqual(sum(weights), 1)
        for weight in weights:
            self.assertIn(f"{weight * 100:.0f}%", self.loc["concept_te_hold_on_power_desc"])

    def test_the_plot_limit_comes_before_what_halves_it(self):
        """"Up to 10%", then halved or doubled, as concept_te_party_rival_desc has it."""
        body = VALUES["te_ops_plot_chance"]
        self.assertEqual(body.count("max = 10"), 1)
        self.assertLess(body.index("max = 10"), body.index("multiply"))
        self.assertIn("up to 10%:", self.loc["concept_te_party_rival_desc"])

    def test_texts_quote_the_thresholds(self):
        for value, key in (("te_ops_plot_below", "concept_te_hold_on_power_desc"),
                           ("te_ops_congress_keeps", "concept_te_hold_on_power_desc"),
                           ("te_ops_plot_below", "concept_te_party_rival_desc"),
                           ("te_ops_personal_needs", "te_ops_personal_needs_tt")):
            self.assertRegex(self.loc[key], rf"\b{VALUES[value]}\b", key)

    def test_whole_years_are_written_as_years(self):
        """`months = 60` reads "for 4 years" in a tooltip whose text says five."""
        self.assertEqual(re.findall(r"add_modifier = \{[^}]*months = (?:12|24|36|48|60)\b[^}]*\}", ALL_SCRIPT), [])

    def test_the_bars_link_to_what_makes_them_up(self):
        """The game's own tooltip on a bar set by script only says "No progress currently"."""
        for pillar in ("party", "army", "police"):
            self.assertIn(f"[concept_te_backing_{pillar}]", self.loc[f"te_ops_{pillar}_bar_desc"])

    def test_bars_start_where_the_targets_do(self):
        for pillar in ("party", "police"):
            base = re.search(r"value = (\d+)", VALUES[f"te_ops_{pillar}_target"]).group(1)
            self.assertIn(f"starts from {base} ", self.loc[f"concept_te_backing_{pillar}_desc"])
        self.assertIn("value = te_ops_t_loyalty", VALUES["te_ops_army_target"])

    def test_the_caps_are_the_ones_the_texts_give(self):
        caps = set(re.findall(r"START = (\d+)", ALL_SCRIPT))
        for cap in caps - {"35", "45"}:
            self.assertIn(f"te_ops_start_{cap}_tt", self.loc)
        self.assertIn("#v 35#!", self.loc["te_ops_takes_over_tt"])

    def test_every_tooltip_and_modifier_has_text(self):
        keys = set(re.findall(r"text = (te_ops_\w+)", ALL_SCRIPT)) | set(re.findall(r'(?:name|desc) = "(\w+)"', ALL_SCRIPT))
        for name in MODIFIERS:
            keys |= {name, name + "_desc"}
        self.assertEqual(sorted(k for k in keys if k not in self.loc), [])

    def test_only_the_system_changes_a_living_leader(self):
        """In the 1946 games elections turned out leaders with a middling hold, and the game seated others without one."""
        self.assertIn("te_ops_hold >= te_ops_congress_keeps", EVENTS["te_one_party.8"])
        self.assertIn("id = te_one_party.13 days = 2", ON_ACTIONS["te_ops_new_ruler_on_action"])
        self.assertIn("te_ops_leader_passed_over = yes", EVENTS["te_one_party.13"])
        self.assertIn("add_character_role = politician", EFFECTS["te_ops_month"])  # or the game removes them first
        self.assertRegex(EVENTS["te_one_party.8"], r"leader_gone[^\n]*\n\s*remove_variable = te_ops_awaiting")
        passed_over = TRIGGERS["te_ops_leader_passed_over"]
        self.assertIn("has_variable = keep_current_ruler_var", EVENTS["te_one_party.8"])  # a coup that won
        for guard in ("NOT = { has_variable = te_ops_awaiting }", "NOT = { has_variable = keep_current_ruler_var }",
                      "NOT = { has_variable = te_ops_own_succession }", "is_in_exile_pool = no", "is_character_alive = yes"):
            self.assertIn(guard, passed_over)

    def test_a_quiet_leader_is_safe(self):
        """A new, ordinary leader with no rival should not sit under the plot line."""
        party, police = (int(re.search(r"value = (\d+)", VALUES[f"te_ops_{p}_target"]).group(1)) for p in ("party", "police"))
        loyalty, home_affairs = 50, 5
        hold = 0.4 * (party + 10) + 0.3 * loyalty + 0.3 * (police + 2 * home_affairs)
        self.assertGreater(hold, float(VALUES["te_ops_plot_below"]))


if __name__ == "__main__":
    unittest.main()
