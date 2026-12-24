#!/usr/bin/env python3
"""Your own changes to the deployed mod, put back by every deploy.

A deploy overwrites the mod folder, so a line changed there by hand (a cheat, a value to try) is gone with the next
one. List such changes once, in `<mod folder>.local_edits.json` beside the deployed mod's folder, and `deploy.sh`
applies them to what it ships. The repo never sees them, and neither does a Workshop upload made after
`./scripts/deploy.sh --apply --release`, which leaves them out.

    [
      {"file": "common/on_actions/extra_on_actions.txt", "entry": "cheaty_on_action",
       "find": "always = no", "replace": "is_ai = no"},
      {"file": "common/static_modifiers/extra_modifiers.txt", "entry": "cheaty",
       "find": "country_tax_income_add = 50000", "replace": "country_tax_income_add = 100000"}
    ]

`find` must be there exactly once: in the top-level `entry` when one is named, else in the file. An edit that no
longer fits stops the deploy before it copies anything, rather than dropping out quietly.

    python3 scripts/local_edits.py                       # check the edits against this checkout
    python3 scripts/local_edits.py add FILE FIND REPLACE [--entry NAME]
    python3 scripts/local_edits.py --out DIR --list      # what deploy.sh runs: write the edited files, print their paths
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
FLAT_DIR = REPO_ROOT / "build" / "flat"
# What deploy.sh copies; the non-English languages are generated.
DEPLOYED = ("common/", "events/", "localization/english/", "gui/", "gfx/", "map_data/", ".metadata/")


class EditError(Exception):
    """An edit that can't be applied. The message says which and why."""


def edits_path(target: str | Path) -> Path:
    """Beside the mod's folder, not in it: what is in it gets uploaded."""
    target = Path(target)
    return target.with_name(target.name + ".local_edits.json")


def load(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    try:
        edits = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise EditError(f"{path} is not valid JSON: {exc}") from exc
    validate(edits, path)
    return edits


def validate(edits, path: Path) -> None:
    if not isinstance(edits, list):
        raise EditError(f"{path} should hold a list of edits")
    for number, edit in enumerate(edits, 1):
        fields = edit if isinstance(edit, dict) else {}
        if not all(isinstance(fields.get(k), str) for k in ("file", "find", "replace")) or not fields["find"]:
            raise EditError(f"{path}, edit {number}: needs `file`, `find` and `replace`, each a string")
        if not isinstance(fields.get("entry", ""), str) or set(fields) - {"file", "find", "replace", "entry"}:
            raise EditError(f"{path}, edit {number}: takes `file`, `find`, `replace` and `entry` only")
        rel = fields["file"]
        if not rel.startswith(DEPLOYED) or ".." in rel.split("/") or "\\" in rel:
            raise EditError(f"{path}, edit {number}: `{rel}` is not a file the deploy copies")


def apply_edit(text: str, edit: dict) -> str:
    start, end, where = 0, len(text), edit["file"]
    if edit.get("entry"):
        where += f", `{edit['entry']}`"
        head = re.search(rf"^\ufeff?(?:[A-Z_]+:)?{re.escape(edit['entry'])}\s*=\s*\{{", text, re.M)
        if head is None:
            raise EditError(f"{where}: no such entry")
        close = re.compile(r"^\}", re.M).search(text, head.end())
        start, end = head.end(), close.start() if close else len(text)
    count = text.count(edit["find"], start, end)
    if count != 1:
        raise EditError(f"{where}: `{edit['find']}` is there {count} times, not once")
    at = text.index(edit["find"], start, end)
    return text[:at] + edit["replace"] + text[at + len(edit["find"]):]


def edited(edits: list[dict], root: Path = REPO_ROOT, flat: Path = FLAT_DIR) -> dict[str, str]:
    """{path under the mod: its text with the edits in}, from the file the deploy would ship."""
    out: dict[str, str] = {}
    for edit in edits:
        rel = edit["file"]
        if rel not in out:
            source = next((p for p in (flat / rel, root / rel) if p.is_file()), None)
            if source is None:
                raise EditError(f"{rel}: no such file in the mod")
            out[rel] = source.read_bytes().decode("utf-8")
        out[rel] = apply_edit(out[rel], edit)
    return out


def write(files: dict[str, str], out: Path) -> None:
    """Make `out` hold just these files, leaving an unchanged one alone so rsync doesn't copy it again."""
    for old in [p for p in out.rglob("*") if p.is_file()] if out.is_dir() else []:
        if old.relative_to(out).as_posix() not in files:
            old.unlink()
    for rel, text in files.items():
        path, data = out / rel, text.encode("utf-8")
        if not path.is_file() or path.read_bytes() != data:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)


def deploy_target() -> str:
    sys.path.insert(0, str(REPO_ROOT))
    from path_constants import mod_deploy_target
    return mod_deploy_target


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", help="the deployed mod's folder (default: this machine's)")
    ap.add_argument("--out", type=Path, help="write the edited files here")
    ap.add_argument("--list", action="store_true", help="print the edited files' paths only")
    sub = ap.add_subparsers(dest="command")
    new = sub.add_parser("add", help="record an edit, once it is seen to fit")
    for name in ("file", "find", "replace"):
        new.add_argument(name)
    new.add_argument("--entry", help="the top-level entry `find` is in")
    args = ap.parse_args(argv)
    try:
        path = edits_path(args.target or deploy_target())
        edits = load(path)
        if args.command == "add":
            edit = {"file": args.file, "find": args.find, "replace": args.replace}
            edits.append({**edit, "entry": args.entry} if args.entry else edit)
            validate(edits, path)
        files = edited(edits)
        if args.command == "add":
            path.write_text(json.dumps(edits, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if args.out:
            write(files, args.out)
    except EditError as exc:
        print(f"Local edit doesn't apply: {exc}", file=sys.stderr)
        return 1
    if args.list:
        print("\n".join(files))
    else:
        print(f"{len(edits)} local edits in {len(files)} files, all apply. List: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
