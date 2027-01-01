"""game_qa/server.py and game_qa/client.py: the session server and the command-line verbs that talk to it.

Each server here is a real `http.server` on an ephemeral 127.0.0.1 port. Most hold `FakeSession`, the public
face of a `Session` answering from what the test sets, and run in a thread of this process. A server that must
be killed or signalled runs in a child process (`CHILD`), over a double whose `start` runs the protective verbs
for real (`snapshot`, `launch`, in-process, with `gate` patched). Where those verbs must judge a real run, the
session is a real `Session` over `fakes.FakeHelper` with the same in-process `python3 -m game_qa`. No game, no
Windows program and no PowerShell is started; every path is a temp folder.
"""
import contextlib
import datetime as dt
import http.client
import io
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from game_qa import __main__ as cli
from game_qa import client, crash_reporter, fakes, gate, overlay, profiling, server, session, snapshot
from game_qa import fixture as fixture_mod
from game_qa.console import ConsoleError, Reply
from game_qa.dap import DebuggerError
from game_qa.helper import Desk, HelperError
from game_qa.logtail import Pending

REPO = Path(__file__).resolve().parent
SNAP = "20261110T150000Z"
PERMISSION = "the owner granted launches for this session"
OVERLAY_WIN = r"C:\Users\someone\Documents\Paradox Interactive\Victoria 3\mod\te_qa_overlay"
OWNER_MOD = r"C:\Users\someone\Documents\Paradox Interactive\Victoria 3\mod\Vic3TimelineExtended"
IDLE = [gate.GpuSample(14, 1607, 10240)] * 5
RESTORED = {"restored": ["content_load.json"], "removed": [], "held": False, "reason": "", "outcome": "restored",
            "snapshot": SNAP, "overlay_removed": True, "report": "/backups/runs/%s/summary.md" % SNAP}


class FakeSession:
    """`Session`'s public face. Each verb records its call, then raises what `raises` holds for it or answers.
    `advance` waits for `release` (set by default), so a test can hold the server inside a verb. `stop` is
    idempotent like the real one: `stops` counts the stops that did anything."""

    def __init__(self):
        self.calls: list[tuple] = []
        self.raises: dict[str, BaseException] = {}
        self.stop_reply = dict(RESTORED)
        self.stops = 0
        self._stopped = None
        self.release = threading.Event()
        self.release.set()

    def _call(self, verb, *args):
        self.calls.append((verb, *args))
        if verb in self.raises:
            raise self.raises[verb]

    tick_settle = {"rounds": [{"settled_after_s": 4.0, "baseline_cores": 3.5}], "settled_after_s": 4.0}

    def start(self, permission, as_tag=None, setups=None, save=None, playset="mod_only", owner_confirmed_busy=False,
              switch_rules=None, game_args=None, add_mods=None, fixture_date=None, unresponsive_s=None, gui_from=None,
              tick_settle_s=None, slow_load=None, wake_screen=False):
        self._call("start", permission, as_tag, setups, save, playset, owner_confirmed_busy)
        self.gui_from = gui_from
        self.switch_rules = switch_rules
        self.game_args, self.add_mods = game_args, add_mods
        self.fixture_date = fixture_date
        self.unresponsive_s = unresponsive_s
        self.tick_settle_s = tick_settle_s
        self.slow_load = slow_load
        return {"snapshot": SNAP, "pid": 7, "country": as_tag, "run_dir": "/backups/runs/" + SNAP}

    def make_fixture(self, permission, until, playset="mod_only", owner_confirmed_busy=False, max_hours=None):
        self._call("make_fixture", permission, until, playset, owner_confirmed_busy, max_hours)
        self.release.wait(10)
        return {"made": True, "save": "te_qa_fixture_0123456789ab_d19000101", "stop": self.stop()}

    def console(self, text):
        self._call("console", text)
        return Reply(text, True, ["done"])

    def run_setup(self, name):
        self._call("run_setup", name)
        return ["first line", "second line"]

    def add_setup(self, name, script):
        self._call("add_setup", name, script)
        return {"name": name, "event": "te_qa.100", "revision": 1, "loaded": True, "tries": 3, "waited_s": 42.0,
                "slots_left": 29}

    def press(self, key):
        self._call("press", key)
        return {"key": key, "scan": 1}

    def events(self):
        self._call("events")
        return [Pending(10, "x.1", 2)]

    def pick(self, index, event=None):
        self._call("pick", index, event)
        return {"event": "x.1", "numeric_id": 10, "index": index, "options": 2, "ambiguous": False,
                "reply": ["Selected option %d of x.1" % index]}

    def read(self, exprs):
        self._call("read", list(exprs))
        return [session.Read(e, True, "1.5", 1.5) for e in exprs]

    def tag(self, tag):
        self._call("tag", tag)

    def enter_game(self, via="country"):
        self._call("enter_game", via)
        return {"entered": True, "clicks": [[945, 708], [1769, 1053]], "before": (1836, 1, 11), "after": (1836, 1, 15)}

    def advance(self, days):
        self._call("advance", days)
        self.release.wait(10)
        return (1836, 2, 1)

    def shot(self):
        self._call("shot")
        return Path("/backups/runs/%s/shot_01.png" % SNAP)

    def click(self, x, y, console=False, input_line=None):
        self._call("click", x, y, *(("console", input_line) if console or input_line is not None else ()))
        if x is None:
            return {"console": {"pixel": [216, 588]}, "keyboard_away": False}
        return {"pixel": [round(1920 * x), round(1080 * y)], "screenshot": "/backups/runs/%s/shot_01.png" % SNAP}

    def wheel(self, x, y, notches):
        self._call("wheel", x, y, notches)
        return {"pixel": [round(1920 * x), round(1080 * y)], "notches": notches, "keyboard_away": True}

    def drag(self, x1, y1, x2, y2):
        self._call("drag", x1, y1, x2, y2)
        return {"pixels": [[round(1920 * x1), round(1080 * y1)], [round(1920 * x2), round(1080 * y2)]],
                "keyboard_away": True}

    def profiler_roots(self, box=None, as_shown=False):
        self._call("profiler_roots", box, *(("as_shown",) if as_shown else ()))
        return {"lines": ["Opened Script.Profiling.Gui"], "opened": True, "box": box or [0.2, 0.3, 0.8, 0.9],
                "screenshot": "/backups/runs/%s/shot_01.png" % SNAP, "crop": "/backups/runs/%s/profiler_roots_01.png"
                % SNAP, "scale": 1}

    def gui_show(self, type_name, repo, context="player", width=520, variables=None, outlines=False, scale=None,
                 setup=None, keep=False, sync_only=None, force_sync=False):
        self._call("gui_show", type_name, repo, context, width, variables, outlines, scale, setup, keep)
        self.sync_options = (sync_only, force_sync)
        return {"type": type_name, "crop": "/backups/runs/%s/gui_01_%s.png" % (SNAP, type_name), "log": []}

    def gui_hide(self):
        self._call("gui_hide")
        return {"cleared": True, "variables_cleared": []}

    def try_event(self, event, setup, reads):
        self._call("try_event", event, setup, list(reads))
        return dict(self.try_event_reply, event=event, setup=setup)

    try_event_reply = {"shared_state": True, "option_count": 2, "complete": True, "options": []}

    def profile_start(self):
        self._call("profile_start")
        return {"date": [1931, 7, 3], "clear": ["Discarded 0 recorded frames"], "enable": ["Enabled"], "starts": 1}

    def profile_dump(self, label=None):
        self._call("profile_dump", label)
        return {"label": label or "1931_08_02", "date": [1931, 8, 2]}

    def profile_pops(self, label=None):
        self._call("profile_pops", label)
        return {"label": label or "1931_08_02", "file": "pop_stats_1931_08_02.csv", "folder": "logs/abc"}

    def status(self):
        self._call("status")
        return {"started": True, "stopped": self._stopped is not None, "snapshot": SNAP}

    def self_checks(self):
        self._call("self_checks")
        return {"live": True, "flushed": True, "run": SNAP, "broken": ["flushed_just_now"], "counts": {"BROKEN": 1},
                "checks": [{"name": "flushed_just_now", "verdict": "BROKEN", "source": "session",
                            "line": "common/a.txt:1: TE_SELF_CHECK BROKEN flushed_just_now"}]}

    def stop(self):
        self._call("stop")
        if self._stopped is None:
            self.stops += 1
            self._stopped = dict(self.stop_reply)
        return self._stopped


class Retrying(FakeSession):
    """`Session.stop` as it is: a stop that ended refused or game_left_up runs again at the next call; each run
    answers the next of `replies`."""

    def __init__(self, replies):
        super().__init__()
        self.replies = list(replies)

    def stop(self):
        self._call("stop")
        if self._stopped is None or self._stopped.get("outcome") in ("refused", "game_left_up"):
            self.stops += 1
            self._stopped = dict(self.replies.pop(0))
        return self._stopped


LEFT_UP = {"outcome": "game_left_up", "snapshot": SNAP, "stop_again": True, "overlay_kept": True,
           "next": "`python3 -m game_qa stop` again tries again to end it"}
BUSY = {"held": False, "refused": "busy", "outcome": "refused", "snapshot": SNAP, "stop_again": True}


class Handle:
    """What `client.spawn_server` returns, for a server in a thread of this process: its pid is this process's."""

    def __init__(self, srv: server.SessionServer):
        self.pid = os.getpid()
        self.thread = threading.Thread(target=srv.serve, daemon=True)
        self.thread.start()

    def poll(self):
        return None if self.thread.is_alive() else 0

    def wait(self, timeout=None):
        self.thread.join(timeout)
        if self.thread.is_alive():
            raise subprocess.TimeoutExpired("session-serve", timeout)
        return 0

    def terminate(self):
        pass


class ThreadSpawner:
    """`client.spawn_server` replaced: a `SessionServer` over the session `make` builds, in a thread."""

    def __init__(self, make):
        self.make = make
        self.handles: list[Handle] = []
        self.logs: list[Path] = []

    def __call__(self, backup_root, log):
        self.logs.append(Path(log))
        handle = Handle(server.SessionServer(self.make(), backup_root, port=0))
        self.handles.append(handle)
        return handle


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def tree(folder: Path) -> list:
    return sorted((str(p.relative_to(folder)), p.stat().st_mtime_ns, p.read_bytes())
                  for p in folder.rglob("*") if p.is_file())


