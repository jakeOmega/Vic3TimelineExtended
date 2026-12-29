"""The AI electrification pass (common/scripted_effects/te_ai_power_pass_effects.txt, #1877 trap 2).

Monthly, for each AI country with Electrical Generation: follow each batch of plant levels it queued; switch to electric
street lights the urban centers of each state whose power now covers them; and, with under a year of government
construction queued and not in default, queue in the state shortest of Electricity, one a month, a batch of vanilla's
coal and oil plant sized to what the state is short of with its lights counted (owner, 2026-11-28: government
construction, plants sized to the lights, electric lights only). This file holds the pass's figures to the methods they
come from, its copies of the plant's gates to the building's own, and its hooks and self-checks.

Run: python3 -m pytest test_ai_power_pass.py -q
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EFFECTS = ROOT / "common/scripted_effects/te_ai_power_pass_effects.txt"
TRIGGERS = ROOT / "common/scripted_triggers/te_ai_power_pass_triggers.txt"
VALUES = ROOT / "common/script_values/te_ai_power_pass_values.txt"
ON_ACTIONS = ROOT / "common/on_actions/te_ai_power_pass_on_actions.txt"
FILES = (EFFECTS, TRIGGERS, VALUES, ON_ACTIONS)
EXTRA_PMS = ROOT / "common/production_methods/extra_pms.txt"
EXTRA_PM_GROUPS = ROOT / "common/production_method_groups/extra_pm_groups.txt"
EXTRA_BUILDINGS = ROOT / "common/buildings/extra_buildings.txt"
VANILLA_PMS = ROOT / "vanilla_parsed/common/pms.json"
VANILLA_BUILDINGS = ROOT / "vanilla_parsed/common/buildings.json"
VANILLA_SCRIPT_VALUES = ROOT / "vanilla_parsed/common/script_values.json"
AI_DOC = ROOT / "docs/systems/mod_systems/ai.md"
PLAYTEST = ROOT / "docs/testing/ai-economy-playtest.md"


def _code(path):
    return "\n".join(line.split("#", 1)[0].rstrip() for line in path.read_text(encoding="utf-8-sig").splitlines())


def _norm(text):
    return re.sub(r"\s+", " ", text).strip()


def _block(text, name):
    """The body of the top-level block `name = { ... }`, by brace count."""
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    if m is None:
        raise KeyError(name)
    depth, i = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[m.end():i - 1]


def _constant(name):
    m = re.search(rf"(?m)^{name} = (\S+)$", _code(VALUES))
    if m is None:
        raise KeyError(name)
    return float(m.group(1))


def _vanilla(path, key):
    value = json.loads(path.read_text(encoding="utf-8"))[key]
    return value[1] if isinstance(value, list) and value and value[0] == "=" else value


def _unwrap(node):
    return node[1] if isinstance(node, list) and len(node) == 2 and node[0] == "=" else node


def _pm_output(pm, good):
    """`goods_output_<good>_add` (workforce_scaled) of a method, the mod's REPLACE if it has one, else vanilla's."""
    code = _code(EXTRA_PMS)
    if re.search(rf"(?m)^REPLACE:{re.escape(pm)} = \{{", code):
        body = _block(code, f"REPLACE:{pm}")
    elif re.search(rf"(?m)^{re.escape(pm)} = \{{", code):
        body = _block(code, pm)
    else:
        mods = _unwrap(_unwrap(_vanilla(VANILLA_PMS, pm))["building_modifiers"])
        return float(_unwrap(_unwrap(mods["workforce_scaled"])[f"goods_output_{good}_add"]))
    m = re.search(rf"goods_output_{good}_add = (\S+)", body)
    return float(m.group(1))


def _pm_tech(pm):
    code = _code(EXTRA_PMS)
    for name in (f"REPLACE:{pm}", pm):
        try:
            body = _block(code, name)
        except KeyError:
            continue
        m = re.search(r"unlocking_technologies = \{\s*(\w+)\s*\}", body)
        return m.group(1) if m else None
    techs = _unwrap(_vanilla(VANILLA_PMS, pm).get("unlocking_technologies", ["=", []]))
    return techs[0] if techs else None


class Files(unittest.TestCase):
    def test_one_bom_and_tabs(self):
        for path in FILES:
            raw = path.read_bytes()
            with self.subTest(path=path.name):
                self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
                self.assertFalse(raw[3:].startswith(b"\xef\xbb\xbf"))
                for line in raw.decode("utf-8-sig").splitlines():
                    self.assertFalse(line.startswith(" "), line)

    def test_braces_balance(self):
        for path in FILES:
            code = _code(path)
            with self.subTest(path=path.name):
                self.assertEqual(code.count("{"), code.count("}"))


class Figures(unittest.TestCase):
    """The numbers the pass sizes a plant by are the methods' own."""

    def test_light_input_is_the_electric_lights_input(self):
        mods = _unwrap(_unwrap(_vanilla(VANILLA_PMS, "pm_electric_streetlights"))["building_modifiers"])
        vanilla = float(_unwrap(_unwrap(mods["workforce_scaled"])["goods_input_electricity_add"]))
        self.assertNotRegex(_code(EXTRA_PMS), r"(?m)^(REPLACE|REPLACE_OR_CREATE):pm_electric_streetlights = ")
        self.assertEqual(_constant("TE_AI_POWER_LIGHT_INPUT"), vanilla)

    def test_level_output_ladder_matches_the_plant_methods(self):
        body = _norm(_block(_code(VALUES), "te_ai_power_level_output_value"))
        # pm_early_power_plant has no technology of its own: the building's (Electrical Generation) opens it.
        self.assertIsNone(_pm_tech("pm_early_power_plant"))
        self.assertIn("electrical_generation",
                      json.dumps(_vanilla(VANILLA_BUILDINGS, "building_power_plant")["unlocking_technologies"]))
        self.assertTrue(body.startswith(f"value = {int(_pm_output('pm_early_power_plant', 'electricity'))} "), body)
        for pm in ("pm_coal-fired_plant", "pm_modern_coal-fired_plant"):
            tech, out = _pm_tech(pm), int(_pm_output(pm, "electricity"))
            with self.subTest(pm=pm):
                self.assertIn(f"limit = {{ has_technology_researched = {tech} }} value = {out} }}", body)

    def test_oil_methods_make_at_least_coals(self):
        # Reading coal's figure where oil runs must size large, never short.
        self.assertGreaterEqual(_pm_output("pm_oil-fired_plant", "electricity"),
                                _pm_output("pm_coal-fired_plant", "electricity"))
        self.assertGreaterEqual(_pm_output("pm_modern_oil-fired_plant", "electricity"),
                                _pm_output("pm_modern_coal-fired_plant", "electricity"))

    def test_plant_group_is_most_productive(self):
        # The ladder assumes the AI runs the plant's highest-output method.
        body = _norm(_block(_code(EXTRA_PM_GROUPS), "INJECT:pmg_base_building_power_plant"))
        self.assertIn("ai_selection = most_productive", body)

    def test_level_cost_in_the_batch_comment(self):
        # TE_AI_POWER_MAX_BATCH's comment prices a level at 400 points: the plant's construction_cost_medium.
        self.assertIn("construction_cost_medium",
                      json.dumps(_vanilla(VANILLA_BUILDINGS, "building_power_plant")["required_construction"]))
        self.assertEqual(float(_unwrap(_vanilla(VANILLA_SCRIPT_VALUES, "construction_cost_medium"))), 400)
        self.assertIn("A level is 400 points (construction_cost_medium)", VALUES.read_text(encoding="utf-8-sig"))
        self.assertGreaterEqual(_constant("TE_AI_POWER_MAX_BATCH"), 1)


