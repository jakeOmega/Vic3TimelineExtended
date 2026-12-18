#!/usr/bin/env python3
"""How many event popups a country gets a year, vanilla beside the mod.

    .venv/bin/python scripts/analysis/event_rate_report.py --vanilla /path/to/game
    .venv/bin/python scripts/analysis/event_rate_report.py --vanilla ... --out report.md
    .venv/bin/python scripts/analysis/event_rate_report.py --vanilla ... --event banking_cycle_events.3

`--vanilla` is the game's `game/` folder (default: `path_constants.base_game_path`
+ `/game`). It is needed: `vanilla_parsed/` holds no events and no on-actions.

A static estimate, not a measurement. It walks every route from something
the engine runs on a clock (the pulse on-actions, a journal entry's pulses) to
a `trigger_event`, multiplying the chances written on the way, and reports
events per country per year. The same walk reads vanilla alone and vanilla
with the mod on top, so the two are comparable.

The model
---------
* **Roots with a rate**: `on_monthly_pulse_country` (12 a year) and its
  siblings, a journal entry's `on_weekly_pulse` / `on_monthly_pulse` /
  `on_yearly_pulse` while the entry is active, and the on-actions listed in
  `ASSUMED_RATES` (law checkpoints: an assumption, stated in the report).
* **Always-on or episode.** A journal entry nothing concludes but an
  `invalid_outcome` (the banking cycle) runs all game: its pulses count with
  the engine's as "always-on", the headline. One that concludes or times out
  (an expedition, a crisis) is an episode: its events are rated while it runs
  and reported apart, since how long it runs is not in the script.
* **Chance written in script is applied**: `random = { chance }`, a
  `random_list` (a weight's conditional `add`s all counted, so the pool's
  total is an upper bound), `random_events` with `chance_to_happen` and the
  `0` entry. Exclusive branches (`if` / `else_if` / `else`) that each fire an
  event share the rate equally. An event's options are taken as equally
  likely.
* **Conditions on game state are taken as true.** This is the model's large
  error: an event behind "a covert operation has just finished" and a roll is
  rated as if one finished every month. Three kinds of condition are read:
  - *specific* ones fail in the "generic country" scenario: a tag
    (`c:JAP ?= this`), a culture, a religion, a state region. The "every gate
    open" scenario passes them all;
  - a technology or `game_date` gate gives the route a first era;
  - `always = no` fails.
* **Cooldowns cap a rate**: an event's own `cooldown`, `fire_only_once`, and
  the variable idiom (the roll sits behind `NOT = { has_variable = V }` and
  firing sets V, as a timed variable or a counter the same effect counts
  down). Events behind one variable share its cap.
* **Random or state-driven.** A route with a chance that limits how often it
  runs is "random". A route with none ("fires whenever its trigger is true")
  is "state-driven": its figure is only the cap its cooldown allows, and with
  no cooldown it is counted, not rated. A `random_list` with no empty entry
  only chooses an outcome, so it does not make a route random.
* **Loops are walked once.** An option that reopens its event, or a chain
  that returns to its start, would otherwise be gone round for ever.

Left out: events reached only from something the player or the world does (a
law passing, a war, a button), which are counted, not rated; the mod's
`te_debug_*` event files; and iterators (`every_scope_state`), which count
once, not once per state.

So the totals are what script allows, far above what a game shows, and the
use of the report is the comparison and the ranking: which systems hold the
most always-on supply, on which side, and which events have no cap at all.
The share of popups in a real game needs a counted game.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

# --------------------------------------------------------------------------
# A small order-keeping parser. paradox_file_parser folds repeated keys and
# drops order; this walk needs `if` beside its `else`, and every `random`.
# --------------------------------------------------------------------------

_TOKEN = re.compile(r'"[^"\n]*"|[{}]|<=|>=|!=|\?=|==|[=<>]|[^\s{}=<>"!?]+|[!?]')
_OPS = frozenset({"=", "<", ">", "<=", ">=", "!=", "?=", "=="})
_DIRECTIVE = re.compile(r"^(?:TRY_)?(?:INJECT|REPLACE)(?:_OR_CREATE)?:")


def strip_comments(text: str) -> str:
    out = []
    for line in text.splitlines():
        in_quote = False
        for i, ch in enumerate(line):
            if ch == '"':
                in_quote = not in_quote
            elif ch == "#" and not in_quote:
                line = line[:i]
                break
        out.append(line)
    return "\n".join(out)


def parse(text: str) -> list:
    """Text -> a block: a list of `(key, op, value)`. A value is a string or a
    block. A bare word is `(word, None, None)`, a bare block `(None, None, block)`."""
    tokens = _TOKEN.findall(strip_comments(text.lstrip("\ufeff")))
    pos = 0

    def block(top: bool) -> list:
        nonlocal pos
        items = []
        while pos < len(tokens):
            tok = tokens[pos]
            if tok == "}":
                pos += 1
                if top:
                    continue
                return items
            if tok == "{":
                pos += 1
                items.append((None, None, block(False)))
                continue
            pos += 1
            if pos < len(tokens) and tokens[pos] in _OPS:
                op = tokens[pos]
                pos += 1
                if pos >= len(tokens):
                    break
                val = tokens[pos]
                pos += 1
                if val == "{":
                    val = block(False)
                elif pos < len(tokens) and tokens[pos] == "{" and val in ("hsv", "rgb", "hsv360"):
                    pos += 1
                    val = block(False)
                items.append((tok, op, val))
            else:
                items.append((tok, None, None))
        return items

    return block(True)


def get(block, key, default=None):
    for k, _op, v in block:
        if k == key:
            return v
    return default


def get_all(block, key):
    return [v for k, _op, v in block if k == key]


def unquote(s):
    return s.strip('"') if isinstance(s, str) else s


def number(s):
    try:
        return float(unquote(s))
    except (TypeError, ValueError):
        return None


def substitute(block, args: dict) -> list:
    """A scripted effect's body with its `$X$` filled in."""
    if not args:
        return block

    def sub(s):
        if isinstance(s, str) and "$" in s:
            for name, val in args.items():
                s = s.replace(f"${name}$", val)
        return s

    def go(b):
        return [(sub(k), op, go(v) if isinstance(v, list) else sub(v)) for k, op, v in b]

    return go(block)


# --------------------------------------------------------------------------
# Constants of the model
# --------------------------------------------------------------------------

# Per country per year.
PULSES = {
    "on_monthly_pulse_country": 12.0,
    "on_half_yearly_pulse_country": 2.0,
    "on_yearly_pulse_country": 1.0,
    "on_five_year_pulse_country": 0.2,
    "on_decade_pulse_country": 0.1,
    "on_monthly_pulse_country_elections": 12.0,
    "on_half_yearly_pulse_country_elections": 2.0,
    "on_yearly_pulse_country_elections": 1.0,
    "on_five_year_pulse_country_elections": 0.2,
    "on_decade_pulse_country_elections": 0.1,
    # No root scope: what these fire reaches a country through an iterator.
    "on_monthly_pulse": 12.0,
    "on_yearly_pulse": 1.0,
    # Once per state or character; counted once (see the module docstring).
    "on_monthly_pulse_state": 12.0,
    "on_half_yearly_pulse_state": 2.0,
    "on_yearly_pulse_state": 1.0,
    "on_five_year_pulse_state": 0.2,
    "on_decade_pulse_state": 0.1,
    "on_monthly_pulse_character": 12.0,
    "on_half_yearly_pulse_character": 2.0,
    "on_yearly_pulse_character": 1.0,
    "on_five_year_pulse_character": 0.2,
    "on_decade_pulse_character": 0.1,
}
PER_STATE_OR_CHARACTER = frozenset(n for n in PULSES if n.endswith(("_state", "_character")))

