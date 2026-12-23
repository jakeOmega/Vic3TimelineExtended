"""Put the owner's files back after a run, or hold the snapshot when they have changed since.

`compare` says how the user-data folder differs from a snapshot. `restore` puts the folder back, unless the
owner may have played since, in which case it changes nothing and records the snapshot as held. `recover`
finishes the runs a dead driver left behind, `held` names the snapshots waiting for the owner, and `prune`
trims old snapshots (and the store files only they used).

The rules (spec section 5.3):

- A file is changed when its SHA-256 differs from the manifest's. Size and time are never enough.
- The run's end is the journal's `game_exited`, else its last `heartbeat`, else `started`. A changed, added or
  created file modified more than SLACK_SECONDS after it means someone else has used the folder: hold. Logs
  (`logs/*`) are never judged: the game writes them to the last moment, and the saves tell the story.
- A file whose bytes are still the snapshot's is never rewritten. If the run moved its time (the game writes
  `pdx_settings.json` again at launch with the same bytes), a restore that finishes puts the snapshot's time back
  on it, judging the time as the hold rule does: one later than the run's end by more than SLACK_SECONDS is
  someone else's and stays, as does every time when the journal gives no end.
- Journal times come from the backup drive's clock (see `snapshot.record`), as file times do.
- A snapshot is never deleted unless its journal ends in `restored` (or says nothing at all), and never by
  the run that made it.
- The owner's own saves in `save games/` are never copied, so they cannot be put back (#1725). They are compared by
  the size and time `snapshot.take` listed: one changed or gone holds (`manual_save_changed`), but only once
  everything else is back; a new one is left where it is and listed (`Outcome.manual_saves`).
"""

from __future__ import annotations

import contextlib
import fnmatch
import hashlib
import os
import re
import shutil
import stat
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from game_qa import snapshot
from game_qa.snapshot import Entry, Snapshot

# Patterns are relative to the user-data folder and match files directly in the named folder.
HARNESS_CREATED = ("save games/TEST_FAIL_*.v3", "save games/te_qa_*.v3", "tests.txt")
HARNESS_KEPT = ("save games/te_qa_fixture_*.v3",)

# A file counts as modified after the run only if it is newer than the run's end by more than this.
# Journal times have one-second resolution and the game's last write may follow its exit by a moment.
SLACK_SECONDS = 2.0

# prune() leaves alone every store file younger than this, named or not: a take in another session
# copies its files into the store before its manifest names them.
SWEEP_MIN_AGE_SECONDS = 24 * 60 * 60

# Where restore() keeps the run's logs when it is not told a folder: beside the snapshot's journal.
RUN_LOGS_NAME = "run_logs"

_TEMP_SUFFIX = ".te_qa_restore.tmp"
_CHUNK = 1024 * 1024
_TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
_BUCKET_NAME = re.compile(r"^[0-9a-f]{2}$")
_BLOB_NAME = re.compile(r"^[0-9a-f]{64}$")
# In `save games/` only the game's own rotation names may be taken for something the run pushed in. OneDrive
# makes conflict copies such as `autosave-<PC name>.v3` and `autosave_1-<PC name>.v3`; they are the owner's.
_ROTATION_NAME = re.compile(r"^autosave(_\d+|_exit)?\.v3$")
# An unattended run ends at its `-run_until` without an `autosave_exit.v3` (the 1836 fixture's runs wrote none), and
# a session's game is ended by its process. One that is new or changed after a run, and not a plain-text save
# dated inside an unattended run (its game closed by hand), came from another game, such as the owner's on another
# PC, synced in by OneDrive with that PC's times; and so did an autosave whose own `game_date` an unattended run
# from 1836 never reached. Either holds (`not_the_runs_save`). The owner's own autosaves, moved down the rotation,
# carry bytes the manifest has and are not judged.
_EXIT_AUTOSAVE = "save games/autosave_exit.v3"
_SAVE_GAME_DATE = re.compile(rb"\n\tgame_date=([0-9]{1,4})\.([0-9]{1,2})\.([0-9]{1,2})\n")
_RUN_UNTIL = re.compile(r"-run_until=([0-9]{1,4})\.([0-9]{1,2})\.([0-9]{1,2})")
_GAME_START = (1836, 1, 1)
# Names in `save games/` that are the harness's, whatever they end in: the fixture, its switched-rule copies and the
# `.part` they are staged as (`te_qa_*`), a failed scripted test's save (`TEST_FAIL_*`). Never one of the owner's saves.
_HARNESS_SAVE_PREFIXES = ("te_qa_", "TEST_FAIL_")


@dataclass
class Diff:
    changed: list[str]  # in the manifest, present now, with other bytes
    missing: list[str]  # in the manifest, gone now
    added_in_set: list[str]  # matches SNAPSHOT_SET, not in the manifest (an autosave pushed in, a new log)
    created: list[str]  # a harness name (HARNESS_CREATED, not HARNESS_KEPT) that was not there before


