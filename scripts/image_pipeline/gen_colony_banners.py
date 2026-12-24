#!/usr/bin/env python3
"""Cut each colony's banner from its founding event's picture.

    python3 scripts/image_pipeline/gen_colony_banners.py [key ...]
    python3 scripts/image_pipeline/gen_colony_banners.py --preview OUT.png [key ...]

The Colonies window heads a colony's page with a strip of the picture its
founding event shows (te_sr_colony_page in space_race_widget.gui; the owner,
2026-12-08: "we have an event image for the founding of each colony in the
space race. Can we insert a cutout from each as a banner image for each
colony?"). This writes gfx/interface/illustrations/space_race/colony_banner_<key>.dds,
one per world of gen_solar_sites.SITES, at the slot's own shape, 960 x 140, so
the game's centercrop has nothing to cut (as the Space Fleets banners are).

CUTOUTS gives each world its strip: the founding picture, the strip's left and
top edges and its width in that picture's pixels (1700 x 1200; the height
follows from the banner's shape), and whether to mirror the strip. The page
draws the world's icon and name over the strip's left end on a dark fade, so
each strip is chosen with what it shows right of about 40%; a mirror moves a
subject from the left, where the event window shows it, to the right. Worlds
that share a picture take different strips of it. test_colony_banners.py
checks that each strip's picture is still its world's founding event's.

--preview draws every banner as the page shows it (the fade, an icon's square,
the name) to one PNG to choose strips by; no DDS is written. Without it the
strips are converted to BC7 with mips, as the fleet banners are (texconv.exe,
found or downloaded as convert_event_image.py does). Pillow with BC7 reads the
pictures: system python3 has it, the project .venv does not.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PICTURES = REPO / "gfx" / "event_pictures"
OUT_DIR = REPO / "gfx" / "interface" / "illustrations" / "space_race"
WIDTH, HEIGHT = 960, 140          # the page's banner, te_sr_colony_banner
SOURCE_SIZE = (1700, 1200)        # every event picture's
# What te_sr_colony_page lays over the strip, for --preview: a black fade
# (vanilla's dark_area under the fade_horizontal_right mask) over the left
# FADE_WIDTH, at FADE_ALPHA where it is darkest, and the icon and name.
FADE_WIDTH = 560
FADE_ALPHA = 0.8


@dataclass(frozen=True)
class Cutout:
    picture: str      # stem under gfx/event_pictures: the founding event's event_image
    left: int         # the strip's left edge in the picture, in its pixels
    top: int          # its top edge
    width: int        # its width; its height is width * HEIGHT / WIDTH
    mirror: bool = False

    @property
    def height(self) -> int:
        return round(self.width * HEIGHT / WIDTH)

    @property
    def box(self) -> tuple[int, int, int, int]:
        return (self.left, self.top, self.left + self.width, self.top + self.height)


def _c(picture: str, left: int, top: int, width: int = 1700, mirror: bool = False) -> Cutout:
    return Cutout(picture, left, top, width, mirror)


# A world's key (gen_solar_sites.SITES) -> its strip. In SITES's order.
# Each world's own founding picture since 2026-12-13 (the ten that shared one, or
# showed the site-selection meeting, had theirs painted; Vesta's was redrawn). When
# a founding picture changes, test_colony_banners.py fails: choose its strip again.
CUTOUTS: dict[str, Cutout] = {
    "valles_marineris": _c("colony_valles_marineris", 0, 580, mirror=True),
    "olympus_mons": _c("colony_olympus_mons", 0, 220),
    "hellas_planitia": _c("colony_hellas_planitia", 0, 700, mirror=True),
    "utopia_planitia": _c("colony_utopia_planitia", 0, 640, mirror=True),
    "arcadia_planitia": _c("colony_arcadia_planitia", 0, 560, mirror=True),
    "ceres": _c("colony_ceres", 0, 470),
    "vesta": _c("colony_vesta", 0, 700, mirror=True),
    "psyche": _c("colony_psyche", 0, 330),
    "pallas": _c("colony_pallas", 0, 440, mirror=True),
    "hygiea": _c("colony_hygiea", 0, 480, mirror=True),
    "io": _c("colony_io", 0, 660),
    "europa": _c("colony_europa", 0, 640),
    "ganymede": _c("colony_ganymede", 0, 560),
    "callisto": _c("colony_callisto", 0, 320),
    "himalia": _c("colony_himalia", 0, 240),
    "amalthea": _c("colony_amalthea", 0, 520),
    "venus": _c("colony_venus_cloud", 0, 380, mirror=True),
    "mercury": _c("colony_mercury", 60, 560, 1300),
    "titan": _c("colony_titan", 0, 760, mirror=True),
    "enceladus": _c("colony_enceladus", 0, 420),
    "rhea": _c("colony_saturn_icy_moon", 0, 560),
    "mimas": _c("colony_mimas", 0, 760, mirror=True),
    "iapetus": _c("colony_iapetus", 0, 480, mirror=True),
    "titania": _c("colony_uranus_moon", 0, 720),
    "oberon": _c("colony_oberon", 0, 480, mirror=True),
    "miranda": _c("colony_miranda", 0, 680, mirror=True),
    "ariel": _c("colony_ariel", 0, 560, mirror=True),
    "triton": _c("colony_triton", 0, 440),
    "proteus": _c("colony_neptune_outpost", 0, 520, mirror=True),
    "pluto": _c("colony_pluto_charon", 0, 620, mirror=True),
    "eris": _c("colony_deep_kuiper", 0, 700, 1100),
    "makemake": _c("colony_makemake", 0, 680, mirror=True),
    "haumea": _c("colony_haumea", 0, 660, mirror=True),
    "sedna": _c("colony_sedna", 0, 420),
    "shackleton": _c("lunar_base_dome", 0, 640),
    "peary": _c("colony_peary", 0, 800, mirror=True),
    "tranquility": _c("moon_landing_footprint", 0, 480),
    "marius_hills": _c("space_habitat_future", 0, 560),
    "daedalus": _c("colony_daedalus", 0, 640, mirror=True),
    "imbrium": _c("colony_imbrium", 0, 580, mirror=True),
    # The solar expansion's sites: their events show their world's first site's picture
    # until they have their own, so each strip is another part of it.
    "caloris": _c("colony_mercury", 0, 760, 1500),
    "rachmaninoff": _c("colony_mercury", 0, 420, 1500, mirror=True),
    "maat_mons": _c("colony_venus_cloud", 0, 600),
    "maxwell_montes": _c("colony_venus_cloud", 0, 820, mirror=True),
    "kraken_mare": _c("colony_titan", 0, 560),
}


def banner_path(key: str) -> Path:
    return OUT_DIR / f"colony_banner_{key}.dds"


def _open_picture(stem: str):
    """The picture as RGB; from git's HEAD when a sparse worktree lacks it."""
    import io

    from PIL import Image

    path = PICTURES / f"{stem}.dds"
    if path.is_file():
        data = path.read_bytes()
    else:
        rel = path.relative_to(REPO).as_posix()
        data = subprocess.run(["git", "-C", str(REPO), "show", f"HEAD:{rel}"],
                              capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(data)).convert("RGB")


