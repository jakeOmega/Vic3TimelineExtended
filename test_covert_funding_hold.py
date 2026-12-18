"""Covert funding: a raise is paid for at least covert_funding_hold_days (PR #2405's review, 2026-12-04).

The monthly pulse reads every service's funding on the 1st (each operation's detection, the target's own funding
counter included, our stealth, the Tradecraft hold, the networks' decay), while upkeep follows the level within a
few days through the entry's scaling modifier. Without a hold, a service could sit at level 1, step to 5 on the 30th
and back on the 2nd, and carry level 5 through every roll for a few days' upkeep. So each raise stamps its level
with the day (iw_funding_raised_<N>), and upkeep is charged at the current level or the highest one raised to within
the hold, whichever is higher (covert_funding_charged_level). A cut long after the last raise lowers upkeep at once.

The stepper's effects, the AI branch's record and the script values run here: the values through
test_covert_detection_counter's evaluator, the effects through a small runner below (set_variable with days,
remove_variable, change_variable, clamp_variable, if / else_if / else, scripted effect calls), day by day.

Run: python3 -m pytest test_covert_funding_hold.py -q
"""

import re
import unittest
from pathlib import Path

from test_covert_detection_counter import EFFECTS, VALUES, Country, Evaluator, NotModeled, code, parse
from test_covert_op_registry import _loc, _top_level_block

ROOT = Path(__file__).resolve().parent
JE = ROOT / "common/journal_entries/je_covert_warfare.txt"
WIDGET = ROOT / "gui/journal_entry_widgets/covert_operations_widget.gui"
HOLD = 30

# Effects the runner skips: the refresh re-stages detection, which the hold does not read.
STUBS = {"covert_refresh_funding_state"}


def effect_defs(path=EFFECTS):
    """name -> body for each top-level scripted effect (a later definition of a name wins, as in the engine)."""
    return {n.key: n.children for n in parse(code(path)) if n.children is not None}


class Runner:
    """Runs scripted effects on a Country. Timed variables expire at the start of the day they run out."""

    def __init__(self, ev=None, path=EFFECTS):
        self.ev = ev or Evaluator()
        self.defs = effect_defs(path)
        self.day = 0

    def at(self, c, day):
        self.day = day
        c.values["game_date"] = float(day)
        for name, expiry in list(getattr(c, "timers", {}).items()):
            if expiry <= day:
                c.vars.pop(name, None)
                del c.timers[name]

    def call(self, name, c):
        self.run(self.defs[name], c)

    def operand(self, tok, c):
        if tok == "game_date":
            return float(self.day)
        return self.ev.operand_token(tok, c)

    def holds(self, nodes, c):
        for n in nodes:
            if n.key == "has_variable":
                ok = n.value in c.vars
            elif n.key == "has_variable_list":
                ok = n.value in getattr(c, "lists", {})        # a service holds no agent networks
            elif n.key == "NOT":
                ok = not self.holds(n.children, c)
            elif n.op in Evaluator.OPS and n.children is None:
                ok = Evaluator.OPS[n.op](self.operand(n.key, c), self.operand(n.value, c))
            else:
                raise NotModeled(repr(n))
            if not ok:
                return False
        return True

    def run(self, nodes, c):
        if not hasattr(c, "timers"):
            c.timers = {}
        chain_done = False
        for n in nodes:
            k = n.key
            if k in ("if", "else_if", "else"):
                if k == "if":
                    chain_done = False
                if chain_done:
                    continue
                if k == "else" or self.holds(n.child("limit").children, c):
                    self.run([x for x in n.children if x.key != "limit"], c)
                    chain_done = True
                continue
            chain_done = False
            if k == "custom_tooltip":
                continue
            if k == "hidden_effect":
                self.run(n.children, c)
            elif k == "set_variable":
                if n.children is None:
                    c.vars[n.value] = 1.0
                    continue
                name = n.child("name").value
                value = n.child("value")
                c.vars[name] = self.operand(value.value, c) if value is not None else 1.0
                days = n.child("days")
                if days is not None:
                    c.timers[name] = self.day + self.operand(days.value, c)
                else:
                    c.timers.pop(name, None)
            elif k == "remove_variable":
                c.vars.pop(n.value, None)
                c.timers.pop(n.value, None)
            elif k == "change_variable":
                name = n.child("name").value
                for op in n.children:
                    if op.key == "add":
                        c.vars[name] += self.operand(op.value, c)
                    elif op.key == "subtract":
                        c.vars[name] -= self.operand(op.value, c)
            elif k == "clamp_variable":
                name = n.child("name").value
                lo, hi = n.child("min"), n.child("max")
                if lo is not None:
                    c.vars[name] = max(c.vars[name], self.operand(lo.value, c))
                if hi is not None:
                    c.vars[name] = min(c.vars[name], self.operand(hi.value, c))
            elif n.value == "yes" and k in self.defs:
                if k not in STUBS:
                    self.call(k, c)
            else:
                raise NotModeled(repr(n))


