#!/usr/bin/env python3
"""Pack a ship model's baked PNGs into the four DDS textures Victoria 3's ship shader reads.

    .venv/bin/python scripts/ship_models/bake_to_dds.py <work_dir> <atlas stem> <out_dir>

Reads ``<stem>_{albedo,props,masks,ao}.png`` (written by ``blender_build.py``) and writes
``<stem>_{diffuse,properties,normal,colormask}.dds`` with full mip chains:

- diffuse (DXT5): albedo darkened by ambient occlusion; alpha 255 (the shader clips at
  alpha 0). Weathering is baked into the albedo from position noise, which has no seams.
- properties (DXT5): R 255 as vanilla's, G specular, B metalness, A roughness
  (``GetMaterialProperties( Diffuse, Normal, Properties.a, Properties.g, Properties.b )``).
- normal (DXT5): flat. The shader unpacks x from G and y from A (``UnpackRRxGNormal``),
  so both sit at 128; B is the night-light glow (``EMISSIVE_NIGHT``), R mirrors G.
- colormask (DXT1): R is where the country's first unit color tints the diffuse.

Only the diffuse carries fine detail, so the others are capped (MAX_SIDE) below the bake's
size; the shader samples every texture with the same UVs, so their sizes may differ.

Needs Pillow >= 11.2 (DXT encoding) and numpy: run with the repo's .venv.
"""

from __future__ import annotations

import io
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DDSD_CAPS, DDSD_HEIGHT, DDSD_WIDTH, DDSD_PIXELFORMAT = 0x1, 0x2, 0x4, 0x1000
DDSD_MIPMAPCOUNT, DDSD_LINEARSIZE = 0x20000, 0x80000
DDPF_FOURCC = 0x4
DDSCAPS_COMPLEX, DDSCAPS_TEXTURE, DDSCAPS_MIPMAP = 0x8, 0x1000, 0x400000

AO_FLOOR = 0.40      # fully occluded texels keep this share of their albedo
MAX_SIDE = {"diffuse": 4096, "properties": 1024, "colormask": 1024, "normal": 512}


def mip_chain(im: Image.Image) -> list[Image.Image]:
    levels = [im]
    while levels[-1].size != (1, 1):
        w, h = levels[-1].size
        levels.append(levels[-1].resize((max(1, w // 2), max(1, h // 2)), Image.BOX))
    return levels


def encode_level(im: Image.Image, fourcc: str) -> bytes:
    buf = io.BytesIO()
    im.save(buf, "DDS", pixel_format=fourcc)
    data = buf.getvalue()
    assert data[:4] == b"DDS " and data[84:88] == fourcc.encode(), "unexpected DDS header from Pillow"
    return data[128:]


def write_dds(path: Path, rgba: np.ndarray, fourcc: str, max_side: int = 4096) -> None:
    im = Image.fromarray(rgba.astype(np.uint8), "RGBA")
    while max(im.size) > max_side:
        im = im.resize((im.size[0] // 2, im.size[1] // 2), Image.BOX)
    if fourcc == "DXT1":
        im = im.convert("RGB")
    w, h = im.size
    assert w % 4 == 0 and h % 4 == 0, "texture sides must be multiples of 4 (dds-dimensions CI job)"
    payload = [encode_level(level, fourcc) for level in mip_chain(im)]
    flags = DDSD_CAPS | DDSD_HEIGHT | DDSD_WIDTH | DDSD_PIXELFORMAT | DDSD_MIPMAPCOUNT | DDSD_LINEARSIZE
    pixel_format = struct.pack("<2I4s5I", 32, DDPF_FOURCC, fourcc.encode(), 0, 0, 0, 0, 0)
    caps = struct.pack("<4I", DDSCAPS_COMPLEX | DDSCAPS_TEXTURE | DDSCAPS_MIPMAP, 0, 0, 0)
    header = (struct.pack("<7I", 124, flags, h, w, len(payload[0]), 0, len(payload))
              + b"\0" * 44 + pixel_format + caps + b"\0" * 4)
    path.write_bytes(b"DDS " + header + b"".join(payload))
    print(f"wrote {path} ({w}x{h} {fourcc}, {len(payload)} mips, {path.stat().st_size // 1024} KB)")


def load(work: Path, stem: str, name: str) -> np.ndarray:
    return np.asarray(Image.open(work / f"{stem}_{name}.png").convert("RGB"), dtype=np.float32) / 255.0


def main(work: Path, stem: str, out: Path) -> None:
    albedo, props, masks, ao = (load(work, stem, n) for n in ("albedo", "props", "masks", "ao"))
    out.mkdir(parents=True, exist_ok=True)
    full = np.full(albedo.shape[:2], 255.0)

    shade = AO_FLOOR + (1 - AO_FLOOR) * ao[..., :1]
    diffuse = np.clip(albedo * shade, 0, 1) * 255
    write_dds(out / f"{stem}_diffuse.dds", np.dstack([diffuse, full]), "DXT5", MAX_SIDE["diffuse"])

    rough, spec, metal = props[..., 0], props[..., 1], props[..., 2]
    write_dds(out / f"{stem}_properties.dds",
              np.dstack([full, spec * 255, metal * 255, rough * 255]), "DXT5", MAX_SIDE["properties"])

    flat = np.full(albedo.shape[:2], 128.0)
    write_dds(out / f"{stem}_normal.dds", np.dstack([flat, flat, masks[..., 1] * 255, flat]), "DXT5",
              MAX_SIDE["normal"])

    zero = np.zeros(albedo.shape[:2])
    write_dds(out / f"{stem}_colormask.dds", np.dstack([masks[..., 0] * 255, zero, zero, full]), "DXT1",
              MAX_SIDE["colormask"])


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
