# -*- coding: utf-8 -*-
"""Launch windows for Solar System Colonization (Global Commons spec § 5).

scripts/generators/gen_launch_windows.py works out each window body's Hohmann
optima from Keplerian elements and an off-window premium curve from a Lambert
solver, and writes them as script. These tests hold:

- the method against history: every Mars launch since 1964 in its computed
  window, and Venus and Jupiter launches within four weeks of their optima;
- each premium curve's minimum inside its window, in the middle month for the
  bodies where the physics puts it there (the rest are listed, § 5.3's claim
  is about the method, and the physics wins);
- § 5.2a's Mars break-even table as the rule gives it with these premiums;
- Nuclear Thermal Propulsion's curve (lunar colonization design § 9): the same
  extra delta-v at 9 km/s, read per country through one reader that every
  launch price reads;
- the generated files: current, and, read back by a small interpreter of the
  script they use, equal to the computed windows for every month to END_DATE;
- the gate's script: every colony site maps to its body, its draw trigger
  reads that body, the setback cap applies to solar colonization only.
"""

import math
import os
import re
import sys
import unittest
from datetime import datetime

import numpy as np

from je_test_helpers import old_block

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REPO, "scripts", "generators"))

import gen_launch_windows as glw  # noqa: E402

# The Kuiper Belt's worlds, a window body and a fleet location each since 2026-12-05.
KUIPER = ("pluto", "eris", "makemake", "haumea", "sedna")
_PLANS = None


def plans():
    global _PLANS
    if _PLANS is None:
        _PLANS = glw.plan_all()
    return _PLANS


def plan(key):
    return next(p for p in plans()[0] if p.body.key == key)


