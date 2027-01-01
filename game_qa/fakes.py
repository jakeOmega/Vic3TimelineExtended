"""Stand-ins for the Windows side, shared by the tests.

`FakeBackend` scripts the Win32 calls that `win_helper.handle` makes, so the
helper's refusals can be tested without Windows. `FakeHelper` implements the
`helper.Helper` protocol in memory for the modules above it. Their state is
plain attributes, for a test to set and read.
"""
from __future__ import annotations

import math
from collections import deque
from pathlib import Path
from typing import Sequence

from game_qa import win_helper
from game_qa.gate import ProcId
from game_qa.helper import CpuReading, Desk, HelperError, Presence, Window

GAME_HWND = 70                              # the handle of the game's window in both fakes
GAME_PID = 7                                # the game's process in both fakes
GAME_CREATED = "2026-11-10T14:00:00.0000000Z"       # and its creation time
REUSED_CREATED = "2026-11-10T15:00:00.0000000Z"     # that of the program that has the game's id once it is reused
SCAN_ENTER = 0x1C
SCAN_CONSOLE = 0x29
SCAN_BACKSPACE = 0x0E
FLUSH_COMMAND = "help ndefines.ngui"        # the command whose long output pushes the game's buffered log out
_HELP_LINES = 500                           # what it prints, about
_HELD_BACK = 120                            # the last of it that the game is still holding when the file is written
INT32_MIN, INT32_MAX = -2 ** 31, 2 ** 31 - 1
NO_MATCH = "No matching pending event"      # the game's answer to an id it has no pending event for (live, 2026-11-12)
DOCS_LOGS = ("effects.log", "triggers.log", "modifiers.log", "event_targets.log", "on_actions.log",
             "custom_localization.log")         # what `script_docs` writes into the user-data folder's docs/
DOCS_DONE = "Logs created in directory: docs/"  # and its answer (the owner's dump of 1.15.2, 2026-11-19)
# What a game at its bare main menu runs without crashing: the log system's own command, `log list` (live,
# 2026-11-19). `select_event_option list` and `script_docs` both crashed it there that day; the fake takes any other
# command for one that needs a game state, and crashes too.
MENU_SAFE = ("log",)
MENU_ASSERT = "Assertion failed: NGameState::GameStateAccess._Value != EGameStateAccess::Uninitialized"


class FakeSocket:
    """The connection `connect` hands back: what was sent, and what is waiting to be received."""

    def __init__(self) -> None:
        self.sent: list[bytes] = []
        self.incoming: deque[bytes] = deque()
        self.closed = False
        self.peer_closed = False        # the other end hung up: recv returns b"" once the queue is empty
        self.send_error: Exception | None = None
        self.timeout: float | None = None
        self.timeout_at_send: list[float | None] = []      # the timeout in force at each sendall

    def sendall(self, data: bytes) -> None:
        self.timeout_at_send.append(self.timeout)
        if self.send_error is not None:
            raise self.send_error
        self.sent.append(bytes(data))

    def settimeout(self, seconds: float) -> None:
        self.timeout = seconds

    def close(self) -> None:
        self.closed = True

    def recv(self, size: int) -> bytes:
        if self.closed:
            raise OSError("socket closed")
        if self.incoming:
            return self.incoming.popleft()
        if self.peer_closed:
            return b""
        raise TimeoutError("timed out")


