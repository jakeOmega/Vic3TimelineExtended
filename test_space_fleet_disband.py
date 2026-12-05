"""Space fleets: Disband (#2387), the player's order to stand a fleet down and
free its slot, and the AI's two deletes, which now run the same rule
(sr_fl_disband_at). The owner's answers, 2026-12-05:

- warships: at Earth back into the ground reserve, anywhere else lost;
- damage: at Earth only the sound hulls go back (each role's strength now in
  whole hulls), the damaged rest is scrapped, so Disband is never a free repair;
- colony ship strength: lost wherever the fleet is;
- crews and marines: stand down at a dock (Earth, or a Spaceport of ours), die
  away from one;
- refused in flight, under an enemy fleet and while closing in on a world;
- the AI's stranded fleet and its colony fleet with nowhere to go use the
  same order.

The rule runs on worked cases through test_colony_ships' evaluator (World), so
the figures are the script's, not a copy of it."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_space_fleets as gsf  # noqa: E402
from test_colony_ships import World, _block, _flat, _raw, _strip  # noqa: E402

FLEET_EFFECTS = ROOT / "common/scripted_effects/sr_fleet_effects.txt"
SHIP_EFFECTS = ROOT / "common/scripted_effects/sr_colony_ship_effects.txt"
SGUIS = ROOT / "common/scripted_guis/sr_fleet_sguis.txt"
GEN_EFFECTS = ROOT / "common/scripted_effects/sr_fleets_generated.txt"
ROWS = ROOT / "gui/journal_entry_widgets/sr_fleets_generated_rows.gui"
WIDGET = ROOT / "gui/journal_entry_widgets/space_race_widget.gui"
LOC_JE = ROOT / "localization/english/te_journal_entries_l_english.yml"
LOC_MISC = ROOT / "localization/english/te_miscellaneous_l_english.yml"

ROLES = tuple(r.key for r in gsf.ROLES)
LOC_CODE = {lc.key: lc.code for lc in gsf.LOCATIONS}
PER_POINT, PER_BATTALION, SHARE = 100, 1000, 0.5


def _clear(slot):
    """sr_fl_clear_at, as the slot's variables gone (its variable lists are
    outside what the evaluator reads)."""
    def run(world, args):
        n = args["N"]
        for name in [v for v in world.vars if v.startswith(f"sr_fl_{n}_")]:
            del world.vars[name]
    return run


def _disband(loc, docked, roles, marines=0, colony=0, reserve=None):
    """Slot 1 at `loc` (a location's key), its roles as {role: (now, full)},
    disbanded; the world after."""
    vars = {"sr_fl_1_loc": LOC_CODE[loc], "sr_fl_1_marines": marines}
    for role, (now, full) in roles.items():
        vars[f"sr_fl_1_{role}"] = now
        vars[f"sr_fl_1_{role}_full"] = full
    if colony:
        vars["sr_fl_1_colony_strength"] = colony
    vars.update({f"sr_reserve_{k}": v for k, v in (reserve or {}).items()})
    over = {"sr_fl_1_docked": docked, "sr_pers_per_point": PER_POINT, "sr_pers_share_value": SHARE}
    w = World(vars, over=over, on_call={"sr_fl_clear_at": _clear(1)})
    return w.run("sr_fl_disband_at", N=1)


class DisbandRuleTest(unittest.TestCase):
    """sr_fl_disband_at on worked cases: where each hull, each point of colony
    ship strength and each crew goes."""

    ROLES = {"war": (7.3, 10), "rapid": (2, 2), "tender": (1.9999, 2)}  # 12.3 now of 14 hulls

    def test_at_earth_the_sound_hulls_go_back_and_the_damage_is_scrapped(self):
        w = _disband("earth", True, self.ROLES, marines=3, colony=450, reserve={"war": 5})
        # whole hulls of strength now: 7 of the 10 warships (a fixed-point 1.9999
        # counts as the 2 it is), joining what the reserve held
        self.assertEqual(w.vars["sr_reserve_war"], 12)
        self.assertEqual(w.vars["sr_reserve_rapid"], 2)
        self.assertEqual(w.vars["sr_reserve_tender"], 2)
        self.assertNotIn("sr_reserve_siege", w.vars)
        self.assertNotIn("sr_reserve_carrier", w.vars)
        # at a dock nobody dies; the slot is free; the colony ship strength is lost
        self.assertNotIn("sr_pers_dead_due", w.vars)
        self.assertFalse([v for v in w.vars if v.startswith("sr_fl_1_")])
        self.assertNotIn("sr_progress_solar_colonization", w.vars)
        self.assertEqual(w.called("sr_fl_clear_at"), [{"N": "1"}])

    def test_at_a_spaceport_of_ours_every_hull_is_lost_and_nobody_dies(self):
        w = _disband("mars", True, self.ROLES, marines=3, reserve={"war": 5})
        self.assertEqual(w.vars["sr_reserve_war"], 5)
        self.assertNotIn("sr_reserve_rapid", w.vars)
        self.assertNotIn("sr_pers_dead_due", w.vars)
        self.assertEqual(w.called("sr_fl_clear_at"), [{"N": "1"}])

    def test_away_from_a_dock_its_crews_and_marines_die_with_it(self):
        w = _disband("mars", False, self.ROLES, marines=3)
        # every hull at full crewing and every battalion, at the crewed share
        self.assertAlmostEqual(w.vars["sr_pers_dead_due"], (14 * PER_POINT + 3 * PER_BATTALION) * SHARE)
        self.assertFalse([v for v in w.vars if v.startswith("sr_reserve_")])
        self.assertEqual(w.called("sr_fl_clear_at"), [{"N": "1"}])

    def test_colony_ships_alone_lose_their_strength_and_kill_nobody(self):
        for loc, docked in (("earth", True), ("mars", False)):
            with self.subTest(loc=loc):
                w = _disband(loc, docked, {}, colony=900)
                self.assertNotIn("sr_pers_dead_due", w.vars)
                self.assertNotIn("sr_progress_solar_colonization", w.vars)
                self.assertFalse([v for v in w.vars if v.startswith(("sr_reserve_", "sr_fl_1_"))])

    def test_the_ledger_reads_what_the_order_does(self):
        """The page's figures (sr_fl_<n>_disband_reserve, _scrapped, _dead) are the
        values the order itself reads, before it runs."""
        for loc, docked, kept, dead in (("earth", True, 11, 0), ("mars", True, 0, 0),
                                        ("mars", False, 0, (14 * PER_POINT + 3 * PER_BATTALION) * SHARE)):
            vars = {"sr_fl_1_loc": LOC_CODE[loc], "sr_fl_1_marines": 3}
            for role, (now, full) in self.ROLES.items():
                vars[f"sr_fl_1_{role}"], vars[f"sr_fl_1_{role}_full"] = now, full
            w = World(vars, over={"sr_fl_1_docked": docked, "sr_pers_per_point": PER_POINT,
                                  "sr_pers_share_value": SHARE})
            with self.subTest(loc=loc, docked=docked):
                self.assertEqual(w.num("sr_fl_1_disband_reserve"), kept)
                self.assertEqual(w.num("sr_fl_1_disband_scrapped"), 14 - kept)
                self.assertAlmostEqual(w.num("sr_fl_1_disband_dead"), dead)


class DisbandScriptTest(unittest.TestCase):
    """The order's shape in script: one effect, every role, the refusals, and the
    AI's two deletes through it."""

    @classmethod
    def setUpClass(cls):
        cls.fleet = _strip(_raw(FLEET_EFFECTS))
        cls.ship = _strip(_raw(SHIP_EFFECTS))
        cls.sguis = _strip(_raw(SGUIS))

    def test_every_role_s_sound_hulls_and_only_at_earth(self):
        body = _flat(_block(self.fleet, "sr_fl_disband_at"))
        earth = body.split("if = { limit = { sr_fl_$N$_at_earth = yes }", 1)[1].split("if = {", 1)[0]
        self.assertEqual(re.findall(r"sr_fl_disband_role = \{ N = \$N\$ ROLE = (\w+) \}", earth), list(ROLES))
        self.assertTrue(body.rstrip().endswith("sr_fl_clear_at = { N = $N$ }"))
        self.assertIn("sr_pers_note_lost = yes", body)

    def test_the_sound_hulls_are_strength_now_in_whole_hulls(self):
        values = _raw(ROOT / "common/script_values/sr_fleets_generated.txt")
        for n in range(1, gsf.SLOTS + 1):
            for role in ROLES:
                with self.subTest(slot=n, role=role):
                    self.assertIn(f"sr_fl_{n}_{role}_sound = {{ value = sr_fl_{n}_{role}_value add = 0.001 "
                                  f"floor = yes max = sr_fl_{n}_{role}_full_value }}", values)

    def test_the_order_is_a_slot_action(self):
        self.assertIn("disband", gsf.SLOT_ACTIONS)
        self.assertIn("sr_fl_$DO$_at = { N = 1 }", _raw(GEN_EFFECTS))

    def test_refused_in_flight_under_an_enemy_and_closing_in(self):
        sgui = _flat(_block(self.sguis, "sr_fleet_disband_sgui"))
        valid = _flat(_block(_block(self.sguis, "sr_fleet_disband_sgui"), "\tis_valid"))
        self.assertIn("text = sr_fl_not_at_location_tt sr_fl_op_check = { TEST = at_location }", valid)
        self.assertIn("text = sr_fl_disband_enemy_tt NOT = { sr_fl_op_check = { TEST = enemy_here } }", valid)
        self.assertIn("text = sr_fl_disband_closing_tt NOT = { sr_fl_op_check = { TEST = closing_in } }", valid)
        self.assertIn("ai_is_valid = { always = no }", sgui)
        self.assertIn("hidden_effect = { sr_fl_by_op = { DO = disband } sr_loc_rebuild = yes }", sgui)

    def test_the_ai_s_two_deletes_are_the_order(self):
        month = _flat(_block(self.fleet, "sr_fl_month_at"))
        self.assertIn("else_if = { limit = { is_ai = yes sr_fl_$N$_stranded = yes } sr_fl_disband_at = { N = $N$ } } "
                      "else = {", month)
        orders = _flat(_block(self.ship, "sr_fl_ai_cf_orders_at"))
        self.assertIn("NOT = { sr_any_site_unclaimed = yes } } } } sr_fl_disband_at = { N = $N$ }", orders)
        self.assertNotIn("sr_fl_clear_at", orders)

    def test_nothing_else_disbands(self):
        callers = set()
        for path in (ROOT / "common").rglob("*.txt"):
            if "sr_fl_disband_at" in _strip(path.read_text(encoding="utf-8-sig")):
                callers.add(path.name)
        self.assertEqual(callers, {"sr_fleet_effects.txt", "sr_colony_ship_effects.txt"})


class DisbandPageTest(unittest.TestCase):
    """The Fleets window's page: Disband arms the slot's flag, Confirm Disband
    runs the order and disarms, Keep disarms; the ledger and the reasons on hover."""

    @classmethod
    def setUpClass(cls):
        cls.rows = _raw(ROWS)
        cls.widget = _raw(WIDGET)
        cls.loc = _raw(LOC_JE) + _raw(LOC_MISC)

    def _override(self, n, name):
        page = self.rows.split("\t\tte_sr_fleet_page = {")[n]
        m = re.search(rf'blockoverride "{name}" \{{(.*?)\n\t\t\t\}}', page, re.S)
        self.assertIsNotNone(m, f"slot {n}: no {name}")
        return m.group(1)

    def test_two_clicks_on_each_slot_s_own_flag(self):
        for n in range(1, gsf.SLOTS + 1):
            flag = gsf.disband_flag(n)
            op = f"MakeScopeValue( '(CFixedPoint){n}' )"
            arm = self._override(n, "fp_disband_button")
            confirm = self._override(n, "fp_disband_confirm_button")
            keep = self._override(n, "fp_disband_keep_button")
            with self.subTest(slot=n):
                self.assertIn(f"GetVariableSystem.Set('{flag}', 'yes')", arm)
                self.assertNotIn("Execute", arm)
                self.assertIn(f"Not( GetVariableSystem.Exists('{flag}') )", arm)
                self.assertIn("GetScriptedGui('sr_fleet_disband_sgui').Execute(", confirm)
                self.assertIn(op, confirm)
                self.assertIn(f"GetVariableSystem.Clear('{flag}')", confirm)
                self.assertIn(f"visible = \"[GetVariableSystem.Exists('{flag}')]\"", confirm)
                self.assertIn(f"GetVariableSystem.Clear('{flag}')", keep)
                self.assertNotIn("Execute", keep)
                for o in (arm, confirm):
                    self.assertIn("GetScriptedGui('sr_fleet_disband_sgui').IsValid(", o)
                    self.assertIn(f'tooltip = "je_space_race_widget_fw_{n}_disband_tt"', o)

    def test_the_row_is_under_orders_at_a_location(self):
        page = self.widget[self.widget.index("type te_sr_fleet_page"):]
        orders = page[page.index('block "fl_orders_visible"', page.index('"je_space_race_widget_fw_orders"')):]
        orders = orders[:orders.index('"je_space_race_widget_locations_header"')]
        for name in ("fp_disband_button", "fp_disband_confirm_button", "fp_disband_keep_button",
                     "fp_disband_ledger"):
            self.assertIn(f'block "{name}"', orders)

    def test_each_slot_s_hover_and_ledger_read_its_own_figures(self):
        for n in range(1, gsf.SLOTS + 1):
            tt = re.search(rf'(?m)^ je_space_race_widget_fw_{n}_disband_tt:0 "(.*)"$', self.loc).group(1)
            ledger = re.search(rf'(?m)^ je_space_race_widget_fw_{n}_disband_ledger:0 "(.*)"$', self.loc).group(1)
            with self.subTest(slot=n):
                self.assertEqual(tt.count(f"MakeScopeValue( '(CFixedPoint){n}' )"), 2)
                self.assertIn(f"$je_space_race_widget_fw_{n}_disband_ledger$", tt)
                for value in ("disband_reserve", "disband_scrapped", "colony_strength_value", "disband_dead"):
                    self.assertIn(f"ScriptValue('sr_fl_{n}_{value}')", ledger)
                self.assertEqual(set(re.findall(r"sr_fl_(\d)_", tt + ledger)), {str(n)})

    def test_every_key_the_order_names_is_written(self):
        sgui = _block(_strip(_raw(SGUIS)), "sr_fleet_disband_sgui")
        for key in set(re.findall(r"\b(sr_fl_disband_\w+_tt)\b", sgui)):
            with self.subTest(key=key):
                self.assertRegex(self.loc, rf"(?m)^ {key}:0 \"")


if __name__ == "__main__":
    unittest.main()
