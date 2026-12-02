"""Audit of the organizations' identity bar (Private Actors; the organizations design § 13.4).

The owner, 2026-12-01: "is this action targeting the organization or the kind of people? If the former, it is okay
(even if tyrannical - it is good to have 'bad guys'), but let's avoid the latter except in mild or general forms."
Organizations' verbs may select by acceptance status; nothing may select by a named culture or religion.

It reads the organizations' script: every definition whose name starts `te_pa_org_`, `te_pa_osa_`, `te_pa_orgv_`,
`te_pa_ofv_` or `te_pa_ma_`, the generated `te_pa_gen_org_*` and `te_pa_gen_ma_*`, the organizations' events
(`te_pa_org.<n>`) and scripted GUIs (`te_pa_osa_*`), and every mod scripted effect, trigger and value they reach. It
fails on:

(a) a named identity anywhere in them: a `cu:` or `rel:` literal; a culture or religion key as a value; a `$CULTURE$`
    or `$RELIGION$` parameter (any parameter whose name holds CULTURE or RELIGION, at a definition or a call); a
    culture or religion stored (a variable, a list or a saved scope) other than from the pop being iterated;
(b) in a state action (the `te_pa_osa_*` scripted GUIs and effects, `te_pa_org_ai_quarter`, the organizations'
    events, and what they reach): any culture, religion or acceptance argument at all; `change_pop_culture`,
    `change_pop_religion`, `move_pop`, `move_partial_pop`, `kill_population*` or `create_mass_migration`; or a change
    of a citizenship or church-and-state law;
(c) in an organization's verb (the `te_pa_orgv_*` effects and what they reach): an identity argument to
    `add_radicals*` or `add_loyalists*` anywhere but inside a pop iterator whose limit tests `pop_acceptance` (or
    `state_cultural_acceptance` / `state_religious_acceptance`) against `te_pa_org_victim_line` or
    `te_pa_org_accepted_line`, with the argument the iterated pop's own; `kill_population*`, `move_partial_pop` or
    `create_mass_migration` anywhere but inside such an iterator below `te_pa_org_victim_line`; a
    `te_pa_org_victim_line` above 40, or a `te_pa_org_accepted_line` below 80.

(d) A read of identity in a trigger or a value (the organization's own movement's homeland, its people's acceptance)
is allowed: only the forms above fail.

No comment suppresses a flag (the design: `where=None`). `--strict` exits 1 on any flag. A token scan of `common/`
and `events/`; culture and religion keys from `vanilla_parsed/` and the mod's own `common/cultures` and
`common/religions`; the laws' groups from `vanilla_parsed/` and the mod's `common/laws`. test_pa_identity_audit.py
holds a fixture of each forbidden form and each allowed one.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field

from audit_common import AuditResult as _AuditResult
from audit_common import cli_main, write_text

ROOT_PREFIXES = ("te_pa_org_", "te_pa_osa_", "te_pa_orgv_", "te_pa_ofv_", "te_pa_ma_", "te_pa_gen_org_",
                 "te_pa_gen_ma_")
STATE_PREFIXES = ("te_pa_osa_",)
STATE_NAMES = ("te_pa_org_ai_quarter",)
VERB_PREFIXES = ("te_pa_orgv_",)
EVENT_PREFIX = "te_pa_org."
DEF_DIRS = {
    "common/scripted_effects": "effect",
    "common/scripted_triggers": "trigger",
    "common/script_values": "value",
    "common/scripted_guis": "sgui",
}
# The links and argument keys that name a kind of people.
IDENTITY_LINKS = {"culture", "religion", "cultures", "primary_culture", "primary_cultures", "state_religion",
                  "religions"}
IDENTITY_ARGS = {"culture", "religion", "pop_acceptance", "state_cultural_acceptance", "state_religious_acceptance",
                 "acceptance", "has_culture", "has_religion", "is_primary_culture_of", "has_pop_culture",
                 "has_pop_religion", "culture_is_discriminated_in", "religion_is_discriminated_in",
                 "is_culture_discriminated", "is_religion_discriminated", "has_discrimination_trait",
                 "has_discrimination_trait_group"}
ACCEPTANCE_TESTS = ("pop_acceptance", "state_cultural_acceptance", "state_religious_acceptance")
STATE_FORBIDDEN = ("change_pop_culture", "change_pop_religion", "move_pop", "move_partial_pop", "kill_population",
                   "create_mass_migration")
VERB_REMOVALS = ("kill_population", "move_partial_pop", "create_mass_migration")
VERB_ARG_EFFECTS = ("add_radicals", "add_loyalists")
LAW_CHANGES = ("activate_law", "start_enactment")
IDENTITY_LAW_GROUPS = ("lawgroup_citizenship", "lawgroup_church_and_state")
STORE_EFFECTS = {"set_variable", "set_local_variable", "set_global_variable", "add_to_variable_list",
                 "add_to_local_variable_list", "add_to_global_variable_list", "add_to_temporary_list"}
SAVE_SCOPE = {"save_scope_as", "save_temporary_scope_as"}
POP_ITER = re.compile(r"^(every|random|ordered|any)_(scope_)?pops?(_in_state|_in_country)?$")
ITER = re.compile(r"^(every|random|ordered|any)_")
PARAM_IDENTITY = re.compile(r"(CULTURE|RELIGION)")
VICTIM_LINE_MAX = 40
ACCEPTED_LINE_MIN = 80

_TOKEN_RE = re.compile(r'"[^"\n]*"|[{}]|\?=|[<>!=]=?|[^\s{}<>!=?"]+')
_OPS = {"=", "?=", "<", ">", "<=", ">=", "!="}


@dataclass
class Node:
    key: str | None
    op: str | None
    value: object  # str or list[Node]
    line: int


@dataclass
class Flag:
    file: str
    line: int
    rule: str  # a, b or c and its form
    definition: str
    message: str
    exemption: dict | None = None


@dataclass
class AuditResult(_AuditResult):
    flags: list[Flag] = field(default_factory=list)
    definitions_read: int = 0
    roots: int = 0

    @property
    def unreviewed(self) -> list[Flag]:
        """Every flag: the audit takes no suppression comment."""
        return list(self.flags)

    @property
    def exemptions(self) -> list[Flag]:
        return []


def _tokens(text: str) -> list[tuple[str, int]]:
    out = []
    for n, raw in enumerate(text.splitlines(), 1):
        content = re.sub(r'"[^"\n]*"', lambda m: m.group(0).replace("#", "\0"), raw)
        idx = content.find("#")
        if idx >= 0:
            content = content[:idx]
        content = content.replace("\0", "#")
        out.extend((tok, n) for tok in _TOKEN_RE.findall(content))
    return out


def parse(text: str) -> list[Node]:
    toks = _tokens(text.lstrip("﻿"))
    pos = 0

    def block() -> list[Node]:
        nonlocal pos
        nodes: list[Node] = []
        while pos < len(toks):
            tok, line = toks[pos]
            if tok == "}":
                pos += 1
                return nodes
            if tok == "{":
                pos += 1
                nodes.append(Node(None, None, block(), line))
                continue
            if pos + 1 < len(toks) and toks[pos + 1][0] in _OPS:
                op = toks[pos + 1][0]
                pos += 2
                if pos < len(toks) and toks[pos][0] == "{":
                    pos += 1
                    nodes.append(Node(tok, op, block(), line))
                elif pos < len(toks):
                    nodes.append(Node(tok, op, toks[pos][0], line))
                    pos += 1
                continue
            nodes.append(Node(None, None, tok, line))
            pos += 1
        return nodes

    return block()


def walk(nodes, ancestors=()):
    """Every node under `nodes`, with the chain of blocks above it."""
    for n in nodes:
        yield n, ancestors
        if isinstance(n.value, list):
            yield from walk(n.value, ancestors + (n,))


def _words(nodes) -> set[str]:
    out = set()
    for n, _ in walk(nodes):
        if n.key:
            out.add(n.key)
        if isinstance(n.value, str):
            out.add(n.value)
    return out


def _keys_from_json(path: str) -> set[str]:
    try:
        with open(path, encoding="utf-8") as fh:
            return set(json.load(fh))
    except (OSError, ValueError):
        return set()


def _top_keys(mod_path: str, sub: str) -> dict[str, list[Node]]:
    out = {}
    root = os.path.join(mod_path, sub)
    if not os.path.isdir(root):
        return out
    for base, _dirs, files in os.walk(root):
        for fname in sorted(files):
            if fname.endswith(".txt"):
                with open(os.path.join(base, fname), encoding="utf-8-sig", errors="replace") as fh:
                    for n in parse(fh.read()):
                        if n.key and isinstance(n.value, list):
                            out[n.key] = n.value
    return out


def identity_keys(mod_path: str, vanilla_dir: str) -> set[str]:
    keys = _keys_from_json(os.path.join(vanilla_dir, "common", "cultures.json"))
    keys |= _keys_from_json(os.path.join(vanilla_dir, "common", "religions.json"))
    keys |= set(_top_keys(mod_path, "common/cultures")) | set(_top_keys(mod_path, "common/religions"))
    return keys


def identity_laws(mod_path: str, vanilla_dir: str) -> set[str]:
    laws = set()
    try:
        with open(os.path.join(vanilla_dir, "common", "laws.json"), encoding="utf-8") as fh:
            for name, (_op, body) in json.load(fh).items():
                group = body.get("group") if isinstance(body, dict) else None
                if group and group[1] in IDENTITY_LAW_GROUPS:
                    laws.add(name)
    except (OSError, ValueError):
        pass
    for name, body in _top_keys(mod_path, "common/laws").items():
        if any(n.key == "group" and n.value in IDENTITY_LAW_GROUPS for n in body):
            laws.add(name)
    return laws


def load_definitions(mod_path: str) -> dict[str, tuple[str, str, Node]]:
    """name -> (kind, file, node) for the mod's scripted effects, triggers, values, scripted GUIs and events."""
    defs: dict[str, tuple[str, str, Node]] = {}
    for sub, kind in list(DEF_DIRS.items()) + [("events", "event")]:
        root = os.path.join(mod_path, sub)
        if not os.path.isdir(root):
            continue
        for base, _dirs, files in os.walk(root):
            for fname in sorted(files):
                if not fname.endswith(".txt"):
                    continue
                path = os.path.join(base, fname)
                rel = os.path.relpath(path, mod_path)
                with open(path, encoding="utf-8-sig", errors="replace") as fh:
                    for n in parse(fh.read()):
                        if n.key and (isinstance(n.value, list) or kind == "value") and n.key != "namespace":
                            defs[n.key] = (kind, rel, n)
    return defs


