"""The workforce's turnover (owner, 2026-12-22): as many extra births as deaths while the game's workforce trails the
census's far behind (te_demog_workforce_turnover, te_demog_work_effects.txt), against demographics_model
.workforce_turnover, and out of everything the census reads (te_demog_turnover_walk)."""

import random
import unittest

import test_demographics_registry as registry
import test_demographics_work as work
from test_demographics_work import M, P, _target

BORN, DIED = "te_demog_census_turnover_births", "te_demog_census_turnover_deaths"
POP = 1_000_000.0
BARE_B, BARE_D = 90e6, 110e6   # a rich state's bare curves, a month x 100,000


def _state(wa=0.8, at=0.68, engine=0.44, cbr=8.8, m_in_force=True, reached=1.0, reached_d=1.0, **kw):
    eng = work._state(wa=wa, at=at, **kw)
    eng.fixtures["state_population"] = POP
    eng.locals.update(te_dg_w_eb0=BARE_B, te_dg_w_ed0=BARE_D, te_dg_w_eb0m=BARE_B * reached,
                      te_dg_w_ed0m=BARE_D * reached_d)
    eng.vars.update(te_dg_wf_engine=engine, te_dg_cbr=cbr)
    if m_in_force:
        eng.vars["te_dg_mb"] = 0.0
    return eng


class TestTurnover(unittest.TestCase):
    def test_the_owners_2013_state(self):
        """0.44 of the people at work against an aim of 0.544 at 8.8 births per 1,000: the most, 20 per 1,000 each way,
        and the pops set at the ceiling."""
        eng = _state()
        eng.call("te_demog_workforce_refresh")
        self.assertAlmostEqual(eng.vars["te_dg_tn"], P.WF_TURNOVER_MAX, places=5)
        for name, bare in ((BORN, BARE_B), (DIED, BARE_D)):
            self.assertAlmostEqual(eng.modifiers[name] * bare / 1e5 * 12 / POP, P.WF_TURNOVER_MAX, places=5, msg=name)
        self.assertAlmostEqual(0.25 + eng.vars["te_dg_mw"], P.WF_POP_RATIO_MAX, places=4)

    def test_it_matches_the_model(self):
        rng, seen = random.Random(1222), 0
        for _ in range(120):
            wa, at = rng.uniform(0.6, 0.8), rng.uniform(0.4, 0.77)
            engine = 0.25 + _target(wa, at) + rng.uniform(-0.08, 0.08)
            cbr, slaves = rng.choice((0.0, 6.0, 12.0, 38.0)), rng.random() < 0.3
            eng = _state(wa=wa, at=at, engine=engine, cbr=cbr, slaves=slaves)
            eng.call("te_demog_workforce_refresh")
            want = M.workforce_turnover(_target(wa, at), 0.0, 0.25, engine, cbr, slaves)
            self.assertAlmostEqual(eng.vars.get("te_dg_tn", 0.0), want, places=4, msg=(wa, at, engine, cbr, slaves))
            self.assertEqual(BORN in eng.modifiers, want > 0)
            self.assertEqual(DIED in eng.modifiers, want > 0)
            seen += 0 < want < P.WF_TURNOVER_MAX
        self.assertGreater(seen, 3, "cases between none and the most")

    def test_none_where_it_isnt_needed(self):
        for why, kw in (("a small gap", dict(engine=0.53)), ("births enough", dict(cbr=38.0, engine=0.535, at=0.70)),
                        ("the census doesn't set births", dict(m_in_force=False)),
                        ("famine: births floored", dict(reached=1 / 800)), ("deaths floored", dict(reached_d=0.8)),
                        ("not Full", dict(full=False))):
            with self.subTest(why):
                eng = _state(**kw)
                eng.call("te_demog_workforce_refresh")
                self.assertNotIn(BORN, eng.modifiers)
                self.assertNotIn("te_dg_tn", eng.vars)

    def test_floored_pops_count_in_the_size(self):
        """The terms divide by every pop's bare curve, and at the curves' lowest rates they stay under the cap: Oklahoma's
        294 (2026-12-22) came from the unfloored pops' curve alone."""
        full, part = _state(), _state(reached=0.92, reached_d=0.95)
        for eng in (full, part):
            eng.call("te_demog_workforce_refresh")
        for name in (BORN, DIED):
            self.assertEqual(part.modifiers[name], full.modifiers[name])
        for lowest in (80.0, 100.0):
            self.assertLess(P.WF_TURNOVER_MAX * 1e5 / 12 / lowest, P.WF_TURNOVER_TERM_MAX)
        thin = _state()
        thin.locals.update(te_dg_w_eb0=BARE_B / 100, te_dg_w_eb0m=BARE_B / 100)
        thin.call("te_demog_workforce_refresh")
        self.assertAlmostEqual(thin.modifiers[BORN], P.WF_TURNOVER_TERM_MAX, places=5)

    def test_it_goes_when_the_gap_has_closed_and_with_the_census_terms(self):
        for call, engine in (("te_demog_workforce_refresh", 0.543), ("te_demog_rates_clear", 0.44)):
            with self.subTest(call):
                eng = _state(engine=engine)
                eng.vars.update(te_dg_tn=0.02, te_dg_tn_b=1.8, te_dg_tn_d=1.5)
                eng.modifiers.update({BORN: 1.8, DIED: 1.5})
                eng.call(call)
                self.assertFalse({BORN, DIED} & set(eng.modifiers))
                self.assertFalse({"te_dg_tn", "te_dg_tn_b", "te_dg_tn_d"} & set(eng.vars))

    def test_half_the_gap_in_about_four_years(self):
        def years(turnover):
            x, aim, cbr = 0.439, 0.545, 8.8
            for year in range(1, 60):
                target = aim - 0.25
                extra = M.workforce_turnover(target, 0.0, 0.25, x, cbr) if turnover else 0.0
                rate = cbr + 1000 * extra
                x += M.workforce_pull_share(rate) * (0.25 + target + M.workforce_lead(target, 0.0, 0.25, x, rate) - x)
                self.assertLessEqual(x, aim)
                if x >= 0.492:
                    return year
        self.assertLessEqual(years(True), 5)
        self.assertGreaterEqual(years(False), 12)


