"""Audit of the organizations' identity bar (Private Actors; the organizations design § 13.4).

The owner, 2026-12-01: "is this action targeting the organization or the kind of people? If the former, it is okay
(even if tyrannical - it is good to have 'bad guys'), but let's avoid the latter except in mild or general forms."
Organizations' verbs may select by acceptance status; nothing may select by a named culture or religion.

It reads the organizations' script: every definition whose name starts `te_pa_org_`, `te_pa_osa_`, `te_pa_orgv_`,
`te_pa_ofv_` or `te_pa_ma_`, the generated `te_pa_gen_org_*` and `te_pa_gen_ma_*`, the organizations' events
(`te_pa_org.<n>`) and scripted GUIs (any of those prefixes), and every mod scripted effect, trigger, value and event
they reach: a call is followed with its arguments put in for the callee's `$X$` names, an event an effect fires is
followed, and a name still built from a parameter is followed to every definition it can name. It fails on:

(a) a named identity anywhere in them: a `cu:` or `rel:` literal, in a quoted string too; a culture or religion key
    as a value or as a block's key (a `switch` case); a `$CULTURE$` or `$RELIGION$` parameter (any parameter whose
    name holds CULTURE or RELIGION, at a definition or a call); a culture or religion stored (a variable, a list or a
    saved scope) other than from the pop being iterated; and, wherever in the mod one of them is called, a call that
    hands it a culture or religion (a literal, a key, or a value read through a culture or religion link);
(b) in a state action (the `te_pa_osa_*` scripted GUIs and effects, a scripted GUI of any prefix above,
    `te_pa_org_ai_quarter`, `te_pa_org_ai_posture`, the organizations' events, and what they reach): any culture,
    religion, homeland or acceptance reading or argument at all (every engine trigger, effect and iterator whose name holds one, and every
    value read through a culture or religion link: no selecting states by their people's share or homeland either);
    `change_pop_culture`, `change_pop_religion`, `move_pop`, `move_partial_pop`, `kill_population*` or
    `create_mass_migration`; or a change of a citizenship or church-and-state law;
(c) in an organization's verb (the `te_pa_orgv_*` effects and what they reach), and in any other of their effects
    but a state action's: an identity argument to `add_radicals*`, `add_loyalists*`, `kill_population*`,
    `move_partial_pop` or `create_mass_migration` that is not the iterated pop's own (`culture` / `this.culture` in
    the pop's own scope, `prev.culture` one scope below it, or `scope:<s>.culture` for a scope saved on the pop), or
    outside a pop iterator whose limit tests `pop_acceptance` (or `state_cultural_acceptance` /
    `state_religious_acceptance`) against `te_pa_org_victim_line` or `te_pa_org_accepted_line` as one of its own
    conditions (never under a NOT, OR or NOR); and in a verb, a test of culture or religion against a bare saved
    scope or variable (any people at all; its own movement's, `scope:te_pa_org_mv.culture`, and the pop's are fine), `kill_population*`, `move_partial_pop` or
    `create_mass_migration` anywhere but inside such an iterator below `te_pa_org_victim_line`; a conversion or an
    identity's removal (`change_pop_culture`, `change_pop_religion`, `convert_population`, `remove_homeland`,
    `remove_primary_culture`, `set_state_religion`); a `te_pa_org_victim_line` above 40, a `te_pa_org_accepted_line`
    below 80, or either line not a plain number (each copy of it, where it is defined twice).

(d) A read of identity in a trigger or a value (the organization's own movement's homeland, its people's acceptance)
is allowed outside a state action: only the forms above fail.

No comment suppresses a flag (the design: `where=None`). `--strict` exits 1 on any flag. A token scan of `common/`
and `events/` that reads past a stray closing brace as the engine does; culture and religion keys from
`vanilla_parsed/` and the mod's own `common/cultures` and `common/religions`; the laws' groups from `vanilla_parsed/`
and the mod's `common/laws`; the engine's identity triggers, effects and iterators by name (any outside the mod's
`te_` names holding culture, religion, homeland, acceptance, discrimination or heritage). test_pa_identity_audit.py holds a fixture of each forbidden form and each allowed one, and every evasion its review
found.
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
# The AI government's two state actions outside te_pa_osa_*: its quarter's action and its posture (te_pa_ma_turn's call,
# the counterpart of the page's posture buttons, te_pa_osa_posture_*_sgui).
STATE_NAMES = ("te_pa_org_ai_quarter", "te_pa_org_ai_posture")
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
# (a) a culture or religion literal anywhere in a word, a quoted string or a dotted chain included
LITERAL = re.compile(r"(?<![A-Za-z0-9_])(cu|rel):[A-Za-z0-9_]")
# (b) an engine name that reads or acts on a kind of people (the summaries' triggers, effects and iterators)
IDENTITY_NAME = re.compile(r"cultur|religio|homeland|acceptance|discriminat|heritage")
IDENTITY_LINKS_ALL = IDENTITY_LINKS | {"mass_migration_culture"}
# (c) what an organization's verb may never do: change who people are
VERB_IDENTITY_CHANGES = ("change_pop_culture", "change_pop_religion", "convert_population", "remove_homeland",
                         "remove_primary_culture", "set_state_religion")
# (c) the tests that take a culture or religion: in a verb, one may compare only with its own movement's people or
# the iterated pop's (a link through culture or religion), never with a bare saved scope or variable, which may hold
# any people at all
CULTURE_ARG_TESTS = {"culture", "religion", "has_culture", "has_religion", "has_pop_culture", "has_pop_religion",
                     "is_homeland", "culture_percent_state", "culture_percent_country", "religion_percent_state",
                     "religion_percent_country", "state_cultural_acceptance", "state_religious_acceptance",
                     "is_state_religion", "has_homeland"}
# Blocks that do not change the scope (a pop iterator's own scope runs through them)
CONTROL_KEYS = {"if", "else_if", "else", "limit", "AND", "OR", "NOT", "NOR", "NAND", "while", "random_list",
                "random", "hidden_effect", "custom_tooltip", "custom_description", "trigger_if", "trigger_else_if",
                "trigger_else", "switch", "effect_tooltip", "show_as_tooltip"}
NEGATING = {"NOT", "OR", "NOR", "NAND"}
PARAM = re.compile(r"\$([A-Za-z0-9_]+)\$")
# Script words that are also a culture's key (the Min Chinese culture is `min`): never a switch's case
SCRIPT_WORDS = {"min", "max", "value", "add", "subtract", "multiply", "divide", "limit", "modifier", "trigger"}
# A name still built from a parameter is followed to every definition it can name when its literal part is this long
# (a bare `$DO$` names everything and is followed only where an argument resolves it).
PATTERN_MIN_LITERAL = 8
REACH_CONTEXTS_MAX = 400000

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
    """The file's top-level nodes. A stray closing brace at the top level is passed over, as the engine reads past it,
    so no definition after one is hidden from the audit."""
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

    top: list[Node] = []
    while pos < len(toks):
        top.extend(block())
    return top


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


MERGE_PREFIX = re.compile(r"^(?:TRY_)?(?:INJECT|REPLACE)(?:_OR_CREATE)?:")


def load_definitions(mod_path: str) -> dict[str, tuple[str, str, Node]]:
    """name -> (kind, file, node) for the mod's scripted effects, triggers, values, scripted GUIs and events. A name
    defined more than once (a second copy, or an `INJECT:`/`REPLACE:` of it) keeps each further copy as `name#2`,
    `name#3`, ..., which the reach visits with the name and the checks read, so no copy goes unread whichever one the
    engine keeps."""
    defs: dict[str, tuple[str, str, Node]] = {}
    for sub, kind in list(DEF_DIRS.items()) + [("events", "event")]:
        root = os.path.join(mod_path, sub)
        if not os.path.isdir(root):
            continue
        for base, dirs, files in os.walk(root):
            dirs.sort()
            for fname in sorted(files):
                if not fname.endswith(".txt"):
                    continue
                path = os.path.join(base, fname)
                rel = os.path.relpath(path, mod_path)
                with open(path, encoding="utf-8-sig", errors="replace") as fh:
                    for n in parse(fh.read()):
                        if n.key and (isinstance(n.value, list) or kind == "value") and n.key != "namespace":
                            name = MERGE_PREFIX.sub("", n.key)
                            key, k = name, 1
                            while key in defs:
                                k += 1
                                key = f"{name}#{k}"
                            defs[key] = (kind, rel, n)
    return defs


def _copies(defs, name: str):
    k = 2
    while f"{name}#{k}" in defs:
        yield f"{name}#{k}"
        k += 1


def _is_root(name: str, kind: str) -> bool:
    name = name.split("#")[0]
    if kind == "event":
        return name.startswith(EVENT_PREFIX)
    return name.startswith(ROOT_PREFIXES)


def _is_state_root(name: str, kind: str) -> bool:
    name = name.split("#")[0]
    if kind == "event":
        return name.startswith(EVENT_PREFIX)
    # A scripted GUI is a player's button: every one among the organizations' is a state action, whatever its prefix.
    if kind == "sgui" and name.startswith(ROOT_PREFIXES):
        return True
    return name.startswith(STATE_PREFIXES) or name in STATE_NAMES


def _subst(word: str, args: dict) -> str:
    return PARAM.sub(lambda m: args.get(m.group(1), m.group(0)), word) if "$" in word else word


def _pattern(word: str):
    """A regex for the names a word still built from a parameter can name, or None when its literal part is too short
    to say (a bare `$DO$`)."""
    literal = PARAM.sub("", word)
    if len(literal) < PATTERN_MIN_LITERAL or word.startswith("$"):
        return None
    parts = PARAM.split(word)
    rx = "".join(re.escape(p) if i % 2 == 0 else "[A-Za-z0-9_]+" for i, p in enumerate(parts))
    return re.compile(rf"^{rx}$")


def reach(defs, roots) -> set[str]:
    """Every definition the roots reach. A call is followed with its arguments put in for the callee's `$X$` names
    (so a dispatch through a parameter, `$DO$ = { ... }`, reaches what it names); an event an effect fires is followed;
    a name still built from a parameter no argument resolves is followed to every definition it can name."""
    callable_names = {n for n, (k, _f, _d) in defs.items() if k in ("effect", "trigger", "value", "event")}
    seen: set[str] = set()
    contexts: set = set()
    todo = [(r, ()) for r in roots]
    patterns: dict = {}
    while todo and len(contexts) < REACH_CONTEXTS_MAX:
        name, args = todo.pop()
        if (name, args) in contexts or name not in defs:
            continue
        contexts.add((name, args))
        seen.add(name)
        todo.extend((c, args) for c in _copies(defs, name) if (c, args) not in contexts)
        argd = dict(args)
        body = defs[name][2].value
        nodes = body if isinstance(body, list) else [Node("value", "=", body, 0)]
        for n, _anc in walk(nodes):
            for w, is_key in ((n.key, True), (n.value if isinstance(n.value, str) else None, False)):
                if not w:
                    continue
                w2 = _subst(w, argd)
                if "$" not in w2:
                    if w2 in callable_names:
                        call_args = ()
                        if is_key and isinstance(n.value, list):
                            call_args = tuple(sorted((c.key, _subst(c.value, argd)) for c in n.value
                                                     if c.key and isinstance(c.value, str)))
                        if (w2, call_args) not in contexts:
                            todo.append((w2, call_args))
                    continue
                if w2 not in patterns:
                    rx = _pattern(w2)
                    patterns[w2] = [c for c in callable_names if rx.match(c)] if rx else []
                todo.extend((c, ()) for c in patterns[w2] if (c, ()) not in contexts)
    return seen


def _value_text(n: Node) -> list[str]:
    if isinstance(n.value, str):
        return [n.value]
    return [c.value for c in n.value if isinstance(c.value, str) and c.key in ("value", "target", None)]


def _has_identity_link(word: str) -> bool:
    return any(seg.split(":")[-1] in IDENTITY_LINKS_ALL for seg in word.split("."))


def _limit_of(n: Node) -> list[Node]:
    if isinstance(n.value, list):
        for c in n.value:
            if c.key == "limit" and isinstance(c.value, list):
                return c.value
    return []


def _conjuncts(nodes):
    """A limit's own conditions: its direct children and what an AND holds, never under a NOT, OR, NOR or NAND (an
    acceptance test there does not select by acceptance)."""
    for c in nodes:
        if c.key == "AND" and isinstance(c.value, list):
            yield from _conjuncts(c.value)
        elif c.key not in NEGATING:
            yield c


def _acceptance_iter(ancestors, below_victim_only: bool):
    """The nearest ancestor pop iterator whose limit tests acceptance against the organizations' named lines as one of
    its own conditions; None when there is none."""
    for a in reversed(ancestors):
        if not (a.key and POP_ITER.match(a.key)):
            continue
        for c in _conjuncts(_limit_of(a)):
            if c.key in ACCEPTANCE_TESTS and isinstance(c.value, str):
                if below_victim_only:
                    if c.value == "te_pa_org_victim_line" and c.op in ("<", "<="):
                        return a
                elif c.value in ("te_pa_org_victim_line", "te_pa_org_accepted_line"):
                    return a
        return None
    return None


def _own_identity(ancestors, it: Node, value: str) -> bool:
    """Whether an identity argument is the iterated pop's own: `culture` / `this.culture` in the pop's own scope,
    `prev.culture` one scope below it, or `scope:<s>.culture` for a scope saved on the pop itself."""
    if not isinstance(value, str) or it not in ancestors:
        return False
    below = ancestors[ancestors.index(it) + 1:]
    depth = sum(1 for a in below if a.key not in CONTROL_KEYS and not (a.key or "").isdigit())
    link = value.split(".")[-1]
    if link not in ("culture", "religion"):
        return False
    head = value[: -len(link)].rstrip(".")
    if head in ("", "this") and depth == 0:
        return True
    if head == "prev" and depth == 1:
        return True
    if head.startswith("scope:") and "." not in head:
        saved = head.removeprefix("scope:")
        return any(c.key in SAVE_SCOPE and c.value == saved for c in it.value if isinstance(c, Node)) or any(
            c.key in CONTROL_KEYS and isinstance(c.value, list)
            and any(x.key in SAVE_SCOPE and x.value == saved for x, _ in walk(c.value)) for c in it.value)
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
            if LITERAL.search(w):
                flag(n, "a_literal", f"a named culture or religion, `{w}`")
            if "$" in w and PARAM_IDENTITY.search(w):
                flag(n, "a_param", f"a culture or religion parameter, `{w}`")
        if n.key and n.key.isupper() and PARAM_IDENTITY.search(n.key):
            flag(n, "a_param", f"a culture or religion passed as a parameter, `{n.key}`")
        if isinstance(n.value, str) and n.value in keys:
            flag(n, "a_key", f"a culture or religion key as a value, `{n.key} = {n.value}`")
        if n.key in keys and isinstance(n.value, list) and n.key not in SCRIPT_WORDS:
            flag(n, "a_key", f"a culture or religion key as a block's key (a switch's case), `{n.key}`")
        in_pop = any(a.key and POP_ITER.match(a.key) for a in anc)
        if n.key in STORE_EFFECTS and not in_pop:
            if any(_has_identity_link(w) for w in _value_text(n)):
                flag(n, "a_stored", f"a culture or religion stored with `{n.key}`")
        if n.key in SAVE_SCOPE and not in_pop and anc:
            holder = anc[-1].key or ""
            if holder in IDENTITY_LINKS or _has_identity_link(holder) or "culture" in holder or "religion" in holder \
                    or LITERAL.search(holder):
                flag(n, "a_stored", f"a culture or religion saved as a scope inside `{holder}`")
        # (b) a state action: no reading of or argument by a kind of people at all
        if state:
            if n.key in IDENTITY_ARGS or (n.key and IDENTITY_NAME.search(n.key) and not n.key.startswith("te_")):
                flag(n, "b_arg", f"a culture, religion, homeland or acceptance reading in a state action, `{n.key}`")
            elif isinstance(n.value, str) and _has_identity_link(n.value):
                flag(n, "b_arg", f"a value read through a culture or religion link in a state action, "
                                 f"`{n.key} = {n.value}`")
            if n.key and n.key.startswith(STATE_FORBIDDEN):
                flag(n, "b_effect", f"`{n.key}` in a state action: it acts on a kind of people, not the organization")
            if n.key in LAW_CHANGES:
                law = (n.value if isinstance(n.value, str) else "").removeprefix("law_type:")
                if law in laws:
                    flag(n, "b_law", f"a state action changes `{law}`, a law of citizenship or religion")
        # (c) an identity argument to an effect on pops: in a verb, and in any other effect the organizations' script
        # reaches (§ 13.4 (d) allows a read of identity in a trigger or a value; an effect stores only the slot key);
        # a state action's is (b)'s
        if not state and n.key and n.key.startswith(VERB_ARG_EFFECTS + VERB_REMOVALS) and isinstance(n.value, list):
            it = _acceptance_iter(anc, below_victim_only=False)
            for c in [c for c in n.value if c.key in ("culture", "religion")]:
                if not (it is not None and _own_identity(anc, it, c.value)):
                    flag(c, "c_arg", f"`{n.key}` with an identity argument outside an iterator over pops by "
                                     "acceptance against te_pa_org_victim_line or te_pa_org_accepted_line, or "
                                     "not the iterated pop's own")
        # (c) an organization's verb
        if verb:
            if n.key and n.key.startswith(VERB_REMOVALS) and _acceptance_iter(anc, below_victim_only=True) is None:
                flag(n, "c_removal", f"`{n.key}` in a verb outside an iterator over pops below te_pa_org_victim_line")
            if n.key in CULTURE_ARG_TESTS:
                for v in _value_text(n):
                    if v.startswith(("scope:", "var:", "global_var:", "local_var:")) and "." not in v:
                        flag(n, "c_select", f"`{n.key} = {v}` in a verb: it selects by a people held in a saved "
                                            "scope or a variable, not its own movement's or the iterated pop's")
            if n.key in VERB_IDENTITY_CHANGES:
                flag(n, "c_change", f"`{n.key}` in a verb: an organization does not change who people are")
    return flags


def check_calls(defs, reached: set[str], keys: set[str], mod_path: str) -> list[Flag]:
    """(a) at every call of one of the organizations' definitions, wherever it is in the mod (an event, a journal
    entry, an on-action, a button the audit does not otherwise read): an argument that is a culture or religion
    literal, key or link."""
    flags: list[Flag] = []

    def scan(rel: str, tops) -> None:
        for top in tops:
            # the definition's own body, not the definition: a call sits inside one
            for n, _anc in walk(top.value if isinstance(top.value, list) else []):
                if n.key in reached and isinstance(n.value, list):
                    for c in n.value:
                        v = c.value if isinstance(c.value, str) else None
                        if v and (LITERAL.search(v) or v in keys or _has_identity_link(v)):
                            flags.append(Flag(rel, c.line, "a_call", top.key or "",
                                              f"a call of `{n.key}` hands it a culture or religion, `{c.key} = {v}`"))

    for _kind, rel, node in defs.values():
        scan(rel, [node])
    read_dirs = tuple(os.path.join(mod_path, d) for d in list(DEF_DIRS) + ["events"])
    for sub in ("common", "events"):
        for base, dirs, names in os.walk(os.path.join(mod_path, sub)):
            dirs.sort()
            if base.startswith(read_dirs):
                continue
            for fname in sorted(names):
                if not fname.endswith(".txt"):
                    continue
                path = os.path.join(base, fname)
                with open(path, encoding="utf-8-sig", errors="replace") as fh:
                    text = fh.read()
                if "te_pa_" in text:
                    scan(os.path.relpath(path, mod_path), parse(text))
    return flags


def _number(node: Node) -> float | None:
    """A line's figure when it is a plain number (`N`, or a block holding `value = N` and nothing else); None when it
    is computed, since its bound cannot then be read."""
    kids = node.value if isinstance(node.value, list) else []
    if len(kids) == 1 and kids[0].key == "value" and isinstance(kids[0].value, str):
        try:
            return float(kids[0].value)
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
    for line_name, bound, worse in (("te_pa_org_victim_line", VICTIM_LINE_MAX, "above"),
                                    ("te_pa_org_accepted_line", ACCEPTED_LINE_MIN, "below")):
        for name in [line_name, *_copies(defs, line_name)] if line_name in defs else []:
            kind, rel, node = defs[name]
            v = node.value if isinstance(node.value, str) else None
            figure = _number(node) if v is None else None
            try:
                figure = float(v) if v is not None else figure
            except ValueError:
                figure = None
            if figure is None:
                result.flags.append(Flag(rel, node.line, "c_line", name,
                                         f"`{line_name}` is not a plain number, so its bound cannot be read"))
            elif (worse == "above" and figure > bound) or (worse == "below" and figure < bound):
                result.flags.append(Flag(rel, node.line, "c_line", name,
                                         f"`{line_name}` is {figure:g}, {worse} {bound}"))
    # (a) every call of one of the organizations' own definitions, wherever it is
    result.flags.extend(check_calls(defs, {r for r in roots if defs[r][0] != "event"}, keys, mod_path))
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
