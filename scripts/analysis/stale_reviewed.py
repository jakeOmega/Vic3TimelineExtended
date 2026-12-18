"""List the plain `# REVIEWED YYYY-MM-DD: why` comments that no audit reads any more (#1750).

A tagged audit fails `--strict` on a `# REVIEWED YYYY-MM-DD (tag): why` that suppresses nothing (`AuditResult.stale`).
A plain comment is shared by every audit that takes the plain form, so no one audit can say it is stale: when the flag
it suppressed is fixed, it stays, and it will hide the next regression on that line. This runs every plain-form audit
in `audit_registry` (those whose `where` is set and whose `tags` are empty or include ""), collects the exemptions
their flags carry, and prints each plain comment in the script, GUI and loc trees whose date and rationale no
exemption carries.

A comment is matched to an exemption by its date and rationale, not by its line, because several audits read a
comment on another line than the flag's (an event's opening line). Two comments with the same date and rationale
count as read if either is.

Report-only, as #1750 asks: a listed comment is a candidate to remove or to check, not an error. What it cannot see:

* `modifier_visibility_audit`, which runs only inside a reload (it reads the server's engine tables);
* readers that are not audits: `/event-balance` reads a plain comment on an event's opening line or the comment
  block above it (`server/routes_analysis.py`, `_scan_events_for_reviewed_dominance`), so those are left out here;
* tests that pin a comment by its text.

Usage::

    timeout 900 .venv/bin/python scripts/analysis/stale_reviewed.py           # the list, by file
    timeout 900 .venv/bin/python scripts/analysis/stale_reviewed.py --json    # the same as JSON
"""
from __future__ import annotations

import argparse
import contextlib
import importlib
import io
import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

import audit_registry  # noqa: E402

TREES = ("common", "events", "gui", "localization", "map_data")
# The plain form only: a tag in parentheses after the date makes it a tagged comment, which --strict already judges.
PLAIN_RE = re.compile(r"#\s*REVIEWED\s+(?P<date>\d{4}-\d{2}-\d{2})\s*:\s*(?P<rationale>.*)$")
EVENT_HEADER_RE = re.compile(r"^[A-Za-z_][\w.]*\.\d+\s*=\s*\{")
# Audits that cannot run here, and why.
NOT_RUN = {"modifier_visibility_audit": "runs only inside a reload (it reads the server's engine tables)"}


@dataclass
class Comment:
    file: str
    line: int
    date: str
    rationale: str


def plain_audits() -> list:
    return [a for a in audit_registry.AUDITS if a.where and (not a.tags or "" in a.tags)]


def plain_comments(root: str = ROOT) -> list[Comment]:
    """Every plain `# REVIEWED` comment in the trees the audits read, but those `/event-balance` reads."""
    out = subprocess.run(["git", "-C", root, "grep", "-nE", r"#\s*REVIEWED\s+[0-9-]+\s*:", "--", *TREES],
                         capture_output=True, text=True).stdout
    found = []
    lines_of: dict[str, list[str]] = {}
    for row in out.splitlines():
        rel, line, text = row.split(":", 2)
        m = PLAIN_RE.search(text)
        if not m:
            continue
        if rel.startswith("events/") and _event_balance_reads(rel, int(line), root, lines_of):
            continue
        found.append(Comment(rel, int(line), m.group("date"), _norm(m.group("rationale"))))
    return found


def _event_balance_reads(rel: str, line: int, root: str, cache: dict) -> bool:
    """The comment sits on an event's opening line or in the comment block right above one."""
    if rel not in cache:
        with open(os.path.join(root, rel), encoding="utf-8-sig", errors="replace") as fh:
            cache[rel] = fh.read().splitlines()
    lines = cache[rel]
    i = line - 1
    if EVENT_HEADER_RE.match(lines[i]):
        return True
    while i < len(lines) and lines[i].lstrip().startswith("#"):
        i += 1
    return i < len(lines) and i > line - 1 and EVENT_HEADER_RE.match(lines[i]) is not None


def _norm(text: str) -> str:
    return " ".join(text.split())


def run_audit(name: str):
    """The audit's AuditResult, from its own command line (`main`) with cli_main short-circuited: each audit builds
    what it needs the way CI runs it, and nothing is printed or written."""
    captured = []

    def capture(audit_fn, render=None, *, argv=None, add_arguments=None, aliases=(), **_):
        parser = argparse.ArgumentParser()
        parser.add_argument("--strict", *aliases, dest="strict", action="store_true")
        if add_arguments is not None:
            add_arguments(parser)
        args = parser.parse_args([])
        args.strict = False
        captured.append(audit_fn(args))
        return 0

    module = importlib.import_module(name)
    entry = getattr(module, "main", None) or getattr(module, "_main")
    saved_argv = sys.argv
    sys.argv = [f"{name}.py"]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            original = module.cli_main
            module.cli_main = capture
            try:
                entry()
            finally:
                module.cli_main = original
    finally:
        sys.argv = saved_argv
    if not captured:
        raise RuntimeError(f"{name}: its command line never called cli_main")
    return captured[0]


def consumed(results) -> set[tuple[str, str]]:
    out = set()
    for result in results:
        for flag in result.exemptions:
            ex = flag.exemption or {}
            if ex.get("tag", "") == "" and ex.get("date"):
                out.add((ex["date"], _norm(ex.get("rationale", ""))))
    return out


def stale(comments: list[Comment], read: set[tuple[str, str]]) -> list[Comment]:
    return [c for c in comments if (c.date, c.rationale) not in read]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--json", action="store_true", help="print the list as JSON")
    args = parser.parse_args(argv)
    os.chdir(ROOT)
    # CI's dummy game paths, as scripts/run_audits.py gives every audit: vanilla comes from vanilla_parsed/.
    from scripts.run_audits import DUMMY_ENV
    os.environ.update(DUMMY_ENV)
    results, ran, failed = [], [], {}
    for audit in plain_audits():
        if audit.name in NOT_RUN:
            continue
        started = time.monotonic()
        try:
            results.append(run_audit(audit.name))
            ran.append((audit.name, time.monotonic() - started))
        except Exception as exc:  # noqa: BLE001 - one audit's crash should not hide the rest
            failed[audit.name] = f"{type(exc).__name__}: {exc}"
    comments = plain_comments()
    left = stale(comments, consumed(results))
    if args.json:
        print(json.dumps({"stale": [c.__dict__ for c in left], "comments": len(comments),
                          "audits_run": [n for n, _ in ran], "not_run": {**NOT_RUN, **failed}}, indent=1))
        return 0
    print(f"{len(left)} of {len(comments)} plain `# REVIEWED` comments are read by none of the {len(ran)} plain-form "
          f"audits run (event opening lines, which /event-balance reads, left out).")
    for name, why in {**NOT_RUN, **failed}.items():
        print(f"  not run: {name}: {why}")
    by_file: dict[str, list[Comment]] = {}
    for c in left:
        by_file.setdefault(c.file, []).append(c)
    for rel in sorted(by_file):
        print(f"\n{rel}")
        for c in by_file[rel]:
            print(f"  {c.line}: {c.date}: {c.rationale[:110]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
