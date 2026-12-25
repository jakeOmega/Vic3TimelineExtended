"""Rebellions (docs/systems/mod_systems/rebellions.md).

Holds what a mistake would hide: one switch in front of everything, records and modifiers cleared whole, a war that
always settles, no culture in the text's reach, and the figures typed in the text the script's own.
"""
import re
import sys
import unittest
from pathlib import Path

from test_proxy_war import _block, _read

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_rebellion_ground as ground  # noqa: E402

TRIGGERS = _read("common/scripted_triggers/te_rebellion_triggers.txt")
EFFECTS = _read("common/scripted_effects/te_rebellion_effects.txt")
VALUES = _read("common/script_values/te_rebellion_values.txt")
MODIFIERS = _read("common/static_modifiers/te_rebellion_modifiers.txt")
SGUIS = _read("common/scripted_guis/te_rebellion_sguis.txt")
PULSE = _read("common/on_actions/te_rebellion_on_actions.txt")
ACTIONS = _read("common/diplomatic_actions/te_rebellion_actions.txt")
ENTRY = _read("common/journal_entries/je_te_rebellions.txt")
EVENTS = _read("events/te_rebellion_events.txt")
GOALS = _read("common/war_goal_types/te_rebel_victory.txt") + _read("common/war_goal_types/te_rebel_suppression.txt")
WIDGET = _read("gui/journal_entry_widgets/te_rebellions_widget.gui")
LOC = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))
TEXT = dict(re.findall(r'^ ([\w.]*te_reb[\w.]*):0 "(.*)"', LOC, re.M))


def _names(text):
    return set(re.findall(r"^(te_reb_\w+) = \{", text, re.M))


class SwitchTests(unittest.TestCase):
    def test_every_way_in_reads_the_switch(self):
        self.assertIn("te_reb_on = yes", _block(TRIGGERS, "te_reb_country"))
        self.assertIn("te_reb_on = yes", _block(TRIGGERS, "te_reb_stands"))
        for action in ("te_reb_back_action", "te_reb_help_action"):
            body = _block(ACTIONS, action)
            for gate in ("selectable", "potential"):
                self.assertRegex(body, rf"{gate} = \{{\s+te_reb_on = yes", f"{action} {gate}")
        self.assertIn("te_reb_on = yes", _block(TRIGGERS, "te_reb_may_meddle"))

    def test_off_ends_a_running_record(self):
        body = _block(PULSE, "te_reb_monthly_country")
        self.assertRegex(body, r"limit = \{ te_reb_on = no \}\s+te_reb_close = yes")
        self.assertIn("has_variable = te_reb_open", body)
        self.assertIn("te_reb_stands = no", _block(ENTRY, "je_te_rebellions"))

    def test_nothing_else_in_the_mod_calls_in(self):
        """While the switch is off, no other file may start a rebellion."""
        for folder in ("common", "events"):
            for path in (ROOT / folder).rglob("*.txt"):
                if "te_rebel" in path.name or path.name == "te_reb_ground_generated.txt":
                    continue
                self.assertNotRegex(path.read_text(encoding="utf-8-sig"), r"\bte_reb_start = \{", str(path))


class RecordTests(unittest.TestCase):
    def test_every_variable_is_cleared(self):
        code = EFFECTS + EVENTS + SGUIS
        written = set(re.findall(r"set_variable = (?:\{ name = )?(te_reb_\w+)", code))
        cleared = set(re.findall(r"remove_variable = (te_reb_\w+)", code))
        timed = set(re.findall(r"set_variable = \{ name = (te_reb_\w+) days = \d+ \}", code))
        # a quiet state, a look and a lull outlive the record on purpose, and end by themselves
        self.assertEqual(written - cleared, {"te_reb_look", "te_reb_lull"})
        self.assertTrue({"te_reb_look", "te_reb_lull", "te_reb_quiet"} <= timed)

    def test_a_seat_leaves_whole(self):
        """Everything te_reb_fill_record and the month write on a seat goes with te_reb_leave."""
        seat = set(re.findall(r"set_variable = \{ name = (te_reb_\w+)",
                              _block(EFFECTS, "te_reb_start") + _block(EFFECTS, "te_reb_fill_record")
                              + _block(EFFECTS, "te_reb_seat_month")))
        gone = set(re.findall(r"remove_variable = (te_reb_\w+)", _block(EFFECTS, "te_reb_leave")))
        self.assertEqual(seat - gone, set())

    def test_a_timed_modifier_is_dropped_before_it_is_added(self):
        for text, name in ((EFFECTS, "effects"), (EVENTS, "events")):
            for match in re.finditer(r"add_modifier = \{ name = (\w+)", text):
                before = text[max(0, match.start() - 1600):match.start()]
                self.assertRegex(before, rf"MODIFIER = {match[1]} |te_reb_unmark_state = yes|MODIFIER = \$MODIFIER\$",
                                 f"{name}: {match[1]}")

    def test_the_entry_carries_the_country_modifiers(self):
        for name in ("cost", "reform", "sweeps", "weary"):
            self.assertEqual(ENTRY.count(f"modifier = te_reb_{name}_modifier"), 1)
            self.assertNotIn(f"name = te_reb_{name}_modifier", EFFECTS + EVENTS)


