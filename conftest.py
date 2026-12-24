"""pytest setup for the whole suite: dummy game paths where the machine has none.

Ten test modules import `mod_state_server`, which resolves the per-machine
paths (`path_constants`). No test reads the game through them, so on a machine
with no Victoria 3 install any value will do; without one the run dies at
collection with "Could not resolve path 'base_game_path'". CI sets the same
dummies in its workflow.

A machine that has `paths.local.json` (written by `scripts/setup.py`), or has
the variables set already, is left alone. `python3 -m unittest` does not read
this file: set the variables yourself there, or use `scripts/preflight.py`.
"""
import functools
import gc
import os
import shutil
import tempfile
import time

import pytest

import game_running

_DUMMY_ENV = {
    "VIC3_BASE_GAME": "/nonexistent/game",
    "VIC3_MOD_DEPLOY_TARGET": "/nonexistent/deploy",
    "VIC3_VANILLA_REPO": "/nonexistent/vic3",
    "VIC3_VANILLA_DOCS_RUNTIME": "/nonexistent/docs",
    "VIC3_GAME_LOGS": "/nonexistent/logs",
}

if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paths.local.json")):
    for _key, _value in _DUMMY_ENV.items():
        os.environ.setdefault(_key, _value)


# --- the garbage collector runs less often ----------------------------------------------------------------------------
#
# Tests build trees of the mod's script, and at Python's own threshold (a pass every 700 to 2,000 new objects) the
# collector's passes over them were about an eighth of the suite's time (2026-12-24: eight large files, 238 s before,
# 211 s after). A full pass still comes, so a file's dropped trees, which hold cycles, are still freed.

gc.set_threshold(200_000, 10, 10)


# --- a test class's, and a test file's, state goes when its last test is done -----------------------------------------
#
# Every worker imports every test module at collection and keeps it in sys.modules to the end, so whatever a
# `setUpClass` stores on `cls` (a 37 MB `_all_loc()` dict, a GUI file's text, a parse) and whatever a file builds once
# into a module global (`_DATA = None` filled on first use, an `lru_cache`) lived as long as the worker. A file with
# eight classes that each load the loc kept 580 MB; on 2026-12-03 workers reached about 4 GB each, so CI's runner
# (4 CPUs, 16 GB) shut down mid-suite on Python 3.11 and the cloud container's OOM killer took workers. Here, once a
# class's last test is done (its tearDownClass has run), its attributes go back to what they were before its first
# test, and once a file's last test is done (its tearDownModule has run), so do its module's globals, and the
# `lru_cache`s it defines are cleared. What a test file builds at import, every worker keeps.

_BEFORE: dict = {}      # a test class or module -> its __dict__ before its first test


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    for owner in (getattr(item, "module", None), getattr(item, "cls", None)):
        if owner is not None and owner not in _BEFORE:
            _BEFORE[owner] = dict(vars(owner))


def _restore(owner):
    """Undo what was set on `owner` since its first test: an added name is deleted, a rebound one gets its old value
    back. A value changed in place (a list that setUpClass fills) is left as it is."""
    before = _BEFORE.pop(owner, None)
    if before is None:
        return
    for name, value in list(vars(owner).items()):
        if name not in before:
            delattr(owner, name)
        elif before[name] is not value:
            setattr(owner, name, before[name])


@pytest.hookimpl(wrapper=True)
def pytest_runtest_teardown(item, nextitem):
    """After the teardown that leaves a class or a module (pytest finalizes that node, and with it tearDownClass or
    tearDownModule, when the next test is outside it or there is none), put its state back."""
    try:
        return (yield)
    finally:
        cls = getattr(item, "cls", None)
        if cls is not None and (nextitem is None or nextitem.parent is not item.parent):
            _restore(cls)
        module = getattr(item, "module", None)
        if module is not None and (nextitem is None or getattr(nextitem, "module", None) is not module):
            _restore(module)
            for value in list(vars(module).values()):
                if isinstance(value, functools._lru_cache_wrapper) and value.__module__ == module.__name__:
                    value.cache_clear()


# --- a passed subtest is counted, not kept ----------------------------------------------------------------------------
#
# pytest 9 reports each unittest subTest, and the terminal reporter keeps every report to the end of the run, in each
# xdist worker and again in the controller: about 3.4 KB a report, and the suite makes about 850,000 (291,000 in
# test_journal_map_scales.py alone), so the controller reached about 3 GB. The summary only counts a passed subtest,
# so once every hook has seen one (xdist has sent it on), its entry becomes one shared stand-in.

class _PassedSubtest:
    """What the terminal reporter keeps of a passed subtest: something to count. With no `count_towards_summary` it
    counts, and with no `duration` --durations leaves it out (a unittest subtest's is 0)."""
    __slots__ = ()
    passed, failed, skipped = True, False, False
    outcome, when = "passed", "call"


_PASSED_SUBTEST = _PassedSubtest()
_PLUGIN_MANAGERS = []   # the running session's, where the terminal reporter is found


