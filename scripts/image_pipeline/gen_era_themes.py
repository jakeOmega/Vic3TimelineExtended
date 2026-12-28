"""gen_era_themes.py - draw the images of the mod's era themes (Theme menu).

    .venv/bin/python scripts/image_pipeline/gen_era_themes.py            # everything
    .venv/bin/python scripts/image_pipeline/gen_era_themes.py --only skin

Each theme is one Palette; every image is drawn from it with plain geometry, so
a color change or a new era is a palette edit and a re-run. Nothing is copied
from the game's files. The land mask is read from the mod's or the game's
map only for the paper map (see --land-mask).

A skin image stands in for the vanilla file of the same path under
gfx/interface, and the .gui code slices it by fixed borders and frame sizes. So
every sliced image keeps vanilla's size, frame layout and edges. The
design rules (contrast, blend modes, what may change) are in
docs/systems/mod_systems/era_themes.md; test_era_themes.py measures them.
"""

from __future__ import annotations

import argparse
import io
import math
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from icon_dds import mip_sizes, write_dds  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
RGB = tuple[int, int, int]
NEUTRAL: RGB = (128, 128, 128)  # no effect under the overlay blend mode
WHITE: RGB = (255, 255, 255)
BLACK: RGB = (0, 0, 0)
MARK: RGB = (238, 240, 232)      # numerals and symbols, the cream the game writes in
SPEED_FONT = "InterDisplay-Bold.otf"


@dataclass(frozen=True)
class Palette:
    name: str
    panel: RGB          # the body of every panel
    popup: RGB
    bar: RGB            # top bar, side bar
    header: RGB
    well: RGB           # behind a HUD icon
    inset: RGB          # fields and dark areas
    row: RGB            # solid list rows, expand and sort buttons
    line: RGB           # frames and dividers
    line_soft: RGB
    accent: RGB         # the selected tab, the marker of a main button
    button: tuple[RGB, RGB]        # normal, pressed
    action: tuple[RGB, RGB]
    map_button: tuple[RGB, RGB]
    danger: tuple[RGB, RGB]
    disabled: RGB
    run: tuple[RGB, RGB, RGB]      # speed control while time runs: off, filled, current
    hold: tuple[RGB, RGB, RGB]     # the same while the game is paused
    action_frame: RGB
    hover: RGB          # color-dodged over a button; black would be no change
    unread: RGB         # the ring of an alert button with something new
    sea: RGB
    shallow: RGB
    coast: RGB          # also every lake: the game paints country colors on land alone
    graticule: RGB
    sea_text: RGB
    desk: RGB
    desk_edge: RGB
    grain: float = 0.0      # streaks along the desk, in color steps
    corner: float = 1.0     # times every corner radius; the slices' borders allow about 1.6
    cut: bool = False       # corners cut at 45 degrees instead of rounded
    sea_font: str = "InterDisplay-Medium.otf"


MODERN = Palette(
    name="te_modern",
    panel=(35, 42, 51), popup=(31, 38, 47), bar=(32, 39, 48), header=(37, 50, 66),
    well=(56, 69, 85), inset=(20, 25, 31), row=(45, 55, 67),
    line=(92, 108, 128), line_soft=(66, 79, 95), accent=(104, 160, 214),
    button=((44, 55, 69), (46, 72, 101)),
    action=((32, 66, 54), (42, 84, 69)),
    map_button=((32, 56, 86), (40, 72, 110)),
    danger=((76, 37, 41), (98, 46, 51)),
    disabled=(43, 47, 52),
    run=((32, 43, 42), (40, 86, 68), (62, 130, 102)),
    hold=((44, 37, 41), (92, 48, 54), (146, 72, 78)),
    action_frame=(164, 184, 206), hover=(104, 112, 124), unread=(176, 128, 74),
    sea=(58, 79, 99), shallow=(77, 102, 124), coast=(50, 69, 88),
    graticule=(68, 90, 111), sea_text=(118, 142, 164),
    desk=(40, 44, 50), desk_edge=(84, 94, 106),
)
# Enamel, brass and teak; the sea of a printed school atlas.
MIDCENTURY = Palette(
    name="te_midcentury",
    panel=(40, 48, 44), popup=(36, 43, 40), bar=(33, 48, 45), header=(54, 36, 30),
    well=(58, 72, 67), inset=(24, 29, 27), row=(52, 62, 57),
    line=(150, 128, 84), line_soft=(94, 88, 68), accent=(216, 158, 62),
    button=((50, 59, 54), (108, 67, 45)),
    action=((34, 74, 60), (42, 87, 71)),
    map_button=((36, 64, 82), (44, 80, 101)),
    danger=((88, 38, 34), (111, 48, 42)),
    disabled=(50, 53, 50),
    run=((40, 50, 44), (50, 88, 62), (74, 130, 86)),
    hold=((52, 44, 42), (100, 52, 44), (152, 78, 62)),
    action_frame=(206, 182, 128), hover=(112, 108, 92), unread=(196, 146, 66),
    sea=(122, 152, 158), shallow=(147, 173, 174), coast=(100, 127, 134),
    graticule=(111, 140, 146), sea_text=(80, 108, 118),
    desk=(96, 64, 42), desk_edge=(128, 96, 62), grain=7.0, corner=1.6,
)
# Dark glass with cut corners. The cyan is kept to lines and markers.
FUTURE = Palette(
    name="te_future",
    panel=(21, 34, 42), popup=(18, 30, 38), bar=(18, 31, 39), header=(22, 50, 60),
    well=(30, 58, 70), inset=(14, 22, 28), row=(28, 46, 56),
    line=(62, 124, 136), line_soft=(42, 80, 91), accent=(88, 200, 208),
    button=((27, 50, 61), (28, 82, 96)),
    action=((22, 70, 62), (28, 87, 78)),
    map_button=((32, 54, 94), (42, 72, 120)),
    danger=((78, 34, 46), (102, 44, 58)),
    disabled=(38, 44, 49),
    run=((22, 41, 43), (26, 84, 80), (38, 130, 121)),
    hold=((42, 34, 41), (92, 44, 57), (150, 70, 84)),
    action_frame=(150, 200, 206), hover=(92, 116, 120), unread=(196, 150, 80),
    sea=(43, 70, 87), shallow=(56, 95, 110), coast=(78, 140, 150),
    graticule=(52, 82, 99), sea_text=(104, 150, 162),
    desk=(16, 21, 26), desk_edge=(62, 124, 136), cut=True,
)
THEMES = (MIDCENTURY, MODERN, FUTURE)


