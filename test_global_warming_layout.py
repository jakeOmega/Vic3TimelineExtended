"""Global Warming panels: section order, collapse defaults, state-gated lines, the
warming ladder's one definition, and the icons (#586's art, recorded in
docs/systems/global_warming_gui_icons.md)
(docs/guides/gui_style_guide.md; test_un_layout.py is the model)."""
import glob
import os
import re
import unittest

import gui_test_helpers as gh
from gui_test_helpers import _children, _strip_comments, assert_wide_matches_narrow

REPO = os.path.dirname(os.path.abspath(__file__))
GUI = os.path.join(REPO, "gui", "journal_entry_widgets", "global_warming_widget.gui")
JE = os.path.join(REPO, "common", "journal_entries", "je_global_warming.txt")
VALUES = os.path.join(REPO, "common", "script_values", "global_warming_values.txt")
SGUIS = os.path.join(REPO, "common", "scripted_guis", "global_warming_sguis.txt")
TRIGGERS = os.path.join(REPO, "common", "scripted_triggers", "global_warming_triggers.txt")
CUSTOM_LOC = os.path.join(REPO, "common", "customizable_localization", "global_warming_custom_loc.txt")
ICONS_DOC = os.path.join(REPO, "docs", "systems", "global_warming_gui_icons.md")
LOC_DIR = os.path.join(REPO, "localization", "english")

STATUS = ["te_gw_sec_policies", "te_gw_sec_emitters", "te_gw_sec_transition"]
# National, the player's own (#660): the Market tab shows it on our market only.
OWN_MARKET_ONLY = {"te_gw_sec_transition"}
REFERENCE = ["te_gw_sec_history"]
ROOTS = {"widget_je_gw_overview": ("custom_widget_container_1", "te_gw_overview_panel"),
         "widget_je_gw_status": ("custom_widget_container_2", "te_gw_status_sections"),
         "widget_je_gw_reference": ("custom_widget_container_3", "te_gw_reference_sections")}
FLAGS = {"gw_policies_closed", "gw_emitters_closed", "gw_world_closed", "gw_hist_closed",
         "rt_transition_closed", "gw_emitters_more_open"}
OLD_FLAGS = ["gw_hist_open", "gw_world_open", "gw_emissions_closed"]
MARKET_WIDE = ["fossil_fuel_tariffs"]
NATIONAL = ["carbon_tax", "renewable_investment", "emission_standards", "climate_adaptation", "reforestation", "public_transit", "fossil_fuel_divestment",
            "green_building_codes"]
NATIONAL.insert(5, "carbon_removal")
NATIONAL.append("aerosol_injection")   # Geoengineering (era 13 spec § 7.5)
# The Capture Standard (2026-12-17): one row per tier, after Carbon Removal
# Support, each a law (te_capture_standard_laws.txt); the AI's one button pair
# is "capture_standard". Its rows show the capture methods' own tier icons.
CAPTURE = ["capture_standard_1", "capture_standard_2", "capture_standard_3"]
CAPTURE_ICONS = {f"capture_standard_{n}": f"gfx/interface/icons/production_method_icons/carbon_capture_{t}.dds"
                 for n, t in ((1, "partial"), (2, "storage"), (3, "advanced"))}
ROWS = MARKET_WIDE + NATIONAL[:NATIONAL.index("carbon_removal") + 1] + CAPTURE + \
    NATIONAL[NATIONAL.index("carbon_removal") + 1:]
