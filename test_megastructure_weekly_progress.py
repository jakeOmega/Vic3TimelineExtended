"""Megaproject sites build by the week, as their inputs are billed.

Progress was added once a month, so a site on the 4-year method that stood on the 1-year method for that one day built
in one year for about a quarter to two fifths of the goods (2027-01-01). The seven-day country pulse now fires a state
event on every state with a site. These tests pin that wiring, ROOT being the state, and the sums of a year.
"""

import math
import re
import unittest

from test_megastructure_level_up import EVENTS, ON_ACTIONS, ROOT, WONDERS, _base, _block, _read

PULSE = ROOT / "events" / "te_construction_market_pulse_events.txt"
WEEKS_A_YEAR = 365 / 7


def _strip(text):
    return re.sub(r"#[^\n]*", "", text)


class TheWeeklyPulse(unittest.TestCase):
    def setUp(self):
        self.event = _block(_strip(_read(EVENTS)), r"^wonder_events\.40\s*=\s*\{")
        self.pulse = _block(_strip(_read(PULSE)), r"^te_construction_market_pulse_events\.3\s*=\s*\{")

    def test_it_fires_undelayed_on_every_state_with_a_site(self):
        states = _block(self.pulse, r"\bevery_scope_state\s*=\s*\{")
        self.assertEqual(sorted(re.findall(r"has_building\s*=\s*building_(\w+)_construction_site", states)), sorted(WONDERS))
        # A delayed state event never runs.
        self.assertRegex(states, r"trigger_event\s*=\s*\{\s*id\s*=\s*wonder_events\.40\s*\}")

    def test_the_event_is_a_state_event_that_builds_all_seven(self):
        self.assertRegex(self.event, r"\btype\s*=\s*state_event\b")  # ROOT, which the multipliers read
        self.assertNotRegex(self.event, r"\btrigger\s*=\s*\{")
        built = re.findall(r"generic_wonder_construction_base\s*=\s*\{\s*WONDER\s*=\s*(\w+)", self.event)
        self.assertEqual(sorted(built), sorted(WONDERS))

    def test_nothing_builds_by_the_month_as_well(self):
        self.assertNotIn("generic_wonder_construction_base", _strip(_read(ON_ACTIONS)))


class TheYear(unittest.TestCase):
    def test_a_staffed_site_takes_its_methods_years(self):
        add = _block(_strip(_base()), r"\badd\s*=\s*\{\s*value\s*=\s*b:building_\$WONDER\$_construction_site")
        for annual, years in ((1, 1), (0.5, 2), (0.25, 4)):
            week = annual
            for op, n in re.findall(r"\b(multiply|divide|ceiling)\s*=\s*(\w+)", add):
                week = math.ceil(week) if op == "ceiling" else week * int(n) if op == "multiply" else week / int(n)
            with self.subTest(annual=annual):
                self.assertAlmostEqual(math.ceil(1 / week) / WEEKS_A_YEAR, years, delta=0.03 * years)


if __name__ == "__main__":
    unittest.main()