def service(level=1, **stamps):
    """A country at a funding level; stamps as raised_<N>=day. Upkeep's other terms are 1: no operations, scale 1."""
    v = {"iw_funding_level": float(level)}
    for key, day in stamps.items():
        v["iw_funding_" + key] = float(day)
    c = Country(v, values={"covert_priority_cost_units": 0.0, "covert_operations_cost_scale": 1.0, "game_date": 0.0})
    c.timers = {name: day + HOLD for name, day in v.items() if name.startswith("iw_funding_raised_")}
    return c


class Timeline:
    """Day by day: run the scheduled clicks, then read the day's upkeep (covert_operation_cost_mult, which is the level
    charged here)."""

    def __init__(self, ev=None, runner=None):
        self.ev = ev or Evaluator()
        self.runner = runner or Runner(self.ev)

    def run(self, c, clicks, days):
        charged = []
        for day in range(days):
            self.runner.at(c, day)
            for effect in clicks.get(day, ()):
                self.runner.call(effect, c)
            charged.append(self.ev.value("covert_operation_cost_mult", c))
        return charged


UP = "covert_effect_increase_funding"
DOWN = "covert_effect_decrease_funding"


class HoldTests(unittest.TestCase):
    def setUp(self):
        self.ev = Evaluator()
        self.timeline = Timeline(self.ev)

    def test_constant(self):
        self.assertEqual(self.ev.value("covert_funding_hold_days", Country()), HOLD)

    def test_the_toggle_saves_nothing(self):
        """Level 1, four steps up on the 30th, four down on the 2nd: the rolls on the 1st see level 5, and level 5 is
        paid for 30 days, as if it had been held through the month."""
        c = service(1)
        charged = self.timeline.run(c, {29: [UP] * 4, 31: [DOWN] * 4}, 90)
        self.assertEqual(c.vars["iw_funding_level"], 1)
        self.assertEqual(charged[:29], [1] * 29)
        self.assertEqual(charged[29:29 + HOLD], [5] * HOLD)
        self.assertEqual(charged[29 + HOLD:], [1] * (90 - 29 - HOLD))
        self.assertGreaterEqual(sum(1 for x in charged if x == 5), HOLD)

    def test_the_toggle_repeated_every_month_costs_as_much_as_holding(self):
        """Up on the 30th, down on the 2nd, every month for a year: upkeep is level 5's for all but the first days."""
        clicks = {}
        for month in range(12):
            clicks.setdefault(29 + 30 * month, []).extend([UP] * 4)
            clicks.setdefault(31 + 30 * month, []).extend([DOWN] * 4)
        charged = self.timeline.run(service(1), clicks, 360)
        self.assertEqual(charged[29:], [5] * (360 - 29))

    def test_a_cut_long_after_the_raise_lowers_upkeep_at_once(self):
        c = service(4)
        charged = self.timeline.run(c, {0: [UP], 100: [DOWN]}, 130)
        self.assertEqual(charged[0:HOLD], [5] * HOLD)
        self.assertEqual(charged[99], 5)
        self.assertEqual(charged[100:], [4] * 30)

    def test_a_cut_inside_the_hold_lowers_upkeep_when_it_ends(self):
        c = service(4)
        charged = self.timeline.run(c, {0: [UP], 10: [DOWN]}, 60)
        self.assertEqual(charged[:HOLD], [5] * HOLD)
        self.assertEqual(charged[HOLD:], [4] * (60 - HOLD))

    def test_a_second_raise_restarts_the_clock_at_the_higher_level(self):
        c = service(2)
        charged = self.timeline.run(c, {0: [UP], 10: [UP], 11: [DOWN] * 3}, 70)
        self.assertEqual(charged[:10], [3] * 10)
        self.assertEqual(charged[10:10 + HOLD], [4] * HOLD)
        self.assertEqual(charged[10 + HOLD:], [1] * (70 - 10 - HOLD))

    def test_a_cut_then_a_raise_to_a_lower_level(self):
        """5 raised on day 0, cut to 1, raised to 3 on day 20 and cut again: 5 until day 30, then 3 until day 50."""
        c = service(4)
        charged = self.timeline.run(c, {0: [UP], 1: [DOWN] * 4, 20: [UP] * 2, 21: [DOWN] * 2}, 80)
        self.assertEqual(charged[:HOLD], [5] * HOLD)
        self.assertEqual(charged[HOLD:20 + HOLD], [3] * 20)
        self.assertEqual(charged[20 + HOLD:], [1] * (80 - 20 - HOLD))

    def test_a_save_from_before_the_hold_pays_its_level(self):
        for level in range(6):
            c = service(level)
            self.assertEqual(self.ev.value("covert_funding_held_level", c), 0)
            self.assertEqual(self.ev.value("covert_funding_charged_level", c), level)
            self.assertEqual(self.ev.value("covert_operation_cost_mult", c), level)
        # No funding variable at all (an entry that never opened): nothing charged.
        bare = Country(values={"covert_priority_cost_units": 0.0, "covert_operations_cost_scale": 1.0,
                               "game_date": 0.0})
        self.assertEqual(self.ev.value("covert_operation_cost_mult", bare), 0)

    def test_a_stamp_whose_timer_was_lost_still_runs_out(self):
        """The rule reads the stamp's date, not the engine's timer (a revolution's winner may inherit it without)."""
        c = service(1, raised_5=0)
        c.timers = {}
        runner = Runner(self.ev)
        for day, expect in ((0, 5), (29, 5), (30, 1), (400, 1)):
            runner.at(c, day)
            self.assertEqual(self.ev.value("covert_funding_charged_level", c), expect, day)

    def test_the_rule_off_clears_the_hold(self):
        c = service(0, raised_5=0, raised_3=0)
        runner = Runner(self.ev)
        runner.at(c, 5)
        self.assertEqual(self.ev.value("covert_funding_charged_level", c), 5)
        runner.call("covert_stop_for_rule", c)
        self.assertEqual(self.ev.value("covert_funding_charged_level", c), 0)
        stop = _top_level_block(code(EFFECTS) + "\n", "covert_stop_for_rule = {")
        self.assertIn("remove_variable = iw_funding_raised_1", stop)


