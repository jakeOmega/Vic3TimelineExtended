"""Unit tests for long_tooltip_audit (#1213).

Each fixture is a throwaway mod tree: a vanilla loc snapshot, English loc and
one or two `.gui` files. The crux is the rendered length (splices expanded,
a `GetCustom` its entry's longest branch, a concept its name, each other
`[...]` and icons one character, format codes none), which references count
(`text`, `tooltip`, `Localize`, `SelectLocalization`), what counts as a How
section, the tagged suppression, stale tags included, and the backlog.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import tempfile
import unittest
from unittest import mock

from long_tooltip_audit import (
    CHECK, REPORT_PATH, THRESHOLD, audit, main, regenerate, rendered_length, rendered_text,
)

LONG = "x" * (THRESHOLD + 1)


def _write(root: str, rel: str, text: str) -> None:
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig") as fh:
        fh.write(text)


class _Fixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        os.makedirs(os.path.join(self.root, "vanilla_parsed"))
        with open(os.path.join(self.root, "vanilla_parsed", "localization_english.json"),
                  "w", encoding="utf-8") as fh:
            json.dump({"VANILLA_WORD": "Grain", "VANILLA_LONG": LONG}, fh)

    def loc(self, *lines: str, name: str = "te_test_l_english.yml", folder: str = "") -> None:
        rel = os.path.join("localization", "english", folder, name)
        _write(self.root, rel, "l_english:\n" + "".join(f" {line}\n" for line in lines))

    def gui(self, body: str, name: str = "te_test.gui") -> None:
        _write(self.root, f"gui/{name}", body)

    def keys(self, result=None):
        result = result or audit(self.root)
        return [f.key for f in result.flags]


class RenderedLengthTests(unittest.TestCase):
    def lookup(self, key):
        return {"inner": "abc", "loop": "$loop$"}.get(key)

    def test_plain_text_and_newline(self):
        self.assertEqual(rendered_length("ab\\ncd", self.lookup), 5)

    def test_splice_is_expanded_and_unknown_param_is_one(self):
        self.assertEqual(rendered_length("$inner$ $VALUE$", self.lookup), 5)

    def test_brackets_and_icons_count_one_each(self):
        self.assertEqual(rendered_length("[GetPlayer.GetName] @oil! x", self.lookup), 5)
        self.assertEqual(rendered_length("[Select( [A], 'b' )]", self.lookup), 1)

    def test_format_codes_count_none(self):
        self.assertEqual(rendered_length("#b Bold#! #tooltippable;tooltip:[x],k Word#!", self.lookup),
                         len("Bold Word"))

    def test_escaped_quote_is_one(self):
        self.assertEqual(rendered_text('say \\"hi\\"', self.lookup), 'say "hi"')

    def test_recursive_splice_terminates(self):
        self.assertLess(rendered_length("$loop$", self.lookup), 20)


class FlagTests(_Fixture):
    def test_long_tooltip_is_flagged_with_file_and_length(self):
        self.loc(f'te_long_tt:0 "{LONG}"', 'te_short_tt:0 "short"')
        self.gui('widget = {\n\ttooltip = "te_long_tt"\n\ttextbox = { text = "te_short_tt" }\n}\n')
        r = audit(self.root)
        self.assertEqual([(f.key, f.length, f.gui_files) for f in r.flags],
                         [("te_long_tt", THRESHOLD + 1, ["gui/te_test.gui"])])
        self.assertEqual(r.flags[0].loc_line, 2)
        self.assertEqual(len(r.failing), 1)

    def test_at_threshold_passes(self):
        self.loc(f'te_tt:0 "{"x" * THRESHOLD}"')
        self.gui('widget = { tooltip = "te_tt" }\n')
        self.assertEqual(self.keys(), [])

    def test_threshold_argument(self):
        self.loc('te_tt:0 "0123456789"')
        self.gui('widget = { tooltip = "te_tt" }\n')
        self.assertEqual(self.keys(audit(self.root, threshold=5)), ["te_tt"])

    def test_splice_counts_toward_length(self):
        self.loc('te_tt:0 "Intro: $VANILLA_LONG$"')
        self.gui('widget = { tooltip = "te_tt" }\n')
        self.assertEqual(self.keys(), ["te_tt"])

    def test_localize_and_select_localization_arguments_count(self):
        self.loc(f'te_a:0 "{LONG}"', f'te_b:0 "{LONG}"', f'te_c:0 "{LONG}"')
        self.gui('widget = {\n'
                 '\ttooltip = "[Localize(\'te_a\')]"\n'
                 '\ttext = "[SelectLocalization( GetScriptedGui(\'te_x\').IsShown( GuiScope.End ), \'te_b\', \'te_c\' )]"\n'
                 '}\n')
        self.assertEqual(self.keys(), ["te_a", "te_b", "te_c"])

    def test_vanilla_key_and_unreferenced_key_are_not_flagged(self):
        self.loc(f'te_unused_here:0 "{LONG}"')
        self.gui('widget = { tooltip = "VANILLA_LONG" }\n')
        self.assertEqual(self.keys(), [])

    def test_debug_gui_is_skipped(self):
        self.loc(f'te_tt:0 "{LONG}"')
        self.gui('widget = { tooltip = "te_tt" }\n', name="te_debug_panel.gui")
        self.gui('widget = { }\n')
        self.assertEqual(self.keys(), [])

    def test_te_unused_is_not_read_and_replace_wins(self):
        self.loc(f'te_tt:0 "{LONG}"', name="te_unused_l_english.yml")
        self.loc('te_r:0 "short"')
        self.loc(f'te_r:0 "{LONG}"', name="override_l_english.yml", folder="replace")
        self.gui('widget = { tooltip = "te_tt" tooltip = "te_r" }\n')
        self.assertEqual(self.keys(), ["te_r"])


class HowSectionTests(_Fixture):
    def setUp(self):
        super().setUp()
        self.loc(f'te_rule:0 "{LONG}"', f'te_tax_how_rule:0 "{LONG}"')

    def test_how_toggle_excludes(self):
        self.gui('flowcontainer = {\n'
                 '\tvisible = "[GetVariableSystem.Exists(\'te_x_how_open\')]"\n'
                 '\ttextbox = { text = "te_rule" }\n'
                 '}\n')
        self.assertEqual(self.keys(), [])

    def test_the_show_more_arrow_is_not_a_how_section(self):
        self.gui('widget = {\n'
                 '\tvisible = "[Not(GetVariableSystem.Exists(\'te_x_how_open\'))]"\n'
                 '\ttooltip = "te_rule"\n'
                 '}\n')
        self.assertEqual(self.keys(), ["te_rule"])

    def test_how_or_help_named_type_excludes(self):
        self.gui('types t {\n'
                 '\ttype te_x_help_topic = flowcontainer { textbox = { text = "te_rule" } }\n'
                 '}\n')
        self.assertEqual(self.keys(), [])

    def test_how_named_key_is_excluded_anywhere(self):
        self.gui('widget = { tooltip = "te_tax_how_rule" }\n')
        self.assertEqual(self.keys(), [])

    def test_a_key_also_used_live_is_flagged(self):
        self.gui('types t {\n'
                 '\ttype te_x_sec_how = flowcontainer { textbox = { text = "te_rule" } }\n'
                 '}\n'
                 'widget = { tooltip = "te_rule" }\n')
        self.assertEqual(self.keys(), ["te_rule"])


class SuppressionTests(_Fixture):
    def test_tag_on_the_loc_line_exempts(self):
        self.loc(f'te_tt:0 "{LONG}" # REVIEWED 2026-10-27 ({CHECK}): a reference card')
        self.gui('widget = { tooltip = "te_tt" }\n')
        r = audit(self.root)
        self.assertEqual(len(r.flags), 1)
        self.assertEqual(r.flags[0].exemption, {"date": "2026-10-27", "tag": CHECK, "rationale": "a reference card"})
        self.assertEqual(len(r.failing), 0)

    def test_stale_tag_fails(self):
        self.loc(f'te_tt:0 "short" # REVIEWED 2026-10-27 ({CHECK}): was long')
        self.gui('widget = { tooltip = "te_tt" }\n')
        r = audit(self.root)
        self.assertEqual([(t.key, t.line) for t in r.stale], [("te_tt", 2)])
        self.assertEqual(len(r.failing), 1)

    def test_tag_for_another_check_does_not_exempt(self):
        self.loc(f'te_tt:0 "{LONG}" # REVIEWED 2026-10-27 (loc_script_value): other')
        self.gui('widget = { tooltip = "te_tt" }\n')
        r = audit(self.root)
        self.assertIsNone(r.flags[0].exemption)
        self.assertEqual(r.stale, [])

    def test_tag_on_an_overridden_copy_is_stale(self):
        self.loc(f'te_tt:0 "{LONG}" # REVIEWED 2026-10-27 ({CHECK}): first copy', name="a_l_english.yml")
        self.loc(f'te_tt:0 "{LONG}"', name="b_l_english.yml")
        self.gui('widget = { tooltip = "te_tt" }\n')
        r = audit(self.root)
        self.assertIsNone(r.flags[0].exemption)
        self.assertEqual(len(r.stale), 1)


class CliTests(_Fixture):
    def test_strict_exit_codes_and_report(self):
        self.loc(f'te_tt:0 "{LONG}"')
        self.gui('widget = { tooltip = "te_tt" }\n')
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["--strict", "--mod-path", self.root]), 1)
        self.assertIn("`te_tt`", out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--mod-path", self.root]), 0)
            self.assertEqual(main(["--strict", "--mod-path", self.root, "--threshold", "999"]), 0)

    def test_regenerate_writes_the_report(self):
        self.loc(f'te_tt:0 "{LONG}"')
        self.gui('widget = { tooltip = "te_tt" }\n')
        with mock.patch("path_constants.mod_path", self.root):
            summary = regenerate(None)
        self.assertEqual((summary["unreviewed"], summary["total_flags"]), (1, 1))
        with open(os.path.join(self.root, REPORT_PATH), encoding="utf-8") as fh:
            self.assertIn("| 501 | `te_tt` |", fh.read())

    def test_missing_snapshot_raises(self):
        os.remove(os.path.join(self.root, "vanilla_parsed", "localization_english.json"))
        self.loc('te_tt:0 "x"')
        self.gui('widget = { tooltip = "te_tt" }\n')
        with self.assertRaises(FileNotFoundError):
            audit(self.root)


class RepoTests(unittest.TestCase):
    def test_runs_over_the_mod(self):
        from path_constants import mod_path
        result = audit(mod_path)
        self.assertGreater(result.gui_files_scanned, 20)
        self.assertGreater(result.keys_measured, 1000)

    def test_post_load_roster(self):
        from scripts.analysis.check_post_load_rosters import extract_rosters
        root = os.path.dirname(os.path.abspath(__file__))
        self.assertIn("long_tooltip_audit", extract_rosters(
            os.path.join(root, "server", "post_load.py"))["POST_LOAD_AUDITS"])

    def test_the_mod_has_no_failing_flag(self):
        # CI runs it --strict (#1213): every flag is fixed, carries its
        # check-tagged REVIEWED comment or is in the backlog at no more than
        # its recorded length (#2293), and no tag or backlog entry is stale.
        from path_constants import mod_path
        result = audit(mod_path)
        self.assertEqual(result.unreviewed, [])
        self.assertEqual(result.stale, [])
        self.assertEqual(result.stale_backlog, [])

    def test_ci_runs_it_strict(self):
        import audit_registry  # CI runs the registry's audits (scripts/run_audits.py)
        self.assertEqual(audit_registry.get("long_tooltip_audit").command,
                         "python3 long_tooltip_audit.py --strict")


if __name__ == "__main__":
    unittest.main()


class CustomLocTests(_Fixture):
    """#2293: a GetCustom is its entry's longest branch, a concept its name."""

    CUSTOM = (
        "# a comment with localization_key = te_not_a_branch\n"
        "te_status = {\n\ttype = country\n"
        "\ttext = {\n\t\ttrigger = { always = yes }\n\t\tlocalization_key = te_status_short\n\t}\n"
        "\ttext = {\n\t\tlocalization_key = te_status_long\n\t}\n"
        "}\n"
        "te_outer = {\n\ttype = country\n\ttext = {\n\t\tlocalization_key = te_outer_line\n\t}\n}\n"
        "te_loop = {\n\ttype = country\n\ttext = {\n\t\tlocalization_key = te_loop_line\n\t}\n}\n"
    )

    def custom(self, text: str = CUSTOM) -> None:
        _write(self.root, "common/customizable_localization/te_test_custom_loc.txt", text)

    def render(self, value: str, **loc: str):
        import long_tooltip_audit as lta
        from pathlib import Path
        custom = lta.load_custom_loc(Path(self.root))
        via: list = []
        return lta.rendered_text(value, loc.get, custom, via), via

    def test_entries_and_their_keys_are_read(self):
        self.custom()
        import long_tooltip_audit as lta
        from pathlib import Path
        self.assertEqual(lta.load_custom_loc(Path(self.root))["te_status"],
                         ["te_status_short", "te_status_long"])

    def test_the_longest_branch_counts_and_is_named(self):
        self.custom()
        text, via = self.render("A [Country.GetCustom('te_status')] B [ROOT.GetCountry.GetName]",
                                te_status_short="no", te_status_long="#b a long line#!")
        self.assertEqual(text, "A a long line B \x01")
        self.assertEqual(via, [(11, ["te_status", "te_status_long"])])

    def test_a_nested_entry_is_followed_and_named(self):
        self.custom()
        text, via = self.render("[SCOPE.sCountry('who').GetCustom('te_outer')]",
                                te_outer_line="Now: [Country.GetCustom('te_status')]",
                                te_status_short="no", te_status_long="yes, at length")
        self.assertEqual(text, "Now: yes, at length")
        self.assertEqual(via, [(19, ["te_outer", "te_outer_line", "te_status", "te_status_long"])])

    def test_an_unknown_entry_and_a_self_reference_count_one(self):
        self.custom()
        text, _ = self.render("[Country.GetCustom('vanilla_entry')]")
        self.assertEqual(text, "\x01")
        text, _ = self.render("[Country.GetCustom('te_loop')]", te_loop_line="x[Country.GetCustom('te_loop')]")
        self.assertLess(len(text), 20)

    def test_a_concept_counts_as_its_name_or_label(self):
        text, _ = self.render("[concept_te_x] and [Concept('concept_te_x', 'a label')] and "
                              "[Concept('concept_te_x','$word$')] and [concept_unknown]",
                              concept_te_x="The Name", word="Grain")
        self.assertEqual(text, "The Name and a label and Grain and \x01")

    def test_without_custom_every_bracket_is_one(self):
        # modifier_name_audit's measure
        self.assertEqual(rendered_text("[concept_te_x] [Country.GetCustom('te_status')]",
                                       {"concept_te_x": "The Name"}.get), "\x01 \x01")

    def test_a_hover_long_only_by_its_custom_loc_is_flagged_with_the_branch(self):
        self.custom()
        self.loc('te_tt:0 "Status: [Country.GetCustom(\'te_status\')]"',
                 'te_status_short:0 "fine"', f'te_status_long:0 "{LONG}"')
        self.gui('widget = { tooltip = "te_tt" }\n')
        result = audit(self.root)
        self.assertEqual(self.keys(result), ["te_tt"])
        self.assertEqual(result.flags[0].via, [(THRESHOLD + 1, ["te_status", "te_status_long"])])
        self.assertIn("`te_status → te_status_long` (501)", __import__("long_tooltip_audit").render_report(result))


