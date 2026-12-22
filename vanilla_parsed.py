"""Committed, pre-parsed vanilla game data for ModState (`vanilla_parsed/`).

ModState's vanilla half — every entity type in mod_state.VANILLA_COMMON_DIRS
plus the English localization dict — is a pure function of the installed game
files and the parser. Rebuilding it on every mod_state_server start re-reads
~800 vanilla files and needs a Victoria 3 install. This module writes that
parse to `vanilla_parsed/` as JSON once per vanilla patch, and loads it back
in about a second, so:

  * a machine with no game install (cloud sessions, CI) still gets the full
    vanilla view from `ModState`, the server's entity endpoints, and every
    audit that reads `ms.base_parsers` / vanilla loc;
  * a machine WITH the game skips the vanilla parse whenever the snapshot is
    fresh (same game version, same source-file inventory, same parser).

Layout (all JSON, pretty-printed so a vanilla bump diffs line by line):

    vanilla_parsed/
        manifest.json                 version, parser fingerprint, per-type
                                      counts, every source file's size+sha256
        common/<entity_type>.json     one file per entity type
        common_files.json             which vanilla file each key comes from,
                                      {entity type: {file under the type's
                                      directory: [keys]}} (#1191: the engine
                                      orders vanilla's and the mod's files in
                                      one list by name)
        history/states.json           who owns each state at game start
                                      (state_history.parse_dir, #901)
        history/countries.json        each tag's starting laws, techs and
                                      the rest of its history block
                                      (country_history.parse_dir, #1628)
        defines.json                  the engine defines, merged leaf by
                                      leaf (game_defines.parse_dir, #1879)
        lookup/<entity_type>.json     types kept for lookup by name only
                                      (mod_state.VANILLA_LOOKUP_DIRS, #1860):
                                      {name: {"file", "body"}}, one line each
        localization_english.json     vanilla English loc {key: value}
        localization_english_files.json
                                      each loc key's source file,
                                      {file under the loc dir: [keys]}
        localization_engine_english_keys.json
                                      the engine libraries' English loc keys
                                      (jomini/, clausewitz/), sorted: the game
                                      loads them beside its own, and a mod key
                                      sharing one's hash loses a string

Value encoding: the parser produces str, dict (str keys), list, and 2-tuples
`(operator, value)`. JSON has no tuple, so a tuple is written as a JSON array
whose FIRST element is the operator (`["=", "yes"]`). A parsed list never
starts with an operator token — the parser classifies any `{ }` block with a
top-level operator as a dict — and `build` asserts an exact round trip
(tuples stay tuples, lists stay lists) before writing anything.

Freshness (`check`) compares, in order: snapshot format version, the parser
fingerprint (source of the code that turns vanilla files into ModState data),
the set of entity types and their directories (and that the lookup types,
the state and country histories and the defines are there), the game files'
version
(launcher-settings.json `rawVersion`, or a vanilla clone's HEAD subject), and
the source-file inventory — path +
size in the fast mode the server uses at startup, path + sha256 with
`full=True`. The fast mode would miss a same-size edit that ships without a
version bump; `python3 vanilla_parsed.py check --full` covers that.

CLI (run on the machine with the game installed; paths from path_constants):

    python3 vanilla_parsed.py build              # (re)write vanilla_parsed/
    python3 vanilla_parsed.py check [--full]     # exit 1 if stale
    python3 vanilla_parsed.py info               # print the manifest summary

`build --game-root DIR` builds from another vanilla tree with the same
`game/...` layout (e.g. the vic3 git clone); pass `--game-version` when DIR
has no launcher/launcher-settings.json and is not a git clone whose HEAD
subject names the version. Workflow: docs/guides/python_tools.md.
"""
from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

import country_history
import game_defines
import mod_state
import paradox_file_parser
import state_history
from mod_state import (
    VANILLA_COMMON_DIRS,
    VANILLA_LOOKUP_DIRS,
    EntityTable,
    ModState,
    iter_loc_files,
    iter_script_files,
    parser_for,
)

FORMAT_VERSION = 1

_REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DIR = os.path.join(_REPO_ROOT, "vanilla_parsed")
MANIFEST = "manifest.json"
COMMON_FILES_FILE = "common_files.json"
LOC_FILE = "localization_english.json"
LOC_REL_DIR = "game/localization/english"
# Each loc key's source file, relative to the game root: the corpus style report
# (scripts/analysis/loc_corpus.py) groups vanilla's non-event text by file.
LOC_FILES_FILE = "localization_english_files.json"
# The engine libraries' English loc (the Paradox account screens, the engine's own panels): the game loads these keys
# beside game/localization, so a mod key whose hash one of them shares loses a string (test_loc_hash_collisions.py;
# te_la_gm_sum_site and the account screen's POPS_LOGIN_RESET_PASSWORD_EMAIL_SENT, 2026-12-13). Keys only.
ENGINE_LOC_FILE = "localization_engine_english_keys.json"
ENGINE_LOC_REL_DIRS = ("jomini/localization", "clausewitz/localization")
COMMON_REL_DIR = "game/common"
# The start map (#901). Its files are effect scripts that ModState's top-level
# merge cannot hold, so state_history reads them and the snapshot keeps its
# result beside the entity types.
STATE_HISTORY_REL_DIR = "game/" + state_history.REL_DIR
STATE_HISTORY_FILE = "history/states.json"
# Each tag's history block (#1628), the same kind of effect script.
COUNTRY_HISTORY_REL_DIR = "game/" + country_history.REL_DIR
COUNTRY_HISTORY_FILE = "history/countries.json"
# The engine defines (#1879), merged leaf by leaf as the engine does.
DEFINES_REL_DIR = "game/" + game_defines.REL_DIR
DEFINES_FILE = "defines.json"
# VANILLA_LOOKUP_DIRS' tables (#1860), one file per type.
LOOKUP_DIR = "lookup"

