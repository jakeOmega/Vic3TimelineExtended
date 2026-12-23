"""Audit for a condition written straight into a `random_list` branch's weight `modifier`.

A `random_list` branch's `modifier = { }` is a script value: it takes `add`,
`multiply`, `value`, and `if = { limit = { ... } add = N }` for a condition.
The `ai_chance` form, `modifier = { trigger = { ... } add = N }`, is not
accepted there:

    random_list = {
        30 = {
            modifier = {
                trigger = { ... }   # "Unexpected token: trigger"
                add = 15
            }
            ...
        }
    }

The engine writes `Unexpected token: trigger` to `error.log` at load and the
weight tilt is lost; nothing offline caught it before this audit
(`decolonization_events.17`, #1573). A bare trigger beside the sum
(`modifier = { add = 10 NOT = { ... } }`) is refused the same way, "Unexpected
token: NOT", and the sum then applies whatever the condition says: the custom
religion's draws logged 84 lines so (2026-12-23). So every key that sits directly in the block, or in
its `if` chain outside a `limit`, must be a script value's own word (`VALUE_KEYS`). The same block under `ai_chance` (an
option's AI weight) and under `random = { chance = ... }` (where `trigger` is
required) is valid and is never flagged: only a `modifier` whose parent is a
branch of a `random_list` is read.

Fix: `modifier = { if = { limit = { <the conditions> } add = N } }`
(`docs/guides/scripting_best_practices.md` § "`random_list` Requires Literal
Integer Weights").

The audit takes no suppression comment: the engine rejects the token in
every case. Token scan of `common/` and `events/`, so a one-line block is
seen too. `--strict` exits 1 on any flag.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from audit_common import AuditResult as _AuditResult
from audit_common import cli_main


@dataclass
class Flag:
    file: str
    line: int  # line of the refused token
    branch: str  # the random_list branch's weight key
    branch_line: int
    token: str = "trigger"


# What a weight's script value may hold. An `if` chain's blocks are read the same way; a `limit` holds triggers.
VALUE_KEYS = frozenset((
    "value", "add", "subtract", "multiply", "divide", "modulo", "min", "max", "round", "ceiling", "floor",
    "if", "else_if", "else", "limit", "desc",
))
_CHAIN = ("if", "else_if", "else")


@dataclass
class AuditResult(_AuditResult):
    flags: list[Flag] = field(default_factory=list)
    files_audited: int = 0

    @property
    def unreviewed(self) -> list[Flag]:
        """Every flag: the audit takes no suppression comment."""
        return list(self.flags)

    @property
    def exemptions(self) -> list[Flag]:
        return []


_TOKEN_RE = re.compile(r'"[^"\n]*"|[{}]|\?=|[<>!=]=?|[^\s{}<>!=?"]+')


def _tokens(text: str) -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    for line_num, raw in enumerate(text.splitlines(), 1):
        idx = raw.find("#")
        content = raw if idx < 0 else raw[:idx]
        for tok in _TOKEN_RE.findall(content):
            out.append((tok, line_num))
    return out


def _in_weight(stack: list[tuple[str | None, int]]) -> tuple[str | None, int] | None:
    """The branch whose weight the innermost open block belongs to: its `modifier`, or an `if` chain in it."""
    at = len(stack) - 1
    while at >= 0 and stack[at][0] in _CHAIN:
        at -= 1
    if at >= 2 and stack[at][0] == "modifier" and stack[at - 2][0] == "random_list":
        return stack[at - 1]
    return None


def scan_text(text: str, rel_path: str) -> list[Flag]:
    """Flag every key in a `random_list` branch's weight `modifier` that a script value can't hold."""
    toks = _tokens(text)
    flags: list[Flag] = []
    stack: list[tuple[str | None, int]] = []  # (block name, line)
    for i, (tok, line_num) in enumerate(toks):
        if tok == "{":
            name = toks[i - 2][0] if i >= 2 and toks[i - 1][0] in ("=", "?=") else None
            stack.append((name, toks[i - 2][1] if name is not None else line_num))
        elif tok == "}":
            if stack:
                stack.pop()
        elif i + 1 < len(toks) and toks[i + 1][0][0] in "=<>!?" and tok not in VALUE_KEYS:
            branch = _in_weight(stack)
            if branch is not None:
                flags.append(Flag(rel_path, line_num, branch[0] or "?", branch[1], tok))
    return flags


def scan_file(filepath: str, rel_path: str) -> list[Flag]:
    try:
        with open(filepath, encoding="utf-8-sig", errors="replace") as fh:
            return scan_text(fh.read(), rel_path)
    except OSError:
        return []


def audit(mod_state=None, mod_path: str | None = None) -> AuditResult:
    if mod_path is None:
        from path_constants import mod_path as _default
        mod_path = _default
    result = AuditResult()
    for sub in ("common", "events"):
        root_dir = os.path.join(mod_path, sub)
        if not os.path.isdir(root_dir):
            continue
        for root, _dirs, files in os.walk(root_dir):
            for fname in sorted(files):
                if not fname.endswith(".txt"):
                    continue
                abs_p = os.path.join(root, fname)
                result.files_audited += 1
                result.flags.extend(scan_file(abs_p, os.path.relpath(abs_p, mod_path)))
    result.flags.sort(key=lambda f: (f.file, f.line))
    return result


def render(result: AuditResult) -> str:
    if not result.flags:
        return (f"random_list_weight_audit: no condition loose in a random_list weight modifier "
                f"({result.files_audited} files).")
    lines = [
        f"random_list_weight_audit: {len(result.flags)} condition(s) loose in a random_list "
        "branch's weight `modifier`. The engine rejects each (\"Unexpected token\") and the sum "
        "applies without it. Write `modifier = { if = { limit = { ... } add = N } }` instead.",
    ]
    for f in result.flags:
        lines.append(f"  {f.file}:{f.line}: `{f.token}` in branch `{f.branch}` (line {f.branch_line})")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Print the flags; `--strict` exits 1 on any."""
    from path_constants import mod_path
    return cli_main(lambda args: audit(mod_path=mod_path), lambda result, args: render(result),
                    argv=argv, description=__doc__.splitlines()[0],
                    strict_help="CI mode: exit 1 on any flag.")


if __name__ == "__main__":
    raise SystemExit(main())
