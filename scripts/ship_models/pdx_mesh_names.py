#!/usr/bin/env python3
"""List the sub-meshes (with triangles and size) and locators in a Paradox binary .mesh file.

    python3 scripts/ship_models/pdx_mesh_names.py <file.mesh> ...
    python3 scripts/ship_models/pdx_mesh_names.py --damage-uv <hull.mesh>
    python3 scripts/ship_models/pdx_mesh_names.py --tops <file.mesh> ... -- <x,y> ...

Stdlib only, so it reads vanilla's meshes too: measure a vanilla template's length and
triangle budget per LOD before modelling its replacement (docs/guides/ship_models.md).

A .mesh starts with ``@@b@`` and is a flat run of two kinds of record:
  - an object: one ``[`` per level of depth, then a zero-terminated name;
  - a property of the last object: ``!``, a one-byte name length, the name, a type
    byte (``i`` int32, ``f`` float32, ``s`` string), an int32 count, then the values
    (a string is an int32 byte length and the bytes).
Depth 1 holds ``object`` (its depth-2 children are the sub-meshes the .asset's
``meshsettings`` name; its own ``lodperc`` property lists the LOD switches) and
``locator`` (its depth-2 children are the locators that fleet entity ``attach`` blocks
and entity events name). Under a sub-mesh, each ``mesh`` object (depth 3) carries ``tri``
(three indices a triangle) and its ``aabb`` child carries ``min`` and ``max`` (the game's
axes: y up, z along the ship). Nothing else is decoded.

Used by test_ship_models.py to catch the failures the engine keeps quiet about: a
``meshsettings`` name the mesh doesn't have, an ``attach`` on a missing locator, LOD
switches the .asset's ``lod_percentages`` don't repeat.

``--damage-uv`` fits a hull's second UV set (where the hull shader puts damage decals)
against position, in the Blender terms the model scripts use (y along the ship, bow at -y;
z up; v as the game reads it): on the sides (both mirror each other) u against y and v
against z; on the deck u against y and v against x and |x|. Run it on the vanilla hull a
model replaces. A fit with rms near 0 is a straight projection to copy into build_hull
(vertices offset by whole units sit on another UV tile of the same projection; the light
cruiser's sides have one such island). Where that leaves a large rms, a robust refit looks
for a line through at least three quarters of the vertices and reports how many it left out
(islands on another mapping: the dreadnought's bow, a fifth of the super-dreadnought's sides);
a large rms after that means vanilla's layout isn't a straight projection there, so the
model's mapping is a guess to check in a battle.

``--tops`` casts a vertical ray at each ``x,y`` (Blender terms) through LOD 0 of the meshes
given (a model's base and hull) and prints every height it crosses: the roofs and decks to
put a model's damage fires on (gen_fleet_entities.DAMAGE).
"""

from __future__ import annotations

import math
import re
import struct
import sys
from pathlib import Path


def _yaw(props: dict) -> float | None:
    """A locator's turn about the vertical in degrees, in blender_kit.locator's terms (0 faces
    the bow, 90 port, 180 aft), from vanilla's 4x4 ``tx`` (rows are the axes' images, the
    bow is -z) or the exporter's quaternion ``q`` (x, y, z, w)."""
    if "tx" in props:
        m = props["tx"]
        fx, fz = -m[8], -m[10]
    elif "q" in props:
        x, y, z, w = props["q"]
        # the image of (0, 0, -1) under q
        fx = -(2 * (x * z + w * y))
        fz = -(1 - 2 * (x * x + y * y))
    else:
        return None
    if abs(fx) < 1e-6 and abs(fz) < 1e-6:
        return None
    yaw = round(math.degrees(math.atan2(fx, -fz)), 1) % 360.0
    return 0.0 if yaw in (0.0, 360.0) else yaw


