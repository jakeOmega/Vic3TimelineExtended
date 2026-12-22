"""Who counts as a refugee in the census (docs/systems/mod_systems/demographics.md § Flows, 2026-12-22): departures by
the trouble of the state they leave (te_demog_crisis), arrivals by the country's own losing states (te_dg_ref_in), and
Violent Hostility's expulsions as known moves of refugees. The script runs in test_demographics_registry's interpreter
against scripts/analysis/demographics_model.py."""

import re
import unittest

import test_demographics_registry as R
from test_demographics_registry import ROOT, _block, _text

import demographics_model as M  # noqa: E402  (test_demographics_registry puts scripts/analysis on the path)
import demographics_params as P  # noqa: E402
import demographics_rebook as RB  # noqa: E402

EXTRA_EFFECTS = ROOT / "common" / "scripted_effects" / "extra_effects.txt"
SKILL_EFFECTS = ROOT / "common" / "scripted_effects" / "te_demog_skills_effects.txt"
SKILL_VALUES = ROOT / "common" / "script_values" / "te_demog_skills_values.txt"
SKILLS = ("letters", "science", "mechanics", "crafts", "commerce", "command")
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

    def test_severe_starvation_counts_as_a_famine(self):
        for share, want in ((0.04, 0.0), (0.05, P.CRISIS_FAMINE)):
            eng = R._CountryEngine(fixtures={"devastation": 0.0, "turmoil": 0.0},
                                   triggers={"has_famine": False, "is_at_war": False})
            eng.vars["te_dg_sev_share"] = share
            self.assertAlmostEqual(eng.value("te_demog_crisis"), want, places=5)

    def test_famine_and_the_ceiling(self):
        self.assertAlmostEqual(self.trouble(famine=True), P.CRISIS_FAMINE, places=5)
        self.assertEqual(self.trouble(famine=True, devastation=0.8, turmoil=0.5, war=True, occupied=1.0), 1.0)


class TestCountryShare(unittest.TestCase):
    """te_dg_ref_in, inside the country census, against demographics_model.country_refugee_share."""

    @classmethod
    def setUpClass(cls):
        R.TestCountry.setUpClass()

    def census(self, moves, known=None, world=None, intake=1.0):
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
        fixtures = {"year": 1900.0, "te_demog_refugee_intake": intake}
        if world is not None:
            fixtures["global_var:te_dg_wref"] = world
        eng = R._CountryEngine(states=states, fixtures=fixtures,
                               triggers={"is_ai": False, "te_demog_cohorts_run": True})
        eng.call("te_demog_country_census")
        got = eng.vars["te_dg_ref_in"]
        self.assertAlmostEqual(got, M.country_refugee_share([(n, s or 0.0) for n, s in moves],
                                                              min(1.0, (world or 0.0) * intake)), places=4)
        return eng, got

    def test_moves_inside_carry_the_losing_states_share(self):
        # 8,000 of the 10,000 who left fled, and all of them stayed in the country
        self.assertAlmostEqual(self.census([(-10000, 0.8), (6000, None), (4000, None)])[1], 0.8, places=4)

    def test_arrivals_from_abroad_dilute_it(self):
        self.assertAlmostEqual(self.census([(-10000, 0.8), (40000, 0.5)])[1], 0.2, places=4,
                               msg="a gaining state's own share doesn't count")

    def test_a_country_losing_people_abroad_keeps_the_leavers_share(self):
        self.assertAlmostEqual(self.census([(-10000, 0.8), (-30000, None), (5000, None)])[1], 0.2, places=4)

    def test_arrivals_from_abroad_take_the_worlds_share_by_the_intake(self):
        eng, got = self.census([(9000, None), (5000, None)], world=0.2, intake=0.5)
        self.assertAlmostEqual(got, 0.1, places=4)
        self.assertAlmostEqual(self.census([(-10000, 0.8), (40000, None)], world=0.2)[1], 0.35, places=4)
        eng, got = self.census([(9000, None)], world=0.6, intake=2.0)
        self.assertEqual((got, eng.vars["te_dg_ref_fgn"]), (1.0, 1.0), "never past all of them")

    def test_the_leavers_share_is_kept_for_the_world(self):
        self.assertAlmostEqual(self.census([(-10000, 0.8), (-30000, None), (5000, None)])[0].vars["te_dg_ref_out"],
                               0.2, places=4)
        self.assertEqual(self.census([(5000, None)])[0].vars["te_dg_ref_out"], 0.0)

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


