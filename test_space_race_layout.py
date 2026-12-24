"""The Space Race panels' layout (gui_style_guide.md; the UN's test_un_layout.py).

The nine milestone entries each attach an overview, their live sections and one
shared reference from gui/journal_entry_widgets/space_race_widget.gui. These
tests hold the section order, that collapse flags say their default, that the
parts which only matter while a programme runs are gated on it, that the
explanations live in How the Space Race Works, that each milestone's root reads
only its own milestone's data, and that the overview's display values are
guarded and follow the single derivation sites they mirror.
"""
import functools
import glob
import os
import re
import subprocess
import sys
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REPO, "scripts", "generators"))
import gen_solar_sites as gss  # noqa: E402
import gui_tree  # noqa: E402
from gui_test_helpers import (READ, _children, assert_wide_matches_narrow, block_defaults, gui_keys, guard_spans,  # noqa: E402
                              in_spans, load_loc, loc_closure, mod_types, panel_loc_keys, panel_view,
                              type_closure, unguarded)
from scripts.generators import gen_te_systems_window as window_gen  # noqa: E402
GUI = os.path.join(REPO, "gui", "journal_entry_widgets", "space_race_widget.gui")
JE = os.path.join(REPO, "common", "journal_entries", "je_space_race.txt")
SGUIS = os.path.join(REPO, "common", "scripted_guis", "space_race_sguis.txt")
DISPLAY = os.path.join(REPO, "common", "script_values", "space_race_display_values.txt")
# The Solar System rows' values, generated from the site table (gen_solar_sites.py).
SITES_DISPLAY = os.path.join(REPO, "common", "script_values", "sr_sites_display_generated.txt")
# The per-world and per-slot rows that read them (gen_solar_sites.py too).
SITES_ROWS = os.path.join(REPO, "gui", "journal_entry_widgets", "sr_sites_generated_rows.gui")
WINDOWS_GUI = os.path.join(REPO, "gui", "sr_launch_window_widgets.gui")  # Next Windows (colony management § 6)
# The fleets (slice 6): a hand-written file of panel figures and a generated one.
FLEETS_DISPLAY = (os.path.join(REPO, "common", "script_values", "sr_fleet_display_values.txt"),
                  os.path.join(REPO, "common", "script_values", "sr_fleets_display_generated.txt"))
FLEETS_ROWS = os.path.join(REPO, "gui", "journal_entry_widgets", "sr_fleets_generated_rows.gui")
CUSTOM_LOC = os.path.join(REPO, "common", "customizable_localization", "space_race_custom_loc.txt")
CONCEPTS = os.path.join(REPO, "common", "game_concepts", "extra_concepts.txt")
LOC_DIR = os.path.join(REPO, "localization", "english")

RACING = ["suborbital", "orbital", "moon_landing", "probe", "mars_landing",
          "interstellar_probe"]
CONTROLLED = RACING + ["solar_colonization"]  # the seven with controls, in je_space_race.txt's order
ALL = ["suborbital", "orbital", "moon_landing", "probe", "mars_landing",
       "interstellar_probe", "interstellar_results", "solar_colonization"]  # journal order
# The retired Moon Base has no entry since vanilla 1.15 (#1407): the first lunar
# colony keeps its record, so the programme rows keep its icon and its first.
RETIRED = ["moon_base"]
FIRSTS = ["suborbital", "orbital", "moon_landing", "probe", "moon_base", "mars_landing",
          "interstellar_probe"]  # the races with a first
# The programme row: one icon per entry, except that the Interstellar Probe and
# the wait for its data share one four-state icon (owner's play-test, round 3).
ROW = ["suborbital", "orbital", "moon_landing", "probe", "moon_base", "mars_landing",
       "interstellar", "solar_colonization"]
SR_ICONS = "gfx/interface/icons/space_race_icons/"   # the Space Race's own art (PR #586)
INTERSTELLAR_STATES = {0: "interstellar_not_begun", 1: "interstellar_under_way",
                       2: "interstellar_awaiting_data", 3: "interstellar_data_received"}
ICONS_DOC = os.path.join(REPO, "docs", "systems", "space_race_gui_icons.md")
COLONY_EVENTS = os.path.join(REPO, "events", "space_race_colony_events.txt")
COLONY_MODIFIERS = os.path.join(REPO, "common", "static_modifiers", "space_race_modifiers.txt")
# The events that offer each stage's worlds (space_race_colony_events.<n>).
COLONY_STAGES = {0: range(35, 41), 1: range(1, 11), 2: (*range(11, 18), 43, 44), 3: (*range(18, 24), 41, 42, 45), 4: range(24, 30),
                 5: range(30, 35)}
# The kind of world each colony is, and so which space_race_icons/colony_<kind>.dds its row shows.
COLONY_KINDS = {
    "moon": ["shackleton", "peary", "tranquility", "marius", "daedalus", "imbrium"],
    "mars": ["valles_marineris", "olympus_mons", "hellas", "utopia", "arcadia"],
    "asteroid": ["ceres", "vesta", "psyche", "pallas", "hygiea"],
    "jovian": ["io", "europa", "ganymede", "callisto", "himalia", "amalthea"],
    "venus": ["venus", "maat", "maxwell"],
    "mercury": ["mercury", "caloris", "rachmaninoff"],
    "saturnian": ["titan", "enceladus", "rhea", "mimas", "iapetus", "kraken"],
    "uranian": ["titania", "oberon", "miranda", "ariel"],
    "neptunian": ["triton", "proteus"],
    "dwarf": ["pluto", "eris", "makemake", "haumea", "sedna"],
}

STATUS = ["te_sr_sec_control", "te_sr_sec_rivals"]
OLD_FLAGS = [f"sr_panel_rivals_{m}" for m in CONTROLLED] + \
            [f"sr_panel_programme_{m}" for m in ALL]
HOW_KEYS = ["je_space_race_widget_how_approach", "je_space_race_widget_how_funding",
            "je_space_race_widget_how_setbacks", "je_space_race_widget_how_first",
            "je_space_race_widget_how_rivals", "je_space_race_widget_how_programme",
            "je_space_race_widget_how_powers", "je_space_race_widget_how_orbit"]
IS_SHOWN_OP0 = ("ScriptedGui.IsShown( GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope )"
                ".AddScope( 'op', MakeScopeValue( '(CFixedPoint)0' ) ).End )")
# The overview reads the shown Country (National Info, spec
# 2026-11-02-charts-help-national-info § 6.4); the entry's own sections still
# read the entry.
OV_SHOWN_OP0 = IS_SHOWN_OP0.replace("JournalEntry.GetCountry.MakeScope", "Country.MakeScope")


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def _strip_comments(text):
    """Drop each line's comment: from the first # outside a quoted string."""
    out = []
    for line in text.split("\n"):
        quoted = False
        for i, ch in enumerate(line):
            if ch == '"':
                quoted = not quoted
            elif ch == "#" and not quoted:
                line = line[:i]
                break
        out.append(line)
    return "\n".join(out)


def _close(text, open_brace):
    depth = 0
    for i in range(open_brace, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    raise AssertionError("unclosed block")


def _type_body(text, name):
    m = re.search(rf"type {name} = \w+ \{{", text)
    assert m, f"no type {name}"
    return text[m.end():_close(text, m.end() - 1)]


def _instances(section, type_name):
    """The bodies of every `type_name = { ... }` instance in a section."""
    out = []
    for m in re.finditer(rf"\b{type_name} = \{{", section):
        depth, i = 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(section[i], 0)
            i += 1
        out.append(section[m.end():i])
    return out


def _root(text, name):
    """A journal root as the journal renders it: the wrapper, and the body of the
    milestone's own type it wraps (te_sr_<m>_overview, te_sr_<m>_status), which
    the Timeline Extended window's Space Race tab instances too."""
    m = re.search(rf'name = "{name}"', text)
    assert m, f"no root {name}"
    start = text.rfind("flowcontainer = {", 0, m.start())
    brace = text.index("{", start)
    root = text[start:_close(text, brace) + 1]
    # the root holds it in te_je_country, the entry's Country (test_te_system_tab_bodies.py)
    for wrapped in re.findall(r"^\t\t(te_sr_\w+_(?:overview|status)) = \{\}$", root, re.M):
        root += "\n" + (_status_with_tabs(text, wrapped[len("te_sr_"):-len("_status")])
                        if wrapped.endswith("_status") else _type_body(text, wrapped))
    return root


# Solar colonization's tabs, in the status's order: each a type of its own,
# te_sr_solar_colonization_<tab>, which the status shows one at a time and the
# Timeline Extended window's full screen lays out side by side.
SC_TABS = ("mission", "fleets", "colonies", "system")


def _status_with_tabs(text, m):
    """A milestone's live sections as drawn: te_sr_<m>_status's body, then the
    body of each tab part it instances (solar colonization's), in order."""
    body = _type_body(text, f"te_sr_{m}_status")
    for part in re.findall(rf"^\t\t(te_sr_{m}_(?:{'|'.join(SC_TABS)})) = \{{", body, re.M):
        body += "\n" + _type_body(text, part)
    return body


def _block(text, name):
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert m, f"{name} not found"
    return text[m.end():_close(text, m.end() - 1)]


def _loc(key):
    for path in glob.glob(os.path.join(LOC_DIR, "**", "*.yml"), recursive=True):
        m = re.search(rf'^ {re.escape(key)}:\d* "(.*)"\s*$', _read(path), re.M)
        if m:
            return m.group(1)
    raise AssertionError(f"no loc {key}")


@functools.lru_cache(maxsize=None)
def _all_loc():
    """Every English loc key and its text, the last file in name order winning."""
    out = {}
    for path in sorted(glob.glob(os.path.join(LOC_DIR, "**", "*.yml"), recursive=True)):
        for m in re.finditer(r'^ (\w+):\d* "(.*)"\s*$', _read(path), re.M):
            out[m.group(1)] = m.group(2)
    return out


def _milestones_named(text):
    """The milestone tokens a stretch of text mentions, longest names first so
    'interstellar_probe' is not also read as 'probe'."""
    found = set()
    for m in sorted(ALL + RETIRED, key=len, reverse=True):
        pat = rf"(?<=[_'/]){m}(?![a-z])"
        if re.search(pat, text):
            found.add(m)
            text = re.sub(pat, "", text)
    return found


class OrderTest(unittest.TestCase):
    def test_status_order(self):
        gui = _read(GUI)
        for composer, expected in (("te_sr_status_sections", STATUS),):
            found = re.findall(r"^\t\t(te_sr_sec_\w+) = \{", _type_body(gui, composer), re.M)
            self.assertEqual(found, expected, composer)

    def test_overview_rows_in_order(self):
        body = _type_body(_read(GUI), "te_sr_overview_milestone")
        marks = ['block "sr_status_standard"', 'block "sr_risk_lit"', 'block "sr_third_cells"',
                 "te_sr_ov_bar_row = {", 'block "sr_extra_rows"', "te_sr_ov_programme = {}"]
        positions = [body.find(m) for m in marks]
        self.assertNotIn(-1, positions, dict(zip(marks, positions)))
        self.assertEqual(positions, sorted(positions))

    def test_the_overview_is_the_top_container(self):
        """Overview in container 1 (above the status line), live sections in 2,
        as the UN entry attaches them. How the Space Race Works, once a
        reference root in 3, is the Help page the overview's "?" opens."""
        je = _read(JE)
        for m in ALL:
            with self.subTest(milestone=m):
                entry = _block(je, f"je_space_race_{m}")
                widgets = re.findall(r'name = "(\w+)"\s*container = "(\w+)"', entry)
                expected = [(f"widget_je_space_race_{m}_overview", "custom_widget_container_1")]
                if m in CONTROLLED:
                    expected.append((f"widget_je_space_race_{m}", "custom_widget_container_2"))
                # the bars-on-top marker: the overview draws the progress, so the
                # entry's own goal bar at the foot is hidden (gui/journal_entry.gui)
                expected.append(("widget_te_je_bars_on_top_marker", "custom_widget_container_7"))
                self.assertEqual(widgets, expected)
                self.assertIn("progressbar = yes", entry)  # the journal list still uses it

    def test_the_status_line_shows_only_while_inactive(self):
        """Round 2 (owner): an active entry's overview shows its state, and the
        reason text repeats the rest, so the status line is for inactive entries."""
        je = _read(JE)
        for m in ALL:
            with self.subTest(milestone=m):
                status = _block(_block(je, f"je_space_race_{m}").replace("\n\t", "\n"), "status_desc")
                self.assertIn(f"desc = je_space_race_{m}_status", status)
                self.assertIn(f"trigger = {{ NOT = {{ has_journal_entry = je_space_race_{m} }} }}", status)
                # Every line is for the inactive entry: the frozen one (a
                # milestone below major power, 2026-12-18) and the plain one.
                lines = status.count("triggered_desc")
                self.assertEqual(lines, status.count(f"NOT = {{ has_journal_entry = je_space_race_{m} }}"))
                self.assertLessEqual(lines, 2)


class RootTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)

    def test_every_root_is_gated_on_the_active_entry(self):
        names = re.findall(r'name = "(widget_je_space_race_\w+)"', self.gui)
        expected = {f"widget_je_space_race_{m}_overview" for m in ALL}
        expected |= {f"widget_je_space_race_{m}" for m in CONTROLLED}
        self.assertNotIn("widget_je_space_race_reference", self.gui + _read(JE))
        self.assertEqual(set(names), expected)
        self.assertEqual(len(names), len(expected))
        for name in names:
            head = _root(self.gui, name).split("\n\n")[0]  # the root's own properties
            self.assertIn('visible = "[JournalEntry.IsActive]"', head, name)
            # round 2: fixed-width roots, never content-sized wrappers centred in the panel
            self.assertIn("minimumsize = { 520 -1 }", head, name)

    def test_composers_and_number_columns_are_fixed_width(self):
        for composer in ("te_sr_overview_milestone", "te_sr_overview_transit",
                         "te_sr_status_sections"):
            self.assertIn("minimumsize = { 520 -1 }", _type_body(self.gui, composer).split("\n\n")[0], composer)
        bar = _type_body(self.gui, "te_sr_ov_bar_row")
        # round 3: the label column fits "Next Colony" (test_space_race_labels.py)
        for width in (110, 210):
            self.assertIn(f"minimumsize = {{ {width} -1 }}\n\t\t\tmaximumsize = {{ {width} -1 }}", bar)
        self.assertIn("size = { 140 18 }", bar)
        self.assertIn("spacing = 8", bar)  # 110 + 140 + 210 + 2 × 8 = 476, inside the 480 column

    def test_each_root_reads_only_its_own_milestone(self):
        for m in CONTROLLED:
            for name in (f"widget_je_space_race_{m}_overview", f"widget_je_space_race_{m}"):
                with self.subTest(root=name):
                    root = _root(self.gui, name)
                    self.assertIn(f"datacontext = \"[GetScriptedGui('sr_milestone_{m}_sgui')]\"", root)
                    self.assertEqual(_milestones_named(root), {m})

    def test_each_root_lists_its_own_rivals(self):
        """Audit SPC-9: Rivals is a datamodel of the milestone's own list, so
        the "+N more" scripted GUI went."""
        self.assertNotIn("sr_rivals_sgui", _read(SGUIS))
        for m in CONTROLLED:
            with self.subTest(milestone=m):
                root = _root(self.gui, f"widget_je_space_race_{m}")
                lists = set(re.findall(r"GetList\('sr_rivals_list_(\w+)'\)", root))
                self.assertEqual(lists, {m})

    def test_the_first_line_left_the_rivals_list(self):
        """The overview's First cell carries it; the list names participants only."""
        self.assertNotIn("sr_rivals_line_base", _read(SGUIS))
        first = _type_body(self.gui, "te_sr_ov_first")
        for key in ("sr_rivals_first_open", "sr_rivals_first_claimed"):
            self.assertIn(f'tooltip = "{key}"', first)
        for m in RACING:
            overview = _root(self.gui, f"widget_je_space_race_{m}_overview")
            self.assertIn(f"sr_disp_first_claimed_{m}", overview)
        self.assertNotIn("te_sr_ov_first", _root(self.gui, "widget_je_space_race_solar_colonization_overview"))


class FlagTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _read(GUI)

    def test_section_flags_say_their_default(self):
        flags = set(re.findall(r"GetVariableSystem\.Toggle\('(\w+)'\)", self.text))
        # two live sections per milestone; solar colonization's Colony Fleets,
        # Solar System and its "show all" toggle, Colonies (audit SPC-5: one
        # table for what Our Colonies, Settlers, Colony Modules, Colony
        # Autonomy and Colony Defences showed); the Space Race tab's Space
        # Powers and Orbit; and under Full Colonies Space Command, Space Fleets
        # and Locations (slice 6); and the colony target popup's "show all"
        # (UI pass design § 5); and the colonies another country holds
        # (National Info, te_sr_sec_colonies_brief). How the Space Race Works
        # and How Solar Colonization Works have none: they are the Help page.
        self.assertEqual(len(flags), 2 * len(CONTROLLED) + 11)
        for f in flags:
            self.assertRegex(f, r"^sr_panel_\w+_(open|closed)$", f"section flag {f} does not say its default")
            negated = len(re.findall(rf"Not\(\s*GetVariableSystem\.Exists\('{f}'\)\s*\)", self.text))
            total = len(re.findall(rf"GetVariableSystem\.Exists\('{f}'\)", self.text))
            bare = total - negated
            if f.endswith("_closed"):   # shown unless closed: one bare (show-more), the rest negated
                self.assertEqual(bare, 1, f)
                self.assertGreaterEqual(negated, 2, f)
            else:                        # shown only when opened: one negated (show-more)
                self.assertEqual(negated, 1, f)
                self.assertGreaterEqual(bare, 2, f)

    def test_live_sections_open_and_how_it_works_the_help_page(self):
        for m in CONTROLLED:
            root = _root(self.text, f"widget_je_space_race_{m}")
            self.assertIn(f"'sr_panel_control_{m}_closed'", root)
            self.assertIn(f"'sr_panel_rivals_{m}_closed'", root)
        self.assertIn("Toggle('sr_panel_colonies_closed')", _type_body(self.text, "te_sr_sec_colonies"))
        # How the Space Race Works and How Solar Colonization Works are the
        # Help page alone (te_space_race_help_popup, on te_popup =
        # help_space_race), which the "?" on each overview and in the tab's
        # header opens: both link sections and the reference composer are gone
        # (test_te_help_pages.py)
        for gone in ("te_sr_sec_how", "te_sr_reference_sections", "sr_panel_how_open", "sr_panel_how_colonies_open"):
            self.assertNotIn(gone, self.text, gone)

    def test_no_old_flag_survives(self):
        for f in OLD_FLAGS:
            self.assertNotRegex(self.text, rf"'{f}'", f)


