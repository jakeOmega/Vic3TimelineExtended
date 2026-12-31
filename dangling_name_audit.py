"""Script that names something nothing defines.

    python3 dangling_name_audit.py [--strict]
    python3 dangling_name_audit.py --bootstrap [GAME_DIR]    # after a vanilla patch

The engine reads such a name as false, zero or empty. For some it logs a line at
load ("Variable 'x' is used but is never set"), for some only when the line
runs, for some nothing, so each was found in a player's log weeks later: a
specialty point that read a milestone variable nothing sets, a count of
`building_arts_academy` (the building is `building_art_academy`).

What is checked, in `common/` and `events/`, and variables in `gui/` and English
localization too:

- `never-set`: a variable or variable list read, and nothing sets one of that
  name in that store (scope, global, local; a list is not a variable). It says
  only that no line sets it, not that one runs first.
- `never-saved`: `scope:x` where neither the mod nor vanilla saves or reads a
  scope of that name.
- `no-such-<kind>`: a typed name with no definition: `bt:building_x`,
  `law_type:law_x`, `has_technology_researched = x`, `add_modifier = { name = x }`,
  `trigger_event = { id = x.1 }` and the rest of `PREFIXES` and `KEYED`.

A name with `$X$` in it stands for what the callers pass, followed through
helpers that pass it on. A write counts for every value. A read of a typed name
is judged value by value; a read of a variable or a scope is flagged only when
none of its values is ever set, since a family of names seldom has every member.
A parameter with a caller this can't follow matches anything of its shape.

Vanilla's names come from `docs/engine/vanilla_script_names.txt`, since neither
CI nor a cloud container has the game. A variable only vanilla's code sets, or a
name a DLC adds, takes a `# REVIEWED` comment.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from itertools import product

from audit_common import AuditResult, cli_main, parse_reviewed
from path_constants import mod_path as MOD_PATH

CATALOG_REL = os.path.join("docs", "engine", "vanilla_script_names.txt")

# kind -> the `common/` folders that define it
FOLDERS: dict[str, tuple[str, ...]] = {
    "amendment": ("amendments",),
    "building": ("buildings",),
    "building group": ("building_groups",),
    "character trait": ("character_traits",),
    "company type": ("company_types",),
    "country": ("country_definitions",),
    "culture": ("cultures",),
    "decree": ("decrees",),
    "diplomatic action": ("diplomatic_actions",),
    "diplomatic play": ("diplomatic_plays",),
    "discrimination trait": ("discrimination_traits",),
    "discrimination trait group": ("discrimination_trait_groups",),
    "geographic region": ("geographic_regions",),
    "good": ("goods",),
    "ideology": ("ideologies",),
    "institution": ("institutions",),
    "interest group": ("interest_groups",),
    "interest group trait": ("interest_group_traits",),
    "journal entry": ("journal_entries",),
    "law": ("laws",),
    "law group": ("law_groups",),
    "message": ("messages",),
    "mobilization option": ("mobilization_options",),
    "party": ("parties",),
    "political movement": ("political_movements",),
    "pop type": ("pop_types",),
    "power bloc identity": ("power_bloc_identities",),
    "prestige good": ("prestige_goods",),
    "principle": ("power_bloc_principles",),
    "principle group": ("power_bloc_principle_groups",),
    "production method": ("production_methods",),
    "religion": ("religions",),
    "scripted button": ("scripted_buttons",),
    "scripted progress bar": ("scripted_progress_bars",),
    "static modifier": ("static_modifiers",),
    "strategic region": ("strategic_regions",),
    "subject type": ("subject_types",),
    "technology": ("technology/technologies",),
    "unit type": ("combat_unit_types", "ship_types"),
}

# `<prefix>:<name>`
PREFIXES: dict[str, str] = {
    "active_law": "law group", "amendment_type": "amendment", "b": "building", "bt": "building",
    "c": "country", "company_type": "company type", "cu": "culture", "g": "good",
    "identity": "power bloc identity", "ideology": "ideology", "ig": "interest group",
    "ig_trait": "interest group trait", "institution": "institution", "je": "journal entry",
    "law_type": "law", "mg": "good", "mobilization_option": "mobilization option",
    "movement_type": "political movement", "pop_type": "pop type", "principle": "principle",
    "principle_group": "principle group", "rel": "religion", "sg": "good", "sr": "strategic region",
    "unit_type": "unit type",
}

# `<key> = <name>`
KEYED: dict[str, str] = {
    "add_ideology": "ideology", "add_modifier": "static modifier", "add_principle": "principle",
    "add_technology_researched": "technology", "add_trait": "character trait",
    "can_construct_building": "building", "can_research": "technology",
    "has_active_production_method": "production method", "has_building": "building",
    "has_decree": "decree", "has_discrimination_trait": "discrimination trait",
    "has_discrimination_trait_group": "discrimination trait group", "has_ideology": "ideology",
    "has_inactive_journal_entry": "journal entry", "has_institution": "institution",
    "has_journal_entry": "journal entry", "has_modifier": "static modifier",
    "has_potential_resource": "building", "has_technology_researched": "technology",
    "has_trait": "character trait", "is_building_group": "building group", "is_building_type": "building",
    "is_diplomatic_action_type": "diplomatic action", "is_diplomatic_play_type": "diplomatic play",
    "is_in_geographic_region": "geographic region", "is_interest_group_type": "interest group",
    "is_not_in_geographic_region": "geographic region", "is_party_type": "party",
    "is_political_movement_type": "political movement", "is_pop_type": "pop type",
    "is_researching_technology": "technology", "is_subject_type": "subject type",
    "post_notification": "message", "remove_building": "building", "remove_ideology": "ideology",
    "remove_modifier": "static modifier", "remove_principle": "principle", "remove_trait": "character trait",
    "scripted_button": "scripted button", "scripted_progress_bar": "scripted progress bar",
    "start_privately_funded_building_construction": "building",
}
NOT_NAMES = {"yes", "no", "root", "prev", "this", "from", "owner", "any"}
"""`has_x = yes` and the like, and `is_researching_technology = any`: not a definition's name."""