@dataclass
class Outcome:
    restored: list[str]
    removed: list[str]
    held: bool  # True only if this call recorded the snapshot as held
    # "" | "other_game_running" | "modified_after_exit" | "no_reference_time" | "not_the_runs_save"
    # | "modified_during_restore"
    # | "retime_unverified" (everything was put back, but one file, named in the journal entry, carries the
    # snapshot's time over bytes that could not be read back, and the time could not be moved off again)
    # | "manual_save_changed" (everything was put back, but one of the owner's own saves, which no snapshot copies,
    # was changed or is gone: `manual_saves` names it)
    # | "already_restored" (another game is running and the journal already ends in `restored`: left as it is,
    # nothing recorded, held False). recover() adds "game_still_up" (left alone, nothing recorded) and
    # "error: <message>" (restore, or own_game_up, raised). The command line (game_qa/__main__.py) builds
    # Outcomes too: held "other_game_ran" and "unwatched_stretch" (recorded), and, with nothing recorded and
    # held False, "launch_in_flight" and "watch_still_recording" (its `recover`, which runs its own loop).
    reason: str
    # Files left as they were, bytes and all, that got the snapshot's modification time back (`_retime`).
    retimed: list[str] = field(default_factory=list)
    # The owner's own saves as `_manual_saves` found them: `changed`, `missing`, `new` (lists, each only when not
    # empty) and `unrecorded` (True: the manifest has no sizes and times to tell a changed save by). Empty when there
    # is nothing to say, and when the check was not made (another game running, `saves=False`).
    manual_saves: dict = field(default_factory=dict)
    # Folders in logs/ the snapshot did not name (`Snapshot.log_folders`, #1758): the run's, left where they are,
    # since the restore removes no folder. Empty when there are none, when logs/ was left alone, and for a snapshot
    # that named no folders (taken before they were recorded).
    left_behind: list[str] = field(default_factory=list)
    # Logs the snapshot could not read (`Snapshot.unread`), so has no copy of, that the run changed or removed: they
    # cannot be put back. Empty when there are none, and when logs/ was left alone.
    not_put_back: list[str] = field(default_factory=list)


# A file's size and mtime_ns as compare saw them, or None if it was absent.
_Signature = tuple[int, int] | None


# --- small helpers ---------------------------------------------------------------------------


def _matches(rel: str, patterns: Sequence[str]) -> bool:
    folder, _, name = rel.rpartition("/")
    for pattern in patterns:
        pattern_folder, _, name_pattern = pattern.rpartition("/")
        if folder == pattern_folder and fnmatch.fnmatchcase(name, name_pattern):
            return True
    return False


def _is_pushed_in(name: str) -> bool:
    """A name in SNAPSHOT_SET that the run could have added (and that restore may therefore remove)."""
    if not _matches(name, snapshot.SNAPSHOT_SET):
        return False
    folder, _, base = name.rpartition("/")
    return folder != "save games" or bool(_ROTATION_NAME.match(base))


def _is_owners_save(rel: str, taken: frozenset[str]) -> bool:
    """Whether `rel` may be one of the owner's own saves (`_manual_saves`): a `.v3` file (the ending in any case)
    directly in `save games/` that is not in the manifest's files (the set and a `--save`, which are compared by
    their hash and put back) and is not the harness's (`_HARNESS_SAVE_PREFIXES`). Restore's temps end in `.tmp`.

    `taken` is the files' names in str.lower(): the owner's drive matches names in any letter case, so a `--save`
    typed in other letters is the file the listing names. Not str.casefold(): NTFS compares names through its upcase
    table, one UTF-16 unit for one, so `straße_1900.v3` and `strasse_1900.v3`, or `ﬁnland` and `finland`, are two
    files there, which casefold() would make one."""
    folder, _, base = rel.rpartition("/")
    return (folder == snapshot.SAVE_FOLDER and base.lower().endswith(".v3") and rel.lower() not in taken
            and not base.startswith(_HARNESS_SAVE_PREFIXES))


def _manual_saves(snap: Snapshot, user_data: Path) -> dict:
    """How the owner's own saves (`_is_owners_save`) differ from what the snapshot listed, as `Outcome.manual_saves`.

    `changed`: listed then and there now, with another size or mtime_ns than `save_stats` recorded; `missing`:
    listed then, gone now. Both leave out the names SNAPSHOT_SET's patterns take (the autosaves, OneDrive's conflict
    copies of them among them), which the snapshot copied. `new`: not listed then, and not a name of the game's
    autosave rotation, which `restore` removes as pushed in; it is left where it is, since it may be the owner's,
    a save named like an autosave (`autosave_before_war.v3`) or a conflict copy made during the run included. Each
    is sorted and given only when not empty. With no `save_stats` (a manifest written before they were recorded,
    or one whose record does not read) nothing can be `changed`, and `unrecorded` is True; the names still tell
    `missing` and `new`.

    The folder is read with the lstat `take` used (`snapshot._scan_folder`), and the pair compared for equality only:
    both times are the drive's own stamps on the same file, read the same way, so no clock is read, and neither
    WSL's clock steps nor the whole seconds of a time set from WSL come in (nothing here sets a save's time). A
    save rewritten with the same size and the same time is not seen. Raises as `os.scandir` does, except for a
    missing folder, which reads as empty (every listed save then `missing`)."""
    taken = frozenset(name.lower() for name in snap.files)
    live = {rel: (st.st_size, st.st_mtime_ns)
            for rel, st in snapshot._scan_folder(user_data, snapshot.SAVE_FOLDER).items() if _is_owners_save(rel, taken)}
    listed = sorted(rel for rel in snap.listing
                    if _is_owners_save(rel, taken) and not _matches(rel, snapshot.SNAPSHOT_SET))
    stats = snap.save_stats
    found = {
        "changed": [rel for rel in listed if stats is not None and rel in live and live[rel] != stats.get(rel)],
        "missing": [rel for rel in listed if rel not in live],
        "new": sorted(rel for rel in live if rel not in snap.listing and not _is_pushed_in(rel)),
    }
    found = {key: names for key, names in found.items() if names}
    if stats is None:
        found["unrecorded"] = True
    return found