# Textures in the widget that are not icons: frames, fills and blanks.
NOT_ICONS = {"gfx/interface/backgrounds/round_frame_dec.dds",
                    "gfx/interface/backgrounds/white.dds",   # the threshold line, a tinted flat fill
                    "gfx/interface/icons/generic_icons/transparent.dds"}


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def _block_from(text, start):
    """The body of the brace block whose `{` is the last character before `start`."""
    depth = 0
    for j in range(start - 1, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[start:j]
    raise AssertionError("unbalanced braces")


def _type_body(text, name):
    m = re.search(rf"type {name} = \w+ \{{", text)
    assert m, f"no type {name}"
    return _block_from(text, m.end())


def _top_level(text, name):
    m = re.search(rf"(?m)^{name} = \{{", text)
    assert m, f"no {name}"
    return _block_from(text, m.end())


def _loc_value(key):
    for path in glob.glob(os.path.join(LOC_DIR, "**", "*.yml"), recursive=True):
        m = re.search(rf'^ {re.escape(key)}:\d* "(.*)"\s*$', _read(path), re.M)
        if m:
            return m.group(1)
    raise AssertionError(f"no loc {key}")


def _loc_keys():
    keys = set()
    for path in glob.glob(os.path.join(LOC_DIR, "**", "*.yml"), recursive=True):
        keys |= set(re.findall(r"(?m)^ ([\w.\-]+):\d* \"", _read(path)))
    return keys


class OrderTest(unittest.TestCase):
    def test_status_and_reference_order(self):
        gui = _read(GUI)
        for composer, expected in (("te_gw_status_sections", STATUS),
                                   ("te_gw_reference_sections", REFERENCE)):
            found = re.findall(r"^\t\t(te_gw_sec_\w+) = \{", _type_body(gui, composer), re.M)
            self.assertEqual(found, expected, composer)

    def test_the_entry_attaches_three_thin_roots(self):
        je, gui = _read(JE), _read(GUI)
        attached = dict(re.findall(
            r'gui = "gui/journal_entry_widgets/global_warming_widget\.gui"\s*'
            r'name = "(\w+)"\s*container = "(\w+)"', je))
        self.assertEqual(attached, {name: c for name, (c, _) in ROOTS.items()})
        for name, (_, composer) in ROOTS.items():
            m = re.search(rf'(?m)^flowcontainer = \{{\s*name = "{name}"', gui)
            self.assertTrue(m, name)
            body = _block_from(gui, gui.index("{", m.start()) + 1)
            # the record's root is climate only, as its composer, so with the rule off container_3 collapses
            gate = ("[And( JournalEntry.IsActive, GetScriptedGui('gw_rule_enabled_sgui').IsShown( "
                    "GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).End ) )]"
                    if name == "widget_je_gw_reference" else "[JournalEntry.IsActive]")
            self.assertEqual(re.findall(r'^\tvisible = "(.*)"$', body, re.M), [gate], name)
            # the composer in te_je_country, the entry's Country (test_te_system_tab_bodies.py), under
            # the "?" at the top of the entry (test_te_help_pages.py)
            expected = ["te_help_row", "te_je_country"] if name == "widget_je_gw_overview" else ["te_je_country"]
            self.assertEqual(re.findall(r"^\t(\w+) = \{", body, re.M), expected, name)
            self.assertEqual(re.findall(r"^\tte_je_country = \{\n\t\t(\w+) = \{", body, re.M), [composer], name)

    def test_the_bars_on_top_marker_is_attached(self):
        """Round 2: the overview draws the temperature bar, so the entry carries
        the marker that hides the panel's own bar block (the goal bar from #582)."""
        self.assertRegex(_read(JE), r'gui = "gui/journal_entry_widgets/te_je_bars_on_top_marker\.gui"\s*'
                                    r'name = "widget_te_je_bars_on_top_marker"\s*'
                                    r'container = "custom_widget_container_7"')

    def test_the_old_root_names_are_gone(self):
        for old in ("widget_je_gw_conditions", "widget_je_gw_policies", "widget_je_gw_history"):
            self.assertNotIn(old, _read(JE))
            self.assertNotIn(old, _read(GUI))


class WideTest(unittest.TestCase):
    """The Timeline Extended window's full-screen Global Warming tab (spec
    2026-11-02-te-window-wide-mode § 7): three columns of 520 under the gates
    the narrow tab gives each section. It replaces the whole te_gw_tab_layout,
    so it shows the player's own market, the body's default view, as the
    window wants."""

    def test_the_wide_layout_takes_three_balanced_columns(self):
        # Balanced by height (2026-11-24, a great power in 2032: 690, 885 and
        # 860, where the tab's order down the columns ran 1310, 720 and 390):
        # the overview and Top Emitters, then Mitigation Policies, then the
        # Fossil Transition and the record. With the Global Warming rule off
        # columns 1 and 2 close up on the rule, which the overview and Top
        # Emitters carry on their roots and the policies on their header and
        # panel: one more gate on those three. Column 3 always draws, the
        # Fossil Transition with the rule off too, and the record under it
        # carries the rule on its composer.
        want = [["te_gw_overview_panel", "te_gw_sec_emitters"], ["te_gw_sec_policies"],
                ["te_gw_sec_transition"] + REFERENCE]
        columns = assert_wide_matches_narrow(self, "te_gw_wide_sections",
                                             layout=("te_gw_tab_body", "te_gw_tab_layout"),
                                             added_gates=("te_gw_overview_panel", "te_gw_sec_emitters",
                                                          "te_gw_sec_policies"),
                                             columns=want)
        rule = "GetScriptedGui('gw_rule_enabled_sgui').IsShown( GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).End )"
        wide = _strip_comments(_read(GUI))
        wide = wide[wide.index("type te_gw_wide_sections"):]
        for n in (1, 2):
            self.assertRegex(wide, rf'blockoverride "column_{n}_visible" \{{\s*visible = "\[{re.escape(rule)}\]"\s*\}}')
        self.assertNotIn("column_3_visible", wide.split("\n}\n")[0])
        # what the columns' gate stands for: the overview's and Top Emitters'
        # own roots, and the policies' header and panel, each on the rule
        text = _strip_comments(_read(GUI))
        for name in ("te_gw_overview_panel", "te_gw_sec_emitters"):
            own = [v for kind, k, v in _children(gh._type_body(text, name)) if kind == "property" and k == "visible"]
            self.assertEqual(len(own), 1, name)
            self.assertIn(rule, own[0], name)
        # (the policies read Country, which the gw_market_country block sets to the entry's country here)
        policies = [(k, inner) for kind, k, inner in _children(gh._type_body(text, "te_gw_sec_policies")) if kind == "widget"]
        self.assertEqual([k for k, _ in policies], ["gw_section_header", "gw_panel"])
        for k, inner in policies:
            own = [v for kind, kk, v in _children(inner) if kind == "property" and kk == "visible"]
            self.assertIn(rule.replace("JournalEntry.GetCountry.MakeScope", "Country.MakeScope"), own[0], k)
        self.assertEqual(columns, want)

    def test_the_registry_names_it(self):
        from scripts.generators import gen_te_systems_window as gen
        self.assertEqual(next(t for t in gen.TABS if t.key == "global_warming").wide, "te_gw_wide_sections")


class FlagTest(unittest.TestCase):
    def test_section_flags_say_their_default(self):
        text = _read(GUI)
        flags = set(re.findall(r"GetVariableSystem\.Toggle\('(\w+)'\)", text))
        self.assertEqual(flags, FLAGS)
        for f in flags:
            negated = len(re.findall(rf"Not\(\s*GetVariableSystem\.Exists\('{f}'\)\s*\)", text))
            bare = len(re.findall(rf"GetVariableSystem\.Exists\('{f}'\)", text)) - negated
            if f.endswith("_closed"):   # shown unless closed: one bare (show-more), the rest negated
                self.assertEqual(bare, 1, f)
                self.assertGreaterEqual(negated, 2, f)
            else:                        # shown only when opened: one negated (show-more)
                self.assertEqual(negated, 1, f)
                self.assertGreaterEqual(bare, 2, f)

    def test_no_old_flag_survives(self):
        for f in OLD_FLAGS:
            self.assertNotIn(f"'{f}'", _read(GUI), f)


def _visible_of(body, text_key):
    """The `visible` expression of the widget whose text is `text_key`."""
    m = re.search(rf'visible = "\[([^"]*)\]"\s*(?:align = [\w|]+\s*)?text = "{text_key}"', body)
    assert m, f"no gated line {text_key}"
    return m.group(1)


class GatedLinesTest(unittest.TestCase):
    """Lines that matter in one state appear only in that state (style rules 6, 7)."""

    def test_emissions_table_waits_for_the_first_january(self):
        body = _type_body(_read(GUI), "te_gw_overview_panel")
        gate = "GetScriptedGui('gw_has_yearly_figures_sgui').IsShown"
        pending = _visible_of(body, "gw_emis_pending")
        self.assertTrue(pending.startswith("Not(") and gate in pending, pending)
        table = re.search(r'flowcontainer = \{\s*direction = vertical\s*ignoreinvisible = yes\s*'
                          r'(?:minimumsize = \{ 480 -1 \}\s*)?visible = "\[([^"]*)\]"\s*gw_value_row', body)
        self.assertTrue(table, "the table has no gate")
        self.assertTrue(table.group(1).startswith(gate), table.group(1))

    def test_conditions_true_of_every_row_are_said_once_and_only_while_they_hold(self):
        body = _type_body(_read(GUI), "te_gw_sec_policies")
        for key, sgui, negated in (("gw_pol_waiting", "gw_policies_waiting_sgui", False),
                                   ("gw_pol_treaty", "gw_treaty_bound_sgui", False),
                                   ("gw_pol_set_by_leader", "gw_is_market_leader_sgui", True)):
            vis = _visible_of(body, key)
            self.assertIn(f"GetScriptedGui('{sgui}').IsShown", vis, key)
            self.assertEqual(vis.startswith("Not("), negated, key)
            self.assertEqual(body.count(f'"{key}"'), 1, key)
        # The per-row note these replace is gone.
        self.assertNotIn("gw_policy_status_by_leader", _read(GUI))

    def test_treaty_cell_and_marker_are_gated(self):
        body = _type_body(_read(GUI), "te_gw_overview_panel")
        self.assertRegex(body, r"visible = \"\[GetScriptedGui\('gw_treaty_bound_sgui'\)\.IsShown[^\"]*\]\"\s*"
                               r"tooltip = \"gw_ov_treaty_tt\"")
        marker = re.search(r'progressbar = \{\s*visible = "\[([^"]*)\]"', body)
        self.assertTrue(marker)
        self.assertEqual(marker.group(1), "Not( EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope"
                                          ".ScriptValue('gw_disp_tier_code'), '(CFixedPoint)6' ) )")

    def test_waiting_line_uses_the_policies_own_threshold(self):
        waiting = _top_level(_read(SGUIS), "gw_policies_waiting_sgui")
        below = re.search(r"temperature_anomaly_display < ([\d.]+)", waiting)
        adopt = _top_level(_read(TRIGGERS), "gw_possible_carbon_tax")
        needs = re.search(r"temperature_anomaly_display >= ([\d.]+)", adopt)
        self.assertTrue(below and needs)
        self.assertEqual(float(below.group(1)), float(needs.group(1)))


class PolicyRowTest(unittest.TestCase):
    def test_eleven_rows_tariffs_first_each_wired_to_its_own_handlers(self):
        body = _type_body(_read(GUI), "te_gw_sec_policies")
        rows = re.findall(r"gw_policy_row = \{\s*datacontext = \"\[GetScriptedGui\('gw_active_(\w+)_sgui'\)\]\"", body)
        self.assertEqual(rows, ROWS)
        national_heading = body.index('"gw_pol_sub_national"')
        for p in rows:
            start = body.index(f"GetScriptedGui('gw_active_{p}_sgui')")
            row = _block_from(body, body.rindex("{", 0, start) + 1)
            self.assertEqual(set(re.findall(r"GetScriptedGui\('gw_policy_(\w+)_sgui'\)", row)), {p}, p)
            self.assertIn(f'text = "GW_{p.upper()}_ROW"', row, p)
            self.assertIn(f'tooltip = "GW_{p.upper()}_DESC"', row, p)
            self.assertIn('blockoverride "row_icon"', row, p)
            self.assertEqual(start < national_heading, p in MARKET_WIDE, p)

    def test_rows_cover_the_entrys_policies(self):
        buttons = set(re.findall(r"(?m)^\s*scripted_button = gw_(\w+)_button", _read(JE)))
        policies = {b for b in buttons if not b.startswith("remove_")}
        self.assertEqual(policies, set(MARKET_WIDE + NATIONAL) | {"capture_standard"})

    def test_icon_lit_and_dimmed_on_the_in_force_question(self):
        row = _type_body(_read(GUI), "gw_policy_row")
        icons = re.findall(r"icon = \{(.*?)\n\t\t\t\}", row, re.S)
        self.assertEqual(len(icons), 3)   # lit, dimmed, and the in-force check
        shown = "ScriptedGui.IsShown( GuiScope.SetRoot( Country.MakeScope ).End )"   # the section's Country
        self.assertIn(f'visible = "[{shown}]"', icons[0])
        self.assertNotIn("alpha", icons[0])
        self.assertIn(f'visible = "[Not( {shown} )]"', icons[1])
        self.assertIn("alpha = 0.25", icons[1])

    def test_status_is_a_check_not_a_word(self):
        """Play-test round 3: "Active"/"Inactive" became a green check, freeing
        the width the names needed; the words stay on the icon's hover."""
        row = _type_body(_read(GUI), "gw_policy_row")
        shown = "ScriptedGui.IsShown( GuiScope.SetRoot( Country.MakeScope ).End )"
        self.assertRegex(row, rf'visible = "\[{re.escape(shown)}\]"\s*'
                              r'texture = "gfx/interface/icons/generic_icons/green_checkmark\.dds"\s*'
                              r'tooltip = "gw_policy_status_active"')
        self.assertNotIn('text = "gw_policy_status_', row)
        self.assertIn("'gw_policy_status_active', 'gw_policy_status_inactive'", row)
        cells = [int(w) for w in re.findall(r"^\t\t(?:widget) = \{\s*size = \{ (\d+) \d+ \}", row, re.M)]
        spacing = int(re.search(r"spacing = (\d+)", row).group(1))
        margin = int(re.search(r"margin = \{ (\d+) \d+ \}", row).group(1))
        self.assertEqual(cells, [26, 276, 24, 110])
        self.assertEqual(sum(cells) + spacing * 3 + margin * 2, 466)


class HowItWorksTest(unittest.TestCase):
    def test_explanations_live_in_how_global_warming_works(self):
        """On the Help page (te_global_warming_help_body): the climate's
        topics under the Global Warming rule, then the Fossil Transition's.
        Only the "?" opens it: the two links that stood for it (How Global
        Warming Works at the panel's foot, the Fossil Transition's nested one)
        are gone, the two flags with them (test_te_help_pages.py)."""
        gui = _read(GUI)
        how = _type_body(gui, "te_global_warming_help_body")
        rule = "GetScriptedGui('gw_rule_enabled_sgui').IsShown( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"
        climate = how[how.index(f'visible = "[{rule}]"'):how.index('text = "rt_how_header"')]
        notes = re.findall(r'gw_note = \{\s*text = "(\w+)"', climate)
        self.assertGreaterEqual(len(notes), 6)
        self.assertTrue(all(n.startswith("gw_how_") for n in notes), notes)
        transition = how[how.index('text = "rt_how_header"'):]
        self.assertEqual(re.findall(r'gw_note = \{\s*text = "(\w+)"', transition),
                         ["rt_how_laws", "rt_how_programmes", "rt_how_emissions"])
        for section in ("te_gw_sec_how", "te_gw_transition_how_link"):
            self.assertNotIn(section, _strip_comments(gui))
        for flag in ("gw_how_open", "rt_how_open"):
            self.assertNotIn(flag, gui)
        for sec in ("te_gw_overview_panel", "te_gw_sec_policies", "te_gw_sec_history"):
            body = _type_body(gui, sec)
            self.assertNotIn("gw_note", body, sec)
            self.assertNotIn('"gw_how_', body, sec)

    def test_the_transition_sits_outside_the_rule(self):
        """The Fossil Transition's topics are the body's own children, after the
        rule's box, never inside it: with the rule off the page still explains
        the transition (the entry's and the Climate tab's "?" open it then). Its
        header hides with the rule off, when the popup's title names the
        transition instead (Tax Code's pattern), so the name isn't printed twice."""
        gui = _strip_comments(_read(GUI))
        rule = "GetScriptedGui('gw_rule_enabled_sgui').IsShown( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"
        items = [(kind, name, inner) for kind, name, inner in _children(_type_body(gui, "te_global_warming_help_body"))
                 if kind != "property"]
        kind, name, box = items[0]
        self.assertEqual(name, "flowcontainer")
        self.assertIn(f'visible = "[{rule}]"', box)
        self.assertNotIn("rt_how_", box)
        rest = [(name, re.findall(r'text = "(\w+)"', inner)) for _, name, inner in items[1:]]
        self.assertEqual(rest, [("default_header", ["rt_how_header"]),
                                ("gw_subheader", ["rt_how_laws_head"]), ("gw_note", ["rt_how_laws"]),
                                ("gw_subheader", ["rt_how_programmes_head"]), ("gw_note", ["rt_how_programmes"]),
                                ("gw_subheader", ["rt_how_emissions_head"]), ("gw_note", ["rt_how_emissions"])])
        self.assertIn(f'visible = "[{rule}]"', items[1][2])
        popup = _type_body(gui, "te_global_warming_help_popup")
        self.assertIn(f"text = \"[SelectLocalization( {rule}, 'gw_how_header', 'rt_how_header' )]\"", popup)

    def test_retired_explanation_is_gone(self):
        self.assertNotIn("gw_policies_none_yet", _read(GUI))
        self.assertNotIn("gw_policies_none_yet", _loc_keys())


class TierLadderTest(unittest.TestCase):
    """gw_disp_tier_code is the ladder's one definition."""

    @classmethod
    def setUpClass(cls):
        values = _read(VALUES)
        code = _top_level(values, "gw_disp_tier_code")
        cls.floor = {int(c): float(t) for t, c in re.findall(
            r"temperature_anomaly_display >= ([\d.]+) \}\s*value = (\d+)", code)}
        nxt = _top_level(values, "gw_disp_next_threshold")
        cls.next = {int(c) - 1: float(v) for c, v in re.findall(
            r"gw_disp_tier_code < (\d+) \}\s*value = ([\d.]+)", nxt)}

    def test_ladder_has_six_steps_rising(self):
        self.assertEqual(sorted(self.floor), [1, 2, 3, 4, 5, 6])
        steps = [self.floor[c] for c in range(1, 7)]
        self.assertEqual(steps, sorted(steps))
        self.assertEqual(self.floor[6], 4.0)   # the journal entry's goal

    def test_next_threshold_is_the_ladder_one_step_up(self):
        self.assertEqual(self.next, {c: self.floor[c + 1] for c in range(0, 5)})

    def test_custom_loc_reads_the_code_not_the_temperature(self):
        text = _read(CUSTOM_LOC)
        for name in ("gw_severity_text", "gw_severity_short"):
            body = _top_level(text, name)
            self.assertEqual(re.findall(r"gw_disp_tier_code >= (\d+)", body), ["6", "5", "4", "3", "2", "1"])
            self.assertNotIn("temperature_anomaly_display", body, name)

    def test_every_tier_has_an_icon(self):
        body = _type_body(_read(GUI), "te_gw_overview_panel")
        codes = {int(n) for n in re.findall(
            r"ScriptValue\('gw_disp_tier_code'\), '\(CFixedPoint\)(\d+)' \)\]\"\s*texture = \"", body)}
        self.assertEqual(codes, set(range(7)))


class RoundTwoTest(unittest.TestCase):
    """The owner's answers after play-test round 1 (2026-09-29)."""

    def test_headline_projects_ten_years_at_last_years_rate(self):
        values = _read(VALUES)
        self.assertRegex(_top_level(values, "gw_disp_projection_years"), r"^\s*value = 10\s*$")
        proj = _top_level(values, "gw_disp_temp_projected")
        for line in ("value = gw_yearly_change_display", "multiply = gw_disp_projection_years",
                     "add = temperature_anomaly_display"):
            self.assertIn(line, proj)
        head = _loc_value("gw_ov_temp_value")
        self.assertIn("GetScriptedGui('gw_has_yearly_figures_sgui').IsShown", head)
        self.assertIn("'gw_ov_temp_projected', 'gw_ov_temp_pending'", head)
        self.assertRegex(_loc_value("gw_ov_temp_projected"),
                         r"temperature_anomaly_display'\)\|2\]#! → \[[^\]]*'gw_disp_temp_projected'\)\|2\] °C \(")
        tt = _loc_value("gw_ov_temp_tt")
        for key in ("gw_ov_temp_tt_projection", "gw_ov_temp_tt_years"):
            self.assertIn(f"'{key}'", tt)
        self.assertIn("gw_disp_projection_years", _loc_value("gw_ov_temp_tt_projection"))
        keys = _loc_keys()
        for gone in ("gw_ov_temp_toward", "gw_ov_temp_now", "gw_ov_temp_rate", "gw_ov_temp_rate_pending"):
            self.assertNotIn(gone, keys)

    def test_status_line_only_while_inactive(self):
        je = _read(JE)
        m = re.search(r"(?m)^\tstatus_desc = \{", je)
        self.assertTrue(m, "status_desc is not a block")
        status = _block_from(je, m.end())
        blocks = [_block_from(status, m.end()) for m in re.finditer(r"triggered_desc = \{", status)]
        self.assertEqual([re.search(r"desc = (\w+)", b).group(1) for b in blocks],
                         ["je_global_warming_status_inactive", "je_global_warming_status_none"])
        self.assertRegex(blocks[0], r"trigger = \{\s*NOT = \{ has_journal_entry = je_global_warming \}\s*\}")
        self.assertIn("trigger = { always = yes }", blocks[1])
        self.assertEqual(_loc_value("je_global_warming_status_none"), "")
        self.assertNotIn("je_global_warming_status", _loc_keys())


class PenaltyCellTest(unittest.TestCase):
    """GW-8: the Warming Penalty cell prints two of the Climate Warming
    modifier's lines at today's scale. Its per-degree values are the static
    modifier's, which the entry applies at multiplier = the anomaly. Since
    Unified Local Climate (2026-12-09) the modifier keeps the weather alone, so
    the cell gives drought and heatwave impact; a state's mortality and standard
    of living are its Local Climate's."""

    def test_the_cell_figures_follow_the_modifier(self):
        mods = _read(os.path.join(REPO, "common", "static_modifiers", "extra_modifiers.txt"))
        gw = _top_level(mods, "global_warming")
        drought = float(re.search(r"state_harvest_condition_drought_impact_mult = (-?[\d.]+)", gw).group(1))
        heatwave = float(re.search(r"state_harvest_condition_heatwave_impact_mult = (-?[\d.]+)", gw).group(1))
        values = _read(VALUES)
        for name in ("gw_disp_penalty_drought_pct", "gw_disp_penalty_heatwave_pct"):
            self.assertRegex(_top_level(values, name),
                             r"^\s*value = gw_warming_penalty_scale_display\s*multiply = (-?[\d.]+)\s*$")
        got_drought = float(re.search(r"multiply = (-?[\d.]+)", _top_level(values, "gw_disp_penalty_drought_pct")).group(1))
        got_heatwave = float(re.search(r"multiply = (-?[\d.]+)", _top_level(values, "gw_disp_penalty_heatwave_pct")).group(1))
        self.assertEqual(got_drought, drought * 100)
        self.assertEqual(got_heatwave, heatwave * 100)
        # The World Climate entry declares the modifier at the felt anomaly floored at 0 (#1404, #1448), and
        # the cell's scale is the same figure.
        world = os.path.join(REPO, "common", "journal_entries", "je_world_climate.txt")
        self.assertRegex(_read(world), r"modifier = global_warming\s*value = \{\s*value = temperature_anomaly_display"
                                       r"\s*min = 0\s*\}")
        self.assertRegex(_top_level(values, "gw_warming_penalty_scale_display"),
                         r"^\s*value = temperature_anomaly_display\s*min = 0\s*$")
        self.assertIn("gw_disp_penalty_drought_pct", _loc_value("gw_ov_penalty_word"))
        self.assertIn("gw_disp_penalty_heatwave_pct", _loc_value("gw_ov_penalty_third"))
        # The anomaly itself is the temperature row's; the cell no longer repeats it.
        self.assertNotIn("gw_warming_penalty_scale_display", _loc_value("gw_ov_penalty_word"))


class OverviewWidthTest(unittest.TestCase):
    """Play-test round 1: the overview sat ~70 px right of the column and ran off
    the panel. It is pinned to the sections' 480 px column, and the temperature
    row is fixed cells that fill it exactly."""

    def test_rows_sit_in_a_480_column(self):
        body = _type_body(_read(GUI), "te_gw_overview_panel")
        self.assertRegex(body, r"gw_panel = \{\s*(?:###[^\n]*\n\s*)*flowcontainer = \{\s*direction = vertical\s*"
                               r"spacing = \d+\s*ignoreinvisible = yes\s*minimumsize = \{ 480 -1 \}")

    def test_temperature_row_is_fixed_cells_filling_the_column(self):
        body = _type_body(_read(GUI), "te_gw_overview_panel")
        start = body.index('tooltip = "gw_ov_temp_tt"')
        row = _block_from(body, body.rindex("{", 0, start) + 1)
        spacing = int(re.search(r"spacing = (\d+)", row).group(1))
        cells = [int(w) for w in re.findall(r"^\t{5}(?:widget|default_progressbar_horizontal) = \{\s*size = \{ (\d+) \d+ \}", row, re.M)]
        self.assertEqual(len(cells), 3, cells)
        self.assertEqual(sum(cells) + spacing * (len(cells) - 1), 480)
        self.assertNotIn("parentanchor = hcenter", row.split("widget = {")[0])
        for key in ("gw_ov_temp_label", "gw_ov_temp_value"):
            cell = re.search(rf"max_width = (\d+)\s*elide = right\s*align = left\|nobaseline\s*text = \"{key}\"", row)
            self.assertTrue(cell, f"{key} does not elide inside its cell")
        self.assertIn(int(re.search(r'max_width = (\d+)\s*elide = right\s*align = left\|nobaseline\s*text = "gw_ov_temp_value"', row).group(1)), cells)

    def test_emissions_table_matches_the_column(self):
        body = _type_body(_read(GUI), "te_gw_overview_panel")
        self.assertRegex(body, r"minimumsize = \{ 480 -1 \}\s*visible = \"\[GetScriptedGui\('gw_has_yearly_figures_sgui'\)")
        # gw_value_row's cells are fixed: min and max width equal.
        row = _type_body(_read(GUI), "gw_value_row")
        for w in re.findall(r"minimumsize = \{ (\d+) -1 \}\s*maximumsize = \{ (\d+) -1 \}", row):
            self.assertEqual(w[0], w[1])
        self.assertEqual(len(re.findall(r"minimumsize = \{ (\d+) -1 \}\s*maximumsize", row)), 2)


class RoundThreeTest(unittest.TestCase):
    """Emissions became a table in the overview (the owner, 2026-09-29)."""

    def test_table_sits_between_the_headline_and_the_pies(self):
        body = _type_body(_read(GUI), "te_gw_overview_panel")
        headline = body.index('tooltip = "gw_ov_temp_tt"')
        pending = body.index('text = "gw_emis_pending"')
        table = body.index('text = "gw_emis_market_label"')
        pies = body.index("te_gw_ov_pie = {")
        self.assertLess(headline, pending)
        self.assertLess(pending, table)
        self.assertLess(table, pies)

    def test_each_row_keeps_its_tooltip(self):
        body = _type_body(_read(GUI), "te_gw_overview_panel")
        rows = re.findall(r'gw_value_row = \{\s*(?:block "gw_market_country" \{[^{}]*\}\s*)?tooltip = "(\w+)"\s*'
                          r'blockoverride "row_label" \{\s*text = "(\w+)"', body)
        self.assertEqual(rows, [("gw_cond_emis_tt", "gw_emis_market_label"), ("gw_emis_capture_tt", "gw_emis_capture_label"),
                                ("gw_emis_world_tt", "gw_emis_world_label"), ("gw_cond_trend_tt", "gw_emis_warming_label"),
                                ("gw_emis_aerosol_tt", "gw_emis_aerosol_label")])

    def test_aerosol_mask_line_shows_only_with_a_mask(self):
        """Geoengineering: the line is there only while there is a haze or one on its way."""
        body = _type_body(_read(GUI), "te_gw_overview_panel")
        start = body.index('tooltip = "gw_emis_aerosol_tt"')
        row = _block_from(body, body.rindex("{", 0, start) + 1)
        self.assertIn("visible = \"[GetScriptedGui('gw_aerosol_shown_sgui').IsShown( "
                      "GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).End )]\"", row)
        shown = _top_level(_read(SGUIS), "gw_aerosol_shown_sgui")
        self.assertIn("gw_aerosol_mask > 0", shown)
        self.assertIn("gw_aerosol_deployers > 0", shown)

    def test_the_section_is_gone(self):
        gui = _read(GUI)
        self.assertNotIn("te_gw_sec_emissions", gui)
        self.assertNotIn("gw_sect_emissions", _loc_keys())


class ProjectionBarTest(unittest.TestCase):
    """Play-test round 3: the bar shows the projection as a segment, not a marker.
    The segment is coloured by whether the change is good or bad for the player
    (the owner's convention: red bad, green good): warming is red, cooling green."""

    @classmethod
    def setUpClass(cls):
        body = _type_body(_read(GUI), "te_gw_overview_panel")
        m = re.search(r"(?m)^\t{5}widget = \{\s*size = \{ 160 18 \}", body)
        assert m, "no 160 x 18 bar cell"
        cls.bar = _block_from(body, body.index("{", m.start()) + 1)

    def test_no_eye_marker(self):
        self.assertNotIn("progressbar_marker.dds", _read(GUI))

    def test_layers_in_order(self):
        tops = [t for t in re.findall(r"^\t{6}(\w+) = \{", self.bar, re.M) if t != "size"]
        self.assertEqual(tops, ["default_progressbar_horizontal", "widget", "widget",
                                "default_progressbar_horizontal", "progressbar"])
        layers = []
        for m in re.finditer(r"(?m)^\t{6}(\w+) = \{", self.bar):
            if m.group(1) != "size":
                layers.append(_block_from(self.bar, m.end()))
        base, warming, cooling, solid, tick = layers
        self.assertRegex(base, r"value = 0\s*min = 0\s*max = 1")
        self.assertNotIn('blockoverride "background" {}', base)
        # Warming is bad: red, past the solid fill, up to the projection.
        self.assertIn("alpha = 0.4", warming)
        self.assertIn("ScriptValue('gw_disp_temp_trend'), '(CFixedPoint)1' )", warming)
        self.assertIn("bad_progressbar_horizontal = {", warming)
        self.assertIn("ScriptValue('gw_disp_bar_high_frac')", warming)
        # Cooling is good: green, the tail from the projection up to the reading.
        self.assertIn("alpha = 0.5", cooling)
        self.assertIn("ScriptValue('gw_disp_temp_trend'), '(CFixedPoint)-1' )", cooling)
        self.assertIn("green_progressbar_horizontal = {", cooling)
        self.assertIn("ScriptValue('gw_disp_bar_high_frac')", cooling)
        for layer in (warming, cooling, solid):
            self.assertIn('blockoverride "background" {}', layer)
            self.assertIn('blockoverride "frame" {}', layer)
        self.assertIn("ScriptValue('gw_disp_bar_low_frac')", solid)
        self.assertIn("ScriptValue('gw_disp_next_frac')", tick)
        self.assertRegex(tick, r"marker = \{\s*icon = \{\s*size = \{ 3 24 \}")
        self.assertIn('texture = "gfx/interface/backgrounds/white.dds"', tick)
        self.assertIn('tooltip = "gw_ov_tick_tt"', tick)

    def test_the_tooltip_explains_the_colours(self):
        tt = _loc_value("gw_ov_temp_tt")
        self.assertIn("#R red#!", tt)
        self.assertIn("#G green#!", tt)
        self.assertNotIn("pale", tt)

    def test_low_and_high_swap_when_cooling(self):
        values = _read(VALUES)
        low = _top_level(values, "gw_disp_bar_low_frac")
        high = _top_level(values, "gw_disp_bar_high_frac")
        self.assertRegex(low, r"^\s*value = gw_disp_temp_frac\s*if = \{\s*limit = \{ gw_disp_temp_trend < 0 \}\s*value = gw_disp_proj_frac")
        self.assertRegex(high, r"^\s*value = gw_disp_proj_frac\s*if = \{\s*limit = \{ gw_disp_temp_trend < 0 \}\s*value = gw_disp_temp_frac")
        self.assertIn("value = gw_disp_temp_projected", _top_level(values, "gw_disp_proj_frac"))

    def test_next_tier_word_is_the_ladder_one_step_up(self):
        body = _top_level(_read(CUSTOM_LOC), "gw_next_tier_short")
        pairs = re.findall(r"gw_disp_tier_code >= (\d+) \}\s*localization_key = gw_tier_short_(\w+)", body)
        order = ["negligible", "slight", "moderate", "significant", "severe", "catastrophic", "apocalyptic"]
        self.assertEqual(len(pairs), 5)
        for code, word in pairs:
            self.assertEqual(order.index(word), int(code) + 1, (code, word))
        self.assertRegex(body, r"always = yes \}\s*localization_key = gw_tier_short_slight")
        self.assertIn("GetCustom('gw_next_tier_short')", _loc_value("gw_ov_tick_tt"))


# Play-test round 3, rule 1: nothing a player reads may end in "...". Units per
# character, from the owner's screenshots: the large row font about 10 and the
# medium table font about 8.6 (the coordinator's measurements), the small font
# about 7 (the overview's "Market Leader", 13 characters in about 90 units, in
# the round-1 screenshot), and digits in the default font about 7.1 (the
# temperature headline, 22 characters in about 155 units, same screenshot; the
# round-2 screenshot showed all 25 characters of "1.61 -> 1.82 C (+0.02/yr)" in
# its 198-unit cell). The default font is otherwise taken as medium. Plus 10%.
UNITS = {"large": 10.0, "medium": 8.6, "small": 7.0, "digits": 7.1}
# The panel's own sizes (GW-15: the gw_fontsize_* templates at the head of the
# widget), scaled as Banking's test scales its: the serif face at 10 a
# character in 20, the overview's tooltip face at 8.6 in 16.
_SIZES = {m.group(1): int(m.group(2)) for m in re.finditer(
    r"template gw_fontsize_(\w+) \{\s*fontsize = (\d+)", _read(GUI))}
UNITS.update(row=10.0 / 20 * _SIZES["row"], heading=10.0 / 20 * _SIZES["heading"],
             overview=8.6 / 16 * _SIZES["overview"])
# Banking's overview cell (te_banking_ov_cell), which the overview reuses: its
# words and third lines share the caption's column at Banking's overview size.
DASH = os.path.join(REPO, "gui", "journal_entry_widgets", "banking_dashboard_widget.gui")
MARGIN = 1.1


def _visible_text(value):
    """What a loc value shows: concept links become their display text, and
    formatting codes and data reads are dropped (the caller supplies data)."""
    value = re.sub(r"\[Concept\('\w+',\s*'([^']*)'\)\]", r"\1", value)
    value = re.sub(r"\[concept_(\w+)\]", lambda m: _loc_value(f"concept_{m.group(1)}"), value)
    value = re.sub(r"#!|#\w+(?:;\w+)* ?", "", value)    # `#bold;yellow` is one tag
    return value


class WidthBudgetTest(unittest.TestCase):
    """Every label in a fixed-width cell fits it by the round-3 estimate. The
    cell widths are read from the .gui, so narrowing a cell fails here."""

    @classmethod
    def setUpClass(cls):
        gui = _read(GUI)
        row = _type_body(gui, "gw_policy_row")
        cls.name_cell = int(re.search(r"max_width = (\d+)\s*elide = right\s*align = nobaseline\s*"
                                      r"using = gw_fontsize_row", row).group(1))
        table = _type_body(gui, "gw_value_row")
        cls.label_cell, cls.value_cell = (int(w) for w in re.findall(r"maximumsize = \{ (\d+) -1 \}", table))
        cls.pie_cell = int(re.search(r"size = \{ (\d+) \d+ \}", _type_body(gui, "te_gw_ov_pie")).group(1))
        dash = _read(DASH)
        cls.ov_cell = int(re.search(r"max_width = (\d+)", _type_body(dash, "te_banking_ov_word")).group(1))
        cls.ov_font = 8.6 / 16 * int(re.search(r"template banking_dash_fontsize_overview \{\s*fontsize = (\d+)",
                                               dash).group(1))
        UNITS["ov_cell"] = cls.ov_font
        ov = _type_body(gui, "te_gw_overview_panel")
        cls.temp_label_cell = int(re.search(r'max_width = (\d+)\s*elide = right\s*align = left\|nobaseline\s*'
                                            r'text = "gw_ov_temp_label"', ov).group(1))
        cls.headline_cell = int(re.search(r'max_width = (\d+)\s*elide = right\s*align = left\|nobaseline\s*'
                                          r'text = "gw_ov_temp_value"', ov).group(1))

    def assertFits(self, text, font, cell, what):
        """`text` is a string in one font, or a list of (string, font) runs."""
        runs = [(text, font)] if isinstance(text, str) else text
        need = sum(len(t) * UNITS[f] for t, f in runs) * MARGIN
        self.assertLessEqual(need, cell, f"{what}: {text!r} needs ~{need:.0f} of {cell} ({font})")

    def test_static_labels(self):
        cases = [
            # (loc key, font, cell width)
            ("gw_ov_temp_label", "medium", self.temp_label_cell),   # "Temperature", default font
            # The overview's cells (te_banking_ov_cell): captions, words, third lines.
            ("gw_ov_tier_caption", "ov_cell", self.ov_cell),
            ("gw_ov_penalty_caption", "ov_cell", self.ov_cell),
            ("gw_ov_treaty_caption", "ov_cell", self.ov_cell),
            ("gw_ov_treaty_word", "ov_cell", self.ov_cell),
            ("gw_ov_treaty_third", "ov_cell", self.ov_cell),
            ("gw_ov_tier_next_none", "ov_cell", self.ov_cell),
            ("gw_market_role_leader", "ov_cell", self.ov_cell),
            ("gw_market_role_member", "ov_cell", self.ov_cell),
            ("gw_emis_market_label_ours", "row", self.label_cell),
            ("gw_emis_market_label_theirs", "row", self.label_cell),
            ("gw_emis_capture_label", "row", self.label_cell),
            ("gw_emis_world_label", "row", self.label_cell),
            ("gw_emis_warming_label", "row", self.label_cell),
            ("gw_emis_aerosol_label", "row", self.label_cell),
            ("gw_sect_world", "heading", 440 - 32),       # nested header, text after its arrow
            ("gw_sect_policies", "large", 480),           # section headers, 520 with the arrow
            ("gw_sect_emitters", "large", 480),
            ("gw_sect_history", "large", 480),
            ("gw_how_header", "large", 480),
            ("gw_btn_adopt", "large", 104),               # the buttons' text, taken as large
            ("gw_btn_repeal", "large", 104),
            ("gw_te_show_more", "large", 148),            # Top Emitters' Show More (2026-12-04)
            ("gw_te_show_less", "large", 148),
        ]
        for p in ROWS:
            cases.append((f"GW_{p.upper()}_ROW", "row", self.name_cell))     # the policy row name
            cases.append((f"GW_{p.upper()}_ROW", "row", self.label_cell))    # Around the World's label
        for key, font, cell in cases:
            self.assertFits(_visible_text(_loc_value(key)), font, cell, key)

    def test_longest_dynamic_texts(self):
        tiers = [_visible_text(_loc_value(f"gw_tier_short_{t}")) for t in
                 ("negligible", "slight", "moderate", "significant", "severe", "catastrophic", "apocalyptic")]
        self.assertEqual(max(tiers, key=len), "Catastrophic")
        cases = [
            (max(tiers, key=len), "ov_cell", self.ov_cell, "tier word"),
            ("Next at 4.0 °C", "ov_cell", self.ov_cell, "the next tier"),
            ("Market", "ov_cell", self.ov_cell, "the role caption, vanilla's concept_market"),
            ("SoL -9.9", "ov_cell", self.ov_cell, "penalty word (anomaly below 10 C)"),
            ("Mortality +50%", "ov_cell", self.ov_cell, "penalty third line"),
            ("9.99 → 9.99 °C (-0.20/yr)", "digits", self.headline_cell, "temperature headline"),
            ([("9.99 °C ", "digits"), ("(no rate yet)", "medium")], None, self.headline_cell,
             "headline before January"),
            ("Emissions Cut 100%", "overview", self.pie_cell, "cut pie label"),
            ("Our Share 100%", "overview", self.pie_cell, "share pie label"),
            ("Their Share 100%", "overview", self.pie_cell, "share pie label, another market"),
            (_visible_text(_loc_value("gw_ov_share_theirs") + _loc_value("gw_ov_pie_share_pending").split(")]", 1)[1]),
             "overview", self.pie_cell, "share pie label, pending"),
            ("-999.9/yr", "row", self.value_cell, "an emissions value"),
            ("99999/yr", "row", self.value_cell, "world emissions"),
            ("+0.20 °C", "row", self.value_cell, "warming last year"),
            ("-2.00 °C", "row", self.value_cell, "the aerosol mask"),
            ("136 nations", "row", self.value_cell, "an adoption count (every country)"),
        ]
        for text, font, cell, what in cases:
            self.assertFits(text, font, cell, what)


    def test_top_emitters(self):
        """The rows' cells, read from the .gui. One row a country (2026-11-24): the
        name's cell holds about 25 characters ("Imperial Union of America") on a line
        at the budget's own estimate and wraps a longer name; the longest country name
        in vanilla is 48 characters (dyn_c_ussr_californias, "United Socialist
        Council Republics of California"). The figures are |K numbers, three digits
        with a sign and a suffix, so "-12.3M" is the widest."""
        gui = _read(GUI)
        row = _type_body(gui, "gw_emitter_row")
        name = int(re.search(r'autoresize = yes\s*multiline = yes\s*minimumsize = \{ (\d+) -1 \}\s*'
                             r'maximumsize = \{ \d+ -1 \}\s*align = left\|nobaseline\s*using = gw_fontsize_row\s*'
                             r'text = "gw_te_row_name"', row).group(1))
        cell = {k: int(w) for w, k in re.findall(r'max_width = (\d+)\s*elide = right\s*align = (?:right|left)\|nobaseline\s*'
                                                 r'using = gw_fontsize_row\s*(?:default_format = "#v"\s*)?'
                                                 r'(?:visible = "[^"]*"\s*)?text = "(\w+)"', row)}
        head = {k: int(w) for w, k in re.findall(r'max_width = (\d+)\s*elide = right\s*align = right\|nobaseline\s*'
                                                 r'using = gw_fontsize_row\s*'
                                                 r'text = "(\w+)"', _type_body(gui, "gw_emitter_header"))}
        self.assertEqual(set(cell), {"gw_te_row_annual", "gw_te_row_share", "gw_te_row_cum", "gw_te_ours"})
        self.assertEqual(set(head), {"gw_te_head_annual", "gw_te_head_share", "gw_te_head_cum"})
        longest = "United Socialist Council Republics of California"
        cases = [(word, "row", name, "a word of the longest country name") for word in longest.split()] + [
            ("-12.3M/yr", "row", cell["gw_te_row_annual"], "a country's annual emissions"),
            ("100%", "row", cell["gw_te_row_share"], "a share"),
            ("-12.3M", "row", cell["gw_te_row_cum"], "a cumulative total"),
            (_visible_text(_loc_value("gw_te_ours")), "row", cell["gw_te_ours"], "our country's mark"),
        ]
        for key, width in head.items():
            cases.append((_visible_text(_loc_value(key)), "row", width, key))
        for text, font, width, what in cases:
            self.assertFits(text, font, width, what)
        # "Imperial Union of America" on one line: it measured 179 units in the same face at 17 in
        # the Top Cultural Powers table (the 2026-11-24 screenshots, 1.5 px a unit), plus 5%. The
        # budget's 8.5 a character with 10% is the safe side for a cell that elides; this one wraps.
        self.assertLessEqual(179 * 1.05, name)
        # The longest name in three lines at most, by the budget's own estimate.
        per_line, lines, line = name / (UNITS["row"] * MARGIN), 1, ""
        for word in longest.split():
            if line and len(f"{line} {word}") > per_line:
                lines, line = lines + 1, word
            else:
                line = f"{line} {word}".strip()
        self.assertLessEqual(lines, 3)


class LocTest(unittest.TestCase):
    def test_every_key_the_widget_names_exists(self):
        keys = _loc_keys()
        gui = _read(GUI)
        named = set(re.findall(r'\b(?:text|tooltip) = "([A-Za-z]\w*)"', gui))
        # a SelectLocalization's keys, not the scripted GUI or the GUI flag its condition names
        bare = re.sub(r"GetVariableSystem\.\w+\(\s*'\w+'\s*\)", "GetVariableSystem()",
                      re.sub(r"GetScriptedGui\('\w+'\)", "GetScriptedGui()", gui))
        named |= set(re.findall(r"(?:Localize|SelectLocalization)\([^\]]*?'(\w+)'", bare))
        missing = sorted(k for k in named if "_" in k and k not in keys)
        self.assertEqual(missing, [])


GW_ICONS = "gfx/interface/icons/gw_icons/"
TIERS = ["negligible", "slight", "moderate", "significant", "severe", "catastrophic", "apocalyptic"]
# Placeholders the #586 art replaced; none may come back.
OLD_PLACEHOLDERS = {
    "gfx/interface/icons/event_icons/je_global_warming.dds",
    "gfx/interface/icons/state_status_icons/state_market_capital_icon.dds",
    "gfx/interface/icons/generic_icons/world_market.dds",
    "gfx/interface/icons/generic_icons/warning.dds",
    "gfx/interface/icons/trade_icons/consumption_tax.dds",
    "gfx/interface/icons/building_icons/renewable_plant.dds",
    "gfx/interface/icons/decree/decree_pollution_control.dds",
    "gfx/interface/icons/state_status_icons/state_infrastructure.dds",
    "gfx/interface/icons/decree/decree_greenest_grass_campaign.dds",
    "gfx/interface/icons/goods_icons/transportation.dds",
    "gfx/interface/icons/generic_icons/money.dds",
    "gfx/interface/icons/production_method_icons/cat_building_green_p1.dds",
    "gfx/interface/journal_entry_widgets/ch_model_pie/ch_pie_corporatist.dds",
    "gfx/interface/journal_entry_widgets/ch_model_pie/ch_pie_developmentalist_junta.dds",
    # GW-12's two policy rows, painted in icon batch 7.
    "gfx/interface/icons/trade_icons/max_tariffs.dds",
    "gfx/interface/icons/invention_icons/carbon_capture_and_storage.dds",
}
# Policy rows still on a borrowed icon, marked `# Placeholder Icon` in the .gui
# until the icon pipeline paints theirs (icon_prompts.py's `gw` category has
# the subject; docs/systems/global_warming_gui_icons.md lists them). None since
# icon batch 9 painted Aerosol Injection's.
PLACEHOLDER_POLICY_ICONS = {}
# The two marks that stay vanilla by design.
VANILLA_MARKS = {"gfx/interface/icons/generic_icons/green_checkmark.dds",
                 "gfx/interface/icons/diplomatic_treaties_articles_icons/enforce_emissions_reduction.dds"}
# The Fossil Transition rows (#660) show the buildings' own vanilla icons.
TRANSITION_ICONS = {"coal": "gfx/interface/icons/building_icons/coal_mine.dds",
                    "oil": "gfx/interface/icons/building_icons/oil_rig.dds",
                    "power": "gfx/interface/icons/building_icons/power_plant.dds"}


class GwIconsTest(unittest.TestCase):
    """Each code, role, policy and pie is held to its #586 file (the UN's UnIconsTest)."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.overview = _type_body(cls.gui, "te_gw_overview_panel")
        cls.policies = _type_body(cls.gui, "te_gw_sec_policies")

    def test_every_tier_code_has_its_own_file(self):
        found = dict(re.findall(r"ScriptValue\('gw_disp_tier_code'\), '\(CFixedPoint\)(\d)' \)\]\"\s*"
                                r"texture = \"([^\"]+)\"", self.overview))
        self.assertEqual(found, {str(c): f"{GW_ICONS}tier_{t}.dds" for c, t in enumerate(TIERS)})

    def test_roles_and_penalty(self):
        leader = re.search(r"gw_is_market_leader_sgui'\)\.IsShown\( GuiScope\.SetRoot\( Country\.MakeScope \)\.End \)\]\"\s*"
                           r"texture = \"([^\"]+)\"", self.overview)
        member = re.search(r"gw_is_market_leader_sgui'\)\.IsShown\( GuiScope\.SetRoot\( Country\.MakeScope \)\.End \) \)\]\"\s*"
                           r"texture = \"([^\"]+)\"", self.overview)
        self.assertEqual(leader.group(1), f"{GW_ICONS}role_leader.dds")
        self.assertEqual(member.group(1), f"{GW_ICONS}role_member.dds")
        self.assertRegex(self.overview, rf'tooltip = "gw_cond_penalty_tt"\s*size = \{{ 238 70 \}}\s*'
                                        rf'blockoverride "caption" \{{\s*text = "gw_ov_penalty_caption"\s*\}}\s*'
                                        rf'blockoverride "icons" \{{\s*icon = \{{\s*size = \{{ 100% 100% \}}\s*'
                                        rf'texture = "{re.escape(GW_ICONS)}penalty\.dds"')

    def test_every_policy_has_its_own_file(self):
        """GW-12: no two rows share an icon. A row on a placeholder says so."""
        seen = []
        for p in ROWS:
            path = CAPTURE_ICONS.get(p) or PLACEHOLDER_POLICY_ICONS.get(p, f"{GW_ICONS}policy_{p}.dds")
            mark = r" # Placeholder Icon" if p in PLACEHOLDER_POLICY_ICONS else ""
            self.assertRegex(self.policies, rf"GetScriptedGui\('gw_active_{p}_sgui'\)\]\"\s*(?:#[^\n]*\n\s*)?"
                                            rf'blockoverride "row_icon" \{{\s*texture = "{re.escape(path)}"{mark}', p)
            seen.append(path)
        self.assertEqual(len(seen), len(set(seen)))
        # A placeholder is borrowed from outside the widget's own set.
        for path in [*PLACEHOLDER_POLICY_ICONS.values(), *CAPTURE_ICONS.values()]:
            self.assertFalse(path.startswith(GW_ICONS), path)

    def test_pies(self):
        for pie, key in (("pie_share", "gw_ov_pie_share"), ("pie_cut", "gw_ov_pie_cut")):
            self.assertRegex(self.overview, rf'texture = "{re.escape(GW_ICONS)}{pie}\.dds"\s*\}}\s*'
                                            rf'blockoverride "label" \{{\s*text = "{key}"')

    def test_every_programme_has_its_buildings_icon(self):
        body = _type_body(self.gui, "te_gw_sec_transition")
        for key, path in TRANSITION_ICONS.items():
            self.assertRegex(body, rf"GetScriptedGui\('rt_active_{key}_sgui'\)\]\"\s*"
                                   rf'blockoverride "row_icon" \{{\s*texture = "{re.escape(path)}"', key)

    def test_no_placeholder_left(self):
        textures = set(re.findall(r'texture = "(gfx/[^"]+)"', self.gui))
        self.assertEqual(textures & OLD_PLACEHOLDERS, set())
        icons = textures - NOT_ICONS - VANILLA_MARKS - set(TRANSITION_ICONS.values()) - {
            "gfx/interface/icons/un_icons/pie_rest.dds", "gfx/interface/icons/un_icons/pie_members.dds"} - set(
            PLACEHOLDER_POLICY_ICONS.values()) - set(CAPTURE_ICONS.values())
        self.assertTrue(all(t.startswith(GW_ICONS) for t in icons), sorted(icons))
        self.assertEqual(len(icons), 7 + 2 + 1 + 11 + 2)   # tiers, roles, penalty, policies, pies


class IconsDocTest(unittest.TestCase):
    def test_every_icon_is_recorded(self):
        textures = set(re.findall(r'texture = "(gfx/[^"]+)"', _read(GUI))) - NOT_ICONS
        doc = _read(ICONS_DOC)
        listed = set(re.findall(r"`(gfx/[^`]+\.dds)`", doc))
        listed |= {GW_ICONS + n for n in re.findall(r"`([a-z_]+\.dds)`", doc)}
        self.assertTrue(textures)
        self.assertEqual(textures - listed, set(), "textures missing from the icons doc")



MARKET = os.path.join(REPO, "gui", "market_panel.gui")
TAB_SGUIS = os.path.join(REPO, "common", "scripted_guis", "te_system_tab_sguis.txt")
TAB_WIDGETS = os.path.join(REPO, "gui", "te_system_tab_widgets.gui")
BUTTONS = os.path.join(REPO, "common", "scripted_buttons", "global_warming_buttons.txt")
RT_BUTTONS = os.path.join(REPO, "common", "scripted_buttons", "resource_transition_buttons.txt")
GW_TAB_GATE = "GetScriptedGui('te_market_global_warming_tab_sgui').IsShown( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"
GW_TAB_UNLOCK = "GetScriptedGui('te_market_global_warming_tab_unlock_sgui')"
OWN_MARKET = "MarketPanel.GetMarket.IsSame( GetPlayer.GetCapital.GetMarket )"
BUTTONS_TAG = "### TE: Climate and Reserve tabs (te_global_warming, te_strategic_reserve) ###"
LEADER = "MarketPanel.GetMarket.GetOwner"   # the shown market's leader, as a Country datacontext
LEADER_GATE = ("GetScriptedGui('te_market_global_warming_leader_sgui').IsShown( "
               "GuiScope.SetRoot( MarketPanel.GetMarket.GetOwner.MakeScope ).End )")
MARKET_BLOCK = 'block "gw_market_country" {'
MARKET_DEFAULT = 'datacontext = "[JournalEntry.GetCountry]"'
# The types whose every read is the section's Country (block gw_market_country on
# te_gw_sec_policies' root; the row and button types are used only there).
COUNTRY_TYPES = ["te_gw_sec_policies", "gw_policy_row", "gw_adopt_button", "gw_repeal_button"]
# The market cells' texts that say "our" or "we", each switched on IsLocalPlayer.
OUR_KEYS = ["gw_cond_role_tt", "gw_ov_treaty_tt", "gw_emis_market_label", "gw_cond_emis_tt",
            "gw_emis_capture_tt", "gw_cond_share_tt"]
# Vanilla's five Market tabs (1.15.3 added Straits), as market_panel.gui has them:
# slot, tab name, label, tooltip (vanilla gives Members none) and the selected
# half's label.
VANILLA_TABS = [("first", "default", "MARKET_PANEL_DETAILS_TAB_LABEL", "MARKET_PANEL_DETAILS_TAB_LABEL",
                 "MARKET_PANEL_DETAILS_TAB_LABEL_BOLD"),
                ("second", "world_market_trade", "MARKET_PANEL_WORLD_MARKET_TRADE", "MARKET_PANEL_WORLD_MARKET_TRADE",
                 "MARKET_PANEL_WORLD_MARKET_TRADE"),
                ("third", "straits", "MARKET_PANEL_STRAITS_TAB_LABEL", "MARKET_PANEL_STRAITS_TAB_LABEL",
                 "MARKET_PANEL_STRAITS_TAB_LABEL_BOLD"),
                ("fourth", "food_security", "MARKET_PANEL_FOOD_SECURITY_TAB_LABEL",
                 "MARKET_PANEL_FOOD_SECURITY_TAB_LABEL", "MARKET_PANEL_FOOD_SECURITY_TAB_LABEL"),
                ("fifth", "states", "MARKET_PANEL_STATES_TAB_LABEL", None, "MARKET_PANEL_STATES_TAB_LABEL_BOLD")]
# The width budget (style guide rule 3) at the tab font, and one slot of seven:
# the panel's 540 less the strip's 3 + 3 margin and its two 5-wide dividers.
# Seven slots leave no room for the budget's 10% margin: the mod's two labels
# fit a slot at the tab font alone, and the owner kept both tabs on the panel
# knowing the strip runs tight (2026-12-01; on the 1.15.3 play-test list).
TAB_UNITS, TAB_MARGIN = 10.0, 1.1
SEVEN_SLOT = (540 - 6 - 10) / 7


def _te_blocks(text, tag):
    """Each block of market_panel.gui opened by `tag`, up to its END TE line."""
    out = []
    start = text.find(tag)
    while start != -1:
        end = text.index("### END TE ###", start)
        out.append(text[start:end])
        start = text.find(tag, end)
    return out


def _widget_with(text, line, start=None):
    """The body of the widget whose own property `line` is: from the opener
    before it to its matching close. `start` picks an occurrence."""
    at = text.index(line) if start is None else start
    depth = 0
    for j in range(at, -1, -1):
        if text[j] == "}":
            depth += 1
        elif text[j] == "{":
            if depth == 0:
                return _block_from(text, j + 1)
            depth -= 1
    raise AssertionError(f"no widget holds {line!r}")


def _market_cells(overview):
    """The bodies of the overview's five market-part widgets (those carrying
    block "gw_market_country"). Since GW-15 the tier and penalty cells, which
    read the player's own entry, sit in a row of their own, outside them."""
    cells = [_widget_with(overview, MARKET_BLOCK, start=m.start())
             for m in re.finditer(re.escape(MARKET_BLOCK), overview)]
    for world in ('tooltip = "gw_ov_tier_tt"', 'tooltip = "gw_cond_penalty_tt"'):
        assert world not in cells[0], world
    return cells


