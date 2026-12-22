#!/usr/bin/env python3
"""One-command log triage: snapshot the game's logs, then report what is new.

    python3 scripts/analysis/log_triage.py                 # snapshot + report
    python3 scripts/analysis/log_triage.py --out DIR       # ... into DIR
    python3 scripts/analysis/log_triage.py --snapshot DIR  # report on a snapshot
                                                           # taken earlier
    python3 scripts/analysis/log_triage.py --no-report     # snapshot only
    python3 scripts/analysis/log_triage.py --record-verdicts [--apply]
                                       # the harness's OK verdicts, into the
                                       # play-test lists' rows (#2732)

It needs neither the mod state server nor a quiet game. The logs rotate (six
generations a family, 524 KB each), so a flood or a relaunch takes lines away
while you read; the snapshot is the first step so that nothing found later can
vanish, and so that a registry edit can be checked by running the report again
on the same files.

What the report holds, and the triage step each part replaces:

  Launches        which launch each line belongs to, the game dates it covered,
                  and where each family's surviving lines begin (a launch whose
                  start has rotated out has lost its load-time errors).
  Registry        the registries' own warnings, and cpp anchors a patch moved.
  Untagged        every line no registry entry explains, over every generation
                  of debug.log, error.log, game.log and gui.log, grouped by the
                  exact message: the findings. Each has its launch, game date,
                  burst shape, whether a stack frame is a mod file, and for a
                  line with no frame what else was logged in the same seconds.
                  A `MOD GUI:` line marks a GUI data-context failure that a
                  source-only vanilla entry matches and the mod's own GUI
                  reaches, with the files that draw the key or read the type.
  Watch list      lines an entry tags and leaves visible, with its check.
  Hidden, mod     lines a vanilla entry hides although a mod file is in the
                  stack: a hidden mod error, or an entry needing review.
  Volume          what fills the logs, hidden or not.
  Self-checks     every TE_SELF_CHECK by name and verdict, a START that got no
                  verdict, a probe line the engine dropped, and the play-test
                  list that waits for each.
  Harness         the verdicts of the QA harness's sessions of the last week
                  (`--since`), read from their run folders, which keep the whole
                  of each session's debug.log after the game's own logs have
                  rotated it away: by check and save, and whether the play-test
                  list beside it records a dated verdict yet.
  Crashes         crash folders since the oldest launch in the logs, and the
                  dumps Windows wrote in that time (%LOCALAPPDATA%\\CrashDumps).
                  A crash folder with no exception.txt means the crash reporter
                  faulted too; Windows' dump of it is paired with the folder, and
                  the game's own fault is read from that dump's stack
                  (crash_stack_strings.nested_faults).

The same registries tag the lines as /logs does (game_log_reader), so
`?vanilla_bugs=hide&mod_noise=hide&mod_only=unknown&debug_log=hide` on the
server and this report agree on the current generation. The procedure around
it is the log-triage skill.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import datetime as dt
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO_ROOT)

import game_log_reader as glr  # noqa: E402

VANILLA_DOC = "docs/vanilla/vanilla_known_bugs.md"
MOD_NOISE_DOC = "docs/audits/mod_known_noise.md"
PLAYTEST_DIR = "docs/testing"
MANIFEST = "snapshot.json"

# The families worth copying, by exact name: the folder also holds other
# machines' `debug-<name>.log` files, which a `debug*.log` glob reads in.
ERROR_FAMILIES = ("debug", "error", "game", "gui")
CLOCK_FAMILIES = ("dedicated_server", "system", "custom_automated_stats")
LOG_NAME_RE = re.compile(
    r"(?P<family>" + "|".join(ERROR_FAMILIES + CLOCK_FAMILIES) + r")(?:\.(?P<gen>[1-9]))?\.log")

# game.log repeats error.log's script errors and adds these traces of its own.
GAME_LOG_TRACE_FILES = frozenset({"jomini_eventmanager.cpp", "journal_entry_manager.cpp"})
GAME_LOG_TRACE_SOURCES = frozenset({"diplomatic_action_type.cpp:105"})

START_DATE = "1836.1.1"
OCCASIONS_SHOWN = 3
TICK_RE = re.compile(r"Processing Tick: (\d+\.\d+\.\d+)")
PAUSE_RE = re.compile(r"Pause Toggled! Paused: (true|false)")
EXE_RE = re.compile(r"Exe Git Version: (\S+)")
INGAME_RE = re.compile(r"\[time-to-reach-ingame-idler\]:\[([0-9.]+)\]")
# debug.log's startup names each mod of the playset once it has matched its
# version against the game's (`dlc.cpp`): the launch's mod list.
PLAYSET_MOD_RE = re.compile(r"^Mod (.+?) \([^)]*\) version ")
# game.log's warning when a save is loaded without mods it was made with
# (`gamestate.cpp`), naming each as `• <name>!`. Such a launch's lines are the
# save's content failing to read, not findings (2026-11-19: 830 lines).
MISSING_MODS_RE = re.compile(r"loading a save file while missing mod")
MISSING_MOD_NAME_RE = re.compile(r"• ([^!\n]+)!")
# How soon after the exe starts a family's first line comes when nothing has
# rotated away (game.log's first lines wait for the events to load).
FIRST_LINE_WITHIN = {"debug": 5, "error": 5, "game": 60}
SELF_CHECK_RE = re.compile(r"TE_SELF_CHECK (\w+) (\w+)")
TRACE_RE = re.compile(r"\.(?:txt|gui):\d+: (TE_[A-Z_]+)")
LOST_PROBE_RE = re.compile(r"loc string '(TE_\w+(?: \w+){0,2})")
LOCATION_RE = re.compile(r"((?:common|events|gui|localization|gfx|map_data)/[A-Za-z0-9_./-]+\.[a-z]+):(\d+)")


class Line:
    """One log entry with where and when it was logged."""
    __slots__ = ("family", "file", "when", "entry")

    def __init__(self, family, file, when, entry):
        self.family, self.file, self.when, self.entry = family, file, when, entry


# ------------------------------------------------------------------ snapshot
def snapshot(logs_dir: str, out_dir: str, now: dt.datetime | None = None,
             dumps_dir: str | None = None) -> dict:
    """Copy every generation of the triage families from `logs_dir` to
    `out_dir`, mtimes kept (the report dates each line from them), and write
    the manifest. Returns the manifest. `dumps_dir` is where Windows keeps its
    own crash dumps (default: windows_dumps_dir(logs_dir)); they are listed,
    not copied, since each is tens of MB."""
    now = now or dt.datetime.now()
    os.makedirs(out_dir, exist_ok=True)
    copied, unreadable, newest = [], [], 0.0
    for name in sorted(os.listdir(logs_dir)):
        if not LOG_NAME_RE.fullmatch(name):
            continue
        src = os.path.join(logs_dir, name)
        try:
            if os.path.getsize(src) == 0:
                continue
            shutil.copy2(src, os.path.join(out_dir, name))
        except OSError as exc:  # a OneDrive placeholder never downloaded
            unreadable.append(f"{name}: {exc.strerror or exc}")
            continue
        copied.append(name)
        newest = max(newest, os.path.getmtime(src))
    manifest = {
        "taken_at": now.isoformat(timespec="seconds"),
        "logs_dir": logs_dir,
        "files": copied,
        "unreadable": unreadable,
        # A log written within a minute of the snapshot means the game was
        # probably still running. Not the reverse: a paused game writes
        # nothing, and only the process list says it has quit.
        "game_running": bool(newest) and (now.timestamp() - newest) < 60,
        "crashes": list_crashes(os.path.join(os.path.dirname(os.path.normpath(logs_dir)), "crashes")),
        "windows_dumps": list_windows_dumps(dumps_dir if dumps_dir is not None else windows_dumps_dir(logs_dir)),
    }
    with open(os.path.join(out_dir, MANIFEST), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1)
    return manifest


def list_crashes(crashes_dir: str) -> list[dict]:
    """[{name, mtime, address}] for each crash folder, newest first. The
    address is the fault site; across launches only its low 16 bits compare."""
    out = []
    try:
        names = sorted(os.listdir(crashes_dir))
    except OSError:
        return out
    for name in names:
        folder = os.path.join(crashes_dir, name)
        if not os.path.isdir(folder):
            continue
        address = None
        try:
            with open(os.path.join(folder, "exception.txt"), encoding="utf-8", errors="replace") as fh:
                m = re.search(r"at address (0x[0-9A-Fa-f]+)", fh.read())
                address = m.group(1) if m else None
        except OSError:
            pass
        out.append({"name": name, "mtime": os.path.getmtime(folder), "address": address})
    return sorted(out, key=lambda c: -c["mtime"])


def windows_dumps_dir(logs_dir: str) -> str | None:
    """`<user>/AppData/Local/CrashDumps` for a logs folder under a Windows user
    (`/mnt/c/Users/<name>/...`), where Windows Error Reporting writes a dump of
    a process that crashed with no handler left: the game's, when its own crash
    reporter faults too. None elsewhere."""
    m = re.match(r"^(.*?/Users/[^/]+)/", logs_dir.replace("\\", "/"))
    return os.path.join(m.group(1), "AppData", "Local", "CrashDumps") if m else None


def list_windows_dumps(dumps_dir: str | None) -> list[dict]:
    """[{name, path, mtime}] for each victoria3.exe dump Windows kept, newest first."""
    out = []
    try:
        names = sorted(os.listdir(dumps_dir)) if dumps_dir else []
    except OSError:
        return out
    for name in names:
        if re.fullmatch(r"victoria3\.exe\.\d+\.dmp", name, re.I):
            path = os.path.join(dumps_dir, name)
            out.append({"name": name, "path": path, "mtime": os.path.getmtime(path)})
    return sorted(out, key=lambda d: -d["mtime"])


# A crash folder and Windows' dump of the same crash are written within this
# many seconds of each other.
DUMP_PAIRING_SECONDS = 120


def describe_windows_dump(path: str) -> list[str]:
    """What a Windows dump says: its exception and, when a handler (the crash
    reporter) faulted while handling an earlier one, the game's own fault from
    the stack. Lines, indented for the Crashes section."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import crash_stack_strings as css
    try:
        dump = css.Minidump(path)
        code, addr, _rsp = dump.exception()
        where = dump.module_at(addr)
        _regs, touched = dump.registers()
        own = css.describe_fault({"code": code, "name": css.EXCEPTIONS.get(code, hex(code)),
                                  "module": where[1] if where else "?", "offset": addr - where[0] if where else addr,
                                  "touched": touched if code == 0xC0000005 else None})
        earlier = css.nested_faults(dump)
    except (OSError, SystemExit, struct.error, IndexError, KeyError) as exc:
        return [f"     the dump could not be read: {exc}"]
    lines = [f"     its exception: {own}"]
    if earlier:
        lines.append(f"     the game's own fault, earlier on the same stack: {css.describe_fault(earlier[0])}. "
                     "The exception above came while it was being handled (the crash reporter's own)")
    lines.append(f"     copy it before Windows deletes it, then: scripts/analysis/crash_stack_strings.py {path} "
                 "--min 1 --all --exe <a copy of victoria3.exe>")
    return lines


