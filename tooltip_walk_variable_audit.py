"""Audit a variable set and then read in one effect body that a tooltip walks (#918).

A scripted GUI's or a journal entry button's `effect`, an event `option` and a
decision's `when_taken` are walked every frame their tooltip shows. The walk
tests each `limit` and evaluates each value against the current state, and
writes nothing. So a body that `set_variable`s a name and later reads it
(`var:X` in a `limit`, a `switch`'s `trigger`, a value, a `prev.` / `scope:`
chain) finds it unset during the walk and logs `Failed to fetch variable`,
`Event target link 'var' returned an unset scope`, `Invalid left side during
comparison 'var'` or `Value of wrong type … 'none'` every frame. The click
works, so nothing shows it until someone hovers the button
(`docs/guides/scripting_best_practices.md` § "Workaround 2" and § "An
Option's Tooltip Walks Its Effects"). Grand Monuments hit it twice:
`gm_com_drop` in `gm_country_refresh` (about 150 lines a burst, 2026-10-07)
and `gm_rebuild_level` as the `trigger` of a 200-case switch reached from the
Rededicate button (about 600 lines a frame, 2026-10-12).

Roots
-----
* every `effect` block in `common/scripted_guis/` and `common/scripted_buttons/`;
* every `option` of an event, its `trigger` and `ai_chance` left out, then
  the event's `after`, walked as the rest of the option's body (an `after`'s
  effects show in every option's preview: scripting_best_practices.md §
  "`every_*` Iterators Enumerate in Tooltip Previews");
* every decision's `when_taken`.

An event's `immediate` is not a root: it runs for real when the event fires,
so what it sets is there when the options' tooltips walk (it counts as code
that keeps a variable set, below).

The walk
--------
From each root the body is walked in order, scripted effects, scripted
triggers and script values inlined, each call's `$PARAM$` arguments
substituted (a forwarded `X = $X$` keeps its first caller's value). Scope is
followed block by block: `scope:x`, `root`, `prev`, an iterator or a scope
link starts a new scope, and `save_scope_as` names the current one (the walk
does run it: § "An Option's Tooltip Walks Its Effects"). A read is flagged when

1. an earlier `set_variable` / `change_variable` of the name (global forms too)
   in the same walk wrote it on the same scope;
2. no guard covers it. A `has_variable = <V>` (or `exists = var:<V>`) in an
   `if` / `else_if` / iterator `limit`, a `trigger_if` limit, or before the
   read in the same `AND`, works two ways:
   * V a *scratch* name, every write of it removed later in its own body on
     a path the write runs on (not in a sibling `if` / `else` branch, a
     `random_list` or `switch` branch, or another option of the event): a
     click-only marker, a staged figure. It cannot be set while a tooltip
     shows, so the guard is false in the walk and the walk skips what it
     guards. Only writes of V's own name count here, not a `$J$` template
     no caller fills in;
   * any other V, a flag a click or a pulse sets and leaves (`gm_com_open`):
     once set, the walk enters what it guards every frame, so the block is
     walked; only a read of V itself behind the guard is safe.
   A guard after the read, or beside it in a `NOT` / `NOR` / `NAND` (which
   reads every child), covers nothing. In an `OR`, a child
   `NOT = { has_variable = x }` covers x in the children after it (the OR
   stops at its first true child), as `nd_taboo_effective_ceiling_value`
   relies on; `variable_guard_audit` reads that shape as sound too. A guard in a scripted trigger the
   `limit` calls counts, and one behind a link (`root = { has_variable = x }`)
   covers `root.var:x`;
3. nothing else keeps the name set (below).

The reads of an `if`'s branches start from what was set before the `if`, so
a set in one branch is not "earlier" for its sibling. `var:X ?= …` is never a
read (false when unset, nothing logged). A script value compared in a
`limit` is walked on either side (`x_val > 0`), and a `random_list` branch's
`modifier = { add = … }` weight is read on the branch's own scope (the
`modifier` link yields a value, so it is no scope change).

"Other code keeps it set"
-------------------------
A variable is left out when some write of it runs without a tooltip root and
nothing later in the same body removes it: those usually exist when the walk
runs (`gm_grandeur`: the country refresh keeps it on every monument state).
Concretely, a write site *keeps* the name when

* it is not inside a root (`option`, a button's `effect`, `when_taken`),
  and, in a scripted effect, the effect is reached through call edges
  (`script_call_graph`) from somewhere that is not a root: an on-action, a
  journal entry, an event's `immediate` or `after`, a law, history; and
* the same body (the scripted effect; an event's or an entity's top-level
  block) does not remove the name later, directly or through an effect it
  calls. `gm_com_drop` was written and removed in one pass of the refresh,
  which the pulse also runs, so it was flagged; an event that sets a name in
  `immediate` and removes it in `after` keeps it for its options.

A write with `$NAME$` in a helper is resolved at each caller that passes the
name (forwards followed); the caller's place decides. A write whose name is a
bare `$X$` no caller fills in is ignored. A name that stays a pattern
(`gm_ig_net_$IG$` with no literal caller) keeps every name it fits.

A kept name is still unset wherever the code that keeps it has not yet run
on the object: before its first pulse, or on a save made before the name
existed. #2394 was that: `te_pa_row_sync` wrote `te_pa_r_held_levels`
through `te_pa_copy_from` and compared it; the firm's own turn runs the sync
too, so the name was kept, and the owner's save from before the name logged
44 lines in the first three minutes after loading, and none after. Flagging kept
names too would add about 3,600 reads (2026-12-04) and more than double the
run, so they stay out of CI. `--root` walks its root a second time with them
in and lists each such read with the write that keeps it ("kept by"), to
explain a log line no flag covers.

The kept names a branch adds (`--base`, #2404)
----------------------------------------------
Only a name newer than the save can be missing from it, and a change adds
few. `--base <ref>` (`audit_new`; preflight's `new-kept-vars`, which CI
runs against a pull request's base) compares the script with its merge base
with `<ref>`: a name is new when the tree keeps it and the base did not,
because the base never wrote it or wrote it only where nothing kept it. Each
read of a new name after a write in a walked body is flagged, with the same
guards as above. Its suppression comment is its own, on the same line as the
audit's would be:

    limit = { var:x > 0 } # REVIEWED 2026-12-18 (tooltip_walk_new): <why the body cannot show before the keeper runs>

After the merge the name is in the base and unchecked, so that comment is
never stale; the audit itself does not read it.

Blind spots
-----------
* Local variables (`set_local_variable` / `local_var:`): whether the walk
  writes them is unverified, and the mod reads them some fifteen thousand
  times. Not audited.
* Scope identity is by the path written: a write in `scope:x = { … }` read as
  `prev.var:X` from inside an iterator, or a state's `owner` that is the root
  country, reads as another scope (missed, not falsely flagged).
* A `limit` whose truth depends on anything but a `has_variable` of a
  scratch name is taken to pass; every branch of an `if` chain, every
  `random_list` branch and every `switch` case is walked.
* "Removed later in the same body" looks inside one body only: a pulse that
  sets `x` in effect A and removes it in B, which the pulse calls after A,
  reads as keeping `x`. So a button that calls A, reads `x` and calls B is
  not flagged. The same holds for deciding what is scratch.
* A name written to the same object by unrelated code that keeps it is
  enough to clear a read, whatever the scope: a scratch name shared by a
  pulse that keeps it hides a real flag.
* `exists = var:X` is read as a guard, not as a read; whether it logs when X
  is unset is unverified.

Suppression
-----------
Fix the read: compare the values directly (`var:a > some_script_value`), read
a variable that persists between runs, guard the read with `has_variable = X`
(false in the walk, true once the set has run), or put the body behind a
click-only marker (`set_variable = m  if = { limit = { has_variable = m }
remove_variable = m … } }`). Where a read is provably safe, say why on the
read line:

    limit = { var:x > 0 } # REVIEWED 2026-11-12 (tooltip_walk): <why the walk never reaches it unset>

The read line is where the `var:` is written; for a read that arrives as a
`$PARAM$` argument (`SPEC_LEVEL = var:gm_rebuild_level`), the line of the
call that passes it. A tag on a line with no flag is stale and fails
`--strict`. `--root <sgui, event id or decision>` prints one root's walk
flags with their call chains, then its reads of kept names (never failing).

Where it runs: CI (`--strict`, through `scripts/run_audits.py`) and the
command line, not the server's reload. A run takes about 25 s cold; the
per-file parse and call scan are kept across runs in one process
(`_PARSE_CACHE`, `_CALL_SCAN_CACHE`), but the walk is most of a warm run, so
a warm one still takes 13 to 15 s, too much for every `POST /reload`.
`regenerate()` is there for the day it joins POST_LOAD_AUDITS: it writes
docs/engine/tooltip_walk_variable_report.md.
"""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
from dataclasses import dataclass, field

import variable_guard_audit as vga
from audit_common import AuditResult as _AuditResult
from audit_common import StaleTag, cli_main, parse_reviewed, write_text
from iterator_limit_audit import blank_comments_and_strings

CHECK = "tooltip_walk"
# The `--base` check's own tag: a read of a kept name the branch adds.
NEW_CHECK = "tooltip_walk_new"
AUDIT_DIRS = ("common", "events")
REPORT = os.path.join("docs", "engine", "tooltip_walk_variable_report.md")

# Root blocks by directory under common/: a button's `effect`, a decision's
# `when_taken`. Events: every `option`.
ROOT_BLOCKS = {
    "scripted_guis": "effect",
    "scripted_buttons": "effect",
    "decisions": "when_taken",
}
# Keys of an option that are not its effects.
OPTION_SKIP = {"trigger", "ai_chance", "show_as_unavailable", "is_shown", "possible"}