def _is_root(name: str, kind: str) -> bool:
    if kind == "event":
        return name.startswith(EVENT_PREFIX)
    return name.startswith(ROOT_PREFIXES)


def _is_state_root(name: str, kind: str) -> bool:
    if kind == "event":
        return name.startswith(EVENT_PREFIX)
    return name.startswith(STATE_PREFIXES) or name in STATE_NAMES


def reach(defs, roots) -> set[str]:
    seen, todo = set(), list(roots)
    callable_names = {n for n, (k, _f, _d) in defs.items() if k in ("effect", "trigger", "value")}
    while todo:
        name = todo.pop()
        if name in seen or name not in defs:
            continue
        seen.add(name)
        body = defs[name][2].value
        words = _words(body) if isinstance(body, list) else {body}
        todo.extend(w for w in words if w in callable_names and w not in seen)
    return seen


def _value_text(n: Node) -> list[str]:
    if isinstance(n.value, str):
        return [n.value]
    return [c.value for c in n.value if isinstance(c.value, str) and c.key in ("value", "target", None)]


def _has_identity_link(word: str) -> bool:
    return any(seg in IDENTITY_LINKS for seg in word.split("."))


def _limit_of(n: Node) -> list[Node]:
    if isinstance(n.value, list):
        for c in n.value:
            if c.key == "limit" and isinstance(c.value, list):
                return c.value
    return []