# ------------------------------------------------------------------- reading
def stamp(entries: list, mtime: float) -> list:
    """A datetime for each entry of one file. The log prints only a time of
    day, so dates are worked back from the file's mtime, which is when its
    last line was written; a time that jumps forward on the way back is a
    midnight."""
    out = [None] * len(entries)
    written = dt.datetime.fromtimestamp(mtime)
    day, later = written.date(), None
    for i in range(len(entries) - 1, -1, -1):
        t = entries[i].time
        if not t:
            continue
        tod = dt.time.fromisoformat(t)
        when = dt.datetime.combine(day, tod)
        if later is None:
            if when > written + dt.timedelta(minutes=10):
                day -= dt.timedelta(days=1)
        elif when > later + dt.timedelta(hours=12):
            day -= dt.timedelta(days=1)
        when = dt.datetime.combine(day, tod)
        out[i] = later = when
    last = None
    for i, when in enumerate(out):  # an untimed line takes the time before it
        if when is None:
            out[i] = last
        else:
            last = when
    return out


def cut_off_line(path: str) -> str | None:
    """The file's last line when the file does not end at a line break, else
    None. The engine writes a log out a buffer at a time, so a log that is
    still growing can stop in the middle of a line (gui.log, written out when
    the game quits, sits at one 4,096-byte buffer until then), and a crash
    leaves the last line wherever it got to."""
    try:
        with open(path, "rb") as fh:
            size = fh.seek(0, os.SEEK_END)
            fh.seek(max(0, size - 4096))
            tail = fh.read()
    except OSError:
        return None
    if not tail or tail.endswith((b"\n", b"\r")):  # "\r": whole, its "\n" is in the next buffer
        return None
    return tail.rsplit(b"\n", 1)[-1].decode("utf-8", errors="replace").rstrip("\r")


def read_snapshot(snap_dir: str, cut: dict | None = None) -> dict:
    """{family: [Line]} in the order logged, oldest generation first. A file
    that stops in the middle of a line has its last entry left out, since
    half a message matches no registry entry and reads as a new finding;
    `cut[file]` gets the line as far as it was written."""
    families: dict[str, list[Line]] = collections.defaultdict(list)
    names = [n for n in os.listdir(snap_dir) if LOG_NAME_RE.fullmatch(n)]

    def age(name):
        m = LOG_NAME_RE.fullmatch(name)
        return (m.group("family"), -int(m.group("gen") or 0))

    for name in sorted(names, key=age):
        path = os.path.join(snap_dir, name)
        family = LOG_NAME_RE.fullmatch(name).group("family")
        entries = glr.parse_log(path)
        unfinished = cut_off_line(path)
        if unfinished is not None and entries:
            entries = entries[:-1]  # a copy: parse_log caches the list
            if cut is not None:
                cut[name] = unfinished
        for e in entries:
            e.vanilla_bug_ref = None  # parse_log caches; tag afresh each run
        for entry, when in zip(entries, stamp(entries, os.path.getmtime(path))):
            families[family].append(Line(family, name, when, entry))
    return families


