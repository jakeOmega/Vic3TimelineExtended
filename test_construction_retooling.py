"""Evaluate the real retooling hook against AI and human buildings, per rule setting.

Engine inputs are stubbed; expectations come from the rule's gameplay contract.
Since 2026-12-08 the engine puts no retooling on a building: the mod's hook
(`te_on_production_method_changed_retooling`) decides, and applies
`te_pm_retooling` itself. This checks the setting, the owner scope, old saves,
the exemptions (a building with no level, a switch script made, the window after
the rule changes, a game that has not started, the Transport principle swap on a
railway) and that the cost is applied once, without needing a Victoria 3 install.
"""
import itertools
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
AI_ONLY = "free_market_construction_no_ai_retooling"
GLOBAL_WAIVERS = {
    "free_market_construction_no_retooling",
    "free_market_construction_no_maintenance",
}
COST = "te_pm_retooling"
ENGINE_COPY = "pm_retooling"


def load(path):
    parser = ParadoxFileParser()
    parsed, remaining = parser.parse_object(
        parser.tokenize("{" + (ROOT / path).read_text(encoding="utf-8-sig") + "}")
    )
    assert not remaining
    return parsed


def entries(block):
    for item in block if isinstance(block, list) else [block]:
        for key, (op, value) in item.items():
            yield key, op, value


def kv(block):
    """A block's entries as a dict, for one whose keys are distinct."""
    return {key: value for key, _, value in entries(block)}


class RetoolingScript:
    """Runs the hook's effect and the triggers and effects it calls, on a stub building."""

    def __init__(self, rule, world_globals):
        self.rule = rule
        self.globals = set(world_globals)
        self.scheduled = []
        self.triggers = load("common/scripted_triggers/te_construction_market_triggers.txt")
        self.effects = load("common/scripted_effects/extra_effects.txt")
        self.hook = load("common/on_actions/te_construction_market_on_actions.txt")[
            "te_on_production_method_changed_retooling"][1]["effect"][1]

    def condition(self, block, scope):
        return all(self.one_condition(key, op, value, scope)
                   for key, op, value in entries(block))

    def one_condition(self, key, op, value, scope):
        if key == "OR":
            return any(self.one_condition(k, o, v, scope) for k, o, v in entries(value))
        if key == "AND":
            return self.condition(value, scope)
        if key == "NOT":
            return not self.condition(value, scope)
        if key in ("owner", "state"):
            return self.condition(value, scope[key])
        if key == "has_game_rule":
            return value == self.rule
        if key == "has_modifier":
            return value in scope["modifiers"]
        if key == "is_ai":
            return scope["is_ai"] == (value == "yes")
        if key == "is_building_type":
            return scope["type"] == value
        if key == "has_variable":
            return value in scope["variables"]
        if key == "has_global_variable":
            return value in self.globals
        if key == "level":
            level, number = scope["level"], int(value)
            return {"=": level == number, ">": level > number}[op]
        if key in self.triggers:
            return self.condition(self.triggers[key][1], scope) == (value == "yes")
        raise AssertionError(f"Unhandled trigger: {key} {op} {value}")

    def apply(self, scope, block=None):
        for key, _, value in entries(self.hook if block is None else block):
            if key == "if":
                if self.condition(value["limit"][1], scope):
                    self.apply(scope, {k: v for k, v in value.items() if k != "limit"})
            elif key == "remove_modifier":
                scope["modifiers"].discard(value)
            elif key == "add_modifier":
                scope["modifiers"].add(kv(value)["name"])
            elif key == "te_apply_pm_retooling":
                self.apply(scope, self.effects["te_apply_pm_retooling"][1])
            elif key == "te_railway_note_train_method":
                pass                                  # the marker is part of the stub state
            elif key == "trigger_event":
                self.scheduled.append(kv(value))
            else:
                raise AssertionError(f"Unhandled effect: {key}")


def building(ai=False, railway=False, marker=False, level=3, retooling=False, script_state=False,
             script_owner=False):
    return {
        "owner": {"is_ai": ai, "variables": {"te_script_pm_switch"} if script_owner else set()},
        "state": {"variables": ({"te_rail_retool_waive"} if marker else set())
                  | ({"te_script_pm_switch"} if script_state else set())},
        "type": "building_railway" if railway else "building_steel_mill",
        "level": level,
        "modifiers": {"normal_maintenance"} | ({COST} if retooling else set()),
    }


def world(started=True, window=False):
    return ({"te_pm_retool_family"} if started else set()) | ({"te_pm_retooling_rule_window"} if window else set())


