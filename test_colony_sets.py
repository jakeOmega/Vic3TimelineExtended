"""Colony sets, free colony confederations (#2061), Leg Out (#2419) and Next
Windows under By Hand (#2390): the shapes the generators and the hand-written
script must keep."""
import os
import re
import sys
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REPO, "scripts", "generators"))

import gen_solar_sites as gss  # noqa: E402


def _read(path):
    with open(os.path.join(REPO, path), encoding="utf-8-sig") as f:
        return f.read()


EVENTS = _read("events/space_race_events.txt")
EFFECTS = _read("common/scripted_effects/sr_sites_generated.txt")
TRIGGERS = _read("common/scripted_triggers/sr_sites_generated.txt")


class ColonySetsTest(unittest.TestCase):
    def test_every_world_is_in_a_set_besides_the_whole_system(self):
        """Mercury and Venus share a panel location, not a set, so only the whole
        system's set holds their sites."""
        grouped = {s.key for cs in gss.COLONY_SETS if cs.key != "system" for s in cs.sites}
        self.assertEqual({s.key for s in gss.SITES} - grouped,
                         {"mercury", "venus", "caloris", "rachmaninoff", "maat_mons", "maxwell_montes"})
        self.assertEqual(len(next(cs for cs in gss.COLONY_SETS if cs.key == "system").sites), len(gss.SITES))

    def test_each_set_fires_its_event_once_a_country(self):
        for cs in gss.COLONY_SETS:
            with self.subTest(set=cs.key):
                self.assertRegex(EFFECTS, rf"NOT = {{ has_variable = sr_set_done_{cs.key} }} sr_holds_set_{cs.key} = yes }}\s*"
                                 rf"set_variable = {{ name = sr_set_done_{cs.key} value = yes }}\s*"
                                 rf"trigger_event = {{ id = space_race_events\.{cs.event} popup = yes }}")
                body = re.search(rf"(?ms)^space_race_events\.{cs.event} = {{.*?^}}", EVENTS).group(0)
                self.assertIn(f"sr_holds_set_{cs.key} = yes", body)
                holds = re.search(rf"(?ms)^sr_holds_set_{cs.key} = {{(.*?)^}}", TRIGGERS).group(1)
                self.assertEqual(sorted(re.findall(r"sr_site_holder_(\w+) \?= this", holds)),
                                 sorted(s.key for s in cs.sites))
                # A second set renews the term rather than stacking it.
                for name in ("sr_set_celebration", "sr_set_network"):
                    self.assertRegex(body, rf"remove_modifier = {name }\s*}}\s*add_modifier = {{ name = {name} ")


class ConfederationTest(unittest.TestCase):
    def test_forms_at_two_free_colonies_and_dissolves_below(self):
        for world, event in gss.CONFED_EVENTS.items():
            with self.subTest(world=world):
                self.assertIn(f"limit = {{ sr_world_free_count_{world} >= 2 NOT = {{ has_global_variable = sr_confed_{world} }} }}",
                              EFFECTS)
                self.assertIn(f"trigger_event = {{ id = space_race_events.{event} popup = yes }}", EFFECTS)
                self.assertIn(f"limit = {{ sr_world_free_count_{world} < 2 has_global_variable = sr_confed_{world} }}", EFFECTS)
                for site in gss.world_sites(world):
                    self.assertIn(f"sr_confed_supplies_other_{site.key} = yes", EFFECTS)

    def test_the_monthly_step_runs_after_the_worlds(self):
        monthly = re.search(r"(?ms)^sr_sites_global_monthly = {.*?^}", _read("common/scripted_effects/sr_site_effects.txt")).group(0)
        self.assertLess(monthly.index("sr_sites_monthly = yes"), monthly.index("sr_world_groups_monthly = yes"))


class LegOutTest(unittest.TestCase):
    def test_every_rapid_leg_reads_the_order(self):
        """#2419: no rapid leg is chosen without Leg Out at Fast."""
        values = _read("common/script_values/sr_fleets_generated.txt")
        rapid = re.findall(r"limit = {[^{}]*sr_fl_\d_pace (?:=|>=) \d\.5 [^{}]*?} value = sr_leg_\w+_rapid_", values)
        rapid += re.findall(r"limit = {[^{}]*sr_fl_\d_pace (?:=|>=) \d\.5 [^}]*?{[^{}]*}[^{}]*} value = sr_leg_\w+_rapid_", values)
        self.assertTrue(rapid)
        for line in rapid:
            self.assertRegex(line, r"sr_fl_\d_flies_fast = yes")
        self.assertNotRegex(values, r"sr_fl_\d_pace (?:=|>=) \d\.5 sr_fl_\d_dv_value")


class ByHandWindowsTest(unittest.TestCase):
    def test_by_hand_never_shows_the_premium(self):
        display = _read("common/script_values/sr_sites_display_generated.txt")
        states = re.findall(r"(?ms)^sr_disp_win_state_\w+ = {\n.*?^}", display)
        self.assertTrue(states)
        for state in states:
            with self.subTest(state=state.split(" ", 1)[0]):
                self.assertLess(state.index("sr_disp_cf_by_hand = 1 } value = 2"), state.index("value = 3"))


if __name__ == "__main__":
    unittest.main()