class Registries:
    """Both known-noise registries, the GUI-injected scope names and what the
    mod's own GUI reaches, loaded from `docs_root` (a checkout), tagging as
    /logs tags. `vanilla_game` is the install's `game` folder: without it no
    mod `.gui` file can be told from an override of vanilla's, so the mod GUI
    untagging is limited to the mod's own loc keys and `warnings` says so."""

    def __init__(self, docs_root: str, mod_root: str, vanilla_game: str | None = None):
        self.mod_root = mod_root
        self.refs, self.vb, self.vs, w1 = glr.load_vanilla_bug_registry(os.path.join(docs_root, VANILLA_DOC))
        mod_refs, self.mb, self.ms, w2 = glr.load_mod_noise_registry(os.path.join(docs_root, MOD_NOISE_DOC))
        self.refs = list(self.refs) + list(mod_refs)
        self.warnings = list(w1) + list(w2)
        self.gui_scopes = glr.gui_injected_scope_names(
            [os.path.join(mod_root, "gui"), os.path.join(mod_root, "localization", "english")])
        self.mod_gui = glr.mod_gui_references(mod_root, glr.vanilla_gui_file_names(
            os.path.dirname(os.path.normpath(vanilla_game)) if vanilla_game else None))
        self.warnings += self.mod_gui.warnings
        self.by_title = {r.title: r for r in self.refs}

    def tag(self, entries: list) -> None:
        glr.tag_vanilla_bugs(entries, self.vb, self.vs, mod_root=self.mod_root)
        glr.tag_vanilla_bugs(entries, self.mb, self.ms, mod_root=self.mod_root)
        glr.tag_gui_injected_scopes(entries, self.gui_scopes)
        glr.untag_mod_gui_fetches(entries, self.mod_gui, (self.vs, self.ms), mod_root=self.mod_root)


# ------------------------------------------------------------------ launches
class Clock:
    """Wall-clock time to launch, game date and pause state."""

    def __init__(self, families: dict):
        self.launches: list[dict] = []
        for line in families.get("system", []):
            m = EXE_RE.search(line.entry.message)
            if m and line.when:
                self.launches.append({"start": line.when, "exe": m.group(1)})
        self.launches.sort(key=lambda l: l["start"])
        self.starts = [l["start"] for l in self.launches]
        self.ticks: list[tuple] = []   # (when, "Y.M.D")
        self.pauses: list[tuple] = []  # (when, paused)
        for line in families.get("dedicated_server", []):
            if not line.when:
                continue
            m = TICK_RE.search(line.entry.message)
            if m:
                self.ticks.append((line.when, m.group(1)))
                continue
            m = PAUSE_RE.search(line.entry.message)
            if m:
                self.pauses.append((line.when, m.group(1) == "true"))
        self.tick_times = [t[0] for t in self.ticks]
        self.pause_times = [p[0] for p in self.pauses]
        for line in families.get("custom_automated_stats", []):
            m = INGAME_RE.search(line.entry.message)
            launch = self.launch_of(line.when)
            if m and launch is not None:
                self.launches[launch]["in_game"] = line.when

    def launch_of(self, when) -> int | None:
        """Index into `launches`, or None for a line older than every launch
        whose start is known."""
        if when is None or not self.starts:
            return None
        i = bisect.bisect_right(self.starts, when) - 1
        return i if i >= 0 else None

    def game_date(self, when) -> str | None:
        """The last tick at or before `when`, within the same launch."""
        if when is None or not self.ticks:
            return None
        i = bisect.bisect_right(self.tick_times, when) - 1
        if i < 0 or self.launch_of(self.tick_times[i]) != self.launch_of(when):
            return None
        return self.ticks[i][1]

    def paused(self, when) -> bool | None:
        """Whether the game was paused at `when`; None when no pause toggle
        of that launch precedes it."""
        if when is None or not self.pauses:
            return None
        i = bisect.bisect_right(self.pause_times, when) - 1
        if i < 0 or self.launch_of(self.pause_times[i]) != self.launch_of(when):
            return None
        return self.pauses[i][1]


def commits_since(when: dt.datetime, ref: str | None) -> int | None:
    if not ref:
        return None
    try:
        out = subprocess.run(
            ["git", "-C", REPO_ROOT, "rev-list", "--count", f"--since={when.isoformat()}", ref],
            capture_output=True, text=True, timeout=20, check=True).stdout
        return int(out.strip())
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def launch_rows(families: dict, clock: Clock, git_ref: str | None) -> list[str]:
    rows = []
    if not clock.launches:
        return ["  no system.log in the snapshot, so launches are not told apart"]
    for i, launch in enumerate(clock.launches):
        start = launch["start"]
        ticks = [d for when, d in clock.ticks if clock.launch_of(when) == i]
        if ticks:
            game = ("new game " if ticks[0] == START_DATE else "loaded a save, ") + f"{ticks[0]} to {ticks[-1]}"
        else:
            game = "no game dates kept (the ticks rotated out, or it never left the menu)"
        # debug.log names every mod; error.log only one whose version mismatches.
        mods = sorted({m.group(1) for line in families.get("debug", [])
                       if clock.launch_of(line.when) == i
                       for m in [PLAYSET_MOD_RE.search(line.entry.message)] if m})
        covers = []
        for family, within in FIRST_LINE_WITHIN.items():
            first = next((line.when for line in families.get(family, [])
                          if line.when and clock.launch_of(line.when) == i), None)
            if first is None:
                covers.append(f"{family}.log nothing")
            elif (first - start).total_seconds() <= within:
                covers.append(f"{family}.log whole")
            else:
                covers.append(f"{family}.log from {first:%H:%M:%S}")
        if not ticks and all(c.endswith(" nothing") for c in covers):
            rows.append(f"  #{i + 1} {start:%Y-%m-%d %H:%M:%S}  {launch['exe']}  nothing of it is left in the logs")
            continue
        behind = commits_since(start, git_ref)
        rows.append(f"  #{i + 1} {start:%Y-%m-%d %H:%M:%S}  {launch['exe']}  {game}"
                    + (f"  ({behind} commits on {git_ref} since)" if behind else ""))
        rows.append("     kept: " + ", ".join(covers) + "; playset: "
                    + (", ".join(mods) if mods else "rotated out (debug.log's first second names it)"))
        warned = [line.entry.message for family in ("game", "error") for line in families.get(family, [])
                  if clock.launch_of(line.when) == i and MISSING_MODS_RE.search(line.entry.message)]
        if warned:
            missing = list(dict.fromkeys(n.strip() for m in warned for n in MISSING_MOD_NAME_RE.findall(m)))
            rows.append("     LOADED A SAVE WITH MODS MISSING" + (f" ({', '.join(missing)})" if missing else "")
                        + ": its lines are the save's content failing to read without them, not findings")
    rows.append("  A family not kept whole has lost that launch's load-time errors: only a fresh "
                "launch shows them.")
    if any(commits_since(l["start"], git_ref) for l in clock.launches[-1:]):
        rows.append(f"  {git_ref} has moved since the last launch: check each finding's files "
                    "against it, and against open PRs, before fixing.")
    return rows


# ------------------------------------------------------------------ findings
def kernel(message: str) -> str:
    lines = [ln.strip() for ln in message.split("\n") if ln.strip()]
    return next((ln[7:] for ln in lines if ln.startswith("Error: ")), lines[0] if lines else "")


def split_location(message: str) -> tuple[str, str | None, str | None]:
    """(the message with its first script location's line number taken out,
    that location's path, its line). Two lines of one file with the same
    message then group together, and both line numbers are kept."""
    m = LOCATION_RE.search(message)
    if not m:
        return message, None, None
    return message[:m.start(2)] + "N" + message[m.end(2):], m.group(1), m.group(2)


def is_trace(line: Line) -> bool:
    e = line.entry
    return line.family == "game" and (
        e.source_file in GAME_LOG_TRACE_FILES or e.source in GAME_LOG_TRACE_SOURCES)


