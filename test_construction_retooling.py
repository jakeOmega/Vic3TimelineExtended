"""Evaluate the real retooling hook against AI and human buildings, per rule setting.

Engine inputs are stubbed; expectations come from the rule's gameplay contract.
Since 2026-12-08 the engine puts no retooling on a building: the mod's hook
(`te_on_production_method_changed_retooling`) decides, and applies
`te_pm_retooling` itself. This checks the setting, the owner scope, old saves,
the exemptions (a building with no level, a switch script made, the window after
the rule changes, a game that has not started, the Transport principle swap on a
railway) and that the cost is applied once, without needing a Victoria 3 install.

The two self-checks too: which changes arm them, that they wait on the owner country
(a building event queued with a delay never runs, read live 2026-12-08), and what
verdict each gives.
"""
import functools
import itertools
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
AI_ONLY = "free_market_construction_no_ai_retooling"
GLOBAL_WAIVERS = {
    "free_market_construction_no_retooling",
    "free_market_construction_no_maintenance",
    "free_market_construction_disabled",          # no construction to multiply there
}
COST = "te_pm_retooling"
ENGINE_COPY = "pm_retooling"
SAVED = "te_pm_retool_building"
ENGINE_EVENT = "te_construction_market_building_events.3"
COST_EVENT = "te_construction_market_building_events.4"
ENGINE_READ = "te_pm_retool_check_engine"
COST_READ = "te_pm_retool_check_cost"


@functools.lru_cache(maxsize=None)
def load(path):
    """A script file of the repository, parsed once: the model reads it, and changes nothing in it."""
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
    """Runs the hook, the self-check events and the triggers and effects they call, on a stub building."""

    def __init__(self, rule, world_globals):
        self.rule = rule
        self.globals = {name: True for name in world_globals}
        self.scheduled = []
        self.logs = []
        self.saved = {}
        self.triggers = load("common/scripted_triggers/te_construction_market_triggers.txt")
        self.effects = load("common/scripted_effects/extra_effects.txt")
        self.events = load("events/te_construction_market_building_events.txt")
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
        if key.startswith("global_var:"):
            return {">=": self.globals[key.split(":", 1)[1]] >= int(value)}[op]
        if key == "exists":
            return value.split(":", 1)[1] in self.saved
        if key == "level":
            level, number = scope["level"], int(value)
            return {"=": level == number, ">": level > number}[op]
        if key in self.triggers:
            return self.condition(self.triggers[key][1], scope) == (value == "yes")
        raise AssertionError(f"Unhandled trigger: {key} {op} {value}")

    def apply(self, scope, block=None):
        branch_taken = False
        for key, _, value in entries(self.hook if block is None else block):
            if key == "if":
                body = list(entries(value))
                limit = next(v for k, _, v in body if k == "limit")
                branch_taken = self.condition(limit, scope)
                if branch_taken:
                    self.apply(scope, [{k: (o, v)} for k, o, v in body if k != "limit"])
            elif key == "else":
                if not branch_taken:
                    self.apply(scope, value)
            elif key == "remove_modifier":
                scope["modifiers"].discard(value)
            elif key == "add_modifier":
                scope["modifiers"].add(kv(value)["name"])
            elif key == "set_global_variable":
                if isinstance(value, str):
                    self.globals[value] = True
                else:
                    self.globals[kv(value)["name"]] = int(kv(value)["value"])
            elif key == "change_global_variable":
                self.globals[kv(value)["name"]] += int(kv(value)["add"])
            elif key == "remove_global_variable":
                self.globals.pop(value)
            elif key == "debug_log":
                self.logs.append(value.strip('"'))
            elif key == "save_scope_as":
                self.saved[value] = scope
            elif key == "owner":
                self.apply(scope["owner"], value)
            elif key == "trigger_event":
                self.scheduled.append(dict(kv(value), scope=scope, saved=self.saved.get(SAVED)))
            elif key.startswith("scope:"):
                self.apply(self.saved[key.split(":", 1)[1]], value)
            elif key == "state":
                pass                                  # the marker is part of the stub state
            elif key in self.effects:
                self.apply(scope, self.effects[key][1])
            else:
                raise AssertionError(f"Unhandled effect: {key}")

    def change(self, scope):
        """One production-method change: the hook, in a fresh event chain of its own."""
        self.saved = {}
        self.apply(scope)

    def run_event(self, event_id, building_scope):
        """A queued check, a day later: the country's event with the building saved, or gone."""
        self.saved = {} if building_scope is None else {SAVED: building_scope}
        self.apply({}, kv(self.events[event_id][1])["immediate"])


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
        rules = [None, "free_market_construction_enabled", AI_ONLY, *sorted(GLOBAL_WAIVERS)]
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