_OPERATORS = frozenset(paradox_file_parser.conditional_tokens)


# ---------------------------------------------------------------------------
# Value encoding
# ---------------------------------------------------------------------------

def encode(value):
    """Parser value -> JSON-able value (tuples become operator-first arrays)."""
    if isinstance(value, tuple):
        return [encode(v) for v in value]
    if isinstance(value, dict):
        return {k: encode(v) for k, v in value.items()}
    if isinstance(value, list):
        return [encode(v) for v in value]
    return value


def decode(value):
    """Inverse of `encode`: an array whose first element is an operator token
    is a parser tuple; any other array is a list."""
    if isinstance(value, list):
        if value and isinstance(value[0], str) and value[0] in _OPERATORS:
            return tuple(decode(v) for v in value)
        return [decode(v) for v in value]
    if isinstance(value, dict):
        return {k: decode(v) for k, v in value.items()}
    return value


def _strict_equal(a, b) -> bool:
    """Structural equality that, unlike ==, tells a tuple from a list."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_strict_equal(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_strict_equal(x, y) for x, y in zip(a, b))
    return a == b


def _dumps(obj) -> str:
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def _dumps_lines(table: dict) -> str:
    """JSON with one line per top-level key, compact within it: the lookup
    tables are about 2.5 times smaller than pretty-printed, and a vanilla
    bump still diffs entry by entry."""
    if not table:
        return "{}\n"
    rows = [
        json.dumps(key, ensure_ascii=False) + ": "
        + json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        for key, value in table.items()
    ]
    return "{\n" + ",\n".join(rows) + "\n}\n"


# ---------------------------------------------------------------------------
# Fingerprints and inventories
# ---------------------------------------------------------------------------

def parser_fingerprint() -> str:
    """sha256 over the code that turns vanilla files into ModState data: all of
    paradox_file_parser.py plus the ModState file-walking / loc-reading
    functions, the readers of the state and country histories and the
    defines, and the lookup-table reader (not the histories' lookups, which
    run on the stored data). Any edit there (comments included) marks the snapshot stale —
    a false positive costs one rebuild, a false negative serves a parse the
    current parser would not produce."""
    h = hashlib.sha256()
    parts = [inspect.getsource(paradox_file_parser)]
    parts += [
        inspect.getsource(fn)
        for fn in (
            mod_state.split_loc_line,
            mod_state.parse_loc_line,
            mod_state.iter_script_files,
            mod_state.iter_loc_files,
            ModState.add_localization,
            ModState.load_vanilla_directory,
            ModState._parse_directory,
            ModState.parse_mod_file,
            mod_state.merge_in_load_order,
            state_history._unquote,
            state_history._entries,
            state_history._raw_parse,
            state_history._strip_scope,
            state_history.province_id,
            state_history._new_record,
            state_history._add_state,
            state_history.parse_text,
            state_history.source_files,
            state_history.parse_dir,
            country_history.render,
            country_history.render_value,
            country_history._body_text,
            country_history._add,
            country_history._add_effects,
            country_history._pairs,
            country_history.parse_text,
            country_history.source_files,
            country_history.parse_dir,
            game_defines.parse_text,
            game_defines._leaf,
            game_defines.source_files,
            game_defines.parse_files,
            game_defines.merge,
            game_defines.parse_dir,
            lookup_table,
        )
    ]
    for part in parts:
        h.update(part.replace("\r\n", "\n").encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()[:16]


def _entity_dirs(game_root: str) -> dict[str, str]:
    """{entity_type: absolute dir} for the vanilla tree at `game_root`."""
    return {
        et: os.path.join(game_root, *COMMON_REL_DIR.split("/"), *rel.split("/"))
        for et, rel in VANILLA_COMMON_DIRS.items()
    }


def _state_history_dir(game_root: str) -> str:
    return os.path.join(game_root, *STATE_HISTORY_REL_DIR.split("/"))


def _country_history_dir(game_root: str) -> str:
    return os.path.join(game_root, *COUNTRY_HISTORY_REL_DIR.split("/"))


def _defines_dir(game_root: str) -> str:
    return os.path.join(game_root, *DEFINES_REL_DIR.split("/"))


def _lookup_dirs(game_root: str) -> dict[str, str]:
    """{lookup type: absolute dir} for the vanilla tree at `game_root`."""
    return {
        et: os.path.join(game_root, *COMMON_REL_DIR.split("/"), *rel.split("/"))
        for et, rel in VANILLA_LOOKUP_DIRS.items()
    }


def lookup_table(dir_path: str, entity_type: str) -> tuple[dict, list[dict]]:
    """({name: {"file": path under dir_path, "body": parsed}}, failures) for a
    VANILLA_LOOKUP_DIRS type: every top-level key of every file, parsed as
    ModState parses a file, the last file in name order winning a key two
    define. `failures` are the files that did not parse, as
    [{"file", "error"}]. A missing directory is an empty table."""
    table: dict = {}
    failures: list[dict] = []
    if not os.path.isdir(dir_path):
        return table, failures
    for path in iter_script_files(dir_path):
        parser = parser_for(entity_type)
        try:
            parser.parse_file(path)
        except Exception as e:  # noqa: BLE001 — recorded, as ModState does
            failures.append({"file": path, "error": f"{type(e).__name__}: {e}"})
            continue
        rel = os.path.relpath(path, dir_path).replace(os.sep, "/")
        for name, body in parser.data.items():
            table[name] = {"file": rel, "body": body}
    return table, failures


def _rel(path: str, game_root: str) -> str:
    return os.path.relpath(path, game_root).replace(os.sep, "/")


def _source_files(game_root: str) -> list[str]:
    """Every file the snapshot is built from — exactly the files a live
    ModState load reads — as absolute paths."""
    files = []
    for d in _entity_dirs(game_root).values():
        if os.path.isdir(d):
            files.extend(iter_script_files(d))
    for d in _lookup_dirs(game_root).values():
        if os.path.isdir(d):
            files.extend(iter_script_files(d))
    files.extend(state_history.source_files(_state_history_dir(game_root)))
    files.extend(country_history.source_files(_country_history_dir(game_root)))
    files.extend(game_defines.source_files(_defines_dir(game_root)))
    loc_dir = os.path.join(game_root, *LOC_REL_DIR.split("/"))
    if os.path.isdir(loc_dir):
        files.extend(iter_loc_files(loc_dir))
    files.extend(_engine_loc_files(game_root))
    return files


def _engine_loc_files(game_root: str) -> list[str]:
    """The engine libraries' English loc files (ENGINE_LOC_REL_DIRS), sorted, as absolute paths."""
    out = []
    for rel in ENGINE_LOC_REL_DIRS:
        top = os.path.join(game_root, *rel.split("/"))
        for dirpath, _dirs, names in os.walk(top):
            out.extend(os.path.join(dirpath, n) for n in names if n.endswith("_l_english.yml"))
    return sorted(out)


