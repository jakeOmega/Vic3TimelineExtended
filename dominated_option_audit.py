"""Finds event options no player would ever pick: another option of the same
event gives at least as much on every count, and more on one.

`space_race_events.43` offered a month of progress with a 2% share of loyalists
beside the same month with a 5% share (the owner met it in play, 2026-12-29),
and `.41`, `.42` and `.55` had the same fault. `/event-balance/issues` could not
see them: it runs only when someone asks, and it reads only the signs of
`add_modifier` fields, so loyalists, radicals and milestone progress are nothing
to it. This audit runs in CI and compares amounts.

Option A beats option B when A is offered whenever B is (A has no `trigger`, or
B's own), and:

* every effect the audit can't rank (`set_variable`, `trigger_event`, a scripted
  effect, a script-valued sum, a modifier script tests for) is in both, word for word;
* A is no worse on every count it can rank, and better on at least one:
  loyalists and radicals (a group with a narrower filter is covered by one with
  a wider), months of space race progress, relations, infamy, plain treasury
  sums, and each field of a modifier by its color (value and duration both).

So a flag is close to certain, and silence proves nothing: options that differ
in one unranked effect are never compared. `/event-balance/issues?mode=soft` is
the wide net for those.

An amount outside an `if` or a `random_list` counts inside each of its branches
as well, so a certain 3 months beats a gamble between 3 and 1. Two `if`s that
can hold together are weighed one at a time.

An option left worse on purpose (a refusal kept for role-play) takes a comment
anywhere inside it:

    # REVIEWED 2026-12-29 (dominated_option): why

Report: docs/engine/dominated_option_report.md. The fix is usually to give the
worse option a niche of its own (docs/guides/event_creation_guide.md, "Option
Tradeoff Principles").
"""
import os
import re
from collections import defaultdict
from dataclasses import dataclass

from audit_common import AuditResult, Flag, StaleTag, cli_main, parse_reviewed, summary, write_report

TAG = "dominated_option"
TITLE = "Dominated option audit report"
HOW_TO_SUPPRESS = (f"An option left worse on purpose takes `# REVIEWED YYYY-MM-DD ({TAG}): why` "
                   "anywhere inside it.")

ENTITY_TYPES = {"Modifiers": "static_modifiers", "Modifier Types": "modifier_type_definitions",
                "Script Values": "script_values"}

_EVENT_ID_RE = re.compile(r"^\w+\.\d+$")
_TOKEN_RE = re.compile(r'"[^"\n]*"?|#[^\n]*|[{}]|[<>!?=]=|[<>=]|[^\s{}<>=!?"#]+|\S')
_OPS = {"=", "?=", "==", "!=", "<", ">", "<=", ">="}

# An option's own settings, and what is shown but changes nothing.
_META = {"name", "default_option", "highlighted_option", "fallback", "trigger", "ai_chance",
         "show_as_unavailable", "custom_description", "show_as_tooltip", "debug_log"}
_TRANSPARENT = {"hidden_effect", "custom_tooltip"}
_PROGRESS = {"sr_gain_progress_months": 1, "sr_lose_progress_months": -1, "sr_boost_active_milestones": 1}
# Effects whose number is a gain (1) or a loss (-1) to the country choosing.
_NUMBERS = {"change_relations": 1, "add_treasury": 1, "change_infamy": -1}


@dataclass
class Node:
    key: str
    op: str
    value: object                 # str, or a list of Node
    line: int
    end: int

    def get(self, key):
        return next((c.value for c in self.value if c.key == key), None)

    def text(self) -> str:
        if isinstance(self.value, str):
            return f"{self.key}{self.op}{self.value}"
        return f"{self.key}{self.op}{{{' '.join(c.text() for c in self.value)}}}"


