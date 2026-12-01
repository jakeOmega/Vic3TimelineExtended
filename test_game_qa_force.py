"""game_qa/force.py: `stop --force` ends only the harness's own game, only when it is stuck, and leaves exactly one
restore (#2193, #2194).

Nothing here lists, adopts or ends a real process: the listing, the helper, the CLI and the session server are fakes.
The snapshot, its journal and the logs are real files in a temp folder, and the backup drive's clock is the test's.
"""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from game_qa import fakes, force, snapshot
from game_qa.gate import ProcId, UNKNOWN_START
from game_qa.helper import HelperError

GAME = ProcId(7, fakes.GAME_CREATED)
SESSION_ARGS = ["-gdpr-compliant", "-debug_mode", "-script_debugger", "-loadsave=te_qa_fixture_abc"]
FIXTURE_ARGS = ["-gdpr-compliant", "-debug_mode", "-handsoff", "-scripted_tests", "-run_until=1836.1.4"]
RESTORED = {"restored": ["content_load.json"], "removed": [], "held": False, "reason": ""}


class Helper(fakes.FakeHelper):
    """The second shell's helper: it proves the game by pid and creation time as the real one does."""

    def __init__(self, test):
        super().__init__()
        self.test = test
        self.closed = False
        self.exists = test.game_up
        self.responding = test.responding

    def adopt(self, proc):
        if proc != self.test.live or not self.test.game_up:
            raise HelperError("not_ours", "no live process %d was created at %s" % (proc.pid, proc.created))
        super().adopt(proc)

    def window(self, pid):
        self.exists, self.responding = self.test.game_up and self.test.window_shown, self.test.responding
        return super().window(pid)

    def close(self):
        self.closed = True

    def kill(self, proc):
        if proc != self.test.live:
            raise HelperError("not_ours", "process %d changed under its id" % proc.pid)
        self.test.kills.append(proc)
        gone = not self.test.game_up
        self.test.game_up = False
        return gone


class ForceStopTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.user = base / "Victoria 3"
        (self.user / "logs").mkdir(parents=True)
        (self.user / "save games").mkdir()
        (self.user / "logs" / "error.log").write_text("the owner's error.log\n")
        (self.user / "logs" / "debug.log").write_text("the owner's debug.log\n")
        self.backups = base / "backups"
        self.backups.mkdir()
        self.t = 0.0
        self.base_time = dt.datetime(2026, 12, 1, 9, 0, tzinfo=dt.timezone.utc)
        clock = mock.patch.object(snapshot, "_drive_clock", lambda folder: self.drive_now())
        clock.start()
        self.addCleanup(clock.stop)
        self.game_up = True
        self.window_shown = True
        self.responding = False
        self.live = GAME                        # the process with the game's pid, as Windows has it now
        self.listed = None                      # what the listing returns; None: the live game while it is up
        self.kills: list[ProcId] = []
        self.helpers: list[Helper] = []
        self.cli_calls: list[list[str]] = []
        self.info = None                        # session.json
        self.state = "stale"
        self.posts: list[tuple[str, float]] = []
        self.session_run = "same"               # the run the live server's session holds ("same": this run's)
        self.stop_reply = None                  # what a posted `stop` answers (None: the session restores)
        self.watching = True                    # `watch` looks at every nap and just before this verb runs
        self.watch_records_exit = True          # `watch` journals the exit at the next nap after the kill
        self.on_nap = None

    # -- the world

    def drive_now(self) -> dt.datetime:
        return self.base_time + dt.timedelta(seconds=self.t)

    def nap(self, seconds: float) -> None:
        self.t += seconds
        if self.kills and self.watch_records_exit and "game_exited" not in self.events():
            snapshot.record(self.snap, "game_exited")
        if self.on_nap is not None:
            self.on_nap()
        if self.watching and hasattr(self, "activity"):
            self.activity.look()

    def clock(self) -> float:
        return self.t

    def list_games(self):
        if self.listed is not None:
            return list(self.listed)
        return [self.live] if self.game_up else []

    def new_helper(self):
        helper = Helper(self)
        self.helpers.append(helper)
        return helper

    def run_cli(self, argv):
        self.cli_calls.append(list(argv))
        snapshot.record(self.snap, "restored", restored=RESTORED["restored"], removed=[])
        return dict(RESTORED), 0

    def post(self, verb, timeout):
        self.posts.append((verb, timeout))
        if verb == "status":
            run = self.snap.id if self.session_run == "same" else self.session_run
            return {"server": {"pid": 1}, "session": {"snapshot": run}}, 0
        if self.stop_reply is not None:
            return self.stop_reply
        snapshot.record(self.snap, "restored", restored=[], removed=[])       # the session's own restore
        return dict(RESTORED, outcome="restored", snapshot=self.snap.id), 0

    def events(self) -> list[str]:
        return [e.get("event") for e in snapshot.journal(self.snap)]

    def a_run(self, args=SESSION_ARGS, steps=("snapshot", "launch", "window", "console_ready"), proc=GAME):
        """A run of the harness's: a real snapshot whose journal records `proc` as started, its run folder's steps
        (a verb, ok, or (verb, outcome)), and `watch`'s first note of the logs, made now."""
        self.snap = snapshot.take(self.user, self.backups)
        snapshot.record(self.snap, "armed")
        snapshot.record(self.snap, "started", pid=proc.pid, created=proc.created, args=list(args))
        folder = self.backups / "runs" / self.snap.id
        folder.mkdir(parents=True)
        steps = [(v, "ok") if isinstance(v, str) else v for v in steps]
        (folder / "steps.jsonl").write_text("".join(json.dumps({"verb": v, "outcome": o}) + "\n" for v, o in steps))
        self.activity = force.LogActivity(self.snap, self.user)
        self.activity.look()
        return self.snap

    def game_logs(self, text: str = "[x][y.cpp:1]: a line\n") -> None:
        with open(self.user / "logs" / "error.log", "a") as f:
            f.write(text)

    def force_stop(self):
        if self.watching and hasattr(self, "activity"):
            self.activity.look()                # `watch`'s latest look, a moment before
        return force.force_stop(self.backups, self.user, list_games=self.list_games, new_helper=self.new_helper,
                                run_cli=self.run_cli, read_info=lambda root: self.info,
                                server_state=lambda info: self.state, post=self.post,
                                sleep=self.nap, clock=self.clock)

    def assert_nothing_ended(self, reply, code, refused):
        self.assertEqual((code, reply["refused"], reply["ended"]), (2, refused, False), reply)
        self.assertEqual(self.kills, [])
        self.assertEqual(self.cli_calls, [])
        self.assertNotIn(force.FORCE_EVENT, self.events() if hasattr(self, "snap") else [])

    # -- refusals: nothing is ended

    def test_no_run_of_the_harness_is_no_game_of_ours(self):
        reply, code = self.force_stop()
        self.assertEqual((code, reply["refused"], reply["ended"]), (2, "no_game_of_ours", False))
        self.assertEqual(self.kills, [])

    def test_a_finished_run_is_no_game_of_ours(self):
        self.a_run()
        snapshot.record(self.snap, "game_exited")
        snapshot.record(self.snap, "restored", restored=[], removed=[])
        self.t += 600
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "no_game_of_ours")

    def test_a_pid_listed_with_another_start_time_is_not_ended(self):
        self.a_run()
        self.t += 600
        self.live = ProcId(GAME.pid, "2026-12-01T08:59:00.0000000Z")       # the pid is another program's now
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "mismatch")
        self.assertEqual(reply["listed"], [{"pid": GAME.pid, "created": "2026-12-01T08:59:00.0000000Z"}])

    def test_a_helper_that_cannot_prove_the_start_time_ends_nothing(self):
        self.a_run()
        self.t += 600
        self.listed = [GAME]                    # listed, but the process behind the pid is not the game's
        self.live = ProcId(GAME.pid, "2026-12-01T08:59:00.0000000Z")
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "mismatch")

    def test_a_game_that_is_not_running_is_not_ended(self):
        self.a_run()
        self.t += 600
        self.game_up = False
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "not_running")

    def test_a_start_time_launch_could_not_read_ends_nothing(self):
        self.a_run(proc=ProcId(GAME.pid, UNKNOWN_START))
        self.t += 600
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "unknown_start")

    def test_a_session_that_names_another_snapshot_ends_nothing(self):
        self.a_run()
        self.t += 600
        self.info = {"pid": 1, "port": 2, "snapshot": "20261201T080000Z"}
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "mismatch")

    def test_a_log_that_moved_a_minute_ago_is_not_stuck(self):
        self.a_run()
        self.t += 600
        self.game_logs()
        self.activity.look()                    # `watch` saw it move
        moved = self.drive_now().strftime("%Y-%m-%dT%H:%M:%SZ")
        self.t += 60
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "not_stuck")
        self.assertEqual(reply["saw"]["log_last_moved"], moved)
        self.assertEqual(reply["saw"]["silent_s"], 60.0)
        self.assertIn(moved, reply["detail"])

    def test_a_log_that_moved_since_watch_last_looked_is_not_stuck(self):
        self.a_run()
        self.t += 600
        self.activity.look()
        self.watching = False
        self.game_logs()                        # written since `watch`'s last look: this verb's own look sees it
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "not_stuck")
        self.assertEqual(reply["saw"]["log_last_moved"], "now")

    def test_a_log_that_moves_during_the_window_probe_is_not_stuck(self):
        self.a_run()
        self.t += 600
        self.on_nap = lambda: self.game_logs() if not self.kills else None
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "not_stuck")

    def test_with_no_record_of_the_logs_the_silence_is_unknown(self):
        self.a_run()
        (self.snap.dir / force.LOG_ACTIVITY).unlink()
        self.watching = False                   # a `watch` from before #2193 writes none
        self.t += 600
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "silence_unknown")

    def test_a_watch_that_stopped_looking_vouches_for_nothing(self):
        self.a_run()
        self.watching = False
        self.t += 600
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "silence_unknown")
        self.assertIn("watch %s" % self.snap.id, reply["detail"])

    def test_a_run_long_past_its_launch_is_loaded_whatever_its_steps_say(self):
        # A lost `console_ready` step, or a fixture run of hours: the window is asked all the same.
        for args, steps in ((SESSION_ARGS, ("snapshot", "launch", "window")), (FIXTURE_ARGS, ())):
            with self.subTest(args=args):
                self.setUp()
                self.a_run(args=args, steps=steps)
                self.t += force.LOAD_PHASE_S + 1
                self.responding = True
                reply, code = self.force_stop()
                self.assert_nothing_ended(reply, code, "not_stuck")
                self.assertEqual(reply["saw"]["phase"], "loaded")

    def test_a_failed_console_step_leaves_the_run_in_its_load(self):
        # Review finding 4: `console_ready` is recorded with its error too; only an ok one ends the load.
        self.a_run(steps=("snapshot", "launch", "window", ("console_ready", "load_hung")))
        self.t += force.STUCK_S + 1
        self.responding = True                  # a loading screen that pumps its messages
        reply, code = self.force_stop()
        self.assertEqual((code, reply["stuck"]["phase"]), (0, "load"), reply)

    def test_a_loaded_game_whose_window_answers_is_not_stuck(self):
        self.a_run()
        self.t += 600
        self.responding = True                  # silent, but idle: an idle game logs nothing
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "not_stuck")
        self.assertTrue(reply["saw"]["window"]["responding"])

    def test_a_load_must_be_silent_too(self):
        self.a_run(steps=("snapshot", "launch", "window"))
        self.t += force.STUCK_S - 30
        reply, code = self.force_stop()
        self.assert_nothing_ended(reply, code, "not_stuck")
        self.assertEqual(reply["saw"]["phase"], "load")

    # -- ending the game

    def test_a_stuck_loaded_game_with_no_server_is_ended_once_and_restored_here_once(self):
        self.a_run()
        self.t += force.STUCK_S + 1
        reply, code = self.force_stop()
        self.assertEqual((code, reply["outcome"], reply["restore_by"]), (0, "force_ended", "stop --force"), reply)
        self.assertEqual(self.kills, [GAME])
        self.assertEqual(self.cli_calls, [["restore", self.snap.id, "--unless-judged"]])
        self.assertEqual(reply["stuck"]["phase"], "loaded")
        self.assertFalse(reply["stuck"]["window"]["responding"])
        entry = [e for e in snapshot.journal(self.snap) if e.get("event") == force.FORCE_EVENT]
        self.assertEqual([(e["outcome"], e["pid"], e["created"]) for e in entry], [("ended", GAME.pid, GAME.created)])
        self.assertTrue(all(h.closed for h in self.helpers))

    def test_a_loaded_game_with_no_window_to_find_does_not_answer(self):
        self.a_run()
        self.t += force.STUCK_S + 1
        self.window_shown = False
        reply, code = self.force_stop()
        self.assertEqual((code, reply["stuck"]["window"]), (0, {"exists": False, "responding": False}), reply)
        self.assertEqual(self.kills, [GAME])

    def test_the_restore_here_waits_for_watch_to_record_the_exit(self):
        self.a_run()
        self.t += force.STUCK_S + 1
        naps = []
        self.watch_records_exit = False

        def watch_late():
            naps.append(self.t)
            if len(naps) == 5:
                snapshot.record(self.snap, "game_exited")
        self.on_nap = watch_late
        reply, code = self.force_stop()
        self.assertEqual(code, 0)
        exited = self.events().index("game_exited")
        self.assertLess(exited, self.events().index("restored"))

    def test_a_game_stuck_in_its_load_is_ended_whatever_its_window_says(self):
        self.a_run(steps=("snapshot", "launch", "window"))
        self.t += force.STUCK_S + 1
        self.responding = True
        reply, code = self.force_stop()
        self.assertEqual((code, reply["stuck"]["phase"]), (0, "load"), reply)
        self.assertEqual(self.kills, [GAME])

    def test_a_fresh_save_run_is_its_own_phase(self):
        self.a_run(args=FIXTURE_ARGS, steps=())
        self.t += force.STUCK_S + 1
        self.responding = True
        reply, code = self.force_stop()
        self.assertEqual((code, reply["stuck"]["phase"]), (0, "fresh_save_run"), reply)

    # -- exactly one restore

    def test_with_a_busy_server_the_session_restores_and_this_never_posts_or_restores(self):
        # start is blocked: its own stop restores once it sees its game gone. Nothing is queued behind it.
        self.a_run()
        self.t += force.STUCK_S + 1
        self.info, self.state = {"pid": 1, "port": 2}, "busy"
        naps = []

        def the_blocked_start_finishes():
            naps.append(1)
            if len(naps) == 8:
                snapshot.record(self.snap, "restored", restored=[], removed=[])
                self.info, self.state = None, "stale"   # its stop was final: the server is gone
        self.on_nap = the_blocked_start_finishes
        reply, code = self.force_stop()
        self.assertEqual((code, reply["restore_by"], reply["verdict"]), (0, "session", "restored"), reply)
        self.assertEqual((self.posts, self.cli_calls), ([], []))

    def test_a_busy_server_with_no_verdict_is_left_to_finish_the_run(self):
        self.a_run()
        self.t += force.STUCK_S + 1
        self.info, self.state = {"pid": 1, "port": 2}, "busy"
        reply, code = self.force_stop()
        self.assertEqual((code, reply["restore_by"], reply["verdict"]), (2, "session", None))
        self.assertIn("python3 -m game_qa stop", reply["next"])
        self.assertEqual((self.posts, self.cli_calls), ([], []))

    def test_a_server_that_answers_and_holds_this_run_is_asked_to_stop_once(self):
        self.a_run()
        self.t += force.STUCK_S + 1
        self.info, self.state = {"pid": 1, "port": 2}, "live"
        reply, code = self.force_stop()
        self.assertEqual((code, reply["restore_by"], reply["verdict"]), (0, "session", "restored"), reply)
        self.assertEqual([verb for verb, _ in self.posts], ["status", "stop"])
        self.assertEqual(self.cli_calls, [])

    def test_a_stop_reply_that_finished_nothing_counts_for_nothing(self):
        # Review finding 2: a session that never began answers {"outcome": None}; no verdict, so no exit 0.
        self.a_run()
        self.t += force.STUCK_S + 1
        self.info, self.state = {"pid": 1, "port": 2}, "live"
        self.stop_reply = ({"outcome": None, "snapshot": None}, 0)
        reply, code = self.force_stop()
        self.assertEqual((code, reply["verdict"]), (2, None), reply)
        self.assertEqual([verb for verb, _ in self.posts], ["status", "stop"])           # posted once only
        self.assertEqual(self.cli_calls, [])

    def test_a_server_that_holds_another_run_or_none_leaves_the_restore_here(self):
        for held in (None, "20261201T080000Z"):
            with self.subTest(held=held):
                self.setUp()
                self.a_run()
                self.t += force.STUCK_S + 1
                self.info, self.state, self.session_run = {"pid": 1, "port": 2}, "live", held
                reply, code = self.force_stop()
                self.assertEqual((code, reply["restore_by"]), (0, "stop --force"), reply)
                self.assertIn("server_other_run", reply)
                self.assertEqual([verb for verb, _ in self.posts], ["status"])          # never `stop`
                self.assertEqual(self.cli_calls, [["restore", self.snap.id, "--unless-judged"]])

    def test_a_server_that_died_without_a_verdict_leaves_the_restore_here(self):
        self.a_run()
        self.t += force.STUCK_S + 1
        self.info, self.state = {"pid": 1, "port": 2}, "busy"
        self.on_nap = lambda: setattr(self, "state", "stale")
        reply, code = self.force_stop()
        self.assertEqual((code, reply["restore_by"]), (0, "stop --force"), reply)
        self.assertIn("server_gone", reply)
        self.assertEqual(self.cli_calls, [["restore", self.snap.id, "--unless-judged"]])

    def test_a_restore_another_path_judged_first_changes_nothing_here(self):
        self.a_run()
        self.t += force.STUCK_S + 1

        def judged_first(argv):
            self.cli_calls.append(list(argv))
            return {"restored": [], "removed": [], "held": False, "reason": "already_judged",
                    "verdict": "restored"}, 0
        self.run_cli = judged_first
        reply, code = self.force_stop()
        self.assertEqual((code, reply["restore_by"]), (0, "session"))

    def test_a_game_gone_by_the_kill_is_reported_so_and_the_run_still_restored_once(self):
        # Review finding 3: it exited by itself during the probe.
        self.a_run()
        self.t += force.STUCK_S + 1
        self.on_nap = lambda: setattr(self, "game_up", False) if not self.kills else None
        reply, code = self.force_stop()
        self.assertEqual((code, reply["outcome"], reply["ended"]), (0, "already_exited", False), reply)
        self.assertEqual(self.cli_calls, [["restore", self.snap.id, "--unless-judged"]])

    def test_a_held_restore_is_reported_for_the_owner(self):
        self.a_run()
        self.t += force.STUCK_S + 1

        def held(argv):
            self.cli_calls.append(list(argv))
            snapshot.record(self.snap, "held", reason="modified_after_exit")
            return {"restored": [], "removed": [], "held": True, "reason": "modified_after_exit"}, 2
        self.run_cli = held
        reply, code = self.force_stop()
        self.assertEqual((code, reply["held"]), (2, True))
        self.assertIn("a hold is the owner's", reply["next"])


class LogActivityTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.user = base / "user"
        (self.user / "logs").mkdir(parents=True)
        self.snap = snapshot.take(self.user, base / "backups")
        self.t = 0
        clock = mock.patch.object(snapshot, "_drive_clock", lambda folder: dt.datetime(
            2026, 12, 1, 9, 0, tzinfo=dt.timezone.utc) + dt.timedelta(seconds=self.t))
        clock.start()
        self.addCleanup(clock.stop)

    def record(self) -> dict:
        return json.loads((self.snap.dir / force.LOG_ACTIVITY).read_text())

    def test_it_notes_when_either_log_last_changed(self):
        activity = force.LogActivity(self.snap, self.user)
        activity.look()
        self.assertEqual((self.record()["since"], self.record()["moved"]), ("2026-12-01T09:00:00Z",) * 2)
        self.assertEqual(self.record()["logs"], {"error.log": None, "debug.log": None})
        self.t = 30
        activity.look()                         # nothing changed: the time it last moved stays
        self.assertEqual(self.record()["moved"], "2026-12-01T09:00:00Z")
        (self.user / "logs" / "debug.log").write_text("x\n")
        self.t = 40
        activity.look()
        self.assertEqual((self.record()["since"], self.record()["moved"]),
                         ("2026-12-01T09:00:00Z", "2026-12-01T09:00:40Z"))
        self.t = 300
        activity.look()                         # `watch` keeps looking: nothing changed
        self.assertEqual(force.silence(self.snap, self.user)["silent_s"], 260.0)
        self.t = 300 + force.FRESH_S + 1        # and then stops
        self.assertIsNone(force.silence(self.snap, self.user)["silent_s"])
        self.t = 300
        activity.look()
        with open(self.user / "logs" / "error.log", "a") as f:
            f.write("y\n")
        self.assertEqual(force.silence(self.snap, self.user)["silent_s"], 0.0)

    def test_a_log_it_cannot_read_leaves_the_silence_unknown(self):
        activity = force.LogActivity(self.snap, self.user)
        with mock.patch.object(force, "log_signature", side_effect=PermissionError("held")):
            activity.look()
        self.assertIn("error", self.record())
        self.assertIsNone(force.silence(self.snap, self.user)["silent_s"])


if __name__ == "__main__":
    unittest.main()
