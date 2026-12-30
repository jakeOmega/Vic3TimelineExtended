#!/usr/bin/env python3
"""What the game reads when a playset stacks a start mod on the main mod on vanilla: events, journal entries,
decisions, on-actions and their text, from the trees in load order. `event_fire_counter.py` builds its snapshot and
its reading report on this; it has no command line of its own.

A tree is `(side, root)`: `v` the game's `game/` folder, `m` the main mod, `s` a start mod. As the game does, a file
is taken from the last tree that holds its relative path. Entries are parsed with `event_rate_report.parse`.
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import event_rate_report as rate  # noqa: E402

EVENT_ID = re.compile(r"^[\w\-]+\.\d+$")
COUNTRY_PULSE = re.compile(r"^on_(?:weekly|monthly|half_yearly|yearly|five_year|decade)_pulse_country(?:_elections)?$")
JOURNAL_PULSE = re.compile(r"^on_(?:weekly|monthly|yearly)_pulse$")
# Keys whose value names something to run, in an on-action or a journal entry's pulse.
POOL_KEYS = ("events", "random_events", "first_valid", "on_actions", "random_on_actions", "first_valid_on_action")
# A test only a human player's country passes, and one only an AI's does.
PLAYER_GATES = {("is_player", "yes"), ("is_ai", "no")}
AI_GATES = {("is_player", "no"), ("is_ai", "yes")}
TEXT_KEYS = frozenset({"title", "desc", "flavor", "text", "name", "localization", "localization_key"})
_LOC = re.compile(r'^\s*([\w.\-\']+):\d*\s*"(.*)"\s*(?:#.*)?$')
_REF = re.compile(r"\$([\w.\-]+)(?:\|[^$]*)?\$")


def strip_players(block: list) -> list:
    """`block` as a human player's country would meet it: each player test true, each AI test false."""
    out = []
    for key, op, val in block:
        if isinstance(val, list):
            out.append((key, op, strip_players(val)))
        elif (key, val) in PLAYER_GATES:
            out.append(("always", "=", "yes"))
        elif (key, val) in AI_GATES:
            out.append(("always", "=", "no"))
        else:
            out.append((key, op, val))
    return out


def render(block: list, indent: int = 0) -> str:
    """A parsed block as script again, one item a line (the engine dislikes very long lines)."""
    tab, out = "\t" * indent, []
    for key, op, val in block:
        head = tab if key is None else "%s%s " % (tab, key) if op is None else "%s%s %s " % (tab, key, op)
        if isinstance(val, list):
            out.append(head + ("{\n%s%s}" % (render(val, indent + 1), tab) if val else "{ }"))
        else:
            out.append((head + (val or "")).rstrip())
    return "\n".join(out) + "\n" if out else ""


def with_constants(block, constants: dict):
    """`block` with the file's own `@name` values written in."""
    def one(word):
        return constants.get(word, word) if isinstance(word, str) and word.startswith("@") else word
    return [(k, op, with_constants(v, constants) if isinstance(v, list) else one(v)) for k, op, v in block]


def walk(block: list, path: tuple = ()):
    """Every `(key, op, value, path)` of a block, at any depth; `path` is the enclosing `(key, block)` pairs."""
    for key, op, val in block:
        yield key, op, val, path
        if isinstance(val, list):
            yield from walk(val, path + ((key, val),))


def words(block: list):
    for key, _op, val, _path in walk(block):
        yield from (w for w in (key, val) if isinstance(w, str))


def missing_scopes(block: list, given: tuple = ()) -> set[str]:
    """The saved scopes a trigger reads and neither saves itself nor is `given`."""
    saved = {v for k, _op, v, _p in walk(block) if k in ("save_temporary_scope_as", "save_scope_as")}
    used = set(re.findall(r"scope:(\w+)", " ".join(words(block))))
    return used - saved - set(given)


def event_read_order(rels: list[str]) -> list[str]:
    """The order the game reads event files in: a folder's own folders before the files beside them, each from Z to A.
    It keeps the copy of a repeated id it reads last (companions/late_start_1946/events/00_*_retired_events.txt)."""
    here, folders = [], {}
    for rel in rels:
        head, slash, tail = rel.partition("/")
        folders.setdefault(head, []).append(tail) if slash else here.append(rel)
    out = []
    for name in sorted(folders, reverse=True):
        out += ["%s/%s" % (name, r) for r in event_read_order(folders[name])]
    return out + sorted(here, reverse=True)


@dataclass
class Entry:
    id: str
    side: str
    file: str
    block: list

    def get(self, key, default=None):
        return rate.get(self.block, key, default)

    @property
    def hidden(self) -> bool:
        return self.get("hidden") == "yes"


@dataclass
class PoolEvent:
    """An event a clock offers: a pulse on-action, or a journal entry's pulse while that entry is open."""
    id: str
    journal: str = ""                              # the entry whose pulse offers it, or ""
    routes: list = field(default_factory=list)     # per route, the on-actions' own triggers on the way


