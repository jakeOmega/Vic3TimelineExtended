#!/usr/bin/env python3
"""Count the event popups a real game fires, vanilla's and the mod's alike.

    # 1. write the counter mod (instrumented copies of every event file) beside the deployed mod
    .venv/bin/python scripts/analysis/event_fire_counter.py instrument --vanilla /path/to/game --out <folder>
    # 2. run a game with the counter mod last in the playset, then
    .venv/bin/python scripts/analysis/event_fire_counter.py tabulate <debug.log or a capture> --out report.md
    #    or, to read what each country's player would have met, with its text:
    .venv/bin/python scripts/analysis/event_fire_counter.py read <debug.log or a capture> --out reading.md
    # 3. take it out again
    .venv/bin/python scripts/analysis/event_fire_counter.py remove --out <folder>

`scripts/analysis/event_rate_report.py` estimates what script allows and takes every
game-state condition as true. This measures: a game run with the counter mod logs one
`debug.log` line each time a visible event fires, and `tabulate` turns the log into
popups per country-year by side (vanilla or mod), period, namespace and country.
The owner's procedure is `docs/testing/event-counter-playtest.md`.

The instrument
--------------
* **A mod folder of its own, never the deployed mod.** `instrument` writes a copy of
  every vanilla and mod event file, under the same relative path, into `--out/events/`
  with a `.metadata/metadata.json`. Loaded after the mod in a playset, each copy
  replaces its original by path. `scripts/deploy.sh` rsyncs the deploy target with
  `--delete`, so copies written there would be wiped (or would stay after a deploy and
  hide the new build's events); a sibling folder is untouched by it.
* **One line added per visible event**, as text, right after the opening brace of the
  event's `immediate` (an event with none gets `immediate = { ... }` after its own
  opening brace). Nothing else changes: comments, the BOM, tabs, line endings and the
  line numbers stay, so a log line's `events/x.txt:NNN` still points into the original.
  Taking the added text out gives the source back byte for byte, and `instrument`
  checks that for every file before it writes one. Hidden events are left alone.
* **The line**: `TE_EFC side=m id=<event id> tag=[THIS.GetCountry.GetTagName]
  date=[TimeKeeper.GetCurrentDate.GetString]`. Both accessors are ones the mod's
  self-checks print from country scope. A `state_event` or `building_event` logs from
  inside `owner = { }`, so the tag is its country's. The side is written into the line,
  so `tabulate` needs neither tree.
* **Every fire of every country is logged** by default: an AI-only run has no player,
  and a share by namespace needs each fire. `--countries players` or `ranked` (major
  powers and up) wraps the line in an `if` for a long played game. A fire is about 150
  bytes of log; `debug.log` keeps six generations of 512 KB, so a long run must be
  copied as it goes: a `game_qa fixture` run already does (`fixture_debug.log`), and
  `follow` does it for a game the owner launches.
* **A start mod** (`--start 1946`) stacks on the main mod as in the playset: its files win, and its events log
  `side=s`. With it, journal entries log too, `TE_EFJ side= id= tag= date=`, as they open, and hidden events of the
  counter mod's own log what every country's player would find on a few dates, `TE_EFS` (`event_fire_snapshot.py`).
* **`--mod` is a deployed copy, not the repo**: the deploy step writes about 1,100 scripted effects into their
  callers, so an event file copied from the repo calls effects the game does not have. `instrument` refuses the repo.
* `--plain` logs only the tag and the id, with no accessor: the fallback if the game
  drops the full line.

The copies are a snapshot of the trees they were made from: make them again after any
change to `events/`, and `remove` them when the run is done. `status` says which
sources have changed since.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

TAG = "TE_EFC"
JOURNAL_TAG = "TE_EFJ"          # a journal entry opened
SNAPSHOT_TAG = "TE_EFS"         # event_fire_snapshot.py: what a country's player would find on a date
LINE_TAGS = (TAG, JOURNAL_TAG, SNAPSHOT_TAG)
MANIFEST = "te_event_counter_manifest.json"
METADATA = ".metadata/metadata.json"
MOD_NAME = "TE event counter (dev instrument, never ship)"
BOM = "\ufeff"
SIDES = {"v": "vanilla", "m": "mod", "s": "start mod"}
JOURNAL_DIR = "common/journal_entries"
COUNTRY_FILTERS = {
    "all": None,
    "players": "is_player = yes",
    "ranked": "country_rank >= rank_value:major_power",
}
TAG_ACCESSOR = "[THIS.GetCountry.GetTagName]"
DATE_ACCESSOR = "[TimeKeeper.GetCurrentDate.GetString]"
# An event type whose root is not a country, and the link from it to the country.
OWNER_SCOPED = {"state_event": "owner", "building_event": "owner"}
COUNTRY_TYPES = frozenset({"country_event", ""})      # an event with no `type` is a country event
GAME_START = 1836
GAME_END = 2136

_SCAN = re.compile(r'#[^\n]*|"[^"]*"|[{}]|=|[^\s{}="#]+')
_EVENT_ID = re.compile(r"^[\w\-]+\.\d+$")     # a namespace can start with a digit (`1848.1`)


# --------------------------------------------------------------------------
# Reading an event file as text
# --------------------------------------------------------------------------

@dataclass
class EventSpan:
    """One top-level event (or journal entry) block of a file, by character position."""
    id: str
    open_end: int                   # just past the event's own `{`
    type: str = ""
    hidden: bool = False
    category: str = ""
    immediate_end: int | None = None  # just past the `{` of its first top-level `immediate`
    context: str = ""                 # a journal entry's own `context`
    group: str = ""                   # and its `group`
    involved_end: int | None = None   # just past the `{` of its `immediate_all_involved`


_JOURNAL_NAME = re.compile(r"^(?:(?:TRY_)?(?:INJECT|REPLACE)(?:_OR_CREATE)?:)?[A-Za-z]\w*$")


def scan_events(text: str, name: re.Pattern = _EVENT_ID) -> list[EventSpan]:
    """Every top-level `<namespace>.<n> = { ... }` block of an event file, or every top-level block whose name fits
    `name`. Comments and quoted strings are skipped, so a brace or an `immediate` inside one is not seen."""
    tokens = [(m.group(), m.start(), m.end()) for m in _SCAN.finditer(text) if not m.group().startswith("#")]
    events: list[EventSpan] = []
    current: EventSpan | None = None
    depth = 0
    for i, (tok, _start, end) in enumerate(tokens):
        if tok == "{":
            depth += 1
            continue
        if tok == "}":
            depth = max(0, depth - 1)
            if depth == 0:
                current = None
            continue
        follows = [t for t, _s, _e in tokens[i + 1:i + 3]]
        if depth == 0:
            if follows == ["=", "{"] and name.match(tok):
                current = EventSpan(id=tok, open_end=tokens[i + 2][2])
                events.append(current)
        elif depth == 1 and current is not None and follows[:1] == ["="] and len(follows) == 2:
            value = follows[1]
            if tok == "immediate" and value == "{" and current.immediate_end is None:
                current.immediate_end = tokens[i + 2][2]
            elif tok == "immediate_all_involved" and value == "{" and current.involved_end is None:
                current.involved_end = tokens[i + 2][2]
            elif tok == "hidden":
                current.hidden = value == "yes"
            elif tok == "type" and value != "{":
                current.type = value
            elif tok == "category" and value != "{":
                current.category = value
            elif tok in ("context", "group") and value != "{":
                setattr(current, tok, value)
    return events


def log_effect(event: EventSpan, side: str, countries: str = "all", plain: bool = False, date: bool = True) -> str:
    """The effect text that logs one fire of `event`, written for the scope its `immediate` starts in."""
    if plain:
        return 'debug_log = "%s side=%s id=%s"' % (TAG, side, event.id)
    owner = OWNER_SCOPED.get(event.type)
    in_country = owner is not None or event.type in COUNTRY_TYPES
    parts = ["%s side=%s id=%s" % (TAG, side, event.id), "tag=%s" % (TAG_ACCESSOR if in_country else "?")]
    if date:
        parts.append("date=%s" % DATE_ACCESSOR)
    effect = 'debug_log = "%s"' % " ".join(parts)
    limit = COUNTRY_FILTERS[countries]
    if limit and in_country:
        effect = "if = { limit = { %s } %s }" % (limit, effect)
    if owner:
        effect = "%s = { %s }" % (owner, effect)
    return effect


def instrument_text(text: str, side: str, countries: str = "all", plain: bool = False, date: bool = True,
                    include_hidden: bool = False, side_of: dict | None = None
                    ) -> tuple[str, list[tuple[EventSpan, str]], list[str]]:
    """`text` with one logging line in each visible event. Returns the new text, the instrumented events each
    with its side, and the pieces inserted, in order. The side of an event is the first tree that
    defines its id (`side_of`): vanilla's stays vanilla's in a mod file, which is why the side is written per event."""
    out, done, inserted, at = [], [], [], 0
    for event in scan_events(text):
        if event.hidden and not include_hidden:
            continue
        event_side = (side_of or {}).get(event.id, side)
        effect = log_effect(event, event_side, countries, plain, date)
        if event.immediate_end is not None:
            pos, piece = event.immediate_end, " " + effect
        else:
            pos, piece = event.open_end, " immediate = { " + effect + " }"
        out += [text[at:pos], piece]
        inserted.append(piece)
        done.append((event, event_side))
        at = pos
    out.append(text[at:])
    return "".join(out), done, inserted


def scan_journal(text: str) -> list[EventSpan]:
    """Every journal entry a file defines, by its bare name. An `INJECT:` is left out: it adds to an entry whose own
    definition is instrumented where it stands."""
    out = []
    for entry in scan_events(text, _JOURNAL_NAME):
        directive, _colon, bare = entry.id.rpartition(":")
        if "INJECT" not in directive:
            entry.id = bare
            out.append(entry)
    return out


def journal_groups(text: str) -> set[str]:
    """The journal entry groups of a file whose entries no country owns (`context = none`)."""
    return {g.id for g in scan_journal(text) if g.context == "none"}


def instrument_journal(text: str, side: str, unowned_groups: frozenset = frozenset(), plain: bool = False,
                       date: bool = True) -> tuple[str, list[EventSpan], list[str]]:
    """`text` with a logging line in each journal entry's `immediate`, which runs when the entry opens. One no country
    owns (`context = none`) logs its opening as `tag=?`, and each country it involves from `immediate_all_involved`."""
    def line(entry: EventSpan, owned: bool) -> str:
        parts = ["%s side=%s id=%s" % (JOURNAL_TAG, side, entry.id)]
        if not plain:
            parts.append("tag=%s" % (TAG_ACCESSOR if owned else "?"))
            if date:
                parts.append("date=%s" % DATE_ACCESSOR)
        return 'debug_log = "%s"' % " ".join(parts)

    pieces, done = [], []
    for entry in scan_journal(text):
        unowned = (entry.context or ("none" if entry.group in unowned_groups else "")) == "none"
        blocks = [("immediate", entry.immediate_end, not unowned)]
        if unowned:
            blocks.append(("immediate_all_involved", entry.involved_end, True))
        for key, end, owned in blocks:
            effect = line(entry, owned)
            pieces.append((end, " " + effect) if end is not None else
                          (entry.open_end, " %s = { %s }" % (key, effect)))
        done.append(entry)
    out, at = [], 0
    pieces.sort(key=lambda p: p[0])     # stable: two new blocks after one brace stay in order
    for pos, piece in pieces:
        out += [text[at:pos], piece]
        at = pos
    out.append(text[at:])
    return "".join(out), done, [piece for _pos, piece in pieces]


def strip_instrumentation(text: str, inserted: list[str]) -> str:
    """`text` with each inserted piece taken out again, in order: the source, if nothing else changed."""
    at = 0
    out = []
    for piece in inserted:
        found = text.find(piece, at)
        if found < 0:
            raise ValueError("an inserted piece is missing: %r" % piece[:80])
        out.append(text[at:found])
        at = found + len(piece)
    out.append(text[at:])
    return "".join(out)


def read_text(path: Path) -> tuple[str, bool]:
    """A file's text without its BOM, newlines as they are, and whether it had a BOM."""
    raw = path.read_bytes().decode("utf-8", errors="surrogateescape")
    had = raw.startswith(BOM)
    return raw.lstrip(BOM), had