# --- what a test leaves in the temp folder goes with the run ------------------------------------------------------------
#
# Many tests write with `NamedTemporaryFile(delete=False)` or `mkdtemp()` and do not always remove what they wrote: one
# run of the forty-odd files that do left about 400 folders and `.v3` saves in /tmp, and a machine that runs the suite
# all day fills a disk that is nearly full (#1803). So each pytest process points `tempfile` (and, for the commands a
# test starts, TMPDIR) at a folder of its own and removes it at the end. xdist's workers start after the controller's
# configure, so theirs sit inside the controller's.

_RUN_TMP: list = []     # (the folder, tempfile.tempdir and TMPDIR before it)


def _run_tmp_start():
    folder = tempfile.mkdtemp(prefix="te-pytest-")
    _RUN_TMP.append((folder, tempfile.tempdir, os.environ.get("TMPDIR")))
    tempfile.tempdir = folder
    os.environ["TMPDIR"] = folder


def _run_tmp_end():
    if not _RUN_TMP:
        return
    folder, before_dir, before_env = _RUN_TMP.pop()
    tempfile.tempdir = before_dir
    if before_env is None:
        os.environ.pop("TMPDIR", None)
    else:
        os.environ["TMPDIR"] = before_env
    shutil.rmtree(folder, ignore_errors=True)


def pytest_configure(config):
    _run_tmp_start()
    _PLUGIN_MANAGERS.append(config.pluginmanager)
    if config.getoption("file_durations", 0) and not hasattr(config, "workerinput"):
        config.pluginmanager.register(_FileDurations(config.getoption("file_durations")), "te_file_durations")


def pytest_unconfigure(config):
    if config.pluginmanager in _PLUGIN_MANAGERS:
        _PLUGIN_MANAGERS.remove(config.pluginmanager)
    _run_tmp_end()


@pytest.hookimpl(wrapper=True)
def pytest_runtest_logreport(report):
    try:
        return (yield)
    finally:
        if report.passed and report.when == "call" and type(report).__name__ == "SubtestReport":
            reporter = _PLUGIN_MANAGERS[-1].get_plugin("terminalreporter") if _PLUGIN_MANAGERS else None
            for kept in getattr(reporter, "stats", {}).values():
                if kept and kept[-1] is report:
                    kept[-1] = _PASSED_SUBTEST
                    break


# --- a passed unittest subtest is counted, never reported -------------------------------------------------------------
#
# Even kept as a stand-in, each passed subtest's report was made: pytest builds a full TestReport for it, an xdist
# worker serializes it and sends it to the controller, and the controller runs every reporting hook on it and prints a
# `u`. On 2026-12-04, test_journal_map_scales.py (291,000 subtests) took 44 s of CPU alone with no report made for a
# passed subtest and 69 s with them; under xdist (-n 1, worker and controller together) 45 s against 166 s, and 49 s of
# wall clock against 125 s. The suite makes about 825,000. So a passed unittest subtest makes no report: each process
# counts them, a worker sends its count when it finishes, and the controller adds that many stand-ins to what the
# terminal reporter counts, so the summary's "N subtests passed" is what it was. A failed or skipped subtest is
# reported and shown whole, as before. pytest's own `subtests` fixture is untouched (the suite is unittest classes).
# This reaches into pytest's unittest support (`TestCaseFunction.addSubTest`); if that goes, every subtest is
# reported again, and test_conftest.py fails.

_PASSED_UNREPORTED = [0]    # passed unittest subtests in this process, and in the controller its workers' too

try:
    from _pytest.unittest import TestCaseFunction as _TestCaseFunction
except ImportError:
    _TestCaseFunction = None

if getattr(_TestCaseFunction, "addSubTest", None) is not None:
    _report_subtest = _TestCaseFunction.addSubTest

    def _add_subtest(self, test_case, test, exc_info):
        if exc_info is None:
            _PASSED_UNREPORTED[0] += 1
            return
        _report_subtest(self, test_case, test, exc_info)

    _TestCaseFunction.addSubTest = _add_subtest


def pytest_sessionstart(session):
    _PASSED_UNREPORTED[0] = 0


@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(node, error):
    """xdist, in the controller: a worker's count arrives with its last message."""
    _PASSED_UNREPORTED[0] += (getattr(node, "workeroutput", None) or {}).get("te_passed_subtests", 0)


def pytest_sessionfinish(session):
    """A worker sends its count; the controller (or a run without xdist) hands the terminal reporter as many stand-ins,
    in the category pytest would have counted them under (none at subtest verbosity 0: then pytest leaves passed
    subtests out of the summary). Runs inside the terminal reporter's own sessionfinish, before it prints the summary."""
    config = session.config
    if hasattr(config, "workeroutput"):
        config.workeroutput["te_passed_subtests"] = _PASSED_UNREPORTED[0]
        return
    reporter = config.pluginmanager.get_plugin("terminalreporter")
    level = getattr(pytest.Config, "VERBOSITY_SUBTESTS", None)
    if reporter is None or not _PASSED_UNREPORTED[0] or (level and config.get_verbosity(level) == 0):
        return
    reporter.stats.setdefault("subtests passed", []).extend([_PASSED_SUBTEST] * _PASSED_UNREPORTED[0])


