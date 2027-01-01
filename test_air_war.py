"""Strategic air war (docs/systems/mod_systems/air_war.md).

Holds what a mistake would hide: every way in reads the rule, the record is cleared whole, each modifier is added at one
site and dropped before it, the bases buy what the design says, and the figures typed in the text are the script's.
"""
import re
import unittest
from pathlib import Path

from test_proxy_war import _block, _read

ROOT = Path(__file__).resolve().parent
TRIGGERS = _read("common/scripted_triggers/te_air_war_triggers.txt")
EFFECTS = _read("common/scripted_effects/te_air_war_effects.txt")
VALUES = _read("common/script_values/te_air_war_values.txt")
MODIFIERS = _read("common/static_modifiers/te_air_war_modifiers.txt")
SGUIS = _read("common/scripted_guis/te_air_war_sguis.txt")
PANEL = _read("gui/journal_entry_widgets/te_air_war_widget.gui")
CUSTOM_LOC = _read("common/customizable_localization/te_air_war_custom_loc.txt")
ENTRY = _read("common/journal_entries/je_te_air_war.txt")
EVENTS = _read("events/te_air_war_events.txt")
METHODS = _read("common/production_methods/te_air_base_pms.txt")
WAR_SUPPORT = _read("common/script_values/zz_te_war_support_injections.txt")
LOC = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))
DAMAGE = {"te_aw_ind", "te_aw_rail", "te_aw_city"}
TOLL = "te_aw_toll"
# Timed, so they go by themselves.
STATE_VARS = DAMAGE | {TOLL, "te_aw_rng", "te_aw_seen", "te_aw_nm", "te_aw_nf", "te_aw_ns", "te_aw_rx"}
MISSION_STATE_VARS = ("te_aw_nw", "te_aw_nb", "te_aw_nd")
MISSIONS = {1: "industry", 2: "rail", 3: "cities"}
# From before missions (2026-12-29): read once in an old save, and cleared.
OLD_VARS = {"te_aw_share", "te_aw_target"}


def _per_mission(names):
    """te_aw_x_$KIND$ as the names it makes."""
    return {n[:-1] + f"_{k}" if n.endswith("_") else n for n in names for k in MISSIONS}


def _value(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)\s*$", VALUES, re.M)[1])


# What a state keeps of its damage each month, in peace and at war.
KEEP_PEACE, KEEP_WAR = map(float, re.findall(r"value = ([\d.]+)", re.search(
    r"^te_aw_keep = \{.*?^\}", VALUES, re.M | re.S)[0]))


def _modifier(name):
    return {k: float(v) for k, v in re.findall(r"^\t(\w+) = (-?[\d.]+)$", _block(MODIFIERS, name), re.M)}


def _text(key):
    return re.search(rf'^ {re.escape(key)}:0 "(.*?)"(?: *#[^"\n]*)?$', LOC, re.M)[1]


class TeardownTests(unittest.TestCase):
    def test_every_way_in_reads_the_rule(self):
        self.assertIn("NOT = { has_game_rule = te_air_war_disabled }", _block(TRIGGERS, "te_air_war_on"))
        for name in ("te_aw_runs", "te_aw_stands"):
            with self.subTest(trigger=name):
                self.assertIn("te_air_war_on = yes", _block(TRIGGERS, name))

    def test_the_rule_is_on_by_default(self):
        rules = _read("common/game_rules/extra_game_rules.txt")
        self.assertIn("default = te_air_war_enabled", _block(rules, "te_air_war_rule"))

    def test_the_concepts_stay_out_of_the_encyclopedia_with_it(self):
        off = "default = te_air_war_disabled" in _read("common/game_rules/extra_game_rules.txt")
        concepts = _read("common/game_concepts/extra_concepts.txt")
        for name in ("concept_te_aw_campaign", "concept_te_aw_effectiveness", "concept_te_aw_wing"):
            with self.subTest(concept=name):
                self.assertEqual("shown_in_encyclopedia = no" in _block(concepts, name), off)

    def test_the_entry_ends_with_the_record(self):
        outcome = _block(ENTRY, "je_te_air_war").split("outcome = {")[1]
        self.assertIn("te_aw_stands = no", outcome)
        self.assertIn("te_aw_end = yes", outcome)

    def test_end_clears_every_country_variable(self):
        used = _per_mission(re.findall(r"(?<!global_)(?<!local_)\bset_variable = (?:\{\s+name = )?(te_aw_\w+)",
                                       EFFECTS + SGUIS + EVENTS))
        end = _block(EFFECTS, "te_aw_end")
        for effect in ("te_aw_end_war", "te_aw_clear_last_month", "te_aw_clear_forecast", "te_aw_clear_panel_lists"):
            self.assertIn(f"{effect} = yes", end)
            end += _block(EFFECTS, effect)
        cleared = set(re.findall(r"remove_variable = (te_aw_\w+)", end))
        lists = _per_mission(re.findall(r"add_to_variable_list = \{ name = (te_aw_\w+)", EFFECTS))
        self.assertEqual(lists, set(re.findall(r"clear_variable_list = (te_aw_\w+)", end)))
        # The timed two run out by themselves, and hold back the next order; the _lv two are a state's, gone at once.
        on_states = STATE_VARS | {f"{var}_{k}" for var in MISSION_STATE_VARS for k in MISSIONS}
        self.assertEqual(used - on_states - {"te_aw_closed", "te_aw_left_lv", "te_aw_new_lv", "te_aw_ai_built_lately", "te_aw_rx_open"}, cleared - OLD_VARS)

    def test_a_state_drops_its_damage_with_the_rule(self):
        body = _block(EFFECTS, "te_aw_state_month")
        self.assertIn("te_air_war_on = no", body)
        for var in DAMAGE | {TOLL}:
            self.assertIn(f"remove_variable = {var}", body)

    def test_the_forecast_on_a_state_runs_out(self):
        for var in STATE_VARS - DAMAGE - {TOLL} | {f"{v}_$KIND$" for v in MISSION_STATE_VARS}:
            name = re.escape(var) + r"(?![\w$])"
            sites = re.findall(rf"set_variable = \{{\s+name = {name}(.*?)days = \d+", EFFECTS, re.S)
            with self.subTest(variable=var):
                self.assertTrue(sites)
                self.assertEqual(len(sites), len(re.findall(rf"set_variable = \{{\s+name = {name}", EFFECTS)))
                self.assertFalse(any("set_variable" in body for body in sites))


