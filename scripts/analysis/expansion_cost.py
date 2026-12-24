#!/usr/bin/env python3
"""Estimate how much script the engine expands at load: a working theory of what hangs a player's launch.

Each top-level block outside the scripted-effects folder, and each scripted effect that takes no `$PARAM$`, is read
once; a call of a parameterized effect is counted as its whole body with its arguments in place, recursively, wherever
it stands. The total, in tokens, is the figure. On 2026-12-21 `main` came to 217.67 M and loaded; a deploy that
flattened plain effects into parameterized callers came to 229.7 M (+5.5%) and hung a player's launch, and one at
222.8 M loaded (docs/guides/scripting_best_practices.md, "The deploy step flattens one-caller effects"). Whether a hang
follows this figure is not proven. `--check` (preflight's `script-size`) fails past BUDGET, kept well under the largest
size seen to load. Takes about half a minute.

    python3 scripts/analysis/expansion_cost.py              # the repo as it stands
    python3 scripts/analysis/expansion_cost.py --deployed   # after the deploy step's flattening
    python3 scripts/analysis/expansion_cost.py --deployed --top 20   # and what it is made of
    python3 scripts/analysis/expansion_cost.py --check      # deployed; exit 1 past the budget
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.setrecursionlimit(10000)

import flatten_scripted_effects as fl  # noqa: E402

_TOKEN = re.compile(r'"[^"\n]*"|[{}]|[<>!=?]+|[^\s{}=<>!?"]+')
_TOP = re.compile(r"^[A-Za-z_][A-Za-z0-9_.:]*\s*=\s*\{", re.M)
_PARAM = re.compile(r"\$([A-Za-z0-9_]+)(?:\|([^$]*))?\$")


# The largest deployed size seen to load a player's game, and the smallest seen to hang it (2026-12-21), in tokens.
LOADED = 222_800_000
HUNG = 229_700_000
BUDGET = 210_000_000

FIX = (
    "A parameterized effect's whole body is counted everywhere it is reached, so a big one called from a few others is\n"
    "copied hundreds of times. `python3 scripts/analysis/expansion_cost.py --deployed --top 20` names the biggest. Move\n"
    "the part of the body that uses no $PARAM$ to an effect of its own, or pass the literal on in a local variable\n"
    "(docs/guides/scripting_best_practices.md, \"Keep a big body out of an effect that takes parameters\")."
)


class Expansion:
    """The mod's script expanded as the model has it: each root's size, and what each parameterized effect adds."""

    def __init__(self, files: dict[str, str]) -> None:
        self.bodies: dict[str, str] = {}
        source: dict[str, str] = {}
        for rel, text in files.items():
            if Path(rel).parent != fl.EFFECTS_DIR:
                continue
            masked = fl.mask(text)
            for top in _TOP.finditer(masked):
                name = top.group(0).split("=")[0].strip()
                if name not in self.bodies:
                    self.bodies[name] = fl.without_comments(text[top.end():fl.close_brace(masked, top.end() - 1)])
                    source[name] = Path(rel).as_posix()
        self.param = {name for name, body in self.bodies.items() if "$" in body}
        self.sizes: dict[tuple, int] = {}
        self._parts: dict[tuple, tuple[int, Counter]] = {}
        self._flat = {name: self._flat_size(self.bodies[name]) for name in self.param}
        self._names = {name: {m.group(1) for m in _PARAM.finditer(self.bodies[name])} for name in self.param}
        roots = {(source[name], name): self._read(body) for name, body in self.bodies.items() if name not in self.param}
        roots.update({(Path(rel).as_posix(), ""): self._read(fl.without_comments(text)) for rel, text in files.items()
                      if Path(rel).parent != fl.EFFECTS_DIR})
        self._roots = roots
        self.roots = {key: own + sum(self._size(call) * n for call, n in calls.items())
                      for key, (own, calls) in roots.items()}
        self.total = sum(self.roots.values())

    def _flat_size(self, body: str) -> int | None:
        """The tokens of a body that calls no parameterized effect, whatever its arguments (each one token, every one
        given); None where a call, or a key an argument builds, needs the body read with its arguments in place."""
        toks = _TOKEN.findall(_PARAM.sub("$", body))
        for i, tok in enumerate(toks):
            if tok in self.param:
                return None
            if "$" in tok and i + 2 < len(toks) and toks[i + 1] == "=" and toks[i + 2] in ("yes", "{"):
                return None
        return len(toks)

    def _read(self, raw: str) -> tuple[int, Counter]:
        """(tokens of its own, calls of parameterized effects) of a piece of script."""
        toks, own, calls, i = _TOKEN.findall(raw), 0, Counter(), 0
        while i < len(toks):
            tok = toks[i]
            if tok in self.param and i + 2 < len(toks) and toks[i + 1] == "=" and toks[i + 2] in ("yes", "{"):
                if toks[i + 2] == "yes":
                    args, j = (), i + 3
                else:
                    level, j = 0, i + 2
                    while True:
                        level += toks[j] == "{"
                        level -= toks[j] == "}"
                        j += 1
                        if level == 0:
                            break
                    args = tuple(toks[i + 3:j - 1])
                calls[tok, args] += 1
                i = j
            else:
                own += 1
                i += 1
        return own, calls

    def _size(self, call: tuple) -> int:
        if call in self.sizes:
            return self.sizes[call]
        self.sizes[call] = 0  # a recursive call adds nothing
        name, args = call
        given = dict(zip(args[0::3], args[2::3]))
        if self._flat[name] is not None and self._names[name] <= given.keys():
            part = (self._flat[name], Counter())
        else:
            part = self._read(_PARAM.sub(lambda m: given.get(m.group(1), m.group(2) or ""), self.bodies[name]))
        self._parts[call] = part
        self.sizes[call] = part[0] + sum(self._size(c) * n for c, n in part[1].items())
        return self.sizes[call]

    def effects(self) -> dict[str, tuple[int, int]]:
        """Each parameterized effect: (tokens its own lines add over all its copies, copies)."""
        order, seen = [], set()

        def visit(call: tuple) -> None:
            if call not in seen:
                seen.add(call)
                for c in self._parts[call][1]:
                    visit(c)
                order.append(call)

        copies: Counter = Counter()
        for _, calls in self._roots.values():
            copies.update(calls)
        for call in list(copies):
            visit(call)
        out: dict[str, tuple[int, int]] = {}
        for call in reversed(order):  # callers before the effects they call
            own, calls = self._parts[call]
            for c, n in calls.items():
                copies[c] += n * copies[call]
            tokens, count = out.get(call[0], (0, 0))
            out[call[0]] = (tokens + own * copies[call], count + copies[call])
        return out


def cost(files: dict[str, str]) -> tuple[int, int]:
    """(tokens expanded at load, distinct parameterized expansions)."""
    found = Expansion(files)
    return found.total, len(found.sizes)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--deployed", action="store_true", help="count after the deploy step's flattening")
    ap.add_argument("--top", type=int, default=0, metavar="N", help="also list the N biggest pieces, two ways")
    ap.add_argument("--check", action="store_true", help="count as --deployed does; exit 1 past the budget")
    args = ap.parse_args(argv)
    flat = fl.Flattener()
    if args.deployed or args.check:
        flat.run()
    found = Expansion(flat.files)
    print(f"{found.total:,} tokens expanded at load; {len(found.sizes):,} distinct parameterized expansions "
          f"(budget {BUDGET:,}; {LOADED:,} is the largest seen to load, {HUNG:,} hung).")
    if args.top:
        print("\nWhere it stands (an effect with no parameter, or a file), with everything it calls:")
        for (path, name), tokens in sorted(found.roots.items(), key=lambda r: -r[1])[:args.top]:
            print(f"  {tokens:>12,}  {name or path}")
        print("\nWhat it is (a parameterized effect's own lines, over all its copies):")
        for name, (tokens, copies) in sorted(found.effects().items(), key=lambda r: -r[1][0])[:args.top]:
            print(f"  {tokens:>12,}  {name}  x{copies:,}")
    if args.check and found.total > BUDGET:
        print("\n" + FIX)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