def _saves_hold(found: dict) -> list[str]:
    """The saves `manual_save_changed` holds for (changed and missing, sorted); none when the manifest recorded no
    sizes and times (`unrecorded`): a run from before #1725 gets a note, not a hold."""
    if found.get("unrecorded"):
        return []
    return sorted([*found.get("changed", []), *found.get("missing", [])])


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while chunk := handle.read(_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def _signature(path: Path, follow: bool = True) -> _Signature:
    try:
        st = os.stat(path) if follow else os.lstat(path)
    except (FileNotFoundError, NotADirectoryError):
        return None
    return (st.st_size, st.st_mtime_ns)


def _store_blob(backup_root: Path, sha256: str) -> Path:
    return backup_root / "store" / sha256[:2] / sha256


def _backup_root(snap: Snapshot) -> Path:
    return snap.dir.parent.parent  # <backup_root>/snapshots/<id>


def _live_names(user_data: Path) -> list[str]:
    """Everything that is not a folder directly in the folders the snapshot lists, as `take` scans them."""
    found = []
    for folder in snapshot.LISTED_FOLDERS:
        try:
            iterator = os.scandir(user_data / folder if folder else user_data)
        except (FileNotFoundError, NotADirectoryError):
            continue
        with iterator as entries:
            for entry in entries:
                try:
                    if not entry.is_dir(follow_symlinks=False):
                        found.append(f"{folder}/{entry.name}" if folder else entry.name)
                except FileNotFoundError:  # gone between the listing and the stat
                    continue
    return found


def _mtime(path: Path) -> float | None:
    """The file's modification time (a symlink's target's, or its own if the target is gone); None if absent."""
    try:
        return os.stat(path).st_mtime
    except FileNotFoundError:
        pass
    try:
        return os.lstat(path).st_mtime
    except FileNotFoundError:
        return None


def _parse_time(text) -> datetime | None:
    try:
        return datetime.strptime(text, _TIME_FORMAT).replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _reference_time(snap: Snapshot) -> datetime | None:
    """When the run ended, as far as the journal knows: game_exited, else the last heartbeat, else started.

    None if the journal has none of them. No other clock is borrowed: the time in the snapshot's id is the
    machine's, and the hold rule compares only the drive's times.
    """
    entries = snapshot.journal(snap)
    for kind in ("game_exited", "heartbeat", "started"):
        times = [t for t in (_parse_time(e.get("at")) for e in entries if e.get("event") == kind) if t]
        if times:
            return times[-1]
    return None


def _state(snap: Snapshot) -> str:
    """What the journal says about the run.

    "restored" or "held" (whichever it records last); "unfinished" (started, and neither); "idle" (no journal,
    or a zero-byte one: taken and never launched, nothing will ever restore it); "" for anything else, that is
    a journal with events but no start, or one that exists but yields no event (a write cut short). A snapshot
    in state "" is neither pruned nor recovered.
    """
    try:
        size = os.stat(snap.dir / snapshot.JOURNAL_NAME).st_size
    except FileNotFoundError:
        return "idle"
    if size == 0:
        return "idle"
    names = [entry.get("event") for entry in snapshot.journal(snap)]
    ended = [name for name in names if name in ("restored", "held")]
    if ended:
        return ended[-1]
    return "unfinished" if "started" in names else ""


# --- compare ---------------------------------------------------------------------------------


def _compare(snap: Snapshot, user_data: Path) -> tuple[Diff, dict[str, _Signature]]:
    """`compare`, plus what it saw of every file it may later replace or remove, for the last-moment check."""
    if not user_data.is_dir():
        raise FileNotFoundError(f"the user-data folder does not exist: {user_data}")
    seen: dict[str, _Signature] = {}
    changed, missing = [], []
    for rel, entry in sorted(snap.files.items()):
        path = user_data / rel
        try:
            st = os.stat(path)
        except (FileNotFoundError, NotADirectoryError):
            seen[rel] = None
            missing.append(rel)
            continue
        seen[rel] = (st.st_size, st.st_mtime_ns)
        if not stat.S_ISREG(st.st_mode) or _sha256(path) != entry.sha256:
            changed.append(rel)
    # A name in `listing` was there when the snapshot was taken, so it is not the run's, even if it is a
    # symlink or other thing that `files` does not hold. A leftover temp of ours is nobody's.
    new = [
        name
        for name in _live_names(user_data)
        if name not in snap.files and name not in snap.listing and not name.endswith(_TEMP_SUFFIX)
    ]
    added_in_set = sorted(name for name in new if _is_pushed_in(name))
    created = sorted(
        name for name in new if _matches(name, HARNESS_CREATED) and not _matches(name, HARNESS_KEPT)
    )
    for name in (*added_in_set, *created):
        seen[name] = _signature(user_data / name, follow=False)
    return Diff(changed, missing, added_in_set, created), seen


def compare(snap: Snapshot, user_data: Path) -> Diff:
    """How `user_data` differs from `snap`. Reads every manifest file to hash it; changes nothing.

    Raises FileNotFoundError if `user_data` is not a folder, so that a wrong path is never read as
    "everything was deleted". Subfolders are not looked at, as in `snapshot.take`. In `save games/` only
    the game's rotation names (`autosave.v3`, `autosave_2.v3`, `autosave_exit.v3`) can be `added_in_set`.
    """
    return _compare(snap, Path(user_data))[0]


# --- restore ---------------------------------------------------------------------------------


def _hold_reason(snap: Snapshot, user_data: Path, diff: Diff) -> tuple[str, list[str]]:
    """("", []) if the folder may be put back, else the reason and the files that were modified late.

    Judged are the changed, added and created files, except logs: a missing file has no time, and the game
    writes logs up to its last moment. With nothing to judge there is nothing to hold for, even without a
    reference time.
    """
    judged = sorted(
        name for name in {*diff.changed, *diff.added_in_set, *diff.created} if not name.startswith("logs/")
    )
    if not judged:
        return "", []
    reference = _reference_time(snap)
    if reference is None:
        return "no_reference_time", []
    limit = reference.timestamp() + SLACK_SECONDS
    late = []
    for rel in judged:
        modified = _mtime(user_data / rel)
        if modified is not None and modified > limit:
            late.append(rel)
    return ("modified_after_exit", late) if late else ("", [])


def _not_the_runs(snap: Snapshot, user_data: Path, diff: Diff) -> list[str]:
    """The autosaves, changed or pushed in, that no run of the harness wrote (see _EXIT_AUTOSAVE).

    A file whose bytes are one of the manifest's is the owner's own under another name (the game's rotation moves
    `autosave.v3` to `autosave_2.v3` and on) and is never one of these. Of the rest, after an unattended run from
    1836 (its `started` names a `-run_until` and no save to load): an autosave whose own `game_date` is readable and
    outside 1836.1.1 to that end, and an `autosave_exit.v3` that is not a plain-text save dated inside that span
    (a run's game writes plain text, `SAV0100`; the owner's autosaves are binary, `SAV0103`, though a game in
    debug mode writes text, as some of their manual saves are, and such an autosave from another PC passes only
    with a date inside the run's span). After any other run (a session, which
    loads a save of any date) a new or changed `autosave_exit.v3` is one of these: a session's game is ended by its
    process, and ending it by hand is not the way to stop one."""
    saves = sorted(name for name in {*diff.changed, *diff.added_in_set}
                   if name.rpartition("/")[0] == "save games" and _ROTATION_NAME.match(name.rpartition("/")[2]))
    if not saves:
        return []
    until = _run_until(snap)
    owners = {entry.sha256 for entry in snap.files.values()}
    out = []
    for rel in saves:
        try:
            if _sha256(user_data / rel) in owners:
                continue                        # the owner's own bytes, moved by the rotation
        except OSError:
            pass                                # unreadable: judged below as it is
        date = _save_game_date(user_data / rel) if until is not None else None
        in_run = date is not None and until is not None and _GAME_START <= date <= until
        if rel == _EXIT_AUTOSAVE:
            if not in_run:
                out.append(rel)
        elif date is not None and not in_run:
            out.append(rel)
    return out


def _run_until(snap: Snapshot) -> tuple[int, int, int] | None:
    starts = [e for e in snapshot.journal(snap) if e.get("event") == "started"]
    args = starts[-1].get("args") if starts else None
    if not isinstance(args, list) or any(str(a).lstrip("-/").lower().startswith(("loadsave", "continuelastsave"))
                                         for a in args):
        return None
    for arg in args:
        found = _RUN_UNTIL.fullmatch(str(arg))
        if found:
            return int(found.group(1)), int(found.group(2)), int(found.group(3))
    return None


def _save_game_date(path: Path) -> tuple[int, int, int] | None:
    """The `game_date` in a plain-text save's `meta_data` (near its start), or None: a binary save, or none read."""
    try:
        with open(path, "rb") as handle:
            head = handle.read(64 * 1024)
    except OSError:
        return None
    found = _SAVE_GAME_DATE.search(head)
    return (int(found.group(1)), int(found.group(2)), int(found.group(3))) if found else None


def _hold(snap: Snapshot, reason: str, now: datetime | None, saves: dict | None = None, **fields: list[str]) -> Outcome:
    """Record `held` with the reason, the non-empty `fields` and `saves` (as `manual_saves`), and return it."""
    fields = {name: value for name, value in fields.items() if value}
    entry = {**fields, "manual_saves": saves} if saves else fields
    snapshot.record(snap, "held", now=now, reason=reason, **entry)
    restored, removed, retimed = (list(fields.get(name, [])) for name in ("restored", "removed", "retimed"))
    return Outcome(restored, removed, True, reason, retimed, dict(saves or {}))


def _remove_stale_temps(user_data: Path) -> None:
    """Delete the temp files of a restore that was killed; they are this module's own."""
    for rel in _live_names(user_data):
        if rel.endswith(_TEMP_SUFFIX):
            with contextlib.suppress(FileNotFoundError):
                os.unlink(user_data / rel)


def _check_store(backup_root: Path, snap: Snapshot, names: Sequence[str]) -> None:
    """Raise unless the store holds every file `names` needs, at the right size."""
    for rel in names:
        entry = snap.files[rel]
        path = _store_blob(backup_root, entry.sha256)
        try:
            size = path.stat().st_size
        except FileNotFoundError as error:
            raise FileNotFoundError(f"the stored copy of {rel!r} is missing: {path}") from error
        if size != entry.size:
            raise OSError(f"the stored copy of {rel!r} has {size} bytes, not {entry.size}: {path}")


def _copy_logs_out(snap: Snapshot, user_data: Path, run_logs_dir: Path) -> None:
    """Copy every live `logs/*` file to `run_logs_dir`, which is made only if there is something to copy.

    A log that is already there is copied again, except when the live file is by now the snapshot's own
    version (a restore that ran before put the owner's log back): that copy is the run's and stays. One the
    snapshot could not read (`Snapshot.unread`) and that still cannot be read is the owner's, not the run's: skipped.
    """
    try:
        entries = sorted(os.scandir(user_data / "logs"), key=lambda entry: entry.name)
    except (FileNotFoundError, NotADirectoryError):
        return
    for entry in entries:
        if not entry.is_file() or entry.name.endswith(_TEMP_SUFFIX):
            continue
        target = run_logs_dir / entry.name
        if target.exists():
            owners = snap.files.get(f"logs/{entry.name}")
            if owners is not None and _sha256(Path(entry.path)) == owners.sha256:
                continue
        run_logs_dir.mkdir(parents=True, exist_ok=True)
        rel = f"logs/{entry.name}"
        try:
            shutil.copy2(entry.path, target)
        except OSError as error:
            if rel not in snap.unread or not snapshot.cannot_be_read(rel, error):
                raise
            with contextlib.suppress(FileNotFoundError):    # the copy it began
                os.unlink(target)


def _stage(source: Path, entry: Entry, target: Path) -> Path:
    """Copy a stored file to a temp name beside `target`, checked against its hash, with its recorded time."""
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(target.name + _TEMP_SUFFIX)
    digest = hashlib.sha256()
    try:
        with open(source, "rb") as reader, open(temp, "wb") as writer:
            while chunk := reader.read(_CHUNK):
                digest.update(chunk)
                writer.write(chunk)
            writer.flush()
            os.fsync(writer.fileno())
        if digest.hexdigest() != entry.sha256:
            raise OSError(f"the stored copy of {target.name!r} does not match its recorded hash: {source}")
        os.utime(temp, ns=(entry.mtime_ns, entry.mtime_ns))
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temp)
        raise
    return temp


