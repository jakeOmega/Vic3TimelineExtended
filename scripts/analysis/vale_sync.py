#!/usr/bin/env python3
"""Keep the vendored Vale packages of AI-writing tells, and measure their rules.

    python3 scripts/analysis/vale_sync.py fetch [--package NAME]
    python3 scripts/analysis/vale_sync.py calibrate [--write]
    python3 scripts/analysis/vale_sync.py update [--write]
    python3 scripts/analysis/vale_sync.py wikipedia [--since YYYY-MM-DD]
    python3 scripts/analysis/vale_sync.py mark-checked --date YYYY-MM-DD --revision ID

`fetch` clones each package in vale_styles/packages.json (shallow, default
branch) and copies, unmodified, into scripts/analysis/vale_styles/<name>/:

    rules/*.yml     the style's rule files
    fixtures/       the package's own test cases and examples
    LICENSE         the package's license, which its files keep
    SOURCE.json     repository, commit, date, and each rule file's git blob sha

The packages are data the style lint reads (vale_rules.py); no Vale binary is
involved.

`calibrate` measures every rule on vanilla's text and the mod's, for the kinds
loc_style_rules.json applies it to, and with `--write` records the rates there
and in docs/audits/loc_ai_tells_calibration.md. It never changes a rule's
state: a PR does. Design: docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md.

`update` is the monthly check (docs/guides/loc_ai_tells_monthly.md): it clones
each package again and lists the rules added, changed and removed since the
vendored copy, and the proposed state of each added or changed one. With
`--write` it takes them in: an added rule enters the table as `report`, a
removed rule leaves it, and the rates are measured again. A changed rule with
local exceptions keeps its old `upstream_blob` until someone rechecks them.
`wikipedia` lists the revisions of Wikipedia's "Signs of AI writing" since the
last check, with their combined diff; `mark-checked` records the check.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "analysis"))

import loc_corpus  # noqa: E402
import vale_rules  # noqa: E402

STYLES_DIR = vale_rules.STYLES_DIR
MANIFEST = STYLES_DIR / "packages.json"
CALIBRATION_DOC = REPO_ROOT / "docs" / "audits" / "loc_ai_tells_calibration.md"


def read_manifest(path: Path = MANIFEST) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def blob_sha(data: bytes) -> str:
    """The git blob sha of a file's bytes, as `git hash-object` gives it."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def _clone(source: str, dest: Path) -> str:
    subprocess.run(["git", "clone", "-q", "--depth", "1", source, str(dest)], check=True,
                   capture_output=True, text=True)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=dest, check=True,
                          capture_output=True, text=True).stdout.strip()


def _copy_fixture(src: Path, dest: Path) -> None:
    """A directory's contents go into dest; a file goes to dest/<its name>."""
    if src.is_dir():
        shutil.copytree(src, dest, dirs_exist_ok=True)
    elif src.exists():
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest / src.name)


def _vendor(pkg: dict, clone: Path, commit: str, out: Path) -> dict:
    """Write the package's vendored copy from a clone into `out`, replacing what was there; returns its
    SOURCE.json record."""
    found = sorted((clone / pkg["style_dir"]).glob("*.yml"))
    if not found:
        # A renamed or emptied folder upstream would otherwise read as every rule removed.
        raise ValueError(f"{pkg['name']}: no rules at {pkg['style_dir']}/ in {pkg['repo']} "
                         f"(moved upstream? fix style_dir in {MANIFEST.name})")
    if out.exists():
        shutil.rmtree(out)
    rules = out / "rules"
    rules.mkdir(parents=True)
    files = {}
    for rule in found:
        data = rule.read_bytes()
        (rules / rule.name).write_bytes(data)
        files[rule.name] = blob_sha(data)
    for fixture in pkg.get("fixtures", []):
        _copy_fixture(clone / fixture, out / "fixtures")
    licenses = sorted(clone.glob("LICENSE*"))
    if licenses:
        shutil.copy2(licenses[0], out / "LICENSE")
    record = {"repo": pkg["repo"], "commit": commit, "fetched": date.today().isoformat(), "files": files}
    (out / "SOURCE.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    return record


def fetch_package(pkg: dict, dest_root: Path = STYLES_DIR, *, source: str | None = None) -> dict:
    """Vendor one package; returns its SOURCE.json record. `source` overrides
    the GitHub URL (a local path, for tests)."""
    url = source or f"https://github.com/{pkg['repo']}.git"
    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp) / "clone"
        commit = _clone(url, clone)
        return _vendor(pkg, clone, commit, Path(dest_root) / pkg["name"])