# write key -> variable prefix
WRITE_KEYS = {
    "set_variable": "var", "change_variable": "var",
    "set_global_variable": "global_var", "change_global_variable": "global_var",
}
REMOVE_KEYS = {"remove_variable": "var", "remove_global_variable": "global_var"}
GUARD_KEYS = {"has_variable": "var", "has_global_variable": "global_var"}
SAVE_SCOPE_KEYS = {"save_scope_as", "save_temporary_scope_as"}
# Blocks that only describe effects; nothing in them runs.
DISPLAY_ONLY = {"map_tooltip", "event_outcome_effect_desc", "event_outcome_activated_effect_desc"}
# Scalar keys whose value is a name, never a script value to evaluate.
NAME_KEYS = {"name", "text", "id", "desc", "tooltip", "title", "type", "building", "key",
             "default", "icon", "trigger_desc", "flag", "variable"}
CHAIN_KEYS = ("if", "else_if", "else")
_DIRECTIVE_RE = re.compile(r"^(?:TRY_)?(?:INJECT|REPLACE)(?:_OR_CREATE)?:")
_EVENT_ID_RE = re.compile(r"^[A-Za-z_][\w]*\.\d+$")
_PARAM_RE = re.compile(r"\$(\w+)\$")
_DISPATCH_RE = re.compile(r"^[A-Za-z0-9_$]+$")
_SEG_VAR_RE = re.compile(r"^(var|global_var):([A-Za-z0-9_$\-]+)$", re.I)
_ANY_WRITE_RE = re.compile(r"\b(?:set|change|remove)_(?:global_)?variable\b")

ROOT_SCOPE = "ROOT"
# A scope saved inside `create_container`: the walk creates no container, so
# the scope stays unset and `exists = scope:x` on it is false
# (scripting_best_practices.md § "An Option's Tooltip Walks Its Effects").
UNSET = "<unset>"
CREATE_KEYS = {"create_container"}
GLOBAL_SCOPE = "GLOBAL"
MAX_DEPTH = 40


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------


@dataclass
class Def:
    kind: str  # "effect" | "trigger" | "value"
    name: str
    file: str
    node: vga.Node


@dataclass
class Root:
    kind: str  # "sgui" | "button" | "option" | "decision"
    label: str  # "gm_rededicate_sgui", "monument_events.17 option 2", ...
    file: str
    line: int
    node: vga.Node
    skip: frozenset = frozenset()
    # An option's tooltip shows the event's `after` too: walked after the option.
    after: vga.Node | None = None


@dataclass
class Site:
    """One place a variable is written or removed, at the line that decides it
    (for a `$NAME$` resolved at a caller, the caller's call line)."""
    prefix: str
    name: str  # concrete, or a pattern if `pattern`
    file: str
    line: int
    body: tuple  # what "the same body" means for a later removal
    background: bool  # runs without a tooltip root
    pattern: re.Pattern | None = None


@dataclass
class Flag:
    file: str
    line: int
    variable: str  # "var:x" / "global_var:x"
    kind: str  # "limit", "switch trigger", "value", "scope"
    set_at: str  # "file:line" of the earlier write
    roots: list[str] = field(default_factory=list)
    chain: list[str] = field(default_factory=list)  # first root's call chain to the read
    via_argument: bool = False  # the read arrives as a `$PARAM$` argument
    exemption: dict | None = None
    kept_by: str | None = None  # a kept read (`--root` only): "file:line" of a write that keeps it


@dataclass
class AuditResult(_AuditResult):
    """`stale` holds the `(tooltip_walk)` tags on a line with no flag.
    `kept` (with `only_root` alone) holds the reads after a write of a name
    other code keeps set: never failing, listed to explain a log line."""

    flags: list[Flag] = field(default_factory=list)
    roots: int = 0
    kept: list[Flag] = field(default_factory=list)
    # `audit_new` only: the base commit compared with, and the kept names
    # ("var:x") the tree has that the base does not keep.
    base: str | None = None
    new_names: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------


def _strip(name: str) -> str:
    return _DIRECTIVE_RE.sub("", name)


def _files(mod_path: str):
    for sub in AUDIT_DIRS:
        base = os.path.join(mod_path, sub)
        if not os.path.isdir(base):
            continue
        for root, dirs, files in os.walk(base):
            dirs.sort()
            for fname in sorted(files):
                if fname.endswith(".txt"):
                    p = os.path.join(root, fname)
                    yield p, os.path.relpath(p, mod_path).replace(os.sep, "/")


def _subdir(rel: str) -> str:
    parts = rel.split("/")
    if parts[0] == "events":
        return "events"
    return parts[1] if len(parts) > 2 else ""


DEF_DIRS = {"scripted_effects": "effect", "scripted_triggers": "trigger", "script_values": "value"}


# Kept across runs in one process (the server's reloads), so a run reads again
# only what changed: {abs path: ((size, mtime_ns), tree or None)} for the
# parse, and {abs path: ((size, mtime_ns), effect-name token, effect_calls)}
# for event_context_audit's per-file call scan. A tree is read, never written.
_PARSE_CACHE: dict = {}
_CALL_SCAN_CACHE: dict = {}


def _stamp(path: str) -> tuple[int, int] | None:
    try:
        st = os.stat(path)
    except OSError:
        return None
    return (st.st_size, st.st_mtime_ns)


class Mod:
    """The parsed files the audit reads, its definitions and roots."""

    def __init__(self, mod_path: str, files: list[tuple[str, str]] | None = None):
        """`files`, as `_files` yields them, stands in for the tree under
        `mod_path`: the script as another commit had it (`base_files`)."""
        self.mod_path = mod_path
        self.trees: dict[str, vga.Node] = {}
        self.defs: dict[str, dict[str, Def]] = {"effect": {}, "trigger": {}, "value": {}}
        self.roots: list[Root] = []
        self.files: list[tuple[str, str]] = list(_files(mod_path)) if files is None else list(files)
        for path, rel in self.files:
            sub = _subdir(rel)
            tree = self._parse(path, sub)
            if tree is None:
                continue
            self.trees[rel] = tree
            if sub in DEF_DIRS:
                kind = DEF_DIRS[sub]
                for child in tree.children:
                    if child[0] != "block" or not child[1].key:
                        continue
                    node = child[1]
                    name = _strip(node.key)
                    # A later REPLACE wins; otherwise the first definition.
                    if name not in self.defs[kind] or node.key.startswith(("REPLACE", "TRY_REPLACE")):
                        self.defs[kind][name] = Def(kind, name, rel, node)
            elif sub in ROOT_BLOCKS:
                want = ROOT_BLOCKS[sub]
                kind = "decision" if sub == "decisions" else ("sgui" if sub == "scripted_guis" else "button")
                for child in tree.children:
                    if child[0] != "block" or not child[1].key:
                        continue
                    for sc in child[1].children:
                        if sc[0] == "block" and sc[1].key == want:
                            self.roots.append(Root(kind, _strip(child[1].key), rel, sc[1].line, sc[1]))
            elif sub == "events":
                for child in tree.children:
                    if child[0] != "block" or not child[1].key or not _EVENT_ID_RE.match(child[1].key):
                        continue
                    n = 0
                    after = next((sc[1] for sc in child[1].children
                                  if sc[0] == "block" and sc[1].key == "after"), None)
                    for sc in child[1].children:
                        if sc[0] == "block" and sc[1].key == "option":
                            n += 1
                            self.roots.append(Root("option", f"{child[1].key} option {n}", rel,
                                                   sc[1].line, sc[1], frozenset(OPTION_SKIP), after))


    @staticmethod
    def _parse(path: str, sub: str) -> vga.Node | None:
        stamp = _stamp(path)
        hit = _PARSE_CACHE.get(path)
        if hit is not None and stamp is not None and hit[0] == stamp:
            return hit[1]
        try:
            with open(path, encoding="utf-8-sig", errors="replace") as fh:
                text = fh.read()
        except OSError:
            return None
        if sub not in DEF_DIRS and sub not in ROOT_BLOCKS and sub != "events" \
                and not _ANY_WRITE_RE.search(text):
            tree = None  # no write, no def, no root: nothing to read here
        else:
            tree = vga.parse_tree(blank_comments_and_strings(text)[0])
        if stamp is not None:
            _PARSE_CACHE[path] = (stamp, tree)
        return tree

    def _fitting(self, template: str) -> list[Def]:
        """The effects and triggers a parameterised name (`helper_$KIND$`) fits."""
        memo = self.__dict__.setdefault("_fit_defs", {})
        hit = memo.get(template)
        if hit is None:
            literal = _PARAM_RE.split(template)[::2]
            pat = re.compile("^" + "[A-Za-z0-9_]+".join(re.escape(p) for p in literal) + "$")
            hit = memo[template] = [d for kind in ("effect", "trigger")
                                    for n, d in self.defs[kind].items() if pat.match(n)]
        return hit

    def summary(self, d: Def) -> tuple[frozenset, frozenset, frozenset]:
        """(reads, writes, guards): the variable names `d` could read, write
        and test with `has_variable` / `exists`, through what it calls, as
        written (a name may hold `$PARAM$`s).
        A call through a parameterised name adds `$`, which matches anything."""
        memo = self.__dict__.setdefault("_summary", {})
        key = (d.kind, d.name)
        if key in memo:
            return memo[key]
        memo[key] = (frozenset(),) * 3  # a cycle adds nothing more
        reads: set[str] = set()
        writes: set[str] = set()
        guards: set[str] = set()
        todo = [d.node]
        while todo:
            node = todo.pop()
            for c in node.children:
                if c[0] == "block":
                    toks = (c[1].key,)
                    todo.append(c[1])
                    if c[1].key in WRITE_KEYS:
                        nm = _name_of(c[1])
                        if nm:
                            writes.add(nm)
                elif c[0] == "scalar":
                    toks = (c[1], c[3])
                    if c[1] in WRITE_KEYS and c[3]:
                        writes.add(c[3])
                    elif c[1] in GUARD_KEYS and c[3]:
                        guards.add(c[3])
                else:
                    toks = (c[1],)
                for t in toks:
                    if not t:
                        continue
                    if "var:" in t:
                        names = [m.group(1) for m in re.finditer(r"var:([A-Za-z0-9_$\-]+)", t)]
                        reads.update(names)
                        if c[0] == "scalar" and c[1] == "exists":
                            guards.update(names)
                    if "$" in t:
                        if "var:" not in t:
                            if t != toks[0]:
                                # A value: whatever the argument is (a `var:`,
                                # a script value), kept as written.
                                reads.add(t)
                            elif _PARAM_RE.sub("", t) and _DISPATCH_RE.match(t):
                                # `helper_$KIND$`: any effect or trigger the
                                # name's pattern fits.
                                for sub in self._fitting(t):
                                    if sub is not d:
                                        r, w, g = self.summary(sub)
                                        reads |= r
                                        writes |= w
                                        guards |= g
                            elif c[0] == "scalar":
                                # `$EFFECT$ = yes`: whatever a caller names.
                                reads.add("$")
                                writes.add("$")
                                guards.add("$")
                            # A `$WHO$ = { … }` block is a scope: its body
                            # is read like any other.
                        continue
                    for kind in ("effect", "trigger", "value"):
                        sub = self.defs[kind].get(t)
                        if sub is not None and sub is not d:
                            r, w, g = self.summary(sub)
                            reads |= r
                            writes |= w
                            guards |= g
        res = (frozenset(reads), frozenset(writes), frozenset(guards))
        memo[key] = res
        return res


