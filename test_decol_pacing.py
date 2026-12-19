"""The pace of decolonization (proposal "Decolonization 1", 2026-12-19).

Planned Full Decolonization releases in stages, a collapse frees the territories under most pressure (its wave's
declarations offer no Fight), a severely unaccepted territory may declare during the lockout, and an entry with no
territory left doesn't fall. scripts/analysis/decol_pacing_sim.py models the cycle from the script's own figures; its
target is about 40 to 50 years for fifteen territories with no single day freeing more than a few.
"""

import importlib.util
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _load_sim():
    spec = importlib.util.spec_from_file_location("decol_pacing_sim", ROOT / "scripts/analysis/decol_pacing_sim.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _strip(text):
    return re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m[1] or "", text)


def _read(rel):
    return _strip((ROOT / rel).read_text(encoding="utf-8-sig"))


def _close(text, start):
    depth, i = 1, start
    while depth and i < len(text):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return i


def _block(text, pattern):
    m = re.search(pattern, text, re.M)
    assert m, pattern
    return text[m.end():_close(text, m.end())]


class TestPacingModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sim = _load_sim()

    def test_fifteen_territories_take_forty_to_fifty_years(self):
        p = self.sim.Params.from_script()
        s = self.sim.summarize(p, territories=15, pressured=9, runs=300)
        self.assertEqual(s["all_freed"], 300)
        self.assertGreaterEqual(s["median_years"], 40)
        self.assertLessEqual(s["median_years"], 50)

    def test_no_day_frees_more_than_a_few(self):
        p = self.sim.Params.from_script()
        for planned in (None, 10):
            s = self.sim.summarize(p, territories=15, pressured=9, runs=200, planned_at_year=planned)
            self.assertLessEqual(s["max_freed_one_day"], 3, planned)

    def test_the_old_planned_release_freed_everything_on_one_day(self):
        p = self.sim.Params.from_script(before=True)
        s = self.sim.summarize(p, territories=15, pressured=9, runs=20, planned_at_year=5)
        self.assertGreaterEqual(s["max_freed_one_day"], 10)


class TestPacingScript(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = _read("events/decolonization_events.txt")
        cls.decol = _read("common/scripted_effects/decolonization.txt")

    def test_planned_releases_in_stages(self):
        event = _block(self.events, r"^decolonization_events\.401\s*=\s*\{")
        option = event[event.index("decolonization_events.401.a"):event.index("decolonization_events.401.b")]
        self.assertNotIn("form_decolonized_country", option)
        self.assertIn("decol_planned_step = yes", option)
        step = _block(self.decol, r"^decol_planned_step\s*=\s*\{")
        self.assertEqual(step.count("form_decolonized_country = yes"), 1)
        self.assertIn("days = decol_planned_stage_days", step)
        self.assertIn("order_by = decol_iw_rise_order", step)
        pulse = _read("common/on_actions/extra_on_actions.txt")
        self.assertIn("decol_planned_step = yes", pulse)

    def test_wave_offers_no_fight(self):
        for event_id, option in (("70", "decolonization_events.70.c"), ("406", "decolonization_events.406.c")):
            event = _block(self.events, r"^decolonization_events\." + event_id + r"\s*=\s*\{")
            i = event.index("name = " + option)
            body = event[i:_close(event, i)]
            self.assertIn("decol_wave_left", body, option)

    def test_wave_size(self):
        self.assertIn("value = decol_wave_size",
                      _block(_read("common/scripted_effects/decolonization_war_effects.txt"), r"^decol_wave_start\s*=\s*\{"))

    def test_lockout_declarations(self):
        pulse = _read("common/on_actions/extra_on_actions.txt")
        m = re.search(r"has_variable = colonial_empire_collapsed_recently.*?decol_lockout_declaration_days", pulse, re.S)
        self.assertIsNotNone(m)
        self.assertIn("decol_iw_can_declare = yes", m[0])

    def test_no_territory_no_fall(self):
        bar = _read("common/scripted_progress_bars/extra_progress_bars.txt")
        self.assertEqual(bar.count("min = owner.colonial_stability_drift_floor"), 2)
        self.assertNotRegex(bar, r"min = colonial_stability_drift_floor")
        floor = _block(_read("common/script_values/colonial_empire_values.txt"), r"^colonial_stability_drift_floor\s*=\s*\{")
        self.assertIn("colonial_empire_holds_no_territory = yes", floor)

    def test_great_power_prefers_a_single_release(self):
        buttons = _read("common/scripted_buttons/colonial_empire_buttons.txt")

        def weight(name, gp):
            body = _block(buttons, r"^" + name + r"\s*=\s*\{")
            ai = _block(body, r"ai_chance\s*=\s*\{")
            total = 0
            for m in re.finditer(r"if = \{\s*limit = \{(.*?)\}\s*add = (-?\d+)", ai, re.S):
                cond, add = m[1], int(m[2])
                if "colonial_high_acceptance_count" in cond:
                    continue
                if "NOT = { country_rank >= rank_value:great_power }" in cond:
                    total += 0 if gp else add
                elif "country_rank >= rank_value:great_power" in cond:
                    total += add if gp else 0
                else:
                    total += add  # both pressures held
            return total

        self.assertLess(weight("ce_planned_decolonization", gp=True), weight("ce_release_colonial_territory", gp=True))


if __name__ == "__main__":
    unittest.main()
