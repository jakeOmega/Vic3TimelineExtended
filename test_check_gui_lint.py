"""scripts/analysis/check_gui_lint.py: what it flags, on a throwaway repository."""
import glob
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts", "analysis"))
import check_gui_lint as lint  # noqa: E402

BOM = "﻿"

BASE_GUI = BOM + """types base {
	type proven_row = flowcontainer {
		direction = vertical
		block "label" {}
		textbox = {
			text = "known_key"
			tooltip = "[GetScriptedGui('known_sgui').IsShown( GuiScope.End )]"
		}
		icon = { texture = "gfx/interface/vanilla_icon.dds" }
	}
}
"""

NEW_GUI = BOM + """types t {
	type te_plain_plot = widget {
		margin_left = 2
	}
	type te_new_row = proven_row {
		direction = vertical
		fancywidget = {}
		alignment_typo = left
		blockoverride "label" {}
		blockoverride "labl" {}
		textbox = {
			text = "missing_key"
			tooltip = "[GetScriptedGui('missing_sgui').IsShown( GuiScope.End )]"
		}
		textbox = { text = "[SelectLocalization( GetScriptedGui('known_sgui').IsShown( GuiScope.End ), 'known_key', 'gone_key' )]" }
		icon = { texture = "gfx/interface/nope.dds" }
		button = { onclick = "[GetVariableSystem.Toggle('te_new_details')]" }
		widget = { alpha = "[Select_float( GetVariableSystem.Exists('te_new_fade'), '(float)0.3', '(float)1' )]" }
		button = { onclick = "[GetVariableSystem.Toggle('te_new_fade')]" }
		widget = { datacontext = "[MarketPanel.GetMarket.GetOwner.GetJournalEntry('je_x')]" }
		widget = { datacontext = "[Market.AccessMarketCapital.AccessOwner.GetJournalEntry('je_x')]" }
		widget = { datacontext = "[MarketPanel.GetMarket.GetOwner]" }
		widget = { datacontext = "[GetPlayerJournalEntry('je_x')]" }
		button = { onclick = "[InformationPanelBar.OpenJournalEntryPanel(GetPlayerJournalEntry('je_x'))]" }
		button = { onclick = "[InformationPanelBar.OpenJournalEntryPanel(GetPlayerJournalEntry('je_x').AccessSelf)]" }
		widget = {
			size = { 400 84 }
			margin_right = 8
		}
		icon = { margin = { 2 2 } }
		widget = { size = { 480 [FixedPointToInt(TopScope.ScriptValue('height'))] } }
		widget = { position = { 0 [FixedPointToInt(TopScope.ScriptValue('rank'))] } }
		flowcontainer = { margin_right = 8 }
		textbox = { margin_left = 4 }
	}
"""

# Long strings above an unproven widget and property: their offsets in the
# string-collapsed text sit lines earlier than in the file (a widget at :520
# was reported at :356).
LINES_GUI = BOM + """types lines {
	type te_lines_row = flowcontainer {
		textbox = { text = "a long string of loc that the collapsed text drops entirely, one" }
		textbox = { text = "a long string of loc that the collapsed text drops entirely, two" }
		textbox = { text = "a long string of loc that the collapsed text drops entirely, three" }
		textbox = { text = "a long string of loc that the collapsed text drops entirely, four" }
		textbox = { text = "a long string of loc that the collapsed text drops entirely, five" }
		textbox = { tooltip = "a string that runs
over two lines" }
		lines_fancywidget = {}
		lines_typo_prop = left
	}
}
"""

INHERITED_GUI = BOM + """types inherited {
	type inherited_row = flowcontainer {
		widget = {
			margin_top = 5
		}
	}
}
"""


def _git(repo, *args):
    subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)


class LintTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        repo = cls.tmp.name
        for d in ("gui", "localization/english", "common/scripted_guis"):
            os.makedirs(os.path.join(repo, d))
        with open(os.path.join(repo, "gui", "base.gui"), "w", encoding="utf-8") as f:
            f.write(BASE_GUI)
        with open(os.path.join(repo, "gui", "inherited.gui"), "w", encoding="utf-8") as f:
            f.write(INHERITED_GUI)
        with open(os.path.join(repo, "localization", "english", "x_l_english.yml"), "w", encoding="utf-8-sig") as f:
            f.write('l_english:\n known_key: "Known"\n')
        with open(os.path.join(repo, "common", "scripted_guis", "s.txt"), "w", encoding="utf-8-sig") as f:
            f.write("known_sgui = {\n\tscope = country\n}\n")
        _git(repo, "init", "-q")
        _git(repo, "add", "-A")
        _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base")
        with open(os.path.join(repo, "gui", "new.gui"), "w", encoding="utf-8") as f:
            f.write(NEW_GUI)
        with open(os.path.join(repo, "gui", "inherited.gui"), "w", encoding="utf-8") as f:
            f.write(INHERITED_GUI.replace("margin_top = 5", "margin_top = 5\n\t\t\tsize = { 10 10 }"))
        with open(os.path.join(repo, "gui", "lines.gui"), "w", encoding="utf-8") as f:
            f.write(LINES_GUI)
        with open(os.path.join(repo, "gui", "clean.gui"), "w", encoding="utf-8") as f:
            f.write(BASE_GUI.replace("types base", "types clean").replace("proven_row", "clean_row"))
        linter = lint.Linter(repo, "HEAD")
        cls.changed = linter.changed_gui()
        for p in cls.changed:
            linter.lint_file(p)
        cls.findings = linter.findings

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def msgs(self, path, sev=None):
        return [m for s, p, _, m in self.findings if p == path and (sev is None or s == sev)]

    def test_untracked_files_are_linted(self):
        self.assertEqual(sorted(self.changed),
                         ["gui/clean.gui", "gui/inherited.gui", "gui/lines.gui", "gui/new.gui"])

    def test_clean_file_has_no_findings(self):
        self.assertEqual(self.msgs("gui/clean.gui"), [])

    def test_errors(self):
        errs = " | ".join(self.msgs("gui/new.gui", "ERROR"))
        self.assertIn("unclosed brace", errs)
        self.assertIn("'missing_key'", errs)
        self.assertIn("missing_sgui", errs)
        self.assertIn("'gone_key'", errs)
        self.assertNotIn("known_key", errs)
        self.assertNotIn("known_sgui", errs)
        # Both ways into another country's journal entry failed in game; a Country
        # datacontext and GetPlayerJournalEntry are fine.
        self.assertEqual(errs.count("another country's journal entry (.GetJournalEntry)"), 2)
        # A promote-only call as an argument fails at load (the map test strip,
        # 2026-11-05), and so does a const one ended with .AccessSelf (third
        # session); as a datacontext it is fine.
        self.assertEqual(errs.count("GetPlayerJournalEntry(...) is a promote only"), 1)
        self.assertEqual(errs.count("GetPlayerJournalEntry(...) is a const promote"), 1)

    def test_margin_on_plain_widget(self):
        # The engine logs "Property 'margin_right' not handled" for a plain
        # widget or icon (#633's history chart). Containers take margins.
        errs = [m for m in self.msgs("gui/new.gui", "ERROR") if "directly inside" in m]
        self.assertEqual(len(errs), 3, errs)
        self.assertTrue(any("'margin_left' directly inside widget" in m for m in errs))
        self.assertTrue(any("'margin_right' directly inside widget" in m for m in errs))
        self.assertTrue(any("'margin' directly inside icon" in m for m in errs))
        # Already on the base: inherited (vanilla's right_click_menu.gui), so a warning.
        self.assertEqual([m for m in self.msgs("gui/inherited.gui", "ERROR") if "directly inside" in m], [])
        self.assertEqual(len([m for m in self.msgs("gui/inherited.gui", "WARN") if "directly inside" in m]), 1)

    def test_a_second_equals_in_a_type_is_an_error(self):
        text = "types t {\n\ttype te_good = widget {\n\t}\n\ttype te_bad = widget = {\n\t}\n}\n"
        self.assertEqual(lint.doubled_type_equals(text), [(4, "te_bad")])

    def test_bare_vector_expressions_are_errors(self):
        errs = [m for m in self.msgs("gui/new.gui", "ERROR") if "brace vector" in m]
        self.assertEqual(len(errs), 2, errs)
        self.assertTrue(any("'size'" in m for m in errs))
        self.assertTrue(any("'position'" in m for m in errs))

    def test_vector_lint_accepts_literals_and_whole_vector_bindings(self):
        self.assertEqual(lint.bare_vector_expressions(
            'widget = { size = { 480 44 } position = { @x @y } }\n'
            'widget = { size = "[Window.GetSize]" position = "[Window.GetPosition]" }\n'
            'textbox = { raw_text = "size = { 0 [MyValue] }" }'), [])
        self.assertEqual(lint.bare_vector_expressions(
            "widget = {\nposition = {\n0 [Binding.Value]\n}\n}"), [(2, "position")])

    def test_unproven_warnings(self):
        warns = " | ".join(self.msgs("gui/new.gui", "WARN"))
        self.assertIn("'fancywidget'", warns)
        self.assertIn("'alignment_typo'", warns)
        self.assertIn('"labl"', warns)
        self.assertNotIn('"label"', warns)
        self.assertIn("gfx/interface/nope.dds", warns)
        self.assertNotIn("vanilla_icon", warns)
        self.assertIn("te_new_details should end _open", warns)
        self.assertNotIn("te_new_fade", warns, "a flag that fades, read by no visible, isn't a collapse flag")

    def test_unproven_warnings_name_their_own_line(self):
        lines = {m: ln for s, p, ln, m in self.findings if p == "gui/lines.gui" and s == "WARN"}
        widget = next(ln for m, ln in lines.items() if "'lines_fancywidget'" in m)
        prop = next(ln for m, ln in lines.items() if "'lines_typo_prop'" in m)
        self.assertEqual((widget, prop), (10, 11))

    def test_loc_args(self):
        self.assertEqual(lint.loc_args("Localize('te_tt_break')"), ["te_tt_break"])
        expr = ("SelectLocalization( EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('v'), "
                "'(CFixedPoint)1' ), 'key_a', 'key_b' )")
        self.assertEqual(lint.loc_args(expr), ["key_a", "key_b"])

    def test_loc_line_with_a_trailing_comment(self):
        """A loc line keeps its key with the long_tooltip exemption after it, and the
        comment is not part of the value (80 false 'in neither mod nor vanilla loc'
        errors on the ground-type hovers, 2026-11-21)."""
        m = lint.LOC_LINE.match(' k_tt:0 "a [b] \\"q\\" c" # REVIEWED 2026-11-21 (long_tooltip): why')
        self.assertEqual(m.groups(), ("k_tt", 'a [b] \\"q\\" c'))
        self.assertEqual(lint.LOC_LINE.match(' k:0 "plain"').groups(), ("k", "plain"))
        self.assertIsNone(lint.LOC_LINE.match(" # a comment line"))