def engine_loc_keys(game_root: str) -> list[str]:
    """Every key of the engine libraries' English loc files, sorted."""
    keys = set()
    for path in _engine_loc_files(game_root):
        with open(path, "r", encoding="utf-8-sig") as f:
            keys.update(key for key, _value in mod_state.iter_loc_lines(f.read()))
    return sorted(keys)


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _inventory(game_root: str, *, hashes: bool) -> dict[str, dict]:
    inv = {}
    for path in _source_files(game_root):
        entry = {"size": os.path.getsize(path)}
        if hashes:
            entry["sha256"] = _sha256(path)
        inv[_rel(path, game_root)] = entry
    return dict(sorted(inv.items()))


def live_game_version(game_root: str) -> Optional[str]:
    """`rawVersion` from <game_root>/launcher/launcher-settings.json, or None."""
    path = os.path.join(game_root, "launcher", "launcher-settings.json")
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            v = json.load(f).get("rawVersion")
    except (OSError, ValueError, AttributeError):
        return None
    return v if isinstance(v, str) and v else None


def _git_head_version(game_root: str) -> Optional[str]:
    """Version token from the HEAD commit subject of a vanilla git clone whose
    commits follow the "1.13.9 (Matcha)" convention, or None."""
    if not os.path.isdir(os.path.join(game_root, ".git")):
        return None
    try:
        subject = subprocess.run(
            ["git", "-C", game_root, "log", "-1", "--format=%s"],
            capture_output=True, text=True, timeout=10, check=True,
        ).stdout.strip()
    except (subprocess.SubprocessError, OSError):
        return None
    m = re.findall(r"\d+\.\d+(?:\.\d+)?", subject)
    return m[0] if m else None


def game_files_version(game_root: str) -> Optional[str]:
    """Version of the vanilla tree at `game_root`: launcher-settings.json
    `rawVersion` (an install), else the HEAD subject of a vanilla git clone."""
    return live_game_version(game_root) or _git_head_version(game_root)


def version_key(version: Optional[str]) -> tuple:
    """Sortable key for "1.13.9"-style versions; () when unparseable."""
    try:
        return tuple(int(p) for p in (version or "").split("."))
    except ValueError:
        return ()


