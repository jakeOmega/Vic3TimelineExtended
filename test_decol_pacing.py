"""The pace of decolonization (proposal "Decolonization 1", 2026-12-19).

Planned Full Decolonization releases in stages, a collapse frees the three territories under most pressure (their
declarations offer no Fight) and then one at a time while stability would still fall (2026-12-28), a severely unaccepted territory may declare during the lockout, and an entry with no
territory left doesn't fall. scripts/analysis/decol_pacing_sim.py models the cycle from the script's own figures.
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

    def test_fifteen_territories_of_a_pressed_empire_take_about_two_decades(self):
        """Its stability always falls, so its collapse runs to the end; 40 to 50 years until 2026-12-28."""
        p = self.sim.Params.from_script()
        s = self.sim.summarize(p, territories=15, pressured=9, runs=300)
        self.assertEqual(s["all_freed"], 300)
        self.assertGreaterEqual(s["median_years"], 15)
        self.assertLessEqual(s["median_years"], 25)

    def test_no_day_frees_more_than_a_few(self):
        p = self.sim.Params.from_script()
        for planned in (None, 10):
            s = self.sim.summarize(p, territories=15, pressured=9, runs=200, planned_at_year=planned)
            self.assertLessEqual(s["max_freed_one_day"], 3, planned)

    def test_the_old_planned_release_freed_everything_on_one_day(self):
        p = self.sim.Params.from_script(before=True)
        s = self.sim.summarize(p, territories=15, pressured=9, runs=20, planned_at_year=5)
        self.assertGreaterEqual(s["max_freed_one_day"], 10)

    def _kept(self, territories, pressured, share, **kw):
        p = self.sim.Params.from_script(share=share, programmes=0.5, **kw)
        return self.sim.summarize(p, territories=territories, pressured=pressured, runs=100)["kept"]

    def test_the_first_country_is_usually_secure_and_a_weak_one_is_not(self):
        """Owner, 2026-12-28. The programmes and the rest at +0.65 a month in every case."""
        self.assertEqual(self._kept(28, 17, 1.0, other=0.65)[40], 28)
        self.assertLessEqual(self._kept(7, 4, 0.05, other=0.65)[30], 1)
        # An empire as large and as unaccepted as Britain's of 1952: 44 territories beside 20 states at
        # home, 40 of them 0.6 of the way down to 0
        first, second, third = (self._kept(44, 40, share, other=0.65, people=0.6, metropole=20)
                                for share in (1.0, 0.6, 0.35))
        self.assertGreaterEqual(first[40], 40)
        self.assertGreater(first[40], second[40] + 10)
        self.assertGreater(second[40], third[40])

    def test_a_law_moves_the_bar_by_degree(self):
        """Britain's colonies in the 1946 start: 0.38 of the way down from 40 to 0 under Cultural Exclusion, 0.88 under
        Cultural Citizenship, 20 acceptance lower. With a line at 20 the term went from 0 to -11 between the two."""
        p = self.sim.Params.from_script()
        before, after = 0.38 * p.low_acceptance, 0.88 * p.low_acceptance
        self.assertLess(before, -0.5)
        self.assertGreater(after - before, -2)

    def test_acceptance_does_not_count_colonies(self):
        """Owner, 2027-01-01: an empire's size counts through overextension alone. France's 27 well accepted colonies gave
        +13.5 a month."""
        def change(held, accepted, metropole=None):
            p = self.sim.Params.from_script(share=0.5, people=0.5, accepted=accepted, metropole=metropole)
            return p.uncapped(held, 0 if accepted else held)
        for accepted in (0.0, 0.5, 1.0):
            self.assertAlmostEqual(change(5, accepted), change(50, accepted))
        self.assertAlmostEqual(change(27, 1.0), 1)
        self.assertLess(change(50, 1.0, metropole=20), change(20, 1.0, metropole=20))

    def test_the_prestige_line_reads_the_script(self):
        values = _read("common/script_values/colonial_empire_values.txt")
        term = " ".join(_block(values, r"^colonial_stability_term_prestige\s*=\s*\{").split())
        self.assertIn("value = colonial_prestige_share multiply = { value = colonial_prestige_gain "
                      "subtract = colonial_prestige_loss } add = colonial_prestige_loss", term)
        p = self.sim.Params.from_script(share=0.5)
        self.assertEqual(p.drift(0, 0), 0)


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

    def test_a_collapse_can_be_fought_from_its_first_territory(self):
        """Owner, 2026-12-28. Only the limit of three wars at once closes it."""
        for event_id, option in (("70", "decolonization_events.70.c"), ("406", "decolonization_events.406.c")):
            event = _block(self.events, r"^decolonization_events\." + event_id + r"\s*=\s*\{")
            i = event.index("name = " + option)
            body = event[i:_close(event, i)]
            self.assertNotIn("decol_wave", body, option)
            self.assertIn("decol_iw_has_free_slot = yes", body, option)

    def test_a_collapse_goes_on_while_stability_would_fall(self):
        effects = _read("common/scripted_effects/decolonization_war_effects.txt")
        step = " ".join(_block(effects, r"^decol_wave_step\s*=\s*\{").split())
        more = step[step.index("limit = { has_variable = decol_wave_more }"):]
        self.assertLess(more.index("remove_variable = decol_wave_left"), more.index("decolonization_events.70"))
        self.assertIn("NOT = { has_journal_entry = je_colonial_empire } var:decol_wave_drift < 0 "
                      "any_scope_state = { decol_wave_candidate = yes }", more)
        self.assertIn("name = decol_wave_wait days = decol_wave_more_days", more)
        self.assertNotIn("is_ai", step)
        pulse = " ".join(_read("common/on_actions/extra_on_actions.txt").split())
        at = pulse.index("limit = { has_variable = decol_wave_more }")
        for gate in ("NOT = { has_variable = decol_wave_wait }", "NOT = { has_variable = decol_wave_unanswered }",
                     "colonial_empire_no_offer_pending = yes", "NOT = { colonial_in_own_civil_war = yes }",
                     "trigger_event = { id = decolonization_events.77 }"):
            self.assertIn(gate, pulse[at:at + 700])
        end = _block(effects, r"^decol_wave_end\s*=\s*\{")
        for name in set(re.findall(r"decol_wave_(?:left|more|wait|drift|unanswered)\b", step)):
            self.assertIn("remove_variable = " + name, end)

    def test_a_release_in_the_wave_does_not_stop_it(self):
        """Conceding gives +1 stability a month for months: read as the empire's own, the first release would end
        the collapse. In the wave none is given, and one left from before is taken out of the figure."""
        wave = " ".join(_block(_read("common/script_values/decol_pacing_values.txt"),
                               r"^decol_wave_drift_now\s*=\s*\{").split())
        modifiers = _read("common/static_modifiers/extra_modifiers.txt")
        for name, sign in (("positive", 1), ("negative", -1)):
            m = re.search(r"country_colonial_stability_drift_add = (-?[\d.]+)",
                          _block(modifiers, rf"^colonial_stability_{name}_event\s*=\s*\{{"))
            self.assertEqual(float(m[1]), sign)
            self.assertIn(f"has_modifier = colonial_stability_{name}_event }} add = {-sign}", wave)
        files = {"decol_iw_choice_concede": "decolonization_war_effects", "decol_iw_choice_negotiate":
                 "decolonization_war_effects", "decol_home_rule": "decolonization",
                 "decol_chosen_release_rewards": "decolonization"}
        for effect, rel in files.items():
            body = " ".join(_block(_read(f"common/scripted_effects/{rel}.txt"), rf"^{effect}\s*=\s*\{{").split())
            self.assertEqual(body.count("name = colonial_stability_positive_event"),
                             body.count("limit = { decol_wave_running = no } add_modifier = { name = "
                                        "colonial_stability_positive_event"), effect)

    def test_the_model_of_a_collapse_that_stops(self):
        p = self.sim_params(share=0.6)
        self.assertTrue(p.wave_goes_on(17, 17))
        self.assertFalse(p.wave_goes_on(11, 0))

    @staticmethod
    def sim_params(**kw):
        return _load_sim().Params.from_script(other=0.65, programmes=0.5, **kw)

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
                if "country_rank >= rank_value:great_power" in cond:
                    total += add if gp else 0
                else:
                    total += add  # both pressures held
            return total

        self.assertLess(weight("ce_planned_decolonization", gp=True), weight("ce_release_colonial_territory", gp=True))


if __name__ == "__main__":
    unittest.main()
