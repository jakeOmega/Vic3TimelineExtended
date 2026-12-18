"""The mod's fix for vanilla's royalist movement type names, and the signal to remove it.

Vanilla's two royalist movement types put a data call in their type names:
movement_royalist_absolutist is "[COUNTRY.GetCustom('absolutist_or_tsarist_movement')] Movement",
and its _name key splices it. The engine draws a type's name as plain text, with no data
call evaluated (scripting_best_practices.md, "Entity Name Keys Render as Raw Text"), so
wherever it names the type it printed the call verbatim: the header of an effect tooltip
that enters the movement (an Absolutist organization's petition, te_pa_org.5, 2026-12-18)
and vanilla's state_pop_support_movement_royalist_* modifiers. The movement's own name
(_name) is read with COUNTRY supplied, which is where the Tsarist name belongs.

The mod makes the type names plain and moves the call into _name, in
localization/english/replace/timeline_extended_override_l_english.yml.

Vanilla is read from the committed vanilla_parsed/ snapshot, so after a vanilla patch
(python3 vanilla_parsed.py build) this fails once vanilla changes these keys: delete the
mod's four keys and the row in docs/vanilla/vanilla_known_bugs.md, "Vanilla bugs the mod
fixes", if vanilla fixed it, or restate _name if vanilla only reworded the call.

The last test holds every movement type, vanilla's and the mod's, to a type name with no
data call, so a new one does not draw the same raw header.

Run: python3 -m unittest test_vanilla_royalist_movement_names -v
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VANILLA_LOC = ROOT / "vanilla_parsed/localization_english.json"
VANILLA_MOVEMENTS = ROOT / "vanilla_parsed/common/political_movements.json"
MOD_MOVEMENTS = ROOT / "common/political_movements"
ENGLISH = ROOT / "localization/english"
OVERRIDE = ENGLISH / "replace/timeline_extended_override_l_english.yml"
KNOWN_BUGS = ROOT / "docs/vanilla/vanilla_known_bugs.md"
KEYS = ("movement_royalist_absolutist", "movement_royalist_constitutional")

_LINE = re.compile(r'^\s*([A-Za-z0-9_.\-]+):\d*\s*"(.*)"\s*$')
_ENTRY = re.compile(r"^(?:INJECT:|REPLACE:|TRY_INJECT:|REPLACE_OR_CREATE:)?([A-Za-z0-9_]+)\s*=\s*\{", re.M)


def loc(path):
    out = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        m = _LINE.match(line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def splice(text, table, depth=0):
    """Inline $key$ splices, as the engine does at load (a |q or other format suffix is dropped)."""
    if depth > 8:
        return text
    return re.sub(r"\$([A-Za-z0-9_.\-]+)(?:\|[^$]*)?\$",
                  lambda m: splice(table[m.group(1)], table, depth + 1) if m.group(1) in table else m.group(0),
                  text)


class TestRoyalistMovementNames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vanilla = json.loads(VANILLA_LOC.read_text(encoding="utf-8"))
        cls.override = loc(OVERRIDE)

    def test_vanilla_still_has_the_bug(self):
        for key in KEYS:
            with self.subTest(key=key):
                self.assertIn("[COUNTRY.", self.vanilla[key],
                              "vanilla's type name holds no data call now: delete the mod's fix and its row")
                self.assertEqual(self.vanilla[key + "_name"], f"${key}$",
                                 "vanilla's movement name no longer splices the type name: review the mod's fix")

    def test_the_type_names_are_plain(self):
        for key in KEYS:
            with self.subTest(key=key):
                self.assertNotIn("[", splice(self.override[key], {**self.vanilla, **self.override}))

    def test_the_movement_names_restate_vanilla(self):
        """_name keeps vanilla's call, so the Tsarist name still shows where COUNTRY is supplied."""
        for key in KEYS:
            with self.subTest(key=key):
                self.assertEqual(self.override[key + "_name"], self.vanilla[key])

    def test_known_bugs_row(self):
        text = KNOWN_BUGS.read_text(encoding="utf-8")
        for key in KEYS:
            self.assertIn(key, text)

    def test_no_movement_type_name_holds_a_data_call(self):
        """A type name is drawn as plain text, so a [ ] in it shows verbatim in a tooltip header."""
        table = dict(self.vanilla)
        for path in sorted(ENGLISH.glob("*.yml")):
            table.update(loc(path))
        table.update(self.override)
        types = set(json.loads(VANILLA_MOVEMENTS.read_text(encoding="utf-8")))
        for path in MOD_MOVEMENTS.glob("*.txt"):
            types.update(_ENTRY.findall(path.read_text(encoding="utf-8-sig")))
        self.assertTrue(types)
        for name in sorted(types):
            with self.subTest(movement=name):
                self.assertIn(name, table)
                self.assertNotIn("[", splice(table[name], table))


if __name__ == "__main__":
    unittest.main()
