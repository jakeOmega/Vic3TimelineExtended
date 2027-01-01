"""Power grids: the Grid Transfer Station, Grid Power and the balancing.

Static checks on the pieces the engine gives no warning for when they are
wrong: the station's method keeps its 1-unit lines of both goods (the flow
modifiers are _mult modifiers that scale them), each flow modifier scales the
right pair of lines, every Grid Power goods modifier is registered (a mod good
gets none from vanilla), base_values carries the one-per-state cap and the
mandatory subsidy, the modifiers are applied with local-variable multipliers
(a var: or script value there would resolve against the country), and the
monthly pulse is wired. Since cross-market interconnection: Grid Power has a
fixed price, a link between two countries needs no shared market, and a
receiving market's pass-through rides the Grid Power lines only and cancels out
of every readback the balancing takes. Since undersea cable ranges: a cable is
a built HVDC Undersea Interconnector with a range on a coast, technologies only
lengthen it, the build walks the sea far enough that either end's range joins
the two, and cables that reach each other let the agreement be signed. Since
the interconnector became a building of its own: it needs a station in its
state, is offered only on a coast, and the AI builds it rather than switching a
method. Since the Power Grid Connection: the station's method gives its state the
connection, and a station takes part only where its state is connected.

Run: python3 test_power_grid.py
"""
import os
import re
import subprocess
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
COMMON = os.path.join(REPO, "common")
GOODS = os.path.join(COMMON, "goods", "timeline_extended_extra_goods.txt")
BUILDING = os.path.join(COMMON, "buildings", "06_zz_te_power_grid.txt")
PMGS = os.path.join(COMMON, "production_method_groups", "power_grid_pmgs.txt")
PMS = os.path.join(COMMON, "production_methods", "power_grid_pms.txt")
MODIFIERS = os.path.join(COMMON, "static_modifiers", "power_grid_modifiers.txt")
EXTRA_MODIFIERS = os.path.join(COMMON, "static_modifiers", "extra_modifiers.txt")
TYPES = os.path.join(COMMON, "modifier_type_definitions", "mod_entity_modifier_types.txt")
EFFECTS = os.path.join(COMMON, "scripted_effects", "power_grid_effects.txt")
TRIGGERS = os.path.join(COMMON, "scripted_triggers", "power_grid_triggers.txt")
VALUES = os.path.join(COMMON, "script_values", "power_grid_values.txt")
ON_ACTIONS = os.path.join(COMMON, "on_actions", "power_grid_on_actions.txt")
EVENTS = os.path.join(REPO, "events", "te_grid_events.txt")
ARTICLE = os.path.join(COMMON, "treaty_articles", "123_grid_interconnection.txt")
TECH_DIR = os.path.join(COMMON, "technology", "technologies")
# The state view's Power Grid tile stands among the mod's tiles (te_state_tiles).
STATE_WIDGETS = os.path.join(REPO, "gui", "te_state_panel_widgets.gui")
TEXTICONS = os.path.join(REPO, "gui", "zzz_extra_goods_texticons.gui")
LOC_DIR = os.path.join(REPO, "localization", "english")


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def _block_from(text, start):
    depth = 1
    for j in range(start, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[start:j]
    raise AssertionError("unbalanced braces")


def _grid_tile():
    """The state view's Power Grid tile: the te_state_tile after its "### POWER GRID" note."""
    text = _read(STATE_WIDGETS)
    start = text.index("### POWER GRID")
    m = re.compile(r"te_state_tile = \{").search(text, start)
    return text[start:m.end()] + _block_from(text, m.end())


def _top_level(text, name):
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert m, f"no top-level {name}"
    return _block_from(text, m.end())


def _sub(block, key):
    m = re.search(rf"\b{re.escape(key)} = \{{", block)
    assert m, f"no {key} block"
    return _block_from(block, m.end())


def _code(text):
    """The text without comments."""
    return re.sub(r"#[^\n]*", "", text)


class GoodTest(unittest.TestCase):
    def test_grid_power_is_a_non_local_untradeable_good_at_electricitys_price(self):
        good = _code(_top_level(_read(GOODS), "grid_power"))
        self.assertRegex(good, r"\bcost = 30\b")
        self.assertRegex(good, r"\btradeable = no\b")
        self.assertNotRegex(good, r"\blocal = yes\b")

    def test_grid_power_has_a_fixed_price(self):
        # A grid that spans markets sells more than it buys in one market and the
        # reverse in the other; at a fixed price that is how the power is paid for.
        self.assertRegex(_code(_top_level(_read(GOODS), "grid_power")), r"\bfixed_price = yes\b")

    def test_grid_power_has_a_texticon(self):
        self.assertRegex(_read(TEXTICONS), r"icon = grid_power\b")


class BuildingTest(unittest.TestCase):
    def setUp(self):
        self.building = _code(_top_level(_read(BUILDING), "building_grid_transfer_station"))

    def test_private_infrastructure_one_per_state(self):
        self.assertRegex(self.building, r"building_group = bg_private_infrastructure\b")
        self.assertRegex(self.building, r"has_max_level = yes")
        self.assertRegex(self.building, r"ignore_stateregion_max_level = yes")

    def test_method_groups(self):
        groups = _sub(self.building, "production_method_groups").split()
        # The undersea cable is a building of its own (InterconnectorBuildingTest), not a method group here.
        self.assertEqual(groups, ["pmg_grid_transfer_station", "pmg_maintenance_heavy"])
        self.assertIn("pm_grid_transfer_base", _sub(_read(PMGS), "production_methods"))

    def test_possible_allows_the_own_state_a_neighbour_and_a_first_station(self):
        possible = _sub(self.building, "possible")
        self.assertIn("any_neighbouring_state", possible)
        self.assertIn("is_in_same_market_area = ROOT", possible)
        # Every branch counts a queued station, which has_building misses until it is built.
        self.assertNotIn("has_building", possible)
        self.assertEqual(possible.count("te_grid_state_has_station = yes"), 3)
        # The engine's b: lookup finds a queued station at level 0 too, without walking the state's buildings.
        trigger = _code(_top_level(_read(TRIGGERS), "te_grid_state_has_station"))
        self.assertEqual(trigger.split(), ["exists", "=", "b:building_grid_transfer_station"])

    def test_has_a_panel_background(self):
        self.assertRegex(self.building, r'background = "gfx/interface/icons/building_icons/backgrounds/\w+\.dds"')


class InterconnectorBuildingTest(unittest.TestCase):
    """The HVDC Undersea Interconnector: a building of its own beside a
    station, one per coastal state, government funded, unlocked by Clean
    Energy Technologies."""

    def setUp(self):
        self.building = _code(_top_level(_read(BUILDING), "building_grid_hvdc_interconnector"))

    def test_one_per_state_and_government_funded(self):
        self.assertRegex(self.building, r"building_group = bg_public_infrastructure\b")
        self.assertRegex(self.building, r"has_max_level = yes")
        self.assertRegex(self.building, r"ignore_stateregion_max_level = yes")
        base = _code(_top_level(_read(EXTRA_MODIFIERS), "INJECT:base_values"))
        self.assertRegex(base, r"\bstate_building_grid_hvdc_interconnector_max_level_add = 1\b")
        self.assertRegex(_read(TYPES), r"(?m)^state_building_grid_hvdc_interconnector_max_level_add = \{")

    def test_unlocked_by_transistors(self):
        # Era 7, with the Electronic Components its method uses: the first undersea HVDC
        # links are 1950s and 1960s (Gotland 1954, the Cross-Channel link 1961).
        self.assertEqual(_sub(self.building, "unlocking_technologies").split(), ["transistors"])

    def test_one_method_group_and_maintenance(self):
        groups = _sub(self.building, "production_method_groups").split()
        self.assertEqual(groups, ["pmg_grid_interconnector", "pmg_maintenance_heavy"])
        methods = _sub(_top_level(_read(PMGS), "pmg_grid_interconnector"), "production_methods").split()
        self.assertEqual(methods, ["pm_grid_hvdc_interconnector"])
        self.assertNotIn("pm_grid_no_interconnector", _code(_read(PMS)))

    def test_offered_on_a_coast_beside_a_station(self):
        self.assertIn("is_coastal = yes", _sub(self.building, "potential"))
        possible = _sub(self.building, "possible")
        self.assertIn("text = te_grid_hvdc_needs_station_tt", possible)
        # Built or queued, as the station's own neighbour rule counts one.
        self.assertIn("te_grid_state_has_station = yes", possible)
        self.assertNotIn("has_building", possible)

    def test_the_construction_ai_leaves_it_to_script(self):
        # Without it, a government building gets the engine's default of 1000.
        self.assertRegex(self.building, r"\bai_value = 0\b")
        ai = _code(_top_level(_read(EFFECTS), "te_grid_world_update_effect"))
        self.assertIn("start_building_construction = building_grid_hvdc_interconnector", ai)
        # The pass waits for the building's own technology, no later one.
        tech = _sub(self.building, "unlocking_technologies").split()[0]
        self.assertIn(f"has_technology_researched = {tech}", ai)

    def test_has_a_panel_background_and_an_icon(self):
        self.assertRegex(self.building, r'background = "gfx/interface/icons/building_icons/backgrounds/\w+\.dds"')
        icon = re.search(r'\bicon = "([^"]+)"', self.building).group(1)
        path = os.path.join(REPO, icon)
        if not os.path.exists(path):
            # CI checks out without gfx/; a texture git tracks is there.
            subprocess.run(["git", "ls-files", "--error-unmatch", icon], cwd=REPO, check=True,
                           capture_output=True)


class MethodTest(unittest.TestCase):
    LINES = ("goods_input_electricity_add", "goods_output_electricity_add",
             "goods_input_grid_power_add", "goods_output_grid_power_add")

    def test_base_method_carries_one_unit_of_each_line(self):
        # A station moves its staffing's share whatever the block (2026-10-25), so the
        # lines sit in unscaled and the job is made very attractive to keep it staffed.
        method = _code(_top_level(_read(PMS), "pm_grid_transfer_base"))
        self.assertNotIn("workforce_scaled", method)
        unscaled = _sub(method, "unscaled")
        for line in self.LINES:
            self.assertRegex(unscaled, rf"\b{line} = 1\b", line)
            self.assertNotRegex(_sub(method, "level_scaled"), rf"\b{line}\b", line)
        m = re.search(r"\bbuilding_job_attractiveness_mult = (\S+)", unscaled)
        self.assertIsNotNone(m)
        self.assertGreaterEqual(float(m.group(1)), 1)

    def test_a_built_station_is_online_whatever_its_staffing(self):
        # An empty station keeps its order and modifiers, so it runs from its first hire.
        online = _code(_top_level(_read(TRIGGERS), "te_grid_station_online"))
        self.assertIn("level >= 1", online)
        self.assertNotIn("occupancy", online)

    def test_a_station_that_moved_nothing_keeps_its_factor(self):
        # Measured, an empty week would clamp the factor to 0.2 and the first hire would move 5x.
        factor = _code(_top_level(_read(VALUES), "te_grid_station_factor_value"))
        self.assertIn("te_grid_own_uploaded > 0", factor)
        self.assertIn("te_grid_own_downloaded > 0", factor)
        # An empty station is on its grid but passes nothing through, so a staffed one hosts the import.
        settle = _code(_top_level(_read(EFFECTS), "te_grid_settle_market_effect"))
        self.assertGreaterEqual(settle.count("te_grid_station_staffed = yes"), 6)

    def test_staffing_tally_reads_before_the_order_is_overwritten(self):
        balance = _code(_top_level(_read(EFFECTS), "te_grid_balance_region_effect"))
        self.assertLess(balance.index("te_grid_staffing_selfcheck_effect = yes"),
                        balance.index("name = te_grid_factor "))
        # The experiment's one-off factor reset is gone: the factor is measured every run.
        self.assertNotIn("te_grid_unscaled_armed", balance)
        check = _code(_top_level(_read(EFFECTS), "te_grid_staffing_selfcheck_effect"))
        self.assertIn("has_global_variable = te_grid_staffing_collect", check)
        for band in ("occupancy < 0.25", "occupancy < 0.5", "occupancy < 0.9"):
            self.assertIn(band, check)
        self.assertIn("TE_GRID empty_station", check)
        world = _code(_top_level(_read(EFFECTS), "te_grid_world_update_effect"))
        self.assertLess(world.index("te_grid_staffing_info_start_effect = yes"),
                        world.index("te_grid_balance_region_effect = yes"))
        self.assertLess(world.index("te_grid_balance_region_effect = yes"),
                        world.index("te_grid_staffing_info_end_effect = yes"))
        start = _code(_top_level(_read(EFFECTS), "te_grid_staffing_info_start_effect"))
        self.assertIn("global_var:te_grid_staffing_runs >= 13", start)
        end = _code(_top_level(_read(EFFECTS), "te_grid_staffing_info_end_effect"))
        self.assertIn("TE_GRID staffing", end)
        self.assertIn("set_global_variable = te_grid_staffing_logged", end)
        values = _read(VALUES)
        for name in ("te_grid_st_quarter_g", "te_grid_st_half_g", "te_grid_st_most_g", "te_grid_st_full_g"):
            self.assertRegex(values, rf"(?m)^{name} = \{{", name)
        # Staffing is recorded after the checks read last month's record.
        flow = _code(_top_level(_read(EFFECTS), "te_grid_set_station_flow_effect"))
        self.assertIn("set_variable = te_grid_staffed", flow)
        conservation = _code(_top_level(_read(EFFECTS), "te_grid_conservation_selfcheck_effect"))
        self.assertIn("te_grid_station_staffed_throughout = no", conservation)
        # A station short of an input moves less than its order for a month by
        # design, so a grid with one isn't judged (180 against 238, 2026-12-30).
        self.assertIn("building_has_goods_shortage = yes", conservation)


class FlowModifierTest(unittest.TestCase):
    # One line each, so the Electricity lines can be netted of other bonuses.
    LINES = {
        "modifier_grid_station_upload": "goods_output_grid_power_mult",
        "modifier_grid_station_upload_electricity": "goods_input_electricity_mult",
        "modifier_grid_station_download": "goods_input_grid_power_mult",
        "modifier_grid_station_download_electricity": "goods_output_electricity_mult",
    }

    def test_each_modifier_scales_one_line_at_unit_strength(self):
        text = _code(_read(MODIFIERS))
        for name, line in self.LINES.items():
            lines = dict(re.findall(r"\b(goods_\w+) = (\S+)", _top_level(text, name)))
            self.assertEqual(lines, {line: "1"}, name)

    def test_every_grid_power_goods_modifier_is_registered(self):
        types = _read(TYPES)
        for name in ("goods_input_grid_power_add", "goods_output_grid_power_add",
                     "goods_input_grid_power_mult", "goods_output_grid_power_mult",
                     "goods_input_electricity_mult",
                     "state_building_grid_transfer_station_max_level_add",
                     "country_building_grid_transfer_station_require_subsidies_bool"):
            self.assertRegex(types, rf"(?m)^{name} = \{{", name)

    def test_base_values_caps_one_per_state_and_requires_subsidies(self):
        base = _code(_top_level(_read(EXTRA_MODIFIERS), "INJECT:base_values"))
        self.assertRegex(base, r"\bstate_building_grid_transfer_station_max_level_add = 1\b")
        self.assertRegex(base, r"\bcountry_building_grid_transfer_station_require_subsidies_bool = yes\b")

    def test_modifiers_are_applied_with_local_variable_multipliers(self):
        apply = _code(_top_level(_read(EFFECTS), "te_grid_apply_station_modifiers_effect"))
        multipliers = re.findall(r"multiplier = (\S+)", apply)
        self.assertEqual(len(multipliers), 4)
        for value in multipliers:
            self.assertTrue(value.startswith("local_var:"), value)
        for name in self.LINES:
            # A same-name add_modifier stacks: the old copy goes first.
            self.assertLess(apply.index(f"remove_modifier = {name}\n"), apply.index(f"name = {name}\n"))

    def test_electricity_lines_are_netted_of_other_bonuses(self):
        effects = _code(_read(EFFECTS))
        apply = _top_level(effects, "te_grid_apply_station_modifiers_effect")
        self.assertIn("subtract = local_var:te_grid_other_input", apply)
        self.assertIn("subtract = local_var:te_grid_other_output", apply)
        # The netting reads last month's total before overwriting what was applied.
        self.assertLess(apply.index("set_local_variable = { name = te_grid_other_input value = 0 }"),
                        apply.index("name = te_grid_upload_electricity_mult value"))
        read = _top_level(effects, "te_grid_apply_station_modifiers_effect")
        self.assertIn("prev.modifier:goods_input_electricity_mult", read)
        self.assertIn("prev.modifier:goods_output_electricity_mult", read)
        self.assertIn("subtract = var:te_grid_upload_electricity_mult", read)
        self.assertIn("subtract = var:te_grid_download_electricity_mult", read)


class BalancingTest(unittest.TestCase):
    def test_global_pulse_dispatches_one_hidden_country_event(self):
        on_actions = _code(_read(ON_ACTIONS))
        # One world-wide run a month: a country pulse that balanced as well would balance every
        # grid twice. The country pulse runs only the AI's station building, the Power Grids
        # tab's generation record and a player's suggested stations.
        hooks = ("te_grid_ai_build_on_action", "te_grid_mix_on_action", "te_grid_suggest_on_action")
        self.assertEqual(_sub(on_actions, "on_monthly_pulse_country").split(),
                         ["on_actions", "=", "{", *hooks, "}"])
        for hook in hooks:
            country_pass = _top_level(on_actions, hook)
            self.assertNotIn("te_grid.1", country_pass)
            self.assertNotIn("te_grid_world_update_effect", country_pass)
        self.assertIn("te_grid_world_dispatch", _sub(on_actions, "on_monthly_pulse"))
        dispatch = _top_level(on_actions, "te_grid_world_dispatch")
        self.assertIn("random_country", dispatch)
        self.assertIn("trigger_event = { id = te_grid.1 }", dispatch)
        event = _code(_top_level(_read(EVENTS), "te_grid.1"))
        self.assertRegex(event, r"\bhidden = yes\b")
        self.assertIn("te_grid_world_update_effect = yes", _sub(event, "immediate"))

    def test_run_clears_its_lists_at_both_ends(self):
        effects = _code(_read(EFFECTS))
        run = _top_level(effects, "te_grid_world_update_effect")
        self.assertEqual(run.count("te_grid_world_clear_effect = yes"), 2)
        self.assertLess(run.index("te_grid_world_clear_effect = yes"), run.index("every_country"))
        clear = _top_level(effects, "te_grid_world_clear_effect")
        for name in ("te_grid_pending_states", "te_grid_region", "te_grid_frontier"):
            self.assertIn(f"clear_global_variable_list = {name}", clear)

    def test_factor_is_measured_before_the_flow_and_order_are_overwritten(self):
        balance = _code(_top_level(_read(EFFECTS), "te_grid_balance_region_effect"))
        self.assertLess(balance.index("name = te_grid_factor "), balance.index("name = te_grid_flow "))
        flow = _code(_top_level(_read(EFFECTS), "te_grid_set_station_flow_effect"))
        self.assertIn("name = te_grid_command ", flow)

    def test_a_group_is_one_owner_in_one_market_area(self):
        group = _code(_top_level(_read(EFFECTS), "te_grid_add_group_effect"))
        self.assertIn("owner = {", group)
        self.assertIn("is_in_same_market_area = scope:te_grid_group_of", group)

    def test_links_read_the_partner_list_not_the_treaties(self):
        triggers = _code(_read(TRIGGERS))
        # Only the Power Grids tab's In Reach filter reads the treaties, live, for display
        # (te_grid_link_open); no link the balancing reads does, and the run never calls it.
        display = _top_level(triggers, "te_grid_link_open")
        self.assertIn("any_scope_treaty", display)
        self.assertNotIn("any_scope_treaty", triggers.replace(display, ""))
        self.assertNotIn("te_grid_link_open", _code(_read(EFFECTS)))
        self.assertIn("is_target_in_variable_list = { name = te_grid_partners", triggers)
        refresh = _code(_top_level(_read(EFFECTS), "te_grid_refresh_partners_effect"))
        self.assertIn("has_type = grid_interconnection_agreement", refresh)

    def test_links_between_countries_need_no_shared_market(self):
        triggers = _code(_read(TRIGGERS))
        for name in ("te_grid_sea_link", "te_grid_land_link", "te_grid_ai_interconnector_wanted"):
            link = _top_level(triggers, name)
            self.assertIn("te_grid_owners_interconnected", link, name)
            self.assertNotRegex(link, r"\bmarket = ", name)
        self.assertNotIn("is_in_same_market_area", _top_level(triggers, "te_grid_land_link"))

    # The engine's price for a local good (common/defines/extra_defines.txt;
    # te_grid_price_range and te_grid_buy_sell_max_factor in the values file).
    RANGE, FACTOR = 0.999, 4
    SLOPE = (FACTOR - 1) / RANGE

    @classmethod
    def engine_price(cls, sell, buy):
        """A local good's price over its base, as the engine sets it from a
        state's sell and buy orders: matched against Macedonia's Electricity
        in the 2013 Byzantium save, 19.24 of 30."""
        d = (buy - sell) / min(buy, sell) / (cls.FACTOR - 1)
        return 1 + cls.RANGE * max(-1.0, min(1.0, d))

    @classmethod
    def ratio_at(cls, price):
        """The sell/buy ratio at which the engine prices a local good at
        `price` of its base (te_grid_send_ratio_value, te_grid_receive_ratio_value)."""
        if price < 1:
            return 1 + cls.SLOPE * (1 - price)
        if price > 1:
            return 1 / (1 + cls.SLOPE * (price - 1))
        return 1.0

    @classmethod
    def clamp_price(cls, price):
        return max(1 - cls.RANGE, min(1 + cls.RANGE, price))

    @classmethod
    def flows_at(cls, states, q, markups=None):
        """Each state's flow at the sending price q, in Electricity sent, as
        te_grid_surplus_value reads it: a sender's LP / x(q / m) - LC, a
        receiver's shortfall at q / (eff x m) over eff, m the state's markup
        (te_grid_markup_value, 1 by default)."""
        markups = markups or [1.0] * len(states)
        out = []
        for (lp, lc, eff), m in zip(states, markups):
            send = cls.ratio_at(cls.clamp_price(q / m))
            if lp > lc * send:
                out.append(lp / send - lc)
            else:
                receive = cls.ratio_at(cls.clamp_price(q / eff / m))
                out.append(-max(0.0, lc * receive - lp) / eff)
        return out

    @classmethod
    def solve(cls, states, passes=12, markups=None):
        """The balancing's sending price and targets, as
        te_grid_balance_region_effect computes them: `passes` halvings of the
        engine's price range on the sign of the grid's net flow."""
        lo, hi = 1 - cls.RANGE, 1 + cls.RANGE
        for _ in range(passes):
            mid = (lo + hi) / 2
            if sum(cls.flows_at(states, mid, markups)) > 0:
                hi = mid
            else:
                lo = mid
        q = (lo + hi) / 2
        return q, cls.flows_at(states, q, markups)

    @staticmethod
    def balanced(targets):
        """The targets with the larger side scaled so uploads equal downloads,
        as the balancing does after damping."""
        up = sum(t for t in targets if t > 0)
        down = -sum(t for t in targets if t < 0)
        scale_up = down / up if up > down else 1
        scale_down = up / down if down > up else 1
        return [t * scale_up if t > 0 else t * scale_down for t in targets]

    def prices_after(self, states, flows, markups=None):
        """Each state's Electricity price over its base once its station moves
        its flow: an upload is a buy order in the sending state, a download's
        Electricity a sell order in the receiving one; times the state's
        markup (a monopoly's), within the engine's range."""
        markups = markups or [1.0] * len(states)
        out = []
        for (lp, lc, eff), t, m in zip(states, flows, markups):
            p = self.engine_price(lp, lc + t) if t > 0 else self.engine_price(lp - t * eff, lc)
            out.append(self.clamp_price(p * m))
        return out

    def test_engine_price_constants_are_the_mod_defines(self):
        defines = _code(_read(os.path.join(COMMON, "defines", "extra_defines.txt")))
        values = _code(_read(VALUES))
        rng = float(re.search(r"\bPRICE_RANGE\s*=\s*([\d.]+)", defines).group(1))
        factor = float(re.search(r"\bBUY_SELL_DIFF_AT_MAX_FACTOR\s*=\s*([\d.]+)", defines).group(1))
        self.assertEqual((rng, factor), (self.RANGE, self.FACTOR))

        def constant(name):
            return float(re.search(rf"(?m)^{name} = ([\d.]+)", values).group(1))

        self.assertEqual(constant("te_grid_price_range"), rng)
        self.assertEqual(constant("te_grid_buy_sell_max_factor"), factor)
        self.assertAlmostEqual(constant("te_grid_price_floor"), 1 - rng)
        self.assertAlmostEqual(constant("te_grid_price_ceiling"), 1 + rng)

    def test_the_value_files_hold_the_modelled_formula(self):
        values = _code(_read(VALUES))
        surplus = _top_level(values, "te_grid_surplus_value")
        self.assertIn("var:te_grid_local_production > te_grid_send_supply_value", surplus)
        self.assertIn("divide = te_grid_send_ratio_value", surplus)
        self.assertNotIn("global_var:te_grid_send_ratio", values)
        self.assertIn("value = te_grid_receive_shortfall_value", surplus)
        self.assertIn("divide = var:te_grid_efficiency", surplus)
        # The download is over efficiency once, in the surplus, not again in the target.
        target = _top_level(values, "te_grid_target_value")
        self.assertIn("value = te_grid_surplus_value", target)
        self.assertNotIn("te_grid_efficiency", target)
        # Both branches of the ratio for a sender as for a receiver, at the
        # sending price and at it over the receiver's efficiency.
        send = _top_level(values, "te_grid_send_ratio_value")
        self.assertIn("te_grid_send_price_value < 1", send)
        self.assertIn("te_grid_send_price_value > 1", send)
        self.assertEqual(send.count("multiply = te_grid_price_slope"), 2)
        send_price = _top_level(values, "te_grid_send_price_value")
        self.assertIn("value = global_var:te_grid_price", send_price)
        self.assertIn("divide = te_grid_markup_value", send_price)
        self.assertIn("min = te_grid_price_floor", send_price)
        self.assertIn("max = te_grid_price_ceiling", send_price)
        receive_price = _top_level(values, "te_grid_receive_price_value")
        self.assertIn("divide = var:te_grid_efficiency", receive_price)
        self.assertIn("divide = te_grid_markup_value", receive_price)
        self.assertIn("min = te_grid_price_floor", receive_price)
        self.assertIn("max = te_grid_price_ceiling", receive_price)
        supply = _top_level(values, "te_grid_send_supply_value")
        self.assertIn("multiply = te_grid_send_ratio_value", supply)
        receive = _top_level(values, "te_grid_receive_ratio_value")
        self.assertEqual(receive.count("multiply = te_grid_price_slope"), 2)
        self.assertIn("divide = {", receive)
        shortfall = _top_level(values, "te_grid_receive_shortfall_value")
        self.assertIn("multiply = te_grid_receive_ratio_value", shortfall)
        self.assertRegex(shortfall, r"min = 0\s*$")
        balance = _code(_top_level(_read(EFFECTS), "te_grid_balance_region_effect"))
        self.assertIn("count = 12", balance)
        self.assertIn("value = te_grid_price_floor", balance)
        self.assertIn("value = te_grid_price_ceiling", balance)
        self.assertIn("add = te_grid_surplus_value", balance)
        self.assertEqual(balance.count("te_grid_set_price_midpoint_effect = yes"), 2)
        mid = _code(_top_level(_read(EFFECTS), "te_grid_set_price_midpoint_effect"))
        self.assertIn("multiply = 0.5", mid)
        self.assertNotIn("te_grid_send_ratio", mid)

    def test_the_run_clears_the_price(self):
        clear = _code(_top_level(_read(EFFECTS), "te_grid_world_clear_effect"))
        for name in ("te_grid_ratio", "te_grid_region_active", "te_grid_price"):
            self.assertIn(f"remove_global_variable = {name}\n", clear + "\n")
        # Nothing sets te_grid_send_ratio since 2026-12-15, and a clear of it alone logged "is used
        # but is never set" at every load (the 2026-12-18 log).
        self.assertNotIn("te_grid_send_ratio", _code(_read(EFFECTS)))

    def test_a_large_sender_sells_at_the_receivers_price_less_their_losses(self):
        # The 2013 Byzantium grid in miniature: Attica makes 87.5M a week and
        # uses 0.16M; four states make little and use the rest. The solve
        # before 2026-10-30 left Attica at base (its station's purchase was most
        # of its demand) and sent the others five times what they use, at the
        # floor.
        states = [(87.5e6, 0.16e6, 0.98), (0.10e6, 0.85e6, 0.98), (0.015e6, 1.38e6, 0.98),
                  (0.05e6, 9.0e6, 0.98), (0.2e6, 6.0e6, 0.98)]
        _, targets = self.solve(states)
        prices = self.prices_after(states, self.balanced(targets))
        for (lp, lc, eff), t, p in zip(states[1:], targets[1:], prices[1:]):
            self.assertLess(t, 0)
            self.assertAlmostEqual(p * eff, prices[0], delta=0.01)
        self.assertLess(prices[0], 0.75)

    def test_receivers_pay_more_by_their_losses(self):
        # Two senders, two receivers at different efficiencies.
        states = [(4000, 1000, 0.75), (1500, 1000, 0.75), (200, 2000, 0.75), (0, 500, 0.9)]
        q, targets = self.solve(states)
        flows = self.balanced(targets)
        self.assertAlmostEqual(sum(flows), 0, places=6)
        prices = self.prices_after(states, flows)
        self.assertAlmostEqual(prices[0], prices[1], delta=0.005)
        self.assertAlmostEqual(prices[2] * 0.75, prices[0], delta=0.005)
        self.assertAlmostEqual(prices[3] * 0.9, prices[0], delta=0.005)

    def test_a_monopoly_markup_no_longer_makes_its_sender_lose(self):
        # The owner's 1992 Ottoman grid in miniature (2026-12-15): a sender
        # whose coal plants a monopolist holds (73% of its supply, so a markup
        # of 1 + 0.9 x 0.73), a nuclear sender with none, and two receivers.
        # Without the markup the coal sender's station bought at about 1.4
        # times the grid's price and lost the difference; with it, every
        # sender's price once the engine applies its markup is the grid's q,
        # which is what its station is paid in Grid Power.
        states = [(1.0e6, 27e3, 0.95), (1.7e6, 37e3, 0.95), (64, 1.8e6, 0.95), (1.2e3, 0.9e6, 0.95)]
        markups = [1 + 0.9 * 0.73, 1.0, 1.0, 1.0]
        # Before: the balancing ignored the markup.
        q0, t0 = self.solve(states)
        before = self.prices_after(states, self.balanced(t0), markups)
        self.assertGreater(before[0] - q0, 0.3)
        # After: aimed under the markup.
        q, targets = self.solve(states, markups=markups)
        flows = self.balanced(targets)
        self.assertGreater(flows[0], 0)
        self.assertGreater(flows[1], 0)
        prices = self.prices_after(states, flows, markups)
        self.assertAlmostEqual(prices[0], q, delta=0.01)
        self.assertAlmostEqual(prices[1], q, delta=0.01)
        self.assertAlmostEqual(prices[2] * 0.95, q, delta=0.01)
        self.assertAlmostEqual(prices[3] * 0.95, q, delta=0.01)
        # The marked-up sender sends less than it did, the other more.
        self.assertLess(flows[0], self.balanced(t0)[0])
        self.assertGreater(flows[1], self.balanced(t0)[1])

    def test_a_markup_on_a_receiver_lowers_what_it_takes(self):
        # A receiver whose own plants a monopolist holds sells delivered power
        # at its markup, so the balancing aims its formula price at
        # q / (eff x m) and it ends at q / eff all the same.
        states = [(4000, 1000, 0.9), (500, 3000, 0.9)]
        markups = [1.0, 1.1]
        q, targets = self.solve(states, markups=markups)
        flows = self.balanced(targets)
        prices = self.prices_after(states, flows, markups)
        self.assertAlmostEqual(prices[1] * 0.9, q, delta=0.01)
        self.assertAlmostEqual(prices[0], q, delta=0.01)

    def test_the_markup_is_read_and_applied(self):
        effects = _code(_read(EFFECTS))
        read = _top_level(effects, "te_grid_read_markup_effect")
        self.assertIn("value = te_grid_chk_now_ratio_value", read)
        self.assertIn("value = te_grid_price_at_ratio_value", read)
        self.assertIn("value = te_grid_chk_price_now_value", read)
        self.assertIn("divide = local_var:te_grid_markup_formula", read)
        self.assertIn("clamp_variable = { name = te_grid_price_markup min = 0.5 max = 2.5 }", read)
        self.assertIn("remove_variable = te_grid_ratio_in", read)
        balance = _top_level(effects, "te_grid_balance_region_effect")
        loop = balance[balance.index("te_grid_read_markup_effect = yes") - 200:]
        # Read in the members' loop, before the production and consumption it
        # is measured against are stored, and before the price is solved.
        self.assertLess(balance.index("te_grid_read_markup_effect = yes"),
                        balance.index("name = te_grid_local_production value = te_grid_local_production_value"))
        self.assertLess(balance.index("te_grid_read_markup_effect = yes"), balance.index("count = 12"))
        self.assertIn("variable = te_grid_region", loop)
        self.assertIn("change_variable = { name = te_grid_price_target multiply = te_grid_markup_value }", balance)
        record = _top_level(effects, "te_grid_chk_record_price_effect")
        self.assertIn("change_global_variable = { name = te_grid_chk_elec_model multiply = te_grid_markup_value }", record)
        self.assertIn("remove_variable = te_grid_price_markup", _top_level(effects, "te_grid_clear_state_effect"))
        values = _code(_read(VALUES))
        markup = _top_level(values, "te_grid_markup_value")
        self.assertIn("value = var:te_grid_price_markup", markup)
        self.assertIn("has_variable = te_grid_price_markup", markup)

    def test_a_state_between_the_two_prices_stays_off_the_grid(self):
        # At 75% a state whose own ratio lies between the sending and receiving
        # ones gains nothing from the grid.
        states = [(4000, 1000, 0.75), (0, 2000, 0.75), (1100, 1000, 0.75)]
        q, targets = self.solve(states)
        self.assertLess(self.ratio_at(q / 0.75), 1100 / 1000)
        self.assertGreater(self.ratio_at(q), 1100 / 1000)
        self.assertEqual(targets[2], 0)

    def test_a_short_grid_raises_every_price_together(self):
        # The market is one of orders, not stock: a sending station's purchase
        # bids the sender's price up with the rest, so a short grid evens out
        # above base as a long one does below it.
        states = [(10000, 1000, 0.9), (0, 8000, 0.9), (500, 6000, 0.9)]
        q, targets = self.solve(states)
        flows = self.balanced(targets)
        self.assertGreater(q, 1)
        self.assertGreater(flows[0], 10000 - 1000)
        prices = self.prices_after(states, flows)
        self.assertAlmostEqual(prices[0], q, delta=0.005)
        for p in prices[1:]:
            self.assertAlmostEqual(p * 0.9, prices[0], delta=0.005)

    @classmethod
    def price_at_ratio(cls, x):
        """te_grid_price_at_ratio_value: the engine's price at sell/buy x."""
        if x >= 1:
            return 1 - cls.RANGE * min(1.0, (x - 1) / (cls.FACTOR - 1))
        if x > 0:
            return 1 + cls.RANGE * min(1.0, (1 / x - 1) / (cls.FACTOR - 1))
        return 1 + cls.RANGE

    def test_the_tiles_price_is_the_engines_at_the_ratio_the_flow_sets(self):
        for x in (0.2, 0.28, 0.48, 0.9, 1.0, 1.31, 2.5, 3.7, 6.0):
            self.assertAlmostEqual(self.price_at_ratio(x), self.engine_price(x * 100, 100), places=9)
        for p in (0.05, 0.5, 0.99, 1.0, 1.2, 1.8):
            self.assertAlmostEqual(self.price_at_ratio(self.ratio_at(p)), p, places=9)
        values = _code(_read(VALUES))
        at = _top_level(values, "te_grid_price_at_ratio_value")
        self.assertEqual(at.count("divide = te_grid_price_steps"), 2)
        self.assertEqual(at.count("multiply = te_grid_price_range"), 2)
        self.assertEqual(at.count("max = 1"), 2)
        self.assertIn("divide = var:te_grid_ratio_in", at)
        ratio = _top_level(values, "te_grid_flow_ratio_value")
        self.assertIn("add = var:te_grid_flow", ratio)
        self.assertIn("multiply = var:te_grid_efficiency", ratio)
        target = _code(_top_level(_read(EFFECTS), "te_grid_balance_region_effect"))
        self.assertIn("value = te_grid_flow_ratio_value", target)
        self.assertIn("value = te_grid_price_at_ratio_value", target)
        self.assertIn("remove_variable = te_grid_ratio_in", target)

    def test_the_price_self_checks_pick_states_that_tell_the_formulas_apart(self):
        triggers = _code(_read(TRIGGERS))
        sender = _top_level(triggers, "te_grid_chk_price_sender")
        lo, hi = (float(x) for x in re.findall(r"te_grid_chk_now_ratio_value [<>]= ([\d.]+)", sender))
        # Between about 0.1 and 0.9 of base: away from the floor and from base.
        self.assertLess(self.price_at_ratio(hi), 0.15)
        self.assertGreater(self.price_at_ratio(lo), 0.85)
        self.assertLess(self.price_at_ratio(lo), 0.95)
        self.assertIn("te_grid_chk_station_share_value >= 0.5", sender)
        above = _top_level(triggers, "te_grid_chk_price_above_base")
        # Only once its markup is read: a monopoly's price was a false BROKEN (two games, 2026-12-27).
        for check in (sender, above):
            self.assertIn("has_variable = te_grid_price_markup", check)
        lo, hi = (float(x) for x in re.findall(r"te_grid_chk_now_ratio_value [<>]= ([\d.]+)", above))
        for x in (lo, hi):
            alternative = 1 + self.RANGE * (1 - x) / (self.FACTOR - 1)
            self.assertGreater(self.price_at_ratio(x) - alternative, 0.15)
            self.assertLess(self.price_at_ratio(x), 1 + self.RANGE)

    def test_a_grid_without_demand_or_without_supply_moves_nothing(self):
        for states in ([(1000, 0, 0.9), (500, 0, 0.9)],        # no demand: the grid is inactive
                       [(0, 1000, 0.9), (0, 500, 0.9)],        # no supply: receivers only
                       [(5000, 10, 0.9), (2000, 5, 0.9)]):     # senders only
            if sum(lc for _, lc, _ in states) == 0:
                continue  # te_grid_region_active 0: every target is 0
            _, targets = self.solve(states)
            self.assertEqual(self.balanced(targets), [0.0] * len(states), states)

    def test_lossless_grid_conserves_and_equalises(self):
        states = [(1000, 1000, 1.0), (0, 1000, 1.0), (5000, 0, 1.0)]
        _, targets = self.solve(states)
        flows = self.balanced(targets)
        self.assertAlmostEqual(sum(flows), 0, places=6)
        self.assertGreater(flows[2], 0)
        self.assertLess(flows[1], 0)
        prices = self.prices_after(states, flows)
        for p in prices[:2]:
            self.assertAlmostEqual(p, prices[2], delta=0.005)


class BreakEvenTest(unittest.TestCase):
    """Grid Power is how a grid settles: each station's Grid Power line is its
    flow times the grid's sending price (te_grid_power_rate), so a station
    covers its goods at the prices the balancing aims for, whoever owns it,
    and the grid's Grid Power still balances (2026-10-30)."""

    def setUp(self):
        self.effects = _code(_read(EFFECTS))
        self.values = _code(_read(VALUES))

    @staticmethod
    def accounts(states, q, flows):
        """Each station's goods revenue and cost, in units of the base price,
        at the engine's prices once the flows are moved
        (BalancingTest.prices_after): a sender buys its flow of Electricity at
        its state's price and is paid flow x q of Grid Power at 1; a receiver
        pays flow x q of Grid Power and sells flow x eff of Electricity at its
        state's price."""
        prices = BalancingTest().prices_after(states, flows)
        out = []
        for (_, _, eff), t, p in zip(states, flows, prices):
            if t > 0:
                out.append((t * q, t * p))
            elif t < 0:
                out.append((-t * eff * p, -t * q))
            else:
                out.append((0.0, 0.0))
        return out

    def test_every_station_breaks_even_at_the_balancings_prices(self):
        # The 2013 Byzantium grid in miniature, a short grid above base, and
        # two efficiencies.
        for states in ([(87.5e6, 0.16e6, 0.98), (0.10e6, 0.85e6, 0.98), (0.015e6, 1.38e6, 0.98),
                        (0.05e6, 9.0e6, 0.98), (0.2e6, 6.0e6, 0.98)],
                       [(10000, 1000, 0.9), (0, 8000, 0.9), (500, 6000, 0.9)],
                       [(4000, 1000, 0.75), (1500, 1000, 0.75), (200, 2000, 0.75), (0, 500, 0.9)]):
            q, targets = BalancingTest.solve(states)
            flows = BalancingTest.balanced(targets)
            for revenue, cost in self.accounts(states, q, flows):
                self.assertAlmostEqual(revenue, cost, delta=0.01 * max(1.0, cost), msg=states)
            # Grid Power out (senders' flow x q) equals Grid Power in (receivers').
            sold = sum(t * q for t in flows if t > 0)
            bought = -sum(t * q for t in flows if t < 0)
            self.assertAlmostEqual(sold, bought, delta=1e-6 * max(1.0, sold))

    def test_a_receiver_at_the_price_ceiling_pays_the_gap(self):
        # A grid so short that q passes the ceiling times a receiver's
        # efficiency: its price stops at the ceiling, so it pays more than its
        # power sells for, by D x (q - ceiling x eff), at most a quarter of
        # what it pays at 0.75. On one Grid Power a unit the senders lost
        # more, (q - 1) x U.
        ceiling = 1 + BalancingTest.RANGE
        states = [(3000, 4000, 0.75), (0, 8000, 0.75), (100, 10000, 0.75)]
        q, targets = BalancingTest.solve(states)
        flows = BalancingTest.balanced(targets)
        self.assertGreater(q, ceiling * 0.75)
        accounts = self.accounts(states, q, flows)
        for (_, _, eff), t, (revenue, cost) in zip(states, flows, accounts):
            if t < 0:
                self.assertAlmostEqual(cost - revenue, -t * (q - ceiling * eff), delta=0.01 * cost)
                self.assertLessEqual(cost - revenue, 0.25 * cost + 1e-9)
        loss_now = sum(cost - revenue for revenue, cost in accounts if cost > revenue)
        senders_before = sum(t * (q - 1) for t in flows if t > 0)
        self.assertGreater(senders_before, loss_now)

    def test_a_fixed_unit_grid_power_leaves_the_receivers_in_the_red(self):
        # Before: one Grid Power a unit of flow. At a sending price under base
        # the senders' stations profit and the receivers' lose as much.
        states = [(87.5e6, 0.16e6, 0.98), (0.10e6, 0.85e6, 0.98), (0.05e6, 9.0e6, 0.98)]
        q, targets = BalancingTest.solve(states)
        flows = BalancingTest.balanced(targets)
        self.assertLess(q, 0.75)
        prices = BalancingTest().prices_after(states, flows)
        receivers_loss = sum(-t - (-t * 0.98) * p for t, p in zip(flows, prices) if t < 0)
        self.assertGreater(receivers_loss, 0.3 * -sum(t for t in flows if t < 0))

    def test_electricitys_base_is_grid_powers_cost(self):
        # The rate is the sending price over Electricity's base, in Grid Power
        # at its cost: the two must be the same.
        import json
        vanilla = json.load(open(os.path.join(REPO, "vanilla_parsed", "common", "goods.json"),
                                 encoding="utf-8"))
        electricity = vanilla["electricity"][1]
        self.assertEqual(electricity["cost"][1], "30")
        self.assertRegex(_code(_top_level(_read(GOODS), "grid_power")), r"\bcost = 30\b")
        self.assertNotRegex(_code(_read(GOODS)), r"(?m)^(REPLACE:|INJECT:)?electricity = \{")

    def test_the_grid_power_lines_carry_the_rate_and_the_electricity_lines_do_not(self):
        for name in ("te_grid_upload_power_mult_value", "te_grid_download_mult_value"):
            self.assertIn("multiply = te_grid_power_rate_value", _top_level(self.values, name), name)
        for name in ("te_grid_upload_mult_value", "te_grid_download_supply_mult_value"):
            self.assertNotIn("te_grid_power_rate", _top_level(self.values, name), name)

    def test_the_readbacks_divide_by_the_rate_the_lines_were_set_at(self):
        for name in ("te_grid_uploaded", "te_grid_downloaded"):
            self.assertIn("divide = te_grid_power_rate_value", _top_level(self.values, name), name)
        rate = _top_level(self.values, "te_grid_power_rate_value")
        self.assertRegex(rate, r"^\s*value = 1\b")
        self.assertIn("value = var:te_grid_power_rate", rate)
        # Set at the grid's price before the multipliers are taken, kept while
        # idle (nothing moves) and cleared with the station.
        flow = _top_level(self.effects, "te_grid_set_station_flow_effect")
        self.assertIn("set_variable = { name = te_grid_power_rate value = global_var:te_grid_price }", flow)
        self.assertLess(flow.index("name = te_grid_power_rate"), flow.index("name = te_grid_upload_power_mult"))
        self.assertIn("remove_variable = te_grid_power_rate", _top_level(self.effects, "te_grid_clear_state_effect"))
        # The factor reads last month's rate: the rate is set after it.
        balance = _top_level(self.effects, "te_grid_balance_region_effect")
        self.assertLess(balance.index("name = te_grid_factor "), balance.index("te_grid_set_station_flow_effect = yes"))

    def test_the_tiles_grid_power_figures_carry_the_rate(self):
        for name in ("te_grid_market_flow_disp", "te_grid_import_disp"):
            self.assertIn("multiply = te_grid_power_rate_value", _top_level(self.values, name), name)

    def test_the_rate_self_check_tells_a_scaled_line_from_an_unscaled_one(self):
        check = _top_level(self.effects, "te_grid_power_rate_selfcheck_effect")
        self.assertIn("TE_SELF_CHECK OK grid_power_rate", check)
        self.assertIn("TE_SELF_CHECK BROKEN grid_power_rate", check)
        self.assertIn("has_variable = te_grid_power_rate", check)
        self.assertIn("te_grid_station_staffed_throughout = yes", check)
        self.assertIn("occupancy >= 0.9", check)
        # Another cut (an input short, a flow at a quarter: 0.249 at 1.721 in a 1946 start) is no verdict.
        self.assertIn("building_has_goods_shortage = no", check)
        self.assertLess(check.index("te_grid_chk_rate_unread = yes"),
                        check.index("set_global_variable = te_grid_power_rate_checked"))
        unread = _top_level(_read("common/scripted_triggers/power_grid_triggers.txt"), "te_grid_chk_rate_unread")
        band = [float(x) for x in re.findall(r"[<>]= ([\d.]+)", unread)]
        self.assertEqual(band, [0.8, 1.25] * 3)
        for share, rate, judged in ((0.249, 1.721, False), (0.95, 1.8, True), (0.95 / 1.8, 1.8, True),
                                    (0.95 * 1.8, 1.8, True), (0.95 * 0.4, 0.4, True), (0.95 / 0.4, 0.4, True)):
            self.assertEqual(any(0.8 <= x <= 1.25 for x in (share, share * rate, share / rate)), judged, (share, rate))
        # The throughput read is divided out, so the check judges
        # stations whatever their throughput (#1248: Global Warming's line put
        # every BYZ station outside the old -0.05 to +0.1 window).
        self.assertNotIn("modifier:building_throughput_add", check)
        self.assertIn("divide = te_grid_station_throughput_value",
                      _top_level(self.values, "te_grid_chk_rate_moved_value"))
        # Slack for a read a little off what cut last week's output, within the
        # steady gate (ThroughputTest.test_both_measuring_checks_wait_for_a_steady_read);
        # a strike's group line the read misses (-0.2) would fail the check, as before.
        thr_lo, thr_hi = -0.05, 0.1
        low = float(re.search(r"OR = \{\s*var:te_grid_power_rate <= ([\d.]+)", check).group(1))
        high_lo, high_hi = (float(x) for x in re.search(
            r"AND = \{\s*var:te_grid_power_rate >= ([\d.]+)\s*var:te_grid_power_rate <= ([\d.]+)", check).groups())
        ok_lo = float(re.search(r"te_grid_chk_rate_moved_value >= ([\d.]+)", check).group(1))
        ok_hi = float(re.search(r"te_grid_chk_rate_moved_value <= ([\d.]+)", check).group(1))
        # Below the ceiling, where a sending state nears the shortage threshold.
        self.assertLess(high_hi, 1.95)
        # A correct line reads staffing, times whatever throughput the read
        # misses; one set without the rate reads that over the rate, one with
        # it twice that times the rate. All three apart at any rate chosen.
        for read in (0.9 * (1 + thr_lo), 0.9, 1.0, 1.0 * (1 + thr_hi)):
            self.assertTrue(ok_lo <= read <= ok_hi, read)
            for rate in (low, 0.1, high_lo, high_hi):
                self.assertFalse(ok_lo <= read / rate <= ok_hi, (read, rate))
                self.assertFalse(ok_lo <= read * rate <= ok_hi, (read, rate))
        balance = _top_level(self.effects, "te_grid_balance_region_effect")
        self.assertLess(balance.index("te_grid_power_rate_selfcheck_effect = yes"), balance.index("name = te_grid_factor "))
        self.assertTrue(re.search(r"(?m)^te_grid_chk_rate_moved_value = \{", _read(VALUES)))
        # The state's own Grid Power price, which settlement assumes is base.
        self.assertIn("TE_SELF_CHECK OK grid_power_state_price", check)
        self.assertIn("global_var:te_grid_chk_state_gp_gap <= 0.02", check)
        self.assertIn("sg:grid_power", _top_level(self.values, "te_grid_chk_state_gp_gap_value"))


class EfficiencyTest(unittest.TestCase):
    def test_efficiency_is_registered_and_starts_low(self):
        self.assertRegex(_read(TYPES), r"(?m)^country_grid_transmission_efficiency_add = \{")
        base = _code(_top_level(_read(EXTRA_MODIFIERS), "INJECT:base_values"))
        self.assertRegex(base, r"\bcountry_grid_transmission_efficiency_add = 0\.75\b")

    STEPS = {"rural_electrification": 0.1, "transistors": 0.05, "microprocessor": 0.02,
             "clean_energy_technologies": 0.03, "smart_grids": 0.03, "quantum_materials": 0.02}

    def test_six_technologies_raise_it_to_one(self):
        found = {}
        for name in sorted(os.listdir(TECH_DIR)):
            text = _code(_read(os.path.join(TECH_DIR, name)))
            for tech in self.STEPS:
                if re.search(rf"(?m)^{tech} = \{{", text):
                    m = re.search(r"country_grid_transmission_efficiency_add = ([\d.]+)", _top_level(text, tech))
                    found[tech] = float(m.group(1))
        self.assertEqual(found, self.STEPS)
        self.assertAlmostEqual(0.75 + sum(found.values()), 1.0)


class TreatyAndTileTest(unittest.TestCase):
    def test_article_is_mutual_and_joins_any_two_markets(self):
        article = _code(_top_level(_read(ARTICLE), "grid_interconnection_agreement"))
        self.assertRegex(article, r"\bkind = mutual\b")
        self.assertNotIn("market", _sub(article, "possible"))
        # Nothing breaks it when the two leave each other's market.
        self.assertNotIn("requirement_to_maintain", article)
        # A root-only proposal chance (treaty_evaluation_scope_audit).
        self.assertNotIn("scope:", _sub(article, "evaluation_chance"))

    def test_hub_is_stored_and_shown_only_when_set(self):
        balance = _code(_top_level(_read(EFFECTS), "te_grid_balance_region_effect"))
        self.assertIn("save_scope_as = te_grid_hub_state", balance)
        self.assertIn("set_variable = { name = te_grid_hub value = scope:te_grid_hub_state }", balance)
        hub = _code(_top_level(_read(VALUES), "te_grid_hub_disp"))
        self.assertIn("exists = var:te_grid_hub", hub)
        tile = _grid_tile()
        self.assertIn("te_grid_hub_disp", tile)

    def test_tile_reads_only_guarded_values(self):
        tile = _grid_tile()
        values = set(re.findall(r"ScriptValue\('(\w+)'\)", tile))
        self.assertIn("te_grid_tile_shown", values)
        defined = set(re.findall(r"(?m)^(\w+) = \{", _read(VALUES)))
        self.assertLessEqual(values, defined)


class AITest(unittest.TestCase):
    def test_station_costs_what_barracks_cost(self):
        building = _code(_top_level(_read(BUILDING), "building_grid_transfer_station"))
        self.assertRegex(building, r"\brequired_construction = construction_cost_very_low\b")

    def test_ai_value_asks_for_power_in_the_market_area_not_the_states_own_use(self):
        value = _code(_top_level(_read(VALUES), "te_grid_station_ai_value"))
        self.assertIn("te_grid_ai_market_area_has_power = yes", value)
        # A state without power runs no method that uses it, so its use reads as none.
        self.assertNotIn("consumption", value)
        powered = _code(_top_level(_read(TRIGGERS), "te_grid_ai_market_area_has_power"))
        self.assertIn("is_in_same_market_area = scope:te_grid_ai_powered", powered)
        self.assertIn("te_grid_electricity_production > 0", powered)

    def test_ai_placement_mirrors_the_buildings_possible(self):
        possible = _sub(_code(_top_level(_read(BUILDING), "building_grid_transfer_station")), "possible")
        placeable = _code(_top_level(_read(TRIGGERS), "te_grid_station_placeable"))
        for text in (possible, placeable):
            self.assertIn("any_neighbouring_state", text)
            self.assertIn("is_in_same_market_area", text)
            self.assertNotIn("has_building", text)
        # Not ROOT: the AI's pass runs in country scope.
        self.assertNotIn("ROOT", placeable)
        self.assertEqual(placeable.count("te_grid_state_has_station = yes"), 2)

    def test_ai_queues_one_station_a_month_where_it_ranks_highest(self):
        on_actions = _code(_read(ON_ACTIONS))
        self.assertIn("is_ai = yes", _top_level(on_actions, "te_grid_ai_build_on_action"))
        self.assertIn("te_grid_ai_build_effect = yes", _top_level(on_actions, "te_grid_ai_build_on_action"))
        build = _code(_top_level(_read(EFFECTS), "te_grid_ai_build_effect"))
        self.assertIn("has_technology_researched = electrical_capacitors", build)
        pick = _sub(build, "ordered_scope_state")
        self.assertIn("te_grid_ai_station_site = yes", pick)
        self.assertIn("order_by = te_grid_station_ai_value", pick)
        self.assertEqual(build.count("start_building_construction = building_grid_transfer_station"), 1)
        site = _code(_top_level(_read(TRIGGERS), "te_grid_ai_station_site"))
        for check in ("te_grid_state_has_station = no", "te_grid_ai_market_area_has_power = yes",
                      "te_grid_station_placeable = yes"):
            self.assertIn(check, site)

    def test_ai_builds_beside_a_partners_station_without_power_of_its_own(self):
        # A country that makes no Electricity and has a Grid Interconnection Agreement never
        # built a station, so the agreement brought it nothing.
        site = _code(_top_level(_read(TRIGGERS), "te_grid_ai_station_site"))
        either = _sub(site, "OR")
        powered = _sub(either, "AND")
        self.assertIn("te_grid_ai_market_area_has_power = yes", powered)
        # The branch that needs no power asks for the partner's station, not just its state:
        # the power has to come from that side.
        self.assertIn("te_grid_ai_partner_near = { ANY = no }", either.replace(powered, ""))
        # The country gate lets such a country through to the per-state search.
        build = _code(_top_level(_read(EFFECTS), "te_grid_ai_build_effect"))
        gate = _sub(build, "OR")
        self.assertIn("te_grid_electricity_production > 0", gate)
        self.assertIn("has_variable_list = te_grid_partners", gate)
        # And its ranking is not zero there.
        value = _code(_top_level(_read(VALUES), "te_grid_station_ai_value"))
        self.assertIn("te_grid_ai_partner_near = { ANY = no }", _sub(_sub(value, "limit"), "OR"))
        # The border ranks first of what the placement rule allows.
        self.assertRegex(value, r"limit = \{ te_grid_ai_partner_near = \{ ANY = yes \} \}\s+add = 3000")

    def test_ai_station_pass_keeps_its_own_partner_list(self):
        # The balancing refreshes te_grid_partners only for a country with a station, which is
        # what a country with no power lacks.
        build = _code(_top_level(_read(EFFECTS), "te_grid_ai_build_effect"))
        self.assertLess(build.index("te_grid_refresh_partners_effect = yes"), build.index("ordered_scope_state"))
        # Whatever its queue or its credit: a stale list would outlast the agreement.
        self.assertLess(build.index("te_grid_refresh_partners_effect = yes"), build.index("in_default = no"))
        near = _code(_top_level(_read(TRIGGERS), "te_grid_ai_partner_near"))
        self.assertIn("owner = { has_variable_list = te_grid_partners }", near)
        end = _code(_top_level(_read(TRIGGERS), "te_grid_ai_partner_end"))
        # The site's owner's list, read from the site, with the state beside it as the other end.
        self.assertIn("NOT = { owner = scope:te_grid_ai_site.owner }", end)
        self.assertRegex(end, r"scope:te_grid_ai_site = \{\s+te_grid_owners_interconnected = "
                              r"\{ FROM = scope:te_grid_ai_near \}")
        # A partner's state counts if it has a station; with ANY = yes one with none counts too, but
        # only while its owner has Electrical Capacitors and so could build one (a bloc partner
        # needn't have it; the agreement needs it on both sides): the 2026-11-14 review.
        from je_multiplier_scope_audit import parse_text

        def counts(any_, tech, station):
            node = next(n for n in parse_text(end.replace("$ANY$", any_), "t")[0] if n.key == "OR")

            def holds(n):
                if n.key == "OR":
                    return any(holds(c) for c in n.children)
                if n.key == "AND":
                    return all(holds(c) for c in n.children)
                if n.key == "always":
                    return n.value == "yes"
                if n.key == "owner":
                    self.assertEqual([(c.key, c.value) for c in n.children],
                                     [("has_technology_researched", "electrical_capacitors")])
                    return tech
                if n.key == "te_grid_state_has_station":
                    return station == (n.value == "yes")
                raise KeyError(n.key)
            return holds(node)

        for any_ in ("yes", "no"):
            for tech in (False, True):
                for station in (False, True):
                    with self.subTest(ANY=any_, tech=tech, station=station):
                        self.assertEqual(counts(any_, tech, station), station or (any_ == "yes" and tech))
        # The technology before the building walk, so a state is walked only when it must be.
        self.assertLess(end.index("electrical_capacitors"), end.index("te_grid_state_has_station"))

    def test_ai_partner_across_the_sea_counts_once_it_can_lay_a_cable(self):
        near = _code(_top_level(_read(TRIGGERS), "te_grid_ai_partner_near"))
        self.assertIn("te_grid_ai_partner_end = { ANY = $ANY$ }", _sub(near, "any_neighbouring_state"))
        sea = _sub(_sub(near, "OR"), "AND")
        self.assertIn("is_coastal = yes", sea)
        self.assertIn("owner = { has_technology_researched = transistors }", sea)
        self.assertIn("te_grid_ai_partner_end = { ANY = $ANY$ }", _sub(sea, "any_sea_node_adjacent_state"))
        # The interconnector's own technology.
        hvdc = _code(_top_level(_read(BUILDING), "building_grid_hvdc_interconnector"))
        self.assertIn("transistors", _sub(hvdc, "unlocking_technologies"))

    def test_ai_builds_no_station_that_would_be_a_grid_of_one(self):
        # A one-state country with power plants and no agreement built a station that could
        # join nothing.
        site = _code(_top_level(_read(TRIGGERS), "te_grid_ai_station_site"))
        self.assertIn("te_grid_ai_station_has_use = yes", _sub(_sub(site, "OR"), "AND"))
        use = _code(_top_level(_read(TRIGGERS), "te_grid_ai_station_has_use"))
        # Another state of its own in the market area, where the grid can grow.
        self.assertRegex(use, r"NOT = \{ this = scope:te_grid_ai_lone \}\s+"
                              r"is_in_same_market_area = scope:te_grid_ai_lone")
        # A partner beside it, with a station or not: a country with power goes first, so two
        # one-state neighbours don't each wait for the other.
        self.assertIn("te_grid_ai_partner_near = { ANY = yes }", use)
        # Its own states in another market area, once a cable can reach them.
        overseas = _sub(_sub(use, "OR"), "AND")
        self.assertIn("is_coastal = yes", overseas)
        self.assertIn("has_technology_researched = transistors", overseas)
        self.assertIn("NOT = { is_in_same_market_area = scope:te_grid_ai_lone }", overseas)

    def test_a_grid_that_brings_power_counts_as_power_in_the_market_area(self):
        # A state with no power uses none, so a station joined to a partner's grid downloads
        # nothing at first; the country's other states there still become sites.
        powered = _code(_top_level(_read(TRIGGERS), "te_grid_ai_market_area_has_power"))
        self.assertRegex(powered, r"has_variable = te_grid_region_ratio\s+var:te_grid_region_ratio > 0")
        # A station off any grid keeps no ratio, so last month's doesn't count.
        idle = _code(_top_level(_read(EFFECTS), "te_grid_idle_station_effect"))
        self.assertIn("remove_variable = te_grid_region_ratio", idle)

    def test_ai_cable_pass_reads_its_own_partner_list(self):
        # The far owner's list may be last month's, or never kept (its only station queued).
        wanted = _code(_top_level(_read(TRIGGERS), "te_grid_ai_interconnector_wanted"))
        self.assertRegex(wanted, r"save_temporary_scope_as = te_grid_ai_far\s+scope:te_grid_ai_end = \{\s+"
                                 r"te_grid_owners_interconnected = \{ FROM = scope:te_grid_ai_far \}")
        self.assertNotIn("te_grid_owners_interconnected = { FROM = scope:te_grid_ai_end }", wanted)
        # Its own is fresh: the run refreshes it just before the pass.
        run = _code(_top_level(_read(EFFECTS), "te_grid_world_update_effect"))
        self.assertLess(run.index("te_grid_refresh_partners_effect = yes"),
                        run.index("has_technology_researched = transistors"))


class CrossMarketTest(unittest.TestCase):
    def setUp(self):
        self.effects = _code(_read(EFFECTS))
        self.values = _code(_read(VALUES))

    def test_markets_settle_after_every_flow_is_set_and_before_the_orders(self):
        balance = _top_level(self.effects, "te_grid_balance_region_effect")
        settle = balance.index("te_grid_cross_market_effect = yes")
        self.assertLess(balance.rindex("name = te_grid_flow value = var:te_grid_next_flow"), settle)
        self.assertLess(settle, balance.index("te_grid_set_station_flow_effect = yes"))
        # The self-checks read last month's pass-through before it is overwritten.
        for check in ("te_grid_import_selfcheck_effect", "te_grid_fixed_price_selfcheck_effect"):
            self.assertLess(balance.index(f"{check} = yes"), settle)

    def test_only_a_receiving_market_passes_its_import_through(self):
        settle = _top_level(self.effects, "te_grid_settle_market_effect")
        self.assertIn("change_local_variable = { name = te_grid_market_sum add = var:te_grid_flow }", settle)
        self.assertIn("set_variable = { name = te_grid_import value = 0 }", settle)
        tail = settle[settle.rindex("limit = { local_var:te_grid_market_sum < 0 }"):]
        self.assertIn("scope:te_grid_import_host", tail)
        self.assertIn("change_variable = { name = te_grid_import multiply = -1 }", tail)
        # A grid within one market, an idle station and a gone one keep no pass-through.
        clear = _top_level(self.effects, "te_grid_clear_cross_market_effect")
        for name in ("te_grid_import", "te_grid_market_net"):
            self.assertIn(f"remove_variable = {name}", clear)
        for caller in ("te_grid_idle_station_effect", "te_grid_clear_state_effect"):
            self.assertIn("te_grid_clear_cross_market_effect = yes", _top_level(self.effects, caller))

    def test_pass_through_rides_the_grid_power_lines_only(self):
        for name in ("te_grid_upload_power_mult_value", "te_grid_download_mult_value"):
            self.assertIn("add = var:te_grid_import_command", _top_level(self.values, name), name)
        for name in ("te_grid_upload_mult_value", "te_grid_download_supply_mult_value"):
            self.assertNotIn("te_grid_import", _top_level(self.values, name), name)
        apply = _top_level(self.effects, "te_grid_apply_station_modifiers_effect")
        self.assertRegex(apply, r"name = modifier_grid_station_upload\n\s*multiplier = local_var:te_grid_upload_power_mult\b")
        self.assertRegex(apply, r"name = modifier_grid_station_upload_electricity\n\s*multiplier = local_var:te_grid_upload_electricity_mult\b")
        # Every path that applies the modifiers sets the Grid Power out multiplier.
        for caller in ("te_grid_set_station_flow_effect", "te_grid_idle_station_effect"):
            self.assertIn("name = te_grid_upload_power_mult", _top_level(self.effects, caller), caller)

    def test_readbacks_leave_the_pass_through_out(self):
        # A pass-through adds the same to both Grid Power lines, so the difference is
        # the station's own flow.
        self.assertIn("subtract = te_grid_downloaded", _top_level(self.values, "te_grid_own_uploaded"))
        self.assertIn("subtract = te_grid_uploaded", _top_level(self.values, "te_grid_own_downloaded"))
        for name in ("te_grid_local_production_value", "te_grid_local_consumption_value",
                     "te_grid_station_factor_value"):
            body = _top_level(self.values, name)
            self.assertNotRegex(body, r"\bte_grid_(up|down)loaded\b", name)
            self.assertRegex(body, r"\bte_grid_own_(up|down)loaded\b", name)
        verdict = _top_level(self.effects, "te_grid_conservation_verdict_effect")
        self.assertNotRegex(verdict, r"\badd = te_grid_(up|down)loaded\b")

    @staticmethod
    def settle(members):
        """Per market, the net Grid Power its members on the grid move (+ sent),
        and the pass-through the balancing gives a receiving market."""
        nets = {}
        for market, flow in members:
            nets[market] = nets.get(market, 0.0) + flow
        return nets, {m: -n for m, n in nets.items() if n < 0}

    def test_a_spanning_grid_crosses_what_one_market_sends_and_another_receives(self):
        # Market A has the plants; market B's two states have none. The
        # market settlement runs on the flows, once the larger side is scaled.
        states = [(5000, 1000, 0.9, "A"), (800, 1000, 0.9, "A"), (0, 1500, 0.8, "B"), (100, 900, 0.8, "B")]
        _, targets = BalancingTest.solve([(lp, lc, eff) for lp, lc, eff, _ in states])
        targets = BalancingTest.balanced(targets)
        nets, passes = self.settle([(m, t) for (_, _, _, m), t in zip(states, targets)])
        self.assertAlmostEqual(sum(nets.values()), 0, places=6)
        self.assertGreater(nets["A"], 0)
        self.assertEqual(set(passes), {"B"})
        # B sells nothing of its own; with its pass-through it sells half what it buys.
        sold = sum(t for (_, _, _, m), t in zip(states, targets) if m == "B" and t > 0) + passes["B"]
        bought = -sum(t for (_, _, _, m), t in zip(states, targets) if m == "B" and t < 0) + passes["B"]
        self.assertGreaterEqual(sold / bought, 0.5 - 1e-9)


class CableRangeTest(unittest.TestCase):
    """Undersea cables: a built HVDC Undersea Interconnector lays a cable,
    whose method gives a range of one Sea Node, which Smart Grids and Quantum
    Materials lengthen."""

    SGUIS = os.path.join(COMMON, "scripted_guis", "te_grid_sguis.txt")

    def test_range_is_a_script_only_building_type(self):
        body = _code(_top_level(_read(TYPES), "building_grid_undersea_cable_range_add"))
        self.assertRegex(body, r"\bscript_only = yes\b")
        self.assertRegex(body, r"\bdecimals = 0\b")
        self.assertRegex(body, r"\bpercent = no\b")

    def test_the_building_is_the_cable(self):
        # The Undersea Cable boolean marked which station's method laid one; the building does now.
        for path in (TYPES, PMS, TRIGGERS, VALUES, EFFECTS):
            self.assertNotIn("building_grid_undersea_cable_bool", _code(_read(path)), path)

    def test_method_gives_one_and_the_ai_reckons_with_the_same(self):
        hvdc = _code(_top_level(_read(PMS), "pm_grid_hvdc_interconnector"))
        m = re.search(r"\bbuilding_grid_undersea_cable_range_add = (\d+)", _sub(hvdc, "unscaled"))
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), "1")
        ai = re.search(r"(?m)^te_grid_hvdc_method_range = (\d+)", _code(_read(VALUES)))
        self.assertIsNotNone(ai)
        self.assertEqual(ai.group(1), m.group(1))

    def test_a_cable_is_the_cable_and_a_range_on_a_coast_not_the_method(self):
        triggers = _code(_read(TRIGGERS))
        has = _top_level(triggers, "te_grid_has_interconnector")
        self.assertIn("is_coastal = yes", has)
        # A technology's range lengthens a cable; only the cable modifier lays one.
        self.assertIn("te_grid_lays_cable = yes", has)
        self.assertIn("te_grid_cable_range_value >= 1", has)
        self.assertNotIn("has_active_production_method", has)
        # Built: one queued exists at level 0 and lays nothing yet.
        lays = _top_level(triggers, "te_grid_lays_cable")
        self.assertIn("is_building_type = building_grid_hvdc_interconnector", lays)
        self.assertIn("level >= 1", lays)
        self.assertNotIn("has_active_production_method", triggers)
        value = _code(_top_level(_read(VALUES), "te_grid_cable_range_value"))
        self.assertIn("is_building_type = building_grid_hvdc_interconnector", value)
        self.assertIn("add = modifier:building_grid_undersea_cable_range_add", value)

    def test_either_end_reaches(self):
        in_range = _code(_top_level(_read(TRIGGERS), "te_grid_cable_in_range"))
        self.assertIn("var:te_grid_sea_hops <= local_var:te_grid_cable_from_range", in_range)
        self.assertIn("var:te_grid_sea_hops <= te_grid_cable_range_value", in_range)

    def test_expansion_walks_the_sea_to_the_longest_cable_of_the_run(self):
        effects = _code(_read(EFFECTS))
        expand = _top_level(effects, "te_grid_build_region_effect")
        self.assertIn("te_grid_cable_links_effect = yes", expand)
        self.assertNotIn("every_sea_node_adjacent_state", expand)
        links = _top_level(effects, "te_grid_cable_links_effect")
        # Not the station's own range: one whose cable is shorter still joins one whose cable reaches it.
        self.assertIn("name = te_grid_sea_radius value = global_var:te_grid_cable_range_max", links)
        self.assertLess(links.index("te_grid_sea_reach_effect = yes"), links.index("te_grid_sea_reach_clear_effect = yes"))
        for check in ("te_grid_sea_link = { FROM = scope:te_grid_link_from }", "te_grid_cable_in_range = yes",
                      "has_variable = te_grid_member", "te_grid_add_group_effect = yes"):
            self.assertIn(check, links)
        run = _top_level(effects, "te_grid_world_update_effect")
        self.assertIn("set_global_variable = { name = te_grid_cable_range_max value = 0 }", run)
        self.assertIn("set_global_variable = { name = te_grid_cable_range_max value = te_grid_cable_range_value }", run)
        self.assertLess(run.index("te_grid_cable_range_max value = 0"), run.index("while"))
        clear = _top_level(effects, "te_grid_world_clear_effect")
        self.assertIn("remove_global_variable = te_grid_cable_range_max", clear)
        self.assertIn("te_grid_sea_reach_clear_effect = yes", clear)

    def test_the_walk_reads_the_table_and_no_trigger_walks_the_sea(self):
        # The walk reads a table measured offline from the map (test_grid_sea_reach.py
        # holds its shape and distances), so it crosses open ocean no coast touches.
        effects = _code(_read(EFFECTS))
        walk = _top_level(effects, "te_grid_sea_reach_effect")
        self.assertTrue(walk.lstrip().startswith("te_grid_sea_reach_clear_effect = yes"))
        self.assertIn("te_grid_sea_reach_table_effect = yes", walk)
        clear = _top_level(effects, "te_grid_sea_reach_clear_effect")
        self.assertIn("remove_variable = te_grid_sea_hops", clear)
        self.assertIn("clear_global_variable_list = te_grid_sea_reach", clear)
        # No trigger walks the sea by nesting any_sea_node_adjacent_state, which grows as 30^k.
        # The one that looks a single Sea Node out is the AI's site rule for a station.
        triggers = _code(_read(TRIGGERS))
        self.assertEqual(triggers.count("any_sea_node_adjacent_state"), 1)
        near = _top_level(triggers, "te_grid_ai_partner_near")
        self.assertNotIn("any_sea_node_adjacent_state", _sub(near, "any_sea_node_adjacent_state"))
        # What it calls there looks no farther.
        self.assertNotIn("adjacent_state", _top_level(triggers, "te_grid_ai_partner_end"))

    def test_the_ai_reckons_its_reach_with_the_method(self):
        ai = _code(_top_level(_read(EFFECTS), "te_grid_world_update_effect"))
        self.assertIn("name = te_grid_sea_radius value = te_grid_ai_cable_reach_value", ai)
        reach = _code(_top_level(_read(VALUES), "te_grid_ai_cable_reach_value"))
        self.assertIn("te_grid_lays_cable = no", reach)
        self.assertIn("value = te_grid_hvdc_method_range", reach)
        # Technology's share, read from the station: a state without an interconnector has no read of its own.
        self.assertIn("add = te_grid_tech_cable_range_value", reach)
        tech = _code(_top_level(_read(VALUES), "te_grid_tech_cable_range_value"))
        self.assertIn("is_building_type = building_grid_transfer_station", tech)
        self.assertLess(ai.index("te_grid_sea_reach_effect = yes"), ai.index("te_grid_ai_interconnector_wanted = yes"))
        self.assertIn("te_grid_sea_reach_clear_effect = yes", ai)
        wanted = _code(_top_level(_read(TRIGGERS), "te_grid_ai_interconnector_wanted"))
        self.assertIn("variable = te_grid_sea_reach", wanted)
        # The walk grows with range, so a station is judged twice a year, not monthly.
        self.assertIn("NOT = { has_variable = te_grid_ai_hvdc_checked }", ai)
        self.assertIn("set_variable = { name = te_grid_ai_hvdc_checked value = yes days = 180 }", ai)

    def test_the_ai_builds_one_a_month_and_switches_no_method(self):
        ai = _code(_top_level(_read(EFFECTS), "te_grid_world_update_effect"))
        self.assertNotIn("activate_production_method", ai)
        self.assertEqual(ai.count("start_building_construction"), 1)
        self.assertIn("te_grid_state_has_interconnector = no", ai)
        # One a month, none while another is still being built, whatever the government queue
        # (the engine's estimate of it misreads a market game, #2152).
        self.assertIn("name = te_grid_ai_hvdc_queued value = 1", ai)
        self.assertLess(ai.index("local_var:te_grid_ai_hvdc_queued = 0"), ai.index("te_grid_sea_reach_effect = yes"))
        self.assertIn("level < 1", ai)
        self.assertNotIn("construction_queue_government_duration", ai)
        self.assertIn("in_default = no", ai)
        has = _code(_top_level(_read(TRIGGERS), "te_grid_state_has_interconnector"))
        self.assertIn("is_building_type = building_grid_hvdc_interconnector", has)
        self.assertNotIn("level", has)

    def test_cable_links_are_rebuilt_each_run(self):
        effects = _code(_read(EFFECTS))
        run = _top_level(effects, "te_grid_world_update_effect")
        self.assertIn("clear_variable_list = te_grid_cable_links", run)
        self.assertLess(run.index("clear_variable_list = te_grid_cable_links"), run.index("while"))
        self.assertIn("clear_variable_list = te_grid_cable_links", _top_level(effects, "te_grid_clear_state_effect"))
        add = _top_level(effects, "te_grid_cable_links_effect")
        self.assertEqual(add.count("is_target_in_variable_list = { name = te_grid_cable_links"), 2)
        # A cable within one group is not what joins it.
        links = _top_level(effects, "te_grid_cable_links_effect")
        self.assertIn("is_in_same_market_area = scope:te_grid_link_from", links)

    def test_self_check_reads_the_methods_range(self):
        effects = _code(_read(EFFECTS))
        self.assertIn("NOT = { has_global_variable = te_grid_cable_range_checked }", _top_level(effects, "te_grid_world_update_effect"))
        check = _top_level(_read(EFFECTS), "te_grid_world_update_effect")
        self.assertIn("te_grid_lays_cable = yes", check)
        # Net of technology, so Smart Grids can't pass for the method's line.
        self.assertIn("te_grid_chk_method_range_value >= te_grid_hvdc_method_range", check)
        # A run after it is first seen built, so its modifiers have settled.
        self.assertLess(check.index("has_variable = te_grid_chk_cable_seen"), check.index("TE_SELF_CHECK OK"))
        self.assertIn("set_variable = { name = te_grid_chk_cable_seen value = yes days = 45 }", check)
        net = _code(_top_level(_read(VALUES), "te_grid_chk_method_range_value"))
        self.assertIn("value = te_grid_cable_range_value", net)
        self.assertIn("subtract = te_grid_tech_cable_range_value", net)
        self.assertIn("TE_SELF_CHECK OK grid_cable_range", check)
        self.assertIn("TE_SELF_CHECK BROKEN grid_cable_range", check)

    RANGE_TECHS = {"smart_grids": 1, "quantum_materials": 1}

    def test_smart_grids_and_quantum_materials_lengthen_the_cable(self):
        found = {}
        for name in sorted(os.listdir(TECH_DIR)):
            text = _code(_read(os.path.join(TECH_DIR, name)))
            for m in re.finditer(r"(?m)^(\w+) = \{", text):
                body = _block_from(text, m.end())
                r = re.search(r"\bbuilding_grid_undersea_cable_range_add = (\d+)", body)
                if r:
                    found[m.group(1)] = int(r.group(1))
        self.assertEqual(found, self.RANGE_TECHS)

    def test_agreement_reads_the_cables_that_reach_each_other(self):
        effects = _code(_read(EFFECTS))
        run = _top_level(effects, "te_grid_world_update_effect")
        self.assertIn("clear_variable_list = te_grid_cable_reach", run)
        self.assertLess(run.index("clear_variable_list = te_grid_cable_reach"), run.index("while"))
        links = _top_level(effects, "te_grid_cable_links_effect")
        self.assertIn("save_scope_as = te_grid_reach_owner", links)
        # Any other country's cable in range, partner or not: that is what lets the two sign.
        reach_pass = links[links.rindex("every_in_global_list"):]
        self.assertIn("NOT = { owner = scope:te_grid_link_from.owner }", reach_pass)
        self.assertIn("te_grid_cable_in_range = yes", reach_pass)
        self.assertNotIn("te_grid_sea_link", reach_pass)
        add = _top_level(effects, "te_grid_cable_links_effect")
        self.assertEqual(add.count("is_target_in_variable_list = { name = te_grid_cable_reach"), 2)
        article = _code(_top_level(_read(ARTICLE), "grid_interconnection_agreement"))
        self.assertIn("is_target_in_variable_list = { name = te_grid_cable_reach target = scope:other_country }",
                      _sub(article, "possible"))
        self.assertIn("is_target_in_variable_list = { name = te_grid_cable_reach target = scope:te_treaty_partner }",
                      _sub(article, "inherent_accept_score"))

    def test_tile_has_a_sea_cables_row_naming_the_links(self):
        tile = _grid_tile()
        self.assertIn("TE_STATE_GRID_ROW_CABLES_TT", tile)
        self.assertIn("te_grid_cable_count_disp", tile)
        sgui = _code(_top_level(_read(self.SGUIS), "te_grid_cable_links_sgui"))
        self.assertRegex(sgui, r"\bscope = state\b")
        self.assertIn("variable = te_grid_cable_links", _sub(sgui, "every_in_list"))
        loc = _read(os.path.join(LOC_DIR, "te_miscellaneous_l_english.yml"))
        tt = re.search(r"(?m)^ TE_STATE_GRID_ROW_CABLES_TT:0 (.*)$", loc).group(1)
        self.assertIn("GetScriptedGui('te_grid_cable_links_sgui').ExecuteTooltip(GuiScope.SetRoot(State.MakeScope).End)", tt)

    @staticmethod
    def grids(edges, ranges, seed_order):
        """The grids the build makes on a toy sea: `edges` are pairs of states
        sharing a Sea Node, `ranges` each station's range (all have a cable).
        Each member walks out to the run's longest range and joins a station
        within either end's range, as te_grid_cable_links_effect does."""
        nbrs = {}
        for a, b in edges:
            nbrs.setdefault(a, set()).add(b)
            nbrs.setdefault(b, set()).add(a)
        radius = max(ranges.values())

        def hops_from(start):
            hops, layer = {start: 0}, [start]
            for hop in range(1, radius + 1):
                nxt = []
                for s in layer:
                    for n in sorted(nbrs.get(s, ())):
                        if n not in hops:
                            hops[n] = hop
                            nxt.append(n)
                layer = nxt
            return hops

        pending, out = [s for s in seed_order if s in ranges], []
        while pending:
            region, frontier = {pending[0]}, [pending.pop(0)]
            while frontier:
                x = frontier.pop(0)
                for y, d in hops_from(x).items():
                    if y in pending and (d <= ranges[x] or d <= ranges[y]):
                        pending.remove(y)
                        region.add(y)
                        frontier.append(y)
            out.append(frozenset(region))
        return set(out)

    def test_the_grids_do_not_depend_on_the_seed(self):
        # A - c - B - d - C along a coast: A and C two hops from B, four from each other.
        edges = [("A", "c"), ("c", "B"), ("B", "d"), ("d", "C")]
        ranges = {"A": 1, "B": 2, "C": 1}
        first = self.grids(edges, ranges, ["A", "B", "C"])
        self.assertEqual(first, {frozenset("ABC")})
        self.assertEqual(self.grids(edges, ranges, ["C", "A", "B"]), first)
        # With every range 1, as the method alone gives, two hops is too far.
        self.assertEqual(self.grids(edges, {"A": 1, "B": 1, "C": 1}, ["A", "B", "C"]),
                         {frozenset("A"), frozenset("B"), frozenset("C")})