def mesh_names(path) -> dict:
    """{"meshes": [...], "locators": [...], "lodperc": [...], "stats": {mesh: {"tris": n,
    "min": [x, y, z], "max": [x, y, z]}}, "yaw": {locator: degrees or None}}, names in file
    order."""
    data = Path(path).read_bytes()
    if data[:4] != b"@@b@":
        raise ValueError(f"{path}: not a binary Paradox asset")
    pos = 4
    out = {"meshes": [], "locators": [], "lodperc": [], "stats": {}, "yaw": {}}
    locator_props = {}
    section = shape = node = None
    depth = 0
    while pos < len(data):
        tag = data[pos:pos + 1]
        if tag == b"[":
            depth = 0
            while data[pos:pos + 1] == b"[":
                depth += 1
                pos += 1
            end = data.index(b"\0", pos)
            name = data[pos:end].decode("latin-1")
            pos = end + 1
            if depth == 1:
                section = name
            elif depth == 2 and section == "object":
                out["meshes"].append(name)
                shape = name
                out["stats"][shape] = {"tris": 0, "min": None, "max": None}
            elif depth >= 3:
                node = name
            elif depth == 2 and section == "locator":
                out["locators"].append(name)
                locator_props[name] = {}
        elif tag == b"!":
            name_len = data[pos + 1]
            prop = data[pos + 2:pos + 2 + name_len].decode("latin-1")
            pos += 2 + name_len
            kind = data[pos:pos + 1]
            (count,) = struct.unpack_from("<i", data, pos + 1)
            pos += 5
            if kind in (b"i", b"f"):
                if depth == 2 and section == "locator" and kind == b"f" and prop in ("tx", "q"):
                    locator_props[out["locators"][-1]][prop] = struct.unpack_from(f"<{count}f", data, pos)
                if depth == 1 and section == "object" and prop == "lodperc" and kind == b"f":
                    out["lodperc"] = [round(v, 4) for v in struct.unpack_from(f"<{count}f", data, pos)]
                elif depth >= 3 and section == "object" and shape:
                    stats = out["stats"][shape]
                    if node == "mesh" and prop == "tri":
                        stats["tris"] += count // 3
                    elif node == "aabb" and prop in ("min", "max") and kind == b"f":
                        box = [round(v, 3) for v in struct.unpack_from(f"<{count}f", data, pos)]
                        old = stats[prop]
                        pick = min if prop == "min" else max
                        stats[prop] = box if old is None else [pick(a, b) for a, b in zip(old, box)]
                pos += 4 * count
            elif kind == b"s":
                for _ in range(count):
                    (length,) = struct.unpack_from("<i", data, pos)
                    pos += 4 + length
            else:
                raise ValueError(f"{path}: unknown property type {kind!r} at byte {pos}")
        else:
            raise ValueError(f"{path}: unexpected byte {tag!r} at {pos}")
    out["yaw"] = {name: _yaw(props) for name, props in locator_props.items()}
    return out


def _mesh_arrays(path, props) -> list:
    """Each ``mesh`` record's arrays named in props (``p``, ``n``, ``u1``, ``tri``, ...), with
    its sub-mesh's name under "shape"."""
    data = Path(path).read_bytes()
    pos, depth, node, section, shape, arrays = 4, 0, None, None, None, []
    while pos < len(data):
        tag = data[pos:pos + 1]
        if tag == b"[":
            depth = 0
            while data[pos:pos + 1] == b"[":
                depth += 1
                pos += 1
            end = data.index(b"\0", pos)
            node = data[pos:end].decode("latin-1")
            pos = end + 1
            if depth == 1:
                section = node
            elif depth == 2 and section == "object":
                shape = node
            if node == "mesh":
                arrays.append({"shape": shape})
        else:
            name_len = data[pos + 1]
            prop = data[pos + 2:pos + 2 + name_len].decode("latin-1")
            pos += 2 + name_len
            kind = data[pos:pos + 1]
            (count,) = struct.unpack_from("<i", data, pos + 1)
            pos += 5
            if kind in (b"i", b"f"):
                if node == "mesh" and prop in props:
                    arrays[-1][prop] = struct.unpack_from(f"<{count}{'f' if kind == b'f' else 'i'}", data, pos)
                pos += 4 * count
            else:
                for _ in range(count):
                    (length,) = struct.unpack_from("<i", data, pos)
                    pos += 4 + length
    return arrays


def surfaces_at(paths, points) -> dict:
    """{(x, y): [z, ...]}: the heights where a vertical ray at each (x, y) crosses the LOD 0
    sub-meshes of the meshes (the ensign left out), in the model scripts' terms (x port, y aft
    with the bow at -y, z up). For putting a model's damage fires on a roof or a deck
    (gen_fleet_entities.DAMAGE): the top value can be a mast or a funnel, so sample round a
    point and take a height several samples share."""
    tris = []
    for path in paths:
        for a in _mesh_arrays(path, ("p", "tri")):
            shape = a["shape"] or ""
            if "p" not in a or "tri" not in a or "flag" in shape or re.search(r"LOD_[1-9]", shape):
                continue
            p = a["p"]
            v = [(p[i], p[i + 2], p[i + 1]) for i in range(0, len(p), 3)]  # game (x, y up, z) -> (x, y, z up)
            tri = a["tri"]
            tris.extend((v[tri[k]], v[tri[k + 1]], v[tri[k + 2]]) for k in range(0, len(tri), 3))
    out = {}
    for x, y in points:
        zs = set()
        for a, b, c in tris:
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-12:
                continue
            l1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d
            l2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
            if min(l1, l2, 1 - l1 - l2) >= -1e-9:
                zs.add(round(l1 * a[2] + l2 * b[2] + (1 - l1 - l2) * c[2], 3))
        out[(x, y)] = sorted(zs)
    return out


