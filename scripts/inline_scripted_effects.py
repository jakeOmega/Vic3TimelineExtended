#!/usr/bin/env python3
"""Inline scripted effects into their callers and delete their definitions, to bring the effect count down.

A player's game hangs on load past about 8,190 scripted effects (`scripted_effect_budget.py`). A helper called from
one place, or a wrapper whose body is one call, costs one effect and buys only a name. This tool puts the helper's
body where it is called, with each `$PARAM$` replaced by what that call passes, and deletes the definition. The
engine expands a scripted effect in place, so the script runs the same.

Each call must stand on a line of its own (`name = yes`, or `name = { K = v ... }` with only plain `K = v` pairs),
and every parameter the body uses must be passed. The definition's header comment moves above the inlined body.
An effect in or called from an AUTO-GENERATED file is refused: the generator would write it back. Anything the tool
cannot do safely it skips and reports.

    python3 scripts/inline_scripted_effects.py NAME [NAME ...]         # inline these
    python3 scripts/inline_scripted_effects.py --from-file names.txt   # one name per line
    python3 scripts/inline_scripted_effects.py --dry-run NAME          # report only
    python3 scripts/inline_scripted_effects.py --max-calls 3 NAME      # allow up to 3 call sites (wrappers)
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
EFFECTS_DIR = REPO_ROOT / "common" / "scripted_effects"
RUNTIME_DIRS = ("common", "events", "gui")
GENERATED = re.compile(r"AUTO-GENERATED|do not edit manually", re.I)
_PARAM = re.compile(r"\$([A-Za-z0-9_]+)\$")


def mask(text: str) -> str:
    """`text` with every comment and the inside of every quoted string blanked, same length, newlines kept."""
    out, i, n = list(text), 0, len(text)
    while i < n:
        c = text[i]
        if c == '"':
            j = text.find('"', i + 1)
            nl = text.find("\n", i + 1)
            if j == -1 or (nl != -1 and nl < j):
                j = nl if nl != -1 else n
            for k in range(i + 1, j):
                out[k] = " "
            i = j + 1
        elif c == "#":
            j = text.find("\n", i)
            j = n if j == -1 else j
            for k in range(i, j):
                out[k] = " "
            i = j
        else:
            i += 1
    return "".join(out)


_BRACE = re.compile(r"[{}]")


def close_brace(masked: str, open_pos: int) -> int:
    depth = 0
    for m in _BRACE.finditer(masked, open_pos):
        if m.group() == "{":
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                return m.start()
    raise ValueError("unbalanced braces")


def line_start(text: str, pos: int) -> int:
    return text.rfind("\n", 0, pos) + 1


def line_end(text: str, pos: int) -> int:
    j = text.find("\n", pos)
    return len(text) if j == -1 else j


class Skip(Exception):
    pass


class Tree:
    def __init__(self) -> None:
        self.files: dict[Path, str] = {}
        for root in RUNTIME_DIRS:
            for path in sorted((REPO_ROOT / root).rglob("*")):
                if path.suffix in (".txt", ".gui") and path.is_file():
                    self.files[path] = path.read_text(encoding="utf-8-sig")
        self.dirty: set[Path] = set()
        self._masks: dict[Path, str] = {}
        # Every name built from a parameter in call position (`te_x_$DO$ = ...`) or passed as a value: an effect
        # such a name could spell is reached in a way this tool cannot rewrite.
        self.built: list[re.Pattern] = []
        seen = set()
        for path in self.files:
            for m in re.finditer(r"([A-Za-z0-9_]*\$[A-Za-z0-9_|]+\$[A-Za-z0-9_$|]*)\s*=\s*(?:yes\b|\{)",
                                 self.masked(path)):
                token = m.group(1)
                if token in seen:
                    continue
                seen.add(token)
                # `$DO$ = yes` alone: its callers pass the name as a value, which find_calls sees and refuses.
                if not re.sub(r"\$[A-Za-z0-9_|]+\$", "", token).strip("_"):
                    continue
                parts = re.split(r"\$[A-Za-z0-9_|]+\$", token)
                self.built.append(re.compile("^" + "[A-Za-z0-9_]+".join(map(re.escape, parts)) + "$"))

    def masked(self, path: Path) -> str:
        if path not in self._masks:
            self._masks[path] = mask(self.files[path])
        return self._masks[path]

    def set(self, path: Path, text: str) -> None:
        self.files[path] = text
        self._masks.pop(path, None)
        self.dirty.add(path)

    def write(self) -> None:
        for path in sorted(self.dirty):
            path.write_text("﻿" + self.files[path], encoding="utf-8")

    def generated(self, path: Path) -> bool:
        return bool(GENERATED.search(self.files[path][:3000]))

    def find_definition(self, name: str) -> tuple[Path, int, int, int]:
        """(file, start of the definition's line, its `{`, its `}`)."""
        rx = re.compile(r"^" + re.escape(name) + r"\s*=\s*\{", re.M)
        hits = []
        for path in EFFECTS_DIR.glob("*.txt"):
            if name not in self.files.get(path, ""):
                continue
            for m in rx.finditer(self.masked(path)):
                hits.append((path, m.start(), m.end() - 1))
        if len(hits) != 1:
            raise Skip(f"{len(hits)} definitions")
        path, start, brace = hits[0]
        return path, start, brace, close_brace(self.masked(path), brace)

    def find_calls(self, name: str) -> list[tuple[Path, re.Match]]:
        rx = re.compile(r"(?<![\w$.:@])" + re.escape(name) + r"(?![\w$])")
        out = []
        for path, text in self.files.items():
            if name not in text:
                continue
            for m in rx.finditer(self.masked(path)):
                out.append((path, m))
        return out


def parse_args(block_raw: str, block_masked: str) -> dict[str, str]:
    """The `K = v` pairs of a call's block; refuse anything else in it."""
    args: dict[str, str] = {}
    pos = 0
    pair = re.compile(r'\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*("[^"\n]*"|[^\s{}"]+)')
    while True:
        rest = block_masked[pos:]
        if not rest.strip():
            return args
        m = pair.match(block_masked, pos)
        if not m:
            raise Skip("call block is not plain K = v pairs")
        key = m.group(1)
        value = block_raw[m.start(2):m.end(2)]
        if key in args:
            raise Skip(f"argument {key} given twice")
        args[key] = value
        pos = m.end()


def dedent(lines: list[str]) -> list[str]:
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    widths = [len(ln) - len(ln.lstrip("\t")) for ln in lines if ln.strip()]
    cut = min(widths) if widths else 0
    return [ln[cut:] if ln.strip() else "" for ln in lines]


def header_comment(text: str, def_line: int) -> tuple[int, list[str]]:
    """(start of the comment block directly above a definition, its lines)."""
    start, lines = def_line, []
    while start > 0:
        prev = line_start(text, start - 1)
        line = text[prev:start - 1]
        if line.strip().startswith("#") and not re.match(r"#\s*[-=*#~]{4,}", line.strip()):
            lines.insert(0, line.strip())
            start = prev
        else:
            break
    return start, lines


def inline(tree: Tree, name: str, max_calls: int, dry_run: bool) -> str:
    def_path, def_line, brace, close = tree.find_definition(name)
    if any(rx.match(name) for rx in tree.built):
        raise Skip("a name built from a parameter could reach it")
    if tree.generated(def_path):
        raise Skip(f"defined in generated {def_path.name}")
    text = tree.files[def_path]
    body = text[brace + 1:close]
    if re.search(r"(?<![\w$.:@])" + re.escape(name) + r"(?![\w$])", mask(body)):
        raise Skip("recursive")
    calls = [(p, m) for p, m in tree.find_calls(name) if not (p == def_path and def_line <= m.start() <= close)]
    if not calls:
        raise Skip("no call sites")
    if len(calls) > max_calls:
        raise Skip(f"{len(calls)} call sites")
    params = set(_PARAM.findall(body))
    if "$" in _PARAM.sub("", body):
        raise Skip("body has a $ that is not a plain $PARAM$")
    head_start, header = header_comment(text, def_line)
    body_lines = dedent(body.split("\n"))
    if len(body_lines) == 1:
        body_lines = [body_lines[0].strip()]
    # A body written on the definition's own line (`x = { a = yes }`) dedents to one line.
    plans = []
    for path, m in calls:
        if tree.generated(path):
            raise Skip(f"called from generated {path.name}")
        ftext, fmask = tree.files[path], tree.masked(path)
        after = re.compile(r"\s*=\s*(yes\b|\{)").match(fmask, m.end())
        if not after:
            raise Skip(f"named but not called in {path.relative_to(REPO_ROOT)}")
        if after.group(1) == "yes":
            end, args = after.end(), {}
        else:
            ob = after.end() - 1
            cb = close_brace(fmask, ob)
            args = parse_args(ftext[ob + 1:cb], fmask[ob + 1:cb])
            end = cb + 1
        missing = params - set(args)
        if missing:
            raise Skip(f"call passes no {', '.join(sorted(missing))}")
        ls, le = line_start(ftext, m.start()), line_end(ftext, end)
        prefix, suffix = ftext[ls:m.start()], fmask[end:le]
        if prefix.strip() or suffix.strip():
            raise Skip(f"call shares its line in {path.relative_to(REPO_ROOT)}:{ftext.count(chr(10), 0, ls) + 1}")
        plans.append((path, m.start(), end, ls, le, prefix, args))
    if dry_run:
        return f"would inline into {len(plans)} site(s)"

    # Inline, last position first within a file so earlier offsets hold.
    for path, start, end, ls, le, indent, args in sorted(plans, key=lambda p: (str(p[0]), -p[1])):
        ftext = tree.files[path]
        new_lines = [_PARAM.sub(lambda mm: args[mm.group(1)], ln) for ln in body_lines]
        block = (header if len(plans) == 1 else []) + new_lines
        trailing = ftext[end:le]
        if block:
            rendered = "\n".join((indent + ln) if ln else "" for ln in block)
            rendered = rendered.rstrip() + trailing.rstrip()
            ftext = ftext[:ls] + rendered + ftext[le:]
        else:
            cut_end = le + 1 if le < len(ftext) else le
            ftext = ftext[:ls] + ftext[cut_end:]
        tree.set(path, ftext)

    # Delete the definition and its header comment, and one blank line left between neighbours.
    text = tree.files[def_path]
    _, def_line, brace, close = tree.find_definition(name)
    head_start, _ = header_comment(text, def_line)
    end = line_end(text, close)
    end = end + 1 if end < len(text) else end
    before = text[:head_start]
    after_text = text[end:]
    if before.endswith("\n\n") and after_text.startswith("\n"):
        after_text = after_text[1:]
    elif not before and after_text.startswith("\n"):
        after_text = after_text[1:]
    tree.set(def_path, before + after_text)
    return f"inlined into {len(plans)} site(s)"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*")
    ap.add_argument("--from-file")
    ap.add_argument("--max-calls", type=int, default=1)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    names = list(args.names)
    if args.from_file:
        names += [ln.strip() for ln in Path(args.from_file).read_text().splitlines() if ln.strip()]
    tree = Tree()
    done = skipped = 0
    for name in names:
        try:
            msg = inline(tree, name, args.max_calls, args.dry_run)
            done += 1
            print(f"ok    {name}: {msg}")
        except Skip as why:
            skipped += 1
            print(f"skip  {name}: {why}")
    if not args.dry_run:
        tree.write()
    print(f"{done} inlined, {skipped} skipped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
