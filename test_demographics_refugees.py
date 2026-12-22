"""Who counts as a refugee in the census (docs/systems/mod_systems/demographics.md § Flows, 2026-12-22): departures by
the trouble of the state they leave (te_demog_crisis), arrivals by the country's own losing states (te_dg_ref_in), and
Violent Hostility's expulsions as known moves of refugees. The script runs in test_demographics_registry's interpreter
against scripts/analysis/demographics_model.py."""

import unittest

import test_demographics_registry as R
from test_demographics_registry import ROOT, _block, _text

import demographics_model as M  # noqa: E402  (test_demographics_registry puts scripts/analysis on the path)
import demographics_params as P  # noqa: E402
import demographics_rebook as RB  # noqa: E402

EXTRA_EFFECTS = ROOT / "common" / "scripted_effects" / "extra_effects.txt"
RESETTLE_EFFECTS = ROOT / "common" / "scripted_effects" / "te_demog_resettle_effects.txt"


class TestOriginTrouble(unittest.TestCase):
    def trouble(self, devastation=0.0, turmoil=0.0, occupied=0.0, famine=False, war=False):
        eng = R._CountryEngine(fixtures={"devastation": devastation, "turmoil": turmoil, "enemy_occupation": occupied},
                               triggers={"has_famine": famine, "is_at_war": war})
        got = eng.value("te_demog_crisis")
        want = M.origin_trouble(devastation, turmoil, occupied if war else 0.0, famine)
        self.assertAlmostEqual(got, want, places=5)
        return got

    def test_a_war_overseas_makes_no_refugees_at_home(self):
        self.assertEqual(self.trouble(war=True), 0.0)

    def test_occupation_counts_by_the_share_held_and_only_at_war(self):
        self.assertAlmostEqual(self.trouble(war=True, occupied=0.5), P.CRISIS_OCCUPIED / 2, places=5)
        self.assertAlmostEqual(self.trouble(war=True, occupied=1.0), P.CRISIS_OCCUPIED, places=5)
        self.assertEqual(self.trouble(war=False, occupied=0.5), 0.0)

    def test_mild_turmoil_makes_none(self):
        self.assertEqual(self.trouble(turmoil=0.15), 0.0)
        self.assertAlmostEqual(self.trouble(turmoil=0.4), 0.25, places=5)
        self.assertAlmostEqual(self.trouble(turmoil=0.05, devastation=0.3), 0.3, places=5,
                               msg="calm takes nothing off the rest")

    def test_famine_and_the_ceiling(self):
        self.assertAlmostEqual(self.trouble(famine=True), P.CRISIS_FAMINE, places=5)
        self.assertEqual(self.trouble(famine=True, devastation=0.8, turmoil=0.5, war=True, occupied=1.0), 1.0)


class TestCountryShare(unittest.TestCase):
    """te_dg_ref_in, inside the country census, against demographics_model.country_refugee_share."""

    @classmethod
    def setUpClass(cls):
        R.TestCountry.setUpClass()

    def census(self, moves, known=None):
        states = []
        for net, share in moves:
            s = dict(R.TestCountry._three[0])
            s["te_dg_net_migration"] = float(net)
            s.pop("te_dg_ref_share", None)
            if share is not None:
                s["te_dg_ref_share"] = share
            states.append(s)
        for i, net in (known or {}).items():
            states[i]["te_dg_rs_net"] = float(net)
            states[i]["te_dg_net_migration"] += net
        eng = R._CountryEngine(states=states, fixtures={"year": 1900.0},
                               triggers={"is_ai": False, "te_demog_cohorts_run": True})
        eng.call("te_demog_country_census")
        got = eng.vars["te_dg_ref_in"]
        self.assertAlmostEqual(got, M.country_refugee_share([(n, s or 0.0) for n, s in moves]), places=4)
        return eng, got

    def test_moves_inside_carry_the_losing_states_share(self):
        # 8,000 of the 10,000 who left fled, and all of them stayed in the country
        self.assertAlmostEqual(self.census([(-10000, 0.8), (6000, None), (4000, None)])[1], 0.8, places=4)

    def test_arrivals_from_abroad_dilute_it(self):
        self.assertAlmostEqual(self.census([(-10000, 0.8), (40000, 0.5)])[1], 0.2, places=4,
                               msg="a gaining state's own share doesn't count")

    def test_a_country_losing_people_abroad_keeps_the_leavers_share(self):
        self.assertAlmostEqual(self.census([(-10000, 0.8), (-30000, None), (5000, None)])[1], 0.2, places=4)

    def test_nothing_without_both_sides(self):
        self.assertEqual(self.census([(-10000, 0.8), (-5000, 0.3)])[1], 0.0)
        self.assertEqual(self.census([(9000, 0.4), (5000, None)])[1], 0.0)

    def test_known_moves_stay_out(self):
        self.assertAlmostEqual(self.census([(-10000, 0.8), (10000, None)], known={0: -50000, 1: 50000})[1], 0.8,
                               places=4)

    def test_next_years_arrivals_read_it(self):
        eng, got = self.census([(-10000, 0.8), (10000, None)])
        self.assertAlmostEqual(eng.value_in(eng.states[1], "te_demog_arrivals_refugee"), got, places=5)
        del eng.vars["te_dg_ref_in"]
        self.assertEqual(eng.value_in(eng.states[1], "te_demog_arrivals_refugee"), 0.0, "before the first census")


