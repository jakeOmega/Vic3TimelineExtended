"""Modern wars (docs/systems/mod_systems/war.md, "Modern Wars"): the draft the modern weapon technologies take away, drones on the
defense, General Mobilization, home soil and collapse, and missile batteries against bombers. The two wars the owner asked for, an
even one that lasts and a lopsided one that is over quickly (2026-12-31), are run here on the script's own numbers."""

import json
import re
import unittest
from pathlib import Path

from test_proxy_war import _block, _read

VALUES = _read("common/script_values/te_modern_war_values.txt")
TRIGGERS = _read("common/scripted_triggers/te_modern_war_triggers.txt")
EFFECTS = _read("common/scripted_effects/te_modern_war_effects.txt")
HOOK = _read("common/script_values/zz_te_war_support_injections.txt")
AIR = _read("common/script_values/te_air_war_values.txt")
AMENDMENT = _block(_read("common/amendments/te_modern_war_amendments.txt"), "amendment_general_mobilization")
MODIFIERS = _block(_read("companions/modern_start_2026/common/static_modifiers/te_modern_start_modifiers.txt"), "te_modern_start_men_already_called")
START = _read("companions/modern_start_2026/common/scripted_effects/te_modern_start_forces.txt")
WAR = {k: float(v) for k, v in json.loads(Path("vanilla_parsed/defines.json").read_text())["NWar"].items() if k.startswith("WAR_SUPPORT")}
ERAS = {"precision_guided_munitions": 8, "network_centric_warfare": 9, "unmanned_aerial_vehicles": 9, "autonomous_weapons": 11,
        "swarm_technology": 11}
BY_2026 = ("precision_guided_munitions", "network_centric_warfare", "unmanned_aerial_vehicles")


def number(text, name):
    return float(re.search(rf"(?m)^\s*{name} = (-?[\d.]+)", text)[1])


def tech(name, field):
    found = re.search(rf"\t{field} = (-?[\d.]+)", _block(_read(f"common/technology/technologies/era_{ERAS[name]}.txt"), name))
    return float(found[1]) if found else 0.0


def old_draft():
    techs = json.dumps(json.loads(Path("vanilla_parsed/common/technologies.json").read_text()))
    return 1 + sum(float(x) for x in re.findall(r'"state_conscription_rate_mult": \["=", "([\d.]+)"\]', techs))


def text(key):
    for path in Path("localization/english").glob("*.yml"):
        found = re.search(rf'(?m)^ {re.escape(key)}:\d* "(.*)"$', path.read_text(encoding="utf-8-sig"))
        if found:
            return found[1]
    raise KeyError(key)


class DraftTests(unittest.TestCase):
    def left(self, techs, extra=0.0):
        return (old_draft() + sum(tech(t, "state_conscription_rate_mult") for t in techs) + extra) / old_draft()

    def test_each_modern_weapon_shrinks_it(self):
        self.assertAlmostEqual(old_draft(), 2)
        for name in (*BY_2026, "autonomous_weapons"):
            self.assertLess(tech(name, "state_conscription_rate_mult"), 0, name)
        self.assertAlmostEqual(self.left(BY_2026), 0.3)
        self.assertAlmostEqual(self.left((*BY_2026, "autonomous_weapons")), 0.2)

    def test_mobilization_brings_most_of_it_back(self):
        self.assertAlmostEqual(self.left(BY_2026, number(AMENDMENT, "state_conscription_rate_mult")), 0.8)

    def test_the_2026_start_drafts_a_fifth(self):
        """Russia and Ukraine know all three; Sudan's two governments none of them."""
        cut = number(MODIFIERS, "state_conscription_rate_mult")
        self.assertAlmostEqual(self.left((), cut), 0.2)
        for tag in ("RUS", "UKR"):
            part = float(re.search(rf"c:{tag} \?= \{{\s+add_modifier = \{{ name = te_modern_start_men_already_called multiplier = ([\d.]+)", START)[1])
            self.assertAlmostEqual(self.left(BY_2026, cut * part), 0.2)
            self.assertRegex(START, rf"c:{tag} \?= \{{\s+add_modifier = [^\n]+\n\s+set_variable = \{{ name = te_mob_spent value = 1 days = 1826 \}}")