def _slug(entity_type: str) -> str:
    return entity_type.lower().replace(" ", "_")


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def build(game_root: str, out_dir: str = DEFAULT_DIR, *,
          game_version: Optional[str] = None) -> dict:
    """Parse the vanilla tree at `game_root` exactly as a live ModState load
    does and write the snapshot to `out_dir`. Returns the manifest.

    Writes nothing if the round trip check fails. Leaves an existing snapshot
    untouched (including its `built_at`) when the rebuild would not change any
    data, so re-running on an unchanged install produces no diff."""
    common = os.path.join(game_root, *COMMON_REL_DIR.split("/"))
    if not os.path.isdir(common):
        raise FileNotFoundError(f"no vanilla {COMMON_REL_DIR}/ under {game_root}")
    version_source = "argument"
    if game_version is None:
        game_version, version_source = live_game_version(game_root), "launcher-settings.json"
    if game_version is None:
        game_version, version_source = _git_head_version(game_root), "git HEAD subject"
    if game_version is None:
        raise ValueError(
            f"cannot tell the game version of {game_root} (no "
            "launcher/launcher-settings.json, not a versioned git clone); "
            "pass --game-version"
        )

    entity_dirs = _entity_dirs(game_root)
    ms = ModState(entity_dirs, {})
    loc_dir = os.path.join(game_root, *LOC_REL_DIR.split("/"))
    loc_files: dict[str, str] = {}
    if os.path.isdir(loc_dir):
        ms.add_localization(loc_dir)
        # The same files in the same order as add_localization, so a key defined twice
        # records the file whose value won.
        for path in mod_state.iter_loc_files(loc_dir):
            with open(path, "r", encoding="utf-8") as f:
                for key, _value in mod_state.iter_loc_lines(f.read()):
                    loc_files[key] = _rel(path, game_root)

    files: dict[str, str] = {}
    entity_types = {}
    common_files: dict[str, dict] = {}
    for et in VANILLA_COMMON_DIRS:
        table = ms.base_parsers[et].data
        data = dict(table)
        by_path: dict[str, list[str]] = {}
        for key, rel in getattr(table, "files", {}).items():
            by_path.setdefault(rel, []).append(key)
        common_files[et] = dict(sorted(by_path.items()))
        text = _dumps(encode(data))
        if not _strict_equal(decode(json.loads(text)), data):
            raise AssertionError(f"{et}: parsed data does not survive the JSON round trip")
        rel_file = f"common/{_slug(et)}.json"
        files[rel_file] = text
        entity_types[et] = {
            "dir": _rel(entity_dirs[et], game_root),
            "file": rel_file,
            "entities": len(data),
        }
    files[COMMON_FILES_FILE] = _dumps(common_files)
    lookup_types = {}
    for et, d in _lookup_dirs(game_root).items():
        table, failures = lookup_table(d, et)
        text = _dumps_lines(encode(table))
        if not _strict_equal(decode(json.loads(text)), table):
            raise AssertionError(f"{et}: parsed data does not survive the JSON round trip")
        rel_file = f"{LOOKUP_DIR}/{_slug(et)}.json"
        files[rel_file] = text
        lookup_types[et] = {
            "dir": _rel(d, game_root),
            "file": rel_file,
            "entities": len(table),
            "parse_failures": [
                {"file": _rel(f["file"], game_root), "error": f["error"]} for f in failures
            ],
        }
    files[LOC_FILE] = _dumps(ms.localization)
    # Stored inverted, {file under the loc dir: [keys]}, so the path is written once per file.
    by_file: dict[str, list[str]] = {}
    loc_prefix = LOC_REL_DIR + "/"
    for key, rel in loc_files.items():
        by_file.setdefault(rel[len(loc_prefix):] if rel.startswith(loc_prefix) else rel, []).append(key)
    files[LOC_FILES_FILE] = _dumps({f: sorted(keys) for f, keys in sorted(by_file.items())})
    engine_keys = engine_loc_keys(game_root)
    files[ENGINE_LOC_FILE] = _dumps(engine_keys)
    # Plain strings, lists and dicts: nothing for the tuple encoding to do.
    history = state_history.parse_dir(_state_history_dir(game_root))
    files[STATE_HISTORY_FILE] = _dumps(history)
    countries = country_history.parse_dir(_country_history_dir(game_root))
    files[COUNTRY_HISTORY_FILE] = _dumps(countries)
    defines = game_defines.parse_dir(_defines_dir(game_root))
    files[DEFINES_FILE] = _dumps(defines)

    manifest = {
        "format_version": FORMAT_VERSION,
        "game_version": game_version,
        "game_version_source": version_source,
        "parser_fingerprint": parser_fingerprint(),
        "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "entity_types": entity_types,
        "entity_files": {"file": COMMON_FILES_FILE},
        "lookup_types": lookup_types,
        "localization": {
            "dir": LOC_REL_DIR,
            "file": LOC_FILE,
            "keys": len(ms.localization),
        },
        "localization_files": {
            "dir": LOC_REL_DIR,
            "file": LOC_FILES_FILE,
            "keys": len(loc_files),
        },
        "localization_engine": {
            "dirs": list(ENGINE_LOC_REL_DIRS),
            "file": ENGINE_LOC_FILE,
            "keys": len(engine_keys),
        },
        "state_history": {
            "dir": STATE_HISTORY_REL_DIR,
            "file": STATE_HISTORY_FILE,
            "files": len(history),
            **state_history.summary(state_history.merge(history)),
        },
        "country_history": {
            "dir": COUNTRY_HISTORY_REL_DIR,
            "file": COUNTRY_HISTORY_FILE,
            "files": len(countries),
            **country_history.summary(country_history.merge(countries)),
        },
        "defines": {
            "dir": DEFINES_REL_DIR,
            "file": DEFINES_FILE,
            "namespaces": sum(1 for v in defines.values() if isinstance(v, dict)),
            "leaves": game_defines.leaf_count(defines),
        },
        "parse_failures": [
            {"file": _rel(f["file"], game_root), "error": f["error"]}
            for f in ms.parse_failures
        ],
        "sources": _inventory(game_root, hashes=True),
    }

    old = read_manifest(out_dir)
    if old is not None and _same_build(old, manifest) and all(
        _read_text(os.path.join(out_dir, rel)) == text for rel, text in files.items()
    ):
        return old

    for rel in files:
        os.makedirs(os.path.dirname(os.path.join(out_dir, rel)), exist_ok=True)
    for rel, text in files.items():
        _write_atomic(os.path.join(out_dir, rel), text)
    keep = set(files)
    for sub in ("common", LOOKUP_DIR):
        if not os.path.isdir(os.path.join(out_dir, sub)):
            continue
        for name in os.listdir(os.path.join(out_dir, sub)):
            if f"{sub}/{name}" not in keep and name.endswith(".json"):
                os.remove(os.path.join(out_dir, sub, name))
    # Manifest last: a snapshot whose manifest is written is complete.
    _write_atomic(os.path.join(out_dir, MANIFEST), _dumps(manifest))
    return manifest