class TestStep(R.TestCohortScript):
    """The step takes its side's share: departures the state's own trouble, arrivals the owner's figure."""

    def test_each_side_reads_its_own(self):
        for migration in (-6000.0, 6000.0, 0.0):
            with self.subTest(migration=migration):
                flows = dict(eb=2500.0, ed=2100.0, migration=migration, crisis=0.35, fjob_share=0.1)
                eng, *_ = self.step_both(flows=flows)
                self.assertEqual(eng.locals["te_dg_refugee"], 0.35 if migration else 0.0)
                self.assertEqual(eng.vars.get("te_dg_ref_share"), 0.35 if migration else None)

    def test_a_seed_clears_the_share(self):
        eng = R._engine_for(self.INP, 1836, self.POP)
        eng.vars["te_dg_ref_share"] = 0.4
        eng.call("te_demog_seed")
        self.assertNotIn("te_dg_ref_share", eng.vars)


# the base class's own tests run in test_demographics_registry
for _name in [n for n in dir(R.TestCohortScript) if n.startswith("test_")]:
    setattr(TestStep, _name, None)


class TestExpulsions(unittest.TestCase):
    def test_booked_as_refugees_at_both_ends(self):
        self.assertEqual(list(P.RESETTLE_PROFILES).index("special_settlements"), 4)
        self.assertEqual(P.RESETTLE_PROFILES["special_settlements"], (("refugee", 1.0, None),))
        for side, total in (("o", "te_dg_rs_out"), ("i", "te_dg_rs_in")):
            eng = R._CountryEngine(fixtures={}, triggers={"te_demog_cohorts_run": True, "te_demog_has_census": True})
            eng.locals["te_dg_expelled"] = 8000.0
            eng.run([("te_demog_note_expelled", "=", [("SIDE", "=", side), ("NAME", "=", total)])])
            self.assertAlmostEqual(eng.vars[total], 8000.0, places=2)
            booked = {(c, s): eng.vars.get(f"te_dg_rs_{side}_{s}{c}", 0.0)
                      for c in range(len(P.MIGRANT_CLASSES)) for s in "fm"}
            for (c, s), people in booked.items():
                self.assertAlmostEqual(people, 4000.0 * P.MIGRANT_PROFILE["refugee"]["weights"][c], delta=1.0,
                                       msg=f"class {c} {s}")

    def test_the_helper_counts_before_it_moves(self):
        body = _block(_text(EXTRA_EFFECTS), "trigger_mass_migration")
        self.assertLess(body.index("te_dg_expelled add = total_size"), body.index("move_partial_pop"))
        self.assertLess(body.index("te_dg_expelled multiply = $POP_RATIO$"), body.index("te_demog_note_expelled"))
        self.assertIn("te_demog_note_expelled = { SIDE = o NAME = te_dg_rs_out }", body)
        target = body[body.index("scope:migration_target = {"):]
        self.assertIn("te_demog_note_expelled = { SIDE = i NAME = te_dg_rs_in }", target)
        note = _block(_text(RESETTLE_EFFECTS), "te_demog_note_expelled")
        for need in ("te_demog_cohorts_run = yes", "te_demog_has_census = yes"):
            self.assertIn(need, note)


class TestRebook(unittest.TestCase):
    """The offline re-walk takes the share the step stored, or an old save's trouble for its departures."""

    def test_share(self):
        rec = {"devastation": 20.0, "vars": {"te_dg_net_migration": -500.0, "te_dg_in_turm": 0.25}}
        self.assertAlmostEqual(RB.refugee_share(rec), 0.3)
        rec["vars"]["te_dg_net_migration"] = 500.0
        self.assertEqual(RB.refugee_share(rec), 0.0)
        rec["vars"]["te_dg_ref_share"] = 0.6
        self.assertEqual(RB.refugee_share(rec), 0.6)


if __name__ == "__main__":
    unittest.main()
