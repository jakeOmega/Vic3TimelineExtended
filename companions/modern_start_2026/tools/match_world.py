#!/usr/bin/env python3
"""Find the modern country each of the game's provinces lies in: the first draft of the 2026 map.

    match_world.py PROVINCES_PNG COUNTRIES_GEOJSON OUT_CSV [--jobs N]

Runs match_borders.py's sliding fit in overlapping windows over the whole map, and takes each province's answer from the
window it lies most nearly in the middle of. OUT_CSV has the shares of the three countries that cover most of each
province. Borders are Natural Earth's (public domain), which show who controls the land in its editors' view; the
disputed ones are settled by hand in data/states.
"""
import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import match_borders

STEP, SIZE = 8, 12  # degrees
ONE = {}


def setup(png, countries):
    tool = Path(__file__).with_name("build_map.py")
    module = match_borders.load_tool(tool)
    # The draft comes before any table, so the owners are vanilla's
    states = {s: {"-": [p for part in e["parts"] for p in part["provinces"]]} for s, e in module.load_vanilla().items()}
    load = match_borders.load_tool
    match_borders.load_tool = lambda path: (setattr(m := load(path), "ownership", lambda: states), m)[1]
    ONE["m"] = match_borders.Matcher(tool, png, countries)
    ONE["centers"] = module.load_centers()


def window(corner):
    west, south = corner
    m, centers = ONE["m"], ONE["centers"]
    mid = (west + SIZE / 2, south + SIZE / 2)
    if not any(abs(x - mid[0]) < SIZE / 2 and abs(y - mid[1]) < SIZE / 2 for x, y in centers.values()):
        return []
    out, purity, slide = m.window(west, west + SIZE, south, south + SIZE)
    return [(p, state, share, max(abs(centers[p][0] - mid[0]), abs(centers[p][1] - mid[1])), size, round(purity, 3))
            for p, (state, _, share, size) in out.items()]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("png")
    parser.add_argument("countries")
    parser.add_argument("out")
    parser.add_argument("--jobs", type=int, default=3)
    args = parser.parse_args()
    corners = [(w, s) for w in range(-178, 168, STEP) for s in range(-56, 60, STEP)]
    best = {}
    with ProcessPoolExecutor(args.jobs, initializer=setup, initargs=(args.png, args.countries)) as pool:
        for rows in pool.map(window, corners, chunksize=6):
            for p, state, share, off, size, purity in rows:
                if p not in best or off < best[p][2]:
                    best[p] = (state, share, off, size, purity)
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["province", "state", "country", "shares", "pixels", "window_fit"])
        for p, (state, share, _, size, purity) in sorted(best.items(), key=lambda t: (t[1][0], t[0])):
            top = next((c for c in share if c != "sea"), "sea")
            out.writerow([p, state, top, json.dumps(share), size, purity])
    print(len(best), "provinces")


if __name__ == "__main__":
    main()