# --------------------------------------------------------------------------- drawing

class Canvas:
    """An RGBA image in premultiplied floats, painted by coverage masks."""

    corner, cut = 1.0, False    # the theme being drawn; skin_images sets them

    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.px = np.zeros((h, w, 4), np.float32)
        self.y, self.x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5

    def paint(self, mask, color: RGB, alpha: int = 255) -> "Canvas":
        a = np.broadcast_to(mask, (self.h, self.w))[..., None] * (alpha / 255)
        src = np.concatenate([np.asarray(color, np.float32) / 255 * a, a], -1)
        self.px = src + self.px * (1 - a)
        return self

    def rrect(self, x0, y0, x1, y1, r):
        """Signed distance to a box with rounded or cut corners; r may be (top, bottom)."""
        top, bottom = r if isinstance(r, tuple) else (r, r)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rad = np.where(self.y < cy, top, bottom) * self.corner
        if self.cut:
            dx, dy = np.abs(self.x - cx) - (x1 - x0) / 2, np.abs(self.y - cy) - (y1 - y0) / 2
            return np.maximum(np.maximum(dx, dy), (dx + dy + rad) / math.sqrt(2))
        qx = np.abs(self.x - cx) - (x1 - x0) / 2 + rad
        qy = np.abs(self.y - cy) - (y1 - y0) / 2 + rad
        return (np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
                + np.minimum(np.maximum(qx, qy), 0) - rad)

    def circle(self, cx, cy, r):
        return np.hypot(self.x - cx, self.y - cy) - r

    def shape(self, draw) -> np.ndarray:
        """Coverage of whatever draw(ImageDraw, scale) paints, antialiased."""
        s = 4
        im = Image.new("L", (self.w * s, self.h * s))
        draw(ImageDraw.Draw(im), s)
        return np.asarray(im.resize((self.w, self.h), Image.BOX), np.float32) / 255

    def image(self) -> Image.Image:
        a = self.px[..., 3:4]
        rgb = np.where(a > 1e-4, self.px[..., :3] / np.maximum(a, 1e-4), 0)
        out = np.concatenate([rgb, a], -1)
        return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def fill(d):
    return np.clip(0.5 - d, 0, 1)


def stroke(d, width):
    """The band of `width` pixels just inside the edge."""
    return fill(d) - fill(d + width)


def shadow(d, size):
    return np.clip(1 - d / size, 0, 1) ** 2 * (1 - fill(d))


def flat(w, h, color, alpha=255):
    return Canvas(w, h).paint(1.0, color, alpha)


def plain(color):
    """A one-color overlay. Nothing slices it, so it needs no vanilla-sized file."""
    return flat(32, 32, color)


def polygon(points):
    return lambda d, s: d.polygon([(x * s, y * s) for x, y in points], fill=255)


def polyline(points, width):
    return lambda d, s: d.line([(x * s, y * s) for x, y in points], fill=255,
                               width=round(width * s), joint="curve")


def box(w, h, rect, r, body=None, alpha=255, line=None, lw=2, sh=0, line_alpha=255, shade=90):
    """The shape most sliced backgrounds share: shadow, body, frame."""
    c = Canvas(w, h)
    d = c.rrect(*rect, r)
    if sh:
        c.paint(shadow(d, sh), BLACK, shade)
    if body:
        c.paint(fill(d), body, alpha)
    if line:
        c.paint(stroke(d, lw), line, line_alpha)
    return c


# --------------------------------------------------------------------------- skin

