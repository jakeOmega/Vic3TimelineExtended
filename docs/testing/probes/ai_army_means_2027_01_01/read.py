#!/usr/bin/env python3
"""The QA_ARMY lines of a test game: python3 read.py debug.log [TAG ...]; a second log after --old compares the last month of both."""
import collections
import re
import sys

OLD = ("irregular", "line", "skirmish", "cannon_artillery", "mobile_artillery", "hussars", "dragoons", "cuirassiers", "lancers")


def read(path):
    months = collections.defaultdict(dict)
    order = []
    with open(path, encoding="utf-8", errors="ignore") as log:
        for line in log:
            if found := re.search(r"QA_ARMY (\w+) ([^;]+); (.*)", line):
                month = re.sub(r" \d+,", "", found[2])
                if month not in months:
                    order.append(month)
                months[month][found[1]] = {k: float(v) for k, v in re.findall(r"(\w+)=(-?[\d.]+)", found[3].replace(",", ""))}
            elif re.search(r"ai_army_means|ai_conscript_refresh |TE_SELF_CHECK BROKEN", line):
                print(line[line.find("TE_"):].strip()[:330])
    return months, order


args = sys.argv[1:]
other = args.index("--old") if "--old" in args else None
months, order = read(args[0])
tags = args[1:other]
for month in order:
    rows = months[month]
    army = sum(r["army"] for r in rows.values())
    old = sum(r["army"] * sum(r.get(k, 0) for k in OLD) for r in rows.values())
    print(f"{month}: {len(rows)} countries, {army:.0f} battalions, {sum(r['barracks'] for r in rows.values()):.0f} barracks, "
          f"{old / max(army, 1):.1%} of eras 0 to 2, {sum(r['army'] == 0 for r in rows.values())} with barracks and no army")
    for tag in tags:
        if tag in rows:
            print("   ", tag, *(f"{k}={v:g}" for k, v in rows[tag].items() if v))
if other is not None:
    before, before_order = read(args[other + 1])
    a, b = before[before_order[-1]], months[order[-1]]
    for tag in sorted(set(a) | set(b)):
        was, now = a.get(tag, {}).get("army", 0), b.get(tag, {}).get("army", 0)
        if was != now:
            print(f"{tag}: {was:.0f} battalions without the change, {now:.0f} with it")
