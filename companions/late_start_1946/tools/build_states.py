#!/usr/bin/env python3
"""Turn data/state_owners.csv into the 1946 start's common/history/states/00_states.txt.

    build_states.py                    write the history file
    build_states.py --check            exit 1 if the file on disk is out of date
    build_states.py centers PNG        refresh data/province_centers.csv from the game's map_data/provinces.png
    build_states.py map PNG OUT.png    draw who owns what (needs provinces.png, which is not in this repo)

A row names the state's owner; `*` after a tag makes that part unincorporated. `splits` hands some of the state's
provinces to others, as `rule>TAG` separated by `;`. The first rule that matches a province wins:

    old:TAG            the provinces TAG held in vanilla's 1836 file
    lon>X  lat<Y       a side of a line, joined with & (old:TAG can be joined too)
    box:W,E,S,N        inside a longitude and latitude box
    near:LON,LAT       the one province nearest a point

Longitudes and latitudes are read off the game's map by a fit on 28 cities, good to about half a degree on land and
poor in the Pacific, so check a new rule on the map. Homelands are vanilla's; its 1836 claims are dropped.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
OWNERS = ROOT / "data" / "state_owners.csv"
CENTERS = ROOT / "data" / "province_centers.csv"
OUT = ROOT / "common" / "history" / "states" / "00_states.txt"
VANILLA = REPO / "vanilla_parsed" / "history" / "states.json"

LON = (-179.544923, 0.0438607025)
LAT = (71.891551, -15.67781722, -13.24899357, 2.12256734)

Point = tuple[float, float]


def to_lon_lat(x: float, y: float) -> Point:
    k = y / 1000
    return LON[0] + LON[1] * x, LAT[0] + LAT[1] * k + LAT[2] * k**2 + LAT[3] * k**3


def load_vanilla() -> dict[str, dict]:
    data = json.loads(VANILLA.read_text(encoding="utf-8"))["00_states.txt"]
    return {name.removeprefix("STATE_"): entry for name, entry in data.items()}


def load_rows() -> list[dict[str, str]]:
    with OWNERS.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_centers() -> dict[str, Point]:
    with CENTERS.open(encoding="utf-8", newline="") as f:
        return {r["province"]: (float(r["lon"]), float(r["lat"])) for r in csv.DictReader(f)}


def parse_splits(text: str) -> list[tuple[str, str]]:
    rules = []
    for part in filter(None, (p.strip() for p in text.split(";"))):
        rule, sep, tag = part.rpartition(">")
        if not sep or not re.fullmatch(r"[A-Z][A-Z0-9]{2}\*?", tag):
            raise ValueError(f"no owner in split {part!r}")
        rules.append((rule, tag))
    return rules


def _term(term: str, provinces: dict[str, str], centers: dict[str, Point]) -> set[str]:
    kind, sep, value = term.partition(":")
    if sep and kind == "old":
        return {p for p, old in provinces.items() if old == value}
    if sep and kind == "near":
        lon, lat = map(float, value.split(","))
        return {min(provinces, key=lambda p: (centers[p][0] - lon) ** 2 + (centers[p][1] - lat) ** 2)}
    if sep and kind == "box":
        west, east, south, north = map(float, value.split(","))
        return {p for p in provinces if west <= centers[p][0] <= east and south <= centers[p][1] <= north}
    side = re.fullmatch(r"(lon|lat)([<>])(-?\d+(?:\.\d+)?)", term)
    if not side:
        raise ValueError(f"unknown split rule {term!r}")
    axis, limit = ("lon", "lat").index(side[1]), float(side[3])
    if side[2] == "<":
        return {p for p in provinces if centers[p][axis] < limit}
    return {p for p in provinces if centers[p][axis] > limit}


def assign(row: dict[str, str], entry: dict, centers: dict[str, Point]) -> dict[str, list[str]]:
    """The state's provinces by owner (with its `*`), the main owner first."""
    provinces = {p: part["country"] for part in entry["parts"] for p in part["provinces"]}
    left, parts = set(provinces), {row["owner"]: []}
    for rule, tag in parse_splits(row["splits"]):
        hit = set(provinces)
        for term in rule.split("&"):
            hit &= _term(term, provinces, centers)
        if not hit & left:
            raise ValueError(f"{row['state']}: split {rule}>{tag} matches no province")
        parts.setdefault(tag, []).extend(p for p in provinces if p in hit & left)
        left -= hit
    if not left:
        raise ValueError(f"{row['state']}: the splits leave {row['owner']} nothing")
    parts[row["owner"]].extend(p for p in provinces if p in left)
    return parts


def ownership() -> dict[str, dict[str, list[str]]]:
    vanilla, centers = load_vanilla(), load_centers()
    rows = load_rows()
    names = [r["state"] for r in rows]
    if sorted(names) != sorted(vanilla):
        raise ValueError(f"states missing or repeated: {sorted(set(names) ^ set(vanilla))}")
    return {r["state"]: assign(r, vanilla[r["state"]], centers) for r in rows}


