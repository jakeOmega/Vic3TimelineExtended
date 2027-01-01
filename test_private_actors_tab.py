"""The Private Actors tab of the Timeline Extended window (gui/te_pa_tab.gui, read
with the rest of the library through gui_test_helpers.pa_gui; plan Task 3, spec
§ 14): the tab's place (the economy strip's sixth, public in National Info), its
gates (the game rule: off the strip with the rule off), its
full-screen columns, the roster's rows and the firm detail, the posture
buttons and their scripted GUIs (te_pa_sguis.txt), the ledger, each fixed cell
against its longest text, and what a row's hovers may read.

The width budget is test_banking_layout.py's (the style guide's rule 3): GUI
units per character for each font, plus 10%, read from this file's own
te_pa_fontsize_* templates.

Run: python3 -m pytest test_private_actors_tab.py -q
"""
import os
import re
import unittest

from gui_test_helpers import PA_GUI_FILES, assert_wide_matches_narrow, pa_gui
from scripts.generators import gen_te_systems_window as window_gen
from test_banking_layout import MARGIN, _all_loc, _block_from, _read, _type_body

REPO = os.path.dirname(os.path.abspath(__file__))
POPUPS = os.path.join(REPO, "gui", "te_popups.gui")
SGUIS = os.path.join(REPO, "common", "scripted_guis", "te_pa_sguis.txt")
TAB_SGUIS = os.path.join(REPO, "common", "scripted_guis", "te_system_tab_sguis.txt")
CORE_EFFECTS = os.path.join(REPO, "common", "scripted_effects", "te_pa_core_effects.txt")
LEDGER_EFFECTS = os.path.join(REPO, "common", "scripted_effects", "te_pa_ledger_effects.txt")
CORE_TRIGGERS = os.path.join(REPO, "common", "scripted_triggers", "te_pa_core_triggers.txt")
CORE_VALUES = os.path.join(REPO, "common", "script_values", "te_pa_core_values.txt")
CONCEPTS = os.path.join(REPO, "common", "game_concepts", "extra_concepts.txt")

# The longest a printed figure can be: a count two digits, a currency (0 to
# 100) three, a share four ("100%").
NUMBER = "99"
CURRENCY = "100"
SHARE = "100%"
# The holdings a company holds (§ 4.4), each a strength te_pa_r_<h> on the row.
HOLDINGS = ("cartel", "reg", "press", "town", "lab", "found")
# The goals in code order (te_pa_goal 1-8).
GOALS = ("inputs", "market", "abroad", "law", "dominance", "labor", "tech", "survival")
# Task 2's posture codes and their ledger verbs (te_pa_set_posture).
POSTURES = {"favored": ("1", "14"), "tolerated": ("0", "15"), "restrained": ("-1", "16")}

_SIZES = {m.group(1): int(m.group(2)) for m in re.finditer(
    r"template te_pa_fontsize_(\w+) \{\s*fontsize = (\d+)", pa_gui())}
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
        cls.gui = pa_gui()

    def shown(self, key, number=NUMBER, depth=0):
        """The widest text the key can show: splices and concepts resolved,
        formatting stripped, any data read at the cell's longest figure."""
        v = self.loc.get(key)
        self.assertIsNotNone(v, key)
        self.assertLess(depth, 6, key)
        v = re.sub(r"\$(\w+)(?:\|[^$]*)?\$", lambda m: self.shown(m.group(1), number, depth + 1), v)
        v = re.sub(r"\[(concept_\w+)\]", lambda m: self.shown(m.group(1), number, depth + 1), v)
        # a concept link under other words prints the words (the goals' short names, 2026-11-29)
        v = re.sub(r"\[Concept\('\w+',\s*'([^']*)'\)\]", lambda m: m.group(1), v)
        v = re.sub(r"\[[^\[\]]*\]", number, v)
        v = re.sub(r"@\w+!", "£", v)
        v = re.sub(r"#[A-Za-z_]+(?:;\S*)? ", "", v).replace("#!", "")
        return v.replace("\\n", "")

    def fits(self, key, width, font, number=NUMBER):
        text = self.shown(key, number)
        need = len(text) * UNITS[font] * MARGIN
        self.assertLessEqual(need, width, f"{key} shows {text!r}: {need:.0f} units in a {width} {font} cell")