class BattleTests(unittest.TestCase):
    """Lanchester's square law: two armies trade evenly when offense times numbers squared is the other's defense times his."""

    def numbers_needed(self, attacker, defender):
        offense = 1 + sum(tech(t, "unit_army_offense_mult") for t in attacker)
        defense = 1 + sum(tech(t, "unit_army_defense_mult") for t in defender)
        return (defense / offense) ** 0.5

    def test_drones_hold_an_even_front_but_not_against_odds(self):
        self.assertTrue(1.15 < self.numbers_needed(BY_2026, BY_2026) < 1.4)

    def test_only_for_those_who_have_them(self):
        self.assertEqual(self.numbers_needed(BY_2026, ()), 1)

    def test_later_weapons_answer_them(self):
        late = (*BY_2026, "autonomous_weapons", "swarm_technology")
        self.assertLess(self.numbers_needed(late, late), 1.05)
        self.assertLess(self.numbers_needed(late, late), self.numbers_needed(BY_2026, BY_2026))


class WarSupportTests(unittest.TestCase):
    """War support week by week, from vanilla's defines and the lines the mod adds."""

    def odds(self, times):
        start, full = number(VALUES, "te_mw_odds_from"), number(VALUES, "te_mw_odds_full")
        return min(1, max(0, (times - start) / (full - start)))

    def home(self, occupied, times=1):
        return number(VALUES, "te_mw_home_full") * max(0, 1 - occupied / number(VALUES, "te_mw_home_fade")) * (1 - self.odds(times))

    def collapse(self, occupied):
        fade = number(VALUES, "te_mw_home_fade")
        return number(VALUES, "te_mw_collapse_full") * max(0, occupied - fade) / (1 - fade)

    def weeks(self, occupied, battles, casualties, home=True, ours=True, mobilized=False, start=75, most=400, times=1):
        """Weeks until war support is at the red line, 25. battles -1 (all lost) to 1; casualties 0 to 1."""
        support = start
        for week in range(most):
            month, held = week / 4.35, occupied(week)
            change = WAR["WAR_SUPPORT_CHANGE_ENEMY_OCCUPATION_FACTOR"] * held + WAR["WAR_SUPPORT_CHANGE_BATTLES_FACTOR"] * battles
            change += WAR["WAR_SUPPORT_CHANGE_KIA_FACTOR"] * casualties
            change += WAR["WAR_SUPPORT_CHANGE_SHORT_WAR_PER_MONTH"] * max(0, WAR["WAR_SUPPORT_CHANGE_SHORT_WAR_MONTHS"] - month)
            change += WAR["WAR_SUPPORT_CHANGE_DURATION_DRAIN_PER_MONTH"] * max(0, month - WAR["WAR_SUPPORT_CHANGE_DURATION_DRAIN_GRACE_MONTHS"])
            if ours:
                change += (self.home(held, times) if home else 0) + self.collapse(held)
                if held > 0:
                    change += number(VALUES, "te_mw_rout_full") * self.odds(times)
                if mobilized:
                    change += number(VALUES, "te_mob_support_home" if home else "te_mob_support_abroad")
            support = min(100, support + change)
            if support <= 25:
                return week
        return most

    def test_an_even_war_lasts(self):
        """A tenth of the country held, half the battles lost, heavy casualties: over two years for a defender, called up or not,
        where vanilla's lines alone would give it a year and a quarter; and its attacker, with the same losses, tires first."""
        def tenth(_):
            return 0.1
        defender = self.weeks(tenth, 0, 0.25)
        self.assertGreater(defender, 104)
        self.assertGreater(self.weeks(tenth, 0, 0.25, mobilized=True), 90)
        self.assertGreater(defender, self.weeks(tenth, 0, 0.25, ours=False) * 1.3)
        self.assertLess(self.weeks(lambda _: 0.0, 0, 0.25, home=False, mobilized=True), defender)

    def test_an_overwhelming_attack_is_over_in_weeks(self):
        """Iraq, 2003: every battle lost and the whole country held after six weeks. Home soil doesn't hold that up."""
        def falling(week):
            return min(1, week / 6)
        fall = self.weeks(falling, -1, 0.5)
        self.assertLessEqual(fall, 9)
        self.assertLessEqual(fall, self.weeks(falling, -1, 0.5, ours=False))

    def test_overwhelming_odds_break_a_country_sooner(self):
        """The pace of both test games: 20 times the strength, no land for ten weeks, then 1% of the country more each week. Peace
        came after 33 weeks; now within ten of the first land lost, and against an equal the same losses take three times that."""
        def slowly(week):
            return max(0, week - 10) / 100
        fall = self.weeks(slowly, -0.5, 0.5, start=100, times=20)
        self.assertLessEqual(fall, 20)
        self.assertGreater(self.weeks(slowly, -0.5, 0.5, start=100) - 10, 3 * (fall - 10))
        self.assertEqual(self.weeks(slowly, -0.5, 0.5, start=100), self.weeks(slowly, -0.5, 0.5, start=100, times=5))
        self.assertEqual([self.odds(n) for n in (1, 3, 5, 10, 50)], [0, 0, 0, 1, 1])

    def test_a_breakthrough_takes_twice_the_ground_or_more(self):
        """Over what guided weapons alone give, and only for a country that has them, renewed before it runs out."""
        guided = 1 + sum(tech(t, "unit_occupation_mult") for t in BY_2026)
        each = number(_read("common/static_modifiers/te_modern_war_modifiers.txt"), "unit_occupation_mult")
        self.assertGreaterEqual((guided + each * number(VALUES, "te_mw_breakthrough_full")) / guided, 2)
        # a state falls at 400 points and a win brings 100 of them, times this (read from the second test game's saves)
        self.assertGreaterEqual(100 * (guided + each * number(VALUES, "te_mw_breakthrough_full")), 440)
        body = _block(EFFECTS, "te_mw_weigh_sides")
        self.assertLess(body.index("remove_modifier = te_mw_breakthrough_modifier"), body.index("add_modifier"))
        self.assertIn("has_technology_researched = precision_guided_munitions", body)
        self.assertGreater(min(map(int, re.findall(r"days = (\d+)", body))), 31)
        guide = _read("docs/player_guide/13-military.md")
        self.assertIn(f"up to +{number(VALUES, 'te_mw_breakthrough_full') * each:.0%} at ten times", guide)

    def test_a_country_in_two_of_our_wars_counts_once(self):
        body = _block(EFFECTS, "te_mw_weigh_sides")
        self.assertIn("NOT = { is_in_list = te_mw_weighed }", body)
        self.assertEqual(body.count("add_to_temporary_list = te_mw_weighed"), 1)

    def test_the_two_lines_meet_at_half_the_country(self):
        self.assertEqual(self.home(0.5), 0)
        self.assertEqual(self.collapse(0.5), 0)
        steps = [self.home(i / 20) + self.collapse(i / 20) for i in range(21)]
        self.assertEqual(steps, sorted(steps, reverse=True))
        self.assertIn("enemy_occupation < te_mw_home_fade", HOOK)
        self.assertIn("enemy_occupation > te_mw_home_fade", HOOK)

    def test_the_wars_of_1836_are_left_alone(self):
        self.assertEqual(HOOK.count("has_technology_researched = war_propaganda"), 2)

    def test_the_texts_give_the_figures(self):
        abroad, home = number(VALUES, "te_mob_support_abroad"), number(VALUES, "te_mob_support_home")
        self.assertIn(f"#R {abroad}#! a week, or #R {home}#! in a war where we defend", text("te_mob_call_tt"))
        self.assertIn(f"we lose {-abroad} [concept_war_support] a week, or {-home} where", text("amendment_general_mobilization_desc"))
        for field, shown in (("state_conscription_rate_mult", "#G +{:.0%}#!"), ("state_migration_pull_mult", "#R {:.0%}#!"),
                             ("country_legitimacy_base_add", "#R {:.0f}#!")):
            self.assertIn(shown.format(number(AMENDMENT, field)), text("te_mob_call_tt"))


