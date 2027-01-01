"""The census's runaway tripwire, TE_SELF_CHECK demog_runaway (2026-11-06).

The first 1.15 observer game reached 1923 with East Bengal holding some 9e15 people and every census sum there wrapped
at the script's fixed-point limit; nothing in the saves or logs dated the onset. te_debug_demog_runaway_selfcheck
(te_debug_demog_effects.txt) logs the first census at which a state shows a sign of a runaway, once a state, so the next
run dates it. These tests run the real effect through the registry's interpreter (with the console's effects, whose
debug_log lines it records) on the figures the saves held: East Bengal and Sindh trip it, the sane states of a 2020, a
1940 and the 1926 save don't.
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

from test_demographics_registry import (  # noqa: E402  (helpers only: no TestCase)
    CONSOLE_EFFECTS, _block, _ConsoleEngine, _text)

CHECK = "te_debug_demog_runaway_selfcheck"

# A sane state at its census under Full: Jiangxi (ZHO) in the 1926 autosave, rounded.
SANE = {
    "te_dg_walk_pop": 52_460_000.0, "te_dg_walk_pop_prev": 52_090_000.0, "te_dg_year": 1926.0,
    "te_dg_provinces": 40.0, "te_dg_e0": 40.0, "te_dg_e0_own": 40.0, "te_dg_cbr": 36.0, "te_dg_cdr": 28.0, "te_dg_net_migration": -20_000.0,
    "te_dg_in_crowd": 0.0, "te_dg_m_inf": 0.86, "te_dg_mb": -0.36, "te_dg_md": -0.73, "te_dg_tb_b": 0.68,
    "te_dg_tb_d": 0.40, "te_dg_os_b": 0.0, "te_dg_os_d": 0.31, "te_dg_q_b": -0.025, "te_dg_q_d": 0.0,
    "te_dg_rate_clamp_d": 0.0, "te_dg_stepped": 1.0,
}
# Sign 6 alone: crowding over 5 in a state whose births over deaths add a twentieth in the year (2027-01-01: growth too)
def _packed(state, crowding=5.1, natural=0.05):
    people = state["te_dg_walk_pop_prev"] * (1 + natural) + state["te_dg_net_migration"]
    return {**state, "te_dg_in_crowd": crowding, "te_dg_walk_pop": people}


# Sindh (F48) in the 1923-01-01 autosave: 1.19 billion people, still in range, with a collapsed life table.
SINDH = {**SANE, "te_dg_walk_pop": 1_191_971_667.0, "te_dg_walk_pop_prev": 1_279_442_741.0, "te_dg_year": 1922.0,
         "te_dg_provinces": 32.0, "te_dg_e0_own": 0.5, "te_dg_cbr": 0.0, "te_dg_cdr": -473.61,
         "te_dg_net_migration": -10_513_204.607, "te_dg_in_crowd": 91.343, "te_dg_m_inf": 96.7, "te_dg_mb": -0.887,
         "te_dg_md": -1.308, "te_dg_tb_b": 0.0, "te_dg_tb_d": -6.946, "te_dg_os_b": -0.099, "te_dg_os_d": 0.308,
         "te_dg_rate_clamp_d": 1.0}
# East Bengal (BGL) in the same save: the walk's sum wrapped.
EAST_BENGAL = {**SANE, "te_dg_walk_pop": -57_239_296_867_066.9, "te_dg_walk_pop_prev": 41_298_817_440_303.55,
               "te_dg_e0_own": 0.5, "te_dg_md": -1.277, "te_dg_mb": -0.326}


def _engine(state, full=True, prov_step=0.0):
    """A state's census variables and locals as the check finds them; prov_step None: the state held no census before
    this one, so te_debug_demog_province_change set no te_dg_prov_step."""
    eng = _ConsoleEngine({}, triggers={"te_demog_effects_run": full})
    eng.effects["debug_log_scopes"] = ""  # the scopes' dump after the line: nothing to check here
    eng.vars.update(state)
    if prov_step is not None:
        eng.locals["te_dg_prov_step"] = prov_step
    return eng


def _verdicts(eng):
    return [text for text, _ in eng.logs if "demog_runaway" in text]


class TestTripwire(unittest.TestCase):
    def run_check(self, state, **kw):
        eng = _engine(state, **kw)
        eng.call(CHECK)
        return eng

    def assert_trips(self, state, why, **kw):
        eng = self.run_check(state, **kw)
        self.assertEqual(eng.vars.get("te_dg_chk_runaway"), why)
        self.assertEqual(len(_verdicts(eng)), 1)
        self.assertTrue(_verdicts(eng)[0].startswith("TE_SELF_CHECK BROKEN demog_runaway why="))
        return eng

    def assert_quiet(self, state, **kw):
        eng = self.run_check(state, **kw)
        self.assertNotIn("te_dg_chk_runaway", eng.vars)
        self.assertNotIn("te_dg_chk_runaway_year", eng.vars)
        self.assertEqual(_verdicts(eng), [])

    def test_a_sane_state_is_quiet(self):
        self.assert_quiet(SANE)

    def test_the_sane_extremes_of_three_saves_are_quiet(self):
        """The largest state of a 2020 save (128 million), the most crowded of a 1940 one (Travancore, 1.64), the
        largest births term of a 2020 one (Turkmenia, 4.05), and a state whose deaths term sits below -1 only because
        war lines on top offset it (Queensland, the Philippines' share, 1926)."""
        for state in ({**SANE, "te_dg_walk_pop": 128_000_000.0, "te_dg_walk_pop_prev": 127_000_000.0},
                      {**SANE, "te_dg_in_crowd": 1.64, "te_dg_m_inf": 1.542, "te_dg_e0": 28.1},
                      {**SANE, "te_dg_mb": 4.053},
                      {**SANE, "te_dg_md": -1.565, "te_dg_os_d": 1.02, "te_dg_walk_pop": 24_919.0,
                       "te_dg_walk_pop_prev": 27_520.0}):
            with self.subTest(state=state):
                self.assert_quiet(state)

    def test_east_bengal_trips_on_the_wrapped_sum(self):
        self.assert_trips(EAST_BENGAL, 1)

    def test_sindh_trips_on_its_size_and_its_rates_alone_would_too(self):
        self.assert_trips(SINDH, 2)
        # the same rates in a state of 20 million: the life table had collapsed whatever the size
        self.assert_trips({**SINDH, "te_dg_walk_pop": 20_000_000.0, "te_dg_walk_pop_prev": 19_000_000.0}, 4)

    def test_half_a_billion_people(self):
        self.assert_trips({**SANE, "te_dg_walk_pop": 600_000_000.0, "te_dg_walk_pop_prev": 550_000_000.0}, 2)

    def test_tenfold_in_a_year_without_a_province_change(self):
        jump = {**SANE, "te_dg_walk_pop": 1_300_000.0, "te_dg_walk_pop_prev": 99_000.0}
        self.assert_trips(jump, 3)
        # a merge changes the provinces (Rio Negro's thirteenfold in the 1940 save), and a first census has no record
        self.assert_quiet(jump, prov_step=9.0)
        self.assert_quiet(jump, prov_step=None)
        # from fewer than 10,000 people a tenfold rise says nothing
        self.assert_quiet({**SANE, "te_dg_walk_pop": 90_000.0, "te_dg_walk_pop_prev": 8_000.0})

    def test_sign_3_skips_a_tenfold_rise_that_is_mostly_migration(self):
        """#1933: the three sign-3 lines of the owner's 1.15.2 USA game were states flooded by arrivals, with sane
        rates: net migration 1.00 to 1.06 of the rise. Sign 3 stands aside there as sign 5 does."""
        mindanao = {**SANE, "te_dg_walk_pop": 1_466_401.0, "te_dg_walk_pop_prev": 141_277.0, "te_dg_provinces": 3.0,
                    "te_dg_e0": 35.18, "te_dg_cbr": 1.71, "te_dg_cdr": 7.36, "te_dg_net_migration": 1_398_204.0,
                    "te_dg_in_crowd": 0.107, "te_dg_m_inf": 1.094}
        cape = {**SANE, "te_dg_walk_pop": 351_990.0, "te_dg_walk_pop_prev": 18_287.0, "te_dg_provinces": 1.0,
                "te_dg_e0": 42.60, "te_dg_cbr": 0.53, "te_dg_cdr": 2.19, "te_dg_net_migration": 346_237.0}
        gold_coast = {**SANE, "te_dg_walk_pop": 480_277.0, "te_dg_walk_pop_prev": 11_553.0, "te_dg_provinces": 1.0,
                      "te_dg_e0": 36.10, "te_dg_cbr": 0.0, "te_dg_cdr": 0.28, "te_dg_net_migration": 470_116.0}
        for state in (mindanao, cape, gold_coast):
            with self.subTest(people=state["te_dg_walk_pop"]):
                self.assert_quiet(state)
        # a tenfold rise that is half migration still trips: the other half is births no census should make
        rise = mindanao["te_dg_walk_pop"] - mindanao["te_dg_walk_pop_prev"]
        self.assert_trips({**mindanao, "te_dg_net_migration": 0.5 * rise}, 3)
        # three quarters is the bound, as sign 5's
        self.assert_quiet({**mindanao, "te_dg_net_migration": 0.75 * rise})
        self.assert_trips({**mindanao, "te_dg_net_migration": 0.74 * rise}, 3)
        # the skip only stands sign 3 aside: the signs after it still read the state
        self.assert_trips(_packed(mindanao), 6)
        self.assert_trips({**mindanao, "te_dg_e0_own": 4.9}, 4)

    def test_each_sign_on_its_own(self):
        for change, why in (({"te_dg_e0_own": 4.9}, 4), ({"te_dg_ed_clamp_d": 1.0, "te_dg_cdr": 4.9}, 5),
                            (_packed(SANE), 6), ({"te_dg_mb": 10.5}, 7)):
            with self.subTest(change=change):
                self.assert_trips({**SANE, **change}, why)

    def test_sign_6_needs_growth_of_the_states_own(self):
        """2027-01-01: the Trucial Coast of a 2026 start tripped at 11.5 million people on five units of farmland, growing
        1.25% a year. A city state is packed for good; a runaway also grows by its own births."""
        trucial = {**SANE, "te_dg_walk_pop": 11_620_000.0, "te_dg_walk_pop_prev": 11_476_500.0,
                   "te_dg_net_migration": 50_000.0, "te_dg_in_crowd": 9.7, "te_dg_provinces": 3.0}
        self.assert_quiet(trucial)
        # a boom of arrivals, or people who came with land, is not its own growth
        boom = {**trucial, "te_dg_walk_pop": 13_000_000.0}
        self.assert_quiet({**boom, "te_dg_net_migration": 1_300_000.0})
        self.assert_quiet({**boom, "te_dg_land_net": 1_300_000.0})
        self.assert_trips(boom, 6)
        # 4% is the bound, and the crowding still counts
        self.assert_trips(_packed(trucial, natural=0.041), 6)
        self.assert_quiet(_packed(trucial, natural=0.039))
        self.assert_quiet(_packed(trucial, crowding=4.9))

    def test_sign_4_stands_aside_in_a_famine_and_after_a_change_of_land(self):
        """2026-12-22: the AI run of 1836-1900 logged 21 states with a life expectancy under 5, none a runaway: small
        starving states losing people, and states that had just gained or lost most of their land."""
        guarded = {**SANE, "te_dg_rate_guard": 2.0}
        lahej = {**guarded, "te_dg_walk_pop": 78_749.0, "te_dg_walk_pop_prev": 88_203.0, "te_dg_e0_own": 1.81,
                 "te_dg_cbr": 0.02, "te_dg_cdr": 91.43, "te_dg_net_migration": -1_026.0, "te_dg_sev_share": 0.6}
        zambia = {**guarded, "te_dg_walk_pop": 4_117.0, "te_dg_walk_pop_prev": 4_469.0, "te_dg_e0_own": 2.43,
                  "te_dg_sev_share": 0.6}
        self.assert_quiet(lahej)
        self.assert_quiet(zambia)
        # with nobody much starving there is no famine to explain it
        self.assert_trips({**lahej, "te_dg_sev_share": 0.04}, 4)
        self.assert_trips({**zambia, "te_dg_sev_share": 0.04}, 8)
        # a starving state that grows is a runaway
        self.assert_trips({**lahej, "te_dg_walk_pop": 95_000.0}, 4)
        # land: at the census that sees it and the one after
        pegu = {**guarded, "te_dg_walk_pop": 1_380_862.0, "te_dg_walk_pop_prev": 1_382_080.0, "te_dg_e0_own": 0.5}
        self.assert_trips(pegu, 4)
        self.assert_quiet({**pegu, "te_dg_chk_land": 1.0})
        # the exceptions are sign 4's and guard 2's only
        self.assert_trips({**_packed(lahej), "te_dg_e0_own": 30.0}, 6)
        self.assert_trips({**lahej, "te_dg_e0_own": 30.0, "te_dg_rate_guard": 3.0}, 8)

    def test_a_deadly_flu_is_no_sign(self):
        """2026-12-27: vanilla's flu adds up to 250% to a state's deaths, and the year's life expectancy, which counts
        them, fell under 5 in 38 states of a game from 1946. Sign 4 reads the model's own."""
        self.assert_quiet({**SANE, "te_dg_e0": 1.0, "te_dg_os_d": 2.5})
        self.assert_trips({**SANE, "te_dg_e0": 1.0, "te_dg_e0_own": 1.0}, 4)

    def test_a_change_of_two_provinces_marks_the_land(self):
        for step, marked in ((19.0, True), (-26.0, True), (1.0, False), (0.0, False), (None, False)):
            with self.subTest(step=step):
                self.assertEqual("te_dg_chk_land" in self.run_check(SANE, prov_step=step).vars, marked)

    def test_sign_5_skips_a_census_whose_rise_is_mostly_migration(self):
        """#1500: the deaths term floors for one census where arrivals swamp the base the year's deaths were counted
        against. The three trips the observer games logged, at their figures: each rise is 97-102% migration."""
        floored = {**SANE, "te_dg_rate_clamp_d": 1.0, "te_dg_ed_clamp_d": 1.0, "te_dg_cdr": 2.0}
        amhara = {**floored, "te_dg_walk_pop": 1_155_272.0, "te_dg_walk_pop_prev": 122_723.0,
                  "te_dg_net_migration": 1_051_054.0, "te_dg_provinces": 19.0, "te_dg_cdr": 2.54}
        sachsen = {**floored, "te_dg_walk_pop": 2_552_270.0, "te_dg_walk_pop_prev": 87_533.0,
                   "te_dg_net_migration": 2_453_762.0, "te_dg_provinces": 10.0, "te_dg_cdr": 1.06}
        nauru = {**floored, "te_dg_walk_pop": 17_911.0, "te_dg_walk_pop_prev": 1.0, "te_dg_net_migration": 17_437.0,
                 "te_dg_provinces": 1.0, "te_dg_cdr": 0.0}
        # Amhara and Sachsen were merges (sign 3 stands aside); Nauru kept its one province but grew from one person
        for state, prov_step in ((amhara, 1.0), (sachsen, 5.0), (nauru, 0.0)):
            with self.subTest(people=state["te_dg_walk_pop"]):
                self.assert_quiet(state, prov_step=prov_step)
        # three quarters is the bound: just under it still trips, and so does a rise that is mostly births
        rise = 1_000_000.0
        base = {**floored, "te_dg_walk_pop": 1_000_000.0 + rise, "te_dg_walk_pop_prev": 1_000_000.0}
        self.assert_quiet({**base, "te_dg_net_migration": 0.75 * rise})
        self.assert_trips({**base, "te_dg_net_migration": 0.74 * rise}, 5)
        self.assert_trips({**base, "te_dg_net_migration": 0.2 * rise}, 5)
        # a fall in people is never skipped, whatever migration did
        self.assert_trips({**floored, "te_dg_walk_pop": 900_000.0, "te_dg_walk_pop_prev": 1_000_000.0,
                           "te_dg_net_migration": -90_000.0}, 5)
        # the skip only stands sign 5 aside: the signs after it still read the state
        self.assert_trips(_packed(nauru), 6, prov_step=0.0)
        # and it spends nothing: the next census, with the arrivals counted in, reads the state afresh
        eng = self.run_check(nauru, prov_step=0.0)
        eng.vars.update(te_dg_walk_pop=18_400.0, te_dg_walk_pop_prev=17_911.0, te_dg_net_migration=40.0)
        eng.call(CHECK)
        self.assertEqual(eng.vars.get("te_dg_chk_runaway"), 5)

    def test_sign_5_needs_a_floored_window_in_which_almost_nobody_died(self):
        """#1500, reopened 2026-12-13: the floor alone is no sign. It binds where mild hunger's line alone kills more
        than the model's rate, and a floored state dies at the model's rate or above. The owner's game logged West
        Indies (D71) in 1959 with no migration and sane rates, at its line's figures."""
        west_indies = {**SANE, "te_dg_walk_pop": 581_929.0, "te_dg_walk_pop_prev": 581_004.0, "te_dg_year": 1959.0,
                       "te_dg_provinces": 3.0, "te_dg_e0": 51.87, "te_dg_cbr": 24.37, "te_dg_cdr": 19.99,
                       "te_dg_net_migration": 0.0, "te_dg_mb": -0.093, "te_dg_md": -1.011, "te_dg_tb_b": 0.535,
                       "te_dg_tb_d": 0.225, "te_dg_os_b": -0.063, "te_dg_os_d": 0.011, "te_dg_q_b": 0.0,
                       "te_dg_q_d": 0.0, "te_dg_rate_clamp_d": 1.0, "te_dg_in_crowd": 0.212, "te_dg_m_inf": 0.436}
        # floored now, and whether or not the window it measured was: it died at 20 per 1,000
        self.assert_quiet(west_indies)
        self.assert_quiet({**west_indies, "te_dg_ed_clamp_d": 0.0})
        self.assert_quiet({**west_indies, "te_dg_ed_clamp_d": 1.0})
        # the same state had the floored window killed almost nobody
        self.assert_trips({**west_indies, "te_dg_ed_clamp_d": 1.0, "te_dg_cdr": 4.9}, 5)
        # 5 per 1,000 is the bound
        self.assert_quiet({**west_indies, "te_dg_ed_clamp_d": 1.0, "te_dg_cdr": 5.0})
        # a low death rate in a window that ran off the floor is a young state, not a runaway
        self.assert_quiet({**west_indies, "te_dg_ed_clamp_d": 0.0, "te_dg_cdr": 1.5})
        # nor does it read a window with no record of the floor (the first step after a seed)
        self.assert_quiet({**west_indies, "te_dg_cdr": 1.5})
        # the floor needn't hold now: a window that ran on it and killed almost nobody is the sign
        self.assert_trips({**west_indies, "te_dg_rate_clamp_d": 0.0, "te_dg_ed_clamp_d": 1.0, "te_dg_cdr": 1.0}, 5)

    def test_sign_5_reads_a_step_its_uploads_and_a_life_table_that_says_people_die(self):
        """The re-review of #1500's fix. At the floor a state dies at the model's rate or above, so deaths under 5 per
        1,000 there mean a model rate under 5: sane at a late game's long lives, not under a life expectancy of 60."""
        floored = {**SANE, "te_dg_ed_clamp_d": 1.0, "te_dg_cdr": 1.0}
        self.assert_trips(floored, 5)
        # a seed writes no deaths, so its rate reads 0 (a re-seed after a gap, on a state whose last step floored)
        self.assert_quiet({**floored, "te_dg_stepped": 0.0, "te_dg_cdr": 0.0})
        # a late game's state at the floor, dying at a few per 1,000 because its people live long
        self.assert_quiet({**floored, "te_dg_e0": 60.0, "te_dg_cdr": 3.0})
        self.assert_trips({**floored, "te_dg_e0": 59.9, "te_dg_cdr": 3.0}, 5)
        # uploaded minds leave the engine as deaths do, and the model's rate counts them
        self.assert_quiet({**floored, "te_dg_cdr": 3.0, "te_dg_um_rate": 2.5})
        self.assert_trips({**floored, "te_dg_cdr": 3.0, "te_dg_um_rate": 1.9}, 5)

    def test_the_rates_of_a_tiny_state_say_nothing(self):
        for change in ({"te_dg_e0_own": 0.5}, {"te_dg_ed_clamp_d": 1.0, "te_dg_cdr": 1.0}, {"te_dg_in_crowd": 9.0},
                       {"te_dg_mb": 20.0}):
            with self.subTest(change=change):
                self.assert_quiet({**SANE, "te_dg_walk_pop": 9_000.0, "te_dg_walk_pop_prev": 9_100.0, **change})

    def test_once_a_state(self):
        eng = self.assert_trips(SINDH, 2)
        self.assertEqual(eng.vars["te_dg_chk_runaway_year"], 1922.0, "a save dates the trip")
        eng.vars.update(te_dg_walk_pop=-1.0, te_dg_year=1923.0)
        eng.call(CHECK)
        self.assertEqual(len(_verdicts(eng)), 1)
        self.assertEqual(eng.vars["te_dg_chk_runaway"], 2)
        self.assertEqual(eng.vars["te_dg_chk_runaway_year"], 1922.0)

    def test_only_under_full(self):
        self.assert_quiet(SINDH, full=False)

    def test_a_state_missing_a_figure_it_prints_is_skipped(self):
        """The line prints every figure the limit checks for, so a state without one (no census terms yet) logs nothing
        rather than a line the engine can't fill."""
        for name in ("te_dg_md", "te_dg_walk_pop_prev", "te_dg_in_crowd"):
            with self.subTest(missing=name):
                self.assert_quiet({k: v for k, v in SINDH.items() if k != name})


class TestText(unittest.TestCase):
    BODY = _block(_text(CONSOLE_EFFECTS), CHECK)

    def test_every_printed_variable_is_checked_first(self):
        printed = set(re.findall(r"THIS\.Var\('(\w+)'\)", self.BODY)) - {"te_dg_chk_runaway"}
        checked = set(re.findall(r"has_variable = (\w+)", self.BODY))
        self.assertTrue(printed)
        self.assertEqual(printed - checked, set())

    def test_names_print_without_markup(self):
        self.assertIn("[THIS.GetState.GetNameNoFormatting]", self.BODY)
        self.assertIn("[THIS.GetState.GetOwner.GetTagName]", self.BODY)
        self.assertNotRegex(self.BODY, r"\.GetName\]|GetOwner\.GetTag\]|\[ROOT\.")

    def test_both_census_sites_call_it_after_the_terms(self):
        for path, effect in ((ROOT / "common" / "on_actions" / "te_demog_on_actions.txt", "te_demog_state_yearly_on_action"),
                             (ROOT / "events" / "te_demog_events.txt", "te_demog_events.2")):
            with self.subTest(effect=effect):
                body = _block(_text(path), effect)
                self.assertEqual(body.count(f"{CHECK} = yes"), 1)
                self.assertLess(body.index("te_demog_rates_refresh = yes"), body.index(f"{CHECK} = yes"))
                self.assertLess(body.index("te_demog_state_census = yes"), body.index(f"{CHECK} = yes"))

    def test_on_the_play_test_list(self):
        doc = _text(ROOT / "docs" / "testing" / "demographics-playtest.md")
        self.assertIn("demog_runaway", doc)


if __name__ == "__main__":
    unittest.main()