# Assumptions, not script: a country that is always enacting a law reaches a
# checkpoint every NPolitics.LAW_ENACTMENT_DEFAULT_BASE_DAYS = 100 days, 3.65
# a year, taken as split evenly over the four outcomes.
ASSUMED_RATES = {
    "on_law_checkpoint_success": 3.65 / 4,
    "on_law_checkpoint_advance": 3.65 / 4,
    "on_law_checkpoint_debate": 3.65 / 4,
    "on_law_checkpoint_stall": 3.65 / 4,
}

JE_PULSES = {"on_weekly_pulse": 52.0, "on_monthly_pulse": 12.0, "on_yearly_pulse": 1.0}
JE_ONE_OFF = ("immediate", "on_complete", "on_fail", "on_timeout", "on_invalid")

# The year an era's technologies are typically reached (the era comments in
# common/technology/eras/00_eras.txt; eras 11 to 13 spread to END_DATE 2136).
ERA_YEAR = [1836, 1836, 1836, 1862, 1887, 1911, 1919, 1946, 1968, 1988, 2013, 2040, 2070, 2100]
N_ERA = len(ERA_YEAR)
GAME_END = 2136

# The mod's console-fired test events: not something a game shows.
DEBUG_PREFIX = "te_debug_"

PLAYER_DIRS = frozenset({"decisions", "scripted_buttons", "scripted_guis", "character_interactions"})
# Dirs that are data the walk reads another way, or that cannot fire events.
SKIP_DIRS = frozenset({"on_actions", "journal_entries", "scripted_effects", "scripted_triggers",
                       "script_values", "defines", "technology", "localization"})

# Blocks that describe and never run.
NOT_RUN = frozenset({"show_as_tooltip", "map_tooltip", "event_outcome_effect_desc"})
# Trigger blocks: nothing in them fires.
TRIGGER_KEYS = frozenset({"limit", "trigger", "possible", "is_shown_when_inactive", "ai_chance",
                          "modifier", "weight", "is_valid", "can_start", "is_visible", "ai_will_do",
                          "complete", "fail", "invalid", "visible", "selectable", "highlighted_option",
                          "cancellation_trigger", "is_progressing", "ai_enabled", "potential"})
_SPECIFIC_VALUE = re.compile(r"^(c|cu|rel|s|sr):[A-Za-z_0-9]+$")
_TAG_SCOPE = re.compile(r"^c:[A-Za-z0-9_]+$")
_EVENT_ID = re.compile(r"^[A-Za-z_][A-Za-z_0-9]*\.\d+$")
_NEGATIONS = frozenset({"NOT", "NOR", "NAND"})


def era_of_year(year: float) -> int:
    era = 1
    for i, start in enumerate(ERA_YEAR):
        if year >= start:
            era = i
    return era


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------

@dataclass
class Event:
    id: str
    side: str
    file: str
    block: list
    hidden: bool = False
    once: bool = False
    cooldown_years: float | None = None
    cooldown_unresolved: bool = False
    kind: str = "country_event"


@dataclass
class Universe:
    """One side's script, or both merged."""
    events: dict = field(default_factory=dict)             # id -> Event
    on_actions: dict = field(default_factory=lambda: defaultdict(list))  # name -> [(side, block)]
    journal: dict = field(default_factory=dict)            # name -> (side, block)
    effects: dict = field(default_factory=dict)            # name -> block
    triggers: dict = field(default_factory=dict)           # name -> block
    constants: dict = field(default_factory=dict)          # script value name -> number
    tech_era: dict = field(default_factory=dict)           # technology -> era index
    others: list = field(default_factory=list)             # (dir, name, side, block)


def _txt_files(root: str):
    for base, _dirs, files in os.walk(root):
        for f in sorted(files):
            if f.endswith(".txt"):
                yield os.path.join(base, f)


def _read(path: str) -> str:
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        return fh.read()


def _entries(path: str):
    """Top-level `name = { }` (or `name = value`) entries of one file."""
    for key, op, val in parse(_read(path)):
        if key is None or op is None or key.startswith("@"):
            continue
        yield _DIRECTIVE.sub("", key), key, val


def _duration_years(block, constants) -> tuple[float | None, bool]:
    """`{ days = 30 }` -> years. (None, True) when the value is not a number."""
    if not isinstance(block, list):
        n = number(block)
        return (n / 365.0, False) if n is not None else (None, True)
    total, seen, unresolved = 0.0, False, False
    for unit, per_year in (("days", 365.0), ("weeks", 52.0), ("months", 12.0), ("years", 1.0)):
        v = get(block, unit)
        if v is None:
            continue
        seen = True
        n = number(v) if not isinstance(v, list) else None
        if n is None and isinstance(v, str):
            n = constants.get(v)
        if n is None:
            unresolved = True
        else:
            total += n / per_year
    if not seen or unresolved:
        return None, unresolved
    return total, False


def load_side(u: Universe, root: str, side: str, firing_words: set | None = None) -> None:
    """Add one side's script to `u`. Vanilla first, then the mod: a later
    definition of an event, effect, trigger or journal entry replaces the
    earlier one, and on-action declarations add up."""
    common = os.path.join(root, "common")
    for path in _txt_files(os.path.join(common, "script_values")):
        for name, _raw, val in _entries(path):
            n = number(val) if not isinstance(val, list) else None
            if n is not None:
                u.constants[name] = n
    for path in _txt_files(os.path.join(common, "technology", "technologies")):
        for name, _raw, val in _entries(path):
            if isinstance(val, list):
                m = re.match(r"era_(\d+)$", str(get(val, "era", "")))
                if m:
                    u.tech_era[name] = min(int(m.group(1)), N_ERA - 1)
    for sub, store in (("scripted_effects", u.effects), ("scripted_triggers", u.triggers)):
        for path in _txt_files(os.path.join(common, sub)):
            for name, _raw, val in _entries(path):
                if isinstance(val, list):
                    store[name] = val
    for path in _txt_files(os.path.join(common, "on_actions")):
        for name, _raw, val in _entries(path):
            if isinstance(val, list):
                u.on_actions[name].append((side, val))
    for path in _txt_files(os.path.join(common, "journal_entries")):
        for name, raw, val in _entries(path):
            if not isinstance(val, list):
                continue
            if raw.startswith(("INJECT", "TRY_INJECT")) and name in u.journal:
                u.journal[name] = (u.journal[name][0], u.journal[name][1] + val)
            else:
                u.journal[name] = (side, val)
    for path in _txt_files(os.path.join(root, "events")):
        rel = os.path.relpath(path, root)
        if os.path.basename(path).startswith(DEBUG_PREFIX):
            continue
        for name, _raw, val in _entries(path):
            if not isinstance(val, list) or not _EVENT_ID.match(name):
                continue
            ev = Event(name, side, rel, val)
            ev.hidden = unquote(get(val, "hidden", "no")) == "yes"
            ev.once = unquote(get(val, "fire_only_once", "no")) == "yes"
            ev.kind = str(get(val, "type", "country_event"))
            cd = get(val, "cooldown")
            if cd is not None:
                ev.cooldown_years, ev.cooldown_unresolved = _duration_years(cd, u.constants)
            u.events[name] = ev
    # Everything else under common/ that can reach a trigger_event.
    words = firing_words if firing_words is not None else set()
    words |= {"trigger_event", "add_journal_entry"} | firing_effects(u)
    if not os.path.isdir(common):
        return
    for sub in sorted(os.listdir(common)):
        if sub in SKIP_DIRS or not os.path.isdir(os.path.join(common, sub)):
            continue
        for path in _txt_files(os.path.join(common, sub)):
            text = _read(path)
            if "trigger_event" not in text and "add_journal_entry" not in text \
                    and not (set(re.findall(r"[A-Za-z_0-9]+", text)) & words):
                continue
            for key, op, val in parse(text):
                if key is not None and op is not None and isinstance(val, list):
                    u.others.append((sub, _DIRECTIVE.sub("", key), side, val))


