# -*- coding: utf-8 -*-
"""The Diplomatic Framework as a union by treaty (power_blocs.md § "Diplomatic Framework").

Two halves: the copies of vanilla's ways into a bloc differ from the game only where they are
marked, and the figures give the cohesion the design asks for.
"""
import re
import unittest
from collections import Counter
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
COMMON = ROOT / "common"
VALUES = COMMON / "script_values" / "te_diplomatic_framework_values.txt"
IDENTITY = COMMON / "power_bloc_identities" / "extra_power_bloc_identities.txt"
RULES = COMMON / "scripted_rules" / "00_scripted_rules.txt"


def text(path):
    return path.read_text(encoding="utf-8-sig")


def bare(source):
    return re.sub(r"#[^\n]*", "", source)


def block(source, name):
    """The body of a top-level entry."""
    match = re.search(rf"(?m)^(?:REPLACE:)?{re.escape(name)} = \{{", source)
    depth, start = 1, match.end()
    for i in range(start, len(source)):
        depth += {"{": 1, "}": -1}.get(source[i], 0)
        if depth == 0:
            return source[start:i]
    raise AssertionError(name)


def constants():
    return {k: float(v) for k, v in re.findall(r"(?m)^(te_df_\w+) = (-?[\d.]+)", text(VALUES))}


class GatesTest(unittest.TestCase):
    """A union asks its members; every other bloc still asks for leverage."""

    COPIES = {
        "invite_to_power_bloc": COMMON / "diplomatic_actions" / "te_diplomatic_framework_entry.txt",
        "join_power_bloc": COMMON / "diplomatic_actions" / "te_diplomatic_framework_entry.txt",
        "article": COMMON / "treaty_articles" / "te_diplomatic_framework_join_article.txt",
    }

    def test_every_way_in_has_both_gates(self):
        for name, path in self.COPIES.items():
            with self.subTest(entry=name):
                body = bare(block(text(path), "join_power_bloc" if name == "article" else name))
                gate = body[body.index("trigger_if"):body.index("trigger_else = {")]
                self.assertIn("te_df_leads_union = yes", gate)
                for needed in ("te_df_is_open", "te_df_may_enter", "te_df_has_consent"):
                    self.assertIn(needed, gate)
                other = body[body.index("trigger_else = {"):]
                self.assertIn("value >= leverage_threshold_to_invite", other)
                self.assertEqual(body.count("value >= leverage_threshold_to_invite"), 1)
                self.assertIn("NO_POWER_STRUGGLE_BLOC_JOIN", body)
                self.assertLess(body.index("te_df_tell_of_entry"), body.rindex("join_power_bloc = "),
                                "the votes are counted before the country is a member")

    def test_rank_alone_shuts_nobody_out(self):
        """Every country has 250 to 1,000 leverage resistance by rank, so only the bool may say who is barred."""
        enter = block(bare(text(COMMON / "scripted_triggers" / "te_diplomatic_framework_triggers.txt")), "te_df_may_enter")
        self.assertIn("country_cannot_join_power_bloc_bool = yes", enter)
        self.assertNotIn("leverage_resistance", enter)
        folder = ROOT / "companions/late_start_1946/common/static_modifiers"
        for name, file in (("te_ecw_four_powers", "te_ecw_fifties_modifiers.txt"),
                           ("te_ecw_austria_is_free", "te_ecw_fifties_modifiers.txt"),
                           ("te_ls_occupation_statute", "te_late_start_modifiers.txt")):
            with self.subTest(modifier=name):
                self.assertIn("country_cannot_join_power_bloc_bool = yes", block(bare(text(folder / file)), name))

    def test_no_union_is_joined_by_force(self):
        play = text(COMMON / "diplomatic_plays" / "te_diplomatic_framework_plays.txt")
        goal = text(COMMON / "war_goal_types" / "te_diplomatic_framework_war_goal.txt")
        self.assertIn("te_df_leads_union = no", play)
        self.assertIn("te_df_leads_union = no", goal)
        valid = bare(goal)[bare(goal).index("\tvalid = {"):]
        self.assertNotIn("te_df_", valid, "a goal already pressed in a running save stands")

    def test_only_a_plan_without_a_cause_is_dropped(self):
        triggers = bare(text(COMMON / "scripted_triggers" / "te_diplomatic_framework_triggers.txt"))
        fair = block(triggers, "te_df_on_fair_terms")
        for cause in ("has_war_with", "rivalry", "relations_threshold:poor"):
            self.assertIn(cause, fair)
        self.assertIn("te_df_on_fair_terms = yes", block(triggers, "te_df_schemes_against_fellow"))
        effects = bare(text(COMMON / "scripted_effects" / "te_diplomatic_framework_effects.txt"))
        self.assertIn("is_player = no", block(effects, "te_df_drop_schemes"))
        self.assertIn("te_df_drop_schemes = yes", block(effects, "te_df_leader_pulse"))
        invite = bare(text(self.COPIES["invite_to_power_bloc"]))
        floor = invite[:invite.index("min = te_df_ai_attitude_floor")].rsplit("limit = {", 1)[1]
        self.assertIn("te_df_sits_with", floor)
        self.assertIn("te_df_on_fair_terms = yes", floor)

    def test_the_rules_look_past_the_leaders_rank(self):
        rules = text(RULES)
        self.assertIn("te_df_stands_together = { RANK = major_power }", block(rules, "can_lead_power_bloc"))
        weak = block(rules, "is_weak_power_bloc")
        self.assertIn("power_bloc_is_weak = yes", weak)
        self.assertIn("te_df_stands_together = { RANK = great_power }", weak)


