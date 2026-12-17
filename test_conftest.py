"""conftest.py's hooks for the suite's memory and time (2026-12-04): a test class's attributes, and a test file's module
globals, go back to what they were once its last test is done (and the file's lru_caches are cleared); a passed
unittest subtest is counted, never reported, and the summary still counts it; and --file-durations lists the slowest
files. Each case runs pytest on a small file of its own in a temporary directory, with this repo's conftest.py loaded
as a plugin (`-p conftest`), on its own and under pytest-xdist, where the hooks run in the workers and in the
controller."""
import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))

CLASSES = '''
import functools
import unittest

_LAZY = None


def lazy():
    global _LAZY
    if _LAZY is None:
        _LAZY = ["built"]
    return _LAZY


@functools.lru_cache(maxsize=None)
def parsed(n):
    return [n]


class First(unittest.TestCase):
    kept = "class body"
    rebound = "class body"
    filled = []

    @classmethod
    def setUpClass(cls):
        cls.loaded = "from setUpClass"
        cls.rebound = "from setUpClass"
        cls.filled.append("from setUpClass")

    def test_sees_what_setupclass_stored(self):
        self.assertEqual(self.loaded, "from setUpClass")
        self.assertEqual(self.rebound, "from setUpClass")
        self.assertEqual(lazy(), ["built"])
        self.assertEqual(parsed(1), [1])
        global ADDED
        ADDED = "by a test"

    def test_still_sees_it_in_its_second_test(self):
        self.assertEqual(self.loaded, "from setUpClass")


class Second(unittest.TestCase):
    def test_first_is_back_to_its_class_body(self):
        self.assertFalse(hasattr(First, "loaded"))
        self.assertEqual(First.rebound, "class body")
        self.assertEqual(First.kept, "class body")
        # changed in place, not rebound: left as it is
        self.assertEqual(First.filled, ["from setUpClass"])


class Child(First):
    """Runs First's setUpClass again on itself: what it stores is the child's, and goes too."""

    def test_sees_its_own_copy(self):
        self.assertEqual(self.loaded, "from setUpClass")
        self.assertIn("loaded", vars(Child))


class Last(unittest.TestCase):
    def test_child_is_back_too(self):
        self.assertNotIn("loaded", vars(Child))

    def test_the_module_keeps_its_state_to_its_last_test(self):
        self.assertEqual(_LAZY, ["built"])
        self.assertEqual(parsed.cache_info().currsize, 1)
        self.assertEqual(ADDED, "by a test")
'''

# Runs after test_classes.py (files run in the order given): its module is back as it was imported. Under xdist it
# may run on the other worker, where test_classes.py's tests never ran, and pass all the same.
AFTER = '''
import unittest

import test_classes


class After(unittest.TestCase):
    def test_the_first_file_is_back_to_its_import(self):
        self.assertIsNone(test_classes._LAZY)
        self.assertEqual(test_classes.parsed.cache_info().currsize, 0)
        self.assertFalse(hasattr(test_classes, "ADDED"))
'''

SUBTESTS = '''
import unittest


class Sub(unittest.TestCase):
    def test_all_pass(self):
        for i in range(5):
            with self.subTest(i=i):
                self.assertLess(i, 5)

    def test_one_fails(self):
        for i in range(3):
            with self.subTest(i=i):
                self.assertNotEqual(i, 1)
'''

# What the terminal reporter kept: the kinds of object in each category, written at the end of the run; and how many
# subtest reports reached the controller's hooks, by outcome.
KEPT = '''
import collections

REPORTED = collections.Counter()


def pytest_runtest_logreport(report):
    if type(report).__name__ == "SubtestReport":
        REPORTED[report.outcome] += 1


def pytest_terminal_summary(terminalreporter):
    for key in ("subtests passed", "failed"):
        kinds = sorted({type(r).__name__ for r in terminalreporter.stats.get(key, [])})
        terminalreporter.write_line(f"KEPT {key}: {kinds}")
    terminalreporter.write_line(f"REPORTED subtests: {dict(sorted(REPORTED.items()))}")
'''


def run_pytest(files, *args):
    """pytest on `files` ({name: source}) in a fresh directory, with conftest.py as a plugin: (exit code, output)."""
    with tempfile.TemporaryDirectory() as tmp:
        for name, source in files.items():
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                fh.write(source)
        env = dict(os.environ, PYTHONPATH=os.pathsep.join([REPO, tmp]))
        argv = [sys.executable, "-m", "pytest", "-p", "conftest", "-p", "kept_probe", "-p", "no:cacheprovider",
                "-q", "-rfE", *args, *sorted(n for n in files if n.startswith("test_"))]
        proc = subprocess.run(argv, cwd=tmp, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=120)
        return proc.returncode, proc.stdout