class GatingTest(unittest.TestCase):
    """What only matters while a programme runs is shown only then: solar
    colonization stays open, controls hidden, once every world is claimed or
    its production method is off."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)

    def test_controls_and_figures_follow_the_scripted_gui(self):
        control = _type_body(self.gui, "te_sr_sec_control")
        # the controls' container, the Safe button's own binding, the two table
        # rows and the margined heading
        self.assertEqual(control.count(f'visible = "[{IS_SHOWN_OP0}]"'), 5)
        self.assertEqual(control.count(f'visible = "[Not( {IS_SHOWN_OP0} )]"'), 1)
        for op in range(5):  # 4 is Standard (round 2)
            self.assertIn(f"MakeScopeValue( '(CFixedPoint){op}' ) ).End )]\"", control)
        self.assertEqual(control.count("Concatenate( ScriptedGui.IsValidTooltip("), 5)

    def test_overview_risk_and_progress_follow_the_scripted_gui(self):
        body = _type_body(self.gui, "te_sr_overview_milestone")
        # row 1 while running (the state cells and the risk cell) and the progress row
        self.assertEqual(body.count(f'visible = "[{OV_SHOWN_OP0}]"'), 2)
        self.assertEqual(body.count(f'visible = "[Not( {OV_SHOWN_OP0} )]"'), 1)  # row 1 while idle
        self.assertNotIn("JournalEntry", body)

    def test_row_1_is_two_rows_of_fixed_contents(self):
        # One row, 318 idle and 480 running, was centred at its first width and
        # ran past the 480 column when a programme resumed with the panel open
        # (gui_modding_guide.md gotcha #43). Now a running row and an idle row,
        # each gated whole, each one width: every group in it shows one cell.
        tree = gui_tree.parse(self.gui)
        types = {n.name: n for n in tree.walk() if n.kind == "type"}
        cell = gui_tree.size(types["te_sr_ov_icon_label"])[0]
        panel = next(c for c in gui_tree.widgets(types["te_sr_overview_milestone"]) if c.kind == "te_sr_panel")
        running, idle = gui_tree.widgets(panel)[:2]
        gate = [(row.prop("visible") or gui_tree.Prop("visible", "", 0, True)).value for row in (running, idle)]
        self.assertEqual(gate, [f"[{OV_SHOWN_OP0}]", f"[Not( {OV_SHOWN_OP0} )]"])
        for row in (running, idle):
            self.assertEqual((row.prop("direction").value, row.prop("parentanchor").value), ("horizontal", "hcenter"))
            self.assertEqual([(c.kind, c.name) for c in row.children if c.kind == "block"], [("block", "sr_third_cells")])
        state, risk = gui_tree.widgets(running)
        for group, prefix in ((state, "sr_status_"), (risk, "sr_risk_")):
            with self.subTest(group=prefix):
                self.assertIsNone(group.prop("visible"))
                cells = gui_tree.widgets(group)
                self.assertTrue(cells)
                for c in cells:
                    self.assertEqual(c.kind, "te_sr_ov_icon_label")
                    self.assertIsNone(c.prop("visible"))
                    self.assertTrue(any(b.kind == "block" and b.name.startswith(prefix) for b in c.children))
        ((idle_kind, idle_gate),) = [(c.kind, c.prop("visible")) for c in gui_tree.widgets(idle)]
        self.assertEqual((idle_kind, idle_gate), ("te_sr_ov_icon_label", None))
        spacing = int(running.prop("spacing").value)
        self.assertEqual(3 * cell + 2 * spacing, 480)
        self.assertEqual(2 * cell + spacing, 318)

    def test_state_cells_cover_every_code(self):
        for m in CONTROLLED:
            root = _root(self.gui, f"widget_je_space_race_{m}_overview")
            sv = f"ScriptValue('sr_disp_status_{m}')"
            self.assertIn(f"LessThanOrEqualTo_CFixedPoint( Country.MakeScope.{sv}, '(CFixedPoint)1' )", root)
            for code in (2, 3):
                self.assertIn(f"EqualTo_CFixedPoint( Country.MakeScope.{sv}, '(CFixedPoint){code}' )", root)
            # Code 4, shielded, went with the post-setback cooldown (2026-10-31).
            self.assertNotIn(f"EqualTo_CFixedPoint( Country.MakeScope.{sv}, '(CFixedPoint)4' )", root)
            risk = f"ScriptValue('sr_risk_shown_{m}')"
            self.assertIn(f"NotEqualTo_CFixedPoint( Country.MakeScope.{risk}, '(CFixedPoint)0' )", root)
            self.assertIn(f"[EqualTo_CFixedPoint( Country.MakeScope.{risk}, '(CFixedPoint)0' )]", root)


def _colony_sites():
    """[(event number, [the two specializations it grants])] in event order."""
    text = _read(COLONY_EVENTS)
    parts = re.split(r"\n(space_race_colony_events\.(\d+)) = \{", text)
    return [(int(parts[i + 1]), re.findall(r"\bsr_site_choose_spec = \{ MOD = (\w+) ", parts[i + 2]))
            for i in range(1, len(parts), 3)]


class ColoniesTest(unittest.TestCase):
    """The Colonies table of the solar colonization panel (audit SPC-5, SPC-19):
    one generated row per world, shown while ours, its views' cells reading its
    own values, and the name's hover its held specializations' effects."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.rows_file = _read(SITES_ROWS)
        cls.values = _read(DISPLAY)
        cls.sites = _colony_sites()
        cls.section = _type_body(cls.gui, "te_sr_sec_colonies")
        cls.mods = [m for _, ms in cls.sites for m in ms]
        rows = cls.rows_file[cls.rows_file.index("type te_sr_colony_rows = flowcontainer {"):]
        cls.rows = rows[:rows.index("\ttype ", 1)]
        cls.loc = {}
        for path in glob.glob(os.path.join(LOC_DIR, "**", "*.yml"), recursive=True):
            cls.loc.update(re.findall(r'^ ([\w.]+):\d* "(.*)"\s*$', _read(path), re.M))

    def _row_of(self, world):
        for row in self.rows.split("te_sr_colony_row = {")[1:]:
            if f'text = "sr_site_name_{world}"' in row:
                return row
        raise AssertionError(f"no colony row for {world}")

    def test_every_specialization_is_an_event_option_and_a_modifier(self):
        self.assertEqual(len(self.sites), 45)
        self.assertTrue(all(len(ms) == 2 for _, ms in self.sites))
        static = re.findall(r"(?m)^(sr_colony_\w+) = \{", _read(COLONY_MODIFIERS))
        self.assertEqual(sorted(self.mods), sorted(static), "a colony modifier no event grants, or the reverse")

    def test_one_generated_row_per_world(self):
        """The rows are the generator's (SPC-19): every world once, in the
        panel's order, so a new world can't go missing."""
        names = re.findall(r'text = "sr_site_name_(\w+)"', self.rows)
        self.assertEqual(len(names), 45)
        self.assertEqual(len(set(names)), 45)
        self.assertIn("te_sr_colony_rows = {}", self.section)

    def test_a_row_reads_its_own_held_record(self):
        """The name's hover names the world's two specializations, each shown
        while its sr_disp_colony_<spec> reads 1, which reads <modifier>_held."""
        for _, mods in self.sites:
            sxs = [m[len("sr_colony_"):] for m in mods]
            world = None
            for row in self.rows.split("te_sr_colony_row = {")[1:]:
                tt = re.search(r'tooltip = "je_space_race_widget_colony_site_tt_(\w+)"', row).group(1)
                hover = self.loc[f"je_space_race_widget_colony_site_tt_{tt}"]
                if all(f"'je_space_race_widget_colony_{sx}_tt'" in hover for sx in sxs):
                    world = tt
            self.assertIsNotNone(world, f"no row's hover names {mods}")
            hover = self.loc[f"je_space_race_widget_colony_site_tt_{world}"]
            for mod, sx in zip(mods, sxs):
                with self.subTest(modifier=mod):
                    self.assertIn(f"ScriptValue('sr_disp_colony_{sx}'), '(CFixedPoint)1' ), 'je_space_race_widget_colony_{sx}_tt'", hover)
                    body = _strip_comments(_block(self.values, f"sr_disp_colony_{sx}"))
                    self.assertRegex(body, rf"limit = \{{ has_variable = {mod}_held \}} value = 1")
                    self.assertEqual(self.loc[f"je_space_race_widget_colony_{sx}_tt"],
                                     f"#header ${mod}$#!\\n[GetStaticModifier('{mod}').GetDesc]")

    def test_colonies_held_counts_worlds_not_specializations(self):
        """A module raises a world's second specialization too, so both of its
        <modifier>_held records can be set; summing the 80 per-specialization
        values read "41 of 40 held" (#2054). The figure the overview's Colonies
        cell, Colonies Held and the Colonies window's count read adds 1 for each
        world where either of its two is held, so it can't pass
        sr_sites_world_count."""
        self.assertNotRegex(self.values, r"(?m)^sr_disp_colonies_held = \{",
                            "a hand-written copy would shadow or be dropped for the generated one")
        held = _strip_comments(_block(_read(SITES_DISPLAY), "sr_disp_colonies_held"))
        self.assertNotIn("sr_disp_colony_", held, "the figure must not sum specializations")
        worlds = re.findall(r"limit = \{ OR = \{ has_variable = (\w+)_held has_variable = (\w+)_held \} \} add = 1", held)
        self.assertEqual(len(re.findall(r"add = ", held)), len(worlds), "a term that is not one world's")
        self.assertEqual(worlds, [gss.spec_modifiers(s) for s in gss.SITES], "one term a world, in the table's order")
        self.assertEqual(len(worlds), 45)
        # the two each world reads are the two the events grant
        self.assertEqual(sorted(m for pair in worlds for m in pair), sorted(self.mods))

    def test_the_section_is_solar_colonizations_alone(self):
        self.assertEqual(len(re.findall(r"te_sr_sec_colonies = \{\}", self.gui)), 1)
        self.assertIn("te_sr_sec_colonies = {}", _status_with_tabs(self.gui, "solar_colonization"))
        for m in ALL:
            if m != "solar_colonization" and m != "interstellar_results":
                self.assertNotIn("te_sr_sec_colonies", _type_body(self.gui, f"te_sr_{m}_status"), m)

    def test_the_colonization_panel_order(self):
        """Colony Fleets, Colonies, Space Command, Space Fleets, then Solar
        System (moved down by the owner, 2026-10-31); the old per-aspect
        sections are gone (SPC-5), and How Solar Colonization Works is the
        Help page."""
        status = _status_with_tabs(self.gui, "solar_colonization")
        self.assertIn("direction = vertical", status.split("\n\n")[0])
        # Across the tabs (UI pass design § 11), Mission Control's own launch
        # windows aside.
        self.assertEqual([s for s in re.findall(r"^\t+(te_sr_sec_\w+) = \{\}", status, re.M) if s != "te_sr_sec_windows"],
                         ["te_sr_sec_colony_fleets", "te_sr_sec_space_command", "te_sr_sec_space_fleets",
                          "te_sr_sec_colonies", "te_sr_sec_solar_system"])
        self.assertLess(status.index("te_sr_status_sections = {"), status.index("te_sr_sec_colony_fleets = {}"))
        for gone in ("te_sr_sec_settlers", "te_sr_sec_modules", "te_sr_sec_autonomy", "te_sr_sec_colony_defences",
                     "te_sr_settler_row", "te_sr_module_row", "te_sr_autonomy_row", "te_sr_defence_row"):
            self.assertNotIn(gone, self.gui + self.rows_file + _read(FLEETS_ROWS), gone)
        # not behind the controls' is_shown: a finished programme still lists its colonies
        self.assertNotIn("ScriptedGui.IsShown", self.section)
        self.assertIn('visible = "[JournalEntry.IsActive]"', self.section.split("\n\n")[0])

    def test_the_view_switch(self):
        """Five views (Defenses under Full Colonies only, Bases with In-Situ
        Resource Utilization), picked by GetVariableSystem's sr_colony_view;
        the switch's button for the view shown is greyed. Each view's section
        items, heads and row cells are gated on the same test."""
        views = {"people": "GetVariableSystem.Clear('sr_colony_view')",
                 "modules": "GetVariableSystem.Set('sr_colony_view', 'modules')",
                 "autonomy": "GetVariableSystem.Set('sr_colony_view', 'autonomy')",
                 "defences": "GetVariableSystem.Set('sr_colony_view', 'defences')",
                 "bases": "GetVariableSystem.Set('sr_colony_view', 'bases')"}
        for view, onclick in views.items():
            with self.subTest(view=view):
                self.assertIn(f'onclick = "[{onclick}]"', self.section)
                self.assertIn(f'text = "je_space_race_widget_cv_{view}"', self.section)
        row = _type_body(self.gui, "te_sr_colony_row")
        head = _type_body(self.gui, "te_sr_colony_head_row")
        for view in ("modules", "autonomy", "defences"):
            test = f"GetVariableSystem.HasValue('sr_colony_view', '{view}')"
            # line 1's part and line 2's cells; the heads; the switch and the
            # section's own items
            self.assertGreaterEqual(row.count(test), 2, view)
            self.assertGreaterEqual(head.count(test), 1, view)
        # the People view is the default: no value, or one the rule doesn't offer
        self.assertIn("Not( Or( GetVariableSystem.HasValue('sr_colony_view', 'modules')", row)
        self.assertIn("ScriptValue('sr_disp_colonies_full')", self.section)
        # Bases: line 1's part and the lines under it, the section's items; and
        # every People test leaves it out, as it does the others
        bases = ("And( EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_ebase_shown'), "
                 "'(CFixedPoint)1' ), GetVariableSystem.HasValue('sr_colony_view', 'bases') )")
        self.assertGreaterEqual(row.count(bases), 2)
        self.assertIn(bases, self.section)
        people = re.findall(r"Not\( Or\( GetVariableSystem\.HasValue\('sr_colony_view', 'modules'\).*?\]\"", self.gui)
        self.assertEqual(len(people), 5)   # the row's button and line, the heads, the switch, the section
        for test in people:
            self.assertIn(bases, test)
        # five buttons in the 480 column
        button = _type_body(self.gui, "te_sr_colony_view_button")
        width = int(re.search(r"size = \{ (\d+) 28 \}", button).group(1))
        self.assertLessEqual(5 * width + 4 * 4, 480)

    def test_a_row_reads_its_own_world(self):
        for site in gss.panel_order():
            k = site.key
            row = self._row_of(k)
            with self.subTest(world=k):
                self.assertIn(f"ScriptValue('sr_disp_site_{k}')", row)
                self.assertIn(f"ScriptValue('sr_disp_def_{k}')", row)   # Defenses: ours, occupied too
                self.assertIn(f"ScriptValue('sr_disp_site_pop_{k}')", row)
                self.assertIn(f"ScriptValue('sr_disp_site_aut_{k}')", row)
                self.assertIn(f"ScriptValue('sr_disp_def_integrity_{k}')", row)
                self.assertIn(f'tooltip = "je_space_race_widget_autonomy_drift_tt_{k}"', row)
                self.assertEqual(set(re.findall(r"AddScope\( 'site', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \)", row)),
                                 {str(site.index)})
                for slot, mod in zip(("a", "b"), gss.spec_modifiers(site)):
                    self.assertIn(f'tooltip = "je_space_race_widget_colony_{mod[len("sr_colony_"):]}_tt"', row)

    def test_a_row_s_bases_parts(self):
        """The Bases view (ground types design § 9.1): every colony row carries
        its own site's ground type and grade, its levels, profit and output a
        level, and − and + on sr_ebase_assign_sgui with its own place index,
        a click 5 levels and a right-click 25 (ops 1 to 4)."""
        import ebase_ground as eg
        for site in gss.panel_order():
            k = site.key
            row = self._row_of(k)
            with self.subTest(world=k):
                self.assertRegex(row, rf'blockoverride "eb_ground" \{{\s*text = "sr_ground_{eg.GROUND[k]}"')
                self.assertIn(f'tooltip = "je_space_race_widget_bases_tt_{k}"', row)
                grade = f"{site.ebase_grade:+d}%".replace("-", "\u2212")
                self.assertRegex(row, rf'blockoverride "eb_grade" \{{\s*raw_text = "{re.escape(grade)}"')
                # the not-serving line only while some of its levels work elsewhere
                away = re.search(r'blockoverride "eb_away_visible" \{\s*visible = "([^"]*)"', row).group(1)
                self.assertIn(f"ScriptValue('sr_disp_eb_away_{k}'), '(CFixedPoint)0' )", away)
                for value in (f"sr_disp_eb_at_{k}", f"sr_disp_site_ebase_room_{k}", f"sr_disp_eb_target_{k}",
                              f"sr_disp_eb_arrow_{k}", f"sr_disp_eb_profit_{k}", f"sr_disp_eb_serve_{k}",
                              f"sr_disp_eb_away_{k}", *(f"sr_disp_eb_out_{k}_{g}" for g in eg.GOODS)):
                    self.assertIn(f"ScriptValue('{value}')", row)
                for block, (click, right) in (("eb_plus", (1, 3)), ("eb_minus", (2, 4))):
                    body = re.search(rf'blockoverride "{block}" \{{(.*?)\n\t\t\t\}}', row, re.S).group(1)
                    calls = re.findall(r"GetScriptedGui\('(\w+)'\)\.(\w+)\( GuiScope\.SetRoot\( JournalEntry\.GetCountry"
                                       r"\.MakeScope \)\.AddScope\( 'site', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)"
                                       r"\.AddScope\( 'op', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)\.End \)", body)
                    self.assertEqual({c[0] for c in calls}, {"sr_ebase_assign_sgui"})
                    self.assertEqual({c[2] for c in calls}, {str(eg.PLACES.index(k))})
                    self.assertEqual(eg.PLACES.index(k), site.index)
                    self.assertEqual({(c[1], int(c[3])) for c in calls},
                                     {("IsValid", click), ("Execute", click), ("Execute", right),
                                      ("IsValidTooltip", click), ("ExecuteTooltip", click)})
                    self.assertRegex(body, rf"onrightclick = \"\[GetScriptedGui\('sr_ebase_assign_sgui'\)\.Execute\("
                                           rf"[^\n]*'\(CFixedPoint\){right}' \) \)\.End \)\]\"")

    def test_the_near_earth_row_is_place_0(self):
        """The near-Earth asteroids' box (place 0) above the colonies' rows,
        shown with Asteroid Mining: its buttons address place 0, its ground is
        Mixed, and it never reads a blockade."""
        rows = self.rows_file[self.rows_file.index("type te_sr_eb_near_earth_row = flowcontainer {"):]
        box = rows[:rows.index("\ttype ", 1)]
        self.assertIn("te_sr_eb_near_earth_box = {", box)
        self.assertEqual(set(re.findall(r"AddScope\( 'site', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \)", box)), {"0"})
        self.assertRegex(box, r'blockoverride "eb_ground" \{\s*text = "sr_ground_mixed"')
        self.assertRegex(box, r'blockoverride "eb_away_visible" \{\s*visible = no')
        self.assertIn("ScriptValue('sr_disp_eb_room_near_earth')", box)
        self.assertNotIn("sr_disp_eb_serve_", box)
        self.assertIn("te_sr_eb_near_earth_row = {", self.section)
        self.assertIn('text = "sr_site_name_near_earth"', _type_body(self.gui, "te_sr_eb_near_earth_box"))

    def test_bases_lists_every_held_colony(self):
        """Bases lists a held colony as Defenses does, occupied included, so a
        colony that doesn't serve us still shows why."""
        for site in gss.panel_order():
            k = site.key
            row = self._row_of(k)
            with self.subTest(world=k):
                visible = re.search(r'blockoverride "colony_visible" \{\s*visible = "([^"]*)"', row).group(1)
                held = visible[visible.index("Or( And( Or( "):]
                self.assertIn("GetVariableSystem.HasValue('sr_colony_view', 'bases')", held.split(f"sr_disp_def_{k}")[0])

    def test_the_checkbox(self):
        """Assign for the most profit: a checkbutton on sr_ebase_auto_sgui,
        ticked while sr_eb_manual is not set (sr_disp_eb_manual 0)."""
        box = re.search(r"checkbutton = \{(.*?)\n\t+\}", self.section, re.S).group(1)
        self.assertIn("using = check_button", box)
        self.assertIn("checked = \"[EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_eb_manual'), "
                      "'(CFixedPoint)0' )]\"", box)
        self.assertIn("onclick = \"[GetScriptedGui('sr_ebase_auto_sgui').Execute( GuiScope.SetRoot( "
                      "JournalEntry.GetCountry.MakeScope ).End )]\"", box)
        # sr_ebase_auto_sgui has no is_valid: nothing greys it, and the hover opens on
        # what the click does, not a blank break (final review, finding 12)
        self.assertNotIn("IsValidTooltip", box)
        self.assertNotIn("enabled = ", box)
        self.assertIn("ExecuteTooltip", box)
        self.assertIn('text = "je_space_race_widget_eb_auto"', self.section)

    def test_the_view_switch_is_a_fixed_slot(self):
        """The switch sits in a slot as wide as its five buttons, from the slot's
        left edge, so the Bases button appearing mid-game moves nothing (rule 8)."""
        start = self.section.index("### The view switch")
        slot = self.section[start:self.section.index("te_sr_colony_view_button = {", start)]
        width = int(re.search(r"size = \{ (\d+) \d+ \}", slot).group(1))
        button = int(re.search(r"size = \{ (\d+) 28 \}", _type_body(self.gui, "te_sr_colony_view_button")).group(1))
        self.assertEqual(width, 5 * button + 4 * 4)
        self.assertLessEqual(width, 480)
        self.assertIn("parentanchor = left|vcenter", slot)

    def test_unassigned_levels(self):
        """With the checkbox off, one row above the boxes says how many levels no
        site is assigned (finding 9): built and queued less the assignments. The
        player reads them as levels pending reassignment (owner, 2026-12-06): a
        built one still works at a site, so "unassigned" read as having none."""
        self.assertIn('text = "je_space_race_widget_eb_unassigned_label"', self.section)
        self.assertEqual(self.loc["je_space_race_widget_eb_unassigned_label"], "Levels pending reassignment")
        body = _block(self.values, "sr_disp_eb_unassigned")
        self.assertIn("sr_ebase_queued_levels", body)
        self.assertIn("subtract = sr_eb_assigned", body)
        self.assertIn("min = 0", body)

    def test_the_profit_of_a_level_past_the_room(self):
        """The Mines view says what a level past all of our room earns: one line in
        the Bases block, under the room and pending-reassignment rows and above the move area,
        always shown (a player weighs queuing past the room before any level is
        there). Its figure is sr_disp_eb_profit_over, its words say the grade the
        generator defines, and the hover names the same."""
        start = self.section.index('text = "je_space_race_widget_eb_unassigned_figure"')
        end = self.section.index("### What moves and why", start)
        between = self.section[start:end]
        self.assertEqual(between.count("te_sr_eb_total_row = {"), 1)
        line = between[between.index("te_sr_eb_total_row = {"):]
        self.assertNotIn("visible", line)
        self.assertIn('tooltip = "je_space_race_widget_eb_over_tt"', line)
        self.assertIn('text = "je_space_race_widget_eb_over_label"', line)
        self.assertIn('text = "je_space_race_widget_eb_over_profit"', line)
        grade = f"{gss.OVERFLOW_GRADE}%".replace("-", "−")
        self.assertEqual(self.loc["je_space_race_widget_eb_over_label"], f"Past Capacity ({grade})")
        self.assertTrue(self.loc["je_space_race_widget_eb_over_tt"].startswith("#header Past Capacity#!"))
        self.assertIn("ScriptValue('sr_disp_eb_profit_over')|K+=]", self.loc["je_space_race_widget_eb_over_profit"])
        self.assertTrue(self.loc["je_space_race_widget_eb_over_profit"].endswith(" a level"))
        self.assertIn(grade, self.loc["je_space_race_widget_eb_over_tt"])
        self.assertIn("sr_disp_eb_profit_over = {", _read(SITES_DISPLAY))

    def test_no_text_of_the_mines_view_says_unassigned(self):
        """The owner's terms (2026-12-06): levels no assignment takes are "pending
        reassignment", levels past all of the room "Past Capacity". Every loc value
        of the view, its hovers, the + tooltips and the place names reads so (the
        script's own names keep "unassigned")."""
        keys = [k for k in self.loc if k.startswith(("je_space_race_widget_eb_", "sr_ebase_assign_", "sr_eb_place_"))]
        self.assertGreater(len(keys), 40)
        for k in keys:
            with self.subTest(key=k):
                words = re.sub(r"\[[^\]]*\]", "", self.loc[k])   # not the script values a figure reads
                self.assertNotIn("unassigned", words.lower())
        for k in ("sr_eb_place_past_room", "sr_eb_place_past_room_short"):
            self.assertEqual(self.loc[k], "past capacity")

    def test_every_name_fits_its_row(self):
        row = _type_body(self.gui, "te_sr_colony_row")
        self.assertIn("size = { 180 24 }", row)
        self.assertIn("max_width = 180", row)
        for site in gss.SITES:
            with self.subTest(world=site.key):
                need = len(self.loc[f"sr_site_name_{site.key}"]) * 8.5 * 1.1  # the row font's budget
                self.assertLessEqual(need, 180, self.loc[f"sr_site_name_{site.key}"])

    def test_a_row_shows_the_icon_of_its_kind_of_world(self):
        """Ten kinds of world, not 45 icons: a row's icon follows its world."""
        kind_of = {w: k for k, ws in COLONY_KINDS.items() for w in ws}
        self.assertEqual((len(COLONY_KINDS), len(kind_of)), (10, 45))
        for site in gss.SITES:
            with self.subTest(world=site.key):
                self.assertRegex(self._row_of(site.key), rf'blockoverride "colony_icon" \{{\s*texture = '
                                                         rf'"{SR_ICONS}colony_{site.kind}\.dds"\s*\}}')

    def test_a_kind_of_world_sits_in_one_stage(self):
        kind_of = {w: k for k, ws in COLONY_KINDS.items() for w in ws}
        stage_of = {n: st for st, ns in COLONY_STAGES.items() for n in ns}
        stages = {}
        for n, mods in self.sites:
            for mod in mods:
                sx = mod[len("sr_colony_"):]
                kind = kind_of[next(w for w in kind_of if sx.startswith(w + "_"))]
                stages.setdefault(kind, set()).add(stage_of[n])
        self.assertEqual(set(stages), set(COLONY_KINDS))
        for kind, found in stages.items():
            with self.subTest(kind=kind):
                self.assertEqual(len(found), 1, f"{kind} spans stages {sorted(found)}")

    def test_each_world_has_its_hovers(self):
        """The Solar System name's hover (SPC-7: stage, both specializations,
        our transit and window) and the drift's own terms (SPC-15)."""
        for site in gss.SITES:
            k = site.key
            with self.subTest(world=k):
                ss = self.loc[f"je_space_race_widget_ss_site_tt_{k}"]
                for mod in gss.spec_modifiers(site):
                    # each specialization's name heads its own effects, indented
                    # beneath it, so the two lists can't run together
                    self.assertIn(f"#bold ${mod}$#!#indent_newline:3 \\n[GetStaticModifier('{mod}').GetDesc]#!", ss)
                self.assertIn(f"$je_space_race_widget_colonies_stage_{site.stage}$", ss)
                if site in gss.LUNAR:  # no transit to show: founded the month a fleet leaves
                    self.assertIn("founds its colony the month it leaves", ss)
                    self.assertNotIn("sr_transit_months_", ss)
                else:
                    self.assertIn(f"ScriptValue('sr_transit_months_{gss.transit_body(site)}')", ss)
                self.assertEqual(f"'sr_ss_window_line_{site.body}'" in ss, site.body is not None)
                drift = self.loc[f"je_space_race_widget_autonomy_drift_tt_{k}"]
                for term in (f"sr_disp_site_aut_drift_{k}", f"sr_disp_aut_people_{k}", f"sr_disp_aut_distance_{k}",
                             f"sr_disp_aut_nocontact_{k}", "sr_disp_aut_war", "sr_disp_aut_destroyed",
                             f"sr_disp_site_aut_status_{k}"):
                    self.assertIn(f"ScriptValue('{term}')", drift)
                self.assertIn("[concept_sr_colony_autonomy]", drift)
                # Owner, 2026-11-12 (#1620): under sr_free_colony_minimum people the
                # hover says first that the colony makes no demands, from the figure.
                unpeopled = (f"EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue("
                             f"'sr_disp_aut_unpeopled_{k}'), '(CFixedPoint)1' )")
                self.assertIn(f"[AddLocalizationIf( {unpeopled}, 'te_tt_newline' )]"
                              f"[AddLocalizationIf( {unpeopled}, 'sr_aut_line_unpeopled' )]", drift)
                self.assertLess(drift.index("sr_aut_line_unpeopled"), drift.index("• the pull of home"))

    def test_the_habitat_hover_reads_the_cap_and_the_share(self):
        """Colony people design §§ 4.3, 5: a world's Habitats hover gives its cap
        and what a Habitat holds there, from the world's own values, and names the
        five technologies that raise the share."""
        for site in gss.SITES:
            k = site.key
            with self.subTest(world=k):
                hover = self.loc[f"je_space_race_widget_habs_tt_{k}"]
                self.assertIn(f"#v {site.slots}#! here for the world's size", hover)
                self.assertIn(f"sr_disp_site_hab_share_{k}", hover)
                self.assertIn(f"sr_disp_site_hab_people_{k}", hover)
                self.assertIn(f"sr_disp_mod_next_hab_cost_{k}", hover)
                for tech in ("nuclear_thermal_propulsion", "orbital_manufacturing", "advanced_nanofabrication",
                             "space_colonization", "molecular_assemblers"):
                    self.assertIn(f"${tech}$", hover)
                self.assertNotIn(f"je_space_race_widget_slots_tt_{k}", self.loc)

    def test_the_drift_and_its_terms_are_colored_as_a_cost(self):
        """Colony management design § 4.1: more autonomy is the holder's loss, so
        the drift and every term in its hover, the conditional lines too, read
        signed with positive red (|=-2), never |+=2's positive green."""
        lines = sorted(k for k in self.loc if k.startswith("sr_aut_line_"))
        self.assertEqual(lines, ["sr_aut_line_agitation", "sr_aut_line_charter", "sr_aut_line_destroyed",
                                 "sr_aut_line_garrison", "sr_aut_line_nocontact", "sr_aut_line_sabotage",
                                 "sr_aut_line_unpeopled", "sr_aut_line_war"])
        for key in lines:
            with self.subTest(line=key):
                # the note on a colony too small for politics gives a count, not a term
                want = ["D"] if key == "sr_aut_line_unpeopled" else ["=-2"]
                self.assertEqual(re.findall(r"\|([^\]]*)\]", self.loc[key]), want)
        for site in gss.SITES:
            k = site.key
            drift = self.loc[f"je_space_race_widget_autonomy_drift_tt_{k}"]
            with self.subTest(world=k):
                self.assertEqual(set(re.findall(r"'(sr_aut_line_\w+)'", drift)), set(lines))
                # Every figure but the last line's level, where it settles.
                formats = re.findall(r"ScriptValue\('(\w+)'\)\|([^\]]*)\]", drift)
                self.assertEqual([f for v, f in formats if v != f"sr_disp_aut_target_{k}"],
                                 ["=-2"] * (len(formats) - 1))
                self.assertIn(f"ScriptValue('sr_disp_aut_target_{k}')|0]", drift)
                # Owner, 2026-12-04: the covert operations' terms show, unattributed;
                # agitation at every colony, sabotage and its people only where it strikes.
                def shown_by(value):
                    test = f"EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('{value}'), '(CFixedPoint)1' )"
                    return set(re.findall(rf"\[AddLocalizationIf\( {re.escape(test)}, '(\w+)' \)\]", drift))
                self.assertEqual(shown_by("sr_disp_aut_agitated"), {"te_tt_newline", "sr_aut_line_agitation"})
                self.assertEqual(shown_by(f"sr_disp_aut_sabotaged_{k}"),
                                 {"te_tt_newline", "sr_aut_line_sabotage", "sr_aut_note_sabotage"})

    def test_the_sabotage_note_names_no_one(self):
        """Owner, 2026-12-04: what an operation does shows, never who runs it."""
        for key in ("sr_aut_line_agitation", "sr_aut_line_sabotage", "sr_aut_note_sabotage"):
            with self.subTest(key=key):
                self.assertNotIn("GetName", self.loc[key])
                self.assertNotIn("iw_", self.loc[key])
        self.assertIn("ScriptValue('sr_disp_aut_sabotage_pct')|1]%", self.loc["sr_aut_note_sabotage"])

    def test_next_window_reads_the_moon_at_stage_0(self):
        """Lunar colonization 2b: at stage 0 the Next Window cell's third line
        names the Moon, which needs no window, not 'stage 0 of 5'."""
        cell = _enclosing(self.gui, 'tooltip = "je_space_race_widget_ovc_window_tt"', "te_banking_ov_cell = {")
        third = cell[cell.index('blockoverride "third_line"'):]
        stage = "GreaterThanOrEqualTo_CFixedPoint( Country.MakeScope.ScriptValue('sr_current_colonization_stage'), '(CFixedPoint)1' )"
        waits = "EqualTo_CFixedPoint( Country.MakeScope.ScriptValue('sr_disp_held_beyond_moon'), '(CFixedPoint)1' )"
        # and, the Moon full without our Mars Landing, why the bar holds (design § 4)
        self.assertEqual(re.findall(r'visible = "\[(.*)\]"\n\s*text = "(\w+)"', third),
                         [(f"And( {stage}, Not( {waits} ) )", "je_space_race_widget_ovc_window_fig"),
                          (f"And( {stage}, {waits} )", "je_space_race_widget_ovc_window_fig_mars"),
                          (f"Not( {stage} )", "je_space_race_widget_ovc_window_fig_moon")])
        self.assertEqual(self.loc["je_space_race_widget_ovc_window_fig_moon"], "the Moon")
        waits_value = _block(_read(DISPLAY), "sr_disp_held_beyond_moon")
        self.assertIn("NOT = { sr_colonization_beyond_moon = yes }", waits_value)
        self.assertIn("NOT = { sr_sites_lunar_open = yes }", waits_value)


