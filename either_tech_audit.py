"""Audit for redundant either-technology requirements: an `OR` of technologies
where one already settles it.

A requirement written as

    OR = {
        has_technology_researched = mass_media       # era 6
        has_technology_researched = social_media     # era 9
    }

reads as two roads to the same place, but Mass Media is a prerequisite of
Social Media, so no country ever has the second without the first: the block
is `has_technology_researched = mass_media`, and the second line only makes
the requirement look later than it is. The same holds, in practice, when the
two technologies are two or more eras apart: a country is assumed to hold
every technology two eras behind its newest (the owner, 2026-12-11), so the
later one never decides anything. A pair passes when neither is a
prerequisite of the other (followed through the whole chain) and their eras
differ by at most one.

What it reads:

* every `OR = { }` in `common/`, `events/` and `gui/` with two or more direct
  `has_technology_researched` children. A technology test nested inside an
  `AND` in the `OR` (a game-rule switch such as `ww_era_reached`'s) is not
  compared: there the earlier technology is meant to decide under the rule.
* `unlocking_technologies` in the types where the list is any-of rather than
  all-of (vanilla's own `.md` files say so): mobilization options, ship types
  and ship modifications.

Each flag says whether the player sees the requirement, since a redundant
line in a tooltip misleads where one in a hidden trigger only costs a test:

* shown: a `possible`, `is_valid`, `can_enact`, `complete` or `fail` block
  (decisions, buttons, journal entries, laws, scripted GUIs), an event option
  with `highlighted_option = yes` and `show_as_unavailable` (the engine lists
  a greyed option's conditions only when it is highlighted;
  `docs/guides/event_creation_guide.md` § "Option Text"), an any-of
  `unlocking_technologies`, or a scripted trigger that one of those reaches;
* hidden: everything else (event and on-action triggers, an option's
  `trigger` that hides it outright, `limit`s, script values, AI weights), and
  anything under a `custom_tooltip`, which shows its own text instead.

Fix: keep the earliest technology (and any within an era of it that is not
its descendant) and drop the rest; or, when the later technology is the
intent, keep it and swap the earlier one for a technology within an era of
it. An intended list (one that names every source of something, held so by a
test) takes `# REVIEWED YYYY-MM-DD: why` on the `OR = {` line, or on the
opening line of the top-level block to cover every `OR` in it.

`--strict` exits 1 on an unreviewed flag.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from audit_common import AuditResult as _AuditResult
from audit_common import cli_main, parse_reviewed, write_text

REPORT = os.path.join("docs", "engine", "either_tech_report.md")
SCAN_DIRS = ("common", "events", "gui")
TECH_KEY = "has_technology_researched"
# Where an `unlocking_technologies` list means "any one of these".
ANY_OF_UNLOCK_DIRS = ("common/mobilization_options", "common/ship_types", "common/ship_modifications")
# A trigger block whose conditions the engine prints for the player.
SHOWN_KEYS = {"possible", "is_valid", "can_enact", "complete", "fail"}
# A block whose conditions never reach a tooltip, though it sits in a shown one.
HIDING_KEYS = {"custom_tooltip", "limit", "is_shown", "is_visible", "visible", "potential",
               "ai_chance", "ai_weight", "ai_will_do", "weight", "modifier"}
ERA_GAP = 2


# --------------------------------------------------------------------------
# Technologies
# --------------------------------------------------------------------------

def _unq(x):
    return x[1] if isinstance(x, tuple) and len(x) == 2 else x


def _tech_list(value) -> list[str]:
    value = _unq(value)
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return list(value)
    return [_unq(v) for v in value]


def _add_techs(out: dict, data: dict) -> None:
    for name, value in (data or {}).items():
        body = _unq(value)
        if ":" in name or not isinstance(body, dict) or "era" not in body:
            continue
        era = str(_unq(body["era"]))
        try:
            era_n = int(era.rsplit("_", 1)[1])
        except (IndexError, ValueError):
            continue
        out[name] = {"era": era_n, "pre": _tech_list(body.get("unlocking_technologies"))}


def load_technologies(mod_path: str, mod_state=None) -> dict:
    """{technology: {"era": int, "pre": [direct prerequisites]}}, vanilla's
    and the mod's (the mod's `INJECT:`s don't touch eras or prerequisites)."""
    techs: dict = {}
    if mod_state is not None:
        try:
            _add_techs(techs, mod_state.get_data("Technologies"))
        except Exception:  # noqa: BLE001 - fall back to the files
            techs = {}
    if techs:
        return techs
    import vanilla_parsed
    from paradox_file_parser import ParadoxFileParser
    _add_techs(techs, vanilla_parsed.parsed_entities(["Technologies"])["Technologies"])
    parser = ParadoxFileParser()
    tech_dir = os.path.join(mod_path, "common", "technology", "technologies")
    for fname in sorted(os.listdir(tech_dir)):
        if fname.endswith(".txt"):
            parser.parse_file(os.path.join(tech_dir, fname))
    _add_techs(techs, parser.data)
    return techs


