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

    def test_flights_abroad_count_in_the_shares_the_skills_read(self):
        """10,000 left by the engine's migration (8,000 fled) and 30,000 fled abroad; next door 20,000 came to a country
        that gained 30,000 in all, a fifth of the other 10,000 refugees."""
        base = dict(R.TestCountry._three[0])
        for net, rf, want_out, want_fgn, want_net in (
                (-40000.0, {"te_dg_rf_out": 30000.0, "te_dg_rs_net": -30000.0, "te_dg_ref_share": 0.8}, 0.95, 0.2, -1e4),
                (30000.0, {"te_dg_rf_in": 20000.0, "te_dg_rs_net": 20000.0}, 0.0, 22 / 30, 1e4)):
            s = {**base, "te_dg_net_migration": net, **rf}
            if "te_dg_ref_share" not in rf:
                s.pop("te_dg_ref_share", None)
            eng = R._CountryEngine(states=[s], fixtures={"year": 1900.0, "te_demog_refugee_intake": 1.0,
                                                         "global_var:te_dg_wref": 0.2},
                                   triggers={"is_ai": False, "te_demog_cohorts_run": True})
            eng.vars["te_dg_rf_took"] = 5.0
            eng.call("te_demog_country_census")
            self.assertAlmostEqual(eng.vars["te_dg_ref_out"], want_out, places=4)
            self.assertAlmostEqual(eng.vars["te_dg_ref_fgn"], want_fgn, places=4)
            self.assertAlmostEqual(eng.vars["te_dg_ref_net"], want_net, places=1)
            self.assertNotIn("te_dg_rf_took", eng.vars, "a new year's room")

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
                "te_dg_ref_net": float(net), "te_dg_ref_oute": ref_out,
                "modifier:country_refugee_intake_mult": intake, "modifier:country_migrant_skill_mult": draw,
                "modifier:country_emigrant_skill_mult": leaver, **{f"te_dg_sk_{a}": skill for a in SKILLS}}

    def world(self, countries):
        eng = _WorldEngine(countries)
        eng.fixtures["global_var:te_dg_sk_unit"] = 1.0     # the skills already on their one scale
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

    def test_known_refugees_have_a_place_already(self):
        """200,000 of the 400,000 who left fled by te_demog_rf_flight and are in the hosts' figures: the pool's share is
        the other 200,000's, a quarter of whom fled."""
        cs = [self.country(-400_000, ref_out=0.625), self.country(300_000), self.country(100_000)]
        for c, net, oute in zip(cs, (-200_000, 100_000, 100_000), (0.25, 0.0, 0.0)):
            c.update(te_dg_ref_net=float(net), te_dg_ref_oute=oute)
        self.assertAlmostEqual(self.world(cs)[1], 0.25, places=4)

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
                ("static_modifiers", "climate_refugee_nansen_modifier"): 0.4,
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


class _Place:
    """A country or a state of _FlightEngine: its variables, its people (culture -> [(pop type, size)]) and its reads."""

    def __init__(self, owner=None, pops=None, near=(), wars=(), closed=False, bar=40, ministry=0, intake=0.0, pull=10.0,
                 trouble=0.0, acceptance=50, primary=(), people=0.0, quota=0.0):
        self.vars, self.owner, self.pops = {}, owner, pops or {}
        self.near, self.wars, self.closed, self.bar, self.ministry = near, wars, closed, bar, ministry
        self.intake, self.pull, self.trouble, self.acceptance, self.primary = intake, pull, trouble, acceptance, primary
        self.people, self.quota = people, quota
        self.states = []
        self.took = 0.0
        if owner:
            owner.states.append(self)