def _put_back(
    backup_root: Path, snap: Snapshot, names: Sequence[str], user_data: Path, seen: dict[str, _Signature],
    removes: Sequence[str] = (),
) -> tuple[list[str], list[str], str | None]:
    """Put `names` back and remove `removes`; return the ones put back, the ones removed and, if it stopped early,
    the file that had changed.

    Stages every file first, so that a bad store file stops the restore before the folder is touched; then
    renames each over its target, so that an interrupted restore never leaves a half-written file, and then
    removes. The files outside `logs/` go first, put back and then removed, and the logs last (#1905): a log
    another program holds open (a crashed game's crash reporter) refuses its rename with PermissionError, and by
    then the owner's saves and settings are back. Just before each change the target is looked at again: if it is
    not as `compare` saw it, the restore stops.
    """
    staged: list[tuple[str, Path, Path]] = []
    done: list[str] = []
    removed: list[str] = []
    try:
        for rel in names:
            target = user_data / rel
            entry = snap.files[rel]
            staged.append((rel, _stage(_store_blob(backup_root, entry.sha256), entry, target), target))
        for logs in (False, True):
            for rel, temp, target in staged:
                if _in_logs(rel) is not logs:
                    continue
                if _signature(target) != seen[rel]:
                    return done, removed, rel
                os.replace(temp, target)
                done.append(rel)
            gone, changed = _remove([rel for rel in removes if _in_logs(rel) is logs], user_data, seen)
            removed += gone
            if changed is not None:
                return done, removed, changed
    finally:
        for _, temp, _ in staged:
            with contextlib.suppress(FileNotFoundError):
                os.unlink(temp)
    return done, removed, None


