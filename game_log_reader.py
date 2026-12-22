"""Vic3 game-log reader: parsing, classification, dedup, mod-only filtering.

All log files live under `path_constants.game_logs_path`. Filenames follow
two conventions:

  <family>.log         → current run
  <family>.<n>.log     → rotated backups (n=1 newest, higher = older)
  <family>-<sess>.log  → multi-player session backups (excluded by default)

Each log line typically looks like
  [HH:MM:SS][engine_file.ext:LINE]: message ...

Continuation lines (without the `[..][..]` prefix) extend the previous entry,
which is how stack traces / multi-line error messages appear.

The reader is consumed by mod_state_server's `/logs/*` endpoints. It caches
parsed results keyed on (path, mtime) so repeated requests don't re-parse.
"""
from __future__ import annotations

import difflib
import fnmatch
import json
import os
import pathlib
import re
from collections import defaultdict, OrderedDict
from collections.abc import Iterable, Iterator
from datetime import datetime, timezone


# Source files belonging to other mods that flood the runtime logs. An entry
# whose only mod-file references are in this set is treated as third-party and
# dropped from error/debug log views by default. Override per-request with
# `?include_external=true` on /logs/<family>.
#
# Match is by basename (the last path segment). Add new entries when a third-
# party mod produces recognizable spam. Engine entries usually pair the script
# location (e.g. `statistics_effects.txt`) with the call-site (`sta_on_actions
# .txt`); both have to be in the set so the entry's full file list is a subset
# of the excluded names — otherwise the entry survives the filter.
EXTERNAL_MOD_SOURCE_FILES: frozenset[str] = frozenset({
    # Statistics mod — `change_local_variable [Division/modulo by zero]` spam.
    "statistics_effects.txt",
    "sta_on_actions.txt",
    # Headlines mod — `has_interest_marker_in_region` PostValidate failures,
    # `Invalid strategic region 'region_*'` lookups, and `has_technology_researched`
    # PostValidate failures (workshop id 3142463417).
    "headlines_on_actions.txt",
    "headlines_tech_on_actions.txt",
    # GDP Growth Rate Improved mod — Div/0 in `change_local_variable` (workshop
    # id 3255320685). Engine entries pair the script-effect file with the event
    # call-site (`events/gdp_events.txt`); both must be in this set.
    "GDPGR_scripted_effects.txt",
    "gdp_events.txt",
    # GDP-per-province (GDPPP) mod — GUI template/type collision warnings
    # (workshop id 3190466673). Each entry references a single GDPPP `.gui` file.
    "00_GDPPP_graph_tooltips.gui",
    "00_GDPPP_politics_panel_types.gui",
    # Skyscrapers Galore (workshop id 3741386673) — its city types under
    # gfx/map/city_data/city_types/ predate 1.14 and fail to parse ("Unexpected
    # token: building_land_logistics_center", 2026-10-05). Only the names vanilla
    # has no file of: its default_city.txt and default_port.txt override vanilla's.
    "african_modern_city.txt",
    "african_modern_port.txt",
    "american_city_modern.txt",
    "american_port_modern.txt",
    "arabic_modern_city.txt",
    "arabic_modern_port.txt",
    "asian_modern_city.txt",
    "asian_modern_port.txt",
    "default_modern_city.txt",
    "default_modern_port.txt",
    "japan_modern_city.txt",
    "japan_modern_port.txt",
    "latin_modern_city.txt",
    "latin_modern_port.txt",
    "southasian_modern_city.txt",
    "southasian_modern_port.txt",
})


# ---------------------------------------------------------------------------
# Categorization (source-file → coarse error category)
# ---------------------------------------------------------------------------
# Keys here are matched EXACTLY against an entry's `file:line` source. A rule
# that should cover every line of a file belongs in SOURCE_CATEGORY_FILE below —
# a `"<file>:"` key here never matches anything (that's how the physfs rule sat
# dead until #254).
SOURCE_CATEGORY_PREFIX: dict[str, str] = {
    # gamedatabase.h's two lines are classified by their text first
    # (MESSAGE_CATEGORY_BY_FILE); these cover a line whose wording changed.
    "gamedatabase.h:378": "duplicated_key",     # vanilla 1.14.5
    "gamedatabase.h:394": "duplicated_key",     # vanilla 1.15
    "gamedatabase.h:395": "inject_to_missing",  # vanilla 1.14.5
    "gamedatabase.h:411": "inject_to_missing",  # vanilla 1.15
    "pdx_persistent_reader.cpp:268": "script_parse_error",
    "jomini_trigger.cpp:721": "inconsistent_trigger_scope",
    "jomini_effect.cpp:752": "inconsistent_effect_scope",
    # The parse-time validator: `Variable 'X'` / `Event target 'X'` is used
    # but is never set. Without this it fell through to the file rule below
    # and read as a scope error.
    "jomini_effect.cpp:1139": "used_but_never_set",
    "jomini_effect.cpp:1144": "used_but_never_set",  # the same line on vanilla 1.15
    "virtualfilesystem.cpp:569": "missing_file",
    "guitexturehandler.h:155": "missing_texture_for_entity",
    "gfx_dds_loader.cpp:442": "dds_dimensions",
}
# Source file (without :line) → category. Used as a fallback when the exact
# `file:line` entry isn't in the more specific table above.
SOURCE_CATEGORY_FILE: dict[str, str] = {
    "pdx_gui_factory.cpp": "gui_parse_error",
    "pdx_gui_widget.cpp": "gui_widget_error",
    "pdx_persistent_reader.cpp": "script_parse_error",
    "gamedatabase.h": "gamedatabase_other",
    "jomini_trigger.cpp": "inconsistent_trigger_scope",
    "jomini_effect.cpp": "inconsistent_effect_scope",
    "virtualfilesystem.cpp": "missing_file",
    # Every line of the physfs VFS layer is a mount/filesystem complaint,
    # regardless of line number.
    "virtualfilesystem_physfs.cpp": "vfs_mount",
    "guitexturehandler.h": "missing_texture_for_entity",
    "gfx_dds_loader.cpp": "dds_dimensions",
    "ai_strategy.cpp": "ai",
    # Every line of this file is script's own `debug_log` output (`:454`,
    # `:453` before 1.14) or the scope dump `debug_log_scopes = yes` appends
    # (`:2501`): what a probe or a system's trace printed, not an engine error.
    # Checked against every retained log generation, 2026-09-27.
    "jomini_effect_impl.cpp": "debug_log",
    "localization_database.cpp": "localization",
}

# Source file → ((message prefix, category), ...), tried before both tables
# above. For a file whose lines of interest are told apart by what they say: a
# vanilla patch moves a `file:line` (1.15.0 moved both of gamedatabase.h's by
# 16, and the two read as gamedatabase_other, #1571), while the text stays. The
# prefix is matched against the start of the message, case-sensitively, and
# only for entries from that file. The file needs a SOURCE_CATEGORY_FILE row as
# well, for its other lines.
MESSAGE_CATEGORY_BY_FILE: dict[str, tuple[tuple[str, str], ...]] = {
    "gamedatabase.h": (
        # `Duplicated key X will not be created from file: <path>:<line>`
        ("Duplicated key ", "duplicated_key"),
        # `You are trying to inject/replace to a non-existing entry: X:Inject
        # in the file <path>:<line>` (read in game, scripting_best_practices.md
        # § Load Order).
        ("You are trying to inject/replace to a non-existing entry", "inject_to_missing"),
    ),
}

PARSED_FAMILIES = frozenset({
    "error", "debug", "game", "gui", "graphics", "event_scopes", "dedicated_server",
})

# Substring matched against a log line to decide whether it references something
# inside the active mod. We extract the first path that looks like a mod-tree
# relative path (common/ events/ gui/ localization/ gfx/ map_data/) and treat
# any line that hits this regex as mod-relevant.
_MOD_PATH_RE = re.compile(
    r"(?:(?:\b|/)(?:common|events|gui|localization|gfx|map_data)/[A-Za-z0-9_./-]+\.(?:txt|gui|yml|yaml|dds|asset|info))"
)
_LINE_RE = re.compile(r"^\[(?P<time>\d\d:\d\d:\d\d)\]\[(?P<source>[^\]]+)\]:\s*(?P<message>.*)$")


# ---------------------------------------------------------------------------
# Public types
# ---------------------------------------------------------------------------
class LogEntry:
    __slots__ = ("time", "source", "source_file", "message", "category", "files", "vanilla_bug_ref",
                 "mod_gui_context")

    def __init__(self, time: str, source: str, message: str):
        self.time = time
        self.source = source
        # Strip ":line" so callers can filter by source file alone
        if ":" in source:
            self.source_file = source.split(":", 1)[0]
        else:
            self.source_file = source
        self.message = message
        self.category = _classify(source, message)
        # All paths referenced inside the message body
        self.files = sorted(set(_MOD_PATH_RE.findall(message)))
        # Set later by tag_vanilla_bugs() if the entry matches a known vanilla bug
        # registered in docs/vanilla/vanilla_known_bugs.md.
        self.vanilla_bug_ref: dict | None = None
        # Set by untag_mod_gui_fetches() on a line it takes a vanilla tag off:
        # the key or data type the line names and the mod files that reach it.
        self.mod_gui_context: dict | None = None

    def to_dict(self, include_message: bool = True) -> dict:
        d = {
            "time": self.time,
            "source": self.source,
            "source_file": self.source_file,
            "category": self.category,
            "files": self.files,
        }
        if self.vanilla_bug_ref is not None:
            d["vanilla_bug_ref"] = self.vanilla_bug_ref
        if self.mod_gui_context is not None:
            d["mod_gui_context"] = self.mod_gui_context
        if include_message:
            d["message"] = self.message
        return d


class LogFileInfo:
    __slots__ = ("family", "generation", "path", "mtime", "size", "line_count", "label")

    def __init__(self, family, generation, path, mtime, size, line_count, label):
        self.family = family
        self.generation = generation
        self.path = path
        self.mtime = mtime
        self.size = size
        self.line_count = line_count
        self.label = label

    def to_dict(self) -> dict:
        return {
            "family": self.family,
            "generation": self.generation,
            "path": self.path,
            "label": self.label,
            "mtime": (
                datetime.fromtimestamp(self.mtime, tz=timezone.utc).isoformat(timespec="seconds")
                if self.mtime else None
            ),
            "size_bytes": self.size,
            "line_count": self.line_count,
            "parsed": self.family in PARSED_FAMILIES,
        }


# ---------------------------------------------------------------------------
# Index: walk the logs dir and group rotated backups by family
# ---------------------------------------------------------------------------
_FAMILY_RE = re.compile(r"^(?P<family>[a-zA-Z_]+)(?:\.(?P<gen>\d+))?\.log$")


def list_logs(logs_dir: str, include_mp_sessions: bool = False) -> list[LogFileInfo]:
    out: list[LogFileInfo] = []
    if not logs_dir or not os.path.isdir(logs_dir):
        return out
    for fname in sorted(os.listdir(logs_dir)):
        if not fname.endswith(".log"):
            continue
        path = os.path.join(logs_dir, fname)
        try:
            stat = os.stat(path)
        except OSError:
            continue
        if stat.st_size == 0:
            continue
        m = _FAMILY_RE.match(fname)
        if not m:
            # Includes other PCs' session-suffixed files, such as error-<PC name>.log.
            if not include_mp_sessions:
                continue
            family = fname[:-4]  # strip .log
            generation = None
        else:
            family = m.group("family")
            generation = int(m.group("gen") or "0")
        line_count = _quick_line_count(path)
        out.append(
            LogFileInfo(
                family=family,
                generation=generation if generation is not None else 0,
                path=path,
                mtime=stat.st_mtime,
                size=stat.st_size,
                line_count=line_count,
                label=fname,
            )
        )
    return out


