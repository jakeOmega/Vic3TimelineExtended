#!/usr/bin/env python3
"""The counter's log as something to read: what each country's player would have met, with its English text, to find
what does not belong in the start date. `event_fire_counter.py read` writes it. Its lists:

1. events that fired, by event: who got it and when, the title, every variant of the text, the options;
2. journal entries that opened or stood open, that the journal listed, and decisions on offer, the same way;
3. events that could have come up on a snapshot's date and did not fire;
4. what only a human player can get, which an AI-only game never fires;
5. each country's year, in order of date, by title.

A start mod's own content was written for its date, so it is named without its text.
"""
from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from event_fire_trees import Trees  # noqa: E402

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")
SIDES = {"v": "vanilla", "m": "main mod", "s": "start mod"}
_CONCEPT = re.compile(r"\[(?:concept_\w+|Concept\('[^']*',\s*'([^']*)'\)[^\]]*)\]")


def day(date: str) -> tuple:
    """`January 8, 1946` or `1946.1.8` -> (1946, 1, 8), for sorting; (0, 0, 0) for neither."""
    m = re.match(r"\s*(\w+) (\d+), (\d+)", date)
    if m and m.group(1) in MONTHS:
        return int(m.group(3)), MONTHS.index(m.group(1)) + 1, int(m.group(2))
    m = re.match(r"\s*(\d+)\.(\d+)\.(\d+)", date)
    return tuple(int(g) for g in m.groups()) if m else (0, 0, 0)


def short(date: str) -> str:
    year, month, number = day(date)
    return "%s %d" % (MONTHS[month - 1][:3], number) if year else date or "no date"


def who(rows: list[tuple[str, str]], limit: int = 12) -> str:
    """`(tag, date)` rows as `GBR Jan 3, USA Feb 9 (and 14 more countries)`, a country once with its first date."""
    first: dict[str, str] = {}
    for tag, date in sorted(rows, key=lambda r: day(r[1])):
        first.setdefault(tag or "no country", date)
    shown = ["%s %s" % (tag, short(date)) for tag, date in list(first.items())[:limit]]
    more = len(first) - len(shown)
    again = len(rows) - len(first)
    return ", ".join(shown) + (" and %d more countries" % more if more > 0 else "") + \
        (" (%d fires in all)" % len(rows) if again else "")


def tags(rows: list[tuple[str, str]], limit: int = 25) -> str:
    """The countries of snapshot rows, and the span of dates they were seen on."""
    seen = sorted({tag for tag, _date in rows})
    dates = sorted({day(date) for _tag, date in rows})
    months = [MONTHS[m - 1][:3] for y, m in dict.fromkeys((y, m) for y, m, _d in dates) if y]
    return ", ".join(seen[:limit]) + (" and %d more" % (len(seen) - limit) if len(seen) > limit else "") + \
        " (%s)" % ", ".join(months)


class Reading:
    def __init__(self, trees: Trees, read, players=None):
        self.trees, self.read, self.players = trees, read, players

    def clean(self, text: str) -> str:
        return _CONCEPT.sub(lambda m: m.group(1) or m.group(0)[1:-1].replace("concept_", "").replace("_", " "), text)

    def title(self, eid: str) -> str:
        event = self.trees.events.get(eid)
        return self.clean(" / ".join(self.trees.texts(event.get("title"))[:3])) if event else "?"

    def name(self, key: str) -> str:
        return self.clean(self.trees.text(key))

    def event(self, eid: str, line: str) -> list[str]:
        event = self.trees.events.get(eid)
        out = ["- **%s** `%s` (%s): %s" % (self.title(eid), eid, SIDES[event.side] if event else "?", line)]
        if event is None or event.side == "s":
            return out
        for key in ("desc", "flavor"):
            out += ["  - %s" % self.clean(text) for text in self.trees.texts(event.get(key))]
        options = [t for k, _op, v in event.block if k == "option" and isinstance(v, list)
                   for t in self.trees.texts(next((x for n, _o, x in v if n == "name"), None))[:1]]
        if options:
            out.append("  - Options: %s" % " | ".join(self.clean(o) for o in options))
        return out

    def entry(self, name: str, line: str, table: dict, *suffixes: str) -> list[str]:
        side = table[name].side if name in table else None
        out = ["- **%s** `%s` (%s): %s" % (self.name(name), name, SIDES.get(side, "?"), line)]
        if side != "s":
            out += ["  - %s" % self.name(name + s) for s in suffixes if name + s in self.trees.loc][:1]
        return out

    def markdown(self) -> str:
        read, trees = self.read, self.trees
        fired, opened, found = defaultdict(list), defaultdict(list), defaultdict(lambda: defaultdict(list))
        for f in read.fires:
            fired[f.id].append((f.tag, f.date))
        for f in read.journal:
            opened[f.id].append((f.tag, f.date))
        for f in read.found:
            found[f.kind][f.id].append((f.tag, f.date))
        dates = sorted({day(f.date) for f in [*read.fires, *read.journal, *read.found] if f.date} - {(0, 0, 0)})
        out = ["# What a player would have met", ""]
        if dates:
            out.append("From %d.%d.%d to %d.%d.%d." % (*dates[0], *dates[-1]))
        out += ["%d events fired %d times; %d journal entries opened; %d snapshot lines." % (
            len(fired), len(read.fires), len(opened), len(read.found))]
        if read.data_errors or read.gaps:
            out.append("**Not complete**: %d lines the game could not render, %d gaps in the copied log." % (
                read.data_errors, read.gaps))

        def section(title: str, note: str = "") -> None:
            out.extend(["", "## " + title, ""] + ([note, ""] if note else []))

        section("Events that fired")
        for eid in sorted(fired):
            out += self.event(eid, who(fired[eid]))
        section("Journal entries that opened or stood open")
        for name in sorted(set(opened) | set(found["open"])):
            line = "opened for " + who(opened[name]) if name in opened else "open in " + tags(found["open"][name])
            out += self.entry(name, line, trees.journal, "_reason", "_desc")
        section("Journal entries listed, not open", "Their own conditions show them in the journal of these countries.")
        for name in sorted(found["listed"]):
            out += self.entry(name, tags(found["listed"][name]), trees.journal, "_reason", "_desc")
        section("Decisions on offer")
        for name in sorted(found["decision"]):
            out += self.entry(name, tags(found["decision"][name]), trees.decisions, "_desc")
        section("Events that could have come up and did not", "The draw or the weights went another way. Their triggers "
                "held in these countries, with every test for a human player taken as true.")
        for eid in sorted(set(found["pool"]) - set(fired)):
            out += self.event(eid, tags(found["pool"][eid]))
        if self.players is not None:
            section("What only a human player can get", "Read from script: the game's year does not say whether one "
                    "can come up in it. What was already listed above is left out.")
            for eid in self.players.events():
                if eid not in fired and eid not in found["pool"]:
                    out += self.event(eid, self.players.why(eid))
            for name in self.players.journal():
                if name not in opened and name not in found["listed"]:
                    out += self.entry(name, "journal entry", trees.journal, "_reason")
        section("Country by country")
        year = defaultdict(list)
        for f in read.fires:
            year[f.tag or "no country"].append((day(f.date), short(f.date), self.title(f.id), f.id))
        for f in read.journal:
            year[f.tag or "no country"].append((day(f.date), short(f.date), "journal: " + self.name(f.id), f.id))
        for tag in sorted(year):
            out.append("- **%s**: %s" % (tag, "; ".join("%s %s `%s`" % row[1:] for row in sorted(year[tag]))))
        return "\n".join(out) + "\n"