def error_lines(families: dict, registries: Registries) -> list[Line]:
    """The lines triage judges: every timed line of the error families that is
    not script `debug_log` output, a third-party mod's, or one of game.log's
    traces, each tagged. A game.log or gui.log line that error.log also holds
    is dropped (same second, source and message), so what stays of those two
    families is what error.log has rotated away or never had."""
    kept: list[Line] = []
    in_error = collections.Counter()
    for family in ERROR_FAMILIES:
        lines = families.get(family, [])
        registries.tag([line.entry for line in lines])
        for line in lines:
            e = line.entry
            if not e.time or e.category == "debug_log" or is_trace(line):
                continue
            names = {os.path.basename(p) for p in e.files}
            if names and names <= glr.EXTERNAL_MOD_SOURCE_FILES:
                continue
            key = (e.time, e.source, e.message)
            if family == "error":
                in_error[key] += 1
            elif family in ("game", "gui") and in_error[key] > 0:
                in_error[key] -= 1
                continue
            kept.append(line)
    return kept


def where_of(files: list, mod_root: str, vanilla_game: str | None) -> str:
    if not files:
        return "no file named"
    if any(os.path.isfile(os.path.join(mod_root, f.lstrip("/"))) for f in files):
        return "MOD FILE in the stack"
    if vanilla_game and os.path.isdir(vanilla_game):
        if any(os.path.isfile(os.path.join(vanilla_game, f.lstrip("/"))) for f in files):
            return "vanilla files only"
        return "in neither the mod nor vanilla (a third-party mod?)"
    return "no mod file in the stack"


class Finding:
    def __init__(self, source, text, path):
        self.source, self.text, self.path = source, text, path
        self.sites = collections.Counter()      # script line -> count
        self.per_family = collections.Counter()
        self.times: list = []
        self.files: list = []
        self.ref = None
        self.mod_gui = None  # the entry's mod_gui_context (glr.untag_mod_gui_fetches)

    def add(self, line: Line, site: str | None) -> None:
        self.per_family[line.family] += 1
        if site:
            self.sites[site] += 1
        if line.when:
            self.times.append(line.when)
        self.files = self.files or line.entry.files
        self.ref = self.ref or line.entry.vanilla_bug_ref
        self.mod_gui = self.mod_gui or line.entry.mod_gui_context

    @property
    def count(self) -> int:
        return sum(self.per_family.values())


def group(lines: list[Line]) -> list[Finding]:
    found: dict = {}
    for line in lines:
        text, path, site = split_location(line.entry.message)
        key = (line.entry.source, text)
        if key not in found:
            found[key] = Finding(line.entry.source, text, path)
        found[key].add(line, site)
    return list(found.values())


def occasions(times: list, gap: float = 60.0) -> list[list]:
    """`times` split wherever more than `gap` seconds pass without a line."""
    out: list[list] = []
    for t in sorted(times):
        if out and (t - out[-1][-1]).total_seconds() <= gap:
            out[-1].append(t)
        else:
            out.append([t])
    return out


def neighbours(finding: Finding, first: dt.datetime, lines_by_second: dict, limit: int = 4) -> list[str]:
    """For a line that names no file: what else was logged within a second
    of `first`, script traces first. A frameless assert is often explained by
    the script error or the trace line beside it."""
    first = first.replace(microsecond=0)
    seen, out = set(), []
    for offset in (0, -1, 1):
        for line in lines_by_second.get(first + dt.timedelta(seconds=offset), []):
            text = kernel(line.entry.message)
            if line.entry.source == finding.source and split_location(line.entry.message)[0] == finding.text:
                continue
            if text in seen:
                continue
            seen.add(text)
            trace = line.entry.category == "debug_log" and "TE_" in text
            out.append((0 if trace else 1 if line.entry.files else 2,
                        f"{line.when:%H:%M:%S} {line.file}: {text[:200]}"))
    return [text for _rank, text in sorted(out)[:limit]]


def mod_gui_note(context: dict) -> str:
    """Why a GUI data-context failure is listed although a vanilla entry
    matches it: the mod files that draw the key, read the data type or write
    the expression."""
    files = ", ".join(context["files"])
    more = context["file_count"] - len(context["files"])
    files += f" and {more} more" if more > 0 else ""
    if "type" in context:
        what = f"data type '{context['type']}' is read by {files}"
    elif "expression" in context:
        what = f"expression '{context['expression']}' is written in {files}"
    elif context["files"][0].endswith(".gui"):
        what = f"loc key '{context['key']}' is drawn by {files}"
    else:  # a key only the mod's loc defines, which no .gui names
        what = f"loc key '{context['key']}' is the mod's own ({files}); no .gui names it"
    return f"MOD GUI: {what}; otherwise hidden by '{context['untagged_from']}'"


def describe(finding: Finding, clock: Clock, mod_root: str, vanilla_game: str | None,
             lines_by_second: dict, full: bool) -> list[str]:
    times = sorted(finding.times)
    counts = ", ".join(f"{fam} {n}" for fam, n in sorted(finding.per_family.items()))
    head = f"{finding.count} lines ({counts}); {where_of(finding.files, mod_root, vanilla_game)}"
    when = ""
    if times:
        first, last = times[0], times[-1]
        launches = sorted({clock.launch_of(t) for t in times} - {None})
        when = ("launch " + ", ".join(f"#{n + 1}" for n in launches) + "; ") if launches else ""
        stamp_format = "%H:%M:%S" if first.date() == last.date() else "%m-%d %H:%M:%S"
        when += f"{first:{stamp_format}}"
        if last != first:
            when += f" to {last:{stamp_format}}"
        d0, d1 = clock.game_date(first), clock.game_date(last)
        if d0:
            when += f"; game date {d0}" + (f" to {d1}" if d1 and d1 != d0 else "")
        span = (last - first).total_seconds()
        if finding.count >= 20 and span <= 120:
            when += f"; a burst, {finding.count / max(span, 1):.0f} lines a second"
        paused = [clock.paused(t) for t in times]
        known = [p for p in paused if p is not None]
        if known and sum(known) * 2 > len(known):
            when += f"; {sum(known)} of {len(known)} while paused (a tooltip or panel, not the simulation)"
    out = [head, f"  {when}" if when else "", f"  [{finding.source}]"]
    body = finding.text.split("\n")
    out += ["  " + ln for ln in (body if full else body[:8])]
    if finding.mod_gui:
        out.append("  " + mod_gui_note(finding.mod_gui))
    if finding.sites:
        sites = ", ".join(f"{s}" + (f" x{n}" if n > 1 else "")
                          for s, n in sorted(finding.sites.items(), key=lambda kv: int(kv[0])))
        out.append(f"  lines of {finding.path}: {sites}")
    if not finding.files:
        each = occasions(times)
        for occasion in each[:OCCASIONS_SHOWN]:
            if len(each) > 1:
                date = clock.game_date(occasion[0])
                out.append(f"  occasion {occasion[0]:%m-%d %H:%M:%S}, {len(occasion)} lines"
                           + (f", game date {date}" if date else ""))
            out += [f"    near: {text}" for text in neighbours(finding, occasion[0], lines_by_second)]
        if len(each) > OCCASIONS_SHOWN:
            out.append(f"  and {len(each) - OCCASIONS_SHOWN} more occasions")
    return [ln for ln in out if ln]


# --------------------------------------------------------------- registry
def drift(lines: list[Line], registries: Registries) -> list[str]:
    """Untagged lines at a cpp line no entry names, whose message holds the
    signature of an entry anchored on another line of the same cpp file: the
    engine moved the line (a patch), so the entry needs the new anchor. A
    different message from the same file is not drift and is not listed."""
    by_file = collections.defaultdict(list)
    for ref in registries.refs:
        for anchor in ref.source_anchors:
            by_file[anchor.split(":")[0]].append((anchor, ref))
    registered = {anchor for refs in by_file.values() for anchor, _ in refs}
    hits = collections.Counter()
    for line in lines:
        e = line.entry
        if e.vanilla_bug_ref is not None or e.source in registered or e.source_file not in by_file:
            continue
        message = glr._normalize_for_signature_match(e.message)
        for anchor, ref in by_file[e.source_file]:
            if ref.signatures and any(
                    glr._normalize_for_signature_match(s) in message for s in ref.signatures):
                hits[(e.source, ref.title)] += 1
                break
    return [f"  DRIFT {source}: {n} lines carry the signature of '{title}'; add `- source: `{source}`` to it"
            for (source, title), n in sorted(hits.items())]