class HowItWorksTest(unittest.TestCase):
    def test_explanations_live_in_how_the_space_race_works(self):
        gui = _read(GUI)
        how = _type_body(gui, "te_space_race_help_body")
        for key in HOW_KEYS:
            self.assertIn(f'"{key}"', how, key)
        # audit SPC-4: the colony sections' rules are How Solar Colonization
        # Works, on the same Help page under that name, after the Space Race's
        # own topics, which the "?" opens from every host. The rule's
        # topics are gated on the player, not an entry (test_te_help_pages.py).
        at = how.index('text = "je_space_race_widget_howc_header"')
        self.assertGreater(at, how.index(f'"{HOW_KEYS[-1]}"'))
        how_colonies = how[at:]
        for topic in ("fleets", "windows", "settlers", "modules", "bases", "autonomy", "space_command", "defences"):
            self.assertIn(f'"je_space_race_widget_howc_{topic}"', how_colonies, topic)
        for rule, n in (("sr_disp_colonies_contested", 8), ("sr_disp_colonies_full", 4)):
            self.assertEqual(how_colonies.count(f"GetPlayer.MakeScope.ScriptValue('{rule}')"), n, rule)
        for sec in ("te_sr_sec_control", "te_sr_sec_rivals", "te_sr_overview_milestone",
                    "te_sr_overview_transit", "te_sr_sec_colonies", "te_sr_sec_colony_fleets",
                    "te_sr_sec_solar_system", "te_sr_sec_space_command", "te_sr_sec_space_fleets",
                    "te_sr_colony_row", "te_sr_solar_colonization_overview"):
            body = _type_body(gui, sec)
            self.assertNotIn("te_sr_note", body, f"{sec} carries an explanation")
            for key in HOW_KEYS:
                self.assertNotIn(key, body, sec)

    def test_each_colony_topic_shows_under_its_rule(self):
        """Each Solar Colonization topic's heading and note carry its own
        colonies rule (or none), read on the player: swapping two topics'
        gates keeps the counts above but fails here."""
        rules = {"fleets": None, "windows": None, "settlers": "sr_disp_colonies_contested",
                 "modules": "sr_disp_colonies_contested", "bases": "sr_disp_colonies_contested",
                 "autonomy": "sr_disp_colonies_contested",
                 "space_command": "sr_disp_colonies_full", "defences": "sr_disp_colonies_full"}
        how = _strip_comments(_type_body(_read(GUI), "te_space_race_help_body"))
        gates = {}
        for kind, name, inner in _children(how):
            m = re.search(r'text = "je_space_race_widget_howc_(\w+)"', inner) if kind == "widget" else None
            if m and m.group(1) != "header":
                gate = re.search(r'visible = "(.*)"', inner)
                gates[m.group(1)] = gate.group(1) if gate else None
        expected = {}
        for topic, rule in rules.items():
            shown = None if rule is None else f"[EqualTo_CFixedPoint( GetPlayer.MakeScope.ScriptValue('{rule}'), '(CFixedPoint)1' )]"
            expected[f"sub_{topic}"] = expected[topic] = shown
        self.assertEqual(gates, expected)

    def test_the_old_long_labels_are_gone(self):
        """The funding label's "(each level draws on innovation)" is in the concept
        and in How the Space Race Works; the labels are concepts."""
        self.assertEqual(_loc("je_space_race_widget_approach_label"), "[concept_sr_approach]")
        self.assertEqual(_loc("je_space_race_widget_funding_label"), "[Concept('concept_sr_funding','Funding')]")
        concepts = _read(CONCEPTS)
        for c in ("concept_sr_approach", "concept_sr_funding", "concept_sr_setback_risk"):
            self.assertRegex(concepts, rf"(?m)^{c} = \{{\}}", c)
            self.assertTrue(_loc(c) and _loc(f"{c}_desc"), c)


class NoUnderlineTest(unittest.TestCase):
    """Style guide rule 3 (owner, 2026-10-30): as in vanilla, a hover's label
    or figure is not underlined. The Space Race panel underlined nearly every
    hover under the rule of 2026-10-27; only a word inside running text may
    open its own tooltip, through a concept link or the inline
    #tooltippable;tooltip: form."""

    FILES = (GUI, os.path.join(REPO, "gui", "sr_launch_window_widgets.gui"),
             os.path.join(REPO, "gui", "journal_entry_widgets", "sr_sites_generated_rows.gui"),
             os.path.join(REPO, "gui", "journal_entry_widgets", "sr_fleets_generated_rows.gui"))

    def test_no_widget_underlines_its_text(self):
        for path in self.FILES:
            with self.subTest(file=os.path.basename(path)):
                text = re.sub(r"#[^\n]*", "", _read(path).replace("#tooltippable", "@TT@"))
                self.assertNotIn("@TT@", text)

    def test_no_panel_text_wraps_itself_in_an_underline(self):
        keys = [k for k in _all_loc() if re.match(r"(je_space_race|sr_|te_sr)", k)]
        self.assertGreater(len(keys), 500)
        for key in keys:
            with self.subTest(key=key):
                self.assertNotRegex(_all_loc()[key], r"#tooltippable(?!;tooltip:)")


class ProgrammeRowTest(unittest.TestCase):
    def test_eight_icons_in_journal_order(self):
        row = _type_body(_read(GUI), "te_sr_ov_programme")
        found = re.findall(r"\bte_sr_ov_prog_cell(_interstellar)? = \{", row)
        cells = re.split(r"\bte_sr_ov_prog_cell(?:_interstellar)? = \{", row)[1:]
        names = []
        for suffix, cell in zip(found, cells):
            if suffix:
                self.assertTrue(cell.lstrip().startswith("}"), "the interstellar cell takes no overrides")
                names.append("interstellar")
            else:
                # the player's words, or a neutral twin for another country
                # (I3); solar colonization's says nothing of who was first
                m = re.search(r"tooltip = \"\[SelectLocalization\( Country\.IsLocalPlayer, "
                              r"'je_space_race_widget_prog_(\w+)', 'je_space_race_widget_prog_\1_ni' \)\]\"", cell)
                m = m or re.search(r'tooltip = "je_space_race_widget_prog_(solar_colonization)"', cell)
                names.append(m.group(1))
        self.assertEqual(names, ROW)
        for m, cell in zip(names, cells):
            if m == "interstellar":
                continue
            with self.subTest(milestone=m):
                self.assertIn(f'texture = "gfx/interface/icons/event_icons/je_space_race_{m}.dds"', cell)
                self.assertEqual(_milestones_named(cell), {m})
                self.assertIn(f"ScriptValue('sr_disp_prog_{m}')", cell)
                self.assertEqual('blockoverride "first"' in cell, m in FIRSTS)

    def test_the_row_fits_the_column(self):
        cell = re.search(r"size = \{ (\d+) \d+ \}", _type_body(_read(GUI), "te_sr_ov_prog_cell")).group(1)
        spacing = re.search(r"direction = horizontal\s+spacing = (\d+)",
                            _type_body(_read(GUI), "te_sr_ov_programme")).group(1)
        self.assertLessEqual(len(ROW) * int(cell) + (len(ROW) - 1) * int(spacing), 480)

    def test_the_textures_exist(self):
        tracked = subprocess.run(["git", "-C", REPO, "ls-files", "gfx/interface/icons/event_icons/"],
                                 capture_output=True, text=True, check=True).stdout.split()
        for m in ALL + RETIRED:
            self.assertIn(f"gfx/interface/icons/event_icons/je_space_race_{m}.dds", tracked)

    def test_every_entry_has_an_overview_that_draws_the_row(self):
        gui = _read(GUI)
        for composer in ("te_sr_overview_milestone", "te_sr_overview_transit"):
            self.assertIn("te_sr_ov_programme = {}", _type_body(gui, composer))


class ProgramEffectsTest(unittest.TestCase):
    """Program Effects (te_sr_program_effects; 2026-11-24 evaluation): the
    entry's modifiers under a ruled subheading, the Ongoing (scaling) icons,
    then the Timed rows; each group and the panel only with something in it;
    every milestone frame draws it in the shared strip's place."""

    @classmethod
    def setUpClass(cls):
        cls.body = _strip_comments(_type_body(_read(GUI), "te_sr_program_effects"))

    def test_heading_then_ongoing_then_timed(self):
        order = [self.body.index(s) for s in ('text = "je_space_race_widget_effects_header"',
                                              'text = "je_space_race_widget_effects_ongoing"',
                                              "datamodel = \"[JournalEntry.GetScalingModifiers]\"",
                                              'text = "je_space_race_widget_effects_timed"',
                                              "datamodel = \"[JournalEntry.GetTimedModifiers]\"")]
        self.assertEqual(order, sorted(order))
        self.assertIn("te_sr_subheader = {", self.body)
        for key in ("header", "ongoing", "timed"):
            with self.subTest(key=key):
                self.assertIn(f'tooltip = "je_space_race_widget_effects_{key}_tt"', self.body)
                self.assertTrue(_loc(f"je_space_race_widget_effects_{key}"))
                self.assertTrue(_loc(f"je_space_race_widget_effects_{key}_tt"))

    def test_each_group_draws_only_with_something_in_it(self):
        """A caption sits inside its own list's gate, never above an empty one
        (style guide § 8)."""
        for caption, model in (("ongoing", "GetScalingModifiers"), ("timed", "GetTimedModifiers")):
            with self.subTest(group=caption):
                at = self.body.index(f'text = "je_space_race_widget_effects_{caption}"')
                gate = list(re.finditer(r'(?<![\w])visible = "[^"]*"', self.body[:at]))[-1].group()
                self.assertEqual(gate, f'visible = "[Not( IsDataModelEmpty( JournalEntry.{model} ) )]"')

    def test_it_fits_the_column(self):
        grid = re.search(r"spacing = (\d+)\s+wrap_count = (\d+)\s+datamodel = \"\[JournalEntry\.GetScalingModifiers\]\"",
                         self.body)
        spacing, per_row = int(grid.group(1)), int(grid.group(2))
        icon = int(re.search(r"size = \{ (\d+) \1 \}", self.body[grid.end():]).group(1))
        self.assertLessEqual(per_row * icon + (per_row - 1) * spacing, 480)
        timed = self.body[self.body.index('datamodel = "[JournalEntry.GetTimedModifiers]"'):]
        row_spacing = int(re.search(r"direction = horizontal\s+spacing = (\d+)", timed).group(1))
        cells = [int(re.search(r"size = \{ (\d+) 25 \}", timed).group(1))]
        cells += [int(w) for w in re.findall(r"minimumsize = \{ (\d+) -1 \}", timed)]
        self.assertEqual(sum(cells) + (len(cells) - 1) * row_spacing, 480)
        # the longest timed name script puts on a milestone's entry, at the row font, fits its cell
        name_cell = cells[1]
        self.assertLessEqual(len(_loc("sr_temporary_safety_review")) * 10.0 / 20 * 17 * 1.1, name_cell)

    def test_every_milestone_frame_draws_it_in_the_strips_place(self):
        generated = _read(os.path.join(REPO, "gui", "te_systems_window_generated.gui"))
        milestones = _type_body(generated, "te_sr_window_milestones")
        self.assertEqual(milestones.count("te_sr_program_effects = {}"), len(ALL))
        self.assertNotIn("te_je_modifier_strip", milestones)


class InterstellarCellTest(unittest.TestCase):
    """The Interstellar Probe and its wait for data: one cell, four states, each
    its own icon, texture and hover, never two at once (round 3)."""

    @classmethod
    def setUpClass(cls):
        cls.body = _type_body(_read(GUI), "te_sr_ov_prog_cell_interstellar")
        starts = [m.start() for m in re.finditer(r"(?m)^\t\ticon = \{", cls.body)]
        cls.icons = [cls.body[i:_close(cls.body, cls.body.index("{", i)) + 1] for i in starts]

    def test_four_states_and_the_flag(self):
        self.assertEqual(len(self.icons), 5)
        codes = []
        for n, icon in enumerate(self.icons[:4]):
            with self.subTest(state=n):
                visibles = re.findall(r'visible = "(.*)"', icon)
                self.assertEqual(len(visibles), 1, "one visible per widget")
                m = re.fullmatch(r"\[EqualTo_CFixedPoint\( Country\.MakeScope\."
                                 r"ScriptValue\('sr_disp_prog_interstellar'\), '\(CFixedPoint\)(\d)' \)\]",
                                 visibles[0])
                self.assertIsNotNone(m, visibles[0])
                codes.append(int(m.group(1)))
                self.assertIn(f"tooltip = \"[SelectLocalization( Country.IsLocalPlayer, "
                              f"'je_space_race_widget_prog_interstellar_{n}', "
                              f"'je_space_race_widget_prog_interstellar_{n}_ni' )]\"", icon)
                self.assertIn(f'texture = "{SR_ICONS}{INTERSTELLAR_STATES[n]}.dds"', icon)
                self.assertNotIn("alpha", icon, "the art carries the state; no state is faded")
        # Each state tests equality with a code of its own, so no two show at once.
        self.assertEqual(codes, [0, 1, 2, 3])
        flag = self.icons[4]
        self.assertIn("ScriptValue('sr_disp_prog_interstellar_probe'), '(CFixedPoint)4'", flag)
        self.assertIn("alwaystransparent = yes", flag)
        self.assertNotIn("tooltip", flag)

    def test_the_code_covers_every_state_once(self):
        body = _strip_comments(_block(_read(DISPLAY), "sr_disp_prog_interstellar"))
        self.assertRegex(body, r"^\s*value = 0")
        tests = re.findall(r"has_variable = (\w+) \} value = (\d)", body)
        self.assertEqual(tests, [("sr_interstellar_results_received", "3"), ("sr_probe_launched", "2"),
                                 ("sr_active_interstellar_probe", "1")])

    def test_the_flags_it_reads_are_set(self):
        script = "\n".join(_strip_comments(_read(p)) for sub in ("common", "events")
                           for p in glob.glob(os.path.join(REPO, sub, "**", "*.txt"), recursive=True))
        for flag in ("sr_interstellar_results_received", "sr_probe_launched", "sr_active_interstellar_probe"):
            self.assertRegex(script, rf"set_variable = \{{ name = {flag}\b", flag)

    def test_every_state_has_its_hover(self):
        for n in range(4):
            self.assertTrue(_loc(f"je_space_race_widget_prog_interstellar_{n}"))

    def test_every_state_has_a_row_in_the_icon_list(self):
        doc = _read(ICONS_DOC)
        for n, texture in INTERSTELLAR_STATES.items():
            with self.subTest(state=n):
                self.assertRegex(doc, rf"(?m)^\| {n} \| [^|]+\| [^|]+\| `{texture}\.dds` \|$")