def _quick_line_count(path: str) -> int:
    """Cheap line count via `wc -l`-style buffered read."""
    try:
        count = 0
        with open(path, "rb") as f:
            buf = bytearray(65536)
            view = memoryview(buf)
            while True:
                read = f.readinto(buf)
                if not read:
                    break
                count += view[:read].tobytes().count(b"\n")
        return count
    except OSError:
        return 0


# ---------------------------------------------------------------------------
# Parser (cached on (path, mtime))
# ---------------------------------------------------------------------------
_parse_cache: "OrderedDict[tuple[str, float], list[LogEntry]]" = OrderedDict()
_PARSE_CACHE_MAX = 16  # keep ~16 most-recently parsed logs in memory


def parse_log(path: str) -> list[LogEntry]:
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        return []
    key = (path, mtime)
    cached = _parse_cache.get(key)
    if cached is not None:
        _parse_cache.move_to_end(key)
        return cached
    entries: list[LogEntry] = []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            current: LogEntry | None = None
            for line in f:
                line = line.rstrip("\n")
                m = _LINE_RE.match(line)
                if m:
                    if current is not None:
                        entries.append(current)
                    current = LogEntry(m.group("time"), m.group("source"), m.group("message"))
                elif current is not None:
                    # Continuation of the previous entry. Re-extract `files`
                    # so paths that only appear on continuation lines (e.g.
                    # `Script location: common/scripted_effects/foo.txt:NNN`
                    # in jomini_script_system errors) are visible to filters.
                    if line.strip():
                        current.message = current.message + "\n" + line
                        current.files = sorted(set(_MOD_PATH_RE.findall(current.message)))
                else:
                    # Header / non-prefixed lines (e.g. game.log perf headers)
                    # are kept as their own entries with no time/source.
                    entries.append(LogEntry("", "", line))
            if current is not None:
                entries.append(current)
    except OSError:
        return []
    _parse_cache[key] = entries
    while len(_parse_cache) > _PARSE_CACHE_MAX:
        _parse_cache.popitem(last=False)
    return entries


def _classify(source: str, message: str) -> str:
    file_part = source.split(":", 1)[0]
    for prefix, cat in MESSAGE_CATEGORY_BY_FILE.get(file_part, ()):
        if message.startswith(prefix):
            return cat
    cat = SOURCE_CATEGORY_PREFIX.get(source)
    if cat:
        return cat
    return SOURCE_CATEGORY_FILE.get(file_part, "other")


# ---------------------------------------------------------------------------
# Filtering / dedup / diff
# ---------------------------------------------------------------------------
def filter_mod_only(entries: list[LogEntry]) -> list[LogEntry]:
    return [e for e in entries if e.files]


def filter_debug_log(entries: list[LogEntry], mode: str) -> list[LogEntry]:
    """Apply a `debug_log=show|hide|only` mode to entries.

    `hide` drops script `debug_log` output (category `debug_log`), `only` keeps
    nothing else, `show` (and any other value) leaves the list alone. Triage
    hides it: the mod's trace and probe lines (`TE_*:`) would otherwise
    outnumber the errors. Read them with `only`.
    """
    if mode == "hide":
        return [e for e in entries if e.category != "debug_log"]
    if mode == "only":
        return [e for e in entries if e.category == "debug_log"]
    return entries


def filter_external_mods(entries: list[LogEntry]) -> list[LogEntry]:
    """Drop entries whose only file references are known third-party-mod sources.

    An entry that *only* references files in EXTERNAL_MOD_SOURCE_FILES is dropped.
    An entry that mixes a third-party file with one of our own (rare cross-references)
    is kept. Empty-`files` entries are unaffected — `filter_mod_only` already governs
    those.
    """
    excluded = EXTERNAL_MOD_SOURCE_FILES
    out = []
    for e in entries:
        names = {pathlib.Path(p).name for p in e.files}
        if names and names.issubset(excluded):
            continue
        out.append(e)
    return out


# ---------------------------------------------------------------------------
# Vanilla-bug registry: parsed from docs/vanilla/vanilla_known_bugs.md
# ---------------------------------------------------------------------------
# Heading lines look like:
#   ### `common/path/to/file.txt:5101` — short title
#   ### `common/path/to/file.txt:131, 142, 153, 517` — short title
#   ### `common/path/to/file.txt:25` and `common/other_file.txt:397-414` — title
# We extract every `path:lines` pair from the heading and the first line of the
# fenced code block (if any) as a message-substring signature. Matching is by
# file basename + signature substring (case-insensitive); line numbers are
# ignored because they shift between vanilla version bumps. A signature that
# ends in SIGNATURE_LINE_END matches only at the end of a line, for a message
# whose last figure decides whose it is (`offset -1`, not `offset -10`).
SIGNATURE_LINE_END = "<end of line>"
_HEADING_RE = re.compile(r"^###\s+(.*)$")
_SECTION_RE = re.compile(r"^##\s+(.*)$")
_PATH_REF_RE = re.compile(r"`([A-Za-z0-9_./-]+\.(?:txt|gui|yml|yaml))(?::[0-9,\s\-]+)?`")
_TITLE_AFTER_DASH_RE = re.compile(r"\s[—-]\s+(.+)$")
# `- source: \`<token>\`` and `- tracked: \`<token>\`` body fields. Captured per-entry
# during the body walk. `source` extends the source-anchored index. `tracked` is the
# cross-reference to docs/audits/open_issues.md (mandatory for mod_low_priority refs).
_SOURCE_REF_RE = re.compile(r"^\s*-\s*source:\s*`([^`]+)`\s*$")
_TRACKED_REF_RE = re.compile(r"^\s*-\s*tracked:\s*`([^`]+)`\s*$")
# `- reviewed: <note>` records a judgement a registry check would otherwise
# re-raise. Its text never joins the basename index, so a backticked path in
# the note doesn't add an anchor. `- reviewed: helper anchor, ...` clears
# helper_anchor_warnings for that entry.
_REVIEWED_REF_RE = re.compile(r"^\s*-\s*reviewed:\s*(.+?)\s*$")
# `- stack: vanilla only` (#863): the entry tags an error only when no frame
# of its stack is a mod file (a path in `files` that exists in the mod). An
# anchor on a vanilla file mod script can reach (an AI strategy, a diplomatic
# catalyst, a vanilla on_action) otherwise tags the mod's errors through it.
_STACK_REF_RE = re.compile(r"^\s*-\s*stack:\s*(.+?)\s*$")
STACK_VANILLA_ONLY = "vanilla only"
# `- check: <what to look at>`: the one line a watch-list entry prints beside
# the log line it tags (see WATCH_KIND).
_CHECK_REF_RE = re.compile(r"^\s*-\s*check:\s*(.+?)\s*$")
# A signature line that is only a file path (`common/x/y.txt:12`, `y.txt:12`,
# `Script location: common/x/y.txt`) matches every error whose message names
# that file at ANY line, once _normalize_for_signature_match folds `:NNN`.
# error.log lists the whole script stack, so it tags each error that passes
# through the file, mod-caused ones included: the STATE_HAWAII entry's
# `00_default_strategy.txt:2382` hid 42 mod lines (#864, #873). Message text
# that names a path (`Div/0 near <path>`) still matches only that message.
_BARE_PATH_SIGNATURE_RE = re.compile(
    r"^(?:script location:\s*)?`?[A-Za-z0-9_./-]+\.(?:txt|gui|yml|yaml|dds|asset|info)"
    r"(?::[0-9][0-9,\s-]*)?`?$",
    re.IGNORECASE,
)

# Map ## section header substring (case-insensitive) -> kind label. Sections not
# matched default to "vanilla". A ref's kind drives validation policy and the
# `kind` field surfaced through to_dict().
_SECTION_KIND_RULES: tuple[tuple[str, str], ...] = (
    ("engine noise", "vanilla_noise"),
    ("mod-side", "mod_low_priority"),
    ("mod side", "mod_low_priority"),
    ("watch list", "watch"),
)

# A watch-list entry tags a line and never hides it. It is for a message that
# is usually vanilla's and can also be the mod's, with nothing in the line to
# tell which (a frameless assert, `Invalid Culture scope when creating
# Character`): registering it would hide the mod's case, and leaving it bare
# makes every triage work out again why it is there. The entry's `- check:`
# line says what settles it, and triage prints that beside the line.
WATCH_KIND = "watch"
# The kinds `?vanilla_bugs=hide` drops and `?mod_only=unknown` reads as vanilla.
VANILLA_KINDS = ("vanilla", "vanilla_noise")
MOD_NOISE_KIND = "mod_low_priority"


class VanillaBugRef:
    __slots__ = ("title", "file_basenames", "source_anchors", "signatures", "anchor", "kind",
                 "tracked_issue", "reviewed", "vanilla_stack_only", "check")

    def __init__(self, title: str, file_basenames: list[str], source_anchors: list[str],
                 signatures: list[str], anchor: str, kind: str = "vanilla",
                 tracked_issue: str | None = None, reviewed: list[str] | None = None,
                 vanilla_stack_only: bool = False, check: str | None = None):
        self.title = title
        self.file_basenames = file_basenames
        # Exact-match against entry.source. Empty for legacy path-anchored entries.
        self.source_anchors = source_anchors
        # Empty list = match purely on anchor (no signature filter).
        # A non-empty list matches if ANY signature substring appears in the message.
        self.signatures = signatures
        self.anchor = anchor
        # "vanilla" (default), "vanilla_noise" (engine cpp-source noise), or
        # "mod_low_priority" (mod-side cosmetic, must cross-link to open_issues.md).
        self.kind = kind
        self.tracked_issue = tracked_issue
        # `- reviewed:` notes from the entry body (see _REVIEWED_REF_RE).
        self.reviewed = list(reviewed or [])
        # `- stack: vanilla only` (see _STACK_REF_RE): skip errors with a mod frame.
        self.vanilla_stack_only = vanilla_stack_only
        # `- check:` (see _CHECK_REF_RE): what to look at, for a watch-list entry.
        self.check = check

    def to_dict(self) -> dict:
        d: dict = {
            "title": self.title,
            "section": self.anchor,
            "kind": self.kind,
        }
        if self.tracked_issue:
            d["tracked_issue"] = self.tracked_issue
        if self.vanilla_stack_only:
            d["stack"] = STACK_VANILLA_ONLY
        if self.check:
            d["check"] = self.check
        return d


def _section_kind(section_header: str) -> str | None:
    """Map a `##` section header to a kind label, or None if no rule matches.

    Returning None lets the parser preserve the current/default kind for sections
    that don't carry kind semantics (e.g. `## Entries`, `## Format` in
    docs/audits/mod_known_noise.md). Otherwise an unrecognized header would silently
    reset every subsequent ref back to the global default.
    """
    h = section_header.lower()
    for needle, kind in _SECTION_KIND_RULES:
        if needle in h:
            return kind
    return None


# Characters GitHub keeps in a heading anchor: word chars (so `_` survives),
# hyphen and space. Everything else — `.`, `:`, backticks, parens, `/`, em dashes —
# is DELETED, not collapsed to a dash; spaces then become dashes. That is why
# `L8. Mod tooltip.gui vertical scrollbar…` slugs to `l8-mod-tooltipgui-…`.
_SLUG_STRIP_RE = re.compile(r"[^\w\- ]")