class ModifierTests(unittest.TestCase):
    def test_one_site_each_and_dropped_first(self):
        names = [n for n in re.findall(r"^(te_aw_\w+_modifier) = \{", MODIFIERS, re.M) if "_buys_" not in n]
        self.assertEqual(len(names), 8)
        for name in names:
            with self.subTest(modifier=name):
                self.assertEqual(len(re.findall(rf"\bname = {name}\b", EFFECTS + EVENTS)), 1)
        state = _block(EFFECTS, "te_aw_refresh_state")
        self.assertLess(state.index("te_aw_drop_state_modifiers"), state.index("add_modifier"))
        for effect in ("te_aw_rearm", "te_aw_buy"):
            body = _block(EFFECTS, effect)
            self.assertLess(body.index("remove_modifier"), body.index("add_modifier"))

    def test_damage_goes_on_from_the_states_own_pulse(self):
        """add_modifier reads its multiplier from ROOT, which in a raid is the attacker."""
        self.assertEqual(EFFECTS.count("te_aw_refresh_state = yes"), 1)
        self.assertIn("te_aw_refresh_state = yes", _block(EFFECTS, "te_aw_state_month"))

    def test_the_war_support_line_is_per_war(self):
        before = WAR_SUPPORT[:WAR_SUPPORT.index("WAR_SUPPORT_TE_AW_CITIES_BOMBED")]
        self.assertIn("variable = te_aw_raiders", before[-500:])
        self.assertIn("is_war_participant = scope:te_aw_ws_bomber", before[-300:])


