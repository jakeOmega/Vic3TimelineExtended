#!/usr/bin/env python3
"""The events and journal entries only a human player's country can get, read from script. An AI-only game never
fires them, so `event_fire_counter.py read` lists them beside what fired, to be checked by reading.

A visible event is the player's alone when its own `trigger` asks for a player (`is_player = yes`, `is_ai = no`, a
scripted trigger that does), or when every place that sends it is: a branch whose `limit` asks for one, the `else` of a
branch that asks for an AI, a button or a decision whose `ai_chance` is nothing, a scripted GUI, or an event, effect,
on-action or entry that is itself the player's alone. What the tool cannot follow counts as open to the AI, so the list
can miss some; it does not name one an AI can get, save where a condition it doesn't read is always false.
"""
from __future__ import annotations

import re
import sys
from collections import defaultdict
from functools import cached_property
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import event_rate_report as rate  # noqa: E402
from event_fire_trees import AI_GATES, EVENT_ID, PLAYER_GATES, Trees  # noqa: E402

GATE_KEYS = ("limit", "trigger", "possible", "is_shown_when_inactive", "is_shown", "visible", "potential")
_WORD = re.compile(r"[\w\-]+(?:\.\d+)?")
CHANCE_KEYS = {"scripted_buttons": "ai_chance", "decisions": "ai_chance"}


