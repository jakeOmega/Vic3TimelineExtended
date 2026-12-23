"""The ship construction box under the date shows the figure in use from a weekly copy, never live.

Vanilla's box (`gui/timemanip.gui`, `text = "SHIP_CONSTRUCTION_VALUE"`) shows
`#v [Country.GetShipConstructionUsage|0]#!/[Country.GetShipConstruction|0]`. It is on screen all the time, and the
game works the usage out again after every tick. Measured on a 2050 game (docs/audits/late_game_performance_2050.md,
finding 5): about 7 s of every game week with the usage in the text, none that can be measured with the total alone.

So the mod overrides `SHIP_CONSTRUCTION_VALUE_WITHOUT_ICON`, the text the box resolves to, to read a script value over
a variable that a 1x1 widget refreshes once a week (`te_ship_construction_used_refresh_sgui`). The live figure stays
where it is read on request: the box's tooltip and the Construction panel's Ships tab, which the mod's
`production_methods.gui` points at a key of its own.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOC = {}
for _path in sorted((ROOT / "localization" / "english").rglob("*.yml")):
    for _line in _path.read_text(encoding="utf-8-sig").splitlines():
        _m = re.match(r'\s*([A-Za-z0-9_.\-]+):\d*\s+"(.*)"\s*$', _line)
        if _m:
            LOC[_m.group(1)] = _m.group(2)
GUI = {path.name: path.read_text(encoding="utf-8-sig") for path in sorted((ROOT / "gui").rglob("*.gui"))}
USAGE = "GetShipConstructionUsage"
PANEL_KEY = "TE_SHIP_CONSTRUCTION_VALUE_PANEL"
USED_OF_TOTAL_KEY = "TE_SHIP_CONSTRUCTION_USED_OF_TOTAL"
# The used figure below and from 1,000 (#2093; test_construction_figures.py holds the switch).
USED_FIGURE_KEYS = {"TE_SHIP_CONSTRUCTION_USED_N", "TE_SHIP_CONSTRUCTION_USED_K"}

BOX_KEY = "SHIP_CONSTRUCTION_VALUE_WITHOUT_ICON"
TOOLTIP_KEY = "SHIP_CONSTRUCTION_SPEED_BASE_TOOLTIP"
AGE_LINE = "#I The figure in use shown under the date is updated once a week.#!\\n"
WEEKLY_KEYS = ("TE_SHIP_CONSTRUCTION_WEEKLY_USED_N", "TE_SHIP_CONSTRUCTION_WEEKLY_USED_K")
WEEKLY_VALUE = "te_ship_construction_used_weekly"
REFRESH_SGUI = "te_ship_construction_used_refresh_sgui"


def script(rel: str) -> str:
    """A script file without comments, its whitespace collapsed."""
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    return " ".join(re.sub(r"#[^\n]*", "", text).split())


class ShipConstructionReadoutTest(unittest.TestCase):
    def test_the_box_under_the_date_reads_the_weekly_copy(self):
        text = LOC[BOX_KEY]
        self.assertNotIn(USAGE, text, "the usage is worked out after every tick while this text is on screen")
        for key in WEEKLY_KEYS:
            self.assertIn(f"'{key}'", text)
            self.assertIn(f"ScriptValue('{WEEKLY_VALUE}')", LOC[key])
            self.assertNotIn(USAGE, LOC[key])
        self.assertIn("'TE_SHIP_CONSTRUCTION_TOTAL_N'", text)
        self.assertIn("'(CFixedPoint)0'", text, "with no copy (-1) the total shows alone")

    def test_the_copy_is_taken_once_a_week(self):
        value = script("common/script_values/te_ship_construction_values.txt")
        self.assertIn(f"{WEEKLY_VALUE} = {{ value = -1 if = {{ limit = {{ has_variable = te_ship_construction_used }}",
                      value)
        sgui = script("common/scripted_guis/te_ship_construction_sguis.txt")
        self.assertIn("is_shown = { NOT = { has_variable = te_ship_construction_used_fresh } }", sgui)
        self.assertIn("name = te_ship_construction_used_fresh days = 7", sgui)
        self.assertIn("name = te_ship_construction_used value = scope:te_ship_used days = 14", sgui,
                      "the figure outlives the refresh, or the box blinks")

    def test_the_widget_reads_the_usage_only_as_it_sends_it(self):
        lines = [line.strip() for line in GUI["te_systems_window.gui"].splitlines()
                 if USAGE in line and not line.strip().startswith("#")]
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("on_finish = "), "any other property is worked out all the time")
        self.assertIn(f"GetScriptedGui('{REFRESH_SGUI}').Execute(", lines[0])

    def test_the_tooltip_is_vanillas_with_the_age_of_the_figure(self):
        vanilla = json.loads((ROOT / "vanilla_parsed/localization_english.json").read_text(encoding="utf-8"))
        vanilla = vanilla.get("localization", vanilla)
        self.assertEqual(LOC[TOOLTIP_KEY].replace(AGE_LINE, ""), vanilla[TOOLTIP_KEY].replace("\n", "\\n"))
        self.assertIn(AGE_LINE, LOC[TOOLTIP_KEY])

    def test_the_ships_tab_keeps_used_of_total(self):
        panel = GUI["production_methods.gui"]
        self.assertIn(f'text = "{PANEL_KEY}"', panel)
        self.assertNotIn('text = "SHIP_CONSTRUCTION_VALUE"', panel,
                         "vanilla's key now reads the total alone; the tab would lose the figure in use")
        for key in USED_FIGURE_KEYS:
            self.assertIn(f"'{key}'", LOC[USED_OF_TOTAL_KEY], "used/total: the figure in use, then the total")
        self.assertIn("'TE_SHIP_CONSTRUCTION_TOTAL_N'", LOC[USED_OF_TOTAL_KEY])
        # Vanilla's SHIP_CONSTRUCTION_VALUE, with the mod's key in place of the one overridden.
        self.assertEqual(LOC[PANEL_KEY], "[SelectLocalization(Country.IsShipConstructionPaused, "
                                         f"'CONSTRUCTION_DURATION_PAUSED', '{USED_OF_TOTAL_KEY}')]")

    def test_nothing_always_shown_reads_the_usage(self):
        """A second always-shown place for the usage would bring the cost back."""
        keys_with_usage = {key for key, value in LOC.items() if USAGE in value}
        self.assertEqual(keys_with_usage, {USED_OF_TOTAL_KEY, TOOLTIP_KEY} | USED_FIGURE_KEYS)
        for key in USED_FIGURE_KEYS:
            with self.subTest(spliced=key):
                self.assertEqual({k for k, value in LOC.items() if key in value and k != key}, {USED_OF_TOTAL_KEY})
        for name, text in GUI.items():
            with self.subTest(gui=name):
                if name != "te_systems_window.gui":
                    self.assertNotIn(USAGE, text)
                self.assertNotIn(USED_OF_TOTAL_KEY, text)
                if name != "production_methods.gui":
                    self.assertNotIn(PANEL_KEY, text)


if __name__ == "__main__":
    unittest.main()