# The furthest milestone a Space Powers row estimates, by code (sr_power_lead_code):
# je_space_race.txt's order, 5 (the retired Moon Base, #1407) unused.
LEAD = {1: "suborbital", 2: "orbital", 3: "moon_landing", 4: "probe", 6: "mars_landing",
        7: "interstellar_probe", 8: "solar_colonization"}
EFFECTS = os.path.join(REPO, "common", "scripted_effects", "space_race_effects.txt")
VALUES = os.path.join(REPO, "common", "script_values", "space_race_values.txt")
TRIGGERS = os.path.join(REPO, "common", "scripted_triggers", "space_race_triggers.txt")
ON_ACTIONS = os.path.join(REPO, "common", "on_actions", "space_race_on_actions.txt")


class SpacePowersTest(unittest.TestCase):
    """The Space Race tab's Space Powers (owner, 2026-10-25: see the AI rivals'
    progress with or without a milestone running): our row, then every other
    power, a datamodel of the list the monthly refresh fills (audit SPC-9)."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.section = _type_body(cls.gui, "te_sr_sec_powers")

    def test_our_row_then_the_list(self):
        rows = re.split(r"\bte_sr_power_row = \{", self.section)[1:]
        self.assertEqual(len(rows), 2)
        # The shown country's row reads Country (National Info); its exact
        # progress column is the player's own.
        self.assertIn('datacontext = "[Country.GetCapital]"', rows[0])
        self.assertRegex(rows[0], r"te_sr_power_lead_own = \{\s*using = te_own_country_only\s*\}")
        self.assertRegex(self.section, r'datamodel = "\[GetPlayer\.MakeScope\.GetList\(\'sr_powers_list\'\)\]"\s*'
                                       r'item = \{\s*te_sr_power_row = \{\s*datacontext = "\[Scope\.GetState\]"')
        self.assertIn("te_sr_power_lead_band = {}", rows[1])
        self.assertNotIn("row_visible", _type_body(self.gui, "te_sr_power_row"))
        self.assertNotIn("sr_powers_sgui", self.gui)
        self.assertNotIn("powers_more", self.section)
        # pending (the refresh has not run) and none still read the count
        self.assertIn("ScriptValue('sr_disp_power_total'), '(CFixedPoint)0' )", self.section)

    def test_the_refresh_fills_the_list(self):
        effects = _read(EFFECTS)
        refresh = _block(effects, "sr_powers_refresh")
        for m in LEAD.values():
            self.assertIn(f"sr_power_fuzz_base = {{ MILESTONE = {m}", refresh)
        self.assertLess(refresh.index("sr_powers_clear = yes"), refresh.index("ordered_country"))
        walk = refresh[refresh.index("ordered_country"):]
        for line in ("limit = { sr_is_space_power = yes }", "order_by = sr_power_rank_score", "min = 0",
                     "max = 40", "check_range_bounds = no",
                     "add_to_variable_list = { name = sr_powers_list target = scope:sr_power_capital }"):
            self.assertIn(line, walk)
        self.assertNotIn("sr_power_slot", effects)
        self.assertIn("NOT = { has_global_variable = sr_selfcheck_powers_list_done }", refresh)
        clear = _block(effects, "sr_powers_clear")
        self.assertIn("clear_variable_list = sr_powers_list", clear)
        self.assertIn("remove_variable = sr_power_total }", clear)
        # the eight slots from before SPC-9 went with vanilla 1.15 (#1407)
        for n in range(1, 9):
            self.assertNotRegex(effects, rf"\bsr_power_{n}\b")
        # players in the race, monthly
        pulse = _read(ON_ACTIONS)
        self.assertRegex(pulse, r"is_player = yes\s+sr_space_race_on = yes\s+sr_in_space_race = yes\s+\}\s+"
                                r"sr_powers_refresh = yes")
        listed = _block(_read(TRIGGERS), "sr_is_space_power")
        for cond in ("NOT = { THIS = ROOT }", "sr_in_space_race = yes", "exists = capital"):
            self.assertIn(cond, listed)

    def test_the_list_self_check(self):
        """TE_SELF_CHECK sr_powers_list: once a game, OK and BROKEN, with the
        count, and only when two or more powers can tell a walk from a pick."""
        check = _block(_read(EFFECTS), "sr_powers_refresh")
        self.assertIn("NOT = { has_global_variable = sr_selfcheck_powers_list_done }", check)
        self.assertIn("set_global_variable = { name = sr_selfcheck_powers_list_done value = yes }", check)
        self.assertIn("var:sr_power_total >= 2", check)
        self.assertIn('debug_log = "TE_SELF_CHECK OK sr_powers_list', check)
        self.assertIn('debug_log = "TE_SELF_CHECK BROKEN sr_powers_list', check)
        self.assertIn("docs/testing/space-race-playtest.md", check)

    def test_each_estimate_column_shows_one_text_per_code(self):
        for column, prefix in (("te_sr_power_lead_band", "je_space_race_widget_power_lead_"),
                               ("te_sr_power_lead_own", "je_space_race_widget_power_own_")):
            with self.subTest(column=column):
                body = _type_body(self.gui, column)
                found = re.findall(r"ScriptValue\('sr_disp_power_lead'\), '\(CFixedPoint\)(\d)' \)\]\"\s+"
                                   r"text = \"(\w+)\"", body)
                self.assertEqual(found, [("0", "je_space_race_widget_power_lead_none")]
                                 + [(str(c), prefix + m) for c, m in LEAD.items()])
        own = _type_body(self.gui, "te_sr_power_lead_own")
        for m in LEAD.values():
            self.assertIn(f"ScriptValue('sr_disp_progress_frac_{m}')", _loc(f"je_space_race_widget_power_own_{m}"))
            band = _loc(f"je_space_race_widget_power_lead_{m}")
            for end in ("lo", "hi"):
                self.assertIn(f"AddScope( 'sr_rival', State.GetCountry.MakeScope ).ScriptValue('sr_disp_rival_{end}_{m}')", band)
        self.assertNotIn("sr_disp_rival", own)

    def test_the_lead_code_follows_the_journal_order(self):
        body = _strip_comments(_block(_read(VALUES), "sr_power_lead_code"))
        found = re.findall(r"limit = \{ (?:has_variable = sr_active_(\w+)|sr_(solar_colonization)_running = yes) \} value = (\d)", body)
        self.assertEqual([(a or b, int(c)) for a, b, c in found],
                         list(reversed([(m, c) for c, m in LEAD.items()])))

    def test_eight_icons_in_journal_order(self):
        row = _type_body(self.gui, "te_sr_power_row")
        found = re.findall(r"\bte_sr_power_cell(_interstellar)? = \{", row)
        cells = re.split(r"\bte_sr_power_cell(?:_interstellar)? = \{", row)[1:]
        names = []
        for suffix, cell in zip(found, cells):
            if suffix:
                names.append("interstellar")
            else:
                names.append(re.search(r'tooltip = "je_space_race_widget_power_prog_(\w+)"', cell).group(1))
        self.assertEqual(names, ROW)
        for m, cell in zip(names, cells):
            if m == "interstellar":
                continue
            with self.subTest(milestone=m):
                self.assertIn(f'texture = "gfx/interface/icons/event_icons/je_space_race_{m}.dds"', cell)
                self.assertEqual(_milestones_named(cell), {m})
                self.assertIn(f"State.GetCountry.MakeScope.ScriptValue('sr_disp_prog_{m}')", cell)
                self.assertEqual('blockoverride "first"' in cell, m in FIRSTS)
        # 8 cells and their spacing, then the estimate column, inside the 480 row
        cell = int(re.search(r"size = \{ (\d+) \d+ \}", _type_body(self.gui, "te_sr_power_cell")).group(1))
        column = int(re.search(r"size = \{ (\d+) \d+ \}", _type_body(self.gui, "te_sr_power_lead_band")).group(1))
        spacing = int(re.search(r"direction = horizontal\s+spacing = (\d+)", row).group(1))
        self.assertLessEqual(len(ROW) * cell + len(ROW) * spacing + column, 480)

    def test_a_rows_hover_names_its_own_powers_state(self):
        """In the third person: a row says what its own power holds, never
        "another power got there first", which is the viewer's word."""
        custom = _read(CUSTOM_LOC)
        for m in [r for r in ROW if r != "interstellar"] + ["interstellar"]:
            with self.subTest(milestone=m):
                body = _block(custom, f"sr_power_prog_{m}")
                self.assertNotIn("sr_global_first", body)
                self.assertNotIn("sr_prog_state_taken", body)
                key = "je_space_race_widget_power_prog_" + m
                self.assertIn(f"State.GetCountry.GetCustom('sr_power_prog_{m}')", _loc(key))


class OrbitTest(unittest.TestCase):
    """The Space Race tab's Orbit section: debris and the anti-satellite strike,
    read on the player, so it shows with no journal entry behind it."""

    def test_rows_and_their_sources(self):
        body = _type_body(_read(GUI), "te_sr_sec_orbit")
        self.assertIn("te_sr_debris_row = {}", body)
        self.assertEqual(re.findall(r'text = "(?:\[SelectLocalization\( Country\.IsLocalPlayer, \')?'
                                    r'(je_space_race_widget_orbit_\w+_label)', body),
                         [f"je_space_race_widget_orbit_{r}_label" for r in ("satellites", "strikes", "moratorium", "strike")])
        # "Our Satellites" is the player's; another country's reads "Satellites" (I3)
        self.assertIn("text = \"[SelectLocalization( Country.IsLocalPlayer, 'je_space_race_widget_orbit_satellites_label', "
                      "'je_space_race_widget_orbit_satellites_ni_label' )]\"", body)
        self.assertNotIn("JournalEntry", body)

    def test_debris_shows_once_in_the_tab(self):
        """SPC-8 (owner, 2026-10-27): Mission Control's debris row sits in a
        block each milestone's status type passes up as "sr_debris", which the
        Space Race tab overrides empty (test_te_systems_window.py), so the tab
        shows debris once, in Orbit; the journal keeps it in Mission Control."""
        gui = _read(GUI)
        self.assertRegex(_type_body(gui, "te_sr_sec_control"),
                         r'block "control_debris" \{\s*te_sr_debris_row = \{\}\s*\}')
        self.assertRegex(_type_body(gui, "te_sr_status_sections"),
                         r'blockoverride "control_debris" \{\s*block "status_debris" \{\s*te_sr_debris_row = \{\}\s*\}\s*\}')
        for m in CONTROLLED:
            with self.subTest(milestone=m):
                if m == "solar_colonization":
                    # in its Mission Control part, which the status passes its sr_debris to (TabTest)
                    self.assertRegex(_type_body(gui, f"te_sr_{m}_mission"),
                                     r'blockoverride "status_debris" \{\s*block "sr_mission_debris" \{\s*te_sr_debris_row = \{\}\s*\}\s*\}')
                    self.assertRegex(_type_body(gui, f"te_sr_{m}_status"),
                                     r'blockoverride "sr_mission_debris" \{\s*block "sr_debris" \{\s*te_sr_debris_row = \{\}\s*\}\s*\}')
                    continue
                self.assertRegex(_type_body(gui, f"te_sr_{m}_status"),
                                 r'blockoverride "status_debris" \{\s*block "sr_debris" \{\s*te_sr_debris_row = \{\}\s*\}\s*\}')

    def test_the_debris_row_reads_the_player(self):
        """Mission Control's debris row is also the Orbit section's, outside
        any journal entry: every key it renders roots on the shown Country,
        which every mount supplies (gotcha #45), so National Info shows another
        country's."""
        for key in ("te_debris_row", "te_debris_row_tt", "te_debris_row_tt_cleaners",
                    "te_debris_row_tt_hazardous", "te_debris_row_tt_kessler"):
            with self.subTest(key=key):
                self.assertNotIn("JournalEntry", _loc(key))
                self.assertNotIn("GetPlayer", _loc(key))
                self.assertIn("Country.", _loc(key))

    def test_the_satellite_codes_match_the_hover(self):
        values = _read(os.path.join(REPO, "common", "script_values", "te_orbital_debris_values.txt"))
        body = _strip_comments(_block(values, "te_asat_disp_satellites"))
        self.assertEqual(re.findall(r"value = (\d)", body), ["0", "3", "2", "1"])
        hover = _loc("te_orbit_satellites_tt")
        for code, word in ((3, "disrupted"), (2, "cooldown"), (1, "exposed"), (0, "none")):
            self.assertIn(f"'(CFixedPoint){code}' ), 'te_orbit_satellites_tt_{word}' )", hover)
            self.assertTrue(_loc(f"te_orbit_satellites_tt_{word}"))

    def test_the_strike_records_who_struck_whom(self):
        effect = _read(os.path.join(REPO, "common", "scripted_effects", "te_orbital_debris_effects.txt"))
        strike = _block(effect, "te_asat_strike_effect")
        self.assertIn("set_global_variable = { name = te_asat_last_striker value = ROOT }", strike)
        self.assertIn("set_global_variable = { name = te_asat_last_target value = scope:te_asat_target }", strike)
        sguis = _read(os.path.join(REPO, "common", "scripted_guis", "te_orbital_debris_sguis.txt"))
        record = _block(sguis, "te_asat_record_sgui")
        for name in ("te_asat_last_striker", "te_asat_last_target"):
            self.assertIn(f"exists = global_var:{name}", record)
        # the readiness check is the action's own: what it asks of the striker
        ready = _block(sguis, "te_asat_strike_ready_sgui")
        action = _read(os.path.join(REPO, "common", "diplomatic_actions", "te_asat_strike_action.txt"))
        for cond in ("has_technology_researched = guided_missiles", "sr_has_space_program = yes"):
            self.assertIn(cond, ready)
            self.assertIn(cond, action)
        self.assertIn("te_asat_has_orbital_assets = yes", ready)


# Textures the widget uses as they are: vanilla's, used as vanilla uses them.
# Everything else is the Space Race's own art or a #571 journal icon.
VANILLA_KEPT = {"gfx/interface/backgrounds/round_frame_dec.dds",
                # the rival rows' band marker, drawn as the UN's authority bar draws it
                "gfx/interface/icons/generic_icons/transparent.dds",
                # the module queue's move-up button, the base game's ship construction queue's (#1159)
                "gfx/interface/icons/generic_icons/up_up.dds",
                # a fleet card's roll-down button, beside up_up as its roll-up (the fleet cards)
                "gfx/interface/icons/generic_icons/down_down.dds",
                # the Fleets window's Disband, the base game's Disband Formation's (#2387)
                "gfx/interface/icons/military_icons/disband_formation.dds",
                "gfx/interface/progressbar/progressbar_marker.dds",
                # the mask of the fade a colony's name reads on over its banner (the Colonies window)
                "gfx/interface/masks/fade_horizontal_right.dds",
                # the Bases view's goods (ground types design § 9.1), each by its own good's icon
                *(f"gfx/interface/icons/goods_icons/{g}.dds"
                  for g in ("iron", "tech_metals", "gold", "copper", "lead", "sulfur", "glass"))}
# Space Fleets' banner (space_race_gui_icons.md, "Space Fleets: the banner"): the
# picture for each drive level, painted for the slot (icon_prompts.py, category
# `space_banner`); event pictures stood in for them at first.
SR_BANNERS = "gfx/interface/illustrations/space_race/"
FLEET_BANNERS = {0: f"{SR_BANNERS}fleet_banner_chemical.dds",
                 1: f"{SR_BANNERS}fleet_banner_fusion.dds",
                 2: f"{SR_BANNERS}fleet_banner_torch.dds",
                 3: f"{SR_BANNERS}fleet_banner_antimatter.dds"}
# The event pictures that stood in for the banners, and the Earth-orbit
# production method's icon that stood in for Earth Orbit's world: gone from the widget.
FLEET_PLACEHOLDERS_GONE = ("gfx/event_pictures/", "production_method_icons/pm_earth_orbit.dds")
# The fleet cards' pictograms (space_race_gui_icons.md, "Space Fleets: the fleet
# cards"): the block or loc key that sits in the same cell or button, and its file.
FLEET_CARD_ICONS = (
    *((f'text = "je_space_race_widget_fl_role_{r}"', f"role_{r}.dds") for r in ("war", "rapid", "siege", "carrier", "tender")),
    ('text = "je_space_race_widget_fl_go"', "order_go.dds"),
    ('text = "je_space_race_widget_fl_transfer"', "order_transfer.dds"),
    ('text = "je_space_race_widget_fl_land"', "order_land.dds"),
    ('text = "je_space_race_widget_fl_embark"', "order_embark.dds"),
    *((f'text = "je_space_race_widget_fl_posture_{n}"', f"posture_{p}.dds")
      for n, p in enumerate(("station", "standoff", "closein", "interdict"), 1)),
)
# A colony's page (space_race_gui_icons.md, "A colony's page"): art that already
# shows the thing, vanilla's or the mod's, and the page's own icons (icon batch 8).
PAGE_KEPT = {f"gfx/interface/icons/{p}" for p in (
    "generic_icons/population.dds", "generic_icons/battalions.dds", "state_status_icons/has_construction.dds",
    "generic_icons/trend_nochange.dds", "building_icons/building_government_administration.dds",
    "building_icons/building_space_mine.dds", "building_icons/building_space_command.dds",
    "building_icons/building_tourism_industry.dds", "covert_icons/operation_slot.dds",
    "building_icons/building_advanced_material_fabricator.dds",
    # The colony economy (solar expansion design § A): vanilla's own for each reading.
    "pops_icons/sol_middle_icon.dds", "lens_toolbar_icons/trade_route_export_lens_option.dds",
    "lens_toolbar_icons/trade_route_import_lens_option.dds")}
# In page order: the caption or module name that follows each icon, its file in
# SR_ICONS, and the placeholder it replaced. The Defenses icon is on the module
# row and the Defenses tile.
# In the page's order: the left column (People, Autonomy, Defenses), then Modules.
PAGE_ICONS = (
    ("je_space_race_widget_ch_crews", "page_crews.dds", "character_trait_icons/engineer.dds"),
    ("je_space_race_widget_ch_autonomy", "page_autonomy.dds", "diplomatic_action_icons/liberty_desire.dds"),
    ("je_space_race_widget_page_status", "page_aut_status.dds", "ai_strategy_icons/subject_maintain_autonomy.dds"),
    ("je_space_race_widget_ch_defences", "module_def.dds", "building_icons/building_naval_fortification.dds"),
    ("je_space_race_widget_ch_integrity", "page_integrity.dds", "state_status_icons/has_devastation.dds"),
    ("je_space_race_widget_page_status", "page_def_status.dds", "state_status_icons/colony.dds"),
    ("je_space_race_widget_page_staffing", "page_crewed.dds", "generic_icons/employment_not_full.dds"),
    ("je_space_race_widget_mod_name_hab", "module_hab.dds", "building_icons/urban_center.dds"),
    ("je_space_race_widget_mod_name_port", "module_port.dds", "building_icons/building_port.dds"),
    ("je_space_race_widget_mod_name_def", "module_def.dds", "building_icons/building_naval_fortification.dds"),
    ("je_space_race_widget_mod_name_lab", "module_lab.dds", "building_icons/building_university.dds"),
    ("je_space_race_widget_mod_name_culture", "module_culture.dds", "building_icons/building_arts_academy.dds"),
    ("je_space_race_widget_mod_name_train", "module_train.dds", "building_icons/building_barracks.dds"),
    ("je_space_race_widget_mod_name_bunker", "module_bunker.dds", "building_icons/building_nuclear_plant.dds"),
)


def _enclosing(text, anchor, opener):
    """The block opened by the last `opener` before `anchor` (e.g. the icon
    cell holding a given tooltip)."""
    i = text.index(anchor)
    start = text.rindex(opener, 0, i)
    brace = text.index("{", start)
    return text[start:_close(text, brace) + 1]


