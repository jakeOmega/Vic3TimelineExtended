"""Notice a load that stopped at the engine's hang point, so that the harness ends its own game then (#2193).

A player's game stops loading once vanilla and its mods define about 8,190 scripted effects, on 1.15.2 and 1.15.3
alike; the harness's own launches on 1.15.3 past it have loaded (70,000 in #2237, 8,290 on 2026-12-11) and hung (8,199
on 2026-12-12, the first live `load_hung`, #2554; docs/guides/scripting_best_practices.md, "The Game Hangs on Load
Once Vanilla and Its Mods Define About 8,190 Scripted Effects (1.15.2 and 1.15.3)"). A harness load can also hang
for other reasons, and a patch could move the line. That hang logged
nothing more: `error.log` and `debug.log` both ended at the game-rules line (HANG_POINT), or
a few `Unknown effect` lines after it, where a healthy load writes the engine's post-load lines (LOADED: `Flag '…' is
set but is never used`) about fifteen seconds later (2026-11-30, some twenty hung loads and as many healthy ones).
Before this, a hung fresh-save run cost `start` its fixed 900 seconds (fixture.FIXTURE_LIMIT_S) and a hung load of a
session's own save up to ten minutes (session.LOAD_WAIT_S), unless the owner force quit the game.

`LoadWatch` follows both logs from the run's launch. `check()` judges the load hung, once, only when all hold:

  * this run's `error.log` has logged HANG_POINT. The logs the game found at its launch are skipped, by the size and
    hash the run's snapshot recorded of them (`LogFollower`'s `found`): the owner's own last game may have stopped
    there. With no record of them (`found` None) the watch stays off, and the run's time limit decides as before;
  * neither log has logged a post-load line (LOADED) at any time, nor lost lines to a rotation (GAP_MARKER: what it
    lost may have been one). Either turns the watch off for good;
  * neither log has grown for LOAD_HUNG_S by the caller's clock. A poll that finds new lines counts as growth at the
    time of that poll, so a watch polled seldom underestimates the silence and judges late, never early;
  * less than ARMED_MAX_S has passed since the hang point: a load that kept writing that long past it is not this
    hang, and the watch turns off.

It is the log's silence after the hang point that is judged, never the time a load takes: a slow healthy load keeps
writing, and a long save load after the post-load lines is never judged at all.

LOAD_HUNG_S is 120 s, the issue's figure, checked against the code's other limits: about seven times the fifteen to
seventeen seconds a healthy load takes from HANG_POINT to LOADED, so a machine loaded several times over (the tests
of a wave beside it) still passes; under the console's first-answer limit (session.CONSOLE_READY_S, 180 s), so a
session's load is judged before its first console try gives up; and it brings a hung fresh-save run's end from 900 s
after the launch to about 150 (the hang point came about 30 s after the launch on the owner's machine).
"""
from __future__ import annotations

import re
import time
from collections.abc import Callable, Mapping
from pathlib import Path

from game_qa.logtail import GAP_MARKER, LogFollower

# The game-rules line: the mod redefines a vanilla game rule, so every load of it logs this one line, and the hang
# comes right after it (the 2026-11-30 probes: `[21:13:28][gamedatabase.h:394]: Duplicated key free_construction
# will not be created from file: common/game_rules/00_game_rules.txt:42`).
HANG_POINT = re.compile(r"Duplicated key free_construction .*common/game_rules/00_game_rules\.txt")
LOADED = "is set but is never used"     # `Flag '…' is set but is never used`: the engine's post-load pass
LOAD_HUNG_S = 120.0
ARMED_MAX_S = 600.0                     # session.LOAD_WAIT_S: past this after the hang point, the watch turns off
POLL_S = 1.0                            # at most one look at the logs a second, however often `check` is called
LOGS = ("error.log", "debug.log")
BUDGET = "python3 scripts/analysis/scripted_effect_budget.py"
NEXT = ("count the scripted effects the run loaded: `%s` gives the mod's, and the harness adds 32 and one per setup "
        "(a player's launch hangs past a total of 8,189 on 1.15.2 and 1.15.3, and a harness run's past it may, so a "
        "hang under it points elsewhere); then the log-triage lessons, \"A load that "
        "stops right after the game-rules line\"" % BUDGET)