class BacklogTests(_Fixture):
    def backlog(self, **keys: int) -> None:
        path = os.path.join(self.root, "docs", "audits", "long_tooltip_backlog.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"keys": keys}, fh)

    def read_backlog(self) -> dict:
        with open(os.path.join(self.root, "docs", "audits", "long_tooltip_backlog.json"), encoding="utf-8") as fh:
            return json.load(fh)["keys"]

    def one_long_key(self, extra: str = "", tag: str = "") -> None:
        self.loc(f'te_tt:0 "{LONG}{extra}"{tag}', 'te_ok:0 "short"')
        self.gui('widget = { tooltip = "te_tt" }\nwidget = { tooltip = "te_ok" }\n')

    def test_a_listed_key_passes_while_no_longer_than_recorded(self):
        self.one_long_key()
        self.backlog(te_tt=THRESHOLD + 1)
        result = audit(self.root)
        self.assertEqual([f.key for f in result.backlog], ["te_tt"])
        self.assertFalse(result.failed)

    def test_a_listed_key_that_grew_fails(self):
        self.one_long_key(extra="more")
        self.backlog(te_tt=THRESHOLD + 1)
        result = audit(self.root)
        self.assertEqual([f.key for f in result.unreviewed], ["te_tt"])
        self.assertTrue(result.failed)

    def test_an_entry_for_a_short_missing_or_tagged_key_is_stale(self):
        self.one_long_key(tag=f" # REVIEWED 2026-12-18 ({CHECK}): a card on purpose")
        self.backlog(te_tt=900, te_ok=900, te_gone=900)
        result = audit(self.root)
        self.assertEqual(result.stale_backlog, ["te_gone", "te_ok", "te_tt"])
        self.assertTrue(result.failed)
        self.assertEqual(result.stale, [])  # the tag itself does its work

    def test_prune_drops_stale_entries_and_lowers_lengths(self):
        self.one_long_key()
        self.backlog(te_tt=900, te_ok=900)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["--mod-path", self.root, "--prune-backlog", "--strict"]), 0)
        self.assertIn("1 entries dropped, 1 lengths lowered", out.getvalue())
        self.assertEqual(self.read_backlog(), {"te_tt": THRESHOLD + 1})

    def test_prune_never_adds_or_raises(self):
        self.one_long_key(extra="more")
        self.backlog(te_tt=THRESHOLD + 1)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--mod-path", self.root, "--prune-backlog", "--strict"]), 1)
        self.assertEqual(self.read_backlog(), {"te_tt": THRESHOLD + 1})