class SpaceRaceIconsTest(unittest.TestCase):
    """The Space Race's own icons (PR #586) replace every placeholder."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)

    def _cell_texture(self, anchor):
        cell = _enclosing(self.gui, anchor, "te_sr_ov_icon_label = {")
        return re.findall(r'texture = "([^"]+)"', cell)

    def test_each_state_draws_its_own_icon(self):
        for anchor, name in (("je_space_race_widget_ov_idle_tt', 'je_space_race_widget_ov_idle_tt_ni' )]\"", "state_idle"),
                             ('tooltip = "sr_pace_note_standard"', "state_standard"),
                             ('tooltip = "sr_pace_note_safe"', "state_safe"),
                             ('tooltip = "sr_pace_note_ambitious"', "state_ambitious"),
                             ('block "sr_risk_lit"', "risk"),
                             ('block "sr_risk_unlit"', "risk"),
                             ('tooltip = "sr_rivals_first_open"', "first"),
                             ('tooltip = "sr_rivals_first_claimed"', "first"),
                             ("'je_space_race_widget_ov_stage_moon'", "stage")):
            with self.subTest(cell=anchor):
                self.assertEqual(self._cell_texture(anchor), [f"{SR_ICONS}{name}.dds"])

    def test_the_first_to_finish_mark(self):
        for cell in ("te_sr_ov_prog_cell", "te_sr_ov_prog_cell_interstellar"):
            with self.subTest(cell=cell):
                mark = _enclosing(_type_body(self.gui, cell), "size = { 18 18 }", "icon = {")
                self.assertIn(f'texture = "{SR_ICONS}first_mark.dds"', mark)

    def test_colony_and_war_fleets_wear_different_icons(self):
        """Audit SPC-16: Solar System's inbound colony fleets keep the
        colonization rocket; Locations' inbound warships wear the warship."""
        site = _type_body(self.gui, "te_sr_site_row")
        captions = _type_body(self.gui, "te_sr_location_captions")   # the strip's captions, an icon a line
        self.assertIn('texture = "gfx/interface/icons/event_icons/je_space_race_solar_colonization.dds"', site)
        self.assertEqual(re.findall(r'texture = "([^"]+)"', captions),
                         [f"{SR_ICONS}fleet.dds", f"{SR_ICONS}fleet_other.dds", f"{SR_ICONS}warship.dds"])

    def test_the_pies(self):
        pie = _type_body(self.gui, "te_sr_ov_pie")
        self.assertEqual(re.findall(r'texture = "([^"]+)"', pie)[-3:],
                         [f"{SR_ICONS}pie_unclaimed.dds", f"{SR_ICONS}pie_claimed.dds", f"{SR_ICONS}pie_ours.dds"])
        self.assertEqual(pie.count("framesize = { 128 128 }\n\t\t\t\tframe = 2"), 3)

    def test_no_placeholder_left(self):
        journal = {f"gfx/interface/icons/event_icons/je_space_race_{m}.dds" for m in ALL + RETIRED}
        for path in re.findall(r'texture = "(gfx/interface/[^"]+)"', self.gui):
            with self.subTest(path=path):
                self.assertTrue(path.startswith(SR_ICONS) or path in journal or path in VANILLA_KEPT
                                or path in PAGE_KEPT or path in FLEET_BANNERS.values(),
                                f"placeholder left: {path}")
        # Nothing outside gfx/interface: the banner's event pictures were the only such textures.
        self.assertEqual(set(re.findall(r'texture = "(gfx/[^"]+)"', self.gui)) - set(re.findall(r'texture = "(gfx/interface/[^"]+)"', self.gui)),
                         set())
        for gone in FLEET_PLACEHOLDERS_GONE:
            self.assertNotIn(gone, self.gui)

    def test_a_colony_page_s_own_icons(self):
        """Icon batch 8: each tile and module row on a colony's page draws its own
        icon (the caption or module name after it says which), and the placeholder
        it replaced is gone from the page."""
        page = _type_body(self.gui, "te_sr_colony_page")
        pairs, icon = [], None
        for line in page.splitlines():
            m = re.search(rf'texture = "{re.escape(SR_ICONS)}((?:page|module)_\w+\.dds)"', line)
            if m:
                icon = m.group(1)
                continue
            m = re.search(r'text = "([^"]+)"', line)
            if m and icon:
                pairs.append((m.group(1), icon))
                icon = None
        self.assertEqual(pairs, [(caption, f) for caption, f, _ in PAGE_ICONS])
        for _, f, old in PAGE_ICONS:
            with self.subTest(placeholder=old):
                self.assertNotIn(f'texture = "gfx/interface/icons/{old}"', page)

    def test_every_icon_exists_once_the_art_is_in(self):
        tracked = set(subprocess.run(["git", "-C", REPO, "ls-files", SR_ICONS],
                                     capture_output=True, text=True, check=True).stdout.split())
        if not tracked:
            self.skipTest("the #586 art is not on this branch yet")
        for path in sorted(set(re.findall(rf'texture = "({re.escape(SR_ICONS)}[^"]+)"', self.gui))):
            with self.subTest(path=path):
                self.assertIn(path, tracked)

    def test_every_icon_has_a_row_in_the_list(self):
        doc = _read(ICONS_DOC)
        for path in sorted(set(re.findall(rf'texture = "{re.escape(SR_ICONS)}([^"]+)"', self.gui))):
            with self.subTest(file=path):
                self.assertRegex(doc, rf"(?m)^\|.*\| `{re.escape(path)}` \|$")


class FleetBannerTest(unittest.TestCase):
    """Space Fleets opens on a picture of a fleet of the day (owner,
    2026-11-14): one slot, a picture per drive level, the one shown chosen by
    sr_drive_level."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.banner = _type_body(cls.gui, "te_sr_fleet_banner")

    def test_one_picture_per_drive_level(self):
        shown = re.findall(r"visible = \"\[(EqualTo|GreaterThanOrEqualTo)_CFixedPoint\( JournalEntry\.GetCountry\.MakeScope\."
                           r"ScriptValue\('sr_drive_level'\), '\(CFixedPoint\)(\d)' \)\]\"\s*background = \{\s*"
                           r"texture = \"([^\"]+)\"\s*fittype = centercrop", self.banner)
        self.assertEqual({int(level): path for _, level, path in shown}, FLEET_BANNERS)
        # the last drive's picture also covers any level a later drive adds
        self.assertEqual([test for test, _, _ in shown], ["EqualTo"] * 3 + ["GreaterThanOrEqualTo"])
        values = _read(os.path.join(REPO, "common", "script_values", "sr_launch_window_values.txt"))
        level = values[values.index("\nsr_drive_level = {"):]
        self.assertEqual(sorted(set(re.findall(r"value = (\d)", level[:level.index("\n}")]))), ["0", "1", "2", "3"])

    def test_the_banner_heads_the_section_and_cannot_widen_it(self):
        self.assertIn("size = { 480 110 }", self.banner)
        sec = _type_body(self.gui, "te_sr_sec_space_fleets")
        self.assertLess(sec.index("te_sr_fleet_banner = {}"), sec.index("te_sr_fleet_rows = {}"))
        self.assertNotIn("te_sr_fleet_header_row", self.gui)   # the cards carry their own captions

    def test_each_picture_is_listed_and_tracked(self):
        doc = _read(ICONS_DOC)
        for level, path in FLEET_BANNERS.items():
            with self.subTest(level=level):
                self.assertRegex(doc, rf"(?m)^\| .*\({level}\) \| .* \| `{re.escape(os.path.basename(path))}` \|$")
                tracked = subprocess.run(["git", "-C", REPO, "ls-files", "--error-unmatch", path], capture_output=True)
                self.assertEqual(tracked.returncode, 0, f"{path} is not in the repository")

    def test_each_picture_is_the_slot_s_shape(self):
        """Painted at twice the slot, so the game crops nothing, and both sides
        multiples of 4, which block compression needs."""
        from scripts.image_pipeline import icon_prompts
        spec = icon_prompts.CATEGORIES["space_banner"]
        width, height = map(int, re.search(r"size = \{ (\d+) (\d+) \}", self.banner).groups())
        self.assertEqual(spec["size"], (2 * width, 2 * height))
        self.assertEqual((spec["size"][0] % 4, spec["size"][1] % 4), (0, 0))
        # a subject still under review (seed None) ships nothing
        picked = {icon_prompts.icon_path("space_banner", key) for key, entry in icon_prompts.ICONS["space_banner"].items()
                  if isinstance(entry.get("seed"), int)}
        self.assertEqual(picked, set(FLEET_BANNERS.values()))


class FleetCardTest(unittest.TestCase):
    """A fleet in Space Fleets is a card (owner, 2026-11-14): a head that is
    always shown, a track in transit, and a body the card's own flag rolls up."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.row = _type_body(cls.gui, "te_sr_fleet_row")
        rows = _read(os.path.join(REPO, "gui", "journal_entry_widgets", "sr_fleets_generated_rows.gui"))
        cls.rows = re.findall(r"te_sr_fleet_row = \{.*?\n\t\t\}\n", rows, re.S)

    def test_the_card_is_framed_and_as_wide_as_the_column(self):
        self.assertIn("minimumsize = { 480 -1 }", self.row)
        self.assertIn("using = entry_bg_simple", self.row)
        # each line of cells fits the card's 468 (480 less the margin of 6 either side)
        for type_name, count in (("te_sr_fl_role_cell", 5), ("te_sr_fl_gauge", 4), ("te_sr_posture_choice", 4)):
            with self.subTest(cell=type_name):
                width = int(re.search(r"size = \{ (\d+) \d+ \}", _type_body(self.gui, type_name)).group(1))
                self.assertEqual(self.row.count(f"{type_name} = {{"), count)
                self.assertLessEqual(count * width + (count - 1) * 4, 468)

    def test_each_card_rolls_up_on_its_own_flag(self):
        self.assertEqual(len(self.rows), 9)
        body = self.row[self.row.index('block "fl_body_visible"'):]
        for inside in ("te_sr_fl_role_cell", "te_sr_fl_gauge", 'block "fl_orders_visible"', 'block "fl_combat_visible"'):
            self.assertIn(inside, body)
        head = self.row[:self.row.index('block "fl_transit_visible"')]
        for block in ("fl_number", "fl_where", "fl_strength_brief", "fl_drive", "fl_roll_up", "fl_roll_down"):
            self.assertIn(f'block "{block}"', head)
        rolled = head[head.index('block "fl_rolled_visible"'):]
        self.assertLess(rolled.index('block "fl_strength_brief"'), rolled.index('block "fl_roll_down"'))
        for n, row in enumerate(self.rows, 1):
            flag = f"sr_panel_fleet_{n}_open"   # rolled up until opened (#2053), as the sections' flags say
            exists = f"GetVariableSystem.Exists('{flag}')"
            with self.subTest(slot=n):
                self.assertEqual(set(re.findall(r"GetVariableSystem\.\w+\('(\w+)'\)", row)) - {"te_popup"}, {flag})
                self.assertEqual(row.count(f"onclick = \"[GetVariableSystem.Toggle('{flag}')]\""), 2)
                # one negated test, on the slot that holds the rolled-up strength and the roll-down button
                self.assertEqual(row.count(f"Not( {exists} )"), 1)
                for block, shown in (("fl_body_visible", exists), ("fl_roll_up", exists),
                                     ("fl_rolled_visible", f"Not( {exists} )")):
                    override = row[row.index(f'blockoverride "{block}" {{'):]
                    self.assertIn(f'visible = "[{shown}]"', override[:override.index("}")], block)

    def test_a_refit_takes_the_drive_slot_alone(self):
        """While a refit runs, "Refit" and its months show in the drive's slot and
        the drive is hidden: both drew there at once, under a background the
        engine drew smaller than the text and off to one side (2026-11-24)."""
        slot = self.row[self.row.index('tooltip = "je_space_race_widget_fl_drive_tt"'):]
        slot = slot[:slot.index('block "fl_refit" {}')]
        self.assertIn('block "fl_drive" {}', slot)
        self.assertIn('block "fl_refit_visible" {}', slot)
        self.assertNotIn("background = {", slot)
        for n, row in enumerate(self.rows, 1):
            refitting = (f"GreaterThanOrEqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope."
                         f"ScriptValue('sr_disp_fl_{n}_refit_left'), '(CFixedPoint)1' )")
            with self.subTest(slot=n):
                for block, shown in (("fl_drive", f"Not( {refitting} )"), ("fl_refit_visible", refitting)):
                    override = row[row.index(f'blockoverride "{block}" {{'):]
                    self.assertIn(f'visible = "[{shown}]"', override[:override.index("}")], block)

    def test_each_reading_is_a_bar_of_a_share(self):
        display = _read(os.path.join(REPO, "common", "script_values", "sr_fleets_display_generated.txt"))
        for n, row in enumerate(self.rows, 1):
            for name in ("strength", "dv", "supply", "marines", "transit"):
                value = f"sr_disp_fl_{n}_{name}_frac"
                with self.subTest(value=value):
                    self.assertIn(f"value = \"[FixedPointToFloat( JournalEntry.GetCountry.MakeScope.ScriptValue('{value}') )]\"", row)
                    body = display[display.index(f"\n{value} = {{"):]
                    body = body[:body.index("\n}\n")]
                    self.assertIn("\tmin = 0\n\tmax = 1", body)
                    self.assertRegex(body, r"limit = \{ [^{}]*> 0 \}")   # never a division by nothing

    def test_a_role_is_lit_with_ships_and_dimmed_without(self):
        cell = _type_body(self.gui, "te_sr_fl_role_cell")
        icons = re.findall(r"\ticon = \{(.*?)\n\t\t\}", cell, re.S)
        self.assertEqual(len(icons), 2)
        lit, dim = icons
        for icon in icons:
            self.assertIn('block "rc_icon" {}', icon)
        self.assertIn('block "rc_lit" {}', lit)
        self.assertNotIn("alpha", lit)
        self.assertIn('block "rc_dim" {}', dim)
        self.assertIn("alpha = 0.3", dim)
        for n, row in enumerate(self.rows, 1):
            for role in ("war", "rapid", "siege", "carrier", "tender"):
                # Lit by its hulls, not its strength now: a lone damaged hull at
                # 0.675 is a ship (whole hulls, 2026-12-05), its figure "0.6".
                has = (f"GreaterThanOrEqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_fl_{n}_{role}_full_value'), "
                       "'(CFixedPoint)1' )")
                now = f"JournalEntry.GetCountry.MakeScope.ScriptValue('sr_fl_{n}_{role}_value')"
                with self.subTest(slot=n, role=role):
                    self.assertIn(f'blockoverride "fl_role_{role}_lit" {{\n\t\t\t\tvisible = "[{has}]"', row)
                    self.assertIn(f'blockoverride "fl_role_{role}_dim" {{\n\t\t\t\tvisible = "[Not( {has} )]"', row)
                    self.assertIn(f'blockoverride "fl_role_{role}" {{\n\t\t\t\traw_text = "[{now}|1]"', row)
            self.assertEqual(row.count(f'tooltip = "je_space_race_widget_fl_{n}_roles_tt"'), 2)   # the cells, and the head's figure

    def test_each_cell_and_button_wears_its_own_icon(self):
        pairs, icon = [], None
        for line in self.row.splitlines():
            m = re.search(rf'texture = "{re.escape(SR_ICONS)}((?:role|posture|order)_\w+\.dds)"', line)
            if m:
                icon = m.group(1)
                continue
            m = re.search(r'(text = "je_space_race_widget_fl_\w+")', line)
            if m and icon:
                pairs.append((m.group(1), icon))
                icon = None
        self.assertEqual(pairs[:len(FLEET_CARD_ICONS)], list(FLEET_CARD_ICONS))
        # Seize and Destroy share a button: each icon and word on the order's own block
        seize = self.row[self.row.index("order_seize.dds"):]
        self.assertLess(seize.index('block "fl_destroy_off_visible"'), seize.index("order_destroy.dds"))
        self.assertEqual(self.row.count('block "fl_destroy_off_visible"'), 2)
        self.assertEqual(self.row.count('block "fl_destroy_on_visible"'), 2)
        self.assertIn(f'texture = "{SR_ICONS}fleet.dds"', self.row)
        self.assertIn(f'texture = "{SR_ICONS}track_ship.dds"', self.row)

    def test_the_head_wears_its_location_s_world(self):
        """One slot, the eighteen locations' icons taking turns on the code of where
        the fleet is, or is bound; the textures are Locations' own."""
        from scripts.generators import gen_space_fleets as gsf
        head = self.row[:self.row.index('block "fl_where"')]
        self.assertEqual(re.findall(r'texture = "([^"]+)"\s*block "fl_place_(\w+)" \{\}', head),
                         [(path, key) for key, path in gsf.LOCATION_ICONS.items()])
        self.assertEqual(list(gsf.LOCATION_ICONS), [lc.key for lc in gsf.LOCATIONS])
        self.assertEqual(gsf.LOCATION_ICONS["earth"], f"{SR_ICONS}location_earth.dds")
        display = _read(os.path.join(REPO, "common", "script_values", "sr_fleets_display_generated.txt"))
        for n, row in enumerate(self.rows, 1):
            place = display[display.index(f"\nsr_disp_fl_{n}_place = {{"):]
            self.assertRegex(place[:place.index("\n}\n")],
                             rf"if = \{{ limit = \{{ has_variable = sr_fl_{n}_loc \}} value = var:sr_fl_{n}_loc \}}\s*"
                             rf"else_if = \{{ limit = \{{ has_variable = sr_fl_{n}_dest \}} value = var:sr_fl_{n}_dest \}}")
            for lc in gsf.LOCATIONS:
                with self.subTest(slot=n, location=lc.key):
                    self.assertIn(f'blockoverride "fl_place_{lc.key}" {{\n\t\t\t\tvisible = "[EqualTo_CFixedPoint( JournalEntry.GetCountry.'
                                  f"MakeScope.ScriptValue('sr_disp_fl_{n}_place'), '(CFixedPoint){lc.code}' )]\"", row)

    def test_the_pictograms_are_as_the_script_draws_them(self):
        """The drawn set is committed as gen_space_fleet_pictograms.py writes it."""
        tracked = subprocess.run(["git", "-C", REPO, "ls-files", f"{SR_ICONS}fleet.dds"],
                                 capture_output=True, text=True, check=True).stdout.split()
        if not tracked or not os.path.exists(os.path.join(REPO, SR_ICONS, "fleet.dds")):
            self.skipTest("this checkout has no gfx/ (CI's main job)")
        check = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "image_pipeline", "gen_space_fleet_pictograms.py"),
                                "--check"], capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout)

    def test_each_icon_is_drawn_or_painted_never_both(self):
        """The orders and the transit marker are signs, drawn by the script; the
        emblems, the roles, the postures and Locations' statuses are painted
        (icon_prompts.py). A file with both sources would be written twice."""
        from scripts.image_pipeline import icon_prompts
        # Read, not imported: the script needs Pillow, which CI's main job does not install.
        script = _read(os.path.join(REPO, "scripts", "image_pipeline", "gen_space_fleet_pictograms.py"))
        table = script[script.index("\nICONS = {"):script.index("\n}\n", script.index("\nICONS = {"))]
        drawn = set(re.findall(r'"(\w+)": \(', table))
        painted = {key for cat in ("space", "space_state") for key in icon_prompts.ICONS[cat]}
        self.assertEqual(drawn, {"order_go", "order_transfer", "order_land", "order_embark", "order_seize",
                                 "order_destroy", "track_ship"})
        self.assertEqual(drawn & painted, set())
        for stem in ("fleet", "fleet_other", "status_battle", "status_blockaded", "status_interdicted", "location_earth",
                     *(f[:-4] for _, f in FLEET_CARD_ICONS if not f.startswith("order_"))):
            with self.subTest(icon=stem):
                self.assertIn(stem, painted)


class LocationsStripTest(unittest.TestCase):
    """Locations is a strip (owner, 2026-11-14): a captions' column, then a
    column per location from Earth outward, each under its world's icon. Since
    2026-12-05 eighteen locations, on two lines of nine: Earth to Hygiea, then
    Jupiter out, each line with its captions' column."""

    @classmethod
    def setUpClass(cls):
        from scripts.generators import gen_space_fleets as gsf
        cls.gsf = gsf
        cls.gui = _read(GUI)
        cls.cell = _type_body(cls.gui, "te_sr_location_cell")
        cls.captions = _type_body(cls.gui, "te_sr_location_captions")
        rows = _read(os.path.join(REPO, "gui", "journal_entry_widgets", "sr_fleets_generated_rows.gui"))
        strip = rows[rows.index("type te_sr_location_cells = flowcontainer"):rows.index("type te_sr_xfer_popup_body")]
        cls.strip = strip
        cls.cells = re.findall(r"te_sr_location_cell = \{.*?\n\t\t\t\}\n", strip, re.S)

    def test_the_strip_fits_the_column_and_its_lines_line_up(self):
        self.assertIn("direction = vertical", self.strip)
        lines = self.strip.split("\n\t\tflowcontainer = {\n\t\t\tdirection = horizontal\n")[1:]
        self.assertEqual([line.count("te_sr_location_cell = {") for line in lines],
                         [len(line) for line in self.gsf.LOCATION_LINES])
        for line in lines:
            self.assertLess(line.index("te_sr_location_captions = {}"), line.index("te_sr_location_cell = {"))
        heights = lambda body, width: [int(h) for h in re.findall(rf"(?m)^\t\t\tsize = \{{ {width} (\d+) \}}", body)]  # noqa: E731
        self.assertEqual(heights(self.cell, 50), heights(self.captions, 26))
        self.assertEqual(len(heights(self.cell, 50)), 6)
        self.assertLessEqual(26 + max(len(line) for line in self.gsf.LOCATION_LINES) * 50, 480)
        self.assertNotIn("te_sr_location_row", self.gui)
        self.assertNotIn("te_sr_location_header_row", self.gui)

    def test_each_location_wears_its_world_and_names_it_on_hover(self):
        self.assertEqual(len(self.cells), 18)
        for lc, cell in zip(self.gsf.LOCATIONS, self.cells):
            with self.subTest(location=lc.key):
                self.assertIn(f'blockoverride "loc_name" {{\n\t\t\t\t\ttooltip = "sr_loc_name_{lc.key}"', cell)
                self.assertIn(f'blockoverride "loc_icon" {{\n\t\t\t\t\ttexture = "{self.gsf.LOCATION_ICONS[lc.key]}"', cell)

    def test_a_caption_is_an_icon_with_its_word_on_hover(self):
        self.assertEqual(re.findall(r'tooltip = "je_space_race_widget_loc_(\w+)"', self.captions),
                         ["col_ours", "others_tt", "inbound_tt"])   # the hovers the column heads had

    def test_each_status_is_an_icon_with_its_hover(self):
        """Red where it is bad for us; ours wear the posture's own sign (rule 2:
        the word is the hover's header)."""
        shown = re.findall(r'texture = "' + re.escape(SR_ICONS) + r'(\w+)\.dds"\s*tooltip = "je_space_race_widget_loc_(\w+)_tt"\s*'
                           r'block "loc_(\w+)_visible" \{\}', self.cell)
        self.assertEqual(shown, [("status_battle", "battle", "battle"), ("status_blockaded", "blockaded", "blockaded"),
                                 ("posture_standoff", "blockading", "blockading"),
                                 ("status_interdicted", "interdicted", "interdicted"),
                                 ("posture_interdict", "interdicting", "interdicting"),
                                 ("status_blockaded", "earth_blockaded", "earth_blockaded"),
                                 ("posture_standoff", "earth_blockading", "earth_blockading")])
        loc = _read(os.path.join(REPO, "localization", "english", "te_journal_entries_l_english.yml"))
        for _, key, _ in shown:
            with self.subTest(status=key):
                self.assertRegex(loc, rf'(?m)^ je_space_race_widget_loc_{key}_tt:0 "#header [^#]+#!\\n')


