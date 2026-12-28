# -*- coding: utf-8 -*-
"""The interstellar probe's drive, target and flight (owner's proposals, Space
race 2, 2026-12-18).

Pinned here:
- every drive option of space_race_events.8 queues the target event .170, and
  the antimatter and international ones set their variables;
- the transit's months in sr_interstellar_transit_goal match the targets'
  tooltips (132 and 185, a quarter off on antimatter);
- each target's four category weights add up to 100, and the tooltips print them;
- the results naming another star need the broad survey, and Proxima's is kept
  from Tau Ceti;
- the flight's events are fired by sr_probe_transit_month, which the waiting
  entry's pulse runs, and the entry's lost outcome comes before its data one;
- an international probe shares each result's half-strength twin, which the
  revolution sync restores.
"""

import re
import unittest

from je_test_helpers import entry_text, field
from test_space_race_reentry import _defn, _norm, _raw, _read

EVENTS = _read("events", "space_race_events.txt")
VALUES = _read("common", "script_values", "space_race_values.txt")
EFFECTS = _read("common", "scripted_effects", "space_race_effects.txt")
MODS = _read("common", "static_modifiers", "space_race_modifiers.txt")
MISC = _raw("localization", "english", "te_miscellaneous_l_english.yml")
JE_RAW = _raw("common", "journal_entries", "je_space_race.txt")

TARGETS = {
    None: (132, (40, 30, 20, 10)),
    "sr_probe_target_proxima": (132, (25, 25, 40, 10)),
    "sr_probe_target_tau_ceti": (185, (30, 25, 15, 30)),
}
CATS = ("dead_worlds", "astro_wonders", "biological", "intelligence")
TT = {None: "ALPHA", "sr_probe_target_proxima": "PROXIMA", "sr_probe_target_tau_ceti": "TAU_CETI"}


def _event(eid):
    return _defn(EVENTS, f"space_race_events.{eid}")


def _weight(cat, target):
    body = _defn(VALUES, f"sr_probe_weight_{cat}")
    value = int(re.search(r"^\s*value = (\d+)", body, re.M).group(1))
    if target:
        m = re.search(r"has_variable = " + target + r" \} value = (\d+)", body)
        if m:
            value = int(m.group(1))
    return value


def _loc(key):
    m = re.search(r"^ " + re.escape(key) + r':0 "(.*)"$', MISC, re.M)
    assert m, key
    return m.group(1)


class LaunchTests(unittest.TestCase):
    def test_every_drive_queues_the_target(self):
        options = re.findall(r"option = \{", _event(8))
        self.assertEqual(len(options), 3)
        self.assertEqual(_event(8).count("trigger_event = { id = space_race_events.170 days = 1 }"), 3)
        self.assertIn("sr_probe_drive_antimatter", _event(8))
        self.assertIn("sr_probe_international", _event(8))

    def test_transit_months_match_the_tooltips(self):
        goal = _norm(_defn(VALUES, "sr_interstellar_transit_goal"))
        self.assertIn("value = 132", goal)
        self.assertIn("has_variable = sr_probe_target_tau_ceti } value = 185", goal)
        self.assertIn("has_variable = sr_probe_drive_antimatter } multiply = 0.75", goal)
        for target, (months, _) in TARGETS.items():
            with self.subTest(target=target):
                text = _loc(f"SR_PROBE_TARGET_{TT[target]}_TT")
                self.assertIn(f"#v {months}#! months", text)
                self.assertIn(f"#v {round(months * 0.75)}#! with the antimatter drive", text)

    def test_weights_add_up_and_match_the_tooltips(self):
        for target, (_, weights) in TARGETS.items():
            with self.subTest(target=target):
                got = tuple(_weight(c, target) for c in CATS)
                self.assertEqual(got, weights)
                self.assertEqual(sum(got), 100)
                text = _loc(f"SR_PROBE_TARGET_{TT[target]}_TT")
                for w in weights:
                    self.assertIn(f"#v {w}%#!", text)


class ResultTests(unittest.TestCase):
    def test_categories_read_the_weights(self):
        body = _event(60)
        for c in CATS:
            self.assertIn(f"modifier = {{ value = sr_probe_weight_{c} }}", body)

    def test_star_named_results_are_gated(self):
        body = _norm(_event(60))
        for eid in (602, 607, 613, 622):
            self.assertIn(f"trigger = {{ sr_probe_broad_survey = yes }} trigger_event = {{ id = space_race_events.{eid} }}", body)
        self.assertIn("trigger = { NOT = { has_variable = sr_probe_target_tau_ceti } } "
                      "trigger_event = { id = space_race_events.601 }", body)


class FlightTests(unittest.TestCase):
    def test_flight_events_fire_from_the_pulse(self):
        month = _defn(EFFECTS, "sr_probe_transit_month")
        for eid in (171, 172, 173, 174):
            self.assertIn(f"trigger_event = {{ id = space_race_events.{eid} }}", month)
            self.assertIn("event_image", _event(eid))
        entry = entry_text(JE_RAW, "je_space_race_interstellar_results")
        self.assertIn("sr_probe_transit_month = yes", field(entry, "on_monthly_pulse"))

    def test_lost_outcome_first(self):
        entry = re.sub(r"#[^\n]*", "", entry_text(JE_RAW, "je_space_race_interstellar_results"))
        lost = entry.index("has_variable = sr_probe_lost")
        data = entry.index("var:sr_interstellar_transit_progress >= sr_interstellar_transit_goal")
        self.assertLess(lost, data)


class ShareTests(unittest.TestCase):
    def test_every_result_has_a_shared_twin_synced(self):
        sync = _defn(EFFECTS, "sr_sync_probe_data")
        for c in CATS:
            with self.subTest(c=c):
                self.assertIn(f"sr_probe_{c}_data_shared = {{", MODS)
                self.assertRegex(sync, rf"sr_sync_shared_probe_data = \{{ MODIFIER = sr_probe_{c}_data +\}}")
        grant = _defn(EFFECTS, "sr_grant_probe_data")
        self.assertIn("add_modifier = { name = $MODIFIER$_shared }", _norm(grant))

    def test_a_full_result_replaces_its_shared_twin(self):
        """The owner, 2026-12-25: a partner's own result comes to the same total in either order."""
        grant = _norm(_defn(EFFECTS, "sr_grant_probe_data"))
        self.assertIn("sr_drop_shared_probe_data = { MODIFIER = $MODIFIER$ }", grant)
        drop = _norm(_defn(EFFECTS, "sr_drop_shared_probe_data"))
        self.assertIn("remove_modifier = $MODIFIER$_shared", drop)
        self.assertIn("remove_variable = $MODIFIER$_shared_held", drop)
        # and the monthly sync never puts it back beside the full one
        sync = _norm(_defn(EFFECTS, "sr_sync_shared_probe_data"))
        self.assertIn("limit = { has_variable = $MODIFIER$_held } sr_drop_shared_probe_data", sync)
        self.assertIn("else = { sr_sync_probe_data_base = { MODIFIER = $MODIFIER$_shared } }", sync)


if __name__ == "__main__":
    unittest.main()