def hidden_with_mod_frame(lines: list[Line], registries: Registries) -> list[str]:
    has_mod_frame = glr.mod_frame_test(registries.mod_root)
    per = collections.defaultdict(collections.Counter)
    for line in lines:
        ref = line.entry.vanilla_bug_ref
        if ref is None or ref.get("kind") not in glr.VANILLA_KINDS:
            continue
        mod_files = [f for f in line.entry.files if has_mod_frame([f])]
        if mod_files:
            per[ref["title"]][(kernel(line.entry.message)[:140], ", ".join(mod_files[:3]))] += 1
    out = []
    for title, kernels in sorted(per.items(), key=lambda kv: -sum(kv[1].values())):
        ref = registries.by_title.get(title)
        cleared = [note for note in (ref.reviewed if ref is not None else [])
                   if note.lower().startswith((glr.MOD_FRAME_REVIEWED, glr.MOD_ANCHOR_REVIEWED))]
        if cleared:
            out.append(f"  {sum(kernels.values())} lines: {title} (reviewed: {cleared[0][:110]})")
            continue
        out.append(f"  {sum(kernels.values())} lines: {title}  <-- NOT REVIEWED")
        for (text, mods), n in kernels.most_common(3):
            out.append(f"      {n:5d} {text}")
            out.append(f"            via {mods}")
    return out


def volume(lines: list[Line], limit: int = 8) -> list[str]:
    per = collections.Counter()
    for line in lines:
        ref = line.entry.vanilla_bug_ref
        per[(ref["kind"], ref["title"]) if ref else ("untagged", kernel(line.entry.message)[:90])] += 1
    total = sum(per.values()) or 1
    return [f"  {n:6d} {100 * n / total:3.0f}%  [{kind}] {title[:110]}"
            for (kind, title), n in per.most_common(limit)]


# ------------------------------------------------------------ self-checks
def playtest_lists(docs_root: str) -> dict:
    """{file name: text} of the play-test lists."""
    out = {}
    folder = os.path.join(docs_root, PLAYTEST_DIR)
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return out
    for name in names:
        if name.endswith(".md"):
            try:
                with open(os.path.join(folder, name), encoding="utf-8") as fh:
                    out[name] = fh.read()
            except OSError:
                continue
    return out


def self_checks(families: dict, clock: Clock, docs_root: str) -> list[str]:
    checks: dict = collections.OrderedDict()
    traces = collections.Counter()
    for line in families.get("debug", []):
        e = line.entry
        if e.category != "debug_log":
            continue
        m = SELF_CHECK_RE.search(e.message)
        if m:
            key = (clock.launch_of(line.when), m.group(2))
            rec = checks.setdefault(key, {"status": collections.Counter(), "first": {}})
            rec["status"][m.group(1)] += 1
            rec["first"].setdefault(m.group(1), line)
            continue
        m = TRACE_RE.search(e.message)
        if m:
            traces[m.group(1)] += 1
    lists = playtest_lists(docs_root)
    out = []
    for (launch, name), rec in checks.items():
        status = rec["status"]
        verdict = ", ".join(f"{s} x{n}" if n > 1 else s for s, n in sorted(status.items()))
        flag = ""
        if status.get("BROKEN"):
            flag = "  <-- BROKEN"
        elif status.get("START") and not (status.get("OK") or status.get("BROKEN") or status.get("NO_VERDICT")):
            flag = "  <-- START with no verdict: a dead path until the save says otherwise"
        homes = [doc for doc, text in lists.items() if name in text]
        first = rec["first"].get("BROKEN") or rec["first"].get("OK") or next(iter(rec["first"].values()))
        out.append(f"  {name}: {verdict}{flag}")
        out.append(f"      {'launch #%d, ' % (launch + 1) if launch is not None else ''}"
                   f"{first.when:%H:%M:%S}"
                   + (f", game date {clock.game_date(first.when)}" if clock.game_date(first.when) else "")
                   + ("; listed in " + ", ".join(f"{PLAYTEST_DIR}/{h}" for h in homes) if homes
                      else "; in no play-test list"))
        text = first.entry.message
        out.append("      " + text[text.find("TE_SELF_CHECK"):][:400])
    lost = collections.Counter()
    for family in ERROR_FAMILIES:
        for line in families.get(family, []):
            m = LOST_PROBE_RE.search(line.entry.message)
            if m:
                lost[m.group(1)] += 1
    for name, n in sorted(lost.items()):
        out.append(f"  LOST {name}: {n} lines the engine could not render (a bad accessor in the "
                   "debug_log string); fix it and re-arm the check")
    if traces:
        out.append("  other trace lines: " + ", ".join(f"{k} {n}" for k, n in traces.most_common(12)))
    return out


# ------------------------------------------------------- harness sessions
# The QA harness copies each session's debug.log to `<backup root>/runs/<UTC stamp>/` and writes the run's
# verdicts into that folder's summary.md (game_qa/selfchecks.py, game_qa/report.py). The game's own logs keep six
# generations, which a long session rotates within the hour, so a verdict logged in a harness session reaches a
# triage only from there (#2091: two conscript-refresh checks, a BROKEN among them, waited five days for a grep).
HARNESS_DAYS = 7
_VERDICT_RANK = {"BROKEN": 0, "START": 1, "NO_VERDICT": 2}
_RUN_FOLDER_RE = re.compile(r"(\d{8})T\d{6}Z(?:-\d+)?")
_SUMMARY_HEADING = "## Self-checks"
_SUMMARY_TABLE_HEAD = "| Check | Verdict | From | Line |"
# A play-test list records a verdict as a dated OK or BROKEN beside the check's name: `(OK 2026-11-27: ...)`,
# `BROKEN ... 2026-11-21`. A table row is read alone; prose by its paragraph.
_DATED_VERDICT_RE = re.compile(r"\b(?:OK|BROKEN|NO_VERDICT)\b.{0,80}?\b20\d\d-\d\d-\d\d\b"
                               r"|\b20\d\d-\d\d-\d\d\b.{0,80}?\b(?:OK|BROKEN|NO_VERDICT)\b", re.S)


def _table_cells(row: str) -> list[str]:
    """The cells of one markdown table row as game_qa/report.py writes it (`_cell` escapes a `|` as `\\|`)."""
    cells, cell, i = [], "", 1 if row.startswith("|") else 0
    body = row.rstrip()
    body = body[:-1] if body.endswith("|") and not body.endswith("\\|") else body
    while i < len(body):
        if body.startswith("\\|", i):
            cell += "|"
            i += 2
            continue
        if body[i] == "|":
            cells.append(cell.strip())
            cell = ""
        else:
            cell += body[i]
        i += 1
    cells.append(cell.strip())
    return cells