class RuleTests(unittest.TestCase):
    def test_no_country_is_named(self):
        for body in (VALUES, TRIGGERS, EFFECTS, AMENDMENT):
            self.assertNotRegex(body, r"\bc:[A-Z]{3}\b")

    def test_the_amendment_the_decision_and_the_laws_agree(self):
        laws = set(re.findall(r"law_\w+", re.search(r"allowed_laws = \{(.*?)\}", AMENDMENT, re.S)[1]))
        self.assertEqual(laws, set(re.findall(r"law_type:(law_\w+)", _block(TRIGGERS, "te_mob_army_law"))))
        self.assertEqual(laws, set(re.findall(r"\$(law_\w+)\$", text("te_mob_need_law_tt"))))

    def test_it_ends_with_the_war(self):
        self.assertRegex(_block(EFFECTS, "te_mob_month"), r"is_at_war = no\s+te_mob_called = yes\s+\}\s+te_mob_lift = yes")
        self.assertIn("country_amendment_lapses_at_peace_bool = yes", AMENDMENT)

    def test_the_ai_does_not_flip(self):
        """What makes it call one is never true where it ends one, and an ended one can't be called again for a year."""
        wants, done = _block(TRIGGERS, "te_mob_ai_wants"), _block(TRIGGERS, "te_mob_ai_done")
        self.assertGreater(min(map(int, re.findall(r"value >= (\d+)", wants))), int(re.search(r"value < (\d+)", done)[1]))
        self.assertIn("te_mob_spent value = 1 days = 365", _block(EFFECTS, "te_mob_end"))
        self.assertIn("NOT = { has_variable = te_mob_spent }", _block(TRIGGERS, "te_mob_may_call"))


