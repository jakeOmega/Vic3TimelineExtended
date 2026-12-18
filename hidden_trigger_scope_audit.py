"""Find a scope saved inside a `hidden_trigger` and read outside it (#2323).

A trigger behind a greyed button is read twice: once plainly, for `enabled`,
and again line by line to build its tooltip. A `save_temporary_scope_as` (or
`save_scope_as`) inside a `hidden_trigger` runs in the first read and not in
the second, so a `scope:X` read outside the `hidden_trigger` finds nothing
while the tooltip is drawn: script errors every frame the cursor rests on the
button, a met line listed as unmet, and clauses that pass without being judged
(#2320: `nd_can_back_crisis`, 27,089 `error.log` lines in 148 seconds;
`docs/guides/scripting_best_practices.md` § "A Temporary Scope Saved Inside
`hidden_trigger` Is Gone When the Engine Builds the Trigger's Tooltip").
Nothing is logged at load, and nothing at all unless the tooltip is hovered.

The audit reads every trigger block of `common/` and `events/` that holds a
`hidden_trigger`, and every scripted trigger. In one block it flags a name
that is

* saved inside a `hidden_trigger` and nowhere outside one, and
* read as `scope:<name>` outside every `hidden_trigger`.

The block is the whole body of a scripted trigger. Elsewhere it is the
outermost enclosing block with a trigger's key (`possible`, `is_valid`,
`trigger`, `limit`, …: `TRIGGER_KEYS`), or failing that the entity's own
direct child (a journal entry's `complete`, a button's `visible`).

Scripted triggers the block calls are followed, to any depth:

* a save in a trigger called inside the `hidden_trigger` counts as saved inside
  it;
* a read, a save or a `hidden_trigger` of a trigger called outside it counts
  as the block's own.

A name flagged in a called scripted trigger's own body is reported there only,
not again at each caller.

What it does not judge:

* A scope saved outside `hidden_trigger` before the clause that reads it.
  Whether that survives the tooltip's pass is not verified (vanilla does it;
  the guide's section names the two mod triggers that rely on it). A name
  saved both inside and outside is therefore not flagged.
* A name with a parameter in it (`save_temporary_scope_as = $NAME$`,
  `scope:$X$`), and a script value the block reads: only scripted triggers
  are opened, and only the mod's.
* Order: a read above the save is flagged like one below it.

Suppress an intended read with a trailing
`# REVIEWED YYYY-MM-DD (hidden_scope): rationale` on the flagged line.

Run: python3 hidden_trigger_scope_audit.py [--strict]
"""
from __future__ import annotations

import re
from bisect import bisect_right
from dataclasses import dataclass, field
from pathlib import Path

from audit_common import AuditResult as _AuditResult
from audit_common import cli_main, parse_reviewed
from blanked_text import blank_comments_and_strings, shared
from paradox_file_parser import ParadoxFileParser

CHECK = "hidden_scope"
SCRIPT_DIRS = ("common", "events")
SCRIPTED_TRIGGERS = "common/scripted_triggers"
HIDDEN = "hidden_trigger"

# Keys whose block is a trigger wherever it sits. The outermost one around a
# `hidden_trigger` is the block whose evaluation shares its saved scopes.
TRIGGER_KEYS = frozenset({
    "limit", "trigger", "possible", "potential", "visible", "is_valid", "is_shown",
    "is_shown_when_inactive", "available", "allow", "can_start", "can_ratify", "can_propose",
    "can_withdraw", "requirement_to_maintain", "selectable", "complete", "fail", "invalid",
    "can_build", "can_build_government", "can_build_private", "unlocking_trigger",
    "is_visible", "can_deactivate", "ai_will_do", "ai_chance", "cancellation_trigger",
    "on_potential", "weight",
})

_BRACE = re.compile(r"[{}]")
_OPERATOR = "=<>!?"
_NOT_KEY = frozenset(" \t\r\n{}=<>!?\"")
_SAVE = re.compile(r"\bsave_(?:temporary_)?scope_as\s*=\s*([A-Za-z_]\w*)(?![\w$])")
_SCOPE = re.compile(r"\bscope:([A-Za-z_]\w*)(?![\w$])")
_CALL = re.compile(r"(?<![\w.:$@|\-])([A-Za-z_]\w*)\s*=(?!=)")


@dataclass(frozen=True)
class Block:
    key: str | None
    start: int   # offset of the key (of the brace, for an anonymous block)
    open: int    # offset just past `{`
    close: int   # offset of `}`
    parent: int  # index in the file's block list, -1 at top level