class TechGraph:
    def __init__(self, techs: dict):
        self.techs = techs
        self._anc: dict[str, frozenset] = {}

    def era(self, tech: str) -> int | None:
        info = self.techs.get(tech)
        return info["era"] if info else None

    def ancestors(self, tech: str) -> frozenset:
        """Every technology `tech` needs first, through the whole chain."""
        if tech in self._anc:
            return self._anc[tech]
        self._anc[tech] = frozenset()  # cycle guard
        out: set[str] = set()
        for pre in self.techs.get(tech, {}).get("pre", []):
            out.add(pre)
            out |= self.ancestors(pre)
        self._anc[tech] = frozenset(out)
        return self._anc[tech]

    def pair_reasons(self, a: str, b: str) -> list[str]:
        """Why `a` and `b` can't both decide an `OR`; empty when they can."""
        if a not in self.techs or b not in self.techs or a == b:
            return []
        reasons = []
        if a in self.ancestors(b):
            reasons.append(f"{a} is a prerequisite of {b}")
        elif b in self.ancestors(a):
            reasons.append(f"{b} is a prerequisite of {a}")
        ea, eb = self.era(a), self.era(b)
        if abs(ea - eb) >= ERA_GAP:
            reasons.append(f"{a} (era {ea}) and {b} (era {eb}) are {abs(ea - eb)} eras apart")
        return reasons

    def drop_reasons(self, techs: list[str], keep: list[str]) -> list[str]:
        """One reason for each technology `keep` leaves out."""
        out = []
        for t in techs:
            if t in keep or t not in self.techs:
                continue
            pre = next((k for k in techs if k != t and k in self.ancestors(t)), None)
            if pre is not None:
                out.append(f"{t} needs {pre}")
            else:
                first = min(keep, key=self.era) if keep else t
                out.append(f"{t} is era {self.era(t)}, {self.era(t) - self.era(first)} after {first}")
        return out

    def keep(self, techs: list[str]) -> list[str]:
        """The technologies that still decide something: none of the others is
        a prerequisite, and within an era of the earliest."""
        known = [t for t in techs if t in self.techs]
        if not known:
            return techs
        first = min(self.era(t) for t in known)
        return [t for t in known
                if not any(o != t and o in self.ancestors(t) for o in known)
                and self.era(t) < first + ERA_GAP]


# --------------------------------------------------------------------------
# A line-keeping parse
# --------------------------------------------------------------------------

_TOKEN_RE = re.compile(r'"[^"\n]*"|[{}]|\?=|[<>!=]=?|[^\s{}<>!=?"#]+')


class Node:
    __slots__ = ("key", "value", "line", "children", "parent")

    def __init__(self, key, value, line, parent):
        self.key, self.value, self.line, self.parent = key, value, line, parent
        self.children: list[Node] | None = None

    def child(self, key: str) -> Node | None:
        for c in self.children or ():
            if c.key == key:
                return c
        return None

    def top(self) -> Node:
        node = self
        while node.parent is not None and node.parent.parent is not None:
            node = node.parent
        return node


