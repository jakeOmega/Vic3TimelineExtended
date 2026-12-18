"""Tests for hidden_trigger_scope_audit (#2323): a scope saved inside a
`hidden_trigger` and read outside it, which the tooltip's pass does not have.

Run: python3 -m pytest test_hidden_trigger_scope_audit.py -q
"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from hidden_trigger_scope_audit import audit, hidden_saved_scope_reads, main, scan_texts

ROOT = Path(__file__).resolve().parent
TRIGGERS = "common/scripted_triggers/t.txt"
BUTTONS = "common/scripted_buttons/b.txt"

# `nd_can_back_crisis` as it was before #2320's fix, cut to the shape.
OLD_BACK_GATE = """nd_can_back_crisis = {
	hidden_trigger = {
		save_temporary_scope_as = nd_bk_backer
		$TARGET$ = { var:nd_crisis_opponent ?= { save_temporary_scope_as = nd_bk_issuer } }
	}
	custom_tooltip = {
		text = nd_back_need_threat_tt
		exists = scope:nd_bk_issuer
	}
	NOT = { $TARGET$ = { nd_is_guaranteed_by = { GUARANTOR = scope:nd_bk_backer } } }
}
"""


def flags(texts):
    return scan_texts(texts)[0]


def names(texts):
    return [(f.file, f.line, f.scope) for f in flags(texts) if not f.exemption]


class BlockCheckTests(unittest.TestCase):
    """One block, no calls followed: the checker #2320's test began with."""

    def test_flags_the_old_shape(self):
        self.assertEqual(hidden_saved_scope_reads(OLD_BACK_GATE), {"nd_bk_backer", "nd_bk_issuer"})

    def test_reads_inside_the_hidden_trigger_are_fine(self):
        body = """
            hidden_trigger = { save_temporary_scope_as = a  scope:a = { always = yes } }
            custom_tooltip = { text = x  always = yes }
        """
        self.assertEqual(hidden_saved_scope_reads(body), set())

    def test_a_scope_saved_outside_too_is_not_flagged(self):
        # Not this check's question: whether a save outside hidden_trigger
        # survives the tooltip's pass is unverified (#2320).
        body = """
            save_temporary_scope_as = a
            hidden_trigger = { save_temporary_scope_as = a }
            custom_tooltip = { text = x  scope:a = { always = yes } }
        """
        self.assertEqual(hidden_saved_scope_reads(body), set())

    def test_a_chained_read_counts(self):
        body = """
            hidden_trigger = { save_temporary_scope_as = iss }
            NOT = { var:x = scope:iss.var:nd_crisis_id }
        """
        self.assertEqual(hidden_saved_scope_reads(body), {"iss"})

    def test_save_scope_as_counts_and_a_nested_hidden_trigger_is_inside(self):
        body = """
            hidden_trigger = { OR = { hidden_trigger = { save_scope_as = a } } scope:a = { always = yes } }
            exists = scope:a
        """
        self.assertEqual(hidden_saved_scope_reads(body), {"a"})

    def test_comments_are_not_reads_and_quoted_expressions_are(self):
        body = """
            hidden_trigger = { save_temporary_scope_as = a save_temporary_scope_as = b }
            # exists = scope:a
            "scope:b.gdp" > 1
        """
        self.assertEqual(hidden_saved_scope_reads(body), {"b"})

    def test_a_name_with_a_parameter_is_not_judged(self):
        body = """
            hidden_trigger = { save_temporary_scope_as = who_$TAG$ save_temporary_scope_as = $NAME$ }
            exists = scope:who_$TAG$
            exists = scope:who_
        """
        self.assertEqual(hidden_saved_scope_reads(body), set())