def _in_logs(rel: str) -> bool:
    return rel.startswith("logs/")


def _remove(names: Sequence[str], user_data: Path, seen: dict[str, _Signature]) -> tuple[list[str], str | None]:
    """Remove `names`; return the ones done and, if it stopped early, the file that had changed."""
    done: list[str] = []
    for rel in names:
        path = user_data / rel
        current = _signature(path, follow=False)
        if current is None:
            continue  # already gone
        if current != seen[rel]:
            return done, rel
        with contextlib.suppress(FileNotFoundError):
            os.unlink(path)
        done.append(rel)
    return done, None


def _retouched(snap: Snapshot, diff: Diff, seen: dict[str, _Signature], logs: bool) -> list[str]:
    """The manifest's files that the run wrote again with the same bytes: `compare` found their content the
    snapshot's, and their time is later than the manifest's but not later than the run's end by more than
    SLACK_SECONDS. A later time is someone else's, as in the hold rule, and without a recorded end none can be
    told from the run's, so then there are none. With `logs` False, `logs/` is left out."""
    reference = _reference_time(snap)
    if reference is None:
        return []
    limit_ns = int((reference.timestamp() + SLACK_SECONDS) * 1_000_000_000)
    differ = {*diff.changed, *diff.missing}
    names = []
    for rel, entry in sorted(snap.files.items()):
        signature = seen.get(rel)
        if rel in differ or signature is None or (not logs and rel.startswith("logs/")):
            continue
        size, mtime_ns = signature
        if size == entry.size and entry.mtime_ns < mtime_ns <= limit_ns:
            names.append(rel)
    return names


