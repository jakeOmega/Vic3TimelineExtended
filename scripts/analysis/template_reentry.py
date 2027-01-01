#!/usr/bin/env python3
"""Find scripted effects and triggers with parameters that lead back to themselves: a game can hang on load over them.

The engine builds a copy of an effect or trigger that takes `$PARAM$`s for each set of arguments, and holds that
effect's lock while it does. If building the copy needs another copy of the same effect, with other arguments, the
loading thread waits for the lock it holds and the game never finishes loading. Read from a stuck process on
2027-01-01: `sr_bt_each_unit = { DO = engaged }` led to `sr_bt_engaged = { N = 1 }`, which called
`sr_bt_each_unit = { DO = add_engaged }`. Most launches load, so it seems to depend on which copy is asked for first
(docs/guides/scripting_best_practices.md, "An Effect or Trigger With Parameters Must Not Lead Back to Itself").

Every call is followed with its arguments in place, so a name built from a parameter (`sr_bt_$DO$`) is followed to
what it spells, through the mod and both starts in `companions/`, each start read over the main mod as the game does.

    python3 scripts/analysis/template_reentry.py            # the loops, each with its path
    python3 scripts/analysis/template_reentry.py --check    # exit 1 if there is one (preflight's `template-reentry`)
    python3 scripts/analysis/template_reentry.py --all      # also loops through an effect without parameters, and
                                                            # pairs that call each other only on separate paths
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.setrecursionlimit(20000)

TEMPLATE_DIRS = ("common/scripted_effects", "common/scripted_triggers")
VALUE_DIR = "common/script_values"
STARTS = ("late_start_1946", "modern_start_2026")

_TOKEN = re.compile(r'"[^"\n]*"|#[^\n]*|[{}]|[<>!=?]+|[^\s{}=<>!?"#]+')
_PARAM = re.compile(r"\$([A-Za-z0-9_]+)(?:\|([^$]*))?\$")
_DIRECTIVE = re.compile(r"^(?:TRY_)?(REPLACE|INJECT|REPLACE_OR_CREATE|INJECT_OR_CREATE):(.+)$")

FIX = (
    "An effect or trigger with parameters needs a copy of itself to build a copy of itself, and the game can hang on\n"
    "load over that (docs/guides/scripting_best_practices.md, \"An Effect or Trigger With Parameters Must Not Lead Back\n"
    "to Itself\"). Give the inner call an effect of its own: a second copy under another name, or the calls written out."
)

Call = tuple  # (name, arguments as a tuple of tokens)


def tokens(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text) if t[0] != "#"]


def top_level(toks: list[str]):
    """(key, body tokens) of each `key = { ... }` or `key = value` at the top of a file."""
    i = 0
    while i + 2 < len(toks):
        if toks[i + 1] not in ("=", "?="):
            i += 1
            continue
        if toks[i + 2] != "{":
            yield toks[i], [toks[i + 2]]
            i += 3
            continue
        level, j = 1, i + 3
        while level and j < len(toks):
            level += (toks[j] == "{") - (toks[j] == "}")
            j += 1
        yield toks[i], toks[i + 3:j - 1]
        i = j


def read_files(root: Path, start: str | None = None) -> dict[str, str]:
    """The script the game reads, by path: the main mod's, and a start's over it."""
    files: dict[str, str] = {}
    for base in [root] + ([root / "companions" / start] if start else []):
        for top in ("common", "events"):
            for path in sorted((base / top).rglob("*.txt")):
                files[path.relative_to(base).as_posix()] = path.read_text(encoding="utf-8-sig", errors="replace")
    return files


class Templates:
    def __init__(self, files: dict[str, str]) -> None:
        self.bodies: dict[str, list[str]] = {}
        self.source: dict[str, str] = {}
        roots: list[tuple[str, list[str]]] = []
        for rel in sorted(files):
            toks = tokens(files[rel])
            if Path(rel).parent.as_posix() not in (*TEMPLATE_DIRS, VALUE_DIR):
                roots.append((rel, toks))
                continue
            for key, body in top_level(toks):
                m = _DIRECTIVE.match(key)
                name = m.group(2) if m else key
                if m and m.group(1).startswith("INJECT"):
                    self.bodies[name] = self.bodies.get(name, []) + body
                elif m or name not in self.bodies:   # a second definition of a name is dropped
                    self.bodies[name] = body
                self.source.setdefault(name, rel)
        self.param = {n for n, b in self.bodies.items() if any("$" in t for t in b)}
        self.sites = {n: self.possible_calls(b) for n, b in self.bodies.items()}
        self.calls_of: dict[Call, tuple[Call, ...]] = {}
        todo = [c for _, toks in roots for c in self.calls(self.possible_calls(toks), {})]
        todo += [(n, ()) for n in self.bodies if n not in self.param]
        # One that is called from nowhere with plain arguments is still read, its own parameters left in place.
        todo += [(n, tuple(t for p in sorted({m.group(1) for tok in self.bodies[n] for m in _PARAM.finditer(tok)})
                           for t in (p, "=", f"${p}$"))) for n in sorted(self.param)]
        while todo:
            call = todo.pop()
            if call not in self.calls_of:
                name, args = call
                self.calls_of[call] = found = self.calls(self.sites[name], dict(zip(args[0::3], args[2::3])))
                todo.extend(found)

    def possible_calls(self, toks: list[str]) -> list[tuple[str, tuple | None]]:
        """(name as written, its arguments; None where it is named with none) of each token that is a template's or
        value's name, or could spell one once a `$PARAM$` in it is filled in."""
        out: dict[tuple[str, tuple | None], None] = {}
        n = len(toks)
        for i, tok in enumerate(toks):
            if "$" not in tok and tok not in self.bodies:
                tok = tok.rsplit(".", 1)[-1]   # scope.trigger, scope.value
                if tok not in self.bodies:
                    continue
            args: tuple | None = None
            if i + 2 < n and toks[i + 1] in ("=", "?=", "!="):
                if toks[i + 2] in ("yes", "no"):
                    args = ()
                elif toks[i + 2] == "{" and (tok in self.param or "$" in tok):
                    level, j = 1, i + 3
                    while level and j < n:
                        level += (toks[j] == "{") - (toks[j] == "}")
                        j += 1
                    args = tuple(toks[i + 3:j - 1])
            out[tok, args] = None
        return list(out)

    def calls(self, sites: list[tuple[str, tuple | None]], given: dict[str, str]) -> tuple[Call, ...]:
        """The calls `sites` make once the `given` arguments are in place."""
        def fill(tok: str) -> str:
            if "$" not in tok:
                return tok
            return _PARAM.sub(lambda m: given.get(m.group(1), m.group(0) if m.group(2) is None else m.group(2)), tok)
        out: dict[Call, None] = {}
        for tok, args in sites:
            if "$" in tok:
                tok = fill(tok)
                if tok not in self.bodies:
                    tok = tok.rsplit(".", 1)[-1]
                    if tok not in self.bodies:
                        continue
            if tok not in self.param:
                out[tok, ()] = None
            elif args is not None:
                out[tok, tuple(map(fill, args))] = None
        return tuple(out)

    def _path_back(self, start: Call, through_plain: bool) -> list[Call] | None:
        """The shortest way from a copy to another copy of the same effect, or None."""
        before: dict[Call, Call | None] = {start: None}
        line = [start]
        for call in line:
            for nxt in self.calls_of[call]:
                if nxt[0] == start[0]:
                    path: list[Call] = [nxt]
                    at: Call | None = call
                    while at is not None:
                        path.append(at)
                        at = before[at]
                    return path[::-1]
                if nxt not in before and (through_plain or nxt[0] in self.param):
                    before[nxt] = call
                    line.append(nxt)
        return None

    def knots(self, through_plain: bool) -> list[set[str]]:
        """Names that can reach each other, arguments ignored: where a loop has to be."""
        edges: dict[str, set[str]] = defaultdict(set)
        for (name, _), calls in self.calls_of.items():
            if through_plain or name in self.param:
                edges[name].update(c[0] for c in calls if through_plain or c[0] in self.param)
        index: dict[str, int] = {}
        low: dict[str, int] = {}
        stack: list[str] = []
        on: set[str] = set()
        out: list[set[str]] = []

        def visit(v: str) -> None:
            index[v] = low[v] = len(index)
            stack.append(v)
            on.add(v)
            for w in edges.get(v, ()):
                if w not in index:
                    visit(w)
                    low[v] = min(low[v], low[w])
                elif w in on:
                    low[v] = min(low[v], index[w])
            if low[v] == index[v]:
                knot = set()
                while True:
                    w = stack.pop()
                    on.discard(w)
                    knot.add(w)
                    if w == v:
                        break
                if len(knot) > 1 or v in edges.get(v, ()):
                    out.append(knot)

        for v in sorted(edges):
            if v not in index:
                visit(v)
        return out

    def loops(self, through_plain: bool = False) -> dict[str, list[Call]]:
        """Each template with parameters that leads back to itself: its name -> the shortest path."""
        names = {n for knot in self.knots(through_plain) for n in knot if n in self.param}
        out: dict[str, list[Call]] = {}
        for call in self.calls_of:
            if call[0] in names:
                path = self._path_back(call, through_plain)
                if path and (call[0] not in out or len(path) < len(out[call[0]])):
                    out[call[0]] = path
        return out


