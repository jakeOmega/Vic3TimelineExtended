#!/usr/bin/env python3
"""The gold star on a skill that gives a skilled public's bonus now (gui/te_demographics_widgets.gui, te_demog_sk_star).

    .venv/bin/python scripts/image_pipeline/gen_skilled_public_star.py

Needs Pillow. Drawn at 22 px in a skill's cell, so it is flat: a dark edge, a light rim and two golds a facet.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.image_pipeline.icon_dds import write_dds  # noqa: E402

OUT = ROOT / "gfx" / "interface" / "icons" / "demographics_icons" / "skilled_public.dds"
SIZE, SCALE = 88, 4
CENTRE, OUTER, INNER = (44, 47), 33, 14.5   # the star's middle, its points' reach and its notches', in pixels
EDGE, RIM, LIGHT, DARK = (40, 26, 12, 255), (255, 232, 158, 255), (246, 198, 82, 255), (206, 143, 38, 255)


def corners(outer: float, inner: float) -> list[tuple[float, float]]:
    """The star's ten corners, from the top point round clockwise."""
    return [((CENTRE[0] + r * math.sin(i * math.pi / 5)) * SCALE, (CENTRE[1] - r * math.cos(i * math.pi / 5)) * SCALE)
            for i, r in enumerate([outer, inner] * 5)]


def render() -> Image.Image:
    im = Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    star = corners(OUTER, INNER)
    draw.line(star + star[:2], fill=EDGE, width=14 * SCALE, joint="curve")
    draw.polygon(star, fill=RIM)
    middle, face = (CENTRE[0] * SCALE, CENTRE[1] * SCALE), corners(OUTER - 4.5, INNER - 2)
    for i in range(10):     # the facet left of each point in the light, the one right of it in the shade
        draw.polygon([middle, face[i], face[(i + 1) % 10]], fill=DARK if i % 2 == 0 else LIGHT)
    return im.resize((SIZE, SIZE), Image.LANCZOS)


if __name__ == "__main__":
    write_dds(render(), OUT)
    print(f"wrote {OUT.relative_to(ROOT)}")
