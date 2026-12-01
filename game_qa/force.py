"""`stop --force`: end the harness's own game when it is stuck, from a second shell, then see the owner's files put
back by the restore a normal stop runs (#2193, #2194).

Why `stop` cannot do it: the session server answers one request at a time, in its main thread (server.py, a plain
HTTPServer). While `start` (its fresh-save run included) or `fixture` is being answered, a `stop` waits in the
listen queue until that verb returns, and its client gives up first (`no_answer`); the expiry it carries means it is
never run later. SIGTERM to the server is only noted while a verb runs. A `Session.stop()` from inside `start` only
sets `_abort`, which the fixture's run and the console's load waits never look at. And only the server's helper
has the game as its own to end. So this verb does not ask the server to end the game: it ends it itself, then hands
the restore to whoever is to run it.

The owner's limits (2026-12-01, asked whether Claude should be able to force quit a frozen game itself, and given
these limits: "Got it - sure, let's build it"):

  * Only the harness's own game: the process the run's snapshot journal records as `started`, listed now with that
    pid and that creation time, and proved again by a helper of its own (`adopt`, then `kill`, which compares the
    creation time through the handle it ends). Any mismatch refuses, and nothing is ended. There is never more than
    one run unfinished (snapshots never nest), and a session whose `session.json` names another run's snapshot is
    refused too.
  * Only when it is truly stuck, never while its log advances. `watch` keeps, in the snapshot's folder
    (LOG_ACTIVITY), when it last saw `error.log` or `debug.log` change (their file id and size, read through an
    open handle, at each of its looks). The game is stuck when neither has changed for STUCK_S, by that record
    and a look of this verb's own, both before and after its window probe; and, outside the run's fresh-save run
    or its load, when its window does not answer either (the helper's `window`: IsHungAppWindow, at two readings
    PROBE_GAP_S apart). During the fresh-save run or the load the window is not asked: a loading game's window may
    answer or not, and its console cannot, but the silence is required all the same. Otherwise: `not_stuck`, with
    what was seen and when the log last moved; `silence_unknown` when there is no record to measure it by.
  * Always followed by the restore and the checks of a normal stop, run once. While a session server is named
    (live or busy), the session restores: its blocked verb's own cleanup (start's or fixture's stop) or the `stop`
    this posts once the game is gone, which waits behind that verb; this verb never restores then, and reads the
    verdict from the journal when the server ended before answering. With no server, or one that died before any
    verdict, this verb waits for `watch` to record the exit and runs `restore <id> --unless-judged`, which under the
    backup root's lock gives no second verdict to a snapshot that has one.

STUCK_S is 180 s, the issue's suggestion: longer than the hang point's LOAD_HUNG_S (120 s, which the run itself
applies, game_qa.loadwatch), since this applies anywhere in a run, and as long as the console's first-answer limit
(session.CONSOLE_READY_S). A long tick that freezes the window and logs nothing for that long would be taken for
stuck: the longest measured was a weekly tick of 781 s under the script profiler (2026-11-22), so on a late save
with `profile start` on, wait it out rather than force.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import time
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from game_qa import fixture, gate, restore, snapshot
from game_qa.gate import ProcId

STUCK_S = 180.0
PROBE_GAP_S = 5.0
WAIT_S = 600.0                  # the session's stop, posted once the game is gone (client.STOP_TIMEOUT_S)
WATCH_WAIT_S = 60.0             # with no server: for `watch` to record the exit (session.WATCH_WAIT_S)
WATCH_POLL_S = 1.0
LOG_ACTIVITY = "log_activity.json"      # in the snapshot's folder, written by `watch`
LOGS = ("error.log", "debug.log")
FORCE_EVENT = "force_stop"      # journaled once the game was ended here (`outcome`: ended or already_exited)
# restore's refusals that waiting clears (session.RESTORE_WAITS, with the waits the session gives them)
RESTORE_RETRIES = {"watch_still_recording": fixture.RESTORE_RETRY_TOTAL_S, "busy": fixture.BUSY_RETRY_TOTAL_S}
_TIME = "%Y-%m-%dT%H:%M:%SZ"


class Refused(Exception):
    def __init__(self, code: str, detail: str, **fields):
        super().__init__(code)
        self.result = {"refused": code, "detail": detail, **fields}


# ---- what `watch` keeps of the logs


def log_signature(user_data: Path) -> dict[str, list[int] | None]:
    """{log: [file id, size]} for `error.log` and `debug.log` (None for one that is not there), each read through an
    open handle, as the log follower reads them: a size from a directory listing can lag behind a file being
    written. A log there that cannot be opened raises OSError."""
    out: dict[str, list[int] | None] = {}
    for name in LOGS:
        try:
            with open(Path(user_data) / "logs" / name, "rb") as handle:
                st = os.fstat(handle.fileno())
        except FileNotFoundError:
            out[name] = None
            continue
        out[name] = [int(st.st_ino), int(st.st_size)]
    return out


class LogActivity:
    """What `watch` sees of the game's logs at its looks: when either changed last, by the backup drive's clock, kept
    in the snapshot's folder (LOG_ACTIVITY) for `stop --force`. Written when the logs changed since the look before
    (the first look counts as a change), replacing the file whole. Never raises: a look it cannot make or a record it
    cannot write leaves `error` in the record when it can, and an older record cannot be taken for a silence longer
    than the truth, since `stop --force` also compares the logs as they are now with the record's (a change of file
    id or size since then is a move)."""

    def __init__(self, snap: snapshot.Snapshot, user_data: Path):
        self._snap, self._user = snap, Path(user_data)
        self._last: dict | None = None
        self._since: str | None = None

    def look(self) -> None:
        try:
            sig = log_signature(self._user)
        except OSError as e:
            self._write({"error": "the logs could not be read: %s" % e})
            self._last = None
            return
        if sig == self._last:
            return
        try:
            now = snapshot._drive_clock(self._snap.dir).strftime(_TIME)
        except OSError as e:
            self._write({"error": "the backup drive's clock could not be read: %s" % e})
            self._last = None
            return
        if self._since is None:
            self._since = now
        if self._write({"since": self._since, "moved": now, "logs": sig}):
            self._last = sig

    def _write(self, record: dict) -> bool:
        path = self._snap.dir / LOG_ACTIVITY
        temp = path.with_name(LOG_ACTIVITY + ".%d.tmp" % os.getpid())
        try:
            temp.write_text(json.dumps({**record, "watch_pid": os.getpid()}) + "\n", "utf-8")
            os.replace(temp, path)
            return True
        except OSError:
            try:
                temp.unlink()
            except OSError:
                pass
            return False


def silence(snap: snapshot.Snapshot, user_data: Path) -> dict:
    """How long neither log has changed, as far as can be proved: `silent_s` (None when it cannot be measured, with
    `why`), `log_last_moved` (the drive-clock time `watch` saw them change last, or "now") and `watched_since`. The
    record is `watch`'s (LogActivity); the logs are looked at again here, and any change since the record's look is a
    move. Times are the backup drive's clock on both sides."""
    try:
        record = json.loads((snap.dir / LOG_ACTIVITY).read_text("utf-8"))
    except (OSError, ValueError):
        return {"silent_s": None, "why": "`watch` has kept no record of the game's logs for this run (a watch from "
                                         "before #2193, or one that could not write it)"}
    if not isinstance(record, dict) or "error" in record or not isinstance(record.get("logs"), dict):
        return {"silent_s": None, "why": "`watch`'s record of the logs says it could not read them: %s"
                                         % (record.get("error") if isinstance(record, dict) else record)}
    try:
        now_sig = log_signature(user_data)
    except OSError as e:
        return {"silent_s": None, "why": "the logs could not be read now: %s" % e}
    if now_sig != record["logs"]:
        return {"silent_s": 0.0, "log_last_moved": "now", "logs": now_sig, "watched_since": record.get("since")}
    try:
        moved = dt.datetime.strptime(str(record.get("moved")), _TIME).replace(tzinfo=dt.timezone.utc)
        now = snapshot._drive_clock(snap.dir)
    except (OSError, ValueError) as e:
        return {"silent_s": None, "why": "the time could not be read: %s" % e}
    return {"silent_s": round(max(0.0, (now - moved).total_seconds()), 1), "log_last_moved": record.get("moved"),
            "logs": now_sig, "watched_since": record.get("since")}


