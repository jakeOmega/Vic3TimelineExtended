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
BUTTONS = _read("common/scripted_buttons/te_air_war_buttons.txt")
ENTRY = _read("common/journal_entries/je_te_air_war.txt")
EVENTS = _read("events/te_air_war_events.txt")
METHODS = _read("common/production_methods/te_air_base_pms.txt")
WAR_SUPPORT = _read("common/script_values/zz_te_war_support_injections.txt")
LOC = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))
STATE_VARS = {"te_aw_ind", "te_aw_rail", "te_aw_city", "te_aw_rng", "te_aw_seen"}


def _value(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)\s*$", VALUES, re.M)[1])


def _modifier(name):
    return {k: float(v) for k, v in re.findall(r"^\t(\w+) = (-?[\d.]+)$", _block(MODIFIERS, name), re.M)}


def _text(key):
    return re.search(rf'^ {re.escape(key)}:0 "(.*)"$', LOC, re.M)[1]


class TeardownTests(unittest.TestCase):
    def test_every_way_in_reads_the_rule(self):
        self.assertIn("te_air_war_enabled", _block(TRIGGERS, "te_air_war_on"))
        for name in ("te_aw_runs", "te_aw_stands"):
            with self.subTest(trigger=name):
                self.assertIn("te_air_war_on = yes", _block(TRIGGERS, name))

    def test_the_rule_is_off_by_default(self):
        rules = _read("common/game_rules/extra_game_rules.txt")
        self.assertIn("default = te_air_war_disabled", _block(rules, "te_air_war_rule"))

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
        used = set(re.findall(r"(?<!global_)(?<!local_)\bset_variable = (?:\{\s+name = )?(te_aw_\w+)",
                              EFFECTS + BUTTONS + EVENTS))
        end = _block(EFFECTS, "te_aw_end")
        for effect in ("te_aw_end_war", "te_aw_clear_last_month", "te_aw_clear_forecast"):
            self.assertIn(f"{effect} = yes", end)
            end += _block(EFFECTS, effect)
        cleared = set(re.findall(r"remove_variable = (te_aw_\w+)", end))
        lists = set(re.findall(r"add_to_variable_list = \{ name = (te_aw_\w+)", EFFECTS))
        self.assertEqual(lists, set(re.findall(r"clear_variable_list = (te_aw_\w+)", end)))
        self.assertEqual(used - STATE_VARS, cleared)

    def test_a_state_drops_its_damage_with_the_rule(self):
        body = _block(EFFECTS, "te_aw_state_month")
        self.assertIn("te_air_war_on = no", body)
        for var in STATE_VARS - {"te_aw_rng", "te_aw_seen"}:
            self.assertIn(f"remove_variable = {var}", body)


class ModifierTests(unittest.TestCase):
    def test_one_site_each_and_dropped_first(self):
        names = [n for n in re.findall(r"^(te_aw_\w+_modifier) = \{", MODIFIERS, re.M) if "_buys_" not in n]
        self.assertEqual(len(names), 5)
        for name in names:
            with self.subTest(modifier=name):
                self.assertEqual(EFFECTS.count(f"name = {name}\n"), 1)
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
        self.assertIn("is_war_participant = scope:te_aw_ws_bomber", before[-300:])