class AirBaseTests(unittest.TestCase):
    BUILDING = _read("common/buildings/05_zz_te_air_base.txt")
    CREWS = ("pm_air_base", "pm_air_base_jets", "pm_air_base_supersonic", "pm_air_base_stealth", "pm_air_base_aerospace",
             "pm_air_base_orbital")
    FUELS = ("oil", "hydrogen", "microfusion", "antimatter")

    def goods(self, method):
        return {g: float(v) for g, v in re.findall(r"goods_input_(\w+)_add = ([\d.]+)", _block(METHODS, method))}

    def test_hidden_with_the_rule_and_built_by_governments(self):
        body = _block(self.BUILDING, "building_air_base")
        self.assertRegex(body, r"potential = \{\s*te_air_war_on = yes\s*\}")
        self.assertIn("te_aw_may_build_base = yes", body)
        self.assertRegex(body, r"can_build_private = \{\s*always = no\s*\}")

    def test_ai_countries_order_their_own(self):
        """The engine's builder leaves government buildings alone, so the AI had no air defense (owner, 2026-12-29)."""
        pulse = _block(_read("common/on_actions/te_air_war_on_actions.txt"), "te_aw_monthly_country")
        self.assertIn("te_aw_ai_order_bases = yes", pulse)
        # Outside te_aw_runs, which asks for a base or an enemy that bombs.
        self.assertLess(pulse.index("te_aw_ai_order_bases"), pulse.index("te_aw_runs"))
        order = _block(EFFECTS, "te_aw_ai_order_base")
        for gate in ("te_aw_ai_can_afford_base = yes", "te_aw_ai_cost_next <= te_aw_ai_budget",
                     "te_aw_ai_bases_short >= 1"):
            self.assertIn(gate, order)

    def test_an_ai_base_skips_the_queue_and_is_paid_for(self):
        """Half the countries that ordered one through the queue never got it (test game, 2026-12-31)."""
        order = _block(EFFECTS, "te_aw_ai_order_base")
        self.assertNotIn("start_building_construction", order)
        self.assertIn("SPEC_LEVEL = var:te_aw_new_lv", order)
        self.assertRegex(order, r"add_treasury = \{\s*value = te_aw_ai_level_build\s*multiply = -1")
        self.assertIn("multiply = construction_cost_medium", _block(VALUES, "te_aw_ai_level_build"))
        # One a month at most, every second month in peace.
        self.assertEqual(_block(EFFECTS, "te_aw_ai_order_bases").count("te_aw_ai_order_base = yes"), 1)
        self.assertIn("name = te_aw_ai_built_lately value = 1 days = 45", order)

    def test_a_broke_ai_country_closes_bases(self):
        """Gradually, and far past the debt at which it stops ordering (owner, 2026-12-29)."""
        close = _block(EFFECTS, "te_aw_ai_close_bases")
        self.assertIn("remove_building = building_air_base", close)
        self.assertIn("position = 0", close)
        # a quarter of its levels at a time, not a state's whole base (2026-12-30)
        self.assertIn("subtract = owner.te_aw_ai_close_n", close)
        self.assertIn("SPEC_LEVEL = var:te_aw_left_lv", close)
        self.assertIn("divide = 4", _block(VALUES, "te_aw_ai_close_n"))
        self.assertIn("var:te_aw_broke >= 3", close)
        triggers = _read("common/scripted_triggers/te_air_war_triggers.txt")
        limit = float(re.search(r"scaled_debt >= ([\d.]+)", _block(triggers, "te_aw_ai_is_broke")).group(1))
        ordering = re.findall(r"value = ([\d.]+)", _block(VALUES, "te_aw_ai_debt_max"))
        self.assertGreater(limit, max(map(float, ordering)))
        self.assertIn("has_variable = te_aw_closed", _block(triggers, "te_aw_ai_can_afford_base"))

    def test_the_ai_sends_every_wing_only_while_nobody_bombs_it(self):
        """Under Total War it was left with no interceptors, whoever raided it (test game, 2026-12-30)."""
        choose = _block(EFFECTS, "te_aw_ai_choose")
        self.assertIn("te_aw_raid_on_us <= 0", choose[:choose.index("name = te_aw_all value = 100")])
        self.assertIn("name = te_aw_all value = 65", choose)

    def test_the_engine_leaves_the_ai_its_bases(self):
        """It took down more than half of Turkey's in three months to save money (test game, 2026-12-30)."""
        building = _read("common/buildings/05_zz_te_air_base.txt")
        gate = building[building.index("can_downsize = {"):building.index("ai_value = {")]
        self.assertIn("owner = { is_player = yes }", gate)
        self.assertIn("owner = { te_aw_ai_may_shed_base = yes }", gate)
        shed = _block(_read("common/scripted_triggers/te_air_war_triggers.txt"), "te_aw_ai_may_shed_base")
        self.assertIn("te_aw_ai_bases_wanted <= -2", shed)

    def test_a_base_reads_its_bill_from_the_country(self):
        """A building holds no variables, and the engine reads the multiplier again in its scope (2026-12-30)."""
        self.assertIn("multiplier = root.var:te_aw_m_$BILL$", _block(EFFECTS, "te_aw_buy"))

    def test_ai_countries_order_only_what_they_can_afford(self):
        """Neither bankrupt nor without growth (owner, 2026-12-29)."""
        triggers = _read("common/scripted_triggers/te_air_war_triggers.txt")
        self.assertIn("te_aw_ai_can_afford_base = yes", _block(triggers, "te_aw_may_build_base"))
        afford = _block(triggers, "te_aw_ai_can_afford_base")
        for test in ("in_default = no", "scaled_debt < te_aw_ai_debt_max", "net_fixed_income > 0",
                     "te_aw_ai_cost_new <= te_aw_ai_surplus_part",
                     "te_aw_ai_build_price <= te_aw_ai_surplus_build"):
            self.assertIn(test, afford)

    def test_the_dead_are_those_who_fly(self):
        """The ground crew, machinists and engineers, survive a lost wing."""
        kill = _block(EFFECTS, "te_aw_kill_crews_here")
        for method in self.CREWS:
            with self.subTest(method=method):
                jobs = {j: int(n) for j, n in
                        re.findall(r"building_employment_(\w+)_add = (\d+)", _block(METHODS, method))}
                self.assertEqual(sum(jobs.values()), 1000)
                flying = jobs["soldiers"] + jobs["officers"]
                self.assertEqual(flying, _value("te_aw_wing_dead"))
                for job in ("soldiers", "officers"):
                    self.assertIn(f"value = {jobs[job]} pop_type = {job}", kill)
        self.assertIn(f"The {flying} people who fly", _text("concept_te_aw_wing_desc"))

    def test_every_good_a_base_buys_has_its_modifier(self):
        """A goods modifier needs a line in the method to work on, and the method a modifier to turn it."""
        lines = set()
        for method in (*self.CREWS, *(f"pm_air_base_fuel_{f}" for f in self.FUELS)):
            lines |= set(self.goods(method))
        self.assertEqual(lines, set(re.findall(r"^te_aw_buys_(\w+)_modifier = ", MODIFIERS, re.M)))
        self.assertEqual(lines, set(re.findall(r"te_aw_buy = \{ GOOD = (\w+)", EFFECTS)))
        stored = set(re.findall(r"set_variable = \{ name = te_aw_m_(\w+) ", EFFECTS))
        self.assertEqual(stored, set(re.findall(r"BILL = (\w+) \}", EFFECTS)))

    # What a standing wing's kit is worth, in aeroplanes, by the step's bonus (owner, 2026-12-30).
    KIT = {0: 10, 0.5: 29, 0.75: 54, 1.5: 91, 2.5: 235, 4: 422}

    def kit(self, name, source, bonus):
        """te_aw_kit, walked as the engine would."""
        body = _block(VALUES, name)
        self.assertIn(f"value = {source}", body)
        for floor, less, slope, base in re.findall(
                r"limit = \{ \w+ > ([\d.]+) \}\s+value = \w+\s+subtract = ([\d.]+)\s+multiply = ([\d.]+)\s+add = ([\d.]+)", body):
            self.assertEqual(floor, less)
            if bonus > float(floor):
                return (bonus - float(less)) * float(slope) + float(base)
        slope, base = re.search(r"value = \w+\s+multiply = ([\d.]+)\s+add = ([\d.]+)", body).groups()
        return bonus * float(slope) + float(base)

    def test_the_kit_follows_the_army(self):
        for name, source in (("te_aw_kit", "te_aw_tech_now"), ("te_aw_kit_full", "te_aw_tech_target")):
            for bonus, planes in self.KIT.items():
                self.assertAlmostEqual(self.kit(name, source, bonus), planes, delta=0.01)
            steps = [self.kit(name, source, i / 20) for i in range(81)]
            self.assertEqual(steps, sorted(steps))

    def check_kit(self, crew, worth):
        """Radios and electronic components cost half an aeroplane; 2 of the radios are in te_aw_wing_price's flat part."""
        goods = self.goods(crew)
        self.assertEqual(goods["ammunition"], 2)
        self.assertEqual(goods["aeroplanes"] + (goods["radios"] - 2 + goods.get("electronic_components", 0)) / 2, worth)
        doc = _read("docs/systems/mod_systems/air_war.md")
        self.assertIn(f"| {goods['aeroplanes']:g} | {goods['radios']:g} | {goods.get('electronic_components', 0):g} |", doc)

    def test_the_costs_the_doc_lists(self):
        def line(name):
            planes, rest = re.search(r"value = (\d+)\s+multiply = te_aw_kit\s+add = (\d+)", _block(VALUES, name)).groups()
            return lambda n: int(planes) * n + int(rest)
        standing, raid, forming = line("te_aw_wing_price"), line("te_aw_raid_price"), line("te_aw_cost_week")
        doc = _read("docs/systems/mod_systems/air_war.md")
        for planes in self.KIT.values():
            row = [standing(planes), standing(planes) + raid(planes), round(forming(planes) * 13, -3)]
            with self.subTest(planes=planes):
                self.assertIn("| " + " | ".join(f"£{n:,}" for n in row) + " |", doc)

    def test_a_crew_for_each_step_of_the_technology(self):
        """Its bonus and its aeroplanes are the ladder's, and script sends each technology to its crew."""
        ladder = re.findall(r"has_technology_researched = (\w+) \}\s+value = ([\d.]+)", _block(VALUES, "te_aw_tech_target"))
        crews = re.findall(r"has_technology_researched = (\w+) \} \}\s+te_activate_production_method = \{ BUILDING = "
                           r"building_air_base PM = (\w+) \}", _block(EFFECTS, "te_aw_set_crews"))
        self.assertEqual([tech for tech, _ in ladder], [tech for tech, _ in crews])
        self.assertEqual([crew for _, crew in crews], list(self.CREWS[:0:-1]))
        self.assertRegex(_block(EFFECTS, "te_aw_set_crews"), r"else = \{\s+te_activate_production_method = \{ BUILDING = "
                                                             r"building_air_base PM = pm_air_base \}")
        for (_, bonus), (_, crew) in zip(ladder, crews):
            with self.subTest(crew=crew):
                self.assertIn(f"state_te_aw_aircraft_add = {bonus}\n", _block(METHODS, crew))
                self.check_kit(crew, self.KIT[float(bonus)])
        self.assertIn("divide = te_aw_kit_full", _block(VALUES, "te_aw_bill_aeroplanes"))

    def test_the_player_cannot_pick_a_crew(self):
        """Each is unlocked by itself alone and hidden otherwise; a technology or a replacement would open the others."""
        listed = _block(_read("common/production_method_groups/te_air_base_pmgs.txt"), "pmg_base_building_air_base")
        self.assertEqual(re.findall(r"\bpm_\w+", listed), list(self.CREWS))
        for crew in self.CREWS:
            with self.subTest(crew=crew):
                body = _block(METHODS, crew)
                self.assertRegex(body, r"unlocking_production_methods = \{\s*" + crew + r"\s*\}")
                self.assertIn("is_hidden_when_unavailable = yes", body)
                self.assertNotIn("unlocking_technologies", body)
                self.assertNotIn("replacement_if_valid", body)

    def test_the_bases_keep_their_staff(self):
        """The jobs are very attractive, or a base loses its people to others (China in the 2026 start, 2026-12-31)."""
        for crew in self.CREWS:
            with self.subTest(crew=crew):
                self.assertRegex(_block(METHODS, crew), r"unscaled = \{\s+building_job_attractiveness_mult = 5\n")

    def test_one_bill_for_the_whole_kit(self):
        for good in ("aeroplanes", "radios", "electronic_components"):
            self.assertIn(f"te_aw_buy = {{ GOOD = {good} BILL = aeroplanes }}", _block(EFFECTS, "te_aw_refresh_bases"))

    def test_what_a_wing_buys(self):
        """The design's figures a week: forming, standing by, flying raids."""
        crew = self.goods("pm_air_base")
        self.assertEqual(crew, {"aeroplanes": 10, "ammunition": 2, "radios": 2})
        self.assertEqual([self.goods(f"pm_air_base_fuel_{f}") for f in self.FUELS],
                         [{"oil": 4}, {"electricity": 6}, {"electricity": 10, "advanced_materials": 0.1},
                          {"electricity": 5, "antimatter": 0.1}])
        forming = {n: float(re.search(r"multiply = ([\d.]+)", _block(VALUES, f"te_aw_bill_{n}"))[1])
                   for n in ("aeroplanes", "ammunition")}
        self.assertEqual({n: f * crew[n] for n, f in forming.items()}, {"aeroplanes": 40, "ammunition": 10})
        planes = float(re.search(r"te_aw_part_raiding\s+multiply = ([\d.]+)", _block(VALUES, "te_aw_bill_aeroplanes"))[1])
        self.assertEqual(planes * crew["aeroplanes"], 5)
        raid = float(re.search(r"te_aw_part_raiding\s+multiply = ([\d.]+)", _block(VALUES, "te_aw_bill_ammunition"))[1])
        self.assertEqual(raid * crew["ammunition"], 25)
        for fuel, bill, standing, raiding in (("oil", "oil", 4, 29), ("hydrogen", "hydrogen", 6, 40),
                                              ("microfusion", "fusion", 10, 25)):
            with self.subTest(fuel=fuel):
                more = float(re.search(r"te_aw_part_raiding\s+multiply = ([\d.]+)",
                                       _block(VALUES, f"te_aw_bill_{bill}"))[1])
                self.assertAlmostEqual(standing * (1 + more), raiding, delta=0.01)