# ---- which run, and whether it is loading


def _started(journal: list[dict]) -> ProcId | None:
    starts = [e for e in journal if e.get("event") == "started"]
    if not starts:
        return None
    try:
        return ProcId(int(starts[-1]["pid"]), str(starts[-1]["created"]))
    except (KeyError, TypeError, ValueError):
        return None


def phase(snap: snapshot.Snapshot, journal: list[dict], run_root: Path) -> str | None:
    """`fresh_save_run` (a start's fresh-save run or a `fixture` run: launched with `-handsoff` and `-scripted_tests`,
    fixture.FIXTURE_ARGS), `load` (a session's game, `script-docs`' included, whose console has not answered yet: its
    run folder has a `launch` step and no `console_ready` step), or None (a session that loaded, or a run this cannot
    tell, which is judged as loaded: its window must not answer)."""
    starts = [e for e in journal if e.get("event") == "started"]
    args = starts[-1].get("args") if starts else None
    args = [str(a).lower().lstrip("-") for a in args] if isinstance(args, list) else []
    if "handsoff" in args and "scripted_tests" in args:
        return "fresh_save_run"
    steps_file = Path(run_root) / snap.id / "steps.jsonl"
    try:
        verbs = [json.loads(line).get("verb") for line in steps_file.read_text("utf-8").splitlines() if line.strip()]
    except (OSError, ValueError, AttributeError):
        return None
    if "launch" in verbs and "console_ready" not in verbs:
        return "load"
    return None


