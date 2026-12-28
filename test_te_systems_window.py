"""The Timeline Extended window (gui/te_systems_window.gui): the mod's own
window. Its own strip of six tabs: Nation (always open), the Space Race, Grand
Monuments, the Colonial Empire, the Seabed (Global Commons) and Power Grids;
then the strips that mirror the vanilla panels' system tabs, the second with
the window's own Private Actors as its sixth.
Opened from a button under the sidebar
(docs/systems/system_panels_feasibility.md §3.1, §3.5, §3.6; style guide rule 9).
The strip, the selection templates and the tabs' mounts are generated from the
TABS registry in scripts/generators/gen_te_systems_window.py into
gui/te_systems_window_generated.gui; each tab's content is a body type in its
system's file (spec 2026-11-02-te-window-wide-mode § 9.3).

These tests hold the registration to the file, the launcher's and the window's
gates, the panel-stack clearing, the tab selection (evaluated per stored
value), the strip, each tab's composition, the generated file, and the loc and
icons the window uses. The helpers _evaluate, _strip_comments, _template and
_txt_block are imported by test_tax_code_probes.py.
"""
import glob
import os
import re
import sys
import tempfile
import unittest
from unittest import mock

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPO)
from scripts.generators import gen_te_systems_window as gen  # noqa: E402
from gui_test_helpers import _block_at, _close, _read, _strip_comments, _type_body  # noqa: E402,F401 (re-exported)
import gui_test_helpers as gh  # noqa: E402

GENERATED = os.path.join(REPO, "gui", "te_systems_window_generated.gui")
GUI = os.path.join(REPO, "gui", "te_systems_window.gui")
REGISTRATION = os.path.join(REPO, "gui", "scripted_widgets", "te_systems_window.txt")
TAB_SGUIS = os.path.join(REPO, "common", "scripted_guis", "te_system_tab_sguis.txt")
TRIGGERS = os.path.join(REPO, "common", "scripted_triggers")
JE_DIR = os.path.join(REPO, "common", "journal_entries")
WIDGETS = os.path.join(REPO, "gui", "journal_entry_widgets")
LOC_DIR = os.path.join(REPO, "localization", "english")
ICON_DOC = os.path.join(REPO, "docs", "systems", "te_systems_window_gui_icons.md")

# The rule each system tab's gates read (common/scripted_guis/te_system_tab_sguis.txt).
RULES = {"space_race": "sr_space_race_on = yes",
         "grand_monuments": "gm_system_enabled = yes",
         "colonial_empire": "has_game_rule = decolonization_enabled",
         "seabed": "te_global_commons_enabled = yes",
         "private_actors": "te_pa_on = yes"}
# The system tabs, from the generator's registry: (tab key, the rule its gates
# read, its slot on its strip). Nation (always open, no rule) is the first
# slot of the first strip, then these.
SLOTS = ["first", "second", "third", "fourth", "fifth"]
# The first strip's six (owner, 2026-11-05: Power Grids the sixth) and the
# second's (2026-11-28: Private Actors the sixth), on te_tab_buttons_six.
SLOTS_SIX = SLOTS + ["sixth"]
ALL_TABS = [(t.key, RULES[t.key], SLOTS_SIX[[u.key for u in gen.TABS if u.row == t.row].index(t.key)])
            for t in gen.TABS[1:] if t.key in RULES]


# The window's own tabs that open without their entry too (owner, 2026-11-03:
# the Colonial Empire tab's stance and colonial powers outlive the entry), and
# the gate of that state, as Banking's #805 readout.
READOUT_TABS = {"colonial_empire": "te_window_colonial_empire_readout_sgui"}


def _shown(sgui):
    return f"GetScriptedGui('{sgui}').IsShown( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"


def _valid(sgui):
    return f"GetScriptedGui('{sgui}').IsValid( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"


# The ten tabs mirrored from vanilla panels (spec § 5.1, § 6, § 9.6): (key,
# strip, tooltip key, locked key, open gate, unlock scripted GUI, body). The
# gates are the host tab's own; the tooltip is the host's where its text fits
# the window, and the window's own for Global Warming and the Strategic
# Reserve, whose host tooltips speak of another market. The grayed line is the
# window's where the host's tab name differs from the window's.
MIRRORED = [
    ("banking", 2, "te_budget_tab_banking_tt", "te_budget_tab_banking_locked_tt",
     f"Or( {_shown('te_budget_banking_tab_sgui')}, {_shown('te_budget_banking_readout_sgui')} )",
     "te_budget_banking_tab_unlock_sgui", "te_banking_tab_body"),
    ("tax_code", 2, "te_tax_tab_tt", "te_tax_tab_locked_tt", _shown("te_budget_tax_tab_sgui"),
     "te_budget_tax_tab_unlock_sgui", "te_tax_tab_body"),
    ("budget_breakdown", 2, "te_budget_chart_tab_tt", None, None, None, "te_budget_breakdown_tab_body"),
    ("strategic_reserve", 2, "te_window_tab_strategic_reserve_tt", "te_window_tab_strategic_reserve_locked_tt",
     _shown("te_market_strategic_reserve_tab_sgui"), "te_market_strategic_reserve_tab_unlock_sgui",
     "te_st_res_tab_body"),
    ("global_warming", 2, "te_window_tab_global_warming_tt", "te_window_tab_global_warming_locked_tt",
     _shown("te_market_global_warming_tab_sgui"), "te_market_global_warming_tab_unlock_sgui", "te_gw_tab_body"),
    ("demographics", 3, "te_pops_tab_demog_tt", "te_pops_tab_demog_locked_tt",
     f"And( {_shown('te_pops_demog_tab_sgui')}, {_valid('te_pops_demog_tab_unlock_sgui')} )",
     "te_pops_demog_tab_unlock_sgui", "te_demog_window_body"),
    ("cultural_hegemony", 3, "te_society_tab_ch_tt", "te_window_tab_cultural_hegemony_locked_tt",
     _shown("te_society_ch_tab_sgui"), "te_society_ch_tab_unlock_sgui", "te_ch_tab_body"),
    ("united_nations", 3, "te_diplomacy_tab_un_tt", "te_window_tab_united_nations_locked_tt",
     _shown("te_diplomacy_un_tab_sgui"), "te_diplomacy_un_tab_unlock_sgui", "te_un_tab_body"),
    ("nuclear_weapons", 3, "te_military_tab_nuclear_tt", "te_window_tab_nuclear_weapons_locked_tt",
     _shown("te_military_nuclear_tab_sgui"), "te_military_nuclear_tab_unlock_sgui", "te_nuclear_tab_body"),
    ("covert_warfare", 3, "te_military_tab_covert_tt", "te_window_tab_covert_warfare_locked_tt",
     _shown("te_military_covert_tab_sgui"), "te_military_covert_tab_unlock_sgui", "te_covert_tab_body"),
]
# spec § 5.1: three strips of five, the first of six since Power Grids
# (owner, 2026-11-05) and the second since Private Actors (2026-11-28)
STRIP_ORDER = {1: ["nation", "space_race", "grand_monuments", "colonial_empire", "seabed", "power_grids"],
               2: ["banking", "tax_code", "budget_breakdown", "strategic_reserve", "global_warming",
                   "private_actors"],
               3: ["demographics", "cultural_hegemony", "united_nations", "nuclear_weapons", "covert_warfare",
                   "national_politics"]}
SR = gen.SR_MILESTONES   # je_space_race.txt order (test_the_gates_read_the_rule_and_the_entries)
# The systems' full names (owner, 2026-09-30), and the width a tab's name gets:
# five slots share 540 less vanilla tab_buttons' 3 px margins and two 5 px
# dividers, 104.8 each, less tab_text_properties' 10 px margin each side (no
# icon): 84.8; six, on te_tab_buttons_six (the first and second strips), 67.3.
FULL_NAMES = {"nation": "Nation", "space_race": "Space Race", "colonial_empire": "Colonial Empire",
              "grand_monuments": "Grand Monuments", "seabed": "Seabed", "power_grids": "Power Grids",
              "private_actors": "Private Actors",
              # the mirrored tabs: the entries' names (owner, 2026-11-02), not
              # the Market tabs' Climate and Reserve
              "banking": "Banking", "tax_code": "Tax Code", "budget_breakdown": "Budget Breakdown",
              "strategic_reserve": "Strategic Reserve", "global_warming": "Global Warming",
              "demographics": "Demographics", "cultural_hegemony": "Cultural Hegemony",
              "united_nations": "United Nations", "nuclear_weapons": "Nuclear Weapons",
              "covert_warfare": "Covert Warfare", "national_politics": "National Politics"}
def _name_width(slots):
    return (540 - 2 * 3 - 2 * 5) / slots - 2 * 10


NAME_WIDTH = _name_width(5)
# tab_text_properties wraps a name (multiline = yes) and shrinks it from the
# tab font's 17 down to fontsize_min = 12 before it elides.
TAB_FONT, TAB_FONT_MIN = 17, 12
# The longest name vanilla puts on its own five-slot strip in this same 540
# window (diplomatic_overview.gui, plain tab_buttons, no size override).
VANILLA_FIVE_SLOT_NAME = "Nation Formation"
# Tab labels are budgeted at the medium rate, 8.6 units a character plus 10%,
# not the large row font's 10. Vanilla's tab text is the default EB Garamond 17
# (tab_text_properties; #title unselected, #variable bold selected), and the
# Covert branch measured "Mobilization" at 84.7 regular and 91.9 bold for 12
# characters, about 7.7 a character (the measured table is in PR #593).
TAB_UNITS_PER_CHAR = 8.6
OPEN = "GetVariableSystem.HasValue('com_open_window', 'te_systems_window')"
PLAYED = "GetMetaPlayer.GetPlayedOrObservedCountry.IsValid"
NOT_OBSERVER = "Not( GetMetaPlayer.IsObserver )"


def _named(text, name):
    """The widget carrying `name = "<name>"`, from its opening line."""
    m = re.search(rf'^(\t*)name = "{name}"$', text, re.M)
    assert m, f"no widget named {name}"
    depth = len(m.group(1)) - 1
    opener = list(re.finditer(rf"^\t{{{depth}}}\w+ = \{{$", text[:m.start()], re.M))[-1]
    return _block_at(text, opener.start())


def _top_level(text, name):
    """A top-level widget (a registered root) by its name."""
    for m in re.finditer(r"^(\w+) = \{$", text, re.M):
        block = _block_at(text, m.start())
        if re.search(rf'^\tname = "{name}"$', block, re.M):
            return block
    raise AssertionError(f"no top-level widget {name}")


def _own_state(widget, name):
    """A widget's own state `name`: its direct child, one tab in, not the
    state of a widget inside it."""
    found = [_block_at(widget, m.start()) for m in re.finditer(rf"^\tstate = \{{\n\t\tname = {name}$", widget, re.M)]
    assert len(found) == 1, f"{len(found)} states named {name} of the widget's own"
    return found[0]


def _txt_block(text, name):
    m = re.search(rf"^{name} = \{{", text, re.M)
    assert m, f"no {name}"
    return text[m.end():_close(text, m.end() - 1)]


def _template(text, name):
    m = re.search(rf'^template {name} \{{\n\tvisible = "\[(.*)\]"\n\}}', text, re.M)
    assert m, f"no template {name}"
    return m.group(1)


def _all_loc():
    keys = {}
    for path in glob.glob(os.path.join(LOC_DIR, "**", "*.yml"), recursive=True):
        # a trailing `# REVIEWED ...` comment is not the value (check_gui_lint.LOC_LINE)
        for m in re.finditer(r'^ ([\w.\-]+):\d* "(.*?)"\s*(?:#[^"\n]*)?$', _read(path), re.M):
            keys[m.group(1)] = m.group(2)
    return keys


def _gate(sgui):
    return f"GetScriptedGui('{sgui}').IsShown( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"


def _country_gate(sgui):
    """A public tab's gate, on the Country its mount supplies (National Info)."""
    return f"GetScriptedGui('{sgui}').IsShown( GuiScope.SetRoot( Country.MakeScope ).End )"


# --- a small evaluator for the selection templates ----------------------------------

_ATOM = re.compile(r"GetScriptedGui\('(\w+)'\)\.(IsShown|IsValid)\( GuiScope\.SetRoot\( GetPlayer\.MakeScope \)\.End \)"
                   r"|GetVariableSystem\.HasValue\('(\w+)', '(\w+)'\)")


def _evaluate(expr, shown, stored):
    """Evaluate an And/Or/Not expression of scripted-GUI gates and one stored
    GetVariableSystem value. `shown` is the set of gates that pass: a bare
    name for its IsShown, `<name>:valid` for its IsValid."""
    def atom(m):
        if m.group(1):
            name = m.group(1) if m.group(2) == "IsShown" else f"{m.group(1)}:valid"
            return "T" if name in shown else "F"
        assert m.group(3) == "te_systems_window_tab", m.group(0)
        return "T" if stored == m.group(4) else "F"
    s = _ATOM.sub(atom, expr)
    s = s.replace("And(", "_and(").replace("Or(", "_or(").replace("Not(", "_not(")
    assert re.fullmatch(r"[\s_andortTF(),]*", s), s   # nothing left but the logic
    return eval(s, {"_and": lambda a, b: a and b, "_or": lambda a, b: a or b,  # noqa: S307
                    "_not": lambda a: not a, "T": True, "F": False})


