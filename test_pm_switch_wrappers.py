"""The retooling cost is the mod's own, so every switch script makes must say so (2026-12-08).

The engine puts no retooling on a building any more (`NEconomy.RETOOLING_WEEKS = 0`, an empty
`pm_retooling`); `on_production_method_changed` charges `te_pm_retooling` itself. That hook fires for every
change, and the engine charged only the ones a player or the AI chose, so a switch script makes has to mark its
scope for the hook to leave alone (`te_activate_production_method`, `te_mark_script_pm_switch`). This holds
the structure: no raw `activate_production_method`, a mark ahead of every `create_building` that sets methods,
the define, the two modifiers and their loc, and the retired sweep staying retired. What the hook decides is
`test_construction_retooling.py`.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WRAPPERS = "common/scripted_effects/te_pm_retooling_effects.txt"


def source_files():
    for folder in ("common", "events"):
        for path in sorted((ROOT / folder).rglob("*.txt")):
            yield path.relative_to(ROOT).as_posix(), path.read_text(encoding="utf-8-sig")


def code(text):
    """The text with each line's comment cut off."""
    return "\n".join(line.split("#", 1)[0] for line in text.split("\n"))


def block(text, name):
    m = re.search(rf"(?ms)^{re.escape(name)} = \{{[ \t]*\n(.*?)^\}}", text)
    assert m, name
    return m.group(1)


def vanilla_loc(key):
    data = json.loads((ROOT / "vanilla_parsed/localization_english.json").read_text(encoding="utf-8"))
    stack = [data]
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            if key in item and isinstance(item[key], str):
                return item[key]
            stack.extend(item.values())
    raise AssertionError(key)


class SwitchWrapperTests(unittest.TestCase):
    def test_no_raw_activate_production_method(self):
        raw = [f"{path}:{n}" for path, text in source_files() if path != WRAPPERS
               for n, line in enumerate(code(text).split("\n"), 1)
               if re.match(r"\s*activate_production_method\s*=", line)]
        self.assertEqual(raw, [], "a switch script makes goes through te_activate_production_method")

    def test_the_wrapper_marks_before_it_switches(self):
        text = code((ROOT / WRAPPERS).read_text(encoding="utf-8-sig"))
        body = block(text, "te_activate_production_method")
        self.assertLess(body.index("te_mark_script_pm_switch = yes"), body.index("activate_production_method = {"))
        self.assertIn("building_type = $BUILDING$", body)
        self.assertIn("production_method = $PM$", body)
        mark = block(text, "te_mark_script_pm_switch")
        self.assertRegex(mark, r"set_variable = \{ name = te_script_pm_switch days = 2 \}")

    def test_the_wrapper_leaves_a_method_already_running_alone(self):
        """Activating a method a building already runs adds a second copy of it (2026-12-25)."""
        text = code((ROOT / WRAPPERS).read_text(encoding="utf-8-sig"))
        body = " ".join(block(text, "te_activate_production_method").split())
        self.assertTrue(body.startswith(
            "if = { limit = { NOT = { any_scope_building = { is_building_type = $BUILDING$"
            " has_active_production_method = $PM$ } } } te_mark_script_pm_switch = yes activate_production_method = {"),
            body)

    def test_a_building_made_with_methods_is_marked_first(self):
        found = 0
        for path, text in source_files():
            lines = code(text).split("\n")
            for n, line in enumerate(lines):
                if "activate_production_methods" in line:
                    found += 1
                    ahead = "\n".join(lines[max(0, n - 8):n])
                    self.assertIn("te_mark_script_pm_switch = yes", ahead, f"{path}:{n + 1}")
        self.assertGreaterEqual(found, 3)

    def test_the_charge_reads_the_marker_in_the_state_and_the_owner(self):
        triggers = code((ROOT / "common/scripted_triggers/te_construction_market_triggers.txt")
                        .read_text(encoding="utf-8-sig"))
        self.assertIn("te_building_pm_switch_chosen = yes", block(triggers, "te_building_retooling_charged"))
        body = block(triggers, "te_building_pm_switch_chosen")
        self.assertIn("NOT = { state = { has_variable = te_script_pm_switch } }", body)
        self.assertIn("NOT = { owner = { has_variable = te_script_pm_switch } }", body)

    def test_the_rule_window_outlasts_the_weekly_tick(self):
        text = code((ROOT / WRAPPERS).read_text(encoding="utf-8-sig"))
        days = int(re.search(r"name = te_pm_retooling_rule_window days = (\d+)", text).group(1))
        self.assertGreater(days, 7)                    # the engine moves buildings at its weekly tick
        follow = block(text, "te_pm_retooling_follow_rule")
        # The families follow the methods' flags: the market settings share them.
        self.assertEqual(re.findall(r"FAMILY = (\d)", follow), ["3", "2", "1"])
        events = (ROOT / "events/te_construction_market_pulse_events.txt").read_text(encoding="utf-8-sig")
        self.assertIn("te_pm_retooling_follow_rule = yes", code(events))
        start = (ROOT / "common/on_actions/te_construction_market_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertIn("te_pm_retooling_follow_rule = yes", code(start))


class EngineSideTests(unittest.TestCase):
    def test_the_engine_applies_no_retooling(self):
        defines = code((ROOT / "common/defines/extra_defines.txt").read_text(encoding="utf-8-sig"))
        self.assertRegex(defines, r"(?m)^\s*RETOOLING_WEEKS\s*=\s*0\s*$")

    def test_pm_retooling_is_empty_and_the_cost_is_its_own_modifier(self):
        text = code((ROOT / "common/static_modifiers/extra_modifiers.txt").read_text(encoding="utf-8-sig"))
        empty = block(text, "REPLACE:pm_retooling")
        self.assertEqual([line.strip() for line in empty.split("\n") if line.strip()],
                         ["icon = gfx/interface/icons/timed_modifier_icons/modifier_rifle_negative.dds"])
        cost = block(text, "te_pm_retooling")
        self.assertIn("goods_input_construction_mult = 10", cost)
        self.assertIn("modifier_rifle_negative.dds", cost)

    def test_the_cost_reads_as_the_engines_did(self):
        # organize_loc files the pair with the concepts; read every file so a move stays harmless.
        loc = "\n".join(p.read_text(encoding="utf-8-sig") for p in sorted((ROOT / "localization/english").glob("*.yml")))
        for suffix in ("", "_desc"):
            m = re.search(rf'(?m)^ te_pm_retooling{suffix}:\d+ "(.*)"$', loc)
            self.assertIsNotNone(m, suffix)
            self.assertEqual(m.group(1), vanilla_loc(f"pm_retooling{suffix}"))

    def test_the_weekly_sweep_stays_retired(self):
        gone = ("te_pm_retooling_weekly_schedule", "te_remove_waived_pm_retooling",
                "te_on_building_retooling_cleanup")
        left = [f"{path}: {name}" for path, text in source_files() for name in gone if name in code(text)]
        self.assertEqual(left, [])
        minor = (ROOT / "events/minor_events.txt").read_text(encoding="utf-8-sig")
        stub = block(code(minor), "minor_events_timelineextended.100")
        # Present and empty, so a copy a save made earlier has an event to find and nothing to do.
        self.assertRegex(stub, r"immediate = \{\s*\}")


if __name__ == "__main__":
    unittest.main()