class Source:
    """One file's text in the three forms the scan reads, with its blocks."""

    def __init__(self, text: str, rel: str):
        self.rel = rel
        self.clean, self.comments = blank_comments_and_strings(text)
        # Comments blanked, strings kept: a quoted expression can read a scope.
        self.code = "".join(
            ParadoxFileParser._strip_comment(line).ljust(len(line))[: len(line)]
            for line in text.splitlines(keepends=True)
        )
        self._starts = [0] + [m.end() for m in re.finditer(r"\n", text)]
        self.blocks = _blocks(self.clean)
        # Outermost hidden_trigger blocks, in order, as (open, close).
        self.hidden: list[tuple[int, int]] = []
        for b in self.blocks:
            if b.key == HIDDEN and (not self.hidden or b.open >= self.hidden[-1][1]):
                self.hidden.append((b.open, b.close))

    def line(self, offset: int) -> int:
        return bisect_right(self._starts, offset)

    def ancestors(self, index: int) -> list[int]:
        """Block indices from the top-level entity down to `index`."""
        chain = []
        while index >= 0:
            chain.append(index)
            index = self.blocks[index].parent
        return chain[::-1]

    def innermost(self, offset: int) -> int:
        best = -1
        for i, b in enumerate(self.blocks):
            if b.open <= offset < b.close and (best < 0 or b.open > self.blocks[best].open):
                best = i
        return best


def _key_before(clean: str, brace: int) -> tuple[str | None, int]:
    """The key of `key = {` (any comparison operator) and its offset, or
    (None, brace) for a block with no key."""
    i = brace
    while i and clean[i - 1].isspace():
        i -= 1
    op_end = i
    while i and clean[i - 1] in _OPERATOR:
        i -= 1
    if i == op_end:
        return None, brace
    while i and clean[i - 1].isspace():
        i -= 1
    key_end = i
    while i and clean[i - 1] not in _NOT_KEY:
        i -= 1
    return (clean[i:key_end], i) if i < key_end else (None, brace)


def _blocks(clean: str) -> list[Block]:
    out: list[Block] = []
    stack: list[int] = []
    for m in _BRACE.finditer(clean):
        at = m.start()
        if clean[at] == "}":
            if stack:
                i = stack.pop()
                b = out[i]
                out[i] = Block(b.key, b.start, b.open, at, b.parent)
            continue
        key, start = _key_before(clean, at)
        out.append(Block(key, start, at + 1, len(clean), stack[-1] if stack else -1))
        stack.append(len(out) - 1)
    return out


@dataclass
class _Direct:
    """What one block does itself, split by `hidden_trigger`."""
    out_reads: dict[str, int] = field(default_factory=dict)    # name -> first offset
    out_saves: dict[str, int] = field(default_factory=dict)
    hid_saves: dict[str, int] = field(default_factory=dict)
    out_calls: list[tuple[str, int]] = field(default_factory=list)
    hid_calls: list[tuple[str, int]] = field(default_factory=list)


def _direct(src: Source, start: int, end: int, defs) -> _Direct:
    # A block never straddles a hidden_trigger's brace, so one inside
    # [start, end) is either whole or the block's own ancestor.
    first = bisect_right(src.hidden, (start, -1))
    hidden = []
    for lo, hi in src.hidden[first:]:
        if lo >= end:
            break
        hidden.append((lo, hi))
    if first and src.hidden[first - 1][1] >= end:
        hidden = [(start, end)]  # the block lies inside a hidden_trigger
    d = _Direct()

    def scan(lo, hi, inside):
        if lo >= hi:
            return
        for m in _SAVE.finditer(src.clean, lo, hi):
            (d.hid_saves if inside else d.out_saves).setdefault(m.group(1), m.start())
        for m in _CALL.finditer(src.clean, lo, hi):
            if m.group(1) in defs:
                (d.hid_calls if inside else d.out_calls).append((m.group(1), m.start()))
        if not inside:
            for m in _SCOPE.finditer(src.code, lo, hi):
                d.out_reads.setdefault(m.group(1), m.start())

    pos = start
    for lo, hi in hidden:
        scan(pos, lo, False)
        scan(lo, hi, True)
        pos = hi
    scan(pos, end, False)
    return d


@dataclass
class Flag:
    file: str
    line: int
    entity: str
    block: str
    scope: str
    saved: str
    """Where the scope is saved: `line N`, or the scripted trigger that saves it."""
    via: str = ""
    """The scripted trigger through which the block reads it, if not directly."""
    exemption: dict | None = None

    @property
    def message(self) -> str:
        read = f"read through `{self.via}`" if self.via else "read"
        where = self.entity if self.block == self.entity else f"{self.entity}.{self.block}"
        return (f"{where}: `scope:{self.scope}` is {read} outside `hidden_trigger` but saved only "
                f"inside one ({self.saved}); the tooltip's pass does not have it")


