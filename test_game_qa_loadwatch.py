"""game_qa/loadwatch.py: a load stopped at the hang point is judged hung once its logs fall silent, and a slow healthy
load never is (#2193).

The logs are files in a temp folder, written as the game writes them; the clock is the test's.
"""
import hashlib
import tempfile
import unittest
from pathlib import Path

from game_qa import loadwatch

HANG = ("[21:13:28][gamedatabase.h:394]: Duplicated key free_construction will not be created from file: "
        "common/game_rules/00_game_rules.txt:42\n")
LOADED = "[21:13:45][flag.cpp:88]: Flag 'te_flag' is set but is never used\n"
EFFECT = "[21:13:30][script.cpp:12]: Adding effect after PostInitAndValidate\n"


class LoadWatchTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.logs = Path(tmp.name)
        self.now = 0.0
        self.found = {"error.log": None, "debug.log": None}

    def clock(self) -> float:
        return self.now

    def write(self, name: str, text: str) -> None:
        with open(self.logs / name, "a", encoding="utf-8", newline="\n") as f:
            f.write(text)

    def watch(self, found="default") -> loadwatch.LoadWatch:
        return loadwatch.LoadWatch(self.logs, self.found if found == "default" else found, clock=self.clock)

    def run_for(self, watch, seconds: float, step: float = 1.0, each=None) -> list[dict]:
        """Advance the clock by `step` up to `seconds`, checking at each; `each(now)` writes what the game writes.
        The verdicts given, with the time of each."""
        verdicts = []
        end = self.now + seconds
        while self.now < end:
            self.now += step
            if each is not None:
                each(self.now)
            verdict = watch.check()
            if verdict is not None:
                verdicts.append(dict(verdict, at=self.now))
        return verdicts

    def test_a_load_silent_after_the_hang_point_is_judged_hung_once(self):
        watch = self.watch()
        self.write("error.log", "[21:13:00][x.cpp:1]: an early line\n")
        self.run_for(watch, 30)
        self.write("error.log", HANG)
        self.write("debug.log", "[21:13:28][x.cpp:1]: the same line in debug.log\n")
        armed_at = self.now
        verdicts = self.run_for(watch, 600)
        self.assertEqual(len(verdicts), 1)
        verdict = verdicts[0]
        self.assertGreaterEqual(verdict["at"] - armed_at, loadwatch.LOAD_HUNG_S)
        self.assertLessEqual(verdict["at"] - armed_at, loadwatch.LOAD_HUNG_S + 2)
        self.assertEqual(verdict["last_line"], HANG.strip())
        self.assertIn("scripted_effect_budget.py", verdict["next"])
        self.assertIn("00_game_rules.txt", loadwatch.detail(verdict))

    def test_a_few_lines_after_the_hang_point_then_silence_is_still_hung(self):
        # 2026-11-30: some hung loads logged a few `Unknown effect` lines after the game-rules line, then nothing.
        watch = self.watch()
        self.write("error.log", HANG)
        self.run_for(watch, 3)
        self.write("error.log", "[21:13:31][x.cpp:1]: Unknown effect te_x\n")
        last = self.now
        verdicts = self.run_for(watch, 300)
        self.assertEqual(len(verdicts), 1)
        self.assertGreaterEqual(verdicts[0]["at"] - last, loadwatch.LOAD_HUNG_S)
        self.assertIn("Unknown effect", verdicts[0]["last_line"])

    def test_a_slow_healthy_load_is_never_judged(self):
        # 2026-12-01: the window froze for 5.5 minutes while the log kept advancing. Lines every 100 s, under the
        # silence the watch needs, for nine minutes, then the post-load lines: never judged, however long it took.
        watch = self.watch()
        self.write("error.log", HANG)
        written = [self.now]

        def game(now):
            if now - written[-1] >= 100 and now < 540:
                self.write("debug.log", EFFECT)
                written.append(now)
            if now >= 540 and len(written) < 100:
                self.write("error.log", LOADED)
                written.extend([now] * 100)
        self.assertEqual(self.run_for(watch, 1200, each=game), [])
        self.assertIn("passed the hang point", watch.state()["off"])

    def test_the_post_load_lines_turn_it_off_for_good(self):
        watch = self.watch()
        self.write("error.log", HANG + LOADED)
        self.assertEqual(self.run_for(watch, 1200), [])     # a long save load after them is not judged at all
        self.assertIn("passed the hang point", watch.state()["off"])

    def test_silence_without_the_hang_point_is_never_judged(self):
        watch = self.watch()
        self.write("error.log", "[21:13:00][x.cpp:1]: still reading the database\n")
        self.assertEqual(self.run_for(watch, 1200), [])
        self.assertFalse(watch.state()["hang_point_seen"])

    def test_the_hang_point_in_debug_log_alone_does_not_arm_it(self):
        watch = self.watch()
        self.write("debug.log", HANG)
        self.assertEqual(self.run_for(watch, 600), [])

    def test_the_owners_own_log_ending_at_the_hang_point_is_skipped(self):
        # The owner's last game may have hung there too: the snapshot's record of the log skips it.
        self.write("error.log", HANG)
        data = (self.logs / "error.log").read_bytes()
        watch = self.watch({"error.log": (len(data), hashlib.sha256(data).hexdigest()), "debug.log": None})
        self.assertEqual(self.run_for(watch, 600), [])
        self.assertFalse(watch.state()["hang_point_seen"])
        self.write("error.log", HANG)                       # the run's own load stops there: judged
        self.assertEqual(len(self.run_for(watch, 300)), 1)

    def test_with_no_record_of_the_logs_found_the_watch_is_off(self):
        self.write("error.log", HANG)
        watch = self.watch(found=None)
        self.assertEqual(self.run_for(watch, 600), [])
        self.assertIn("snapshot could not be read", watch.state()["off"])

    def test_lines_lost_to_a_rotation_turn_it_off(self):
        watch = self.watch()
        self.write("error.log", HANG)
        self.run_for(watch, 2)
        # The file it was reading fell off the end of the generations before the next look (a flood).
        (self.logs / "error.log").rename(self.logs / "gone.log")
        self.write("error.log", "[x][y.cpp:1]: flood\n")
        self.assertEqual(self.run_for(watch, 600), [])
        self.assertIn("rotation", watch.state().get("off", ""))

    def test_a_load_that_kept_writing_long_past_the_hang_point_is_not_this_hang(self):
        watch = self.watch()
        self.write("error.log", HANG)

        def game(now):
            if now < loadwatch.ARMED_MAX_S + 60 and int(now) % 60 == 0:
                self.write("debug.log", EFFECT)
        self.assertEqual(self.run_for(watch, 1500, each=game), [])
        self.assertIn("not this hang", watch.state()["off"])

    def test_growth_of_either_log_counts(self):
        watch = self.watch()
        self.write("error.log", HANG)

        def game(now):
            if now < 400 and int(now) % 90 == 0:
                self.write("debug.log", EFFECT)
        verdicts = self.run_for(watch, 700, each=game)
        self.assertEqual(len(verdicts), 1)
        self.assertGreaterEqual(verdicts[0]["at"], 360 + loadwatch.LOAD_HUNG_S)

    def test_a_watch_polled_seldom_judges_late_never_early(self):
        watch = self.watch()
        self.write("error.log", HANG)
        self.now += 1
        watch.check()                                       # arms
        self.now += 100
        self.write("debug.log", EFFECT)                     # written at 101, read at 200
        self.now += 99
        self.assertIsNone(watch.check())
        self.now += loadwatch.LOAD_HUNG_S - 1
        self.assertIsNone(watch.check())                    # 119 s since the poll that found it
        self.now += 1
        self.assertIsNotNone(watch.check())


if __name__ == "__main__":
    unittest.main()