def render() -> str:
    vanilla = load_vanilla()
    lines = ["# AUTO-GENERATED by tools/build_states.py from data/state_owners.csv; do not edit manually", "STATES = {"]
    for state, parts in ownership().items():
        lines.append(f"\ts:STATE_{state} = {{")
        for tag, provinces in parts.items():
            lines += ["\t\tcreate_state = {", f"\t\t\tcountry = c:{tag.rstrip('*')}",
                      f"\t\t\towned_provinces = {{ {' '.join(provinces)} }}"]
            if tag.endswith("*"):
                lines.append("\t\t\tstate_type = unincorporated")
            lines.append("\t\t}")
        lines += [f"\t\tadd_homeland = cu:{c}" for c in vanilla[state]["homelands"]]
        lines.append("\t}")
    return "\n".join([*lines, "}", ""])


def _read_png(png: str):
    import numpy as np
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None
    rgb = np.asarray(Image.open(png).convert("RGB")).astype(np.uint32)
    ids, index = np.unique((rgb[..., 0] << 16) | (rgb[..., 1] << 8) | rgb[..., 2], return_inverse=True)
    return [f"x{i:06X}" for i in ids.tolist()], index.reshape(rgb.shape[:2])


def write_centers(png: str) -> None:
    import numpy as np

    names, index = _read_png(png)
    ys, xs = np.indices(index.shape, dtype=np.int32)
    n = np.bincount(index.ravel())
    cx, cy = np.bincount(index.ravel(), xs.ravel()) / n, np.bincount(index.ravel(), ys.ravel()) / n
    where = {name: to_lon_lat(cx[i], cy[i]) for i, name in enumerate(names)}
    vanilla = load_vanilla()
    geographic = [r["state"] for r in load_rows() if re.search(r"lon|lat|box:|near:", r["splits"])]
    with CENTERS.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["province", "lon", "lat"])
        for state in geographic:
            for part in vanilla[state]["parts"]:
                for p in part["provinces"]:
                    lon, lat = where[p.upper().replace("X", "x")]
                    out.writerow([p, f"{lon:.1f}", f"{lat:.1f}"])


def country_colors() -> dict[str, tuple[int, int, int]]:
    colors = {}
    for folder in (REPO.parent / "vic3" / "game", REPO, ROOT):
        for path in sorted((folder / "common" / "country_definitions").glob("*.txt")):
            for m in re.finditer(r"^(?:\w+:)?([A-Z][A-Z0-9]{2})\s*=\s*\{(.*?)^\}", path.read_text(encoding="utf-8-sig"),
                                 re.M | re.S):
                c = re.search(r"^\s*color\s*=\s*(hsv360|hsv|rgb)?\s*\{\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)", m[2], re.M)
                if c:
                    colors[m[1]] = _rgb(c[1], *(float(v) for v in c.groups()[1:]))
    return colors


def _rgb(kind: str | None, a: float, b: float, c: float) -> tuple[int, int, int]:
    import colorsys

    if kind in ("hsv", "hsv360"):
        scale = (360, 100, 100) if kind == "hsv360" else (1, 1, 1)
        return tuple(round(v * 255) for v in colorsys.hsv_to_rgb(a / scale[0], b / scale[1], c / scale[2]))
    return round(a), round(b), round(c)


def draw_map(png: str, out: str) -> None:
    import numpy as np
    from PIL import Image

    names, index = _read_png(png)
    at = {name: i for i, name in enumerate(names)}
    colors = country_colors()
    land = {p: tag.rstrip("*") for parts in ownership().values() for tag, ps in parts.items() for p in ps}
    tags = sorted(set(land.values()))
    owner = np.zeros(len(names), dtype=np.uint16)
    for p, tag in land.items():
        i = at.get(p.upper().replace("X", "x"))
        if i is not None:
            owner[i] = tags.index(tag) + 1
    palette = np.array([(188, 208, 222), *(colors.get(t, (255, 0, 255)) for t in tags)], dtype=np.uint8)
    who = owner[index]
    image = palette[who]
    edge = np.zeros(who.shape, dtype=bool)
    edge[:, 1:] |= who[:, 1:] != who[:, :-1]
    edge[1:] |= who[1:] != who[:-1]
    image[edge] = (40, 40, 40)
    Image.fromarray(image).save(out)
    print("no color defined:", [t for t in tags if t not in colors])


def main(argv: list[str]) -> int:
    if argv[:1] == ["centers"]:
        write_centers(argv[1])
    elif argv[:1] == ["map"]:
        draw_map(argv[1], argv[2])
    elif argv == ["--check"]:
        return int(not OUT.exists() or OUT.read_text(encoding="utf-8-sig") != render())
    else:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(render(), encoding="utf-8-sig", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