class ConstructionRetoolingTests(unittest.TestCase):
    def test_rule_owner_and_exemptions(self):
        rules = [None, "free_market_construction_enabled", AI_ONLY,
                 *sorted(GLOBAL_WAIVERS), "free_market_construction_disabled"]
        flags = ("ai", "railway", "marker", "zero", "script_state", "script_owner", "window", "started",
                 "retooling")
        for rule in rules:
            for combo in itertools.product((False, True), repeat=len(flags)):
                f = dict(zip(flags, combo))
                with self.subTest(rule=rule, **f):
                    script = RetoolingScript(rule, world(f["started"], f["window"]))
                    scope = building(f["ai"], f["railway"], f["marker"], 0 if f["zero"] else 3, f["retooling"],
                                     f["script_state"], f["script_owner"])
                    waived = (rule in GLOBAL_WAIVERS or (rule == AI_ONLY and f["ai"])
                              or (f["railway"] and f["marker"]))
                    charged = (f["started"] and not f["zero"] and not waived and not f["window"]
                               and not f["script_state"] and not f["script_owner"])
                    script.apply(scope)
                    # Charged now, or still there from an earlier switch: a change that is not charged
                    # leaves what the building already pays alone.
                    self.assertEqual(COST in scope["modifiers"], charged or f["retooling"])
                    self.assertNotIn(ENGINE_COPY, scope["modifiers"])
                    self.assertIn("normal_maintenance", scope["modifiers"])

    def test_the_default_charges_nothing(self):
        rule = load("common/game_rules/extra_game_rules.txt")["free_market_construction_rule"][1]["default"][1]
        for ai in (False, True):
            scope = building(ai)
            RetoolingScript(rule, world()).apply(scope)
            self.assertNotIn(COST, scope["modifiers"])

    def test_owner_control_is_read_at_each_change(self):
        script = RetoolingScript(AI_ONLY, world())
        scope = building(True)
        script.apply(scope)
        self.assertNotIn(COST, scope["modifiers"])
        # Taking control does not put back a cost nobody charged; the next change pays.
        scope["owner"]["is_ai"] = False
        script.apply(scope)
        self.assertIn(COST, scope["modifiers"])
        # Relinquishing control changes the next decision only: what the building already
        # pays is not taken off, and a change then charges nothing more.
        scope["owner"]["is_ai"] = True
        script.apply(scope)
        self.assertIn(COST, scope["modifiers"])

    def test_the_engine_copy_an_old_save_holds_is_taken_off(self):
        for rule in (None, *GLOBAL_WAIVERS):
            scope = building()
            scope["modifiers"].add(ENGINE_COPY)
            RetoolingScript(rule, world()).apply(scope)
            self.assertNotIn(ENGINE_COPY, scope["modifiers"])

    def test_a_second_change_renews_the_cost_instead_of_stacking(self):
        effect = load("common/scripted_effects/extra_effects.txt")["te_apply_pm_retooling"][1]
        keys = [k for k, _, _ in entries(effect)]
        self.assertEqual(keys, ["if", "add_modifier"])                # off first, then on
        guard = kv(effect)["if"]
        self.assertEqual(kv(guard["limit"][1]), {"has_modifier": COST})
        self.assertEqual(guard["remove_modifier"][1], COST)
        add = kv(kv(effect)["add_modifier"])
        # Five years, decaying, as the engine's own was; econ_sim_data.py reads the days from here.
        self.assertEqual((add["name"], add["days"], add["is_decaying"]), (COST, "1820", "yes"))
        self.assertEqual(int(add["days"]), 260 * 7)

    def test_the_self_check_is_scheduled_until_each_fact_is_read(self):
        # Hook scheduling: a day later, only while a fact is unread (the globals end it).
        for read, expect in ((set(), 1), ({"te_pm_retool_check_engine"}, 1),
                             ({"te_pm_retool_check_engine", "te_pm_retool_check_cost"}, 0)):
            script = RetoolingScript(None, world() | read)
            script.apply(building())
            self.assertEqual(len(script.scheduled), expect, read)
            for item in script.scheduled:
                self.assertEqual((item["id"], item["days"]),
                                 ("te_construction_market_building_events.3", "1"))
        # Under a setting that charges nothing the cost fact is never expected: once the
        # engine's is read, scheduling stops.
        script = RetoolingScript("free_market_construction_no_retooling",
                                 world() | {"te_pm_retool_check_engine"})
        script.apply(building())
        self.assertEqual(script.scheduled, [])

    def test_ai_setting_keeps_enabled_production_method_flags(self):
        rule = load("common/game_rules/extra_game_rules.txt")["free_market_construction_rule"][1]
        def flags(setting):
            return {v for k, _, v in entries(rule[setting][1]) if k == "flag"}
        # The default is the market without retooling costs (owner, 2026-12-08). Only the
        # default's name is pinned here; what the script does with each setting, and with
        # no flag at all (a save from before the rule), is the rules list above.
        self.assertEqual(rule["default"][1], "free_market_construction_no_retooling")
        self.assertEqual(flags(AI_ONLY) - {AI_ONLY},
                         flags("free_market_construction_enabled") - {"free_market_construction_enabled"})
        self.assertEqual(flags("free_market_construction_no_retooling")
                         - {"free_market_construction_no_retooling"},
                         flags("free_market_construction_enabled") - {"free_market_construction_enabled"})
        loc = (ROOT / "localization/english/te_game_rules_l_english.yml").read_text(encoding="utf-8-sig")
        for suffix in ("", "_desc"):
            self.assertIn(f" setting_{AI_ONLY}{suffix}:0 ", loc)


if __name__ == "__main__":
    unittest.main()