class AirDefenseTests(unittest.TestCase):
    def test_batteries_double_a_base_and_directed_energy_triples_it(self):
        methods, base = _read("common/production_methods/extra_pms.txt"), number(AIR, "te_aw_base_weight")
        for method, times in (("pm_missile_defense_battery", 2), ("pm_directed_energy_point_defense", 3)):
            own = number(_block(methods, method), "state_te_aw_ground_add")
            self.assertAlmostEqual((base + own) / base, times)
        self.assertIn("doubles what that base adds to the defense, a directed energy battery triples it", text("concept_te_aw_campaign_desc"))
        self.assertIn(f"at most {number(AIR, 'te_aw_battery_cap'):.0f}.", text("state_te_aw_ground_add_desc"))

    def test_the_ai_builds_them_without_bombers_of_its_own(self):
        body = _block(_read("common/on_actions/te_air_war_on_actions.txt"), "te_aw_monthly_country")
        call = body.index("te_aw_ai_order_batteries")
        self.assertNotIn("bombing_aircraft", body[body.rindex("limit = {", 0, call):call])

    def test_they_hold_off_a_far_larger_air_force(self):
        """Sixteen wings of stealth aircraft, 65% of them bombers, against 30 levels and one country's technology: with the batteries
        less gets through than when the 2026 start took 1 from what each Russian wing counted for."""
        stealth, radar = 2.5, number(AIR, "te_aw_radar_mult")

        def through(points, wing=stealth):
            return 16 * 0.65 * wing / (16 * 0.65 * wing + points * stealth * radar)
        base = min(30 * number(AIR, "te_aw_base_weight"), number(AIR, "te_aw_base_cap"))
        battery = min(30 * 0.4, number(AIR, "te_aw_battery_cap"))
        self.assertGreater(through(base), 0.4)
        self.assertLess(through(base + battery), through(base, stealth - 1))


if __name__ == "__main__":
    unittest.main()