# --- the slowest files ------------------------------------------------------------------------------------------------
#
# --durations lists tests, but a file is what CI's --dist loadfile hands a worker, and what scripts/preflight.py's
# daily tier (DAILY_TESTS) moves. --file-durations N lists the N files that took longest: each test's setup, call and
# teardown summed per file (a subtest's time is inside its test's call). Reports reach the controller from every
# worker, so the list is the whole run's. Module import, at collection, is not counted.

def pytest_addoption(parser):
    parser.addoption("--file-durations", type=int, default=0, metavar="N",
                     help="List the N slowest test files: setup, call and teardown summed per file.")


class _FileDurations:
    def __init__(self, shown):
        self.shown = shown
        self.seconds = {}
        self.tests = {}

    def pytest_runtest_logreport(self, report):
        if type(report).__name__ == "SubtestReport":
            return
        path = report.nodeid.split("::", 1)[0]
        self.seconds[path] = self.seconds.get(path, 0.0) + getattr(report, "duration", 0.0)
        if report.when == "call":
            self.tests[path] = self.tests.get(path, 0) + 1

    def pytest_terminal_summary(self, terminalreporter):
        if not self.seconds:
            return
        ranked = sorted(self.seconds.items(), key=lambda kv: -kv[1])
        total = sum(self.seconds.values())
        terminalreporter.write_sep("=", f"slowest {min(self.shown, len(ranked))} files (of {len(ranked)}, "
                                        f"{total:.0f} s in all)")
        for path, seconds in ranked[:self.shown]:
            terminalreporter.write_line(f"{seconds:8.1f}s {seconds / total:5.1%}  {path} ({self.tests.get(path, 0)} tests)")


# --- a test run leaves the game its CPUs ------------------------------------------------------------------------------
#
# 32 workers in WSL beside the owner's game tripled its weekly ticks (2026-12-06; game_running.py). While a
# victoria3.exe is running, `-n auto` starts on fewer workers, and a run that was already going on more has each worker
# rest after its tests in proportion to the time they took, so the run as a whole uses about that many CPUs. A rest
# falls between two tests, outside both tests' own timings. VIC3_GAME_THROTTLE=off switches it off.

_OWED = [0.0]           # seconds of tests this worker has run since it last rested (or last found no game)
_OWED_BEFORE_A_LOOK = 1.0


@pytest.hookimpl(optionalhook=True)
def pytest_xdist_auto_num_workers(config):
    """xdist, for `-n auto`: fewer workers while the game runs; None leaves xdist its own count."""
    if game_running.game_running():
        return game_running.workers_beside_game()
    return None


def pytest_report_header(config):
    if hasattr(config, "workerinput") or not game_running.game_running():
        return None
    return (f"Victoria 3 is running: -n auto uses {game_running.workers_beside_game()} workers, and a larger run rests "
            f"between tests ({game_running.ENV_SWITCH}=off for full speed)")


def _rest_beside_game(worked, workers, sleep=time.sleep):
    """Called after each test in an xdist worker. Returns the seconds rested."""
    _OWED[0] += worked
    if _OWED[0] < _OWED_BEFORE_A_LOOK:
        return 0.0
    owed, _OWED[0] = _OWED[0], 0.0
    rest = game_running.rest_after(owed, workers)
    if not rest or not game_running.game_running():
        return 0.0
    sleep(rest)
    return rest


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item, nextitem):
    started = time.monotonic()
    try:
        return (yield)
    finally:
        workers = (getattr(item.config, "workerinput", None) or {}).get("workercount", 0)
        if workers > 1:
            _rest_beside_game(time.monotonic() - started, workers)


@pytest.fixture(autouse=True)
def _no_real_powershell_for_crash_reporters(request):
    """No game_qa test may reach the real PowerShell through `game_qa.crash_reporter` (#1905). On a machine with
    paths.local.json, `base_game_path` is the real install, whose crash reporter exists, so a test that ran a
    restore without faking the listing would list, and could end, a real CrashReporter process. Every call goes
    through `crash_reporter._run`; here it is refused, and the test fails at teardown if anything tried. A test
    hands `list_reporters` or `close` a `run` of its own, or patches them, instead."""
    path = getattr(request.node, "path", None)
    if path is None or not path.name.startswith("test_game_qa_"):
        yield
        return
    from game_qa import crash_reporter

    calls = []

    def refused(argv, *args, **kwargs):
        calls.append(list(argv)[:3])
        raise OSError("conftest.py: a test reached the real PowerShell through game_qa.crash_reporter")

    original, crash_reporter._run = crash_reporter._run, refused
    try:
        yield
    finally:
        crash_reporter._run = original
    assert not calls, "the test reached the real PowerShell through game_qa.crash_reporter: %r" % calls
