"""Steel mill production methods through the late eras (Workshop request, 2026-12-01).

A Workshop player found the steel mill's automation with nothing between vanilla's Rotary Valve
Engine (era 3) and Bespoke Alloys (era 13), the widest gap of any industry's ladder; its
steelmaking process also had nothing between Chromium Substitution (era 6) and Microgravity
Alloying (era 12). Four methods on existing technologies fill both, at the consumer
industries' step of about a third more profit a worker each tier
(docs/systems/mod_systems/production_methods.md § "Steel through the late eras"):

- process: Basic Oxygen Steelmaking (era 7), the cheap coal-heavy route, and Hydrogen Direct
  Reduction (era 9), which burns no coal;
- automation: Continuous Casting (era 6), Rotary Valve's cut plus less metal lost, and
  Computerized Process Control (era 8), which also cuts machinists.

These tests hold what the files must keep true: each new method unlocks on a technology that
exists, in the era the design names; each ladder sits in its group in order and rises; a new
process tier keeps Chromium Substitution's staff and every method gated on Chromium
Substitution names the new tiers too; no combination of the mill's methods drives a profession
below zero, keeps a token crew or takes off more metal than its process buys; Basic Oxygen
carries a fuel emission and capture methods, Hydrogen Direct Reduction neither.

Everything is read from the files, through test_ranch_plantation_methods.py's loader.

Run: python3 -m pytest test_steel_methods.py -q
     python3 test_steel_methods.py --table   (profit and staff a level at base prices)
"""
import os
import re
import sys
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPO)

from test_ranch_plantation_methods import MARKER, QUOTAS, _data, _list, _loc  # noqa: E402

MILL = "building_steel_mill"
PROCESS = "pmg_steelmaking_process"
AUTOMATION = "pmg_automation_building_steel_mill"
MIN_STAFF = 100  # test_flat_crews.py's rule: a level keeps 0 or at least this many

# method: (technology, era). The era is the technology's, checked against the files.
NEW_METHODS = {
    "pm_basic_oxygen_steelmaking": ("prefabricated_construction", 7),
    "pm_hydrogen_direct_reduction": ("clean_energy_technologies", 9),
    "pm_continuous_casting": ("modern_tools", 6),
    "pm_computerized_process_control": ("microprocessor", 8),
}
NEW_PROCESS = ("pm_basic_oxygen_steelmaking", "pm_hydrogen_direct_reduction")
# The process ladder from the tier the new ones follow to the era-12 one they sit before.
PROCESS_LADDER = ("pm_chromium_substitution",) + NEW_PROCESS + ("pm_microgravity_alloying",)
AUTOMATION_LADDER = ("pm_rotary_valve_engine_building_steel_mill", "pm_continuous_casting",
                     "pm_computerized_process_control", "pm_bespoke_alloys")
# The two that save metal.
METAL_SAVERS = ("pm_continuous_casting", "pm_computerized_process_control")


def _unlockers(data, name):
    return _list(data.pms[name].get("unlocking_production_methods"))


def _profit(data, name):
    cost, value = data.value([name])
    return value - cost


def _state_block(data, name):
    from test_ranch_plantation_methods import _block, _body
    return _block(_body(data.pms[name].get("state_modifiers")) or {}, "workforce_scaled")


class TechnologyTest(unittest.TestCase):
    def test_every_new_method_unlocks_on_an_existing_technology_of_its_era(self):
        data = _data()
        for name, (tech, era) in NEW_METHODS.items():
            with self.subTest(method=name):
                self.assertIn(name, data.pms)
                self.assertEqual(data.techs_of(name), [tech])
                self.assertIn(tech, data.techs)
                self.assertEqual(data.era(tech), era)