# ---------------------------------------------------------------------------
# Who keeps a variable set
# ---------------------------------------------------------------------------


def _root_context(rel: str, path: tuple[str, ...]) -> bool:
    """True when a site at `path` (block keys below the top-level entity) in
    file `rel` sits inside a tooltip root."""
    sub = _subdir(rel)
    if sub == "events":
        return "option" in path or path[:1] == ("after",)
    want = ROOT_BLOCKS.get(sub)
    return bool(want and path and path[0] == want)


def _body(rel: str, entity: str, path: tuple[str, ...]) -> tuple:
    if _subdir(rel) == "scripted_effects":
        return ("effect", entity)
    return (rel, entity, path[0] if path else "")


class Keepers:
    """Which variable names some code outside a tooltip root keeps set."""

    def __init__(self, mod: Mod):
        import event_context_audit as eca
        import script_call_graph as scg

        # The calls of every script file (event_context_audit's scan, the
        # console harnesses read too), each file's scan kept while it stands.
        names = set(mod.defs["effect"])
        token = hash(frozenset(names))
        effect_calls: dict[str, list] = {}
        for path, rel in mod.files:
            stamp = _stamp(path)
            hit = _CALL_SCAN_CACHE.get(path)
            if hit is None or stamp is None or hit[0] != stamp or hit[1] != token:
                calls = eca.scan_file(path, rel, names, strip_directives=True).effect_calls
                hit = (stamp, token, calls)
                if stamp is not None:
                    _CALL_SCAN_CACHE[path] = hit
            for callee, lst in hit[2].items():
                effect_calls.setdefault(callee, []).extend(lst)
        self.effect_calls = effect_calls
        cg = scg.calls_only({n: d.file for n, d in mod.defs["effect"].items()}, effect_calls)
        self.cg = cg
        self.effects = set(mod.defs["effect"])

        # Effects reached from somewhere that is not a tooltip root.
        starts: list = []
        for e in cg.edges:
            if e.kind != "call" or e.src.kind == scg.EFFECT:
                continue
            file = e.file
            if not _root_context(file, e.path):
                starts.append(e.dst)
        bg: set = set()
        todo = list(starts)
        while todo:
            n = todo.pop()
            if n in bg:
                continue
            bg.add(n)
            todo.extend(x.dst for x in cg.edges_from(n, lambda x: x.kind == "call"))
        self.background_effects = {n.name for n in bg if n.kind == scg.EFFECT}

        self.writes: list[Site] = []
        self.removes: list[Site] = []
        for rel, tree in mod.trees.items():
            for child in tree.children:
                if child[0] == "block" and child[1].key:
                    entity = _strip(child[1].key)
                    self._scan(rel, entity, child[1], ())
        # Mutually exclusive branches per file, as line spans: an `if` chain's
        # branches, `random_list` and `switch` branches, an event's options.
        self._branches: dict[str, list[list[tuple[int, int]]]] = {
            rel: _exclusive_groups(tree, rel) for rel, tree in mod.trees.items()}
        # Each group with its first and last line, so a line outside a group
        # skips it without a look at its branches.
        self._branch_bounds: dict[str, list[tuple[int, int, list]]] = {
            rel: [(min(lo for lo, _hi in g), max(hi for _lo, hi in g), g) for g in groups if g]
            for rel, groups in self._branches.items()}
        self._branch_memo: dict[tuple[str, int], dict[int, int]] = {}
        self._removes_by_body: dict[tuple, list[Site]] = {}
        for r in self.removes:
            self._removes_by_body.setdefault(r.body, []).append(r)
        self._writes_by_name: dict[tuple[str, str], list[Site]] = {}
        self._pattern_writes: list[Site] = []
        for w in self.writes:
            if w.pattern is not None:
                self._pattern_writes.append(w)
            else:
                self._writes_by_name.setdefault((w.prefix, w.name), []).append(w)
        self._entity_calls: dict[str, list] = {}
        self._callers_by_effect: dict[str, list] | None = None
        for e in cg.edges:
            if e.kind == "call" and e.src.kind != scg.EFFECT:
                self._entity_calls.setdefault(e.src.name, []).append(e)
        self._transitive_removes: dict[str, frozenset] | None = None
        self._removers_by_var: dict[tuple[str, str], frozenset] | None = None
        self._calls_by_body: dict[tuple, dict[str, list[tuple[str, int]]]] = {}
        self._kept: dict[tuple[str, str], bool] = {}
        self._fits: dict[str, bool] = {}
        self._scratch: dict[tuple[str, str], bool] = {}
        # Every concrete name written somewhere that nothing keeps: the only
        # names a walk can flag. Pattern writes stand for no name of their own.
        self.volatile = frozenset(
            name for (prefix, name) in self._writes_by_name if not self.kept(prefix, name))
        # Every concrete name written anywhere: the pool of `--root`'s kept
        # pass, which walks the reads of kept names too.
        self.written = frozenset(name for (_prefix, name) in self._writes_by_name)
        self._fits_written: dict[str, bool] = {}

    # -- site collection --------------------------------------------------

    def _background(self, rel: str, entity: str, path: tuple[str, ...]) -> bool:
        if _subdir(rel) == "scripted_effects":
            return entity in self.background_effects
        return not _root_context(rel, path)

    def _emit(self, out: list[Site], prefix: str, name: str, rel: str, line: int, entity: str,
              path: tuple[str, ...]) -> None:
        if "$" not in name:
            out.append(Site(prefix, name, rel, line, _body(rel, entity, path),
                            self._background(rel, entity, path)))
            return
        if _subdir(rel) != "scripted_effects":
            return
        resolved = self._resolve(name, entity, 0)
        for (sub, crel, cln, centity, cpath) in resolved:
            out.append(Site(prefix, sub, crel, cln, _body(crel, centity, cpath),
                            self._background(crel, centity, cpath)))
        if not resolved and _PARAM_RE.sub("", name):
            # No caller names it: a pattern over every name it fits.
            literal = _PARAM_RE.split(name)[::2]
            pat = re.compile("^" + "[A-Za-z0-9_]+".join(re.escape(p) for p in literal) + "$")
            out.append(Site(prefix, name, rel, line, _body(rel, entity, path),
                            self._background(rel, entity, path), pat))

    def _resolve(self, template: str, effect: str, depth: int) -> list[tuple]:
        """(name, caller file, caller line, caller entity, caller path) for
        each caller of `effect` that fills `template`'s parameters, forwards
        followed."""
        out: list[tuple] = []
        if depth > 6:
            return out
        for (crel, cln, cpk, _sw, _conds, centity, ckind, cparams) in self.effect_calls.get(effect, []):
            names = _PARAM_RE.findall(template)
            if any(p not in cparams for p in names):
                continue
            sub = _PARAM_RE.sub(lambda m: cparams[m.group(1)], template)
            if "$" not in sub:
                out.append((sub, crel, cln, centity, tuple(cpk)))
            elif ckind == "scripted_effect":
                out.extend(self._resolve(sub, centity, depth + 1))
        return out

    def _scan(self, rel: str, entity: str, node: vga.Node, path: tuple[str, ...]) -> None:
        for child in node.children:
            if child[0] == "scalar":
                _, key, op, value, line = child
                if key in WRITE_KEYS and value:
                    self._emit(self.writes, WRITE_KEYS[key], value, rel, line, entity, path)
                elif key in REMOVE_KEYS and value:
                    self._emit(self.removes, REMOVE_KEYS[key], value, rel, line, entity, path)
            elif child[0] == "block":
                sub = child[1]
                if sub.key in WRITE_KEYS:
                    name = _name_of(sub)
                    if name:
                        self._emit(self.writes, WRITE_KEYS[sub.key], name, rel, sub.line, entity, path)
                if sub.key in DISPLAY_ONLY:
                    continue
                self._scan(rel, entity, sub, path + (sub.key or "",))

    # -- the question -----------------------------------------------------

    def _effect_removes(self, effect: str) -> frozenset:
        """(prefix, name) every removal `effect` makes, through what it calls."""
        if self._transitive_removes is None:
            self._transitive_removes = self._all_removes()
        return self._transitive_removes.get(effect, frozenset())

    def _all_removes(self) -> dict[str, frozenset]:
        """Every effect's removals through its callees, to a fixed point."""
        import script_call_graph as scg

        callees: dict[str, set[str]] = {}
        for e in self.cg.edges:
            if e.kind == "call" and e.src.kind == scg.EFFECT:
                callees.setdefault(e.src.name, set()).add(e.dst.name)
        out: dict[str, set] = {}
        for body, lst in self._removes_by_body.items():
            if body[0] == "effect":
                out.setdefault(body[1], set()).update((r.prefix, r.name) for r in lst)
        changed = True
        while changed:
            changed = False
            for src, dsts in callees.items():
                cur = out.setdefault(src, set())
                before = len(cur)
                for d in dsts:
                    if d in out and d != src:
                        cur |= out[d]
                if len(cur) != before:
                    changed = True
        return {k: frozenset(v) for k, v in out.items()}

    def _removers(self) -> dict[tuple[str, str], frozenset]:
        """{(prefix, name): the effects that remove it, through what they call}."""
        if self._removers_by_var is None:
            if self._transitive_removes is None:
                self._transitive_removes = self._all_removes()
            out: dict[tuple[str, str], set] = {}
            for effect, removed in self._transitive_removes.items():
                for var in removed:
                    out.setdefault(var, set()).add(effect)
            self._removers_by_var = {var: frozenset(names) for var, names in out.items()}
        return self._removers_by_var

    def _calls_of(self, body: tuple) -> dict[str, list[tuple[str, int]]]:
        """{callee: where (file, line) the body calls it}. Asked once per
        write and again per caller, so kept: a scan of the body's edges at
        each question was most of a run (2026-12-18)."""
        hit = self._calls_by_body.get(body)
        if hit is None:
            import script_call_graph as scg

            if body[0] == "effect":
                edges = self.cg.edges_from(scg.Node(scg.EFFECT, body[1]), lambda x: x.kind == "call")
            else:
                rel, entity, top = body
                edges = [x for x in self._entity_calls.get(entity, ())
                         if x.file == rel and (x.path[:1] == (top,) if top else True)]
            hit = self._calls_by_body[body] = {}
            for e in edges:
                hit.setdefault(e.dst.name, []).append((e.file, e.line))
        return hit

    def _exclusive(self, file: str, a: int, b: int) -> bool:
        """Lines `a` and `b` of `file` sit in two branches of which only one
        runs (an `if` and its `else`, two options of one event)."""
        if a == b:
            return False
        mine = self._branch_of(file, a)
        if not mine:
            return False
        theirs = self._branch_of(file, b)
        return any(theirs.get(group, branch) != branch for group, branch in mine.items())

    def _branch_of(self, file: str, line: int) -> dict[int, int]:
        """{group: the branch of it `line` sits in}, for the groups of
        `file`'s exclusive branches that hold the line. Kept per line: the
        same write is asked about against every later removal."""
        key = (file, line)
        hit = self._branch_memo.get(key)
        if hit is None:
            hit = self._branch_memo[key] = {}
            for gi, (first, last, group) in enumerate(self._branch_bounds.get(file, ())):
                if first <= line <= last:
                    branch = next((i for i, (lo, hi) in enumerate(group) if lo <= line <= hi), None)
                    if branch is not None:
                        hit[gi] = branch
        return hit

    def _removed_after(self, w: Site) -> bool:
        """The same body removes the name after the write, on a path the
        write runs on: not in a sibling branch, not in another option. Or the
        write sits in a scripted effect whose every caller removes the name
        after its call."""
        return self._removed_after_at(w.body, w.file, w.line, (w.prefix, w.name), 0)

    def _removed_after_at(self, body: tuple, file: str, line: int, var: tuple[str, str], depth: int) -> bool:
        for r in self._removes_by_body.get(body, []):
            if r.file == file and r.line > line and (r.prefix, r.name) == var \
                    and not self._exclusive(file, line, r.line):
                return True
        # A call later in the same body to an effect that removes it.
        import script_call_graph as scg

        calls = self._calls_of(body)
        for callee in self._removers().get(var, _NO_EFFECTS) & calls.keys():
            for e_file, e_line in calls[callee]:
                if e_file == file and e_line > line and not self._exclusive(file, line, e_line):
                    return True
        # A write in a scripted effect that every caller, each itself a
        # scripted effect, removes after its call: te_pa_org_row_top_one's two
        # figures, which te_pa_org_row_top_terms sets, walks and removes
        # (2026-12-13: a read of one, kept by this callee's write in the
        # audit's eyes, logged 5,766 lines from the organization page's
        # buttons' tooltips).
        if body[0] == "effect" and depth < 3:
            callers = self._callers().get(body[1], ())
            if callers and all(
                    e.src.kind == scg.EFFECT
                    and self._removed_after_at(("effect", e.src.name), e.file, e.line, var, depth + 1)
                    for e in callers):
                return True
        return False

    def _callers(self) -> dict[str, list]:
        """{effect: the call edges into it}."""
        if self._callers_by_effect is None:
            out: dict[str, list] = {}
            for e in self.cg.edges:
                if e.kind == "call":
                    out.setdefault(e.dst.name, []).append(e)
            self._callers_by_effect = out
        return self._callers_by_effect

    def fits_volatile(self, template: str, written: bool = False) -> bool:
        """Does a name with `$PARAM$`s left in it fit a volatile name (with
        `written`, any name written anywhere)?"""
        memo, pool = (self._fits_written, self.written) if written else (self._fits, self.volatile)
        hit = memo.get(template)
        if hit is None:
            hit = memo[template] = _fits_any(template, pool)
        return hit

    def keeper(self, prefix: str, name: str) -> Site | None:
        """The first write (by file and line) that keeps the name set."""
        sites = list(self._writes_by_name.get((prefix, name), []))
        sites += [w for w in self._pattern_writes if w.prefix == prefix and w.pattern.match(name)]
        keeping = [w for w in sites if w.background and not self._removed_after(w)]
        return min(keeping, key=lambda w: (w.file, w.line)) if keeping else None

    def scratch(self, prefix: str, name: str) -> bool:
        """True when every write of the name is removed later in the same body
        (a scratch name, a click-only marker): it cannot be set when a tooltip
        shows, so a guard on it is false in the walk. A flag a click sets and
        leaves is not: once set, the walk enters what it guards every frame."""
        key = (prefix, name)
        hit = self._scratch.get(key)
        if hit is None:
            # The writes of this very name. A `$J$` template no caller fills
            # in (`te_dg_d$J$`) stands for names of its own family; it fits
            # `te_dg_dbg_click` by accident, so it is left out here.
            sites = list(self._writes_by_name.get(key, []))
            hit = bool(sites) and all(self._removed_after(w) for w in sites)
            self._scratch[key] = hit
        return hit

    def kept_names(self) -> frozenset:
        """Every concrete `(prefix, name)` written somewhere that keeps it."""
        return frozenset(key for key in self._writes_by_name if self.kept(*key))

    def kept(self, prefix: str, name: str) -> bool:
        key = (prefix, name)
        if key in self._kept:
            return self._kept[key]
        sites = list(self._writes_by_name.get(key, []))
        sites += [w for w in self._pattern_writes if w.prefix == prefix and w.pattern.match(name)]
        res = any(w.background and not self._removed_after(w) for w in sites)
        self._kept[key] = res
        return res