class _FlightEngine(R._Engine):
    """te_demog_rf_flight over a small world: scope changes, the iterators it uses and move_partial_pop. `at` is the
    current scope, a _Place, or a pop as (culture, index)."""

    def __init__(self, origin, countries):
        super().__init__(fixtures={}, triggers={"te_demog_effects_run": True, "te_demog_has_census": True,
                                                "te_demog_cohorts_run": True}, effects=R._raw_blocks([R.REFUGE_EFFECTS]))
        self.values.update(R._raw_blocks([SKILL_VALUES]))
        self.origin, self.countries = origin, countries
        self.saved, self.at, self.vars, self.moves = {}, origin, origin.vars, []

    def inside(self, place, do):
        saved = self.at, self.vars
        self.at, self.vars = place, place.vars if isinstance(place, _Place) else {}
        try:
            return do()
        finally:
            self.at, self.vars = saved

    def number(self, tok):
        at = self.at
        if tok.startswith("owner."):
            return self.inside(at.owner, lambda: self.number(tok[6:]))
        if tok.startswith("capital."):
            return self.inside(at.states[0], lambda: self.number(tok[8:]))
        reads = {"te_demog_crisis": lambda: at.trouble, "te_demog_total_population": lambda: at.people,
                 "migration_pull": lambda: at.pull, "modifier:state_migration_quota_mult": lambda: at.quota,
                 "modifier:country_refugee_intake_mult": lambda: at.intake,
                 "modifier:country_migration_restrictiveness_add": lambda: at.bar,
                 "te_budget_level_institution_ministry_of_refugee_affairs": lambda: at.ministry,
                 "state_population": lambda: sum(n for pops in at.pops.values() for _, n in pops) or at.people,
                 "total_size": lambda: self.origin.pops[at[0]][at[1]][1]}
        return float(reads[tok]()) if tok in reads else super().number(tok)

    def _test(self, key, op, arg):
        at = self.at
        if key == "NOT":
            return not self.holds(arg)
        if key == "this":
            return at is self.saved[arg[6:]]
        if key == "exists":
            return True
        if key == "owner":
            return self.inside(at.owner, lambda: self.holds(arg))
        if key == "has_law":
            return at.closed
        if key == "is_country_type":
            return False
        if key in ("has_war_with", "is_adjacent_to_country"):
            return self.saved[arg[6:]] in (at.wars if key == "has_war_with" else at.near)
        if key == "any_scope_state":
            return any(self.inside(s, lambda: self.holds(arg)) for s in at.states)
        if key == "country_has_primary_culture":
            return self.saved[arg[6:]] in at.primary
        if key == "state_cultural_acceptance":
            (_, op, want), = [i for i in arg if i[0] == "value"]
            return at.acceptance > self.value(want) if op == ">" else at.acceptance < self.value(want)
        if key == "culture":
            return at[0] == self.saved[arg[6:]]
        if key == "is_pop_type":
            return self.origin.pops[at[0]][at[1]][0] == arg
        return super()._test(key, op, arg)

    def run(self, items):
        for i, item in enumerate(items):
            key, _, arg = item
            if key == "save_temporary_scope_as":
                self.saved[arg] = self.at
            elif key == "owner" or key.startswith("scope:"):
                self.inside(self.at.owner if key == "owner" else self.saved[key[6:]], lambda: self.run(arg))
            elif key == "every_scope_culture":
                for culture in list(self.at.pops):
                    self.inside(culture, lambda: self.run(arg))
            elif key == "every_scope_pop":
                self.walk([(c, j) for c, pops in self.at.pops.items() for j in range(len(pops))], arg)
            elif key in ("ordered_country", "ordered_scope_state"):
                self.walk(self.countries if key == "ordered_country" else self.at.states, arg,
                          R._find(arg, "order_by"), int(R._find(arg, "max")))
            elif key == "move_partial_pop":
                n = self.value(R._find(arg, "population"))
                culture, j = self.at
                kind, size = self.origin.pops[culture][j]
                assert 0 < n <= size and kind != "slaves"
                self.origin.pops[culture][j] = (kind, size - n)
                self.moves.append((culture, self.saved[R._find(arg, "state")[6:]], n))
            elif key in ("set_global_variable", "change_global_variable"):
                name = f"global_var:{R._find(arg, 'name')}"
                ops = [x for x in arg if x[0] != "name"]
                self.fixtures[name] = self._ops(ops, self.fixtures.get(name, 0.0))
            elif key in ("else_if", "else"):
                continue
            elif key == "if":
                chain = [item]
                for later in items[i + 1:]:
                    if later[0] not in ("else_if", "else"):
                        break
                    chain.append(later)
                for k, _, body in chain:
                    if k == "else" or self.holds(R._find(body, "limit")):
                        self.run([x for x in body if x[0] != "limit"])
                        break
            else:
                super().run([item])

    def walk(self, places, arg, order=None, most=None):
        limit = R._find(arg, "limit")
        body = [x for x in arg if x[0] not in ("limit", "order_by", "max", "check_range_bounds")]
        chosen = [p for p in places if self.inside(p, lambda: self.holds(limit))]
        if order:
            chosen = sorted(chosen, key=lambda p: self.inside(p, lambda: self.value(order)), reverse=True)[:most]
        for p in chosen:
            self.inside(p, lambda: self.run(body))