def backgrounds(p: Palette):
    yield "backgrounds/default_bg", flat(200, 200, p.panel)
    yield "backgrounds/illu_color", flat(80, 80, p.panel)
    c = Canvas(194, 188)
    c.paint(np.clip(1 - (c.x - 188) / 5, 0, 1), BLACK, 120)
    c.paint(c.x < 188, p.panel).paint((c.x > 184) & (c.x < 188), p.line)
    yield "backgrounds/default_bg_sidebar", c

    # Overlaid at 0.6 to 0.8 over every panel: vanilla puts a bright glow at the
    # top; this is a slight fall-off, so text keeps its contrast at any height.
    c = Canvas(800, 800)
    for i in range(24):
        v = 134 - i * 14 // 23
        c.paint((c.y >= i * 800 / 24) & (c.y < (i + 1) * 800 / 24), (v, v, v))
    yield "backgrounds/default_bg_shading", c
    yield "backgrounds/header_bg_shading", plain(NEUTRAL)
    yield "backgrounds/top_header_bg_shading", plain(NEUTRAL)
    # Vanilla's wallpapers, cloth, velvet and wood: all overlaid, all left flat.
    for name in ("backgrounds/big_header_pattern", "backgrounds/fancy_pattern",
                 "backgrounds/fancy_pattern_2", "backgrounds/fullscreen_header_dec",
                 "backgrounds/top_header_dec", "buttons/default_button_texture",
                 "buttons/default_button_wood_border", "textures/cloth_texture",
                 "textures/velvet_texture"):
        yield name, plain(NEUTRAL)
    yield "backgrounds/bg_tiling_pattern", plain(WHITE)  # multiplied

    small = (4, 4, 466, 356)
    yield "backgrounds/bg_frame_small", box(470, 360, small, 12, line=p.line, sh=4)
    yield "backgrounds/bg_frame_small_mask", box(470, 360, (6, 6, 464, 354), 10, WHITE)
    yield "backgrounds/bg_frame_small_mask_top", box(470, 80, (6, 6, 464, 120), 10, WHITE)
    yield "backgrounds/popup_bg", box(1600, 600, (28, 13, 1572, 583), 12, p.popup, sh=18, shade=150)
    yield "backgrounds/popup_bg_frame", box(1600, 600, (26, 10, 1574, 585), 14, line=p.line, lw=3)
    yield "backgrounds/popup_bg_frame_mask", box(1600, 164, (30, 14, 1570, 240), 11, WHITE)
    yield "backgrounds/popup_bg_frame_frontend", box(650, 650, (16, 24, 634, 626), 14, line=p.line, lw=3, sh=14)
    c = Canvas(1600, 16)
    yield "backgrounds/popup_header_divider", c.paint(
        (c.y > 7) & (c.y < 9) & (c.x > 32) & (c.x < 1568), p.line)

    yield "backgrounds/entry_bg", box(200, 200, (0, 0, 200, 200), 8, WHITE, 10, p.line, 2, line_alpha=150)
    yield "backgrounds/entry_bg_fancy_dark", box(214, 214, (7, 7, 207, 207), 10, p.inset, 170, p.line, 3, sh=5)
    yield "backgrounds/entry_bg_simple", box(200, 200, (0, 0, 200, 200), 8, WHITE, 11, p.line_soft, 2, line_alpha=130)
    yield "backgrounds/entry_bg_simple_colored", box(200, 200, (0, 0, 200, 200), 8, WHITE, 31, p.line_soft, 2)
    yield "backgrounds/entry_bg_simple_solid", box(200, 200, (0, 0, 200, 200), 8, p.row, 235, p.line_soft, 2)
    yield "backgrounds/entry_bg_unit_dark", box(200, 200, (0, 0, 200, 200), 8, line=p.line, lw=4, line_alpha=150)
    # The journal in the outliner, message cards and the Theme menu's lists are "paper", cut at 10 px. The light
    # sheet stays vanilla's (its text is dark), and so does paper_card_bg, which the game tints for each tooltip.
    yield "backgrounds/paper_bg", box(600, 600, (3, 3, 597, 597), 4, p.panel, line=p.line_soft, lw=2, sh=3)
    yield "backgrounds/paper_bg_dark", box(600, 600, (3, 3, 597, 597), 4, p.popup, line=p.line_soft, lw=2, sh=3)
    yield "backgrounds/paper_texture", plain(NEUTRAL)
    yield "backgrounds/text_edit_bg", box(26, 26, (0, 0, 26, 26), 4, p.inset, 200, p.line, 2)
    yield "backgrounds/simple_frame", box(100, 100, (1, 1, 99, 99), 8, line=p.line, lw=2)
    yield "backgrounds/rounded_bg", box(58, 58, (6, 6, 52, 52), 14, p.panel, line=p.line_soft, lw=2, sh=4)
    yield "backgrounds/dropdown_bg", box(58, 44, (7, 1, 51, 38), (0, 14), p.inset, line=p.line_soft, lw=2, sh=4)

    c = Canvas(300, 140)
    c.paint((c.y > 4) & (c.y < 6), p.line).paint((c.y > 134) & (c.y < 136), p.line)
    yield "backgrounds/header_borders", c
    c = Canvas(60, 60)
    yield "backgrounds/header_color", c.paint((c.y > 4) & (c.y < 56), p.header)
    yield "backgrounds/header_bg_dec", Canvas(80, 30)  # a leaf beside the heading
    c = Canvas(428, 6)
    ends = np.clip(np.minimum(c.x, 428 - c.x) / 24, 0, 1)
    yield "backgrounds/divider_gold", c.paint(((c.y > 2) & (c.y < 4)) * ends, p.line)
    c = Canvas(146, 28)
    yield "backgrounds/divider_gold_center", c.paint(
        (abs(c.y - 14) < 1) & (abs(c.x - 73) < 68), p.line)
    c = Canvas(50, 300)
    yield "backgrounds/side_frame", c.paint((abs(c.x - 8) < 1) | (abs(c.x - 42) < 1), p.line)
    c = Canvas(120, 60)
    yield "backgrounds/sidepanel_filler", c.paint(np.clip((119 - c.x) / 6, 0, 1), p.inset)
    c = Canvas(2496, 184)
    yield "backgrounds/fullscreen_header_behind", c.paint(
        np.clip((np.minimum(c.x, 2496 - c.x) - 3) / 38, 0, 1), p.panel)

    # Window title: a plain box, with the two round button seats where the game
    # puts the back and close buttons.
    c = Canvas(1140, 212)
    c.paint(stroke(c.rrect(12, 7, 1128, 260, 16), 2), p.line).paint(abs(c.y - 208) < 1, p.line)
    for x in (74, 1066):
        seat = c.circle(x, 115, 47)
        c.paint(fill(seat), p.inset).paint(stroke(seat, 3), p.line)
    c.px *= ((c.y < 210) & (c.x > 11) & (c.x < 1129))[..., None]
    yield "backgrounds/top_header_frame", c
    yield "backgrounds/top_header_frame_mask", box(1140, 212, (13, 9, 1127, 210), (14, 0), WHITE)

    title = [(330, 179), (420, 41), (2076, 41), (2166, 179)]
    c = Canvas(2496, 184)
    yield "backgrounds/fullscreen_header_title_mask", c.paint(c.shape(polygon(title)), WHITE)
    c = Canvas(1248, 184)
    yield "backgrounds/fullscreen_header_title_mask_half", c.paint(c.shape(polygon(title)), WHITE)
    c = Canvas(2556, 184)
    c.paint(c.shape(polyline([(x + 30, y) for x, y in title], 3)), p.line)
    c.paint(abs(c.y - 179) < 1.5, p.line)
    for x in (169, 2387):
        seat = c.circle(x, 125, 47)
        c.paint(fill(seat), p.inset).paint(stroke(seat, 3), p.line)
    yield "backgrounds/fullscreen_header_frame", c

    c = Canvas(106, 106)
    d = c.circle(53, 53, 47)
    yield "backgrounds/round_button_bg", c.paint(shadow(d, 6), BLACK, 110).paint(fill(d), p.inset).paint(stroke(d, 3), p.line)
    c = Canvas(286, 286)
    d = c.circle(143, 143, 117)
    yield "backgrounds/round_frame_dec", c.paint(shadow(d, 10), BLACK, 110).paint(fill(d), p.inset).paint(stroke(d, 4), p.line)

    c = Canvas(1166, 985)
    d = c.rrect(38, 2, 1144, 966, 6)
    yield "character_panel/char_bg_frame", c.paint(shadow(d, 8), BLACK, 90).paint(stroke(d, 3), p.line)
    yield "dividers/divider_clean", flat(154, 4, p.line_soft)
    yield "dividers/divider_clean_vertical", flat(4, 154, p.line_soft)
    c = Canvas(70, 12)
    yield "dividers/divider_decoration", c.paint((abs(c.y - 6) < 1), p.line)