_NO_EFFECTS: frozenset = frozenset()


def _fits_any(template: str, pool) -> bool:
    """Does a name with `$PARAM$`s left in it fit a name in `pool`? A bare
    `$X$` fits anything."""
    if not _PARAM_RE.sub("", template):
        return True
    literal = _PARAM_RE.split(template)[::2]
    pat = re.compile("^" + "[A-Za-z0-9_]+".join(re.escape(p) for p in literal) + "$")
    return any(pat.match(x) for x in pool)


def _last_line(node: vga.Node) -> int:
    last = node.line
    for c in node.children:
        last = max(last, _last_line(c[1]) if c[0] == "block" else c[-1])
    return last


def _exclusive_groups(tree: vga.Node, rel: str) -> list[list[tuple[int, int]]]:
    """Every set of sibling blocks of which one runs, as (first, last line)
    spans: an `if` / `else_if` / `else` chain, the branches of a `random_list`
    or a `switch`, and an event's options."""
    groups: list[list[tuple[int, int]]] = []

    def visit(node: vga.Node, top: bool) -> None:
        chain: list[tuple[int, int]] = []
        blocks = [c[1] for c in node.children if c[0] == "block"]
        for b in blocks:
            if b.key == "if":
                if len(chain) > 1:
                    groups.append(chain)
                chain = [(b.line, _last_line(b))]
            elif b.key in ("else_if", "else") and chain:
                chain.append((b.line, _last_line(b)))
        if len(chain) > 1:
            groups.append(chain)
        if node.key in ("random_list", "switch"):
            spans = [(b.line, _last_line(b)) for b in blocks]
            if len(spans) > 1:
                groups.append(spans)
        if top and rel.startswith("events/") and node.key and _EVENT_ID_RE.match(node.key):
            spans = [(b.line, _last_line(b)) for b in blocks if b.key == "option"]
            if len(spans) > 1:
                groups.append(spans)
        for b in blocks:
            visit(b, False)

    for c in tree.children:
        if c[0] == "block":
            visit(c[1], True)
    return groups


def _name_of(node: vga.Node) -> str | None:
    for c in node.children:
        if c[0] == "scalar" and c[1] == "name" and c[3]:
            return c[3]
    return None


# ---------------------------------------------------------------------------
# The walk
# ---------------------------------------------------------------------------


@dataclass
class _Read:
    file: str
    line: int
    prefix: str
    name: str
    kind: str
    set_at: tuple[str, int]
    chain: tuple[str, ...]
    via_argument: bool
    kept: bool = False  # other code keeps the name set (the kept pass only)


class _Aliases:
    """The saved scopes a walk has named so far: name -> scope id.

    Each open call records which names it looked up before setting them itself (`reads`: name -> what it found, None
    when unset) and which it set (`writes`). A finished call's walk then holds for any later one that finds the same
    under the names it read, whatever other scopes that caller has saved."""

    __slots__ = ("now", "frames")

    def __init__(self):
        self.now: dict[str, str] = {}
        self.frames: list[tuple[dict, dict]] = [({}, {})]

    def get(self, name: str, default=None):
        found = self.now.get(name)
        reads, writes = self.frames[-1]
        if name not in writes and name not in reads:
            reads[name] = found
        return default if found is None else found

    def __setitem__(self, name: str, sid: str) -> None:
        self.now[name] = sid
        self.frames[-1][1][name] = sid

    def open(self) -> None:
        self.frames.append(({}, {}))

    def close(self) -> tuple[dict, dict]:
        """End the innermost call. Returns its (reads, writes); `replay` hands them to the caller."""
        return self.frames.pop()

    def replay(self, reads: dict, writes: dict) -> None:
        """Do to the open call what a finished one did: its lookups are the caller's too, and so are its scopes."""
        mine, set_here = self.frames[-1]
        for name, found in reads.items():
            if name not in set_here and name not in mine:
                mine[name] = found
        self.now.update(writes)
        set_here.update(writes)


