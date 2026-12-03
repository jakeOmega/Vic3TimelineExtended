"""Every top-bar alert's texture (common/alert_types/*.txt) is a file, and an object on a transparent ground (#2322).

Vanilla draws a round alert (game/gui/topfrontend.gui, "ALERT BUTTON"; the copy in
test_fixtures/vanilla_gui/topfrontend.gui) as a 70 px button: a grey disc tinted by the alert's `color`
(alert_button_background_brighter.png, `color = "[Alert.GetColor]"`), a brass rim (alert_button_rim.png), and the
alert's own texture drawn over both at 63 px, centred. The disc and rim reach about 0.76 and 0.80 of the button's
half-side, which is 0.84 to 0.89 of the texture's. So a texture that is opaque at its corners (a square picture) or
round its edge beyond 0.84 (a filled disc) covers the rim and the tint: the Nuclear Crisis alert, yellow in script,
drew as its icon's own red disc in game on 2026-12-02 (crisis.dds), and the seabed alert's building picture was a
square. Vanilla's 48 alert textures have clear corners and at most 0.31 of that edge band opaque; the mod's at most
0.33.

The check reads the file where it is on disk. CI's main job checks out no gfx/ (.github/workflows/ci.yml), so there it
holds only that each texture is a tracked file; preflight on a full checkout runs the rest. CI installs no Pillow
either, so the tests that open or draw a picture skip there.
"""
import os
import re
import subprocess
import unittest
from pathlib import Path

import numpy as np

try:
    from PIL import Image, ImageDraw
except ImportError:  # CI installs numpy but not Pillow (.claude/rules/python.md)
    Image = ImageDraw = None

NEEDS_PIL = unittest.skipIf(Image is None, "needs Pillow, which CI does not install")

ROOT = Path(__file__).resolve().parent
ALERT_TYPES = ROOT / "common" / "alert_types"
VANILLA_GUI = ROOT / "test_fixtures" / "vanilla_gui" / "topfrontend.gui"

# Shares of the texture's half-side: the band from the tinted disc's edge outward, over the rim and past it.
EDGE_BAND = (0.84, 1.0)
# Opaque share of that band a texture may have (vanilla's highest is 0.31, the mod's 0.33; a filled disc is 0.83).
EDGE_OPAQUE_MAX = 0.5
# Mean alpha a corner block (a sixteenth of the side) may have.
CORNER_ALPHA_MAX = 0.1


def alert_textures() -> dict[str, str]:
    """{alert name: texture path} for every alert type in the mod."""
    out = {}
    for path in sorted(ALERT_TYPES.glob("*.txt")):
        text = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))
        for m in re.finditer(r"^(\w+) = \{(.*?)^\}", text, re.M | re.S):
            tex = re.search(r'\btexture = "([^"]+)"', m.group(2))
            if tex:
                out[m.group(1)] = tex.group(1)
    return out


def tracked(rel: str) -> bool:
    if (ROOT / rel).is_file():
        return True
    return subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=ROOT, capture_output=True).returncode == 0


def vanilla_root() -> Path | None:
    base = os.environ.get("VIC3_BASE_GAME")
    if base is None:
        try:
            import path_constants
            base = path_constants.base_game_path
        except Exception:
            base = None
    game = Path(base) / "game" if base else None
    return game if game is not None and game.is_dir() else None


def faults(im) -> list[str]:
    """What keeps `im` from drawing as an object on the alert's tinted disc; empty when it does."""
    a = np.asarray(im.convert("RGBA"), np.float32)[..., 3] / 255
    h, w = a.shape
    k = max(1, min(w, h) // 16)
    out = []
    corners = {"top left": a[:k, :k], "top right": a[:k, -k:], "bottom left": a[-k:, :k], "bottom right": a[-k:, -k:]}
    for name, block in corners.items():
        if block.mean() > CORNER_ALPHA_MAX:
            out.append(f"the {name} corner is not transparent (mean alpha {block.mean():.2f})")
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx + 0.5 - w / 2) / (w / 2), (yy + 0.5 - h / 2) / (h / 2))
    band = a[(r >= EDGE_BAND[0]) & (r <= EDGE_BAND[1])]
    opaque = float((band > 0.5).mean())
    if opaque > EDGE_OPAQUE_MAX:
        out.append(f"{opaque:.0%} of the edge band ({EDGE_BAND[0]}-{EDGE_BAND[1]} of the half-side) is opaque, "
                   f"over the button's rim and tint (at most {EDGE_OPAQUE_MAX:.0%})")
    return out


