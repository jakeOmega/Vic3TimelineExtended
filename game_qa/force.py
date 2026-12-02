"""`stop --force`: end the harness's own game when it is stuck, from a second shell, then see the owner's files put
back by the restore a normal stop runs (#2193, #2194).

Why `stop` cannot do it: the session server answers one request at a time, in its main thread (server.py, a plain
HTTPServer). While `start` (its fresh-save run included) or `fixture` is being answered, a `stop` waits in the
listen queue until that verb returns, and its client gives up first (`no_answer`); the expiry it carries means it is
never run later. SIGTERM to the server is only noted while a verb runs. A `Session.stop()` from inside `start` only
sets `_abort`, which the fixture's run and the console's load waits never look at. And only the server's helper
has the game as its own to end. So this verb does not ask the server to end the game: it ends it itself, then hands
the restore to whoever is to run it.

The owner's go-ahead, 2026-12-01: "Got it - sure, let's build it.", within these limits of theirs:

  * Only the harness's own game: the process the run's snapshot journal records as `started`, listed now with that
    pid and that creation time, and proved again by a helper of its own (`adopt`, then `kill`, which compares the
    creation time through the handle it ends). Any mismatch refuses, and nothing is ended. There is never more than
    one run unfinished (snapshots never nest), and a session whose `session.json` names another run's snapshot is
    refused too.
  * Only when it is truly stuck, never while its log advances. `watch` keeps, in the snapshot's folder
    (LOG_ACTIVITY), when it last saw `error.log` or `debug.log` change (their file id and size, read through an
    open handle, at each of its looks), refreshed at every look: a record not refreshed in FRESH_S vouches for
    nothing. The game is stuck when neither log has changed for STUCK_S, by that record and a look of this verb's
    own, both before and after its window probe; and, outside the run's fresh-save run or its load, when its window
    does not answer either (the helper's `window`: IsHungAppWindow, at two readings PROBE_GAP_S apart; no window at
    all is no answer). During the fresh-save run or the load, and only within LOAD_PHASE_S of the start, the window
    is not asked: a loading game's window may answer or not, and its console cannot, but the silence is required all
    the same. Otherwise: `not_stuck`, with
    what was seen and when the log last moved; `silence_unknown` when there is no record to measure it by.
  * Always followed by the restore and the checks of a normal stop, run once (`_restored`). While the session server
    holding this run is busy, its blocked verb's own stop restores, and this waits for the verdict in the journal;
    once it answers with the run still unfinished, this posts it `stop`. With no server, one that died, or one that
    holds another run, this waits for `watch` to record the exit and restores itself. Every restore the harness runs
    is `restore <id> --unless-judged`, which under the backup root's lock gives no second verdict to a snapshot that
    has one, so whichever path comes second changes nothing.

STUCK_S is 180 s, the issue's suggestion: longer than the hang point's LOAD_HUNG_S (120 s, which the run itself
applies, game_qa.loadwatch), since this applies anywhere in a run, and as long as the console's first-answer limit
(session.CONSOLE_READY_S). A long tick that freezes the window and logs nothing for that long would pass the test: a
weekly tick once ran 781 s under the script profiler (docs/guides/python_tools.md, `advance`), so on a late save with
`profile start` on, wait one out rather than force it.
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
FRESH_S = 30.0                  # `watch`'s record must be this recent (it looks every 5 s, at most every 10)
LOAD_PHASE_S = 900.0            # after `started`, no run is in its load any more (session WINDOW_WAIT_S + LOAD_WAIT_S)
WAIT_S = 600.0                  # for the session to finish the run once its game is gone (client.STOP_TIMEOUT_S)
SERVER_POLL_S = 2.0
STATUS_S = 10.0                 # client.STATUS_TIMEOUT_S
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
    """What `watch` sees of the game's logs at its looks, kept in the snapshot's folder (LOG_ACTIVITY) for `stop
    --force`: when this `watch` first looked (`since`), when either log last changed (`moved`) and when it last
    looked (`looked`), all by the backup drive's clock, with the logs' file ids and sizes. Written at every look,
    replacing the file whole, so a record that stops being refreshed shows that its `watch` has stopped. Never raises:
    a look it cannot make leaves `error` in the record when it can. An older record cannot be taken for a silence
    longer than the truth, since `stop --force` also compares the logs as they are now with the record's (a change of
    file id or size since then is a move)."""

    def __init__(self, snap: snapshot.Snapshot, user_data: Path):
        self._snap, self._user = snap, Path(user_data)
        self._last: dict | None = None
        self._since: str | None = None
        self._moved: str | None = None

    def look(self) -> None:
        try:
            sig = log_signature(self._user)
        except OSError as e:
            self._write({"error": "the logs could not be read: %s" % e})
            self._last = None
            return
        try:
            now = snapshot._drive_clock(self._snap.dir).strftime(_TIME)
        except OSError as e:
            self._write({"error": "the backup drive's clock could not be read: %s" % e})
            self._last = None
            return
        if self._since is None:
            self._since = now
        if sig != self._last:
            self._moved = now
        if self._write({"since": self._since, "moved": self._moved, "looked": now, "logs": sig}):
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
    record is `watch`'s (LogActivity), and it must have been refreshed in the last FRESH_S: a `watch` that has
    stopped looking vouches for nothing. The logs are looked at again here, and any change since the record's look is
    a move. Times are the backup drive's clock on both sides."""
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
        looked = dt.datetime.strptime(str(record.get("looked")), _TIME).replace(tzinfo=dt.timezone.utc)
        now = snapshot._drive_clock(snap.dir)
    except (OSError, ValueError) as e:
        return {"silent_s": None, "why": "the record's times could not be read: %s" % e}
    if (now - looked).total_seconds() > FRESH_S:
        return {"silent_s": None, "why": "`watch` last looked at the logs at %s, more than %g s ago: it has stopped, "
                                         "so its record vouches for nothing. `python3 -m game_qa watch %s` again, "
                                         "then try again once the logs have been silent %g s by its record"
                                         % (record.get("looked"), FRESH_S, snap.id, STUCK_S)}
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
    run folder has a `launch` step and no `console_ready` step whose outcome is ok), or None (loaded, which asks the
    window). Only within LOAD_PHASE_S of `started` by the backup drive's clock: past it, or with a time that cannot
    be read, a run is taken as loaded, so a lost step or a run of hours never leaves the window unasked."""
    starts = [e for e in journal if e.get("event") == "started"]
    if not starts:
        return None
    try:
        began = dt.datetime.strptime(str(starts[-1].get("at")), _TIME).replace(tzinfo=dt.timezone.utc)
        if (snapshot._drive_clock(snap.dir) - began).total_seconds() > LOAD_PHASE_S:
            return None
    except (OSError, ValueError):
        return None
    args = starts[-1].get("args")
    args = [str(a).lower().lstrip("-") for a in args] if isinstance(args, list) else []
    if "handsoff" in args and "scripted_tests" in args:
        return "fresh_save_run"
    steps_file = Path(run_root) / snap.id / "steps.jsonl"
    try:
        steps = [json.loads(line) for line in steps_file.read_text("utf-8").splitlines() if line.strip()]
        verbs = [(step.get("verb"), step.get("outcome")) for step in steps]
    except (OSError, ValueError, AttributeError):
        return None
    if any(verb == "launch" for verb, _ in verbs) and ("console_ready", "ok") not in verbs:
        return "load"
    return None


def _verdict(snap: snapshot.Snapshot) -> str | None:
    ended = [e.get("event") for e in snapshot.journal(snap) if e.get("event") in ("restored", "held")]
    return ended[-1] if ended else None


# ---- the verb


def force_stop(backup_root: Path, user_data: Path, *, list_games: Callable[[], list[ProcId]],
               new_helper: Callable[[], Any], run_cli: Callable, read_info: Callable[[Path], dict | None],
               server_state: Callable[[dict | None], str], post: Callable[[str, float], tuple[dict, int]],
               run_root: Path | None = None, sleep: Callable[[float], None] = time.sleep,
               clock: Callable[[], float] = time.monotonic) -> tuple[dict, int]:
    """`stop --force` (the module docstring has the rules). Returns (reply, exit code): 0 only when the owner's files
    are back (a `restored` verdict). `post(verb, timeout)` posts to the session server `session.json` names (the
    client's `call`). `outcome` is `force_ended`, or `already_exited` when the game had gone by the kill (`ended`
    false); the run's one restore is seen through either way."""
    backup_root, user_data = Path(backup_root), Path(user_data)
    run_root = Path(run_root) if run_root is not None else backup_root / "runs"
    helper = None
    try:
        snap, proc, journal = _the_run(backup_root, read_info)
        seen = _the_game(proc, list_games)
        where = phase(snap, journal, run_root)
        saw = {"phase": where or "loaded", "stuck_after_s": STUCK_S}
        _require_silence(silence(snap, user_data), saw)        # before any helper: a moving log ends it here
        helper = new_helper()
        stuck = _stuck(snap, proc, where, user_data, helper, sleep, saw)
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
    alive = ended.get("outcome") == "ended"
    out = {"outcome": "force_ended" if alive else "already_exited", "ended": alive, "snapshot": snap.id,
           "game": {"pid": proc.pid, "created": proc.created}, "listed": seen, "stuck": stuck, "kill": ended}
    return _restored(out, snap, backup_root, run_cli, read_info, server_state, post, sleep, clock)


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