class LoadWatch:
    """Follows a run's `error.log` and `debug.log` from its launch and judges whether its load stopped at the hang
    point (the module docstring has the rules). `found` is what the run's snapshot recorded of each log the game
    found at its launch, {name: (size, sha256) or None}, None when the snapshot could not be read (the watch is then
    off). `clock` is the caller's: a session's or a fixture run's, which the tests drive."""

    def __init__(self, logs_dir: Path, found: Mapping[str, tuple[int, str] | None] | None,
                 clock: Callable[[], float] = time.monotonic, hung_s: float = LOAD_HUNG_S,
                 armed_max_s: float = ARMED_MAX_S):
        self._clock = clock
        self.hung_s, self.armed_max_s = hung_s, armed_max_s
        self.off: str | None = None if found is not None else (
            "the run's snapshot could not be read for the logs the game found at its launch, so an earlier game's "
            "lines could not be told from this run's")
        found = dict(found or {})
        self._followers = {name: LogFollower(Path(logs_dir) / name, found=found.get(name)) for name in LOGS}
        self.hang_line: str | None = None
        self.armed_at: float | None = None
        self.grew_at = clock()
        self.last_lines: dict[str, str] = {}
        self._polled_at: float | None = None
        self.verdict: dict | None = None

    def poll(self, force: bool = False) -> None:
        """Read what the logs gained since the last look (at most once every POLL_S unless `force`)."""
        if self.off is not None or self.verdict is not None:
            return
        now = self._clock()
        if not force and self._polled_at is not None and now - self._polled_at < POLL_S:
            return
        self._polled_at = now
        for name, follower in self._followers.items():
            try:
                lines = follower.poll()
            except OSError:
                continue                    # a log that cannot be read this time is no news: no growth, no line
            if not lines:
                continue
            self.grew_at = now
            for line in lines:
                if line == GAP_MARKER:
                    self.off = "%s lost lines to a rotation: a post-load line may have been among them" % name
                    return
                if LOADED in line:
                    self.off = "the load passed the hang point (%s)" % line.strip()[:200]
                    return
                if name == "error.log" and self.hang_line is None and HANG_POINT.search(line):
                    self.hang_line, self.armed_at = line.strip(), now
                if line.strip():
                    self.last_lines[name] = line.strip()

    def check(self) -> dict | None:
        """The verdict once the load has stopped at the hang point (given once), else None."""
        if self.verdict is not None:
            return None
        self.poll()
        if self.off is not None or self.armed_at is None:
            return None
        now = self._clock()
        if now - self.armed_at > self.armed_max_s:
            self.off = "the logs kept growing %g s past the hang point: not this hang" % self.armed_max_s
            return None
        silent = now - self.grew_at
        if silent < self.hung_s:
            return None
        self.verdict = {"silent_s": round(silent, 1), "since_hang_point_s": round(now - self.armed_at, 1),
                        "hang_point": self.hang_line[:300], "last_line": self.last_lines.get("error.log", "")[:300],
                        "last_debug_line": self.last_lines.get("debug.log", "")[:300], "next": NEXT}
        return dict(self.verdict)

    def state(self) -> dict:
        """What the watch knows, for a record: whether it saw the hang point, and why it is off when it is."""
        out: dict = {"hang_point_seen": self.armed_at is not None}
        if self.off is not None:
            out["off"] = self.off
        return out


def detail(verdict: Mapping, what: str = "the game's load") -> str:
    """The refusal's text for a hung load (`what`: the load it was)."""
    return ("%s stopped at the game-rules line, and neither error.log nor debug.log grew for %.0f s after it (a "
            "healthy load logs the engine's `Flag … is set but is never used` lines about fifteen seconds later), so "
            "the harness ends its own game by its pid and start time and restores the owner's files: the reply's "
            "`stop` says how that went. The last line of error.log: %s"
            % (what, verdict.get("silent_s", 0), verdict.get("last_line") or verdict.get("hang_point")))