def _strip(text):
    """The body of the Market panel's tab strip."""
    m = re.search(r"(?m)^\t\t\tte_tab_buttons_seven = \{", text)
    assert m, "no te_tab_buttons_seven strip"
    return _block_from(text, m.end())


def _overrides(body):
    """{blockoverride name: its body, whitespace collapsed}, for one-level blocks."""
    return {m.group(1): " ".join(m.group(2).split())
            for m in re.finditer(r'blockoverride "(\w+)" \{([^{}]*)\}', body)}


def _label_units(text):
    """A label's width in GUI units, formatting dropped."""
    text = re.sub(r"#\w+ |#!", "", text)
    return len(text) * TAB_UNITS * TAB_MARGIN


def _txt_block(text, name):
    return _top_level(text, name)


# The "?" in a tab's header hides for an observer (test_te_help_pages.py).
OBSERVER = 'visible = "[Not( GetMetaPlayer.IsObserver )]"'


def _ambient_reads(text):
    """What the widget file reads of the Market panel's ambient Market, or of
    the player. Left out: the Help page's body and popup, whose rule gate and
    title read the player, as a popup must (test_te_help_pages.py); and two
    reads in the tab's body that are the tab's own, as in every host
    (test_te_system_tab_bodies.py), its gate, in the tab_gate override, and
    the observer gate on its header's "?". The rest of the body counts like
    any section."""
    body = _type_body(text, "te_gw_tab_body")
    m = re.search(r'blockoverride "tab_gate" \{', body)
    assert m, "te_gw_tab_body has no tab_gate"
    gate = _block_from(body, m.end())
    assert (text.count(body), body.count(gate), body.count(OBSERVER)) == (1, 1, 1)
    text = text.replace(body, body.replace(gate, "").replace(OBSERVER, ""))
    text = text.replace("type te_global_warming_help_body = flowcontainer {"
                        + _type_body(text, "te_global_warming_help_body"), "")
    text = text.replace("type te_global_warming_help_popup = te_ui_help_popup {"
                        + _type_body(text, "te_global_warming_help_popup"), "")
    code = "\n".join(line.split("#", 1)[0] for line in text.splitlines())
    return re.findall(r"(?<![\w.'])(Market|GetPlayer|GetMetaPlayer)\.\w+", code)


