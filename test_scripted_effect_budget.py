"""The scripted-effect budget (scripts/analysis/scripted_effect_budget.py).

The game hangs while loading once vanilla and every loaded mod together define about 8,190 scripted effects, and it
logs nothing (measured 2026-11-30, vanilla 1.15.2). These tests hold the counter to what the engine counts, the
figures the budget rests on to their sources, and the mod to its budget.
"""
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "scripts" / "analysis"))

import scripted_effect_budget as budget  # noqa: E402


class Counter(unittest.TestCase):
    def test_counts_top_level_definitions_only(self):
        text = (
            "﻿alpha = {\n"
            "\tif = {\n"
            "\t\tlimit = { beta = yes }\n"
            "\t\tgamma = { X = 1 }\n"
            "\t}\n"
            "}\n"
            "\n"
            "delta = { }\n"
            "epsilon={\n"
            "}\n"
        )
        self.assertEqual(budget.effect_names(text), ["alpha", "delta", "epsilon"])

    def test_a_brace_or_a_hash_in_a_comment_or_a_string_is_not_script(self):
        text = (
            "# not_an_effect = {\n"
            "one = {\n"
            '\tdebug_log = "a } stray brace, a # hash and hidden = { in a string"\n'
            "\tcustom_tooltip = key  # and } one in a comment\n"
            "}\n"
            "two = {\n"
            "}\n"
        )
        self.assertEqual(budget.effect_names(text), ["one", "two"])

    def test_a_block_that_extends_or_replaces_an_effect_adds_none(self):
        text = "INJECT:vanilla_effect = {\n}\nREPLACE:other = {\n}\nREPLACE_OR_CREATE:maybe_new = {\n}\nmine = {\n}\n"
        self.assertEqual(budget.effect_names(text), ["REPLACE_OR_CREATE:maybe_new", "mine"])

    def test_a_name_defined_twice_counts_once(self):
        by_file = {"a.txt": ["x", "y"], "b.txt": ["y", "z"]}
        self.assertEqual(budget.total(by_file), 3)

    def test_definitions_returns_each_body(self):
        defs = dict(budget.definitions("a = {\n\tb = { c = yes }\n}\nd = {\n}\n"))
        self.assertEqual(" ".join(defs["a"].split()), "b = { c = yes }")
        self.assertEqual(defs["d"].strip(), "")


class Families(unittest.TestCase):
    def test_bodies_that_differ_only_in_the_key_make_a_family(self):
        text = "".join(
            f"site_sync_{key} = {{\n\tset_variable = {{ name = held_{key} value = level_{key}_now }}\n"
            f"\tother_{key} = yes\n}}\n"
            for key in ("luna", "mars", "titan", "ceres"))
        text += "site_sync_odd = {\n\tset_variable = { name = held_odd value = 3 }\n}\n"
        self.assertEqual(budget.families(text), [("site_sync_", 4, len("set_variable = { name = held_@ value = "
                                                                       "level_@_now } other_@ = yes".split()))])

    def test_fewer_members_than_asked_is_no_family(self):
        text = "".join(f"x_{key} = {{\n\ty_{key} = yes\n}}\n" for key in ("aa", "bb", "cc"))
        self.assertEqual(budget.families(text), [])
        self.assertEqual(budget.families(text, at_least=3), [("x_", 3, 3)])


class Figures(unittest.TestCase):
    def test_the_measured_totals_are_one_apart(self):
        self.assertEqual(budget.MEASURED_HANGS, budget.MEASURED_LOADS + 1)

    def test_the_budget_is_what_loads_less_everyone_elses_share(self):
        self.assertEqual(
            budget.mod_budget(),
            budget.MEASURED_LOADS - budget.VANILLA_EFFECTS - budget.HARNESS_SLOTS_AND_FIXED
            - budget.HARNESS_SETUPS - budget.OTHER_MODS)
        self.assertGreater(budget.OTHER_MODS, 0)
        self.assertGreater(budget.HARNESS_SETUPS, 0)

    def test_the_harness_figure_is_what_its_overlay_writes(self):
        """The QA overlay's own effects (its spare setup slots, the pad and the revision line), and one more for
        each setup named at `start`: the measurements were taken with two."""
        from game_qa import overlay

        fixed = budget.effect_names(overlay._effects_text({}, {}, 0))
        self.assertEqual(len(fixed), budget.HARNESS_SLOTS_AND_FIXED)
        self.assertEqual(len(fixed), overlay.SLOT_COUNT + 2)
        two = budget.effect_names(overlay._effects_text({"one": "always = yes", "two": "always = yes"}, {}, 0))
        self.assertEqual(len(two), budget.HARNESS_SLOTS_AND_FIXED + 2)
        # A setup added to a running game fills a spare slot: no new effect.
        added = budget.effect_names(overlay._effects_text({}, {"late": (0, "always = yes")}, 1))
        self.assertEqual(len(added), budget.HARNESS_SLOTS_AND_FIXED)

    def test_vanillas_count_where_the_game_is_installed(self):
        """Skipped where there is no game (CI). After a vanilla patch this is what says to re-count: set
        VANILLA_EFFECTS and VANILLA_VERSION to what it prints, and the budget follows."""
        import path_constants

        # base_game_path is the install folder; the script is in its game/ subfolder.
        install = Path(path_constants.base_game_path)
        game = next((g for g in (install / "game", install) if (g / budget.EFFECTS_DIR).is_dir()), None)
        if game is None:
            self.skipTest("no Victoria 3 install on this machine")
        counted = budget.total(budget.count_tree(game))
        self.assertEqual(
            counted, budget.VANILLA_EFFECTS,
            f"vanilla defines {counted} scripted effects, not {budget.VANILLA_EFFECTS}: update VANILLA_EFFECTS "
            f"and VANILLA_VERSION in scripts/analysis/scripted_effect_budget.py")


class TheMod(unittest.TestCase):
    def test_the_mod_is_within_its_budget(self):
        by_file = budget.count_tree(REPO)
        self.assertTrue(by_file, "no scripted-effects files were found: the count would pass on nothing")
        count = budget.total(by_file)
        self.assertLessEqual(count, budget.mod_budget(), budget.report(by_file) + "\n\n" + budget.FIX)

    def test_the_check_fails_over_budget_and_says_how_to_free_room(self):
        import contextlib
        import io
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / budget.EFFECTS_DIR
            folder.mkdir(parents=True)
            over = budget.mod_budget() + 1
            (folder / "many.txt").write_text(
                "﻿" + "".join(f"dummy_{n} = {{\n}}\n" for n in range(over)), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = budget.main(["--root", tmp, "--check"])
            self.assertEqual(code, 1)
            self.assertIn("1 over the budget", out.getvalue())
            self.assertIn("parameter", out.getvalue())
            (folder / "many.txt").write_text(
                "﻿" + "".join(f"dummy_{n} = {{\n}}\n" for n in range(over - 1)), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(budget.main(["--root", tmp, "--check"]), 0)

    def test_an_empty_tree_is_an_error_not_a_pass(self):
        import contextlib
        import io
        import tempfile

        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(budget.main(["--root", tmp, "--check"]), 1)


if __name__ == "__main__":
    unittest.main()