def write_text(path: Path, text: str) -> None:
    """Write `text` with exactly one BOM, newlines as they are."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((BOM + text).encode("utf-8", errors="surrogateescape"))


# --------------------------------------------------------------------------
# The counter mod folder
# --------------------------------------------------------------------------

class Refused(Exception):
    """The command would write or delete somewhere it must not."""


def _inside(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def event_files(root: Path, sub: str = "events") -> list[Path]:
    """The `.txt` files under `root/events` (or another folder of it), relative to `root`, sorted."""
    base = root / sub
    if not base.is_dir():
        return []
    return sorted(p.relative_to(root) for p in base.rglob("*.txt") if p.is_file())


def check_out_folder(out: Path, vanilla: Path | None, mod: Path | None, starts: tuple = ()) -> None:
    """Refuse a folder inside either source tree or the repo, and one that is somebody else's mod."""
    for tree, what in ((REPO_ROOT, "the repo checkout"), (mod, "the mod's tree"), (vanilla, "the game's files"),
                       *((start, "a start mod's tree") for start in starts)):
        if tree is not None and _inside(out, tree):
            raise Refused("%s is inside %s: the copies must live in a folder of their own" % (out, what))
    if out.exists() and not (out / MANIFEST).is_file() and any(out.iterdir()):
        raise Refused("%s holds files and no %s: it is not a counter mod folder (the deployed mod's folder is "
                      "never the place: scripts/deploy.sh rsyncs it with --delete)" % (out, MANIFEST))


