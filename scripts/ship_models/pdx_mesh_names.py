#!/usr/bin/env python3
"""List the sub-mesh and locator names in a Paradox binary .mesh file (stdlib only).

    python3 scripts/ship_models/pdx_mesh_names.py <file.mesh>

A .mesh starts with ``@@b@`` and is a flat run of two kinds of record:
  - an object: one ``[`` per level of depth, then a zero-terminated name;
  - a property of the last object: ``!``, a one-byte name length, the name, a type
    byte (``i`` int32, ``f`` float32, ``s`` string), an int32 count, then the values
    (a string is an int32 byte length and the bytes).
Depth 1 holds ``object`` (its depth-2 children are the sub-meshes the .asset's
``meshsettings`` name; its own ``lodperc`` property lists the LOD switches) and
``locator`` (its depth-2 children are the locators that fleet entity ``attach`` blocks
and entity events name). Nothing else is decoded.

Used by test_ship_models.py to catch the failures the engine keeps quiet about: a
``meshsettings`` name the mesh doesn't have, an ``attach`` on a missing locator, LOD
switches the .asset's ``lod_percentages`` don't repeat.
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path


def mesh_names(path) -> dict[str, list]:
    """{"meshes": [...], "locators": [...], "lodperc": [...]} in file order."""
    data = Path(path).read_bytes()
    if data[:4] != b"@@b@":
        raise ValueError(f"{path}: not a binary Paradox asset")
    pos = 4
    out = {"meshes": [], "locators": [], "lodperc": []}
    section = None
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
        print("  meshes:  ", ", ".join(names["meshes"]))
        print("  locators:", ", ".join(names["locators"]))
        if names["lodperc"]:
            print("  lodperc: ", names["lodperc"])
