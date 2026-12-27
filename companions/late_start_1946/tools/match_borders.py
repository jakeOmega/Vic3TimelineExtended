#!/usr/bin/env python3
"""Check a region's owners against modern borders, correcting for how far the game's map drifts there.

    match_borders.py BUILD_MAP_PY PROVINCES_PNG COUNTRIES_GEOJSON WEST,EAST,SOUTH,NORTH [AREA ...]

The coordinates fitted to the game's map are off by up to 0.35 degrees, in a different direction in each region, so a
province near a border can have its center on the wrong side. This slides Natural Earth's countries over the window
until the borders line up best with the edges of the provinces, then prints each province's country by area, grouped by
state and by the owner in the tables. Keep a window to about 10 degrees a side: the drift changes over longer distances.
COUNTRIES_GEOJSON is ne_10m_admin_0_countries.geojson from github.com/nvkelso/natural-earth-vector.
"""
import collections
import importlib.util
import json
import sys

import numpy as np
from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None
REACH = 10  # how many pixels to try each way; one is 0.044 degrees


def load_tool(path):
    spec = importlib.util.spec_from_file_location("build_map", path)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    return tool


class Matcher:
    def __init__(self, tool_path, png, countries):
        self.b = load_tool(tool_path)
        rgb = np.asarray(Image.open(png).convert("RGB"))
        self.ids = (rgb[..., 0].astype(np.uint32) << 16) | (rgb[..., 1].astype(np.uint32) << 8) | rgb[..., 2]
        self.rows = np.arange(self.ids.shape[0])
        self.lat = np.array([self.b.to_lon_lat(0, y)[1] for y in self.rows])
        self.shapes = []
        for f in json.load(open(countries, encoding="utf-8"))["features"]:
            g = f["geometry"]
            rings = g["coordinates"] if g["type"] == "Polygon" else [r for p in g["coordinates"] for r in p]
            self.shapes.append((f["properties"]["ADM0_A3"], rings))
        self.owner = {}
        for state, parts in self.b.ownership().items():
            for tag, provinces in parts.items():
                for p in provinces:
                    self.owner[int(p[1:], 16)] = (state, tag, p)

    def pixel(self, lon, lat):
        return (lon - self.b.LON[0]) / self.b.LON[1], float(np.interp(-lat, -self.lat, self.rows))

    def window(self, west, east, south, north):
        """{province: (state, tag, {country: share})}, the purity at the best slide, and the slide in pixels."""
        (x0, y0), (x1, y1) = (tuple(map(int, self.pixel(*p))) for p in ((west, north), (east, south)))
        a = self.ids[y0:y1, x0:x1]
        ox, oy = x0 - REACH, y0 - REACH
        size = (x1 - x0 + 2 * REACH, y1 - y0 + 2 * REACH)
        mask = Image.new("I", size, 0)
        draw, names, boxes = ImageDraw.Draw(mask), ["sea"], []
        for name, rings in self.shapes:
            for ring in rings:
                pts = [(x - ox, y - oy) for x, y in (self.pixel(*p[:2]) for p in ring)]
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                if len(pts) > 2 and max(xs) > 0 and min(xs) < size[0] and max(ys) > 0 and min(ys) < size[1]:
                    boxes.append(((max(xs) - min(xs)) * (max(ys) - min(ys)), name, pts))
        for _, name, pts in sorted(boxes, key=lambda t: -t[0]):  # enclaves last
            if name not in names:
                names.append(name)
            draw.polygon(pts, fill=names.index(name))
        mask = np.asarray(mask).astype(np.int64)
        found, where = np.unique(a, return_inverse=True)
        where = where.reshape(a.shape)
        land = np.array([int(i) in self.owner for i in found])

        def count(dx, dy, step=1):
            part = mask[REACH + dy:REACH + dy + a.shape[0]:step, REACH + dx:REACH + dx + a.shape[1]:step]
            n = np.bincount(where[::step, ::step].ravel() * len(names) + part.ravel(),
                            minlength=len(found) * len(names))
            return n.reshape(len(found), -1)

        def purity(dx, dy, step=1):
            c = count(dx, dy, step)[land]
            return c.max(axis=1).sum() / c.sum(), -abs(dx) - abs(dy), dx, dy

        # A coarse search on every second pixel, then every slide around its best on all of them
        _, _, cx, cy = max(purity(dx, dy, 2) for dx in range(-9, 10, 3) for dy in range(-9, 10, 3))
        best = max(purity(dx, dy) for dx in range(max(cx - 2, -REACH), min(cx + 2, REACH) + 1)
                   for dy in range(max(cy - 2, -REACH), min(cy + 2, REACH) + 1))
        n, out = count(best[2], best[3]), {}
        for i, province in enumerate(found.tolist()):
            if province in self.owner:
                state, tag, p = self.owner[province]
                share = {names[j]: round(float(n[i, j] / n[i].sum()), 2) for j in np.argsort(-n[i])[:3] if n[i, j]}
                out[p] = (state, tag, share, int(n[i].sum()))
        return out, best[0], best[2:]


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    m = Matcher(*argv[:3])
    out, purity, slide = m.window(*map(float, argv[3].split(",")))
    only = {r["state"] for area in argv[4:] for r in m.b.read_table(m.b.DATA / "states" / f"{area}.csv")}
    print(f"best slide {slide} pixels; {purity:.1%} of the land then lies in its province's main country")
    groups = collections.defaultdict(list)
    for p, (state, tag, share, _) in out.items():
        if not only or state in only:
            groups[state, tag, next((c for c in share if c != "sea"), "sea")].append((p, share))
    for (state, tag, country), provinces in sorted(groups.items()):
        print(state, tag, country, len(provinces))
        for p, share in provinces:
            top = share.get(country, 0)
            if len(provinces) < 9 or top + share.get("sea", 0) < 0.7:
                print("    ", p, m.b.load_centers()[p], share)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
