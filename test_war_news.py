"""War in the News (docs/systems/mod_systems/war_news.md): the script's own numbers, run on the wars the owner named in his review
(2026-12-31): an enemy who is clearly worse, one who does the same, and one who did nothing."""

import re
import unittest
from pathlib import Path

from test_modern_wars import text
from test_proxy_war import _block, _read

VALUES = _read("common/script_values/te_war_news_values.txt")
EFFECTS = _read("common/scripted_effects/te_war_news_effects.txt")
EVENTS = _read("events/te_war_news_events.txt")
MODIFIERS = _read("common/static_modifiers/te_war_news_modifiers.txt")
HOOK = Path("common/script_values/zz_te_war_support_injections.txt").read_text(encoding="utf-8-sig")
DOC = Path("docs/systems/mod_systems/war_news.md").read_text(encoding="utf-8")
GUIDE = Path("docs/player_guide/13-military.md").read_text(encoding="utf-8")
TECHS = {"mass_media": (6, 20), "television_broadcasting": (7, 40), "satellite_communications": (7, 10), "social_media": (9, 30)}
LAWS = {"law_state_secrets": -15, "law_freedom_of_information": 10, "law_open_government": 10,
        "law_state_controlled_internet": -20, "law_ministry_of_propaganda": -25,
        "law_censorship": -50, "law_outlawed_dissent": -80, "law_protected_speech": 25}


def flat(name):
    return float(re.search(rf"(?m)^{name} = (-?[\d.]+)$", VALUES)[1])


def objection(own, foe):
    return max(0.0, own - flat("te_tv_excused_share") * foe)


def support(own, foe, reporting):
    full = flat("te_tv_support_full")
    return max(full, objection(own, foe) / 100 * min(1.25, reporting) * full)


def law_blocks():
    found = {}
    for path in ("extra_laws", "modified", "colonial_empire_law_injections"):
        body = _read(f"common/laws/{path}.txt")
        for name, block in re.findall(r"(?ms)^(?:INJECT:)?(law_\w+) = \{(.*?)^\}", body):
            for value in re.findall(r"country_te_war_reporting_mult = (-?[\d.]+)", block):
                found.setdefault(name, []).append(round(float(value) * 100))
    return found


class ObjectionTests(unittest.TestCase):
    def test_a_clearly_worse_enemy_excuses_everything(self):
        self.assertEqual(support(60, 95, 1), 0)

    def test_the_same_deeds_leave_a_third(self):
        self.assertAlmostEqual(objection(60, 60), 20, delta=0.1)

    def test_an_innocent_enemy_excuses_nothing(self):
        self.assertAlmostEqual(support(100, 0, 1), -0.5)
        self.assertAlmostEqual(support(100, 0, 1.25), -0.5)

    def test_radio_shows_less_than_television(self):
        self.assertAlmostEqual(support(60, 0, 0.2), -0.06)
        self.assertAlmostEqual(support(60, 0, 0.7), -0.21)

    def test_the_value_is_that_formula(self):
        self.assertIn("subtract = {\n\t\tvalue = te_tv_foe_score\n\t\tmultiply = te_tv_excused_share", _block(VALUES, "te_tv_objection"))
        for name in ("te_tv_support", "te_tv_cost", "te_tv_cities_cost", "te_tv_reprisals_cost"):
            body = _block(VALUES, name)
            self.assertRegex(body, r"divide = 100\n\tmultiply = te_tv_reporting\n\tmultiply = te_tv_support_full\n\tmin = te_tv_support_full", name)

    def test_conduct_moves_ten_up_and_three_down(self):
        body = _block(VALUES, "te_tv_own_next")
        self.assertRegex(body, r"max = \{\s+value = te_tv_own_now\s+add = 10")
        self.assertRegex(body, r"min = \{\s+value = te_tv_own_now\s+subtract = 3")

    def test_the_line_is_cheap_and_labelled(self):
        block = HOOK[HOOK.index("# ---- War in the News"):HOOK.index("# ---- Wars of independence")]
        self.assertLess(block.index("has_variable = te_tv_own"), block.index("te_tv_support < 0"))
        self.assertTrue(text("WAR_SUPPORT_TE_TV_NEWS"))


class ReportingTests(unittest.TestCase):
    def test_technologies_and_the_concept_agree(self):
        concept = text("concept_te_war_reporting_desc")
        for name, (era, percent) in TECHS.items():
            block = _block(_read(f"common/technology/technologies/era_{era}.txt"), name)
            self.assertAlmostEqual(float(re.search(r"country_te_war_reporting_add = ([\d.]+)", block)[1]) * 100, percent)
            self.assertRegex(concept, rf"\${name}\$ by {percent}%")
        self.assertEqual(sum(p for _, p in TECHS.values()), 100)

    def test_laws(self):
        self.assertEqual(law_blocks(), {k: [v] for k, v in LAWS.items()})

    def test_the_strictest_country_still_sees_a_tenth(self):
        self.assertIn("min = 0.1", _block(VALUES, "te_tv_reporting_law"))
        self.assertIn("max = 1.25", _block(VALUES, "te_tv_reporting"))

    def test_the_orders_say_what_they_cost(self):
        for name, key in (("te_tv_reporters_modifier", "reporters"), ("te_tv_away_modifier", "away")):
            body, tip = _block(MODIFIERS, name), text(f"te_tv_policy_{key}_tt")
            for field, scale in (("country_te_war_reporting_mult", 100), ("country_authority_cost_add", -1), ("country_legitimacy_base_add", 1)):
                found = re.search(rf"{field} = (-?[\d.]+)", body)
                if found:
                    self.assertIn(f"{float(found[1]) * scale:.0f}", tip)
        self.assertNotIn("days", re.sub(r"(?s)te_tv_ai_minded days", "", _block(EFFECTS, "te_tv_apply")))

    def test_guide_and_doc_have_every_source(self):
        for words in ("Mass Media", "Television Broadcasting", "Satellite Communications", "Social Media", "Outlawed Dissent", "Censorship",
                      "Protected Speech", "Ministry of Propaganda", "State-Controlled Internet", "State Secrets", "Freedom of Information",
                      "Open Government"):
            self.assertIn(words, DOC)
            self.assertIn(words, GUIDE[GUIDE.index("## War in the News"):])


class EventTests(unittest.TestCase):
    def test_asked_once_and_only_without_an_order(self):
        body = _block(EFFECTS, "te_tv_weigh_wars")
        asks = body[body.index("NOT = { has_variable = te_tv_policy }"):]
        self.assertLess(asks.index("set_variable = te_tv_asked"), asks.index("trigger_event"))
        self.assertEqual(body.count("trigger_event"), 1)

    def test_both_events_apply_what_they_set(self):
        for number, variable in (("1", "te_tv_answer"), ("2", "te_tv_policy")):
            block = _block(EVENTS, f"te_tv.{number}")
            self.assertEqual(re.findall(rf"name = {variable} value = (\d)", block), ["1", "2", "3"])
            self.assertEqual(block.count("te_tv_apply = yes"), 3)

    def test_the_end_of_a_war_clears_what_was_its_own(self):
        body = _block(EFFECTS, "te_tv_month")
        for name in ("te_tv_obj", "te_tv_foe", "te_tv_foe_who", "te_tv_answer", "te_tv_asked"):
            self.assertIn(f"remove_variable = {name}\n", body)
        self.assertNotIn("remove_variable = te_tv_policy", EFFECTS)


if __name__ == "__main__":
    unittest.main()
