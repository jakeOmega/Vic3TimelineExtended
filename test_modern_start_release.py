"""What the 2026 start is released with: the folder build_mod.py writes, its Workshop page and its player guide."""

from __future__ import annotations

import csv
import importlib.util
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

MOD = Path(__file__).resolve().parent / "companions" / "modern_start_2026"
_spec = importlib.util.spec_from_file_location("modern_start_build_mod", MOD / "tools" / "build_mod.py")
build_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build_mod)


def read(path: str) -> str:
    return (MOD / path).read_text(encoding="utf-8-sig")


class ReleaseTest(unittest.TestCase):
    def test_the_folder_holds_the_thumbnail_and_every_language(self):
        with tempfile.TemporaryDirectory() as folder:
            out = os.path.join(folder, "mod")
            build_mod.build(out)
            self.assertEqual(sorted(os.listdir(out)), sorted((*build_mod.SHIPPED, build_mod.THUMBNAIL)))
            self.assertEqual({"english", *build_mod.loc.LANGUAGES}, set(os.listdir(os.path.join(out, "localization"))))

    def test_a_deploy_replaces_an_earlier_name_and_refuses_another_mod(self):
        with tempfile.TemporaryDirectory() as folder:
            into, stage = os.path.join(folder, "into"), os.path.join(folder, "stage")
            path = os.path.join(into, build_mod.METADATA)
            os.makedirs(os.path.dirname(path))
            for name, code in (("Vic3TimelineExtended - 1946 Start (Alpha)", 1), ("Vic3TimelineExtended - 2026 Start (test)", 0)):
                with open(path, "w", encoding="utf-8") as fh:
                    json.dump({"name": name}, fh)
                with self.subTest(name):
                    self.assertEqual(build_mod.main([stage, "--into", into]), code)
                    self.assertEqual(os.path.exists(stage), code == 0)

    def test_workshop_page_fits_and_names_the_game_version(self):
        page = re.search(r"```bbcode\n(.*?)```", read("docs/workshop_description.md"), re.S)[1]
        self.assertLess(len(page), 8000)
        self.assertIn(json.loads(read(".metadata/metadata.json"))["supported_game_version"], page)
        for tag in ("b", "i", "h1", "list", "url"):
            self.assertEqual(len(re.findall(rf"\[{tag}[=\]]", page)), page.count(f"[/{tag}]"), tag)

    def test_texts_give_the_right_counts(self):
        with open(MOD / "data" / "parties.csv", encoding="utf-8-sig", newline="") as fh:
            parties = {row["tag"] for row in csv.DictReader(fh)}
        self.assertEqual(25, len(parties))
        events = read("events/te_modern_start_briefing_events.txt")
        self.assertEqual(15, len(set(re.findall(r"^te_briefing\.(\d\d?) = \{", events, re.M))))
        with open(MOD / "data" / "ties" / "embargoes.csv", encoding="utf-8-sig", newline="") as fh:
            self.assertEqual(14, len(list(csv.DictReader(fh))))

    def test_the_mod_goes_by_one_name_in_the_style_of_the_1946_start(self):
        name = json.loads(read(".metadata/metadata.json"))["name"]
        self.assertIn(name + ".", read("docs/player_guide.md"))
        self.assertIn(f"- **Title:** {name}\n", read("docs/workshop_description.md"))
        other = json.loads((MOD.parent / "late_start_1946/.metadata/metadata.json").read_text(encoding="utf-8-sig"))["name"]
        self.assertEqual(name, other.replace("1946", "2026"))


if __name__ == "__main__":
    unittest.main()
