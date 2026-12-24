#!/usr/bin/env python3
"""SPIKE, not for main: write a variant mod folder that puts a four-state Moon on Victoria 3's map.

    build_moon_variant.py --map-data <game/map_data> --game <vanilla text clone or install>/game --out <folder>

--map-data needs the binary map files (provinces.png, packed and indirection heightmaps, nodes.dat). The output loads
with the QA harness: `python3 -m game_qa start --add-mod <folder>`. Nothing in the repo's own mod folders is touched.

What it does, and why each piece is there (README.md has the findings):
  * paints a disc of land and a ring of sea (Cislunar Space) into the impassable Southern Ocean;
  * joins the ring to the Gulf of Mexico with a canal, which the engine opens only once its building stands: that is
    the spaceport, and the access gate;
  * loads the new strategic regions after every vanilla one, so no existing province is renumbered (saves store
    provinces by number, in strategic region order);
  * raises the ground in the packed heightmap and the terrain LOD tree (nodes.dat), whose formats are decoded below.
"""

import argparse
import json
import math
import re
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
BOM = "\ufeff"
W, H = 8192, 3616
CX, CY = 4300, 3340  # centre, in provinces.png pixels from the top
R_LAND, R_SEA = 170, 240
PER_STATE = 20
SOUTHERN_OCEAN = 0x316868
GULF, FLORIDA_PORT, FLORIDA_CITY = 0x0D74CA, 0xE58A3D, 0xE3533E
CANAL_START = (
    2203,
    2150,
)  # map units, y from the bottom; snapped to the nearest Gulf node below
SEA = 0x0A1E3C
STATES = [
    "STATE_MOON_IMBRIUM",
    "STATE_MOON_SERENITATIS",
    "STATE_MOON_TRANQUILLITATIS",
    "STATE_MOON_PROCELLARUM",
]
NAMES = [
    "Mare Imbrium",
    "Mare Serenitatis",
    "Mare Tranquillitatis",
    "Oceanus Procellarum",
]
HUBS = ("city", "port", "farm", "mine", "wood")
FIRST_ID, SEA_ID = 5000, 5900
TAG = "LUN"


def hx(c):
    return f"x{c:06X}"


