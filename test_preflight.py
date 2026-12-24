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

    def test_a_run_beside_the_game_caps_itself(self):
        import game_running
        cap = game_running.workers_beside_game()
        self.assertEqual(preflight.jobs_beside_game(None, False, running=lambda: True), cap)
        self.assertIsNone(preflight.jobs_beside_game(None, False, running=lambda: False))
        self.assertEqual(preflight.jobs_beside_game(32, False, running=lambda: True), 32, "--jobs wins")
        self.assertIsNone(preflight.jobs_beside_game(None, True, running=lambda: True), "never in CI")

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

    def pytest_argv(self, run, listed="test_a.py\ntest_b.py\ntest_x.py\n"):
        """check_tests's pytest argv under `run`, with these test files in the repo."""
        with mock.patch.object(preflight, "git", side_effect=lambda *a: listed if a[0] == "ls-files" and "--others" not in a else ""), \
                mock.patch.object(preflight, "sh", side_effect=lambda c, argv: preflight.Result(True, argv)), \
                mock.patch("builtins.print"):
            result = preflight.check_tests(run)
        return result.output if not result.skipped else result.skipped

    def test_the_daily_tier_waits_unless_the_diff_touches_what_it_reads(self):
        daily = (preflight.Daily("test_a.py", "slow", ("scripts/generators/gen_a*.py",)),
                 preflight.Daily("test_b.py::T::test_slow", "slow", ("common/b/*",)),
                 preflight.Daily("test_x.py::Repo", "slow", ("common/x/*",)))

        def run(diff, daily_flag=False):
            run = preflight.Ctx(env={}, ci=False, changed=None, daily=daily_flag, diff=diff)
            with mock.patch.object(preflight, "DAILY_TESTS", daily):
                argv = self.pytest_argv(run)
            return [a for a in argv if a.startswith(("test_", "--deselect"))]

        left_out = ["--deselect=test_b.py::T::test_slow", "--deselect=test_x.py::Repo::", "test_b.py", "test_x.py"]
        self.assertEqual(run(["events/x.txt"]), left_out)
        self.assertEqual(run([]), left_out)
        everything = ["test_a.py", "test_b.py", "test_x.py"]
        self.assertEqual(run(["events/x.txt"], daily_flag=True), everything)
        self.assertEqual(run(None), everything, "no merge base: the daily tier runs too")
        # what it reads, its own file, and the module it is named for
        self.assertEqual(run(["scripts/generators/gen_a_tool.py"])[:1], ["--deselect=test_b.py::T::test_slow"])
        self.assertIn("test_a.py", run(["scripts/generators/gen_a_tool.py"]))
        self.assertIn("test_a.py", run(["test_a.py"]))
        self.assertIn("test_a.py", run(["scripts/a.py"]))
        self.assertNotIn("--deselect=test_b.py::T::test_slow", run(["common/b/x.txt"]))

    def test_the_parts_split_every_file_once_in_about_equal_time(self):
        files = [f"test_{n:03}.py" for n in range(301)]
        weights = {"test_007.py": 120.0, "test_100.py": 90.0, "test_200.py": 60.0}
        with mock.patch.object(preflight, "SHARD_WEIGHTS", weights):
            parts = preflight.shard_files(files, 2)
            self.assertEqual(preflight.shard_files(list(reversed(files)), 2), parts, "order does not matter")
            loads = [sum(weights.get(f, preflight.SHARD_DEFAULT_SECONDS) for f in part) for part in parts]
        self.assertEqual(sorted(parts[0] + parts[1]), files)
        self.assertLessEqual(abs(loads[0] - loads[1]), 120.0 + preflight.SHARD_DEFAULT_SECONDS)
        self.assertEqual(preflight.shard_files(files, 1), [files])

    def test_the_slowest_files_run_first(self):
        with mock.patch.object(preflight, "SHARD_WEIGHTS", {"test_b.py": 90.0, "test_c.py": 1.0}):
            argv = self.pytest_argv(preflight.Ctx(env={}, ci=False, changed=None, daily=True),
                                    listed="test_a.py\ntest_b.py\ntest_c.py\n")
        self.assertIn("--no-loadscope-reorder", argv, "xdist would sort the files by number of tests")
        self.assertEqual([a for a in argv if a.startswith("test_")], ["test_b.py", "test_a.py", "test_c.py"])

    def test_every_shard_weight_names_a_test_file(self):
        gone = [f for f in preflight.SHARD_WEIGHTS if not os.path.isfile(os.path.join(preflight.REPO_ROOT, f))]
        self.assertEqual(gone, [])

    def test_shard_takes_its_part_after_the_daily_tier(self):
        run = preflight.Ctx(env={}, ci=False, changed=None, diff=[], shard=(2, 2))
        daily = (preflight.Daily("test_a.py", "slow"),)
        with mock.patch.object(preflight, "DAILY_TESTS", daily):
            argv = self.pytest_argv(run, listed="test_a.py\ntest_b.py\ntest_c.py\n")
        self.assertEqual([a for a in argv if a.startswith("test_")], preflight.shard_files(["test_b.py", "test_c.py"], 2)[1])
        self.assertEqual(preflight.parse_shard("2/3"), (2, 3))
        self.assertIsNone(preflight.parse_shard(""))
        for bad in ("0/2", "3/2", "two"):
            with self.assertRaises(argparse.ArgumentTypeError):
                preflight.parse_shard(bad)

    def test_ci_lists_the_slowest_files(self):
        run = preflight.Ctx(env={}, ci=True, changed=None, daily=True)
        argv = self.pytest_argv(run)
        self.assertIn("--file-durations=40", argv)
        self.assertIn("--durations=25", argv)

    def test_a_stalled_test_dumps_its_traceback(self):
        # #2227: faulthandler_timeout, in every run, so a hung CI job names its test before the job limit
        argv = self.pytest_argv(preflight.Ctx(env={}, ci=False, changed=None, daily=True))
        self.assertIn(f"faulthandler_timeout={preflight.FAULTHANDLER_TIMEOUT}", argv)
        self.assertEqual(argv[argv.index(f"faulthandler_timeout={preflight.FAULTHANDLER_TIMEOUT}") - 1], "-o")

    def test_daily_entries_name_tests_that_exist(self):
        """A stale entry would leave nothing out (--deselect ignores an unknown id) and read as a moved test."""
        seen = set()
        for entry in preflight.DAILY_TESTS:
            self.assertNotIn(entry.test, seen, "listed twice")
            seen.add(entry.test)
            self.assertTrue(entry.why.strip(), entry.test)
            path = os.path.join(ROOT, entry.file)
            self.assertTrue(os.path.isfile(path), f"{entry.file}: no such test file")
            if "::" in entry.test:
                self.assertNotIn(entry.file, seen, f"{entry.test}: its whole file is listed already")
                cls, *name = entry.test.split("::")[1:]
                with open(path, encoding="utf-8") as fh:
                    source = fh.read()
                self.assertRegex(source, rf"(?m)^class {cls}\(", entry.test)
                if name:
                    self.assertRegex(source, rf"(?m)^    def {name[0]}\(", entry.test)
                    # --deselect takes a prefix: test_y would take test_y_two too
                    self.assertNotRegex(source, rf"(?m)^    def {name[0]}\w", f"{entry.test} is the prefix of another")
            for glob in entry.reads:
                self.assertTrue(preflight.git("ls-files", glob).strip() or os.path.exists(os.path.join(ROOT, glob)),
                                f"{entry.test}: {glob} matches no tracked file")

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