class ThroughputTest(unittest.TestCase):
    """A station's lines move its throughput's share of what they are set to
    (1 plus its building's building_throughput_add read, which carries the
    country's lines, Global Warming's among them). The factor is measured over
    the read, so it holds staffing and shortages only (#1248: every BYZ
    station's factor sat at 0.955 in 2013, 1 less the warming line at 1.81 C),
    and the order is divided by it. A running station's order stays what it
    was: a step earlier in the month is in last week's output already, and a
    first build that measured over the read the last order was set for counted
    it twice (review of #1253)."""

    def setUp(self):
        self.effects = _code(_read(EFFECTS))
        self.values = _code(_read(VALUES))

    @staticmethod
    def model(weekly, staffing=1.0, idle=(), factor=1.0, stored=True, read_based=True, flow=1000.0):
        """What a station moves of its flow each week, by the values' formulas,
        and its factor at the end. weekly[m] is the throughput its lines run at
        in each week of month m (the read at month m's run is weekly[m][0]);
        idle, the months it is ordered nothing; factor, its factor before the
        first run, and stored, whether a read came with it (False: a save from
        before #1248, whose factor carries its throughput). read_based=False is
        the build before: the factor is moved over ordered, and the order the
        flow over it."""
        shares = []
        command = moved = None
        for month, weeks in enumerate(weekly):
            read = max(0.2, 1 + weeks[0]) if read_based else 1.0
            if not stored:
                stored = True
                factor /= read  # te_grid_read_throughput_effect takes it out once
            if command and command >= 10 and moved > 0:
                factor = min(2.0, max(0.2, moved / command / read))
            if month in idle:
                command = 0
                shares += [0.0] * len(weeks)
                continue
            command = flow / factor / read
            for t in weeks:
                moved = command * max(0.0, 1 + t) * staffing
                shares.append(moved / flow)
        return shares, factor

    WARM = -0.025 * 1.81

    def test_a_running_stations_order_is_unchanged_wherever_a_step_lands(self):
        # A -0.25 line (seabed overexploitation) lands in each week of month 2
        # in turn: the station moves what the build before moved, so the step
        # isn't counted twice the month after (1.355 of its flow in the first
        # build when it landed in the second week).
        for week in range(4):
            weekly = [[self.WARM] * 4 for _ in range(5)]
            for w in range(week, 4):
                weekly[2][w] = self.WARM - 0.25
            for m in (3, 4):
                weekly[m] = [self.WARM - 0.25] * 4
            for staffing in (1.0, 0.8):
                new, _ = self.model(weekly, staffing)
                old, _ = self.model(weekly, staffing, read_based=False)
                # From its first measure on (the first month, a new station's
                # first order, now moves its flow at today's throughput).
                for a, b in zip(new[4:], old[4:]):
                    self.assertAlmostEqual(a, b, msg=(week, staffing))
                for share in new[16:]:
                    self.assertAlmostEqual(share, 1.0, msg=(week, staffing))
            new, _ = self.model(weekly)
            self.assertAlmostEqual(new[0], 1.0)

    def test_the_factor_holds_staffing_alone(self):
        _, factor = self.model([[self.WARM] * 4] * 4, staffing=0.8)
        self.assertAlmostEqual(factor, 0.8)
        _, factor = self.model([[self.WARM] * 4] * 4, staffing=0.8, read_based=False)
        self.assertAlmostEqual(factor, 0.8 * (1 + self.WARM))

    def test_a_station_back_from_idle_moves_its_flow_at_todays_throughput(self):
        # Idle in months 1 and 2 while the -0.25 line lands: its kept factor
        # holds staffing alone, so it moves its flow the month it is back. The
        # build before kept a factor with the old throughput in it.
        weekly = [[self.WARM] * 4, [self.WARM] * 4] + [[self.WARM - 0.25] * 4] * 2
        new, _ = self.model(weekly, idle=(1, 2))
        old, _ = self.model(weekly, idle=(1, 2), read_based=False)
        self.assertAlmostEqual(new[12], 1.0)
        self.assertAlmostEqual(old[12], (1 + self.WARM - 0.25) / (1 + self.WARM))

    def test_a_save_from_before_keeps_its_factors_measure(self):
        # Its factor carries the warming line and no read is stored. Taken out
        # once, a factor measured at the first run and one kept through it both
        # move the station's flow.
        weekly = [[self.WARM] * 4] * 3
        for idle in ((), (0,)):
            shares, factor = self.model(weekly, factor=1 + self.WARM, stored=False, idle=idle)
            self.assertAlmostEqual(factor, 1.0, msg=idle)
            for share in shares:
                self.assertIn(round(share, 9), (0.0, 1.0), idle)

    def test_the_balancing_reads_the_throughput_before_the_factor(self):
        balance = _top_level(self.effects, "te_grid_balance_region_effect")
        order = [balance.index(s) for s in (
            "te_grid_read_throughput_effect = yes",
            "te_grid_power_rate_selfcheck_effect = yes",
            "te_grid_throughput_selfcheck_effect = yes",
            "name = te_grid_factor ",
            "te_grid_set_station_flow_effect = yes")]
        self.assertEqual(order, sorted(order))
        read = _top_level(self.effects, "te_grid_read_throughput_effect")
        self.assertIn("is_building_type = building_grid_transfer_station", read)
        self.assertIn("value = prev.modifier:building_throughput_add", read)
        # Stored before the factor reads it, on both branches.
        self.assertEqual(read.count("set_variable = { name = te_grid_throughput value = local_var:te_grid_throughput_now }"), 2)
        # A factor from before #1248 loses its throughput once, after the read is stored.
        first = _sub(read, "else")
        self.assertLess(first.index("name = te_grid_throughput value"),
                        first.index("change_variable = { name = te_grid_factor divide = te_grid_station_throughput_value }"))
        self.assertIn("change_local_variable = { name = te_grid_throughput_step subtract = 10 }", first)
        value = _top_level(self.values, "te_grid_station_throughput_value")
        self.assertIn("add = var:te_grid_throughput", value)
        self.assertIn("min = 0.2", value)
        self.assertEqual(_top_level(self.values, "te_grid_station_factor_value")
                         .count("divide = te_grid_station_throughput_value"), 2)
        for name in ("te_grid_command_value", "te_grid_import_command_value"):
            self.assertIn("divide = te_grid_station_throughput_value", _top_level(self.values, name), name)
        self.assertIn("remove_variable = te_grid_throughput", _top_level(self.effects, "te_grid_clear_state_effect"))

    def test_both_measuring_checks_wait_for_a_steady_read(self):
        # A step after the station's last tick puts last week's output off the read.
        for name in ("te_grid_power_rate_selfcheck_effect", "te_grid_throughput_selfcheck_effect"):
            check = _top_level(self.effects, name)
            lo = float(re.search(r"local_var:te_grid_throughput_step > (-[\d.]+)", check).group(1))
            hi = float(re.search(r"local_var:te_grid_throughput_step < ([\d.]+)", check).group(1))
            self.assertEqual(lo, -hi, name)
            self.assertLessEqual(hi, 0.01, name)
            # No earlier read: the step is -10 or less, outside.
            self.assertFalse(lo < -10 + self.WARM < hi, name)

    def test_the_self_check_tells_a_read_that_cuts_the_lines_from_one_that_does_not(self):
        check = _top_level(self.effects, "te_grid_throughput_selfcheck_effect")
        self.assertIn("TE_SELF_CHECK OK grid_throughput", check)
        self.assertIn("TE_SELF_CHECK BROKEN grid_throughput", check)
        self.assertIn("building_has_goods_shortage = no", check)
        self.assertIn("te_grid_station_staffed_throughout = yes", check)
        self.assertIn("var:te_grid_command >= 100", check)
        gate_lo = float(re.search(r"var:te_grid_throughput <= (-[\d.]+)", check).group(1))
        gate_hi = float(re.search(r"var:te_grid_throughput >= ([\d.]+)", check).group(1))
        self.assertEqual(gate_lo, -gate_hi)
        occupancy = float(re.search(r"occupancy >= ([\d.]+)", check).group(1))
        factor_gate = float(re.search(r"var:te_grid_factor >= ([\d.]+)", check).group(1))
        ok_lo = float(re.search(r"global_var:te_grid_chk_throughput_share >= ([\d.]+)", check).group(1))
        ok_hi = float(re.search(r"global_var:te_grid_chk_throughput_share <= ([\d.]+)", check).group(1))
        share = _top_level(self.values, "te_grid_chk_throughput_share_value")
        self.assertIn("divide = te_grid_station_throughput_value", share)
        self.assertIn("divide = global_var:te_grid_chk_occupancy", share)
        # Read right, the share is last week's staffing over today's occupancy.
        # Full at the last measure (the factor gate) and now (the occupancy
        # gate), last week's staffing lies between the two gates and 1.
        for last_week in (min(occupancy, factor_gate), 1.0):
            for now in (occupancy, 1.0):
                self.assertTrue(ok_lo <= last_week / now <= ok_hi, (last_week, now))
        # Lines that don't feel the read: 1 / (1 + t), at the gate and past it.
        for t in (gate_lo, gate_hi, -0.1, -0.3):
            self.assertFalse(ok_lo <= 1 / (1 + t) <= ok_hi, t)


