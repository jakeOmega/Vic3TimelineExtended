"""Private Actors: the Domestic Investigation (the cross-system scoping doc's covert step, Covert actions proposal 1;
Jake, 2026-12-11: no covert-entry gate, slots used = priority - 1; docs/systems/mod_systems/private_actors.md § The
Domestic Investigation).

Pinned here:

- the slot rule: covert_operation_slots_used reads te_pa_di_slots_used, which is priority - 1 and 0 with the rule off;
- each actor kind's exposure reads its country's figure (firm hook, organization value, network Exposure and its hover);
- the month and the quarter call the investigation's two pulses;
- the page box on the three actor pages and the Covert tab's row, with every loc key they name;
- the figure's arithmetic against the script's constants (about 6 for an 1836 country, at most 42).

Run: .venv/bin/python -m pytest test_pa_domestic_investigation.py -q
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VALUES = "common/script_values/te_pa_di_values.txt"


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8-sig")


def body(relative: str, name: str) -> str:
    return read(relative).split(f"\n{name} = {{", 1)[1].split("\n}", 1)[0]


def constant(name: str) -> float:
    return float(re.search(rf"(?m)^{name} = (-?[\d.]+)$", read(VALUES)).group(1))


def loc() -> dict:
    out = {}
    for path in (ROOT / "localization" / "english").glob("*.yml"):
        for m in re.finditer(r'(?m)^ ([\w.]+):\d* "(.*)"', path.read_text(encoding="utf-8-sig")):
            out[m.group(1)] = m.group(2)
    return out


class SlotTest(unittest.TestCase):
    def test_slots_used_reads_the_investigation(self):
        used = body("common/script_values/covert_warfare_script_values.txt", "covert_operation_slots_used")
        self.assertIn("add = te_pa_di_slots_used", used)

    def test_priority_less_one_and_none_with_the_rule_off(self):
        slots = body(VALUES, "te_pa_di_slots_used")
        self.assertEqual(slots.count("te_pa_on = yes"), 2)
        self.assertRegex(slots, r"var:te_pa_di_pri \?= 2\s*\}\s*value = 1")
        self.assertRegex(slots, r"var:te_pa_di_pri \?= 3\s*\}\s*value = 2")

    def test_step_up_holds_the_operations_gates(self):
        up = body("common/scripted_triggers/te_pa_di_triggers.txt", "te_pa_di_can_up")
        for gate in ("te_pa_di_agency_on = yes", "covert_operations_available_slots >= 1",
                     "covert_tradecraft_unlocks_priority_3 = yes"):
            self.assertIn(gate, up)

    def test_month_drops_to_one_without_the_agency(self):
        month = body("common/scripted_effects/te_pa_di_effects.txt", "te_pa_di_month")
        self.assertIn("te_pa_di_agency_on = no", month)
        self.assertIn("set_variable = { name = te_pa_di_pri value = 1 }", month)


class ExposureTest(unittest.TestCase):
    def test_each_kind_reads_its_country(self):
        self.assertIn("add = te_pa_di_firm_term", body("common/script_values/te_pa_trust_values.txt",
                                                        "te_pa_expose_hook_value"))
        self.assertIn("add = te_pa_di_org_term", body("common/script_values/te_pa_osa_values.txt",
                                                       "te_pa_org_expose_value"))
        self.assertIn("add = te_pa_di_crim_term", body("common/script_values/te_crim_act_values.txt",
                                                        "te_crim_exposure_value"))

    def test_network_hover_line(self):
        write = body("common/scripted_effects/te_crim_effects.txt", "te_crim_exposure_write")
        self.assertIn("set_variable = { name = te_crim_ex_di value = te_pa_di_crim_term }", write)
        self.assertIn("FROM = te_crim_ex_di TO = te_pa_r_crim_ex_di", read("common/scripted_effects/te_crim_effects.txt"))
        self.assertIn("te_pa_r_crim_ex_di", loc()["te_pa_ca_crim_ex_tt"])

    def test_no_actor_variable_is_written(self):
        effects = read("common/scripted_effects/te_pa_di_effects.txt")
        for name in re.findall(r"set_variable = \{ name = (\w+)", effects):
            self.assertTrue(name.startswith("te_pa_di_"), name)


class WiringTest(unittest.TestCase):
    def test_pulses(self):
        core = read("common/scripted_effects/te_pa_core_effects.txt")
        self.assertEqual(core.count("te_pa_di_month = yes"), 1)
        self.assertEqual(core.count("te_pa_di_ai_quarter = yes"), 1)

    def test_page_box_on_each_actor_page(self):
        for gui in ("gui/te_pa_window.gui", "gui/te_pa_movement.gui", "gui/te_pa_ca.gui"):
            self.assertEqual(read(gui).count("te_pa_di_box = {}"), 1, gui)

    def test_covert_tab_row(self):
        widget = read("gui/journal_entry_widgets/covert_operations_widget.gui")
        for sgui in ("te_pa_di_stop_sgui", "te_pa_di_up_sgui", "te_pa_di_down_sgui"):
            self.assertIn(f"GetScriptedGui('{sgui}')", widget)

    def test_every_key_exists(self):
        keys = loc()
        texts = read("gui/te_pa_widgets.gui") + read("gui/journal_entry_widgets/covert_operations_widget.gui")
        texts += read("common/scripted_guis/te_pa_di_sguis.txt") + read("common/scripted_triggers/te_pa_di_triggers.txt")
        named = set(re.findall(r'"((?:te_pa_di|je_iw_te_pa_di)_\w+)"', texts))
        named |= set(re.findall(r"text = ((?:te_pa_di|je_iw_te_pa_di)_\w+)", texts))
        named |= set(re.findall(r"custom_tooltip = (te_pa_di_\w+)", texts))
        self.assertTrue(named)
        for key in named:
            self.assertTrue(key in keys, key)
        for key in ("te_pa_di_name_firm", "te_pa_di_name_org", "te_pa_di_name_crim"):
            self.assertTrue(key in keys, key)


class FigureTest(unittest.TestCase):
    def figure(self, ic: float, tier: int, pri: int) -> int:
        mult = {1: 1.0, 2: constant("te_pa_di_pri_mult_2"), 3: constant("te_pa_di_pri_mult_3")}[pri]
        cap = min(max(ic / constant("te_pa_di_ic_div") + constant("te_pa_di_ic_min"), constant("te_pa_di_ic_min")),
                  constant("te_pa_di_ic_max"))
        return round(constant("te_pa_di_base") * mult * cap * (1 + constant("te_pa_di_tc_per_tier") * tier))

    def test_range(self):
        self.assertEqual(self.figure(10, 0, 1), 6)
        self.assertEqual(self.figure(500, 4, 3), 42)
        self.assertLessEqual(self.figure(500, 4, 3), 50)


if __name__ == "__main__":
    unittest.main()