class SpaceCommandCellsTest(unittest.TestCase):
    """Space Command's readings are overview cells, two to a row (owner,
    2026-11-14), and its Construction table has a row a role, wearing the fleet
    cards' role icons (the owner, 2026-11-25; five build-mix buttons until then)."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.sec = _type_body(cls.gui, "te_sr_sec_space_command")

    def test_six_readings_two_to_a_row(self):
        caps = re.findall(r'text = "je_space_race_widget_ovc_sc_(\w+)_cap"', self.sec)
        # Built a month and the yards' three states (paused, resuming, idle) share a slot;
        # Personnel and Crewed (space forces personnel, 2026-11-24)
        self.assertEqual(caps, ["rate"] * 4 + ["strength", "upkeep", "reserve", "personnel", "crewed"])
        self.assertEqual(self.sec.count("te_banking_ov_cell = {"), 9)
        # The readings are cells; the only label-and-value rows are the two under the table.
        self.assertEqual(re.findall(r'te_sr_value_row = \{[^{}]*blockoverride "row_label" \{\s*text = "je_space_race_widget_(\w+)"', self.sec),
                         ["sc_orders_label", "sc_order_months_label"])
        for hover in ("rate_tt", "rate_paused_tt", "rate_resuming_tt", "rate_idle_tt", "strength_tt", "upkeep_tt", "reserve_tt",
                      "personnel_tt", "crewed_tt"):
            self.assertEqual(self.sec.count(f'tooltip = "je_space_race_widget_sc_{hover}"'), 1, hover)
        cell = _type_body(_read(os.path.join(REPO, "gui", "journal_entry_widgets", "banking_dashboard_widget.gui")), "te_banking_ov_cell")
        self.assertIn("size = { 238 70 }", cell)
        self.assertIn("widget = {\n\t\t\t\t\tsize = { 238 70 }", self.sec)   # the slot the four rate cells share

    def test_the_table_s_rows_wear_the_roles_icons(self):
        rows = _type_body(_read(FLEETS_ROWS), "te_sr_sc_build_rows")
        pairs = re.findall(r'blockoverride "br_icon" \{\s*texture = "' + re.escape(SR_ICONS) + r'role_(\w+)\.dds"\s*\}\s*'
                           r'blockoverride "br_role" \{\s*tooltip = "je_space_race_widget_sc_role_(\w+)_tt"\s*\}\s*'
                           r'blockoverride "br_name" \{\s*text = "je_space_race_widget_fl_role_(\w+)"', rows)
        self.assertEqual(pairs, [(r, r, r) for r in ("war", "rapid", "siege", "carrier", "tender")])
        self.assertEqual(self.sec.count("te_sr_sc_build_rows = {}"), 1)
        self.assertNotIn("te_sr_sc_role_button", self.gui)

    def test_the_table_fits_the_panel(self):
        """Every cell has a fixed width (style guide rule 8), the heads stand over
        their cells, and a row is no wider than the panel's 480."""
        def cells(type_name):
            return [int(w) for w in re.findall(r"(?m)^\t\twidget = \{\n\t\t\tsize = \{ (\d+) \d+ \}", _type_body(self.gui, type_name))]
        row, heads = cells("te_sr_sc_build_row"), cells("te_sr_sc_build_heads")
        self.assertEqual(len(row), 5)
        self.assertEqual(heads, row)
        self.assertLessEqual(sum(row) + 4 * (len(row) - 1), 480)
        body = _type_body(self.gui, "te_sr_sc_build_row")
        # A stepper is its two buttons, the figure between them and the gaps;
        # the Mix cell adds the share, the Order cell the withdraw button.
        figures = {name: int(w) for w, name in re.findall(
            r"widget = \{\s*size = \{ (\d+) 26 \}\s*parentanchor = vcenter\s*(?:block \"\w+\" \{\}\s*)?textbox = \{[^{}]*block \"(\w+)\"", body)}
        self.assertEqual(set(figures), {"br_mix_weight", "br_mix_share", "br_order"})
        self.assertLessEqual(26 + figures["br_mix_weight"] + 26 + figures["br_mix_share"] + 3 * 2, row[3])
        self.assertLessEqual(26 + figures["br_order"] + 26 + 26 + 3 * 2, row[4])
        self.assertEqual(body.count("button_icon_minus_action = {"), 2)
        self.assertEqual(body.count("button_icon_plus_action = {"), 2)
        self.assertEqual(body.count("button_icon_cancel = {"), 1)

    def test_launch_and_the_two_toggles_fit_their_row(self):
        widths = [int(re.search(r"size = \{ (\d+) \d+ \}", _type_body(self.gui, t)).group(1))
                  for t in ("te_sr_sc_button", "te_sr_sc_button_mid", "te_sr_sc_button_wide")]
        self.assertLessEqual(sum(widths) + 2 * 4 + 2 * 4, 480)   # the gaps, and the row's margin
        # A toggle is two buttons taking turns in one slot of their size (rule 8).
        for typ, width in zip(("te_sr_sc_button_mid", "te_sr_sc_button_wide"), widths[1:]):
            with self.subTest(toggle=typ):
                slot = re.search(r"widget = \{\s*size = \{ " + str(width) + r" 26 \}\s*parentanchor = vcenter\s*"
                                 + typ + r" = \{\s*visible = ", self.sec)
                self.assertIsNotNone(slot)
                self.assertEqual(self.sec.count(f"{typ} = {{"), 2)
        modes = int(re.search(r"size = \{ (\d+) \d+ \}", _type_body(self.gui, "te_sr_sc_mode_choice")).group(1))
        self.assertLessEqual(3 * modes + 2 * 4 + 2 * 4, 480)


class ColonyFleetTrackTest(unittest.TestCase):
    """A colony fleet in flight shows the share of its flight behind it, as a
    space fleet's track does (owner, 2026-11-14)."""

    def test_each_slot_s_bar_reads_its_share(self):
        gui = _read(GUI)
        row = _type_body(gui, "te_sr_cf_slot_row")
        self.assertEqual(row.count('block "slot_frac" {}'), 2)   # the bar, and the marker riding it
        self.assertIn(f'texture = "{SR_ICONS}track_ship.dds"', row)
        cells = [int(w) for w in re.findall(r"(?m)^\t\t\tsize = \{ (\d+) \d+ \}", row)]
        self.assertLessEqual(sum(cells) + 4 * (len(cells) - 1) + 2 * 4, 480)
        rows = _read(os.path.join(REPO, "gui", "journal_entry_widgets", "sr_sites_generated_rows.gui"))
        display = _read(os.path.join(REPO, "common", "script_values", "sr_sites_display_generated.txt"))
        for n in range(1, gss.FLEET_SLOTS + 1):
            with self.subTest(slot=n):
                self.assertIn(f"value = \"[FixedPointToFloat( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_cf_slot_{n}_frac') )]\"",
                              rows)
                body = display[display.index(f"\nsr_disp_cf_slot_{n}_frac = {{"):]
                body = body[:body.index("\n}\n")]
                self.assertIn(f"limit = {{ has_variable = sr_cf_{n}_arrive has_variable = sr_cf_{n}_depart }}", body)
                self.assertIn("min = 1 }", body)          # a lunar fleet lands the month it leaves
                self.assertIn("\tmin = 0\n\tmax = 1", body)


class DisplayValuesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = _read(DISPLAY)
        cls.names = set(re.findall(r"(?m)^(sr_disp_\w+) = \{", cls.values))
        cls.site_names = set(re.findall(r"(?m)^(sr_disp_\w+) = \{", _read(SITES_DISPLAY)))
        cls.site_names |= set(re.findall(r"(?m)^(sr_disp_\w+) = \{", "\n".join(_read(p) for p in FLEETS_DISPLAY)))

    def test_every_value_the_panel_reads_exists(self):
        used = set(re.findall(r"ScriptValue\('(sr_disp_\w+)'\)",
                              _read(GUI) + _read(SITES_ROWS) + _read(FLEETS_ROWS) + _read(WINDOWS_GUI)))
        for key in re.findall(r"ScriptValue\('(sr_disp_\w+)'\)",
                              "\n".join(_read(p) for p in glob.glob(os.path.join(LOC_DIR, "*.yml")))):
            used.add(key)
        self.assertTrue(used)
        self.assertEqual(used - self.names - self.site_names, set())
        self.assertEqual((self.names | self.site_names) - used, set(), "a display value nothing reads")

    def test_every_variable_read_is_guarded(self):
        for name in self.names:
            body = _strip_comments(_block(self.values, name))
            for var in re.findall(r"var:(\w+)", body):
                with self.subTest(value=name, var=var):
                    # the read sits straight after its own guard, in the same `if`
                    self.assertRegex(body, rf"limit = \{{ has_variable = {var} \}}\s*(?:value = 1\s+)?"
                                           rf"(?:add|value) = (?:\{{\s*value = )?var:{var}\b")

    def test_state_reads_the_single_derivation_site(self):
        for m in CONTROLLED:
            body = _block(self.values, f"sr_disp_status_{m}")
            self.assertIn(f"var:sr_{m}_last_status", body)
            self.assertIn("max = 3", body)

    def test_programme_codes_follow_the_tooltip_order(self):
        """first (4) → done (3) → running (1) → taken (2), as sr_prog_<m> tests.
        The Moon Base's icon is the first lunar colony's (lunar colonization
        design § 3.6): no separate bar, so no "under way" state."""
        custom = _read(CUSTOM_LOC)
        for m in RACING:
            with self.subTest(milestone=m):
                body = _block(self.values, f"sr_disp_prog_{m}")
                tests = re.findall(r"(has_(?:global_)?variable = (\w+)) \} value = (\d)", body)
                expected = [(f"sr_was_first_{m}", 4), (f"sr_completed_{m}", 3),
                            (f"sr_active_{m}", 1), (f"sr_global_first_{m}", 2)]
                if m == "moon_base":
                    expected.remove(("sr_active_moon_base", 1))
                self.assertEqual([(v, int(c)) for _, v, c in tests], expected)
                loc = _block(custom, f"sr_prog_{m}")
                order = re.findall(r"has_(?:global_)?variable = (\w+)", loc)
                self.assertEqual(order, [v for _, v, _ in tests])

    def test_no_value_is_read_by_script(self):
        for sub in ("common", "events"):
            for path in glob.glob(os.path.join(REPO, sub, "**", "*.txt"), recursive=True):
                if any(os.path.samefile(path, p) for p in (DISPLAY, SITES_DISPLAY, *FLEETS_DISPLAY)):
                    continue
                hit = re.search(r"\bsr_disp_\w+", _strip_comments(_read(path)))
                self.assertIsNone(hit, f"{path} reads {hit and hit.group(0)}")


class PaceBreakdownTest(unittest.TestCase):
    """Hovering a headline's "+N/mo" shows where the pace comes from.

    The pace is one number for the whole country (sr_progress: the added
    progress modifier times one plus the multiplier, floored at 0.5), so one
    tooltip serves all eight milestone overviews, through the shared composer.
    The breakdown is the engine's own (GetValueWithBreakdownFor), which lists
    every modifier that feeds the two figures; nothing is re-derived by hand.
    """

    ADD = "country_space_race_progress_add"
    MULT = "country_space_race_progress_mult"

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)

    def test_the_headline_cell_carries_the_breakdown_tooltip(self):
        composer = _type_body(self.gui, "te_sr_overview_milestone")
        def override(name):
            start = composer.index(f'blockoverride "{name}" {{')
            brace = composer.index("{", start)
            return composer[brace + 1:_close(composer, brace)]

        cell = override("bar_text")
        self.assertIn('tooltip = "je_space_race_widget_pace_tt"', cell)
        self.assertIn('block "sr_progress_text" {}', cell)
        # the rest of the row keeps the reward preview: the tooltip is set on
        # the headline's own textbox, not on the row
        row = override("row_tooltip")
        self.assertNotIn("pace_tt", row)
        self.assertIn('block "sr_progress_tooltip" {}', row)

    def test_every_milestone_headline_ends_on_its_rate(self):
        for m in CONTROLLED:
            with self.subTest(milestone=m):
                text = _loc(f"je_space_race_widget_progress_{m}")
                self.assertRegex(
                    text, rf"\(\+\[Country\.MakeScope\.ScriptValue\('sr_pace_rate_{m}'\)\|1\]/mo\)$")

    def test_the_tooltip_breaks_down_both_figures_and_states_the_pace(self):
        tip = _loc("je_space_race_widget_pace_tt")
        for key in (self.ADD, self.MULT):
            self.assertIn(
                f"[Country.GetModifier.GetValueWithBreakdownFor('{key}')]", tip)
        self.assertLess(tip.index(self.ADD), tip.index(self.MULT))
        self.assertIn("ScriptValue('sr_progress')", tip)

    def test_both_keys_are_registered_modifier_types(self):
        # GetValueWithBreakdownFor works on modifier keys and nothing else
        types = _read(os.path.join(REPO, "common", "modifier_type_definitions", "space_race_modifier_types.txt"))
        for key in (self.ADD, self.MULT):
            self.assertRegex(types, rf"(?m)^{key} = \{{")

    def test_the_pace_shown_is_the_pace_the_pulse_applies(self):
        values = _read(os.path.join(REPO, "common", "script_values", "space_race_values.txt"))
        progress = _block(values, "sr_progress")
        self.assertIn(f"modifier:{self.ADD}", progress)
        self.assertIn(f"modifier:{self.MULT}", progress)
        self.assertIn("min = 0.5", progress)
        for m in CONTROLLED:
            self.assertEqual(_block(values, f"sr_pace_rate_{m}").split()[:3], ["value", "=", "sr_progress"])


class LocTest(unittest.TestCase):
    def test_no_panel_line_starts_or_ends_with_a_break(self):
        for path in glob.glob(os.path.join(LOC_DIR, "*.yml")):
            for key, value in re.findall(r'^ (je_space_race_widget_\w+):\d* "(.*)"\s*$', _read(path), re.M):
                with self.subTest(key=key):
                    self.assertFalse(value.startswith("\\n") or value.endswith("\\n"), key)

    def test_the_pace_sentence_is_the_state_icon_tooltip(self):
        overview = _type_body(_read(GUI), "te_sr_overview_milestone")
        for note in ("standard", "safe", "ambitious"):
            self.assertIn(f'tooltip = "sr_pace_note_{note}"', overview)
        self.assertNotRegex(_read(CUSTOM_LOC), r"(?m)^sr_\w+_pace = \{")


class QueueNextModuleTest(unittest.TestCase):
    """The queue's Next module row (the owner, 2026-10-31) follows how
    sr_mod_month builds: its loop asks the launch site, the stock against the
    head's price, a free shipment slot and the queue, never the month's rate,
    so a head the stock covers is built with no fabrication and must not read
    "stopped" (review of #1274)."""

    def test_the_build_loop_never_asks_the_rate(self):
        effects = _read(os.path.join(REPO, "common", "scripted_effects", "sr_colony_module_effects.txt"))
        loop = _block(effects, "sr_mod_month").split("while = {", 1)[1]
        start = loop.index("limit = {") + len("limit = {")
        depth, end = 1, start
        while depth:
            depth += {"{": 1, "}": -1}.get(loop[end], 0)
            end += 1
        limit = loop[start:end]
        # The head can go (sr_mq_head_ready): a free slot where it needs one, its
        # window near (the owner, 2026-11-23).
        for term in ("sr_launch_site_lost", "sr_mq_head_cost", "sr_mq_head_ready", "sr_mq_1_site"):
            self.assertIn(term, limit)
        self.assertNotIn("sr_mod_fab_rate", limit)

    def test_stopped_only_when_nothing_can_build(self):
        whole = _block(_read(DISPLAY), "sr_disp_mq_next_state")
        # A module built at an Orbital Yard on its world first (the owner, 2026-11-24):
        # no slot, window or launch, so only a short stock with nothing adding to it
        # stops it.
        yard_at = whole.index("sr_mq_head_yard_ready = yes")
        rest_at = whole.index("else_if = {", yard_at)
        yard = whole[yard_at:rest_at]
        self.assertEqual(re.findall(r"value = (\d)", yard), ["6", "3"])
        for term in ("sr_mod_fab_stock_value < sr_mq_head_cost", "sr_launch_site_lost = yes",
                     "NOT = { sr_mod_fab_rate > 0 }"):
            self.assertIn(term, yard)
        self.assertNotIn("sr_launches_barred", yard)
        self.assertNotIn("sr_mq_head_window_months", yard)
        state = whole[rest_at:]
        lost, barred, no_rate, window, closed, full = (
            state.index("sr_launch_site_lost = yes"), state.index("sr_launches_barred = yes"),
            state.index("NOT = { sr_mod_fab_rate > 0 }"), state.index("sr_mq_head_window_months > 0"),
            state.index("sr_mq_head_lunar_closed = yes"), state.index("NOT = { sr_mq_head_ready = yes }"))
        # The launch site first, then Earth blockaded (on hold), then stopped only
        # for a head the stock doesn't cover with no fabrication; a covered head is
        # built, waits for its window or its Moon colony, or waits for a slot. A
        # price past the stock's cap doesn't stop it: the stock fills to the head's
        # price (review of #1847).
        self.assertLess(lost, barred)
        self.assertLess(barred, no_rate)
        self.assertLess(no_rate, window)
        self.assertLess(window, closed)
        self.assertLess(closed, full)
        self.assertEqual(re.findall(r"value = (\d)", whole), ["0", "1", "6", "3", "3", "5", "3", "4", "5", "2"])
        # Stopped: the stock short of the head's price, with no fabrication.
        self.assertLess(barred, state.index("sr_mod_fab_stock_value < sr_mq_head_cost"))
        self.assertLess(state.index("sr_mod_fab_stock_value < sr_mq_head_cost"), no_rate)
        self.assertIn("sr_mod_fab_stock_value >= sr_mq_head_cost", state[closed:])
        self.assertNotIn("sr_mod_fab_stock_cap", state)
        reason = _block(_read(DISPLAY), "sr_disp_mq_stop_reason")
        self.assertEqual(re.findall(r"value = (\d)", reason), ["3", "1"])
        # A head waiting for its window reads the months until it is built.
        months = _block(_read(DISPLAY), "sr_disp_mq_next_months")
        self.assertRegex(months, r"limit = \{ sr_mq_head_window_months > 0 \}\s*min = sr_mq_head_window_months")

    def test_every_state_has_its_words(self):
        gui = _read(GUI)
        row = gui[gui.index('text = "je_space_race_widget_mq_next_label"') - 2000:]
        row = row[:row.index("te_sr_mq_rows = {}")]
        for key in ("je_space_race_widget_mq_tt_stopped_site", "je_space_race_widget_mq_tt_stopped_fab",
                    "je_space_race_widget_mq_tt_full", "je_space_race_widget_mq_tt_window",
                    "je_space_race_widget_mq_tt_held", "je_space_race_widget_mq_tt_months",
                    "je_space_race_widget_mq_next_none", "je_space_race_widget_mq_next_full",
                    "je_space_race_widget_mq_next_held", "je_space_race_widget_mq_next_months"):
            self.assertIn(f"'{key}'", row)
        for n in (2, 3, 4, 5):
            self.assertIn(f"ScriptValue('sr_disp_mq_next_state'), '(CFixedPoint){n}' )", row)
        # A module built at an Orbital Yard reads "in N mo", with its own hover.
        self.assertIn("ScriptValue('sr_disp_mq_next_state'), '(CFixedPoint)6' ), 'je_space_race_widget_mq_tt_yard'", row)

