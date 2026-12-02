#!/usr/bin/env python3
"""What the nightly loc-style review works through, minus what is already filed or ruled out.

    python3 scripts/analysis/loc_style_queue.py --json --limit 5     # tonight's five items
    python3 scripts/analysis/loc_style_queue.py --json --offline     # without asking GitHub

Layer 3 of the loc AI-tells screen (docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md). The queue holds:
- the corpus report's findings (loc_corpus_tells.py) that are not on its allowlist,
- the style lint's baseline: existing text that would fail if it were new, grouped by rule and loc file,
- the report-only vendored rules' hits on existing text, grouped the same way,
less anything a GitHub issue labeled `loc-style` already covers. An issue says which items it covers with a marker
`<!-- loc-style:<id> -->` in its body, and which texts with each key in backticks.

Each item comes with an action: `review` (no issue), `comment` (an open issue lacks some of its keys), `reopen` (its
issue was closed as completed and the pattern is back) or `record-not-real` (its issue was closed as not planned:
allowlist it or mark its lines REVIEWED). The queue keeps no state: it is rebuilt from the issues, the allowlist and
the REVIEWED comments each run, so an item a run did not reach comes up again.

Scores are not comparable across sources (a phrase's ratio times chains against a group's text count), so the
categories take turns: repeated phrasing, sentence shapes, baseline groups, report-rule groups, each by its own score.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_loc_style as cls  # noqa: E402
import loc_corpus as lc  # noqa: E402
import loc_corpus_tells as lct  # noqa: E402

MARKER_RE = re.compile(r"<!-- loc-style:([0-9a-f]{10}) -->")
KEY_RE = re.compile(r"`([A-Za-z0-9_][A-Za-z0-9_.:\-]*)`")
LABEL = "loc-style"
REPETITION = frozenset({"phrase", "opening", "closing"})
CATEGORIES = ("corpus-repetition", "corpus-shape", "baseline", "report")
# An issue lists an item's keys up to this many; a bigger item (a punctuation rate across 1,477 texts) is tracked
# by its chains instead, since GitHub stops an issue body at 65,536 characters.
KEY_LIST_CAP = 100


@dataclass
class IssueRef:
    number: int
    state: str                 # "OPEN" | "CLOSED"
    state_reason: str | None   # "COMPLETED" | "NOT_PLANNED" | ...
    keys: set[str]             # every `key` in backticks, body and comments


@dataclass
class QueueItem:
    id: str
    source: str                # "corpus" | "baseline" | "report"
    title: str
    pattern: str
    keys: list[str]
    score: float
    action: str                # "review" | "comment" | "reopen" | "record-not-real"
    issue: int | None
    detail: dict = field(default_factory=dict)


# --- GitHub ------------------------------------------------------------------------------

def fetch_issues(run=subprocess.run) -> dict[str, IssueRef] | None:
    """Marker id -> its issue, for every `loc-style` issue, open or closed. None when `gh` is missing,
    unauthenticated or fails: the queue then marks every item `review` with the issues unknown."""
    argv = ["gh", "issue", "list", "--label", LABEL, "--state", "all", "--limit", "500",
            "--json", "number,state,stateReason,body,comments"]
    try:
        proc = run(argv, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    try:
        issues = json.loads(proc.stdout or "[]")
    except ValueError:
        return None
    out: dict[str, IssueRef] = {}
    for i in issues:
        reason = (i.get("stateReason") or "").upper() or None
        if reason == "DUPLICATE":
            continue  # the copy that stays carries the item
        text = "\n".join([i.get("body") or ""] + [c.get("body") or "" for c in i.get("comments") or []])
        ref = IssueRef(i["number"], (i.get("state") or "").upper(), reason, set(KEY_RE.findall(text)))
        for marker in set(MARKER_RE.findall(text)):
            have = out.get(marker)
            # An open issue wins over a closed one, then the newest: whatever order gh lists them in.
            if have is None or (ref.state == "OPEN", ref.number) > (have.state == "OPEN", have.number):
                out[marker] = ref
    return out


def fetch_pending(run=subprocess.run) -> dict[str, int]:
    """Marker id -> the open PR that carries it. A "not real" verdict (an allowlist line, REVIEWED comments)
    lives in the nightly run's PR until it merges, and the PR body names the item's markers; the next run
    must not judge it again meanwhile. Empty when `gh` is missing or fails."""
    argv = ["gh", "pr", "list", "--state", "open", "--limit", "300", "--json", "number,body"]
    try:
        proc = run(argv, capture_output=True, text=True, timeout=120)
        prs = json.loads(proc.stdout or "[]") if proc.returncode == 0 else []
    except (OSError, subprocess.SubprocessError, ValueError):
        return {}
    return {marker: pr["number"] for pr in prs for marker in MARKER_RE.findall(pr.get("body") or "")}


# --- items -------------------------------------------------------------------------------

def _texts_by_key(loc_dir=lc.LOC_DIR) -> dict[str, lc.Text]:
    return {t.key: t for t in lc.mod_texts(loc_dir)}


def _grouped(source: str, hits, texts: dict[str, lc.Text]) -> list[QueueItem]:
    """Items from (rule, key, matched, file, line) hits, one per rule and loc file."""
    groups: dict[tuple[str, str], list] = defaultdict(list)
    for rule, key, matched, file, line in hits:
        groups[(rule, file)].append((key, matched, line))
    out = []
    for (rule, file), rows in sorted(groups.items()):
        rows.sort(key=lambda r: r[2])
        keys = sorted({key for key, _, _ in rows})
        out.append(QueueItem(
            id=lct.finding_id(source, rule + "\0" + file), source=source, title=f"{rule} in {file}", pattern=rule,
            keys=keys, score=float(len(keys)), action="review", issue=None,
            detail={"category": source, "rule": rule, "rule_says": cls.describe(rule), "file": file,
                    "chains": sorted({texts[key].chain for key in keys if key in texts}),
                    "texts": [{"key": key, "file": file, "line": line, "matched": matched,
                               "text": texts[key].value if key in texts else ""} for key, matched, line in rows]},
        ))
    return out


def baseline_items(findings=None, baseline=None, texts=None) -> list[QueueItem]:
    """The lint's baseline: existing text that would fail if it were new (REVIEWED lines are not in it)."""
    findings = cls.scan() if findings is None else findings
    baseline = cls.read_baseline() if baseline is None else baseline
    texts = _texts_by_key() if texts is None else texts
    return _grouped("baseline", [f for f in findings if (f[0], f[1]) in baseline], texts)


