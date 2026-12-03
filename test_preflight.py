"""`scripts/preflight.py`: the checks it defines itself, and how it selects."""
import argparse
import os
import sys
import tempfile
import unittest
from unittest import mock

import scripts.preflight as preflight
import scripts.run_audits as run_audits

ROOT = os.path.dirname(os.path.abspath(__file__))


def ctx(changed=None):
    return preflight.Ctx(env=dict(os.environ), ci=False, changed=changed)


def args(**overrides):
    base = dict(only=[], skip=[], quick=False)
    base.update(overrides)
    return argparse.Namespace(**base)


class SelectionTests(unittest.TestCase):
    def test_ids_are_unique_and_distinct_from_groups(self):
        ids = [c.id for c in preflight.CHECKS]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids) & set(preflight.GROUPS), {"tests", "audits"})

    def test_default_runs_everything(self):
        self.assertEqual(preflight.select(args(), None), list(preflight.CHECKS))

    def test_quick_drops_only_the_suite(self):
        kept = {c.id for c in preflight.select(args(quick=True), None)}
        self.assertEqual({c.id for c in preflight.CHECKS} - kept, {"tests"})

    def test_only_and_skip_take_groups_and_ids(self):
        self.assertEqual({c.group for c in preflight.select(args(only=["docs"]), None)}, {"docs"})
        self.assertEqual([c.id for c in preflight.select(args(only=["ruff"]), None)], ["ruff"])
        self.assertNotIn("ruff", [c.id for c in preflight.select(args(skip=["ruff"]), None)])

    def test_changed_drops_checks_the_diff_cannot_reach(self):
        ids = [c.id for c in preflight.select(args(), ["docs/player_guide/04-banking.md"])]
        self.assertIn("guide-pdf", ids)
        self.assertIn("spelling", ids)
        self.assertIn("tests", ids)  # no triggers: any test may read the docs
        self.assertNotIn("ruff", ids)
        self.assertNotIn("tabs", ids)
        self.assertNotIn("audits", ids)

    def test_a_server_route_module_runs_the_server_tests(self):
        def tests_run(changed):
            listed = "test_server_split.py\ntest_server_routes.py\ntest_query.py\ntest_paths.py\n"
            with mock.patch.object(preflight, "git", side_effect=lambda *a: listed if a[0] == "ls-files" and "--others" not in a else ""), \
                    mock.patch.object(preflight, "sh", side_effect=lambda c, argv: preflight.Result(True, " ".join(argv))):
                result = preflight.check_tests(ctx(changed))
            return [a for a in result.output.split() if a.startswith("test_")]
        self.assertEqual(tests_run(["server/routes_entities.py"]),
                         ["test_query.py", "test_server_routes.py", "test_server_split.py"])
        self.assertEqual(tests_run(["mod_state_server.py"]),
                         ["test_query.py", "test_server_routes.py", "test_server_split.py"])
        self.assertEqual(tests_run(["paths.py"]), ["test_paths.py"])

    def test_jobs_caps_the_test_workers_and_the_audits(self):
        # #1803: several preflights on one machine each ran one pytest worker per CPU.
        def argv_of(check, jobs):
            run = preflight.Ctx(env=dict(os.environ), ci=False, changed=None, jobs=jobs)
            with mock.patch.object(preflight, "git", return_value="test_a.py\n"), \
                    mock.patch.object(preflight, "sh", side_effect=lambda c, argv: preflight.Result(True, argv)):
                return check(run).output
        tests = argv_of(preflight.check_tests, None)
        self.assertEqual(tests[tests.index("-n") + 1], "auto")
        tests = argv_of(preflight.check_tests, 10)
        self.assertEqual(tests[tests.index("-n") + 1], "10")
        self.assertNotIn("--jobs", argv_of(preflight.check_audits, None))
        audits = argv_of(preflight.check_audits, 10)
        self.assertEqual(audits[audits.index("--jobs") + 1], "10")
        with mock.patch("sys.stderr"), self.assertRaises(SystemExit):
            preflight.main(["--jobs", "0", "--list"])

    def test_a_failing_suite_ends_with_what_failed(self):
        # 2026-12-03: an xdist INTERNALERROR's traceback filled the 80 lines a failing check shows, and both FAILED
        # lines were above them
        output = "\n".join(
            ["FAILED test_a.py::T::test_one - AssertionError", "ERROR test_b.py - ImportError",
             "[gw2] node down: Not properly terminated", "replacing crashed worker gw2"]
            + [f"INTERNALERROR> frame {n}" for n in range(200)]
            + ["2 failed, 10 passed in 3.00s"])
        with mock.patch.object(preflight, "git", return_value="test_a.py\n"), \
                mock.patch.object(preflight, "sh", return_value=preflight.Result(False, output)):
            result = preflight.check_tests(ctx())
        tail = result.output.rstrip().splitlines()[-80:]
        for line in ("FAILED test_a.py::T::test_one - AssertionError", "ERROR test_b.py - ImportError",
                     "[gw2] node down: Not properly terminated", "replacing crashed worker gw2"):
            self.assertIn(line, tail)
        self.assertTrue(result.output.startswith(output))

    def test_a_passing_suite_and_a_long_list_of_failures(self):
        self.assertEqual(preflight.failures_last("10 passed in 1.00s"), "10 passed in 1.00s")
        many = "\n".join(f"FAILED test_a.py::T::test_{n}" for n in range(100))
        tail = preflight.failures_last(many).splitlines()
        self.assertEqual(len([ln for ln in tail[100:] if ln.startswith("FAILED")]), preflight.TEST_FAILURES_SHOWN)
        self.assertIn("and 60 more", tail[-1])

    def test_script_change_runs_the_audits(self):
        ids = [c.id for c in preflight.select(args(), ["events/banking_events.txt"])]
        self.assertIn("audits", ids)
        self.assertIn("tabs", ids)


