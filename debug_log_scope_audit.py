"""Audit the figures a `debug_log` line prints through a saved scope (#2315).

A `debug_log` line is rendered as text, with none of the script's saved scopes
in reach. Two forms print something wrong, under a line that looks sound:

- `ScriptValue('x')` where `x` reads `scope:<saved>`, itself or through a
  script value or scripted trigger it uses. A plain read prints the value
  without that term and logs `Value of wrong type in 'x:0'. Got value of type
  'none'`; a `scope:<saved> ?= { }` or an `exists` read gives a silent 0.
  `org_strike_seat` printed `rise=52.83 expected=0.00` this way (#2300).
- `SCOPE.sCompany('<saved>')`: no `debug_log` has ever printed a company's
  name. Print its type's number and its country's tag instead.

The fix is to stage the figure in a global variable before the line, where the
saved scopes are in place, and print `GetGlobalVariable('x').GetValue`
(`te_pa_orgv_selfcheck_strike`; `scripting_best_practices.md`,
"`debug_log` Loc-String Templating Limitations").

A scope the value saves for itself (`save_temporary_scope_as` in its own
block) is no flag. Country and state names (`SCOPE.sCountry('x')`) sometimes
print and sometimes don't, and are not judged. Blind spot: only the mod's own
script values and triggers are read, so a `scope:` read inside a vanilla one
is not seen.

Suppress an intended one with a comment after the string on the same line:
`# REVIEWED YYYY-MM-DD (debug_log_scope): why`.
"""
from __future__ import annotations

import os
import re

from audit_common import AuditResult, Flag, StaleTag, cli_main, parse_reviewed, render_report
from delayed_event_trigger_audit import Node, _DIRECTIVE_RE, _read, _txt_files, parse

TAG = "debug_log_scope"
TITLE = "Debug log lines that read a saved scope"

_DEBUG_LOG_RE = re.compile(r'\bdebug_log\s*=\s*"(?P<text>[^"\n]*)"(?P<rest>[^\n]*)')
_SCRIPT_VALUE_RE = re.compile(r"\bScriptValue\(\s*'([^']+)'\s*\)")
_COMPANY_RE = re.compile(r"\bsCompany\(\s*'([^']+)'\s*\)")
_SCOPE_RE = re.compile(r"\bscope:([\w$]+)")
_WORD_RE = re.compile(r"\w+")
_SAVES = {"save_scope_as", "save_temporary_scope_as", "save_scope_value_as", "save_temporary_scope_value_as"}


class SavedScopeReads:
    """Which saved scopes a script value (or scripted trigger) needs from
    whoever reads it."""

    def __init__(self, defs: dict[str, Node]):
        self.defs = defs
        self._memo: dict[str, dict[str, str]] = {}
        self._own: dict[str, tuple[list[tuple[bool, str]], set[str]]] = {}

    def _reads(self, name: str) -> tuple[list[tuple[bool, str]], set[str]]:
        """What the definition itself says: each scope it reads (True) and each definition it names (False), in
        order, once; and the scopes it saves."""
        if name not in self._own:
            found: dict[tuple[bool, str], None] = {}
            saved: set[str] = set()
            for n in self.defs[name].walk():
                if n.key in _SAVES:
                    inner = n.child("name")
                    saved.add(n.value or (inner.value if inner else None) or "")
                for text in (n.key, n.value or ""):
                    for scope in _SCOPE_RE.findall(text):
                        found.setdefault((True, scope))
                    for word in _WORD_RE.findall(text):
                        if word != name and word in self.defs:
                            found.setdefault((False, word))
            self._own[name] = list(found), saved
        return self._own[name]

    def of(self, name: str, _open: frozenset = frozenset()) -> dict[str, str]:
        """{saved scope: the definition that reads it} for `name`."""
        if name in self._memo:
            return self._memo[name]
        if name not in self.defs or name in _open:
            return {}
        found: dict[str, str] = {}
        reads, saved = self._reads(name)
        for is_scope, word in reads:
            if is_scope:
                found.setdefault(word, name)
            else:
                for scope, where in self.of(word, _open | {name}).items():
                    found.setdefault(scope, where)
        out = {s: w for s, w in found.items() if s not in saved}
        if not _open:  # inside a cycle the answer can be partial
            self._memo[name] = out
        return out


def load_definitions(mod_path: str) -> dict[str, Node]:
    defs: dict[str, Node] = {}
    for sub in ("script_values", "scripted_triggers"):
        for path, _rel in _txt_files(mod_path, os.path.join("common", sub)):
            for node in parse(_read(path)):
                defs[_DIRECTIVE_RE.sub("", node.key)] = node
    return defs


def scan_text(text: str, rel: str, reads: SavedScopeReads) -> AuditResult:
    result = AuditResult()
    for line_num, raw in enumerate(text.splitlines(), 1):
        if raw.lstrip().startswith("#"):
            continue
        m = _DEBUG_LOG_RE.search(raw)
        messages = []
        comment = raw[raw.find("#"):] if m is None and "#" in raw else (m.group("rest") if m else "")
        if m:
            for value in dict.fromkeys(_SCRIPT_VALUE_RE.findall(m.group("text"))):
                for scope, where in sorted(reads.of(value).items()):
                    through = "" if where == value else f" through `{where}`"
                    messages.append(f"`ScriptValue('{value}')` reads `scope:{scope}`{through}, which a `debug_log` "
                                    "can't see; stage it in a global and print that")
            for scope in dict.fromkeys(_COMPANY_RE.findall(m.group("text"))):
                messages.append(f"`sCompany('{scope}')` prints blank in a `debug_log`; print the firm's type number "
                                "and its country's tag")
        exemption = parse_reviewed(comment, (TAG,))
        result.flags += [Flag(rel, line_num, msg, exemption) for msg in messages]
        if exemption and not messages:
            result.stale.append(StaleTag(rel, line_num, TAG))
    return result


def audit(mod_state=None, mod_path: str | None = None) -> AuditResult:
    if mod_path is None:
        from path_constants import mod_path as _default
        mod_path = _default
    reads = SavedScopeReads(load_definitions(mod_path))
    result = AuditResult()
    for sub in ("common", "events"):
        for path, rel in _txt_files(mod_path, sub):
            text = _read(path)
            if "debug_log" not in text and TAG not in text:
                continue
            one = scan_text(text, rel, reads)
            result.flags += one.flags
            result.stale += one.stale
    return result


def main(argv: list[str] | None = None) -> int:
    """Print the report; `--strict` (CI) exits 1 on an unreviewed flag or a stale tag."""
    from path_constants import mod_path
    return cli_main(lambda args: audit(mod_path=mod_path),
                    lambda result, args: render_report(result, TITLE, audit="debug_log_scope_audit"),
                    argv=argv, description=__doc__.splitlines()[0])


if __name__ == "__main__":
    raise SystemExit(main())