def metadata_text(game_version: str) -> str:
    return json.dumps({
        "name": MOD_NAME,
        "id": "",
        "version": "0.0.1",
        "supported_game_version": game_version,
        "short_description": "Development instrument: copies of the event and journal entry files with one debug_log "
                             "line each (scripts/analysis/event_fire_counter.py). Load it last. Never ship.",
        "tags": ["Utilities"],
        "relationships": [],
        "game_custom_data": {"multiplayer_synchronized": True},
    }, indent="\t") + "\n"


def game_version_of(mod: Path) -> str:
    try:
        return str(json.loads((mod / METADATA).read_text(encoding="utf-8-sig"))["supported_game_version"])
    except (OSError, ValueError, KeyError):
        return "1.15.*"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def layered(trees: list[tuple[str, Path]], sub: str) -> list[tuple[Path, str, Path]]:
    """`(relative path, side, root)` of the files the game reads from `sub`: the last tree's where several hold one."""
    held: dict[Path, tuple[str, Path]] = {}
    for side, root in trees:
        held.update((rel, (side, root)) for rel in event_files(root, sub))
    return [(rel, *held[rel]) for rel in sorted(held)]


def check_flattened(mod: Path) -> None:
    """Refuse the repo itself as the main mod: a deploy writes about 1,100 scripted effects into their callers, so an
    event file copied from the repo would call effects the game does not have."""
    if (mod / "scripts" / "flatten_scripted_effects.py").is_file():
        raise Refused("%s is the repo, not a deployed copy: its event files call scripted effects the deploy step "
                      "writes away. Give --mod the folder scripts/deploy.sh wrote" % mod)