class RaidModel(unittest.TestCase):
    """The design's table (air_war.md, What a Year of Raids Does), from the script's own constants."""
    BIG = [9, 8, 7, 6, 6, 5, 5, 4, 4, 3, 3]
    SMALL = [4, 2, 1.5]

    def year(self, sent, home, levels, pops, radar=True, batteries=False, skill=1.0, guns=1.0, months=12):
        defense = home * _value("te_aw_wing_defense")
        defense += min(levels * _value("te_aw_base_weight"), _value("te_aw_base_cap"))
        if batteries:
            own = float(re.search(r"state_te_aw_ground_add = ([\d.]+)", _block(_read(
                "common/production_methods/extra_pms.txt"), "pm_missile_defense_battery"))[1])
            defense += min(levels * own, _value("te_aw_battery_cap"))
        defense *= (_value("te_aw_radar_mult") if radar else 1) * guns
        through = sent * skill / (sent * skill + defense)
        rate = min(_value("te_aw_loss_max"), _value("te_aw_loss_floor") + _value("te_aw_loss_ratio") * defense / (sent * skill))
        cap = through * (_value("te_aw_battery_mult") if batteries else 1)
        damage = [0.0] * len(pops)
        for _ in range(months):
            left = sent * skill
            for i in sorted(range(len(pops)), key=lambda i: -(1 - damage[i]) * pops[i]):
                need = max(1, pops[i])
                if left > 0 and cap - damage[i] > _value("te_aw_room_min"):
                    use = min(left, need)
                    left -= use
                    damage[i] += min(cap - damage[i], _value("te_aw_hit_full") * through * use / need)
            damage = [d * KEEP_WAR for d in damage]
        full = -_modifier("te_aw_industry_damage_modifier")["building_group_bg_manufacturing_throughput_add"] * 100
        lost = sum(d * p for d, p in zip(damage, pops)) / sum(pops)
        return round(through * 100), round(lost * full), round(max(damage) * full), round(rate * sent * 12)

    def test_the_table(self):
        for args, row in (((20, 20, 10, self.BIG), (44, 19, 43, 17)), ((40, 13, 10, self.BIG), (69, 56, 66, 18)),
                          ((20, 0, 10, self.SMALL), (80, 77, 77, 7)), ((20, 0, 30, self.SMALL), (57, 55, 55, 12)),
                          ((40, 0, 0, self.BIG), (100, 92, 96, 10)), ((100, 0, 0, self.SMALL), (100, 96, 96, 24)),
                          ((1, 100, 10, self.BIG), (1, 0, 0, 6))):
            with self.subTest(args=args[:3]):
                self.assertEqual(self.year(*args), row)

    def test_missile_batteries(self):
        self.assertEqual(self.year(20, 0, 30, self.SMALL, batteries=True), (40, 19, 19, 19))


class DevastationTests(unittest.TestCase):
    def year(self, through, of_raid=1.0):
        """A state's devastation after a year of full raids whose part of_raid falls on the city (vanilla: 0.04 a day
        of decay, faster the worse it is)."""
        damage = city = devastation = 0.0
        for _ in range(12):
            done = min(through - damage, _value("te_aw_hit_full") * through)
            damage = (damage + done) * KEEP_WAR
            on_city = min(through - city, done * of_raid)
            city = (city + on_city) * KEEP_WAR
            devastation = max(0, devastation + on_city * _value("te_aw_devastation_full")
                              - 1.2 * (1 + 3 * devastation / 100))
        return devastation

    def test_city_raids_leave_a_state_devastated_and_others_hardly(self):
        """10 to 15% after a year of heavy raids on cities (owner, 2026-12-29), next to nothing lasting from the rest."""
        self.assertTrue(10 <= self.year(0.8) <= 15, self.year(0.8))
        self.assertLess(self.year(0.8, 0.3), 5)

    def test_it_comes_from_the_city_damage_alone(self):
        hit = _block(EFFECTS, "te_aw_hit_state")
        self.assertEqual(EFFECTS.count("add_devastation = "), 1)
        self.assertEqual(hit.count("name = te_aw_hc value = local_var:te_aw_done"), 2)
        self.assertIn("te_aw_devastate = yes", hit)


class ThisWarTests(unittest.TestCase):
    def test_theirs_counts_our_own_raids(self):
        self.assertIn("scope:te_aw_a = { te_aw_count_downed = yes }", _block(EFFECTS, "te_aw_lose_interceptors"))
        self.assertIn("scope:te_aw_e = { te_aw_count_downed = yes }", _block(EFFECTS, "te_aw_air_battle"))
        self.assertIn("name = te_aw_k_dead add", _block(EFFECTS, "te_aw_kill_share"))
        self.assertIn("name = te_aw_k_states target", _block(EFFECTS, "te_aw_hit_state"))
        for value in ("te_aw_w_k_n_measure", "te_aw_w_k_ind_measure", "te_aw_w_k_rail_measure"):
            self.assertIn("variable = te_aw_k_states", _block(VALUES, value))

    def test_each_line_has_both_figures(self):
        for row in ("dead", "lost", "crew", "states", "ind", "rail"):
            for part in ("", "_ours", "_theirs", "_tt"):
                key = f"te_aw_war_{row}{part}"
                with self.subTest(key=key):
                    self.assertIn(f'"{key}"', PANEL)
                    for value in re.findall(r"ScriptValue\('(\w+)'\)", _text(key)):
                        self.assertIn(f"\n{value} = {{", VALUES)


