#!/usr/bin/env python3
"""Vale rules, read from the vendored packages, as Python regular expressions.

Supports the two rule types the packages use (docs: vale.sh/docs/checks):

* `existence`: `tokens` joined as `(?:a|b)`, wrapped in word boundaries unless
  `nonword: true`; or `raw`, concatenated verbatim. `ignorecase`, and
  `exceptions` (a match equal to one is skipped).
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

import re
import sys
from dataclasses import dataclass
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
                    out.append(Match(self.name, f"{count} x {self.pattern.pattern}", 0, len(unit)))
                continue
            for m in self.pattern.finditer(unit):
                if self.exceptions is not None and self.exceptions.fullmatch(m.group(0)):
                    continue
                out.append(Match(self.name, m.group(0), m.start(), m.end()))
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
        elif spec.get("raw"):
            pattern = _compile("".join(spec["raw"]), ignorecase)
        else:
            alternation = "(?:" + "|".join(spec.get("tokens") or []) + ")"
            pattern = _compile(alternation if spec.get("nonword") else rf"\b{alternation}\b", ignorecase)
        exceptions = None
        if spec.get("exceptions"):
            exceptions = _compile("(?:" + "|".join(spec["exceptions"]) + ")", ignorecase)
    except (re.error, KeyError, TypeError) as err:
        return Unsupported(name, f"pattern: {err}")
    return Rule(name=name, extends=extends, level=str(spec.get("level", "suggestion")),
                message=str(spec.get("message", "")), scope=str(spec.get("scope") or "text"),
                pattern=pattern, exceptions=exceptions, max=spec.get("max"), min=spec.get("min"))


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
