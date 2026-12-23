"""The people of each age a start on another date gives a census seed (te_demog_start_ring; companions/late_start_1946).

- the main mod gives nothing, so its seeds are the stable structure as before;
- a ring that is given stays in its proportions, scaled to the state's people, with every figure counted from it;
- a later seed takes the years' deaths off it and leaves those born since alone, as the model does;
- the deploy's flattening keeps the effect's name, or a companion's file of the same path would replace nothing.

Run: python3 -m unittest test_demographics_start_ring -v
"""

import sys
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

import demographics_model as M  # noqa: E402
import demographics_params as P  # noqa: E402
import flatten_scripted_effects as FL  # noqa: E402
from test_demographics_registry import START_RING_EFFECTS, _block, _engine_for, _text  # noqa: E402  (no TestCase)

INP = M.Inputs(sol=14, literacy=0.35, urban_share=0.2, techs=frozenset({"medical_degrees"}),
               laws=frozenset({"law_women_in_the_fields"}))
POP = 250000.0
OLDEST = 95
# a ring with a war's marks: few children born in it, few men of fighting age
WOMEN = [900.0 - 8 * a if a >= 5 else 500.0 for a in range(OLDEST + 1)]
MEN = [w * (0.6 if 20 <= a <= 45 else 1.02) for a, w in enumerate(WOMEN)]


def given_effect(year, years=0):
    lines = ["set_local_variable = { name = te_dg_given value = 1 }",
             f"set_local_variable = {{ name = te_dg_given_to value = {OLDEST} }}",
             f"set_local_variable = {{ name = te_dg_given_years value = {years} }}"]
    for a in range(OLDEST + 1):
        k = (year - a) % P.RING_YEARS
        lines += [f"set_variable = {{ name = te_dg_f{k} value = {WOMEN[a]} }}",
                  f"set_variable = {{ name = te_dg_m{k} value = {MEN[a]} }}"]
    return {"te_demog_start_ring": "\n".join(lines)}


class TestStartRing(unittest.TestCase):

    def seed_both(self, year=1946, years=0):
        eng = _engine_for(INP, year, POP, effects=given_effect(year, years))
        # an older ring's leftovers, which the seed must clear
        old = (year - OLDEST - 5) % P.RING_YEARS
        eng.vars[f"te_dg_f{old}"] = eng.vars[f"te_dg_m{old}"] = 50.0
        eng.call("te_demog_seed")
        with unittest.mock.patch.object(M, "growth_factor", lambda nrr: eng.locals["te_dg_d"]):
            ring = M.seed(INP, year, POP, given={"f": WOMEN, "m": MEN, "years": years})
        return eng, ring

    def check(self, eng, ring, year):
        rows = ring.by_age()
        for a, f, m in rows[:-1]:
            k = (year - a) % P.RING_YEARS
            if a > OLDEST:
                self.assertNotIn(f"te_dg_f{k}", eng.vars, a)
                self.assertNotIn(f"te_dg_m{k}", eng.vars, a)
                continue
            self.assertAlmostEqual(eng.vars[f"te_dg_f{k}"], f, delta=1e-4 * f, msg=a)
            self.assertAlmostEqual(eng.vars[f"te_dg_m{k}"], m, delta=1e-4 * m, msg=a)
        self.assertAlmostEqual(sum(f + m for _a, f, m in rows), POP, places=3)
        for c in range(len(P.MIGRANT_CLASSES)):
            self.assertAlmostEqual(eng.vars[f"te_dg_cm{c}"], ring.class_m[c], delta=1e-3 * ring.class_m[c])
        self.assertAlmostEqual(eng.vars["te_dg_fam"], ring.fam, delta=1e-3 * ring.fam)
        qf, qm, _ = M.group_rates(INP)
        want = M.work_figures(ring, INP, M.old_age(qf, qm))
        self.assertAlmostEqual(eng.vars["te_dg_wa_share"], want["wa_share"], places=4)
        self.assertAlmostEqual(eng.vars["te_dg_at_work"], want["at_work"], places=4)

    def test_the_given_ages_stay(self):
        eng, ring = self.seed_both()
        self.check(eng, ring, 1946)
        # the proportions as given, and the wars' marks in the figures
        self.assertAlmostEqual(eng.vars[f"te_dg_m{(1946 - 30) % P.RING_YEARS}"]
                               / eng.vars[f"te_dg_f{(1946 - 30) % P.RING_YEARS}"], 0.6, places=4)
        self.assertLess(eng.vars["te_dg_sex_balance"], 85)

    def test_a_later_seed_takes_the_years_deaths(self):
        eng, ring = self.seed_both(year=1949, years=3)
        self.check(eng, ring, 1949)
        qf, _qm, _ = M.group_rates(INP)
        old, young = ring.f[(1949 - 80) % P.RING_YEARS], ring.f[(1949 - 2) % P.RING_YEARS]
        self.assertAlmostEqual(old / young, WOMEN[80] * (1 - 3 * qf[P.group_of(79)] / 1e5) / WOMEN[2], places=6)

    def test_the_main_mod_gives_none(self):
        body = " ".join(line for line in _block(_text(START_RING_EFFECTS), "te_demog_start_ring").split("\n")).split()
        self.assertEqual(" ".join(body), "set_local_variable = { name = te_dg_given value = 0 }")

    def test_the_deploy_keeps_its_name(self):
        self.assertIn("te_demog_start_ring", FL.KEEP)


if __name__ == "__main__":
    unittest.main()
