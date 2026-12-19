"""Nuclear fallout and nuclear cooling (system improvement proposals, Nuclear weapons item 3; owner, 2026-12-18).

A strike spreads fallout to the struck state's land neighbours and adds dust to the world's reflector stock, the
same stock Stratospheric Aerosol Injection feeds (test_gw_geoengineering.py runs the stock's monthly step). Climate
Dislocation reads the felt temperature without its floor, so a war's dust can cool the world below 0 for it, and
termination shock is the dislocation gap whatever opened it: environmentalism_events.24 only announces a warm gap
that opened quickly. None of this is visible to the engine's log if it comes apart, so this pins the wiring, the
figures the loc types, and runs the yearly announcement rule on three paths.
"""

import re
import unittest
from pathlib import Path

from test_tax_code_rule import load

ROOT = Path(__file__).resolve().parent
FALLOUT = "common/scripted_effects/nuclear_fallout_effects.txt"
FALLOUT_VALUES = "common/script_values/nuclear_fallout_values.txt"
STRIKES = "common/scripted_effects/extra_effects.txt"
MODIFIERS = "common/static_modifiers/extra_modifiers.txt"
DISLOCATION_VALUES = "common/script_values/climate_dislocation_values.txt"
AEROSOL = "common/script_values/global_warming_aerosol_values.txt"


def _text(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")


def _squash(s):
    return re.sub(r"\s+", " ", s)


def _block(path, name):
    text = _text(path)
    start = text.index(f"\n{name} = {{") + 1
    return _squash(text[start: text.index("\n}", start) + 2])


def _loc(key):
    for path in sorted((ROOT / "localization/english").glob("*_l_english.yml")):
        m = re.search(rf'(?m)^ {re.escape(key)}:\d+ "(.*)"', path.read_text(encoding="utf-8-sig"))
        if m:
            return m.group(1)
    raise AssertionError(f"no loc for {key}")


class StrikeWiring(unittest.TestCase):
    def test_both_strikes_spread_fallout_behind_one_tooltip_line(self):
        for strike, dust in (("nuclear_industrial_strike", "gw_nuclear_dust_city"),
                             ("nd_counterforce_strike_damage", "gw_nuclear_dust_counterforce")):
            body = _block(STRIKES, strike)
            self.assertIn(f"custom_tooltip = {{ text = nd_fallout_tt nd_fallout_spread = {{ DUST = {dust} }} }}", body,
                          strike)
            # After the struck state's own deaths, so the neighbours' kills are booked separately.
            self.assertLess(body.index("te_demog_note_kills"), body.index("nd_fallout_spread"), strike)
        values = load(AEROSOL)
        self.assertGreater(float(values["gw_nuclear_dust_city"]), float(values["gw_nuclear_dust_counterforce"]))
        self.assertTrue(_loc("nd_fallout_tt"))

    def test_dust_only_under_the_climate_rule(self):
        body = _block(FALLOUT, "nd_reflector_add_dust")
        self.assertIn("limit = { has_game_rule = global_warming_enabled }", body)
        self.assertIn("change_global_variable = { name = gw_g_reflector_inflow add = $DUST$ }", body)

    def test_fallout_refreshes_rather_than_stacks_and_books_its_dead(self):
        body = _block(FALLOUT, "nd_fallout_spread")
        self.assertIn("if = { limit = { has_modifier = nuclear_fallout } remove_modifier = nuclear_fallout } "
                      "add_modifier = { name = nuclear_fallout days = very_short_modifier_time is_decaying = yes }", body)
        self.assertLess(body.index("te_demog_note_kills = { VALUE = nd_fallout_killed_population }"),
                        body.index("kill_population_percent_in_state"))
        share = re.search(r"kill_population_percent_in_state = \{ percent = ([\d.]+)", body).group(1)
        killed = load(FALLOUT_VALUES)["nd_fallout_killed_population"]
        self.assertEqual(killed["multiply"], share)
        self.assertIn(f"killing {float(share):.0%} of its people", _loc("nd_fallout_tt"))

    def test_the_grievance_spares_the_striker_and_the_struck(self):
        body = _block(FALLOUT, "nd_fallout_spread")
        for striker in ("scope:nd_current_strike_launcher", "scope:attacking_country"):
            self.assertIn(f"NOT = {{ THIS = {striker} }} NOT = {{ THIS = scope:nd_fallout_source.owner }} "
                          f"NOT = {{ has_variable = nd_fallout_grieved }} }} "
                          f"set_variable = {{ name = nd_fallout_grieved value = yes days = 1 }} "
                          f"change_relations = {{ country = {striker} value = nd_fallout_relations }}", body)
        relations = int(load(FALLOUT_VALUES)["nd_fallout_relations"])
        self.assertLess(relations, 0)
        self.assertIn(f"loses #R {-relations}#! relations with the striker", _loc("nd_fallout_tt"))

    def test_the_modifier_is_lesser_than_the_aftermath(self):
        mods = load(MODIFIERS)
        fallout, aftermath = mods["nuclear_fallout"], mods["nuclear_strike_aftermath"]
        self.assertLess(float(fallout["state_mortality_mult"]), float(aftermath["state_mortality_mult"]))
        self.assertGreater(float(fallout["state_standard_of_living_add"]),
                           float(aftermath["state_standard_of_living_add"]))
        for key in ("nuclear_fallout", "nuclear_fallout_desc"):
            self.assertTrue(_loc(key))


class ShockAnnouncement(unittest.TestCase):
    """The yearly rule in gw_dislocation_yearly_effect, run on the paths the proposal names."""

    @classmethod
    def setUpClass(cls):
        values = load(DISLOCATION_VALUES)
        cls.rate = float(values["gw_dislocation_rate_base"])
        cls.min_gap = float(values["gw_shock_min_gap"])
        cls.min_rise = float(values["gw_shock_min_rise"])

    def run_years(self, felt_by_year):
        """felt_by_year: the felt temperature at each yearly step. Returns the years the event fires."""
        adapted, last, fired, cooldown = felt_by_year[0], None, [], 0
        for year, felt in enumerate(felt_by_year):
            gap = felt - adapted
            rise = 0 if last is None else gap - last
            if gap >= self.min_gap and rise >= self.min_rise and cooldown <= 0:
                fired.append(year)
                cooldown = 10
            cooldown -= 1
            last = gap
            adapted += self.rate * (felt - adapted)
        return fired

    def test_steady_warming_announces_nothing(self):
        self.assertEqual(self.run_years([0.03 * y for y in range(120)]), [])

    def test_the_end_of_a_long_mask_announces_once(self):
        # Warming at 2.9 °C, held at 1.5 °C for thirty years, then the injection stops and the mask decays.
        felt = [1.5] * 30 + [2.4, 2.75, 2.85, 2.9] + [2.9] * 20
        self.assertEqual(self.run_years(felt), [30])

    def test_a_war_s_dust_announces_nothing(self):
        # A degree of dust at 1.0 °C: two cold years, then back to where the country is still adapted.
        felt = [1.0] * 10 + [0.0, 0.6, 0.85, 0.95] + [1.0] * 20
        self.assertEqual(self.run_years(felt), [])

    def test_the_felt_temperature_for_dislocation_has_no_floor(self):
        values = load("common/script_values/extra_script_values.txt")
        self.assertEqual(values["gw_felt_temperature_signed"],
                         {"value": "gw_unmasked_temperature", "subtract": "gw_aerosol_mask"})
        text = _text(DISLOCATION_VALUES)
        self.assertNotIn("temperature_anomaly_display", re.sub(r"(?m)#.*$", "", text))


if __name__ == "__main__":
    unittest.main()
