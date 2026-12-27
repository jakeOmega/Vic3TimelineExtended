#!/usr/bin/env python3
"""The picture of the Empty Specialty Slot alert (common/alert_types/te_system_alerts.txt, ch_slot_empty): the Art
specialty's palette with a gold plus sign over its lower right, the plus an empty slot's own tile shows.

    .venv/bin/python scripts/image_pipeline/gen_ch_alert_icon.py

Needs Pillow. The palette has a transparent ground, as an alert's texture must (test_alert_textures.py).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.image_pipeline.gen_ch_model_pie_textures import write_dds  # noqa: E402

ICONS = ROOT / "gfx" / "interface" / "icons" / "ch_icons"
SIZE, SCALE = 150, 4
PALETTE = 116  # smaller than the button, so the alert's green shows round it
CENTRE, ARM, HALF = (100, 97), 26, 9  # the plus: its middle, its arm's length and half its thickness, in pixels
OUTLINE, GOLD, LIGHT = (40, 26, 12, 255), (232, 178, 58, 255), (255, 222, 128, 255)


def plus(draw: ImageDraw.ImageDraw, grow: float, colour: tuple, shift: float = 0) -> None:
    x, y = CENTRE[0] + shift, CENTRE[1] + shift
    for w, h in ((ARM, HALF), (HALF, ARM)):
        box = [x - w - grow, y - h - grow, x + w + grow, y + h + grow]
        draw.rounded_rectangle([v * SCALE for v in box], radius=(3 + max(grow, 0)) * SCALE, fill=colour)


def render() -> Image.Image:
    palette = Image.open(ICONS / "specialty_art.dds").convert("RGBA").resize((PALETTE, PALETTE), Image.LANCZOS)
    base = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    base.paste(palette, ((SIZE - PALETTE) // 2,) * 2)
    layer = Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    plus(draw, 4, OUTLINE)
    plus(draw, 0, LIGHT)
    plus(draw, -2, GOLD, 1)
    return Image.alpha_composite(base, layer.resize((SIZE, SIZE), Image.LANCZOS))


if __name__ == "__main__":
    write_dds(np.asarray(render()), ICONS / "slot_empty.dds")
    print("wrote gfx/interface/icons/ch_icons/slot_empty.dds")
