"""Renunciation of War: the country bound by it starts no play and joins no one who started one.

The article carries only the mod's own marker, which the two rules of diplomatic plays read. Vanilla's
country_disallow_aggressive_plays_bool would end the bound country's alliances, pacts and embargoes too, so it must not
come back here. A play the mod's script starts does not go through the rules, so each place that decides to start one
reads the marker itself.

Run: .venv/bin/python -m pytest test_renunciation_of_war.py -q
"""
import re
import unittest
from pathlib import Path

from test_seabed_script import strip_comments
from test_treaty_ai_demand_weights import block

ROOT = Path(__file__).resolve().parent
FREE = "te_has_renounced_plays = no"


def text(path):
    return strip_comments((ROOT / path).read_text(encoding="utf-8-sig"))


def words(body):
    return " ".join(body.split())


class ArticleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.article = block(text("common/treaty_articles/128_renunciation_of_war.txt"), "te_renunciation_of_war")

    def test_it_carries_the_marker_alone(self):
        self.assertEqual(words(block(self.article, "\tsource_modifier")), "country_te_renounced_plays_bool = yes")
        self.assertNotIn("country_disallow_aggressive_plays_bool", self.article)

    def test_only_the_bound_country_pays_for_breaking_it(self):
        broken = words(block(self.article, "\ton_break"))
        self.assertTrue(broken.startswith(
            "if = { limit = { scope:withdrawing_country = scope:article_options.source_country }"), broken)


class RulesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = text("common/scripted_rules/00_scripted_rules.txt")

    def test_starting_a_play(self):
        rule = words(block(self.rules, "can_start_diplomatic_plays_against"))
        self.assertIn(f"OR = {{ {FREE} is_direct_subject_of = scope:target_country }}", rule)

    def test_joining_a_side(self):
        rule = words(block(self.rules, "can_join_side_in_diplomatic_play"))
        self.assertIn(f"OR = {{ {FREE} scope:target_country = {{ scope:initiator != this }} "
                      "is_subject_of = scope:target_country }", rule)


class ScriptedPlaysTest(unittest.TestCase):
    def test_the_mod_starts_no_play_for_a_bound_country(self):
        for path, name in (("common/scripted_triggers/te_cease_fire_triggers.txt", "te_cfl_can_demand"),
                           ("common/scripted_triggers/te_congress_triggers.txt", "te_bc_pr_can_press"),
                           ("common/scripted_triggers/te_pa_protect_triggers.txt", "te_pa_gp_can_press"),
                           ("common/scripted_triggers/te_pa_pledge_je_triggers.txt", "te_pa_pje_can_demand"),
                           ("common/scripted_triggers/te_nz_triggers.txt", "te_nz_can_threaten"),
                           ("common/scripted_triggers/world_war_triggers.txt", "world_war_conditions_met")):
            with self.subTest(name=name):
                self.assertIn(FREE, block(text(path), name))
        event = block(text("events/irredentism_events.txt"), r"irredentism\.1")
        demand = event[event.index("name = irredentism.1.c"):event.index("name = irredentism.1.bide")]
        self.assertIn(FREE, demand)

    def test_a_new_scripted_play_is_a_decision(self):
        """Every file that starts a play by script. A new one reads te_has_renounced_plays, or is listed with why not."""
        known = {
            "common/scripted_effects/te_cease_fire_effects.txt",  # te_cfl_can_demand
            "common/scripted_effects/te_congress_effects.txt",  # te_bc_pr_can_press
            # te_nz_can_threaten; te_nz_run_play is only how a country takes over buildings on its own soil
            "common/scripted_effects/te_nz_effects.txt",
            "common/scripted_effects/te_pa_protect_effects.txt",  # te_pa_gp_can_press
            "events/irredentism_events.txt",  # irredentism.1's Option C
            "events/world_war_events.txt",  # world_war_conditions_met
            "common/scripted_effects/nuclear_exchange_effects.txt",  # a launch is war already
            "common/scripted_effects/decolonization_war_effects.txt",  # rebels, for independence
            "events/decolonization_events.txt",  # a colony against its overlord
        }
        found = {p.relative_to(ROOT).as_posix() for d in ("common", "events") for p in (ROOT / d).rglob("*.txt")
                 if re.search(r"\bcreate_diplomatic_play = \{", strip_comments(p.read_text(encoding="utf-8-sig")))}
        self.assertEqual(found, known)


if __name__ == "__main__":
    unittest.main()
