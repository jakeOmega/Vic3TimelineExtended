"""The World War entry's legibility: the tension's breakdown, The Brink of War's conditions, and its self-check.

A Steam Workshop player escalated a communist great power's quarrel with Britain and France and saw nothing happen
(2026-12-01). The entry now shows what makes up its tension (a hover on the figure, je_world_war_tension_tt), which camp
we count as and the laws of each (je_world_war_camps_tt), and, before any world war of ours, each condition of The Brink
of War (world_war_events.5) met or not, then that it comes by chance. These tests hold the text to the script it
describes, so neither can drift:

- the tension is the clamped sum of five term values, and the hover reads each of them, typing no term's figure;
- world_war_conditions_met is made of the named triggers the list reads, and every condition is either listed or
  guaranteed while the list shows; the event's trigger and its choice of rival read the same triggers;
- the list's figures (70%, ten years, about 20% a month) follow from the threshold, the cooldown and the pool weights;
- the camps hover names every law the camp triggers test;
- the self-check ww_brink_play stores what it reads before the play is created, and its verdict has every outcome.
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JE = ROOT / "common/journal_entries/world_war_je.txt"
TRIGGERS = ROOT / "common/scripted_triggers/world_war_triggers.txt"
VALUES = ROOT / "common/script_values/world_war_values.txt"
EVENTS = ROOT / "events/world_war_events.txt"
ON_ACTIONS = ROOT / "common/on_actions/te_event_agency_ww_on_actions.txt"
LOC_DIR = ROOT / "localization/english"
VANILLA_VALUES = ROOT / "vanilla_parsed/common/script_values.json"
PLAYTEST = ROOT / "docs/testing/world-war-legibility-playtest.md"


def code(path: Path) -> str:
    """The file without its comments (a `#` outside a quoted string starts one)."""
    out = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        cut, quoted = len(line), False
        for i, ch in enumerate(line):
            if ch == '"':
                quoted = not quoted
            elif ch == "#" and not quoted:
                cut = i
                break
        out.append(line[:cut])
    return "\n".join(out)


def braced(text: str, header: str) -> str:
    """The body of the first block whose opening matches `header` (a regex ending in `{`)."""
    m = re.search(header, text, re.M)
    assert m, header
    depth, i = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[m.end():i - 1]


def words(text: str) -> str:
    return " ".join(text.split())


def top_level(body: str) -> list[str]:
    """The top-level statements of a block body (`key op value` or `key op { ... }`), each as one line of words."""
    tokens = re.findall(r"[{}]|\?=|>=|<=|[=<>]|[^\s{}=<>?]+", body)
    out, i = [], 0
    while i < len(tokens):
        if tokens[i + 2] != "{":
            out.append(" ".join(tokens[i:i + 3]))
            i += 3
            continue
        depth, j = 0, i + 2
        while True:
            depth += {"{": 1, "}": -1}.get(tokens[j], 0)
            j += 1
            if depth == 0:
                break
        out.append(" ".join(tokens[i:j]))
        i = j
    return out


def loc() -> dict[str, str]:
    out = {}
    for path in sorted(LOC_DIR.glob("*_l_english.yml")):
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r'^ ([A-Za-z0-9_.\-]+):\d* "(.*)"', line)
            if m:
                out[m.group(1)] = m.group(2)
    return out


def triggered_descs(status: str) -> dict[str, str]:
    """Each triggered_desc's key mapped to its trigger, as one line of words."""
    out = {}
    for m in re.finditer(r"triggered_desc = \{", status):
        body = braced(status[m.start():], r"triggered_desc = \{")
        desc = re.search(r"desc = (\S+)", body).group(1)
        out[desc] = words(braced(body, r"trigger = \{"))
    return out