class _Audit:
    def __init__(self, sources: list[Source]):
        self.sources = sources
        # Scripted trigger name -> (source, block index). The first definition
        # stands, as it does for the engine's duplicate handling of a file set.
        self.defs: dict[str, tuple[Source, int]] = {}
        for src in sources:
            if not src.rel.startswith(SCRIPTED_TRIGGERS + "/"):
                continue
            for i, b in enumerate(src.blocks):
                if b.parent < 0 and b.key:
                    self.defs.setdefault(b.key.split(":")[-1], (src, i))
        self._direct: dict[str, _Direct] = {}
        self._flagged: dict[str, set[str]] = {}
        self._carriers: set[str] | None = None

    def direct(self, name: str) -> _Direct:
        if name not in self._direct:
            src, i = self.defs[name]
            b = src.blocks[i]
            self._direct[name] = _direct(src, b.open, b.close, self.defs)
        return self._direct[name]

    def _reach(self, names, hidden_too: bool) -> list[str]:
        seen, todo = [], list(names)
        while todo:
            n = todo.pop()
            if n in seen:
                continue
            seen.append(n)
            d = self.direct(n)
            todo.extend(c for c, _ in d.out_calls)
            if hidden_too:
                todo.extend(c for c, _ in d.hid_calls)
        return seen

    def all_saves(self, names) -> dict[str, str]:
        """Every name the triggers save, anywhere in them or their callees -> the saver."""
        out: dict[str, str] = {}
        for n in self._reach(names, True):
            d = self.direct(n)
            for s in (*d.out_saves, *d.hid_saves):
                out.setdefault(s, n)
        return out

    def summary(self, d: _Direct):
        """A block's reads and saves with its callees folded in:
        (reads outside, saves outside, saves inside a hidden_trigger), each
        name -> the scripted trigger it comes through ("" for the block)."""
        reads = {n: "" for n in d.out_reads}
        out_saves = {n: "" for n in d.out_saves}
        hid = {n: "" for n in d.hid_saves}
        for name, by in self.all_saves([c for c, _ in d.hid_calls]).items():
            hid.setdefault(name, by)
        for callee in self._reach([c for c, _ in d.out_calls], False):
            cd = self.direct(callee)
            for n in cd.out_reads:
                reads.setdefault(n, callee)
            for n in cd.out_saves:
                out_saves.setdefault(n, callee)
            for n in cd.hid_saves:
                hid.setdefault(n, callee)
            for n, by in self.all_saves([c for c, _ in cd.hid_calls]).items():
                hid.setdefault(n, by)
        return reads, out_saves, hid

    def flagged_names(self, name: str) -> set[str]:
        """Names flagged in a scripted trigger's own body."""
        if name not in self._flagged:
            reads, out_saves, hid = self.summary(self.direct(name))
            self._flagged[name] = {n for n in reads if n in hid and n not in out_saves}
        return self._flagged[name]

    def judge(self, src: Source, entity: str, key: str, start: int, end: int) -> list[Flag]:
        d = _direct(src, start, end, self.defs)
        reads, out_saves, hid = self.summary(d)
        own = entity if (entity in self.defs and self.defs[entity][0] is src) else None
        reported_below = set()
        for callee in self._reach([c for c, _ in d.out_calls], False):
            if callee != own:
                reported_below |= self.flagged_names(callee)
        flags = []
        for name in sorted(reads):
            if name not in hid or name in out_saves:
                continue
            via = reads[name]
            if name in reported_below and name not in d.hid_saves and via:
                continue
            if via:
                # The first outside call that reaches the reading trigger.
                offset = next(o for c, o in d.out_calls if via in self._reach([c], False))
            else:
                offset = d.out_reads[name]
            line = src.line(offset)
            saved = (f"line {src.line(d.hid_saves[name])}" if name in d.hid_saves
                     else f"in `{hid[name]}`")
            lines = {line} | ({src.line(d.hid_saves[name])} if name in d.hid_saves else set())
            exemption = next((e for e in (parse_reviewed(src.comments.get(n), (CHECK,))
                                          for n in sorted(lines)) if e), None)
            flags.append(Flag(src.rel, line, entity, key, name, saved, via, exemption))
        return flags

    def carriers(self) -> set[str]:
        """Scripted triggers that save a scope inside a hidden_trigger, their
        own or a callee's."""
        if self._carriers is None:
            self._carriers = {n for n in self.defs if self.summary(self.direct(n))[2]}
        return self._carriers

    def regions(self):
        """(source, entity name, block key, start, end) of every block to judge."""
        carriers = self.carriers()
        seen = set()
        for src in self.sources:
            in_triggers = src.rel.startswith(SCRIPTED_TRIGGERS + "/")
            if in_triggers:
                for i, b in enumerate(src.blocks):
                    if b.parent < 0 and b.key and self.defs.get(b.key.split(":")[-1]) == (src, i):
                        yield src, b.key.split(":")[-1], b.key.split(":")[-1], b.open, b.close
                continue
            anchors = [i for i, b in enumerate(src.blocks) if b.key == HIDDEN]
            # A call to a scripted trigger that saves inside its own
            # hidden_trigger brings the shape into a block with none.
            if carriers:
                for m in _CALL.finditer(src.clean):
                    if m.group(1) in carriers:
                        anchors.append(src.innermost(m.start()))
            for anchor in anchors:
                chain = src.ancestors(anchor) if anchor >= 0 else []
                if not chain:
                    continue
                entity = src.blocks[chain[0]]
                root = next((i for i in chain[1:] if src.blocks[i].key in TRIGGER_KEYS), None)
                if root is None:
                    root = chain[1] if len(chain) > 1 and src.blocks[chain[1]].key != HIDDEN else chain[0]
                if (src.rel, root) in seen:
                    continue
                seen.add((src.rel, root))
                b = src.blocks[root]
                yield src, entity.key or "?", b.key or "?", b.open, b.close

    def run(self) -> tuple[list[Flag], int]:
        flags, count = [], 0
        for src, entity, key, start, end in self.regions():
            count += 1
            flags.extend(self.judge(src, entity, key, start, end))
        flags.sort(key=lambda f: (f.file, f.line, f.scope))
        return flags, count