def _acceptance_iter(ancestors, below_victim_only: bool) -> bool:
    """An ancestor pop iterator whose limit tests acceptance against the organizations' named lines."""
    for a in ancestors:
        if not (a.key and POP_ITER.match(a.key)):
            continue
        for c, _ in walk(_limit_of(a)):
            if c.key in ACCEPTANCE_TESTS and isinstance(c.value, str):
                if below_victim_only:
                    if c.value == "te_pa_org_victim_line" and c.op in ("<", "<="):
                        return True
                elif c.value in ("te_pa_org_victim_line", "te_pa_org_accepted_line"):
                    return True
    return False


def check_definition(name: str, kind: str, rel: str, node: Node, keys: set[str], laws: set[str], *,
                     state: bool, verb: bool) -> list[Flag]:
    flags: list[Flag] = []

    def flag(n: Node, rule: str, msg: str):
        flags.append(Flag(rel, n.line, rule, name, msg))

    for n, anc in walk(node.value):
        words = [w for w in (n.key, n.value if isinstance(n.value, str) else None) if w]
        # (a) named identities
        for w in words:
            if w.startswith(("cu:", "rel:")) or ".cu:" in w or ".rel:" in w:
                flag(n, "a_literal", f"a named culture or religion, `{w}`")
            if "$" in w and PARAM_IDENTITY.search(w):
                flag(n, "a_param", f"a culture or religion parameter, `{w}`")
        if n.key and n.key.isupper() and PARAM_IDENTITY.search(n.key):
            flag(n, "a_param", f"a culture or religion passed as a parameter, `{n.key}`")
        if isinstance(n.value, str) and n.value in keys:
            flag(n, "a_key", f"a culture or religion key as a value, `{n.key} = {n.value}`")
        in_pop = any(a.key and POP_ITER.match(a.key) for a in anc)
        if n.key in STORE_EFFECTS and not in_pop:
            if any(_has_identity_link(w) for w in _value_text(n)):
                flag(n, "a_stored", f"a culture or religion stored with `{n.key}`")
        if n.key in SAVE_SCOPE and not in_pop and anc:
            holder = anc[-1].key or ""
            if holder in IDENTITY_LINKS or _has_identity_link(holder) or "culture" in holder or "religion" in holder \
                    or holder.startswith(("cu:", "rel:")):
                flag(n, "a_stored", f"a culture or religion saved as a scope inside `{holder}`")
        # (b) a state action
        if state:
            if n.key in IDENTITY_ARGS:
                flag(n, "b_arg", f"a culture, religion or acceptance argument in a state action, `{n.key}`")
            if n.key and n.key.startswith(STATE_FORBIDDEN):
                flag(n, "b_effect", f"`{n.key}` in a state action: it acts on a kind of people, not the organization")
            if n.key in LAW_CHANGES:
                law = (n.value if isinstance(n.value, str) else "").removeprefix("law_type:")
                if law in laws:
                    flag(n, "b_law", f"a state action changes `{law}`, a law of citizenship or religion")
        # (c) an organization's verb
        if verb:
            if n.key and n.key.startswith(VERB_ARG_EFFECTS) and isinstance(n.value, list):
                ident = [c for c in n.value if c.key in ("culture", "religion")]
                for c in ident:
                    own = isinstance(c.value, str) and c.value in ("culture", "religion", "this.culture",
                                                                    "this.religion")
                    if not (own and _acceptance_iter(anc, below_victim_only=False)):
                        flag(c, "c_arg", f"`{n.key}` with an identity argument outside an iterator over pops by "
                                         "acceptance against te_pa_org_victim_line or te_pa_org_accepted_line, or "
                                         "not the iterated pop's own")
            if n.key and n.key.startswith(VERB_REMOVALS) and not _acceptance_iter(anc, below_victim_only=True):
                flag(n, "c_removal", f"`{n.key}` in a verb outside an iterator over pops below te_pa_org_victim_line")
    return flags


