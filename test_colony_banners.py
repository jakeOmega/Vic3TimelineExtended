"""The Colonies window's banners: a strip of each world's founding picture.

scripts/image_pipeline/gen_colony_banners.py cuts colony_banner_<key>.dds from
the picture the world's founding event shows (the owner, 2026-12-08), and
gen_solar_sites.py points each colony's page (te_sr_colony_page) at it. These
hold the three together: a strip for every world and none for a world that
isn't one, each strip from its founding event's picture and inside it, a file
for each, and the page's slot the banner's size.
"""
from __future__ import annotations

import re
import struct
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "scripts" / "generators"))
sys.path.insert(0, str(REPO / "scripts" / "image_pipeline"))

import gen_colony_banners as gcb  # noqa: E402
import gen_solar_sites as gss  # noqa: E402

EVENTS = REPO / "events" / "space_race_colony_events.txt"
PAGE_GUI = REPO / "gui" / "journal_entry_widgets" / "space_race_widget.gui"
ROWS_GUI = REPO / "gui" / "journal_entry_widgets" / "sr_sites_generated_rows.gui"


def _founding_pictures() -> dict[int, str]:
    """space_race_colony_events.<n> -> the stem of its event_image texture."""
    text = EVENTS.read_text(encoding="utf-8-sig")
    heads = list(re.finditer(r"^space_race_colony_events\.(\d+) = \{", text, re.M))
    out = {}
    for head, nxt in zip(heads, heads[1:] + [None]):
        body = text[head.end():nxt.start() if nxt else len(text)]
        m = re.search(r'event_image = \{\s*texture = "gfx/event_pictures/(\w+)\.dds"', body)
        if m:
            out[int(head.group(1))] = m.group(1)
    return out


def _tracked(rel: str) -> bool:
    return subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=REPO,
                          capture_output=True).returncode == 0


class ColonyBannerTest(unittest.TestCase):
    def test_every_world_has_a_strip_and_nothing_else_does(self):
        self.assertEqual(set(gcb.CUTOUTS), {s.key for s in gss.SITES})

    def test_each_strip_is_from_its_world_s_founding_picture(self):
        pictures = _founding_pictures()
        for site in gss.SITES:
            with self.subTest(site=site.key):
                self.assertIn(site.event, pictures, f"space_race_colony_events.{site.event} has no event_image")
                self.assertEqual(gcb.CUTOUTS[site.key].picture, pictures[site.event],
                                 f"{site.key}'s founding picture changed: choose its strip again and re-run "
                                 f"gen_colony_banners.py {site.key}")

    def test_each_strip_lies_inside_its_picture(self):
        w, h = gcb.SOURCE_SIZE
        for key, c in gcb.CUTOUTS.items():
            with self.subTest(site=key):
                left, top, right, bottom = c.box
                self.assertTrue(0 <= left < right <= w and 0 <= top < bottom <= h, c.box)
                # Never scaled up: the strip has at least the banner's pixels.
                self.assertGreaterEqual(c.width, gcb.WIDTH)

    def test_worlds_that_share_a_picture_take_different_strips(self):
        seen: dict[tuple, str] = {}
        for key, c in gcb.CUTOUTS.items():
            with self.subTest(site=key):
                self.assertNotIn((c.picture, c.box, c.mirror), seen, f"same strip as {seen.get((c.picture, c.box, c.mirror))}")
                seen[(c.picture, c.box, c.mirror)] = key

    def test_each_banner_is_committed_at_the_banner_s_size(self):
        self.assertEqual((gcb.WIDTH % 4, gcb.HEIGHT % 4), (0, 0), "block compression needs multiples of 4")
        for key in gcb.CUTOUTS:
            path = gcb.banner_path(key)
            rel = path.relative_to(REPO).as_posix()
            with self.subTest(site=key):
                self.assertEqual(rel, f"{gss.COLONY_BANNER_DIR}/colony_banner_{key}.dds")
                self.assertTrue(_tracked(rel) or path.is_file(), f"{rel} missing: run gen_colony_banners.py {key}")
                if path.is_file():  # CI's checkout leaves gfx/ out
                    head = path.read_bytes()[:20]
                    height, width = struct.unpack("<2I", head[12:20])
                    self.assertEqual((width, height), (gcb.WIDTH, gcb.HEIGHT))

    def test_each_page_shows_its_world_s_banner(self):
        rows = ROWS_GUI.read_text(encoding="utf-8-sig")
        pages = rows[rows.index("type te_sr_colony_pages"):]
        for key in gcb.CUTOUTS:
            with self.subTest(site=key):
                self.assertIn(f'texture = "{gss.COLONY_BANNER_DIR}/colony_banner_{key}.dds"', pages)

    def test_the_page_s_banner_slot_is_the_banner_s_size(self):
        gui = PAGE_GUI.read_text(encoding="utf-8-sig")
        page = gui[gui.index("type te_sr_colony_page = flowcontainer"):]
        slot = page[:page.index('block "colony_banner"')]
        sizes = re.findall(r"size = \{ (\d+) (\d+) \}", slot)
        self.assertEqual(sizes[-1], (str(gcb.WIDTH), str(gcb.HEIGHT)),
                         "the banner's widget and the strips' size have parted")


if __name__ == "__main__":
    unittest.main()