def button_faces(p: Palette, pair, margin: int):
    """Three 38 px frames side by side: normal, pressed or selected, disabled."""
    c = Canvas(114, 38)
    for i, color in enumerate((*pair, p.disabled)):
        x = 38 * i
        d = c.rrect(x + margin, margin, x + 38 - margin, 38 - margin, 5)
        here = (c.x > x) & (c.x < x + 38)
        c.paint(shadow(d, 3) * here, BLACK, 130).paint(fill(d), color)
        edge = p.line_soft if i == 2 else tuple(min(255, v + (34, 52)[i]) for v in color)
        c.paint(stroke(d, 1.5), edge)
    return c


def round_button(size, r, color, edge):
    c = Canvas(size, size)
    d = c.circle(size / 2, size / 2, r)
    return c.paint(shadow(d, 6), BLACK, 130).paint(fill(d), color).paint(stroke(d, 3), edge)


def buttons(p: Palette):
    lighter = {k: tuple(min(255, v + 40) for v in pair[0]) for k, pair in
               dict(n=p.button, a=p.action, m=p.map_button).items()}
    yield "buttons/default_button_bg", button_faces(p, p.button, 4)
    yield "buttons/default_button_bg_action", button_faces(p, p.action, 3)
    yield "buttons/default_button_bg_map_interaction", button_faces(p, p.map_button, 4)
    yield "buttons/red_button_bg", button_faces(p, p.danger, 4)
    # Drawn over the face: the face has its own edge, so no carved bevel.
    for name in ("default_button_bevel", "default_button_bevel_action",
                 "default_button_bevel_map_interaction", "red_button_bevel"):
        yield f"buttons/{name}", Canvas(160, 80)  # borders of 75 and 35

    yield "buttons/default_button_frame", box(220, 100, (2, 2, 218, 98), 7, line=p.action_frame, lw=2)
    yield "buttons/default_button_frame_map_interaction", box(220, 100, (2, 2, 218, 98), 7, line=p.action_frame, lw=2)
    for name, bar in (("big", 7), ("small", 5)):  # a main button: bars at both ends
        c = Canvas(220, 100)
        c.paint(fill(c.rrect(4, 14, 4 + bar, 86, 2)), p.accent)
        c.paint(fill(c.rrect(216 - bar, 14, 216, 86, 2)), p.accent)
        yield f"buttons/default_button_frame_fancy_{name}", c

    yield "buttons/default_button_mouseover", plain(p.hover)      # color dodge
    yield "buttons/default_button_frame_mouse_enter", plain((190, 190, 190))
    yield "buttons/round_button_frame_mouse_enter", plain((190, 190, 190))
    yield "buttons/round_button_wood_mouse_enter", plain((172, 176, 182))
    for name in ("expand_button_bg", "expand_button_bg_dropdown", "sort_button"):
        yield f"buttons/{name}", box(400, 100, (4, 4, 396, 96), 7, p.row, line=p.line_soft, lw=2, sh=4)

    for size, name in ((160, "big"), (116, "small")):
        half = size / 2
        yield f"buttons/round_button_{name}_bg", round_button(size, half - 9, p.inset, p.inset)
        yield f"buttons/round_button_{name}_wood", round_button(size, half - 7, p.button[0], lighter["n"])
        yield f"buttons/round_button_{name}_wood_action", round_button(size, half - 13, p.action[0], lighter["a"])
        yield f"buttons/round_button_{name}_wood_map_interaction", round_button(
            size, half - 13, p.map_button[0], lighter["m"])
        c = Canvas(size, size)
        yield f"buttons/round_button_{name}_frame", c.paint(
            stroke(c.circle(half, half, half - 6), 4), p.action_frame)
    # The selected ring keeps vanilla's cream: the mod's panels use the same cue.
    c = flat(160, 160, NEUTRAL)
    yield "buttons/round_button_selected", c.paint(
        fill(c.circle(80, 80, 76)) * np.clip((np.hypot(c.x - 80, c.y - 80) - 44) / 12, 0, 1), (255, 250, 212))
    c = flat(160, 160, NEUTRAL)
    yield "buttons/round_button_selected_icon", c.paint(
        np.clip(1 - np.hypot(c.x - 80, c.y - 80) / 76, 0, 1), (235, 235, 205))

    c = Canvas(144, 144)
    yield "current_situations/current_situation_button", c.paint(fill(c.circle(72, 71, 58)), p.well)
    c = Canvas(144, 144)    # something new: the same disc inside a warm ring
    d = c.circle(72, 71, 58)
    yield "current_situations/current_situation_button_unread", c.paint(
        fill(d), p.well).paint(stroke(d, 6), p.unread)
    c = Canvas(144, 144)
    yield "current_situations/current_situation_button_frame", c.paint(
        stroke(c.circle(72, 71, 62), 4), p.line)


