"""game_running.py: the look for a running Victoria 3, its shared cache, and the worker arithmetic; and conftest.py's
use of them. Nothing here looks at the real machine: every look is a fake.

Why it exists: 32 test workers beside the owner's game tripled its weekly ticks on 2026-12-06
(docs/audits/late_game_performance_2044.md, finding 1)."""
import os
import subprocess
import tempfile
import types
import unittest

import conftest
import game_running


def listing(stdout):
    def run(argv, **kwargs):
        run.calls.append(list(argv))
        return types.SimpleNamespace(stdout=stdout, returncode=0)
    run.calls = []
    return run


class Look(unittest.TestCase):
    def test_a_listed_game_is_running(self):
        run = listing('"victoria3.exe","20092","Console","1","7,260,700 K"\n')
        self.assertTrue(game_running.look(run=run, which=lambda name: "/mnt/c/WINDOWS/system32/tasklist.exe"))
        self.assertIn("IMAGENAME eq victoria3.exe", run.calls[0])

    def test_no_match_is_not_running(self):
        run = listing("INFO: No tasks are running which match the specified criteria.\n")
        self.assertFalse(game_running.look(run=run, which=lambda name: "tasklist.exe"))

    def test_another_spelling_of_the_image_counts(self):
        run = listing('"Victoria3.exe","1","Console","1","1 K"\n')
        self.assertTrue(game_running.look(run=run, which=lambda name: "tasklist.exe"))

    def test_no_tasklist_means_no_game_and_no_call(self):
        run = listing("")
        self.assertFalse(game_running.look(run=run, which=lambda name: None))
        self.assertEqual(run.calls, [])

    def test_a_failed_listing_is_not_running(self):
        def run(argv, **kwargs):
            raise subprocess.TimeoutExpired(argv, 10)
        self.assertFalse(game_running.look(run=run, which=lambda name: "tasklist.exe"))

        def gone(argv, **kwargs):
            raise OSError("exec format error")
        self.assertFalse(game_running.look(run=gone, which=lambda name: "tasklist.exe"))