_NAME = r"[\w$.\-]+"
_STORE = r"(?:(?P<store>global|local)_)?"
_CODE_RE = re.compile(r'"[^"\n]*"|#[^\n]*')
_TOP_RE = re.compile(r"[{}]|(?:\b[A-Z_]+:)?([\w.\-]+)\s*=")

_WRITE_KEY_RE = re.compile(rf"(?:set|change)_{_STORE}variable$")
_LIST_WRITE_KEY_RE = re.compile(rf"add_to_{_STORE}variable_list$")
_READ_KEY_RE = re.compile(rf"(?:has|remove)_{_STORE}variable$")
_LIST_READ_KEY_RE = re.compile(
    rf"(?:(?:has|clear)_{_STORE}variable_list|is_target_in_(?:(?P<s2>global|local)_)?variable_list"
    r"|(?:any|every|random|ordered)_in_(?:(?P<s3>global|local)_)?list)$")
_SCOPE_SAVE_KEYS = {"save_scope_as", "save_temporary_scope_as", "save_scope_value_as", "save_temporary_value_as",
                    "save_temporary_scope_value_as"}
# Every site, in one pass: a `prefix:name`, a key this reads, or a call with arguments.
_SITE_RE = re.compile(
    r"\b(?P<pre>" + "|".join(sorted({*PREFIXES, "scope", "var", "global_var", "local_var"}, key=len, reverse=True))
    + r"):(?P<pname>[\w$\-]+)"
    r"|\b(?P<key>" + "|".join(sorted({*KEYED, *_SCOPE_SAVE_KEYS, "trigger_event"}, key=len, reverse=True))
    + r"|(?:set|change|has|remove|add_to|clear|is_target_in)_(?:global_|local_)?variable(?:_list)?"
    r"|(?:any|every|random|ordered)_in_(?:global_|local_)?list)"
    r"\s*\??=\s*(?:(?P<open>\{)|(?![\w$.\-]+:)(?P<val>[\w$.\-]+))?"
    r"|\b(?P<call>[a-z_][\w$]*)\s*=\s*\{\s*(?=[A-Z][A-Z0-9_]*\s*=)")