class ConnectionTest(unittest.TestCase):
    """The Power Grid Connection: the station's method gives its state the
    connection, so its tooltip says the station joins the state to a grid, and
    the balancing reads the same line to decide which stations take part."""

    def test_connection_is_a_script_only_state_boolean(self):
        body = _code(_top_level(_read(TYPES), "state_power_grid_connection_bool"))
        self.assertRegex(body, r"\bboolean = yes\b")
        self.assertRegex(body, r"\bscript_only = yes\b")
        self.assertRegex(body, r"\bcolor = good\b")

    def test_a_disruption_is_its_own_boolean_and_cuts_the_connection(self):
        # A boolean only takes yes, so an outage can't take the connection away: it grants its own line.
        body = _code(_top_level(_read(TYPES), "state_power_grid_disrupted_bool"))
        self.assertRegex(body, r"\bboolean = yes\b")
        self.assertRegex(body, r"\bscript_only = yes\b")
        self.assertRegex(body, r"\bcolor = bad\b")
        connected = _top_level(_code(_read(TRIGGERS)), "te_grid_state_connected")
        self.assertIn("modifier:state_power_grid_disrupted_bool = no", connected)

    def test_the_method_grants_it_unscaled_on_the_state(self):
        # Unscaled, so an empty station keeps its connection as it keeps its order.
        method = _code(_top_level(_read(PMS), "pm_grid_transfer_base"))
        state = _sub(method, "state_modifiers")
        self.assertRegex(_sub(state, "unscaled"), r"\bstate_power_grid_connection_bool = yes\b")
        self.assertNotRegex(_sub(method, "building_modifiers"), r"\bstate_power_grid_connection_bool\b")

    def test_a_station_is_online_when_its_state_is_connected(self):
        triggers = _code(_read(TRIGGERS))
        connected = _top_level(triggers, "te_grid_state_connected")
        self.assertIn("modifier:state_power_grid_connection_bool = yes", connected)
        online = _top_level(triggers, "te_grid_station_online")
        self.assertIn("te_grid_state_connected = yes", online)
        # The station still moves the power, so it must be built as well (read by b:, not a walk of
        # the state's buildings, since the Power Grids tab reads this every frame: 2026-11-24).
        self.assertIn("b:building_grid_transfer_station ?= { level >= 1 }", online)

    def test_its_name_links_the_concept(self):
        loc = {}
        for name in os.listdir(LOC_DIR):
            if name.endswith(".yml"):
                loc.update(re.findall(r'(?m)^ ([\w.]+):\d* "(.*)"\s*$', _read(os.path.join(LOC_DIR, name))))
        self.assertIn("[concept_power_grid]", loc["state_power_grid_connection_bool"])
        self.assertIn("[concept_power_grid]", loc["state_power_grid_connection_bool_desc"])
        self.assertIn("[concept_power_grid]", loc["state_power_grid_disrupted_bool"])

    def test_self_checks_read_the_connection_before_the_run_uses_it(self):
        world = _code(_top_level(_read(EFFECTS), "te_grid_world_update_effect"))
        self.assertLess(world.index("te_grid_connection_selfcheck_effect = yes"),
                        world.index("limit = { te_grid_station_online = yes }"))
        check = _code(_top_level(_read(EFFECTS), "te_grid_connection_selfcheck_effect"))
        for name in ("grid_connection ", "grid_connection_unstaffed "):
            self.assertIn(f"TE_SELF_CHECK OK {name}", check)
            self.assertIn(f"TE_SELF_CHECK BROKEN {name}", check)
        # They judge the connection's own line, at states with no disruption, which would cut it.
        self.assertNotIn("te_grid_state_connected", check)
        self.assertEqual(check.count("limit = { modifier:state_power_grid_connection_bool = yes }"), 2)
        self.assertEqual(check.count("modifier:state_power_grid_disrupted_bool = no"), 2)
        # Judged at a station already built at the last run, so its modifiers have settled,
        # and the empty one at a station with no staff then and now.
        self.assertLess(check.index("has_variable = te_grid_chk_station_seen"), check.index("TE_SELF_CHECK OK"))
        self.assertIn("set_variable = { name = te_grid_chk_station_seen value = yes days = 45 }", check)
        unstaffed = check[check.index("te_grid_connection_unstaffed_checked }"):]
        self.assertLess(unstaffed.index("has_variable = te_grid_chk_unstaffed"),
                        unstaffed.index("TE_SELF_CHECK OK grid_connection_unstaffed"))
        self.assertIn("set_variable = { name = te_grid_chk_unstaffed value = yes days = 45 }", check)