class RegistrationTest(unittest.TestCase):
    """§3.1: each line of the registration names an existing .gui and a
    top-level widget of that name in it."""

    def test_each_line_names_a_file_and_a_widget_in_it(self):
        lines = [ln for ln in _strip_comments(_read(REGISTRATION)).splitlines() if ln.strip()]
        found = []
        for line in lines:
            m = re.fullmatch(r"(gui/[\w/]+\.gui) = (\w+)", line.strip())
            self.assertTrue(m, line)
            path = os.path.join(REPO, m.group(1))
            self.assertTrue(os.path.isfile(path), m.group(1))
            _top_level(_read(path), m.group(2))
            found.append(m.group(2))
        # The full screen's root after the window's: a later root draws over an earlier one on its layer.
        self.assertEqual(found, ["te_systems_window_launcher", "te_systems_window", "te_systems_window_fullscreen",
                                 "te_popups", "te_jmap_repainter"])

    def test_each_root_has_a_visible_of_its_own(self):
        """A registered root with no visible of its own drew nothing in game:
        te_systems_window_fullscreen, always up with the gate on its frame,
        left the screen empty while the HUD templates that read the same gate
        hid the HUD (owner, 2026-12-02, #2292). Every root that draws, here and
        in the seven other workshop mods with scripted widgets, carries its own
        (gui_modding_guide.md gotcha #56)."""
        for line in _strip_comments(_read(REGISTRATION)).splitlines():
            if not line.strip():
                continue
            path, name = (s.strip() for s in line.split("="))
            root = _top_level(_read(os.path.join(REPO, path)), name)
            with self.subTest(root=name):
                self.assertRegex(root.split("\n\n")[0], r'(?m)^\tvisible = "\[.+\]"$')

    def test_the_files_carry_a_bom(self):
        for path in (REGISTRATION, GUI, GENERATED):
            with open(path, "rb") as f:
                self.assertEqual(f.read(3), b"\xef\xbb\xbf", path)


class LauncherTest(unittest.TestCase):
    """The button under Map List: for a played country, on the HUD. No rule
    gates it: the Nation tab is always open."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.root = _top_level(cls.gui, "te_systems_window_launcher")

    def test_the_root_is_gated_on_a_played_country(self):
        head = self.root.split("\n\n")[0]
        self.assertIn(f'visible = "[And( {PLAYED}, {NOT_OBSERVER} )]"', head)
        # the next small slot under Map List: 200 + 5 + 620
        self.assertIn("position = { 0 825 }", head)
        self.assertIn("size = { 42 40 }", head)

    def test_the_button_is_on_the_hud_with_no_rule_gate(self):
        hud = self.root.index("using = hud_visibility")
        button = _named(self.gui, "te_systems_window_launcher_button")
        self.assertLess(hud, self.root.index(button))
        self.assertNotIn("te_window_launcher_sgui", self.gui)
        self.assertNotIn("te_window_launcher_sgui", _read(TAB_SGUIS))

    def test_it_opens_and_closes_the_window(self):
        button = _named(self.gui, "te_systems_window_launcher_button")
        self.assertIn(f'visible = "[Not( {OPEN} )]"', button)
        self.assertIn(f'visible = "[{OPEN}]"', button)
        self.assertIn("onclick = \"[GetVariableSystem.Set('com_open_window', 'te_systems_window')]\"", button)
        self.assertIn("onclick = \"[GetVariableSystem.Clear('com_open_window')]\"", button)
        self.assertEqual(button.count("sidepanel_button_small = {"), 2)
        self.assertIn('tooltip = "te_systems_window_launcher_tt"', button)
        # fifteen tabs: the tooltip names none of them (plan C8)
        self.assertEqual(_all_loc()["te_systems_window_launcher_tt"],
                         "#b Timeline Extended#!\\nYour nation's lasting scores and modifiers, and a tab for each of "
                         "the mod's systems.")

    def test_it_has_vanillas_hover_label(self):
        """The sidebar's label: a strip and a label pair that slide out on the
        mouse entering the button's flowcontainer, on vanilla's state names."""
        button = _named(self.gui, "te_systems_window_launcher_button")
        for state in ("show_sidebar_labels", "hide_sidebar_labels"):
            self.assertIn(f"name = {state}", button)
        self.assertIn("onmousehierarchyenter = \"[PdxGuiInterruptThenTriggerAllAnimations("
                      "'hide_sidebar_labels','show_sidebar_labels')]\"", button)
        self.assertIn("onmousehierarchyleave = \"[PdxGuiInterruptThenTriggerAllAnimations("
                      "'show_sidebar_labels','hide_sidebar_labels')]\"", button)
        # the strip is a sibling of the hover container, as vanilla's is
        self.assertLess(button.index("name = show_sidebar_labels"),
                        button.index("te_systems_window_launcher_hover"))
        hover = _named(self.gui, "te_systems_window_launcher_hover")
        self.assertEqual(hover.count("sidebar_label_button_small = {"), 2)
        self.assertIn('text = "te_systems_window_launcher_label"', hover)
        # one label button per state, each doing what the button does
        self.assertRegex(hover, r"sidebar_label_button_small = \{\s*visible = \"\[Not\( " + re.escape(OPEN))
        self.assertIn("onclick = \"[GetVariableSystem.Set('com_open_window', 'te_systems_window')]\"", hover)
        self.assertIn("onclick = \"[GetVariableSystem.Clear('com_open_window')]\"", hover)

    def test_the_panel_stack_clearing_widgets(self):
        """§3.6: a vanilla panel or the ledger opening closes the window."""
        for condition in ("InformationPanelBar.IsAnyPanelOpen", "MapListPanelManager.IsVisible"):
            with self.subTest(condition=condition):
                self.assertRegex(self.root, r"widget = \{\s*state = \{\s*"
                                            rf'trigger_when = "\[{re.escape(condition)}\]"\s*'
                                            r"on_finish = \"\[GetVariableSystem\.Clear\('com_open_window'\)\]\"")
        # outside the HUD gate, so they work whenever the window can be open
        self.assertLess(self.root.index("MapListPanelManager.IsVisible"), self.root.index("using = hud_visibility"))


class WindowTest(unittest.TestCase):
    """The window: default_block_window where vanilla's panels sit, up only
    while open, closing vanilla's panels as it opens. Its strip and its tabs'
    column are the generated types (scripts/generators/gen_te_systems_window.py)."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.generated = _read(GENERATED)
        cls.root = _top_level(cls.gui, "te_systems_window")
        cls.panel = _type_body(cls.gui, "te_systems_window_panel")
        cls.strips = _type_body(cls.generated, "te_systems_window_strips_narrow")

    def test_the_root_is_up_only_while_open_for_a_played_country(self):
        head = self.root.split("\n\n")[0]
        self.assertIn(f'visible = "[And( And( {PLAYED}, {NOT_OBSERVER} ), {OPEN} )]"', head)

    def test_opening_it_closes_vanilla_panels_and_the_ledger(self):
        m = re.search(r"state = \{\s*name = _show\s*(.*?)\}", self.root, re.S)
        self.assertTrue(m)
        self.assertIn('on_start = "[InformationPanelBar.ClosePanel]"', m.group(1))
        self.assertIn('on_start = "[MapListPanelManager.CloseCurrentPanel]"', m.group(1))

    def test_it_sits_where_vanilla_panels_do(self):
        self.assertIn("margin_top = 85", self.root)
        self.assertIn("te_systems_window_panel = {}", self.root)
        self.assertIn("type te_systems_window_panel = default_block_window {", self.gui)

    def test_the_header_title_close_and_back_button(self):
        self.assertRegex(self.panel, r'blockoverride "window_header_name" \{\s*text = "te_systems_window_title"')
        # The back button stays (its socket is in the header art) and closes
        # the window. OpenPreviousPanel reopened nothing in game, since the
        # window's own ClosePanel leaves no history (play-test 2026-09-30).
        self.assertNotIn('"entire_back_button"', self.panel)
        self.assertRegex(self.panel, r'blockoverride "header_back_button" \{\s*'
                                     r"onclick = \"\[GetVariableSystem\.Clear\('com_open_window'\)\]\"\s*"
                                     r'input_action = "back"\s*\}')
        self.assertNotIn("[InformationPanelBar.OpenPreviousPanel]", self.panel)

    def test_a_greyed_tabs_tooltip_has_three_branches(self):
        # Running: the open tooltip. Greyed with every unlock condition met
        # (an entry that has run its course): te_system_tab_met_tt, the line
        # every system tab shares (WIN-5), since IsValidTooltip then renders
        # nothing (play-test 2026-09-30).
        # Otherwise: the locked line and the checklist.
        for sys_ in ("space_race", "colonial_empire", "grand_monuments", "seabed"):
            with self.subTest(tab=sys_):
                m = re.search(r"tooltip = \"(\[SelectLocalization\( GetScriptedGui\('te_window_%s_tab_sgui'\)[^\"]*)\"" % sys_,
                              self.strips)
                self.assertIsNotNone(m)
                tt = m.group(1)
                self.assertIn("'te_window_tab_%s_tt'" % sys_, tt)
                self.assertIn("GetScriptedGui('te_window_%s_tab_unlock_sgui').IsValid(" % sys_, tt)
                # the Seabed tab has no journal entry, so its own "met" line
                met = "'te_window_tab_seabed_met_tt'" if sys_ == "seabed" else "'te_system_tab_met_tt'"
                self.assertIn(met, tt)
                self.assertIn("Localize( 'te_window_tab_%s_locked_tt' )" % sys_, tt)
                self.assertIn("GetScriptedGui('te_window_%s_tab_unlock_sgui').IsValidTooltip(" % sys_, tt)
                self.assertLess(tt.index(".IsValid("), tt.index(met))
        self.assertIn("te_system_tab_met_tt", _all_loc())
        for gone in ("te_window_tab_met_tt", "te_market_tab_met_tt"):
            self.assertNotIn(gone, _all_loc())
        self.assertRegex(self.panel, r'blockoverride "header_close_button" \{\s*'
                                     r"onclick = \"\[GetVariableSystem\.Clear\('com_open_window'\)\]\"\s*\}")
        self.assertEqual(_all_loc()["te_systems_window_title"], "Timeline Extended")

    def test_the_panel_instances_the_generated_pieces(self):
        """The strips, the templates and the tabs' mounts come from the
        registry; this file keeps the frame, the launcher and the root."""
        self.assertRegex(self.panel, re.compile(r'blockoverride "fixed_top" \{\s*vbox = \{[^{}]*te_systems_window_toggle = \{'
                                                r'.*?te_systems_window_strips_narrow = \{\}\s*\}\s*\}', re.S))
        self.assertRegex(self.panel, r'blockoverride "scrollarea_content" \{\s*te_systems_window_tabs_narrow = \{\}\s*\}')
        code = _strip_comments(self.gui)
        self.assertIsNone(re.search(r"^template ", code, re.M))
        for gone in ("tab_buttons", "GetPlayerJournalEntry", "te_systems_window_tab'"):
            self.assertNotIn(gone, code)

    def test_the_content_column_is_panel_wide(self):
        head = _type_body(self.generated, "te_systems_window_tabs_narrow").split("\n\n")[0]
        self.assertIn('name = "te_systems_window_content"', head)
        self.assertIn("using = default_list_position", head)
        self.assertIn("minimumsize = { 540 -1 }", head)

    def test_one_visible_per_widget(self):
        for path in (GUI, GENERATED):
            stack = [0]
            for line in _strip_comments(_read(path)).splitlines():
                s = line.strip()
                if s.startswith("visible =") or s.startswith("using = te_systems_window_") and "selected" in s:
                    stack[-1] += 1
                    self.assertLessEqual(stack[-1], 1, f"{path}: two visibles near {s[:70]}")
                stack.extend([0] * line.count("{"))
                for _ in range(line.count("}")):
                    if len(stack) > 1:
                        stack.pop()


def _atoms(expr):
    """The gates an expression reads, named as _evaluate looks them up."""
    if expr is None:
        return set()
    return {m.group(1) if m.group(2) == "IsShown" else f"{m.group(1)}:valid"
            for m in _ATOM.finditer(expr) if m.group(1)}


def _stored_reads(expr):
    return {m.group(4) for m in _ATOM.finditer(expr) if m.group(3)}