def write(path, text, bom=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text((BOM if bom else "") + text, encoding="utf-8", newline="\n")


def read(path):
    return path.read_text(encoding="utf-8-sig")


def paint(keys):
    """Return ({state: [colour]}, centres) after painting the disc and ring into `keys`."""
    rng = np.random.default_rng(1969)
    used = set(np.unique(keys).tolist())
    y0, x0 = CY - R_SEA - 2, CX - R_SEA - 2
    n = 2 * R_SEA + 5
    yy, xx = np.mgrid[0:n, 0:n]
    dx, dy = xx + x0 - CX, yy + y0 - CY
    r = np.hypot(dx, dy)
    win = keys[y0 : y0 + n, x0 : x0 + n]
    assert (win[r <= R_SEA] == SOUTHERN_OCEAN).all(), (
        "the site is not all Southern Ocean"
    )
    quad = np.where(dy < 0, np.where(dx < 0, 0, 1), np.where(dx < 0, 3, 2))
    win[r <= R_SEA] = SEA
    provinces, colour = {}, 0x0B2F10
    for q, state in enumerate(STATES):
        mask = (r <= R_LAND) & (quad == q)
        pts = np.argwhere(mask).astype(float)
        seeds = pts[rng.choice(len(pts), PER_STATE, replace=False)]
        for _ in range(12):  # Lloyd's relaxation: even, compact provinces
            own = ((pts[:, None] - seeds[None]) ** 2).sum(2).argmin(1)
            seeds = np.array([pts[own == i].mean(0) for i in range(PER_STATE)])
        provinces[state] = []
        for i in range(PER_STATE):
            colour += 0x010309
            while colour in used or colour == SEA:
                colour += 1
            used.add(colour)
            cells = pts[own == i].astype(int)
            win[cells[:, 0], cells[:, 1]] = colour
            provinces[state].append(colour)
    return provinces


def centre(keys, c):
    ys, xs = np.nonzero(
        keys[CY - R_SEA : CY + R_SEA + 1, CX - R_SEA : CX + R_SEA + 1] == c
    )
    i = np.argmin((ys - ys.mean()) ** 2 + (xs - xs.mean()) ** 2)
    return int(xs[i]) + CX - R_SEA, H - 1 - (int(ys[i]) + CY - R_SEA)


def is_coastal(keys, c):
    s = keys[CY - R_SEA : CY + R_SEA + 1, CX - R_SEA : CX + R_SEA + 1]
    m, w = s == c, s == SEA
    return bool(
        (m[1:] & w[:-1]).any()
        or (m[:-1] & w[1:]).any()
        or (m[:, 1:] & w[:, :-1]).any()
        or (m[:, :-1] & w[:, 1:]).any()
    )


# --- terrain height -------------------------------------------------------------------------------------------------
# packed_heightmap.png: five blocks stacked from the BOTTOM, each at level_offsets[L], of square tiles (64 >> L) + 1
# wide. indirection_heightmap.png: one RGBA pixel per 64 x 64 heightmap cell = tile column, tile row (from the bottom
# of its block), 1 << L, L. A tile's row j is heightmap row cell_y * 64 - 1 + j * (1 << L). Checked against
# heightmap.png: level 0 differs by 0.1 of 65,535 on average, level 1 not at all.
# nodes.dat: 32 bytes, then a quadtree of 349,524 32-byte records (levels 1-9 of a 16384 square, origin bottom left):
# x, y, size (fractions), min / 2 and max / 2 as u16, four error terms, and a flag (1 = flat).
REC = np.dtype([("x", "<f4"), ("y", "<f4"), ("s", "<f4"), ("lo", "<u2"), ("hi", "<u2"), ("a", "<f4"), ("b0", "<u2"),
                ("b1", "<u2"), ("c", "<f4"), ("flag", "<i4")])  # fmt: skip


def heights(shape):
    """The Moon's heights over the whole heightmap window it touches: (row0, col0, array)."""
    r0, r1 = (
        (2 * (CY - R_SEA)) // 64 * 64 - 1,
        min(-(-2 * (CY + R_SEA) // 64) * 64, shape[0]),
    )
    c0, c1 = (2 * (CX - R_SEA)) // 64 * 64, -(-2 * (CX + R_SEA) // 64) * 64 + 1
    yy, xx = np.mgrid[r0:r1, c0:c1]
    r = np.hypot(xx / 2 - CX, yy / 2 - CY)
    h = 5700 + 500 * np.sin(xx / 47) * np.cos(yy / 61)
    rng = np.random.default_rng(11)
    for _ in range(60):
        a, d, rad = (
            rng.uniform(0, 6.28),
            R_LAND * math.sqrt(rng.uniform(0, 0.85)),
            rng.uniform(5, 22),
        )
        q = np.hypot(xx / 2 - CX - d * math.cos(a), yy / 2 - CY - d * math.sin(a)) / rad
        h += np.where(q < 1, -450 * (1 - q**2), 0) + 700 * np.exp(
            -((q - 1) ** 2) / 0.03
        )
    return (
        r0,
        c0,
        np.clip(h * np.clip((R_LAND + 3 - r) / 6, 0, 1), 0, 65535).astype(np.uint16),
    )


def terrain(src, out):
    ind = np.array(Image.open(src / "indirection_heightmap.png"))
    packed = np.array(Image.open(src / "packed_heightmap.png"))
    settings = read(src / "heightmap.heightmap")
    off = [int(b) for b in re.findall(r"\{\s*0\s+(\d+)\s*\}", settings)]
    cols, rows = packed.shape[1] // 65, off[1] // 65
    r0, c0, h = heights((7232, 16384))
    cells = [
        (y, x)
        for y in range((r0 + 1) // 64, min((r0 + h.shape[0]) // 64, 113))
        for x in range(c0 // 64, (c0 + h.shape[1] - 1) // 64)
    ]
    todo = []
    for y, x in cells:
        a, b = y * 64 - 1 - r0, x * 64 - c0
        t = h[a : a + 65, b : b + 65]
        if t.shape == (65, 65) and t.any():
            todo.append((y, x, t))
    extra = -(-len(todo) // cols)
    block = np.zeros((extra * 65, packed.shape[1]), np.uint16)
    for i, (y, x, t) in enumerate(todo):
        ty, tx = divmod(i, cols)
        top = block.shape[0] - (ty + 1) * 65
        block[top : top + 65, tx * 65 : tx * 65 + 65] = t
        ind[y, x] = (tx, rows + ty, 1, 0)
    cut = packed.shape[0] - off[1]
    new = np.vstack([packed[:cut], block, packed[cut:]])
    shift = extra * 65
    for o in off[1:]:
        settings = re.sub(rf"\{{\s*0\s+{o}\s*\}}", f"{{ 0 {o + shift} }}", settings)
    (out / "map_data").mkdir(parents=True, exist_ok=True)
    Image.fromarray(new).save(out / "map_data/packed_heightmap.png")
    Image.fromarray(ind).save(out / "map_data/indirection_heightmap.png")
    write(out / "map_data/heightmap.heightmap", settings)

    raw = (src / "nodes.dat").read_bytes()
    rec = np.frombuffer(raw, REC, offset=32).copy()
    start, changed = 0, 0
    for level in range(1, 10):
        count, size = 4**level, 16384 >> level
        part = rec[start : start + count]
        donor = np.flatnonzero(
            (part["flag"] == 0) & (part["hi"] > 2600) & (part["hi"] < 4500)
        )
        for i in range(count):
            x, y = (
                round(float(part["x"][i]) * 16384),
                round(float(part["y"][i]) * 16384),
            )
            top, bot = 7231 - (y + size), 7231 - y  # heightmap rows
            a0, a1 = max(top, r0), min(bot, r0 + h.shape[0] - 1)
            b0, b1 = max(x, c0), min(x + size, c0 + h.shape[1] - 1)
            if a0 > a1 or b0 > b1:
                continue
            s = h[a0 - r0 : a1 - r0 + 1, b0 - c0 : b1 - c0 + 1]
            if not s.any():
                continue
            changed += 1
            whole = a0 == top and a1 == bot and b0 == x and b1 == x + size
            lo, hi = (int(s.min()) // 2 if whole else 0), (int(s.max()) + 1) // 2
            if part["flag"][
                i
            ]:  # was flat sea: borrow the error terms of real, similar ground
                d = part[donor[changed % len(donor)]] if len(donor) else part[i]
                for f in ("a", "b0", "b1", "c"):
                    part[f][i] = d[f]
                part["flag"][i], part["lo"][i], part["hi"][i] = 0, lo, hi
            else:
                part["lo"][i], part["hi"][i] = (
                    min(int(part["lo"][i]), lo),
                    max(int(part["hi"][i]), hi),
                )
        start += count
    (out / "map_data/nodes.dat").write_bytes(raw[:32] + rec.tobytes())
    return len(todo), changed


# --- the text files -------------------------------------------------------------------------------------------------
def naval_network(game, keys, coastal):
    """Append the ring's nodes, a harbour for each coastal province, and their connections. Returns (text, stop, start)."""
    text = read(game / "common/travel_network/naval_network.txt")
    nodes = re.findall(r"province=x(\w+) x=(\d+) y=(\d+) type=(\w+)", text)
    base, new, links = len(nodes), [], []
    ring = []
    cy = H - 1 - CY
    for radius, steps in ((R_LAND + 12, 48), (R_SEA - 18, 48)):
        first = len(new)
        for i in range(steps):
            a = 2 * math.pi * i / steps
            new.append(
                (
                    SEA,
                    round(CX + radius * math.cos(a)),
                    round(cy + radius * math.sin(a)),
                    "sea",
                )
            )
            links.append((base + first + i, base + first + (i + 1) % steps))
        ring.append(first)
    links += [(base + ring[0] + i, base + ring[1] + i) for i in range(48)]
    for c in coastal:
        x, y = centre(keys, c)
        a = math.atan2(y - cy, x - CX)
        for radius in range(
            R_LAND - 6, R_LAND + 8
        ):  # just offshore, as vanilla's harbours are
            px, py = round(CX + radius * math.cos(a)), round(cy + radius * math.sin(a))
            if keys[H - 1 - py, px] == SEA:
                break
        new.append((c, px, py, "harbor"))
        links.append((base + round(a / (2 * math.pi) * 48) % 48, base + len(new) - 1))
    gulf = [
        (int(x), int(y)) for p, x, y, k in nodes if int(p, 16) == GULF and k != "harbor"
    ]
    begin = min(gulf, key=lambda p: math.dist(p, CANAL_START))
    i = min(range(48), key=lambda j: math.dist(new[ring[1] + j][1:3], begin))
    stop = new[ring[1] + i][1:3]
    cut = text.index("connections=")
    head, tail = text[:cut].rstrip(), text[cut:].rstrip()
    assert head.endswith("} }") and tail.endswith("} }"), (head[-20:], tail[-20:])
    head = (
        head[:-1]
        + " ".join(
            f"{{\nprovince={hx(c)} x={x} y={y} type={k}\t}}" for c, x, y, k in new
        )
        + " }"
    )
    tail = tail[:-1] + " ".join(f"{{\nfrom={a} to={b} \t}}" for a, b in links) + " }"
    return head + "\n\n" + tail + "\n", begin, stop


def build(map_data, game, out):
    img = np.array(Image.open(map_data / "provinces.png").convert("RGB")).astype(
        np.uint32
    )
    keys = (img[..., 0] << 16) | (img[..., 1] << 8) | img[..., 2]
    provinces = paint(keys)
    (out / "map_data").mkdir(parents=True, exist_ok=True)
    rgb = np.stack([(keys >> s) & 255 for s in (16, 8, 0)], -1).astype(np.uint8)
    Image.fromarray(rgb).save(out / "map_data/provinces.png")
    tiles, changed = terrain(map_data, out)

    coastal = {s: [c for c in cs if is_coastal(keys, c)] for s, cs in provinces.items()}
    hubs = {}
    for s, cs in provinces.items():
        inland = [c for c in cs if c not in coastal[s]]
        hubs[s] = dict(
            zip(
                HUBS,
                (inland[0], coastal[s][len(coastal[s]) // 2], *inland[1:4]),
                strict=True,
            )
        )

    write(
        out / "map_data/default.map",
        read(map_data / "default.map").replace(
            "sea_starts = {\n", f"sea_starts = {{\n\t{hx(SEA)} ", 1
        ),
        bom=False,
    )
    network, begin, stop = naval_network(
        game, keys, [c for cs in coastal.values() for c in cs]
    )
    write(out / "common/travel_network/naval_network.txt", network)
    rows = (
        (map_data / "adjacencies.csv")
        .read_text(encoding="utf-8-sig")
        .rstrip("\n")
        .split("\n")
    )
    row = f"{hx(GULF)};{hx(SEA)};canal_te_moon;-1;{begin[0]};{begin[1]};{stop[0]};{stop[1]};;Moon"
    write(
        out / "map_data/adjacencies.csv",
        "\n".join(
            [rows[0], row, *rows[1:]]
        ),  # a blank last line is an error in the log
        bom=False,
    )
    terrains = read(map_data / "province_terrains.txt").rstrip("\n")
    lines = "".join(f'\n{hx(c)}="desert"' for cs in provinces.values() for c in cs)
    write(
        out / "map_data/province_terrains.txt",
        terrains + lines + f'\n{hx(SEA)}="ocean"\n',
        bom=False,
    )

    def quoted(cs):
        return " ".join(f'"{hx(c)}"' for c in cs)

    text = ""
    for i, (s, cs) in enumerate(provinces.items()):
        hub = "".join(f'    {k} = "{hx(c)}"\n' for k, c in hubs[s].items())
        text += (
            f'{s} = {{\n    id = {FIRST_ID + i}\n    subsistence_building = "building_subsistence_farm"\n'
            f"    provinces = {{ {quoted(cs)} }}\n{hub}    arable_land = 1\n"
            '    arable_resources = { "building_livestock_ranch" }\n'
            "    capped_resources = {\n        building_iron_mine = 40\n        building_lead_mine = 20\n    }\n"
            f"    naval_exit_id = {SEA_ID}\n}}\n\n"
        )
    write(out / "map_data/state_regions/zz_te_moon.txt", text)
    write(out / "map_data/state_regions/zzz_te_space_seas.txt",
          f"STATE_CISLUNAR_SPACE = {{\n    id = {SEA_ID}\n    provinces = {{ \"{hx(SEA)}\" }}\n}}\n")  # fmt: skip
    # The file name matters: provinces are numbered in strategic region load order (see the module docstring).
    write(out / "common/strategic_regions/zzzz_te_space_regions.txt",
          f"region_te_moon = {{\n\tcapital_province = {hx(hubs[STATES[0]]['city'])}\n\tmap_color = {{ 0.7 0.7 0.75 }}\n"
          f"\tstates = {{ {' '.join(STATES)} }}\n}}\n\nregion_te_cislunar_space = {{\n\tstates = {{ STATE_CISLUNAR_SPACE }}\n}}\n")  # fmt: skip

    write(out / "common/strait_definitions/te_space_straits.txt",
          "canal_te_moon = {\n\ttype = artificial\n\ttotal_block_requires_full_control = no\n"
          "\tmilitary_block_requires_full_control = no\n\tgrievance_mult = 0.5\n"
          f"\tfirst_land_endpoint = {hx(FLORIDA_PORT)}\n\tsecond_land_endpoint = {hx(FLORIDA_CITY)}\n"
          f"\tfirst_sea_endpoint = {hx(GULF)}\n\tsecond_sea_endpoint = {hx(SEA)}\n}}\n")  # fmt: skip
    write(out / "common/buildings/te_spaceport.txt",
          "building_te_spaceport = {\n\tbuilding_group = bg_canals\n"
          '\ticon = "gfx/interface/icons/building_icons/panama_canal.dds"\n\tstrait = canal_te_moon\n'
          "\texpandable = no\n\tdownsizeable = no\n\tunique = yes\n\trequired_construction = construction_cost_canal\n"
          "\tpotential = { state_region = s:STATE_FLORIDA }\n\tpossible = { always = no }\n"
          "\tentity_not_constructed = { }\n\tentity_under_construction = { }\n\tentity_constructed = { }\n"
          '\tlocator = "canal_panama_locator"\n\tproduction_method_groups = { pmg_canal }\n'
          '\tbackground = "gfx/interface/icons/building_icons/backgrounds/building_panel_bg_harbour.dds"\n}\n')  # fmt: skip

    write(out / "common/country_definitions/te_moon.txt",
          f"{TAG} = {{\n\tcolor = {{ 170 170 180 }}\n\tcountry_type = decentralized\n\ttier = principality\n"
          f"\tcultures = {{ inuit }}\n\tcapital = {STATES[0]}\n}}\n")  # fmt: skip
    write(out / "common/history/countries/lun - moon.txt",
          f"COUNTRIES = {{\n\tc:{TAG} ?= {{\n\t\teffect_starting_technology_tier_6_tech = yes\n"
          "\t\teffect_native_conscription_10 = yes\n\t\teffect_starting_politics_traditional = yes\n\t}\n}\n")  # fmt: skip
    write(out / "common/history/states/zz_te_moon.txt",
          "STATES = {\n" + "".join(
              f"\ts:{s} = {{\n\t\tcreate_state = {{\n\t\t\tcountry = c:{TAG}\n"
              f"\t\t\towned_provinces = {{ {' '.join(hx(c) for c in cs)} }}\n\t\t}}\n\t}}\n" for s, cs in provinces.items()) + "}\n")  # fmt: skip
    # Two states get a handful of people and two get none, to see what the engine makes of an empty state.
    write(out / "common/history/pops/zz_te_moon.txt",
          "POPS = {\n" + "".join(
              f"\ts:{s} = {{\n\t\tregion_state:{TAG} = {{\n\t\t\tcreate_pop = {{ culture = inuit size = 100 }}\n\t\t}}\n\t}}\n"
              for s in STATES[:2]) + "}\n")  # fmt: skip

    for k in HUBS:
        name = f"gfx/map/map_object_data/generated_map_object_locators_{k}.txt"
        t = read(game / name).rstrip()
        end = re.search(r"\n\t\}\s*\n\}$", t).start()
        add = ""
        for i, s in enumerate(STATES):
            x, y = centre(keys, hubs[s][k])
            add += (f"\n\t\t{{\n\t\t\tid={FIRST_ID + i}\n\t\t\tposition={{ {x}.0 0.000000 {y}.0 }}\n"
                    "\t\t\trotation={ 0.0 0.0 0.0 1.0 }\n\t\t\tscale={ 1.0 1.0 1.0 }\n\t\t}")  # fmt: skip
        write(out / name, t[:end] + add + t[end:] + "\n")

    loc = {TAG: "The Moon", f"{TAG}_ADJ": "Lunar", "STATE_CISLUNAR_SPACE": "Cislunar Space", "region_te_moon": "The Moon",
           "region_te_cislunar_space": "Cislunar Space", "canal_te_moon": "Moon Launch Corridor",
           "building_te_spaceport": "Lunar Spaceport", "building_te_spaceport_lens_option": "Lunar Spaceport"}  # fmt: skip
    for s, n in zip(STATES, NAMES, strict=True):
        loc[s] = n
        loc.update({f"HUB_NAME_{s}_{k}": f"{n} {k.title()}" for k in HUBS})
    write(out / "localization/english/te_moon_spike_l_english.yml",
          "l_english:\n" + "".join(f' {k}: "{v}"\n' for k, v in loc.items()))  # fmt: skip
    write(out / ".metadata/metadata.json", json.dumps({
        "name": "TE spike (Moon on the map)", "id": "", "version": "0.0.1", "supported_game_version": "1.15.3",
        "short_description": "Scratch variant: a four-state Moon behind a spaceport canal.", "tags": ["Gameplay"],
        "relationships": [], "game_custom_data": {"multiplayer_synchronized": True}}, indent="\t") + "\n", bom=False)  # fmt: skip
    return {"tiles": tiles, "nodes_changed": changed, "canal": row, "coastal": {s: len(c) for s, c in coastal.items()},
            "hubs": {s: {k: hx(c) for k, c in h.items()} for s, h in hubs.items()}}  # fmt: skip


if __name__ == "__main__":
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    for a in ("--map-data", "--game", "--out"):
        ap.add_argument(a, type=Path, required=True)
    args = ap.parse_args()
    print(json.dumps(build(args.map_data, args.game, args.out), indent=1))