def _same_build(a: dict, b: dict) -> bool:
    strip = lambda m: {k: v for k, v in m.items() if k != "built_at"}  # noqa: E731
    return strip(a) == strip(b)


def _read_text(path: str) -> Optional[str]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def _write_atomic(path: str, text: str) -> None:
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


# ---------------------------------------------------------------------------
# Load
# ---------------------------------------------------------------------------

@dataclass
class Snapshot:
    manifest: dict
    data: dict            # {entity_type: EntityTable}, ready for ModState(vanilla_data=)
    localization: dict    # vanilla English loc {key: value}
    # state_history.parse_dir's table for vanilla, {file name: {state: record}};
    # None for a snapshot built before the start map was added.
    state_history: Optional[dict] = None

    @property
    def parse_failures(self) -> list[dict]:
        """Vanilla files the build skipped, in ModState.parse_failures shape."""
        return [
            {"file": f["file"], "error": f["error"], "source": "vanilla"}
            for f in self.manifest.get("parse_failures", [])
        ]


def read_manifest(snapshot_dir: str) -> Optional[dict]:
    text = _read_text(os.path.join(snapshot_dir, MANIFEST))
    if text is None:
        return None
    try:
        return json.loads(text)
    except ValueError:
        return None


def exists(snapshot_dir: str = DEFAULT_DIR) -> bool:
    return read_manifest(snapshot_dir) is not None


def load(snapshot_dir: str = DEFAULT_DIR) -> Snapshot:
    """Read the snapshot. Raises FileNotFoundError when there is none and
    ValueError when it was written in another format version."""
    manifest = read_manifest(snapshot_dir)
    if manifest is None:
        raise FileNotFoundError(f"no vanilla snapshot at {snapshot_dir}")
    if manifest.get("format_version") != FORMAT_VERSION:
        raise ValueError(
            f"vanilla snapshot format {manifest.get('format_version')!r} != "
            f"{FORMAT_VERSION}; rebuild with `python3 vanilla_parsed.py build`"
        )
    data = load_tables(manifest["entity_types"], snapshot_dir)
    with open(os.path.join(snapshot_dir, manifest["localization"]["file"]),
              "r", encoding="utf-8") as f:
        localization = json.load(f)
    return Snapshot(manifest=manifest, data=data, localization=localization,
                    state_history=load_state_history(snapshot_dir, manifest=manifest))


def load_tables(entity_types, snapshot_dir: str = DEFAULT_DIR) -> dict:
    """{entity type: EntityTable} for `entity_types` alone, ready for
    ModState(vanilla_data=), without reading the rest of the snapshot. A type
    the snapshot doesn't hold, or any type when there is no snapshot, is left
    out. Use this rather than decoding `common/<type>.json` by hand: that
    loses each key's vanilla file, which the merge order turns on."""
    manifest = read_manifest(snapshot_dir) or {}
    infos = manifest.get("entity_types", {})
    wanted = [et for et in entity_types if et in infos]
    key_files = (load_entity_files(snapshot_dir, manifest=manifest) or {}) if wanted else {}
    out = {}
    for et in wanted:
        with open(os.path.join(snapshot_dir, infos[et]["file"]), "r", encoding="utf-8") as f:
            out[et] = EntityTable(decode(json.load(f)), key_files.get(et))
    return out