def parse(text: str) -> tuple[list[Node], dict[int, str]]:
    """The file's nodes, and its comments by line. Operators are kept: two
    options may differ only in the `<` of a limit."""
    tokens, comments = [], {}
    line, last = 1, 0
    for m in _TOKEN_RE.finditer(text):
        line += text.count("\n", last, m.start())
        last = m.start()
        if m.group().startswith("#"):
            comments[line] = m.group()
        else:
            tokens.append((m.group(), line))

    def block(i):
        out = []
        while i < len(tokens) and tokens[i][0] != "}":
            key, at = tokens[i]
            if key == "{":
                body, i = block(i + 1)
                out.append(Node("", "", body, at, tokens[min(i, len(tokens)) - 1][1]))
            elif i + 2 < len(tokens) and tokens[i + 1][0] in _OPS:
                if tokens[i + 2][0] == "{":
                    body, j = block(i + 3)
                    out.append(Node(key, tokens[i + 1][0], body, at, tokens[min(j, len(tokens)) - 1][1]))
                    i = j
                else:
                    out.append(Node(key, tokens[i + 1][0], tokens[i + 2][0], at, tokens[i + 2][1]))
                    i += 3
            else:
                out.append(Node(key, "", "", at, at))
                i += 1
        return out, i + 1

    return block(0)[0], comments


def _unwrap(value):
    return value[1] if isinstance(value, (tuple, list)) and len(value) == 2 else value


def _float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


class Numbers:
    """What the parsed data says a name is worth."""

    def __init__(self, ms, tested=frozenset()):
        self._tested = tested
        self._values = ms.get_data("Script Values") or {}
        self._modifiers = ms.get_data("Modifiers") or {}
        self._types = ms.get_data("Modifier Types") or {}

    def number(self, token) -> float | None:
        """A literal, or a script value that is a bare number."""
        if not isinstance(token, str):
            return None
        plain = _float(token)
        return plain if plain is not None else _float(_unwrap(self._values.get(token)))

    def fields(self, name) -> dict[str, float] | None:
        """{field: value, positive when good for its holder}, or None where a
        field can't be ranked or script tests for the modifier: then it does
        more than its fields say."""
        if name in self._tested:
            return None
        body = _unwrap(self._modifiers.get(name))
        if not isinstance(body, dict):
            return None
        out = {}
        for key, raw in body.items():
            if key == "icon":
                continue
            raw = _unwrap(raw)
            value = {"yes": 1.0, "no": 0.0}.get(raw) if isinstance(raw, str) else None
            value = _float(raw) if value is None else value
            kind = _unwrap(self._types.get(key))
            color = _unwrap(kind.get("color")) if isinstance(kind, dict) else None
            if value is None or color not in ("good", "bad"):
                return None
            out[key] = value if color == "good" else -value
        return out


