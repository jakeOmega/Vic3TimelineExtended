#!/usr/bin/env python3
"""What the mod's overrides of vanilla entries silently drop.

    python3 vanilla_override_audit.py [--strict]
    python3 vanilla_override_audit.py --show building_power_plant   # what one entry loses, reviewed or not
    python3 vanilla_override_audit.py --accept     # record today's drops as looked at

A `REPLACE:` or bare copy restates vanilla's whole entry, and an `INJECT:` takes
the place of a field the engine doesn't add up. A line left out by accident logs
nothing: an INJECT into `wanted_army_size_script_value` left every AI country
wanting no army (PRs 2894 and 2980), and the mod's copy of an event lost to
vanilla's for weeks (PR 2983).

This compares vanilla's entries (the `vanilla_parsed/` snapshot) with the mod's
and names each line of vanilla's that is gone from the game. `REVIEWED_REL` lists the
ones a person has looked at; a drop not on it is a finding:

- `dropped`: vanilla has it, the mod's copy doesn't. Put it back, or `--accept`
  it. After a vanilla patch this is what vanilla added to an entry the mod copies.
- `losing-event`: an event with vanilla's id in a file the game reads after
  vanilla's. Of two events with one id it keeps the first.

A line whose value the mod changed is no drop. Lines are matched by the keys
that lead to them, so one that moved from a first `if` to a second still counts
as there. Scripted effects, triggers and on-actions are outside the snapshot.
"""
from __future__ import annotations

import os
import re
import sys
from collections import Counter
from dataclasses import dataclass, field, replace

from audit_common import cli_main
from path_constants import mod_path as MOD_PATH

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts", "analysis"))

REVIEWED_REL = os.path.join("docs", "engine", "vanilla_override_drops.txt")
_OPERATORS = frozenset(("=", "<", ">", "<=", ">=", "!=", "?=", "=="))
WHOLE_ENTRY = "(the whole entry)"


@dataclass(frozen=True)
class Flag:
    kind: str
    entry: str      # "script_values/wanted_army_size_script_value", or an event id
    line: str       # the vanilla line that is gone, or the losing file
    file: str       # the mod's file, under the mod
    exemption: dict | None = None

    @property
    def message(self) -> str:
        if self.kind == "losing-event":
            return f"{self.entry}: {self.line}"
        return f"{self.entry}: {self.line}  [{self.file}]"


@dataclass
class Result:
    flags: list = field(default_factory=list)
    gone_stale: list = field(default_factory=list)     # reviewed lines that are no drop any more
    overrides: int = 0

    @property
    def unreviewed(self) -> list:
        return [f for f in self.flags if not f.exemption]

    @property
    def exemptions(self) -> list:
        return [f for f in self.flags if f.exemption]

    @property
    def failed(self) -> bool:
        return bool(self.unreviewed or self.gone_stale)


# ------------------------------------------------------------ comparing entries

def _pairs(value):
    """The (operator, value) pairs a parsed field holds: a repeated key is a list of them."""
    if isinstance(value, list):
        return [p for v in value for p in _pairs(v)]
    if isinstance(value, tuple) and len(value) == 2 and value[0] in _OPERATORS:
        return [value]
    return [("=", value)]


def leaves(value, path=(), directives=False):
    """Yield (path, "= 5") for each line of a parsed entry; path is a tuple of keys.
    `directives` strips `REPLACE:` and the like off the top-level keys."""
    for op, inner in _pairs(value):
        if isinstance(inner, dict):
            if not inner:
                yield path, f"{op} {{}}"
            for key, sub in inner.items():
                yield from leaves(sub, path + (key.rpartition(":")[2] if directives and _is_directive(key) else key,))
        elif isinstance(inner, list):
            for item in inner:
                if isinstance(item, (dict, list, tuple)):
                    yield from leaves(item, path)
                else:
                    yield path, f"{op} {item}"
        else:
            yield path, f"{op} {inner}"


def _is_directive(key: str) -> bool:
    from external_mod_overlap import split_directive
    return split_directive(key)[0] is not None


def dropped(vanilla: list, mods: list) -> list[str]:
    """What is in the lines of `vanilla` and not in `mods` (both from
    `leaves`). A key whose line only changed value is not dropped; a block
    that is gone altogether is one line."""
    have_paths = Counter(p for p, _v in mods)
    prefixes = {p[:i] for p in have_paths for i in range(len(p) + 1)}
    left = Counter(mods)
    had = Counter(p for p, _v in vanilla)
    out, blocks = [], Counter()
    for path, text in vanilla:
        if left[path, text]:
            left[path, text] -= 1
            continue
        if path not in have_paths:
            missing = next(path[:i] for i in range(1, len(path) + 1) if path[:i] not in prefixes) \
                if path not in prefixes else path
            if missing != path or had[path] > 1:
                blocks[missing] += 1
                continue
        elif had[path] <= have_paths[path]:
            continue
        out.append(f"{' > '.join(path)} {text}")
    for path, count in blocks.items():
        out.append(f"{' > '.join(path)} ({count} line{'s' * (count > 1)})")
    return sorted(out)