class WidthTest(_Budget, unittest.TestCase):
    """Every fixed-width cell fits its longest text (style guide rule 3: no
    "..." on anything a player reads), and each row of cells sums to 480."""

    def test_type_sizes_are_the_templates(self):
        self.assertEqual(_SIZES, {"row": 17, "heading": 20, "overview": 16})
        self.assertNotRegex(self.gui, r"using = fontsize_")

    def test_overview_cells(self):
        cell = _type_body(self.gui, "te_pa_ov_cell")
        x = int(re.search(r"position = \{ (\d+) 2 \}", cell).group(1))
        width = int(re.search(r"size = \{ (\d+) 70 \}", cell).group(1))
        column = width - x - 6
        self.assertEqual(column, 154)
        self.assertEqual(cell.count("max_width = 154"), 2)
        self.assertIn("size = { 154 22 }", cell)
        keys = sorted(set(re.findall(r"['\"](te_pa_ov_\w+_(?:cap|word|fig)\w*)['\"]", self.gui)))
        self.assertEqual(len([k for k in keys if k.endswith("_cap")]), 4)
        for key in keys:
            if key in ("te_pa_ov_top_fig", "te_pa_ov_top_named"):
                continue    # the firm's name, shrunk toward 12 before it elides (the type's comment)
            with self.subTest(key=key):
                number = NUMBER
                self.fits(key, column, "overview", number)
        # the goal's short names, which the box's word prints as the goal's concept link (te_pa_ov_goal_short)
        for g in GOALS:
            with self.subTest(goal=g):
                self.fits(f"te_pa_goal_link_short_{g}", column, "overview")

    def test_the_firms_line(self):
        """The owner's brief of 2026-12-12: icon 28, 4, the name 124 (two lines at most, the polish brief), 4, the posture
        over Favor 84, 4, Market Power 44, 4, the goal over the chips 138, 2, the petition mark 18, 2, the arrow 24:
        480, each slot at its place. No currency bars: the window gives them in full."""
        row = _type_body(self.gui, "te_pa_firm_row")
        self.assertIn("size = { 480 44 }", row)
        slots = [(0, 28), (32, 124), (160, 84), (248, 44), (296, 138), (436, 18), (456, 24)]
        for (x, w), (nx, _) in zip(slots, slots[1:] + [(480, 0)]):
            self.assertIn(f"position = {{ {x} 0 }}", row)
            self.assertLessEqual(x + w, nx)
        self.assertEqual(slots[-1][0] + slots[-1][1], 480)
        self.assertIn("size = { 124 44 }", row)
        # the polish brief of 2026-12-12: the name wraps to two lines (the bloc row's box) instead of clipping
        self.assertIn("multiline = yes", row)
        self.assertIn("maximumsize = { 124 44 }", row)
        self.assertIn("size = { 138 44 }", row)
        self.assertNotIn("te_pa_row_bar", row)
        self.assertNotIn("te_pa_r_funds_fill", row)
        # where we stand: the posture's cell, the organizations' too, at the same place on their row
        self.assertIn("te_pa_row_stand_cell = {", row)
        self.assertEqual(self.gui.count("te_pa_row_stand_cell = {\n\t\t\tposition = { 160 0 }"), 2)
        cell = _type_body(self.gui, "te_pa_row_stand_cell")
        self.assertIn("maximumsize = { 84 -1 }", cell)
        for posture in ("favored", "tolerated", "restrained"):
            self.assertIn(f"posture_{posture}.dds", cell)
        self.assertIn("te_pa_posture_name", cell)
        # Market Power, the figure and its hover, a dash before the firm's first reading
        self.assertIn("te_pa_row_power_points", row)
        self.assertIn('tooltip = "te_pa_det_share_tt"', row)
        self.assertIn("te_pa_page_power_read", row)
        # the chips in one line under the goal: all eight at 16, 1 between, inside the cell (the seventh holding kind's,
        # and one for all the late-era holdings)
        chip = _type_body(self.gui, "te_pa_holding_chip")
        self.assertIn("size = { 16 16 }", chip)
        chips = _type_body(self.gui, "te_pa_holding_chips")
        self.assertIn("spacing = 1", chips)
        self.assertNotIn("direction = vertical", chips)
        self.assertEqual(chips.count("te_pa_holding_chip = {"), 8)
        self.assertLessEqual(8 * 16 + 7 * 1, 138)
        self.assertLessEqual(22 + 2 + 16, 44)

    def test_the_goal_and_its_keyword(self):
        """The goal's short name (its concept's link) in a 138 cell, shrinking toward 14 (138 at 14 is 167 at the
        row's 17); the reason's keyword (a concept, one or two words) on the cell's hover and the expanded card."""
        for g in GOALS:
            with self.subTest(goal=g):
                self.fits(f"te_pa_goal_link_short_{g}", 167, "row")
        self.fits("te_pa_goal_0", 167, "row")
        for m in re.finditer(r"(?m)^(concept_te_pa_reason_\w+) = \{", _read(CONCEPTS)):
            with self.subTest(keyword=m.group(1)):
                self.fits(m.group(1), 150, "row")

    def test_the_petition_box(self):
        """The heading 480 (its icon 24, the title, the months at the right); the firm's icon 40, 6, the ask 434;
        three answers of 156 with 6 between: 480."""
        box = _type_body(self.gui, "te_pa_petition_box")
        self.assertIn("maximumsize = { 434 -1 }", box)
        self.assertIn("size = { 40 40 }", box)
        self.assertEqual(40 + 6 + 434, 480)
        button = _type_body(self.gui, "te_pa_box_button")
        self.assertIn("size = { 156 28 }", button)
        self.assertIn("max_width = 148", button)
        self.assertEqual(3 * 156 + 2 * 6, 480)
        for shape in ("grant", "stand", "refuse"):
            with self.subTest(shape=shape):
                self.fits(f"te_pa_move_{shape}_btn", 148, "row")
        self.fits("te_pa_box_header", 300, "heading")
        self.fits("te_pa_box_months", 150, "row")

    def test_executive_and_goal(self):
        cell = _type_body(self.gui, "te_pa_cell")
        self.assertIn("maximumsize = { 236 -1 }", cell)
        self.assertIn("multiline = yes", cell)     # a goal's name or an executive's wraps
        self.fits("te_pa_row_exec_none", 236, "row")

    def test_the_detail_cells(self):
        self.fits("te_pa_det_share", 236, "row", SHARE)
        self.fits("te_pa_det_seat_none", 236, "row")


class StructureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gui = pa_gui()
        cls.loc = _all_loc()

    def test_the_bom(self):
        for path in (*(os.path.join(REPO, rel) for rel in PA_GUI_FILES), SGUIS):
            with self.subTest(path=os.path.relpath(path, REPO)):
                with open(path, "rb") as f:
                    head = f.read(6)
                self.assertEqual(head[:3], b"\xef\xbb\xbf")
                self.assertNotEqual(head[3:6], b"\xef\xbb\xbf")

    def test_the_sections_in_order(self):
        body = _type_body(self.gui, "te_pa_tab_body")
        content = _no_comments(body[body.index('block "te_pa_tab_layout"'):])
        # the second pass's petition box (Task W1) straight under the overview, the QoL pass's Standing Orders under
        # it, P2 of the 2026-12-03 play-test notes' What Our Firms Want under that, the chassis S3's movement actors
        # between them and the firms (shown only while one exists), and Phase 1's container actors after the
        # movement actors (shown only while one exists, none on main)
        # the owner's brief of 2026-12-12: column 1's what is happening and our rules, column 2's the actors (the
        # firms first), column 3's where they act
        self.assertEqual(re.findall(r"^\t+(te_\w+_(?:panel|card)) = \{\}", content, re.M),
                         ["te_pa_overview_panel", "te_pa_petition_panel", "te_pa_brief_panel", "te_pa_orders_panel",
                          "te_pa_wants_panel", "te_pa_roster_panel", "te_pa_ma_roster_panel", "te_pa_ca_roster_panel",
                          "te_pa_ca_crim_roster_panel", "te_pa_politics_panel", "te_pa_abroad_panel", "te_pa_ledger_panel"])
        self.assertIn("GetVariableSystem.Set('te_popup', 'help_private_actors')", body)
        self.assertIn('blockoverride "tab_open_journal" {}', body)
        self.assertIn("te_window_private_actors_tab_sgui", body[body.index('blockoverride "tab_gate"'):])

    def test_the_columns(self):
        columns = assert_wide_matches_narrow(self, "te_pa_wide_sections",
                                             layout=("te_pa_tab_body", "te_pa_tab_layout"))
        # one theme a column (the owner's brief of 2026-12-12): what is happening and our rules; the actors, the
        # firms then the movement actors and the container actors (each shown only while one exists); where they
        # act, Politics (Task 5a) and Abroad (Task 9) above the ledger. Regional Diversity is the National Politics
        # tab's (te_np_card_diversity), not this tab's.
        # What Our Actors Want last in column 1 (the owner's final polish of 2026-12-13)
        self.assertEqual(columns, [["te_pa_overview_panel", "te_pa_petition_panel", "te_pa_brief_panel",
                                    "te_pa_orders_panel", "te_pa_wants_panel"],
                                   ["te_pa_roster_panel", "te_pa_ma_roster_panel", "te_pa_ca_roster_panel",
                                    "te_pa_ca_crim_roster_panel"],
                                   ["te_pa_politics_panel", "te_pa_abroad_panel", "te_pa_ledger_panel"]])
        self.assertNotIn("te_rb_div_card", self.gui)
        self.assertNotIn("_visible", _type_body(self.gui, "te_pa_wide_sections"))

    def test_the_registry(self):
        tab = next(t for t in window_gen.TABS if t.key == "private_actors")
        self.assertEqual((tab.row, tab.body, tab.layout, tab.wide),
                         (2, "te_pa_tab_body", "te_pa_tab_layout", "te_pa_wide_sections"))
        self.assertEqual(tab.label, "te_window_tab_private_actors")
        self.assertEqual(self.loc[tab.label], "$te_pa_system_name$")
        # public: National Info shows any country's firms (§ 12.2 rule 4)
        self.assertTrue(tab.public)
        self.assertIn("private_actors", window_gen.NI_ORDER)
        # on its strip only while the rule is on, as every rule-gated tab; the economy strip's sixth
        self.assertEqual(tab.strip, window_gen.shown("te_window_private_actors_tab_unlock_sgui"))
        self.assertEqual(tab.unlock, "te_window_private_actors_tab_unlock_sgui")
        self.assertEqual([t.key for t in window_gen.TABS if t.row == 2][-1], "private_actors")
        self.assertEqual(len([t for t in window_gen.TABS if t.row == 2]), len(window_gen.SLOTS_SIX))

    def test_the_gates(self):
        sguis = _read(TAB_SGUIS)
        gate = _no_comments(_txt_block(sguis, "te_window_private_actors_tab_sgui"))
        self.assertRegex(gate, r"is_shown = \{ te_pa_on = yes \}")
        unlock = _no_comments(_txt_block(sguis, "te_window_private_actors_tab_unlock_sgui"))
        self.assertIn("is_shown = { te_pa_on = yes }", unlock)
        self.assertIn("is_valid = { te_pa_on = yes }", unlock)
        for block in (gate, unlock):
            self.assertNotIn("has_game_rule", block)    # the rule is read through te_pa_on alone
            self.assertNotIn("scope:", block)

    def test_the_help_popup_is_in_the_root(self):
        popups = _read(POPUPS)
        self.assertIn("te_private_actors_help_popup = {}", popups)
        popup = _type_body(self.gui, "te_private_actors_help_popup")
        self.assertIn("GetVariableSystem.HasValue('te_popup', 'help_private_actors')", popup)
        self.assertIn("te_private_actors_help_body = {}", popup)

    def test_the_rows_read_the_rows_list(self):
        roster = _type_body(self.gui, "te_pa_roster_panel")
        self.assertIn("datamodel = \"[DataModelFirst( Country.MakeScope.GetList('te_pa_rows'), '(int32)5' )]\"", roster)
        self.assertRegex(roster, r"te_pa_firm_row = \{\s*datacontext = \"\[Scope\.GetScriptContainer\]\"")
        row = _type_body(self.gui, "te_pa_firm_row")
        # the company through the row's copy, never Company.MakeScope (unproven)
        self.assertIn("ScriptContainer.MakeScope.Var('te_pa_r_firm').GetCompany", row)
        self.assertNotIn("Company.MakeScope", self.gui)
        self.assertIn("FancyTooltip_Company = {}", row)

    def test_the_posture_buttons(self):
        """One scripted GUI a posture, the row passed as te_pa_row; each sets its posture with Task 2's verb, grays
        the posture held and says in a custom_tooltip what the posture does. The second pass moves the three buttons
        off the roster's row (spec § 6.6: the window is the detail; Task W2 mounts them on the firm's page)."""
        sguis = _read(SGUIS)
        for name, (code, verb) in POSTURES.items():
            with self.subTest(posture=name):
                sgui = f"te_pa_posture_{name}_sgui"
                block = _no_comments(_txt_block(sguis, sgui))
                self.assertIn("saved_scopes = { te_pa_row }", block)
                self.assertIn("ai_is_valid = { always = no }", block)
                self.assertIn(f"te_pa_can_set_posture = {{ POSTURE = {code} NAME = {name} }}", block)
                self.assertRegex(block, rf"custom_tooltip = \{{\s*text = te_pa_posture_{name}_does_tt\s*"
                                        rf"te_pa_cmd_set_posture = \{{ POSTURE = {code} VERB = {verb} \}}\s*\}}")
                tooltip = self.loc[f"te_pa_posture_{name}_btn_tt"]
                self.assertIn("ScriptedGui.IsValidTooltip( GuiScope.SetRoot( GetPlayer.MakeScope ).AddScope( "
                              "'te_pa_row', ScriptContainer.MakeScope ).End )", tooltip)
                self.assertIn("ScriptedGui.ExecuteTooltip(", tooltip)
                for key in (f"te_pa_posture_{name}_does_tt", f"te_pa_posture_not_held_{name}_tt"):
                    self.assertIn(key, self.loc)
        # the command saves the owner as te_pa_home before te_pa_set_posture, and copies the row again
        cmd = _txt_block(_read(CORE_EFFECTS), "te_pa_cmd_set_posture")
        self.assertLess(cmd.index("save_scope_as = te_pa_home"), cmd.index("te_pa_set_posture = {"))
        self.assertLess(cmd.index("te_pa_set_posture = {"), cmd.index("te_pa_row_sync = yes"))
        # the check fails closed with no row, and asks that the firm is the country's
        can = _txt_block(_read(CORE_TRIGGERS), "te_pa_can_set_posture")
        self.assertEqual(can.count("exists = scope:te_pa_row"), 2)
        self.assertIn("owner = root", can)
        self.assertIn("NOT = { var:te_pa_posture ?= $POSTURE$ }", can)

    def test_the_concession_lists_start_collapsed_and_still_warn(self):
        """U4 of the play-test notes of 2026-12-03: each of the Abroad section's lists collapses, as the ledger does,
        and starts closed; its header keeps the count, and under the header of the list abroad a line names its most
        troubled concession, recorded with the rows, so the closed list still warns."""
        panel = _type_body(self.gui, "te_pa_abroad_panel")
        for lst, count in (("here", "te_pa_ab_here_n"), ("out", "te_pa_ab_out_n")):
            with self.subTest(list=lst):
                flag = f"te_pa_ab_{lst}_open"
                self.assertIn(f"GetVariableSystem.Toggle('{flag}')", panel)
                rows = panel[panel.index(f"GetList('te_pa_ab_{lst}')") - 400:panel.index(f"GetList('te_pa_ab_{lst}')")]
                self.assertIn(f"visible = \"[GetVariableSystem.Exists('{flag}')]\"", rows)
                self.assertIn(f"ScriptValue('{count}')", self.loc[f"te_pa_ab_{lst}_count"])
                # the one line that says there are none shows open or closed
                end = panel.index(f'text = "te_pa_ab_{lst}_none"')
                self.assertNotIn(flag, panel[panel.rindex("te_pa_note = {", 0, end):end])
        # the warning line likewise, while a concession abroad is troubled
        end = panel.index('text = "te_pa_ab_out_worst"')
        worst = panel[panel.rindex("te_pa_line = {", 0, end):end]
        self.assertNotIn("te_pa_ab_out_open", worst)
        self.assertIn("ScriptValue('te_pa_ab_worst_n'), '(CFixedPoint)0'", worst)
        # the record: from the rows (so a concession kept quietly stays out), all three fields or none, after them
        fx = _no_comments(_read(os.path.join(REPO, "common", "scripted_effects", "te_pa_abroad_effects.txt")))
        refresh = _txt_block(fx, "te_pa_ab_refresh")
        # (issue #2383: the rows abroad are made by one of two effects, from the firms' own indexes or the world's)
        self.assertGreater(refresh.index("te_pa_ab_worst_clear = yes"), refresh.rindex("te_pa_ab_out_by_"))
        for maker in ("te_pa_ab_out_one", "te_pa_ab_out_by_index"):
            self.assertIn("LIST = te_pa_ab_out", _txt_block(fx, maker))
        write = _txt_block(fx, "te_pa_ab_refresh")
        self.assertIn("variable = te_pa_ab_out", write)
        self.assertIn("order_by = te_pa_ab_trouble_order", write)
        self.assertLess(write.index("te_pa_ab_worst_clear = yes"), write.index("ordered_in_list"))
        for field in ("state", "firm"):
            self.assertIn(f"has_variable = te_pa_ab_{field}", write)
            self.assertIn(f"name = te_pa_ab_worst_{field} value = scope:te_pa_ab_worst_row.var:te_pa_ab_{field}", write)
        self.assertIn("te_pa_ab_worst_clear = yes", _txt_block(fx, "te_pa_abroad_teardown"))
        for var in ("tr", "state", "firm"):
            self.assertIn(f"te_pa_drop = {{ VAR = te_pa_ab_worst_{var} }}", _txt_block(fx, "te_pa_ab_worst_clear"))

    def test_the_ledger_starts_collapsed_newest_first(self):
        ledger = _type_body(self.gui, "te_pa_ledger_panel")
        self.assertIn("GetVariableSystem.Toggle('te_pa_ledger_open')", ledger)
        panel = _block_from(ledger, ledger.index("te_pa_panel = {") + len("te_pa_panel = "))
        self.assertIn("visible = \"[GetVariableSystem.Exists('te_pa_ledger_open')]\"", panel)
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_pa_ledger_view')]\"", panel)
        # the view is rebuilt newest first after each line, past the eviction
        add = _txt_block(_read(LEDGER_EFFECTS), "te_pa_ledger_write")
        self.assertLess(add.index("destroy_container = yes"), add.index("te_pa_ledger_view_rebuild = yes"))
        view = _txt_block(_read(LEDGER_EFFECTS), "te_pa_ledger_view_rebuild")
        self.assertIn("order_by = te_pa_ledger_recency_order", view)
        self.assertIn("max = 20", view)
        # a line names its firm, "author unknown" for a secret one, a fallback for a firm that has gone
        line = _type_body(self.gui, "te_pa_ledger_row")
        for key in ("te_pa_ledger_row_unknown", "te_pa_ledger_row_gone", "te_pa_ledger_row_named"):
            self.assertIn(f"'{key}'", line)
            self.assertIn("ScriptContainer.GetCustom('te_pa_ledger_line')", self.loc[key])
        self.assertIn("Author unknown", self.loc["te_pa_ledger_row_unknown"])
        self.assertIn("Var('te_pa_l_actor').GetCompany.IsValid", line)
        self.assertIn("HasVariable('te_pa_l_gone')", line)
        clear = _txt_block(_read(CORE_EFFECTS), "te_pa_clear_firm")
        self.assertIn("set_variable = { name = te_pa_l_gone value = 1 }", clear)

    def test_every_holding_has_a_chip_a_card_and_a_count(self):
        # the second pass (Task W2): a holding's card in the Private Actors window, ranked in
        # te_pa_window_values.txt (test_private_actors_window.py holds the order)
        chips = _type_body(self.gui, "te_pa_holding_chips")
        count = _txt_block(_read(CORE_VALUES), "te_pa_row_holdings_count")
        ranks = _read(os.path.join(REPO, "common", "script_values", "te_pa_window_values.txt"))
        for h in HOLDINGS:
            with self.subTest(holding=h):
                shown = f"[GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_{h}'), '(CFixedPoint)0' )]"
                self.assertIn(f'visible = "{shown}"', chips)
                self.assertRegex(self.gui, rf"type te_pa_card_{h} = te_pa_holding_card \{{")
                self.assertIn(f"var:te_pa_r_{h} > 0", count)
                self.assertIn(f"var:te_pa_r_{h} > 0", _txt_block(ranks, f"te_pa_row_holding_rank_{h}"))
                for key in (f"te_pa_chip_{h}_tt", f"te_pa_holding_{h}"):
                    self.assertIn(key, self.loc)

    def test_the_goals_have_every_goal(self):
        # the second pass (Task W2): the goals as bars on the firm's page in the window
        goals = _type_body(self.gui, "te_pa_page_goals")
        for n, g in enumerate(GOALS, 1):
            with self.subTest(goal=g):
                self.assertIn(f"'(CFixedPoint){n}' )]", goals)
                self.assertIn(f'text = "te_pa_goal_link_short_{g}"', goals)
                self.assertIn(f"GetVariableValue('te_pa_r_s_{g}')", goals)
                tip = self.loc[f"te_pa_aw_goal_{n}_tt"] + self.loc[f"te_pa_aw_goal_{n}_fig"]
                for kind in ("p", "w", "s", "n"):
                    self.assertIn(f"GetVariableValue('te_pa_r_{kind}_{g}')", tip)
                # this turn's chance (the owner's randomness of 2026-11-29): its own line under the figures, signed
                # and colored as the page's other signed figures, and none while it is 0 or unread (the row's copy is
                # 0 then); the figures line alone in its place, so no loc value starts with a line break (rule 8)
                self.assertIn(f"SelectLocalization( Not( EqualTo_CFixedPoint( ScriptContainer.GetVariableValue("
                              f"'te_pa_r_n_{g}'), '(CFixedPoint)0' ) ), 'te_pa_aw_goal_{n}_chance', "
                              f"'te_pa_aw_goal_{n}_fig' )", self.loc[f"te_pa_aw_goal_{n}_tt"])
                self.assertEqual(self.loc[f"te_pa_aw_goal_{n}_chance"],
                                 f"$te_pa_aw_goal_{n}_fig$\\nChance this turn: "
                                 f"[ScriptContainer.GetVariableValue('te_pa_r_n_{g}')|+=1]")

    def test_a_rows_hovers_read_the_row_alone(self):
        """A tooltip inside a datamodel item renders with the item's datacontext only (gotcha #24): each hover
        key a row or a ledger line shows reads its ScriptContainer (or a company or state reached from it), or
        GetPlayer under the guard, never the tab's Country."""
        # (the firm's page in the window, the second pass's Task W2: test_private_actors_window.py's WindowTest)
        types = ("te_pa_firm_row", "te_pa_goal_held_icon", "te_pa_holding_chips",
                 "te_pa_ledger_row", "te_pa_row_bar", "te_pa_firm_open_button",
                 # the roster's expanded view (test_private_actors_window.py's RosterViewTest)
                 "te_pa_firm_row_expanded", "te_pa_rx_currency", "te_pa_rx_chips", "te_pa_rx_chip")
        seen = set()
        for name in types:
            body = _type_body(self.gui, name)
            for key in re.findall(r'\btooltip = "(\w+)"', body):
                seen.add(key)
                with self.subTest(key=key):
                    text = self._closure(key)
                    self.assertNotIn("Country.", text)
        self.assertGreater(len(seen), 10)

    def _closure(self, key, depth=0):
        v = self.loc.get(key, "")
        out = [v]
        for k in re.findall(r"\$(\w+)\$", v) + re.findall(r"'(te_pa_\w+)'", v):
            if depth < 5:
                out.append(self._closure(k, depth + 1))
        return "\n".join(out)

    def test_every_key_exists(self):
        keys = set(re.findall(r'\b(?:text|tooltip) = "(te_\w+)"', self.gui))
        keys |= set(re.findall(r"'(te_pa_\w+)'", self.gui)) - {"te_pa_row", "te_pa_rows", "te_pa_ledger_view",
                                                                  "te_pa_ledger_open", "te_pa_firm_open_",
                                                                  # the second pass's W1: the move's and the record's
                                                                  # firm (country variables), the window's focus key
                                                                  "te_pa_move_firm", "te_pa_pt_firm",
                                                                  "te_pa_actor_focus",
                                                                  # the Year in Brief: its list, its client-side flag
                                                                  # and the value saying a brief has been drawn up
                                                                  "te_pa_brief", "te_pa_brief_closed",
                                                                  "te_pa_brief_rolled_value",
                                                                  # an organization's petition (a country variable,
                                                                  # its movement) its rows' mark reads, 2026-12-11
                                                                  "te_pa_move_org",
                                                                  # Directed Privatization, 2026-12-14: its lines' list,
                                                                  # the firm they were made for, a line's firm
                                                                  "te_pa_pz_rows", "te_pa_pz_open_firm", "te_pa_pz_firm",
                                                                  # W2: the window's client-side flag (Show All went
                                                                  # when the cards closed to their heads, 2026-12-08)
                                                                  "te_pa_property_open",
                                                                  # the owner, 2026-12-08: each currency and each
                                                                  # holding card closes to its head on a flag of its own
                                                                  *(f"te_pa_cur_{c}_open" for c in ("funds", "conn",
                                                                                                     "stand", "fv")),
                                                                  *(f"te_pa_ma_cur_{c}_open" for c in ("funds", "conn",
                                                                                                        "stand", "fv")),
                                                                  *(f"te_pa_hold_{h}_open" for h in (
                                                                      "cartel", "reg", "press", "town", "lab", "found",
                                                                      "cn", "lc", "lch", "sec", "lob", "dat", "off")),
                                                                  # the owner, 2026-12-09: Goals, Market Power and
                                                                  # Boldness, and a movement's Aims and Militancy, each
                                                                  # close to a head line on a flag of its own
                                                                  "te_pa_goals_open", "te_pa_power_open",
                                                                  "te_pa_bold_open", "te_pa_ma_aims_open",
                                                                  "te_pa_ma_mil_open",
                                                                  # a regional bloc's Regional Leverage terms
                                                                  # (2026-12-17, as Market Power opens)
                                                                  "te_pa_ca_rb_lev_open",
                                                                  # the roster's view (Compact or Expanded)
                                                                  "te_pa_roster_view",
                                                                  # the QoL pass's cross-links: the foreign page's
                                                                  # client-side flag, the view's list, capital and two
                                                                  # saved scopes, and the Politics section's firms
                                                                  # (country variables) its arrows read
                                                                  "te_pa_actor_foreign", "te_pa_view_rows",
                                                                  "te_pa_view_cap", "te_pa_view_src", "te_pa_view_slot",
                                                                  # Organizations Abroad (2026-12-13): the popup's
                                                                  # country and marked organization (player variables)
                                                                  "te_pa_fb_view_cap", "te_pa_fb_view_org",
                                                                  # the rights track's third pass: the petition box's
                                                                  # reach line, shown for kind 6 (a country variable)
                                                                  "te_pa_move_kind",
                                                                  # the chassis S3: the movement actors' rows (a
                                                                  # country list); S4: the Movements section's Show
                                                                  # All (a client-side flag)
                                                                  "te_pa_ma_rows", "te_pa_ma_all_open",
                                                                  # the firms' Show All (2026-12-13, a client-side flag)
                                                                  "te_pa_all_open",
                                                                  # Phase 1's container host: the container actors'
                                                                  # rows (a country list), their section's Show All
                                                                  # and their page's four currencies' drop-downs
                                                                  # (client-side flags)
                                                                  "te_pa_ca_rows",
                                                                  *(f"te_pa_ca_cur_{c}_open" for c in ("funds", "conn",
                                                                                                        "stand", "fv")),
                                                                  # organizations A1b: Emergency Measures' stamp (a
                                                                  # country variable) its button swaps on
                                                                  "te_pa_c_emergency",
                                                                  # B2: an attack on civilians' window (a country
                                                                  # variable) that shows Protect the State
                                                                  "te_pa_c_deed_until",
                                                                  # U4 of the play-test notes of 2026-12-03: the
                                                                  # Abroad section's two lists' client-side flags
                                                                  "te_pa_ab_here_open", "te_pa_ab_out_open",
                                                                  # P2 of the play-test notes of 2026-12-03: What Our
                                                                  # Firms Want's client-side flag and its stored count
                                                                  # (a country variable)
                                                                  "te_pa_fw_open", "te_pa_fw_firms",
                                                                  # the polish brief of 2026-12-12: each roster's
                                                                  # fold (client-side flags)
                                                                  "te_pa_roster_closed", "te_pa_ma_roster_closed",
                                                                  "te_pa_ca_roster_closed",
                                                                  "te_pa_ca_crim_roster_closed", "te_pa_ca_rb_states_closed"}
        keys = {k for k in keys if not k.startswith(("te_pa_side_top_", "te_pa_pt_top_"))}
        keys = {k for k in keys if not k.startswith(("te_pa_r_", "te_pa_l_", "te_pa_tab_", "te_pa_row_holdings"))
                and not k.endswith("_sgui")}
        # Task 5a's Politics section: the guarded readers it calls (te_pa_pol_*, te_pa_politics_values.txt), its list
        # and its rows' variables
        politics = os.path.join(REPO, "common", "script_values", "te_pa_politics_values.txt")
        values = set(re.findall(r"(?m)^(te_pa_\w+) = ", _read(politics)))
        # Task 6's readers the actions section calls (te_pa_row_arb_left, te_pa_workforce_values.txt)
        workforce = os.path.join(REPO, "common", "script_values", "te_pa_workforce_values.txt")
        values |= set(re.findall(r"(?m)^(te_pa_\w+) = ", _read(workforce)))
        # Task 9's Abroad section: its readers (te_pa_abroad_values.txt), its two lists and its rows' variables, and
        # the Expel button's saved scope
        abroad = os.path.join(REPO, "common", "script_values", "te_pa_abroad_values.txt")
        values |= set(re.findall(r"(?m)^(te_pa_\w+) = ", _read(abroad)))
        # the frame's readers the petition box calls (te_pa_v_move_months, te_pa_moves_values.txt)
        # the late-era holdings' card readers (te_pa_row_lch_*, te_pa_late_values.txt)
        late = os.path.join(REPO, "common", "script_values", "te_pa_late_values.txt")
        values |= set(re.findall(r"(?m)^(te_pa_\w+) = ", _read(late)))
        moves = os.path.join(REPO, "common", "script_values", "te_pa_moves_values.txt")
        values |= set(re.findall(r"(?m)^(te_pa_\w+) = ", _read(moves)))
        # the second pass's W2: the window's readers (te_pa_window_values.txt), and the holdings' and the ladder's
        # values its cards and its Boldness read
        # and the third pass's Favor: its card's readers (te_pa_fv_row_*); the third pass's laws track: the petition
        # box's reader, te_pa_campaign_values.txt
        # (organizations A1b: the row's chips and the page's actions, te_pa_osa_values.txt)
        # (the tab redesign's PR 4: the overview's movement and container lines, te_pa_ov_*, beside the rows' values)
        # (the national balance sheet: the firms' account's readers in the Year in Brief, te_pa_brief_values.txt)
        for name in ("window", "trust", "tech", "protect", "core", "actions", "favor", "campaign", "osa", "ma", "ca", "pz",
                     "brief", "mk"):
            path = os.path.join(REPO, "common", "script_values", f"te_pa_{name}_values.txt")
            values |= set(re.findall(r"(?m)^(te_pa_\w+) = ", _read(path)))
        # the customizable localizations the row's cells call (te_pa_row_goal_short, te_pa_reason_keyword)
        custom = os.path.join(REPO, "common", "customizable_localization", "te_pa_custom_loc.txt")
        values |= set(re.findall(r"(?m)^(te_pa_\w+) = \{", _read(custom)))
        # and the generated ones (organizations A1a: the organization's name, te_pa_org_name_c)
        gen_custom = os.path.join(REPO, "common", "customizable_localization", "te_pa_gen_custom_loc.txt")
        values |= set(re.findall(r"(?m)^(te_pa_\w+) = \{", _read(gen_custom)))
        # (the third pass's laws track: the Politics section's movement rows, te_pa_mv_view)
        # (step 2 of the holding requests: the records' list and a record's tags and firm, te_pa_rec_effects.txt)
        keys = {k for k in keys - values - {"te_pa_pol_view", "te_pa_mv_view", "te_pa_ab_here", "te_pa_ab_out",
                                            "te_pa_ab_row", "te_pa_rec_rows", "te_pa_rec_firm", "te_pa_rec_town",
                                            # issue #2383: the firm's own lists its page's cards read
                                            "te_pa_rec_list", "te_pa_ab_mine",
                                            "te_pa_rec_found", "te_pa_rec_lab",
                                            # holding requests step 5: the page's Locals rows (the state card's kind-9
                                            # lines, te_pa_k_lc_mv) and their fields
                                            "te_pa_lc_rows", "te_pa_k_mv", "te_pa_k_lc_st", "te_pa_k_ceil",
                                            "te_pa_k_price", "te_pa_k_upk",
                                            # the privatize popup's line and choices (te_pa_pz_sguis.txt): a scope
                                            # name and variables
                                            "te_pa_pz_line", "te_pa_pz_btype", "te_pa_pz_on", "te_pa_pz_sel",
                                            # the Markets page (te_pa_mk_effects.txt): its focus name, its lists, a
                                            # scope name and its entries' variables
                                            "te_pa_markets", "te_pa_mk_rows", "te_pa_mk_firms", "te_pa_mk_entry",
                                            "te_pa_mk_btype", "te_pa_mke_firm", "te_pa_mke_share"}
                if not k.startswith(("te_pa_pv_", "te_pa_ab_state", "te_pa_ab_firm", "te_pa_ab_home", "te_pa_ab_host",
                                     "te_pa_ab_prot", "te_pa_ab_str", "te_pa_ab_trouble", "te_pa_ab_kind",
                                     "te_pa_ab_rival", "te_pa_ab_force", "te_pa_ab_expel", "te_pa_ab_n",
                                     # W2: a concession's row on its card (te_pa_ab_quiet, and the rules track's four)
                                     "te_pa_ab_quiet", "te_pa_ab_ceil", "te_pa_ab_price", "te_pa_ab_upk",
                                     "te_pa_ab_st",
                                     # the Concessions track's C7: its draw and whether it pays for itself
                                     "te_pa_ab_draw", "te_pa_ab_sf",
                                     # the QoL pass's holding deltas: its trend
                                     "te_pa_ab_dy"))
                or k in self.loc}
        self.assertGreater(len(keys), 60)
        for key in sorted(keys):
            with self.subTest(key=key):
                self.assertTrue(key in self.loc, f"{key} has no loc")