class Trees:
    def __init__(self, trees: list[tuple[str, Path]]):
        self.trees = [(side, Path(root)) for side, root in trees]

    def files(self, sub: str, suffix: str = ".txt") -> dict[str, tuple[str, Path]]:
        """Relative path (from `sub`) -> (side, path), the last tree's file where several hold it."""
        out = {}
        for side, root in self.trees:
            base = root / sub
            if base.is_dir():
                for path in base.rglob("*" + suffix):
                    if path.is_file():
                        out[path.relative_to(base).as_posix()] = (side, path)
        return out

    def _parsed(self, sub: str, order=sorted):
        files = self.files(sub)
        for rel in order(list(files)):
            side, path = files[rel]
            items = rate.parse(rate._read(str(path)))
            constants = {k: v for k, op, v in items if k and k.startswith("@") and op and isinstance(v, str)}
            for key, op, val in items:
                if key and op and isinstance(val, list):
                    yield side, "%s/%s" % (sub, rel), key, with_constants(val, constants) if constants else val

    @cached_property
    def events(self) -> dict[str, Entry]:
        return {key: Entry(key, side, rel, block)
                for side, rel, key, block in self._parsed("events", event_read_order) if EVENT_ID.match(key)}

    def _named(self, sub: str) -> dict[str, Entry]:
        """Entries by name: the first definition stands, `REPLACE:` takes its place, `INJECT:` adds to it."""
        out: dict[str, Entry] = {}
        for side, rel, key, block in self._parsed(sub):
            name = rate._DIRECTIVE.sub("", key)
            if "INJECT" in key[:len(key) - len(name)]:
                if name in out:
                    out[name].block += block
                elif "CREATE" in key:
                    out[name] = Entry(name, side, rel, block)
            elif name not in out or name != key:
                out[name] = Entry(name, side, rel, block)
        return out

    @cached_property
    def journal(self) -> dict[str, Entry]:
        return self._named("common/journal_entries")

    @cached_property
    def decisions(self) -> dict[str, Entry]:
        return self._named("common/decisions")

    @cached_property
    def contextless(self) -> set[str]:
        """Journal entries no country owns (`context = none`, their own or their group's)."""
        groups = {n: e.get("context") for n, e in self._named("common/journal_entry_groups").items()}
        return {n for n, e in self.journal.items() if (e.get("context") or groups.get(e.get("group"))) == "none"}

    @cached_property
    def on_actions(self) -> dict[str, list]:
        out: dict[str, list] = {}
        for _side, _rel, key, block in self._parsed("common/on_actions"):
            out.setdefault(key, []).append(block)
        return out

    # ---- the pools ---------------------------------------------------------

    def gates(self, name: str) -> list:
        """The triggers of an on-action. The game joins the blocks of one name, so a trigger in any of them holds for
        what every other block lists: the start mods close a vanilla pool with a second block, `always = no`."""
        return [t for block in self.on_actions[name] if (t := rate.get(block, "trigger"))]

    def _reach(self, block: list, gates: list, seen: frozenset, found: list) -> None:
        for key, _op, val in block:
            if key not in POOL_KEYS or not isinstance(val, list):
                continue
            for a, _o, b in val:
                for name in (a, b):
                    if not isinstance(name, str):
                        continue
                    if EVENT_ID.match(name):
                        found.append((name, gates))
                    elif name in self.on_actions and name not in seen:
                        inside = gates + self.gates(name)
                        for inner in self.on_actions[name]:
                            self._reach(inner, inside, seen | {name}, found)

    @cached_property
    def pools(self) -> dict[tuple[str, str], PoolEvent]:
        """(event, journal entry or "") -> the visible country events the clock offers a country."""
        out: dict[tuple[str, str], PoolEvent] = {}

        def add(found: list, journal: str) -> None:
            for eid, gates in found:
                event = self.events.get(eid)
                if event and not event.hidden and event.get("type", "country_event") == "country_event":
                    out.setdefault((eid, journal), PoolEvent(eid, journal)).routes.append(gates)

        for name, blocks in self.on_actions.items():
            if COUNTRY_PULSE.match(name):
                for block in blocks:
                    found: list = []
                    self._reach(block, self.gates(name), frozenset({name}), found)
                    add(found, "")
        for name, entry in self.journal.items():
            if name in self.contextless:
                continue
            for key, _op, val in entry.block:
                if key and JOURNAL_PULSE.match(key) and isinstance(val, list):
                    found = []
                    self._reach(val, [], frozenset(), found)
                    add(found, name)
        return out

    # ---- text --------------------------------------------------------------

    @cached_property
    def loc(self) -> dict[str, str]:
        out = {}
        for _side, root in self.trees:
            base = root / "localization" / "english"
            paths = sorted(base.rglob("*.yml"), key=lambda p: ("replace" in p.parts, p.as_posix()))
            for path in paths:
                for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
                    m = _LOC.match(line)
                    if m:
                        out[m.group(1)] = m.group(2)
        return out

    def text(self, key: str, depth: int = 0) -> str:
        """A key's English, with the `$keys$` in it filled in; the key itself when it has none."""
        raw = self.loc.get(rate.unquote(key))
        if raw is None:
            return rate.unquote(key)
        if depth < 4:
            raw = _REF.sub(lambda m: self.text(m.group(1), depth + 1) if m.group(1) in self.loc else m.group(0), raw)
        return raw.replace("\\n", " ").replace("#!", "").strip()

    def texts(self, value) -> list[str]:
        """Every text a `title`, `desc` or option `name` can show: one, or one per variant."""
        if isinstance(value, str):
            return [self.text(value)]
        found = []
        for key, _op, val, _path in walk(value or []):
            if key in TEXT_KEYS and isinstance(val, str):
                text = self.text(val)
                if text not in found:
                    found.append(text)
        return found
