"""The AI's yearly switch of its Army Logistics Centers (ai.md § AI Military Staffing): it offers every staff-saving
method at the technology that unlocks it, the fewest workers first, and only to the AI's built centers."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EFFECTS = "common/scripted_effects/te_military_staffing_effects.txt"
HOOK = "common/on_actions/te_military_staffing_on_actions.txt"
METHODS = "common/production_methods/te_military_staffing_pms.txt"
GROUPS = "common/production_method_groups/te_military_staffing_pm_groups.txt"


def text(path: str) -> str:
    return re.sub(r"#.*", "", (ROOT / path).read_text(encoding="utf-8-sig"))


def block(source: str, name: str) -> str:
    match = re.search(rf"^{name} = \{{\n(.*?)^\}}", source, re.S | re.M)
    assert match, name
    return match.group(1)


class LogisticsSwitchTest(unittest.TestCase):
    def test_every_method_at_its_technology_fewest_workers_first(self):
        group = re.search(r"pmg_army_logistics_center = \{(.*?)\n\}", text(GROUPS), re.S).group(1)
        methods = text(METHODS)
        ladder = []
        for name in re.findall(r"\bpm_\w+", group):
            if name == "pm_basic_army_logistics_center":
                continue
            body = block(methods, name)
            tech = re.search(r"unlocking_technologies = \{\s*(\w+)\s*\}", body).group(1)
            workers = sum(int(n) for n in re.findall(r"building_employment_\w+_add = (\d+)", body))
            ladder.append((workers, tech, name))
        self.assertEqual(len(ladder), 4)
        pairs = re.findall(r"has_technology_researched = (\w+) \}\s*te_mil_logistics_switch_to = \{ PM = (\w+) \}",
                           block(text(EFFECTS), "te_mil_logistics_switch"))
        self.assertEqual(pairs, [(tech, name) for _, tech, name in sorted(ladder)])

    def test_ai_only_once_a_year_and_built_centers_only(self):
        hook = text(HOOK)
        self.assertIn("te_mil_logistics_yearly", block(hook, "on_yearly_pulse_country"))
        self.assertIn("is_ai = yes", block(hook, "te_mil_logistics_yearly"))
        self.assertIn("level >= 1", block(text(EFFECTS), "te_mil_logistics_switch_to"))

    def test_last_years_switches_are_read_before_this_years(self):
        switch = block(text(EFFECTS), "te_mil_logistics_switch")
        self.assertLess(switch.index("remove_variable = te_mil_logistics_switched"),
                        switch.index("te_mil_logistics_switch_to"))

    def test_trim_churn_is_at_most_what_the_last_trim_took(self):
        # A fleet's growth after a small trim is not the trim built back (the US, 105 to 254 levels after one of 6).
        trim = block(text(HOOK), "te_mil_naval_trim")
        churn = trim.split("name = te_mil_trim_churn value = 0", 1)[1].split("debug_log", 1)[0]
        self.assertIn("max = local_var:te_mil_trim_removed", churn)
        self.assertIn("max = var:te_mil_naval_last_removed", churn)
        self.assertLess(churn.index("max = var:te_mil_naval_last_removed"),
                        churn.index("name = te_mil_naval_last_removed value"))

    def test_a_country_that_builds_the_trim_back_is_left_alone(self):
        # 112 of 204 trimmed levels were built back in seven countries by 1953: five years off after such a trim.
        trim = " ".join(block(text(HOOK), "te_mil_naval_trim").split())
        back_off = ("limit = { var:te_mil_naval_rebuilt >= local_var:te_mil_trim_half } "
                    "set_variable = { name = te_mil_naval_trim_cooldown days = 1825 }")
        self.assertIn("name = te_mil_trim_half value = { value = var:te_mil_naval_last_removed divide = 2 }", trim)
        self.assertLess(trim.index("name = te_mil_naval_trim_cooldown days = 90"), trim.index(back_off))
        self.assertLess(trim.index(back_off), trim.index("name = te_mil_naval_last_removed value"))


if __name__ == "__main__":
    unittest.main()