class TensionBreakdownTest(unittest.TestCase):
    """ww_ideological_tension is the clamped sum of the terms the hover reads."""

    TERMS = ("ww_tension_rival_term", "ww_tension_opposed_term", "ww_tension_camp_term",
             "ww_tension_nuclear_term", "ww_tension_war_term")

    @classmethod
    def setUpClass(cls):
        cls.values = code(VALUES)
        cls.loc = loc()

    def test_the_total_is_the_clamped_sum_of_the_terms(self):
        self.assertEqual(words(braced(self.values, r"^ww_ideological_tension = \{")),
                         "value = ww_tension_sum min = 0 max = 100")
        self.assertEqual(words(braced(self.values, r"^ww_tension_sum = \{")),
                         "value = ww_tension_rival_term add = ww_tension_opposed_term add = ww_tension_camp_term "
                         "add = ww_tension_nuclear_term add = ww_tension_war_term")
        self.assertEqual(words(braced(self.values, r"^ww_tension_opposed_term = \{")),
                         "value = ww_tension_opposed_count multiply = 10")

    def test_each_term_is_one_condition(self):
        expected = {
            "ww_tension_rival_term": ("any_rival_country", "add = 20"),
            "ww_tension_camp_term": ("country_is_fascist = yes", "add = 15"),
            "ww_tension_nuclear_term": ("has_modifier = nuclear_power", "add = -30"),
            "ww_tension_war_term": ("is_at_war = yes", "add = 20"),
        }
        for term, (test, amount) in expected.items():
            body = words(braced(self.values, rf"^{term} = \{{"))
            self.assertTrue(body.startswith("value = 0 if = { limit = {"), term)
            self.assertIn(test, body, term)
            self.assertIn(amount, body, term)
        self.assertIn("country_is_communist = yes } add = 10",
                      words(braced(self.values, r"^ww_tension_camp_term = \{")))
        count = words(braced(self.values, r"^ww_tension_opposed_count = \{"))
        self.assertIn("every_country = {", count)
        self.assertIn("ROOT = { country_has_opposed_ideology = { TARGET = prev } } } add = 1 }", count)

    def test_the_hover_reads_every_term_and_types_no_term_figure(self):
        tt = self.loc["je_world_war_tension_tt"]
        for value in self.TERMS + ("ww_tension_opposed_count", "ww_tension_sum", "ww_ideological_tension"):
            self.assertIn(f"ScriptValue('{value}')", tt, value)
        figures = re.findall(r"#v (\d+)%#!", tt)
        self.assertEqual(sorted(figures), ["0", "100"], "only the clamp is typed; each term is read")
        self.assertIn("je_world_war_tension_tt", self.loc["je_world_war_tension_line"])