class _Walks:
    """The finished walks of one call (same definition, arguments and scope), told apart by the saved scopes each
    looked up: {names read: {what they held: walk}}. A call has few distinct sets of names, so a lookup is short."""

    __slots__ = ("by_names",)

    def __init__(self):
        self.by_names: dict[tuple, dict[tuple, tuple]] = {}

    def find(self, aliases: _Aliases):
        for names, walks in self.by_names.items():
            hit = walks.get(tuple(map(aliases.now.get, names)))
            if hit is not None:
                return hit
        return None

    def add(self, reads: dict, walk: tuple) -> None:
        names = tuple(sorted(reads))
        self.by_names.setdefault(names, {})[tuple(reads[n] for n in names)] = walk


class Walker:
    """One root's ordered walk. `include_kept` walks the names other code
    keeps set as if nothing kept them, marking their reads `kept`: `--root`'s
    second pass, to explain a log line the audit leaves out (#2394). `extra`
    does the same for the `(prefix, name)`s it holds alone: `--base`'s pass
    over the kept names a branch adds (#2404)."""

    def __init__(self, mod: Mod, keepers: Keepers, links: set[str], cache: dict | None = None,
                 include_kept: bool = False, extra: frozenset = frozenset()):
        self.mod = mod
        self.cache = {} if cache is None else cache
        self.keepers = keepers
        self.links = links
        self.reads: list[_Read] = []
        self.include_kept = include_kept
        self.extra = extra
        self._extra_names = frozenset(name for (_prefix, name) in extra)
        self._extra_fits: dict[str, bool] = {}
        self.pool = keepers.written if include_kept else keepers.volatile | self._extra_names

    def _walks_kept(self, prefix: str, name: str) -> bool:
        """This pass walks the name even though other code keeps it set."""
        return self.include_kept or (prefix, name) in self.extra

    def _left_out(self, prefix: str, name: str) -> bool:
        """Other code keeps the name set, and this pass leaves such names out."""
        return not self._walks_kept(prefix, name) and self.keepers.kept(prefix, name)

    def _fits_pool(self, template: str) -> bool:
        """Does a name with `$PARAM$`s left in it fit a name this pass walks?"""
        if self.keepers.fits_volatile(template, self.include_kept):
            return True
        if not self._extra_names:
            return False
        hit = self._extra_fits.get(template)
        if hit is None:
            hit = self._extra_fits[template] = _fits_any(template, self._extra_names)
        return hit

    # -- helpers ----------------------------------------------------------

    @staticmethod
    def _sub(token, params):
        """(substituted token, origin of the argument that brought a variable
        read in, or None)."""
        if token is None or "$" not in token or not params:
            return token, None
        origin = None

        def rep(m):
            nonlocal origin
            p = params.get(m.group(1))
            if p is None:
                return m.group(0)
            if origin is None and ("var:" in p[0]):
                origin = (p[1], p[2])
            return p[0]

        return _PARAM_RE.sub(rep, token), origin

    def _chain_reads(self, token: str, scopes: tuple[str, ...], aliases: dict) -> list[tuple[str, str, str]]:
        """(prefix, name, scope id) of each variable `token` reads."""
        if not token or ":" not in token:
            return []
        out = []
        cur = scopes[-1]
        idx = len(scopes) - 1
        for seg in token.split("."):
            m = _SEG_VAR_RE.match(seg)
            low = seg.lower()
            if m:
                prefix = m.group(1).lower()
                out.append((prefix, m.group(2), GLOBAL_SCOPE if prefix == "global_var" else cur))
                cur = cur + "/" + seg
            elif low == "root":
                cur = scopes[0]
            elif low == "prev":
                idx -= 1
                cur = scopes[idx] if idx >= 0 else "?prev"
            elif low == "this":
                pass
            elif low.startswith("scope:"):
                cur = aliases.get(seg[6:], "scope:" + seg[6:])
            elif ":" in seg:
                cur = seg  # c:FRA, s:STATE_X, local_var:x, ...: another object
            else:
                cur = cur + "/" + seg
        return out

    def _scope_of(self, key: str, scopes: tuple[str, ...], aliases: dict) -> str:
        cur = scopes[-1]
        idx = len(scopes) - 1
        for seg in key.split("."):
            low = seg.lower()
            if low == "root":
                cur = scopes[0]
            elif low == "prev":
                idx -= 1
                cur = scopes[idx] if idx >= 0 else "?prev"
            elif low == "this":
                pass
            elif low.startswith("scope:"):
                cur = aliases.get(seg[6:], "scope:" + seg[6:])
            elif ":" in seg:
                cur = cur + "/" + seg if low.startswith(("var:", "global_var:")) else seg
            else:
                for p in vga.ITERATOR_PREFIXES:
                    if low.startswith(p):
                        seg = "*" + seg[len(p):]
                        break
                cur = cur + "/" + seg
        return cur

    def _read(self, token, origin, line, file, kind, st) -> None:
        for prefix, name, sid in self._chain_reads(token, st["scopes"], st["aliases"]):
            if "$" in name or self._left_out(prefix, name):
                continue  # other code keeps it set: never flagged
            rfile, rline = origin if origin else (file, line)
            kind = st.get("read_kind") or kind
            r = _Read(rfile, rline, prefix, name, kind, None, st["chain"], origin is not None,
                      self._walks_kept(prefix, name) and self.keepers.kept(prefix, name))
            self._check(r, (sid, prefix, name), st)

    def _check(self, r: _Read, key: tuple, st) -> None:
        """A read flags when this frame wrote the name earlier; otherwise it is
        handed to the caller's frame, which checks it against what it wrote
        before the call. A read behind a guard on its own name is safe."""
        if (key[1], key[2]) in st["guarded"]:
            return
        at = st["sets"].get(key)
        if at is not None:
            r.set_at = at
            self.reads.append(r)
        elif key not in st["removed"] and st["ext"] is not None:
            st["ext"].append((key, r))

    @staticmethod
    def _fork(st) -> dict:
        """A copy of the walk state for a block of its own: guards found inside
        it do not reach past it."""
        new = dict(st)
        new["guarded"] = set(st["guarded"])
        return new

    def _guard(self, key: str, value: str | None, st) -> bool:
        """`has_variable = V` / `exists = var:V`: True when the guard is false
        in the walk (V is a scratch name, or a scope the walk never made).
        Otherwise V may be set, and a read of V behind the guard is safe:
        V joins `st["guarded"]` for the rest of the block."""
        if not value:
            return False
        if key == "exists" and value.startswith("scope:") and "." not in value:
            return st["aliases"].get(value[6:]) == UNSET
        if key in GUARD_KEYS:
            var = (GUARD_KEYS[key], value)
        elif key == "exists":
            reads = self._chain_reads(value, st["scopes"], st["aliases"])
            if not reads:
                return False
            var = (reads[-1][0], reads[-1][1])
        else:
            return False
        if "$" in var[1]:
            return False
        if self.keepers.scratch(*var):
            return True
        if not st.get("no_guard"):
            st["guarded"].add(var)
        return False

    def _call(self, d: Def, params: dict, st, line: int, file: str, ctx: str):
        if d.name in st["stack"] or len(st["stack"]) >= MAX_DEPTH:
            return None
        rkey = ("relevant", d.kind, d.name, ctx, tuple(sorted((k, v[0]) for k, v in params.items())))
        relevant = self.cache.get(rkey)
        reads, writes, guards = self.mod.summary(d)
        if relevant is None:
            relevant = self.cache[rkey] = self._relevant(
                reads, writes, guards if ctx != "effect" else (), params)
        if not relevant:
            return None  # it can neither read, write nor test a name nothing keeps
        # The call is walked once for its arguments, scope and the saved scopes
        # it looks up, from an empty frame, across roots (a refresh many
        # options call is walked once). What it reads but did not write itself
        # is checked here against what the caller wrote before the call.
        aliases = st["aliases"]
        key = (d.kind, d.name, ctx, tuple(sorted(params.items())), st["scopes"],
               st.get("read_kind"), bool(st.get("creating")), bool(st.get("no_guard")))
        walks = self.cache.get(key)
        if walks is None:
            walks = self.cache[key] = _Walks()
        hit = walks.find(aliases)
        base_chain = st["chain"]
        if hit is None:
            n_reads = len(self.reads)
            aliases.open()
            sub = self._fork(st)
            sub.update(params=params, stack=st["stack"] + (d.name,), chain=(d.name,), file=d.file,
                       sets={}, removed=set(), ext=[], guarded=set())
            if d.kind == "value":
                sub["read_kind"] = "value"
            if ctx == "effect":
                self.effect_body(d.node.children, sub)
                result = None
            else:
                result = self.trigger_and(d.node.children, sub)
            looked_up, saved = aliases.close()
            inner = self.reads[n_reads:]
            del self.reads[n_reads:]
            # A scripted trigger's own guards hold for the caller's block too.
            guards = frozenset(sub["guarded"]) if ctx != "effect" else frozenset()
            hit = (inner, sub["ext"], sub["sets"], sub["removed"], looked_up, saved, result, guards)
            walks.add(looked_up, hit)
        inner, ext, added, removed, looked_up, saved, result, guards = hit
        # A read inside a script value is reported where the value is named:
        # the one place a guard or a review can go (the value's own lines are
        # shared, and often generated).
        at = (file, line) if d.kind == "value" and st.get("read_kind") != "value" else None
        for r in inner:
            if (r.prefix, r.name) in st["guarded"]:
                continue  # the caller's guard on the name covers the call
            self.reads.append(_Read(*(at or (r.file, r.line)), r.prefix, r.name, r.kind, r.set_at,
                                    base_chain + r.chain, r.via_argument, r.kept))
        for k, r in ext:
            self._check(_Read(*(at or (r.file, r.line)), r.prefix, r.name, r.kind, None,
                              base_chain + r.chain, r.via_argument, r.kept), k, st)
        if added or removed:
            new = {k: v for k, v in st["sets"].items() if k not in removed}
            for k, v in added.items():
                new.setdefault(k, v)
            st["sets"] = new
            st["removed"] = (st["removed"] - set(added)) | removed
        aliases.replay(looked_up, saved)
        if guards and not st.get("no_guard"):
            st["guarded"] |= guards
        return result

    def _relevant(self, reads, writes, guards, params, seen: frozenset = frozenset()) -> bool:
        """Could a call with these static names matter? It does if it may read
        a name some walk could have written (`Keepers.volatile`: a name
        written somewhere that nothing keeps; in the kept pass, any name
        written), or write or test one. A script
        value read is followed into its own reads once: `seen` holds the values
        already followed, since a value may read a variable of its own name
        (the AI probe's `te_aip_id`), which would otherwise recurse forever."""
        pool = self.pool
        vals = {k: v[0] for k, v in params.items()}
        for n in list(reads) + list(writes) + list(guards):
            if n == "$":
                return True  # a call through a parameterised name: anything
            if "$" in n:
                n = _PARAM_RE.sub(lambda m: vals.get(m.group(1), m.group(0)), n)
            if "$" in n:
                if self._fits_pool(n):
                    return True
                continue
            if ":" in n or "." in n:
                # An argument as passed (`global_var:x`, `scope:y.var:z`).
                if any(m.group(1) in pool for m in re.finditer(r"var:([A-Za-z0-9_\-]+)", n)):
                    return True
                continue
            if n in pool:
                return True
            d = self.mod.defs["value"].get(n)
            if d is not None and n not in seen and self._relevant(*self.mod.summary(d), {}, seen | {n}):
                return True
        return False

    def _params_of(self, node: vga.Node, st) -> dict:
        out = {}
        for c in node.children:
            if c[0] == "scalar" and c[3] is not None:
                val = c[3]
                m = re.fullmatch(r"\$(\w+)\$", val)
                if m and m.group(1) in st["params"]:
                    out[c[1]] = st["params"][m.group(1)]  # forwarded: keep the first origin
                else:
                    v, _o = self._sub(val, st["params"])
                    # Where it was passed only matters for a variable read (`_sub`'s origin). Left out otherwise, so
                    # calls that pass the same values share one walk wherever they stand.
                    out[c[1]] = (v, st["file"], c[4]) if v is not None and "var:" in v else (v, None, None)
        return out

    def _value_names(self, value, line, st) -> None:
        """A scalar's value that names a script value: walk it for reads."""
        d = self.mod.defs["value"].get(value) if value else None
        if d is not None:
            self._call(d, {}, st, line, st["file"], "trigger")

    # -- effects ----------------------------------------------------------

    def effect_body(self, children, st, skip=frozenset()) -> None:
        chain_base = None
        chain_out: list[dict] = []

        def close_chain():
            nonlocal chain_base, chain_out
            if chain_base is not None:
                merged = dict(chain_base)
                for o in chain_out:
                    merged.update(o)
                st["sets"] = merged
            chain_base, chain_out = None, []

        for child in children:
            if child[0] == "block":
                node = child[1]
                key, _o = self._sub(node.key, st["params"])
                if key in skip:
                    continue
                if key in CHAIN_KEYS:
                    if key == "if" or chain_base is None:
                        close_chain()
                        chain_base = dict(st["sets"])
                    branch = self._fork(st)
                    branch["sets"] = dict(chain_base)
                    self.block_with_limit(node.children, branch)
                    chain_out.append(branch["sets"])
                    if key == "else":
                        close_chain()
                    continue
                close_chain()
                if key == "limit":
                    if self.trigger_and(node.children, st) is False:
                        return
                    continue
                self.effect_block(node, key, st)
            else:
                close_chain()
                if child[0] == "scalar":
                    self.effect_scalar(child, st)
        close_chain()

    def block_with_limit(self, children, st) -> None:
        """A block whose `limit` gates the rest (an `if`, an iterator)."""
        self.effect_body(children, st)

    def effect_scalar(self, child, st) -> None:
        _, rkey, op, rvalue, line = child
        key, korigin = self._sub(rkey, st["params"])
        value, vorigin = self._sub(rvalue, st["params"])
        file = st["file"]
        scope = st["scopes"][-1]
        if key in WRITE_KEYS and value:
            prefix = WRITE_KEYS[key]
            if self._left_out(prefix, value):
                return  # other code keeps it set: no read of it is flagged
            st["sets"].setdefault((GLOBAL_SCOPE if prefix == "global_var" else scope, prefix, value),
                                  (file, line))
            return
        if key in REMOVE_KEYS and value:
            prefix = REMOVE_KEYS[key]
            k = (GLOBAL_SCOPE if prefix == "global_var" else scope, prefix, value)
            st["sets"].pop(k, None)
            st["removed"].add(k)
            return
        if key in SAVE_SCOPE_KEYS and value:
            st["aliases"][value] = UNSET if st.get("creating") else scope
            return
        d = self.mod.defs["effect"].get(key)
        if d is not None:
            if value != "no":
                self._call(d, {}, st, line, file, "effect")
            return
        if key in NAME_KEYS:
            return
        if op != "?=":
            self._read(key, korigin, line, file, "value", st)
        self._read(value, vorigin, line, file, "switch trigger" if key == "trigger" else "value", st)
        self._value_names(value, line, st)

    def effect_block(self, node: vga.Node, key: str, st) -> None:
        file = st["file"]
        if key in DISPLAY_ONLY:
            return
        if key in WRITE_KEYS:
            # The value is read first, then the name written.
            self.effect_body([c for c in node.children if not (c[0] == "scalar" and c[1] == "name")], st)
            name = _name_of(node)
            name, _o = self._sub(name, st["params"])
            if name and not self._left_out(WRITE_KEYS[key], name):
                prefix = WRITE_KEYS[key]
                sid = GLOBAL_SCOPE if prefix == "global_var" else st["scopes"][-1]
                st["sets"].setdefault((sid, prefix, name), (file, node.line))
            return
        d = self.mod.defs["effect"].get(key)
        if d is not None:
            self._call(d, self._params_of(node, st), st, node.line, file, "effect")
            return
        if key in ("switch", "random_list"):
            base = dict(st["sets"])
            outs = []
            for c in node.children:
                if c[0] == "scalar":
                    self.effect_scalar(c, st)
                    base = dict(st["sets"])
                elif c[0] == "block":
                    branch = self._fork(st)
                    branch["sets"] = dict(base)
                    self.effect_body(c[1].children, branch)
                    outs.append(branch["sets"])
            for o in outs:
                st["sets"].update(o)
            return
        if node.op != "?=":
            self._read(node.key, None, node.line, file, "scope", st)
        if key in CREATE_KEYS:
            inner = self._fork(st)
            inner["creating"] = True
            inner["scopes"] = st["scopes"] + ("<created>",)
            self.effect_body(node.children, inner)
            st["sets"], st["removed"] = inner["sets"], inner["removed"]
            return
        if vga._is_scope_change(key, self.links):
            sid = self._scope_of(key, st["scopes"], st["aliases"])
            if sid == UNSET:
                return  # a scope the walk never made: nothing runs in it
            inner = self._fork(st)
            inner["scopes"] = st["scopes"] + (sid,)
            self.effect_body(node.children, inner)
            st["sets"], st["removed"] = inner["sets"], inner["removed"]
            return
        # Any other block (`hidden_effect`, `custom_tooltip`, `while`, a value
        # block): a guard in its own `limit` does not reach past it.
        inner = self._fork(st)
        self.effect_body(node.children, inner)
        st["sets"], st["removed"] = inner["sets"], inner["removed"]

    # -- triggers ---------------------------------------------------------

    def _negated_guards(self, child, st) -> set:
        """The variables a `NOT = { has_variable = x }` (or a `NOR` of such
        guards) tests; empty for any other child."""
        if child[0] != "block" or (child[1].key or "").upper() not in ("NOT", "NOR"):
            return set()
        out = set()
        for c in child[1].children:
            if c[0] != "scalar" or c[2] != "=" or not c[3]:
                return set()
            key, value = c[1], self._sub(c[3], st["params"])[0]
            if key in GUARD_KEYS and "$" not in value:
                out.add((GUARD_KEYS[key], value))
            elif key == "exists":
                reads = self._chain_reads(value, st["scopes"], st["aliases"])
                if not reads:
                    return set()
                out.add((reads[-1][0], reads[-1][1]))
            else:
                return set()
        return out

    def trigger_and(self, children, st, stop=True):
        """Walk a trigger block's children in order. False when the walk knows
        the block is false (a guard on a scratch name), else None.
        `stop`: an AND stops at its first false child."""
        for child in children:
            r = self.trigger_child(child, st)
            if r is False and stop:
                return False
        return None

    def trigger_child(self, child, st):
        file = st["file"]
        if child[0] == "scalar":
            _, rkey, op, rvalue, line = child
            key, korigin = self._sub(rkey, st["params"])
            value, vorigin = self._sub(rvalue, st["params"])
            if op == "=" and self._guard(key, value, st):
                return False
            if op == "=" and st["scopes"][-1] == ROOT_SCOPE and (
                    (key == "is_ai" and value == "yes") or (key == "is_player" and value == "no")):
                return False  # only a player sees a tooltip: an AI-only branch is not walked
            if key in GUARD_KEYS or key == "exists":
                return None
            d = self.mod.defs["trigger"].get(key)
            if d is not None:
                r = self._call(d, {}, st, line, file, "trigger")
                return r if value != "no" else None
            if key in NAME_KEYS:
                return None
            if op != "?=":
                self._read(key, korigin, line, file, "limit", st)
            self._read(value, vorigin, line, file, "limit", st)
            # A script value on either side of the comparison is evaluated
            # (`x_val > 0`: the left, #2394's sibling).
            self._value_names(key, line, st)
            self._value_names(value, line, st)
            return None
        if child[0] != "block":
            return None
        node = child[1]
        key, _o = self._sub(node.key, st["params"])
        if key in DISPLAY_ONLY:
            return None
        upper = (key or "").upper()
        if upper in ("AND", "LIMIT") or key is None:
            return self.trigger_and(node.children, st)
        if upper == "OR":
            # An OR stops at its first true child, so after
            # `NOT = { has_variable = x }` its later children run only when x
            # is set: they may read it (`nd_taboo_effective_ceiling_value`).
            orst = self._fork(st)
            results = []
            for c in node.children:
                results.append(self.trigger_child(c, self._fork(orst)))
                orst["guarded"] |= self._negated_guards(c, orst)
            return False if results and all(r is False for r in results) else None
        if upper in ("NOT", "NOR", "NAND"):
            # A multi-child NOT reads every child: a guard there guards nothing.
            inner = self._fork(st)
            inner["no_guard"] = True
            self.trigger_and(node.children, inner, stop=False)
            return None
        if key in ("trigger_if", "trigger_else_if", "if", "else_if"):
            st = self._fork(st)
            rest = []
            for c in node.children:
                if c[0] == "block" and c[1].key == "limit":
                    if self.trigger_and(c[1].children, st) is False:
                        return None
                else:
                    rest.append(c)
            return self.trigger_and(rest, st)
        d = self.mod.defs["trigger"].get(key)
        if d is not None:
            return self._call(d, self._params_of(node, st), st, node.line, file, "trigger")
        if node.op != "?=":
            self._read(node.key, None, node.line, file, "limit", st)
        if vga._is_scope_change(key, self.links):
            iterator = (key or "").startswith(vga.ITERATOR_PREFIXES)
            # A guard behind a link (`root = { has_variable = x }`) guards
            # the enclosing block's reads (`root.var:x`); one in an iterator
            # tested other objects.
            inner = self._fork(st) if iterator else dict(st)
            inner["scopes"] = st["scopes"] + (self._scope_of(key, st["scopes"], st["aliases"]),)
            r = self.trigger_and(node.children, inner)
            return None if iterator else r
        self.trigger_and(node.children, self._fork(st), stop=False)
        return None

    # -- entry ------------------------------------------------------------

    def can_flag(self, root: Root) -> bool:
        """False when nothing the root reaches writes a name nothing keeps:
        no read in its walk can follow a write, so it needs no walk."""
        node = vga.Node(None, None, root.line)
        node.children = list(root.node.children) + (list(root.after.children) if root.after else [])
        _r, writes, _g = self.mod.summary(Def("root", f"{root.file}:{root.line}", root.file, node))
        pool = self.pool
        for n in writes:
            if n == "$" or ("$" in n and self._fits_pool(n)) or n in pool:
                return True
        return False

    def walk(self, root: Root) -> None:
        st = {
            "sets": {}, "scopes": (ROOT_SCOPE,), "aliases": _Aliases(), "params": {},
            "stack": (), "chain": (), "file": root.file, "removed": set(), "ext": None,
            "guarded": set(),
        }
        children = list(root.node.children)
        if root.after is not None:
            children += root.after.children
        self.effect_body(children, st, root.skip)


