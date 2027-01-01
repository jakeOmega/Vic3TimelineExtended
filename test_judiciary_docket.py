"""Landmark cases, wave 2: the docket
(docs/superpowers/specs/2026-12-24-judiciary-landmark-cases-wave-2-design.md).

What the engine would never report:

- A case missing from one of the ladders by te_jud_lc_case: no term, no text,
  or a ruling that is never recorded.
- A gate that forgets the switch, so an unfinished feature reaches a player.
- A second writer of a precedent's modifier, or a lean term the tooltip leaves
  out, so the figure beside the bar doesn't add up.

No game install needed.
"""

import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
KEYS = ("strike", "dossier", "trust", "gold", "seizure", "schools", "archive", "title", "climate", "warrant",
        "formula", "shift", "smoke", "capture", "damages", "driver", "robot")
STATE = {2, 4, 5, 6, 7, 8, 9, 10, 11, 14, 17}
RIGHTS = {6, 7, 8, 10}
# Always there: nothing to repeal, so the case is never moot by its subject.
NO_SUBJECT = {2, 8, 13, 16}
CASES = range(1, len(KEYS) + 1)
NS = "te_jud_docket_events"


def read(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as handle:
        return handle.read()


def code(text):
    """The script without its comments."""
    return "\n".join(line.split("#", 1)[0].rstrip() for line in text.split("\n"))


def block(text, name):
    """The body of the top-level entry `name`."""
    match = re.search(rf"^{re.escape(name)} = \{{\n(.*?)^\}}", text, re.M | re.S)
    if not match:
        raise AssertionError(f"no entry {name}")
    return match.group(1)


def cases_in(text):
    return [int(n) for n in re.findall(r"var:te_jud_lc_case \?= (\d+)", text)]


TRIGGERS = code(read("common", "scripted_triggers", "te_judiciary_docket_triggers.txt"))
VALUES = code(read("common", "script_values", "te_judiciary_docket_values.txt"))
EFFECTS = code(read("common", "scripted_effects", "te_judiciary_docket_effects.txt"))
MODIFIERS = code(read("common", "static_modifiers", "te_judiciary_docket_modifiers.txt"))
ON_ACTIONS = code(read("common", "on_actions", "te_judiciary_docket_on_actions.txt"))
CUSTOM_LOC = code(read("common", "customizable_localization", "te_judiciary_docket_custom_loc.txt"))
EVENTS = code(read("events", "te_jud_docket_events.txt"))
GUI = read("gui", "te_national_politics_tab.gui")
CARD = GUI[GUI.index("type te_np_card_cases"):GUI.index("type te_np_card_friction")]


def loc():
    found = {}
    folder = os.path.join(REPO, "localization", "english")
    for name in os.listdir(folder):
        if name.endswith(".yml"):
            for match in re.finditer(r'^ ([\w.\-]+):\d* "(.*)"\s*$', read("localization", "english", name), re.M):
                found[match.group(1)] = match.group(2)
    return found


class SwitchTest(unittest.TestCase):
    def test_every_way_in_reads_the_switch(self):
        gate = "te_jud_landmark_docket_on = yes"
        for name in ("te_jud_lc_can_file", "te_jud_lc_up_in_force", "te_jud_lc_no_in_force"):
            self.assertIn(gate, block(TRIGGERS, name), name)
        self.assertIn(gate, block(VALUES, "te_np_lc_on"))
        self.assertIn(f"NOT = {{ {gate} }}", block(EFFECTS, "te_jud_lc_monthly"), "the teardown")
        for n in CASES:
            self.assertIn("te_jud_lc_can_file = yes", block(EVENTS, f"{NS}.{n}"), n)

    def test_the_section_is_drawn_only_with_it(self):
        self.assertIn("ScriptValue('te_np_lc_on')", CARD.split("direction", 1)[0])


class CasesTest(unittest.TestCase):
    def setUp(self):
        self.loc = loc()

    def test_each_case_has_its_event_and_roll(self):
        rolls = re.findall(rf"\d+ = {NS}\.(\d+)", ON_ACTIONS)
        self.assertEqual([int(n) for n in rolls], list(CASES))
        for n, key in enumerate(KEYS, 1):
            event = block(EVENTS, f"{NS}.{n}")
            self.assertIn(f"te_jud_lc_file = {{ ID = {n} }}", event)
            self.assertIn(f"NOT = {{ has_variable = te_jud_lc_side_{key} }}", event, "once per country")
            self.assertIn(f"te_jud_lc_subject_{key} = yes", event)
            self.assertEqual(n in STATE, f"name = {NS}.{n}.e" in event, f"{key}: leaning is for state cases")

    def test_each_ladder_has_every_case(self):
        every = list(CASES)
        for text, name in ((EFFECTS, "te_jud_lc_decide"), (EFFECTS, "te_jud_lc_preview"),
                           (EFFECTS, "te_jud_lc_save_groups"), (VALUES, "te_jud_lc_t_groups")):
            self.assertEqual(cases_in(block(text, name)), every, name)
        self.assertEqual(set(cases_in(block(TRIGGERS, "te_jud_lc_state_case"))), STATE)
        self.assertEqual(set(cases_in(block(TRIGGERS, "te_jud_lc_rights_case"))), RIGHTS)
        self.assertEqual(set(cases_in(block(TRIGGERS, "te_jud_lc_subject_gone"))), set(every) - NO_SUBJECT)
        monthly = re.findall(r"te_jud_lc_refresh_key = \{ KEY = (\w+) \}", block(EFFECTS, "te_jud_lc_monthly"))
        self.assertEqual(monthly, list(KEYS))
        for n, key in enumerate(KEYS, 1):
            record = block(EFFECTS, "te_jud_lc_decide")
            self.assertRegex(record, rf"\?= {n} \}}\s+te_jud_lc_record = \{{ KEY = {key} ")
            self.assertRegex(block(EFFECTS, "te_jud_lc_preview"), rf"\?= {n} \}}\s+add_modifier = te_jud_lc_p_{key}_")

    def test_the_groups_that_answer_are_the_groups_that_weigh(self):
        weigh = re.findall(r"add = ig:(\w+)\.ig_clout\s+subtract = ig:(\w+)\.ig_clout", block(VALUES, "te_jud_lc_t_groups"))
        answer = re.findall(r"ig:(\w+) \?= \{ save_scope_as = te_jud_lc_for \}\s+ig:(\w+) \?= "
                            r"\{ save_scope_as = te_jud_lc_against \}", block(EFFECTS, "te_jud_lc_save_groups"))
        self.assertEqual(len(weigh), len(KEYS))
        self.assertEqual(weigh, answer)

    def test_each_case_has_its_modifiers_and_text(self):
        for n, key in enumerate(KEYS, 1):
            for side in ("up", "no"):
                name = f"te_jud_lc_p_{key}_{side}"
                self.assertGreaterEqual(len(re.findall(r"_(?:add|mult) = ", block(MODIFIERS, name))), 2, name)
                self.assertTrue(self.loc.get(name) and self.loc.get(name + "_desc"), name)
                self.assertIn(name, self.loc[f"te_np_lc_row_{side}_{key}_tt"])
            wanted = [f"{NS}.{n}.{s}" for s in "tdfabc"] + [f"{NS}.20.d_{key}", f"{NS}.21.d_{key}",
                      f"te_np_lc_name_{key}", f"te_np_lc_ask_{key}", f"te_np_lc_row_{key}", f"te_np_lc_past_row_{key}"]
            for loc_key in wanted:
                self.assertIn(loc_key, self.loc)
            self.assertIn(f"te_np_lc_ask_{key}", CUSTOM_LOC)
            for number in (20, 21):
                self.assertIn(f"{NS}.{number}.d_{key}", block(EVENTS, f"{NS}.{number}"))
            for piece in (f"te_np_lc_row_{key}\"", f"te_np_lc_past_row_{key}\"", f"te_np_lc_code_{key}'",
                          f"te_np_lc_past_{key}'"):
                self.assertIn(piece, CARD)


class GoneTest(unittest.TestCase):
    """A case whose subject or court went away: no ruling on it, no bill for it, and a notice."""

    def option(self, name):
        start = EVENTS.index(f"name = {NS}.{name}\n")
        return EVENTS[start:EVENTS.index("\n\t}\n", start)]

    def test_what_a_case_needs_to_be_filed_it_needs_to_go_on(self):
        for key, laws in (("seizure", ("law_command_economy", "law_cooperative_ownership")),
                          ("schools", ("law_public_schools",))):
            for law in laws:
                self.assertIn(law, block(TRIGGERS, f"te_jud_lc_subject_{key}"))

    def test_a_dropped_case_is_told(self):
        monthly = block(EFFECTS, "te_jud_lc_monthly")
        self.assertEqual(monthly.count("te_jud_lc_moot = yes"), 2, "before a ruling, and before one is put again")
        drops = re.findall(r"te_jud_lc_moot = yes \}\s+post_notification = te_jud_lc_case_dropped\s+te_jud_lc_clear = yes",
                           monthly)
        self.assertEqual(len(drops), 2)
        self.assertIn("te_jud_lc_subject_gone = yes", block(TRIGGERS, "te_jud_lc_moot"))

    def test_an_answer_that_would_do_nothing_is_not_offered(self):
        for name in ("20.b", "20.c", "20.e", "21.b"):
            self.assertIn("NOT = { te_jud_lc_subject_gone = yes }", self.option(name), name)
        for name in ("20.a", "21.a"):
            self.assertNotIn("\t\ttrigger = {\n\t\t\t", self.option(name).split("custom_tooltip")[0], name)

    def test_the_ai_keeps_a_ruling_it_argued_for(self):
        for name in ("20.b", "20.c", "20.e"):
            self.assertRegex(self.option(name), r"trigger = \{ var:te_jud_lc_brief \?= 2 \}\s+factor = 0", name)
        self.assertRegex(self.option("21.b"), r"brief \?= 1\s+var:te_jud_lc_brief \?= 3\s+\}\s+\}\s+factor = 0")


class LeanTest(unittest.TestCase):
    def test_the_tooltip_lists_every_term(self):
        terms = re.findall(r"te_jud_lc_t_\w+", block(VALUES, "te_jud_lc_lean"))
        self.assertEqual(len(terms), 7)
        self.assertEqual(re.findall(r"ScriptValue\('(te_jud_lc_t_\w+)'\)", loc()["te_np_lc_lean_tt"]), terms)

    def test_a_brief_moves_what_its_option_says(self):
        brief = re.findall(r"te_jud_lc_brief \?= (\d) \}\s+value = (-?\d+)", block(VALUES, "te_jud_lc_t_brief"))
        self.assertEqual(brief, [("1", "-10"), ("2", "10"), ("3", "-25")])
        text = loc()
        for (_, points), name in zip(brief, ("against", "for", "lean")):
            self.assertIn(f"{int(points):+d}#!", text[f"te_jud_lc_brief_{name}_tt"])

    def test_every_case_can_go_either_way(self):
        """Within the terms' reach, each case's settled law can be overcome in both directions."""
        settled = {int(n): int(v) for n, v in
                   re.findall(r"te_jud_lc_case \?= (\d+) \}\s+value = (-?\d+)", block(VALUES, "te_jud_lc_t_settled"))}
        # The movements that speak for a claim; the others can only weigh against it.
        moves = {int(n) for n, body in re.findall(r"te_jud_lc_case \?= (\d+) \}(.*?political_movement_support)",
                                                  block(VALUES, "te_jud_lc_t_movement"), re.S) if "\tadd = " in body}
        for n in CASES:
            start = settled.get(n, 0)
            # A modest swing: 10 points of clout (5), a movement at 5%, the score at 40 or 70, and a brief.
            high = start + 5 + 10 + (4 if n in STATE else 0) + (5 if n in moves else 0) \
                + (10 if n in RIGHTS else 0)
            low = start - 5 - 10 - (2 if n in STATE else 0) - (5 if n in RIGHTS else 0)
            self.assertGreater(high, 0, KEYS[n - 1])
            self.assertLessEqual(low, 0, KEYS[n - 1])


class StateTest(unittest.TestCase):
    def test_one_writer_of_the_precedents(self):
        writers = [name for name in re.findall(r"^(te_jud_lc_\w+) = \{", EFFECTS, re.M)
                   if re.search(r"(?:add|remove)_modifier = te_jud_lc_p_", block(EFFECTS, name))]
        self.assertEqual(writers, ["te_jud_lc_refresh_side", "te_jud_lc_preview"])
        self.assertTrue(block(EFFECTS, "te_jud_lc_preview").strip().startswith("show_as_tooltip"))
        self.assertNotIn("te_jud_lc_p_", EVENTS)

    def test_each_answer_records_a_side(self):
        sides = re.findall(r"te_jud_lc_decide = \{ SIDE = (\d) MONTHS = (\d+) \}", EVENTS)
        self.assertEqual(sorted(sides), [("1", "240"), ("2", "240"), ("3", "120"), ("4", "120"), ("5", "120"),
                                         ("6", "0")])
        options = sum(block(EVENTS, f"{NS}.{n}").count("option = {") for n in (20, 21))
        self.assertEqual(options, len(sides), "an answer that records nothing leaves the case open")

    def test_the_brief_is_the_countrys_own_business(self):
        row = CARD[:CARD.index('text = "te_np_lc_brief_row"')]
        self.assertTrue(row.rstrip().endswith('visible = "[Country.IsLocalPlayer]"'))
        self.assertNotIn("te_jud_lc_t_", loc()["te_np_lc_lean_other_tt"])


if __name__ == "__main__":
    unittest.main()
