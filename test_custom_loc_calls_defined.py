"""Every GetCustom('entry') the mod's loc and GUI call names a customizable localization that exists.

The engine draws a call to a missing entry blank and logs nothing. That is how a custom
religion lost its name: common/customizable_localization/custom_religion.txt was deleted in
an unrelated commit in September 2025, and it was December 2026 before anyone saw it.

Vanilla's entries are not in the vanilla_parsed/ snapshot, so the ones vanilla's own loc
calls are read from there, and the rest the mod uses are listed in VANILLA_GUI_ONLY.

Run: python3 -m unittest test_custom_loc_calls_defined -v
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CUSTOM_LOC = ROOT / "common/customizable_localization"
RELIGIONS = ROOT / "common/religions/custom_religion.txt"
BUTTONS = ROOT / "common/scripted_buttons/timeline_extended_scripted_buttons.txt"
# Called by vanilla's law panel (gui/), which the mod's 00_te_law_effects.gui copies.
VANILLA_GUI_ONLY = {"enactment_phase_1", "enactment_phase_2"}

_CALL = re.compile(r"\bGetCustom\(\s*'([A-Za-z0-9_]+)'\s*\)")
_ENTRY = re.compile(r"^([A-Za-z0-9_]+)\s*=\s*\{", re.M)


def read(path):
    return path.read_text(encoding="utf-8-sig")


class TestCustomLocCalls(unittest.TestCase):
    def test_every_called_entry_exists(self):
        defined = {n for p in CUSTOM_LOC.glob("*.txt") for n in _ENTRY.findall(read(p))}
        vanilla = json.loads(read(ROOT / "vanilla_parsed/localization_english.json"))
        known = defined | VANILLA_GUI_ONLY | {n for v in vanilla.values() for n in _CALL.findall(v)}
        files = [*(ROOT / "localization/english").rglob("*.yml"), *(ROOT / "gui").rglob("*.gui")]
        calls = {(n, p.relative_to(ROOT).as_posix()) for p in files for n in _CALL.findall(read(p))}
        self.assertGreater(len(calls), 50)
        self.assertEqual(sorted(c for c in calls if c[0] not in known), [],
                         "GetCustom names an entry nothing defines: it draws blank")


class TestCustomReligionName(unittest.TestCase):
    def test_every_name_the_creator_offers_is_picked(self):
        entry = read(CUSTOM_LOC / "custom_religion_custom_loc.txt")
        offered = set(re.findall(r"name = (custom_religion_name_[a-z]+)_selected", read(BUTTONS)))
        picked = re.findall(r"has_variable = (custom_religion_name_[a-z]+)_selected \}\s*localization_key = (\w+)",
                            entry)
        self.assertGreater(len(offered), 1)
        self.assertEqual({(n, n) for n in offered}, set(picked))

    def test_every_custom_religion_draws_the_picked_name(self):
        loc = "\n".join(read(p) for p in (ROOT / "localization/english").rglob("*.yml"))
        for name in _ENTRY.findall(read(RELIGIONS)):
            with self.subTest(religion=name):
                self.assertRegex(loc, rf'(?m)^ {name}:\d* "\$custom_religion\$"')


if __name__ == "__main__":
    unittest.main()