class CohesionTest(unittest.TestCase):
    """The figures, by the identity's own sum. The European Union's case is the design's."""

    def setUp(self):
        self.c = constants()

    def cohesion(self, members, years, currency, legitimacy, threat=0):
        c = self.c
        return (c["te_df_coh_base"]
                + min(years, c["te_df_years_full"]) * c["te_df_coh_per_year"]
                + currency * c["te_df_coh_currency_full"]
                + legitimacy * c["te_df_coh_per_legitimacy"]
                + threat / 100 * c["te_df_coh_threat_full"]
                + members * c["te_df_coh_per_member"])

    def test_the_european_union(self):
        self.assertAlmostEqual(self.cohesion(27, 33, 20 / 27, 50), 36, delta=2)
        self.assertTrue(50 <= self.cohesion(27, 33, 20 / 27, 50, 85) <= 57)

    def test_a_new_union_opens_low_and_fear_cannot_carry_it(self):
        self.assertLess(self.cohesion(6, 0, 0, 50), 30)
        self.assertLess(self.cohesion(6, 0, 0, 50, 100), 50)

    def test_the_identity_reads_each_term_once(self):
        body = block(text(IDENTITY), "identity_diplomatic")
        cohesion = bare(body[body.index("\tcohesion = {"):body.index("\tai_weight = {")])
        terms = Counter(re.findall(r"add = (te_df_coh_\w+)", cohesion))
        self.assertEqual(terms, Counter({f"te_df_coh_{t}": 1 for t in
                                         ("base", "years", "currency", "principle", "legitimacy", "threat", "size")}))
        self.assertNotIn("power_bloc_cohesion_per_member_add", body, "te_df_coh_size counts the members")

    def test_the_currency_counts_once(self):
        """What Monetary Union pays a member, the union takes back at the same tier."""
        principles = text(COMMON / "power_bloc_principles" / "extra_power_bloc_principles.txt")
        for tier in range(1, 6):
            paid = re.search(r"power_bloc_cohesion_per_member_add = (\d+)",
                             bare(block(principles, f"principle_monetary_union_{tier}")))
            taken = {1: 0, 5: self.c["te_df_mon_per_member_5"]}.get(tier, self.c["te_df_mon_per_member"])
            with self.subTest(tier=tier):
                self.assertEqual(float(paid.group(1)) if paid else 0, taken)

    def test_a_menace_no_longer_feared_is_not_held_against_it(self):
        opinion = bare(block(text(VALUES), "te_df_opinion"))
        gate = opinion[:opinion.index("add = te_df_opinion_menace")].rsplit("limit = {", 1)[1]
        self.assertIn("te_df_threat_now > 0", gate)

    def test_the_threat_fades_over_five_years(self):
        self.assertAlmostEqual(100 / -self.c["te_df_threat_fade"], 60, delta=1)
        self.assertAlmostEqual(1 / -self.c["te_df_entry_fade"], 36, delta=1)


