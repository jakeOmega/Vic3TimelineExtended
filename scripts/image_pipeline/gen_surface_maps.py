#!/usr/bin/env python3
"""Draw the Surface Maps window's five world maps from NASA and USGS mosaics.

    python3 scripts/image_pipeline/gen_surface_maps.py [world ...]
    python3 scripts/image_pipeline/gen_surface_maps.py --png DIR [world ...]

Writes gfx/interface/illustrations/space_race/surface_<world>.dds, 1920 x 960
(the window draws it at 960 x 480; the other half is for large UI scales), one
per world of gen_solar_sites.SURFACE_BODIES. Each is a global mosaic from the
USGS Astropedia bucket, in simple cylindrical projection, which is what
gen_solar_sites.surface_position assumes: longitude runs evenly from the map's
left edge, latitude from its top. A source's own center meridian is CENTER
there. The mosaics are public domain (U.S. Geological Survey Astrogeology
Science Center; NASA's Lunar Reconnaissance Orbiter, Viking, MESSENGER,
Magellan and Cassini missions).

Reads the mosaics over HTTPS with rasterio, a line at a time (Mars and Mercury
take about a minute each, the Moon, of which it reads one line in 19, longer). rasterio and numpy are not in requirements.txt:
`pip install rasterio`. --png writes PNGs to look at instead of the DDS files.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / "gfx" / "interface" / "illustrations" / "space_race"
WIDTH, HEIGHT = 1920, 960
SOURCE = "/vsicurl/https://asc-pds-services.s3.us-west-2.amazonaws.com/mosaic/"
MOSAICS = {
    "moon": "Lunar_LRO_LROC-WAC_Mosaic_global_100m_June2013.tif",
    "mercury": "Mercury_MESSENGER_ClrMosaic_global_665m_v3.tif",
    "venus": "Venus_Magellan_C3-MDIR_Colorized_Global_Mosaic_4641m.tif",
    "mars": "Mars_Viking_ClrMosaic_global_925m.tif",
    "titan": "Titan_ISS_P19658_Mosaic_Global_4km.tif",
}


def read(world: str):
    """The mosaic at the map's size, as floats (rows, columns, bands)."""
    import numpy as np
    import rasterio
    from rasterio.enums import Resampling

    with rasterio.open(SOURCE + MOSAICS[world]) as src:
        if world == "moon":   # 6 GB: three lines a map row, thinned, then averaged
            thin = src.read(1, out_shape=(3 * HEIGHT, 3 * WIDTH), resampling=Resampling.nearest)
            data = thin.reshape(1, HEIGHT, 3, WIDTH, 3).mean(axis=(2, 4))
        else:
            data = src.read(out_shape=(src.count, HEIGHT, WIDTH), resampling=Resampling.average)
    return np.moveaxis(data, 0, -1).astype(np.float32)


def _fill(rgb, holes):
    """Fill the mosaic's gaps from their surroundings, a pixel's width at a time."""
    import numpy as np

    from PIL import Image, ImageFilter

    rgb, holes = rgb.copy(), holes.copy()
    gaps = holes.copy()
    rgb[holes] = 0
    for _ in range(WIDTH):
        if not holes.any():
            break
        known = (~holes).astype(np.float32)
        total, count = np.zeros_like(rgb), np.zeros_like(known)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            k = np.roll(known, (dy, dx), (0, 1))
            if dy:
                k[0 if dy > 0 else -1] = 0   # the poles don't wrap
            total += np.roll(rgb, (dy, dx), (0, 1)) * k[..., None]
            count += k
        reach = holes & (count > 0)
        rgb[reach] = total[reach] / count[reach][:, None]
        holes &= ~reach
    # The fill runs in streaks: soften it, and only it.
    soft = np.stack([np.asarray(Image.fromarray(np.clip(rgb[..., i], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(24)))
                     for i in range(rgb.shape[2])], axis=2)
    rgb[gaps] = soft[gaps]
    return rgb


def _saturate(rgb, share: float):
    grey = rgb.mean(axis=2, keepdims=True)
    return grey + (rgb - grey) * share


def _tint(grey, dark, light):
    """`grey` (0 to 1) as a ramp from one color to another."""
    import numpy as np

    d, li = np.array(dark, np.float32), np.array(light, np.float32)
    return d + (li - d) * grey[..., None]


def render(world: str):
    """The finished map as a PIL image: gaps filled, and dim enough for the labels."""
    import numpy as np
    from PIL import Image

    a = read(world)
    if world == "moon":
        g = a[..., 0]
        lo, hi = np.percentile(g, (0.5, 99.7))
        a = _tint(np.clip((g - lo) / (hi - lo), 0, 1), (24, 24, 26), (214, 210, 202))
    elif world == "mercury":
        a = _saturate(_fill(a, a.max(axis=2) <= 6), 0.4) * 0.92
    elif world == "venus":
        a = _saturate(a, 0.75) * 0.8
    elif world == "mars":
        a = _saturate(a, 0.7)
    elif world == "titan":
        g = a[..., 0]
        lo, hi = np.percentile(g, (1, 99))
        a = _tint(np.clip((g - lo) / (hi - lo), 0, 1), (48, 28, 12), (214, 156, 84))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def map_path(world: str) -> Path:
    return OUT_DIR / f"surface_{world}.dds"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("worlds", nargs="*", help="worlds to draw (default: all)")
    ap.add_argument("--png", type=Path, help="write PNGs to this folder instead")
    args = ap.parse_args()
    worlds = args.worlds or list(MOSAICS)
    unknown = [w for w in worlds if w not in MOSAICS]
    if unknown:
        ap.error(f"no mosaic for {', '.join(unknown)}")
    if args.png:
        args.png.mkdir(parents=True, exist_ok=True)
        for world in worlds:
            render(world).save(args.png / f"surface_{world}.png")
        return
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import convert_event_image as cei

    cei.VERBOSE = False
    texconv = cei.ensure_texconv()
    with tempfile.TemporaryDirectory() as tmp:
        for world in worlds:
            png = Path(tmp) / f"surface_{world}.png"
            render(world).save(png)
            cei.convert_image(png, map_path(world), texconv, fmt="BC7_UNORM_SRGB", do_resize=False)
            print(f"Wrote {map_path(world).relative_to(REPO)}")


if __name__ == "__main__":
    main()