# --- the monthly update --------------------------------------------------------------------

def _other_files(folder: Path) -> dict[str, bytes]:
    """The vendored copy's files besides its rules and SOURCE.json (fixtures, LICENSE)."""
    if not folder.is_dir():
        return {}
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*"))
            if p.is_file() and p.name != "SOURCE.json" and p.relative_to(folder).parts[0] != "rules"}


def _new_entry(blob: str) -> dict:
    return {"state": "report", "kinds": sorted(loc_corpus.PROSE_KINDS), "upstream_blob": blob,
            "why": f"Report. Added upstream; taken in by the monthly sync on {date.today().isoformat()}, its "
                   "state not yet decided.",
            "decided": date.today().isoformat()}


def update(manifest: dict, *, sources: dict[str, str] | None = None, write: bool = False,
           dest_root: Path = STYLES_DIR, table_path: Path = vale_rules.RULES_TABLE,
           staged_root: Path | None = None) -> dict:
    """What changed upstream in each package since its vendored copy, by rule (`<package>.<rule>`):
    {package: {commit_from, commit_to, added, changed, removed, overridden_changed, unsupported, other_changed}}.
    `overridden_changed` are changed rules with local exceptions in the table; `unsupported` are added or
    changed rules whose patterns Python can't compile. Every package is cloned and staged before anything is
    written, so a failed clone leaves the repo as it was. With `write`, each package that changed is vendored
    again and the table follows: added rules enter as `report` (an unsupported one as `off`), removed ones
    leave, a changed rule that became unsupported goes `off`, and a changed rule's `upstream_blob` moves
    unless it has exceptions. `sources` maps a package to a clone source (a local path, for tests);
    `staged_root` keeps each package's new copy at staged_root/<name>, so the caller can measure the rules."""
    sources = sources or {}
    table = vale_rules.load_table(table_path)
    report, plans = {}, []
    with tempfile.TemporaryDirectory() as tmp:
        for pkg in manifest["packages"]:
            name = pkg["name"]
            clone = Path(tmp) / f"clone-{name}"
            commit = _clone(sources.get(name) or f"https://github.com/{pkg['repo']}.git", clone)
            staged = Path(staged_root) / name if staged_root else Path(tmp) / f"staged-{name}"
            record = _vendor(pkg, clone, commit, staged)
            current = Path(dest_root) / name
            source_file = current / "SOURCE.json"
            old = json.loads(source_file.read_text(encoding="utf-8")) if source_file.exists() else {"files": {}}
            old_files, new_files = old.get("files", {}), record["files"]

            def rule(f: str, name: str = name) -> str:
                return f"{name}.{Path(f).stem}"
            added = sorted(f for f in new_files if f not in old_files)
            removed = sorted(f for f in old_files if f not in new_files)
            changed = sorted(f for f in new_files if f in old_files and new_files[f] != old_files[f])
            before, after = _other_files(current), _other_files(staged)
            others = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
            overridden = [f for f in changed if table["rules"].get(rule(f), {}).get("exceptions")]
            unsupported = [f for f in added + changed
                           if isinstance(vale_rules.load_rule(staged / "rules" / f, name), vale_rules.Unsupported)]
            report[name] = {"commit_from": old.get("commit"), "commit_to": commit,
                            "added": [rule(f) for f in added], "changed": [rule(f) for f in changed],
                            "removed": [rule(f) for f in removed], "overridden_changed": [rule(f) for f in overridden],
                            "unsupported": sorted(rule(f) for f in unsupported), "other_changed": others}
            if added or changed or removed or others:
                plans.append((staged, current, rule, added, changed, removed, overridden, unsupported, new_files))
        if not write or not plans:
            return report
        for staged, current, rule, added, changed, removed, overridden, unsupported, new_files in plans:
            if current.exists():
                shutil.rmtree(current)
            shutil.copytree(staged, current)
            for f in added:
                if rule(f) not in table["rules"]:  # a row that outlived its SOURCE.json keeps its decision
                    table["rules"][rule(f)] = _new_entry(new_files[f])
            for f in removed:
                table["rules"].pop(rule(f), None)
            for f in changed:
                if f not in overridden and rule(f) in table["rules"]:
                    table["rules"][rule(f)]["upstream_blob"] = new_files[f]
            for f in unsupported:
                table["rules"].setdefault(rule(f), _new_entry(new_files[f])).update(
                    state="off", decided=date.today().isoformat(),
                    why="Off. Upstream's pattern uses regex syntax Python cannot compile (vale_rules reports it "
                        "as unsupported); taken in by the monthly sync.")
    table["rules"] = dict(sorted(table["rules"].items()))
    write_table(table, table_path)
    return report


