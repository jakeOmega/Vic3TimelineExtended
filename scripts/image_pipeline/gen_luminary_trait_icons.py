"""gen_luminary_trait_icons.py - the cards of the luminaries' field traits.

Draws a dark silhouette for each field of common/character_traits/te_luminary_traits.txt
on the gold card of the Combined Arms traits, and writes
gfx/interface/icons/character_trait_icons/<trait>.dds. The bare card is the
brightest value at each pixel over the six Combined Arms cards, since their
silhouettes are darker than it; the middle, which all six cover, is filled in
from the rows above and below. No game, GPU or texconv needed.

    .venv/bin/python scripts/image_pipeline/gen_luminary_trait_icons.py [--sheet out.png]
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from icon_dds import write_dds  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
ICONS = REPO / "gfx" / "interface" / "icons" / "character_trait_icons"
CARDS = ("infantry_screen", "fire_support", "recon", "armor", "air_superiority", "full_spectrum")
INK = (44, 42, 36)
W, H = 240, 320
S = 4  # supersampling


class Pen:
    """Draws in card coordinates; ink adds to the silhouette, `cut` takes away."""

    def __init__(self) -> None:
        self.mask = Image.new("L", (W * S, H * S), 0)
        self.d = ImageDraw.Draw(self.mask)

    @staticmethod
    def _p(points):
        return [(x * S, y * S) for x, y in points]

    def poly(self, *points, cut=False):
        self.d.polygon(self._p(points), fill=0 if cut else 255)

    def line(self, *points, w=6, cut=False):
        fill = 0 if cut else 255
        pts = self._p(points)
        self.d.line(pts, fill=fill, width=int(w * S), joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = w * S / 2
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

    def dot(self, x, y, rx, ry=None, cut=False):
        ry = rx if ry is None else ry
        self.d.ellipse([v * S for v in (x - rx, y - ry, x + rx, y + ry)], fill=0 if cut else 255)

    def ring(self, x, y, rx, ry, w=6, turn=0.0, start=0, end=360):
        t = math.radians(turn)
        pts = []
        for a in range(start, end + 1, 3):
            c, s = rx * math.cos(math.radians(a)), ry * math.sin(math.radians(a))
            pts.append((x + c * math.cos(t) - s * math.sin(t), y + c * math.sin(t) + s * math.cos(t)))
        self.line(*pts, w=w)

    def box(self, x0, y0, x1, y1, r=0, cut=False):
        self.d.rounded_rectangle([v * S for v in (x0, y0, x1, y1)], r * S, fill=0 if cut else 255)


def physicist(p):
    for turn in (90, 30, 150):
        p.ring(120, 160, 80, 30, w=7, turn=turn)
    p.dot(120, 160, 15)
    for a in (-90, 30, 150):
        p.dot(120 + 80 * math.cos(math.radians(a)), 160 + 80 * math.sin(math.radians(a)), 9)


def chemist(p):
    p.poly((100, 80), (140, 80), (140, 140), (190, 232), (182, 246), (58, 246), (50, 232), (100, 140))
    p.box(90, 70, 150, 84, 6)
    p.poly((109, 88), (131, 88), (131, 143), (146, 171), (94, 171), (109, 143), cut=True)
    for x, y, r in ((104, 206, 9), (136, 216, 6), (126, 190, 5)):
        p.dot(x, y, r, cut=True)
    p.dot(112, 56, 6)
    p.dot(130, 44, 8)


def biologist(p):
    top, bottom, turns = 68, 252, 1.5
    left, right = [], []
    for i in range(121):
        y = top + (bottom - top) * i / 120
        x = 46 * math.cos(turns * 2 * math.pi * i / 120)
        left.append((120 + x, y))
        right.append((120 - x, y))
    for i in range(6, 120, 9):
        if abs(left[i][0] - 120) > 14:
            p.line(left[i], right[i], w=5)
    p.line(*left, w=11)
    p.line(*right, w=11)


def mathematician(p):
    p.dot(120, 78, 14)
    p.line((120, 58), (120, 70), w=9)
    p.line((114, 88), (74, 236), w=12)
    p.line((126, 88), (166, 236), w=12)
    p.poly((66, 228), (82, 232), (68, 258))
    p.poly((158, 232), (174, 228), (172, 258))
    p.ring(120, 88, 92, 92, w=8, start=62, end=118)
    p.dot(120, 78, 6, cut=True)


def physician(p):
    p.line((120, 74), (120, 256), w=11)
    p.dot(120, 66, 13)
    pts = []
    for i in range(101):
        t = i / 100
        pts.append((120 + (18 + 24 * (1 - t)) * math.sin(t * 5 * math.pi + 0.4), 92 + 148 * t))
    for a, b in zip(pts, pts[1:]):
        p.line(a, b, w=11)
    p.dot(142, 88, 14, 9)
    p.dot(146, 86, 2.5, cut=True)
    p.line((155, 88), (166, 85), w=3)


def engineer(p):
    for i in range(10):
        a = math.radians(i * 36)
        c, s = math.cos(a), math.sin(a)
        corners = [(56, -13), (82, -9), (82, 9), (56, 13)]
        p.poly(*[(120 + r * c - t * s, 160 + r * s + t * c) for r, t in corners])
    p.dot(120, 160, 64)
    p.dot(120, 160, 40, cut=True)
    p.line((94, 186), (143, 137), w=15)
    p.dot(148, 132, 19)
    p.poly((148, 132), (156, 108), (174, 124), cut=True)
    p.dot(93, 187, 11)


def novelist(p):
    p.poly((116, 112), (88, 98), (46, 98), (46, 222), (88, 222), (116, 236))
    p.poly((124, 112), (152, 98), (194, 98), (194, 222), (152, 222), (124, 236))
    for y in (122, 142, 162, 182, 202):
        p.line((60, y - 4), (84, y - 4), (104, y + 5), w=4, cut=True)
        p.line((180, y - 4), (156, y - 4), (136, y + 5), w=4, cut=True)


def poet(p):
    p.poly((180, 62), (186, 96), (170, 140), (138, 182), (106, 200), (100, 176), (112, 132), (142, 88))
    p.line((174, 72), (118, 176), (84, 246), w=4, cut=True)
    p.line((112, 190), (84, 246), w=6)
    p.poly((168, 142), (150, 138), (158, 158), cut=True)
    p.poly((112, 128), (126, 138), (108, 146), cut=True)
    p.line((56, 252), (84, 246), (108, 254), (138, 246), (176, 252), w=5)


def painter(p):
    p.dot(120, 164, 78, 62)
    p.dot(154, 198, 15, 12, cut=True)
    for x, y in ((74, 160), (92, 132), (126, 122), (160, 138)):
        p.dot(x, y, 11, cut=True)
    p.line((190, 74), (104, 188), w=16, cut=True)
    p.line((192, 72), (112, 178), w=8)
    p.poly((118, 180), (106, 170), (84, 206))


def sculptor(p):
    p.dot(118, 102, 33, 38)
    p.poly((148, 92), (160, 112), (148, 118), (144, 134), (118, 142))
    p.poly((94, 128), (136, 128), (142, 166), (176, 184), (184, 216), (60, 216), (64, 184), (92, 166))
    p.box(84, 222, 156, 234)
    p.box(70, 238, 170, 254, 3)
    p.line((92, 84), (112, 76), (134, 82), w=4, cut=True)
    p.line((90, 98), (106, 92), (122, 96), w=4, cut=True)


def composer(p):
    p.dot(80, 216, 23, 17)
    p.dot(160, 200, 23, 17)
    p.line((98, 212), (98, 104), w=9)
    p.line((178, 196), (178, 88), w=9)
    p.poly((94, 94), (182, 78), (182, 106), (94, 122))


def _mask_face(p, x, y, up):
    p.poly((x - 40, y - 46), (x, y - 38), (x + 40, y - 46), (x + 38, y + 10), (x + 20, y + 42),
           (x, y + 52), (x - 20, y + 42), (x - 38, y + 10))
    p.dot(x - 17, y - 14, 9, 6, cut=True)
    p.dot(x + 17, y - 14, 9, 6, cut=True)
    s = 1 if up else -1
    base = y + 16 if up else y + 32
    p.line(*[(x + dx, base + s * (12 - dx * dx / 34)) for dx in range(-20, 21, 2)], w=6, cut=True)


def playwright(p):
    _mask_face(p, 86, 128, True)
    p.poly((106, 144), (194, 138), (194, 262), (106, 262), cut=True)
    _mask_face(p, 154, 200, False)


def filmmaker(p):
    p.dot(92, 104, 34)
    p.dot(158, 110, 28)
    for x, y, r in ((92, 104, 34), (158, 110, 28)):
        for i in range(5):
            a = math.radians(i * 72 - 90)
            p.dot(x + r * 0.58 * math.cos(a), y + r * 0.58 * math.sin(a), r * 0.17, cut=True)
    p.box(62, 142, 164, 202, 7)
    p.poly((168, 164), (194, 148), (194, 196), (168, 180))
    p.line((112, 204), (78, 256), w=8)
    p.line((116, 204), (150, 256), w=8)
    p.dot(84, 172, 11, cut=True)


def filmstar(p):
    pts = []
    for i in range(10):
        r = 84 if i % 2 == 0 else 35
        a = math.radians(i * 36 - 90)
        pts.append((120 + r * math.cos(a), 166 + r * math.sin(a)))
    p.poly(*pts)
    p.box(92, 144, 148, 188, 3, cut=True)
    p.box(98, 158, 142, 182)
    p.poly((98, 146), (142, 146), (142, 156), (98, 156))
    for x in (104, 118, 132):
        p.poly((x, 156), (x + 6, 156), (x + 10, 146), (x + 4, 146), cut=True)


def singer(p):
    p.dot(120, 104, 34)
    p.box(86, 104, 154, 124)
    for y in (86, 100, 114):
        p.line((92, y), (148, y), w=3, cut=True)
    p.poly((90, 128), (150, 128), (136, 146), (104, 146))
    p.line((120, 146), (120, 244), w=9)
    p.box(80, 244, 160, 256, 5)
    for d in (52, 68):
        p.ring(120, 104, d, d, w=5, start=-32, end=32)
        p.ring(120, 104, d, d, w=5, start=148, end=212)


def athlete(p):
    p.dot(148, 84, 16)
    p.line((136, 112), (112, 164), w=24)
    p.line((140, 112), (166, 134), (188, 120), w=11)
    p.line((130, 110), (98, 112), (82, 138), w=11)
    p.line((116, 168), (150, 188), (142, 236), (160, 240), w=14)
    p.line((108, 168), (94, 206), (54, 208), (50, 196), w=14)


def explorer(p):
    p.ring(120, 160, 74, 74, w=9)
    for i in range(8):
        a = math.radians(i * 45)
        r = 60 if i % 2 else 54
        p.line((120 + r * math.cos(a), 160 + r * math.sin(a)), (120 + 66 * math.cos(a), 160 + 66 * math.sin(a)), w=5)
    p.poly((156, 110), (134, 170), (106, 150))
    p.poly((84, 210), (134, 170), (106, 150))
    p.line((131, 166), (109, 153), w=3, cut=True)
    p.dot(120, 160, 5, cut=True)
    p.box(110, 62, 130, 82, 3)
    p.ring(120, 58, 11, 9, w=5)


def aviator(p):
    p.box(44, 118, 196, 130, 5)
    p.box(56, 178, 184, 189, 5)
    for x in (66, 92, 148, 174):
        p.line((x, 128), (x, 180), w=4)
    p.line((66, 128), (92, 180), w=2)
    p.line((92, 128), (66, 180), w=2)
    p.line((148, 128), (174, 180), w=2)
    p.line((174, 128), (148, 180), w=2)
    p.dot(120, 156, 25)
    p.dot(120, 156, 7, cut=True)
    p.line((108, 98), (132, 214), w=7)
    p.line((108, 178), (92, 216), w=5)
    p.line((132, 178), (148, 216), w=5)
    p.dot(90, 222, 13)
    p.dot(150, 222, 13)


def astronaut(p):
    p.box(74, 174, 166, 250, 22)
    p.line((78, 192), (56, 240), w=20)
    p.line((162, 192), (184, 240), w=20)
    p.dot(120, 124, 56, cut=True)
    p.dot(120, 124, 51)
    p.box(86, 102, 154, 146, 21, cut=True)
    p.box(92, 108, 148, 140, 15)
    p.line((100, 120), (112, 114), w=5, cut=True)
    p.box(100, 200, 140, 224, 4, cut=True)
    p.box(105, 205, 119, 219, 2)
    p.box(123, 205, 135, 210, 1)
    p.box(123, 214, 135, 219, 1)


FIELDS = (physicist, chemist, biologist, mathematician, physician, engineer, novelist, poet, painter, sculptor,
          composer, playwright, filmmaker, filmstar, singer, athlete, explorer, aviator, astronaut)


def bare_card() -> Image.Image:
    cards = [np.asarray(Image.open(ICONS / f"trait_combined_arms_{c}.dds").convert("RGBA")) for c in CARDS]
    card = np.max(np.stack(cards), axis=0).astype(np.float32)
    # Smooth rows either side, so the fill carries no streaks.
    x0, x1, y0, y1 = 40, 200, 122, 206
    kernel = np.ones(15) / 15
    rows = [np.stack([np.convolve(np.pad(card[y - 3:y + 4, x0:x1, c].mean(0), 7, "edge"), kernel, "valid")
                      for c in range(3)], -1) for y in (y0, y1)]
    t = np.linspace(0, 1, y1 - y0)[:, None, None]
    card[y0:y1, x0:x1, :3] = rows[0] * (1 - t) + rows[1] * t
    return Image.fromarray(card.round().astype(np.uint8), "RGBA")


def draw(field, card: Image.Image) -> Image.Image:
    pen = Pen()
    field(pen)
    mask = pen.mask.resize((W, H), Image.LANCZOS)
    out = card.copy()
    # A light edge below, as if pressed into the card.
    edge = Image.new("L", (W, H), 0)
    edge.paste(mask, (1, 2))
    edge = edge.filter(ImageFilter.GaussianBlur(1)).point(lambda v: v // 2)
    alpha = card.getchannel("A")
    out.paste((255, 250, 225, 255), (0, 0), edge)
    out.paste((*INK, 255), (0, 0), mask)
    out.putalpha(alpha)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sheet", type=Path, help="write a contact sheet here and no icons")
    args = ap.parse_args()
    card = bare_card()
    cards = {f.__name__: draw(f, card) for f in FIELDS}
    if args.sheet:
        sheet = Image.new("RGB", (7 * 250, 3 * 330), (40, 40, 40))
        for i, im in enumerate(cards.values()):
            sheet.paste(im, (250 * (i % 7) + 5, 330 * (i // 7) + 5), im)
        sheet.save(args.sheet)
        return
    for name, im in cards.items():
        write_dds(im, ICONS / f"te_lum_trait_{name}.dds")
    print(f"wrote {len(cards)} icons")


if __name__ == "__main__":
    main()