class Cache(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = os.path.join(self.dir.name, "running.json")
        self.now = [1000.0]
        self.looks = []

    def ask(self, answer, **kwargs):
        def looker():
            self.looks.append(answer)
            return answer
        return game_running.game_running(clock=lambda: self.now[0], looker=looker, path=self.path, environ={},
                                         **kwargs)

    def test_one_look_serves_the_next_twenty_seconds(self):
        self.assertTrue(self.ask(True))
        self.now[0] += game_running.CACHE_SECONDS - 1
        self.assertTrue(self.ask(False), "the cached look answers")
        self.assertEqual(self.looks, [True])
        self.now[0] += 2
        self.assertFalse(self.ask(False), "an old look is taken again")
        self.assertEqual(self.looks, [True, False])

    def test_max_age_zero_always_looks(self):
        self.ask(True)
        self.assertFalse(self.ask(False, max_age=0))
        self.assertEqual(self.looks, [True, False])

    def test_a_look_dated_in_the_future_is_not_trusted(self):
        self.ask(True)
        self.now[0] -= 500      # the clock stepped back
        self.assertFalse(self.ask(False))

    def test_a_broken_cache_file_is_looked_past(self):
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write("{not json")
        self.assertTrue(self.ask(True))
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write('{"looked": "soon"}')
        self.assertTrue(self.ask(True))

    def test_an_unwritable_cache_still_answers(self):
        self.path = os.path.join(self.dir.name, "no", "such", "folder", "running.json")
        self.assertTrue(self.ask(True))

    def test_the_switch_answers_no_without_a_look(self):
        for value in ("off", "OFF", "0", "no", "false"):
            with self.subTest(value=value):
                self.assertFalse(game_running.game_running(
                    clock=lambda: 0.0, looker=lambda: self.fail("looked"), path=self.path,
                    environ={game_running.ENV_SWITCH: value}))
        self.assertFalse(game_running.switched_off({game_running.ENV_SWITCH: "on"}))
        self.assertFalse(game_running.switched_off({}))


class Workers(unittest.TestCase):
    def test_the_game_keeps_its_share(self):
        self.assertEqual(game_running.workers_beside_game(32), int(32 * (1 - game_running.GAME_SHARE)))
        self.assertLess(game_running.workers_beside_game(32), 32)
        self.assertEqual(game_running.workers_beside_game(4), max(2, int(4 * (1 - game_running.GAME_SHARE))))
        self.assertEqual(game_running.workers_beside_game(1), 2, "never under two")

    def test_a_small_run_never_rests(self):
        allowed = game_running.workers_beside_game(32)
        self.assertEqual(game_running.rest_after(10.0, allowed, 32), 0.0)
        self.assertEqual(game_running.rest_after(10.0, 1, 32), 0.0)
        self.assertEqual(game_running.rest_after(0.0, 32, 32), 0.0)

    def test_a_large_run_rests_down_to_the_allowed_cpus(self):
        allowed = game_running.workers_beside_game(32)
        worked = 4.0
        rest = game_running.rest_after(worked, 32, 32)
        # 32 workers each busy worked / (worked + rest) of the time are `allowed` CPUs.
        self.assertAlmostEqual(32 * worked / (worked + rest), allowed)

    def test_one_long_test_cannot_park_a_worker(self):
        self.assertEqual(game_running.rest_after(100000.0, 32, 32), game_running.MOST_REST_S)


class Conftest(unittest.TestCase):
    """conftest.py's three uses. `game_running.game_running` is patched: the answer never comes from the machine."""

    def patch_running(self, answer):
        original = game_running.game_running
        game_running.game_running = lambda **kwargs: answer
        self.addCleanup(setattr, game_running, "game_running", original)
        owed = conftest._OWED[0]
        self.addCleanup(conftest._OWED.__setitem__, 0, owed)
        conftest._OWED[0] = 0.0

    def test_auto_workers_follow_the_game(self):
        self.patch_running(True)
        self.assertEqual(conftest.pytest_xdist_auto_num_workers(config=None), game_running.workers_beside_game())
        self.patch_running(False)
        self.assertIsNone(conftest.pytest_xdist_auto_num_workers(config=None), "xdist keeps its own count")

    def test_the_header_says_so_in_the_controller_only(self):
        self.patch_running(True)
        self.assertIn("Victoria 3 is running", conftest.pytest_report_header(types.SimpleNamespace()))
        self.assertIsNone(conftest.pytest_report_header(types.SimpleNamespace(workerinput={})))
        self.patch_running(False)
        self.assertIsNone(conftest.pytest_report_header(types.SimpleNamespace()))

    def test_a_worker_rests_once_it_has_a_second_of_tests_behind_it(self):
        self.patch_running(True)
        slept = []
        cpus = os.cpu_count() or 2
        workers = 4 * game_running.workers_beside_game(cpus)
        self.assertEqual(conftest._rest_beside_game(0.4, workers, sleep=slept.append), 0.0, "too little to look")
        rested = conftest._rest_beside_game(0.8, workers, sleep=slept.append)
        self.assertAlmostEqual(rested, game_running.rest_after(1.2, workers, cpus))
        self.assertEqual(slept, [rested])
        self.assertEqual(conftest._OWED[0], 0.0, "the debt is paid")

    def test_no_game_no_rest(self):
        self.patch_running(False)
        slept = []
        self.assertEqual(conftest._rest_beside_game(50.0, 512, sleep=slept.append), 0.0)
        self.assertEqual(slept, [])
        self.assertEqual(conftest._OWED[0], 0.0, "time worked with no game is not owed later")

    def test_a_run_within_the_allowance_never_rests(self):
        self.patch_running(True)
        slept = []
        self.assertEqual(conftest._rest_beside_game(50.0, 2, sleep=slept.append), 0.0)
        self.assertEqual(slept, [])


if __name__ == "__main__":
    unittest.main()
