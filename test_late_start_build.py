"""companions/late_start_1946/tools/build_mod.py: the mod folder it writes has every key in every language."""

import importlib.util
import os
import re
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(REPO, "companions", "late_start_1946")
sys.path.insert(0, os.path.join(REPO, "scripts", "i18n"))

import translate_loc  # noqa: E402

_spec = importlib.util.spec_from_file_location("late_start_build_mod", os.path.join(MOD, "tools", "build_mod.py"))
build_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build_mod)


def _keys(folder):
    keys = set()
    for path, _, names in os.walk(folder):
        for name in names:
            with open(os.path.join(path, name), encoding="utf-8-sig") as fh:
                keys.update(re.findall(r"^\s+([\w.\-']+):\d*\s*\"", fh.read(), re.M))
    return keys


class BuildModTests(unittest.TestCase):
    def test_every_language_has_every_key(self):
        with tempfile.TemporaryDirectory() as out:
            build_mod.build(out)
            english = _keys(os.path.join(out, "localization", "english"))
            self.assertGreater(len(english), 1000)
            for language in build_mod.loc.LANGUAGES:
                with self.subTest(language=language):
                    folder = os.path.join(out, "localization", language)
                    keys = _keys(folder)
                    # German also declines the names of countries.
                    forms = {k for k in keys - english
                             if k.rpartition("_")[0] in english
                             and k.rpartition("_")[2] in translate_loc.country_forms(language)}
                    self.assertEqual(keys - forms, english)
                    self.assertEqual(bool(forms), bool(translate_loc.country_forms(language)))
                    for path, _, names in os.walk(folder):
                        for name in names:
                            self.assertTrue(name.endswith(f"_l_{language}.yml"), name)
                            with open(os.path.join(path, name), "rb") as fh:
                                self.assertTrue(fh.read().startswith(b"\xef\xbb\xbfl_" + language.encode() + b":"), name)

    def test_it_ships_what_the_game_reads_and_nothing_else(self):
        with tempfile.TemporaryDirectory() as out:
            build_mod.build(out)
            self.assertEqual(sorted(os.listdir(out)), sorted((*build_mod.SHIPPED, build_mod.THUMBNAIL)))

    def test_a_second_build_removes_what_is_gone(self):
        with tempfile.TemporaryDirectory() as out:
            build_mod.build(out)
            for rel in ("common/old.txt", "localization/german/te_old_l_german.yml"):
                with open(os.path.join(out, rel), "w", encoding="utf-8") as fh:
                    fh.write("x")
            build_mod.build(out)
            self.assertFalse(os.path.exists(os.path.join(out, "common", "old.txt")))
            self.assertFalse(os.path.exists(os.path.join(out, "localization", "german", "te_old_l_german.yml")))

    def test_it_refuses_a_folder_that_is_not_the_mod(self):
        with tempfile.TemporaryDirectory() as out:
            keep = os.path.join(out, "save.v3")
            with open(keep, "w", encoding="utf-8") as fh:
                fh.write("x")
            with self.assertRaises(build_mod.BuildError):
                build_mod.build(out)
            self.assertTrue(os.path.exists(keep))
            stage = os.path.join(out, "stage")
            self.assertEqual(build_mod.main([stage, "--into", out]), 1)
            self.assertFalse(os.path.exists(stage))


if __name__ == "__main__":
    unittest.main()