class FakeBackend:
    """The object `win_helper.handle` calls for everything that needs Windows.

    Times are milliseconds on one clock, `now`; `last_input` is when the system
    last saw any input, which the fake sets to `now` whenever the helper sends a
    key or a mouse button (or taps ALT to take the foreground), as Windows would.
    The cursor is `cursor`; `mouse` is the log of what the helper did with it:
    ("move", x, y) as asked, ("button", flags) and ("wheel", turn), in order.

    The game is process GAME_PID, live and created at GAME_CREATED, with its window
    in front. The game dying and another program taking its id is a new creation
    time under the same id (REUSED_CREATED), with the window left as it is, in
    front: `replaced_after` does that once so many keys have been sent, in the
    middle of a batch.
    """

    def __init__(self) -> None:
        self.now = 1_000_000
        self.last_input = 900_000
        self.foreground = GAME_HWND             # the foreground window's handle
        self.other_window = 999                 # where the foreground goes when the game loses it
        self.windows: dict[int, dict] = {
            GAME_PID: {"hwnd": GAME_HWND, "title": "Victoria 3", "responding": True, "client": (0, 0, 1920, 1080)},
        }
        self.creation: dict[int, str] = {GAME_PID: GAME_CREATED}       # live processes: pid -> creation time
        self.cpu: dict[int, float] = {GAME_PID: 12.5}  # the CPU seconds each has used
        self.threads: dict[int, float] | None = {71: 9.5, 72: 3.0}     # the game's threads; None: unreadable
        self.replaced_after: int | None = None  # another program has the game's id after this many keys
        self.next_pid = 1000
        self.launched: list[tuple[str, list, str]] = []
        self.vanish_on_launch = False
        self.sent: list[tuple[str, object]] = []        # ("scan", n) and ("text", s), in order
        self.cursor = (640, 360)
        self.cursor_clamp: tuple[int, int] | None = None        # the screen's size: a cursor move is clamped to it
        self.fail_move = False                  # the cursor move fails
        self.covered_by: int | None = None      # the window under every point, if not whichever window holds it
        self.fail_mouse_on: int | None = None   # a mouse event with these flags raises, as a refused SendInput does
        self.mouse: list[tuple] = []
        self.slept: list[int] = []
        self.on_sleep = None                    # called with the milliseconds after each sleep
        self.lose_focus_after: int | None = None        # the game loses the foreground after this many keys
        self.lose_focus_after_sleep = False
        self.desk = ("other.exe", False, "Default")     # the program in front, a screen saver, the input desktop
        self.awake = 0                          # the times the display was asked to stay on
        self.display_kept: bool | None = None   # whether the last of them asked for the display too
        self.saver_ends_on: str | None = "mouse"        # which way ends a screen saver: mouse, shift, close or None
        self.input_blocked = False              # Windows refuses the input meant to end it
        self.wake_tries: list[str] = []
        self.focus_succeeds = True
        self.needs_alt = True                   # the plain SetForegroundWindow fails until ALT has been tapped
        self.alt_taps = 0
        self.set_foreground_calls = 0
        self.during_focus_wait = None           # called while the helper waits after a tap, for a person to "type"
        self.on_foreground_check = None         # called whenever the foreground window is looked at
        self.terminated: list[int] = []
        self.forgotten: list[int] = []          # children whose handle the helper let go of after they exited
        self.terminate_args: list[tuple[int, str]] = []
        self.terminate_result = True
        self.captured: list[tuple[int, int, int, int]] = []
        self.connected: tuple[str, int] | None = None
        self.connect_error: Exception | None = None
        self.sock = FakeSocket()

    # processes

    def create_process(self, exe: str, args: Sequence[str], cwd: str) -> int:
        self.launched.append((exe, list(args), cwd))
        pid = self.next_pid
        self.next_pid += 1
        if not self.vanish_on_launch:
            self.creation[pid] = "2026-11-10T14:00:%02d.%07dZ" % (pid % 60, pid)
            self.windows[pid] = {"hwnd": 5000 + pid, "title": "Victoria 3", "responding": True,
                                 "client": (0, 0, 1920, 1080)}
        return pid

    def creation_time(self, pid: int) -> str | None:
        return self.creation.get(pid)

    def cpu_seconds(self, pid: int, created: str) -> float | None:
        if self.creation.get(pid) != created:
            return None
        return self.cpu.get(pid, 0.0)

    def thread_seconds(self, pid: int) -> dict[int, float]:
        if self.threads is None:
            raise OSError("CreateToolhelp32Snapshot failed (error 5)")
        return dict(self.threads)

    def forget_child(self, pid: int) -> None:
        self.forgotten.append(pid)

    def terminate(self, pid: int, created: str) -> bool:
        self.terminate_args.append((pid, created))
        if not self.terminate_result:
            return False
        self.terminated.append(pid)
        self.creation.pop(pid, None)
        self.windows.pop(pid, None)
        return True

    # windows and input

    def window_of(self, pid: int) -> dict | None:
        win = self.windows.get(pid)
        return dict(win) if win else None

    def foreground_hwnd(self) -> int:
        if self.on_foreground_check is not None:
            self.on_foreground_check()
        return self.foreground

    def front_program(self) -> str | None:
        return self.desk[0]

    def screensaver_running(self) -> bool:
        return self.desk[1]

    def input_desktop(self) -> str | None:
        return self.desk[2]

    def keep_awake(self, display: bool = True) -> None:
        self.awake += 1
        self.display_kept = display

    def _wake_try(self, way: str) -> None:
        self.wake_tries.append(way)
        if way != "close":
            if self.input_blocked:
                raise OSError("SendInput sent 0 of 1 events")
            self.last_input = self.now
        if way == self.saver_ends_on:
            self.desk = ("victoria3.exe", False, "Default")

    def nudge_mouse(self) -> None:
        self._wake_try("mouse")

    def tap_shift(self) -> None:
        self._wake_try("shift")

    def close_saver(self) -> None:
        self._wake_try("close")

    def set_foreground(self, hwnd: int) -> tuple[bool, int | None]:
        """Like the real one: a plain attempt, then (only if needed) an ALT tap and a second attempt.

        Returns (in front afterwards, the tick of the ALT tap or None); a tap is input the system sees.
        """
        self.set_foreground_calls += 1
        if self.focus_succeeds and not self.needs_alt:
            self.foreground = hwnd
            return True, None
        self.alt_taps += 1
        self.last_input = self.now
        tapped_at = self.now
        self.now += 300                         # the wait after the second attempt
        if self.during_focus_wait is not None:
            self.during_focus_wait()
        if self.focus_succeeds:
            self.foreground = hwnd
        return self.foreground == hwnd, tapped_at

    def _key(self, kind: str, value: object) -> None:
        self.sent.append((kind, value))
        self.last_input = self.now
        if self.lose_focus_after is not None and len(self.sent) >= self.lose_focus_after:
            self.foreground = self.other_window
        if self.replaced_after is not None and len(self.sent) == self.replaced_after:
            self.creation[GAME_PID] = REUSED_CREATED

    def send_scan(self, scan: int) -> None:
        self._key("scan", scan)

    def send_text(self, text: str) -> None:
        self._key("text", text)

    def set_cursor(self, x: int, y: int) -> None:
        if self.fail_move:
            raise OSError("SetCursorPos failed")
        self.mouse.append(("move", x, y))
        if self.cursor_clamp is not None:
            x, y = max(0, min(x, self.cursor_clamp[0] - 1)), max(0, min(y, self.cursor_clamp[1] - 1))
        self.cursor = (x, y)

    def cursor_pos(self) -> tuple[int, int]:
        return self.cursor

    def window_at(self, x: int, y: int) -> int:
        """The top-level window under the point: `covered_by` if set, else the first whose client area holds it."""
        if self.covered_by is not None:
            return self.covered_by
        for win in self.windows.values():
            left, top, width, height = win["client"]
            if left <= x < left + width and top <= y < top + height:
                return win["hwnd"]
        return 0

    def send_mouse(self, flags: int, data: int = 0) -> None:
        if flags == self.fail_mouse_on:
            raise OSError("SendInput sent 0 of 1 mouse events")
        self.mouse.append(("button", flags) if not data else ("wheel", data))
        self.last_input = self.now

    def tick(self) -> int:
        return self.now

    def last_input_tick(self) -> int:
        return self.last_input

    def sleep(self, ms: int) -> None:
        self.slept.append(ms)
        self.now += ms
        if self.lose_focus_after_sleep:
            self.foreground = self.other_window
        if self.on_sleep is not None:
            self.on_sleep(ms)

    # screen and network

    def capture(self, client: tuple[int, int, int, int]) -> tuple[int, int, bytes]:
        self.captured.append(tuple(client))
        _x, _y, w, h = client
        return w, h, b"\x10\x80\xf0" * (w * h)

    def connect(self, host: str, port: int) -> FakeSocket:
        if self.connect_error is not None:
            raise self.connect_error
        self.connected = (host, port)
        return self.sock


