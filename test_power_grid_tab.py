"""The Power Grids tab of the Timeline Extended window and a Grid Transfer
Station's building panel section (gui/te_grid_widgets.gui): every fixed-width
cell fits its longest text at its font, the tab's structure (three sections,
National Generation in the overview's frame, the full-screen columns), what it reads (the grid record of
te_grid_record_effect, through guarded script values and the country's and
hubs' lists), its gates and checklist, every key defined, and the Generation
panel's table of what each power plant method makes (GenerationTableTest).

The width budget is test_banking_layout.py's (the style guide's rule 3): GUI
units per character for each font, plus 10%, read from this file's own
te_grid_fontsize_* templates.

Run: python3 test_power_grid_tab.py
"""
import os
import re
import unittest

from gui_test_helpers import assert_wide_matches_narrow
from scripts.generators import gen_te_systems_window as window_gen
from test_banking_layout import MARGIN, _all_loc, _block_from, _read, _type_body

REPO = os.path.dirname(os.path.abspath(__file__))
GUI = os.path.join(REPO, "gui", "te_grid_widgets.gui")
BUILDING_PANEL = os.path.join(REPO, "gui", "building_details_panel.gui")
POPUPS = os.path.join(REPO, "gui", "te_popups.gui")
VALUES = os.path.join(REPO, "common", "script_values", "power_grid_values.txt")
TAB_SGUIS = os.path.join(REPO, "common", "scripted_guis", "te_system_tab_sguis.txt")
TRIGGERS = os.path.join(REPO, "common", "scripted_triggers", "power_grid_triggers.txt")
EFFECTS = os.path.join(REPO, "common", "scripted_effects", "power_grid_effects.txt")
ON_ACTIONS = os.path.join(REPO, "common", "on_actions", "power_grid_on_actions.txt")
LOC_DIR = os.path.join(REPO, "localization", "english")
# The longest a printed figure can be: a count four digits, a `|K` figure five
# characters ("99.9K"), a share four ("100%").
NUMBER = "9999"
KILO = "99.9K"
SHARE = "100%"
# Money at |D: abbreviated, as "99.9M"; signed (|D+=) as "+99.9M".
MONEY = "99.9M"
SIGNED_MONEY = "+99.9M"
# The longest state name a cell is held to: vanilla's longest English ones run
# about 20 characters ("North Rhine-Westphalia" is 22, and wraps: the State and
# Grid columns are multiline).
STATE = "Mecklenburg-Pomerania"
# The Generation panel's sources, in the panel's order (te_grid_mix_panel).
SOURCES = ("coal", "oil", "hydro", "nuclear", "renewable", "fusion", "space_solar")

_SIZES = {m.group(1): int(m.group(2)) for m in re.finditer(
    r"template te_grid_fontsize_(\w+) \{\s*fontsize = (\d+)", _read(GUI))}
UNITS = {"row": 10.0 / 20 * _SIZES["row"], "heading": 10.0 / 20 * _SIZES["heading"],
         "overview": 8.6 / 16 * _SIZES["overview"]}


def _txt_block(text, name):
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert m, f"no {name}"
    return _block_from(text, m.end() - 1)


def _no_comments(text):
    return re.sub(r"#[^\n]*", "", text)


class _Budget:
    @classmethod
    def setUpClass(cls):
        cls.loc = _all_loc()
        cls.gui = _read(GUI)

    def shown(self, key, number=NUMBER, depth=0):
        """The widest text the key can show: splices and concepts resolved,
        formatting stripped, any data read at the cell's longest figure."""
        v = self.loc.get(key)
        self.assertIsNotNone(v, key)
        self.assertLess(depth, 6, key)
        v = re.sub(r"\$(\w+)\$", lambda m: self.shown(m.group(1), number, depth + 1), v)
        v = re.sub(r"\[(concept_\w+)\]", lambda m: self.shown(m.group(1), number, depth + 1), v)
        v = re.sub(r"\[[^\[\]]*\]", number, v)
        v = v.replace("@money!", "\u00a3")
        v = re.sub(r"#[A-Za-z_]+(?:;\S*)? ", "", v).replace("#!", "")
        return v.replace("\\n", "")

    def fits(self, key, cell, number=NUMBER):
        width, font = cell
        text = self.shown(key, number)
        need = len(text) * UNITS[font] * MARGIN
        self.assertLessEqual(need, width, f"{key} shows {text!r}: {need:.0f} units in a {width} {font} cell")

    def box(self, text, anchor):
        """(width, font) of the textbox around `anchor`, from the markup: its
        max_width, or its maximumsize's width."""
        at = text.index(anchor)
        start = text.rindex("textbox = {", 0, at)
        tb = _block_from(text, start + len("textbox = "))
        self.assertIn(anchor, tb)
        m = re.search(r"max_width = (\d+)", tb) or re.search(r"maximumsize = \{ (\d+) -1 \}", tb)
        font = re.search(r"using = te_grid_fontsize_(\w+)", tb).group(1)
        return int(m.group(1)), font

    def type_box(self, typ, block):
        return self.box(_type_body(self.gui, typ), 'block "%s"' % block)