# --- Wikipedia's "Signs of AI writing" -----------------------------------------------------

WIKI_API = "https://en.wikipedia.org/w/api.php"
WIKI_PAGE = "Wikipedia:Signs_of_AI_writing"
# Wikimedia's User-Agent policy asks a script for contact information, and rate-limits (HTTP 429) anonymous
# clients on shared cloud addresses. The owner approved the public repository's URL as that contact (2026-12-01);
# nothing else about the project or its owner goes in it.
USER_AGENT = (f"loc-style-sync/1.0 (https://github.com/jakeOmega/Vic3TimelineExtended) "
              f"python-urllib/{sys.version_info.major}.{sys.version_info.minor}")
WIKI_ATTEMPTS = 4       # a 429 or 503 is retried this many times in all
WIKI_MAX_WAIT = 120     # seconds; Retry-After beyond it is capped
WIKI_DEFAULT_WAIT = 30  # seconds, when the answer gives no Retry-After


class WikipediaError(OSError):
    """The API answered with an error, or the page is gone: never to be read as "no revisions"."""


def _retry_after(error: urllib.error.HTTPError) -> float:
    try:
        wait = float((error.headers or {}).get("Retry-After") or WIKI_DEFAULT_WAIT)
    except (TypeError, ValueError):  # an HTTP date instead of seconds
        wait = WIKI_DEFAULT_WAIT
    return min(max(wait, 1.0), WIKI_MAX_WAIT)


def _wiki(params: dict, get, sleep=time.sleep) -> dict:
    url = WIKI_API + "?" + urllib.parse.urlencode({**params, "format": "json", "formatversion": "2"})
    for attempt in range(1, WIKI_ATTEMPTS + 1):
        try:
            with get(urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=60) as response:
                raw = response.read().decode("utf-8")
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or attempt == WIKI_ATTEMPTS:
                raise
            sleep(_retry_after(e))  # rate-limited or busy: wait as told, then ask again
    try:
        data = json.loads(raw)
    except ValueError as e:
        raise WikipediaError(f"the API answered something that is not JSON: {e}") from e
    if "error" in data:
        err = data["error"]
        raise WikipediaError(f"the API answered {err.get('code', 'an error')}: {err.get('info', '')}")
    return data


def wikipedia_revisions(since: str, *, get=urllib.request.urlopen, sleep=time.sleep) -> list[dict]:
    """The page's revisions since the date (YYYY-MM-DD), oldest first: [{revid, parentid, timestamp, comment}]."""
    params = {"action": "query", "prop": "revisions", "titles": WIKI_PAGE, "rvprop": "ids|timestamp|comment",
              "rvend": f"{since}T00:00:00Z", "rvlimit": 50, "redirects": 1}
    revisions = []
    for _ in range(20):  # 50 a page; a busy month is a few pages
        data = _wiki(params, get, sleep)
        pages = data.get("query", {}).get("pages", [])
        if not pages or any(page.get("missing") or page.get("invalid") for page in pages):
            raise WikipediaError(f"{WIKI_PAGE} is missing (moved or deleted?)")
        for page in pages:
            revisions += [{k: r.get(k) for k in ("revid", "parentid", "timestamp", "comment")}
                          for r in page.get("revisions", [])]
        if not isinstance(data.get("continue"), dict):
            break
        params = {**params, **data["continue"]}
    return sorted(revisions, key=lambda r: (r["timestamp"] or "", r["revid"] or 0))


_DIFF_CELL = re.compile(r'<td[^>]*class="diff-(lineno|deletedline|addedline|context)[^"]*"[^>]*>(.*?)</td>', re.S)