class Py311Tests(unittest.TestCase):
    def scan(self, source):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "sample.py"), "w", encoding="utf-8") as fh:
                fh.write(source)
            with mock.patch.object(preflight, "REPO_ROOT", tmp), \
                    mock.patch.object(preflight, "git", return_value="sample.py\n"):
                return preflight.check_py311_fstrings(ctx())

    @unittest.skipIf(sys.version_info < (3, 12), "3.11 rejects these at compile time")
    def test_flags_what_3_11_rejects(self):
        # Assembled so this file itself still compiles on 3.11.
        quote, backslash = '"', "\\"
        reused = "x = f" + quote + "{d[" + quote + "k" + quote + "]}" + quote + "\n"
        escaped = "x = f'{" + quote + backslash + "n" + quote + ".join(a)}'\n"
        for source in (reused, escaped):
            result = self.scan(source)
            self.assertFalse(result.ok, source)
            self.assertIn("sample.py:1", result.output)

    @unittest.skipIf(sys.version_info < (3, 12), "the check defers to compileall on 3.11")
    def test_passes_what_3_11_accepts(self):
        source = (
            "x = f\"{d['k']} {n:>{w}} {{literal}}\"\n"
            "y = f'''{d[\"k\"]}\n{n}'''\n"
            "z = f'{a!r:^10}' rf'\\d{n}'\n"
        )
        result = self.scan(source)
        self.assertTrue(result.ok, result.output)

    def test_repo_is_clean(self):
        result = preflight.check_py311_fstrings(ctx())
        self.assertTrue(result.ok, result.output)


class LineEndingTests(unittest.TestCase):
    def test_crlf_docs_are_crlf(self):
        result = preflight.check_line_endings(ctx())
        self.assertTrue(result.ok, result.output)

    def test_a_flipped_doc_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "a.md"), "wb") as fh:
                fh.write(b"one\r\ntwo\nthree\r\n")
            with mock.patch.object(preflight, "REPO_ROOT", tmp), \
                    mock.patch.object(preflight, "CRLF_DOCS", ("a.md", "gone.md")):
                result = preflight.check_line_endings(ctx())
        self.assertFalse(result.ok)
        self.assertIn("a.md: 1 of 3 lines end in LF", result.output)
        self.assertIn("gone.md: missing", result.output)