class GlossaryLintTest(unittest.TestCase):
    """1.15 glossary links, in a .gui expression and in added loc, resolve
    against common/glossary/ and vanilla_parsed/common/glossary.json."""

    def test_glossary_links(self):
        with tempfile.TemporaryDirectory() as repo:
            files = {
                "gui/base.gui": BASE_GUI,
                "common/glossary/g.txt": BOM + "glossary_mod_entry = {}\n",
                "vanilla_parsed/common/glossary.json": '{"glossary_zaibatsu": ["=", {}]}',
                "localization/english/x_l_english.yml": BOM + 'l_english:\n known_key: "Known"\n',
            }
            for rel, text in files.items():
                os.makedirs(os.path.dirname(os.path.join(repo, rel)), exist_ok=True)
                with open(os.path.join(repo, rel), "w", encoding="utf-8") as f:
                    f.write(text)
            _git(repo, "init", "-q")
            _git(repo, "add", "-A")
            _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base")
            with open(os.path.join(repo, "gui", "g.gui"), "w", encoding="utf-8") as f:
                f.write(BOM + "types g {\n\ttype g_row = proven_row {\n"
                        "\t\ttextbox = { text = \"[Glossary('glossary_zaibatsu','zaibatsu')]\" }\n"
                        "\t\ttextbox = { text = \"[Glossary('glossary_gone','gone')]\" }\n"
                        "\t}\n}\n")
            with open(os.path.join(repo, "localization/english/x_l_english.yml"), "a", encoding="utf-8") as f:
                f.write(' k_ok: "[glossary_mod_entry] [Glossary(\'glossary_zaibatsu\',\'z\')]"\n'
                        ' k_bad: "[glossary_missing] [Glossary(\'glossary_absent\',\'a\')]"\n')
            linter = lint.Linter(repo, "HEAD")
            for p in linter.changed_gui():
                linter.lint_file(p)
            linter.lint_added_loc()
            errs = [m for s, _p, _ln, m in linter.findings if s == "ERROR" and "glossary" in m]
            self.assertEqual(sorted(errs), [
                "glossary entry glossary_gone is not defined",
                "k_bad: glossary entry glossary_absent is not defined",
                "k_bad: glossary entry glossary_missing is not defined",
            ])


class DefinitionRuleTest(unittest.TestCase):
    def test_merge_target_is_not_a_definition(self):
        # gui_reference_audit's rule (#1180): INJECT:/REPLACE: names resolve
        # only through their own definition; *_OR_CREATE: names define.
        with tempfile.TemporaryDirectory() as repo:
            os.makedirs(os.path.join(repo, "common", "scripted_guis"))
            with open(os.path.join(repo, "common", "scripted_guis", "s.txt"), "w", encoding="utf-8-sig") as f:
                f.write("real_sgui = {\n\tscope = country\n}\nINJECT:inject_only = { }\n"
                        "TRY_REPLACE:try_only = { }\nREPLACE_OR_CREATE:made = { }\n")
            linter = lint.Linter.__new__(lint.Linter)
            linter.repo = repo
            self.assertEqual(linter._top_level_keys("common/scripted_guis/**/*.txt"), {"real_sgui", "made"})


BOX_GUI = """types boxes {
	type te_flow_row = flowcontainer {
		direction = vertical
		vbox = {}
	}
	type te_toggle_row = hbox {
		spacing = 5
	}
	type te_panel = vbox {
		flowcontainer = {
			direction = vertical
			visible = "[Not(EqualTo_string(Law.GetGroup.GetKey, 'lawgroup_taxation'))]"
			hbox = {
				spacing = 5
			}
			te_toggle_row = {}
			textbox = { text = "x" }
			flowcontainer = {
				direction = horizontal
			}
			blockoverride "row" {
				hbox = {}
			}
		}
		vbox = {
			hbox = {}
		}
		te_flow_row = {
			hbox = {}
		}
	}
}
"""


class BoxInFlowcontainerTest(unittest.TestCase):
    def test_box_children_of_a_flowcontainer(self):
        # #1402's tax-law wrapper held vanilla 1.15's toggle hbox in a
        # flowcontainer, and the game overflowed its stack building it.
        text = lint.strip_comments(BOX_GUI)
        hits = lint.box_in_flowcontainer(text, lint.gui_type_bases(text))
        self.assertEqual(hits, [(4, "vbox", "vbox"), (13, "hbox", "hbox"), (16, "te_toggle_row", "hbox"),
                                (29, "hbox", "hbox")])

    def test_no_box_in_a_flowcontainer_in_the_repository(self):
        # The lint judges only the files a branch changes, and CI doesn't run it,
        # so this test is the gate over every .gui in the mod.
        repo = os.path.dirname(os.path.abspath(__file__))
        paths = sorted(glob.glob(os.path.join(repo, "gui", "**", "*.gui"), recursive=True))
        texts = {p: lint.strip_comments(lint._read(p)) for p in paths}
        bases = lint.gui_type_bases("\n".join(texts.values()))
        hits = [f"{os.path.relpath(p, repo)}:{ln}: {child} ({kind})"
                for p, text in texts.items() for ln, child, kind in lint.box_in_flowcontainer(text, bases)]
        self.assertEqual(hits, [])


GRID_GUI = """types grids {
	type te_card = flowcontainer {
		direction = vertical
		resizeparent = yes
	}
	type te_big_card = te_card {
		spacing = 2
	}
	type te_button = button {
		container = {
			resizeparent = yes
		}
	}
	type te_page = flowcontainer {
		dynamicgridbox = {
			datamodel = "[GetPlayer.MakeScope.GetList('x')]"
			item = {
				widget = {
					size = { 510 10 }
					resizeparent = yes
					te_card = {}
				}
			}
		}
		dynamicgridbox = {
			item = {
				te_big_card = {}
			}
		}
		dynamicgridbox = {
			item = {
				te_button = {}
			}
		}
		dynamicgridbox = {
			item = {
				flowcontainer = {
					container = { resizeparent = yes }
				}
			}
		}
	}
}
"""