def _canvas(side=150):
    return Image.new("RGBA", (side, side), (0, 0, 0, 0))


class FaultsTest(unittest.TestCase):
    """The check itself, on drawn shapes, so it runs where gfx/ is not checked out."""

    @NEEDS_PIL
    def test_an_object_on_a_clear_ground_passes(self):
        im = _canvas()
        ImageDraw.Draw(im).ellipse([30, 20, 120, 130], fill=(150, 150, 150, 255))
        self.assertEqual(faults(im), [])

    @NEEDS_PIL
    def test_a_filled_disc_fails(self):
        im = _canvas()
        ImageDraw.Draw(im).ellipse([0, 0, 149, 149], fill=(200, 40, 40, 255))
        self.assertEqual(len(faults(im)), 1)
        self.assertIn("edge band", faults(im)[0])

    @NEEDS_PIL
    def test_a_square_picture_fails(self):
        im = Image.new("RGBA", (256, 256), (60, 80, 90, 255))
        self.assertEqual(len(faults(im)), 5)

    @NEEDS_PIL
    def test_the_textures_that_hid_their_tint_fail(self):
        """crisis.dds (a red disc under the warhead) and building_ocean_mine.dds (a square picture), the alerts'
        textures until #2322, where they are on disk."""
        for rel in ("gfx/interface/icons/nuclear_icons/crisis.dds",
                    "gfx/interface/icons/building_icons/building_ocean_mine.dds"):
            with self.subTest(texture=rel):
                if not (ROOT / rel).is_file():
                    self.skipTest(f"{rel} is not checked out")
                self.assertNotEqual(faults(Image.open(ROOT / rel)), [])

    def test_the_geometry_is_vanillas(self):
        """The band's 0.84 assumes the 63 px texture inside the 70 px button."""
        gui = VANILLA_GUI.read_text(encoding="utf-8-sig")
        button = gui[gui.index("### ALERT BUTTON"):gui.index("### ALERT ICON INSIDE THE BUTTON")]
        self.assertIn('texture = "gfx/interface/icons/alert_icons/alert_button_background_brighter.png"', button)
        self.assertIn('color = "[Alert.GetColor]"', button)
        inside = gui[gui.index("### ALERT ICON INSIDE THE BUTTON"):]
        self.assertRegex(inside[:200], r"size = \{ 63 63 \}")
        self.assertRegex(gui[gui.index("### ALERTS"):gui.index("### ALERT BUTTON")], r"size = \{ 70 70 \}")


class AlertTexturesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.textures = alert_textures()

    def test_every_alert_names_a_texture(self):
        self.assertGreaterEqual(len(self.textures), 22)

    def test_each_texture_is_a_file(self):
        game = vanilla_root()
        for name, rel in self.textures.items():
            with self.subTest(alert=name, texture=rel):
                if tracked(rel):
                    continue
                if game is None:
                    self.skipTest(f"{rel} is not the mod's, and there is no Victoria 3 install to look in")
                self.assertTrue((game / rel).is_file(), f"{rel} is neither the mod's nor vanilla's")

    @NEEDS_PIL
    def test_each_texture_is_an_object_on_a_transparent_ground(self):
        game = vanilla_root()
        for name, rel in self.textures.items():
            with self.subTest(alert=name, texture=rel):
                path = ROOT / rel if (ROOT / rel).is_file() else (game / rel if game else None)
                if path is None or not path.is_file():
                    self.skipTest(f"{rel} is not on disk here (CI's main job has no gfx/)")
                self.assertEqual(faults(Image.open(path)), [], f"{name}: {rel}")


if __name__ == "__main__":
    unittest.main()