class Outcome:
    """One option's effects. A path is the conditions an effect sits under."""

    def __init__(self, option: Node, numbers: Numbers):
        self.numbers = numbers
        self.opaque = []                       # effects that must match word for word
        self.amounts = defaultdict(float)      # (axis, path) -> amount, more is better
        self.pops = defaultdict(float)         # (kind, scope, filters, path) -> share
        self.modifiers = defaultdict(list)     # (field, scope, path) -> [(value, days, decaying)]
        self.paths = {()}                      # every case the option can come to
        self.split = set()                     # paths a random_list always leaves for a branch
        self._walk([c for c in option.value if c.key not in _META], (), ())
        self.opaque.sort()

    def _walk(self, nodes, scope, path):
        chain = ""
        for n in nodes:
            if n.key in _META:
                continue
            if n.key in ("if", "else_if", "else"):
                if n.key == "if":
                    chain = ""
                limit = next((c.text() for c in n.value if c.key == "limit"), "")
                here = f"{chain}{n.key} {limit};"
                chain = here
                self.paths.add(path + (here,))
                self._walk([c for c in n.value if c.key != "limit"], scope, path + (here,))
            elif n.key == "random_list":
                self.split.add(path)
                for i, branch in enumerate(n.value):
                    here = path + (f"random {i} {branch.key}",)
                    self.paths.add(here)
                    self._walk(branch.value, scope, here)
            elif n.key in _TRANSPARENT:
                if isinstance(n.value, list):
                    self._walk([c for c in n.value if c.key not in ("text", "subject", "object")],
                               scope, path)
            elif not self._rank(n, scope, path):
                if isinstance(n.value, list) and re.match(r"(scope|c|ig|je|root|prev|ROOT|PREV|owner|capital)\b", n.key):
                    self._walk(n.value, scope + (n.key,), path)
                else:
                    self.opaque.append((scope, path, n.text()))

    def _rank(self, n: Node, scope, path) -> bool:
        number = self.numbers.number
        block = isinstance(n.value, list)
        if n.key in ("add_loyalists", "add_radicals") and block:
            share = number(n.get("value"))
            if share is None or share < 0:
                return False
            filters = frozenset(c.text() for c in n.value if c.key != "value")
            self.pops[n.key, scope, filters, path] += share
        elif n.key in _PROGRESS and block:
            months = number(n.get("MONTHS"))
            if months is None:
                return False
            self.amounts[("progress", n.get("MILESTONE")), path] += months * _PROGRESS[n.key]
        elif n.key in _NUMBERS:
            amount = number(n.get("value") if block else n.value)
            if amount is None or (block and any(c.key not in ("value", "country") for c in n.value)):
                return False
            who = n.get("country") if block else None
            self.amounts[(n.key, scope, who), path] += amount * _NUMBERS[n.key]
        elif n.key == "add_modifier":
            return self._modifier(n, scope, path)
        else:
            return False
        return True

    def _modifier(self, n: Node, scope, path) -> bool:
        args = {c.key: c.value for c in n.value} if isinstance(n.value, list) else {"name": n.value}
        if set(args) - {"name", "days", "months", "years", "multiplier", "is_decaying"}:
            return False
        fields = self.numbers.fields(args.get("name"))
        times = self.numbers.number(args.get("multiplier", "1"))
        if fields is None or times is None:
            return False
        days = float("inf")
        for unit, length in (("days", 1), ("months", 30), ("years", 365)):
            if unit in args:
                days = self.numbers.number(args[unit])
                if days is None:
                    return False
                days *= length
        for name, value in fields.items():
            if value * times:
                self.modifiers[name, scope, path].append(
                    (value * times, days, args.get("is_decaying") == "yes"))
        return True


def _above(path):
    return [path[:i] for i in range(len(path) + 1)]


def _compare_modifiers(a: list, b: list) -> int | None:
    """1 when `a` is better, 0 when the same, None when worse or unclear."""
    if sorted(a) == sorted(b):
        return 0
    if len(a) > 1 or len(b) > 1:
        return None
    va, da, ka = a[0] if a else (0.0, None, None)
    vb, db, kb = b[0] if b else (0.0, None, None)
    if va >= 0 >= vb:
        return 1
    if va < 0 <= vb or vb > 0 >= va or ka != kb:
        return None
    if va > 0:
        return 1 if va >= vb and da >= db else None
    return 1 if va >= vb and da <= db else None


def beats(a: Outcome, b: Outcome) -> bool:
    """No worse on any count, and better on one."""
    if a.opaque != b.opaque:
        return False
    better = False
    paths = (a.paths | b.paths) - a.split - b.split
    axes = {axis for axis, _path in set(a.amounts) | set(b.amounts)}
    groups = {(k, s, f) for k, s, f, _path in set(a.pops) | set(b.pops)}
    for path in paths:
        above = _above(path)
        for axis in axes:
            ours, theirs = (sum(o.amounts.get((axis, p), 0) for p in above) for o in (a, b))
            if ours < theirs:
                return False
            better |= ours > theirs
        for kind, scope, filters in groups:
            ours, theirs = (sum(v for (k, s, f, p), v in o.pops.items()
                                if k == kind and s == scope and f <= filters and p in above)
                            for o in (a, b))
            if kind == "add_radicals":
                ours, theirs = -ours, -theirs
            if ours < theirs - 1e-9:
                return False
            better |= ours > theirs + 1e-9
    for key in set(a.modifiers) | set(b.modifiers):
        verdict = _compare_modifiers(a.modifiers.get(key, []), b.modifiers.get(key, []))
        if verdict is None:
            return False
        better |= verdict == 1
    return better