class OverviewActorsTest(unittest.TestCase):
    """The overview covers every kind of actor (the owner's final polish of 2026-12-13: a cross-actor 2 x 2): Firms,
    Firm Power and Goal, Organizations (their furthest stage and highest militancy, read from the rows' copies, so it
    never disagrees with the rows under Organizations) and Regional Blocs (the highest Leverage), the grid shown while
    the country has any actor; the firms' two lines only with a firm, the criminal network's while it has one."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _no_comments(pa_gui())
        cls.loc = _all_loc()
        cls.panel = _type_body(cls.gui, "te_pa_overview_panel")
        cls.values = _read(os.path.join(REPO, "common", "script_values", "te_pa_ma_values.txt"))
        cls.custom = _read(os.path.join(REPO, "common", "customizable_localization", "te_pa_custom_loc.txt"))

    def test_the_grid_is_every_actors(self):
        cells = [_block_from(self.panel, m.end() - 1) for m in re.finditer(r"te_pa_ov_cell = \{", self.panel)]
        self.assertEqual([re.search(r'tooltip = "(\w+)"', c).group(1) for c in cells],
                         ["te_pa_ov_firms_tt", "te_pa_ov_power_tt", "te_pa_ov_org_tt", "te_pa_ov_ca_tt"])
        for count in ("te_pa_tab_firms", "te_pa_ov_ma_n", "te_pa_ov_rb_n"):
            self.assertIn(f"Country.MakeScope.ScriptValue('{count}'), '(CFixedPoint)0' )", self.panel)
        self.assertIn("te_pa_ov_orgs", self.loc["te_pa_ov_org_word"])
        self.assertIn("[Country.GetCustom('te_pa_ov_ma_stage')]", self.loc["te_pa_ov_org_word"])
        self.assertIn("te_pa_ov_org_mil", self.loc["te_pa_ov_org_fig"])
        self.assertIn("te_pa_ov_rb_n", self.loc["te_pa_ov_rb_word"])
        self.assertIn("te_pa_ov_rb_top_lev", self.loc["te_pa_ov_rb_fig"])
        # with none of a kind, its box says None and prints no 0 (the GUI review of 2027-01)
        self.assertIn("'te_pa_ov_org_fig', 'te_pa_empty'", self.panel)
        self.assertIn("'te_pa_ov_rb_word', 'te_pa_ov_top_fig_none'", self.panel)
        self.assertIn("'te_pa_ov_rb_fig', 'te_pa_empty'", self.panel)
        self.assertIn("te_pa_tab_prospering", self.loc["te_pa_ov_cond_word"])
        self.assertIn("te_pa_tab_failing", self.loc["te_pa_ov_cond_fig"])
        self.assertIn("te_pa_ov_goal_short", self.loc["te_pa_ov_goal_line"])
        # the firms' two lines that stood under the grid moved to the firms' account (the Year in Brief); the network's
        # line stays
        for hover in ("te_pa_bs_kb_tt", "te_pa_ov_rs_tt"):
            self.assertNotIn(f'tooltip = "{hover}"', self.panel)
        self.assertIn("ScriptValue('te_pa_ov_crim_n')", self.panel)

    def test_the_movement_line_reads_the_rows(self):
        for name, order in (("te_pa_ov_org_stage", "te_pa_ov_row_stage_order"),
                            ("te_pa_ov_org_mil", "te_pa_ov_row_mil_order")):
            with self.subTest(value=name):
                body = _txt_block(self.values, name)
                self.assertIn("variable = te_pa_ma_rows", body)
                self.assertIn(f"order_by = {order}", body)
                self.assertIn("position = 0", body)
                self.assertIn("te_pa_ov_orgs > 0", body)
        self.assertIn("var:te_pa_r_stage", _txt_block(self.values, "te_pa_ov_row_stage_order"))
        self.assertIn("var:te_pa_r_mil", _txt_block(self.values, "te_pa_ov_row_mil_order"))
        self.assertIn("limit = { has_variable = te_pa_r_stage }", _txt_block(self.values, "te_pa_ov_orgs"))
        # the stage's word as the rows print it, furthest first
        stage = _txt_block(self.custom, "te_pa_ov_ma_stage")
        keys = re.findall(r"localization_key = (te_pa_org_stage_\d)", stage)
        self.assertEqual(keys, ["te_pa_org_stage_4", "te_pa_org_stage_3", "te_pa_org_stage_2", "te_pa_org_stage_1"])

    def test_the_texts_are_plain_and_neutral(self):
        """National Info shows another country's overview: no "we", "our" or "us", no "firm" in an organization's box,
        and each hover under the long-tooltip audit's 500."""
        for key in ("te_pa_ov_org_cap", "te_pa_ov_org_word", "te_pa_ov_org_fig", "te_pa_ov_org_tt", "te_pa_ov_rb_cap",
                    "te_pa_ov_rb_word", "te_pa_ov_rb_fig", "te_pa_ov_ca_tt"):
            with self.subTest(key=key):
                text = self.loc[key]
                self.assertNotRegex(text, r"(?i)\b(we|our|us)\b")
                self.assertNotRegex(text, r"(?i)\bfirms?\b")
                self.assertNotIn("—", text)
                self.assertNotIn("GetPlayer", text)
                self.assertLess(len(text), 500)