def summary_self_checks(text: str) -> list[dict] | None:
    """The rows of a run's summary.md `## Self-checks` table: {name, verdict, source, line}, every BROKEN first as
    the harness orders them. [] when the section says no line was read; None when the summary has no such section
    (a summary written before the harness reported verdicts, #1650)."""
    lines = text.split("\n")
    try:
        start = lines.index(_SUMMARY_HEADING)
    except ValueError:
        return None
    rows: list[dict] = []
    in_table = False
    for raw in lines[start + 1:]:
        if raw.startswith("## "):
            break
        if raw.strip() == _SUMMARY_TABLE_HEAD:
            in_table = True
            continue
        if in_table:
            if not raw.startswith("|"):
                break
            cells = _table_cells(raw)
            if len(cells) == 4 and cells[0] != "---":
                rows.append(dict(zip(("name", "verdict", "source", "line"), cells)))
    return rows


def _summary_field(text: str, label: str) -> str | None:
    prefix = f"- {label}: "
    for raw in text.split("\n"):
        if raw.startswith(prefix):
            value = raw[len(prefix):].strip()
            return None if value in ("", "(none)") else value
    return None


def run_verdicts(backup_root: str, run_id: str) -> tuple[str | None, list[dict], str]:
    """(the save the run loaded, its verdict rows, where they were read): the summary's table, or, for a run whose
    summary has none, the session's copy of debug.log read as `game_qa selfchecks` reads it."""
    folder = os.path.join(backup_root, "runs", run_id)
    text = ""
    try:
        with open(os.path.join(folder, "summary.md"), encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        pass
    save = _summary_field(text, "Save")
    rows = summary_self_checks(text) if text else None
    if rows is not None:
        return save, rows, "summary.md"
    if not os.path.isfile(os.path.join(folder, "debug.log")):
        return save, [], "no summary table and no debug.log"
    from pathlib import Path

    from game_qa import selfchecks
    found = selfchecks.of_run(Path(backup_root), run_id)
    return save, [{"name": c["name"], "verdict": c["verdict"],
                   "source": c["source"] + (" (not vouched for)" if c.get("unvouched") else ""),
                   "line": c["line"]} for c in found["checks"]], "debug.log"


def _check_rows(name: str, text: str) -> list[int]:
    """The lines (0-based) of `text` that are a table row whose first cell names the check `name`. Where a check has
    one row for each verdict (`TE_SELF_CHECK OK x`, `TE_SELF_CHECK BROKEN x`), the OK one alone."""
    whole = re.compile(rf"(?<!\w){re.escape(name)}(?!\w)")
    rows = {}
    for i, raw in enumerate(text.split("\n")):
        if raw.startswith("|") and name in raw:
            first = _table_cells(raw)[0]
            if whole.search(first):
                rows[i] = first
    if len(rows) > 1:
        broken = re.compile(rf"TE_SELF_CHECK BROKEN {re.escape(name)}(?!\w)")
        rows = {i: first for i, first in rows.items() if not broken.search(first)} or rows
    return list(rows)


def _rows_by_list(name: str, lists: dict) -> list[tuple[str, int]]:
    """(list, line) of each row for the check: those in the play-test lists (`*-playtest.md`), or, when none of them
    has one, in the folder's other documents (a session's results, an evidence table)."""
    found = [(doc, i) for doc, text in lists.items() if name in text for i in _check_rows(name, text)]
    return [f for f in found if f[0].endswith("-playtest.md")] or found


def _verdict_recorded(name: str, lists: dict) -> bool:
    """Whether the play-test lists give `name` a dated verdict: OK, BROKEN or NO_VERDICT within 80 characters of a
    date. A check with a table row has it in that row, the place that lasts (three were recorded only in prose that a
    later cut removed, #2732); a check with none may have it in a paragraph that names it."""
    rows = _rows_by_list(name, lists)
    if rows:
        return any(_DATED_VERDICT_RE.search(lists[doc].split("\n")[i]) for doc, i in rows)
    return any(name in block and not block.lstrip().startswith("|") and _DATED_VERDICT_RE.search(block)
               for text in lists.values() if name in text for block in re.split(r"\n\s*\n", text))


def harness_readings(backup_root: str | None, since: dt.date) -> tuple[list[str], dict, list[str], str | None]:
    """What the run folders since `since` report: (the session runs, {check: {save: {verdicts, runs, line, newest_ok,
    unvouched}}}, the runs that could not be read, why there is nothing to read or None)."""
    runs_dir = os.path.join(backup_root, "runs") if backup_root else None
    try:
        names = sorted(os.listdir(runs_dir)) if runs_dir else []
    except OSError:
        names = []
    if not names:
        return [], {}, [], f"no run folders under {runs_dir or '(no game_qa_backup_path)'}"
    floor = since.strftime("%Y%m%d")

    def is_session(name: str) -> bool:
        """A run folder of `since` or later that a session left: a summary, or the session's copy of its log (a
        folder of a run that only made a fixture has neither)."""
        m = _RUN_FOLDER_RE.fullmatch(name)
        folder = os.path.join(runs_dir, name)
        return bool(m) and m.group(1) >= floor and any(
            os.path.isfile(os.path.join(folder, f)) for f in ("summary.md", "debug.log"))

    runs = [n for n in names if is_session(n)]
    if not runs:
        return [], {}, [], f"no session since {since:%Y-%m-%d} under {runs_dir}"
    per: dict = collections.OrderedDict()       # name -> save -> {verdicts, runs, first line by verdict}
    unreadable = []
    for run_id in runs:
        try:
            save, rows, _where = run_verdicts(backup_root, run_id)
        except OSError as exc:
            unreadable.append(f"{run_id} ({exc})")
            continue
        for row in rows:
            rec = per.setdefault(row["name"], collections.OrderedDict()).setdefault(
                save or "(no save named)", {"verdicts": collections.Counter(), "runs": [], "line": {},
                                            "newest_ok": None, "unvouched": False})
            rec["verdicts"][row["verdict"]] += 1
            rec["runs"].append(run_id)
            rec["line"].setdefault(row["verdict"], row["line"])
            if "not vouched" in row.get("source", ""):
                rec["unvouched"] = True
            elif row["verdict"] == "OK":
                rec["newest_ok"] = (run_id, row["line"])
    return runs, per, unreadable, None


def harness_sessions(backup_root: str | None, since: dt.date, docs_root: str) -> list[str]:
    """The Harness block: each check the run folders since `since` report, its verdict on each save (a save loaded
    in several runs repeats its verdicts, so it is one line), and whether a play-test list records one yet."""
    runs, per, unreadable, nothing = harness_readings(backup_root, since)
    if nothing:
        return ["  " + nothing]
    runs_dir = os.path.join(backup_root, "runs")
    lists = playtest_lists(docs_root)
    out = [f"  {len(runs)} sessions since {since:%Y-%m-%d} under {runs_dir}"]
    order = sorted(per.items(), key=lambda kv: (not any(r["verdicts"]["BROKEN"] for r in kv[1].values()), kv[0]))
    for name, saves in order:
        broken = any(r["verdicts"]["BROKEN"] for r in saves.values())
        homes = [doc for doc, text in lists.items() if name in text]
        if not homes:
            where = "in no play-test list"
        else:
            where = "listed in " + ", ".join(f"{PLAYTEST_DIR}/{h}" for h in homes)
            if not _verdict_recorded(name, {h: lists[h] for h in homes}):
                where += "  <-- no dated verdict there yet"
        out.append(f"  {name}: {len(saves)} save{'s' if len(saves) != 1 else ''}"
                   f"{'  <-- BROKEN' if broken else ''}; {where}")
        for save, rec in saves.items():
            verdict = ", ".join(f"{v} in {n} run{'s' if n != 1 else ''}"
                                for v, n in sorted(rec["verdicts"].items(), key=lambda vn: _VERDICT_RANK.get(vn[0], 3)))
            out.append(f"      {save}: {verdict} (newest {rec['runs'][-1]})"
                       f"{', not vouched for' if rec['unvouched'] else ''}")
            # The line itself only where it needs reading: a BROKEN, or a START or NO_VERDICT that got no OK.
            shown = next((v for v in ("BROKEN", "START", "NO_VERDICT") if v in rec["line"]), None)
            if shown and not (shown != "BROKEN" and rec["verdicts"]["OK"]):
                out.append("        " + rec["line"][shown][:300])
    for item in unreadable:
        out.append(f"  UNREADABLE run {item}")
    return out


# ------------------------------------------------------- recording verdicts
_LINE_DATE_RE = re.compile(r"\s*\bdate=([A-Z][a-z]+ \d{1,2}, \d{1,4}|\d{1,4}\.\d{1,2}\.\d{1,2})")
_FIXTURE_SAVE = "te_qa_fixture_"
_FIGURES_SHOWN = 160


def _run_day(run_id: str, tz: dt.tzinfo | None = None) -> dt.date:
    """The local date of a run folder's UTC stamp."""
    when = dt.datetime.strptime(run_id[:16], "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc)
    return when.astimezone(tz).date()


def _line_figures(name: str, line: str) -> tuple[str | None, str]:
    """(the game date a verdict's line gives, its figures as a table cell holds them): the `key=value` part in
    backticks, or what the line says in words when it has no figures."""
    rest = line.partition(f"TE_SELF_CHECK OK {name}")[2].strip().lstrip(":").strip()
    dated = _LINE_DATE_RE.search(rest)
    if dated:
        rest = (rest[:dated.start()] + rest[dated.end():]).strip()
    figures = re.split(r"\s*\((?!s\))", rest, maxsplit=1)[0].strip().rstrip(";,")
    if "=" in figures:
        text = "`" + figures.replace("`", "'") + "`"
    else:
        text = re.sub(r"^\((.*)\)$", r"\1", rest).replace("`", "'")
        if len(text) > _FIGURES_SHOWN:
            text = text[:_FIGURES_SHOWN].rsplit(" ", 1)[0] + " …"
    return dated.group(1) if dated else None, text.replace("|", "\\|")


def _verdict_text(name: str, saves: dict, tz: dt.tzinfo | None = None) -> str:
    """The verdict a check's row records, from its readings (every one an OK): the newest run's line, and in how many
    runs and saves it read OK since the first."""
    save, rec = max(((s, r) for s, r in saves.items() if r["newest_ok"]), key=lambda sr: sr[1]["newest_ok"][0])
    run_id, line = rec["newest_ok"]
    where = f"fixture {save[len(_FIXTURE_SAVE):]}" if save.startswith(_FIXTURE_SAVE) else f"save {save}"
    date, figures = _line_figures(name, line)
    n = len({run for r in saves.values() for run in r["runs"]})
    first = min(run for r in saves.values() for run in r["runs"])
    kind = "fixture" if all(s.startswith(_FIXTURE_SAVE) for s in saves) else "save"
    said = f"{', ' + date if date else ''}{': ' + figures if figures else ''}"
    count = "" if n == 1 else (f"; OK in all {n} runs that read it, {len(saves)} {kind}{'s' if len(saves) != 1 else ''} "
                               f"since {_run_day(first, tz)}")
    return f"**OK {_run_day(run_id, tz)}** (the QA harness, {where}, run {run_id}{said}{count})"


def _end_of_first_cell(row: str) -> int:
    """Where text added to a table row's first cell goes: after everything the cell holds, so never ahead of a label
    in brackets or inside a bold run."""
    i = 1
    while i < len(row) and row[i] != "|":
        i += 2 if row[i] == "\\" else 1
    return len(row[:i].rstrip())


def record_verdicts(backup_root: str | None, since: dt.date, docs_root: str, apply: bool = False,
                    tz: dt.tzinfo | None = None) -> list[str]:
    """Write into the play-test lists the verdict of each check the Harness block marks as unrecorded and whose every
    reading is an OK, and say which ones need a person: a BROKEN, a check that only informs or never answered, one
    with no table row, or a row that is not the check's alone. Without `apply`, only say what it would write."""
    _runs, per, unreadable, nothing = harness_readings(backup_root, since)
    if nothing:
        return [nothing]
    lists = playtest_lists(docs_root)
    write: dict = collections.defaultdict(dict)     # list -> {line: (check, verdict)}
    person = []
    for name, saves in sorted(per.items()):
        if _verdict_recorded(name, lists):
            continue
        verdicts = {v for rec in saves.values() for v in rec["verdicts"]}
        rows = _rows_by_list(name, lists)
        if "BROKEN" in verdicts:
            why = "a BROKEN reading"
        elif verdicts != {"OK"}:
            why = "read " + ", ".join(sorted(verdicts)) + ", not only OK"
        elif not any(rec["newest_ok"] for rec in saves.values()):
            why = "read OK only beside another running game (not vouched for)"
        elif not rows:
            why = "no table row names it"
        elif not rows[0][0].endswith("-playtest.md"):
            why = "no play-test list has a row for it, only " + ", ".join(f"{doc}:{i + 1}" for doc, i in rows)
        elif len(rows) > 1:
            why = "several rows name it: " + ", ".join(f"{doc}:{i + 1}" for doc, i in rows)
        else:
            doc, i = rows[0]
            first = _table_cells(lists[doc].split("\n")[i])[0]
            others = [n for n in per if n != name and re.search(rf"(?<!\w){re.escape(n)}(?!\w)", first)]
            if not others:
                write[doc][i] = (name, _verdict_text(name, saves, tz))
                continue
            why = f"its row ({doc}:{i + 1}) also names {', '.join(others)}"
        person.append(f"  {name}: {why}")
    out = []
    for doc, rows in sorted(write.items()):
        path = os.path.join(docs_root, PLAYTEST_DIR, doc)
        # Bytes in and out: a list kept in CRLF, or with a BOM, stays so.
        with open(path, "rb") as fh:
            lines = fh.read().decode("utf-8").split("\n")
        for i, (name, verdict) in sorted(rows.items()):
            at = _end_of_first_cell(lines[i])
            lines[i] = f"{lines[i][:at]} {verdict}{lines[i][at:]}"
            out.append(f"  {PLAYTEST_DIR}/{doc}:{i + 1} {name}: {verdict}")
        if apply:
            with open(path, "wb") as fh:
                fh.write("\n".join(lines).encode("utf-8"))
    head = f"{len(out)} verdict{'s' if len(out) != 1 else ''} {'written' if apply else 'to write (--apply writes them)'}"
    out = [head + (":" if out else ""), *out]
    if person:
        out += [f"{len(person)} for a person:", *person]
    return out + [f"UNREADABLE run {item}" for item in unreadable]


# -------------------------------------------------------------------- report
def report(snap_dir: str, docs_root: str = REPO_ROOT, mod_root: str | None = None,
           vanilla_game: str | None = None, git_ref: str | None = "origin/main",
           full: bool = False, harness_root: str | None = None,
           harness_since: dt.date | None = None) -> str:
    mod_root = mod_root or docs_root
    cut: dict[str, str] = {}
    families = read_snapshot(snap_dir, cut)
    registries = Registries(docs_root, mod_root, vanilla_game)
    clock = Clock(families)
    lines = error_lines(families, registries)
    manifest = {}
    try:
        with open(os.path.join(snap_dir, MANIFEST), encoding="utf-8") as fh:
            manifest = json.load(fh)
    except (OSError, ValueError):
        pass

    out = [f"Log triage of {snap_dir}"
           + (f" (taken {manifest['taken_at']})" if manifest.get("taken_at") else "")]
    if manifest.get("game_running"):
        out.append("A log was written in the last minute, so the game was probably running: the newest "
                   "generation is still growing, and gui.log, written a buffer at a time, lags the rest.")
    for name in manifest.get("unreadable", []):
        out.append(f"UNREADABLE {name} (a OneDrive placeholder? no hits there is not evidence)")
    for name in sorted(cut):
        out.append(f"CUT OFF {name} stops in the middle of a line, which is not judged: {cut[name][:160]}")

    out.append("\n== Launches")
    out += launch_rows(families, clock, git_ref)

    health = [f"  {w}" for w in registries.warnings] + drift(lines, registries)
    if health:
        out.append("\n== Registry")
        out += health

    lines_by_second = collections.defaultdict(list)
    for family in ERROR_FAMILIES:
        for line in families.get(family, []):
            if line.when and not is_trace(line):
                lines_by_second[line.when.replace(microsecond=0)].append(line)

    def kind_of(line):
        return (line.entry.vanilla_bug_ref or {}).get("kind")

    untagged = group([line for line in lines if kind_of(line) is None])
    rank = {"MOD FILE in the stack": 0, "no file named": 1}
    untagged.sort(key=lambda f: (rank.get(where_of(f.files, mod_root, vanilla_game), 2),
                                 min(f.times) if f.times else dt.datetime.max))
    out.append(f"\n== Untagged: {len(untagged)} messages, {sum(f.count for f in untagged)} lines")
    if not untagged:
        out.append("  none")
    for n, finding in enumerate(untagged, 1):
        text = describe(finding, clock, mod_root, vanilla_game, lines_by_second, full)
        out.append(f"[{n}] {text[0]}")
        out += text[1:]

    watched = group([line for line in lines if kind_of(line) == glr.WATCH_KIND])
    if watched:
        out.append(f"\n== Watch list: {len(watched)} messages left visible on purpose")
        for finding in watched:
            text = describe(finding, clock, mod_root, vanilla_game, lines_by_second, full)
            out.append(f"[w] {text[0]}")
            out += text[1:]
            out.append(f"  WATCH {finding.ref['title']}")
            out.append(f"  check: {finding.ref.get('check', '(none given)')}")

    hidden = hidden_with_mod_frame(lines, registries)
    if hidden:
        out.append("\n== Hidden by a vanilla entry, with a mod file in the stack")
        out += hidden
        if any("NOT REVIEWED" in ln for ln in hidden):
            out.append("  A mod frame under a vanilla entry is a hidden mod error until read: narrow the "
                       "entry (`- stack: vanilla only`, a tighter signature) or give it a "
                       "`- reviewed: mod frame, <why>` line.")

    out.append(f"\n== Volume: {len(lines)} lines judged; the largest classes")
    out += volume(lines)

    checks = self_checks(families, clock, docs_root)
    if checks:
        out.append("\n== Self-checks and traces")
        out += checks

    if harness_since is not None:
        out.append("\n== Harness sessions: self-checks from the QA harness's run folders")
        out += harness_sessions(harness_root, harness_since, docs_root)

    crashes = manifest.get("crashes", [])
    since = clock.starts[0].timestamp() if clock.starts else 0
    recent = [c for c in crashes if c["mtime"] >= since] if since else []
    dumps = [d for d in manifest.get("windows_dumps", []) if since and d["mtime"] >= since]
    out.append("\n== Crashes")
    paired = set()
    for c in recent:
        when = f"{dt.datetime.fromtimestamp(c['mtime']):%Y-%m-%d %H:%M}"
        if c["address"]:
            out.append(f"  {when} {c['name']} at {c['address']} (compare the last four hex digits across dumps)")
            continue
        dump = next((d for d in dumps if d["name"] not in paired
                     and abs(d["mtime"] - c["mtime"]) <= DUMP_PAIRING_SECONDS), None)
        if dump is None:
            out.append(f"  {when} {c['name']}: no exception.txt, and no Windows dump of the same minute")
            continue
        paired.add(dump["name"])
        out.append(f"  {when} {c['name']}: no exception.txt, so the crash reporter faulted too; "
                   f"Windows kept {dump['name']}")
        out += describe_windows_dump(dump["path"])
    for d in dumps:
        if d["name"] not in paired:
            out.append(f"  {dt.datetime.fromtimestamp(d['mtime']):%Y-%m-%d %H:%M} {d['name']}: "
                       "a Windows dump with no crash folder beside it")
            out += describe_windows_dump(d["path"])
    if not recent and not dumps:
        newest = f"; the newest is {crashes[0]['name']}" if crashes else ""
        out.append(f"  none since the oldest launch in the logs{newest}")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--snapshot", metavar="DIR", help="report on this snapshot instead of taking one")
    ap.add_argument("--out", metavar="DIR", help="where the new snapshot goes (default: a new temp folder)")
    ap.add_argument("--logs", metavar="DIR", help="the game's logs folder (default: path_constants.game_logs_path)")
    ap.add_argument("--mod-root", help="the full mod checkout, for the mod-frame test "
                                       "(default: path_constants.mod_path)")
    ap.add_argument("--no-report", action="store_true", help="take the snapshot and stop")
    ap.add_argument("--full", action="store_true", help="print each message whole")
    ap.add_argument("--git-ref", default="origin/main",
                    help="count commits on this ref since each launch ('' to skip)")
    ap.add_argument("--since", metavar="YYYY-MM-DD", type=dt.date.fromisoformat,
                    help=f"read the QA harness's run folders from this UTC date on (default: {HARNESS_DAYS} days back)")
    ap.add_argument("--harness", metavar="DIR",
                    help="the QA harness's backup root (default: path_constants.game_qa_backup_path)")
    ap.add_argument("--no-harness", action="store_true", help="leave out the harness sessions")
    ap.add_argument("--record-verdicts", action="store_true",
                    help="instead of a report: the verdicts the harness's runs read that no play-test list records "
                         "yet, as each check's row would hold them")
    ap.add_argument("--apply", action="store_true", help="with --record-verdicts: write them into the lists")
    args = ap.parse_args(argv)
    if args.apply and not args.record_verdicts:
        ap.error("--apply goes with --record-verdicts")

    import path_constants
    harness_root = args.harness or getattr(path_constants, "game_qa_backup_path", None)
    week = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=HARNESS_DAYS)).date()
    if args.record_verdicts:
        print("\n".join(record_verdicts(harness_root, args.since or week, REPO_ROOT, apply=args.apply)))
        return 0
    snap = args.snapshot
    if not snap:
        logs = args.logs or path_constants.game_logs_path
        if not logs or not os.path.isdir(logs):
            print(f"no logs folder at {logs!r}; pass --logs or --snapshot", file=sys.stderr)
            return 2
        snap = args.out or tempfile.mkdtemp(prefix=f"vic3te-logs-{dt.datetime.now():%Y%m%d-%H%M%S}-")
        manifest = snapshot(logs, snap)
        print(f"snapshot: {len(manifest['files'])} files -> {snap}", file=sys.stderr)
        if args.no_report:
            print(snap)
            return 0
    base = getattr(path_constants, "base_game_path", None)
    since = None if args.no_harness else (args.since or week)
    sys.stdout.write(report(
        snap, docs_root=REPO_ROOT, mod_root=args.mod_root or path_constants.mod_path,
        vanilla_game=os.path.join(base, "game") if base else None,
        git_ref=args.git_ref or None, full=args.full,
        harness_root=harness_root,
        harness_since=since))
    return 0


if __name__ == "__main__":
    sys.exit(main())