class TestTheCensusNeverSeesIt(unittest.TestCase):
    """The window's events, M and the start's rates come out as they would without it."""

    PARTS = registry.TestWindowEvents()   # its walk and engine, as helpers
    TERMS = (2.0, 1.6)

    def _run(self, on, pops):
        eng = self.PARTS._engine()
        eng.vars.update(te_dg_mb=-0.3, te_dg_md=-0.25, te_dg_stepped=1.0, te_dg_cbr_model=self.PARTS.CBR,
                        te_dg_cdr_model=self.PARTS.CDR, te_dg_sr_b=9.0, te_dg_sr_d=8.0)
        eng.modifiers.update(te_demog_census_births_down=0.3, te_demog_census_deaths_down=0.25)
        read = list(self.PARTS._set_reads(eng, 0.02, 0.05))
        if on:
            eng.vars.update(te_dg_tn=0.02, te_dg_tn_b=self.TERMS[0], te_dg_tn_d=self.TERMS[1])
            eng.modifiers.update({BORN: self.TERMS[0], DIED: self.TERMS[1]})
            read = [r + t for r, t in zip(read, self.TERMS)]
            eng.fixtures["modifier:state_birth_rate_mult"], eng.fixtures["modifier:state_mortality_mult"] = read
        eng.locals.update(self.PARTS.walk(pops, *read))
        eng.call("te_demog_turnover_walk")
        eng.call("te_demog_window_events")
        eng.call("te_demog_rates_refresh")
        return eng

    def test_the_window_and_the_terms_are_the_same_with_it_on(self):
        off, on = self._run(False, self.PARTS.STEADY), self._run(True, self.PARTS.STEADY)
        for name in ("te_dg_eb", "te_dg_ed", "te_dg_mb", "te_dg_md", "te_dg_sr_b", "te_dg_sr_d", "te_dg_sp_d",
                     "te_dg_os_b", "te_dg_os_d"):
            self.assertAlmostEqual(on.vars[name], off.vars[name], places=4, msg=name)
        bare_b, bare_d = (sum(p[i] for p in self.PARTS.STEADY) for i in (0, 1))
        net = (self.TERMS[0] * bare_b - self.TERMS[1] * bare_d) / 2 * 12 / 1e5
        self.assertAlmostEqual(on.vars["te_dg_tn_net"], net, places=2)
        self.assertNotIn("te_dg_tn_net", off.vars)


if __name__ == "__main__":
    unittest.main()
