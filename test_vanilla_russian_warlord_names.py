"""The mod's fix for vanilla's two unnamed Russian warlord states, and the signal to remove it.

Vanilla's dynamic country names call the Green warlords at Vologda and Samara
rus_warlord_komi_peasant_republic and rus_warlord_orenburg_peasant_republic,
keys it never defines, so the country's name read the raw key (2026-12-25). The
mod defines both in
localization/english/replace/timeline_extended_override_l_english.yml.

Vanilla is read from the committed vanilla_parsed/ snapshot, so after a vanilla
patch (python3 vanilla_parsed.py build) this fails once vanilla defines a key:
delete the mod's copies and their row in docs/vanilla/vanilla_known_bugs.md,
"Vanilla bugs the mod fixes". The snapshot doesn't hold dynamic country names,
so a vanilla that switches to the keys it has must be spotted in the raw file.

Run: python3 -m unittest test_vanilla_russian_warlord_names -v
"""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VANILLA_LOC = ROOT / "vanilla_parsed/localization_english.json"
OVERRIDE = ROOT / "localization/english/replace/timeline_extended_override_l_english.yml"
KNOWN_BUGS = ROOT / "docs/vanilla/vanilla_known_bugs.md"
NAMES = {
    "rus_warlord_komi_peasant_republic": "Komi Peasant Republic",
    "rus_warlord_orenburg_peasant_republic": "Orenburg Peasant Republic",
}


class TestRussianWarlordNames(unittest.TestCase):
    def test_vanilla_still_lacks_the_keys(self):
        vanilla = json.loads(VANILLA_LOC.read_text(encoding="utf-8"))
        for key in NAMES:
            with self.subTest(key=key):
                self.assertNotIn(key, vanilla, "vanilla defines the key now: delete the mod's copy and its row")

    def test_the_mod_defines_them(self):
        override = OVERRIDE.read_text(encoding="utf-8-sig")
        for key, name in NAMES.items():
            with self.subTest(key=key):
                self.assertIn(f' {key}:0 "{name}"\n', override)

    def test_known_bugs_row(self):
        bugs = KNOWN_BUGS.read_text(encoding="utf-8")
        for key in NAMES:
            with self.subTest(key=key):
                self.assertIn(key, bugs)


if __name__ == "__main__":
    unittest.main()