# ---------------------------------------------------------------------------
# The audit
# ---------------------------------------------------------------------------


def read_tags(mod_path: str, check: str = CHECK) -> dict[tuple[str, int], dict]:
    """{(file, line): {date, tag, rationale}} for every `(tooltip_walk)` tag
    (or every tag of another `check`)."""
    tags: dict[tuple[str, int], dict] = {}
    for path, rel in _files(mod_path):
        try:
            with open(path, encoding="utf-8-sig", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        if check not in text:
            continue
        for lineno, raw in enumerate(text.splitlines(), 1):
            tag = parse_reviewed(raw, (check,))
            if tag:
                tags[(rel, lineno)] = tag
    return tags


def _root_label(r: Root) -> str:
    return {"sgui": "scripted GUI", "button": "button", "decision": "decision"}.get(r.kind, "") + (
        " " if r.kind != "option" else "") + f"`{r.label}`"


def _walk_roots(mod: Mod, keepers: Keepers, links: set[str], roots: list[Root],
                include_kept: bool, extra: frozenset = frozenset()) -> list[Flag]:
    """Walk each root; one Flag a read, listing every root that reaches it."""
    cache: dict = {}
    by_read: dict[tuple[str, int, str, str], Flag] = {}
    for root in roots:
        w = Walker(mod, keepers, links, cache, include_kept, extra)
        if not w.can_flag(root):
            continue
        w.walk(root)
        seen: set = set()
        for r in w.reads:
            key = (r.file, r.line, r.prefix, r.name)
            if key in seen:
                continue
            seen.add(key)
            f = by_read.get(key)
            if f is None:
                f = by_read[key] = Flag(r.file, r.line, f"{r.prefix}:{r.name}", r.kind,
                                        f"{r.set_at[0]}:{r.set_at[1]}", chain=list(r.chain),
                                        via_argument=r.via_argument)
            f.roots.append(_root_label(root))
    return sorted(by_read.values(), key=lambda f: (f.file, f.line, f.variable))


def audit(mod_state=None, mod_path: str | None = None, only_root: str | None = None) -> AuditResult:
    """`mod_state` is unused (pure file scan) but kept for the
    POST_LOAD_AUDITS `regenerate(mod_state)` contract. `only_root` walks the
    roots whose label starts with it (an sgui, an event id, a decision), and
    walks them a second time with kept names in (`result.kept`)."""
    if mod_path is None:
        from path_constants import mod_path as _default
        mod_path = _default
    mod = Mod(mod_path)
    keepers = Keepers(mod)
    links = vga.load_scope_links(mod_path, objects_only=True)
    result = AuditResult()
    roots = [r for r in mod.roots
             if not only_root or r.label == only_root or r.label.startswith(only_root + " ")]
    result.roots = len(roots)
    result.flags = _walk_roots(mod, keepers, links, roots, include_kept=False)
    if only_root:
        # Why a walked read logged although nothing here flags it: a name
        # other code keeps set is unset wherever that code has not yet run
        # (a save from before the name existed: #2394). Too many to flag
        # (about 3,600 reads on 2026-12-04), so listed for one root only.
        flagged = {(f.file, f.line, f.variable) for f in result.flags}
        for f in _walk_roots(mod, keepers, links, roots, include_kept=True):
            prefix, name = f.variable.split(":", 1)
            if (f.file, f.line, f.variable) in flagged or not keepers.kept(prefix, name):
                continue
            site = keepers.keeper(prefix, name)
            f.kept_by = f"{site.file}:{site.line}" if site else "?"
            result.kept.append(f)

    tags = read_tags(mod_path)
    used: set = set()
    for f in result.flags:
        f.exemption = tags.get((f.file, f.line))
        if f.exemption:
            used.add((f.file, f.line))
    if not only_root:
        result.stale = [StaleTag(file, line, CHECK) for (file, line) in sorted(tags) if (file, line) not in used]
    return result


# ---------------------------------------------------------------------------
# The kept names a branch adds (`--base`, #2404)
# ---------------------------------------------------------------------------


class NoBase(Exception):
    """`--base` names nothing this checkout shares history with."""


def _git(mod_path: str, *argv: str) -> bytes | None:
    """A git command's output, or None when it fails."""
    try:
        proc = subprocess.run(["git", *argv], cwd=mod_path, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError:
        return None
    return proc.stdout if proc.returncode == 0 else None


def _walk_order(rel: str) -> tuple:
    """Sorts paths as `_files` yields them: a directory's files, then its
    subdirectories, each by name."""
    parts = rel.split("/")
    return tuple((1, d) for d in parts[:-1]) + ((0, parts[-1]),)


def base_files(mod_path: str, base: str, tmp: str) -> tuple[str, list[tuple[str, str]] | None]:
    """(the merge base with `base`, the audited files as that commit had
    them). The files are `_files`'s `(path, rel)` pairs: a file the working
    tree has not changed keeps its own path, so its parse is shared; a changed
    or deleted one is written under `tmp`; one the tree adds (untracked
    included) is left out. None in place of the list when no audited file
    differs. Raises NoBase when there is no merge base."""
    out = _git(mod_path, "merge-base", "HEAD", base)
    merge_base = (out or b"").decode().strip()
    if not merge_base:
        raise NoBase(f"no merge base with {base}: fetch it (`git fetch origin main`) or pass --base <ref>")
    status: dict[str, str] = {}
    diff = _git(mod_path, "diff", "--name-status", "--no-renames", "-z", merge_base, "--", *AUDIT_DIRS)
    if diff is None:
        raise NoBase(f"git could not compare the working tree with {merge_base}")
    fields = diff.decode("utf-8", "replace").split("\0")
    for letter, rel in zip(fields[0::2], fields[1::2]):
        status[rel] = letter
    untracked = _git(mod_path, "ls-files", "--others", "--exclude-standard", "-z", "--", *AUDIT_DIRS) or b""
    for rel in untracked.decode("utf-8", "replace").split("\0"):
        if rel:
            status[rel] = "A"
    status = {rel: letter for rel, letter in status.items() if rel.endswith(".txt")}
    if not status:
        return merge_base, None
    files = {rel: path for path, rel in _files(mod_path) if status.get(rel) != "A"}
    for rel, letter in status.items():
        if letter == "A":
            continue
        blob = _git(mod_path, "show", f"{merge_base}:{rel}")
        if blob is None:
            raise NoBase(f"git could not read {rel} at {merge_base}")
        path = os.path.join(tmp, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(blob)
        files[rel] = path
    return merge_base, [(files[rel], rel) for rel in sorted(files, key=_walk_order)]


def audit_new(mod_path: str | None = None, base: str = "origin/main") -> AuditResult:
    """Reads of a kept name the working tree adds since its merge base with
    `base`, each after a write of the name in a body a tooltip walks (#2404).

    `audit` leaves a kept name out, since the code that keeps it has run by
    the time a tooltip shows. That fails for a save made before the name
    existed: it holds no such variable until the keeping code next runs, and
    until then the walk logs at every such read (#2394: 44 lines in three
    minutes). Flagging every kept name is too many (about 3,600 reads); the
    names a change adds are few and are the only ones a save can lack. A name
    is new when the tree keeps it and the base does not: the base never wrote
    it, or wrote it only where nothing kept it. The guards are `audit`'s: a
    `has_variable` on the name around the read, or `?=`.

    Suppress on the read line (for a `$PARAM$` argument, the line of the call
    that passes it) with `# REVIEWED YYYY-MM-DD (tooltip_walk_new): why`,
    where the root cannot show before the keeper has run. After the merge the
    name is in the base and is no longer checked, so such a tag is never
    stale; it can stay as the note of why the read is unguarded."""
    if mod_path is None:
        from path_constants import mod_path as _default
        mod_path = _default
    result = AuditResult()
    with tempfile.TemporaryDirectory(prefix="tooltip_walk_base_") as tmp:
        result.base, files = base_files(mod_path, base, tmp)
        if files is None:
            return result
        try:
            base_keepers = Keepers(Mod(mod_path, files))
        finally:
            for path, _rel in files:
                if path.startswith(tmp):
                    _PARSE_CACHE.pop(path, None)
                    _CALL_SCAN_CACHE.pop(path, None)
    mod = Mod(mod_path)
    keepers = Keepers(mod)
    new = frozenset(key for key in keepers.kept_names() if not base_keepers.kept(*key))
    result.new_names = sorted(f"{prefix}:{name}" for prefix, name in new)
    result.roots = len(mod.roots)
    if not new:
        return result
    links = vga.load_scope_links(mod_path, objects_only=True)
    tags = read_tags(mod_path, NEW_CHECK)
    for f in _walk_roots(mod, keepers, links, mod.roots, include_kept=False, extra=new):
        prefix, name = f.variable.split(":", 1)
        if (prefix, name) not in new:
            continue  # a name nothing keeps: `audit`'s own flag
        site = keepers.keeper(prefix, name)
        f.kept_by = f"{site.file}:{site.line}" if site else "?"
        f.exemption = tags.get((f.file, f.line))
        result.flags.append(f)
    return result


def render_new(result: AuditResult) -> str:
    """`--base`'s text."""
    if not result.new_names:
        return f"no new kept variable since {result.base}: nothing to check"
    head = (f"{len(result.new_names)} kept variable name(s) new since {result.base}; "
            f"{len(result.flags)} read(s) after a write in a body a tooltip walks, "
            f"{len(result.unreviewed)} unreviewed")
    if not result.flags:
        return head
    lines = [head, ""]
    lines += [f"{f.file}:{f.line} [{'reviewed' if f.exemption else 'UNREVIEWED'}] [kept by {f.kept_by}] {describe(f)}"
              for f in result.flags]
    if result.unreviewed:
        lines += [
            "",
            "A save from before this change holds no such variable until the code that keeps it",
            "(the write after `kept by`) next runs, so the tooltip logs at each read until then.",
            "Guard the read with `has_variable = <name>`, or compare with `?=`. Where the body cannot",
            "show before the keeper has run, say why on the read line (for a `$PARAM$` argument, the",
            "line of the call that passes it):",
            f"    # REVIEWED YYYY-MM-DD ({NEW_CHECK}): why",
        ]
    return "\n".join(lines)


def describe(f: Flag) -> str:
    roots = ", ".join(f.roots[:3]) + (f" and {len(f.roots) - 3} more" if len(f.roots) > 3 else "")
    chain = (" through " + " → ".join(f"`{c}`" for c in f.chain)) if f.chain else ""
    arg = " (passed as an argument)" if f.via_argument else ""
    return (f"`{f.variable}` read as a {f.kind}{arg}, written at `{f.set_at}` earlier in the walk of "
            f"{roots}{chain}")


def flag_dict(f: Flag) -> dict:
    return {"file": f.file, "line": f.line, "variable": f.variable, "kind": f.kind, "set_at": f.set_at,
            "roots": f.roots, "chain": f.chain, "via_argument": f.via_argument, "reviewed": f.exemption}


def render_report(result: AuditResult) -> str:
    unrev = result.unreviewed
    exemp = result.exemptions
    out = [
        "# Tooltip walk variable audit report",
        "",
        "Auto-generated by `tooltip_walk_variable_audit.py` on every `POST /reload`",
        "of the mod state server. Do not hand-edit.",
        "",
        "Flagged: a read of a variable that an earlier `set_variable` in the same",
        "effect body wrote, in a body a tooltip walks (a scripted GUI's or a",
        "button's `effect`, an event option, a decision's `when_taken`). The walk",
        "writes nothing, so the read finds the variable unset and logs every frame",
        "the tooltip shows (#918). Variables some code outside a tooltip keeps set",
        "are left out.",
        "",
        "Fix: compare the values directly, read a variable that persists, guard the",
        "read with `has_variable`, or put the body behind a click-only marker",
        "(`docs/guides/scripting_best_practices.md` § \"An Option's Tooltip Walks",
        "Its Effects\"). Where the read is provably safe, say why on the read line",
        "(for a `$PARAM$` argument, the line of the call that passes it):",
        f"`# REVIEWED YYYY-MM-DD ({CHECK}): why`",
        "",
        "## Unreviewed flags",
        "",
    ]
    if not unrev:
        out += ["_None._", ""]
    else:
        by_file: dict[str, list[Flag]] = {}
        for f in unrev:
            by_file.setdefault(f.file, []).append(f)
        for fname in sorted(by_file):
            out += [f"### `{fname}`", ""]
            out += [f"- line {f.line}: {describe(f)}" for f in by_file[fname]]
            out.append("")
    if result.stale:
        out += ["## Stale tags", "", "Tags on a line with no flag; remove them.", ""]
        out += [f"- `{t.file}:{t.line}` ({CHECK})" for t in result.stale]
        out.append("")
    out += ["## Reviewed exemptions", ""]
    if not exemp:
        out += ["_None._", ""]
    else:
        # No line numbers: an edit above the read would churn the report.
        out += [f"- `{f.file}` — `{f.variable}` — **{f.exemption['date']}**: {f.exemption['rationale']}"
                for f in exemp]
        out.append("")
    out += [
        "## Coverage",
        "",
        f"- total flags: {len(result.flags)}",
        f"- unreviewed: {len(unrev)}",
        f"- exempted: {len(exemp)}",
        f"- stale tags: {len(result.stale)}",
        "",
    ]
    return "\n".join(out) + "\n"


def regenerate(mod_state=None) -> dict:
    """POST_LOAD_AUDITS hook: run the audit and write the report."""
    from path_constants import mod_path
    result = audit(mod_state, mod_path=mod_path)
    out_path = os.path.join(mod_path, REPORT)
    write_text(out_path, render_report(result))
    return {
        # Flags without a tag, plus tags on a line with no flag.
        "unreviewed": len(result.failing),
        "total_flags": len(result.flags),
        "exempted": len(result.exemptions),
        "stale_tags": len(result.stale),
        "roots": result.roots,
        "path": out_path,
    }


def main(argv: list[str] | None = None, mod_path: str | None = None) -> int:
    """Print the report, or with `--root` one root's flags; `--strict` (CI)
    exits 1 if any flag lacks its check-tagged `# REVIEWED` comment, or any
    such tag sits on a line with no flag. `--base <ref>` runs the other
    check instead (`audit_new`): the reads of kept names new since `<ref>`."""
    if mod_path is None:
        from path_constants import mod_path
    no_name = object()  # `--root` given with nothing after it

    def add_arguments(parser) -> None:
        parser.add_argument("--root", nargs="?", const=no_name, metavar="ROOT",
                            help="list one scripted GUI's, event's or decision's flags with their call chains, "
                                 "then its reads of names other code keeps set")
        parser.add_argument("--base", metavar="REF",
                            help="instead of the audit: flag each read, after a write in a walked body, of a "
                                 "variable other code keeps set that is new since the merge base with REF "
                                 "(a save from before the change has none until the keeper runs, #2404)")

    def run(args) -> AuditResult:
        if args.root is no_name:
            raise SystemExit("--root needs a scripted GUI, an event id or a decision")
        if args.base:
            if args.root:
                raise SystemExit("--base checks every root; leave --root out")
            try:
                return audit_new(mod_path=mod_path, base=args.base)
            except NoBase as exc:
                raise SystemExit(f"--base: {exc}") from None
        return audit(mod_path=mod_path, only_root=args.root)

    def render(res: AuditResult, args) -> str:
        if args.base:
            return render_new(res)
        if not args.root:
            return render_report(res)
        lines = [f"{f.file}:{f.line} [{'reviewed' if f.exemption else 'UNREVIEWED'}] {describe(f)}"
                 for f in res.flags]
        lines = lines or [f"no flagged read in the walk of {args.root} ({res.roots} root(s) walked)"]
        if res.kept:
            lines += ["", "Left out because other code keeps the name set (the write after `kept by`).",
                      "Such a read logs only where that code has not yet run on the object, as on a",
                      "save made before the name existed. Guard it with `has_variable` if it logged:"]
            lines += [f"{f.file}:{f.line} [kept by {f.kept_by}] {describe(f)}" for f in res.kept]
        return "\n".join(lines)

    return cli_main(run, render, argv=argv, description=__doc__.splitlines()[0],
                    add_arguments=add_arguments,
                    strict_help="CI mode: exit 1 on an unreviewed flag or a tag on a line with no flag.")


if __name__ == "__main__":
    raise SystemExit(main())