class Players:
    def __init__(self, trees: Trees):
        self.trees = trees
        self._named_asks: dict = {}

    @cached_property
    def triggers(self) -> dict:
        return {n: e.block for n, e in self.trees._named("common/scripted_triggers").items()}

    def asks(self, block, gates=frozenset(PLAYER_GATES), other=frozenset(AI_GATES), depth: int = 0) -> bool:
        """Whether a trigger block can hold only where one of `gates` does."""
        for key, _op, val in block or []:
            if isinstance(val, list):
                if key in ("AND", "hidden_trigger", "custom_tooltip", "custom_description") and \
                        self.asks(val, gates, other, depth):
                    return True
                if key == "OR" and val and all(self.asks([item], gates, other, depth) for item in val):
                    return True
                if key in ("NOT", "NOR") and any((k, v) in other for k, _o, v in val if not isinstance(v, list)):
                    return True
            elif (key, val) in gates:
                return True
            elif val == "yes" and key in self.triggers and self._trigger_asks(key, gates, other, depth):
                return True
        return False

    def _trigger_asks(self, name: str, gates, other, depth: int) -> bool:
        known = (name, gates)
        if known not in self._named_asks:
            self._named_asks[known] = False         # a trigger that calls itself adds nothing
            self._named_asks[known] = depth < 8 and self.asks(self.triggers[name], gates, other, depth + 1)
        return self._named_asks[known]

    def asks_ai(self, block) -> bool:
        return self.asks(block, frozenset(AI_GATES), frozenset(PLAYER_GATES))

    @cached_property
    def sites(self) -> dict[tuple, set]:
        """What is run -> the places that run it: `(container, whether that place is behind a player test)`."""
        trees, out = self.trees, defaultdict(set)
        effects = trees._named("common/scripted_effects")
        names = {n: ("effect", n) for n in effects}
        names.update((n, ("on_action", n)) for n in trees.on_actions)

        def look(word, container, gated) -> None:
            if not isinstance(word, str):
                return
            word = word.strip('"')
            if EVENT_ID.match(word) and word in trees.events:
                out[("event", word)].add((container, gated))
            elif word in names and names[word] != container:
                out[names[word]].add((container, gated))
            elif word in trees.journal:
                out[("journal", word)].add((container, gated))

        def go(block, container, gated) -> None:
            ai_branch = False
            for key, _op, val in block:
                inner = gated
                if key in ("else", "else_if"):
                    inner = inner or ai_branch
                if not isinstance(val, list):
                    look(key, container, gated)
                    if key not in ("has_journal_entry", "has_inactive_journal_entry"):
                        look(val, container, gated)
                    continue
                look(key, container, gated)
                limit = rate.get(val, "limit")
                if key == "if":
                    ai_branch = isinstance(limit, list) and self.asks_ai(limit)
                gates = [rate.get(val, k) for k in ("limit", "trigger")]
                go(val, container, inner or any(isinstance(g, list) and self.asks(g) for g in gates))

        for eid, event in trees.events.items():
            go(event.block, ("event", eid), False)
        for name, entry in effects.items():
            go(entry.block, ("effect", name), False)
        for name, blocks in trees.on_actions.items():
            gated = any(self.asks(trigger) for trigger in trees.gates(name))
            for block in blocks:
                go(block, ("on_action", name), gated)
        for name, entry in trees.journal.items():
            go(entry.block, ("journal", name), False)
        done = {"scripted_effects", "on_actions", "journal_entries", "scripted_triggers"}
        folders = {rel.split("/")[0] for rel in trees.files("common") if "/" in rel} - done
        for folder in sorted(folders):
            if not self._runs_something(folder, names):
                continue
            for name, entry in trees._named("common/" + folder).items():
                gated = folder == "scripted_guis" or any(
                    self.asks(entry.get(k)) for k in GATE_KEYS if isinstance(entry.get(k), list))
                chance = CHANCE_KEYS.get(folder)
                if chance and not self._ai_takes(entry.get(chance)):
                    gated = True
                go(entry.block, (folder, name), gated)
        return out

    def _runs_something(self, folder: str, names: dict) -> bool:
        """Whether any file of a `common/` folder names an event, an effect or an on-action (parsing them all is slow)."""
        for _side, path in self.trees.files("common/" + folder).values():
            found = set(_WORD.findall(rate._read(str(path))))
            if any(word in names or word in self.trees.journal or word in self.trees.events for word in found):
                return True
        return False

    @staticmethod
    def _ai_takes(chance) -> bool:
        """Whether an `ai_chance` can be more than nothing."""
        if chance is None:
            return False
        if not isinstance(chance, list):
            return rate.number(chance) != 0
        return any(rate.number(v) != 0 for k, _op, v in chance if k in ("value", "base")) or \
            any(k not in ("value", "base") for k, _op, _v in chance)

    @cached_property
    def only(self) -> set[tuple]:
        """Everything only a player's country runs, as `(kind, name)`."""
        trees, found = self.trees, set()
        for eid, event in trees.events.items():
            if self.asks(event.get("trigger")):
                found.add(("event", eid))
        by_itself = set()       # an entry that opens by its own conditions needs no caller
        for name, entry in trees.journal.items():
            shown, possible = entry.get("is_shown_when_inactive"), entry.get("possible")
            if self.asks(shown) or self.asks(possible):
                found.add(("journal", name))
            elif shown:
                by_itself.add(("journal", name))
        while True:
            more = {target for target, places in self.sites.items()
                    if target not in found and target not in by_itself and all(
                        gated or place in found for place, gated in places if place != target)
                    and any(place != target for place, _g in places)}
            if not more:
                return found
            found |= more

    def events(self) -> list[str]:
        return sorted(eid for kind, eid in self.only if kind == "event" and not self.trees.events[eid].hidden)

    def journal(self) -> list[str]:
        return sorted(name for kind, name in self.only if kind == "journal")

    def why(self, eid: str) -> str:
        """In a few words, how the event reaches a player: what sends it, or its own test."""
        if self.asks(self.trees.events[eid].get("trigger")):
            return "its own trigger asks for a player"
        places = sorted({"%s %s" % (place[0].replace("_", " ").rstrip("s"), place[1])
                         for place, _g in self.sites.get(("event", eid), ()) if place != ("event", eid)})
        return "sent by " + ", ".join(places[:4]) + (" and %d more" % (len(places) - 4) if len(places) > 4 else "")