_NAMED_RE = re.compile(rf"\bname\s*=\s*({_NAME})")
_VARIABLE_RE = re.compile(rf"\bvariable\s*=\s*({_NAME})")
_ID_RE = re.compile(rf"\bid\s*=\s*({_NAME})")
_DATA_RE = re.compile(r"(VariableList|Variable|Var|List)\(\s*'(\w+)'\s*\)")
_DATA_HEAD_RE = re.compile(r"(?<!\w)(?:Get|Has)?(Global|Local)?$")
_CLEARED_RE = re.compile(r"[^{}]*\}\s*(?:remove|clear)_(?:\w+_)?variable(?:_list)?\s*=\s*([\w$]+)")
_ADD_SCOPE_RE = re.compile(r"AddScope\(\s*'(\w+)'")
_PARAM_RE = re.compile(r"\$(\w+)\$")
_ARG_RE = re.compile(r"\b([A-Z][A-Z0-9_]*)\s*=\s*([\w$.:\-]+)")
_LINE_TOP_RE = re.compile(r"^(?:[A-Z_]+:)?([\w.\-]+)[ \t]*=", re.M)
_BLOCK_RE = re.compile(r"[{}]")

VAR_LINKS = {"var": "scope variable", "global_var": "global variable", "local_var": "local variable"}
VARS = ("variable", "variable list")
MAX_COMBINATIONS = 4000
_NEVER = re.compile(r"(?!)")
ELSEWHERE: dict[str, re.Pattern] = {
    # The engine's: the market a dissolving one joins (on_market_merge), a war goal's creator.
    "saved scope": re.compile("market|creator_country"),
    # What saves from an older version still hold, read once to move it: fleet slots' colony ships
    # (sr_colony_ship_effects.txt) and the single investigation (te_pa_di_migrate). And the army sizes that a companion mod's
    # script sets for a country it founds or keeps disarmed (zz_te_ai_army_size.txt), and the seat price, the
    # year, the limit on home soil and the readiness it sets on an organization its start date has (docs/systems/mod_systems/organizations.md).
    "scope variable": re.compile(r"sr_fl_\d_colony(?:_stage)?|te_pa_di_target|te_pa_di_pri|te_ai_army_(?:floor|ceiling)"
                                 r"|te_io_(?:sp|hy|hr|rd)"),
    # Two absorbing merges whose shared gates ask what only a joining merge writes
    # (docs/audits/mod_known_noise.md, "culture merges: absorb results' generic gate reads").
    "global variable": re.compile(r"te_cm_(?:switched|home_r)_(?:mongol|polynesian)"),
    # A later start's own population pyramids: a companion mod's te_demog_start_ring.txt sets them, and here
    # te_dg_given stays 0, so nothing reads them.
    "local variable": re.compile(r"te_dg_given_(?:to|years)"),
}
"""Names set outside the script this reads, or on purpose never set, with why. For one read in several places; a
single read takes a `# REVIEWED` comment."""


@dataclass
class Flag:
    file: str
    line: int
    kind: str
    name: str
    message: str
    exemption: dict | None = None


@dataclass
class Result(AuditResult):
    reads: int = 0


@dataclass
class Site:
    file: str
    pos: int
    kind: str
    """A `FOLDERS` kind, "event", "saved scope", or "<store> variable[ list]"."""
    name: str
    helper: str
    """The scripted effect, trigger or script value whose body holds it, else ""."""


@dataclass
class Scan:
    reads: list[Site] = field(default_factory=list)
    writes: list[Site] = field(default_factory=list)
    calls: list[tuple[str, str, dict[str, str]]] = field(default_factory=list)
    """(calling helper or "", callee, arguments)"""
    texts: dict[str, str] = field(default_factory=dict)
    helpers: set[str] = field(default_factory=set)


def strip_prose(code: str) -> str:
    """Quoted sentences blanked too: a `debug_log` may write of `var:x_<n>`. A quoted expression
    (`"scope:x.var:y"`) stays."""
    return _CODE_RE.sub(lambda m: " " * len(m[0]) if " " in m[0].strip() else m[0], code)


def strip_comments(text: str) -> str:
    """Comments blanked, quoted text kept, every offset kept."""
    return _CODE_RE.sub(lambda m: m[0] if m[0][0] == '"' else " " * len(m[0]), text)


