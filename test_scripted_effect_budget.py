"""The scripted-effect budget (scripts/analysis/scripted_effect_budget.py).

A player's game hangs while loading once vanilla and every loaded mod together define more than about 8,189 scripted
effects: vanilla 1.15.2 (2026-11-30) and vanilla 1.15.3 (2026-12-11, the owner's launches) alike. QA-harness launches
past it on 1.15.3 sometimes load and sometimes hang (#2554), so only a player's launch shows it. These tests hold the
counter to what the engine counts, the figures to their sources, the report to the line, and the mod to its budget.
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
    def test_the_line_a_players_game_hangs_at(self):
        """1.15.2 (2026-11-30, dummies): 8,189 loaded, 8,190 hung. 1.15.3 (2026-12-11, the owner's launches): 8,184
        loaded, 8,200 hung, which brackets the same line."""
        self.assertEqual((budget.PLAYER_LOADS, budget.PLAYER_HANGS, budget.PLAYER_ON), (8189, 8190, "1.15.3"))
        self.assertLessEqual(8184, budget.PLAYER_LOADS)
        self.assertLess(budget.PLAYER_HANGS, 8200 + 1)

    def test_the_harness_measurement_is_its_own(self):
        """#2237: harness launches on 1.15.3 loaded up to 70,000; game_qa refuses past it. No total past which they
        always hang is known (one hung at 8,199, #2554), so MEASURED_HANGS stays None. It is not the budget's line."""
        self.assertEqual((budget.MEASURED_ON, budget.MEASURED_LOADS), ("1.15.3", 70000))
        self.assertIsNone(budget.MEASURED_HANGS)
        self.assertGreater(budget.MEASURED_LOADS, budget.PLAYER_HANGS)

    def test_the_1_15_2_figures_are_kept(self):
        self.assertEqual((budget.LOADED_ON_1_15_2, budget.HUNG_ON_1_15_2), (8189, 8190))

    def test_the_budget_is_the_line_less_vanilla_and_the_reserve(self):
        self.assertEqual(budget.mod_budget(), budget.PLAYER_LOADS - budget.VANILLA_EFFECTS - budget.OTHER_MODS)

    def test_the_reserve_is_the_owners(self):
        """2026-11-30: about 500 left for other mods "seems reasonable for now"; #2200 set 450."""
        self.assertEqual(budget.OTHER_MODS, 450)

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


class Report(unittest.TestCase):
    def by_file(self, count):
        return {"many.txt": ["e%05d" % n for n in range(count)]}

    def test_it_gives_the_line_and_says_a_harness_load_proves_nothing(self):
        text = budget.report(self.by_file(10))
        self.assertIn(f"more than {budget.PLAYER_LOADS:,} scripted effects", text)
        self.assertIn("harness load proves nothing", text)
        self.assertNotIn("None", text)

    def test_past_the_line_it_says_a_players_game_will_not_load(self):
        at_the_line = budget.PLAYER_LOADS - budget.VANILLA_EFFECTS
        self.assertNotIn("will not finish loading", budget.report(self.by_file(at_the_line)))
        past = budget.report(self.by_file(at_the_line + 1))
        self.assertIn("will not finish loading", past)
        self.assertIn(f"define {budget.PLAYER_LOADS + 1:,}", past)

    def test_the_fix_names_the_hang_and_how_to_free_room(self):
        self.assertIn("never finishes loading", budget.FIX)
        self.assertIn("--families", budget.FIX)
        self.assertIn("parameter", budget.FIX)


class TheMod(unittest.TestCase):
    """The mod as a player's game gets it: deploy.sh writes each one-caller effect into its caller, so the repo's own
    count, about 1,300 higher, says nothing about the line."""

    @classmethod
    def setUpClass(cls):
        cls.source = budget.total(budget.count_tree(REPO))
        cls.by_file = budget.deployed_tree(REPO)   # about 20 s, so once for the class
        cls.count = budget.total(cls.by_file)

    def test_vanilla_and_the_mod_load_in_a_players_game(self):
        self.assertLessEqual(self.count + budget.VANILLA_EFFECTS, budget.PLAYER_LOADS, budget.FIX)

    def test_the_mod_is_within_its_budget(self):
        self.assertTrue(self.count, "no scripted effects were found: the count would pass on nothing")
        self.assertLessEqual(self.count, budget.mod_budget(),
                             budget.report(self.by_file, source=self.source) + "\n\n" + budget.FIX)

    def test_the_deploy_ships_what_was_counted(self):
        """The count holds only while deploy.sh runs the flattener and stops when it fails."""
        self.assertLess(self.count, self.source)
        deploy = (REPO / "scripts" / "deploy.sh").read_text(encoding="utf-8")
        self.assertRegex(deploy, r"(?m)^set -\w*e")
        self.assertRegex(deploy, r'(?m)^FLAT_GEN="\$REPO_ROOT/scripts/flatten_scripted_effects\.py"')
        self.assertRegex(deploy, r'(?m)^FLAT_LIST="\$\(python3 "\$FLAT_GEN" ')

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