class LadderTest(unittest.TestCase):
    def test_each_ladder_sits_in_its_group_in_order(self):
        data = _data()
        self.assertIn(PROCESS, data.groups(MILL))
        self.assertIn(AUTOMATION, data.groups(MILL))
        for group, ladder in ((PROCESS, PROCESS_LADDER), (AUTOMATION, AUTOMATION_LADDER)):
            with self.subTest(group=group):
                methods = data.methods(group)
                start = methods.index(ladder[0])
                self.assertEqual(tuple(methods[start:start + len(ladder)]), ladder)
        self.assertEqual(data.methods(PROCESS)[-1], "pm_fusion_torch_reclamation", "the era-13 method stays last")
        self.assertEqual(data.methods(AUTOMATION)[-1], "pm_bespoke_alloys")

    def test_the_process_ladder_rises(self):
        """Each tier makes more steel, more profit a level and more profit a worker at base
        prices than the one below it, and a later technology unlocks it."""
        data = _data()
        previous = None
        for name in PROCESS_LADDER:
            steel = data.goods(name, "output")["steel"]
            profit = _profit(data, name)
            per_head = profit / sum(data.staff(name).values())
            era = data.era(data.techs_of(name)[0])
            with self.subTest(method=name):
                if previous:
                    self.assertGreater(steel, previous[0])
                    self.assertGreater(profit, previous[1])
                    self.assertGreater(per_head, previous[2])
                    self.assertGreater(era, previous[3])
            previous = (steel, profit, per_head, era)

    def test_the_automation_ladder_rises(self):
        """A later automation tier comes with a later technology and cuts at least as many
        laborers as the one below it; Computerized Process Control cuts machinists too."""
        data = _data()
        eras = [data.era(data.techs_of(name)[0]) for name in AUTOMATION_LADDER]
        self.assertEqual(eras, sorted(eras))
        self.assertEqual(len(set(eras)), len(eras))
        cuts = [-data.staff(name).get("laborers", 0) for name in AUTOMATION_LADDER]
        self.assertEqual(cuts, sorted(cuts))
        self.assertGreater(-data.staff("pm_computerized_process_control").get("machinists", 0), 0)

    def test_a_new_process_tier_keeps_chromium_substitutions_staff(self):
        """The automation methods cut the process methods' staff by fixed amounts, so a new
        tier hires what Chromium Substitution hires, profession by profession."""
        data = _data()
        for name in NEW_PROCESS:
            with self.subTest(method=name):
                self.assertEqual(data.staff(name), data.staff("pm_chromium_substitution"))


class GatingTest(unittest.TestCase):
    def test_methods_gated_on_chromium_substitution_accept_the_new_tiers(self):
        """The class of bug test_textile_mill_elastics.py guards: a method that names a process
        method can't be chosen beside a later one it doesn't name, with no log line."""
        data = _data()
        named = 0
        for group in data.groups(MILL):
            if group == PROCESS:
                continue
            for name in data.methods(group):
                needs = _unlockers(data, name)
                if "pm_chromium_substitution" not in needs:
                    continue
                named += 1
                for new in NEW_PROCESS:
                    with self.subTest(method=name, process=new):
                        self.assertIn(new, needs)
        self.assertGreaterEqual(named, 1, "Bespoke Alloys names it")

    def test_both_new_automation_methods_run_on_every_process_method(self):
        """Neither names a process method, so each process method must hire at least what
        each cuts, profession by profession. Microgravity Alloying and Fusion Torch
        Reclamation took on 500 machinists a level so Computerized Process Control fits them
        (2026-12-06); before that it skipped both."""
        data = _data()
        for name in ("pm_continuous_casting", "pm_computerized_process_control"):
            self.assertEqual(_unlockers(data, name), [], name)
            for profession, change in data.staff(name).items():
                for base in data.methods(PROCESS):
                    with self.subTest(method=name, process=base, profession=profession):
                        self.assertGreaterEqual(data.staff(base).get(profession, 0), -change)


