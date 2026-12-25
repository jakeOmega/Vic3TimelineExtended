"""Unit tests for relations_link_audit: which `relations:` forms it flags."""
import unittest

from relations_link_audit import PENDING, audit, scan_text


class Forms(unittest.TestCase):
    def flagged(self, line, path="common/x.txt"):
        return [f for f in scan_text(line, path) if not f.exemption]

    def test_forms_that_read_zero_or_do_not_parse(self):
        for line in ("scope:x.relations:this >= 20", "ROOT.relations:THIS >= 20", "$TARGET$.relations:this < 0",
                     "scope:x.relations:prev = 0", "scope:x.var:y.relations:this >= 0",
                     "scope:source_country.relations:target_country > 0", "relations:scope:x >= 20",
                     "c:URU.relations:c:BRZ > 0", "relations:this > 0"):
            self.assertEqual(len(self.flagged(line)), 1, line)

    def test_forms_the_game_reads_right(self):
        for line in ('"relations(scope:x)" >= 20', "scope:x.relations:root >= 20", "relations:ROOT < 0",
                     "scope:x = { relations:prev >= 20 }", "# scope:x.relations:this",
                     "increase_relations = yes"):
            self.assertEqual(self.flagged(line), [], line)

    def test_each_side_of_a_comparison_counts(self):
        self.assertEqual(len(self.flagged("a.relations:this = b.relations:this")), 2)

    def test_reviewed_comment_suppresses(self):
        self.assertEqual(self.flagged("a.relations:this > 0 # REVIEWED 2026-12-25: why"), [])

    def test_pending_files_are_listed_but_do_not_fail(self):
        for path in PENDING:
            self.assertEqual(self.flagged("a.relations:this > 0", path), [])
            self.assertEqual(len(scan_text("a.relations:this > 0", path)), 1)

    def test_the_mod_has_none(self):
        self.assertEqual([(f.file, f.line) for f in audit().unreviewed], [])


if __name__ == "__main__":
    unittest.main()
