#!/usr/bin/env python3
"""Sort every scripted effect the mod defines by how it could leave the count.

`scripted_effect_budget.py` counts the effects against the line a player's game hangs at; this ranks the ways to get
under it. Each effect lands in the first class that fits:

- `override`   — the name is vanilla's as well, so the mod's copy replaces vanilla's and frees nothing.
- `dead`       — no runtime file names it outside its own definition, and no `$X$`-built name could reach it.
- `dynamic`    — reached only through a name built from a `$PARAM$` (`te_x_$KEY$`): kept, but worth a look.
- `wrapper`    — its body is one call to another scripted effect; its callers can call that effect directly.
- `single`     — called from exactly one place; inlining it there removes it.
- `debug`      — lives in a debug file, or has `debug` in its name.
- `multi`      — everything else.

`--near` also groups effects whose bodies have the same shape once identifiers and numbers are abstracted: each such
group is a candidate for one parameterized effect.

    python3 scripts/analysis/scripted_effect_inventory.py            # summary by class and file
    python3 scripts/analysis/scripted_effect_inventory.py --json out.json
    python3 scripts/analysis/scripted_effect_inventory.py --near     # near-duplicate families
"""
from __future__ import annotations

import argparse
import bisect
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scripted_effect_budget import EFFECTS_DIR, _EXTENDS, definitions, strip  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]
RUNTIME_DIRS = ("common", "events", "gui")
_WORD = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*")
_CALL = re.compile(r"(?<![\w$.:])([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(yes\b|\{)")
_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def vanilla_effect_names() -> set[str]:
    """Names vanilla's scripted effects define, from the committed snapshot."""
    names: set[str] = set()
    snap = REPO_ROOT / "vanilla_parsed" / "common"
    for path in snap.glob("*scripted_effects*.json"):
        try:
            data = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(data, dict):
            for value in data.values():
                if isinstance(value, dict):
                    names.update(value)
            names.update(k for k in data if not k.startswith("_"))
    return names


def top_level_spans(text: str) -> list[tuple[str, int, int]]:
    """(name, start, end) of each top-level block in stripped text."""
    spans, depth, name, start = [], 0, None, 0
    for match in re.finditer(r"[{}]|([A-Za-z_@][A-Za-z0-9_:.\-@]*)\s*=\s*(?=\{)", text):
        token = match.group(0)
        if token == "{":
            depth += 1
        elif token == "}":
            depth -= 1
            if depth == 0 and name is not None:
                spans.append((name, start, match.end()))
                name = None
        elif depth == 0:
            name, start = match.group(1), match.start()
    return spans