def _move_time_off(path: Path, entry: Entry, was_ns: int) -> bool:
    """Take the snapshot's time off `path` again: the present time, or failing that the time it had (`was_ns`).
    True only once the file has been looked at and does not carry the snapshot's time, or is gone."""
    for times in (None, (was_ns, was_ns)):
        try:
            if times is None:
                os.utime(path, follow_symlinks=False)
            else:
                os.utime(path, ns=times, follow_symlinks=False)
            if os.lstat(path).st_mtime_ns != entry.mtime_ns:
                return True
        except FileNotFoundError:
            return True
        except OSError:
            continue
    return False


def _retime(
    snap: Snapshot, names: Sequence[str], user_data: Path, seen: dict[str, _Signature]
) -> tuple[list[str], str | None]:
    """Give `names` (from `_retouched`) the modification times the snapshot recorded; return the ones done and,
    if it stopped early, the file whose time it could neither vouch for nor take back.

    No byte is written. Just before, each file is looked at again, itself and not what a link points to: one
    that is no longer a regular file of the size and time `compare` saw has been written since, and is left
    with the time it has. So is one whose time cannot be set: nothing has changed then, and the time is a
    courtesy.

    Once the snapshot's time is on a file, it stays only if the file is then read whole and hashes to the
    snapshot's bytes. `snapshot.take` trusts a stored file's size and time without reading it, so that pair
    over other bytes would later be taken for the snapshot's content and written over. In every other case
    (other bytes, written in the moment between the look and the time being set; a file that cannot be read
    back; an interrupt) the time is moved off again, to the present, or failing that to the one the file had,
    and the file is not listed. If that fails too and the file still carries the snapshot's time, the work
    stops there and the file is returned, for `restore` to hold the snapshot with. What this does not cover:
    a process killed between the time being set and the hash, and bytes written while the hash is read that
    leave the size and the time as they were.
    """
    done: list[str] = []
    for rel in names:
        path = user_data / rel
        entry = snap.files[rel]
        try:
            st = os.lstat(path)
            if not stat.S_ISREG(st.st_mode) or (st.st_size, st.st_mtime_ns) != seen[rel]:
                continue
            os.utime(path, ns=(st.st_atime_ns, entry.mtime_ns), follow_symlinks=False)
        except OSError:
            continue  # nothing was changed
        verified = False
        moved_off = True
        try:
            verified = _sha256(path) == entry.sha256
        except OSError:
            pass  # not read back: not vouched for
        finally:  # an interrupt too must not leave the snapshot's time on bytes nobody read
            if not verified:
                moved_off = _move_time_off(path, entry, st.st_mtime_ns)
        if verified:
            done.append(rel)
        elif not moved_off:
            return done, rel
    return done, None


