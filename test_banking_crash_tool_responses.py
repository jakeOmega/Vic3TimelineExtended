"""The crash event's responses that are a dashboard tool switch that tool on (owner, 2026-12-18).

`minor_events_timelineextended.6` offers ten responses beside "let the losses fall". Until
2026-12-18 each put a year-long modifier on the country holding 1 to 4 intervention points,
beside the dashboard's own crisis tools, and the points it held priced Emergency Liquidity out
(docs/audits/banking_cycle_simulation.md F12). Now one budget is spent only on tools:

* five responses switch their dashboard tool on through its own `banking_effect_cb_*`
  where its gate holds (`apply_banking_crash_tool_response_effect`, or written out in the
  option for Open-Market Operations, which tries two tools, and Capital Controls), and fall back
  to the one-off year of before where it does not;
* none of the year-long modifiers holds a point (the owner's ruling on the decision card).

These tests hold the script to that, and the cycle simulator's port to the script.
"""
import importlib.util
import re
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
EVENTS = ROOT / "events/minor_events.txt"
TRIGGERS = ROOT / "common/scripted_triggers/banking_policy_triggers.txt"
MARKET_TRIGGERS = ROOT / "common/scripted_triggers/market_triggers.txt"
EFFECTS = ROOT / "common/scripted_effects/banking_policy_effects.txt"
MODIFIERS = ROOT / "common/static_modifiers/extra_modifiers.txt"
CYCLE_EFFECTS = ROOT / "common/scripted_effects/banking_cycle_effects.txt"

# response modifier -> the tools it switches on, in the order it tries them
EXPECTED = {
    "banking_crash_intervention_deposit_guarantee": ["cb_expand_deposit_guarantee"],
    "banking_crash_intervention_dev_bank_lending": ["cb_directed_credit_infrastructure"],
    "banking_crash_intervention_discount_window": ["cb_emergency_liquidity_program"],
    "banking_crash_intervention_open_market": ["cb_open_market_ops", "cb_emergency_liquidity_program"],
    "banking_crash_intervention_capital_controls": ["cb_capital_controls_outflow"],
}


def text(path):
    return re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))


def block(src, name):
    m = re.search(rf"^{re.escape(name)}\s*=\s*\{{", src, re.M)
    if not m:
        return None
    depth, i = 0, m.end() - 1
    for j in range(i, len(src)):
        depth += {"{": 1, "}": -1}.get(src[j], 0)
        if depth == 0:
            return src[i + 1:j]
    raise AssertionError(f"unbalanced {name}")


def options():
    """{option name: its text} of the origin crash event."""
    body = block(text(EVENTS), "minor_events_timelineextended.6")
    out, pos = {}, 0
    while True:
        m = re.search(r"\n\toption\s*=\s*\{", body[pos:])
        if not m:
            return out
        start = pos + m.end() - 1
        depth = 0
        for j in range(start, len(body)):
            depth += {"{": 1, "}": -1}.get(body[j], 0)
            if depth == 0:
                opt = body[start + 1:j]
                out[re.search(r"name\s*=\s*(\S+)", opt).group(1)] = opt
                pos = j
                break


def tools_switched_on(opt):
    """The tools an option switches on, in the order its branches try them."""
    tools = re.findall(r"banking_crash_tool_ready_(cb_\w+)\s*=\s*yes", opt)
    helper = re.search(r"apply_banking_crash_tool_response_effect\s*=\s*\{[^}]*TOOL\s*=\s*(cb_\w+)", opt)
    if helper:
        tools.append(helper.group(1))
    return tools


def intervention(opt):
    found = set(re.findall(r"banking_crash_intervention_\w+", opt))
    assert len(found) == 1, found
    return found.pop()


