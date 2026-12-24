"""`scripts/analysis/qa_build_variant.py`: the build laid over another installed mod gives the build, and nothing else."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts" / "analysis"))
import qa_build_variant as q  # noqa: E402

TRIGGER = "common/scripted_triggers/a.txt"


class BuildVariantTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def files(self, folder: str, contents: dict[str, str]) -> dict[str, Path]:
        for rel, text in contents.items():
            path = self.root / folder / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return q.shipped(self.root / folder)

    def test_plan_names_changed_new_and_dropped_files(self):
        build = self.files("build", {"common/laws/same.txt": "a", "common/laws/new.txt": "b", "events/edit.txt": "c2",
                                     "gui/Case.gui": "d"})
        old = self.files("old", {"common/laws/same.txt": "a", "events/edit.txt": "c1", "events/gone.txt": "e",
                                 "gui/case.gui": "d", "localization/german/x_l_german.yml": "f"})
        self.assertEqual(q.plan(build, old), (["common/laws/new.txt", "events/edit.txt"], ["events/gone.txt"]))

    def test_switches_turn_on_only_the_triggers_named(self):
        text = "x_on = {\n\talways = no\n}\ny_on = { always = no }\nz_on = {\n\talways = no\n}\n"
        files = self.files("build", {TRIGGER: text})
        out = q.switched_on(files, ["x_on", "y_on"])
        self.assertEqual(out[TRIGGER].decode(), text.replace("always = no", "always = yes", 2))

    def test_a_trigger_that_is_on_missing_or_more_than_a_switch_is_refused(self):
        files = self.files("build", {TRIGGER: "on = { always = yes }\nmore = {\n\talways = no\n\tis_ai = yes\n}\n"})
        for name in ("on", "more", "missing"):
            with self.assertRaises(q.VariantError):
                q.switched_on(files, [name])

    def test_only_its_own_folder_is_replaced(self):
        out = self.root / "out"
        q.write(out, "v", {"events/a.txt": b"one"})
        q.write(out, "v", {"events/b.txt": b"two"})
        self.assertFalse((out / "events/a.txt").exists())
        theirs = self.root / "theirs"
        self.files("theirs", {"events/keep.txt": "k"})
        with self.assertRaises(q.VariantError):
            q.write(theirs, "v", {})
        self.assertTrue((theirs / "events/keep.txt").exists())


if __name__ == "__main__":
    unittest.main()