def report_hits(loc_dir=lc.LOC_DIR, table: dict | None = None) -> list[tuple]:
    """(rule, key, matched, file, line) for every report-only vendored rule's hit on an unreviewed line."""
    active = cls.vale_rules_in("report", table)
    hits = []
    for path in lc.loc_files(loc_dir):
        for key, value, trailing, number in cls._lines(path):
            for rule, matched in cls._vale_hits(active, key, value, path.name, number, trailing):
                if not cls.reviewed_for(trailing, rule):
                    hits.append((rule, key, matched, path.name, number))
    return hits


def report_items(hits=None, texts=None) -> list[QueueItem]:
    return _grouped("report", report_hits() if hits is None else hits, _texts_by_key() if texts is None else texts)


def _members(group: list[lct.Finding]) -> list[dict]:
    """Every pattern the item stands for, each with its own id: the review allowlists each one (an item
    leaves the queue only when all its members are allowlisted) and puts each id's marker in an issue."""
    members = {lct.finding_id(f.detector, p): {"detector": f.detector, "pattern": p}
               for f in group for p in [f.pattern, *f.variants]}
    return [{"id": i, **members[i]} for i in sorted(members)]


def corpus_items(findings: list[lct.Finding], texts: dict[str, lc.Text] | None = None) -> list[QueueItem]:
    """The corpus report's findings, allowlisted ones left out. Findings on the same texts (an opening that
    is also a repeated phrase) are one item, under the higher score. With `texts`, each key's file and line."""
    texts = texts or {}
    by_keys: dict[frozenset, list[lct.Finding]] = defaultdict(list)
    for f in findings:
        if not f.allowlisted:
            by_keys[frozenset(f.keys)].append(f)
    out = []
    for group in by_keys.values():
        group.sort(key=lambda f: (-f.score, f.detector, f.pattern))
        f = group[0]
        members = _members(group)
        out.append(QueueItem(
            id=f.id, source="corpus", title=f"{f.detector}: {f.pattern}", pattern=f.pattern, keys=list(f.keys),
            score=f.score, action="review", issue=None,
            detail={"category": "corpus-repetition" if f.detector in REPETITION else "corpus-shape",
                    "detector": f.detector, "kinds": f.kinds, "chains": f.chains, "mod_rate": f.mod_rate,
                    "vanilla_rate": f.vanilla_rate, "ratio": f.ratio, "variants": f.variants,
                    "members": members, "member_ids": [m["id"] for m in members],
                    "also": [f"{g.detector}: {g.pattern}" for g in group[1:]], "examples": f.examples,
                    "texts": [{"key": k, "file": texts[k].file, "line": texts[k].line, "chain": texts[k].chain}
                              for k in f.keys if k in texts]},
        ))
    return out