def in_process_cli(argv):
    """`python3 -m game_qa <argv>` in this process, as `run_cli` gives it: (the reply, the exit code)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cli.main(list(argv))
    return json.loads(out.getvalue()), code


class ServerTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.backups = self.root / "backups"
        self.backups.mkdir()
        patch = mock.patch.dict(os.environ, {"VIC3_QA_BACKUPS": str(self.backups)})
        patch.start()
        self.addCleanup(patch.stop)
        self.threads: list[threading.Thread] = []
        self.addCleanup(self._end_servers)

    def _end_servers(self):
        if server.read_info(self.backups) is not None and client.server_state(server.read_info(self.backups)) == "live":
            client.call(self.backups, "stop", {}, timeout=10)
        for thread in self.threads:
            thread.join(10)
            self.assertFalse(thread.is_alive(), "a server thread was left running")

    @property
    def info_path(self) -> Path:
        return self.backups / server.SESSION_FILE

    def serve(self, fake: FakeSession | None = None) -> tuple[FakeSession, threading.Thread]:
        """A server over `fake` in a thread; returns once its session.json is there."""
        fake, thread, _srv = self.serve_with_server(fake)
        return fake, thread

    def serve_with_server(self, fake=None) -> tuple[FakeSession, threading.Thread, server.SessionServer]:
        fake = fake or FakeSession()
        srv = server.SessionServer(fake, self.backups, port=0)
        thread = threading.Thread(target=srv.serve, daemon=True)
        thread.start()
        self.threads.append(thread)
        self.wait_for(lambda: server.read_info(self.backups) is not None, "the server's session.json")
        return fake, thread, srv

    def wait_for(self, done, what: str, seconds: float = 10.0) -> None:
        deadline = time.monotonic() + seconds
        while not done():
            if time.monotonic() > deadline:
                self.fail("no %s within %g s" % (what, seconds))
            time.sleep(0.02)

    def run_cli(self, *argv):
        return in_process_cli(argv)

    def write_info(self, port: int, pid: int) -> dict:
        info = {"port": port, "pid": pid, "started": "2026-11-10T15:00:00Z", "token": "0" * 32}
        self.info_path.write_text(json.dumps(info), encoding="utf-8")
        return info


class AddSetupVerbTest(ServerTestCase):
    def test_add_setup_sends_the_files_text_under_its_name(self):
        fake, _thread = self.serve()
        script = self.backups / "late.txt"
        script.write_text("\ufeffset_variable = te_late\n", encoding="utf-8")
        reply, code = self.run_cli("add-setup", "late=%s" % script)
        self.assertEqual((code, reply["event"], reply["loaded"], reply["slots_left"]), (0, "te_qa.100", True, 29))
        self.assertEqual(fake.calls[-1], ("add_setup", "late", "set_variable = te_late\n"))

    def test_press_sends_the_key_named(self):
        fake, _thread = self.serve()
        self.assertEqual(self.run_cli("press", "esc"), ({"key": "esc", "scan": 1}, 0))
        self.assertEqual(fake.calls[-1], ("press", "esc"))

    def test_a_bad_argument_is_refused_before_the_server_is_asked(self):
        fake, _thread = self.serve()
        for spec in ("late", "late=%s" % (self.backups / "missing.txt")):
            reply, code = self.run_cli("add-setup", spec)
            self.assertEqual((code, reply["refused"]), (2, "bad_argument"), spec)
            self.assertNotIn("--setup", reply["detail"])
        self.assertEqual([c for c in fake.calls if c[0] == "add_setup"], [])

    def test_a_setup_with_a_dollar_is_refused_before_the_server_is_asked(self):
        fake, _thread = self.serve()
        script = self.backups / "late.txt"
        script.write_text('\ufeffset_variable = te_late\r\ndebug_log = "TE_QA law_$WHAT$"\r\n', encoding="utf-8")
        reply, code = self.run_cli("add-setup", "late=%s" % script)
        self.assertEqual((code, reply["refused"]), (2, "setup_parameterized"))
        self.assertIn("setup late: a $ on line 2 ", reply["detail"])
        self.assertEqual([c for c in fake.calls if c[0] == "add_setup"], [])

    def test_a_refusal_from_the_session_keeps_its_fields(self):
        fake = FakeSession()
        fake.raises["add_setup"] = session.SessionError("not_reloaded", "no reload", revision=1, seen=0, tries=30)
        self.serve(fake)
        script = self.backups / "late.txt"
        script.write_text("x = yes\n", encoding="utf-8")
        reply, code = self.run_cli("add-setup", "late=%s" % script)
        self.assertEqual((code, reply["refused"], reply["revision"], reply["seen"]), (2, "not_reloaded", 1, 0))



class ClickConsoleVerbTest(ServerTestCase):
    def test_click_passes_console_and_its_input_line(self):
        fake, _thread = self.serve()
        reply, code = self.run_cli("click", "--console")
        self.assertEqual((code, reply["keyboard_away"]), (0, False))
        self.assertEqual(fake.calls[-1], ("click", None, None, "console", None))
        self.run_cli("click", "0.5", "0.25", "--console", "--input-line", "0.1", "0.6")
        self.assertEqual(fake.calls[-1], ("click", 0.5, 0.25, "console", [0.1, 0.6]))
        self.run_cli("click", "0.5", "0.25")
        self.assertEqual(fake.calls[-1], ("click", 0.5, 0.25))


class WheelDragVerbTest(ServerTestCase):
    def test_wheel_and_drag_pass_their_numbers(self):
        fake, _thread = self.serve()
        reply, code = self.run_cli("wheel", "0.5", "0.25", "-3")
        self.assertEqual((code, reply["notches"]), (0, -3))
        self.assertEqual(fake.calls[-1], ("wheel", 0.5, 0.25, -3))
        reply, code = self.run_cli("drag", "0.1", "0.2", "0.3", "0.4")
        self.assertEqual((code, reply["pixels"]), (0, [[192, 216], [576, 432]]))
        self.assertEqual(fake.calls[-1], ("drag", 0.1, 0.2, 0.3, 0.4))


class ProfilerRootsVerbTest(ServerTestCase):
    def test_profiler_roots_passes_its_box_or_none(self):
        fake, _thread = self.serve()
        reply, code = self.run_cli("profiler-roots")
        self.assertEqual((code, reply["opened"], reply["crop"]), (0, True, "/backups/runs/%s/profiler_roots_01.png" % SNAP))
        self.assertEqual(fake.calls[-1], ("profiler_roots", None))
        reply, code = self.run_cli("profiler-roots", "--box", "0.1", "0.2", "0.9", "0.8")
        self.assertEqual((code, reply["box"]), (0, [0.1, 0.2, 0.9, 0.8]))
        self.assertEqual(fake.calls[-1], ("profiler_roots", [0.1, 0.2, 0.9, 0.8]))
        self.run_cli("profiler-roots", "--as-shown")
        self.assertEqual(fake.calls[-1], ("profiler_roots", None, "as_shown"))

class GuiVerbsTest(ServerTestCase):
    def test_gui_show_sends_the_callers_checkout_and_its_options(self):
        fake, _thread = self.serve()
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                             check=True).stdout.strip()
        reply, code = self.run_cli("gui-show", "te_x")
        self.assertEqual((code, reply["type"]), (0, "te_x"))
        self.assertEqual(fake.calls[-1], ("gui_show", "te_x", top, "player", 520, {}, False, None, None, False))
        self.run_cli("gui-show", "te_x", "--context", "je:je_x", "--width", "600", "--var", "a=b", "--var", "c=d",
                     "--outlines", "--scale", "1.25", "--setup", "fill", "--keep")
        self.assertEqual(fake.calls[-1], ("gui_show", "te_x", top, "je:je_x", 600, {"a": "b", "c": "d"}, True, 1.25,
                                          "fill", True))
        self.assertEqual(fake.sync_options, (None, False))
        self.run_cli("gui-show", "te_x", "--sync-only", "gui/a.gui", "--sync-only", "gui/b.gui", "--force-sync")
        self.assertEqual(fake.sync_options, (["gui/a.gui", "gui/b.gui"], True))

    def test_profile_pops_sends_its_label(self):
        fake, _thread = self.serve()
        reply, code = self.run_cli("profile", "pops", "before")
        self.assertEqual((code, reply["file"]), (0, "pop_stats_1931_08_02.csv"))
        self.assertEqual(fake.calls[-1], ("profile_pops", "before"))
        self.run_cli("profile", "pops")
        self.assertEqual(fake.calls[-1], ("profile_pops", None))

    def test_gui_show_waits_as_long_as_a_verb_and_the_reload(self):
        seen = {}

        def call(root, verb, body=None, timeout=client.VERB_TIMEOUT_S):
            seen["timeout"] = timeout
            return {}, 0
        with mock.patch.object(client, "call", call):
            in_process_cli(["gui-show", "te_x"])
        self.assertGreaterEqual(seen["timeout"], client.VERB_TIMEOUT_S + session.GUI_RELOAD_WAIT_MAX_S)

    def test_a_var_without_an_equals_sign_is_refused_before_anything_is_sent(self):
        fake, _thread = self.serve()
        reply, code = self.run_cli("gui-show", "te_x", "--var", "ab")
        self.assertEqual((code, reply["refused"]), (2, "bad_argument"))
        self.assertNotIn("gui_show", [c[0] for c in fake.calls])

    def test_gui_hide_routes_to_the_session(self):
        fake, _thread = self.serve()
        reply, code = self.run_cli("gui-hide")
        self.assertEqual((code, reply), (0, {"cleared": True, "variables_cleared": []}))
        self.assertEqual(fake.calls[-1], ("gui_hide",))


class VerbTest(ServerTestCase):
    def test_a_verb_round_trips_json(self):
        fake, _thread = self.serve()
        reply, code = self.run_cli("read", "c:FRA.gdp", "is_player = yes")
        self.assertEqual(code, 0)
        self.assertEqual(reply, {"reads": [{"expr": "c:FRA.gdp", "ok": True, "raw": "1.5", "value": 1.5},
                                           {"expr": "is_player = yes", "ok": True, "raw": "1.5", "value": 1.5}]})
        self.assertEqual(fake.calls[-1], ("read", ["c:FRA.gdp", "is_player = yes"]))
        self.assertEqual(self.run_cli("pick", "1", "x.1")[0]["index"], 1)
        self.assertEqual(fake.calls[-1], ("pick", 1, "x.1"))
        self.run_cli("pick", "0")
        self.assertEqual(fake.calls[-1], ("pick", 0, None))
        self.assertEqual(self.run_cli("console", "money 1000"),
                         ({"command": "money 1000", "ok": True, "lines": ["done"]}, 0))
        self.assertEqual(self.run_cli("events"), ({"pending": [{"numeric_id": 10, "event_id": "x.1", "options": 2}]}, 0))
        self.assertEqual(self.run_cli("run-setup", "border"), ({"name": "border", "lines": ["first line", "second line"]}, 0))
        self.assertEqual(self.run_cli("tag", "FRA"), ({"tag": "FRA"}, 0))
        self.assertEqual(self.run_cli("advance", "30"), ({"reached": [1836, 2, 1], "tick_settle": FakeSession.tick_settle}, 0))
        self.assertEqual(fake.calls[-1], ("advance", 30))
        self.assertEqual(self.run_cli("enter-game")[0]["after"], [1836, 1, 15])
        self.assertEqual(fake.calls[-1], ("enter_game", "country"))
        self.assertEqual(self.run_cli("enter-game", "--via", "back")[0]["after"], [1836, 1, 15])
        self.assertEqual(fake.calls[-1], ("enter_game", "back"))
        self.assertEqual(self.run_cli("shot"), ({"path": "/backups/runs/%s/shot_01.png" % SNAP}, 0))
        self.assertEqual(self.run_cli("click", "0.5", "0.25"),
                         ({"pixel": [960, 270], "screenshot": "/backups/runs/%s/shot_01.png" % SNAP}, 0))
        self.assertEqual(fake.calls[-1], ("click", 0.5, 0.25))
        status, code = self.run_cli("status")
        self.assertEqual(code, 0)
        self.assertEqual(status["server"]["pid"], os.getpid())
        self.assertEqual(status["session"]["snapshot"], SNAP)
        self.assertEqual(fake.stops, 0)

    def test_the_server_listens_on_localhost_only_and_wants_its_token(self):
        fake, _thread, srv = self.serve_with_server()
        info = server.read_info(self.backups)
        self.assertEqual(set(info), {"port", "pid", "started", "token"})
        self.assertEqual((info["pid"], srv.address), (os.getpid(), ("127.0.0.1", info["port"])))
        reply, code = client._post(dict(info, token="f" * 32), "events", {}, timeout=5)
        self.assertEqual((reply["refused"], code), ("forbidden", 2))
        self.assertNotIn(("events",), fake.calls)

    def test_no_session_is_refused(self):
        for argv in (("events",), ("read", "c:FRA.gdp"), ("stop",), ("status",), ("try-event", "x.1", "--read", "a")):
            with self.subTest(argv=argv):
                reply, code = self.run_cli(*argv)
                self.assertEqual((reply["refused"], code), ("no_session", 2))
        self.write_info(free_port(), os.getpid())     # names a port nothing listens on
        reply, code = self.run_cli("events")
        self.assertEqual((reply["refused"], code), ("no_session", 2))
        self.assertIn("recover", reply["detail"])

    def test_an_error_inside_a_verb_is_a_refusal_not_a_crash(self):
        fake, thread = self.serve()
        fake.raises = {
            "read": session.SessionError("no_stop", "the game did not stop", arrived=True),
            "console": ConsoleError("no_ack", "it never arrived", entered=None),
            "shot": HelperError("not_foreground", "the game's window is not in front"),
            "enter_game": DebuggerError("recv failed"),
            "tag": ZeroDivisionError("division by zero"),
        }
        self.assertEqual(self.run_cli("read", "c:FRA.gdp"),
                         ({"refused": "no_stop", "detail": "the game did not stop", "arrived": True}, 2))
        self.assertEqual(self.run_cli("console", "money 1"),
                         ({"refused": "no_ack", "detail": "it never arrived", "entered": None}, 2))
        self.assertEqual(self.run_cli("shot"),
                         ({"refused": "helper: not_foreground", "detail": "the game's window is not in front"}, 2))
        self.assertEqual(self.run_cli("enter-game"), ({"refused": "debugger", "detail": "recv failed"}, 2))
        self.assertEqual(self.run_cli("tag", "FRA"),
                         ({"refused": "error", "detail": "ZeroDivisionError: division by zero"}, 2))
        self.assertEqual(self.run_cli("advance", "0")[1], 0)          # the session judges its arguments, not the server
        reply, code = client.call(self.backups, "no_such_verb", {})
        self.assertEqual((reply["refused"], code), ("unknown_verb", 2))
        reply, code = client.call(self.backups, "pick", {"event": "x.1"})
        self.assertEqual((reply["refused"], code), ("bad_argument", 2))
        # still serving, and nothing was stopped
        self.assertEqual(self.run_cli("events")[1], 0)
        self.assertTrue(thread.is_alive())
        self.assertEqual(fake.stops, 0)

    def test_try_event_exits_0_only_when_every_option_was_picked(self):
        fake, _thread = self.serve()
        reply, code = self.run_cli("try-event", "x.1", "--setup", "border", "--read", "c:FRA.infamy", "--read", "a = b")
        self.assertEqual((reply["complete"], code), (True, 0))
        self.assertEqual(fake.calls[-1], ("try_event", "x.1", "border", ["c:FRA.infamy", "a = b"]))
        fake.try_event_reply = dict(FakeSession.try_event_reply, complete=False,
                                    options=[{"index": 0, "fired": False, "did_not_fire": True}])
        reply, code = self.run_cli("try-event", "x.1", "--read", "c:FRA.infamy")
        self.assertEqual((reply["options"][0]["did_not_fire"], code), (True, 2))
        self.assertEqual(fake.calls[-1], ("try_event", "x.1", None, ["c:FRA.infamy"]))

    def test_a_verb_that_outlasts_its_timeout_is_no_answer_and_ends_nothing(self):
        fake, thread = self.serve()
        fake.release.clear()
        reply, code = client.call(self.backups, "advance", {"days": 5}, timeout=0.3)
        self.assertEqual((reply["refused"], code), ("no_answer", 2))
        fake.release.set()
        self.wait_for(lambda: client.call(self.backups, "status", {}, timeout=2)[1] == 0, "an answer to status")
        self.assertTrue(thread.is_alive())
        self.assertEqual(fake.stops, 0)


class SelfChecksVerbTest(ServerTestCase):
    """`selfchecks` (#1601): the live session is asked, so that it flushes the game's log first; any other run,
    and a session that does not answer, are read from the files."""

    def run_folder(self, run_id: str, *messages: str) -> None:
        folder = self.backups / "runs" / run_id
        folder.mkdir(parents=True)
        (folder / "steps.jsonl").write_text(json.dumps({"verb": "fixture", "outcome": "not_used", "save": "x"}) + "\n",
                                            encoding="utf-8")
        (folder / "debug.log").write_text("".join("[18:27:01][jomini_effect_impl.cpp:459]: %s\n" % m for m in messages),
                                          encoding="utf-8")

    def live(self) -> FakeSession:
        fake, _thread = self.serve()
        self.assertEqual(client.call(self.backups, "start", {"permission": PERMISSION})[1], 0)
        self.assertEqual(server.read_info(self.backups)["snapshot"], SNAP)
        return fake

    def test_the_live_sessions_run_is_asked_of_the_session_which_flushes_first(self):
        fake = self.live()
        self.run_folder(SNAP, "common/a.txt:1: TE_SELF_CHECK OK on_disk_already")
        reply, code = self.run_cli("selfchecks")
        self.assertEqual(code, 0)
        self.assertEqual(reply, fake.self_checks())
        self.assertEqual(fake.calls.count(("self_checks",)), 2)        # the verb's, and the line above
        reply, code = self.run_cli("selfchecks", "--run", SNAP)
        self.assertEqual((code, reply["flushed"], reply["broken"]), (0, True, ["flushed_just_now"]))

    def test_another_run_is_read_from_its_files_and_the_session_is_left_alone(self):
        fake = self.live()
        self.run_folder(SNAP)
        self.run_folder("20261109T120000Z", "common/a.txt:1: TE_SELF_CHECK BROKEN yesterdays")
        reply, code = self.run_cli("selfchecks", "--run", "20261109T120000Z")
        self.assertEqual((code, reply["live"], reply["broken"]), (0, False, ["yesterdays"]))
        self.assertNotIn("flushed", reply)
        self.assertNotIn(("self_checks",), fake.calls)

    def test_a_session_that_refuses_still_leaves_the_files_to_read(self):
        fake = self.live()
        self.run_folder(SNAP, "common/a.txt:1: TE_SELF_CHECK OK on_disk_already")
        fake.raises["self_checks"] = session.SessionError("not_started", "no run folder yet")
        reply, code = self.run_cli("selfchecks")
        self.assertEqual((code, reply["live"], reply["flushed"]), (0, True, False))
        self.assertEqual(reply["not_flushed"], {"refused": "not_started", "detail": "no run folder yet"})
        self.assertEqual([c["name"] for c in reply["checks"]], ["on_disk_already"])
        self.assertEqual(fake.stops, 0)

    def test_with_no_run_folder_the_verb_is_refused_and_asks_nobody(self):
        fake = self.live()
        reply, code = self.run_cli("selfchecks")
        self.assertEqual((reply["refused"], code), ("no_run", 2))
        self.assertNotIn(("self_checks",), fake.calls)


class ProfileVerbTest(ServerTestCase):
    """#1700: `profile start` and `profile dump` go to the session; `profile summary` reads the run folder alone."""

    def test_start_and_dump_reach_the_session(self):
        fake, _thread = self.serve()
        reply, code = self.run_cli("profile", "start")
        self.assertEqual((code, reply["starts"]), (0, 1))
        self.assertEqual(fake.calls[-1], ("profile_start",))
        self.assertEqual(self.run_cli("profile", "dump", "A")[0]["label"], "A")
        self.assertEqual(fake.calls[-1], ("profile_dump", "A"))
        self.assertEqual(self.run_cli("profile", "dump")[0]["label"], "1931_08_02")
        self.assertEqual(fake.calls[-1], ("profile_dump", None))

    def test_a_refusal_keeps_its_fields(self):
        fake = FakeSession()
        fake.raises["profile_dump"] = session.SessionError("rows_mismatch", "not that dump")
        self.serve(fake)
        self.assertEqual(self.run_cli("profile", "dump", "A"),
                         ({"refused": "rows_mismatch", "detail": "not that dump"}, 2))

    def run_folder(self, run_id: str) -> Path:
        """A run folder as a session leaves it: a start with a variant folder, a profile start, dump A."""
        folder = self.backups / "runs" / run_id
        folder.mkdir(parents=True)
        variant = self.root / "variant"
        (variant / "common").mkdir(parents=True)
        (variant / "common" / "x.txt").write_text("x")
        steps = [{"verb": "start", "outcome": "ok", "add_mods": [{"windows": r"D:\variant", "wsl": str(variant),
                                                                  "name": "v", "version": "1"}]},
                 {"verb": "profile_start", "outcome": "ok", "date": [1931, 7, 3]},
                 {"verb": "profile_dump", "outcome": "ok", "label": "A", "date": [1931, 7, 4]}]
        (folder / "steps.jsonl").write_text("".join(json.dumps(step) + "\n" for step in steps), encoding="utf-8")
        first = profiling.frame_of(1931, 7, 3, 6)
        tt, sp = profiling.dump_paths(folder, "A")
        tt.write_text(",".join(profiling.TT_HEADER) + "\n" + "".join("%d,MoveArmies,1,1,0\n" % (first + 6 * n)
                                                                      for n in range(4)), encoding="utf-8")
        sp.write_text("# type, location, time (seconds), call count\ntrigger common/x.txt:1 0.25 10\n"
                      "trigger common/y.txt:1 0.5 10\n", encoding="utf-8")
        (folder / profiling.RUN_SERVER_LOG).write_text(
            "[10:00:00][jominiapplication.cpp:539]: Pause Toggled! Paused: false, PlayerID: 0\n"
            + "".join("[10:00:%02d][jominiapplication.cpp:539]: Processing Tick: %s\n"
                      % (n, profiling.frame_text(first + 6 * n)) for n in range(4))
            + "[10:00:04][jominiapplication.cpp:539]: Pause Toggled! Paused: true, PlayerID: 1\n", encoding="utf-8")
        return folder

    def test_summary_reads_the_newest_run_with_no_session(self):
        self.run_folder(SNAP)
        reply, code = self.run_cli("profile", "summary")
        self.assertEqual(code, 0, reply)
        self.assertEqual((reply["run"], reply["window"]["to"], reply["window"]["first_frame"]), (SNAP, "A", "1931.7.3.6"))
        self.assertEqual(reply["wall_clock"]["running"]["seconds_per_day"], 4.0)
        reply, code = self.run_cli("profile", "summary", "A", "--run", SNAP, "--top", "1")
        self.assertEqual((code, len(reply["script"]["top"])), (0, 1))

    def test_summary_tells_the_variants_files_from_the_mods_and_vanillas(self):
        self.run_folder(SNAP)
        game = self.root / "game"
        (game / "common").mkdir(parents=True)
        (game / "common" / "y.txt").write_text("y")
        reply, code = client.profile_summary(self.backups, None, ["A"], roots=lambda: [("vanilla", game)])
        self.assertEqual(code, 0, reply)
        self.assertEqual({row["file"]: row["origin"] for row in reply["script"]["top"]},
                         {"common/x.txt": "add_mod", "common/y.txt": "vanilla"})

    def test_summary_refusals(self):
        self.assertEqual(self.run_cli("profile", "summary")[0]["refused"], "no_run")
        self.run_folder(SNAP)
        reply, code = self.run_cli("profile", "summary", "B")
        self.assertEqual((reply["refused"], reply["run"], code), ("no_dump", SNAP, 2))
        self.assertEqual(self.run_cli("profile", "summary", "--top", "0")[0]["refused"], "bad_argument")
        self.assertEqual(self.run_cli("profile", "summary", "--run", "20991231T000000Z")[0]["refused"], "no_run")


class ExpiryTest(ServerTestCase):
    """R1: every request carries its client's expiry; the server never begins one whose time is up."""

    def test_a_request_whose_client_gave_up_never_runs(self):
        fake, _thread = self.serve()
        fake.release.clear()
        busy = threading.Thread(target=client.call, args=(self.backups, "advance", {"days": 5}, 10))
        busy.start()
        self.wait_for(lambda: ("advance", 5) in fake.calls, "the advance under way")
        reply, code = client.call(self.backups, "console", {"text": "money 1000"}, timeout=0.3)
        self.assertEqual((reply["refused"], code), ("no_answer", 2))
        self.assertIn("will not run later", reply["detail"])
        self.assertNotIn("Nothing was ended", reply["detail"])
        fake.release.set()
        busy.join(10)
        self.wait_for(lambda: client.call(self.backups, "status", {}, timeout=2)[1] == 0, "an answer to status")
        self.assertNotIn(("console", "money 1000"), fake.calls)

    def test_a_stop_whose_client_gave_up_never_runs(self):
        fake, thread = self.serve()
        fake.release.clear()
        busy = threading.Thread(target=client.call, args=(self.backups, "advance", {"days": 5}, 10))
        busy.start()
        self.wait_for(lambda: ("advance", 5) in fake.calls, "the advance under way")
        self.assertEqual(client.call(self.backups, "stop", {}, timeout=0.3)[0]["refused"], "no_answer")
        fake.release.set()
        busy.join(10)
        self.wait_for(lambda: client.call(self.backups, "status", {}, timeout=2)[1] == 0, "an answer to status")
        self.assertEqual(fake.stops, 0)
        self.assertTrue(thread.is_alive())

    def test_a_request_without_an_expiry_is_refused_unrun(self):
        fake, _thread = self.serve()
        info = server.read_info(self.backups)
        for headers in ({}, {server.EXPIRES_HEADER: "soon"}):
            with self.subTest(headers=headers):
                conn = http.client.HTTPConnection(server.HOST, info["port"], timeout=5)
                conn.request("POST", "/events", body=b"{}", headers={server.TOKEN_HEADER: info["token"], **headers})
                response = conn.getresponse()
                answer = json.loads(response.read())
                conn.close()
                self.assertEqual((response.status, answer["reply"]["refused"]), (400, "bad_request"))
        self.assertNotIn(("events",), fake.calls)

    def test_expiry_is_judged_by_the_servers_clock(self):
        fake = FakeSession()
        srv = server.SessionServer(fake, self.backups, port=0, now=lambda: server.machine_clock() + 3600)
        thread = threading.Thread(target=srv.serve, daemon=True)
        thread.start()
        self.threads.append(thread)
        self.wait_for(lambda: server.read_info(self.backups) is not None, "the server's session.json")
        reply, code = client._post(server.read_info(self.backups), "events", {}, timeout=5)
        self.assertEqual((reply["refused"], code), ("expired", 2))
        self.assertNotIn(("events",), fake.calls)
        srv._now = server.machine_clock
        self.assertEqual(client.call(self.backups, "stop", {}, timeout=5)[1], 0)


class HardeningTest(ServerTestCase):
    def test_session_json_stays_readable_by_its_owner_only(self):
        self.serve()
        self.assertEqual(self.info_path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(client.call(self.backups, "start", {"permission": PERMISSION})[1], 0)
        self.assertEqual(server.read_info(self.backups)["snapshot"], SNAP)          # rewritten with the snapshot
        self.assertEqual(self.info_path.stat().st_mode & 0o777, 0o600)

    def test_a_token_of_any_text_is_refused_not_a_crash(self):
        fake, thread = self.serve()
        info = server.read_info(self.backups)
        for token in ("é" * 32, "", info["token"][:-1]):
            with self.subTest(token=token):
                reply, code = client._post(dict(info, token=token), "events", {}, timeout=5)
                self.assertEqual((reply["refused"], code), ("forbidden", 2))
        self.assertNotIn(("events",), fake.calls)
        self.assertTrue(thread.is_alive())

    def test_a_connection_that_sends_nothing_does_not_stall_stop(self):
        self.assertIsNotNone(server._Handler.timeout)              # the real server's, not only this test's
        self.assertLess(server._Handler.timeout, client.STATUS_TIMEOUT_S / 1.5)   # status answers past one
        with mock.patch.object(server._Handler, "timeout", 0.5):
            fake, thread = self.serve()
            silent = socket.create_connection(("127.0.0.1", server.read_info(self.backups)["port"]))
            self.addCleanup(silent.close)
            time.sleep(0.1)
            self.assertEqual(client.call(self.backups, "stop", {}, timeout=5), (RESTORED, 0))
            thread.join(10)
        self.assertEqual(fake.stops, 1)


class CleanStopTest(unittest.TestCase):
    def test_a_clean_stop_leaves_nothing_of_the_run(self):
        self.assertTrue(server.clean_stop(RESTORED))
        self.assertTrue(server.clean_stop({"outcome": None, "snapshot": None, "overlay_removed": True}))
        for reply in (dict(RESTORED, overlay_kept=True, overlay_kept_because="removing it failed"),
                      {"outcome": None, "snapshot": None, "snapshot_unknown": True, "overlay_removed": True},
                      {"outcome": "game_left_up", "snapshot": SNAP}, dict(RESTORED, held=True, outcome="held"),
                      {"outcome": "refused", "refused": "busy"}):
            with self.subTest(reply=reply):
                self.assertFalse(server.clean_stop(reply))


class StopTest(ServerTestCase):
    def test_stop_answers_then_the_server_exits_and_removes_its_file(self):
        fake, thread = self.serve()
        port = server.read_info(self.backups)["port"]
        reply, code = self.run_cli("stop")
        self.assertEqual((reply, code), (RESTORED, 0))
        thread.join(10)
        self.assertFalse(thread.is_alive())
        self.assertFalse(self.info_path.exists())
        with self.assertRaises(ConnectionRefusedError):
            socket.create_connection(("127.0.0.1", port), timeout=2).close()
        self.assertEqual(fake.stops, 1)
        self.assertEqual(self.run_cli("status")[0]["refused"], "no_session")

    def test_a_final_stop_that_held_or_failed_exits_2_and_ends_the_server(self):
        for stop_reply in ({"restored": [], "removed": [], "held": True, "reason": "other_game_ran", "outcome": "held"},
                           {"snapshot": SNAP, "outcome": "error", "notes": ["stop failed: OSError()"]},
                           dict(LEFT_UP, stop_again=False, next="once no Victoria 3 process runs: `recover`")):
            with self.subTest(outcome=stop_reply["outcome"]):
                fake = FakeSession()
                fake.stop_reply = stop_reply
                _fake, thread = self.serve(fake)
                self.assertEqual(self.run_cli("stop"), (stop_reply, 2))
                thread.join(10)
                self.assertFalse(thread.is_alive())
                self.assertFalse(self.info_path.exists())

    def test_a_stop_that_can_be_retried_keeps_the_server_and_stop_again_runs_it_again(self):
        # R7, B3: `next` says "`stop` again", so the server must still be there to run it.
        fake = Retrying([LEFT_UP, BUSY, RESTORED])
        _fake, thread = self.serve(fake)
        self.assertEqual(self.run_cli("stop"), (LEFT_UP, 2))
        self.assertTrue(thread.is_alive())
        self.assertEqual(self.run_cli("status")[1], 0)
        self.assertEqual(self.run_cli("stop"), (BUSY, 2))
        self.assertTrue(thread.is_alive())
        self.assertEqual(self.run_cli("stop"), (RESTORED, 0))
        thread.join(10)
        self.assertFalse(thread.is_alive())
        self.assertFalse(self.info_path.exists())
        self.assertEqual(fake.stops, 3)

    def test_a_signal_with_a_stop_still_retryable_leaves_word_of_what_works(self):
        fake = Retrying([LEFT_UP, LEFT_UP])
        log = io.StringIO()
        srv = server.SessionServer(fake, self.backups, port=0, log=log)
        thread = threading.Thread(target=srv.serve, daemon=True)
        thread.start()
        self.threads.append(thread)
        self.wait_for(lambda: server.read_info(self.backups) is not None, "the server's session.json")
        self.assertEqual(self.run_cli("stop"), (LEFT_UP, 2))
        srv._signalled = signal.SIGTERM
        client.call(self.backups, "status", {}, timeout=5)
        thread.join(10)
        self.assertFalse(thread.is_alive())
        self.assertEqual(fake.stops, 2)
        self.assertIn("left unfinished", log.getvalue())
        self.assertIn("`python3 -m game_qa recover`", log.getvalue())

    def test_a_signal_after_a_stop_that_can_be_retried_runs_the_stop_once_more(self):
        fake = Retrying([LEFT_UP, RESTORED])
        _fake, thread, srv = self.serve_with_server(fake)
        self.assertEqual(self.run_cli("stop"), (LEFT_UP, 2))
        srv._signalled = signal.SIGTERM         # as if noted during a verb: the loop ends at its next turn
        client.call(self.backups, "status", {}, timeout=5)      # wakes the loop, if it is waiting for a request
        thread.join(10)
        self.assertFalse(thread.is_alive())
        self.assertEqual(fake.stops, 2)

    def test_a_server_never_removes_a_file_it_did_not_write(self):
        _fake, thread = self.serve()
        own = server.read_info(self.backups)
        theirs = dict(own, pid=1, token="e" * 32)
        self.info_path.write_text(json.dumps(theirs), encoding="utf-8")     # as if another server had written it
        self.assertEqual(client._post(own, "stop", {}, timeout=10)[1], 0)
        thread.join(10)
        self.assertFalse(thread.is_alive())
        self.assertEqual(server.read_info(self.backups), theirs)
        self.info_path.unlink()


class StartTest(ServerTestCase):
    def setUp(self):
        super().setUp()
        self.setup_file = self.root / "border.txt"
        self.setup_file.write_text("\ufeffset_variable = te_x\n", encoding="utf-8")

    def test_start_spawns_the_server_then_posts_start(self):
        fake = FakeSession()
        spawn = ThreadSpawner(lambda: fake)
        with mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("start", "--permission", PERMISSION, "--as", "FRA",
                                       "--setup", "border=%s" % self.setup_file, "--playset", "current",
                                       "--owner-confirmed-busy")
        self.assertEqual(code, 0, reply)
        self.assertEqual(fake.calls[0], ("start", PERMISSION, "FRA", {"border": "set_variable = te_x\n"}, None,
                                         "current", True))
        self.assertEqual(reply["snapshot"], SNAP)
        self.assertEqual(reply["server"]["pid"], os.getpid())
        self.assertEqual(Path(reply["server"]["log"]).parent, self.backups / "runs")
        self.assertEqual(server.read_info(self.backups)["snapshot"], SNAP)      # session.json names the run now
        self.threads.extend(h.thread for h in spawn.handles)
        self.assertEqual(self.run_cli("events")[1], 0)

    def test_game_args_and_variant_folders_reach_the_session_as_lists(self):
        fake = FakeSession()
        spawn = ThreadSpawner(lambda: fake)
        with mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("start", "--permission", PERMISSION, "--game-arg", "no_notifications",
                                       "--game-arg=-script_profiling", "--add-mod", r"D:\variant")
        self.assertEqual(code, 0, reply)
        self.assertEqual((fake.game_args, fake.add_mods), (["no_notifications", "-script_profiling"], [r"D:\variant"]))
        self.threads.extend(h.thread for h in spawn.handles)

    def test_switch_rule_reaches_the_session_as_a_mapping(self):
        fake = FakeSession()
        spawn = ThreadSpawner(lambda: fake)
        with mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("start", "--permission", PERMISSION, "--switch-rule", "tax_rule=tax_off",
                                       "--switch-rule", "merges_rule=merges_on")
        self.assertEqual(code, 0, reply)
        self.assertEqual(fake.switch_rules, {"tax_rule": "tax_off", "merges_rule": "merges_on"})
        self.threads.extend(h.thread for h in spawn.handles)

    def test_a_malformed_or_repeated_switch_rule_spawns_nothing(self):
        spawn = ThreadSpawner(FakeSession)
        with mock.patch.object(client, "spawn_server", spawn):
            for specs in (["tax_rule"], ["=tax_off"], ["tax_rule="], ["tax_rule=a", "tax_rule=b"]):
                argv = [arg for spec in specs for arg in ("--switch-rule", spec)]
                reply, code = self.run_cli("start", "--permission", PERMISSION, *argv)
                self.assertEqual((reply["refused"], code), ("bad_argument", 2), specs)
        self.assertEqual(spawn.handles, [])

    def test_a_setup_file_that_cannot_be_read_spawns_nothing(self):
        spawn = ThreadSpawner(FakeSession)
        with mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("start", "--permission", PERMISSION, "--setup", "border=%s" % (self.root / "no"))
            self.assertEqual((reply["refused"], code), ("bad_argument", 2))
            reply, code = self.run_cli("start", "--permission", PERMISSION, "--setup", "border")
            self.assertEqual((reply["refused"], code), ("bad_argument", 2))
        self.assertEqual(spawn.handles, [])

    def test_a_setup_with_a_dollar_spawns_nothing(self):
        spawn = ThreadSpawner(FakeSession)
        self.setup_file.write_text("set_variable = te_$KEY$\n", encoding="utf-8")
        with mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("start", "--permission", PERMISSION, "--setup", "border=%s" % self.setup_file)
        self.assertEqual((reply["refused"], code), ("setup_parameterized", 2))
        self.assertIn("setup border: a $ on line 1 ", reply["detail"])
        self.assertEqual(spawn.handles, [])

    def test_a_second_start_is_refused_while_one_runs(self):
        fake, _thread = self.serve()
        before = self.info_path.read_bytes()
        spawn = ThreadSpawner(FakeSession)
        with mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("start", "--permission", PERMISSION)
        self.assertEqual((reply["refused"], code), ("session_running", 2))
        self.assertEqual(spawn.handles, [])
        self.assertEqual(self.info_path.read_bytes(), before)
        # A second `start` posted to a server whose session has started touches nothing.
        self.assertEqual(client.call(self.backups, "start", {"permission": PERMISSION})[1], 0)
        reply, code = client.call(self.backups, "start", {"permission": PERMISSION})
        self.assertEqual((reply["refused"], code), ("session_running", 2))
        self.assertEqual([c[0] for c in fake.calls].count("start"), 1)
        self.assertEqual(fake.stops, 0)
        # A server deep in a verb answers nothing for now: it is running all the same.
        fake.release.clear()
        busy = threading.Thread(target=client.call, args=(self.backups, "advance", {"days": 5}, 10))
        busy.start()
        self.wait_for(lambda: ("advance", 5) in fake.calls, "the advance under way")
        with mock.patch.object(client, "STATUS_TIMEOUT_S", 0.3), mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("start", "--permission", PERMISSION)
        fake.release.set()
        busy.join(10)
        self.assertEqual((reply["refused"], code), ("session_running", 2))
        self.assertEqual(spawn.handles, [])
        self.assertEqual(self.info_path.read_bytes().decode("utf-8").count('"port"'), 1)

    def test_a_failed_start_whose_stop_can_be_retried_keeps_the_server_for_stop(self):
        fake = Retrying([RESTORED])
        fake.raises["start"] = session.SessionError("fixture_failed", "the fixture's run may have left its game up",
                                                    stop=LEFT_UP)
        spawn = ThreadSpawner(lambda: fake)
        with mock.patch.object(client, "spawn_server", spawn), mock.patch.object(client, "EXIT_WAIT_S", 0.5):
            reply, code = self.run_cli("start", "--permission", PERMISSION)
        self.threads.extend(h.thread for h in spawn.handles)
        self.assertEqual((reply["refused"], code), ("fixture_failed", 2))
        self.assertEqual(reply["next"], LEFT_UP["next"])           # the stop's own next, at the top
        self.assertNotIn("server_still_running", reply)            # it was not waited for: it serves on
        self.assertTrue(spawn.handles[0].thread.is_alive())
        self.assertEqual(self.run_cli("stop"), (RESTORED, 0))
        spawn.handles[0].thread.join(10)
        self.assertFalse(self.info_path.exists())

    def test_a_failed_start_runs_stop(self):
        for error, stops_itself in ((session.SessionError("no_permission", "say where the go-ahead came from"), False),
                                    (session.SessionError("launch_refused", "gpu_busy", reply={"refused": "gpu_busy"},
                                                          stop={"outcome": "restored"}), True)):
            with self.subTest(code=error.code):
                fake = FakeSession()
                fake.raises["start"] = error
                spawn = ThreadSpawner(lambda: fake)
                with mock.patch.object(client, "spawn_server", spawn):
                    reply, code = self.run_cli("start", "--permission", PERMISSION, "--as", "FRA")
                self.assertEqual((reply["refused"], code), (error.code, 2))
                # once: by the session's own start when it says so (its reply is final), else by the server
                self.assertEqual(fake.stops, 0 if stops_itself else 1)
                self.assertIn("stop", reply)
                if stops_itself:
                    self.assertEqual(reply["reply"], {"refused": "gpu_busy"})
                    self.assertEqual(reply["stop"], {"outcome": "restored"})
                # the client waited for the server to exit, and its file is gone
                self.assertFalse(spawn.handles[0].thread.is_alive())
                self.assertFalse(self.info_path.exists())

    def test_a_server_that_does_not_come_up_is_reported_with_its_log(self):
        class Dead:
            pid = 999_999

            def poll(self):
                return 1

            def wait(self, timeout=None):
                return 1

            def terminate(self):
                pass

        def spawn(backup_root, log):
            Path(log).write_text("Traceback: cannot read the game version\n", encoding="utf-8")
            return Dead()
        with mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("start", "--permission", PERMISSION)
        self.assertEqual((reply["refused"], code), ("server_failed", 2))
        self.assertIn("cannot read the game version", reply["detail"])


class FixtureVerbTest(ServerTestCase):
    """#1602: `fixture --until DATE` works out its plan in the client (`--dry-run` stops there), then spawns a
    server and posts `fixture`, which makes the fixture and stops; `start --fixture DATE` passes the date on."""

    def setUp(self):
        super().setUp()
        user, deploy = self.root / "user", self.root / "deploy"
        (user / "save games").mkdir(parents=True)
        (deploy / "events").mkdir(parents=True)
        (deploy / "events" / "te_events.txt").write_text("namespace = te\n", encoding="utf-8")
        self.paths = session.Paths(user_data=user, backup_root=self.backups, deploy_dir=deploy,
                                   base_game=self.root / "game", overlay_windows_path="C:\\u\\mod\\qa",
                                   events_file_windows_path=str, game_version="1.15.1",
                                   enabled_mods=["C:\\u\\mod\\TE"], deployed_mod_windows_path="C:\\u\\mod\\TE")
        patch = mock.patch.object(client, "real_paths", lambda: self.paths)
        patch.start()
        self.addCleanup(patch.stop)

    def test_a_dry_run_gives_the_plan_and_spawns_nothing(self):
        spawn = ThreadSpawner(FakeSession)
        with mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("fixture", "--until", "1900", "--dry-run")
        self.assertEqual(code, 0, reply)
        self.assertEqual(spawn.handles, [])
        self.assertEqual((reply["date"], reply["run_until"], reply["long_run"], reply["found"]),
                         ("1900.1.1", "1900.1.3", True, False))
        self.assertTrue(reply["key"].endswith("_d19000101"))
        self.assertIn("--max-hours", reply["next"])
        self.assertIn("grant", reply["next"])

    def test_a_dry_run_of_a_short_run_asks_for_no_grant_of_its_own(self):
        spawn = ThreadSpawner(FakeSession)
        with mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("fixture", "--until", "1836.3.29", "--dry-run")
        self.assertEqual(code, 0, reply)
        self.assertEqual(spawn.handles, [])
        self.assertEqual((reply["run_until"], reply["long_run"]), ("1836.3.31", False))
        self.assertNotIn("--max-hours", reply["next"])
        self.assertIn("short run", reply["next"])

    def test_the_fixture_verb_makes_the_fixture_and_the_server_ends(self):
        fake = FakeSession()
        spawn = ThreadSpawner(lambda: fake)
        with mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("fixture", "--until", "1900", "--permission", PERMISSION, "--max-hours", "8")
        self.threads.extend(h.thread for h in spawn.handles)
        self.assertEqual(code, 0, reply)
        self.assertEqual(fake.calls[0], ("make_fixture", PERMISSION, "1900.1.1", "mod_only", False, 8.0))
        self.assertEqual([c[0] for c in fake.calls], ["make_fixture", "stop"])
        self.assertTrue(reply["made"])
        spawn.handles[0].thread.join(10)
        self.assertFalse(spawn.handles[0].thread.is_alive())
        self.assertFalse(self.info_path.exists())

    def test_the_client_waits_the_runs_own_limit(self):
        seen = {}

        def start_session(backup_root, body, spawn, verb="start", timeout=None):
            seen.update(body=body, verb=verb, timeout=timeout)
            return {"made": True}, 0
        with mock.patch.object(client, "start_session", start_session):
            self.run_cli("fixture", "--until", "1900", "--permission", PERMISSION, "--max-hours", "8")
            self.assertEqual(seen["verb"], "fixture")
            self.assertEqual(seen["timeout"], 8 * 3600 + client.FIXTURE_MARGIN_S)
            self.run_cli("fixture", "--until", "1836.2.1", "--permission", PERMISSION)
        self.assertEqual(seen["timeout"], round(fixture_mod.time_limit_s((1836, 2, 1))) + client.FIXTURE_MARGIN_S)
        self.assertNotIn("max_hours", seen["body"])

    def test_a_fixture_already_there_spawns_nothing_and_needs_no_permission(self):
        key = session.Session(None, None, None, self.paths).fixture_plan((1900, 1, 1))["key"]
        (self.paths.user_data / "save games" / ("te_qa_fixture_%s.v3" % key)).write_bytes(b"made")
        spawn = ThreadSpawner(FakeSession)
        with mock.patch.object(client, "spawn_server", spawn):
            for argv in ((), ("--dry-run",)):
                reply, code = self.run_cli("fixture", "--until", "1900", *argv)
                self.assertEqual((code, reply["found"], reply["made"]), (0, True, False), reply)
                self.assertIn("start --fixture 1900.1.1", reply["next"])
        self.assertEqual(spawn.handles, [])

    def test_refusals_in_the_client_spawn_nothing(self):
        spawn = ThreadSpawner(FakeSession)
        with mock.patch.object(client, "spawn_server", spawn):
            for argv, refused in ((["--until", "1900"], "no_permission"),
                                  (["--until", "1900.2.29", "--dry-run"], "bad_date"),
                                  (["--until", "1836.1.1", "--dry-run"], "bad_date"),
                                  (["--until", "1900", "--max-hours", "0", "--permission", PERMISSION],
                                   "bad_argument")):
                with self.subTest(argv=argv):
                    reply, code = self.run_cli("fixture", *argv)
                    self.assertEqual((reply["refused"], code), (refused, 2))
        self.assertEqual(spawn.handles, [])

    def test_a_client_that_stops_waiting_leaves_the_run_to_end_and_the_server_with_it(self):
        fake = FakeSession()
        fake.release.clear()
        spawn = ThreadSpawner(lambda: fake)
        body = {"permission": PERMISSION, "until": "1900.1.1", "max_hours": 8}
        reply, code = client.start_session(self.backups, body, spawn, verb="fixture", timeout=0.3)
        self.threads.extend(h.thread for h in spawn.handles)
        self.assertEqual((reply["refused"], code), ("no_answer", 2))
        self.assertIn("fixture.json", reply["next"])
        self.assertTrue(spawn.handles[0].thread.is_alive())          # the run goes on
        fake.release.set()
        spawn.handles[0].thread.join(10)
        self.assertFalse(spawn.handles[0].thread.is_alive())
        self.assertEqual([c[0] for c in fake.calls], ["make_fixture", "stop"])
        self.assertFalse(self.info_path.exists())

    def test_a_server_takes_fixture_once_and_never_after_start(self):
        fake, _thread = self.serve()
        self.assertEqual(client.call(self.backups, "start", {"permission": PERMISSION})[1], 0)
        reply, code = client.call(self.backups, "fixture", {"permission": PERMISSION, "until": "1900"})
        self.assertEqual((reply["refused"], code), ("session_running", 2))
        self.assertNotIn("make_fixture", [c[0] for c in fake.calls])

    def test_a_fixture_body_without_its_date_is_refused_and_stopped(self):
        fake, thread = self.serve()
        reply, code = client.call(self.backups, "fixture", {"permission": PERMISSION, "as_tag": "FRA"})
        self.assertEqual((reply["refused"], code), ("bad_argument", 2))
        self.assertEqual(fake.stops, 1)
        thread.join(10)
        self.assertFalse(thread.is_alive())

    def test_start_passes_the_fixtures_date_on(self):
        fake = FakeSession()
        spawn = ThreadSpawner(lambda: fake)
        with mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("start", "--permission", PERMISSION, "--fixture", "1900")
        self.threads.extend(h.thread for h in spawn.handles)
        self.assertEqual(code, 0, reply)
        self.assertEqual(fake.fixture_date, "1900")

    def test_start_passes_the_unresponsive_limit_on_and_leaves_it_out_by_default(self):
        for argv, expected in (((), None), (("--unresponsive-s", "120"), 120.0)):
            with self.subTest(argv=argv):
                fake = FakeSession()
                spawn = ThreadSpawner(lambda: fake)
                with mock.patch.object(client, "spawn_server", spawn):
                    reply, code = self.run_cli("start", "--permission", PERMISSION, *argv)
                self.threads.extend(h.thread for h in spawn.handles)
                self.assertEqual(code, 0, reply)
                self.assertEqual(fake.unresponsive_s, expected)
                self.assertEqual(self.run_cli("stop")[1], 0)

    def test_start_passes_the_slow_load_on_and_waits_longer_for_it(self):
        for argv, expected, extra in (((), None, 0), (("--slow-load", "3"), 3.0, 2 * client.SLOW_LOAD_EXTRA_S)):
            with self.subTest(argv=argv), mock.patch.object(client, "start_session", return_value=({}, 0)) as start:
                self.assertEqual(self.run_cli("start", "--permission", PERMISSION, *argv)[1], 0)
                self.assertEqual(start.call_args.args[1].get("slow_load"), expected)
                self.assertEqual(start.call_args.kwargs["timeout"], client.START_TIMEOUT_S + extra)

    def test_start_passes_wake_screen_on_only_when_asked(self):
        for argv, expected in (((), None), (("--wake-screen",), True)):
            with self.subTest(argv=argv), mock.patch.object(client, "start_session", return_value=({}, 0)) as start:
                self.assertEqual(self.run_cli("start", "--permission", PERMISSION, *argv)[1], 0)
                self.assertEqual(start.call_args.args[1].get("wake_screen"), expected)
        self.assertIn("wake_screen", server.START_ARGS)

    def test_wake_screen_needs_no_session_and_says_whether_the_screen_is_free(self):
        for desk, expected in ((Desk("victoria3.exe", False, "Default", True), ({"woke": True}, 0)),
                               (Desk(None, False, None), ({"refused": "screen_away"}, 2))):
            with self.subTest(desk=desk), mock.patch.object(client, "ProcessHelper") as made:
                made.return_value.desk.return_value = desk
                reply, code = self.run_cli("wake-screen")
                self.assertEqual(code, expected[1])
                self.assertLessEqual(expected[0].items(), reply.items())
                made.return_value.desk.assert_called_once_with(wake=True)
                made.return_value.close.assert_called_once_with()

    def test_start_passes_the_gui_checkout_on_as_an_absolute_path(self):
        for argv, expected in (((), None), (("--gui-from", "."), os.path.abspath("."))):
            with self.subTest(argv=argv):
                fake = FakeSession()
                spawn = ThreadSpawner(lambda: fake)
                with mock.patch.object(client, "spawn_server", spawn):
                    reply, code = self.run_cli("start", "--permission", PERMISSION, *argv)
                self.threads.extend(h.thread for h in spawn.handles)
                self.assertEqual(code, 0, reply)
                self.assertEqual(fake.gui_from, expected)
                self.assertEqual(self.run_cli("stop")[1], 0)

    def test_start_passes_the_tick_settle_limit_on_and_leaves_it_out_by_default(self):
        for argv, expected in (((), None), (("--tick-settle-s", "0"), 0.0), (("--tick-settle-s", "900"), 900.0)):
            with self.subTest(argv=argv):
                fake = FakeSession()
                spawn = ThreadSpawner(lambda: fake)
                with mock.patch.object(client, "spawn_server", spawn):
                    reply, code = self.run_cli("start", "--permission", PERMISSION, *argv)
                self.threads.extend(h.thread for h in spawn.handles)
                self.assertEqual(code, 0, reply)
                self.assertEqual(fake.tick_settle_s, expected)
                self.assertEqual(self.run_cli("stop")[1], 0)

    def test_the_client_waits_long_enough_for_the_longest_settles(self):
        self.assertGreaterEqual(client.ENTER_TIMEOUT_S, 1500.0 + session.MAX_TICK_SETTLE_S)
        self.assertGreaterEqual(client.ADVANCE_TIMEOUT_S,
                                client.ENTER_TIMEOUT_S + client.LONG_TIMEOUT_S + 2 * session.MAX_TICK_SETTLE_S)


# A server in a child process, so that it can be killed or signalled. Its double's `start` builds the overlay and
# runs `snapshot` and `launch` for real (in-process, `gate` patched: the "game" is a record, nothing starts).
CHILD = r'''
import contextlib, io, json, sys, time
from pathlib import Path
from unittest import mock

from game_qa import __main__ as cli, gate, overlay, server

cfg = json.loads(sys.argv[1])
user, backups, marks = Path(cfg["user"]), Path(cfg["backups"]), Path(cfg["marks"])
game = gate.ProcId(4242, cfg["created"])
up = []


def mark(text):
    with open(marks, "a", encoding="utf-8") as f:
        f.write(text + "\n")


def run_cli(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cli.main(list(argv))
    return json.loads(out.getvalue()), code


class Double:
    tick_settle = {"off": True}

    def start(self, permission, as_tag=None, setups=None, save=None, playset="mod_only", owner_confirmed_busy=False):
        overlay.build(user / "mod" / overlay.OVERLAY_NAME, {}, "1.15.0")
        snap, code = run_cli(["snapshot", "--save", save])
        assert code == 0, snap
        launched, code = run_cli(["launch", snap["id"], "--permission", permission, "--add-mod", cfg["overlay_win"],
                                  "--", "-gdpr-compliant", "-debug_mode", "-script_debugger", "-loadsave=" + save])
        assert code == 0, launched
        mark("launched")
        return {"snapshot": snap["id"], "pid": launched["pid"]}

    def advance(self, days):
        mark("advance began")
        time.sleep(1.0)
        mark("advance done")
        return (1836, 2, 1)

    def status(self):
        return {"started": True}

    def stop(self):
        mark("stop")
        return {"outcome": "restored", "held": False, "restored": [], "removed": [], "reason": ""}


def start_game(exe, args, cwd, *a, **k):
    up.append(game)
    return game


with mock.patch.object(gate, "list_games", lambda *a, **k: list(up)), \
        mock.patch.object(gate, "start_game", start_game), \
        mock.patch.object(gate, "sample_gpu", lambda *a, **k: [gate.GpuSample(14, 1607, 10240)] * 5), \
        mock.patch.object(gate, "windows_path", lambda path, *a, **k: "W:" + str(path)):
    mark("serving")
    result = server.SessionServer(Double(), backups, port=0).serve(signals=True)
    mark("exited after signal %s" % result.get("signal"))
'''


class ChildServerTestCase(ServerTestCase):
    """A user-data folder the protective verbs can work on, and a server in a child process over it."""

    def setUp(self):
        super().setUp()
        self.user = self.root / "Victoria 3"
        (self.user / "save games").mkdir(parents=True)
        (self.user / "logs").mkdir()
        (self.user / "mod").mkdir()
        (self.user / "save games" / "autosave.v3").write_bytes(b"the owner's autosave")
        (self.user / "save games" / "owner_save.v3").write_bytes(b"the owner's named save")
        (self.user / "continue_game.json").write_text('{"title": "autosave"}', encoding="utf-8")
        (self.user / "console_history.txt").write_text("money 1000\n", encoding="utf-8")
        (self.user / "logs" / "debug.log").write_text("the owner's log\n", encoding="utf-8")
        (self.user / "content_load.json").write_text(json.dumps({"enabledMods": [{"path": OWNER_MOD}]}, indent=2),
                                                     encoding="utf-8")
        self.base_game = self.root / "game"
        (self.base_game / "binaries").mkdir(parents=True)
        (self.base_game / "binaries" / "victoria3.exe").write_bytes(b"MZ")
        self.deploy = self.root / "deploy"
        (self.deploy / "events").mkdir(parents=True)
        self.marks = self.root / "marks.txt"
        env = {"VIC3_USER_DATA": str(self.user), "VIC3_BASE_GAME": str(self.base_game)}
        patch = mock.patch.dict(os.environ, env)
        patch.start()
        self.addCleanup(patch.stop)
        self.created = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%S.0000000Z")

    def spawn_child(self) -> subprocess.Popen:
        cfg = {"user": str(self.user), "backups": str(self.backups), "marks": str(self.marks),
               "created": self.created, "overlay_win": OVERLAY_WIN}
        log = open(self.root / "child.log", "wb")
        self.addCleanup(log.close)
        child = subprocess.Popen([sys.executable, "-c", CHILD, json.dumps(cfg)], cwd=REPO, stdin=subprocess.DEVNULL,
                                 stdout=log, stderr=subprocess.STDOUT)
        self.addCleanup(self._reap, child)
        self.wait_for(lambda: (server.read_info(self.backups) or {}).get("pid") == child.pid or child.poll() is not None,
                      "the child server's session.json", seconds=30)
        self.assertIsNone(child.poll(), self.child_log())
        return child

    def _reap(self, child):
        if child.poll() is None:
            child.kill()
        child.wait(10)

    def child_log(self) -> str:
        return (self.root / "child.log").read_text("utf-8", errors="replace")

    def marked(self) -> list[str]:
        return self.marks.read_text("utf-8").splitlines() if self.marks.exists() else []


class DeadServerTest(ChildServerTestCase):
    def real_session(self) -> session.Session:
        """A real Session over this user-data folder: its protective verbs are `python3 -m game_qa`, in-process."""
        helper = fakes.FakeHelper(history=self.user / "console_history.txt", log=self.user / "logs" / "debug.log")
        paths = session.Paths(
            user_data=self.user, backup_root=self.backups, deploy_dir=self.deploy, base_game=self.base_game,
            overlay_windows_path=OVERLAY_WIN, events_file_windows_path=lambda path: "W:" + str(path),
            game_version="1.15.0", enabled_mods=[OWNER_MOD, OVERLAY_WIN], deployed_mod_windows_path=OWNER_MOD)

        def no_watch(snapshot_id):
            raise AssertionError("watch spawned for %s: nothing may be launched" % snapshot_id)
        return session.Session(helper, in_process_cli, no_watch, paths, sleep=helper.sleep, clock=helper.clock)

    def test_a_dead_server_leaves_the_run_to_recover(self):
        child = self.spawn_child()
        reply, code = client.call(self.backups, "start", {"permission": PERMISSION, "save": "owner_save"}, timeout=60)
        self.assertEqual(code, 0, (reply, self.child_log()))
        dead_run = reply["snapshot"]
        self.assertEqual(self.marked(), ["serving", "launched"])
        child.send_signal(signal.SIGKILL)               # killed outright: no handler, no finally
        child.wait(10)
        self.assertEqual(self.marked(), ["serving", "launched"])        # it stopped nothing
        stale = server.read_info(self.backups)
        self.assertEqual(stale["pid"], child.pid)
        self.assertEqual(client.server_state(stale), "stale")
        before = tree(self.user)
        overlay_dir = self.user / "mod" / overlay.OVERLAY_NAME
        self.assertTrue((overlay_dir / ".metadata" / "metadata.json").is_file())      # the dead run's overlay

        game = gate.ProcId(4242, self.created)          # the dead run's game is still up
        spawn = ThreadSpawner(self.real_session)
        with mock.patch.object(gate, "list_games", return_value=[game]), \
                mock.patch.object(gate, "sample_gpu", return_value=IDLE), \
                mock.patch.object(gate, "start_game", side_effect=AssertionError("a game was started")), \
                mock.patch.object(gate, "windows_path", side_effect=lambda path, *a, **k: "W:" + str(path)), \
                mock.patch.object(client, "spawn_server", spawn):
            reply, code = self.run_cli("start", "--permission", PERMISSION, "--save", "owner_save", "--playset", "current")

        # refused before anything, because the dead run's overlay is there (its playset may still name it); the
        # caller is told to run `recover`, then `remove-overlay`
        self.assertEqual((reply["refused"], code), ("overlay_left", 2), reply)
        self.assertIn("recover", reply["detail"])
        self.assertIn("recover", reply["next"])
        for text in (reply["detail"], reply["next"]):
            self.assertIn("`python3 -m game_qa remove-overlay`", text)
        self.assertEqual(reply["stale_session"]["pid"], child.pid)
        self.assertIn("recover", reply["stale_session"]["detail"])
        # the new server is gone, and so is its file
        self.assertFalse(spawn.handles[0].thread.is_alive())
        self.assertFalse(self.info_path.exists())
        # nothing changed, the dead run's overlay included: it is neither replaced nor removed
        self.assertEqual(tree(self.user), before)
        self.assertTrue((overlay_dir / ".metadata" / "metadata.json").is_file())
        # the dead run is still unfinished: no verdict was given, and no snapshot was taken over it
        events = [e["event"] for e in snapshot.journal(snapshot.all_snapshots(self.backups)[-1])]
        self.assertIn("started", events)
        self.assertFalse({"restored", "held"} & set(events))
        self.assertEqual([s.id for s in snapshot.all_snapshots(self.backups)], [dead_run])

        # R4: `remove-overlay` refuses while that run is unfinished (its game may be up, and its playset names the
        # overlay), and says to `recover` it first (RemoveOverlayTest has the rest)
        with mock.patch.object(gate, "list_games", return_value=[]):
            refused, code = self.run_cli("remove-overlay")
        self.assertEqual((refused["refused"], code), ("unfinished_run", 2), refused)
        self.assertIn("recover", refused["next"])
        self.assertEqual(tree(self.user), before)


class SignalTest(ChildServerTestCase):
    def test_a_signal_stops_the_session_and_removes_the_file(self):
        for signum in (signal.SIGTERM, signal.SIGINT):
            with self.subTest(signal=signum):
                self.marks.unlink(missing_ok=True)
                child = self.spawn_child()
                child.send_signal(signum)
                self.assertEqual(child.wait(30), 0, self.child_log())
                self.assertEqual(self.marked(), ["serving", "stop", "exited after signal %d" % signum])
                self.assertFalse(self.info_path.exists())

    def test_a_signal_during_a_verb_lets_it_finish_then_stops(self):
        child = self.spawn_child()
        answer = {}
        talk = threading.Thread(target=lambda: answer.update(reply=client.call(self.backups, "advance", {"days": 3}, 30)))
        talk.start()
        self.wait_for(lambda: "advance began" in self.marked(), "the advance under way")
        child.send_signal(signal.SIGTERM)
        talk.join(30)
        self.assertEqual(answer["reply"], ({"reached": [1836, 2, 1], "tick_settle": {"off": True}}, 0))   # answered
        self.assertEqual(child.wait(30), 0, self.child_log())
        self.assertEqual(self.marked(), ["serving", "advance began", "advance done", "stop",
                                         "exited after signal %d" % signal.SIGTERM])
        self.assertFalse(self.info_path.exists())


class RemoveOverlayTest(ServerTestCase):
    """R4: `remove-overlay` removes the overlay an earlier run left, and a cut-short build's temp folder, only
    through overlay.remove's checks, and only once no server, game, unfinished run or held playset can use it."""

    def setUp(self):
        super().setUp()
        self.user = self.root / "Victoria 3"
        self.mod = self.user / "mod"
        self.mod.mkdir(parents=True)
        (self.mod / "Vic3TimelineExtended").mkdir()
        (self.mod / "Vic3TimelineExtended" / "descriptor.txt").write_bytes(b"the owner's mod")
        self.dest = self.mod / overlay.OVERLAY_NAME
        self.games: list = []
        patch = mock.patch.dict(os.environ, {"VIC3_USER_DATA": str(self.user)})
        patch.start()
        self.addCleanup(patch.stop)

    def list_games(self):
        if isinstance(self.games, Exception):
            raise self.games
        return list(self.games)

    def remove(self):
        return client.remove_overlay(self.user, self.backups, self.list_games, sleep=lambda s: None)

    def build_temp(self, name=".te_qa_overlay.tmp-k3j_9x2a") -> Path:
        """What a build killed between its first write and its rename leaves: a marked overlay under the temp name."""
        overlay.build(self.mod / overlay.OVERLAY_NAME, {}, "1.15.0").dir.rename(self.mod / name)
        return self.mod / name

    def run_snapshot(self, *events):
        snap = snapshot.take(self.user, self.backups)
        for event in events:
            snapshot.record(snap, event, **({"pid": 4242, "created": "c"} if event == "started" else {}))
        return snap.id

    def owner_files(self):
        ours = ("mod/" + overlay.OVERLAY_NAME, "mod/." + overlay.OVERLAY_NAME)
        return [(p, d) for p, _t, d in tree(self.user) if not p.startswith(ours)]

    def test_it_removes_the_overlay_and_a_marked_build_folder_and_nothing_else(self):
        temp = self.build_temp()
        overlay.build(self.dest, {"a": "set_variable = x"}, "1.15.0")
        self.run_snapshot("armed", "started", "playset", "playset_restored", "held")    # its playset is back
        self.run_snapshot("armed", "started", "playset", "restored")
        before = self.owner_files()
        reply, code = self.remove()
        self.assertEqual(code, 0, reply)
        self.assertEqual(sorted(reply["removed"]), sorted([str(self.dest), str(temp)]))
        self.assertFalse(os.path.lexists(self.dest))
        self.assertFalse(os.path.lexists(temp))
        self.assertEqual(self.owner_files(), before)
        self.assertEqual(sorted(os.listdir(self.mod)), ["Vic3TimelineExtended"])

    def test_with_nothing_there_it_says_so(self):
        self.assertEqual(self.remove()[1], 0)
        self.assertEqual(self.remove()[0]["removed"], [])

    def test_it_refuses_while_anything_may_still_use_the_overlay(self):
        cases = (
            ("game_running", lambda: setattr(self, "games", [gate.ProcId(4242, "2026-11-10T14:00:00.0000000Z")])),
            ("cannot_list_games", lambda: setattr(self, "games", gate.GateError("the listing did not finish"))),
            ("unfinished_run", lambda: self.run_snapshot("armed", "started")),
            ("playset_held", lambda: self.run_snapshot("armed", "started", "playset", "held")),
            ("playset_held", lambda: self.run_snapshot("armed", "started", "playset", "playset_written", "held")),
        )
        for code_name, arrange in cases:
            with self.subTest(refused=code_name):
                self.setUp()
                temp = self.build_temp()
                overlay.build(self.dest, {}, "1.15.0")
                arrange()
                before = tree(self.user)
                reply, code = self.remove()
                self.assertEqual((reply["refused"], code, reply["removed"]), (code_name, 2, []), reply)
                self.assertEqual(tree(self.user), before)
                self.assertTrue(temp.is_dir())

    def test_it_refuses_when_the_backup_root_cannot_be_seen(self):
        # X2: with the backup root's drive not mounted, the unfinished run whose playset names the overlay (and any
        # server's session.json) cannot be seen, so nothing may be removed
        self.run_snapshot("armed", "started", "playset")
        overlay.build(self.dest, {}, "1.15.0")
        self.assertEqual(self.remove()[0]["refused"], "unfinished_run")        # seen while the root is there
        before = tree(self.user)
        for root in (self.root / "not mounted" / "backups", self.root / "no backups here"):
            with self.subTest(root=root):
                reply, code = client.remove_overlay(self.user, root, self.list_games, sleep=lambda s: None)
                self.assertEqual((reply["refused"], code, reply["removed"]), ("backup_root", 2, []))
                self.assertIn(str(root if root.parent.is_dir() else root.parent), reply["detail"])
                self.assertEqual(tree(self.user), before)
        reply, _code = client.remove_overlay(self.user, self.root / "not mounted" / "backups", self.list_games,
                                             sleep=lambda s: None)
        self.assertIn("the backup root's folder %s does not exist" % (self.root / "not mounted"), reply["detail"])

    def test_it_refuses_while_a_session_server_answers_or_may(self):
        self.serve()
        overlay.build(self.dest, {}, "1.15.0")
        reply, code = self.remove()
        self.assertEqual((reply["refused"], code), ("session_running", 2))
        self.assertTrue(self.dest.is_dir())
        client.call(self.backups, "stop", {}, timeout=10)
        self.threads[0].join(10)
        self.info_path.write_text("{ half written", encoding="utf-8")          # what a server writes in one call
        self.assertEqual(self.remove()[0]["refused"], "session_running")
        self.assertTrue(self.dest.is_dir())
        self.info_path.unlink()
        self.write_info(free_port(), os.getpid())        # a dead server's file (this pid is no session-serve)
        self.assertEqual(self.remove()[1], 0)
        self.assertFalse(self.dest.exists())

    def test_a_folder_that_is_not_provably_the_harnesss_is_left(self):
        self.dest.mkdir()
        (self.dest / "notes.txt").write_bytes(b"someone else's")
        unmarked = self.mod / ".te_qa_overlay.tmp-zz9"
        unmarked.mkdir()                                      # a build killed before its first write
        before = tree(self.user)
        reply, code = self.remove()
        self.assertEqual((reply["refused"], code, reply["removed"]), ("not_ours", 2, []))
        self.assertEqual(sorted(entry["path"] for entry in reply["left"]), sorted([str(self.dest), str(unmarked)]))
        self.assertEqual(tree(self.user), before)
        self.assertTrue(unmarked.is_dir())

    def test_the_verb_runs_through_the_command_line_with_the_process_listing(self):
        overlay.build(self.dest, {}, "1.15.0")
        with mock.patch.object(gate, "list_games", return_value=[gate.ProcId(7, "c")]):
            reply, code = self.run_cli("remove-overlay")
        self.assertEqual((reply["refused"], code), ("game_running", 2))
        with mock.patch.object(gate, "list_games", return_value=[]):
            reply, code = self.run_cli("remove-overlay")
        self.assertEqual((reply["removed"], code), ([str(self.dest)], 0))
        self.assertFalse(self.dest.exists())

    def test_no_hint_says_to_remove_a_folder_by_hand(self):
        for text in (client.OVERLAY_LEFT_HINT, client.RECOVER_HINT, server.__doc__, session.__doc__):
            self.assertNotIn("by hand", text)
            self.assertNotIn("remove the folder", text)
        for hint in (client.OVERLAY_LEFT_HINT, client.RECOVER_HINT):
            self.assertIn("`python3 -m game_qa remove-overlay`", hint)


class PlaysetReadTest(unittest.TestCase):
    def test_the_owners_disabled_dlc_is_read_as_launch_keeps_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            user = Path(tmp)
            self.assertEqual(client.disabled_dlc(user), [])                   # no playset file
            (user / "content_load.json").write_text(json.dumps(
                {"enabledMods": [], "disabledDLC": [{"paradoxAppId": "x"}, "y"]}), encoding="utf-8")
            self.assertEqual(client.disabled_dlc(user), [{"paradoxAppId": "x"}, "y"])
            (user / "content_load.json").write_text('{"disabledDLC": 5}', encoding="utf-8")
            self.assertEqual(client.disabled_dlc(user), [])


class DoctorTest(ServerTestCase):
    def setUp(self):
        super().setUp()
        self.user = self.root / "Victoria 3"
        (self.user / "mod").mkdir(parents=True)
        self.deploy = self.root / "deploy"
        self.deploy.mkdir()
        self.base_game = self.root / "game"
        (self.base_game / "binaries").mkdir(parents=True)
        (self.base_game / "binaries" / "victoria3.exe").write_bytes(b"MZ")
        self.paths = {"game_user_data_path": self.user, "game_qa_backup_path": self.backups,
                      "mod_deploy_target": self.deploy, "base_game_path": self.base_game}

    def resolve(self, name):
        value = self.paths[name]
        if isinstance(value, Exception):
            raise value
        return value

    def run_snapshot(self, *events):
        snap = snapshot.take(self.user, self.backups)
        for event in events:
            snapshot.record(snap, event, **({"pid": 4242, "created": "c"} if event == "started" else {}))
        return snap.id

    def test_doctor_passes_a_ready_machine(self):
        reply, code = client.doctor(self.resolve, ping=lambda: "3.11.9", sample_gpu=lambda: IDLE[:1])
        self.assertEqual(code, 0, reply)
        self.assertTrue(reply["ok"])
        self.assertEqual(reply["problems"], [])
        self.assertIn("windows python: ok (Python 3.11.9)", reply["checks"])

    def test_doctor_names_what_is_missing(self):
        (self.base_game / "binaries" / "victoria3.exe").unlink()
        self.paths["mod_deploy_target"] = self.root / "not deployed"
        (self.user / "save games").mkdir()
        held = self.run_snapshot("armed", "started", "held")
        unfinished = self.run_snapshot("armed", "started")
        never_launched = self.run_snapshot("armed")
        overlay.build(self.user / "mod" / overlay.OVERLAY_NAME, {}, "1.15.0")
        self.write_info(free_port(), os.getpid())

        def no_python():
            raise HelperError("helper_gone", "could not start python.exe")
        before = tree(self.user), tree(self.backups)
        reply, code = client.doctor(self.resolve, ping=no_python, sample_gpu=lambda: [])
        self.assertEqual(code, 2)
        self.assertFalse(reply["ok"])
        problems = "\n".join(reply["problems"])
        for needle in ("not deployed", "victoria3.exe", "helper_gone", "nvidia-smi", held, unfinished,
                       never_launched, overlay.OVERLAY_NAME, "stale", "overlay_left"):
            self.assertIn(needle, problems)
        self.assertNotIn("replaces it", problems)              # `start` refuses a left overlay; it never replaces it
        self.assertEqual(len(reply["checks"]), 9)
        self.assertEqual((tree(self.user), tree(self.backups)), before)          # it changed nothing

    def test_doctor_names_a_crash_reporter_that_is_up(self):
        # #1905: a crashed game's reporter holds its logs open, so a restore of `logs/` would fail.
        up = [crash_reporter.Reporter(7000, "2026-11-19T09:30:16.1234567Z", 4242, "C:\\x\\CrashReporter.exe")]
        reply, code = client.doctor(self.resolve, ping=lambda: "3.11.9", sample_gpu=lambda: IDLE[:1],
                                    reporters=lambda: up)
        self.assertEqual(code, 2)
        self.assertEqual(len(reply["problems"]), 1)
        self.assertIn("crash reporter: up: pid 7000 (started 2026-11-19T09:30:16.1234567Z)", reply["problems"][0])
        reply, code = client.doctor(self.resolve, ping=lambda: "3.11.9", sample_gpu=lambda: IDLE[:1],
                                    reporters=lambda: [])
        self.assertEqual(code, 0, reply)
        self.assertIn("crash reporter: ok (none)", reply["checks"])

        def unlisted():
            raise gate.GateError("could not list crash reporter processes")
        reply, code = client.doctor(self.resolve, ping=lambda: "3.11.9", sample_gpu=lambda: IDLE[:1],
                                    reporters=unlisted)
        self.assertEqual(code, 2)
        self.assertIn("could not be listed", reply["problems"][0])

    def test_doctors_reporter_look_is_skipped_on_an_install_without_one(self):
        with mock.patch.object(client, "_resolve", self.resolve), \
                mock.patch.object(crash_reporter, "list_reporters", side_effect=AssertionError("listed")):
            self.assertEqual(client._install_reporters(), [])

    def test_doctor_says_when_a_path_is_not_set(self):
        self.paths["base_game_path"] = RuntimeError("base_game_path is not configured")
        reply, code = client.doctor(self.resolve, ping=lambda: "3.11.9", sample_gpu=lambda: IDLE[:1])
        self.assertEqual(code, 2)
        self.assertTrue(any("base_game_path" in p and "not configured" in p for p in reply["problems"]))


if __name__ == "__main__":
    unittest.main()