def block(text: str, pos: int) -> str:
    """The body of the first `{ }` at or after `pos`."""
    start = text.find("{", pos)
    if start < 0:
        return ""
    depth = 0
    for m in _BLOCK_RE.finditer(text, start):
        depth += 1 if m[0] == "{" else -1
        if not depth:
            return text[start + 1:m.start()]
    return text[start + 1:]


def top_level(code: str, indented: bool = False) -> list[tuple[int, str]]:
    """(offset, name) of each `name =` outside every brace. The mod's start their
    line (preflight holds the indentation); vanilla has some `indented`, which
    only counting braces finds, at ten times the cost."""
    if not indented:
        return [(m.start(), m[1]) for m in _LINE_TOP_RE.finditer(code)]
    out, depth, pos = [], 0, 0
    while m := (_TOP_RE if not depth else _BLOCK_RE).search(code, pos):
        pos = m.end()
        if m[0] == "{":
            depth += 1
        elif m[0] == "}":
            depth = max(depth - 1, 0)
        else:
            out.append((m.start(), m[1]))
    return out


def _field(text: str, m: re.Match, pattern: re.Pattern) -> str | None:
    """A named field of the block `m` opens, from the block's own level where it
    can (`name =` inside a nested `value = { }` is someone else's)."""
    body = block(text, m.start())
    flat, depth, out = 0, 0, []
    for b in _BLOCK_RE.finditer(body):
        if not depth:
            out.append(body[flat:b.start()])
        depth += 1 if b[0] == "{" else -1
        flat = b.end()
    out.append(body[flat:])
    found = pattern.search(" ".join(out))
    return found[1] if found else None


def _clears(code: str, pos: int, name: str) -> bool:
    """`if = { limit = { has_variable = x } remove_variable = x }`: no read, a leftover cleared."""
    after = _CLEARED_RE.match(code, pos, pos + 400)
    return after is not None and after[1] == name


def scan_script(text: str, rel: str, scan: Scan, helpers: set[str]) -> None:
    plain = strip_comments(text)
    code = strip_prose(plain)
    scan.texts[rel] = text
    in_helper_file = rel.startswith(("common/scripted_effects/", "common/scripted_triggers/",
                                     "common/script_values/"))
    tops = top_level(code) if in_helper_file else []
    at, helper = 0, ""
    for m in _SITE_RE.finditer(code):
        pos = m.start()
        while at < len(tops) and tops[at][0] <= pos:
            helper = tops[at][1]
            at += 1

        def add(rows: list[Site], kind: str, name: str | None, pos: int = pos, helper: str = helper) -> None:
            if name:
                rows.append(Site(rel, pos, kind, name.rstrip("."), helper))

        prefix = m["pre"]
        if prefix:
            if prefix == "scope":
                add(scan.reads, "saved scope", m["pname"])
            elif prefix in VAR_LINKS:
                add(scan.reads, VAR_LINKS[prefix], m["pname"])
            elif prefix in PREFIXES:
                add(scan.reads, PREFIXES[prefix], m["pname"])
            continue
        if m["call"]:
            if m["call"] in helpers or "$" in m["call"]:
                args = dict(_ARG_RE.findall(block(code, pos)))
                scan.calls.append((helper, m["call"], args))
            continue
        key, value, opened = m["key"], m["val"], bool(m["open"])
        if key in KEYED:
            name = value if not opened else _field(code, m, _NAMED_RE) if key == "add_modifier" else None
            if name and name.lower() not in NOT_NAMES:
                add(scan.reads, KEYED[key], name)
        elif key in _SCOPE_SAVE_KEYS:
            add(scan.writes, "saved scope", _field(code, m, _NAMED_RE) if opened else value)
        elif key == "trigger_event":
            name = _field(code, m, _ID_RE) if opened else value
            if name and "." in name:
                add(scan.reads, "event", name)
        elif "variable" in key or "_in_" in key:
            for pattern, rows, what in ((_WRITE_KEY_RE, scan.writes, "variable"),
                                        (_LIST_WRITE_KEY_RE, scan.writes, "variable list"),
                                        (_READ_KEY_RE, scan.reads, "variable"),
                                        (_LIST_READ_KEY_RE, scan.reads, "variable list")):
                hit = pattern.match(key)
                if not hit:
                    continue
                if key.startswith(("remove_", "clear_")):
                    break       # clearing a name an older version set
                store = next((v for v in hit.groupdict().values() if v), "scope")
                if not opened:
                    name = value
                elif "_in_" in key and "target" not in key:
                    name = _field(code, m, _VARIABLE_RE)
                else:
                    name = _field(code, m, _NAMED_RE)
                if name and key.startswith("has_") and _clears(code, m.end(), name):
                    break
                add(rows, f"{store} {what}", name)
                break
    scan_data(plain, rel, scan)