# --- the queue ---------------------------------------------------------------------------

def _issue_for(item: QueueItem, issues: dict[str, IssueRef]) -> IssueRef | None:
    for i in item.detail.get("member_ids", [item.id]):
        if i in issues:
            return issues[i]
    return None


def tracked(item: QueueItem) -> tuple[str, list[str]]:
    """What an issue must list to cover the item: its keys, or its chains when it has too many keys."""
    if len(item.keys) > KEY_LIST_CAP and item.detail.get("chains"):
        return "chains", list(item.detail["chains"])
    return "keys", list(item.keys)


def build_queue(items: list[QueueItem], issues: dict[str, IssueRef] | None,
                pending: dict[str, int] | None = None) -> list[QueueItem]:
    """Items with their action, less those an open issue fully covers and those an open PR's verdict
    carries (`pending`); the categories take turns, each by score."""
    kept = []
    for item in items:
        if pending and any(i in pending for i in item.detail.get("member_ids", [item.id])):
            continue
        item.detail["tracked_by"], units = tracked(item)
        if issues is None:
            item.action, item.detail["issues_unknown"] = "review", True
            kept.append(item)
            continue
        ref = _issue_for(item, issues)
        if ref is None:
            item.action = "review"
        elif ref.state == "OPEN":
            new = sorted(set(units) - ref.keys)
            if not new:
                continue
            item.action, item.issue, item.detail["new_keys"] = "comment", ref.number, new
        elif ref.state_reason == "NOT_PLANNED":
            item.action, item.issue = "record-not-real", ref.number
        else:
            item.action, item.issue = "reopen", ref.number
        kept.append(item)
    lanes = {c: sorted((i for i in kept if i.detail.get("category") == c), key=lambda i: (-i.score, i.id))
             for c in CATEGORIES}
    lanes["other"] = sorted((i for i in kept if i.detail.get("category") not in CATEGORIES),
                            key=lambda i: (-i.score, i.id))
    out = []
    while any(lanes.values()):
        for lane in lanes.values():
            if lane:
                out.append(lane.pop(0))
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--json", action="store_true", help="Print the items as JSON (else one line each).")
    parser.add_argument("--limit", type=int, default=5, help="How many items (default 5; 0 for all).")
    parser.add_argument("--offline", action="store_true", help="Do not ask GitHub; every item is `review`.")
    parser.add_argument("--skip-corpus", action="store_true",
                        help="Leave out the corpus report (about 10 s of the run).")
    args = parser.parse_args(argv)

    texts = _texts_by_key()
    items = baseline_items(texts=texts) + report_items(texts=texts)
    if not args.skip_corpus:
        items += corpus_items(lct.run(list(texts.values()), lc.vanilla_texts(), lct.read_allowlist()), texts)
    issues = None if args.offline else fetch_issues()
    pending = {} if args.offline else fetch_pending()
    if issues is None and not args.offline:
        print("loc_style_queue: GitHub issues unknown (gh missing, signed out or failing): every item is `review`; "
              "check for an existing issue by hand before opening one.", file=sys.stderr)
    queue = build_queue(items, issues, pending)
    chosen = queue if args.limit == 0 else queue[:args.limit]
    if args.json:
        print(json.dumps([asdict(i) for i in chosen], indent=1, ensure_ascii=False))
    else:
        for i in chosen:
            print(f"{i.action:16} {i.id} {i.detail.get('category', ''):18} {i.score:7.1f}  {i.title} ({len(i.keys)} texts)")
        print(f"{len(queue)} item(s) in the queue.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