class ScanTests(unittest.TestCase):
    def test_the_old_back_gate_with_lines(self):
        found = flags({TRIGGERS: OLD_BACK_GATE})
        self.assertEqual([(f.line, f.scope, f.saved) for f in found],
                         [(8, "nd_bk_issuer", "line 4"), (10, "nd_bk_backer", "line 3")])
        self.assertIn("nd_can_back_crisis: `scope:nd_bk_issuer` is read outside", found[0].message)

    def test_a_block_is_judged_on_its_own(self):
        # `visible` saves its own copy outside a hidden_trigger; that does not
        # clear `possible`. The effect's limit is a block of its own too.
        text = """b = {
	possible = {
		hidden_trigger = { save_temporary_scope_as = a }
		exists = scope:a
	}
	visible = {
		save_temporary_scope_as = a
		exists = scope:a
	}
	effect = {
		save_scope_as = c
		if = {
			limit = { hidden_trigger = { save_temporary_scope_as = c } exists = scope:c }
		}
	}
}
"""
        self.assertEqual(names({BUTTONS: text}), [(BUTTONS, 4, "a"), (BUTTONS, 13, "c")])
        self.assertEqual([f.block for f in flags({BUTTONS: text})], ["possible", "limit"])

    def test_an_entitys_direct_child_is_the_block_where_no_key_is_known(self):
        text = """je = {
	some_new_trigger_field = {
		any_scope_state = { hidden_trigger = { save_temporary_scope_as = a } }
		exists = scope:a
	}
	immediate = { scope:a = { add_treasury = 1 } }
}
"""
        self.assertEqual(names({"common/journal_entries/j.txt": text}), [("common/journal_entries/j.txt", 4, "a")])

    def test_a_save_in_a_trigger_called_inside_the_hidden_trigger(self):
        triggers = "saver = { owner = { save_temporary_scope_as = a } }\nmid = { saver = yes }\n"
        text = "b = {\n\tpossible = {\n\t\thidden_trigger = { mid = yes }\n\t\texists = scope:a\n\t}\n}\n"
        found = flags({TRIGGERS: triggers, BUTTONS: text})
        self.assertEqual([(f.file, f.line, f.scope, f.saved) for f in found], [(BUTTONS, 4, "a", "in `saver`")])
        # Called outside as well, the save is outside too: not judged.
        text = text.replace("exists = scope:a", "saver = yes\n\t\texists = scope:a")
        self.assertEqual(names({TRIGGERS: triggers, BUTTONS: text}), [])

    def test_a_read_in_a_trigger_called_outside_is_flagged_at_the_call(self):
        triggers = "reader = { deep = { X = 1 } }\ndeep = { exists = scope:a }\n"
        text = ("b = {\n\tpossible = {\n\t\thidden_trigger = { save_temporary_scope_as = a }\n"
                "\t\tcustom_tooltip = {\n\t\t\ttext = x\n\t\t\treader = yes\n\t\t}\n\t}\n}\n")
        found = flags({TRIGGERS: triggers, BUTTONS: text})
        self.assertEqual([(f.file, f.line, f.scope, f.via) for f in found], [(BUTTONS, 6, "a", "deep")])

    def test_a_called_triggers_own_hidden_trigger_reaches_a_block_with_none(self):
        triggers = "carrier = {\n\thidden_trigger = { save_temporary_scope_as = a }\n\talways = yes\n}\n"
        text = "b = {\n\tpossible = {\n\t\tcarrier = yes\n\t\texists = scope:a\n\t}\n}\n"
        self.assertEqual(names({TRIGGERS: triggers, BUTTONS: text}), [(BUTTONS, 4, "a")])

    def test_a_flag_in_a_called_trigger_is_reported_there_only(self):
        triggers = "bad = {\n\thidden_trigger = { save_temporary_scope_as = a }\n\texists = scope:a\n}\n"
        text = "b = {\n\tpossible = { bad = yes }\n\tvisible = { hidden_trigger = { always = yes } bad = yes }\n}\n"
        self.assertEqual(names({TRIGGERS: triggers, BUTTONS: text}), [(TRIGGERS, 3, "a")])

    def test_recursive_triggers_end(self):
        triggers = ("ping = {\n\thidden_trigger = { save_temporary_scope_as = a pong = yes }\n\tpong = yes\n}\n"
                    "pong = { ping = yes exists = scope:a }\n")
        self.assertEqual({f.scope for f in flags({TRIGGERS: triggers})}, {"a"})

    def test_reviewed_on_the_read_line_or_the_save_line(self):
        on_read = OLD_BACK_GATE.replace("exists = scope:nd_bk_issuer",
                                        "exists = scope:nd_bk_issuer # REVIEWED 2026-12-18 (hidden_scope): why")
        self.assertEqual(names({TRIGGERS: on_read}), [(TRIGGERS, 10, "nd_bk_backer")])
        on_save = OLD_BACK_GATE.replace("save_temporary_scope_as = nd_bk_backer",
                                        "save_temporary_scope_as = nd_bk_backer # REVIEWED 2026-12-18 (hidden_scope): why")
        self.assertEqual(names({TRIGGERS: on_save}), [(TRIGGERS, 8, "nd_bk_issuer")])
        # Another audit's tag does not suppress it.
        other = OLD_BACK_GATE.replace("exists = scope:nd_bk_issuer",
                                      "exists = scope:nd_bk_issuer # REVIEWED 2026-12-18 (treaty_scope): why")
        self.assertEqual(len(names({TRIGGERS: other})), 2)

    def test_a_file_with_neither_a_hidden_trigger_nor_a_carrier_is_not_opened(self):
        _, blocks = scan_texts({TRIGGERS: "t = { always = yes }\n", "events/e.txt": "e.1 = { trigger = { t = yes } }\n"})
        self.assertEqual(blocks, 1)


class CommandLineTests(unittest.TestCase):
    def run_main(self, root):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["--strict", "--mod-path", str(root)])
        return code, out.getvalue()

    def test_strict_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / TRIGGERS
            path.parent.mkdir(parents=True)
            (Path(tmp) / "events").mkdir()
            path.write_text("\ufeff" + OLD_BACK_GATE, encoding="utf-8")
            code, out = self.run_main(tmp)
            self.assertEqual(code, 1)
            self.assertIn(f"{TRIGGERS}:8: nd_can_back_crisis: `scope:nd_bk_issuer`", out)
            path.write_text("\ufeff" + OLD_BACK_GATE.replace("scope:nd_bk_", "scope:other_"), encoding="utf-8")
            code, out = self.run_main(tmp)
            self.assertEqual(code, 0)
            self.assertIn("0 scopes saved inside a hidden_trigger", out)

    def test_the_mod_is_clean(self):
        result = audit(ROOT)
        self.assertEqual([f"{f.file}:{f.line}: {f.message}" for f in result.unreviewed], [])
        # It read something: every scripted trigger and each block holding a hidden_trigger.
        self.assertGreater(result.blocks, 1000)


if __name__ == "__main__":
    unittest.main()
