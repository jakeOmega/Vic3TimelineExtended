"""The organization's movement link (te_pa_org_link_effects.txt, te_pa_org_link_values.txt; the owner, 2026-12-17).

Runs te_pa_org_link_quarter on the locals' model organization (test_pa_locals.World) through the holding records'
interpreter, with its movement's activism and its holdings' reach pinned, and reads the term it places
(te_pa_org_mob_m), the drive's rung (te_pa_org_drive_m) and the volunteers' price factor. The figures are
docs/systems/mod_systems/private_actors.md § Organizations, "The movement link".
"""
import unittest

from test_pa_locals import World, runner


def link(act=0.0, stage=1, reach=1.0, cell=0.2, mil=0.0, mob=None, funds=10000.0, bold=0.0, frozen=False,
         dues_year=400.0, rebellion=0.0, promise=0.0):
    w = World()
    w.mv.vars.update({"te_pa_stage": float(stage), "te_pa_mil": float(mil), "te_pa_funds": funds})
    if mob is not None:
        w.mv.vars["te_pa_org_mob_m"] = mob
    if frozen:
        w.mv.vars["te_pa_org_cw"] = 1.0
    pins = {"te_reb_act_now": rebellion, "te_sg_act_now": promise,
            "te_pa_org_link_act_value": act, "te_pa_org_reach_org": reach, "te_pa_org_reach_cell": cell,
            "te_pa_v_bold": bold, "te_pa_ma_dues_year": dues_year, "te_pa_funds_quarter": dues_year / 4}
    run = runner(w, pins)
    run.quiet = run.quiet - {"te_pa_org_link_clear"}       # the locals' tests log it; here it runs
    run.run("te_pa_org_link_quarter = yes", w.mv)
    return w.mv.vars, run


class MobilizationTest(unittest.TestCase):

    def test_a_quiet_movement_is_lifted_to_its_floor(self):
        v, _ = link(act=0.0)
        self.assertAlmostEqual(v["te_pa_org_mob_m"], 0.16)      # 0.15, rounded to the 0.02 rung

    def test_the_floor_scales_with_reach(self):
        v, _ = link(act=0.0, reach=0.4)
        self.assertAlmostEqual(v["te_pa_org_mob_m"], 0.06)      # 0.15 x 0.4

    def test_its_own_term_is_left_out_of_the_reading(self):
        # activism 0.16 of which 0.16 is its own: the movement alone is at 0, so it keeps the term
        v, _ = link(act=0.16, mob=0.16)
        self.assertAlmostEqual(v["te_pa_org_mob_m"], 0.16)

    def test_a_rebellion_s_part_is_left_out_of_the_reading(self):
        # Relief took 0.2: the movement alone is at 0.3, inside the band, so nothing refills it
        v, _ = link(act=0.1, rebellion=-0.2)
        self.assertNotIn("te_pa_org_mob_m", v)
        # and force added 0.3 to a quiet movement, which still needs its floor
        v, _ = link(act=0.3, rebellion=0.3)
        self.assertAlmostEqual(v["te_pa_org_mob_m"], 0.16)

    def test_a_promise_s_part_is_left_out_of_the_reading(self):
        # a promised date took 0.1: the movement alone is at 0.2, inside the band
        v, _ = link(act=0.1, promise=-0.1)
        self.assertNotIn("te_pa_org_mob_m", v)

    def test_inside_the_band_nothing(self):
        v, _ = link(act=0.3)
        self.assertNotIn("te_pa_org_mob_m", v)

    def test_an_open_organization_restrains_at_most_14(self):
        v, _ = link(act=0.65)
        self.assertAlmostEqual(v["te_pa_org_mob_m"], -0.10)     # half of 0.2 past 0.45
        v, _ = link(act=1.0)
        self.assertAlmostEqual(v["te_pa_org_mob_m"], -0.14)

    def test_underground_restrains_nobody(self):
        v, _ = link(act=0.95, stage=3, reach=0.2, cell=1.0)
        self.assertNotIn("te_pa_org_mob_m", v)

    def test_armed_floor_rises_with_militancy(self):
        v, _ = link(act=0.0, stage=4, reach=0.2, cell=1.0, mil=100)
        self.assertAlmostEqual(v["te_pa_org_mob_m"], 0.4)       # 0.8, held to the push's 0.4

    def test_frozen_moves_nothing(self):
        v, _ = link(act=0.0, mob=0.2, frozen=True)
        self.assertNotIn("te_pa_org_mob_m", v)
        self.assertNotIn("te_pa_org_drive_m", v)


class DriveTest(unittest.TestCase):

    def test_spends_half_a_quarters_dues_above_a_years_reserve(self):
        v, _ = link(act=0.3, funds=1000.0)
        self.assertAlmostEqual(v["te_pa_funds"], 950.0)          # 100 a quarter x 0.5
        self.assertEqual(v["te_pa_org_drive_m"], 4)              # 0.5 x reach 1 x 8

    def test_keeps_a_years_dues(self):
        v, _ = link(act=0.3, funds=405.0)
        self.assertEqual(v["te_pa_funds"], 405.0)
        self.assertNotIn("te_pa_org_drive_m", v)

    def test_not_underground(self):
        v, _ = link(act=0.5, stage=3, funds=1000.0)
        self.assertNotIn("te_pa_org_drive_m", v)


class VolunteersTest(unittest.TestCase):

    def test_activism_prices_the_open_body(self):
        for act, want in ((0.0, 1.25), (0.25, 1.0), (0.5, 0.75), (0.9, 0.75)):
            w = World()
            run = runner(w, {"te_pa_org_link_act_value": act})
            self.assertAlmostEqual(run.value("te_pa_org_vol_value", w.mv), want)


if __name__ == "__main__":
    unittest.main()