def instrument(vanilla: Path, mod: Path, out: Path, countries: str = "all", plain: bool = False,
               date: bool = True, include_hidden: bool = False, starts: tuple = (), journal: bool = False,
               snapshots: list[str] | None = None) -> dict:
    """Write the counter mod into `out` and return its manifest. `vanilla` is the game's `game/` folder, `mod` the
    deployed mod's root, `starts` the start mods loaded after it, in order. A file several trees hold is taken from
    the last, as the game does. `journal` logs journal entries as they open; `snapshots`, a list of dates (it may be
    empty), adds event_fire_snapshot.py's lists, the first right after the game starts."""
    starts = tuple(Path(s) for s in starts)
    check_out_folder(out, vanilla, mod, starts)
    check_flattened(mod)
    if not event_files(vanilla):
        raise Refused("no event files under %s/events: --vanilla is the game's game/ folder" % vanilla)
    for start in starts:
        if not (start / METADATA).is_file():
            raise Refused("%s has no %s: --start is a start mod's deployed folder" % (start, METADATA))
    if (out / MANIFEST).is_file():
        remove(out)
    trees = [("v", vanilla), ("m", mod), *(("s", start) for start in starts)]
    side_of: dict[str, str] = {}        # event id -> the first tree that defines it
    for side, root in trees:
        for rel in event_files(root):
            for event in scan_events(read_text(root / rel)[0]):
                side_of.setdefault(event.id, side)
    files, planned = {}, []
    counts: Counter = Counter()
    types: Counter = Counter()

    def plan(rel: Path, side: str, root: Path, text: str, new_text: str, entries: int, inserted: list) -> None:
        if strip_instrumentation(new_text, inserted) != text:
            raise Refused("%s: taking the added lines out does not give the source back; nothing written" % rel)
        for brace in "{}":
            if new_text.count(brace) - text.count(brace) != sum(p.count(brace) for p in inserted):
                raise Refused("%s: brace count is off; nothing written" % rel)
        planned.append((rel, new_text))
        files[rel.as_posix()] = {"side": side, "root": str(root), "sha256": _sha(root / rel), "events": entries,
                                 "instrumented": len(inserted)}

    for rel, file_side, root in layered(trees, "events"):
        text, _had_bom = read_text(root / rel)
        events = scan_events(text)
        new_text, done, inserted_all = instrument_text(text, file_side, countries, plain, date, include_hidden,
                                                       side_of=side_of)
        counts["hidden_" + file_side] += len(events) - len(done)
        for event, side in done:
            counts["events_" + side] += 1
            counts["immediate_added"] += event.immediate_end is None
            types[event.type or "country_event"] += 1
            if not plain and event.type not in COUNTRY_TYPES and event.type not in OWNER_SCOPED:
                counts["no_country"] += 1
        plan(rel, file_side, root, text, new_text, len(events), inserted_all)
        counts["files_" + file_side] += 1
    if journal:
        unowned = frozenset().union(*(journal_groups(read_text(root / rel)[0])
                                      for rel, _side, root in layered(trees, "common/journal_entry_groups")))
        for rel, file_side, root in layered(trees, JOURNAL_DIR):
            text, _had_bom = read_text(root / rel)
            new_text, entries, inserted_all = instrument_journal(text, file_side, unowned, plain, date)
            if not entries:
                continue
            counts["journal_" + file_side] += len(entries)
            plan(rel, file_side, root, text, new_text, len(entries), inserted_all)
    own, snapshot = {}, None
    if snapshots is not None:
        from event_fire_snapshot import build     # late: only this option needs it
        from event_fire_trees import Trees
        own, snapshot = build(Trees(trees), snapshots)
    for rel, new_text in planned:
        write_text(out / rel, new_text)
    for rel, text in own.items():
        write_text(out / rel, text)
    meta = out / METADATA
    meta.parent.mkdir(parents=True, exist_ok=True)
    meta.write_text(metadata_text(game_version_of(mod)), encoding="utf-8")
    manifest = {
        "tool": "scripts/analysis/event_fire_counter.py",
        "tag": TAG,
        "vanilla": str(vanilla),
        "mod": str(mod),
        "starts": [str(s) for s in starts],
        "options": {"countries": countries, "plain": plain, "date": date, "include_hidden": include_hidden,
                    "journal": journal},
        "counts": dict(sorted(counts.items())),
        "types": dict(sorted(types.items())),
        "snapshot": snapshot,
        "own_files": sorted(own),
        "files": files,
    }
    (out / MANIFEST).write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    return manifest


def load_manifest(out: Path) -> dict:
    path = out / MANIFEST
    if not path.is_file():
        raise Refused("no %s in %s: not a counter mod folder, nothing touched" % (MANIFEST, out))
    return json.loads(path.read_text(encoding="utf-8"))