class LocalizationTest(unittest.TestCase):
    def test_every_new_key_is_localized(self):
        keys = set()
        for name in os.listdir(LOC_DIR):
            if name.endswith(".yml"):
                keys |= set(re.findall(r"(?m)^ ([\w.]+):\d* ", _read(os.path.join(LOC_DIR, name))))
        for key in ("grid_power", "building_grid_transfer_station", "building_grid_transfer_station_desc",
                    "pmg_grid_transfer_station", "pm_grid_transfer_base",
                    "modifier_grid_station_upload", "modifier_grid_station_download",
                    "modifier_grid_station_upload_electricity", "modifier_grid_station_download_electricity",
                    "te_grid_station_adjacent_tt", "concept_power_grid", "concept_power_grid_desc",
                    "country_grid_transmission_efficiency_add", "pmg_grid_interconnector",
                    "pm_grid_hvdc_interconnector", "pm_grid_hvdc_interconnector_desc",
                    "building_grid_hvdc_interconnector", "building_grid_hvdc_interconnector_desc",
                    "te_grid_hvdc_needs_station_tt", "state_building_grid_hvdc_interconnector_max_level_add",
                    "grid_interconnection_agreement", "grid_interconnection_agreement_desc",
                    "grid_interconnection_agreement_effects_desc", "grid_interconnection_agreement_article_short_desc",
                    "treaty_name_grid_interconnection_treaty", "treaty_name_country_adj_country_adj_power_pool",
                    "TE_STATE_GRID_STATUS", "TE_STATE_GRID_TT", "AI_GRID_STATIONS_MEET",
                    "TE_STATE_GRID_ROW_MARKET", "TE_STATE_GRID_ROW_MARKET_TT", "TE_STATE_GRID_ROW_PASS",
                    "TE_STATE_GRID_ROW_PASS_TT", "te_grid_market_exports", "te_grid_market_imports",
                    "te_grid_market_send_more", "te_grid_market_receive_more",
                    "building_grid_undersea_cable_range_add", "building_grid_undersea_cable_range_add_desc",
                    "TE_STATE_GRID_ROW_CABLES", "TE_STATE_GRID_ROW_CABLES_TT", "te_grid_cable_link_line",
                    "te_grid_cables_intro", "te_grid_cables_none",
                    "state_power_grid_connection_bool", "state_power_grid_connection_bool_desc",
                    "state_power_grid_disrupted_bool", "state_power_grid_disrupted_bool_desc"):
            self.assertIn(key, keys)



