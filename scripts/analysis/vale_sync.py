#!/usr/bin/env python3
"""Keep the vendored Vale packages of AI-writing tells, and measure their rules.

    python3 scripts/analysis/vale_sync.py fetch [--package NAME]

`fetch` clones each package in vale_styles/packages.json (shallow, default
branch) and copies, unmodified, into scripts/analysis/vale_styles/<name>/:

    rules/*.yml     the style's rule files
    fixtures/       the package's own test cases and examples
    LICENSE         the package's license, which its files keep
    SOURCE.json     repository, commit, date, and each rule file's git blob sha

The packages are data the style lint reads (vale_rules.py); no Vale binary is
involved. Design: docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
STYLES_DIR = REPO_ROOT / "scripts" / "analysis" / "vale_styles"
MANIFEST = STYLES_DIR / "packages.json"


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


def fetch_package(pkg: dict, dest_root: Path = STYLES_DIR, *, source: str | None = None) -> dict:
    """Vendor one package; returns its SOURCE.json record. `source` overrides
    the GitHub URL (a local path, for tests)."""
    url = source or f"https://github.com/{pkg['repo']}.git"
    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp) / "clone"
        commit = _clone(url, clone)
        out = Path(dest_root) / pkg["name"]
        if out.exists():
            shutil.rmtree(out)
        rules = out / "rules"
        rules.mkdir(parents=True)
        files = {}
        for rule in sorted((clone / pkg["style_dir"]).glob("*.yml")):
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


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    fetch = sub.add_parser("fetch", help="Vendor the packages in vale_styles/packages.json.")
    fetch.add_argument("--package", help="Only this package.")
    args = parser.parse_args(argv)

    manifest = read_manifest()
    if args.command == "fetch":
        for pkg in manifest["packages"]:
            if args.package and pkg["name"] != args.package:
                continue
            record = fetch_package(pkg)
            print(f"{pkg['name']}: {len(record['files'])} rules at {record['commit'][:9]} ({pkg['license']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