class ResizeparentInGridTest(unittest.TestCase):
    def test_an_item_that_resizes_its_grid(self):
        # Private Actors' Markets page: the cards resized their grid in turn until the stack overflowed (2026-12-19).
        text = lint.strip_comments(GRID_GUI)
        resizing = lint.self_resizing_types(text)
        self.assertEqual(resizing, {"te_card"})
        self.assertEqual(lint.resizeparent_in_grid(text, lint.gui_type_bases(text), resizing),
                         [(20, "widget"), (27, "te_big_card")])

    def test_none_in_the_repository(self):
        texts = _every_gui_file()
        joined = "\n".join(texts.values())
        bases, resizing = lint.gui_type_bases(joined), lint.self_resizing_types(joined)
        self.assertEqual([f"{p}:{ln}: {name}" for p, text in texts.items()
                          for ln, name in lint.resizeparent_in_grid(text, bases, resizing)], [])


def _every_gui_file():
    repo = os.path.dirname(os.path.abspath(__file__))
    paths = sorted(glob.glob(os.path.join(repo, "gui", "**", "*.gui"), recursive=True))
    return {os.path.relpath(p, repo): lint.strip_comments(lint._read(p)) for p in paths}


class UndefinedConstantTest(unittest.TestCase):
    def test_a_constant_another_file_defines_is_found(self):
        # gui/00_te_bulk_build.gui copied vanilla's build list with `min_width = @panel_width` and
        # not the definition at the top of vanilla's file: "Malformed token: @panel_width" at every
        # load from 2026-12-13 to 2026-12-18.
        text = lint.strip_comments(
            "@mine = 10 # a comment naming @other\n"
            "types t {\n"
            "\ttype a = widget {\n"
            "\t\tsize = { @mine @panel_width }\n"
            "\t\tmin_width = @panel_width\n"
            '\t\ttooltip = "@money! in a string"\n'
            "\t}\n"
            "}\n")
        self.assertEqual(lint.undefined_constants(text), [(4, "@panel_width"), (5, "@panel_width")])

    def test_every_constant_is_defined_in_its_file(self):
        # The lint judges only the files a branch changes, so this is the gate over every .gui.
        hits = [f"{p}:{ln}: {name}" for p, text in _every_gui_file().items()
                for ln, name in lint.undefined_constants(text)]
        self.assertEqual(hits, [])


class FontMinimumTest(unittest.TestCase):
    def test_a_minimum_not_below_the_size_is_found(self):
        # The Demographics tab's name: fontsize = 10 with fontsize_min = 10 logged "Illegal Property
        # Value: 'fontsize_min' should be greater than 0 and less than 10" each time its strip was built.
        text = lint.strip_comments(
            'blockoverride "first_button" {\n'
            "\tfontsize = 10\n"
            "\tfontsize_min = 10\n"
            "}\n"
            "textbox = {\n"
            "\tfontsize_min = 12\n"
            "\ttextbox = { fontsize = 10 }\n"
            "\tfontsize = 17\n"
            "}\n"
            "textbox = { fontsize_min = 14 fontsize = 13 }\n"
            "textbox = { fontsize = 10 fontsize_min = 9 }\n")
        self.assertEqual(lint.font_minimum_not_below_size(text), [(3, 10, 10), (10, 13, 14)])

    def test_no_minimum_reaches_its_size_in_the_repository(self):
        hits = [f"{p}:{ln}: fontsize_min = {minimum} with fontsize = {size}" for p, text in _every_gui_file().items()
                for ln, size, minimum in lint.font_minimum_not_below_size(text)]
        self.assertEqual(hits, [])


class ConstPromoteAccessTest(unittest.TestCase):
    def test_const_promote_chained_to_access(self):
        text = ("a = \"[InformationPanelBar.OpenJournalEntryPanel(GetPlayerJournalEntry('je_x').AccessSelf)]\"\n"
                "b = \"[GetPlayerJournalEntry('je_x')]\"\n"
                "c = \"[InformationPanelBar.OpenJournalEntryPanel(JournalEntry.AccessSelf)]\"\n"
                "d = \"[GetPlayerJournalEntry('je_x').GetOwner.AccessSelf]\"\n"
                "e = \"[AccessPlayerJournalEntry('je_x').AccessSelf]\"\n"
                "f = \"[GetScriptedGui('s').Execute( GuiScope.End )]\"\n")
        self.assertEqual(lint.const_promote_access(text),
                         [(1, "GetPlayerJournalEntry", "AccessSelf"), (4, "GetPlayerJournalEntry", "AccessSelf")])

    def test_none_in_the_repository(self):
        # The engine drops such a callback at load; CI doesn't run the lint, so
        # this is the gate over every .gui in the mod.
        repo = os.path.dirname(os.path.abspath(__file__))
        paths = sorted(glob.glob(os.path.join(repo, "gui", "**", "*.gui"), recursive=True))
        hits = [f"{os.path.relpath(p, repo)}:{ln}: {name}.{step}" for p in paths
                for ln, name, step in lint.const_promote_access(lint.strip_comments(lint._read(p)))]
        self.assertEqual(hits, [])


