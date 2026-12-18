"""Flag live GUI text and tooltips whose loc runs long (#1213, #1202 finding 7).

The owner's rule (2026-10-27): tooltips are short, and the rules of a system
live in its collapsed "How X Works" section, not in a live hover. The GUI and
localization audit (#1202) measured the gap by hand: 303 loc keys referenced
from `.gui` files, outside How sections, ran over 300 rendered characters,
and 132 over 500. The longest were Banking's Monetary Policy row tooltips, at
900 to 3,850 characters each. This audit keeps that measure running.

What is checked
---------------
Every loc key a mod `.gui` file names:

- as a `text = "key"` or `tooltip = "key"` property, and
- as a quoted argument of `Localize('key')`, or a comma-led one of
  `SelectLocalization( …, 'a', 'b' )`, `AddLocalizationIf` or `AddTextIf`, in
  any quoted value (`check_gui_lint.loc_args`, the lint's rule).

A key counts when the mod's English loc defines it (`localization/english/`,
`replace/` included, `te_unused_l_english.yml` skipped) and at least one
reference sits outside a How section. A reference is in a How section when it,
or a block around it, is named for one (a `how` or `help` token: `type
te_budget_how_note`, `te_un_help_standing`, a system's Help page
`te_<key>_help_body`) or is shown only while a How toggle is open (`visible =
"[GetVariableSystem.Exists('te_cm_how_it_works_open')]"`, the How sections
left in a panel; `gui_tree.opens_how_section`). A key whose own name has a
`how` token (`te_tax_how_passage`) is How text wherever it is used.
`gui/te_debug_*.gui`, the console-only panels, are not read.

Rendered length
---------------
The loc value as the player reads it, measured in characters:

- each `$key$` splice is replaced by that key's text (mod first, then vanilla
  from the committed `vanilla_parsed/` snapshot), recursively; a `$NAME$`
  that names no key, a script parameter, counts as one character;
- `[X.GetCustom('name')]` prints one loc line picked by the entry `name` in
  `common/customizable_localization/`. Each `localization_key` of the entry
  is rendered the same way and the **longest** counts: a hover is judged at
  its longest state (#2293; the cartel chip read 967 characters in game and
  under 500 here). An entry the mod doesn't define (vanilla's) counts as one;
- `[concept_x]` counts as the concept's name (the loc of `concept_x`, mod or
  vanilla) and `[Concept('concept_x', 'label')]` as its label;
- every other `[...]` data expression counts as one character, whatever it
  prints: the audit can't know how long a name or a modifier list renders,
  so it undercounts rather than guesses;
- a text icon (`@oil!`) counts as one; format codes (`#b `, `#tooltippable;
  tooltip:… `, `#!`) count as none; `\\n` counts as one.

The scan in #1202 counted every `[...]` as one. A key is flagged over 500 characters
(`THRESHOLD`; `--threshold N` for a wider look). That is above all but 9 of
vanilla's 4,722 tooltip keys (`*_tt`, `*_tooltip`, measured the same way:
vanilla's 99th percentile is 311 and its longest 718), and about the mod's own
97th percentile of GUI-referenced keys. 300 would flag twice as many keys, a
good share of them data breakdowns that read as a table.

Suppression is check-tagged and trails the key's loc line (the definition
that wins: the last file in name order), as `loc_script_value_audit` does:

    my_tt:0 "..." # REVIEWED 2026-10-27 (long_tooltip): a reference card on purpose

Keep the rationale free of `"`. A tag on a line whose key is not flagged is
stale and fails `--strict`.

The backlog
-----------
Counting custom loc and concept names (#2293) put 105 keys over the limit
that had passed while each counted as one. Nobody has reviewed them, so they
carry no `REVIEWED` tag: `docs/audits/long_tooltip_backlog.json` lists each
with the length it had when recorded. A backlog key passes `--strict` while
it is no longer than that. It fails again once it grows, and its entry is
stale, and fails, once the key is under the limit, tagged, or gone. So the
list can only shrink: trim a tooltip, then run `--prune-backlog`, which drops
the stale entries and lowers the lengths that fell. Nothing adds to the list
but a hand edit, and a new long tooltip is to be trimmed or tagged, not
listed.

Report: docs/engine/long_tooltip_report.md. Registered in POST_LOAD_AUDITS.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

import gui_tree
from audit_common import AuditResult as _AuditResult
from audit_common import StaleTag as _StaleTag
from audit_common import cli_main, parse_reviewed, write_text
from mod_state import split_loc_line

CHECK = "long_tooltip"
THRESHOLD = 500
SKIP_FILES = frozenset({"te_unused_l_english.yml"})
SKIP_PREFIX = "te_debug_"  # console-only panels
LOC_DIR = os.path.join("localization", "english")
VANILLA_LOC = os.path.join("vanilla_parsed", "localization_english.json")
CUSTOM_LOC_DIR = os.path.join("common", "customizable_localization")
MAX_DEPTH = 8  # splices and custom-loc branches nested this deep count as one character
REPORT_PATH = os.path.join("docs", "engine", "long_tooltip_report.md")
BACKLOG_PATH = os.path.join("docs", "audits", "long_tooltip_backlog.json")

_KEY_RE = re.compile(r"[A-Za-z_][\w.\-]*")
_LOC_CALL = re.compile(r"\b(Localize|SelectLocalization|AddLocalizationIf|AddTextIf)\(")
_SPLICE = re.compile(r"\$([\w.\-]+)(?:\|[^$]*)?\$")
_ICON = re.compile(r"@[\w.\-]+!")
_FORMAT = re.compile(r"#(?:!|[^\s#!]+ ?)")
_HOW_KEY = re.compile(r"(?:^|_)how(?:_|$)", re.I)
_TOKEN = "\x01"
_GET_CUSTOM = re.compile(r"""[\w.()' ]*\.GetCustom\(\s*'([\w.\-]+)'\s*\)\s*""")
_CONCEPT_NAME = re.compile(r"\s*(concept_\w+)\s*(?:\|[^\]]*)?")
_CONCEPT_CALL = re.compile(r"""\s*Concept\(\s*'[\w.\-]+'\s*,\s*'([^']*)'\s*\)\s*""")
_CUSTOM_ENTRY = re.compile(r"(?m)^([\w.\-]+)\s*=\s*\{")
_CUSTOM_KEY = re.compile(r'\blocalization_key\s*=\s*"?([\w.\-]+)"?')


@dataclass
class LocEntry:
    value: str
    file: str
    line: int
    tag: dict | None


@dataclass
class Flag:
    key: str
    length: int
    loc_file: str
    loc_line: int
    gui_files: list[str]
    kinds: list[str]
    exemption: dict | None = None
    # The custom-loc branches the length was measured through, longest first:
    # (rendered length, [entry, loc key, nested entry, its loc key, ...]).
    via: list[tuple[int, list[str]]] = field(default_factory=list)
    # The length the backlog records for the key, or None when it lists none.
    backlog: int | None = None

    @property
    def in_backlog(self) -> bool:
        """Listed, untagged and no longer than recorded: passes `--strict`."""
        return self.backlog is not None and not self.exemption and self.length <= self.backlog


@dataclass
class StaleTag(_StaleTag):
    """A tag that suppresses nothing, on a loc line of `key`."""

    key: str = ""


@dataclass
class AuditResult(_AuditResult):
    """`failing`: flags with neither a tag nor a backlog entry that covers
    them, tags that suppress nothing (`stale`) and backlog entries that cover
    nothing (`stale_backlog`)."""

    flags: list[Flag] = field(default_factory=list)
    stale_backlog: list[str] = field(default_factory=list)
    threshold: int = THRESHOLD
    gui_files_scanned: int = 0
    keys_measured: int = 0
    how_only_skipped: int = 0

    @property
    def unreviewed(self) -> list:
        return [f for f in self.flags if not f.exemption and not f.in_backlog]

    @property
    def backlog(self) -> list:
        return [f for f in self.flags if f.in_backlog]

    @property
    def failing(self) -> list:
        return self.unreviewed + list(self.stale) + list(self.stale_backlog)


def load_mod_loc(root: Path, check: str = CHECK) -> tuple[dict[str, LocEntry], list[tuple[str, int, str]]]:
    """The mod's English loc, last file (name order) winning, and every line
    tagged for `check` as (file, line, key), the overridden copies included.
    `modifier_name_audit` reads it with its own tag."""
    entries: dict[str, LocEntry] = {}
    tagged: list[tuple[str, int, str]] = []
    loc_dir = root / LOC_DIR
    files = sorted(p for p in loc_dir.rglob("*.yml") if p.name not in SKIP_FILES)
    if not files:
        raise FileNotFoundError(f"no loc file to scan under {loc_dir}")
    # The engine reads `replace/` after the rest, so its copy wins.
    for path in sorted(files, key=lambda p: (p.parent.name == "replace", p.name)):
        rel = path.relative_to(root).as_posix()
        for lineno, raw in enumerate(path.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
            parsed = split_loc_line(raw)
            if parsed is None:
                continue
            key, value, trailing = parsed
            tag = parse_reviewed(trailing, (check,))
            if tag:
                tagged.append((rel, lineno, key))
            entries[key] = LocEntry(value, rel, lineno, tag)
    return entries, tagged


def load_vanilla_loc(root: Path) -> dict[str, str]:
    path = root / VANILLA_LOC
    if not path.is_file():
        raise FileNotFoundError(
            f"{path} is missing; rebuild it with `python3 vanilla_parsed.py build` "
            "on a machine with the game (without it a vanilla $key$ splice can't be measured)"
        )
    return json.loads(path.read_text(encoding="utf-8"))


def load_backlog(root: Path) -> dict[str, int]:
    """{key: the length recorded for it} from the backlog file; none when the
    tree has no such file."""
    path = root / BACKLOG_PATH
    if not path.is_file():
        return {}
    return {key: int(length) for key, length in json.loads(path.read_text(encoding="utf-8"))["keys"].items()}


def write_backlog(root: Path, keys: dict[str, int]) -> None:
    body = {
        "_comment": "long_tooltip_audit's backlog (#2293): keys over the limit since custom loc and concept "
                    "names are counted, each with the length it may not pass. Shrink it with "
                    "`python3 long_tooltip_audit.py --prune-backlog`; never add to it.",
        "keys": dict(sorted(keys.items())),
    }
    write_text(str(root / BACKLOG_PATH), json.dumps(body, indent=1) + "\n")


def prune_backlog(mod_path: str | Path | None = None) -> tuple[int, int]:
    """Drop the backlog entries that cover nothing and lower the lengths that
    fell. Returns (entries dropped, lengths lowered)."""
    result = audit(mod_path)
    root = _root(mod_path)
    old = load_backlog(root)
    new = {f.key: min(f.length, f.backlog) for f in result.flags if f.backlog is not None and not f.exemption}
    if new != old:
        write_backlog(root, new)
    return len(old) - len(new), sum(1 for key, length in new.items() if length < old[key])


def _root(mod_path: str | Path | None) -> Path:
    if mod_path is None:
        from path_constants import mod_path as _default
        mod_path = _default
    return Path(mod_path)


def loc_call_keys(expr: str) -> list[str]:
    """Loc keys passed as quoted arguments: `Localize('k')`, and the comma-led
    quoted arguments of `SelectLocalization` / `AddLocalizationIf` /
    `AddTextIf` (a quoted argument opening a call, `ScriptValue('x')`, is not
    one). The rule `scripts/analysis/check_gui_lint.loc_args` uses."""
    keys: list[str] = []
    for m in _LOC_CALL.finditer(expr):
        depth, end = 1, len(expr)
        for j in range(m.end(), len(expr)):
            if expr[j] == "(":
                depth += 1
            elif expr[j] == ")":
                depth -= 1
                if depth == 0:
                    end = j
                    break
        span = expr[m.end():end]
        lead = r"^\s*" if m.group(1) == "Localize" else r",\s*"
        keys += [k for k in re.findall(lead + r"'([^'(][^']*)'", span) if _KEY_RE.fullmatch(k)]
    return keys


def gui_references(node: gui_tree.Node):
    """(key, property, line) for each loc key a node's own properties name."""
    for prop in node.props:
        if prop.key in ("text", "tooltip") and prop.quoted and _KEY_RE.fullmatch(prop.value):
            yield prop.value, prop.key, prop.line
        elif prop.quoted and "(" in prop.value:
            for key in loc_call_keys(prop.value):
                yield key, "call", prop.line


def load_custom_loc(root: Path) -> dict[str, list[str]]:
    """{entry: the loc keys it may print} from the mod's
    `common/customizable_localization/`. A top-level entry opens at the start
    of a line, as every file there writes it."""
    out: dict[str, list[str]] = {}
    for path in sorted((root / CUSTOM_LOC_DIR).glob("*.txt")):
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        parts = _CUSTOM_ENTRY.split(re.sub(r"#.*", "", text))
        for name, body in zip(parts[1::2], parts[2::2]):
            out.setdefault(name, []).extend(_CUSTOM_KEY.findall(body))
    return out


def _finish(text: str) -> str:
    text = text.replace("\\n", "\n").replace('\\"', '"')
    text = _ICON.sub(_TOKEN, text)
    return _FORMAT.sub("", text)


def _expand(value: str, lookup, custom, depth: int, via: list | None) -> str:
    """`value` with its splices expanded and each `[...]` replaced: by the
    longest branch of a custom-loc entry, a concept's name or label, or one
    `\\x01`. Format codes and icons are left for `_finish`."""
    def splice(m: re.Match) -> str:
        inner = lookup(m.group(1))
        if inner is None or depth >= MAX_DEPTH:
            return _TOKEN
        return _expand(inner, lookup, custom, depth + 1, via)

    def bracket(expr: str) -> str:
        if custom is None:
            return _TOKEN
        m = _GET_CUSTOM.fullmatch(expr)
        if m:
            if depth >= MAX_DEPTH or not custom.get(m.group(1)):
                return _TOKEN
            best, best_len, best_path = _TOKEN, -1, [m.group(1)]
            for key in custom[m.group(1)]:
                inner = lookup(key)
                if inner is None:
                    continue
                nested: list = []
                text = _expand(inner, lookup, custom, depth + 1, nested)
                length = len(_finish(text))
                if length > best_len:
                    longest = max(nested, default=(0, []))
                    best, best_len, best_path = text, length, [m.group(1), key, *longest[1]]
            if via is not None and best_len >= 0:
                via.append((best_len, best_path))
            return best
        m = _CONCEPT_NAME.fullmatch(expr)
        if m:
            name = lookup(m.group(1))
            return _TOKEN if name is None or depth >= MAX_DEPTH else _expand(name, lookup, custom, depth + 1, None)
        m = _CONCEPT_CALL.fullmatch(expr)
        if m:
            return m.group(1)  # its `$key$` splices are already expanded
        return _TOKEN

    text = _SPLICE.sub(splice, value)
    out: list[str] = []
    level, start = 0, 0
    for i, ch in enumerate(text):
        if ch == "[":
            if level == 0:
                start = i + 1
            level += 1
        elif ch == "]" and level:
            level -= 1
            if level == 0:
                out.append(bracket(text[start:i]))
        elif level == 0:
            out.append(ch)
    if level:
        out.append(_TOKEN)  # an unclosed `[`, as before: one character
    return "".join(out)


def rendered_text(value: str, lookup, custom: dict[str, list[str]] | None = None,
                  via: list | None = None) -> str:
    """The value as the audit measures it: splices expanded, each `[...]` and
    icon one `\\x01` character, format codes gone, `\\n` one character.

    With `custom` (`load_custom_loc`), a `GetCustom` expression is its entry's
    longest branch and a concept link its name or label; `via` then collects
    (length, [entry, loc key, ...]) for each `GetCustom` the value prints.
    Without it every `[...]` is one character (`modifier_name_audit`'s
    measure)."""
    return _finish(_expand(value, lookup, custom, 0, via))


def rendered_length(value: str, lookup, custom: dict[str, list[str]] | None = None) -> int:
    return len(rendered_text(value, lookup, custom))


def audit(mod_path: str | Path | None = None, threshold: int = THRESHOLD) -> AuditResult:
    root = _root(mod_path)
    mod_loc, tagged = load_mod_loc(root)
    vanilla = load_vanilla_loc(root)
    custom = load_custom_loc(root)
    backlog = load_backlog(root)

    def lookup(key: str):
        if key in mod_loc:
            return mod_loc[key].value
        value = vanilla.get(key)
        return value if isinstance(value, str) else None

    result = AuditResult(threshold=threshold)
    live: dict[str, dict[str, set[str]]] = {}  # key -> gui file -> kinds
    in_how: set[str] = set()  # keys with a reference inside a How section
    for path in gui_tree.gui_files(root):
        rel = path.relative_to(root).as_posix()
        if path.name.startswith(SKIP_PREFIX):
            continue
        result.gui_files_scanned += 1
        tree = gui_tree.parse_file(path)
        for node in tree.walk():
            refs = [r for r in gui_references(node) if r[0] in mod_loc]
            if not refs:
                continue
            how = gui_tree.in_how_section(node)
            for key, kind, _line in refs:
                if how:
                    in_how.add(key)
                else:
                    live.setdefault(key, {}).setdefault(rel, set()).add(kind)
    if not result.gui_files_scanned:
        raise FileNotFoundError(f"no .gui file to scan under {root / 'gui'}")

    how_named = {key for key in live if _HOW_KEY.search(key)}
    result.how_only_skipped = len((in_how - set(live)) | how_named)
    flagged: set[str] = set()
    for key in sorted(set(live) - how_named):
        result.keys_measured += 1
        entry = mod_loc[key]
        via: list[tuple[int, list[str]]] = []
        length = len(rendered_text(entry.value, lookup, custom, via))
        if length <= threshold:
            continue
        flagged.add(key)
        files = live[key]
        kinds = sorted({k for ks in files.values() for k in ks})
        result.flags.append(Flag(key, length, entry.file, entry.line, sorted(files), kinds,
                                 exemption=entry.tag, via=sorted(via, key=lambda v: -v[0]),
                                 backlog=backlog.get(key)))
    # An entry is stale when the key is under the limit or gone, or carries a tag.
    covered = {f.key for f in result.flags if f.backlog is not None and not f.exemption}
    result.stale_backlog = sorted(set(backlog) - covered)
    for rel, lineno, key in tagged:
        winning = mod_loc.get(key)
        if key not in flagged or (winning.file, winning.line) != (rel, lineno):
            result.stale.append(StaleTag(rel, lineno, CHECK, key))
    result.flags.sort(key=lambda f: (-f.length, f.key))
    return result


def via_text(via: list[tuple[int, list[str]]], limit: int = 3) -> str:
    """`entry → key (length)` for the longest custom-loc lines of a flag."""
    return "; ".join(f"`{' → '.join(path)}` ({length})" for length, path in via[:limit])


def render_report(result: AuditResult) -> str:
    unrev = result.unreviewed
    exemp = result.exemptions
    backlog = result.backlog
    out = [
        "# Long tooltip audit report",
        "",
        "Auto-generated by `long_tooltip_audit.py` on every `POST /reload` of the",
        "mod state server. Do not hand-edit.",
        "",
        "Flagged: a loc key a mod `.gui` file names (`text`, `tooltip`, `Localize`,",
        "`SelectLocalization`, ...) outside a How-it-works section, whose rendered",
        f"text runs over {result.threshold} characters. Splices are expanded; a `GetCustom` counts as",
        "its entry's longest loc line and a concept link as its name; each other",
        "`[...]` and icon counts as one character and format codes as none. Live",
        "tooltips are short; the rules belong in the system's How section, or in a",
        "concept the tooltip links (`docs/guides/gui_style_guide.md`, rule 3).",
        "",
        "Longest custom loc: the `GetCustom` lines that add most, each as",
        "`entry → the loc key measured (its length)`. Trim those first.",
        "",
        "Suppress a deliberate case trailing on the key's loc line (no `\"` in the",
        "rationale): `# REVIEWED YYYY-MM-DD (long_tooltip): why`",
        "",
        "## Unreviewed flags",
        "",
    ]
    if not unrev:
        out += ["_None._", ""]
    else:
        out += ["| Length | Key | Used in | Loc line | Longest custom loc |", "|---:|---|---|---|---|"]
        for f in unrev:
            used = ", ".join(f"`{g}`" for g in f.gui_files)
            grew = f" (backlog: {f.backlog})" if f.backlog is not None else ""
            out.append(f"| {f.length}{grew} | `{f.key}` | {used} | `{f.loc_file}:{f.loc_line}` | {via_text(f.via)} |")
        out.append("")

    if result.stale:
        out += ["## Stale tags", "", "Tags that suppress nothing; remove them.", ""]
        out += [f"- `{t.file}:{t.line}` `{t.key}` ({CHECK})" for t in result.stale]
        out.append("")

    if result.stale_backlog:
        out += ["## Stale backlog entries", "",
                f"Keys `{BACKLOG_PATH}` lists that are no longer over the limit, or are",
                "tagged. Run `python3 long_tooltip_audit.py --prune-backlog`.", ""]
        out += [f"- `{key}`" for key in result.stale_backlog]
        out.append("")

    out += ["## Backlog", ""]
    if not backlog:
        out += ["_None._", ""]
    else:
        out += [
            "Over the limit since custom loc and concept names are counted (#2293), and listed in",
            f"`{BACKLOG_PATH}`. Each passes while it is no longer than the length recorded",
            "there. Trim them, then run `python3 long_tooltip_audit.py --prune-backlog`.",
            "",
            "| Length | Key | Loc line | Longest custom loc |", "|---:|---|---|---|",
        ]
        out += [f"| {f.length} | `{f.key}` | `{f.loc_file}:{f.loc_line}` | {via_text(f.via)} |" for f in backlog]
        out.append("")

    out += ["## Reviewed exemptions", ""]
    if not exemp:
        out += ["_None._", ""]
    else:
        out += [
            f"- `{f.key}` ({f.length}) — `{f.loc_file}` — "
            f"**{f.exemption['date']}**: {f.exemption['rationale']}"
            for f in exemp
        ]
        out.append("")
    out += [
        "## Coverage",
        "",
        f"- threshold: {result.threshold} characters",
        f"- total flags: {len(result.flags)}",
        f"- unreviewed: {len(unrev)}",
        f"- exempted: {len(exemp)}",
        f"- backlog: {len(backlog)}",
        f"- stale tags: {len(result.stale)}",
        f"- stale backlog entries: {len(result.stale_backlog)}",
        "",
    ]
    return "\n".join(out) + "\n"


def regenerate(mod_state=None) -> dict:
    """POST_LOAD_AUDITS hook: run the audit and write the report. Reads the
    GUI and loc files itself, so `mod_state` is unused."""
    from path_constants import mod_path
    result = audit(mod_path)
    out_path = os.path.join(mod_path, REPORT_PATH)
    write_text(out_path, render_report(result))
    return {
        # Flags no tag or backlog entry covers, plus tags and backlog entries that cover nothing.
        "unreviewed": len(result.failing),
        "total_flags": len(result.flags),
        "exempted": len(result.exemptions),
        "backlog": len(result.backlog),
        "stale_tags": len(result.stale),
        "stale_backlog": len(result.stale_backlog),
        "gui_files_scanned": result.gui_files_scanned,
        "keys_measured": result.keys_measured,
        "how_only_skipped": result.how_only_skipped,
        "path": out_path,
    }


def main(argv=None) -> int:
    def add_arguments(parser):
        parser.add_argument("--threshold", type=int, default=THRESHOLD,
                            help=f"rendered characters a key may run to (default {THRESHOLD})")
        parser.add_argument("--mod-path", type=Path)
        parser.add_argument("--prune-backlog", action="store_true",
                            help=f"first drop the entries of {BACKLOG_PATH} that cover nothing "
                                 "and lower the lengths that fell")

    def run(args):
        if args.prune_backlog:
            dropped, lowered = prune_backlog(args.mod_path)
            print(f"backlog: {dropped} entries dropped, {lowered} lengths lowered")
        return audit(args.mod_path, args.threshold)

    return cli_main(run,
                    lambda result, args: None if args.prune_backlog else render_report(result),
                    argv=argv, description=__doc__.splitlines()[0], add_arguments=add_arguments,
                    strict_help="exit 1 on a flag no tag or backlog entry covers, a stale tag or a stale "
                                "backlog entry (CI mode)")


if __name__ == "__main__":
    raise SystemExit(main())
