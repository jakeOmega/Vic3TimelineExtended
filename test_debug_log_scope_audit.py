"""Unit tests for debug_log_scope_audit (#2315)."""
from __future__ import annotations

import unittest

from debug_log_scope_audit import SavedScopeReads, audit, scan_text
from delayed_event_trigger_audit import parse

DEFS = """
plain = { value = var:x }
direct = { value = 1 subtract = scope:before }
through = { value = 2 if = { limit = { some_trigger = yes } add = 1 } }
some_trigger = { exists = scope:suspect }
nested = { value = direct min = 0 }
own = { value = 0 every_scope_state = { save_temporary_scope_as = st add = scope:st.var:n } }
loop_a = { value = loop_b }
loop_b = { value = loop_a add = scope:deep }
"""


def scan(*lines: str):
    reads = SavedScopeReads({n.key: n for n in parse(DEFS)})
    return scan_text("e = {\n" + "\n".join(lines) + "\n}\n", "f.txt", reads)


def log(expr: str, tail: str = "") -> str:
    return f'\tdebug_log = "TE_X a=[{expr}|0] date=[TimeKeeper.GetCurrentDate.GetString]"{tail}'


class ScriptValues(unittest.TestCase):
    def test_a_direct_read_is_flagged(self):
        result = scan(log("SCOPE.ScriptValue('direct')"))
        self.assertEqual([(f.line, "scope:before" in f.message) for f in result.flags], [(2, True)])
        self.assertTrue(result.failed)

    def test_a_read_through_a_value_or_a_trigger_is_flagged(self):
        self.assertIn("through `direct`", scan(log("THIS.ScriptValue('nested')")).flags[0].message)
        self.assertIn("through `some_trigger`", scan(log("SCOPE.ScriptValue('through')")).flags[0].message)

    def test_a_cycle_ends_and_is_read_whole_from_either_side(self):
        for name in ("loop_a", "loop_b"):
            self.assertIn("scope:deep", scan(log(f"SCOPE.ScriptValue('{name}')")).flags[0].message)

    def test_no_saved_scope_no_flag(self):
        for value in ("plain", "own", "unknown_value"):
            self.assertEqual(scan(log(f"SCOPE.ScriptValue('{value}')")).flags, [], value)

    def test_a_staged_global_is_fine(self):
        self.assertEqual(scan(log("GetGlobalVariable('staged').GetValue")).flags, [])

    def test_only_debug_log_strings_are_read(self):
        self.assertEqual(scan("\t# " + log("SCOPE.ScriptValue('direct')").strip(),
                              "\tcustom_tooltip = \"[SCOPE.ScriptValue('direct')]\"").flags, [])


class Companies(unittest.TestCase):
    def test_a_company_name_is_flagged_and_a_country_name_is_not(self):
        self.assertEqual(len(scan(log("SCOPE.sCompany('firm').GetNameNoFormatting")).flags), 1)
        self.assertEqual(scan(log("SCOPE.sCountry('host').GetNameNoFormatting")).flags, [])


class Comments(unittest.TestCase):
    TAG = " # REVIEWED 2026-12-22 (debug_log_scope): why"

    def test_the_comment_exempts(self):
        result = scan(log("SCOPE.ScriptValue('direct')", self.TAG))
        self.assertEqual((len(result.exemptions), result.failed), (1, False))

    def test_a_comment_on_a_sound_line_is_stale(self):
        self.assertEqual(len(scan(log("SCOPE.ScriptValue('plain')", self.TAG)).stale), 1)

    def test_a_plain_comment_does_not_exempt(self):
        self.assertTrue(scan(log("SCOPE.ScriptValue('direct')", " # REVIEWED 2026-12-22: why")).failed)


class Repository(unittest.TestCase):
    def test_the_mod_is_clean(self):
        self.assertEqual([f"{f.file}:{f.line}: {f.message}" for f in audit().failing if hasattr(f, "message")], [])


if __name__ == "__main__":
    unittest.main()