def _text(value) -> str:
    """A parsed value as script on one line, for `inject_field_kind`."""
    if isinstance(value, dict):
        return "{ " + " ".join(f"{k} {op} {_text(v)}" for k, sub in value.items() for op, v in _pairs(sub)) + " }"
    if isinstance(value, list):
        return "{ " + " ".join(_text(v) for v in value) + " }"
    if isinstance(value, tuple) and len(value) == 2:
        return _text(value[1])
    return str(value)


def _fields(value) -> dict:
    """An entry's {key: value}, or {} for one that is no block."""
    body = _pairs(value)[0][1]
    return body if isinstance(body, dict) else {}


def _replaced_fields(group: str, vanilla: dict, block: dict) -> dict:
    """{field: the mod's value} for each field of an INJECT block that takes vanilla's place."""
    from external_mod_overlap import split_directive
    from vanilla_patch_diff import REPLACED, inject_field_kind

    out = {}
    for raw, value in block.items():
        directive, name = split_directive(raw)
        if name not in vanilla:
            continue
        theirs = [_text(v) for _op, v in _pairs(vanilla[name])]
        if any(inject_field_kind(group, name, _text(v), theirs, directive)[0] == REPLACED
               for _op, v in _pairs(value)):
            out[name] = value
    return out


# ----------------------------------------------------------------- the two scans

def scan_entries(root: str, tables: dict, folders: dict) -> tuple[list[Flag], int]:
    """(a flag per vanilla line the mod's overrides drop, how many overrides).
    `tables` is {entity type: vanilla's EntityTable}, `folders` {entity type:
    the mod's folder}."""
    from external_mod_overlap import INJECT_DIRECTIVES, split_directive
    from mod_state import EntityTable, iter_script_files, merge_in_load_order, parser_for

    flags, count = [], 0
    for kind, vanilla in tables.items():
        folder = folders.get(kind)
        if not folder or not os.path.isdir(folder):
            continue
        group = os.path.basename(folder.rstrip("/\\"))
        blocks: dict = {}       # vanilla key -> [(directive, value, file)]
        bare, shipped = [], set()
        for path in iter_script_files(folder):
            parser = parser_for(kind)
            parser.parse_file(path, apply_directives=False)
            rel = os.path.relpath(path, folder).replace(os.sep, "/")
            shipped.add(rel.casefold())
            own = {}
            for raw, value in parser.data.items():
                directive, key = split_directive(raw)
                if key in vanilla:
                    blocks.setdefault(key, []).append((directive, value, os.path.relpath(path, root).replace(os.sep, "/")))
                    if directive is None:
                        own[key] = value
            bare.append((rel, own))
        touched = EntityTable({k: vanilla[k] for k in blocks}, vanilla.files)
        kept = merge_in_load_order(kind, touched, bare)
        for key, found in blocks.items():
            whole = [b for b in found if b[0] not in INJECT_DIRECTIVES
                     and (b[0] is not None or kept.get(key) is not vanilla[key])]
            injects = [b for b in found if b[0] in INJECT_DIRECTIVES]
            count += len(whole) + len(injects)
            before = list(leaves(vanilla[key]))
            if whole or group == "script_values" and injects:
                after = [leaf for _d, value, _f in whole + injects for leaf in leaves(value, directives=True)]
                if whole and group != "script_values" and all(d is None for d, _v, _f in whole):
                    # An INJECT lands on a bare copy as it does on vanilla's entry, so a field
                    # it replaces is the INJECT's, whatever the copy says there
                    for _d, value, _f in injects:
                        mine = _replaced_fields(group, _fields(whole[-1][1]), _fields(value))
                        after = [leaf for leaf in after if leaf[0][:1] not in {(name,) for name in mine}]
                        after += [leaf for name, field_value in mine.items() for leaf in leaves(field_value, (name,))]
                lines, file = dropped(before, after), (whole or injects)[-1][2]
            else:
                lines, file = [], ""
                for _d, value, where in injects:
                    for name, mine in _replaced_fields(group, _fields(vanilla[key]), _fields(value)).items():
                        gone = dropped([b for b in before if b[0][:1] == (name,)], list(leaves(mine, (name,))))
                        lines, file = lines + gone, where if gone else file
            flags += [Flag("dropped", f"{group}/{key}", line, file) for line in sorted(set(lines))]
        for key, file in vanilla.files.items():
            if file.casefold() in shipped and key not in blocks and key in vanilla:
                flags.append(Flag("dropped", f"{group}/{key}", WHOLE_ENTRY,
                                  f"{os.path.relpath(folder, root).replace(os.sep, '/')}/{file}"))
    return flags, count