class Gates(unittest.TestCase):
    """The pass queues only what the building's own gates allow, and only where it is short."""

    def test_site_copies_the_plants_gates(self):
        site = _norm(_block(_code(TRIGGERS), "te_ai_power_pass_site"))
        # Vanilla's possible: the owner has no law banning industry. The mod's INJECT leaves it alone.
        possible = _norm(json.dumps(_vanilla(VANILLA_BUILDINGS, "building_power_plant")["possible"]))
        self.assertIn("law_type:law_industry_banned", possible)
        self.assertNotIn("possible", _block(_code(EXTRA_BUILDINGS), "INJECT:building_power_plant"))
        host = _norm(_block(_code(TRIGGERS), "te_ai_power_can_host_plant"))
        self.assertIn("te_ai_power_can_host_plant = yes", site)
        self.assertIn("owner = { NOT = { has_law_or_variant = law_type:law_industry_banned } }", host)
        # And the state allows industry at all (the 2026-11-21/22 test arms' seed passes asked the same).
        self.assertIn("is_industrial_production_allowed = yes", host)
        government = _norm(_block(_block(_code(EXTRA_BUILDINGS), "INJECT:building_power_plant"),
                                  "\tcan_build_government"))
        self.assertIn("rt_fossil_construction_allowed_here = yes", government)
        self.assertIn("rt_fossil_construction_allowed_here = yes", host)
        self.assertIn("te_ai_power_levels_wanted >= 1", site)
        self.assertIn("NOT = { has_variable = te_ai_power_pending }", site)
        # No second batch on top of plant levels still queued there (a batch given up on, an investor's).
        self.assertIn("NOT = { any_scope_building = { is_building_type = building_power_plant OR = { "
                      "is_under_construction = yes te_construction_market_building_queued_levels > 0 } } }", site)

    def test_country_gate(self):
        gate = _norm(_block(_code(TRIGGERS), "te_ai_power_pass_may_queue"))
        for line in ("is_ai = yes", "has_technology_researched = electrical_generation", "in_default = no",
                     "is_construction_paused = no", "construction_queue_government_duration < 52",
                     "te_ai_power_pending_count < TE_AI_POWER_MAX_PENDING", "te_ai_power_levels_affordable >= 1",
                     "NOT = { is_country_type = decentralized }"):
            with self.subTest(line=line):
                self.assertIn(line, gate)

    def test_a_batch_is_what_the_country_can_finish(self):
        # The weeks are the follow's months, a level's points are the plant's, and a batch in progress counts.
        self.assertEqual(_constant("TE_AI_POWER_BUILD_WEEKS"), _constant("TE_AI_POWER_FOLLOW_MONTHS") * 52 / 12)
        afford = _norm(_block(_code(VALUES), "te_ai_power_levels_affordable"))
        self.assertEqual(afford, "value = te_ai_power_weekly_points multiply = TE_AI_POWER_BUILD_WEEKS divide = "
                                 "TE_CONSTRUCTION_MARKET_QUEUED_LEVEL_POINTS every_scope_state = { limit = { "
                                 "has_variable = te_ai_power_pending } subtract = te_ai_power_follow_missing } "
                                 "floor = yes min = 0")
        batch = _norm(_block(_code(VALUES), "te_ai_power_batch_levels"))
        self.assertEqual(batch, "value = te_ai_power_levels_wanted max = owner.te_ai_power_levels_affordable")
        # What the budget buys, not the purchase, which is 0 while the queue is empty; and the price is set first.
        points = _norm(_block(_code(VALUES), "te_ai_power_weekly_points"))
        self.assertIn("limit = { has_variable = te_construction_market_price_stabilizer } "
                      "value = te_construction_market_ai_affordable_purchase", points)
        self.assertIn("limit = { te_free_market_construction_off = yes } value = modifier:country_construction_add",
                      points)

    def test_short_counts_the_lights_at_a_quarter_while_any_are_unlit(self):
        short = _norm(_block(_code(VALUES), "te_ai_power_reach_short"))
        self.assertEqual(short, "value = 0 if = { limit = { te_ai_power_reach_need > 0 } value = te_ai_power_reach_use "
                                "add = te_ai_power_reach_need multiply = TE_AI_POWER_SWITCH_SHARE subtract = "
                                "te_ai_power_reach_cap subtract = { value = te_ai_power_reach_queued multiply = "
                                "owner.var:te_ai_power_level_output } min = 0 }")
        wanted = _norm(_block(_code(VALUES), "te_ai_power_levels_wanted"))
        self.assertTrue(wanted.startswith("value = te_ai_power_reach_short divide = owner.var:te_ai_power_level_output"))
        # What it can count on is its plants' capacity, or what is made there if more.
        supply = _norm(_block(_code(VALUES), "te_ai_power_supply"))
        self.assertEqual(supply, "value = te_grid_electricity_production if = { limit = { te_ai_power_plant_capacity > "
                                 "te_grid_electricity_production } value = te_ai_power_plant_capacity }")

    def test_electric_lights_only(self):
        effects = _code(EFFECTS)
        self.assertEqual(re.findall(r"\bPM = (\w+)", effects), ["pm_electric_streetlights"])
        unswitched = _norm(_block(_code(TRIGGERS), "te_ai_power_lights_unswitched"))
        self.assertIn("pm_no_street_lighting", unswitched)
        self.assertIn("pm_gas_streetlights", unswitched)

    def test_lights_need_the_method_open(self):
        site = _norm(_block(_code(TRIGGERS), "te_ai_power_light_site"))
        self.assertIn("can_activate_production_method = { building_type = building_urban_center "
                      "production_method = pm_electric_streetlights }", site)
        self.assertIn("te_ai_power_reach_cap >= te_ai_power_switch_need", site)
        self.assertIn("NOT = { has_variable = te_ai_power_revert_wait }", site)

    def test_a_revert_waits(self):
        effect = _norm(_block(_code(EFFECTS), "te_ai_power_pass_effect"))
        self.assertIn("remove_variable = te_ai_power_lit set_variable = { name = te_ai_power_revert_wait value = yes "
                      "days = 180 }", effect)