def _raw(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as f:
        return f.read()


# ---------------------------------------------------------------------------
# A small interpreter for the script the generator writes
# ---------------------------------------------------------------------------
_TOKEN = re.compile(r"#[^\n]*|<=|>=|!=|[{}=<>]|[^\s{}=<>#]+")


def _tokens(text):
    return [t for t in _TOKEN.findall(text) if not t.startswith("#")]


def _parse_block(tokens, i):
    """[(key, op, value)] up to the matching '}' (value: str or nested list)."""
    out = []
    while i < len(tokens) and tokens[i] != "}":
        key, op = tokens[i], tokens[i + 1]
        if tokens[i + 2] == "{":
            value, i = _parse_block(tokens, i + 3)
            i += 1
        else:
            value, i = tokens[i + 2], i + 3
        out.append((key, op, value))
    return out, i


def parse_file(text):
    tokens = _tokens(text)
    top, _ = _parse_block(tokens + ["}"], 0)
    return {key: value for key, _, value in top}


class Interpreter:
    """Evaluates the subset of script values and triggers the generated files
    use, at a given month: `year`, `te_history_month_index`, named values."""

    def __init__(self, values, triggers=None):
        self.values = values
        self.triggers = triggers or {}
        self.memo = {}

    def number(self, token, month):
        if token == "year":
            return month // 12
        if token == "te_history_month_index":
            return month
        if token in self.values:
            return self.value(token, month)
        return float(token)

    def test(self, block, month):
        ops = {"<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b,
               ">=": lambda a, b: a >= b, "=": lambda a, b: a == b}
        for key, op, value in block:
            if key in self.triggers and value == "yes":
                if not self.test(self.triggers[key], month):
                    return False
            elif not ops[op](self.number(key, month), self.number(value, month)):
                return False
        return True

    def run(self, block, month, acc):
        taken = False
        for key, _, value in block:
            if key in ("if", "else_if", "else"):
                if key == "if":
                    taken = False
                if taken:
                    continue
                body = value
                if key != "else":
                    limit = next(v for k, _, v in body if k == "limit")
                    if not self.test(limit, month):
                        continue
                taken = True
                acc = self.run([e for e in body if e[0] != "limit"], month, acc)
            elif key == "value":
                acc = self.number(value, month)
            elif key == "add":
                acc += self.number(value, month)
            elif key == "subtract":
                acc -= self.number(value, month)
            elif key == "multiply":
                acc *= self.number(value, month)
            elif key == "min":
                acc = max(acc, self.number(value, month))
            elif key == "max":
                acc = min(acc, self.number(value, month))
            elif key == "floor":
                acc = math.floor(acc + 1e-9)
            elif key == "round":
                acc = round(acc)
            elif key == "modulo":
                # C++'s % keeps the dividend's sign; the generated phases keep it positive.
                assert acc >= 0, "a negative dividend"
                acc = acc % self.number(value, month)
            else:
                raise AssertionError(f"unsupported script value step {key}")
        return acc

    def value(self, name, month):
        if (name, month) not in self.memo:
            self.memo[name, month] = self.run(self.values[name], month, 0)
        return self.memo[name, month]


def interpreter():
    values = parse_file(_raw("common", "script_values", "sr_launch_windows_generated.txt"))
    triggers = parse_file(_raw("common", "scripted_triggers", "sr_launch_windows_generated.txt"))
    return Interpreter(values, triggers)


# ---------------------------------------------------------------------------
# The method against history
# ---------------------------------------------------------------------------
class HistoryTest(unittest.TestCase):
    def test_every_mars_launch_since_1964_is_inside_its_window(self):
        mars = plan("mars")
        for name, date, window, days in glw.history_rows(mars):
            dt = datetime.strptime(date, "%Y-%m-%d")
            month = glw.month_index(dt.year, dt.month)
            with self.subTest(mission=name):
                self.assertTrue(window.start <= month <= window.end,
                                f"{name} {date} outside {glw.month_label(window.start)}–{glw.month_label(window.end)}")

    def test_venus_and_jupiter_launches_are_within_four_weeks_of_their_optima(self):
        for key in ("venus", "jupiter"):
            for name, date, window, days in glw.history_rows(plan(key)):
                with self.subTest(body=key, mission=name):
                    self.assertLessEqual(abs(days), 28, f"{name}: {days:+.0f} days from the optimum")

    def test_the_spec_s_prototype_optima_agree_within_four_days(self):
        # § 5.3's table, from a planets-only prototype. The generator's optima
        # run one to three days earlier; 1996's window moves a month with it.
        prototype = ("1964-11-23", "1971-06-06", "1975-09-13", "1996-12-01", "2003-06-24", "2005-08-16",
                     "2007-09-19", "2011-11-19", "2013-12-22", "2016-02-08", "2018-05-18", "2020-07-30")
        mars = plan("mars")
        for date in prototype:
            jd = glw.datetime_to_jd(datetime.strptime(date, "%Y-%m-%d"))
            nearest = min(mars.windows, key=lambda w: abs(w.optimum_jd - jd))
            with self.subTest(optimum=date):
                self.assertLessEqual(abs(nearest.optimum_jd - jd), 4)

    def test_mars_has_a_window_every_26_months_or_so(self):
        ws = plan("mars").windows
        gaps = [b.optimum_month - a.optimum_month for a, b in zip(ws, ws[1:])]
        self.assertTrue(all(24 <= g <= 28 for g in gaps), gaps)
        in_span = [w for w in ws if glw.month_index(1900, 1) <= w.optimum_month <= glw.month_index(2136, 1)]
        self.assertEqual(len(in_span), 111)  # § 5.3: "about 111 windows to 2136"


class HohmannTimeTest(unittest.TestCase):
    """The Hohmann time to where a body is on arrival (2026-12-05): the earliest fixed point of
    T = the Hohmann time to its distance at d + T, seeded from its distance at departure. Four
    iterations from the mean distance swung either side of Eris's and ran out to Sedna's
    aphelion."""

    def setUp(self):
        self.d = np.array([glw.datetime_to_jd(datetime(y, 1, 1)) for y in (1950, 2000, 2030, 2080)])
        self.r_earth = np.linalg.norm(glw.state("earth", self.d)[0], axis=-1)

    def test_where_it_finds_one_the_time_is_the_fixed_point(self):
        for key in ("mars", "jupiter", "neptune", "pluto", "eris", "makemake", "haumea"):
            days, found = glw.arrival_hohmann_days(self.r_earth, key, self.d)
            again = glw.hohmann_time(self.r_earth, np.linalg.norm(glw.state(key, self.d + days)[0], axis=-1))
            with self.subTest(body=key):
                self.assertTrue(found.all())
                self.assertTrue(np.allclose(again, days, atol=0.01), (again - days).tolist())
        # Eris from 2030 meets the transfer about 111.5 years on (four steps from the mean distance
        # stopped at 109.1, swinging between 101 and 119).
        days, _ = glw.arrival_hohmann_days(self.r_earth[2:3], "eris", self.d[2:3])
        self.assertTrue(111 < days[0] / 365.25 < 112, days[0] / 365.25)

    def test_sedna_receding_keeps_the_time_to_where_it_is_at_departure(self):
        """Sedna from 2000 recedes faster than a slower transfer can chase it: the only fixed point
        is near aphelion, 5,600 years on. The time is then the Hohmann time to its distance at
        departure, 120 to 160 years; in 1950, falling inward, it meets one in 120."""
        days, found = glw.arrival_hohmann_days(self.r_earth, "sedna", self.d)
        self.assertEqual(found.tolist(), [True, False, False, False])
        seed = glw.hohmann_time(self.r_earth, np.linalg.norm(glw.state("sedna", self.d)[0], axis=-1))
        self.assertTrue(np.array_equal(days[1:], seed[1:]))
        self.assertTrue(all(115 < y < 160 for y in days / 365.25), (days / 365.25).tolist())
        self.assertTrue(100 < plan("sedna").hohmann_days / 365.25 < 160)


# ---------------------------------------------------------------------------
# Premium curves
# ---------------------------------------------------------------------------
# Bodies whose curve bottoms out in a window month either side of the middle
# one: the Hohmann-phase rule ignores the target's inclination and
# eccentricity, which shift the cheapest Lambert transfer by a few weeks
# (Venus 3.4 degrees, Ceres 10.6, Pallas 34.9, Pluto 17.1 and e 0.25; Eris 43.9
# and e 0.44, Makemake 29.0, Haumea 28.2, Sedna 11.9 and e 0.86).
OFF_MIDDLE = {"venus": -1, "ceres": 1, "pallas": 1, "pluto": 1, "eris": 1, "makemake": 1, "haumea": 1, "sedna": 1}
# Bodies whose fusion months in a window are a mean over cycles that differ by
# decades: from 1900 to 2136 the shortest transfer within 30 km/s to Eris (44
# degrees' inclination, 96 AU) runs from 22 to 150 years, and to Haumea (28
# degrees) from 9 to 78, so a window's mean is not well under the Hohmann time.
WIDE_FUSION_SPREAD = {"eris", "haumea"}


class PremiumCurveTest(unittest.TestCase):
    def test_each_curve_s_minimum_falls_in_its_window(self):
        for p in plans()[0]:
            best = min(p.extra_dv, key=lambda o: p.extra_dv[o])
            with self.subTest(body=p.body.key):
                self.assertIn(best, (-1, 0, 1))
                self.assertEqual(best, OFF_MIDDLE.get(p.body.key, 0),
                                 "the middle month, unless listed in OFF_MIDDLE")

    def test_window_months_are_free_and_every_other_month_costs(self):
        for p in plans()[0]:
            with self.subTest(body=p.body.key):
                for off, prem in p.premium.items():
                    if -1 <= off <= 1:
                        self.assertEqual(prem, 0.0)
                    else:
                        self.assertGreater(prem, 0.0)
                        self.assertLessEqual(prem, glw.PREMIUM_CAP)

    def test_premium_is_the_rocket_equation_on_the_mean_extra_delta_v(self):
        mars = plan("mars")
        for off in (-3, 2, 5):
            expected = round((math.exp(mars.extra_dv[off] / 3.7) - 1) * 100) / 100
            self.assertTrue(math.isclose(mars.premium[off], expected, rel_tol=1e-12))

    def test_nuclear_thermal_premium_is_the_same_extra_delta_v_at_9_kms(self):
        # Lunar colonization design § 9: (1 + p)^(3.7 / 9) - 1 of the chemical
        # premium p. Computed from the extra delta-v itself, so rounded once.
        self.assertEqual(glw.NTP_EXHAUST_VELOCITY_KMS, 9.0)
        ratio = glw.EXHAUST_VELOCITY_KMS / glw.NTP_EXHAUST_VELOCITY_KMS
        # Against the stored two-decimal p: half a hundredth for the NTP figure's
        # rounding, plus p's half a hundredth carried through x^(3.7/9) (slope
        # at most 3.7/9, since 1 + p >= 1).
        stored_tolerance = 0.005 * (1 + ratio) + 1e-9
        for p in plans()[0]:
            self.assertEqual(sorted(p.premium_ntp), sorted(p.premium))
            for off, chem in p.premium.items():
                ntp = p.premium_ntp[off]
                with self.subTest(body=p.body.key, offset=off):
                    if -1 <= off <= 1:
                        self.assertEqual(ntp, 0.0)
                        continue
                    exact = math.exp(p.extra_dv[off] / 9.0) - 1
                    self.assertTrue(math.isclose(ntp, round(exact * 100) / 100, rel_tol=1e-12))
                    unrounded_chem = math.exp(p.extra_dv[off] / 3.7) - 1
                    self.assertTrue(math.isclose(exact, (1 + unrounded_chem) ** ratio - 1, rel_tol=1e-9))
                    self.assertLessEqual(abs(ntp - ((1 + chem) ** ratio - 1)), stored_tolerance)
                    self.assertGreater(ntp, 0.0)
                    self.assertLess(ntp, chem)
                    lo, hi = p.spread_ntp[off]
                    self.assertLessEqual(lo, hi)

    def test_the_guide_s_mars_figures(self):
        # 16-space.md: about +40% the month after a window closes and +150% the
        # month after that; about +15% and +45% with Nuclear Thermal Propulsion.
        mars = plan("mars")
        self.assertTrue(0.35 <= mars.premium[2] <= 0.45, mars.premium[2])
        self.assertTrue(1.4 <= mars.premium[3] <= 1.6, mars.premium[3])
        self.assertTrue(0.13 <= mars.premium_ntp[2] <= 0.17, mars.premium_ntp[2])
        self.assertTrue(0.43 <= mars.premium_ntp[3] <= 0.48, mars.premium_ntp[3])

    def test_mars_cheapest_transfer_matches_the_spec(self):
        # § 5.2a: "The minimum for Mars comes out at 4.45 km/s".
        lo, hi = plan("mars").best_dv
        self.assertGreater(lo, 4.2)
        self.assertLess(hi, 4.6)

    def test_premiums_rise_away_from_the_window(self):
        for p in plans()[0]:
            with self.subTest(body=p.body.key):
                self.assertLess(p.premium[2], p.premium[3])
                self.assertLess(p.premium[-2], p.premium[-3])


# ---------------------------------------------------------------------------
# The off-window rule (§ 5.2a)
# ---------------------------------------------------------------------------
class BreakEvenTest(unittest.TestCase):
    # (pace, approach) -> offsets of a 26-month Mars cycle with a launch, as the
    # rule gives them on the generated premiums. The spec's table came from a
    # prototype with gentler premiums; these are the physics' (report: c_report).
    EXPECTED = {
        (5, "standard"): [-1, 0, 1],
        (5, "ambitious"): [-1, 0, 1, 2],
        (10, "standard"): [-1, 0, 1, 2],
        (10, "ambitious"): [-1, 0, 1, 2],
        (20, "standard"): [-1, 0, 1, 2],
        (20, "ambitious"): [-1, 0, 1, 2, 3],
        (40, "standard"): [-1, 0, 1, 2, 3],
        (40, "ambitious"): [-1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    }

    def test_mars_table_comes_out_of_the_break_even_rule(self):
        premium = plan("mars").premium
        for (pace, approach), expected in self.EXPECTED.items():
            with self.subTest(pace=pace, approach=approach):
                self.assertEqual(glw.launch_offsets(premium, pace, approach), expected)

    def test_the_rule_by_hand(self):
        # goal x premium / pace <= k x m, m = months to the next free window.
        premium = plan("mars").premium
        for pace in (5, 10, 20, 40):
            for approach, k in (("standard", 1), ("ambitious", 2)):
                got = glw.launch_offsets(premium, pace, approach)
                for off in range(-12, 14):
                    m = 0 if -1 <= off <= 1 else (-1 - off if off < 0 else 25 - off)
                    launches = premium[off] == 0 or 400 * premium[off] / pace <= k * m
                    self.assertEqual(off in got, launches, (pace, approach, off))

    def test_shape_of_the_rule(self):
        premium = plan("mars").premium
        for pace in (5, 10, 20, 40):
            std = glw.launch_offsets(premium, pace, "standard")
            amb = glw.launch_offsets(premium, pace, "ambitious")
            self.assertTrue(set(std) <= set(amb), "Ambitious launches whenever Standard does")
            # It launches just after a window closes, never just before, at any
            # plausible pace: waiting is cheap then.
            self.assertFalse([o for o in amb if o < -1], (pace, amb))
        # Faster programmes launch off-window more often.
        counts = [len(glw.launch_offsets(premium, pace, "standard")) for pace in (5, 10, 20, 40)]
        self.assertEqual(counts, sorted(counts))


# ---------------------------------------------------------------------------
# The generated files
# ---------------------------------------------------------------------------
class GeneratedFilesTest(unittest.TestCase):
    def test_generated_files_are_current(self):
        result = glw.regenerate(dry_run=True)
        self.assertFalse(result["changed"],
                         f"stale: {result['changed_files']}; run python3 scripts/generators/gen_launch_windows.py")

    def test_one_bom_and_the_auto_generated_header(self):
        for rel in (glw.TRIGGERS_OUT, glw.VALUES_OUT, glw.LEGS_OUT):
            data = (glw.ROOT / rel).read_bytes()
            with self.subTest(file=str(rel)):
                self.assertTrue(data.startswith(b"\xef\xbb\xbf# AUTO-GENERATED"))
                self.assertFalse(data[3:].startswith(b"\xef\xbb\xbf"))

    def test_end_date_is_the_game_s(self):
        self.assertEqual(glw.end_date(), (2136, 1, 1))

    def test_the_script_reads_back_the_computed_windows_every_month(self):
        interp = interpreter()
        _, first, last = plans()
        for p in plans()[0]:
            key = p.body.key
            opens = set()
            for w in p.windows:
                opens.update(range(w.start, w.end + 1))
            optima = [w.optimum_month for w in p.windows]
            with self.subTest(body=key):
                for month in range(first, last + 1):
                    is_open = month in opens
                    nxt = next(o for o in optima if o + 1 >= month)
                    prev = max((o for o in optima if o < nxt), default=None)
                    to_next = max(0, nxt - 1 - month)
                    nearest = prev if prev is not None and month - prev <= nxt - month else nxt
                    self.assertEqual(interp.value(f"sr_window_months_to_next_{key}", month), to_next, month)
                    self.assertEqual(interp.test(interp.triggers[f"sr_window_open_{key}"], month), is_open, month)
                    offset = interp.value(f"sr_launch_offset_{key}", month)
                    self.assertEqual(offset, month - nearest, month)
                    premium = interp.value(f"sr_launch_premium_{key}", month)
                    self.assertAlmostEqual(premium, p.premium[month - nearest], places=6, msg=month)
                    premium_ntp = interp.value(f"sr_launch_premium_ntp_{key}", month)
                    self.assertAlmostEqual(premium_ntp, p.premium_ntp[month - nearest], places=6, msg=month)

    def test_generated_values_stay_inside_the_script_number_range(self):
        values = _raw("common", "script_values", "sr_launch_windows_generated.txt")
        numbers = [float(x) for x in re.findall(r"value = (-?[\d.]+)", values)]
        self.assertLess(max(numbers), 2_000_000)

    def test_files_stay_a_sane_size(self):
        # About 380 KB with twelve window bodies; 520 KB with sixteen (2026-12-05: the
        # Kuiper Belt's five worlds a body each).
        size = sum((glw.ROOT / rel).stat().st_size for rel in (glw.TRIGGERS_OUT, glw.VALUES_OUT))
        self.assertLess(size, 600_000)


# ---------------------------------------------------------------------------
# The gate's script
# ---------------------------------------------------------------------------
def _strip(text):
    return re.sub(r"#[^\n]*", "", text)


def _block(text, name):
    m = re.search(r"(?m)^" + re.escape(name) + r"\s*=\s*\{", text)
    if m is None:
        raise AssertionError(f"{name} not found")
    depth, i = 0, m.end() - 1
    for j in range(i, len(text)):
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return text[m.end():j]
    raise AssertionError("unclosed block")


class GateScriptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = _strip(_raw("common", "scripted_effects", "space_race_effects.txt"))
        cls.windows = _strip(_raw("common", "scripted_effects", "sr_launch_window_effects.txt"))
        # The draw is generated from the site table (gen_solar_sites.py).
        cls.colony = _block(_strip(_raw("common", "scripted_effects", "sr_sites_generated.txt")),
                            "sr_establish_colony_effect")
        cls.site_body = {site: b.key for b in glw.BODIES for site in b.sites}

    def test_every_colony_site_is_drawn_through_its_window_body(self):
        branches = re.findall(r"trigger = \{(.*?)\}\s*set_global_variable = \{ name = sr_colony_(\w+) value = yes \}(.*?)"
                              r"trigger_event", self.colony, re.S)
        sites = {site for _, site, _ in branches}
        self.assertEqual(sites, set(self.site_body) | set(glw.UNGATED_SITES))
        # Each stage also draws the released worlds of the stages before it
        # (colony record design § 6): a world is listed once per stage from its own.
        stage_of = {site: b.stage for b in glw.BODIES for site in b.sites} | dict(glw.UNGATED_SITES)
        self.assertEqual(len(branches), sum(6 - stage_of[site] for site in sites))
        for trigger, site, effect in branches:
            with self.subTest(site=site):
                self.assertIn(f"NOT = {{ has_global_variable = sr_colony_{site} }}", trigger)
                if site in glw.UNGATED_SITES:
                    self.assertIn("sr_launch_ungated_departs = yes", trigger)
                    self.assertNotIn("sr_launch_window_gate_check", effect)
                else:
                    body = self.site_body[site]
                    self.assertEqual(re.findall(r"sr_launch_site_departs = \{ BODY = (\w+) \}", trigger), [body])
                    self.assertEqual(re.findall(r"sr_launch_window_gate_check = \{ BODY = (\w+) \}", effect), [body])

    def test_each_stage_holds_its_bodies_sites(self):
        draws = self.colony[:self.colony.index("local_var:sr_colonies_claimed_before < sr_total_global_colonies")]
        stages = re.split(r"global_var:sr_colonization_stage = (\d)", draws)
        for i in range(1, len(stages), 2):
            stage, body = int(stages[i]), stages[i + 1]
            drawn = set(re.findall(r"name = sr_colony_(\w+) value = yes", body))
            # Its own worlds, and the released worlds of the stages before it.
            expected = {s for b in glw.BODIES if b.stage <= stage for s in b.sites}
            expected |= {s for s, st in glw.UNGATED_SITES.items() if st <= stage}
            with self.subTest(stage=stage):
                self.assertEqual(drawn, expected)

    def test_the_cache_and_the_panel_list_every_body(self):
        keys = [b.key for b in glw.BODIES]
        cache = _block(self.windows, "sr_launch_windows_refresh_cache")
        self.assertEqual(re.findall(r"sr_launch_window_cache_body = \{ BODY = (\w+) \}", cache), keys)
        # A cache that lacks a body isn't current: its wait and premium would read 0.
        triggers = _strip(_raw("common", "scripted_triggers", "sr_launch_window_triggers.txt"))
        current = _block(triggers, "sr_launch_window_cache_current")
        self.assertIn("global_var:sr_window_cache_month = te_history_month_index", current)
        self.assertEqual(re.findall(r"has_global_variable = sr_window_wait_(\w+)", current), keys)
        self.assertIn("NOT = { sr_launch_window_cache_current = yes }",
                      _block(self.windows, "sr_launch_windows_ensure_cache"))
        lines = _block(self.windows, "sr_launch_window_lines")
        self.assertEqual(re.findall(r"sr_launch_window_line = \{ BODY = (\w+) \}", lines), keys)

    def test_the_journal_entry_launches_through_the_rule(self):
        je = _strip(_raw("common", "journal_entries", "je_space_race.txt"))
        entry = _block(je, "je_space_race_solar_colonization")
        pulse = entry[entry.index("on_monthly_pulse"):]
        self.assertIn("sr_launch_month = yes", pulse)
        self.assertNotIn("sr_establish_colony_effect", pulse)
        month = _block(self.windows, "sr_launch_month")
        self.assertLess(month.index("sr_launch_windows_ensure_cache = yes"), month.index("sr_launch_fleet_ready"))
        # Spent only on a claim, at the cost read before the stage can move.
        self.assertLess(month.index("value = sr_launch_fleet_cost"), month.index("sr_establish_colony_effect = yes"))
        self.assertIn("local_var:sr_launch_claimed_before < sr_total_global_colonies", month)

    def test_setbacks_reach_solar_colonization_through_the_capped_loss(self):
        body = _block(self.effects, "sr_setback_lose_months")
        self.assertIn("sr_setback_lose_months_base = { MILESTONE = solar_colonization MONTHS = $MONTHS$ }", body)
        base = _block(self.effects, "sr_setback_lose_months_base")
        self.assertIn("sr_lose_progress_months = { MILESTONE = $MILESTONE$ MONTHS = $MONTHS$ }", base)
        self.assertNotIn("sr_apply_solar_colonization_progress_loss", self.windows)

    def test_a_loss_takes_one_goal_at_most(self):
        # loss = min(months x pace, goal, room): staged fleets past one goal are
        # never touched. The room is the progress, so it never goes below zero,
        # but under Full Colonies Solar System Colonization's bar may go to minus
        # its goal, a debt new progress makes up before any colony ship is built
        # (the owner, 2026-12-05).
        body = _block(self.effects, "sr_lose_progress_months")
        steps = re.findall(r"(value|multiply|max) = (\S+)", body)
        self.assertEqual(steps, [("value", "sr_event_pace_value"), ("multiply", "$MONTHS$"),
                                 ("max", "sr_$MILESTONE$_goal"), ("max", "sr_progress_loss_room_$MILESTONE$")])
        values = _strip(_raw("common", "script_values", "space_race_values.txt"))
        for m in ("suborbital", "orbital", "moon_landing", "probe", "mars_landing", "interstellar_probe"):
            with self.subTest(milestone=m):
                self.assertEqual(_block(values, f"sr_progress_loss_room_{m}").split(),
                                 ["value", "=", f"sr_progress_{m}_value"])
        room = _block(values, "sr_progress_loss_room_solar_colonization").split()
        self.assertEqual(room[:3], ["value", "=", "sr_progress_solar_colonization_value"])
        self.assertIn("sr_colonies_full_enabled", room)
        self.assertEqual(room[-3:], ["min", "=", "0"])
        goal = 400.0
        for full in (False, True):
            for progress in (-400.0, -150.0, 0.0, 10.0, 400.0, 1000.0):
                if progress < 0 and not full:
                    continue
                for loss_wanted in (30.0, 500.0):
                    with self.subTest(full=full, progress=progress, loss=loss_wanted):
                        room_now = max(progress + (goal if full else 0), 0)
                        after = progress - min(loss_wanted, goal, room_now)
                        self.assertGreaterEqual(after, -goal if full else 0)
                        self.assertGreaterEqual(after, progress - goal)

    def test_global_variable_reads_are_guarded(self):
        values = _strip(_raw("common", "script_values", "sr_launch_window_values.txt"))
        values += _strip(_raw("common", "script_values", "sr_launch_windows_generated.txt"))
        for var in set(re.findall(r"global_var:(\w+)", values)):
            with self.subTest(var=var):
                for m in re.finditer(rf"global_var:{var}\b", values):
                    guard = values[max(0, m.start() - 160):m.start()]
                    self.assertIn(f"has_global_variable = {var}", guard)

    def test_every_body_has_its_panel_lines(self):
        # organize_loc files the keys by shape, so read every English loc file.
        loc_dir = os.path.join(REPO, "localization", "english")
        keys = set()
        for name in sorted(os.listdir(loc_dir)):
            if name.endswith(".yml"):
                with open(os.path.join(loc_dir, name), encoding="utf-8-sig") as f:
                    keys |= set(re.findall(r"(?m)^ (\w+):0 ", f.read()))
        for b in glw.BODIES:
            for kind in ("name", "line_open", "line_wait", "line_paid", "line_verdict"):
                with self.subTest(body=b.key, kind=kind):
                    self.assertIn(f"sr_window_{kind}_{b.key}", keys)


class NuclearThermalTest(unittest.TestCase):
    """Nuclear Thermal Propulsion (lunar colonization design § 9): a second premium curve per window body,
    cached beside the chemical one by the global pulse, and one country reader,
    sr_window_premium_country_<body>, that picks it by the technology. Every launch price and the Next Windows
    line read that reader; the global cache refresh reads only the any-scope curves."""

    @classmethod
    def setUpClass(cls):
        cls.values_raw = _raw("common", "script_values", "sr_launch_windows_generated.txt")
        cls.values = _strip(cls.values_raw)
        cls.windows = _strip(_raw("common", "scripted_effects", "sr_launch_window_effects.txt"))
        cls.triggers = _strip(_raw("common", "scripted_triggers", "sr_launch_window_triggers.txt"))

    def test_the_technology_picks_the_curve(self):
        # Act on the technology's marker, not the technology
        # (scripting_best_practices.md, "Technology markers").
        self.assertEqual(_block(self.triggers, "sr_launch_has_ntp").split(),
                         ["modifier:country_sr_nuclear_thermal_launches_bool", "=", "yes"])
        era_11 = _strip(_raw("common", "technology", "technologies", "era_11.txt"))
        tech = _block(era_11, "nuclear_thermal_propulsion")
        self.assertIn("country_sr_nuclear_thermal_launches_bool = yes", tech)
        # Cheaper, not possible: off-window launches still need depots.
        for name in ("sr_launch_departs_paid", "sr_launch_target_departs_paid"):
            self.assertIn("sr_launch_has_depots = yes", _block(self.triggers, name))
            self.assertNotIn("sr_launch_has_ntp", _block(self.triggers, name))

    def test_the_cache_holds_both_curves_and_reads_no_country(self):
        cache = _block(self.windows, "sr_launch_window_cache_body")
        self.assertIn("set_global_variable = { name = sr_window_cost_$BODY$ value = sr_launch_premium_$BODY$ }", cache)
        self.assertIn("set_global_variable = { name = sr_window_cost_ntp_$BODY$ value = sr_launch_premium_ntp_$BODY$ }",
                      cache)
        refresh = _block(self.windows, "sr_launch_windows_refresh_cache")
        for block in (cache, refresh):
            self.assertNotIn("sr_window_premium_country_", block)
            self.assertNotIn("sr_launch_has_ntp", block)

    def test_each_body_s_readers(self):
        for b in glw.BODIES:
            k = b.key
            with self.subTest(body=k):
                cached = _block(self.values, f"sr_window_premium_now_ntp_{k}").split()
                self.assertEqual(" ".join(cached), (
                    f"value = 0 if = {{ limit = {{ has_global_variable = sr_window_cost_ntp_{k} }} "
                    f"value = global_var:sr_window_cost_ntp_{k} }} else = {{ value = sr_launch_premium_ntp_{k} }}"))
                pick = " ".join(_block(self.values, f"sr_window_premium_country_{k}").split())
                self.assertEqual(pick, (f"value = sr_window_premium_now_{k} if = {{ limit = {{ sr_launch_has_ntp = yes }} "
                                        f"value = sr_window_premium_now_ntp_{k} }}"))
                for reader in (f"sr_launch_cost_{k}", f"sr_launch_target_cost_{k}", f"sr_launch_months_cost_{k}"):
                    body = _block(self.values, reader)
                    self.assertIn(f"sr_window_premium_country_{k}", body, reader)
                    self.assertNotIn("sr_window_premium_now_", body, reader)

    def test_the_country_reader_s_branches(self):
        values = parse_file(self.values_raw)
        for b in glw.BODIES:
            k = b.key
            values[f"sr_window_premium_now_{k}"] = [("value", "=", "0.43")]
            values[f"sr_window_premium_now_ntp_{k}"] = [("value", "=", "0.16")]
        for has_ntp, expected in ((True, 0.16), (False, 0.43)):
            op = ">=" if has_ntp else "<"
            interp = Interpreter(values, {"sr_launch_has_ntp": [("te_history_month_index", op, "0")]})
            for b in glw.BODIES:
                with self.subTest(body=b.key, has_ntp=has_ntp):
                    self.assertAlmostEqual(interp.value(f"sr_window_premium_country_{b.key}", 24000), expected)

    def test_only_the_country_reader_reads_the_chemical_cache(self):
        # A new launch price must read sr_window_premium_country_<body>, or an NTP
        # country pays the chemical curve there.
        readers = []
        for folder in ("common", "gui", "events", "localization"):
            for dirpath, _, files in os.walk(os.path.join(REPO, folder)):
                for name in files:
                    if name.endswith((".txt", ".gui", ".yml")):
                        text = _raw(os.path.relpath(os.path.join(dirpath, name), REPO))
                        for m in re.finditer(r"sr_window_premium_now_(?!ntp_)(\w+)", _strip(text) if name.endswith(".txt") else text):
                            readers.append((name, m.group(0)))
        expected = [("sr_launch_windows_generated.txt", f"sr_window_premium_now_{b.key}") for b in glw.BODIES]
        # Each body: its definition, and the country reader's read.
        self.assertEqual(sorted(readers), sorted(expected * 2))

    def test_the_next_windows_line_shows_the_country_s_premium(self):
        loc = _raw("localization", "english", "te_miscellaneous_l_english.yml")
        for b in glw.BODIES:
            line = re.search(rf"(?m)^ sr_window_line_paid_{b.key}:0 \"(.*)\"$", loc).group(1)
            with self.subTest(body=b.key):
                self.assertIn(f"ScriptValue('sr_window_premium_country_{b.key}')", line)

    def test_the_debug_copy_reads_this_country_s_curve(self):
        copy = _block(self.windows, "sr_window_log_copy")
        self.assertIn("name = sr_window_log_premium_cached_now value = sr_window_premium_country_$BODY$", copy)
        self.assertIn("limit = { sr_launch_has_ntp = yes }", copy)
        self.assertIn("name = sr_window_log_premium_date_now value = sr_launch_premium_ntp_$BODY$", copy)
        self.assertIn("name = sr_window_log_premium_date_now value = sr_launch_premium_$BODY$", copy)

    def test_bodies_with_no_window_get_no_curve(self):
        # Mercury, and the Moon when it lands: transit only, never gated.
        for b in glw.TRANSIT_ONLY:
            with self.subTest(body=b.key):
                for name in (f"sr_launch_premium_{b.key}", f"sr_launch_premium_ntp_{b.key}",
                             f"sr_window_premium_now_ntp_{b.key}", f"sr_window_premium_country_{b.key}"):
                    self.assertIsNone(re.search(r"(?m)^" + re.escape(name) + r"\s*=", self.values), name)


class NumberRangeTest(unittest.TestCase):
    """The script's numbers are fixed-point, about +-2.1 million."""

    def test_never_is_above_every_premium_and_its_arithmetic_stays_in_range(self):
        values = _strip(_raw("common", "script_values", "sr_launch_window_values.txt"))
        never = float(re.search(r"sr_launch_never = \{\s*value = ([\d.]+)", values).group(1))
        self.assertGreater(never, glw.PREMIUM_CAP)
        highest_goal = 650
        self.assertLess((1 + never) * highest_goal, 2_000_000)  # sr_launch_fleet_cost
        self.assertLess(highest_goal * glw.PREMIUM_CAP / 0.5, 2_000_000)  # sr_launch_months_cost_<body>, pace floor
        self.assertLess(never * 2, 2_000_000)  # sr_launch_months_allowed


class MoonTest(unittest.TestCase):
    """The Moon (lunar colonization design § 3.3): no window, no transit, and
    Shackleton's Propellant Depot standing in for Asteroid Mining's depots."""

    def test_the_ungated_worlds_are_the_table_s_bodyless_worlds(self):
        sys.path.insert(0, os.path.join(REPO, "scripts", "generators"))
        import gen_solar_sites as gss
        self.assertEqual(glw.UNGATED_SITES, {s.key: s.stage for s in gss.SITES if s.body is None})
        self.assertEqual([b.key for b in glw.TRANSIT_ONLY], ["mercury", "moon"])
        moon = next(t for t in glw.plan_transit_all() if t.body.key == "moon")
        self.assertEqual(set(moon.transit.values()), {0})
        values = _strip(_raw("common", "script_values", "sr_launch_windows_generated.txt"))
        for drive in glw.DRIVES:
            self.assertIn(f"sr_transit_{drive.key}_moon = {{ value = 0 }}", values)
        for name in ("sr_launch_best_cost", "sr_window_stage_wait"):
            with self.subTest(value=name):
                self.assertIn("if = { limit = { sr_window_moon_in_play = yes } max = 0 }", _block(values, name))
        triggers = _strip(_raw("common", "scripted_triggers", "sr_launch_windows_generated.txt"))
        in_play = _block(triggers, "sr_window_moon_in_play")
        self.assertEqual(re.findall(r"NOT = \{ has_global_variable = sr_colony_(\w+) \}", in_play),
                         [s.key for s in gss.LUNAR])
        # Mercury's old trigger is gone everywhere: the Moon departs by the same one.
        for top in ("common", "events"):
            for root, _, files in os.walk(os.path.join(REPO, top)):
                for name in files:
                    if name.endswith(".txt"):
                        with self.subTest(file=name):
                            self.assertNotIn("sr_launch_mercury_departs", _raw(root, name))
        hand = _strip(_raw("common", "scripted_triggers", "sr_launch_window_triggers.txt"))
        self.assertEqual(_block(hand, "sr_launch_ungated_departs").split(), ["sr_launch_best_cost", "<=", "0"])

    def test_shackleton_s_depot_is_a_propellant_depot(self):
        hand = _strip(_raw("common", "scripted_triggers", "sr_launch_window_triggers.txt"))
        depots = _block(hand, "sr_launch_has_depots")
        self.assertIn("has_technology_researched = asteroid_mining", depots)
        self.assertIn("modifier:country_sr_propellant_depots_bool = yes", depots)
        record = _block(hand, "sr_depots_by_record")
        for line in ("global_var:sr_site_holder_shackleton ?= this", "sr_site_lvl_a_value_shackleton >= 1",
                     "NOT = { has_global_variable = sr_site_blockaded_shackleton }",
                     "NOT = { has_global_variable = sr_site_occupier_shackleton }"):
            self.assertIn(line, record)
        types = _strip(_raw("common", "modifier_type_definitions", "space_race_modifier_types.txt"))
        self.assertIn("boolean = yes", _block(types, "country_sr_propellant_depots_bool"))
        modifiers = _strip(_raw("common", "static_modifiers", "space_race_modifiers.txt"))
        self.assertIn("country_sr_propellant_depots_bool = yes", _block(modifiers, "sr_colony_shackleton_depot"))
        # The self-check compares the boolean with the record each month (two strikes for BROKEN), for
        # every country, not only one launching: it is the canary for the colonies' INJECT too (#1404).
        effects = _strip(_raw("common", "scripted_effects", "sr_launch_window_effects.txt"))
        self.assertNotIn("sr_depots_self_check = yes", _block(effects, "sr_launch_month"))
        monthly = _block(_strip(_raw("common", "on_actions", "space_race_on_actions.txt")), "space_race_on_action")
        self.assertEqual(monthly.count("sr_depots_self_check = yes"), 1)
        self.assertNotRegex(monthly[:monthly.index("sr_depots_self_check = yes")].split("sr_ebase_refresh = yes")[-1],
                            r"limit", "called at the pulse's top level, ungated")
        check = _block(effects, "sr_depots_self_check")
        self.assertIn("sr_depots_by_record = yes", check)
        self.assertIn("sr_depots_mismatch_months", check)


class DebugLineTest(unittest.TestCase):
    """A $PARAM$ inside a debug_log string is mangled (scripting_best_practices.md, "No $PARAM$ inside the
    string"): the self-checks and the console copy figures into fixed-name globals and name the body by code."""

    FILES = (("common", "scripted_effects", "sr_launch_window_effects.txt"),
             ("events", "te_debug_launch_windows_events.txt"))

    def test_no_parameter_inside_a_debug_line(self):
        for parts in self.FILES:
            for line in re.findall(r'debug_log = "([^"]*)"', _raw(*parts)):
                with self.subTest(file=parts[-1], line=line[:60]):
                    self.assertNotIn("$", line)

    def test_self_check_lines_spell_out_the_generator_s_body_codes(self):
        effects = _raw(*self.FILES[0])
        gate = _block(_strip(effects), "sr_launch_window_gate_check")
        self.assertEqual(gate.count("sr_window_log_copy = { BODY = $BODY$ }"), 3)
        lines = re.findall(r'debug_log = "(TE_SELF_CHECK \w+ window_gate[^"]*)"', effects)
        self.assertEqual(len(lines), 3)
        for line in lines:
            self.assertIn(f"({glw.BODY_CODE_LEGEND})", line)
        values = _raw("common", "script_values", "sr_launch_windows_generated.txt")
        for code, body in enumerate(glw.BODIES, start=1):
            self.assertIn(f"sr_window_body_code_{body.key} = {{ value = {code} }}", values)

    def test_the_console_names_the_body_it_copied(self):
        console = _raw(*self.FILES[1])
        pairs = re.findall(r'sr_window_log_copy = \{ BODY = (\w+) \}\s*debug_log = "TE_LAUNCH_WINDOWS (\w+) ', console)
        self.assertEqual([a for a, _ in pairs], [b.key for b in glw.BODIES])
        for copied, named in pairs:
            self.assertEqual(copied, named)

    def test_every_global_a_line_reads_is_copied(self):
        copy = _block(_strip(_raw(*self.FILES[0])), "sr_window_log_copy")
        copied = set(re.findall(r"name = (sr_window_log_\w+_now)", copy))
        for parts in self.FILES:
            for name in re.findall(r"GetGlobalVariable\('(sr_window_log_\w+_now)'\)", _raw(*parts)):
                with self.subTest(file=parts[-1], name=name):
                    self.assertIn(name, copied)


class TransitTest(unittest.TestCase):
    """Transit times by drive (solar colonization slices 2-3 design § 2): the chemical era's Hohmann times,
    fusion faster with windows still mattering, the torch months to the outer planets; and the script
    reads every table back for every month."""

    # The scope's minimum-energy times (§ 5.3), in months: "about 4 months to Mercury, 5 to Venus, 8 to 9
    # to Mars, 15 to Ceres, 2.7 years to Jupiter, 6 to Saturn, 16 to Uranus, 31 to Neptune and 45 to Pluto".
    # Pluto is past its mean distance for most of the span, so its median transfer runs longer.
    CHEMICAL = {"mercury": (3, 5), "venus": (4, 6), "mars": (8, 10), "ceres": (14, 17), "jupiter": (30, 36),
                "saturn": (68, 78), "uranus": (180, 200), "neptune": (355, 380), "pluto": (480, 660)}

    def test_chemical_is_the_scope_s_hohmann_times(self):
        chemical = {p.body.key: p.transit["chemical"][0] for p in plans()[0]}
        chemical.update({t.body.key: t.transit["chemical"] for t in glw.plan_transit_all()})
        for key, (lo, hi) in self.CHEMICAL.items():
            with self.subTest(body=key):
                self.assertGreaterEqual(chemical[key], lo)
                self.assertLessEqual(chemical[key], hi)
        for p in plans()[0]:
            self.assertEqual(set(p.transit["chemical"].values()), {glw.months_of(p.hohmann_days)}, p.body.key)

    def test_a_better_drive_is_never_slower_and_each_is_at_least_a_month(self):
        keys = [d.key for d in glw.DRIVES]
        for p in plans()[0]:
            for off in p.transit["chemical"]:
                months = [p.transit[k][off] for k in keys]
                with self.subTest(body=p.body.key, offset=off):
                    self.assertEqual(months, sorted(months, reverse=True))
                    self.assertGreaterEqual(min(months), 1)
        for t in glw.plan_transit_all():
            months = [t.transit[k] for k in keys]
            self.assertEqual(months, sorted(months, reverse=True))

    def test_fusion_is_well_under_hohmann_in_a_window_and_the_torch_takes_months(self):
        for p in plans()[0]:
            with self.subTest(body=p.body.key):
                window = [p.transit["fusion"][o] for o in (-1, 0, 1)]
                self.assertLess(max(window), p.transit["chemical"][0])
                if p.body.key in ("jupiter", "saturn", "uranus", "neptune", *KUIPER) and \
                        p.body.key not in WIDE_FUSION_SPREAD:
                    self.assertLess(max(window), p.transit["chemical"][0] * 0.6)
                # Eris and Sedna, past 80 AU, take a torch about twice Pluto's months.
                far = p.body.key in ("eris", "sedna")
                self.assertLessEqual(max(p.transit["torch"].values()), 30 if far else 15)
                self.assertLessEqual(max(p.transit["antimatter"].values()), 8 if far else 5)
        # Windows still matter for fusion to the far worlds: off-window is slower.
        for key in ("saturn", "uranus", "neptune"):
            p = plan(key)
            far = max(p.transit["fusion"][o] for o in p.transit["fusion"] if abs(o) >= 4)
            self.assertGreater(far, 2 * p.transit["fusion"][0], key)

    def test_the_script_reads_back_every_transit_table_every_month(self):
        interp = interpreter()
        _, first, last = plans()
        for p in plans()[0]:
            key = p.body.key
            optima = [w.optimum_month for w in p.windows]
            with self.subTest(body=key):
                self.assertEqual(interp.value(f"sr_transit_chemical_{key}", first), p.transit["chemical"][0])
                for month in range(first, last + 1, 7):
                    nxt = next(o for o in optima if o + 1 >= month)
                    prev = max((o for o in optima if o < nxt), default=None)
                    nearest = prev if prev is not None and month - prev <= nxt - month else nxt
                    for drive in glw.DRIVES[1:]:
                        self.assertEqual(interp.value(f"sr_transit_{drive.key}_{key}", month),
                                         p.transit[drive.key][month - nearest], (drive.key, month))
        for t in glw.plan_transit_all():
            for drive in glw.DRIVES:
                self.assertEqual(interp.value(f"sr_transit_{drive.key}_{t.body.key}", first), t.transit[drive.key])

    def test_the_cache_holds_each_drive_and_the_reader_picks_by_drive_level(self):
        windows = _strip(_raw("common", "scripted_effects", "sr_launch_window_effects.txt"))
        cache = _block(windows, "sr_launch_window_cache_body")
        for drive in glw.DRIVES[1:]:
            self.assertIn(f"set_global_variable = {{ name = sr_window_transit_{drive.key}_$BODY$ "
                          f"value = sr_transit_{drive.key}_$BODY$ }}", cache)
        values = _strip(_raw("common", "script_values", "sr_launch_windows_generated.txt"))
        for b in list(glw.BODIES) + list(glw.TRANSIT_ONLY):
            reader = _block(values, f"sr_transit_months_{b.key}")
            with self.subTest(body=b.key):
                self.assertIn(f"value = sr_transit_chemical_{b.key}", reader)
                self.assertEqual(re.findall(r"sr_drive_level >= (\d)", reader), ["3", "2", "1"])
        level = _block(_strip(_raw("common", "script_values", "sr_launch_window_values.txt")), "sr_drive_level")
        for drive in ("torch", "fusion"):
            self.assertIn(f"modifier:country_sr_drive_{drive}_bool = yes", level)
        self.assertIn("sr_launch_has_antimatter = yes", level)
        self.assertNotIn("has_technology_researched", level)
        triggers = _strip(_raw("common", "scripted_triggers", "sr_launch_window_triggers.txt"))
        fusion, antimatter = _block(triggers, "sr_launch_has_fusion"), _block(triggers, "sr_launch_has_antimatter")
        self.assertIn("sr_launch_has_antimatter = yes", fusion)
        self.assertIn("modifier:country_sr_drive_torch_bool = yes", fusion)
        self.assertIn("modifier:country_sr_drive_antimatter_bool = yes", antimatter)
        # The drive runs on Antimatter Yards, which buy the good (2026-12), not on a built Facility.
        self.assertIn("has_active_production_method = pm_sr_space_command_antimatter_yards", antimatter)
        # Looked up in each state: the panel reads the drive many times a frame, and
        # a walk of every building the country has led its script profile (#2080).
        self.assertRegex(antimatter, r"any_scope_state = \{\s*b:building_space_command \?= \{")
        self.assertNotIn("scope_building", antimatter)
        for body in (fusion, antimatter):
            self.assertNotIn("has_technology_researched", body)

    def test_each_drive_technology_carries_its_marker(self):
        """Technology markers (scripting_best_practices.md; the owner,
        2026-10-30): the technology that brings a drive carries its boolean,
        script-only, so the tooltip names the drive, and only it does."""
        types = _strip(_raw("common", "modifier_type_definitions", "space_race_modifier_types.txt"))
        for era, tech, drive in (("era_11.txt", "fusion_power", "fusion"),
                                 ("era_12.txt", "compact_fusion_reactors", "torch"),
                                 ("era_13.txt", "antimatter_production", "antimatter")):
            name = f"country_sr_drive_{drive}_bool"
            with self.subTest(drive=drive):
                definition = _block(types, name)
                self.assertIn("boolean = yes", definition)
                self.assertIn("script_only = yes", definition)
                text = _strip(_raw("common", "technology", "technologies", era))
                self.assertIn(f"{name} = yes", _block(text, tech))
                self.assertEqual(text.count(f"{name} = yes"), 1)

    def test_a_targeted_departure_weighs_its_own_body_s_wait(self):
        triggers = _strip(_raw("common", "scripted_triggers", "sr_launch_window_triggers.txt"))
        paid = _block(triggers, "sr_launch_target_departs_paid")
        self.assertIn("sr_launch_months_cost_$BODY$ <= sr_launch_target_months_allowed_$BODY$", paid)
        values = _strip(_raw("common", "script_values", "sr_launch_windows_generated.txt"))
        for b in glw.BODIES:
            allowed = _block(values, f"sr_launch_target_months_allowed_{b.key}")
            self.assertIn(f"value = sr_window_wait_months_{b.key}", allowed)
            cost = _block(values, f"sr_launch_target_cost_{b.key}")
            self.assertIn(f"sr_launch_target_departs_paid = {{ BODY = {b.key} }}", cost)


_LEGS = None


def legs():
    global _LEGS
    if _LEGS is None:
        _LEGS = glw.plan_legs()
    return _LEGS


def legs_interpreter():
    values = parse_file(_raw("common", "script_values", "sr_launch_windows_generated.txt"))
    values.update(parse_file(_raw("common", "script_values", "sr_fleet_legs_generated.txt")))
    triggers = parse_file(_raw("common", "scripted_triggers", "sr_launch_windows_generated.txt"))
    return Interpreter(values, triggers)


class FleetLegsTest(unittest.TestCase):
    """The fleets' legs between the nine locations (solar colonization slice 6 design § 1.2), in
    quarter-months (the fleets' clock, 2026-11-25 design § 1.3): every ordered pair and drive has its
    readers; a better drive is never slower; Earth's outbound quarters come from the colony fleets'
    transit departures; the script's mean-cycle phase is the generator's for every month."""

    @classmethod
    def setUpClass(cls):
        cls.text = _strip(_raw("common", "script_values", "sr_fleet_legs_generated.txt"))
        cls.names = set(re.findall(r"(?m)^(sr_leg_\w+) = \{", cls.text))

    def test_eighteen_locations_and_every_ordered_pair_by_kind(self):
        """The Belt's and the Kuiper Belt's worlds a location each, and Mercury and Venus (2026-12-05). A
        fleet's location is a saved code, so the nine old codes keep their meaning, Mercury and Venus's 2
        now Venus's, the Belt's 4 Ceres's and the Kuiper Belt's 9 Pluto's, and the other nine take 10 to
        18. Every location is measured to its own body. Earth to Mercury, which has no window, is a
        cycle leg; Earth's other legs out are on their windows."""
        self.assertEqual([loc.key for loc in glw.LOCATIONS],
                         ["earth", "mercury", "venus", "mars", "ceres", "vesta", "psyche", "pallas", "hygiea",
                          "jupiter", "saturn", "uranus", "neptune", *KUIPER])
        self.assertEqual({loc.key: loc.code for loc in glw.LOCATIONS},
                         {"earth": 1, "venus": 2, "mars": 3, "ceres": 4, "jupiter": 5, "saturn": 6, "uranus": 7,
                          "neptune": 8, "pluto": 9, "vesta": 10, "psyche": 11, "pallas": 12, "hygiea": 13,
                          "eris": 14, "makemake": 15, "haumea": 16, "sedna": 17, "mercury": 18})
        self.assertTrue(all(loc.key == loc.body for loc in glw.LOCATIONS))
        kinds = {(a, b): k for a, b, k in glw.LEGS}
        self.assertEqual(len(glw.LEGS), 18 * 17)
        self.assertEqual(kinds[("earth", "mercury")], "cycle")
        self.assertEqual(sorted(b for (a, b), k in kinds.items() if k == "exact"),
                         sorted(loc.key for loc in glw.LOCATIONS[1:] if loc.key != "mercury"))
        # every return, Earth to Mercury, and the five inner locations' 20 ordered pairs
        self.assertEqual(list(kinds.values()).count("cycle"), 17 + 1 + 20)
        self.assertEqual(list(kinds.values()).count("fixed"), 18 * 17 - 16 - 38)
        self.assertEqual(glw.CYCLE_LOCATIONS, ("mercury", "venus", "mars", "ceres", "jupiter"))

    def test_every_ordered_pair_and_drive_has_both_readers(self):
        for a, b, _ in glw.LEGS:
            for drive in glw.DRIVES:
                for name in ("quarters", "dv", "quarters_rapid", "dv_rapid"):
                    stem, rapid = (name.split("_") + [""])[:2]
                    reader = f"sr_leg_{stem}_{'rapid_' if rapid else ''}{drive.key}_{a}_{b}"
                    with self.subTest(reader=reader):
                        self.assertIn(reader, self.names)

    def test_a_better_drive_is_never_slower(self):
        keys = [d.key for d in glw.DRIVES]
        for p in legs():
            for off in p.quarters["chemical"]:
                quarters = [p.quarters[k][off] for k in keys]
                with self.subTest(leg=(p.a, p.b), offset=off):
                    self.assertEqual(quarters, sorted(quarters, reverse=True))
                    self.assertGreaterEqual(min(quarters), 1)

    def test_a_quarter_is_a_quarter_month_rounded_half_up(self):
        self.assertAlmostEqual(glw.QUARTER_DAYS, 7.609375)
        # The issue's medians (#2065): antimatter 18, 22, 28, 38, 51 days; the torch 32, 39, 49, 70, 107.
        self.assertEqual([glw.quarters_of(d) for d in (18, 22, 28, 38, 51)], [2, 3, 4, 5, 7])
        self.assertEqual([glw.quarters_of(d) for d in (32, 39, 49, 70, 107)], [4, 5, 6, 9, 14])
        self.assertEqual(glw.quarters_of(0.5), 1)
        self.assertEqual(glw.quarters_of(glw.MONTH_DAYS), 4)

    def test_earth_s_outbound_quarters_come_from_the_colony_fleets_transit_days(self):
        bodies = {p.body.key: p for p in plans()[0]}
        for p in legs():
            if p.kind != "exact":
                continue
            body = glw.LOCATION[p.b].body
            bp = bodies[body]
            for drive in glw.DRIVES:
                with self.subTest(leg=p.b, drive=drive.key):
                    self.assertEqual(p.quarters[drive.key], bp.transit_quarters[drive.key])
                    self.assertEqual(set(p.quarters[drive.key]), set(bp.transit[drive.key]))
                    # Each offset's quarters is its months' to within a month's rounding.
                    for off, q in p.quarters[drive.key].items():
                        self.assertLessEqual(abs(q - 4 * bp.transit[drive.key][off]), 4, off)
                    self.assertNotIn("sr_transit_", _block(self.text, f"sr_leg_quarters_{drive.key}_earth_{p.b}"))
                    for name, table in (("quarters", {o: str(v) for o, v in p.quarters[drive.key].items()}),
                                        ("dv", {o: glw._dv_text(drive, v) for o, v in p.dv[drive.key].items()})):
                        if len(set(table.values())) > 1:
                            self.assertIn(f"sr_launch_offset_{body}",
                                          _block(self.text, f"sr_leg_{name}_{drive.key}_earth_{p.b}"))
        for bp in plans()[0]:
            self.assertEqual(set(bp.transit_quarters["chemical"].values()), {glw.quarters_of(bp.hohmann_days)},
                             bp.body.key)

    def test_the_phase_is_integer_arithmetic_on_a_positive_dividend(self):
        game_start = glw.month_index(1836, 1)
        _, _, last = plans()
        for p in legs():
            if p.kind != "cycle":
                continue
            with self.subTest(leg=(p.a, p.b)):
                self.assertGreaterEqual(100 * (game_start - glw.LEG_BASE_MONTH) + p.epoch, 0)
                self.assertLess(100 * (last - glw.LEG_BASE_MONTH) + p.epoch, 2_000_000)
                self.assertTrue(0 <= p.epoch < p.cycle)
                for phase in range(p.cycle):
                    folded = glw.fold_phase(phase, p.cycle)
                    self.assertTrue(-p.cycle / 2 <= folded < p.cycle / 2)

    def test_the_script_reads_back_every_leg_every_month(self):
        interp = legs_interpreter()
        _, first, last = plans()
        bodies = {p.body.key: p for p in plans()[0]}
        for p in legs():
            with self.subTest(leg=(p.a, p.b)):
                if p.kind == "fixed":
                    for drive in glw.DRIVES:
                        self.assertEqual(interp.value(f"sr_leg_quarters_{drive.key}_{p.a}_{p.b}", first),
                                         p.quarters[drive.key][0])
                        self.assertEqual(interp.value(f"sr_leg_quarters_rapid_{drive.key}_{p.a}_{p.b}", first),
                                         p.rapid_quarters[drive.key][0])
                        self.assertAlmostEqual(interp.value(f"sr_leg_dv_rapid_{drive.key}_{p.a}_{p.b}", first),
                                               float(glw._dv_text(drive, p.rapid_dv[drive.key][0])), places=6)
                    continue
                for month in range(first, last + 1, 1 if p.kind == "cycle" else 5):
                    if p.kind == "cycle":
                        phase = interp.value(f"sr_leg_phase_{p.a}_{p.b}", month)
                        self.assertEqual(phase, glw.leg_phase(month, p.epoch, p.cycle), month)
                        off = glw.leg_offset(month, p.epoch, p.cycle)
                    else:
                        off = interp.value(f"sr_launch_offset_{glw.LOCATION[p.b].body}", month)
                    for drive in glw.DRIVES:
                        quarters = interp.value(f"sr_leg_quarters_{drive.key}_{p.a}_{p.b}", month)
                        dv = interp.value(f"sr_leg_dv_{drive.key}_{p.a}_{p.b}", month)
                        self.assertEqual(quarters, p.quarters[drive.key][off], (drive.key, month))
                        self.assertAlmostEqual(dv, float(glw._dv_text(drive, p.dv[drive.key][off])), places=6,
                                               msg=(drive.key, month))
                        rapid = interp.value(f"sr_leg_quarters_rapid_{drive.key}_{p.a}_{p.b}", month)
                        rapid_dv = interp.value(f"sr_leg_dv_rapid_{drive.key}_{p.a}_{p.b}", month)
                        self.assertEqual(rapid, p.rapid_quarters[drive.key][off], ("rapid", drive.key, month))
                        self.assertAlmostEqual(rapid_dv, float(glw._dv_text(drive, p.rapid_dv[drive.key][off])),
                                               places=6, msg=("rapid", drive.key, month))
        self.assertTrue(bodies)

    def test_the_fixed_legs_medians_lie_in_their_sampled_range(self):
        for p in legs():
            if p.kind != "fixed":
                continue
            for drive in glw.DRIVES:
                m_lo, m_hi, dv_lo, dv_hi = p.sampled_range[drive.key]
                with self.subTest(leg=(p.a, p.b), drive=drive.key):
                    self.assertLessEqual(p.quarters[drive.key][0], m_hi)
                    self.assertGreaterEqual(p.dv[drive.key][0], dv_lo - 1e-9)
                    self.assertLessEqual(p.dv[drive.key][0], dv_hi + 1e-9)
                    if drive.key == "chemical":
                        self.assertGreaterEqual(p.quarters[drive.key][0], m_lo)

    def test_a_planet_s_capture_orbit_by_hand(self):
        # Mars: GM 42,828.37 km^3/s^2, periapsis a tenth of its 3,389.5 km radius up, e = 0.9. At an
        # excess speed of 2.65 km/s the hyperbola's periapsis speed is sqrt(2.65^2 + 2 GM / rp) = 5.4773
        # and the capture orbit's sqrt(GM (1 + e) / rp) = 4.6722: 0.805 km/s either way.
        self.assertAlmostEqual(float(glw.system_dv("mars", 2.65)), 0.805, places=3)
        self.assertEqual(float(glw.system_dv("ceres", 2.65)), 2.65)  # a rendezvous
        self.assertAlmostEqual(float(glw.parking_dv(2.94)), 3.6, places=1)  # Earth to Mars, the textbook 3.6

    def test_the_chemical_drive_s_reach(self):
        """Design § 2: a chemical fleet's propellant is a round trip to Mars or Venus, one way to Jupiter.
        Since 2026-12-04 it is 13 km/s (the owner; 12 before), which also reaches the Asteroid Belt (a
        rendezvous with Ceres) at the window's optimum and the month after, and never a world of the
        Kuiper Belt."""
        cap = float(re.search(r"(?m)^sr_fl_capacity_chemical = \{ value = ([\d.]+) \}",
                              _raw("common", "script_values", "sr_fleet_values.txt")).group(1))
        self.assertEqual(cap, 13)
        by = {(p.a, p.b): p for p in legs()}
        trip = lambda a, b, off=0: by[(a, b)].dv["chemical"][off]  # noqa: E731
        self.assertLess(trip("earth", "mars") + trip("mars", "earth"), cap)
        self.assertLess(trip("earth", "venus") + trip("venus", "earth"), cap)
        # Mercury by Venus flybys (MercuryFlybyTest), about 9 km/s in every month.
        self.assertTrue(all(dv <= cap for dv in by[("earth", "mercury")].dv["chemical"].values()))
        self.assertLess(trip("earth", "jupiter"), cap)
        self.assertGreater(trip("earth", "jupiter") + trip("jupiter", "earth"), cap)
        self.assertEqual([off for off in (-1, 0, 1) if trip("earth", "ceres", off) <= cap], [0, 1])
        for b in KUIPER:
            self.assertTrue(all(dv > cap for dv in by[("earth", b)].dv["chemical"].values()), b)

    def test_the_tenders_a_trip_needs(self):
        """Supply in transit (the owner, 2026-12-04): a leg costs a month of supply a month, and tenders
        multiply a fleet's months by 1 + their share x sr_fl_tender_supply_factor. The owner's targets, at
        the window's optimum, for a fleet with assault carriers (12 months before tenders): an inner trip
        needs none, the Asteroid Belt and Jupiter on chemical rockets some, Saturn on chemical a fleet mostly
        of tenders, and the torch and antimatter none (a torch trip to the Kuiper Belt, 12.5 months, spends
        under a month of attrition at none)."""
        values = _raw("common", "script_values", "sr_fleet_values.txt")
        def value(name):
            return float(re.search(rf"(?m)^{name} = \{{ value = ([\d.]+) \}}", values).group(1))
        factor, base, tenders = value("sr_fl_tender_supply_factor"), value("sr_fl_endurance_carrier"), \
            value("sr_fl_endurance_tender")
        self.assertEqual(tenders, base * (1 + factor), "a fleet's months run on to a fleet of tenders alone")
        by = {(p.a, p.b): p for p in legs()}

        def need(drive, b):
            months = by[("earth", b)].quarters[drive][0] / 4
            return max(0.0, (months / base - 1) / factor)
        for b in ("venus", "mars"):
            self.assertEqual(need("chemical", b), 0, b)
        self.assertTrue(0 < need("chemical", "ceres") < 0.1)
        self.assertTrue(0.1 < need("chemical", "jupiter") < 0.5)
        self.assertTrue(0.5 < need("chemical", "saturn") < 1)
        for b in ("uranus", "neptune", *KUIPER):   # past any fleet's supply: arrives worn down
            self.assertGreater(by[("earth", b)].quarters["chemical"][0] / 4, tenders, b)
        # A fleet's months stop at the tenders' own (review of #2355); Saturn by chemical rocket, the
        # guide's longest row for warships (18 months before tenders), is under them.
        self.assertLess(by[("earth", "saturn")].quarters["chemical"][0] / 4, tenders)
        for b in ("mars", "ceres", "jupiter", "saturn"):
            self.assertLess(need("fusion", b), 0.1, b)
        for drive in ("torch", "antimatter"):
            for b in ("mercury", "venus", "mars", "ceres", "jupiter", "saturn", "uranus", "neptune", "pluto"):
                self.assertLess(need(drive, b), 0.01, (drive, b))
        # Eris and Sedna, past 80 AU, are more than a torch fleet's supply away without tenders.
        for b in ("eris", "sedna"):
            self.assertGreater(need("torch", b), 0.01, b)

    def test_the_cheapest_leg_out_of_each_location(self):
        """Review of #2355: a fleet away from a dock with less propellant than this can never leave
        (sr_fl_<n>_stranded): the least of every leg out of the location, at any phase, by drive. A
        fleet of rapid response alone reads its drive's (since 2026-12-05 it flies its drive's leg when
        it can't carry its own), so there is no rapid one; and no rapid leg costs less."""
        for loc in glw.LOCATIONS[1:]:
            for drive in glw.DRIVES:
                least = min(float(glw._dv_text(drive, v)) for p in legs() if p.a == loc.key
                            for v in p.dv[drive.key].values())
                rapid = min(float(glw._dv_text(drive, v)) for p in legs() if p.a == loc.key
                            for v in p.rapid_dv[drive.key].values())
                with self.subTest(location=loc.key, drive=drive.key):
                    self.assertEqual(_block(self.text, f"sr_leg_dv_min_from_{drive.key}_{loc.key}").strip(),
                                     f"value = {glw._num(least)}")
                    self.assertGreaterEqual(rapid, least)
        self.assertNotIn("sr_leg_dv_min_from_chemical_earth", self.names)
        self.assertFalse([n for n in self.names if n.startswith("sr_leg_dv_min_from_rapid_")])

    def test_the_file_stays_a_sane_size(self):
        # 12,400 lines in months; about 15,000 in quarters (2026-11-25), whose curves have more steps;
        # about 26,500 with rapid response's own tables for each drive (2026-12-05: its own drive at
        # twice the delta-V, where it read the next drive's); about 40,600 with seventeen locations
        # (2026-12-05: the Belt's and the Kuiper Belt's worlds a location each, those beyond Ceres
        # fixed against the inner four; as cycle legs too, 83,000); about 43,400 with eighteen (Mercury
        # and Venus each a location, cycling against each other and the inner three).
        lines = _raw("common", "script_values", "sr_fleet_legs_generated.txt").count("\n")
        self.assertLess(lines, 45_000)


class MercuryFlybyTest(unittest.TestCase):
    """Mercury by Venus flybys on chemical rockets (the owner, 2026-12-05: "If this is easy-ish, let's
    do it"). Straight from Earth's parking orbit Mercury is 15 to 17 km/s a month on the mean cycle,
    past a chemical fleet's 13; MESSENGER's route, the chemical leg to Venus and then its last Venus
    flyby to Mercury orbit (1,382 days, 2.3 km/s), is about 9 in every month and four years long. A
    leg into Mercury on chemical rockets takes the cheaper of the two; rapid response keeps the direct
    transfer, which its tank holds; the other drives fly direct."""

    @classmethod
    def setUpClass(cls):
        cls.by = {(p.a, p.b): p for p in legs()}
        cls.cap = float(re.search(r"(?m)^sr_fl_capacity_chemical = \{ value = ([\d.]+) \}",
                                  _raw("common", "script_values", "sr_fleet_values.txt")).group(1))

    def test_messenger_s_tail(self):
        self.assertEqual(glw.FLYBY_TAIL_DAYS, 1382)  # 2007-06-05 to 2011-03-18
        self.assertEqual(glw.FLYBY_TAIL_DV, 2.3)
        self.assertEqual((glw.FLYBY_TARGET, glw.FLYBY_VIA), ("mercury", "venus"))

    def test_from_earth_the_flyby_in_every_month(self):
        venus, mercury = self.by[("earth", "venus")], self.by[("earth", "mercury")]
        self.assertEqual(set(venus.quarters["chemical"].values()), {19})  # the Hohmann time to Venus
        lo, hi = min(venus.dv["chemical"].values()), max(venus.dv["chemical"].values())
        weeks = glw.quarters_of(19 * glw.QUARTER_DAYS + glw.FLYBY_TAIL_DAYS)
        self.assertTrue(195 < weeks < 210, weeks)  # about four years
        for off, dv in mercury.dv["chemical"].items():
            with self.subTest(offset=off):
                self.assertEqual(mercury.quarters["chemical"][off], weeks)
                self.assertTrue(lo + 2.3 - 1e-9 <= dv <= hi + 2.3 + 1e-9, dv)
                self.assertLessEqual(dv, self.cap)
                # rapid response: the direct transfer, faster, within twice the tank
                self.assertLess(mercury.rapid_quarters["chemical"][off], 20)
                self.assertLessEqual(mercury.rapid_dv["chemical"][off], glw.RAPID_DV_FACTOR * self.cap + 1e-9)
        for drive in ("fusion", "torch", "antimatter"):
            self.assertLess(max(mercury.quarters[drive].values()), 20, drive)

    def test_into_and_out_of_mercury_but_never_venus_to_mercury(self):
        """Among the inner four, the legs that fly by Venus (four years and more) are Mercury's,
        both ways (MercuryFlybyOutTest), but for Venus to Mercury, direct at 7.9 km/s."""
        inner = ("earth", "mercury", "venus", "mars")
        flies = {(a, b) for (a, b), p in self.by.items() if a in inner and b in inner
                 and any(q > 150 for q in p.quarters["chemical"].values())}
        self.assertEqual(flies, {("earth", "mercury"), ("mars", "mercury"),
                                 ("mercury", "earth"), ("mercury", "venus"), ("mercury", "mars")})
        self.assertLess(max(self.by[("venus", "mercury")].quarters["chemical"].values()), 20)

    def test_a_chemical_fleet_at_earth_may_leave_for_mercury_on_the_flyby(self):
        """The script's leg reads the flyby's figure every month and the tank covers it, so
        sr_fl_<n>_may_depart_mercury's propellant test passes for a full chemical fleet at Earth,
        whose leg is the ordinary chemical one (pace 0)."""
        mercury = self.by[("earth", "mercury")]
        chemical = next(d for d in glw.DRIVES if d.key == "chemical")
        interp = legs_interpreter()
        _, first, _ = plans()
        for month in range(first, first + 48):
            off = glw.leg_offset(month, mercury.epoch, mercury.cycle)
            dv = interp.value("sr_leg_dv_chemical_earth_mercury", month)
            with self.subTest(month=month):
                self.assertAlmostEqual(dv, float(glw._dv_text(chemical, mercury.dv["chemical"][off])), places=6)
                self.assertLessEqual(dv, self.cap)
                self.assertEqual(interp.value("sr_leg_quarters_chemical_earth_mercury", month),
                                 mercury.quarters["chemical"][off])
        trig = _strip(_raw("common", "scripted_triggers", "sr_fleets_generated.txt"))
        vals = _strip(_raw("common", "script_values", "sr_fleets_generated.txt"))
        depart = re.search(r"(?ms)^sr_fl_1_may_depart_mercury = \{.*?^\}", trig).group(0)
        self.assertIn("sr_fl_1_dv_value >= sr_fl_1_leg_dv_mercury", depart)
        reader = re.search(r"(?ms)^sr_fl_1_leg_dv_mercury = \{.*?^\}", vals).group(0)
        self.assertRegex(reader, r"limit = \{ var:sr_fl_1_loc = 1 \}\s*"
                                 r"if = \{ limit = \{ sr_fl_1_pace = 0 \} value = sr_leg_dv_chemical_earth_mercury \}")


class MercuryFlybyOutTest(unittest.TestCase):
    """The way out of Mercury by Venus flybys (2026-12-05: the owner's "a flyby route for chemical
    rockets", which a route in that strands its fleets doesn't meet). Straight out of Mercury's
    capture orbit Earth is 16.1 km/s at the mean cycle's optimum, past the 13 km/s tank; by Venus,
    MESSENGER's tail reversed (by symmetry) then Venus's leg home 45 months on, it is about 8. To
    Venus the tail alone, 2.3 km/s. A fleet refuelled at Mercury, or one that came with full tanks,
    can leave for Venus and for Earth, and an AI fleet there with full tanks isn't stranded; one that
    came in by the flyby, with what that leaves, can't go home."""

    @classmethod
    def setUpClass(cls):
        cls.by = {(p.a, p.b): p for p in legs()}
        cls.cap = float(re.search(r"(?m)^sr_fl_capacity_chemical = \{ value = ([\d.]+) \}",
                                  _raw("common", "script_values", "sr_fleet_values.txt")).group(1))
        cls.tank = glw.RAPID_DV_FACTOR * cls.cap

    def _rapid_direct_where_it_fits(self, p):
        """Rapid response flies direct (a few weeks) where its tank holds that, the flyby
        otherwise: two months either side of the optimum, the direct transfer out of Mercury
        is past 26 km/s. Either way within its tank; at the optimum direct."""
        for off in p.dv["chemical"]:
            with self.subTest(leg=(p.a, p.b), offset=off):
                rq, rdv = p.rapid_quarters["chemical"][off], p.rapid_dv["chemical"][off]
                self.assertLessEqual(rdv, self.tank + 1e-9)
                if rq >= 20:
                    self.assertEqual((rq, rdv), (p.quarters["chemical"][off], p.dv["chemical"][off]))
        self.assertLess(p.rapid_quarters["chemical"][0], 20)

    def test_to_venus_the_tail_alone_and_rapid_response_direct_where_it_fits(self):
        p = self.by[("mercury", "venus")]
        self.assertEqual(glw.FLYBY_TAIL_MONTHS, 45)
        for off in p.dv["chemical"]:
            with self.subTest(offset=off):
                self.assertEqual(p.quarters["chemical"][off], glw.quarters_of(glw.FLYBY_TAIL_DAYS))
                self.assertAlmostEqual(p.dv["chemical"][off], glw.FLYBY_TAIL_DV)
        self._rapid_direct_where_it_fits(p)

    def test_home_the_tail_then_venus_s_leg_home(self):
        p, home = self.by[("mercury", "earth")], self.by[("venus", "earth")]
        lo, hi = min(home.dv["chemical"].values()), max(home.dv["chemical"].values())
        q_lo, q_hi = min(home.quarters["chemical"].values()), max(home.quarters["chemical"].values())
        arrived = self.cap - min(self.by[("earth", "mercury")].dv["chemical"].values())  # the most the way in leaves
        for off, dv in p.dv["chemical"].items():
            with self.subTest(offset=off):
                self.assertTrue(lo + glw.FLYBY_TAIL_DV - 1e-9 <= dv <= hi + glw.FLYBY_TAIL_DV + 1e-9, dv)
                self.assertLessEqual(dv, self.cap)  # a full tank goes home
                self.assertGreater(dv, arrived)  # what the way in leaves doesn't
                q = p.quarters["chemical"][off]
                self.assertTrue(glw.quarters_of(glw.FLYBY_TAIL_DAYS + q_lo * glw.QUARTER_DAYS) <= q
                                <= glw.quarters_of(glw.FLYBY_TAIL_DAYS + q_hi * glw.QUARTER_DAYS), q)
        self._rapid_direct_where_it_fits(p)
        for drive in ("fusion", "torch", "antimatter"):
            self.assertLess(max(p.quarters[drive].values()), 20, drive)

    def test_a_full_fleet_at_mercury_is_not_stranded(self):
        """sr_fl_<n>_stranded reads the cheapest leg out at any phase: by the flyby, the tail to
        Venus, so a fleet with full tanks (or anything over 2.3 km/s) has a way out."""
        legs_file = _raw("common", "script_values", "sr_fleet_legs_generated.txt")
        least = float(re.search(r"(?m)^sr_leg_dv_min_from_chemical_mercury = \{ value = ([\d.]+) \}",
                                legs_file).group(1))
        self.assertAlmostEqual(least, glw.FLYBY_TAIL_DV)
        self.assertLess(least, self.cap)

    def test_the_script_reads_the_way_home_every_month(self):
        p = self.by[("mercury", "earth")]
        chemical = glw.DRIVES[0]
        interp = legs_interpreter()
        _, first, _ = plans()
        for month in range(first, first + 48):
            off = glw.leg_offset(month, p.epoch, p.cycle)
            with self.subTest(month=month):
                dv = interp.value("sr_leg_dv_chemical_mercury_earth", month)
                self.assertAlmostEqual(dv, float(glw._dv_text(chemical, p.dv["chemical"][off])), places=6)
                self.assertLessEqual(dv, self.cap)
                self.assertEqual(interp.value("sr_leg_quarters_chemical_mercury_earth", month),
                                 p.quarters["chemical"][off])


class RapidResponseLegsTest(unittest.TestCase):
    """The owner, 2026-12-05 (decision list item 3, rapid response raids): "these ships are supposed
    to represent building ships with a focus on speed, but the delta V gain from chemical to fusion is
    large. Maybe we should just have them always have ~50% more delta V than other ships at the same
    drive?" And, having seen 1.5's trips: "Could we do double the delta V? I am fine with no way home
    and with running out of supply and not catching the more advanced drive". A fleet of rapid
    response hulls alone flies its own drive at RAPID_DV_FACTOR (2) times the delta-V (until then,
    one drive ahead): the fastest transfer that spends at most that multiple of
    an ordinary fleet's leg (chemical: the departure's cheapest, at most the multiple of a chemical
    fleet's propellant; fusion: its budget; the torch and antimatter: their caps)."""

    @classmethod
    def setUpClass(cls):
        cls.text = _strip(_raw("common", "script_values", "sr_fleet_legs_generated.txt"))
        cls.by = {(p.a, p.b): p for p in legs()}
        cls.cap = glw.fleet_capacity("chemical")

    def test_the_factor_is_the_owner_s_double(self):
        self.assertEqual(glw.RAPID_DV_FACTOR, 2)
        self.assertEqual(self.cap, 13)

    def test_never_slower_than_its_drive_and_a_better_drive_never_slower(self):
        keys = [d.key for d in glw.DRIVES]
        for p in legs():
            for off in p.quarters["chemical"]:
                rapid = [p.rapid_quarters[k][off] for k in keys]
                with self.subTest(leg=(p.a, p.b), offset=off):
                    self.assertEqual(rapid, sorted(rapid, reverse=True))
                    self.assertGreaterEqual(min(rapid), 1)
                    for k in keys:
                        self.assertLessEqual(p.rapid_quarters[k][off], p.quarters[k][off], k)

    def test_faster_where_it_spends_more(self):
        """Where its leg is faster than an ordinary fleet's on the same drive, it spends more on it,
        and no more than its budget: twice fusion's 30 km/s, or twice a chemical fleet's 13."""
        faster = {d.key: 0 for d in glw.DRIVES}
        for p in legs():
            for d in glw.DRIVES:
                for off, q in p.rapid_quarters[d.key].items():
                    if q >= p.quarters[d.key][off]:
                        continue
                    faster[d.key] += 1
                    dv = p.rapid_dv[d.key][off]
                    with self.subTest(leg=(p.a, p.b), drive=d.key, offset=off):
                        self.assertGreaterEqual(dv, p.dv[d.key][off] - 1e-6)
                        if d.budget_kms is not None:
                            self.assertLessEqual(dv, glw.RAPID_DV_FACTOR * d.budget_kms + 1e-6)
        for d in glw.DRIVES:
            self.assertGreater(faster[d.key], 0, d.key)

    def test_rapid_chemical_opens_every_month_its_tank_carries_an_ordinary_leg_for(self):
        """On every leg, in every month whose ordinary chemical transfer a full rapid response fleet's
        tank (RAPID_DV_FACTOR x 13) carries, its own leg fits the tank too: where its faster figure
        doesn't, it takes the ordinary one (review of the rapid branch, 2026-12-05: at 1.5, ten cells,
        Kuiper Belt to Mercury and Venus every month among them). And the larger tank opens months an
        ordinary fleet can't fly, the Asteroid Belt's and the Kuiper Belt's among them."""
        tank = glw.RAPID_DV_FACTOR * self.cap
        chem = glw.DRIVES[0]
        shown = lambda v: float(glw._dv_text(chem, v))  # noqa: E731
        more = 0
        for p in legs():
            for off, v in p.dv["chemical"].items():
                rapid = shown(p.rapid_dv["chemical"][off])
                if shown(v) <= tank:
                    with self.subTest(leg=(p.a, p.b), offset=off):
                        self.assertLessEqual(rapid, tank)
                more += shown(v) > self.cap and rapid <= tank
        self.assertGreater(more, 0)
        for b in ("ceres", "pluto"):
            p = self.by[("earth", b)]
            self.assertTrue(any(shown(p.dv["chemical"][o]) > self.cap and shown(v) <= tank
                                for o, v in p.rapid_dv["chemical"].items()), b)

    def test_the_raid_on_jupiter(self):
        """Item 3's raid: by chemical rocket, a rapid response fleet reached Jupiter in about 8 months
        (fusion's legs) against 33 for any defender. Now it flies its own drive's faster transfer: about
        a third of the 33 months, and still slower than a fusion fleet (the owner: "not catching the
        more advanced drive"). Its own leg home doesn't fit what the fast leg out leaves, but its
        drive's ordinary leg home does, in every phase (the owner, 2026-12-05: a fleet short of its
        own leg flies its drive's, "sure, let's add it"): about 33 months home."""
        p, home = self.by[("earth", "jupiter")], self.by[("jupiter", "earth")]
        window = (-1, 0, 1)
        rapid = min(p.rapid_quarters["chemical"][o] for o in window)
        self.assertLess(rapid, min(p.quarters["chemical"][o] for o in window) / 2.5)
        self.assertGreater(rapid, min(p.quarters["fusion"][o] for o in window))
        for drive, ahead in (("fusion", "torch"), ("torch", "antimatter")):
            self.assertGreater(min(p.rapid_quarters[drive][o] for o in window),
                               min(p.quarters[ahead][o] for o in window), drive)
        left = glw.RAPID_DV_FACTOR * self.cap - p.rapid_dv["chemical"][0]
        self.assertLess(left, min(home.rapid_dv["chemical"].values()))
        self.assertGreaterEqual(left, max(home.dv["chemical"].values()))
        self.assertEqual(min(home.quarters["chemical"].values()), 131)

    def test_a_torch_gains_only_where_its_cap_binds(self):
        """The torch's and antimatter's brachistochrones are faster with the larger cap only where the
        cap binds: never to Mars, so its readers there are its drive's; by torch from Jupiter out (a
        quarter-month there in about half the months), by antimatter on the Kuiper Belt's legs."""
        for drive in ("torch", "antimatter"):
            for name in ("quarters", "dv"):
                for a, b in (("earth", "mars"), ("mars", "earth")):
                    with self.subTest(drive=drive, name=name, leg=(a, b)):
                        self.assertEqual(_block(self.text, f"sr_leg_{name}_rapid_{drive}_{a}_{b}").strip(),
                                         f"value = sr_leg_{name}_{drive}_{a}_{b}")
        saturn = self.by[("earth", "saturn")]
        self.assertLess(saturn.rapid_quarters["torch"][0], saturn.quarters["torch"][0])


class StagedBankTest(unittest.TestCase):
    """A programme with no colony restarts its bar when it stops (its entry fails, deactivates or runs
    `immediate` again); the whole fleets it had staged are kept apart and come back (review L2)."""

    @classmethod
    def setUpClass(cls):
        cls.windows = _strip(_raw("common", "scripted_effects", "sr_launch_window_effects.txt"))
        je = _strip(_raw("common", "journal_entries", "je_space_race.txt"))
        cls.entry = _block(je, "je_space_race_solar_colonization")

    def test_every_stop_banks_before_it_clears(self):
        immediate = _block(self.entry, "\timmediate")
        self.assertLess(immediate.index("sr_launch_bank_staged_fleets = yes"),
                        immediate.index("set_variable = { name = sr_progress_solar_colonization value = 0 }"))
        on_fail = old_block(self.entry, "on_fail")
        self.assertLess(on_fail.index("sr_launch_bank_staged_fleets = yes"),
                        on_fail.index("sr_cleanup_milestone_variables_effect = { MILESTONE = solar_colonization }"))
        effects = _strip(_raw("common", "scripted_effects", "space_race_effects.txt"))
        cleanup = _block(effects, "sr_cleanup_inactive_space_race_milestones")
        self.assertLess(cleanup.index("sr_launch_bank_staged_fleets = yes"),
                        cleanup.index("sr_cleanup_milestone_if_inactive_base = { MILESTONE = solar_colonization }"))

    def test_the_launch_month_restores_first(self):
        month = _block(self.windows, "sr_launch_month")
        self.assertLess(month.index("sr_launch_restore_banked_fleets = yes"), month.index("sr_launch_fleet_ready"))

    def test_banking_keeps_whole_fleets_and_adds_up(self):
        bank = _block(self.windows, "sr_launch_bank_staged_fleets")
        self.assertIn("sr_launch_staged_whole_fleets >= 1", bank)
        # while a world is left: an old save keeps sr_all_colonies_complete with
        # the Moon free, so the flag is history (lunar colonization 2b)
        self.assertIn("sr_any_site_unclaimed = yes", bank)
        self.assertIn("change_variable = { name = sr_launch_banked_fleets add = sr_launch_staged_whole_fleets }", bank)
        self.assertNotIn("set_variable = { name = sr_launch_banked_fleets value = sr_", bank)
        values = _strip(_raw("common", "script_values", "sr_launch_window_values.txt"))
        whole = _block(values, "sr_launch_staged_whole_fleets")
        self.assertEqual(re.findall(r"(value|divide|floor) = (\S+)", whole),
                         [("value", "sr_progress_solar_colonization_value"), ("divide", "sr_solar_colonization_goal"),
                          ("floor", "yes")])
        restore = _block(self.windows, "sr_launch_restore_banked_fleets")
        self.assertIn("change_local_variable = { name = sr_launch_restored multiply = sr_solar_colonization_goal }", restore)
        self.assertIn("remove_variable = sr_launch_banked_fleets", restore)


if __name__ == "__main__":
    unittest.main()
