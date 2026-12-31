#!/usr/bin/env python3
"""The counter mod's snapshot: script that writes down, for every country on a few dates, what its player would find.

A game logs what fired once, for one roll of the dice. A player also sees what is merely open, listed or possible. So
on the day after the game starts, and on each date asked for, hidden events of the counter mod's own log one
`TE_EFS kind=<kind> id=<id> tag=<country> date=<date>` line for each of these that holds in a country:

* `open`: a journal entry the country has, or is involved in;
* `listed`: one it holds an inactive copy of whose `is_shown_when_inactive` holds, so the journal lists it;
* `decision`: a decision whose `is_shown` holds;
* `pool`: an event a clock offers (a country pulse's or an open journal entry's `random_events` and `events`) whose
  own trigger and whose on-actions' triggers hold. It could fire for that country, whether it did or not. A cooldown or
  a once-only record is not read, so this leans long.

The triggers are the entries' own, copied, with every test for a human player taken as true: an AI-only game then also
answers for what only a player can get. One that reads a scope its caller saves cannot be copied and is left out; the
manifest names those. Nothing here changes the game: no variable, no modifier, no random draw.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from event_fire_trees import Trees, missing_scopes, render, strip_players, words  # noqa: E402

TAG = "TE_EFS"
NAMESPACE = "te_efc_snapshot"
EVENTS_FILE = "events/te_efc_snapshot_events.txt"
ON_ACTIONS_FILE = "common/on_actions/zz_te_efc_on_actions.txt"
PER_EVENT = 200         # checks in one event: each event runs a day after the last, so the log is not flooded


def _log(kind: str, eid: str) -> tuple:
    return ("debug_log", "=", '"%s kind=%s id=%s tag=[THIS.GetCountry.GetTagName] '
                              'date=[TimeKeeper.GetCurrentDate.GetString]"' % (TAG, kind, eid))


def _if(limit: list, *effects: tuple) -> tuple:
    return ("if", "=", [("limit", "=", limit), *effects])


def _copyable(blocks: list, given: tuple = ()) -> str:
    """"" when the triggers can be asked from outside, else why not."""
    missing = set().union(*(missing_scopes(b, given) for b in blocks)) if blocks else set()
    if missing:
        return "reads scope:" + ", scope:".join(sorted(missing))
    if any("@[" in w or "$" in w for b in blocks for w in words(b)):
        return "holds a computed value"
    return ""


def checks(trees: Trees) -> tuple[list[tuple], dict[str, str]]:
    """The effects, one `if` per thing to look for, and what was left out with the reason."""
    out, left = [], {}
    for name, entry in sorted(trees.journal.items()):
        have = "is_involved_in_journal_entry" if name in trees.contextless else "has_journal_entry"
        out.append(_if([(have, "=", name)], _log("open", name)))
        shown = entry.get("is_shown_when_inactive")
        if not shown or name in trees.contextless:
            continue
        why = _copyable([shown])
        if why:
            left[name] = why
            continue
        out.append(_if([("has_inactive_journal_entry", "=", name)] + strip_players(shown), _log("listed", name)))
    for name, entry in sorted(trees.decisions.items()):
        shown = entry.get("is_shown") or []
        why = _copyable([shown])
        if why:
            left[name] = why
            continue
        out.append(_if(strip_players(shown) or [("always", "=", "yes")], _log("decision", name)))
    for (eid, journal), pool in sorted(trees.pools.items()):
        given = ("journal_entry",) if journal else ()
        trigger = trees.events[eid].get("trigger") or []
        routes = [] if any(not gates for gates in pool.routes) else pool.routes
        why = _copyable([trigger] + [g for gates in routes for g in gates], given)
        if why:
            left["%s from %s" % (eid, journal or "a pulse")] = why
            continue
        limit = []
        if routes:
            limit.append(("OR", "=", [("AND", "=", [item for g in gates for item in strip_players(g)])
                                      for gates in routes]))
        limit += strip_players(trigger)
        check = _if(limit or [("always", "=", "yes")], _log("pool", eid))
        if journal:
            saved = ("je:" + journal, "?=", [("save_scope_as", "=", "journal_entry")])
            check = _if([("has_journal_entry", "=", journal)], saved, check)
        out.append(check)
    return out, left


def _month_after(date: str) -> str:
    year, month = (int(x) for x in date.split(".")[:2])
    return "%d.%d.1" % (year + month // 12, month % 12 + 1)


def month_start(date: str) -> str:
    year, month = date.split(".")[:2]
    return "%d.%d.1" % (int(year), int(month))


def build(trees: Trees, dates: list[str]) -> tuple[dict[str, str], dict]:
    """The counter mod's own files, relative path -> text, and a summary for the manifest."""
    effects, left = checks(trees)
    chunks = [effects[i:i + PER_EVENT] for i in range(0, len(effects), PER_EVENT)]
    text = ["# Written by scripts/analysis/event_fire_counter.py: log lines, nothing else. Never ship.",
            "namespace = %s" % NAMESPACE, ""]
    for i, chunk in enumerate(chunks, 1):
        text += [render([("%s.%d" % (NAMESPACE, i), "=", [
            ("type", "=", "country_event"), ("hidden", "=", "yes"), ("immediate", "=", chunk)])])]
    fire = [("trigger_event", "=", [("id", "=", "%s.%d" % (NAMESPACE, i)), ("days", "=", str(i))])
            for i in range(1, len(chunks) + 1)]
    actions = [("on_game_started_after_lobby", "=", [("on_actions", "=", [("te_efc_snapshot_start", None, None)])]),
               ("te_efc_snapshot_start", "=", [("effect", "=", [("every_country", "=", fire)])])]
    if dates:
        windows = [("AND", "=", [("game_date", ">=", month_start(d)), ("game_date", "<", _month_after(d))])
                   for d in dates]
        actions += [("on_monthly_pulse_country", "=", [("on_actions", "=", [("te_efc_snapshot_dated", None, None)])]),
                    ("te_efc_snapshot_dated", "=", [("trigger", "=", [("OR", "=", windows)]), ("effect", "=", fire)])]
    files = {EVENTS_FILE: "\n".join(text),
             ON_ACTIONS_FILE: "# Written by scripts/analysis/event_fire_counter.py. Never ship.\n" + render(actions)}
    return files, {"dates": [month_start(d) for d in dates], "checks": len(effects), "events": len(chunks),
                   "left_out": left}
