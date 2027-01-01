"""A megaproject site's month counts at the slower of two speeds: the method at the pulse and the one seen on a random day.

Goods are billed weekly and progress is added once a month, so a site on the 4-year method that stood on the 1-year
method for the pulse alone built in one year for about a quarter to two fifths of the goods (R3, 2027-01-01). The
tick queues a hidden country event on a day of the month drawn at random; it notes the site's method, and the next
tick credits the slower. These tests pin the queue, the sample, the seven wonders, and the sums.
"""

import re
import unittest

from test_megastructure_level_up import ON_ACTIONS, ROOT, WONDERS, _base, _block, _read

EFFECTS = ROOT / "common" / "scripted_effects" / "extra_effects.txt"
EVENTS = ROOT / "events" / "wonder_events.txt"
PMS = ROOT / "common" / "production_methods" / "extra_pms.txt"
SPEEDS = {"paused": 0.0, "slow": 0.25, "medium": 0.5, "fast": 1.0}
SHORTEST_MONTH = 28


def _strip(text):
    return re.sub(r"#[^\n]*", "", text)


def _tick():
    return _strip(_base())


def _event():
    return _block(_strip(_read(EVENTS)), r"^wonder_events\.40\s*=\s*\{")


def _credit(rate, method, seen):
    """The tick's `add`, run from the script's own lines, before the twelfth."""
    add = _block(_tick(), r"\badd\s*=\s*\{\s*value\s*=\s*b:building_\$WONDER\$_construction_site")
    sampled = _block(add, r"\bif\s*=\s*\{\s*limit\s*=\s*\{\s*has_variable\s*=\s*\$WONDER\$_speed_seen\s*\}")
    assert sampled is not None, "the tick ignores the sample"
    if seen is None:
        return rate
    for body in (_block(sampled, r"\bif\s*=\s*\{"), _block(sampled, r"\belse_if\s*=\s*\{")):
        limit = _block(body, r"\blimit\s*=\s*\{")
        if f"pm_$WONDER$_construction_{method} " not in limit:
            continue
        below = re.search(r"var:\$WONDER\$_speed_seen\s*<\s*([\d.]+)", limit)
        if below and not seen < float(below.group(1)):
            continue
        for factor in re.findall(r"\bmultiply\s*=\s*(\S+)", body):
            rate *= seen if factor.startswith("var:") else float(factor)
        break
    assert re.search(r"\bmax\s*=\s*var:\$WONDER\$_speed_seen", sampled)
    return min(rate, seen)


class TheSample(unittest.TestCase):
    def test_it_is_queued_on_any_day_before_the_next_pulse(self):
        days = [int(d) for d in re.findall(
            r"\b1\s*=\s*\{\s*trigger_event\s*=\s*\{\s*id\s*=\s*wonder_events\.40\s+days\s*=\s*(\d+)\s*\}\s*\}", _tick())]
        self.assertEqual(days, list(range(1, SHORTEST_MONTH)))

    def test_it_waits_on_a_country_event_with_no_trigger(self):
        event = _event()
        self.assertRegex(event, r"\btype\s*=\s*country_event\b")
        self.assertRegex(event, r"\bhidden\s*=\s*yes\b")
        self.assertNotRegex(event, r"\btrigger\s*=\s*\{")
        self.assertIn("save_scope_as = wonder_site_state", _tick())

    def test_it_covers_every_site_that_ticks(self):
        ticking = re.findall(r"generic_wonder_construction_base\s*=\s*\{\s*WONDER\s*=\s*(\w+)", _strip(_read(ON_ACTIONS)))
        sampled = re.findall(r"generic_wonder_sample_speed\s*=\s*\{\s*WONDER\s*=\s*(\w+)\s*\}", _event())
        self.assertEqual(sorted(sampled), sorted(ticking))
        self.assertEqual(sorted(sampled), sorted(WONDERS))

    def test_it_notes_each_methods_own_annual_progress(self):
        effect = _block(_strip(_read(EFFECTS)), r"^generic_wonder_sample_speed\s*=\s*\{")
        noted = {m: float(v) for m, v in re.findall(
            r"pm_\$WONDER\$_construction_(\w+)\s*\}\s*\}\s*set_variable\s*=\s*\{\s*name\s*=\s*\$WONDER\$_speed_seen\s+"
            r"value\s*=\s*([\d.]+)\s+days\s*=\s*40\s*\}", effect)}
        self.assertEqual({"paused": 0.0, **noted}, SPEEDS)
        self.assertRegex(effect, r"value\s*=\s*0\s+days\s*=\s*40")
        pms = _strip(_read(PMS))
        for wonder in WONDERS:
            for method, speed in SPEEDS.items():
                with self.subTest(wonder=wonder, method=method):
                    body = _block(pms, rf"^pm_{wonder}_construction_{method}\s*=\s*\{{")
                    found = re.search(rf"\bbuilding_annual_{wonder}_progress\s*=\s*([\d.]+)", body)
                    self.assertEqual(float(found.group(1)) if found else 0.0, speed)

    def test_it_is_used_once(self):
        tick = _tick()
        self.assertLess(tick.index("max = var:$WONDER$_speed_seen"), tick.index("remove_variable = $WONDER$_speed_seen"))


class TheCredit(unittest.TestCase):
    def test_a_steady_site_gets_the_plain_rate_at_any_staffing(self):
        for method, speed in SPEEDS.items():
            for staffed in (0, 0.01, 0.37, 0.99, 1):
                for seen in (speed, None):
                    with self.subTest(method=method, staffed=staffed, seen=seen):
                        self.assertEqual(_credit(speed * staffed, method, seen), speed * staffed)

    def test_a_switch_counts_at_the_slower_speed(self):
        for method, speed in SPEEDS.items():
            for seen in SPEEDS.values():
                for staffed in (0.5, 1):
                    with self.subTest(method=method, seen=seen, staffed=staffed):
                        self.assertAlmostEqual(_credit(speed * staffed, method, seen), min(speed, seen) * staffed)

    def test_a_stale_modifier_is_held_to_the_sample(self):
        # Just back on slow, the building's modifier still reading fast.
        self.assertEqual(_credit(1, "slow", 0.25), 0.25)


if __name__ == "__main__":
    unittest.main()