def wikipedia_diff(from_rev: int, to_rev: int, *, get=urllib.request.urlopen, sleep=time.sleep) -> str:
    """The diff between two revisions as plain text: "@@ Line N: @@", "- old", "+ new", "  context"."""
    body = _wiki({"action": "compare", "fromrev": from_rev, "torev": to_rev}, get, sleep).get("compare", {}).get("body", "")
    lines, last_lineno = [], None
    for cls, cell in _DIFF_CELL.findall(body):
        text = html.unescape(re.sub(r"<[^>]+>", "", cell)).strip()
        if cls == "lineno":
            if text != last_lineno:  # the left and right columns repeat it
                lines.append(f"@@ {text} @@")
            last_lineno = text
            continue
        last_lineno = None
        lines.append({"deletedline": "- ", "addedline": "+ ", "context": "  "}[cls] + text)
    return "\n".join(lines)


def mark_checked(day: str, revision: int, path: Path = MANIFEST) -> None:
    """Record the Wikipedia check in the manifest, leaving the rest of the file as it is laid out. The date
    must be YYYY-MM-DD: `wikipedia` passes it to the API, which rejects anything else."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
        raise ValueError(f"--date must be YYYY-MM-DD, got {day!r}")
    date.fromisoformat(day)  # a real date
    if not isinstance(revision, int) or revision <= 0:
        raise ValueError(f"--revision must be a positive revision id, got {revision!r}")
    text = Path(path).read_text(encoding="utf-8")
    new = json.dumps({"date": day, "revision": revision})
    text, n = re.subn(r'"wikipedia_checked": \{[^}]*\}', lambda m: f'"wikipedia_checked": {new}', text)
    if n != 1:
        raise ValueError(f"{path}: no single wikipedia_checked entry")
    Path(path).write_text(text, encoding="utf-8")


# --- calibration ---------------------------------------------------------------------------

def rate_per_1000(rule, entry: dict, texts: list) -> float:
    """Hits per 1,000 texts of the entry's kinds (a text counts once)."""
    pool = [t for t in texts if vale_rules.applicable(entry, t)]
    if not pool:
        return 0.0
    hits = sum(1 for t in pool if vale_rules.find_in_text(rule, entry, t))
    return 1000.0 * hits / len(pool)


def proposed_state(entry: dict, thresholds: dict) -> str:
    """What the numbers alone say; a PR decides the state."""
    vanilla, mod = entry.get("vanilla_per_1000", 0.0), entry.get("mod_per_1000", 0.0)
    if vanilla <= thresholds["gate_vanilla_per_1000"]:
        return "gate"
    if mod >= thresholds["report_min_ratio"] * vanilla:
        return "report"
    return "off"


_DOC_HEAD = """\
<!-- AUTO-GENERATED by `python3 scripts/analysis/vale_sync.py calibrate --write`; do not edit. -->
# Loc AI tells: calibration of the vendored Vale rules

Each vendored rule (`scripts/analysis/vale_styles/`) measured on vanilla's English text
(`vanilla_parsed/`) and the mod's (`localization/english/te_*`), counting only the kinds of
text the rule table (`scripts/analysis/loc_style_rules.json`) applies it to, after its local
exceptions. A rate is texts hit per 1,000 texts of those kinds.

*Proposed* is what the numbers alone say: `gate` at most {gate} per 1,000 vanilla texts,
`report` where the mod's rate is at least {ratio}× vanilla's, `off` otherwise. *State* is
what the table decided, with its reason. Design:
`docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md`.

| Rule | State | Proposed | Vanilla | Mod | Kinds | Why |
|---|---|---|---|---|---|---|
"""


def render_doc(table: dict) -> str:
    """The calibration doc, from the table alone."""
    thresholds = table["thresholds"]
    rows = []
    for name in sorted(table["rules"]):
        entry = table["rules"][name]
        kinds = "all prose" if set(entry["kinds"]) == loc_corpus.PROSE_KINDS else ", ".join(entry["kinds"]) or "none"
        rows.append(f"| `{name}` | {entry['state']} | {proposed_state(entry, thresholds)} | "
                    f"{entry.get('vanilla_per_1000', 0.0)} | {entry.get('mod_per_1000', 0.0)} | {kinds} | "
                    f"{entry.get('why', '').replace('|', '/')} |")
    head = _DOC_HEAD.format(gate=thresholds["gate_vanilla_per_1000"], ratio=thresholds["report_min_ratio"])
    return head + "\n".join(rows) + "\n"