class AiBranchTests(unittest.TestCase):
    """The AI's monthly branch raises funding through set_variable; its raise is stamped once, after the early
    unlock's cap, so a level the cap takes back is not."""

    def setUp(self):
        self.ev = Evaluator()
        self.runner = Runner(self.ev)
        self.pulse = code(JE)

    def test_the_branch_stages_first_and_records_after_the_cap(self):
        ai = self.pulse.index("is_player = no")
        first = self.pulse[ai:].split("covert_funding_stage_raise = yes")[0]
        # Nothing but the limit's close lies between the AI test and the stage.
        self.assertNotIn("iw_funding_level", first)
        cap = self.pulse.index("set_variable = { name = iw_funding_level value = covert_agency_funding_cap }")
        record = self.pulse.index("covert_funding_record_if_raised = yes")
        self.assertLess(ai, cap)
        self.assertLess(cap, record)
        self.assertEqual(self.pulse.count("covert_funding_record_if_raised = yes"), 1)

    def run_branch(self, before, ai_sets, cap=None):
        c = service(before)
        self.runner.at(c, 0)
        self.runner.call("covert_funding_stage_raise", c)
        c.vars["iw_funding_level"] = float(ai_sets)
        if cap is not None and c.vars["iw_funding_level"] > cap:
            c.vars["iw_funding_level"] = float(cap)
        self.runner.call("covert_funding_record_if_raised", c)
        self.assertNotIn("iw_funding_level_before", c.vars)
        return c

    def test_an_ai_raise_is_stamped(self):
        c = self.run_branch(1, 5)
        self.assertEqual(self.ev.value("covert_funding_held_level", c), 5)

    def test_an_ai_cut_or_a_level_held_is_not(self):
        for before, after in ((5, 3), (3, 3), (1, 0)):
            c = self.run_branch(before, after)
            self.assertEqual(self.ev.value("covert_funding_held_level", c), 0, (before, after))

    def test_a_raise_the_cap_takes_back_is_not(self):
        c = self.run_branch(2, 3, cap=2)
        self.assertEqual(self.ev.value("covert_funding_held_level", c), 0)