class ReactorTests(unittest.TestCase):
    def test_only_a_running_reactor_in_a_country_without_a_meltdown(self):
        self.assertIn("NOT = { has_modifier = te_aw_reactors_shut_modifier }", _block(TRIGGERS, "te_aw_reactor_runs"))
        risk = _block(EFFECTS, "te_aw_rx_risk")
        self.assertIn("te_aw_reactor_runs = yes", risk)
        self.assertIn("te_aw_has_meltdown = no", risk)
        # Set for every mission, before anything else overwrites what the raid did.
        self.assertEqual(_block(EFFECTS, "te_aw_hit_state").count("name = te_aw_rx_hit value = local_var:te_aw_done"), 2)

    def test_the_text_says_the_chance_of_a_full_raid(self):
        full = _value("te_aw_hit_full") * _value("te_aw_rx_melt")
        self.assertAlmostEqual(full, 3)
        self.assertLess(full * 1.6, 5)
        for key in ("te_aw_rx_ours_tt", "te_aw_rx_foe_tt"):
            self.assertIn("#v 3%#! to #v 5%#!", _text(key))
        self.assertIn(f"#N {_value('te_aw_rx_infamy'):.0f}#!", _text("te_aw_rx_foe_tt"))

    def test_the_order_runs_out_and_is_never_lifted_early(self):
        self.assertEqual(EFFECTS.count("remove_modifier = te_aw_reactors_shut_modifier"), 1)
        self.assertNotIn("remove_modifier", _block(SGUIS, "te_aw_reactors_sgui"))
        self.assertIn("name = te_aw_reactors_shut_modifier months = 2", _block(EFFECTS, "te_aw_rx_shut_down"))

    def test_a_players_order_outlasts_a_war_without_bases(self):
        end = " ".join(_block(EFFECTS, "te_aw_end").split())
        self.assertIn("limit = { OR = { is_ai = yes te_air_war_on = no } } remove_variable = te_aw_rx_shut }", end)

    def test_the_program_panel_leaves_the_bombing_out_of_foreign_help(self):
        shown = _block(_read("common/script_values/extra_script_values.txt"), "nuclear_program_display_aid_bonus")
        cut = -_modifier("te_aw_slowed_program_modifier")["country_nuclear_program_progress_mult"]
        self.assertIn(f"multiply = {cut * 100:.0f}", shown)


class PaceTests(unittest.TestCase):
    def test_damage_builds_over_months_and_a_quiet_one_gives_little_back(self):
        damage, months = 0.0, 0
        while damage < 0.85:
            damage = min(0.85, damage * KEEP_WAR + _value("te_aw_hit_full") * 0.85)
            months += 1
        self.assertEqual(months, 8)
        self.assertGreaterEqual(0.85 * KEEP_WAR, 0.81)

    def test_the_texts_say_what_a_state_repairs(self):
        self.assertIn(f"repairs {1 - KEEP_WAR:.0%} of its damage a month at war, and {1 - KEEP_PEACE:.0%} in peace",
                      _text("te_aw_row_hurt_tt"))
        self.assertIn(f"repairs {1 - KEEP_WAR:.0%} of its damage a month at war", _text("te_aw_row_raid_1_tt"))


class SeveralWarsTests(unittest.TestCase):
    """An ally in one war helps against no enemy in another (2026-12-29)."""

    def test_bases_and_interceptors_count_against_a_shared_enemy_alone(self):
        side = _block(EFFECTS, "te_aw_mark_side_against")
        self.assertRegex(side, r"every_cobelligerent_in_war = \{\s+limit = \{ has_war_with = scope:te_aw_e \}\s+te_aw_mark_bases")
        self.assertLess(side.index("te_aw_forget_near"), side.index("te_aw_mark_bases"))
        self.assertIn("has_war_with = $FOE$", _block(EFFECTS, "te_aw_mark_allies"))
        self.assertNotIn("te_aw_mark_allies = yes", EFFECTS)

    def test_every_list_marked_is_forgotten(self):
        marked = set(re.findall(r"add_to_temporary_list = (\w+)", EFFECTS))
        self.assertEqual(marked, set(re.findall(r"remove_from_list = (\w+)", _block(EFFECTS, "te_aw_forget_near"))))


class OneForceTests(unittest.TestCase):
    """All who bomb a country in a month are one force against its defense (owner, 2026-12-29)."""

    def test_the_raid_the_losses_and_the_panel_count_everyone(self):
        for value in ("te_aw_through_now", "te_aw_loss_rate"):
            self.assertIn("te_aw_all_sent", _block(VALUES, value))
            self.assertNotIn("te_aw_sent_now", _block(VALUES, value))
        for column in ("lo", "mid", "hi"):
            self.assertEqual(_block(VALUES, f"te_aw_p_through_{column}").count("add = te_aw_with_now"), 2)
            self.assertIn("add = te_aw_with_now", _block(VALUES, f"te_aw_p_lost_{column}"))
        for effect in ("te_aw_raid_enemy", "te_aw_forecast_enemy", "te_aw_score_enemies"):
            body = _block(EFFECTS, effect)
            self.assertLess(body.index("te_aw_note_with = yes"), body.index("name = te_aw_plan"))

    def test_splitting_an_attack_changes_nothing(self):
        """Five raids of 10 against 40: the damage cap, the bombers and the interceptors lost are one raid of 50's."""
        defense, floor, ratio = 40, _value("te_aw_loss_floor"), _value("te_aw_loss_ratio")

        def raid(own, everyone):
            rate = floor + ratio * defense / everyone
            return own * rate, own * rate * _value("te_aw_duel") * everyone / defense
        five = [sum(x) for x in zip(*[raid(10, 50)] * 5)]
        for split, whole in zip(five, raid(50, 50)):
            self.assertAlmostEqual(split, whole)

    def test_auto(self):
        self.assertIn("set_variable = te_aw_manual", _block(EFFECTS, "te_aw_next_enemy"))
        self.assertIn("te_aw_is_auto = yes", _block(EFFECTS, "te_aw_find_enemies"))
        self.assertIn("te_aw_is_auto = yes", _block(EFFECTS, "te_aw_forecast_again"))
        self.assertIn(f"better by #v {_value('te_aw_score_keep') - 1:.0%}#!", _text("te_aw_auto_on_tt"))