def hidden_saved_scope_reads(body: str) -> set[str]:
    """Names `body` (a trigger block's text) reads outside every
    `hidden_trigger` while saving them only inside one. No call is followed."""
    src = Source(body, "<text>")
    d = _direct(src, 0, len(body), {})
    return {n for n in d.out_reads if n in d.hid_saves and n not in d.out_saves}


def scan_texts(texts: dict[str, str]) -> tuple[list[Flag], int]:
    """Audit `{relative path: text}`. Returns (flags, blocks judged).

    Blanking a file is the cost, so only the files that can hold the shape
    are opened: the scripted triggers, a file with a `hidden_trigger`, and a
    file naming a scripted trigger that saves inside one of its own."""
    def is_triggers(rel):
        return rel.startswith(SCRIPTED_TRIGGERS + "/")

    with shared():
        audit = _Audit([Source(text, rel) for rel, text in sorted(texts.items()) if is_triggers(rel)])
        carriers = audit.carriers()
        names = re.compile(r"\b(?:" + "|".join([HIDDEN, *map(re.escape, sorted(carriers))]) + r")\b")
        audit.sources += [Source(text, rel) for rel, text in sorted(texts.items())
                          if not is_triggers(rel) and names.search(text)]
        return audit.run()


def read_texts(mod_path: str | Path) -> dict[str, str]:
    """Every script file of `common/` and `events/`, by relative path."""
    root = Path(mod_path)
    texts = {}
    for sub in SCRIPT_DIRS:
        for path in sorted((root / sub).rglob("*.txt")):
            texts[path.relative_to(root).as_posix()] = path.read_text(encoding="utf-8-sig", errors="replace")
    return texts


@dataclass
class AuditResult(_AuditResult):
    blocks: int = 0


def audit(mod_path: str | Path) -> AuditResult:
    flags, blocks = scan_texts(read_texts(mod_path))
    return AuditResult(flags=flags, blocks=blocks)


def render(result: AuditResult) -> str:
    lines = [f"{f.file}:{f.line}: {f.message}" for f in result.unreviewed]
    lines.append(f"Hidden-trigger scope audit: {len(result.unreviewed)} scopes saved inside a hidden_trigger "
                 f"and read outside it ({len(result.exemptions)} reviewed, {result.blocks} blocks read)")
    return "\n".join(lines)


def main(argv=None) -> int:
    def add_arguments(parser):
        parser.add_argument("--mod-path", type=Path, default=Path(__file__).resolve().parent)

    return cli_main(lambda args: audit(args.mod_path), lambda result, args: render(result),
                    argv=argv, description=__doc__.split("\n\n")[0], add_arguments=add_arguments,
                    strict_help="Fail if an unreviewed read of a hidden_trigger's saved scope is found")


if __name__ == "__main__":
    raise SystemExit(main())
