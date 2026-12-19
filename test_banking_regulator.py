"""The delegated regulator (Banking proposal item 5, 2026-12-18).

A posture the player sets in Prudential Regulation runs the four leaning tools by its own
deterministic rules (banking_regulator_effects.txt): on after Bubble Pressure has stood at or
above the posture's on line for a few months, off after it has stood under the off line, a
yearly budget of paid switch-ons. These tests hold the script's shape, its wiring, the panel's
controls and the simulator's port (banking_cycle_sim.py --regulator) to one another, and run the
port's rules on hand-made months.
"""
import importlib.util
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EFFECTS = ROOT / "common/scripted_effects/banking_regulator_effects.txt"
VALUES = ROOT / "common/script_values/extra_script_values.txt"
SGUI = ROOT / "common/scripted_guis/banking_dashboard_scripted_gui.txt"
GUI = ROOT / "gui/journal_entry_widgets/banking_dashboard_widget.gui"
JE = ROOT / "common/journal_entries/je_banking.txt"
LOC = ROOT / "localization/english"

# The script's tools in its switch-on order, with the trigger that says each is on.
ORDER = [
    ("cb_moral_suasion", "banking_moral_suasion", "banking_tool_moral_suasion_active"),
    ("cb_reserve_requirements", "banking_reserve_requirements", "banking_tool_reserve_requirements_active"),
    ("cb_countercyclical_buffer", "banking_countercyclical_capital_buffer", "banking_tool_buffer_active"),
    ("cb_raise_margin_requirements", "banking_raise_margin_requirements", "banking_tool_margin_req_active"),
]


def text(path):
    return re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))


def block(src, name):
    m = re.search(rf"^{re.escape(name)}\s*=\s*\{{", src, re.M)
    if not m:
        return None
    depth = 0
    for j in range(m.end() - 1, len(src)):
        depth += {"{": 1, "}": -1}.get(src[j], 0)
        if depth == 0:
            return src[m.end():j]
    raise AssertionError(name)


def value(name):
    body = block(text(VALUES), name)
    return float(re.fullmatch(r"\s*value\s*=\s*(-?[\d.]+)\s*", body).group(1))


class ScriptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.monthly = block(text(EFFECTS), "banking_regulator_monthly")
        cls.switch_on = cls.monthly[cls.monthly.index("banking_reg_on_months"):cls.monthly.index("banking_reg_off_months")]
        cls.lift = cls.monthly[cls.monthly.index("banking_reg_off_months"):]

    def test_it_switches_on_softest_first_through_each_tools_own_gate(self):
        positions = []
        for tool, modifier, active in ORDER:
            with self.subTest(tool=tool):
                self.assertIn(f"{active} = no", self.switch_on)
                self.assertIn(f"banking_possible_{tool} = yes", self.switch_on)
                positions.append(self.switch_on.index(f"banking_possible_{tool} = yes"))
        self.assertEqual(positions, sorted(positions))

    def test_only_moral_suasion_is_free_of_the_budget(self):
        self.assertIn("banking_effect_cb_moral_suasion = yes", self.switch_on)
        for tool, modifier, _ in ORDER[1:]:
            with self.subTest(tool=tool):
                self.assertIn(f"banking_regulator_paid_switch_on = {{ TOOL = {tool} MODIFIER = {modifier} }}",
                              self.switch_on)
                self.assertNotIn(f"banking_effect_{tool} = yes", self.switch_on)
        paid = block(text(EFFECTS), "banking_regulator_paid_switch_on")
        self.assertIn("banking_reg_spent_value < banking_reg_budget_value", paid)
        self.assertIn("banking_effect_$TOOL$ = yes", paid)
        self.assertIn("set_variable = banking_reg_blocked", paid)

    def test_it_lifts_only_its_own_tools_last_first_and_marks_the_pulse(self):
        positions = []
        for tool, modifier, _ in ORDER:
            with self.subTest(tool=tool):
                branch = re.search(
                    rf"has_variable = banking_reg_held_{modifier} \}}(.*?)banking_overdraft_wait_a_pulse = yes",
                    self.lift, re.S)
                self.assertIsNotNone(branch)
                self.assertIn(f"banking_effect_tool_off = {{ TOOL = {tool} MODIFIER = {modifier} }}", branch.group(1))
                positions.append(branch.start())
        self.assertEqual(positions, sorted(positions, reverse=True))

    def test_a_tool_lifted_by_someone_else_is_no_longer_its_own(self):
        for _, modifier, active in ORDER:
            with self.subTest(modifier=modifier):
                self.assertIn(f"has_variable = banking_reg_held_{modifier} {active} = no", self.monthly)

    def test_the_counts_restart_between_the_lines(self):
        self.assertRegex(self.monthly, r"else = \{\s*set_variable = \{ name = banking_reg_above value = 0 \}\s*"
                                       r"set_variable = \{ name = banking_reg_below value = 0 \}")

    def test_the_off_line_is_under_the_on_line_for_each_posture(self):
        self.assertLess(value("banking_reg_lean_off"), value("banking_reg_lean_on"))
        self.assertLess(value("banking_reg_crisis_off"), value("banking_reg_crisis_on"))
        self.assertLess(value("banking_reg_lean_on"), value("banking_reg_crisis_on"))
        self.assertLessEqual(value("banking_reg_budget_default"), value("banking_reg_budget_max"))

    def test_it_runs_in_the_pulse_just_before_the_overdraft_chain(self):
        pulse = text(JE)
        reg = pulse.index("banking_regulator_monthly = yes")
        chain = pulse.index("banking_crash_check_overdrawn_interventions = yes")
        crash = pulse.index("banking_cycle_check_and_execute_crash = yes")
        self.assertLess(crash, reg)
        self.assertLess(reg, chain)
        between = pulse[reg + len("banking_regulator_monthly = yes"):chain]
        self.assertNotRegex(between, r"\w+ = yes")