def firing_effects(u: Universe) -> set:
    """The scripted effects that can reach a `trigger_event` or `add_journal_entry`."""
    def words(block, out):
        for k, _op, v in block:
            if k:
                out.add(k)
            if isinstance(v, list):
                words(v, out)
        return out
    uses = {name: words(body, set()) for name, body in u.effects.items()}
    firing = {n for n, w in uses.items() if "trigger_event" in w or "add_journal_entry" in w}
    changed = True
    while changed:
        changed = False
        for n, w in uses.items():
            if n not in firing and (w & firing or any("$" in x for x in w)):
                firing.add(n)
                changed = True
    return firing


# --------------------------------------------------------------------------
# Gates: is a trigger specific to some countries, and from which era can it pass
# --------------------------------------------------------------------------

class Gates:
    def __init__(self, u: Universe):
        self.u = u
        self._memo: dict = {}
        self._open: set = set()

    def of(self, block) -> tuple[bool, int]:
        """(specific, era) of a trigger block, its lines ANDed."""
        spec, era = False, 0
        for item in block or []:
            s, e = self._item(item)
            spec = spec or s
            era = max(era, e)
        return spec, era

    def _item(self, item) -> tuple[bool, int]:
        key, op, val = item
        if key is None:
            return self.of(val) if isinstance(val, list) else (False, 0)
        if key in _NEGATIONS or key in ("trigger_if", "trigger_else_if", "trigger_else") or op == "!=":
            return False, 0
        if key == "OR" and isinstance(val, list):
            parts = [self._item(i) for i in val]
            if not parts:
                return False, 0
            return all(s for s, _e in parts), min(e for _s, e in parts)
        if key == "always" and unquote(val) == "no":
            return True, 0
        if key == "has_technology_researched" and isinstance(val, str):
            return False, self.u.tech_era.get(unquote(val), 0)
        if key == "game_date" and op in (">", ">=") and isinstance(val, str):
            m = re.match(r"(\d{4})", unquote(val))
            return (False, era_of_year(int(m.group(1)))) if m else (False, 0)
        if isinstance(val, list):
            if key in self.u.triggers:
                return self._named(key)
            return self.of(val)
        if key in self.u.triggers:
            return self._named(key) if unquote(val) == "yes" else (False, 0)
        if _TAG_SCOPE.match(key) and op in ("=", "?=", "=="):
            return True, 0
        if isinstance(val, str) and _SPECIFIC_VALUE.match(unquote(val)) and key != "exists":
            return True, 0
        return False, 0

    def _named(self, name) -> tuple[bool, int]:
        if name in self._memo:
            return self._memo[name]
        if name in self._open:
            return False, 0
        self._open.add(name)
        result = self.of(self.u.triggers[name])
        self._open.discard(name)
        self._memo[name] = result
        return result


# --------------------------------------------------------------------------
# Emissions: what one body fires, with the chance of each
# --------------------------------------------------------------------------

@dataclass
class Emit:
    kind: str            # "event", "on_action", "je"
    name: str
    p_all: float         # chance, every gate open
    p_gen: float         # chance, specific gates shut
    random: bool         # a chance sits on the way
    era: int = 0
    group: tuple | None = None   # (variable, years or None, calls or None)

    def scaled(self, pa, pg, rnd, era, group):
        return Emit(self.kind, self.name, self.p_all * pa, self.p_gen * pg, self.random or rnd,
                    max(self.era, era), self.group or group)


def _unguarded_vars(limit) -> set:
    """V for each `NOT = { has_variable = V }` in a limit."""
    out = set()
    for key, _op, val in limit or []:
        if key in ("NOT", "NOR") and isinstance(val, list):
            for k, _o, v in val:
                if k in ("has_variable", "has_global_variable") and isinstance(v, str):
                    out.add(unquote(v))
    return out


def _variable_sets(block, constants, out=None) -> dict:
    """V -> ("years", n) | ("calls", n) | ("flag", None) for each
    `set_variable` / `set_global_variable` under `block`."""
    out = {} if out is None else out
    for key, _op, val in block:
        if key in ("set_variable", "set_global_variable") and isinstance(val, str):
            out.setdefault(unquote(val), ("flag", None))
        elif key in ("set_variable", "set_global_variable") and isinstance(val, list):
            name = unquote(get(val, "name"))
            if isinstance(name, str):
                years, _unres = _duration_years(val, constants)
                if years:
                    out[name] = ("years", years)
                else:
                    n = number(get(val, "value")) if not isinstance(get(val, "value"), list) else None
                    out.setdefault(name, ("calls", n) if n and n > 0 else ("flag", None))
        if isinstance(val, list) and key not in NOT_RUN:
            _variable_sets(val, constants, out)
    return out


def merge(emits: list) -> list:
    """One Emit per target and kind of route, the chances added up."""
    acc: dict = {}
    for e in emits:
        key = (e.kind, e.name, e.random, e.era, e.group)
        if key in acc:
            # One run of a body shows one country a given event once at most.
            acc[key].p_all = min(1.0, acc[key].p_all + e.p_all)
            acc[key].p_gen = min(1.0, acc[key].p_gen + e.p_gen)
        else:
            acc[key] = Emit(e.kind, e.name, e.p_all, e.p_gen, e.random, e.era, e.group)
    return list(acc.values())


def variable_census(u: Universe) -> tuple[set, dict]:
    """(every variable some script removes, variable -> the step some script
    counts it down by). A flag that is removed is a latch that reopens, not a
    once-a-game mark; one that is counted down is a cooldown counter."""
    removed: set = set()
    steps: dict = {}

    def go(block):
        for key, _op, val in block:
            if key in ("remove_variable", "remove_global_variable") and isinstance(val, str):
                removed.add(unquote(val))
            elif key in ("change_variable", "change_global_variable") and isinstance(val, list):
                name = unquote(get(val, "name"))
                add, sub = number(get(val, "add")), number(get(val, "subtract"))
                step = -add if add is not None and add < 0 else sub
                if isinstance(name, str) and step and step > 0:
                    steps.setdefault(name, step)
            if isinstance(val, list):
                go(val)

    for body in u.effects.values():
        go(body)
    for ev in u.events.values():
        go(ev.block)
    for decls in u.on_actions.values():
        for _side, block in decls:
            go(block)
    for _side, block in u.journal.values():
        go(block)
    for _sub, _name, _side, block in u.others:
        go(block)
    return removed, steps