class WarTests(unittest.TestCase):
    def test_the_shape_of_the_war_of_independence(self):
        create = _block(EFFECTS, "te_reb_open_war")
        for line in ("type = dp_te_rebellion_war", "escalation = 80", "type = te_rebel_suppression", "primary_demand = yes"):
            self.assertIn(line, create)
        self.assertNotIn("mirrored_wargoal =", GOALS)
        self.assertIn("te_reb_war_lost", GOALS)

    def test_every_end_forgets_the_war(self):
        for name in ("te_reb_war_month", "te_reb_war_ends", "te_reb_join_again", "te_reb_close"):
            self.assertIn("te_reb_forget_war = yes", _block(EFFECTS, name), name)
        self.assertIn("te_reb_join_again = yes", EVENTS)
        self.assertIn("trigger_event = { id = te_reb.14 days = 1 }", _block(EFFECTS, "te_reb_new_government"))
        self.assertEqual(EVENTS.count("te_reb_new_government = yes"), 2)

    def test_the_record_goes_before_the_states_do(self):
        body = _block(EFFECTS, "te_reb_break_away")
        self.assertLess(body.index("te_reb_clear = yes"), body.index("create_dynamic_country"))


class PanelTests(unittest.TestCase):
    def test_the_four_answers(self):
        for number, name in enumerate(("garrison", "sweeps", "villages", "reform")):
            self.assertIn(f"te_reb_set_answer = {{ N = {number} }}", _block(SGUIS, f"te_reb_answer_{name}_sgui"))
            self.assertIn(f"GetScriptedGui('te_reb_answer_{name}_sgui')", WIDGET)
        self.assertEqual(SGUIS.count("ai_is_valid = { always = no }"), len(_names(SGUIS)))


class TextTests(unittest.TestCase):
    def test_reads_no_people(self):
        """The text names a place and a cause, never whose people the rebels are."""
        for key, text in TEXT.items():
            self.assertNotRegex(text, r"GetCulture|GetReligion|GetAdjective\b", key)

    def test_figures(self):
        def number(name):
            return float(re.search(rf"^{name} = \{{?\s*(?:value = )?(-?[\d.]+)", VALUES, re.M)[1])

        answer = _block(VALUES, "te_reb_s_answer")
        for key, figure in (("garrison", "-10"), ("sweeps", "-30"), ("villages", "-40"), ("reform", "-5")):
            self.assertIn(f"value = {figure}\n", answer)
            self.assertRegex(TEXT[f"te_reb_answer_{key}_tt"], rf"#G {figure[1:]}#!")
        self.assertIn("country_legitimacy_base_add = -0.15", _block(MODIFIERS, "te_reb_weary_modifier"))
        for key in ("te_reb_weary_tt", "concept_te_reb_weariness_desc"):
            self.assertIn("by 0.15", TEXT[key])
        for step, key in (("1.2", "sweeps"), ("0.5", "villages"), ("1.5", "reform")):
            self.assertIn(f"add = {'-' if key == 'reform' else ''}{step}", _block(VALUES, "te_reb_bitter_step"))
            self.assertIn(f"{step}#!", TEXT[f"te_reb_answer_{key}_tt"])
        # an event's own figures: "X rises by N" is the change_variable beside it
        words = {"te_reb_strength": "strength", "te_reb_bitter": "bitterness", "te_reb_weary": "weariness"}
        for key, body in re.findall(r"text = (te_reb\.[\w.]+_tt)\n(.*?)\n\t\t\}", EVENTS, re.S):
            for var, change in re.findall(r"change_variable = \{ name = (\w+) add = (-?\d+) \}", body):
                verb = "falls" if change.startswith("-") else "rises"
                self.assertRegex(TEXT[key], rf"\[concept_te_reb_{words[var]}\] {verb} by #[GR] {change.lstrip('-')}#!",
                                 f"{key}: {var} {change}")
        self.assertEqual(number("te_reb_start_from"), 35)


class GroundTests(unittest.TestCase):
    def test_table(self):
        text = (ROOT / "common/scripted_triggers/te_reb_ground_generated.txt").read_text(encoding="utf-8-sig")
        listed = re.findall(r"state_region = s:(STATE_\w+)", text)
        self.assertEqual(len(listed), len(set(listed)))
        self.assertTrue(set(listed) <= set(ground.land_regions()))
        tiers = {n: re.findall(r"s:(STATE_\w+)", _block(text, f"te_reb_ground_{n}")) for n, _, _ in ground.TIERS}
        self.assertEqual(ground.render(tiers), text)
        self.assertGreater(len(tiers["hard"]), 40)

    def test_score(self):
        terrains = {1: "mountain", 2: "plains", 3: "ocean"}
        self.assertEqual(ground.score([1, 2, 3], terrains), 0.5)
        self.assertEqual(ground.tiers({"STATE_A": [1], "STATE_B": [2]}, terrains),
                         {"hard": ["STATE_A"], "rough": [], "broken": []})


if __name__ == "__main__":
    unittest.main()