class AirBaseTests(unittest.TestCase):
    BUILDING = _read("common/buildings/05_zz_te_air_base.txt")
    CREWS = ("pm_air_base", "pm_air_base_jets", "pm_air_base_stealth")
    FUELS = ("oil", "hydrogen", "microfusion", "antimatter")

    def goods(self, method):
        return {g: float(v) for g, v in re.findall(r"goods_input_(\w+)_add = ([\d.]+)", _block(METHODS, method))}

    def test_hidden_with_the_rule_and_built_by_governments(self):
        body = _block(self.BUILDING, "building_air_base")
        self.assertRegex(body, r"potential = \{\s*te_air_war_on = yes\s*\}")
        self.assertIn("te_aw_may_build_base = yes", body)
        self.assertRegex(body, r"can_build_private = \{\s*always = no\s*\}")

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
        for method in ("pm_air_base", *(f"pm_air_base_fuel_{f}" for f in self.FUELS)):
            lines |= set(self.goods(method))
        self.assertEqual(lines, set(re.findall(r"^te_aw_buys_(\w+)_modifier = ", MODIFIERS, re.M)))
        self.assertEqual(lines, set(re.findall(r"te_aw_buy = \{ GOOD = (\w+)", EFFECTS)))
        stored = set(re.findall(r"set_variable = \{ name = te_aw_m_(\w+) ", EFFECTS))
        self.assertEqual(stored, set(re.findall(r"BILL = (\w+) \}", EFFECTS)))

    def test_what_a_wing_buys(self):
        """The design's figures a week: forming, standing by, flying raids."""
        crew = self.goods("pm_air_base")
        self.assertEqual(crew, {"aeroplanes": 4, "ammunition": 2, "radios": 2})
        self.assertEqual([self.goods(f"pm_air_base_fuel_{f}") for f in self.FUELS],
                         [{"oil": 4}, {"electricity": 6}, {"electricity": 10, "advanced_materials": 0.1},
                          {"electricity": 5, "antimatter": 0.1}])
        forming = {n: float(re.search(r"multiply = ([\d.]+)", _block(VALUES, f"te_aw_bill_{n}"))[1])
                   for n in ("aeroplanes", "ammunition", "radios")}
        self.assertEqual({n: f * crew[n] for n, f in forming.items()}, {"aeroplanes": 40, "ammunition": 10, "radios": 10})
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

    def year(self, sent, home, levels, pops, radar=True):
        defense = home * _value("te_aw_wing_defense")
        defense += min(levels * _value("te_aw_base_weight"), _value("te_aw_base_cap"))
        defense *= _value("te_aw_radar_mult") if radar else 1
        through = sent / (sent + defense)
        rate = min(_value("te_aw_loss_max"), _value("te_aw_loss_floor") + _value("te_aw_loss_ratio") * defense / sent)
        damage = [0.0] * len(pops)
        for _ in range(12):
            left = sent
            for i in sorted(range(len(pops)), key=lambda i: -(1 - damage[i]) * pops[i]):
                need = max(1, pops[i])
                if left > 0 and through - damage[i] > _value("te_aw_room_min"):
                    use = min(left, need)
                    left -= use
                    damage[i] += min(through - damage[i], _value("te_aw_hit_full") * through * use / need)
            damage = [d * 0.9 for d in damage]
        lost = sum(d * p for d, p in zip(damage, pops)) / sum(pops) / 2
        return round(through * 100), round(lost * 100), round(max(damage) * 50), round(rate * sent * 12)

    def test_the_table(self):
        for args, row in (((20, 20, 10, self.BIG), (44, 11, 20, 17)), ((40, 13, 10, self.BIG), (69, 27, 31, 18)),
                          ((20, 0, 10, self.SMALL), (80, 36, 36, 7)), ((20, 0, 30, self.SMALL), (57, 26, 26, 12)),
                          ((40, 0, 0, self.BIG), (100, 44, 45, 10)), ((100, 0, 0, self.SMALL), (100, 45, 45, 24)),
                          ((1, 100, 10, self.BIG), (1, 0, 0, 6))):
            with self.subTest(args=args[:3]):
                self.assertEqual(self.year(*args), row)


class InfamyTests(unittest.TestCase):
    def test_cities_alone_cost_infamy_and_less_than_fades(self):
        """Infamy fades by 5 a year (BASE_YEARLY_INFAMY_DECAY_RATE), so bombing alone never makes a country infamous."""
        self.assertLess(_value("te_aw_infamy_per_effort") * _value("te_aw_effort_max") * 12, 5)
        self.assertEqual(EFFECTS.count("change_infamy"), 1)
        for key in ("te_aw_industry_button_tt", "te_aw_rail_button_tt"):
            self.assertIn("costs no [concept_infamy]", _text(key))
        self.assertNotIn("costs no [concept_infamy]", _text("te_aw_cities_button_tt"))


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
