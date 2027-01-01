"""The Satellite Network and the campaign against one (docs/systems/mod_systems/satellites.md): the design's figures,
worked out from the script's own numbers, and the wiring the engine never complains about."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(path):
    return re.sub(r"#[^\n]*", "", (ROOT / path).read_text(encoding="utf-8-sig"))


def block(text, name):
    start = re.search(rf"(?m)^{name} = \{{", text).start()
    return " ".join(text[start:text.index("\n}", start) + 2].split())


VALUES = read("common/script_values/te_satellite_values.txt")
EFFECTS = read("common/scripted_effects/te_satellite_effects.txt")
N = {k: float(v) for k, v in re.findall(r"(?m)^(te_sat_\w+) = ([\d.]+)\s*$", VALUES)}


def ladder(name, word):
    return {t: int(n) for t, n in re.findall(
        rf"has_technology_researched = (\w+) \}} {word} = (\d+) \}}", block(VALUES, name))}


ATTACK = ladder("te_sat_attack", "add")
DEFENSE = {"": 1, **ladder("te_sat_defense", "value")}


def share(attack, defense):
    return attack / (attack + defense)


class Figures(unittest.TestCase):
    def test_the_technologies_add_up_to_a_hundred(self):
        era = {}
        for path in (ROOT / "common/technology/technologies").glob("era_*.txt"):
            text = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))
            for n in re.findall(r"country_te_satellite_ceiling_add = (\d+)", text):
                era[int(path.stem[4:])] = era.get(int(path.stem[4:]), 0) + int(n)
        self.assertEqual(era, {7: 20, 8: 5, 9: 10, 10: 15, 11: 20, 12: 15, 13: 15})
        self.assertEqual(sum(era.values()), 100)

    def test_attack_and_defense(self):
        self.assertEqual(ATTACK, {"guided_missiles": 1, "missile_defense_systems": 2, "directed_energy_weapons": 4,
                                  "orbital_weapon_platforms": 8})
        self.assertEqual(DEFENSE, {"": 1, "missile_defense_systems": 2, "directed_energy_defenses": 4,
                                   "orbital_weapon_platforms": 8})
        self.assertEqual(share(1, 1), 0.5)
        self.assertAlmostEqual(share(1, 8), 0.11, 2)   # an old country barely scratches an advanced one
        self.assertAlmostEqual(share(8, 1), 0.89, 2)

    def left(self, attack, defense, months):
        """The network as a share of its ceiling, with free replacement alone."""
        net = 1 - share(attack, defense)
        for _ in range(months):
            net = min(1, net + N["te_sat_regain_share"])
            net *= 1 - share(attack, defense) * N["te_sat_campaign_share"]
        return net

    def test_a_campaign_of_two_years(self):
        self.assertAlmostEqual(self.left(1, 1, 12), 0.33, delta=0.04)
        self.assertAlmostEqual(self.left(1, 1, 24), 0.31, delta=0.04)
        self.assertGreater(self.left(1, 8, 12), 0.95)

    def test_holding_a_network_costs_both_sides_the_same(self):
        for ceiling in (20, 70, 85):
            lost = ceiling * 0.5 * N["te_sat_campaign_share"] - ceiling * N["te_sat_regain_share"]
            self.assertAlmostEqual(lost * N["te_sat_units_per_point"], ceiling * N["te_sat_campaign_units_per_point"])

    def test_what_it_gives_at_a_hundred(self):
        self.assertAlmostEqual(1 + 100 * N["te_sat_air_per_point"], 1.5)
        unit = block(read("common/static_modifiers/te_orbital_debris_modifiers.txt"), "te_sat_network")
        for field in ("unit_army_offense_mult", "unit_army_defense_mult", "building_electrics_industry_throughput_add"):
            self.assertIn(f"{field} = 0.002 ", unit)  # the hovers print 0.2% a point (te_sat_d_army)
        self.assertIn("multiply = 0.2 ", block(VALUES, "te_sat_d_army"))
        # cities: 1% less a point to 50, half that after
        for use, cut in ((20, 0.2), (50, 0.5), (100, 0.75)):
            self.assertAlmostEqual((max(use - 50, 0) * -0.5 + use) / 100, cut)


class Wiring(unittest.TestCase):
    def test_what_goes_up_was_bought_first(self):
        """The month's launches are the last order, which the Seat of Government has bought since."""
        actions = block(read("common/on_actions/te_seat_on_actions.txt"), "te_seat_monthly_on_action")
        self.assertLess(actions.index("te_sat_monthly = yes"), actions.index("te_seat_monthly = yes"))
        month = block(EFFECTS, "te_sat_monthly")
        self.assertLess(month.index("value = te_sat_net_next"), month.index("name = te_sat_order value = te_sat_order_wanted"))
        self.assertNotIn("te_sat_order value", read("common/scripted_guis/te_orbital_debris_sguis.txt"))

    def test_the_seat_buys_it(self):
        self.assertIn("goods_input_launch_capacity_add = 1 ",
                      block(read("common/production_methods/te_seat_of_government_pms.txt"), "pm_te_seat_of_government"))
        self.assertIn("subtract = 1 }", block(VALUES, "te_seat_launch_mult"))
        self.assertIn("name = te_seat_launch_purchase multiplier = -1",
                      read("common/on_actions/te_seat_on_actions.txt"))

    def test_the_network_modifier_has_one_site(self):
        sites = [path for folder in ("common", "events") for path in (ROOT / folder).rglob("*.txt")
                 if "add_modifier = { name = te_sat_network" in path.read_text(encoding="utf-8-sig")]
        self.assertEqual([p.name for p in sites], ["te_satellite_effects.txt"])
        refresh = block(EFFECTS, "te_sat_refresh")
        self.assertLess(refresh.index("remove_modifier = te_sat_network"), refresh.index("add_modifier"))

    def test_an_opening_strike_comes_once_a_war(self):
        strike = block(EFFECTS, "te_asat_strike_effect")
        self.assertIn("add_to_variable_list = { name = te_sat_struck target = scope:te_asat_target }", strike)
        self.assertLess(strike.index("target = scope:te_asat_target } } }"), strike.index("te_sat_hit = yes"))

    def test_the_debris_tally_rolls_by_the_year_and_not_by_a_month(self):
        self.assertNotRegex(EFFECTS, r"\bmonth = ")
        self.assertIn("year > var:te_sat_debris_of", block(EFFECTS, "te_sat_debris_roll"))
        hit = block(EFFECTS, "te_sat_hit")
        self.assertLess(hit.index("te_sat_debris_roll = yes"), hit.index("name = te_sat_debris_year add"))

    def test_notices_can_be_switched_off(self):
        for name in ("te_sat_campaign_notice", "te_debris_climb_notice"):
            before = EFFECTS[:EFFECTS.index(f"post_notification = {name}")]
            self.assertIn("te_pop_now_debris < 2", before[-300:])

    def test_the_systems_that_lean_on_it_read_it(self):
        self.assertIn("multiply = te_sat_air_factor", block(read("common/script_values/te_air_war_values.txt"), "te_aw_effectiveness"))
        self.assertIn("multiply = te_sat_city_factor", block(read("common/script_values/te_air_war_values.txt"), "te_aw_stray"))
        self.assertEqual(read("common/script_values/nuclear_deterrence_values.txt").count("multiply = te_sat_share_up"), 2)
        self.assertEqual(read("events/nuclear_incident_events.txt").count("te_sat_share_up >= "), 4)


if __name__ == "__main__":
    unittest.main()