def cut(cutout: Cutout):
    """The strip at the banner's size."""
    from PIL import Image, ImageOps

    pic = _open_picture(cutout.picture)
    if pic.size != SOURCE_SIZE:
        raise ValueError(f"{cutout.picture}: {pic.size}, not {SOURCE_SIZE}")
    strip = pic.crop(cutout.box).resize((WIDTH, HEIGHT), Image.LANCZOS)
    return ImageOps.mirror(strip) if cutout.mirror else strip


def _page_mock(strip, name: str):
    """The strip under what te_sr_colony_page draws over it (approximate)."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    a = np.asarray(strip, dtype=np.float32)
    x = np.arange(WIDTH, dtype=np.float32)
    # fade_horizontal_right: opaque to about a third, then down to nothing.
    t = np.clip(x / FADE_WIDTH, 0, 1)
    mask = np.where(t < 0.35, 1.0, np.clip(1 - (t - 0.35) / 0.65, 0, 1) ** 1.3)
    dark = 1 - FADE_ALPHA * mask
    out = Image.fromarray((a * dark[None, :, None]).astype(np.uint8))
    d = ImageDraw.Draw(out)
    top = HEIGHT - 56
    d.rectangle((8, top + 2, 56, top + 50), fill=(30, 34, 36))
    d.ellipse((14, top + 8, 50, top + 44), fill=(150, 150, 150))
    try:
        big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 24)
        small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 17)
    except OSError:
        big = small = ImageFont.load_default()
    d.text((66, top + 2), name, font=big, fill=(225, 220, 205))
    d.text((66, top + 30), "The Moon", font=small, fill=(170, 165, 150))
    return out


def preview(keys: list[str], out: Path) -> None:
    from PIL import Image, ImageDraw

    label_h = 18
    sheet = Image.new("RGB", (WIDTH, len(keys) * (HEIGHT + label_h)), (12, 14, 16))
    d = ImageDraw.Draw(sheet)
    for i, key in enumerate(keys):
        c = CUTOUTS[key]
        y = i * (HEIGHT + label_h)
        d.text((4, y + 3), f"{key}: {c.picture} {c.box}{' mirrored' if c.mirror else ''}", fill=(255, 220, 0))
        sheet.paste(_page_mock(cut(c), key.replace("_", " ").title()), (0, y + label_h))
    sheet.save(out)
    print(f"Wrote {out} ({len(keys)} banners)")


def write(keys: list[str]) -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import convert_event_image as cei

    cei.VERBOSE = False
    texconv = cei.ensure_texconv()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for key in keys:
            png = Path(tmp) / f"colony_banner_{key}.png"
            cut(CUTOUTS[key]).save(png)
            cei.convert_image(png, banner_path(key), texconv, fmt="BC7_UNORM_SRGB", do_resize=False)
            print(f"Wrote {banner_path(key).relative_to(REPO)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("keys", nargs="*", help="worlds to cut (default: all)")
    ap.add_argument("--preview", type=Path, help="draw the banners as the page shows them to this PNG")
    args = ap.parse_args()
    keys = args.keys or list(CUTOUTS)
    unknown = [k for k in keys if k not in CUTOUTS]
    if unknown:
        ap.error(f"no cutout for {', '.join(unknown)}")
    for key in keys:
        c = CUTOUTS[key]
        if c.left < 0 or c.top < 0 or c.box[2] > SOURCE_SIZE[0] or c.box[3] > SOURCE_SIZE[1]:
            ap.error(f"{key}: strip {c.box} leaves the picture")
    if args.preview:
        preview(keys, args.preview)
    else:
        write(keys)


if __name__ == "__main__":
    main()