def remove(out: Path) -> int:
    """Delete what `instrument` wrote into `out` (the files its manifest lists, the metadata, the manifest, and
    the folders left empty). Anything else there is kept. Returns how many event files went."""
    manifest = load_manifest(out)
    gone = 0
    for rel in manifest.get("files", {}):
        path = out / rel
        if _inside(path, out) and path.is_file():
            path.unlink()
            gone += 1
    for extra in (*manifest.get("own_files", []), METADATA, MANIFEST):
        if (out / extra).is_file():
            (out / extra).unlink()
    for folder in sorted((p for p in out.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
        if not any(folder.iterdir()):
            folder.rmdir()
    if out.is_dir() and not any(out.iterdir()):
        out.rmdir()
    return gone


def status(out: Path) -> dict:
    """Which sources changed, went or appeared since the copies were made."""
    manifest = load_manifest(out)
    trees = [("v", Path(manifest["vanilla"])), ("m", Path(manifest["mod"])),
             *(("s", Path(s)) for s in manifest.get("starts", []))]
    changed, missing = [], []
    for rel, info in manifest["files"].items():
        src = Path(info["root"]) / rel
        if not src.is_file():
            missing.append(rel)
        elif _sha(src) != info["sha256"]:
            changed.append(rel)
    now = {rel.as_posix() for rel, _side, _root in layered(trees, "events")}
    new = sorted(now - set(manifest["files"]))
    return {"files": len(manifest["files"]), "changed": changed, "missing": missing, "new": new,
            "stale": bool(changed or missing or new), "options": manifest["options"]}


# --------------------------------------------------------------------------
# Reading the log
# --------------------------------------------------------------------------

_FIRE = re.compile(TAG + r" side=([vms]) id=(\S+)(?: tag=(.*?))?(?: date=(.*?))?\s*$")
_JOURNAL = re.compile(JOURNAL_TAG + r" side=([vms]) id=(\S+)(?: tag=(.*?))?(?: date=(.*?))?\s*$")
_SNAPSHOT = re.compile(SNAPSHOT_TAG + r" kind=(\w+) id=(\S+) tag=(.*?) date=(.*?)\s*$")
_YEAR = re.compile(r"(?<!\d)(\d{4})(?!\d)")
_GENERATION = re.compile(r"^debug(?:\.(\d+))?\.log$")
DATA_ERROR = "Data error in loc string"
GAP_MARKER = "<<game_qa: log lines lost in rotation>>"


@dataclass
class Fire:
    side: str
    id: str
    tag: str        # "" when the line carries none
    year: int | None
    date: str = ""  # as the log prints it


@dataclass
class Found:
    """One line of a snapshot: `id` is `open`, `listed`, a `decision` or in the `pool` of a country on a date."""
    kind: str
    id: str
    tag: str
    date: str


@dataclass
class LogRead:
    fires: list = field(default_factory=list)
    journal: list = field(default_factory=list)     # Fire, one per journal entry opened
    found: list = field(default_factory=list)       # Found, the snapshots' lines
    lines: int = 0
    data_errors: int = 0    # the game could not render a counter line
    gaps: int = 0           # a follower's "lines lost in rotation" marker
    undated: int = 0
    untagged: int = 0


def year_of(date_text: str) -> int | None:
    """The year in a game date as the log prints it (`January 8, 2069`, or `2069.1.8`)."""
    found = _YEAR.findall(date_text or "")
    return int(found[-1] if not re.match(r"^\s*\d{4}\.", date_text or "") else found[0]) if found else None


def parse_line(line: str, pattern: re.Pattern = _FIRE) -> Fire | None:
    m = pattern.search(line)
    if not m or DATA_ERROR in line:
        return None
    side, eid, tag, date = m.groups()
    tag = (tag or "").strip()
    return Fire(side, eid, "" if tag == "?" else tag, year_of(date) if date else None, (date or "").strip())


def read_lines(lines, into: LogRead | None = None) -> LogRead:
    read = into or LogRead()
    for line in lines:
        read.lines += 1
        if GAP_MARKER in line:
            read.gaps += 1
            continue
        if not any(tag in line for tag in LINE_TAGS):
            continue
        if DATA_ERROR in line:
            read.data_errors += 1
            continue
        if SNAPSHOT_TAG in line:
            m = _SNAPSHOT.search(line)
            if m:
                read.found.append(Found(*(part.strip() for part in m.groups())))
            continue
        if JOURNAL_TAG in line:
            opened = parse_line(line, _JOURNAL)
            if opened is not None:
                read.journal.append(opened)
            continue
        fire = parse_line(line)
        if fire is None:
            continue
        read.fires.append(fire)
        read.undated += fire.year is None
        read.untagged += not fire.tag
    return read


def log_generations(logs_dir: Path) -> list[Path]:
    """`debug.5.log` ... `debug.1.log`, `debug.log`: the generations of a logs folder, oldest first."""
    found = []
    for path in logs_dir.iterdir():
        m = _GENERATION.match(path.name)
        if m and path.is_file():
            found.append((-int(m.group(1) or 0), path))
    return [p for _k, p in sorted(found)]


def read_sources(sources: list[Path]) -> LogRead:
    """Read files, and folders as their debug.log generations, in the order given."""
    read = LogRead()
    for source in sources:
        for path in (log_generations(source) if source.is_dir() else [source]):
            with open(path, encoding="utf-8", errors="replace") as f:
                read_lines(f, read)
    return read


def follow(logs_dir: Path, capture: Path, polls: int | None = None, interval: float = 2.0,
           sleep=time.sleep, out=None) -> int:
    """Copy the counter's lines from `logs_dir/debug.log` to `capture` as the game writes them, across the
    game's log rotation, until interrupted (or for `polls` looks). Returns the lines copied."""
    from game_qa.logtail import LogFollower     # late: only this verb needs it
    follower = LogFollower(logs_dir / "debug.log")
    capture.parent.mkdir(parents=True, exist_ok=True)
    copied = 0
    done = 0
    try:
        with open(capture, "a", encoding="utf-8") as f:
            while polls is None or done < polls:
                kept = [line for line in follower.poll() if GAP_MARKER in line or any(tag in line for tag in LINE_TAGS)]
                if kept:
                    f.write("\n".join(kept) + "\n")
                    f.flush()
                    copied += len(kept)
                    if out is not None:
                        print("%d lines copied" % copied, file=out, flush=True)
                done += 1
                if polls is None or done < polls:
                    sleep(interval)
    except KeyboardInterrupt:
        pass
    return copied


# --------------------------------------------------------------------------
# The tables
# --------------------------------------------------------------------------

def namespace(eid: str) -> str:
    return eid.rsplit(".", 1)[0]


def period_edges(first: int, last: int, step: int = 25, edges: list[int] | None = None) -> list[tuple[int, int]]:
    """Periods `[start, end)` covering the years `first`..`last`: `edges` if given, else `step` years from 1836."""
    if edges:
        cuts = sorted(set(edges))
        cuts = ([min(first, cuts[0])] if first < cuts[0] else []) + cuts
        if cuts[-1] <= last:
            cuts.append(last + 1)
    else:
        start = GAME_START + ((first - GAME_START) // step) * step
        cuts = list(range(start, last + 1, step)) + [last + 1]
        cuts = sorted(set(cuts))
    return [(a, b) for a, b in zip(cuts, cuts[1:]) if b > first and a <= last]


def _share(mod: float, vanilla: float) -> str:
    return "%.0f%%" % (100.0 * mod / (mod + vanilla)) if mod + vanilla else "-"


def _rate(count: float, years: float) -> str:
    return "%.2f" % (count / years) if years else "-"


def _table(header: list[str], rows: list[list]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] + ["---:"] * (len(header) - 1)) + "|"]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return lines


def tabulate(read: LogRead, step: int = 25, edges: list[int] | None = None, tags: list[str] | None = None,
             top: int = 20) -> str:
    """The report, as Markdown."""
    # A start mod's events are ours as the main mod's are: they count on the mod's side.
    own = sum(f.side == "s" for f in read.fires)
    fires = [replace(f, side="m") if f.side == "s" else f for f in read.fires]
    out = ["# Event fire count", ""]
    by_side = Counter(f.side for f in fires)
    out += ["%d log lines read, %d event fires: %d vanilla, %d mod (mod share %s)%s." % (
        read.lines, len(fires), by_side["v"], by_side["m"], _share(by_side["m"], by_side["v"]),
        ", %d of them a start mod's" % own if own else ""), ""]
    problems = []
    if not fires:
        problems.append("No `%s` line: the counter mod was not loaded, loaded before the mod, or the game ran "
                        "without it. Check the playset order and `error.log`." % TAG)
    else:
        for side in "vm":       # not "s": a start mod is optional
            if not by_side[side]:
                problems.append("No %s event fired: that tree's copies were not the files the game ran." % SIDES[side])
    if read.data_errors:
        problems.append("%d counter lines failed to render (`%s`): those fires are not counted. If every line "
                        "failed, make the copies again with `--plain`." % (read.data_errors, DATA_ERROR))
    if read.gaps:
        problems.append("%d gap(s): the log rotated faster than it was copied, so some fires are lost." % read.gaps)
    if read.undated:
        problems.append("%d fires carry no date and are left out of the period tables." % read.undated)
    if read.untagged:
        problems.append("%d fires carry no country and are left out of the country-year figures." % read.untagged)
    out += ["**Health: %s**" % ("OK" if not problems else "CHECK"), ""]
    out += ["- " + p for p in problems] + ([""] if problems else [])
    dated = [f for f in fires if f.year is not None]
    if not dated:
        out += _namespace_overall(fires, top)
        return "\n".join(out) + "\n"
    first, last = min(f.year for f in dated), max(f.year for f in dated)
    periods = period_edges(first, last, step, edges)
    labels = ["%d-%d" % (a, b - 1) for a, b in periods]

    def period_of(year: int) -> int | None:
        for i, (a, b) in enumerate(periods):
            if a <= year < b:
                return i
        return None

    out += ["Dates seen: %d to %d. A period's years are the part of it the run covered." % (first, last), ""]
    count = defaultdict(Counter)            # period -> side -> fires
    active = defaultdict(set)               # period -> {(tag, year)}
    by_ns = defaultdict(Counter)            # (side, namespace) -> period -> fires
    by_tag = defaultdict(Counter)           # tag -> (period, side) -> fires
    tagged = defaultdict(Counter)           # period -> side -> fires that carry a tag
    for f in dated:
        p = period_of(f.year)
        if p is None:
            continue
        count[p][f.side] += 1
        by_ns[(f.side, namespace(f.id))][p] += 1
        if f.tag:
            active[p].add((f.tag, f.year))
            tagged[p][f.side] += 1
            by_tag[f.tag][(p, f.side)] += 1
    years = [min(b, last + 1) - max(a, first) for a, b in periods]

    out += ["## Popups per country-year, by period", "",
            "A country-year here is a country in a year in which it logged at least one visible event, so a "
            "country with a silent year is not in the denominator and the rates lean high for small countries. "
            "The share needs no denominator. For one country's exact rate see the country tables below.", ""]
    rows = []
    for i, label in enumerate(labels):
        cy = len(active[i])
        v, m = count[i]["v"], count[i]["m"]
        tv, tm = tagged[i]["v"], tagged[i]["m"]
        rows.append([label, years[i], v, m, _share(m, v), cy, _rate(tv, cy), _rate(tm, cy), _rate(tv + tm, cy)])
    tv, tm = sum(c["v"] for c in tagged.values()), sum(c["m"] for c in tagged.values())
    cy = sum(len(s) for s in active.values())
    rows.append(["**all**", sum(years), sum(c["v"] for c in count.values()), sum(c["m"] for c in count.values()),
                 _share(sum(c["m"] for c in count.values()), sum(c["v"] for c in count.values())), cy,
                 _rate(tv, cy), _rate(tm, cy), _rate(tv + tm, cy)])
    out += _table(["Period", "Years", "Vanilla fires", "Mod fires", "Mod share", "Country-years",
                   "Vanilla / c-y", "Mod / c-y", "All / c-y"], rows) + [""]

    chosen = tags or [t for t, _n in Counter({t: sum(c.values()) for t, c in by_tag.items()}).most_common(10)]
    title = "the countries asked for" if tags else "the ten countries with the most fires"
    out += ["## Popups per year, %s" % title, "",
            "Fires divided by the period's years: exact for a country that exists all through the period. Each "
            "cell is vanilla + mod a year, then the mod's share.", ""]
    rows = []
    for tag in chosen:
        c = by_tag.get(tag, Counter())
        row = [tag]
        for i in range(len(periods)):
            v, m = c[(i, "v")], c[(i, "m")]
            row.append("%s + %s (%s)" % (_rate(v, years[i]), _rate(m, years[i]), _share(m, v)))
        v = sum(n for (_p, s), n in c.items() if s == "v")
        m = sum(n for (_p, s), n in c.items() if s == "m")
        row.append("%s + %s (%s)" % (_rate(v, sum(years)), _rate(m, sum(years)), _share(m, v)))
        rows.append(row)
    out += _table(["Country"] + labels + ["all"], rows) + [""]

    for side in "mv":
        ranked = sorted(((sum(c.values()), ns, c) for (s, ns), c in by_ns.items() if s == side), reverse=True)
        total = sum(n for n, _ns, _c in ranked) or 1
        out += ["## Top namespaces: %s" % SIDES[side], "",
                "Fires by period, all countries together; the last column is the namespace's part of the "
                "side's fires.", ""]
        rows = [[ns] + [c[i] for i in range(len(periods))] + [n, "%.1f%%" % (100.0 * n / total)]
                for n, ns, c in ranked[:top]]
        out += _table(["Namespace"] + labels + ["all", "Of side"], rows) + [""]
        if len(ranked) > top:
            out += ["%d more namespaces hold the other %d fires." % (
                len(ranked) - top, sum(n for n, _ns, _c in ranked[top:])), ""]
    return "\n".join(out) + "\n"


def _namespace_overall(fires: list, top: int) -> list[str]:
    """The undated fallback (`--plain`, or no date in any line): totals by namespace only."""
    out = ["No fire carries a date, so there are no periods: totals only.", ""]
    for side in "mv":
        ranked = Counter(namespace(f.id) for f in fires if f.side == side).most_common(top)
        out += ["## Top namespaces: %s" % SIDES[side], ""]
        out += _table(["Namespace", "Fires"], [[ns, n] for ns, n in ranked]) + [""]
    return out


# --------------------------------------------------------------------------
# Command line
# --------------------------------------------------------------------------

def _default_vanilla() -> Path:
    import path_constants
    return Path(path_constants.base_game_path) / "game"


def _default_mod() -> Path:
    import path_constants
    return Path(path_constants.mod_deploy_target)


def start_folder(name: str, mod: Path) -> Path:
    """`1946` -> the folder scripts/deploy.sh writes that start into, beside the main mod's; else a folder as given."""
    return mod.parent / ("%s_%sStart" % (mod.name, name)) if re.fullmatch(r"\d{4}", name) else Path(name)


def snapshot_dates(args) -> list[str] | None:
    if args.snapshots == "none":
        return None
    if args.snapshots is not None:
        return [d.strip() for d in args.snapshots.split(",") if d.strip()]
    year = next((y for s in args.start for y in re.findall(r"(?:19|20)\d\d", Path(s).name)), None)
    return ["%s.%d" % (year, month) for month in (4, 7, 10, 12)] if year else [] if args.start else None


def _default_out() -> Path:
    import path_constants
    return Path(path_constants.mod_deploy_target).parent / "te_event_counter"


def _default_logs() -> Path:
    import path_constants
    return Path(path_constants.game_logs_path)


def _read(args) -> int:
    from event_fire_players import Players      # late: only this verb needs them
    from event_fire_reading import Reading
    from event_fire_trees import Trees
    if args.vanilla:
        mod = Path(args.mod) if args.mod else _default_mod()
        named = [("v", args.vanilla), ("m", mod), *(("s", start_folder(s, mod)) for s in args.start)]
    else:
        manifest = load_manifest(Path(args.counter) if args.counter else _default_out())
        named = [("v", manifest["vanilla"]), ("m", manifest["mod"]), *(("s", s) for s in manifest.get("starts", []))]
    trees = Trees([(side, Path(root)) for side, root in named])
    read = read_sources([Path(s) for s in args.sources] or [_default_logs()])
    text = Reading(trees, read, None if args.no_players else Players(trees)).markdown()
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print("written: %s" % args.out)
    else:
        print(text, end="")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="verb", required=True)
    out_help = ("the counter mod's folder (default: te_event_counter beside path_constants.mod_deploy_target). "
                "Never the deployed mod's own folder, and never inside the repo")

    p = sub.add_parser("instrument", help="write the counter mod: instrumented copies of every event file")
    p.add_argument("--vanilla", help="the game's game/ folder (default: path_constants.base_game_path + /game)")
    p.add_argument("--mod", help="the main mod's deployed folder (default: path_constants.mod_deploy_target). Not the "
                                 "repo: the deploy step writes scripted effects into their callers")
    p.add_argument("--start", action="append", default=[], metavar="1946|2026|FOLDER",
                   help="a start mod loaded after the main mod: its year, for the folder scripts/deploy.sh wrote "
                        "beside the main mod's, or a folder. Also logs journal entries and takes snapshots, as "
                        "--journal and --snapshots do")
    p.add_argument("--journal", action="store_true", help="log journal entries as they open too")
    p.add_argument("--snapshots", metavar="DATES", help="log what each country's player would find open, listed or "
                   "possible: right after the game starts, and in the months given (1946.4,1946.7). \"none\" for "
                   "no snapshot at all. Default with --start: April, July, October and December of its first year")
    p.add_argument("--out", help=out_help)
    p.add_argument("--countries", choices=sorted(COUNTRY_FILTERS), default="all",
                   help="whose fires are logged: all (default), players, or ranked (major powers and up)")
    p.add_argument("--plain", action="store_true",
                   help="log the id only, with no country and no date: the fallback if the game drops the full line")
    p.add_argument("--no-date", action="store_true", help="leave the game date out of the line")
    p.add_argument("--include-hidden", action="store_true", help="instrument hidden events too")

    p = sub.add_parser("remove", help="delete what instrument wrote")
    p.add_argument("--out", help=out_help)

    p = sub.add_parser("status", help="say which source files changed since the copies were made")
    p.add_argument("--out", help=out_help)

    p = sub.add_parser("follow", help="copy the counter's lines out of debug.log as the game writes them "
                                      "(the game keeps only about 3 MB of log); stop with Ctrl-C")
    p.add_argument("--logs", help="the game's logs folder (default: path_constants.game_logs_path)")
    p.add_argument("--capture", required=True, help="the file to append the lines to")
    p.add_argument("--interval", type=float, default=2.0, help="seconds between looks (default 2)")

    p = sub.add_parser("tabulate", help="turn a log into popups per country-year by side, period and namespace")
    p.add_argument("sources", nargs="*", help="log files (a capture, a fixture_debug.log) or logs folders, read "
                                              "in the order given (default: the game's logs folder)")
    p.add_argument("--period-years", type=int, default=25, help="length of a period, from 1836 (default 25)")
    p.add_argument("--periods", help="period start years instead, comma-separated (e.g. 1836,1936,2036)")
    p.add_argument("--tags", help="countries for the per-country table, comma-separated (default: the ten "
                                  "with the most fires)")
    p.add_argument("--top", type=int, default=20, help="namespaces listed per side (default 20)")
    p.add_argument("--out", help="write the report here instead of printing it")

    p = sub.add_parser("read", help="turn a log into a reading list: what each country got or could have got, with "
                                    "its English text, and what only a human player can get")
    p.add_argument("sources", nargs="*", help="log files or logs folders, oldest first (default: the game's logs)")
    p.add_argument("--counter", help="the counter mod's folder the game ran with: its manifest names the trees "
                                     "(default: as --out of the other verbs)")
    p.add_argument("--vanilla", help="read these trees instead of the manifest's: the game's game/ folder")
    p.add_argument("--mod", help="the main mod's folder, with --vanilla")
    p.add_argument("--start", action="append", default=[], help="a start mod's folder, with --vanilla")
    p.add_argument("--no-players", action="store_true", help="leave out the player-only list (half a minute)")
    p.add_argument("--out", help="write the list here instead of printing it")

    args = ap.parse_args(argv)
    try:
        if args.verb == "instrument":
            out = Path(args.out) if args.out else _default_out()
            vanilla = Path(args.vanilla) if args.vanilla else _default_vanilla()
            mod = Path(args.mod) if args.mod else _default_mod()
            starts = tuple(start_folder(s, mod) for s in args.start)
            manifest = instrument(vanilla, mod, out, countries=args.countries, plain=args.plain,
                                  date=not args.no_date, include_hidden=args.include_hidden, starts=starts,
                                  journal=args.journal or bool(starts), snapshots=snapshot_dates(args))
            c = manifest["counts"]
            print("%s: %d vanilla and %d mod event files; %d vanilla and %d mod events instrumented "
                  "(%d given an immediate), %d hidden left alone" % (
                      out, c.get("files_v", 0), c.get("files_m", 0), c.get("events_v", 0), c.get("events_m", 0),
                      c.get("immediate_added", 0), c.get("hidden_v", 0) + c.get("hidden_m", 0)))
            if starts:
                print("start mods: %d event files, %d events" % (c.get("files_s", 0), c.get("events_s", 0)))
            if manifest["options"]["journal"]:
                print("journal entries logged as they open: %d vanilla, %d mod, %d start mod" % (
                    c.get("journal_v", 0), c.get("journal_m", 0), c.get("journal_s", 0)))
            if manifest["snapshot"]:
                print("snapshots: %d checks a country, at the start%s; %d things left out (see %s)" % (
                    manifest["snapshot"]["checks"], "".join(", " + d for d in manifest["snapshot"]["dates"]),
                    len(manifest["snapshot"]["left_out"]), MANIFEST))
            if c.get("no_country"):
                print("%d events of a type with no known country link log `tag=?`: %s" % (
                    c["no_country"], ", ".join(t for t in manifest["types"]
                                               if t not in COUNTRY_TYPES and t not in OWNER_SCOPED)))
            return 0
        if args.verb == "remove":
            out = Path(args.out) if args.out else _default_out()
            print("%s: %d event files removed" % (out, remove(out)))
            return 0
        if args.verb == "status":
            out = Path(args.out) if args.out else _default_out()
            result = status(out)
            print(json.dumps(result, indent=1))
            return 1 if result["stale"] else 0
        if args.verb == "follow":
            logs = Path(args.logs) if args.logs else _default_logs()
            print("following %s/debug.log into %s; Ctrl-C to stop" % (logs, args.capture), flush=True)
            copied = follow(logs, Path(args.capture), interval=args.interval, out=sys.stdout)
            print("%d lines copied" % copied)
            return 0
        if args.verb == "read":
            return _read(args)
        sources = [Path(s) for s in args.sources] or [_default_logs()]
        missing = [str(s) for s in sources if not s.exists()]
        if missing:
            print("no such file or folder: %s" % ", ".join(missing), file=sys.stderr)
            return 2
        edges = [int(x) for x in args.periods.split(",")] if args.periods else None
        tags = [t.strip() for t in args.tags.split(",") if t.strip()] if args.tags else None
        report = tabulate(read_sources(sources), step=args.period_years, edges=edges, tags=tags, top=args.top)
        if args.out:
            Path(args.out).write_text(report, encoding="utf-8")
            print("written: %s" % args.out)
        else:
            print(report, end="")
        return 0
    except Refused as e:
        print("refused: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