def _number(node: Node) -> float | None:
    for c in node.value if isinstance(node.value, list) else []:
        if c.key == "value" and isinstance(c.value, str):
            try:
                return float(c.value)
            except ValueError:
                return None
    return None


def audit(mod_state=None, mod_path: str | None = None, vanilla_dir: str | None = None) -> AuditResult:
    if mod_path is None:
        from path_constants import mod_path as _default
        mod_path = _default
    if vanilla_dir is None:
        vanilla_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vanilla_parsed")
    defs = load_definitions(mod_path)
    keys = identity_keys(mod_path, vanilla_dir)
    laws = identity_laws(mod_path, vanilla_dir)
    roots = [n for n, (k, _f, _d) in defs.items() if _is_root(n, k)]
    state_roots = [n for n, (k, _f, _d) in defs.items() if _is_state_root(n, k)]
    verb_roots = [n for n, (k, _f, _d) in defs.items() if k != "event" and n.startswith(VERB_PREFIXES)]
    reached = reach(defs, roots) | set(r for r in roots if defs[r][0] in ("event", "sgui"))
    state_reached = reach(defs, state_roots) | set(r for r in state_roots if defs[r][0] in ("event", "sgui"))
    verb_reached = reach(defs, verb_roots)
    result = AuditResult(roots=len(roots))
    for name in sorted(reached | state_reached | verb_reached):
        kind, rel, node = defs[name]
        result.definitions_read += 1
        if not isinstance(node.value, list):
            node = Node(node.key, node.op, [Node("value", "=", node.value, node.line)], node.line)
        result.flags.extend(check_definition(name, kind, rel, node, keys, laws, state=name in state_reached,
                                             verb=name in verb_reached))
    # (c) the lines' sizes, wherever they are defined
    for name, bound, worse in (("te_pa_org_victim_line", VICTIM_LINE_MAX, "above"),
                               ("te_pa_org_accepted_line", ACCEPTED_LINE_MIN, "below")):
        if name in defs:
            kind, rel, node = defs[name]
            v = node.value if isinstance(node.value, str) else None
            figure = _number(node) if v is None else None
            try:
                figure = float(v) if v is not None else figure
            except ValueError:
                figure = None
            if figure is not None and ((worse == "above" and figure > bound) or (worse == "below" and figure < bound)):
                result.flags.append(Flag(rel, node.line, "c_line", name, f"`{name}` is {figure:g}, {worse} {bound}"))
    result.flags.sort(key=lambda f: (f.file, f.line, f.rule))
    return result


