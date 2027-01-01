"""Private Actors: the Domestic Investigation (the cross-system scoping doc's covert step, Covert actions proposal 1;
Jake, 2026-12-13: more than one at a time, every investigation fills its priority's slots (no free priority 1, so
the covert entry is needed), and the spread's divisor is 1 + 0 x the others, its plumbing kept; docs/systems/mod_systems/private_actors.md § The Domestic Investigation).

Pinned here:

- the slot rule: covert_operation_slots_used reads te_pa_di_slots_used, each investigation's priority (the lists'
  counts times 1, 2 and 3) and 0 with the rule off; Investigate needs the entry and a free slot, and the month calls
  every investigation off without the entry;
- several at once: three lists a country, one a priority; opening one leaves the others; an old save's single
  investigation is moved into its list; the spread's plumbing stays, at 0;
- each actor kind's exposure reads its country's figure (firm hook, organization value, network Exposure and its hover);
- the month and the quarter call the investigation's two pulses;
- the page box on the three actor pages and the Covert tab's lines and picker, with every loc key they name;
- the figure's arithmetic against the script's constants (about 6 for an 1836 country, at most 42 alone).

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

    def test_priority_and_none_with_the_rule_off(self):
        slots = body(VALUES, "te_pa_di_slots_used")
        self.assertEqual(slots.count("te_pa_on = yes"), 1)
        self.assertIn("add = te_pa_di_n1", slots)
        self.assertRegex(slots, r"value = te_pa_di_n2\s*multiply = 2")
        self.assertRegex(slots, r"value = te_pa_di_n3\s*multiply = 3")

    def test_open_needs_the_entry_and_a_slot(self):
        gate = body("common/scripted_triggers/te_pa_di_triggers.txt", "te_pa_di_can_open_row")
        for cond in ("te_pa_di_agency_on = yes", "covert_operations_available_slots >= 1"):
            self.assertIn(cond, gate)
        ai = body("common/scripted_effects/te_pa_di_effects.txt", "te_pa_di_ai_quarter")
        for cond in ("te_pa_di_agency_on = yes", "covert_operations_available_slots >= 1"):
            self.assertIn(cond, ai)

    def test_step_up_holds_the_operations_gates(self):
        up = body("common/scripted_triggers/te_pa_di_triggers.txt", "te_pa_di_can_up")
        for gate in ("te_pa_di_agency_on = yes", "covert_operations_available_slots >= 1",
                     "covert_tradecraft_unlocks_priority_3 = yes"):
            self.assertIn(gate, up)

    def test_month_calls_all_off_without_the_agency(self):
        month = body("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly")
        self.assertIn("te_pa_di_agency_on = yes", month)
        self.assertIn("te_pa_di_close_all = yes", month.split("else = {", 1)[1])
        for p in (1, 2, 3):
            self.assertIn(f"te_pa_di_prune = {{ P = {p} }}", month)


class SeveralTest(unittest.TestCase):
    def test_open_adds_beside_the_others(self):
        opened = body("common/scripted_effects/te_pa_di_effects.txt", "te_pa_di_open")
        self.assertIn("add_to_variable_list = { name = te_pa_di_p1 target = scope:te_pa_di_new }", opened)
        self.assertNotIn("clear_variable_list", opened)
        self.assertIn("te_pa_di_on = yes", opened)

    def test_old_save_migrates(self):
        effects = read("common/scripted_effects/te_pa_di_effects.txt")
        self.assertIn("te_pa_di_migrate = yes", body("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly"))
        migrate = body("common/scripted_effects/te_pa_di_effects.txt", "te_pa_di_migrate")
        for p in (1, 2, 3):
            self.assertIn(f"name = te_pa_di_p{p} target = scope:te_pa_di_new", migrate)
        for var in ("te_pa_di_target", "te_pa_di_pri", "te_pa_di_power"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", migrate)
        self.assertNotIn("set_variable = { name = te_pa_di_target", effects)

    def test_nothing_reads_the_old_single_target(self):
        for folder in ("common", "gui", "events"):
            for path in (ROOT / folder).rglob("*.*"):
                if path.suffix not in (".txt", ".gui"):
                    continue
                text = path.read_text(encoding="utf-8-sig")
                if path.name == "te_pa_di_effects.txt":
                    text = text.replace(body("common/scripted_effects/te_pa_di_effects.txt", "te_pa_di_migrate"), "")
                self.assertNotIn("var:te_pa_di_target", text, path)
                self.assertNotIn("'te_pa_di_target'", text, path)

    def test_spread(self):
        div = body(VALUES, "te_pa_di_spread_div")
        self.assertIn("value = te_pa_di_n", div)
        self.assertIn("multiply = te_pa_di_spread", div)
        self.assertIn("multiply = te_pa_di_spread_factor", body(VALUES, "te_pa_di_core_value"))

    def test_spread_is_off_and_its_warning_with_it(self):
        self.assertEqual(constant("te_pa_di_spread"), 0)
        sgui = read("common/scripted_guis/te_pa_di_sguis.txt")
        self.assertRegex(sgui, r"te_pa_di_spread > 0\s*\}\s*custom_tooltip = te_pa_di_spread_tt")
        keys = loc()
        for key in ("te_pa_di_page_on_tt", "je_iw_te_pa_di_line_tt", "te_pa_di_stop_does_tt", "te_pa_di_open_does_tt"):
            self.assertNotIn("spread", keys[key], key)
            self.assertNotIn("is free", keys[key], key)
            self.assertNotIn("costs nothing", keys[key], key)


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
        self.assertEqual(core.count("te_pa_di_migrate = yes"), 1)
        self.assertEqual(core.count("te_pa_di_ai_quarter = yes"), 1)

    def test_page_box_on_each_actor_page(self):
        for gui in ("gui/te_pa_window.gui", "gui/te_pa_movement.gui", "gui/te_pa_ca.gui"):
            self.assertEqual(read(gui).count("te_pa_di_box = {}"), 1, gui)

    def test_covert_tab_row(self):
        widget = read("gui/journal_entry_widgets/covert_operations_widget.gui")
        for sgui in ("te_pa_di_stop_sgui", "te_pa_di_up_sgui", "te_pa_di_down_sgui", "te_pa_di_open_sgui"):
            self.assertIn(f"GetScriptedGui('{sgui}')", widget)
        self.assertEqual(widget.count("te_pa_di_covert_panel = {}"), 1)
        # With no free slot the picker still lists the actors, each Investigate grayed with its reason.
        pick = widget[widget.index("type te_pa_di_pick_row ="):]
        pick = pick[:pick.index("\n\t}\n")]
        self.assertRegex(pick, r'''\t\tvisible = "\[GetScriptedGui\('te_pa_di_pick_listed_sgui'\)\.IsShown''')
        self.assertRegex(pick, r'enabled = "\[ScriptedGui\.IsValid')
        for rows in ("te_pa_rows", "te_pa_ma_rows", "te_pa_ca_rows"):
            self.assertEqual(widget.count(f"GetList('{rows}')"), 2, rows)

    def test_every_key_exists(self):
        keys = loc()
        texts = read("gui/te_pa_widgets.gui") + read("gui/journal_entry_widgets/covert_operations_widget.gui")
        texts += read("common/scripted_guis/te_pa_di_sguis.txt") + read("common/scripted_triggers/te_pa_di_triggers.txt")
        named = set(re.findall(r'"((?:te_pa_di|je_iw_te_pa_di)_\w+)"', texts))
        named |= set(re.findall(r"text = ((?:te_pa_di|je_iw_te_pa_di)_\w+)", texts))
        named |= set(re.findall(r"custom_tooltip = (te_pa_di_\w+)", texts))
        named |= set(k for k in re.findall(r"'((?:te_pa_di|je_iw_te_pa_di)_\w+)'", texts)
                     if not k.endswith("_sgui") and k != "te_pa_di_pick"
                     and not re.search(rf"(?m)^{k} = ", read(VALUES)))
        self.assertTrue(named)
        for key in named:
            self.assertTrue(key in keys, key)
        for key in ("te_pa_di_org_name", "te_pa_di_mv_name", "te_pa_di_ca_name"):
            self.assertTrue(key in keys, key)


class FigureTest(unittest.TestCase):
    def figure(self, ic: float, tier: int, pri: int, n: int = 1, fund: int = 1, eff: float = 0.0) -> int:
        mult = {1: 1.0, 2: constant("te_pa_di_pri_mult_2"), 3: constant("te_pa_di_pri_mult_3")}[pri]
        cap = min(max(ic / constant("te_pa_di_ic_div") + constant("te_pa_di_ic_min"), constant("te_pa_di_ic_min")),
                  constant("te_pa_di_ic_max"))
        spread = 1 / (1 + constant("te_pa_di_spread") * max(n - 1, 0))
        funding = (constant("te_pa_di_fund_dormant") if fund < 1
                   else 1 + constant("te_pa_di_fund_per_level") * (fund - 1))
        efficiency = max(1 + constant("te_pa_di_eff_share") * eff, constant("te_pa_di_eff_min"))
        return round(constant("te_pa_di_base") * cap * (1 + constant("te_pa_di_tc_per_tier") * tier) * spread * mult
                     * funding * efficiency)

    def test_range(self):
        self.assertEqual(self.figure(10, 0, 1), 6)
        self.assertEqual(self.figure(500, 4, 3), 42)
        # an 1836 service at Dormant funding
        self.assertEqual(self.figure(10, 0, 1, fund=0), 3)
        # a Veteran agency at Deep State with era 9 efficiency (0.3) at priority 3
        self.assertEqual(self.figure(500, 4, 3, fund=5, eff=0.3), 68)

    def test_core_value_reads_funding_and_efficiency(self):
        core = body(VALUES, "te_pa_di_core_value")
        self.assertIn("multiply = te_pa_di_fund_factor", core)
        self.assertIn("multiply = te_pa_di_eff_factor", core)
        self.assertIn("covert_funding_charged_level", body(VALUES, "te_pa_di_fund_factor"))
        self.assertIn("modifier:country_covert_operation_efficiency_mult", body(VALUES, "te_pa_di_eff_factor"))

    def test_funding_click_restages(self):
        effects = read("common/scripted_effects/covert_warfare_effects.txt")
        refresh = re.search(r"(?ms)^covert_refresh_funding_state = \{.*?^\}", effects).group(0)
        self.assertIn("te_pa_di_refresh = yes", refresh)

    def test_no_spread_for_now(self):
        # 1 + 0 x the others: each figure is a lone one's however many run
        for n in range(1, 7):
            self.assertEqual(self.figure(500, 4, 3, n), 42)


if __name__ == "__main__":
    unittest.main()