def parse(text: str) -> Node:
    toks: list[tuple[str, int]] = []
    for line_num, raw in enumerate(text.splitlines(), 1):
        idx = raw.find("#")
        for tok in _TOKEN_RE.findall(raw if idx < 0 else raw[:idx]):
            toks.append((tok, line_num))
    root = Node(None, None, 0, None)
    root.children = []
    cur = root
    i, n = 0, len(toks)
    while i < n:
        tok, line = toks[i]
        if tok == "}":
            if cur.parent is not None:
                cur = cur.parent
            i += 1
            continue
        if tok == "{":
            node = Node(None, None, line, cur)
            node.children = []
            cur.children.append(node)
            cur = node
            i += 1
            continue
        if i + 1 < n and toks[i + 1][0] in ("=", "?=", "<", ">", "<=", ">=", "!="):
            if i + 2 < n and toks[i + 2][0] == "{":
                node = Node(tok, None, line, cur)
                node.children = []
                cur.children.append(node)
                cur = node
                i += 3
                continue
            value = toks[i + 2][0] if i + 2 < n else None
            cur.children.append(Node(tok, value, line, cur))
            i += 3
            continue
        cur.children.append(Node(None, tok, line, cur))
        i += 1
    return root


# --------------------------------------------------------------------------
# The audit
# --------------------------------------------------------------------------

@dataclass
class Flag:
    file: str
    line: int
    techs: list[str]
    reasons: list[str]
    keep: list[str]
    owner: str  # the top-level block's name
    shown: bool = False
    context: str = ""
    exemption: dict | None = None
    kind: str = "or"  # or | unlock

    @property
    def message(self) -> str:
        where = "shown" if self.shown else "hidden"
        return (f"`{self.owner}`: keep {', '.join(self.keep) or '?'}; " + "; ".join(self.reasons)
                + f". [{where}: {self.context}]")


@dataclass
class AuditResult(_AuditResult):
    flags: list[Flag] = field(default_factory=list)
    or_blocks: int = 0
    files_audited: int = 0


def _option_context(option: Node) -> tuple[bool, str]:
    highlighted = any(c.key == "highlighted_option" and c.value == "yes" for c in option.children or ())
    greyed = option.child("show_as_unavailable") is not None
    if highlighted and greyed:
        return True, "a highlighted option shown greyed lists its conditions"
    if greyed:
        return False, "the option shows greyed but, not highlighted, prints no conditions"
    if highlighted:
        return False, "a false trigger hides the option (highlighted, but no show_as_unavailable)"
    return False, "a false trigger hides the option"


def _context(node: Node, rel: str) -> tuple[bool | None, str]:
    """(shown, why) for a trigger at `node`; shown None means "a scripted
    trigger: decided by its callers"."""
    prev = node
    for anc in _chain(node):
        key = anc.key
        if key in HIDING_KEYS:
            return False, f"under `{key}`"
        if key in SHOWN_KEYS:
            return True, f"in a `{key}` block"
        if key == "trigger" and anc.parent is not None and anc.parent.key == "option":
            return _option_context(anc.parent)
        if key == "option" and prev.key != "trigger":
            return False, "in an option's effects"
        prev = anc
    top = node.top()
    if rel.replace("\\", "/").startswith("common/scripted_triggers/"):
        return None, top.key or "?"
    if rel.startswith("events/"):
        return False, "an event's trigger" if any(a.key == "trigger" for a in _chain(node)) else "in an event"
    return False, f"in `{rel.split('/')[1] if '/' in rel else rel}`"


def _chain(node: Node):
    anc = node.parent
    while anc is not None and anc.parent is not None:
        yield anc
        anc = anc.parent


def _exemption(lines: list[str], *line_nums: int) -> dict | None:
    for ln in line_nums:
        if 1 <= ln <= len(lines):
            hit = parse_reviewed(lines[ln - 1])
            if hit:
                return hit
    return None