class ResponsesTest(unittest.TestCase):
    def test_the_five_tool_responses_and_their_tools(self):
        got = {}
        for opt in options().values():
            tools = tools_switched_on(opt)
            if tools:
                got[intervention(opt)] = tools
        self.assertEqual(got, EXPECTED)

    def test_every_tool_branch_calls_the_tools_own_switch_on(self):
        effects = text(EFFECTS)
        triggers = text(TRIGGERS)
        helper = block(text(CYCLE_EFFECTS), "apply_banking_crash_tool_response_effect")
        self.assertIn("banking_crash_tool_ready_$TOOL$ = yes", helper)
        self.assertIn("banking_effect_$TOOL$ = yes", helper)
        for name, opt in options().items():
            for tool in tools_switched_on(opt):
                with self.subTest(option=name, tool=tool):
                    self.assertIsNotNone(block(effects, f"banking_effect_{tool}"))
                    self.assertIsNotNone(block(triggers, f"banking_crash_tool_ready_{tool}"))
                    if "apply_banking_crash_tool_response_effect" not in opt:
                        self.assertIn(f"banking_effect_{tool} = yes", opt)

    def test_the_already_on_trigger_names_the_tools_modifier(self):
        market = text(MARKET_TRIGGERS)
        effects = text(EFFECTS)
        for name, opt in options().items():
            m = re.search(r"ACTIVE\s*=\s*(\w+)", opt)
            if not m:
                continue
            tool = re.search(r"TOOL\s*=\s*(cb_\w+)", opt).group(1)
            switch_on = block(effects, f"banking_effect_{tool}")
            modifier = re.search(r"add_modifier\s*=\s*\{\s*name\s*=\s*(\w+)", switch_on).group(1)
            line = re.search(rf"^{m.group(1)}\s*=\s*\{{([^\n]*)\}}", market, re.M)
            with self.subTest(option=name):
                self.assertIsNotNone(line, m.group(1))
                self.assertIn(f"has_modifier = {modifier}", line.group(1))

    def test_a_ready_trigger_asks_the_tool_is_off_and_its_gate(self):
        triggers = text(TRIGGERS)
        for tool in {t for tools in EXPECTED.values() for t in tools}:
            body = block(triggers, f"banking_crash_tool_ready_{tool}")
            with self.subTest(tool=tool):
                self.assertIn("banking_is_market_economy = yes", body)
                self.assertRegex(body, r"banking_tool_\w+_active = no")
                if tool != "cb_emergency_liquidity_program":
                    self.assertIn(f"banking_possible_{tool} = yes", body)

    def test_emergency_liquiditys_ready_trigger_restates_its_gate_but_the_phase(self):
        # The one gate that reads the phase, so it is written out: the crash's tier lands only when
        # the option runs. Every other line of the button's gate must be here.
        triggers = text(TRIGGERS)
        gate = block(triggers, "banking_possible_cb_emergency_liquidity_program")
        ready = block(triggers, "banking_crash_tool_ready_cb_emergency_liquidity_program")
        self.assertIn("te_banking_cycle_started_tt = yes", ready)
        for line in ("banking_tool_not_pending = { MODIFIER = banking_emergency_liquidity_program }",
                     "modifier:country_can_use_emergency_liquidity_bool = yes"):
            self.assertIn(line, gate)
            self.assertIn(line, ready)
        points = re.search(r"banking_points_free >= (\d+)", gate).group(1)
        self.assertIn(f"banking_points_free >= {points}", ready)
        self.assertIn("banking_cycle_is_recession = yes", gate)
        self.assertRegex(ready, r"var:crash_severity >= 20")
        self.assertIn("banking_cycle_is_recession = yes", ready)

    def test_the_discount_window_is_not_offered_beside_the_central_banks_response(self):
        opt = options()["minor_events_timelineextended.6.discount_window"]
        trigger = block("x = {" + opt + "}", "x")
        self.assertIn("NOT = { has_law = law_type:law_central_bank_independence }", opt)
        self.assertTrue(trigger)

    def test_no_crash_response_holds_a_point(self):
        mods = text(MODIFIERS)
        names = re.findall(r"^(banking_crash_intervention_\w+)\s*=\s*\{", mods, re.M)
        self.assertEqual(len(names), 11)
        for name in names:
            with self.subTest(modifier=name):
                self.assertNotIn("country_banking_intervention_max_add", block(mods, name))

    def test_the_tool_branch_charges_the_tools_price_not_the_responses(self):
        helper = block(text(CYCLE_EFFECTS), "apply_banking_crash_tool_response_effect")
        tool_branch = helper[helper.index("banking_crash_tool_ready_$TOOL$"):helper.index("else_if")]
        self.assertNotIn("banking_crash_response_cost", tool_branch)
        self.assertNotIn("add_radicals", tool_branch)
        self.assertNotIn("$INTERVENTION$", tool_branch)


class SimulatorPortTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / "scripts/analysis/banking_cycle_sim.py"
        spec = importlib.util.spec_from_file_location("banking_cycle_sim_crash_tools", path)
        cls.sim = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = cls.sim
        spec.loader.exec_module(cls.sim)

    def test_the_port_switches_on_the_same_tools(self):
        by_cb = {}
        effects = text(EFFECTS)
        for key, modifier in self.sim.TOOL_MODIFIER_NAMES.items():
            for tool in {t for tools in EXPECTED.values() for t in tools}:
                if f"add_modifier = {{ name = {modifier} }}" in block(effects, f"banking_effect_{tool}"):
                    by_cb[tool] = key
        expected = {name: tuple(by_cb[t] for t in tools) for name, tools in EXPECTED.items()}
        self.assertEqual(self.sim.CRASH_RESPONSE_TOOLS, expected)

    def test_the_port_reads_no_points_from_the_responses(self):
        self.assertEqual(set(self.sim.CRASH_INTERVENTION_COST.values()), {0.0})
        self.assertEqual(set(self.sim.PRE_CRASH_TOOLS_COST), set(self.sim.CRASH_INTERVENTION_COST))


if __name__ == "__main__":
    unittest.main()
