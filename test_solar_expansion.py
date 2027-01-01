# -*- coding: utf-8 -*-
"""The solar expansion (docs/superpowers/specs/2026-12-24-solar-expansion-design.md).

The colony economy's script runs here in a small twin of the engine's script math
(fixed point, five decimals): births, deaths, native-born, local industry, exports
and imports, against the design's figures. And while its one switch,
te_solar_expansion_on, is off, the game reads nothing of it.
"""

import re
import sys
import unittest
from pathlib import Path

from test_ai_space_mission_budget import blocks, cut, field, parse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_launch_windows as glw  # noqa: E402
import gen_solar_sites as gss  # noqa: E402

GEN_VALUES = ROOT / gss.VALUES_OUT
ECON_VALUES = ROOT / "common/script_values/sr_colony_economy_values.txt"
ECON_EFFECTS = ROOT / "common/scripted_effects/sr_colony_economy_effects.txt"
COSTS = ROOT / "common/script_values/sr_colony_cost_values.txt"
SITE_TRIGGERS = ROOT / "common/scripted_triggers/sr_site_triggers.txt"
SWITCH = "te_solar_expansion_on"


def read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def bare(text):
    return re.sub(r"#[^\n]*", "", text)


def flat(text):
    return " ".join(bare(text).split())


def loc(key):
    for path in sorted((ROOT / "localization/english").glob("*.yml")):
        m = re.search(rf'(?m)^ {re.escape(key)}:\d+ "(.*)"$', read(path))
        if m:
            return m.group(1)
    raise AssertionError(f"no loc {key}")