def calibrate(table: dict, rules: dict, mod: list, vanilla: list) -> tuple[dict, str]:
    """The table with each rule's rates recomputed, and the calibration doc."""
    fresh = json.loads(json.dumps(table))
    for name, entry in fresh["rules"].items():
        rule = rules.get(name)
        if rule is not None:
            entry["vanilla_per_1000"] = round(rate_per_1000(rule, entry, vanilla), 1)
            entry["mod_per_1000"] = round(rate_per_1000(rule, entry, mod), 1)
    return fresh, render_doc(fresh)


def stale_reasons(table: dict, rules: dict, vanilla: list, doc: str) -> list[str]:
    """What `calibrate --write` would change that a test should hold: each rule's
    vanilla rate (it moves only with a snapshot rebuild or a rule change) and
    the doc against the table. The mod's rates are a dated measurement that
    every PR adding loc text shifts, so they are never checked here."""
    reasons = []
    for name, entry in sorted(table["rules"].items()):
        rule = rules.get(name)
        if rule is None:
            continue
        rate = round(rate_per_1000(rule, entry, vanilla), 1)
        if rate != entry.get("vanilla_per_1000"):
            reasons.append(f"{name}: vanilla rate {rate}, table says {entry.get('vanilla_per_1000')}")
    if doc != render_doc(table):
        reasons.append(f"{CALIBRATION_DOC.name}: doc does not match the table")
    return reasons