def _verdict(snap: snapshot.Snapshot) -> str | None:
    ended = [e.get("event") for e in snapshot.journal(snap) if e.get("event") in ("restored", "held")]
    return ended[-1] if ended else None


# ---- the verb


def force_stop(backup_root: Path, user_data: Path, *, list_games: Callable[[], list[ProcId]],
               new_helper: Callable[[], Any], run_cli: Callable, read_info: Callable[[Path], dict | None],
               server_state: Callable[[dict | None], str], post_stop: Callable[[float], tuple[dict, int]],
               run_root: Path | None = None, sleep: Callable[[float], None] = time.sleep,
               clock: Callable[[], float] = time.monotonic) -> tuple[dict, int]:
    """`stop --force` (the module docstring has the rules). Returns (reply, exit code): 0 only when the game was ended
    and the owner's files are back (`restored`)."""
    backup_root, user_data = Path(backup_root), Path(user_data)
    run_root = Path(run_root) if run_root is not None else backup_root / "runs"
    helper = None
    try:
        snap, proc, journal = _the_run(backup_root, read_info)
        seen = _the_game(proc, list_games)
        helper = new_helper()
        stuck = _stuck(snap, proc, journal, user_data, run_root, helper, sleep)
        ended = _end(snap, proc, helper, stuck)
    except Refused as refusal:
        return dict(refusal.result, outcome="refused", ended=False), 2
    finally:
        close = getattr(helper, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass
    out = {"outcome": "force_ended", "ended": True, "snapshot": snap.id, "game": {"pid": proc.pid,
           "created": proc.created}, "listed": seen, "stuck": stuck, "kill": ended}
    return _restored(out, snap, backup_root, run_cli, read_info, server_state, post_stop, sleep, clock)


def _the_run(backup_root: Path, read_info) -> tuple[snapshot.Snapshot, ProcId, list[dict]]:
    """The one unfinished run with a recorded start, its game and its journal; Refused otherwise."""
    runs = restore.unfinished(backup_root)
    if not runs:
        raise Refused("no_game_of_ours", "no run of the harness has a game recorded as started and not yet restored "
                                         "or held, so there is no game of the harness's own to end: nothing was ended")
    if len(runs) > 1:
        raise Refused("ambiguous", "%d runs are unfinished (%s), which snapshots never allow: the owner looks at "
                                   "them; nothing was ended" % (len(runs), ", ".join(s.id for s in runs)))
    snap = runs[0]
    journal = snapshot.journal(snap)
    proc = _started(journal)
    if proc is None:
        raise Refused("unreadable_start", "snapshot %s's `started` entry cannot be read: nothing was ended" % snap.id)
    if proc.created == gate.UNKNOWN_START:
        raise Refused("unknown_start", "`launch` could not read the start time of pid %d, so it cannot be told from "
                                       "another program: nothing was ended. Ask the owner to close the game" % proc.pid)
    if any(e.get("event") == "game_exited" for e in journal):
        raise Refused("already_exited", "`watch` recorded the exit of this run's game (snapshot %s): nothing to end. "
                                        "`stop` finishes the session" % snap.id)
    info = read_info(backup_root)
    named = info.get("snapshot") if isinstance(info, dict) else None
    if named is not None and named != snap.id:
        raise Refused("mismatch", "the running session names snapshot %s, and the unfinished run is %s: nothing was "
                                  "ended" % (named, snap.id))
    return snap, proc, journal


def _the_game(proc: ProcId, list_games) -> list[dict]:
    try:
        games = list_games()
    except gate.GateError as e:
        raise Refused("cannot_look", "the game processes could not be listed (%s): nothing was ended" % e) from None
    listed = [{"pid": g.pid, "created": g.created} for g in games]
    if proc in games:
        return listed
    if any(g.pid == proc.pid for g in games):
        raise Refused("mismatch", "pid %d is listed with another start time than the %s `launch` recorded: it is not "
                                  "the harness's game, and nothing was ended" % (proc.pid, proc.created), listed=listed)
    raise Refused("not_running", "the run's game (pid %d, started %s) is not running: nothing to end. `stop` finishes "
                                 "the session" % (proc.pid, proc.created), listed=listed)


def _stuck(snap, proc: ProcId, journal, user_data: Path, run_root: Path, helper, sleep) -> dict:
    """What shows the game stuck, or Refused (`not_stuck`, `silence_unknown`, `mismatch`)."""
    where = phase(snap, journal, run_root)
    quiet = silence(snap, user_data)
    seen = {"phase": where or "loaded", "stuck_after_s": STUCK_S, **quiet}
    _require_silence(quiet, seen)
    try:
        helper.adopt(proc)
    except Exception as e:
        raise Refused("mismatch", "the helper finds no live process %d started at %s (%s): nothing was ended"
                      % (proc.pid, proc.created, e), saw=seen) from None
    first = helper.window(proc.pid)
    sleep(PROBE_GAP_S)
    second = helper.window(proc.pid)
    answers = any(w.exists and w.responding for w in (first, second))
    seen["window"] = {"exists": bool(first.exists or second.exists), "responding": answers}
    if where is None and answers:
        raise Refused("not_stuck", "the game's window answers (it is not hung), though its logs have not changed for "
                                   "%.0f s: an idle game logs nothing. Nothing was ended; `stop` ends it"
                      % quiet["silent_s"], saw=seen)
    if where is None and not (first.exists or second.exists):
        raise Refused("not_stuck", "the game has no window to probe, so it cannot be shown not to answer: nothing "
                                   "was ended", saw=seen)
    again = silence(snap, user_data)
    seen.update({k: v for k, v in again.items() if k != "logs"})
    _require_silence(again, seen)
    return seen


def _require_silence(quiet: Mapping, seen: dict) -> None:
    if quiet.get("silent_s") is None:
        raise Refused("silence_unknown", "how long the game's logs have been silent cannot be measured (%s), so it "
                                         "cannot be shown stuck: nothing was ended" % quiet.get("why"), saw=seen)
    if quiet["silent_s"] < STUCK_S:
        raise Refused("not_stuck", "the game's logs moved %s (%.0f s ago; it is taken for stuck only after %.0f s "
                                   "with neither error.log nor debug.log changing): it is not stuck, and nothing was "
                                   "ended" % ("just now" if quiet.get("log_last_moved") == "now"
                                              else "at %s" % quiet.get("log_last_moved"), quiet["silent_s"], STUCK_S),
                      saw=seen)


def _end(snap, proc: ProcId, helper, stuck: dict) -> dict:
    """End the game by its pid and creation time (the helper proves both again through the handle it ends), and
    journal it; Refused when the helper refuses (nothing was ended then)."""
    try:
        gone = bool(helper.kill(proc))
    except Exception as e:
        raise Refused("not_ended", "ending pid %d failed (%s): the game may still be up. Ask the owner to close it"
                      % (proc.pid, e), saw=stuck) from None
    outcome = "already_exited" if gone else "ended"
    try:
        snapshot.record(snap, FORCE_EVENT, outcome=outcome, pid=proc.pid, created=proc.created,
                        silent_s=stuck.get("silent_s"), phase=stuck.get("phase"),
                        responding=(stuck.get("window") or {}).get("responding"))
        return {"outcome": outcome}
    except OSError as e:
        return {"outcome": outcome, "not_journaled": str(e)}


def _restored(out: dict, snap, backup_root: Path, run_cli, read_info, server_state, post_stop, sleep,
              clock) -> tuple[dict, int]:
    """After the game was ended: the restore, by the session while one is named, else here (the module docstring)."""
    info = read_info(backup_root)
    if info is not None and server_state(info) in ("live", "busy"):
        reply, code = post_stop(WAIT_S)
        if isinstance(reply, dict) and "outcome" in reply:
            out.update(restore_by="session", stop=reply, held=reply.get("held") is True)
            if reply.get("next"):
                out["next"] = reply["next"]
            return out, code
        verdict = _verdict(snap)
        if verdict is not None:
            out.update(restore_by="session", verdict=verdict, held=verdict == "held", stop_reply=reply,
                       detail="the session finished the run itself (its blocked verb's own stop) and ended before it "
                              "could answer this `stop`")
            if verdict == "held":
                out["next"] = ("the restore held snapshot %s for the owner: `python3 -m game_qa held`, and tell them "
                               "why (its journal's last `held` entry)" % snap.id)
            return out, 0 if verdict == "restored" else 2
        info = read_info(backup_root)
        if info is not None and server_state(info) in ("live", "busy"):
            out.update(restore_by="session", verdict=None, stop_reply=reply,
                       next="the session's server is still busy and will restore when its verb ends: once `python3 -m "
                            "game_qa status` answers, `python3 -m game_qa stop`")
            return out, 2
        out["server_gone"] = "the session's server ended without a verdict: the restore is run here"
    return _restore_here(out, snap, run_cli, sleep, clock)


def _restore_here(out: dict, snap, run_cli, sleep, clock) -> tuple[dict, int]:
    """No session to restore: wait for `watch` to record the exit, then `restore <id> --unless-judged`."""
    deadline = clock() + WATCH_WAIT_S
    while not any(e.get("event") == "game_exited" for e in snapshot.journal(snap)) and clock() < deadline:
        sleep(WATCH_POLL_S)
    reply, code = fixture.restore_retried(lambda argv: run_cli([*argv, "--unless-judged"]), snap.id, sleep,
                                          RESTORE_RETRIES)
    out.update(restore_by="stop --force", restore=reply, held=reply.get("held") is True)
    if code != 0:
        out["next"] = ("the restore did not finish (%s): once no Victoria 3 process runs, `python3 -m game_qa restore "
                       "%s`; a hold is the owner's" % (reply.get("refused") or reply.get("reason"), snap.id))
    else:
        out["next"] = "`python3 -m game_qa remove-overlay` if `doctor` names an overlay folder left"
    return out, code