def _walk(node: Node):
    for c in node.children or ():
        yield c
        if c.children is not None:
            yield from _walk(c)


def _iter_files(mod_path: str):
    for sub in SCAN_DIRS:
        base = os.path.join(mod_path, sub)
        for root, dirs, files in os.walk(base):
            dirs.sort()
            for fname in sorted(files):
                if fname.endswith((".txt", ".gui")):
                    full = os.path.join(root, fname)
                    yield full, os.path.relpath(full, mod_path).replace(os.sep, "/")


def _read(path: str) -> str:
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        return fh.read()


def audit(mod_state=None, mod_path: str | None = None, techs: dict | None = None) -> AuditResult:
    if mod_path is None:
        from path_constants import mod_path as _default
        mod_path = _default
    graph = TechGraph(techs if techs is not None else load_technologies(mod_path, mod_state))
    result = AuditResult()
    pending: list[tuple[Flag, Node]] = []  # scripted-trigger flags, decided by callers
    trees: dict[str, tuple[Node, list[str]]] = {}
    texts: dict[str, str] = {}

    for full, rel in _iter_files(mod_path):
        text = _read(full)
        texts[rel] = text
        has_or = TECH_KEY in text
        has_unlock = (any(rel.startswith(d + "/") for d in ANY_OF_UNLOCK_DIRS)
                      and "unlocking_technologies" in text)
        if not (has_or or has_unlock):
            continue
        result.files_audited += 1
        tree, lines = parse(text), text.splitlines()
        trees[rel] = (tree, lines)
        for node in _walk(tree):
            if node.children is None:
                continue
            if node.key == "OR":
                techs_here = [c.value for c in node.children if c.key == TECH_KEY and c.children is None]
                if len(techs_here) < 2:
                    continue
                result.or_blocks += 1
                kind = "or"
            elif node.key == "unlocking_technologies" and has_unlock and node.parent.parent is not None \
                    and node.parent.parent.parent is None:
                techs_here = [c.value for c in node.children if c.key is None and c.value]
                kind = "unlock"
            else:
                continue
            techs_here = list(dict.fromkeys(techs_here))
            if not any(graph.pair_reasons(a, b) for i, a in enumerate(techs_here)
                       for b in techs_here[i + 1:]):
                continue
            keep = graph.keep(techs_here)
            top = node.top()
            flag = Flag(rel, node.line, techs_here, graph.drop_reasons(techs_here, keep), keep, top.key or "?",
                        kind=kind, exemption=_exemption(lines, node.line, top.line))
            if kind == "unlock":
                flag.shown, flag.context = True, "an any-of unlocking_technologies list"
            else:
                shown, why = _context(node, rel)
                if shown is None:
                    pending.append((flag, node))
                    continue
                flag.shown, flag.context = shown, why
            result.flags.append(flag)

    if pending:
        _decide_by_callers(pending, texts, trees, mod_path)
        result.flags.extend(f for f, _ in pending)
    result.flags.sort(key=lambda f: (not f.shown, f.file, f.line))
    return result


def _decide_by_callers(pending, texts, trees, mod_path) -> None:
    """A flag in a scripted trigger is shown when any call reaches a shown
    block, directly or through other scripted triggers."""
    memo: dict[str, tuple[bool, str]] = {}
    call_sites: dict[str, list[tuple[str, Node]]] = {}

    def sites(name: str):
        if name in call_sites:
            return call_sites[name]
        pat = re.compile(rf"(?<![\w:.$]){re.escape(name)}\s*=\s*(yes|no)\b")
        found = []
        for rel, text in texts.items():
            if name not in text or not pat.search(text):
                continue
            if rel not in trees:
                trees[rel] = (parse(text), text.splitlines())
            for n in _walk(trees[rel][0]):
                if n.key == name and n.children is None and n.value in ("yes", "no"):
                    found.append((rel, n))
        call_sites[name] = found
        return found

    def decide(name: str, stack: tuple = ()) -> tuple[bool, str]:
        if name in memo:
            return memo[name]
        if name in stack:
            return False, "recursive"
        hidden_why = "no caller shows it"
        for rel, n in sites(name):
            shown, why = _context(n, rel)
            if shown is None:
                caller = n.top().key or "?"
                shown, why = decide(caller, stack + (name,))
                why = f"via `{caller}`: {why}"
            else:
                why = f"called from {rel}:{n.line} ({why})"
            if shown:
                memo[name] = (True, why)
                return memo[name]
            hidden_why = why
        if not sites(name):
            hidden_why = "no caller found"
        memo[name] = (False, hidden_why)
        return memo[name]

    for flag, node in pending:
        flag.shown, why = decide(node.top().key or "?")
        flag.context = f"scripted trigger, {why}"


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------