class ConstMovementPromoteTest(unittest.TestCase):
    """A movement read out of a variable is const: the engine refused
    ScriptContainer.MakeScope.Var('te_pa_r_firm').GetPoliticalMovement.GetCountry at load ("Invalid promote
    'Var'(1) ... requires non const promote", then "failed reading property, at gui/te_pa_widgets.gui:7929";
    2026-12-02) and dropped the property. Its functions are fine there (the S3 session drew them)."""

    def test_a_variables_movement_chained_to_a_promote(self):
        text = ("a = \"[ScriptContainer.MakeScope.Var('te_pa_r_firm').GetPoliticalMovement.GetCountry]\"\n"
                "b = \"[ScriptContainer.MakeScope.Var('te_pa_r_firm').GetPoliticalMovement.GetNameNoFormatting]\"\n"
                "c = \"[ScriptContainer.MakeScope.Var('te_pa_r_firm').GetPoliticalMovement]\"\n"
                "d = \"[PoliticalMovement.GetCountry]\"\n"
                "e = \"[ScriptContainer.MakeScope.Var('x').GetCharacter.GetPoliticalMovement.GetCountry.GetName]\"\n"
                "f = \"[GetGlobalVariable('x').GetPoliticalMovement.AccessSelf]\"\n"
                "g = \"[ScriptContainer.MakeScope.Var('x').GetPoliticalMovement.MakeScope.Var('y').GetValue]\"\n"
                "h = \"[ScriptContainer.MakeScope.Var('x').GetPoliticalMovement.GetTypeName]\"\n"
                "i = \"[ScriptContainer.MakeScope.Var('x').GetPoliticalMovement.GetType.GetName]\"\n"
                "j = \"[ScriptContainer.MakeScope.Var('x').GetPoliticalMovement.IsValid] [Country.GetAdjective]\"\n"
                "k = \"[ScriptContainer.MakeScope.Var('x').GetCountry.GetAdjective]\"\n")
        self.assertEqual(lint.const_movement_promote(text), [
            (1, "Var('te_pa_r_firm').GetPoliticalMovement.GetCountry", "GetCountry"),
            (5, "Var('x').GetCharacter.GetPoliticalMovement.GetCountry", "GetCountry"),
            (6, "GetGlobalVariable('x').GetPoliticalMovement.AccessSelf", "AccessSelf"),
            (9, "Var('x').GetPoliticalMovement.GetType", "GetType"),
        ])

    def test_the_linter_reports_it_in_a_gui_and_in_added_loc(self):
        with tempfile.TemporaryDirectory() as repo:
            files = {
                "gui/base.gui": BASE_GUI,
                "localization/english/x_l_english.yml": BOM + 'l_english:\n known_key: "Known"\n',
            }
            for rel, text in files.items():
                os.makedirs(os.path.dirname(os.path.join(repo, rel)), exist_ok=True)
                with open(os.path.join(repo, rel), "w", encoding="utf-8") as f:
                    f.write(text)
            _git(repo, "init", "-q")
            _git(repo, "add", "-A")
            _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base")
            with open(os.path.join(repo, "gui", "m.gui"), "w", encoding="utf-8") as f:
                f.write(BOM + "types m {\n\ttype m_row = proven_row {\n"
                        "\t\tflowcontainer = { datacontext = \"[ScriptContainer.MakeScope.Var('te_pa_r_firm')"
                        ".GetPoliticalMovement.GetCountry]\" }\n"
                        "\t\ttextbox = { raw_text = \"[ScriptContainer.MakeScope.Var('te_pa_r_firm')"
                        ".GetPoliticalMovement.GetNameNoFormatting]\" }\n"
                        "\t}\n}\n")
            with open(os.path.join(repo, "localization/english/x_l_english.yml"), "a", encoding="utf-8") as f:
                f.write(' k_bad: "[ScriptContainer.MakeScope.Var(\'te_pa_r_firm\').GetPoliticalMovement.GetCountry'
                        '.GetAdjectiveNoFormatting]"\n'
                        ' k_ok: "[Country.GetAdjectiveNoFormatting] [ScriptContainer.MakeScope.Var(\'te_pa_r_firm\')'
                        '.GetPoliticalMovement.GetNameNoFormatting]"\n')
            linter = lint.Linter(repo, "HEAD")
            for p in linter.changed_gui():
                linter.lint_file(p)
            linter.lint_added_loc()
            errs = [(p, ln, m) for s, p, ln, m in linter.findings if s == "ERROR" and "requires non const" in m]
            self.assertEqual([(p, ln) for p, ln, _m in errs], [("gui/m.gui", 3), ("loc", 0)])
            self.assertTrue(errs[1][2].startswith("k_bad: Var('te_pa_r_firm').GetPoliticalMovement.GetCountry: "))

    def test_none_in_the_repository(self):
        # The engine drops the property at load (a .gui) or fails the text when drawn (loc); CI doesn't run the lint,
        # so this is the gate over every .gui and every English loc value in the mod.
        repo = os.path.dirname(os.path.abspath(__file__))
        hits = []
        for p in sorted(glob.glob(os.path.join(repo, "gui", "**", "*.gui"), recursive=True)):
            hits += [f"{os.path.relpath(p, repo)}:{ln}: {chain}"
                     for ln, chain, _step in lint.const_movement_promote(lint.strip_comments(lint._read(p)))]
        for p in sorted(glob.glob(os.path.join(repo, "localization", "english", "**", "*.yml"), recursive=True)):
            for line in lint._read(p).split("\n"):
                m = lint.LOC_LINE.match(line)
                if m:
                    hits += [f"{os.path.relpath(p, repo)}: {m.group(1)}: {chain}"
                             for _ln, chain, _step in lint.const_movement_promote(m.group(2))]
                    hits += [f"{os.path.relpath(p, repo)}: {m.group(1)}: {step}"
                             for _ln, step in lint.const_var_step(m.group(2))]
        for p in sorted(glob.glob(os.path.join(repo, "gui", "**", "*.gui"), recursive=True)):
            hits += [f"{os.path.relpath(p, repo)}:{ln}: {step}"
                     for ln, step in lint.const_var_step(lint.strip_comments(lint._read(p)))]
        self.assertEqual(hits, [])

    def test_other_steps_refused_from_a_variable(self):
        # error.log, 2026-12-11: both refused at load ("requires non const promote"); the name and country are fine
        text = ("a = \"[ScriptContainer.MakeScope.Var('te_pa_r_seat').GetState.GetIDString]\"\n"
                "b = \"[ScriptContainer.MakeScope.Var('te_pa_r_seat').GetState.GetNameNoFormatting]\"\n"
                "c = \"[ScriptContainer.MakeScope.Var('x').GetInterestGroup.GetParty.GetName]\"\n"
                "d = \"[ScriptContainer.MakeScope.Var('x').GetParty.GetName] [State.GetIDString]\"\n"
                "e = \"[GetGlobalVariable('x').GetState.GetIDString]\"\n")
        self.assertEqual(lint.const_var_step(text), [
            (1, "GetState.GetIDString"), (3, "GetInterestGroup.GetParty"), (5, "GetState.GetIDString")])