class Reach(unittest.TestCase):
    """A state's reach is its grid, or the state alone; the lights switch at a quarter; one plant state a reach."""

    def test_switch_at_a_quarter(self):
        self.assertEqual(_constant("TE_AI_POWER_SWITCH_SHARE"), 0.25)
        need = _norm(_block(_code(VALUES), "te_ai_power_switch_need"))
        self.assertEqual(need, "value = te_ai_power_reach_use add = te_ai_power_light_need "
                               "multiply = TE_AI_POWER_SWITCH_SHARE")

    def test_reach_values_read_what_the_refresh_sets(self):
        values = _code(VALUES)
        read = set(re.findall(r"var:te_grid_hub\.var:(te_ai_power_r\w+)", values))
        refresh = _norm(_block(_code(EFFECTS), "te_ai_power_reach_refresh"))
        zeroed = set(re.findall(r"set_variable = \{ name = (te_ai_power_r\w+) value = 0 \}", refresh))
        summed = set(re.findall(r"change_variable = \{ name = (te_ai_power_r\w+) add =", refresh))
        self.assertEqual(read, {"te_ai_power_rcap", "te_ai_power_ruse", "te_ai_power_rneed", "te_ai_power_rqueued",
                                "te_ai_power_rplants", "te_ai_power_rimport", "te_ai_power_rplants_max"})
        self.assertEqual(zeroed, read)
        self.assertEqual(summed, read - {"te_ai_power_rplants_max"})
        # The largest plant state is kept among the members that may host a plant.
        self.assertIn("if = { limit = { te_ai_power_can_host_plant = yes var:te_grid_hub = { var:te_ai_power_rplants_max "
                      "< scope:te_ai_power_member.te_ai_power_plants_all } }", refresh)
        # The grid test reads the variable the refresh always sets.
        self.assertIn("var:te_grid_hub = { has_variable = te_ai_power_rcap }",
                      _norm(_block(_code(TRIGGERS), "te_ai_power_on_grid")))

    def test_refresh_before_the_switches_and_switches_add_to_the_grid(self):
        effect = _norm(_block(_code(EFFECTS), "te_ai_power_pass_effect"))
        self.assertLess(effect.index("te_ai_power_reach_refresh = yes"),
                        effect.index("limit = { te_ai_power_light_site = yes }"))
        self.assertLess(effect.index("change_variable = { name = te_ai_power_ruse add = "
                                     "scope:te_ai_power_sw.te_ai_power_light_need }"),
                        effect.index("te_activate_production_method"))
        # Each switch is read again inside the loop, after the ones before it added their need.
        self.assertIn("every_scope_state = { limit = { te_ai_power_light_site = yes } if = { limit = { "
                      "te_ai_power_light_site = yes }", effect)

    def test_one_plant_state_a_reach(self):
        site = _norm(_block(_code(TRIGGERS), "te_ai_power_pass_site"))
        self.assertIn("te_ai_power_site_gap >= 0 te_ai_power_reach_queued <= 0", site)
        self.assertIn("OR = { te_ai_power_on_grid = yes te_ai_power_plants_all > 0 "
                      "te_ai_power_near_plant_grid = no }", site)
        gap = _norm(_block(_code(VALUES), "te_ai_power_site_gap"))
        self.assertEqual(gap, "value = 0 if = { limit = { te_ai_power_on_grid = yes } value = te_ai_power_plants_all "
                              "subtract = var:te_grid_hub.var:te_ai_power_rplants_max }")
        # Queued levels are anyone's, read from the building, so a batch the pass stopped following still counts.
        self.assertIn("b:building_power_plant ?= { add = level_after_queued_constructions }",
                      _norm(_block(_code(VALUES), "te_ai_power_plants_all")))

    def test_stations_carry_the_plants_power(self):
        effect = _norm(_block(_code(EFFECTS), "te_ai_power_pass_effect"))
        self.assertIn("ordered_scope_state = { limit = { te_ai_power_station_site = yes } order_by = "
                      "te_ai_power_station_rank min = 0 max = 1 check_range_bounds = no start_building_construction = "
                      "building_grid_transfer_station", effect)
        gate = _norm(_block(_code(TRIGGERS), "te_ai_power_may_queue_station"))
        self.assertIn("has_technology_researched = electrical_capacitors", gate)
        # Both AI passes that queue stations stop at two waiting (#2152).
        self.assertIn("te_grid_ai_stations_waiting = no", gate)
        self.assertEqual(_norm(_block(_code(ROOT / "common/scripted_triggers/power_grid_triggers.txt"),
                                      "te_grid_ai_stations_waiting")),
                         "any_scope_state = { count >= 2 te_grid_state_has_station = yes "
                         "b:building_grid_transfer_station ?= { level < 1 } }")
        site = _norm(_block(_code(TRIGGERS), "te_ai_power_station_site"))
        self.assertTrue(site.startswith("te_grid_station_buildable = yes te_grid_ai_station_has_use = yes"))