class WidthTest(_Budget, unittest.TestCase):
    """Every fixed-width cell fits its longest text (style guide rule 3: no
    "..." on anything a player reads)."""

    def test_type_sizes_are_the_templates(self):
        self.assertEqual(_SIZES, {"row": 17, "heading": 20, "overview": 16})
        self.assertNotRegex(self.gui, r"using = fontsize_")

    def test_overview_cells(self):
        cell = _type_body(self.gui, "te_grid_ov_cell")
        x = int(re.search(r"position = \{ (\d+) 2 \}", cell).group(1))
        width = int(re.search(r"size = \{ (\d+) 70 \}", cell).group(1))
        column = width - x - 6
        for block in ("caption", "word", "fig"):
            self.assertEqual(self.type_box("te_grid_ov_cell", block), (column, "overview"))
        keys = sorted(set(re.findall(r"['\"](te_grid_ov_\w+_(?:cap|word|fig)\w*)['\"]", self.gui)))
        self.assertEqual(len([k for k in keys if k.endswith("_cap")]), 8)
        for key in keys:
            with self.subTest(key=key):
                number = KILO if key in ("te_grid_ov_sent_fig", "te_grid_ov_received_fig") else (
                    SHARE if key.startswith("te_grid_ov_efficiency") else (
                        MONEY if key in ("te_grid_ov_cost_fig", "te_grid_ov_profit_fig") else NUMBER))
                self.fits(key, (column, "overview"), number)

    def test_headings(self):
        for panel, key, right, number in (("te_grid_grids_panel", "te_grid_grids_header", "te_grid_grids_asof", NUMBER),
                                          ("te_grid_stations_panel", "te_grid_stations_header", "te_grid_stations_count",
                                           NUMBER)):
            with self.subTest(panel=panel):
                self.assertIn(f'text = "{key}"', _type_body(self.gui, panel))
                self.assertIn(f'text = "{right}"', _type_body(self.gui, panel))
                self.fits(key, self.type_box("te_grid_heading", "heading_text"))
                self.fits(right, self.type_box("te_grid_heading", "heading_right"), number)

    def test_generation_rows(self):
        row = _type_body(self.gui, "te_grid_mix_row")
        widths = [int(w) for w in re.findall(r"maximumsize = \{ (\d+) -1 \}", row)]
        icon = int(re.search(r"icon = \{\s*size = \{ (\d+) \d+ \}", row).group(1))
        bar = int(re.search(r"default_progressbar_horizontal = \{\s*size = \{ (\d+) \d+ \}", row).group(1))
        spacing = int(re.search(r"spacing = (\d+)", row).group(1))
        self.assertEqual(icon + bar + sum(widths) + 4 * spacing, 480)
        label, amount, share = (self.box(row, f'block "row_{b}"') for b in ("label", "amount", "share"))
        for src in SOURCES:
            with self.subTest(source=src):
                self.fits(f"te_grid_mix_{src}", label)
                self.fits(f"te_grid_mix_{src}_amount", amount, KILO)
                self.fits(f"te_grid_mix_{src}_amount_small", amount, "999")
                self.fits(f"te_grid_mix_{src}_share", share, SHARE)
        panel = _type_body(self.gui, "te_grid_mix_panel")
        self.assertIn("te_grid_national_heading = {}", panel)
        heading = _type_body(self.gui, "te_grid_national_heading")
        self.assertIn("tiny_flag = {", heading)
        # The flag reads the tab's Country, as every other figure in the panel does.
        self.assertNotIn("datacontext", heading)
        self.fits("te_grid_mix_header", self.box(heading, '"te_grid_mix_header"'))
        self.fits("te_grid_mix_total", self.box(heading, "'te_grid_mix_total'"), KILO)
        self.fits("te_grid_mix_total_small", self.box(heading, "'te_grid_mix_total'"), "999")
        # Flag (vanilla's tiny_flag is 27 by 18, gui/shared/flags.gui), a gap of 7, the
        # heading and the total fill the 480 row, as te_grid_heading's do.
        flag = 27
        x = int(re.search(r"position = \{ (\d+) 0 \}", heading).group(1))
        name, total = self.box(heading, '"te_grid_mix_header"')[0], self.box(heading, "'te_grid_mix_total'")[0]
        self.assertEqual(x - flag, 7)
        self.assertEqual(x + name + total, 480)

    def test_grid_card(self):
        card = _type_body(self.gui, "te_grid_card")
        self.fits("te_grid_card_name", self.box(card, '"te_grid_card_name"'), STATE)
        self.fits("te_grid_card_size", self.box(card, '"te_grid_card_size"'))
        half = (int(re.search(r"maximumsize = \{ (\d+) -1 \}", _type_body(self.gui, "te_grid_cell")).group(1)), "row")
        for key, number in (("te_grid_card_supply", SHARE), ("te_grid_card_supply_no_demand", NUMBER),
                            ("te_grid_card_price", SHARE), ("te_grid_card_sent", KILO),
                            ("te_grid_card_delivered", KILO), ("te_grid_card_sent_small", "999"),
                            ("te_grid_card_delivered_small", "999")):
            with self.subTest(key=key):
                self.assertRegex(card, rf"['\"]{key}['\"]")
                self.fits(key, half, number)
        countries = self.box(card, '"te_grid_card_countries"')
        self.fits("te_grid_card_countries", countries)
        self.fits("te_grid_card_markets", self.box(card, '"te_grid_card_markets"'))
        # two halves and their spacing fill the row
        self.assertEqual(2 * half[0] + 8, 480)
        # The flags follow the Countries label directly: the label is as wide as its text (no
        # minimumsize), not a half-row cell (2026-11-24: the flags started a third of the way
        # across). Its widest, the spacing and twelve flags fit the row.
        label = _block_from(card, card.rindex("textbox = {", 0, card.index('"te_grid_card_countries"')) + len("textbox = "))
        self.assertNotIn("minimumsize", label)
        self.assertIn("autoresize = yes", label)
        row = card[card.rindex("flowcontainer = {", 0, card.index('"te_grid_card_countries"')):]
        gap = int(re.search(r"spacing = (\d+)", row).group(1))
        slot = int(re.search(r"addcolumn = (\d+)", row).group(1))
        slots = int(re.search(r"datamodel_wrap = (\d+)", row).group(1))
        self.assertLessEqual(countries[0] + gap + slot * slots, 480)

    def test_grid_card_generation(self):
        """The grid's generation: its total on a 480 line, then a chip a source (icon and
        share) on one row: seven chips and their spacing fill 480."""
        card = _type_body(self.gui, "te_grid_card")
        line = self.box(card, "'te_grid_card_mix_small', 'te_grid_card_mix_none'")
        self.assertEqual(line, (480, "row"))
        self.fits("te_grid_card_mix", line, KILO)
        self.fits("te_grid_card_mix_small", line, "999")
        self.fits("te_grid_card_mix_none", line)
        chip = _type_body(self.gui, "te_grid_card_mix_chip")
        icon = int(re.search(r"icon = \{\s*size = \{ (\d+) \d+ \}", chip).group(1))
        share = self.box(chip, 'block "chip_share"')
        gap = int(re.search(r"spacing = (\d+)", chip).group(1))
        # the chips' row: the last spacing before the first chip
        between = int(re.findall(r"spacing = (\d+)", card[:card.index("te_grid_card_mix_chip = {")])[-1])
        self.assertEqual(card.count("te_grid_card_mix_chip = {"), len(SOURCES))
        self.assertEqual(len(SOURCES) * (icon + gap + share[0]) + (len(SOURCES) - 1) * between, 480)
        for src in SOURCES:
            with self.subTest(source=src):
                self.fits(f"te_grid_card_mix_{src}_share", share, SHARE)

    def test_station_columns(self):
        """State, Mode (an icon in a fixed cell), Flow, a gutter, Grid, Balance and Staff fill the
        480 row (2026-11-24: Flow and Grid were one column, "9.97K New York"; 2026-12-15: Balance)."""
        cells = _type_body(self.gui, "te_grid_station_cells")
        widths = [int(w) for w in re.findall(r"maximumsize = \{ (\d+) -1 \}", cells)]
        fixed = [int(w) for w in re.findall(r"widget = \{\s*size = \{ (\d+) \d+ \}", cells)]
        spacing = int(re.search(r"spacing = (\d+)", cells).group(1))
        self.assertEqual(len(widths) + len(fixed), 7)
        self.assertEqual(sum(widths) + sum(fixed) + spacing * 6, 480)
        mode, gutter = fixed
        head = {"state": "te_grid_st_col_state", "flow": "te_grid_st_col_flow",
                "grid": "te_grid_st_col_grid", "balance": "te_grid_st_col_balance",
                "staff": "te_grid_st_col_staff"}
        for col, key in head.items():
            with self.subTest(head=col):
                self.fits(key, self.type_box("te_grid_station_cells", f"cell_{col}"))
        # The Mode heading fills the icon's cell, no wider.
        head_mode = self.box(_type_body(self.gui, "te_grid_station_head"), '"te_grid_st_col_mode"')
        self.assertEqual(head_mode[0], mode)
        self.fits("te_grid_st_col_mode", head_mode)
        icon = _type_body(self.gui, "te_grid_station_mode_icon")
        self.assertLessEqual(int(re.search(r"size = \{ (\d+) \d+ \}", icon).group(1)), mode)
        flow = self.type_box("te_grid_station_cells", "cell_flow")
        self.fits("te_grid_st_flow", flow, KILO)
        self.fits("te_grid_st_flow_small", flow, "999")
        self.fits("te_grid_st_balance", self.type_box("te_grid_station_cells", "cell_balance"), SIGNED_MONEY)
        staff = self.type_box("te_grid_station_cells", "cell_staff")
        for key in ("te_grid_st_staff_full", "te_grid_st_staff_short"):
            self.fits(key, staff, SHARE)
        self.fits("te_grid_st_none", self.type_box("te_grid_station_cells", "cell_grid"))
        # The figures are right-aligned, so their digits line up, and the name after them is
        # left-aligned past a gutter, so the two never run together.
        def box(col):
            return _block_from(cells, cells.rindex("textbox = {", 0, cells.index(f'block "cell_{col}"')) + len("textbox = "))
        for col in ("flow", "balance", "staff"):
            self.assertIn("align = right|nobaseline", box(col))
        for col in ("state", "grid"):
            self.assertIn("align = left|nobaseline", box(col))
        self.assertGreaterEqual(gutter + 2 * spacing, 16)
        self.assertLess(cells.index('block "cell_flow"'), cells.index(f"size = {{ {gutter} 1 }}"))
        self.assertLess(cells.index(f"size = {{ {gutter} 1 }}"), cells.index('block "cell_grid"'))
        # A state's or a hub's name wraps rather than elides.
        for col in ("state", "grid"):
            self.assertIn("multiline = yes", box(col))
            self.assertNotIn("elide", box(col))

    def test_building_rows(self):
        row = _type_body(self.gui, "te_grid_kv_row")
        label = self.box(row, 'block "row_label"')
        value = self.box(row, 'block "row_value"')
        self.assertEqual(label[0] + value[0], 480)
        for key in ("TE_STATE_GRID_ROW_MODE", "TE_STATE_GRID_ROW_MOVED", "TE_STATE_GRID_ROW_HUB",
                    "te_grid_bld_supply_label", "te_grid_bld_price_label", "TE_STATE_GRID_ROW_EFFICIENCY",
                    "te_grid_st_col_staff"):
            with self.subTest(key=key):
                self.fits(key, label)
        for key, number in (("te_grid_bld_flow", KILO), ("te_grid_bld_flow_small", "999"), ("te_grid_bld_supply", SHARE),
                            ("te_grid_bld_price", SHARE), ("te_grid_bld_efficiency", SHARE),
                            ("te_grid_st_staff", SHARE), ("te_grid_st_staff_short", SHARE)):
            with self.subTest(key=key):
                self.fits(key, value, number)
        # The label's hover is on the value too.
        self.assertEqual(row.count('block "row_tooltip"'), 2)


class StructureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)

    def test_the_bom(self):
        with open(GUI, "rb") as f:
            head = f.read(6)
        self.assertEqual(head[:3], b"\xef\xbb\xbf")
        self.assertNotEqual(head[3:6], b"\xef\xbb\xbf")

    def test_the_sections_in_order(self):
        body = _type_body(self.gui, "te_grid_tab_body")
        content = body[body.index('block "te_grid_tab_layout"'):]
        self.assertEqual(re.findall(r"^\t+(te_grid_\w+_panel) = \{\}", content, re.M),
                         ["te_grid_overview_panel", "te_grid_grids_panel", "te_grid_stations_panel",
                          "te_grid_next_panel"])
        # National Generation is in the overview's frame, after the boxes and the Bloc partners
        # line, so it reads as the country's and not as a grid's (owner, 2026-11-14).
        overview = _type_body(self.gui, "te_grid_overview_panel")
        frame = _block_from(overview, overview.index("te_grid_panel = {") + len("te_grid_panel = "))
        self.assertEqual(overview.count("te_grid_mix_panel = {}"), 1)
        self.assertIn("te_grid_mix_panel = {}", frame)
        self.assertLess(frame.index("te_grid_ov_bloc_tt"), frame.index("te_grid_mix_panel = {}"))
        self.assertNotIn("te_grid_panel = {", _type_body(self.gui, "te_grid_mix_panel"))
        # The frame stacks the boxes and National Generation, not side by side.
        self.assertIn("direction = vertical", _type_body(self.gui, "te_grid_panel"))
        self.assertIn("GetVariableSystem.Set('te_popup', 'help_power_grids')", body)
        self.assertIn('blockoverride "tab_open_journal" {}', body)
        self.assertIn("te_window_power_grids_tab_sgui", body[body.index('blockoverride "tab_gate"'):])

    def test_a_hidden_child_leaves_no_gap(self):
        """Every flowcontainer with a child that can be hidden sets ignoreinvisible, so a hidden
        line (the overview's Bloc partners outside a bloc, a source with no generation) leaves no
        blank row (the review of 2026-11-14 found the overview's without it)."""
        text = _no_comments(self.gui)

        def block(s, at):
            """(body, end) of the brace block opening at s[at] == '{'."""
            depth = 0
            for i in range(at, len(s)):
                depth += {"{": 1, "}": -1}.get(s[i], 0)
                if depth == 0:
                    return s[at + 1:i], i
            raise AssertionError("unbalanced")

        def own_and_children(body):
            """The body's own text at its top level, and its child blocks' bodies."""
            own, children, i = [], [], 0
            while i < len(body):
                if body[i] == "{":
                    inner, i = block(body, i)
                    children.append(inner)
                else:
                    own.append(body[i])
                i += 1
            return "".join(own), children

        def hideable(child):
            # its own visible, or one its instance passes through a *visible block
            return (re.search(r"\bvisible = ", own_and_children(child)[0])
                    or re.search(r'(?m)^\s*blockoverride "\w*visible"', child))

        checked = 0
        for m in re.finditer(r"(?:\bflowcontainer = |= flowcontainer )\{", text):
            own, children = own_and_children(block(text, m.end() - 1)[0])
            if any(hideable(c) for c in children):
                checked += 1
                with self.subTest(line=text.count("\n", 0, m.start()) + 1):
                    self.assertRegex(own, r"\bignoreinvisible = yes\b")
        self.assertGreater(checked, 5)
        # The overview's own, which holds the Bloc partners line.
        overview = _type_body(self.gui, "te_grid_overview_panel")
        inner = overview[overview.index("flowcontainer = {"):overview.index("te_grid_ov_cell = {")]
        self.assertIn("ignoreinvisible = yes", inner)

    def test_the_columns(self):
        columns = assert_wide_matches_narrow(self, "te_grid_wide_sections",
                                             layout=("te_grid_tab_body", "te_grid_tab_layout"))
        # one section to a column, in the tab's order (2026-11-24: 435, 500 and 360 in a great power's 2032, where
        # two columns ran 940 beside 360), and Next Steps under the stations, the shortest (2026-11-27); none hides
        # while the tab is open (Next Steps' own gate, the local player's, is its type's), so no column takes a gate
        self.assertEqual(columns, [["te_grid_overview_panel"], ["te_grid_grids_panel"],
                                   ["te_grid_stations_panel", "te_grid_next_panel"]])
        self.assertNotIn("_visible", _type_body(self.gui, "te_grid_wide_sections"))

    def test_the_registry(self):
        tab = next(t for t in window_gen.TABS if t.key == "power_grids")
        self.assertEqual((tab.row, tab.body, tab.layout, tab.wide),
                         (1, "te_grid_tab_body", "te_grid_tab_layout", "te_grid_wide_sections"))
        self.assertTrue(tab.public)
        # No game rule: always on the strip, greyed with its checklist until a station is built or queued.
        self.assertIsNone(tab.strip)
        self.assertEqual(tab.unlock, "te_window_power_grids_tab_unlock_sgui")
        self.assertEqual([t.key for t in window_gen.TABS if t.row == 1][-1], "power_grids")
        self.assertIn("power_grids", window_gen.NI_ORDER)

    def test_the_gates(self):
        sguis = _read(TAB_SGUIS)
        gate = _no_comments(_txt_block(sguis, "te_window_power_grids_tab_sgui"))
        shown = gate[gate.index("is_shown"):gate.index("ai_is_valid")]
        # The research, or a station held without it; nothing that walks buildings, since the
        # gate is read several times a frame while the window is open (the PR's review).
        self.assertIn("has_technology_researched = electrical_capacitors", shown)
        self.assertIn("any_scope_state = { has_building = building_grid_transfer_station }", shown)
        for walk in ("any_scope_building", "te_grid_state_has_station", "every_", "ordered_"):
            self.assertNotIn(walk, shown)
        unlock = _txt_block(sguis, "te_window_power_grids_tab_unlock_sgui")
        self.assertIn("is_valid = { te_grid_tab_unlocked = yes }", unlock)
        checklist = _no_comments(_txt_block(_read(TRIGGERS), "te_grid_tab_unlocked"))
        # One line, the gate itself, so a met checklist is an open tab.
        self.assertEqual(checklist.count("custom_tooltip = {"), 1)
        gate_or = re.sub(r"\s+", " ", shown[shown.index("OR = {"):])
        check_or = re.sub(r"\s+", " ", checklist[checklist.index("OR = {"):])
        self.assertTrue(gate_or.startswith(check_or.rstrip(" }")), (gate_or, check_or))
        for body in (gate, unlock):
            self.assertNotIn("scope:", body)

    def test_the_help_popup_is_in_the_root(self):
        self.assertEqual(len(re.findall(r"^\tte_power_grids_help_popup = \{\}$", _read(POPUPS), re.M)), 1)
        popup = _type_body(self.gui, "te_power_grids_help_popup")
        self.assertIn("te_power_grids_help_body = {}", popup)
        self.assertIn("help_power_grids", popup)

    def test_lists_read_the_record(self):
        grids = _type_body(self.gui, "te_grid_grids_panel")
        # The first five and the rest under Show All (GUI review C6, #2706), as the Stations table's ten.
        hubs = "Country.MakeScope.GetList('te_grid_hubs')"
        more = f"GreaterThan_int32( GetDataModelSize( {hubs} ), '(int32)5' )"
        for form in ("DataModelFirst", "DataModelSkipFirst"):
            self.assertEqual(grids.count(f"datamodel = \"[{form}( {hubs}, '(int32)5' )]\""), 1)
        rest = _block_from(grids, grids.rindex("flowcontainer = {", 0, grids.index("DataModelSkipFirst(")))
        self.assertIn(f"visible = \"[And( GetVariableSystem.Exists('te_grid_grids_all_open'), {more} )]\"", rest)
        self.assertIn(f'visible = "[{more}]"', grids)
        loc = _all_loc()
        self.assertIn(f"GetDataModelSize( {hubs} )", loc["te_grid_grids_show_all"])
        for key in ("te_grid_grids_show_first", "te_grid_grids_show_tt"):
            self.assertRegex(loc[key], r"\b5\b")
        self.assertRegex(_type_body(self.gui, "te_grid_card_rows"),
                         r'te_grid_card = \{\s*datacontext = "\[Scope\.GetState\]"')
        stations = _type_body(self.gui, "te_grid_stations_panel")
        for form in ("DataModelFirst", "DataModelSkipFirst"):
            self.assertIn(f"datamodel = \"[{form}( Country.MakeScope.GetList('te_grid_stations'), '(int32)10' )]\"",
                          stations)
        self.assertEqual(stations.count("te_grid_station_rows = {"), 2)
        self.assertRegex(_type_body(self.gui, "te_grid_station_rows"),
                         r'item = \{\s*te_grid_station_row = \{\s*datacontext = "\[Scope\.GetState\]"')
        # A row whose state changed hands since the last run waits for the next one.
        row = _type_body(self.gui, "te_grid_station_row")
        self.assertIn('visible = "[ObjectsEqual( State.GetOwner, Country.Self )]"', row)
        card = _type_body(self.gui, "te_grid_card")
        self.assertIn("datamodel = \"[State.MakeScope.GetList('te_grid_rec_capitals')]\"", card)
        # A country through its capital (gotcha #15).
        self.assertRegex(card, r'datacontext = "\[Scope\.GetState\]"[\s\S]*tiny_flag = \{\s*datacontext = "\[State\.GetCountry\]"')
        effects = _read(EFFECTS)
        for name in ("te_grid_hubs", "te_grid_stations", "te_grid_rec_capitals"):
            self.assertIn(f"add_to_variable_list = {{ name = {name} ", effects)

    def test_the_stations_table_follows_its_list(self):
        """A station built since the last run is in the live count but not yet in the list,
        so the note and the table read the list, or the section is a header with no rows."""
        panel = _type_body(self.gui, "te_grid_stations_panel")
        empty = "IsDataModelEmpty( Country.MakeScope.GetList('te_grid_stations') )"
        note = panel[panel.rindex("te_grid_note = {", 0, panel.index('"te_grid_stations_none"')):]
        self.assertIn(f'visible = "[{empty}]"', note[:note.index("}")])
        table = panel[panel.index("flowcontainer = {", panel.index('"te_grid_stations_none"')):]
        self.assertIn(f'visible = "[Not( {empty} )]"', table[:table.index("te_grid_station_head")])

    def test_the_selections(self):
        """Each two-way text picks the right branch."""
        card = _type_body(self.gui, "te_grid_card")
        self.assertIn("text = \"[SelectLocalization( GreaterThan_CFixedPoint( State.MakeScope.ScriptValue('te_grid_rec_demand_disp'), "
                      "'(CFixedPoint)0' ), 'te_grid_card_supply', 'te_grid_card_supply_no_demand' )]\"", card)
        section = _type_body(self.gui, "te_grid_building_section")
        self.assertIn("text = \"[SelectLocalization( GreaterThan_CFixedPoint( State.MakeScope.ScriptValue('te_grid_region_demand_disp'), "
                      "'(CFixedPoint)0' ), 'te_grid_bld_supply', 'te_grid_bld_supply_no_demand' )]\"", section)
        row = _type_body(self.gui, "te_grid_station_row")
        self.assertIn("ScriptValue('te_grid_electricity_moved_disp'), '(CFixedPoint)999' ), 'te_grid_st_flow', "
                      "'te_grid_st_flow_small' )", row)
        self.assertIn("ScriptValue('te_grid_hub_disp'), '(CFixedPoint)0' ), 'te_grid_st_grid', 'te_grid_st_none' )", row)
        self.assertIn("'(CFixedPoint)0' ), 'TE_STATE_GRID_ROW_HUB_TT', 'te_grid_st_no_grid_tt' )", row)
        overview = _type_body(self.gui, "te_grid_overview_panel")
        for good, none in (("te_grid_ov_grids_word", "te_grid_ov_grids_word_none"),
                           ("te_grid_ov_grids_fig", "te_grid_ov_grids_fig_none"),
                           ("te_grid_ov_agreements_word", "te_grid_ov_agreements_word_none")):
            self.assertIn(f"'(CFixedPoint)0' ), '{good}', '{none}' )", overview)
        # no count printed beside a plural noun ("1 stations"): such figures are "Label: N"
        loc = _all_loc()
        for key in ("te_grid_card_size", "te_grid_ov_grids_fig", "te_grid_ov_agreements_word", "te_grid_bld_hub"):
            self.assertNotRegex(loc[key], r"\]#?!? (stations|partners|grids)\b", key)

    def test_the_tabs_figures(self):
        """What each figure counts (each a mutation the review named)."""
        values = _no_comments(_read(VALUES))
        # Sent and Received: the live figures the run stores (StoredFlowsTest).
        sent, received = _txt_block(values, "te_grid_tab_sent_live"), _txt_block(values, "te_grid_tab_received_live")
        self.assertIn("te_grid_mode_disp = 1", sent)
        self.assertIn("te_grid_mode_disp = 2", received)
        self.assertIn("te_grid_mode_disp = 1", _txt_block(values, "te_grid_tab_senders_live"))
        self.assertIn("te_grid_mode_disp = 2", _txt_block(values, "te_grid_tab_receivers_live"))
        for body in (sent, received):
            self.assertIn("add = te_grid_electricity_moved_disp", body)
        # In reach: the run's land and cable reach, each still no partner now, read live (2026-11-27).
        reach = _txt_block(values, "te_grid_tab_reach_disp")
        self.assertIn("variable = te_grid_missed_capitals", reach)
        self.assertIn("te_grid_link_open = yes", reach)
        self.assertIn("exists = this", reach)
        on_grid = _txt_block(values, "te_grid_tab_on_grid_disp")
        for cond in ("has_building = building_grid_transfer_station", "has_variable = te_grid_hub"):
            self.assertIn(cond, on_grid)
        staffing = _txt_block(values, "te_grid_station_staffing_disp")
        # The station by the engine's lookup, not a walk of the state's buildings: every row reads it
        # every frame (2026-11-24).
        self.assertRegex(staffing, r"b:building_grid_transfer_station \?= \{\s*add = occupancy\s*\}")
        self.assertNotIn("every_scope_building", staffing)
        # Agreements live from the treaties, not the run's list (refreshed only while the country has a station).
        partners = _txt_block(values, "te_grid_tab_partners_disp")
        self.assertIn("every_scope_treaty", partners)
        self.assertIn("any_scope_article = { has_type = grid_interconnection_agreement }", partners)
        self.assertIn("subtract = te_grid_rec_delivered_disp", _txt_block(values, "te_grid_rec_losses_disp"))
        self.assertIn("value = te_grid_rec_sent_disp", _txt_block(values, "te_grid_rec_losses_disp"))

    def test_the_grids_demand_is_on_every_member(self):
        """A grid nothing uses power on has a ratio of 0, as has one with demand and no supply,
        so the building panel's Supply reads the grid's demand, stored beside the ratio."""
        effects = _no_comments(_read(EFFECTS))
        balance = _txt_block(effects, "te_grid_balance_region_effect")
        self.assertIn("set_variable = { name = te_grid_region_demand value = local_var:te_grid_sum_consumption }", balance)
        for name in ("te_grid_idle_station_effect", "te_grid_clear_state_effect"):
            self.assertIn("remove_variable = te_grid_region_demand", _txt_block(effects, name))

    def test_every_value_read_is_defined_and_guarded(self):
        values = _read(VALUES)
        defined = set(re.findall(r"(?m)^(\w+) = \{", values))
        loc = _all_loc()
        keys = set(re.findall(r'"(\w+)"', self.gui)) | set(re.findall(r"'(\w+)'", self.gui))
        text = self.gui + "\n".join(loc[k] for k in keys if k in loc)
        reads = set(re.findall(r"ScriptValue\('(\w+)'\)", text))
        self.assertTrue(reads)
        self.assertLessEqual(reads, defined)
        # Each of the tab's own reads a variable only behind a has_variable (or reads none).
        for name in sorted(r for r in reads if r.startswith(("te_grid_rec_", "te_grid_tab_"))):
            with self.subTest(value=name):
                body = _no_comments(_txt_block(values, name))
                for var in set(re.findall(r"\bvar:(\w+)", body)):
                    # read only under the if that tests it
                    self.assertRegex(body, rf"limit = \{{ has_variable = {var} \}}\s*value = var:{var}\b")
                    self.assertEqual(body.count(f"var:{var}"), 1, var)
                for lst in set(re.findall(r"\n\s*variable = (\w+)", body)):
                    self.assertIn(f"has_variable_list = {lst}", body)

    def test_every_key_exists(self):
        loc = _all_loc()
        keys = set(re.findall(r'\b(?:text|tooltip) = "([A-Za-z]\w*)"', self.gui))
        keys |= set(re.findall(r", '((?:te_grid|TE_STATE_GRID)\w*)'", self.gui))
        keys |= {"te_window_tab_power_grids", "te_window_tab_power_grids_tt", "te_window_tab_power_grids_locked_tt",
                 "te_grid_tab_unlock_tech_tt"}
        self.assertEqual(sorted(k for k in keys if k not in loc and not k.endswith("_sgui")), [])

    def test_no_control_in_the_tab(self):
        """The tab shows another country all of it (National Info), so it has
        no control: no scripted GUI's Execute, no onclick but the "?" and the
        Grids list's and Stations table's Show All, which only toggle what the panel shows (a
        GetVariableSystem key, client-side)."""
        for name in ("te_grid_overview_panel", "te_grid_mix_panel", "te_grid_national_heading", "te_grid_mix_row",
                     "te_grid_grids_panel", "te_grid_stations_panel", "te_grid_card", "te_grid_card_rows", "te_grid_card_mix_chip",
                     "te_grid_station_row", "te_grid_station_rows", "te_grid_station_cells"):
            with self.subTest(type=name):
                body = _type_body(self.gui, name)
                self.assertNotIn("Execute", body)
                clicks = re.findall(r'onclick = "([^"]*)"', body)
                flag = {"te_grid_stations_panel": "te_grid_stations_all_open",
                        "te_grid_grids_panel": "te_grid_grids_all_open"}.get(name)
                if flag:
                    self.assertEqual(clicks, [f"[GetVariableSystem.Toggle('{flag}')]"])
                else:
                    self.assertEqual(clicks, [])