PRINCIPLES = os.path.join(COMMON, "power_bloc_principles", "extra_power_bloc_principles.txt")
PB_TYPES = os.path.join(COMMON, "modifier_type_definitions", "power_bloc_extra_modifier_types.txt")
# The four principles whose bloc joins its members' grids (owner, 2026-11-14:
# tiers IV and V of Market Unification and Internal Trade).
GRID_PRINCIPLES = ("principle_market_unification_4", "principle_market_unification_5",
                   "principle_internal_trade_4", "principle_internal_trade_5")
GIA = "grid_interconnection_agreement"


class _GridWorld:
    """Countries, power blocs (members and principles), treaties (two parties
    and their articles) and wars, and the country variable lists script writes."""

    def __init__(self, countries, blocs=(), treaties=(), wars=(), meets=()):
        self.countries = list(countries)
        self.blocs = {name: (set(members), set(principles)) for name, members, principles in blocs}
        self.treaties = [(a, b, set(articles)) for a, b, articles in treaties]
        self.wars = {frozenset(pair) for pair in wars}
        # pairs whose stations meet across a border or a sea (the article's any_scope_state)
        self.meets = {frozenset(pair) for pair in meets}
        self.lists = {}

    def bloc_of(self, country):
        return next((name for name, (members, _) in self.blocs.items() if country in members), None)

    def partners(self, country):
        return list(self.lists.get((country, "te_grid_partners"), []))


