#!/usr/bin/env python3
"""gen_loading_screens.py - render the mod's era loading screens and write their .dds.

    export FLUX_MODEL_DIR=<local FLUX.1-schnell snapshot>
    .venv-img/bin/python scripts/image_pipeline/gen_loading_screens.py render --seeds 4   # GPU
    .venv-img/bin/python scripts/image_pipeline/gen_loading_screens.py sheet              # look at them
    python3 scripts/image_pipeline/gen_loading_screens.py write                           # the picked ones

`render` loads the model once and skips what is up to date. Set a scene's `seed`
to the render you picked; `write` covers any lettering in it (PATCHES) and makes
gfx/loadingscreens/te_load_<name>.dds of every scene that has one. The game shows any picture in that folder at
random, so nothing else is wired.

The scenes follow the base game's own screens: a painted moment of ordinary
people at work in a wide view, daylight color, one clear subject, no text. The
prompt rules (no flags, no faces of leaders, no screens or lettering) are in
event_image_prompts.py. Ask the owner before a render: it takes the graphics card.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WORK = REPO / "generated_images" / "loading_screens"
OUT = REPO / "gfx" / "loadingscreens"
RENDER_SIZE = (1344, 768)   # multiples of 16, as FLUX wants
SCREEN_SIZE = (2560, 1440)  # vanilla's are 3840x2160; a 1344 px render holds no more detail than this

STYLE = ("detailed oil painting, historical genre scene, natural daylight, rich earthy colors, "
         "visible brushwork, wide cinematic composition, no text, no writing, no watermarks")
# For scenes rendered after the first round (2026-12-25), whose pictures were yellower and smoother than
# vanilla's and often signed. The prompt says nothing of text: naming it seems to bring it.
LOOSE = ("loose gouache concept painting, broad visible brush strokes, soft edges in the distance, cool gray and blue "
         "shadows with muted natural colors, overcast daylight, wide cinematic composition")

# name: (era, scene, seed picked or None[, style, STYLE unless given])
SCENES = {
    # Mid-century
    "assembly_line": ("midcentury", "A 1950s car factory, a line of rounded pale green car bodies on a conveyor, a few "
                      "workers in blue overalls fitting doors, tall windows with dusty sunbeams", 0),
    "suburb": ("midcentury", "A new American suburb in 1955 seen from a low hill, curving streets of identical small box "
               "houses with smooth pastel painted walls and low gray shingle roofs, some still bare wooden frames, two "
               "carpenters nailing a roof frame in the foreground, thin young trees, a rounded turquoise car", 2, LOOSE),
    "container_port": ("midcentury", "A 1960s harbor at dawn, dockers in flat caps standing on the quay watching a crane "
                       "lift a plain steel container onto a cargo ship, older sail-rigged barges behind, gulls", 0),
    "launch_steppe": ("midcentury", "A dry grass steppe in the 1950s, a small group of engineers in long coats seen from "
                      "behind beside a parked truck, a distant white rocket climbing on a column of flame", 0),
    # Modern
    # Not used: in eight tries every harvester carries a maker's badge.
    "wheat_harvest": ("modern", "Three plain green combine harvesters seen from behind and far off, cutting a huge wheat field "
                      "side by side, dust trailing from them, a farmer and a child standing in the stubble in the "
                      "foreground with their backs to us, white wind turbines on the horizon", None, LOOSE),
    "tower_builders": ("modern", "Construction workers in hard hats and harnesses standing on steel beams high above a "
                       "hazy modern city of glass towers at sunrise, a tower crane beside them", 2),
    "offshore_wind": ("modern", "A work boat with a crew in orange survival suits approaching tall white wind turbines "
                      "on a green choppy sea, broken clouds and sun shafts", 0),
    "night_market": ("modern", "A riverside park at dusk with open food stalls under plain striped canvas awnings and strings of "
                     "round paper lanterns, cooks at steaming pans, families eating at long wooden tables, a skyline of "
                     "tall glass towers across the water", 1, LOOSE),
    # Future
    "seawall": ("future", "Workers in light gray coveralls resting on top of a colossal smooth white sea wall that curves to the "
                "horizon, gray sea on one side, on the other a futuristic city far below the water line, slender white "
                "towers with gardens on every floor, elevated maglev tracks, small flying craft", 2, LOOSE),
    "lunar_base": ("future", "The gray surface of the Moon in hard sunlight, three astronauts in white suits unloading "
                   "crates from a squat lander, low domes half buried in dust, the blue Earth in a black sky", 2),
    "mars_greenhouse": ("future", "Inside a long arched greenhouse on Mars, settlers in work clothes tending rows of "
                        "green crops, red desert and pale pink sky beyond the clear panels", 2),
    "shipyard_orbit": ("future", "Three astronauts in bulky white space suits and round helmets welding the bare metal ribs of a "
                       "huge unfinished spaceship, blue sparks, the curve of a cloudy blue planet below them, black sky, "
                       "hard sunlight from one side", 3, LOOSE),
}

# Lettering the model painted into a pick (signatures, a ship's name, a plate), covered by a nearby piece of
# the same picture: name: [(box to cover, box to take)], in the render's own pixels.
PATCHES = {
    "assembly_line": [((389, 433, 429, 455), (389, 416, 429, 432))],
    "container_port": [((1270, 702, 1340, 742), (1270, 660, 1340, 700)), ((122, 410, 180, 430), (122, 432, 180, 452)),
                       ((660, 205, 697, 295), (660, 297, 697, 321))],
    "launch_steppe": [((1232, 730, 1288, 768), (1168, 730, 1224, 768)), ((1316, 757, 1344, 768), (1288, 757, 1316, 768))],
    "lunar_base": [((36, 736, 70, 768), (68, 736, 86, 768)), ((0, 736, 48, 768), (44, 736, 86, 768))],
    "mars_greenhouse": [((1322, 754, 1344, 768), (1322, 740, 1344, 754))],
    "night_market": [((130, 700, 168, 752), (96, 700, 130, 752))],
    "offshore_wind": [((1276, 753, 1344, 768), (1276, 738, 1344, 753))],
    "shipyard_orbit": [((26, 755, 62, 768), (70, 755, 106, 768))],
}

# A picture brighter than vanilla's is a glare on a full screen: name: share of its light kept.
DIMMED = {"seawall": 0.82}


def prompts() -> dict[str, str]:
    return {name: f"{scene}, {(*style, STYLE)[0]}" for name, (_, scene, _, *style) in SCENES.items()}


def patch(im, name: str):
    """The picture with its PATCHES laid over it, each with a soft edge, and DIMMED."""
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
    im = im.convert("RGB")
    for (x0, y0, x1, y1), source in PATCHES.get(name, []):
        # A side on the picture's border stays hard: there is nothing beyond it to blend with.
        left, top = 0 if x0 == 0 else 3, 0 if y0 == 0 else 3
        right, bottom = 0 if x1 == im.width else 3, 0 if y1 == im.height else 3
        size = (x1 - x0, y1 - y0)
        mask = Image.new("L", (size[0] + 40, size[1] + 40), 0)
        ImageDraw.Draw(mask).rectangle((20 + left if left else 0, 20 + top if top else 0,
                                        19 + size[0] - right if right else mask.width,
                                        19 + size[1] - bottom if bottom else mask.height), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(1.5)).crop((20, 20, 20 + size[0], 20 + size[1]))
        im.paste(im.crop(source).resize(size, Image.LANCZOS), (x0, y0), mask)
    return ImageEnhance.Brightness(im).enhance(DIMMED.get(name, 1))


def fit(im):
    """Cropped to 16:9 and enlarged."""
    from PIL import Image
    w, h = im.size
    keep = w * 9 // 16
    top = (h - keep) // 2
    return im.convert("RGB").crop((0, top, w, top + keep)).resize(SCREEN_SIZE, Image.LANCZOS)


def render(names, seeds: int) -> None:
    from icon_render import embed
    from icon_render import render as run
    chosen = {n: p for n, p in prompts().items() if n in names}
    embed(chosen, WORK / "emb")
    run([(n, p, s) for n, p in chosen.items() for s in range(seeds)], WORK / "emb", WORK / "raw", size=RENDER_SIZE)


def sheet(names) -> None:
    from PIL import Image, ImageDraw
    rows = [(n, sorted((WORK / "raw").glob(f"{n}__s*.png"))) for n in names]
    rows = [(n, files) for n, files in rows if files]
    if not rows:
        raise SystemExit("nothing rendered yet")
    w, h = 640, 366
    for era in dict.fromkeys(SCENES[n][0] for n, _ in rows):
        mine = [r for r in rows if SCENES[r[0]][0] == era]
        out = Image.new("RGB", (w * max(len(f) for _, f in mine), (h + 20) * len(mine)), (24, 24, 24))
        draw = ImageDraw.Draw(out)
        for y, (_, files) in enumerate(mine):
            for x, file in enumerate(files):
                with Image.open(file) as im:
                    out.paste(im.convert("RGB").resize((w, h)), (x * w, y * (h + 20) + 20))
                draw.text((x * w + 6, y * (h + 20) + 4), file.stem, fill=(230, 230, 230))
        out.save(WORK / f"sheet_{era}.jpg", quality=90)
        print(WORK / f"sheet_{era}.jpg")


def write(names) -> None:
    from gen_era_themes import write_dxt
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    for name in names:
        seed = SCENES[name][2]
        if seed is None:
            continue
        with Image.open(WORK / "raw" / f"{name}__s{seed}.png") as im:
            write_dxt(fit(patch(im, name)), OUT / f"te_load_{name}.dds")
        print(f"te_load_{name}.dds")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("step", choices=("render", "sheet", "write"))
    ap.add_argument("--seeds", type=int, default=4, help="renders a scene")
    ap.add_argument("--only", nargs="+", choices=SCENES, help="these scenes alone")
    args = ap.parse_args()
    names = args.only or list(SCENES)
    if args.step == "render":
        render(names, args.seeds)
    else:
        {"sheet": sheet, "write": write}[args.step](names)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