class SpareWingsTests(unittest.TestCase):
    """Wings with nothing left to hit go on to a second enemy in the same month (owner, 2026-12-29)."""

    def test_the_second_raid_counts_the_spare_wings_alone(self):
        for value, over in (("te_aw_sent_now", "te_aw_over_now"), *((f"te_aw_sent_{k}", f"te_aw_over_{k}_now") for k in MISSIONS)):
            self.assertRegex(_block(VALUES, value), rf"has_variable = te_aw_on_second \}}\s+value = {over}")
        self.assertIn("value = te_aw_sent_now", _block(EFFECTS, "te_aw_air_battle").split("name = te_aw_down")[1])

    def test_the_flag_never_outlives_the_second_raid(self):
        """While it stands, every reader takes the spare wings for the whole force."""
        for effect in ("te_aw_raid", "te_aw_forecast", "te_aw_pick_second"):
            body = _block(EFFECTS, effect)
            self.assertEqual(body.count("set_variable = te_aw_on_second"), 1)
            self.assertEqual(body.count("remove_variable = te_aw_on_second"), 1)
            self.assertLess(body.index("set_variable = te_aw_on_second"), body.index("remove_variable = te_aw_on_second"))

    def test_the_first_enemy_gets_its_place_back(self):
        """te_aw.2 names it, and the panel's table reads its raiders."""
        for effect in ("te_aw_raid", "te_aw_forecast"):
            body = _block(EFFECTS, effect)
            self.assertLess(body.index("remove_variable = te_aw_on_second"),
                            body.index("var:te_aw_enemy = { save_scope_as = te_aw_e }"))
        self.assertIn("name = te_aw_with value = local_var:te_aw_first_with", _block(EFFECTS, "te_aw_forecast"))

    def test_the_raided_count_a_spare_raid_as_what_it_is(self):
        self.assertIn("var:te_aw_second ?= $WHOM$", _block(TRIGGERS, "te_aw_bombs"))
        for value in ("te_aw_with_us", "te_aw_p_raid_measure", "te_aw_raid_on_us"):
            self.assertIn("value = te_aw_over_now", _block(VALUES, value))

    def test_the_text_says_when_they_go(self):
        least = _value("te_aw_second_through_min")
        self.assertIn(f"at least #v {least:.0%}#! of them", _text("te_aw_second_tt"))
        self.assertEqual(least, 0.5)
        self.assertIn("at least half of them", _text("te_aw_how_raids"))

    def test_a_small_second_enemy_is_raided_too(self):
        """100 wings against 60 million people and 25 points of defense leave enough for a country of 7.5 million."""
        def raid(sent, defense, damage, pops):
            through, left = sent / (sent + defense), sent
            for _ in range(3):
                for i in sorted(range(len(pops)), key=lambda i: -(1 - damage[i]) * pops[i]):
                    need = max(1, pops[i])
                    if left > 0.01 and through - damage[i] > _value("te_aw_room_min"):
                        use = min(left, need)
                        left -= use
                        damage[i] += min(through - damage[i], _value("te_aw_hit_full") * through * use / need)
            return left
        big, small = [0.0] * len(RaidModel.BIG), [0.0] * len(RaidModel.SMALL)
        rate = _value("te_aw_loss_floor") + _value("te_aw_loss_ratio") * 25 / 100
        for _ in range(24):
            spare = raid(100, 25, big, RaidModel.BIG) * (1 - rate)
            if spare >= 1 and spare / (spare + 2) >= _value("te_aw_second_through_min"):
                raid(spare, 2, small, RaidModel.SMALL)
            big, small = ([d * KEEP_WAR for d in x] for x in (big, small))
        self.assertGreater(min(big), 0.7)
        self.assertGreater(min(small), 0.8)


class WarNewsTests(unittest.TestCase):
    def test_a_war_that_begins_or_ends_updates_the_players(self):
        text = _read("common/on_actions/te_air_war_on_actions.txt")
        for hook in ("on_diplo_play_war_start", "on_revolution_start", "on_secession_start", "on_war_end",
                     "on_capitulation"):
            self.assertIn("te_aw_war_news", _block(text, hook))
        self.assertIn("id = te_aw.4 days = 1", _block(text, "te_aw_war_news"))
        self.assertIn("te_aw_war_changed = yes", _block(EVENTS, "te_aw.4"))
        # It flies nothing: the raids are the month's.
        body = _block(EFFECTS, "te_aw_war_changed")
        for monthly in ("te_aw_raid", "te_aw_form_wings", "te_aw_count_terror", "te_aw_war_month"):
            self.assertNotIn(monthly, body)


class TollTests(unittest.TestCase):
    """Precise raids on industry killed nobody: each was under the lowest step (owner's game, 2026-12-30)."""

    def deaths(self, hits):
        steps = [tuple(map(float, m)) for m in re.findall(
            r"te_aw_d >= ([\d.]+) \}\s+te_aw_kill_share = \{ SHARE = ([\d.]+) \}", _block(EFFECTS, "te_aw_kill_people"))]
        self.assertEqual(len(steps), 6)
        full, toll, dead = _value("te_aw_deaths_full"), 0.0, 0.0
        for hit in hits:
            toll += hit
            share = next((s for at, s in steps if toll * full >= at), 0)
            self.assertLessEqual(share, toll * full)
            toll -= share / full
            dead += share
        return dead

    def test_small_hits_add_up(self):
        for hits in ([0.0004] * 60, [0.002] * 24, [0.012] + [0.002] * 12, [0.07] * 8, [0.24, 0.24, 0.1]):
            with self.subTest(hits=hits[:2]):
                self.assertAlmostEqual(self.deaths(hits), sum(hits) * _value("te_aw_deaths_full"), delta=0.0005 if hits[0] < 0.1 else 0.001)

    def test_the_state_keeps_the_rest(self):
        self.assertIn("name = te_aw_toll add = local_var:te_aw_d", _block(EFFECTS, "te_aw_kill_people"))
        self.assertIn("name = te_aw_toll", _block(EFFECTS, "te_aw_kill_share"))


class FlowedLineTests(unittest.TestCase):
    def test_no_line_of_a_panel_is_anchored(self):
        """A vcenter anchor draws a line lower, over what follows (owner's game, 2026-12-30; gotcha #52)."""
        gui = _read("gui/journal_entry_widgets/te_political_violence_widget.gui")
        line = gui[gui.index("type te_ct_line"):gui.index("type te_ct_text")]
        self.assertNotIn("parentanchor", line)
        for name in ("air_war", "political_violence", "rebellions", "resistance"):
            stack = []
            text = _read(f"gui/journal_entry_widgets/te_{name}_widget.gui")
            for row in text.splitlines():
                code = re.sub(r'"[^"]*"', '""', row).split("#")[0]
                if "te_ct_text = {" in code and "}" not in code:
                    self.assertFalse(stack and stack[-1], f"{name}: {row.strip()} in a vertical flow")
                if "direction = vertical" in code and stack:
                    stack[-1] = True
                for c in code:
                    if c == "{":
                        stack.append("te_aw_panel =" in code or "te_ct_panel =" in code)
                    elif c == "}":
                        stack.pop()