class RestoreTest(unittest.TestCase):
    FILES = {"test_classes.py": CLASSES, "test_zz_after.py": AFTER, "kept_probe.py": KEPT}

    def test_a_class_and_a_module_are_back_once_done(self):
        code, out = run_pytest(self.FILES)
        self.assertEqual(code, 0, out)
        self.assertIn("9 passed", out)      # Child runs First's two tests and its own

    def test_under_xdist_too(self):
        code, out = run_pytest(self.FILES, "-n", "2", "--dist", "loadfile")
        self.assertEqual(code, 0, out)
        self.assertIn("9 passed", out)


class SubtestsTest(unittest.TestCase):
    def check(self, out):
        # every subtest still counted (a failed one is a failure of its own), and the failing one kept and shown in
        # full, with its parameters
        self.assertIn("1 failed, 2 passed, 7 subtests passed", out)
        self.assertRegex(out, r"SUBFAILED\(i='?1'?\) test_subtests.py::Sub::test_one_fails - AssertionError: 1 == 1")
        self.assertIn("KEPT subtests passed: ['_PassedSubtest']", out)
        self.assertIn("KEPT failed: ['SubtestReport']", out)
        # a passed subtest is never reported at all (it cost a 291,000-subtest file half its time); a failed one is
        self.assertIn("REPORTED subtests: {'failed': 1}", out)

    def test_a_passed_subtest_is_counted_not_kept(self):
        code, out = run_pytest({"test_subtests.py": SUBTESTS, "kept_probe.py": KEPT})
        self.assertEqual(code, 1, out)
        self.check(out)

    def test_under_xdist_too(self):
        code, out = run_pytest({"test_subtests.py": SUBTESTS, "kept_probe.py": KEPT}, "-n", "2", "--dist", "loadfile")
        self.assertEqual(code, 1, out)
        self.check(out)


SLOW = '''
import time
import unittest


class Slow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        time.sleep(0.3)

    def test_one(self):
        time.sleep(0.2)

    def test_two(self):
        pass
'''

FAST = '''
import unittest


class Fast(unittest.TestCase):
    def test_one(self):
        pass
'''


class FileDurationsTest(unittest.TestCase):
    """--file-durations N (CI's preflight passes 40): the slowest files, setup, call and teardown summed per file."""

    def check(self, *args):
        code, out = run_pytest({"test_slow.py": SLOW, "test_fast.py": FAST, "kept_probe.py": KEPT},
                               "--file-durations=1", *args)
        self.assertEqual(code, 0, out)
        self.assertIn("slowest 1 files (of 2, ", out)
        line = next(ln for ln in out.splitlines() if ln.endswith("(2 tests)"))
        self.assertIn("test_slow.py", line)
        self.assertGreaterEqual(float(line.split("s", 1)[0]), 0.5, line)
        self.assertNotIn("test_fast.py (1 tests)", out)

    def test_the_slowest_files(self):
        self.check()

    def test_under_xdist_too(self):
        self.check("-n", "2", "--dist", "loadfile")

    def test_off_by_default(self):
        code, out = run_pytest({"test_fast.py": FAST, "kept_probe.py": KEPT})
        self.assertEqual(code, 0, out)
        self.assertNotIn("slowest", out)



LEAKY = '''
import os
import tempfile
import unittest


class Leaky(unittest.TestCase):
    def test_leaves_a_file_and_a_folder(self):
        here = tempfile.gettempdir()
        assert os.path.basename(here).startswith("te-pytest-"), here
        assert os.environ["TMPDIR"] == here
        with tempfile.NamedTemporaryFile("w", suffix=".v3", delete=False) as fh:
            fh.write("x")
        tempfile.mkdtemp()
'''


class RunTmpTest(unittest.TestCase):
    """#1803: what a test leaves in the temp folder goes with the run."""

    def check(self, *args):
        with tempfile.TemporaryDirectory() as outer:
            env_tmp = os.environ.get("TMPDIR")
            os.environ["TMPDIR"] = outer
            try:
                code, out = run_pytest({"test_leaky.py": LEAKY, "kept_probe.py": KEPT}, *args)
            finally:
                if env_tmp is None:
                    os.environ.pop("TMPDIR", None)
                else:
                    os.environ["TMPDIR"] = env_tmp
            self.assertEqual(code, 0, out)
            self.assertIn("1 passed", out)
            self.assertEqual(os.listdir(outer), [], out)

    def test_the_temp_folder_is_removed(self):
        self.check()

    def test_under_xdist_too(self):
        self.check("-n", "2")


if __name__ == "__main__":
    unittest.main()