class _GridScript:
    """Runs the grid partner refresh and the tab's partner counts over a
    _GridWorld, from the script's own parsed text: the subset of triggers,
    effects and script values they use, and nothing else (an unknown key fails)."""

    def __init__(self, world):
        from je_multiplier_scope_audit import parse_text
        self.w, self.saved = world, {}
        self.effects = {n.key: n for n in parse_text(_read(EFFECTS), "effects")[0] if n.children}
        self.triggers = {n.key: n for n in parse_text(_read(TRIGGERS), "triggers")[0] if n.children}
        self.values = {n.key: n for n in parse_text(_read(VALUES), "values")[0] if n.children}

    @staticmethod
    def child(node, key):
        return next(c for c in node.children if c.key == key)

    def ref(self, token, this, root):
        if token == "this":
            return this
        if token == "root":
            return root
        if token.startswith("scope:"):
            return self.saved[token[len("scope:"):]]
        raise KeyError(token)

    def treaties_of(self, country):
        return [i for i, (a, b, _) in enumerate(self.w.treaties) if country in (a, b)]

    def holds(self, nodes, this, root):
        return all(self.one(n, this, root) for n in nodes if n.key != "limit")

    def one(self, n, this, root):
        k, v = n.key, n.value
        if k == "AND":
            return self.holds(n.children, this, root)
        if k == "OR":
            return any(self.one(c, this, root) for c in n.children)
        if k in ("NOT", "NAND"):
            return not self.holds(n.children, this, root)
        if k == "is_in_power_bloc":
            return (self.w.bloc_of(this[1]) is not None) == (v == "yes")
        if k == "power_bloc":
            bloc = self.w.bloc_of(this[1])
            return bloc is not None and self.holds(n.children, ("bloc", bloc), root)
        if k == "has_principle":
            return v.split(":", 1)[1] in self.w.blocs[this[1]][1]
        if k == "this":
            return this == self.ref(v, this, root)
        if k == "has_war_with":
            return frozenset((this[1], self.ref(v, this, root)[1])) in self.w.wars
        if k == "is_target_in_variable_list":
            target = self.ref(self.child(n, "target").value, this, root)
            return target[1] in self.w.lists.get((this[1], self.child(n, "name").value), [])
        if k == "first_country":
            return self.w.treaties[this[1]][0] == self.ref(v, this, root)[1]
        if k == "binds":
            return self.ref(v, this, root)[1] in self.w.treaties[this[1]][:2]
        if k == "any_scope_treaty":
            return any(self.holds(n.children, ("treaty", i), root) for i in self.treaties_of(this[1]))
        if k == "any_scope_article":
            return any(self.holds(n.children, ("article", a), root) for a in self.w.treaties[this[1]][2])
        if k == "has_type":
            return this[1] == v
        if k == "any_power_bloc_member":
            return any(self.holds(n.children, ("country", m), root) for m in sorted(self.w.blocs[this[1]][0]))
        if k == "save_temporary_scope_as":
            self.saved[v] = this
            return True
        if k == "root":
            if not n.children:
                return root == self.ref(v, this, root)
            return self.holds(n.children, root, root)
        if k == "is_in_same_power_bloc":
            bloc = self.w.bloc_of(this[1])
            return bloc is not None and bloc == self.w.bloc_of(self.ref(v, this, root)[1])
        if k == "has_attitude":
            return False  # no attitudes in a test world
        if k == "any_scope_state":
            # Only the article reads it, for stations meeting the partner's (te_grid_ai_* aren't run here).
            return frozenset((this[1], self.saved["te_treaty_partner"][1])) in self.w.meets
        if k in self.triggers and v in ("yes", "no"):
            return self.holds(self.triggers[k].children, this, root) == (v == "yes")
        raise KeyError(f"the test interpreter does not know the trigger {k}")

    def limit(self, n, this, root):
        lim = next((c for c in n.children if c.key == "limit"), None)
        return lim is None or self.holds(lim.children, this, root)

    def run(self, nodes, this, root):
        last_if = None
        for n in nodes:
            k, v = n.key, n.value
            if k == "limit":
                continue
            if k == "clear_variable_list":
                self.w.lists.pop((this[1], v), None)
            elif k == "save_scope_as":
                self.saved[v] = this
            elif k == "add_to_variable_list":
                target = self.ref(self.child(n, "target").value, this, root)
                self.w.lists.setdefault((this[1], self.child(n, "name").value), []).append(target[1])
            elif k in ("if", "else_if", "else"):
                if k == "if" or not last_if:
                    last_if = k == "else" or self.limit(n, this, root)
                    if last_if:
                        self.run(n.children, this, root)
                continue
            elif k == "every_scope_treaty":
                for i in self.treaties_of(this[1]):
                    if self.limit(n, ("treaty", i), root):
                        self.run(n.children, ("treaty", i), root)
            elif k in ("first_country", "second_country"):
                self.run(n.children, ("country", self.w.treaties[this[1]][k == "second_country"]), root)
            elif k.startswith("scope:"):
                self.run(n.children, self.saved[k[len("scope:"):]], root)
            elif k == "power_bloc":
                bloc = self.w.bloc_of(this[1])
                if bloc is not None:
                    self.run(n.children, ("bloc", bloc), root)
            elif k == "every_power_bloc_member":
                for m in sorted(self.w.blocs[this[1]][0]):
                    if self.limit(n, ("country", m), root):
                        self.run(n.children, ("country", m), root)
            elif k == "te_grid_bloc_link_selfcheck_effect":
                pass  # a once-a-game log line (BlocPartnerTest.test_the_self_check reads it)
            else:
                raise KeyError(f"the test interpreter does not know the effect {k}")
            last_if = None

    def refresh(self, country):
        self.saved = {}
        node = self.effects["te_grid_refresh_partners_effect"]
        self.run(node.children, ("country", country), ("country", country))

    def accept_score(self, ai, other):
        """The article's inherent_accept_score as the AI country `ai` weighs it with `other`
        (first_country the AI, second_country the other), with no attitudes."""
        from je_multiplier_scope_audit import parse_text
        article = next(n for n in parse_text(_read(ARTICLE), "article")[0] if n.key == GIA)
        score = self.child(self.child(article, "ai"), "inherent_accept_score")
        self.saved = {"first_country": ("country", ai), "second_country": ("country", other)}
        return self.val(score.children, ("country", ai), ("country", ai), 0)

    def value(self, name, country):
        """A tab value as the GUI reads it: ROOT and THIS the shown country."""
        self.saved = {}
        return self.val(self.values[name].children, ("country", country), ("country", country), 0)

    def number(self, token, this, root):
        if token in self.values:
            return self.val(self.values[token].children, this, root, 0)
        return float(token)

    def val(self, nodes, this, root, total):
        last_if = None
        for n in nodes:
            k, v = n.key, n.value
            if k == "limit":
                continue
            if k in ("if", "else"):
                if k == "if" or not last_if:
                    last_if = k == "else" or self.limit(n, this, root)
                    if last_if:
                        total = self.val(n.children, this, root, total)
                continue
            last_if = None
            if k == "value":
                total = self.number(v, this, root)
            elif k == "add" and n.children:
                total += self.number(self.child(n, "value").value, this, root)
            elif k == "add":
                total += self.number(v, this, root)
            elif k.startswith("scope:"):
                self.holds(n.children, self.saved[k[len("scope:"):]], root)
            elif k == "power_bloc":
                bloc = self.w.bloc_of(this[1])
                if bloc is not None:
                    total = self.val(n.children, ("bloc", bloc), root, total)
            elif k == "every_power_bloc_member":
                for m in sorted(self.w.blocs[this[1]][0]):
                    if self.limit(n, ("country", m), root):
                        total = self.val(n.children, ("country", m), root, total)
            elif k == "every_scope_treaty":
                for i in self.treaties_of(this[1]):
                    if self.limit(n, ("treaty", i), root):
                        total = self.val(n.children, ("treaty", i), root, total)
            else:
                raise KeyError(f"the test interpreter does not know the value step {k}")
        return total