class TestFlight(unittest.TestCase):
    """te_demog_rf_flight: who leaves, and where they go."""

    def setUp(self):
        self.home = _Place()
        self.countries = [self.home]

    def host(self, near=True, people=50e6, pull=10.0, **state):
        c = _Place(near=(self.home,) if near else (), people=people,
                   **{k: state.pop(k) for k in ("wars", "closed", "bar", "ministry", "intake") if k in state})
        s = _Place(owner=c, people=people, pull=pull, **state)
        c.vars.update(te_dg_rf_pull=pull, te_dg_rf_trouble=s.trouble)
        s.vars["te_dg_people"] = people
        self.countries.append(c)
        return c

    def flee(self, trouble=1.0, pops=None):
        state = _Place(owner=self.home, trouble=trouble,
                       pops=pops or {"polish": [("farmers", 600_000.0), ("laborers", 390_000.0), ("clerks", 10_000.0)]})
        state.vars["te_dg_people"] = 1e6
        eng = _FlightEngine(state, self.countries)
        eng.call("te_demog_rf_flight")
        got = {}
        for _, to, n in eng.moves:
            got[to.owner] = got.get(to.owner, 0.0) + n
        return eng, state, got

    def test_two_percent_at_the_worst_and_two_thirds_next_door(self):
        self.assertEqual(P.FLIGHT_RATE, 0.02, "the owner's ruling, 2026-12-22")
        near, far = [self.host(pull=p) for p in (9, 8, 7, 6)], [self.host(near=False, pull=p) for p in (9, 8, 7, 6)]
        eng, state, got = self.flee()
        people = M.flight_share(1.0) * 1e6
        self.assertAlmostEqual(sum(got.values()), people, delta=people * 0.06)
        for hosts, part in ((near, P.FLIGHT_NEAR_SHARE), (far, 1 - P.FLIGHT_NEAR_SHARE)):
            want = M.flight_groups(people * part, [1e6] * 3)
            for c, n in zip(hosts, want):
                self.assertAlmostEqual(got[c], n, delta=people * 0.06)
            self.assertNotIn(hosts[3], got, "three hosts at most")
        # both ends booked: what left is what arrived
        left = state.vars["te_dg_rs_out"]
        self.assertAlmostEqual(left, sum(got.values()), places=2)
        self.assertAlmostEqual(state.vars["te_dg_rf_o"], left, places=2)
        self.assertAlmostEqual(sum(c.states[0].vars.get("te_dg_rf_i", 0.0) for c in self.countries[1:]), left, places=2)
        self.assertAlmostEqual(sum(c.vars.get("te_dg_rf_took", 0.0) for c in self.countries[1:]), left, places=2)
        self.assertAlmostEqual(eng.fixtures["global_var:te_dg_rf_w_out"] * 1000, left, places=1)

    def test_trouble_sets_the_number(self):
        self.host()
        for trouble in (0.24, 0.25, 0.5):
            with self.subTest(trouble=trouble):
                got = sum(self.flee(trouble)[2].values())
                self.assertAlmostEqual(got, M.flight_share(trouble) * 1e6, delta=600)
        self.assertEqual(M.flight_share(0.24), 0.0)

    def test_those_who_left_by_themselves_count(self):
        eng, state, _ = self.flee(0.5)
        self.home.vars["te_dg_sk_fgn"] = -0.5
        state.vars.update(te_dg_ref_share=0.5, te_dg_net_migration=-20_000.0, te_dg_rs_net=-8_000.0)
        self.assertAlmostEqual(eng.value("te_demog_rf_share"), M.flight_share(0.5, 12_000 * 0.5 * 0.5 / 1e6), places=5)

    def test_who_takes_nobody(self):
        for why in (dict(closed=True), dict(wars=(self.home,)), dict(trouble=0.3), dict(acceptance=15), dict(intake=-1.0)):
            with self.subTest(why=why):
                self.countries = [self.home]
                self.host(**why)
                eng, state, got = self.flee()
                self.assertEqual(got, {})
                self.assertNotIn("te_dg_rs_out", state.vars, "whoever nobody takes stays")
                self.assertGreater(eng.fixtures["global_var:te_dg_rf_w_need"], 19.0)

    def test_refugees_need_less_acceptance_than_migrants(self):
        self.host(acceptance=40, bar=60)
        self.assertEqual(self.flee()[2], {}, "40 isn't above 60 - 20")
        self.countries[1].states[0].acceptance = 41
        self.assertTrue(self.flee()[2])

    def test_a_ministry_level_lowers_the_bar(self):
        self.host(acceptance=15, ministry=1)
        self.assertEqual(self.flee()[2], {}, "15 isn't above 40 - 20 - 5")
        self.countries[1].ministry = 2
        self.assertTrue(self.flee()[2])

    def test_no_neighbor_open_sends_them_farther(self):
        self.host(closed=True)
        far = self.host(near=False)
        self.assertAlmostEqual(self.flee()[2][far], 20_000, delta=1200)

    def test_a_small_country_takes_what_it_has_room_for(self):
        small, big = self.host(people=100_000, pull=50.0), self.host(pull=5.0)
        got = self.flee()[2]
        self.assertAlmostEqual(got[small], M.host_room(100_000), delta=120)
        self.assertLessEqual(got[small], M.host_room(100_000))
        self.assertGreater(got[big], 12_000)
        self.assertEqual(M.host_room(100_000, 1.5, 1000.0), 2000.0)

    def test_a_group_goes_where_there_is_room_for_it(self):
        """The long 1946 game M: Gibraltar's 58,000 people were sent 4,097 in a year, for only the refugees a state already
        had counted against its pull, and the first group of a year met none."""
        c = self.host(people=50e6, pull=10.0)
        rock = _Place(owner=c, people=20_000, pull=20.0)
        self.assertGreater(sum(self.flee()[2].values()), 18_000)
        self.assertNotIn("te_dg_rf_i", rock.vars)
        self.assertGreater(c.states[0].vars["te_dg_rf_i"], 18_000)

    def test_a_state_closed_to_migration_comes_last(self):
        c = self.host(people=50e6, pull=1.0)
        shut = _Place(owner=c, people=50e6, pull=100.0, quota=-1.5)
        self.flee()
        self.assertNotIn("te_dg_rf_i", shut.vars)
        self.assertGreater(c.states[0].vars["te_dg_rf_i"], 18_000)
        for quota, want in ((-1.5, 0.0), (-1.0, 0.0), (-0.25, 0.75), (0.0, 1.0), (0.5, 1.0)):
            shut.quota = quota
            eng = _FlightEngine(shut, [])
            self.assertAlmostEqual(eng.value("te_demog_rf_quota"), want)
        # nor does it lend its country a pull it can't use
        self.assertIn("name = te_dg_c_s_pull value = { value = migration_pull multiply = te_demog_rf_quota }",
                      _text("common/scripted_effects/te_demog_refuge_effects.txt"))

    def test_slaves_stay_and_small_groups_too(self):
        self.host()
        eng, state, _ = self.flee(pops={"yoruba": [("slaves", 900_000.0), ("farmers", 80_000.0)],
                                        "french": [("clerks", 20_000.0)]})
        self.assertEqual({c for c, _, _ in eng.moves}, {"yoruba"})
        self.assertEqual(state.pops["yoruba"][0], ("slaves", 900_000.0))
        self.assertLessEqual(sum(n for *_, n in eng.moves), 1600.0)

    def test_small_pops_pool_their_parts(self):
        self.host()
        eng, *_ = self.flee(pops={"polish": [("farmers", 2_000.0)] * 500})
        self.assertAlmostEqual(sum(n for *_, n in eng.moves), 20_000, delta=1200)
        self.assertLessEqual(len(eng.moves), 80, "about twenty a send, and one host alone gets four")

    def test_its_place_in_the_pulse_and_the_step(self):
        pulse = (ROOT / "common" / "on_actions" / "te_demog_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertLess(pulse.index("te_demog_state_census = yes"), pulse.index("te_demog_rf_flight = yes"))
        eng = R._CountryEngine(fixtures={})
        eng.vars.update(te_dg_rf_o=700.0, te_dg_rf_in=5.0)
        eng.call("te_demog_rf_take")
        self.assertEqual(eng.vars, {"te_dg_rf_out": 700.0}, "the step's own, last year's gone")
        eng.call("te_demog_rf_take")
        self.assertEqual(eng.vars, {}, "a seed takes twice")

    def test_expulsions_come_after_the_census(self):
        """state_population is a tick behind a move, so a census after the expulsions would count the expelled twice."""
        hooked = []
        for path in sorted((ROOT / "common" / "on_actions").glob("*.txt")):
            text = _text(path)
            for m in re.finditer(r"(?m)^on_yearly_pulse_state = \{\s*on_actions = \{([^}]*)\}", text):
                hooked += re.sub(r"#[^\n]*", "", m.group(1)).split()
        self.assertEqual(hooked.count("violent_hostility_on_action"), 1)
        self.assertLess(hooked.index("te_demog_state_yearly_on_action"), hooked.index("violent_hostility_on_action"))

    def test_a_population_transfer_is_a_known_move_at_both_ends(self):
        """3.6 million people of one treaty read as unexplained migrants (Arabistan, 1880, in an AI run)."""
        body = _block(_text(EXTRA_EFFECTS), "population_transfer_effect")
        move = body.index("move_pop = scope:destination_state")
        for need in ("name = te_dg_expelled value = { value = total_size", "SIDE = o NAME = te_dg_rs_out", "SIDE = i NAME = te_dg_rs_in"):
            self.assertEqual(body.count(need), 1, need)
            self.assertLess(body.index(need), move, "the pop is still in the state it leaves")

    def test_a_population_transfer_takes_no_more_than_live_there(self):
        """The owner's ruling, 2026-12-23. A partial move would free slaves, so they go only when everyone does."""
        values = _text(ROOT / "common" / "script_values" / "extra_script_values.txt")
        self.assertIn("max = scope:target_country.te_demog_total_population", _block(values, "population_transfer_number"))
        body = _block(_text(EXTRA_EFFECTS), "population_transfer_effect")
        self.assertLess(body.index("name = te_pt_share value = population_transfer_share"), body.index("every_scope_pop"),
                        "the share is fixed before anyone moves")
        self.assertRegex(body, r"local_var:te_pt_share >= 1\s*NOT = \{ is_pop_type = slaves \}")
        self.assertRegex(body, r"population = \{ value = local_var:te_dg_expelled \}")

    def test_the_flight_check_needs_three_misses(self):
        """The engine's own immigrants fill the rest too (Warmia, 1948), so one state is no verdict."""
        body = " ".join(_block(_text(ROOT / "common/scripted_effects/te_demog_refuge_effects.txt"),
                               "te_demog_rf_selfcheck").split())
        self.assertIn("if = { limit = { global_var:te_demog_rf_selfcheck_misses >= 3 } "
                      "set_global_variable = te_demog_rf_selfcheck_done debug_log = \"TE_SELF_CHECK BROKEN", body)
        self.assertIn("else = { debug_log = \"TE_SELF_CHECK NO_VERDICT refugee_flight_left", body)

    def test_expulsions_choose_by_the_same_rule(self):
        body = _block(_text(EXTRA_EFFECTS), "trigger_mass_migration")
        self.assertEqual(body.count("te_demog_rf_state_open = yes"), 2)
        self.assertLess(body.index("save_temporary_scope_as = te_rf_owner"), body.index("te_demog_rf_state_open"))
        self.assertIn("order_by = te_demog_rf_expulsion_pull", body)

    def test_the_expelled_are_weighed_against_the_states_room(self):
        """Luxembourg (330,000 people) was sent 587,000 Germans at once (2026-12-27): the group is counted before the
        state is chosen, and the pull falls with it as te_demog_rf_state_score's does."""
        body = _block(_text(EXTRA_EFFECTS), "trigger_mass_migration")
        choice = body.index("ordered_state = {")
        for part in ("add = total_size", "name = te_dg_expelled multiply = $POP_RATIO$"):
            self.assertEqual(body.count(part), 1)
            self.assertLess(body.index(part), choice)
        values = _text("common/script_values/te_demog_refuge_values.txt")
        pull, score = (" ".join(_block(values, name).split()) for name in
                       ("te_demog_rf_expulsion_pull", "te_demog_rf_state_score"))
        self.assertIn("value = local_var:te_dg_expelled min = 0 if = { limit = { has_variable = te_dg_rf_i } "
                      "add = var:te_dg_rf_i }", pull)
        room = "multiply = 20 divide = { value = state_population min = 1 } add = 1"
        self.assertIn("value = local_var:te_rf_take min = 0 if = { limit = { has_variable = te_dg_rf_i } "
                      "add = var:te_dg_rf_i }", score)
        for value in (pull, score):
            self.assertIn(room, value)
            self.assertIn("multiply = te_demog_rf_quota", value)

    def test_the_expelled_go_to_their_own_nation_first(self):
        pull = _block(_text("common/script_values/te_demog_refuge_values.txt"), "te_demog_rf_expulsion_pull")
        self.assertLess(pull.index("multiply = 20"), pull.index("add = 100000"), "room doesn't weigh against home")
        self.assertLess(pull.index("te_demog_rf_quota"), pull.index("add = 100000"), "nor does the quota")
        self.assertRegex(pull, r"country_has_primary_culture = scope:curr_culture \}\s*"
                               r"state_region = \{ is_homeland = scope:curr_culture \}\s*\}\s*add = 100000")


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