def restore(
    snap: Snapshot,
    user_data: Path,
    other_game_running: bool,
    run_logs_dir: Path | None = None,
    now: datetime | None = None,
    logs: bool = True,
    saves: bool = True,
    before_changes: Callable[[], None] | None = None,
) -> Outcome:
    """Put `user_data` back as `snap` found it, or hold.

    A snapshot whose journal already ends in `restored` is left as it is while another game is running:
    `Outcome([], [], False, "already_restored")`, nothing recorded (it must not turn up as held).

    Holds, changing nothing, if another game is running (checked before any file is read) or a changed,
    added or created file, logs excepted, was modified more than SLACK_SECONDS after the run's end, or such a
    file exists and the journal gives no end at all (reasons `other_game_running`, `modified_after_exit`,
    `no_reference_time`), or an autosave no run of the harness writes is new or changed (`not_the_runs_save`,
    `_not_the_runs`). A hold records `held` with the reason, and the late or foreign files when there are some.

    Otherwise: clears the leftover temp files of a killed restore; copies the live `logs/*` to `run_logs_dir`
    (by default `<snapshot folder>/run_logs`); copies the changed and missing files back from the store with
    their recorded times; removes the files the run added or created (`logs/` last in both, so that a log another
    program holds open stops the restore with everything else back: `_put_back`); puts the recorded time back on the files
    the run wrote again with the same bytes (`_retouched`; listed as `retimed`, in the Outcome and, when there
    are some, in the journal entry); names the folders in logs/ the snapshot did not list, which it leaves where they
    are (`left_behind`, #1758: it removes no folder), and the logs it has no copy of that the run changed
    (`not_put_back`); records `restored` with the names.

    Just before each change the file is looked at again. If it is no longer as it was compared, the restore
    stops, records `held` with the reason `modified_during_restore` and the file, and returns what it had
    done so far; those files stay put back, since they are the owner's own bytes.

    Two holds come after everything is back. `retime_unverified` (`_retime`): a file was given the snapshot's time,
    could then not be read back to prove it still holds the snapshot's bytes, and would not take another time
    either. The entry names it. Its bytes may be someone's newer ones, which a later `restore` of this snapshot or
    of the next would take for the run's and write over, so the owner looks at it first. Then
    `manual_save_changed`: one of the owner's own saves (`_manual_saves`, read once, right after the comparison and
    before any change) was changed or is gone. No copy of it exists, so nothing can put it back, and holding before
    the rest would only leave the autosaves, the playset and the logs as the run left them as well; the entry names
    the saves (`files`) and the Outcome's `manual_saves` gives them. A later `restore` holds again for as long as
    the save differs. When `retime_unverified` holds, it is the reason given, and `manual_saves` still says what
    the saves did; every verdict after the comparison carries `manual_saves` (in the Outcome and the entry) when
    there is something in it, a new save or `unrecorded` alone included, which never hold.

    Raises, recording neither `restored` nor `held`, if the folder is missing or a stored file is missing,
    the wrong size or damaged. The store is checked before the first change. `now` stamps the journal entry.
    With `logs` False, `logs/` is left alone entirely: nothing is copied out, put back or removed there. With
    `saves` False the owner's own saves are not looked at (the self-test restores into an empty folder, and a run
    that never recorded a start launched nothing a session could have driven). `before_changes` is called once
    every hold before the changes has been decided and the store checked, right before the first change (the
    command line closes the run's crash reporter there, #1905): never for a run that holds before it changes
    anything, or one whose store is missing a file.
    """
    user_data = Path(user_data)
    if other_game_running:
        if _state(snap) == "restored":
            return Outcome([], [], False, "already_restored")  # finished: another game does not make it held
        return _hold(snap, "other_game_running", now)
    diff, seen = _compare(snap, user_data)
    found = _manual_saves(snap, user_data) if saves else {}     # before any change: a read that fails changes nothing
    if not logs:
        diff = Diff(*([n for n in part if not n.startswith("logs/")] for part in vars(diff).values()))
    reason, late = _hold_reason(snap, user_data, diff)
    if reason:
        return _hold(snap, reason, now, found, files=late)
    foreign = _not_the_runs(snap, user_data, diff)
    if foreign:
        return _hold(snap, "not_the_runs_save", now, found, files=foreign)

    _remove_stale_temps(user_data)
    to_restore = sorted([*diff.changed, *diff.missing])
    to_remove = sorted([*diff.added_in_set, *diff.created])
    backup_root = _backup_root(snap)
    _check_store(backup_root, snap, to_restore)
    if before_changes is not None:
        before_changes()
    if logs:
        _copy_logs_out(snap, user_data, Path(run_logs_dir) if run_logs_dir is not None else snap.dir / RUN_LOGS_NAME)
    restored, removed, changed_file = _put_back(backup_root, snap, to_restore, user_data, seen, to_remove)
    if changed_file is not None:
        return _hold(snap, "modified_during_restore", now, found, files=[changed_file], restored=restored,
                     removed=removed)
    retimed, unverified = _retime(snap, _retouched(snap, diff, seen, logs), user_data, seen)
    if unverified is not None:
        return _hold(snap, "retime_unverified", now, found, files=[unverified], restored=restored, removed=removed,
                     retimed=retimed)
    changed_saves = _saves_hold(found)
    if changed_saves:
        return _hold(snap, "manual_save_changed", now, found, files=changed_saves, restored=restored, removed=removed,
                     retimed=retimed)
    left = left_behind(snap, user_data) if logs else []
    lost = not_put_back(snap, user_data) if logs else []
    done = {"restored": restored, "removed": removed, **({"retimed": retimed} if retimed else {}),
            **({"manual_saves": found} if found else {}), **({"left_behind": left} if left else {}),
            **({"not_put_back": lost} if lost else {})}
    snapshot.record(snap, "restored", now=now, **done)
    return Outcome(restored, removed, False, "", retimed, found, left, lost)


def not_put_back(snap: Snapshot, user_data: Path) -> list[str]:
    """The logs `snap` could not read (`Snapshot.unread`) that have another size or time now, or are gone, sorted."""
    return sorted(rel for rel, was in snap.unread.items() if _signature(Path(user_data) / rel, follow=False) != was)


def left_behind(snap: Snapshot, user_data: Path) -> list[str]:
    """The folders directly in logs/ now that `snap` did not name (`Snapshot.log_folders`), sorted: what a console
    `logging.popstats` leaves (`logs/<id>/pop_stats.csv`, #1758). Nothing is removed: a folder is never the
    restore's to delete. Empty for a snapshot that named no folders (one taken before they were recorded)."""
    if snap.log_folders is None:
        return []
    try:
        return sorted(snapshot.scan_subfolders(Path(user_data)) - snap.log_folders)
    except OSError:     # a report only: a folder that cannot be listed never stops a restore that has put all back
        return []


# --- unfinished runs -------------------------------------------------------------------------


def unfinished(backup_root: Path) -> list[Snapshot]:
    """Snapshots whose run `started` and was neither `restored` nor `held`, oldest first."""
    return [snap for snap in snapshot.all_snapshots(backup_root) if _state(snap) == "unfinished"]


