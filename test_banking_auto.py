"""Banking's Automatic interventions (2026-12-23): the AI's own buttons, pressed for a player.

gen_banking_auto.py writes the monthly draw and its weights from the scripted buttons
je_banking_cycle declares. These tests hold the outputs to the buttons, the draw's place in the
pulse, and the setting's controls.
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import gen_banking_auto as gen  # noqa: E402

GUI = ROOT / "gui/journal_entry_widgets/banking_dashboard_widget.gui"
SGUI = ROOT / "common/scripted_guis/banking_dashboard_scripted_gui.txt"


def squash(text):
    return " ".join(text.split())


class GeneratedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.names = gen.button_names()
        cls.source = "\n".join(gen.read(ROOT / path) for path in gen.BUTTON_FILES)
        cls.values = gen.read(ROOT / gen.OUT_VALUES)
        cls.effect = gen.read(ROOT / gen.OUT_EFFECT)
        cls.branches = {}
        for chunk in re.split(r"\n\t\t\t0 = \{", cls.effect)[1:]:
            cls.branches[re.search(r"add = banking_auto_weight_(\w+)", chunk).group(1)] = squash(chunk)

    def test_the_outputs_are_current(self):
        self.assertEqual(gen.stale(), [], "run python3 scripts/generators/gen_banking_auto.py")

    def test_every_button_the_ai_has_is_one_branch(self):
        self.assertEqual(len(self.names), 78)
        self.assertEqual(list(self.branches), self.names)

    def test_a_branch_asks_the_buttons_gates_and_runs_its_effect(self):
        for name in self.names:
            with self.subTest(button=name):
                body = gen.block(self.source, name)
                branch = self.branches[name]
                self.assertIn(squash(gen.block(body, "possible")), branch)
                self.assertIn(squash(gen.block(body, "effect")), branch)
                for gate in re.findall(r"\w+ = (?:yes|no)", gen.block(body, "visible")):
                    if gate != "is_ai = yes":
                        self.assertIn(gate, branch)
        self.assertNotIn("is_ai", self.effect)

    def test_a_weight_is_the_buttons_ai_chance_floored(self):
        for name in self.names:
            with self.subTest(button=name):
                expected = squash(gen.block(gen.block(self.source, name), "ai_chance")) + " min = 0"
                self.assertEqual(squash(gen.block(self.values, f"banking_auto_weight_{name}")), expected)

    def test_only_a_lift_marks_the_pulse(self):
        for name, branch in self.branches.items():
            with self.subTest(button=name):
                self.assertEqual("banking_overdraft_wait_a_pulse = yes" in branch, "_disable_" in name)

    def test_a_pulse_that_already_lifted_a_tool_draws_nothing(self):
        limit = gen.block(self.effect, "limit")
        self.assertIn("banking_auto_running = yes", limit)
        self.assertIn("NOT = { has_variable = banking_overdraft_wait }", limit)

    def test_the_idle_branch_is_the_simulators(self):
        sim = (ROOT / "scripts/analysis/banking_cycle_sim.py").read_text(encoding="utf-8")
        idle = float(re.search(r"no_click_weight: float = ([\d.]+)", sim).group(1))
        self.assertEqual(gen.IDLE_WEIGHT, idle)
        self.assertRegex(self.effect, rf"\n\t\t\t{gen.IDLE_WEIGHT} = \{{ \}}")


class WiringTest(unittest.TestCase):
    def test_it_draws_before_the_regulator_which_stands_aside(self):
        pulse = gen.read(ROOT / gen.ENTRY)
        self.assertLess(pulse.index("banking_auto_monthly = yes"), pulse.index("banking_regulator_monthly = yes"))
        regulator = gen.read(ROOT / "common/scripted_effects/banking_regulator_effects.txt")
        gate = regulator.index("banking_auto_running = no")
        self.assertLess(gate, regulator.index("banking_effect_cb_moral_suasion = yes"))
        self.assertLess(gate, regulator.index("banking_effect_tool_off"))

    def test_only_a_player_runs_it(self):
        triggers = gen.read(ROOT / "common/scripted_triggers/banking_policy_triggers.txt")
        running = squash(gen.block(triggers, "banking_auto_running"))
        self.assertEqual(running, "has_variable = banking_auto_on is_ai = no te_banking_cycle_running = yes")

    def test_the_row_sends_both_ops_and_hides_the_regulator(self):
        gui = GUI.read_text(encoding="utf-8-sig")
        start = gui.index("datacontext = \"[GetScriptedGui('banking_auto_sgui')]\"")
        row = gui[start:gui.index("banking_dash_cat_prudential", start)]
        self.assertEqual(set(re.findall(r"\(CFixedPoint\)(\d+)", row)), {"0", "1"})
        regulator = gui[gui.index("### The delegated regulator"):gui.index("GetScriptedGui('banking_reg_sgui')")]
        self.assertIn("Not( GetScriptedGui('banking_auto_is_on')", regulator)

    def test_every_key_has_text(self):
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        keys = {k for k in re.findall(r"\bbanking_auto_\w+", GUI.read_text(encoding="utf-8-sig") + gen.read(SGUI))
                if re.search(r"_(tt|label|btn_\w+|tt_\w+)$", k)}
        self.assertEqual(len(keys), 6)
        for key in keys:
            with self.subTest(key=key):
                self.assertRegex(loc, rf"\n {key}:\d* \"")


if __name__ == "__main__":
    unittest.main()