class Walker:
    def __init__(self, u: Universe, gates: Gates, once_years: float = 300.0):
        self.u, self.gates = u, gates
        self.once_years = once_years
        self.removed, self.steps = variable_census(u)
        self._cache: dict = {}
        self._stack: list = []
        self.unresolved_chances = 0

    # -- weights -----------------------------------------------------------
    def _max_weight(self, key, entry) -> float:
        w = number(key)
        if w is None:
            w = self.u.constants.get(key, 1.0)
        for mod in get_all(entry, "modifier"):
            if isinstance(mod, list):
                w = self._raise(w, mod)
        return max(w, 0.0)

    def _raise(self, w, block) -> float:
        for k, _op, v in block:
            n = number(v) if not isinstance(v, list) else None
            if k == "add" and n and n > 0:
                w += n
            elif k in ("multiply", "factor") and n and n > 1:
                w *= n
            elif k in ("if", "else_if", "else") and isinstance(v, list):
                w = self._raise(w, v)
        return w

    # -- the walk ----------------------------------------------------------
    def body(self, block) -> list:
        out: list = []
        self._walk(block, 1.0, 1.0, False, 0, None, out)
        return merge(out)

    def effect(self, name, args: dict) -> list:
        key = (name, tuple(sorted(args.items())))
        if key in self._cache:
            return self._cache[key]
        if name in self._stack or len(self._stack) > 40:
            return []
        self._stack.append(name)
        result = self.body(substitute(self.u.effects[name], args))
        self._stack.pop()
        self._cache[key] = result
        return result

    def _fires(self, block) -> bool:
        return bool(self.body(block))

    def _walk(self, block, pa, pg, rnd, era, group, out) -> None:
        i = 0
        while i < len(block):
            key, op, val = block[i]
            i += 1
            if key is None:
                if isinstance(val, list):
                    self._walk(val, pa, pg, rnd, era, group, out)
                continue
            if key in NOT_RUN or key in TRIGGER_KEYS:
                continue
            if key == "trigger_event":
                self._trigger_event(val, pa, pg, rnd, era, group, out)
            elif key == "add_journal_entry":
                name = unquote(get(val, "type")) if isinstance(val, list) else unquote(val)
                if isinstance(name, str):
                    out.append(Emit("je", name, pa, pg, rnd, era, group))
            elif key == "random" and isinstance(val, list):
                c = get(val, "chance")
                n = number(c) if not isinstance(c, list) else None
                if n is None and isinstance(c, str):
                    n = self.u.constants.get(c)
                if n is None:
                    self.unresolved_chances += 1
                    n = 100.0
                f = max(0.0, min(1.0, n / 100.0))
                self._walk(val, pa * f, pg * f, True, era, group, out)
            elif key == "random_list" and isinstance(val, list):
                self._random_list(val, pa, pg, rnd, era, group, out)
            elif key == "if" and isinstance(val, list):
                chain = [val]
                while i < len(block) and block[i][0] in ("else_if", "else") and isinstance(block[i][2], list):
                    chain.append(block[i][2])
                    i += 1
                self._branches(chain, pa, pg, rnd, era, group, out)
            elif key == "switch" and isinstance(val, list):
                self._branches([v for k, _o, v in val if k != "trigger" and isinstance(v, list)],
                               pa, pg, rnd, era, group, out, limits=False)
            elif key in self.u.effects:
                args = {}
                if isinstance(val, list):
                    args = {k: v for k, _o, v in val if k and isinstance(v, str)}
                elif unquote(val) == "no":
                    continue
                for e in self.effect(key, args):
                    out.append(e.scaled(pa, pg, rnd, era, group))
            elif isinstance(val, list):
                # A scope change or an iterator. A tag scope sends to that
                # tag, not to the generic country.
                self._walk(val, pa, 0.0 if _TAG_SCOPE.match(key) else pg, rnd, era, group, out)

    def _trigger_event(self, val, pa, pg, rnd, era, group, out) -> None:
        if isinstance(val, list):
            oa = get(val, "on_action")
            if isinstance(oa, str):
                out.append(Emit("on_action", unquote(oa), pa, pg, rnd, era, group))
                return
            val = get(val, "id")
        if isinstance(val, str):
            out.append(Emit("event", unquote(val), pa, pg, rnd, era, group))

    def _guard_group(self, trigger, body):
        """The cooldown a guarded body carries: it runs behind
        `NOT = { has_variable = V }` and sets V. A timed V is that long; a V
        the same body counts down is that many runs; a V nothing ever removes
        is once a game."""
        guards = _unguarded_vars(trigger) if isinstance(trigger, list) else set()
        if not guards:
            return None
        sets = _variable_sets(body, self.u.constants)
        for var in sorted(guards):
            if var not in sets:
                continue
            how, n = sets[var]
            if how == "years":
                return (var, n, None)
            if how == "calls" and var in self.steps:
                return (var, None, n / self.steps[var])
            if var not in self.removed and var not in self.steps:
                return (var, self.once_years, None)
        return None

    def _branches(self, chain, pa, pg, rnd, era, group, out, limits=True) -> None:
        """`if` / `else_if` / `else`: at most one runs. Branches that fire
        share the rate equally, over the live ones in each scenario."""
        walked = []
        for body in chain:
            limit = get(body, "limit") if limits else None
            spec, e = self.gates.of(limit) if isinstance(limit, list) else (False, 0)
            g = group or self._guard_group(limit, body)
            sub: list = []
            self._walk(body, 1.0, 0.0 if spec else 1.0, False, e, g, sub)
            walked.append(merge(sub))
        firing = [s for s in walked if s]
        n_all = max(1, len(firing))
        n_gen = max(1, sum(1 for s in firing if any(e.p_gen > 0 for e in s)))
        for sub in firing:
            for e in sub:
                out.append(e.scaled(pa / n_all, pg / n_gen, rnd, era, group))

    def _random_list(self, val, pa, pg, rnd, era, group, out) -> None:
        entries = []
        for key, _op, entry in val:
            if not isinstance(entry, list) or key is None:
                continue
            trig = get(entry, "trigger")
            spec, e = self.gates.of(trig) if isinstance(trig, list) else (False, 0)
            sub: list = []
            self._walk(entry, 1.0, 1.0, False, e, group or self._guard_group(trig, entry), sub)
            entries.append((self._max_weight(key, entry), spec, merge(sub)))
        total_all = sum(w for w, _s, _sub in entries)
        total_gen = sum(w for w, s, _sub in entries if not s)
        # A list with a "nothing happens" entry limits how often; one without
        # only chooses between outcomes of whatever ran it.
        limits = any(w > 0 and not sub for w, _s, sub in entries)
        for w, spec, sub in entries:
            if not sub or w <= 0:
                continue
            fa = w / total_all if total_all else 0.0
            fg = 0.0 if spec or not total_gen else w / total_gen
            for e in sub:
                out.append(e.scaled(pa * fa, pg * fg, rnd or limits, era, group))

    # -- on-action and journal-entry bodies ---------------------------------
    def dispatch(self, block) -> list:
        """An on-action declaration, or one pulse of a journal entry."""
        out: list = []
        trig = get(block, "trigger")
        spec, era = self.gates.of(trig) if isinstance(trig, list) else (False, 0)
        pg0 = 0.0 if spec else 1.0
        for key, _op, val in block:
            if not isinstance(val, list):
                continue
            if key in ("events", "on_actions", "first_valid", "first_valid_on_action"):
                kind = "on_action" if "on_action" in key else "event"
                names = [k for k, op, _v in val if op is None and k]
                first = key.startswith("first_valid")
                for n, name in enumerate(names):
                    share = (1.0 if n == 0 else 0.0) if first else 1.0
                    if share:
                        out.append(Emit(kind, name, share, share * pg0, False, era))
            elif key in ("random_events", "random_on_actions"):
                self._pool(val, "on_action" if "on_action" in key else "event", pg0, era, out)
            elif key == "effect":
                self._walk(val, 1.0, pg0, False, era, None, out)
        return merge(out)

    def _pool(self, val, kind, pg0, era, out) -> None:
        chance = number(get(val, "chance_to_happen", "100"))
        chance = 1.0 if chance is None else chance / 100.0
        none_w = 0.0
        no_event = get(val, "chance_of_no_event")
        if no_event is not None:
            n = number(get(no_event, "value")) if isinstance(no_event, list) else number(no_event)
            none_w_pct = (n or 0.0) / 100.0
        else:
            none_w_pct = 0.0
        picks = []
        for key, op, v in val:
            w = number(key)
            if w is None or op is None or not isinstance(v, str):
                continue
            if unquote(v) == "0":
                none_w += w
            else:
                picks.append((w, unquote(v)))
        specific = {name: self._target_specific(kind, name) for _w, name in picks}
        total_all = none_w + sum(w for w, _n in picks)
        total_gen = none_w + sum(w for w, n in picks if not specific[n])
        base = chance * (1.0 - min(1.0, none_w_pct))
        for w, name in picks:
            pa = base * w / total_all if total_all else 0.0
            pg = 0.0 if specific[name] or not total_gen else base * w / total_gen
            out.append(Emit(kind, name, pa, pg * pg0, base < 1.0 or none_w > 0, era))

    def _target_specific(self, kind, name) -> bool:
        if kind == "event":
            ev = self.u.events.get(name)
            trig = get(ev.block, "trigger") if ev else None
        else:
            decls = self.u.on_actions.get(name) or []
            trig = get(decls[0][1], "trigger") if len(decls) == 1 else None
        return self.gates.of(trig)[0] if isinstance(trig, list) else False

    def event(self, ev: Event) -> list:
        out: list = []
        for key in ("immediate", "after"):
            for block in get_all(ev.block, key):
                if isinstance(block, list):
                    self._walk(block, 1.0, 1.0, False, 0, None, out)
        options = [o for o in get_all(ev.block, "option") if isinstance(o, list)]
        gen_live = []
        for o in options:
            trig = get(o, "trigger")
            gen_live.append(not (isinstance(trig, list) and self.gates.of(trig)[0]))
        n_all, n_gen = max(1, len(options)), max(1, sum(gen_live))
        for o, live in zip(options, gen_live):
            self._walk(o, 1.0 / n_all, (1.0 / n_gen) if live else 0.0, False, 0, None, out)
        return merge(out)