@unittest.skipIf(sys.version_info[:2] == (3, 11), "on 3.11 the compile check is the 3.11 one")
class Compile311Tests(unittest.TestCase):
    """A pull request's CI runs 3.12 alone, so the checks job byte-compiles with python3.11 too."""

    def run_check(self, files, which, ci=False):
        with tempfile.TemporaryDirectory() as tmp:
            for name, source in files.items():
                with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                    fh.write(source)
            listed = "".join(f"{name}\n" for name in files) + "left_out_by_the_sparse_checkout.py\n"
            context = preflight.Ctx(env=dict(os.environ), ci=ci, changed=None)
            with mock.patch.object(preflight, "REPO_ROOT", tmp), \
                    mock.patch.object(preflight, "git", return_value=listed), \
                    mock.patch.object(preflight.shutil, "which", return_value=which):
                result = preflight.check_compile_311(context)
            left = sorted(os.listdir(tmp))
        return result, left

    def test_it_compiles_the_tracked_files_and_names_one_that_fails(self):
        # This interpreter stands in for python3.11: what is checked is that every file on disk is compiled.
        good = {"good.py": "x = 1\n"}
        result, left = self.run_check(good, sys.executable)
        self.assertTrue(result.ok, result.output)
        self.assertEqual(left, ["good.py"], "no byte-code beside the files")
        result, _ = self.run_check({**good, "bad.py": "def f(:\n"}, sys.executable)
        self.assertFalse(result.ok)
        self.assertIn("bad.py", result.output)

    def test_no_python3_11_skips_here_and_fails_in_ci(self):
        result, _ = self.run_check({"good.py": "x = 1\n"}, None)
        self.assertTrue(result.ok)
        self.assertIn("py311", result.skipped)
        result, _ = self.run_check({"good.py": "x = 1\n"}, None, ci=True)
        self.assertFalse(result.ok)

    def test_the_checks_job_sets_up_3_11_beside_its_python(self):
        with open(os.path.join(ROOT, ".github", "workflows", "ci.yml"), encoding="utf-8") as fh:
            workflow = fh.read()
        checks = workflow[workflow.index("\n  checks:"):workflow.index("\n  tests:")]
        self.assertRegex(checks, r"python-version: '3\.11'")
        self.assertIn("--only python", checks)


