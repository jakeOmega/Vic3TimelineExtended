"""No scripted trigger or scripted effect shares its name with a script value, the mod's or vanilla's.

A trigger: both can stand on the left of `name = yes` or `name > 0` where a trigger is read, and the engine takes the
value: the call then logs "Left side and right side during comparison were of different types (left was 'value', right
was 'boolean')" and does not pass. Keep the Peace's AI request failed that way every quarter of a 64-year run
(te_pa_fv_peace_open, a price term and the request's own condition, 2026-12-01), and nothing offline noticed.

An effect too, though it is never read where a value could be. The Regional Blocs refresh (#2505, 2026-12-10)
dissolved a bloc under the floor through `te_rb_each = { DO = te_rb_floor }`, and `te_rb_floor` was also the floor's
script value (te_rb_weights_generated.txt). The effect never ran. The engine logged only `Unknown effect N at
common/scripted_effects/te_rb_effects.txt:<line>`, once per launch at each `$DO$ = { N = n }` line of the dispatcher,
which an earlier triage had called harmless; the owner's 1961 save (2026-12-13) held every bloc's `te_rb_floor_n` at
the 0 its creation sets, with blocs at 0.4% of their country still standing (renamed `te_rb_floor_check`, #2612). The
five other effects that shared a value's name, all called `= yes`, were renamed the same day (#2614): whether that form
resolves to the effect was never read in game. `test_rb_blocs.py`'s NameClashTest checks the mod's effects against the
mod's values; this file adds vanilla's names, the triggers and the `INJECT:`-style directives.

Vanilla 1.15.3 defines 1,383 scripted effects, 1,024 scripted triggers and 822 script values and shares no name between
a value and either of the others. An effect and a trigger may share a name (vanilla's `assert` does): neither is read
where the other is. The rule: `docs/guides/scripting_best_practices.md` § "A Scripted Effect or Trigger Must Not Share
Its Name With a Script Value".
"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

import scripted_effect_budget as budget  # noqa: E402

_TOP = re.compile(r"[{}]|(?:^|(?<=[\s}]))([A-Za-z_][A-Za-z0-9_.\-:]*)\s*=")
_DIRECTIVE = re.compile(r"^(?:INJECT|REPLACE|TRY_INJECT|TRY_REPLACE|INJECT_OR_CREATE|REPLACE_OR_CREATE):")

# The committed parse of vanilla (vanilla_parsed.py), so CI needs no game install.
VANILLA = {
    "scripted_effects": ROOT / "vanilla_parsed" / "lookup" / "scripted_effects.json",
    "scripted_triggers": ROOT / "vanilla_parsed" / "lookup" / "scripted_triggers.json",
    "script_values": ROOT / "vanilla_parsed" / "common" / "script_values.json",
}


def _top_level_names_in(text: str) -> list[str]:
    names = []
    depth = 0
    for match in _TOP.finditer(budget.strip(text.lstrip("﻿"))):
        token = match.group(0)
        if token == "{":
            depth += 1
        elif token == "}":
            depth -= 1
        elif depth == 0:
            names.append(_DIRECTIVE.sub("", match.group(1)))
    return names


def top_level_names(folder: str) -> dict[str, str]:
    """Name -> the file that defines it, for every top-level key of every file in a `common/` folder."""
    found: dict[str, str] = {}
    for path in sorted((ROOT / "common" / folder).glob("*.txt")):
        for name in _top_level_names_in(path.read_text(encoding="utf-8-sig", errors="replace")):
            found.setdefault(name, path.name)
    return found


def vanilla_names(folder: str) -> dict[str, str]:
    return {name: "vanilla" for name in json.loads(VANILLA[folder].read_text(encoding="utf-8"))}


class NameCollisions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod_values = top_level_names("script_values")
        cls.values = {**vanilla_names("script_values"), **cls.mod_values}

    def _shared(self, folder: str) -> list[str]:
        """Each name the folder's definitions share with a script value, where the mod defines one side or both."""
        mod = top_level_names(folder)
        theirs = {**vanilla_names(folder), **mod}
        self.assertGreater(len(mod), 1000)
        names = (set(mod) & set(self.values)) | (set(theirs) & set(self.mod_values))
        return [f"{name} ({theirs[name]} and {self.values[name]})" for name in sorted(names)]

    def test_the_lists_are_read(self):
        # an empty list would pass every check below
        self.assertGreater(len(self.mod_values), 1000)
        for folder in VANILLA:
            self.assertGreater(len(vanilla_names(folder)), 500, folder)

    def test_no_trigger_shares_a_name_with_a_value(self):
        shared = self._shared("scripted_triggers")
        self.assertEqual(shared, [], "a scripted trigger and a script value share a name: " + ", ".join(shared))

    def test_no_effect_shares_a_name_with_a_value(self):
        shared = self._shared("scripted_effects")
        self.assertEqual(shared, [], "a scripted effect and a script value share a name (rename the effect for what "
                                     "it does): " + ", ".join(shared))

    def test_the_scan_sees_a_value_written_without_braces(self):
        # te_x = 0.5 is as much a definition as te_x = { value = 0.5 }: the collision that got through was of this kind
        self.assertIn("te_pa_favor_max", top_level_names("script_values"))

    def test_the_scan_reads_only_the_top_level(self):
        text = '﻿# te_x = { }\nte_a = {\n\tte_b = { }\n}\nINJECT:te_c = { x = "y = {" }\nte_d = 4\n'
        self.assertEqual(_top_level_names_in(text), ["te_a", "te_c", "te_d"])


if __name__ == "__main__":
    unittest.main()