class PanelTest(unittest.TestCase):
    def test_every_op_the_panel_sends_is_handled(self):
        sgui = block(text(SGUI), "banking_reg_sgui")
        gui = GUI.read_text(encoding="utf-8-sig")
        start = gui.index("datacontext = \"[GetScriptedGui('banking_reg_sgui')]\"")
        section = gui[start:gui.index("### Softest first.", start)]
        sent = {int(n) for n in re.findall(r"MakeScopeValue\( '\(CFixedPoint\)(\d+)' \)", section)}
        self.assertEqual(sent, {0, 1, 2, 3, 4})
        for op in sent:
            self.assertIn(f"scope:op = {op}", sgui)
        for name in ("banking_reg_is_off", "banking_reg_is_crisis", "banking_reg_is_lean", "banking_reg_is_blocked"):
            self.assertIsNotNone(block(text(SGUI), name), name)
            self.assertIn(f"GetScriptedGui('{name}')", section)

    def test_every_key_the_panel_names_has_text(self):
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in LOC.glob("*.yml"))
        gui = GUI.read_text(encoding="utf-8-sig")
        sgui = text(SGUI)
        keys = set(re.findall(r"\bbanking_reg_[a-z_]+", gui + block(sgui, "banking_reg_sgui")))
        keys = {k for k in keys if k.endswith(("_label", "_tt", "_text")) or k.startswith(("banking_reg_btn_",
                                                                                              "banking_reg_status"))}
        self.assertGreaterEqual(len(keys), 12)
        for key in keys:
            with self.subTest(key=key):
                self.assertRegex(loc, rf"\n {key}:\d* \"")

    def test_the_text_reads_its_figures_from_script(self):
        loc = (LOC / "te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        posture = re.search(r' banking_reg_posture_tt:\d* "(.*)"', loc).group(1)
        for name in ("banking_reg_lean_on", "banking_reg_lean_off", "banking_reg_crisis_on",
                     "banking_reg_crisis_off", "banking_reg_on_months", "banking_reg_off_months"):
            self.assertIn(f"ScriptValue('{name}')", posture)
        self.assertNotRegex(posture, r"#v \d")


class SimulatorPortTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / "scripts/analysis/banking_cycle_sim.py"
        spec = importlib.util.spec_from_file_location("banking_cycle_sim_regulator", path)
        cls.sim = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = cls.sim
        spec.loader.exec_module(cls.sim)

    def setUp(self):
        sim = self.sim
        self.cfg = sim.Config(currency="fiat", points=8, fin_law="law_prudential_narrow_banking",
                              regulator="lean", reg_budget=1)
        self.state = sim.State()

    def month(self, bubble):
        self.state.bubble_pressure = bubble
        self.sim.regulator_monthly(self.cfg, self.state)

    def test_the_port_has_the_scripts_order(self):
        names = {v: k for k, v in self.sim.TOOL_MODIFIER_NAMES.items()}
        self.assertEqual(self.sim.REGULATOR_ORDER, tuple(names[m] for _, m, _ in ORDER))

    def test_on_after_the_held_months_softest_first(self):
        on = value("banking_reg_lean_on")
        for _ in range(int(value("banking_reg_on_months")) - 1):
            self.month(on)
        self.assertEqual(self.state.tools, set())
        self.month(on)
        self.assertEqual(self.state.tools, {"moral_suasion"})

    def test_a_reading_between_the_lines_starts_the_count_again(self):
        on, off = value("banking_reg_lean_on"), value("banking_reg_lean_off")
        self.month(on)
        self.month((on + off) / 2)
        self.month(on)
        self.assertEqual(self.state.tools, set())

    def test_the_budget_stops_paid_switch_ons_until_the_year_turns(self):
        on = value("banking_reg_lean_on")
        for _ in range(6):
            self.month(on)
        self.assertEqual(self.state.tools, {"moral_suasion", "reserve_requirements"})
        self.assertGreater(self.state.reg_blocked_months, 0)
        while self.state.reg_months != 0:
            self.month(on)
        self.month(on)
        self.assertEqual(len(self.state.tools), 3)

    def test_it_lifts_last_first_and_only_its_own(self):
        on, off = value("banking_reg_lean_on"), value("banking_reg_lean_off")
        self.state.tools.add("margin")  # the player's own
        for _ in range(3):
            self.month(on)
        self.assertEqual(self.state.reg_held, ["moral_suasion", "reserve_requirements"])
        for _ in range(int(value("banking_reg_off_months"))):
            self.month(off - 1)
        self.assertEqual(self.state.tools, {"margin", "moral_suasion"})
        for _ in range(5):
            self.month(off - 1)
        self.assertEqual(self.state.tools, {"margin"})


if __name__ == "__main__":
    unittest.main()