class World:
    """One colony and its holder, run by the script itself; what the economy reads
    of other systems is given (GIVEN). A construct it doesn't know fails the test."""

    values = {**blocks(read(GEN_VALUES)), **blocks(read(ECON_VALUES))}
    values["sr_ccost_imports_lc"] = blocks(read(COSTS))["sr_ccost_imports_lc"]
    triggers = blocks(read(ROOT / gss.TRIGGERS_OUT))
    step = parse(blocks(read(ECON_EFFECTS))["sr_site_econ_step"].replace("$KEY$", "ceres"))
    cache = {}

    def __init__(self, people, *, room=1e6, transit=0.0, levels=1, culture=0.0, key="ceres", begun=True, ai=False,
                 assemblers=False, clade=0.0):
        self.key = key
        self.g = {f"sr_site_pop_{key}": float(people), f"sr_site_holder_{key}": "us"}
        if begun:
            self.g["sr_econ_begun"] = "yes"
        self.vars, self.ai, self.assemblers = {}, ai, assemblers
        body = next(s for s in gss.SITES if s.key == key)
        self.given = {f"sr_site_room_{key}": room, f"sr_site_room_held_{key}": room, f"sr_site_levels_{key}": levels,
                      f"sr_site_culture_staffed_{key}": culture, f"sr_transit_months_{gss.transit_body(body)}": transit,
                      f"sr_site_growth_{key}": 1.002 + clade, f"sr_site_charter_factor_{key}": 1.0,
                      f"sr_site_suppliers_value_{key}": 0.0, f"sr_site_crew_per_level_{key}": gss.CREW_PER_LEVEL}
        self.local = {}

    def value(self, stem):
        return self.number(f"{stem}_{self.key}")

    @property
    def people(self):
        return self.g[f"sr_site_pop_{self.key}"]

    def number(self, token):
        if isinstance(token, list):
            return self.evaluate(token)
        try:
            return float(token)
        except ValueError:
            pass
        if token.startswith("global_var:"):
            return self.g[token[11:]]
        if token.startswith("local_var:"):
            return self.local[token[10:]]
        if token in self.given:
            return float(self.given[token])
        if token not in self.cache:
            self.cache[token] = parse(self.values[token])
        return self.evaluate(self.cache[token])

    def evaluate(self, body, result=0.0):
        done = False
        for key, _, value in body:
            if key in ("if", "else_if", "else"):
                done = done and key != "if"
                if not done and (key == "else" or self.check(field(value, "limit"))):
                    done = True
                    result = self.evaluate([p for p in value if p[0] != "limit"], result)
                continue
            x = self.number(value)
            result = {"value": lambda: x, "add": lambda: result + x, "subtract": lambda: result - x,
                      "multiply": lambda: result * x, "divide": lambda: result / x,
                      "min": lambda: max(result, x), "max": lambda: min(result, x)}[key]()
            result = cut(result)
        return result

    def check(self, body):
        return all(self.condition(*item) for item in body)

    def condition(self, key, op, value):
        if key in ("AND", "OR", "NOT"):
            found = [self.condition(*item) for item in value]
            return {"AND": all, "OR": any, "NOT": lambda f: not all(f)}[key](found)
        if key == "has_global_variable":
            return value in self.g
        if key == "has_variable":
            return value in self.vars
        if key == "is_ai":
            return self.ai == (value == "yes")
        if key == "has_technology_researched":
            self_has = value == "molecular_assemblers" and self.assemblers
            return self_has
        if key.startswith("global_var:sr_site_holder_"):
            if key[11:] not in self.g:
                return False
            return value == "this" or self.check(value)
        if key in self.triggers:
            return self.check(parse(self.triggers[key])) == (value == "yes")
        a, b = self.number(key), self.number(value)
        return {"<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b, "=": abs(a - b) < 1e-9}[op]

    def month(self, n=1):
        for _ in range(n):
            self.local = {}
            self.run(self.step)
        return self

    def run(self, body):
        done = False
        for key, _, value in body:
            if key in ("if", "else_if", "else"):
                done = done and key != "if"
                if not done and (key == "else" or self.check(field(value, "limit"))):
                    done = True
                    self.run([p for p in value if p[0] != "limit"])
            elif key in ("set_global_variable", "set_local_variable"):
                store = self.g if key == "set_global_variable" else self.local
                store[field(value, "name")] = self.number(field(value, "value"))
            elif key == "remove_global_variable":
                del self.g[value]
            else:
                raise AssertionError(f"unsupported effect {key}")


class EconomyTest(unittest.TestCase):
    def test_at_a_living_standard_of_15_it_grows_as_every_colony_did(self):
        w = World(100_000)
        w.g["sr_site_ind_ceres"], w.g["sr_site_native_ceres"] = 50_000.0, 0.0
        self.assertAlmostEqual(w.value("sr_site_living"), 15)
        self.assertAlmostEqual(w.value("sr_site_births") - w.value("sr_site_deaths"),
                               100_000 * gss.GROWTH_PER_MONTH, delta=0.1)

    def test_a_colony_from_before_starts_balanced_and_half_native(self):
        w = World(100_000, begun=False).month()
        self.assertAlmostEqual(w.value("sr_site_suff"), 0.7, delta=0.003)
        self.assertAlmostEqual(w.g["sr_site_native_ceres"] / w.people, 0.5, delta=0.003)

    def test_a_new_colony_starts_with_nothing_and_climbs_to_its_focus(self):
        # The founding people live off Earth; half the way to the target in under six years.
        for focus, target in ((1, 1.0), (None, 0.7), (3, 0.4)):
            with self.subTest(focus=focus):
                w = World(5_000, key="ceres")
                if focus:
                    w.g["sr_site_focus_ceres"] = focus
                w.month()
                self.assertLess(w.value("sr_site_suff"), 0.02)
                w.month(71)
                self.assertGreater(w.value("sr_site_suff"), target / 2)
                w.month(600)
                self.assertAlmostEqual(w.value("sr_site_suff"), target, delta=0.005)

    def test_a_century_keeps_every_figure_in_bounds(self):
        w = World(5_000, room=200_000, levels=6, culture=2)
        last = 0
        for _ in range(100):
            w.month(12)
            self.assertGreater(w.people, last)
            last = w.people
            self.assertLessEqual(w.people, 200_000)
            self.assertTrue(0 <= w.g["sr_site_native_ceres"] <= w.people + 1)
            self.assertTrue(1 <= w.value("sr_site_living") <= 25)
        self.assertTrue(40_000 < last < 80_000, last)
        self.assertGreater(w.g["sr_site_native_ceres"] / last, 0.8)

    def test_growth_stops_at_the_room(self):
        w = World(99_990, room=100_000).month(24)
        self.assertLessEqual(w.people, 100_000)
        self.assertGreater(w.people, 99_900)
        self.assertLessEqual(w.g["sr_site_native_ceres"], w.people)

    def test_people_past_the_room_leave_the_native_born_in_proportion(self):
        w = World(100_000)
        w.g.update(sr_site_ind_ceres=70_000.0, sr_site_native_ceres=60_000.0, sr_site_econ_pop_ceres=100_000.0)
        w.given["sr_site_room_held_ceres"] = 50_000   # a Habitat comes down
        w.month()
        self.assertEqual(w.people, 50_000)
        w.month()
        self.assertAlmostEqual(w.g["sr_site_native_ceres"], 30_000, delta=300)

    def test_a_blockade_starves_a_colony_that_lives_off_earth(self):
        fed, alone = World(50_000), World(50_000)
        for w, share in ((fed, 0.1), (alone, 1.0)):
            w.g.update(sr_site_ind_ceres=50_000 * share, sr_site_native_ceres=0.0, sr_site_blockaded_ceres="yes")
            self.assertEqual(w.value("sr_site_imports"), 0)
            self.assertEqual(w.value("sr_site_exports"), 0)
            w.month(24)
        self.assertLess(fed.people, 50_000)
        self.assertGreater(alone.people, 50_000)

    def test_each_of_the_ways_a_colony_is_cut_off(self):
        for record in ("sr_site_blockaded_ceres", "sr_site_occupier_ceres"):
            w = World(50_000)
            self.assertGreater(w.value("sr_site_imports"), 0)
            w.g[record] = "yes"
            self.assertEqual(w.value("sr_site_imports"), 0)
        w.g.pop(record)
        w.vars["sr_econ_shipping_stopped"] = "yes"
        self.assertEqual(w.value("sr_site_imports"), 0)
        free = World(50_000)
        del free.g["sr_site_holder_ceres"]
        free.g["sr_site_free_ceres"] = "yes"
        self.assertEqual(free.value("sr_site_ind_target"), 1)
        self.assertEqual(free.value("sr_site_imports"), 0)
        free.given["sr_site_suppliers_value_ceres"] = 1
        self.assertGreater(free.value("sr_site_imports"), 0)

    def test_losses_take_the_native_born_in_proportion_and_settlers_add_none(self):
        w = World(100_000)
        w.g.update(sr_site_ind_ceres=70_000.0, sr_site_native_ceres=60_000.0, sr_site_econ_pop_ceres=100_000.0)
        w.g["sr_site_pop_ceres"] = 50_000.0
        w.month()
        self.assertAlmostEqual(w.g["sr_site_native_ceres"], 30_000, delta=200)
        native = w.g["sr_site_native_ceres"]
        w.g["sr_site_pop_ceres"] += 50_000
        w.month()
        self.assertAlmostEqual(w.g["sr_site_native_ceres"], native, delta=400)

    def test_trade_pays_near_earth_and_costs_far_from_it(self):
        def net(suff, transit):
            w = World(100_000, transit=transit)
            w.g.update(sr_site_ind_ceres=100_000 * suff)
            bill = w.value("sr_site_imports") * w.number("sr_ccost_imports_lc") * 200
            return w.value("sr_site_exports") - bill
        self.assertGreater(net(0.4, 3), net(0.7, 3))
        self.assertGreater(net(0.7, 3), net(1.0, 3))
        self.assertGreater(net(1.0, 40), net(0.4, 40))
        self.assertLess(net(0.4, 40), 0)
        # Switching focus gains nothing at once: the trade follows self-sufficiency.
        w = World(100_000)
        w.g.update(sr_site_ind_ceres=70_000.0)
        before = w.value("sr_site_exports")
        w.g["sr_site_focus_ceres"] = 3
        self.assertEqual(w.value("sr_site_exports"), before)

    def test_the_ai_turns_a_far_colony_to_itself(self):
        w = World(50_000, transit=20, ai=True).month()
        self.assertEqual(w.g["sr_site_focus_ceres"], 1)
        w.given["sr_transit_months_ceres"] = 5
        w.month()
        self.assertNotIn("sr_site_focus_ceres", w.g)
        player = World(50_000, transit=20).month()
        self.assertNotIn("sr_site_focus_ceres", player.g)

    def test_water_and_assemblers_quicken_the_pace(self):
        self.assertAlmostEqual(World(1, key="vesta").value("sr_site_ind_pace"), 0.01)
        self.assertAlmostEqual(World(1).value("sr_site_ind_pace"), 0.015)
        self.assertAlmostEqual(World(1, assemblers=True).value("sr_site_ind_pace"), 0.02)
        self.assertLessEqual(gss.DRY_SITES, {s.key for s in gss.SITES})
        self.assertFalse(gss.DRY_SITES & gss.PROPELLANT_WORLDS)


class SwitchTest(unittest.TestCase):
    """Off since 2026-12-25; off, the game is as it was."""

    def test_it_is_off(self):
        self.assertEqual(flat(blocks(read(SITE_TRIGGERS))[SWITCH]), "always = no")

    def test_growth_runs_one_way_or_the_other(self):
        for site in gss.SITES[:1]:
            body = flat("\n".join(gss._monthly_body(site, gss.MONTHLY.args(site))))
            self.assertIn(f"NOT = {{ {SWITCH} = yes }} has_global_variable = sr_site_pop_{site.key}", body)
            self.assertIn(f"{SWITCH} = yes has_global_variable = sr_site_pop_{site.key}", body)
            self.assertLess(body.index("sr_site_sabotage_at"), body.index("sr_site_econ_step"))

    def test_the_income_the_bill_and_the_autonomy_are_behind_it(self):
        entry = flat(read(ROOT / "common/journal_entries/je_space_race.txt"))
        self.assertIn("modifier = sr_offworld_exports value = { value = 0 if = { limit = { "
                      f"{SWITCH} = yes sr_colonies_contested_enabled = yes has_variable = sr_econ_exports }} "
                      "add = var:sr_econ_exports } }", entry)
        costs = blocks(read(COSTS))
        self.assertIn(f"{SWITCH} = yes", costs["sr_ccost_imports_units"])
        generated = bare(read(GEN_VALUES)) + bare(read(ROOT / gss.DISPLAY_OUT))
        for site in gss.SITES:
            uses = re.findall(rf"[^\n]*add = sr_site_aut_econ_{site.key}\b[^\n]*", generated)
            self.assertEqual(len(uses), 2)
            for line in uses:
                self.assertIn(f"limit = {{ {SWITCH} = yes }}", line)

    def test_the_stored_trade_is_zero_while_off(self):
        refresh = flat(blocks(read(ECON_EFFECTS))["sr_econ_refresh"])
        gate = refresh.index(f"if = {{ limit = {{ {SWITCH} = yes sr_colonies_contested_enabled = yes "
                             "has_global_variable = sr_econ_begun }")
        self.assertLess(gate, refresh.index("sr_econ_exports_value"))
        self.assertLess(gate, refresh.index("sr_econ_shipping_stopped"))

        # A record of stopped shipping goes with it, or the next start would read it.
        self.assertIn("else_if = { limit = { has_variable = sr_econ_shipping_stopped } remove_variable = "
                      "sr_econ_shipping_stopped } if = { limit = { local_var:sr_econ_out > 0 }", refresh)

    def test_the_economy_begins_again_after_a_time_off(self):
        """A colony founded while it was off starts as one from before, not with nothing."""
        monthly = flat(blocks(read(ROOT / "common/scripted_effects/sr_site_effects.txt"))["sr_sites_global_monthly"])
        end = ("else_if = { limit = { has_global_variable = sr_econ_begun OR = { "
               f"NOT = {{ {SWITCH} = yes }} NOT = {{ sr_colonies_contested_enabled = yes }} }} }} "
               "remove_global_variable = sr_econ_begun }")
        self.assertIn(end, monthly)
        self.assertLess(monthly.index("sr_sites_monthly = yes"), monthly.index(end))

    def test_a_colony_that_grew_while_it_was_off_has_a_balanced_share(self):
        """The larger of what it had and the share, and no more native-born than people."""
        grown, kept, shrunk = (World(p, begun=False) for p in (1000, 1000, 100))
        for colony, had in ((grown, 10.0), (kept, 900.0), (shrunk, 900.0)):
            for stem in ("sr_site_ind", "sr_site_native"):
                colony.g[f"{stem}_{colony.key}"] = had
            colony.month()
        fresh = World(1000, begun=False)
        fresh.month()
        for stem in ("sr_site_ind", "sr_site_native"):
            self.assertAlmostEqual(grown.g[f"{stem}_{grown.key}"], fresh.g[f"{stem}_{fresh.key}"])
            self.assertGreater(kept.g[f"{stem}_{kept.key}"], 850)
        self.assertLessEqual(shrunk.g[f"sr_site_native_{shrunk.key}"], shrunk.people)

    def test_the_panel_hides_whole_boxes(self):
        gui = read(ROOT / "gui/journal_entry_widgets/space_race_widget.gui")
        self.assertEqual(gui.count("sr_disp_econ_on"), 2)


class SitesTest(unittest.TestCase):
    """The five further sites are out of play while the switch is off."""

    @classmethod
    def setUpClass(cls):
        cls.triggers = blocks(read(ROOT / gss.TRIGGERS_OUT))
        cls.sites = [s for s in gss.SITES if gss.in_expansion(s)]

    def test_they_close_the_table(self):
        """A save stores a site's index, so the table only grows at its end."""
        self.assertEqual([s.key for s in gss.SITES[40:]], [s.key for s in self.sites])
        self.assertEqual({s.key for s in self.sites}, set(gss.EXPANSION_SITES))

    def test_nothing_founds_or_targets_one(self):
        for s in self.sites:
            with self.subTest(site=s.key):
                self.assertIn(f"{SWITCH} = yes", self.triggers[f"sr_cf_targetable_{s.key}"])
                self.assertIn(f"{SWITCH} = yes", self.triggers[f"sr_site_unclaimed_{s.key}"])
                self.assertEqual(gss.unclaimed(s), f"AND = {{ {SWITCH} = yes NOT = {{ has_global_variable = sr_colony_{s.key} }} }}")
        for s in gss.SITES[:40]:
            self.assertNotIn(SWITCH, self.triggers[f"sr_cf_targetable_{s.key}"])

    def test_none_holds_the_race_or_a_set_open(self):
        self.assertIn(f"{SWITCH} = yes", self.triggers["sr_sites_expansion_open"])
        for name, body in self.triggers.items():
            if not name.startswith("sr_holds_set_"):
                continue
            for s in self.sites:
                for line in body.splitlines():
                    if f"sr_site_holder_{s.key} " in line:
                        self.assertIn(f"NOT = {{ {SWITCH} = yes }}", line, name)

    def test_the_counts_leave_them_out(self):
        values = blocks(read(GEN_VALUES))
        self.assertEqual(flat(values["sr_sites_world_count"]),
                         f"value = 40 if = {{ limit = {{ {SWITCH} = yes }} add = 5 }} else = {{ "
                         + " ".join(f"if = {{ limit = {{ has_global_variable = sr_colony_{s.key} }} add = 1 }}"
                                    for s in self.sites) + " }")
        for world, before, added in (("mercury", 1, 2), ("venus", 1, 2), ("titan", 1, 1)):
            self.assertEqual(flat(values[f"sr_world_sites_{world}"]),
                             f"value = {before} if = {{ limit = {{ {SWITCH} = yes }} add = {added} }}")

    def test_the_launch_windows_gate_the_same_sites(self):
        self.assertEqual(set(glw.EXPANSION_SITES), set(gss.EXPANSION_SITES))

    def test_only_the_moon_and_mars_confederate(self):
        self.assertEqual(set(gss.CONFED_WORLDS), {"moon", "mars"})
        self.assertEqual(set(gss.SHARED_WORLDS), {"moon", "mars", "mercury", "venus", "titan"})

    def test_terraforming_is_scaled_once(self):
        """A finished world stays finished when the switch adds sites to it."""
        calls = [flat(body) for name, body in blocks(read(ROOT / "common/scripted_effects/sr_site_effects.txt")).items()
                 if "sr_expansion_sites_begin = yes" in body]
        self.assertEqual(len(calls), 1)
        begin = flat(calls[0])
        at = begin.index("sr_expansion_sites_begin = yes")
        self.assertIn(f"{SWITCH} = yes", begin[max(0, at - 160):at])
        self.assertRegex(begin[max(0, at - 160):at], r"NOT = \{ has_global_variable = \w+ \}")

    def test_terraforming_is_scaled_back_when_the_switch_goes_off(self):
        effects = blocks(read(ROOT / gss.EFFECTS_OUT))
        begin, end = flat(effects["sr_expansion_sites_begin"]), flat(effects["sr_expansion_sites_end"])
        self.assertIn("remove_global_variable = sr_expansion_sites_begun", end)
        for world, before, after in (("mercury", 1, 3), ("venus", 1, 3), ("titan", 1, 2)):
            self.assertIn(f"multiply = sr_world_sites_{world} divide = {before} ", begin)
            self.assertIn(f"value = sr_world_terra_done_value_{world} multiply = {before} divide = {after} ", end)
        monthly = flat(read(ROOT / "common/scripted_effects/sr_site_effects.txt"))
        self.assertIn(f"else_if = {{ limit = {{ NOT = {{ {SWITCH} = yes }} has_global_variable = "
                      "sr_expansion_sites_begun } sr_expansion_sites_end = yes }", monthly)


def gui_type(text, name):
    """The body of a GUI type, comments dropped."""
    text = bare(text)
    start = text.index(f"type {name} = ")
    at, depth = text.index("{", start), 0
    for i in range(at, len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if not depth:
            return text[at + 1:i]
    raise AssertionError(name)


class SurfaceMapsTest(unittest.TestCase):
    """The Surface Maps window (design § C)."""

    @classmethod
    def setUpClass(cls):
        cls.rows = read(ROOT / "gui/journal_entry_widgets/sr_sites_generated_rows.gui")
        cls.gui = read(ROOT / "gui/journal_entry_widgets/space_race_widget.gui")
        cls.maps = gui_type(cls.rows, "te_sr_surface_maps")
        cls.sites = [s for w in gss.SURFACE_BODIES for s in gss.world_sites(w)]

    def test_every_site_of_a_mapped_world_has_a_place(self):
        self.assertEqual(set(gss.SURFACE_BODIES), set(gss.SHARED_WORLDS))
        self.assertEqual({s.key for s in self.sites}, set(gss.SURFACE_COORDS))
        self.assertEqual(self.maps.count("te_sr_surface_pin = {"), len(self.sites))

    def test_the_markers_and_names_stay_on_the_map_and_apart(self):
        """Names at test_space_race_labels.py's budget for the overview's 16."""
        for world in gss.SURFACE_BODIES:
            boxes = []
            for s in gss.world_sites(world):
                x, y = gss.surface_position(s)
                need = len(loc(gss.overview_name_key(s))) * 8.6 * 1.1
                self.assertLessEqual(need, 154 * 1.1)
                span = min(need, gss.SURFACE_LABEL_W) + 12
                left, right = (x - span, x + 10) if gss.surface_label_left(s) else (x - 10, x + span)
                self.assertTrue(0 <= left and right <= gss.SURFACE_W and 10 <= y <= gss.SURFACE_H - 10, s.key)
                for other, (l2, r2, y2) in boxes:
                    self.assertTrue(right <= l2 or r2 <= left or abs(y - y2) >= 20, f"{s.key} meets {other}")
                boxes.append((s.key, (left, right, y)))

    def test_known_places_land_where_the_mosaics_show_them(self):
        by_key = {s.key: s for s in self.sites}
        self.assertEqual(gss.surface_position(by_key["hellas_planitia"]), (668, 353))   # the bright basin
        self.assertEqual(gss.surface_position(by_key["imbrium"]), (438, 153))
        self.assertEqual(gss.surface_position(by_key["kraken_mare"])[0], 133)           # Titan's mosaic is centered on 180

    def test_the_dormant_sites_and_the_ways_in_are_hidden_while_off(self):
        on = "ScriptValue('sr_disp_expansion_on'), '(CFixedPoint)1' )]\""
        shown = blocks(read(ROOT / gss.DISPLAY_OUT))
        pins = self.maps.split("te_sr_surface_pin = {")[1:]
        for s, pin in zip(self.sites, pins):
            place = pin[:pin.index("pin_picked_visible")]
            self.assertEqual(f"ScriptValue('sr_disp_drawn_{s.key}')" in place, gss.in_expansion(s), s.key)
            if gss.in_expansion(s):  # one settled before the switch went off is still drawn
                self.assertIn(f"OR = {{ {SWITCH} = yes has_global_variable = sr_colony_{s.key} }}",
                              flat(shown[f"sr_disp_drawn_{s.key}"]))
        for text in (self.gui, self.rows):
            for m in re.finditer(r"te_sr_surface_open_button = \{(?=\s*visible)", text):
                self.assertIn(on, text[m.start():m.start() + 260])
        self.assertEqual(self.gui.count("te_sr_surface_open_button = {"), 1)
        self.assertEqual(self.rows.count("te_sr_surface_open_button = {"), len(self.sites))

    def test_one_world_is_drawn_at_a_time(self):
        self.assertEqual(self.maps.count("Not( GetVariableSystem.Exists('sr_surface_body') )"), 1)
        for world in gss.SURFACE_BODIES:
            self.assertEqual(self.maps.count(f"HasValue('sr_surface_body', '{world}')"), 1)
            # That the file is there is texture_reference_audit's: a test checkout has no gfx/.
            self.assertIn(f'"gfx/interface/illustrations/space_race/surface_{world}.dds"', self.maps)

    def test_a_target_picked_on_the_map_leaves_it_open(self):
        rows = gui_type(self.rows, "te_sr_surface_site_rows")
        self.assertEqual(rows.count("te_sr_site_row = {"), len(self.sites))
        self.assertIn("sr_colony_target_sgui", rows)
        self.assertNotIn("GetVariableSystem.Clear('te_popup')", rows)


class RecordTest(unittest.TestCase):
    def test_a_release_clears_the_economy_and_freedom_the_focus(self):
        for site in gss.SITES[:2]:
            release = "\n".join(gss.RELEASE.body(site, gss.RELEASE.args(site)))
            for var in gss.economy_vars(site.key):
                self.assertIn(f"remove_global_variable = {var} ", release)
            free = "\n".join(gss.SET_FREE.body(site, gss.SET_FREE.args(site)))
            self.assertIn(f"remove_global_variable = sr_site_focus_{site.key} ", free)
            self.assertNotIn(f"sr_site_ind_{site.key}", free)


class TextTest(unittest.TestCase):
    def test_the_hovers_state_the_scripts_figures(self):
        n = World(1).number
        costs = blocks(read(COSTS))
        lc = re.search(r"\d+", costs["sr_ccost_imports_lc"]).group()
        want = {
            "living": [f"#v {n('sr_econ_living_base'):.0f}#!", f"#v +{n('sr_econ_living_per_suff'):.0f}#!",
                       f"at most #v +{n('sr_econ_living_culture_max'):.0f}#!", f"#v -{n('sr_econ_living_cut_off'):.0f}#!"],
            "suff": [f"#v {100 * n(f'sr_econ_target_{t}'):.0f}%#!" for t in ("self", "balanced", "export")]
            + [f"#v {100 * n('sr_econ_pace'):.0f}%#! of the gap"],
            "native": [f"#v {n('sr_aut_native_born')}#!"],
            "exports": [f"@money!{n('sr_econ_export_per_worker')}#!", f"#v {-100 * n('sr_econ_freight_per_month'):.0f}%#!",
                        f"#v {100 * n('sr_econ_freight_least'):.0f}%#!"],
            "imports": [f"#v {lc}#! for each 1,000 people"], "imports_total": [f"#v {lc}#! for each 1,000 people"],
        }
        for tile, figures in want.items():
            text = loc(f"je_space_race_widget_econ_{tile}_tt")
            for figure in figures:
                with self.subTest(tile=tile, figure=figure):
                    self.assertIn(figure, text)
        self.assertIn(f"#v {lc}#! Launch Capacity a week", loc("sr_earth_imports_desc"))


if __name__ == "__main__":
    unittest.main()