def _github_slug(heading: str, seen: dict[str, int] | None = None) -> str:
    """Slug a markdown heading the way GitHub does.

    Rule: lowercase, remove every character that is not a word char, hyphen or
    space, then replace each space with `-`. No trimming and no run-collapsing —
    `Foo — Bar` really does anchor as `foo--bar`.

    Pass a shared `seen` dict (slug -> times emitted) to reproduce GitHub's
    duplicate-heading suffixes: the first `## Notes` is `#notes`, the second
    `#notes-1`, the third `#notes-2`.
    """
    slug = _SLUG_STRIP_RE.sub("", heading.lower()).replace(" ", "-")
    if seen is None:
        return slug
    n = seen.get(slug, 0)
    seen[slug] = n + 1
    return slug if n == 0 else f"{slug}-{n}"


def _open_issues_anchors(open_issues_path: str) -> set[str]:
    """Return the set of GitHub-style anchors for `### ` headings in open_issues.md.

    Used to verify `- tracked:` cross-references in the bug registry resolve. Best
    effort — returns empty set if the file is missing or unreadable. Duplicate
    headings get GitHub's `-N` suffix (counted over the `### ` headings scanned).
    """
    try:
        with open(open_issues_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except OSError:
        return set()
    anchors: set[str] = set()
    seen: dict[str, int] = {}
    for ln in lines:
        m = _HEADING_RE.match(ln.rstrip("\n"))
        if not m:
            continue
        slug = _github_slug(m.group(1), seen)
        if slug:
            anchors.add(slug)
    return anchors


def _validate_ref(ref: VanillaBugRef, known_open_issue_anchors: set[str]) -> list[str]:
    """Sanity-check a parsed ref. Returns a list of warning strings; empty = ok.

    Rules:
      1. Anchor-or-die: must have at least one of file_basenames or source_anchors.
         Eliminates accidental signature-only rules at parse time.
      2. mod_low_priority refs must specify a `- tracked:` cross-reference, and its
         #anchor fragment (if any) must resolve in docs/audits/open_issues.md.
      3. No signature may be only a file path (_BARE_PATH_SIGNATURE_RE): warned,
         not rejected, since the entry still has its message lines (#873).
      4. An entry with no signature at all matches every error through its
         anchors (with a `- source:`, every line from that cpp source): warned.
    """
    warnings: list[str] = []
    if not ref.file_basenames and not ref.source_anchors:
        warnings.append(
            f"vanilla_known_bugs.md: '{ref.title}' has no file path or source anchor — rejected "
            "(would match every log entry)"
        )
        return warnings
    if not ref.signatures:
        warnings.append(
            f"vanilla_known_bugs.md: '{ref.title}' has no signature, so it matches every error "
            "through its anchors (with a `- source:`, every line from that source); give it "
            "the message text (#873)"
        )
    for sig in ref.signatures:
        if _BARE_PATH_SIGNATURE_RE.match(sig.strip()):
            warnings.append(
                f"vanilla_known_bugs.md: '{ref.title}' signature `{sig}` is only a file path, so "
                "it matches every error whose stack passes through that file at any line, "
                "mod-caused ones included; match the message text instead (the heading's path "
                "already restricts the file) (#873)"
            )
    if ref.kind == WATCH_KIND and not ref.check:
        warnings.append(
            f"vanilla_known_bugs.md: '{ref.title}' is on the watch list but has no `- check:` "
            "line saying what tells a mod cause from vanilla's"
        )
    if ref.kind == "mod_low_priority":
        if not ref.tracked_issue:
            warnings.append(
                f"vanilla_known_bugs.md: '{ref.title}' is in mod-side section but has no "
                "`- tracked: \\`docs/audits/open_issues.md#anchor\\`` cross-reference"
            )
        elif "#" in ref.tracked_issue and known_open_issue_anchors:
            frag = ref.tracked_issue.split("#", 1)[1]
            if frag and frag not in known_open_issue_anchors:
                # Suggest the nearest real anchor(s), and spell out the slug rule
                # so the fix is copy-paste — GitHub anchors are the `### ` heading
                # lowercased with every non-word/hyphen/space character deleted
                # (`_` survives; `.`, `:` and backticks vanish) and spaces turned
                # into dashes.
                close = difflib.get_close_matches(
                    frag, sorted(known_open_issue_anchors), n=3, cutoff=0.5
                )
                suggestion = f" Did you mean: {', '.join('#' + c for c in close)}." if close else ""
                warnings.append(
                    f"vanilla_known_bugs.md: '{ref.title}' tracked-issue anchor "
                    f"'#{frag}' does not resolve in docs/audits/open_issues.md."
                    f"{suggestion} "
                    "Anchor rule (GitHub): heading.lower(), delete every char that is "
                    "not a word char/hyphen/space, then space -> '-'; repeats get a '-N' suffix."
                )
    return warnings


# {(doc_path, default_kind): ((doc_mtime, open_issues_mtime), refs, by_basename,
#                              by_source, warnings)}
_vanilla_bug_cache: dict = {}


def load_vanilla_bug_registry(
    doc_path: str,
    default_kind: str = "vanilla",
) -> tuple[
    list[VanillaBugRef],
    dict[str, list[VanillaBugRef]],
    dict[str, list[VanillaBugRef]],
    list[str],
]:
    """Parse a registry markdown file and return (refs, by_basename, by_source, warnings).

    `default_kind` is the kind assigned to entries that aren't inside a section
    header that overrides it. `docs/vanilla/vanilla_known_bugs.md` uses default_kind
    "vanilla" (engine-noise sections override to "vanilla_noise"); `docs/audits/mod_known_noise.md`
    passes default_kind="mod_low_priority" so entries there are flagged for the
    cross-reference-required validation.

    Memoized on (doc_path, default_kind) and invalidated by the mtime of BOTH this
    doc and docs/audits/open_issues.md — anchor resolution reads the latter inside
    the cached computation, so fixing a heading there must clear a stale
    "does not resolve" warning without anyone touching the registry file.
    Returns ([], {}, {}, []) if the doc is missing or unreadable.
    """
    try:
        mtime = os.path.getmtime(doc_path)
    except OSError:
        return [], {}, {}, []
    # open_issues.md lives in docs/audits/ regardless of which registry
    # (vanilla/ or audits/) is being parsed. Resolved before the cache probe so
    # its mtime can take part in the cache key.
    docs_root = os.path.dirname(os.path.dirname(doc_path))
    open_issues_path = os.path.join(docs_root, "audits", "open_issues.md")
    try:
        open_issues_mtime = os.path.getmtime(open_issues_path)
    except OSError:
        open_issues_mtime = None
    stamp = (mtime, open_issues_mtime)
    cache_key = (doc_path, default_kind)
    cached = _vanilla_bug_cache.get(cache_key)
    if cached and cached[0] == stamp:
        return cached[1], cached[2], cached[3], cached[4]
    try:
        with open(doc_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except OSError:
        return [], {}, {}, []

    # Pre-load open_issues.md anchors for cross-reference validation.
    known_anchors = _open_issues_anchors(open_issues_path)

    refs: list[VanillaBugRef] = []
    warnings: list[str] = []
    current_section_kind = default_kind
    # Shared across the whole document so repeated headings get GitHub's `-N` suffix.
    anchor_seen: dict[str, int] = {}
    i = 0
    while i < len(lines):
        line = lines[i].rstrip("\n")
        sm = _SECTION_RE.match(line)
        if sm:
            new_kind = _section_kind(sm.group(1))
            if new_kind is not None:
                current_section_kind = new_kind
            i += 1
            continue
        m = _HEADING_RE.match(line)
        if not m:
            i += 1
            continue
        heading = m.group(1)
        paths = _PATH_REF_RE.findall(heading)
        title_match = _TITLE_AFTER_DASH_RE.search(heading)
        title = title_match.group(1).strip() if title_match else heading.strip()
        # Anchor: GitHub's heading-slug rule (see _github_slug).
        anchor_text = _github_slug(heading, anchor_seen)
        # Derive the docs/<subdir>/<file> prefix from the registry path so the
        # anchor reflects the actual source (vanilla/vanilla_known_bugs.md or
        # audits/mod_known_noise.md).
        anchor_doc_rel = "docs/" + os.path.basename(os.path.dirname(doc_path)) + "/" + os.path.basename(doc_path)
        anchor = f"{anchor_doc_rel}#{anchor_text}"
        # Walk the entry body up to the next `### ` or `## ` heading. Capture:
        #   - additional path references (so a heading can list one path and the
        #     body can enumerate sibling files affected by the same root cause)
        #   - `- source:` and `- tracked:` lines
        #   - the first fenced code block, ALL non-empty lines, as signatures
        #     (many bugs surface as 2-3 distinct error messages — tagging
        #     should hit any of them)
        signatures: list[str] = []
        body_paths: list[str] = []
        body_sources: list[str] = []
        tracked_issue: str | None = None
        reviewed: list[str] = []
        stack_only = False
        check: str | None = None
        captured_block = False
        j = i + 1
        while j < len(lines):
            nxt = lines[j].rstrip("\n")
            # Stop at the next entry (`### `) or section break (`## `).
            # Note: "### " does NOT startswith "## " — must check both.
            if nxt.startswith("### ") or nxt.startswith("## "):
                break
            if not captured_block and nxt.startswith("```"):
                k = j + 1
                while k < len(lines):
                    inner = lines[k].rstrip("\n")
                    if inner.startswith("```"):
                        break
                    if inner.strip():
                        signatures.append(inner.strip())
                    k += 1
                captured_block = True
                j = k + 1
                continue
            sr = _SOURCE_REF_RE.match(nxt)
            if sr:
                body_sources.append(sr.group(1))
                j += 1
                continue
            tr = _TRACKED_REF_RE.match(nxt)
            if tr:
                if tracked_issue is None:
                    tracked_issue = tr.group(1)
                # Multiple `- tracked:` lines: keep first, ignore rest (warn? not yet)
                j += 1
                continue
            rv = _REVIEWED_REF_RE.match(nxt)
            if rv:
                reviewed.append(rv.group(1))
                j += 1
                continue
            st = _STACK_REF_RE.match(nxt)
            if st:
                if st.group(1).strip("`").lower() == STACK_VANILLA_ONLY:
                    stack_only = True
                else:
                    warnings.append(
                        f"{os.path.basename(doc_path)}: '{title}' has `- stack: {st.group(1)}`; "
                        f"the only value is `- stack: {STACK_VANILLA_ONLY}`"
                    )
                j += 1
                continue
            ck = _CHECK_REF_RE.match(nxt)
            if ck:
                # Not scanned for paths: a check may name the file to look in
                # without that file becoming an anchor.
                if check is None:
                    check = ck.group(1)
                j += 1
                continue
            body_paths.extend(_PATH_REF_RE.findall(nxt))
            j += 1
        all_paths = paths + body_paths
        basenames = sorted({pathlib.Path(p).name for p in all_paths})
        ref = VanillaBugRef(
            title=title,
            file_basenames=basenames,
            source_anchors=sorted(set(body_sources)),
            signatures=signatures,
            anchor=anchor,
            kind=current_section_kind,
            tracked_issue=tracked_issue,
            reviewed=reviewed,
            vanilla_stack_only=stack_only,
            check=check,
        )
        ref_warnings = _validate_ref(ref, known_anchors)
        if ref_warnings:
            warnings.extend(ref_warnings)
            # Reject the ref if anchor-less (empty basenames AND empty sources).
            if not ref.file_basenames and not ref.source_anchors:
                i += 1
                continue
        refs.append(ref)
        i += 1
    warnings.extend(_stack_shadow_warnings(refs, os.path.basename(doc_path)))
    by_basename: dict[str, list[VanillaBugRef]] = defaultdict(list)
    by_source: dict[str, list[VanillaBugRef]] = defaultdict(list)
    for r in refs:
        for bn in r.file_basenames:
            by_basename[bn].append(r)
        for src in r.source_anchors:
            by_source[src].append(r)
    by_basename_d, by_source_d = dict(by_basename), dict(by_source)
    _vanilla_bug_cache[cache_key] = (stamp, refs, by_basename_d, by_source_d, warnings)
    return refs, by_basename_d, by_source_d, warnings


def _stack_shadow_warnings(refs: list[VanillaBugRef], doc_name: str) -> list[str]:
    """Warn when an entry without `- stack: vanilla only` shares an anchor
    with one that has it and can match the same message (one's signature
    contains the other's, or it has none). tag_vanilla_bugs takes the first
    entry that matches, so the other entry tags the mod-framed lines the
    stack-only one declines (#863)."""
    def overlap(a: VanillaBugRef, b: VanillaBugRef) -> bool:
        if not a.signatures or not b.signatures:
            return True
        sa = [_normalize_for_signature_match(x) for x in a.signatures]
        sb = [_normalize_for_signature_match(x) for x in b.signatures]
        return any(x in y or y in x for x in sa for y in sb)

    out: list[str] = []
    for guard in refs:
        if not guard.vanilla_stack_only:
            continue
        for other in refs:
            if other is guard or other.vanilla_stack_only:
                continue
            shared = (set(guard.file_basenames) & set(other.file_basenames)) | (
                set(guard.source_anchors) & set(other.source_anchors))
            if shared and overlap(guard, other):
                out.append(
                    f"{doc_name}: '{other.title}' shares {', '.join(sorted(shared))} with "
                    f"'{guard.title}' and can match the same message, so it tags the "
                    "mod-framed lines `- stack: vanilla only` leaves out; give it the line "
                    "too or narrow its signature (#863)"
                )
    return out


def load_mod_noise_registry(doc_path: str) -> tuple[
    list[VanillaBugRef],
    dict[str, list[VanillaBugRef]],
    dict[str, list[VanillaBugRef]],
    list[str],
]:
    """Parse `docs/audits/mod_known_noise.md` — mod-side cosmetic entries filtered for
    triage cleanliness but tracked in `docs/audits/open_issues.md` so they remain actionable.

    Thin wrapper around `load_vanilla_bug_registry` with default_kind="mod_low_priority";
    every entry must have a `- tracked: \\`docs/audits/open_issues.md#anchor\\`` cross-reference
    that resolves to a real heading.
    """
    return load_vanilla_bug_registry(doc_path, default_kind="mod_low_priority")


# ---------------------------------------------------------------------------
# Helper-anchored registry entries (#730)
# ---------------------------------------------------------------------------
# error.log's `files` is the whole script call stack, so an entry anchored on a
# vanilla *helper* file (a scripted effect, scripted trigger or script value
# file) also tags the mod's errors that pass through that helper. The
# `change_appeasement` entry, anchored on vanilla's 00_lobby_effects.txt,
# hid five mis-signed mod event options that way (PR #729).
HELPER_ANCHOR_REVIEWED = "helper anchor"
# `- reviewed: mod anchor, <why>` clears mod_only_anchor_warnings (#873).
MOD_ANCHOR_REVIEWED = "mod anchor"
# `- reviewed: mod frame, <why>`: the entry's lines carry a mod file in their
# stack by design (the mod's override of a vanilla file that keeps vanilla's
# bug, the mod's own replace/ loc file). scripts/analysis/log_triage.py lists
# a vanilla entry's mod-framed lines as a possible hidden mod error without it.
MOD_FRAME_REVIEWED = "mod frame"
HELPER_ANCHOR_ADVICE = (
    "anchor on the vanilla caller (bottom of the stack), narrow the signature to "
    "the vanilla case, or add `- stack: vanilla only`; if it already cannot match a "
    "mod call, add `- reviewed: helper anchor, signature cannot match a mod call (<why>)`"
)
# Uses listed per helper in a warning; the count covers the rest.
_HELPER_USES_SHOWN = 5
_MOD_USE_DIRS = ("common", "events", "gui")
_IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_BRACE_RE = re.compile(r"[{}]")

# {mod_root: (names, stamp, {name: ["rel:line", ...]})}, the latest query only.
_mod_uses_cache: dict = {}


def _mod_script_files(mod_root: str) -> list[tuple[str, str, float]]:
    out = []
    for sub in _MOD_USE_DIRS:
        base = os.path.join(mod_root, sub)
        for dirpath, dirs, names in os.walk(base):
            dirs.sort()
            for name in sorted(names):
                if name.endswith((".txt", ".gui")):
                    path = os.path.join(dirpath, name)
                    try:
                        out.append((path, os.path.relpath(path, mod_root).replace("\\", "/"),
                                    os.path.getmtime(path)))
                    except OSError:
                        continue
    return out


def mod_uses(mod_root: str, names: frozenset[str]) -> dict[str, list[str]]:
    """{name: ["<rel>:<line>", ...]} for every word-bounded mention of `names`
    in the mod's `common/`, `events/` and `gui/`, outside comments.

    A mention inside a string counts (a .gui reads a script value as
    `ScriptValue('x')`). A depth-0 key is a definition, not a use, so a mod
    file that redefines the name doesn't count itself. Memoized on the files'
    mtimes, like gui_injected_scope_names.
    """
    from script_helper_index import blank_comments, line_of, line_starts

    files = _mod_script_files(mod_root)
    stamp = tuple((rel, mtime) for _, rel, mtime in files)
    cached = _mod_uses_cache.get(mod_root)
    if cached and cached[0] == names and cached[1] == stamp:
        return cached[2]
    found: dict[str, list[str]] = defaultdict(list)
    for path, rel, _ in files:
        try:
            with open(path, encoding="utf-8-sig", errors="replace") as f:
                text = f.read()
        except OSError:
            continue
        # Cheap reject on the raw text: comments only add words, never hide one.
        if names.isdisjoint(_IDENT_RE.findall(text)):
            continue
        no_comments, clean = blank_comments(text)
        starts = line_starts(no_comments)
        braces = [(m.start(), 1 if m.group() == "{" else -1) for m in _BRACE_RE.finditer(clean)]
        bi = depth = 0
        for m in _IDENT_RE.finditer(no_comments):
            while bi < len(braces) and braces[bi][0] < m.start():
                depth = max(depth + braces[bi][1], 0)
                bi += 1
            name = m.group()
            if name not in names:
                continue
            if depth == 0 and re.match(r"\s*=", no_comments[m.end():m.end() + 8]):
                continue
            found[name].append(f"{rel}:{line_of(starts, m.start())}")
    result = dict(found)
    _mod_uses_cache[mod_root] = (names, stamp, result)
    return result


# The keys of each kind of registry warning that POST /validate/registries and
# POST /reload return, by its `kind` (None: the plain {label, detail} pair the
# registry loaders' own warnings make). The two producers below build these
# shapes, and the tests hold every warning to its kind's keys (#1949), so a new
# kind is one line here.
REGISTRY_WARNING_KEYS: dict[str | None, frozenset] = {
    None: frozenset({"label", "detail"}),
    "helper_anchor_mod_calls": frozenset(
        {"label", "kind", "entry", "anchor", "helper_file", "mod_uses", "advice", "detail"}),
    "mod_only_anchor": frozenset({"label", "kind", "entry", "anchors", "detail"}),
}


def helper_anchor_warnings(
    refs: list[VanillaBugRef],
    mod_root: str,
    vanilla_game: str | None,
    label: str = "vanilla_bug_registry",
) -> list[dict]:
    """Warn for each registry entry anchored on a vanilla helper file the mod
    calls into (#730).

    Each `file_basenames` entry is resolved to vanilla's `common/scripted_effects/`,
    `common/scripted_triggers/` and `common/script_values/` under `vanilla_game`
    (the mod's copy when the mod overrides that path, since vanilla's is then
    never loaded). When the mod mentions any of that file's top-level
    definitions, the entry can swallow mod errors and gets a warning:

        {"label", "kind": "helper_anchor_mod_calls", "entry", "anchor",
         "helper_file", "mod_uses": {definition: ["<rel>:<line>", ...]},
         "advice", "detail"}

    An entry carrying `- reviewed: helper anchor, ...` is skipped. A
    `- stack: vanilla only` entry (#863) is judged on the mod's `gui/` uses
    alone: an error raised through a script call has the calling mod file in
    its stack, which such an entry never tags, but a .gui reading a script
    value leaves no frame. Returns [] without vanilla game files.
    """
    if not vanilla_game:
        return []
    from script_helper_index import DEFINITION_DIRS, definitions_in_file

    hits: list[tuple[VanillaBugRef, str, str, list[str]]] = []
    for ref in refs:
        if any(r.lower().startswith(HELPER_ANCHOR_REVIEWED) for r in ref.reviewed):
            continue
        for basename in ref.file_basenames:
            for kind in DEFINITION_DIRS:
                rel = f"common/{kind}/{basename}"
                vanilla_path = os.path.join(vanilla_game, rel)
                if not os.path.isfile(vanilla_path):
                    continue
                mod_copy = os.path.join(mod_root, rel)
                origin, path = ("mod", mod_copy) if os.path.isfile(mod_copy) else ("vanilla", vanilla_path)
                defs = definitions_in_file(path, rel, kind, origin)
                hits.append((ref, basename, rel, sorted({d.name for d in defs})))
    if not hits:
        return []
    uses = mod_uses(mod_root, frozenset(n for _, _, _, names in hits for n in names))
    warnings: list[dict] = []
    for ref, basename, rel, names in hits:
        used = {n: uses[n] for n in names if uses.get(n)}
        if ref.vanilla_stack_only:
            used = {n: v for n, v in ((n, [u for u in v if u.startswith("gui/")]) for n, v in used.items()) if v}
        if not used:
            continue
        total = sum(len(v) for v in used.values())
        warnings.append({
            "label": label,
            "kind": "helper_anchor_mod_calls",
            "entry": ref.title,
            "anchor": basename,
            "helper_file": rel,
            "mod_uses": {n: v[:_HELPER_USES_SHOWN] for n, v in sorted(used.items())},
            "advice": HELPER_ANCHOR_ADVICE,
            "detail": (
                f"'{ref.title}' is anchored on vanilla helper file {rel}, and the mod "
                f"uses {len(used)} of its definitions ({', '.join(sorted(used))}; "
                f"{total} mention{'s' if total != 1 else ''}), so the entry also tags mod "
                f"errors whose call stack passes through it. {HELPER_ANCHOR_ADVICE}."
            ),
        })
    return warnings


# {vanilla_game: frozenset of file names}: vanilla doesn't change while a
# process runs.
_vanilla_basenames_cache: dict = {}
_ANCHOR_TREES = ("common", "events", "gui")


def _tree_basenames(root: str) -> set[str]:
    names: set[str] = set()
    for sub in _ANCHOR_TREES:
        for _dirpath, _dirs, files in os.walk(os.path.join(root, sub)):
            names.update(files)
    return names


def mod_only_anchor_warnings(
    refs: list[VanillaBugRef],
    mod_root: str,
    vanilla_game: str | None,
    label: str = "vanilla_bug_registry",
) -> list[dict]:
    """Warn for each vanilla entry anchored on a file name only the mod has
    (under `common/`, `events/` or `gui/`): the anchor tags the mod's own
    errors in that file as vanilla. A backticked mod path in an entry's body
    does it as easily as a heading (#873). `mod_low_priority` entries are
    anchored on mod files by design and skipped, and so is an entry carrying
    `- reviewed: mod anchor, <why>` (a mod file that replays vanilla content,
    such as the generated ideologies). Returns [] without vanilla game files.

        {"label", "kind": "mod_only_anchor", "entry", "anchors", "detail"}
    """
    if not vanilla_game:
        return []
    vanilla = _vanilla_basenames_cache.get(vanilla_game)
    if vanilla is None:
        vanilla = _vanilla_basenames_cache[vanilla_game] = frozenset(_tree_basenames(vanilla_game))
    mod = _tree_basenames(mod_root)
    out: list[dict] = []
    for ref in refs:
        if ref.kind == "mod_low_priority" or any(
                r.lower().startswith(MOD_ANCHOR_REVIEWED) for r in ref.reviewed):
            continue
        bad = sorted(b for b in ref.file_basenames if b in mod and b not in vanilla)
        if bad:
            out.append({
                "label": label,
                "kind": "mod_only_anchor",
                "entry": ref.title,
                "anchors": bad,
                "detail": (
                    f"'{ref.title}' is anchored on {', '.join(bad)}, which only the mod has, so "
                    "it tags the mod's own errors there as vanilla. Write the path without "
                    "backticks, move the entry to docs/audits/mod_known_noise.md, or, when the "
                    "mod file replays vanilla content, add `- reviewed: mod anchor, <why>`."
                ),
            })
    return out


_LINE_NUM_RE = re.compile(r":\d+")


def _normalize_for_signature_match(s: str) -> str:
    """Lowercase + collapse `:NNN` line references so version-shifted line numbers
    don't break the substring match. A signature's SIGNATURE_LINE_END becomes
    the line break that _signature_haystack gives every message's lines."""
    return _LINE_NUM_RE.sub(":N", s.lower().replace(SIGNATURE_LINE_END, "\n"))


def _signature_haystack(message: str) -> str:
    """The message as signatures are looked for in it: normalized, each line
    ended by a break and nothing else."""
    return "".join(line.rstrip() + "\n" for line in _normalize_for_signature_match(message).split("\n"))


def mod_frame_test(mod_root: str | None):
    """A predicate on an entry's `files`: true when any of them is a mod
    file (the path exists under `mod_root`). Existence is checked once per
    path and memoized for the predicate's life, so build one per tagging
    pass to see the tree as it is now. Without a `mod_root` every stack
    counts as having a mod frame, so a `- stack: vanilla only` entry tags
    nothing rather than everything.
    """
    if not mod_root:
        return lambda files: True
    memo: dict[str, bool] = {}

    def has_mod_frame(files) -> bool:
        for f in files:
            hit = memo.get(f)
            if hit is None:
                hit = memo[f] = os.path.isfile(os.path.join(mod_root, f.lstrip("/")))
            if hit:
                return True
        return False

    return has_mod_frame


def tag_vanilla_bugs(
    entries: list[LogEntry],
    by_basename: dict[str, list[VanillaBugRef]],
    by_source: dict[str, list[VanillaBugRef]] | None = None,
    mod_root: str | None = None,
) -> None:
    """Mutate entries: set `vanilla_bug_ref` on each that matches a registered vanilla bug.

    Two-stage match:
      1. Path-anchored (legacy) — file basename appears in entry.files.
      2. Source-anchored (fallback) — entry.source matches a `- source:` token from
         the registry. Used for engine-cpp-emit-point noise like
         `building_manager.cpp:1792` whose entries have no script-file path.

    Within each stage, the ref's signatures filter further: empty list = match
    purely on anchor; non-empty = ANY signature must appear (case-insensitive,
    normalized) in the message. Path-anchored wins over source-anchored when
    both are present, preserving legacy behavior.

    A ref carrying `- stack: vanilla only` matches only an entry with no mod
    frame: no path in `files` exists under `mod_root` (#863). Pass the mod's
    root; without it such refs match nothing (see mod_frame_test).
    """
    if not by_basename and not by_source:
        return
    by_source = by_source or {}
    has_mod_frame = mod_frame_test(mod_root)
    # Pre-normalize signatures once across both indexes.
    sig_cache: dict[int, list[str]] = {}
    for index in (by_basename, by_source):
        for refs in index.values():
            for ref in refs:
                if id(ref) not in sig_cache:
                    sig_cache[id(ref)] = [_normalize_for_signature_match(s) for s in ref.signatures]
    for e in entries:
        # Skip entries already tagged by an earlier registry pass — caller can
        # invoke this function twice (vanilla registry, then mod-noise registry)
        # without later passes overwriting earlier matches.
        if e.vanilla_bug_ref is not None:
            continue
        norm_msg = _signature_haystack(e.message)
        mod_frame: list[bool] = []  # computed on first need

        def matches(ref: VanillaBugRef) -> bool:
            sigs = sig_cache.get(id(ref), [])
            if sigs and not any(s in norm_msg for s in sigs):
                return False
            if ref.vanilla_stack_only:
                if not mod_frame:
                    mod_frame.append(has_mod_frame(e.files))
                return not mod_frame[0]
            return True

        matched: VanillaBugRef | None = None
        # Stage 1: path-anchored
        if e.files:
            for f in e.files:
                base = pathlib.Path(f).name
                for ref in by_basename.get(base, ()):
                    if matches(ref):
                        matched = ref
                        break
                if matched:
                    break
        # Stage 2: source-anchored (only if path-anchored didn't match)
        if matched is None and e.source and by_source:
            for ref in by_source.get(e.source, ()):
                if matches(ref):
                    matched = ref
                    break
        if matched:
            e.vanilla_bug_ref = matched.to_dict()


# ---------------------------------------------------------------------------
# GUI-injected scopes (docs/audits/open_issues.md L14)
# ---------------------------------------------------------------------------
# The load-time validator (jomini_effect.cpp:1139) reports every event target
# that script reads and no script sets. A .gui (or a loc string) that sets one
# with AddScope('name', ...) for a script value to read as scope:name sets it
# where the validator does not look, so the name is reported at every launch:
# the market charts' base_market, the Strategic Reserve's sr_rival, the budget
# panel's ~420 rows (2026-10-05). Tagging from the files that set them keeps
# the match exact: a name nothing sets still surfaces.
_GUI_ADDSCOPE_RE = re.compile(r"AddScope\(\s*'([A-Za-z0-9_]+)'")
_NEVER_SET_EVENT_TARGET_RE = re.compile(r"^Event target '([A-Za-z0-9_]+)' is used but is never set")

GUI_INJECTED_SCOPE_REF = VanillaBugRef(
    title="GUI-injected scope flagged never-set (a mod .gui or loc string sets it with AddScope)",
    file_basenames=[],
    source_anchors=["jomini_effect.cpp:1139", "jomini_effect.cpp:1144"],  # 1.14.5, 1.15
    signatures=[],
    anchor="docs/audits/mod_known_noise.md#jomini_effectcpp1139--gui-injected-scopes-flagged-never-set",
    kind="mod_low_priority",
    tracked_issue="docs/audits/open_issues.md#l14-gui-injected-event-targets-flagged-never-set",
)

_gui_scope_cache: dict[tuple[str, ...], tuple[tuple, frozenset[str]]] = {}


def gui_injected_scope_names(roots: list[str]) -> frozenset[str]:
    """Every name passed to `AddScope('<name>', ...)` in `.gui` / `.yml` files under `roots`.

    Memoized on the roots and the files' mtimes, so a /logs request after an edit
    sees the new names without a server restart.
    """
    files: list[tuple[str, float]] = []
    for root in roots:
        for dirpath, _dirs, names in os.walk(root):
            for name in names:
                if name.endswith((".gui", ".yml")):
                    path = os.path.join(dirpath, name)
                    try:
                        files.append((path, os.path.getmtime(path)))
                    except OSError:
                        continue
    stamp = tuple(sorted(files))
    key = tuple(roots)
    cached = _gui_scope_cache.get(key)
    if cached and cached[0] == stamp:
        return cached[1]
    found: set[str] = set()
    for path, _ in files:
        try:
            with open(path, encoding="utf-8-sig", errors="replace") as f:
                found.update(_GUI_ADDSCOPE_RE.findall(f.read()))
        except OSError:
            continue
    result = frozenset(found)
    _gui_scope_cache[key] = (stamp, result)
    return result


def tag_gui_injected_scopes(entries: list[LogEntry], names: frozenset[str]) -> None:
    """Tag `Event target 'X' is used but is never set` as L14 noise when a mod file sets X with AddScope.

    Skips entries an earlier registry pass already tagged, like tag_vanilla_bugs.
    """
    ref = GUI_INJECTED_SCOPE_REF.to_dict()
    for e in entries:
        if e.vanilla_bug_ref is not None:
            continue
        m = _NEVER_SET_EVENT_TARGET_RE.match(e.message)
        if m and m.group(1) in names:
            e.vanilla_bug_ref = dict(ref)


# ---------------------------------------------------------------------------
# Mod GUI context failures under vanilla's source-only entries (#1269)
# ---------------------------------------------------------------------------
# Three vanilla_known_bugs.md entries match a cpp source and a generic message
# (`wanted context of type`, `PdxDataFetchLocalizedData failed for`,
# `FetchData failed for`). Their lines name no file, so a mod GUI that draws a
# key outside the window the key was written for is tagged as vanilla's noise:
# on 2026-10-31 one mod bug put 40,010 lines under them and the canonical view
# showed none. What tells the mod's lines from vanilla's is the payload in
# quotes: the loc key, the data type, the expression. This pass takes the
# generic entry's tag off a line whose payload the mod's own GUI reaches.
#
# A mod GUI file at a vanilla path replaces a vanilla panel and carries
# vanilla's own keys, so only a file with no vanilla counterpart counts; which
# those are needs the install's GUI folders (see vanilla_gui_file_names). A
# mod-named file that redefines vanilla types (gui_modding_guide.md gotcha
# #30) is a copy of vanilla's markup too: its generator marks what the mod
# changed with `### MOD: ...` / `### END MOD ###`, and only those blocks count.
VANILLA_GUI_TREES = ("game", "jomini", "clausewitz")
MOD_GUI_UNTAG_NO_INSTALL = (
    "mod GUI untagging is limited to keys only the mod's loc defines: no vanilla GUI folder "
    "(<install>/game/gui) to tell the mod's own .gui files from its overrides of vanilla's, so a mod "
    "GUI that draws a vanilla key, or reads a data type, outside its window stays hidden under the "
    "source-only vanilla entries (pdx_data_callstack.cpp, pdx_gui_localize.cpp, "
    "pdx_data_localize_helper.cpp, pdx_data_localize.cpp); count those entries' payloads by hand (#1269)"
)
MOD_GUI_UNTAG_NO_VANILLA_LOC = (
    "mod GUI untagging: no vanilla loc snapshot (vanilla_parsed/localization_english.json), so a "
    "vanilla key a mod GUI draws is not followed to the data types it reads, and a key only the "
    "mod's loc defines can't be told from vanilla's"
)
# Files listed in a line's `mod_gui_context`; `file_count` covers the rest.
_MOD_GUI_FILES_SHOWN = 5

_GUI_STRING_RE = re.compile(r'"([^"\n]*)"')
_GUI_TEXT_PROP_RE = re.compile(r'\b(?:text|tooltip|raw_text)\s*=\s*"([^"\n]*)"')
_DATA_EXPR_RE = re.compile(r"\[([^\[\]\n]*)\]")
_QUOTED_ARG_RE = re.compile(r"'([^'\n]*)'")
# `Foo` in `Foo.Bar`, at the head of a chain: not after a `.`, and not inside
# a name. Quoted arguments are blanked first.
_DATA_ROOT_RE = re.compile(r"(?<![\w.])([A-Za-z_]\w*)\.(?=[A-Za-z_])")
_EXPR_HEAD_RE = re.compile(r"\s*([A-Za-z_]\w*)\s*\.")
# A chain head that is itself a call, with no object before it: `GetPlayer`,
# `AccessPlayer`, `GetVariableSystem`. A global function, not a data context.
_GLOBAL_FUNCTION_RE = re.compile(r"(?:Get|Access)[A-Z]")
# The global promotes of the 1.15.1 data-types dump (`Definition type: Global
# promote` in the Modding-Digests checkout's `docs/data_types_*.txt`) that
# _GLOBAL_FUNCTION_RE misses: spelled in mixed case, and starting with neither
# Get nor Access. `[LabelingHelper.GetX]` reads the promote, not a context the
# window holds, so it is matched like `GetPlayer` (see _is_global). Five are
# also a type's name (`LabelingHelper`, `PopupManager`, `InformationPanelBar`,
# `MapListPanelManager`, `RightClickMenuManager`); at a chain's head the name is
# the promote. GlobalPromoteTests compares this with the dump on a machine that
# has the checkout; refresh it on a vanilla bump.
GUI_GLOBAL_PROMOTES = frozenset({
    "Application", "EmptyScope", "GuiScope", "InformationPanelBar", "JominiPlayer", "LabelingHelper",
    "MapInteractions", "MapListPanelManager", "MultiplayerSynchronizationInfo", "MusicPlayer", "Outliner",
    "PdxAccount", "PopupManager", "PowerBlocPanel", "RightClickMenuManager", "ShipTemplateList",
    "SwayCountryPanel", "TimeKeeper", "WarManager",
})


def _is_global(name: str) -> bool:
    """Whether a chain head `name` is a global function or promote: one any
    panel can read with no context, so the name alone says nothing about whose
    expression it is."""
    return bool(_GLOBAL_FUNCTION_RE.match(name)) or name in GUI_GLOBAL_PROMOTES


_WHITESPACE_RE = re.compile(r"\s+")
_LOC_NEST_RE = re.compile(r"\$([A-Za-z_][\w.\-]*)(?:\|[^$\n]*)?\$")
# The generators' marks around what the mod changed in a copy of vanilla's
# markup (MOD_OPEN / MOD_CLOSE in gen_nation_tab.py and gen_law_effects_gui.py).
_MOD_BLOCK_OPEN_RE = re.compile(r"^\s*#+\s*MOD:")
_MOD_BLOCK_CLOSE_RE = re.compile(r"^\s*#+\s*END MOD\b")
# The payload of each of the five lines, by the cpp file that logs it (the
# line number moves with a patch). `type` is the context the engine wanted:
# `wanted context of type` (`pdx_data_callstack.cpp:16`) and `New data types
# does not contain a '<Type>' data context` (`:325`) are judged by it alone.
# `Data error in loc string '<key>'` (`pdx_data_localize.cpp:136` / `:151`)
# names the string the engine gave up on, a key or inline text.
_MOD_GUI_FETCH_SHAPES: dict[str, tuple[re.Pattern, ...]] = {
    "pdx_data_callstack.cpp": (
        re.compile(r"wanted context of type '(?P<type>[^']*)' for '(?P<payload>.*)'"),
        re.compile(r"New data types does not contain a '(?P<type>[^']*)'"),
    ),
    "pdx_gui_localize.cpp": (re.compile(r"PdxDataFetchLocalizedData failed for '(?P<payload>.*)'"),),
    "pdx_data_localize_helper.cpp": (re.compile(r"FetchData failed for '(?P<payload>.*)'"),),
    "pdx_data_localize.cpp": (re.compile(r"Data error in loc string '(?P<payload>.*)'"),),
}


class ModGuiRefs:
    """What the mod's own GUI can put in a data-context failure line.

    `keys`: loc key (or inline text) -> the `.gui` files that draw it: the
    mod-owned files, directly or through a key they name, and for a key only
    the mod's loc defines any file that names it. `mod_loc_keys`: every key
    only the mod's loc defines -> the loc file that defines it. `types`: data
    type at the head of a `[Foo.Bar]` chain -> the mod-owned `.gui` files that
    read it, directly or in the value of a key they draw. `expressions`: each
    `[...]` expression of that markup and those values that reads a global
    function or promote, without its whitespace -> the same files (see
    expression_files). `vanilla_expressions`: the same of vanilla's loc
    values (see vanilla_writes). `warnings`: what could not be built, and why.
    """
    __slots__ = ("keys", "mod_loc_keys", "types", "expressions", "vanilla_expressions", "warnings",
                 "_found", "_vanilla_found")

    def __init__(self, keys: dict[str, tuple[str, ...]] | None = None,
                 mod_loc_keys: dict[str, str] | None = None,
                 types: dict[str, tuple[str, ...]] | None = None,
                 warnings: tuple[str, ...] = (),
                 expressions: dict[str, tuple[str, ...]] | None = None,
                 vanilla_expressions: frozenset[str] = frozenset()):
        self.keys = keys or {}
        self.mod_loc_keys = mod_loc_keys or {}
        self.types = types or {}
        self.expressions = expressions or {}
        self.vanilla_expressions = vanilla_expressions
        self.warnings = tuple(warnings)
        self._found: dict[str, tuple[str, ...]] = {}
        self._vanilla_found: dict[str, bool] = {}

    def expression_files(self, expression: str) -> tuple[str, ...]:
        """The mod files in whose markup `expression` occurs as the engine
        prints it: whitespace aside, and as a whole chain or call, not as the
        start of a longer name or chain (`GetPlayer.GetName` is not in
        `GetPlayer.GetNameNoFormatting`, nor in `GetPlayer.GetName.Foo`)."""
        wanted = _WHITESPACE_RE.sub("", expression)
        hit = self._found.get(wanted)
        if hit is None:
            files: set[str] = set()
            for written in _written_whole(wanted, self.expressions):
                files.update(self.expressions[written])
            hit = self._found[wanted] = tuple(sorted(files))
        return hit

    def vanilla_writes(self, expression: str) -> bool:
        """Whether vanilla's loc also writes `expression`, in the same sense as
        expression_files. Such a line can be vanilla's as well as the mod's,
        and nothing in it says which (`GetPlayer.GetTooltipTag`, the tag both
        put on a tooltip link, was 568 of the 568 global-headed vanilla lines
        the pass let through on 2026-11-13), so it keeps its tag."""
        wanted = _WHITESPACE_RE.sub("", expression)
        hit = self._vanilla_found.get(wanted)
        if hit is None:
            hit = self._vanilla_found[wanted] = any(
                True for _ in _written_whole(wanted, self.vanilla_expressions))
        return hit


def _written_whole(wanted: str, writings: Iterable[str]) -> Iterator[str]:
    """Each of `writings` (expressions without whitespace) in which `wanted`
    occurs as a whole chain or call (see ModGuiRefs.expression_files)."""
    if not wanted:
        return
    whole = re.compile(r"(?<![\w.])" + re.escape(wanted) + r"(?![\w.])")
    for written in writings:
        if wanted in written and whole.search(written):
            yield written


_vanilla_gui_names_cache: dict[str, frozenset[str]] = {}


def vanilla_gui_file_names(base_game_path: str | None) -> frozenset[str] | None:
    """Every file under the install's `game/gui`, `jomini/gui` and
    `clausewitz/gui`, as the engine mounts it (`gui/...`, lowercased). A mod
    GUI file at one of these paths replaces a vanilla file. None when there is
    no `game/gui` to read (a cloud container, CI). Read once per process.
    """
    if not base_game_path or not os.path.isdir(os.path.join(base_game_path, "game", "gui")):
        return None
    cached = _vanilla_gui_names_cache.get(base_game_path)
    if cached is not None:
        return cached
    found: set[str] = set()
    for tree in VANILLA_GUI_TREES:
        top = os.path.join(base_game_path, tree)
        for dirpath, _dirs, names in os.walk(os.path.join(top, "gui")):
            for name in names:
                rel = os.path.relpath(os.path.join(dirpath, name), top)
                found.add(rel.replace("\\", "/").lower())
    result = _vanilla_gui_names_cache[base_game_path] = frozenset(found)
    return result


_VANILLA_LOC_SNAPSHOT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "vanilla_parsed", "localization_english.json")
_vanilla_loc_cache: dict[str, tuple[float, dict[str, str]]] = {}
# Stands in for a missing snapshot: one object, so the memo's identity check holds.
_NO_VANILLA_LOC: dict[str, str] = {}


def _vanilla_loc_snapshot(path: str | None = None) -> dict[str, str] | None:
    """Vanilla's English loc from the committed snapshot, or None without one."""
    path = path or _VANILLA_LOC_SNAPSHOT
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        return None
    cached = _vanilla_loc_cache.get(path)
    if cached and cached[0] == mtime:
        return cached[1]
    try:
        with open(path, encoding="utf-8") as f:
            loc = json.load(f)
    except (OSError, ValueError):
        return None
    _vanilla_loc_cache[path] = (mtime, loc)
    return loc


def _data_types(text: str) -> list[str]:
    """The name at the head of each data chain in `text`'s `[...]` expressions,
    in order, less the script-loc scope names.

    A GUI data type is spelled in mixed case (`Country`, `PopsOverviewPanel`).
    A name with no lower-case letter (`SCOPE`, `ROOT`, `THIS`, `PREV`,
    `TARGET_COUNTRY`, `BUILDING_TYPE`) is a scope a script-side loc string is
    handed by whatever effect or tooltip renders it, not a context a window
    holds: no GUI file sets one, and they head two in five of vanilla's own
    expressions, so they never count.

    Nor does a global function or promote (see _is_global): it needs no
    context, every panel calls `GetPlayer`, and so reading it says nothing
    about whose line a failure is. Those are matched by the whole expression
    instead (_global_expressions, ModGuiRefs.expression_files).
    """
    out: list[str] = []
    if "." not in text:
        return out
    for body in _DATA_EXPR_RE.findall(text):
        for root in _DATA_ROOT_RE.findall(_QUOTED_ARG_RE.sub("''", body)):
            if root not in out and not root.isupper() and not _is_global(root):
                out.append(root)
    return out


def _global_expressions(text: str) -> list[str]:
    """Each `[...]` expression of `text` that reads a global function or
    promote, without its whitespace."""
    out: list[str] = []
    if "." not in text:
        return out
    for body in _DATA_EXPR_RE.findall(text):
        roots = _DATA_ROOT_RE.findall(_QUOTED_ARG_RE.sub("''", body))
        if any(_is_global(root) for root in roots):
            out.append(_WHITESPACE_RE.sub("", body))
    return out


def _expressions(payload: str) -> list[tuple[str, str]]:
    """(head, expression) of each `[...]` in an inline text, else of `payload`
    itself. The head is the name the expression starts with (`Foo` of
    `Foo.Bar( Baz.Get )`): a chain passed as an argument is not the line's
    subject."""
    out = []
    for body in (_DATA_EXPR_RE.findall(payload) if "[" in payload else [payload]):
        m = _EXPR_HEAD_RE.match(body)
        if m:
            out.append((m.group(1), body))
    return out


def _mod_blocks(text: str) -> tuple[str, str] | None:
    """(inside, outside) the `### MOD: ...` / `### END MOD ###` blocks of a GUI
    file's text, or None when it has no closed block."""
    inside: list[str] = []
    outside: list[str] = []
    block: list[str] | None = None
    for line in text.split("\n"):
        if block is not None:
            if _MOD_BLOCK_OPEN_RE.match(line):  # never closed: not a block
                outside += block
                block = [line]
                continue
            block.append(line)
            if _MOD_BLOCK_CLOSE_RE.match(line):
                inside += block
                block = None
        elif _MOD_BLOCK_OPEN_RE.match(line):
            block = [line]
        else:
            outside.append(line)
    outside += block or []
    return ("\n".join(inside), "\n".join(outside)) if inside else None


def _tree_files(mod_root: str, sub: str, ext: str) -> list[tuple[str, str, float]]:
    """(path, path under mod_root, mtime) of each `ext` file under `sub`, sorted."""
    out = []
    for dirpath, dirs, names in os.walk(os.path.join(mod_root, sub)):
        dirs.sort()
        for name in sorted(names):
            if name.endswith(ext):
                path = os.path.join(dirpath, name)
                try:
                    out.append((path, os.path.relpath(path, mod_root).replace("\\", "/"),
                                os.path.getmtime(path)))
                except OSError:
                    continue
    return out


# {mod_root: (vanilla_gui_files, vanilla_loc, stamp, ModGuiRefs)}, the latest only.
_mod_gui_refs_cache: dict = {}
# (vanilla_loc, its global-headed expressions), for the latest loc object.
_vanilla_expressions_cache: list = []


def _vanilla_global_expressions(vanilla_loc: dict[str, str]) -> frozenset[str]:
    """Each `[...]` expression of vanilla's loc values that reads a global
    function or promote, without its whitespace (see ModGuiRefs.vanilla_writes)."""
    if _vanilla_expressions_cache and _vanilla_expressions_cache[0] is vanilla_loc:
        return _vanilla_expressions_cache[1]
    found = frozenset(x for value in vanilla_loc.values() for x in _global_expressions(value))
    _vanilla_expressions_cache[:] = [vanilla_loc, found]
    return found


def mod_gui_references(
    mod_root: str,
    vanilla_gui_files: frozenset[str] | None,
    vanilla_loc: dict[str, str] | None = None,
) -> ModGuiRefs:
    """The loc keys and data types the mod's own GUI reaches (#1269).

    A mod `.gui` file is the mod's own when `vanilla_gui_files` (see
    vanilla_gui_file_names) has no file at its path. Of such a file that
    marks `### MOD:` / `### END MOD ###` blocks (a generated copy of vanilla
    types under a mod file name), only the blocks are the mod's own. From the
    mod's own markup:

      - keys: every `text =` / `tooltip =` / `raw_text =` value, every quoted
        loc key inside a `[...]` expression, and every key those keys' values
        nest (`$KEY$`, a quoted key in an expression), in the mod's English
        loc or vanilla's;
      - types: the head of every `[Foo.Bar]` chain in that markup and in the
        values of those keys (see _data_types for what is no data type);
      - expressions: every `[...]` expression there that reads a global
        function or promote, which only a whole-expression match can
        attribute; and `vanilla_expressions`, the same of vanilla's loc, for
        what such a match cannot attribute.

    A type only other mod loc reads is not in `types`: script-side loc
    (events, modifiers, tooltips of effects) reads scopes whichever window
    draws it, as vanilla's does.

    `mod_loc_keys` holds every key the mod's loc defines and vanilla's does
    not. Such a key is the mod's whichever file draws it, an override of a
    vanilla panel included, so `keys` also lists the files outside the mod's
    own markup that name one.

    `vanilla_loc` is vanilla's {key: value}, which is how a vanilla key the
    mod draws leads to the type it reads; by default the committed
    `vanilla_parsed/` snapshot. With `vanilla_gui_files` None no markup can be
    called the mod's own: `keys` holds only the files that name a mod-only
    key, `types` is empty, and `warnings` says so. Memoized on the files'
    mtimes, like gui_injected_scope_names.
    """
    warnings: list[str] = []
    if vanilla_gui_files is None:
        warnings.append(MOD_GUI_UNTAG_NO_INSTALL)
    if vanilla_loc is None:
        vanilla_loc = _vanilla_loc_snapshot()
        if vanilla_loc is None:
            vanilla_loc = _NO_VANILLA_LOC
            warnings.append(MOD_GUI_UNTAG_NO_VANILLA_LOC)
    gui_files = _tree_files(mod_root, "gui", ".gui")
    loc_files = _tree_files(mod_root, os.path.join("localization", "english"), ".yml")
    if not gui_files:
        warnings.append(f"mod GUI untagging: no .gui file under {os.path.join(mod_root, 'gui')}; "
                        "is that the mod's checkout?")
    stamp = tuple((rel, mtime) for _, rel, mtime in gui_files + loc_files)
    cached = _mod_gui_refs_cache.get(mod_root)
    if cached and cached[0] == vanilla_gui_files and cached[1] is vanilla_loc and cached[2] == stamp:
        return cached[3]

    from mod_state import iter_loc_lines
    from script_helper_index import blank_comments

    def read(path: str) -> str:
        try:
            with open(path, encoding="utf-8-sig", errors="replace") as f:
                return f.read()
        except OSError:
            return ""

    mod_loc: dict[str, str] = {}
    mod_loc_keys: dict[str, str] = {}
    for path, rel, _ in loc_files:
        for key, value in iter_loc_lines(read(path)):
            mod_loc[key] = value
            if vanilla_loc is not _NO_VANILLA_LOC and key not in vanilla_loc:
                mod_loc_keys[key] = rel

    def value_of(key: str) -> str | None:
        value = mod_loc.get(key)
        return vanilla_loc.get(key) if value is None else value

    links: dict[str, tuple[list[str], list[str], list[str]]] = {}

    def links_of(key: str) -> tuple[list[str], list[str], list[str]]:
        """(the types `key`'s value reads, its global-function expressions,
        the keys it nests)."""
        hit = links.get(key)
        if hit is None:
            value = value_of(key) or ""
            nested = set(_LOC_NEST_RE.findall(value))
            for body in _DATA_EXPR_RE.findall(value):
                nested.update(_QUOTED_ARG_RE.findall(body))
            hit = links[key] = (_data_types(value), _global_expressions(value),
                                sorted(k for k in nested if value_of(k) is not None))
        return hit

    def named(text: str) -> tuple[list[str], set[str]]:
        """(the text property values, the quoted names inside expressions) of
        GUI markup whose comments are blanked."""
        values = [v.strip() for v in _GUI_TEXT_PROP_RE.findall(text)]
        quoted: set[str] = set()
        for string in _GUI_STRING_RE.findall(text):
            for body in _DATA_EXPR_RE.findall(string):
                quoted.update(_QUOTED_ARG_RE.findall(body))
        return [v for v in values if v], quoted

    keys: dict[str, set[str]] = defaultdict(set)
    types: dict[str, set[str]] = defaultdict(set)
    expressions: dict[str, set[str]] = defaultdict(set)
    for path, rel, _ in gui_files:
        own, other = "", read(path)
        if vanilla_gui_files is not None and rel.lower() not in vanilla_gui_files:
            own, other = _mod_blocks(other) or (other, "")
        if other:
            values, quoted = named(blank_comments(other)[0])
            for key in quoted.union(values):
                if key in mod_loc_keys:
                    keys[key].add(rel)
        if not own:
            continue
        own = blank_comments(own)[0]
        values, quoted = named(own)
        for value in values:
            keys[value].add(rel)
        for string in _GUI_STRING_RE.findall(own):
            for name in _data_types(string):
                types[name].add(rel)
            for written in _global_expressions(string):
                expressions[written].add(rel)
        todo = [k for k in quoted.union(values) if value_of(k) is not None]
        seen = set(todo)
        while todo:
            key = todo.pop()
            keys[key].add(rel)
            read_types, written_here, nested = links_of(key)
            for name in read_types:
                types[name].add(rel)
            for written in written_here:
                expressions[written].add(rel)
            for k in nested:
                if k not in seen:
                    seen.add(k)
                    todo.append(k)

    result = ModGuiRefs({k: tuple(sorted(v)) for k, v in keys.items()}, mod_loc_keys,
                        {t: tuple(sorted(v)) for t, v in types.items()}, tuple(warnings),
                        {x: tuple(sorted(v)) for x, v in expressions.items()},
                        _vanilla_global_expressions(vanilla_loc))
    _mod_gui_refs_cache[mod_root] = (vanilla_gui_files, vanilla_loc, stamp, result)
    return result


def _mod_gui_hit(refs: ModGuiRefs, m: re.Match) -> tuple[dict, tuple[str, ...]] | None:
    """What of the mod's a matched line names: ({key or type}, the files)."""
    wanted = m.groupdict().get("type")
    if wanted is not None:
        # The engine names the context it lacked. The expression after it is
        # no second chance: a chain passed as an argument is not the subject.
        return ({"type": wanted}, refs.types[wanted]) if wanted in refs.types else None
    payload = m.group("payload").strip()
    if payload in refs.keys:
        return {"key": payload}, refs.keys[payload]
    if payload in refs.mod_loc_keys:
        return {"key": payload}, (refs.mod_loc_keys[payload],)
    for head, expression in _expressions(payload):
        if _is_global(head):
            # Every panel calls GetPlayer: only the expression can say whose,
            # and not when vanilla's loc writes it too.
            files = refs.expression_files(expression)
            if files and not refs.vanilla_writes(expression):
                return {"expression": expression.strip()}, files
        elif head in refs.types:
            return {"type": head}, refs.types[head]
    return None


def untag_mod_gui_fetches(entries: list[LogEntry], refs: ModGuiRefs,
                          registries: tuple[dict[str, list[VanillaBugRef]], ...],
                          mod_root: str | None = None) -> None:
    """Take a generic vanilla entry's tag off a GUI data-context failure the
    mod's own GUI reaches, so it shows as an untagged mod error (#1269).

    An entry qualifies when its message is one of the five lines of
    _MOD_GUI_FETCH_SHAPES, a vanilla registry entry tagged it, and that entry
    is generic: none of its signatures reaches into the quoted part of the
    line. It is the mod's when

      - `PdxDataFetchLocalizedData failed for '<key>'`, `FetchData failed
        for '<expr>'` or `Data error in loc string '<key>'` names a key in
        `refs.keys` or `refs.mod_loc_keys`, or an expression whose head is in
        `refs.types`, or, where the head is a global function or promote
        (`GetPlayer.…`, `LabelingHelper.…`), an expression the mod's own
        markup writes (`refs.expression_files`) and vanilla's loc does not
        (`refs.vanilla_writes`);
      - `wanted context of type '<Type>' for '<expr>'` or `New data types does
        not contain a '<Type>' data context` names a type in `refs.types` (the
        wanted type alone).

    Such a line gets `mod_gui_context`: `key`, `type` or `expression`, the mod
    `files` that reach it (the first few, with `file_count`), and `untagged_from`, the
    title of the entry that had hidden it. A payload only vanilla's GUI
    reaches keeps its tag.

    A registry entry that names the line keeps or gets it: when an entry of
    `registries` (the `by_source` indexes of both registries, vanilla's first)
    matches the line with a signature that reaches into the quoted part
    (`wanted context of type 'Country' for 'Country.GetFoo`), the line carries
    that entry's tag, whichever kind it is and wherever it sits in its
    document, and whether or not the mod's GUI still reaches it: a watch
    entry put on a line this pass showed keeps the line after the mod stops
    reading that type. That is how a line this pass shows is registered, or
    watched. `mod_root` is tag_vanilla_bugs': for `- stack: vanilla only`
    entries.

    Run it after the registry passes, on every tagging run: it also clears the
    `mod_gui_context` an earlier run left on a cached entry.
    """
    has_mod_frame = mod_frame_test(mod_root)
    signatures: dict[int, list[str]] = {}
    seen: dict[tuple, tuple[list[VanillaBugRef], list[VanillaBugRef]]] = {}

    def matching(e: LogEntry, quote_at: int) -> tuple[list[VanillaBugRef], list[VanillaBugRef]]:
        """(the generic, the naming) entries that match `e`, in registry order."""
        key = (e.source, e.message, quote_at, tuple(e.files))
        hit = seen.get(key)
        if hit is None:
            hit = seen[key] = _matching(e, quote_at)
        return hit

    def _matching(e: LogEntry, quote_at: int) -> tuple[list[VanillaBugRef], list[VanillaBugRef]]:
        norm = _signature_haystack(e.message)
        generic: list[VanillaBugRef] = []
        naming: list[VanillaBugRef] = []
        for index in registries:
            for ref in index.get(e.source, ()):
                sigs = signatures.get(id(ref))
                if sigs is None:
                    sigs = signatures[id(ref)] = [_normalize_for_signature_match(s) for s in ref.signatures]
                found = [s for s in sigs if s in norm]
                if (sigs and not found) or (ref.vanilla_stack_only and has_mod_frame(e.files)):
                    continue
                names = any(norm.rfind(s) + len(s) > quote_at for s in found)
                (naming if names else generic).append(ref)
        return generic, naming

    for e in entries:
        e.mod_gui_context = None
        ref = e.vanilla_bug_ref
        if ref is None or ref.get("kind") not in VANILLA_KINDS:
            continue
        line = e.message.split("\n", 1)[0]
        m = next(filter(None, (shape.search(line) for shape in _MOD_GUI_FETCH_SHAPES.get(e.source_file, ()))),
                 None)
        if not m:
            continue
        quoted = m.start("type") if m.groupdict().get("type") is not None else m.start("payload")
        generic, naming = matching(e, len(_normalize_for_signature_match(line[:quoted])))
        if not any(g.title == ref.get("title") and g.anchor == ref.get("section") for g in generic):
            continue  # tagged by an entry that names the line, or by a path anchor
        if naming:
            # Whether or not the mod still reaches it: a watch entry put on a
            # line this pass showed must not lapse when the mod stops reading.
            e.vanilla_bug_ref = naming[0].to_dict()
            continue
        hit = _mod_gui_hit(refs, m)
        if hit is None:
            continue
        context, files = hit
        context["files"] = list(files[:_MOD_GUI_FILES_SHOWN])
        context["file_count"] = len(files)
        context["untagged_from"] = ref.get("title")
        e.mod_gui_context = context
        e.vanilla_bug_ref = None


_mod_gui_warned: set[str] = set()


def new_mod_gui_warnings(refs: ModGuiRefs) -> list[str]:
    """`refs.warnings` not yet returned in this process: for a caller that
    logs them (the server, on every /logs request) to say each once."""
    fresh = [w for w in refs.warnings if w not in _mod_gui_warned]
    _mod_gui_warned.update(fresh)
    return fresh


def apply_known_noise_modes(entries: list[LogEntry], vanilla_mode: str = "show",
                            mod_noise_mode: str = "show") -> list[LogEntry]:
    """Apply `?vanilla_bugs=` and `?mod_noise=` (each show|hide|only) to
    entries already tagged by tag_vanilla_bugs / tag_gui_injected_scopes.

    `hide` drops the entries of that kind; `only` on either keeps just the
    entries of the kinds asked for. A watch-list entry (WATCH_KIND) is neither:
    it stays under `hide` and is left out by `only`.
    """
    def is_vanilla(e: LogEntry) -> bool:
        return e.vanilla_bug_ref is not None and e.vanilla_bug_ref.get("kind") in VANILLA_KINDS

    def is_mod_noise(e: LogEntry) -> bool:
        return e.vanilla_bug_ref is not None and e.vanilla_bug_ref.get("kind") == MOD_NOISE_KIND

    only = vanilla_mode == "only" or mod_noise_mode == "only"
    out = []
    for e in entries:
        v, m = is_vanilla(e), is_mod_noise(e)
        if (vanilla_mode == "hide" and v) or (mod_noise_mode == "hide" and m):
            continue
        if only and not ((vanilla_mode == "only" and v) or (mod_noise_mode == "only" and m)):
            continue
        out.append(e)
    return out


def filter_entries(
    entries: list[LogEntry],
    *,
    q: str | None = None,
    file_glob: str | None = None,
    source: str | None = None,
    category: str | None = None,
    since: str | None = None,
) -> list[LogEntry]:
    out = entries
    if q:
        ql = q.lower()
        out = [e for e in out if ql in e.message.lower()]
    if file_glob:
        out = [e for e in out if any(fnmatch.fnmatch(f, file_glob) for f in e.files)]
    if source:
        out = [e for e in out if source in e.source]
    if category:
        out = [e for e in out if e.category == category]
    if since:
        out = [e for e in out if e.time and e.time >= since]
    return out


def dedupe(
    entries: list[LogEntry],
    key: str = "message+file",
) -> list[dict]:
    """Collapse runs of identical lines. Returns a list of dicts with
    `first_seen`, `last_seen`, `repeated_times`, plus the entry data."""
    groups: "OrderedDict[tuple, list[LogEntry]]" = OrderedDict()
    for e in entries:
        if key == "exact":
            k = (e.time, e.source, e.message)
        elif key == "message":
            k = (e.message,)
        elif key == "message+file":
            # Normalize line numbers in messages so "near line: 32" != "near line: 64"
            normalized_msg = re.sub(r"\d+", "<n>", e.message)
            k = (e.category, normalized_msg, tuple(e.files))
        elif key == "category":
            k = (e.category,)
        else:
            k = (e.message,)
        groups.setdefault(k, []).append(e)
    out: list[dict] = []
    for group in groups.values():
        first = group[0]
        last = group[-1]
        rep = len(group)
        d = first.to_dict(include_message=True)
        d["first_seen"] = first.time
        d["last_seen"] = last.time
        d["repeated_times"] = rep
        out.append(d)
    return out


def summarize(entries: list[LogEntry]) -> dict:
    """Category histogram + top-N most-repeated messages, for ?summary=true."""
    cats: dict[str, int] = defaultdict(int)
    for e in entries:
        cats[e.category] += 1
    deduped = dedupe(entries, key="message+file")
    top_repeats = sorted(
        ({**d, "repeated_times": d["repeated_times"]} for d in deduped if d["repeated_times"] > 1),
        key=lambda d: -d["repeated_times"],
    )[:25]
    return {
        "total_entries": len(entries),
        "categories": dict(sorted(cats.items(), key=lambda kv: -kv[1])),
        "top_repeats": [
            {
                "category": d["category"],
                "source": d["source"],
                "message": d["message"][:200],
                "repeated_times": d["repeated_times"],
                "first_seen": d.get("first_seen"),
                "last_seen": d.get("last_seen"),
            }
            for d in top_repeats
        ],
    }


def diff_against_backup(current_entries: list[LogEntry], backup_entries: list[LogEntry]) -> dict:
    """Return entries new in `current` vs entries no longer present in `backup`.

    Comparison is on (category, normalized_message, files) so unrelated
    timestamps and line numbers don't trip the diff.
    """
    def _key(e: LogEntry):
        normalized_msg = re.sub(r"\d+", "<n>", e.message)
        return (e.category, normalized_msg, tuple(e.files))

    current_keys = {_key(e) for e in current_entries}
    backup_keys = {_key(e) for e in backup_entries}

    new_only = [e.to_dict() for e in current_entries if _key(e) not in backup_keys]
    gone = [e.to_dict() for e in backup_entries if _key(e) not in current_keys]
    # Dedup the "new" list so a single new error appearing 100x doesn't flood the diff.
    seen: set[tuple] = set()
    deduped_new: list[dict] = []
    for entry in new_only:
        k = (entry["category"], entry.get("message", ""), tuple(entry.get("files", [])))
        if k not in seen:
            seen.add(k)
            deduped_new.append(entry)
    return {
        "added": deduped_new,
        "removed_categories": _category_histogram(gone),
        "added_count_raw": len(new_only),
        "added_count_unique": len(deduped_new),
        "removed_count": len(gone),
    }


def _category_histogram(entries: list[dict]) -> dict[str, int]:
    out: dict[str, int] = defaultdict(int)
    for e in entries:
        out[e.get("category", "other")] += 1
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


# ---------------------------------------------------------------------------
# Sessions: cluster mtimes (within 5 min of each other) into runs.
# ---------------------------------------------------------------------------
def cluster_sessions(infos: list[LogFileInfo], window_seconds: float = 300.0) -> list[dict]:
    sorted_infos = sorted(infos, key=lambda i: i.mtime or 0.0, reverse=True)
    sessions: list[list[LogFileInfo]] = []
    for info in sorted_infos:
        if not info.mtime:
            continue
        if not sessions:
            sessions.append([info])
            continue
        last_mtime = sessions[-1][-1].mtime
        if abs(info.mtime - last_mtime) <= window_seconds:
            sessions[-1].append(info)
        else:
            sessions.append([info])
    out: list[dict] = []
    for s in sessions:
        latest = max(i.mtime for i in s)
        earliest = min(i.mtime for i in s)
        out.append({
            "started": datetime.fromtimestamp(earliest, tz=timezone.utc).isoformat(timespec="seconds"),
            "last_write": datetime.fromtimestamp(latest, tz=timezone.utc).isoformat(timespec="seconds"),
            "files": [i.label for i in s],
            "families": sorted({i.family for i in s}),
        })
    return out


# ---------------------------------------------------------------------------
# Markdown digest (called by /reload)
# ---------------------------------------------------------------------------
def render_error_log_digest(logs_dir: str, mod_path: str) -> str:
    """Produce docs/engine/error_log_digest.md from the current error.log + diff vs error.1.log."""
    infos = list_logs(logs_dir)
    by_gen = {(i.family, i.generation): i for i in infos if i.family == "error"}
    current = by_gen.get(("error", 0))
    prev = by_gen.get(("error", 1))
    if current is None:
        return "# Error Log Digest\n\nNo current `error.log` found.\n"

    current_entries = parse_log(current.path)
    current_mod = filter_external_mods(filter_mod_only(current_entries))
    summary = summarize(current_mod)

    out: list[str] = []
    out.append("<!-- Auto-generated by mod_state_server. Do not hand-edit. -->")
    out.append("")
    out.append(f"# Error Log Digest — `{current.label}`")
    out.append("")
    if current.mtime:
        ts = datetime.fromtimestamp(current.mtime, tz=timezone.utc).isoformat(timespec="seconds")
        out.append(f"Source: `{current.path}` (mtime {ts})")
        out.append("")
    out.append(
        f"Total parsed lines: **{summary['total_entries']}** "
        f"(of which **{len(current_mod)}** reference mod files)."
    )
    out.append("")
    out.append("## Categories")
    out.append("")
    out.append("| Category | Count |")
    out.append("|---|---|")
    for cat, n in summary["categories"].items():
        out.append(f"| `{cat}` | {n} |")
    out.append("")
    if summary["top_repeats"]:
        out.append("## Most-repeated lines (top 25)")
        out.append("")
        for r in summary["top_repeats"]:
            out.append(
                f"- ×{r['repeated_times']} [{r['category']}] `{r['source']}` — "
                f"{r['message']}"
            )
        out.append("")
    if prev is not None:
        prev_entries = parse_log(prev.path)
        prev_mod = filter_external_mods(filter_mod_only(prev_entries))
        diff = diff_against_backup(current_mod, prev_mod)
        out.append(f"## Diff vs `{prev.label}`")
        out.append("")
        out.append(
            f"- Added (unique): **{diff['added_count_unique']}** "
            f"(raw count {diff['added_count_raw']})"
        )
        out.append(f"- Removed: **{diff['removed_count']}**")
        out.append("")
        if diff["added"]:
            out.append("### New since last launch")
            out.append("")
            for entry in diff["added"][:50]:
                out.append(
                    f"- [{entry.get('category', 'other')}] `{entry.get('source', '')}` — "
                    f"{(entry.get('message') or '')[:200]}"
                )
            if len(diff["added"]) > 50:
                out.append(f"- … and {len(diff['added']) - 50} more")
            out.append("")
    return "\n".join(out) + "\n"