def shown(call: Call) -> str:
    name, args = call
    return f"{name} {{ {' '.join(args)} }}" if args else name


def survey(root: Path, start: str | None, everything: bool) -> tuple[str, dict[str, str]]:
    """One mod's count line, and its findings: the names each is about -> its lines."""
    t = Templates(read_files(root, start))
    loops = t.loops()
    head = (f"{start or 'main mod'}: {len(t.param):,} effects and triggers with parameters, {len(t.calls_of):,} copies, "
            f"{len(loops)} that lead back to themselves.")

    def path_lines(name: str, path: list[Call], label: str = "") -> str:
        return f"  {label}{name} ({t.source[name]}):\n    " + "\n      -> ".join(map(shown, path))

    found = {name: path_lines(name, path) for name, path in sorted(loops.items())}
    if everything:
        for name, path in sorted(t.loops(through_plain=True).items()):
            found.setdefault(name, path_lines(name, path, "through a plain one: "))
        for knot in t.knots(False):
            if not knot & found.keys():
                found[", ".join(sorted(knot))] = "  call each other, never on one path: " + ", ".join(sorted(knot))
    return head, found


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="exit 1 if there is a loop")
    ap.add_argument("--all", action="store_true", help="also loops through an effect without parameters, and knots")
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    args = ap.parse_args(argv)
    mods = (None, *(s for s in STARTS if (args.root / "companions" / s).is_dir()))
    seen: set[str] = set()
    with ProcessPoolExecutor(len(mods)) as pool:
        for head, found in pool.map(survey, [args.root] * len(mods), mods, [args.all and not args.check] * len(mods)):
            print(head)
            for name, lines in found.items():
                if name not in seen:
                    print(lines)
            seen |= found.keys()
    if args.check and seen:
        print("\n" + FIX)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
