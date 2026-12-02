#!/usr/bin/env python3
"""Each mod loc value a commit rewrote, before and after: the recall fixture of the loc AI-tells screen.

    python3 scripts/analysis/extract_rewrite_pairs.py --commit edee5a6cb bce801bb4 \\
        --out test_fixtures/loc_ai_tells/rewrite_pairs.json

For each commit, every key of `localization/english/te_*_l_english.yml` whose value differs between the
commit's parent and the commit becomes {"key", "file", "before", "after", "commit"}. Keys added or removed
are left out: only a rewrite says what the house judged wrong with the old text. The output is committed
(test_fixtures/loc_ai_tells/), so the tests need no git history.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from loc_corpus import split_loc_line  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
LOC_GLOB = "localization/english/te_*_l_english.yml"


def _git(repo: Path, *argv: str) -> str:
    return subprocess.run(["git", *argv], cwd=repo, check=True, text=True, capture_output=True).stdout


def _values(text: str) -> dict[str, str]:
    out = {}
    for line in text.lstrip("﻿").splitlines():
        parsed = split_loc_line(line + "\n")
        if parsed:
            out[parsed[0]] = parsed[1]
    return out


def _show(repo: Path, rev: str, path: str) -> str:
    try:
        return _git(repo, "show", f"{rev}:{path}")
    except subprocess.CalledProcessError:
        return ""


def pairs_for_commit(sha: str, repo: Path = REPO) -> list[dict]:
    """The rewritten values of one commit, by file and key order."""
    short = _git(repo, "rev-parse", "--short=9", sha).strip()
    changed = _git(repo, "diff", "--name-only", f"{sha}^", sha, "--", LOC_GLOB).split()
    pairs = []
    for path in sorted(changed):
        before, after = _values(_show(repo, f"{sha}^", path)), _values(_show(repo, sha, path))
        for key, value in after.items():
            if key in before and before[key] != value:
                pairs.append({"key": key, "file": Path(path).name, "before": before[key], "after": value,
                              "commit": short})
    return pairs


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--commit", nargs="+", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    pairs = [p for sha in args.commit for p in pairs_for_commit(sha)]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"commits": args.commit, "pairs": pairs}, indent=1, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    print(f"{len(pairs)} pairs from {len(args.commit)} commit(s) -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