def _stuck(snap, proc: ProcId, where: str | None, user_data: Path, helper, sleep, seen: dict) -> dict:
    """What shows the game stuck, its logs already found silent (`seen`), or Refused (`not_stuck`,
    `silence_unknown`, `mismatch`): the helper proves the process, the window is probed twice (past the load it must
    not answer; no window at all is no answer), and the logs must still be silent after the probe."""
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
                      % seen["silent_s"], saw=seen)
    _require_silence(silence(snap, user_data), seen)
    return seen


def _require_silence(quiet: Mapping, seen: dict) -> None:
    seen.update({k: v for k, v in quiet.items() if k != "logs"})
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


def _restored(out: dict, snap, backup_root: Path, run_cli, read_info, server_state, post, sleep,
              clock) -> tuple[dict, int]:
    """After the game was ended: see the run's one restore through, never running a second. Every SERVER_POLL_S, up
    to WAIT_S:

      * the run has a verdict: report it (the blocked verb's own stop, or an earlier restore, gave it);
      * no session server is named, or the one named is gone: restore here (`_restore_here`);
      * the server is busy (its blocked verb is ending, and its own stop restores): wait. Nothing is queued behind
        it: a `stop` that waited there could run after a later `start` and end that game, which is not stuck;
      * the server answers: if its session holds this run, `stop` is posted to it, once (the session restores and
        settles its overlay); if it holds another run or none, it will never finish this one, so restore here.

    Past WAIT_S with the server still busy, the reply says to `stop` once it answers."""
    deadline = clock() + WAIT_S
    posted = False
    while True:
        verdict = _verdict(snap)
        if verdict is not None:
            out.update(restore_by=out.get("restore_by", "session"), verdict=verdict, held=verdict == "held")
            if verdict == "held":
                out["next"] = ("the restore held snapshot %s for the owner: `python3 -m game_qa held`, and tell them "
                               "why (its journal's last `held` entry)" % snap.id)
            return out, 0 if verdict == "restored" else 2
        info = read_info(backup_root)
        state = server_state(info) if info is not None else "stale"
        if state == "stale":
            if info is not None:
                out["server_gone"] = "the session's server ended without a verdict for this run: it is restored here"
            return _restore_here(out, snap, run_cli, sleep, clock)
        if state == "live" and not posted:
            status, _code = post("status", STATUS_S)
            session = status.get("session") if isinstance(status, dict) else None
            held_run = session.get("snapshot") if isinstance(session, dict) else None
            if isinstance(session, dict) and held_run != snap.id:
                out["server_other_run"] = ("the session's server holds %s, not this run, so it will never finish this "
                                           "run: it is restored here" % (held_run or "no run"))
                return _restore_here(out, snap, run_cli, sleep, clock)
            if held_run == snap.id:
                posted = True
                reply, _code = post("stop", WAIT_S)
                out["stop"] = reply
                if isinstance(reply, dict) and reply.get("snapshot") == snap.id and reply.get("next"):
                    out["next"] = reply["next"]
                continue                    # its verdict, if it gave one, is in the journal: read there
        if clock() >= deadline:
            out.update(restore_by="session", verdict=None,
                       next="the session's server has not finished this run in %g s: once `python3 -m game_qa status` "
                            "answers, `python3 -m game_qa stop`; the session restores" % WAIT_S)
            return out, 2
        sleep(SERVER_POLL_S)


def _restore_here(out: dict, snap, run_cli, sleep, clock) -> tuple[dict, int]:
    """No session to restore: wait for `watch` to record the exit, then `restore <id> --unless-judged`."""
    deadline = clock() + WATCH_WAIT_S
    while not any(e.get("event") == "game_exited" for e in snapshot.journal(snap)) and clock() < deadline:
        sleep(WATCH_POLL_S)
    reply, code = fixture.restore_retried(run_cli, snap.id, sleep, RESTORE_RETRIES)
    out.update(restore_by="stop --force", restore=reply, held=reply.get("held") is True)
    if reply.get("reason") == "already_judged":
        out["restore_by"] = "session"           # another path judged it first: nothing was changed here
    if code != 0:
        out["next"] = ("the restore did not finish (%s): once no Victoria 3 process runs, `python3 -m game_qa restore "
                       "%s`; a hold is the owner's" % (reply.get("refused") or reply.get("reason"), snap.id))
    else:
        out["next"] = "`python3 -m game_qa remove-overlay` if `doctor` names an overlay folder left"
    return out, code