class StationsTableTest(unittest.TestCase):
    """The Stations table (2026-11-24): the first ten rows and the rest under Show All, as the
    Demographics tab's Largest Cities (owner, 2026-11-03); the mode an icon with its word on hover;
    a full staff dimmed and a shortfall red."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.loc = _all_loc()
        cls.panel = _type_body(cls.gui, "te_grid_stations_panel")

    def test_ten_shown_and_the_rest_under_show_all(self):
        counts = re.findall(r"DataModel(?:First|SkipFirst)\( Country\.MakeScope\.GetList\('te_grid_stations'\), "
                            r"'\(int32\)(\d+)' \)", self.panel)
        self.assertEqual(len(counts), 2)
        n = counts[0]
        self.assertEqual(counts, [n, n])
        # Show All shows while more than n are listed, says how many there are, and its other
        # face says n.
        self.assertIn(f"GreaterThan_int32( GetDataModelSize( Country.MakeScope.GetList('te_grid_stations') ), "
                      f"'(int32){n}' )", self.panel)
        self.assertIn("GetDataModelSize( Country.MakeScope.GetList('te_grid_stations') )",
                      self.loc["te_grid_stations_show_all"])
        self.assertRegex(self.loc["te_grid_stations_show_first"], rf"\b{n}\b")
        self.assertRegex(self.loc["te_grid_stations_show_tt"], rf"\b{n}\b")
        # Rule 7: the flag is named for its default, and the rest start hidden: _open.
        flag = "te_grid_stations_all_open"
        self.assertIn(f"onclick = \"[GetVariableSystem.Toggle('{flag}')]\"", self.panel)
        self.assertIn(f"SelectLocalization( Not( GetVariableSystem.Exists('{flag}') ), 'te_grid_stations_show_all', "
                      "'te_grid_stations_show_first' )", self.panel)
        # The first n stand outside the flag's container; the rest's datamodel inside it, so
        # while it is closed none of their rows is built or read.
        first, rest = self.panel.index("DataModelFirst("), self.panel.index("DataModelSkipFirst(")
        start = self.panel.rindex("flowcontainer = {", 0, rest)
        container = _block_from(self.panel, start)
        self.assertLess(first, start)
        own = container[:container.index("te_grid_station_rows = {")]
        # ... and only while more than n are listed: the flag is the panel's, so it outlives the
        # country it was set on, and DataModelSkipFirst asked to skip more than a list holds logs
        # "Trying to reshape data model with negative count" every frame (seen in game 2026-11-24).
        more = (f"GreaterThan_int32( GetDataModelSize( Country.MakeScope.GetList('te_grid_stations') ), "
                f"'(int32){n}' )")
        self.assertIn(f"visible = \"[And( GetVariableSystem.Exists('{flag}'), {more} )]\"", own)
        self.assertIn(f"DataModelSkipFirst( Country.MakeScope.GetList('te_grid_stations'), '(int32){n}' )", container)
        # The button under the rows, centred (rule 6), its order on hover.
        at = self.panel.index("button = {")
        self.assertGreater(at, start + len(container))
        button = _block_from(self.panel, at)
        self.assertIn("parentanchor = hcenter", button)
        self.assertIn('tooltip = "te_grid_stations_show_tt"', button)

    def test_the_mode_is_an_icon_with_its_word_on_hover(self):
        row = _type_body(self.gui, "te_grid_station_row")
        mode = _block_from(row, row.index('blockoverride "cell_mode"'))
        icons = [_block_from(mode, m.start()) for m in re.finditer(r"te_grid_station_mode_icon = \{", mode)]
        words = ("sending", "receiving", "idle", "offline")
        self.assertEqual(len(icons), len(words))
        # Every mode te_grid_mode_disp returns has its icon, shown on that mode alone.
        modes = sorted({int(v) for v in re.findall(r"\bvalue = (\d+)",
                                                     _no_comments(_txt_block(_read(VALUES), "te_grid_mode_disp")))})
        self.assertEqual(modes, [1, 2, 3, 4])
        for n, (icon, word) in enumerate(zip(icons, words), start=1):
            with self.subTest(mode=word):
                self.assertIn(f"visible = \"[EqualTo_CFixedPoint( State.MakeScope.ScriptValue('te_grid_mode_disp'), "
                              f"'(CFixedPoint){n}' )]\"", icon)
                tooltip = re.search(r'tooltip = "(\w+)"', icon).group(1)
                self.assertEqual(tooltip, f"te_grid_st_mode_{word}_tt")
                # Rule 2: the word the row used to print heads the icon's hover.
                self.assertTrue(self.loc[tooltip].startswith(f"#b $te_grid_mode_{word}$#!\\n"), self.loc[tooltip])
        textures = [re.search(r'texture = "([^"]+)"', icon).group(1) for icon in icons]
        self.assertEqual(len(set(textures)), len(words))
        # Sending and receiving are the overview's Sent and Received crates.
        overview = _type_body(self.gui, "te_grid_overview_panel")
        for texture in textures[:2]:
            self.assertIn(f'texture = "{texture}"', overview)
        # The header keeps every mode's explanation.
        self.assertIn('tooltip = "TE_STATE_GRID_ROW_MODE_TT"', _type_body(self.gui, "te_grid_station_head"))

    def test_staff_reads_its_exceptions(self):
        row = _type_body(self.gui, "te_grid_station_row")
        threshold = "0.995"
        self.assertIn(f"LessThan_CFixedPoint( State.MakeScope.ScriptValue('te_grid_station_staffing_disp'), "
                      f"'(CFixedPoint){threshold}' ), 'te_grid_st_staff_short', 'te_grid_st_staff_full' )", row)
        self.assertEqual(self.loc["te_grid_st_staff_full"], "#grey 100%#!")
        self.assertEqual(self.loc["te_grid_st_staff_short"],
                         "#R [State.MakeScope.ScriptValue('te_grid_station_staffing_disp')|%0]#!")
        # The run's order lists a station short of staff first at the same line.
        wants = _no_comments(_txt_block(_read(TRIGGERS), "te_grid_station_wants_a_look"))
        self.assertIn(f"te_grid_station_staffing_disp < {threshold}", wants)
        section = _type_body(self.gui, "te_grid_building_section")
        self.assertIn(f"'(CFixedPoint){threshold}' ), 'te_grid_st_staff_short', 'te_grid_st_staff' )", section)


class StoredFlowsTest(unittest.TestCase):
    """The overview's Sent and Received read what the monthly run stored, not
    six walks of every state a frame (2026-11-24, from #2016); each stored
    figure is its live twin at the run's end. A country the run has not stored
    for (no station, or a save from before the store until its first run)
    reads the live one, as before."""

    FLOWS = ("sent", "senders", "received", "receivers", "cost", "costly", "profit", "profitable", "private")

    def setUp(self):
        self.values = _no_comments(_read(VALUES))
        self.effects = _no_comments(_read(EFFECTS))

    def _squash(self, text):
        return " ".join(text.split())

    def test_each_display_reads_its_stored_variable(self):
        for x in self.FLOWS:
            self.assertEqual(self._squash(_txt_block(self.values, f"te_grid_tab_{x}_disp")),
                             f"{{ value = 0 if = {{ limit = {{ has_variable = te_grid_tab_{x} }} "
                             f"value = var:te_grid_tab_{x} }} else = {{ value = te_grid_tab_{x}_live }} }}", x)
            live = _txt_block(self.values, f"te_grid_tab_{x}_live")
            self.assertIn("every_scope_state", live, x)
            self.assertNotIn("var:te_grid_tab_", live, x)

    def test_the_run_stores_each_from_its_live_twin(self):
        store = self._squash(_txt_block(self.effects, "te_grid_store_tab_flows_effect"))
        self.assertEqual(re.findall(r"set_variable = \{ name = (\w+) value = (\w+) \}", store),
                         [(f"te_grid_tab_{x}", f"te_grid_tab_{x}_live") for x in self.FLOWS])
        self.assertEqual(store.count("set_variable"), len(self.FLOWS))
        # At the run's end, for every country of its record, after its stations' order.
        run = self._squash(_txt_block(self.effects, "te_grid_world_update_effect"))
        self.assertIn("every_in_global_list = { variable = te_grid_record_countries te_grid_order_stations_effect = yes "
                      "te_grid_store_tab_flows_effect = yes te_grid_store_missed_links_effect = yes }", run)
        self.assertLess(run.index("te_grid_balance_region_effect = yes"), run.index("te_grid_store_tab_flows_effect"))
        # A country that leaves the run keeps none, as it keeps no list: cleared where its lists are.
        clear = self._squash(_txt_block(self.effects, "te_grid_record_clear_effect"))
        self.assertIn("clear_variable_list = te_grid_stations clear_variable_list = te_grid_cable_reach "
                      "te_grid_clear_tab_flows_effect = yes", clear)
        cleared = self._squash(_txt_block(self.effects, "te_grid_clear_tab_flows_effect"))
        for x in self.FLOWS:
            self.assertIn(f"if = {{ limit = {{ has_variable = te_grid_tab_{x} }} remove_variable = te_grid_tab_{x} }}",
                          cleared)
        # What they sum is the run's: the live figures read the flow and the order it set.
        moved = _txt_block(self.values, "te_grid_electricity_moved_disp")
        for var in ("te_grid_flow", "te_grid_command"):
            self.assertIn(f"var:{var}", moved)

    def test_no_reader_walks_the_states_for_them(self):
        """The overview's two cells and their hovers read the stored figures;
        nothing in the GUI or the loc reads a live one."""
        gui, loc = _read(GUI), _all_loc()
        overview = _type_body(gui, "te_grid_overview_panel")
        for x in ("sent", "received"):
            self.assertIn(f"ScriptValue('te_grid_tab_{x}_disp')", overview)
        for key in ("te_grid_ov_sent_word", "te_grid_ov_sent_tt", "te_grid_ov_received_word", "te_grid_ov_received_tt"):
            self.assertRegex(loc[key], r"ScriptValue\('te_grid_tab_(sent|senders|received|receivers)_disp'\)", key)
        for root in ("gui", "localization"):
            for dirpath, _dirs, files in os.walk(os.path.join(REPO, root)):
                for f in files:
                    if f.endswith((".gui", ".yml")):
                        self.assertNotRegex(_read(os.path.join(dirpath, f)), r"te_grid_tab_\w+_live", f)


class FigureTest(unittest.TestCase):
    """Electricity a week reads abbreviated from 1,000 and as a plain number under it, 0 included:
    |K alone writes 0 as "0.00K" (the Bermuda card's Sent and Delivered, 2026-11-24)."""

    def test_every_abbreviated_figure_has_a_plain_twin(self):
        gui, loc = _read(GUI), _all_loc()

        def switched_elsewhere(key):
            """The `_k` branch of the other figure switch (PR #2001, the state view's Power Grid tile:
            `<fig>` picks `<fig>_n` or `<fig>_k`), which test_panel_figures.py holds. Found by merging the two
            branches: each was green alone, and together this test read that form as a bare |K."""
            base = key[:-2]
            return key.endswith("_k") and f"{base}_n" in loc and f"'{key}'" in loc.get(base, "")

        figures = {k: v for k, v in loc.items()
                   if k.startswith("te_grid_") and "|K]" in v and not switched_elsewhere(k)}
        self.assertGreaterEqual(len(figures), 17)
        sources = gui + "\n".join(v for k, v in loc.items() if k.startswith(("te_grid_", "TE_STATE_GRID")))
        for key, text in sorted(figures.items()):
            with self.subTest(key=key):
                self.assertEqual(loc.get(f"{key}_small"), text.replace("|K]", "|0]"))
                read = re.search(r"\[(\w+\.MakeScope\.ScriptValue\('\w+'\))\|K\]", text).group(1)
                choice = f"GreaterThan_CFixedPoint( {read}, '(CFixedPoint)999' ), '{key}', "
                self.assertIn(choice, sources)
                after = sources[sources.index(choice) + len(choice):]
                self.assertIn(f"'{key}_small'", after[:after.index(")")+200])
                # Never shown bare.
                self.assertNotIn(f'text = "{key}"', gui)


def _unwrap(value):
    while isinstance(value, (tuple, list)) and len(value) == 2 and value[0] == "=":
        value = value[1]
    return value


def _as_list(value):
    value = _unwrap(value)
    if value is None:
        return []
    return [_unwrap(v) for v in value] if isinstance(value, list) else [value]


def _plant_methods():
    """{building: {method: (block, Electricity a level)}} for every building
    with a method that makes Electricity, vanilla's and the mod's, but the Grid
    Transfer Station; and {method: its building_modifiers' goods inputs}."""
    from mod_state import VANILLA_COMMON_DIRS, ModState
    from vanilla_parsed import load

    kinds = ("Buildings", "PMs", "PM Groups")
    state = ModState({kind: "/nonexistent" for kind in kinds},
                     {kind: os.path.join(REPO, "common", VANILLA_COMMON_DIRS[kind]) for kind in kinds},
                     vanilla_data=load(os.path.join(REPO, "vanilla_parsed")).data)
    assert not state.parse_failures, state.parse_failures
    pms, groups, buildings = (state.get_data(k) for k in ("PMs", "PM Groups", "Buildings"))
    plants, inputs = {}, {}
    for building, body in buildings.items():
        if building == "building_grid_transfer_station":
            continue
        for group in _as_list(_unwrap(body).get("production_method_groups")):
            for pm in _as_list(_unwrap(groups.get(group, {})).get("production_methods")):
                mods = _unwrap(_unwrap(pms.get(pm, {})).get("building_modifiers", {}))
                for block, lines in (mods.items() if isinstance(mods, dict) else ()):
                    lines = _unwrap(lines)
                    if not isinstance(lines, dict):
                        continue
                    inputs.setdefault(pm, set()).update(
                        k[len("goods_input_"):-len("_add")] for k in lines if k.startswith("goods_input_"))
                    if "goods_output_electricity_add" in lines:
                        value = float(_unwrap(lines["goods_output_electricity_add"]))
                        plants.setdefault(building, {})[pm] = (block, value)
    return plants, inputs


class GenerationTableTest(unittest.TestCase):
    """The Generation panel splits each state's measured Electricity among its
    plants by what their methods make (te_grid_mix_output_per_level_value), so
    the table must hold every method that makes Electricity, at its figure, and
    every plant must count towards one source (te_grid_mix_add_building_effect)."""

    @classmethod
    def setUpClass(cls):
        cls.plants, cls.inputs = _plant_methods()
        values = _no_comments(_read(VALUES))
        cls.table_text = _txt_block(values, "te_grid_mix_output_per_level_value")
        cls.effects = _no_comments(_read(EFFECTS))
        cls.add = _txt_block(cls.effects, "te_grid_mix_add_building_effect")

    def table(self):
        """{building: {method: figure}} as the script value reads it."""
        table = {}
        for m in re.finditer(r"limit = \{ is_building_type = (\w+) \}", self.table_text):
            branch = _block_from(self.table_text, self.table_text.rindex("{", 0, m.start()))
            for pm, value in re.findall(
                    r"if = \{ limit = \{ has_active_production_method = (\S+) \} add = (-?\d+(?:\.\d+)?) \}", branch):
                table.setdefault(m.group(1), {})[pm] = float(value)
        return table

    def test_every_method_at_its_figure(self):
        expected = {b: {pm: v for pm, (_, v) in methods.items()} for b, methods in self.plants.items()}
        self.assertTrue(expected)
        got = self.table()
        missing = [f"{b}: if = {{ limit = {{ has_active_production_method = {pm} }} add = {v:g} }}"
                   for b, methods in sorted(expected.items()) for pm, v in methods.items()
                   if got.get(b, {}).get(pm) != v]
        self.assertEqual(missing, [], "te_grid_mix_output_per_level_value lacks or misstates these")
        self.assertEqual(sorted(got), sorted(expected), "a building in the table makes no Electricity")
        for b in got:
            self.assertEqual(sorted(got[b]), sorted(expected[b]), b)

    def test_every_line_is_workforce_scaled(self):
        """The weight is a level's figure times the levels and the staffing."""
        for building, methods in self.plants.items():
            for pm, (block, _) in methods.items():
                self.assertEqual(block, "workforce_scaled", f"{pm} ({building}): a {block} line needs its own weight")
        self.assertIn("multiply = level\n\tmultiply = occupancy",
                      _txt_block(_no_comments(_read(VALUES)), "te_grid_mix_staffed_output_value"))

    def branches(self):
        """[(local variable, {building types}, {methods})] of te_grid_mix_add_building_effect."""
        out = []
        for m in re.finditer(r"change_local_variable = \{ name = te_grid_mix_w_(\w+) add = \$WEIGHT\$ \}", self.add):
            head = self.add[:m.start()]
            start = max(head.rfind("\tif = {"), head.rfind("else_if = {"))
            limit = head[start:]
            out.append((m.group(1), set(re.findall(r"is_building_type = (\w+)", limit)),
                        set(re.findall(r"has_active_production_method = (\S+)", limit))))
        return out

    def test_every_plant_has_a_source(self):
        branches = self.branches()
        self.assertEqual([src for src, _, _ in branches], ["oil", "coal", "hydro", "nuclear", "renewable", "fusion",
                                                          "space_solar"])
        self.assertNotIn("else = {", self.add)
        named = [b for _, types, _ in branches for b in types]
        for building in self.plants:
            with self.subTest(building=building):
                # A Power Plant is Oil on an oil-fired method (the first branch), Coal on any other.
                self.assertEqual(named.count(building), 2 if building == "building_power_plant" else 1)
        self.assertEqual(set(named), set(self.plants))

    def test_the_fuel_names_the_source(self):
        """A plant that burns oil is Oil and one that burns coal Coal."""
        branches = {src: (types, methods) for src, types, methods in self.branches()}
        oil_types, oil_methods = branches["oil"]
        self.assertEqual(oil_types, {"building_power_plant"})
        plant = self.plants["building_power_plant"]
        self.assertEqual(oil_methods, {pm for pm in plant if "oil" in self.inputs.get(pm, ()) and
                                       not pm.startswith("pm_carbon_capture")})
        for src, (types, _) in branches.items():
            for building in types - {"building_power_plant"}:
                burns = set().union(*(self.inputs.get(pm, set()) for pm in self.plants[building]))
                with self.subTest(building=building):
                    if "coal" in burns:
                        self.assertEqual(src, "coal")
                    if "oil" in burns:
                        self.assertEqual(src, "oil")

    def test_the_sources_agree(self):
        """The same seven sources in the record, the split, the tab's values and the panel."""
        record = _txt_block(self.effects, "te_grid_mix_record_effect")
        state = _txt_block(self.effects, "te_grid_mix_state_effect")
        clear = _txt_block(self.effects, "te_grid_mix_clear_weights_effect")
        weights = _txt_block(self.effects, "te_grid_mix_sum_weights_effect")
        values = _no_comments(_read(VALUES))
        gui = _read(GUI)
        self.assertEqual(tuple(re.findall(r"te_grid_mix_split_effect = \{ SOURCE = (\w+) \}", state)), SOURCES)
        self.assertEqual(tuple(re.findall(r"name = te_grid_mix_sum_(\w+) value = 0", record)), SOURCES)
        self.assertEqual(tuple(re.findall(r"set_variable = \{ name = te_grid_mix_(\w+) value = local_var:", record)),
                         SOURCES)
        total = record[record.index("name = te_grid_mix_total"):]
        self.assertEqual(tuple(re.findall(r"local_var:te_grid_mix_sum_(\w+)", total)), SOURCES)
        self.assertEqual(tuple(re.findall(r"name = te_grid_mix_w_(\w+) value = 0", clear)), SOURCES)
        self.assertEqual(tuple(re.findall(r"local_var:te_grid_mix_w_(\w+)", weights)), SOURCES)
        panel = _type_body(gui, "te_grid_mix_panel")
        self.assertEqual(tuple(re.findall(r"'\(CFixedPoint\)999' \), 'te_grid_mix_(\w+)_amount', ", panel)), SOURCES)
        for src in SOURCES:
            with self.subTest(source=src):
                self.assertIn(f"te_grid_tab_mix_{src}_disp = {{", values)
                self.assertIn(f"te_grid_tab_mix_{src}_share_disp = {{", values)
                self.assertIn(f"ScriptValue('te_grid_tab_mix_{src}_disp'), '(CFixedPoint)0' )]", panel)

    def test_the_split(self):
        """A share of the state's own generation (its station's delivery taken out), the share
        first so the product stays under the fixed-point ceiling; a state with no staffed plant
        falls back to full-staff weights."""
        state = _txt_block(self.effects, "te_grid_mix_state_effect")
        # The caller sets the generation it splits (GridGenerationTest has both callers).
        self.assertNotIn("name = te_grid_mix_gen", state)
        self.assertRegex(state, r"^\{\s*te_grid_mix_clear_parts_effect = yes")
        self.assertIn("WEIGHT = te_grid_mix_staffed_output_value", state)
        self.assertIn("WEIGHT = te_grid_mix_capacity_output_value", state)
        self.assertLess(state.index("te_grid_mix_staffed_output_value"), state.index("te_grid_mix_capacity_output_value"))
        split = _txt_block(self.effects, "te_grid_mix_split_effect")
        self.assertRegex(split, r"value = local_var:te_grid_mix_w_\$SOURCE\$\s*divide = local_var:te_grid_mix_w_all"
                                r"\s*multiply = local_var:te_grid_mix_gen")
        # A named script value isn't known to read a caller's local variables.
        for name in re.findall(r"(?m)^(\w+) = \{", _read(VALUES)):
            self.assertNotIn("local_var:", _txt_block(_read(VALUES), name), name)

    def test_monthly_once_the_tab_is_open(self):
        on_actions = _no_comments(_read(ON_ACTIONS))
        pulse = _txt_block(on_actions, "on_monthly_pulse_country")
        self.assertIn("te_grid_mix_on_action", pulse)
        hook = _txt_block(on_actions, "te_grid_mix_on_action")
        self.assertRegex(hook, r"limit = \{ te_grid_tab_unlocked = yes \}\s*te_grid_mix_record_effect = yes")


class GridGenerationTest(unittest.TestCase):
    """Each grid's generation by source (2026-11-14). The balancing on the 1st splits each
    member once, from the production it has just read (te_grid_mix_store_state_effect), and
    keeps the split on the state; the grid's record sums its members' splits, whoever owns
    them; the country's monthly count takes a grid state's split as it stands rather than
    walking its buildings again; a state off every grid keeps none."""

    @classmethod
    def setUpClass(cls):
        cls.effects = _no_comments(_read(EFFECTS))
        cls.gui = _read(GUI)

    def block(self, name):
        return _txt_block(self.effects, name)

    def test_split_at_the_balancing(self):
        balance = self.block("te_grid_balance_region_effect")
        # the member loop that reads the production (the first loops only count the grid's members)
        loop = balance.rindex("every_in_global_list = {", 0, balance.index("set_variable = { name = te_grid_local_production value"))
        first = _block_from(balance, loop + len("every_in_global_list = "))
        self.assertIn("variable = te_grid_region", first)
        self.assertEqual(balance.count("te_grid_mix_store_state_effect = yes"), 1)
        # After the production is read, in the first member loop, so before the orders
        # (te_grid_set_station_flow_effect) overwrite the rate and delivery it is read from.
        self.assertLess(first.index("set_variable = { name = te_grid_local_production value"),
                        first.index("te_grid_mix_store_state_effect = yes"))
        self.assertLess(balance.index("te_grid_mix_store_state_effect = yes"),
                        balance.index("te_grid_set_station_flow_effect = yes"))
        store = self.block("te_grid_mix_store_state_effect")
        self.assertIn("set_local_variable = { name = te_grid_mix_gen value = var:te_grid_local_production }", store)
        self.assertNotIn("te_grid_local_production_value", store)
        # A state that made next to nothing of its own (a plantless receiver's rounding residual)
        # stores zeros without walking its buildings, which the full-staff fallback would do twice;
        # the threshold stays under 1% staffing of one level of the smallest plant (12 a week).
        self.assertRegex(store, r"if = \{\s*limit = \{ var:te_grid_local_production >= 0\.1 \}\s*"
                                r"te_grid_mix_state_effect = yes\s*\}\s*else = \{\s*te_grid_mix_clear_parts_effect = yes")
        self.assertEqual(tuple(re.findall(r"set_variable = \{ name = te_grid_state_mix_(\w+) "
                                          r"value = local_var:te_grid_mix_part_(\w+) \}", store)),
                         tuple((s, s) for s in SOURCES))
        self.assertEqual(tuple(re.findall(r"name = te_grid_mix_part_(\w+) value = 0",
                                          self.block("te_grid_mix_clear_parts_effect"))), SOURCES)

    def test_a_state_off_every_grid_keeps_no_split(self):
        clear = self.block("te_grid_mix_clear_state_effect")
        for src in SOURCES:
            with self.subTest(source=src):
                self.assertRegex(clear, rf"limit = \{{ has_variable = te_grid_state_mix_{src} \}}\s*"
                                        rf"remove_variable = te_grid_state_mix_{src}\b")
        for name in ("te_grid_idle_station_effect", "te_grid_clear_state_effect"):
            with self.subTest(effect=name):
                self.assertIn("te_grid_mix_clear_state_effect = yes", self.block(name))

    def test_the_record_sums_each_member_once(self):
        record = self.block("te_grid_record_effect")
        loop = record.index("every_in_global_list = {")
        self.assertEqual(tuple(re.findall(r"set_local_variable = \{ name = te_grid_rec_mix_(\w+) value = 0 \}",
                                          record[:loop])), SOURCES)
        members = _block_from(record, loop + len("every_in_global_list = "))
        self.assertIn("variable = te_grid_region", members)
        self.assertEqual(record.count("te_grid_mix_add_member_effect = yes"), 1)
        self.assertIn("te_grid_mix_add_member_effect = yes", members)
        add = self.block("te_grid_mix_add_member_effect")
        self.assertEqual(tuple(re.findall(r"change_local_variable = \{ name = te_grid_rec_mix_(\w+) "
                                          r"add = var:te_grid_state_mix_(\w+) \}", add)),
                         tuple((s, s) for s in SOURCES))
        total = record[record.index("name = te_grid_rec_mix_total"):]
        self.assertEqual(tuple(re.findall(r"local_var:te_grid_rec_mix_(\w+)", total[:total.index("}")])), SOURCES)
        hub = record[record.rindex("scope:te_grid_hub_state = {"):]
        self.assertEqual(tuple(re.findall(r"set_variable = \{ name = te_grid_rec_mix_(\w+) "
                                          r"value = local_var:te_grid_rec_mix_(\w+) \}", hub)),
                         tuple((s, s) for s in SOURCES + ("total",)))
        clear = self.block("te_grid_clear_record_effect")
        for src in SOURCES + ("total",):
            self.assertRegex(clear, rf"limit = \{{ has_variable = te_grid_rec_mix_{src} \}}\s*"
                                    rf"remove_variable = te_grid_rec_mix_{src}\b")

    def test_the_country_count_reuses_the_split(self):
        """A state the balancing split adds what it stored; any other is measured now and walked."""
        record = self.block("te_grid_mix_record_effect")
        self.assertRegex(record, r"if = \{\s*limit = \{ has_variable = te_grid_state_mix_coal \}\s*"
                                 r"te_grid_mix_add_stored_effect = yes\s*\}\s*else = \{\s*"
                                 r"set_local_variable = \{ name = te_grid_mix_gen value = te_grid_local_production_value \}"
                                 r"\s*te_grid_mix_state_effect = yes\s*te_grid_mix_add_parts_effect = yes\s*\}")
        self.assertEqual(record.count("te_grid_mix_state_effect = yes"), 1)
        stored = self.block("te_grid_mix_add_stored_effect")
        self.assertEqual(tuple(re.findall(r"name = te_grid_mix_sum_(\w+) add = var:te_grid_state_mix_(\w+) \}", stored)),
                         tuple((s, s) for s in SOURCES))
        parts = self.block("te_grid_mix_add_parts_effect")
        self.assertEqual(tuple(re.findall(r"name = te_grid_mix_sum_(\w+) add = local_var:te_grid_mix_part_(\w+) \}",
                                          parts)), tuple((s, s) for s in SOURCES))
        split = self.block("te_grid_mix_split_effect")
        self.assertIn("name = te_grid_mix_part_$SOURCE$", split)

    def test_the_card_reads_the_record(self):
        card = _type_body(self.gui, "te_grid_card")
        chips = card[card.index("te_grid_card_mix_chip = {"):]
        self.assertEqual(tuple(re.findall(r"ScriptValue\('te_grid_rec_mix_(\w+)_disp'\), '\(CFixedPoint\)0' \)",
                                          chips)), SOURCES)
        self.assertEqual(tuple(re.findall(r'tooltip = "te_grid_card_mix_(\w+)_tt"', chips)), SOURCES)
        self.assertEqual(tuple(re.findall(r'text = "te_grid_card_mix_(\w+)_share"', chips)), SOURCES)
        # The row and the total's text go with the grid having any generation at all.
        self.assertIn("visible = \"[GreaterThan_CFixedPoint( State.MakeScope.ScriptValue('te_grid_rec_mix_total_disp'), "
                      "'(CFixedPoint)0' )]\"", card[:card.index("te_grid_card_mix_chip = {")])
        loc = _all_loc()
        values = _no_comments(_read(VALUES))
        for src in SOURCES:
            with self.subTest(source=src):
                self.assertIn(f"te_grid_rec_mix_{src}_share_disp", loc[f"te_grid_card_mix_{src}_share"])
                self.assertIn(f"$te_grid_mix_{src}$", loc[f"te_grid_card_mix_{src}_tt"])
                share = _txt_block(values, f"te_grid_rec_mix_{src}_share_disp")
                self.assertRegex(share, rf"limit = \{{ te_grid_rec_mix_total_disp > 0 \}}\s*"
                                        rf"value = te_grid_rec_mix_{src}_disp\s*divide = te_grid_rec_mix_total_disp")


class BuildingPanelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel = _read(BUILDING_PANEL)
        cls.gui = _read(GUI)

    def test_only_on_a_station(self):
        start = self.panel.index("### MOD: Power Grids")
        block = self.panel[start:self.panel.index("### END MOD: Power Grids", start)]
        self.assertIn("visible = \"[Building.IsBuildingType('building_grid_transfer_station')]\"", block)
        self.assertRegex(block, r'te_grid_building_section = \{\s*datacontext = "\[Building\.GetState\]"')
        self.assertEqual(len(re.findall(r"te_grid_building_section = \{", self.panel)), 1)
        # In the overview, before the building's assets.
        self.assertLess(start, self.panel.index("### BUILDING ASSETS"))

    def test_the_link_is_the_players_own(self):
        section = _type_body(self.gui, "te_grid_building_section")
        button = _block_from(section, section.index("button = {") + len("button = "))
        visible = re.search(r'visible = "\[(.*)\]"', button).group(1)
        # An observer has no GetPlayer: its test first (gotcha on observers).
        self.assertTrue(visible.startswith("And( Not( GetMetaPlayer.IsObserver ),"))
        self.assertIn("ObjectsEqual( State.GetOwner, GetPlayer.Self )", visible)
        self.assertIn("GetScriptedGui('te_window_power_grids_tab_sgui').IsShown", visible)
        self.assertIn("GetVariableSystem.Set('te_systems_window_tab', 'power_grids')", button)
        self.assertIn("GetVariableSystem.Set('com_open_window', 'te_systems_window')", button)
        self.assertLess(button.index("te_systems_window_tab"), button.index("com_open_window"))



GRID_SGUIS = os.path.join(REPO, "common", "scripted_guis", "te_grid_sguis.txt")


class NextStepsTest(_Budget, unittest.TestCase):
    """Next Steps (2026-11-27): Suggested Stations, the three sites the AI would choose next with a Build button,
    and In Reach, the countries whose stations could join ours without being partners, with Draft Treaty. The
    local player's alone; both lists stored, each row read live (style guide rule 5: a call to action)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.panel = _type_body(cls.gui, "te_grid_next_panel")
        cls.suggest = _type_body(cls.gui, "te_grid_suggest_row")
        cls.reach = _type_body(cls.gui, "te_grid_reach_row")
        cls.values = _no_comments(_read(VALUES))
        cls.effects = _no_comments(_read(EFFECTS))
        cls.triggers = _no_comments(_read(TRIGGERS))

    def test_the_local_players_alone(self):
        # Another country's tab (National Info) and an observer's show no control: the mod's one own-country guard
        # (te_own_country_only, Country.IsLocalPlayer) on the panel's root, which test_te_system_tab_bodies.py's
        # GuardTest and BindingTest read; no visible of its own beside it.
        self.assertTrue(self.panel.lstrip("{ \n\t").startswith("using = te_own_country_only"))
        self.assertNotRegex(self.panel[:self.panel.index("te_grid_panel = {")], r"\bvisible = ")
        for body in (self.panel, self.suggest, self.reach):
            self.assertNotIn("GetPlayer", body)

    def test_the_rows_widths(self):
        def widths(body):
            boxes = [int(w) for w in re.findall(r"maximumsize = \{ (\d+) -1 \}", body)]
            fixed = [int(w) for w in re.findall(r"(?:widget|button) = \{[^{}]*?size = \{ (\d+) \d+ \}", body)]
            gap = int(re.search(r"spacing = (\d+)", body).group(1))
            return boxes, fixed, gap
        boxes, fixed, gap = widths(self.suggest)
        self.assertEqual(sum(boxes) + sum(fixed) + gap * (len(boxes) + len(fixed) - 1), 480)
        boxes, fixed, gap = widths(self.reach)
        self.assertEqual(sum(boxes) + sum(fixed) + gap * (len(boxes) + len(fixed) - 1), 480)
        line = self.box(self.suggest, '"te_grid_suggest_line"')
        for n in range(1, 5):
            with self.subTest(reason=n):
                self.fits(f"te_grid_suggest_why_short_{n}", line, SHARE)
        # Two lines: the state's name, then why (each held above); the name at the longest a state's runs.
        self.assertEqual(self.loc["te_grid_suggest_line"], "#b [State.GetNameNoFormatting]#!\\n$te_grid_suggest_why_short$")
        self.assertLessEqual(len(STATE) * UNITS[line[1]] * MARGIN, line[0])
        self.fits("te_grid_suggest_build", self.box(self.suggest, '"te_grid_suggest_build"'))
        self.fits("te_grid_reach_draft", self.box(self.reach, '"te_grid_reach_draft"'))
        # Private Stations: its line and Renationalize, which a 100 button cut off.
        self.fits("te_grid_private_line", self.box(self.panel, '"te_grid_private_line"'))
        self.fits("te_grid_private_button", self.box(self.panel, '"te_grid_private_button"'))
        for key, number in (("te_grid_suggest_header", NUMBER), ("te_grid_reach_header", NUMBER)):
            self.fits(key, self.type_box("te_grid_heading", "heading_text"), number)
        for key in ("te_grid_suggest_rank", "te_grid_reach_count"):
            self.fits(key, self.type_box("te_grid_heading", "heading_right"))

    def test_the_lists_and_their_live_rows(self):
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_grid_suggested')]\"", self.panel)
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_grid_missed_capitals')]\"", self.panel)
        self.assertRegex(self.panel, r'te_grid_suggest_row = \{\s*datacontext = "\[Scope\.GetState\]"')
        self.assertRegex(self.panel, r'te_grid_reach_row = \{\s*datacontext = "\[Scope\.GetState\]"')
        # A site built or lost since the list was picked drops at once; so does a country we have signed with.
        self.assertIn("ObjectsEqual( State.GetOwner, Country.Self )", self.suggest)
        self.assertIn("ScriptValue('te_grid_suggestion_open_disp')", self.suggest)
        self.assertIn("te_grid_state_has_station = no", _txt_block(self.values, "te_grid_suggestion_open_disp"))
        self.assertIn("GuiScope.SetRoot( Country.MakeScope ).AddScope( 'te_grid_link_capital', State.MakeScope )"
                      ".ScriptValue('te_grid_link_open_disp')", self.reach)
        self.assertIn("te_grid_link_open = yes", _txt_block(self.values, "te_grid_link_open_disp"))
        # The note and the In Reach section follow the same live counts as the rows.
        for name in ("te_grid_tab_suggest_open_disp", "te_grid_tab_reach_disp"):
            self.assertIn(f"ScriptValue('{name}')", self.panel)
        opened = _txt_block(self.values, "te_grid_tab_suggest_open_disp")
        for test in ("owner = root", "te_grid_state_has_station = no"):
            self.assertIn(test, opened)
        self.assertIn("te_grid_link_open = yes", _txt_block(self.values, "te_grid_tab_reach_disp"))
        # The live test reads the treaties and the bloc as te_grid_refresh_partners_effect lists partners.
        link = _txt_block(self.triggers, "te_grid_link_open")
        for test in ("any_scope_article = { has_type = grid_interconnection_agreement }", "te_grid_bloc_links_grids = yes",
                     "is_in_same_power_bloc", "has_war_with"):
            self.assertIn(test, link)
        # A country through its capital (gotcha #15), its flag on the flag alone, its name without one beside it.
        self.assertRegex(self.reach, r'tiny_flag = \{\s*datacontext = "\[State\.GetCountry\]"')
        self.assertEqual(self.loc["te_grid_reach_name"], "[State.GetCountry.GetNameNoFlag]")

    def test_the_buttons(self):
        build = _block_from(self.suggest, self.suggest.index("button = {") + len("button = "))
        root = "GuiScope.SetRoot( State.MakeScope ).End"
        for call in ("IsValid", "Execute"):
            self.assertIn(f"GetScriptedGui('te_grid_build_station_sgui').{call}( {root} )", build)
        self.assertIn(f"Concatenate( GetScriptedGui('te_grid_build_station_sgui').IsValidTooltip( {root} )", build)
        self.assertIn(f"GetScriptedGui('te_grid_build_station_sgui').ExecuteTooltip( {root} )", build)
        draft = _block_from(self.reach, self.reach.index("button = {") + len("button = "))
        # Vanilla's own new-draft call, as the country panel's Draft a Treaty, greyed where it is.
        self.assertIn('onclick = "[InformationPanelBar.OpenTreatyDraftPanelForNewDraft( Country.Self, State.GetCountry.Self )]"',
                      draft)
        self.assertIn('enabled = "[Country.CanSignTreatyWith( State.GetCountry.Self )]"', draft)
        # A tooltip inside a datamodel item reads the row's State alone (gotcha #24).
        self.assertNotRegex(self.loc[re.search(r'tooltip = "(\w+)"', draft).group(1)], r"(?<![.\w])Country\.")

    def test_build_queues_and_repicks_on_the_click_only(self):
        sgui = _no_comments(_txt_block(_read(GRID_SGUIS), "te_grid_build_station_sgui"))
        self.assertIn("scope = state", sgui)
        self.assertIn("te_grid_station_buildable = yes", sgui)
        effect = sgui[sgui.index("effect = {"):]
        self.assertRegex(effect, r"custom_tooltip = \{\s*text = te_grid_build_station_effect_tt\s*"
                                 r"start_building_construction = building_grid_transfer_station\s*\}")
        # The re-pick is three ordered walks, so the tooltip's walk mustn't run it: the marker it can't write first.
        guard = effect.index("set_variable = te_grid_build_click")
        repick = effect.index("te_grid_suggest_effect = yes")
        self.assertLess(guard, repick)
        self.assertIn("limit = { has_variable = te_grid_build_click }", effect[guard:repick])
        buildable = _txt_block(self.triggers, "te_grid_station_buildable")
        self.assertEqual(buildable.count("custom_tooltip = {"), 3)
        for test in ("te_grid_state_has_station = no", "te_grid_station_placeable = yes",
                     "has_technology_researched = electrical_capacitors"):
            self.assertIn(test, buildable)

    def test_the_suggestions_are_the_ais_sites(self):
        suggest = _txt_block(self.effects, "te_grid_suggest_effect")
        self.assertEqual(suggest.count("te_grid_suggest_pick_effect = yes"), 3)
        self.assertLess(suggest.index("te_grid_refresh_partners_effect = yes"),
                        suggest.index("te_grid_suggest_pick_effect = yes"))
        self.assertIn("remove_variable = te_grid_suggest_picked", suggest)
        pick = _txt_block(self.effects, "te_grid_suggest_pick_effect")
        # One pick a pass, the last marked so the next skips it: position = N repeats a short list's last state.
        self.assertIn("max = 1", pick)
        self.assertNotIn("position", pick)
        self.assertIn("NOT = { has_variable = te_grid_suggest_picked }", pick)
        self.assertIn("te_grid_ai_station_site = yes", pick)
        self.assertIn("order_by = te_grid_station_ai_value", pick)
        self.assertIn("set_variable = { name = te_grid_suggest_reason value = te_grid_suggest_reason_value }", pick)
        hook = _no_comments(_txt_block(_read(ON_ACTIONS), "te_grid_suggest_on_action"))
        self.assertIn("is_player = yes", hook)
        reasons = sorted({int(v) for v in re.findall(r"\bvalue = (\d+)",
                                                     _txt_block(self.values, "te_grid_suggest_reason_value"))})
        self.assertEqual(reasons, [1, 2, 3, 4])
        for n in reasons:
            for kind in ("short", "long"):
                self.assertIn(f"te_grid_suggest_why_{kind}_{n}", self.loc)
                self.assertIn(f"'(CFixedPoint){n}'), 'te_grid_suggest_why_{kind}_{n}'",
                              self.loc[f"te_grid_suggest_why_{kind}"])

    def test_the_missed_links_are_land_and_cable_reach_less_partners(self):
        store = _txt_block(self.effects, "te_grid_store_missed_links_effect")
        self.assertIn("every_neighbouring_state", store)
        self.assertIn("variable = te_grid_cable_reach", store)
        add = _txt_block(self.effects, "te_grid_add_missed_link_effect")
        self.assertIn("is_target_in_variable_list = { name = te_grid_partners target = scope:te_grid_missed_country }", add)
        self.assertIn("add_to_variable_list = { name = te_grid_missed_capitals target = scope:te_grid_missed_capital }", add)
        self.assertIn("NOT = { is_target_in_variable_list = { name = te_grid_missed_capitals", add)
        # Cleared with the rest of a country's record, so a country that leaves the run keeps none.
        self.assertIn("clear_variable_list = te_grid_missed_capitals", _txt_block(self.effects, "te_grid_record_clear_effect"))


class IdleReasonTest(unittest.TestCase):
    """Why a station moves nothing (2026-11-27): the run stores the reason for a station idle on a grid, the rest
    are read live, and the Mode hovers, the building panel's Reason and the Grid Flows map say it."""

    @classmethod
    def setUpClass(cls):
        cls.effects = _no_comments(_read(EFFECTS))
        cls.values = _no_comments(_read(VALUES))
        cls.loc = _all_loc()
        cls.gui = _read(GUI)

    def test_stored_after_the_order_and_cleared_off_the_grid(self):
        balance = _txt_block(self.effects, "te_grid_balance_region_effect")
        self.assertRegex(balance, r"te_grid_set_station_flow_effect = yes\s*te_grid_store_idle_reason_effect = yes")
        store = _txt_block(self.effects, "te_grid_store_idle_reason_effect")
        self.assertEqual(sorted({int(v) for v in re.findall(r"name = te_grid_idle_reason value = (\d+)", store)}),
                         list(range(1, 8)))
        # A station that moves power holds none.
        self.assertIn("limit = { var:te_grid_command > 0 }", store)
        for name in ("te_grid_idle_station_effect", "te_grid_clear_state_effect"):
            self.assertIn("remove_variable = te_grid_idle_reason", _txt_block(self.effects, name), name)

    def test_every_reason_has_its_words(self):
        disp = _txt_block(self.values, "te_grid_idle_reason_disp")
        codes = sorted({int(v) for v in re.findall(r"\bvalue = (\d+)", disp)} - {0})
        self.assertEqual(codes, [8, 9, 10, 11])
        self.assertIn("value = var:te_grid_idle_reason", disp)
        for n in range(1, 12):
            with self.subTest(reason=n):
                self.assertIn(f"'(CFixedPoint){n}'), 'te_grid_why_{n}'", self.loc["te_grid_why"])
                self.assertIn(f"'(CFixedPoint){n}'), 'te_grid_why_short_{n}'", self.loc["te_grid_bld_reason"])
                self.assertIn(f"te_grid_why_{n}", self.loc)
                self.assertIn(f"te_grid_why_short_{n}", self.loc)

    def test_the_hovers_say_it(self):
        # The four mode icons, the tile's and the building panel's Mode, and the building panel's Reason row.
        for word in ("sending", "receiving", "idle", "offline"):
            self.assertEqual(self.loc[f"te_grid_st_mode_{word}_tt"], f"#b $te_grid_mode_{word}$#!\\n$te_grid_why$")
        self.assertIn("$te_grid_why$", self.loc["TE_STATE_GRID_ROW_MODE_HERE_TT"])
        self.assertIn('tooltip = "TE_STATE_GRID_ROW_MODE_HERE_TT"', _read(os.path.join(REPO, "gui", "te_state_panel_widgets.gui")))
        section = _type_body(self.gui, "te_grid_building_section")
        self.assertIn('tooltip = "TE_STATE_GRID_ROW_MODE_HERE_TT"', section)
        self.assertIn("ScriptValue('te_grid_idle_reason_disp'), '(CFixedPoint)0' )", section)
        # The table's header keeps the legend alone: it has no State.
        self.assertNotIn("te_grid_why", self.loc["TE_STATE_GRID_ROW_MODE_TT"])


class RenationalizeTest(unittest.TestCase):
    """Renationalize Stations (owner, 2026-12-15): the engine won't nationalize a station, so a
    button in Next Steps rebuilds each privately held one as the government's, shown only while
    there is one and the economy isn't Laissez-Faire."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.loc = _all_loc()
        cls.effects = _read(EFFECTS)
        cls.sgui = _read(os.path.join(REPO, "common", "scripted_guis", "te_grid_sguis.txt"))
        cls.triggers = _read(os.path.join(REPO, "common", "scripted_triggers", "power_grid_triggers.txt"))

    @staticmethod
    def _squash(text):
        return re.sub(r"\s+", " ", re.sub(r"#[^\n]*", "", text))

    def test_the_button_is_the_players_own(self):
        panel = _type_body(self.gui, "te_grid_next_panel")
        self.assertIn("using = te_own_country_only", panel)
        self.assertIn("GetScriptedGui('te_grid_renationalize_sgui').Execute( GuiScope.SetRoot( Country.MakeScope ).End )", panel)
        self.assertIn('visible = "[GetScriptedGui(\'te_grid_renationalize_sgui\').IsShown(', panel)
        for key in ("te_grid_private_header", "te_grid_private_count", "te_grid_private_line",
                    "te_grid_private_button", "te_grid_renationalize_effect_tt"):
            self.assertIn(key, self.loc)

    def test_shown_while_a_station_is_private_and_not_laissez_faire(self):
        sgui = self._squash(_txt_block(self.sgui, "te_grid_renationalize_sgui"))
        self.assertIn("is_shown = { te_grid_tab_private_disp > 0 NOT = { has_law = law_type:law_laissez_faire } }", sgui)
        self.assertIn("custom_tooltip = { text = te_grid_renationalize_effect_tt te_grid_renationalize_effect = yes }", sgui)
        trig = self._squash(_txt_block(self.triggers, "te_grid_state_has_private_station"))
        self.assertIn("country_ownership_fraction < 0.995", trig)

    def test_each_is_rebuilt_as_the_governments_with_its_order(self):
        eff = self._squash(_txt_block(self.effects, "te_grid_renationalize_effect"))
        self.assertIn("limit = { te_grid_state_has_private_station = yes } remove_building = building_grid_transfer_station "
                      "create_building = { building = building_grid_transfer_station "
                      "add_ownership = { country = { country = owner levels = 1 } } } te_grid_set_order_again_effect = yes", eff)
        self.assertIn("set_variable = { name = te_grid_tab_private value = te_grid_tab_private_live }", eff)
        again = self._squash(_txt_block(self.effects, "te_grid_set_order_again_effect"))
        self.assertIn("te_grid_apply_station_modifiers_effect = yes", again)
        self.assertNotIn("te_grid_power_rate value", again)


if __name__ == "__main__":
    unittest.main()
