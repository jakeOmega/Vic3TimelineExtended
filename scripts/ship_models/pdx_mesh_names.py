#!/usr/bin/env python3
"""List the sub-meshes (with triangles and size) and locators in a Paradox binary .mesh file.

    python3 scripts/ship_models/pdx_mesh_names.py <file.mesh> ...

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
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path


def mesh_names(path) -> dict:
    """{"meshes": [...], "locators": [...], "lodperc": [...], "stats": {mesh: {"tris": n,
    "min": [x, y, z], "max": [x, y, z]}}}, names in file order."""
    data = Path(path).read_bytes()
    if data[:4] != b"@@b@":
        raise ValueError(f"{path}: not a binary Paradox asset")
    pos = 4
    out = {"meshes": [], "locators": [], "lodperc": [], "stats": {}}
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
        elif tag == b"!":
            name_len = data[pos + 1]
            prop = data[pos + 2:pos + 2 + name_len].decode("latin-1")
            pos += 2 + name_len
            kind = data[pos:pos + 1]
            (count,) = struct.unpack_from("<i", data, pos + 1)
            pos += 5
            if kind in (b"i", b"f"):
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
    return out


if __name__ == "__main__":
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
        print("  locators:", ", ".join(names["locators"]))
        if names["lodperc"]:
            print("  lodperc: ", names["lodperc"])
