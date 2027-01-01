"""The Colonial Empire panels' layout (docs/guides/gui_style_guide.md): the
section order, the collapse defaults, the overview and its gates, and where
the explanations went. Modelled on test_un_layout.py."""
import functools
import glob
import json
import os
import re
import subprocess
import unittest

import gui_test_helpers
from gui_test_helpers import assert_wide_matches_narrow
from je_test_helpers import entry_text, old_block, outcome_texts
from scripts.generators import gen_te_systems_window as window_gen

REPO = os.path.dirname(os.path.abspath(__file__))
GUI = os.path.join(REPO, "gui", "journal_entry_widgets", "colonial_empire_widget.gui")
JE = os.path.join(REPO, "common", "journal_entries", "je_colonial_empire.txt")
VALUES = os.path.join(REPO, "common", "script_values", "colonial_empire_values.txt")
DISPLAY = os.path.join(REPO, "common", "scripted_effects", "colonial_empire_display_effects.txt")
DECOLONIZATION = os.path.join(REPO, "common", "scripted_effects", "decolonization.txt")
CONCEPTS = os.path.join(REPO, "common", "game_concepts", "extra_concepts.txt")
LOC_DIR = os.path.join(REPO, "localization", "english")

# The entry's live sections, then the two that outlive it (our stance and the
# colonial powers, owner 2026-11-03), which the tab shows alone without it.
STATUS = ["te_ce_sec_holdings", "te_ce_sec_stability", "te_ce_sec_pressure", "te_ce_sec_programmes",
          "te_ce_sec_stance", "te_ce_sec_powers"]
REFERENCE = ["te_ce_sec_history"]
ROOTS = {   # root name -> (what it instances, the journal container it is attached to)
    "widget_je_colonial_empire_overview": ("te_ce_overview_panel", "custom_widget_container_1"),
    "widget_je_colonial_empire_status": ("te_ce_status_sections", "custom_widget_container_2"),
    "widget_je_colonial_empire_reference": ("te_ce_reference_sections", "custom_widget_container_3"),
}
OLD_ROOTS = ["widget_je_colonial_empire", "widget_je_colonial_empire_history"]
OLD_FLAGS = ["colonial_empire_history_open", "colonial_empire_pressure_open",
             "colonial_empire_decisions_closed", "colonial_empire_territories_open",
             # How the Colonial Empire Works, now a Help page (test_te_help_pages.py)
             "colonial_empire_how_open"]
PROGRAMMES = ("invest", "garrison", "assimilation")

# The explanations "How the Colonial Empire Works" holds, and the live
# sections they must not reappear in.
HOW_KEYS = ["je_colonial_empire_how_bar_1", "je_colonial_empire_how_bar_2", "je_colonial_empire_how_bar_3",
            "je_colonial_empire_how_moves", "je_colonial_empire_how_pressure", "je_colonial_empire_how_stance",
            "je_colonial_empire_how_programmes", "je_colonial_empire_how_decolonization"]
# Its topics, in order: the subheadings over those explanations.
HOW_SUBS = ["je_colonial_empire_how_sub_bar", "je_colonial_empire_how_sub_moves", "je_colonial_empire_how_sub_pressure",
            "je_colonial_empire_how_sub_stance", "je_colonial_empire_how_sub_programmes",
            "je_colonial_empire_how_sub_decolonization"]
RETIRED_KEYS = ["je_colonial_empire_status_summary", "je_colonial_empire_ov_pie_label",
                "je_colonial_empire_bar_headline", "je_colonial_empire_band_headline",
                "je_colonial_empire_conditions_body", "je_colonial_empire_phase_row",
                "je_colonial_empire_candidates_row",
                # The Decolonization section and its candidate counts, and the
                # territory list's People column and nested header (2026-10-24:
                # Colonial Holdings, a button beside each target).
                "je_colonial_empire_candidates_eligible", "je_colonial_empire_candidates_eligible_tt",
                "je_colonial_empire_candidates_largest", "je_colonial_empire_candidates_largest_tt",
                "je_colonial_empire_candidates_round_table", "je_colonial_empire_candidates_round_table_tt",
                "je_colonial_empire_decision_release", "je_colonial_empire_decision_release_tt",
                "je_colonial_empire_decision_round_table", "je_colonial_empire_decision_round_table_tt",
                "je_colonial_empire_decisions_header", "je_colonial_empire_territories_header",
                "je_colonial_empire_territory_head_pop", "je_colonial_empire_territory_head_pop_tt",
                "je_colonial_empire_territory_pop",
                # The eight-slot lists' "+N more" hovers and captions, International
                # Pressure's text roster, the overview's holdings line and legend
                # note, and the programme rows' cost lines (the 2026-10-27 GUI
                # audit, CE-1 to CE-7).
                "je_colonial_empire_territories_more", "je_colonial_empire_territories_more_head",
                "je_colonial_empire_territories_more_tail", "je_colonial_empire_subjects_more",
                "je_colonial_empire_subjects_more_head", "je_colonial_empire_territory_more_line",
                "je_colonial_empire_territory_more_line_bloc", "je_colonial_empire_subject_more_line",
                "je_colonial_empire_territories_caption", "je_colonial_empire_subjects_caption",
                "je_colonial_empire_wars_caption", "je_colonial_empire_pressure_scaling_tt",
                "je_colonial_empire_pressure_share_tt", "je_colonial_empire_pressure_support_share_tt",
                "je_colonial_empire_pressure_share_note", "je_colonial_empire_pressure_support_share_note",
                "je_colonial_empire_condemner_entry_tt", "je_colonial_empire_supporter_entry_tt",
                "je_colonial_empire_pressure_quiet_tt", "je_colonial_empire_ov_legend_note",
                "je_colonial_empire_ov_held", "je_colonial_empire_cost_invest",
                "je_colonial_empire_cost_garrison", "je_colonial_empire_cost_assimilation"]
# The eleven drift groups, the monthly limit and the total, and where each reads.
# The three that iterate read the snapshot through guarded values.
TABLE = [("laws", "ScriptValue('colonial_stability_drift_laws')"),
         ("igs", "ScriptValue('colonial_stability_drift_igs')"),
         ("prestige", "ScriptValue('colonial_stability_drift_prestige')"),
         ("policies", "ScriptValue('colonial_stability_drift_policies')"),
         ("domestic", "ScriptValue('colonial_stability_drift_domestic')"),
         ("support", "ScriptValue('colonial_stability_drift_support')"),
         ("actors", "ScriptValue('colonial_stability_drift_actors')"),
         ("campaigns", "ScriptValue('colonial_stability_drift_campaigns')"),
         ("overreach", "ScriptValue('colonial_empire_disp_d_overreach')"),
         ("gp", "ScriptValue('colonial_empire_disp_d_gp')"),
         ("acceptance", "ScriptValue('colonial_empire_disp_d_acceptance')"),
         ("cap", "ScriptValue('colonial_stability_drift_cap_display')"),
         ("total", "ScriptValue('colonial_stability_drift_total_display')")]
# The eleven terms drawn as pillar bars; the monthly limit and the
# total are sums, so those two rows have no bar.
PILLARS = ["laws", "igs", "prestige", "policies", "domestic", "support", "actors", "campaigns", "overreach", "gp", "acceptance"]
READY = "GetScriptedGui('colonial_empire_display_ready').IsShown"


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def _strip_comments(text):
    """The text with every `#` comment blanked out (a `#` inside quotes is loc markup)."""
    out = []
    for line in text.split("\n"):
        in_quotes = False
        for i, ch in enumerate(line):
            if ch == '"':
                in_quotes = not in_quotes
            elif ch == "#" and not in_quotes:
                line = line[:i]
                break
        out.append(line)
    return "\n".join(out)