class BrinkConditionsTest(unittest.TestCase):
    """The entry's list of what The Brink of War needs reads the event's own triggers."""

    @classmethod
    def setUpClass(cls):
        cls.triggers = code(TRIGGERS)
        cls.je = code(JE)
        cls.events = code(EVENTS)
        cls.status = braced(cls.je, r"^\tstatus_desc = \{")
        cls.descs = triggered_descs(cls.status)
        cls.loc = loc()
        cls.brink = braced(cls.events, r"^world_war_events\.5 = \{")

    def test_the_event_reads_the_named_triggers(self):
        trigger = words(braced(self.brink, r"^\ttrigger = \{"))
        self.assertEqual(trigger, "NOT = { has_variable = ww_active_phase } world_war_conditions_met = yes "
                                  "ww_brink_tension_reached = yes")
        pick = words(braced(self.brink, r"random_rival_country = \{"))
        self.assertEqual(pick, "limit = { ww_brink_rival_qualifies = yes } save_scope_as = war_target")

    def test_every_condition_is_listed_or_holds_while_the_list_shows(self):
        conditions = set(top_level(braced(self.triggers, r"^world_war_conditions_met = \{")))
        listed = {
            "ww_brink_world_clear = yes",
            "any_rival_country = { ww_brink_rival_qualifies = yes }",
            "ww_brink_three_great_powers = yes",
            "te_has_renounced_plays = no",
        }
        # The entry ends without the rank or the technology (its failure and invalid outcomes), and the list shows
        # only outside our own world war and its peace (ww_brink_list_shown).
        guaranteed = {
            "country_rank >= rank_value:great_power",
            "ww_era_reached = yes",
            "NOT = { has_variable = ww_active_phase }",
            "NOT = { has_variable = ww_peace_concluded }",
        }
        self.assertEqual(conditions, listed | guaranteed,
                         "a new condition of The Brink of War needs a line in the entry's list")
        shown = words(braced(self.triggers, r"^ww_brink_list_shown = \{"))
        for line in ("NOT = { has_variable = ww_active_phase }", "NOT = { has_variable = ww_peace_concluded }"):
            self.assertIn(line, shown)

    def test_each_line_reads_its_condition(self):
        pairs = {
            "je_world_war_brink_tension_met": "ww_brink_tension_reached = yes",
            "je_world_war_brink_rival_met": "any_rival_country = { ww_brink_rival_qualifies = yes }",
            "je_world_war_brink_rival_named": "has_variable = ww_brink_rival any_rival_country = { this = root.var:ww_brink_rival ww_brink_rival_qualifies = yes }",
            "je_world_war_brink_powers_met": "ww_brink_three_great_powers = yes",
            "je_world_war_brink_clear_met": "ww_brink_world_clear = yes",
            "je_world_war_brink_renounced_unmet": "te_has_renounced_plays = yes",
            "je_world_war_brink_cooldown_unmet": "has_variable = ww_brink_recent",
        }
        for key, test in pairs.items():
            self.assertIn(key, self.descs, key)
            self.assertIn(test, self.descs[key], key)
        for key, trigger in self.descs.items():
            if key.startswith("je_world_war_brink_"):
                self.assertTrue(trigger.startswith("ww_brink_list_shown = yes"), key)
                self.assertIn(key, self.loc, key)
        # each met line's unmet twin follows it in the same first_valid
        for stem in ("tension", "rival", "powers", "clear"):
            self.assertIn(f"je_world_war_brink_{stem}_unmet", self.descs)
            self.assertIn("@red_cross!", self.loc[f"je_world_war_brink_{stem}_unmet"])
            self.assertIn("@green_checkmark!", self.loc[f"je_world_war_brink_{stem}_met"])

    def test_the_threshold_in_the_text_is_the_trigger_s(self):
        threshold = re.search(r"ww_ideological_tension >= (\d+)",
                              braced(self.triggers, r"^ww_brink_tension_reached = \{")).group(1)
        for key in ("je_world_war_brink_tension_met", "je_world_war_brink_tension_unmet"):
            self.assertIn(f"#v {threshold}%#!", self.loc[key])
        crisis = self.descs["je_world_war_status_crisis"]
        self.assertEqual(crisis, f"ww_ideological_tension >= {threshold}")

    def test_the_cooldown_marker_lasts_the_cooldown(self):
        self.assertIn("cooldown = { days = long_modifier_time }", words(self.brink))
        immediate = words(braced(self.brink, r"^\timmediate = \{"))
        self.assertIn("set_variable = { name = ww_brink_recent days = long_modifier_time }", immediate)
        vanilla = json.loads(VANILLA_VALUES.read_text(encoding="utf-8"))
        days = int(vanilla["long_modifier_time"][1])
        self.assertEqual(days, 3650)
        self.assertIn("Ten years", self.loc["je_world_war_brink_cooldown_unmet"])

    def test_the_monthly_chance_in_the_text_follows_from_the_pool(self):
        pool = braced(self.je, r"random_events = \{")
        weights = {ev: int(w) for w, ev in re.findall(r"(\d+) = (\S+)", pool)}
        brink = weights.pop("world_war_events.5")
        everything = brink / (brink + sum(weights.values()))
        # Only the nothing entry and The Brink of War can be eligible, at the most
        alone = brink / (brink + weights["0"])
        stated = int(re.search(r"about #v (\d+)%#! a month", self.loc["je_world_war_brink_chance"]).group(1))
        self.assertLessEqual(round(everything * 100), stated)
        self.assertGreaterEqual(round(alone * 100), stated)

    def test_the_rival_the_list_names_is_one_the_event_could_pick(self):
        pulse = words(braced(self.je, r"on_monthly_pulse = \{"))
        self.assertIn("ordered_rival_country = { limit = { ww_brink_rival_qualifies = yes } order_by = gdp max = 1 "
                      "root = { set_variable = { name = ww_brink_rival value = prev } } }", pulse)
        self.assertIn("Var('ww_brink_rival')", self.loc["je_world_war_brink_rival_named"])