def held(backup_root: Path) -> list[Snapshot]:
    """Snapshots held for the owner (their journal's last verdict is `held`), oldest first."""
    return [snap for snap in snapshot.all_snapshots(backup_root) if _state(snap) == "held"]


def recover(
    backup_root: Path,
    user_data: Path,
    other_game_running: bool,
    own_game_up: Callable[[dict], bool],
) -> list[tuple[str, Outcome]]:
    """Run `restore` for each unfinished snapshot, newest first, like a stack.

    A later snapshot is taken over the leftovers of an earlier run, so its manifest holds them; unwinding
    newest first removes one layer at a time and ends in the oldest snapshot's files. Oldest first would end
    in the leftovers.

    `own_game_up` is asked about every unfinished snapshot first, with that snapshot's last `started` journal
    entry (the game's pid and creation time). If it says any run's game is still up, nothing is restored:
    every unfinished snapshot is reported with reason "game_still_up" and held False, and nothing is recorded.
    If it raises for a snapshot (a `started` entry it cannot read), nothing is restored either, since that
    run's game cannot be ruled out: the result is that snapshot alone, with reason "error: <message>".

    Then the snapshots are restored one by one, and the unwinding stops at the first that does not finish:
    - a hold: the snapshot is reported (held True, with its reason) and the older ones stay unfinished for a
      later call;
    - an error from `restore`: the snapshot is reported with held False and reason "error: <message>", its
      journal untouched, and the older ones stay unfinished.
    The results gathered before the stop are kept.
    """
    runs = []
    for snap in reversed(unfinished(backup_root)):
        started = [entry for entry in snapshot.journal(snap) if entry.get("event") == "started"][-1]
        try:
            up = own_game_up(started)
        except Exception as error:
            return [(snap.id, Outcome([], [], False, f"error: {error}"))]
        runs.append((snap, up))
    if any(up for _, up in runs):
        return [(snap.id, Outcome([], [], False, "game_still_up")) for snap, _ in runs]
    results = []
    for snap, _ in runs:
        try:
            outcome = restore(snap, user_data, other_game_running)
        except Exception as error:
            results.append((snap.id, Outcome([], [], False, f"error: {error}")))
            break
        results.append((snap.id, outcome))
        if outcome.held:
            break
    return results


# --- prune -----------------------------------------------------------------------------------


def _remove_snapshot(snap: Snapshot) -> None:
    # The manifest goes first: a folder without one no longer loads, so a removal cut short is still a removal.
    with contextlib.suppress(FileNotFoundError):
        os.unlink(snap.dir / snapshot.MANIFEST_NAME)
    shutil.rmtree(snap.dir, ignore_errors=True)


def _sweep_store(backup_root: Path) -> None:
    """Delete store files that no snapshot on disk names and that are older than SWEEP_MIN_AGE_SECONDS.

    Does nothing if what the snapshots name cannot be known.
    """
    named: set[str] = set()
    try:
        children = list(os.scandir(backup_root / "snapshots"))
    except (FileNotFoundError, NotADirectoryError):
        children = []
    for child in children:
        if not child.is_dir():
            continue
        try:
            snap = snapshot.load(Path(child.path))
        except FileNotFoundError:
            continue  # no manifest: a snapshot still being written, or one that never finished; it names nothing
        except (OSError, ValueError):
            return  # a manifest that will not load may name anything
        named.update(entry.sha256 for entry in snap.files.values())
    try:
        buckets = list(os.scandir(backup_root / "store"))
    except (FileNotFoundError, NotADirectoryError):
        return
    cutoff = time.time() - SWEEP_MIN_AGE_SECONDS
    for bucket in buckets:
        if not bucket.is_dir(follow_symlinks=False) or not _BUCKET_NAME.match(bucket.name):
            continue
        for blob in os.scandir(bucket.path):
            if not (_BLOB_NAME.match(blob.name) and blob.name[:2] == bucket.name and blob.name not in named):
                continue
            with contextlib.suppress(FileNotFoundError):
                if blob.is_file(follow_symlinks=False) and blob.stat(follow_symlinks=False).st_mtime < cutoff:
                    os.unlink(blob.path)


def prune(backup_root: Path, keep: int = 5, current: str | None = None) -> list[str]:
    """Remove the oldest finished snapshots beyond `keep`; return their ids, oldest first.

    Finished means the journal ends in `restored`, or is missing or empty (taken and never launched). `current`
    (the run's own snapshot, which the caller has just taken) takes one of the `keep` places whatever its
    journal says and is never removed; held and unfinished snapshots, and any whose journal exists but does not
    parse, are never removed and take no place. Then the store files that no remaining manifest names and
    that are older than SWEEP_MIN_AGE_SECONDS are deleted: a take being written by another session has stored
    its files but not yet named them.
    """
    backup_root = Path(backup_root)
    snaps = snapshot.all_snapshots(backup_root)
    finished = {snap.id for snap in snaps if _state(snap) in ("restored", "idle")}
    kept_places = [snap for snap in snaps if snap.id == current or snap.id in finished]
    removable = [snap for snap in kept_places if snap.id != current and snap.id in finished]
    victims = removable[: max(len(kept_places) - keep, 0)]
    for snap in victims:
        _remove_snapshot(snap)
    _sweep_store(backup_root)
    return [snap.id for snap in victims]
