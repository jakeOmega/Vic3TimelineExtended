"""Space fleets (solar colonization slice 6, parts 6a to 6d): the generator's
output, the hand-written files' contract with it, and the rules a play test
can't see in one evening.

Design: docs/superpowers/archive/specs/2026-10-26-solar-colonization-fleets-design.md.
The legs are tested in test_launch_windows.py (FleetLegsTest), the panel's
labels in test_space_race_labels.py and its figures in
test_space_race_layout.py.

Run: python3 -m unittest test_space_fleets -v
"""

import functools
import math
import random
import re
import sys
import unittest
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_solar_sites as gss  # noqa: E402
import gen_space_fleets as gsf  # noqa: E402

FLEET_EFFECTS = ROOT / "common/scripted_effects/sr_fleet_effects.txt"
SHIP_EFFECTS = ROOT / "common/scripted_effects/sr_colony_ship_effects.txt"
COMBAT_EFFECTS = ROOT / "common/scripted_effects/sr_fleet_combat_effects.txt"
COLONY_SHIP_EFFECTS = ROOT / "common/scripted_effects/sr_colony_ship_effects.txt"
FLEET_VALUES = ROOT / "common/script_values/sr_fleet_values.txt"
FLEET_TRIGGERS = ROOT / "common/scripted_triggers/sr_fleet_triggers.txt"
SGUIS = ROOT / "common/scripted_guis/sr_fleet_sguis.txt"
BUILDING = ROOT / "common/buildings/05_zz_te_sr_space_command.txt"
METHODS = ROOT / "common/production_methods/sr_space_command_pms.txt"
STATIC = ROOT / "common/static_modifiers/space_race_modifiers.txt"
SITE_EFFECTS = ROOT / "common/scripted_effects/sr_site_effects.txt"
SPACE_RACE_EFFECTS = ROOT / "common/scripted_effects/space_race_effects.txt"
ON_ACTIONS = ROOT / "common/on_actions/space_race_on_actions.txt"
COVERT_ACTIONS = ROOT / "common/diplomatic_actions/covert_operations.txt"
DEBUG_EVENTS = ROOT / "events/te_debug_space_race_events.txt"
CEDE_COLONY = ROOT / "common/treaty_articles/124_cede_colony.txt"
SPACE_RACE_EVENTS = ROOT / "events/space_race_events.txt"
EARTH_EFFECTS = ROOT / "common/scripted_effects/sr_earth_orbit_effects.txt"
BATTERY = ROOT / "common/buildings/05_zz_te_sr_orbital_defense_battery.txt"
BATTERY_METHODS = ROOT / "common/production_methods/sr_orbital_defense_battery_pms.txt"
MODIFIER_TYPES = ROOT / "common/modifier_type_definitions/sr_fleet_modifier_types.txt"
DEBRIS_EFFECTS = ROOT / "common/scripted_effects/te_orbital_debris_effects.txt"
COLONY_FLEET_EFFECTS = ROOT / "common/scripted_effects/sr_colony_fleet_effects.txt"
MODULE_EFFECTS = ROOT / "common/scripted_effects/sr_colony_module_effects.txt"
POPULATION_EFFECTS = ROOT / "common/scripted_effects/sr_colony_population_effects.txt"


def _raw(path):
    return Path(path).read_text(encoding="utf-8-sig")


def _strip(text):
    return re.sub(r"#[^\n]*", "", text)


_BRACE = re.compile(r"[{}]")


@functools.lru_cache(maxsize=4096)
def _block(text, name):
    head, at = re.compile(rf"{re.escape(name)}\s*=\s*\{{"), text.find(name)
    m = None
    while at != -1 and m is None:
        if at == 0 or text[at - 1] == "\n":
            m = head.match(text, at)
        at = text.find(name, at + 1)
    assert m, f"no block {name}"
    depth = 0
    for brace in _BRACE.finditer(text, m.end() - 1):
        depth += 1 if brace.group() == "{" else -1
        if depth == 0:
            return text[m.end():brace.start()]
    raise AssertionError(f"unclosed {name}")


def _number(text, name):
    return float(re.search(rf"(?m)^{name} = \{{ value = ([\d.]+) \}}", text).group(1))


class GeneratedFilesTest(unittest.TestCase):
    def test_generated_files_are_current(self):
        result = gsf.regenerate(dry_run=True)
        self.assertFalse(result["changed"],
                         f"stale: {result['changed_files']}; run python3 scripts/generators/gen_space_fleets.py")

    def test_one_bom_and_the_auto_generated_header(self):
        for rel in gsf.plan_outputs():
            data = (gsf.ROOT / rel).read_bytes()
            with self.subTest(file=str(rel)):
                self.assertTrue(data.startswith(b"\xef\xbb\xbf# AUTO-GENERATED"))
                self.assertFalse(data[3:].startswith(b"\xef\xbb\xbf"))


class LocationRankTest(unittest.TestCase):
    """Second place at a location only with two powers there: position = 1 past
    the list's end caps to the last item (a lone power ranked its own
    runner-up) and logs `Given position was bigger than the list`
    (2026-10-31, 1,000 lines in one day)."""

    def test_second_place_needs_two_powers(self):
        rank = _strip(_block(_raw(gsf.ROOT / gsf.EFFECTS_OUT), "sr_loc_rank"))
        for lc in gsf.LOCATIONS:
            with self.subTest(location=lc.key):
                guard = (f"any_in_global_list = {{ variable = sr_fleet_powers is_country_alive = yes "
                         f"has_variable = sr_fl_at_{lc.key} count >= 2 }}")
                at = rank.index(guard)
                second = rank.index(f"name = sr_loc_second_{lc.key} ")
                self.assertLess(at, second)
                self.assertEqual(rank[at:second].count("position = 1"), 1)
        self.assertEqual(rank.count("position = 1"), len(gsf.LOCATIONS))


class DebugLineTest(unittest.TestCase):
    """No $PARAM$ inside a debug_log string: the engine mangles it
    (scripting_best_practices.md, "No $PARAM$ inside the string")."""

    def test_no_parameter_inside_a_debug_line(self):
        for path in (FLEET_EFFECTS, COMBAT_EFFECTS, COLONY_SHIP_EFFECTS, gsf.ROOT / gsf.EFFECTS_OUT, DEBUG_EVENTS):
            for line in re.findall(r'debug_log = "([^"]*)"', _raw(path)):
                with self.subTest(file=path.name, line=line[:60]):
                    self.assertNotIn("$", line)


class SlotTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.hand = _strip(_raw(FLEET_EFFECTS)) + _strip(_raw(COMBAT_EFFECTS)) + _strip(_raw(COLONY_SHIP_EFFECTS)) + _strip(_raw(
            ROOT / "common/scripted_effects/sr_space_forces_effects.txt"))

    def test_every_slot_action_is_defined(self):
        for action in gsf.SLOT_ACTIONS:
            with self.subTest(action=action):
                self.assertRegex(self.generated + self.hand, rf"(?m)^sr_fl_{action}_at = \{{")

    def test_every_dispatcher_reaches_every_slot(self):
        for dispatcher in ("sr_fl_each_slot", "sr_fl_by_op", "sr_fl_by_local"):
            with self.subTest(dispatcher=dispatcher):
                body = _block(self.generated, dispatcher)
                for n in range(1, gsf.SLOTS + 1):
                    self.assertIn(f"sr_fl_$DO$_at = {{ N = {n} }}", body)

    def test_every_do_a_caller_passes_is_an_action(self):
        texts = self.generated + self.hand + _strip(_raw(SGUIS)) + _strip(_raw(DEBUG_EVENTS))
        for do in set(re.findall(r"sr_fl_(?:each_slot|by_op|by_local) = \{ DO = (\w+) \}", texts)):
            with self.subTest(do=do):
                self.assertIn(do, gsf.SLOT_ACTIONS)

    def test_a_cleared_slot_clears_every_variable(self):
        clear = _block(self.generated, "sr_fl_clear_at")
        for name in (*gsf.SLOT_VARS, *gsf.SLOT_LISTS, *[r.key for r in gsf.ROLES], *[f"{r.key}_full" for r in gsf.ROLES]):
            with self.subTest(var=name):
                self.assertIn(f"sr_fl_$N$_{name}", clear)


class RolesTest(unittest.TestCase):
    def test_the_roles_figures_are_the_values_file_s(self):
        values = _raw(FLEET_VALUES)
        for role in gsf.ROLES:
            with self.subTest(role=role.key):
                self.assertEqual(_number(values, f"sr_fl_fire_fleets_{role.key}"), role.fire_fleets)
                self.assertEqual(_number(values, f"sr_fl_fire_defences_{role.key}"), role.fire_defences)
                self.assertEqual(_number(values, f"sr_fl_endurance_{role.key}"), role.endurance)
        self.assertEqual(_number(values, "sr_fl_marines_per_carrier"),
                         next(r.marines for r in gsf.ROLES if r.key == "carrier"))

    def test_screens_take_the_losses_first(self):
        """A month's loss falls on the screens up to their strength, the rest on
        the screened roles, each role by its share of its group (§ 3, F10)."""
        body = _block(_strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT)), "sr_fl_take_losses_at")
        self.assertIn("name = sr_fl_on_screens value = { value = local_var:sr_fl_loss max = local_var:sr_fl_screens }", body)
        self.assertIn("name = sr_fl_on_screened value = { value = local_var:sr_fl_loss subtract = local_var:sr_fl_on_screens",
                      body)
        for role in gsf.ROLES:
            group = "screens" if role.screen else "screened"
            with self.subTest(role=role.key):
                self.assertRegex(body, rf"value = local_var:sr_fl_on_{group} multiply = sr_fl_\$N\$_{role.key}_value "
                                       rf"divide = local_var:sr_fl_{group} max = sr_fl_\$N\$_{role.key}_value \}} \}}"
                                       rf"\s*sr_fl_cut_role = \{{ N = \$N\$ ROLE = {role.key} \}}")


class RoleConceptTest(unittest.TestCase):
    """One short concept per ship role (the owner, 2026-10-27), holding the
    role's figures from the table; the ship role concept lists them all and
    each build-mix button names its own."""

    CONCEPT = {"war": "warship", "rapid": "rapid", "siege": "siege", "carrier": "carrier", "tender": "tender"}

    @staticmethod
    def _loc(key):
        for path in (ROOT / "localization/english").glob("*.yml"):
            m = re.search(rf'^ {re.escape(key)}:\d* "(.*)"\s*$', path.read_text(encoding="utf-8-sig"), re.M)
            if m:
                return m.group(1)
        raise AssertionError(f"no loc {key}")

    @staticmethod
    def _fig(x):
        return f"#v {x:g}#!"

    def test_each_role_has_its_concept_with_its_figures(self):
        concepts = _raw(ROOT / "common/game_concepts/extra_concepts.txt")
        ship_role = self._loc("concept_sr_ship_role_desc")
        for role in gsf.ROLES:
            key = f"concept_sr_role_{self.CONCEPT[role.key]}"
            with self.subTest(role=role.key):
                self.assertRegex(concepts, rf"(?m)^{key} = \{{\}}$")
                self._loc(key)
                desc = self._loc(f"{key}_desc")
                for figure in (role.fire_fleets, role.fire_defences, role.endurance):
                    self.assertIn(self._fig(figure), desc)
                if role.marines:
                    self.assertIn(self._fig(role.marines), desc)
                self.assertIn(f"[{key}]", ship_role)
                self.assertIn(f"[{key}]", self._loc(f"sr_sc_mix_step_{role.key}_tt"))


class FullColoniesGateTest(unittest.TestCase):
    """Everything here runs and shows under Full Colonies only."""

    def test_the_monthly_steps(self):
        self.assertRegex(_strip(_raw(SITE_EFFECTS)),
                         r"limit = \{ sr_colonies_full_enabled = yes \}\s*sr_fl_global_month = yes")
        self.assertIn("sr_colonies_full_enabled = yes", _block(_strip(_raw(FLEET_TRIGGERS)), "sr_fleet_power"))
        self.assertRegex(_strip(_raw(ON_ACTIONS)),
                         r"limit = \{ sr_fleet_power = yes \}\s*sr_fl_country_month = yes")

    def test_the_building(self):
        building = _block(_strip(_raw(BUILDING)), "building_space_command")
        self.assertIn("sr_colonies_full_enabled = yes", _block("x = {" + building.split("potential = {", 1)[1], "x"))

    def test_every_scripted_gui_and_the_survey(self):
        sguis = _strip(_raw(SGUIS))
        names = re.findall(r"(?m)^(sr_\w+_sgui) = \{", sguis)
        # 21 since the personnel priority (sr_pers_priority_sgui, 2026-11-24); 22 since
        # orders and the modes took the pause's place (sr_sc_order_sgui, sr_sc_mode_sgui, 2026-11-25);
        # 23 with Engage / Avoid (sr_fleet_avoid_sgui, 2026-11-25 design § 2.9); 24 with the
        # stances in its place, the card's step and the page's four (sr_fleet_stance_sgui,
        # sr_fleet_set_stance_sgui, § 5.1); 25 with Pursue (sr_fleet_pursue_sgui, § 6)
        # 28 with colony ships' Dispatch and Found (sr_cf_dispatch_mode_sgui,
        # sr_fleet_found_sgui, sr_fleet_found_on_sgui; colony ships Stage 3); 29 with
        # Disband (sr_fleet_disband_sgui, #2387); 30 with Leg Out (sr_fleet_slow_sgui, #2419);
        # 31 with the marines' boarding order (sr_fleet_board_sgui, #2022)
        self.assertEqual(len(names), 31)
        for name in names:
            with self.subTest(sgui=name):
                self.assertIn("sr_colonies_full_enabled = yes", _block(sguis, name))
        survey = _block(_strip(_raw(COVERT_ACTIONS)), "covert_survey_defences_action")
        self.assertIn("sr_colonies_full_enabled = yes", survey.split("possible = {", 1)[0])


class OccupiedStateTest(unittest.TestCase):
    """§ 5.1: a building in a state its owner doesn't control counts for no one."""

    def test_construction_counts_only_states_held_by_their_owner(self):
        values = _strip(_raw(FLEET_VALUES))
        rate = _block(values, "sr_sc_rate_buildings")
        self.assertRegex(rate, r"every_scope_state = \{\s*limit = \{ sr_state_held_by_owner = yes \}\s*"
                               r"add = modifier:state_sr_ship_construction_add")
        # Space Command's, then the colonies' Orbital Yards (colony management design § 7).
        total = _block(values, "sr_sc_rate")
        self.assertIn("value = sr_sc_rate_buildings", total)
        self.assertIn("value = sr_mod_units_yard", total)

    def test_the_battlestation_fights_only_from_a_held_state(self):
        gather = _block(_strip(_raw(COMBAT_EFFECTS)), "sr_cb_battlestation_gather")
        self.assertIn("sr_battlestation_held = yes", gather)
        self.assertIn("sr_state_held_by_owner = yes", _block(_strip(_raw(FLEET_TRIGGERS)), "sr_battlestation_held"))


_LIMIT = re.compile(r"\s*(limit = \{)")


def _enclosing_limits(text, i):
    """The limit = { } of every block enclosing position i, innermost first."""
    stack = []
    for m in _BRACE.finditer(text, 0, i):
        if m.group() == "{":
            stack.append(m.start())
        elif stack:
            stack.pop()
    limits = []
    for j in reversed(stack):
        m = _LIMIT.match(text, j + 1)
        if m:
            depth = 0
            for brace in _BRACE.finditer(text, m.end() - 1):
                depth += 1 if brace.group() == "{" else -1
                if depth == 0:
                    limits.append(text[m.start(1):brace.start() + 1])
                    break
    return limits


def _block_around(text, i, up):
    """The block `up` levels out from position i (1: the innermost), braces included."""
    stack = []
    for m in _BRACE.finditer(text, 0, i):
        if m.group() == "{":
            stack.append(m.start())
        elif stack:
            stack.pop()
    start, depth = stack[-up], 0
    for k in range(start, len(text)):
        depth += text[k] == "{"
        depth -= text[k] == "}"
        if depth == 0:
            return text[start:k + 1]
    return text[start:]


def _top_block(text, i):
    """The outermost { } block around position i, braces included."""
    depth, start = 0, None
    for j, ch in enumerate(text[:i]):
        if ch == "{":
            if depth == 0:
                start = j
            depth += 1
        elif ch == "}":
            depth -= 1
    depth = 0
    for k in range(start, len(text)):
        depth += text[k] == "{"
        depth -= text[k] == "}"
        if depth == 0:
            return text[start:k + 1]
    return text[start:]


class UpkeepTest(unittest.TestCase):
    """The fleets' upkeep (UI pass design § 10): an identical unscaled
    maintenance line of six goods no method otherwise uses, on every yard
    method, multiplied by +900% a unit, so it follows neither the method nor
    Space Command's levels."""

    LINE = {"electronic_components": 20, "telephones": 20, "radios": 20,
            "digital_assets": 10, "robotics": 20, "fertilizer": 40}
    K = 9

    def _methods(self):
        text = _strip(_raw(METHODS))
        return {m.group(1): _block(text, m.group(1)) for m in re.finditer(r"(?m)^(pm_sr_space_command_\w+) = \{", text)}

    def test_the_upkeep_goods_are_the_maintenance_line(self):
        methods = self._methods()
        self.assertEqual(len(methods), 4)
        for name, body in methods.items():
            with self.subTest(method=name):
                m = re.search(r"(?m)^\s*unscaled = \{", body)
                self.assertIsNotNone(m, "no unscaled block")
                # The line is a building modifier of the method's.
                bm = body.index("building_modifiers = {") + len("building_modifiers = {")
                block = _top_block(body, bm)
                self.assertTrue(bm - 1 < m.start() < bm - 1 + len(block), "the line isn't in building_modifiers")
                unscaled = _block(body[m.start():].lstrip(), "unscaled")
                line = {g: int(v) for g, v in re.findall(r"goods_input_(\w+)_add = (\d+)", unscaled)}
                self.assertEqual(line, self.LINE)
                # No other input of the method names one of the six.
                rest = body.replace(unscaled, "")
                for good in self.LINE:
                    self.assertNotIn(f"goods_input_{good}_", rest)
        upkeep = _block(_raw(STATIC), "sr_fleet_upkeep_goods")
        mults = {g: v for g, v in re.findall(r"goods_input_(\w+)_mult = (\S+)", upkeep)}
        self.assertEqual(mults, {g: str(self.K) for g in self.LINE})
        # Nothing else in it: the generic input multiplier would follow the method.
        self.assertEqual(re.findall(r"(\w+) = ", upkeep), ["icon", *[f"goods_input_{g}_mult" for g in self.LINE]])
        self.assertNotRegex(_raw(STATIC), r"(?m)^sr_fleet_upkeep = \{")

    def test_every_mult_and_add_is_registered(self):
        """A mod good's goods_input_<good>_mult is silently inert unregistered
        (scripting_best_practices.md); vanilla registers some of the six."""
        mod = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "common/modifier_type_definitions").glob("*.txt"))
        vanilla = (ROOT / "vanilla_parsed/common/modifier_types.json").read_text(encoding="utf-8")
        for good in self.LINE:
            for kind in ("add", "mult"):
                name = f"goods_input_{good}_{kind}"
                with self.subTest(modifier=name):
                    self.assertTrue(re.search(rf"(?m)^{name} = \{{", mod) or f'"{name}"' in vanilla, name)

    def test_the_upkeep_is_on_the_building_and_refreshed_once(self):
        apply = _block(_strip(_raw(FLEET_EFFECTS)), "sr_fl_upkeep_apply")
        self.assertIn("is_building_type = building_space_command", apply)
        self.assertLess(apply.index("remove_modifier = sr_fleet_upkeep_goods"), apply.index("add_modifier"))
        self.assertRegex(apply, r"limit = \{\s*level >= 1\s*root\.var:sr_fleet_upkeep_units > 0\s*\}\s*"
                                r"add_modifier = \{ name = sr_fleet_upkeep_goods multiplier = root\.var:sr_fleet_upkeep_units \}")
        calls = re.findall(r"sr_fl_upkeep_apply = yes", _strip(_raw(FLEET_EFFECTS)))
        self.assertEqual(len(calls), 1)
        refreshes = re.findall(r"sr_fl_upkeep_refresh = yes", _strip(_raw(FLEET_EFFECTS)) + _strip(_raw(DEBUG_EVENTS)))
        self.assertEqual(len(refreshes), 1)

    def test_the_upkeep_cell_shows_its_cost_and_opens_the_building(self):
        """The owner, 2026-12-04: "Space Command 'Upkeep' would be better if it
        showed the actual cost of the goods at current prices and if it included
        a link to the building." Each good's base share of the line is its amount
        times its base price, the multiplier the modifier's, and the cost reads
        the staffing the line runs at."""
        display = _strip(_raw(ROOT / "common/script_values/sr_fleet_display_values.txt"))
        goods = "\n".join(_strip(_raw(f)) for f in (ROOT / "common/goods").glob("*.txt"))
        vanilla = __import__("json").loads((ROOT / "vanilla_parsed/common/goods.json").read_text(encoding="utf-8"))

        def base_price(good):
            m = re.search(rf"(?m)^(?:REPLACE:)?{good} = \{{", goods)
            if m:
                return int(re.search(r"\bcost = (\d+)", _block(goods[m.start():], goods[m.start():m.end() - 4])).group(1))
            def find(o):
                if isinstance(o, dict):
                    if good in o:
                        return o[good]
                    return next((r for v in o.values() if (r := find(v)) is not None), None)
                return None
            return int(find(vanilla)[1]["cost"][1])

        for good, amount in self.LINE.items():
            with self.subTest(good=good):
                share = re.search(rf"(?m)^sr_sc_line_base_{good} = (\d+)", display)
                self.assertIsNotNone(share)
                self.assertEqual(int(share.group(1)), amount * base_price(good))
                self.assertIn(f"add = {{ value = sr_sc_line_base_{good} multiply = sr_sc_price_{good} }}",
                              _block(display, "sr_sc_line_cost"))
                for half, read in (("up", "market_goods_pricier"), ("down", "market_goods_cheaper")):
                    self.assertIn(f"sr_sc_price_{half}_{good} = {{ value = 0 market ?= {{ mg:{good} ?= {{ add = {read} }} }} min = 0 }}",
                                  display)
        self.assertEqual(sum(a * base_price(g) for g, a in self.LINE.items()), 8400)
        self.assertRegex(display, rf"(?m)^sr_fleet_upkeep_mult_per_unit = {self.K}$")
        cost = _block(display, "sr_disp_sc_upkeep_cost")
        self.assertRegex(cost, r"limit = \{ b:building_space_command \?= \{ level >= 1 \} \}\s*"
                               r"b:building_space_command = \{ add = occupancy \}\s*\}\s*multiply = sr_sc_line_cost\s*"
                               r"multiply = sr_fleet_upkeep_units_value\s*multiply = sr_fleet_upkeep_mult_per_unit")
        # The building's state, set where the upkeep is applied, and the arrow opening it.
        apply = _block(_strip(_raw(FLEET_EFFECTS)), "sr_fl_upkeep_apply")
        self.assertLess(apply.index("remove_variable = sr_sc_state"), apply.index("set_variable = { name = sr_sc_state value = prev }"))
        gui = _raw(ROOT / "gui/journal_entry_widgets/space_race_widget.gui")
        cell = gui[gui.index('tooltip = "je_space_race_widget_sc_upkeep_tt"'):]
        cell = cell[:cell.index("te_banking_ov_cell = {")]
        self.assertIn("ScriptValue('sr_disp_sc_upkeep_cost')", _raw(ROOT / "localization/english/te_journal_entries_l_english.yml"))
        self.assertIn("Var('sr_sc_state').GetState", cell)
        self.assertIn("State.GetBuilding('building_space_command')", cell)
        self.assertIn("InformationPanelBar.OpenBuildingDetailsPanel(Building.AccessSelf)", cell)

    def test_one_building_carries_the_whole_upkeep(self):
        """One Space Command a nation (owner, 2026-10-31) replaced PR 7's
        split: the upkeep sits on the one building at the fleets' units."""
        values = _strip(_raw(FLEET_VALUES))
        self.assertNotIn("sr_fleet_upkeep_per_building_value", values)
        refresh = _block(_strip(_raw(FLEET_EFFECTS)), "sr_fl_upkeep_refresh")
        self.assertRegex(refresh, r"set_variable = \{ name = sr_fleet_upkeep_units value = sr_fleet_upkeep_units_value \}\s*"
                                  r"sr_fl_upkeep_apply = yes")
        # Nothing names the old split's variable any more: its old-save strip
        # went with vanilla 1.15, which loads no older save (#1407).
        everything = "\n".join(_strip(_raw(p)) for d in ("common", "events") for p in (ROOT / d).rglob("*.txt"))
        self.assertNotIn("sr_fleet_upkeep_per_building", everything)
        # The count the sweep reads: every state's buildings (an occupied one's
        # included), of a level or more, as the apply walks them.
        count = _block(values, "sr_sc_buildings")
        self.assertRegex(count, r"every_scope_state = \{\s*limit = \{ b:building_space_command \?= \{ level >= 1 \} \}\s*add = 1")

    def test_the_upkeep_probe_is_retired(self):
        """§ 10's fixed line answered the 6a upkeep_inputs probe's question."""
        texts = _strip(_raw(FLEET_EFFECTS)) + _strip(_raw(FLEET_VALUES)) + _strip(_raw(DEBUG_EVENTS))
        for name in ("sr_fl_probe", "te_debug_space_race.7", "te_debug_space_race.6.k", "te_debug_space_race.6.l"):
            with self.subTest(name=name):
                self.assertNotIn(name, texts)
        # Nor does the text a tester or player reads still describe it, or the old +1%.
        loc = "\n".join(_raw(p) for p in (ROOT / "localization/english").glob("*.yml"))
        playtest = _raw(ROOT / "docs/testing/solar-colonies-playtest.md")
        for text, where in ((loc, "loc"), (playtest, "play-test list")):
            for phrase in ("TE_SR_PROBE", "upkeep probe", "+1% for every 10 strength"):
                with self.subTest(where=where, phrase=phrase):
                    self.assertNotIn(phrase, text)

    def test_the_self_check_reads_last_month_s_apply(self):
        refresh = _block(_strip(_raw(FLEET_EFFECTS)), "sr_fl_upkeep_refresh")
        self.assertLess(refresh.index("sr_fl_upkeep_self_check = yes"),
                        refresh.index("set_variable = { name = sr_fleet_upkeep_units"))
        check = _block(_strip(_raw(FLEET_EFFECTS)), "sr_fl_upkeep_self_check")
        self.assertIn("NOT = { has_global_variable = sr_fl_upkeep_line_checked }", check)
        self.assertIn("var:sr_fleet_upkeep_units > 0", check)
        self.assertIn("has_modifier = sr_fleet_upkeep_goods", check)
        # The three axes registered for the line, each against 9 x the building's units.
        for good, var in (("robotics", "sr_fl_upkeep_line_read"), ("telephones", "sr_fl_upkeep_line_read_tel"),
                          ("digital_assets", "sr_fl_upkeep_line_read_sw")):
            with self.subTest(good=good):
                self.assertIn(f"set_variable = {{ name = {var} value = prev.modifier:goods_input_{good}_mult }}", check)
                self.assertIn(f"var:{var} > {{ value = var:sr_fl_upkeep_line_want subtract = 0.01 }}", check)
                self.assertIn(f"var:{var} < {{ value = var:sr_fl_upkeep_line_want add = 0.01 }}", check)
        self.assertRegex(check, rf"value = var:sr_fleet_upkeep_units\s*multiply = {self.K}")
        self.assertNotIn("per_building", check)
        self.assertIn("TE_SELF_CHECK OK fleet_upkeep_line", check)
        self.assertIn("TE_SELF_CHECK BROKEN fleet_upkeep_line", check)

    def test_the_panel_shows_the_percent(self):
        shown = _block(_raw(ROOT / "common/script_values/sr_fleet_display_values.txt"), "sr_disp_sc_upkeep_pct")
        # The whole fleet's, and nothing with no Space Command to carry it.
        self.assertRegex(shown, rf"limit = \{{ sr_sc_buildings >= 1 \}}\s*value = sr_fleet_upkeep_units_value\s*multiply = {self.K * 100}")


class OneSpaceCommandTest(unittest.TestCase):
    """A nation runs one Space Command (owner, 2026-10-31): with two or more of
    a level or more, the month's first step keeps the one with the most levels
    (the market capital's on a tie) and dismantles the rest, telling a player
    of each."""

    @classmethod
    def setUpClass(cls):
        cls.effects = _strip(_raw(FLEET_EFFECTS))
        cls.values = _strip(_raw(FLEET_VALUES))
        cls.sweep = _block(cls.effects, "sr_sc_one_per_nation")

    def test_it_runs_first_in_the_month(self):
        month = _block(self.effects, "sr_fl_country_month")
        self.assertTrue(month.strip().startswith("sr_sc_one_per_nation = yes"))
        for later in ("sr_sc_month = yes", "sr_fl_upkeep_refresh = yes", "sr_fl_each_slot = { DO = month }"):
            with self.subTest(step=later):
                self.assertLess(month.index("sr_sc_one_per_nation = yes"), month.index(later))
        everything = "\n".join(_strip(_raw(p)) for d in ("common", "events") for p in (ROOT / d).rglob("*.txt"))
        self.assertEqual(everything.count("sr_sc_one_per_nation = yes"), 1)

    def test_it_acts_only_on_a_second_building(self):
        self.assertRegex(self.sweep, r"^\s*if = \{\s*limit = \{ sr_sc_buildings > 1 \}")

    def test_the_keeper_has_the_most_levels_and_the_capital_breaks_a_tie(self):
        self.assertRegex(self.sweep, r"ordered_scope_state = \{\s*limit = \{ has_building = building_space_command \}\s*"
                                     r"order_by = sr_sc_keeper_score\s*max = 1\s*save_scope_as = sr_sc_keeper\s*\}")
        score = _block(self.values, "sr_sc_keeper_score")
        self.assertRegex(score, r"limit = \{ has_building = building_space_command \}\s*"
                                r"value = b:building_space_command\.level\s*multiply = 10")
        # A level outweighs the capital: 10 a level against 1.
        # The capital's, where the Space Program stands (owner, 2026-11-03).
        self.assertRegex(score, r"limit = \{ owner\.capital \?= this \}\s*add = 1\s*\}\s*$")

    def test_every_other_one_is_removed(self):
        m = re.search(r"every_scope_state = \{\s*limit = \{\s*has_building = building_space_command\s*"
                      r"NOT = \{ this = scope:sr_sc_keeper \}\s*\}", self.sweep)
        self.assertIsNotNone(m)
        body = _block("x = {" + self.sweep[m.start() + len("every_scope_state = {"):], "x")
        self.assertTrue(body.rstrip().endswith("remove_building = building_space_command"))
        self.assertEqual(self.sweep.count("remove_building"), 1)

    def test_a_player_hears_of_each(self):
        self.assertRegex(self.sweep, r"limit = \{ owner = \{ is_player = yes \} \}\s*"
                                     r"save_scope_as = sr_sc_dismantled\s*"
                                     r"owner = \{ post_notification = sr_space_command_dismantled_notice \}")
        # Told before the building goes.
        self.assertLess(self.sweep.index("post_notification"), self.sweep.index("remove_building"))
        messages = _strip(_raw(ROOT / "common/messages/extra_messages.txt"))
        body = _block(messages, "sr_space_command_dismantled_notice")
        self.assertIn("type = country", body)
        self.assertIn("notification_type = feed", body)
        loc = _raw(ROOT / "localization/english/te_notifications_l_english.yml")
        desc = re.search(r'(?m)^ notification_sr_space_command_dismantled_notice_desc:0 "(.*)"$', loc).group(1)
        self.assertIn("[SCOPE.sState('sr_sc_dismantled').GetName]", desc)
        self.assertIn("[SCOPE.sState('sr_sc_keeper').GetName]", desc)
        # The tie goes to the market capital, which needn't have more levels
        # (review of #1287, M2).
        self.assertIn("the capital's", desc)
        self.assertNotIn("market capital", desc)
        self.assertNotIn("the one with the most levels", desc)
        for suffix in ("_name", "_tooltip"):
            with self.subTest(key=suffix):
                self.assertRegex(loc, rf"(?m)^ notification_sr_space_command_dismantled_notice{suffix}:0 ")

    def test_a_second_is_refused_at_the_source_and_the_one_held_expands(self):
        """Review of #1287, I2: a new Space Command needs the Space Program and
        no other of a level or more, with the reason shown; the one a country
        has expands where it stands, so an AI that kept an annexed one neither
        stalls at its levels nor re-queues one the sweep removes."""
        building = _block(_strip(_raw(BUILDING)), "building_space_command")
        possible = _block("x = {" + building.split("possible = {", 1)[1], "x")
        self.assertRegex(possible, r"^\s*trigger_if = \{\s*limit = \{ has_building = building_space_command \}\s*always = yes\s*\}\s*"
                                   r"trigger_else = \{\s*has_building = building_space_program\s*"
                                   r"custom_tooltip = \{\s*text = sr_sc_one_per_nation_tt\s*owner \?= \{\s*NOT = \{\s*"
                                   r"any_scope_building = \{\s*is_building_type = building_space_command\s*level >= 1\s*\}\s*\}\s*\}\s*\}\s*\}\s*$")
        loc = _raw(ROOT / "localization/english/te_miscellaneous_l_english.yml")
        self.assertRegex(loc, r'(?m)^ sr_sc_one_per_nation_tt:0 "[^"]+"$')

    def test_no_text_still_promises_a_split(self):
        loc = "\n".join(_raw(p) for p in (ROOT / "localization/english").glob("*.yml"))
        for phrase in ("shared between them", "each building's tooltip shows its share", "keeping the larger"):
            with self.subTest(phrase=phrase):
                self.assertNotIn(phrase, loc)


class PauseTest(unittest.TestCase):
    """Pausing Space Command (owner, 2026-10-31): paused, a country builds no
    fleet strength and its yards buy none of their inputs; fleets, the reserve
    and Auto carry on. The AI pauses in default, or in deficit at peace. Since
    2026-11-25 Paused is one of the yards' three modes (sr_sc_mode_sgui), with
    Full and Orders Only, which idles the yards by the same pause."""

    INPUTS = ("launch_capacity", "advanced_materials", "electricity", "antimatter")

    @classmethod
    def setUpClass(cls):
        cls.effects = _strip(_raw(FLEET_EFFECTS))
        cls.triggers = _strip(_raw(FLEET_TRIGGERS))
        cls.sguis = _strip(_raw(SGUIS))
        cls.earth = _strip(_raw(EARTH_EFFECTS))

    MODES = ("sr_sc_mode_full", "sr_sc_mode_orders", "sr_sc_mode_paused")

    def test_the_modes_and_their_variables(self):
        self.assertRegex(_block(self.triggers, "sr_sc_is_paused"), r"^\s*has_variable = sr_sc_paused\s*$")
        self.assertRegex(_block(self.triggers, "sr_sc_is_resuming"), r"^\s*has_variable = sr_sc_resume_pending\s*$")
        self.assertRegex(_block(self.triggers, "sr_sc_orders_only"), r"^\s*has_variable = sr_sc_orders_only\s*$")
        # Full: out of Orders Only, and from a pause a resume is asked for.
        self.assertRegex(_block(self.effects, "sr_sc_mode_full"),
                         r"^\s*if = \{\s*limit = \{ sr_sc_orders_only = yes \}\s*remove_variable = sr_sc_orders_only\s*\}\s*"
                         r"if = \{\s*limit = \{\s*sr_sc_is_paused = yes\s*NOT = \{ sr_sc_is_resuming = yes \}\s*\}\s*"
                         r"set_variable = \{ name = sr_sc_resume_pending value = yes \}\s*\}\s*$")
        # Orders Only: the flag, then the yards hear of the order book.
        self.assertRegex(_block(self.effects, "sr_sc_mode_orders"),
                         r"^\s*set_variable = \{ name = sr_sc_orders_only value = yes \}\s*sr_sc_orders_sync = yes\s*$")
        # Paused: out of Orders Only, a waiting resume called off, the pause at
        # once, and the cut. Paused is yes; building is the variable's absence.
        self.assertRegex(_block(self.effects, "sr_sc_mode_paused"),
                         r"^\s*if = \{\s*limit = \{ sr_sc_orders_only = yes \}\s*remove_variable = sr_sc_orders_only\s*\}\s*"
                         r"if = \{\s*limit = \{ sr_sc_is_resuming = yes \}\s*remove_variable = sr_sc_resume_pending\s*\}\s*"
                         r"if = \{\s*limit = \{ NOT = \{ sr_sc_is_paused = yes \} \}\s*"
                         r"set_variable = \{ name = sr_sc_paused value = yes \}\s*\}\s*sr_sc_pause_apply = yes\s*$")
        # A click never ends a pause itself: only the step (or the AI's resume,
        # at its step) clears sr_sc_paused.
        for name in (*self.MODES, "sr_sc_orders_sync", "sr_sc_order_add", "sr_sc_order_cut"):
            with self.subTest(effect=name):
                body = _block(self.effects, name)
                self.assertNotIn("remove_variable = sr_sc_paused", body)
                self.assertNotIn("sr_sc_clear_pause", body)
        sgui = _block(self.sguis, "sr_sc_mode_sgui")
        self.assertIn("always = no", _block("x = {" + sgui.split("ai_is_valid = {", 1)[1], "x"))
        self.assertIn("saved_scopes = { op }", sgui)
        # Each mode's tooltip says what it does; leaving a pause adds the wait;
        # the variables are set out of sight.
        self.assertRegex(sgui, r"limit = \{ scope:op = 1 \}\s*custom_tooltip = sr_sc_mode_full_tt\s*"
                               r"if = \{\s*limit = \{ sr_sc_is_paused = yes \}\s*custom_tooltip = sr_sc_mode_resume_tt\s*\}\s*"
                               r"hidden_effect = \{\s*sr_sc_mode_full = yes\s*\}")
        self.assertRegex(sgui, r"limit = \{ scope:op = 2 \}\s*custom_tooltip = sr_sc_mode_orders_tt\s*"
                               r"if = \{\s*limit = \{\s*sr_sc_is_paused = yes\s*sr_sc_order_total > 0\s*\}\s*"
                               r"custom_tooltip = sr_sc_mode_resume_tt\s*\}\s*"
                               # ... or, stopped with nothing on order, that they stay idle
                               r"else_if = \{\s*limit = \{ sr_sc_is_paused = yes \}\s*"
                               r"custom_tooltip = sr_sc_mode_orders_stopped_tt\s*\}\s*"
                               r"hidden_effect = \{\s*sr_sc_mode_orders = yes\s*\}")
        self.assertRegex(sgui, r"limit = \{ scope:op = 3 \}\s*custom_tooltip = sr_sc_mode_paused_tt\s*"
                               r"hidden_effect = \{\s*sr_sc_mode_paused = yes\s*\}")
        clear = _block(self.effects, "sr_sc_clear_pause")
        for var in ("sr_sc_resume_pending", "sr_sc_paused"):
            with self.subTest(var=var):
                self.assertRegex(clear, rf"limit = \{{ has_variable = {var} \}}\s*remove_variable = {var}")

    def test_a_resume_waits_for_the_step_which_builds_nothing(self):
        """Review of #1287, I1: the build is the month's rate in one lump, so a
        step may build only when the cut was off since the last one. The build
        check comes before the pending resume is cleared, and the cut follows
        after; the other way round, a resume the day before the step would
        build a month the inputs never paid for."""
        month = _block(self.effects, "sr_sc_month")
        build = month.index("limit = { sr_sc_is_paused = yes }")
        resume = re.search(r"if = \{\s*limit = \{ sr_sc_is_resuming = yes \}\s*sr_sc_clear_pause = yes\s*\}", month)
        self.assertIsNotNone(resume, "the step doesn't end a pending resume")
        apply = month.index("sr_sc_pause_apply = yes")
        self.assertLess(build, resume.start())
        self.assertLess(resume.end(), apply)
        # Orders Only's idle (2026-11-25) is the same pause, set only here,
        # after the resume and before the cut: once a step leaves nothing on
        # order, the coming month's inputs aren't bought.
        idle = re.search(r"if = \{\s*limit = \{\s*sr_sc_orders_only = yes\s*NOT = \{ sr_sc_is_paused = yes \}\s*"
                         r"sr_sc_order_total <= 0\s*\}\s*set_variable = \{ name = sr_sc_paused value = yes \}\s*\}", month)
        self.assertIsNotNone(idle, "the step doesn't idle the yards in Orders Only")
        self.assertLess(resume.end(), idle.start())
        self.assertLess(idle.end(), apply)
        # The build reads the variable alone, never the pending resume.
        self.assertEqual(month.count("sr_sc_is_resuming"), 1)
        self.assertEqual(month.count("sr_sc_clear_pause = yes"), 1)
        # Only the step and the AI end a pause.
        everything = "\n".join(_strip(_raw(p)) for d in ("common", "events") for p in (ROOT / d).rglob("*.txt"))
        self.assertEqual(everything.count("sr_sc_clear_pause = yes"), 2)
        self.assertEqual(everything.count("remove_variable = sr_sc_paused"), 1)
        # Two things start one: Paused (a player's, the AI's) and the step's idle.
        self.assertEqual(everything.count("set_variable = { name = sr_sc_paused value = yes }"), 2)
        # And a resume is asked for in two places, each only from a pause with no
        # resume waiting: leaving it for Full, and an order placed while idle.
        self.assertEqual(everything.count("set_variable = { name = sr_sc_resume_pending value = yes }"), 2)
        for name in ("sr_sc_mode_full", "sr_sc_orders_sync"):
            with self.subTest(asks=name):
                self.assertRegex(_block(self.effects, name),
                                 r"sr_sc_is_paused = yes\s*(?:\}\s*if = \{\s*limit = \{\s*sr_sc_order_total > 0\s*)?"
                                 r"NOT = \{ sr_sc_is_resuming = yes \}\s*\}\s*"
                                 r"set_variable = \{ name = sr_sc_resume_pending value = yes \}")

    def test_the_month_builds_nothing_while_paused(self):
        month = _block(self.effects, "sr_sc_month")
        gate = re.search(r"if = \{\s*limit = \{ sr_sc_is_paused = yes \}\s*"
                         r"set_variable = \{ name = sr_sc_built_last value = 0 \}\s*\}\s*else = \{", month)
        self.assertIsNotNone(gate, "no paused branch reading Built a month 0")
        build = _block("x = {" + month[gate.end():], "x")
        self.assertIn("value = sr_sc_rate", build)
        self.assertRegex(build, r"limit = \{ local_var:sr_sc_points > 0 \}\s*sr_reserve_build = yes")
        # The month's strength (Space Command's and the Orbital Yards', both in
        # sr_sc_rate) joins the reserve only there.
        rest = month.replace(build, "")
        for name in ("sr_sc_rate", "sr_reserve_build", "sr_mod_units_yard"):
            with self.subTest(name=name):
                self.assertNotIn(name, rest)
        calls = re.findall(r"sr_reserve_build = yes", self.effects + self.earth + _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT)))
        self.assertEqual(len(calls), 1)
        self.assertRegex(_block(_strip(_raw(FLEET_VALUES)), "sr_sc_rate"), r"add = \{\s*value = sr_mod_units_yard")

    def test_the_panel_reads_paused(self):
        display = _raw(ROOT / "common/script_values/sr_fleet_display_values.txt")
        shown = _block(display, "sr_disp_sc_paused")
        # 1 paused, 2 resuming, 3 idle: Orders Only with nothing on order.
        self.assertRegex(shown, r"if = \{ limit = \{ sr_sc_is_paused = yes \} value = 1 \}\s*"
                                r"if = \{ limit = \{ sr_sc_is_resuming = yes \} value = 2 \}\s*"
                                r"else_if = \{\s*limit = \{\s*sr_sc_is_paused = yes\s*sr_sc_orders_only = yes\s*\}\s*value = 3\s*\}")
        # The mode drawn selected: Full, Orders Only whatever the yards do, and
        # Paused only with no resume waiting (a resume is already its mode).
        self.assertRegex(_block(display, "sr_disp_sc_mode"),
                         r"^\s*value = 1\s*if = \{ limit = \{ sr_sc_orders_only = yes \} value = 2 \}\s*"
                         r"else_if = \{\s*limit = \{\s*sr_sc_is_paused = yes\s*NOT = \{ sr_sc_is_resuming = yes \}\s*\}\s*value = 3\s*\}\s*$")
        gui = _raw(ROOT / "gui/journal_entry_widgets/space_race_widget.gui")
        section = _block(gui.replace("\ttype te_sr_sec_space_command = flowcontainer", "te_sr_sec_space_command ="),
                         "te_sr_sec_space_command")
        def state(cmp, n):
            return f"[{cmp}_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_sc_paused'), '(CFixedPoint){n}' )]\""
        # Built a month is an overview cell (owner, 2026-11-14): its word sits in
        # the cell's "word" override, so the cell is three blocks out.
        for key, shown_on, depth in (("je_space_race_widget_ovc_sc_rate_word", state("EqualTo", 0), 3),
                                     ("je_space_race_widget_ovc_sc_rate_word_paused", state("EqualTo", 1), 3),
                                     ("je_space_race_widget_ovc_sc_rate_word_resuming", state("EqualTo", 2), 3),
                                     ("je_space_race_widget_ovc_sc_rate_word_idle", state("EqualTo", 3), 3)):
            with self.subTest(key=key):
                i = section.index(f'text = "{key}"')
                self.assertIn(shown_on, _block_around(section, i, depth))
        # The three modes: a button each, and the one in force drawn selected instead.
        self.assertNotIn("sr_sc_pause_sgui", gui)
        self.assertEqual(section.count("te_sr_sc_mode_choice = {"), 3)
        for op, key in ((1, "full"), (2, "orders"), (3, "paused")):
            with self.subTest(mode=key):
                on = f"EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_sc_mode'), '(CFixedPoint){op}' )"
                scope = f"GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).AddScope( 'op', MakeScopeValue( '(CFixedPoint){op}' ) ).End"
                choice = _block_around(section, section.index(f'text = "je_space_race_widget_sc_mode_{key}"'), 2)
                self.assertRegex(choice, r'blockoverride "mode_button" \{\s*visible = "\[Not\( ' + re.escape(on) + r' \)\]"')
                self.assertIn(f"onclick = \"[GetScriptedGui('sr_sc_mode_sgui').Execute( {scope} )]\"", choice)
                self.assertIn(f"GetScriptedGui('sr_sc_mode_sgui').IsValidTooltip( {scope} )", choice)
                self.assertRegex(choice, r'blockoverride "mode_selected" \{\s*visible = "\[' + re.escape(on) + r'\]"\s*'
                                         rf'tooltip = "je_space_race_widget_sc_mode_{key}_on_tt"')
        choice = _block(gui.replace("\ttype te_sr_sc_mode_choice = widget", "te_sr_sc_mode_choice ="), "te_sr_sc_mode_choice")
        self.assertIn("using = selected_tabs", choice)   # not a greyed button, which reads as unavailable
        self.assertEqual(choice.count('block "mode_label" {}'), 2)
        # Each cell's hover is its own (review of #1287, M6).
        for figure, hover in (("je_space_race_widget_ovc_sc_rate_word", "je_space_race_widget_sc_rate_tt"),
                              ("je_space_race_widget_ovc_sc_rate_word_paused", "je_space_race_widget_sc_rate_paused_tt"),
                              ("je_space_race_widget_ovc_sc_rate_word_resuming", "je_space_race_widget_sc_rate_resuming_tt"),
                              ("je_space_race_widget_ovc_sc_rate_word_idle", "je_space_race_widget_sc_rate_idle_tt")):
            with self.subTest(row=figure):
                row = _block_around(section, section.index(f'text = "{figure}"'), 3)
                self.assertIn(f'tooltip = "{hover}"', row)
                self.assertIn('text = "je_space_race_widget_ovc_sc_rate_cap"', row)   # the cell, caption and all

    def test_the_modifier_cuts_the_yards_inputs(self):
        body = _block(_strip(_raw(STATIC)), "sr_space_command_paused")
        self.assertEqual(re.findall(r"(\w+) = (\S+)", body)[1:],
                         [(f"goods_input_{g}_mult", "-1") for g in self.INPUTS])
        # The four are every workforce-scaled input of every yard method, and
        # none is the maintenance line's (the upkeep stays).
        text = _strip(_raw(METHODS))
        for m in re.finditer(r"(?m)^(pm_sr_space_command_\w+) = \{", text):
            body = _block(text, m.group(1))
            at = body.index("workforce_scaled = {")
            self.assertLess(body.index("building_modifiers = {"), at)
            self.assertLess(at, body.index("state_modifiers = {"))
            scaled = _block(body[at:], "workforce_scaled")
            with self.subTest(method=m.group(1)):
                goods = set(re.findall(r"goods_input_(\w+)_add", scaled))
                self.assertTrue(goods)
                self.assertLessEqual(goods, set(self.INPUTS))
        self.assertFalse(set(self.INPUTS) & set(UpkeepTest.LINE))

    def test_one_apply_site_removed_first(self):
        everything = "\n".join(_strip(p.read_text(encoding="utf-8-sig"))
                               for d in ("common", "events") for p in (ROOT / d).rglob("*.txt"))
        self.assertEqual(everything.count("add_modifier = { name = sr_space_command_paused"), 1)
        apply = _block(self.effects, "sr_sc_pause_apply")
        self.assertIn("is_building_type = building_space_command", apply)
        self.assertLess(apply.index("remove_modifier = sr_space_command_paused"), apply.index("add_modifier"))
        self.assertRegex(apply, r"limit = \{\s*level >= 1\s*root = \{ sr_sc_is_paused = yes \}\s*\}\s*"
                                r"add_modifier = \{ name = sr_space_command_paused \}")
        # Three callers: the monthly step, Paused and the AI's resume.
        self.assertEqual(everything.count("sr_sc_pause_apply = yes"), 3)
        for caller in ("sr_sc_month", "sr_sc_mode_paused", "sr_sc_ai_pause_review"):
            with self.subTest(caller=caller):
                self.assertEqual(_block(self.effects, caller).count("sr_sc_pause_apply = yes"), 1)
        # Paused's callers: the button and the AI's pause.
        self.assertEqual(everything.count("sr_sc_mode_paused = yes"), 2)
        self.assertEqual(_block(self.effects, "sr_sc_ai_pause_review").count("sr_sc_mode_paused = yes"), 1)
        self.assertNotIn("sr_sc_toggle_pause", everything)
        # A building modifier, never the country's.
        self.assertIn('"sr_space_command_paused": "a Space Command building"',
                      _raw(ROOT / "scripts/generators/gen_nation_tab.py"))

    def test_the_cut_reaches_every_state_s_space_command(self):
        """Review of #1287, M6: every state the country owns, an occupied one's
        included (it buys its inputs while its staff work), so the walk has
        no other limit."""
        apply = _block(self.effects, "sr_sc_pause_apply")
        self.assertRegex(apply, r"^\s*every_scope_state = \{\s*limit = \{ has_building = building_space_command \}\s*"
                                r"every_scope_building = \{\s*limit = \{ is_building_type = building_space_command \}")
        self.assertNotIn("sr_state_held_by_owner", apply)

    def test_the_texts_exist(self):
        """Review of #1287, M6: the hovers and the modifier's description,
        each with text (loc_coverage doesn't read custom tooltips' keys)."""
        loc = "\n".join(_raw(p) for p in (ROOT / "localization/english").glob("*.yml"))
        for key in ("sr_sc_mode_full_tt", "sr_sc_mode_orders_tt", "sr_sc_mode_paused_tt", "sr_sc_mode_resume_tt",
                    "sr_space_command_paused", "sr_space_command_paused_desc", "je_space_race_widget_sc_rate_paused_tt",
                    "je_space_race_widget_sc_rate_resuming_tt", "je_space_race_widget_sc_rate_idle_tt",
                    "je_space_race_widget_sc_mode_full", "je_space_race_widget_sc_mode_orders", "je_space_race_widget_sc_mode_paused",
                    "je_space_race_widget_sc_mode_full_on_tt", "je_space_race_widget_sc_mode_orders_on_tt",
                    "je_space_race_widget_sc_mode_paused_on_tt"):
            with self.subTest(key=key):
                m = re.search(rf'(?m)^ {key}:0 "(.*)"$', loc)
                self.assertIsNotNone(m, f"no {key}")
                self.assertTrue(m.group(1).strip(), f"{key} is empty")
        # Leaving a pause: the hover says it waits and that Paused cancels.
        resume = re.search(r'(?m)^ sr_sc_mode_resume_tt:0 "(.*)"$', loc).group(1)
        self.assertIn("next month's construction", resume)
        self.assertIn("cancels", resume)
        # Orders Only says the yards idle without an order and what that costs.
        orders = re.search(r'(?m)^ sr_sc_mode_orders_tt:0 "(.*)"$', loc).group(1)
        self.assertIn("idle", orders)
        self.assertIn("is lost", orders)
        # ... and that a month which finds nothing on order was bought for
        # nothing, with Paused the way to stop at once (the review of #2063).
        self.assertIn("though its inputs were bought", orders)
        self.assertIn("choose Paused", orders)
        self.assertIn("sr_sc_mode_orders_stopped_tt", loc)
        # The idle comes first and without a lost month: the step that fills the
        # last order idles the yards (the owner, 2026-11-25: Orders Only is right
        # as built "as long as the tooltips describe it correctly"; the first
        # wording read as if a month always went for nothing first).
        self.assertLess(orders.index("leaves nothing on order, the yards stand idle"), orders.index("though its inputs were bought"))
        # And an order's + says, while the yards are idle, that it waits a month.
        order = _block(self.sguis, "sr_sc_order_sgui")
        self.assertRegex(order, r"limit = \{ scope:pick >= 4 \}\s*custom_tooltip = sr_sc_order_more_tt\s*"
                                r"if = \{\s*limit = \{\s*sr_sc_orders_only = yes\s*sr_sc_is_paused = yes\s*"
                                r"NOT = \{ sr_sc_is_resuming = yes \}\s*\}\s*custom_tooltip = sr_sc_order_restarts_tt\s*\}")
        restarts = re.search(r'(?m)^ sr_sc_order_restarts_tt:0 "(.*)"$', loc).group(1)
        self.assertIn("builds nothing", restarts)
        # A weight's - and + say when the mix is not in use.
        self.assertRegex(_block(self.sguis, "sr_sc_mix_sgui"),
                         r"if = \{\s*limit = \{ sr_sc_orders_only = yes \}\s*custom_tooltip = sr_sc_mix_unused_tt\s*\}")

    def test_the_ai_pauses_under_fiscal_stress(self):
        should = _block(self.triggers, "sr_sc_ai_should_pause")
        # ... and hulls nobody can crew (space forces personnel design § 6).
        self.assertRegex(should, r"^\s*OR = \{\s*in_default = yes\s*AND = \{\s*net_fixed_income < 0\s*"
                                 r"is_at_war = no\s*\}\s*sr_pers_ai_hulls_uncrewed = yes\s*\}\s*$")
        # The same fiscal terms the AI builds Space Command on, turned round.
        build = _block(self.triggers, "sr_sc_may_build_government")
        self.assertIn("in_default = no", build)
        self.assertIn("net_fixed_income > 0", build)

    def test_the_ai_places_its_yards_and_bases_itself(self):
        order = re.sub(r"\s+", " ", _block(self.effects, "sr_ai_order_space_forces"))
        for may in ("sr_sc_may_build_government = yes", "sr_pers_may_build_government = yes"):
            self.assertIn(may, order)
        # every level placed is paid for
        self.assertEqual(order.count("sr_ai_place_level ="), 2)
        for cost in ("sr_sc_ai_level_build", "sr_pers_ai_level_build"):
            self.assertIn(f"add_treasury = {{ value = {cost} multiply = -1 }}", order)
        # the level helper sets levels, so what stands there is counted in
        self.assertIn("add = b:$BUILDING$.level", _block(self.effects, "sr_ai_place_level"))
        pulse = (ROOT / "common/on_actions/space_race_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertLess(pulse.index("sr_ai_order_space_forces = yes"), pulse.index("sr_fl_country_month = yes"))

    def test_the_ai_resumes_out_of_it_six_months_on(self):
        resume = _block(self.triggers, "sr_sc_ai_may_resume")
        self.assertRegex(resume, r"^\s*in_default = no\s*OR = \{\s*net_fixed_income > 0\s*is_at_war = yes\s*\}\s*"
                                 r"NOT = \{ has_variable = sr_sc_pause_hold \}\s*"
                                 r"NOT = \{ sr_pers_ai_hulls_uncrewed = yes \}\s*$")
        review = _block(self.effects, "sr_sc_ai_pause_review")
        # The AI places no orders, so it drops Orders Only (a player's country it
        # inherits), or its yards would idle for good: at the step, before the
        # month's build, not here after it (the review of #2063: that month went
        # unbuilt).
        self.assertNotIn("sr_sc_orders_only", review)
        step = _block(self.effects, "sr_sc_month")
        drop = re.search(r"if = \{\s*limit = \{\s*is_ai = yes\s*sr_sc_orders_only = yes\s*\}\s*remove_variable = sr_sc_orders_only\s*\}", step)
        self.assertIsNotNone(drop)
        self.assertLess(drop.end(), step.index("limit = { sr_sc_is_paused = yes }"))
        self.assertRegex(review, r"limit = \{\s*NOT = \{ sr_sc_is_paused = yes \}\s*sr_has_space_command = yes\s*"
                                 r"sr_sc_ai_should_pause = yes\s*\}\s*"
                                 r"sr_sc_mode_paused = yes\s*"
                                 r"set_variable = \{ name = sr_sc_pause_hold value = yes months = 6 \}\s*\}\s*"
                                 r"else_if = \{\s*limit = \{\s*sr_sc_is_paused = yes\s*sr_sc_ai_may_resume = yes\s*\}\s*"
                                 r"sr_sc_clear_pause = yes\s*sr_sc_pause_apply = yes\s*\}\s*$")
        # The hold is the AI's alone, on the country (not a container: a timed
        # variable there runs down).
        everything = "\n".join(_strip(_raw(p)) for p in (ROOT / "common").rglob("*.txt"))
        self.assertEqual(everything.count("name = sr_sc_pause_hold"), 1)
        # In the AI branch of the country's month, after its construction.
        month = _block(self.effects, "sr_fl_country_month")
        self.assertRegex(month, r"limit = \{ is_ai = yes \}\s*sr_fl_ai_review = yes\s*sr_sc_ai_pause_review = yes\s*"
                                r"sr_pers_ai_priority = yes\s*sr_pers_ai_board = yes\s*\}")
        self.assertLess(month.index("sr_sc_month = yes"), month.index("sr_sc_ai_pause_review = yes"))

    def test_orders_the_reserve_and_auto_are_untouched(self):
        generated = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        bodies = {
            "sr_sc_operational": _block(self.triggers, "sr_sc_operational"),
            "sr_reserve_may_launch": _block(self.triggers, "sr_reserve_may_launch"),
            "sr_reserve_auto_on": _block(self.triggers, "sr_reserve_auto_on"),
            "sr_reserve_launch": _block(self.earth, "sr_reserve_launch"),
            "sr_reserve_auto_step": _block(self.earth, "sr_reserve_auto_step"),
            "sr_reserve_toggle_auto": _block(self.earth, "sr_reserve_toggle_auto"),
            "sr_fl_1_may_depart_mars": _block(generated, "sr_fl_1_may_depart_mars"),
        }
        for name, body in bodies.items():
            with self.subTest(name=name):
                self.assertNotIn("sr_sc_paused", body)
                self.assertNotIn("sr_sc_is_paused", body)
        # Auto's step runs every month, paused or not: the fleets' month runs it after
        # Space Command's, before or after the slots' month by the personnel toggle
        # (space forces personnel design § 4).
        self.assertTrue(_block(self.effects, "sr_sc_month").rstrip().endswith("\n\tsr_sc_pause_apply = yes"))
        country = _block(self.effects, "sr_fl_country_month")
        self.assertRegex(country, r"sr_sc_month = yes\s*sr_fl_each_slot = \{ DO = board_first \}\s*"
                                  r"if = \{\s*limit = \{ sr_pers_marines_first_on = yes \}\s*"
                                  r"sr_fl_each_slot = \{ DO = month \}\s*sr_reserve_auto_step = yes\s*\}\s*"
                                  r"else = \{\s*sr_reserve_auto_step = yes\s*sr_fl_each_slot = \{ DO = month \}\s*\}\s*"
                                  r"sr_fl_each_slot = \{ DO = board_last \}")
        for lim in _enclosing_limits(country, country.index("sr_reserve_auto_step = yes")):
            self.assertNotIn("sr_sc_is_paused", lim)
        # Only Space Command's own month, its panel, its button and the AI read it.
        readers = set()
        for path in (ROOT / "common").rglob("*.txt"):
            if "sr_sc_is_paused = yes" in _strip(_raw(path)):
                readers.add(path.name)
        self.assertEqual(readers, {"sr_fleet_effects.txt", "sr_fleet_sguis.txt", "sr_fleet_display_values.txt"})


class OrdersTest(unittest.TestCase):
    """Space Command's orders and its table (the owner, 2026-11-25): a role's
    order is hulls still to build, a month's construction fills the orders
    before the build mix, and in Orders Only nothing else is built. The modes
    and the idle pause are PauseTest's."""

    GUI = ROOT / "gui/journal_entry_widgets/space_race_widget.gui"

    @classmethod
    def setUpClass(cls):
        cls.effects = _strip(_raw(FLEET_EFFECTS))
        cls.sguis = _strip(_raw(SGUIS))
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.values = _strip(_raw(gsf.ROOT / gsf.VALUES_OUT))
        cls.display = _strip(_raw(gsf.ROOT / gsf.DISPLAY_OUT))
        cls.rows = _raw(gsf.ROOT / gsf.GUI_OUT)
        cls.loc = "\n".join(_raw(p) for p in (ROOT / "localization/english").glob("*.yml"))

    def test_the_steps_are_one_ten_and_a_hundred(self):
        # A click, shift-click and ctrl-click, as the construction panel's levels.
        self.assertEqual(gsf.ORDER_STEPS, {1: -1, 2: -10, 3: -100, 4: 1, 5: 10, 6: 100})
        self.assertEqual(gsf.ORDER_HANDLERS, ("ondefault", "onshift", "onctrl"))
        self.assertNotIn(gsf.ORDER_CLEAR, gsf.ORDER_STEPS)
        self.assertEqual(gsf.MIX_STEPS, {1: -1, 2: 1})

    def test_an_order_is_a_variable_a_role(self):
        for role in gsf.ROLES:
            with self.subTest(role=role.key):
                self.assertRegex(_block(self.values, f"sr_sc_order_{role.key}_value"),
                                 rf"^\s*value = 0\s*if = \{{ limit = \{{ has_variable = sr_sc_order_{role.key} \}} "
                                 rf"value = var:sr_sc_order_{role.key} \}}\s*$")
        total = _block(self.values, "sr_sc_order_total")
        self.assertEqual(re.findall(r"add = sr_sc_order_(\w+)_value", total), [r.key for r in gsf.ROLES])
        self.assertEqual(_block(_strip(_raw(FLEET_VALUES)), "sr_sc_order_max").split(), ["value", "=", "9999"])

    def test_the_month_fills_orders_before_the_mix(self):
        build = _block(self.generated, "sr_reserve_build")
        whole = re.search(r"if = \{\s*limit = \{\s*local_var:sr_sc_order_left > 0\s*"
                          r"local_var:sr_sc_points >= local_var:sr_sc_order_left\s*\}", build)
        shared = re.search(r"else_if = \{\s*limit = \{ local_var:sr_sc_order_left > 0 \}", build)
        mix = re.search(r"if = \{\s*limit = \{\s*local_var:sr_sc_points > 0\.0001\s*NOT = \{ sr_sc_orders_only = yes \}\s*\}", build)
        self.assertIsNotNone(whole, "no branch for a month that covers every order")
        self.assertIsNotNone(shared, "no branch for orders that want more than the month")
        self.assertIsNotNone(mix, "the mix isn't shut out of Orders Only")
        self.assertLess(whole.start(), shared.start())
        self.assertLess(shared.start(), mix.start())
        # The orders' sum is read once, before any order moves.
        self.assertLess(build.index("name = sr_sc_order_left value = sr_sc_order_total"), whole.start())
        moved, split = build[whole.start():shared.start()], build[shared.start():mix.start()]
        # A month that covers the orders moves each whole: an amount, never a
        # share, which cuts a small remainder to 0 and leaves it on order for
        # good (the review of #2063; OrdersRunTest runs it).
        self.assertNotIn("multiply", moved)
        self.assertNotIn("sr_sc_share", moved)
        for role in gsf.ROLES:
            with self.subTest(role=role.key):
                k = role.key
                self.assertRegex(moved, rf"limit = \{{ has_variable = sr_sc_order_{k} \}}\s*"
                                        rf"if = \{{ limit = \{{ NOT = \{{ has_variable = sr_reserve_{k} \}} \}} "
                                        rf"set_variable = \{{ name = sr_reserve_{k} value = 0 \}} \}}\s*"
                                        rf"change_variable = \{{ name = sr_reserve_{k} add = var:sr_sc_order_{k} \}}\s*"
                                        rf"remove_variable = sr_sc_order_{k}\s*\}}")
                # Orders that want more: its share of the month, in proportion to
                # its order; into the reserve, off the order and onto what was
                # built by the same amount.
                self.assertRegex(split, rf"limit = \{{ sr_sc_order_{k}_value > 0 \}}\s*"
                                        rf"set_local_variable = \{{ name = sr_sc_share value = \{{ value = var:sr_sc_order_{k} "
                                        r"multiply = local_var:sr_sc_points divide = local_var:sr_sc_order_left \} \}\s*"
                                        rf"if = \{{ limit = \{{ NOT = \{{ has_variable = sr_reserve_{k} \}} \}} "
                                        rf"set_variable = \{{ name = sr_reserve_{k} value = 0 \}} \}}\s*"
                                        rf"change_variable = \{{ name = sr_reserve_{k} add = local_var:sr_sc_share \}}\s*"
                                        rf"change_variable = \{{ name = sr_sc_order_{k} subtract = local_var:sr_sc_share \}}\s*"
                                        r"change_local_variable = \{ name = sr_sc_built add = local_var:sr_sc_share \}")
                # No dust left on order (its guard and its read in one limit, not under a NOT).
                self.assertIn(f"if = {{ limit = {{ has_variable = sr_sc_order_{k} var:sr_sc_order_{k} <= 0.0001 }} "
                              f"remove_variable = sr_sc_order_{k} }}", split)
                self.assertNotIn(f"sr_sc_order_{k}", build[mix.start():])
        # What the orders took comes off the month: their whole sum, or all of it.
        self.assertRegex(moved, r"change_local_variable = \{ name = sr_sc_built add = local_var:sr_sc_order_left \}\s*"
                                r"change_local_variable = \{ name = sr_sc_points subtract = local_var:sr_sc_order_left \}\s*\}\s*$")
        self.assertRegex(split, r"set_local_variable = \{ name = sr_sc_points value = 0 \}\s*\}\s*$")
        # Built a month counts what was built: the orders' take, then the mix's
        # rest, never the points Orders Only lost.
        self.assertTrue(build.rstrip().endswith("change_local_variable = { name = sr_sc_built add = local_var:sr_sc_points }\n\t}"))
        month = _block(self.effects, "sr_sc_month")
        self.assertRegex(month, r"sr_reserve_build = yes\s*\}\s*set_variable = \{ name = sr_sc_built_last value = local_var:sr_sc_built \}")
        self.assertNotIn("sr_sc_built_last value = local_var:sr_sc_points", month)

    def test_an_order_placed_while_idle_asks_to_resume(self):
        sync = _block(self.effects, "sr_sc_orders_sync")
        # Only in Orders Only and only while paused: while the yards build, the
        # order book changes nothing until the step.
        self.assertRegex(sync, r"^\s*if = \{\s*limit = \{\s*sr_sc_orders_only = yes\s*sr_sc_is_paused = yes\s*\}")
        self.assertRegex(sync, r"limit = \{\s*sr_sc_order_total > 0\s*NOT = \{ sr_sc_is_resuming = yes \}\s*\}\s*"
                               r"set_variable = \{ name = sr_sc_resume_pending value = yes \}")
        # The last order withdrawn before the step calls the resume off.
        self.assertRegex(sync, r"else_if = \{\s*limit = \{\s*sr_sc_order_total <= 0\s*sr_sc_is_resuming = yes\s*\}\s*"
                               r"remove_variable = sr_sc_resume_pending")
        self.assertNotIn("sr_sc_paused", sync.replace("sr_sc_is_paused", ""))   # it never starts or ends a pause
        # Its callers: choosing Orders Only, and every step of an order.
        everything = "\n".join(_strip(_raw(p)) for d in ("common", "events") for p in (ROOT / d).rglob("*.txt"))
        self.assertEqual(everything.count("sr_sc_orders_sync = yes"), 2)
        self.assertTrue(_block(self.generated, "sr_sc_order_step").rstrip().endswith("sr_sc_orders_sync = yes"))

    def test_a_step_moves_the_order_within_its_bounds(self):
        step = _block(self.generated, "sr_sc_order_step")
        for code, amount in gsf.ORDER_STEPS.items():
            with self.subTest(code=code):
                effect = "sr_sc_order_add" if amount > 0 else "sr_sc_order_cut"
                self.assertRegex(step, rf"limit = \{{ scope:pick = {code} \}}\s*{effect} = \{{ ROLE = \$ROLE\$ AMOUNT = {abs(amount)} \}}")
        self.assertRegex(step, rf"limit = \{{ scope:pick = {gsf.ORDER_CLEAR} \}}\s*"
                               r"sr_sc_order_cut = \{ ROLE = \$ROLE\$ AMOUNT = sr_sc_order_max \}")
        by_op = _block(self.generated, "sr_sc_order_by_op")
        for role in gsf.ROLES:
            with self.subTest(role=role.key):
                self.assertRegex(by_op, rf"limit = \{{ scope:op = {gsf.ROLE_CODE[role.key]} \}}\s*"
                                        rf"sr_sc_order_step = \{{ ROLE = {role.key} \}}")
        # Held to the most, and to none: a cut past the order removes it.
        self.assertRegex(_block(self.effects, "sr_sc_order_add"),
                         r"^\s*set_variable = \{ name = sr_sc_order_\$ROLE\$ value = \{ value = sr_sc_order_\$ROLE\$_value "
                         r"add = \$AMOUNT\$ max = sr_sc_order_max \} \}\s*$")
        self.assertRegex(_block(self.effects, "sr_sc_order_cut"),
                         r"^\s*if = \{\s*limit = \{ sr_sc_order_\$ROLE\$_value > \$AMOUNT\$ \}\s*"
                         r"set_variable = \{ name = sr_sc_order_\$ROLE\$ value = \{ value = sr_sc_order_\$ROLE\$_value "
                         r"subtract = \$AMOUNT\$ \} \}\s*\}\s*"
                         r"else_if = \{\s*limit = \{ has_variable = sr_sc_order_\$ROLE\$ \}\s*"
                         r"remove_variable = sr_sc_order_\$ROLE\$\s*\}\s*$")
        # A button's tooltip walks these and writes nothing: neither reads the
        # variable itself, only the guarded value.
        for name in ("sr_sc_order_add", "sr_sc_order_cut", "sr_sc_orders_sync"):
            self.assertNotIn("var:", _block(self.effects, name), name)

    def test_the_mix_steps_down_and_up_without_wrapping(self):
        step = _block(self.generated, "sr_sc_mix_step")
        self.assertRegex(step, r"limit = \{ scope:pick = 1 sr_sc_mix_\$ROLE\$_value > 0 \}\s*"
                               r"set_variable = \{ name = sr_sc_mix_\$ROLE\$ value = \{ value = sr_sc_mix_\$ROLE\$_value add = -1 \} \}")
        self.assertRegex(step, r"limit = \{ scope:pick = 2 sr_sc_mix_\$ROLE\$_value < sr_sc_mix_max \}\s*"
                               r"set_variable = \{ name = sr_sc_mix_\$ROLE\$ value = \{ value = sr_sc_mix_\$ROLE\$_value add = 1 \} \}")
        self.assertNotIn("value = 0 }", step)   # the old round trip, 3 back to 0
        self.assertNotIn("sr_sc_mix_step", self.effects)   # generated now, from MIX_STEPS

    def test_each_scripted_gui_checks_every_code_the_table_sends(self):
        """An op-coded scripted GUI fails closed on a code its is_valid leaves
        out, silently (gui_modding_guide.md, Click Modifiers with ScriptedGuis)."""
        for sgui, codes in (("sr_sc_mix_sgui", gsf.MIX_STEPS), ("sr_sc_order_sgui", {**gsf.ORDER_STEPS, gsf.ORDER_CLEAR: 0})):
            body = _block(self.sguis, sgui)
            with self.subTest(sgui=sgui):
                self.assertIn("saved_scopes = { op pick }", body)
                self.assertNotIn("scope:", _block("x = {" + body.split("is_shown = {", 1)[1], "x"))   # gotcha #22
                self.assertIn("always = no", _block("x = {" + body.split("ai_is_valid = {", 1)[1], "x"))
                valid = _block("x = {" + body.split("\n\tis_valid = {", 1)[1], "x")
                self.assertRegex(valid, r"trigger_else = \{\s*always = no\s*\}\s*$")
                sent = set(int(c) for c in re.findall(
                    rf"GetScriptedGui\('{sgui}'\)\.Execute\( [^\]]*?'pick', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \)", self.rows))
                self.assertEqual(sent, set(codes))
        valid = _block("x = {" + _block(self.sguis, "sr_sc_order_sgui").split("\n\tis_valid = {", 1)[1], "x")
        # + while the order has room, every other code (-, withdraw) while there is one.
        self.assertRegex(valid, r"trigger_if = \{\s*limit = \{\s*scope:pick >= 4\s*scope:pick <= 6\s*\}\s*custom_tooltip = \{\s*"
                                r"text = sr_sc_order_below_max_tt\s*sr_sc_order_op_value < sr_sc_order_max\s*\}")
        self.assertRegex(valid, r"trigger_else_if = \{\s*limit = \{\s*scope:pick >= 1\s*scope:pick <= 7\s*\}\s*custom_tooltip = \{\s*"
                                r"text = sr_sc_order_some_tt\s*sr_sc_order_op_value > 0\s*\}")
        self.assertEqual(max(gsf.ORDER_STEPS), 6)
        self.assertEqual(gsf.ORDER_CLEAR, 7)
        for name, source in (("sr_sc_mix_op_value", "sr_sc_mix_{}_value"), ("sr_sc_order_op_value", "sr_sc_order_{}_value")):
            value = _block(self.values, name)
            for role in gsf.ROLES:
                with self.subTest(value=name, role=role.key):
                    self.assertIn(f"if = {{ limit = {{ scope:op = {gsf.ROLE_CODE[role.key]} }} value = {source.format(role.key)} }}", value)

    def test_the_table_has_a_row_a_role(self):
        rows = _block(self.rows.replace("\ttype te_sr_sc_build_rows = flowcontainer", "te_sr_sc_build_rows ="), "te_sr_sc_build_rows")
        self.assertEqual(rows.count("te_sr_sc_build_row = {"), len(gsf.ROLES))
        self.assertEqual(re.findall(r'texture = "gfx/interface/icons/space_race_icons/role_(\w+)\.dds"', rows), [r.key for r in gsf.ROLES])
        for role in gsf.ROLES:
            k, op = role.key, gsf.ROLE_CODE[role.key]
            row = _block_around(rows, rows.index(f"role_{k}.dds"), 2)
            def call(sgui, method, pick):
                return (f"[GetScriptedGui('{sgui}').{method}( GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope )"
                        f".AddScope( 'op', MakeScopeValue( '(CFixedPoint){op}' ) )"
                        f".AddScope( 'pick', MakeScopeValue( '(CFixedPoint){pick}' ) ).End )]")
            with self.subTest(role=k):
                for block, name in (("br_fleets", f"sr_disp_fl_role_{k}"), ("br_reserve", f"sr_disp_reserve_{k}"),
                                    ("br_mix_weight", f"sr_disp_sc_mix_{k}"), ("br_order", f"sr_disp_sc_order_{k}")):
                    self.assertRegex(row, rf'blockoverride "{block}" \{{\s*raw_text = "\[JournalEntry\.GetCountry\.MakeScope\.'
                                          rf"ScriptValue\('{name}'\)\|0\]\"")
                self.assertIn(f"ScriptValue('sr_disp_sc_mix_pct_{k}')|0]%\"", row)
                self.assertIn(f'text = "je_space_race_widget_fl_role_{k}"', row)   # the fleet cards' word for the role
                # The mix: - and +, each greyed and explained by its own code.
                for block, pick in (("br_mix_down", 1), ("br_mix_up", 2)):
                    body = _block_around(row, row.index(f'blockoverride "{block}"') + len(f'blockoverride "{block}" {{'), 1)
                    self.assertIn(f'enabled = "{call("sr_sc_mix_sgui", "IsValid", pick)}"', body)
                    self.assertIn(f'onclick = "{call("sr_sc_mix_sgui", "Execute", pick)}"', body)
                    self.assertIn("IsValidTooltip", body)
                # An order: a click 1, shift-click 10, ctrl-click 100, the button
                # greyed and explained by its plain click.
                for block, picks in (("br_order_down", (1, 2, 3)), ("br_order_up", (4, 5, 6))):
                    body = _block_around(row, row.index(f'blockoverride "{block}"') + len(f'blockoverride "{block}" {{'), 1)
                    self.assertIn(f'enabled = "{call("sr_sc_order_sgui", "IsValid", picks[0])}"', body)
                    self.assertIn("IsValidTooltip", body)
                    self.assertNotIn("onclick", body)
                    for handler, pick in zip(("ondefault", "onshift", "onctrl"), picks):
                        self.assertIn(f'{handler} = "{call("sr_sc_order_sgui", "Execute", pick)}"', body)
                    self.assertEqual([abs(gsf.ORDER_STEPS[p]) for p in picks], [1, 10, 100])
                body = _block_around(row, row.index('blockoverride "br_order_clear"') + len('blockoverride "br_order_clear" {'), 1)
                self.assertIn(f'onclick = "{call("sr_sc_order_sgui", "Execute", gsf.ORDER_CLEAR)}"', body)
                self.assertIn(f'enabled = "{call("sr_sc_order_sgui", "IsValid", gsf.ORDER_CLEAR)}"', body)

    def test_the_figures_the_table_shows(self):
        for role in gsf.ROLES:
            k = role.key
            with self.subTest(role=k):
                # An order under way never reads 0: rounded up.
                self.assertEqual(_block(self.display, f"sr_disp_sc_order_{k}").split(),
                                 f"value = sr_sc_order_{k}_value ceiling = yes".split())
                self.assertEqual(_block(self.display, f"sr_disp_sc_mix_pct_{k}").split(),
                                 f"value = sr_sc_mix_share_{k} multiply = 100".split())
                for suffix in ("", "_full"):
                    self.assertEqual(re.findall(r"add = (\S+)", _block(self.display, f"sr_disp_fl_role_{k}{suffix}")),
                                     [gsf.var(n, f"{k}{suffix}_value") for n in range(1, gsf.SLOTS + 1)])
                # What the mix builds with nothing on order: its share of the yards' pace.
                self.assertEqual(_block(self.display, f"sr_disp_sc_mix_rate_{k}").split(),
                                 f"value = sr_disp_sc_pace multiply = sr_sc_mix_share_{k}".split())
        # Hulls on order is what the rows add up to (two orders of 0.4 read 1 and 1, and 2).
        self.assertEqual(re.findall(r"add = (\S+)", _block(self.display, "sr_disp_sc_order_total")),
                         [f"sr_disp_sc_order_{r.key}" for r in gsf.ROLES])
        # The yards' pace is the month's points at the last step that built,
        # kept through a pause; the orders' months count on it, only while the
        # yards build.
        hand = _strip(_raw(ROOT / "common/script_values/sr_fleet_display_values.txt"))
        self.assertRegex(_block(hand, "sr_disp_sc_pace"),
                         r"^\s*value = 0\s*if = \{ limit = \{ has_variable = sr_sc_pace_last \} value = var:sr_sc_pace_last \}\s*$")
        self.assertRegex(_block(self.effects, "sr_sc_month"),
                         r"set_local_variable = \{ name = sr_sc_points value = sr_sc_rate \}\s*"
                         r"set_variable = \{ name = sr_sc_pace_last value = local_var:sr_sc_points \}")
        months = _block(hand, "sr_disp_sc_order_months")
        self.assertRegex(months, r"^\s*value = 0\s*if = \{\s*limit = \{\s*NOT = \{ sr_sc_is_paused = yes \}\s*"
                                 r"sr_sc_order_total > 0\s*sr_disp_sc_pace > 0\s*\}\s*"
                                 r"value = sr_sc_order_total\s*divide = sr_disp_sc_pace\s*\}\s*ceiling = yes\s*max = 999\s*$")
        gui = _raw(self.GUI)
        section = _block(gui.replace("\ttype te_sr_sec_space_command = flowcontainer", "te_sr_sec_space_command ="),
                         "te_sr_sec_space_command")
        # The mode, the heads, the rows, then what is on order: under the table,
        # so the months' line coming and going moves nothing above it.
        order = [section.index(s) for s in ("te_sr_sc_mode_choice = {", "te_sr_sc_build_heads = {}", "te_sr_sc_build_rows = {}",
                                            'text = "je_space_race_widget_sc_orders_label"',
                                            'text = "je_space_race_widget_sc_order_months_label"')]
        self.assertEqual(order, sorted(order))
        months_row = _block_around(section, section.index('text = "je_space_race_widget_sc_order_months_label"'), 2)
        self.assertIn("visible = \"[GreaterThanOrEqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope."
                      "ScriptValue('sr_disp_sc_order_months'), '(CFixedPoint)1' )]\"", months_row)

    def test_the_texts_exist(self):
        """Custom tooltips' keys, which loc_coverage doesn't read, and the
        table's hovers."""
        keys = set(re.findall(r"custom_tooltip = (sr_sc_\w+)", self.sguis)) | set(re.findall(r"text = (sr_sc_\w+_tt)", self.sguis))
        self.assertEqual(len(keys), 5 + 5 + len(gsf.ROLES) + 6 + len(gsf.ROLES))   # modes; mix; orders
        keys |= set(re.findall(r'tooltip = "(je_space_race_widget_sc_\w+)"', self.rows + _raw(self.GUI)))
        for key in sorted(keys):
            with self.subTest(key=key):
                m = re.search(rf'(?m)^ {key}:0 "(.*)"$', self.loc)
                self.assertIsNotNone(m, f"no {key}")
                self.assertTrue(m.group(1).strip(), f"{key} is empty")
        # The Order head says the three clicks; the buttons' hovers list them.
        head = re.search(r'(?m)^ je_space_race_widget_sc_col_order_tt:0 "(.*)"$', self.loc).group(1)
        for word in ("shift-click", "ctrl-click", "#v 10#!", "#v 100#!"):
            self.assertIn(word, head)
        for key, sign in (("sr_sc_order_more_tt", "+"), ("sr_sc_order_less_tt", "−")):
            text = re.search(rf'(?m)^ {key}:0 "(.*)"$', self.loc).group(1)
            for line in (f"#v Click#!: {sign}1", f"#v Shift+Click#!: {sign}10", f"#v Ctrl+Click#!: {sign}100"):
                self.assertIn(line, text)
        # The figures in the texts are the script's.
        self.assertIn("#v 9,999#!", re.search(r'(?m)^ sr_sc_order_below_max_tt:0 "(.*)"$', self.loc).group(1))
        for key in ("sr_sc_mix_up_tt", "sr_sc_mix_below_max_tt"):
            self.assertIn("#v 3#!", re.search(rf'(?m)^ {key}:0 "(.*)"$', self.loc).group(1))
        self.assertEqual(_block(_strip(_raw(FLEET_VALUES)), "sr_sc_mix_max").split(), ["value", "=", "3"])

    def test_the_ai_s_mix_and_the_start_mix_are_untouched(self):
        defend = _block(_strip(_raw(COMBAT_EFFECTS)), "sr_fl_ai_defend")
        # Tenders 2 since 2026-12-04, when a leg began to cost supply (1 until then).
        for role, weight in (("war", 3), ("siege", 1), ("carrier", 1), ("tender", 2), ("rapid", 0)):
            self.assertIn(f"set_variable = {{ name = sr_sc_mix_{role} value = {weight} }}", defend)
        # The AI neither orders nor picks a mode.
        everything = "\n".join(_strip(_raw(p)) for p in (ROOT / "common").rglob("*.txt"))
        for effect in ("sr_sc_order_by_op", "sr_sc_mix_by_op", "sr_sc_mode_full", "sr_sc_mode_orders"):
            with self.subTest(effect=effect):
                self.assertEqual(everything.count(f"{effect} = yes"), 1)   # its scripted GUI's hidden_effect


class ShippingTest(unittest.TestCase):
    """gss.SHIPPING, re-derived from the specializations' modifiers: goods and
    throughput terms outnumbering research terms, a tie to the first term."""

    GOODS = re.compile(r"building_\w*throughput_add|goods_output_\w+_mult")
    RESEARCH = re.compile(r"country_tech_research_speed_mult|country_military_tech_research_speed_mult"
                          r"|country_weekly_innovation_max_add")

    def _ships(self, text, name):
        keys = re.findall(r"(?m)^\s*(\w+) =", _block(text, name))
        terms = [k for k in keys if self.GOODS.fullmatch(k) or self.RESEARCH.fullmatch(k)]
        goods = sum(1 for k in terms if self.GOODS.fullmatch(k))
        if goods != len(terms) - goods:
            return goods > len(terms) - goods
        return bool(terms) and bool(self.GOODS.fullmatch(terms[0]))

    def test_the_table_follows_the_rule(self):
        text = _raw(STATIC)
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertEqual(tuple(self._ships(text, m) for m in gss.spec_modifiers(site)), site.ships)

    def test_a_blockade_stops_a_shipping_specialization_only(self):
        values = _raw(gss.ROOT / gss.VALUES_OUT)
        for site in gss.SITES:
            for slot, ships in zip(("a", "b"), site.ships):
                with self.subTest(site=site.key, slot=slot):
                    body = _block(values, f"sr_site_mult_{slot}_{site.key}")
                    blockade = f"has_global_variable = sr_site_blockaded_{site.key} }} multiply = 0"
                    self.assertEqual(blockade in body, ships)


class FleetClockTest(unittest.TestCase):
    """Fleets move on a quarter-month clock (2026-11-25 design § 1,
    docs/superpowers/specs/2026-11-25-space-fleet-clock-and-battles-design.md):
    ticks on the 1st, 8th, 15th and 22nd, an index of month x 4 + quarter, legs
    in quarters, a guard against a tick running twice, and an old save's
    fleets in flight converted once."""

    @classmethod
    def setUpClass(cls):
        cls.fleet = _strip(_raw(FLEET_EFFECTS))
        cls.values = _strip(_raw(FLEET_VALUES))
        cls.events = _strip(_raw(SPACE_RACE_EVENTS))
        cls.generated_values = _strip(_raw(gsf.ROOT / gsf.VALUES_OUT))

    def test_the_index_is_the_month_s_quarter_and_never_below_the_month(self):
        body = _block(self.values, "sr_fl_tick_now")
        self.assertRegex(body, r"^\s*value = te_history_month_index\s*multiply = 4\s*if = \{\s*limit = \{\s*"
                               r"has_global_variable = sr_fl_tick\s*"
                               r"global_var:sr_fl_tick > \{ value = te_history_month_index multiply = 4 \}\s*\}\s*"
                               r"value = global_var:sr_fl_tick\s*\}\s*$")
        self.assertRegex(_block(self.fleet, "sr_fl_tick_set"),
                         r"name = sr_fl_tick\s*value = \{\s*value = te_history_month_index\s*multiply = 4\s*add = \$Q\$")

    def test_the_first_is_the_global_step_and_queues_the_other_three(self):
        month = _block(self.fleet, "sr_fl_global_month")
        order = ["sr_fl_ticks_migrate_once = yes", "sr_fl_clock_self_check = yes", "sr_fl_tick_set = { Q = 0 }",
                 "sr_fl_each_slot = { DO = arrive }", "sr_loc_rebuild = yes", "sr_combat_global_monthly = yes",
                 "sr_fl_prune_powers = yes", "sr_fl_clock_queue = yes"]
        idx = [month.index(x) for x in order]
        self.assertEqual(idx, sorted(idx))
        queue = _block(self.fleet, "sr_fl_clock_queue")
        for q, days in ((120, 7), (121, 14), (122, 21)):
            self.assertEqual(queue.count(f"trigger_event = {{ id = space_race_events.{q} days = {days} }}"), 1)
        # On one power: the first alive, by a local flag; it and the month are
        # global, for the self-check (a revolution's winner inherits a country
        # variable but not the queue: review of #2068).
        self.assertRegex(queue, r"limit = \{ local_var:sr_fl_clock_set = 0 \}\s*"
                                r"set_local_variable = \{ name = sr_fl_clock_set value = 1 \}")
        self.assertIn("set_global_variable = { name = sr_fl_clock_power value = this }", queue)
        self.assertNotIn("set_variable = { name = sr_fl_clock_month", queue)

    def test_the_mid_month_ticks_are_hidden_with_no_trigger(self):
        for q in (1, 2, 3):
            with self.subTest(event=119 + q):
                body = _block(self.events, f"space_race_events.{119 + q}")
                self.assertIn("hidden = yes", body)
                self.assertNotIn("trigger =", body)
                self.assertRegex(body, rf"immediate = \{{\s*sr_fl_clock_note = \{{ Q = {q} \}}\s*"
                                       rf"sr_fl_tick_step = \{{ Q = {q} \}}\s*\}}")
        note = _block(self.fleet, "sr_fl_clock_note")
        self.assertRegex(note, r"name = sr_fl_clock_fired\s*value = \{\s*value = te_history_month_index\s*"
                               r"multiply = 4\s*add = \$Q\$")

    def test_a_tick_runs_once_under_full_colonies_and_lands_the_fleets(self):
        step = _block(self.fleet, "sr_fl_tick_step")
        self.assertRegex(step, r"limit = \{\s*sr_space_race_on = yes\s*sr_colonies_full_enabled = yes\s*"
                               r"has_global_variable_list = sr_fleet_powers\s*OR = \{\s*"
                               r"NOT = \{ has_global_variable = sr_fl_tick \}\s*"
                               r"global_var:sr_fl_tick < \{\s*value = te_history_month_index\s*multiply = 4\s*add = \$Q\$")
        body = step[step.index("sr_fl_tick_set"):]
        self.assertLess(body.index("sr_fl_tick_set = { Q = $Q$ }"), body.index("sr_fl_each_slot = { DO = arrive }"))
        self.assertLess(body.index("sr_fl_each_slot = { DO = arrive }"), body.index("sr_loc_rebuild = yes"))

    def test_orders_and_landings_read_the_clock(self):
        dispatch = _block(self.fleet, "sr_fl_dispatch")
        self.assertIn("set_local_variable = { name = sr_fl_leg_quarters value = sr_fl_$N$_leg_quarters_$LOC$ }", dispatch)
        self.assertIn("set_variable = { name = sr_fl_$N$_depart value = sr_fl_tick_now }", dispatch)
        self.assertRegex(dispatch, r"name = sr_fl_\$N\$_arrive\s*value = \{\s*value = sr_fl_tick_now\s*"
                                   r"add = local_var:sr_fl_leg_quarters")
        self.assertIn("var:sr_fl_$N$_arrive <= sr_fl_tick_now", _block(self.fleet, "sr_fl_arrive_at"))
        for name in ("sr_fl_dispatch", "sr_fl_arrive_at", "sr_fl_leg_self_check"):
            with self.subTest(block=name):
                # The leg check reads the month only to tell a mid-month tick.
                body = _block(self.fleet, name).replace("sr_fl_tick_now > { value = te_history_month_index multiply = 4 }", "")
                self.assertNotIn("te_history_month_index", body)
                self.assertNotIn("leg_months", body)
        # Every slot's leg reader is in quarters, from every location at every pace.
        for n in range(1, gsf.SLOTS + 1):
            for lc in gsf.LOCATIONS:
                with self.subTest(slot=n, loc=lc.key):
                    body = _block(self.generated_values, f"sr_fl_{n}_leg_quarters_{lc.key}")
                    self.assertIn("sr_leg_quarters_", body)
                    self.assertNotIn("sr_leg_months_", body)
        self.assertIn("leg_quarters", gsf.SLOT_VARS)
        self.assertNotIn("leg_months", gsf.SLOT_VARS)

    def test_the_ai_s_reach_and_attack_in_quarters(self):
        self.assertEqual(_number(_raw(FLEET_VALUES), "sr_fl_ai_reach_quarters"), 24)
        self.assertEqual(_number(_raw(FLEET_VALUES), "sr_fl_ai_attack_quarters"), 48)
        triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        for lc in gsf.LOCATIONS[1:]:
            body = _block(triggers, f"sr_fl_1_ai_reaches_{lc.key}")
            self.assertIn(f"sr_fl_1_leg_quarters_{lc.key} <= sr_fl_ai_reach_quarters", body)
            self.assertIn(f"global_var:sr_loc_inbound_first_{lc.key} >= {{ value = sr_fl_tick_now add = sr_fl_1_leg_quarters_{lc.key} }}",
                          body)

    def test_an_old_save_s_fleets_in_flight_convert_once(self):
        migrate = _block(self.fleet, "sr_fl_ticks_migrate_once")
        self.assertRegex(migrate, r"limit = \{ NOT = \{ has_global_variable = sr_fl_ticks_migrated \} \}\s*"
                                  r"set_global_variable = \{ name = sr_fl_ticks_migrated value = yes \}")
        self.assertIn("sr_fl_each_slot = { DO = migrate_ticks }", migrate)
        slot = _block(self.fleet, "sr_fl_migrate_ticks_at")
        for name in ("arrive", "depart"):
            self.assertIn(f"has_variable = sr_fl_$N$_{name} var:sr_fl_$N$_{name} < sr_fl_tick_floor", slot)
            self.assertIn(f"value = {{ value = var:sr_fl_$N$_{name} multiply = 4 }}", slot)
        # The leg from the converted arrive and depart: the old _leg_months is
        # never read, so the engine's never-set check stays quiet.
        self.assertRegex(slot, r"NOT = \{ has_variable = sr_fl_\$N\$_leg_quarters \}\s*\}\s*set_variable = \{\s*"
                               r"name = sr_fl_\$N\$_leg_quarters\s*value = \{\s*value = var:sr_fl_\$N\$_arrive\s*"
                               r"subtract = var:sr_fl_\$N\$_depart")
        for path in (FLEET_EFFECTS, gsf.ROOT / gsf.EFFECTS_OUT, gsf.ROOT / gsf.VALUES_OUT, gsf.ROOT / gsf.TRIGGERS_OUT):
            with self.subTest(file=path.name):
                self.assertNotIn("leg_months", _strip(_raw(path)))
        # The floor lies between the last game month's index and the first tick's.
        floor = _number(_raw(FLEET_VALUES), "sr_fl_tick_floor")
        self.assertGreater(floor, 2200 * 12)
        self.assertLess(floor, 1836 * 12 * 4)

    def test_the_landing_ceiling_is_above_the_last_tick(self):
        """An earliest-landing value starts at TICK_CEILING and each leg lowers
        it: the ceiling must be above any tick the game reaches (99,999 was
        passed in November 2083: review of #2068)."""
        defines = _raw(gsf.ROOT / "common/defines/extra_defines.txt")
        end_year = int(re.search(r"END_DATE\s*=\s*\"(\d+)", defines).group(1))
        self.assertGreater(gsf.TICK_CEILING, (end_year * 12 + 11) * 4 + 3)
        for path in (gsf.VALUES_OUT, gsf.DISPLAY_OUT):
            with self.subTest(file=path):
                self.assertNotIn("value = 99999\n", _raw(gsf.ROOT / path))

    def test_the_clock_check_reads_the_events_and_a_living_power(self):
        check = _block(self.fleet, "sr_fl_clock_self_check")
        self.assertIn("global_var:sr_fl_clock_power ?= { is_country_alive = yes }", check)
        self.assertIn("value = global_var:sr_fl_clock_fired", check)
        self.assertNotIn("var:sr_fl_clock_month = global_var", check)

    def test_the_leg_check_s_ok_needs_a_mid_month_landing_that_flew_its_leg(self):
        leg = _block(self.fleet, "sr_fl_leg_self_check")
        ok = leg[leg.index("else_if"):]
        self.assertIn("global_var:sr_fl_log_flown >= global_var:sr_fl_log_leg", ok)
        self.assertIn("sr_fl_tick_now > { value = te_history_month_index multiply = 4 }", ok)

    def test_the_weeks_the_panel_shows_are_ticks(self):
        display = _strip(_raw(gsf.ROOT / gsf.DISPLAY_OUT))
        for lc in gsf.LOCATIONS:
            self.assertIn("max = 999", _block(display, f"sr_disp_loc_inbound_weeks_{lc.key}"))
        hand = _strip(_raw(gsf.ROOT / "common/script_values/sr_fleet_display_values.txt"))
        for n in range(1, gsf.SLOTS + 1):
            self.assertIn(f"value = var:sr_fl_{n}_arrive subtract = sr_fl_tick_now", _block(display, f"sr_disp_fl_{n}_weeks_left"))
        for lc in gsf.LOCATIONS:
            self.assertIn("subtract = sr_fl_tick_now", _block(display, f"sr_disp_loc_inbound_weeks_{lc.key}"))
        for name in ("sr_disp_earth_hostile_weeks", "sr_disp_earth_alert_weeks", "sr_disp_fl_alert_weeks"):
            self.assertIn("subtract = sr_fl_tick_now", _block(hand, name))


class CombatModelTest(unittest.TestCase):
    """The square law as the combat step applies it (§ 7.2), with the script's
    own k: each side loses k x the other side's fire a month."""

    @classmethod
    def setUpClass(cls):
        cls.k = _number(_raw(FLEET_VALUES), "sr_fleet_k")

    def _fight(self, a, b, fire=1.0, months=240):
        for _ in range(months):
            if a <= 0 or b <= 0:
                break
            a, b = max(0.0, a - self.k * b * fire), max(0.0, b - self.k * a * fire)
        return a, b

    def test_concentration_pays(self):
        a, b = self._fight(100.0, 50.0)
        self.assertEqual(b, 0.0)
        # The continuous law gives sqrt(100^2 - 50^2) = 86.6; monthly steps a few points less.
        self.assertAlmostEqual(a, math.sqrt(100 ** 2 - 50 ** 2), delta=5)

    def test_equal_fleets_destroy_each_other(self):
        minimum = _number(_raw(FLEET_VALUES), "sr_fl_minimum_strength")
        a, b = self._fight(100.0, 100.0)
        self.assertLess(max(a, b), minimum)

    def test_the_losses_formula_is_k_times_strength_times_fire_per_point(self):
        values = _strip(_raw(gsf.ROOT / gsf.VALUES_OUT)) + _strip(_raw(FLEET_VALUES))
        self.assertIn("sr_fleet_k", values)
        combat = _strip(_raw(COMBAT_EFFECTS))
        self.assertIn("multiply = sr_fleet_k", combat)


class CivilWarTest(unittest.TestCase):
    def test_the_winner_joins_the_fleet_powers_at_once(self):
        repair = _block(_strip(_raw(SPACE_RACE_EFFECTS)), "sr_repair_after_civil_war")
        self.assertRegex(repair, r"limit = \{ sr_fleet_power = yes \}\s*sr_fl_join_powers = yes")

    def test_the_winner_keeps_the_old_government_s_occupations(self):
        repoint = _block(_strip(_raw(gss.ROOT / gss.EFFECTS_OUT)), "sr_sites_repoint_loser")
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertIn(f"set_global_variable = {{ name = sr_site_occupier_{site.key} value = ROOT }}", repoint)

    def test_the_winner_keeps_the_interdiction_records(self):
        """Variable lists don't pass to a revolution's winner: the casus belli
        list is carried over, and other powers' records that name the old
        government are repointed (6c)."""
        repair = _block(_strip(_raw(SPACE_RACE_EFFECTS)), "sr_repair_after_civil_war")
        self.assertIn("sr_icpt_repair_after_civil_war = yes", repair)
        body = _block(_strip(_raw(COMBAT_EFFECTS)), "sr_icpt_repair_after_civil_war")
        self.assertIn("exists = scope:te_cw_loser", body)
        self.assertIn("add_to_variable_list = { name = sr_interdiction_targets target = scope:sr_icpt_carried }", body)
        self.assertIn("add_to_variable_list = { name = sr_interdiction_targets target = ROOT }", body)
        self.assertIn("sr_fl_each_slot = { DO = icpt_repoint }", body)
        self.assertIn("set_variable = { name = sr_fl_$N$_icpt value = ROOT }",
                      _block(_strip(_raw(COMBAT_EFFECTS)), "sr_fl_icpt_repoint_at"))

    def test_a_release_clears_every_slice_6_record(self):
        effects = _strip(_raw(gss.ROOT / gss.EFFECTS_OUT))
        for site in gss.SITES:
            release = gss.RELEASE.body_in(effects, site.key)
            for name in gss.slice6_vars(site):
                with self.subTest(site=site.key, var=name):
                    self.assertIn(name, release)


class InterdictionTest(unittest.TestCase):
    """6c (design § 12; owner, 2026-10-26): an explicit Interdict posture against
    one country at peace with us and not our ally, its price once per fleet and
    target, and a blockade that only it or an enemy standing off can make."""

    @classmethod
    def setUpClass(cls):
        cls.triggers = _strip(_raw(FLEET_TRIGGERS))
        cls.combat = _strip(_raw(COMBAT_EFFECTS))
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.gen_triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))

    def test_only_a_country_at_peace_and_not_an_ally_may_be_interdicted(self):
        body = _block(self.triggers, "sr_site_interdict_target")
        for line in ("NOT = { has_global_variable = sr_site_free_$KEY$ }",
                     "NOT = { has_global_variable = sr_site_occupier_$KEY$ }",
                     "NOT = { has_global_variable = sr_site_ruined_$KEY$ }",
                     "NOT = { this = scope:sr_icpt_by }",
                     "NOT = { has_war_with = scope:sr_icpt_by }",
                     "NOT = { has_treaty_alliance_with = { TARGET = scope:sr_icpt_by } }",
                     "NOT = { has_treaty_defensive_pact_with = { TARGET = scope:sr_icpt_by } }"):
            with self.subTest(line=line):
                self.assertIn(line, body)

    def test_interdict_fights_as_standing_off(self):
        # The siege's gather counts it standing off (its losses are only a
        # closing-in fleet's since the 2026-11-25 design § 2.6).
        for name in ("sr_fl_gather_at",):
            with self.subTest(helper=name):
                self.assertRegex(_block(self.combat, name),
                                 r"limit = \{ local_var:sr_cb_p = 4 \}[^}]*\}?\s*"
                                 r"(?:sr_fl_check_icpt_at = \{ N = \$N\$ \}\s*)?"
                                 r"set_local_variable = \{ name = sr_cb_p value = 2 \}")

    def test_the_price_is_charged_once_per_fleet_and_target(self):
        self.assertIn("sr_cb_charge_icpt_target = { N = $N$ }", _block(self.combat, "sr_cb_charge_interdict"))
        body = _block(self.combat, "sr_cb_charge_icpt_target")
        self.assertIn("NOT = { var:sr_fl_$N$_icpt = scope:sr_icpt_target }", body)
        self.assertIn("set_variable = { name = sr_fl_$N$_icpt value = scope:sr_icpt_target }", body)
        self.assertIn("change_infamy = sr_interdiction_infamy", body)
        self.assertIn("un_dossier_record = { RECORD = space POINTS = sr_interdiction_dossier }", body)
        self.assertIn("set_variable = { name = sr_interdiction_recent value = yes days = 1825 }", body)
        self.assertIn("trigger_event = { id = space_race_events.105 days = 1 }", body)
        values = _raw(FLEET_VALUES)
        self.assertEqual(_number(values, "sr_interdiction_infamy"), 5)
        self.assertEqual(_number(values, "sr_interdiction_dossier"), 10)

    def test_the_monthly_check_acts_once_after_its_chain(self):
        """A world's check only says what to do (sr_icpt_check), so the acting is
        written once a slot and not once a world."""
        chain = re.sub(r"\s+", " ", _block(self.generated, "sr_fl_check_icpt_at")).strip()
        self.assertTrue(chain.startswith("set_local_variable = { name = sr_icpt_check value = 0 }"))
        self.assertTrue(chain.endswith("if = { limit = { local_var:sr_icpt_check = 1 } sr_fl_end_icpt = { N = $N$ } } "
                                       "else_if = { limit = { local_var:sr_icpt_check = 2 } "
                                       "sr_cb_charge_icpt_target = { N = $N$ } }"))
        check = re.sub(r"\s+", " ", _block(self.combat, "sr_cb_check_icpt"))
        self.assertIn("set_local_variable = { name = sr_icpt_check value = 1 } } else = { "
                      "set_local_variable = { name = sr_icpt_check value = 2 } "
                      "global_var:sr_site_holder_$KEY$ ?= { save_scope_as = sr_icpt_target } }", check)

    def test_the_lists_hold_only_interdicting_slots_at_their_own_location(self):
        body = _block(self.generated, "sr_icpt_rebuild")
        for lc in gsf.LOCATIONS[1:]:
            with self.subTest(loc=lc.key):
                self.assertIn(f"clear_variable_list = sr_icpt_{lc.key}", body)
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertIn(f"limit = {{ has_variable = sr_fl_{n}_loc has_variable = sr_fl_{n}_target "
                              f"sr_fl_{n}_posture_value = 4 }}", body)
        for site in gss.SITES:
            with self.subTest(site=site.key):
                note = f"sr_icpt_note = {{ KEY = {site.key} LOC = {gss.fleet_location(site)} }}"
                if gss.fleet_location(site) == "earth":
                    # no interdiction at Earth (lunar colonization § 8.3): posture 4 can't
                    # exist there, and no sr_icpt_earth list is built
                    self.assertNotIn(note, body)
                    continue
                self.assertIn(f"var:sr_fl_1_loc = {gsf.CODE[gss.fleet_location(site)]} var:sr_fl_1_target = {site.index} }}\n"
                              f"\t\t\t{note}", body)
        # Rebuilt with the location records, on each order and when one ends.
        self.assertIn("sr_icpt_rebuild = yes", _block(_strip(_raw(FLEET_EFFECTS)), "sr_loc_rebuild"))
        self.assertIn("sr_icpt_rebuild = yes", _block(self.combat, "sr_fl_end_icpt"))
        self.assertIn("sr_icpt_rebuild = yes", _block(self.generated, "sr_fl_set_target_at"))
        self.assertIn("sr_icpt_rebuild = yes", _block(self.combat, "sr_fl_set_posture_at"))

    def test_a_blockade_needs_an_enemy_or_an_interdiction_and_no_holder_fleet(self):
        body = _block(self.combat, "sr_site_blockade_step")
        self.assertIn("NOT = { sr_cb_holds_orbit = yes }", body)
        self.assertRegex(body, r"OR = \{\s*has_war_with = prev\s*sr_icpt_interdicts_at = \{ LOC = \$LOC\$ \}\s*\}")
        for lc in gsf.LOCATIONS[1:]:
            for site in gsf.worlds_at(lc.key):
                with self.subTest(site=site.key):
                    self.assertIn(f"sr_site_blockade_step = {{ KEY = {site.key} LOC = {lc.key} }}",
                                  _block(self.generated, f"sr_cb_worlds_after_{lc.key}"))

    def test_a_departure_ends_the_interdiction(self):
        self.assertIn("remove_variable = sr_fl_$N$_icpt", _block(_strip(_raw(FLEET_EFFECTS)), "sr_fl_dispatch"))
        self.assertIn("icpt", gsf.SLOT_VARS)

    def test_the_ai_never_interdicts(self):
        """No AI order sets Interdict: only the posture buttons and the console
        do, and the AI calls neither (design § 14)."""
        texts = {"hand": self.combat + _strip(_raw(FLEET_EFFECTS)), "generated": self.generated}
        for label, text in texts.items():
            with self.subTest(file=label):
                setters = [m.start() for m in re.finditer(r"_posture value = 4 \}", text)]
                owners = {re.findall(r"(?m)^(\w+) = \{", text[:i])[-1] for i in setters}
                self.assertLessEqual(owners, {"sr_fl_set_posture_at", "sr_fl_debug_icpt_at"})
        ai = ""
        for text in (self.generated, self.combat, _strip(_raw(FLEET_EFFECTS))):
            names = re.findall(r"(?m)^(sr_fl_ai_\w+) = \{", text)
            self.assertTrue(names)
            ai += "".join(_block(text, name) for name in names)
        self.assertNotIn("set_posture", ai)
        # The defence reads who interdicts us (sr_icpt_interdicts_at), never sets it.
        self.assertNotIn("interdict", ai.replace("sr_icpt_interdicts_at", ""))

    def test_cede_colony_costs_no_infamy_against_an_interdictor(self):
        wargoal = _block("x = {" + _strip(_raw(CEDE_COLONY)).split("wargoal = {", 1)[1], "x")
        infamy = _block("x = {" + wargoal.split("infamy = {", 1)[1], "x")
        self.assertRegex(infamy, r"scope:target_country \?= \{ sr_interdicted_recently = \{ TARGET = root \} \}"
                                 r"\s*\}\s*multiply = \{\s*desc = \"INFAMY_SR_INTERDICTOR\"\s*value = 0")
        recently = _block(self.triggers, "sr_interdicted_recently")
        self.assertIn("has_variable = sr_interdiction_recent", recently)
        self.assertIn("is_target_in_variable_list = { name = sr_interdiction_targets target = $TARGET$ }", recently)

    def test_the_target_is_told(self):
        event = _block(_strip(_raw(SPACE_RACE_EVENTS)), "space_race_events.105")
        self.assertIn("trigger = { has_variable = sr_icpt_alert_loc }", event)
        self.assertIn("event_image", event)
        self.assertIn("remove_variable = sr_icpt_alert_loc", event)


class AiOffenceTest(unittest.TestCase):
    """6c (design § 14): the AI attacks at war, through the checks a player's
    orders pass, never destroying, never taking a free colony, never
    interdicting; an interdiction of its colonies is a threat it answers."""

    @classmethod
    def setUpClass(cls):
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.gen_triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        cls.combat = _strip(_raw(COMBAT_EFFECTS))
        cls.triggers = _strip(_raw(FLEET_TRIGGERS))

    def test_it_attacks_only_at_war_after_the_defence(self):
        # At war: the lunar step at Earth (lunar colonization § 8.4), then the
        # dispatch, then each slot's assault.
        self.assertRegex(_block(self.combat, "sr_fl_ai_attack"),
                         r"limit = \{ is_at_war = yes sr_sc_operational = yes \}\s*sr_fl_ai_lunar_assault = yes\s*sr_fl_ai_attack_all = yes\s*"
                         r"sr_fl_each_slot = \{ DO = ai_assault \}")
        review = _block(_strip(_raw(FLEET_EFFECTS)), "sr_fl_ai_review")
        self.assertLess(review.index("sr_fl_ai_defend = yes"), review.index("sr_fl_ai_attack = yes"))

    def test_every_attack_order_passes_a_player_s_checks_and_can_come_home(self):
        attack = _block(self.generated, "sr_fl_ai_attack_all")
        for lc in gsf.LOCATIONS[1:]:
            for n in range(1, gsf.SLOTS + 1):
                with self.subTest(loc=lc.key, slot=n):
                    self.assertIn(f"sr_fl_{n}_ai_free = yes sr_fl_{n}_ai_attacks_{lc.key} = yes", attack)
                    body = _block(self.gen_triggers, f"sr_fl_{n}_ai_attacks_{lc.key}")
                    for line in (f"sr_fl_{n}_docked = yes", f"sr_fl_{n}_may_depart_{lc.key} = yes",
                                 f"sr_fl_{n}_leg_quarters_{lc.key} <= sr_fl_ai_attack_quarters",
                                 f"sr_loc_port_{lc.key} = yes",
                                 f"sr_fl_{n}_dv_value >= {{ value = sr_fl_{n}_leg_dv_{lc.key} add = sr_fl_{n}_return_dv_{lc.key} }}",
                                 f"sr_fl_{n}_strength >= {{ value = sr_loc_ai_enemy_force_{lc.key} multiply = sr_fl_ai_attack_margin }}"):
                        self.assertIn(line, body)
        # One order a month at most.
        self.assertEqual(attack.count("set_local_variable = { name = sr_fl_ai_sent value = 1 }"),
                         (len(gsf.LOCATIONS) - 1) * gsf.SLOTS)
        self.assertEqual(attack.count("limit = { local_var:sr_fl_ai_sent = 0 "), len(gsf.LOCATIONS) - 1)
        values = _raw(FLEET_VALUES)
        self.assertEqual(_number(values, "sr_fl_ai_attack_quarters"), 48)  # twelve months, four ticks a month
        self.assertEqual(_number(values, "sr_fl_ai_attack_margin"), 1.5)

    def test_it_never_destroys_or_takes_a_free_colony(self):
        target = _block(self.triggers, "sr_site_ai_attack_target")
        self.assertIn("sr_site_hostile_target = { KEY = $KEY$ }", target)
        self.assertIn("NOT = { has_global_variable = sr_site_free_$KEY$ }", target)
        assault = _block(self.generated, "sr_fl_ai_assault_at")
        self.assertIn("remove_variable = sr_fl_$N$_destroy", assault)
        self.assertNotIn("set_variable = { name = sr_fl_$N$_destroy", assault)
        self.assertNotIn("sr_site_hostile_target", assault)
        for site in gss.SITES:
            with self.subTest(site=site.key):
                # A slot's assault skips Earth: the lunar worlds are the country-level
                # sr_fl_ai_lunar_assault's (lunar colonization § 8.4; LunarAtEarthTest)
                self.assertEqual(f"sr_site_ai_attack_target = {{ KEY = {site.key} }} sr_site_ai_worth_{site.key} > "
                                 "local_var:sr_ai_best" in assault, site.location != "earth")

    def test_it_closes_in_to_seize_only_with_the_marines_for_it(self):
        assault = _block(self.generated, "sr_fl_ai_assault_at")
        # its marines at the crewed share, against the need and the assault's toll
        # (space forces personnel design § 5.2)
        self.assertRegex(assault, r"limit = \{ sr_fl_\$N\$_marines_eff > local_var:sr_ai_need \}\s*"
                                  r"set_variable = \{ name = sr_fl_\$N\$_posture value = 3 \}")
        self.assertRegex(assault, r"else = \{\s*set_variable = \{ name = sr_fl_\$N\$_posture value = 2 \}")

    def test_an_interdiction_of_its_colonies_is_a_threat(self):
        for lc in gsf.LOCATIONS[1:]:
            with self.subTest(loc=lc.key):
                body = _block(self.gen_triggers, f"sr_fl_ai_threatened_{lc.key}")
                self.assertIn("save_temporary_scope_as = sr_icpt_victim", body)
                self.assertIn(f"sr_icpt_interdicts_at = {{ LOC = {lc.key} }}", body)

    def test_a_fleet_attacking_and_holding_its_own_stays(self):
        home = _block(self.generated, "sr_fl_ai_home_at")
        for lc in gsf.LOCATIONS[1:]:
            with self.subTest(loc=lc.key):
                self.assertIn(f"NOT = {{ AND = {{ sr_loc_ai_target_{lc.key} = yes sr_fl_ai_holds_{lc.key} = yes }} }}", home)


class GroundReserveTest(unittest.TestCase):
    """6d (design § 15): Space Command builds into a reserve on the ground, which
    goes up together, by Launch at any time or by itself while no hostile fleet
    is at Earth; a blockade can't stop a Launch, an occupied launch site can."""

    @classmethod
    def setUpClass(cls):
        cls.fleet = _strip(_raw(FLEET_EFFECTS))
        cls.earth = _strip(_raw(EARTH_EFFECTS))
        cls.triggers = _strip(_raw(FLEET_TRIGGERS))
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.values = _strip(_raw(gsf.ROOT / gsf.VALUES_OUT))

    def test_construction_joins_the_reserve(self):
        month = _block(self.fleet, "sr_sc_month")
        self.assertRegex(month, r"limit = \{ local_var:sr_sc_points > 0 \}\s*sr_reserve_build = yes")
        # Auto runs from the fleets' month now (space forces personnel design § 4).
        self.assertNotIn("sr_reserve_auto_step", month)
        self.assertIn("sr_reserve_auto_step = yes", _block(self.fleet, "sr_fl_country_month"))
        self.assertNotIn("sr_fl_find_home", month)
        build = _block(self.generated, "sr_reserve_build")
        for role in gsf.ROLES:
            with self.subTest(role=role.key):
                self.assertIn(f"multiply = sr_sc_mix_share_{role.key}", build)
                # Twice since 2026-11-25: for its order, then for its share of the mix (OrdersTest).
                self.assertEqual(build.count(f"change_variable = {{ name = sr_reserve_{role.key} add = local_var:sr_sc_share }}"), 2)
        total = _block(self.values, "sr_reserve_total")
        self.assertEqual(len(re.findall(r"add = sr_reserve_\w+_value", total)), len(gsf.ROLES))

    def test_a_launch_takes_what_the_personnel_crew(self):
        # Space forces personnel design § 4, in whole hulls since 2026-12-05: the
        # hulls the room crews, shared by the roles' whole hulls and rounded down,
        # then the room left role by role, all read before anything moves; the
        # rest, and a hull still being built, stay on the ground (WholeHullsTest
        # runs it).
        body = _block(self.generated, "sr_fl_reserve_in_at")
        self.assertTrue(body.lstrip().startswith("set_local_variable = { name = sr_rs_left value = sr_reserve_launch_hulls }"))
        first_move = body.index("sr_fl_add_role")
        for role in gsf.ROLES:
            with self.subTest(role=role.key):
                take = f"local_var:sr_rs_take_{role.key}"
                self.assertIn(f"set_local_variable = {{ name = sr_rs_take_{role.key} value = {{ value = sr_reserve_{role.key}_hulls "
                              "multiply = local_var:sr_rs_share floor = yes } }", body)
                self.assertLess(body.index(f"name = sr_rs_take_{role.key} add = local_var:sr_rs_more"), first_move)
                self.assertIn(f"sr_fl_add_role = {{ N = $N$ ROLE = {role.key} AMOUNT = {take} }}", body)
                self.assertIn(f"change_variable = {{ name = sr_reserve_{role.key} subtract = {take} }}", body)
                self.assertIn(f"var:sr_reserve_{role.key} <= 0.0001 }} remove_variable = sr_reserve_{role.key}", body)
                self.assertIn(f"sr_reserve_{role.key}_hulls = {{ value = sr_reserve_{role.key}_value add = 0.001 floor = yes }}",
                              self.values)
        self.assertIn("sr_fl_fill_at = { N = $N$ }", body)
        # A fleet that boards Last leaves its marines to the month's last turn (#2022).
        self.assertRegex(body, r"if = \{\s*limit = \{ NOT = \{ sr_fl_\$N\$_board_value = 2 \} \}\s*"
                               r"sr_fl_marines_refill_at = \{ N = \$N\$ \}\s*\}\s*$")
        # Every launch is gated on a crew for a whole hull.
        self.assertIn("sr_pers_can_crew_launch = yes", _block(self.earth, "sr_reserve_auto_step"))
        self.assertIn("sr_pers_can_crew_launch = yes", _block(self.earth, "sr_reserve_launch"))
        self.assertIn("sr_reserve_hulls >= 1", _block(self.earth, "sr_reserve_auto_step"))
        self.assertIn("sr_reserve_hulls >= 1", _block(self.triggers, "sr_reserve_may_launch"))

    def test_it_launches_itself_only_with_no_hostile_fleet_at_earth(self):
        auto = _block(self.earth, "sr_reserve_auto_step")
        for line in ("sr_reserve_auto_on = yes", "NOT = { sr_earth_hostile_present = yes }",
                     "NOT = { sr_launch_site_lost = yes }", "sr_fl_find_home = yes",
                     "sr_fl_by_local = { DO = reserve_in }"):
            with self.subTest(line=line):
                self.assertIn(line, auto)
        self.assertIn("NOT = { has_variable = sr_reserve_auto }", _block(self.triggers, "sr_reserve_auto_on"))

    def test_a_blockade_cannot_stop_a_launch(self):
        may = _block(self.triggers, "sr_reserve_may_launch")
        self.assertIn("NOT = { sr_launch_site_lost = yes }", may)
        self.assertNotIn("blockade", may)
        self.assertNotIn("sr_launches_barred", may)
        sgui = _block(_strip(_raw(SGUIS)), "sr_reserve_launch_sgui")
        self.assertIn("sr_reserve_may_launch = yes", sgui)
        self.assertIn("sr_reserve_launch = yes", sgui)

    def test_the_reserve_pays_upkeep_and_keeps_its_power_on_the_list(self):
        self.assertIn("add = sr_reserve_total", _block(_strip(_raw(FLEET_VALUES)), "sr_fleet_upkeep_units_value"))
        self.assertIn("sr_reserve_total > 0", _block(self.triggers, "sr_fleet_power"))

    def test_the_ai_launches_when_it_matches_the_enemy_at_earth(self):
        self.assertTrue(_block(self.fleet, "sr_fl_ai_review").strip().startswith("sr_fl_ai_reserve = yes"))
        ai = _block(self.earth, "sr_fl_ai_reserve")
        self.assertIn("sr_reserve_may_launch = yes", ai)
        self.assertIn("sr_fl_ai_reserve_matches = yes", ai)
        self.assertIn("sr_earth_reserve_and_ours >= sr_loc_ai_enemy_fleets_earth",
                      _block(self.triggers, "sr_fl_ai_reserve_matches"))
        self.assertIn("sr_loc_ai_enemy_fleets_earth = {", self.values)


class BatteryTest(unittest.TestCase):
    """6d (design § 15): ground-to-orbit batteries fire on hostile fleets at
    Earth, and Ground Lasers sweep the low debris pool in peace; both figures
    are state modifiers the script sums over the states the owner controls."""

    @classmethod
    def setUpClass(cls):
        cls.values = _strip(_raw(FLEET_VALUES))
        cls.methods = _strip(_raw(BATTERY_METHODS))
        cls.combat = _strip(_raw(COMBAT_EFFECTS))
        cls.earth = _strip(_raw(EARTH_EFFECTS))

    def test_the_building(self):
        building = _block(_strip(_raw(BATTERY)), "building_orbital_defense_battery")
        self.assertIn("sr_colonies_full_enabled = yes", _block("x = {" + building.split("potential = {", 1)[1], "x"))
        self.assertIn("space_militarization", _block("x = {" + building.split("unlocking_technologies = {", 1)[1], "x"))
        self.assertIn("owner ?= { sr_battery_may_build_government = yes }", building)
        self.assertIn("pmg_orbital_defense_battery", building)
        # One level a state (the owner, 2026-12-08): the engine's cap, set to 1 in base_values.
        self.assertIn("has_max_level = yes", building)
        base = _block(_strip(_raw(ROOT / "common/static_modifiers/extra_modifiers.txt")), "INJECT:base_values")
        self.assertRegex(base, r"\bstate_building_orbital_defense_battery_max_level_add = 1\b")
        self.assertIn("state_building_orbital_defense_battery_max_level_add = {",
                      _raw(ROOT / "common/modifier_type_definitions/mod_entity_modifier_types.txt"))

    def test_each_method_carries_its_figures_as_state_modifiers_only(self):
        expected = {"pm_orbital_battery_kinetic": {"state_orbital_battery_fire_add": 1.0},
                    "pm_orbital_battery_lasers": {"state_orbital_battery_fire_add": 2.0,
                                                  "state_orbital_debris_sweep_add": 0.01}}
        for pm, figures in expected.items():
            body = _block(self.methods, pm)
            state = _block("x = {" + body.split("state_modifiers = {", 1)[1], "x")
            with self.subTest(pm=pm):
                self.assertIn("workforce_scaled", state)
                self.assertEqual({k: float(v) for k, v in re.findall(r"(state_orbital_\w+) = ([\d.]+)", state)}, figures)
                building = _block("x = {" + body.split("building_modifiers = {", 1)[1], "x")
                self.assertNotIn("orbital_battery", building)
                self.assertNotIn("debris", building)
        self.assertIn("directed_energy_weapons", _block(self.methods, "pm_orbital_battery_lasers"))
        self.assertIn("goods_input_electricity_add", _block(self.methods, "pm_orbital_battery_lasers"))

    def test_each_method_defends_its_own_state_against_a_nuclear_strike_by_five_percent(self):
        # Owner, 2026-12-08: a modest local defence, 5%. The battery is one level a state, where the
        # military base's Missile Defense (0.02 / 0.03 a level) stacks with the base's levels. The
        # state modifier is the one nuclear_strike_success_chance subtracts, read off the struck state.
        for pm in ("pm_orbital_battery_kinetic", "pm_orbital_battery_lasers"):
            body = _block(self.methods, pm)
            state = _block("x = {" + body.split("state_modifiers = {", 1)[1], "x")
            building = _block("x = {" + body.split("building_modifiers = {", 1)[1].split("state_modifiers = {", 1)[0], "x")
            with self.subTest(pm=pm):
                self.assertEqual([float(v) for v in re.findall(r"state_nuclear_weapon_defense_chance_add = ([\d.]+)", state)], [0.05])
                self.assertIn("workforce_scaled", state)
                # One field, no building-scoped copy, which the game would list a second time.
                self.assertNotIn("nuclear_weapon_defense", building)
        strike = _strip(_raw(ROOT / "common/script_values/extra_script_values.txt"))
        self.assertRegex(_block(strike, "nuclear_strike_success_chance"),
                         r"scope:target_state = \{\s*subtract = modifier:state_nuclear_weapon_defense_chance_add\s*\}")

    def test_the_types_are_script_only_with_their_decimals(self):
        types = _strip(_raw(MODIFIER_TYPES))
        for name, decimals in (("state_orbital_battery_fire_add", 1), ("state_orbital_debris_sweep_add", 2)):
            body = _block(types, name)
            with self.subTest(type=name):
                self.assertIn("script_only = yes", body)
                self.assertIn(f"decimals = {decimals}", body)

    def test_fire_and_sweep_count_only_states_held_by_their_owner(self):
        for name, mod in (("sr_battery_fire", "state_orbital_battery_fire_add"),
                          ("sr_battery_fire_kinetic", "state_orbital_battery_fire_add"),
                          ("sr_battery_sweep", "state_orbital_debris_sweep_add")):
            body = _block(self.values, name)
            with self.subTest(value=name):
                self.assertRegex(body, r"every_scope_state = \{\s*limit = \{\s*sr_state_held_by_owner = yes")
                self.assertIn(f"add = modifier:{mod}", body)
        self.assertRegex(_block(self.values, "sr_battery_sweep"), r"limit = \{ is_at_war = no \}")
        # Nothing else reads the two types.
        for path in (FLEET_EFFECTS, COMBAT_EFFECTS, EARTH_EFFECTS, FLEET_TRIGGERS, gsf.ROOT / gsf.VALUES_OUT):
            with self.subTest(file=path.name):
                self.assertNotIn("modifier:state_orbital", _strip(_raw(path)))

    def test_batteries_fire_in_the_earth_battle_and_take_no_losses(self):
        """Once a tick, before the battle at Earth (2026-11-25 design § 2.5): a
        quarter of a month's fire, shared by strength among the fleets of every
        power at war with the owner; no fleet of theirs, so nothing to lose."""
        run = _block(self.combat, "sr_battle_run")
        self.assertRegex(run, r"limit = \{ local_var:sr_cb_code = 1 \}\s*every_in_global_list = \{\s*"
                              r"variable = sr_fleet_powers\s*limit = \{\s*is_country_alive = yes\s*sr_has_battery = yes\s*\}\s*"
                              r"sr_bt_battery_fire = yes")
        self.assertLess(run.index("sr_bt_battery_fire = yes"), run.index("sr_bt_step = yes"))
        fire = _block(self.combat, "sr_bt_battery_fire")
        self.assertRegex(fire, r"value = local_var:sr_bt_bf\s*multiply = sr_fleet_k\s*multiply = sr_battery_tick_share\s*"
                               r"divide = local_var:sr_bt_targets")
        self.assertIn("add = { value = sr_battery_fire_kinetic multiply = sr_battery_tick_share }", fire)
        self.assertNotIn("sr_fl_bs_bt_in", fire)
        self.assertNotIn("sr_cb_battery_gather", self.combat)
        self.assertNotIn("sr_cb_battery_gather", _block(self.combat, "sr_combat_at"))
        self.assertIn("te_debris_add = { LOW = local_var:sr_cb_debris_low HIGH = 0 }", run)
        self.assertEqual(_number(_raw(FLEET_VALUES), "sr_battery_debris_low"), 0.02)
        self.assertEqual(_number(_raw(FLEET_VALUES), "sr_battery_tick_share"), 0.25)

    def test_the_sweep_takes_from_the_low_pool_alone_after_removal(self):
        monthly = _block(_strip(_raw(DEBRIS_EFFECTS)), "te_debris_global_monthly")
        self.assertLess(monthly.index("te_debris_removal_month"), monthly.index("sr_battery_sweep_step = yes"))
        self.assertLess(monthly.index("sr_battery_sweep_step = yes"), monthly.index("te_debris_clamp_pools = yes"))
        step = _block(self.earth, "sr_battery_sweep_step")
        self.assertIn("name = orbital_debris_low", step)
        self.assertNotRegex(step, r"name = orbital_debris_high\b")
        self.assertIn("every_in_global_list = {\n\t\t\tvariable = sr_fleet_powers", step)
        self.assertNotIn("every_country", step)
        self.assertIn("sr_has_battery = yes", _block(_strip(_raw(FLEET_TRIGGERS)), "sr_fleet_power"))


class EarthBlockadeTest(unittest.TestCase):
    """6d (design §§ 5.1, 15): a fleet at war with us at Earth and none of ours
    there, or an occupied launch site, stops every launch; Launch from the
    reserve reads only the occupation half, and so does fabrication."""

    @classmethod
    def setUpClass(cls):
        cls.triggers = _strip(_raw(FLEET_TRIGGERS))
        cls.gen_triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))

    def test_the_tests_are_full_colonies_only(self):
        for name in ("sr_earth_blockaded", "sr_launch_site_lost"):
            with self.subTest(trigger=name):
                self.assertIn("sr_colonies_full_enabled = yes", _block(self.triggers, name))
        barred = _block(self.triggers, "sr_launches_barred")
        self.assertIn("sr_earth_blockaded = yes", barred)
        self.assertIn("sr_launch_site_lost = yes", barred)
        blockaded = _block(self.triggers, "sr_earth_blockaded")
        self.assertIn("NOT = { has_variable = sr_fl_at_earth }", blockaded)
        self.assertIn("sr_earth_hostile_present = yes", blockaded)
        lost = _block(self.triggers, "sr_launch_site_lost")
        self.assertIn("any_scope_state = { exists = b:building_space_program }", lost)
        self.assertRegex(lost, r"NOT = \{\s*any_scope_state = \{\s*exists = b:building_space_program\s*"
                               r"sr_state_held_by_owner = yes")
        self.assertNotIn("scope_building", lost)

    def test_every_departure_reads_the_one_test(self):
        launch = _block(_strip(_raw(COLONY_FLEET_EFFECTS)), "sr_cf_launch_month")
        # after an old save's colony ships are converted (the review of colony
        # ships § 14) and the AI drops By Hand, which it never uses (Stage 3, § 5)
        self.assertRegex(launch, r"^\s*if = \{\s*limit = \{ sr_colonies_full_enabled = yes \}\s*"
                                 r"sr_fl_cf_points_migrate = yes\s*\}\s*"
                                 r"if = \{\s*limit = \{\s*is_ai = yes\s*has_variable = sr_cf_by_hand\s*\}\s*"
                                 r"remove_variable = sr_cf_by_hand\s*\}\s*"
                                 r"if = \{\s*limit = \{ sr_launches_barred = yes \}\s*sr_launch_note_held = yes")
        step = _block(_strip(_raw(MODULE_EFFECTS)), "sr_ms_step_slot")
        self.assertRegex(step, r"limit = \{ NOT = \{ sr_launches_barred = yes \} \}\s*sr_ms_departure_by_index = yes")
        self.assertEqual(step.count("sr_ms_departure_by_index"), 1)
        emig = _block(_strip(_raw(POPULATION_EFFECTS)), "sr_emig_month")
        self.assertIn("NOT = { sr_launches_barred = yes }", _block("x = {" + emig.split("limit = {", 1)[1], "x"))
        for n in range(1, gsf.SLOTS + 1):
            for lc in gsf.LOCATIONS[1:]:
                with self.subTest(slot=n, loc=lc.key):
                    self.assertIn(f"NOT = {{ AND = {{ var:sr_fl_{n}_loc = 1 sr_launches_barred = yes }} }}",
                                  _block(self.gen_triggers, f"sr_fl_{n}_may_depart_{lc.key}"))

    def test_fabrication_and_the_reserve_read_only_the_occupation(self):
        month = _block(_strip(_raw(MODULE_EFFECTS)), "sr_mod_month")
        self.assertEqual(month.count("NOT = { sr_launch_site_lost = yes }"), 2)
        self.assertNotIn("sr_launches_barred", month)
        for name in ("sr_reserve_may_launch",):
            self.assertNotIn("sr_launches_barred", _block(self.triggers, name))

    def test_no_contact_while_earth_is_blockaded(self):
        arrival = _block(self.generated, "sr_fl_arrival_contact_at")
        self.assertTrue(arrival.strip().startswith("if = {\n\t\tlimit = { NOT = { sr_earth_blockaded = yes } }"))
        sites = _strip(_raw(gss.ROOT / gss.EFFECTS_OUT))
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertRegex(gss.INSTALL.body_in(sites, site.key),
                                 r"limit = \{ NOT = \{ sr_earth_blockaded = yes \} \}\s*"
                                 rf"set_global_variable = \{{ name = sr_site_contact_{site.key} ")

    def test_players_are_told(self):
        on = _strip(_raw(ON_ACTIONS))
        self.assertRegex(on, r"is_player = yes\s*sr_colonies_full_enabled = yes[^}]*\{[^}]*\}[^}]*\}\s*sr_earth_notice_step = yes")
        step = _block(_strip(_raw(EARTH_EFFECTS)), "sr_earth_notice_step")
        self.assertIn("trigger_event = { id = space_race_events.106 days = 1 }", step)
        self.assertEqual(step.count("trigger_event = { id = space_race_events.108 days = 1 }"), 2)
        events = _strip(_raw(SPACE_RACE_EVENTS))
        for event, var in (("space_race_events.106", "sr_earth_blockade_by"), ("space_race_events.108", "sr_launch_site_kind")):
            body = _block(events, event)
            with self.subTest(event=event):
                self.assertIn("event_image", body)
                self.assertIn(f"trigger = {{ has_variable = {var} }}", body)
                self.assertIn(f"remove_variable = {var}", body)


class OrbitalSuperiorityTest(unittest.TestCase):
    """6d (design § 15): at war, holding Earth orbit gives +10% offense and +5%
    defense at the margin our fleets there hold, from one refresh site."""

    def test_the_modifier(self):
        body = _block(_strip(_raw(STATIC)), "sr_orbital_superiority")
        self.assertIn("unit_offense_mult = 0.1", body)
        self.assertIn("unit_defense_mult = 0.05", body)

    def test_the_margin(self):
        margin = _block(_strip(_raw(FLEET_VALUES)), "sr_orbital_superiority_margin")
        for line in ("limit = { has_variable = sr_fl_at_earth }", "value = sr_fl_at_earth_ready",
                     "subtract = sr_loc_ai_enemy_fleets_earth", "min = sr_orbital_superiority_floor",
                     "max = 1", "min = 0"):
            with self.subTest(line=line):
                self.assertIn(line, margin)
        self.assertEqual(_number(_raw(FLEET_VALUES), "sr_orbital_superiority_floor"), 10)

    def test_one_refresh_site_removed_first_at_war_only(self):
        texts = {path.name: _strip(_raw(path)) for path in (FLEET_EFFECTS, COMBAT_EFFECTS, EARTH_EFFECTS, ON_ACTIONS)}
        adds = [name for name, text in texts.items() if "add_modifier = { name = sr_orbital_superiority" in text]
        self.assertEqual(adds, [EARTH_EFFECTS.name])
        refresh = _block(texts[EARTH_EFFECTS.name], "sr_orbital_superiority_refresh")
        self.assertLess(refresh.index("remove_modifier = sr_orbital_superiority"), refresh.index("add_modifier"))
        self.assertIn("is_at_war = yes", refresh)
        self.assertIn("multiplier = sr_orbital_superiority_margin", refresh)
        self.assertEqual(texts[FLEET_EFFECTS.name].count("sr_orbital_superiority_refresh = yes"), 1)
        # A country off the fleet powers list loses it.
        self.assertRegex(texts[ON_ACTIONS.name], r"sr_fl_country_month = yes\s*\}\s*else_if = \{\s*"
                                                 r"limit = \{ has_modifier = sr_orbital_superiority \}\s*"
                                                 r"remove_modifier = sr_orbital_superiority")


class EarthOrbitAiAndConsoleTest(unittest.TestCase):
    """6d (design § 14, § 18): the AI's batteries, and the console's options."""

    def test_the_ai_builds_batteries_only_at_war_with_a_fleet_power(self):
        triggers = _strip(_raw(FLEET_TRIGGERS))
        may = _block(triggers, "sr_battery_may_build_government")
        self.assertIn("is_ai = no", may)
        self.assertIn("sr_battery_ai_wants = yes", may)
        self.assertIn("sr_battery_queued_levels < sr_battery_ai_max_levels", may)
        wants = _block(triggers, "sr_battery_ai_wants")
        self.assertIn("is_at_war = yes", wants)
        self.assertIn("has_war_with = prev", wants)
        self.assertIn("sr_fl_has_any = yes", wants)
        self.assertEqual(_number(_raw(FLEET_VALUES), "sr_battery_ai_max_levels"), 5)

    def test_the_ai_runs_lasers_at_war_or_from_cluttered(self):
        self.assertIn("sr_fl_ai_batteries = yes", _block(_strip(_raw(FLEET_EFFECTS)), "sr_fl_ai_review"))
        ai = _block(_strip(_raw(EARTH_EFFECTS)), "sr_fl_ai_batteries")
        self.assertIn("has_technology_researched = directed_energy_weapons", ai)
        self.assertRegex(ai, r"OR = \{\s*is_at_war = yes\s*te_debris_index >= te_debris_tier_cluttered\s*\}")
        self.assertRegex(ai, r"te_debris_tier_cluttered\s*\}\s*\}\s*sr_fl_ai_batteries_onto = \{ PM = pm_orbital_battery_lasers \}"
                             r"\s*\}\s*else = \{\s*sr_fl_ai_batteries_onto = \{ PM = pm_orbital_battery_kinetic \}")
        # State by state: a call from the country would double the method of a battery already on it.
        onto = _block(_strip(_raw(EARTH_EFFECTS)), "sr_fl_ai_batteries_onto")
        self.assertRegex(onto, r"^\s*(?:\{\s*)?every_scope_state = \{")
        self.assertIn("NOT = { has_active_production_method = $PM$ }", onto)
        self.assertIn("te_activate_production_method = {", onto)

    def test_the_console_options(self):
        event = _block(_strip(_raw(DEBUG_EVENTS)), "te_debug_space_race.6")
        self.assertIn("sr_reserve_debug_fill = yes", event)
        self.assertIn("sr_earth_debug_blockade = yes", event)
        blockade = _block(_strip(_raw(EARTH_EFFECTS)), "sr_earth_debug_blockade")
        self.assertIn("has_war_with = root", blockade)
        self.assertIn("sr_fl_by_local = { DO = new_at_earth }", blockade)


class LunarAtEarthTest(unittest.TestCase):
    """Lunar colonization design § 8: the Moon's six worlds sit at Earth. A fleet
    there may close in on a hostile lunar world (everything else at Earth is
    stationed), a lunar world is blockaded while its holder's Earth is, nobody
    interdicts at Earth, the AI closes in from Earth while it holds orbit, and
    Orbital Superiority counts a closing-in fleet as at Earth."""

    EARTH_OVERRIDE = (r"limit = \{\s*local_var:sr_cb_code = 1\s*NOT = \{\s*AND = \{\s*local_var:sr_cb_p = 3\s*"
                      r"sr_fl_\$N\$_target_lunar = yes\s*\}\s*\}\s*\}\s*"
                      r"set_local_variable = \{ name = sr_cb_p value = 1 \}")

    @classmethod
    def setUpClass(cls):
        cls.combat = _strip(_raw(COMBAT_EFFECTS))
        cls.triggers = _strip(_raw(FLEET_TRIGGERS))
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.gen_triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        cls.display = _strip(_raw(gsf.ROOT / gsf.DISPLAY_OUT))
        cls.sites = _strip(_raw(gss.ROOT / gss.EFFECTS_OUT))
        cls.lunar = [w for w in gss.SITES if w.location == "earth"]

    def test_the_moon_is_at_earth(self):
        self.assertEqual([w.key for w in gsf.LUNAR], [w.key for w in self.lunar])
        self.assertEqual(len(self.lunar), 6)
        self.assertIn("earth", [lc.key for lc in gsf.CLOSE_IN_LOCATIONS])
        self.assertNotIn("earth", [lc.key for lc in gsf.INTERDICT_LOCATIONS])

    def test_a_lunar_target_is_exactly_a_lunar_world(self):
        for n in range(1, gsf.SLOTS + 1):
            body = _block(self.gen_triggers, f"sr_fl_{n}_target_lunar")
            with self.subTest(slot=n):
                self.assertIn(f"has_variable = sr_fl_{n}_target", body)
                self.assertEqual(sorted(int(i) for i in re.findall(rf"var:sr_fl_{n}_target = (\d+)", body)),
                                 sorted(w.index for w in self.lunar))
                self.assertEqual(_block(self.gen_triggers, f"sr_fl_{n}_at_earth").strip(),
                                 f"has_variable = sr_fl_{n}_loc var:sr_fl_{n}_loc = 1")

    def test_posture_3_survives_gathering_at_earth_only_for_a_lunar_target(self):
        gather = _block(self.combat, "sr_fl_gather_at")
        losses = _block(self.combat, "sr_fl_apply_losses_at")
        # The siege's losses are a closing-in fleet's alone, and at Earth only
        # one closing in on a lunar world (the gather's rule).
        self.assertRegex(losses, r"sr_fl_\$N\$_posture_value = 3\s*OR = \{\s*NOT = \{ local_var:sr_cb_code = 1 \}\s*"
                                 r"sr_fl_\$N\$_target_lunar = yes")
        for name, body in (("gather", gather),):
            with self.subTest(helper=name):
                # Earth stations everything else; the same rule in both, so the
                # strength gathered closing in is the strength whose losses close in.
                self.assertRegex(body, self.EARTH_OVERRIDE)
                self.assertNotRegex(body, r"limit = \{ local_var:sr_cb_code = 1 \} set_local_variable = "
                                          r"\{ name = sr_cb_p value = 1 \}")
        # The override runs before the target check, and puts the stored posture
        # back to Station (no Stand off at Earth for the panel to show).
        override = re.search(self.EARTH_OVERRIDE, gather)
        self.assertLess(override.start(), gather.index("sr_fl_check_target_at = { N = $N$ }"))
        self.assertIn("set_variable = { name = sr_fl_$N$_posture value = 1 }", gather[override.end():
                                                                                     gather.index("sr_fl_check_target_at")])
        # A target no longer hostile stations a fleet at Earth, stands it off elsewhere.
        check = _block(self.combat, "sr_cb_check_target")
        self.assertRegex(check, r"limit = \{ sr_fl_\$N\$_at_earth = yes \}\s*"
                                r"set_variable = \{ name = sr_fl_\$N\$_posture value = 1 \}\s*\}\s*else = \{\s*"
                                r"set_variable = \{ name = sr_fl_\$N\$_posture value = 2 \}")

    def test_a_target_away_from_the_fleets_location_is_let_go(self):
        """#2430: #2422 split three locations, and a saved fleet closing in on (or interdicting) a world that moved
        kept its target from the wrong place. The monthly checks take each world's location code and let go of a
        target that is not at the slot's own."""
        generated = (ROOT / "common/scripted_effects/sr_fleets_generated.txt").read_text(encoding="utf-8-sig")
        codes = {lc.key: lc.code for lc in gsf.LOCATIONS}
        for site in gsf.gss.SITES:
            code = codes[gsf.gss.fleet_location(site)]
            for effect in ("sr_cb_check_target", "sr_cb_check_icpt"):
                with self.subTest(world=site.key, effect=effect):
                    self.assertIn(f"{effect} = {{ N = $N$ KEY = {site.key} LOC = {code} }}", generated)
        for effect, trigger in (("sr_cb_check_target", "sr_site_hostile_target"),
                                ("sr_cb_check_icpt", "sr_site_interdict_target")):
            body = re.sub(r"\s+", " ", _block(self.combat, effect))
            self.assertIn(f"limit = {{ OR = {{ NOT = {{ {trigger} = {{ KEY = $KEY$ }} }} "
                          "NOT = { var:sr_fl_$N$_loc = $LOC$ } } }", body)
        # the caller has tested that the slot has a location before either check runs
        gather = _block(self.combat, "sr_fl_gather_at")
        self.assertLess(gather.index("has_variable = sr_fl_$N$_loc"), gather.index("sr_fl_check_target_at"))

    def test_the_earth_posture_options(self):
        # The posture line is shown at Earth only while a lunar world there may be
        # closed in on (the buttons' Earth rules: test_earth_offers_station_and_close_in_only).
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                combat = _block(self.display, f"sr_disp_fl_{n}_combat")
                self.assertIn(f"else_if = {{ limit = {{ sr_fl_{n}_at_earth = yes sr_fl_{n}_has_hostile_world = yes }} value = 1 }}",
                              combat)
                hostile = _block(self.gen_triggers, f"sr_fl_{n}_has_hostile_world")
                earth_line = next(line for line in hostile.splitlines() if f"var:sr_fl_{n}_loc = 1 " in line)
                self.assertEqual(re.findall(r"sr_site_hostile_target = \{ KEY = (\w+) \}", earth_line),
                                 [w.key for w in self.lunar])
        # Close in's first target at Earth is a lunar world (the hostile step).
        hostile_step = _block(self.generated, "sr_fl_step_hostile_target_at")
        earth_case = _block("x = {" + hostile_step.split("limit = { var:sr_fl_$N$_loc = 1 }", 1)[1], "x")
        self.assertEqual(sorted(set(re.findall(r"sr_site_hostile_target = \{ KEY = (\w+) \}", earth_case))),
                         sorted(w.key for w in self.lunar))

    def test_earth_offers_station_and_close_in_only(self):
        """The posture buttons (UI pass design § 7) under Earth's own rules:
        never Stand off or Interdict there; Close in on a hostile world here,
        whose Earth arm is the lunar worlds (checked above)."""
        sgui = _block(_strip(_raw(SGUIS)), "sr_fleet_set_posture_sgui")
        valid = _block("x = {" + sgui.split("\n\tis_valid = {", 1)[1], "x")
        opener = r"(?m)^\t\ttrigger_if = \{\s*limit = \{\s*scope:pick = (\d)(\s*sr_fl_op_check = \{ TEST = at_earth \})?\s*\}"
        rules = {int(m.group(1)): _block("x = {" + valid[m.end():], "x") for m in re.finditer(opener, valid)}
        at_earth_only = {int(m.group(1)) for m in re.finditer(opener, valid) if m.group(2)}
        self.assertEqual(sorted(rules), [2, 3, 4])
        # Stand off's rule applies at Earth alone, where it fails
        self.assertEqual(at_earth_only, {2})
        self.assertIn("NOT = { sr_fl_op_check = { TEST = at_earth } }", rules[2])
        self.assertIn("NOT = { sr_fl_op_check = { TEST = at_earth } }", rules[4])
        self.assertIn("sr_fl_op_check = { TEST = has_interdict_world }", rules[4])
        self.assertIn("sr_fl_op_check = { TEST = has_hostile_world }", rules[3])
        self.assertNotIn("at_earth", rules[3])
        # Earth's own words for Station and Close in.
        effect = _block("x = {" + sgui.split("\n\teffect = {", 1)[1], "x")
        for p in (1, 3):
            with self.subTest(posture=p):
                self.assertRegex(effect, rf"limit = \{{ sr_fl_op_check = \{{ TEST = at_earth \}} \}}\s*"
                                         rf"custom_tooltip = sr_fl_set_posture_{p}_earth_tt")

    def test_no_interdiction_at_earth(self):
        """Owner, § 15.3: posture 4 is never offered at Earth, so no lunar world is interdicted."""
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertNotIn(f"var:sr_fl_{n}_loc = 1 ", _block(self.gen_triggers, f"sr_fl_{n}_has_interdict_world"))
        self.assertNotIn("var:sr_fl_$N$_loc = 1 }", _block(self.generated, "sr_fl_step_icpt_target_at"))
        rebuild = _block(self.generated, "sr_icpt_rebuild")
        self.assertNotIn("LOC = earth", rebuild)
        self.assertNotIn("sr_icpt_earth", rebuild)
        lunar_step = _block(self.combat, "sr_site_lunar_blockade_step")
        self.assertNotIn("sr_icpt_interdicts_at", lunar_step)
        self.assertNotIn("sr_site_interdicted_", lunar_step)
        self.assertNotIn("sr_icpt", _block(self.display, "sr_disp_loc_status_earth"))

    def test_nothing_reads_a_lunar_world_s_interdiction(self):
        """#1243: nothing sets sr_site_interdicted_<lunar key>, so any read of one is logged
        at load as never set. The Defense lists, the colony's status and its release skip it;
        every other world keeps it."""
        lunar = re.compile(r"sr_site_interdicted_(%s)\b" % "|".join(w.key for w in self.lunar))
        for path in sorted(p for d in ("common", "events", "gui") for p in (ROOT / d).rglob("*")
                           if p.suffix in (".txt", ".gui")):
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertIsNone(lunar.search(_strip(_raw(path))))
        for w in self.lunar:
            with self.subTest(site=w.key):
                self.assertNotIn("value = 4", _block(self.display, f"sr_disp_def_status_{w.key}"))
        others = [w for w in gss.SITES if w not in self.lunar]
        self.assertTrue(others)
        for w in others:
            with self.subTest(site=w.key):
                self.assertIn(f"has_global_variable = sr_site_interdicted_{w.key} }} value = 4",
                              _block(self.display, f"sr_disp_def_status_{w.key}"))
                self.assertIn(f"sr_site_interdicted_{w.key}", gss.RELEASE.body_in(self.sites, w.key))

    def test_a_lunar_world_is_blockaded_while_its_holder_s_earth_is(self):
        after = _block(self.generated, "sr_cb_worlds_after_earth")
        for w in self.lunar:
            with self.subTest(site=w.key):
                self.assertIn(f"sr_site_assault_step = {{ KEY = {w.key} INDEX = {w.index} SHARE = {w.key} }}", after)
                self.assertIn(f"sr_site_lunar_blockade_step = {{ KEY = {w.key} }}", after)
        # The generic step's stand-off test never holds at Earth, so it is not called there.
        self.assertNotIn("sr_site_blockade_step", after)
        self.assertIn("sr_cb_s2_value > 0", _block(self.combat, "sr_site_blockade_step"))
        step = _block(self.combat, "sr_site_lunar_blockade_step")
        self.assertRegex(step, r"NOT = \{ has_global_variable = sr_site_occupier_\$KEY\$ \}\s*"
                               r"global_var:sr_site_holder_\$KEY\$ \?= \{\s*is_country_alive = yes\s*sr_earth_blockaded = yes\s*\}")
        self.assertIn("set_global_variable = { name = sr_site_blockaded_$KEY$ value = yes }", step)
        self.assertIn("remove_global_variable = sr_site_blockaded_$KEY$", step)
        self.assertEqual(step.count("sr_sites_refresh_players = yes"), 2)
        # Earth's Locations row: a battle, our Earth blockaded, or theirs.
        status = _block(self.display, "sr_disp_loc_status_earth")
        self.assertEqual(re.findall(r"value = (\d) \}", status), ["1", "6", "7"])

    def test_the_ai_closes_in_from_earth_while_it_holds_orbit(self):
        attack = _block(self.combat, "sr_fl_ai_attack")
        self.assertLess(attack.index("sr_fl_ai_lunar_assault = yes"), attack.index("sr_fl_ai_attack_all = yes"))
        lunar = _block(self.generated, "sr_fl_ai_lunar_assault")
        # First the target: the enemy's lunar world of most people and modules,
        # never a free one, only with no enemy fleet at Earth at all (any
        # stationed one bars the seizure).
        gate = "limit = { NOT = { sr_earth_hostile_present = yes } }"
        guarded = _block("x = {" + lunar.split(gate, 1)[1], "x")
        for w in self.lunar:
            with self.subTest(site=w.key):
                self.assertIn(f"sr_site_ai_lunar_target = {{ KEY = {w.key} }} sr_site_ai_worth_{w.key} > local_var:sr_ai_best",
                              guarded)
                self.assertIn(f"set_local_variable = {{ name = sr_ai_need value = sr_site_assault_need_{w.key} }}", guarded)
        self.assertEqual(len(re.findall(r"sr_site_ai_lunar_target = \{ KEY = (\w+) \}", lunar)), len(self.lunar))
        self.assertIn("sr_cb_hs_value <= 0", _block(self.triggers, "sr_cb_seizes"))
        # Then the fleet: the strongest at Earth whose marines exceed that world's
        # garrison and militia, picked only once a target is.
        pick = _block("x = {" + lunar.split("limit = { local_var:sr_ai_tgt > 0 }", 1)[1], "x")
        self.assertLess(lunar.index(gate), lunar.index("limit = { local_var:sr_ai_tgt > 0 }"))
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                # a military fleet: colony fleets have orders of their own (colony ships design § 5)
                self.assertIn(f"limit = {{ sr_fl_{n}_at_earth = yes sr_fl_{n}_ai_military = yes "
                              f"sr_fl_{n}_marines_eff > local_var:sr_ai_need "
                              f"sr_fl_{n}_strength > local_var:sr_fl_best }}", pick)
                self.assertRegex(lunar, rf"limit = \{{ local_var:sr_fl_n = {n} \}}\s*"
                                        rf"set_variable = \{{ name = sr_fl_{n}_posture value = 3 \}}\s*"
                                        rf"set_variable = \{{ name = sr_fl_{n}_target value = local_var:sr_ai_tgt \}}")
                self.assertIn(f"remove_variable = sr_fl_{n}_destroy", lunar)
                # Every other fleet at Earth (all, with no target or no fleet with
                # the marines) stays stationed.
                self.assertRegex(lunar, rf"else = \{{\s*set_variable = \{{ name = sr_fl_{n}_posture value = 1 \}}")
        self.assertNotIn("_destroy value", lunar)
        self.assertNotIn("posture value = 2", lunar)
        target = _block(self.triggers, "sr_site_ai_lunar_target")
        self.assertIn("sr_site_ai_attack_target = { KEY = $KEY$ }", target)
        self.assertIn("global_var:sr_site_holder_$KEY$ ?= { sr_earth_blockaded = yes }", target)
        self.assertIn("global_var:sr_site_occupier_$KEY$ ?= { sr_earth_blockaded = yes }", target)
        # The offence's dispatch and the garrisons leave a fleet closing in at Earth where it is
        # (the garrisons: one departure a location away from Earth, and the Moon's landing).
        attack_all = _block(self.generated, "sr_fl_ai_attack_all")
        garrisons = _block(self.generated, "sr_fl_ai_send_garrisons")
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertEqual(attack_all.count(f"NOT = {{ sr_fl_{n}_closing_at_earth = yes }}"), len(gsf.LOCATIONS) - 1)
                self.assertEqual(garrisons.count(f"sr_fl_{n}_may_depart_"), len(gsf.LOCATIONS) - 1)
                self.assertEqual(garrisons.count(f"NOT = {{ sr_fl_{n}_closing_at_earth = yes }}"), len(gsf.LOCATIONS))
                self.assertEqual(_block(self.gen_triggers, f"sr_fl_{n}_closing_at_earth").strip(),
                                 f"sr_fl_{n}_at_earth = yes sr_fl_{n}_posture_value = 3")

    def test_a_free_colony_s_price_only_while_closing_in(self):
        """Review of #1237: the Target button of a stationed fleet (at Earth, a
        free lunar colony makes it show at peace) charges nothing; closing in
        charges once per target, and the hover's price line shows only then."""
        step = _block(self.generated, "sr_fl_step_hostile_target_at")
        found = _block("x = {" + step.split("limit = { local_var:sr_fl_next > 0 }", 1)[1], "x")
        self.assertIn("if = { limit = { sr_fl_$N$_posture_value = 3 } sr_fl_charge_free_at = { N = $N$ } }", found)
        self.assertEqual(step.count("sr_fl_charge_free_at"), 1)
        # Entering Close in charges after the posture is set (the hostile step's
        # own charge then finds it charged: sr_fl_<n>_charged holds the world).
        posture = _block(self.combat, "sr_fl_set_posture_at")
        branches = posture.split("set_variable = { name = sr_fl_$N$_posture value = 3 }")[1:]
        self.assertEqual(len(branches), 1)
        for branch in branches:
            self.assertIn("sr_fl_charge_free_at = { N = $N$ }", branch[:branch.index("else")])
        self.assertIn("NOT = { var:sr_fl_$N$_charged = $INDEX$ }", _block(self.combat, "sr_cb_charge_free"))
        custom = _strip(_raw(gsf.ROOT / gsf.CUSTOM_LOC_OUT))
        loc = _raw(ROOT / "localization/english/te_journal_entries_l_english.yml")
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                price = _block(custom, f"sr_fl_{n}_target_price")
                self.assertRegex(price, rf"trigger = \{{ sr_fl_{n}_posture_value = 3 \}}\s*"
                                        r"localization_key = sr_fl_target_free_price_tt")
                self.assertIn("localization_key = te_tt_blank", price)
                hover = re.search(rf"(?m)^ je_space_race_widget_fl_{n}_target_tt:0 \"(.*)\"$", loc).group(1)
                self.assertTrue(hover.endswith(f"[JournalEntry.GetCountry.GetCustom('sr_fl_{n}_target_price')]"))

    def test_orbital_superiority_counts_a_fleet_closing_in_at_earth(self):
        """§ 8.5: the margin reads sr_fl_at_earth, which counts every slot at
        Earth whatever its posture."""
        note = _block(self.generated, "sr_fl_note_at")
        self.assertIn("sr_loc_add_present = { LOC = earth }", note)
        self.assertNotIn("posture", note)
        self.assertNotIn("posture", _block(_strip(_raw(FLEET_EFFECTS)), "sr_loc_add_present"))
        values = _strip(_raw(FLEET_VALUES))
        self.assertIn("value = sr_fl_at_earth_ready", _block(values, "sr_orbital_superiority_margin"))
        self.assertIn("value = var:sr_fl_at_earth", _block(values, "sr_fl_at_earth_ready"))


class SharedWorldTest(unittest.TestCase):
    """Marines and Defences shared on one world (owner, 2026-11-24): a holder's
    marines on the Moon or Mars defend each of its colonies there, its Defences
    there fire for each of them and add half their hardness, the fire falls with
    the attacked colony's integrity and is split over every colony of the
    holder's there under attack, and marines land on the Moon."""

    @classmethod
    def setUpClass(cls):
        cls.values = _strip(_raw(gss.ROOT / gss.VALUES_OUT))
        cls.fleet_values = _strip(_raw(gsf.ROOT / gsf.VALUES_OUT))
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.gen_triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        cls.display = _strip(_raw(gsf.ROOT / gsf.DISPLAY_OUT))
        cls.triggers = _strip(_raw(FLEET_TRIGGERS))
        cls.combat = _strip(_raw(COMBAT_EFFECTS))
        cls.effects = _strip(_raw(FLEET_EFFECTS))
        cls.gui = _raw(gss.ROOT / gss.GUI_OUT)

    @staticmethod
    def _shares(a, b):
        return f"sr_site_shares = {{ A = {a} B = {b} }}"

    def test_the_worlds_with_several_sites_are_the_shared_worlds(self):
        lunar = [s.key for s in gss.SITES if s.stage == 0]
        mars = [s.key for s in gss.SITES if s.location == "mars"]
        self.assertEqual(len(lunar), 6)
        self.assertEqual(len(mars), 5)
        # The solar expansion's: Mercury's, Venus's and Titan's.
        mercury, venus = {"mercury", "caloris", "rachmaninoff"}, {"venus", "maat_mons", "maxwell_montes"}
        titan = {"titan", "kraken_mare"}
        for site in gss.SITES:
            with self.subTest(site=site.key):
                mates = [t.key for t in gss.world_mates(site)]
                if site.key in lunar:
                    self.assertEqual(mates, [k for k in lunar if k != site.key])
                elif site.key in mars:
                    self.assertEqual(mates, [k for k in mars if k != site.key])
                elif site.key in mercury:
                    self.assertEqual(sorted(mates), sorted(mercury - {site.key}))
                elif site.key in venus:
                    self.assertEqual(sorted(mates), sorted(venus - {site.key}))
                elif site.key in titan:
                    self.assertEqual(sorted(mates), sorted(titan - {site.key}))
                else:
                    # Jupiter's six, Saturn's other four and the rest are each a world of their own,
                    # though an Orbital Yard builds for all of a planet's moons (owner,
                    # 2026-11-25: "This should not be the case for defenses").
                    self.assertEqual(mates, [])
                # A world's sites share a location, so one combat pass holds them all.
                self.assertTrue(all(t.location == site.location for t in gss.world_mates(site)))

    def test_a_giant_planet_s_moons_share_a_yard_but_not_their_defences(self):
        europa = _block(self.values, "sr_site_def_shared_europa") + _block(self.values, "sr_site_shared_marines_europa")
        self.assertEqual({t.key for t in gss.yard_mates(gss.SITES[[s.key for s in gss.SITES].index("europa")])},
                         {"io", "ganymede", "callisto", "himalia", "amalthea"})
        for moon in ("io", "ganymede", "callisto", "himalia", "amalthea"):
            self.assertNotIn(f"_{moon}", europa)

    def test_two_sites_share_with_one_holder_and_neither_occupied(self):
        shares = _block(self.triggers, "sr_site_shares")
        self.assertIn("NOT = { has_global_variable = sr_site_occupier_$A$ }", shares)
        self.assertIn("NOT = { has_global_variable = sr_site_occupier_$B$ }", shares)
        self.assertRegex(shares, r"global_var:sr_site_holder_\$A\$ \?= \{\s*global_var:sr_site_holder_\$B\$ \?= this\s*\}")

    def test_the_marines_a_seizure_must_beat_are_the_world_s(self):
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                shared = _block(self.values, f"sr_site_shared_marines_{k}")
                self.assertIn(f"value = sr_site_marines_value_{k}", shared)
                self.assertEqual(shared.count("add = "), len(gss.world_mates(site)))
                for t in gss.world_mates(site):
                    self.assertIn(f"if = {{ limit = {{ {self._shares(k, t.key)} }} add = sr_site_marines_value_{t.key} }}",
                                  shared)
                self.assertIn(f"value = sr_site_shared_marines_{k}", _block(self.values, f"sr_site_garrison_need_{k}"))
        # Slice 5's garrison takes effect on the world's marines too.
        self.assertIn("limit = { sr_site_shared_marines_$KEY$ >= sr_garrison_marines_needed }",
                      _block(self.effects, "sr_site_garrison_due_step"))

    def test_the_world_s_defences_fire_for_each_colony_and_add_half_their_hardness(self):
        self.assertEqual(_number(_raw(FLEET_VALUES), "sr_def_shared_hardness_share"), 0.5)
        for site in gss.SITES:
            k, mates = site.key, gss.world_mates(site)
            with self.subTest(site=k):
                shared = _block(self.values, f"sr_site_def_shared_{k}")
                self.assertIn(f"value = sr_site_def_staffed_{k}", shared)
                fire = _block(self.values, f"sr_site_def_fire_{k}")
                self.assertIn(f"value = sr_site_def_shared_{k}", fire)
                # Scaled by this colony's integrity alone, so the others' guns fall as it
                # is worn down: a long siege of a neighbour under full fire would cost an
                # attacker more than storming the fortress.
                self.assertEqual(re.findall(r"sr_site_integrity_value_(\w+)", fire), [k])
                hardness = _block(self.values, f"sr_site_hardness_{k}")
                strength = _block(self.values, f"sr_site_target_strength_{k}")
                # The fire's share of stationed hostiles is the colony's own guns and hull.
                self.assertNotIn("others", strength)
                if mates:
                    self.assertIn(f"add = sr_site_def_others_{k}", shared)
                    others = _block(self.values, f"sr_site_def_others_{k}")
                    for t in mates:
                        self.assertIn(f"if = {{ limit = {{ {self._shares(k, t.key)} }} add = sr_site_def_staffed_{t.key} }}",
                                      others)
                    self.assertRegex(hardness, rf"value = sr_site_def_others_{k}\s*multiply = sr_def_shared_hardness_share\s*"
                                               rf"add = sr_site_def_staffed_{k}\s*multiply = sr_def_hardness_per_level")
                else:
                    self.assertNotIn("add", shared)
                    self.assertNotIn("others", hardness)

    def test_the_shared_fire_is_split_over_every_colony_under_attack(self):
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                total = _block(self.fleet_values, f"sr_cb_c_shared_{k}")
                self.assertIn(f"if = {{ limit = {{ has_global_variable = sr_cb_c_{k} }} add = global_var:sr_cb_c_{k} }}", total)
                for t in gss.world_mates(site):
                    self.assertIn(f"has_global_variable = sr_cb_c_{t.key} {self._shares(k, t.key)} }} add = global_var:sr_cb_c_{t.key}",
                                  total)
                # Each world's losses are sr_cb_losses_world's, through its location's walk.
                self.assertIn(f"sr_cb_$DO$_world = {{ KEY = {k} }}",
                              _block(self.generated, f"sr_cb_each_world_{gss.fleet_location(site)}"))
        losses = _block(self.generated, "sr_cb_losses_world")
        self.assertIn("multiply = var:sr_cb_s3_$KEY$ divide = sr_cb_c_shared_$KEY$ }", losses)
        self.assertNotIn("divide = global_var:sr_cb_c_$KEY$", losses)
        self.assertIn("sr_cb_each_world_$LOC$ = { DO = losses }", _block(self.combat, "sr_combat_at"))

    def test_an_occupation_takes_the_holder_s_marines_on_the_world(self):
        occupy = _block(self.combat, "sr_site_occupy")
        # Before the occupier is set, while the world still shares.
        self.assertLess(occupy.index("sr_site_lose_shared_marines_$SHARE$ = { KEY = $KEY$ }"),
                        occupy.index("set_global_variable = { name = sr_site_occupier_$KEY$"))
        # SHARE comes down from the world's month: none where no other colony defends
        # the world (one effect for them all), else the world's own key.
        self.assertIn("sr_site_seize = { KEY = $KEY$ INDEX = $INDEX$ SHARE = $SHARE$ }",
                      _block(self.combat, "sr_site_assault_step"))
        self.assertIn("sr_site_occupy = { KEY = $KEY$ INDEX = $INDEX$ SHARE = $SHARE$ }", _block(self.combat, "sr_site_seize"))
        alone = _block(self.generated, "sr_site_lose_shared_marines_none")
        self.assertEqual(" ".join(alone.split()), "if = { limit = { has_global_variable = sr_site_marines_$KEY$ } "
                                                  "remove_global_variable = sr_site_marines_$KEY$ }")
        for site in gss.SITES:
            k = site.key
            share = k if gss.world_mates(site) else "none"
            with self.subTest(site=k):
                self.assertIn(f"sr_site_assault_step = {{ KEY = {k} INDEX = {site.index} SHARE = {share} }}",
                              _block(self.generated, f"sr_cb_worlds_after_{gss.fleet_location(site)}"))
                lose = _block(self.generated, f"sr_site_lose_shared_marines_{share}")
                self.assertIn("remove_global_variable = sr_site_marines_$KEY$", lose)
                for t in gss.world_mates(site):
                    self.assertIn(f"has_global_variable = sr_site_marines_{t.key} {self._shares('$KEY$', t.key)} }} "
                                  f"remove_global_variable = sr_site_marines_{t.key}", lose)
                self.assertEqual(lose.count("remove_global_variable"), len(gss.world_mates(site)) + 1)

    def test_marines_land_and_embark_on_the_moon(self):
        held = _block(self.gen_triggers, "sr_loc_held_lunar")
        self.assertEqual(sorted(re.findall(r"sr_site_holder_(\w+) \?= this", held)), sorted(s.key for s in gsf.LUNAR))
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertIn(f"AND = {{ var:sr_fl_{n}_loc = {gsf.EARTH} sr_loc_held_lunar = yes }}",
                              _block(self.gen_triggers, f"sr_fl_{n}_can_land"))
                self.assertIn(f"AND = {{ var:sr_fl_{n}_loc = {gsf.EARTH} sr_loc_our_marines_earth = yes }}",
                              _block(self.gen_triggers, f"sr_fl_{n}_can_embark"))
        for name in ("sr_fl_land_at", "sr_fl_land_pick_at", "sr_fl_embark_pick_at"):
            body = _block(self.generated, name)
            with self.subTest(effect=name):
                self.assertIn(f"var:sr_fl_$N$_loc = {gsf.EARTH}", body)
                for w in gsf.LUNAR:
                    self.assertIn(f"KEY = {w.key} }}", body)

    def test_the_ai_lands_on_the_moon_only_for_a_garrison_due(self):
        due = _block(self.gen_triggers, "sr_loc_garrison_due_earth")
        for w in gsf.LUNAR:
            self.assertIn(f"has_global_variable = sr_site_garrison_due_{w.key} "
                          f"sr_site_shared_marines_{w.key} < sr_garrison_marines_needed", due)
        # A garrison the world's marines already make sends no fleet anywhere.
        for lc in gsf.LOCATIONS[1:]:
            for w in gsf.worlds_at(lc.key):
                self.assertIn(f"sr_site_shared_marines_{w.key} < sr_garrison_marines_needed",
                              _block(self.gen_triggers, f"sr_loc_garrison_due_{lc.key}"))
        send = _block(self.generated, "sr_fl_ai_send_garrisons")
        self.assertLess(send.index("limit = { sr_loc_garrison_due_earth = yes }"), send.index("sr_fl_dispatch"))
        for n in range(1, gsf.SLOTS + 1):
            self.assertIn(f"sr_fl_{n}_can_land = yes NOT = {{ sr_fl_{n}_closing_at_earth = yes }} }}\n"
                          f"\t\t\tsr_fl_land_at = {{ N = {n} }}", send)
        # A fleet coming home lands at Earth only for one, so the free refill there
        # doesn't pile marines up on the Moon.
        self.assertRegex(_block(self.effects, "sr_fl_arrive_at"),
                         r"is_ai = yes\s*sr_fl_\$N\$_can_land = yes\s*OR = \{\s*NOT = \{ var:sr_fl_\$N\$_loc = 1 \}\s*"
                         r"sr_loc_garrison_due_earth = yes\s*\}\s*\}\s*sr_fl_land_at = \{ N = \$N\$ \}")

    def test_the_panel_shows_the_world_s_marines_and_defences(self):
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                self.assertIn(f"ScriptValue('sr_site_shared_marines_{k}')", self.gui)
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertIn("value = sr_site_def_shared_levels_", _block(self.display, f"sr_disp_fl_{n}_tgt_def"))
                self.assertIn("value = sr_site_shared_marines_", _block(self.display, f"sr_disp_fl_{n}_tgt_marines"))


class EarthAlertTest(unittest.TestCase):
    """The Earth alert (UI pass design § 9): a quiet notice for every hostile
    fleet leg bound for Earth, a loud one for a leg that would change something,
    each once per leg and per volume, recorded on the moving fleet."""

    @classmethod
    def setUpClass(cls):
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.values = _strip(_raw(gsf.ROOT / gsf.VALUES_OUT))
        cls.fleet = _strip(_raw(FLEET_EFFECTS))
        cls.triggers = _strip(_raw(FLEET_TRIGGERS))
        cls.events = _strip(_raw(SPACE_RACE_EVENTS))
        cls.step = _block(cls.generated, "sr_earth_alert_step")

    def _bound(self, n, code):
        # A fleet of colony ships alone raises no hostile-fleet alert (colony ships design § 3.6).
        return (f"has_variable = sr_fl_{n}_dest var:sr_fl_{n}_dest = {code} NOT = {{ has_variable = sr_fl_{n}_loc }} "
                f"NOT = {{ sr_fl_{n}_colony_alone = yes }}")

    def test_only_powers_at_war_count(self):
        for lc in gsf.LOCATIONS:
            for name in (f"sr_loc_hostile_inbound_count_{lc.key}", f"sr_loc_hostile_inbound_strength_{lc.key}",
                         f"sr_loc_hostile_inbound_first_{lc.key}"):
                with self.subTest(value=name):
                    body = _block(self.values, name)
                    self.assertIn("variable = sr_fleet_powers", body)
                    self.assertIn("has_war_with = prev", body)
                    for n in range(1, gsf.SLOTS + 1):
                        self.assertIn(self._bound(n, lc.code), body)
        self.assertIn("variable = sr_fleet_powers", self.step)
        self.assertIn("has_war_with = scope:sr_alert_viewer", self.step)

    def _heard(self, n, volume):
        return f"is_target_in_variable_list = {{ name = sr_fl_{n}_warned_{volume} target = scope:sr_alert_viewer }}"

    def _passes(self):
        """The step's two walks over the powers: the first for the popup, the
        second for everything else."""
        self.assertEqual(self.step.count("variable = sr_fleet_powers"), 2)
        second = self.step.index("variable = sr_fleet_powers", self.step.index("variable = sr_fleet_powers") + 1)
        return self.step[:second], self.step[second:]

    def _arm(self, text, n):
        arm = text[text.index(self._bound(n, gsf.EARTH)):]
        if n < gsf.SLOTS:
            arm = arm[:arm.index(self._bound(n + 1, gsf.EARTH))]
        return arm

    def test_once_per_leg_and_volume(self):
        self.assertEqual(gsf.SLOT_LISTS, ("warned_quiet", "warned_loud"))
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertIn(self._bound(n, gsf.EARTH), self.step)
                for lst in gsf.SLOT_LISTS:
                    name = f"sr_fl_{n}_{lst}"
                    self.assertIn(f"is_target_in_variable_list = {{ name = {name} target = scope:sr_alert_viewer }}", self.step)
                    self.assertIn(f"add_to_variable_list = {{ name = {name} target = scope:sr_alert_viewer }}", self.step)
        # A new leg, a landing and an emptied slot start the record over.
        for lst in gsf.SLOT_LISTS:
            with self.subTest(list=lst):
                clear = f"clear_variable_list = sr_fl_$N$_{lst}"
                self.assertIn(clear, _block(self.fleet, "sr_fl_dispatch"))
                self.assertIn(clear, _block(self.fleet, "sr_fl_arrive_at"))
                self.assertIn(clear, _block(self.generated, "sr_fl_clear_at"))

    def test_the_loud_test_and_the_month_s_flag_are_read_before_the_walks(self):
        first_walk = self.step.index("every_in_global_list")
        self.assertLess(self.step.index("if = { limit = { sr_earth_alert_loud = yes } set_local_variable = { name = sr_earth_loud value = 1 } }"),
                        first_walk)
        self.assertLess(self.step.index("set_local_variable = { name = sr_earth_loud_sent value = 0 }"), first_walk)

    def test_the_first_pass_gives_the_popup_to_a_fleet_nobody_was_told_of(self):
        """I1 (#1280 review): the popup names a loud fleet not yet heard of at
        either volume, ahead of one heard quietly before."""
        first, _ = self._passes()
        self.assertNotIn("post_notification", first)
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                arm = self._arm(first, n)
                limit = (f"limit = {{ local_var:sr_earth_loud = 1 local_var:sr_earth_loud_sent = 0 {self._bound(n, gsf.EARTH)} "
                         f"NOT = {{ {self._heard(n, 'loud')} }} NOT = {{ {self._heard(n, 'quiet')} }} }}")
                self.assertIn(limit, first)
                for lst in gsf.SLOT_LISTS:
                    self.assertIn(f"add_to_variable_list = {{ name = sr_fl_{n}_{lst} target = scope:sr_alert_viewer }}", arm)
                self._assert_popup(arm, n)

    def _assert_popup(self, arm, n):
        """The popup marks the month sent before anything else, keeps the
        fleet's landing, and sets the viewer's variables in the viewer's scope."""
        self.assertRegex(arm, r"set_local_variable = \{ name = sr_earth_loud_sent value = 1 \}\s*"
                              rf"set_local_variable = \{{ name = sr_earth_alert_arr value = var:sr_fl_{n}_arrive \}}\s*"
                              r"scope:sr_alert_viewer = \{\s*"
                              r"set_variable = \{ name = sr_earth_alert_by value = prev \}\s*"
                              r"set_variable = \{ name = sr_earth_alert_arrive value = local_var:sr_earth_alert_arr \}\s*"
                              r"trigger_event = \{ id = space_race_events\.111 days = 1 \}\s*\}")

    def test_the_second_pass(self):
        """Loud first: the popup if the month has none yet (marking the quiet
        volume heard too), else the feed notice for a fleet not yet told
        quietly. Quiet only for a fleet whose landing changes nothing."""
        _, second = self._passes()
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                arm = self._arm(second, n)
                loud = arm.index(f"limit = {{ local_var:sr_earth_loud = 1 NOT = {{ {self._heard(n, 'loud')} }} }}")
                sent = arm.index("limit = { local_var:sr_earth_loud_sent = 0 }")
                quiet = arm.index(f"limit = {{ local_var:sr_earth_loud = 0 NOT = {{ {self._heard(n, 'quiet')} }} }}")
                self.assertLess(loud, sent)
                self.assertLess(sent, quiet)
                self.assertIn(f"add_to_variable_list = {{ name = sr_fl_{n}_warned_loud target = scope:sr_alert_viewer }}", arm[loud:sent])
                popup = arm[sent:quiet]
                self.assertIn(f"if = {{ limit = {{ NOT = {{ {self._heard(n, 'quiet')} }} }} "
                              f"add_to_variable_list = {{ name = sr_fl_{n}_warned_quiet target = scope:sr_alert_viewer }} }}", popup)
                self._assert_popup(popup, n)
                # A folded fleet not yet told quietly gets the feed notice.
                folded = popup[popup.index("else_if"):]
                self.assertIn(f"limit = {{ NOT = {{ {self._heard(n, 'quiet')} }} }}", folded)
                self._assert_feed(folded, n)
                self.assertIn("else_if", arm[loud:quiet])
                self._assert_feed(arm[quiet:], n)

    def _assert_feed(self, text, n):
        self.assertRegex(text, rf"add_to_variable_list = \{{ name = sr_fl_{n}_warned_quiet target = scope:sr_alert_viewer \}}\s*"
                               r"save_scope_as = sr_earth_alert_power\s*"
                               r"scope:sr_alert_viewer = \{ post_notification = sr_earth_hostile_notice \}")

    def test_the_popup_s_variables_are_cleared_after(self):
        body = _block(self.events, "space_race_events.111")
        self.assertIn("remove_variable = sr_earth_alert_arrive", body)
        self.assertIn("remove_variable = sr_earth_alert_by", body)

    def test_the_first_landing_is_a_running_minimum(self):
        """From a ceiling above any game's last tick (TICK_CEILING), each leg
        in flight caps it at its landing tick: the earliest."""
        display = _strip(_raw(gsf.ROOT / gsf.DISPLAY_OUT))
        for name, text in ((f"sr_loc_hostile_inbound_first_{lc.key}", self.values) for lc in gsf.LOCATIONS):
            with self.subTest(value=name):
                body = _block(text, name)
                self.assertIn(f"value = {gsf.TICK_CEILING}", body)
                for n in range(1, gsf.SLOTS + 1):
                    self.assertIn(f"max = var:sr_fl_{n}_arrive", body)
        body = _block(display, "sr_disp_earth_power_weeks")
        self.assertLess(body.index(f"value = {gsf.TICK_CEILING}"), body.index("max = var:sr_fl_1_arrive"))
        for n in range(1, gsf.SLOTS + 1):
            self.assertIn(f"if = {{ limit = {{ {self._bound(n, gsf.EARTH)} }} max = var:sr_fl_{n}_arrive }}", body)
        self.assertIn("subtract = sr_fl_tick_now", body)

    def test_the_hover_has_a_line_a_power(self):
        """I2 (#1280 review): the cell's hover names each power with a fleet
        in flight to Earth, its figures read in its own scope."""
        display = _strip(_raw(gsf.ROOT / gsf.DISPLAY_OUT))
        for name in ("sr_disp_earth_power_count", "sr_disp_earth_power_strength"):
            with self.subTest(value=name):
                body = _block(display, name)
                for n in range(1, gsf.SLOTS + 1):
                    self.assertIn(f"if = {{ limit = {{ {self._bound(n, gsf.EARTH)} }}", body)
        self.assertIn("add = sr_fl_1_strength", _block(display, "sr_disp_earth_power_strength"))
        lst = _block(self.generated, "sr_ov_list_earth")
        self.assertIn("variable = sr_fleet_powers", lst)
        self.assertRegex(lst, r"limit = \{\s*is_country_alive = yes\s*has_war_with = root\s*OR = \{")
        for n in range(1, gsf.SLOTS + 1):
            self.assertIn(f"AND = {{ {self._bound(n, gsf.EARTH)} }}", lst)
        self.assertIn("custom_tooltip = je_space_race_widget_ovc_earth_line", lst)
        sgui = _block(_strip(_raw(ROOT / "common/scripted_guis/sr_colony_sguis.txt")), "sr_colony_overview_sgui")
        self.assertRegex(sgui, r"limit = \{ exists = scope:op scope:op = 3 \}\s*sr_ov_list_earth = yes")
        loc = _raw(ROOT / "localization/english/te_journal_entries_l_english.yml")
        tt = re.search(r"(?m)^ je_space_race_widget_ovc_earth_tt:0 \"(.*)\"$", loc).group(1)
        self.assertIn("ExecuteTooltip( GuiScope.SetRoot( Country.MakeScope ).AddScope( 'op', MakeScopeValue( '(CFixedPoint)3' ) ).End )", tt)
        line = re.search(r"(?m)^ je_space_race_widget_ovc_earth_line:0 \"(.*)\"$", loc).group(1)
        self.assertIn("[THIS.GetCountry.GetName]", line)
        for name in ("count", "strength", "weeks"):
            self.assertIn(f"[THIS.ScriptValue('sr_disp_earth_power_{name}')|0]", line)

    def test_the_cell_s_state(self):
        """0 none, 1 some, 2 loud: the loud test only counts with a fleet in flight."""
        body = _block(_strip(_raw(gsf.ROOT / "common/script_values/sr_fleet_display_values.txt")), "sr_disp_earth_hostile")
        self.assertRegex(body, r"limit = \{ sr_loc_hostile_inbound_count_earth > 0 \}\s*value = 1\s*"
                               r"if = \{ limit = \{ sr_earth_alert_loud = yes \} value = 2 \}")

    def test_the_quiet_notice_is_a_bad_feed_message(self):
        messages = _strip(_raw(gsf.ROOT / "common" / "messages" / "extra_messages.txt"))
        body = _block(messages, "sr_earth_hostile_notice")
        self.assertIn("type = country", body)
        self.assertIn("notification_type = feed", body)
        self.assertIn("color = bad", body)

    def test_the_loud_test(self):
        """A landing tips the balance: no fleet of ours at Earth and no
        blockade already, or ours holds against what is there now but not
        against that and the inbound together."""
        loud = _block(self.triggers, "sr_earth_alert_loud")
        self.assertIn("sr_loc_hostile_inbound_strength_earth > 0", loud)
        self.assertRegex(loud, r"AND = \{\s*NOT = \{ has_variable = sr_fl_at_earth \}\s*NOT = \{ sr_earth_blockaded = yes \}\s*\}")
        self.assertRegex(loud, r"AND = \{\s*has_variable = sr_fl_at_earth\s*"
                               r"sr_fl_at_earth_ready >= sr_loc_ai_enemy_fleets_earth\s*"
                               r"sr_earth_hostile_total > sr_fl_at_earth_ready\s*\}")
        total = _block(_strip(_raw(FLEET_VALUES)), "sr_earth_hostile_total")
        self.assertIn("value = sr_loc_hostile_inbound_strength_earth", total)
        self.assertIn("add = sr_loc_ai_enemy_fleets_earth", total)

    def test_the_loud_notice_has_106_s_shape(self):
        body = _block(self.events, "space_race_events.111")
        self.assertIn("type = country_event", body)
        self.assertIn("event_image", body)
        self.assertIn("trigger = { has_variable = sr_earth_alert_by }", body)
        self.assertIn("remove_variable = sr_earth_alert_by", body)
        self.assertIn("default_option = yes", body)

    def test_the_step_runs_on_every_tick_not_the_monthly_pulse(self):
        """A leg can be a few weeks, so a player's monthly pulse could miss a
        fleet that sets out and lands between two (review of #2068): the
        alert runs on each of the fleets' ticks, after the location records."""
        on = _strip(_raw(ON_ACTIONS))
        self.assertIn("sr_earth_notice_step = yes", on)
        self.assertNotIn("sr_earth_alert_step", on)
        fleet = _strip(_raw(FLEET_EFFECTS))
        alerts = _block(fleet, "sr_fl_tick_alerts")
        self.assertRegex(alerts, r"every_country = \{\s*limit = \{\s*is_player = yes")
        self.assertIn("sr_earth_alert_step = yes", alerts)
        for name in ("sr_fl_global_month", "sr_fl_tick_step"):
            with self.subTest(step=name):
                body = _block(fleet, name)
                self.assertLess(body.index("sr_loc_rebuild = yes"), body.index("sr_fl_tick_alerts = yes"))

class ReadinessTest(unittest.TestCase):
    """Half fire without a Space Command (owner, 2026-10-31): a country with no
    Space Command level in a state it controls fires at half strength on
    fleets and on colony Defences, and its fleets at Earth weigh half in
    orbital fire support and the Earth alert. Losses, the battlestation, the
    batteries, the panel and the AI's estimates are unchanged."""

    @classmethod
    def setUpClass(cls):
        cls.values = _strip(_raw(FLEET_VALUES))
        cls.combat = _strip(_raw(COMBAT_EFFECTS))
        cls.triggers = _strip(_raw(FLEET_TRIGGERS))

    def test_the_value(self):
        self.assertEqual(_number(_raw(FLEET_VALUES), "sr_fleet_readiness_grounded"), 0.5)
        body = _block(self.values, "sr_fleet_readiness")
        # ... times the crewed share (space forces personnel design § 4)
        self.assertRegex(body, r"^\s*value = 1\s*if = \{\s*limit = \{ NOT = \{ sr_sc_operational = yes \} \}\s*"
                               r"value = sr_fleet_readiness_grounded\s*\}\s*multiply = sr_pers_share_value\s*$")

    def test_both_fire_locals_take_it_beside_quality(self):
        gather = _block(self.combat, "sr_fl_gather_at")
        self.assertIn("set_local_variable = { name = sr_cb_f value = { value = sr_fl_$N$_fire_fleets "
                      "multiply = sr_fleet_quality multiply = sr_fleet_readiness } }", gather)
        self.assertRegex(gather, r"name = sr_cb_fd_base\s*value = \{\s*value = sr_fl_\$N\$_fire_defences\s*"
                                 r"multiply = sr_fleet_quality\s*multiply = sr_fleet_readiness\s*\}")
        self.assertIn("name = sr_cb_fd value = { value = local_var:sr_cb_fd_base multiply = sr_cb_edge_$KEY$ }",
                      _block(self.combat, "sr_cb_add_target"))
        # Read in the fleet's owner's scope, as sr_fleet_quality is: the gather
        # runs inside the fleet powers' walk.
        at = _block(self.combat, "sr_combat_at")
        self.assertRegex(at, r"every_in_global_list = \{\s*variable = sr_fleet_powers\s*limit = \{ is_country_alive = yes \}\s*"
                             r"sr_cb_clear = \{ LOC = \$LOC\$ \}\s*if = \{\s*limit = \{ has_variable = sr_fl_at_\$LOC\$ \}\s*"
                             r"sr_fl_each_slot = \{ DO = gather \}")

    def test_a_closing_in_slot_hands_its_target_over_in_locals(self):
        """The chain over the worlds names no slot, so the game reads it once; the
        gather sets every local it reads, for each slot anew."""
        gather = re.sub(r"\s+", " ", _block(self.combat, "sr_fl_gather_at"))
        tail = gather[gather.index("name = sr_cb_target_index value = var:sr_fl_$N$_target"):]
        for line in ("name = sr_cb_means value = 0", "limit = { has_variable = sr_fl_$N$_destroy } set_local_variable = "
                     "{ name = sr_cb_means value = 1 }", "else_if = { limit = { sr_fl_$N$_marines_value > 0 } "
                     "set_local_variable = { name = sr_cb_means value = 2 }"):
            self.assertIn(line, tail[:tail.index("sr_cb_add_target_by_index = yes")])
        chain = re.sub(r"\s+", " ", _block(_raw(gsf.ROOT / "common/scripted_effects/sr_fleets_generated.txt"),
                                           "sr_cb_add_target_by_index"))
        self.assertNotIn("$", chain)
        for site in gss.SITES:
            self.assertIn(f"limit = {{ local_var:sr_cb_target_index = {site.index} }} "
                          f"sr_cb_add_target = {{ KEY = {site.key} }}", chain)
        self.assertNotIn("$N$", _block(self.combat, "sr_cb_add_target"))

    def test_only_the_fleets_fire_is_halved(self):
        """The battlestation and the batteries are buildings: their fire and
        every loss are as before."""
        # Every read of it is a fleet's fire: the siege's two, the panel's, the
        # battle's two (2026-11-25 design § 2) and the AI defence's estimates.
        everything = self.combat + self.values + _strip(_raw(EARTH_EFFECTS)) + _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT)) \
            + _strip(_raw(gsf.ROOT / gsf.VALUES_OUT))
        for m in re.finditer(r"multiply = sr_fleet_readiness", everything):
            before = everything[max(0, m.start() - 120):m.start()]
            self.assertRegex(before, r"(sr_fl_(\$N\$|\d)_fire_(fleets|defences)\s*multiply = sr_fleet_quality|"
                                     r"value = var:sr_fl_at_earth|name = sr_bt_qr value = \{ value = sr_fleet_quality)\s*$")
        # The battle's, once a power (sr_bt_qr, review of #2069): only a fleet's fire.
        for m in re.finditer(r"multiply = var:sr_bt_qr", everything):
            self.assertRegex(everything[max(0, m.start() - 120):m.start()],
                             r"value = sr_fl_\$N\$_fire_fleets\s*if = \{ limit = \{ has_variable = sr_bt_qr \}\s*$")
        self.assertNotIn("sr_fleet_readiness", _block(self.values, "sr_battlestation_fire"))
        for name in ("sr_bt_battery_fire", "sr_bt_snap_bs", "sr_bt_ready_bs"):
            self.assertNotIn("sr_fleet_readiness", _block(self.combat, name))
        self.assertNotIn("sr_fleet_readiness", _strip(_raw(ROOT / "common/script_values/sr_fleet_display_values.txt")))

    def test_earth_weighs_ours_at_it(self):
        ready = _block(self.values, "sr_fl_at_earth_ready")
        self.assertRegex(ready, r"limit = \{ has_variable = sr_fl_at_earth \}\s*value = var:sr_fl_at_earth\s*"
                                r"multiply = sr_fleet_readiness")
        margin = _block(self.values, "sr_orbital_superiority_margin")
        self.assertIn("value = sr_fl_at_earth_ready", margin)
        self.assertNotIn("var:sr_fl_at_earth", margin)
        loud = _block(self.triggers, "sr_earth_alert_loud")
        # Ours only: the hostile side stays hull strength.
        self.assertNotIn("var:sr_fl_at_earth >=", loud)
        self.assertNotIn("> var:sr_fl_at_earth", loud)
        self.assertEqual(loud.count("sr_fl_at_earth_ready"), 2)
        self.assertNotIn("sr_fleet_readiness", _block(self.values, "sr_earth_hostile_total"))

    def test_the_player_is_told(self):
        loc = "\n".join(_raw(p) for p in (ROOT / "localization/english").glob("*.yml"))
        for key in ("je_space_race_widget_space_fleets_no_sc", "sr_fl_req_space_command_tt"):
            with self.subTest(key=key):
                line = re.search(rf'(?m)^ {key}:0 "(.*)"$', loc).group(1)
                self.assertIn("half strength", line)
        # The Earth alert prints ours at hull strength, so it says so while
        # grounded (review of #1287, M5): the popup and the Hostile Fleet hover.
        self.assertIn("half strength", re.search(r'(?m)^ sr_earth_alert_half_fire:0 "(.*)"$', loc).group(1))
        for key, root in (("space_race_events.111.d", "ROOT.GetCountry"), ("je_space_race_widget_ovc_earth_tt", "Country")):
            with self.subTest(key=key):
                line = re.search(rf'(?m)^ {re.escape(key)}:0 "(.*)"$', loc).group(1)
                self.assertIn(f"[AddLocalizationIf( EqualTo_CFixedPoint( {root}.MakeScope.ScriptValue('sr_disp_sc_operational'), "
                              f"'(CFixedPoint)0' ), 'sr_earth_alert_half_fire' )]", line)


class NoSpaceCommandTest(unittest.TestCase):
    """No Space Command, no fleet orders (UI pass design § 10): with no Space
    Command level in a state it controls, a country's fleets can't depart,
    change posture or target, start a refit or repair; a refit under way
    pauses. Fleets in flight land, fight where they are, and refill."""

    @classmethod
    def setUpClass(cls):
        cls.triggers = _strip(_raw(FLEET_TRIGGERS))
        cls.generated = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        cls.sguis = _strip(_raw(SGUIS))
        cls.effects = _strip(_raw(FLEET_EFFECTS))
        cls.combat = _strip(_raw(COMBAT_EFFECTS))

    def test_operational_needs_a_held_level(self):
        body = _block(self.triggers, "sr_sc_operational")
        self.assertRegex(body, r"has_building = building_space_command\s*"
                               r"any_scope_state = \{\s*sr_state_held_by_owner = yes\s*has_building = building_space_command\s*"
                               r"any_scope_building = \{\s*is_building_type = building_space_command\s*level >= 1\s*\}\s*\}")

    def test_every_dispatch_is_behind_a_may_depart(self):
        """Every departure goes through sr_fl_<n>_may_depart_<loc>, which
        carries the gate: the player's Go, the AI's moves and the recall,
        directly or through a generated trigger. The AI's picks test it in the
        pass that chooses the slot (sr_fl_n), in the block around the dispatch."""
        triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))

        def gated(lim, n, loc):
            gate = f"sr_fl_{n}_may_depart_{loc} = yes"
            if gate in lim:
                return True
            return any(gate in _block(triggers, name)
                       for name in re.findall(rf"\b(sr_fl_{re.escape(n)}_\w+) = yes", lim)
                       if re.search(rf"(?m)^{name} = \{{", triggers))

        sites = 0
        for path in (FLEET_EFFECTS, COMBAT_EFFECTS, gsf.ROOT / gsf.EFFECTS_OUT):
            text = _strip(_raw(path))
            for m in re.finditer(r"(?m)^[\t ]+sr_fl_dispatch = \{ N = (\S+) LOC = (\w+)", text):
                sites += 1
                n, loc = m.group(1), m.group(2)
                with self.subTest(path=path.name, slot=n, loc=loc, at=m.start()):
                    limits = _enclosing_limits(text, m.start())
                    if any(gated(lim, n, loc) for lim in limits):
                        continue
                    picked = re.search(r"local_var:sr_fl_n = (\d+)", limits[0] if limits else "")
                    self.assertTrue(picked and picked.group(1) == n, "no may_depart around it")
                    around = _block_around(text, m.start(), 2)
                    picks = [p.start() for p in re.finditer(rf"set_local_variable = \{{ name = sr_fl_n value = {n} \}}", around)]
                    self.assertTrue(picks)
                    for at in picks:
                        self.assertTrue(any(gated(lim, n, loc) for lim in _enclosing_limits(around, at)))
        self.assertGreater(sites, 200)

    def test_every_may_depart_needs_it(self):
        for n in range(1, gsf.SLOTS + 1):
            for lc in gsf.LOCATIONS:
                with self.subTest(slot=n, loc=lc.key):
                    self.assertIn("sr_sc_operational = yes", _block(self.generated, f"sr_fl_{n}_may_depart_{lc.key}"))

    def test_posture_and_target_orders_need_it(self):
        def reason(key, sgui=""):
            if sgui == "sr_fleet_go_sgui":
                # A fleet of colony ships alone goes with no Space Command (colony ships design § 3.3).
                return (f"custom_tooltip = {{\n\t\t\ttext = {key}\n\t\t\tOR = {{\n\t\t\t\tsr_sc_operational = yes\n"
                        "\t\t\t\tsr_fl_op_check = { TEST = colony_alone }\n\t\t\t}\n\t\t}")
            return f"custom_tooltip = {{\n\t\t\ttext = {key}\n\t\t\tsr_sc_operational = yes\n\t\t}}"
        # A direct child of is_valid (one tab deeper than is_valid itself), not
        # nested in the line before: last in the target button's gate (which has
        # no effect, so its block ends there), before can_go's in Go's. The posture
        # buttons and the target popup's Target (UI pass design § 7) give the
        # short line, for the hover's length.
        # In Go, the route limit's line (2026-12-05) comes between.
        for sgui, key, after in (("sr_fleet_go_sgui", "sr_fl_req_space_command_tt",
                                  r"\s*" + re.escape("custom_tooltip = {\n\t\t\ttext = sr_fl_route_long_tt")),
                                 ("sr_fleet_target_sgui", "sr_fl_req_space_command_tt", re.escape("\n\t}\n")),
                                 ("sr_fleet_set_posture_sgui", "sr_fl_req_space_command_short_tt", re.escape("\n\t}\n\n\teffect = {")),
                                 ("sr_fleet_set_target_sgui", "sr_fl_req_space_command_short_tt", re.escape("\n\t}\n\n\teffect = {"))):
            with self.subTest(sgui=sgui):
                body = _block(self.sguis, sgui)
                self.assertRegex(body, r"\t\t\}\n\s*(#[^\n]*\n\s*)*" + re.escape(reason(key, sgui)) + after)
        # The destination popup's Choose isn't an order: it only picks.
        self.assertNotIn("sr_sc_operational", _block(self.sguis, "sr_fleet_set_dest_sgui"))
        # Go gives this reason before the generic one can_go would.
        go = _block(self.sguis, "sr_fleet_go_sgui")
        self.assertLess(go.index("sr_fl_req_space_command_tt"), go.index("TEST = can_go"))
        # ... and the route limit's own, so a leg too long reads as that alone: can_go's
        # line holds for it.
        self.assertLess(go.index("sr_fl_route_long_tt"), go.index("TEST = can_go"))
        self.assertIn("text = sr_fl_short_tt\n\t\t\tOR = {\n\t\t\t\tsr_fl_op_check = { TEST = can_go }\n"
                      "\t\t\t\tsr_fl_op_check = { TEST = pick_too_long }\n\t\t\t}", go)

    def test_refit_pauses_and_repair_waits(self):
        month = _block(self.effects, "sr_fl_month_at")
        pause = re.search(r"limit = \{\s*NOT = \{ sr_sc_operational = yes \}\s*has_variable = sr_fl_\$N\$_refit_until\s*\}\s*"
                          r"change_variable = \{ name = sr_fl_\$N\$_refit_until add = 1 \}", month)
        self.assertIsNotNone(pause, "a refit under way doesn't pause")
        # The pause comes first, so a paused refit can't also complete.
        self.assertLess(pause.start(), month.index("var:sr_fl_$N$_refit_until <= te_history_month_index"))
        start = month[month.index("sr_fl_$N$_drive_value < sr_drive_level") - 200:month.index("sr_fl_$N$_drive_value < sr_drive_level") + 80]
        self.assertIn("sr_sc_operational = yes", start)
        self.assertRegex(month, r"limit = \{ local_var:sr_fl_share > 0 sr_sc_operational = yes \}\s*sr_fl_repair_roles_at")

    def test_the_month_gates_three_things_only(self):
        """The refit's pause, the refit's start and the repair: refill,
        propellant at a Spaceport and marines run without a Space Command."""
        self.assertEqual(_block(self.effects, "sr_fl_month_at").count("sr_sc_operational"), 3)

    def test_refill_still_runs(self):
        month = _block(self.effects, "sr_fl_month_at")
        for line in ("set_variable = { name = sr_fl_$N$_dv value = sr_fl_$N$_dv_capacity }",
                     "set_variable = { name = sr_fl_$N$_supply value = sr_fl_$N$_endurance }"):
            with self.subTest(line=line):
                i = month.index(line)
                # no enclosing block tests sr_sc_operational
                for lim in _enclosing_limits(month, i):
                    self.assertNotIn("sr_sc_operational", lim)

    def test_the_ai_s_voluntary_orders_need_it(self):
        """The lunar assault and the offensive set postures directly; the
        combat model's own fallbacks (sr_cb_check_target and the rest) stay."""
        attack = _block(self.combat, "sr_fl_ai_attack")
        self.assertRegex(attack, r"limit = \{ is_at_war = yes sr_sc_operational = yes \}\s*sr_fl_ai_lunar_assault = yes")
        self.assertIn("sr_fl_each_slot = { DO = ai_assault }", attack)
        calls = re.findall(r"sr_fl_ai_lunar_assault = yes", self.combat + _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT)) + self.effects)
        self.assertEqual(len(calls), 1)


def _enclosing_at(text, idx, opener="flowcontainer = {"):
    """The block opened by the last `opener` starting at or before idx, braces included."""
    start = text.rindex(opener, 0, idx + len(opener))
    brace = start + len(opener) - 1
    depth = 0
    for i in range(brace, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    raise AssertionError("unclosed block")


def _instances(text, name):
    """Each `name = { ... }` instance in a stretch of GUI, in order, braces included."""
    out = []
    for m in re.finditer(rf"\b{name} = \{{", text):
        out.append(_enclosing_at(text, m.end(), f"{name} = {{"))
    return out


_SCOPES = re.compile(r"AddScope\( 'op', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)"
                     r"(?:\.AddScope\( 'pick', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \))?"
                     r"(?:\.AddScope\( 'step', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \))?\.End")


class TransferPopupTest(unittest.TestCase):
    """The Transfer popup (UI pass design § 6), which took in Merge and Detach:
    a body a slot, Into's buttons, then a row a role and the marines with − and
    + on the construction market's keys, each amount held to what the slot has."""

    @classmethod
    def setUpClass(cls):
        cls.rows = _raw(gsf.ROOT / gsf.GUI_OUT)
        body = cls.rows[cls.rows.index("type te_sr_xfer_popup_body"):]
        cls.bodies = {}
        for n in range(1, gsf.SLOTS + 1):
            at = body.index(f"visible = \"[GetVariableSystem.HasValue('te_popup', 'sr_xfer_{n}')]\"")
            cls.bodies[n] = _enclosing_at(body, at)
        cls.sguis = _strip(_raw(SGUIS))
        cls.effects = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.values = _strip(_raw(gsf.ROOT / gsf.VALUES_OUT))
        cls.triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))

    def _shown(self, n):
        return f"EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_fl_{n}'), '(CFixedPoint)1' )"

    def test_a_body_a_slot(self):
        self.assertEqual(self.rows.count("GetVariableSystem.HasValue('te_popup', 'sr_xfer_"), gsf.SLOTS)
        for n, body in self.bodies.items():
            with self.subTest(slot=n):
                self.assertEqual({int(m.group(1)) for m in _SCOPES.finditer(body)}, {n})

    def test_a_body_for_an_empty_slot_shows_only_its_note(self):
        """A fleet that left or is gone under an open popup: one line, nothing to press."""
        for n, body in self.bodies.items():
            with self.subTest(slot=n):
                note = _enclosing_at(body, body.index("je_space_race_widget_xf_gone"), "te_sr_note = {")
                self.assertIn(f'visible = "[Not( {self._shown(n)} )]"', note)
                content = _enclosing_at(body, body.index(f'visible = "[{self._shown(n)}]"'))
                self.assertIn("te_sr_xf_to_line", content)
                self.assertEqual(len(_instances(content, "te_sr_xf_role_row")), len(gsf.XF_KEYS) + 1)

    def test_each_role_row_steps_its_own_amount(self):
        for n, body in self.bodies.items():
            rows = _instances(body, "te_sr_xf_role_row")
            for k, row in zip((*gsf.XF_KEYS, None), rows):
                with self.subTest(slot=n, role=k):
                    picks = {(int(m.group(1)), m.group(2)) for m in _SCOPES.finditer(row)}
                    if k is None:   # the strength's total: no buttons
                        self.assertEqual(picks, set())
                        for block in ("xf_less", "xf_more"):
                            self.assertRegex(row, rf'blockoverride "{block}" \{{\s*visible = no\s*\}}')
                        self.assertIn("ScriptValue('sr_disp_fl_%d_xf_strength')" % n, row)
                    else:
                        self.assertEqual(picks, {(n, str(gsf.XF_CODE[k]))})
                        self.assertIn(f"text = \"je_space_race_widget_xf_role_{k}\"", row)
                        for shown in ("xf", "xf_stay", "xf_there"):
                            self.assertIn(f"ScriptValue('sr_disp_fl_{n}_{shown}_{k}')", row)

    def test_the_keys_match_the_construction_market(self):
        """Click, Shift, Ctrl and Alt are click_modifiers, right-click a sibling
        (gui/construction_panel.gui), each a positive step code: − 1 to 5, + 6 to 10."""
        self.assertEqual(gsf.XF_HANDLERS, ("ondefault", "onshift", "onctrl", "onalt"))
        for n, body in self.bodies.items():
            for row in _instances(body, "te_sr_xf_role_row")[:len(gsf.XF_KEYS)]:
                for block, codes in (("xf_less", gsf.XF_LESS), ("xf_more", gsf.XF_MORE)):
                    with self.subTest(slot=n, block=block):
                        over = _enclosing_at(row, row.index(f'blockoverride "{block}" {{') + 5, f'blockoverride "{block}" {{')
                        mods = _enclosing_at(over, over.index("click_modifiers = {") + 5, "click_modifiers = {")
                        got = [(h, int(_SCOPES.search(v).group(3)))
                               for h, v in re.findall(r'(\w+) = "(\[[^"]*\])"', mods)]
                        self.assertEqual(got, list(zip(gsf.XF_HANDLERS, codes[:4])))
                        right = re.search(r'(?m)^\s*onrightclick = "([^"]*)"', over)
                        self.assertEqual(int(_SCOPES.search(right.group(1)).group(3)), codes[4])
                        self.assertNotRegex(over, r"\bonclick =")
                        # The greyed state and the hover are the plain click's.
                        for prop in ("enabled", "tooltip"):
                            line = re.search(rf'(?m)^\s*{prop} = "([^"]*)"', over).group(1)
                            self.assertEqual({int(m.group(3)) for m in _SCOPES.finditer(line)}, {codes[0]})
        self.assertEqual(sorted({*gsf.XF_LESS, *gsf.XF_MORE}), list(range(1, 11)))
        self.assertEqual({gsf.XF_STEPS[c] for c in gsf.XF_LESS[:4]}, {-1, -10, -100, -1000})
        self.assertEqual({gsf.XF_STEPS[c] for c in gsf.XF_MORE[:4]}, {1, 10, 100, 1000})

    def test_a_step_is_held_to_what_the_slot_has(self):
        step = _block(self.effects, "sr_fl_xfer_step_role")
        self.assertRegex(step, rf"scope:step = {gsf.XF_NONE} \}}\s*set_variable = \{{ name = sr_det_amt_\$ROLE\$ value = 0 \}}")
        self.assertRegex(step, rf"scope:step = {gsf.XF_ALL} \}}\s*set_variable = \{{ name = sr_det_amt_\$ROLE\$ "
                               r"value = sr_fl_\$N\$_\$ROLE\$_value \}")
        for code, amount in gsf.XF_STEPS.items():
            with self.subTest(code=code):
                self.assertRegex(step, rf"scope:step = {code} \}}\s*set_variable = \{{ name = sr_det_amt_\$ROLE\$ value = "
                                       rf"\{{ value = sr_fl_\$N\$_xf_\$ROLE\$ add = {amount} "
                                       r"max = sr_fl_\$N\$_\$ROLE\$_value min = 0 \} \}")
        dispatch = _block(self.effects, "sr_fl_xfer_step_at")
        for k, code in gsf.XF_CODE.items():
            self.assertRegex(dispatch, rf"scope:pick = {code} \}}\s*sr_fl_xfer_step_role = \{{ N = \$N\$ ROLE = {k} CODE = {code} \}}")
        # The hover by the step's sign: − below 6, + from 6.
        effect = _block(_block(self.sguis, "sr_fleet_xfer_step_sgui").replace("\n\t", "\n"), "effect")
        self.assertRegex(effect, r"if = \{\s*limit = \{ scope:step < 6 \}\s*custom_tooltip = sr_fl_xf_less_tt\s*\}\s*"
                                 r"else = \{\s*custom_tooltip = sr_fl_xf_more_tt\s*\}")

    def test_the_step_self_check_logs_once_with_its_numbers(self):
        """TE_SELF_CHECK xfer_step_scope, run: OK on the first step whose code
        arrived, BROKEN on the first that arrived with none, and never both or
        twice (the flag is set before either line). Its numbers go through
        variables, set when it logs and gone after."""
        fx = _Fx(op=1, pick=1, step=6)
        fx.fleet(1, loc=2, war=(5, 5))
        fx.choose(0, war=2)
        fx.effect("sr_fl_by_op", DO="xfer_step")
        fx.effect("sr_fl_by_op", DO="xfer_step")
        self.assertEqual(fx.vars["sr_det_amt_war"], _fxn(4))
        self.assertEqual(len(fx.logs), 1)
        line, read = fx.logs[0]
        self.assertTrue(line.startswith('"TE_SELF_CHECK OK xfer_step_scope'), line)
        self.assertEqual(read, {"sr_xf_chk_slot": _fxn(1), "sr_xf_chk_role": _fxn(1), "sr_xf_chk_amount": _fxn(3)})
        self.assertFalse([k for k in fx.vars if k.startswith("sr_xf_chk_")])
        fx = _Fx(op=3, pick=6, step=11)   # no step code: the third scope didn't arrive
        fx.fleet(3, loc=2, marines=2, war=(5, 5), carrier=(1, 1))
        fx.effect("sr_fl_by_op", DO="xfer_step")
        fx.scopes["step"] = _fxn(6)
        fx.effect("sr_fl_by_op", DO="xfer_step")
        self.assertEqual([(line[:40], read) for line, read in fx.logs],
                         [('"TE_SELF_CHECK BROKEN xfer_step_scope (a', {"sr_xf_chk_slot": _fxn(3), "sr_xf_chk_role": _fxn(6)})])
        self.assertFalse([k for k in fx.vars if k.startswith("sr_xf_chk_")])

    def test_the_amounts_shown_and_moved_are_held_to_the_slot(self):
        """A battle or a repair under an open popup: what is shown, and what a
        transfer moves, is never more than the slot has (Review Focus 3)."""
        for n in range(1, gsf.SLOTS + 1):
            for k in gsf.XF_KEYS:
                with self.subTest(slot=n, key=k):
                    body = _block(self.values, f"sr_fl_{n}_xf_{k}")
                    if k in {r.key for r in gsf.ROLES}:
                        # A ship role's amount is whole unless it is all the role has
                        # (review, 2026-12-05): the floor comes after the bounds.
                        whole = (f"if = {{ limit = {{ has_variable = sr_det_amt_{k} }} if = {{ limit = {{ "
                                 f"var:sr_det_amt_{k} < {{ value = sr_fl_{n}_{k}_value subtract = 0.001 }} }} "
                                 f"floor = yes }} }}")
                        self.assertTrue(body.rstrip().endswith(whole), body)
                        body = re.sub(r"(?m)^\s*#.*\n", "", body.rstrip()[:-len(whole)])
                    # The marines between the room's bounds, which lie within 0 and all.
                    most, least = ((f"sr_fl_{n}_xf_marines_most", f"sr_fl_{n}_xf_marines_least") if k == "marines"
                                   else (f"sr_fl_{n}_{k}_value", "0"))
                    self.assertRegex(body, rf"if = \{{ limit = \{{ has_variable = sr_det_amt_{k} \}} value = var:sr_det_amt_{k} \}}"
                                           rf"\s*max = {most}\s*min = {least}\s*$")
                    if k == "marines":
                        self.assertRegex(_block(self.values, most), rf"\s*max = sr_fl_{n}_marines_value\s*min = 0\s*$")
                        self.assertRegex(_block(self.values, least), rf"\s*min = 0\s*max = {most}\s*$")
                    disp = _raw(gsf.ROOT / gsf.DISPLAY_OUT)
                    moved = "xf_marines_moved" if k == "marines" else f"xf_{k}"
                    self.assertIn(f"sr_disp_fl_{n}_xf_{k} = {{ value = sr_fl_{n}_{moved} }}", disp)

    def test_with_every_ship_going_the_marines_row_shows_all_of_them_and_its_keys_grey(self):
        """Review minor 1: the Move cell agrees with Stays and Other fleet, and
        − and + say why they do nothing."""
        fx = _Fx(op=1, pick=6, step=1)
        fx.fleet(1, loc=2, marines=4, war=(2, 2), carrier=(2, 2))
        fx.fleet(3, loc=2, carrier=(2, 2))
        fx.choose(3, war=1, carrier=1, marines=3)   # the room allows 2 to 4
        self.assertEqual([fx.num(f"sr_disp_fl_1_xf_{c}marines") for c in ("", "stay_", "there_")], [_fxn(3), _fxn(1), _fxn(3)])
        self.assertEqual(fx.refusals("sr_fleet_xfer_step_sgui"), [])
        fx.choose(3, war=2, carrier=2, marines=1)
        self.assertEqual([fx.num(f"sr_disp_fl_1_xf_{c}marines") for c in ("", "stay_", "there_")], [_fxn(4), 0, _fxn(4)])
        self.assertEqual(fx.refusals("sr_fleet_xfer_step_sgui"), ["sr_fl_xf_marines_follow_tt"])
        fx.scopes["pick"] = _fxn(1)
        self.assertEqual(fx.refusals("sr_fleet_xfer_step_sgui"), [])
        # The hand-written gate names the marines' code the generator gives them.
        self.assertEqual(gsf.XF_CODE["marines"], 6)
        self.assertIn("limit = { scope:pick = 6 }", _block(self.sguis, "sr_fleet_xfer_step_sgui"))

    def test_opening_resets_the_amounts(self):
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                body = _block(self.effects, f"sr_fl_{n}_xfer_open_now")
                for k in gsf.XF_KEYS:
                    if k in gsf.XF_OPEN_ZERO:
                        # colony ship strength opens at 0 (colony ships § 14, decision 9)
                        self.assertIn(f"set_variable = {{ name = sr_det_amt_{k} value = 0 }}", body)
                        continue
                    self.assertIn(f"set_variable = {{ name = sr_det_amt_{k} value = {{ value = sr_fl_{n}_{k}_value "
                                  "multiply = 0.5 round = yes } }", body)
                self.assertRegex(body, r"^\s*set_variable[^\n]*\n\s*(?:set_variable[^\n]*\n\s*)*if = \{\s*"
                                       r"limit = \{ sr_fl_has_free_slot = yes \}\s*set_variable = \{ name = sr_det_to value = 0 \}")
                self.assertEqual(sorted(int(m) for m in re.findall(r"name = sr_det_to value = (\d)", body)),
                                 [0, *gsf._others(n)])
        self.assertRegex(self.effects, r"(?m)^sr_fl_xfer_open_at = \{ sr_fl_\$N\$_xfer_open_now = yes \}")
        rows = self.rows
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                row = re.findall(r"te_sr_fleet_row = \{.*?\n\t\t\}\n", rows, re.S)[n - 1]
                button = _enclosing_at(row, row.index('blockoverride "fl_transfer_button" {') + 5,
                                    'blockoverride "fl_transfer_button" {')
                self.assertIn("enabled = \"[GetScriptedGui('sr_fleet_xfer_open_sgui').IsValid(", button)
                self.assertIn("onclick = \"[GetScriptedGui('sr_fleet_xfer_open_sgui').Execute(", button)
                self.assertIn(f"onclick = \"[GetVariableSystem.Set('te_popup', 'sr_xfer_{n}')]\"", button)
                self.assertIn("IsValidTooltip", button)
                self.assertNotIn("sr_fleet_merge_sgui", row)
                self.assertNotIn("sr_fleet_detach_sgui", row)

    def test_the_popup_holds_its_rows(self):
        """The rows' minimum width plus the window's margins, the list's and a
        scrollbar (128, as the colony target popup's 760 = 632 + 128)."""
        widget = _raw(ROOT / "gui/journal_entry_widgets/space_race_widget.gui")
        popup = _enclosing_at(widget, widget.index("type te_sr_xfer_popup = te_ui_popup {") + 5, "type te_sr_xfer_popup = te_ui_popup {")
        width = int(re.search(r'blockoverride "popup_size" \{\s*size = \{ (\d+) \d+ \}', popup).group(1))
        body = self.rows[self.rows.index("type te_sr_xfer_popup_body"):]
        rows = int(re.search(r"minimumsize = \{ (\d+) -1 \}", body).group(1))
        self.assertGreaterEqual(width, rows + 128)
        for type_name in ("te_sr_xf_role_row", "te_sr_xf_head_row", "te_sr_xf_to_line", "te_sr_xf_go_row"):
            with self.subTest(row=type_name):
                cells = _enclosing_at(widget, widget.index(f"type {type_name} = ") + 5, f"type {type_name} = ")
                if type_name == "te_sr_xf_go_row":
                    self.assertIn(f"size = {{ {rows} 38 }}", cells)
                    # the button itself centered, not only its label
                    self.assertRegex(cells, r"button = \{\s*using = default_button_action\s*size = \{ \d+ \d+ \}\s*"
                                            r"parentanchor = center\s*block \"xf_go_btn\"")
                    continue
                sizes = [int(w) for w in re.findall(r"size = \{ (\d+) \d+ \}", cells)]
                if type_name == "te_sr_xf_role_row":   # the buttons sit in their 28-wide widgets
                    sizes = [w for w in sizes if w != 26]
                if type_name == "te_sr_xf_to_line":    # Into, then a line of three buttons
                    button = _enclosing_at(widget, widget.index("type te_sr_xf_to_button = ") + 5, "type te_sr_xf_to_button = ")
                    sizes += 3 * [int(re.search(r"size = \{ (\d+) 26 \}", button).group(1))]
                    self.assertEqual(sum(sizes) + 3 * 4 + 2 * 4, rows)
                    continue
                self.assertEqual(sum(sizes) + (len(sizes) - 1) * 4 + 2 * 4, rows)

    def test_the_target_buttons_list_the_new_slot_and_fleets_at_the_location(self):
        for n, body in self.bodies.items():
            with self.subTest(slot=n):
                line = _instances(body, "te_sr_xf_to_line")
                self.assertEqual(len(line), 1)
                buttons = _instances(line[0], "te_sr_xf_to_button")
                picks = [int(_SCOPES.search(b).group(2)) for b in buttons]
                self.assertEqual(picks, [0, *gsf._others(n)])
                for pick, b in zip(picks, buttons):
                    # Shown on a display value, never the scripted GUI's IsShown (review I1).
                    self.assertNotIn("IsShown(", b)
                    shown = re.findall(r'(?m)^\s*visible = "([^"]*)"', b)
                    self.assertEqual(shown, [] if pick == 0 else
                                     [f"[EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_fl_{n}_xf_here_{pick}'), "
                                      "'(CFixedPoint)1' )]"])
                    enabled = re.search(r'(?m)^\s*enabled = "\[GetScriptedGui\(\'(\w+)\'\)\.IsValid\(', b)
                    self.assertEqual(enabled.group(1), "sr_fleet_xfer_to_sgui")
                    label = "je_space_race_widget_xf_new" if pick == 0 else f"je_space_race_widget_xf_to_{pick}"
                    self.assertIn(f'text = "{label}"', b)
                    self.assertEqual({(int(m.group(1)), int(m.group(2))) for m in _SCOPES.finditer(b)}, {(n, pick)})
                # A line with no fleet here hides (New fleet's always shows).
                lines = _instances(line[0], "flowcontainer")
                self.assertEqual(len(lines), 3)
                self.assertNotRegex(lines[0].split("te_sr_xf_to_button")[0], r"(?m)^\s*visible =")
                for ln in lines[1:]:
                    head = ln.split("te_sr_xf_to_button")[0]
                    self.assertEqual(sorted(int(x) for x in re.findall(rf"sr_disp_fl_{n}_xf_here_(\d)", head)),
                                     sorted(int(_SCOPES.search(b).group(2)) for b in _instances(ln, "te_sr_xf_to_button")))
                here = _block(self.triggers, f"sr_fl_{n}_xf_pick_here")
                self.assertEqual(sorted(int(m) for m in re.findall(r"scope:pick = (\d)", here)), gsf._others(n))
                for m in gsf._others(n):
                    self.assertIn(f"AND = {{ scope:pick = {m} has_variable = sr_fl_{m}_loc has_variable = sr_fl_{n}_loc "
                                  f"var:sr_fl_{m}_loc = var:sr_fl_{n}_loc }}", here)
        to = _block(self.sguis, "sr_fleet_xfer_to_sgui").replace("\n\t", "\n")
        self.assertNotIn("scope:", _block(to, "is_shown"))
        self.assertRegex(_block(to, "is_valid"), r"trigger_if = \{\s*limit = \{ NOT = \{ scope:pick = 0 \} \}\s*custom_tooltip = \{\s*"
                                                 r"text = sr_fl_xf_pick_here_tt\s*sr_fl_op_check = \{ TEST = xf_pick_here \}")
        setter = _block(self.effects, "sr_xf_set_to")
        for m in range(0, gsf.SLOTS + 1):
            self.assertRegex(setter, rf"scope:pick = {m} \}}\s*set_variable = \{{ name = sr_det_to value = {m} \}}")
        chosen = _block(self.triggers, "sr_xf_pick_chosen")
        for m in range(0, gsf.SLOTS + 1):
            self.assertIn(f"AND = {{ scope:pick = {m} sr_det_to_value = {m} }}", chosen)

    def test_into_greys_what_it_can_t_choose(self):
        """Into, run: a fleet here, never the one already chosen; a new fleet with
        a slot free; a fleet elsewhere hides (its display value) and greys."""
        fx = _Fx(op=1)
        fx.fleet(1, loc=2, war=(4, 4))
        fx.fleet(3, loc=2, war=(1, 1))
        fx.fleet(4, loc=5, war=(1, 1))
        fx.choose(0)
        verdicts = {}
        for pick in (0, 3, 4):
            fx.scopes["pick"] = _fxn(pick)
            verdicts[pick] = fx.refusals("sr_fleet_xfer_to_sgui")
        self.assertEqual(verdicts, {0: ["sr_fl_xf_not_chosen_tt"], 3: [], 4: ["sr_fl_xf_pick_here_tt"]})
        self.assertEqual({m: fx.num(f"sr_disp_fl_1_xf_here_{m}") for m in gsf._others(1)},
                         {m: _fxn(1) if m == 3 else 0 for m in gsf._others(1)})
        fx.scopes["pick"] = _fxn(3)
        fx.effect("sr_xf_set_to")
        self.assertEqual(fx.vars["sr_det_to"], _fxn(3))
        self.assertEqual(fx.refusals("sr_fleet_xfer_to_sgui"), ["sr_fl_xf_not_chosen_tt"])
        for n in range(5, gsf.SLOTS + 1):
            fx.fleet(n, loc=7, war=(1, 1))
        fx.fleet(2, loc=7, war=(1, 1))
        fx.scopes["pick"] = 0
        self.assertEqual(fx.refusals("sr_fleet_xfer_to_sgui"), ["sr_fl_xf_free_slot_tt"])

    def test_the_popup_s_buttons_act_only_on_a_fleet_here(self):
        """Each is_valid starts at the fleet's location, so a stale slot greys
        (Review Focus 1), and every reason line is a direct child."""
        for name in ("sr_fleet_xfer_open_sgui", "sr_fleet_xfer_step_sgui", "sr_fleet_xfer_to_sgui"):
            with self.subTest(sgui=name):
                valid = _block(_block(self.sguis, name).replace("\n\t", "\n"), "is_valid")
                self.assertRegex(valid, r"^\s*custom_tooltip = \{\s*text = sr_fl_not_at_location_tt\s*"
                                        r"sr_fl_op_check = \{ TEST = at_location \}\s*\}")
        opener = _block(self.sguis, "sr_fleet_xfer_open_sgui")
        self.assertIn("sr_fl_op_check = { TEST = can_transfer }", opener)
        self.assertIn("saved_scopes = { op pick step }", _block(self.sguis, "sr_fleet_xfer_step_sgui"))
        for n in range(1, gsf.SLOTS + 1):
            self.assertIn(f"sr_fl_{n}_can_transfer = {{ OR = {{ sr_fl_{n}_can_merge = yes sr_fl_{n}_can_detach = yes }} }}",
                          self.triggers)

    def test_merge_and_detach_are_gone_from_the_panel(self):
        """The popup took them in, and their effects went with them (#1298: no
        caller was left; the AI never had one)."""
        self.assertNotIn("sr_fleet_merge_sgui", self.sguis)
        self.assertNotIn("sr_fleet_detach_sgui", self.sguis)
        for pattern in (r"(?m)^sr_fl_merge = \{", r"(?m)^sr_fl_detach = \{", r"(?m)^sr_fl_merge_at = \{",
                        r"(?m)^sr_fl_detach_at = \{", r"(?m)^sr_fl_\d_merge_now = \{", r"(?m)^sr_fl_\d_detach_now = \{"):
            with self.subTest(pattern=pattern):
                self.assertNotRegex(self.effects, pattern)
        self.assertFalse({"merge", "detach"} & set(gsf.SLOT_ACTIONS))


class TransferTest(unittest.TestCase):
    """Transfer itself (UI pass design § 6): slot N's chosen share of each role,
    now and at full by the one share, and its marines, into a new fleet
    (Detach's shape) or one of ours there (Merge's rules); the refusals on
    the button match what the effect assumes."""

    @classmethod
    def setUpClass(cls):
        cls.effects = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        cls.sguis = _strip(_raw(SGUIS))
        cls.new = _block(cls.effects, "sr_fl_transfer_new")
        cls.into = _block(cls.effects, "sr_fl_transfer_into")

    def test_amounts_are_clamped_before_moving(self):
        """Each role's amount is the clamped one (sr_fl_$N$_xf_<role>, held to
        what N has), never the raw variable; it and the role's strength now are
        read before the first move (the clamp follows the variables)."""
        for name, body in (("new", self.new), ("into", self.into)):
            with self.subTest(effect=name):
                self.assertNotIn("sr_det_amt_", body)
                first_move = body.index("sr_fl_add_role_part")
                for r in gsf.ROLES:
                    for read in (f"set_local_variable = {{ name = sr_xf_amt_{r.key} value = sr_fl_$N$_xf_{r.key} }}",
                                 f"set_local_variable = {{ name = sr_xf_now_{r.key} value = sr_fl_$N$_{r.key}_value }}"):
                        self.assertLess(body.index(read), first_move)
                for read in ("sr_xf_marines value = sr_fl_$N$_xf_marines_moved", "sr_xf_ships value = sr_fl_$N$_xf_strength",
                             "sr_fl_$N$_xf_left <= 0"):
                    self.assertLess(body.index(read), first_move)
        self.assertNotIn("sr_det_amt_", _block(self.effects, "sr_fl_1_transfer_now"))

    def test_each_role_moves_its_amount_and_its_full_in_proportion(self):
        """The amount itself at the strength now; full x amount / now at full,
        multiplied first, rounded to whole hulls (the owner, 2026-12-05), never
        under the amount and never leaving fewer hulls than the strength that
        stays; all of a role as it stands when all of the fleet goes
        (TransferRunTest and WholeHullsTest run them)."""
        for name, body in (("new", self.new), ("into", self.into)):
            for r in gsf.ROLES:
                k = r.key
                with self.subTest(effect=name, role=k):
                    self.assertRegex(body, rf"limit = \{{ local_var:sr_xf_all = 1 \}}\s*"
                                           rf"if = \{{ limit = \{{ has_variable = sr_fl_\$N\$_{k} \}} sr_fl_add_role_part = \{{ N = \$M\$ "
                                           rf"VAR = {k} AMOUNT = var:sr_fl_\$N\$_{k} \}}")
                    self.assertRegex(body, rf"limit = \{{ local_var:sr_xf_amt_{k} > 0 \}}\s*"
                                           rf"set_local_variable = \{{ name = sr_xf_part value = \{{ value = sr_fl_\$N\$_{k}_full_value "
                                           rf"multiply = local_var:sr_xf_amt_{k} divide = local_var:sr_xf_now_{k} round = yes "
                                           rf"min = \{{ value = local_var:sr_xf_amt_{k} subtract = 0\.001 ceiling = yes \}} "
                                           rf"max = \{{ value = local_var:sr_xf_now_{k} subtract = local_var:sr_xf_amt_{k} "
                                           rf"subtract = 0\.001 ceiling = yes multiply = -1 add = sr_fl_\$N\$_{k}_full_value \}} \}} \}}\s*"
                                           rf"sr_fl_add_role_part = \{{ N = \$M\$ VAR = {k} AMOUNT = local_var:sr_xf_amt_{k} \}}\s*"
                                           rf"sr_fl_add_role_part = \{{ N = \$M\$ VAR = {k}_full AMOUNT = local_var:sr_xf_part \}}")
                    self.assertNotIn("sr_xf_share_", body)
            self.assertIn("set_variable = { name = sr_fl_$M$_marines value = { value = sr_fl_$M$_marines_value "
                          "add = local_var:sr_xf_marines } }", body)
            self.assertIn("set_variable = { name = sr_fl_$N$_marines value = { value = sr_fl_$N$_marines_value "
                          "subtract = local_var:sr_xf_marines min = 0 } }", body)

    def test_all_into_an_existing_fleet_clears_the_source(self):
        """All of N: every role at share 1 (a role damaged to nothing takes its
        full along), every marine, and N cleared after, as Merge did."""
        # A source left with colony ships aboard stays (colony ships design § 3.2).
        self.assertRegex(self.into, r"limit = \{ sr_fl_\$N\$_strength < sr_fl_minimum_strength "
                                    r"NOT = \{ sr_fl_\$N\$_carries_colony = yes \} \}\s*sr_fl_clear_at = \{ N = \$N\$ \}")
        self.assertLess(self.into.rindex("sr_fl_add_role_part"), self.into.index("sr_fl_clear_at = { N = $N$ }"))
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                moved = _block(_strip(_raw(gsf.ROOT / gsf.VALUES_OUT)), f"sr_fl_{n}_xf_marines_moved")
                self.assertIn(f"if = {{ limit = {{ sr_fl_{n}_xf_left <= 0 }} value = sr_fl_{n}_marines_value }}", moved)
        self.assertNotIn("sr_fl_clear_at = { N = $N$ }", self.new)

    def test_a_new_fleet_copies_location_posture_drive_and_refit(self):
        body = self.new
        clear = body.index("sr_fl_clear_at = { N = $M$ }")
        for line in ("set_variable = { name = sr_fl_$M$_loc value = var:sr_fl_$N$_loc }",
                     "set_variable = { name = sr_fl_$M$_drive value = sr_fl_$N$_drive_value }",
                     "set_variable = { name = sr_fl_$M$_posture value = { value = sr_fl_$N$_posture_value max = 2 } }",
                     "set_variable = { name = sr_fl_$M$_refit_until value = var:sr_fl_$N$_refit_until }"):
            with self.subTest(line=line):
                self.assertLess(clear, body.index(line))
                self.assertLess(body.index(line), body.index("sr_fl_add_role_part"))
        for slot in ("N", "M"):
            self.assertIn(f"set_variable = {{ name = sr_fl_${slot}$_dv value = {{ value = sr_fl_${slot}$_dv_capacity "
                          "multiply = local_var:sr_fl_dv_share } }", body)
            self.assertIn(f"set_variable = {{ name = sr_fl_${slot}$_supply value = {{ value = sr_fl_${slot}$_endurance "
                          "multiply = local_var:sr_fl_supply_share } }", body)
        self.assertIn("sr_loc_rebuild = yes", body)

    def test_into_a_fleet_keeps_merge_s_rules(self):
        """The slower drive, the later refit and the lower shares, only with ships
        joining; marines alone change none of it."""
        ships = _block("x = {" + self.into.split("limit = { local_var:sr_xf_ships > 0 }", 1)[1], "x")
        self.assertIn("set_local_variable = { name = sr_xf_m_dv_share value = local_var:sr_fl_dv_share }", ships)
        self.assertIn("set_local_variable = { name = sr_xf_m_supply_share value = local_var:sr_fl_supply_share }", ships)
        self.assertIn("limit = { sr_fl_$N$_drive_value < sr_fl_$M$_drive_value }", ships)
        self.assertIn("var:sr_fl_$M$_refit_until < var:sr_fl_$N$_refit_until", ships)
        # M keeps its posture. Only a fleet of colony ships alone has none
        # (sr_fl_strip_military_at): an escort merged into it takes the posture a
        # fleet arriving there takes (review of the colony ships PR).
        self.assertEqual(re.findall(r"[^\n]*sr_fl_\$M\$_posture[^\n]*", self.into),
                         ["\t\tlimit = { NOT = { has_variable = sr_fl_$M$_posture } has_variable = sr_fl_$M$_loc "
                          "sr_fl_$M$_strength >= sr_fl_minimum_strength }"])
        self.assertIn("\t\tsr_fl_arrival_posture_at = { N = $M$ }\n", self.into)
        self.assertIn("set_variable = { name = sr_fl_$M$_dv value = { value = sr_fl_$M$_dv_capacity "
                      "multiply = local_var:sr_xf_m_dv_share } }", self.into)

    def test_each_slot_pair_is_generated_once(self):
        """9 × 8 into a fleet there, and 9 × 8 into the lowest empty slot."""
        for kind in ("new", "into"):
            calls = re.findall(rf"sr_fl_transfer_{kind} = \{{ N = (\d) M = (\d) \}}", self.effects)
            with self.subTest(kind=kind):
                self.assertEqual(sorted(calls), sorted((str(n), str(m)) for n in range(1, gsf.SLOTS + 1) for m in gsf._others(n)))
        for n in range(1, gsf.SLOTS + 1):
            body = _block(self.effects, f"sr_fl_{n}_transfer_now")
            with self.subTest(slot=n):
                self.assertRegex(body, r"^\s*if = \{\s*limit = \{ sr_det_to_value = 0 \}")
                for m in gsf._others(n):
                    self.assertIn(f"limit = {{ sr_det_to_value = {m} has_variable = sr_fl_{m}_loc has_variable = sr_fl_{n}_loc "
                                  f"var:sr_fl_{m}_loc = var:sr_fl_{n}_loc }}\n\t\tsr_fl_transfer_into = {{ N = {n} M = {m} }}", body)
        self.assertRegex(self.effects, r"(?m)^sr_fl_transfer_at = \{ sr_fl_\$N\$_transfer_now = yes \}")

    def test_the_refusals(self):
        """Each refusal is its own line, a direct child of is_valid or of the
        trigger_if on where it goes, so a greyed Transfer names it."""
        valid = _block(_block(self.sguis, "sr_fleet_transfer_sgui").replace("\n\t", "\n"), "is_valid")
        top = [m.group(1) for m in re.finditer(r"(?m)^\t(\w+) = \{", valid)]
        self.assertEqual(top, ["custom_tooltip", "custom_tooltip", "trigger_if", "trigger_else", "custom_tooltip"])
        texts = re.findall(r"text = (\w+)\s*([^\n]*\n[^\n]*)", valid)
        self.assertEqual([t for t, _ in texts],
                         ["sr_fl_not_at_location_tt", "sr_fl_xf_moves_tt", "sr_fl_xf_free_slot_tt", "sr_fl_xf_new_min_tt",
                          "sr_fl_xf_keeps_tt", "sr_fl_xf_partner_here_tt", "sr_fl_xf_keeps_or_all_tt",
                          # colony ships (Stage 3): an escort left too weak. Colony ship
                          # strength joins any fleet (§ 14), so no stage line
                          "sr_fl_xf_there_ok_tt", "sr_fl_xf_room_tt"])
        self.assertRegex(valid, r"trigger_if = \{\s*limit = \{ sr_det_to_value = 0 \}")
        for test in ("xf_moves", "xf_new_min", "xf_keeps", "xf_partner_here", "xf_keeps_or_all",
                     "xf_there_ok", "xf_room"):
            self.assertIn(f"sr_fl_op_check = {{ TEST = {test} }}", valid)
        effect = _block(_block(self.sguis, "sr_fleet_transfer_sgui").replace("\n\t", "\n"), "effect")
        self.assertRegex(effect, r"custom_tooltip = sr_fl_xf_transfer_tt\s*hidden_effect = \{\s*sr_fl_by_op = \{ DO = transfer \}")
        n = 4
        t = self.triggers
        # A new fleet: the minimum strength stays and goes, or none of it with colony
        # ships (a fleet of them alone; colony ships Stage 3).
        self.assertIn(f"sr_fl_{n}_xf_keeps = {{ OR = {{ sr_fl_{n}_xf_left >= sr_fl_minimum_strength "
                      f"AND = {{ sr_fl_{n}_xf_left <= 0 sr_fl_{n}_xf_stay_colony_strength >= 1 }} }} }}", t)
        self.assertIn(f"sr_fl_{n}_xf_keeps_or_all = {{ OR = {{ sr_fl_{n}_xf_left >= sr_fl_minimum_strength sr_fl_{n}_xf_left <= 0 }} }}", t)
        self.assertIn(f"sr_fl_{n}_xf_new_min = {{ OR = {{ sr_fl_{n}_xf_strength >= sr_fl_minimum_strength "
                      f"AND = {{ sr_fl_{n}_xf_strength <= 0 sr_fl_{n}_xf_colony_strength >= 1 }} }} }}", t)
        room = _block(t, f"sr_fl_{n}_xf_room")
        self.assertIn(f"sr_fl_{n}_xf_there_marines <= sr_fl_{n}_xf_there_room", room)
        self.assertIn(f"OR = {{ sr_fl_{n}_xf_left <= 0 sr_fl_{n}_xf_stay_over <= sr_fl_{n}_xf_now_over }}", room)
        partner = _block(t, f"sr_fl_{n}_xf_partner_here")
        self.assertEqual(sorted(int(m) for m in re.findall(r"sr_det_to_value = (\d)", partner)), gsf._others(n))

    def test_the_button_closes_the_popup(self):
        rows = _raw(gsf.ROOT / gsf.GUI_OUT)
        body = rows[rows.index("type te_sr_xfer_popup_body"):]
        go = _instances(body, "te_sr_xf_go_row")
        self.assertEqual(len(go), gsf.SLOTS)
        for n, row in enumerate(go, start=1):
            with self.subTest(slot=n):
                self.assertIn(f"GetScriptedGui('sr_fleet_transfer_sgui').Execute( GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope )"
                              f".AddScope( 'op', MakeScopeValue( '(CFixedPoint){n}' ) ).End )", row)
                self.assertIn("onclick = \"[GetVariableSystem.Clear('te_popup')]\"", row)
                self.assertIn("enabled = \"[GetScriptedGui('sr_fleet_transfer_sgui').IsValid( GuiScope.SetRoot( "
                              f"JournalEntry.GetCountry.MakeScope ).AddScope( 'op', MakeScopeValue( '(CFixedPoint){n}' ) ).End )]\"", row)
                self.assertIn("IsValidTooltip", row)


# ---------------------------------------------------------------------------
# Transfer, run: the script itself in the engine's fixed point (#1286's review, I-2)
# ---------------------------------------------------------------------------

_FX_SCALE = 100_000  # the engine's values: i64 x 1e-5, every result cut toward zero
_FX_TOKEN = re.compile(r'"[^"]*"|#[^\n]*|<=|>=|!=|\?=|[{}=<>]|[^\s{}=<>#"?]+')
_FX_OPS = {"=": lambda a, b: a == b, "?=": lambda a, b: a == b, "!=": lambda a, b: a != b, "<": lambda a, b: a < b,
           "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b}


def _fxn(x):
    """A figure in fixed point."""
    return int(Decimal(str(x)) * _FX_SCALE)


def _fx_cut(p, q):
    """p / q, cut toward zero, as the engine's every operation is."""
    r = abs(p) // abs(q)
    return r if (p < 0) == (q < 0) else -r


def _fx_mul(a, b):
    return _fx_cut(a * b, _FX_SCALE)


def _fx_div(a, b):
    return _fx_cut(a * _FX_SCALE, b)


def _fx_tokens(text):
    return [t for t in _FX_TOKEN.findall(text) if not t.startswith("#")]


def _fx_parse(tokens, i=0):
    """[(key, op, value)] up to the matching '}' (value a token or a nested list)."""
    out = []
    while i < len(tokens) and tokens[i] != "}":
        if tokens[i + 1] not in _FX_OPS:  # a bare word in a list
            out.append((tokens[i], None, None))
            i += 1
            continue
        key, op = tokens[i], tokens[i + 1]
        if tokens[i + 2] == "{":
            value, i = _fx_parse(tokens, i + 3)
            i += 1
        else:
            value, i = tokens[i + 2], i + 3
        out.append((key, op, value))
    return out, i


def _fx_top_raw(text):
    """Each top-level `name = { ... }` of a file, its body's raw text (for $ARG$)."""
    out, depth, name, start = {}, 0, None, 0
    for m in _FX_TOKEN.finditer(text):
        t = m.group(0)
        if t[0] in '#"':
            continue
        if t == "{":
            start = m.end() if depth == 0 else start
            depth += 1
        elif t == "}":
            depth -= 1
            if depth == 0:
                out[name] = text[start:m.start()]
        elif depth == 0 and t not in _FX_OPS:
            name = t
    return out


class _Fx:
    """Enough of the engine to run a transfer, from the files as they are: value
    blocks applied in order (min and max clamp where they stand), variables and
    locals, if / else_if / else, triggers, scripted effects and triggers with
    their $ARG$ substituted as text, saved scopes, and a scripted GUI's is_valid
    (trigger_if / trigger_else_if / trigger_else) and effect (click).
    Every value is an integer of 1e-5 and every operation is cut toward zero:
    test_demographics_registry._Engine(truncate=True)'s model, exactly. A read of
    a variable or local never set fails, as does an argument the callee doesn't
    name or one it names and isn't given (script_argument_audit's rule)."""

    STUBS = ("sr_loc_rebuild",)  # the location records: recorded, not run
    _sources = None

    def __init__(self, **scopes):
        if _Fx._sources is None:
            values = {}
            for path in (gsf.ROOT / gsf.VALUES_OUT, gsf.ROOT / gsf.DISPLAY_OUT, FLEET_VALUES):
                values.update({k: _fx_parse(_fx_tokens(v))[0] for k, v in _fx_top_raw(_raw(path)).items()})
            triggers = {**_fx_top_raw(_raw(gsf.ROOT / gsf.TRIGGERS_OUT)), **_fx_top_raw(_raw(FLEET_TRIGGERS))}
            effects = {**_fx_top_raw(_raw(gsf.ROOT / gsf.EFFECTS_OUT)), **_fx_top_raw(_raw(FLEET_EFFECTS)),
                       **_fx_top_raw(_raw(SHIP_EFFECTS))}
            sguis = {k: _fx_parse(_fx_tokens(v))[0] for k, v in _fx_top_raw(_raw(SGUIS)).items()}
            _Fx._sources = values, triggers, effects, sguis, {}
        self.values, self.triggers, self.effects, self.sguis, self._parsed = _Fx._sources
        self.scopes = {k: _fxn(v) for k, v in scopes.items()}
        self.vars, self.locals, self.globals = {}, {}, set()
        self.calls, self.logs = [], []
        # random = { chance = X ... }: each chance rolled, in percent, and the
        # roll's outcome (fn(chance) -> bool; by default it fails).
        self.rolls = []
        self.roll = lambda chance: False

    # -- the fixtures ---------------------------------------------------------
    def fleet(self, n, loc, drive=0, posture=1, marines=0, refit=None, dv=0.5, supply=0.5, **roles):
        """Slot n at loc: each role (now, full); dv and supply as shares of its capacity."""
        self.vars[f"sr_fl_{n}_loc"] = _fxn(loc)
        for k, (now, full) in roles.items():
            self.vars[f"sr_fl_{n}_{k}"], self.vars[f"sr_fl_{n}_{k}_full"] = _fxn(now), _fxn(full)
        self.vars[f"sr_fl_{n}_drive"] = _fxn(drive)
        self.vars[f"sr_fl_{n}_posture"] = _fxn(posture)
        self.vars[f"sr_fl_{n}_marines"] = _fxn(marines)
        if refit is not None:
            self.vars[f"sr_fl_{n}_refit_until"] = _fxn(refit)
        self.vars[f"sr_fl_{n}_dv"] = _fx_mul(self.num(f"sr_fl_{n}_dv_capacity"), _fxn(dv))
        self.vars[f"sr_fl_{n}_supply"] = _fx_mul(self.num(f"sr_fl_{n}_endurance"), _fxn(supply))

    def choose(self, to, **amounts):
        """The popup's choice: sr_det_to and each amount (sr_det_amt_<key>)."""
        self.vars["sr_det_to"] = _fxn(to)
        for k, x in amounts.items():
            self.vars[f"sr_det_amt_{k}"] = _fxn(x)

    def slot(self, n):
        """Slot n's variables, as figures."""
        return {k[len(f"sr_fl_{n}_"):]: Decimal(v) / _FX_SCALE for k, v in self.vars.items() if k.startswith(f"sr_fl_{n}_")}

    def share(self, n, what):
        """Slot n's propellant (dv) or supply over its capacity now, as the transfer reads it."""
        cap = self.num(f"sr_fl_{n}_dv_capacity" if what == "dv" else f"sr_fl_{n}_endurance")
        return min(_fx_div(self.vars[f"sr_fl_{n}_{what}"], cap), _FX_SCALE)

    # -- the engine -----------------------------------------------------------
    def num(self, v):
        if isinstance(v, list):
            return self.calc(v)
        for prefix, store in (("var:", self.vars), ("local_var:", self.locals), ("scope:", self.scopes)):
            if v.startswith(prefix):
                assert v[len(prefix):] in store, f"{v} read, never set"
                return store[v[len(prefix):]]
        if v in self.values:
            return self.calc(self.values[v])
        if v in ("yes", "no"):   # a flag's value (set_variable = { name = x value = yes })
            return _FX_SCALE if v == "yes" else 0
        try:
            return _fxn(v)
        except InvalidOperation:
            raise AssertionError(f"no value {v}") from None

    def calc(self, block, acc=0):
        taken = False
        for key, _, v in block:
            if key in ("if", "else_if", "else"):
                taken = False if key == "if" else taken
                if taken or (key != "else" and not self.test(next(x for k, _, x in v if k == "limit"))):
                    continue
                taken = True
                acc = self.calc([e for e in v if e[0] != "limit"], acc)
            elif key == "round":
                q, r = divmod(abs(acc), _FX_SCALE)
                acc = (q + (2 * r >= _FX_SCALE)) * _FX_SCALE * (1 if acc >= 0 else -1)
            elif key == "ceiling":
                acc = -((-acc) // _FX_SCALE) * _FX_SCALE
            elif key == "floor":
                acc = (acc // _FX_SCALE) * _FX_SCALE
            else:
                x = self.num(v)
                if key == "value":
                    acc = x
                elif key == "add":
                    acc += x
                elif key == "subtract":
                    acc -= x
                elif key == "multiply":
                    acc = _fx_mul(acc, x)
                elif key == "divide":
                    assert x != 0, "a division by zero"
                    acc = _fx_div(acc, x)
                elif key == "min":
                    acc = max(acc, x)
                elif key == "max":
                    acc = min(acc, x)
                else:
                    raise AssertionError(f"unsupported value step {key}")
        return acc

    def _body(self, table, name, args):
        given = {} if args == "yes" else {k: x for k, _, x in args}
        raw = table[name]
        for k, x in given.items():
            assert isinstance(x, str), f"{name}: argument {k} is a block"
            assert f"${k}$" in raw, f"{name} doesn't name ${k}$"
            raw = raw.replace(f"${k}$", x)
        key = (id(table), name, tuple(sorted(given.items())))
        if key not in self._parsed:
            tokens = _fx_tokens(raw)
            assert not [t for t in tokens if "$" in t and not t.startswith('"')], f"{name}: an argument missing"
            self._parsed[key] = _fx_parse(tokens)[0]
        return self._parsed[key]

    def test(self, block):
        return all(self.cond(*c) for c in block)

    def cond(self, key, op, v):
        if key == "OR":
            return any(self.cond(*c) for c in v)
        if key == "AND":
            return self.test(v)
        if key == "NOT":
            assert len(v) == 1, "NOT over more than one trigger"
            return not self.cond(*v[0])
        if key == "has_variable":
            return v in self.vars
        if key == "has_global_variable":
            return v in self.globals
        if key == "has_variable_list":
            return False
        if key == "always":
            return v == "yes"
        if key in self.triggers:
            if v in ("yes", "no"):
                return self.test(self._body(self.triggers, key, "yes")) == (v == "yes")
            return self.test(self._body(self.triggers, key, v))
        return _FX_OPS[op](self.num(key), self.num(v))

    def run(self, block):
        taken = False
        for key, _, v in block:
            if key in ("if", "else_if", "else"):
                taken = False if key == "if" else taken
                if taken or (key != "else" and not self.test(next(x for k, _, x in v if k == "limit"))):
                    continue
                taken = True
                self.run([e for e in v if e[0] != "limit"])
            elif key in ("set_variable", "set_local_variable"):
                d = {k: x for k, _, x in v}
                (self.locals if key == "set_local_variable" else self.vars)[d["name"]] = self.num(d["value"])
            elif key == "change_variable":
                d = {k: x for k, _, x in v}
                assert d["name"] in self.vars, f"change_variable on {d['name']}, never set"
                if "multiply" in d:   # attrition (sr_fl_attrition_at)
                    self.vars[d["name"]] = _fx_mul(self.vars[d["name"]], self.num(d["multiply"]))
                else:
                    self.vars[d["name"]] += self.num(d["add"]) if "add" in d else -self.num(d["subtract"])
            elif key == "change_local_variable":
                d = {k: x for k, _, x in v}
                assert d["name"] in self.locals, f"change_local_variable on {d['name']}, never set"
                self.locals[d["name"]] += self.num(d["add"]) if "add" in d else -self.num(d["subtract"])
            elif key == "custom_tooltip":
                pass   # text: a click's effect is what it writes
            elif key == "remove_variable":
                del self.vars[v]
            elif key == "set_global_variable":
                self.globals.add(dict((k, x) for k, _, x in v)["name"])
            elif key == "debug_log":
                read = re.findall(r"THIS\.Var\('(\w+)'\)", v)   # what the line reads is set when it logs
                assert all(name in self.vars for name in read), f"the line reads {read}, not all set"
                self.logs.append((v, {name: self.vars[name] for name in read}))
            elif key == "hidden_effect":
                self.run(v)
            elif key == "random":
                chance = Decimal(self.num(next(x for k, _, x in v if k == "chance"))) / _FX_SCALE
                self.rolls.append(chance)
                if self.roll(chance):
                    self.run([e for e in v if e[0] != "chance"])
            elif key in self.STUBS:
                self.calls.append(key)
                self.stub(key)
            elif key in self.effects:
                self.calls.append(key)
                self.run(self._body(self.effects, key, v))
            else:
                raise AssertionError(f"unsupported effect {key}")

    def stub(self, key):
        """A stubbed effect was called: nothing here; a subclass may model it."""

    def effect(self, name, **args):
        self.run([(name, "=", [(k, "=", str(x)) for k, x in args.items()] if args else "yes")])

    def click(self, sgui, **scopes):
        """A click on a scripted GUI's button with these saved scopes: nothing
        while its is_valid fails (the button is greyed), else its effect."""
        self.scopes = {k: _fxn(v) for k, v in scopes.items()}
        if self.refusals(sgui):
            return False
        self.run(next(v for k, _, v in self.sguis[sgui] if k == "effect"))
        return True

    def refusals(self, sgui):
        """The is_valid lines of a scripted GUI that fail: each custom_tooltip's
        text, through trigger_if / trigger_else_if / trigger_else."""
        out = []

        def walk(block):
            taken = False
            for key, op, v in block:
                if key in ("trigger_if", "trigger_else_if", "trigger_else"):
                    taken = False if key == "trigger_if" else taken
                    if taken:
                        continue
                    if key == "trigger_else" or self.test(next(x for k, _, x in v if k == "limit")):
                        taken = True
                        walk([e for e in v if e[0] != "limit"])
                elif key == "custom_tooltip":
                    if not self.test([e for e in v if e[0] != "text"]):
                        out.append(next(x for k, _, x in v if k == "text"))
                elif not self.cond(key, op, v):
                    out.append(key)

        walk(next(v for k, _, v in self.sguis[sgui] if k == "is_valid"))
        return out


class _Yards(_Fx):
    """Space Command's month and its buttons, run from the files as they are
    (OrdersRunTest): _Fx with the step's two walks of the map modelled.
    sr_sc_rate, a walk of the country's states, is a figure the test gives.
    sr_sc_pause_apply, a walk of its buildings, records the cut it would apply:
    the inputs are cut while the pause holds at an apply, and stay as they were
    between applies, as the building modifier does. step() fails if a month is
    built whose inputs were cut at any time since the step before, which is the
    rule of the review of #1287 that the modes and Orders Only's idle must keep."""

    STUBS = (*_Fx.STUBS, "sr_sc_self_check", "sr_sc_pause_apply")
    HAND_DISPLAY = ROOT / "common/script_values/sr_fleet_display_values.txt"
    _display = None

    def __init__(self, rate, ai=False):
        super().__init__()
        if _Yards._display is None:
            _Yards._display = {k: _fx_parse(_fx_tokens(v))[0] for k, v in _fx_top_raw(_raw(self.HAND_DISPLAY)).items()}
        self.values = {**self.values, **_Yards._display, "sr_sc_rate": [("value", "=", str(rate))]}
        self.rate, self.ai = _fxn(rate), ai
        self.cut = False             # the inputs' cut, as last applied
        self.cut_since_step = False  # ... on at any time since the last step's own apply

    def cond(self, key, op, v):
        if key == "is_ai":
            return (v == "yes") == self.ai
        return super().cond(key, op, v)

    def stub(self, key):
        if key == "sr_sc_pause_apply":
            self.cut = "sr_sc_paused" in self.vars
            self.cut_since_step = self.cut_since_step or self.cut

    def step(self):
        """A month's construction (sr_sc_month): what it built."""
        paid = not self.cut_since_step
        self.locals = {}
        self.effect("sr_sc_month")
        built = self.vars["sr_sc_built_last"]
        assert built == 0 or paid, "a month was built whose inputs were cut for part of it"
        assert self.cut == ("sr_sc_paused" in self.vars), "the step left the cut out of step with the pause"
        self.cut_since_step = self.cut
        return built

    def mode(self, name):
        return self.click("sr_sc_mode_sgui", op={"full": 1, "orders": 2, "paused": 3}[name])

    def order(self, role, pick):
        return self.click("sr_sc_order_sgui", op=gsf.ROLE_CODE[role], pick=pick)

    def book(self):
        return sum(v for k, v in self.vars.items() if k.startswith("sr_sc_order_"))

    def reserve(self, role=None):
        return sum(v for k, v in self.vars.items() if k.startswith("sr_reserve_" + (role or "")))

    def state(self):
        """(paused, a resume waiting, Orders Only, something on order)."""
        return ("sr_sc_paused" in self.vars, "sr_sc_resume_pending" in self.vars, "sr_sc_orders_only" in self.vars, self.book() > 0)

    def shown(self):
        """What the panel reads: Built a month's cell (0 the figure, 1 Paused, 2
        Resuming, 3 Idle) and the mode drawn selected (1 Full, 2 Orders Only, 3 Paused)."""
        return self.num("sr_disp_sc_paused") // _FX_SCALE, self.num("sr_disp_sc_mode") // _FX_SCALE


class OrdersRunTest(unittest.TestCase):
    """The orders, the modes and the month, run in the engine's fixed point from
    the files as they are (the review of #2063: OrdersTest's regexes pinned the
    script's shape and let an order that never finishes through)."""

    PLUS_1, PLUS_10, MINUS_1, CLEAR = 4, 5, 1, gsf.ORDER_CLEAR
    # (paused, resuming, Orders Only, on order): the six states and what the panel shows in each.
    BUILDING, BUILDING_ORDERS, PAUSED, RESUMING, IDLE, RESUMING_ORDERS = "S1", "S2", "S3", "S4", "S5", "S6"

    @staticmethod
    def _name(state):
        paused, resuming, orders_only, on_order = state
        if not paused:
            return None if resuming else ("S2" if orders_only else "S1")
        if not orders_only:
            return "S4" if resuming else "S3"
        if resuming:
            return "S6" if on_order else None
        return None if on_order else "S5"

    SHOWN = {"S1": (0, 1), "S2": (0, 2), "S3": (1, 3), "S4": (2, 1), "S5": (3, 2), "S6": (2, 2)}

    def test_an_order_always_finishes(self):
        """The review's case: 5 hulls at 2.499 a month left 0.00201 on order for
        good, since a share of a small remainder cuts to 0."""
        y = _Yards("2.499")
        y.mode("orders")
        for _ in range(5):
            y.order("war", self.PLUS_1)
        built = [y.step(), y.step(), y.step()]
        self.assertEqual(built[0], _fxn("2.499"))
        self.assertEqual(built[2], _fxn("0.00201"))   # the remainder the old share left behind, moved whole
        self.assertEqual(sum(built), _fxn(5))
        self.assertNotIn("sr_sc_order_war", y.vars)
        self.assertEqual(y.reserve("war"), _fxn(5))
        self.assertEqual(self._name(y.state()), self.IDLE)   # and so the yards stop buying
        self.assertEqual(y.step(), 0)

    def test_every_order_book_empties_and_no_hull_is_lost(self):
        rng = random.Random(2063)
        for _ in range(300):
            rate = Decimal(rng.randint(50_000, 600_000)) / _FX_SCALE   # 0.5 to 6 a month, to five places
            roles = rng.sample([r.key for r in gsf.ROLES], rng.randint(1, 5))
            y = _Yards(rate)
            y.mode("orders")
            wanted = {}
            for k in roles:
                wanted[k] = rng.randint(1, 20)
                for _ in range(wanted[k]):
                    y.order(k, self.PLUS_1)
            months = math.ceil(sum(wanted.values()) / rate) + 1
            with self.subTest(rate=str(rate), wanted=wanted):
                built = sum(y.step() for _ in range(months))
                self.assertEqual(y.book(), 0, "an order is still on the books")
                self.assertEqual(self._name(y.state()), self.IDLE)
                for k, n in wanted.items():
                    # Whole but for the dust an order of 0.0001 or less is dropped at.
                    self.assertLessEqual(abs(y.reserve(k) - _fxn(n)), 10 * months, k)
                self.assertEqual(built, y.reserve())   # Built a month is what reached the reserve

    def test_full_gives_the_mix_what_the_orders_leave(self):
        y = _Yards(4)
        y.order("siege", self.PLUS_1)             # weight 0 in the start mix: only an order builds it
        self.assertEqual(y.step(), _fxn(4))
        self.assertEqual({k: y.reserve(k) for k in ("siege", "war", "carrier", "tender", "rapid")},
                         {"siege": _fxn(1), "war": _fxn("1.5"), "carrier": _fxn("0.75"), "tender": _fxn("0.75"), "rapid": 0})
        self.assertEqual(self._name(y.state()), self.BUILDING)
        self.assertEqual(y.step(), _fxn(4))       # and the mix alone the month after

    def test_orders_only_builds_the_orders_alone_then_idles(self):
        y = _Yards(4)
        y.mode("orders")
        y.order("siege", self.PLUS_1)
        self.assertEqual(y.step(), _fxn(1))       # the month's other 3 are lost
        self.assertEqual(y.reserve(), _fxn(1))
        self.assertEqual(self._name(y.state()), self.IDLE)
        self.assertTrue(y.cut)                    # from this step: the coming month isn't bought
        self.assertEqual(y.shown(), self.SHOWN["S5"])

    def test_orders_share_a_short_month_in_proportion(self):
        y = _Yards(3)
        y.order("war", self.PLUS_10)
        for _ in range(5):
            y.order("carrier", self.PLUS_1)
        self.assertEqual(y.step(), _fxn(3))
        self.assertEqual((y.reserve("war"), y.reserve("carrier")), (_fxn(2), _fxn(1)))
        self.assertEqual((y.vars["sr_sc_order_war"], y.vars["sr_sc_order_carrier"]), (_fxn(8), _fxn(4)))
        self.assertEqual(y.reserve("tender"), 0)  # nothing for the mix while the orders want the month
        self.assertEqual(y.num("sr_disp_sc_order_months") // _FX_SCALE, 4)

    def test_an_order_placed_while_idle_waits_a_step(self):
        y = _Yards(4)
        y.mode("orders")
        self.assertEqual(y.step(), 0)             # nothing on order: the month builds nothing, and idles
        self.assertEqual(self._name(y.state()), self.IDLE)
        y.order("war", self.PLUS_10)
        self.assertEqual(self._name(y.state()), self.RESUMING_ORDERS)
        self.assertEqual(y.shown(), self.SHOWN["S6"])
        self.assertEqual(y.step(), 0)             # the inputs were cut: nothing built, the cut comes off
        self.assertFalse(y.cut)
        self.assertEqual(y.step(), _fxn(4))       # a month that was bought
        # The last order withdrawn while the resume waits calls it off.
        z = _Yards(4)
        z.mode("orders")
        z.step()
        z.order("war", self.PLUS_1)
        z.order("war", self.CLEAR)
        self.assertEqual(self._name(z.state()), self.IDLE)
        self.assertEqual(z.step(), 0)
        self.assertTrue(z.cut)

    def test_rearranging_orders_within_a_month_loses_none_of_it(self):
        y = _Yards(4)
        y.mode("orders")
        y.order("war", self.PLUS_10)
        y.step()
        y.order("war", self.CLEAR)                # the book is empty, and the yards still building
        self.assertEqual(self._name(y.state()), self.BUILDING_ORDERS)
        y.order("carrier", self.PLUS_10)
        self.assertEqual(y.step(), _fxn(4))
        self.assertEqual(y.reserve("carrier"), _fxn(4))

    def test_a_pause_and_its_resume(self):
        y = _Yards(4)
        y.step()
        y.mode("paused")
        self.assertTrue(y.cut)                    # at once
        self.assertEqual(y.shown(), self.SHOWN["S3"])
        self.assertEqual(y.step(), 0)
        y.mode("full")
        self.assertEqual(self._name(y.state()), self.RESUMING)
        self.assertTrue(y.cut)                    # the inputs stay cut until the step
        self.assertEqual(y.step(), 0)
        self.assertEqual(y.step(), _fxn(4))
        # Paused chosen while the resume waits calls it off; orders are kept through a pause.
        y.order("siege", self.PLUS_10)
        y.mode("paused")
        y.mode("orders")
        self.assertEqual(self._name(y.state()), self.RESUMING_ORDERS)
        y.mode("paused")
        self.assertEqual(self._name(y.state()), self.PAUSED)
        self.assertEqual(y.step(), 0)
        self.assertEqual(y.vars["sr_sc_order_siege"], _fxn(10))
        # A pause the day before the step, and a resume the day after, builds neither month.
        z = _Yards(4)
        z.step()
        z.mode("paused")
        z.mode("full")
        self.assertEqual(z.step(), 0)

    def test_the_ai_builds_in_full_whatever_it_inherits(self):
        """The review of #2063: the flag dropped after the month's build left an
        AI its first month unbuilt, and never dropped would idle it for good."""
        y = _Yards(4)
        y.mode("orders")
        y.order("war", self.PLUS_1)
        y.step()                                  # the order filled, the yards idle
        self.assertEqual(self._name(y.state()), self.IDLE)
        y.ai = True
        self.assertEqual(y.step(), 0)             # still paused: its review ends that (sr_sc_ai_pause_review)
        self.assertEqual(self._name(y.state()), self.PAUSED)
        z = _Yards(4)
        z.mode("orders")                          # building, nothing on order, handed over mid-month
        z.ai = True
        self.assertEqual(z.step(), _fxn(4))       # by the mix, this month
        self.assertEqual(self._name(z.state()), self.BUILDING)

    def test_no_sequence_of_clicks_builds_an_unpaid_month(self):
        """Seeded walks over every button and the step: step() fails on a month
        built with its inputs cut for part of it; no state outside the six is
        reached; the panel reads each state as it is; and left alone the yards
        settle where the mode says."""
        rng = random.Random(1287)
        modes, roles = ("full", "orders", "paused"), [r.key for r in gsf.ROLES]
        seen = set()
        for walk in range(150):
            rate = rng.choice(("2.499", "3.33333", "4", "7.25"))
            y = _Yards(rate)
            for _ in range(50):
                roll = rng.random()
                if roll < 0.25:
                    y.step()
                elif roll < 0.5:
                    y.mode(rng.choice(modes))
                elif roll < 0.9:
                    y.order(rng.choice(roles), rng.choice((self.PLUS_1, self.PLUS_1, self.PLUS_10, self.MINUS_1, 2, self.CLEAR)))
                else:
                    y.click("sr_sc_mix_sgui", op=rng.randint(1, 5), pick=rng.randint(1, 2))
                name = self._name(y.state())
                self.assertIsNotNone(name, f"walk {walk}: an unreachable state {y.state()}")
                self.assertEqual(y.shown(), self.SHOWN[name], f"walk {walk}: {name}")
                self.assertTrue(all(v >= 0 for k, v in y.vars.items() if k.startswith(("sr_sc_order_", "sr_reserve_", "sr_sc_mix_"))))
                seen.add(name)
            # Left alone: Paused stays paused; Full builds every month from the
            # second step on; Orders Only works its book off and idles.
            start = self._name(y.state())
            with self.subTest(walk=walk, start=start):
                if start == "S3":
                    self.assertEqual([y.step(), y.step()], [0, 0])
                    self.assertEqual(self._name(y.state()), "S3")
                elif start in ("S1", "S4"):
                    y.step()
                    for built in (y.step(), y.step()):
                        # The month's rate, less at most a cut of 0.00001 a role's share.
                        self.assertLessEqual(built, _fxn(rate))
                        self.assertGreaterEqual(built, _fxn(rate) - len(roles))
                    self.assertEqual(self._name(y.state()), "S1")
                else:
                    for _ in range(math.ceil(Decimal(y.book()) / _fxn(rate)) + 3):
                        y.step()
                    self.assertEqual(y.book(), 0)
                    self.assertEqual(self._name(y.state()), "S5")
                    self.assertTrue(y.cut)
        self.assertEqual(seen, set(self.SHOWN))   # the walks reached all six


class TransferRunTest(unittest.TestCase):
    """Transfer run as the engine runs it, in fixed point (#1286's review, I-2):
    what each fleet holds after, and the refusals' verdicts. From the scripted
    GUI's own effect, sr_fl_by_op = { DO = transfer } with scope:op."""

    def go(self, fx, n):
        fx.scopes["op"] = _fxn(n)
        self.assertEqual(fx.refusals("sr_fleet_transfer_sgui"), [], "Transfer greyed")
        fx.effect("sr_fl_by_op", DO="transfer")

    def roles(self, fx, n):
        s = fx.slot(n)
        return {r.key: (s.get(r.key), s.get(f"{r.key}_full")) for r in gsf.ROLES if r.key in s or f"{r.key}_full" in s}

    def test_part_of_a_fleet_into_a_new_one(self):
        """The lowest empty slot; the amounts exactly; the location, the drive,
        the refit; a source closing in leaves the new fleet at Stand off (owner,
        2026-10-31); both fleets N's shares of their new capacities, with the
        tenders moving (so both capacities change)."""
        fx = _Fx()
        fx.fleet(1, loc=3, drive=1, posture=3, refit=500, dv=0.5, supply=0.6, war=(6, 6), tender=(2, 2))
        fx.fleet(3, loc=3, war=(1, 1))
        fx.choose(0, war=3, tender=2)
        dv, supply = fx.share(1, "dv"), fx.share(1, "supply")
        caps = {n: (fx.num(f"sr_fl_{n}_dv_capacity"), fx.num(f"sr_fl_{n}_endurance")) for n in (1, 2)}
        self.go(fx, 1)
        self.assertEqual(self.roles(fx, 2), {"war": (3, 3), "tender": (2, 2)})
        self.assertEqual(self.roles(fx, 1), {"war": (3, 3), "tender": (0, 0)})
        new = fx.slot(2)
        self.assertEqual((new["loc"], new["drive"], new["posture"], new["refit_until"], new["marines"]), (3, 1, 2, 500, 0))
        for n in range(4, gsf.SLOTS + 1):
            self.assertEqual(fx.slot(n), {}, f"slot {n}")
        for n in (1, 2):
            cap, end = fx.num(f"sr_fl_{n}_dv_capacity"), fx.num(f"sr_fl_{n}_endurance")
            self.assertNotEqual((cap, end), caps[n])
            self.assertEqual(fx.vars[f"sr_fl_{n}_dv"], _fx_mul(cap, dv), n)
            self.assertEqual(fx.vars[f"sr_fl_{n}_supply"], _fx_mul(end, supply), n)
        self.assertEqual(fx.calls[-1], "sr_loc_rebuild")

    def test_a_new_fleet_from_one_at_station_or_stand_off_keeps_its_posture(self):
        for posture in (1, 2):
            fx = _Fx()
            fx.fleet(1, loc=3, posture=posture, war=(6, 6))
            fx.choose(0, war=3)
            self.go(fx, 1)
            self.assertEqual(fx.slot(2)["posture"], posture)

    def test_part_of_a_fleet_into_another(self):
        """Merge's rules with ships joining: the slower drive, the later refit, the
        lower of each share; the other fleet keeps its posture; the source keeps
        its own shares, of its new capacities (its tenders gone, both change)."""
        fx = _Fx()
        fx.fleet(4, loc=5, drive=1, posture=2, refit=600, dv=0.9, supply=0.3, war=(4, 4), tender=(2, 2))
        fx.fleet(7, loc=5, drive=2, posture=1, dv=0.4, supply=0.8, war=(5, 5))
        fx.choose(7, war=2, tender=2)
        n_dv, n_supply, m_dv, m_supply = fx.share(4, "dv"), fx.share(4, "supply"), fx.share(7, "dv"), fx.share(7, "supply")
        self.assertGreater(n_dv, m_dv)
        self.assertLess(n_supply, m_supply)
        n_end = fx.num("sr_fl_4_endurance")
        self.go(fx, 4)
        self.assertEqual(self.roles(fx, 7), {"war": (7, 7), "tender": (2, 2)})
        self.assertEqual(self.roles(fx, 4), {"war": (2, 2), "tender": (0, 0)})
        m = fx.slot(7)
        self.assertEqual((m["drive"], m["refit_until"], m["posture"]), (1, 600, 1))
        self.assertEqual(fx.vars["sr_fl_7_dv"], _fx_mul(fx.num("sr_fl_7_dv_capacity"), m_dv))
        self.assertEqual(fx.vars["sr_fl_7_supply"], _fx_mul(fx.num("sr_fl_7_endurance"), n_supply))
        self.assertEqual(fx.vars["sr_fl_4_dv"], _fx_mul(fx.num("sr_fl_4_dv_capacity"), n_dv))
        self.assertNotEqual(fx.num("sr_fl_4_endurance"), n_end)
        self.assertEqual(fx.vars["sr_fl_4_supply"], _fx_mul(fx.num("sr_fl_4_endurance"), n_supply))
        self.assertEqual(fx.calls[-1], "sr_loc_rebuild")

    def test_a_faster_fleet_or_a_later_refit_joining_changes_neither(self):
        fx = _Fx()
        fx.fleet(4, loc=5, drive=3, refit=300, war=(4, 4))
        fx.fleet(7, loc=5, drive=1, refit=600, war=(5, 5))
        fx.choose(7, war=2)
        self.go(fx, 4)
        self.assertEqual((fx.slot(7)["drive"], fx.slot(7)["refit_until"]), (1, 600))

    def test_all_of_a_fleet_into_another_with_a_role_damaged_to_nothing(self):
        """Every role goes, the one damaged to 0 now with its full strength, and
        the source is cleared, as Merge did; an amount past what it has moves no more."""
        fx = _Fx()
        fx.fleet(2, loc=4, drive=2, war=(0, 2), rapid=(3, 3))
        fx.fleet(5, loc=4, drive=3, war=(1, 1))
        fx.choose(5, war=1, rapid=5)
        self.go(fx, 2)
        self.assertEqual(self.roles(fx, 5), {"war": (1, 3), "rapid": (3, 3)})
        self.assertEqual(fx.slot(5)["drive"], 2)
        self.assertEqual(fx.slot(2), {})

    def test_a_wreck_s_full_strength_goes_into_another_fleet(self):
        """All of a fleet damaged to 0 now, no marines: its full strength counts as
        something moving, as Merge allowed (owner, 2026-10-31), and joins as ships do."""
        fx = _Fx()
        fx.fleet(2, loc=4, drive=1, war=(0, 2))
        fx.fleet(5, loc=4, drive=3, war=(1, 1))
        fx.choose(5)
        self.go(fx, 2)
        self.assertEqual(self.roles(fx, 5), {"war": (1, 3)})
        self.assertEqual(fx.slot(5)["drive"], 1)
        self.assertEqual(fx.slot(2), {})

    def test_marines_alone(self):
        """Nothing but the marines changes: no drive, refit or share."""
        fx = _Fx()
        fx.fleet(1, loc=6, drive=0, refit=700, marines=4, dv=0.2, war=(1, 1), carrier=(2, 2))
        fx.fleet(2, loc=6, drive=3, dv=0.5, supply=0.5, carrier=(3, 3))
        fx.choose(2, marines=2)
        before = dict(fx.vars)
        self.go(fx, 1)
        self.assertEqual((fx.slot(1)["marines"], fx.slot(2)["marines"]), (2, 2))
        for k in ("sr_fl_2_drive", "sr_fl_2_dv", "sr_fl_2_supply", "sr_fl_2_carrier", "sr_fl_2_carrier_full",
                  "sr_fl_1_war", "sr_fl_1_carrier", "sr_fl_1_dv"):
            self.assertEqual(fx.vars[k], before[k], k)
        self.assertNotIn("sr_fl_2_refit_until", fx.vars)

    def _colony(self, fx, n, strength, **marks):
        fx.vars.update({f"sr_fl_{n}_colony_strength": _fxn(strength),
                        **{f"sr_fl_{n}_{k}": _fxn(v) for k, v in marks.items()}})

    def test_colony_ships_split_off_into_a_fleet_of_their_own(self):
        """Colony ships Stage 3 (§ 3.2), Transfer's colony row, in colony ship
        strength (§ 14): 900 of 1,350 out of an escorted programme fleet into a
        new fleet, which takes no site, as colony ships alone; the escort keeps
        the 450 left and its strength, and gives up its site and its errand's
        marks."""
        fx = _Fx()
        fx.fleet(1, loc=3, war=(6, 6))
        self._colony(fx, 1, 1350, colony_site=12, cf_wait=10, cf_prey=1)
        fx.choose(0, colony_strength=900)
        self.go(fx, 1)
        new, old = fx.slot(2), fx.slot(1)
        self.assertEqual((new["colony_strength"], new["loc"]), (900, 3))
        self.assertNotIn("colony_site", new)
        self.assertEqual(new.get("war", 0), 0)
        self.assertEqual((new["stance"], new.get("posture")), (1, None))   # Avoid, no posture: colony ships alone
        self.assertEqual((old["colony_strength"], old["war"]), (450, 6))
        for k in ("colony_site", "cf_wait", "cf_prey"):
            self.assertNotIn(k, old)
        self.assertEqual(fx.calls[-1], "sr_loc_rebuild")

    def test_colony_ship_strength_joins_any_fleet(self):
        """§ 14: strength has no stage, so any amount joins any fleet here (the
        stage line, sr_fl_xf_stage_tt, went)."""
        fx = _Fx()
        fx.fleet(1, loc=3, war=(6, 6))
        self._colony(fx, 1, 900)
        fx.fleet(2, loc=3, war=(4, 4))
        self._colony(fx, 2, 300)
        fx.choose(2, colony_strength=450)
        fx.scopes["op"] = _fxn(1)
        self.assertEqual(fx.refusals("sr_fleet_transfer_sgui"), [])
        self.go(fx, 1)
        self.assertEqual((fx.slot(1)["colony_strength"], fx.slot(2)["colony_strength"]), (450, 750))
        # all of it into a warfleet: it keeps its stance, and the source is gone
        fx = _Fx()
        fx.fleet(1, loc=3, war=(6, 6))
        self._colony(fx, 1, 900, colony_site=12)
        fx.fleet(2, loc=3, posture=3, war=(4, 4))
        fx.choose(2, war=6, colony_strength=900)
        self.go(fx, 1)
        self.assertEqual((fx.slot(2)["colony_strength"], fx.slot(2)["posture"]), (900, 3))
        self.assertNotIn("colony_site", fx.slot(2))
        self.assertEqual(fx.slot(1), {})

    def test_the_receiving_programme_fleet_gives_up_its_errand(self):
        """Review of colony ships Stage 3, finding 6 F: colony ships moved into a
        programme fleet (one waiting at its location under an enemy fleet, its
        site kept) make it the player's: its site and its errand's marks go, so
        it founds nowhere by itself and leaves the inbound record."""
        fx = _Fx()
        fx.fleet(1, loc=3, war=(6, 6))
        self._colony(fx, 1, 900)
        fx.fleet(2, loc=3, war=(4, 4))
        self._colony(fx, 2, 450, colony_site=12, cf_wait=10, cf_held=10, cf_prey=10)
        fx.choose(2, colony_strength=450)
        self.go(fx, 1)
        there = fx.slot(2)
        self.assertEqual(there["colony_strength"], 900)
        for k in ("colony_site", "cf_wait", "cf_held", "cf_prey"):
            self.assertNotIn(k, there)

    def test_the_colony_row_opens_at_none(self):
        """§ 14, the owner's choice 9: Transfer opens the colony row at 0, not at
        half as the roles open. Half of one world's goal founds nothing, and at 0
        a transfer taken as it opens moves only warships, so a programme fleet
        keeps its strength and its site (its errand goes only when colony ship
        strength moves). The structural test above follows XF_OPEN_ZERO; this
        one runs the opening as the click does."""
        fx = _Fx(op=1)
        fx.fleet(1, loc=3, war=(8, 8))
        self._colony(fx, 1, 1350, colony_site=12)
        fx.effect("sr_fl_by_op", DO="xfer_open")
        self.assertEqual(fx.vars["sr_det_amt_colony_strength"], 0)
        self.assertEqual(fx.vars["sr_det_amt_war"], _fxn(4))
        self.go(fx, 1)
        self.assertEqual((fx.slot(1)["colony_strength"], fx.slot(1)["colony_site"], fx.slot(1)["war"]), (1350, 12, 4))
        self.assertNotIn("colony_strength", fx.slot(2))

    def test_no_phantom_role_is_left_behind(self):
        """Review I-1: 3 of 7 warships out, then the 4 shown into another fleet.
        Each amount moves exactly, so nothing of 1e-5 stays to cost the fleet its
        rapid response pace or its endurance."""
        fx = _Fx()
        fx.fleet(1, loc=2, war=(7, 7), rapid=(10, 10))
        fx.fleet(3, loc=2, rapid=(1, 1))
        fx.choose(0, war=3, rapid=0)
        self.go(fx, 1)
        self.assertEqual(self.roles(fx, 2), {"war": (3, 3)})
        self.assertEqual(self.roles(fx, 1)["war"], (4, 4))
        fx.choose(3, war=4)
        self.go(fx, 1)
        self.assertEqual(self.roles(fx, 1), {"war": (0, 0), "rapid": (10, 10)})
        self.assertEqual(self.roles(fx, 3), {"war": (4, 4), "rapid": (1, 1)})
        self.assertTrue(fx.cond("sr_fl_1_all_rapid", "=", "yes"))
        self.assertEqual(fx.num("sr_fl_1_endurance"), _fxn(12))

    def test_a_damaged_role_keeps_its_ratio(self):
        """The amount moves exactly at its strength now; its full by full x amount
        / now, multiplied first and rounded to whole hulls (the owner, 2026-12-05:
        "we should not allow fractions of a ship"), so full >= now on both sides
        and the hulls are as many as before."""
        fx = _Fx()
        fx.fleet(1, loc=2, war=("7.33333", 10), rapid=(1, 1))
        fx.choose(0, war=3, rapid=0)
        self.go(fx, 1)
        # 10 x 3 / 7.33333 = 4.09: four hulls go with the 3 of strength, six stay with 4.33333.
        self.assertEqual(self.roles(fx, 2)["war"], (3, 4))
        self.assertEqual(self.roles(fx, 1)["war"], (Decimal("4.33333"), 6))
        # Undamaged, the hulls are the amount itself.
        fx = _Fx()
        fx.fleet(1, loc=2, war=(8, 8), rapid=(1, 1))
        fx.choose(0, war=3, rapid=0)
        self.go(fx, 1)
        self.assertEqual(self.roles(fx, 2)["war"], (3, 3))
        self.assertEqual(self.roles(fx, 1)["war"], (5, 5))

    def test_the_marines_room(self):
        """There: the other fleet's own marines and carriers count; here: the
        carriers that stay. A fleet already past its room (carriers lost in
        battle) may still move marines out, or ships with no carriers; it can't
        move carriers away from its marines (owner, 2026-10-31). The amount is
        held to that room, so a choice past it moves what the room allows, and
        the refusal is left for two fleets that together lack the room."""
        def room(**amounts):
            fx = _Fx(op=1)
            fx.fleet(1, loc=2, marines=2, war=(2, 2), carrier=(1, 1))
            fx.fleet(3, loc=2, marines=3, carrier=(2, 2))
            fx.choose(3, **amounts)
            return fx.num("sr_fl_1_xf_marines"), "sr_fl_xf_room_tt" not in fx.refusals("sr_fleet_transfer_sgui")
        self.assertEqual(room(marines=2), (_fxn(1), True))             # room for 4 there, 3 aboard
        self.assertEqual(room(marines=2, carrier=1), (_fxn(2), True))  # room for 6 there; none here
        self.assertEqual(room(carrier=1), (_fxn(2), True))             # none here: both go along

        def over(**amounts):
            fx = _Fx(op=1)
            fx.fleet(1, loc=2, marines=4, war=(2, 2), carrier=(1, 1))   # room for 2: 2 over
            fx.fleet(3, loc=2, carrier=(3, 3))
            fx.choose(3, **amounts)
            return fx.num("sr_fl_1_xf_marines"), "sr_fl_xf_room_tt" not in fx.refusals("sr_fleet_transfer_sgui")
        self.assertEqual(over(marines=1), (_fxn(1), True))   # 3 here, 1 over
        self.assertEqual(over(war=1), (0, True))             # still 2 over, no worse
        self.assertEqual(over(carrier=1), (_fxn(2), True))   # 2 go along: 2 here, still 2 over

        # The fleet it goes into already past its room: none can go, and the
        # refusal stands, + saying why.
        fx = _Fx(op=1, pick=6, step=6)
        fx.fleet(1, loc=2, marines=2, war=(2, 2), carrier=(1, 1))
        fx.fleet(3, loc=2, marines=7, carrier=(3, 3))
        fx.choose(3, war=1, marines=2)
        self.assertEqual(fx.num("sr_fl_1_xf_marines"), 0)
        self.assertIn("sr_fl_xf_room_tt", fx.refusals("sr_fleet_transfer_sgui"))
        self.assertEqual(fx.refusals("sr_fleet_xfer_step_sgui"), ["sr_fl_xf_marines_more_tt"])

    def test_rapid_response_hulls_hold_a_battalion_for_every_ten_points(self):
        """The owner, 2026-12-04: rapid response hulls carry marines, a few: a battalion for every
        sr_fl_rapid_strength_per_marine (10) points of the strength the panel shows (whole points),
        rounded down, beside the assault carriers' 2 a point. One figure: the slot's room, its room at
        full (the month's trim), and Transfer's rooms on each side all follow it."""
        per = float(re.search(r"(?m)^sr_fl_rapid_strength_per_marine = \{ value = (\d+) \}",
                              _raw(FLEET_VALUES)).group(1))
        self.assertEqual(per, 10)
        # The texts give the script's figure.
        loc = _loc_english()
        self.assertIn("#v 1#! battalion of [concept_sr_marines] for every #v 10#! points of strength, rounded down",
                      loc["concept_sr_role_rapid_desc"])
        for key in ("concept_sr_marines_desc", "je_space_race_widget_fl_marines_tt"):
            self.assertIn("rapid response hulls hold #v 1#! for every #v 10#! points", loc[key].replace("Rapid", "rapid"))
        for carrier, rapid, room in ((0, 0, 0), (0, 9, 0), (0, 9.6, 1), (0, 10, 1), (0, 29.4, 2), (0, 29.6, 3),
                                     (0, 115, 11), (3, 25, 8), (2.5, 0, 5)):
            with self.subTest(carrier=carrier, rapid=rapid):
                fx = _Fx(op=1)
                fx.fleet(1, loc=2, rapid=(rapid, rapid + 20), carrier=(carrier, carrier), war=(1, 1))
                self.assertEqual(fx.num("sr_fl_1_marine_capacity"), _fxn(room))
                self.assertEqual(fx.num("sr_fl_1_marine_capacity_full"),
                                 _fxn(carrier * 2 + int((rapid + 20 + 0.5) // 10)))
        # Transfer: 25 rapid response and 1 carrier, 15 of the rapid response chosen into a new fleet. What
        # goes holds 1 (15 rapid), what stays 2 (carrier) + 1 (10 rapid) = 3: 4 marines all fit.
        fx = _Fx(op=1)
        fx.fleet(1, loc=2, marines=4, war=(5, 5), rapid=(25, 25), carrier=(1, 1))
        fx.choose(0, rapid=15, marines=1)
        self.assertEqual((fx.num("sr_fl_1_xf_there_room"), fx.num("sr_fl_1_xf_stay_room")), (_fxn(1), _fxn(3)))
        self.assertEqual(fx.refusals("sr_fleet_transfer_sgui"), [])

    def test_the_marines_offered_are_those_the_room_allows(self):
        """The fleet the owner reported (2026-11-24): 199 warships, 99 assault
        carriers (room for 198 marines), 99 tenders and 199 marines, 5 of each
        role chosen into a new fleet. The 5 carriers that go hold 10 and the 94
        that stay 188 of the 189 left, 1 over as now: 10 is the only amount, so
        the marines show it whatever was chosen, Transfer takes it, and − and +
        grey, each with its reason."""
        def fleet(**scopes):
            fx = _Fx(op=1, **scopes)
            fx.fleet(1, loc=2, marines=199, war=(199, 199), carrier=(99, 99), tender=(99, 99))
            return fx
        for chosen in (0, 5, 10, 100, 199):
            with self.subTest(marines=chosen):
                fx = fleet()
                fx.choose(0, war=5, carrier=5, tender=5, marines=chosen)
                self.assertEqual([fx.num(f"sr_disp_fl_1_xf_{c}marines") for c in ("", "stay_", "there_")],
                                 [_fxn(10), _fxn(189), _fxn(10)])
                self.assertEqual(fx.refusals("sr_fleet_transfer_sgui"), [])
        for step, why in ((1, "sr_fl_xf_marines_fewer_tt"), (6, "sr_fl_xf_marines_more_tt")):
            with self.subTest(step=step):
                fx = fleet(pick=6, step=step)
                fx.choose(0, war=5, carrier=5, tender=5, marines=5)
                self.assertEqual(fx.refusals("sr_fleet_xfer_step_sgui"), [why])
        # With room to spare both ways, a step moves the amount within it.
        fx = fleet(pick=6, step=6)
        fx.choose(0, war=5, carrier=50, tender=5, marines=100)   # room for 100 there, 98 here, 1 over now: 100 only
        self.assertEqual(fx.num("sr_fl_1_xf_marines"), _fxn(100))
        fx.choose(0, war=5, carrier=60, tender=5, marines=100)   # room for 120 there, 78 here: 120 only
        self.assertEqual(fx.num("sr_fl_1_xf_marines"), _fxn(120))
        fx.vars["sr_fl_1_marines"] = _fxn(150)                   # under its room: 72 to 120
        fx.choose(0, war=5, carrier=60, tender=5, marines=100)
        self.assertEqual((fx.num("sr_fl_1_xf_marines_least"), fx.num("sr_fl_1_xf_marines_most")), (_fxn(72), _fxn(120)))
        self.assertEqual(fx.refusals("sr_fleet_xfer_step_sgui"), [])
        fx.effect("sr_fl_by_op", DO="xfer_step")
        self.assertEqual(fx.num("sr_fl_1_xf_marines"), _fxn(101))
        fx.scopes["step"] = _fxn(gsf.XF_ALL)
        fx.effect("sr_fl_by_op", DO="xfer_step")
        self.assertEqual(fx.num("sr_fl_1_xf_marines"), _fxn(120))
        self.assertEqual(fx.refusals("sr_fleet_xfer_step_sgui"), ["sr_fl_xf_marines_more_tt"])
        fx.scopes["step"] = _fxn(gsf.XF_NONE)
        fx.effect("sr_fl_by_op", DO="xfer_step")
        self.assertEqual(fx.num("sr_fl_1_xf_marines"), _fxn(72))
        fx.scopes["step"] = _fxn(1)
        self.assertEqual(fx.refusals("sr_fleet_xfer_step_sgui"), ["sr_fl_xf_marines_fewer_tt"])
        self.go(fx, 1)
        self.assertEqual((fx.slot(1)["marines"], fx.slot(2)["marines"]), (78, 72))

    def test_the_fleet_it_goes_into_must_still_be_here(self):
        fx = _Fx(op=1)
        fx.fleet(1, loc=2, war=(4, 4))
        fx.fleet(3, loc=5, war=(4, 4))
        fx.choose(3, war=2)
        self.assertIn("sr_fl_xf_partner_here_tt", fx.refusals("sr_fleet_transfer_sgui"))
        before = dict(fx.vars)
        fx.effect("sr_fl_by_op", DO="transfer")
        self.assertEqual(fx.vars, before)
        fx.vars["sr_fl_3_loc"] = _fxn(2)
        self.assertEqual(fx.refusals("sr_fleet_transfer_sgui"), [])


def _gui_block(text, opener, start=0):
    """The body of the first `opener = {` block at or after start, and its end."""
    i = text.index(opener + " = {", start)
    depth = 0
    for j in range(i + len(opener) + 2, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i + len(opener) + 4:j], j
    raise AssertionError(f"unclosed {opener}")


def _gui_blocks(text, opener):
    out, start = [], 0
    while (opener + " = {") in text[start:]:
        body, start = _gui_block(text, opener, start)
        out.append(body)
    return out


def _override_body(text, name):
    """A blockoverride's body (blockoverride "name" { ... }: no `=`)."""
    i = text.index(f'blockoverride "{name}" {{')
    j = text.index("{", i)
    depth = 0
    for k in range(j, len(text)):
        if text[k] == "{":
            depth += 1
        elif text[k] == "}":
            depth -= 1
            if depth == 0:
                return text[j + 1:k]
    raise AssertionError(f"unclosed override {name}")


class DestinationPopupTest(unittest.TestCase):
    """UI pass design § 4: a fleet's destination button opens a popup with a
    row per location; a row's Choose sets the destination, and closes it."""

    @classmethod
    def setUpClass(cls):
        rows = _raw(gsf.ROOT / gsf.GUI_OUT)
        body = rows[rows.index("type te_sr_dest_popup_body = flowcontainer"):]
        cls.slots = _gui_blocks(body, "te_sr_dest_slot")
        cls.fleet_rows = _gui_blocks(rows[rows.index("type te_sr_fleet_rows"):rows.index("type te_sr_location_cells")],
                                     "te_sr_fleet_row")
        cls.display = _strip(_raw(gsf.ROOT / gsf.DISPLAY_OUT))
        cls.sguis = _strip(_raw(SGUIS))
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.gen_triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        cls.gen_values = _strip(_raw(gsf.ROOT / gsf.VALUES_OUT))

    def test_one_body_per_slot_and_one_row_per_location(self):
        self.assertEqual(len(self.slots), gsf.SLOTS)
        for n, slot in enumerate(self.slots, 1):
            with self.subTest(slot=n):
                self.assertEqual(_override_body(slot, "dp_visible").strip(),
                                 f"visible = \"[GetVariableSystem.HasValue('te_popup', 'sr_dest_{n}')]\"")
                rows = _gui_blocks(slot, "te_sr_dest_row")
                self.assertEqual([re.search(r'text = "sr_loc_name_(\w+)"', r).group(1) for r in rows],
                                 [lc.key for lc in gsf.LOCATIONS])
                for lc, row in zip(gsf.LOCATIONS, rows):
                    # hidden for where the fleet is
                    self.assertIn(f"Not( EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue("
                                  f"'sr_fl_{n}_loc_value'), '(CFixedPoint){lc.code}' ) )", _override_body(row, "dr_visible"))

    def test_each_row_passes_its_slot_and_location(self):
        for n, slot in enumerate(self.slots, 1):
            for lc, row in zip(gsf.LOCATIONS, _gui_blocks(slot, "te_sr_dest_row")):
                button = _override_body(row, "dr_button")
                with self.subTest(slot=n, location=lc.key):
                    self.assertEqual(set(re.findall(r"AddScope\( 'op', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)", button)),
                                     {str(n)})
                    self.assertEqual(set(re.findall(r"AddScope\( 'pick', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)", button)),
                                     {str(lc.code)})
                    self.assertEqual(set(re.findall(r"GetScriptedGui\('(\w+)'\)", button)), {"sr_fleet_set_dest_sgui"})
                    self.assertIn(".IsValidTooltip(", button)
                    # the leg's own figures, at this slot's pace from where it is
                    self.assertIn(f"ScriptValue('sr_fl_{n}_leg_quarters_{lc.key}')|0]", _override_body(row, "dr_weeks"))
                    short = _override_body(row, "dr_dv_short")
                    self.assertIn(f"Not( GreaterThanOrEqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue("
                                  f"'sr_fl_{n}_dv_value'), JournalEntry.GetCountry.MakeScope.ScriptValue('sr_fl_{n}_leg_dv_{lc.key}') ) )",
                                  short)
                    self.assertIn("#R ", short)

    def test_picking_closes_the_popup(self):
        for n, slot in enumerate(self.slots, 1):
            for row in _gui_blocks(slot, "te_sr_dest_row"):
                onclicks = re.findall(r'(?m)^\s*onclick = "(.*)"$', _override_body(row, "dr_button"))
                with self.subTest(slot=n):
                    # the choice first, then the close, on one button
                    self.assertEqual(len(onclicks), 2)
                    self.assertTrue(onclicks[0].startswith("[GetScriptedGui('sr_fleet_set_dest_sgui').Execute("))
                    self.assertEqual(onclicks[1], "[GetVariableSystem.Clear('te_popup')]")

    def test_a_body_for_an_empty_slot_shows_only_its_note(self):
        """Review Focus 1: the slot's fleet leaves, merges or is destroyed with
        the popup open; nothing then acts on it. The rows show on the test the
        fleet row's orders show on (at a location), the note on its negation."""
        for n, (slot, row) in enumerate(zip(self.slots, self.fleet_rows), 1):
            with self.subTest(slot=n):
                here = re.search(r'visible = "\[(.*)\]"', _override_body(row, "fl_orders_visible")).group(1)
                self.assertEqual(_override_body(slot, "dp_here_visible").strip(), f'visible = "[{here}]"')
                self.assertEqual(_override_body(slot, "dp_gone_visible").strip(), f'visible = "[Not( {here} )]"')
        # the gone note sits outside the content's block
        gui = _raw(ROOT / "gui/journal_entry_widgets/space_race_widget.gui")
        slot_type = gui[gui.index("type te_sr_dest_slot = flowcontainer"):]
        content, end = _gui_block(slot_type, "flowcontainer")
        self.assertIn('block "dp_here_visible"', content)
        self.assertIn('block "dp_rows"', content)
        self.assertNotIn('block "dp_gone_visible"', content)
        self.assertIn('block "dp_gone_visible"', slot_type[end:slot_type.index("type te_sr_dest_header_row")])

    def test_the_why_value_covers_may_depart_s_slot_terms(self):
        for n in range(1, gsf.SLOTS + 1):
            body = _block(self.display, f"sr_disp_fl_{n}_why")
            depart = _block(self.gen_triggers, f"sr_fl_{n}_may_depart_mars")
            with self.subTest(slot=n):
                self.assertIn(f"sr_fl_{n}_refitting = yes", body)
                self.assertIn(f"sr_fl_{n}_strength < sr_fl_minimum_strength", body)
                self.assertIn("sr_launches_barred = yes", body)
                self.assertIn(f"sr_fl_{n}_at_earth = yes", body)
                # no Space Command first: it pauses a refit, so "leave when the
                # refit ends" would mislead
                # (a fleet of colony ships alone needs no Space Command: colony ships design § 3.3)
                self.assertRegex(body, r"value = 0\s*if = \{ limit = \{ NOT = \{ sr_sc_operational = yes \} "
                                       rf"NOT = \{{ sr_fl_{n}_colony_alone = yes \}} \}} value = 4 \}}")
                # ... the same terms may_depart reads
                self.assertIn(f"NOT = {{ sr_fl_{n}_refitting = yes }}", depart)
                self.assertIn(f"sr_fl_{n}_strength >= sr_fl_minimum_strength", depart)
                self.assertIn("sr_launches_barred = yes", depart)
                self.assertIn("sr_sc_operational = yes", depart)
                self.assertEqual(sorted(int(v) for v in re.findall(r"value = (\d) \}", body)), [1, 2, 3, 4])
        # each code its note
        for n, slot in enumerate(self.slots, 1):
            for code in (1, 2, 3, 4):
                with self.subTest(slot=n, code=code):
                    self.assertIn(f"ScriptValue('sr_disp_fl_{n}_why'), '(CFixedPoint){code}'",
                                  _override_body(slot, f"dp_why_{code}_visible"))

    def test_the_choice_s_rule(self):
        """At a location, any location but its own; Go keeps the leg's gate."""
        sgui = _block(self.sguis, "sr_fleet_set_dest_sgui")
        self.assertIn("saved_scopes = { op pick }", sgui)
        valid = _block("x = {" + sgui.split("\n\tis_valid = {", 1)[1], "x")
        self.assertEqual(re.findall(r"TEST = (\w+)", valid), ["at_location", "pick_elsewhere"])
        # each reason its own line, a direct child of is_valid
        self.assertRegex(valid, r"^\s*custom_tooltip = \{\s*text = sr_fl_not_at_location_tt\s*sr_fl_op_check = "
                                r"\{ TEST = at_location \}\s*\}\s*custom_tooltip = \{\s*text = sr_fl_req_other_location_tt\s*"
                                r"sr_fl_op_check = \{ TEST = pick_elsewhere \}\s*\}\s*$")
        self.assertIn("sr_fl_by_op = { DO = set_pick }", sgui)
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                elsewhere = _block(self.gen_triggers, f"sr_fl_{n}_pick_elsewhere")
                self.assertIn(f"has_variable = sr_fl_{n}_loc", elsewhere)
                self.assertEqual(re.findall(r"AND = \{ scope:pick = (\d+) NOT = \{ var:sr_fl_\d_loc = (\d+) \} \}", elsewhere),
                                 [(str(lc.code), str(lc.code)) for lc in gsf.LOCATIONS])
        setter = _block(self.generated, "sr_fl_set_pick_at")
        self.assertEqual(re.findall(r"scope:pick = (\d+) \}\s*set_variable = \{ name = sr_fl_dest_pick_\$N\$ value = (\d+) \}",
                                    setter),
                         [(str(lc.code), str(lc.code)) for lc in gsf.LOCATIONS])
        # the old step to the next location is gone (#1298)
        self.assertNotIn("sr_fl_step_pick", self.generated)

    def test_the_window_shows_from_earth_only(self):
        """From Earth, toward a body with a launch window; never toward Earth or Mercury, which
        has none (spec § 5.2), and whose window cells read no value it lacks."""
        for n, slot in enumerate(self.slots, 1):
            for lc, row in zip(gsf.LOCATIONS, _gui_blocks(slot, "te_sr_dest_row")):
                opened, wait = _override_body(row, "dr_win_open_visible"), _override_body(row, "dr_win_wait")
                with self.subTest(slot=n, location=lc.key):
                    if lc.code == gsf.EARTH or lc.body not in gsf.glw.WINDOW_BODY_KEYS:
                        self.assertEqual((opened.strip(), wait.strip()), ("visible = no", "visible = no"))
                        continue
                    at_earth = f"EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_fl_{n}_loc_value'), '(CFixedPoint)1' )"
                    gated = (f"Not( GreaterThanOrEqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue("
                             f"'sr_fl_{n}_pace'), '(CFixedPoint)2' ) )")
                    self.assertIn(f"And3( {at_earth}, {gated}, EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue("
                                  f"'sr_window_wait_months_{lc.body}'), '(CFixedPoint)0' ) )", opened)
                    self.assertIn(f"And3( {at_earth}, {gated}, GreaterThanOrEqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue("
                                  f"'sr_window_wait_months_{lc.body}'), '(CFixedPoint)1' ) )", wait)
                    self.assertIn(f'text = "je_space_race_widget_win_wait_{lc.body}"', wait)

    def test_the_window_is_blank_at_a_torch_or_antimatter_pace(self):
        """A torch or antimatter fleet (pace 2 and up, rapid response hulls on
        those drives included) leaves in any month, so both window cells read
        its pace and hide at 2; chemical and fusion keep the window, rapid
        response on them too (0.5 and 1.5: its own drive's legs since
        2026-12-05)."""
        for n in range(1, gsf.SLOTS + 1):
            pace = _block(self.gen_values, f"sr_fl_{n}_pace")
            with self.subTest(slot=n):
                self.assertIn(f"value = sr_fl_{n}_drive_value", pace)
                self.assertRegex(pace, rf"limit = \{{ sr_fl_{n}_all_rapid = yes \}} add = 0.5")
        for n, slot in enumerate(self.slots, 1):
            for lc, row in zip(gsf.LOCATIONS, _gui_blocks(slot, "te_sr_dest_row")):
                if lc.code == gsf.EARTH or lc.body not in gsf.glw.WINDOW_BODY_KEYS:
                    continue
                with self.subTest(slot=n, location=lc.key):
                    for cell in ("dr_win_open_visible", "dr_win_wait"):
                        self.assertIn(f"ScriptValue('sr_fl_{n}_pace'), '(CFixedPoint)2' ) )",
                                      _override_body(row, cell))

    def test_the_chosen_destination_is_marked(self):
        for n, slot in enumerate(self.slots, 1):
            pick = _block(self.display, f"sr_disp_fl_{n}_pick")
            self.assertIn(f"if = {{ limit = {{ has_variable = sr_fl_dest_pick_{n} }} value = var:sr_fl_dest_pick_{n} }}", pick)
            for lc, row in zip(gsf.LOCATIONS, _gui_blocks(slot, "te_sr_dest_row")):
                chosen = f"EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_fl_{n}_pick'), '(CFixedPoint){lc.code}' )"
                with self.subTest(slot=n, location=lc.key):
                    self.assertEqual(_override_body(row, "dr_chosen_visible").strip(), f'visible = "[{chosen}]"')
                    self.assertEqual(_override_body(row, "dr_choose_visible").strip(), f'visible = "[Not( {chosen} )]"')

    def test_our_worlds_at_each_location(self):
        for lc in gsf.LOCATIONS:
            body = _block(self.display, f"sr_disp_loc_worlds_{lc.key}")
            with self.subTest(location=lc.key):
                self.assertEqual(sorted(re.findall(r"global_var:sr_site_holder_(\w+) \?= this \} add = 1", body)),
                                 sorted(w.key for w in gsf.worlds_at(lc.key)))


class PostureRowTest(unittest.TestCase):
    """UI pass design § 7: the posture's four buttons, the one in force lit;
    each sets its posture with what taking it brings (a target, a price),
    where its rules allow."""

    @classmethod
    def setUpClass(cls):
        rows = _raw(gsf.ROOT / gsf.GUI_OUT)
        cls.fleet_rows = _gui_blocks(rows[rows.index("type te_sr_fleet_rows"):rows.index("type te_sr_location_cells")],
                                     "te_sr_fleet_row")
        cls.combat = _strip(_raw(COMBAT_EFFECTS))
        cls.sgui = _block(_strip(_raw(SGUIS)), "sr_fleet_set_posture_sgui")
        cls.gui = _raw(ROOT / "gui/journal_entry_widgets/space_race_widget.gui")

    def test_four_buttons_lit_on_the_current_posture(self):
        row_type = self.gui[self.gui.index("type te_sr_fleet_row = flowcontainer"):self.gui.index("type te_sr_dest_popup = ")]
        self.assertEqual(re.findall(r'text = "je_space_race_widget_fl_posture_(\d)"', row_type), ["1", "2", "3", "4"])
        self.assertEqual(row_type.count("te_sr_posture_choice = {"), 4)
        self.assertNotIn('block "fl_posture_button"', row_type)
        for n, row in enumerate(self.fleet_rows, 1):
            self.assertNotIn("sr_fleet_posture_sgui", row)
            for p in gsf.POSTURES:
                held = f"EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_fl_{n}_posture'), '(CFixedPoint){p}' )"
                with self.subTest(slot=n, posture=p):
                    self.assertEqual(_override_body(row, f"fl_posture_{p}_selected").strip(), f'visible = "[{held}]"')
                    self.assertEqual(_override_body(row, f"fl_posture_{p}_choice").strip(), f'visible = "[Not( {held} )]"')
                    button = _override_body(row, f"fl_posture_{p}_button")
                    self.assertEqual(set(re.findall(r"GetScriptedGui\('(\w+)'\)", button)), {"sr_fleet_set_posture_sgui"})
                    self.assertEqual(set(re.findall(r"AddScope\( 'op', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)", button)), {str(n)})
                    self.assertEqual(set(re.findall(r"AddScope\( 'pick', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)", button)), {str(p)})
                    self.assertIn(".IsValidTooltip(", button)
        # The button and the lit look share one slot, each with the label.
        choice = self.gui[self.gui.index("type te_sr_posture_choice = widget"):]
        choice = choice[:choice.index("\n\t}\n") + 3]
        self.assertIn("size = { 114 46 }", choice)   # its icon over its word (the fleet cards)
        self.assertIn("using = selected_tabs", choice)
        self.assertEqual(choice.count('block "pc_label"'), 2)
        self.assertEqual(choice.count('block "pc_icon"'), 2)
        # The posture line keeps the combat line's gate (at Earth, only while a
        # lunar world may be closed in on).
        combat = row_type[row_type.index('block "fl_combat_visible"'):]
        self.assertLess(combat.index("te_sr_posture_choice"), combat.index('block "fl_target_button"'))

    def test_set_posture_s_side_effects(self):
        body = _block(self.combat, "sr_fl_set_posture_at")
        for helper in ("sr_fl_charge_free_at", "sr_fl_charge_icpt_at", "sr_fl_step_hostile_target_at",
                       "sr_fl_step_icpt_target_at"):
            with self.subTest(helper=helper):
                self.assertEqual(body.count(f"{helper} = {{ N = $N$ }}"), 1)
        self.assertTrue(body.rstrip().endswith("sr_icpt_rebuild = yes"))
        close = _block("x = {" + body.split("limit = { scope:pick = 3 }", 1)[1], "x")
        self.assertIn("set_variable = { name = sr_fl_$N$_posture value = 3 }", close)
        self.assertRegex(close, r"NOT = \{ sr_fl_\$N\$_target_hostile = yes \}\s*\}\s*\}\s*sr_fl_step_hostile_target_at")
        self.assertLess(close.index("sr_fl_step_hostile_target_at"), close.index("sr_fl_charge_free_at"))
        self.assertIn("remove_variable = sr_fl_$N$_icpt", close)
        icpt = _block("x = {" + body.split("limit = { scope:pick = 4 }", 1)[1], "x")
        self.assertIn("set_variable = { name = sr_fl_$N$_posture value = 4 }", icpt)
        self.assertIn("remove_variable = sr_fl_$N$_destroy", icpt)
        self.assertRegex(icpt, r"NOT = \{ sr_fl_\$N\$_target_interdictable = yes \}\s*\}\s*sr_fl_step_icpt_target_at")
        self.assertLess(icpt.index("sr_fl_step_icpt_target_at"), icpt.index("sr_fl_charge_icpt_at"))
        rest = body[body.index("scope:pick = 1"):]
        for line in ("value = 1 }", "value = 2 }", "remove_variable = sr_fl_$N$_destroy", "remove_variable = sr_fl_$N$_icpt"):
            with self.subTest(line=line):
                self.assertIn(line, rest)
        self.assertNotIn("charge", rest)

    def test_each_pick_s_rule_is_its_own_line(self):
        valid = _block("x = {" + self.sgui.split("\n\tis_valid = {", 1)[1], "x")
        # direct children of is_valid: the unlisted checks, a trigger_if for
        # Stand off at Earth, Close in and Interdict, then no Space Command
        # (NoSpaceCommandTest)
        self.assertEqual(re.findall(r"(?m)^\t\t(\w+) = \{", valid),
                         ["hidden_trigger", "trigger_if", "trigger_if", "trigger_if", "custom_tooltip"])
        # true wherever the button shows (at a location; the held posture is lit,
        # not a button; a fleet of colony ships alone shows no posture row), so
        # checked without a line (the hover's length)
        hidden = _block("x = {" + valid.split("hidden_trigger = {", 1)[1], "x")
        self.assertRegex(hidden, r"^\s*sr_fl_op_check = \{ TEST = at_location \}\s*"
                                 r"NOT = \{ sr_fl_op_check = \{ TEST = pick_is_posture \} \}\s*"
                                 r"NOT = \{ sr_fl_op_check = \{ TEST = colony_alone \} \}\s*$")
        # Stand off's and Interdict's Earth lines show only at Earth, where they fail
        self.assertRegex(valid, r"limit = \{\s*scope:pick = 2\s*sr_fl_op_check = \{ TEST = at_earth \}\s*\}\s*"
                                r"custom_tooltip = \{\s*text = sr_fl_req_standoff_not_earth_tt\s*"
                                r"NOT = \{ sr_fl_op_check = \{ TEST = at_earth \} \}\s*\}\s*\}")
        self.assertRegex(valid, r"limit = \{ scope:pick = 3 \}\s*custom_tooltip = \{\s*text = sr_fl_req_hostile_world_tt\s*"
                                r"sr_fl_op_check = \{ TEST = has_hostile_world \}\s*\}\s*\}")
        self.assertRegex(valid, r"limit = \{ scope:pick = 4 \}\s*trigger_if = \{\s*limit = \{ sr_fl_op_check = \{ TEST = at_earth \} \}\s*"
                                r"custom_tooltip = \{\s*text = sr_fl_req_interdict_not_earth_tt\s*"
                                r"NOT = \{ sr_fl_op_check = \{ TEST = at_earth \} \}\s*\}\s*\}\s*trigger_else = \{\s*"
                                r"custom_tooltip = \{\s*text = sr_fl_req_interdict_world_tt\s*"
                                r"sr_fl_op_check = \{ TEST = has_interdict_world \}\s*\}\s*\}\s*\}")
        # no reason nested in another
        for m in re.finditer(r"custom_tooltip = \{", valid):
            with self.subTest(at=m.start()):
                self.assertNotIn("custom_tooltip", _block("x = {" + valid[m.end():], "x"))
        self.assertIn("sr_fl_by_op = { DO = set_posture }", self.sgui)
        for n in range(1, gsf.SLOTS + 1):
            body = _block(_strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT)), f"sr_fl_{n}_pick_is_posture")
            with self.subTest(slot=n):
                self.assertEqual(re.findall(rf"AND = \{{ scope:pick = (\d) sr_fl_{n}_posture_value = (\d) \}}", body),
                                 [(str(p), str(p)) for p in gsf.POSTURES])


def _parse_script(text):
    """A brace block's statements as (key, op, value) triples, value a word or
    a nested list: enough for the generated triggers' AND/OR/NOT trees."""
    tokens = re.findall(r"[{}]|[<>]=?|=|[^\s{}<>=]+", text)

    def block(i):
        out = []
        while i < len(tokens) and tokens[i] != "}":
            key, op = tokens[i], tokens[i + 1]
            if op not in ("=", "<", ">", "<=", ">="):
                out.append((key, None, None))  # a bare word (saved_scopes = { op pick })
                i += 1
                continue
            if tokens[i + 2] == "{":
                value, i = block(i + 3)
                i += 1
            else:
                value, i = tokens[i + 2], i + 3
            out.append((key, op, value))
        return out, i

    return block(0)[0]


def _eval_step_trigger(stmts, loc, target, hostile, free):
    """The generated hostile-step triggers' terms, for slot $N$ at location
    code loc, its target index (None without one), and the hostile and free
    worlds' keys."""
    def one(key, op, value):
        if key == "AND":
            return all(one(*s) for s in value)
        if key == "OR":
            return any(one(*s) for s in value)
        if key == "NOT":
            assert len(value) == 1, "NOT of more than one term"
            return not one(*value[0])
        if key == "has_variable":
            return {"sr_fl_$N$_loc": True, "sr_fl_$N$_target": target is not None}[value]
        if key == "var:sr_fl_$N$_loc" and op == "=":
            return loc == int(value)
        if key == "var:sr_fl_$N$_target" and op == "<":
            return target < int(value)
        if key == "has_global_variable" and value.startswith("sr_site_free_"):
            return value[len("sr_site_free_"):] in free
        if key == "sr_site_hostile_target":
            return dict((k, v) for k, _, v in value)["KEY"] in hostile
        raise AssertionError(f"unexpected term {key} {op} {value}")
    return all(one(*s) for s in stmts)


class CloseInPriceTest(unittest.TestCase):
    """Review of #1285: Close in without a hostile target takes the hostile
    step's world, and its hover must show the free colony's price whenever
    that world is free (sr_fl_<n>_hostile_step_free)."""

    @classmethod
    def setUpClass(cls):
        cls.triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        cls.effects = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.sgui = _block(_strip(_raw(SGUIS)), "sr_fleet_set_posture_sgui")

    def _step(self, loc, target, hostile):
        """The world sr_fl_step_hostile_target_at takes, run from its own
        generated if-lines (first match in file order wins)."""
        step = _block(self.effects, "sr_fl_step_hostile_target_at")
        case = _block("x = {" + step.split(f"limit = {{ var:sr_fl_$N$_loc = {loc} }}", 1)[1], "x")
        tgt = target or 0
        for m in re.finditer(r"limit = \{ local_var:sr_fl_next = 0 (?:local_var:sr_fl_tgt < (\d+) )?"
                             r"sr_site_hostile_target = \{ KEY = (\w+) \} \} set_local_variable = \{ name = sr_fl_next "
                             r"value = (\d+) \}", case):
            if (m.group(1) is None or tgt < int(m.group(1))) and m.group(2) in hostile:
                return m.group(2)
        return None

    def test_each_slot_calls_the_shared_trigger(self):
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertRegex(self.triggers, rf"(?m)^sr_fl_{n}_hostile_step_free = \{{ "
                                                rf"sr_fl_hostile_step_free_at = \{{ N = {n} \}} \}}$")

    def test_it_is_true_exactly_when_the_step_takes_a_free_colony(self):
        import random
        stmts = _parse_script(_block(self.triggers, "sr_fl_hostile_step_free_at"))
        rng = random.Random(1285)
        cases = 0
        for lc in gsf.CLOSE_IN_LOCATIONS:
            ws = [w.key for w in gsf.worlds_at(lc.key)]
            indices = [w.index for w in gsf.worlds_at(lc.key)]
            targets = [None, 0, 1, 999, *indices]
            for _ in range(300):
                hostile = {k for k in ws if rng.random() < 0.5}
                free = {k for k in ws if rng.random() < 0.5}
                target = rng.choice(targets)
                picked = self._step(lc.code, target, hostile)
                with self.subTest(loc=lc.key, target=target, hostile=sorted(hostile), free=sorted(free)):
                    self.assertEqual(_eval_step_trigger(stmts, lc.code, target, hostile, free),
                                     picked is not None and picked in free)
                cases += 1
            # a location elsewhere never matches
            self.assertFalse(_eval_step_trigger(stmts, 9999, None, set(ws), set(ws)))
        self.assertGreater(cases, 2000)

    def test_close_in_s_hover_lists_the_price_of_the_world_it_takes(self):
        effect = _block("x = {" + self.sgui.split("\n\teffect = {", 1)[1], "x")
        close = _block("x = {" + effect.split("limit = { scope:pick = 3 }", 1)[1], "x")
        self.assertRegex(close, r"limit = \{\s*OR = \{\s*AND = \{\s*sr_fl_op_check = \{ TEST = target_hostile \}\s*"
                                r"sr_fl_op_check = \{ TEST = closes_on_free \}\s*\}\s*AND = \{\s*"
                                r"NOT = \{ sr_fl_op_check = \{ TEST = target_hostile \} \}\s*"
                                r"sr_fl_op_check = \{ TEST = hostile_step_free \}\s*\}\s*\}\s*\}\s*"
                                r"custom_tooltip = sr_fl_free_price_tt")
        # ... the same split sr_fl_set_posture_at makes: a hostile target stays
        posture = _block(_strip(_raw(COMBAT_EFFECTS)), "sr_fl_set_posture_at")
        self.assertRegex(posture, r"OR = \{\s*NOT = \{ has_variable = sr_fl_\$N\$_target \}\s*"
                                  r"NOT = \{ sr_fl_\$N\$_target_hostile = yes \}\s*\}\s*\}\s*sr_fl_step_hostile_target_at")


def _loc_english():
    out = {}
    for path in sorted((ROOT / "localization/english").rglob("*_l_english.yml")):
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r'^\s+([\w.]+):\d*\s+"(.*)"\s*(#.*)?$', line)
            if m:
                out[m.group(1)] = m.group(2)
    return out


def _rendered_length(loc, key):
    """A loc key's length as the review of #1285 measured it: $key$ spliced,
    each [..] two characters, formatting codes dropped."""
    text = re.sub(r"\$(\w+)\$", lambda m: "x" * _rendered_length(loc, m.group(1)) if m.group(1) in loc else m.group(0),
                  loc[key])
    text = re.sub(r"\[[^\[\]]*(\[[^\[\]]*\][^\[\]]*)*\]", "xx", text)
    text = re.sub(r"#[a-zA-Z_]+ ?|#!", "", text)
    return len(text.replace("\\n", "\n"))


class TenderPropellantDisplayTest(unittest.TestCase):
    """The owner, 2026-12-04: "We need to make clear how much tenders increase
    propellant." Display only: the Propellant gauge's hover on each fleet says
    what its tenders add, by the rule the capacity follows (1 + their share)."""

    def test_each_slot_says_what_its_tenders_add(self):
        values = _strip(_raw(ROOT / "common/script_values/sr_fleets_generated.txt"))
        rows = _raw(ROOT / "gui/journal_entry_widgets/sr_fleets_generated_rows.gui")
        loc = _loc_english()
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertIn(f"sr_fl_{n}_dv_capacity = {{\n\tvalue = sr_fl_{n}_tender_share\n\tadd = 1\n"
                              f"\tmultiply = sr_fl_{n}_capacity_base\n}}", values)
                self.assertIn(f"sr_fl_{n}_dv_tender_add = {{ value = sr_fl_{n}_tender_share multiply = sr_fl_{n}_capacity_base }}", values)
                self.assertIn(f"sr_fl_{n}_dv_tender_pct = {{ value = sr_fl_{n}_tender_share multiply = 100 }}", values)
                # the card's gauge and the Fleets window's page both
                self.assertEqual(rows.count(f'tooltip = "je_space_race_widget_fl_{n}_dv_tt"'), 2)
                hover = loc[f"je_space_race_widget_fl_{n}_dv_tt"]
                self.assertTrue(hover.startswith("$je_space_race_widget_fl_dv_tt$"))
                for name in ("dv_tender_add", "dv_tender_pct", "capacity_base"):
                    self.assertIn(f"ScriptValue('sr_fl_{n}_{name}')", hover)
        gui = _raw(ROOT / "gui/journal_entry_widgets/space_race_widget.gui")
        self.assertEqual(len(re.findall(r'block "fl_dv_tt" \{\s*tooltip = "je_space_race_widget_fl_dv_tt"\s*\}', gui)), 2)


class SupplyInTransitTest(unittest.TestCase):
    """The owner, 2026-12-04: "maybe increase supply and use supplies in transit".
    A month in flight costs a month of supply as a month away from a dock does,
    attrition comes once none is left, and tenders multiply a fleet's months by
    1 + their share x sr_fl_tender_supply_factor."""

    class _MonthFx(_Fx):
        STUBS = ("sr_loc_rebuild", "sr_pers_note_lost", "sr_fl_attrition_at")

        def num(self, v):   # the crews a point: the personnel's figure, by technology, not the month's question
            return _fxn(1) if v == "sr_pers_per_point" else super().num(v)

    def test_the_months_by_the_tenders_share(self):
        for roles, months in (({"war": (10, 10), "carrier": (10, 10)}, 12),
                              ({"war": (6, 6), "carrier": (6, 6), "tender": (4, 4)}, 12 * 2.5),
                              ({"war": (10, 10)}, 18),
                              ({"war": (5, 5), "tender": (5, 5)}, 18 * 4),
                              # a sliver of warships: 18 x 6.4 = 115.2, held to the tenders' own
                              # (review of #2355), so the last warship point costs nothing
                              ({"war": (1, 1), "tender": (9, 9)}, 84),
                              ({"tender": (5, 5)}, 84)):
            with self.subTest(roles=roles):
                fx = _Fx(op=1)
                fx.fleet(1, loc=1, **roles)
                self.assertEqual(fx.num("sr_fl_1_endurance"), _fxn(months))
                self.assertEqual(fx.num("sr_fl_1_supply_quarters"), _fxn(months * 4 * 0.5))

    def test_a_month_in_flight_spends_supply_then_strength(self):
        fx = self._MonthFx(op=1)
        fx.fleet(1, loc=1, war=(10, 10), carrier=(10, 10), supply=0)
        del fx.vars["sr_fl_1_loc"]
        fx.vars["sr_fl_1_dest"] = _fxn(4)
        fx.vars["sr_fl_1_supply"] = _fxn(2)
        for month, (left, attrition) in enumerate(((1, 0), (0, 0), (0, 1), (0, 2)), start=1):
            with self.subTest(month=month):
                fx.effect("sr_fl_month_at", N=1)
                self.assertEqual(fx.vars["sr_fl_1_supply"], _fxn(left))
                self.assertEqual(fx.calls.count("sr_fl_attrition_at"), attrition)
        # A part month left is a month unharmed.
        fx.vars["sr_fl_1_supply"] = _fxn(0.4)
        fx.effect("sr_fl_month_at", N=1)
        self.assertEqual((fx.vars["sr_fl_1_supply"], fx.calls.count("sr_fl_attrition_at")), (0, 2))

    def test_the_ai_checks_its_supply_before_it_leaves(self):
        triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        effects = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        for n in range(1, gsf.SLOTS + 1):
            for lc in gsf.LOCATIONS[1:]:
                k = lc.key
                with self.subTest(slot=n, loc=k):
                    supplied = _block(triggers, f"sr_fl_{n}_ai_supplied_{k}")
                    self.assertIn(f"sr_fl_{n}_leg_quarters_{k} add = sr_fl_{n}_return_quarters_{k} divide = 4 "
                                  "add = sr_fl_ai_supply_margin_months", supplied)
                    self.assertIn(f"sr_loc_port_{k} = yes", supplied)
                    for reader in ("ai_reaches", "ai_attacks"):
                        self.assertIn(f"sr_fl_{n}_ai_supplied_{k} = yes", _block(triggers, f"sr_fl_{n}_{reader}_{k}"))
        senders = _block(effects, "sr_fl_ai_send_garrisons")
        self.assertEqual(senders.count("_ai_supplied_"), gsf.SLOTS * (len(gsf.LOCATIONS) - 1))
        recall = _block(_strip(_raw(COMBAT_EFFECTS)), "sr_fl_ai_recall_at")
        self.assertIn("sr_fl_$N$_supply_value < { value = sr_fl_$N$_leg_quarters_earth divide = 4 "
                      "add = sr_fl_ai_supply_margin_months }", recall)

    def test_the_supply_hover_and_the_red_weeks(self):
        rows = _raw(ROOT / "gui/journal_entry_widgets/sr_fleets_generated_rows.gui")
        loc = _loc_english()
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                self.assertEqual(rows.count(f'tooltip = "je_space_race_widget_fl_{n}_supply_tt"'), 2)
                hover = loc[f"je_space_race_widget_fl_{n}_supply_tt"]
                self.assertTrue(hover.startswith("$je_space_race_widget_fl_supply_tt$"))
                for name in ("endurance_base", "dv_tender_pct", "supply_tender_mult", "endurance"):
                    self.assertIn(f"ScriptValue('sr_fl_{n}_{name}')", hover)
                self.assertEqual(rows.count(f"ScriptValue('sr_fl_{n}_supply_quarters')"), 2 * (len(gsf.LOCATIONS)))
        gui = _raw(ROOT / "gui/journal_entry_widgets/space_race_widget.gui")
        self.assertEqual(len(re.findall(r'block "fl_supply_tt" \{\s*tooltip = "je_space_race_widget_fl_supply_tt"\s*\}', gui)), 2)
        self.assertIn('tooltip = "je_space_race_widget_dp_supply_short_tt"\n\t\t\t\tblock "dr_weeks_short" {}', gui)
        self.assertIn("je_space_race_widget_dp_supply_short_tt", loc)

    class _LegFx(_MonthFx):
        """The month and the AI's checks with the legs and the Spaceports given: `over` the figures
        read in place of the legs file's, `ports` the locations with a Spaceport of ours, `ai` the
        country's is_ai."""

        def __init__(self, **scopes):
            super().__init__(**scopes)
            self.over, self.ports, self.ai = {}, set(), True

        def num(self, v):
            if isinstance(v, str) and v in self.over:
                return _fxn(self.over[v])
            if v == "is_ai":
                return _FX_SCALE if self.ai else 0
            if v == "sr_pers_per_battalion":
                return _fxn(1)
            return super().num(v)

        def cond(self, key, op, v):
            if key.startswith("sr_loc_port_"):
                return (key[len("sr_loc_port_"):] in self.ports) == (v == "yes")
            return super().cond(key, op, v)

    def test_the_supply_hover_by_the_fleet(self):
        """Review of #2355: no hover for an empty slot, the base months and the tenders' multiplier
        beside other ships, and a fleet of tenders alone its own line."""
        for roles, hover in (({}, 0), ({"war": (10, 10), "tender": (5, 5)}, 1), ({"war": (10, 10)}, 1),
                             ({"tender": (5, 5)}, 2)):
            with self.subTest(roles=roles):
                fx = _Fx(op=1)
                if roles:
                    fx.fleet(1, loc=1, **roles)
                self.assertEqual(fx.num("sr_fl_1_supply_hover"), _fxn(hover))
        rows = _raw(ROOT / "gui/journal_entry_widgets/sr_fleets_generated_rows.gui")
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                for which, block in ((1, "fl_supply_tt"), (2, "fl_supply_tenders_visible")):
                    self.assertEqual(len(re.findall(
                        rf'blockoverride "{block}" \{{\s*visible = "\[EqualTo_CFixedPoint\( JournalEntry\.GetCountry\.MakeScope'
                        rf"\.ScriptValue\('sr_fl_{n}_supply_hover'\), '\(CFixedPoint\){which}' \)\]\"", rows)), 2)
        gui = _raw(ROOT / "gui/journal_entry_widgets/space_race_widget.gui")
        self.assertEqual(len(re.findall(r'tooltip = "je_space_race_widget_fl_supply_tenders_tt"\s*block "fl_supply_tenders_visible" '
                                        r'\{\s*visible = no\s*\}', gui)), 2)
        loc = _loc_english()
        tenders = loc["je_space_race_widget_fl_supply_tenders_tt"]
        self.assertTrue(tenders.startswith("$je_space_race_widget_fl_supply_tt$"))
        self.assertIn("all tenders", tenders)
        self.assertIn("ScriptValue('sr_fl_endurance_tender')", tenders)
        cap = re.search(r"(?m)^sr_fl_endurance_tender = \{ value = (\d+) \}", _raw(FLEET_VALUES)).group(1)
        self.assertIn("Beside other ships, [concept_sr_role_tender]s multiply", loc["je_space_race_widget_fl_supply_tt"])
        self.assertIn(f"up to the #v {cap}#! months of tenders alone", loc["je_space_race_widget_fl_supply_tt"])

    def test_the_ai_s_supply_check_runs_with_and_without_a_spaceport(self):
        """Review of #2355: the check's arithmetic run, not read. To Jupiter, 33 months there and 33
        home (132 quarters each), with a margin of 3: a Spaceport there needs 36 months, none 69."""
        for port, supply, ok in ((True, 36, True), (True, 35.9, False), (False, 36, False), (False, 68.9, False),
                                 (False, 69, True)):
            with self.subTest(port=port, supply=supply):
                fx = self._LegFx(op=1)
                fx.fleet(1, loc=1, war=(10, 10), carrier=(10, 10))
                fx.over = {"sr_fl_1_leg_quarters_jupiter": 132, "sr_fl_1_return_quarters_jupiter": 132}
                fx.ports = {"jupiter"} if port else set()
                fx.vars["sr_fl_1_supply"] = _fxn(supply)
                self.assertEqual(fx.cond("sr_fl_1_ai_supplied_jupiter", "=", "yes"), ok)

    def test_a_fleet_in_flight_loses_the_marines_past_its_room(self):
        """Review of #2355: the trim stands outside the location branch, so it reaches a fleet in
        flight. Carriers at 5 of 10 hold 10 battalions now; the 6 past it leave."""
        fx = self._LegFx(op=1)
        fx.fleet(1, loc=1, carrier=(5, 10), marines=16, supply=1)
        del fx.vars["sr_fl_1_loc"]
        fx.vars["sr_fl_1_dest"] = _fxn(5)
        fx.effect("sr_fl_month_at", N=1)
        self.assertEqual(fx.vars["sr_fl_1_marines"], _fxn(10))

    def test_the_red_weeks_read_the_supply_against_the_leg(self):
        """Review of #2355: the weeks are plain while the supply covers the leg, red once it doesn't.
        Past the route limit (2026-12-05) they are red with the limit's own hover."""
        rows = _raw(ROOT / "gui/journal_entry_widgets/sr_fleets_generated_rows.gui")
        sv = "JournalEntry.GetCountry.MakeScope.ScriptValue"
        for n in range(1, gsf.SLOTS + 1):
            for lc in gsf.LOCATIONS:
                leg = f"{sv}('sr_fl_{n}_leg_quarters_{lc.key}')"
                covered = f"GreaterThanOrEqualTo_CFixedPoint( {sv}('sr_fl_{n}_supply_quarters'), {leg} )"
                within = f"GreaterThanOrEqualTo_CFixedPoint( {sv}('sr_route_limit_quarters'), {leg} )"
                head = 'blockoverride "{}" {{\n\t\t\t\t\t\tvisible = "[{}]"'.format
                with self.subTest(slot=n, loc=lc.key):
                    self.assertEqual(rows.count(head("dr_weeks", f"And( {within}, {covered} )")), 1)
                    self.assertEqual(rows.count(head("dr_weeks_short", f"And( {within}, Not( {covered} ) )")), 1)
                    self.assertEqual(rows.count(head("dr_weeks_long", f"Not( {within} )")), 1)
        gui = _raw(ROOT / "gui/journal_entry_widgets/space_race_widget.gui")
        self.assertIn('tooltip = "je_space_race_widget_dp_route_long_tt"\n\t\t\t\tblock "dr_weeks_long" {}', gui)

    def test_the_drives_concept_reads_the_chemical_capacity(self):
        cap = re.search(r"(?m)^sr_fl_capacity_chemical = \{ value = (\d+) \}", _raw(FLEET_VALUES)).group(1)
        self.assertIn(f"#v {cap}#! km/s", _loc_english()["concept_sr_drive_desc"].split("\\n")[1])

    def test_losses_keep_the_supply_s_share_and_never_add_months(self):
        """Review of #2355. A battle's screens take its losses first, which raises the tenders' share and
        the months a fleet carries: the supply stays as it was. Were the months to fall (stubbed here:
        the cut halves them), the supply keeps its share of them."""
        for roles, loss in (({"war": (10, 10), "tender": (10, 10)}, 5), ({"war": (10, 10), "tender": (10, 10)}, 15),
                            ({"carrier": (10, 10), "tender": (10, 10)}, 8)):
            with self.subTest(roles=roles, loss=loss):
                fx = self._MonthFx(op=1)
                fx.fleet(1, loc=4, supply=0.5, **roles)
                before, months = fx.vars["sr_fl_1_supply"], fx.num("sr_fl_1_endurance")
                fx.locals["sr_fl_loss"] = _fxn(loss)
                fx.effect("sr_fl_take_losses_at", N=1)
                self.assertGreaterEqual(fx.num("sr_fl_1_endurance"), months)
                self.assertEqual(fx.vars["sr_fl_1_supply"], before)

        class Halved(self._MonthFx):
            STUBS = self._MonthFx.STUBS + ("sr_fl_cut_role",)
            cut = False

            def stub(self, key):
                self.cut = self.cut or key == "sr_fl_cut_role"

            def num(self, v):
                out = super().num(v)
                return out // 2 if v == "sr_fl_1_endurance" and self.cut else out
        fx = Halved(op=1)
        fx.fleet(1, loc=4, war=(10, 10), tender=(10, 10), supply=0.5)   # 72 months, 36 of supply
        fx.locals["sr_fl_loss"] = _fxn(5)
        fx.effect("sr_fl_take_losses_at", N=1)
        self.assertEqual(fx.vars["sr_fl_1_supply"], _fxn(18))

    def test_an_ai_fleet_that_can_never_leave_is_disbanded(self):
        """Review of #2355, after the owner's ruling for the AI's colony fleets ("If neither is
        possible, just delete the fleet for AI"): away from a dock, out of supply and short of the
        cheapest leg out at any phase, an AI fleet is disbanded at once; a player's bleeds on, and one
        with the propellant for that leg waits for it."""
        for ai, dv, supply, gone in ((True, 1.0, 0, True), (False, 1.0, 0, False), (True, 3.0, 0, False),
                                     (True, 1.0, 2, False)):
            with self.subTest(ai=ai, dv=dv, supply=supply):
                fx = self._LegFx(op=1)
                fx.fleet(1, loc=5, war=(10, 10), carrier=(10, 10), marines=4)
                fx.ai = ai
                fx.over = {"sr_leg_dv_min_from_chemical_jupiter": 2.5}
                fx.vars["sr_fl_1_dv"], fx.vars["sr_fl_1_supply"] = _fxn(dv), _fxn(supply)
                fx.effect("sr_fl_month_at", N=1)
                self.assertEqual("sr_fl_1_loc" not in fx.vars, gone)
                self.assertEqual(fx.calls.count("sr_fl_clear_at"), int(gone))
                self.assertEqual(fx.calls.count("sr_fl_attrition_at"), int(not gone and supply == 0))
        # The trigger covers every location but Earth (always a dock) on every drive, by the drive's
        # cheapest leg, one line a drive: a fleet of rapid response alone short of its own leg flies
        # its drive's (2026-12-05).
        stranded = _block(_strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT)), "sr_fl_1_stranded")
        for lc in gsf.LOCATIONS[1:]:
            for level, name in enumerate(gsf.DRIVES):
                op = ">=" if level == len(gsf.DRIVES) - 1 else "="
                self.assertIn(f"AND = {{ var:sr_fl_1_loc = {lc.code} sr_fl_1_drive_value {op} {level} "
                              f"sr_fl_1_dv_value < sr_leg_dv_min_from_{name}_{lc.key} }}", stranded)
        self.assertEqual(stranded.count("AND = {"), (len(gsf.LOCATIONS) - 1) * len(gsf.DRIVES))
        self.assertNotIn("_pace", stranded)


class RapidResponseDeltaVTest(unittest.TestCase):
    """The owner, 2026-12-05: "Maybe we should just have them always have ~50% more delta V than
    other ships at the same drive?", then "Could we do double the delta V?" A fleet of rapid response hulls alone flies its own drive with
    sr_fl_rapid_dv_factor (gen_launch_windows.RAPID_DV_FACTOR, written here by the generator) times
    its propellant and that drive's rapid response legs, or the drive's own legs while it carries
    too little for them (the owner, 2026-12-05: "sure, let's add it"); its pace is its drive's and half a level
    more, so it outruns its drive's other fleets in a battle and not the next drive's."""

    def test_the_factor_is_written_from_the_generator_s_one_constant(self):
        values = _strip(_raw(gsf.ROOT / gsf.VALUES_OUT))
        self.assertIn(f"sr_fl_rapid_dv_factor = {{ value = {gsf.glw._num(gsf.glw.RAPID_DV_FACTOR)} }}", values)
        self.assertEqual(gsf.glw.RAPID_DV_FACTOR, 2)
        # The concept says it in words ("twice the propellant"), so a new factor needs new words.
        self.assertIn("carries twice the propellant of its [concept_sr_drive]",
                      _loc_english()["concept_sr_role_rapid_desc"])
        hand = _strip(_raw(FLEET_VALUES))
        self.assertNotRegex(hand, r"(?m)^sr_fl_rapid_dv_factor =")
        self.assertEqual(list(gsf.PACE_LEGS.items()),
                         [(0, "chemical"), (0.5, "rapid_chemical"), (1, "fusion"), (1.5, "rapid_fusion"),
                          (2, "torch"), (2.5, "rapid_torch"), (3, "antimatter"), (3.5, "rapid_antimatter")])

    def test_capacity_and_pace_run(self):
        caps = {name: Decimal(re.search(rf"(?m)^sr_fl_capacity_{name} = \{{ value = (\d+) \}}",
                                        _raw(FLEET_VALUES)).group(1)) for name in gsf.DRIVES}
        for drive, name in enumerate(gsf.DRIVES):
            for roles, rapid in (({"rapid": (10, 10)}, True), ({"rapid": (10, 10), "war": (1, 1)}, False),
                                 ({"war": (10, 10)}, False)):
                with self.subTest(drive=name, roles=roles):
                    fx = _Fx(op=1)
                    fx.fleet(1, loc=1, drive=drive, **roles)
                    self.assertEqual(fx.cond("sr_fl_1_all_rapid", "=", "yes"), rapid)
                    self.assertEqual(fx.num("sr_fl_1_pace"), _fxn(drive + (0.5 if rapid else 0)))
                    self.assertEqual(fx.num("sr_fl_1_dv_capacity"), _fxn(caps[name] * (Decimal(str(gsf.glw.RAPID_DV_FACTOR)) if rapid else 1)))

    # Earth to Jupiter and home, by the reader: (quarters, delta-v). Its own leg is faster and dearer.
    LEGS = {"out": {"": (132, 8), "rapid_": (55, 12)}, "home": {"": (131, 5), "rapid_": (68, 8)}}

    def _legs_fx(self, drive, dv, legs=None, **roles):
        fx = SupplyInTransitTest._LegFx(op=1)
        fx.fleet(1, loc=1, drive=drive, **roles)
        fx.vars["sr_fl_1_dv"] = _fxn(dv)
        for name in gsf.DRIVES:
            for prefix in ("", "rapid_"):
                for way, (a, b) in (("out", ("earth", "jupiter")), ("home", ("jupiter", "earth"))):
                    q, d = (legs or self.LEGS)[way][prefix]
                    fx.over[f"sr_leg_quarters_{prefix}{name}_{a}_{b}"] = q
                    fx.over[f"sr_leg_dv_{prefix}{name}_{a}_{b}"] = d
        return fx

    def test_short_of_its_own_leg_it_flies_its_drive_s(self):
        """The owner, 2026-12-05, on the review's finding that a fleet of rapid response alone was
        worse off than an ordinary fleet with the same propellant ("sure, let's add it"): it flies its
        own leg while it carries that leg's delta-v, and its drive's ordinary leg otherwise. The
        quarters and the delta-v make the same test, so the popup shows, the order charges and the
        fleet flies one transfer. The leg home (the AI's return checks) makes it with what is left
        after the leg there. A fleet with any other role flies its drive's legs whatever it carries."""
        for drive, name in enumerate(gsf.DRIVES):
            for dv, out, home in ((20, "rapid_", "rapid_"), (19, "rapid_", ""), (12, "rapid_", ""),
                                  (11.9, "", ""), (7, "", "")):
                with self.subTest(drive=name, dv=dv):
                    fx = self._legs_fx(drive, dv, rapid=(10, 10))
                    self.assertEqual((fx.num("sr_fl_1_leg_quarters_jupiter"), fx.num("sr_fl_1_leg_dv_jupiter")),
                                     tuple(_fxn(x) for x in self.LEGS["out"][out]))
                    self.assertEqual((fx.num("sr_fl_1_return_quarters_jupiter"), fx.num("sr_fl_1_return_dv_jupiter")),
                                     tuple(_fxn(x) for x in self.LEGS["home"][home]))
            # Out on the ordinary leg (its own costs 30), home on its own: what the leg there leaves
            # (20 - 8) covers the rapid leg home (8). Review of #2418: the cases above can't tell that
            # threshold from the rapid leg out plus the rapid leg home (38 here).
            dear = {"out": {"": (132, 8), "rapid_": (55, 30)}, "home": self.LEGS["home"]}
            with self.subTest(drive=name, dv=20, rapid_out=30):
                fx = self._legs_fx(drive, 20, legs=dear, rapid=(10, 10))
                self.assertEqual((fx.num("sr_fl_1_leg_quarters_jupiter"), fx.num("sr_fl_1_leg_dv_jupiter")),
                                 (_fxn(132), _fxn(8)))
                self.assertEqual((fx.num("sr_fl_1_return_quarters_jupiter"), fx.num("sr_fl_1_return_dv_jupiter")),
                                 (_fxn(68), _fxn(8)))
            with self.subTest(drive=name, roles="rapid and a warship"):
                fx = self._legs_fx(drive, 20, rapid=(10, 10), war=(1, 1))
                self.assertEqual(fx.num("sr_fl_1_leg_quarters_jupiter"), _fxn(132))
                self.assertEqual(fx.num("sr_fl_1_return_quarters_jupiter"), _fxn(131))

    def test_the_order_reads_the_leg_before_it_spends(self):
        """At the threshold the order must read the quarters and the delta-v before it takes the
        delta-v from the tanks: read after, the quarters would see what is left and name the other
        leg."""
        dispatch = _block(_strip(_raw(FLEET_EFFECTS)), "sr_fl_dispatch")
        spend = dispatch.index("name = sr_fl_$N$_dv\n")
        for local in ("sr_fl_leg_dv", "sr_fl_leg_quarters"):
            self.assertLess(dispatch.index(f"set_local_variable = {{ name = {local} value = "), spend, local)

    def test_the_concept_names_the_slower_leg_and_fits_its_hovers(self):
        """The owner, 2026-12-05, asked whether the concept should name the fallback at the cost of
        other text: "sure". It does, and every hover it fills stays at or under long_tooltip_audit's
        500 characters with the concept links read as their names, the Fleets window's role hover
        (its figure line after) the longest. The battle screening it dropped is the warships' concept's."""
        loc = _loc_english()
        desc = loc["concept_sr_role_rapid_desc"]
        self.assertIn("When short of propellant for its faster leg, it takes their slower leg.", desc)
        self.assertIn("In battle, it is still slower than fleets on the next drive.", desc)
        self.assertIn("Warships and [concept_sr_role_rapid]s take a fleet's losses first",
                      loc["concept_sr_role_warship_desc"])

        def shown(value, depth=0):
            self.assertLess(depth, 6)
            value = re.sub(r"\$(\w+)\$", lambda m: shown(loc[m.group(1)], depth + 1), value)
            value = re.sub(r"\[(concept_\w+)\]", lambda m: shown(loc[m.group(1)], depth + 1), value)
            return re.sub(r"#\w+ ", "", value).replace("#!", "").replace("\\n", "\n")
        hovers = {"concept": loc["concept_sr_role_rapid"] + "\n" + desc}
        hovers.update((k, loc[k]) for k in ("je_space_race_widget_fw_role_rapid_tt",
                                            "je_space_race_widget_sc_role_rapid_tt"))
        for name, value in hovers.items():
            with self.subTest(hover=name):
                self.assertLessEqual(len(shown(value)), 500)

    def test_a_stranded_rapid_fleet_reads_its_drive_s_cheapest_leg(self):
        """At every pace, rapid response alone or not: away from a dock, out of supply, stranded below
        its drive's cheapest leg out of where it is, and not at it."""
        self.assertNotIn("min_from_rapid", _raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        for pace, reader in gsf.PACE_LEGS.items():
            drive = gsf.DRIVES.index(reader.removeprefix("rapid_"))
            roles = {"rapid": (10, 10)} if reader.startswith("rapid_") else {"war": (10, 10)}
            for dv, stranded in ((2.4, True), (2.5, False)):
                with self.subTest(pace=pace, dv=dv):
                    fx = SupplyInTransitTest._LegFx(op=1)
                    fx.fleet(1, loc=5, drive=drive, **roles)
                    self.assertEqual(fx.num("sr_fl_1_pace"), _fxn(pace))
                    fx.over = {f"sr_leg_dv_min_from_{d}_jupiter": (2.5 if d == gsf.DRIVES[drive] else 99)
                               for d in gsf.DRIVES}
                    fx.vars["sr_fl_1_dv"], fx.vars["sr_fl_1_supply"] = _fxn(dv), 0
                    self.assertEqual(fx.cond("sr_fl_1_stranded", "=", "yes"), stranded)

    class _DockFx(SupplyInTransitTest._MonthFx):
        """A month at Earth with Space Command running: the repair brings every role back to full
        (the repair's own figures are DamageRepairTest's), and the marines' refill is recorded."""
        STUBS = SupplyInTransitTest._MonthFx.STUBS + ("sr_fl_repair_roles_at", "sr_fl_marines_refill_at")

        def cond(self, key, op, v):
            return v == "yes" if key == "sr_sc_operational" else super().cond(key, op, v)

        def num(self, v):
            if v == "sr_drive_level":
                return 0
            if v == "te_history_month_index":
                return _fxn(100)
            return super().num(v)

        def stub(self, key):
            if key == "sr_fl_repair_roles_at":
                for role in gsf.ROLES:
                    if f"sr_fl_1_{role.key}_full" in self.vars:
                        self.vars[f"sr_fl_1_{role.key}"] = self.vars[f"sr_fl_1_{role.key}_full"]

    def test_a_dock_refills_propellant_after_the_repair(self):
        """Review of the rapid branch (2026-12-05): a fleet of rapid response hulls whose warships are
        shot to nothing counts as rapid response alone, so a dock that refilled its tanks before the
        repair filled them to the rapid tank (twice its drive's: 26 km/s on chemical rockets), and the
        repair, bringing the warships back, left it an ordinary fleet at 26 of 13. The refill now
        follows the repair, as the supply's does."""
        fx = self._DockFx(op=1)
        fx.fleet(1, loc=1, dv=0, rapid=(10, 10), war=(0, 5))
        self.assertTrue(fx.cond("sr_fl_1_all_rapid", "=", "yes"))
        self.assertEqual(fx.num("sr_fl_1_dv_capacity"), _fxn(26))
        fx.effect("sr_fl_month_at", N=1)
        self.assertIn("sr_fl_repair_roles_at", fx.calls)
        self.assertFalse(fx.cond("sr_fl_1_all_rapid", "=", "yes"))
        self.assertEqual((fx.vars["sr_fl_1_dv"], fx.num("sr_fl_1_dv_capacity")), (_fxn(13), _fxn(13)))
        # Rapid response alone, nothing to repair: it fills to its own tank.
        fx = self._DockFx(op=1)
        fx.fleet(1, loc=1, dv=0, rapid=(10, 10))
        fx.effect("sr_fl_month_at", N=1)
        self.assertEqual(fx.vars["sr_fl_1_dv"], _fxn(26))


class ArrivalNoticeTest(unittest.TestCase):
    """The owner, 2026-12-04: "Notification when fleets arrive somewhere?" A
    player's fleet that lands posts one feed notice, its type naming the place,
    from the landing itself (no extra polling)."""

    def test_a_landing_posts_the_place_s_notice(self):
        effects = _strip(_raw(FLEET_EFFECTS))
        arrive = _block(effects, "sr_fl_arrive_at")
        self.assertRegex(arrive, r"set_variable = \{ name = sr_fl_\$N\$_loc value = var:sr_fl_\$N\$_dest \}")
        self.assertLess(arrive.index("set_variable = { name = sr_fl_$N$_loc"), arrive.index("sr_fl_arrival_notice"))
        self.assertRegex(arrive, r"limit = \{ is_player = yes \}\s*sr_fl_arrival_notice = \{ N = \$N\$ \}")
        notice = _block(effects, "sr_fl_arrival_notice")
        posted = re.findall(r"var:sr_fl_\$N\$_loc = (\d+) \} post_notification = sr_fleet_arrived_(\w+)_notice", notice)
        self.assertEqual([(int(code), key) for code, key in posted], [(lc.code, lc.key) for lc in gsf.LOCATIONS])
        messages = _raw(ROOT / "common/messages/extra_messages.txt")
        loc = _loc_english()
        for lc in gsf.LOCATIONS:
            with self.subTest(location=lc.key):
                name = f"sr_fleet_arrived_{lc.key}_notice"
                self.assertRegex(messages, rf"(?m)^{name} = \{{\s*type = country")
                # One Message Settings group, so a player can mute them all.
                self.assertRegex(messages, rf'(?m)^{name} = \{{[^}}]*group = "te_space_fleet_notification_group"')
                for part in ("name", "desc", "tooltip"):
                    self.assertIn(f"notification_{name}_{part}", loc)
                self.assertIn(f"$sr_loc_name_{lc.key}$", loc[f"notification_{name}_name"])
                self.assertIn(f"sr_loc_name_{lc.key}", loc)
        self.assertIn("te_space_fleet_notification_group", loc)


class HoverLengthTest(unittest.TestCase):
    """Review of #1285: the posture buttons' and Target's hovers, built at
    runtime (IsValidTooltip, te_tt_break, ExecuteTooltip) where
    long_tooltip_audit can't see them, stay under 500 rendered characters in
    the worst case: every listed reason, every price that may show."""

    LIMIT = 500

    @classmethod
    def setUpClass(cls):
        cls.sguis = _strip(_raw(SGUIS))
        cls.loc = _loc_english()

    @staticmethod
    def _decide(limit, ctx):
        """True, False, or None (unknown: either may hold) for a limit's
        terms, from the pick and whether the fleet is at Earth."""
        def term(key, op, value):
            if key == "scope:pick":
                return ctx["pick"] == int(value)
            if key == "sr_fl_op_check" and isinstance(value, list) and value == [("TEST", "=", "at_earth")]:
                return ctx["at_earth"]
            if key == "OR":
                parts = [term(*t) for t in value]
                return True if True in parts else (None if None in parts else False)
            if key == "AND":
                return HoverLengthTest._decide(value, ctx)
            if key == "NOT":
                inner = HoverLengthTest._decide(value, ctx)
                return None if inner is None else not inner
            return None
        parts = [term(*t) for t in limit]
        return False if False in parts else (None if None in parts else True)

    def _lines(self, stmts, ctx):
        """The worst case's listed keys: an undecided branch counts its longest
        arm, an if-chain its longest taken arm."""
        out, i = [], 0
        while i < len(stmts):
            key, _, value = stmts[i]
            if key == "custom_tooltip":
                out.append(value if isinstance(value, str) else dict((k, v) for k, _, v in value)["text"])
            elif key in ("if", "trigger_if"):
                arms, j = [], i
                while j < len(stmts) and (j == i or stmts[j][0] in ("else_if", "else", "trigger_else")):
                    body = stmts[j][2]
                    limit = next((v for k, _, v in body if k == "limit"), None)
                    arms.append((self._decide(limit, ctx) if limit is not None else True,
                                 [s for s in body if s[0] != "limit"]))
                    j += 1
                worst = []
                for decided, body in arms:
                    if decided is False:
                        continue
                    lines = self._lines(body, ctx)
                    worst = max(worst, lines, key=lambda ks: sum(_rendered_length(self.loc, k) + 1 for k in ks))
                    if decided is True:
                        break
                out += worst
                i = j
                continue
            elif key in ("AND", "OR"):
                out += self._lines(value, ctx)
            i += 1
        return out

    def _hover(self, sgui, ctx):
        body = _parse_script(_block(self.sguis, sgui))
        valid = next(v for k, _, v in body if k == "is_valid")
        effect = next(v for k, _, v in body if k == "effect")
        keys = self._lines(valid, ctx), self._lines(effect, ctx)
        total = sum(sum(_rendered_length(self.loc, k) for k in part) + max(len(part) - 1, 0) for part in keys) + 2
        return total, keys

    def test_the_posture_buttons_and_target_stay_short(self):
        worst = {}
        for sgui, picks in (("sr_fleet_set_posture_sgui", (1, 2, 3, 4)), ("sr_fleet_set_target_sgui", (1,))):
            for pick in picks:
                for at_earth in (False, True):
                    total, keys = self._hover(sgui, {"pick": pick, "at_earth": at_earth})
                    worst[(sgui, pick, at_earth)] = total
                    with self.subTest(sgui=sgui, pick=pick, at_earth=at_earth, keys=keys):
                        self.assertLessEqual(total, self.LIMIT)
                        self.assertTrue(keys[1], "no effect lines read")
        # the walk reads the prices: Interdict's is its longest case
        self.assertGreater(worst[("sr_fleet_set_posture_sgui", 4, False)], 400)


def _gui_type(text, name):
    """A GUI type's body (`type <name> = <base> {`)."""
    m = re.search(rf"(?m)^\ttype {re.escape(name)} = [\w.]+ \{{", text)
    assert m, f"no type {name}"
    body, _ = _gui_block(text[m.start():].replace(m.group(0).strip(), "TYPE = {", 1), "TYPE")
    return body


def _enclosing(text, marker):
    """The opener and body of the innermost block around the one marker."""
    assert text.count(marker) == 1, f"{marker} {text.count(marker)} times"
    depth = 0
    for i in range(text.index(marker), -1, -1):
        if text[i] == "}":
            depth += 1
        elif text[i] == "{":
            if depth == 0:
                opener = re.search(r"([\w\"]+)\s*=?\s*$", text[:i]).group(1)
                body, _ = _gui_block("X = " + text[i:], "X")
                return opener, body
            depth -= 1
    raise AssertionError(f"no block around {marker}")


class RouteLimitTest(unittest.TestCase):
    """The owner's route limit (#2422): no fleet sets out on a trip of more than
    168 months (672 quarters, shown as weeks), double a tender fleet's 84 months
    of supply, and no colony fleet, under any program, on a transit of more."""

    LIMIT_Q = 4 * gss.ROUTE_LIMIT_MONTHS

    class _Leg(_Fx):
        """_Fx with slot 1 at Earth, its legs all `quarters` long, propellant and
        strength to spare, and the triggers a departure reads besides stubbed."""
        STUBBED = {"sr_sc_operational": True, "sr_launches_barred": False,
                   "sr_fl_1_refitting": False, "sr_fl_1_colony_alone": False,
                   "sr_launch_departs_free": True, "sr_launch_departs_paid": False}

        def __init__(self, quarters=0, transit=0):
            super().__init__()
            self.quarters, self.transit = quarters, transit
            raw = _fx_top_raw(_raw(gss.ROOT / gss.VALUES_OUT))
            self.limits = {k: _fx_parse(_fx_tokens(raw[k]))[0] for k in ("sr_route_limit_months", "sr_route_limit_quarters")}
            self.vars["sr_fl_1_loc"] = _fxn(1)

        def num(self, v):
            if isinstance(v, str):
                if v.startswith("sr_fl_1_leg_quarters_"):
                    return _fxn(self.quarters)
                if v.startswith("sr_transit_months_"):
                    return _fxn(self.transit)
                if v.startswith("sr_fl_1_leg_dv_"):
                    return 0
                if v in ("sr_fl_1_dv_value", "sr_fl_1_strength"):
                    return _fxn(100)
                if v == "sr_launch_never":
                    return _fxn(999)
                if v in self.limits:
                    return self.calc(self.limits[v])
            return super().num(v)

        def cond(self, key, op, v):
            if key in self.STUBBED:   # `= yes`, `= no`, or a call with arguments
                return self.STUBBED[key] == (v != "no")
            return super().cond(key, op, v)

    def test_the_limit_is_168_months(self):
        fx = self._Leg()
        self.assertEqual(fx.num("sr_route_limit_months"), _fxn(168))
        self.assertEqual(fx.num("sr_route_limit_quarters"), _fxn(self.LIMIT_Q))

    def test_a_fleet_sets_out_on_the_longest_trip_and_no_longer(self):
        for loc in gsf.LOCATIONS[1:]:
            with self.subTest(loc=loc.key):
                self.assertTrue(self._Leg(self.LIMIT_Q).cond(f"sr_fl_1_may_depart_{loc.key}", "=", "yes"))
                self.assertFalse(self._Leg(self.LIMIT_Q + 1).cond(f"sr_fl_1_may_depart_{loc.key}", "=", "yes"))

    def test_go_says_why_only_for_a_trip_too_long(self):
        for loc in gsf.LOCATIONS[1:]:
            for quarters, too_long in ((self.LIMIT_Q, False), (self.LIMIT_Q + 1, True)):
                with self.subTest(loc=loc.key, quarters=quarters):
                    fx = self._Leg(quarters)
                    self.assertFalse(fx.cond("sr_fl_1_pick_too_long", "=", "yes"), "no pick, no reason")
                    fx.vars["sr_fl_dest_pick_1"] = _fxn(loc.code)
                    self.assertEqual(fx.cond("sr_fl_1_pick_too_long", "=", "yes"), too_long)
                    fx.vars["sr_fl_1_loc"] = _fxn(loc.code)   # already there: no trip
                    self.assertFalse(fx.cond("sr_fl_1_pick_too_long", "=", "yes"))

    def test_every_departure_of_every_slot_reads_the_limit(self):
        triggers = _fx_top_raw(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        for n in range(1, gsf.SLOTS + 1):
            for loc in gsf.LOCATIONS:
                with self.subTest(n=n, loc=loc.key):
                    self.assertIn(f"sr_fl_{n}_leg_quarters_{loc.key} <= sr_route_limit_quarters",
                                  triggers[f"sr_fl_{n}_may_depart_{loc.key}"])

    def test_the_races_only_draw_never_picks_a_site_past_the_limit(self):
        raw = _fx_top_raw(_raw(gsf.glw.ROOT / gsf.glw.VALUES_OUT))
        keys = [k[len("sr_launch_cost_"):] for k in raw if k.startswith("sr_launch_cost_")]
        self.assertGreater(len(keys), 10)
        for k in keys:
            block = _fx_parse(_fx_tokens(raw[f"sr_launch_cost_{k}"]))[0]
            for months, cost in ((168, 0), (169, 999)):
                with self.subTest(body=k, months=months):
                    self.assertEqual(self._Leg(transit=months).calc(block), _fxn(cost))

    def test_a_colony_target_waits_on_the_limit(self):
        ready = _fx_top_raw(_raw(gss.ROOT / gss.TRIGGERS_OUT))["sr_cf_target_ready"]
        arms = re.findall(r"AND = \{ var:sr_cf_target = \d+ .*", ready)
        self.assertGreater(len(arms), 20)
        for arm in arms:
            with self.subTest(arm=arm[:40]):
                self.assertRegex(arm, r"sr_transit_months_\w+ <= sr_route_limit_months")

    def test_the_text_states_the_limit(self):
        loc = _loc_english()
        weeks, months, years = self.LIMIT_Q, gss.ROUTE_LIMIT_MONTHS, gss.ROUTE_LIMIT_MONTHS // 12
        self.assertEqual(gss.ROUTE_LIMIT_MONTHS % 12, 0)
        for key, figure in (("je_space_race_widget_dp_route_long_tt", f"#v {weeks}#! weeks"),
                            ("sr_fl_route_long_tt", f"#v {weeks}#! weeks"),
                            ("sr_cf_target_too_long_tt", f"#v {months}#! months"),
                            ("je_space_race_widget_cf_destination_auto_contested", f"within {years} years"),
                            ("je_space_race_widget_howc_fleets", f"within {years} years")):
            with self.subTest(key=key):
                self.assertIn(figure, loc[key])
        guide = _raw(ROOT / "docs/player_guide/16-space.md")
        self.assertIn(f"{years} years", guide)
        self.assertNotIn("15 years", guide)
        self.assertNotIn("15-year", guide)


class HandWrittenWiringTest(unittest.TestCase):
    """Review of #1285: what the generated overrides can't show, the
    hand-written types' and effects' wiring: which element carries which
    block, each note's text against its code, each posture's value."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _raw(ROOT / "gui/journal_entry_widgets/space_race_widget.gui")
        rows = _raw(gsf.ROOT / gsf.GUI_OUT)
        cls.dest_slots = _gui_blocks(rows[rows.index("type te_sr_dest_popup_body"):rows.index("type te_sr_ftarget_popup_body")],
                                     "te_sr_dest_slot")
        cls.display = _strip(_raw(gsf.ROOT / gsf.DISPLAY_OUT))
        cls.combat = _strip(_raw(COMBAT_EFFECTS))

    def _button_and_lit(self, type_name, button_blocks, lit_blocks, button_text, lit_text, lit_tooltip):
        body = _gui_type(self.gui, type_name)
        for marker in button_blocks:
            with self.subTest(type=type_name, marker=marker):
                opener, block = _enclosing(body, f'block "{marker}" {{}}')
                self.assertEqual(opener, "button")
                self.assertIn("using = default_button_action", block)
                if button_text:
                    self.assertIn(f'text = "{button_text}"', block)
        for marker in lit_blocks:
            with self.subTest(type=type_name, marker=marker):
                opener, block = _enclosing(body, f'block "{marker}" {{}}')
                self.assertEqual(opener, "icon")
                self.assertIn("using = selected_tabs", block)
                if lit_text:
                    self.assertIn(f'text = "{lit_text}"', block)
                if lit_tooltip:
                    self.assertIn(f'tooltip = "{lit_tooltip}"', block)

    def test_the_posture_choice_lights_the_held_posture(self):
        """M16: the button carries pc_shown and pc_action, the lit icon
        pc_selected and the held posture's hover."""
        self._button_and_lit("te_sr_posture_choice", ("pc_shown", "pc_action"), ("pc_selected", "pc_held_tooltip"),
                             None, None, None)
        row = _gui_type(self.gui, "te_sr_fleet_row")
        choices = _gui_blocks(row, "te_sr_posture_choice")
        self.assertEqual(len(choices), 4)
        for p, choice in zip(gsf.POSTURES, choices):
            with self.subTest(posture=p):
                self.assertEqual(_override_body(choice, "pc_label").strip(), f'text = "je_space_race_widget_fl_posture_{p}"')
                self.assertEqual(_override_body(choice, "pc_shown").strip(), f'block "fl_posture_{p}_choice" {{}}')
                self.assertEqual(_override_body(choice, "pc_selected").strip(), f'block "fl_posture_{p}_selected" {{}}')
                self.assertEqual(_override_body(choice, "pc_action").strip(), f'block "fl_posture_{p}_button" {{}}')
                self.assertEqual(_override_body(choice, "pc_held_tooltip").strip(),
                                 f'tooltip = "je_space_race_widget_fl_posture_{p}_held_tt"')

    def test_choose_and_target_buttons_and_their_marks(self):
        """M17: Choose and Target are the buttons, Chosen and Targeted the lit
        marks, each with its hover."""
        self._button_and_lit("te_sr_dest_row", ("dr_choose_visible", "dr_button"), ("dr_chosen_visible",),
                             "je_space_race_widget_dp_choose", "je_space_race_widget_dp_chosen",
                             "je_space_race_widget_dp_chosen_tt")
        self._button_and_lit("te_sr_ftarget_row", ("fr_target_visible", "fr_button"), ("fr_targeted_visible",),
                             "je_space_race_widget_ss_target_button", "je_space_race_widget_ft_targeted",
                             "je_space_race_widget_ft_targeted_tt")

    def test_each_why_note_reads_its_code(self):
        """M13: note n's text is the reason code n stands for, and the code
        is set from that reason."""
        slot = _gui_type(self.gui, "te_sr_dest_slot")
        reasons = {1: ("refit", r"sr_fl_{n}_refitting = yes"),
                   2: ("weak", r"sr_fl_{n}_strength < sr_fl_minimum_strength NOT = { sr_fl_{n}_colony_alone = yes }"),
                   3: ("barred", r"sr_fl_{n}_at_earth = yes sr_launches_barred = yes"),
                   4: ("no_sc", r"NOT = { sr_sc_operational = yes } NOT = { sr_fl_{n}_colony_alone = yes }")}
        for code, (word, condition) in reasons.items():
            with self.subTest(code=code):
                opener, note = _enclosing(slot, f'block "dp_why_{code}_visible" {{}}')
                self.assertEqual(opener, "te_sr_note")
                self.assertEqual(re.findall(r'text = "(\w+)"', note), [f"je_space_race_widget_dp_why_{word}"])
                for n in range(1, gsf.SLOTS + 1):
                    why = _block(self.display, f"sr_disp_fl_{n}_why")
                    self.assertIn(f"limit = {{ {condition.replace('{n}', str(n))} }} value = {code} }}", why)

    def test_the_propellant_cells_split_on_one_comparison(self):
        """M20: covered shows where the fleet carries at least the leg's
        delta-v (equal included), short exactly where it doesn't."""
        for n, slot in enumerate(self.dest_slots, 1):
            for lc, row in zip(gsf.LOCATIONS, _gui_blocks(slot, "te_sr_dest_row")):
                with self.subTest(slot=n, location=lc.key):
                    covered = re.search(r'visible = "\[(.*)\]"', _override_body(row, "dr_dv_covered")).group(1)
                    self.assertEqual(covered, f"GreaterThanOrEqualTo_CFixedPoint( "
                                              f"JournalEntry.GetCountry.MakeScope.ScriptValue('sr_fl_{n}_dv_value'), "
                                              f"JournalEntry.GetCountry.MakeScope.ScriptValue('sr_fl_{n}_leg_dv_{lc.key}') )")
                    self.assertIn(f'visible = "[Not( {covered} )]"', _override_body(row, "dr_dv_short"))

    def test_station_and_stand_off_set_their_own_values(self):
        """M2: each posture button's branch sets its own posture."""
        body = _block(self.combat, "sr_fl_set_posture_at")
        for p in (3, 4):
            with self.subTest(posture=p):
                self.assertRegex(body, rf"limit = \{{ scope:pick = {p} \}}\s*"
                                       rf"set_variable = \{{ name = sr_fl_\$N\$_posture value = {p} \}}")
        self.assertRegex(body, r"if = \{\s*limit = \{ scope:pick = 1 \}\s*set_variable = \{ name = sr_fl_\$N\$_posture value = 1 \}\s*\}\s*"
                               r"else = \{\s*set_variable = \{ name = sr_fl_\$N\$_posture value = 2 \}\s*\}")
        # ... and the else arm is reached only by Stand off
        self.assertRegex(body, r"OR = \{\s*scope:pick = 1\s*scope:pick = 2\s*\}")
        self.assertEqual(len(re.findall(r"name = sr_fl_\$N\$_posture value = \d", body)), 4)


class MarinesPopupTest(unittest.TestCase):
    """Land and Embark open a list of our colonies at the fleet's location
    (owner, 2026-11-24: Mercury and Venus share a location, and Land always
    chose Venus, Embark took from Venus first). One amount, with - and +,
    serves both: a row's Land puts up to it of the marines aboard at that
    colony, its Embark takes up to it of ours there back aboard."""

    @classmethod
    def setUpClass(cls):
        rows = _raw(gsf.ROOT / gsf.GUI_OUT)
        cls.fleet_rows = _gui_blocks(rows[rows.index("type te_sr_fleet_rows"):rows.index("type te_sr_location_cells")],
                                     "te_sr_fleet_row")
        cls.slots = _gui_blocks(rows[rows.index("type te_sr_land_popup_body"):], "te_sr_land_slot")
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.gen_triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        cls.values = _strip(_raw(gsf.ROOT / gsf.VALUES_OUT))
        cls.hand = _strip(_raw(FLEET_EFFECTS))
        sguis = _strip(_raw(SGUIS))
        cls.sguis = {name: _block(sguis, name) for name in (
            "sr_fleet_land_sgui", "sr_fleet_embark_sgui", "sr_fleet_land_on_sgui", "sr_fleet_embark_from_sgui",
            "sr_fleet_ld_step_sgui")}

    def test_land_and_embark_set_the_amount_and_open_the_list(self):
        for button, sgui, action in (("fl_land_button", "sr_fleet_land_sgui", "ld_open_land"),
                                     ("fl_embark_button", "sr_fleet_embark_sgui", "ld_open_embark")):
            self.assertIn(f"sr_fl_by_op = {{ DO = {action} }}", self.sguis[sgui])
            for n, row in enumerate(self.fleet_rows, 1):
                with self.subTest(button=button, slot=n):
                    body = _override_body(row, button)
                    onclicks = re.findall(r'(?m)^\s*onclick = "(.*)"$', body)
                    self.assertEqual(len(onclicks), 2)
                    # The amount first, then the popup.
                    self.assertTrue(onclicks[0].startswith(f"[GetScriptedGui('{sgui}').Execute("))
                    self.assertEqual(onclicks[1], f"[GetVariableSystem.Set('te_popup', 'sr_land_{n}')]")
                    self.assertIn(f"GetScriptedGui('{sgui}').IsValid(", body)
        self.assertIn("sr_fl_op_check = { TEST = can_land }", self.sguis["sr_fleet_land_sgui"])
        self.assertIn("sr_fl_op_check = { TEST = can_embark }", self.sguis["sr_fleet_embark_sgui"])
        land = _block(self.generated, "sr_fl_ld_open_land_at")
        self.assertIn("set_variable = { name = sr_ld_amt value = sr_fl_$N$_marines_value }", land)
        embark = _block(self.generated, "sr_fl_ld_open_embark_at")
        self.assertIn("value = sr_fl_$N$_marine_capacity subtract = sr_fl_$N$_marines_value min = 0", embark)

    def test_the_amount_is_held_to_none_and_the_most(self):
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                most = _block(self.values, f"sr_fl_{n}_ld_most")
                self.assertEqual(most.strip(), f"value = sr_fl_{n}_marines_value min = sr_fl_{n}_marine_capacity")
                amount = _block(self.values, f"sr_fl_{n}_ld_amount")
                self.assertIn("if = { limit = { has_variable = sr_ld_amt } value = var:sr_ld_amt }", amount)
                self.assertRegex(amount, rf"max = sr_fl_{n}_ld_most\s*min = 0")
        step = _block(self.generated, "sr_fl_ld_step_at")
        self.assertIn(f"limit = {{ scope:pick = {gsf.XF_NONE} }}\n\t\tset_variable = {{ name = sr_ld_amt value = 0 }}", step)
        self.assertIn(f"limit = {{ scope:pick = {gsf.XF_ALL} }}\n\t\tset_variable = {{ name = sr_ld_amt value = sr_fl_$N$_ld_most }}",
                      step)
        for code, delta in gsf.XF_STEPS.items():
            with self.subTest(code=code):
                self.assertIn(f"limit = {{ scope:pick = {code} }}\n\t\tset_variable = {{ name = sr_ld_amt value = "
                              f"{{ value = sr_fl_$N$_ld_amount add = {delta} max = sr_fl_$N$_ld_most min = 0 }} }}", step)

    def test_the_amount_keys_pass_two_scopes(self):
        """The slot and the code alone: Transfer's third AddScope is unproven
        in game (TE_SELF_CHECK xfer_step_scope)."""
        for n, slot in enumerate(self.slots, 1):
            for block, codes in (("ld_less", gsf.XF_LESS), ("ld_more", gsf.XF_MORE)):
                body = _override_body(slot, block)
                with self.subTest(slot=n, block=block):
                    self.assertNotIn("AddScope( 'step'", body)
                    self.assertEqual(re.findall(r"AddScope\( 'pick', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)", body)[3:],
                                     [str(c) for c in codes])
                    self.assertEqual(set(re.findall(r"AddScope\( 'op', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)", body)),
                                     {str(n)})
                    self.assertIn("sr_fleet_ld_step_sgui", body)
        self.assertIn("sr_fl_by_op = { DO = ld_step }", self.sguis["sr_fleet_ld_step_sgui"])

    def test_a_row_per_world_shown_where_it_is_ours(self):
        self.assertEqual(len(self.slots), gsf.SLOTS)
        for n, slot in enumerate(self.slots, 1):
            with self.subTest(slot=n):
                self.assertEqual(_override_body(slot, "ld_visible").strip(),
                                 f"visible = \"[GetVariableSystem.HasValue('te_popup', 'sr_land_{n}')]\"")
                rows = _gui_blocks(slot, "te_sr_land_row")
                self.assertEqual([re.search(r'text = "sr_site_name_(\w+)"', r).group(1) for r in rows],
                                 [w.key for w in gss.panel_order()])
                for w, r in zip(gss.panel_order(), rows):
                    self.assertEqual(_override_body(r, "lr_visible").strip(),
                                     f"visible = \"[And( EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue("
                                     f"'sr_fl_{n}_loc_value'), '(CFixedPoint){gsf.CODE[gss.fleet_location(w)]}' ), "
                                     f"EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_site_{w.key}'), "
                                     f"'(CFixedPoint)1' ) )]\"")

    def test_each_row_passes_its_slot_and_world_and_stays_open(self):
        for n, slot in enumerate(self.slots, 1):
            for w, r in zip(gss.panel_order(), _gui_blocks(slot, "te_sr_land_row")):
                for block, sgui in (("lr_button", "sr_fleet_land_on_sgui"), ("lr_embark_button", "sr_fleet_embark_from_sgui")):
                    button = _override_body(r, block)
                    onclicks = re.findall(r'(?m)^\s*onclick = "(.*)"$', button)
                    with self.subTest(slot=n, world=w.key, button=block):
                        self.assertEqual(set(re.findall(r"AddScope\( 'op', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)",
                                                        button)), {str(n)})
                        self.assertEqual(set(re.findall(r"AddScope\( 'pick', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)",
                                                        button)), {str(w.index)})
                        # One click lands or embarks; the popup stays for the next colony.
                        self.assertEqual(len(onclicks), 1)
                        self.assertTrue(onclicks[0].startswith(f"[GetScriptedGui('{sgui}').Execute("))

    def test_a_body_for_a_fleet_away_shows_only_its_note(self):
        for n, (slot, row) in enumerate(zip(self.slots, self.fleet_rows), 1):
            with self.subTest(slot=n):
                here = re.search(r'visible = "\[(.*)\]"', _override_body(row, "fl_orders_visible")).group(1)
                self.assertEqual(_override_body(slot, "ld_here_visible").strip(), f'visible = "[{here}]"')
                self.assertEqual(_override_body(slot, "ld_gone_visible").strip(), f'visible = "[Not( {here} )]"')

    def test_each_pick_acts_on_that_world_alone(self):
        land, embark = self.sguis["sr_fleet_land_on_sgui"], self.sguis["sr_fleet_embark_from_sgui"]
        for sgui in (land, embark):
            self.assertIn("sr_fl_op_check = { TEST = pick_ours_here }", sgui)
            self.assertIn("sr_fl_op_check = { TEST = ld_some }", sgui)
        self.assertIn("sr_fl_op_check = { TEST = can_land }", land)
        self.assertIn("sr_fl_by_op = { DO = land_pick }", land)
        self.assertIn("sr_fl_op_check = { TEST = pick_has_marines }", embark)
        self.assertIn("sr_fl_op_check = { TEST = has_marine_room }", embark)
        self.assertIn("sr_fl_by_op = { DO = embark_pick }", embark)
        for effect, helper in (("sr_fl_land_pick_at", "sr_fl_land_some"), ("sr_fl_embark_pick_at", "sr_fl_embark_some")):
            body = _block(self.generated, effect)
            for w in gss.SITES:
                held = (f"global_var:sr_site_holder_{w.key} ?= this "
                        f"NOT = {{ has_global_variable = sr_site_occupier_{w.key} }}")
                with self.subTest(effect=effect, world=w.key):
                    self.assertRegex(body, rf"limit = \{{ scope:pick = {w.index} var:sr_fl_\$N\$_loc = {gsf.CODE[gss.fleet_location(w)]} "
                                           rf"{re.escape(held)} \}}\s*{helper} = \{{ N = \$N\$ KEY = {w.key} \}}")
            self.assertEqual(body.count(helper), len(gss.SITES))
        for n in range(1, gsf.SLOTS + 1):
            pick = _block(self.gen_triggers, f"sr_fl_{n}_pick_ours_here")
            for w in gss.SITES:
                with self.subTest(slot=n, world=w.key):
                    self.assertIn(f"AND = {{ scope:pick = {w.index} var:sr_fl_{n}_loc = {gsf.CODE[gss.fleet_location(w)]} "
                                  f"global_var:sr_site_holder_{w.key} ?= this "
                                  f"NOT = {{ has_global_variable = sr_site_occupier_{w.key} }} }}", pick)

    def test_land_and_embark_move_up_to_the_amount(self):
        land = _block(self.hand, "sr_fl_land_some")
        self.assertRegex(land, r"name = sr_fl_put\s*value = \{\s*value = sr_fl_\$N\$_ld_amount\s*"
                               r"max = sr_fl_\$N\$_marines_value\s*min = 0")
        self.assertRegex(land, r"value = sr_site_marines_value_\$KEY\$\s*add = local_var:sr_fl_put")
        self.assertRegex(land, r"value = sr_fl_\$N\$_marines_value\s*subtract = local_var:sr_fl_put")
        embark = _block(self.hand, "sr_fl_embark_some")
        self.assertRegex(embark, r"value = sr_fl_\$N\$_marine_capacity\s*subtract = sr_fl_\$N\$_marines_value\s*"
                                 r"max = sr_site_marines_value_\$KEY\$\s*max = sr_fl_\$N\$_ld_amount\s*min = 0")
        # The AI's Land still lands every marine aboard.
        self.assertIn("sr_fl_land_marines", _block(self.generated, "sr_fl_land_at"))
        self.assertNotRegex(self.generated, r"(?m)^sr_fl_embark_at = \{")

    def test_mercury_and_venus_can_each_be_picked_at_its_own_location(self):
        """Until 2026-12-05 the two shared a location; each is now its own (the owner: "can we also
        split Mercury and Venus into two locations?"), and a pick at one is never the other's."""
        sites = {w.key: w for w in gss.SITES}
        for effect in ("sr_fl_land_pick_at", "sr_fl_embark_pick_at"):
            body = _block(self.generated, effect)
            for key, other in (("mercury", "venus"), ("venus", "mercury")):
                w = sites[key]
                with self.subTest(effect=effect, world=key):
                    self.assertEqual((w.location, gss.fleet_location(w)), ("inner", key))
                    self.assertIn(f"scope:pick = {w.index} var:sr_fl_$N$_loc = {gsf.CODE[key]} ", body)
                    self.assertNotIn(f"scope:pick = {w.index} var:sr_fl_$N$_loc = {gsf.CODE[other]} ", body)


class TargetPopupTest(unittest.TestCase):
    """UI pass design § 7: the target button opens a list of the worlds at
    the fleet's location; Target sets the world and charges its price."""

    @classmethod
    def setUpClass(cls):
        rows = _raw(gsf.ROOT / gsf.GUI_OUT)
        cls.fleet_rows = _gui_blocks(rows[rows.index("type te_sr_fleet_rows"):rows.index("type te_sr_location_cells")],
                                     "te_sr_fleet_row")
        cls.slots = _gui_blocks(rows[rows.index("type te_sr_ftarget_popup_body"):], "te_sr_ftarget_slot")
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))
        cls.gen_triggers = _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))
        cls.sgui = _block(_strip(_raw(SGUIS)), "sr_fleet_set_target_sgui")

    def test_the_target_button_opens_the_world_list(self):
        for n, row in enumerate(self.fleet_rows, 1):
            button = _override_body(row, "fl_target_button")
            with self.subTest(slot=n):
                self.assertEqual(re.findall(r'onclick = "(.*)"', button), [f"[GetVariableSystem.Set('te_popup', 'sr_ftarget_{n}')]"])
                self.assertIn("GetScriptedGui('sr_fleet_target_sgui').IsValid(", button)
                self.assertIn(f'tooltip = "je_space_race_widget_fl_{n}_target_tt"', button)
        self.assertEqual(len(self.slots), gsf.SLOTS)
        for n, slot in enumerate(self.slots, 1):
            with self.subTest(slot=n):
                self.assertEqual(_override_body(slot, "ft_visible").strip(),
                                 f"visible = \"[GetVariableSystem.HasValue('te_popup', 'sr_ftarget_{n}')]\"")
                rows = _gui_blocks(slot, "te_sr_ftarget_row")
                self.assertEqual([re.search(r'text = "sr_site_name_(\w+)"', r).group(1) for r in rows],
                                 [w.key for w in gss.panel_order()])
                for w, r in zip(gss.panel_order(), rows):
                    self.assertEqual(_override_body(r, "fr_visible").strip(),
                                     f"visible = \"[EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue("
                                     f"'sr_fl_{n}_loc_value'), '(CFixedPoint){gsf.CODE[gss.fleet_location(w)]}' )]\"")

    def test_each_row_passes_its_slot_and_world_and_closes(self):
        for n, slot in enumerate(self.slots, 1):
            for w, r in zip(gss.panel_order(), _gui_blocks(slot, "te_sr_ftarget_row")):
                button = _override_body(r, "fr_button")
                onclicks = re.findall(r'(?m)^\s*onclick = "(.*)"$', button)
                with self.subTest(slot=n, world=w.key):
                    self.assertEqual(set(re.findall(r"AddScope\( 'op', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)", button)), {str(n)})
                    self.assertEqual(set(re.findall(r"AddScope\( 'pick', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)", button)),
                                     {str(w.index)})
                    self.assertEqual(len(onclicks), 2)
                    self.assertTrue(onclicks[0].startswith("[GetScriptedGui('sr_fleet_set_target_sgui').Execute("))
                    self.assertEqual(onclicks[1], "[GetVariableSystem.Clear('te_popup')]")
                    targeted = (f"EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_fl_{n}_target'), "
                                f"'(CFixedPoint){w.index}' )")
                    self.assertEqual(_override_body(r, "fr_targeted_visible").strip(), f'visible = "[{targeted}]"')
                    self.assertEqual(_override_body(r, "fr_target_visible").strip(), f'visible = "[Not( {targeted} )]"')

    def test_a_body_for_a_fleet_away_shows_only_its_note(self):
        for n, (slot, row) in enumerate(zip(self.slots, self.fleet_rows), 1):
            with self.subTest(slot=n):
                here = re.search(r'visible = "\[(.*)\]"', _override_body(row, "fl_orders_visible")).group(1)
                self.assertEqual(_override_body(slot, "ft_here_visible").strip(), f'visible = "[{here}]"')
                self.assertEqual(_override_body(slot, "ft_gone_visible").strip(), f'visible = "[Not( {here} )]"')

    def test_the_pick_s_rule(self):
        valid = _block("x = {" + self.sgui.split("\n\tis_valid = {", 1)[1], "x")
        # true wherever the popup shows the button: checked without a line
        hidden = _block("x = {" + valid.split("hidden_trigger = {", 1)[1], "x")
        self.assertRegex(hidden, r"^\s*sr_fl_op_check = \{ TEST = at_location \}\s*"
                                 r"sr_fl_op_check = \{ TEST = pick_world_here \}\s*$")
        self.assertRegex(valid, r"trigger_if = \{\s*limit = \{ sr_fl_op_check = \{ TEST = interdicting \} \}\s*"
                                r"custom_tooltip = \{\s*text = sr_fl_req_pick_interdictable_tt\s*sr_fl_pick_interdictable = yes\s*\}\s*\}\s*"
                                r"trigger_else = \{\s*custom_tooltip = \{\s*text = sr_fl_req_pick_hostile_tt\s*sr_fl_pick_hostile = yes")
        hostile = _block(self.gen_triggers, "sr_fl_pick_hostile")
        self.assertEqual(re.findall(r"scope:pick = (\d+) sr_site_hostile_target = \{ KEY = (\w+) \}", hostile),
                         [(str(w.index), w.key) for w in gss.SITES])
        icpt = _block(self.gen_triggers, "sr_fl_pick_interdictable")
        # never at Earth (lunar colonization § 8.3)
        self.assertEqual(re.findall(r"scope:pick = (\d+) sr_site_interdict_target = \{ KEY = (\w+) \}", icpt),
                         [(str(w.index), w.key) for w in gss.SITES if w.location != "earth"])
        for n in range(1, gsf.SLOTS + 1):
            here = _block(self.gen_triggers, f"sr_fl_{n}_pick_world_here")
            with self.subTest(slot=n):
                self.assertEqual(re.findall(rf"scope:pick = (\d+) var:sr_fl_{n}_loc = (\d+)", here),
                                 [(str(w.index), str(gsf.CODE[gss.fleet_location(w)])) for w in gss.SITES])

    def test_set_target_charges_its_price(self):
        body = _block(self.generated, "sr_fl_set_target_at")
        self.assertEqual(re.findall(r"scope:pick = (\d+) \}\s*set_variable = \{ name = sr_fl_\$N\$_target value = (\d+) \}", body),
                         [(str(w.index), str(w.index)) for w in gss.SITES])
        self.assertRegex(body, r"limit = \{ sr_fl_\$N\$_posture_value = 4 \}\s*sr_fl_charge_icpt_at = \{ N = \$N\$ \}\s*"
                               r"sr_icpt_rebuild = yes\s*\}\s*else_if = \{\s*limit = \{ sr_fl_\$N\$_posture_value = 3 \}\s*"
                               r"sr_fl_charge_free_at = \{ N = \$N\$ \}")
        # the price on the hover, where it is charged
        effect = _block("x = {" + self.sgui.split("\n\teffect = {", 1)[1], "x")
        self.assertRegex(effect, r"TEST = interdicting \} \}\s*custom_tooltip = sr_fl_set_icpt_target_tt\s*"
                                 r"custom_tooltip = sr_fl_interdict_price_tt")
        self.assertRegex(effect, r"sr_fl_op_check = \{ TEST = closing_in \}\s*sr_fl_pick_free = yes\s*\}\s*"
                                 r"custom_tooltip = sr_fl_free_price_tt")


class ButtonGateTest(unittest.TestCase):
    """#1298: the destination and target buttons open their popups and read
    only a gate's is_valid, for the greyed state and the reason on hover. The
    gates have no effect, and the old steps they ran, the posture step and
    its scripted GUI went with them."""

    GATES = {
        "sr_fleet_pick_sgui": ("fl_pick_button", "leg_tt",
                               [("sr_fl_not_at_location_tt", "sr_fl_op_check = { TEST = at_location }")]),
        "sr_fleet_target_sgui": ("fl_target_button", "target_tt",
                                 [("sr_fl_no_target_tt", "sr_fl_op_check = { TEST = can_target }"),
                                  ("sr_fl_req_space_command_tt", "sr_sc_operational = yes")]),
    }

    @classmethod
    def setUpClass(cls):
        cls.sguis = _strip(_raw(SGUIS))
        rows = _raw(gsf.ROOT / gsf.GUI_OUT)
        cls.fleet_rows = _gui_blocks(rows[rows.index("type te_sr_fleet_rows"):rows.index("type te_sr_location_cells")],
                                     "te_sr_fleet_row")
        cls.loc = _raw(ROOT / "localization/english/te_journal_entries_l_english.yml")

    def test_each_gate_keeps_its_reasons_and_has_no_effect(self):
        for name, (_, _, reasons) in self.GATES.items():
            body = _block(self.sguis, name)
            # The destination gate's click keeps the battle forecast for its popup
            # (2026-11-25 design § 5.4), and does nothing else.
            forecast = name == "sr_fleet_pick_sgui"
            with self.subTest(sgui=name):
                self.assertEqual(re.findall(r"(?m)^\t(\w+) = ", body),
                                 ["scope", "saved_scopes", "is_shown", "ai_is_valid", "is_valid"] + ["effect"] * forecast)
                if forecast:
                    self.assertEqual(" ".join(_block(body.replace("\n\t", "\n"), "effect").split()),
                                     "hidden_effect = { sr_fl_by_op = { DO = fc_slot } }")
                self.assertIn("saved_scopes = { op }", body)
                self.assertIn("sr_colonies_full_enabled = yes", _block(body.replace("\n\t", "\n"), "is_shown"))
                valid = _block(body.replace("\n\t", "\n"), "is_valid")
                self.assertEqual(re.findall(r"custom_tooltip = \{\s*text = (\w+)\n\s*([^\n]*)\n\s*\}", valid), reasons)
                self.assertEqual(valid.count("custom_tooltip"), len(reasons))

    def test_every_row_greys_and_explains_on_its_gate(self):
        self.assertEqual(len(self.fleet_rows), gsf.SLOTS)
        for name, (override, hover, _) in self.GATES.items():
            for n, row in enumerate(self.fleet_rows, 1):
                button = _override_body(row, override)
                scope = (f"GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).AddScope( 'op', "
                         f"MakeScopeValue( '(CFixedPoint){n}' ) ).End")
                with self.subTest(sgui=name, slot=n):
                    self.assertEqual(re.findall(r'(?m)^\s*enabled = "(.*)"$', button),
                                     [f"[GetScriptedGui('{name}').IsValid( {scope} )]"])
                    if name == "sr_fleet_pick_sgui":
                        self.assertLess(button.index(f"GetScriptedGui('{name}').Execute( {scope} )"),
                                        button.index("GetVariableSystem.Set('te_popup'"))
                    else:
                        self.assertNotIn("Execute", button)
                    self.assertIn(f'tooltip = "je_space_race_widget_fl_{n}_{hover}"', button)
                    text = re.search(rf"(?m)^ je_space_race_widget_fl_{n}_{hover}:0 \"(.*)\"$", self.loc).group(1)
                    self.assertTrue(text.startswith(f"[GetScriptedGui('{name}').IsValidTooltip( {scope} )]$te_tt_break$"))

    def test_the_old_steps_are_gone(self):
        texts = {"sguis": self.sguis, "combat": _strip(_raw(COMBAT_EFFECTS)),
                 "effects": _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT)), "triggers": _strip(_raw(gsf.ROOT / gsf.TRIGGERS_OUT))}
        for label, text in texts.items():
            for name in ("sr_fleet_posture_sgui", "sr_fl_step_pick_at", "sr_fl_step_pick_once", "sr_fl_step_posture_at",
                         "sr_fl_step_target_at", "next_interdict", "DO = step_"):
                with self.subTest(file=label, name=name):
                    self.assertNotIn(name, text)
        self.assertFalse({"step_pick", "step_posture", "step_target"} & set(gsf.SLOT_ACTIONS))
        loc = _loc_english()
        for key in ("sr_fl_pick_step_tt", "sr_fl_posture_tt", "sr_fl_posture_earth_tt", "sr_fl_icpt_target_tt",
                    "sr_fl_target_tt"):
            with self.subTest(key=key):
                self.assertNotIn(key, loc)
        # the target steps that Close in, Interdict and the console still take
        for name in ("sr_fl_step_hostile_target_at", "sr_fl_step_icpt_target_at"):
            with self.subTest(kept=name):
                self.assertIn(f"{name} = {{ N = $N$ }}", _block(texts["combat"], "sr_fl_set_posture_at"))


class TrainingGroundMarinesTest(unittest.TestCase):
    """The owner, 2026-11-24: a Training Ground makes marines slightly more
    effective. Each side's battalions are weighed at its own
    sr_marine_training_mult (+5% a staffed level, at most +25%) wherever a
    seizure weighs them, and what the seizer pays goes back into its
    battalions."""

    @classmethod
    def setUpClass(cls):
        cls.values = _strip(_raw(gss.ROOT / gss.VALUES_OUT))
        cls.hand = _strip(_raw(ROOT / "common/script_values/sr_colony_module_values.txt"))
        cls.combat = _strip(_raw(COMBAT_EFFECTS))
        cls.generated = _strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT))

    def test_the_weight(self):
        mult = _block(self.hand, "sr_marine_training_mult")
        self.assertRegex(mult, r"value = sr_mod_units_train\s*max = sr_mod_train_marines_max\s*"
                               r"multiply = sr_mod_train_marines_per_level\s*add = 1")
        per, top = _number(self.hand, "sr_mod_train_marines_per_level"), _number(self.hand, "sr_mod_train_marines_max")
        self.assertEqual((per, top), (0.05, 5))
        # The hovers state the same figures.
        for path, key in (("localization/english/te_journal_entries_l_english.yml", "je_space_race_widget_mod_train_tt"),
                          ("localization/english/te_concepts_l_english.yml", "concept_sr_marines_desc")):
            text = re.search(rf'^ {key}:0 "(.*)"$', _raw(ROOT / path), re.M).group(1)
            with self.subTest(key=key):
                self.assertIn(f"#v {per:.0%}#! more", text)
                self.assertIn(f"at most #v +{per * top:.0%}#!", text)

    def test_the_garrison_at_its_owners_weight(self):
        for site in gss.SITES:
            k = site.key
            with self.subTest(site=k):
                mult = _block(self.values, f"sr_site_marines_mult_{k}")
                self.assertLess(mult.index(f"global_var:sr_site_occupier_{k} = {{ add = sr_marine_training_mult }}"),
                                mult.index(f"global_var:sr_site_holder_{k} = {{ add = sr_marine_training_mult }}"))
                self.assertIn("else = { add = 1 }", mult)
                need = _block(self.values, f"sr_site_garrison_need_{k}")
                # The marines at their owner's crewed share (space forces personnel
                # design § 4, #2020) and at its Training Grounds' weight, as the
                # seizer's are (sr_fl_<n>_marines_eff): both before the militia.
                self.assertRegex(need, rf"value = sr_site_shared_marines_{k}\s*multiply = sr_site_marines_share_{k}\s*"
                                       rf"multiply = sr_site_marines_mult_{k}\s*if")
                # The militia is the colony's people, not marines: unweighed.
                self.assertIn(f"add = sr_site_militia_value_{k}", need)

    def test_the_seizers_marines_at_ours_and_paid_in_battalions(self):
        # A fleet's marines at the crewed share and our weight: what the seizure's
        # tally and the AI's comparisons read.
        fleet_values = _strip(_raw(gsf.ROOT / gsf.VALUES_OUT))
        for n in range(1, gsf.SLOTS + 1):
            self.assertIn(f"sr_fl_{n}_marines_eff = {{ value = sr_fl_{n}_marines_value multiply = sr_pers_share_value "
                          "multiply = sr_marine_training_mult }", fleet_values)
        self.assertIn("name = sr_cb_marines value = sr_fl_$N$_marines_eff }", _block(self.combat, "sr_fl_gather_at"))
        target = _block(self.combat, "sr_cb_add_target")
        self.assertIn("sr_cb_add = { VAR = sr_cb_mar_$KEY$ AMOUNT = local_var:sr_cb_marines }", target)
        weight = _block(_strip(_raw(ROOT / "common/script_values/sr_fleet_values.txt")), "sr_marine_weight_value")
        self.assertRegex(weight, r"value = sr_pers_share_value\s*multiply = sr_marine_training_mult")
        # Pay and landing back to battalions at the share and the weight, after the
        # toll is split off; the toll's dead over the weight alone (they were
        # counted at the share already).
        seize = _block(self.combat, "sr_site_seize")
        back = seize.index("divide = sr_marine_weight_value")
        self.assertLess(seize.index("subtract = local_var:sr_cb_toll"), back)
        self.assertIn("set_local_variable = { name = sr_cb_landed value = { value = local_var:sr_cb_landed "
                      "divide = sr_marine_weight_value } }", seize)
        self.assertLess(back, seize.index("sr_fl_spend_marines = { INDEX = $INDEX$ }"))
        lost = seize[seize.index("name = sr_pers_lost"):]
        self.assertRegex(lost, r"value = local_var:sr_cb_toll\s*multiply = sr_pers_per_battalion\s*"
                               r"divide = sr_marine_training_mult")
        self.assertNotIn("divide = sr_pers_share_value", seize)



class WholeHullsTest(unittest.TestCase):
    """The owner, 2026-12-05, on a fleet of 0.675 assault carriers the panel read as
    "0 / 0": "insufficient supply should damage ships, not destroy them (so they can
    be repaired) and we should not allow fractions of a ship". Each role's full
    strength is a count of whole hulls: a launch, a battle's destroyed share and
    Transfer move whole hulls, the fleets' month rounds a save's fractions up, and
    running out of supply is damage a dock repairs. Run from the files as they are."""

    class _Fx(SupplyInTransitTest._MonthFx):
        """sr_pers_note_lost recorded with the dead it was handed; no attrition stub."""
        STUBS = ("sr_loc_rebuild", "sr_pers_note_lost", "sr_fl_fill_at", "sr_fl_marines_refill_at")
        room = None

        def stub(self, key):
            if key == "sr_pers_note_lost":
                self.logs.append(("lost", self.locals.get("sr_pers_lost", 0)))

        def num(self, v):
            if v == "sr_pers_room_points" and self.room is not None:
                return _fxn(self.room)
            return super().num(v)

    def full(self, fx, n=1):
        return {r.key: fx.vars[f"sr_fl_{n}_{r.key}_full"] for r in gsf.ROLES if f"sr_fl_{n}_{r.key}_full" in fx.vars}

    def assert_whole(self, fx, n=1):
        for k, full in self.full(fx, n).items():
            self.assertEqual(full % _FX_SCALE, 0, f"slot {n} {k} full {full / _FX_SCALE}")
            self.assertLessEqual(fx.vars.get(f"sr_fl_{n}_{k}", 0), full, f"slot {n} {k} now past full")

    def test_out_of_supply_is_damage_a_dock_repairs(self):
        fx = self._Fx(op=1)
        fx.fleet(1, loc=1, war=(10, 10), carrier=(4, 4), supply=0)
        del fx.vars["sr_fl_1_loc"]
        fx.vars["sr_fl_1_dest"] = _fxn(5)
        for _ in range(3):
            fx.effect("sr_fl_month_at", N=1)
        self.assertEqual(fx.vars["sr_fl_1_war"], _fxn("8.57375"))   # 10 x 0.95^3
        self.assertEqual(self.full(fx), {"war": _fxn(10), "carrier": _fxn(4)})
        self.assertEqual([x for x in fx.logs if x[0] == "lost"], [], "damage killed crews")
        # Docked, the repair arrives at full exactly, however small the gap gets.
        fx.locals["sr_fl_share"] = _fxn(0.2)
        for month in range(60):
            fx.effect("sr_fl_repair_roles_at", N=1)
            if fx.vars["sr_fl_1_war"] == _fxn(10) and fx.vars["sr_fl_1_carrier"] == _fxn(4):
                break
        else:
            self.fail(f"repair stalled at {fx.vars['sr_fl_1_war'] / _FX_SCALE}")
        self.assertLess(month, 30)
        fx.effect("sr_fl_repair_roles_at", N=1)
        self.assertEqual((fx.vars["sr_fl_1_war"], fx.vars["sr_fl_1_carrier"]), (_fxn(10), _fxn(4)))

    def test_the_month_rounds_a_save_s_fractions_up(self):
        """The owner's save of 2031-11-13: 86.755 rapid response in fleet I, 0.675
        assault carriers in fleet II. The part a fraction lacked is damage."""
        fx = self._Fx(op=1)
        fx.fleet(1, loc=1, rapid=("86.755", "86.755"))
        fx.fleet(2, loc=1, carrier=("0.675", "0.675"), marines="1.351")
        fx.fleet(3, loc=1, war=("3.00001", "3.00001"), tender=("2.4", "2.99999"))
        for n in (1, 2, 3):
            fx.effect("sr_fl_whole_hulls_at", N=n)
            self.assert_whole(fx, n)
        self.assertEqual((fx.vars["sr_fl_1_rapid"], fx.vars["sr_fl_1_rapid_full"]), (_fxn("86.755"), _fxn(87)))
        self.assertEqual((fx.vars["sr_fl_2_carrier"], fx.vars["sr_fl_2_carrier_full"]), (_fxn("0.675"), _fxn(1)))
        self.assertEqual((fx.vars["sr_fl_3_war"], fx.vars["sr_fl_3_war_full"]), (_fxn(3), _fxn(3)))
        self.assertEqual((fx.vars["sr_fl_3_tender"], fx.vars["sr_fl_3_tender_full"]), (_fxn("2.4"), _fxn(3)))
        # The month runs it first, for every fleet but one of colony ships alone.
        month = " ".join(_block(_strip(_raw(FLEET_EFFECTS)), "sr_fl_month_at").split())
        self.assertTrue(month.startswith("if = { limit = { sr_fl_$N$_exists = yes NOT = { "
                                                  "sr_fl_$N$_colony_alone = yes } } sr_fl_whole_hulls_at = { N = $N$ } }"))

    def test_a_launch_puts_up_whole_hulls(self):
        for reserve, room, sent, left in (
                ({"war": "3.7", "tender": "1.2"}, 10, {"war": 3, "tender": 1}, {"war": "0.7", "tender": "0.2"}),
                # two hulls of room for four: half each, rounded down, then the room left to the roles in turn
                ({"war": 3, "tender": 1}, "2.5", {"war": 2}, {"war": 1, "tender": 1}),
                # a hull of room for six spread over two roles: shares under a hull each still send one
                ({"war": 4, "tender": 2}, 1, {"war": 1}, {"war": 3, "tender": 2}),
                # shares summed 1e-5 short of a hull still make it
                ({"carrier": "2.99999"}, 5, {"carrier": 3}, {})):
            with self.subTest(reserve=reserve, room=room):
                fx = self._Fx(op=1)
                fx.room = room
                fx.fleet(1, loc=1)
                for k, x in reserve.items():
                    fx.vars[f"sr_reserve_{k}"] = _fxn(x)
                self.assertTrue(fx.cond("sr_pers_can_crew_launch", "=", "yes"))
                fx.effect("sr_fl_reserve_in_at", N=1)
                self.assertEqual({k: v for k, v in self.full(fx).items() if v}, {k: _fxn(x) for k, x in sent.items()})
                self.assert_whole(fx)
                self.assertEqual({k[len("sr_reserve_"):]: v for k, v in fx.vars.items() if k.startswith("sr_reserve_")},
                                 {k: _fxn(x) for k, x in left.items()})
        # A hull still being built, or crews short of a whole one (by a thousandth
        # too: crews are a hard limit), launch nothing.
        for reserve, room in (({"war": "0.6", "tender": "0.9"}, 10), ({"war": 3}, "0.9"), ({"war": 3}, "0.999")):
            with self.subTest(reserve=reserve, room=room):
                fx = self._Fx(op=1)
                fx.room = room
                for k, x in reserve.items():
                    fx.vars[f"sr_reserve_{k}"] = _fxn(x)
                self.assertFalse(fx.cond("sr_pers_can_crew_launch", "=", "yes"))
        fx = self._Fx(op=1)
        fx.vars["sr_reserve_war"] = _fxn("0.6")
        self.assertFalse(fx.cond("sr_reserve_hulls", ">=", "1"))

    def cut(self, fx, cut, *rolls):
        """One cut of the war role of slot 1, the rolls coming out as given."""
        outcomes = iter(rolls)
        fx.roll = lambda chance: next(outcomes)
        fx.rolls = []
        fx.locals["sr_fl_cut"] = _fxn(cut)
        fx.effect("sr_fl_cut_role", N=1, ROLE="war")
        self.assertIsNone(next(outcomes, None), "a roll given was not made")
        self.assertNotIn("sr_fl_wreck_pct", fx.vars, "the roll's chance was left set")
        return [str(c) for c in fx.rolls]

    def state(self, fx):
        return fx.vars["sr_fl_1_war"], fx.vars["sr_fl_1_war_full"], fx.vars.get("sr_fl_1_war_wreck", 0)

    def test_a_battle_destroys_whole_hulls(self):
        """Each cut rolls for its destroyed share (the owner, 2026-12-05: "a random
        roll for each cut"): its whole hulls go, and one more on a roll of the
        fraction. Rounding each cut alone made every cut under a hull damage, so a
        battle of small fleets destroyed nothing (review, 2026-12-05)."""
        fx = self._Fx(op=1)
        fx.fleet(1, loc=4, war=(10, 10))
        for cut, roll, chance, now, full in ((3, False, "50", 7, 9),        # 1.5: a hull, and a half that misses
                                             ("0.8", True, "40", "6.2", 8),  # 0.4 that hits
                                             ("2.2", False, "10", 4, 7)):    # 1.1: a hull, a tenth that misses
            self.assertEqual(self.cut(fx, cut, roll), [chance])
            self.assertEqual(self.state(fx), (_fxn(now), _fxn(full), 0))
        # A whole share is rolled at 0%, which never hits.
        self.assertEqual(self.cut(fx, 2, False), ["0"])
        self.assertEqual(self.state(fx), (_fxn(2), _fxn(6), 0))

    def test_a_hull_rolled_before_a_hull_of_damage_waits_for_it(self):
        """Full never falls below the strength left, so a fresh role's first small
        cut can't lose a hull: one it rolls waits for the next cut that brings a
        hull's worth of damage. Without the wait, ten cuts of 0.4 to 10 hulls
        destroyed 1.5 on average, not 2."""
        fx = self._Fx(op=1)
        fx.fleet(1, loc=4, war=(10, 10))
        self.cut(fx, "0.4", True)
        self.assertEqual(self.state(fx), (_fxn("9.6"), _fxn(10), _fxn(1)))
        self.cut(fx, "0.4", False)
        self.assertEqual(self.state(fx), (_fxn("9.2"), _fxn(10), _fxn(1)))
        self.cut(fx, "0.4", False)   # 1.2 of damage: it goes
        self.assertEqual(self.state(fx), (_fxn("8.8"), _fxn(9), 0))
        self.assertEqual(sum(x[1] for x in fx.logs if x[0] == "lost"), _fxn(1))   # a crew a point here
        # A repair to full clears what waits: it never exceeds the damage before a cut, rounded up.
        fx = self._Fx(op=1)
        fx.fleet(1, loc=4, war=(10, 10))
        self.cut(fx, "0.4", True)
        fx.vars["sr_fl_1_war"] = _fxn("9.7")   # partly repaired: it still waits
        self.cut(fx, "0.4", False)
        self.assertEqual(self.state(fx), (_fxn("9.3"), _fxn(10), _fxn(1)))
        fx.vars["sr_fl_1_war"] = _fxn(10)   # repaired
        self.cut(fx, "0.4", False)
        self.assertEqual(self.state(fx), (_fxn("9.6"), _fxn(10), 0))
        # A cleared slot leaves nothing waiting.
        self.assertIn("if = { limit = { has_variable = sr_fl_$N$_war_wreck } remove_variable = sr_fl_$N$_war_wreck }",
                      _block(_strip(_raw(gsf.ROOT / gsf.EFFECTS_OUT)), "sr_fl_clear_at"))

    def test_a_battle_destroys_half_its_losses_on_average(self):
        """Over many battles the destroyed hulls average the share of the losses,
        with spread: ten cuts of 0.4 to 10 hulls (2 on average; the wait leaves a
        little for the next battle), fifteen of 1.5 to 30 (7.5). Every roll is
        in whole percent."""
        rng = random.Random(20261205)
        for hulls, cut, cuts, low, high in ((10, "0.4", 10, "1.75", "2.05"), (30, "1.5", 10, "7.3", "7.7")):
            lost = []
            for _ in range(300):
                fx = self._Fx(op=1)
                fx.roll = lambda chance: Decimal(rng.random()) * 100 < chance
                fx.fleet(1, loc=4, war=(hulls, hulls))
                for _ in range(cuts):
                    fx.locals["sr_fl_cut"] = _fxn(cut)
                    fx.effect("sr_fl_cut_role", N=1, ROLE="war")
                    self.assertTrue(all(c == int(c) for c in fx.rolls), fx.rolls)
                    self.assert_whole(fx)
                lost.append(hulls - fx.vars["sr_fl_1_war_full"] / _FX_SCALE)
                self.assertEqual(sum(x[1] for x in fx.logs if x[0] == "lost"), _fxn(lost[-1]))
            with self.subTest(hulls=hulls, cut=cut):
                mean = sum(lost) / len(lost)
                self.assertTrue(Decimal(low) <= mean <= Decimal(high), mean)
                self.assertGreater(len(set(lost)), 2, "no spread")

    def test_any_fleet_any_loss_keeps_whole_hulls(self):
        """Any fleet, any loss, any rolls: whole hulls, never under the strength
        left, and a whole number of hulls waiting."""
        rng = random.Random(20261205)
        for _ in range(200):
            fx = self._Fx(op=1)
            fx.roll = lambda chance: Decimal(rng.random()) * 100 < chance
            roles = {}
            for r in gsf.ROLES:
                if rng.random() < 0.6:
                    full = rng.randint(1, 40)
                    roles[r.key] = (Decimal(rng.randint(0, full * 1000)) / 1000, full)
            if not roles:
                continue
            fx.fleet(1, loc=4, **roles)
            for _ in range(rng.randint(1, 8)):
                fx.locals["sr_fl_loss"] = _fxn(Decimal(rng.randint(0, 20_000)) / 1000)
                fx.effect("sr_fl_take_losses_at", N=1)
                self.assert_whole(fx)
                for r in gsf.ROLES:
                    wait = fx.vars.get(f"sr_fl_1_{r.key}_wreck", 0)
                    self.assertTrue(wait > 0 and wait % _FX_SCALE == 0 or f"sr_fl_1_{r.key}_wreck" not in fx.vars, wait)

    def test_the_panel_shows_strength_now_to_a_tenth(self):
        """|0 truncates, so a lone damaged hull at 0.675 read "0 / 1" (the owner,
        2026-12-05: "or should show decimals"). Strength now reads to a tenth
        wherever the panel shows it; full, a count of hulls, stays whole."""
        gui, loc = _raw(gsf.ROOT / gsf.GUI_OUT), _raw(ROOT / "localization/english/te_journal_entries_l_english.yml")
        sv = "JournalEntry.GetCountry.MakeScope.ScriptValue('{}')".format
        for n in range(1, gsf.SLOTS + 1):
            with self.subTest(slot=n):
                pair = f'raw_text = "#v [{sv(f"sr_fl_{n}_strength")}|1]/[{sv(f"sr_fl_{n}_strength_full")}|0]#!"'
                self.assertEqual(gui.count(pair), 4)   # the card's gauge and brief, the page's gauge, Destination
                self.assertIn(f'raw_text = "[{sv(f"sr_fl_{n}_strength")}|1]"', gui)   # the Fleets window's list
                for r in gsf.ROLES:
                    now, full = sv(f"sr_fl_{n}_{r.key}_value"), sv(f"sr_fl_{n}_{r.key}_full_value")
                    shown = [f'raw_text = "#v [{now}|1]#! / [{full}|0]"',   # the Fleets window's tile
                             f'raw_text = "[{now}|1]"',   # the card's cell, and Transfer's row
                             *[f'[{sv(f"sr_disp_fl_{n}_{col}{r.key}")}|1]' for col in ("xf_stay_", "xf_there_", "xf_")]]
                    for x in shown:
                        self.assertTrue(x in gui, x)
                    self.assertTrue(f"#v [{now}|1]#! of [{full}|0]" in loc, now)   # the Ships hover
                self.assertFalse(f"{sv(f'sr_fl_{n}_strength')}|0]" in gui)

    def test_transfer_moves_whole_hulls(self):
        rng = random.Random(1205)
        for _ in range(150):
            fx = _Fx()
            full = rng.randint(1, 30)
            now = Decimal(rng.randint(1, full * 1000)) / 1000
            fx.fleet(1, loc=2, war=(now, full), rapid=(1, 1))
            amount = rng.randint(1, int(now) + 1)
            fx.choose(0, war=amount, rapid=0)
            fx.scopes["op"] = _fxn(1)
            fx.effect("sr_fl_by_op", DO="transfer")
            with self.subTest(now=now, full=full, amount=amount):
                for n in (1, 2):
                    self.assert_whole(fx, n)
                self.assertEqual(fx.vars.get("sr_fl_1_war_full", 0) + fx.vars.get("sr_fl_2_war_full", 0), _fxn(full))
        # An amount set when the role was weaker (All at 2.6, then a repair under the
        # open popup): whole hulls' worth moves, never more strength than hulls
        # (review, 2026-12-05).
        fx = _Fx()
        fx.fleet(1, loc=2, war=("2.68", 3), rapid=(1, 1))
        fx.choose(0, war="2.6", rapid=0)
        self.assertEqual(fx.num("sr_fl_1_xf_war"), _fxn(2))
        fx.scopes["op"] = _fxn(1)
        fx.effect("sr_fl_by_op", DO="transfer")
        for n in (1, 2):
            self.assert_whole(fx, n)
        self.assertEqual((fx.vars["sr_fl_2_war"], fx.vars["sr_fl_2_war_full"]), (_fxn(2), _fxn(2)))
        # All of it, set this tick, is all of it, fraction and all.
        fx = _Fx()
        fx.fleet(1, loc=2, war=("2.68", 3), rapid=(1, 1))
        fx.choose(0, war="2.68", rapid=0)
        self.assertEqual(fx.num("sr_fl_1_xf_war"), _fxn("2.68"))

if __name__ == "__main__":
    unittest.main()