def _span(text, start):
    """Offsets of the brace block that opens at or after `start`."""
    open_at = text.index("{", start)
    depth = 0
    for j in range(open_at, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return open_at, j
    raise AssertionError("unbalanced braces")


def _type_body(text, name):
    m = re.search(rf"type {name} = \w+ \{{", text)
    assert m, f"no type {name}"
    a, b = _span(text, m.end() - 1)
    return text[a + 1:b]


def _block(text, name):
    m = re.search(rf"(?m)^{name} = \{{", text)
    assert m, f"no {name}"
    a, b = _span(text, m.end() - 1)
    return text[a + 1:b]


def _own_properties(body):
    """A block's text with its nested blocks cut out."""
    out, depth = [], 0
    for ch in body:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        elif depth == 0:
            out.append(ch)
    return "".join(out)


def _enclosing_visibles(text, pos):
    """The `visible` of every block around `pos`, innermost first."""
    found = []
    stack = []
    spans = []
    for i, ch in enumerate(text):
        if ch == "{":
            stack.append(i)
        elif ch == "}":
            spans.append((stack.pop(), i))
    for a, b in sorted((s for s in spans if s[0] < pos < s[1]), key=lambda s: s[0], reverse=True):
        m = re.search(r'\bvisible = "([^"]*)"', _own_properties(text[a + 1:b]))
        if m:
            found.append(m.group(1))
    return found


def _assert_rooted_at_the_player(case, row_type):
    """Gotcha #24: a hover inside a datamodel item sees the item's datacontext
    and nothing above it, so no tooltip of a list row may read JournalEntry,
    inline or through the loc key it names."""
    loc = _loc()
    for m in re.finditer(r'\btooltip = "([^"]*)"', row_type):
        value = m.group(1)
        reads = value if "[" in value else loc.get(value, "")
        with case.subTest(tooltip=value[:60]):
            case.assertNotIn("JournalEntry", reads)


_OURS = re.compile(r"^\[SelectLocalization\( Country\.IsLocalPlayer, '([\w.\-]+)', '([\w.\-]+)' \)\]$")


def _loc():
    """Every loc key's text. A key that chooses between the player's text and
    another country's on Country.IsLocalPlayer (spec § 6.8) reads as the
    player's, which is the panel's text as it was (another country's branch
    is test_te_system_tab_bodies.py's to check)."""
    keys = {}
    for path in glob.glob(os.path.join(LOC_DIR, "**", "*.yml"), recursive=True):
        for m in re.finditer(r'(?m)^ ([\w.\-]+):\d* "(.*)"\s*(?:#[^"\n]*)?$', _read(path)):
            keys[m.group(1)] = m.group(2)
    for key, value in list(keys.items()):
        m = _OURS.match(value)
        if m and m.group(1) in keys:
            keys[key] = keys[m.group(1)]
    return keys


class OrderTest(unittest.TestCase):
    def test_status_and_reference_order(self):
        gui = _read(GUI)
        for composer, expected in (("te_ce_status_sections", STATUS), ("te_ce_reference_sections", REFERENCE)):
            found = re.findall(r"^\t\t(te_ce_sec_\w+) = \{", _type_body(gui, composer), re.M)
            self.assertEqual(found, expected, composer)

    def test_composers_and_overview_are_gated_on_the_entry(self):
        """The entry's gate on the shown Country (National Info, spec
        2026-11-02-charts-help-national-info § 6.3): for the player it is the
        entry being active, and another country has no JournalEntry here."""
        gui = _read(GUI)
        gate = ("visible = \"[GetScriptedGui('te_window_colonial_empire_tab_sgui').IsShown( "
                "GuiScope.SetRoot( Country.MakeScope ).End )]\"")
        for name in ("te_ce_status_sections", "te_ce_reference_sections", "te_ce_overview_panel"):
            self.assertIn(gate, _own_properties(_type_body(gui, name)), name)
            self.assertNotIn("JournalEntry", _own_properties(_type_body(gui, name)), name)


class RootsTest(unittest.TestCase):
    def test_roots_are_thin_gated_wrappers(self):
        gui = _read(GUI)
        for root, (inner, _container) in ROOTS.items():
            with self.subTest(root=root):
                m = re.search(rf'(?m)^flowcontainer = \{{\s*name = "{root}"', gui)
                self.assertTrue(m, f"no root {root}")
                a, b = _span(gui, m.start())
                body = gui[a + 1:b]
                self.assertIn('visible = "[JournalEntry.IsActive]"', body)
                # the composer in te_je_country, the entry's Country (test_te_system_tab_bodies.py),
                # under the "?" at the top of the entry (test_te_help_pages.py)
                expected = ["te_help_row", "te_je_country"] if _container == "custom_widget_container_1" else ["te_je_country"]
                self.assertEqual(re.findall(r"(?m)^\t(\w+) = \{", body), expected)
                self.assertEqual(re.findall(r"(?m)^\tte_je_country = \{\n\t\t(\w+) = \{", body), [inner])
        for old in OLD_ROOTS:
            self.assertNotIn(f'name = "{old}"', gui, old)

    def test_the_entry_attaches_each_root_and_the_bar_marker(self):
        je = _read(JE)
        widgets = re.findall(r'widget = \{\s*gui = "([^"]+)"\s*name = "(\w+)"\s*container = "(\w+)"\s*\}', je)
        attached = {name: (gui, container) for gui, name, container in widgets}
        for root, (_inner, container) in ROOTS.items():
            self.assertEqual(attached.get(root),
                             ("gui/journal_entry_widgets/colonial_empire_widget.gui", container), root)
        # The overview draws the bar, so the journal panel's own bar block goes.
        self.assertEqual(attached.get("widget_te_je_bars_on_top_marker"),
                         ("gui/journal_entry_widgets/te_je_bars_on_top_marker.gui", "custom_widget_container_7"))
        self.assertEqual(len(widgets), 4)


class FlagTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _read(GUI)

    def test_section_flags_say_their_default(self):
        flags = set(re.findall(r"GetVariableSystem\.Toggle\('(\w+)'\)", self.text))
        self.assertEqual(len(flags), 8)
        for f in flags:
            self.assertRegex(f, r"^colonial_empire_\w+_(open|closed)$", f"section flag {f} does not say its default")
            negated = len(re.findall(rf"Not\(\s*GetVariableSystem\.Exists\('{f}'\)\s*\)", self.text))
            bare = len(re.findall(rf"GetVariableSystem\.Exists\('{f}'\)", self.text)) - negated
            if f.endswith("_closed"):   # shown unless closed: one bare (show-more), the rest negated
                self.assertEqual(bare, 1, f)
                self.assertGreaterEqual(negated, 2, f)
            else:                        # shown only when opened: one negated (show-more)
                self.assertEqual(negated, 1, f)
                self.assertGreaterEqual(bare, 2, f)

    def test_live_sections_open(self):
        for sec, flag in (("te_ce_sec_stability", "colonial_empire_stability_closed"),
                          ("te_ce_sec_pressure", "colonial_empire_pressure_closed"),
                          ("te_ce_sec_programmes", "colonial_empire_programmes_closed"),
                          ("te_ce_sec_holdings", "colonial_empire_holdings_closed"),
                          ("te_ce_sec_history", "colonial_empire_history_closed"),
                          ("te_ce_sec_stance", "colonial_empire_stance_closed"),
                          ("te_ce_sec_powers", "colonial_empire_powers_closed")):
            self.assertIn(f"GetVariableSystem.Toggle('{flag}')", _type_body(self.text, sec), sec)

    def test_how_it_works_is_the_help_page(self):
        """How the Colonial Empire Works is the Help page
        (te_colonial_empire_help_popup, on te_popup = help_colonial_empire),
        which only the "?" opens: the link at the panel's foot is gone, and its
        collapse flag with it (test_te_help_pages.py)."""
        text = _strip_comments(self.text)
        self.assertNotIn("te_ce_sec_how", text)
        self.assertIn("type te_colonial_empire_help_body = flowcontainer {", text)
        self.assertNotIn("colonial_empire_how_open", self.text)

    def test_no_section_is_an_exception(self):
        """Live lists stay open (owner, play-test round 2): International
        Pressure's old collapsed-for-cost exception is gone."""
        self.assertNotIn("AGAINST style rule 1", self.text)
        self.assertNotIn("except International Pressure", self.text)

    def test_no_old_flag_survives(self):
        for f in OLD_FLAGS:
            self.assertNotIn(f"'{f}'", self.text, f)


class OverviewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.body = _type_body(_read(GUI), "te_ce_overview_panel")

    def test_every_band_has_an_icon(self):
        codes = {int(n) for n in re.findall(
            r"ScriptValue\('colonial_empire_disp_tier'\), '\(CFixedPoint\)(\d+)'", self.body)}
        self.assertEqual(codes, {1, 2, 3, 4, 5})
        for band in ("solidified", "stable", "strained", "crumbling", "collapsing"):
            self.assertIn(f'text = "je_colonial_empire_band_{band}"', self.body, band)

    def test_programmes_light_from_the_scope_free_handlers(self):
        cells = [self.body[slice(*_span(self.body, m.start()))]
                 for m in re.finditer(r"te_ce_ov_programme = \{", self.body)]
        self.assertEqual(len(cells), len(PROGRAMMES))
        for p, cell in zip(PROGRAMMES, cells):
            with self.subTest(programme=p):
                gate = rf"GetScriptedGui\('colonial_empire_active_{p}_sgui'\)\.IsShown"
                self.assertRegex(cell, rf'blockoverride "lit" \{{\s*visible = "\[{gate}[^"]*"\s*'
                                       rf'tooltip = "je_colonial_empire_ov_{p}_on_tt"')
                self.assertRegex(cell, rf'blockoverride "unlit" \{{\s*visible = "\[Not\({gate}[^"]*"\s*'
                                       rf'tooltip = "je_colonial_empire_ov_{p}_off_tt"')

    def test_the_bar_row(self):
        """The row is te_ce_ov_bar_row. The player's is an item of the entry's
        own datamodel, under te_own_country_only: gotcha #24, a tooltip inside
        a datamodel item has no JournalEntry and no Country, so the row's is the
        engine's breakdown and the two of our own read GetPlayer. Another
        country's (National Info, no entry in context) is the row alone, on
        its defaults: the value from colonial_empire_live_bar, the hovers on
        Country, no hover of the row's own."""
        m = re.search(r'using = te_own_country_only\s*flowcontainer = \{\s*direction = vertical\s*ignoreinvisible = yes\s*'
                      r'datamodel = "\[JournalEntry\.GetScriptedProgressBars\]"\s*item = \{', self.body)
        self.assertTrue(m, "the player's bar is not read through the entry's own datamodel")
        # The guard sits on a wrapper whose only child holds the datamodel
        # (gotcha #42's proven form: a widget inside an invisible container is
        # not evaluated), with nothing that moves the row: no spacing.
        wrapper = gui_test_helpers.enclosing_block(self.body, m.start())
        own = gui_test_helpers.own_props(self.body[wrapper[0] + 1:wrapper[1]])
        self.assertEqual(re.sub(r"\s+", " ", own).strip(),
                         "parentanchor = hcenter using = te_own_country_only flowcontainer = {}")
        a, b = _span(self.body, m.end() - 1)
        item = self.body[a:b]
        self.assertIn("te_ce_ov_bar_row = {", item)
        self.assertEqual(re.findall(r'tooltip = "([^"]*)"', item),
                         ["[ScriptedProgressBar.GetPeriodicProgressBreakdown]",
                          "je_colonial_empire_ov_tick_tt", "je_colonial_empire_ov_heading_tt"])
        self.assertIn('text = "je_colonial_empire_ov_stability_value"', item)
        self.assertRegex(self.body, r'te_ce_ov_bar_row = \{\s*parentanchor = hcenter\s*'
                                    r'visible = "\[Not\( Country\.IsLocalPlayer \)\]"\s*\}')
        row = _type_body(_read(GUI), "te_ce_ov_bar_row")
        self.assertRegex(row, r'block "bar_row_tooltip" \{\}')
        self.assertRegex(row, r'block "bar_tick_tooltip" \{\s*tooltip = "je_colonial_empire_ov_tick_ni_tt"\s*\}')
        self.assertRegex(row, r'block "bar_value" \{\s*text = "je_colonial_empire_ov_stability_value_ni"\s*'
                              r'tooltip = "je_colonial_empire_ov_heading_ni_tt"\s*\}')
        self.assertNotIn("JournalEntry", row)
        self.assertNotIn("GetPlayer", row)
        loc = _loc()
        for key in ("je_colonial_empire_ov_tick_tt", "je_colonial_empire_ov_tick_eta",
                    "je_colonial_empire_ov_tick_no_eta", "je_colonial_empire_ov_heading_tt"):
            with self.subTest(key=key):
                self.assertNotIn("JournalEntry", loc[key])
                self.assertNotIn("ROOT", loc[key])
        self.assertIn("GetPlayer.", loc["je_colonial_empire_ov_heading_tt"])
        # another country's copies: the same text, on Country
        for key in ("je_colonial_empire_ov_tick_tt", "je_colonial_empire_ov_tick_eta",
                    "je_colonial_empire_ov_heading_tt"):
            ni = key[:-3] + "_ni_tt" if key.endswith("_tt") else key + "_ni"
            with self.subTest(key=ni):
                self.assertEqual(loc[ni].replace("Country.", "GetPlayer.").replace("_eta_ni'", "_eta'"), loc[key])
        self.assertIn("ScriptValue('colonial_empire_live_bar')", loc["je_colonial_empire_ov_stability_value_ni"])
        self.assertNotIn("progressbar_marker.dds", row, "the eye marker is gone (play-test round 3)")
        codes = {int(n) for n in re.findall(
            r"ScriptValue\('colonial_empire_disp_trend'\), '\(CFixedPoint\)(-?\d+)'", row)}
        self.assertEqual(codes, {-1, 0, 1})
        for arrow in ("trend_up", "trend_down", "trend_nochange"):
            self.assertIn(f"generic_icons/{arrow}.dds", row)

    def test_pressure_pie_and_alerts(self):
        pie = _type_body(_read(GUI), "te_ce_ov_pie")
        # Largest first: the supporters' layer (the sum) under the condemners'.
        self.assertLess(pie.index('block "pie_value_cum"'), pie.index('block "pie_value"'))
        self.assertLess(pie.index("pie_supporters.dds"), pie.index("pie_condemners.dds"))
        self.assertIn("ScriptValue('colonial_empire_disp_pressure_cum')", self.body)
        self.assertIn("ScriptValue('colonial_empire_disp_condemner_share')", self.body)
        # CE-7: what each share does sits on its own legend line's hover, not in a
        # note under the legend; the pie's hover says what it shows.
        for key in ("je_colonial_empire_ov_legend_condemn", "je_colonial_empire_ov_legend_support"):
            self.assertRegex(self.body, rf'tooltip = "{key}_tt"\s*blockoverride "legend_swatch" \{{[^}}]*\}}\s*'
                                        rf'blockoverride "legend_text" \{{\s*text = "{key}"', key)
        loc = _loc()
        self.assertIn("colonial_empire_disp_supporter_share", loc["je_colonial_empire_ov_legend_support"])
        self.assertIn("does not offset", loc["je_colonial_empire_ov_legend_support_tt"])
        self.assertIn("67%", loc["je_colonial_empire_ov_legend_condemn_tt"])
        self.assertNotIn("je_colonial_empire_ov_legend_note", loc)
        self.assertIn('tooltip = "je_colonial_empire_ov_pie_tt"', self.body)
        self.assertNotIn("colonial_empire_pressure_sgui", self.body)
        # The escalation in force is the Great Powers cell's word, by code.
        codes = {int(n) for n in re.findall(
            r"ScriptValue\('colonial_empire_disp_pressure_level'\), '\(CFixedPoint\)(\d+)'", self.body)}
        self.assertEqual(codes, {0, 1, 2})

    def test_four_banking_cells(self):
        """The owner's call (2026-10-27): Banking's cells where the overview flags
        something to act on, te_banking_ov_cell as it is, two to a row."""
        gui = _read(GUI)
        self.assertNotRegex(gui, r"type te_banking_ov_cell\b", "only the Banking panel defines the cell")
        cells = [self.body[slice(*_span(self.body, m.start()))]
                 for m in re.finditer(r"te_banking_ov_cell = \{", self.body)]
        self.assertEqual([re.search(r'blockoverride "caption" \{\s*text = "(\w+)"', c).group(1) for c in cells],
                         ["je_colonial_empire_ov_band_label", "je_colonial_empire_ov_gp_label",
                          "je_colonial_empire_ov_held_label", "je_colonial_empire_ov_programmes_label"])
        for cell, tt in zip(cells, ("je_colonial_empire_ov_band_tt", "je_colonial_empire_ov_gp_tt",
                                    "je_colonial_empire_ov_held_tt", "je_colonial_empire_ov_programmes_tt")):
            with self.subTest(cell=tt):
                self.assertIn(f'tooltip = "{tt}"', _own_properties(cell[1:-1]))
                self.assertIn('blockoverride "word"', cell)
                self.assertIn('blockoverride "third_line"', cell)
                third = cell[slice(*_span(cell, cell.index('blockoverride "third_line"')))]
                self.assertIn("position = { 78 46 }", third)
        # Not formulaic: no cell's word or line tells the player what to do.
        loc = _loc()
        for m in re.finditer(r'text = "(je_colonial_empire_\w+)"', "".join(cells)):
            with self.subTest(key=m.group(1)):
                self.assertNotRegex(loc[m.group(1)], r"(?i)\byou need\b|\bneeds you\b")
        # Two to a row: 238 + 4 + 238 = 480, the overview's column.
        rows = re.findall(r"flowcontainer = \{\s*direction = horizontal\s*spacing = 4\s*ignoreinvisible = yes\s*"
                          r"(?:###.*\n\s*)*te_banking_ov_cell = \{", self.body)
        self.assertEqual(len(rows), 2)
        held = loc["je_colonial_empire_ov_held_colonies"] + loc["je_colonial_empire_ov_held_subjects"]
        self.assertIn("colonial_empire_disp_colonies", held)
        self.assertIn("colonial_empire_disp_subjects", held)
        self.assertIn("colonial_empire_disp_programmes_running", loc["je_colonial_empire_ov_programmes_running"])
        self.assertIn("colonial_stability_drift_policies", loc["je_colonial_empire_ov_programmes_net"])
        self.assertIn("colonial_empire_disp_d_gp", loc["je_colonial_empire_ov_gp_net"])
        for side in ("condemners", "supporters"):
            self.assertIn(f"colonial_empire_disp_gp_{side}", loc["je_colonial_empire_ov_gp_tt"])
        # The next band's edge moved into the band cell, under the band.
        self.assertIn('text = "je_colonial_empire_ov_next"', cells[0])


class DisplayScriptTest(unittest.TestCase):
    def test_display_values_guard_every_variable(self):
        values = _read(VALUES)
        names = re.findall(r"(?m)^(colonial_empire_disp_\w+) = \{", values)
        self.assertEqual(len(names), 54)
        panel = _read(GUI) + "\n".join(v for k, v in _loc().items() if k.startswith("je_colonial_empire_"))
        for name in names:
            with self.subTest(value=name):
                self.assertIn(f"ScriptValue('{name}')", panel, f"{name} is not read by the panel or its loc")
                body = _block(values, name)
                for var in re.findall(r"var:(\w+)", body):
                    self.assertIn(f"has_variable = {var}", body, f"{name} reads var:{var} unguarded")

    def test_the_pressure_level_reads_the_bars_own_leaves(self):
        refresh = _block(_read(DISPLAY), "colonial_empire_refresh_display")
        start = refresh.index("name = colonial_empire_pressure_level value = 0")
        chunk = refresh[start:start + 600]
        self.assertIn("colonial_stability_term_gp_extreme_pressure < 0", chunk)
        self.assertIn("colonial_stability_term_gp_high_pressure < 0", chunk)
        self.assertNotRegex(chunk, r"0\.33|0\.66", "a share threshold copied out of colonial_empire_values.txt")

    def test_cleanup_removes_every_display_variable(self):
        refresh = _block(_read(DISPLAY), "colonial_empire_refresh_display")
        cleanup = _block(_read(DECOLONIZATION), "colonial_empire_je_cleanup_effect")
        written = set(re.findall(r"set_variable = \{\s*name = (\w+)", refresh))
        self.assertIn("colonial_empire_pressure_level", written)
        for var in written:
            self.assertRegex(cleanup, rf"remove_variable = {var}\b", var)
        # And the lists the panel's datamodels draw, and the great powers' rows.
        for lst in re.findall(r"clear_variable_list = (\w+)", refresh):
            self.assertIn(f"clear_variable_list = {lst}", cleanup, lst)
        self.assertIn("colonial_empire_clear_gp_rows = yes", cleanup)
        self.assertNotRegex(cleanup, r"remove_variable = colonial_empire_(territory|subject)_\d", "nothing sets the slots")


class StabilityTableTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.body = _type_body(cls.gui, "te_ce_sec_stability")

    def _rows(self):
        return [self.body[slice(*_span(self.body, m.start()))]
                for m in re.finditer(r"colonial_empire_pillar_row = \{", self.body)]

    def test_the_groups_are_pillar_rows(self):
        rows = [row for row in self._rows() if "je_colonial_empire_drift_held" not in row]
        self.assertEqual(len(rows), len(TABLE))
        self.assertNotIn("colonial_empire_value_row = {", self.body)
        for (group, read), row in zip(TABLE, rows):
            with self.subTest(group=group):
                self.assertIn(f'tooltip = "je_colonial_empire_drift_{group}_tt"', row)
                self.assertIn(f'text = "je_colonial_empire_drift_{group}"', row)
                self.assertIn(f"MakeScope.{read}|=+2]", row)
                if group in PILLARS:
                    self.assertRegex(row, r'blockoverride "row_bar" \{\s*double_direction_progressbar = \{')
                    self.assertIn(f"ScriptValue('colonial_empire_disp_pillar_{group}_neg')", row)
                    self.assertIn(f"ScriptValue('colonial_empire_disp_pillar_{group}_pos')", row)
                    self.assertLess(row.index("value_left"), row.index("_neg')"))
                else:
                    self.assertNotIn("row_bar", row, f"{group} has no range to draw")

    def test_the_limit_row_reads_held_steady_while_the_bar_may_not_fall(self):
        """An AI's empire under 20 in a later start showed "Monthly limit +1.06" over a change of 0
        (owner, 2026-12-30): one row or the other, with the same figure and the reason on its hover."""
        cap, held = self._rows()[-3:-1]
        read = "Country.MakeScope.ScriptValue('colonial_empire_disp_held')"
        self.assertIn(f"visible = \"[EqualTo_CFixedPoint( {read}, '(CFixedPoint)0' )]\"", cap)
        self.assertIn(f"visible = \"[GreaterThan_CFixedPoint( {read}, '(CFixedPoint)0' )]\"", held)
        for row in (cap, held):
            self.assertIn("ScriptValue('colonial_stability_drift_cap_display')|=+2]", row)
        loc = _loc()
        for key in ("drift_held", "drift_held_tt_empty", "drift_held_tt_start"):
            self.assertIn(f"je_colonial_empire_{key}", held)
            self.assertIn(f"je_colonial_empire_{key}", loc)
        # The figure in the hover is the one the floor tests
        values = _read(VALUES)
        floor = values[slice(*_span(values, values.index("\ncolonial_stability_drift_floor = {")))]
        self.assertIn("colonial_stability_bar_at_least = { N = 20 }", floor)
        self.assertIn("#v 20#!", loc["je_colonial_empire_drift_held_tt_start"])

    def test_the_bar_cell_is_fixed_whether_or_not_it_holds_a_bar(self):
        row = _type_body(self.gui, "colonial_empire_pillar_row")
        self.assertRegex(row, r'widget = \{\s*size = \{ 190 14 \}\s*parentanchor = vcenter\s*block "row_bar" \{\}')

    def test_every_variable_read_is_gated(self):
        """Every .Var( read in the panel, in a text, in the loc it names or in a
        datacontext, sits under the display_ready gate: the entry is shown while
        inactive (gotcha #14). A great power's row reads its own script
        container, which exists only with its variables, behind
        ScriptContainer.HasVariable; an acceptance row's people, a stored
        state's, behind a guarded value of that state."""
        loc = _loc()
        text = _strip_comments(self.gui)
        checked = 0
        for m in re.finditer(r'\b(?:text|datacontext) = "([^"]*)"', text):
            value = m.group(1)
            reads = value if "[" in value else loc.get(value, "")
            if ".Var(" not in reads:
                continue
            checked += 1
            with self.subTest(text=value):
                gates = " ".join(_enclosing_visibles(text, m.start()))
                if reads.count("ScriptContainer.MakeScope.Var(") == reads.count(".Var("):
                    for var in re.findall(r"ScriptContainer\.MakeScope\.Var\('(\w+)'\)", reads):
                        self.assertIn(f"ScriptContainer.HasVariable('{var}')", gates, value)
                elif "Var('colonial_acceptance_people')" in reads:
                    self.assertIn("ScriptValue('colonial_acceptance_disp_has_people')", gates, value)
                else:
                    self.assertIn(READY, gates, value)
        # three war rows; a great power's flag and name; a colonial power's; an acceptance row's people
        self.assertEqual(checked, 3 + 2 + 2 + 1)
        for row in self._rows():
            self.assertNotIn(".Var(", row, "the drift rows read the guarded disp values")



class PillarRangeTest(unittest.TestCase):
    """Play-test round 3 (owner, 2026-09-30): Why Stability Is Moving as the UN's
    pillar bars. Each term's range is a named script value with where it comes
    from noted above it, and each half of the bar is clamped to 0-1."""

    @classmethod
    def setUpClass(cls):
        cls.values = _read(VALUES)

    def test_each_range_is_named_and_explained(self):
        for g in PILLARS:
            with self.subTest(term=g):
                lo = re.search(rf"(?m)^colonial_pillar_{g}_min = (-?[\d.]+)$", self.values)
                hi = re.search(rf"(?m)^colonial_pillar_{g}_max = (-?[\d.]+)$", self.values)
                self.assertTrue(lo and hi, g)
                self.assertLess(float(lo.group(1)), 0)
                self.assertGreaterEqual(float(hi.group(1)), 0)
                before = self.values[:lo.start()].rstrip("\n").split("\n")[-1]
                self.assertTrue(before.startswith("#"), f"no derivation comment above colonial_pillar_{g}_min")

    def test_each_half_is_clamped_to_its_range(self):
        for g in PILLARS:
            with self.subTest(term=g):
                pos = _block(self.values, f"colonial_empire_disp_pillar_{g}_pos")
                neg = _block(self.values, f"colonial_empire_disp_pillar_{g}_neg")
                self.assertRegex(neg, rf"divide = colonial_pillar_{g}_min\s*multiply = -1\s*min = -1\s*max = 0")
                if float(re.search(rf"(?m)^colonial_pillar_{g}_max = (-?[\d.]+)$", self.values).group(1)) > 0:
                    self.assertRegex(pos, rf"divide = colonial_pillar_{g}_max\s*min = 0\s*max = 1")
                else:
                    self.assertRegex(pos, r"^\s*value = 0\s*$", "a term that is never positive draws no green")

    def test_the_bars_read_what_the_rows_print(self):
        for g, read in TABLE:
            if g not in PILLARS:
                continue
            with self.subTest(term=g):
                src = re.search(r"'(\w+)'", read).group(1)
                self.assertIn(f"value = {src}", _block(self.values, f"colonial_empire_disp_pillar_{g}_neg"))


class DecisionsTest(unittest.TestCase):
    def test_the_button_sits_beside_its_decision(self):
        gui = _read(GUI)
        self.assertRegex(gui, r"type colonial_empire_decision_row = flowcontainer \{\s*direction = horizontal")
        self.assertIn("datacontext = \"[GetScriptedGui('colonial_empire_planned_sgui')]\"",
                      _type_body(gui, "colonial_empire_decision_row"))
        body = _type_body(gui, "te_ce_sec_holdings")
        loc = _loc()
        # One decision row: Planned Full Decolonization. Releasing one territory
        # or one subject is a button on its own row (HoldingsTest).
        self.assertEqual(body.count("colonial_empire_decision_row = {"), 1)
        self.assertRegex(body, r'text = "je_colonial_empire_decision_planned"\s*'
                               r'tooltip = "je_colonial_empire_decision_planned_tt"')
        self.assertNotIn("#lore", loc["je_colonial_empire_decision_planned"])
        self.assertNotIn("\\n", loc["je_colonial_empire_decision_planned"])
        self.assertNotIn("AddScope( 'op'", body[body.index("colonial_empire_decision_row = {"):])
        self.assertNotIn("colonial_empire_decision_sgui", _read(SGUIS))


# The per-target buttons of Colonial Holdings: the handler, its saved scope,
# its gate and effect, and the confirmation event the effect opens.
PER_TARGET = [("colonial_empire_release_state_sgui", "ce_state", "STATE", "release_state", "402"),
              ("colonial_empire_free_subject_sgui", "ce_capital", "CAPITAL", "free_subject", "403"),
              ("colonial_empire_dominion_subject_sgui", "ce_capital", "CAPITAL", "dominion_subject", "404")]
EVENTS = os.path.join(REPO, "events", "decolonization_events.txt")


def _options(event_body):
    return [event_body[slice(*_span(event_body, m.start()))]
            for m in re.finditer(r"(?m)^\toption = \{", event_body)]


class HoldingsTest(unittest.TestCase):
    """The owner's request (2026-10-24): the panel shows why the entry runs, the
    territories and the colonial subjects, and an action that targets one of
    them sits beside it, opening a confirmation for that one target."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.body = _type_body(cls.gui, "te_ce_sec_holdings")
        cls.sguis = _read(SGUIS)
        cls.effects = _read(DECOLONIZATION)
        cls.triggers = _read(TRIGGERS)
        cls.events = _read(EVENTS)
        cls.loc = _loc()

    def test_territories_then_subjects_then_the_whole_empire(self):
        order = [self.body.index(k) for k in ('"je_colonial_empire_holdings_territories"',
                                               '"je_colonial_empire_holdings_subjects"',
                                               '"je_colonial_empire_holdings_whole"')]
        self.assertEqual(order, sorted(order))
        self.assertLess(self.body.index("te_ce_territory_row = {"), order[1])
        self.assertLess(order[1], self.body.index("te_ce_subject_row = {"))
        self.assertLess(self.body.index("te_ce_subject_row = {"), order[2])

    def test_each_button_passes_its_own_target(self):
        rows = {"te_ce_territory_row": [PER_TARGET[0]], "te_ce_subject_row": PER_TARGET[1:]}
        for row_type, handlers in rows.items():
            row = _type_body(self.gui, row_type)
            for sgui, scope, *_ in handlers:
                with self.subTest(sgui=sgui):
                    m = re.search(rf"datacontext = \"\[GetScriptedGui\('{sgui}'\)\]\"", row)
                    self.assertTrue(m, f"{sgui} is not on a row of {row_type}")
                    button = row[slice(*_span(row, row.rindex("button = {", 0, m.start())))]
                    for prop in ("enabled", "onclick", "tooltip"):
                        self.assertRegex(button, rf"\b{prop} = \"[^\"]*AddScope\( '{scope}', State\.MakeScope \)")
                    self.assertNotRegex(_own_properties(button), r"\bvisible = ", "a row's button is always drawn")

    def test_one_subject_row_per_stored_capital(self):
        """CE-1 (2026-10-27): every colonial subject has its row and its buttons, a
        datamodel over the stored capitals (eight fixed rows and a "+N more"
        hover before)."""
        m = re.search(r'datamodel = "\[Country\.MakeScope\.GetList\(\'colonial_empire_subject_capitals\'\)\]"'
                      r'\s*item = \{\s*te_ce_subject_row = \{\s*datacontext = "\[Scope\.GetState\]"', self.body)
        self.assertTrue(m, "the subject rows are not a datamodel over the stored capitals")
        self.assertEqual(self.body.count("te_ce_subject_row = {"), 1)
        row_type = _type_body(self.gui, "te_ce_subject_row")
        self.assertNotIn('block "row_visible"', row_type)
        self.assertNotIn('block "row_context"', row_type)
        # The cells reach the subject through its stored capital (gotcha #11).
        self.assertIn('datacontext = "[State.GetCountry]"', row_type)
        self.assertNotIn("Var(", row_type)
        _assert_rooted_at_the_player(self, row_type)


    def test_the_handlers_delegate_and_fail_closed(self):
        for sgui, scope, param, action, _ in PER_TARGET:
            with self.subTest(sgui=sgui):
                body = _block(self.sguis, sgui)
                self.assertIn(f"saved_scopes = {{ {scope} }}", body)
                self.assertIn("ai_is_valid = { always = no }", body)
                valid = body[slice(*_span(body, re.search(r"(?m)^\tis_valid = \{", body).start()))]
                self.assertLess(valid.index(f"exists = scope:{scope}"),
                                valid.index(f"colonial_empire_possible_{action} = {{ {param} = scope:{scope} }}"))
                self.assertIn(f"colonial_empire_effect_{action} = {{ {param} = scope:{scope} }}", body)

    def test_each_effect_opens_its_confirmation_under_the_lock(self):
        for _, _, _, action, event in PER_TARGET:
            with self.subTest(action=action):
                body = _block(self.effects, f"colonial_empire_effect_{action}")
                hidden = body[slice(*_span(body, body.index("hidden_effect = {")))]
                self.assertIn("set_variable = { name = decol_offer_pending days = 7 }", hidden)
                self.assertIn(f"trigger_event = {{ id = decolonization_events.{event} popup = yes }}", hidden)
                self.assertRegex(body, r"^\s*custom_tooltip = CE_\w+_TT", "the hover's line sits outside the wrapper")
                gate = _block(self.triggers, f"colonial_empire_possible_{action}")
                self.assertTrue("colonial_empire_no_offer_pending = yes" in gate
                                or "colonial_empire_subject_action_base" in gate, action)
        self.assertIn("colonial_empire_no_offer_pending = yes",
                      _block(self.triggers, "colonial_empire_subject_action_base"))
        self.assertIn("colonial_empire_no_offer_pending = yes",
                      _block(self.triggers, "colonial_empire_possible_planned_decolonization"))

    def test_every_option_clears_the_lock_and_reconsider_is_the_default(self):
        for event in ("401", "402", "403", "404"):
            options = _options(_block(self.events, f"decolonization_events.{event}"))
            with self.subTest(event=event):
                self.assertGreaterEqual(len(options), 2)
                for option in options:
                    self.assertIn("decol_offer_clear = yes", option)
                if event != "401":
                    last = options[-1]
                    self.assertIn("default_option = yes", last)
                    self.assertEqual(sum("default_option = yes" in o for o in options), 1)
                    for act in ("form_decolonized_country", "make_independent", "increase_autonomy"):
                        self.assertNotIn(act, last)

    def test_the_round_table_option_reads_the_shared_tests(self):
        options = _options(_block(self.events, "decolonization_events.402"))
        rt = options[1]
        self.assertIn("colonial_state_round_table_ready = yes", rt)
        self.assertIn("authority > colonial_round_table_authority", rt)
        self.assertIn("show_as_unavailable = { always = yes }", rt)
        self.assertIn("highlighted_option = yes", rt)
        gate = _block(self.triggers, "colonial_empire_possible_round_table_state")
        self.assertIn("colonial_state_round_table_ready = yes", gate)
        self.assertIn("authority > colonial_round_table_authority", gate)
        self.assertIn("authority > colonial_round_table_authority",
                      _block(self.triggers, "colonial_empire_possible_round_table"))
        self.assertNotRegex(self.triggers, r"authority > 200")

    def test_dominion_is_vanillas_step_up_for_a_colony(self):
        gate = _block(self.triggers, "colonial_empire_possible_dominion_subject")
        self.assertIn("is_subject_type = subject_type_colony", gate)
        self.assertIn("can_increase_autonomy = yes", gate)
        self.assertIn("catalyst_autonomy_change_imposed", gate)
        grant = _options(_block(self.events, "decolonization_events.404"))[0]
        self.assertIn("decol_raise_offered_subject = yes", grant)
        grant = _block(self.effects, "decol_raise_offered_subject")
        for line in ("increase_autonomy = yes", "add_liberty_desire = -30",
                     "type = catalyst_autonomy_change_imposed", "create_unidirectional_truce",
                     "decol_clear_subject_pressure = yes"):
            self.assertIn(line, grant)

    def test_freed_subjects_are_former_colonies_without_the_band_pressure(self):
        options = _options(_block(self.events, "decolonization_events.403"))
        self.assertIn("decol_free_offered_subject = yes", options[0])
        for option in (_block(self.effects, "decol_free_offered_subject"), options[1]):
            self.assertIn("decol_mark_former_colony = { OVERLORD = root }", option)
            self.assertIn("make_independent = yes", option)
            self.assertIn("decol_clear_subject_pressure = yes", option)
        self.assertIn("has_law = law_type:law_neocolonialism", options[1])
        clear = _block(self.effects, "decol_clear_subject_pressure")
        for band in ("strained", "crumbling", "collapsing"):
            self.assertIn(f"has_modifier = colonial_overlord_{band}_subject_ld_modifier", clear)

    def test_the_prestige_reward_does_not_stack(self):
        """One at a time, renewed by each release, for players and the AI alike (owner, 2026-12-23)."""
        rewards = _block(self.effects, "decol_chosen_release_rewards")
        self.assertIn("decol_renew_peaceful_modifier = { DAYS = $DAYS$ }", rewards)
        self.assertIn("decol_record_chosen_release = yes", rewards)
        renew = _block(self.effects, "decol_renew_peaceful_modifier")
        self.assertLess(renew.index("remove_modifier = peaceful_decolonization_modifier"), renew.index("add_modifier"))
        adds = r"add_modifier = \{\s*name = peaceful_decolonization_modifier"
        self.assertEqual(len(re.findall(adds, renew)), 2)
        self.assertEqual(len(re.findall(adds, self.effects)), 2)
        self.assertNotRegex(self.events, adds)

    def test_the_neocolonial_reward_does_not_stack(self):
        """Neocolonial Economic Concessions: one at a time, and a five-year grant never shortens a ten-year one."""
        renew = _block(self.effects, "decol_renew_neocolonial_modifier")
        adds = r"add_modifier = \{\s*name = neocolonial_economic_extraction_modifier"
        calls = r"decol_renew_neocolonial_modifier = \{ DAYS = (\w+) \}"
        common = os.path.join(REPO, "common")
        script = self.events + "".join(
            _read(os.path.join(folder, name)) for folder, _, names in os.walk(common) for name in names
            if name.endswith(".txt") and "decol" in name)
        self.assertEqual(len(re.findall(adds, renew)), 2)
        self.assertEqual(len(re.findall(adds, script)), 2)
        self.assertEqual(sorted(re.findall(calls, script)), ["long_modifier_time"] * 7 + ["normal_modifier_time"])
        kept, fresh = renew.split("else = {", 1)
        self.assertIn("has_variable = decol_neocolonial_long", kept)
        self.assertIn("has_modifier = neocolonial_economic_extraction_modifier", kept)
        self.assertIn("days = long_modifier_time", kept)
        self.assertIn("days = $DAYS$", fresh)
        for branch in (kept, fresh):
            self.assertLess(branch.index("remove_modifier = neocolonial_economic_extraction_modifier"),
                            branch.index("add_modifier"))

    def test_the_ai_review(self):
        review = _block(self.effects, "decol_ai_review_subjects")
        self.assertLess(review.index("decol_free_offered_subject = yes"), review.index("decol_raise_offered_subject = yes"))
        self.assertIn("decol_ai_illiberal = no", review)
        self.assertEqual(review.count("decol_ai_review_wait_start = yes"), 2)
        may = _block(self.triggers, "decol_ai_may_devolve")
        for line in ("is_ai = yes", "decol_overlord_decides = no", "colonial_ai_holds_colonies_in_civil_war = no",
                     "NOT = { has_variable = decol_ai_review_wait }"):
            self.assertIn(line, may)
        self.assertIn("liberty_desire >= 75", _block(self.triggers, "decol_ai_subject_to_free"))
        self.assertIn("liberty_desire >= 50", _block(self.triggers, "decol_ai_subject_to_raise"))
        for name in ("decol_ai_subject_to_free", "decol_ai_subject_to_raise"):
            self.assertIn("te_awaits_scripted_settlement = no", _block(self.triggers, name))

    def test_a_later_start_can_keep_the_ai_from_freeing_its_whole_empire(self):
        buttons = _read(os.path.join(REPO, "common", "scripted_buttons", "colonial_empire_buttons.txt"))
        for name in ("ce_planned_decolonization", "ce_release_colonial_territory"):
            with self.subTest(button=name):
                weight = " ".join(_block(buttons, name).split())
                self.assertIn("limit = { te_ai_may_free_whole_empire = no } multiply = 0", weight)
                self.assertLess(weight.rindex("add = "), weight.index("te_ai_may_free_whole_empire"))

    def test_the_subject_snapshot(self):
        refresh = _block(_read(DISPLAY), "colonial_empire_refresh_display")
        chunk = refresh[refresh.index("clear_variable_list = colonial_empire_subject_capitals"):]
        chunk = chunk[:chunk.index("colonial_empire_refresh_gp_rows")]
        self.assertIn("is_player = yes", chunk)
        self.assertRegex(chunk, r"ordered_subject_or_below = \{\s*limit = \{\s*is_qualifying_colonial_subject = yes\s*"
                                r"exists = capital\s*\}\s*order_by = gdp\s*max = \d+\s*check_range_bounds = no")
        self.assertIn("add_to_variable_list = { name = colonial_empire_subject_capitals target = scope:colonial_empire_subject_capital }",
                      chunk)
        self.assertNotIn("colonial_empire_subject_slot", _read(DISPLAY))
        cleanup = _block(self.effects, "colonial_empire_je_cleanup_effect")
        self.assertIn("clear_variable_list = colonial_empire_subject_capitals", cleanup)
        self.assertIn("is_qualifying_colonial_subject = yes",
                      _block(_read(VALUES), "colonial_subject_count"))


    def test_the_overview_says_what_holds_the_entry(self):
        overview = _type_body(self.gui, "te_ce_overview_panel")
        cell = overview[overview.index('tooltip = "je_colonial_empire_ov_held_tt"'):]
        cell = cell[:cell.index("te_banking_ov_cell = {")]
        self.assertIn('text = "je_colonial_empire_ov_held_colonies"', cell)
        self.assertIn('text = "je_colonial_empire_ov_held_subjects"', cell)
        tt = self.loc["je_colonial_empire_ov_held_tt"]
        # CE-4: the terms link their concepts, which hold the thresholds once.
        for concept in ("concept_overseas_colony", "concept_colonial_subject", "concept_colonial_territory"):
            self.assertIn(concept, tt)
        for concept, values in (("concept_colonial_territory", ("colonial_territory_min_population",
                                                                "colonial_state_indigenous_min_share",
                                                                "colonial_settler_majority_share")),
                                ("concept_overseas_colony", ("colonial_state_indigenous_min_share", "acceptance_status_4",
                                                             "colonial_state_sol_floor_share"))):
            desc = self.loc[f"{concept}_desc"]
            for value in values:
                self.assertIn(f"GetPlayer.MakeScope.ScriptValue('{value}')", desc, (concept, value))
            self.assertNotRegex(re.sub(r"\[[^\]]*\]|#\w+", "", desc), r"\d", "editing rule 1: no number typed in loc")
        self.assertIn("concept_unincorporated_state", self.loc["concept_overseas_colony_desc"])
        # The colonies it counts are the entry's own test: since 2026-11-06 read from the marks the same pass sets
        # with it (te_jmap_ce_colony, for the Colonies map), so the test runs once per state.
        refresh = _block(_read(DISPLAY), "colonial_empire_refresh_display")
        self.assertIn("value = te_jmap_ce_colony_count", refresh)
        self.assertLess(refresh.index("is_overseas_colonial_state = yes"), refresh.index("name = te_jmap_ce_colony"))

    def test_each_definition_is_written_once(self):
        """CE-4: the hovers that wrote out what a territory, a colony and a
        colonial subject are link the concepts instead."""
        for key in ("je_colonial_empire_ov_held_tt", "je_colonial_empire_holdings_territories_tt",
                    "je_colonial_empire_territory_head_name_tt", "je_colonial_empire_holdings_subjects_tt"):
            with self.subTest(key=key):
                value = self.loc[key]
                self.assertNotIn("colonial_territory_min_population", value)
                self.assertNotIn("heritage", value)
        misc = {k: self.loc[k] for k in ("CE_STATE_IS_ELIGIBLE", "IS_DECOLONIZATION_ELIGIBLE_STATE_TT",
                                         "IS_OVERSEAS_COLONIAL_STATE_TT")}
        self.assertIn("concept_colonial_territory", misc["CE_STATE_IS_ELIGIBLE"])
        self.assertIn("concept_colonial_territory", misc["IS_DECOLONIZATION_ELIGIBLE_STATE_TT"])
        self.assertIn("concept_overseas_colony", misc["IS_OVERSEAS_COLONIAL_STATE_TT"])
        for key, value in misc.items():
            self.assertNotRegex(re.sub(r"\[[^\]]*\]|#\w+", "", value), r"\d", key)



class HowItWorksTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.loc = _loc()

    def test_explanations_live_in_how_it_works(self):
        how = _type_body(self.gui, "te_colonial_empire_help_body")
        for key in HOW_KEYS:
            self.assertIn(f'text = "{key}"', how, key)
        self.assertEqual(re.findall(r'text = "(je_colonial_empire_how_sub_\w+)"', _strip_comments(how)), HOW_SUBS)
        for key in HOW_SUBS:
            self.assertIn(key, self.loc)
        self.assertNotIn("ExecuteTooltip", how)
        self.assertNotRegex(how, r"\bcolonial_empire_text = \{")

    def test_live_sections_carry_no_explanations(self):
        for sec in STATUS + ["te_ce_sec_history"]:
            body = _type_body(self.gui, sec)
            for key in HOW_KEYS:
                self.assertNotIn(f'"{key}"', body, f"{sec} explains ({key})")
        overview = _type_body(self.gui, "te_ce_overview_panel")
        for key in HOW_KEYS:
            self.assertNotIn(f'"{key}"', overview, key)

    def test_the_pressure_lines_are_brief(self):
        """The weighting explanation lives in How it Works; a great power's row
        gives its own weight, reading only its container and the player."""
        self.assertIn("25%", self.loc["je_colonial_empire_how_pressure"])
        tt = self.loc["je_colonial_empire_gp_row_tt"]
        self.assertIn("colonial_gp_row_disp_weight", tt)
        self.assertIn("colonial_gp_row_disp_factor", tt)
        for token in ("ROOT", "THIS.", "JournalEntry"):
            self.assertNotIn(token, tt, "a datamodel row's hover has no other context (gotcha #24)")

    def test_pillar_hovers_carry_no_boilerplate(self):
        """CE-5: how a pillar bar is drawn is said once, in How it Works."""
        for group, _ in TABLE:
            with self.subTest(group=group):
                value = self.loc[f"je_colonial_empire_drift_{group}_tt"]
                self.assertNotIn("The bar spans", value)
                self.assertNotIn("Updated monthly", value)
        self.assertIn("usual range", self.loc["je_colonial_empire_how_moves"])

    def test_no_caption_repeats_the_heads(self):
        """CE-3: the lists open on their heads; the one mechanic the wars caption
        held moved to the wars' hover and How it Works."""
        body = _type_body(self.gui, "te_ce_sec_holdings")
        self.assertNotRegex(body, r'text = "je_colonial_empire_\w+_caption"')
        for key in ("je_colonial_empire_holdings_wars_tt", "je_colonial_empire_how_decolonization"):
            self.assertIn("does not end", self.loc[key], key)
        self.assertIn("Open Talks", self.loc["je_colonial_empire_how_decolonization"])


    def test_retired_keys_are_gone(self):
        for key in RETIRED_KEYS:
            self.assertNotIn(key, self.loc, key)
            self.assertNotIn(f'"{key}"', self.gui, key)


ICONS_DOC = os.path.join(REPO, "docs", "systems", "colonial_empire_gui_icons.md")
CE_ICONS = "gfx/interface/icons/colonial_empire_icons/"
# The system's own art (PR #586), by the code or cell that draws it.
BAND_ICONS = {5: "band_solidified", 4: "band_stable", 3: "band_strained", 2: "band_crumbling", 1: "band_collapsing"}
ALERT_ICONS = {0: "alert_isolation", 1: "alert_isolation", 2: "alert_consensus"}   # 0 dimmed
PROGRAMME_ICONS = {"invest": "programme_invest", "garrison": "programme_garrison",
                   "assimilation": "programme_assimilation"}
# Vanilla textures the panel keeps as mechanics (frame, line, arrows), not art.
VANILLA_KEPT = {"gfx/interface/backgrounds/round_frame_dec.dds",
                "gfx/interface/backgrounds/white.dds",
                "gfx/interface/icons/generic_icons/transparent.dds",
                "gfx/interface/icons/generic_icons/trend_up.dds",
                "gfx/interface/icons/generic_icons/trend_down.dds",
                "gfx/interface/icons/generic_icons/trend_nochange.dds",
                # Vanilla's own art for vanilla things in the subject list: the
                # liberty-desire concept's icon and each subject type's icon.
                "gfx/interface/icons/diplomatic_action_icons/liberty_desire.dds",
                "[State.GetCountry.GetSubjectType.GetTexture]"}


def _tracked(path):
    return subprocess.run(["git", "ls-files", "--error-unmatch", path], cwd=REPO,
                          capture_output=True).returncode == 0


class ColonialIconsTest(unittest.TestCase):
    """The system's own icons (PR #586) replace every placeholder, each code
    drawing its own file (the UN's UnIconsTest)."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.overview = _type_body(cls.gui, "te_ce_overview_panel")

    def _coded(self, value):
        """{code: texture} for the icons gated on ScriptValue(value) == code."""
        gate = (rf"visible = \"\[EqualTo_CFixedPoint\( Country\.MakeScope\.ScriptValue\('{value}'\), "
                rf"'\(CFixedPoint\)(\d+)' \)\]\"")
        found = {}
        for m in re.finditer(r"\bicon = \{", self.overview):
            icon = _own_properties(self.overview[slice(*_span(self.overview, m.start()))][1:-1])
            code, texture = re.search(gate, icon), re.search(r'texture = "([^"]+)"', icon)
            if code and texture:
                self.assertNotIn(int(code.group(1)), found, "two icons for one code")
                found[int(code.group(1))] = texture.group(1)
        return found

    def test_each_code_draws_its_own_icon(self):
        for value, names in (("colonial_empire_disp_tier", BAND_ICONS),
                             ("colonial_empire_disp_pressure_level", ALERT_ICONS)):
            with self.subTest(value=value):
                self.assertEqual(self._coded(value), {k: f"{CE_ICONS}{n}.dds" for k, n in names.items()})

    def test_each_programme_draws_its_own_icon(self):
        cells = [self.overview[slice(*_span(self.overview, m.start()))]
                 for m in re.finditer(r"te_ce_ov_programme = \{", self.overview)]
        for p, cell in zip(PROGRAMMES, cells):
            with self.subTest(programme=p):
                self.assertRegex(cell, rf'blockoverride "programme_texture" \{{\s*texture = "{CE_ICONS}{PROGRAMME_ICONS[p]}\.dds"')
        # Lit and dimmed are one texture; the 25% fade is the design.
        self.assertIn("alpha = 0.25", _type_body(self.gui, "te_ce_ov_programme"))

    def test_pies_legend_and_territory_icon(self):
        pie = _type_body(self.gui, "te_ce_ov_pie")
        self.assertEqual(re.findall(r'texture = "([^"]+)"', pie),
                         ["gfx/interface/backgrounds/round_frame_dec.dds", f"{CE_ICONS}pie_rest.dds",
                          f"{CE_ICONS}pie_supporters.dds", f"{CE_ICONS}pie_condemners.dds"])
        swatches = re.findall(r'blockoverride "legend_swatch" \{\s*texture = "([^"]+)"', self.overview)
        self.assertEqual(swatches, [f"{CE_ICONS}pie_condemners.dds", f"{CE_ICONS}pie_supporters.dds"])
        row = _type_body(self.gui, "te_ce_territory_row")
        self.assertEqual(re.findall(r'texture = "([^"]+)"', row), [f"{CE_ICONS}territory_colony.dds"] * 2)
        self.assertEqual(row.count("alpha = 0.25"), 1, "dimmed while not a colony, by the widget")

    def test_no_placeholder_left(self):
        for path in set(re.findall(r'texture = "([^"]+)"', self.gui)):
            with self.subTest(path=path):
                self.assertTrue(path.startswith(CE_ICONS) or path in VANILLA_KEPT, f"placeholder left: {path}")

    def test_every_icon_is_listed_and_in_the_repo(self):
        doc = _read(ICONS_DOC)
        ours = sorted({p for p in re.findall(r'texture = "([^"]+)"', self.gui) if p.startswith(CE_ICONS)})
        self.assertEqual(len(ours), 14)   # 5 bands, 2 alerts, 3 programmes, 3 pie discs, the colony
        for path in ours:
            self.assertIn(f"`{path}`", doc, path)
        if not any(_tracked(p) for p in ours):
            self.skipTest("the art lands with PR #586")
        for path in ours:
            self.assertTrue(_tracked(path), f"{path} is not in the repo")


CUSTOM_LOC = os.path.join(REPO, "common", "customizable_localization", "colonial_empire_custom_loc.txt")
MONTHS = ("invest", "garrison", "assimilate")


class LiveBandTest(unittest.TestCase):
    """Play-test round 1 (2026-09-29): a newly activated entry at 50 read
    "Collapsing", because every display read the var:colonial_empire_tier
    snapshot, which the entry's `immediate` takes before the bar holds its
    start value. The displays now read the band ladder live."""

    @classmethod
    def setUpClass(cls):
        cls.values = _read(VALUES)

    def test_the_ladder_reads_the_bar_live(self):
        tier = _block(self.values, "colonial_empire_live_tier")
        self.assertIn("has_journal_entry = je_colonial_empire", tier)
        for edge in (90, 65, 40, 20):
            self.assertIn(f'je:je_colonial_empire ?= {{ "scripted_bar_progress(colonial_stability_bar)" >= {edge} }}',
                          tier, edge)
        self.assertNotIn("var:", tier)
        nxt = _block(self.values, "colonial_empire_live_next_boundary")
        self.assertIn("colonial_empire_live_tier", nxt)
        self.assertNotIn("var:", nxt)
        self.assertNotIn("scripted_bar_progress", nxt, "a second copy of the ladder")

    def test_the_displays_read_the_live_ladder(self):
        self.assertIn("value = colonial_empire_live_tier", _block(self.values, "colonial_empire_disp_tier"))
        frac = _block(self.values, "colonial_empire_disp_next_boundary_frac")
        self.assertIn("value = colonial_empire_live_next_boundary", frac)
        self.assertNotIn("var:", frac)
        custom = _read(CUSTOM_LOC)
        for name in ("colonial_empire_status_custom", "colonial_empire_tier_name",
                     "colonial_empire_next_band_name", "colonial_empire_phase_modifier"):
            with self.subTest(custom=name):
                body = _block(custom, name)
                triggers = re.findall(r"trigger = \{ (.*?) \}", body)
                self.assertEqual(triggers, ["colonial_empire_live_tier < 1"] +
                                 [f"colonial_empire_live_tier >= {t}" for t in (5, 4, 3, 2)])
        loc = _loc()["je_colonial_empire_ov_next"]
        self.assertIn("ScriptValue('colonial_empire_live_next_boundary')", loc)
        self.assertNotIn("Var('colonial_empire_next_boundary')", loc)

    def test_the_snapshot_comes_from_the_ladder(self):
        refresh = _block(_read(DISPLAY), "colonial_empire_refresh_display")
        self.assertIn("set_variable = { name = colonial_empire_tier value = colonial_empire_live_tier }", refresh)
        self.assertIn("set_variable = { name = colonial_empire_next_boundary value = colonial_empire_live_next_boundary }",
                      refresh)
        self.assertEqual(len(re.findall(r"name = colonial_empire_tier\b", refresh)), 1)


class QuietTooltipsTest(unittest.TestCase):
    """Play-test round 1 (2026-09-29): the journal panel renders the outcomes'
    effects as tooltips every frame, so a bare var: read of a counter that does
    not exist yet, or a remove_modifier of a modifier the scope lacks, logged an
    error per frame."""

    def test_no_bare_read_of_the_programme_months(self):
        je = _read(JE)
        decol = _read(DECOLONIZATION)
        entry = entry_text(je, "je_colonial_empire")
        # Since #1432 the path tests are the outcomes' triggers (one outcome
        # per ending), which the panel renders every frame too.
        endings = outcome_texts(entry)
        self.assertEqual(len(endings), 10)
        for i, body in enumerate(endings):
            with self.subTest(outcome=i):
                self.assertNotRegex(body, r"var:colonial_(invest|garrison|assimilate)_months")
        path_tests = [body for body in endings if "_months_value" in body]
        self.assertEqual(len(path_tests), 6, "four paths of a held bar and two collapses")
        for name, body in (("decol_path_legacy", _block(decol, "decol_path_legacy")),):
            with self.subTest(block=name):
                self.assertNotRegex(body, r"var:colonial_(invest|garrison|assimilate)_months")
                self.assertRegex(body, r"colonial_(invest|garrison|assimilate)_months_value")
        values = _read(VALUES)
        for m in MONTHS:
            with self.subTest(counter=m):
                body = _block(values, f"colonial_{m}_months_value")
                self.assertIn(f"has_variable = colonial_{m}_months", body)
                self.assertIn(f"value = var:colonial_{m}_months", body)

    def test_every_remove_modifier_in_the_cleanup_is_guarded(self):
        cleanup = _strip_comments(_block(_read(DECOLONIZATION), "colonial_empire_je_cleanup_effect"))
        removes = re.findall(r"remove_modifier = (\w+)", cleanup)
        # Two movement and three subject modifiers, and the Garrison's anger on
        # the interest groups that oppose colonial exploitation (#2060), guarded
        # by the iterator's own limit. The programmes' four went in 1.15: the
        # entry declares them, and they leave with it (#1404).
        self.assertEqual(len(removes), 6)
        for mod in removes:
            with self.subTest(modifier=mod):
                self.assertEqual(len(re.findall(rf"remove_modifier = {mod}\b", cleanup)),
                                 len(re.findall(rf"(?:if|every_interest_group) = \{{ limit = \{{ has_modifier = {mod} \}} remove_modifier = {mod} \}}",
                                                cleanup)))


def _block_in(text, name):
    """A block opened at one tab of indentation (a journal entry's own field)."""
    m = re.search(rf"(?m)^\t{name} = \{{", text)
    assert m, f"no {name}"
    a, b = _span(text, m.end() - 1)
    return text[a + 1:b]


DECISIONS = os.path.join(REPO, "common", "decisions", "extra_decisions.txt")


class CompletionClocksTest(unittest.TestCase):
    """Play-test round 2 (owner, 2026-09-29): in the top band the overview shows
    months held at 100 and, for a great power, months Solidified, each a bar
    whose end is its target. The targets are script values the triggers share."""

    @classmethod
    def setUpClass(cls):
        cls.values = _read(VALUES)
        cls.body = _type_body(_read(GUI), "te_ce_overview_panel")

    def test_the_targets_are_shared_and_unchanged(self):
        self.assertRegex(self.values, r"(?m)^colonial_empire_completion_months = 60$")
        self.assertRegex(self.values, r"(?m)^colonial_empire_federation_months = 36$")
        # The four paths of a held bar (#1432: success outcomes 2-5, after the Acts').
        entry = entry_text(_read(JE), "je_colonial_empire")
        for index in range(2, 6):
            complete = old_block(entry, "complete", index)
            with self.subTest(outcome=index):
                self.assertIn("var:colonial_at_100_months >= colonial_empire_completion_months", complete)
                self.assertNotRegex(complete, r">= 60\b")
        decisions = _read(DECISIONS)
        for d in ("imperial_federation_act_iron_fist", "imperial_federation_act_civilizing_mission"):
            with self.subTest(decision=d):
                body = _block(decisions, d)
                # The guarded value: the decision panel evaluates `possible` for a
                # country whose entry has not pulsed yet (a bare var: read logged).
                self.assertIn("colonial_solidified_months_value >= colonial_empire_federation_months", body)
                self.assertNotIn("var:colonial_solidified_months", body)
                self.assertNotRegex(body, r"colonial_solidified_months(_value)? >= 36")
        self.assertRegex(self.values, r"(?s)colonial_solidified_months_value = \{\s*value = 0\s*if = \{\s*"
                                      r"limit = \{ has_variable = colonial_solidified_months \}")
        loc = _loc()
        for key, sv in (("je_colonial_empire_complete_tt", "colonial_empire_completion_months"),
                        ("je_colonial_empire_act_iron_fist_tt", "colonial_empire_federation_months"),
                        ("je_colonial_empire_act_civilizing_tt", "colonial_empire_federation_months")):
            with self.subTest(key=key):
                self.assertIn(f"ScriptValue('{sv}')", loc[key], sv)
                self.assertNotIn(".Var(", loc[key], "the completion tooltips read the guarded counts")

    def test_the_clocks_show_in_the_top_band_only(self):
        m = re.search(r"### Row 4, in the top band only", self.body)
        self.assertTrue(m)
        a, b = _span(self.body, m.end())
        block = self.body[a:b]
        self.assertIn(
            "visible = \"[EqualTo_CFixedPoint( Country.MakeScope.ScriptValue('colonial_empire_disp_tier'), "
            "'(CFixedPoint)5' )]\"", self.body[m.end():a + 400])
        for frac in ("colonial_empire_disp_at_100_frac", "colonial_empire_disp_solidified_frac"):
            self.assertIn(f"ScriptValue('{frac}')", block, frac)
        self.assertIn("ScriptValue('colonial_empire_disp_act_in_reach'), '(CFixedPoint)1'", block)
        loc = _loc()
        self.assertTrue(loc["je_colonial_empire_ov_hold"].startswith("Months at 100: "))
        self.assertIn("ScriptValue('colonial_empire_completion_months')", loc["je_colonial_empire_ov_hold"])
        self.assertIn("ScriptValue('colonial_empire_federation_months')", loc["je_colonial_empire_ov_act"])

    def test_the_overview_is_pinned_to_the_column(self):
        """A frame sized by its content is centred by its first layout; the
        clocks and the alert appear later (play-test round 2)."""
        m = re.search(r"colonial_empire_panel = \{\s*(?:###.*\n\s*)*flowcontainer = \{\s*direction = vertical\s*"
                      r"spacing = 10\s*ignoreinvisible = yes\s*minimumsize = \{ 480 -1 \}\s*maximumsize = \{ 480 -1 \}",
                      self.body)
        self.assertTrue(m, "the overview's rows are not in a fixed 480 column")


class StatusLineTest(unittest.TestCase):
    """Status text that repeats the overview goes (owner, play-test round 2): an
    active entry has no status line; an inactive one says why it is not running."""

    def test_only_an_inactive_entry_has_a_status_line(self):
        status = _block_in(_read(JE), "status_desc")
        descs = re.findall(r"desc = (\w+)\s*trigger = \{(.*?)\n\t\t\t\t\}", status, re.S)
        self.assertEqual([d for d, _ in descs], ["je_colonial_empire_status_completed",
                                                 "je_colonial_empire_status_cooldown",
                                                 "je_colonial_empire_status_no_colonies"])
        for desc, trigger in descs:
            with self.subTest(desc=desc):
                self.assertIn("NOT = { has_journal_entry = je_colonial_empire }", trigger)
        self.assertIn("first_valid = {", status)
        loc = _loc()
        for desc, _ in descs:
            self.assertTrue(loc.get(desc), desc)


SGUIS = os.path.join(REPO, "common", "scripted_guis", "colonial_empire_sguis.txt")
TRIGGERS = os.path.join(REPO, "common", "scripted_triggers", "colonial_empire_triggers.txt")


class TerritoryListTest(unittest.TestCase):
    """Play-test round 3 (owner, 2026-09-30): the eligible territories as a
    list, largest GDP first, each row showing how it scores on the tests, read
    through the entry's own triggers. Since 2026-10-24 it is Colonial Holdings'
    first list, open, each row with its Release button."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.body = _type_body(cls.gui, "te_ce_sec_holdings")
        cls.values = _read(VALUES)
        cls.refresh = _block(_read(DISPLAY), "colonial_empire_refresh_display")

    def test_the_list_is_open_under_the_ready_gate(self):
        m = re.search(r"te_ce_territory_row = \{", self.body)
        gates = " ".join(_enclosing_visibles(self.body, m.end()))
        self.assertIn(READY, gates)
        self.assertNotIn("GetVariableSystem.Exists('colonial_empire_holdings_closed')]", gates.replace("Not(", ""),
                         "the list sits only under the section's own (open-by-default) flag")
        self.assertNotIn("territories_open", self.gui)
        self.assertNotIn("territor", _type_body(self.gui, "te_ce_sec_stability"))

    def test_one_row_per_bloc(self):
        """CE-1 (2026-10-27): every release bloc has its row and its Release
        button, a datamodel over the stored seeds (eight fixed rows before)."""
        m = re.search(r'datamodel = "\[Country\.MakeScope\.GetList\(\'colonial_empire_blocs\'\)\]"'
                      r'\s*item = \{\s*te_ce_territory_row = \{\s*datacontext = "\[Scope\.GetState\]"', self.body)
        self.assertTrue(m, "the territory rows are not a datamodel over the stored seeds")
        self.assertEqual(self.body.count("te_ce_territory_row = {"), 1)
        row_type = _type_body(self.gui, "te_ce_territory_row")
        self.assertNotIn('block "row_visible"', row_type)
        self.assertNotIn('block "row_context"', row_type)
        self.assertNotIn("Var(", row_type)
        _assert_rooted_at_the_player(self, row_type)


    def test_the_snapshot_is_by_gdp_for_players(self):
        start = self.refresh.index("clear_variable_list = colonial_empire_blocs")
        chunk = self.refresh[start:self.refresh.index("clear_variable_list = colonial_empire_subject_capitals")]
        self.assertIn("is_player = yes", chunk)
        self.assertIn("has_variable = colonial_bloc_seed", chunk)
        self.assertRegex(chunk, r"ordered_scope_state = \{\s*limit = \{ has_variable = colonial_bloc_seed \}\s*"
                                r"order_by = colonial_bloc_disp_gdp\s*max = \d+\s*check_range_bounds = no\s*owner = \{\s*"
                                r"add_to_variable_list = \{ name = colonial_empire_blocs target = prev \}")
        self.assertNotIn("colonial_empire_territory_slot", _read(DISPLAY))
        self.assertIn("has_variable_list = colonial_empire_blocs",
                      _block(self.values, "colonial_empire_territory_rows_stored"))
        # The holdings line still prints the count of eligible states.
        self.assertIn("set_variable = { name = colonial_empire_eligible_count value = colonial_eligible_state_count }",
                      self.refresh)
        self.assertIn("limit = { is_decolonization_eligible_state = yes }",
                      _block(self.values, "colonial_eligible_state_count"))


    def test_the_rows_read_the_entrys_own_tests(self):
        triggers = _read(TRIGGERS)
        colonial = _block(triggers, "is_overseas_colonial_state")
        self.assertRegex(colonial, r"OR = \{\s*colonial_state_unincorporated_signal = yes\s*"
                                   r"colonial_state_indigenous_signal = yes\s*colonial_state_disparity_signal = yes\s*\}")
        # The prima facie case: separated and distinct, in the strict and the loose test alike.
        for t in ("is_overseas_colonial_state", "is_decolonization_eligible_state"):
            with self.subTest(prima_facie=t):
                self.assertIn("is_separated_from_capital = yes", _block(triggers, t))
                self.assertIn("colonial_state_distinct_people = yes", _block(triggers, t))
        for name, trig in (("indigenous", "colonial_state_indigenous_signal"),
                           ("disparity", "colonial_state_disparity_signal"),
                           ("unincorporated", "colonial_state_unincorporated_signal"),
                           ("separated", "is_separated_from_capital"),
                           ("distinct", "colonial_state_distinct_people"),
                           ("eligible", "is_decolonization_eligible_state"),
                           ("colony", "is_overseas_colonial_state")):
            with self.subTest(value=name):
                self.assertIn(f"limit = {{ {trig} = yes }}", _block(self.values, f"colonial_territory_disp_{name}"))
        self.assertIn("value = colonial_state_sol_qualifying_floor", _block(self.values, "colonial_territory_disp_sol_floor"))
        for t in ("is_overseas_colonial_state", "is_decolonization_eligible_state"):
            self.assertIn("state_population >= colonial_territory_min_population", _block(triggers, t))
        self.assertNotRegex(triggers, r"state_population >= \d")
        # The other two thresholds the hovers print are named values the tests read.
        self.assertIn("value > colonial_state_indigenous_min_share", _block(triggers, "colonial_state_indigenous_signal"))
        self.assertNotRegex(triggers, r"culture_percent_state = \{ target = prev value > \d")
        self.assertIn("multiply = colonial_state_sol_floor_share",
                      _block(self.values, "colonial_state_sol_qualifying_floor"))
        self.assertIn("average_sol < colonial_state_sol_qualifying_floor",
                      _block(triggers, "colonial_state_disparity_signal"))

    def test_each_criterion_has_its_threshold_on_hover(self):
        loc = _loc()
        row = _type_body(self.gui, "te_ce_territory_row")
        for cell, value in (("primary", "colonial_bloc_disp_indigenous"), ("sol", "colonial_bloc_disp_disparity")):
            with self.subTest(cell=cell):
                self.assertRegex(row, rf"ScriptValue\('{value}'\), '\(CFixedPoint\)1' \)\]\"\s*"
                                      rf"text = \"je_colonial_empire_territory_{cell}_bad\"\s*"
                                      rf"tooltip = \"je_colonial_empire_territory_{cell}_bad_tt\"")
                self.assertTrue(loc[f"je_colonial_empire_territory_{cell}_bad"].startswith("#R "))
                self.assertIn("#R Met", loc[f"je_colonial_empire_territory_{cell}_bad_tt"])
                self.assertIn("#G Not met", loc[f"je_colonial_empire_territory_{cell}_tt"])
        self.assertIn("colonial_territory_disp_sol_floor", loc["je_colonial_empire_territory_sol_tt"])
        self.assertIn("acceptance_status_4", loc["je_colonial_empire_territory_primary_tt"])
        self.assertIn("concept_colonial_territory", loc["je_colonial_empire_territory_head_name_tt"])
        self.assertIn("colonial_territory_min_population", loc["concept_colonial_territory_desc"])
        self.assertIn("colonial_bloc_disp_weight", loc["je_colonial_empire_bloc_weight"])
        self.assertIn("colonial_state_sol_floor_share", loc["je_colonial_empire_territory_sol_tt"])
        self.assertIn("colonial_state_indigenous_min_share", loc["je_colonial_empire_territory_primary_tt"])
        # Gotcha #24: a row's hover has no JournalEntry.
        for cell in ("primary", "sol"):
            for key in (f"je_colonial_empire_territory_{cell}_tt", f"je_colonial_empire_territory_{cell}_bad_tt"):
                self.assertNotIn("JournalEntry", loc[key], key)
        for key, value in loc.items():
            if key.startswith("je_colonial_empire_territor"):
                with self.subTest(key=key):   # editing rule 1: no number typed in a loc string
                    self.assertNotRegex(re.sub(r"\[[^\]]*\]|#\w+|\(CFixedPoint\)", "", value), r"\d")

    def test_no_row_is_left_to_a_hover(self):
        """CE-1: the "+N more" hovers and the sguis behind them are gone."""
        sguis = _read(SGUIS)
        for gone in ("colonial_empire_territories_sgui", "colonial_empire_subjects_sgui", "colonial_empire_pressure_sgui"):
            self.assertNotIn(f"{gone} = {{", sguis, gone)
            self.assertNotIn(gone, self.gui, gone)
        self.assertNotIn("colonial_empire_more_territory_line", _read(DISPLAY))
        self.assertNotIn("_more'", self.gui)
        self.assertNotIn("colonial_empire_disp_territories_more", self.values)
        self.assertNotIn("colonial_empire_disp_subjects_more", self.values)


    def test_the_cleanup_clears_the_blocs(self):
        cleanup = _block(_read(DECOLONIZATION), "colonial_empire_je_cleanup_effect")
        self.assertIn("colonial_bloc_clear_state = yes", cleanup)
        self.assertNotIn("colonial_territory_primary_share", cleanup, "nothing sets it any more")


class AcceptanceByStateTest(unittest.TestCase):
    """Owner (2026-12-27): see which territories make up the acceptance term,
    readable with a lot of them."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.list = _type_body(cls.gui, "te_ce_acceptance_list")
        cls.row = _type_body(cls.gui, "te_ce_acceptance_row")
        cls.mark = _block(_read(DISPLAY), "colonial_acceptance_mark_state")
        cls.values = _read(VALUES)

    def test_it_sits_under_the_table(self):
        body = _type_body(self.gui, "te_ce_sec_stability")
        self.assertGreater(body.index("te_ce_acceptance_list = {}"), body.index("colonial_stability_drift_total_display"))

    def test_the_rows_add_up_to_the_bars_term(self):
        """Both are averages over the people overseas (owner, 2027-01-01): the bar sums the people of two kinds of state
        and divides once, each row divides its own part of the same sums by the same people."""
        part = " ".join(_block(self.values, "colonial_territory_acceptance_part").split())
        for trig, people, full, weight, leaf in (
                ("colonial_state_acceptance_weighs", "colonial_acceptance_weighted_people", "colonial_low_acceptance_full",
                 "colonial_low_acceptance_weight", "colonial_stability_term_low_acceptance"),
                ("colonial_state_high_acceptance", "colonial_acceptance_raised_people", "colonial_high_acceptance_full",
                 "colonial_high_acceptance_weight", "colonial_stability_term_high_acceptance")):
            with self.subTest(trigger=trig):
                self.assertIn(f"limit = {{ {trig} = yes }} add = {{ value = {people} multiply = {full} }}", part)
                self.assertIn(f"limit = {{ {trig} = yes }} add = {people}", " ".join(_block(self.values, weight).split()))
                self.assertEqual(f"value = {weight} divide = {{ value = colonial_overseas_people min = 1 }} multiply = {full}",
                                 " ".join(_block(self.values, leaf).split()).strip("{} "))
        self.assertIn("divide = { value = owner.var:colonial_empire_overseas_people min = 1 }", part)
        low = " ".join(_block(self.values, "colonial_acceptance_weighted_people").split())
        self.assertIn("limit = { pop_acceptance < acceptance_status_3 } add = { value = acceptance_status_3 subtract = pop_acceptance "
                      "divide = acceptance_status_3 max = 1 multiply = total_size }", low)
        high = " ".join(_block(self.values, "colonial_acceptance_raised_people").split())
        self.assertIn("add = { value = pop_acceptance subtract = acceptance_status_4 divide = { value = acceptance_status_5 "
                      "subtract = acceptance_status_4 } max = 1 multiply = total_size }", high)
        self.assertIn("value = colonial_territory_acceptance_part", self.mark)

    def test_the_average_is_over_every_state_that_enters_it(self):
        """A colony and a well accepted territory are both overseas territories, so neither side can pass its full value."""
        triggers = _read(TRIGGERS)
        overseas = _block(triggers, "colonial_state_overseas_territory")
        colony = _block(triggers, "is_overseas_colonial_state")
        for test in ("is_homeland_of_country_cultures = owner", "state_population >= colonial_territory_min_population",
                     "is_separated_from_capital = yes"):
            self.assertIn(test, overseas)
            self.assertIn(test, colony)
        self.assertIn("colonial_state_overseas_territory = yes", _block(triggers, "colonial_state_high_acceptance"))
        self.assertIn("limit = { colonial_state_overseas_territory = yes }", _block(self.values, "colonial_overseas_people"))

    def test_overreach_weighs_people_not_states(self):
        """Owner, 2027-01-01: Texas and Rhode Island are one state each. Nothing until the colonies' people outnumber the
        people at home; a territory's own weight takes its people out of the same quotient."""
        term = " ".join(_block(self.values, "colonial_overreach_degree").split())
        self.assertIn("value = 1 subtract = { value = total_population subtract = colonial_people min = 0 divide = { value = "
                      "colonial_people add = colonial_subject_people min = 1 } } min = 0", term)
        for value, people in (("colonial_territory_overreach_without", "colonial_territory_colony_people"),
                              ("colonial_bloc_overreach_without", "var:colonial_bloc_colony_people")):
            with self.subTest(value=value):
                body = " ".join(_block(self.values, value).split())
                self.assertIn(f"divide = {{ value = owner.var:colonial_empire_colony_people subtract = {people} min = 1 }}", body)
                self.assertIn(f"add = {people} min = 0", body)
                self.assertIn("min = 0 multiply = colonial_overreach_full", body)

    def test_colonial_subjects_weigh_less_than_colonies(self):
        """Owner, 2027-01-01: a quarter of a colony's people, a tenth of a protectorate's, none of a dominion's. A puppet
        weighs as a colony does, or swapping one for the other dodges the strain."""
        self.assertIn("colonial_subject_governed_share = 0.25", self.values)
        self.assertIn("colonial_subject_overseen_share = 0.1", self.values)
        kinds = {}
        for name in ("colonial_subject_is_governed", "colonial_subject_is_overseen"):
            body = _block(_read(TRIGGERS), name)
            free, apart = body.split("AND = {")
            self.assertIn("colonial_subject_is_apart = yes", apart)
            kinds[name] = [set(re.findall(r"subject_type_(\w+)", part)) for part in (free, apart)]
        self.assertEqual(kinds, {
            "colonial_subject_is_governed": [{"colony"}, {"puppet", "vassal", "crown_land"}],
            "colonial_subject_is_overseen": [{"chartered_company"}, {"protectorate", "tributary", "personal_union"}]})

    def test_every_kind_of_subject_but_the_dominion_is_weighed(self):
        """A subject type a patch adds would weigh nothing without a word; the separation pass skips the three types that
        need no mark."""
        types = set(json.loads(_read("vanilla_parsed/common/subject_types.json")))
        weighed = set()
        for name in ("colonial_subject_is_governed", "colonial_subject_is_overseen"):
            weighed |= set(re.findall(r"is_subject_type = (subject_type_\w+)", _block(_read(TRIGGERS), name)))
        self.assertEqual(types - weighed, {"subject_type_dominion"})

    def test_the_territory_list_counts_the_subjects_and_home_does_not(self):
        refresh = _read("common/scripted_effects/colonial_empire_display_effects.txt")
        self.assertIn("name = colonial_empire_colony_people value = { value = te_jmap_ce_colony_people add = "
                      "colonial_subject_people }", refresh)
        self.assertIn("name = colonial_empire_home_people subtract = te_jmap_ce_colony_people", refresh)

    def test_the_people_overseas_are_stored_before_the_rows_read_them(self):
        refresh = _block(_read(DISPLAY), "colonial_empire_refresh_display")
        stored = refresh.index("name = colonial_empire_overseas_people value = colonial_overseas_people")
        self.assertLess(refresh.index("name = colonial_empire_d_acceptance"), stored)
        self.assertLess(stored, refresh.index("colonial_acceptance_mark_state = yes"))
        self.assertIn("remove_variable = colonial_empire_overseas_people", _block(_read(DECOLONIZATION), "colonial_empire_je_cleanup_effect"))

    def test_the_list_is_rebuilt_for_players_least_accepted_first(self):
        refresh = _block(_read(DISPLAY), "colonial_empire_refresh_display")
        chunk = refresh[refresh.index("clear_variable_list = colonial_empire_acceptance_states"):]
        chunk = chunk[:chunk.index("colonial_empire_condemner_share")]
        self.assertRegex(chunk, r"limit = \{ is_player = yes \}\s*every_scope_state = \{ colonial_acceptance_mark_state = yes \}")
        self.assertRegex(chunk, r"limit = \{ has_variable = colonial_acceptance_term \}\s*order_by = colonial_acceptance_order")
        self.assertLess(self.mark.index("colonial_acceptance_clear_state = yes"), self.mark.index("set_variable"))

    def test_the_marks_are_cleared(self):
        clear = _block(_read(DISPLAY), "colonial_acceptance_clear_state")
        for var in re.findall(r"\bset_variable = \{ name = (\w+)", self.mark):
            self.assertIn(f"remove_variable = {var}\n", clear)
        self.assertIn("colonial_acceptance_clear_state = yes",
                      _block(_read(DECOLONIZATION), "colonial_empire_je_cleanup_effect"))

    def test_the_first_rows_then_the_rest(self):
        """Eight rows, the rest behind Show More: the two lists and the button
        agree on the split, and between them drop no state."""
        first = re.search(r"DataModelFirst\([^\"]*'\(int32\)(\d+)'", self.list).group(1)
        skip = re.search(r"DataModelSkipFirst\([^\"]*'\(int32\)(\d+)'", self.list).group(1)
        self.assertEqual(first, skip)
        past = re.findall(r"GreaterThanOrEqualTo_int32\([^\"]*'\(int32\)(\d+)'", self.list)
        self.assertEqual(past, [str(int(first) + 1)] * 2)

    def test_the_cells(self):
        widths = [int(w) for w in re.findall(r"size = \{ (\d+) 26 \}", self.row)]
        self.assertEqual(sum(widths) + 4 * (len(widths) - 1), 476)
        per_char = UNITS["row"] * MARGIN
        loc = _loc()
        for text, cell in ((LONGEST_STATE, widths[0]), ("100", widths[2]), ("-0.40/mo", widths[3]),
                           (loc["je_colonial_empire_acceptance_head_people"], widths[1] + 4 + widths[2]),
                           (loc["je_colonial_empire_acceptance_head_effect"], widths[3])):
            with self.subTest(text=text):
                self.assertLessEqual(len(text) * per_char, cell)

    def test_the_people_are_read_behind_their_guard(self):
        self.assertRegex(self.row, r"colonial_acceptance_disp_has_people'\), '\(CFixedPoint\)1' \)\]\"\s*"
                                   r'text = "je_colonial_empire_acceptance_people"')


class ReleaseBlocTest(unittest.TestCase):
    """Owner's request (2026-10-24): Henan and Southern Anhui, neighbours and
    both homelands of the Han alone, were two rows, though releasing either
    takes the other. The list shows one row per release bloc: a territory and
    the states its release would take with it."""

    @classmethod
    def setUpClass(cls):
        cls.display = _read(DISPLAY)
        cls.values = _read(VALUES)
        cls.mark = _block(cls.display, "colonial_empire_refresh_display")
        cls.seed = _block(cls.display, "colonial_bloc_seed_here")
        cls.member = _block(cls.display, "colonial_bloc_add_member")
        cls.clear = _block(cls.display, "colonial_bloc_clear_state")

    def test_seeds_are_taken_largest_first_and_skip_covered_states(self):
        self.assertRegex(self.mark, r"ordered_scope_state = \{\s*limit = \{ is_decolonization_eligible_state = yes \}"
                                    r"\s*order_by = gdp\s*max = \d+\s*check_range_bounds = no")
        self.assertRegex(self.mark, r"limit = \{ NOT = \{ has_variable = colonial_bloc_covered \} \}\s*colonial_bloc_seed_here = yes")
        # Last month's marks go first.
        self.assertLess(self.mark.index("colonial_bloc_clear_state = yes"),
                        self.mark.index("limit = { is_decolonization_eligible_state = yes }"))

    def test_the_region_is_the_one_a_release_takes(self):
        # The same flood-fill and culture pick .402's preview and the release use.
        self.assertIn("_decolonization_preview_region = {", self.seed)
        self.assertIn("decol_choose_release_culture = { CULTURE_SCOPE = colonial_bloc_member_culture }", self.member)

    def test_a_member_is_covered_only_if_its_own_release_forms_with_the_same_people(self):
        self.assertRegex(self.member, r"scope:colonial_bloc_member_culture = \{ this = scope:colonial_bloc_culture_pick \}"
                                      r"\s*\}\s*set_variable = colonial_bloc_covered")
        self.assertIn("is_decolonization_eligible_state = yes", self.member)

    def test_the_sums_read_each_states_own_tests(self):
        for value in ("colonial_territory_disp_gdp", "colonial_territory_disp_population",
                      "colonial_territory_disp_colony", "colonial_territory_disp_indigenous",
                      "colonial_territory_disp_disparity", "colonial_territory_acceptance_part",
                      "colonial_territory_overseas_people"):
            with self.subTest(value=value):
                self.assertIn(f"value = {value} }}", self.member)

    def test_the_clear_removes_every_bloc_variable(self):
        written = set(re.findall(r"set_variable = \{ name = (colonial_bloc_\w+)", self.seed + self.member))
        written |= set(re.findall(r"set_variable = (colonial_bloc_\w+)", self.seed + self.member))
        written |= set(re.findall(r"change_variable = \{ name = (colonial_bloc_\w+)", self.member))
        self.assertGreater(len(written), 10)
        for var in written:
            with self.subTest(var=var):
                self.assertIn(f"remove_variable = {var}\n", self.clear + "\n")
        self.assertIn("clear_variable_list = colonial_bloc_members", self.clear)

    def test_the_bloc_values_guard_their_variables(self):
        names = re.findall(r"(?m)^(colonial_bloc_disp_\w+) = \{", self.values)
        self.assertGreater(len(names), 8)
        for name in names:
            body = _block(self.values, name)
            for var in re.findall(r"(?<!owner\.)var:(\w+)", body):
                with self.subTest(value=name, var=var):
                    self.assertIn(f"has_variable = {var}", body)

    def test_the_name_hover_lists_the_bloc(self):
        row = _type_body(_read(GUI), "te_ce_territory_row")
        self.assertIn("datacontext = \"[GetScriptedGui('colonial_empire_bloc_sgui')]\"", row)
        self.assertIn("AddScope( 'ce_state', State.MakeScope )", row)
        self.assertIn("je_colonial_empire_territory_name_extra", row)
        # A bloc's name and its "+N" share the name cell.
        widths = [int(w) for w in re.findall(r"max_width = (\d+)", row[row.index("flowcontainer = {", row.index("colonial_empire_bloc_sgui")):row.index("je_colonial_empire_territory_name_extra")])]
        name_cell = int(re.search(r"size = \{ (\d+) \d+ \}\s*parentanchor = vcenter\s*datacontext = \"\[GetScriptedGui\('colonial_empire_bloc_sgui'\)\]\"",
                                  row).group(1))
        self.assertEqual(widths[-2] + 4 + widths[-1], name_cell)
        sgui = _block(_read(SGUIS), "colonial_empire_bloc_sgui")
        self.assertEqual([int(n) for n in re.findall(r"colonial_empire_bloc_member_line = \{ POS = (\d+) \}", sgui)],
                         list(range(8)))
        line = _block(self.display, "colonial_empire_bloc_member_line")
        self.assertIn("colonial_bloc_disp_states > $POS$", line)


class ProjectionBarTest(unittest.TestCase):
    """Play-test round 3: the overview's bar in the Global Warming bar's five
    layers, green while stability rises (good) and red while it falls (bad),
    with the next band's edge as a thin line. No eye marker."""

    @classmethod
    def setUpClass(cls):
        body = _type_body(_read(GUI), "te_ce_ov_bar_row")
        m = re.search(r"widget = \{\s*size = \{ 180 18 \}", body)
        assert m, "no 180 x 18 bar cell"
        a, b = _span(body, m.start())
        cls.bar = body[a + 1:b]
        cls.values = _read(VALUES)

    LAYER = r"(?m)^\t{3}(?!size\b)(\w+) = \{"

    def _layers(self):
        return [self.bar[slice(*_span(self.bar, m.start()))] for m in re.finditer(self.LAYER, self.bar)]

    def test_five_layers_in_order(self):
        names = re.findall(self.LAYER, self.bar)
        self.assertEqual(names, ["default_progressbar_horizontal", "widget", "widget",
                                 "default_progressbar_horizontal", "progressbar"])
        base, rising, falling, solid, tick = self._layers()
        self.assertRegex(base, r"value = 0\s*min = 0\s*max = 1")
        self.assertNotIn('blockoverride "background" {}', base)
        # Rising is good: green, the stretch up to where it is heading.
        self.assertIn("alpha = 0.4", rising)
        self.assertIn("ScriptValue('colonial_empire_disp_trend'), '(CFixedPoint)1' )", rising)
        self.assertIn("green_progressbar_horizontal = {", rising)
        self.assertIn("ScriptValue('colonial_empire_disp_bar_high_frac')", rising)
        # Falling is bad: red, the stretch from where it is heading up to today.
        self.assertIn("alpha = 0.5", falling)
        self.assertIn("ScriptValue('colonial_empire_disp_trend'), '(CFixedPoint)-1' )", falling)
        self.assertIn("bad_progressbar_horizontal = {", falling)
        self.assertIn("ScriptValue('colonial_empire_disp_bar_high_frac')", falling)
        for layer in (rising, falling, solid):
            self.assertIn('blockoverride "background" {}', layer)
            self.assertIn('blockoverride "frame" {}', layer)
        self.assertIn("ScriptValue('colonial_empire_disp_bar_low_frac')", solid)
        self.assertIn("ScriptValue('colonial_empire_disp_next_boundary_frac')", tick)
        self.assertIn("ScriptValue('colonial_empire_disp_next_tick'), '(CFixedPoint)1' )", tick)
        self.assertRegex(tick, r"marker = \{\s*icon = \{\s*size = \{ 3 24 \}")
        self.assertIn('texture = "gfx/interface/backgrounds/white.dds"', tick)
        self.assertIn("color = { 0.96 0.90 0.72 0.95 }", tick)
        # another country's hover by default; the player's datamodel item gives its own (OverviewTest)
        self.assertRegex(tick, r'block "bar_tick_tooltip" \{\s*tooltip = "je_colonial_empire_ov_tick_ni_tt"\s*\}')

    def test_low_and_high_are_today_and_the_projection(self):
        low = _block(self.values, "colonial_empire_disp_bar_low_frac")
        high = _block(self.values, "colonial_empire_disp_bar_high_frac")
        self.assertRegex(low, r"^\s*value = colonial_empire_live_bar\s*if = \{\s*limit = \{ colonial_empire_disp_projected < "
                              r"colonial_empire_live_bar \}\s*value = colonial_empire_disp_projected")
        self.assertRegex(high, r"^\s*value = colonial_empire_live_bar\s*if = \{\s*limit = \{ colonial_empire_disp_projected > "
                               r"colonial_empire_live_bar \}\s*value = colonial_empire_disp_projected")
        proj = _block(self.values, "colonial_empire_disp_projected")
        self.assertIn("value = colonial_stability_drift_total_display", proj)
        self.assertIn("multiply = colonial_empire_projection_months", proj)
        self.assertIn("add = colonial_empire_live_bar", proj)

    def test_the_whole_number_ladder_reads_the_bar(self):
        live = _block(self.values, "colonial_empire_live_bar")
        ns = {int(n) for n in re.findall(r"colonial_stability_bar_at_least = \{ N = (\d+) \}", live)}
        self.assertEqual(ns, set(range(0, 101)))
        trig = _block(_read(TRIGGERS), "colonial_stability_bar_at_least")
        self.assertIn('je:je_colonial_empire ?= { "scripted_bar_progress(colonial_stability_bar)" >= $N$ }', trig)

    def test_the_tooltips_explain_the_colours(self):
        # CE-11: the value's hover is the projection; How it Works explains the colours.
        tt = _loc()["je_colonial_empire_ov_heading_tt"]
        self.assertIn("colonial_empire_disp_projected", tt)
        self.assertIn("assessed again every month", tt)
        self.assertNotIn("green", tt)
        how = _loc()["je_colonial_empire_how_bar_2"]
        self.assertIn("#G green#!", how)
        self.assertIn("#R red#!", how)
        self.assertNotIn("marker", how)
        self.assertIn("thin line", how)
        # The band's own rule is the concept's, linked rather than repeated.
        self.assertIn("[concept_colonial_band]", how)
        self.assertNotIn("radicalize", how)
        self.assertTrue(_loc()["je_colonial_empire_status_stable"].startswith("#G "), "the Stable band reads green")


# Play-test round 3, rule 1: nothing a player reads may end in "...". Units per
# character, from the owner's screenshots (the coordinator's measurements): the
# serif face about 10 a character at 20, the tooltip face about 8.6 at 16 (the
# Banking panel's WidthBudgetTest). The panel's sizes are its own templates
# (colonial_empire_fontsize_row, _heading, _overview: 17, 20 and 16 since the
# 2026-10-27 GUI audit, CE-11), read from the file, so a change of type is
# followed here. Plus 10%.
def _template_sizes():
    return {m.group(1): int(m.group(2)) for m in re.finditer(
        r"(?m)^template colonial_empire_fontsize_(\w+) \{\s*fontsize = (\d+)", _read(GUI))}


_SIZES = _template_sizes()
UNITS = {"row": 10.0 / 20 * _SIZES["row"], "heading": 10.0 / 20 * _SIZES["heading"],
         "overview": 8.6 / 16 * _SIZES["overview"]}
MARGIN = 1.1
# The longest name each dynamic cell can show. State names: the longest land
# state region's, "South Atlantic Islands" and "Indian Ocean Territory", 22
# characters (vanilla's map_data/state_regions, seas left out).
LONGEST_STATE = "South Atlantic Islands"


@functools.lru_cache(maxsize=None)
def _vanilla_loc():
    with open(os.path.join(REPO, "vanilla_parsed", "localization_english.json"), encoding="utf-8") as fh:
        return json.load(fh)


def _visible_text(value):
    """What a loc value shows: concept links become their display text, a
    vanilla key quoted in one (`'$concept_interest_groups|q$'`) its vanilla
    English, and formatting codes and data reads are dropped (the caller
    supplies data)."""
    value = re.sub(r"\[Concept\('\w+',\s*'([^']*)'\)\]", r"\1", value)
    value = re.sub(r"\$(\w+)\|q\$", lambda m: _vanilla_loc().get(m.group(1), m.group(0)), value)
    names = {"concept_turmoil": "Turmoil", "concept_great_power": "Great Power", "concept_interest_group": "Interest Group",
             "concept_acceptance": "Acceptance", "concept_colonial_overreach": _loc()["concept_colonial_overreach"],
             "concept_colonial_stability": _loc()["concept_colonial_stability"]}
    value = re.sub(r"\[(concept_\w+)(?:\|\w+)?\]", lambda m: names[m.group(1)], value)
    value = re.sub(r"#!|#\w+ ?", "", value)
    return value


def _cells(body, key_prefix, keys=None):
    """{suffix: (width, font)} for each textbox in `body` whose text is a key
    starting with `key_prefix` (only those suffixes in `keys`, when given),
    the width its max_width (or maximumsize)."""
    found = {}
    for m in re.finditer(r"textbox = \{", body):
        box = body[slice(*_span(body, m.start()))]
        text = re.search(rf'text = "{key_prefix}(\w+)"', box)
        if not text or (keys is not None and text.group(1) not in keys):
            continue
        width = re.search(r"max_width = (\d+)|maximumsize = \{ (\d+) -1 \}", box)
        font = re.search(r"using = colonial_empire_fontsize_(\w+)", box)
        assert width and font, box
        found[text.group(1)] = (int(width.group(1) or width.group(2)), font.group(1))
    return found


class WidthBudgetTest(unittest.TestCase):
    """Every label in a fixed-width cell fits it by the round-3 estimate. The
    cell widths and fonts are read from the .gui, so narrowing a cell or
    raising its type fails here."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.loc = _loc()
        g = cls.gui
        cls.pillar = _type_body(g, "colonial_empire_pillar_row")
        cls.territory_head = _cells(_type_body(g, "te_ce_territory_head"), "je_colonial_empire_territory_head_")
        cls.subject_head = _cells(_type_body(g, "te_ce_subject_head"), "je_colonial_empire_subject_head_")
        cls.war_head = _cells(_type_body(g, "te_ce_war_head"), "je_colonial_empire_war_head_")
        cls.gp_head = _cells(_type_body(g, "te_ce_gp_head"), "je_colonial_empire_gp_head_")
        cls.territory_row = _cells(_type_body(g, "te_ce_territory_row"), "je_colonial_empire_territory_")
        cls.subject_row = _cells(_type_body(g, "te_ce_subject_row"), "je_colonial_empire_subject_")
        cls.war_row = _cells(_type_body(g, "te_ce_war_row"), "je_colonial_empire_war_")
        cls.gp_row = _cells(_type_body(g, "te_ce_gp_row"), "je_colonial_empire_gp_")
        cls.buttons = {}
        for t in ("te_ce_territory_row", "te_ce_subject_row", "te_ce_war_row", "colonial_empire_decision_row"):
            cls.buttons.update(_cells(_type_body(g, t), "je_colonial_empire_btn_"))
        row = _type_body(g, "te_ce_territory_row")
        cls.name_cell = int(re.search(r'max_width = (\d+)[^}]*?text = "\[State\.GetName\]"', row, re.S).group(1))
        ov = _type_body(g, "te_ce_overview_panel")
        cls.ov = ov
        cls.ov_cells = _cells(_type_body(g, "te_ce_ov_bar_row"), "je_colonial_empire_ov_",
                              keys=("stability_label", "stability_value_ni"))
        cls.policy = _type_body(g, "colonial_empire_policy_row")
        cls.escalation = _type_body(g, "te_ce_escalation_row")

    def assertFits(self, text, font, cell, what):
        need = len(text) * UNITS[font] * MARGIN
        self.assertLessEqual(need, cell, f"{what}: {text!r} needs ~{need:.0f} of {cell} ({font})")

    def _check(self, key, width, font):
        text = _visible_text(self.loc[key])
        self.assertNotIn("...", text)
        self.assertNotIn("…", text)
        self.assertFits(text, font, width, key)

    def test_the_templates_are_the_house_ladder(self):
        self.assertEqual(_SIZES, {"row": 17, "heading": 20, "overview": 16})
        self.assertNotRegex(self.gui, r"using = fontsize_(small|medium|large)\b",
                            "every textbox uses the panel's own templates")

    def test_static_labels(self):
        label = re.findall(r"maximumsize = \{ (\d+) -1 \}", self.pillar)
        self.assertIn("using = colonial_empire_fontsize_row", self.pillar)
        for g, _ in TABLE:
            with self.subTest(key=g):
                self._check(f"je_colonial_empire_drift_{g}", int(label[0]), "row")
        self.assertEqual(set(self.territory_head), {"name", "primary", "sol", "gdp"})
        self.assertEqual(set(self.subject_head), {"name", "kind", "gdp"})
        self.assertEqual(set(self.war_head), {"name", "months", "backers"})
        self.assertEqual(set(self.gp_head), {"name", "stance", "share", "effect"})
        for prefix, cells in (("territory_head", self.territory_head), ("subject_head", self.subject_head),
                              ("war_head", self.war_head), ("gp_head", self.gp_head), ("btn", self.buttons)):
            for k, (w, font) in cells.items():
                with self.subTest(key=f"{prefix}_{k}"):
                    self.assertEqual(font, "row", "column heads and buttons are at the row size")
                    self._check(f"je_colonial_empire_{prefix}_{k}", w, font)
        self.assertEqual(set(self.buttons), {"release", "dominion", "open_talks", "in_talks", "accords", "open_choice"})
        for k in ("condemning", "supporting"):
            with self.subTest(key=k):
                self._check(f"je_colonial_empire_gp_{k}", *self.gp_row[k])
        label_w = int(re.search(r"maximumsize = \{ (\d+) -1 \}", self.policy).group(1))
        for p in ("invest", "garrison", "assimilation"):
            with self.subTest(programme=p):
                self._check(f"je_colonial_empire_row_{p}_short", label_w, "row")
        esc_w = int(re.search(r"maximumsize = \{ (\d+) -1 \}", self.escalation).group(1))
        for k in ("isolation", "consensus"):
            with self.subTest(escalation=k):
                self._check(f"je_colonial_empire_pressure_{k}", esc_w, "row")

    def test_overview_cells(self):
        """The four cells' captions, words and figures fit the cell's 154 column
        at the overview's size, as Banking's do."""
        captions = re.findall(r'blockoverride "caption" \{\s*text = "(\w+)"', self.ov)
        self.assertEqual(len(captions), 4)
        for key in captions:
            with self.subTest(key=key):
                self._check(key, 154, "overview")
        lines = [re.search(r'text = "(\w+)"', self.ov[slice(*_span(self.ov, m.start()))]).group(1)
                 for m in re.finditer(r"te_ce_ov_line = \{", self.ov)]
        self.assertEqual(len(lines), 14)   # band 5 + 1, great powers 3 + 1, holdings 2, programmes 2
        line = _type_body(self.gui, "te_ce_ov_line")
        self.assertIn("max_width = 154", line)
        self.assertIn("using = colonial_empire_fontsize_overview", line)
        static = [k for k in lines if "[" not in self.loc[k] or k.startswith("je_colonial_empire_band_")]
        for key in static:
            with self.subTest(key=key):
                self._check(key, 154, "overview")
        dynamic = [("Solidified at 90", "the next band"), ("Colonies: 99", "the colonies"),
                   ("Subjects: 99", "the subjects"), ("3 of 3 running", "the programmes running"),
                   ("+12.34/mo", "the programmes' figure"), ("-12.34/mo", "the great powers' figure")]
        for text, what in dynamic:
            with self.subTest(what=what):
                self.assertFits(text, "overview", 154, what)

    def test_longest_dynamic_texts(self):
        self.assertEqual(set(self.territory_row), {"name_extra", "primary", "primary_bad", "sol", "sol_bad", "gdp"})
        for cell in ("primary", "sol"):   # the red figure takes its cell's width
            self.assertEqual(self.territory_row[cell], self.territory_row[f"{cell}_bad"])
        self.assertEqual(set(self.subject_row), {"name", "ld", "gdp"})
        pillar_value = int(re.findall(r"maximumsize = \{ (\d+) -1 \}", self.pillar)[1])
        ov_value = self.ov_cells["stability_value_ni"]
        ov_label = self.ov_cells["stability_label"]
        legend = _cells(_type_body(self.gui, "te_ce_ov_legend_row").replace('block "legend_text" {}',
                                                                            'text = "je_colonial_empire_x"'),
                        "je_colonial_empire_")["x"]
        level = int(re.search(r'max_width = (\d+)[^}]*?block "row_level"', self.policy, re.S).group(1))
        term = int(re.search(r'max_width = (\d+)[^}]*?block "row_term"', self.policy, re.S).group(1))
        gp_share = int(re.search(r"max_width = (\d+)[^}]*?colonial_gp_row_disp_share", _type_body(self.gui, "te_ce_gp_row"),
                                 re.S).group(1))
        esc_value = int(re.findall(r"maximumsize = \{ (\d+) -1 \}", self.escalation)[1])
        cases = [
            (LONGEST_STATE, "row", self.name_cell, "a territory's name"),
            ("+99", *self.territory_row["name_extra"][::-1], "a bloc's other states"),
            ("100%", *self.territory_row["primary"][::-1], "primary share"),
            ("99.9", *self.territory_row["sol"][::-1], "standard of living"),
            ("999.99M", *self.territory_row["gdp"][::-1], "a territory's GDP"),
            ("999.99M", *self.subject_row["gdp"][::-1], "a subject's GDP"),
            ("100", *self.subject_row["ld"][::-1], "a subject's liberty desire"),
            ("120", *self.war_row["months"][::-1], "months at war"),
            ("3", *self.war_row["backers"][::-1], "backers"),
            ("-1.20/mo", *self.gp_row["effect"][::-1], "a great power's weight"),
            ("100%", "row", gp_share, "a great power's share of prestige"),
            ("-2.00/mo", "row", esc_value, "an escalation's loss"),
            ("Stability", ov_label[1], ov_label[0], "the bar's label"),
            ("100% (-1.50/mo)", ov_value[1], ov_value[0], "the overview's value"),
            ("-10.00", "row", pillar_value, "a term's value"),
            ("Supporting: 100%", legend[1], legend[0], "the pie's legend"),
            ("3 / 3", "row", level, "a programme's level"),
            ("+1.50/mo", "row", term, "a programme's stability"),
        ]
        for text, font, cell, what in cases:
            with self.subTest(what=what):
                self.assertFits(text, font, cell, what)


SGUIS = os.path.join(REPO, "common", "scripted_guis", "colonial_empire_sguis.txt")
# Each programme's row in te_ce_sec_programmes, its op codes (raise, lower) and
# the helpers colonial_empire_policy_sgui calls for them.
STEPPERS = [("invest", 0, 1), ("garrison", 2, 3), ("assimilation", 4, 5)]


class ProgrammeStepperTest(unittest.TestCase):
    """Each programme is a level, 0-3, with a minus and a plus (2026-10). Both
    controls are always drawn and grey out through IsValid; each addresses the
    op codes the scripted GUI maps to that programme's down and up steps."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.section = _type_body(cls.gui, "te_ce_sec_programmes")
        sgui = _read(SGUIS)
        cls.policy = _block(sgui, "colonial_empire_policy_sgui")

    def _rows(self):
        return [self.section[slice(*_span(self.section, m.start()))]
                for m in re.finditer(r"colonial_empire_policy_row = \{", self.section)]

    def test_each_row_steps_its_own_programme(self):
        rows = self._rows()
        self.assertEqual(len(rows), len(STEPPERS))
        for (p, up, down), row in zip(STEPPERS, rows):
            with self.subTest(programme=p):
                self.assertIn(f'text = "je_colonial_empire_level_{p}"', row)
                for block, op in (("up_action", up), ("down_action", down)):
                    body = row[slice(*_span(row, row.index(f'blockoverride "{block}"')))]
                    ops = set(re.findall(r"\(CFixedPoint\)(\d+)", body))
                    self.assertEqual(ops, {str(op)}, block)
                    self.assertNotIn("visible", body, "a stepper is always drawn for the player (greyed, not hidden); "
                                     "only te_own_country_only hides it, for another country")
                    for prop in ("enabled", "onclick", "tooltip"):
                        self.assertRegex(body, rf"\b{prop} = ")

    def test_the_op_table_maps_to_the_steps(self):
        for p, up, down in STEPPERS:
            for op, way in ((up, "up"), (down, "down")):
                with self.subTest(op=op):
                    self.assertRegex(self.policy, rf"scope:op = {op} \}}\s*colonial_empire_possible_{p}_{way} = yes")
                    self.assertRegex(self.policy, rf"scope:op = {op} \}}\s*colonial_(?:empire_effect|programme)_{p}_{way} = yes")

    def test_the_level_reads_the_guarded_value(self):
        loc = _loc()
        for p, value in (("invest", "colonial_invest_level_value"), ("garrison", "colonial_garrison_level_value"),
                         ("assimilation", "colonial_assim_level_value")):
            with self.subTest(programme=p):
                self.assertIn(f"ScriptValue('{value}')", loc[f"je_colonial_empire_level_{p}"])
                self.assertNotIn("Var(", loc[f"je_colonial_empire_level_{p}"])


class PressureTableTest(unittest.TestCase):
    """CE-2 (2026-10-27): International Pressure is a row per great power with
    a stance and what it does to stability a month, built at the monthly
    assessment, the same weight the bar's own terms give it."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.section = _type_body(cls.gui, "te_ce_sec_pressure")
        cls.display = _read(DISPLAY)
        cls.values = _read(VALUES)

    def test_a_row_per_container(self):
        self.assertRegex(self.section, r'datamodel = "\[Country\.MakeScope\.GetList\(\'colonial_empire_gp_rows\'\)\]"'
                                       r'\s*item = \{\s*te_ce_gp_row = \{\s*datacontext = "\[Scope\.GetScriptContainer\]"')
        self.assertIn("IsDataModelEmpty( Country.MakeScope.GetList('colonial_empire_gp_rows') )", self.section)
        self.assertIn('text = "je_colonial_empire_pressure_none"', self.section)
        self.assertNotIn("ExecuteTooltip", self.section, "no script-built text")
        row = _type_body(self.gui, "te_ce_gp_row")
        # The covert rows' proven chain to a country (gotcha #15).
        self.assertIn('datacontext = "[ScriptContainer.MakeScope.Var(\'ce_gp_capital\').GetState.GetCountry]"', row)
        for value in ("colonial_gp_row_disp_stance", "colonial_gp_row_disp_share"):
            self.assertIn(f"ScriptValue('{value}')", row)
        # The prestige moved to the hover (2026-11-03), which reads the
        # container alone and speaks of the empire, not of us (gotcha #24).
        tt = _loc()["je_colonial_empire_gp_row_tt"]
        for value in ("colonial_gp_row_disp_prestige", "colonial_gp_row_disp_share"):
            self.assertIn(value, tt)
        self.assertNotRegex(tt, r"(?<![\w.])Country\.")
        self.assertNotRegex(tt, r"\b(ours|our|us)\b")
        self.assertIn("colonial_gp_row_disp_weight", _loc()["je_colonial_empire_gp_effect"])
        _assert_rooted_at_the_player(self, row)

    def test_the_rows_weigh_each_power_as_the_bar_does(self):
        refresh = _block(self.display, "colonial_empire_refresh_gp_rows")
        for stance, per in (("gp_anti_colonial_stance", "colonial_gp_condemnation_per_power"),
                            ("gp_pro_colonial_stance", "colonial_gp_support_per_power")):
            with self.subTest(stance=stance):
                self.assertRegex(refresh, rf"limit = \{{\s*NOT = \{{ this = scope:ce_gp_empire \}}\s*"
                                          rf"country_rank >= rank_value:great_power\s*has_variable = {stance}\s*\}}"
                                          rf"\s*order_by = prestige[^}}]*?PER = {per} \}}")
        for term, per in (("colonial_stability_term_gp_condemnation", "colonial_gp_condemnation_per_power"),
                          ("colonial_stability_term_gp_support", "colonial_gp_support_per_power")):
            self.assertIn(f"multiply = {per}", _block(self.values, term))
        # Condemners first.
        self.assertLess(refresh.index("gp_anti_colonial_stance"), refresh.index("gp_pro_colonial_stance"))
        row = _block(self.display, "colonial_empire_gp_row")
        weight = _block(_read(VALUES), "colonial_gp_condemnation_weight")
        for clamp in ("min = 0.25", "max = 2"):
            self.assertIn(clamp, row)
            self.assertIn(clamp, weight)
        self.assertIn("multiply = $PER$", row)
        self.assertIn("exists = scope:ce_gp_new", row, "every use of a new container is guarded")

    def test_the_rows_are_rebuilt_not_stacked(self):
        refresh = _block(self.display, "colonial_empire_refresh_gp_rows")
        self.assertLess(refresh.index("colonial_empire_clear_gp_rows = yes"), refresh.index("ordered_country"))
        # Every empire's, the AI's too (owner, 2026-11-03): National Info lists
        # who presses another country.
        self.assertNotIn("is_player", refresh)
        # The pool every row's share divides by, walked once, before the rows.
        self.assertLess(refresh.index("set_variable = { name = colonial_empire_gp_pool value = colonial_gp_prestige_pool }"),
                        refresh.index("ordered_country"))
        self.assertIn("scope:ce_gp_empire.var:colonial_empire_gp_pool", _block(self.display, "colonial_empire_gp_row"))
        self.assertIn("remove_variable = colonial_empire_gp_pool", _block(self.display, "colonial_empire_clear_gp_rows"))
        clear = _block(self.display, "colonial_empire_clear_gp_rows")
        self.assertIn("hidden_effect = {", clear)
        self.assertLess(clear.index("add_to_temporary_list = ce_gp_old_rows"), clear.index("clear_variable_list = colonial_empire_gp_rows"))
        self.assertLess(clear.index("clear_variable_list = colonial_empire_gp_rows"), clear.index("destroy_container = yes"))
        self.assertIn("colonial_empire_refresh_gp_rows = yes", _block(self.display, "colonial_empire_refresh_display"))

    def test_the_escalations_read_the_bars_own_losses(self):
        for name, term in (("isolation", "colonial_stability_term_gp_high_pressure"),
                           ("consensus", "colonial_stability_term_gp_extreme_pressure")):
            with self.subTest(escalation=name):
                self.assertIn(f"add = colonial_gp_{name}_loss", _block(self.values, term))
                self.assertIn(f"ScriptValue('colonial_gp_{name}_loss')", _loc()[f"je_colonial_empire_pressure_{name}_value"])
                self.assertIn(f'text = "je_colonial_empire_pressure_{name}"', self.section)


class ProgrammeRowTest(unittest.TestCase):
    """CE-6 (2026-10-27): a programme's row is its name, level, stability a
    month and the stepper, all at the row size; its costs are on the hover."""

    def test_the_row_and_its_hover(self):
        gui = _read(GUI)
        self.assertNotIn('"row_cost"', gui)
        section = _type_body(gui, "te_ce_sec_programmes")
        loc = _loc()
        for p, term in (("invest", "colonial_stability_term_invest"), ("garrison", "colonial_stability_term_garrison"),
                        ("assimilation", "colonial_stability_term_assim")):
            with self.subTest(programme=p):
                self.assertIn(f'text = "je_colonial_empire_term_{p}"', section)
                self.assertIn(f"ScriptValue('{term}')", loc[f"je_colonial_empire_term_{p}"])
                self.assertIn(f'text = "je_colonial_empire_row_{p}_short"', section)
                tt = loc[f"je_colonial_empire_tt_{p}"]
                self.assertIn("\\nUpkeep: ", tt)
                self.assertIn("\\nOne-off: ", tt)
                self.assertNotIn("Bar contribution", tt, "the row shows it")
                self.assertIn(".GetDesc]", tt)
        self.assertIn("change_infamy = colonial_garrison_start_infamy",
                      _block(_read(DECOLONIZATION), "colonial_programme_garrison_up"))
        self.assertIn("colonial_garrison_start_infamy", loc["je_colonial_empire_tt_garrison"])


class SubjectRowSelfCheckTest(unittest.TestCase):
    """CE-1 rests on State.GetCountry from a datamodel item, which nothing in
    this mod had proven (gotcha #15). The first subject row drawn reports once a
    game, TE_SELF_CHECK OK|BROKEN ce_subject_row, and the play-test list names
    the fallback (CLAUDE.md "In-game checks")."""

    def test_the_row_reports_once(self):
        row = _type_body(_read(GUI), "te_ce_subject_row")
        flag = "GetVariableSystem.Exists('colonial_empire_selfcheck_subject')"
        for check, name_gate in (("1", "Not( EqualTo_string( State.GetCountry.GetNameNoFormatting, '' ) )"),
                                 ("0", "EqualTo_string( State.GetCountry.GetNameNoFormatting, '' )")):
            with self.subTest(check=check):
                m = re.search(r"widget = \{\s*size = \{ 1 1 \}\s*visible = \"\[And\( Not\( " + re.escape(flag) + r" \), "
                              + re.escape(name_gate) + r" \)\]\"\s*state = \{\s*name = _show\s*on_start = \"([^\"]*)\"\s*"
                              r"on_start = \"\[GetVariableSystem\.Set\( 'colonial_empire_selfcheck_subject', '1' \)\]\"", row)
                self.assertTrue(m, check)
                self.assertIn("GetScriptedGui('colonial_empire_selfcheck_subject_sgui').Execute(", m.group(1))
                self.assertIn(f"AddScope( 'ce_check', MakeScopeValue( '(CFixedPoint){check}' ) )", m.group(1))
                self.assertIn("AddScope( 'ce_capital', State.MakeScope )", m.group(1))
        # Outside the row's flow, so the two 1x1 widgets take no room.
        self.assertLess(row.rindex("size = { 1 1 }"), row.index("flowcontainer = {"))

    def test_the_handler_logs_once_a_game(self):
        sgui = _block(_read(SGUIS), "colonial_empire_selfcheck_subject_sgui")
        self.assertIn("saved_scopes = { ce_capital ce_check }", sgui)
        self.assertIn("ai_is_valid = { always = no }", sgui)
        self.assertIn("NOT = { has_global_variable = te_selfcheck_ce_subject_row }", sgui)
        self.assertIn("set_global_variable = te_selfcheck_ce_subject_row", sgui)
        self.assertIn("scope:ce_capital = { exists = owner }", sgui, "a capital with no owner is no test")
        self.assertIn('debug_log = "TE_SELF_CHECK OK ce_subject_row', sgui)
        self.assertIn('debug_log = "TE_SELF_CHECK BROKEN ce_subject_row', sgui)
        self.assertNotIn("SCOPE.s", sgui, "a saved scope does not print reliably in debug_log")
        playtest = _read(os.path.join(REPO, "docs", "testing", "colonial-holdings-playtest.md"))
        self.assertIn("ce_subject_row", playtest)


class LocHygieneTest(unittest.TestCase):
    def test_new_concepts_are_defined_and_named(self):
        concepts = _read(CONCEPTS)
        loc = _loc()
        for c in ("concept_colonial_band", "concept_colonial_overreach", "concept_colonial_territory",
                  "concept_overseas_colony", "concept_colonial_subject"):
            self.assertRegex(concepts, rf"(?m)^{c} = \{{\}}", c)
            self.assertTrue(loc.get(c) and loc.get(f"{c}_desc"), c)

    def test_no_tooltip_or_line_ends_in_a_blank_line(self):
        for key, value in _loc().items():
            if key.startswith(("je_colonial_empire_", "concept_colonial_")):
                with self.subTest(key=key):
                    self.assertFalse(value.startswith("\\n") or value.endswith("\\n"), value)

    def test_no_text_mixes_words_and_data(self):
        # `text = "[X] / 100"` logs "Unlocalized text": a text is a loc key or one binding.
        for n, line in enumerate(_read(GUI).splitlines(), 1):
            for m in re.finditer(r'(?<![\w])text\s*=\s*"([^"]*)"', line):
                if "[" in m.group(1):
                    with self.subTest(line=n):
                        self.assertTrue(m.group(1).startswith("[") and m.group(1).endswith("]")
                                        and m.group(1).count("[") == 1, m.group(1))


class LiberationContagionTest(unittest.TestCase):
    """2026-10-10 report: ~20 Colonial Crisis modifiers at once. Every country
    form_decolonized_country creates runs apply_decolonization_path, which hands
    the other empires a 12-month Colonial Crisis, and Planned Full Decolonization
    (decolonization_events.401.a, the AI's ce_planned_decolonization) forms one
    country per eligible state in a single effect. A same-name add_modifier
    stacks, so each empire must take one copy at a time, guarded by a variable
    the loop's next pass can read at once."""

    def setUp(self):
        decol = _read(DECOLONIZATION)
        # apply_decolonization_path calls the contagion once for every country it forms.
        self.assertIn("has_journal_entry = je_colonial_empire", _block(decol, "apply_decolonization_path"))
        self.path = _strip_comments(_block(decol, "apply_decolonization_path"))

    def _contagion_blocks(self):
        blocks = []
        for m in re.finditer(r"every_country = \{", self.path):
            a, b = _span(self.path, m.end() - 1)
            if "colonial_stability_negative_event" in self.path[a:b]:
                blocks.append(self.path[a + 1:b])
        return blocks

    def test_the_crisis_is_handed_out_once_and_only_by_the_guarded_walk(self):
        self.assertEqual(len(re.findall(r"colonial_stability_negative_event", self.path)), 1)
        self.assertEqual(len(self._contagion_blocks()), 1)

    def test_an_empire_holds_one_contagion_at_a_time(self):
        body = self._contagion_blocks()[0]
        a, b = _span(body, body.index("limit = {") + len("limit = {") - 1)
        self.assertRegex(body[a:b], r"NOT = \{ has_variable = decol_liberation_contagion \}")
        guard = re.search(r"set_variable = \{ name = decol_liberation_contagion months = (\d+) \}", body)
        crisis = re.search(r"name = colonial_stability_negative_event\s+months = (\d+)", body)
        self.assertTrue(guard and crisis, body)
        self.assertEqual(guard.group(1), crisis.group(1))


class DecolonizedCultureScopeTest(unittest.TestCase):
    """A saved scope lasts until the whole effect chain ends, and decolonization
    events .201 / .204 (up to three) and .401.a (one per marked state) call
    form_decolonized_country more than once in one option. The culture used to
    be saved only when a branch found one, so a capital with no homeland culture
    found the previous country's still set, skipped both fallbacks and formed
    with it. The pick is decol_choose_release_culture now (2026-10-24), shared
    with .402's preview: it clears its scope first, and its steps test what the
    call has found in a local variable, never the scope's `exists`."""

    # Saved by the helper's first two statements on every call, and read after
    # the create (the helper's tail, apply_decolonization_path), so never cleared.
    FRESH = ("new_country_capital", "decolonizing_parent")

    @classmethod
    def setUpClass(cls):
        decol = _read(DECOLONIZATION)
        cls.helper = _strip_comments(_block(decol, "form_decolonized_country"))
        cls.legacy = _strip_comments(_block(decol, "apply_decolonization_path") + _block(decol, "decol_path_legacy")
                                     + _block(decol, "apply_decolonization_path"))
        cls.pick = _strip_comments(_block(decol, "decol_choose_release_culture"))

    def test_the_capital_and_parent_are_saved_on_every_call(self):
        self.assertRegex(self.helper, r"\A\s*save_scope_as = new_country_capital\s+"
                                      r"owner = \{ save_scope_as = decolonizing_parent \}")
        for name in self.FRESH:
            with self.subTest(scope=name):
                self.assertNotIn(f"clear_saved_scope = {name}", self.helper + self.legacy)

    def test_the_culture_is_picked_afresh_before_its_first_use(self):
        tested = set(re.findall(r"exists = scope:(\w+)", self.helper + self.legacy)) - set(self.FRESH)
        self.assertEqual(tested, {"new_country_culture"}, "a new scope tested by exists needs a clear")
        first = re.search(r"\bnew_country_culture\b", self.helper)
        self.assertEqual(first.start(), self.helper.index(
            "decol_choose_release_culture = { CULTURE_SCOPE = new_country_culture }") + len(
            "decol_choose_release_culture = { CULTURE_SCOPE = "))

    def test_the_pick_clears_its_scope_first_and_never_tests_it(self):
        clear = re.search(r"if = \{\s*limit = \{ exists = scope:\$CULTURE_SCOPE\$ \}\s*"
                          r"clear_saved_scope = \$CULTURE_SCOPE\$\s*\}", self.pick)
        self.assertIsNotNone(clear)
        self.assertEqual(self.pick.count("exists = scope:$CULTURE_SCOPE$"), 1, "the steps read local_var, not exists")
        self.assertLess(clear.start(), self.pick.index("every_scope_culture"))
        self.assertIn("local_var:decol_release_culture_best <= 0", self.pick)

class WideLayoutTest(unittest.TestCase):
    """te_ce_wide_sections, the window's full-screen Colonial Empire (spec
    2026-11-02-te-window-wide-mode § 7): the tab's sections in three columns,
    read down each and then across, under the narrow layout's gates."""

    def test_the_columns(self):
        columns = assert_wide_matches_narrow(self, "te_ce_wide_sections", layout=("te_ce_tab_body", "te_ce_tab_layout"))
        self.assertEqual(columns, [
            ["te_ce_overview_panel", "te_ce_sec_holdings", "te_ce_sec_stability"],
            ["te_ce_sec_pressure", "te_ce_sec_programmes", "te_ce_sec_stance", "te_ce_sec_powers"],
            ["te_ce_sec_history"]])

    def test_the_window_mounts_it_full_screen(self):
        tab = next(t for t in window_gen.TABS if t.key == "colonial_empire")
        self.assertEqual((tab.layout, tab.wide), ("te_ce_tab_layout", "te_ce_wide_sections"))


class PrivateTest(unittest.TestCase):
    """What another country's Colonial Empire shows (National Info, spec
    2026-11-02-charts-help-national-info § 6.4): its holdings, stability,
    programmes, pressure, stance and history, and no control. Each part only
    the player's own panel draws sits under te_own_country_only: every control,
    the rows script builds for a played country alone, the entry's own bar,
    and the hover of the player's stance on The Colonial Powers. Another
    country's panel says why a list has no rows. GuardTest
    (test_te_system_tab_bodies.py) finds any control left unguarded; this
    names the parts, so a guard can't move off one unnoticed."""

    @classmethod
    def setUpClass(cls):
        cls.types = gui_test_helpers.mod_types()

    def _guarded(self, type_name, needle, count=1):
        """Each place `needle` sits in the type's body, under the guard."""
        body = self.types[type_name].body
        spans = gui_test_helpers.guard_spans(body)
        places = [m.start() for m in re.finditer(re.escape(needle), body)]
        self.assertEqual(len(places), count, f"{type_name}: {needle}")
        for pos in places:
            self.assertTrue(gui_test_helpers.in_spans(pos, spans), f"{type_name}: {needle} is not the player's own")

    def test_every_control_is_the_players(self):
        for name in ("te_ce_wide_sections", "te_ce_readout"):
            with self.subTest(panel=name):
                self.assertEqual(gui_test_helpers.unguarded_controls({name}, self.types), [])

    def test_the_controls(self):
        self._guarded("te_ce_sec_stance", "GetScriptedGui('colonial_empire_stance_sgui')")
        self._guarded("te_ce_sec_stance", "ScriptedGui.Execute(", 3)
        self._guarded("te_ce_sec_programmes", "ScriptedGui.Execute(", 6)
        self._guarded("te_ce_sec_holdings", "ScriptedGui.Execute(", 1)   # Planned Full Decolonization
        self._guarded("te_ce_sec_holdings", 'text = "je_colonial_empire_holdings_whole"')
        self._guarded("te_ce_war_row", "ScriptedGui.Execute(", 1)        # Open Talks

    def test_the_rows_only_a_played_country_has(self):
        """colonial_empire_refresh_display builds these for a played country
        alone, so another country's would be empty (and its "none" line false)."""
        self._guarded("te_ce_sec_holdings", "GetList('colonial_empire_blocs')")
        self._guarded("te_ce_sec_holdings", "GetList('colonial_empire_subject_capitals')")
        # an AI's territories never have rows, so their pending line would stand for good
        self._guarded("te_ce_sec_holdings", "ScriptValue('colonial_empire_disp_territories_pending')")
        self._guarded("te_ce_overview_panel", "JournalEntry.GetScriptedProgressBars")

    def test_another_countrys_notes(self):
        for name, key, count in (("te_ce_sec_holdings", "je_colonial_empire_rows_own_only_ni", 2),):
            body = self.types[name].body
            with self.subTest(note=key):
                found = re.findall(rf'visible = "\[([^"]*)\]"\s*text = "{key}"', body)
                self.assertEqual(len(found), count)
                for gate in found:
                    self.assertTrue(gate.startswith("Not( Country.IsLocalPlayer )")
                                    or gate.startswith("And( Not( Country.IsLocalPlayer ),"), gate)
        self.assertIn("Listed one by one only on a country's own panel.", _loc()["je_colonial_empire_rows_own_only_ni"])

    def test_the_powers_hover_is_the_players(self):
        """The Colonial Powers are the world's (the player's copy, on # world:
        lines), but a row's hover is what the player's stance does to it."""
        body = self.types["te_ce_sec_powers"].body
        spans = gui_test_helpers.guard_spans(body)
        lists = [m.start() for m in re.finditer(r"datamodel = \"\[GetPlayer\.MakeScope\.GetList\('decol_world_rows'\)\]\"",
                                                body)]
        self.assertEqual(len(lists), 2)
        rows = [body[slice(*_span(body, body.index("te_ce_power_row = {", pos)))] for pos in lists]
        guarded = [gui_test_helpers.in_spans(pos, spans) for pos in lists]
        self.assertEqual(guarded, [True, False])
        self.assertNotIn("row_tooltip", rows[0])
        self.assertIn('blockoverride "row_tooltip" {}', rows[1])
        row = self.types["te_ce_power_row"].body
        self.assertRegex(row, r'block "row_tooltip" \{\s*tooltip = "\[SelectLocalization\( Not\( EqualTo_CFixedPoint\( '
                              r"ScriptContainer\.MakeScope\.ScriptValue\('ce_pw_row_disp_weight'\)")

    # The other half (spec § 6.4's Shown column, "holdings, stability, the
    # programs, pressure, the history", and #1350's stance and powers): what
    # another country's panel still draws, so a guard that hides too much fails
    # too. Each (type, what, how many another country's panel draws of it).
    SHOWN = (
        ("te_ce_overview_panel", "te_ce_ov_bar_row = {", 1),        # another country's stability row
        ("te_ce_overview_panel", "te_banking_ov_cell = {", 4),      # band, great powers, held, programs
        ("te_ce_overview_panel", "te_ce_ov_pie = {", 1),
        ("te_ce_overview_panel", "te_ce_ov_programme = {", 3),
        ("te_ce_sec_holdings", 'text = "je_colonial_empire_holdings_wars"', 1),
        ("te_ce_sec_holdings", "te_ce_war_row = {", 3),
        ("te_ce_sec_holdings", 'text = "je_colonial_empire_holdings_territories"', 1),   # the count
        ("te_ce_sec_holdings", 'text = "je_colonial_empire_holdings_subjects"', 1),
        ("te_ce_sec_stability", "colonial_empire_pillar_row = {", 14),
        ("te_ce_sec_pressure", "te_ce_escalation_row = {", 2),
        ("te_ce_sec_programmes", "colonial_empire_policy_row = {", 3),
        ("te_ce_sec_stance", "te_ce_stance_line = {", 4),
        ("te_ce_sec_pressure", "te_ce_gp_head = {", 1),
        ("te_ce_sec_pressure", "te_ce_gp_row = {", 1),
        ("te_ce_sec_powers", "te_ce_power_row = {", 1),             # the copy with no hover
        ("te_ce_sec_history", "te_hist_ce_stability = {", 1),
        ("te_ce_sec_history", "te_hist_ce_drift = {", 1),
    )
    SECTIONS = ("te_ce_overview_panel", "te_ce_sec_holdings", "te_ce_sec_stability", "te_ce_sec_pressure",
                "te_ce_sec_programmes", "te_ce_sec_stance", "te_ce_sec_powers", "te_ce_sec_history")
    # What each panel draws; the readout is #1350's stance and powers alone.
    PANELS = {"te_ce_wide_sections": SECTIONS, "te_ce_readout": ("te_ce_sec_stance", "te_ce_sec_powers")}
    SHOWN_KEYS = {
        "te_ce_wide_sections": [f"je_colonial_empire_{k}" for k in (
            "ov_band_label", "ov_gp_label", "ov_held_label", "ov_programmes_label", "ov_held_colonies",
            "ov_held_subjects", "ov_stability_value_ni", "ov_tick_ni_tt", "ov_heading_ni_tt", "ov_gp_tt_theirs",
            "ov_programmes_tt_theirs", "ov_legend_condemn", "ov_legend_support",
            "holdings_wars", "holdings_territories", "holdings_subjects", "holdings_territories_tt_theirs",
            "rows_own_only_ni",
            "drift_laws", "drift_igs", "drift_prestige", "drift_policies", "drift_domestic",
            "drift_support", "drift_overreach", "drift_gp", "drift_acceptance", "drift_cap", "drift_held", "drift_total",
            "pressure_header", "pressure_isolation", "pressure_consensus", "pressure_none", "pressure_none_theirs",
            "gp_head_share", "gp_head_share_tt_theirs", "gp_head_stance_tt_theirs",
            "programmes_header", "term_invest", "term_garrison", "term_assimilation", "level_invest",
            "level_garrison", "level_assimilation",
            "stance_header_theirs", "stance_label", "stance_anti", "stance_neutral", "stance_pro",
            "stance_force_label", "stance_share_label", "stance_share", "stance_share_tt_theirs", "stance_share_none",
            "stance_next_label", "powers_header", "history_header")] + ["te_hist_since"],
        "te_ce_readout": [f"je_colonial_empire_{k}" for k in (
            "stance_header_theirs", "stance_label", "stance_anti", "stance_neutral", "stance_pro",
            "stance_force_label", "stance_share_label", "stance_share", "stance_share_tt_theirs", "stance_share_none",
            "stance_next_label", "powers_header")],
    }

    def test_another_country_sees_its_sections(self):
        """Each section is drawn, its root not the player's own (a type whose
        root carries the guard is in view.open but draws nothing)."""
        for panel, sections in self.PANELS.items():
            view = gui_test_helpers.panel_view({panel}, self.types)
            for name in sections:
                with self.subTest(panel=panel, section=name):
                    self.assertIn(name, view.open, f"another country's panel doesn't draw {name}")
                    self.assertNotIn((0, len(self.types[name].body)), view.skip[name], f"{name}'s root is the player's")

    def test_another_country_sees_each_part(self):
        for panel, sections in self.PANELS.items():
            view = gui_test_helpers.panel_view({panel}, self.types)
            for name, needle, drawn in self.SHOWN:
                if name not in sections:
                    continue
                body = self.types[name].body
                # the needle's last character: an instance's own brace, so a guard
                # on the instance itself counts
                places = [m.end() - 1 for m in re.finditer(re.escape(needle), body)]
                with self.subTest(panel=panel, part=needle):
                    self.assertTrue(places, f"{name}: {needle}")
                    self.assertEqual(sum(not gui_test_helpers.in_spans(p, view.skip[name]) for p in places), drawn,
                                     f"another country's panel draws {needle} a different number of times")

    def test_another_country_renders_its_text(self):
        loc = gui_test_helpers.load_loc()
        for panel, wanted in self.SHOWN_KEYS.items():
            keys = gui_test_helpers.panel_loc_keys({panel}, self.types, loc)
            with self.subTest(panel=panel):
                self.assertEqual([k for k in wanted if k not in keys], [], "another country's panel doesn't render these")

    def test_only_the_guard_asks_whether_the_country_is_the_players(self):
        """A visible that asks Country.IsLocalPlayer outside a Not( ) hides a
        part from another country without the guard's name, so the tests
        above couldn't see it: only te_own_country_only may ask it that way."""
        for name, td in self.types.items():
            if not td.path.endswith("colonial_empire_widget.gui"):
                continue
            for m in re.finditer(r"Country\.IsLocalPlayer", td.body):
                with self.subTest(type=name, line=td.line + td.body.count("\n", 0, m.start())):
                    self.assertEqual(td.body[m.start() - 5:m.start()], "Not( ")

    def test_a_guarded_wrapper_keeps_the_rows_spacing(self):
        """A vertical wrapper the guard sits on holds rows its parent spaced
        before: its spacing is its parent's, so the player's rows don't move."""
        spacing = re.compile(r"(?<![\w.])spacing\s*=\s*(\d+)")
        found = 0
        for name, td in self.types.items():
            if not td.path.endswith("colonial_empire_widget.gui"):
                continue
            body = td.body
            for a, b in gui_test_helpers.guard_spans(body):
                own = gui_test_helpers.own_props(body[a + 1:b])
                if (a, b) == (0, len(body)) or not re.search(r"\bdirection\s*=\s*vertical\b", own):
                    continue
                found += 1
                pa, pb = gui_test_helpers.enclosing_block(body, a)
                parent = gui_test_helpers.own_props(body if (pa, pb) == (0, len(body)) else body[pa + 1:pb])
                with self.subTest(type=name, line=td.line + body.count("\n", 0, a)):
                    mine, theirs = spacing.search(own), spacing.search(parent)
                    self.assertEqual(mine and mine.group(1), theirs and theirs.group(1))
                    self.assertRegex(parent, r"\bignoreinvisible\s*=\s*yes\b", "the hidden wrapper takes no gap")
        self.assertEqual(found, 4, "territories, subjects, the whole empire, the powers list")

    def test_another_countrys_text_counts_the_great_powers(self):
        """colonial_empire_disp_gp_condemners and _supporters count the rows of
        colonial_empire_gp_rows, which script builds for every empire with the
        entry since 2026-11-03 (a played country only before, when another
        country's text could not count them), so both hovers do."""
        loc = gui_test_helpers.load_loc()
        for key in ("je_colonial_empire_ov_gp_tt_ours", "je_colonial_empire_ov_gp_tt_theirs"):
            with self.subTest(key=key):
                self.assertIn("colonial_empire_disp_gp_condemners", loc[key])
                self.assertIn("colonial_empire_disp_gp_supporters", loc[key])
        keys = gui_test_helpers.panel_loc_keys({"te_ce_wide_sections"}, self.types, loc)
        self.assertIn("je_colonial_empire_ov_gp_tt_theirs", keys)


class ObserverTest(unittest.TestCase):
    """An observer has no GetPlayer (gui_modding_guide.md, An observer has no
    GetPlayer): a scripted GUI rooted on it logs an untyped-trigger line every
    frame, and a read of it shows nothing. National Info draws this panel for
    an observer, so every # world: read (the player's copy of a world list)
    sits under a Not( GetMetaPlayer.IsObserver ) gate; a gate on a type's root
    holds only while no instance sets its own visible (gotcha #17)."""

    GATE = re.compile(r'(?<![\w.])visible\s*=\s*"\[(?:And\(\s*)?Not\(\s*GetMetaPlayer\.IsObserver\s*\)')

    def test_every_world_read_is_hidden_for_an_observer(self):
        types = gui_test_helpers.mod_types()
        found = 0
        for name, td in types.items():
            if not td.path.endswith("colonial_empire_widget.gui") or "# world:" not in td.raw:
                continue
            lines = td.body.split("\n")
            for i, raw_line in enumerate(td.raw.split("\n")):
                if "# world:" not in raw_line:
                    continue
                found += 1
                pos = sum(len(x) + 1 for x in lines[:i + 1]) + len(lines[i + 1]) - len(lines[i + 1].lstrip())
                with self.subTest(type=name, line=td.line + i + 1):
                    self.assertTrue(self._gated(td.body, pos, name, types), "a # world: read an observer reaches")
        self.assertGreaterEqual(found, 5, "The Colonial Powers' five world reads")

    def _gated(self, body, pos, name, types):
        while True:
            a, b = gui_test_helpers.enclosing_block(body, pos)
            root = (a, b) == (0, len(body))
            own = gui_test_helpers.own_props(body if root else body[a + 1:b])
            if self.GATE.search(own):
                if root:   # no instance replaces the root's visible
                    for other in types.values():
                        for m in re.finditer(rf"(?<![\w.]){name} = \{{", other.body):
                            inst = gui_test_helpers.own_props(other.body[m.end():gui_test_helpers._close(
                                other.body, m.end() - 1)])
                            self.assertNotRegex(inst, r"(?<![\w.])visible\s*=", f"{other.name} sets {name}'s visible")
                return True
            if root:
                return False
            pos = a


class ScriptTooltipTest(unittest.TestCase):
    """The lines a public scripted GUI's tooltip prints for another country's
    panel. Its effect's or trigger's custom_tooltip keys were reached by no
    panel's loc closure when this was written (BindingTest follows them since
    #1361; this holds the two by name). The readout's unlock
    checklist (te_window_colonial_empire_entry_unlock_sgui's IsValidTooltip)
    and the history charts' markers (te_history_marker_tooltip) are the two:
    they read no player and no entry, and don't speak as the player."""

    TOOLTIP = re.compile(r"GetScriptedGui\('(\w+)'\)\.(?:ExecuteTooltip|IsValidTooltip)")
    CUSTOM = re.compile(r"\bcustom_tooltip(?:_no_bullet)?\s*=\s*")
    # Banking's marker line, which its binding PR (#1360) rewords
    BANKING = {"te_hist_mk_crash_contagion_tt"}

    @classmethod
    def setUpClass(cls):
        cls.types = gui_test_helpers.mod_types()
        cls.loc = gui_test_helpers.load_loc()
        cls.sguis = cls._blocks("scripted_guis")
        cls.calls = {**cls._blocks("scripted_triggers"), **cls._blocks("scripted_effects")}

    @staticmethod
    def _blocks(folder):
        out = {}
        for path in sorted(glob.glob(os.path.join(REPO, "common", folder, "*.txt"))):
            text = gui_test_helpers._strip_comments(gui_test_helpers._read(path))
            for m in re.finditer(r"(?m)^(\w+)\s*=\s*\{", text):
                out[m.group(1)] = text[m.end():gui_test_helpers._close(text, m.end() - 1)]
        return out

    def _printed(self, body, depth=0):
        """The loc keys a trigger or effect body prints, through the scripted
        triggers and effects it calls. A custom_tooltip block prints its text
        in place of its contents, so the walk doesn't go inside one."""
        self.assertLess(depth, 10)
        keys, rest, i = set(), [], 0
        for m in self.CUSTOM.finditer(body):
            if m.start() < i:
                continue
            if body[m.end()] == "{":
                end = gui_test_helpers._close(body, m.end())
                text = re.search(r"\btext\s*=\s*([\w.$\-]+)", body[m.end() + 1:end])
                keys |= {text.group(1)} if text else set()
                rest.append(body[i:m.start()])
                i = end + 1
            else:
                keys.add(re.match(r"[\w.$\-]+", body[m.end():]).group())
        rest = "".join(rest) + body[i:]
        for m in re.finditer(r"\b(\w+)\s*=\s*(yes|no|\{)", rest):
            callee = self.calls.get(m.group(1))
            if callee is None:
                continue
            if m.group(2) == "{":
                args = rest[m.end():gui_test_helpers._close(rest, m.end() - 1)]
                for arg, value in re.findall(r"(\w+)\s*=\s*([\w.\-]+)", args):
                    callee = callee.replace(f"${arg}$", value)
            keys |= self._printed(callee, depth + 1)
        return keys

    def _drawn_sguis(self, panel):
        view = gui_test_helpers.panel_view({panel}, self.types)
        found = set()
        for name in view.open:
            text = gui_test_helpers.unguarded(self.types[name].body, view.skip[name])
            found |= set(self.TOOLTIP.findall(text))
            # a datacontext's scripted GUI, which this can't name: every one is the player's
            with self.subTest(panel=panel, type=name):
                self.assertNotRegex(text, r"(?<![\w'])ScriptedGui\.(?:ExecuteTooltip|IsValidTooltip)")
        for key in gui_test_helpers.panel_loc_keys({panel}, self.types, self.loc):
            found |= set(self.TOOLTIP.findall(self.loc[key]))
        return found

    def test_the_printed_lines_read_no_player_and_speak_as_no_one(self):
        printed = set()
        sguis = self._drawn_sguis("te_ce_wide_sections") | self._drawn_sguis("te_ce_readout")
        self.assertEqual(sguis, {"te_history_marker_tooltip", "te_window_colonial_empire_entry_unlock_sgui"})
        for sgui in sorted(sguis):
            body = self.sguis[sgui]
            for part in re.finditer(r"\b(?:effect|is_valid)\s*=\s*\{", body):
                printed |= self._printed(body[part.end():gui_test_helpers._close(body, part.end() - 1)])
        unlock = {"ce_unlock_colonies_tt", "ce_unlock_no_collapse_tt", "ce_unlock_not_secured_tt"}
        self.assertLessEqual(unlock, printed, "the walk reaches the unlock checklist")
        self.assertEqual(sorted(k for k in printed if k not in self.loc), [])
        keys = gui_test_helpers.loc_closure(printed, self.loc, own=False)
        reads = {k: gui_test_helpers.READ.findall(self.loc[k]) for k in keys}
        self.assertEqual({k: r for k, r in reads.items() if r}, {})
        self.assertEqual(gui_test_helpers.personal_text(keys - self.BANKING, self.loc), {})


if __name__ == "__main__":
    unittest.main()