class BlocPartnerTest(unittest.TestCase):
    """Since 2026-11-14 two members of a power bloc that holds Market
    Unification IV or V or Internal Trade IV or V are grid partners as if they
    held a Grid Interconnection Agreement: te_grid_refresh_partners_effect lists
    them in te_grid_partners, which every link reads, and the tab counts them as
    bloc partners, apart from the treaties."""

    def bloc_world(self, principles=(), members=("FRA", "GER", "ITA"), wars=(), treaties=(("FRA", "SPA", (GIA,)),)):
        return _GridWorld(("FRA", "GER", "ITA", "SPA", "POR"),
                          blocs=[("bloc", members, principles)] if members else [],
                          treaties=treaties, wars=wars)

    def refreshed(self, world):
        script = _GridScript(world)
        for c in world.countries:
            script.refresh(c)
        return script

    def assert_mutual(self, world):
        for a in world.countries:
            for b in world.partners(a):
                self.assertIn(a, world.partners(b), f"{b} lists no {a}")
            self.assertEqual(len(world.partners(a)), len(set(world.partners(a))), f"{a} lists a partner twice")

    def test_the_trigger_names_the_four_tiers_through_has_principle(self):
        trigger = _code(_top_level(_read(TRIGGERS), "te_grid_bloc_links_grids"))
        self.assertIn("is_in_power_bloc = yes", trigger)
        # Read through power_bloc ?= { }, safe for a country in no bloc.
        m = re.search(r"\bpower_bloc \?= \{", trigger)
        self.assertIsNotNone(m, "read through power_bloc ?= { }")
        bloc = _block_from(trigger, m.end())
        self.assertEqual(sorted(re.findall(r"has_principle = principle:(\w+)", bloc)), sorted(GRID_PRINCIPLES))
        # Not through the marker: a script-only power bloc bool read from country scope is unverified.
        self.assertNotIn("modifier:", trigger)

    def test_without_the_principle_only_treaties(self):
        for principles in ((), ("principle_market_unification_3",), ("principle_internal_trade_3",),
                           ("principle_construction_4",)):
            with self.subTest(principles=principles):
                world = self.bloc_world(principles)
                self.refreshed(world)
                self.assertEqual(world.partners("FRA"), ["SPA"])
                self.assertEqual(world.partners("GER"), [])
                self.assert_mutual(world)

    def test_each_principle_joins_every_member(self):
        for principle in GRID_PRINCIPLES:
            with self.subTest(principle=principle):
                world = self.bloc_world((principle,))
                self.refreshed(world)
                self.assertEqual(sorted(world.partners("FRA")), ["GER", "ITA", "SPA"])
                self.assertEqual(sorted(world.partners("GER")), ["FRA", "ITA"])
                self.assertEqual(sorted(world.partners("ITA")), ["FRA", "GER"])
                # Outside the bloc, nothing changes.
                self.assertEqual(world.partners("SPA"), ["FRA"])
                self.assertEqual(world.partners("POR"), [])
                self.assert_mutual(world)

    def test_a_member_with_an_agreement_is_listed_once(self):
        world = self.bloc_world(("principle_internal_trade_5",), treaties=(("FRA", "GER", (GIA,)),))
        self.refreshed(world)
        self.assertEqual(sorted(world.partners("FRA")), ["GER", "ITA"])
        self.assert_mutual(world)

    def test_a_member_at_war_is_no_partner(self):
        world = self.bloc_world(("principle_market_unification_4",), wars=(("FRA", "ITA"),))
        self.refreshed(world)
        self.assertNotIn("ITA", world.partners("FRA"))
        self.assertNotIn("FRA", world.partners("ITA"))
        self.assertEqual(world.partners("ITA"), ["GER"])
        self.assert_mutual(world)

    def test_leaving_the_bloc_losing_the_principle_or_dissolving_leaves_nothing_stale(self):
        world = self.bloc_world(("principle_market_unification_5",))
        script = self.refreshed(world)
        self.assertIn("GER", world.partners("FRA"))
        for change in ("GER leaves", "principle dropped", "bloc dissolved"):
            with self.subTest(change=change):
                world = self.bloc_world(("principle_market_unification_5",))
                script = self.refreshed(world)
                if change == "GER leaves":
                    world.blocs["bloc"][0].discard("GER")
                elif change == "principle dropped":
                    world.blocs["bloc"][1].clear()
                    world.blocs["bloc"][1].add("principle_market_unification_3")
                else:
                    world.blocs.clear()
                # The next run's country pass refreshes every country with a station before any
                # grid is built, starting from last month's lists.
                for c in world.countries:
                    script.refresh(c)
                self.assertNotIn("GER", world.partners("FRA"))
                self.assertEqual(world.partners("GER"), [])
                # A country whose only partners were bloc partners keeps none.
                self.assertEqual(world.partners("GER"), [])
                self.assertIn("SPA", world.partners("FRA"))
                self.assert_mutual(world)

    def test_the_run_refreshes_every_station_holder_before_it_builds(self):
        run = _top_level(_code(_read(EFFECTS)), "te_grid_world_update_effect")
        countries = _sub(run, "every_country")
        # The filter asks for a station or a station's figures, never a treaty, so a country whose
        # only partners are bloc partners is refreshed like any other.
        self.assertNotIn("treaty", _sub(countries, "limit"))
        self.assertNotIn("power_bloc", _sub(countries, "limit"))
        self.assertIn("te_grid_refresh_partners_effect = yes", countries)
        self.assertLess(run.index("te_grid_refresh_partners_effect = yes"), run.index("te_grid_build_region_effect = yes"))
        refresh = _code(_top_level(_read(EFFECTS), "te_grid_refresh_partners_effect"))
        self.assertTrue(refresh.lstrip().startswith("clear_variable_list = te_grid_partners"))
        # The AI's station and cable passes read the same list, refreshed the same way.
        self.assertIn("te_grid_refresh_partners_effect = yes", _top_level(_code(_read(EFFECTS)), "te_grid_ai_build_effect"))

    def test_the_tab_counts_bloc_partners_apart_from_treaties(self):
        cases = [((), [], 1, 0), (("principle_internal_trade_4",), [], 1, 2),
                 (("principle_market_unification_5",), [("FRA", "GER", (GIA,))], 2, 1),
                 (("principle_market_unification_4",), [("FRA", "GER", ("customs_union",))], 1, 2)]
        for principles, extra, treaties, bloc in cases:
            with self.subTest(principles=principles, extra=extra):
                world = self.bloc_world(principles, treaties=[("FRA", "SPA", (GIA,))] + extra)
                script = self.refreshed(world)
                self.assertEqual(script.value("te_grid_tab_partners_disp", "FRA"), treaties)
                self.assertEqual(script.value("te_grid_tab_bloc_partners_disp", "FRA"), bloc)
                # The two add up to the partners the links read.
                self.assertEqual(script.value("te_grid_tab_partners_disp", "FRA")
                                 + script.value("te_grid_tab_bloc_partners_disp", "FRA"), len(world.partners("FRA")))
        world = self.bloc_world(("principle_internal_trade_4",), wars=(("FRA", "GER"),))
        script = self.refreshed(world)
        self.assertEqual(script.value("te_grid_tab_bloc_partners_disp", "FRA"), 1)
        self.assertEqual(script.value("te_grid_tab_partners_disp", "FRA")
                         + script.value("te_grid_tab_bloc_partners_disp", "FRA"), len(world.partners("FRA")))
        # Outside a bloc the count is 0, and the tab never reads the bloc's name there.
        self.assertEqual(script.value("te_grid_tab_bloc_partners_disp", "SPA"), 0)

    def test_the_overview_shows_bloc_partners_as_such(self):
        gui = _read(os.path.join(REPO, "gui", "te_grid_widgets.gui"))
        overview = gui[gui.index("type te_grid_overview_panel"):gui.index("type te_grid_mix_row")]
        line = overview[overview.index("te_grid_ov_bloc_tt") - 600:]
        self.assertIn("visible = \"[GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue('te_grid_tab_bloc_partners_disp'), "
                      "'(CFixedPoint)0' )]\"", line)
        self.assertIn("'(CFixedPoint)0' ), 'te_grid_ov_bloc', 'te_grid_ov_bloc_none' )", line)
        loc = _read(os.path.join(LOC_DIR, "te_miscellaneous_l_english.yml"))
        bloc = re.search(r"(?m)^ te_grid_ov_bloc:0 (.*)$", loc).group(1)
        self.assertIn("te_grid_tab_bloc_partners_disp", bloc)
        self.assertIn("Country.GetPowerBloc.GetName", bloc)
        # The Agreements box counts treaties only.
        word = re.search(r"(?m)^ te_grid_ov_agreements_word:0 (.*)$", loc).group(1)
        self.assertIn("te_grid_tab_partners_disp", word)
        self.assertNotIn("bloc", word)
        # The fallback is never shown (the line is hidden), but reads no bloc.
        self.assertNotIn("GetPowerBloc", re.search(r"(?m)^ te_grid_ov_bloc_none:0 (.*)$", loc).group(1))

    def test_every_tier_carries_the_marker_and_nothing_else_does(self):
        principles = _code(_read(PRINCIPLES))
        for name in GRID_PRINCIPLES:
            with self.subTest(principle=name):
                block = _sub(_top_level(principles, name), "power_bloc_modifier")
                self.assertIn("power_bloc_grid_interconnection_bool = yes", block)
        self.assertEqual(principles.count("power_bloc_grid_interconnection_bool"), len(GRID_PRINCIPLES))
        # Market Unification's tiers keep the customs union they carried.
        for name in GRID_PRINCIPLES[:2]:
            self.assertIn("power_bloc_customs_union_bool = yes", _sub(_top_level(principles, name), "power_bloc_modifier"))
        marker = _code(_top_level(_read(PB_TYPES), "power_bloc_grid_interconnection_bool"))
        for line in ("boolean = yes", "script_only = yes"):
            self.assertIn(line, marker)
        keys = set()
        for name in os.listdir(LOC_DIR):
            if name.endswith(".yml"):
                keys |= set(re.findall(r"(?m)^ ([\w.]+):\d* ", _read(os.path.join(LOC_DIR, name))))
        for key in ("power_bloc_grid_interconnection_bool", "power_bloc_grid_interconnection_bool_desc",
                    "AI_GRID_LINKED_BY_BLOC", "te_grid_ov_bloc", "te_grid_ov_bloc_none", "te_grid_ov_bloc_tt"):
            self.assertIn(key, keys)

    def test_the_ai_wants_a_redundant_agreement_less(self):
        article = _code(_top_level(_read(ARTICLE), "grid_interconnection_agreement"))
        score = _sub(article, "inherent_accept_score")
        at = score.index('desc = "AI_GRID_LINKED_BY_BLOC"')
        branch = score[score.rindex("if = {", 0, at):]
        limit = _sub(branch, "limit")
        self.assertIn("is_in_same_power_bloc = scope:te_treaty_partner", limit)
        self.assertIn("te_grid_bloc_links_grids = yes", limit)
        self.assertRegex(branch, r'desc = "AI_GRID_LINKED_BY_BLOC"\s*value = -\d+')
        # It is still offered: possible doesn't read the bloc.
        self.assertNotIn("power_bloc", _sub(article, "possible"))
        self.assertNotIn("te_grid_bloc_links_grids", _sub(article, "possible"))

    def test_the_ais_score_for_an_agreement(self):
        """Between two members of a bloc that joins grids the AI weighs the agreement as between
        two countries whose grids don't meet, whether their stations meet or not; elsewhere as
        before this change (the review of 2026-11-14: a flat -40 left members whose stations
        don't meet at -40, against 0 before)."""
        def score(principles, same_bloc, meet):
            members = ("FRA", "GER") if same_bloc else ("FRA", "ITA")
            world = _GridWorld(("FRA", "GER", "ITA"), blocs=[("bloc", members, principles)],
                               meets=[("FRA", "GER")] if meet else ())
            return _GridScript(world).accept_score("FRA", "GER")

        strangers_apart = score((), False, False)
        self.assertEqual(strangers_apart, -10)
        self.assertEqual(score((), False, True), 20)        # strangers whose stations meet: +30
        self.assertEqual(score((), True, False), 0)         # same bloc, no principle: +10
        self.assertEqual(score((), True, True), 30)
        for principle in GRID_PRINCIPLES:
            for meet in (False, True):
                with self.subTest(principle=principle, meet=meet):
                    self.assertEqual(score((principle,), True, meet), strangers_apart)
        # A bloc that holds one of them but the partner outside it: as strangers.
        self.assertEqual(score((GRID_PRINCIPLES[0],), False, True), 20)
        loc = _read(os.path.join(LOC_DIR, "te_miscellaneous_l_english.yml"))
        line = re.search(r'(?m)^ AI_GRID_LINKED_BY_BLOC:0 "(.*)"$', loc).group(1)
        # True whether the stations meet yet or not.
        self.assertNotIn("joined", line)
        self.assertIn("wherever they meet", line)

    def test_the_self_check(self):
        check = _code(_top_level(_read(EFFECTS), "te_grid_bloc_link_selfcheck_effect"))
        outer = _sub(check, "limit")
        self.assertIn("NOT = { has_global_variable = te_grid_bloc_link_checked }", outer)
        # Either read opens it, so a has_principle that misses the tiers is caught by the marker.
        self.assertIn("te_grid_bloc_links_grids = yes", _sub(outer, "OR"))
        self.assertIn("modifier:power_bloc_grid_interconnection_bool = yes", _sub(outer, "OR"))
        # A bloc of one, or of members all at war with it, is no test.
        self.assertIn("NOT = { this = scope:te_grid_partners_of }", _sub(outer, "any_power_bloc_member"))
        # Judged a month after it is first seen, not the day a principle lands, and only while
        # has_principle reads as it did then, so a principle dropped the day of a refresh (its
        # marker lagging: principle=0 beside marker=1) is seen afresh, not judged BROKEN.
        at = check.index("has_variable = te_grid_chk_bloc_seen")
        judge = _block_from(check, check.rindex("limit = {", 0, at) + len("limit = "))
        self.assertIn("var:te_grid_chk_bloc_seen < te_history_month_index", judge)
        same = re.sub(r"\s+", " ", _sub(judge, "OR"))
        self.assertIn("AND = { var:te_grid_chk_bloc_seen_principle = 1 te_grid_bloc_links_grids = yes }", same)
        self.assertIn("AND = { var:te_grid_chk_bloc_seen_principle = 0 te_grid_bloc_links_grids = no }", same)
        # Anything else (first sight, or a changed read) records the read and waits again.
        again = re.sub(r"\s+", " ", _block_from(check, check.rindex("else = {") + len("else = ")))
        self.assertIn("set_variable = { name = te_grid_chk_bloc_seen value = te_history_month_index }", again)
        self.assertIn("set_variable = { name = te_grid_chk_bloc_seen_principle value = 0 }", again)
        self.assertIn("limit = { te_grid_bloc_links_grids = yes } set_variable = { name = te_grid_chk_bloc_seen_principle "
                      "value = 1 }", again)
        self.assertIn("set_global_variable = te_grid_bloc_link_checked", check)
        for name in ("principle", "marker", "members", "listed"):
            self.assertIn(f"te_grid_chk_bloc_{name}_g = {{ value = global_var:te_grid_chk_bloc_{name} }}", _read(VALUES))
        self.assertIn("te_grid_bloc_link_selfcheck_effect = yes", _top_level(_code(_read(EFFECTS)), "te_grid_refresh_partners_effect"))


