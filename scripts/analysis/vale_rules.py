#!/usr/bin/env python3
"""Vale rules, read from the vendored packages, as Python regular expressions.

Supports the two rule types the packages use (docs: vale.sh/docs/checks):

* `existence`: `tokens` joined as `(?:a|b)`, wrapped in word boundaries unless
  `nonword: true`, with `raw` (concatenated verbatim) before them, or after them
  under `append: true`, as Vale's makeRegexp builds it. `ignorecase`, and
  `exceptions` (a match equal to one is skipped; Vale's own test is a
  case-sensitive search, which no vendored rule depends on yet).
* `occurrence`: `token` counted per scope unit; a hit above `max` or below `min`.

Scope: `paragraph` (split on blank lines), `sentence` (loc_corpus.sentences),
`raw` (the value as written, markup included), and otherwise the whole text.
Every other scope reads prose: markup replaced by a neutral token, escaped
line breaks and quotes unescaped.

Any other rule type, or a pattern Python's `re` cannot compile (Go's `\\p{L}`
classes), loads as `Unsupported`, never as an error: the lint keeps running and
the sync reports it. Design: docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md.
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loc_corpus  # noqa: E402

STYLES_DIR = Path(__file__).resolve().parent / "vale_styles"
SUPPORTED = ("existence", "occurrence")


@dataclass(frozen=True)
class Match:
    rule: str
    text: str
    start: int
    end: int
    context: str = ""   # the scope unit start and end index into


@dataclass(frozen=True)
class Unsupported:
    name: str
    reason: str


@dataclass
class Rule:
    name: str                  # "<package>.<rule file stem>"
    extends: str               # "existence" | "occurrence"
    level: str
    message: str
    scope: str                 # "text" | "sentence" | "paragraph" | "raw"
    pattern: re.Pattern
    exceptions: re.Pattern | None = None
    max: int | None = None
    min: int | None = None

    def _units(self, prose_text: str, raw: str) -> list[str]:
        if self.scope == "raw":
            return [raw or prose_text]
        text = loc_corpus.unescape(prose_text)
        if self.scope == "paragraph":
            return [p for p in re.split(r"\n\s*\n", text) if p.strip()]
        if self.scope == "sentence":
            return loc_corpus.sentences(prose_text)
        return [text]

    def find(self, prose_text: str, raw: str = "") -> list[Match]:
        out = []
        for unit in self._units(prose_text, raw):
            if self.extends == "occurrence":
                count = len(self.pattern.findall(unit))
                if (self.max is not None and count > self.max) or (self.min is not None and count < self.min):
                    out.append(Match(self.name, f"{count} x {self.pattern.pattern}", 0, len(unit), unit))
                continue
            for m in self.pattern.finditer(unit):
                if self.exceptions is not None and self.exceptions.fullmatch(m.group(0)):
                    continue
                out.append(Match(self.name, m.group(0), m.start(), m.end(), unit))
        return out


def _compile(source: str, ignorecase: bool) -> re.Pattern:
    return re.compile(source, re.MULTILINE | (re.IGNORECASE if ignorecase else 0))


def load_rule(path: Path, package: str) -> Rule | Unsupported:
    name = f"{package}.{Path(path).stem}"
    try:
        spec = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as err:
        return Unsupported(name, f"YAML: {err}")
    extends = spec.get("extends")
    if extends not in SUPPORTED:
        return Unsupported(name, f"rule type {extends!r} is not supported")
    ignorecase = bool(spec.get("ignorecase"))
    try:
        if extends == "occurrence":
            pattern = _compile(spec["token"], ignorecase)
        else:
            # Vale's makeRegexp: the tokens inside \b(?:...)\b (or (?:...) for `nonword`, or
            # when there are none), with `raw` before them, or after them under `append`.
            tokens = [t for t in spec.get("tokens") or [] if str(t).strip()]
            alternation = "(?:" + "|".join(tokens) + ")"
            if tokens and not spec.get("nonword"):
                alternation = rf"\b{alternation}\b"
            raw = "".join(spec.get("raw") or [])
            if not tokens:
                alternation = ""
            source = alternation + raw if spec.get("append") else raw + alternation
            pattern = _compile(source, ignorecase)
        exceptions = None
        if spec.get("exceptions"):
            exceptions = _compile("(?:" + "|".join(spec["exceptions"]) + ")", ignorecase)
    except (re.error, KeyError, TypeError) as err:
        return Unsupported(name, f"pattern: {err}")
    return Rule(name=name, extends=extends, level=str(spec.get("level", "suggestion")),
                message=str(spec.get("message", "")), scope=str(spec.get("scope") or "text"),
                pattern=pattern, exceptions=exceptions, max=spec.get("max"), min=spec.get("min"))


# --- the rule table: which rule runs where, and the local exceptions ------------------------

RULES_TABLE = Path(__file__).resolve().parent / "loc_style_rules.json"


def load_table(path: Path = RULES_TABLE) -> dict:
    """{"thresholds": {...}, "rules": {name: entry}}. An entry: state (gate | report | off),
    kinds, optional exceptions (regexes) and ignorecase, rates, why, decided."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def applicable(entry: dict, text) -> bool:
    return text.kind in entry.get("kinds", ())


@lru_cache(maxsize=None)
def _exception(pattern: str) -> re.Pattern:
    return re.compile(pattern)


def excused(entry: dict, line: str, span: tuple[int, int] | None = None) -> bool:
    """Whether one of the entry's local exceptions excuses a hit on `line`, the
    stretch of text between line breaks that holds it. With `span`, the
    exception's own match must touch the hit, so a range (0–100) excuses its
    dash and not another dash on the same line."""
    for pattern in entry.get("exceptions", ()):
        for m in _exception(pattern).finditer(line):
            if span is None or (m.start() <= span[1] and m.end() >= span[0]):
                return True
    return False


def effective(rule: Rule, entry: dict) -> Rule:
    """The rule as the table runs it: `ignorecase: true` in the entry makes a
    case-sensitive upstream rule read sentence-initial capitals too."""
    if entry.get("ignorecase") and not rule.pattern.flags & re.IGNORECASE:
        return replace(rule, pattern=re.compile(rule.pattern.pattern, rule.pattern.flags | re.IGNORECASE))
    return rule


def find_in_text(rule: Rule, entry: dict, text) -> list[Match]:
    """The rule's hits on a loc_corpus.Text, where the table applies it and no
    local exception excuses them."""
    if not applicable(entry, text):
        return []
    out = []
    for m in effective(rule, entry).find(text.prose, raw=text.value):
        start = m.context.rfind("\n", 0, m.start) + 1
        end = m.context.find("\n", m.end)
        line = m.context[start:] if end == -1 else m.context[start:end]
        if not excused(entry, line, (m.start - start, m.end - start)):
            out.append(m)
    return out


def load_all(styles_dir: Path = STYLES_DIR) -> tuple[dict[str, Rule], list[Unsupported]]:
    """Every rule of every package under styles_dir/<package>/rules/."""
    rules: dict[str, Rule] = {}
    unsupported: list[Unsupported] = []
    for path in sorted(Path(styles_dir).glob("*/rules/*.yml")):
        loaded = load_rule(path, path.parent.parent.name)
        if isinstance(loaded, Unsupported):
            unsupported.append(loaded)
        else:
            rules[loaded.name] = loaded
    return rules, unsupported
