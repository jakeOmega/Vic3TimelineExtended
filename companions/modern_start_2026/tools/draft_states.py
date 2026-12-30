#!/usr/bin/env python3
"""Write the first draft of data/states from match_world.py's result.

    draft_states.py WORLD_CSV 1946_STATES_FOLDER

The areas and their states are the 1946 start's. Each province goes to the country it lies in, by data/modern_tags.csv,
and a state's biggest owner by provinces is its `owner`. Rows that already have a source are kept, so settled work is
never written over. Lists the provinces that lie in no known country or nearly evenly in two.
"""
import collections
import csv
import json
import sys
from pathlib import Path

import build_map

FIELDS = ("state", "owner", "splits", "claims", "sources", "note")


def main(world, old):
    tags = {r["natural_earth"]: r["owner"] for r in build_map.read_table(build_map.DATA / "modern_tags.csv")}
    land, doubtful, unknown = collections.defaultdict(dict), [], collections.Counter()
    for r in build_map.read_table(Path(world)):
        shares = {c: v for c, v in json.loads(r["shares"]).items() if c != "sea"}
        tag = tags.get(r["country"])
        if shares and not tag:
            unknown[r["country"]] += 1
        land[r["state"]][r["province"]] = tag
        # By owner, so that an island group's own parts don't count as rivals
        by = collections.Counter()
        for c, v in shares.items():
            by[tags.get(c)] += v
        top = by.most_common(2)
        if len(top) == 2 and top[1][1] > 0.35 * sum(by.values()):
            doubtful.append((r["state"], r["province"], by))
    # A province lying in two countries goes to the one that has most of the state, so borders leave no stray corners
    for state, province, by in doubtful:
        rest = collections.Counter(t for p, t in land[state].items() if t and p != province)
        near = [t for t, v in by.most_common(2) if t]
        land[state][province] = max(near, key=lambda t: rest[t]) if near else land[state][province]
    vanilla = build_map.load_vanilla()
    for path in sorted(Path(old).glob("*.csv")):
        out = build_map.DATA / "states" / path.name
        kept = {r["state"]: r for r in build_map.read_table(out) if r["sources"]} if out.exists() else {}
        rows = []
        for r in build_map.read_table(path):
            state = r["state"]
            if state in kept:
                rows.append(kept[state])
                continue
            every = [p for part in vanilla[state]["parts"] for p in part["provinces"]]
            count = collections.Counter(filter(None, (land[state].get(p) for p in every)))
            if not count:
                print("nothing known:", state)
                rows.append(dict.fromkeys(FIELDS, "") | {"state": state, "owner": "???"})
                continue
            owner = count.most_common(1)[0][0]
            splits = "; ".join(f"p:{','.join(p for p in every if land[state].get(p) == t)}>{t}"
                               for t, _ in count.most_common()[1:])
            rows.append({"state": state, "owner": owner, "splits": splits, "claims": "", "sources": "", "note": ""})
        with out.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print("no tag:", dict(unknown))
    print(len(doubtful), "provinces lie nearly evenly in two countries:")
    for d in doubtful:
        print("  ", d[0], d[1], dict(d[2]), "->", land[d[0]][d[1]])


if __name__ == "__main__":
    main(*sys.argv[1:3])