class WritersTests(unittest.TestCase):
    """Every write that can raise iw_funding_level is on the rule: the increase stepper, the AI's branch (staged and
    recorded) or a debug tool. A new raising writer fails here until it stages and records."""

    def test_every_raising_writer_is_known(self):
        writers = []
        for path in sorted((ROOT / "common").rglob("*.txt")):
            text = code(path)
            for m in re.finditer(r"(set_variable|change_variable) = \{ name = iw_funding_level (value|add) = (\S+)",
                                 text):
                writers.append((path.relative_to(ROOT).as_posix(), m.group(1), m.group(3)))
        raising = [w for w in writers if w[2] not in ("0", "covert_agency_funding_cap")]
        allowed_files = {
            "common/journal_entries/je_covert_warfare.txt",       # the AI's branch: staged and recorded
            "common/scripted_effects/covert_warfare_effects.txt",  # the increase stepper
            "common/scripted_effects/te_debug_covert_effects.txt",  # console tools
        }
        self.assertTrue(raising)
        for w in raising:
            self.assertIn(w[0], allowed_files, w)
        effects = [w for w in raising if w[0].endswith("covert_warfare_effects.txt")]
        increase = _top_level_block(code(EFFECTS) + "\n", "covert_effect_increase_funding = {")
        self.assertEqual(len(effects), 2, effects)  # the stepper's first set and its change
        self.assertIn("change_variable = { name = iw_funding_level add = 1 }", increase)
        self.assertIn("set_variable = { name = iw_funding_level value = 1 }", increase)
        self.assertLess(increase.index("covert_funding_stage_raise = yes"),
                        increase.index("set_variable = { name = iw_funding_level"))
        self.assertGreater(increase.index("covert_funding_record_if_raised = yes"),
                           increase.index("clamp_variable = { name = iw_funding_level"))
        decrease = _top_level_block(code(EFFECTS) + "\n", "covert_effect_decrease_funding = {")
        self.assertNotIn("covert_funding_record", decrease)

    def test_stamps_are_timed_by_the_named_hold(self):
        record = _top_level_block(code(EFFECTS) + "\n", "covert_funding_record_raise = {")
        for n in range(1, 6):
            self.assertIn(f"set_variable = {{ name = iw_funding_raised_{n} value = game_date "
                          f"days = covert_funding_hold_days }}", record, n)
            self.assertIn(f"remove_variable = iw_funding_raised_{n}", record, n)
        # A bare number: set_variable's days takes a literal or a bare named value.
        self.assertRegex(code(VALUES), r"(?m)^covert_funding_hold_days = \d+\s*$")


