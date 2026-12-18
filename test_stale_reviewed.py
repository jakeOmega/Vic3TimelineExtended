"""scripts/analysis/stale_reviewed.py (#1750): which plain `# REVIEWED` comments no plain-form audit reads."""
import os
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "scripts", "analysis"))

import stale_reviewed as S  # noqa: E402


def _flag(date, rationale, tag=""):
    return SimpleNamespace(exemption={"date": date, "tag": tag, "rationale": rationale})


class StaleReviewedTest(unittest.TestCase):
    def test_only_the_plain_form_is_listed(self):
        self.assertIsNotNone(S.PLAIN_RE.search("x = 1 # REVIEWED 2026-01-02: why"))
        self.assertIsNone(S.PLAIN_RE.search("x = 1 # REVIEWED 2026-01-02 (some_tag): why"))

    def test_a_comment_is_read_when_an_exemption_carries_its_date_and_rationale(self):
        result = SimpleNamespace(exemptions=[_flag("2026-01-02", "kept  on\tpurpose"),
                                             _flag("2026-01-03", "tagged", tag="x")])
        read = S.consumed([result])
        self.assertEqual(read, {("2026-01-02", "kept on purpose")})
        comments = [S.Comment("a.txt", 1, "2026-01-02", "kept on purpose"),
                    S.Comment("a.txt", 9, "2026-01-03", "tagged"),
                    S.Comment("b.txt", 4, "2026-01-02", "another reason")]
        self.assertEqual([(c.file, c.line) for c in S.stale(comments, read)], [("a.txt", 9), ("b.txt", 4)])

    def test_event_balance_comments_are_left_out(self):
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "events"))
            with open(os.path.join(td, "events", "e.txt"), "w", encoding="utf-8") as fh:
                fh.write("# REVIEWED 2026-01-01: above the opener\n"
                         "e.1 = { # REVIEWED 2026-01-01: on the opener\n"
                         "\tx = 1 # REVIEWED 2026-01-01: inside\n"
                         "}\n")
            subprocess.run(["git", "init", "-q", td], check=True)
            subprocess.run(["git", "-C", td, "add", "."], check=True)
            found = S.plain_comments(td)
        self.assertEqual([(c.file, c.line, c.rationale) for c in found], [("events/e.txt", 3, "inside")])

    def test_the_audits_it_runs_take_the_plain_form(self):
        names = {a.name for a in S.plain_audits()}
        self.assertIn("orphaned_event_audit", names)
        self.assertTrue(set(S.NOT_RUN) <= names)
        for audit in S.plain_audits():
            self.assertTrue(not audit.tags or "" in audit.tags, audit.name)


if __name__ == "__main__":
    unittest.main()