def scan_data(text: str, rel: str, scan: Scan) -> None:
    """`Var('x')`, `GetList('x')`, `AddScope('x', ...)` in GUI and loc text."""
    scan.texts.setdefault(rel, text)
    for m in _DATA_RE.finditer(text):
        head = _DATA_HEAD_RE.search(text, max(0, m.start() - 9), m.start())
        if head:
            what = "variable list" if m[1].endswith("List") else "variable"
            scan.reads.append(Site(rel, m.start(), f"{(head[1] or 'scope').lower()} {what}", m[2], ""))
    for m in _ADD_SCOPE_RE.finditer(text):
        scan.writes.append(Site(rel, m.start(), "saved scope", m[1], ""))


def _files(root: str, top: str, ext: str):
    for folder, dirs, names in os.walk(os.path.join(root, top)):
        dirs.sort()
        for name in sorted(names):
            if name.endswith(ext):
                path = os.path.join(folder, name)
                with open(path, encoding="utf-8-sig", errors="replace") as fh:
                    yield os.path.relpath(path, root).replace(os.sep, "/"), fh.read()


def definitions(texts: dict[str, str], indented: bool = False) -> dict[str, set[str]]:
    """Each kind's names, from comment-stripped script texts."""
    kinds = {folder: kind for kind, folders in FOLDERS.items() for folder in folders}
    found: dict[str, set[str]] = defaultdict(set)
    for rel, text in texts.items():
        if rel.startswith("events/"):
            found["event"].update(name for _, name in top_level(text, indented) if "." in name)
            continue
        folder = os.path.dirname(rel)[len("common/"):]
        while folder and folder not in kinds:
            folder = os.path.dirname(folder)
        if folder:
            found[kinds[folder]].update(name for _, name in top_level(text, indented))
    return found


def add_headquarters(known: dict[str, set[str]]) -> None:
    """The engine makes each company's headquarters, `building_<company type>`."""
    known["building"] |= {f"building_{c}" for c in known["company type"]}


def _shape(name: str) -> re.Pattern:
    """A name with parameters as a pattern: each stands for any text."""
    return re.compile("".join(r"\w*" if i % 2 else re.escape(part)
                              for i, part in enumerate(_PARAM_RE.split(name))))