class MissionTests(unittest.TestCase):
    """A share of the wings for each of industry, railways and cities; the rest are Home Defense (owner, 2026-12-29)."""

    def splits(self, effect):
        return [dict(re.findall(r"(\w+) = (\S+)", call)) for call in
                re.findall(r"te_aw_set_split = \{ (.*?) \}", _block(EFFECTS, effect))]

    def part(self, token):
        return float(token) if re.fullmatch(r"[\d.]+", token) else _value(token)

    def test_the_ais_parts_make_one_whole(self):
        for effect, count in (("te_aw_ai_choose", 4), ("te_aw_ai_peace", 1)):
            splits = self.splits(effect)
            self.assertEqual(len(splits), count)
            for split in splits:
                whole = sum(self.part(split[k]) for k in ("IND", "RAIL", "CITY"))
                self.assertEqual(whole, 0 if split["ALL"] == "0" else 1, split)

    def test_the_missions_share_the_bombers_there_are(self):
        for kind in MISSIONS:
            on = " ".join(_block(VALUES, f"te_aw_on_{kind}").split())
            self.assertIn(f"value = te_aw_bomber_wings multiply = te_aw_share_{kind} divide = {{ value = te_aw_share_now", on)
            self.assertIn(f"value = te_aw_on_{kind}", _block(VALUES, f"te_aw_sent_{kind}"))
        for effect in ("te_aw_hit_states", "te_aw_forecast_states"):
            body = _block(EFFECTS, effect)
            self.assertIn("te_aw_aims_at = { KIND = $KIND$ }", body)
            self.assertIn("name = te_aw_force_left value = scope:te_aw_a.te_aw_sent_$KIND$", body)
        for effect in ("te_aw_raid_enemy", "te_aw_forecast_enemy", "te_aw_score_enemies"):
            self.assertEqual(re.findall(r"_states = \{ KIND = (\d) \}", _block(EFFECTS, effect)), ["1", "2", "3"])

    def test_all_fly_as_one_force(self):
        """The share that gets through and the losses read every bomber, once for each enemy raided."""
        raid = _block(EFFECTS, "te_aw_raid_enemy")
        self.assertEqual(raid.count("name = te_aw_plan value = te_aw_through_now"), 1)
        self.assertEqual(raid.count("te_aw_air_battle = yes"), 1)
        self.assertIn("value = te_aw_bomber_wings", _block(VALUES, "te_aw_sent_now"))

    def test_an_old_save_keeps_its_order(self):
        month = _block(EFFECTS, "te_aw_month")
        self.assertIn("ALL = te_aw_share_before IND = te_aw_before_1 RAIL = te_aw_before_2 CITY = te_aw_before_3", month)
        for var in OLD_VARS:
            self.assertLess(month.index("ALL = te_aw_share_before"), month.index(f"remove_variable = {var}\n"))

    def test_cities_are_ordered_anew_in_each_war(self):
        self.assertIn("name = te_aw_share_3 value = 0", _block(EFFECTS, "te_aw_end_war"))
        self.assertIn("te_aw_cities_forbidden = yes", _block(EFFECTS, "te_aw_month"))

    def test_the_split_reads_before_it_writes(self):
        """The cities' share goes to industry: read with both, before the cities' is zeroed."""
        body = _block(EFFECTS, "te_aw_set_split")
        self.assertEqual(re.findall(r"name = te_aw_share_(\d)", body), ["1", "2", "3"])


class TabTests(unittest.TestCase):
    MILITARY = _read("gui/panel_military.gui")
    GATES = _read("common/scripted_guis/te_system_tab_sguis.txt")

    def test_the_tab_opens_in_peace_and_the_entry_in_a_war(self):
        self.assertIn("te_aw_stands = yes", _block(self.GATES, "te_military_air_war_tab_sgui"))
        self.assertNotIn("has_journal_entry", _block(self.GATES, "te_military_air_war_tab_sgui"))
        self.assertIn("te_air_war_on = yes", _block(self.GATES, "te_military_air_war_tab_unlock_sgui"))
        self.assertIn("NOT = { has_variable = te_aw_war }", _block(ENTRY, "je_te_air_war").split("outcome = {")[1])
        for effect in ("te_aw_month", "te_aw_war_changed"):
            self.assertIn("add_journal_entry = { type = je_te_air_war }", _block(EFFECTS, effect))
        self.assertRegex(_block(EFFECTS, "te_aw_month"), r"has_variable = te_aw_war\s+NOT = \{ has_journal_entry")

    def test_a_wars_end_leaves_the_wings(self):
        """The entry ends with the war; the system ends only where it no longer stands."""
        self.assertRegex(_block(ENTRY, "je_te_air_war"), r"limit = \{ te_aw_stands = no \}\s+te_aw_end = yes")

    def test_the_entrys_button_opens_the_tab(self):
        self.assertIn("OpenPanelTab('military', 'te_air_war')", PANEL)
        self.assertEqual(self.MILITARY.count("SelectTab('te_air_war')"), 1)
        self.assertIn("te_aw_tab_body = {}", self.MILITARY)
        self.assertIn("te_tab_buttons_six = {", self.MILITARY)


class InfamyTests(unittest.TestCase):
    def test_infamy_follows_the_cities_share_alone(self):
        self.assertIn("value = te_aw_share_3", _block(VALUES, "te_aw_cities_infamy"))
        self.assertIn("limit = { local_var:te_aw_on_cities >= 1 }", _block(EFFECTS, "te_aw_raid"))

    def test_cities_alone_cost_infamy_and_less_than_fades(self):
        """Infamy fades by 5 a year (BASE_YEARLY_INFAMY_DECAY_RATE), so bombing alone never makes a country infamous."""
        self.assertLess(_value("te_aw_infamy_full") * 12, 5)
        # The other is a reactor broken open, once per meltdown (te_aw_rx_risk).
        self.assertEqual(re.findall(r"change_infamy = (\w+)", EFFECTS), ["te_aw_cities_infamy", "te_aw_rx_infamy"])
        for key in ("te_aw_industry_button_tt", "te_aw_rail_button_tt"):
            self.assertIn("costs no [concept_infamy]", _text(key))
        self.assertNotIn("costs no [concept_infamy]", _text("te_aw_cities_button_tt"))


