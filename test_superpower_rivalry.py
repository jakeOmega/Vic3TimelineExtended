"""Superpower Rivalry and Non-Alignment (docs/systems/mod_systems/superpower_rivalry.md).

Static checks on the script: the switch ships off and every way in reads it,
the teardown clears whatever the system sets, the figures the texts give are the
script's own, and the design's examples come out of the script's values.

Run: python3 test_superpower_rivalry.py
"""
import glob
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))


def _read(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as handle:
        return re.sub(r"#[^\n\"]*(?=\n|$)", "", handle.read())


def _blocks(text):
    """Top-level `name = { ... }` bodies and `name = value` lines."""
    found = {}
    for match in re.finditer(r"^([\w.]+) = (\{)?", text, re.M):
        if not match.group(2):
            found[match.group(1)] = text[match.end():].split("\n", 1)[0].strip()
            continue
        found[match.group(1)] = text[match.end():text.index("\n}", match.end())]
    return found


TRIGGERS = _blocks(_read("common", "scripted_triggers", "te_superpower_triggers.txt"))
VALUES = _blocks(_read("common", "script_values", "te_superpower_values.txt"))
EFFECTS = _blocks(_read("common", "scripted_effects", "te_superpower_effects.txt"))
MODIFIERS = _blocks(_read("common", "static_modifiers", "te_superpower_modifiers.txt"))
BUTTONS = _blocks(_read("common", "scripted_buttons", "te_superpower_buttons.txt"))
ON_ACTIONS = _blocks(_read("common", "on_actions", "te_superpower_on_actions.txt"))
DECISION = _read("common", "decisions", "te_superpower_decisions.txt")
ENTRY = _read("common", "journal_entries", "je_te_superpowers.txt")
EVENTS = _blocks(_read("events", "te_superpower_events.txt"))
ALL_SCRIPT = "\n".join([*EFFECTS.values(), *BUTTONS.values(), *EVENTS.values(), DECISION])


def _loc():
    texts = {}
    for path in glob.glob(os.path.join(REPO, "localization", "english", "*.yml")):
        with open(path, encoding="utf-8-sig") as handle:
            for match in re.finditer(r'^ ([\w.]+):\d* "(.*)"', handle.read(), re.M):
                texts[match.group(1)] = match.group(2)
    return texts


LOC = _loc()


class TestSwitch(unittest.TestCase):
    def test_ships_off(self):
        self.assertEqual(TRIGGERS["te_spr_on"].split(), ["always", "=", "no"])

    def test_every_way_in_reads_the_switch(self):
        self.assertIn("te_spr_on = yes", TRIGGERS["te_spr_runs"])
        self.assertIn("te_spr_runs = yes", TRIGGERS["te_spr_in"])
        self.assertIn("te_spr_runs = yes", TRIGGERS["te_spr_can_declare"])
        self.assertRegex(DECISION, r"is_shown = \{\s*te_spr_runs = yes")
        self.assertRegex(ENTRY, r"trigger = \{\s*te_spr_in = no")
        self.assertRegex(ON_ACTIONS["te_spr_month_on_action"], r"trigger = \{\s*te_spr_on = yes")
        self.assertIn("te_spr_on = yes", EFFECTS["te_spr_hasten"])
        self.assertRegex(EFFECTS["te_spr_repair_after_civil_war"], r"limit = \{\s*te_spr_runs = yes")

    def test_other_systems_use_only_the_guarded_ways_in(self):
        allowed = {"te_spr_detente_with", "te_spr_can_declare", "te_spr_declare", "te_spr_hasten",
                   "te_spr_repair_after_civil_war"}
        ours = re.compile(r"(te_superpower_\w+|je_te_superpowers)\.txt$")
        for folder in ("common", "events"):
            for path in glob.glob(os.path.join(REPO, folder, "**", "*.txt"), recursive=True):
                if ours.search(path) or path.endswith("extra_concepts.txt"):
                    continue
                with open(path, encoding="utf-8-sig") as handle:
                    self.assertLessEqual(set(re.findall(r"\bte_spr_\w+", handle.read())), allowed, path)

    def test_a_country_takes_the_stance_only_when_it_may(self):
        for path in (("events", "decolonization_events.txt"),):
            text = _read(*path)
            calls = len(re.findall(r"te_spr_declare = yes", text))
            guarded = len(re.findall(r"limit = \{ te_spr_can_declare = yes \}\s*te_spr_declare = yes", text))
            self.assertEqual((calls, guarded), (1, 1), path)


class TestTeardown(unittest.TestCase):
    CLEAR = EFFECTS["te_spr_clear"] + EFFECTS["te_spr_clear_neutral"] + EFFECTS["te_spr_clear_pole"]

    def test_every_variable_is_cleared(self):
        names = set(re.findall(r"set_variable = (?:\{ name = )?(te_spr_\w+)", ALL_SCRIPT))
        names -= {"te_spr_out", "te_spr_f_"}  # te_spr_out is timed: the last event reads it
        names |= {f"te_spr_f_{kind}" for kind in re.findall(r"KIND = (\w+)", EFFECTS["te_spr_shocks_of"])}
        self.assertGreater(len(names), 8)
        for name in names:
            self.assertRegex(self.CLEAR, rf"remove_variable = {name}\b", name)

    def test_switching_off_ends_every_timed_modifier(self):
        """The rivalry's own end leaves them to run out; the switch must not (seen in the 1946 test game)."""
        self.assertIn("te_spr_switched_off = yes", ON_ACTIONS["te_spr_off_on_action"])
        body = EFFECTS["te_spr_switched_off"]
        self.assertIn("te_spr_clear = yes", body)
        for name in set(re.findall(r"add_modifier = \{ name = (\w+)", ALL_SCRIPT)):
            self.assertRegex(body, rf"has_modifier = {name}\b")
            self.assertRegex(body, rf"MODIFIER = {name}\b")
        self.assertNotIn("remove_modifier", EFFECTS["te_spr_clear"])

    def test_every_global_is_cleared(self):
        names = set(re.findall(r"set_global_variable = (?:\{ name = )?(te_spr_\w+)", ALL_SCRIPT))
        self.assertGreater(len(names), 10)
        for name in names:
            self.assertRegex(self.CLEAR, rf"remove_global_variable = {name}\b", name)

    def test_the_last_event_outlives_its_answer(self):
        """te_spr.5 can wait three months for an answer, and reads te_spr_out then."""
        terms = re.findall(r"name = te_spr_out value = \d days = (\d+)", ALL_SCRIPT)
        self.assertGreater(len(terms), 4)
        for days in terms:
            self.assertGreater(int(days), 31 * int(re.search(r"duration = (\d+)", EVENTS["te_spr.5"]).group(1)))

    def test_script_adds_only_timed_modifiers(self):
        for name, term in re.findall(r"add_modifier = \{ name = (\w+)([^}]*)\}", ALL_SCRIPT):
            self.assertRegex(term, r"months = \d+", name)
        declared = set(re.findall(r"modifier = (te_spr_\w+)", ENTRY))
        added = set(re.findall(r"add_modifier = \{ name = (\w+)", ALL_SCRIPT))
        self.assertEqual(declared | added, set(MODIFIERS))
        self.assertFalse(declared & added)


def _number(name):
    return float(VALUES[name])


class TestFigures(unittest.TestCase):
    def shocks(self):
        found = dict(re.findall(r"KIND = (\w+) N = (\d+)", EFFECTS["te_spr_shocks_of"]))
        found["crisis"] = re.search(r"te_spr_f_crisis\s+te_spr_add_strain = \{ N = (\d+)", EFFECTS["te_spr_shocks"]).group(1)
        return found

    def test_concept_gives_the_scripts_figures(self):
        text = LOC["concept_te_spr_strain_desc"]
        shocks = self.shocks()
        for words, kind in (("A nuclear crisis between them", "crisis"), ("War with a member of the other's bloc", "war"),
                            ("Arms for an enemy of the other's friends", "arms"), ("A covert operation caught", "spying")):
            self.assertIn(f"{words}: {shocks[kind]}", text)
        self.assertIn(f"starts at {VALUES['te_spr_level_base']}.", text)
        self.assertIn(f"At {VALUES['te_spr_detente_line']} or less", text)
        ideology = re.search(r"add = (\d+)", VALUES["te_spr_l_ideo_calc"]).group(1)
        self.assertIn(f"Opposed ideologies add {ideology}.", text)
        pledge, treaty = re.findall(r"subtract = (\d+)", VALUES["te_spr_l_pact_calc"])
        self.assertIn(f"takes off {pledge}, and an Arms Limitation treaty {treaty}.", text)

    def test_summit(self):
        change = re.search(r"te_spr_add_strain = \{ N = -(\d+)", EFFECTS["te_spr_summit_held"]).group(1)
        self.assertIn(f"#G {change}#!", LOC["te_spr_summit_held_tt"])
        self.assertIn(f"Strain falls by up to #G {change}#!", LOC["te_spr_propose_tt"])
        self.assertRegex(EFFECTS["te_spr_propose"], r"te_spr_met days = 1095")

    def test_an_ai_answers_as_the_button_says(self):
        """Its two answers test the one sum the button shows, each the other's opposite."""
        self.assertIn("te_spr_talks >= te_spr_talks_line", EVENTS["te_spr.2"])
        self.assertIn("te_spr_talks < te_spr_talks_line", EVENTS["te_spr.2"])
        for part in re.findall(r"add = (te_spr_talks_\w+)", VALUES["te_spr_talks"]):
            self.assertIn(f"ScriptValue('{part}')", LOC["TE_SPR_SUMMIT_BUTTON_DESC"])

    def test_leaving_has_one_price(self):
        self.assertIn("te_spr_barred days = 3650", EFFECTS["te_spr_go_over"])
        self.assertIn("#R 10#! years", LOC["te_spr_go_over_tt"])
        self.assertEqual(ALL_SCRIPT.count("te_spr_went_over months"), 1)

    def test_a_war_between_them_is_no_calm(self):
        rise = re.search(r"else = \{\s*te_spr_add_strain = \{ N = (\d+)", EFFECTS["te_spr_drift"]).group(1)
        self.assertIn(f"raises it by {rise} a month", LOC["concept_te_spr_strain_desc"])
        self.assertRegex(EFFECTS["te_spr_drift"], r"te_spr_calm_line\s*te_spr_at_peace = yes")
        self.assertIn("te_spr_at_peace = yes", VALUES["te_spr_dividend_now"])

    def test_leaning_on_a_neutral(self):
        values = re.findall(r"change_relations = \{ country = scope:te_spr_(\w+) value = (-?\d+)", EVENTS["te_spr.4"])
        self.assertEqual(values, [("presser", "15"), ("ahead", "-20"), ("presser", "-25")])
        text = LOC["te_spr_lean_on_tt"]
        for figure in ("#G 20#!", "#G 15#!", "#R 25#!"):
            self.assertIn(figure, text)


class TestDesign(unittest.TestCase):
    """The design's worked examples, on the script's own figures."""

    def level(self, relations, opposed=False, pledge=False, limits=False):
        ideology = int(re.search(r"add = (\d+)", VALUES["te_spr_l_ideo_calc"]).group(1))
        off = [int(n) for n in re.findall(r"subtract = (\d+)", VALUES["te_spr_l_pact_calc"])]
        divide = int(re.search(r"divide = (-?\d+)", VALUES["te_spr_l_rel_calc"]).group(1))
        return (_number("te_spr_level_base") + round(relations / divide) + (ideology if opposed else 0)
                - (off[0] if pledge else 0) - (off[1] if limits else 0))

    def test_where_strain_settles(self):
        self.assertEqual(self.level(-50, opposed=True), 57)
        self.assertEqual(self.level(-20, opposed=True), 47)
        self.assertEqual(self.level(20, opposed=True, limits=True), 23)
        self.assertEqual(self.level(50), 8)

    def test_agreements_alone_dont_settle_an_ideological_quarrel(self):
        calm = _number("te_spr_calm_line")
        self.assertGreater(self.level(0, limits=True), calm)
        self.assertGreater(self.level(30, opposed=True, pledge=True, limits=True), calm)
        self.assertLessEqual(self.level(50), calm)

    def test_a_pair_opens_well_above_where_it_ends(self):
        """A pair that opened at once with the prestige it needs isn't already on its way out."""
        ends = {float(n) for n in re.findall(r"multiply = (0\.\d+)", EFFECTS["te_spr_count_fit"])}
        self.assertEqual(ends, {0.25})
        self.assertGreater(_number("te_spr_open_share"), 0.3)
        self.assertLess(_number("te_spr_open_share"), 0.3998)  # the Soviet Union's in the 1946 test game

    def test_a_scenario_can_open_at_the_first_pulse(self):
        wait = int(re.search(r"te_spr_wait value = (\d+)", EFFECTS["te_spr_hasten"]).group(1))
        self.assertEqual(wait + 1, _number("te_spr_months_needed"))

    def test_hostile_pairs_are_courted_over(self):
        self.assertGreaterEqual(self.level(-20, opposed=True), _number("te_spr_court_line"))


if __name__ == "__main__":
    unittest.main()
