#!/usr/bin/env python3
"""Mechanical verifier for a rewrite of localization text (issue #2459, "The verifier", part 1).

    python3 scripts/analysis/loc_rewrite_diff.py [--base origin/main] [--keys FILE | --key SUBSTR] [--json] [--no-fail]

Compares every English loc value changed against `--base` (read with `git show`) with the working tree, matching
keys by name across all `localization/english/*_l_english.yml` files, so a key that moved between files is
compared like any other. For each changed key it extracts, as multisets, what a rewrite must keep or consciously
change:

  data-expression  `[ ... ]` that is not a bare concept link, whitespace stripped (ScriptValue calls, variables)
  concept          `[concept_x]`, `[Concept('concept_x', ...)]` (and `Glossary('x', ...)`): the key
  splice           `$WORD$`
  digit            a number outside brackets and splices (`25`, `0.5`, `10%` records 10)
  quoted-name      text inside '...' or \\"...\\" outside brackets
  number-word      half, quarter, twice, ... (soft: reported only when no digit was added)

Text-format tags (`#b`, `#v`, `#!`), `@icon!` and `\\n` are ignored. A token appearing twice before and once
after is one dropped. Dropped tokens are FINDINGS (exit 1, unless --no-fail); added tokens, and a number word
that vanished with no digit in its place, are NOTES that the rewrite's report must account for. Keys added or
removed are not compared.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from mod_state import split_loc_line  # noqa: E402

LOC_DIR = "localization/english"
LOC_SUFFIX = "_l_english.yml"

KINDS = ("data-expression", "concept", "splice", "digit", "quoted-name", "number-word")

_TAG = re.compile(r"#(?:!|[A-Za-z_]\w*)")
_ICON = re.compile(r"@[\w.\-]+!")
_SPLICE = re.compile(r"\$([^$\s|]+)(?:\|[^$]*)?\$")
_BARE_CONCEPT = re.compile(r"^[a-z_]\w*(?:\|[^\]]*)?$")
_CONCEPT_CALL = re.compile(r"^(?:Concept|Glossary)\(\\?[\"']([^\"'\\]+)\\?[\"']")
_NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
_QUOTE_SINGLE = re.compile(r"(?<![\w'])'([^'\n]+)'(?![\w'])")
_QUOTE_ESCAPED = re.compile(r'\\"(.+?)\\"')
_NUMBER_WORDS = re.compile(
    r"\b(half|halves|halved|quarter|quarters|third|thirds|fifth|fifths|tenth|tenths|twice|thrice|"
    r"double|doubles|doubled|doubling|triple|tripled|tripling|quadruple|quadrupled)\b",
    re.IGNORECASE,
)


def _brackets(text: str) -> tuple[list[str], str]:
    """Every top-level `[...]` (nesting counted) and the text with each replaced by a space."""
    found: list[str] = []
    out: list[str] = []
    depth = 0
    start = 0
    for i, c in enumerate(text):
        if c == "[":
            if depth == 0:
                start = i
            depth += 1
        elif c == "]" and depth:
            depth -= 1
            if depth == 0:
                found.append(text[start + 1 : i])
                out.append(" ")
        elif depth == 0:
            out.append(c)
    if depth:  # unclosed: keep the tail as plain text
        out.append(text[start:])
    return found, "".join(out)


def tokens(value: str) -> dict[str, Counter]:
    """The multisets of one loc value, by kind."""
    result: dict[str, Counter] = {k: Counter() for k in KINDS}
    exprs, rest = _brackets(value)
    for expr in exprs:
        norm = re.sub(r"\s+", "", expr)
        call = _CONCEPT_CALL.match(norm)
        if call:
            result["concept"][call.group(1)] += 1
        elif _BARE_CONCEPT.match(norm):
            result["concept"][norm.split("|", 1)[0]] += 1
        else:
            result["data-expression"][norm] += 1
    for m in _SPLICE.finditer(rest):
        result["splice"][m.group(1)] += 1
    rest = _SPLICE.sub(" ", rest)
    rest = _ICON.sub(" ", rest)
    rest = _TAG.sub(" ", rest)
    rest = rest.replace("\\n", " ")
    for pattern in (_QUOTE_ESCAPED, _QUOTE_SINGLE):
        for m in pattern.finditer(rest):
            result["quoted-name"][re.sub(r"\s+", " ", m.group(1).strip())] += 1
        rest = pattern.sub(" ", rest)
    for m in _NUMBER.finditer(rest):
        result["digit"][m.group(0).replace(",", "")] += 1
    for m in _NUMBER_WORDS.finditer(rest):
        result["number-word"][m.group(1).lower()] += 1
    return result


def diff_values(old: str, new: str) -> list[dict]:
    """Items dropped or added between two values: {"change", "kind", "token", "severity"}."""
    a, b = tokens(old), tokens(new)
    items = []
    for kind in KINDS:
        dropped, added = a[kind] - b[kind], b[kind] - a[kind]
        if kind == "number-word":
            if sum(b["digit"].values()) > sum(a["digit"].values()) or (b["digit"] - a["digit"]):
                continue  # a numeral took the word's place
            added = Counter()
        for change, counter in (("dropped", dropped), ("added", added)):
            for token, n in sorted(counter.items()):
                for _ in range(n):
                    severity = "finding" if change == "dropped" and kind != "number-word" else "note"
                    items.append({"change": change, "kind": kind, "token": token, "severity": severity})
    return items


def parse_text(text: str) -> dict[str, str]:
    out = {}
    for line in text.lstrip("﻿").splitlines():
        parsed = split_loc_line(line + "\n")
        if parsed:
            out[parsed[0]] = parsed[1]
    return out


def merge_texts(texts) -> dict[str, str]:
    """Key -> value over several files' text; a key's later file wins."""
    merged: dict[str, str] = {}
    for text in texts:
        merged.update(parse_text(text))
    return merged


def read_dir(root: Path) -> dict[str, str]:
    paths = sorted(Path(root, LOC_DIR).rglob("*" + LOC_SUFFIX))
    return merge_texts(p.read_text(encoding="utf-8-sig") for p in paths)


def _git(*argv: str) -> str:
    return subprocess.run(["git", *argv], cwd=REPO, check=True, text=True, capture_output=True,
                          encoding="utf-8").stdout


def read_ref(ref: str) -> dict[str, str]:
    names = [n for n in _git("ls-tree", "-r", "--name-only", ref, "--", LOC_DIR).splitlines()
             if n.endswith(LOC_SUFFIX)]
    return merge_texts(_git("show", f"{ref}:{n}") for n in sorted(names))


def compare(old: dict[str, str], new: dict[str, str], keys=None, substr: str | None = None) -> dict[str, list[dict]]:
    """Per changed key present on both sides, its items (omitted when the value changed but no token did)."""
    out = {}
    for key in sorted(old.keys() & new.keys()):
        if old[key] == new[key]:
            continue
        if keys is not None and key not in keys:
            continue
        if substr and substr not in key:
            continue
        items = diff_values(old[key], new[key])
        if items:
            out[key] = items
    return out


def render(results: dict[str, list[dict]]) -> list[str]:
    lines = []
    for key, items in results.items():
        for it in items:
            lines.append(f"{key}: {it['change']} {it['kind']}: {it['token']}")
    return lines


def summarize(results: dict[str, list[dict]]) -> tuple[int, int]:
    items = [it for v in results.values() for it in v]
    return (sum(1 for i in items if i["severity"] == "finding"),
            sum(1 for i in items if i["severity"] == "note"))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", default="origin/main", help="git ref of the old text (default origin/main)")
    parser.add_argument("--keys", type=Path, help="file of keys, one per line, to restrict to")
    parser.add_argument("--key", help="only keys containing this substring")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--no-fail", action="store_true", help="exit 0 even with findings")
    args = parser.parse_args(argv)
    keys = None
    if args.keys:
        keys = {ln.strip() for ln in args.keys.read_text(encoding="utf-8").splitlines() if ln.strip()}
    old, new = read_ref(args.base), read_dir(REPO)
    results = compare(old, new, keys, args.key)
    findings, notes = summarize(results)
    if args.json:
        print(json.dumps({"base": args.base, "findings": findings, "notes": notes, "keys": results},
                         indent=1, ensure_ascii=False))
    else:
        for line in render(results):
            print(line)
        changed = sum(1 for k in old.keys() & new.keys() if old[k] != new[k])
        print(f"{changed} key(s) changed against {args.base}; {findings} finding(s) (dropped), {notes} note(s) "
              f"(added / soft), {len(results)} key(s) with a difference in tokens.")
    return 1 if findings and not args.no_fail else 0


if __name__ == "__main__":
    sys.exit(main())