# --------------------------------------------------------------------------
# The graph and the propagation
# --------------------------------------------------------------------------
# A rate is a (N_ERA, 2) array: by era, the random rate and the state-driven
# rate once that era's gates are open.

def zeros():
    return np.zeros((N_ERA, 2))


def era_mask(era: int):
    m = np.zeros((N_ERA, 1))
    m[max(era, 0):] = 1.0
    return m


_MASKS = [era_mask(e) for e in range(N_ERA + 1)]


def push(dst, src, p, random, era, factor=None):
    """Add `src` times `p` to `dst`, from `era` on."""
    part = src * p
    if factor is not None:
        part = part * factor
    if random:
        part = np.column_stack((part.sum(axis=1), np.zeros(N_ERA)))
    dst += part * _MASKS[era]


def je_standing(block) -> bool:
    """True when nothing concludes the entry but an `invalid_outcome`: it runs
    for the rest of the game. A `timeout` or any other outcome makes it an
    episode."""
    if get(block, "timeout") is not None or get(block, "complete") is not None:
        return False
    for outcome in get_all(block, "outcome"):
        if not isinstance(outcome, list):
            continue
        flags = get(outcome, "flags")
        names = {k for k, _o, _v in flags} if isinstance(flags, list) else set()
        if "invalid_outcome" not in names:
            return False
    return True


@dataclass
class Result:
    scenario: str
    event_out: dict          # event id -> (N_ERA, 2) rate after its caps
    je_active: dict          # je -> first era active, or None
    reached: set
    groups: dict             # variable -> years