class Hooks(unittest.TestCase):
    def test_monthly_for_ai(self):
        code = _norm(_code(ON_ACTIONS))
        self.assertIn("on_monthly_pulse_country = { on_actions = { te_ai_power_pass_on_action } }", code)
        self.assertIn("te_ai_power_pass_on_action = { trigger = { is_ai = yes } effect = { te_ai_power_pass_effect = yes } }",
                      code)

    def test_queue_is_government_construction_of_the_plant(self):
        batch = _norm(_block(_code(EFFECTS), "te_ai_power_pass_effect"))
        self.assertIn("start_building_construction = building_power_plant", batch)
        self.assertNotIn("create_building", _code(EFFECTS))

    def test_one_state_a_month_plants_first(self):
        effect = _norm(_block(_code(EFFECTS), "te_ai_power_pass_effect"))
        self.assertIn("ordered_scope_state = { limit = { te_ai_power_pass_site = yes } order_by = te_ai_power_site_rank "
                      "min = 0 max = 1 check_range_bounds = no set_variable = { name = te_ai_power_want value = te_ai_power_batch_levels }", effect)
        rank = _norm(_block(_code(VALUES), "te_ai_power_site_rank"))
        self.assertTrue(rank.startswith("value = te_ai_power_plants_all max = 200 multiply = 10000"))
        # The output per level is stored before any state reads it.
        self.assertLess(effect.index("set_variable = { name = te_ai_power_level_output"),
                        effect.index("every_scope_state"))

    def test_counters_start_at_zero(self):
        body = _norm(_block(_code(EFFECTS), "te_ai_power_count"))
        self.assertIn("NOT = { has_global_variable = $NAME$ } } set_global_variable = { name = $NAME$ value = 0 }", body)
        for name in re.findall(r"NAME = (\w+)", _code(EFFECTS)):
            with self.subTest(counter=name):
                self.assertIn(name.replace("te_ai_power_g_", "te_ai_power_") + "_g = {", _code(VALUES))


