#!/usr/bin/env python3
"""Which state regions touch, for the demographics harness's neighbour spread (phase 3), and which states do.

The census's practices spread from neighbouring states (`every_neighbouring_state`: Late Marriage and Birth Spacing
state to state, Family Limitation country to country over its border states). The harness needs the same adjacency
for a save's states, which name only their state region. The map itself (game/map_data/provinces.png, a colour per
province) isn't in the repo and CI has no game, so a snapshot sits beside this file:

    demographics_adjacency.py --refresh [--game-dir DIR]   # rewrite both snapshots (below)
    demographics_adjacency.py --check   [--game-dir DIR]   # exit 1 if a fresh build of either would differ
    demographics_adjacency.py --state STATE_WYOMING [--owner USA] [--level region]     # who it touches (no game needed)

demographics_state_adjacency.json is region-level: it says which state regions touch, not which owners' parts of them
do. split_state_adjacency.json is the same map cut by owner at the 1836 start, keyed "STATE_WYOMING|USA" (#2420): what
script that walks states (any_neighbouring_state) sees, and so what a model of such script must read. The two
disagree for over a hundred states; the region-level one once had the US part of Wyoming touching no US land. The
owners and their provinces come from vanilla_parsed/history/states.json.

Two state regions are land neighbours when a pixel of one of their provinces touches a pixel of the other's, across
a row or a column (the map wraps east to west). The province lists are the mod's copy of map_data/state_regions (the
game reads it in place of the base game's); seas are left out. The straits in game/map_data/adjacencies.csv (type
`sea`: Ireland to Scotland and the like) are kept apart: whether the engine's iterator crosses them is unverified
(the late-marriage spec 4.4), so the replay leaves them out unless asked. Re-run --refresh after a vanilla patch that
moves a province (docs/guides/vanilla_patch_runbook.md).
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = Path(__file__).resolve().parent / "demographics_state_adjacency.json"
SPLIT_SNAPSHOT = Path(__file__).resolve().parent / "split_state_adjacency.json"
STATE_HISTORY = ROOT / "vanilla_parsed" / "history" / "states.json"
STATE_REGIONS = ROOT / "map_data" / "state_regions"

_STATE_BLOCK = re.compile(r"^(STATE_[A-Z0-9_]+)\s*=\s*\{", re.M)
_PROVINCES = re.compile(r"\bprovinces\s*=\s*\{([^{}]*)\}")
_PROVINCE = re.compile(r"x[0-9A-Fa-f]{6}")


def province_regions(state_regions=STATE_REGIONS):
    """{province colour as 0xRRGGBB: state region} from the map files, seas left out."""
    out = {}
    for path in sorted(Path(state_regions).glob("*.txt")):
        if path.name == "99_seas.txt":
            continue
        text = path.read_text(encoding="utf-8-sig")
        heads = list(_STATE_BLOCK.finditer(text))
        for i, head in enumerate(heads):
            body = text[head.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
            m = _PROVINCES.search(body)
            if not m:
                continue
            for prov in _PROVINCE.findall(m.group(1)):
                out[int(prov[1:], 16)] = head.group(1)
    return out


def split_key(region, owner):
    return f"{region}|{owner}"


def province_states(history=STATE_HISTORY):
    """{province colour as 0xRRGGBB: "<STATE_REGION>|<TAG>"} at the 1836 start, from the committed vanilla history."""
    out = {}
    for states in json.loads(Path(history).read_text(encoding="utf-8")).values():
        for region, state in states.items():
            for part in state["parts"]:
                for prov in part["provinces"]:
                    out[int(prov[1:], 16)] = split_key(region, part["country"])
    return out


def _game_dir(arg=None):
    if arg:
        return Path(arg)
    sys.path.insert(0, str(ROOT))
    import path_constants
    return Path(path_constants.base_game_path) / "game"


def province_pairs(png):
    """[(p, q)] of the province colours that touch on the map, each order it was met in."""
    import numpy as np
    from PIL import Image
    img = np.asarray(Image.open(png).convert("RGB"), dtype=np.uint32)
    colour = (img[:, :, 0] << 16) | (img[:, :, 1] << 8) | img[:, :, 2]
    keys = set()
    for a, b in ((colour[:, :-1], colour[:, 1:]), (colour[:-1, :], colour[1:, :]), (colour[:, -1:], colour[:, :1])):
        diff = a != b
        pairs = np.unique((a[diff].astype(np.uint64) << np.uint64(24)) | b[diff].astype(np.uint64))
        keys.update(int(k) for k in pairs)
    return [(k >> 24, k & 0xFFFFFF) for k in sorted(keys)]


def land_pairs(touching, regions):
    """{(a, b)} of state regions (or whatever `regions` names a province by) whose provinces touch (a < b), from
    province_pairs()."""
    out = set()
    for p, q in touching:
        ra, rb = regions.get(p), regions.get(q)
        if ra and rb and ra != rb:
            out.add(tuple(sorted((ra, rb))))
    return out


def strait_pairs(adjacencies, regions):
    """{(a, b)} of state regions joined by a `sea` crossing in adjacencies.csv (a < b)."""
    out = set()
    with open(adjacencies, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh, delimiter=";"):
            if (row.get("Type") or "").strip() != "sea":
                continue
            try:
                ra = regions.get(int(row["From"].strip()[1:], 16))
                rb = regions.get(int(row["To"].strip()[1:], 16))
            except (KeyError, ValueError):
                continue
            if ra and rb and ra != rb:
                out.add(tuple(sorted((ra, rb))))
    return out


def build(game_dir):
    """(the region-level snapshot, the split-state one)."""
    touching = province_pairs(Path(game_dir) / "map_data" / "provinces.png")
    return _build(game_dir, touching, province_regions()), _build(game_dir, touching, province_states())


def _build(game_dir, touching, regions):
    land = land_pairs(touching, regions)
    strait = strait_pairs(Path(game_dir) / "map_data" / "adjacencies.csv", regions) - land

    def table(pairs):
        out = {}
        for a, b in sorted(pairs):
            out.setdefault(a, []).append(b)
            out.setdefault(b, []).append(a)
        return {k: sorted(v) for k, v in sorted(out.items())}

    return {"land": table(land), "strait": table(strait)}


def load(path=SNAPSHOT):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def neighbours(snapshot=None, straits=False):
    """{state region: set of its neighbouring state regions}: land, and the straits if asked."""
    snap = load() if snapshot is None else snapshot
    out = {k: set(v) for k, v in snap["land"].items()}
    if straits:
        for k, v in snap["strait"].items():
            out.setdefault(k, set()).update(v)
    return out


def split_neighbours(snapshot=None, straits=False):
    """neighbours(), by state: {"<STATE_REGION>|<TAG>": set of the states it touches at the 1836 start}."""
    return neighbours(load(SPLIT_SNAPSHOT) if snapshot is None else snapshot, straits)


def lookup(region, owner=None, level="split"):
    """What one state region, or one owner's part of it, touches: {region, owner, level, land, strait} or, for a region
    split between owners and no `owner` given, one such row a part under `states`. KeyError for a region or an owner
    the map doesn't have."""
    if level == "region":
        if region not in set(province_regions().values()):
            raise KeyError(region)
        snap = load()
        return {"region": region, "owner": None, "level": level,
                **{kind: snap[kind].get(region, []) for kind in ("land", "strait")}}
    snap = load(SPLIT_SNAPSHOT)
    owners = sorted(key.split("|")[1] for key in set(province_states().values()) if key.split("|")[0] == region)
    if not owners or (owner and owner not in owners):
        raise KeyError(split_key(region, owner) if owners else region)
    rows = [{"region": region, "owner": tag, "level": "split",
             **{kind: snap[kind].get(split_key(region, tag), []) for kind in ("land", "strait")}}
            for tag in ([owner] if owner else owners)]
    return rows[0] if len(rows) == 1 else {"region": region, "level": "split", "states": rows}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--refresh", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--state", metavar="REGION", help="print what a state region's states touch")
    ap.add_argument("--owner", help="with --state: the country tag holding the part asked about")
    ap.add_argument("--level", choices=("split", "region"), default="split")
    ap.add_argument("--game-dir", help="the base game's game/ folder (default: path_constants)")
    args = ap.parse_args(argv)
    if args.state:
        try:
            print(json.dumps(lookup(args.state, args.owner, args.level), indent=1))
        except KeyError as missing:
            print(f"no such state at the 1836 start: {missing.args[0]}", file=sys.stderr)
            return 1
        return 0
    stale = False
    for path, fresh, what in zip((SNAPSHOT, SPLIT_SNAPSHOT), build(_game_dir(args.game_dir)), ("state regions", "states")):
        text = json.dumps(fresh, indent=1, sort_keys=True) + "\n"
        if args.refresh:
            path.write_text(text, encoding="utf-8")
            print(f"{path.name}: {len(fresh['land'])} {what} with land neighbours, "
                  f"{sum(len(v) for v in fresh['strait'].values()) // 2} straits")
            continue
        same = path.exists() and path.read_text(encoding="utf-8") == text
        print(f"{path.name}: up to date" if same else f"{path.name} is stale: run --refresh")
        stale = stale or not same
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
