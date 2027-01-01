# -*- coding: utf-8 -*-
"""Space race across a revolution (docs/audits/civil_war_inheritance_audit.md F5).

A civil war's winner inherits the loser's variables but none of its modifiers,
and every journal entry it inherits active runs `immediate` again. So the space
race records every reward in a variable and rebuilds it, and its `immediate`
blocks create only what is missing. None of this is visible to the engine,
which logs nothing when a reward silently vanishes. These tests pin it.
"""

import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))

MILESTONES = ("suborbital", "orbital", "moon_landing", "probe",
              "mars_landing", "interstellar_probe")
ENTRIES = MILESTONES + ("solar_colonization",)
CHOICE_EVENTS = {"80": "orbital", "5": "moon_landing", "81": "probe", "83": "mars_landing"}
# The milestones with a reward. The retired Moon Base's entry and its purpose
# event (.82) went with vanilla 1.15 (#1407); its reward is the first lunar
# colony's (lunar colonization design § 7), and a revolution's winner gets it back.
REWARDED = ("suborbital", "orbital", "moon_landing", "probe", "moon_base",
            "mars_landing", "interstellar_probe")


def _path(*parts):
    return os.path.join(REPO, *parts)


def _read(*parts):
    with open(_path(*parts), encoding="utf-8-sig") as f:
        return re.sub(r"#[^\n]*", "", f.read())