def _block_end(text: str, open_pos: int) -> int:
    depth = 0
    for i in range(open_pos, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    return len(text)


def _args(block: str) -> dict[str, str]:
    """The depth-one `KEY = value` pairs of a call's block."""
    out, depth = {}, 0
    for m in re.finditer(r"[{}]|([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([A-Za-z0-9_$.:@\-]+)", block):
        if m.group(0) == "{":
            depth += 1
        elif m.group(0) == "}":
            depth -= 1
        elif depth == 0:
            out[m.group(1)] = m.group(2)
    return out


_PARAM = re.compile(r"\$([A-Za-z0-9_]+)(?:\|[^$]*)?\$")


def load() -> dict:
    defs: dict[str, dict] = {}
    for path in sorted((REPO_ROOT / EFFECTS_DIR).glob("*.txt")):
        for name, body in definitions(path.read_text(encoding="utf-8-sig", errors="replace")):
            if name.startswith(_EXTENDS):
                continue
            defs.setdefault(name, {"file": path.name, "body": body})

    refs: dict[str, list[tuple[str, str, str]]] = collections.defaultdict(list)  # name -> (file, entity, kind)
    dyn_calls: list[tuple[str, str, str]] = []           # (file, entity, pattern) for `x_$P$ = yes` calls
    literal_args: dict[tuple[str, str], set[str]] = collections.defaultdict(set)   # (effect, KEY) -> values
    passed: dict[tuple[str, str], set[tuple[str, str]]] = collections.defaultdict(set)  # (callee, KEY) <- (caller, P)
    for root in RUNTIME_DIRS:
        for path in sorted((REPO_ROOT / root).rglob("*")):
            if path.suffix not in (".txt", ".gui") or not path.is_file():
                continue
            rel = str(path.relative_to(REPO_ROOT))
            text = strip(path.read_text(encoding="utf-8-sig", errors="replace"))
            spans = top_level_spans(text)

            starts = [a for _, a, _ in spans]

            def entity_at(pos: int) -> str:
                i = bisect.bisect_right(starts, pos) - 1
                return spans[i][0] if i >= 0 and pos < spans[i][2] else "<top>"

            calls = {}
            for m in _CALL.finditer(text):
                calls[m.start(1)] = m
            for m in re.finditer(r"(?<![\w$.:])([A-Za-z0-9_]*\$[A-Za-z0-9_$|]*)\s*=\s*(?:yes\b|\{)", text):
                if re.search(r"[a-z]", _PARAM.sub("", m.group(1))):
                    dyn_calls.append((rel, entity_at(m.start()), m.group(1)))
            for match in _WORD.finditer(text):
                word = match.group(0)
                if "$" in word or word not in defs:
                    continue
                pos = match.start()
                entity = entity_at(pos)
                if rel == f"{EFFECTS_DIR}/{defs[word]['file']}" and entity == word:
                    continue  # its own definition, or recursion
                call = calls.get(pos)
                refs[word].append((rel, entity, "call" if call else "other"))
                if call and call.group(2) == "{":
                    brace = text.index("{", call.end(1))
                    for key, value in _args(text[brace + 1:_block_end(text, brace)]).items():
                        inner = _PARAM.fullmatch(value)
                        if inner:
                            passed[(word, key)].add((entity, inner.group(1)))
                        elif "$" not in value:
                            literal_args[(word, key)].add(value)

    # Values a parameter can take, through calls that pass a caller's own parameter on.
    values = {k: set(v) for k, v in literal_args.items()}
    for _ in range(8):
        changed = False
        for target, sources in passed.items():
            for src in sources:
                new = values.get(src, set()) - values.get(target, set())
                if new:
                    values.setdefault(target, set()).update(new)
                    changed = True
        if not changed:
            break

    unresolved = []
    for rel, entity, pattern in dyn_calls:
        params = _PARAM.findall(pattern)
        options = [sorted(values.get((entity, p), ())) for p in params]
        if not all(options) or len(params) > 3:
            unresolved.append(pattern)
            continue
        names = [pattern]
        for p, opts in zip(params, options):
            names = [re.sub(r"\$" + p + r"(?:\|[^$]*)?\$", o, n) for n in names for o in opts][:5000]
        for n in names:
            if n in defs and n != entity:
                refs[n].append((rel, entity, "dispatch"))

    regexes = []
    for pat in set(unresolved) | {d[2] for d in dyn_calls}:
        parts = _PARAM.split(pat)[::2]
        regexes.append((pat, re.compile("^" + "[A-Za-z0-9_]+".join(map(re.escape, parts)) + "$")))
    return {"defs": defs, "refs": refs, "regexes": regexes}


def classify(data: dict) -> dict[str, dict]:
    defs, refs, regexes = data["defs"], data["refs"], data["regexes"]
    vanilla = vanilla_effect_names()
    out = {}
    for name, info in defs.items():
        r = refs.get(name, [])
        dyn = [pat for pat, rx in regexes if rx.match(name)]
        # A name a built call could spell is only "dynamic" when nothing else reaches it.
        body_calls = [m.group(1) for m in _CALL.finditer(info["body"])]
        body_words = _IDENT.findall(info["body"])
        sites = {(f, e) for f, e, _ in r}
        if name in vanilla:
            cls = "override"
        elif not r and not dyn:
            cls = "dead"
        elif not r or all(k == "other" for _, _, k in r):
            cls = "dynamic"
        elif not dyn and len(body_calls) == 1 and body_calls[0] in defs and len(body_words) <= 40 and "if" not in body_words:
            cls = "wrapper"
        elif len(sites) == 1 and not dyn and all(k == "dispatch" for _, _, k in r):
            cls = "dispatched"
        elif len(sites) == 1 and not dyn and len(r) == 1 and r[0][2] == "call":
            cls = "single"
        elif len(sites) == 1 and not dyn and all(k == "call" for _, _, k in r):
            cls = "single_site"
        elif "debug" in name or "debug" in info["file"]:
            cls = "debug"
        else:
            cls = "multi"
        out[name] = {"file": info["file"], "class": cls, "sites": len(sites), "refs": len(r),
                     "tokens": len(body_words), "dynamic_via": dyn[:3],
                     "kinds": dict(collections.Counter(k for _, _, k in r)), "callers": sorted({f"{f}:{e}" for f, e in sites})[:5]}
    return out


def near_families(defs: dict[str, dict], min_tokens: int = 10) -> list[tuple[int, list[str]]]:
    """Groups of effects in one file whose bodies are the same once every identifier and number is abstracted."""
    groups: dict[tuple, list[str]] = collections.defaultdict(list)
    keep = {"yes", "no", "if", "else", "else_if", "limit", "value", "name", "multiplier", "add", "this", "root",
            "prev", "scope", "owner", "NOT", "OR", "AND", "always"}
    for name, info in defs.items():
        toks = re.findall(r"[A-Za-z_@$][A-Za-z0-9_:.@$]*|-?\d+(?:\.\d+)?|[{}=<>!]+|\S", info["body"])
        if len(toks) < min_tokens:
            continue
        shape = tuple(t if t in keep or not re.match(r"[A-Za-z_@$\d-]", t) else
                      ("N" if re.match(r"-?\d", t) else "I") for t in toks)
        groups[(info["file"], shape)].append(name)
    out = []
    for _, names in groups.items():
        if len(names) >= 2:
            out.append((len(names) - 1, sorted(names)))
    return sorted(out, key=lambda x: -x[0])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", help="write the per-effect table to this path")
    ap.add_argument("--near", action="store_true", help="list near-duplicate families")
    ap.add_argument("--top", type=int, default=25)
    args = ap.parse_args(argv)

    data = load()
    table = classify(data)
    by_class = collections.Counter(v["class"] for v in table.values())
    print(f"Scripted effects: {len(table):,}")
    for cls, n in by_class.most_common():
        print(f"  {cls:9} {n:5,}")
    for cls in ("dead", "wrapper", "single", "single_site", "dispatched", "dynamic", "debug"):
        files = collections.Counter(v["file"] for v in table.values() if v["class"] == cls)
        print(f"\n{cls} by file: " + ", ".join(f"{f} {n}" for f, n in files.most_common(12)))
    if args.near:
        fams = near_families({n: data["defs"][n] for n in table})
        print(f"\nNear-duplicate shapes: {len(fams)} groups, {sum(s for s, _ in fams):,} effects foldable")
        for saved, names in fams[: args.top]:
            print(f"  -{saved:3}  {names[0]} … {names[-1]}  ({len(names)})")
    if args.json:
        Path(args.json).write_text(json.dumps(table, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
