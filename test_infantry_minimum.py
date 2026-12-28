"""The infantry an army needs (docs/systems/mod_systems/war.md § "Infantry Minimum"): Heavy Tanks count as default units,
the minimum falls with technology, the penalty is half of vanilla's low organization, and the panel, the tooltip, the
alert and the player guide state the same figures the script applies.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EFFECTS = "common/scripted_effects/combined_arms_effects.txt"
# technology: (era in the guide's table, minimum in percent), newest first as the script value tests them.
STEPS = [("autonomous_weapons", "11", 20), ("network_centric_warfare", "9", 25), ("guided_missiles", "7", 30),
         ("combined_arms", "6", 40)]


def text(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def loc(key):
    for path in (ROOT / "localization/english").rglob("*.yml"):
        m = re.search(rf'^ {re.escape(key)}:\d* ?"(.*)"', path.read_text(encoding="utf-8-sig"), re.M)
        if m:
            return m[1]
    raise KeyError(key)


class TestInfantryMinimum(unittest.TestCase):
    def test_heavy_tanks_are_default_units_and_aircraft_are_not(self):
        groups = text("common/combat_unit_groups/extra_combat_unit_groups.txt")
        blocks = dict(re.findall(r"^(combat_unit_group_\w+) = \{(.*?)^\}", groups, re.M | re.S))
        self.assertIn("default_group = yes", blocks["combat_unit_group_tanks"])
        self.assertNotIn("default_group", blocks["combat_unit_group_aircraft"])

    def test_the_minimum_falls_with_technology_newest_first(self):
        body = text("common/script_values/te_infantry_minimum_values.txt")
        found = re.findall(r"has_technology_researched = (\w+) \}.*\n\t\tadd = (\d+)", body)
        self.assertEqual([(t, int(v)) for t, v in found], [(t, v) for t, _e, v in STEPS])

    def test_the_penalty_is_half_of_vanillas_low_organization(self):
        body = text("common/static_modifiers/te_infantry_minimum_modifiers.txt")
        ours = {k: float(v) for k, v in re.findall(r"^\t(unit_\w+) = (\S+)", body, re.M)}
        vanilla = json.loads(text("vanilla_parsed/common/modifiers.json"))["low_organization_army"][1]
        self.assertEqual(ours, {k: float(v[1]) / 2 for k, v in vanilla.items() if k.startswith("unit_")})

    def test_the_old_penalty_goes_before_the_new_one_lands(self):
        body = text(EFFECTS)
        self.assertLess(body.index("remove_modifier = te_infantry_short_modifier"),
                        body.index("add_modifier = { name = te_infantry_short_modifier"))

    def test_the_tooltip_states_every_step(self):
        tooltip = loc("TE_ARMY_INFANTRY_SHARE_TT")
        self.assertEqual(re.findall(r"#v (\d+)%#! with \$(\w+)\$", tooltip),
                         [(str(v), t) for t, _e, v in reversed(STEPS)])

    def test_the_guide_states_every_step(self):
        guide = text("docs/player_guide/13-military.md")
        for _tech, era, value in STEPS:
            self.assertRegex(guide, rf"\| [\w\- ]+ \({era}\) \| {value}% \|")

    def test_the_panel_shows_both_shares_and_their_short_forms(self):
        self.assertIn("te_army_infantry_rules = {", text("gui/military_formation_panel.gui"))
        widget = text("gui/te_infantry_minimum_widgets.gui")
        for key in ("TE_ARMY_DEFAULT_SHARE", "TE_ARMY_INFANTRY_SHARE"):
            for suffix in ("", "_SHORT", "_TT"):
                self.assertIn(f'"{key}{suffix}"', widget)
                self.assertTrue(loc(key + suffix))

    def test_the_alert_reads_the_generals_penalty_not_a_variable(self):
        # A military formation holds no variables: reading one logs an error on every drawn frame and is false.
        alert = text("common/alert_types/te_military_alerts.txt")
        self.assertRegex(alert, 
                         r"valid = \{\s*commander \?= \{ has_modifier = te_infantry_short_modifier \}\s*\}")
        for suffix in ("name", "desc", "hint", "action"):
            self.assertTrue(loc(f"alert_te_infantry_short_alert_{suffix}"))

    def test_the_copied_vanilla_tooltips_name_every_group(self):
        for key in ("ARMY_TOO_MANY_UNITS_OF_THIS_UNIT_GROUP_TOOLTIP",
                    "ARMY_TOO_MANY_EXPECTED_UNITS_OF_THIS_UNIT_GROUP_TOOLTIP"):
            for group in ("infantry", "marines", "tanks", "artillery", "cavalry", "aircraft"):
                self.assertGreaterEqual(loc(key).count(f"combat_unit_group_{group}'"), 2, (key, group))


if __name__ == "__main__":
    unittest.main()