def damage_uv_fit(path) -> dict:
    """Linear fits of the second UV set: {"side u ~ y": (a, b, rms, n, wrapped), ...}, each
    value ~ a + b * coordinate (+ a whole number for the `wrapped` vertices), over the
    side-facing and the up-facing vertices."""
    arrays = _mesh_arrays(path, ("p", "n", "u1"))
    samples = {"side u ~ y": [], "side v ~ z": [], "deck u ~ y": [], "deck v ~ x": [], "deck v ~ |x|": []}
    for a in arrays:
        if not all(k in a for k in ("p", "n", "u1")):
            continue
        for i in range(len(a["p"]) // 3):
            gx, gy, gz = a["p"][3 * i:3 * i + 3]
            nx, ny, _ = a["n"][3 * i:3 * i + 3]
            u, v = a["u1"][2 * i:2 * i + 2]
            x, y, z = gx, gz, gy  # Blender axes
            if abs(nx) > 0.7:
                samples["side u ~ y"].append((y, u))
                samples["side v ~ z"].append((z, v))
            elif ny > 0.7:
                samples["deck u ~ y"].append((y, u))
                samples["deck v ~ x"].append((x, v))
                samples["deck v ~ |x|"].append((abs(x), v))
    def line(pts):
        mx = sum(p[0] for p in pts) / len(pts)
        my = sum(p[1] for p in pts) / len(pts)
        var = sum((p[0] - mx) ** 2 for p in pts)
        b = sum((p[0] - mx) * (p[1] - my) for p in pts) / var if var else 0.0
        a = my - b * mx
        return a, b, math.sqrt(sum((p[1] - (a + b * p[0])) ** 2 for p in pts) / len(pts))

    def robust(pts):
        """A line through most of pts: the median slope of point pairs (on a subsample) and the
        median intercept, so whole-tile islands and a few stray ones can't skew it; then whole
        units off each point and a least-squares refit of the points within 0.02 of it."""
        sub = pts[::max(1, len(pts) // 250)]
        slopes = sorted((q[1] - p[1]) / (q[0] - p[0]) for i, p in enumerate(sub) for q in sub[i + 1:]
                        if abs(q[0] - p[0]) > 1e-4)
        if not slopes:
            return None
        b = slopes[len(slopes) // 2]
        rests = sorted(p[1] - b * p[0] for p in pts)
        a = rests[len(rests) // 2]
        kept = pts
        for _ in range(3):
            shifted = [(p[0], p[1] - round(p[1] - (a + b * p[0]))) for p in pts]
            kept = [p for p in shifted if abs(p[1] - (a + b * p[0])) < 0.02]
            if len(kept) < 2:
                return None
            a, b, rms = line(kept)
        wrapped = sum(1 for p in pts if round(p[1] - (a + b * p[0])))
        return a, b, rms, wrapped, len(pts) - len(kept)

    fits = {}
    for key, pts in samples.items():
        if len(pts) < 2:
            continue
        a, b, rms = line(pts)
        wrapped = dropped = 0
        if rms >= 0.01:
            # UVs past 1 tile: fit on the median vertex's tile, take whole units off the rest, refit
            for _ in range(3):
                shifts = [round(p[1] - (a + b * p[0])) for p in pts]
                wrapped = sum(1 for k in shifts if k)
                a, b, rms = line([(p[0], p[1] - k) for p, k in zip(pts, shifts)])
        if rms >= 0.01:
            # still skewed: islands a tile over pulled the first fit off, or some islands follow
            # another mapping (the dreadnought's bow, a fifth of the super-dreadnought's and the
            # troop ship's sides). A line through three quarters of the vertices or more is the
            # projection to copy; the rest are decals' business only where they land.
            fit = robust(pts)
            if fit and fit[2] < rms and fit[4] <= 0.25 * len(pts):
                a, b, rms, wrapped, dropped = fit
        fits[key] = (round(a, 4), round(b, 4), round(rms, 4), len(pts), wrapped, dropped)
    return fits


if __name__ == "__main__":
    if sys.argv[1:2] == ["--damage-uv"]:
        for arg in sys.argv[2:]:
            print(arg)
            for key, (a, b, rms, n, wrapped, dropped) in damage_uv_fit(arg).items():
                coord = key.split("~ ")[1]
                note = f", {wrapped} offset by whole units" if wrapped else ""
                note += f", {dropped} on another mapping left out" if dropped else ""
                flag = "" if rms < 0.01 else "   <- not a straight projection"
                print(f"  {key:13s}: {a:+.4f} {b:+.4f} * {coord:3s} (rms {rms:.4f}, {n} vertices{note}){flag}")
        sys.exit(0)
    if sys.argv[1:2] == ["--tops"]:
        cut = sys.argv.index("--", 2)
        points = [tuple(float(c) for c in arg.split(",")) for arg in sys.argv[cut + 1:]]
        for (x, y), zs in surfaces_at(sys.argv[2:cut], points).items():
            print(f"  x {x:+.2f}, y {y:+.2f}: {', '.join(f'{z:.3f}' for z in zs) or 'nothing'}")
        sys.exit(0)
    for arg in sys.argv[1:]:
        names = mesh_names(arg)
        print(arg)
        for mesh in names["meshes"]:
            st = names["stats"][mesh]
            size = ""
            if st["min"] and st["max"]:
                dx, dy, dz = (b - a for a, b in zip(st["min"], st["max"]))
                size = f"  {dz:.2f} long, {dx:.2f} wide, {dy:.2f} high"
            print(f"  {mesh}: {st['tris']:,} triangles{size}")
        print("  locators:", ", ".join(
            name + (f" (yaw {names['yaw'][name]:g})" if names["yaw"].get(name) else "") for name in names["locators"]))
        if names["lodperc"]:
            print("  lodperc: ", names["lodperc"])