def write_table(table: dict, path: Path = vale_rules.RULES_TABLE) -> None:
    Path(path).write_text(json.dumps(table, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_calibration(table: dict, markdown: str, changed: int) -> None:
    write_table(table)
    CALIBRATION_DOC.write_text(markdown, encoding="utf-8")
    print(f"Wrote {vale_rules.RULES_TABLE.name} ({changed} rule(s) re-measured) and {CALIBRATION_DOC.name}.")


def _run_update(manifest: dict, write: bool) -> int:
    with tempfile.TemporaryDirectory() as staged:
        report = update(manifest, write=write, staged_root=Path(staged))
        new_rules, unsupported = vale_rules.load_all(Path(staged))
        table = vale_rules.load_table()
        measure = [(n, kind) for r in report.values() for kind in ("added", "changed") for n in r[kind]]
        anything = any(r["added"] or r["changed"] or r["removed"] or r["other_changed"] for r in report.values())
        for name, r in report.items():
            moved = f"{(r['commit_from'] or 'none')[:9]} -> {r['commit_to'][:9]}"
            if not (r["added"] or r["changed"] or r["removed"] or r["other_changed"]):
                print(f"{name}: no changes ({moved})")
                continue
            print(f"{name}: {moved}")
            for kind in ("added", "changed", "removed", "other_changed"):
                if r[kind]:
                    print(f"  {kind}: {', '.join(r[kind])}")
            for rule in r["unsupported"]:
                print(f"  {rule} uses regex syntax Python cannot compile: it enters the table as off.")
            for rule in r["overridden_changed"]:
                print(f"  {rule} has local exceptions in the table: recheck them against the new rule, then set its "
                      "upstream_blob to the new SOURCE.json blob.")
        for item in unsupported:
            print(f"unsupported: {item.name}: {item.reason}")
        if measure:
            mod, vanilla = loc_corpus.mod_texts(), loc_corpus.vanilla_texts()
            print("Proposed states (the numbers alone; a PR decides):")
            for name, kind in measure:
                rule = new_rules.get(name)
                if rule is None:
                    continue
                entry = table["rules"].get(name) or _new_entry("")
                rates = {"vanilla_per_1000": round(rate_per_1000(rule, entry, vanilla), 1),
                         "mod_per_1000": round(rate_per_1000(rule, entry, mod), 1)}
                print(f"  {name} ({kind}): vanilla {rates['vanilla_per_1000']}, mod {rates['mod_per_1000']} per 1,000; "
                      f"the numbers say {proposed_state(rates, table['thresholds'])}, the table says {entry['state']}")
    if write and anything:
        table = vale_rules.load_table()
        rules, _ = vale_rules.load_all()
        fresh, markdown = calibrate(table, rules, loc_corpus.mod_texts(), loc_corpus.vanilla_texts())
        _write_calibration(fresh, markdown, sum(fresh["rules"][n] != table["rules"].get(n) for n in fresh["rules"]))
    elif not anything:
        print("No changes upstream.")
    return 0


def _run_wikipedia(since: str) -> int:
    revisions = wikipedia_revisions(since)
    if not revisions:
        print(f"No revisions of {WIKI_PAGE} since {since}.")
        return 0
    for r in revisions:
        print(f"{r['revid']}  {r['timestamp']}  {r['comment']}")
    first, last = revisions[0]["parentid"] or revisions[0]["revid"], revisions[-1]["revid"]
    print(f"\nCombined diff, revision {first} to {last}:\n")
    print(wikipedia_diff(first, last))
    print(f"\nOnce read: vale_sync.py mark-checked --date {date.today().isoformat()} --revision {last}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    fetch = sub.add_parser("fetch", help="Vendor the packages in vale_styles/packages.json.")
    fetch.add_argument("--package", help="Only this package.")
    cal = sub.add_parser("calibrate", help="Measure every rule on vanilla and the mod.")
    cal.add_argument("--write", action="store_true",
                     help="Rewrite the rates in loc_style_rules.json and the calibration doc. Never changes a state.")
    upd = sub.add_parser("update", help="List what changed upstream since the vendored copy.")
    upd.add_argument("--write", action="store_true",
                     help="Take the changes in: vendor again, add new rules as report, measure again.")
    wiki = sub.add_parser("wikipedia", help="Revisions of Wikipedia's Signs of AI writing since the last check.")
    wiki.add_argument("--since", help="YYYY-MM-DD (default: the manifest's wikipedia_checked date).")
    mark = sub.add_parser("mark-checked", help="Record the Wikipedia check in the manifest.")
    mark.add_argument("--date", required=True, help="YYYY-MM-DD")
    mark.add_argument("--revision", required=True, type=int, help="The newest revision read.")
    args = parser.parse_args(argv)

    if args.command == "calibrate":
        table = vale_rules.load_table()
        rules, unsupported = vale_rules.load_all()
        fresh, markdown = calibrate(table, rules, loc_corpus.mod_texts(), loc_corpus.vanilla_texts())
        for item in unsupported:
            print(f"unsupported: {item.name}: {item.reason}")
        changed = [n for n in fresh["rules"] if fresh["rules"][n] != table["rules"].get(n)]
        if args.write:
            _write_calibration(fresh, markdown, len(changed))
        else:
            for name in changed:
                e = fresh["rules"][name]
                print(f"{name}: vanilla {e['vanilla_per_1000']}, mod {e['mod_per_1000']}")
            print(f"{len(changed)} rule(s) whose rates differ from the table (--write to record).")
        return 0

    if args.command == "mark-checked":
        try:
            mark_checked(args.date, args.revision)
        except ValueError as e:
            print(f"mark-checked: {e}", file=sys.stderr)
            return 2
        print(f"{MANIFEST.name}: wikipedia_checked = {args.date}, revision {args.revision}.")
        return 0

    manifest = read_manifest()
    if args.command == "update":
        try:
            return _run_update(manifest, args.write)
        except subprocess.CalledProcessError as e:
            print(f"update: a clone failed, nothing written: {(e.stderr or '').strip() or e}", file=sys.stderr)
            return 1
        except ValueError as e:
            print(f"update: {e}; nothing written", file=sys.stderr)
            return 1
    if args.command == "wikipedia":
        try:
            return _run_wikipedia(args.since or manifest["wikipedia_checked"]["date"])
        except OSError as e:  # urllib's URLError and HTTPError are OSErrors
            print(f"wikipedia: the API did not answer: {e}", file=sys.stderr)
            return 1
    if args.command == "fetch":
        for pkg in manifest["packages"]:
            if args.package and pkg["name"] != args.package:
                continue
            record = fetch_package(pkg)
            print(f"{pkg['name']}: {len(record['files'])} rules at {record['commit'][:9]} ({pkg['license']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