class PanelTests(unittest.TestCase):
    """gui/journal_entry_widgets/te_air_war_widget.gui, its controls and its figures."""

    def test_each_mission_moves_by_5_and_with_shift_by_25(self):
        for way in ("less", "more"):
            for kind, name in MISSIONS.items():
                for step in (5, 25):
                    with self.subTest(way=way, mission=name, step=step):
                        more, less = (step, 0) if way == "more" else (0, step)
                        body = _block(SGUIS, f"te_aw_{name}_{way}_{step}_sgui")
                        self.assertIn(f"te_aw_move_share = {{ KIND = {kind} MORE = {more} LESS = {less} }}", body)
                        self.assertEqual("te_aw_cities_forbidden = no" in body, (way, name) == ("more", "cities"))
                self.assertIn(f"onshift = \"[GetScriptedGui('te_aw_{name}_{way}_25_sgui').Execute(", PANEL)
            self.assertIn("5% ", _text(f"te_aw_{way}_button_tt"))
            self.assertIn("Shift for 25%", _text(f"te_aw_{way}_button_tt"))
        # What is added comes out of Home Defense, and no more than it has.
        body = " ".join(_block(EFFECTS, "te_aw_move_share").split())
        self.assertIn("add = { value = te_aw_share_free max = $MORE$ }", body)
        self.assertIn("min = 0", body)

    def test_each_control_is_drawn_and_works_the_raid_out_after_the_click(self):
        names = set(re.findall(r"^(te_aw_\w+_sgui) = ", SGUIS, re.M))
        self.assertEqual(names, set(re.findall(r"GetScriptedGui\('(te_aw_\w+_sgui)'\)", PANEL)))
        for name in [n for n in names if "_less_" in n or "_more_" in n] + ["te_aw_next_enemy_sgui"]:
            with self.subTest(control=name):
                body = _block(SGUIS, name)
                self.assertIn("trigger_event = { id = te_aw.3 }", body.split("hidden_effect = {")[1])
                self.assertNotIn("te_aw_forecast", body)

    def test_the_damage_shown_is_the_modifiers(self):
        for row, modifier, line, unit in (
                ("te_aw_row_output", "te_aw_industry_damage_modifier", "building_group_bg_manufacturing_throughput_add", 100),
                ("te_aw_row_infra", "te_aw_rail_damage_modifier", "state_infrastructure_mult", 100),
                ("te_aw_row_railway", "te_aw_rail_damage_modifier", "building_railway_throughput_add", 100),
                ("te_aw_row_power", "te_aw_rail_damage_modifier", "building_group_bg_power_throughput_add", 100),
                ("te_aw_row_taxes", "te_aw_city_damage_modifier", "state_tax_collection_mult", 100),
                ("te_aw_row_sol", "te_aw_city_damage_modifier", "state_standard_of_living_add", 1)):
            with self.subTest(row=row):
                shown = float(re.search(r"multiply = ([\d.]+)", _block(VALUES, row))[1])
                self.assertAlmostEqual(shown, -_modifier(modifier)[line] * unit)
        lines = float(re.search(r"multiply = ([\d.]+)", _block(VALUES, "te_aw_row_lines"))[1])
        cut = re.search(r"^te_grid_bomb_cut = ([\d.]+)", _read("common/script_values/power_grid_values.txt"), re.M)
        self.assertAlmostEqual(lines, float(cut[1]) * 100)
        self.assertIn("100%", _text("te_aw_order_industry_does"))
        self.assertIn("80%", _text("te_aw_order_rail_does"))
        self.assertIn("25%", _text("te_aw_order_cities_does"))

    def test_the_table_uses_the_raids_own_rules(self):
        """The three columns are the script's through, loss and defense, at a setting."""
        for column, share in (("lo", "te_aw_share_lo"), ("mid", "te_aw_share_now"), ("hi", "te_aw_share_hi")):
            with self.subTest(column=column):
                self.assertIn(f"multiply = {share}", _block(VALUES, f"te_aw_p_sent_{column}"))
                lost = _block(VALUES, f"te_aw_p_lost_{column}")
                for value in ("te_aw_loss_ratio", "te_aw_loss_floor", "te_aw_loss_max", share):
                    self.assertIn(value, lost)
                defense = _block(VALUES, f"te_aw_p_defense_{column}")
                for value in ("te_aw_wing_defense", "te_aw_radar_mult", share):
                    self.assertIn(value, defense)

    def test_the_aircraft_named_are_the_ones_counted(self):
        self.assertEqual(re.findall(r"has_technology_researched = (\w+)", CUSTOM_LOC),
                         re.findall(r"has_technology_researched = (\w+)", _block(VALUES, "te_aw_tech_target")))

    def test_every_step_of_aircraft_has_its_short_name(self):
        """The panel picks it by te_aw_tech_target's value, so a step that moves must move there too."""
        steps = re.findall(r"value = ([\d.]+)", _block(VALUES, "te_aw_tech_target"))
        shown = re.findall(r"ScriptValue\('te_aw_tech_target'\), '\(CFixedPoint\)([\d.]+)' \)\]\"\s+text = \"(\w+)\"", PANEL)
        self.assertEqual(sorted(map(float, steps)), sorted(float(value) for value, _ in shown))
        for _, key in shown:
            self.assertTrue(_text(key))

    def test_lists_and_their_more_lines_agree(self):
        """Rows past te_aw_rows_max are counted in a line under the list."""
        for name in ("te_aw_p_next_1", "te_aw_p_next_2", "te_aw_p_next_3", "te_aw_p_hurt"):
            self.assertIn(f"GetList('{name}')", PANEL)
        self.assertEqual(EFFECTS.count("<= te_aw_rows_max"), 1)
        self.assertEqual(EFFECTS.count("local_var:te_aw_rows <= local_var:te_aw_rows_most"), 1)
        self.assertIn("subtract = te_aw_rows_max", _block(VALUES, "te_aw_p_hurt_more"))
        for kind in MISSIONS:
            self.assertIn(f"variable = te_aw_p_next_{kind}", _block(VALUES, f"te_aw_next_more_{kind}"))


class DisarmamentTests(unittest.TestCase):
    def test_treaties_take_the_base_with_the_military_base(self):
        for path in ("common/treaty_articles/107_dmz_and_disarmament.txt",
                     "common/scripted_effects/treaty_article_effects.txt",
                     "common/scripted_triggers/te_treaty_ai_demand_triggers.txt"):
            text = _read(path)
            for verb in ("has_building", "remove_building"):
                with self.subTest(file=path, verb=verb):
                    self.assertEqual(text.count(f"{verb} = building_air_base"),
                                     text.count(f"{verb} = building_military_base"))

    def test_none_is_built_in_a_demilitarized_zone(self):
        body = _block(_read("common/buildings/05_zz_te_air_base.txt"), "building_air_base")
        self.assertIn("NOT = { has_variable = has_demilitarized_zone }", body)


class BalanceTests(unittest.TestCase):
    def test_effectiveness_by_technology(self):
        body = _block(VALUES, "te_aw_tech_target")
        ladder = re.findall(r"has_technology_researched = (\w+) \}\s+value = ([\d.]+)", body)
        self.assertEqual([float(v) for _, v in ladder], [4, 2.5, 1.5, 0.75, 0.5])
        text = _text("concept_te_aw_effectiveness_desc")
        for tech, value in ladder:
            self.assertIn(f"${tech}$ by {float(value):.0%}", text)

    def test_figures_in_the_text(self):
        industry = _modifier("te_aw_industry_damage_modifier")["building_group_bg_manufacturing_throughput_add"]
        rail = _modifier("te_aw_rail_damage_modifier")["state_infrastructure_mult"]
        retraining = _modifier("te_aw_retraining_modifier")["country_te_aw_effectiveness_mult"]
        self.assertIn(f"#G {-industry:.0%}#!", _text("te_aw_industry_button_tt"))
        self.assertIn(f"#G {-rail:.0%}#!", _text("te_aw_rail_button_tt"))
        railway = _modifier("te_aw_rail_damage_modifier")["building_railway_throughput_add"]
        self.assertIn(f"#G {-railway:.0%}#!", _text("te_aw_rail_button_tt"))
        for key in ("te_aw_doctrine_multirole_tt", "te_aw_doctrine_specialized_tt"):
            self.assertIn(f"falls by #R {-retraining:.0%}#!", _text(key))
        goods = _block(VALUES, "te_aw_doctrine_goods")
        self.assertIn("add = 0.4", goods)
        self.assertIn("value = 1.15", goods)
        self.assertIn("#R 40%#! more goods, or #R 15%#!", _text("te_aw_doctrine_multirole_tt"))
        self.assertIn(f"#G {1 - _value('te_aw_shelter_mult'):.0%}#!", _text("te_aw.1.a_tt"))
        self.assertIn(f"{_value('te_aw_region_share'):.0%} of its damage", _text("concept_te_aw_campaign_desc"))
        self.assertIn(f"from {_value('te_aw_loss_floor'):.0%} to {_value('te_aw_loss_max'):.0%} a month",
                      _text("concept_te_aw_wing_desc"))

    def test_bombed_cities_never_raise_war_support(self):
        """From -3 a week times the damage to -1 after a year."""
        body = _block(VALUES, "te_aw_terror_support")
        self.assertRegex(body, r"divide = 6\s+subtract = 3\s+max = -1")
        self.assertIn("by 67% less after a year", _text("te_aw_cities_button_tt"))


if __name__ == "__main__":
    unittest.main()