class CampsTest(unittest.TestCase):
    """The camps hover names every law the camp triggers test, and the activation list names our camp."""

    def test_every_camp_law_is_named(self):
        triggers = code(TRIGGERS)
        tt = loc()["je_world_war_camps_tt"]
        for camp in ("country_is_democratic", "country_is_communist", "country_is_fascist",
                     "country_is_authoritarian"):
            for law in re.findall(r"law_type:(\w+)", braced(triggers, rf"^{camp} = \{{")):
                if camp == "country_is_democratic" and law in ("law_single_party_state", "law_autocracy"):
                    continue  # the NOR: the voting laws share their lawgroup
                self.assertIn(f"${law}$", tt, f"{camp}: {law}")

    def test_the_activation_list_names_our_camp(self):
        possible = words(braced(code(JE), r"^\tpossible = \{"))
        self.assertIn("ww_opposed_great_power_exists_tt = yes", possible)
        self.assertNotIn("any_country", possible, "a bare iterator prints script on the inactive page")
        tt = words(braced(code(TRIGGERS), r"^ww_opposed_great_power_exists_tt = \{"))
        texts = re.findall(r"text = (\w+)", tt)
        self.assertEqual(len(texts), 4)
        strings = loc()
        for text in texts:
            self.assertIn(text, strings)
        self.assertEqual(tt.count("ww_opposed_great_power_exists = yes"), 4)


class BrinkSelfCheckTest(unittest.TestCase):
    """TE_SELF_CHECK ww_brink_play: stored before the play, a verdict three days on, a witness as it opens."""

    @classmethod
    def setUpClass(cls):
        cls.events = EVENTS.read_text(encoding="utf-8-sig")
        brink = braced(cls.events, r"^world_war_events\.5 = \{")
        cls.launch = braced(brink, r"option = \{")

    def test_the_facts_are_stored_before_the_play_is_created(self):
        check = self.launch.index("TE_SELF_CHECK START ww_brink_play")
        self.assertLess(self.launch.index("has_global_variable = ww_brink_selfcheck_done"), check)
        self.assertLess(check, self.launch.index("create_diplomatic_play = {"))
        self.assertLess(self.launch.index("trigger_event = { id = world_war_events.900 days = 3 }"),
                        self.launch.index("create_diplomatic_play = {"))
        for var in ("ww_brink_chk_target", "ww_brink_chk_pariah", "ww_brink_chk_busy", "ww_brink_chk_target_busy",
                    "ww_brink_chk_opened"):
            self.assertIn(f"name = {var}", self.launch)

    def test_the_verdict_has_every_outcome(self):
        verdict = braced(self.events, r"^world_war_events\.900 = \{")
        self.assertIn("hidden = yes", verdict)
        self.assertNotIn("\ttrigger = {", verdict, "a delayed event takes no trigger")
        for line in ("TE_SELF_CHECK OK ww_brink_play", "TE_SELF_CHECK BROKEN ww_brink_play",
                     "TE_SELF_CHECK NO_VERDICT ww_brink_play"):
            self.assertIn(line, verdict)
        self.assertIn("var:ww_brink_chk_opened ?= 1", verdict)
        self.assertIn("is_diplomatic_play_type = dp_contain_threat", verdict)
        self.assertIn("remove_global_variable = ww_brink_chk_armed", verdict)

    def test_the_witness_marks_the_play_it_was_armed_for(self):
        hook = braced(code(ON_ACTIONS), r"^ww_brink_on_play_started = \{")
        self.assertIn("has_global_variable = ww_brink_chk_armed", hook)
        self.assertIn("this = scope:initiator.var:ww_brink_chk_target", hook)
        self.assertIn("set_variable = { name = ww_brink_chk_opened value = 1 }", words(hook))
        self.assertIn("ww_brink_on_play_started", braced(code(ON_ACTIONS), r"^on_diplomatic_play_started = \{"))

    def test_the_play_test_list_names_the_check_and_its_fallbacks(self):
        doc = PLAYTEST.read_text(encoding="utf-8")
        self.assertIn("TE_SELF_CHECK … ww_brink_play", doc)
        self.assertIn("dp_contain_threat", doc)


if __name__ == "__main__":
    unittest.main()