class LeavingABlocTest(unittest.TestCase):
    """What a country gives up in its present bloc, whichever bloc asks (power_blocs.md, "Leaving One Bloc for Another")."""

    TIES = COMMON / "script_values" / "te_bloc_ties_values.txt"

    def setUp(self):
        self.c = constants()
        self.t = {k: float(v) for k, v in re.findall(r"(?m)^(te_tie_\w+) = (-?[\d.]+)", text(self.TIES))}

    def score(self, rest, relations, bloc=None):
        """A union's invitation. ``rest``: every line this model leaves alone. ``bloc``: the present one."""
        c, t = self.c, self.t
        total = rest + 10 + relations * c["te_df_ai_relations_weight"]
        if not (bloc and bloc["union"]):
            total += c["te_df_ai_open_door"]
        if bloc:
            fair = c["te_df_ai_fair_cohesion"] if bloc["union"] else t["te_tie_fair_cohesion"]
            low = bloc["cohesion"] - fair
            if bloc["union"]:
                low = max(-25, min(50, low))
            else:
                low *= 2 if bloc["cohesion"] < 20 else 1.5 if bloc["cohesion"] < 40 else 1
            ties = (t["te_tie_market"] * bloc["market"] + t["te_tie_currency"] * bloc["currency"]
                    + min(bloc["years"], c["te_df_years_full"])
                    + min(t["te_tie_neighbors_max"], t["te_tie_per_neighbor"] * bloc["neighbors"]))
            regard = max(t["te_tie_regard_min"], min(t["te_tie_regard_max"], (bloc["members"] + bloc["leader"]) / 2))
            total -= low + ties * max(0, min(1, bloc["cohesion"] / fair)) + regard
        return total

    # Jake's case: reluctance, both blocs' other lines, ideology, rank, GDP and attitude. Without the relations.
    REST = -100 + 9 + 2 - 20 + 25 + 30 - 8 + 50

    def test_the_cases(self):
        def bloc(**k):
            return dict({"union": False, "cohesion": 50, "market": 1, "currency": 0, "years": 10, "neighbors": 1,
                         "members": 0, "leader": 0}, **k)
        cases = {
            "estonia in the EU": (bloc(union=True, cohesion=100, currency=1, years=33, members=30, leader=30), -137),
            "in no bloc": (None, 53),
            "a failing bloc": (bloc(cohesion=20, years=3), 85),
            "at odds with its leader": (bloc(leader=-60), 43),
            "a sound bloc": (bloc(members=30, leader=30), -17),
        }
        for name, (present, expected) in cases.items():
            with self.subTest(case=name):
                got = self.score(self.REST, 50, present)
                self.assertAlmostEqual(got, expected, delta=1)

    def test_every_way_in_weighs_it_and_has_the_bar(self):
        for name, path in GatesTest.COPIES.items():
            with self.subTest(entry=name):
                body = bare(block(text(path), "join_power_bloc" if name == "article" else name))
                self.assertIn("te_tie_not_held = yes", body[:body.index("trigger_else = {")])
                if name != "join_power_bloc":   # there the AI asked is the leader
                    self.assertEqual(len(re.findall(r"add = te_tie_score\b", body)), 1)

    def test_the_bar_is_the_games_own(self):
        """A union takes whom the present bloc would let go. The texts name vanilla's figure, so they follow it."""
        triggers = bare(text(COMMON / "scripted_triggers" / "te_bloc_ties_triggers.txt"))
        self.assertIn("can_leave_power_bloc = yes", block(triggers, "te_tie_not_held"))
        vanilla = (ROOT / "vanilla_parsed/common/power_bloc_identities.json").read_text(encoding="utf-8")
        figures = set(re.findall(r'"<=",\s*"(\d+)"', vanilla))
        self.assertEqual(figures, {"30"}, "vanilla's can_leave has changed: the three texts and te_tie_check_leaving say 30")
        loc = text(ROOT / "localization/english/te_miscellaneous_l_english.yml")
        for way in ("invite", "join", "article"):
            self.assertIn("#v 30#! or less", re.search(rf"(?m)^ te_tie_{way}_leverage_tt:.*$", loc).group(0))


class SharedThreatTest(unittest.TestCase):
    def test_it_knows_nothing_of_the_union(self):
        """Any bloc or organization may use it."""
        for folder, name in (("script_values", "values"), ("scripted_triggers", "triggers"),
                             ("scripted_effects", "effects")):
            code = bare(text(COMMON / folder / f"te_shared_threat_{name}.txt"))
            self.assertNotIn("te_df_", code)
            self.assertNotIn("identity", code)

    def test_who_defends_itself_next_door_frightens_nobody(self):
        """Modern Day's 2026 game: NATO feared Ukraine, which was at war with Russia on its members' border."""
        code = bare(text(COMMON / "scripted_triggers/te_shared_threat_triggers.txt"))
        reach = code.split("te_thr_war_reaches_us = {")[1].split("te_thr_is_our_enemy = {")[0]
        self.assertNotIn("any_enemy_in_war", reach)
        self.assertRegex(reach, r"attacker_warleader \?= \{\s*OR = \{\s*this = scope:te_thr_o\s*NOT = \{ has_war_with = scope:te_thr_o \}")


class ParseTest(unittest.TestCase):
    def test_the_files_parse_balanced(self):
        for path in sorted(COMMON.rglob("te_diplomatic_framework_*.txt")) + sorted(COMMON.rglob("te_shared_threat_*.txt")) + sorted(COMMON.rglob("te_bloc_ties_*.txt")):
            with self.subTest(file=path.name):
                code = bare(text(path))
                self.assertEqual(code.count("{"), code.count("}"))
                parser = ParadoxFileParser()
                parser.parse_object(parser.tokenize("{" + text(path) + "}"))


if __name__ == "__main__":
    unittest.main()