class _WorldEngine(R._CountryEngine):
    """every_country over `countries` (variables, and modifiers as modifier:<type>), set_global_variable as a fixture."""

    def __init__(self, countries):
        super().__init__(fixtures={"te_demog_total_population": 1e6}, effects=R._raw_blocks([SKILL_EFFECTS]))
        self.values.update(R._raw_blocks([SKILL_VALUES]))
        self.fixtures.update({m.group(1): float(m.group(2)) for m in
                              re.finditer(r"(?m)^(te_demog_k_sk_\w+) = ([\d.]+)", _text(SKILL_VALUES))})
        self.countries = countries

    def number(self, tok):
        return self.vars.get(tok, 0.0) if tok.startswith("modifier:") else super().number(tok)

    def run(self, items):
        for item in items:
            key, _, arg = item
            if key == "every_country":
                saved = self.vars
                for self.vars in self.countries:
                    self.run([i for i in arg if i[0] != "limit"])
                self.vars = saved
            elif key == "set_global_variable":
                self.fixtures[f"global_var:{R._find(arg, 'name')}"] = self.value(R._find(arg, "value"))
            elif key == "else_if" or key == "else":
                continue        # taken with its if, below
            elif key == "if":
                i = items.index(item)
                chain = [item]
                for later in items[i + 1:]:
                    if later[0] not in ("else_if", "else"):
                        break
                    chain.append(later)
                for k, _, body in chain:
                    limit = [x for x in body if x[0] == "limit"]
                    if k == "else" or self.holds(limit[0][2]):
                        self.run([x for x in body if x[0] != "limit"])
                        break
            else:
                super().run([item])


class TestWorld(unittest.TestCase):
    """te_demog_sk_world: the refugees who left arrive, shared by intake, and the laws' skill lines leave them out."""

    def country(self, net, ref_out=0.0, intake=0.0, skill=0.5, draw=0.0, leaver=0.0):
        return {"te_dg_sk_fgn": 1.0, "te_dg_net_migration": float(net), "te_dg_ref_out": ref_out,
                "modifier:country_refugee_intake_mult": intake, "modifier:country_migrant_skill_mult": draw,
                "modifier:country_emigrant_skill_mult": leaver, **{f"te_dg_sk_{a}": skill for a in SKILLS}}

    def world(self, countries):
        eng = _WorldEngine(countries)
        eng.call("te_demog_sk_world")
        return eng, eng.fixtures["global_var:te_dg_wref"]

    def value(self, eng, country, name):
        return eng.value_in(country, name)

    def test_as_many_refugees_arrive_as_left(self):
        cs = [self.country(-400_000, ref_out=0.5), self.country(-600_000), self.country(700_000, intake=-0.4),
              self.country(300_000, intake=0.9)]
        eng, share = self.world(cs)
        want = M.world_refugee_share([(-4e5, 0.5, 0), (-6e5, 0, 0), (7e5, 0, 0.6), (3e5, 0, 1.9)])
        self.assertAlmostEqual(share, want, places=4)
        arrived = sum(c["te_dg_net_migration"] * share * self.value(eng, c, "te_demog_refugee_intake") for c in cs[2:])
        self.assertAlmostEqual(arrived / 200_000, 1.0, places=2)

    def test_nobody_takes_them(self):
        self.assertEqual(self.world([self.country(-4e5, ref_out=0.5), self.country(4e5, intake=-1.5)])[1], 0.0)

    def test_the_skill_lines_leave_refugees_out_and_the_pool_is_conserved(self):
        cs = [self.country(-500_000, ref_out=0.4, skill=0.6), self.country(300_000, draw=0.5), self.country(200_000)]
        for c, share in zip(cs[1:], (0.2, 0.7)):
            c["te_dg_ref_fgn"] = share
        eng, _ = self.world(cs)
        self.assertAlmostEqual(self.value(eng, cs[1], "te_demog_sk_arrival_draw"), 1.4, places=5)
        self.assertAlmostEqual(self.value(eng, cs[2], "te_demog_sk_arrival_draw"), 1.0, places=5)
        self.assertAlmostEqual(self.value(eng, cs[0], "te_demog_sk_leaver_extra"), 0.2 * 0.6, places=5)
        head = eng.fixtures["global_var:te_dg_wsk_science"]
        brought = sum(c["te_dg_net_migration"] * head * self.value(eng, c, "te_demog_sk_arrival_draw") for c in cs[1:])
        self.assertAlmostEqual(brought / 5e5, 0.6 * 1.12, places=3)


class TestIntakeCarriers(unittest.TestCase):
    def test_the_proposed_figures(self):
        want = {("laws", "law_guest_workers"): -0.4, ("laws", "law_selective_immigration"): -0.4,
                ("laws", "law_border_inspection"): -0.1, ("laws", "law_migration_controls"): -0.3,
                ("laws", "law_national_quotas"): -0.6,
                ("institutions", "institution_ministry_of_refugee_affairs"): 0.1,
                ("static_modifiers", "un_refugee_program_modifier"): 0.25,
                ("static_modifiers", "un_refugee_closed_modifier"): -0.25,
                ("static_modifiers", "climate_refugee_welcome_modifier"): 0.25,
                ("static_modifiers", "climate_refugee_rejection_modifier"): -0.25}
        got = {}
        for folder in ("laws", "institutions", "static_modifiers"):
            for path in sorted((ROOT / "common" / folder).glob("*.txt")):
                name = None
                for line in path.read_text(encoding="utf-8-sig").splitlines():
                    top = re.match(r"(?:\w+:)?(\w+) = \{", line)
                    name = top.group(1) if top else name
                    m = re.match(r"\s+country_refugee_intake_mult = (\S+)", line)
                    if m:
                        got[(folder, name)] = float(m.group(1))
        self.assertEqual(got, want)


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
