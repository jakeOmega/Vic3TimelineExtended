"""A scripted trigger and a script value never share a name.

Both can stand on the left of `name = yes` or `name > 0` where a trigger is read, and the engine takes the value: the
call then logs "Left side and right side during comparison were of different types (left was 'value', right was
'boolean')" and does not pass. Keep the Peace's AI request failed that way every quarter of a 64-year run
(te_pa_fv_peace_open, a price term and the request's own condition, 2026-12-01), and nothing offline noticed.

An effect and a value may share a name: an effect is never read where a value could be.
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

import scripted_effect_budget as budget  # noqa: E402

_TOP = re.compile(r"[{}]|(?:^|(?<=[\s}]))([A-Za-z_][A-Za-z0-9_.\-]*)\s*=")


def top_level_names(folder: str) -> dict[str, str]:
    """Name -> the file that defines it, for every top-level key of every file in a `common/` folder."""
    found: dict[str, str] = {}
    for path in sorted((ROOT / "common" / folder).glob("*.txt")):
        text = budget.strip(path.read_text(encoding="utf-8-sig", errors="replace").lstrip("﻿"))
        depth = 0
        for match in _TOP.finditer(text):
            token = match.group(0)
            if token == "{":
                depth += 1
            elif token == "}":
                depth -= 1
            elif depth == 0:
                found.setdefault(match.group(1), path.name)
    return found


class NameCollisions(unittest.TestCase):
    def test_no_trigger_shares_a_name_with_a_value(self):
        triggers = top_level_names("scripted_triggers")
        values = top_level_names("script_values")
        self.assertGreater(len(triggers), 1000)
        self.assertGreater(len(values), 1000)
        shared = sorted(set(triggers) & set(values))
        self.assertEqual(shared, [], "a scripted trigger and a script value share a name: " + ", ".join(
            f"{name} ({triggers[name]} and {values[name]})" for name in shared))

    def test_the_scan_sees_a_value_written_without_braces(self):
        # te_x = 0.5 is as much a definition as te_x = { value = 0.5 }: the collision that got through was of this kind
        self.assertIn("te_pa_favor_max", top_level_names("script_values"))


if __name__ == "__main__":
    unittest.main()