class CustomLocContextTest(unittest.TestCase):
    """Text a custom loc picks reads a data context only when the GetCustom call is made directly on it, and no other
    of the widget's: #2253's te_pa_org_adj_row ("[Country.GetAdjectiveNoFormatting]", picked through
    ScriptContainer.GetCustom twice) logged "New data types does not contain a 'Country' data context" and "Data error
    in loc string 'te_pa_org_adj_row'" 891 times in a few minutes (2026-12-02), and
    je_space_race_widget_fl_3_cf_lands_months ("[Country.MakeScope.ScriptValue(...)]", picked through
    JournalEntry.GetCountry.GetCustom('sr_fl_3_cf_when')) drawn 2,128 times in six minutes, each draw failing two reads (2026-12-04, #2393)."""

    ENTRIES = ("name_c = {\n\ttype = container\n\ttext = { localization_key = oname_1 }\n}\n"
               "adj_c = {\n\ttype = container\n\ttext = { localization_key = adj_row }\n"
               "\ttext = { localization_key = adj_ledger }\n}\n"
               "bank_c = {\n\ttype = country\n\ttext = { localization_key = bank_note }\n}\n"
               "unused_c = {\n\ttype = container\n\ttext = { localization_key = unused_key }\n}\n")
    LOC = {
        "oname_1": "[ScriptContainer.GetCustom('adj_c')] Labor Assembly",
        "adj_row": "[Country.GetAdjectiveNoFormatting]",
        "adj_ledger": "[ScriptContainer.MakeScope.Var('c').GetCountry.GetAdjectiveNoFormatting] $spliced$",
        "spliced": "[SelectLocalization( Country.MakeScope.Var('x').IsSet, 'picked', 'te_empty' )]",
        "picked": "[State.GetName]",
        "bank_note": "#v [Country.MakeScope.ScriptValue('v')|0]#! [GetPlayer.GetName] [ROOT.GetCountry.GetName] "
                     "[Concept('concept_x', 'y')] [TimeKeeper.GetCurrentDate.GetString] [GetGlobalVariable('g').GetValue]",
        "unused_key": "[Country.GetName]",
        "row": "#b [Country.GetAdjectiveNoFormatting] [ScriptContainer.GetCustom('name_c')]#!",
        "bank_row": "[Country.GetCustom('bank_c')]",
    }

    def test_a_context_the_entry_is_not_called_on(self):
        entries = lint.custom_loc_entries([self.ENTRIES])
        callers = lint.custom_loc_callers(['text = "[ScriptContainer.GetCustom(\'name_c\')]"', *self.LOC.values()])
        self.assertEqual(callers, {"name_c": {"ScriptContainer"}, "adj_c": {"ScriptContainer"}, "bank_c": {"Country"}})
        found = lint.custom_loc_context_findings(entries, callers, self.LOC)
        self.assertEqual([(k, e, r) for k, e, r, _t in found], [
            ("adj_row", "adj_c", "Country"),
            ("picked", "adj_c", "State"),
            ("spliced", "adj_c", "Country"),
        ])

    def test_the_calls(self):
        text = ("[JournalEntry.GetCountry.GetCustom('a')] [SCOPE.sCountry('x').GetCustom('b')] [State.GetCustom('c')]"
                " [GetPlayer.GetCustom('d')] [SelectLocalization( Country.IsLocalPlayer, Country.GetCustom('e'), 'k' )]"
                " [ROOT.GetCountry.GetCustom('f')] [ScriptContainer.MakeScope.Var('c').GetCountry.GetCustom('g')]")
        calls = lint.custom_loc_callers([text])
        self.assertEqual(calls, {"a": {"JournalEntry.GetCountry"}, "b": {"SCOPE.sCountry(..)"}, "c": {"State"},
                                 "d": {"GetPlayer"}, "e": {"Country"}, "f": {"ROOT.GetCountry"},
                                 "g": {"ScriptContainer.MakeScope.Var(..).GetCountry"}})
        # a data context only for a call made directly on one: none through a promote, a scope or a global
        self.assertEqual({e: lint.custom_call_context(c) for e, (c,) in calls.items()},
                         {"a": None, "b": None, "c": "State", "d": None, "e": "Country", "f": None, "g": None})

    def test_a_call_through_a_promote_gives_no_context(self):
        # #2393: the colony fleet row called sr_fl_3_cf_when as JournalEntry.GetCountry.GetCustom, and the months key
        # it picked read Country.; the weeks key and the words-only keys sit beside it. Called on the row's own Country,
        # nothing is flagged; a key that reads the called-on object as ROOT never is.
        entries = lint.custom_loc_entries(["when = {\n\ttype = country\n\ttext = { localization_key = waiting }\n"
                                           "\ttext = { localization_key = weeks }\n"
                                           "\ttext = { localization_key = months }\n}\n"
                                           "staged = {\n\ttype = country\n\ttext = { localization_key = root_read }\n}\n"])
        loc = {"waiting": "awaiting orders",
               "weeks": "lands in #v [Country.MakeScope.ScriptValue('w')|0]#! weeks",
               "months": "lands in #v [Country.MakeScope.ScriptValue('m')|0]#! months ([Country.MakeScope.ScriptValue('y')|0])",
               "root_read": "[ROOT.Var('who').GetCulture.GetNameNoFormatting] National Union"}
        for call, flagged in (("JournalEntry.GetCountry", ["months", "weeks"]), ("GetPlayer", ["months", "weeks"]),
                              ("Country", [])):
            with self.subTest(call=call):
                text = f"[{call}.GetCustom('when')] [ROOT.GetCountry.GetCustom('staged')] [GetPlayer.GetCustom('staged')]"
                found = lint.custom_loc_context_findings(entries, lint.custom_loc_callers([text]), loc)
                self.assertEqual([(k, e, r) for k, e, r, _c in found], [(k, "when", "Country") for k in flagged])
        # called both ways, an entry's keys may read neither's context
        found = lint.custom_loc_context_findings(
            entries, lint.custom_loc_callers(["[Country.GetCustom('when')] [JournalEntry.GetCountry.GetCustom('when')]"]),
            loc)
        self.assertEqual([k for k, _e, _r, _c in found], ["months", "weeks"])
        self.assertIn("never through a promote", lint.custom_loc_context_message(*found[0]))

    def test_the_colony_fleet_rows_call_on_the_rows_country(self):
        # #2393: each slot's "lands in" line is called on the row's Country, which both mounts supply (te_je_country in
        # the journal entry, the Timeline Extended window's frame), and so is the Fleets window's target intelligence
        # (datacontext GetPlayer); the keys they pick read Country.
        repo = os.path.dirname(os.path.abspath(__file__))
        rows = lint._read(os.path.join(repo, "gui", "journal_entry_widgets", "sr_fleets_generated_rows.gui"))
        calls = lint.custom_loc_callers([lint.strip_comments(rows)])
        for n in range(1, 10):
            for entry in (f"sr_fl_{n}_cf_when", f"sr_fl_{n}_target_intel"):
                with self.subTest(entry=entry):
                    self.assertEqual(calls.get(entry), {"Country"})

    def test_none_in_the_repository(self):
        # CI doesn't run the lint, so this is the gate over every custom loc entry in the mod. Until #2393 the lint took
        # a call through a promote for one on the type its chain ends on, and the space race's colony fleet rows
        # (sr_fl_<n>_cf_when), its target intelligence (sr_fl_<n>_target_intel), its colony ship hold line
        # (sr_cf_hold_why) and Private Actors' staged names (te_pa_org_name_cn, te_pa_org_pt_name_cn) read Country
        # through JournalEntry.GetCountry, GetPlayer or ROOT.GetCountry: 50 keys.
        repo = os.path.dirname(os.path.abspath(__file__))
        loc = {}
        for p in sorted(glob.glob(os.path.join(repo, "localization", "english", "**", "*.yml"), recursive=True)):
            for line in lint._read(p).split("\n"):
                m = lint.LOC_LINE.match(line)
                if m:
                    loc[m.group(1)] = m.group(2)
        gui = [lint.strip_comments(lint._read(p)) for p in glob.glob(os.path.join(repo, "gui", "**", "*.gui"),
                                                                       recursive=True)]
        entries = lint.custom_loc_entries(
            lint._read(p) for p in glob.glob(os.path.join(repo, "common", "customizable_localization", "*.txt")))
        found = lint.custom_loc_context_findings(entries, lint.custom_loc_callers(gui + list(loc.values())), loc)
        self.assertEqual(sorted(found), [])