def render(result: AuditResult) -> str:
    head = ("pa_identity_audit: Organizations' verbs may select by acceptance status; nothing may select by a named "
            "culture or religion.")
    if not result.flags:
        return f"{head} No flag ({result.definitions_read} definitions read from {result.roots} roots)."
    lines = [f"{head} {len(result.flags)} flag(s); no comment suppresses one (the organizations design § 13.4):"]
    for f in result.flags:
        lines.append(f"  {f.file}:{f.line}: [{f.rule}] {f.definition}: {f.message}")
    return "\n".join(lines)


def render_report(result: AuditResult) -> str:
    out = ["# The organizations' identity bar (pa_identity_audit)", "",
           "Generated by `pa_identity_audit.py` on every reload; do not edit by hand. Organizations' verbs may select "
           "by acceptance status; nothing may select by a named culture or religion (the organizations design "
           "§ 13.4). No comment suppresses a flag.", "", "## Flags", ""]
    if not result.flags:
        out += ["_None._", ""]
    for f in result.flags:
        out.append(f"- `{f.file}` — `{f.definition}` — [{f.rule}] {f.message}")
    out += ["", "## Coverage", "", f"- roots: {result.roots}", f"- definitions read: {result.definitions_read}",
            f"- flags: {len(result.flags)}", ""]
    return "\n".join(out)


def regenerate(mod_state=None) -> dict:
    """POST_LOAD_AUDITS hook: run the audit and write the report."""
    from path_constants import mod_path
    result = audit(mod_state, mod_path=mod_path)
    write_text(os.path.join(mod_path, "docs", "engine", "pa_identity_report.md"), render_report(result))
    return {"roots": result.roots, "definitions_read": result.definitions_read, "total_flags": len(result.flags),
            "unreviewed": len(result.flags), "exempted": 0}


def main(argv: list[str] | None = None) -> int:
    """Print the flags; `--strict` exits 1 on any."""
    from path_constants import mod_path
    return cli_main(lambda args: audit(mod_path=mod_path), lambda result, args: render(result),
                    argv=argv, description=__doc__.splitlines()[0],
                    strict_help="CI mode: exit 1 on any flag (none can be suppressed).")


if __name__ == "__main__":
    raise SystemExit(main())