class Values:
    """What each helper's parameters are ever given."""

    def __init__(self, calls, helpers=()):
        self.known: dict[tuple[str, str], set[str]] = defaultdict(set)
        self.open: set[tuple[str, str]] = set()
        self.guessed: set[str] = set()
        """Helpers called by shape: a value may never reach this one."""
        targets: dict[str, list[str]] = {}
        for _, callee, _ in calls:      # `te_x_$DO$ = { ... }` may call any helper of that shape
            if "$" in callee and callee not in targets:
                shape = _shape(callee)
                targets[callee] = [h for h in helpers if shape.fullmatch(h)]
        self.guessed.update(h for found in targets.values() for h in found)
        waiting = [(caller, target, param, value) for caller, callee, args in calls
                   for target in targets.get(callee, (callee,)) for param, value in args.items()]
        links = defaultdict(set)
        for caller, callee, param, value in waiting:
            if "$" not in value:
                self.known[callee, param].add(value)
            elif caller:
                links[callee, param].add((caller, value))
            else:
                self.open.add((callee, param))
        self.links = links
        changed = True
        while changed:
            changed = False
            for slot, sources in links.items():
                for caller, value in sources:
                    names = self.expand(value, caller)
                    if names is not None and not names <= self.known[slot]:
                        self.known[slot] |= names
                        changed = True
        # One caller this can't follow leaves the whole slot unknown, and so on down.
        changed = True
        while changed:
            changed = False
            for slot, sources in links.items():
                if slot not in self.open and any(self.expand(value, caller) is None for caller, value in sources):
                    self.open.add(slot)
                    changed = True

    def shapes(self, name: str, helper: str, seen: frozenset = frozenset()) -> set[str]:
        """What an unknown name is known to look like: a bare `$NAME$` as its callers wrote it."""
        param = _PARAM_RE.fullmatch(name)
        if not param:
            return {name}
        slot = (helper, param[1])
        if slot in seen:
            return set()
        out = set(self.known.get(slot, ()))
        for caller, value in self.links.get(slot, ()):
            out |= self.shapes(value, caller, seen | {slot})
        return out

    def expand(self, name: str, helper: str) -> set[str] | None:
        """Every name `name` stands for in `helper`; None when that isn't known."""
        params = sorted(set(_PARAM_RE.findall(name)))
        if not params:
            return {name}
        options = []
        total = 1
        for param in params:
            slot = (helper, param)
            if slot in self.open or not self.known.get(slot):
                return None
            options.append(sorted(self.known[slot]))
            total *= len(options[-1])
        if total > MAX_COMBINATIONS:
            return None
        out = set()
        for combo in product(*options):
            text = name
            for param, value in zip(params, combo):
                text = text.replace(f"${param}$", value)
            out.add(text)
        return out


def load_catalog(root: str) -> dict[str, set[str]]:
    found: dict[str, set[str]] = defaultdict(set)
    with open(os.path.join(root, CATALOG_REL), encoding="utf-8") as fh:
        kind = ""
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith("[") and line.endswith("]"):
                kind = line[1:-1]
            elif line and not line.startswith("#"):
                found[kind].update(line.split())
    return found


def scan_tree(root: str, markup: bool = True) -> Scan:
    scan = Scan()
    texts = {rel: text for top in ("common", "events") for rel, text in _files(root, top, ".txt")}
    helpers = scan.helpers
    for rel, text in texts.items():
        if rel.startswith(("common/scripted_effects/", "common/scripted_triggers/", "common/script_values/")):
            helpers.update(name for _, name in top_level(strip_comments(text)))
    for rel, text in texts.items():
        scan_script(text, rel, scan, helpers)
    if markup:
        for rel, text in _files(root, "gui", ".gui"):
            scan_data(strip_comments(text), rel, scan)
        for rel, text in _files(root, os.path.join("localization", "english"), ".yml"):
            scan_data(text, rel, scan)
    return scan


def judge(scan: Scan, vanilla: dict[str, set[str]]) -> Result:
    values = Values(scan.calls, scan.helpers)
    known: dict[str, set[str]] = defaultdict(set)
    for kind, names in vanilla.items():
        known[kind] |= names
    # A commented-out definition starts its line with `#`, so the raw text will do.
    for kind, names in definitions({r: t for r, t in scan.texts.items() if r.endswith(".txt")}).items():
        known[kind] |= names
    add_headquarters(known)
    wild: dict[str, set[str]] = defaultdict(set)
    for site in scan.writes:
        names = values.expand(site.name, site.helper)
        if names is not None:
            known[site.kind] |= names
        else:
            for shape in values.shapes(site.name, site.helper):
                if _PARAM_RE.sub("", shape).strip("_"):     # `$A$_$B$` would match everything
                    wild[site.kind].add(shape)
    patterns = {kind: re.compile("|".join(_shape(name).pattern for name in sorted(names)))
                for kind, names in wild.items()}

    def exists(kind: str, name: str) -> bool:
        # A caller may pass `row.var:firm`: the name is the first link.
        name = re.split(r"[.:]", name, maxsplit=1)[0] if kind != "event" else name
        return name in known[kind] or ELSEWHERE.get(kind, _NEVER).fullmatch(name) is not None or (kind in patterns and patterns[kind].fullmatch(name) is not None)

    result = Result(reads=len(scan.reads))
    seen = set()
    for site in scan.reads:
        names = values.expand(site.name, site.helper)
        if names is None:
            continue
        missing = {n for n in names if not exists(site.kind, n)}
        family = site.kind == "saved scope" or site.kind.endswith(VARS)
        loose = family or len(set(_PARAM_RE.findall(site.name))) > 1 or site.helper in values.guessed
        if not missing or (loose and missing != names):
            continue
        text = scan.texts[site.file]
        line = text.count("\n", 0, site.pos) + 1
        if (site.file, line, site.kind, site.name) in seen:
            continue
        seen.add((site.file, line, site.kind, site.name))
        shown = ", ".join(f"`{n}`" for n in sorted(missing)[:4]) + (f" and {len(missing) - 4} more"
                                                                    if len(missing) > 4 else "")
        if site.kind == "saved scope":
            kind, message = "never-saved", f"nothing saves a scope named {shown}"
        elif site.kind.endswith(VARS):
            kind, message = "never-set", f"nothing sets the {site.kind} {shown}"
        else:
            kind, message = "no-such-" + site.kind.replace(" ", "-"), f"no {site.kind} is named {shown}"
        if "$" in site.name:
            message += f" (`{site.name}`)"
        start = text.rfind("\n", 0, site.pos) + 1
        end = text.find("\n", site.pos)
        result.flags.append(Flag(site.file, line, kind, site.name, message,
                                 parse_reviewed(text[start:end if end >= 0 else None])))
    result.flags.sort(key=lambda f: (f.file, f.line, f.name))
    return result