class EmploymentTest(unittest.TestCase):
    """pm_employment_audit's and test_flat_crews.py's rules, for the steel mill by name."""

    def test_no_combination_goes_negative_or_keeps_a_token_crew(self):
        data = _data()
        combos = data.combos(MILL)
        self.assertTrue(combos)
        for combo in combos:
            staff = data.by_profession(combo)
            negative = {k: v for k, v in staff.items() if v < 0}
            self.assertFalse(negative, f"{' + '.join(combo)}: {negative}")
            total = sum(staff.values())
            self.assertFalse(0 < total < MIN_STAFF, f"{' + '.join(combo)} keeps {total:.0f} a level")

    def test_no_metal_saver_takes_off_more_than_its_process_buys(self):
        data = _data()
        for name in METAL_SAVERS:
            saved = -data.goods(name, "input")["iron"]
            self.assertGreater(saved, 0)
            needs = _unlockers(data, name)
            for base in data.methods(PROCESS):
                if needs and base not in needs:
                    continue
                with self.subTest(method=name, process=base):
                    self.assertGreaterEqual(data.goods(base, "input").get("iron", 0), saved)

    def test_the_new_methods_are_not_robotic(self):
        data = _data()
        for name in NEW_METHODS:
            with self.subTest(method=name):
                self.assertNotIn(MARKER, data.modifiers(name, "unscaled"))
                self.assertNotIn(QUOTAS, _list(data.pms[name].get("disallowing_laws")))


class EmissionsTest(unittest.TestCase):
    def test_basic_oxygen_burns_coal_and_hydrogen_reduction_none(self):
        """The trade the two tiers offer: Basic Oxygen buys more coal than any other late process
        method and carries its generated fuel emission; Hydrogen Direct Reduction and the two
        automation methods buy none and carry none."""
        data = _data()
        key = "state_greenhouse_gas_emissions_add"
        oxygen = data.goods("pm_basic_oxygen_steelmaking", "input")["coal"]
        for later in ("pm_electric_arc_process", "pm_aluminum_substitution", "pm_chromium_substitution"):
            self.assertGreater(oxygen, data.goods(later, "input").get("coal", 0))
        self.assertGreater(float(_state_block(data, "pm_basic_oxygen_steelmaking")[key]),
                           float(_state_block(data, "pm_chromium_substitution")[key]))
        for name in ("pm_hydrogen_direct_reduction",) + METAL_SAVERS:
            with self.subTest(method=name):
                self.assertNotIn("coal", data.goods(name, "input"))
                self.assertNotIn(key, _state_block(data, name))

    def test_carbon_capture_follows_the_coal(self):
        """gen_carbon_capture_pms.py gives Basic Oxygen its own capture tiers and puts Hydrogen
        Direct Reduction on the not-applicable method, beside Microgravity Alloying."""
        data = _data()
        capture = [m for m in data.pms if m.startswith("pm_carbon_capture_")
                   and "steelmaking_process" in m]
        oxygen = [m for m in capture if "pm_basic_oxygen_steelmaking" in _unlockers(data, m)]
        self.assertTrue(any(re.match(r"pm_carbon_capture_\d_", m) for m in oxygen), oxygen)
        hydrogen = [m for m in capture if "pm_hydrogen_direct_reduction" in _unlockers(data, m)]
        self.assertEqual(hydrogen, ["pm_carbon_capture_na_steelmaking_process"])


class LocTest(unittest.TestCase):
    def test_every_new_method_has_a_name_and_a_description(self):
        loc = _loc()
        for name in NEW_METHODS:
            with self.subTest(method=name):
                self.assertTrue(loc.get(name))
                self.assertTrue(loc.get(f"{name}_desc"))
                self.assertNotRegex(loc[f"{name}_desc"], r"\d", "a method description carries no figures")


def _table():
    data = _data()
    print(f"{'Method':44s} {'Era':>3s} {'Input':>7s} {'Output':>7s} {'Profit':>7s} {'Staff':>6s} {'Per head':>8s}")
    for group in (PROCESS, AUTOMATION):
        print(group)
        for name in data.methods(group):
            techs = data.techs_of(name)
            era = data.era(techs[0]) if techs else 1
            cost, value = data.value([name])
            staff = sum(data.staff(name).values())
            per = (value - cost) / staff if staff > 0 else float("nan")
            print(f"  {name:42s} {era:3d} {cost:7.0f} {value:7.0f} {value - cost:7.0f} {staff:6.0f} {per:8.2f}")


if __name__ == "__main__":
    if "--table" in sys.argv:
        _table()
    else:
        unittest.main()
