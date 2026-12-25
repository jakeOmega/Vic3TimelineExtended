"""AI choices that cost a lot carry the test their sister choices carry (2026-12-25 review)."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(rel):
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    return re.sub(r"#[^\n]*", "", text)


def block(text, start):
    """The braces that open at or after `start`, whitespace squeezed."""
    i = text.index("{", start)
    depth = 0
    for j in range(i, len(text)):
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return " ".join(text[i:j + 1].split())
    raise AssertionError("unbalanced braces")


def ai_chance(rel, option):
    text = read(rel)
    match = re.search(r"name = " + re.escape(option) + r"\s", text)
    return block(text, text.index("ai_chance = {", match.start()))


def button(name):
    text = read("common/scripted_buttons/cultural_hegemony_buttons.txt")
    body = text[re.search(r"^" + name + r" = \{", text, re.M).start():]
    return block(body, body.index("ai_chance = {"))


class AiChoiceGuards(unittest.TestCase):
    def test_lump_sums_of_a_years_income_read_the_debt(self):
        found = 0
        for path in sorted((ROOT / "events").glob("*.txt")):
            text = read(path.relative_to(ROOT))
            for match in re.finditer(r"\toption = \{", text):
                body = block(text, match.start())
                cost = re.search(r"add_treasury = \{ value = yearly_gross_income multiply = -(0\.\d+) \}", body)
                if not cost or float(cost.group(1)) < 0.15:
                    continue
                found += 1
                with self.subTest(path.name, option=body[:80]):
                    self.assertIn("trigger = { in_default = yes } factor = 0", body)
                    self.assertIn("trigger = { scaled_debt > 0.5 } factor = 0.2", body)
        self.assertGreaterEqual(found, 12)

    def test_no_reserve_share_is_read_as_money(self):
        """gold_reserves is an amount; a fraction of the limit is scaled_gold_reserves."""
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("*.txt")):
                with self.subTest(path.name):
                    self.assertNotRegex(read(path.relative_to(ROOT)), r"(?<!\w)gold_reserves\s*[<>]=?\s*0?\.\d")

    def test_wars(self):
        decol = "events/decolonization_events.txt"
        war = "OR = { in_default = yes decol_iw_at_war_with_great_power = yes }"
        for option in ("decolonization_events.3.b", "decolonization_events.13.e", "decolonization_events.70.c"):
            self.assertIn(war, ai_chance(decol, option))
        self.assertIn("in_default = yes } factor = 0", ai_chance(decol, "decolonization_events.74.c"))
        start = ai_chance("events/world_war_events.txt", "world_war_events.5.a")
        self.assertIn("in_default = yes ww_in_any_play = yes scope:war_target ?= { ww_in_any_play = yes }", start)
        join = ai_chance("events/world_war_events.txt", "world_war_events.20.a")
        self.assertIn("has_treaty_alliance_with = { TARGET = scope:ww_main_aggressor }", join)
        self.assertIn("is_in_same_power_bloc = scope:ww_main_aggressor", join)

    def test_nuclear(self):
        events = "events/nuclear_incident_events.txt"
        self.assertIn("NOT = { nd_ai_would_issue_ultimatum = { TARGET = scope:nd_mw_enemy } } } factor = 0",
                      ai_chance(events, "nuclear_incident.50.b"))
        self.assertIn("nd_ai_would_strike_own_people = no } factor = 0", ai_chance(events, "nuclear_incident.1.c"))
        effects = " ".join(read("common/scripted_effects/nuclear_deterrence_effects.txt").split())
        self.assertIn("limit = { NOT = { AND = { has_variable = nd_first_use_cooldown var:nd_first_use_cooldown > 6 } } } "
                      "set_variable = { name = nd_first_use_cooldown value = 6 }", effects)

    def test_debt_scare_haircut_matches_the_decision(self):
        for event in (10, 110, 160):
            self.assertIn("OR = { AND = { in_default = no scaled_debt < 0.75 } has_variable = banking_debt_restructured }",
                          ai_chance("events/banking_cycle_events.txt", f"banking_cycle_events.{event}.c"))
        for option in "ae":
            self.assertIn("OR = { in_default = yes scaled_debt >= 0.5 } } factor = 0",
                          ai_chance("events/banking_cycle_events.txt", f"banking_cycle_events.45.{option}"))

    def test_hegemony_programmes_do_not_start_where_they_stop(self):
        trails = "limit = { ch_trails_hegemon = yes }"
        self.assertIn(trails + " multiply = 0", button("ch_global_media_campaign_button"))
        self.assertIn(trails + " add = 40", button("ch_disable_global_media_campaign_button"))
        led = "limit = { has_variable = ch_total var:ch_total >= 10 }"
        self.assertIn(led + " multiply = 0", button("ch_cultural_protectionism_button"))
        self.assertIn(led + " add = 45", button("ch_disable_cultural_protectionism_button"))
        self.assertIn("in_default = yes net_fixed_income <= ch_program_funding_cost_mult", button("ch_world_exposition_button"))

    def test_rescues_and_climate_bills_read_the_debt(self):
        for option in ("4.b", "104.b", "154.b", "58.b", "15.a", "115.a", "165.a", "18.b", "32.b", "47.c"):
            self.assertIn("trigger = { banking_ai_rescue_too_dear = yes } factor = 0.25",
                          ai_chance("events/banking_cycle_events.txt", f"banking_cycle_events.{option}"))
        climate = read("common/scripted_buttons/global_warming_buttons.txt")
        for policy in ("renewable_investment", "carbon_removal"):
            adopt = block(climate, climate.index(f"gw_{policy}_button = "))
            drop = block(climate, climate.index(f"gw_remove_{policy}_button = "))
            self.assertIn("gw_ai_can_take_on_renewable_investment = yes", adopt)
            self.assertIn("limit = { gw_ai_can_keep_renewable_investment = no }", drop)

    def test_demands(self):
        events = "events/irredentism_events.txt"
        self.assertIn("irr_demander_army_ratio < irr_ai_demand_min_army_ratio", ai_chance(events, "irredentism.1.c"))
        self.assertIn("num_states < 2 } factor = 0", ai_chance(events, "irredentism.2.b"))
        effects = " ".join(read("common/scripted_effects/te_pa_protect_effects.txt").split())
        self.assertEqual(effects.count("te_pa_gp_ai_presses = yes te_pa_gp_ai_free_to_press = yes"), 2)
        self.assertEqual(effects.count("te_pa_gp_ai_presses = yes"), 2)

    def test_a_postponed_struggle_comes_once_within_two_years(self):
        actions = " ".join(read("common/on_actions/extra_on_actions.txt").split())
        self.assertIn("limit = { NOT = { has_variable = decol_struggle_postponed } } set_variable = { "
                      "name = decol_struggle_postponed value = yes days = decol_struggle_postpone_days } "
                      "trigger_event = { id = decolonization_events.3 days = decol_struggle_postpone_days }", actions)

    def test_nuclear_aid_donor_reads_the_recipients_pacts(self):
        text = read("common/treaty_articles/extra_treaty_articles.txt")
        body = block(text, re.search(r"^nuclear_program_aid = \{", text, re.M).start())
        donor = body[body.index("inherent_accept_score"):]
        donor = donor[:donor.index("else = {")]
        self.assertEqual(len(re.findall(r'"num_\w+\(scope:target_country\)"', donor)), 5)
        self.assertIn('"relations(scope:target_country)" >= relations_threshold:cordial', donor)
        self.assertNotIn("(scope:source_country)\"", donor)


if __name__ == "__main__":
    unittest.main()