def load_state_history(snapshot_dir: str = DEFAULT_DIR, *,
                       manifest: Optional[dict] = None) -> Optional[dict]:
    """The snapshot's vanilla start map, {file name: {state: record}} as
    state_history.parse_dir returns it, without loading the entity types.
    None when there is no snapshot or it was built before #901."""
    if manifest is None:
        manifest = read_manifest(snapshot_dir)
    info = (manifest or {}).get("state_history")
    if not info:
        return None
    text = _read_text(os.path.join(snapshot_dir, info["file"]))
    return json.loads(text) if text is not None else None


def _section(snapshot_dir: str, manifest: Optional[dict], key: str):
    """The parsed JSON file a manifest section names, or None when there is
    no snapshot, no such section (a snapshot built before it was added) or
    no file."""
    if manifest is None:
        manifest = read_manifest(snapshot_dir)
    info = (manifest or {}).get(key)
    if not info:
        return None
    text = _read_text(os.path.join(snapshot_dir, info["file"]))
    return json.loads(text) if text is not None else None


def load_entity_files(snapshot_dir: str = DEFAULT_DIR, *,
                      manifest: Optional[dict] = None) -> Optional[dict]:
    """The snapshot's {entity type: {key: vanilla file, relative to the type's
    directory}}. None when there is no snapshot or it was built before #1191.
    (The file stores it inverted, {file: [keys]}.)"""
    table = _section(snapshot_dir, manifest, "entity_files")
    if table is None:
        return None
    return {et: {key: rel for rel, keys in by_path.items() for key in keys}
            for et, by_path in table.items()}


def load_country_history(snapshot_dir: str = DEFAULT_DIR, *,
                         manifest: Optional[dict] = None) -> Optional[dict]:
    """The snapshot's vanilla country history, {file name: {tag: record}} as
    country_history.parse_dir returns it. None when there is no snapshot or
    it was built before #1628."""
    return _section(snapshot_dir, manifest, "country_history")


def load_defines(snapshot_dir: str = DEFAULT_DIR, *,
                 manifest: Optional[dict] = None) -> Optional[dict]:
    """The snapshot's vanilla defines, {namespace: {leaf: value}} as
    game_defines.parse_dir returns it. None when there is no snapshot or it
    was built before #1879."""
    return _section(snapshot_dir, manifest, "defines")


def load_localization_files(snapshot_dir: str = DEFAULT_DIR, *,
                            manifest: Optional[dict] = None) -> Optional[dict]:
    """The snapshot's {loc key: source file relative to the game root}. None
    when there is no snapshot or it was built before the map was added. (The
    file stores it inverted, {file under the loc dir: [keys]}.)"""
    by_file = _section(snapshot_dir, manifest, "localization_files")
    if by_file is None:
        return None
    return {key: f"{LOC_REL_DIR}/{rel}" for rel, keys in by_file.items() for key in keys}


def load_engine_loc_keys(snapshot_dir: str = DEFAULT_DIR, *,
                         manifest: Optional[dict] = None) -> Optional[list]:
    """The engine libraries' English loc keys (jomini/, clausewitz/), sorted. None when there is no snapshot or it
    was built before they were added."""
    return _section(snapshot_dir, manifest, "localization_engine")


def load_lookup(entity_type: str, snapshot_dir: str = DEFAULT_DIR, *,
                manifest: Optional[dict] = None) -> Optional[dict]:
    """A VANILLA_LOOKUP_DIRS type's table from the snapshot, {name: {"file":
    path under the type's directory, "body": parsed}} as lookup_table returns
    it. None when the snapshot holds no such table (built before #1860)."""
    if manifest is None:
        manifest = read_manifest(snapshot_dir)
    info = ((manifest or {}).get("lookup_types") or {}).get(entity_type)
    if not info:
        return None
    text = _read_text(os.path.join(snapshot_dir, info["file"]))
    return decode(json.loads(text)) if text is not None else None


# {defines.json path: ((mtime_ns, size), table)} for vanilla_define.
_DEFINES_CACHE: dict[str, tuple[tuple[int, int], dict]] = {}


def vanilla_define(namespace: str, name: str, snapshot_dir: str = DEFAULT_DIR):
    """Vanilla's value of the define `namespace.name` (`"NAI",
    "CONSTRUCTION_RESERVES_NEW_CONSTRUCTIONS"`), read from the committed
    snapshot with no game install: the token as the game file writes it
    (`"0.1"`, `"yes"`), or a list of tokens for an array define. Raises
    KeyError when vanilla has no such define, FileNotFoundError when the
    snapshot holds no defines (rebuild it on the machine with the game).
    Tests that pin a vanilla define read it here, so a vanilla patch that
    moves one fails them in CI too (#1879)."""
    manifest = read_manifest(snapshot_dir)
    info = (manifest or {}).get("defines")
    if not info:
        raise FileNotFoundError(
            f"no vanilla defines in {snapshot_dir}: rebuild with `python3 vanilla_parsed.py build`")
    path = os.path.join(snapshot_dir, info["file"])
    st = os.stat(path)
    stamp = (st.st_mtime_ns, st.st_size)
    cached = _DEFINES_CACHE.get(path)
    if cached is None or cached[0] != stamp:
        with open(path, "r", encoding="utf-8") as f:
            cached = (stamp, json.load(f))
        _DEFINES_CACHE[path] = cached
    block = cached[1].get(namespace)
    if not isinstance(block, dict):
        raise KeyError(f"vanilla has no define namespace {namespace}")
    if name not in block:
        raise KeyError(f"vanilla has no define {namespace}.{name}")
    return block[name]


