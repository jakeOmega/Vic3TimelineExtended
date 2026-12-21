#!/usr/bin/env python3
"""Estimate how much script the engine expands at load: a working theory of what hangs a player's launch.

Each top-level block outside the scripted-effects folder, and each scripted effect that takes no `$PARAM$`, is read
once; a call of a parameterized effect is expanded once per distinct set of arguments, recursively. The total, in
tokens, is the figure. On 2026-12-21 `main` came to 217.67 M and loaded; a deploy that flattened plain effects into
parameterized callers came to 229.7 M (+5.5%) and hung a player's launch, and one at 222.8 M loaded
(docs/guides/scripting_best_practices.md, "The deploy step flattens one-caller effects"). Whether a hang follows this
figure is not proven. Takes a few minutes.

    python3 scripts/analysis/expansion_cost.py              # the repo as it stands
    python3 scripts/analysis/expansion_cost.py --deployed   # after the deploy step's flattening
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.setrecursionlimit(10000)

import flatten_scripted_effects as fl  # noqa: E402

_TOKEN = re.compile(r'"[^"\n]*"|[{}]|[<>!=?]+|[^\s{}=<>!?"]+')
_TOP = re.compile(r"^[A-Za-z_][A-Za-z0-9_.:]*\s*=\s*\{", re.M)
_PARAM = re.compile(r"\$([A-Za-z0-9_]+)(?:\|([^$]*))?\$")


def cost(files: dict[str, str]) -> tuple[int, int]:
    """(tokens expanded at load, distinct parameterized expansions)."""
    bodies: dict[str, str] = {}
    for rel, text in files.items():
        if Path(rel).parent != fl.EFFECTS_DIR:
            continue
        masked = fl.mask(text)
        for top in _TOP.finditer(masked):
            name = top.group(0).split("=")[0].strip()
            bodies.setdefault(name, fl.without_comments(text[top.end():fl.close_brace(masked, top.end() - 1)]))
    param = {name for name, body in bodies.items() if "$" in body}
    memo: dict[tuple, int] = {}

    def size(raw: str, depth: int = 0) -> int:
        toks, total, i = _TOKEN.findall(raw), 0, 0
        while i < len(toks):
            tok = toks[i]
            if tok in param and i + 2 < len(toks) and toks[i + 1] == "=" and toks[i + 2] in ("yes", "{"):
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
                key = (tok, args)
                if key not in memo:
                    given = dict(zip(args[0::3], args[2::3]))
                    memo[key] = 0
                    body = _PARAM.sub(lambda m: given.get(m.group(1), m.group(2) or ""), bodies[tok])
                    memo[key] = size(body, depth + 1) if depth < 30 else 0
                total += memo[key]
                i = j
            else:
                total += 1
                i += 1
        return total

    grand = sum(size(body) for name, body in bodies.items() if name not in param)
    grand += sum(size(fl.without_comments(text)) for rel, text in files.items() if Path(rel).parent != fl.EFFECTS_DIR)
    return grand, len(memo)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--deployed", action="store_true", help="count after the deploy step's flattening")
    args = ap.parse_args(argv)
    flat = fl.Flattener()
    if args.deployed:
        flat.run()
    tokens, expansions = cost(flat.files)
    print(f"{tokens:,} tokens expanded at load; {expansions:,} distinct parameterized expansions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
