"""scripts/local_edits.py and the part of deploy.sh that ships the edits."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))

import local_edits  # noqa: E402

ON_ACTIONS = "common/on_actions/a.txt"
SCRIPT = "\ufeffcheaty_on_action = {\n\tlimit = { always = no }\n}\n\nother = {\n\tlimit = { always = no }\n}\n"
EDIT = {"file": ON_ACTIONS, "entry": "cheaty_on_action", "find": "always = no", "replace": "is_ai = no"}
EDITED = SCRIPT.replace("always = no", "is_ai = no", 1)


class ApplyTest(unittest.TestCase):
    def test_only_inside_the_named_entry(self):
        self.assertEqual(local_edits.apply_edit(SCRIPT, EDIT), EDITED)

    def test_an_edit_that_no_longer_fits_says_so(self):
        for change, why in (({"find": "always = maybe"}, "is there 0 times"), ({"entry": "gone"}, "no such entry"),
                            ({"entry": ""}, "is there 2 times")):
            with self.assertRaisesRegex(local_edits.EditError, why):
                local_edits.apply_edit(SCRIPT, {**EDIT, **change})


class FolderCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo, self.target = Path(tmp.name, "repo"), Path(tmp.name, "mod", "TE")
        self.target.mkdir(parents=True)
        self.edits = self.target.with_name("TE.local_edits.json")
        self.put(self.repo / ON_ACTIONS, SCRIPT)

    def put(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))


class FilesTest(FolderCase):
    def test_no_list_means_no_edits(self):
        self.assertEqual(local_edits.load(local_edits.edits_path(self.target)), [])

    def test_a_malformed_list_is_refused(self):
        for bad in ("{", "{}", '[{"file": "common/a.txt"}]', '[{"file": "common/a", "find": "", "replace": ""}]',
                    '[{"file": "scripts/a.py", "find": "a", "replace": "b"}]',
                    '[{"file": "common/../../a", "find": "a", "replace": "b"}]',
                    '[{"file": "common/a", "find": "a", "replace": "b", "entyr": "c"}]'):
            self.edits.write_text(bad, encoding="utf-8")
            with self.assertRaises(local_edits.EditError, msg=bad):
                local_edits.load(self.edits)

    def test_edits_start_from_the_flattened_copy(self):
        flat = self.repo / "build" / "flat"
        self.put(flat / ON_ACTIONS, SCRIPT + "# flat\n")
        self.assertEqual(local_edits.edited([EDIT], self.repo, flat), {ON_ACTIONS: EDITED + "# flat\n"})

    def test_the_stage_holds_only_the_edited_files_and_keeps_an_unchanged_one(self):
        out = self.repo / "build" / "local"
        self.put(out / "common/old.txt", "x")
        local_edits.write({ON_ACTIONS: EDITED}, out)
        self.assertFalse((out / "common/old.txt").exists())
        os.utime(out / ON_ACTIONS, (1, 1))
        local_edits.write({ON_ACTIONS: EDITED}, out)
        self.assertEqual((out / ON_ACTIONS).stat().st_mtime, 1)
        self.assertEqual((out / ON_ACTIONS).read_text(encoding="utf-8"), EDITED)

    def test_add_records_only_an_edit_that_fits(self):
        def add(*args):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                return local_edits.main(["--target", str(self.target), "add", *args])
        goods = "common/static_modifiers/extra_modifiers.txt"
        self.assertEqual(add(goods, "no such line", "x"), 1)
        self.assertFalse(self.edits.exists())
        self.assertEqual(add(goods, "country_tax_income_add = 50000", "country_tax_income_add = 1", "--entry", "cheaty"), 0)
        self.assertEqual(json.loads(self.edits.read_text(encoding="utf-8"))[0]["entry"], "cheaty")


@unittest.skipUnless(shutil.which("rsync") and shutil.which("bash"), "needs rsync")
class DeployTest(FolderCase):
    """deploy.sh itself, on a small repo whose two generators are stand-ins."""

    FLAT = "common/scripted_effects/f.txt"

    def setUp(self):
        super().setUp()
        for name in ("deploy.sh", "local_edits.py"):
            (self.repo / "scripts").mkdir(exist_ok=True)
            shutil.copy(ROOT / "scripts" / name, self.repo / "scripts" / name)
        self.put(self.repo / self.FLAT, "f = {\n\trepo = yes\n}\n")
        self.put(self.repo / "build/flat" / self.FLAT, "f = {\n\tflat = yes\n}\n")
        self.put(self.repo / "build/localization/german/a_l_german.yml", "l_german:\n")
        self.put(self.repo / "scripts/generators/gen_non_english_loc.py",
                 "import sys\nif '--list-languages' in sys.argv: print('german')\n")
        self.put(self.repo / "scripts/flatten_scripted_effects.py", f"print('{self.FLAT}')\n")

    def deploy(self, *args):
        return subprocess.run(["bash", str(self.repo / "scripts/deploy.sh"), *args], capture_output=True, text=True,
                              env={**os.environ, "VIC3_MOD_DEPLOY_TARGET": str(self.target)}, timeout=60)

    def shipped(self, rel):
        return (self.target / rel).read_text(encoding="utf-8")

    def test_every_deploy_puts_the_edits_back_and_a_release_leaves_them_out(self):
        flat_edit = {"file": self.FLAT, "find": "flat = yes", "replace": "mine = yes"}
        self.edits.write_text(json.dumps([EDIT, flat_edit]), encoding="utf-8")
        for _ in range(2):
            run = self.deploy("--apply")
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("in 2 of the deployed files", run.stdout)
            self.assertEqual(self.shipped(ON_ACTIONS), EDITED)
            self.assertEqual(self.shipped(self.FLAT), "f = {\n\tmine = yes\n}\n")
        run = self.deploy("--apply", "--release")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(self.shipped(ON_ACTIONS), SCRIPT)
        self.assertEqual(self.shipped(self.FLAT), "f = {\n\tflat = yes\n}\n")
        self.assertTrue(self.edits.exists())
        self.assertEqual(self.shipped("localization/german/a_l_german.yml"), "l_german:\n")

    def test_without_a_list_the_deploy_is_as_before(self):
        run = self.deploy("--apply")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn("local edits", run.stdout)
        self.assertEqual(self.shipped(ON_ACTIONS), SCRIPT)

    def test_an_edit_that_no_longer_fits_copies_nothing(self):
        self.edits.write_text(json.dumps([{**EDIT, "find": "gone = yes"}]), encoding="utf-8")
        run = self.deploy("--apply")
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("`gone = yes` is there 0 times", run.stderr)
        self.assertEqual(list(self.target.iterdir()), [])

    STARTS = {"1946": "late_start_1946", "2026": "modern_start_2026"}

    def add_the_starts(self):
        """The starts' builders as deploy.sh calls them: stand-ins for all but the refusal. {year: its folder}"""
        for year, companion in self.STARTS.items():
            self.put(self.repo / f"companions/{companion}/tools/build_mod.py",
                     "import pathlib, sys\n"
                     "out, flag, into = sys.argv[1:]\n"
                     "assert flag == '--into'\n"
                     "if (pathlib.Path(into) / 'save.v3').exists(): sys.exit('not this mod')\n"
                     "(pathlib.Path(out) / 'common').mkdir(parents=True, exist_ok=True)\n"
                     f"(pathlib.Path(out) / 'common/s.txt').write_text('start = {year}')\n")
        return {year: self.target.parent / f"TE_{year}Start" for year in self.STARTS}

    def test_the_starts_go_beside_the_main_mod(self):
        starts = self.add_the_starts()
        run = self.deploy()
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout.count("common/s.txt"), len(starts))
        for start in starts.values():
            self.assertFalse(start.exists())
            self.put(start / "common/gone.txt", "old")
        run = self.deploy("--apply")
        self.assertEqual(run.returncode, 0, run.stderr)
        for year, start in starts.items():
            self.assertEqual([path.name for path in (start / "common").iterdir()], ["s.txt"])
            self.assertEqual((start / "common/s.txt").read_text(encoding="utf-8"), f"start = {year}")
        self.assertFalse((self.target / "companions").exists())

    def test_a_folder_in_a_starts_place_stops_the_deploy(self):
        starts = self.add_the_starts()
        for year, start in starts.items():
            with self.subTest(year):
                self.put(start / "save.v3", "x")
                run = self.deploy("--apply")
                self.assertNotEqual(run.returncode, 0)
                self.assertTrue((start / "save.v3").exists())
                self.assertEqual(list(self.target.iterdir()), [])
                (start / "save.v3").unlink()


if __name__ == "__main__":
    unittest.main()