def tab(c: Canvas, x, w, h, state, p: Palette, base):
    """One tab of a horizontal bar; the selected one opens onto its page."""
    here = (c.x > x) & (c.x < x + w)
    d = c.rrect(x + 1, 1 if state == "selected" else 5, x + w - 1, h + 20, 6)
    if state == "selected":
        c.paint(fill(d) * here, WHITE, 26).paint(stroke(d, 1.5) * here, p.line)
        c.paint(fill(d) * here * (c.y < 5), p.accent)
    else:
        body, alpha = {"normal": (p.inset, 120), "hover": (p.accent, 60), "pressed": (p.inset, 190)}[state]
        c.paint(fill(d) * here * (c.y < base), body, alpha)
        c.paint(stroke(d, 1.5) * here * (c.y < base), p.line_soft)
        c.paint(here * (abs(c.y - base) < 1), p.line)


def tabs(p: Palette):
    c = Canvas(240, 44)
    for i, state in enumerate(("normal", "hover", "pressed")):
        tab(c, 80 * i, 80, 44, state, p, 41)
    yield "tabs/tab_button_1", c
    c = Canvas(80, 44)
    tab(c, 0, 80, 44, "selected", p, 41)
    yield "tabs/tab_button_1_selected", c
    c = Canvas(320, 44)
    for i, state in enumerate(("selected", "normal", "hover", "pressed")):
        tab(c, 80 * i, 80, 44, state, p, 41)
    yield "tabs/tab_button_frontend", c
    for name, state in (("not_selected", "normal"), ("selected", "selected")):
        c = Canvas(162, 74)
        tab(c, 0, 162, 74, state, p, 70)
        yield f"tabs/tab_button_outliner_{name}", c
    c = Canvas(4, 44)
    yield "tabs/tab_divider", c.paint(abs(c.y - 41) < 1, p.line)
    c = Canvas(808, 48)
    looks = ((p.inset, 100), (p.accent, 60), (p.inset, 170), (p.button[1], 235))
    for i, (color, alpha) in enumerate(looks):
        x = 202 * i
        d = c.rrect(x + 3, 0, x + 199, 48, 5)
        c.paint(fill(d), color, alpha).paint(stroke(d, 1.5), p.accent if i == 3 else p.line_soft)
        if i == 3:
            c.paint(fill(d) * (c.x < x + 8), p.accent)
    yield "tabs/tab_button_vertical", c


LAUNCHER_STRIP = "main_hud/te_systems_window_strip"


def side_strip(p: Palette, h, segments, wells, shadow_from=None):
    """Part of the left bar. segments: (y0, y1, width, top radius, bottom radius).

    shadow_from: above it no shadow, for a piece laid over one that casts its own there.
    """
    c = Canvas(100, h)
    parts = [c.rrect(-20, y0, w, y1, (rt, rb)) for y0, y1, w, rt, rb in segments]
    d = np.minimum.reduce(parts)
    fade = 1 if shadow_from is None else np.clip((c.y - shadow_from) / 16, 0, 1)
    c.paint(shadow(d, 7) * fade, BLACK, 110).paint(fill(d), p.bar).paint(stroke(d, 2) * (c.x > 1), p.line)
    for y0, y1, w in wells:
        well = c.rrect(5, y0 + 4, w - 6, y1 - 4, 9)
        c.paint(fill(well), p.well).paint(stroke(well, 1.5), p.line_soft)
    return c