def render(result: AuditResult) -> str:
    import audit_registry
    out = ["# Either-technology audit", "",
           "Auto-generated by `either_tech_audit.py`. Do not hand-edit.", "",
           "An `OR` of technologies where one settles it: one is a prerequisite of another, or two are "
           "two or more eras apart, so the later never decides anything. **Shown** flags are in a "
           "tooltip the player reads; **hidden** ones only cost a test.", ""]
    hint = audit_registry.suppression_hint("either_tech_audit").strip().splitlines()
    out += [line + "  " for line in hint[:-1]] + hint[-1:] + [""]
    unrev = result.unreviewed
    for title, shown in (("Unreviewed, shown to the player", True), ("Unreviewed, hidden", False)):
        out += [f"## {title}", ""]
        rows = [f for f in unrev if f.shown == shown]
        out += [f"- `{f.file}:{f.line}`: {f.message}" for f in rows] or ["_None._"]
        out.append("")
    out += ["## Reviewed exemptions", ""]
    ex = result.exemptions
    # Without line numbers, so an edit above one doesn't churn the report.
    seen = set()
    rows = []
    for f in ex:
        key = (f.file, f.owner, f.exemption["rationale"], f.shown)
        if key in seen:
            continue
        seen.add(key)
        count = sum(1 for g in ex if (g.file, g.owner, g.exemption["rationale"], g.shown) == key)
        rows.append(f"- `{f.file}` `{f.owner}` ({'shown' if f.shown else 'hidden'}, "
                    f"{count} block{'s' if count > 1 else ''}) — **{f.exemption['date']}**: "
                    f"{f.exemption['rationale']}")
    out += rows or ["_None._"]
    out += ["", "## Coverage", "",
            f"- files read: {result.files_audited}",
            f"- `OR` blocks with two or more technologies: {result.or_blocks}",
            f"- flags: {len(result.flags)} (shown {sum(f.shown for f in result.flags)})",
            f"- unreviewed: {len(unrev)}",
            f"- exempted: {len(ex)}", ""]
    return "\n".join(out)


def regenerate(mod_state=None) -> dict:
    """POST_LOAD_AUDITS hook: run the audit and write the report."""
    from path_constants import mod_path
    result = audit(mod_state, mod_path=mod_path)
    write_text(os.path.join(mod_path, REPORT), render(result))
    return {
        "total_flags": len(result.flags),
        "shown": sum(f.shown for f in result.flags),
        "unreviewed": len(result.unreviewed),
        "exempted": len(result.exemptions),
    }


def main(argv: list[str] | None = None) -> int:
    from path_constants import mod_path

    def run(args):
        result = audit(mod_path=mod_path)
        if args.write:
            write_text(os.path.join(mod_path, REPORT), render(result))
        return result

    def show(result, args):
        if args.strict and not result.failed:
            return f"either_tech_audit: clean ({len(result.exemptions)} reviewed)."
        return render(result)

    return cli_main(run, show, argv=argv, description=__doc__.splitlines()[0],
                    add_arguments=lambda p: p.add_argument("--write", action="store_true",
                                                           help=f"Also write {REPORT}."))


if __name__ == "__main__":
    raise SystemExit(main())
