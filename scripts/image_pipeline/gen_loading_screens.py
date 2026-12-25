#!/usr/bin/env python3
"""gen_loading_screens.py - render the mod's era loading screens and write their .dds.

    export FLUX_MODEL_DIR=<local FLUX.1-schnell snapshot>
    .venv-img/bin/python scripts/image_pipeline/gen_loading_screens.py render --seeds 4   # GPU
    .venv-img/bin/python scripts/image_pipeline/gen_loading_screens.py sheet              # look at them
    python3 scripts/image_pipeline/gen_loading_screens.py write                           # the picked ones

`render` loads the model once and skips what is up to date. Set a scene's `seed`
to the render you picked; `write` makes gfx/loadingscreens/te_load_<name>.dds
of every scene that has one. The game shows any picture in that folder at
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

# name: (era, scene, seed picked or None)
SCENES = {
    # Mid-century
    "assembly_line": ("midcentury", "A 1950s car factory, a line of rounded pale green car bodies on a conveyor, a few "
                      "workers in blue overalls fitting doors, tall windows with dusty sunbeams", None),
    "suburb": ("midcentury", "A new 1950s suburb seen from a low hill, rows of small timber houses half built, "
               "carpenters on a roof frame in the foreground, a parked rounded pickup truck, summer morning", None),
    "container_port": ("midcentury", "A 1960s harbor at dawn, dockers in flat caps standing on the quay watching a crane "
                       "lift a plain steel container onto a cargo ship, older sail-rigged barges behind, gulls", None),
    "launch_steppe": ("midcentury", "A dry grass steppe in the 1950s, a small group of engineers in long coats seen from "
                      "behind beside a parked truck, a distant white rocket climbing on a column of flame", None),
    # Modern
    "wheat_harvest": ("modern", "Three modern combine harvesters working a golden wheat field in echelon, dust in low "
                      "sun, a farmer standing beside a pickup in the foreground, grain silos far off", None),
    "tower_builders": ("modern", "Construction workers in hard hats and harnesses standing on steel beams high above a "
                       "hazy modern city of glass towers at sunrise, a tower crane beside them", None),
    "offshore_wind": ("modern", "A work boat with a crew in orange survival suits approaching tall white wind turbines "
                      "on a green choppy sea, broken clouds and sun shafts", None),
    "night_market": ("modern", "A crowded evening street market under strings of warm lamps, cooks at steaming stalls, "
                     "scooters parked at the side, glass towers glowing in the distance, wet pavement", None),
    # Future
    "seawall": ("future", "Workers in light coats resting on a huge curved concrete sea wall, calm gray sea on one side, "
                "a green terraced city with trees on its towers on the other, afternoon sun", None),
    "lunar_base": ("future", "The gray surface of the Moon in hard sunlight, three astronauts in white suits unloading "
                   "crates from a squat lander, low domes half buried in dust, the blue Earth in a black sky", None),
    "mars_greenhouse": ("future", "Inside a long arched greenhouse on Mars, settlers in work clothes tending rows of "
                        "green crops, red desert and pale pink sky beyond the clear panels", None),
    "shipyard_orbit": ("future", "A large unfinished spacecraft hull in orbit above a sunlit ocean planet, a few small "
                       "workers in white suits on its open ribs, warm sunlight on bare metal", None),
}


def prompts() -> dict[str, str]:
    return {name: f"{scene}, {STYLE}" for name, (_, scene, _) in SCENES.items()}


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
            write_dxt(fit(im), OUT / f"te_load_{name}.dds")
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