def hud(p: Palette):
    big, small = 90, 72
    off = 30  # a segment continues past the image where the next piece joins on
    yield "main_hud/sidebar_skin_bg_1", side_strip(
        p, 344, [(26, 344 + off, big, 12, 0)], [(46 + 100 * i, 142 + 100 * i, big) for i in range(3)])
    yield "main_hud/sidebar_skin_bg_2", side_strip(p, 100, [(-off, 100 + off, big, 0, 0)], [(2, 98, big)])
    yield "main_hud/sidebar_skin_bg_3", side_strip(
        p, 460, [(-off, 108, big, 0, 10), (90, 460 + off, small, 0, 0)],
        [(2, 98, big)] + [(140 + 80 * i, 220 + 80 * i, small) for i in range(4)])
    yield "main_hud/sidebar_skin_bg_4", side_strip(p, 80, [(-off, 80 + off, small, 0, 0)], [(0, 80, small)])
    # Runs on past Map List (well at 120 to 200), under the top of the mod's own button.
    yield "main_hud/sidebar_skin_bg_5", side_strip(
        p, 256, [(-off, 248, small, 0, 12)], [(0, 80, small), (120, 200, small)])
    # The mod's own piece, behind the Timeline Extended button: it starts at 200 of the
    # one above, covers its rounded end and is transparent in every other skin.
    yield LAUNCHER_STRIP, side_strip(p, 108, [(-off, 92, small, 0, 12)], [(0, 80, small)], shadow_from=34)

    c = Canvas(920, 160)
    d = np.minimum(c.rrect(146, 10, 774, 220, 16), c.rrect(52, 58, 868, 220, 16))
    c.paint(shadow(d, 9), BLACK, 110).paint(fill(d), p.bar).paint(stroke(d, 2), p.line)
    for x, y, r in [(108, 111, 46), (812, 111, 46)] + [(x, 90, 75) for x in (230, 384, 536, 690)]:
        seat = c.circle(x, y, r)
        c.paint(fill(seat), p.inset if r < 60 else p.well).paint(stroke(seat, 2), p.line_soft)
    yield "main_hud/lens_toolbar_bg", c

    # Speed control: play sector on the left, five speeds round the hub.
    c = Canvas(328, 144)
    cx, cy, base = 203.5, 115.0, 134.5
    dome = np.maximum(c.circle(cx, cy, 109.5), c.y - base)
    sector = [(12, 133), (15, 95), (22, 62), (32, 34), (39, 22), (96, 56), (86, 90), (83, 133)]
    c.paint(c.shape(polygon(sector)), p.inset).paint(c.shape(polyline(sector + sector[:2], 2.5)), p.line)
    c.paint(fill(dome), p.inset).paint(stroke(dome, 2.5), p.line)
    for angle in (28, 67, 113, 152):
        v = (math.cos(math.radians(angle)), -math.sin(math.radians(angle)))
        c.paint(c.shape(polyline([(cx + v[0] * k, cy + v[1] * k) for k in (58, 108)], 2.5)), p.line)
    ring = np.maximum(c.circle(cx, cy, 59.5), c.y - base)
    c.paint(fill(ring), p.bar).paint(stroke(ring, 2.5), p.line)
    hub = c.circle(cx, cy, 38)
    c.paint(fill(np.maximum(hub, c.y - 142)), p.inset).paint(stroke(hub, 2) * (c.y < 142), p.line_soft)
    yield "main_hud/speedometer_bg", c
    yield "main_hud/speedometer_bg_behind", box(328, 144, (39, 21, 163, 77), 4, p.bar, sh=5)

    edge = [(404, 0), (404, 86), (360, 148)]
    c = Canvas(416, 160)
    for grow, alpha in ((6, 26), (4, 34), (2, 44)):
        c.paint(c.shape(polygon([(0, 0), (404 + grow, 0), (404 + grow, 88), (361 + grow, 148 + grow), (0, 148 + grow)])),
                BLACK, alpha)
    yield "main_hud/topbar_bg", c.paint(c.shape(polygon([(0, 0), *edge, (0, 148)])), p.bar)
    for name in ("topbar_side_dec", "topbar_side_dec_simple"):
        c = Canvas(416, 160)
        yield f"main_hud/{name}", c.paint(c.shape(polyline([*edge, (-5, 148)], 3)), p.line)


def sector(cx, cy, r0, r1, a0, a1, gap, base):
    """A piece of a ring from angle a0 to a1 (degrees), cut `gap` pixels short at both ends
    and level at `base`."""
    def arc(r, start, stop):
        trim = math.degrees(math.asin(gap / r))
        steps = np.radians(np.linspace(start + trim, stop - trim, 24))
        return [(cx + r * math.cos(t), min(cy - r * math.sin(t), base)) for t in steps]
    return arc(r1, a0, a1) + arc(r0, a0, a1)[::-1]


def many(draws):
    def draw(d, s):
        for one in draws:
            one(d, s)
    return draw


def numeral(text, x, y, size):
    return lambda d, s: d.text((x * s, y * s), text, fill=255, anchor="mm",
                               font=ImageFont.truetype(str(find_font(SPEED_FONT)), size * s))