def audit(mod_path: str = MOD_PATH) -> Result:
    return judge(scan_tree(mod_path), load_catalog(mod_path))


_EVENT_NAMESPACE = re.compile(r"^[ \t]*(\w+)\.\d+\s*=\s*\{", re.M)


def bootstrap(game: str, root: str = MOD_PATH, version: str | None = None) -> int:
    """Write the vanilla catalog from an install's (or the mirror's) `game/`."""
    if not os.path.isdir(os.path.join(game, "common")):
        print(f"No `common/` under {game}", file=sys.stderr)
        return 2
    scan = scan_tree(game)
    found = definitions({r: strip_comments(t) for r, t in scan.texts.items() if r.endswith(".txt")}, indented=True)
    values = Values(scan.calls, scan.helpers)
    for site in scan.writes:
        found[site.kind] |= values.expand(site.name, site.helper) or set()
    # A scope vanilla reads may be one the engine hands over (`scope:actor`).
    found["saved scope"] |= {s.name for s in scan.reads if s.kind == "saved scope" and "$" not in s.name}
    # Which file holds each namespace's events: `vanilla_override_audit` reads who wins a shared id.
    for rel, text in scan.texts.items():
        if rel.startswith("events/"):
            found["event file"] |= {f"{m}:{rel[len('events/'):]}" for m in _EVENT_NAMESPACE.findall(strip_comments(text))}
    out = ["# AUTO-GENERATED by dangling_name_audit.py --bootstrap; do not edit manually.",
           "# Names vanilla's script defines, sets or saves, by kind. Re-run on a vanilla bump."]
    if version is None:
        with open(os.path.join(root, "vanilla_parsed", "manifest.json"), encoding="utf-8") as fh:
            version = json.load(fh)["game_version"]
    out.append(f"# Game version {version} (vanilla_parsed/manifest.json's: rebuild the snapshot first).")
    for kind in sorted(found):
        out += [f"[{kind}]", *sorted(found[kind])]
    with open(os.path.join(root, CATALOG_REL), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    print(f"Wrote {CATALOG_REL}: {sum(map(len, found.values()))} names.")
    return 0


def render(result: Result) -> str:
    rows = [f"{f.file}:{f.line}: {f.kind}: {f.message}" for f in result.unreviewed]
    return "\n".join([*rows, f"{len(rows)} unreviewed, {len(result.exemptions)} reviewed, "
                             f"{result.reads} names checked."])


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--bootstrap"]:
        import path_constants
        return bootstrap(argv[1] if len(argv) > 1 else os.path.join(path_constants.base_game_path, "game"))
    return cli_main(lambda args: audit(), lambda result, args: render(result), argv=argv,
                    description="Script that names something nothing defines.")


if __name__ == "__main__":
    raise SystemExit(main())
