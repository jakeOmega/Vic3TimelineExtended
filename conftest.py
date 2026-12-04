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
import os

import pytest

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


def pytest_configure(config):
    _PLUGIN_MANAGERS.append(config.pluginmanager)


def pytest_unconfigure(config):
    if config.pluginmanager in _PLUGIN_MANAGERS:
        _PLUGIN_MANAGERS.remove(config.pluginmanager)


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