ITEM_LOC = {
    "name_adj": "[Country.GetAdjectiveNoFormatting] Assembly",
    "name_plain": "Assembly",
    "row_tt": "Of $name_adj$",
    "row_state_tt": "In [State.GetName]",
    "row_own_tt": "[ScriptContainer.GetCustom('x')] of [GetPlayer.GetName] [Concept('concept_x', 'x')]",
    "row_picks_tt": "[SelectLocalization( ScriptContainer.MakeScope.Var('v').IsSet, 'name_adj', 'name_plain' )]",
}


class ItemContextTest(unittest.TestCase):
    """Text in a script list's item reads only the item's data (#2462)."""

    def found(self, gui):
        checker = lint.gui_item_context.ItemContexts({"gui/a.gui": lint.gui_tree.parse(gui)}, ITEM_LOC, lint.loc_roots,
                                                     lint.loc_args, lint.bracket_exprs)
        return [(f.line, f.key, f.root, f.how) for f in checker.run()]

    @staticmethod
    def listed(body, model="[Country.MakeScope.GetList('te_rows')]"):
        return ("flowcontainer = {\n"
                f'datamodel = "{model}"\n'
                'item = {\nflowcontainer = {\ndatacontext = "[Scope.GetScriptContainer]"\n'
                f"{body}\n}}\n}}\n}}\n")

    def test_a_tooltip_reads_the_panels_country(self):
        # te_pa_org_row_name_tt, 275 lines a hover
        self.assertEqual(self.found(self.listed('textbox = { tooltip = "row_tt" }')), [(6, "row_tt", "Country", "tooltip")])

    def test_a_picked_key_reads_the_panels_country(self):
        # te_pa_org_page_name, 1,014 lines a session
        pick = "textbox = { text = \"[SelectLocalization( Country.IsLocalPlayer, 'name_plain', 'name_adj' )]\" }"
        self.assertEqual(self.found(self.listed(pick)), [(6, "name_adj", "Country", "SelectLocalization pick")])

    def test_a_key_the_text_names_is_fine(self):
        # te_pa_org_row_name draws the adjective in game
        self.assertEqual(self.found(self.listed('textbox = { text = "name_adj" }')), [])

    def test_a_pick_inside_a_tooltips_key_is_followed(self):
        self.assertEqual([f[1:3] for f in self.found(self.listed('textbox = { tooltip = "row_picks_tt" }'))],
                         [("row_picks_tt", "Country")])

    def test_the_items_own_data_and_globals_are_fine(self):
        self.assertEqual(self.found(self.listed('textbox = { tooltip = "row_own_tt" }')), [])

    def test_a_datacontext_set_in_the_item_counts(self):
        row = "textbox = { %s tooltip = \"row_state_tt\" }"
        self.assertEqual(len(self.found(self.listed(row % ""))), 1)
        self.assertEqual(self.found(self.listed(row % 'datacontext = "[State.MakeScope.GetState]"')), [])
        owner = 'textbox = { datacontext = "[ScriptContainer.MakeScope.Var(\'s\').GetState.GetOwner]" tooltip = "row_tt" }'
        self.assertEqual(self.found(self.listed(owner)), [])

    def test_off_the_item_the_panels_data_is_there(self):
        self.assertEqual(self.found('flowcontainer = { textbox = { tooltip = "row_tt" } }'), [])
        beside = self.listed("").rstrip()[:-1] + 'textbox = { tooltip = "row_tt" }\n}\n'
        self.assertEqual(self.found(beside), [])

    def test_another_datamodels_item_is_not_judged(self):
        self.assertEqual(self.found(self.listed('textbox = { tooltip = "row_tt" }', "[AccessPlayer.AccessStates]")), [])

    def test_through_types_templates_and_blockoverrides(self):
        types = """types t {
type te_base = flowcontainer {
block "tip" { tooltip = "name_plain" }
}
type te_row = te_base {
block "more" {}
}
type te_list = flowcontainer {
block "model" {}
item = { block "row" {} }
}
}
template te_tip {
tooltip = "row_tt"
}
"""
        cases = {
            "a type's own block, filled at the use": self.listed('te_row = {\nblockoverride "tip" { tooltip = "row_tt" }\n}'),
            "a template": self.listed("textbox = {\nusing = te_tip\n}"),
            "a list type given its model and its row": "te_list = {\nblockoverride \"model\" { datamodel = "
                                                       "\"[Country.MakeScope.GetList('x')]\" }\n"
                                                       'blockoverride "row" { textbox = { tooltip = "row_tt" } }\n}\n',
        }
        for name, gui in cases.items():
            with self.subTest(name):
                self.assertEqual([f[1:] for f in self.found(types + gui)], [("row_tt", "Country", "tooltip")])
        self.assertEqual(self.found(types + self.listed("te_row = {}")), [])

    def test_none_in_the_repository(self):
        # CI doesn't run the lint, so this is the gate over every list in the mod. The first run found
        # te_state_pa_lc_btn_tt, the state panel's Open a Local Here hover, which read the panel's State.
        repo = os.path.dirname(os.path.abspath(__file__))
        linter = lint.Linter.__new__(lint.Linter)
        linter.repo, linter.findings, linter.mod_loc = repo, [], {}
        for p in linter._glob("localization/english/**/*.yml"):
            for line in lint._read(linter._path(p)).split("\n"):
                m = lint.LOC_LINE.match(line)
                if m:
                    linter.mod_loc[m.group(1)] = m.group(2)
        checker = linter.lint_item_context()
        self.assertGreater(checker.judged, 3000, "the walk stopped reaching the lists' rows")
        self.assertEqual([f"{path}:{line}: {msg}" for _, path, line, msg in linter.findings], [])