class Model:
    def __init__(self, u: Universe, years: float):
        self.u = u
        self.years = years
        self.gates = Gates(u)
        self.walker = Walker(u, self.gates, years)
        self.edges: dict = {}       # node -> [Emit]
        self.event_gate: dict = {}  # event -> (specific, era, cooldown group)
        self.je_gate: dict = {}     # je -> (auto, specific, era)
        self.standing: dict = {}    # je -> bool
        self.roots_other: list = []  # (class, label, [Emit])
        self._build()

    def _build(self):
        u, w = self.u, self.walker
        for eid, ev in u.events.items():
            self.edges[("event", eid)] = w.event(ev)
            trig = get(ev.block, "trigger")
            spec, era = self.gates.of(trig) if isinstance(trig, list) else (False, 0)
            group = w._guard_group(trig, ev.block)
            if group and group[1] is None:
                group = None     # a counted-down variable needs the run rate of its counter
            self.event_gate[eid] = (spec, era, group)
        for name, decls in u.on_actions.items():
            out = []
            for _side, block in decls:
                out.extend(w.dispatch(block))
            self.edges[("on_action", name)] = merge(out)
        for name, (_side, block) in u.journal.items():
            possible = get(block, "possible")
            spec, era = self.gates.of(possible) if isinstance(possible, list) else (False, 0)
            self.je_gate[name] = (isinstance(possible, list), spec, era)
            self.standing[name] = je_standing(block)
            for pulse in JE_PULSES:
                out = []
                for pb in get_all(block, pulse):
                    if isinstance(pb, list):
                        out.extend(w.dispatch(pb))
                if out:
                    self.edges[("je_pulse", name, pulse)] = merge(out)
            one_off = []
            for key in JE_ONE_OFF:
                for b in get_all(block, key):
                    if isinstance(b, list):
                        one_off.extend(w.body(b))
            for outcome in get_all(block, "outcome"):
                if isinstance(outcome, list):
                    one_off.extend(w.body(outcome))
            self.edges[("je_once", name)] = merge(one_off)
        for sub, name, _side, block in u.others:
            emits = w.body(block)
            if emits:
                self.roots_other.append(("player" if sub in PLAYER_DIRS else "reactive", f"{sub}/{name}", emits))
        self.loop_edges = self._cut_loops()
        plain: dict = defaultdict(list)     # event -> has each no-chance edge into it a guard?
        for emits in self.edges.values():
            for e in emits:
                if e.kind == "event" and not e.random:
                    plain[e.name].append(e.group is not None)
        self.route_capped = {eid: all(flags) for eid, flags in plain.items()}
        listed = {e.name for emits in self.edges.values() for e in emits if e.kind == "on_action"}
        self.reactive_on_actions = [n for n in u.on_actions
                                    if n not in PULSES and n not in ASSUMED_RATES and n not in listed]

    def _cut_loops(self) -> int:
        """Drop the edges that close a loop between events and on-actions: an
        event whose option reopens it is a menu or a state machine, and a walk
        that takes every condition as true would go round it for ever. Each
        pass is then counted once. The walk starts where a loop is entered
        (the on-actions, then events something other than an event fires), so
        the edge dropped is the one that returns. Returns how many were dropped."""
        nodes = [n for n in self.edges if n[0] in ("event", "on_action")]
        entered = {(e.kind, e.name) for n, emits in self.edges.items() if n[0] != "event" for e in emits}
        entered |= {(e.kind, e.name) for _c, _l, emits in self.roots_other for e in emits}
        order = sorted(nodes, key=lambda n: (n[0] != "on_action", n not in entered))
        state: dict = {}          # node -> 1 while on the walk's stack, 2 when done
        back: set = set()
        for root in order:
            if root in state:
                continue
            state[root] = 1
            work = [(root, iter(self.edges[root]))]
            while work:
                node, it = work[-1]
                for e in it:
                    nxt = (e.kind, e.name)
                    if nxt not in self.edges or e.kind == "je":
                        continue
                    if state.get(nxt) == 1:
                        back.add((node, nxt))
                    elif nxt not in state:
                        state[nxt] = 1
                        work.append((nxt, iter(self.edges[nxt])))
                        break
                else:
                    state[node] = 2
                    work.pop()
        dropped = 0
        for node in nodes:
            keep = [e for e in self.edges[node] if (node, (e.kind, e.name)) not in back]
            dropped += len(self.edges[node]) - len(keep)
            self.edges[node] = keep
        return dropped

    # -- one propagation ----------------------------------------------------
    def run(self, scenario: str, roots: str, je_active: dict | None, episodes: bool = True) -> Result:
        """`roots`: "rate" (the clocked roots, at their rates), or "reach" /
        "reactive" / "player" (unit mass, to see what is reachable).
        `episodes=False` leaves out the pulses of entries that conclude."""
        gen = scenario == "generic"
        P = (lambda e: e.p_gen) if gen else (lambda e: e.p_all)
        inflow: dict = defaultdict(zeros)
        ev_out: dict = {}
        active = dict(je_active) if je_active is not None else {}
        group_years: dict = {}
        group_factor: dict = {}
        unit = np.column_stack((np.zeros(N_ERA), np.ones(N_ERA)))

        def seed(target: dict):
            if roots in ("rate", "reach"):
                for name, rate in list(PULSES.items()) + list(ASSUMED_RATES.items()):
                    if name in self.u.on_actions:
                        target[("on_action", name)] += unit * rate
            if roots in ("reach", "reactive"):
                for name in self.reactive_on_actions:
                    target[("on_action", name)] += unit
            for cls, _label, emits in self.roots_other:
                if roots == "reach" or roots == cls:
                    for e in emits:
                        if P(e) > 0:
                            push(target[(e.kind, e.name)], unit, P(e), e.random, e.era)

        prev_total = -1.0
        for _round in range(60):
            new: dict = defaultdict(zeros)
            seed(new)
            flows: dict = defaultdict(lambda: np.zeros((N_ERA, 1)))   # group variable -> hazard by era
            if je_active is None:
                for name, (auto, spec, era) in self.je_gate.items():
                    first = era if auto and not (gen and spec) else None
                    hit = np.nonzero(inflow[("je", name)].sum(axis=1) > 0)[0]
                    if len(hit):
                        first = int(hit[0]) if first is None else min(first, int(hit[0]))
                    active[name] = first
            for node, emits in self.edges.items():
                kind = node[0]
                if kind == "event":
                    src = self._event_out(node[1], inflow[node], gen, group_factor)
                    ev_out[node[1]] = src
                elif kind == "on_action":
                    src = inflow[node]
                elif kind == "je_pulse":
                    first = active.get(node[1])
                    if first is None or roots in ("reactive", "player"):
                        continue
                    if not episodes and not self.standing[node[1]]:
                        continue
                    src = unit * JE_PULSES[node[2]] * _MASKS[first]
                else:   # je_once
                    first = active.get(node[1])
                    if first is None or roots == "rate":
                        continue
                    src = unit * _MASKS[first]
                calls = float(src[-1].sum())
                if calls <= 0:
                    continue
                for e in emits:
                    p = P(e)
                    if p <= 0:
                        continue
                    factor = None
                    if e.group:
                        var, years, n_calls = e.group
                        if years is None and n_calls:
                            years = n_calls / calls
                        if years:
                            group_years[var] = years
                            flows[var] += src.sum(axis=1, keepdims=True) * p * _MASKS[e.era]
                            factor = group_factor.get(var)
                    push(new[(e.kind, e.name)], src, p, e.random, e.era, factor)
            for eid, (_spec, _era, group) in self.event_gate.items():
                if group and ("event", eid) in inflow:
                    group_years[group[0]] = group[1]
                    flows[group[0]] += inflow[("event", eid)].sum(axis=1, keepdims=True)
            group_factor = {var: 1.0 / (1.0 + hz * group_years[var]) for var, hz in flows.items()}
            total = float(sum(v[-1].sum() for v in new.values()))
            inflow = new
            if abs(total - prev_total) <= 1e-9 * max(1.0, total) and _round > 2:
                break
            prev_total = total
        reached = {n[1] for n, vec in inflow.items() if n[0] == "event" and vec[-1].sum() > 0}
        return Result(scenario, ev_out, active, reached, group_years)

    def _event_out(self, eid, arrived, gen, group_factor):
        """An event's own gate and caps, applied to what arrives."""
        ev = self.u.events[eid]
        spec, era, group = self.event_gate[eid]
        if gen and spec:
            return zeros()
        total = arrived.sum(axis=1, keepdims=True)
        capped = np.minimum(total, 366.0)
        if ev.cooldown_years:
            capped = capped / (1.0 + capped * ev.cooldown_years)
        if group and group[0] in group_factor:
            capped = capped * group_factor[group[0]]
        if ev.once:
            capped = np.minimum(capped, -np.expm1(-capped * self.years) / self.years)
        with np.errstate(divide="ignore", invalid="ignore"):
            scale = np.where(total > 0, capped / total, 0.0)
        return arrived * scale * _MASKS[era]


# --------------------------------------------------------------------------
# The report
# --------------------------------------------------------------------------

@dataclass
class Analysis:
    u: Universe
    model: Model
    always: dict             # scenario -> Result: pulses and standing entries
    full: dict               # scenario -> Result: the episodes' pulses too
    reach_class: dict        # event id -> always | episode | reactive | player | unreached


CLASSES = (
    ("always", "on a clock all game (a pulse, or a journal entry that never concludes)"),
    ("episode", "on a clock only while a journal entry that concludes is running"),
    ("reactive", "only from something that happens (a law, a war, an entry starting or ending)"),
    ("player", "only from a button, decision or interaction"),
    ("unreached", "no route found"),
)