class TabTest(unittest.TestCase):
    """The colonization status's tabs (UI pass design § 11): a row of four
    buttons on the client-side sr_tab (absent for Mission Control), over one
    part per tab, inside te_sr_solar_colonization_status so both hosts draw
    them. Each part is a type of its own, te_sr_solar_colonization_<tab>, so
    the window's full screen can lay the four out side by side (owner,
    2026-11-26; WideLayoutTest); the status's instance of each carries its
    tab's visible."""

    TABS = (("mission", "[Not( GetVariableSystem.Exists('sr_tab') )]", ["te_sr_status_sections"]),
            ("fleets", "[GetVariableSystem.HasValue('sr_tab', 'fleets')]",
             ["te_sr_sec_colony_fleets", "te_sr_sec_space_command", "te_sr_sec_space_fleets"]),
            ("colonies", "[GetVariableSystem.HasValue('sr_tab', 'colonies')]", ["te_sr_sec_colonies"]),
            ("system", "[GetVariableSystem.HasValue('sr_tab', 'system')]", ["te_sr_sec_solar_system"]))

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.status = _type_body(cls.gui, "te_sr_solar_colonization_status")

    def _instance(self, key):
        found = _instances(self.status, f"te_sr_solar_colonization_{key}")
        self.assertEqual(len(found), 1, key)
        return found[0]

    def test_each_tab_holds_its_sections(self):
        starts = []
        for key, _, sections in self.TABS:
            with self.subTest(tab=key):
                self.assertEqual(SC_TABS[len(starts)], key)
                part = _type_body(self.gui, f"te_sr_solar_colonization_{key}")
                found = [x for x in re.findall(r"^\t+(te_sr_sec_\w+|te_sr_status_sections) = \{", part, re.M)
                         if x != "te_sr_sec_windows"]
                self.assertEqual(found, sections)
                # as the status: its milestone's scripted GUI, the column's 520, the tabs' spacing
                for line in ("datacontext = \"[GetScriptedGui('sr_milestone_solar_colonization_sgui')]\"",
                             "minimumsize = { 520 -1 }", "direction = vertical", "spacing = 4"):
                    self.assertIn(line, part)
                starts.append(self.status.index(f"te_sr_solar_colonization_{key} = {{"))
        self.assertEqual(starts, sorted(starts), "the tabs' parts are out of order")
        # Every section sits in a tab: none left at the status's own level.
        self.assertEqual(re.findall(r"^\t\t(te_sr_sec_\w+|te_sr_status_sections) = \{", self.status, re.M), [])

    def test_each_part_shows_on_its_tab(self):
        """The status's instance carries the tab's visible, the part none of
        its own: a second visible would override the first (gui gotcha #17)."""
        for key, visible, _ in self.TABS:
            with self.subTest(tab=key):
                instance = self._instance(key)
                self.assertEqual(re.findall(r'(?m)^\t\t\tvisible = "(.*)"$', instance), [visible])
                part = _type_body(self.gui, f"te_sr_solar_colonization_{key}")
                self.assertNotRegex(part, r'(?m)^\t\tvisible = ')

    def test_mission_control_keeps_the_debris_row_in_the_journal(self):
        """The part's debris row sits in its own block, which the status fills
        with its sr_debris, the block every milestone's status has and the
        window's hosts empty (Orbit shows the row once); full screen empties
        the part's block itself (WideLayoutTest)."""
        part = _type_body(self.gui, "te_sr_solar_colonization_mission")
        self.assertRegex(part, r'blockoverride "status_debris" \{\s*block "sr_mission_debris" \{\s*'
                               r'te_sr_debris_row = \{\}\s*\}\s*\}')
        self.assertRegex(self._instance("mission"), r'blockoverride "sr_mission_debris" \{\s*block "sr_debris" \{\s*'
                                                    r'te_sr_debris_row = \{\}\s*\}\s*\}')
        self.assertEqual(self.gui.count('block "sr_mission_debris"'), 1)

    def test_the_default_tab_is_mission_control(self):
        first = re.search(r"^\t\t(te_sr_solar_colonization_\w+) = \{", self.status, re.M)
        self.assertEqual(first.group(1), "te_sr_solar_colonization_mission")
        self.assertIn('visible = "[Not( GetVariableSystem.Exists(\'sr_tab\') )]"', self._instance("mission"))

    def _row(self):
        return self.status[:self.status.index("te_sr_solar_colonization_mission = {")]

    def test_each_button_sets_its_tab_and_greys_on_it(self):
        row = self._row()
        buttons = _instances(row, r"te_sr_tab_button(?:_wide)?")
        self.assertEqual(len(buttons), 4)
        # Mission Control and Solar System need the wide button (the labels
        # test measures each type, not the instance that uses it).
        types = re.findall(r"\b(te_sr_tab_button(?:_wide)?) = \{", row)
        wants = (("mission", "GetVariableSystem.Exists('sr_tab')", "[GetVariableSystem.Clear('sr_tab')]", "te_sr_tab_button_wide"),
                 ("fleets", "Not( GetVariableSystem.HasValue('sr_tab', 'fleets') )", "[GetVariableSystem.Set('sr_tab', 'fleets')]", "te_sr_tab_button"),
                 ("colonies", "Not( GetVariableSystem.HasValue('sr_tab', 'colonies') )", "[GetVariableSystem.Set('sr_tab', 'colonies')]", "te_sr_tab_button"),
                 ("system", "Not( GetVariableSystem.HasValue('sr_tab', 'system') )", "[GetVariableSystem.Set('sr_tab', 'system')]", "te_sr_tab_button_wide"))
        self.assertEqual(types, [w[3] for w in wants])
        for button, (key, enabled, onclick, _) in zip(buttons, wants):
            with self.subTest(tab=key):
                self.assertIn(f'enabled = "[{enabled}]"', button)
                self.assertIn(f'onclick = "{onclick}"', button)
                self.assertIn(f'text = "je_space_race_widget_tab_{key}"', button)
                self.assertIn(f'tooltip = "je_space_race_widget_tab_{key}_tt"', button)
        # Set and Clear, never Toggle (FlagTest counts Toggle's flags).
        self.assertNotIn("Toggle('sr_tab')", self.gui)

    def test_the_tab_row_shows_while_the_entry_runs(self):
        row = self._row()
        m = re.search(r'flowcontainer = \{\s*direction = horizontal\s*parentanchor = hcenter\s*spacing = 4\s*visible = "([^"]+)"', row)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), "[JournalEntry.IsActive]")
        # Four buttons in the panel's 520: two of 96, two of 148, three gaps.
        widths = {t: int(re.search(r"size = \{ (\d+) 28 \}", _type_body(self.gui, t)).group(1))
                  for t in ("te_sr_tab_button", "te_sr_tab_button_wide")}
        used = [widths["te_sr_tab_button_wide" if "_wide = {" in m.group(0) else "te_sr_tab_button"]
                for m in re.finditer(r"\bte_sr_tab_button(?:_wide)? = \{", row)]
        self.assertLessEqual(sum(used) + 4 * (len(used) - 1), 520)

class ColonyTargetOpenerTest(unittest.TestCase):
    """Colony Fleets opens the colony target popup (UI pass design § 5): Change
    beside our target, with Clear kept; Choose on the two automatic rows."""

    OPEN = "onclick = \"[GetVariableSystem.Set('te_popup', 'sr_target')]\""

    @classmethod
    def setUpClass(cls):
        cls.text = _strip_comments(_read(GUI))

    def _rows(self):
        section = _type_body(self.text, "te_sr_sec_colony_fleets")
        out = []
        for m in re.finditer(r"\bte_sr_cf_dest_row = \{", section):
            out.append(section[m.end():_close(section, m.end() - 1)])
        return out

    def test_each_destination_row_opens_the_picker(self):
        rows = self._rows()
        self.assertEqual(len(rows), 4)   # the target's, Automatic's two, By Hand's (review of colony ships Stage 3)
        target, *automatic = rows
        self.assertIn(self.OPEN, target)
        self.assertIn('text = "je_space_race_widget_cf_change"', target)
        self.assertIn("GetScriptedGui('sr_cf_target_clear_sgui').Execute", target)
        self.assertLess(target.index("je_space_race_widget_cf_change"), target.index("sr_cf_target_clear_sgui"))
        for row in automatic:
            with self.subTest(row=row[:80]):
                self.assertIn(self.OPEN, row)
                self.assertIn('text = "je_space_race_widget_cf_choose"', row)
                self.assertNotIn("sr_cf_target_clear_sgui", row)

    def test_the_row_fits(self):
        row = _type_body(self.text, "te_sr_cf_dest_row")
        widths = [int(w) for w in re.findall(r"minimumsize = \{ (\d+) -1 \}", row)]
        self.assertEqual(len(widths), 2)            # the label and the value
        spacing = int(re.search(r"spacing = (\d+)", row).group(1))
        margin = int(re.search(r"margin = \{ (\d+) \d+ \}", row).group(1))
        # Two 66-wide buttons on the target row, the most it holds.
        self.assertLessEqual(sum(widths) + 2 * 66 + 3 * spacing + 2 * margin, 480)

class EarthAlertCellTest(unittest.TestCase):
    """The overview's Hostile Fleet cell (UI pass design § 9): under Full
    Colonies, while a hostile fleet is bound for Earth; red on 2."""

    def test_the_cell_reads_the_alert_values(self):
        gui = _read(GUI)
        m = re.search(r'te_banking_ov_cell = \{\s*visible = "([^"]+)"\s*tooltip = "je_space_race_widget_ovc_earth_tt"', gui)
        self.assertIsNotNone(m, "no Hostile Fleet cell")
        shows = ("ScriptValue('sr_disp_colonies_full'), '(CFixedPoint)1'",
                 "GreaterThanOrEqualTo_CFixedPoint( Country.MakeScope.ScriptValue('sr_disp_earth_hostile'), "
                 "'(CFixedPoint)1' )")
        # Shown by its own visible, and its row (shared with Base Room) shows
        # while either cell does.
        row = gui.rindex("flowcontainer = {", 0, m.start())
        row_shown = re.match(r'flowcontainer = \{\s*visible = "([^"]+)"', gui[row:]).group(1)
        self.assertTrue(row_shown.startswith("[Or( "), row_shown)
        for cond in shows:
            self.assertIn(cond, m.group(1))
            self.assertIn(cond, row_shown)
        self.assertIn("ScriptValue('sr_disp_ebase_shown')", row_shown)
        brace = gui.index("{", m.start())
        depth, i = 0, brace
        while True:
            depth += {"{": 1, "}": -1}.get(gui[i], 0)
            if depth == 0:
                break
            i += 1
        cell = gui[brace:i]
        loud = "EqualTo_CFixedPoint( Country.MakeScope.ScriptValue('sr_disp_earth_hostile'), '(CFixedPoint)2' )"
        self.assertRegex(cell, rf'visible = "\[{re.escape(loud)}\]"\s*text = "je_space_race_widget_ovc_earth_word_loud"')
        self.assertRegex(cell, rf'visible = "\[Not\( {re.escape(loud)} \)\]"\s*text = "je_space_race_widget_ovc_earth_word"')
        self.assertIn('text = "je_space_race_widget_ovc_earth_fig"', cell)
        loc = "\n".join(_read(p) for p in glob.glob(os.path.join(LOC_DIR, "*.yml")))
        self.assertRegex(loc, r'(?m)^ je_space_race_widget_ovc_earth_word_loud:0 "#R ')


class PrivateTest(unittest.TestCase):
    """What another country's Space Race tab leaves out, and what it keeps
    (National Info; spec 2026-11-02-charts-help-national-info §§ 6.4, 6.7).
    Left out, under te_own_country_only: each milestone's live sections
    (Mission Control's approach, funding and setbacks, the Rivals, the colony
    fleets and Space Command) and Open Journal Entry, which read the player's
    entry; the overview's approach and setback-risk cells and its exact
    progress bar; solar colonization's staging and "what needs us" cells; the
    exact-progress column of the country's own Space Powers row; the other
    powers' rows, which are the viewer's list and the viewer's estimates; and
    the strike readiness row, the player's own case for a strike. What another
    country's panel draws is the walk test_te_system_tab_bodies.py's
    BindingTest makes (panel_view)."""

    ROOT = {"te_sr_wide_sections"}
    PRIVATE = ("te_sr_sec_control", "te_sr_sec_rivals", "te_sr_rival_row", "te_sr_status_sections",
               "te_sr_power_lead_own", "te_sr_power_lead_band", "te_sr_ov_staged", "te_sr_sec_colonies",
               "te_sr_sec_colony_fleets", "te_sr_sec_space_command", "te_sr_sec_space_fleets",
               "te_sr_sec_solar_system", "te_sr_action_button") + tuple(f"te_sr_{m}_status" for m in CONTROLLED)

    @classmethod
    def setUpClass(cls):
        cls.types = mod_types()
        cls.view = panel_view(cls.ROOT, cls.types)
        cls.loc = load_loc()
        cls.keys = panel_loc_keys(cls.ROOT, cls.types, cls.loc)

    def _hidden(self, type_name, anchor):
        """Whether the anchor's end (inside a widget it opens) is left out."""
        body = self.types[type_name].body
        self.assertIn(anchor, body, type_name)
        return in_spans(body.index(anchor) + len(anchor), self.view.skip[type_name])

    def test_the_players_own_parts_are_left_out(self):
        drawn = type_closure(self.ROOT, self.types)
        for name in self.PRIVATE:
            with self.subTest(type=name):
                self.assertIn(name, drawn, "the player's own panel still draws it")
                self.assertNotIn(name, self.view.open, f"another country's panel draws {name}")

    def test_the_entrys_sections_and_link_are_the_players(self):
        body = self.types["te_sr_window_milestones"].body
        spans = self.view.skip["te_sr_window_milestones"]
        # the guards, and the live sections full screen moves to a column of
        # their own (the frame's emptied block), which sit inside a guard
        guards = guard_spans(body)
        moved = [(a, b) for a, b, x in block_defaults(body)
                 if x in {f"sr_window_{m}_live" for m in window_gen.SR_OWN_COLUMN}]
        self.assertEqual(len(moved), len(window_gen.SR_OWN_COLUMN))
        # and each header's width, which the full-screen composer fills with its column's 520 (spec § 7.1)
        sized = [(a, b) for a, b, x in block_defaults(body) if x == window_gen.SR_HEADER_HOOK]
        self.assertEqual(len(sized), len(ALL) + 1)    # each entry's header and the idle note's
        self.assertEqual(sorted(spans), sorted(guards + moved + sized))
        for a, _ in moved:
            self.assertTrue(in_spans(a, guards), "a moved block outside the player's own part")
        frames = [m.start() for m in re.finditer(r"\bte_system_tab_frame = \{", body)] + [len(body)]
        self.assertEqual(len(frames) - 1, len(ALL))
        for m, start, end in zip(ALL, frames, frames[1:]):
            with self.subTest(milestone=m):
                frame = body[start:end]
                self.assertIn('blockoverride "tab_country" {}', frame)
                entry = start + frame.index(f"GetPlayerJournalEntry('je_space_race_{m}')")
                self.assertTrue(in_spans(entry, spans), "the entry's datacontext outside the guard")
                self.assertTrue(in_spans(start + frame.index("OpenJournalEntryPanel"), spans))
                overview = "te_sr_overview_transit = {}" if m in window_gen.SR_TRANSIT else f"te_sr_{m}_overview = {{}}"
                self.assertFalse(in_spans(start + frame.index(overview), spans), "the overview is the player's")

    def test_the_overviews_private_cells_are_the_players(self):
        for anchor in ('block "sr_status_standard"', 'block "sr_risk_lit"', "te_sr_ov_bar_row = {"):
            with self.subTest(anchor=anchor):
                self.assertTrue(self._hidden("te_sr_overview_milestone", anchor))
        for anchor in ('block "sr_third_cells"', "te_sr_ov_band_row = {", "te_sr_ov_programme = {}"):
            with self.subTest(anchor=anchor):
                self.assertFalse(self._hidden("te_sr_overview_milestone", anchor))
        # the band shows only for another country, the bar only for the player:
        # one of the two whenever the row shows
        body = self.types["te_sr_overview_milestone"].body
        band = body[body.index("te_sr_ov_band_row = {"):]
        self.assertEqual(re.search(r'visible = "(.*)"', band).group(1), "[Not( Country.IsLocalPlayer )]")
        solar = "te_sr_solar_colonization_overview"
        for anchor in ("te_sr_ov_staged = {", 'tooltip = "je_space_race_widget_ovc_colonies_tt"',
                       'tooltip = "je_space_race_widget_ovc_earth_tt"'):
            with self.subTest(anchor=anchor):
                self.assertTrue(self._hidden(solar, anchor))
        self.assertFalse(self._hidden(solar, "te_sr_ov_pie = {"))

    def test_the_other_powers_are_the_players(self):
        for anchor in ("GetList('sr_powers_list')", '"je_space_race_widget_powers_others"',
                       "te_sr_power_lead_own = {"):
            with self.subTest(anchor=anchor):
                self.assertTrue(self._hidden("te_sr_sec_powers", anchor))
        self.assertFalse(self._hidden("te_sr_sec_powers", 'datacontext = "[Country.GetCapital]"'))
        self.assertTrue(self._hidden("te_sr_sec_orbit", 'tooltip = "te_orbit_strike_tt"'))
        self.assertFalse(self._hidden("te_sr_sec_orbit", "te_sr_debris_row = {}"))

    def test_no_empty_row_for_another_country(self):
        """A guarded part whose own row has a visible sits in a wrapper that
        also asks Country.IsLocalPlayer, so another country's column keeps no
        empty row (spacing) where it would be."""
        solar = self.types["te_sr_solar_colonization_overview"].body
        for value, inner in (("sr_launch_staged_shown", "te_sr_ov_staged"),
                             ("sr_disp_colonies_contested", "flowcontainer")):
            with self.subTest(part=inner):
                self.assertRegex(solar, rf'flowcontainer = \{{\s*visible = "\[And\( Country\.IsLocalPlayer, [^"]*'
                                        rf"ScriptValue\('{value}'\)[^\"]*\]\"[^{{}}]*{inner} = \{{\s*"
                                        r"using = te_own_country_only")

    # The other half (spec § 6.4's Shown column: "milestones reached, program
    # icons, colonies and a progress band"): what another country's panel
    # still draws, so a guard that hides too much fails too. A type whose root
    # carries the guard is in view.open but draws nothing, so each must also
    # keep its root out of view.skip.
    SHOWN = ("te_sr_window_milestones", "te_sr_overview_milestone", "te_sr_overview_transit", "te_sr_ov_first",
             "te_sr_ov_icon_label", "te_sr_ov_band_row", "te_sr_ov_pie", "te_sr_ov_programme", "te_sr_ov_prog_cell",
             "te_sr_ov_prog_cell_interstellar", "te_sr_sec_powers", "te_sr_power_row", "te_sr_power_cell",
             "te_sr_power_cell_interstellar", "te_sr_sec_orbit", "te_sr_debris_row", "te_sr_sec_colonies_brief",
             "te_sr_colony_brief_rows", "te_sr_colony_brief_row", "te_sr_value_row", "te_sr_panel") \
        + tuple(f"te_sr_{m}_overview" for m in CONTROLLED)

    def test_another_country_sees_its_milestones_program_colonies_and_band(self):
        for name in self.SHOWN:
            with self.subTest(type=name):
                self.assertIn(name, self.view.open, f"another country's panel doesn't draw {name}")
                body = self.types[name].body
                self.assertNotIn((0, len(body)), self.view.skip[name], f"{name}'s root is the player's own")
        shown = [f"je_space_race_widget_band_{m}" for m in CONTROLLED] + ["je_space_race_widget_band_tt"]
        shown += [f"je_space_race_widget_power_prog_{m}" for m in CONTROLLED if m != "interstellar_probe"]
        shown += ["je_space_race_widget_power_prog_interstellar", "je_space_race_widget_ov_first_claimed",
                  "je_space_race_widget_ov_first_open", "je_space_race_widget_ov_programme_tt_ni",
                  "je_space_race_widget_ov_idle", "je_space_race_widget_ov_idle_tt_ni", "je_space_race_widget_ov_stage",
                  "je_space_race_widget_ov_worlds_tt_theirs", "te_window_space_race_idle_note_theirs",
                  "je_space_race_widget_colonies_header", "je_space_race_widget_colonies_held_label",
                  "je_space_race_widget_colonies_held_figure", "je_space_race_widget_colonies_brief_empty",
                  "je_space_race_widget_orbit_satellites_ni_label", "je_space_race_widget_orbit_strikes_label",
                  "je_space_race_widget_orbit_moratorium_label", "te_debris_row", "te_debris_row_tt",
                  "te_debris_row_tt_cleaners_ni", "te_orbit_satellites_tt_ni", "te_orbit_strikes_tt",
                  "te_orbit_moratorium_tt_ni", "je_space_race_widget_profile_solar_colonization_ni"]
        shown += [f"te_orbit_satellites_tt_{w}_ni" for w in ("disrupted", "cooldown", "exposed", "none")]
        shown += [f"je_space_race_widget_prog_{m}_ni" for m in ROW if m not in ("interstellar", "solar_colonization")]
        shown += ["je_space_race_widget_prog_solar_colonization"]
        shown += [f"je_space_race_widget_prog_interstellar_{n}_ni" for n in range(4)]
        self.assertEqual([k for k in shown if k not in self.keys], [], "another country's panel doesn't render these")
        # and the player's own words, which it doesn't: the rewards (what
        # winning would earn us), and the keys whose "we"/"our" the player
        # keeps while another country reads the _ni twin (I3)
        mine = ["je_space_race_widget_ov_worlds_tt_ours", "te_window_space_race_idle_note_ours",
                "je_space_race_widget_ov_risk_tt", "je_space_race_widget_pace_tt",
                "je_space_race_widget_powers_others", "te_orbit_strike_tt"]
        mine += [f"je_space_race_widget_reward_{m}" for m in RACING]
        mine += [k[:-len("_ni")] for k in shown if k.endswith("_ni")]
        mine += ["je_space_race_widget_orbit_satellites_label"]
        # what an overview passes to the guarded cells and bar row through a
        # blockoverride (the exact progress, the risk, the approach's cost):
        # the walk follows the override to its block (#1368)
        mine += [f"je_space_race_widget_{part}_{m}" for m in CONTROLLED
                 for part in ("progress", "risk", "ov_safe", "ov_ambitious")]
        for key in mine:
            with self.subTest(key=key):
                self.assertNotIn(key, self.keys)

    # Another country's progress is the estimate, never the exact figure, and
    # nothing of its plans (spec § 6.4; review of #1367, I4). The band's three
    # values and its text read only the open band, sr_disp_rival_* with the
    # country as viewer and rival; and the parts another country sees (the
    # band row, the Program row, the first-to-finish cell, the country's own
    # Space Powers row, Orbit and the colonies brief, with what the overviews
    # pass into them) read none of the player's own figures. Both branches of
    # a SelectLocalization on Country.IsLocalPlayer count: the parts are
    # shared, and the player's exact figure has its own row, the bar.
    EXACT = re.compile(r"^(sr_progress_\w+|sr_disp_progress_frac_(?!interstellar_results$)\w+|sr_pace_rate_\w+"
                       r"|sr_risk_shown_\w+|sr_disp_status_\w+|sr_funding_\w+|sr_disp_cost_\w+|sr_launch_staged_\w+)$")
    SHARED = ("te_sr_ov_band_row", "te_sr_ov_programme", "te_sr_ov_first", "te_sr_power_row", "te_sr_sec_orbit",
              "te_sr_sec_colonies_brief")
    FED = ("sr_third_cells", "sr_band_text", "sr_band_lo", "sr_band_hi", "sr_band_est")  # overviews' blockoverrides

    @staticmethod
    def _overrides(body, name):
        return [body[m.end() - 1:_close(body, m.end() - 1) + 1]
                for m in re.finditer(rf'blockoverride "{name}" \{{', body)]

    def test_the_band_is_the_estimate(self):
        gui = _read(GUI)
        for m in CONTROLLED:
            body = _type_body(gui, f"te_sr_{m}_overview")
            for part in ("lo", "hi", "est"):
                with self.subTest(milestone=m, value=part):
                    got = [re.sub(r"\s+", " ", o) for o in self._overrides(body, f"sr_band_{part}")]
                    self.assertEqual(got, ["{ value = \"[FixedPointToFloat( GuiScope.SetRoot( Country.MakeScope )."
                                           f"AddScope( 'sr_rival', Country.MakeScope ).ScriptValue('sr_disp_rival_{part}_{m}')"
                                           " )]\" }"])
            with self.subTest(milestone=m, value="text"):
                self.assertEqual([re.sub(r"\s+", " ", o) for o in self._overrides(body, "sr_band_text")],
                                 [f'{{ text = "je_space_race_widget_band_{m}" }}'])
                band = self.loc[f"je_space_race_widget_band_{m}"]
                self.assertEqual(re.findall(r"'(\w+)'", band), ["sr_rival", f"sr_disp_rival_lo_{m}",
                                                                "sr_rival", f"sr_disp_rival_hi_{m}"])
                self.assertEqual(band.count("GuiScope.SetRoot( Country.MakeScope ).AddScope( 'sr_rival', "
                                            "Country.MakeScope )"), 2)
        # the band's hover reads nothing but the band
        for key in loc_closure({"je_space_race_widget_band_tt"}, self.loc):
            with self.subTest(hover=key):
                self.assertEqual([n for n in re.findall(r"'(\w+)'", self.loc[key])
                                  if n != "sr_rival" and not n.startswith("sr_disp_rival_")], [])
        self.assertIn('tooltip = "je_space_race_widget_band_tt"', self.types["te_sr_ov_band_row"].body)

    def test_the_shared_parts_read_no_exact_figure(self):
        drawn = sorted(t for t in type_closure(self.SHARED, self.types) if t in self.view.open)
        texts = {t: unguarded(self.types[t].body, self.view.skip[t]) for t in drawn}
        gui = _read(GUI)
        for m in CONTROLLED:
            body = _type_body(gui, f"te_sr_{m}_overview")
            for name in self.FED:
                for n, text in enumerate(self._overrides(body, name)):
                    texts[f"te_sr_{m}_overview {name} {n}"] = unguarded(text)
        keys = set()
        for text in texts.values():
            keys |= gui_keys(text, self.loc)
        keys = loc_closure(keys, self.loc)
        found = [(where, n) for where, text in sorted(texts.items()) for n in re.findall(r"'([\w.\-]+)'", text)
                 if self.EXACT.match(n)]
        found += [(k, n) for k in sorted(keys) for n in re.findall(r"'([\w.\-]+)'", self.loc[k]) if self.EXACT.match(n)]
        self.assertEqual(found, [], "an exact figure or the player's plans in a part another country sees")
        # what the walk covers, so the check can't pass on nothing
        for name in ("te_sr_ov_band_row", "te_sr_ov_prog_cell", "te_sr_ov_prog_cell_interstellar", "te_sr_ov_first",
                     "te_sr_power_cell", "te_sr_sec_orbit", "te_sr_debris_row", "te_sr_colony_brief_row"):
            self.assertIn(name, drawn)
        for key in ("je_space_race_widget_band_tt", "je_space_race_widget_band_suborbital",
                    "je_space_race_widget_prog_suborbital", "je_space_race_widget_prog_suborbital_ni",
                    "je_space_race_widget_prog_interstellar_2", "je_space_race_widget_power_prog_suborbital",
                    "te_orbit_satellites_tt_ni", "te_debris_row_tt", "je_space_race_widget_ov_first_claimed"):
            self.assertIn(key, keys)
        self.assertTrue(self.EXACT.match("sr_disp_progress_frac_suborbital"))
        self.assertFalse(self.EXACT.match("sr_disp_progress_frac_interstellar_results"))

    # The player's own words (I3, review of #1367): each key that speaks as
    # "we" keeps its text from before National Info, and another country's
    # panel reads a neutral twin, <key>_ni, chosen on Country.IsLocalPlayer
    # where the key is used. The phrase pinned is the one the twin drops.
    OURS = {
        "je_space_race_widget_orbit_satellites_label": "Our Satellites",
        "te_orbit_satellites_tt": "#header Our Satellites#!",
        "te_orbit_satellites_tt_disrupted": "has disrupted our orbital network",
        "te_orbit_satellites_tt_cooldown": "We were struck",
        "te_orbit_satellites_tt_exposed": "at war with us",
        "te_orbit_satellites_tt_none": "We have nothing in orbit",
        "te_asat_moratorium_detail_bound": "In force, and we are a party",
        "te_asat_moratorium_detail_not_bound": "In force, but we are not a party",
        "te_debris_row_tt_cleaners": "Ours: #v [Country.MakeScope.ScriptValue('te_debris_removal_country')|2]#!",
        "je_space_race_widget_ov_programme_tt": "a flag marks one we were first to",
        "je_space_race_widget_ov_idle_tt": "The colonies we hold keep their modifiers.",
        "je_space_race_widget_prog_interstellar_1": "before its data reaches us",
        "je_space_race_widget_prog_interstellar_2": "Its data reaches us in",
        "je_space_race_solar_colonization_status_complete": "Our civilization's presence",
        "sr_prog_state_first": "#G achieved, and we were first#!",
        "sr_prog_state_signal_received": "#G the signal has reached us#!",
    }

    def test_the_player_keeps_ours(self):
        loc, gui = self.loc, _read(GUI)
        for key, phrase in self.OURS.items():
            with self.subTest(key=key):
                self.assertIn(phrase, loc[key])
                self.assertNotIn("JournalEntry", loc[key])
                self.assertNotIn("GetPlayer", loc[key])
        # the twins, and where each is chosen
        label = "je_space_race_widget_orbit_satellites"
        self.assertEqual(loc[f"{label}_ni_label"], "Satellites")
        self.assertIn(f"SelectLocalization( Country.IsLocalPlayer, '{label}_label', '{label}_ni_label' )", gui)
        for key in ("te_orbit_satellites_tt", "te_orbit_moratorium_tt", "je_space_race_widget_ov_programme_tt",
                    "je_space_race_widget_ov_idle_tt", "je_space_race_widget_profile_solar_colonization") + tuple(
                    f"je_space_race_widget_prog_{m}" for m in ROW[:6]) + tuple(
                    f"je_space_race_widget_prog_interstellar_{n}" for n in range(4)):
            with self.subTest(dispatch=key):
                self.assertIn(f"tooltip = \"[SelectLocalization( Country.IsLocalPlayer, '{key}', '{key}_ni' )]\"", gui)
                self.assertIn(f"{key}_ni", loc)
        for word in ("disrupted", "cooldown", "exposed", "none"):
            with self.subTest(sub=word):
                self.assertIn(f"'te_orbit_satellites_tt_{word}' )", loc["te_orbit_satellites_tt"])
                self.assertIn(f"'te_orbit_satellites_tt_{word}_ni' )", loc["te_orbit_satellites_tt_ni"])
                self.assertNotRegex(loc[f"te_orbit_satellites_tt_{word}_ni"], r"\b(we|We|us|our|Our)\b")
        self.assertEqual(loc["te_orbit_satellites_tt_ni"].replace("_ni'", "'"),
                         loc["te_orbit_satellites_tt"].replace("#header Our Satellites#!", "#header Satellites#!"))
        self.assertIn("[AddLocalizationIf( Country.IsLocalPlayer, 'te_debris_row_tt_cleaners' )]"
                      "[AddLocalizationIf( Not( Country.IsLocalPlayer ), 'te_debris_row_tt_cleaners_ni' )]",
                      loc["te_debris_row_tt_cleaners_line"])
        self.assertIn("'te_debris_row_tt_cleaners_line'", loc["te_debris_row_tt"])
        # the Program row's hovers for another country use the third-person
        # sr_power_prog_<m>, the Space Powers row's
        for m in ROW[:6]:
            with self.subTest(prog=m):
                self.assertIn(f"[Country.GetCustom('sr_power_prog_{m}')]", loc[f"je_space_race_widget_prog_{m}_ni"])
        self.assertIn("$sr_power_state_data_received$", loc["je_space_race_widget_prog_interstellar_3_ni"])
        # the custom loc twins: the same branches, the _ni keys in place of the player's
        debris = _read(os.path.join(REPO, "common", "customizable_localization", "te_orbital_debris_custom_loc.txt"))
        self.assertEqual(_block(debris, "te_asat_moratorium_detail_ni").replace("_ni\n", "\n"),
                         _block(debris, "te_asat_moratorium_detail"))
        self.assertIn("GetCustom('te_asat_moratorium_detail_ni')", loc["te_orbit_moratorium_tt_ni"])
        custom = _read(CUSTOM_LOC)
        flat = lambda b: re.sub(r"\s+", " ", _strip_comments(b)).strip()
        self.assertEqual(flat(_block(custom, "sr_solar_colonization_profile_ni")).replace("_complete_ni", "_complete"),
                         flat(_block(custom, "sr_solar_colonization_profile")))
        self.assertIn("GetCustom('sr_solar_colonization_profile_ni')",
                      loc["je_space_race_widget_profile_solar_colonization_ni"])
        # the rewards are the player's alone, as before
        for m in RACING:
            with self.subTest(reward=m):
                self.assertIn("#bold If we are the first nation to do this:#!", loc[f"je_space_race_widget_reward_{m}"])
                self.assertIn(f"SelectLocalization( Country.IsLocalPlayer, 'je_space_race_widget_reward_{m}', "
                              "'te_tt_blank' )", gui)
        self.assertEqual(loc["te_tt_blank"], "")

    def test_another_countrys_colonies_read_it(self):
        """te_sr_colony_brief_rows (gen_solar_sites.py): one row per site,
        shown while the country holds it, with its settlers under Simple and
        Full Colonies, all read on Country."""
        rows = self.types["te_sr_colony_brief_rows"].body
        self.assertEqual(rows.count("te_sr_colony_brief_row = {"), len(gss.SITES))
        for s in gss.SITES:
            with self.subTest(site=s.key):
                self.assertIn(f"[EqualTo_CFixedPoint( Country.MakeScope.ScriptValue('sr_disp_site_{s.key}'), "
                              "'(CFixedPoint)1' )]", rows)
                self.assertIn(f'text = "sr_site_name_{s.key}"', rows)
        self.assertEqual(READ.findall(rows), [])
        brief = self.types["te_sr_sec_colonies_brief"].body
        self.assertIn('visible = "[Not( Country.IsLocalPlayer )]"', brief)
        self.assertEqual(READ.findall(brief), [])


