"""scripts/refresh_branch.py: what it settles, what it leaves, and what it calls lost.

The end-to-end cases run in small scratch repositories.
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts"))

import refresh_branch as rb  # noqa: E402
from refresh_branch import Hunk  # noqa: E402

LOC = "localization/english/te_x_l_english.yml"


def loc(*rows):
    return [f' {key}:0 "{text}"\n' for key, text in rows]


class HunkRules(unittest.TestCase):
    def test_loc_keys_both_sides_added(self):
        hunk = Hunk(loc(("a", "1"), ("b2", "ours")), loc(("a", "1")), loc(("a", "1"), ("b1", "main")))
        self.assertEqual(rb.merge_keyed(hunk, rb.LOC_KEY_RE),
                         loc(("a", "1"), ("b2", "ours"), ("b1", "main")))

    def test_one_side_edits_and_the_other_deletes_another_key(self):
        hunk = Hunk(loc(("a", "new"), ("b", "1")), loc(("a", "1"), ("b", "1")), loc(("a", "1")))
        self.assertEqual(rb.merge_keyed(hunk, rb.LOC_KEY_RE), loc(("a", "new")))

    def test_a_key_both_changed_differently_is_left(self):
        hunk = Hunk(loc(("a", "x")), loc(("a", "1")), loc(("a", "y")))
        self.assertIsNone(rb.merge_keyed(hunk, rb.LOC_KEY_RE))

    def test_a_key_one_side_deleted_and_the_other_changed_is_left(self):
        self.assertIsNone(rb.merge_keyed(Hunk([], loc(("a", "1")), loc(("a", "y"))), rb.LOC_KEY_RE))

    def test_a_section_comment_is_left(self):
        hunk = Hunk(["# NEW\n"] + loc(("a", "1")), [], loc(("b", "1")))
        self.assertIsNone(rb.merge_keyed(hunk, rb.LOC_KEY_RE))

    def test_a_translation_record_stays_whole(self):
        record = lambda k: [f' "{k}": {{\n', f'  "en": "{k}"\n', " },\n"]     # noqa: E731
        self.assertEqual(rb.merge_keyed(Hunk(record("a"), [], record("b")), rb.TM_KEY_RE),
                         record("a") + record("b"))

    def test_markdown_keeps_both_additions_and_leaves_edits(self):
        self.assertEqual(rb.merge_appends(Hunk(["## B\n"], [], ["## A\n"])), ["## A\n", "\n", "## B\n"])
        self.assertEqual(rb.merge_appends(Hunk(["- b\n"], [], ["- a\n"])), ["- a\n", "- b\n"])
        self.assertIsNone(rb.merge_appends(Hunk(["x\n"], ["y\n"], ["z\n"])))

    def test_json_that_would_not_parse_is_left(self):
        base = b'{\n "a": {\n  "en": "a"\n }\n}\n'
        ours = b'{\n "a": {\n  "en": "a"\n },\n "b": {\n  "en": "b"\n }\n}\n'
        theirs = b'{\n "a": {\n  "en": "a"\n },\n "c": {\n  "en": "c"\n }\n}\n'
        data, _ = rb.settle("i18n/german/tm/x.json", ours, base, theirs)
        self.assertTrue(data is None or set(json.loads(data)) == {"a", "b", "c"})


class LostLines(unittest.TestCase):
    def compare(self, base, ours, theirs, result):
        return rb.compare_lines(*(rb._lines("\n".join(x).encode()) for x in (base, ours, theirs, result)))

    def test_lost_and_back(self):
        self.assertEqual(self.compare(["keep", "gone"], ["keep", "gone", "mine"], ["keep"], ["keep", "gone"]),
                         (["mine"], ["gone"]))

    def test_a_good_merge_is_silent(self):
        self.assertEqual(self.compare(["keep", "gone"], ["keep", "gone", "mine"], ["keep", "main's"],
                                      ["keep", "mine", "main's"]), ([], []))


    def test_a_pdf_is_not_text(self):
        self.assertTrue(rb.is_binary(b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n"))
        self.assertFalse(rb.is_binary("caf\u00e9\n".encode()))


class EndToEnd(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = rb.Repo(tmp.name)
        self.git("init", "-q", "-b", "main")
        for key, value in (("user.name", "t"), ("user.email", "t@example.com"), ("commit.gpgsign", "false")):
            self.git("config", key, value)

    def git(self, *args):
        return self.repo.out(*args)

    def commit(self, **files):
        for name, text in files.items():
            path = self.repo.path(self.names.get(name, name))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")

    names = {"loc": LOC, "script": "common/a.txt", "other": "common/b.txt", "doc": "docs/a.md",
             "gen": "common/gen.txt"}

    def refresh(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = rb.main(["--base", "main", "--no-fetch", *args], root=self.repo.root)
        return code, out.getvalue()

    def read(self, name):
        with open(self.repo.path(self.names[name]), encoding="utf-8") as fh:
            return fh.read()

    def test_settles_loc_and_docs_and_commits(self):
        head = "l_english:\n"
        self.commit(loc=head + "".join(loc(("a", "1"))), doc="# T\n", other="old = yes\n")
        self.git("checkout", "-q", "-b", "work")
        self.commit(loc=head + "".join(loc(("a", "1"), ("b", "ours"))), doc="# T\n\n## Ours\n")
        self.git("checkout", "-q", "main")
        self.commit(loc=head + "".join(loc(("a", "1"), ("c", "main"))), doc="# T\n\n## Main\n", other="new = yes\n")
        self.git("checkout", "-q", "work")
        code, out = self.refresh("--trailer", "Signed: me")
        self.assertEqual(code, 0, out)
        self.assertIn('b:0 "ours"', self.read("loc"))
        self.assertIn('c:0 "main"', self.read("loc"))
        self.assertIn("## Main", self.read("doc"))
        self.assertIn("## Ours", self.read("doc"))
        self.assertEqual(len(self.git("log", "-1", "--format=%P").split()), 2)
        self.assertIn("Signed: me", self.git("log", "-1", "--format=%B"))
        self.assertEqual(self.refresh()[0], 0, "a second run has nothing to do")

    def test_leaves_script_then_continues_and_stops_on_a_lost_line(self):
        self.commit(script="alpha = 1\n", other="old = yes\n")
        self.git("checkout", "-q", "-b", "work")
        self.commit(script="alpha = 2\n")
        self.git("checkout", "-q", "main")
        self.commit(script="alpha = 3\nadded_on_main = yes\n")
        self.git("checkout", "-q", "work")
        code, out = self.refresh()
        self.assertEqual(code, 1)
        self.assertIn("common/a.txt", out)
        self.assertIn("<<<<<<<", self.read("script"))
        self.assertEqual(self.refresh("--continue")[0], 1, "still unresolved")
        with open(self.repo.path("common/a.txt"), "w") as fh:
            fh.write("alpha = 2\n")
        self.git("add", "-A")
        code, out = self.refresh("--continue")
        self.assertEqual(code, 1)
        self.assertIn("added_on_main = yes", out)
        self.assertTrue(self.repo.merging())
        with open(self.repo.path("common/a.txt"), "w") as fh:
            fh.write("alpha = 2\nadded_on_main = yes\n")
        self.git("add", "-A")
        code, out = self.refresh("--continue", "--accept-findings")
        self.assertEqual(code, 0, out)
        self.assertFalse(self.repo.merging())

    def test_another_generators_file_waits_for_its_generator(self):
        head = "# AUTO-GENERATED by scripts/generators/gen_x.py\n"
        self.commit(gen=head + "one\n")
        self.git("checkout", "-q", "-b", "work")
        self.commit(gen=head + "ours\n")
        self.git("checkout", "-q", "main")
        self.commit(gen=head + "main\n")
        self.git("checkout", "-q", "work")
        code, out = self.refresh()
        self.assertEqual(code, 1)
        self.assertIn("gen_x.py", out)
        self.assertEqual(self.read("gen"), head + "main\n")

    def test_check_names_a_file_an_earlier_merge_reverted(self):
        self.commit(script="alpha = 1\n", other="old = yes\n")
        self.git("checkout", "-q", "-b", "work")
        self.commit(script="alpha = 2\n")
        self.git("checkout", "-q", "main")
        self.commit(other="new = yes\n")
        self.git("checkout", "-q", "work")
        self.git("merge", "-q", "-s", "ours", "-m", "bad", "main")
        code, out = self.refresh("--check")
        self.assertEqual(code, 1)
        self.assertIn("common/b.txt", out)
        self.assertEqual(self.refresh()[0], 1, "with nothing to merge, it still looks")

    def test_refuses_uncommitted_changes(self):
        self.commit(script="alpha = 1\n")
        with open(self.repo.path("common/a.txt"), "w") as fh:
            fh.write("alpha = 2\n")
        self.assertEqual(self.refresh()[0], 2)

    def test_rebuild_table_names_files_that_exist(self):
        real = subprocess.run(("git", "ls-files"), cwd=rb.REPO_ROOT, capture_output=True, text=True).stdout.split("\n")
        for globs, argv in rb.REBUILD:
            for path in (*globs, argv[0]):
                self.assertIn(path, real)


if __name__ == "__main__":
    unittest.main()