def analyse(roots: list, years: float) -> Analysis:
    u = Universe()
    for root, side in roots:
        load_side(u, root, side)
    model = Model(u, years)
    always, full, reach = {}, {}, {}
    for scenario in ("generic", "all"):
        reach[scenario] = model.run(scenario, "reach", None)
        always[scenario] = model.run(scenario, "rate", reach[scenario].je_active, episodes=False)
        full[scenario] = model.run(scenario, "rate", reach[scenario].je_active)
    reactive = model.run("all", "reactive", reach["all"].je_active).reached
    player = model.run("all", "player", reach["all"].je_active).reached

    def fired(res):
        return {e for e, r in res.event_out.items() if r[-1].sum() > 0}
    on_always, on_full = fired(always["all"]), fired(full["all"])
    classes = {}
    for eid in u.events:
        if eid in on_always:
            classes[eid] = "always"
        elif eid in on_full:
            classes[eid] = "episode"
        elif eid in reactive or eid in reach["all"].reached - player:
            classes[eid] = "reactive"
        elif eid in player:
            classes[eid] = "player"
        else:
            classes[eid] = "unreached"
    return Analysis(u, model, always, full, classes)


def _visible(a: Analysis, side=None):
    return [ev for ev in a.u.events.values() if not ev.hidden and (side is None or ev.side == side)]


def _capped(a: Analysis, ev: Event) -> bool:
    """Something the script shows limits the event: its own cooldown or
    once-only mark, a guard variable in its trigger, or a guard variable on
    every route that reaches it with no chance."""
    if ev.cooldown_years or ev.once or a.model.event_gate[ev.id][2]:
        return True
    return a.model.route_capped.get(ev.id, False)


def totals(a: Analysis, res: Result, side: str):
    """By era: (random rate, state-driven rate its cooldowns allow, state-driven events with no cap)."""
    rnd, det, loose = np.zeros(N_ERA), np.zeros(N_ERA), np.zeros(N_ERA, dtype=int)
    for ev in _visible(a, side):
        r = res.event_out.get(ev.id)
        if r is None:
            continue
        rnd += r[:, 0]
        if _capped(a, ev):
            det += r[:, 1]
        else:
            loose += (r[:, 1] > 0).astype(int)
    return rnd, det, loose


def namespace(eid: str) -> str:
    return eid.rsplit(".", 1)[0]


def namespace_rows(a: Analysis, side: str, scenario: str = "generic") -> dict:
    """namespace -> [visible events, always-on random, episode random, state-driven cap, uncapped, first era]."""
    rows: dict = defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0, N_ERA])
    always, full = a.always[scenario].event_out, a.full[scenario].event_out
    for ev in _visible(a, side):
        row = rows[namespace(ev.id)]
        row[0] += 1
        ra, rf = always.get(ev.id), full.get(ev.id)
        if rf is None:
            continue
        row[1] += ra[-1, 0]
        row[2] += rf[-1, 0] - ra[-1, 0]
        if _capped(a, ev):
            row[3] += ra[-1, 1]
        elif ra[-1, 1] > 0:
            row[4] += 1
        hit = np.nonzero(rf.sum(axis=1) > 0)[0]
        if len(hit):
            row[5] = min(row[5], int(hit[0]))
    return rows


def episode_rows(a: Analysis, scenario: str = "generic") -> list:
    """(entry, side, pulses, popups a year its own pulses fire directly while it runs)."""
    out = []
    P = (lambda e: e.p_gen) if scenario == "generic" else (lambda e: e.p_all)
    for name, (side, _block) in a.u.journal.items():
        if a.model.standing[name] or a.full[scenario].je_active.get(name) is None:
            continue
        rate, pulses = 0.0, []
        for pulse, freq in JE_PULSES.items():
            emits = a.model.edges.get(("je_pulse", name, pulse))
            if not emits:
                continue
            pulses.append(pulse.replace("on_", "").replace("_pulse", ""))
            for e in emits:
                ev = a.u.events.get(e.name) if e.kind == "event" else None
                if ev is None or ev.hidden or (scenario == "generic" and a.model.event_gate[ev.id][0]):
                    continue
                r = freq * P(e)
                if ev.cooldown_years:
                    r = r / (1.0 + r * ev.cooldown_years)
                rate += r
        if rate > 0:
            out.append((name, side, "/".join(pulses), rate))
    return sorted(out, key=lambda t: -t[3])