class ScriptTooltipTest(unittest.TestCase):
    """The text a read-only scripted GUI's tooltip prints for another
    country's panel reads the shown country, not the player (spec
    2026-11-02-charts-help-national-info § 6.4). Orbit's Strikes hover is
    te_asat_record_sgui's ExecuteTooltip: its lines come from the effect's
    custom_tooltip keys, which no panel's loc closure reached when this was
    written (BindingTest follows them since #1361; this holds the lines by
    name). They read the scripted GUI's root (SCOPE.GetRootScope, the
    form covert_last_exposed_sgui ships), or nothing at all."""

    TOOLTIP = re.compile(r"GetScriptedGui\('(\w+)'\)\.(?:ExecuteTooltip|IsValidTooltip|IsShownTooltip)")
    PRINTS = re.compile(r"\bcustom_tooltip(?:_no_bullet)?\s*=\s*(?:\{[^{}]*?\btext\s*=\s*)?([\w.$\-]+)")

    @classmethod
    def setUpClass(cls):
        cls.types = mod_types()
        cls.view = panel_view(PrivateTest.ROOT, cls.types)
        cls.loc = load_loc()
        cls.sguis = {}
        for path in sorted(glob.glob(os.path.join(REPO, "common", "scripted_guis", "*.txt"))):
            text = _strip_comments(_read(path))
            for m in re.finditer(r"(?m)^(\w+)\s*=\s*\{", text):
                cls.sguis[m.group(1)] = text[m.end():_close(text, m.end() - 1)]

    def test_no_datacontext_tooltip_is_drawn_unguarded(self):
        for name in self.view.open:
            with self.subTest(type=name):
                self.assertNotRegex(unguarded(self.types[name].body, self.view.skip[name]),
                                    r"(?<![\w'])ScriptedGui\.(?:ExecuteTooltip|IsValidTooltip|IsShownTooltip)")

    def test_the_printed_lines_read_the_shown_country(self):
        found = set()
        for name in self.view.open:
            found |= set(self.TOOLTIP.findall(unguarded(self.types[name].body, self.view.skip[name])))
        for key in panel_loc_keys(PrivateTest.ROOT, self.types, self.loc):
            found |= set(self.TOOLTIP.findall(self.loc[key]))
        self.assertEqual(found, {"te_asat_record_sgui"})
        printed = set(self.PRINTS.findall(self.sguis["te_asat_record_sgui"]))
        self.assertEqual(printed, {"te_asat_record_last", "te_asat_record_last_unnamed", "te_asat_record_none"})
        reads = {k: READ.findall(self.loc[k]) for k in loc_closure(printed, self.loc, own=False)}
        self.assertEqual({k: r for k, r in reads.items() if r}, {})


class WideLayoutTest(unittest.TestCase):
    """te_sr_wide_sections, the window's full-screen Space Race (spec
    2026-11-02-te-window-wide-mode § 7), in three columns
    (te_ui_columns_three), each under the gate its narrow run carries. Solar
    colonization's four tabs lie side by side with no tab buttons (owner,
    2026-11-26, after a column of their own from 2026-11-05): Mission Control
    and the Solar System stay in its frame, under the overview and above
    Program Effects and Open Journal Entry, in the first column with the
    other milestones under way; Colonies takes the second; Fleets heads the
    third, above Space Powers and Orbit. How the Space Race Works is the Help
    page."""

    # te_sr_window_<m>_<part>: (m, part), the generated wrappers of the tabs moved out of the frame
    LIVE = {f"te_sr_window_{m}_{part}": (m, part)
            for m, parts in window_gen.SR_OWN_COLUMN.items() for part in parts}
    # the tabs the frame keeps in its first column: what te_sr_wide_sections fills its block with
    KEPT = {"solar_colonization": ("mission", "system")}

    def setUp(self):
        self.wide = _strip_comments(_type_body(_read(GUI), "te_sr_wide_sections"))
        self.generated = _strip_comments(_read(window_gen.GUI_OUT))

    def test_the_columns(self):
        columns = assert_wide_matches_narrow(self, "te_sr_wide_sections", layout=("te_sr_tab_body", "te_sr_tab_layout"),
                                             split={name: "te_sr_window_milestones" for name in self.LIVE})
        self.assertEqual(columns, [
            ["te_sr_window_milestones"],
            ["te_sr_window_solar_colonization_colonies"],
            ["te_sr_window_solar_colonization_fleets", "te_sr_sec_powers", "te_sr_sec_orbit"]])
        self.assertIn("type te_sr_wide_sections = te_ui_columns_three", _read(GUI))

    def test_every_tab_once_and_no_tab_buttons(self):
        """Each of the four tabs full screen exactly once, in the frame's block
        or in a column of its own, so none hides behind a button."""
        self.assertEqual(set(window_gen.SR_OWN_COLUMN), set(self.KEPT))
        for m, kept in self.KEPT.items():
            with self.subTest(milestone=m):
                self.assertEqual(sorted(kept + window_gen.SR_OWN_COLUMN[m]), sorted(SC_TABS))
        drawn = re.findall(r"\b(te_sr_(?:window_)?solar_colonization_\w+) = \{", self.wide)
        self.assertEqual(drawn, ["te_sr_solar_colonization_mission", "te_sr_solar_colonization_system",
                                 "te_sr_window_solar_colonization_colonies", "te_sr_window_solar_colonization_fleets"])
        self.assertNotIn("te_sr_tab_button", self.wide)

    def test_the_first_column_keeps_mission_control_and_the_solar_system(self):
        """The first column's milestones fill each split frame's block with the
        tabs it keeps, Mission Control's debris row out (Orbit shows it once),
        and nothing else besides each header's width: the frame keeps its
        header, overview, Program Effects and Open Journal Entry. The side
        panel's te_sr_tab_body leaves the blocks alone."""
        milestones = _instances(self.wide, "te_sr_window_milestones")
        self.assertEqual(len(milestones), 1)
        for m, kept in self.KEPT.items():
            with self.subTest(milestone=m):
                opener = f'blockoverride "sr_window_{m}_live" {{'
                self.assertEqual(milestones[0].count(opener), 1)
                at = milestones[0].index(opener) + len(opener) - 1
                filled = [milestones[0][at + 1:_close(milestones[0], at)]]
                self.assertEqual(re.findall(r"\b(te_\w+) = \{", filled[0]), [f"te_sr_{m}_{t}" for t in kept])
                mission = _instances(filled[0], f"te_sr_{m}_mission")
                self.assertEqual(len(mission), 1)
                self.assertRegex(mission[0], r'^\s*blockoverride "sr_mission_debris" \{\s*\}\s*\}$')
                self.assertRegex(filled[0], rf'te_sr_{m}_system = \{{\}}')
        rest = milestones[0][:-1]
        for m in self.KEPT:
            opener = rest.index(f'blockoverride "sr_window_{m}_live" {{')
            rest = rest[:opener] + rest[_close(rest, rest.index("{", opener)) + 1:]
        rest = re.sub(r'blockoverride "sr_window_header_size" \{\s*size = \{ 520 44 \}\s*\}', "", rest, count=1)
        self.assertEqual(rest.strip(), "")
        frames = _type_body(self.generated, "te_sr_window_milestones")
        for m in self.KEPT:
            with self.subTest(milestone=m):
                opener = f'block "sr_window_{m}_live" {{'
                self.assertEqual(frames.count(opener), 1)
                start = frames.index(opener) + len(opener) - 1
                block = frames[start:_close(frames, start) + 1]
                self.assertEqual(re.findall(r"\b(te_\w+) = \{", block), [f"te_sr_{m}_status"])
                self.assertNotIn("OpenJournalEntryPanel", block)
                # under the overview, above Program Effects and Open Journal Entry
                self.assertLess(frames.index(f"te_sr_{m}_overview = {{}}"), frames.index(opener))
                after = frames[frames.index(opener):]
                self.assertLess(after.index("te_sr_program_effects = {}"), after.index("OpenJournalEntryPanel"))
        narrow = _type_body(_read(GUI), "te_sr_tab_body")
        self.assertIn("te_sr_window_milestones = {}", narrow)
        self.assertNotIn('blockoverride "sr_window_', narrow)

    def test_each_moved_tab_is_the_frames_live_part(self):
        """te_sr_window_<m>_<part> draws its tab under the frame's gates: the
        entry shown for the Country on its root, then the player's own, with
        the entry's datacontext on the guard's child."""
        for name, (m, part) in self.LIVE.items():
            with self.subTest(type=name):
                body = _type_body(self.generated, name)
                gate = (f"GetScriptedGui('te_window_space_race_{m}_sgui')"
                        ".IsShown( GuiScope.SetRoot( Country.MakeScope ).End )")
                # its one visible, on the root: the inner levels gate by template
                # (Colonies' section besides, by its own open/closed key)
                section = body.find("te_sr_sec_colonies = {")
                gates = body if section < 0 else body[:section]
                self.assertEqual(re.findall(r'^\s*visible = "(.*)"$', gates, re.M), [f"[{gate}]"])
                self.assertIn("minimumsize = { 520 -1 }", body)
                self.assertRegex(body, re.compile(
                    r"flowcontainer = \{\s*using = te_own_country_only\s*minimumsize = \{ 520 -1 \}\s*direction = vertical"
                    r"\s*ignoreinvisible = yes\s*flowcontainer = \{\s*"
                    rf"datacontext = \"\[GetPlayerJournalEntry\('je_space_race_{m}'\)\]\"", re.S))
                drawn = "te_sr_sec_colonies" if part == "colonies" else f"te_sr_{m}_{part}"
                self.assertEqual(re.findall(r"\b(te_\w+) = \{", body), [drawn])

    def test_colonies_start_folded_in_full_screen_only(self):
        """Colonies costs the most frames of any section, so full screen draws
        it folded, on a key of its own that is set while it is open (#2080);
        the side panel's stays open until folded."""
        body = _type_body(self.generated, "te_sr_window_solar_colonization_colonies")
        opened = "GetVariableSystem.Exists('sr_full_colonies_open')"
        fills = {"colonies_onclick": "onclick = \"[GetVariableSystem.Toggle('sr_full_colonies_open')]\"",
                 "colonies_showmore": f'visible = "[Not( {opened} )]"',
                 "colonies_showless": f'visible = "[{opened}]"',
                 "colonies_visible": f'visible = "[{opened}]"'}
        got = dict(re.findall(r'blockoverride "(\w+)" \{\s*(.*?)\s*\}\n', body))
        self.assertEqual(got, fills)
        section = _strip_comments(_type_body(_read(GUI), "te_sr_sec_colonies"))
        self.assertEqual(re.findall(r'\bblock "(colonies_\w+)"', section), list(fills))
        self.assertNotIn("sr_full_colonies_open", _read(GUI))
        # the tab's type holds that section alone, under the scripted GUI context the column repeats
        tab = _type_body(_read(GUI), "te_sr_solar_colonization_colonies")
        self.assertEqual(re.findall(r"\b(te_\w+) = \{", tab), ["te_sr_sec_colonies"])
        context = re.search(r"datacontext = .*", tab).group(0)
        self.assertIn(context, body)

    def test_the_colonies_column_closes_up_without_them(self):
        """Column 2 shows only while Colonies would draw: the entry shown for
        the Country, and the Country the player's own (te_own_country_only), so
        another milestone, or another country's in National Info, leaves two
        columns, not an empty 520 between them. Fleets, in column 3, gates
        itself the same way and leaves Space Powers and Orbit there."""
        own = re.search(r'^\s*visible = "\[(.*)\]"$',
                        _type_body(self.generated, "te_sr_window_solar_colonization_colonies"), re.M).group(1)
        shown = re.findall(r'blockoverride "column_2_visible" \{\s*visible = "(.*)"\s*\}', self.wide)
        self.assertEqual(shown, [f"[And( {own}, Country.IsLocalPlayer )]"])
        fleets = re.search(r'^\s*visible = "\[(.*)\]"$',
                           _type_body(self.generated, "te_sr_window_solar_colonization_fleets"), re.M).group(1)
        self.assertEqual(fleets, own)
        self.assertNotIn("column_1_visible", self.wide)
        self.assertNotIn("column_3_visible", self.wide)

    def test_the_window_mounts_it_full_screen(self):
        tab = next(t for t in window_gen.TABS if t.key == "space_race")
        self.assertEqual((tab.layout, tab.wide), ("te_sr_tab_layout", "te_sr_wide_sections"))


if __name__ == "__main__":
    unittest.main()