class SelfChecks(unittest.TestCase):
    def test_lights_check_judges_each_switch_over_180_days(self):
        effect = _norm(_block(_code(EFFECTS), "te_ai_power_pass_effect"))
        # A switch opens its window; a revert inside it is undone, a switch still on when it ends is kept.
        self.assertIn("set_variable = te_ai_power_lit set_variable = { name = te_ai_power_lit_window value = yes "
                      "days = 180 }", effect)
        self.assertIn("if = { limit = { te_ai_power_lights_unswitched = yes } if = { limit = { has_variable = "
                      "te_ai_power_in_lit_cohort } remove_variable = te_ai_power_in_lit_cohort te_ai_power_count = { "
                      "NAME = te_ai_power_g_lit_judged ADD = 1 } te_ai_power_count = { NAME = te_ai_power_g_lit_undone "
                      "ADD = 1 } }", effect)
        self.assertIn("else_if = { limit = { has_variable = te_ai_power_in_lit_cohort NOT = { has_variable = "
                      "te_ai_power_lit_window } } remove_variable = te_ai_power_in_lit_cohort te_ai_power_count = { "
                      "NAME = te_ai_power_g_lit_judged ADD = 1 } }", effect)

    def test_lights_check_reads_a_closed_cohort(self):
        """Only reverts are judged in the first 180 days, so a verdict on the first switches judged could only read
        BROKEN (a 1946 start at 31 of 31, a 2026 start at 64 of 64 after two months)."""
        effect = _norm(_block(_code(EFFECTS), "te_ai_power_pass_effect"))
        opened = effect.index("if = { limit = { te_ai_power_switches_g = 0 } set_global_variable = { name = "
                              "te_ai_power_lit_cohort_open value = yes days = 60 } }")
        joined = effect.index("OR = { te_ai_power_lit_cohort_g < TE_AI_POWER_LIT_COHORT has_global_variable = "
                              "te_ai_power_lit_cohort_open } } set_variable = te_ai_power_in_lit_cohort")
        self.assertLess(opened, joined)
        self.assertLess(joined, effect.index("NAME = te_ai_power_g_switches ADD = 1"))
        check = _norm(_block(_code(ON_ACTIONS), "te_ai_power_lights_selfcheck"))
        for gate in ("NOT = { has_global_variable = te_ai_power_lit_cohort_open }",
                     "te_ai_power_lit_cohort_g >= TE_AI_POWER_LIT_COHORT", "te_ai_power_lit_judged_share >= 0.9"):
            self.assertIn(gate, check)
        self.assertTrue(_norm(_block(_code(VALUES), "te_ai_power_lit_judged_share")).startswith(
            "value = te_ai_power_lit_judged_g divide = { value = te_ai_power_lit_cohort_g min = 1 }"))
        self.assertTrue(_norm(_block(_code(VALUES), "te_ai_power_revert_share")).startswith(
            "value = te_ai_power_lit_undone_g divide = { value = te_ai_power_lit_judged_g"))

    def test_lights_check_accepts_reverts(self):
        # Owner, 2026-11-28: reverts are accepted, "Let's loosen that broken". BROKEN only where hardly a light stays.
        check = _norm(_block(_code(ON_ACTIONS), "te_ai_power_lights_selfcheck"))
        self.assertIn("if = { limit = { te_ai_power_revert_share <= 0.75 } debug_log = \"TE_SELF_CHECK OK ", check)
        self.assertIn("else_if = { limit = { te_ai_power_revert_share >= 0.9 } debug_log = \"TE_SELF_CHECK BROKEN ",
                      check)
        for doc in (AI_DOC, PLAYTEST):
            with self.subTest(doc=doc.name):
                text = doc.read_text(encoding="utf-8")
                self.assertIn("three-quarters or fewer undone", text)
                self.assertIn("nine-tenths or more", text)

    def test_build_check_reads_a_closed_cohort(self):
        batch = _norm(_block(_code(EFFECTS), "te_ai_power_pass_effect"))
        self.assertIn("if = { limit = { te_ai_power_cohort_g < TE_AI_POWER_COHORT } set_variable = te_ai_power_in_cohort",
                      batch)
        check = _norm(_block(_code(ON_ACTIONS), "te_ai_power_pass_selfcheck"))
        self.assertIn("te_ai_power_cohort_decided_g >= TE_AI_POWER_COHORT_READ", check)
        self.assertLessEqual(_constant("TE_AI_POWER_COHORT_READ"), _constant("TE_AI_POWER_COHORT"))
        share = _norm(_block(_code(VALUES), "te_ai_power_lost_share"))
        self.assertTrue(share.startswith("value = te_ai_power_cohort_lost_g "), share)

    def test_each_reads_once_with_a_start_line(self):
        code = _code(ON_ACTIONS)
        for name, flag in (("ai_power_pass", "te_ai_power_pass_checked"),
                           ("ai_power_lights", "te_ai_power_lights_checked")):
            with self.subTest(check=name):
                for verdict in ("START", "OK", "BROKEN", "NO_VERDICT"):
                    self.assertIn(f"TE_SELF_CHECK {verdict} {name} ", code)
                self.assertIn(f"NOT = {{ has_global_variable = {flag} }}", code)
                self.assertIn(f"set_global_variable = {flag}", code)

    def test_documented(self):
        doc = AI_DOC.read_text(encoding="utf-8")
        self.assertIn("## AI Electrification Pass", doc)
        playtest = PLAYTEST.read_text(encoding="utf-8")
        for name in ("ai_power_pass", "ai_power_lights"):
            with self.subTest(check=name):
                self.assertIn(name, playtest)


if __name__ == "__main__":
    unittest.main()
