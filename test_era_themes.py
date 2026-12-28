"""The era themes stay readable, wired and the size the game slices them at."""

import re
import unittest
from pathlib import Path

try:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts" / "image_pipeline"))
    import gen_era_themes as themes
except ImportError:  # no Pillow, as on CI
    themes = None

REPO = Path(__file__).resolve().parent


def drawn():
    """Every skin image, or a skip where the speed numerals' font is missing."""
    try:
        return list(themes.skin_images(themes.MODERN))
    except SystemExit as missing:
        raise unittest.SkipTest(str(missing)) from missing


SCRIPT = (REPO / "common/themes/te_era_themes.txt").read_text(encoding="utf-8-sig")

# The colors the game writes text in; a skin can't change them.
CREAM, LIGHT, RED, GREEN = (240, 242, 224), (194, 189, 184), (224, 87, 87), (99, 171, 84)
GOLD, BLUE = (255, 247, 168), (105, 171, 189)
PANELS = ("panel", "popup", "bar", "inset", "header")


def luminance(color):
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in (c / 255 for c in color)]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


@unittest.skipIf(themes is None, "needs Pillow and numpy")
class PaletteTest(unittest.TestCase):
    def test_text_reads_on_every_surface(self):
        for p in themes.THEMES:
            faces = {f"{kind} {i}": color for kind in ("button", "action", "map_button", "danger")
                     for i, color in enumerate(getattr(p, kind))}
            surfaces = {name: getattr(p, name) for name in (*PANELS, "row")} | faces
            for name, color in surfaces.items():
                with self.subTest(theme=p.name, surface=name):
                    self.assertGreaterEqual(contrast(CREAM, color), 7)
            for name in PANELS:
                for text, floor in ((LIGHT, 7), (GOLD, 7), (BLUE, 4.5), (GREEN, 3.5), (RED, 3.5)):
                    with self.subTest(theme=p.name, surface=name, text=text):
                        self.assertGreaterEqual(round(contrast(text, getattr(p, name)), 1), floor)

    def test_nothing_glares(self):
        for p in themes.THEMES:
            for name in PANELS:
                color = getattr(p, name)
                self.assertGreater(min(color), 12, f"{name}: near black")
                self.assertLess(max(color) - min(color), 40, f"{name}: too saturated for a large area")

    def test_button_states_differ_in_brightness(self):
        for p in themes.THEMES:
            for kind in ("button", "action", "map_button", "danger"):
                normal, pressed = getattr(p, kind)
                with self.subTest(theme=p.name, kind=kind):
                    self.assertGreaterEqual(contrast(pressed, normal), 1.2)

    def test_the_current_speed_stands_out(self):
        for p in themes.THEMES:
            for off, filled, current in (p.run, p.hold):
                with self.subTest(theme=p.name):
                    self.assertGreaterEqual(contrast(current, filled), 1.5)
                    self.assertGreaterEqual(contrast(filled, off), 1.2)
                    self.assertGreaterEqual(contrast(themes.MARK, current), 3.5)

    def test_sliced_images_keep_the_games_size(self):
        sizes = {name: (c.w, c.h) for name, c in drawn()}
        for name, size in {
            "buttons/default_button_bg": (114, 38), "tabs/tab_button_1": (240, 44),
            "tabs/tab_button_vertical": (808, 48), "backgrounds/popup_bg_frame": (1600, 600),
            "backgrounds/top_header_frame": (1140, 212), "main_hud/sidebar_skin_bg_3": (100, 460),
            "main_hud/sidebar_skin_bg_5": (100, 256), "main_hud/te_systems_window_strip": (100, 108),
            "main_hud/lens_toolbar_bg": (920, 160), "main_hud/speedometer_bg": (328, 144),
            "main_hud/speedometer_current_speed": (1100, 256), "main_hud/speedometer_pointer": (800, 200),
            "main_hud/play_button": (210, 54), "main_hud/pause_icon": (74, 66),
            "main_hud/paused_bg_text": (264, 84), "main_hud/paused_symbol": (153, 153),
            "tooltip/tooltip_bg": (200, 200), "tooltip/tooltip_frame": (200, 200),
            "main_hud/topbar_bg": (416, 160),
        }.items():
            self.assertEqual(sizes[name], size, name)