class QuietColumnTest(unittest.TestCase):
    """The third column stays short while nothing happens there (the owner's brief of 2026-12-12: Abroad collapsed at
    "0 here, 0 abroad", and Politics one line): each section keeps its heading, and below it shows either one line
    or everything it shows today, on a value that counts what it would list."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _no_comments(pa_gui())
        cls.loc = _all_loc()
        cls.politics = _read(os.path.join(REPO, "common", "script_values", "te_pa_politics_values.txt"))
        cls.abroad = _read(os.path.join(REPO, "common", "script_values", "te_pa_abroad_values.txt"))

    def test_each_section_shows_one_line_or_its_body(self):
        for panel, value, note in (("te_pa_politics_panel", "te_pa_pol_busy", "te_pa_pol_idle"),
                                   ("te_pa_abroad_panel", "te_pa_ab_busy", "te_pa_ab_idle")):
            with self.subTest(panel=panel):
                body = _type_body(self.gui, panel)
                busy = f"GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue('{value}'), '(CFixedPoint)0' )"
                head_end = body.index("te_pa_heading = {")
                head_end = head_end + len(_block_from(body, body.index("{", head_end)))
                rest = body[head_end:]
                # the line first, then the body, each on the other's side of the one value
                line = _block_from(rest, rest.index("{", rest.index("te_pa_note = {")))
                self.assertIn(f'visible = "[Not( {busy} )]"', line)
                self.assertIn(f'text = "{note}"', line)
                self.assertIn(f'tooltip = "{note}_tt"', line)
                wrap = _block_from(rest, rest.index("{", rest.index("flowcontainer = {")))
                self.assertIn(f'visible = "[{busy}]"', wrap[:200])
                self.assertLess(rest.index("te_pa_note = {"), rest.index("flowcontainer = {"))
                # the body holds everything else the panel draws
                self.assertEqual(rest.count("te_pa_subheader = {") + rest.count("te_pa_list_header = {"),
                                 wrap.count("te_pa_subheader = {") + wrap.count("te_pa_list_header = {"))

    def test_the_values_count_what_the_sections_list(self):
        pol = _txt_block(self.politics, "te_pa_pol_busy")
        for part in ("te_pa_pol_has_law", "te_pa_pol_has_pt", "te_pa_pol_secret_value > 0",
                     "variable = te_pa_pol_view", "variable = te_pa_mv_view"):
            with self.subTest(part=part):
                self.assertIn(part, pol)
        ab = _txt_block(self.abroad, "te_pa_ab_busy")
        for part in ("te_pa_ab_here_n", "te_pa_ab_out_n", "te_pa_ab_bribes_n"):
            with self.subTest(part=part):
                self.assertIn(part, ab)
        # the heading's count stays, so a closed Abroad still says "0 here, 0 abroad"
        self.assertIn('text = "te_pa_ab_header_right"', _type_body(self.gui, "te_pa_abroad_panel"))

    def test_the_lines_are_plain_and_neutral(self):
        for key in ("te_pa_pol_idle", "te_pa_pol_idle_tt", "te_pa_ab_idle", "te_pa_ab_idle_tt"):
            with self.subTest(key=key):
                text = self.loc[key]
                self.assertNotRegex(text, r"(?i)\b(we|our|us)\b")
                self.assertNotIn("—", text)
                self.assertNotIn("GetPlayer", text)
                self.assertLess(len(text), 500)


if __name__ == "__main__":
    unittest.main()