ENABLED = "free_market_construction_enabled"


class RetoolingSelfCheckTests(unittest.TestCase):
    def armed(self, rule, scope, read=(), **world_flags):
        script = RetoolingScript(rule, world(**world_flags) | set(read))
        script.change(scope)
        return script.scheduled

    def test_a_charged_change_arms_both_checks_through_the_owner(self):
        scope = building()
        armed = self.armed(ENABLED, scope)
        self.assertEqual([(a["id"], a["days"]) for a in armed], [(ENGINE_EVENT, "1"), (COST_EVENT, "1")])
        for item in armed:
            self.assertIs(item["scope"], scope["owner"])      # a building event queued with a delay never runs
            self.assertIs(item["saved"], scope)

    def test_a_waived_setting_arms_the_engine_check_alone(self):
        for rule in GLOBAL_WAIVERS:
            with self.subTest(rule=rule):
                self.assertEqual([a["id"] for a in self.armed(rule, building())], [ENGINE_EVENT])
        self.assertEqual([a["id"] for a in self.armed(AI_ONLY, building(ai=True))], [ENGINE_EVENT])

    def test_a_change_nobody_chose_arms_nothing(self):
        # The engine never charged these, so reading one would say OK whatever the engine does.
        cases = {"no level": (building(level=0), {}), "script, state": (building(script_state=True), {}),
                 "script, country": (building(script_owner=True), {}),
                 "railway swap": (building(railway=True, marker=True), {}),
                 "rule window": (building(), {"window": True}), "not started": (building(), {"started": False})}
        for name, (scope, flags) in cases.items():
            for rule in (ENABLED, "free_market_construction_no_retooling"):
                with self.subTest(name=name, rule=rule):
                    self.assertEqual(self.armed(rule, scope, **flags), [])

    def test_a_verdict_ends_its_arming(self):
        self.assertEqual([a["id"] for a in self.armed(ENABLED, building(), {ENGINE_READ})], [COST_EVENT])
        self.assertEqual([a["id"] for a in self.armed(ENABLED, building(), {COST_READ})], [ENGINE_EVENT])
        self.assertEqual(self.armed(ENABLED, building(), {ENGINE_READ, COST_READ}), [])

    def test_the_engine_check_says_ok_only_after_ten_clean_reads(self):
        script = RetoolingScript(ENABLED, world())
        for _ in range(9):
            script.run_event(ENGINE_EVENT, building())
        self.assertEqual(script.logs, [])
        self.assertNotIn(ENGINE_READ, script.globals)
        script.run_event(ENGINE_EVENT, building())
        self.assertEqual(len(script.logs), 1)
        self.assertTrue(script.logs[0].startswith("TE_SELF_CHECK OK te_pm_retooling_engine_off"))
        script.run_event(ENGINE_EVENT, building())
        self.assertEqual(len(script.logs), 1)                  # one verdict a game

    def test_the_engine_check_is_broken_at_the_first_engine_copy(self):
        charged = building()
        charged["modifiers"].add(ENGINE_COPY)
        script = RetoolingScript(ENABLED, world())
        for _ in range(3):
            script.run_event(ENGINE_EVENT, building())
        script.run_event(ENGINE_EVENT, charged)
        script.run_event(ENGINE_EVENT, charged)
        self.assertEqual(len(script.logs), 1)
        self.assertTrue(script.logs[0].startswith("TE_SELF_CHECK BROKEN te_pm_retooling_engine_off"))
        self.assertIn(ENGINE_READ, script.globals)

    def test_the_cost_check_reads_the_building_it_was_given(self):
        for paying, word in ((True, "OK"), (False, "BROKEN")):
            with self.subTest(paying=paying):
                script = RetoolingScript(ENABLED, world())
                script.run_event(COST_EVENT, building(retooling=paying))
                script.run_event(COST_EVENT, building(retooling=not paying))
                self.assertEqual(len(script.logs), 1)
                self.assertTrue(script.logs[0].startswith(f"TE_SELF_CHECK {word} te_pm_retooling_cost"))

    def test_a_building_gone_by_the_next_day_uses_up_nothing(self):
        script = RetoolingScript(ENABLED, world())
        script.run_event(ENGINE_EVENT, None)
        script.run_event(COST_EVENT, None)
        self.assertEqual(script.logs, [])
        self.assertEqual(set(script.globals), world())

    def test_the_checks_are_hidden_country_events(self):
        events = load("events/te_construction_market_building_events.txt")
        for event_id in (ENGINE_EVENT, COST_EVENT):
            with self.subTest(event=event_id):
                body = kv(events[event_id][1])
                self.assertEqual((body["type"], body["hidden"]), ("country_event", "yes"))
                self.assertNotIn("trigger", body)


if __name__ == "__main__":
    unittest.main()