def _option_name(option: Node) -> str:
    name = option.get("name")
    if isinstance(name, list):
        name = next((c.value for c in name if c.key == "text"), None)
    return name or "?"


def _trigger(option: Node) -> str | None:
    return next((c.text() for c in option.value if c.key == "trigger"), None)


def scan_text(text: str, rel: str, numbers: Numbers) -> tuple[list[Flag], list[StaleTag]]:
    nodes, comments = parse(text)
    tags = {}
    for line, comment in comments.items():
        found = parse_reviewed(comment, (TAG,))
        if found:
            tags[line] = found
    flags, used = [], set()
    for event in nodes:
        if not (isinstance(event.value, list) and _EVENT_ID_RE.match(event.key)):
            continue
        if event.get("hidden") == "yes":
            continue
        options = [c for c in event.value if c.key == "option" and isinstance(c.value, list)]
        if len(options) < 2:
            continue
        outcomes = [Outcome(o, numbers) for o in options]
        for worse, theirs in zip(options, outcomes):
            winner = next((_option_name(o) for o, ours in zip(options, outcomes)
                           if o is not worse and _trigger(o) in (None, _trigger(worse))
                           and beats(ours, theirs)), None)
            if winner is None:
                continue
            lines = [n for n in tags if worse.line <= n <= worse.end]
            used.update(lines)
            flags.append(Flag(rel, worse.line,
                              f"`{_option_name(worse)}` is never better than `{winner}`, and worse somewhere",
                              tags[lines[0]] if lines else None))
    return flags, [StaleTag(rel, n, TAG) for n in sorted(set(tags) - used)]


def load_state(mod_path: str):
    """A ModState of the three entity types read: vanilla from the committed
    snapshot, the mod from `mod_path`. No game install needed."""
    import vanilla_parsed
    from mod_state import ModState

    vanilla = vanilla_parsed.load_tables(ENTITY_TYPES, os.path.join(mod_path, "vanilla_parsed"))
    return ModState({et: "" for et in ENTITY_TYPES},
                    {et: os.path.join(mod_path, "common", d) for et, d in ENTITY_TYPES.items()},
                    vanilla_data=vanilla)


def tested_modifiers(mod_path: str) -> frozenset[str]:
    """Every modifier the mod's script asks after with `has_modifier`. A packed
    party congress costs 5 legitimacy and does its work in a script value that
    looks for it (`te_one_party.5`)."""
    names = set()
    for sub in ("common", "events"):
        for root, _dirs, files in os.walk(os.path.join(mod_path, sub)):
            for name in files:
                if name.endswith(".txt"):
                    with open(os.path.join(root, name), encoding="utf-8-sig", errors="replace") as f:
                        names.update(re.findall(r"\bhas_modifier\s*=\s*(\w+)", f.read()))
    return frozenset(names)


def audit(ms=None, mod_path: str | None = None) -> AuditResult:
    if mod_path is None:
        from path_constants import mod_path
    numbers = Numbers(ms if ms is not None else load_state(mod_path), tested_modifiers(mod_path))
    result = AuditResult()
    events = os.path.join(mod_path, "events")
    for name in sorted(os.listdir(events)) if os.path.isdir(events) else ():
        if not name.endswith(".txt") or name.startswith("te_debug_"):
            continue
        with open(os.path.join(events, name), encoding="utf-8-sig") as f:
            flags, stale = scan_text(f.read(), f"events/{name}", numbers)
        result.flags += flags
        result.stale += stale
    return result


def regenerate(mod_state) -> dict:
    """POST_LOAD_AUDITS hook."""
    from path_constants import mod_path
    result = audit(mod_state, mod_path)
    write_report(result, os.path.join(mod_path, "docs", "engine", "dominated_option_report.md"),
                 TITLE, HOW_TO_SUPPRESS)
    return summary(result)


def main(argv=None) -> int:
    from audit_common import render_report
    return cli_main(lambda args: audit(), lambda result, args: render_report(result, TITLE, HOW_TO_SUPPRESS),
                    argv=argv, description=__doc__.splitlines()[0])


if __name__ == "__main__":
    raise SystemExit(main())