def scan_events(root: str, vanilla_ids: set, vanilla_files: dict) -> list[Flag]:
    """The mod's events that carry a vanilla id and lose to vanilla's copy.
    `vanilla_files` is {namespace: [its files under `events/`]}."""
    folder = os.path.join(root, "events")
    out = []
    for at, _dirs, names in os.walk(folder):
        for name in sorted(names):
            if not name.endswith(".txt"):
                continue
            path = os.path.join(at, name)
            rel = os.path.relpath(path, folder).replace(os.sep, "/")
            with open(path, encoding="utf-8-sig") as fh:
                ids = _EVENT.findall(fh.read())
            for event in ids:
                if event not in vanilla_ids:
                    continue
                first = min(vanilla_files.get(event.split(".")[0], ()), key=_event_order, default=None)
                if first is not None and rel != first and _event_order(rel) > _event_order(first):
                    out.append(Flag("losing-event", event,
                                    f"events/{rel} is read after vanilla's {first}, whose copy the game keeps; "
                                    "name the file so it sorts first (`00_te_...`)", f"events/{rel}"))
    return out


_EVENT = re.compile(r"^(\w+\.\d+)\s*=\s*\{", re.M)


def _event_order(rel: str):
    """The order the game lists event files in: `events/` itself from A to Z, then its folders."""
    return ("/" in rel, rel)


# --------------------------------------------------------------- the reviewed list

def read_reviewed(root: str) -> dict:
    """{"group/key: line": the note after it, or ""}."""
    out = {}
    try:
        with open(os.path.join(root, REVIEWED_REL), encoding="utf-8") as fh:
            for raw in fh:
                if raw.strip() and not raw.startswith("#"):
                    line, _hash, note = raw.rstrip("\n").partition("  # ")
                    out[line] = note
    except FileNotFoundError:
        pass
    return out


def write_reviewed(root: str, result: Result) -> None:
    notes = read_reviewed(root)
    lines = sorted({f"{f.entry}: {f.line}" for f in result.flags if f.kind == "dropped"})
    with open(os.path.join(root, REVIEWED_REL), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(_HEADER + "".join(line + (f"  # {notes[line]}" if notes.get(line) else "") + "\n"
                                   for line in lines))


_HEADER = """\
# Lines of vanilla's entries that the mod's REPLACE, INJECT or bare copy leaves out, each looked at and meant.
# Written by `python3 vanilla_override_audit.py --accept`. A note after two spaces and a `#` is kept.
"""


def audit(root: str = MOD_PATH) -> Result:
    import vanilla_parsed
    from dangling_name_audit import load_catalog
    from mod_state import VANILLA_COMMON_DIRS, entity_paths

    tables = vanilla_parsed.load_tables(VANILLA_COMMON_DIRS, os.path.join(root, "vanilla_parsed"))
    flags, count = scan_entries(root, tables, entity_paths(os.path.join(root, "_no_game_"), root)[1])
    catalog = load_catalog(root)
    files: dict = {}
    for row in catalog.get("event file", ()):
        namespace, _colon, file = row.partition(":")
        files.setdefault(namespace, []).append(file)
    flags += scan_events(root, catalog.get("event", set()), files)
    reviewed = read_reviewed(root)
    out = Result(overrides=count)
    for f in flags:
        text = f"{f.entry}: {f.line}"
        known = f.kind == "dropped" and text in reviewed
        out.flags.append(replace(f, exemption={"rationale": reviewed[text]}) if known else f)
    out.gone_stale = sorted(set(reviewed) - {f"{f.entry}: {f.line}" for f in flags})
    return out


def render(result: Result, show: str | None = None) -> str:
    if show:
        rows = [f"{'reviewed' if f.exemption else 'new     '} {f.message}" for f in result.flags
                if f.entry.rpartition("/")[2] == show]
        return "\n".join(rows) or f"{show}: the mod drops nothing of vanilla's."
    rows = [f"{f.kind}: {f.message}" for f in result.unreviewed]
    rows += [f"stale: {line}: in {REVIEWED_REL}, but no longer dropped" for line in result.gone_stale]
    if rows:
        rows.append("Put a line back where the override lost it by accident. For the rest, and for stale lines, run "
                    f"`python3 vanilla_override_audit.py --accept` and commit {REVIEWED_REL}.")
    return "\n".join([*rows, f"{len(result.unreviewed)} unreviewed, {len(result.exemptions)} reviewed, "
                             f"{len(result.gone_stale)} stale, {result.overrides} overrides checked."])


def main(argv=None) -> int:
    def options(parser):
        parser.add_argument("--accept", action="store_true", help="record today's drops as looked at")
        parser.add_argument("--show", metavar="KEY", help="what one vanilla entry loses, reviewed or not")

    def run(args):
        result = audit()
        if args.accept:
            write_reviewed(MOD_PATH, result)
            result = audit()
        return result

    return cli_main(run, lambda result, args: render(result, args.show), argv=argv, add_arguments=options,
                    description="What the mod's overrides of vanilla entries silently drop.")


if __name__ == "__main__":
    raise SystemExit(main())