class RecordTest(unittest.TestCase):
    """The grid's record, for the Power Grids tab: a grid lasts one run, so its hub carries its
    figures and each country lists its grids and stations until the next run clears them."""

    # The grid's generation by source (2026-11-14), the sums of its members' splits.
    MIX_SOURCES = ("coal", "oil", "hydro", "nuclear", "renewable", "fusion", "space_solar")
    REC_VARS = ("te_grid_rec_supply", "te_grid_rec_demand", "te_grid_rec_price", "te_grid_rec_sent",
                "te_grid_rec_delivered", "te_grid_rec_balance", "te_grid_rec_countries", "te_grid_rec_markets") + tuple(
                    f"te_grid_rec_mix_{src}" for src in MIX_SOURCES + ("total",))

    def setUp(self):
        self.effects = _code(_read(EFFECTS))
        self.run_block = _top_level(self.effects, "te_grid_world_update_effect")

    def test_the_run_clears_last_months_record_before_it_lists_anything(self):
        self.assertEqual(self.run_block.count("te_grid_record_clear_effect = yes"), 1)
        self.assertLess(self.run_block.index("te_grid_record_clear_effect = yes"), self.run_block.index("every_country"))
        # Never at the run's end, which would leave the tab nothing to read.
        self.assertNotIn("te_grid_record_clear_effect", _top_level(self.effects, "te_grid_world_clear_effect"))
        clear = _top_level(self.effects, "te_grid_record_clear_effect")
        # Each list is walked, its entries cleared, and only then emptied; a dead entry is skipped.
        for name, inner in (("te_grid_record_hubs", ("te_grid_clear_record_effect = yes",)),
                            ("te_grid_record_countries", ("clear_variable_list = te_grid_hubs",
                                                          "clear_variable_list = te_grid_stations"))):
            walk = clear.index(f"variable = {name}")
            loop = _block_from(clear, clear.rindex("{", 0, walk) + 1)
            self.assertIn("limit = { exists = this }", loop)
            for line in inner:
                self.assertIn(line, loop)
            self.assertLess(walk, clear.index(f"clear_global_variable_list = {name}"))

    def test_the_dispatch_runs_while_a_station_left_its_figures(self):
        # Else the run after the world's last station is demolished never comes, and the record stays.
        dispatch = _top_level(_code(_read(ON_ACTIONS)), "te_grid_world_dispatch")
        countries = _sub(self.run_block, "every_country")
        for block in (dispatch, countries):
            states = _sub(block, "any_scope_state")
            self.assertIn("has_building = building_grid_transfer_station", states)
            self.assertIn("has_variable = te_grid_flow", states)

    def test_every_country_with_a_station_is_cleared_next_run(self):
        countries = _sub(self.run_block, "every_country")
        self.assertIn("add_to_global_variable_list = { name = te_grid_record_countries target = this }", countries)

    def test_the_record_follows_the_orders(self):
        balance = _top_level(self.effects, "te_grid_balance_region_effect")
        self.assertLess(balance.index("te_grid_set_station_flow_effect = yes"), balance.index("te_grid_record_effect = yes"))
        self.assertLess(balance.index("te_grid_cross_market_effect = yes"), balance.index("te_grid_record_effect = yes"))

    def test_every_figure_written_on_the_hub_is_cleared(self):
        record = _top_level(self.effects, "te_grid_record_effect")
        written = dict(re.findall(r"set_variable = \{ name = (te_grid_rec_\w+) value = ([\w:]+) \}", record))
        self.assertEqual(written, {
            "te_grid_rec_supply": "local_var:te_grid_sum_production",
            "te_grid_rec_demand": "local_var:te_grid_sum_consumption",
            "te_grid_rec_price": "global_var:te_grid_price",
            "te_grid_rec_sent": "local_var:te_grid_rec_sent",
            "te_grid_rec_delivered": "local_var:te_grid_rec_delivered",
            "te_grid_rec_balance": "local_var:te_grid_rec_balance",
            "te_grid_rec_countries": "local_var:te_grid_rec_countries",
            "te_grid_rec_markets": "local_var:te_grid_rec_markets",
            **{f"te_grid_rec_mix_{src}": f"local_var:te_grid_rec_mix_{src}" for src in self.MIX_SOURCES + ("total",)}})
        # On the hub, every one, and the hub (not ROOT, the country) is what the next run clears.
        hub_blocks = [_block_from(record, m.end()) for m in re.finditer(r"scope:te_grid_hub_state = \{", record)]
        self.assertEqual(sum(b.count("set_variable = { name = te_grid_rec_") for b in hub_blocks), len(self.REC_VARS))
        self.assertTrue(any("add_to_global_variable_list = { name = te_grid_record_hubs target = this }" in b
                            for b in hub_blocks))
        cleared = set(re.findall(r"remove_variable = (te_grid_rec_\w+)", _top_level(self.effects, "te_grid_clear_record_effect")))
        self.assertEqual(cleared, set(self.REC_VARS))
        self.assertIn("clear_variable_list = te_grid_rec_capitals", _top_level(self.effects, "te_grid_clear_record_effect"))

    def test_each_owner_lists_the_grid_once_and_every_member(self):
        record = _top_level(self.effects, "te_grid_record_effect")
        owner = _sub(record, "owner")
        self.assertIn("NOT = { is_target_in_variable_list = { name = te_grid_hubs target = scope:te_grid_hub_state } }", owner)
        once = _sub(owner, "if")
        self.assertIn("add_to_variable_list = { name = te_grid_hubs target = scope:te_grid_hub_state }", once)
        # The stations are listed at the run's end, in the tab's order (te_grid_order_stations_effect).
        self.assertNotIn("te_grid_stations", record)
        self.assertIn("change_local_variable = { name = te_grid_rec_countries add = 1 }", once)
        # A country with no capital lists no flag (an empty target would fail the add).
        self.assertIn("exists = capital", once)
        self.assertIn("name = te_grid_rec_capitals target = scope:te_grid_rec_capital", once)

    def test_flows_are_the_tiles(self):
        record = _top_level(self.effects, "te_grid_record_effect")
        self.assertEqual(record.count("add = te_grid_electricity_moved_disp"), 2)
        # A sender's flow is positive (te_grid_mode_disp), a receiver's negative.
        self.assertRegex(record, r"limit = \{ var:te_grid_flow > 0 \}\s*change_local_variable = \{ name = te_grid_rec_sent ")
        self.assertRegex(record, r"limit = \{ var:te_grid_flow < 0 \}\s*change_local_variable = \{ name = te_grid_rec_delivered ")

    def test_markets_are_counted_once_each(self):
        cross = _top_level(self.effects, "te_grid_cross_market_effect")
        self.assertIn("set_local_variable = { name = te_grid_rec_markets value = 1 }", cross)
        spanning = cross[cross.index("if = {"):]
        self.assertIn("set_local_variable = { name = te_grid_rec_markets value = 0 }", spanning)
        settle = _top_level(self.effects, "te_grid_settle_market_effect")
        self.assertEqual(settle.count("change_local_variable = { name = te_grid_rec_markets add = 1 }"), 1)

    def test_the_stations_are_listed_in_the_tabs_order(self):
        """After the last grid, each country's built stations in the order the Power Grids tab's
        Stations table shows them, its first ten on view (2026-11-24): on no grid; then on a grid
        and moving nothing or short of staff, the largest flow first; then the rest, the same."""
        after = self.run_block[self.run_block.index("te_grid_close_region_effect = yes"):]
        self.assertIn("variable = te_grid_record_countries", after)
        self.assertIn("te_grid_order_stations_effect = yes", after)
        order = _top_level(self.effects, "te_grid_order_stations_effect")
        self.assertTrue(order.lstrip().startswith("clear_variable_list = te_grid_stations"))
        passes = list(re.finditer(r"\b(every_scope_state|ordered_scope_state) = \{", order))
        self.assertEqual([m.group(1) for m in passes], ["every_scope_state", "ordered_scope_state", "ordered_scope_state"])
        offline, look, rest = (_block_from(order, m.end()) for m in passes)
        for block in (offline, look, rest):
            self.assertIn("has_building = building_grid_transfer_station", _sub(block, "limit"))
            self.assertIn("add_to_variable_list = { name = te_grid_stations target = prev }", block)
        self.assertIn("NOT = { has_variable = te_grid_hub }", _sub(offline, "limit"))
        for block, wants in ((look, "te_grid_station_wants_a_look = yes"),
                             (rest, "NOT = { te_grid_station_wants_a_look = yes }")):
            limit = _sub(block, "limit")
            self.assertIn("has_variable = te_grid_hub", limit)
            self.assertIn(wants, limit)
            self.assertIn("order_by = te_grid_electricity_moved_disp", block)
            self.assertIn("check_range_bounds = no", block)
        wants = _code(_top_level(_read(TRIGGERS), "te_grid_station_wants_a_look"))
        self.assertIn("NOT = { te_grid_electricity_moved_disp > 0 }", wants)
        self.assertIn("te_grid_station_staffing_disp < 0.995", wants)
        # The idle station loses its hub, so it is listed in the first pass and only there.
        self.assertIn("remove_variable = te_grid_hub", _top_level(self.effects, "te_grid_idle_station_effect"))


class LinesTest(unittest.TestCase):
    """What brings the lines down (power_grids.md): bombs cut the flow, outages the connection."""

    CAUSES = ("rebels", "sabotage", "weather")

    def test_bombs_cut_both_ways_and_before_the_price_is_solved(self):
        surplus = _code(_top_level(_read(VALUES), "te_grid_surplus_value"))
        self.assertTrue(surplus.rstrip("} \n\t").endswith("multiply = te_grid_lines_value"), surplus)

    def test_each_cause_has_its_modifier_its_notice_and_its_text(self):
        modifiers = _read("common/static_modifiers/power_grid_modifiers.txt")
        messages = _read("common/messages/extra_messages.txt")
        effects = "".join(_read(f"common/scripted_effects/{name}.txt") for name in (
            "power_grid_effects", "te_rebellion_effects", "covert_warfare_effects"))
        loc = "".join(_read(os.path.join(LOC_DIR, name)) for name in os.listdir(LOC_DIR) if name.endswith(".yml"))
        check = _top_level(_read(EFFECTS), "te_grid_cut_selfcheck_effect")
        for cause in self.CAUSES:
            with self.subTest(cause=cause):
                self.assertIn("state_power_grid_disrupted_bool = yes",
                              _top_level(modifiers, f"te_grid_cut_{cause}_modifier"))
                self.assertIn(f"\nte_grid_cut_{cause}_notice = {{", messages)
                self.assertEqual(effects.count(f"te_grid_cut_lines_effect = {{ WHY = {cause} "), 1)
                self.assertEqual(effects.count(f"post_notification = te_grid_cut_{cause}_notice"), 1)
                self.assertIn(f"has_modifier = te_grid_cut_{cause}_modifier", check)
                for key in (f"te_grid_cut_{cause}_modifier", f"notification_te_grid_cut_{cause}_notice_desc"):
                    self.assertIn(f"\n {key}:0", loc)

    def test_weather_misses_one_balancing(self):
        """Rolled on the 1st: past the next 1st and short of the one after."""
        days = int(re.search(r"WHY = weather DAYS = (\d+)", _read(EFFECTS))[1])
        self.assertTrue(31 < days < 59)

    def test_sabotage_misses_the_three_balancings_its_notice_says(self):
        """Rolled on the 1st too: past the third next 1st and short of the fourth."""
        days = int(re.search(r"WHY = sabotage DAYS = (\d+)", _read("common/scripted_effects/covert_warfare_effects.txt"))[1])
        self.assertTrue(92 < days < 120)


if __name__ == "__main__":
    unittest.main()