def render(a: Analysis, years: float, top: int) -> str:
    L = []
    w = L.append
    w("# Event rate report")
    w("")
    w("Static estimate of event popups per country per year, vanilla beside the mod, from "
      "`scripts/analysis/event_rate_report.py`. The script's docstring gives the model. These are "
      "what script allows when its conditions hold, not measurements: read the columns against "
      "each other, not as counts a game will show.")
    w("")
    w("## Inventory of visible events")
    w("")
    w("| Fires | Vanilla | Mod |")
    w("|---|---:|---:|")
    v_ev, m_ev = _visible(a, "vanilla"), _visible(a, "mod")
    for cls, text in CLASSES:
        w(f"| {text} | {sum(1 for e in v_ev if a.reach_class[e.id] == cls)} "
          f"| {sum(1 for e in m_ev if a.reach_class[e.id] == cls)} |")
    w(f"| **All visible events** | {len(v_ev)} | {len(m_ev)} |")
    w(f"| of them `fire_only_once` | {sum(e.once for e in v_ev)} | {sum(e.once for e in m_ev)} |")
    w(f"| of them with a `cooldown` | {sum(bool(e.cooldown_years) for e in v_ev)} "
      f"| {sum(bool(e.cooldown_years) for e in m_ev)} |")
    standing = defaultdict(int)
    episodic = defaultdict(int)
    for name, (side, _b) in a.u.journal.items():
        if any(("je_pulse", name, p) in a.model.edges for p in JE_PULSES):
            (standing if a.model.standing[name] else episodic)[side] += 1
    w(f"| Journal entries whose pulses fire events: never conclude | {standing['vanilla']} | {standing['mod']} |")
    w(f"| Journal entries whose pulses fire events: conclude | {episodic['vanilla']} | {episodic['mod']} |")
    w("")
    for scenario, title, blurb in (
            ("generic", "Always-on load, generic country",
             "Every condition passes except the ones that name a tag, culture, religion or region: "
             "the load on a country no flavor content is written for."),
            ("all", "Always-on load, every gate open",
             "The flavor conditions pass too. No one country sees all of it; a major with its own "
             "content sits between this table and the one above.")):
        w(f"## {title}")
        w("")
        w(blurb + " Popups per country-year from the pulses and from journal entries that never "
          "conclude, once each era's technology gates are open.")
        w("")
        w("| Era | From about | Vanilla random | Mod random | Mod share | Vanilla state-driven cap "
          "| Mod state-driven cap | Uncapped state-driven events (vanilla / mod) |")
        w("|---|---|---:|---:|---:|---:|---:|---:|")
        van, mod = totals(a, a.always[scenario], "vanilla"), totals(a, a.always[scenario], "mod")
        for e in range(2, N_ERA):
            both = van[0][e] + mod[0][e]
            share = mod[0][e] / both if both else 0.0
            w(f"| {e} | {ERA_YEAR[e]} | {van[0][e]:.2f} | {mod[0][e]:.2f} | {share:.0%} "
              f"| {van[1][e]:.2f} | {mod[1][e]:.2f} | {van[2][e]} / {mod[2][e]} |")
        w("")
    w("\"Random\" is the rate of events with a written chance on their route. \"State-driven cap\" is "
      "the most their cooldowns allow events with no chance on their route: a bound, not an "
      "expectation. \"Uncapped\" events have neither a chance nor a cooldown the script shows: they "
      "fire whenever their trigger is true, and are counted, not rated.")
    w("")
    for side, title in (("mod", "Mod"), ("vanilla", "Vanilla")):
        w(f"## {title}: namespaces, generic country, last era")
        w("")
        w("\"Always-on\" as in the tables above. \"In episodes\" is the further rate while every "
          "journal entry that concludes is running at once, which never happens: it ranks, it does "
          "not add up. \"From era\" is the first era any of the namespace's clocked events can fire.")
        w("")
        w("| Namespace | Visible events | Always-on random / yr | In episodes, random / yr "
          "| State-driven cap / yr | Uncapped | From era |")
        w("|---|---:|---:|---:|---:|---:|---:|")
        rows = namespace_rows(a, side)
        ordered = sorted(rows.items(), key=lambda kv: (-kv[1][1], -kv[1][2], -kv[1][3], kv[0]))
        shown = 0
        for ns, (n, r, ep, d, loose, first) in ordered:
            if shown >= top or (r <= 0 and ep <= 0 and d <= 0 and not loose):
                continue
            shown += 1
            w(f"| `{ns}` | {n} | {r:.3f} | {max(ep, 0.0):.3f} | {d:.3f} | {loose} | {first if first < N_ERA else '-'} |")
        w("")
    w("## Journal entries that conclude, by what their own pulses fire while they run")
    w("")
    w("Generic country; only events the pulse fires directly, each capped by its own cooldown.")
    w("")
    w("| Journal entry | Side | Pulses | Popups / yr while active |")
    w("|---|---|---|---:|")
    for name, side, pulses, rate in episode_rows(a)[:top]:
        w(f"| `{name}` | {side} | {pulses} | {rate:.2f} |")
    w("")
    w("## Shared cooldown variables found")
    w("")
    groups = a.full["generic"].groups
    timed = {var: yrs for var, yrs in groups.items() if yrs < years}
    w(f"A roll behind `NOT = {{ has_variable = V }}` that sets V when it fires. {len(groups) - len(timed)} more "
      "are flags nothing removes, which hold their events to once a game.")
    w("")
    if timed:
        w("| Variable | Cooldown (years) |")
        w("|---|---:|")
        for var, yrs in sorted(timed.items()):
            w(f"| `{var}` | {yrs:.2f} |")
    else:
        w("None.")
    w("")
    w("## Assumptions and what this leaves out")
    w("")
    w(f"- Campaign length for `fire_only_once` events: {years:.0f} years.")
    w("- Law checkpoints: a country always enacting a law reaches one every 100 days, split evenly over "
      "success, advance, debate and stall (`ASSUMED_RATES`).")
    w("- A `random_list` weight counts every conditional `add`; an option of an event is one of equally "
      "likely choices; an iterator counts once.")
    w(f"- `random` chances the script computes, taken as certain: {a.model.walker.unresolved_chances}.")
    w("- Conditions on game state are taken as true. An event behind `if = { limit = { <state> } }` and "
      "a 10% roll is rated at 10% a pulse however rarely the state holds.")
    w(f"- Loops between events (an option that reopens its event, a chain that returns to its start) "
      f"are walked once: {a.model.loop_edges} edges that close one are dropped.")
    w("- Reactive and player-started events have no rate here.")
    w("")
    return "\n".join(L)


def explain(a: Analysis, eid: str) -> str:
    if eid not in a.u.events:
        return f"{eid}: not an event"
    ev = a.u.events[eid]
    lines = [f"{eid} ({ev.side}, {ev.file}): hidden={ev.hidden} once={ev.once} "
             f"cooldown_years={ev.cooldown_years} class={a.reach_class[eid]} gate={a.model.event_gate[eid]}"]
    for label, runs in (("always-on", a.always), ("with episodes", a.full)):
        for scenario in ("generic", "all"):
            r = runs[scenario].event_out.get(eid, zeros())
            lines.append(f"  {label}, {scenario}: " + " ".join(
                f"e{e}:{r[e, 0]:.3f}+{r[e, 1]:.3f}" for e in range(2, N_ERA)))
    lines.append("  fired by (chance per run of the source; random+state-driven rates above):")
    for node, emits in a.model.edges.items():
        for e in emits:
            if e.kind == "event" and e.name == eid:
                lines.append(f"    {node}: p_all={e.p_all:.4f} p_gen={e.p_gen:.4f} random={e.random} "
                             f"era={e.era} group={e.group}")
    for cls, label, emits in a.model.roots_other:
        for e in emits:
            if e.kind == "event" and e.name == eid:
                lines.append(f"    {cls} {label}: p_all={e.p_all:.4f}")
    return "\n".join(lines)


def uncapped(a: Analysis, side: str = "mod", scenario: str = "generic") -> list:
    """The visible events of `side` that reach the always-on load with no
    chance on some route and no cooldown the script shows:
    (event id, file, state-driven rate, [what fires it])."""
    out = []
    res = a.always[scenario].event_out
    for ev in sorted(_visible(a, side), key=lambda e: e.id):
        r = res.get(ev.id)
        if r is None or r[-1, 1] <= 0 or _capped(a, ev):
            continue
        sources = []
        for node, emits in a.model.edges.items():
            if any(e.kind == "event" and e.name == ev.id and not e.random for e in emits):
                sources.append(":".join(node))
        out.append((ev.id, ev.file, float(r[-1, 1]), sources))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--vanilla", help="the game's `game/` folder")
    ap.add_argument("--mod", help="the mod's root (default: this checkout)")
    ap.add_argument("--out", help="write the report here instead of stdout")
    ap.add_argument("--years", type=float, default=float(GAME_END - ERA_YEAR[0]),
                    help="campaign length, for fire_only_once events")
    ap.add_argument("--top", type=int, default=40, help="rows in each table")
    ap.add_argument("--uncapped", action="store_true",
                    help="list the mod's always-on events with no chance and no cooldown, tab-separated")
    ap.add_argument("--event", action="append", default=[], help="explain one event's routes and rate")
    args = ap.parse_args(argv)
    mod = args.mod or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    vanilla = args.vanilla
    if not vanilla:
        from path_constants import base_game_path
        vanilla = os.path.join(base_game_path, "game")
    if not os.path.isdir(os.path.join(vanilla, "events")):
        print(f"no vanilla events under {vanilla}: pass --vanilla <the game's game/ folder>", file=sys.stderr)
        return 2
    a = analyse([(vanilla, "vanilla"), (mod, "mod")], args.years)
    if args.event:
        for eid in args.event:
            print(explain(a, eid))
        return 0
    if args.uncapped:
        for eid, file, rate, sources in uncapped(a):
            print(f"{eid}\t{file}\t{rate:.2f}\t{' '.join(sources)}")
        return 0
    text = render(a, args.years, args.top)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