def speed_control(p: Palette):
    """The moving parts of the speed control. A sheet of 5 speeds; top row running, bottom paused."""
    w, h, cx, cy, r0, r1 = 220, 128, 110.5, 111, 62, 105
    edges = (200, 153, 113, 67, 27, -20)    # left to right; the ends are cut level
    c = Canvas(5 * w, 2 * h)
    parts = {}
    for row in range(2):
        for speed in range(5):
            for i in range(5):
                state = 2 if i == speed else int(i < speed)
                ox, oy = speed * w, row * h
                a1, a0 = edges[i], edges[i + 1]
                piece = polygon(sector(ox + cx, oy + cy, r0, r1, a0, a1, 3, oy + 123.5))
                mid = math.radians((min(a1, 180) + max(a0, 0)) / 2)
                at = (ox + cx + 84 * math.cos(mid), oy + cy - 84 * math.sin(mid))
                shapes, marks = parts.setdefault((row, state), ([], []))
                shapes.append(piece)
                marks.append(numeral(str(i + 1), *at, 24))
    for (row, state), (shapes, marks) in parts.items():
        c.paint(c.shape(many(shapes)), (p.run, p.hold)[row][state])
        c.paint(c.shape(many(marks)), MARK if state else p.action_frame, 255 if state else 170)
    yield "main_hud/speedometer_current_speed", c

    c = Canvas(800, 200)
    hands = []
    for row in range(2):
        for i, angle in enumerate((176, 134, 90, 46, 4)):
            x, y, t = i * 160 + 80, row * 100 + 83, math.radians(angle)
            along, across = (math.cos(t), -math.sin(t)), (math.sin(t), math.cos(t))
            hands.append(polygon([(x + along[0] * a + across[0] * b, y + along[1] * a + across[1] * b)
                                  for a, b in ((0, 3.2), (58, 1.6), (70, 0), (58, -1.6), (0, -3.2))]))
            hands.append(lambda d, s, x=x, y=y: d.ellipse([(x - 6) * s, (y - 6) * s, (x + 6) * s, (y + 6) * s], fill=255))
    yield "main_hud/speedometer_pointer", c.paint(c.shape(many(hands)), MARK)

    # Metal the game cuts the lever and the cogwheel out of.
    yield "main_hud/play_pause_lever_texture", flat(120, 90, p.action_frame)
    yield "main_hud/speedometer_cogwheel_texture", flat(60, 60, p.line)

    c = Canvas(210, 54)     # normal, hovered, pressed
    for x, color in ((0, p.run[1]), (70, p.run[2]), (140, p.run[0])):
        c.paint(c.shape(polygon([(x + 5, 2), (x + 64.5, 18.5), (x + 64, 53.5), (x + 2, 53.5), (x + 2.5, 26)])), color)
        c.paint(c.shape(polygon([(x + 21, 17), (x + 46, 31), (x + 21, 45)])), MARK)
    yield "main_hud/play_button", c
    c = Canvas(74, 66)
    c.paint(c.shape(polygon([(21.5, 0), (71.5, 31), (60, 65), (3, 47.5), (9, 24)])), p.hold[1])
    yield "main_hud/pause_icon", c.paint(c.shape(many([polygon([(x, 20), (x + 8, 20), (x + 8, 47), (x, 47)])
                                                      for x in (21, 35)])), MARK)


def paused(p: Palette):
    """What the screen shows only while the game is paused: an edge, and a badge over the map."""
    c = Canvas(1232, 832)   # sliced at 600 and 400, so the middle needs no more
    edge = c.rrect(0, 0, 1232, 832, 0)
    yield "main_hud/ui_paus_frame", c.paint(np.clip(1 + edge / 26, 0, 1) ** 2, BLACK, 90).paint(
        stroke(edge, 12), p.bar).paint(stroke(edge + 9, 3), p.action_frame)
    yield "main_hud/paused_bg_text", box(264, 84, (13, 13, 251, 70), 28, p.bar, line=p.line, sh=10)
    c = Canvas(153, 153)
    d = c.circle(76, 78, 54)
    c.paint(shadow(d, 10), BLACK, 90).paint(fill(d), p.bar).paint(stroke(d, 3), p.action_frame)
    yield "main_hud/paused_symbol", c.paint(c.shape(many([polygon([(x, 57), (x + 15, 57), (x + 15, 99), (x, 99)])
                                                         for x in (56, 81)])), MARK)


def tooltips(p: Palette):
    k = 1 / p.corner    # sliced 8 and 6 px from the edge: no room for a wider corner
    yield "tooltip/tooltip_bg", box(200, 200, (6, 6, 194, 194), 5 * k, p.popup)
    yield "tooltip/tooltip_frame", box(200, 200, (4, 4, 196, 196), 6 * k, line=p.line, sh=4)
    yield "tooltip/tooltip_locked", box(180, 180, (0, 0, 180, 180), 6 * k, line=p.accent, lw=5)
    c = Canvas(114, 114)
    yield "tooltip/tooltip_icon_frame", c.paint(stroke(c.circle(57, 57, 50), 3), p.line)


def skin_images(p: Palette):
    Canvas.corner, Canvas.cut = p.corner, p.cut
    for part in (backgrounds, buttons, tabs, hud, speed_control, paused, tooltips):
        yield from part(p)


# --------------------------------------------------------------------------- paper map