def _gui_block(text, name):
    """The contents of `block "<name>" { … }` in a GUI type."""
    m = re.search(rf'\bblock "{name}" \{{', text)
    assert m, name
    depth = 0
    for k in range(m.end() - 1, len(text)):
        depth += {"{": 1, "}": -1}.get(text[k], 0)
        if depth == 0:
            return text[m.end():k]
    raise AssertionError(f"unclosed block {name}")


class MarketTabTest(unittest.TestCase):
    """The Market panel's Climate tab (style guide rule 9; feasibility §5.1): the
    journal entry's own composers under GetPlayerJournalEntry, gated, greyed
    until the entry runs, and ending with Open Journal Entry. Also the strip it
    sits on: te_tab_buttons_seven, with vanilla's five tabs unchanged."""

    @classmethod
    def setUpClass(cls):
        cls.market = _read(MARKET)
        cls.buttons = _te_blocks(cls.market, BUTTONS_TAG)
        cls.content = _te_blocks(cls.market, "### TE: Climate tab (te_global_warming) ###")
        # the tab's body, which the Timeline Extended window's tab mounts too
        # (test_te_system_tab_bodies.py checks the mounts)
        cls.body = _type_body(_read(GUI), "te_gw_tab_body")

    def _gw_buttons(self):
        return {k: v for k, v in _overrides(self.buttons[0]).items() if k.startswith("sixth_button")}

    def test_one_button_block_and_one_content_block(self):
        self.assertEqual(len(self.buttons), 1)
        self.assertEqual(len(self.content), 1)
        self.assertIn('name = "te_market_global_warming_tab"', self.content[0])
        self.assertIn("visible = \"[InformationPanel.IsTabSelected('te_global_warming')]\"", self.content[0])

    def test_the_strip_has_seven_slots(self):
        fixed_top = self.market[self.market.index('blockoverride "fixed_top"'):
                                self.market.index('blockoverride "scrollarea_content"')]
        self.assertNotRegex(fixed_top, r"(?<!\w)tab_buttons = \{")
        self.assertIn("te_tab_buttons_seven = {", fixed_top)
        self.assertIn("type te_tab_buttons_seven = hbox", _read(TAB_WIDGETS))
        # The type change is marked as the mod's, as every changed vanilla line is.
        comment = fixed_top[:fixed_top.index("te_tab_buttons_seven = {")]
        self.assertIn("### TE: Climate and Reserve tabs", comment)

    def test_vanillas_five_tabs_are_unchanged(self):
        expected = {}
        for slot, tab, label, tooltip, selected in VANILLA_TABS:
            expected[f"{slot}_button"] = f'text = "{label}"'
            if tooltip:
                expected[f"{slot}_button_tooltip"] = f'tooltip = "{tooltip}"'
            expected[f"{slot}_button_click"] = f"onclick = \"[InformationPanel.SelectTab('{tab}')]\""
            expected[f"{slot}_button_visibility"] = f"visible = \"[InformationPanel.IsTabSelected('{tab}')]\""
            expected[f"{slot}_button_visibility_checked"] = (
                f"visible = \"[Not( InformationPanel.IsTabSelected('{tab}') )]\"")
            expected[f"{slot}_button_selected"] = f'text = "{selected}"'
        expected["first_button_name"] = 'name = "tutorial_highlight_market_details"'
        found = {k: v for k, v in _overrides(_strip(self.market)).items()
                 if k.split("_")[0] in ("first", "second", "third", "fourth", "fifth")}
        self.assertEqual(found, expected)
        # ...and they come before the mod's two, which are all in the marked block.
        strip = _strip(self.market)
        self.assertLess(strip.index('blockoverride "fifth_button_selected"'), strip.index(BUTTONS_TAG))
        for slot in ("sixth", "seventh"):
            self.assertEqual(strip.count(f'blockoverride "{slot}_button'), self.buttons[0].count(f'blockoverride "{slot}_button'))

    def test_the_climate_tab_is_slot_six(self):
        halves = self._gw_buttons()
        self.assertEqual(set(halves), {"sixth_button", "sixth_button_tooltip", "sixth_button_click",
                                       "sixth_button_visibility", "sixth_button_visibility_checked",
                                       "sixth_button_selected"})
        self.assertEqual(halves["sixth_button"], 'text = "te_market_tab_global_warming"')
        self.assertEqual(halves["sixth_button_selected"], 'text = "te_market_tab_global_warming"')

    def test_the_tab_composes_the_journal_roots_types_in_order(self):
        """On the player's own market, the roots' types in the entry's order;
        on another, the same order with the status composer's two sections
        composed one by one (Mitigation Policies under the leader's entry)."""
        body = self.content[0]
        own = _widget_with(body, f'visible = "[{OWN_MARKET}]"')
        foreign = _widget_with(body, f'visible = "[Not( {OWN_MARKET} )]"')
        roots = [wrapped for _, wrapped in ROOTS.values()]
        self.assertEqual(re.findall(r"^\t+(te_\w+) = \{", own, re.M), roots[:2])
        status = re.findall(r"^\t\t(te_gw_sec_\w+) = \{", _type_body(_read(GUI), "te_gw_status_sections"), re.M)
        self.assertEqual(re.findall(r"^\t+(te_\w+) = \{", foreign, re.M),
                         roots[:1] + [s for s in status if s not in OWN_MARKET_ONLY])
        # The two views are the host's override of the body's market view,
        # whose default, the window's, is the own-market one.
        self.assertIn('blockoverride "te_gw_tab_market_view"', body)
        view = _gui_block(self.body, "te_gw_tab_market_view")
        self.assertEqual(re.findall(r"^\t+(te_\w+) = \{", view, re.M), roots[:2])
        # The reference sections follow the view, as the entry's third root does.
        layout = _gui_block(self.body, "te_gw_tab_layout")
        rest = layout[layout.index(view) + len(view):]
        self.assertEqual(re.findall(r"^\t+(te_\w+) = \{\}", rest, re.M), roots[2:])
        # The link back to the entry is the frame's, after every section.
        self.assertNotIn('blockoverride "tab_open_journal" ', self.body)

    def test_the_gate_sits_above_the_journal_entry_datacontext(self):
        """The frame's blocks: the header outside the gate, the gate on the
        datacontext's parent (te_system_tab_frame, its fixed 520 column)."""
        self.assertRegex(_read(GUI), r"type te_gw_tab_body = te_system_tab_frame \{")
        o = _overrides(self.body)
        self.assertEqual(o["tab_gate"], f'visible = "[{GW_TAB_GATE}]"')
        self.assertEqual(o["tab_entry"], "datacontext = \"[GetPlayerJournalEntry('je_global_warming')]\"")
        head = self.body[self.body.index('blockoverride "tab_header"'):self.body.index('blockoverride "tab_gate"')]
        self.assertIn('text = "je_global_warming"', head)

    def test_the_button_is_greyed_until_the_entry_runs(self):
        halves = self._gw_buttons()
        self.assertEqual(halves["sixth_button_click"],
                         f'enabled = "[{GW_TAB_GATE}]" onclick = "[InformationPanel.SelectTab(\'te_global_warming\')]"')
        self.assertIn(f"{GW_TAB_UNLOCK}.IsValidTooltip(", halves["sixth_button_tooltip"])
        self.assertIn("'te_market_tab_global_warming_tt'", halves["sixth_button_tooltip"])
        self.assertIn("'te_market_tab_global_warming_locked_tt'", halves["sixth_button_tooltip"])
        for half in ("sixth_button_visibility", "sixth_button_visibility_checked"):
            self.assertIn("IsTabSelected('te_global_warming')", halves[half], half)
            self.assertIn(f"{GW_TAB_UNLOCK}.IsShown(", halves[half], half)
        for key in ("te_market_tab_global_warming", "te_market_tab_global_warming_tt",
                    "te_market_tab_global_warming_locked_tt", "te_market_global_warming_open_journal_tt",
                    "gw_entry_unlock_tt"):
            self.assertTrue(_loc_value(key), key)

    def test_climate_shows_on_every_market(self):
        """The tab button does not ask which market the panel shows (the
        Reserve tab's does); the content does, to pick whose market it shows."""
        self.assertNotIn("IsSame", " ".join(self._gw_buttons().values()))
        self.assertEqual(self.content[0].count(f'visible = "[{OWN_MARKET}]"'), 1)
        self.assertEqual(self.content[0].count(f'visible = "[Not( {OWN_MARKET} )]"'), 1)

    def test_another_markets_parts_read_its_leader_as_a_country(self):
        """The market parts on another market read its leader as a Country
        datacontext, never another country's journal entry (gotcha #35): the
        intro line, and the overview and the policies through their
        gw_market_country block. Each sits under the gate on the leader's entry
        running, and never carries a visible of its own."""
        body = self.content[0]
        self.assertEqual(re.findall(r"\.GetJournalEntry\(", body + self.body), [])
        self.assertEqual(re.findall(r"GetPlayerJournalEntry\('(\w+)'\)", body + self.body), ["je_global_warming"])
        foreign = _widget_with(body, f'visible = "[Not( {OWN_MARKET} )]"')
        sites = [m.start() for m in re.finditer(re.escape(f'datacontext = "[{LEADER}]"'), foreign)]
        self.assertEqual(len(sites), 3)   # the intro line, the overview's market cells, the policies
        for at in sites:
            gate = foreign.rfind(f'visible = "[{LEADER_GATE}]"', 0, at)
            self.assertNotEqual(gate, -1)
            gated = _widget_with(foreign, f'visible = "[{LEADER_GATE}]"', start=gate)
            self.assertIn(foreign[at:at + 50], gated)
            opener = max(foreign.rfind("flowcontainer = {", 0, at), foreign.rfind("blockoverride", 0, at))
            self.assertNotIn("visible", foreign[opener:at])
        for section in ("te_gw_overview_panel", "te_gw_sec_policies"):
            self.assertRegex(foreign, section + r' = \{\s*blockoverride "gw_market_country" \{\s*'
                                      + re.escape(f'datacontext = "[{LEADER}]"') + r"\s*\}\s*\}", section)
        self.assertRegex(foreign, re.escape(f'datacontext = "[{LEADER}]"') + r'\s*parentanchor = hcenter\s*'
                                  r'gw_text = \{\s*align = hcenter\|nobaseline\s*text = "te_market_gw_foreign_intro"')
        # Top Emitters stays the player's: no Country override reaches it.
        self.assertIn("te_gw_sec_emitters = {}", foreign)
        self.assertNotIn("te_gw_sec_emitters", _widget_with(foreign, f'visible = "[{LEADER_GATE}]"', start=foreign.rfind(
            f'visible = "[{LEADER_GATE}]"', 0, foreign.index("te_gw_sec_policies"))))
        # Until the leader's entry runs, one line says so.
        self.assertRegex(foreign, r'visible = "\[Not\( ' + re.escape(LEADER_GATE) + r' \)\]"\s*'
                                  r'align = hcenter\|nobaseline\s*text = "te_market_gw_foreign_pending"')
        gate = _txt_block(_read(TAB_SGUIS), "te_market_global_warming_leader_sgui")
        self.assertIn("is_shown = { has_journal_entry = je_global_warming }", gate)
        self.assertIn(f"{LEADER}.MakeScope", LEADER_GATE)

    def test_each_market_part_reads_country_from_a_block(self):
        """The overview's five market parts and the policies' root carry block
        gw_market_country, whose default is the entry's own country, so the
        journal and the own-market view read as they did. Inside them every
        read is `Country`; outside them, the overview still reads the player's
        JournalEntry (the temperature, the tier, the penalty, the world rows)."""
        gui = _read(GUI)
        ov = _type_body(gui, "te_gw_overview_panel")
        self.assertEqual(ov.count(MARKET_BLOCK), 5)
        cells = [_block_from(ov, m.end()) for m in re.finditer(re.escape(MARKET_BLOCK), ov)]
        self.assertEqual([" ".join(c.split()) for c in cells], [MARKET_DEFAULT] * 5)
        self.assertRegex(ov, r"### Row 2:[^\n]*\n[^\n]*\n\t+flowcontainer = \{[^{}]*" + re.escape(MARKET_BLOCK))
        self.assertRegex(ov, r"### Row 5:[^\n]*\n[^\n]*\n\t+flowcontainer = \{[^{}]*" + re.escape(MARKET_BLOCK))
        for tip in ("gw_cond_emis_tt", "gw_emis_capture_tt"):
            self.assertRegex(ov, r"gw_value_row = \{\s*" + re.escape(MARKET_BLOCK) + r"\s*" + re.escape(MARKET_DEFAULT)
                             + rf'\s*\}}\s*tooltip = "{tip}"', tip)
        # Inside the market cells every read is Country; outside, none is.
        for cell in _market_cells(ov):
            self.assertNotIn("JournalEntry", cell.replace(MARKET_DEFAULT, ""))
        rest = ov
        for m in re.finditer(re.escape(MARKET_BLOCK), ov):
            rest = rest.replace(_widget_with(ov, MARKET_BLOCK, start=m.start()), "")
        self.assertEqual(re.findall(r"(?<![\w.'])Country\.\w+", rest), [])
        self.assertIn("JournalEntry.GetCountry.MakeScope.ScriptValue('gw_disp_tier_code')", rest)
        # The policies: the block on the root, and nothing but Country below it.
        pol = _type_body(gui, "te_gw_sec_policies")
        self.assertRegex(pol, r"^\s*direction = vertical\s*parentanchor = hcenter\s*ignoreinvisible = yes\s*spacing = 4\s*"
                              + re.escape(MARKET_BLOCK) + r"\s*" + re.escape(MARKET_DEFAULT))
        for name in COUNTRY_TYPES:
            body = _type_body(gui, name).replace(MARKET_DEFAULT, "")
            self.assertNotIn("JournalEntry", body, name)
        # The journal's roots instance both types bare, so the defaults hold there.
        root = gui.split('name = "widget_je_gw_overview"', 1)[1]
        self.assertIn("te_gw_overview_panel = {}", root[:root.index("\n}\n") + 1])
        self.assertIn("te_gw_sec_policies = {}", _type_body(gui, "te_gw_status_sections"))

    def test_the_market_parts_loc_reads_country(self):
        """The loc the market parts show reads Country, never JournalEntry, so
        it follows the block's datacontext; the tier and penalty keys in row 1
        stay on the player's JournalEntry."""
        gui = _read(GUI)
        ov = _type_body(gui, "te_gw_overview_panel")
        parts = _market_cells(ov) + [_type_body(gui, n) for n in COUNTRY_TYPES]
        keys = set()
        for part in parts:
            keys |= set(re.findall(r'(?:text|tooltip) = "(\w+)"', part)) | set(re.findall(r"'(gw_\w+)'", part))
        seen, stack = set(), sorted(keys)
        while stack:
            k = stack.pop()
            if k in seen:
                continue
            seen.add(k)
            try:
                value = _loc_value(k)
            except AssertionError:
                continue
            stack += re.findall(r"'(\w+)'", value)
            self.assertNotIn("JournalEntry", value, k)
        self.assertIn("gw_emis_market_value", seen)
        self.assertIn("gw_btn_not_ours_tt", seen)
        self.assertIn("[Country.GetName]", _loc_value("te_market_gw_foreign_intro"))

    def test_the_controls_are_greyed_off_the_players_entry(self):
        """Adopt and Repeal act only for the local player: greyed, with a
        tooltip naming the leader, on anyone else's Country; the handlers'
        effects also require is_player. In the journal the section's Country
        is the player's, so the button reads as before."""
        gui = _read(GUI)
        for name, op in (("gw_adopt_button", "0"), ("gw_repeal_button", "1")):
            body = _type_body(gui, name)
            scope = f"GuiScope.SetRoot( Country.MakeScope ).AddScope( 'op', MakeScopeValue( '(CFixedPoint){op}' ) ).End"
            self.assertIn(f'enabled = "[And( Country.IsLocalPlayer, ScriptedGui.IsValid( {scope} ) )]"', body, name)
            self.assertIn(f'onclick = "[ScriptedGui.Execute( {scope} )]"', body, name)
            self.assertIn("tooltip = \"[SelectLocalization( Country.IsLocalPlayer, Concatenate( "
                          f"ScriptedGui.IsValidTooltip( {scope} )", body, name)
            self.assertTrue(body.rstrip().endswith("'gw_btn_not_ours_tt' )]\""), name)
        self.assertIn("[Country.GetName]", _loc_value("gw_btn_not_ours_tt"))
        sguis = _read(SGUIS)
        for p in ROWS:
            handler = _top_level(sguis, f"gw_policy_{p}_sgui")
            effect = _block_from(handler, handler.index("effect = {") + len("effect = {"))
            limits = re.findall(r"limit = \{ ([^}]*) \}", effect)
            self.assertEqual(limits, ["scope:op = 0 is_player = yes", "scope:op = 1 is_player = yes"], p)
            valid = _block_from(handler, handler.index("is_valid = {") + len("is_valid = {"))
            self.assertNotIn("is_player", valid, p)   # the tooltip's conditions are unchanged

    def test_our_labels_switch_on_the_same_test(self):
        """A label or tooltip of the market cells that says "our" or "we"
        picks its wording on Country.IsLocalPlayer: the journal's text for the
        player's own country, the market's for a leader's."""
        for key in OUR_KEYS:
            self.assertEqual(_loc_value(key), f"[SelectLocalization( Country.IsLocalPlayer, "
                                              f"'{key}_ours', '{key}_theirs' )]", key)
            theirs = _loc_value(f"{key}_theirs")
            self.assertTrue(_loc_value(f"{key}_ours"), key)
            self.assertNotRegex(theirs, r"\b([Oo]ur|[Oo]urs|[Ww]e|[Uu]s)\b", key)
        for key in ("gw_ov_pie_share_value", "gw_ov_pie_share_pending"):
            self.assertTrue(_loc_value(key).startswith("[SelectLocalization( Country.IsLocalPlayer, "
                                                       "'gw_ov_share_ours', 'gw_ov_share_theirs' )] "), key)
        self.assertIn("[SelectLocalization( Country.IsLocalPlayer, 'gw_ov_cut_policies_ours', "
                      "'gw_ov_cut_policies_theirs' )]", _loc_value("gw_ov_pie_cut_tt"))
        # ...and every one of them is a market cell's.
        ov = _type_body(_read(GUI), "te_gw_overview_panel")
        for key in OUR_KEYS:
            self.assertIn(f'"{key}"', ov, key)

    def test_the_market_cells_read_no_players_only_figure(self):
        """The data audit: what the leader's cells read exists for an AI
        leader. The market figures are written for every market leader each
        year (no is_player on the site that writes them); the players-only
        snapshots (Top Emitters' rows, the history store) feed only sections
        that stay the player's."""
        ov = _type_body(_read(GUI), "te_gw_overview_panel")
        pol = _type_body(_read(GUI), "te_gw_sec_policies")
        for players_only in ("gw_disp_emitters_", "gw_emitter_", "te_hist"):
            self.assertNotIn(players_only, ov + pol, players_only)
        pulse = _read(os.path.join(REPO, "common", "on_actions", "extra_on_actions.txt"))
        at = pulse.index("gw_snapshot_market_emissions_effect = yes")
        site = pulse[pulse.rindex("if = {", 0, at):at]
        self.assertIn("owner.market_capital = THIS", site)
        self.assertNotIn("is_player", site)

    def test_the_tooltip_has_three_branches(self):
        """Open: the tab's own tooltip. Conditions met but the entry not
        running: te_system_tab_met_tt, since IsValidTooltip prints nothing for
        a passing test. Otherwise: the locked line and the checklist."""
        root = "GuiScope.SetRoot( GetPlayer.MakeScope ).End"
        expected = (f"tooltip = \"[SelectLocalization( {GW_TAB_GATE}, 'te_market_tab_global_warming_tt', "
                    f"SelectLocalization( {GW_TAB_UNLOCK}.IsValid( {root} ), 'te_system_tab_met_tt', "
                    f"Concatenate( Localize( 'te_market_tab_global_warming_locked_tt' ), "
                    f"{GW_TAB_UNLOCK}.IsValidTooltip( {root} ) ) ) )]\"")
        self.assertEqual(self._gw_buttons()["sixth_button_tooltip"], expected)
        met = _loc_value("te_system_tab_met_tt")
        self.assertTrue(met.startswith("#b Not open yet#!"), met)
        self.assertIn("conditions are met", met)

    def test_no_tab_icon(self):
        """System tabs carry no icon, as vanilla's tabs don't (the owner, 2026-09-30):
        none in a *_button_icon block, none as a text icon in the label."""
        self.assertEqual([k for k in _overrides(self.buttons[0]) if k.endswith("_icon")], [])
        self.assertNotIn("@", _loc_value("te_market_tab_global_warming"))

    def test_the_label_fits_one_of_seven_slots(self):
        """At the tab font, without the budget's margin (SEVEN_SLOT's note)."""
        self.assertLessEqual(_label_units(_loc_value("te_market_tab_global_warming")) / TAB_MARGIN, SEVEN_SLOT)

    def test_the_gates_read_the_rule_and_the_entry(self):
        sguis = _read(TAB_SGUIS)
        gate = _txt_block(sguis, "te_market_global_warming_tab_sgui")
        self.assertIn("has_journal_entry = je_global_warming", gate)
        unlock = _txt_block(sguis, "te_market_global_warming_tab_unlock_sgui")
        self.assertIn("is_valid = { gw_entry_unlocked = yes }", unlock)
        # The tab is on the strip whenever the greyed entry is in the journal:
        # under the rule, or with a restrictive transition law (#660), whose
        # entry opens with the rule off too.
        shown = re.search(r"is_shown = \{\s*OR = \{([^{}]*)\}\s*\}", unlock)
        self.assertTrue(shown, unlock)
        for clause in ("has_game_rule = global_warming_enabled", "rt_restrictive_transition_law = yes"):
            self.assertIn(clause, shown.group(1))
        self.assertRegex(_read(JE), r"is_shown_when_inactive = \{\s*OR = \{\s*has_game_rule = global_warming_enabled\s*"
                                    r"rt_restrictive_transition_law = yes\s*\}\s*\}")

    def test_the_checklist_is_the_entrys_own_test_in_one_line(self):
        trig = _top_level(_read(TRIGGERS), "gw_entry_unlocked")
        m = re.search(r"custom_tooltip = \{\s*text = gw_entry_unlock_tt", trig)
        self.assertTrue(m, trig)
        tested = _block_from(trig, trig.index("{", m.start()) + 1)
        tested = tested.split("text = gw_entry_unlock_tt", 1)[1]
        possible = _top_level(_read(JE), "je_global_warming")
        possible = _block_from(possible, possible.index("possible = {") + len("possible = {"))
        self.assertEqual(" ".join(tested.split()), " ".join(possible.split()))
        self.assertIn("0.1", _loc_value("gw_entry_unlock_tt"))

    def test_what_the_journal_draws_besides_the_roots_needs_nothing_in_the_tab(self):
        """§5.1: the goal bar, scripted bars, status text and human buttons."""
        je = _read(JE)
        # The overview draws the temperature bar; the marker hides the journal's own.
        self.assertIn('container = "custom_widget_container_7"', je)
        self.assertNotIn("scripted_progress_bar", je)
        # The status text is empty while the entry is active.
        self.assertEqual(_loc_value("je_global_warming_status_none"), "")
        # Every scripted button is the AI's.
        # Twenty-four climate buttons and six retirement programme buttons (#660).
        names = re.findall(r"(?m)^\tscripted_button = (\w+)", je)
        self.assertEqual(len(names), 30)
        buttons = _read(BUTTONS) + "\n" + _read(RT_BUTTONS)
        for name in names:
            self.assertRegex(_top_level(buttons, name), r"visible = \{\s*is_ai = yes", name)

    def test_top_emitters_needs_nothing_from_the_panel(self):
        """#590's section works in the tab as in the journal: it is composed
        there, its rows set their own State datacontext, its two list tooltips
        take a state root, and no type reads the panel's ambient Market."""
        self.assertIn("te_gw_sec_emitters = {}", _type_body(_read(GUI), "te_gw_status_sections"))
        emitters = _type_body(_read(GUI), "te_gw_sec_emitters")
        self.assertIn("datamodel = \"[JournalEntry.GetCountry.MakeScope.GetList('gw_te_top')]\"", emitters)
        self.assertIn("datacontext = \"[Scope.GetState]\"", emitters)
        self.assertIn("GetScriptedGui('gw_top_emitters_sgui').ExecuteTooltip( GuiScope.SetRoot( "
                      "JournalEntry.GetCountry.GetCapital.MakeScope ).End )", emitters)
        self.assertIn("GetScriptedGui('gw_te_members_sgui').ExecuteTooltip( GuiScope.SetRoot( State.MakeScope ).End )",
                      _loc_value("gw_te_row_tt"))
        sguis = _read(SGUIS)
        for name in ("gw_te_members_sgui", "gw_top_emitters_sgui"):
            self.assertIn("scope = state", _top_level(sguis, name), name)
        # In the tab's body, its gate and the "?"'s observer gate aside: both
        # are the tab's own, read through the player as in every host
        # (test_te_system_tab_bodies.py). The rest of the body is held like any
        # section: the whole type used to be left out, so a read added to its
        # content went unseen (#1338).
        text = _read(GUI)
        self.assertEqual(_ambient_reads(text), [])
        view = 'block "te_gw_tab_market_view" {'
        self.assertEqual(text.count(view), 1)
        for read in ("Market", "GetPlayer", "GetMetaPlayer"):
            with self.subTest(planted=read):
                self.assertEqual(_ambient_reads(text.replace(view, f'{view}\n\t\t\t\t\ttooltip = "[{read}.GetName]"')),
                                 [read])
        # Country is only ever the section's own (a gw_market_country block's),
        # never the panel's: none in Top Emitters, History or How.
        for name in ("te_gw_sec_emitters", "gw_emitter_row", "gw_emitter_header", "te_gw_sec_history"):
            self.assertEqual(re.findall(r"(?<![\w.'])Country\.\w+", _type_body(_read(GUI), name)), [], name)

    def test_one_visible_per_widget(self):
        for i, block in enumerate(self.buttons + self.content):
            stack = [0]
            for line in block.splitlines():
                s = line.strip()
                if s.startswith("visible ="):
                    stack[-1] += 1
                    self.assertLessEqual(stack[-1], 1, f"block {i}: two visibles near {s[:60]}")
                stack.extend([0] * line.count("{"))
                for _ in range(line.count("}")):
                    if len(stack) > 1:
                        stack.pop()


if __name__ == "__main__":
    unittest.main()