class WiringTest(unittest.TestCase):
    def test_every_skin_image_stands_in_for_a_vanilla_one(self):
        if themes is None:
            self.skipTest("needs Pillow and numpy")
        vanilla = {line.split("\t")[0] for line in
                   (REPO / "docs/engine/vanilla_asset_paths.txt").read_text(encoding="utf-8").splitlines()}
        # The one exception is ours: the piece behind the Timeline Extended button.
        names = [name for name, _ in drawn()]
        names.remove(themes.LAUNCHER_STRIP)
        launcher = (REPO / "gui/te_systems_window.gui").read_text(encoding="utf-8-sig")
        self.assertIn(f'texture = "gfx/interface/{themes.LAUNCHER_STRIP}.dds"', launcher)
        for name in names:
            self.assertIn(f"gfx/interface/{name}.dds", vanilla)

    def test_no_theme_needs_a_dlc(self):
        self.assertNotRegex(re.sub(r"#.*", "", SCRIPT), r"\bdlc\b")

    def test_country_dynamic_moves_each_part_through_the_eras(self):
        """Each part has the weight of its era: above vanilla's country themes (250 at most), later eras higher."""
        weights = {}
        for part, era, body in re.findall(r"(?ms)^(\w+?)_te_(\w+) = \{(.*?)^\}", SCRIPT):
            trigger, weight = re.search(r"limit = \{\s*te_theme_(\w+)_trigger = yes\s*\}\s*add = (\d+)", body).groups()
            self.assertEqual(trigger, era)
            weights.setdefault(part, {})[era] = int(weight)
        self.assertEqual(set(weights), {"gui_skin", "papermap", "table"})
        for part, by_era in weights.items():
            with self.subTest(part=part):
                self.assertLess(250, by_era["midcentury"])
                self.assertLess(by_era["midcentury"], by_era["modern"])
                self.assertLess(by_era["modern"], by_era["future"])

    @unittest.skipUnless((REPO / "gfx/skins").is_dir(), "checkout has no gfx/")
    def test_every_picked_loading_screen_is_written_and_no_other(self):
        import gen_loading_screens as screens
        picked = {f"te_load_{name}.dds" for name, scene in screens.SCENES.items() if scene[2] is not None}
        self.assertEqual({p.name for p in (REPO / "gfx/loadingscreens").glob("*")}, picked)

    @unittest.skipUnless((REPO / "gfx/skins").is_dir(), "checkout has no gfx/")
    def test_every_theme_backs_the_timeline_extended_button(self):
        for folder in ("interface", *(f"skins/{skin}" for skin in re.findall(r'ui_skin = "(\w+)"', SCRIPT))):
            self.assertTrue((REPO / "gfx" / folder / "main_hud/te_systems_window_strip.dds").is_file(), folder)

    @unittest.skipUnless((REPO / "gfx/skins").is_dir(), "checkout has no gfx/")
    def test_files_named_by_the_script_exist(self):
        for skin in re.findall(r'ui_skin = "(\w+)"', SCRIPT):
            text = (REPO / f"gfx/skins/{skin}.skin").read_text(encoding="utf-8-sig")
            self.assertEqual(text, f"name = {skin}\nfolder = gfx/skins/{skin}\n")
        for path in re.findall(r'papermap_textures_file = "([^"]+)"', SCRIPT):
            for texture in re.findall(r'"(\w+te_\w+\.dds)"', (REPO / path).read_text()):
                self.assertTrue((REPO / "gfx/map/textures" / texture).is_file(), texture)
        assets = "".join(f.read_text() for f in (REPO / "gfx/models/papermap").glob("*.asset"))
        for mesh in re.findall(r'pdxmesh = "([^"]+)"', SCRIPT):
            self.assertIn(f'name = "{mesh}"', assets)
        for texture in re.findall(r'"(\w*te_\w+\.dds)"', assets):
            self.assertTrue((REPO / "gfx/models/papermap" / texture).is_file(), texture)


if __name__ == "__main__":
    unittest.main()