def _call_args(expr, start):
    """The arguments of the And/Or/Not call whose name starts at `start`."""
    i = expr.index("(", start) + 1
    depth, args, begin = 1, [], i
    while depth:
        ch = expr[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if depth == 0 or (ch == "," and depth == 1):
            args.append(expr[begin:i].strip())
            begin = i + 1
        i += 1
    return args


def _tab(key):
    return next(t for t in gen.TABS if t.key == key)


class SelectionTest(unittest.TestCase):
    """The tab shown: the last one chosen while it is open, otherwise Nation,
    which always is. Enumerated per stored value: each template reads only its
    own tab's gates, the stored tab's and the tax probes'
    (test_templates_read_only_their_gates), so the stored tab in each of its
    states, every other tab in one shared state, and the probe gate on and off
    cover every case, at any number of tabs."""

    # (open, on the strip): a tab opens only while its rule is on
    STATES = [(False, False), (False, True), (True, True)]

    @classmethod
    def setUpClass(cls):
        gui = _read(GENERATED)
        cls.tabs = [t.key for t in gen.TABS]
        cls.sel = {t: _template(gui, f"te_systems_window_{t}_selected") for t in cls.tabs}
        cls.unsel = {t: _template(gui, f"te_systems_window_{t}_unselected") for t in cls.tabs}
        cls.probe = _template(gui, "te_systems_window_tax_probes_selected")
        cls.gui = gui

    def _cases(self):
        systems = self.tabs[1:]
        for stored in [None, "nation", "tax_probes", "unknown"] + systems:
            for own in (self.STATES if stored in systems else [None]):
                for rest in self.STATES:
                    for probe in (False, True):
                        states = {k: own if k == stored else rest for k in systems}
                        shown = {"te_tp_tab_sgui"} if probe else set()
                        for k, (opened, on_strip) in states.items():
                            if opened:
                                shown |= _atoms(_tab(k).open_)
                            if on_strip:
                                shown |= _atoms(_tab(k).strip)
                        # each state is the one enumerated, compound gates too
                        for k, (opened, on_strip) in states.items():
                            for gate, want in ((_tab(k).open_, opened), (_tab(k).strip, on_strip)):
                                if gate is not None:
                                    self.assertEqual(_evaluate(gate, shown, stored), want, (k, gate))
                        yield states, stored, shown, probe

    def _expected(self, stored, shown, probe):
        if stored == "tax_probes" and probe:
            return "tax_probes"
        if stored in self.tabs[1:] and (_tab(stored).open_ is None or _evaluate(_tab(stored).open_, shown, stored)):
            return stored
        return "nation"

    def test_exactly_the_right_tab_is_shown(self):
        cases = 0
        for states, stored, shown, probe in self._cases():
            cases += 1
            expected = self._expected(stored, shown, probe)
            for t in self.tabs:
                with self.subTest(states=states, stored=stored, probe=probe, tab=t):
                    self.assertEqual(_evaluate(self.sel[t], shown, stored), t == expected)
            self.assertEqual(_evaluate(self.probe, shown, stored), expected == "tax_probes")
        self.assertEqual(cases, 2 * (4 * 3 + 9 * (len(self.tabs) - 1)))

    def test_a_tab_on_the_strip_shows_one_half(self):
        for states, stored, shown, probe in self._cases():
            for t in self.tabs:
                with self.subTest(states=states, stored=stored, probe=probe, tab=t):
                    selected = _evaluate(self.sel[t], shown, stored)
                    unselected = _evaluate(self.unsel[t], shown, stored)
                    self.assertFalse(selected and unselected)
                    # Nation is always on the strip
                    strip = _tab(t).strip
                    on_strip = strip is None or _evaluate(strip, shown, stored)
                    self.assertEqual(selected or unselected, on_strip)

    def test_templates_read_only_their_gates(self):
        """What makes the per-stored-value enumeration enough: a system tab's
        templates read its own gates, its own stored value and the tax probes'
        only; Nation's reads each other tab's open gate only under that tab's
        stored value."""
        probe = {"te_tp_tab_sgui"}
        for t in gen.TABS[1:]:
            with self.subTest(tab=t.key):
                expr = self.sel[t.key] + self.unsel[t.key]
                self.assertLessEqual(_atoms(expr), _atoms(t.open_) | _atoms(t.strip) | probe)
                # each gate as written, so a dropped term of a compound gate shows
                if t.open_ is not None:
                    self.assertIn(t.open_, self.sel[t.key])
                if t.strip is not None:
                    self.assertIn(t.strip, self.unsel[t.key])
                self.assertLessEqual(_stored_reads(expr), {t.key, "tax_probes"})
        for half in (self.sel["nation"], self.unsel["nation"]):
            guarded = set()
            for m in re.finditer(r"And\( GetVariableSystem\.HasValue\('te_systems_window_tab', '(\w+)'\), ", half):
                if m.group(1) == "tax_probes":
                    continue
                args = _call_args(half, m.start())
                self.assertEqual(len(args), 2)
                self.assertEqual(args[1], _tab(m.group(1)).open_, m.group(1))
                guarded |= _atoms(args[1])
            self.assertEqual(_atoms(half) - probe, guarded)
            self.assertEqual(_stored_reads(half), {t.key for t in gen.TABS[1:]} | {"tax_probes"})

    def test_nothing_is_left_for_an_empty_window(self):
        for text in (_read(GUI), self.gui):
            self.assertNotIn("te_systems_window_none_open", text)
        self.assertNotIn("te_systems_window_none", _all_loc())


class StripTest(unittest.TestCase):
    """The strip: each tab greyed until its entry runs, its tooltip the unlock
    checklist while greyed, and choosing it stores the choice."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.strips = _type_body(_read(GENERATED), "te_systems_window_strips_narrow")
        cls.sguis = _read(TAB_SGUIS)

    def _strip(self, row=1):
        """A strip of the registry: the strips type's row-th tab_buttons (or
        te_tab_buttons_six, for a strip of six)."""
        at = [m.start() for m in re.finditer(r"\b(?:te_tab_buttons_six|tab_buttons) = \{", self.strips)]
        return _block_at(self.strips, at[row - 1])

    def _override(self, name, within):
        m = re.search(rf'blockoverride "{name}" \{{', within)
        self.assertTrue(m, name)
        return within[m.end():_close(within, m.end() - 1)]

    def test_each_tab_is_greyed_until_open_and_stores_the_choice(self):
        for tab, _, slot in ALL_TABS:
            with self.subTest(tab=tab):
                within = self._strip(_tab(tab).row)
                click = self._override(f"{slot}_button_click", within)
                gate = _gate(f"te_window_{tab}_tab_sgui")
                if tab in READOUT_TABS:
                    # open with the entry, or without it on the readout
                    gate = f"Or( {gate}, {_gate(READOUT_TABS[tab])} )"
                self.assertIn(f'enabled = "[{gate}]"', click)
                self.assertIn(f"onclick = \"[GetVariableSystem.Set('te_systems_window_tab', '{tab}')]\"", click)
                self.assertIn(f"using = te_systems_window_{tab}_selected",
                              self._override(f"{slot}_button_visibility", within))
                self.assertIn(f"using = te_systems_window_{tab}_unselected",
                              self._override(f"{slot}_button_visibility_checked", within))
                tooltip = self._override(f"{slot}_button_tooltip", within)
                self.assertIn(f"'te_window_tab_{tab}_tt'", tooltip)
                self.assertIn(f"Localize( 'te_window_tab_{tab}_locked_tt' )", tooltip)
                self.assertIn(f"GetScriptedGui('te_window_{tab}_tab_unlock_sgui').IsValidTooltip(", tooltip)
                for half in (f"{slot}_button", f"{slot}_button_selected"):
                    self.assertIn(f'text = "te_window_tab_{tab}"', self._override(half, within))

    def test_nation_is_first_and_always_open(self):
        first = self._strip()
        self.assertRegex(first, r'^te_tab_buttons_six = \{\s*### nation\s*blockoverride "first_button" \{\s*text = "te_window_tab_nation"')
        click = self._override("first_button_click", first)
        self.assertNotIn("enabled =", click)
        self.assertIn("onclick = \"[GetVariableSystem.Set('te_systems_window_tab', 'nation')]\"", click)
        self.assertIn('tooltip = "te_window_tab_nation_tt"', self._override("first_button_tooltip", first))
        self.assertIn("using = te_systems_window_nation_selected", self._override("first_button_visibility", first))
        self.assertIn("using = te_systems_window_nation_unselected",
                      self._override("first_button_visibility_checked", first))

    def test_three_strips(self):
        """Spec § 5.1 (owner, 2026-11-02): the window's own, then the Budget
        and Market panels' five, then the Population, Society, Diplomacy and
        Military panels' five, each with no gate of its own (Nation always
        shows). The window's own strip holds six since Power Grids (owner,
        2026-11-05), and the second since Private Actors (2026-11-28), on
        te_tab_buttons_six, vanilla's strip with a sixth slot as the Budget,
        Diplomacy and Market panels use; the third too since National
        Politics, the Politics panel's tab, joined it (owner, 2026-12-10).
        Only the developer tax-probes tab
        keeps a strip of its own, after them."""
        self.assertEqual({row: [t.key for t in gen.TABS if t.row == row] for row in (1, 2, 3)}, STRIP_ORDER)
        self.assertEqual(len(gen.TABS), 18)
        for row, keys in STRIP_ORDER.items():
            with self.subTest(strip=row):
                strip = self._strip(row)
                six = len(keys) == 6
                self.assertTrue(strip.startswith("te_tab_buttons_six = {" if six else "tab_buttons = {"))
                self.assertNotIn("visible =", strip.split("blockoverride")[0])
                at = [strip.index(f'text = "{_tab(k).label}"') for k in keys]
                self.assertEqual(at, sorted(at))
                for slot in (SLOTS_SIX if six else SLOTS):
                    self.assertIn(f'blockoverride "{slot}_button"', strip)
                if not six:
                    self.assertNotIn("sixth_button", strip)
        self.assertEqual(len(re.findall(r"\btab_buttons = \{", _strip_comments(self.strips))), 1)
        self.assertEqual(len(re.findall(r"\bte_tab_buttons_six = \{", _strip_comments(self.strips))), 3)
        last = self._strip(3)
        rest = self.strips[self.strips.index(last) + len(last):]
        self.assertNotIn("te_window_tab_", rest)
        self.assertIn("te_tp_tab_sgui", rest)
        self.assertNotIn("tab_buttons", _strip_comments(self.gui))
        self.assertNotIn("second_strip", self.gui)

    def test_each_mirrored_tab_takes_its_hosts_gates_and_text(self):
        for key, row, tooltip, locked, open_, unlock, body in MIRRORED:
            with self.subTest(tab=key):
                t = _tab(key)
                self.assertEqual((t.row, t.body, t.label), (row, body, f"te_window_tab_{key}"))
                slot = SLOTS_SIX[STRIP_ORDER[row].index(key)]
                within = self._strip(row)
                click = self._override(f"{slot}_button_click", within)
                self.assertIn(f"onclick = \"[GetVariableSystem.Set('te_systems_window_tab', '{key}')]\"", click)
                tt = self._override(f"{slot}_button_tooltip", within)
                for half in (f"{slot}_button", f"{slot}_button_selected"):
                    self.assertIn(f'text = "te_window_tab_{key}"', self._override(half, within))
                if open_ is None:
                    # always open: no gate, no checklist
                    self.assertNotIn("enabled", click)
                    self.assertEqual(tt.strip(), f'tooltip = "{tooltip}"')
                    self.assertIsNone(t.strip)
                    continue
                self.assertIn(f'enabled = "[{open_}]"', click)
                self.assertEqual(t.strip, _shown(unlock))
                if key == "banking":
                    # the Budget tab's two-branch form: no checklist, the
                    # readout's line for a country with no entry (#805)
                    self.assertEqual(tt.strip(), (
                        f"tooltip = \"[SelectLocalization( {_shown('te_budget_banking_tab_sgui')}, '{tooltip}', "
                        f"SelectLocalization( {_shown('te_budget_banking_readout_sgui')}, "
                        f"'te_budget_tab_banking_readout_tt', '{locked}' ) )]\""))
                    continue
                self.assertEqual(tt.strip(), (
                    f"tooltip = \"[SelectLocalization( {open_}, '{tooltip}', SelectLocalization( {_valid(unlock)}, "
                    f"'te_system_tab_met_tt', Concatenate( Localize( '{locked}' ), "
                    f"GetScriptedGui('{unlock}').IsValidTooltip( GuiScope.SetRoot( GetPlayer.MakeScope ).End ) ) ) )]\""))

    def test_the_new_grayed_lines_name_the_window_tab(self):
        """Rule 9's one shape (WIN-1), where the host's tab name differs."""
        loc = _all_loc()
        for key, _, _, locked, _, _, _ in MIRRORED:
            if locked and locked.startswith("te_window_tab_"):
                with self.subTest(tab=key):
                    self.assertEqual(loc[locked], f"#b $te_window_tab_{key}$#!\\nNot open yet. It opens once:\\n")

    def test_colonial_empire_opens_with_the_research(self):
        """The entry's gate or, once the country has researched Decolonization,
        the readout's opens the Colonial Empire tab (owner, 2026-11-03); its
        tooltip has a line for each, then the research checklist."""
        ce = _tab("colonial_empire")
        tab, readout, unlock = ("te_window_colonial_empire_tab_sgui", "te_window_colonial_empire_readout_sgui",
                                "te_window_colonial_empire_tab_unlock_sgui")
        for shown, want in (({tab, unlock}, True), ({readout, unlock}, True), ({unlock}, False), (set(), False)):
            with self.subTest(shown=sorted(shown)):
                self.assertEqual(_evaluate(ce.open_, shown, "colonial_empire"), want)
        self.assertIn("NOT = { has_journal_entry = je_colonial_empire }", _txt_block(self.sguis, readout))
        self.assertEqual(ce.tooltip_expr, (
            f"SelectLocalization( {_shown(tab)}, 'te_window_tab_colonial_empire_tt', "
            f"SelectLocalization( {_shown(readout)}, 'te_window_tab_colonial_empire_readout_tt', "
            f"SelectLocalization( {_valid(unlock)}, 'te_system_tab_met_tt', "
            f"Concatenate( Localize( 'te_window_tab_colonial_empire_locked_tt' ), "
            f"GetScriptedGui('{unlock}').IsValidTooltip( GuiScope.SetRoot( GetPlayer.MakeScope ).End ) ) ) ) )"))

    def test_banking_opens_on_either_branch_and_never_off_the_strip(self):
        """The entry's gate or the #805 readout's opens Banking. The readout
        needs the full banking rule, which puts the tab on the strip, so an
        open Banking is never off the strip."""
        banking = _tab("banking")
        tab, readout, unlock = "te_budget_banking_tab_sgui", "te_budget_banking_readout_sgui", "te_budget_banking_tab_unlock_sgui"
        for shown, want in (({tab, unlock}, True), ({readout, unlock}, True), ({unlock}, False), (set(), False)):
            with self.subTest(shown=sorted(shown)):
                self.assertEqual(_evaluate(banking.open_, shown, "banking"), want)
        self.assertIn("te_mon_full_system = yes", _txt_block(self.sguis, readout))
        self.assertIn("is_shown = { te_banking_system_on = yes }", _txt_block(self.sguis, unlock))
        full = _txt_block(_read(os.path.join(TRIGGERS, "te_monetary_triggers.txt")), "te_mon_full_system")
        on = _txt_block(_read(os.path.join(TRIGGERS, "banking_policy_triggers.txt")), "te_banking_system_on")
        self.assertIn("has_game_rule = banking_system_enabled", full)
        self.assertIn("has_game_rule = banking_system_enabled", on)

    def test_the_strategic_reserve_never_opens_off_the_strip(self):
        """The one mirrored tab whose open gate doesn't follow from its strip
        gate by their triggers: open is holding the entry, on the strip is
        Logistics and not being a revolution's rebels. It follows from the
        entry instead (#1338). The entry starts only while the journal shows
        it greyed, which is the strip gate word for word; a technology isn't
        unlearned; and the rebels of a revolution, who start none, get no
        running one either: a hub that falls to them stays the nation's
        (st_res_hub_stays_within_nation), and the entry with its holder.
        Three engine facts under that are named here, not shown: an entry
        auto-activates only while is_shown_when_inactive holds as well as
        possible (scripting_best_practices.md, "JE Auto-Activation Requires
        BOTH"), a technology isn't unlearned, and a revolution's rebels take
        over no running entry. test_strategic_reserve_lifecycle.py holds the
        script's side."""
        reserve = _tab("strategic_reserve")
        tab, unlock = "te_market_strategic_reserve_tab_sgui", "te_market_strategic_reserve_tab_unlock_sgui"
        self.assertEqual((reserve.open_, reserve.strip, reserve.unlock), (_shown(tab), _shown(unlock), unlock))
        self.assertIn("is_shown = { has_journal_entry = je_strategic_reserve }", _txt_block(self.sguis, tab))
        strip = re.search(r"is_shown = \{ (.*) \}", _txt_block(self.sguis, unlock)).group(1)
        self.assertEqual(strip, "has_technology_researched = logistics is_revolutionary = no")
        je = _txt_block(_strip_comments(_read(os.path.join(JE_DIR, "je_strategic_reserve.txt"))).replace("\n\t", "\n"),
                        "je_strategic_reserve")
        self.assertEqual(" ".join(_txt_block(je, "is_shown_when_inactive").split()), strip)
        kept = _txt_block(_read(os.path.join(REPO, "common", "on_actions", "st_res_on_actions.txt")),
                          "st_res_on_state_owner_change")
        self.assertRegex(kept, r"limit = \{\s*NOT = \{ st_res_hub_stays_within_nation = yes \}\s*\}\s*"
                               r"remove_building = building_strategic_reserve_hub")

    def test_demographics_opens_with_its_first_census(self):
        """As the Population panel's tab: its gate and its checklist passing."""
        demog = _tab("demographics")
        for shown, want in (({"te_pops_demog_tab_sgui", "te_pops_demog_tab_unlock_sgui:valid"}, True),
                            ({"te_pops_demog_tab_sgui"}, False), ({"te_pops_demog_tab_unlock_sgui:valid"}, False)):
            with self.subTest(shown=sorted(shown)):
                self.assertEqual(_evaluate(demog.open_, shown, "demographics"), want)

    def test_the_gates_read_the_rule_and_the_entries(self):
        for tab, rule, _ in ALL_TABS:
            with self.subTest(tab=tab):
                gate = _txt_block(self.sguis, f"te_window_{tab}_tab_sgui")
                self.assertIn(rule, gate)
                unlock = _txt_block(self.sguis, f"te_window_{tab}_tab_unlock_sgui")
                self.assertIn(f"is_shown = {{ {rule} }}", unlock)
                for body in (gate, unlock):
                    self.assertIn("is_valid", body)
                    self.assertNotIn("scope:", body)    # scope-free (gotcha #22)
        # The Space Race tab stays open once the country is in the race: it has
        # run a milestone, or holds one of the nine entries (owner, 2026-10-25).
        sr = _txt_block(self.sguis, "te_window_space_race_tab_sgui")
        self.assertIn("sr_in_space_race = yes", sr)
        sr_triggers = _read(os.path.join(TRIGGERS, "space_race_triggers.txt"))
        self.assertEqual(re.findall(r"has_journal_entry = je_space_race_(\w+)",
                                    _txt_block(sr_triggers, "sr_holds_space_race_entry")), SR)
        in_race = _txt_block(sr_triggers, "sr_in_space_race")
        for cond in ("sr_space_race_participant = yes", "sr_holds_space_race_entry = yes"):
            self.assertIn(cond, in_race)
        idle = _txt_block(self.sguis, "te_window_space_race_idle_sgui")
        for cond in ("sr_space_race_on = yes", "sr_in_space_race = yes", "NOT = { sr_holds_space_race_entry = yes }"):
            self.assertIn(cond, idle)
        self.assertNotIn("scope:", idle)
        self.assertIn("has_journal_entry = je_colonial_empire", _txt_block(self.sguis, "te_window_colonial_empire_tab_sgui"))
        self.assertIn("has_journal_entry = je_grand_monuments", _txt_block(self.sguis, "te_window_grand_monuments_tab_sgui"))
        # no journal entry: open once the country has taken part in a sharing
        self.assertIn("has_variable = te_seabed_shared", _txt_block(self.sguis, "te_window_seabed_tab_sgui"))
        for m in SR:
            gate = _txt_block(self.sguis, f"te_window_space_race_{m}_sgui")
            self.assertIn("sr_space_race_on = yes", gate)
            self.assertIn(f"has_journal_entry = je_space_race_{m}\n", gate)

    def test_the_checklists_are_the_entries_own_tests(self):
        # The Colonial Empire tab opens with the research alone (its stance
        # and colonial powers outlive the entry, owner 2026-11-03); the
        # entry's own test is the readout note's checklist.
        unlocks = {"space_race": "sr_entry_unlocked", "colonial_empire": "ce_tab_unlocked",
                   "grand_monuments": "gm_entry_unlocked", "seabed": "te_seabed_tab_unlocked"}
        for tab, trigger in unlocks.items():
            self.assertIn(f"is_valid = {{ {trigger} = yes }}", _txt_block(self.sguis, f"te_window_{tab}_tab_unlock_sgui"))
        self.assertIn("is_valid = { ce_entry_unlocked = yes }",
                      _txt_block(self.sguis, "te_window_colonial_empire_entry_unlock_sgui"))
        # Suborbital Flight's `possible`, less its completion guard.
        sr = _txt_block(_read(os.path.join(TRIGGERS, "space_race_triggers.txt")), "sr_entry_unlocked")
        possible = _txt_block(_read(os.path.join(JE_DIR, "je_space_race.txt")).replace("\n\t", "\n"), "je_space_race_suborbital")
        possible = _txt_block(possible, "possible")
        for cond in ("has_technology_researched = rocketry", "modifier:country_sr_earth_orbit_program_bool = yes",
                     "sr_may_race = yes"):
            self.assertIn(cond, possible)
            self.assertIn(cond, sr)
        # The colonial entry's technology and its `possible`.
        ce = _txt_block(_read(os.path.join(TRIGGERS, "colonial_empire_triggers.txt")), "ce_entry_unlocked")
        entry = _read(os.path.join(JE_DIR, "je_colonial_empire.txt"))
        self.assertIn("has_technology_researched = decolonization", entry)
        self.assertIn("has_technology_researched = decolonization", ce)
        for cond in ("is_overseas_colonial_state = yes", "country_has_qualifying_colonial_subject = yes",
                     "NOT = { has_variable = colonial_empire_completed }",
                     "NOT = { has_variable = colonial_empire_collapsed_recently }"):
            self.assertIn(cond, entry)
            self.assertIn(cond, ce)
        gm = _txt_block(_read(os.path.join(TRIGGERS, "monument_triggers.txt")), "gm_entry_unlocked")
        self.assertIn("any_scope_state = { has_building = building_grand_monument }", gm)
        self.assertIn("any_scope_state = { has_building = building_grand_monument }",
                      _read(os.path.join(JE_DIR, "je_grand_monuments.txt")))

def _journal_types(entry_key, je_file, widget_file, skip=()):
    """The types the entry's journal roots wrap, in the order it attaches them
    (the bars-on-top marker is not content), each inside its root's
    te_je_country (the entry's Country, test_te_system_tab_bodies.py)."""
    entry = _txt_block(_read(os.path.join(JE_DIR, je_file)), entry_key)
    widgets = _read(os.path.join(WIDGETS, widget_file))
    types = []
    for name in re.findall(r'name = "(\w+)"\s*container', entry):
        if name == "widget_te_je_bars_on_top_marker" or name in skip:
            continue
        types += re.findall(r"^\t\t(te_\w+) = \{\}", _top_level(widgets, name), re.M)
    return types


def _override(text, name):
    """A blockoverride's contents, or None when the text has none."""
    m = re.search(rf'blockoverride "{name}" \{{', text)
    return None if m is None else text[m.end():_close(text, m.end() - 1)]


class TabContentTest(unittest.TestCase):
    """Style guide rule 9 and feasibility §5.1: each tab shows its entries' own
    composers under GetPlayerJournalEntry, in the journal's order, gated on a
    parent, in a fixed 520 column, and ends with Open Journal Entry. That shape
    is te_system_tab_frame's (test_te_system_tab_bodies.py); here, what each
    tab fills it with, and that its mount holds its body."""

    @classmethod
    def setUpClass(cls):
        cls.generated = _read(GENERATED)
        cls.sr = _read(os.path.join(WIDGETS, "space_race_widget.gui"))

    def _tab(self, key):
        """The tab's mount, shown with its template, holding its registry body."""
        block = _named(self.generated, f"te_systems_window_{key}_tab")
        self.assertIn(f"using = te_systems_window_{key}_selected", block.split("\n\n")[0])
        self.assertEqual(re.findall(r"^\t+(\w+) = \{\}$", block, re.M), [_tab(key).body])
        return _tab(key).body

    def _check_frame(self, frame, header, gate, entry, types, link_tooltip, gate_on_root=False):
        root = frame.split("blockoverride")[0]
        if gate_on_root:
            # the whole frame, its header too, shows only with the entry
            self.assertIn(f'visible = "[{_gate(gate)}]"', root)
            self.assertIsNone(_override(frame, "tab_gate"))
        else:
            # the header outside the gate; the gate on a parent of the datacontext
            self.assertNotIn("visible", root)
            self.assertEqual(_override(frame, "tab_gate").strip(), f'visible = "[{_gate(gate)}]"')
        self.assertRegex(_override(frame, "tab_header"), re.compile(rf'default_header = \{{.*?text = "{header}"', re.S))
        self.assertEqual(_override(frame, "tab_entry").strip(), f"datacontext = \"[GetPlayerJournalEntry('{entry}')]\"")
        # the journal roots' types, in order; a Space Race milestone's live
        # sections drop the debris row, which Orbit shows (SPC-8:
        # `blockoverride "sr_debris" {}`)
        self.assertEqual(re.findall(r'^\t+(te_\w+) = \{(?:\}|\n\t+blockoverride "sr_debris" \{\}\n\t+\})$',
                                    _override(frame, "tab_content"), re.M), types)
        # the frame's link, with the tab's tooltip
        self.assertIsNone(_override(frame, "tab_open_journal"))
        self.assertEqual(_override(frame, "tab_open_journal_tooltip").strip(), f'tooltip = "{link_tooltip}"')
        # nothing the journal hides behind the bars-on-top marker comes back
        self.assertNotIn("te_je_goal_bar", frame)

    def _check_sr_frame(self, frame, m, types):
        """A Space Race entry's frame (public: National Info, spec
        2026-11-02-charts-help-national-info § 6.4). It sets no Country of its
        own (the mount's), shows whole while that Country holds the entry, and
        draws the overview for any country; the live sections and Open Journal
        Entry read the entry, so they sit under te_own_country_only, the
        entry's datacontext on a child of the guard (gotcha #29), with the
        frame's spacing, so the player's column is as before."""
        key = f"je_space_race_{m}"
        head = frame[:frame.index('blockoverride "tab_header"')]
        self.assertIn('blockoverride "tab_country" {}', head)
        self.assertIn(f'visible = "[{_country_gate(f"te_window_space_race_{m}_sgui")}]"', head)
        for name in ("tab_gate", "tab_entry", "tab_before_gate", "tab_open_journal_tooltip"):
            self.assertIsNone(_override(frame, name), name)
        self.assertEqual(_override(frame, "tab_open_journal").strip(), "")
        self.assertRegex(_override(frame, "tab_header"), re.compile(rf'default_header = \{{.*?text = "{key}"', re.S))
        content = _override(frame, "tab_content")
        guard = content.index("using = te_own_country_only")
        shown = re.findall(r"^\t+(te_\w+) = \{\}$", content[:guard], re.M)
        start = content.rindex("flowcontainer = {", 0, guard)
        own = content[start:_close(content, content.index("{", start)) + 1]  # the guard's wrapper, no further
        self.assertEqual(content[start + len(own):].strip(), "", "the guard's wrapper ends the tab's content")
        self.assertRegex(own, rf'^flowcontainer = \{{\s*using = te_own_country_only\s*minimumsize = \{{ 520 -1 \}}\s*'
                              rf'direction = vertical\s*ignoreinvisible = yes\s*flowcontainer = \{{\s*'
                              rf'datacontext = "\[GetPlayerJournalEntry\(\'{key}\'\)\]"\s*parentanchor = hcenter\s*'
                              rf'direction = vertical\s*ignoreinvisible = yes\s*spacing = 10\s')
        live = re.findall(r'^\t+(te_\w+) = \{\n\t+blockoverride "sr_debris" \{\}\n\t+\}$', own, re.M)
        # The overview first, for any country (and solar colonization's
        # colonies list for another country); the live sections the player's.
        self.assertEqual(shown[:1] + live, types)
        self.assertEqual(shown[1:], ["te_sr_sec_colonies_brief"] if m == "solar_colonization" else [])
        self.assertNotIn("JournalEntry", content[:guard])
        # a fixed slot, unanchored, the button centered in it (gotcha #52, #2040)
        self.assertRegex(own, r'widget = \{\s*visible = "\[JournalEntry\.IsActive\]"\s*size = \{ 520 32 \}\s*button = \{')
        button = own[own.index("button = {"):]
        for line in ("parentanchor = center", "size = { 480 32 }", 'text = "te_system_tab_open_journal"',
                     'tooltip = "te_window_space_race_open_journal_tt"',
                     'onclick = "[InformationPanelBar.OpenJournalEntryPanel(JournalEntry.AccessSelf)]"'):
            self.assertIn(line, button)
        self.assertNotIn("te_je_goal_bar", frame)

    def test_space_race(self):
        """Nine entries, nine frames in the journal's order, each under its own
        header (with the "?" to the Help page) and gated whole. How the Space
        Race Works, once the shared reference at the end, is that Help page."""
        self.assertEqual(self._tab("space_race"), "te_sr_tab_body")
        milestones = _type_body(self.generated, "te_sr_window_milestones")
        frames = [_block_at(milestones, m.start()) for m in re.finditer(r"^\t+te_system_tab_frame = \{$", milestones, re.M)]
        self.assertEqual(len(frames), len(SR))
        for m, frame in zip(SR, frames):
            key = f"je_space_race_{m}"
            with self.subTest(entry=key):
                self._check_sr_frame(frame, m, _journal_types(key, "je_space_race.txt", "space_race_widget.gui"))
                self.assertIn("GetVariableSystem.Set('te_popup', 'help_space_race')", frame)
        # How the Space Race Works: the Help page alone, no reference root,
        # composer or section left (test_te_help_pages.py)
        for gone in ("te_systems_window_space_race_reference", "te_sr_reference_sections", "te_sr_sec_how",
                     "widget_je_space_race_reference"):
            self.assertNotIn(gone, self.sr + self.generated, gone)
        # every entry mounts the bars-on-top marker (its overview draws the
        # progress), shows its status line only while inactive, and every
        # scripted button is the AI's
        je = _read(os.path.join(JE_DIR, "je_space_race.txt"))
        buttons = _read(os.path.join(REPO, "common", "scripted_buttons", "space_race_buttons.txt"))
        for m in SR:
            entry = _txt_block(je, f"je_space_race_{m}")
            self.assertIn('name = "widget_te_je_bars_on_top_marker"', entry)
            self.assertIn(f"trigger = {{ NOT = {{ has_journal_entry = je_space_race_{m} }} }}", entry)
            self.assertNotIn("scripted_progress_bar", entry)
            for name in re.findall(r"scripted_button = (\w+)", entry):
                self.assertRegex(_txt_block(buttons, name), r"visible = \{[^}]*is_ai = yes", name)

    def test_space_powers_and_orbit_follow_the_entries_and_read_no_entry(self):
        """The tab's own sections, under its gate, below every entry's frame
        (owner, 2026-10-27: the milestones we run first): they
        read the shown Country, so they show between milestones too. Orbit
        carries the debris row, so every milestone's live sections drop theirs."""
        body = _type_body(self.sr, "te_sr_tab_body")
        summary = _named(self.sr, "te_systems_window_space_race_summary")
        self.assertIn(f'visible = "[{_country_gate("te_window_space_race_tab_sgui")}]"', summary)
        self.assertEqual(re.findall(r"^\t+(te_\w+) = \{\}", summary, re.M), ["te_sr_sec_powers", "te_sr_sec_orbit"])
        self.assertIn("minimumsize = { 520 -1 }", summary)
        self.assertNotIn("GetPlayerJournalEntry", summary)
        self.assertGreater(body.index(summary), body.index("te_sr_window_milestones = {}"))
        milestones = _type_body(self.generated, "te_sr_window_milestones")
        for m in SR:
            if m != "interstellar_results":
                self.assertRegex(milestones, rf'te_sr_{m}_status = \{{\n\t+blockoverride "sr_debris" \{{\}}', m)
        # one note in the entries' place while none runs
        idle = _named(self.generated, "te_systems_window_space_race_idle")
        self.assertIn(f'visible = "[{_country_gate("te_window_space_race_idle_sgui")}]"', idle)
        self.assertLess(milestones.index(idle), milestones.index("te_system_tab_frame = {"))
        self.assertIn('text = "te_window_space_race_idle_note"', idle)
        for name in ("te_sr_sec_powers", "te_sr_sec_orbit"):
            self.assertIn(f"type {name} = flowcontainer", self.sr)
            self.assertNotIn("JournalEntry", _type_body(self.sr, name))
            # never mounted in the journal: only the tab's body and its
            # full-screen layout (te_sr_wide_sections) compose them, once each
            wide = _type_body(self.sr, "te_sr_wide_sections")
            self.assertEqual(self.sr.count(f"{name} = {{}}"), 2)
            self.assertEqual((body.count(f"{name} = {{}}"), wide.count(f"{name} = {{}}")), (1, 1))

    def test_the_milestone_types_are_the_journal_roots_bodies(self):
        """Each controlled milestone's roots are thin wrappers around its own
        types, which set its scripted GUI as the datacontext."""
        widgets = _read(os.path.join(WIDGETS, "space_race_widget.gui"))
        for m in SR:
            if m == "interstellar_results":
                continue
            for kind, root in (("overview", f"widget_je_space_race_{m}_overview"), ("status", f"widget_je_space_race_{m}")):
                with self.subTest(root=root):
                    wrapper = _top_level(widgets, root)
                    # the type in the root's te_je_country, which only supplies the Country
                    self.assertEqual(re.findall(r"^\tte_je_country = \{\n\t\t(\w+) = \{\}\n\t\}$", wrapper, re.M),
                                     [f"te_sr_{m}_{kind}"])
                    self.assertNotIn("datacontext", wrapper)
                    body = _type_body(widgets, f"te_sr_{m}_{kind}")
                    self.assertIn(f"datacontext = \"[GetScriptedGui('sr_milestone_{m}_sgui')]\"", body)
                    self.assertIn("minimumsize = { 520 -1 }", body)

    def _body(self, key, widget_file):
        body = self._tab(key)
        text = _read(os.path.join(WIDGETS, widget_file))
        self.assertIn(f"type {body} = te_system_tab_frame {{", text)
        return _type_body(text, body)

    def test_colonial_empire(self):
        frame = self._body("colonial_empire", "colonial_empire_widget.gui")
        self._check_frame(frame, "je_colonial_empire", "te_window_colonial_empire_tab_sgui", "je_colonial_empire",
                          _journal_types("je_colonial_empire", "je_colonial_empire.txt", "colonial_empire_widget.gui"),
                          "te_window_colonial_empire_open_journal_tt")
        # The overview draws the stability bar, so the entry mounts the marker and
        # the tab draws no bar of its own; every scripted button is the AI's.
        entry = _read(os.path.join(JE_DIR, "je_colonial_empire.txt"))
        self.assertIn('name = "widget_te_je_bars_on_top_marker"', entry)
        self.assertIn("progressbar = no", entry)
        overview = _type_body(_read(os.path.join(WIDGETS, "colonial_empire_widget.gui")), "te_ce_overview_panel")
        self.assertIn("JournalEntry.GetScriptedProgressBars", overview)
        self.assertNotIn("te_je_scripted_bars", frame)
        # The status line is for an inactive entry only.
        status = _txt_block(_strip_comments(entry).replace("\n\t", "\n"), "status_desc")
        triggers = re.findall(r"trigger = \{(.*?)\n\t\t\}", status, re.S)
        self.assertTrue(triggers)
        for trigger in triggers:
            self.assertIn("NOT = { has_journal_entry = je_colonial_empire }", trigger)
        buttons = _read(os.path.join(REPO, "common", "scripted_buttons", "colonial_empire_buttons.txt"))
        for name in re.findall(r"scripted_button = (\w+)", entry):
            self.assertRegex(_txt_block(buttons, name), r"visible = \{[^}]*is_ai = yes", name)

    def test_grand_monuments(self):
        frame = self._body("grand_monuments", "grand_monuments_widget.gui")
        # the header outside the gate: the tab's own name, as every other tab's
        # header is (WIN-4; the entry is "Monuments" in the journal)
        self._check_frame(frame, "te_window_tab_grand_monuments", "te_window_grand_monuments_tab_sgui",
                          "je_grand_monuments",
                          _journal_types("je_grand_monuments", "je_grand_monuments.txt", "grand_monuments_widget.gui"),
                          "te_window_grand_monuments_open_journal_tt")
        # no status line, bar or button of its own to draw
        entry = _read(os.path.join(JE_DIR, "je_grand_monuments.txt"))
        for absent in ("status_desc", "scripted_button", "scripted_progress_bar", "progressbar"):
            self.assertNotRegex(_strip_comments(entry), rf"\b{absent} =")


class SeabedTabTest(unittest.TestCase):
    """The Seabed tab: no journal entry, so its sections read GetPlayer, under
    the tab's gate on a parent, in the frame's fixed 520 column, the header
    outside the gate (gui/te_seabed_widgets.gui holds the types)."""

    def test_the_seabed_tab(self):
        self.assertEqual(re.findall(r"^\t+(\w+) = \{\}$", _named(_read(GENERATED), "te_systems_window_seabed_tab"), re.M),
                         ["te_seabed_tab_body"])
        widgets = _read(os.path.join(REPO, "gui", "te_seabed_widgets.gui"))
        self.assertIn("type te_seabed_tab_body = te_system_tab_frame {", widgets)
        body = _type_body(widgets, "te_seabed_tab_body")
        self.assertEqual(_override(body, "tab_gate").strip(), f'visible = "[{_gate("te_window_seabed_tab_sgui")}]"')
        self.assertIn("default_header", _override(body, "tab_header"))
        self.assertIsNone(_override(body, "tab_entry"))
        self.assertEqual(_override(body, "tab_open_journal").strip(), "")
        self.assertEqual(re.findall(r"^\t+(te_seabed_\w+) = \{\}", _override(body, "tab_content"), re.M),
                         ["te_seabed_overview_panel", "te_seabed_policy_panel", "te_seabed_basins_panel"])
        for name in ("te_seabed_overview_panel", "te_seabed_policy_panel", "te_seabed_basins_panel"):
            self.assertIn(f"type {name} = ", widgets)
        # the reference is the Help page, which the header's "?" opens (test_te_help_pages.py)
        self.assertIn("GetVariableSystem.Set('te_popup', 'help_seabed')", _override(body, "tab_header"))
        self.assertNotIn("te_seabed_how_panel", widgets)
        with open(os.path.join(REPO, "gui", "te_seabed_widgets.gui"), "rb") as f:
            self.assertEqual(f.read(3), b"\xef\xbb\xbf")

    def test_the_tabs_content_in_the_strips_order(self):
        generated = _read(GENERATED)
        at = [generated.index(f'name = "te_systems_window_{t.key}_tab"') for t in gen.TABS]
        self.assertEqual(at, sorted(at))
        nation = _named(generated, "te_systems_window_nation_tab")
        self.assertIn("using = te_systems_window_nation_selected", nation.split("\n\n")[0])
        self.assertIn("te_nation_tab_body = {}", nation)


WIDE = "GetVariableSystem.Exists('te_systems_window_wide')"


class WideTest(unittest.TestCase):
    """The toggle between the side-panel frame and the full-screen one (spec
    § 4): one client-side key, te_systems_window_wide, the window's root
    showing the side panel without it and the full screen's own root showing
    the frame with it; the chosen tab a separate key, so it survives."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.generated = _read(GENERATED)
        cls.root = _top_level(cls.gui, "te_systems_window")
        cls.full_root = _top_level(cls.gui, "te_systems_window_fullscreen")
        cls.narrow = _type_body(cls.gui, "te_systems_window_panel")
        cls.wide = _type_body(cls.gui, "te_systems_window_panel_wide")

    def _child(self, opener):
        """The root's direct child opening with `opener`."""
        m = re.search(rf"^\t{re.escape(opener)} = \{{$", self.root, re.M)
        self.assertTrue(m, opener)
        return _block_at(self.root, m.start())

    def test_the_root_switches(self):
        """Narrow: where vanilla's side panels sit, its vbox under the top bar.
        Wide: in its own root (the next test), not this one."""
        narrow = self._child("widget")
        self.assertIn(f'visible = "[Not( {WIDE} )]"', narrow.split("\n\n")[0])
        self.assertIn("size = { 100% 100% }", narrow.split("\n\n")[0])
        self.assertRegex(narrow, r"vbox = \{[^}]*margin_top = 85")
        self.assertIn("te_systems_window_panel = {}", narrow)
        self.assertNotIn("te_systems_window_panel_wide", self.root)
        self.assertIn("type te_systems_window_panel_wide = te_fullscreen_block_window {", self.gui)
        self.assertNotIn("margin_widget", _strip_comments(self.gui))
        # the state that closes vanilla's panels stays on the root, its own
        # and its only one: switching width doesn't rerun it
        self.assertEqual(self.root.count("name = _show"), 1)
        self.assertIn('on_start = "[InformationPanelBar.ClosePanel]"', _own_state(self.root, "_show"))

    def test_the_full_screen_has_a_root_of_its_own(self):
        """The full-screen frame in a root of its own, the whole gate (the
        window root's, and the width) on that root's visible, and none on the
        frame. Inside the window's root the frame, gated on the width alone,
        was still at its default, shown, on the window's first opening, and in
        Side Panel mode flickered over the screen (owner, 2026-12-02). With the
        gate on the frame and its root left without a visible (#2292), nothing
        drew at all (owner, the same day; gui_modding_guide.md gotcha #56). A
        root's visible is read while it is hidden, and a child with no visible
        is shown whenever its root is, so the frame can't start an opening at
        a stale default. At the root's origin, full size, as vanilla's
        full-screen panels sit in ingame_hud.gui, the frame's own top filler
        under the top bar, on the window's layer."""
        head = self.full_root.split("\n\n")[0]
        root_vis = re.search(r'(?m)^\tvisible = "\[(.*)\]"$', self.root.split("\n\n")[0]).group(1)
        self.assertRegex(head, rf'(?m)^\tvisible = "\[And\( {re.escape(root_vis)}, {re.escape(WIDE)} \)\]"$')
        self.assertIn("size = { 100% 100% }", head)
        self.assertEqual(re.findall(r"(?m)^\tlayer = (\w+)$", self.full_root),
                         re.findall(r"(?m)^\tlayer = (\w+)$", self.root))
        self.assertNotIn("state = {", self.full_root)       # opening's _show stays the window root's
        children = re.findall(r"(?m)^\t(\w+) = \{\}?$", self.full_root)
        self.assertEqual(children, ["te_systems_window_panel_wide"])
        self.assertRegex(self.full_root, r"(?m)^\tte_systems_window_panel_wide = \{\}$")    # no gate of its own

    def test_the_show_state_is_the_roots_own(self):
        """Counted alone, the state could move into the side-panel branch and
        still be one: there it would run again each time the width switches
        back, and not at all for a window opened full screen (#1338)."""
        state = _own_state(self.root, "_show")
        branch = "\twidget = {\n\t\tsize = { 100% 100% }\n"
        self.assertEqual(self.root.count(branch), 1)
        moved = self.root.replace(state + "\n", "").replace(branch, branch + "\t" + state.replace("\n", "\n\t") + "\n")
        self.assertEqual(moved.count("name = _show"), 1)
        self.assertIn("\t\tstate = {\n\t\t\tname = _show\n", moved)
        with self.assertRaisesRegex(AssertionError, "0 states named _show of the widget's own"):
            _own_state(moved, "_show")

    def test_the_toggle_keeps_the_tab(self):
        on = _override(self.narrow, "fixed_top")
        off = _override(self.wide, "fixed_top")
        for frame, text, onclick in ((on, "te_systems_window_wide_on", "GetVariableSystem.Set('te_systems_window_wide', 'yes')"),
                                     (off, "te_systems_window_wide_off", "GetVariableSystem.Clear('te_systems_window_wide')")):
            with self.subTest(toggle=text):
                toggle = _override(frame, "toggle")
                self.assertIn(f'text = "{text}"', toggle)
                self.assertIn(f'tooltip = "{text}_tt"', toggle)
                self.assertIn(f'onclick = "[{onclick}]"', toggle)
                self.assertNotIn("te_systems_window_tab", toggle)
                self.assertNotIn("com_open_window", toggle)
                # first in fixed_top, above the strips
                self.assertLess(frame.index("te_systems_window_toggle = {"), frame.index("te_systems_window_strips_"))
        self.assertIn("using = default_button", _type_body(self.gui, "te_systems_window_toggle"))
        loc = _all_loc()
        self.assertEqual(loc["te_systems_window_wide_on"], "Full Screen")
        self.assertEqual(loc["te_systems_window_wide_off"], "Side Panel")

    def test_the_full_screen_toggle_sits_clear_of_the_outliner(self):
        """Vanilla's outliner, on the HUD layer above this window, covers the
        screen's right 360 px from y = 155 (ingame_hud.gui) and hides only for
        vanilla's own full screens (half_and_fullscreen_hide reads
        InformationPanelBar.IsPanelOpen), and the full-screen width is kept
        for the session. So the full-screen frame's toggle sits at the left,
        under Back; the side panel's stays at its right."""
        toggle_type = _type_body(self.gui, "te_systems_window_toggle")
        # the Map Room button (te_map_widgets.gui) sits just left of the toggle in both frames
        self.assertRegex(toggle_type, r'block "toggle_lead" \{\s*expand = \{\}\s*\}\s*te_jmap_window_button = \{\}\s*te_pop_window_button = \{\}\s*'
                                      r'button = \{')
        button = re.search(r"(?<!\w)button = \{", toggle_type).start()
        self.assertRegex(toggle_type[_close(toggle_type, button + len("button = {") - 1):],
                         r'^\}\s*block "toggle_trail" \{\}\s*$')
        narrow = _override(self.narrow, "fixed_top")
        self.assertIsNone(_override(narrow, "toggle_lead"))    # right-aligned
        self.assertIsNone(_override(narrow, "toggle_trail"))
        wide = _override(self.wide, "fixed_top")
        self.assertEqual(_override(wide, "toggle_lead").strip(), "")    # left-aligned
        self.assertEqual(_override(wide, "toggle_trail").strip(), "expand = {}")

    def test_both_frames_close_alike(self):
        clear = "onclick = \"[GetVariableSystem.Clear('com_open_window')]\""
        for block in ("header_back_button", "header_close_button"):
            self.assertIn(clear, _override(self.narrow, block))
        frame = _type_body(self.generated, "te_fullscreen_block_window")
        self.assertEqual(frame.count(clear), 2)    # Back and Close (test_te_fullscreen_frame.py)
        for block in ("back_button_fullscreen", "entire_content_area"):
            self.assertIsNone(_override(self.wide, block))
        for panel in (self.narrow, self.wide):
            self.assertRegex(panel, r'blockoverride "window_header_name" \{\s*text = "te_systems_window_title"')

    def test_the_wide_strip_is_the_narrow_strips_side_by_side(self):
        """Each system strip as cells of its narrow slot's width between two dividers, the same tabs with the same
        overrides, each hidden on its strip gate, so a tab a game rule hides leaves the rest as wide (#2039)."""
        narrow = _type_body(self.generated, "te_systems_window_strips_narrow")
        wide = _type_body(self.generated, "te_systems_window_strips_wide")
        row = _block_at(wide, wide.index("hbox = {"))
        self.assertRegex(row, r"^hbox = \{[^{}]*expand = \{\}\s*te_tab_divider = \{\}")
        self.assertRegex(row, r"te_tab_divider = \{\}\s*expand = \{\}\s*\}$")
        self.assertNotRegex(row, r"\b(?:te_tab_buttons_six|tab_buttons) = \{")
        self.assertNotIn("visible", row.split("te_tab_cell = {")[0])    # the system strips show to all
        strips = [part for part in re.split(r"te_tab_divider = \{\}", row)[1:-1] if "te_tab_cell" in part]
        rows = sorted({t.row for t in gen.TABS})
        self.assertEqual(len(strips), len(rows))
        slot = re.compile(r'"(?:first|second|third|fourth|fifth|sixth)_button')
        squash = lambda text: " ".join(text.split())  # noqa: E731
        for r, strip in zip(rows, strips):
            tabs = [t for t in gen.TABS if t.row == r]
            width = 87 if len(tabs) == 6 else 105
            self.assertEqual(gen.cell_width(max(len(tabs), 5)), width)
            cells = [_block_at(strip, m.start()) for m in re.finditer(r"te_tab_cell = \{", strip)]
            self.assertEqual(len(cells), len(tabs))
            for i, (t, cell) in enumerate(zip(tabs, cells)):
                with self.subTest(tab=t.key):
                    self.assertIn(f'blockoverride "cell_size" {{ size = {{ {width} 44 }} }}', cell)
                    self.assertEqual('"cell_shown"' in cell, t.strip is not None)
                    if t.strip is not None:
                        self.assertIn(gen.rooted(t.strip, gen.PLAYER_ROOT), re.search(r'"cell_shown" \{ (.*) \}', cell).group(1))
                    self.assertEqual(re.findall(r'input_action = "(\w+)"', cell), [f"tab_{i + 1}"] if i < 5 else [])
                    own = squash(cell[cell.index('blockoverride "cell_button"'):].rstrip().rstrip("}"))
                    self.assertIn(own, slot.sub('"cell_button', squash(narrow)))
        # the developer strip's row carries its gate (its strip carries none)
        dev = _block_at(wide, wide.index("hbox = {", wide.index("TEMPORARY")))
        self.assertIn(f'visible = "[{gen.shown("te_tp_tab_sgui")}]"', dev.split("tab_buttons = {")[0])
        self.assertIn("minimumsize = { 540 -1 }", dev)
        self.assertIn('text = "te_tp_tab"', dev)

    def test_the_wide_column(self):
        """The full-screen frame's column: three 520 columns' width, centered,
        each tab's mount as narrow, holding its wide layout: every tab has one
        (spec § 7). It sits in place of the body for a tab with no layout
        block, else in the body with its layout block overridden."""
        column = _type_body(self.generated, "te_systems_window_tabs_wide")
        head = column.split("\n\n")[0]
        for line in ('name = "te_systems_window_content_wide"', "minimumsize = { 1620 -1 }", "parentanchor = hcenter"):
            self.assertIn(line, head)
        self.assertRegex(_override(self.wide, "scrollarea_content"), r"^\s*te_systems_window_tabs_wide = \{\}\s*$")
        for t in gen.TABS:
            with self.subTest(tab=t.key):
                mount = _named(self.generated, f"te_systems_window_{t.key}_tab_wide")
                self.assertIn(f"using = te_systems_window_{t.key}_selected", mount)
                # the mount's properties, a blank line, then its content (the generator's _mount)
                self.assertIn("\n\n", mount)
                content = mount.split("\n\n", 1)[1]
                self.assertIsNotNone(t.wide, f"{t.key} has no full-screen layout (spec § 7)")
                if t.layout is None:
                    self.assertEqual(re.findall(r"^\t+(\w+) = \{\}$", mount, re.M), [t.wide])
                    self.assertNotIn(t.body, content)
                elif t.key in gen._own_titles():
                    # a body with no header: the page's title above the composer, in its layout block
                    self.assertRegex(content, re.compile(rf'^\t+{t.body} = \{{\n\t+blockoverride "{t.layout}" \{{\n'
                                                         rf'\t+default_header = \{{.*\n\t+\}}\n\t+{t.wide} = \{{\}}\n'
                                                         rf'\t+\}}\n\t+\}}\n\t+\}}$', re.S))
                else:
                    # ^ and $ without re.M: the whole content is the body, its title's width and its layout
                    self.assertRegex(content, rf'^\t+{t.body} = \{{\n'
                                              rf'\t+blockoverride "{gen.TITLE_HOOK}" \{{\n\t+size = \{{ 1620 44 \}}\n\t+\}}\n'
                                              # the foot's two slots, as wide as the title, so they stay centered
                                              r'\t+blockoverride "te_tab_foot_strip_size" \{\n\t+minimumsize = \{ 1620 -1 \}\n\t+\}\n'
                                              r'\t+blockoverride "te_tab_foot_button_size" \{\n\t+size = \{ 1620 32 \}\n\t+\}\n'
                                              rf'\t+blockoverride "{t.layout}" \{{\n'
                                              rf'\t+{t.wide} = \{{\}}\n\t+\}}\n\t+\}}\n\t+\}}$')
        at = [column.index(f'name = "te_systems_window_{t.key}_tab_wide"') for t in gen.TABS]
        self.assertEqual(at, sorted(at))


class FullScreenTitleTest(unittest.TestCase):
    """The full-screen frame's title (spec § 7.1, 2026-11-24): every tab's
    title is one bar across the frame, its three 520 columns and two 30
    gutters (1620, the strips' row above it), with its "?" at the right end: a
    constant width, so it never moves when a column opens or closes (style
    guide rule 8). Each body's header carries the hook at vanilla's 554, so the
    side panel, the vanilla panels' tabs and National Info draw as before; only
    the window's full-screen mount fills it."""

    @classmethod
    def setUpClass(cls):
        cls.generated = _strip_comments(_read(GENERATED))
        cls.ni = _strip_comments(_read(gen.NI_OUT))
        cls.all = "\n".join(_strip_comments(_read(p))
                            for p in sorted(glob.glob(os.path.join(REPO, "gui", "**", "*.gui"), recursive=True)))

    def test_the_width_is_the_frames(self):
        self.assertEqual(gen.WIDE_WIDTH, 3 * 520 + 2 * 30)
        self.assertIn(f"minimumsize = {{ {gen.WIDE_WIDTH} -1 }}", _type_body(self.generated, "te_systems_window_tabs_wide"))

    def test_every_body_header_carries_the_hook(self):
        """Every header in a frame body's tab_header has the hook, at vanilla's
        554 (@panel_width_plus_14), before its "?" (the last child)."""
        hook = re.compile(rf'blockoverride "size" \{{\s*block "{gen.TITLE_HOOK}" \{{\s*size = \{{ 554 44 \}}\s*\}}\s*\}}\s*'
                          r'te_help_button = \{')
        for t in gen.TABS:
            if t.key in gen._own_titles():
                continue
            with self.subTest(tab=t.key):
                self.assertRegex(self.all, rf"type {t.body} = te_system_tab_frame \{{")
                header = _block_at(_type_body(self.all, t.body), _type_body(self.all, t.body).index('blockoverride "tab_header"'))
                headers = re.findall(r"\bdefault_header = \{", header)
                self.assertTrue(headers)
                self.assertEqual(len(hook.findall(header)), len(headers))

    def test_only_the_full_screen_mount_fills_it(self):
        """The window's full-screen mounts fill the hook, each once, at the
        frame's width, and so do National Info's for the player's own country,
        which draw the same wide composers (from #2041: its 554 header floated
        over the three columns); the side-panel mounts never do."""
        wide = _type_body(self.generated, "te_systems_window_tabs_wide")
        framed = [t for t in gen.TABS if t.key not in gen._own_titles()]
        self.assertEqual(wide.count(f'blockoverride "{gen.TITLE_HOOK}"'), len(framed))
        self.assertEqual(len(re.findall(rf'blockoverride "{gen.TITLE_HOOK}" \{{\s*size = \{{ 1620 44 \}}\s*\}}', wide)),
                         len(framed))
        self.assertNotIn(gen.TITLE_HOOK, _type_body(self.generated, "te_systems_window_tabs_narrow"))
        ni_framed = [t for t in gen.ni_tabs() if t.key not in gen._own_titles() and t.layout is not None]
        self.assertEqual(len(re.findall(rf'blockoverride "{gen.TITLE_HOOK}" \{{\s*size = \{{ 1620 44 \}}\s*\}}', self.ni)),
                         len(ni_framed))
        self.assertEqual(self.ni.count(f'blockoverride "{gen.TITLE_HOOK}"'), len(ni_framed))

    def test_the_space_race_page_title(self):
        """The Space Race's body has no header (each running entry is a frame
        with its entry's): the full-screen mount draws the page's title above
        the composer, the tab's name and the "?" as its last child."""
        named = self.generated.index('name = "te_systems_window_space_race_tab_wide"')
        mount = _block_at(self.generated, self.generated.rindex("flowcontainer = {", 0, named))
        at = mount.index("default_header = {")
        title = mount[mount.index("{", at) + 1:_close(mount, mount.index("{", at))]
        items = gh._children(title)
        self.assertEqual([(kind, name) for kind, name, _ in items],
                         [("property", "using"), ("blockoverride", "size"), ("blockoverride", "text"),
                          ("widget", "te_help_button")])
        self.assertRegex(items[1][2], r"^\s*size = \{ 1620 44 \}\s*$")
        self.assertEqual(items[2][2].strip(), 'text = "te_window_tab_space_race"')
        self.assertIn("help_space_race", items[3][2])
        self.assertGreater(mount.index("te_sr_wide_sections = {}"), at)
        # its milestones' headers: vanilla's 554 in a block the full-screen composer fills with its column's 520
        milestones = _type_body(self.generated, "te_sr_window_milestones")
        headers = len(re.findall(r"\bdefault_header = \{", milestones))
        self.assertEqual(milestones.count(f'block "{gen.SR_HEADER_HOOK}" {{\n'), headers)
        sr = _type_body(self.all, "te_sr_wide_sections")
        self.assertRegex(sr, rf'blockoverride "{gen.SR_HEADER_HOOK}" \{{\s*size = \{{ 520 44 \}}\s*\}}')


class TaxFooterTest(unittest.TestCase):
    """Tax Code's footer in both frames (plan C9): Budget's (budget_panel.gui
    fixed_bottom), the draft summary or the bill under debate's, below the
    scrolling content so their buttons stay on screen. Only on the Tax Code
    tab (its selected template, which carries the tab's open gate) and only
    while a draft or a bill is; the tab's body leaves its own copy out."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.footer = _type_body(cls.gui, "te_systems_window_tax_footer")

    def test_both_frames_show_it(self):
        for frame in ("te_systems_window_panel", "te_systems_window_panel_wide"):
            with self.subTest(frame=frame):
                self.assertRegex(_override(_type_body(self.gui, frame), "fixed_bottom"),
                                 r"^\s*te_systems_window_tax_footer = \{\}\s*$")
        # Both frames' fixed_bottom is a vbox child: a position there is
        # ignored and logs "Widget cannot have a position in a layout"
        # (2026-11-03, :162 and :206), so the footer carries none.
        head = self.footer[:self.footer.index("flowcontainer = {")]
        self.assertNotRegex(_strip_comments(head), r"parentanchor|position")

    def test_only_on_the_tax_code_tab_while_a_draft_or_a_bill_is(self):
        head = self.footer[:self.footer.index("flowcontainer = {")]
        self.assertIn("using = te_systems_window_tax_code_selected", head)
        self.assertNotRegex(head, r"(?m)^\s*visible =")    # one visible per widget: the template's
        inner = _block_at(self.footer, self.footer.index("flowcontainer = {"))
        self.assertIn(f'visible = "[Or( {_shown("te_tax_show_draft_sgui")}, {_shown("te_tax_show_bill_sgui")} )]"',
                      inner.split("divider_clean")[0])
        at = [inner.index(t) for t in ("divider_clean", "using = dark_area", "te_tax_draft_summary = {}",
                                        "te_tax_bill_summary = {}")]
        self.assertEqual(at, sorted(at))
        self.assertIn("size = { 554 4 }", inner)    # Budget's @panel_width_plus_14
        # the tab's gate rides on the template
        self.assertIn(_tab("tax_code").open_, _template(_read(GENERATED), "te_systems_window_tax_code_selected"))
        # the body draws none of its own
        body = _type_body(_read(os.path.join(WIDGETS, "te_tax_layout_widget.gui")), "te_tax_tab_body")
        self.assertRegex(body, r'te_tax_status_sections = \{\s*blockoverride "draft_summary" \{\s*\}\s*\}')


class GeneratorTest(unittest.TestCase):
    """scripts/generators/gen_te_systems_window.py writes the window's strip,
    selection templates and tab mounts from its TABS registry (spec § 9.3)."""

    def test_generated_file_is_current(self):
        with open(GENERATED, "rb") as f:
            committed = f.read()
        self.assertTrue(committed.startswith(b"\xef\xbb\xbf"))
        self.assertFalse(committed[3:].startswith(b"\xef\xbb\xbf"))    # exactly one BOM
        self.assertEqual(committed.decode("utf-8-sig"), gen.render(),
                         "stale: run python3 scripts/generators/gen_te_systems_window.py")
        self.assertEqual(gen.main(["--check"]), 0)

    def test_the_generated_files_pass_the_tab_check(self):
        """scripts/format_paradox_tabs.py, which preflight runs over common/
        and events/ only, so nothing held these to it: vanilla's
        fullscreen_block_window has a line of tabs alone, which the copy
        kept (#1338). No line ends in whitespace either."""
        sys.path.insert(0, os.path.join(REPO, "scripts"))
        try:
            import format_paradox_tabs
        finally:
            sys.path.pop(0)
        for path in (gen.GUI_OUT, gen.NI_OUT):
            with self.subTest(path=path.name):
                text = path.read_text(encoding="utf-8-sig")
                self.assertEqual(format_paradox_tabs.format_text(text), text)
                self.assertEqual([n for n, ln in enumerate(text.split("\n"), 1) if ln != ln.rstrip()], [])

    def test_the_gates_take_a_root(self):
        """The gates root on the player by default, the window's as before
        (the committed file, above), and on another root when asked: National
        Info roots them on the shown country (charts-help-national-info plan,
        F0.3 and F1.1). Only the developer tax-probes gate stays the player's."""
        self.assertEqual(gen._root(), "GuiScope.SetRoot( GetPlayer.MakeScope ).End")
        self.assertEqual(gen.shown("x"), gen.shown("x", gen.PLAYER_ROOT))
        self.assertEqual(gen.shown("x", gen.COUNTRY_ROOT),
                         "GetScriptedGui('x').IsShown( GuiScope.SetRoot( Country.MakeScope ).End )")
        for t in gen.TABS:
            with self.subTest(tab=t.key):
                for gate in (t.open_, t.strip, t.tooltip_expr):
                    self.assertEqual(gen.rooted(gate), gate)
                    if gate:
                        self.assertNotIn("GetPlayer", gen.rooted(gate, gen.COUNTRY_ROOT))
                country = [gen._tooltip(t, gen.COUNTRY_ROOT), *gen._slot("first", t, gen.COUNTRY_ROOT),
                           gen.selected(t, gen.COUNTRY_ROOT), gen.unselected(t, gen.COUNTRY_ROOT)]
                text = "\n".join(country).replace(gen.TAX_PROBES, "")
                self.assertNotIn("GetPlayer", text)
                if t.open_:
                    self.assertIn("Country.MakeScope", text)
                self.assertEqual(gen._tooltip(t), gen._tooltip(t, gen.PLAYER_ROOT))

    def test_nation_is_first_and_the_fallback(self):
        self.assertEqual(gen.TABS[0].key, "nation")
        self.assertIsNone(gen.TABS[0].open_)
        self.assertIsNone(gen.TABS[0].strip)
        # every other tab has an open gate, but Budget Breakdown and National
        # Politics, which have no entry and no rule (always open, as on the
        # Budget and Politics panels)
        always = {"budget_breakdown", "national_politics"}
        self.assertTrue(all(t.open_ for t in gen.TABS[1:] if t.key not in always), "every other tab has an open gate")
        for key in always:
            self.assertIsNone(_tab(key).open_)
            self.assertIsNone(_tab(key).strip)
        self.assertEqual(len({t.key for t in gen.TABS}), len(gen.TABS))
        self.assertNotIn("tax_probes", {t.key for t in gen.TABS})

    def test_an_always_open_tab_reads_only_its_stored_value(self):
        """A tab with no open gate (as Budget Breakdown) is shown whenever it
        was last chosen, and Nation's fallback reads it so. (On a strip of its
        own: the three are full.)"""
        extra = gen.Tab("always_open", 4, label="te_x", tooltip="te_x_tt", body="te_x_body", wide="te_x_wide_sections")
        with mock.patch.object(gen, "TABS", gen.TABS + [extra]):
            text = gen.render()
        self.assertNotIn("None", text)
        stored = "GetVariableSystem.HasValue('te_systems_window_tab', 'always_open')"
        self.assertEqual(_template(text, "te_systems_window_always_open_selected"),
                         f"And( Not( {gen.TAX_PROBES} ), {stored} )")
        for half in ("selected", "unselected"):
            nation = _template(text, f"te_systems_window_nation_{half}")
            self.assertIn(stored, nation)
            self.assertNotIn(f"And( {stored}", nation)
        self.assertIn('tooltip = "te_x_tt"', text)

    def test_a_gated_tab_needs_its_checklist(self):
        """A tab with an open gate shows a checklist while grayed, so it names
        the scripted GUI and the locked line, unless it brings its own tooltip."""
        bad = gen.Tab("no_checklist", 4, label="te_x", tooltip="te_x_tt", body="te_x_body", wide="te_x_wide_sections",
                      open_=gen.shown("te_x_sgui"))
        with mock.patch.object(gen, "TABS", gen.TABS + [bad]):
            with self.assertRaisesRegex(ValueError, "no_checklist"):
                gen.render()
        own = gen.Tab("own_tooltip", 4, label="te_x", tooltip="te_x_tt", body="te_x_body", wide="te_x_wide_sections",
                      open_=gen.shown("te_x_sgui"), tooltip_expr="Localize( 'te_x_tt' )")
        with mock.patch.object(gen, "TABS", gen.TABS + [own]):
            self.assertIn("tooltip = \"[Localize( 'te_x_tt' )]\"", gen.render())

    def test_a_system_tab_can_sit_on_any_strip(self):
        self.assertEqual(gen._system("x", "te_x_tab_body", "te_x_tab_layout", row=3, wide="te_x_wide_sections").row, 3)
        self.assertEqual(gen._system("x", "te_x_tab_body", "te_x_tab_layout", wide="te_x_wide_sections").row, 1)

    def test_a_tab_needs_its_wide_layout(self):
        """Every tab has a full-screen layout (spec § 7), so the registry
        takes none without: `wide` is required, and no mount falls back to
        the body (#1338)."""
        with self.assertRaisesRegex(TypeError, "wide"):
            gen.Tab("no_wide", 4, label="te_x", tooltip="te_x_tt", body="te_x_body")
        with self.assertRaisesRegex(TypeError, "wide"):
            gen._system("x", "te_x_tab_body", "te_x_tab_layout")
        with self.assertRaisesRegex(TypeError, "wide"):
            gen._mirror("x", 2, "te_x_tt", "te_x_tab_body", "te_x_tab_layout", "te_x_tab_sgui", "te_x_tab_unlock_sgui")
        for t in gen.TABS:
            with self.subTest(tab=t.key):
                self.assertIn(f"{t.wide} = {{}}", [ln.strip() for ln in gen._content(t, wide=True)])
                self.assertEqual(gen._content(t), [f"{t.body} = {{}}"])

    def test_check_fails_on_a_file_without_its_bom(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = gen.Path(tmp) / "generated.gui"
            with mock.patch.object(gen, "GUI_OUT", path):
                path.write_bytes(gen.render().encode("utf-8"))
                self.assertEqual(gen.main(["--check"]), 1)
                path.write_bytes(b"\xef\xbb\xbf" + gen.render().encode("utf-8"))
                self.assertEqual(gen.main(["--check"]), 0)
                path.write_bytes(b"\xef\xbb\xbf\xef\xbb\xbf" + gen.render().encode("utf-8"))
                self.assertEqual(gen.main(["--check"]), 1)

    def test_templates_are_binary(self):
        """And and Or take exactly two arguments (gui_modding_guide.md)."""
        text = _strip_comments(_read(GENERATED))
        exprs = re.findall(r'"\[(.*?)\]"', text)
        self.assertGreater(len(exprs), 2 * len(gen.TABS))
        for expr in exprs:
            for m in re.finditer(r"\b(And|Or)\( ", expr):
                depth, args, i = 1, 1, m.end()
                while depth:
                    ch = expr[i]
                    if ch == "(":
                        depth += 1
                    elif ch == ")":
                        depth -= 1
                    elif ch == "," and depth == 1:
                        args += 1
                    i += 1
                self.assertEqual(args, 2, expr[m.start():i][:120])


class LocTest(unittest.TestCase):
    def test_every_key_the_window_uses_exists(self):
        """The window's file, the generated one, and each tab's body."""
        bodies = []
        for path in glob.glob(os.path.join(REPO, "gui", "**", "*.gui"), recursive=True):
            text = _read(path)
            bodies += [_type_body(text, t.body) for t in gen.TABS if f"type {t.body} = " in text]
        self.assertEqual(len(bodies), len(gen.TABS))
        bodies.append(_type_body(_read(os.path.join(REPO, "gui", "te_system_tab_widgets.gui")), "te_system_tab_frame"))
        gui = _strip_comments("\n".join([_read(GUI), _read(GENERATED)] + bodies))
        keys = set(re.findall(r'\b(?:text|tooltip) = "([A-Za-z]\w*)"', gui))
        keys |= set(re.findall(r"Localize\( '(\w+)' \)", gui))
        keys |= set(re.findall(r"SelectLocalization\( .*?, '(\w+)',", gui))
        loc = _all_loc()
        self.assertTrue(keys)
        for key in sorted(keys):
            with self.subTest(key=key):
                self.assertIn(key, loc)
        for key in ("sr_unlock_rank_tt", "sr_unlock_earth_orbit_tt", "ce_unlock_colonies_tt",
                    "ce_unlock_not_secured_tt", "ce_unlock_no_collapse_tt", "gm_unlock_tt"):
            self.assertIn(key, loc)

    def test_each_tab_shows_its_full_name(self):
        """The tabs carry no icon, so a name gets its slot less
        tab_text_properties' 10 px margins: 84.8 with five on the strip, 67.3
        with six. A
        two-word name such as "Colonial Empire" is wider than that on one line
        at 17, as vanilla's "Release Subject" and "Nation Formation" are on
        its own five-slot Diplomacy strip in this window; tab_text_properties
        wraps it and shrinks it toward 12. So each word fits one line at
        fontsize_min (the medium budget), no name runs to a third line, and
        none is longer, or has a longer word, than vanilla's longest."""
        loc = _all_loc()
        vanilla_word = max(len(w) for w in VANILLA_FIVE_SLOT_NAME.split())
        self.assertEqual(set(FULL_NAMES), {t.key for t in gen.TABS})
        for tab, full in FULL_NAMES.items():
            with self.subTest(tab=tab):
                # a label may splice its entry's name ($je_x$), single-sourced;
                # a name guarded for no player reads its plain fallback here
                # (the United Nations': test_the_league_name_wraps_to_two_lines)
                name = re.sub(r"\$(\w+)\$", lambda m: loc[m.group(1)], loc[_tab(tab).label])
                name = re.sub(r"\[SelectLocalization\(GetPlayer\.IsValid,'\w+_ingame','(\w+)'\)\]",
                              lambda m: loc[m.group(1)], name)
                self.assertEqual(name, full)
                words = name.split()
                self.assertLessEqual(len(words), 2, name)
                width = _name_width(len(STRIP_ORDER[_tab(tab).row]))
                # a tab whose name may shrink further (name_min) is measured there
                low = TAB_UNITS_PER_CHAR * 1.1 * (_tab(tab).name_min or TAB_FONT_MIN) / TAB_FONT
                for word in words:
                    self.assertLessEqual(len(word) * low, width, word)
                if tab in RULES or tab == "nation":
                    # the mirrored tabs take the entries' names, the owner's
                    # call, however long; "Demographics" shrinks toward 12
                    self.assertLessEqual(len(name), len(VANILLA_FIVE_SLOT_NAME), name)
                    self.assertLessEqual(max(len(w) for w in words), vanilla_word, name)

    def test_the_league_name_wraps_to_two_lines(self):
        """Under Early Unlock, before the age of Intergovernmental
        Organizations, the United Nations tab reads "League of Nations"
        (un_ov_league_sgui): three words, one more than the rule above allows and a
        character longer than vanilla's longest. At fontsize_min it packs into
        two lines ("League of" / "Nations"), as a two-word name does, and no
        word is longer than "Nations"; the play-test checks it in game
        (early-unlock-rules-playtest.md, United Nations item 6)."""
        loc = _all_loc()
        name = loc["un_org_name_league"]
        self.assertEqual(name, "League of Nations")
        per_char = TAB_UNITS_PER_CHAR * 1.1 * TAB_FONT_MIN / TAB_FONT
        width = _name_width(len(STRIP_ORDER[_tab("united_nations").row]))
        lines = [""]
        for word in name.split():
            joined = f"{lines[-1]} {word}".strip()
            if len(joined) * per_char <= width:
                lines[-1] = joined
            else:
                lines.append(word)
        self.assertLessEqual(len(lines), 2, lines)
        vanilla_word = max(len(w) for w in VANILLA_FIVE_SLOT_NAME.split())
        self.assertLessEqual(max(len(w) for w in name.split()), vanilla_word)


class IconsTest(unittest.TestCase):
    LAUNCHER = "gfx/interface/main_hud/te_systems_window_btn.dds"   # the mod's own (icon pipeline)
    FADE_MASK = "gfx/interface/masks/fade_horizontal_right.dds"   # vanilla's, for the hover strip
    BACKING = "gfx/interface/main_hud/te_systems_window_strip.dds"   # drawn by the era themes, else transparent

    def test_no_tab_sets_an_icon(self):
        """System tabs carry no icon, as vanilla's tabs and the mod's other
        tabs don't (owner, 2026-09-30)."""
        strips = _strip_comments(_type_body(_read(GENERATED), "te_systems_window_strips_narrow"))
        self.assertNotRegex(strips, r'blockoverride "\w+_button_icon"')
        self.assertNotRegex(strips, r"\bicon = \{|\btexture =|\bbutton_icon")
        self.assertNotIn("tab_buttons", _strip_comments(_read(GUI)))

    def test_the_launcher_draws_its_own_icon(self):
        gui = _read(GUI)
        button = _named(gui, "te_systems_window_launcher_button")
        # the hover strip's fade is vanilla's mask, not the window's art
        textures = [t for t in re.findall(r'texture = "([^"]+)"', button) if t != self.FADE_MASK]
        self.assertEqual(textures, [self.BACKING] + [self.LAUNCHER] * 2)   # the backing first, so behind
        # ...and it is the window's only icon: the generated file's textures
        # are vanilla's full-screen frame's (test_te_fullscreen_frame.py)
        self.assertEqual(set(re.findall(r'texture = "([^"]+)"', gui)) - {self.FADE_MASK, self.BACKING},
                         {self.LAUNCHER})
        frame = _type_body(_read(GENERATED), "te_fullscreen_block_window")
        vanilla = _type_body(_read(os.path.join(REPO, "test_fixtures", "vanilla_gui", "block_windows.gui")),
                             "fullscreen_block_window")
        self.assertEqual(re.findall(r'texture = "([^"]+)"', _read(GENERATED)),
                         re.findall(r'texture = "([^"]+)"', frame))
        self.assertEqual(re.findall(r'texture = "([^"]+)"', frame), re.findall(r'texture = "([^"]+)"', vanilla))

    def test_every_texture_is_listed(self):
        doc = _read(ICON_DOC)
        for path in set(re.findall(r'texture = "([^"]+)"', _read(GUI))) - {self.FADE_MASK}:
            with self.subTest(path=path):
                self.assertIn(f"`{path}`", doc)

class TabNameSizeTest(unittest.TestCase):
    """A tab's name starts at 14, not vanilla's 17 (seen in game, 2026-11-24): vanilla shrinks each name until it
    fits its slot, which left three sizes on one strip ("Nation" at 17, "Space Race" at 14, "Grand Monuments" at
    12). Both halves of every slot carry the size, in the Timeline Extended window's strips and National Info's."""

    def test_every_slot_names_its_size(self):
        import re
        from pathlib import Path
        root = Path(__file__).resolve().parent
        sys_path = str(root / "scripts" / "generators")
        import sys
        if sys_path not in sys.path:
            sys.path.insert(0, sys_path)
        import gen_te_systems_window as gen
        self.assertEqual(gen.TAB_NAME_SIZE, 14)
        slot = re.compile(r'blockoverride "(?:first|second|third|fourth|fifth|sixth|cell)_button(?:_selected)?" \{\s*'
                          r'text = "(te_(?:window|ni)_tab_\w+|\w+)"\s*(fontsize = (\d+))?\s*\}')
        for name, least in (("te_systems_window_generated.gui", 60), ("te_national_info_generated.gui", 20)):
            text = (root / "gui" / name).read_text(encoding="utf-8-sig")
            found = [m for m in slot.finditer(text) if m.group(1) != "te_tp_tab"]     # the tax probes' debug tab
            self.assertGreaterEqual(len(found), least, name)
            for m in found:
                with self.subTest(file=name, tab=m.group(1)):
                    self.assertEqual(m.group(3), str(gen.TAB_NAME_SIZE))


if __name__ == "__main__":
    unittest.main()