class FakeHelper:
    """`helper.Helper` in memory: one game window, a console history file, a queue of bytes from the debugger.

    It refuses what the real helper refuses (keys while the game is not in
    front, typed text with a line break), so code under test meets the same errors.

    It also imitates the console as seen in the real game. The console key
    (scancode 0x29) toggles `console_open`; typed text plus Enter is a command
    only while it is open, and then goes into the history file at once. Each
    command the game runs is logged as a `Running console command:` line and
    the lines given to `on`, but `debug.log` is block-buffered: the lines wait in
    `unwritten` until a `help ndefines.ngui` is entered, which writes them all,
    its own line and most of its long output too (the tail stays buffered).
    `now` is a fake clock for code under test: `sleep` moves it, nothing else does.

    Where the cursor is and which window is in front are what `presence` reports: `cursor`
    (moved by `click`, which sets `helper_cursor` too), and the game's window when `foreground`
    is set, else `other_hwnd`. A test makes a person by giving `cursor_script` and
    `other_hwnd_script` (one value for each reading, then the last one holds) or by setting
    `on_presence`, which is called with the reading's number before each reading is made.

    A click into a tool window takes the keyboard (live, 2026-11-12), when `click_takes_keyboard` is set: from
    then on (`keyboard_elsewhere`) typed text, Enter and Backspace go to that window, recorded in `elsewhere`, and
    the console key still toggles the console (the worst case: it reached the game's own keys). A click at
    `input_line` (client pixels) gives the keyboard back to the console.

    A stalled game (a monthly pulse can hold it for seconds) is `latency`: each key the
    helper sends is taken by the game that many fake seconds later, in order, and
    until then the history and the log show nothing of it. With `busy_while_late` the
    window also reports not responding while any key is waiting, as Windows does.

    `select_event_option` answers what a test gives `on`, unless `pending_events` is set (a list of
    `[numeric id, event id, options]`, oldest first): then the fake answers it from that list itself. `list`
    prints one `<id> <event> options=<n>` line each, the id unsigned, or "No pending events";
    `<index>` picks the oldest; `<index> <id>` picks the one with that id, else answers NO_MATCH (a failure
    line, as live). A reply given to `on` for the very text still wins over the fake's own. A pick
    answers `Selected option <index> of <event>`, takes the event off the list and calls `on_selected` with
    (event id, index). With `high_ids_refused`, as live (2026-11-13), a typed id above 2^31 - 1 matches nothing,
    and neither does its signed form (id - 2^32): both answer NO_MATCH. Off, a typed id matches as written.

    `script_docs`, while `docs` names a folder, writes the six logs there (`docs_logs` gives a log's bytes, else a
    line naming it) and answers DOCS_DONE, as the game does; a log in `docs_skipped` is left as it was.

    `at_menu` is a game at its main menu: a command whose first word is not in MENU_SAFE crashes it (its window is
    gone, `crashed` names the command), as `select_event_option list` did live.
    """

    def __init__(self, history: Path | None = None, log: Path | None = None) -> None:
        self.history = Path(history) if history is not None else None
        self.log = Path(log) if log is not None else None
        self.proc = ProcId(GAME_PID, GAME_CREATED)
        self.exists = True
        self.foreground = True
        self.responding = True
        self.title = "Victoria 3"
        self.client = (0, 0, 1920, 1080)
        self.idle = 600_000                     # what idle_ms reports
        self.cursor = (640, 360)                # where the cursor is, in screen pixels
        self.helper_cursor: tuple[int, int] | None = None       # where the last click put it
        self.other_hwnd = 999                   # the window in front when the game is not
        self.cursor_script: deque[tuple[int, int]] = deque()
        self.other_hwnd_script: deque[int] = deque()
        self.on_presence = None                 # called with the number of the reading, before it is made
        self.presence_calls = 0
        self.clicks: list[tuple[int, int]] = []         # client pixels, as given
        self.wheels: list[tuple[int, int, int]] = []    # (x, y, notches), client pixels
        self.drags: list[tuple[int, int, int, int]] = []        # (x1, y1, x2, y2), client pixels
        self.moves: list[tuple[int, int]] = []          # hovers (`move`), client pixels
        # What each screenshot shows: (width, height, RGB bytes) of the whole client area, popped one a shot, the
        # last one held; empty, a black pixel. A shot with a `box` is cut from it; `max_width` is applied as the
        # real helper does.
        self.frames: deque[tuple[int, int, bytes]] = deque()
        self.focus_succeeds = True
        self.focus_calls = 0
        self.console_open = False               # Enter runs the typed text while this is set
        self.console_never_opens = False        # the console key does nothing
        self.history_skips_repeats = False      # a command already in the history file is not written to it again
        self.exit_after_steps: int | None = None        # the game ends once this many steps have been sent in all
        self.on_step = None                     # called with the steps sent so far, before each step is tried
        self.latency = 0.0                      # seconds from a key being sent to the game taking it
        self.busy_while_late = False            # the window does not respond while a key is waiting
        self._inbox: list[tuple[float, dict]] = []      # keys sent and not yet taken: (due time, step)
        self.typed = ""                         # text typed since the last Enter
        self.desk_is = Desk("other.exe", False, "Default")
        self.awake = False                      # the display was asked to stay on
        self.wakes, self.saver_ends = False, True       # a screen saver is to be ended; whether it does end
        self.click_takes_keyboard = False       # a click (not at input_line) gives the keyboard to a tool window
        self.input_line: tuple[int, int] | None = None  # client pixels: a click here gives it back to the console
        self.keyboard_elsewhere = False         # the keys go to a tool window, not the console
        self.elsewhere: list[dict] = []         # the keys that went there
        self.steps: list[dict] = []             # every step sent, as given
        self.now = 0.0
        self.replies: dict[str, tuple[list[str], list[str], list[str]]] = {}
        self.pending_events: list[list] | None = None   # [numeric id, event id, options], oldest first (see above)
        self.high_ids_refused = False           # a typed id above 2^31 - 1, or its signed form, matches nothing
        self.on_selected = None                 # called with (event id, option index) when an option is picked
        self.docs: Path | None = None           # the folder `script_docs` writes its logs to, when set
        self.docs_logs: dict[str, bytes] = {}   # what it writes, by log name
        self.docs_skipped: set[str] = set()     # logs it leaves as they were
        self.docs_runs = 0                      # the times it has written them
        self.at_menu = False                    # the main menu: a command needing a game state crashes the game
        self.crashed: str | None = None         # the command that crashed it
        self.unwritten: list[str] = []          # log lines the game has made but not yet written to the file
        self.launched: list[tuple[str, list, str]] = []
        self.adopted: list[ProcId] = []
        self.killed: list[ProcId] = []
        self.screenshots: list[tuple[int, Path, int]] = []
        self.boxes: list[tuple[int, int, int, int] | None] = []      # each screenshot's box, None for the whole area
        self.tcp_port: int | None = None
        self.tcp_in: deque[bytes] = deque()     # what tcp_recv hands out, one chunk a call
        # The game's CPU use, in cores, at fake time t: `cpu_rate_at(t)` if set, else `cpu_rate` (a paused game
        # rendering ran on 3.3 to 4.0 live; inside a long tick, about 1.1). `cpu` integrates it over `now`;
        # `cpu_error` makes it refuse with that code.
        self.cpu_rate = 3.5
        self.cpu_rate_at = None
        self.cpu_error: str | None = None
        self.cpu_calls = 0
        # Its threads' shares, in cores, at fake time t: `thread_rates_at(t)`, a dict by thread id; None (the
        # default): the helper reads no threads.
        self.thread_rates_at = None
        self._thread_s: dict[int, float] = {}
        self._cpu_s = 100.0
        self._cpu_at = 0.0
        self.tcp_sent: list[bytes] = []

    def clock(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds
        self._deliver()

    def on(self, text: str, success: Sequence[str] = (), failure: Sequence[str] = (),
           script: Sequence[str] = ()) -> None:
        """What the game answers when `text` is entered: console_success lines, console_failure lines, and
        `debug_log` effect lines from the script it ran (which follow the replies in the log)."""
        self.replies[text] = (list(success), list(failure), list(script))

    def launch(self, exe: str, args: Sequence[str], cwd: str) -> ProcId:
        self.launched.append((exe, list(args), cwd))
        self.exists = True
        return self.proc

    def adopt(self, proc: ProcId) -> None:
        self.adopted.append(proc)

    def window(self, pid: int) -> Window:
        if not self.exists:
            return Window(False, False, False, "", (0, 0, 0, 0))
        responding = self.responding and not (self.busy_while_late and self._inbox)
        return Window(True, self.foreground, responding, self.title, self.client)

    def idle_ms(self) -> int:
        return self.idle

    def cpu(self, pid: int) -> CpuReading:
        self.cpu_calls += 1
        if self.cpu_error is not None:
            raise HelperError(self.cpu_error, "the fake's cpu refusal")
        if not self.exists:
            raise HelperError("not_ours", "no live process %d" % pid)
        span = self.now - self._cpu_at
        steps = max(1, math.ceil(span / 0.05)) if span > 0 else 0
        for n in range(steps):          # the rate at the start of each 50 ms
            t = self._cpu_at + span * n / steps
            rate = self.cpu_rate_at(t) if self.cpu_rate_at is not None else self.cpu_rate
            self._cpu_s += rate * span / steps
            for tid, share in (self.thread_rates_at(t) if self.thread_rates_at is not None else {}).items():
                self._thread_s[tid] = self._thread_s.get(tid, 0.0) + share * span / steps
        self._cpu_at = max(self._cpu_at, self.now)
        return CpuReading(self._cpu_s, int(round(self.now * 1000)),
                          dict(self._thread_s) if self.thread_rates_at is not None else None)

    def focus(self, pid: int) -> bool:
        self.focus_calls += 1
        if self.exists and self.focus_succeeds:
            self.foreground = True
        return self.exists and self.foreground

    def keys(self, pid: int, steps: Sequence[dict]) -> None:
        for step in steps:
            if "\n" in step.get("text", "") or "\r" in step.get("text", ""):
                raise HelperError("bad_text", "typed text must not hold a line break")
        done = 0
        for step in steps:
            if self.on_step is not None:
                self.on_step(len(self.steps))
            if not (self.exists and self.foreground):
                # The real refusal says how far it got, so the caller knows whether a half command is typed.
                raise HelperError("not_foreground", "the game's window is not in front",
                                  reply={"steps_done": done, "chars_sent": 0})
            self.steps.append(dict(step))
            done += 1
            self._inbox.append((self.now + self.latency, dict(step)))
            self._deliver()
            if self.exit_after_steps is not None and len(self.steps) >= self.exit_after_steps:
                self.exists = False

    def click(self, pid: int, x: int, y: int) -> None:
        if not (self.exists and self.foreground):
            raise HelperError("not_foreground", "the game's window is not in front")
        left, top, width, height = self.client
        if not (0 <= x < width and 0 <= y < height):
            raise HelperError("bad_point", "(%d, %d) is outside the %dx%d client area" % (x, y, width, height))
        self.clicks.append((x, y))
        self.cursor = self.helper_cursor = (left + x, top + y)
        if self.input_line is not None and (x, y) == tuple(self.input_line):
            self.keyboard_elsewhere = False
        elif self.click_takes_keyboard:
            self.keyboard_elsewhere = True

    def _aimed(self, *points: int, **reply) -> None:
        """The real helper's refusals before anything goes out, for a wheel or a drag aimed at `points` (x, y, ...)."""
        if not (self.exists and self.foreground):
            raise HelperError("not_foreground", "the game's window is not in front", reply=reply)
        _left, _top, width, height = self.client
        for x, y in zip(points[::2], points[1::2]):
            if not (0 <= x < width and 0 <= y < height):
                raise HelperError("bad_point", "(%d, %d) is outside the %dx%d client area" % (x, y, width, height),
                                  reply=reply)

    def wheel(self, pid: int, x: int, y: int, notches: int) -> None:
        self._aimed(x, y, notches_done=0)
        self.wheels.append((x, y, notches))
        left, top, _width, _height = self.client
        self.cursor = self.helper_cursor = (left + x, top + y)

    def move(self, pid: int, x: int, y: int) -> None:
        self._aimed(x, y)
        self.moves.append((x, y))
        left, top, _width, _height = self.client
        self.cursor = self.helper_cursor = (left + x, top + y)

    def drag(self, pid: int, x1: int, y1: int, x2: int, y2: int) -> None:
        self._aimed(x1, y1, x2, y2, pressed=False)
        self.drags.append((x1, y1, x2, y2))
        left, top, _width, _height = self.client
        self.cursor = self.helper_cursor = (left + x2, top + y2)

    def desk(self, keep_awake: bool = False, wake: bool = False) -> Desk:
        self.awake = self.awake or keep_awake
        self.wakes = self.wakes or wake
        if wake and self.desk_is.screensaver and self.saver_ends:
            self.desk_is = Desk(self.desk_is.front, False, self.desk_is.desktop)
            return Desk(self.desk_is.front, False, self.desk_is.desktop, True)
        return self.desk_is

    def presence(self) -> Presence:
        self.presence_calls += 1
        if self.on_presence is not None:
            self.on_presence(self.presence_calls)
        if self.cursor_script:
            self.cursor = self.cursor_script.popleft()
        if self.other_hwnd_script:
            self.other_hwnd = self.other_hwnd_script.popleft()
        front = GAME_HWND if self.exists and self.foreground else self.other_hwnd
        return Presence(self.cursor, front, self.helper_cursor)

    def _deliver(self) -> None:
        """The game takes the keys that are due, in the order they were sent."""
        while self._inbox and self._inbox[0][0] <= self.now:
            _due, step = self._inbox.pop(0)
            if self.keyboard_elsewhere and step.get("scan") != SCAN_CONSOLE:
                self.elsewhere.append(step)
            elif "text" in step:
                self.typed += step["text"]
            elif step.get("scan") == SCAN_ENTER:
                self._enter()
            elif step.get("scan") == SCAN_CONSOLE and not self.console_never_opens:
                self.console_open = not self.console_open
            elif step.get("scan") == SCAN_BACKSPACE:
                self.typed = self.typed[:-1]

    def _enter(self) -> None:
        text, self.typed = self.typed, ""
        if not (self.console_open and text):
            return
        if self.history is not None:
            self.history.parent.mkdir(parents=True, exist_ok=True)
            known = self.history.read_text(encoding="utf-8").split("\n") if self.history.exists() else []
            if not (self.history_skips_repeats and text in known):
                with open(self.history, "a", encoding="utf-8") as f:
                    f.write(text + "\n")
        self._run(text)

    def _logged(self, source: str, message: str) -> None:
        clock = int(self.now)
        self.unwritten.append("[%02d:%02d:%02d][%s]: %s" % (12 + clock // 3600 % 12, clock // 60 % 60, clock % 60,
                                                          source, message))

    def _run(self, text: str) -> None:
        """The game runs a command: its lines go to the buffer, and a flush writes the buffer out."""
        if self.at_menu and text.split()[0] not in MENU_SAFE:
            self._logged("console.cpp:1175", "Running console command: " + text)
            self._logged("pdx_assert.cpp:641", MENU_ASSERT)
            self.crashed, self.exists = text, False
            return
        success, failure, script = self.replies.get(text, ([], [], []))
        answer = None if text in self.replies else self._select_event_option(text)
        if answer is None and text not in self.replies:
            answer = self._script_docs(text)
        if answer is not None:
            success, failure = answer
        self._logged("console.cpp:1175", "Running console command: " + text)
        for line in success:
            self._logged("console.cpp:1203", "console_success: " + line)
        for line in failure:
            self._logged("console.cpp:1203", "console_failure: " + line)
        for line in script:
            self._logged("jomini_effect_impl.cpp:459", line)
        if text != FLUSH_COMMAND:
            return
        for n in range(_HELP_LINES):
            self._logged("console.cpp:1203", "console_success: ndefines.ngui option %d" % n)
        out, self.unwritten = self.unwritten[:-_HELD_BACK], self.unwritten[-_HELD_BACK:]
        if self.log is not None:
            with open(self.log, "a", encoding="utf-8", newline="\n") as f:
                f.write("".join(line + "\n" for line in out))

    def _select_event_option(self, text: str) -> tuple[list[str], list[str]] | None:
        """(success lines, failure lines) for a `select_event_option` the fake answers itself, else None."""
        words = text.split()
        if self.pending_events is None or not words or words[0] != "select_event_option":
            return None
        if words[1:] == ["list"]:
            return ["%d %s options=%d" % tuple(e) for e in self.pending_events] or ["No pending events"], []
        try:
            index, ids = int(words[1]), [int(w) for w in words[2:]]
        except (IndexError, ValueError):
            return [], ["select_event_option: bad arguments (the fake's own words)"]
        if len(ids) > 1:
            return [], ["select_event_option: bad arguments (the fake's own words)"]
        if not ids:
            found = self.pending_events[:1]                 # no id: the oldest pending event
        elif self.high_ids_refused and not 0 <= ids[0] <= INT32_MAX:
            found = []                                      # live: neither the listed nor the signed form matches
        else:
            found = [e for e in self.pending_events if e[0] == ids[0]]
        if not found:
            return [], [NO_MATCH]
        numeric, event, options = found[0]
        if not 0 <= index < options:
            return [], ["select_event_option: no option %d (the fake's own words)" % index]
        self.pending_events.remove(found[0])
        if self.on_selected is not None:
            self.on_selected(event, index)
        return ["Selected option %d of %s" % (index, event)], []

    def _script_docs(self, text: str) -> tuple[list[str], list[str]] | None:
        """(success lines, failure lines) of a `script_docs` the fake answers itself, having written the logs."""
        if text.strip() != "script_docs" or self.docs is None:
            return None
        self.docs.mkdir(parents=True, exist_ok=True)
        self.docs_runs += 1
        for name in DOCS_LOGS:
            if name not in self.docs_skipped:
                default = ("%s, dump %d of the fake game\n" % (name, self.docs_runs)).encode()
                (self.docs / name).write_bytes(self.docs_logs.get(name, default))
        return [DOCS_DONE], []

    def screenshot(self, pid: int, path: Path, max_width: int = 1600,
                   box: tuple[int, int, int, int] | None = None) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        width, height, rgb = (self.frames.popleft() if len(self.frames) > 1 else self.frames[0]) if self.frames \
            else (1, 1, b"\x00\x00\x00")
        if box is not None:
            left, top, w, h = box
            if left < 0 or top < 0 or w < 1 or h < 1 or left + w > width or top + h > height:
                raise HelperError("bad_request", "box %r is not inside the %dx%d client area" % (box, width, height))
            rgb = b"".join(rgb[((top + y) * width + left) * 3:((top + y) * width + left + w) * 3] for y in range(h))
            width, height = w, h
        width, height, rgb = win_helper.scale_rgb(width, height, rgb, max_width)
        path.write_bytes(win_helper.encode_png(width, height, rgb))
        self.screenshots.append((pid, path, max_width))
        self.boxes.append(None if box is None else tuple(box))
        return path

    def kill(self, proc: ProcId) -> bool:
        already_gone = not self.exists
        self.killed.append(proc)
        self.exists = False
        return already_gone

    def tcp_open(self, port: int) -> None:
        self.tcp_port = port

    def tcp_send(self, data: bytes) -> None:
        self.tcp_sent.append(bytes(data))

    def tcp_recv(self, timeout: float) -> bytes:
        return self.tcp_in.popleft() if self.tcp_in else b""

    def tcp_close(self) -> None:
        self.tcp_port = None