def parsed_entities(entity_types, mod_state=None) -> dict:
    """{entity_type: parsed vanilla data} for a generator that reads vanilla
    entities but not raw vanilla text (so needs no game install).

    From `mod_state.base_parsers` when it holds every type (the server's own
    vanilla, whether it came from the game files or this snapshot), else from
    the committed snapshot. Callers that prefer the game files when there are
    some (a standalone CLI run) decide that before asking. The returned data
    is shared, not copied: deep-copy before merging mod files into it."""
    if mod_state is not None:
        parsers = getattr(mod_state, "base_parsers", None) or {}
        if all(et in parsers for et in entity_types):
            return {et: parsers[et].data for et in entity_types}
    data = load().data
    return {et: data[et] for et in entity_types}


# ---------------------------------------------------------------------------
# Freshness
# ---------------------------------------------------------------------------

@dataclass
class Freshness:
    fresh: bool
    # Why the snapshot does not match the code (rebuild needed, possible
    # without a game install only from a vanilla clone via --game-root).
    code_reasons: list[str] = field(default_factory=list)
    # Why it does not match the live install (only checked when one exists).
    game_reasons: list[str] = field(default_factory=list)
    game_checked: bool = False

    @property
    def reasons(self) -> list[str]:
        return self.code_reasons + self.game_reasons

    def as_dict(self) -> dict:
        return {
            "fresh": self.fresh,
            "reasons": self.reasons,
            "game_checked": self.game_checked,
        }


def check(snapshot_dir: str = DEFAULT_DIR, game_root: Optional[str] = None, *,
          full: bool = False, manifest: Optional[dict] = None) -> Freshness:
    """Compare the snapshot with the current code and, when `game_root` holds a
    vanilla tree, with that install. `full=True` hashes every source file
    instead of comparing sizes."""
    if manifest is None:
        manifest = read_manifest(snapshot_dir)
    if manifest is None:
        return Freshness(False, code_reasons=[f"no snapshot at {snapshot_dir}"])
    code: list[str] = []
    if manifest.get("format_version") != FORMAT_VERSION:
        code.append(
            f"format version {manifest.get('format_version')!r} != {FORMAT_VERSION}"
        )
    if manifest.get("parser_fingerprint") != parser_fingerprint():
        code.append(
            "parser changed since the snapshot was built "
            f"(fingerprint {manifest.get('parser_fingerprint')} != {parser_fingerprint()})"
        )
    snap_types = {
        et: info.get("dir") for et, info in manifest.get("entity_types", {}).items()
    }
    want_types = {et: f"{COMMON_REL_DIR}/{rel}" for et, rel in VANILLA_COMMON_DIRS.items()}
    missing = sorted(set(want_types) - set(snap_types))
    extra = sorted(set(snap_types) - set(want_types))
    moved = sorted(
        et for et in set(want_types) & set(snap_types) if want_types[et] != snap_types[et]
    )
    if missing:
        code.append(f"entity types not in the snapshot: {', '.join(missing)}")
    if extra:
        code.append(f"entity types no longer loaded: {', '.join(extra)}")
    if moved:
        code.append(f"entity type directory changed: {', '.join(moved)}")
    if (manifest.get("entity_files") or {}).get("file") != COMMON_FILES_FILE:
        code.append("the vanilla file of each key is not in the snapshot")
    if (manifest.get("state_history") or {}).get("dir") != STATE_HISTORY_REL_DIR:
        code.append(f"the state history ({STATE_HISTORY_REL_DIR}) is not in the snapshot")
    if (manifest.get("country_history") or {}).get("dir") != COUNTRY_HISTORY_REL_DIR:
        code.append(f"the country history ({COUNTRY_HISTORY_REL_DIR}) is not in the snapshot")
    if (manifest.get("defines") or {}).get("dir") != DEFINES_REL_DIR:
        code.append(f"the defines ({DEFINES_REL_DIR}) are not in the snapshot")
    if (manifest.get("localization_files") or {}).get("file") != LOC_FILES_FILE:
        code.append("the localization source files are not in the snapshot")
    if (manifest.get("localization_engine") or {}).get("file") != ENGINE_LOC_FILE:
        code.append("the engine libraries' localization keys are not in the snapshot")
    snap_lookup = {
        et: info.get("dir") for et, info in (manifest.get("lookup_types") or {}).items()
    }
    want_lookup = {et: f"{COMMON_REL_DIR}/{rel}" for et, rel in VANILLA_LOOKUP_DIRS.items()}
    if snap_lookup != want_lookup:
        changed = sorted(et for et in set(snap_lookup) | set(want_lookup)
                         if snap_lookup.get(et) != want_lookup.get(et))
        code.append(f"lookup types not as the code lists them: {', '.join(changed)}")

    game: list[str] = []
    game_checked = False
    if game_root and os.path.isdir(os.path.join(game_root, *COMMON_REL_DIR.split("/"))):
        game_checked = True
        live = game_files_version(game_root)
        if live and live != manifest.get("game_version"):
            game.append(
                f"game version {live} != snapshot {manifest.get('game_version')}"
            )
        have = _inventory(game_root, hashes=full)
        want = manifest.get("sources", {})
        added = sorted(set(have) - set(want))
        removed = sorted(set(want) - set(have))
        key = "sha256" if full else "size"
        changed = sorted(
            p for p in set(have) & set(want) if have[p].get(key) != want[p].get(key)
        )
        for label, paths in (("added", added), ("removed", removed), ("changed", changed)):
            if paths:
                shown = ", ".join(paths[:5]) + (f" (+{len(paths) - 5} more)" if len(paths) > 5 else "")
                game.append(f"{len(paths)} vanilla file(s) {label}: {shown}")
    return Freshness(not code and not game, code, game, game_checked)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _default_game_root() -> Optional[str]:
    """path_constants.base_game_path, or None when this machine has none."""
    try:
        from path_constants import base_game_path
    except RuntimeError:
        return None
    return base_game_path