def _close(text, open_brace):
    depth = 0
    for i in range(open_brace, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    raise AssertionError("unclosed block")


def _block(text, name, start=0):
    """The body of the first ``name = { ... }`` block at or after ``start``."""
    m = re.compile(r"(?<![\w.])" + re.escape(name) + r"\s*=\s*\{").search(text, start)
    if m is None:
        raise AssertionError(f"{name} not found")
    return text[m.end():_close(text, m.end() - 1)]


def _definition(text, name):
    """The body of the top-level ``name = { ... }`` definition (not a call)."""
    m = re.compile(r"(?m)^" + re.escape(name) + r" = \{").search(text)
    if m is None:
        raise AssertionError(f"{name} not defined")
    return text[m.end():_close(text, m.end() - 1)]


def _if_limits_around(body, pos):
    """The limit text of every ``if``/``else_if`` whose block encloses ``pos``."""
    limits = []
    for m in re.finditer(r"\b(?:if|else_if)\s*=\s*\{", body):
        if m.start() > pos:
            break
        end = _close(body, m.end() - 1)
        if end > pos:
            limits.append(_block(body[m.start():end + 1], "limit"))
    return limits


JE = _read("common", "journal_entries", "je_space_race.txt")
EFFECTS = _read("common", "scripted_effects", "space_race_effects.txt")
TRIGGERS = _read("common", "scripted_triggers", "space_race_triggers.txt")
ON_ACTIONS = _read("common", "on_actions", "space_race_on_actions.txt")
EVENTS = _read("events", "space_race_events.txt")
MODIFIERS = _read("common", "static_modifiers", "space_race_modifiers.txt")


def _immediate(entry):
    return _block(_block(JE, f"je_space_race_{entry}"), "immediate")


class ImmediateTests(unittest.TestCase):
    """`immediate` re-runs on re-activation and on an inherited entry."""

    def test_progress_and_funding_are_only_created(self):
        cases = [(e, v) for e in ENTRIES for v in (f"sr_progress_{e}", f"sr_funding_{e}")]
        cases.append(("interstellar_results", "sr_interstellar_transit_progress"))
        for entry, var in cases:
            with self.subTest(entry=entry, var=var):
                body = _immediate(entry)
                sets = [m.start() for m in re.finditer(
                    r"set_variable\s*=\s*\{\s*name\s*=\s*" + var + r"\b", body)]
                self.assertTrue(sets, f"{var} is not initialised")
                for pos in sets:
                    guarded = any(re.search(r"has_variable\s*=\s*" + var + r"\b", lim)
                                  for lim in _if_limits_around(body, pos))
                    self.assertTrue(guarded, f"{var} is set without a has_variable guard")

    def test_a_finished_colonization_is_not_reopened(self):
        body = _immediate("solar_colonization")
        pos = re.search(r"set_variable\s*=\s*\{\s*name\s*=\s*sr_active_solar_colonization\b", body).start()
        self.assertTrue(any("has_variable = sr_completed_solar_colonization" in lim
                            for lim in _if_limits_around(body, pos)))

    def test_choice_events_are_asked_once(self):
        for ev, entry in CHOICE_EVENTS.items():
            with self.subTest(event=ev):
                body = _immediate(entry)
                pos = body.index(f"id = space_race_events.{ev} ")
                self.assertTrue(any(f"sr_{entry}_choice_made = yes" in lim
                                    for lim in _if_limits_around(body, pos)))
                event = _block(EVENTS, f"space_race_events.{ev}")
                self.assertRegex(_block(event, "trigger"),
                                 r"NOT\s*=\s*\{\s*sr_" + entry + r"_choice_made = yes\s*\}")

    def test_no_other_event_is_fired_from_a_milestone_immediate(self):
        for entry in ENTRIES:
            fired = re.findall(r"trigger_event\s*=\s*\{\s*id\s*=\s*([\w.]+)", _immediate(entry))
            expected = [f"space_race_events.{ev}" for ev, e in CHOICE_EVENTS.items() if e == entry]
            self.assertEqual(fired, expected, entry)

    def test_goal_is_pinned(self):
        for entry in MILESTONES:
            with self.subTest(entry=entry):
                goal = _block(_block(JE, f"je_space_race_{entry}"), "goal_add_value")
                self.assertIn(f"value = sr_{entry}_goal", goal)
                self.assertIn(f"subtract = sr_progress_{entry}_value", goal)
        goal = _block(_block(JE, "je_space_race_interstellar_results"), "goal_add_value")
        self.assertIn("subtract = sr_interstellar_transit_percent", goal)

    def test_no_entry_modifier_is_rebuilt(self):
        """Each milestone entry declares its approach, choice, cost and funding
        modifiers, and solar colonization its colony modifiers, from inherited
        variables (#1404, test_space_race_scaling_modifiers.py,
        test_sr_solar_scaling_modifiers.py), so no `immediate` and no monthly
        backstop puts an entry modifier back. The probe record's sync stays."""
        for entry in ENTRIES:
            with self.subTest(entry=entry):
                self.assertNotRegex(_immediate(entry), r"sr_sync_\w+_entry")
        for gone in ("sr_sync_space_race_entries", "sr_sync_solar_colonization_entry"):
            with self.subTest(gone=gone):
                self.assertNotIn(gone, EFFECTS + ON_ACTIONS + JE)
        monthly = _block(ON_ACTIONS, "space_race_on_action")
        limits = _if_limits_around(monthly, monthly.index("sr_sync_probe_data = yes"))
        self.assertEqual(limits, [" sr_space_race_participant = yes "])

    def test_the_monthly_sync_removes_only_what_is_there(self):
        # remove_modifier on an absent modifier logs an error on every call
        # (#469), and this runs monthly.
        names = re.findall(r"^(sr_sync_\w+) = \{", EFFECTS, re.M)
        self.assertIn("sr_sync_probe_data_base", names)
        for name in names:
            body = _block(EFFECTS, name)
            for m in re.finditer(r"remove_modifier\s*=\s*(\S+)", body):
                with self.subTest(effect=name, modifier=m.group(1)):
                    self.assertTrue(any("has_modifier = " + m.group(1) in lim
                                        for lim in _if_limits_around(body, m.start())))

    def test_the_monthly_gate_admits_every_country_with_state(self):
        # Each entry's `possible` must name a completion variable (or be
        # suborbital, which the gate names by its active flag), and every
        # completion chain starts at suborbital.
        gate = _block(TRIGGERS, "sr_space_race_participant")
        self.assertIn("has_variable = sr_active_suborbital", gate)
        self.assertIn("has_variable = sr_completed_suborbital", gate)
        for entry in ENTRIES[1:]:
            with self.subTest(entry=entry):
                possible = _block(_block(JE, f"je_space_race_{entry}"), "possible")
                self.assertRegex(possible, r"(?<!NOT = \{ )has_variable = sr_completed_\w+")
        self.assertIn("has_variable = sr_completed_suborbital",
                      _block(_block(JE, "je_space_race_orbital"), "possible"))
        self.assertNotRegex(EFFECTS + JE, r"remove_variable\s*=\s*sr_completed_")
        # Nor the colony record (owner, 2026-10-29: a race over with the Moon
        # free keeps every completion; a finished programme resumes for the
        # Moon by choice, sr_colonization_resumed).
        self.assertNotRegex(_read("common", "scripted_effects", "sr_site_effects.txt"),
                            r"remove_variable\s*=\s*sr_completed_")

    def test_rebels_start_no_programme(self):
        entry = _block(JE, "je_space_race_suborbital")
        self.assertIn("is_revolutionary = no", _block(entry, "is_shown_when_inactive"))
        # Not in `possible`: an inherited running entry re-checks it.
        self.assertNotIn("is_revolutionary", _block(entry, "possible"))


class CostModifierTests(unittest.TestCase):
    """The cost and funding modifiers need no rebuilding for a revolution's winner.

    sr_recalculate_cost put them on every billed entry, and each entry's
    `immediate` ran it. When Spain's rebels won in the 2026-10-10 observer run,
    the inherited moon-landing entry's `immediate` could not find its own entry
    by `je:` ("Failed to scope to journal entry by tag"), so the winner ran the
    programme with neither modifier, and a monthly repair
    (sr_cost_modifiers_missing) put them back. Since #1404 each entry declares
    them from the funding and approach variables the winner inherits, and
    nothing reaches an entry by `je:` to add them.
    """

    def test_each_entry_declares_them_from_its_own_variables(self):
        for entry in ENTRIES:
            body = _block(JE, f"je_space_race_{entry}")
            for modifier, value in (("sr_space_program_cost", f"sr_{entry}_cost"),
                                    ("sr_funding_progress", f"sr_funding_{entry}_effective"),
                                    ("sr_funding_throughput", f"sr_funding_{entry}_level")):
                with self.subTest(entry=entry, modifier=modifier):
                    self.assertRegex(body, r"modifier = " + modifier + r"\s*value = \{\s*value = 0\s*if = \{\s*"
                                     r"limit = \{ sr_milestone_billed_" + entry + r" = yes \}\s*add = " + value + r"\s*\}")

    def test_the_repair_is_gone(self):
        self.assertNotIn("sr_cost_modifiers_missing", TRIGGERS + ON_ACTIONS + EFFECTS)
        self.assertNotIn("sr_recalculate_cost", TRIGGERS + ON_ACTIONS + EFFECTS + JE)


class RewardTests(unittest.TestCase):
    """Every reward modifier is recorded in a variable and rebuilt from it."""

    def test_milestone_rewards_come_back_at_civil_war_won(self):
        # Through the shared civil-war hook (#467), not a hook of our own.
        shared = _read("common", "on_actions", "te_civil_war_on_actions.txt")
        self.assertIn("te_civil_war_on_won", _block(shared, "on_civil_war_won"))
        self.assertIn("sr_repair_after_civil_war = yes", _block(shared, "te_civil_war_on_won"))
        for hook in ("on_civil_war_won", "on_revolution_start", "on_secession_start"):
            self.assertNotRegex(ON_ACTIONS, r"(?m)^" + hook + r"\s*=")
        repair = _block(EFFECTS, "sr_repair_after_civil_war")
        self.assertIn("sr_restore_milestone_rewards = yes", repair)
        self.assertIn("sr_sync_probe_data = yes", repair)
        # Stateless: it reads none of the shared layer's side information and
        # removes nothing, so it cannot hurt a loyalist or a seceder winner.
        # Its one call that removes anything, sr_reentry_after_civil_war, drops
        # only the re-entry self-check's closed marks, which no play reads
        # (test_space_race_reentry.py).
        for text in (repair, _block(EFFECTS, "sr_restore_milestone_reward_base"),
                     _block(EFFECTS, "sr_sync_probe_data_base")):
            self.assertNotRegex(text, r"te_cw_|remove_")
        rewarded = set(re.findall(r"^sr_first_(\w+) = \{", MODIFIERS, re.M))
        self.assertEqual(rewarded, set(REWARDED))
        restored = re.findall(r"MILESTONE = (\w+)", _block(EFFECTS, "sr_restore_milestone_rewards"))
        self.assertEqual(sorted(restored), sorted(REWARDED))

    def test_milestone_reward_is_modifier_only(self):
        body = _block(EFFECTS, "sr_apply_milestone_reward_base")
        # A space agency's part goes through an event whose body adds only what is missing (te_io_sa_rewards), so again is harmless.
        shared = re.search(r"limit = \{ has_variable = te_io_saq_\$MILESTONE\$ \}\s+custom_tooltip = te_io_sa_part_tt\s+"
                           r"trigger_event = \{ id = te_io_events\.14 \}", body)
        self.assertIsNotNone(shared)
        body = body.replace(shared.group(0), "").replace("else_if", "if")
        effects = set(re.findall(r"\b(\w+)\s*=", body)) - {"if", "else", "limit", "has_variable", "name"}
        self.assertEqual(effects, {"add_modifier"})

    def test_choice_modifiers_follow_the_choice(self):
        """Each option sets the choice's variable and previews its modifier; the
        milestone's entry declares the modifier from the variable while it runs
        (#1404), so a winner that inherits the variable has it."""
        for ev, entry in CHOICE_EVENTS.items():
            event = _block(EVENTS, f"space_race_events.{ev}")
            pairs = re.findall(
                r"set_variable\s*=\s*\{\s*name\s*=\s*(\w+)\s+value\s*=\s*yes\s*\}\s*"
                r"show_as_tooltip\s*=\s*\{\s*je:je_space_race_" + entry
                + r"\s*\?=\s*\{\s*add_modifier\s*=\s*(\w+)\s*\}\s*\}", event)
            self.assertGreaterEqual(len(pairs), 3, ev)
            declared = _block(JE, f"je_space_race_{entry}")
            made = _block(TRIGGERS, f"sr_{entry}_choice_made")
            for var, mod in pairs:
                with self.subTest(event=ev, choice=var):
                    self.assertRegex(declared, r"modifier = " + mod + r"\s*value = \{\s*value = 0\s*if = \{\s*"
                                     r"limit = \{\s*has_variable = sr_active_" + entry + r"\s*has_variable = "
                                     + var + r"\s*\}")
                    self.assertIn(f"has_variable = {var}", made)

    def test_probe_results_are_recorded(self):
        text = _read("events", "probe_result_events.txt")
        self.assertNotRegex(text, r"add_modifier\s*=\s*\{\s*name\s*=\s*sr_probe_\w+_data")
        granted = set(re.findall(r"sr_grant_probe_data = \{ MODIFIER = (\w+) \}", text))
        defined = set(re.findall(r"^(sr_probe_\w+_data) = \{", MODIFIERS, re.M))
        self.assertEqual(granted, defined)
        sync = _block(EFFECTS, "sr_sync_probe_data")
        synced = set(re.findall(r"sr_sync_probe_data_base = \{ MODIFIER = (\w+)", sync))
        twins = set(re.findall(r"sr_sync_shared_probe_data = \{ MODIFIER = (\w+)", sync))
        # An international probe's partners hold each result's half-strength
        # twin (<modifier>_shared, sr_grant_probe_data), synced the same way.
        self.assertEqual(synced, defined)
        self.assertEqual(twins, defined)

    def test_colony_modifiers_are_recorded(self):
        # Each option records its specialization (sr_site_choose_spec), and
        # the entry declares it while the holder's <modifier>_held is set (1.15
        # scaling modifiers, #1404). A revolution's winner inherits the variables,
        # so nothing has to put the modifier back: no option adds one, and the
        # entry's backstop no longer lists them.
        text = _read("events", "space_race_colony_events.txt")
        self.assertNotRegex(text, r"je:je_space_race_solar_colonization\s*=\s*\{\s*add_modifier")
        granted = re.findall(r"\bsr_site_choose_spec = \{ MOD = (\w+) ", text)
        self.assertEqual(len(granted), 90)  # two for each of the 45 sites
        declared = _read("common", "journal_entries", "sr_sites_generated.txt")
        for modifier in granted:
            with self.subTest(modifier=modifier):
                self.assertRegex(declared, r"scaling_modifiers_while_active = \{\s*modifier = " + modifier
                                 + r"\s*value = \{\s*value = 0\s*if = \{\s*limit = \{ has_variable = "
                                 + modifier + r"_held \}")
        self.assertNotIn("sr_sync_solar_colonization_entry", EFFECTS)
        defined = set(re.findall(r"^(sr_colony_\w+) = \{", MODIFIERS, re.M))
        self.assertEqual(set(granted), defined)

if __name__ == "__main__":
    unittest.main()
