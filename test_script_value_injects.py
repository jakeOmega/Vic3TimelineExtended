"""No INJECT into a script value, and vanilla's steps kept where the mod extends one.

The engine replaces a script value with the block an INJECT gives it: with one
false `if` INJECTed, wanted_army_size_script_value read 0 for every AI (in game,
2026-12-23). So the mod restates vanilla's value as a bare definition, in a file
that sorts after vanilla's, and adds its own steps last.

Vanilla is read from the committed vanilla_parsed/ snapshot. When a vanilla patch
changes one of these values, restate the new one from the game's files.

Run: python3 -m unittest test_script_value_injects -v
"""

import json
import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
SCRIPT_VALUES = ROOT / "common/script_values"
# value: (our file, vanilla's file)
EXTENDED = {
    "wanted_army_size_script_value": ("zz_te_ai_army_size.txt", "ai_script_values.txt"),
    "war_support_from_journal_entries": ("zz_te_war_support_injections.txt", "war_support_values.txt"),
    "ai_power_bloc_identity_score": ("modified.txt", "01_power_bloc_values.txt"),
    "ai_power_bloc_identity_score_treaties": ("modified.txt", "01_power_bloc_values.txt"),
}


def entries(value):
    return value if value and isinstance(value[0], list) else [value]


class ScriptValueInjectTest(unittest.TestCase):
    def test_no_script_value_is_injected(self):
        found = [f"{p.name}: {m}" for p in sorted(SCRIPT_VALUES.glob("*.txt"))
                 for m in re.findall(r"^(?:TRY_)?INJECT(?:_OR_CREATE)?:\w+", p.read_text(encoding="utf-8-sig"), re.M)]
        self.assertEqual(found, [], "an INJECT replaces a script value: restate vanilla's")

    def test_each_copy_opens_with_vanillas_steps(self):
        vanilla = json.loads((ROOT / "vanilla_parsed/common/script_values.json").read_text(encoding="utf-8"))
        for name, (ours, theirs) in EXTENDED.items():
            parser = ParadoxFileParser()
            parser.parse_file(str(SCRIPT_VALUES / ours), apply_directives=False)
            value = json.loads(json.dumps(parser.data[name]))[1]
            with self.subTest(name):
                self.assertGreater(ours, theirs, "the copy read last wins")
                for key, steps in vanilla[name][1].items():
                    kept = entries(steps)
                    self.assertEqual(entries(value[key])[:len(kept)], kept, f"vanilla's `{key}` changed: restate it")


if __name__ == "__main__":
    unittest.main()
