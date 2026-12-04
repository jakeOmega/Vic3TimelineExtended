"""Colony ships: colony fleets as real fleets under Full Colonies
(docs/superpowers/specs/2026-12-04-colony-ships-design.md, PR 1: the fleet
record and Automatic dispatch). The rules as written in script: a launch under
Full fills a fleet slot, never an abstract one, at today's price and landing
month; Simple Colonies keeps the abstract path; the delta-v condition (the
owner's C-7); landing founds; the AI's orders for a colony fleet with nothing
to found (C-9); the legacy slots still land under Full."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_launch_windows as glw  # noqa: E402
import gen_solar_sites as gss  # noqa: E402
import gen_space_fleets as gsf  # noqa: E402

SHIP_EFFECTS = ROOT / "common/scripted_effects/sr_colony_ship_effects.txt"
CF_EFFECTS = ROOT / "common/scripted_effects/sr_colony_fleet_effects.txt"
FLEET_EFFECTS = ROOT / "common/scripted_effects/sr_fleet_effects.txt"
SITE_TRIGGERS = ROOT / "common/scripted_triggers/sr_site_triggers.txt"
FLEET_VALUES = ROOT / "common/script_values/sr_fleet_values.txt"
LEGS = ROOT / "common/script_values/sr_fleet_legs_generated.txt"


def _raw(path):
    return Path(path).read_text(encoding="utf-8-sig")


def _strip(text):
    return re.sub(r"#[^\n]*", "", text)


def _block(text, name):
    m = re.search(rf"(?m)^{re.escape(name)}\s*=\s*\{{", text)
    assert m, f"no block {name}"
    depth = 0
    for i in range(m.end() - 1, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[m.end():i]
    raise AssertionError(f"unbalanced {name}")


def _flat(text):
    return " ".join(text.split())


class Texts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ship = _strip(_raw(SHIP_EFFECTS))
        cls.cf = _strip(_raw(CF_EFFECTS))
        cls.fleet = _strip(_raw(FLEET_EFFECTS))
        cls.site_triggers = _strip(_raw(SITE_TRIGGERS))
        cls.gen_effects = _strip(_raw(ROOT / gss.EFFECTS_OUT))
        cls.gen_triggers = _strip(_raw(ROOT / gss.TRIGGERS_OUT))
        cls.fl_effects = _strip(_raw(ROOT / gsf.EFFECTS_OUT))
        cls.fl_triggers = _strip(_raw(ROOT / gsf.TRIGGERS_OUT))
        cls.legs = _strip(_raw(LEGS))


class LaunchTest(Texts):
    def test_full_fills_a_fleet_slot_and_simple_the_abstract_ones(self):
        store = _flat(_block(self.cf, "sr_cf_store_new"))
        self.assertTrue(store.startswith("if = { limit = { sr_colonies_full_enabled = yes } "
                                         "sr_cf_store_fleet = { LOC = $LOC$ CODE = $CODE$ } }"))
        # under Simple the six abstract slots, first free first, as before (§ 4)
        self.assertEqual(re.findall(r"sr_cf_fill_slot = \{ N = (\d) \}", store), [str(n) for n in range(1, 7)])
        fleet = _flat(_block(self.ship, "sr_cf_store_fleet"))
        # only the AI reuses a colony fleet waiting at Earth (who decides)
        self.assertIn("if = { limit = { is_ai = yes } sr_fl_cf_find_reuse = { LOC = $LOC$ } }", fleet)
        self.assertLess(fleet.index("sr_fl_cf_find_reuse"), fleet.index("sr_fl_find_empty = yes"))
        self.assertIn("sr_fl_cf_launch_by_local = { LOC = $LOC$ CODE = $CODE$ }", fleet)

    def test_a_colony_ship_lands_the_month_today_s_fleet_would(self):
        launch = _flat(_block(self.ship, "sr_fl_cf_launch"))
        self.assertIn("sr_fl_create = { N = $N$ CODE = 1 }", launch)
        self.assertIn("set_variable = { name = sr_fl_$N$_colony value = 1 }", launch)
        self.assertIn("set_variable = { name = sr_fl_$N$_colony_stage value = local_var:sr_cf_new_stage }", launch)
        self.assertIn("set_variable = { name = sr_fl_$N$_dv value = sr_fl_$N$_dv_capacity }", launch)
        # the landing tick: tick 0 of the month the abstract fleet would land
        self.assertIn("name = sr_fl_$N$_arrive value = { value = local_var:sr_cf_new_arrive multiply = 4 }", launch)
        self.assertLess(launch.index("sr_fl_cf_send"), launch.index("name = sr_fl_$N$_arrive"))
        send = _flat(_block(self.ship, "sr_fl_cf_send"))
        self.assertIn("set_variable = { name = sr_fl_$N$_colony_site value = local_var:sr_cf_new_site }", send)
        self.assertIn("sr_fl_dispatch = { N = $N$ LOC = $LOC$ CODE = $CODE$ }", send)

    def test_the_price_is_today_s_and_the_dispatch_passes_where(self):
        for site in gss.SITES:
            if site in gss.LUNAR:
                continue
            body = _flat(gss.effect_body(self.gen_effects, gss.cf_dispatch_call(site)))
            with self.subTest(site=site.key):
                self.assertIn(f"value = sr_cf_cost_{site.key}", body)
                self.assertIn(f"set_local_variable = {{ name = sr_cf_new_goal value = sr_cf_goal_{site.key} }}", body)
                self.assertIn(f"set_local_variable = {{ name = sr_cf_new_stage value = {site.stage} }}", body)
                self.assertIn(f"sr_cf_store_new = {{ LOC = {site.location} "
                              f"CODE = {gsf.LOCATIONS[[lc.key for lc in gsf.LOCATIONS].index(site.location)].code} }}",
                              body)

    def test_a_slot_is_free_among_the_nine_under_full(self):
        free = _flat(_block(self.site_triggers, "sr_cf_has_free_slot"))
        self.assertIn("AND = { sr_colonies_full_enabled = yes sr_fl_has_free_slot = yes }", free)
        self.assertIn("AND = { NOT = { sr_colonies_full_enabled = yes }", free)

    def test_no_colony_ship_goes_up_with_an_enemy_fleet_at_earth(self):
        month = _flat(_block(self.cf, "sr_cf_launch_month"))
        self.assertIn("else_if = { limit = { sr_colonies_full_enabled = yes sr_earth_hostile_present = yes } "
                      "sr_launch_note_held = yes }", month)

    def test_the_ai_s_reuse_refunds_the_goal(self):
        reuse = _flat(_block(self.ship, "sr_fl_cf_reuse"))
        self.assertIn("change_variable = { name = sr_progress_solar_colonization add = local_var:sr_cf_new_goal }", reuse)
        find = _flat(_block(self.fl_effects, "sr_fl_cf_find_reuse"))
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertIn(f"sr_fl_{n}_colony_alone = yes", find)
                self.assertIn(f"sr_fl_{n}_colony_stage_value >= local_var:sr_cf_new_stage", find)


class ReachTest(Texts):
    """The owner's C-7: "today's rule, as long as the trip is possible with the
    fleets' delta-v". A world beyond the Moon is eligible under Full only while
    a lone colony ship's propellant covers this month's leg from Earth."""

    DRIVES = ("chemical", "fusion", "torch", "antimatter")

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        values = _raw(FLEET_VALUES)
        cls.capacity = {d: float(re.search(rf"sr_fl_capacity_{d} = \{{ value = ([\d.]+) \}}", values).group(1))
                        for d in cls.DRIVES}
        drives = {d.key: d for d in glw.DRIVES}
        cls.dv = {}  # (drive, a, b) -> every month's figure
        for p in glw.plan_legs():
            for d in cls.DRIVES:
                cls.dv[(d, p.a, p.b)] = [float(glw._dv_text(drives[d], v)) for v in p.dv[d].values()]

    def test_the_drives_are_the_levels(self):
        self.assertEqual(gss.REACH_DRIVES, self.DRIVES)
        self.assertEqual([d.key for d in glw.DRIVES][:4], list(self.DRIVES))

    def test_every_world_beyond_the_moon_needs_the_reach_under_full(self):
        for site in gss.SITES:
            eligible = _flat(_block(self.gen_triggers, f"sr_cf_eligible_{site.key}"))
            want = f"OR = {{ NOT = {{ sr_colonies_full_enabled = yes }} sr_cf_reach_{site.location} = yes }}"
            with self.subTest(site=site.key):
                self.assertEqual(want in eligible, site not in gss.LUNAR)
        ready = _flat(_block(self.gen_triggers, "sr_cf_target_ready"))
        for site in gss.SITES:
            if site not in gss.LUNAR:
                self.assertIn(f"var:sr_cf_target = {site.index} sr_cf_targetable_{site.key} = yes "
                              f"sr_cf_has_free_slot = yes OR = {{ NOT = {{ sr_colonies_full_enabled = yes }} "
                              f"sr_cf_reach_{site.location} = yes }}", ready)

    def test_the_reach_compares_this_month_s_leg_with_the_drive_s_propellant(self):
        for loc in gss.LOCATIONS[1:]:
            reach = _flat(_block(self.gen_triggers, f"sr_cf_reach_{loc}"))
            with self.subTest(loc=loc):
                for level, d in enumerate(self.DRIVES):
                    test = f"sr_drive_level >= {level}" if level == 3 else f"sr_drive_level = {level}"
                    self.assertIn(f"AND = {{ {test} sr_leg_dv_{d}_earth_{loc} <= sr_fl_capacity_{d} }}", reach)

    def test_what_chemical_rockets_reach(self):
        """At 13 km/s (the space-rules track, #2355) chemical rockets never reach
        the Kuiper Belt, and reach the Asteroid Belt only in some months: the
        spec's "no Belt world on chemical" predates that track."""
        cap = self.capacity["chemical"]
        self.assertEqual(cap, 13)
        self.assertGreater(min(self.dv[("chemical", "earth", "kuiper")]), cap)
        belt = self.dv[("chemical", "earth", "asteroids")]
        self.assertLessEqual(min(belt), cap)
        self.assertGreater(max(belt), cap)
        for loc in ("inner", "mars", "jupiter", "saturn", "uranus", "neptune"):
            with self.subTest(loc=loc):
                self.assertLessEqual(min(self.dv[("chemical", "earth", loc)]), cap)

    def test_every_fusion_leg_is_within_reach(self):
        for loc in gss.LOCATIONS[1:]:
            with self.subTest(loc=loc):
                self.assertLessEqual(max(self.dv[("fusion", "earth", loc)]), self.capacity["fusion"])

    def test_the_best_leg_home_is_the_month_s_minimum(self):
        for loc in gss.LOCATIONS[1:]:
            for d in self.DRIVES:
                with self.subTest(loc=loc, drive=d):
                    m = re.search(rf"(?m)^sr_leg_dv_best_{d}_{loc}_earth = \{{ value = ([\d.]+) \}}", self.legs)
                    self.assertIsNotNone(m)
                    self.assertAlmostEqual(float(m.group(1)), min(self.dv[(d, loc, "earth")]), places=6)


class LandingTest(Texts):
    def test_the_landing_pass_runs_each_tick_after_the_records_and_before_battles(self):
        for name in ("sr_fl_global_month", "sr_fl_tick_step"):
            body = _block(self.fleet, name)
            with self.subTest(effect=name):
                self.assertLess(body.index("sr_loc_rebuild = yes"), body.index("sr_fl_cf_land_all = yes"))
                self.assertLess(body.index("sr_fl_cf_land_all = yes"), body.index("sr_battle_global_tick = yes"))

    def test_a_programme_fleet_founds_waits_for_an_enemy_or_waits_for_orders(self):
        land = _flat(_block(self.ship, "sr_fl_cf_land_at"))
        self.assertIn("while = { limit = { sr_fl_$N$_cf_programme = yes sr_fl_$N$_can_found = yes } "
                      "sr_fl_cf_found_here_at = { N = $N$ } }", land)
        self.assertIn("limit = { sr_fl_$N$_cf_programme = yes NOT = { sr_fl_$N$_enemy_here = yes } } "
                      "sr_fl_cf_note_waiting = { N = $N$ } remove_variable = sr_fl_$N$_colony_site", land)
        for n in range(1, gsf.SLOTS + 1):
            can = _flat(_block(self.fl_triggers, f"sr_fl_{n}_can_found"))
            with self.subTest(slot=n):
                self.assertIn(f"sr_fl_{n}_has_site_here = yes", can)
                self.assertIn(f"NOT = {{ sr_fl_{n}_enemy_here = yes }}", can)

    def test_found_tries_its_own_world_first_then_the_location_s_in_order(self):
        # every location with worlds, Earth (the Moon's) included
        self.assertEqual({lc.key for lc in gsf.CLOSE_IN_LOCATIONS}, {s.location for s in gss.SITES})
        for lc in gsf.CLOSE_IN_LOCATIONS:
            loc = lc.key
            sites = [s for s in gss.SITES if s.location == loc]
            self.assertTrue(sites)
            body = _flat(_block(self.fl_effects, f"sr_cf_found_any_{loc}"))
            calls = re.findall(r"sr_fl_cf_found_site = \{ N = \$N\$ KEY = (\w+) INDEX = (\d+) \}", body)
            with self.subTest(loc=loc):
                keys = [k for k, _ in calls]
                self.assertEqual(keys, [s.key for s in sites] * 2)
                for s in sites:
                    self.assertIn(f"sr_cf_targetable_{s.key} = yes", body)
                    self.assertIn(f"sr_fl_$N$_colony_stage_value >= {s.stage}", body)

    def test_a_found_spends_a_ship_and_clears_an_empty_fleet(self):
        found = _flat(_block(self.ship, "sr_fl_cf_found_site"))
        self.assertLess(found.index("sr_site_found_$KEY$ = yes"), found.index("sr_cf_after_found = { INDEX = $INDEX$ }"))
        self.assertIn("change_variable = { name = sr_fl_$N$_colony subtract = 1 }", found)
        self.assertIn("limit = { sr_fl_$N$_strength < sr_fl_minimum_strength } sr_fl_clear_at = { N = $N$ }", found)

    def test_programme_fleets_count_in_the_inbound_record_in_months_rounded_up(self):
        rebuild = _flat(_block(self.cf, "sr_cf_rebuild_inbound"))
        self.assertIn("sr_fl_each_slot = { DO = cf_note }", rebuild)
        note = _flat(_block(self.ship, "sr_fl_cf_note_at"))
        self.assertIn("value = { value = var:sr_fl_$N$_arrive add = 3 divide = 4 floor = yes }", note)
        self.assertIn("sr_cf_note_inbound_by_index = yes", note)

    def test_the_legacy_slots_still_land_under_full(self):
        arrivals = _block(self.cf, "sr_cf_global_arrivals")
        self.assertNotIn("sr_colonies_full_enabled", arrivals)


class AloneTest(Texts):
    def test_a_fleet_of_colony_ships_alone_has_a_month_of_its_own(self):
        month = _flat(_block(self.fleet, "sr_fl_month_at"))
        self.assertTrue(month.startswith("if = { limit = { sr_fl_$N$_colony_alone = yes } "
                                         "sr_fl_cf_month_at = { N = $N$ } }"))
        own = _block(self.ship, "sr_fl_cf_month_at")
        for absent in ("sr_fl_supply_month_at", "refit_until", "_repair"):
            self.assertNotIn(absent, own)

    def test_it_needs_no_strength_or_space_command_to_leave(self):
        for n in range(1, gsf.SLOTS + 1):
            depart = _flat(_block(self.fl_triggers, f"sr_fl_{n}_may_depart_mars"))
            with self.subTest(slot=n):
                self.assertIn(f"OR = {{ sr_fl_{n}_strength >= sr_fl_minimum_strength sr_fl_{n}_colony_alone = yes }}",
                              depart)
                self.assertIn(f"OR = {{ sr_sc_operational = yes sr_fl_{n}_colony_alone = yes }}", depart)

    def test_it_is_in_no_location_record(self):
        note = _flat(_block(self.fl_effects, "sr_fl_note_at"))
        self.assertEqual(note.count("NOT = { sr_fl_$N$_colony_alone = yes }"), 2)


class AiTest(Texts):
    """The owner (C-9 for the AI): "I'd recommend they found if they can,
    return to earth if not. If neither is possible, just delete the fleet for
    AI", where "neither is possible" means never possible."""

    def test_found_else_home_else_delete_and_never_another_world(self):
        orders = _flat(_block(self.ship, "sr_fl_ai_cf_orders_at"))
        found = orders.index("limit = { sr_fl_$N$_can_found = yes }")
        home = orders.index("sr_fl_dispatch = { N = $N$ LOC = earth CODE = 1 }")
        delete = orders.index("sr_fl_clear_at = { N = $N$ }")
        self.assertLess(found, home)
        self.assertLess(home, delete)
        self.assertEqual(re.findall(r"sr_fl_dispatch = \{ N = \$N\$ LOC = (\w+)", orders), ["earth"])
        self.assertIn("sr_fl_$N$_cf_never_home = yes", orders)
        self.assertIn("NOT = { sr_fl_$N$_cf_any_site = yes }", orders)

    def test_never_home_reads_the_best_month_s_leg_by_drive(self):
        for n in range(1, gsf.SLOTS + 1):
            never = _flat(_block(self.fl_triggers, f"sr_fl_{n}_cf_never_home"))
            with self.subTest(slot=n):
                self.assertIn(f"NOT = {{ sr_fl_{n}_docked = yes }}", never)
                for loc in gss.LOCATIONS[1:]:
                    self.assertIn(f"sr_leg_dv_best_chemical_{loc}_earth", never)

    def test_every_ai_picker_skips_colony_fleets(self):
        for name in ("sr_fl_ai_send_garrisons", "sr_fl_ai_home_at"):
            with self.subTest(effect=name):
                self.assertIn("ai_military = yes", _block(self.fl_effects, name))
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertIn(f"sr_fl_{n}_ai_military = yes", _block(self.fl_triggers, f"sr_fl_{n}_ai_free"))
        self.assertIn("sr_fl_$N$_ai_military = yes",
                      _block(_strip(_raw(ROOT / "common/scripted_effects/sr_fleet_combat_effects.txt")),
                             "sr_fl_ai_recall_at"))

    def test_the_review_gives_the_orders_and_frees_a_slot(self):
        review = _block(self.fleet, "sr_fl_ai_review")
        self.assertIn("sr_fl_each_slot = { DO = ai_cf_orders }", review)
        self.assertIn("sr_fl_ai_free_slot = yes", review)


class SelfCheckTest(Texts):
    def test_both_lines(self):
        raw = _raw(SHIP_EFFECTS)
        self.assertIn("TE_SELF_CHECK OK colony_ship_found", raw)
        self.assertIn("TE_SELF_CHECK BROKEN colony_ship_found", raw)


if __name__ == "__main__":
    unittest.main()