class PreviewTests(unittest.TestCase):
    """What the steppers and the launch summary say the upkeep will be."""

    def setUp(self):
        self.ev = Evaluator()
        self.runner = Runner(self.ev)

    def at(self, c, day):
        self.runner.at(c, day)
        return c

    def test_the_step_down_preview_keeps_the_held_level(self):
        c = self.at(service(5, raised_5=0), 10)
        self.assertEqual(self.ev.value("covert_funding_charged_at_next_down", c), 5)
        self.assertEqual(self.ev.value("covert_operation_cost_at_next_down", c), 5)
        self.assertEqual(self.ev.value("covert_funding_hold_days_left", c), HOLD - 10)
        self.at(c, HOLD)
        self.assertEqual(self.ev.value("covert_operation_cost_at_next_down", c), 4)
        self.assertEqual(self.ev.value("covert_funding_hold_days_left", c), 0)

    def test_the_step_up_preview(self):
        c = self.at(service(2), 0)
        self.assertEqual(self.ev.value("covert_operation_cost_at_next_up", c), 3)
        c = self.at(service(2, raised_5=0), 3)
        self.assertEqual(self.ev.value("covert_operation_cost_at_next_up", c), 5)

    def test_days_left_reads_the_held_levels_stamp(self):
        c = self.at(service(1, raised_5=0, raised_3=20), 25)
        self.assertEqual(self.ev.value("covert_funding_held_level", c), 5)
        self.assertEqual(self.ev.value("covert_funding_hold_days_left", c), 5)
        self.at(c, 31)
        self.assertEqual(self.ev.value("covert_funding_held_level", c), 3)
        self.assertEqual(self.ev.value("covert_funding_hold_days_left", c), 19)

    def test_launch_summary_upkeep_at_the_charged_level(self):
        c = self.at(service(1, raised_4=0), 1)
        self.assertEqual(self.ev.value("covert_launch_added_upkeep", c), 4)


class DisplayTests(unittest.TestCase):
    def setUp(self):
        self.loc = _loc()

    def test_increase_hover_states_the_rule(self):
        tt = self.loc["iw_increase_funding_effect_tt"]
        self.assertIn("ScriptValue('covert_funding_hold_days')", tt)

    def test_decrease_hover_names_the_held_level_and_the_days_left(self):
        self.assertIn("GetCustom('covert_funding_hold_line')", self.loc["iw_decrease_funding_effect_tt"])
        line = self.loc["iw_funding_hold_after_cut"]
        for value in ("covert_funding_held_level", "covert_funding_hold_days_left", "covert_funding_hold_days"):
            self.assertIn(f"ScriptValue('{value}')", line, value)
        custom = (ROOT / "common/customizable_localization/covert_warfare_custom_loc.txt").read_text(encoding="utf-8-sig")
        block = custom[custom.index("covert_funding_hold_line = {"):]
        block = block[:block.index("\n}\n")]
        self.assertIn("covert_funding_held_level > covert_funding_next_level_down", block)
        self.assertIn("localization_key = iw_funding_hold_after_cut", block)
        self.assertIn("localization_key = iw_funding_hold_none", block)

    def test_funding_row_shows_the_level_charged_when_it_differs(self):
        widget = WIDGET.read_text(encoding="utf-8-sig")
        section = widget[widget.index("type te_covert_sec_funding"):]
        section = section[:section.index("covert_subheader")]
        self.assertIn('text = "je_iw_funding_hold"', section)
        self.assertIn("ScriptValue('covert_funding_charged_level')", section)
        line = self.loc["je_iw_funding_hold"]
        for value in ("covert_funding_held_level", "covert_funding_hold_days_left"):
            self.assertIn(f"ScriptValue('{value}')", line, value)


if __name__ == "__main__":
    unittest.main()