class TooltipNewVarsTests(unittest.TestCase):
    """#2404: the one audit that needs the branch's base, so a check of its own."""

    def run_check(self, base):
        calls = []

        def fake_sh(context, argv, **kwargs):
            calls.append(argv)
            return preflight.Result(True)

        context = preflight.Ctx(env=dict(os.environ), ci=False, changed=None, base=base)
        with mock.patch.object(preflight, "sh", fake_sh):
            return preflight.check_tooltip_new_vars(context), calls

    def test_it_passes_the_base_to_the_audit(self):
        result, calls = self.run_check("HEAD")
        self.assertTrue(result.ok)
        self.assertEqual(calls, [[preflight.PY, "tooltip_walk_variable_audit.py", "--base", "HEAD", "--strict"]])

    def test_no_merge_base_skips_and_says_so(self):
        result, calls = self.run_check("origin/no-such-branch")
        self.assertTrue(result.ok)
        self.assertIn("no merge base with origin/no-such-branch", result.skipped)
        self.assertEqual(calls, [])

    def test_it_is_in_the_audits_group_and_runs_when_script_changes(self):
        check = next(c for c in preflight.CHECKS if c.id == "new-kept-vars")
        self.assertEqual(check.group, "audits")
        self.assertTrue(any(preflight.matches("common/scripted_effects/x.txt", (t,)) for t in check.triggers))
        self.assertFalse(any(preflight.matches("localization/english/x_l_english.yml", (t,))
                             for t in check.triggers))

    def test_a_pull_request_gives_the_audits_step_its_base(self):
        with open(os.path.join(ROOT, ".github", "workflows", "ci.yml"), encoding="utf-8") as fh:
            workflow = fh.read()
        checks = workflow[workflow.index("\n  checks:"):workflow.index("\n  tests:")]
        self.assertIn("--only audits --base HEAD^1", checks)
        self.assertIn("fetch-depth: 2", checks, "HEAD^1 needs the merge commit's first parent")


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