def write_dxt(im: Image.Image, path: Path, pixel_format: str = "DXT1") -> None:
    """Block-compressed with a full mip chain; Pillow writes only the top level."""
    im = im.convert("RGBA")
    data = b""
    sizes = mip_sizes(*im.size)
    level = im
    head = None
    for size in sizes:
        if size != level.size:
            level = level.resize(size, Image.BOX)
        padded = level
        if size[0] % 4 or size[1] % 4:  # small mips still fill whole blocks
            padded = level.resize(((size[0] + 3) // 4 * 4, (size[1] + 3) // 4 * 4), Image.NEAREST)
        buf = io.BytesIO()
        padded.save(buf, "DDS", pixel_format=pixel_format)
        raw = buf.getvalue()
        head = head or bytearray(raw[:128])
        data += raw[128:]
    block = 8 if pixel_format == "DXT1" else 16
    linear = (im.width + 3) // 4 * ((im.height + 3) // 4) * block
    struct.pack_into("<I", head, 8, 0x1 | 0x2 | 0x4 | 0x1000 | 0x20000 | 0x80000)
    struct.pack_into("<I", head, 20, linear)
    struct.pack_into("<I", head, 28, len(sizes))
    struct.pack_into("<I", head, 108, 0x8 | 0x1000 | 0x400000)
    path.write_bytes(bytes(head) + data)


# (lines, x, y, size): the middle of the block, all as fractions of the map's
# width. Placed by eye on open water.
SEA_NAMES = (
    ("NORTH PACIFIC OCEAN", .08, .118, .0125), ("SOUTH PACIFIC OCEAN", .19, .31, .0125),
    ("NORTH ATLANTIC OCEAN", .425, .118, .0105), ("SOUTH ATLANTIC OCEAN", .468, .318, .0105),
    ("INDIAN OCEAN", .725, .30, .0125), ("SOUTHERN OCEAN", .62, .412, .0105),
)


def find_font(name: str) -> Path:
    for root in (Path("/usr/share/fonts"), Path.home() / ".fonts", Path("C:/Windows/Fonts")):
        for hit in root.rglob(name) if root.exists() else ():
            return hit
    raise SystemExit(f"{name} is not installed (Inter, SIL Open Font License)")


def paper_map(p: Palette, land_mask: Path) -> Image.Image:
    """The sea. Land is painted by the game: coloroverlay.fxh replaces it with a
    fixed near-white times the country's color, so no theme can muddy those."""
    w, h = 8192, 3616
    land = Image.open(land_mask).convert("RGBA").getchannel("R").resize((w, h), Image.BILINEAR)
    sea = Image.new("RGB", (w, h), p.sea)
    d = ImageDraw.Draw(sea)
    step = w / 24
    for i in range(24):
        x = round((i + 0.5) * step)
        d.line([(x, 0), (x, h)], fill=p.graticule, width=3)
    y = h * 0.58  # the equator, FLATMAP_EQUATOR_POSITION
    for i in range(-7, 6):
        d.line([(0, y + i * step), (w, y + i * step)], fill=p.graticule, width=3)
    for text, fx, fy, size in SEA_NAMES:
        font = ImageFont.truetype(str(find_font(p.sea_font)), round(size * w))
        words = text.split()
        for i, word in enumerate(words):
            spaced = [(c, font.getlength(c) + size * w * 0.32) for c in word]
            x = fx * w - sum(a for _, a in spaced) / 2
            y = (fy + (i - (len(words) - 1) / 2) * size * 1.6) * w
            for ch, advance in spaced:
                d.text((x, y), ch, font=font, fill=p.sea_text, anchor="lm")
                x += advance
    # Shallow water fades out from the coast; wide blurs are done small.
    quarter = land.resize((w // 4, h // 4), Image.BOX)
    near = quarter.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, v * 2))
    sea.paste(p.shallow, mask=near.resize((w, h), Image.BILINEAR).point(lambda v: v * 3 // 4))
    sea.paste(p.coast, mask=land)
    return sea


def write_map(p: Palette, land_mask: Path) -> list[Path]:
    out = REPO / "gfx/map/textures"
    models = REPO / "gfx/models/papermap"
    out.mkdir(parents=True, exist_ok=True)
    models.mkdir(parents=True, exist_ok=True)
    done = [out / f"flatmap_{p.name}.dds", out / f"flatmap_overlay_{p.name}.dds"]
    write_dxt(paper_map(p, land_mask), done[0])
    # Folds, lines, equator and relief stains, one per channel: none of them.
    write_dds(Image.new("RGBA", (64, 32), (0, 0, 0, 0)), done[1])
    for side in ("top", "bottom"):
        strip = Image.new("RGB", (8192, 128), p.sea)
        d = ImageDraw.Draw(strip)
        for i in range(24):
            x = round((i + 0.5) * 8192 / 24)
            d.line([(x, 0), (x, 128)], fill=p.graticule, width=3)
        done.append(models / f"papermap_extension_{side}_{p.name}.dds")
        write_dxt(strip, done[-1])
    # The desk: a plain dark top. The model's rim is the first 120 rows, and its
    # texture fades out at the far edge as vanilla's does.
    w, h = 2048, 1024
    y = np.arange(h, dtype=np.float32)[:, None]
    rng = np.random.default_rng(7)
    grain = rng.normal(0, 1.2, (h, w)).astype(np.float32)
    if p.grain:     # long wavering streaks: one noise line, read a little higher or lower along the desk
        rows = np.convolve(rng.normal(0, 1, h + 64), np.ones(3) / 3 ** .5, "same")
        wave = 9 * np.sin(np.arange(w) / w * 2 * math.pi) + 4 * np.sin(np.arange(w) / w * 6 * math.pi + 1)
        grain += p.grain * np.interp(np.arange(h)[:, None] + 32 + wave, np.arange(h + 64), rows).astype(np.float32)
    desk = np.clip(1 - np.clip((y - 700) / 324, 0, 1) ** 1.5 * 0.85, 0, 1)[..., None]
    rgb = (np.asarray(p.desk, np.float32) + grain[..., None]) * desk
    rgb[96:104] = p.desk_edge
    done.append(models / f"table_{p.name}_diffuse.dds")
    write_dxt(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB"), done[-1])
    return done


def write_launcher_strip() -> None:
    """The transparent image every skin but ours shows behind the Timeline Extended button."""
    write_dds(Image.new("RGBA", (100, 108)), REPO / f"gfx/interface/{LAUNCHER_STRIP}.dds")


def write_skin(p: Palette) -> list[Path]:
    done = []
    for name, canvas in skin_images(p):
        path = REPO / "gfx/skins" / p.name / f"{name}.dds"
        path.parent.mkdir(parents=True, exist_ok=True)
        write_dds(canvas.image(), path)
        done.append(path)
    return done


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--theme", choices=[p.name for p in THEMES], help="draw only this one")
    ap.add_argument("--only", choices=("skin", "map"))
    ap.add_argument("--land-mask", type=Path, help="the game's gfx/map/textures/land_mask.dds")
    args = ap.parse_args()
    if args.only != "map":
        write_launcher_strip()
    for p in THEMES:
        if args.theme not in (None, p.name):
            continue
        if args.only != "map":
            print(f"{p.name}: {len(write_skin(p))} skin images")
        if args.only != "skin":
            mask = args.land_mask
            if mask is None:
                from path_constants import base_game_path
                mask = Path(base_game_path) / "game/gfx/map/textures/land_mask.dds"
            print(f"{p.name}: {len(write_map(p, mask))} map images")


if __name__ == "__main__":
    main()