class EnvironmentTests(unittest.TestCase):
    def test_default_environment_is_ci_s(self):
        with mock.patch.dict(os.environ, {"VIC3_BASE_GAME": "/real/game", "PYTHONPATH": "/opt/ros"}):
            env = run_audits.child_env()
            self.assertEqual(env["VIC3_BASE_GAME"], run_audits.DUMMY_ENV["VIC3_BASE_GAME"])
            self.assertNotIn("PYTHONPATH", env)
            real = run_audits.child_env(real_paths=True)
            self.assertEqual(real["VIC3_BASE_GAME"], "/real/game")
            self.assertEqual(real["PYTHONPATH"], "/opt/ros")

    def test_conftest_and_runner_agree_on_the_dummies(self):
        import conftest
        self.assertEqual(conftest._DUMMY_ENV, run_audits.DUMMY_ENV)

    def test_ci_workflow_sets_the_same_variables(self):
        with open(os.path.join(ROOT, ".github", "workflows", "ci.yml"), encoding="utf-8") as fh:
            workflow = fh.read()
        for key in run_audits.DUMMY_ENV:
            self.assertIn(f"{key}:", workflow)


class GuideShotsCheckTests(unittest.TestCase):
    """#2056: stale screenshots are a note, never a failure; an invalid manifest fails."""

    def run_check(self, report, changed=None, valid=True):
        import json
        import subprocess
        done = subprocess.CompletedProcess([], 0, stdout=json.dumps(report), stderr="")
        with mock.patch.object(preflight, "sh", lambda c, argv: preflight.Result(valid, "" if valid else "bad")), \
                mock.patch.object(preflight.subprocess, "run", lambda *a, **k: done):
            return preflight.check_guide_shots(ctx(changed))

    def test_stale_pictures_pass_with_a_note(self):
        report = {"stale": {"banking_tab": {"files": ["gui/budget_panel.gui"]}}, "fresh": [], "unknown": {},
                  "shallow": False}
        result = self.run_check(report)
        self.assertTrue(result.ok)
        self.assertIn("banking_tab: gui/budget_panel.gui", result.note)
        self.assertEqual(self.run_check(report, changed=["gui/other.gui"]).note, "", "not this diff's")
        self.assertIn("banking_tab", self.run_check(report, changed=["gui/budget_panel.gui"]).note)

    def test_a_shallow_checkout_says_nothing_and_a_bad_manifest_fails(self):
        self.assertEqual(self.run_check({"stale": {}, "shallow": True}).note, "")
        self.assertFalse(self.run_check({}, valid=False).ok)


class LocStyleCheckTests(unittest.TestCase):
    """The report-only Vale rules' "worth a look" hits ride as a note: seen when the check passes, never a failure,
    and kept out of a failing check's output so the real findings stay in its tail."""

    def run_check(self, verdict_ok, look_stdout, ci=False):
        import subprocess
        calls = []

        def fake_sh(c, argv):
            calls.append(argv)
            return preflight.Result(verdict_ok, "the verdict")

        done = subprocess.CompletedProcess([], 0, stdout=look_stdout, stderr="")
        context = preflight.Ctx(env=dict(os.environ), ci=ci, changed=None)
        with mock.patch.object(preflight, "sh", fake_sh), \
                mock.patch.object(preflight.subprocess, "run", lambda *a, **k: done):
            return preflight.check_loc_style(context), calls

    def test_hits_pass_with_a_note(self):
        result, calls = self.run_check(True, "worth a look (1): ...\n  te_x.yml:3: x.1.d: vale:AiTells.Dash\n")
        self.assertTrue(result.ok)
        self.assertIn("vale:AiTells.Dash", result.note)
        self.assertIn("--no-worth-a-look", calls[0])

    def test_no_hits_no_note(self):
        self.assertEqual(self.run_check(True, "")[0].note, "")

    def test_a_failure_keeps_its_own_output(self):
        result, _ = self.run_check(False, "worth a look (1): ...")
        self.assertFalse(result.ok)
        self.assertEqual(result.output, "the verdict")
        self.assertEqual(result.note, "")

    def test_ci_has_no_note(self):
        self.assertEqual(self.run_check(True, "worth a look (1): ...", ci=True)[0].note, "")


if __name__ == "__main__":
    unittest.main()
