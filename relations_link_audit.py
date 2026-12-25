"""Detects `relations:` links that compare a country with itself, or don't parse.

The scope after the colon of `X.relations:<scope>` is resolved in X, not in the
scope the line stands in. So `scope:X.relations:this` is X's relations with
itself, always 0, with nothing in the log: a "friendly enough" check never
passes and a "poor relations" one never triggers. Read in a running game's
console on 2026-12-25, with `X.relations:prev` wrong too, and
`relations:scope:X` and `relations:c:TAG` refused.

Accepted: `X.relations:root` and `relations:root` (root is the same country
wherever it is read), a bare `relations:prev`, and the quoted call form
`"relations(scope:X)"`, which is what to write everywhere else. Everything else
after `relations:` is flagged. The rule and its evidence:
`docs/guides/scripting_best_practices.md` § "`relations:` Syntax".

Suppress an intended one with a trailing `# REVIEWED YYYY-MM-DD: rationale` on
the line.
"""
import re
from pathlib import Path

from audit_common import AuditResult, Flag, cli_main, parse_reviewed

_LINK = re.compile(r"(?P<dot>\.)?\brelations:(?P<arg>[\w:$.]*)", re.IGNORECASE)

# Files whose flags are listed without failing, until another branch repairs
# them. Drop a file from here once its lines are fixed.
PENDING = {
    "common/script_values/te_io_values.txt": "organizations: being repaired on that system's own branch",
    "common/scripted_effects/te_io_effects.txt": "organizations: being repaired on that system's own branch",
}


def scan_text(text: str, rel_path: str) -> list[Flag]:
    flags = []
    for line_num, line in enumerate(text.splitlines(), 1):
        code, mark, comment = line.partition("#")
        for m in _LINK.finditer(code):
            arg = m["arg"].lower()
            if arg == "root" or (arg == "prev" and not m["dot"]):
                continue
            exemption = parse_reviewed(mark + comment)
            if exemption is None and rel_path in PENDING:
                exemption = {"date": "2026-12-25", "tag": "", "rationale": PENDING[rel_path]}
            flags.append(Flag(
                file=rel_path, line=line_num, exemption=exemption,
                message=f'`{code[:m.end()].split()[-1]}`: write `"relations(scope:X)"` in the country to compare with X',
            ))
    return flags


def audit(mod_path: str | None = None) -> AuditResult:
    if mod_path is None:
        from path_constants import mod_path as _default
        mod_path = _default
    root = Path(mod_path)
    flags = []
    for sub in ("common", "events"):
        for path in sorted((root / sub).rglob("*.txt")):
            text = path.read_text(encoding="utf-8-sig", errors="replace")
            if "relations:" in text.lower():
                flags += scan_text(text, path.relative_to(root).as_posix())
    return AuditResult(flags=flags)


def render(result: AuditResult, args=None) -> str:
    out = [f"{f.file}:{f.line}: {f.message}" for f in result.unreviewed]
    out.append(f"relations_link_audit: {len(result.unreviewed)} unreviewed, {len(result.exemptions)} reviewed or pending")
    return "\n".join(out)


def main(argv=None) -> int:
    return cli_main(lambda args: audit(), render, argv=argv, description=__doc__.splitlines()[0])


if __name__ == "__main__":
    raise SystemExit(main())