class PromoteAsArgumentTest(unittest.TestCase):
    def test_bare_promote_arguments(self):
        text = ("a = \"[InformationPanelBar.OpenJournalEntryPanel(GetPlayerJournalEntry('je_x'))]\"\n"
                "b = \"[InformationPanelBar.OpenJournalEntryPanel(GetPlayerJournalEntry('je_x').AccessSelf)]\"\n"
                "c = \"[GetPlayerJournalEntry('je_x')]\"\n"
                "d = \"[Foo(GetPlayer, AccessPlayerJournalEntry('je_y'))]\"\n"
                "e = \"[Foo(GetBuildingType('building_shipyard'))]\"\n")
        self.assertEqual(lint.promote_as_argument(text), [(1, "GetPlayerJournalEntry"), (4, "AccessPlayerJournalEntry")])

    def test_no_bare_promote_argument_in_the_repository(self):
        # The engine drops a callback whose argument is a bare promote; CI doesn't
        # run the lint, so this is the gate over every .gui in the mod.
        repo = os.path.dirname(os.path.abspath(__file__))
        paths = sorted(glob.glob(os.path.join(repo, "gui", "**", "*.gui"), recursive=True))
        hits = [f"{os.path.relpath(p, repo)}:{ln}: {name}" for p in paths
                for ln, name in lint.promote_as_argument(lint.strip_comments(lint._read(p)))]
        self.assertEqual(hits, [])


class WrappingGridTest(unittest.TestCase):
    """A grid with maxhorizontalslots draws its first line and drops the rest (gui_modding_guide.md gotcha 51)."""

    def test_a_grid_wraps_its_list_or_cuts_it_to_one_line(self):
        for path in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gui", "**", "te_*.gui"), recursive=True)):
            with open(path, encoding="utf-8-sig") as f:
                lines = f.read().split("\n")
            for i, line in enumerate(lines):
                if line.strip().startswith("maxhorizontalslots"):
                    self.assertIn("DataModelFirst(", "\n".join(lines[i - 4:i + 5]), f"{path}:{i + 1}: use datamodel_wrap")


if __name__ == "__main__":
    unittest.main()