def _summary(manifest: dict) -> str:
    n_entities = sum(i["entities"] for i in manifest["entity_types"].values())
    n_failures = len(manifest["parse_failures"]) + sum(
        len(i.get("parse_failures", [])) for i in (manifest.get("lookup_types") or {}).values())
    parts = [
        f"{len(manifest['entity_types'])} entity types, {n_entities} entities",
        *(f"{i['entities']} {et.lower()}"
          for et, i in (manifest.get("lookup_types") or {}).items()),
        f"{(manifest.get('state_history') or {}).get('states', 0)} states at start",
        f"{(manifest.get('country_history') or {}).get('countries', 0)} country histories",
        f"{(manifest.get('defines') or {}).get('leaves', 0)} defines",
        f"{manifest['localization']['keys']} loc keys",
        f"{len(manifest['sources'])} source files",
        f"{n_failures} parse failures",
    ]
    return (
        f"vanilla {manifest['game_version']} ({', '.join(parts)}), "
        f"built {manifest['built_at']}, parser {manifest['parser_fingerprint']}"
    )


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Build or check the committed vanilla parse (vanilla_parsed/).",
    )
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="parse vanilla and (re)write the snapshot")
    b.add_argument("--game-root", help="vanilla tree (default: path_constants.base_game_path)")
    b.add_argument("--game-version", help="version to record when the tree does not say")
    b.add_argument("--out", default=DEFAULT_DIR, help=argparse.SUPPRESS)
    c = sub.add_parser("check", help="exit 1 if the snapshot is stale")
    c.add_argument("--game-root", help="vanilla tree (default: path_constants.base_game_path)")
    c.add_argument("--full", action="store_true", help="hash every source file")
    c.add_argument("--no-game", action="store_true",
                   help="check against the code only (no install needed)")
    c.add_argument("--out", default=DEFAULT_DIR, help=argparse.SUPPRESS)
    i = sub.add_parser("info", help="print the snapshot summary")
    i.add_argument("--out", default=DEFAULT_DIR, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    if args.cmd == "info":
        manifest = read_manifest(args.out)
        if manifest is None:
            print(f"no vanilla snapshot at {args.out}")
            return 1
        print(_summary(manifest))
        return 0

    if args.cmd == "build":
        game_root = args.game_root or _default_game_root()
        if game_root is None:
            print("no vanilla tree: set VIC3_BASE_GAME / paths.local.json, or pass --game-root")
            return 2
        before = read_manifest(args.out)
        manifest = build(game_root, args.out, game_version=args.game_version)
        unchanged = before is not None and manifest.get("built_at") == before.get("built_at")
        print(("unchanged: " if unchanged else "wrote: ") + _summary(manifest))
        for f in manifest["parse_failures"] + [
                f for i in manifest["lookup_types"].values() for f in i["parse_failures"]]:
            print(f"  parse failure: {f['file']}: {f['error']}")
        return 0

    game_root = None if args.no_game else (args.game_root or _default_game_root())
    if game_root is None and not args.no_game:
        print("(no base_game_path configured: checking against the code only)")
    result = check(args.out, game_root, full=args.full)
    if result.fresh:
        what = "code and install" if result.game_checked else "code (no install checked)"
        print(f"fresh against {what}")
        return 0
    print("stale:")
    for r in result.reasons:
        print(f"  - {r}")
    print("rebuild: python3 vanilla_parsed.py build")
    return 1


if __name__ == "__main__":
    sys.exit(main())
