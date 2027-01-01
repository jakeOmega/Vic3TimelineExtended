"""Private Actors Phase 1, the container host's GUI (plan docs/superpowers/plans/2026-12-09-pa-container-host.md,
Task 2): a container actor's own section, list, read-only page and ledger line, in gui/te_pa_ca.gui. What is pinned:

- the types are the container library's own (te_pa_ca_*, gui/te_pa_ca.gui), and each section shows only while the
  country's te_pa_ca_rows holds a row, which nothing makes on main (te_pa_ca_debug_on is 0), so main draws nothing new;
- the mounts: the tab's section after the movement actors', the window's list between the movements and the firms,
  the page from te_pa_ca_rows under the focus test, the ledger's third row (te_pa_l_is_ma_value below 0) after the
  movement's, and Recent the same test;
- no container type, and no text of the container's own, reads a company, a political movement, an owner, the player,
  or a culture or religion (the spec's identity bar): the actor has no vanilla object, and a container has no owner;
- the window's focus key is one form everywhere, its seat's name after the prefix 'te_pa_ca:' (on a ledger line the seat
  the line stored), so it never matches a firm's or a movement's (both vanilla names, which hold no colon) and two
  blocs never share one;
- the page is read only in Phase 1: every click sets a client-side flag, none runs script;
- the name is the custom loc te_pa_ca_name, read off a row, a ledger entry or the actor, and the cells fit their text.

Run: .venv/bin/python -m pytest test_pa_container_gui.py -q
"""

import re
import unittest
from pathlib import Path

from gui_test_helpers import load_loc, pa_gui
from test_banking_layout import _block_from, _read
from test_private_actors_tab import _Budget, _no_comments

ROOT = Path(__file__).resolve().parent
CA_GUI = "gui/te_pa_ca.gui"
CUSTOM_LOC = ROOT / "common" / "customizable_localization" / "te_pa_custom_loc.txt"
WINDOW_VALUES = ROOT / "common" / "script_values" / "te_pa_window_values.txt"

TYPES = {"te_pa_ca_open_button", "te_pa_ca_row", "te_pa_ca_row_expanded", "te_pa_ca_roster_panel",
         "te_pa_ca_crim_roster_panel", "te_pa_ca_switch_row",
         "te_pa_ca_actor_list", "te_pa_ca_crim_actor_list", "te_pa_ca_page", "te_pa_ca_page_header", "te_pa_ca_page_currencies",
         "te_pa_ca_page_recent", "te_pa_ca_ledger_row", "te_pa_ca_page_rb_states",
         "te_pa_ca_page_rb_politics", "te_pa_ca_page_rb_cohesion",
         "te_pa_ca_page_rb_fx", "te_pa_ca_page_rb_money", "te_pa_ca_page_rb_lev", "te_pa_ca_page_rb_holdings",
         "te_pa_ca_page_rb_posture", "te_pa_ca_rb_state_row", "te_pa_ca_rb_tie_row", "te_pa_ca_page_rb_actions", "te_pa_ca_page_rb_directive", "te_pa_ca_page_rb_grants", "te_pa_ca_page_crim_grants", "te_pa_ca_page_crim_why",
         "te_pa_ca_page_crim_states", "te_pa_ca_page_crim_ring", "te_pa_ca_page_crim_holdings",
         "te_pa_ca_page_crim_actions"}
CA_EMPTY = "Not( IsDataModelEmpty( Country.MakeScope.GetList('te_pa_ca_rows') ) )"
IS_MA = "ScriptContainer.MakeScope.ScriptValue('te_pa_l_is_ma_value')"
# The focus key: the actor's seat's name (a row's te_pa_r_seat), and on a ledger line the seat it stored
# (te_pa_l_ca_key). Not its name through custom loc: there every bloc's key came out the same (2026-12-10). Not the
# seat's GetIDString: from a variable the state is const, and the engine refused it at load (2026-12-11).
FOCUS = "Concatenate( Select_CString( EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_ca_type'), '(CFixedPoint)3' ), 'te_pa_crim:', 'te_pa_ca:' ), ScriptContainer.MakeScope.Var('te_pa_r_seat').GetState.GetNameNoFormatting )"
FOCUS_LINE = "Concatenate( Select_CString( EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_l_ca_type'), '(CFixedPoint)3' ), 'te_pa_crim:', 'te_pa_ca:' ), ScriptContainer.MakeScope.Var('te_pa_l_ca_key').GetState.GetNameNoFormatting )"
# What no container type and no container text may read: a company or a political movement (the actor has neither),
# an owner (a container has none: its country is its parent), the player (the page shows the shown country), and a
# culture or religion (the spec's identity bar, § 2.3).
FORBIDDEN = re.compile(r"Company|PoliticalMovement|GetOwner|\bowner\b|GetPlayer|Culture|Religion|culture|religion")
# The container's money switches (te_pa_fig_r_<field>, the owner's money rule of 2026-12-08), its own text.
FIGS = ("inc_ca", "inc_other", "out_points", "out_upkeep")


def gui_type(name, text=None):
    """The body of `type name = ...` in the Private Actors GUI library, comments stripped."""
    source = _no_comments(pa_gui() if text is None else text)
    m = re.search(rf"(?m)^\ttype {re.escape(name)} = \w+ \{{", source)
    assert m, f"no type {name}"
    return _block_from(source, m.end() - 1)


def txt_block(text, name):
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert m, f"no {name}"
    return _block_from(text, m.end() - 1)


class ContainerGuiTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.ca = _read(str(ROOT / CA_GUI))
        cls.ca_bare = _no_comments(cls.ca)
        cls.loc = load_loc()

    def test_the_types_are_the_container_library_s(self):
        here = set(re.findall(r"(?m)^\ttype (te_pa_ca_\w+) = ", self.ca))
        self.assertEqual(here, TYPES)
        # and no other file of the library defines one
        rest = _no_comments(pa_gui()).replace(self.ca_bare, "")
        self.assertFalse(re.findall(r"(?m)^\ttype (te_pa_ca_\w+) = ", rest))

    def test_each_section_shows_only_while_a_container_actor_exists(self):
        # the window's lists, each only while the country has one of its type, each drawing its own type's rows
        # (the polish brief of 2026-12-12: Regional Blocs, then Criminal Networks, after Organizations)
        for name, count, kind in (("te_pa_ca_actor_list", "te_pa_ov_rb_n", 2),
                                  ("te_pa_ca_crim_actor_list", "te_pa_ov_crim_n", 3)):
            body = gui_type(name)
            self.assertIn(f"visible = \"[GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue('{count}'), "
                          f"'(CFixedPoint)0' )]\"", body)
            self.assertIn(f"ScriptContainer.GetVariableValue('te_pa_r_ca_type'), '(CFixedPoint){kind}' )", body)
        # the polish brief of 2026-12-12: Regional Blocs and Criminal Networks, each only while the country has one of
        # its type, each list drawing the rows of its own type alone, in both views, under its own fold
        for name, count, kind, fold in (("te_pa_ca_roster_panel", "te_pa_ov_rb_n", 2, "te_pa_ca_roster_closed"),
                                        ("te_pa_ca_crim_roster_panel", "te_pa_ov_crim_n", 3,
                                         "te_pa_ca_crim_roster_closed")):
            with self.subTest(section=name):
                roster = gui_type(name)
                self.assertIn(f"visible = \"[GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue('{count}'), "
                              "'(CFixedPoint)0' )]\"", roster)
                self.assertEqual(roster.count("datamodel = \"[Country.MakeScope.GetList('te_pa_ca_rows')]\""), 2)
                is_kind = (f"visible = \"[EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_ca_type'), "
                           f"'(CFixedPoint){kind}' )]\"")
                self.assertEqual(roster.count(is_kind), 2)
                self.assertIn("te_pa_ca_row = {", roster)
                self.assertIn("te_pa_ca_row_expanded = {", roster)
                self.assertEqual(roster.count(f"Not( GetVariableSystem.Exists('{fold}') )"), 3)
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_pa_ca_rows')]\"",
                      gui_type("te_pa_ca_actor_list"))
        # every list a container type draws from is the container rows', the ledger's or a bloc row's states
        lists = set(re.findall(r"GetList\('(\w+)'\)", self.ca_bare))
        self.assertEqual(lists, {"te_pa_ca_rows", "te_pa_ledger_view", "te_pa_r_rb_states", "te_pa_r_rb_swings",
                                 "te_pa_r_crim_states"})

    def test_the_tab_mounts_it_after_the_movement_actors(self):
        body = gui_type("te_pa_tab_body")
        # column 2, the actors (the owner's brief of 2026-12-12): the firms, the movement actors, the container actors
        self.assertLess(body.index("te_pa_roster_panel = {}"), body.index("te_pa_ma_roster_panel = {}"))
        self.assertLess(body.index("te_pa_ma_roster_panel = {}"), body.index("te_pa_ca_roster_panel = {}"))
        self.assertLess(body.index("te_pa_ca_roster_panel = {}"), body.index("te_pa_ca_crim_roster_panel = {}"))
        wide = gui_type("te_pa_wide_sections")
        column = _block_from(wide, wide.index("{", wide.index('blockoverride "column_2"')))
        self.assertTrue(re.search(r"te_pa_ma_roster_panel = \{\}\s*te_pa_ca_roster_panel = \{\}\s*"
                                  r"te_pa_ca_crim_roster_panel = \{\}\s*$", column.rstrip("}")))

    def test_the_ledger_draws_a_container_s_line_by_its_kind(self):
        panel = gui_type("te_pa_ledger_panel")
        movement = f"GreaterThan_CFixedPoint( {IS_MA}, '(CFixedPoint)0' )"
        container = f"LessThan_CFixedPoint( {IS_MA}, '(CFixedPoint)0' )"
        self.assertLess(panel.index(movement), panel.index("te_pa_ma_ledger_row = {}"))
        self.assertLess(panel.index("te_pa_ma_ledger_row = {}"), panel.index(container))
        self.assertLess(panel.index(container), panel.index("te_pa_ca_ledger_row = {}"))
        self.assertEqual(panel.count("te_pa_ca_ledger_row = {}"), 1)
        recent = gui_type("te_pa_ca_page_recent")
        self.assertIn(container, recent)
        # the kind's test wraps the name's, so the container's custom loc names no firm's or movement's line
        outer = recent.index(container)
        self.assertLess(outer, recent.index(f"GetVariableSystem.HasValue( 'te_pa_actor_focus', {FOCUS_LINE} )"))
        # a line written before the key existed is shut out before the key is read
        self.assertLess(recent.index("ScriptContainer.HasVariable('te_pa_l_ca_key')"),
                        recent.index(f"GetVariableSystem.HasValue( 'te_pa_actor_focus', {FOCUS_LINE} )"))
        self.assertLess(outer, recent.index("te_pa_ca_ledger_row = {}"))

    def test_the_window_mounts_its_list_and_page(self):
        popup = gui_type("te_pa_actor_popup_body")
        # the polish brief of 2026-12-12: Firms, then Organizations, then Regional Blocs and Criminal Networks
        self.assertLess(popup.index('text = "te_pa_roster_header"'), popup.index("te_pa_ma_actor_list = {}"))
        self.assertLess(popup.index("te_pa_ma_actor_list = {}"), popup.index("te_pa_ca_actor_list = {}"))
        self.assertLess(popup.index("te_pa_ca_actor_list = {}"), popup.index("te_pa_ca_crim_actor_list = {}"))
        pages = popup[popup.index("datamodel = \"[Country.MakeScope.GetList('te_pa_ca_rows')]\""):]
        mount = _block_from(pages, pages.index("{", pages.index("item = {")))
        self.assertIn(f'visible = "[GetVariableSystem.HasValue( \'te_pa_actor_focus\', {FOCUS} )]"', mount)
        self.assertIn("te_pa_ca_page = {}", mount)
        # our own country's alone: the foreign view (another country's firm) never shows one
        head = popup[:popup.index("datamodel = \"[Country.MakeScope.GetList('te_pa_ca_rows')]\"")]
        self.assertTrue(head.rstrip().endswith("visible = \"[Not( GetVariableSystem.Exists('te_pa_actor_foreign') )]\""))
        # the pick note names the container actors while one exists, the movements' note while a movement does
        self.assertIn("'te_pa_ca_aw_pick'", popup)

    def test_no_container_type_reads_a_company_a_movement_an_owner_or_an_identity(self):
        # a Regional Bloc's buttons (slice c2) are rooted on the player, as every scripted GUI of the mod's is, under
        # the own-country guard: the call is the one read of the player allowed
        call = "GuiScope.SetRoot( GetPlayer.MakeScope ).AddScope( 'te_pa_row', ScriptContainer.MakeScope ).End"
        for name in sorted(TYPES):
            with self.subTest(type=name):
                self.assertIsNone(FORBIDDEN.search(gui_type(name).replace(call, "")))
        keys = sorted(k for k in self.loc if k.startswith("te_pa_ca_")
                      or any(k.startswith(f"te_pa_fig_r_{f}") for f in FIGS))
        self.assertGreater(len(keys), 50)
        # a bloc's page names the culture and faith its people share, read from its stored fields alone (owner,
        # 2026-12-11; test_rb_politics.TextTest and HeritageTest pin those four keys and the fields they read)
        from test_rb_politics import HERITAGE_KEYS
        for key in keys:
            if key in HERITAGE_KEYS:
                continue
            with self.subTest(key=key):
                self.assertIsNone(FORBIDDEN.search(self.loc[key]), self.loc[key])
        custom = CUSTOM_LOC.read_text(encoding="utf-8-sig")
        values = WINDOW_VALUES.read_text(encoding="utf-8-sig")
        for text, name in ((custom, "te_pa_ca_name"), (custom, "te_pa_ca_posture_does"),
                           (values, "te_pa_page_ca_funds_read"), (values, "te_pa_page_ca_recent_n")):
            with self.subTest(block=name):
                self.assertIsNone(FORBIDDEN.search(_no_comments(txt_block(text, name))))
        # its country is its actor's parent, and only a container actor's own lines are compared with it
        recent = _no_comments(txt_block(values, "te_pa_page_ca_recent_n"))
        self.assertIn("parent", recent)
        self.assertIn("var:te_pa_l_akind ?= 3", recent)
        self.assertLess(recent.index("var:te_pa_l_akind ?= 3"), recent.index("root.var:te_pa_r_firm"))

    def test_it_reads_only_the_fields_its_row_copy_writes(self):
        """Every row field the container's types, text, custom loc and values read is one te_pa_ca_row_copy writes,
        itself or through the grants card's row copy it runs (te_pa_gen_pv_row_copy, as a firm's and a movement actor's
        rows do; or te_pa_r_firm, te_pa_row_make's). Favor's resting level is the row's (te_pa_r_fv_rest, raised by
        Entrenchment), not the chassis's constant. No type holds a grant on main (no PV_GRANTS row of kind "ca"), so the
        page reads no grant's field and draws no grid."""
        effects = (ROOT / "common" / "scripted_effects" / "te_pa_ca_effects.txt").read_text(encoding="utf-8-sig")
        copy = _no_comments(txt_block(effects, "te_pa_ca_row_copy"))
        self.assertIn("te_pa_gen_pv_row_copy = yes", copy)
        gen = (ROOT / "common" / "scripted_effects" / "te_pa_gen_effects.txt").read_text(encoding="utf-8-sig")
        pv_copy = _no_comments(txt_block(gen, "te_pa_gen_pv_row_copy"))
        written = set(re.findall(r"\bTO = (te_pa_r_\w+)", copy)) | set(re.findall(r"name = (te_pa_r_\w+)", copy))
        written |= set(re.findall(r"set_variable = \{ name = (te_pa_r_\w+)", pv_copy))
        # the policy-stance table's Policies line (te_pa_gen_ps_row_copy, called beside the grants card's copy)
        self.assertIn("te_pa_gen_ps_row_copy = yes", copy)
        ps_copy = _no_comments(txt_block(gen, "te_pa_gen_ps_row_copy"))
        written |= set(re.findall(r"set_variable = \{ name = (te_pa_r_\w+)", ps_copy))
        # Phase 2's Regional Blocs: their branch of the row copy (te_rb_ca_row_copy, te_rb_effects.txt)
        self.assertIn("te_rb_ca_row_copy = yes", copy)
        rb = (ROOT / "common" / "scripted_effects" / "te_rb_effects.txt").read_text(encoding="utf-8-sig")
        rb_copy = _no_comments(txt_block(rb, "te_rb_ca_row_copy"))
        written |= set(re.findall(r"\bTO = (te_pa_r_\w+)", rb_copy)) | set(re.findall(r"name = (te_pa_r_\w+)", rb_copy))
        # Phase 3's Criminal Networks: their branch (te_crim_ca_row_copy, te_crim_effects.txt)
        self.assertIn("te_crim_ca_row_copy = yes", copy)
        crim = (ROOT / "common" / "scripted_effects" / "te_crim_effects.txt").read_text(encoding="utf-8-sig")
        crim_copy = _no_comments(txt_block(crim, "te_crim_ca_row_copy"))
        written |= set(re.findall(r"\bTO = (te_pa_r_\w+)", crim_copy)) | set(re.findall(r"name = (te_pa_r_\w+)", crim_copy))
        self.assertIn("te_pa_r_fv_rest", written)
        written.add("te_pa_r_firm")
        self.assertGreater(len(written), 25)
        custom = CUSTOM_LOC.read_text(encoding="utf-8-sig")
        values = WINDOW_VALUES.read_text(encoding="utf-8-sig")
        own = [k for k in self.loc if k.startswith("te_pa_ca_") or k.startswith("te_pa_fig_r_funds")
               or any(k.startswith(f"te_pa_fig_r_{f}") for f in FIGS)]
        texts = [self.ca_bare] + [self.loc[k] for k in own] + [
            _no_comments(txt_block(custom, "te_pa_ca_name")), _no_comments(txt_block(custom, "te_pa_ca_posture_does")),
            _no_comments(txt_block(values, "te_pa_page_ca_funds_read")),
            _no_comments(txt_block(values, "te_pa_page_ca_recent_n"))]
        read = {f for text in texts for f in re.findall(r"\b(te_pa_r_\w+)", text)}
        self.assertGreater(len(read), 15)
        self.assertEqual(read - written, set())
        # but Entitlement, on a bloc's and a network's cards
        self.assertEqual({f for f in read if f.startswith("te_pa_r_pv_")}, {"te_pa_r_pv_ent"})
        self.assertIn("te_pa_r_fv_rest", read)
        # no grants card, the firm's or the movement's, and no grant tile (the open button's clearing of the picker's
        # flag, te_pa_pv_pick, as the firm's and the movement's do, draws nothing), but a Regional Bloc's card and its
        # kind's grid (slice c3a), and a Criminal Network's (step 4a)
        drawn = set(re.findall(r"\b(te_pa_\w+) = \{", self.ca_bare))
        self.assertEqual({d for d in drawn if "grant" in d or d.startswith("te_pa_pv_")},
                         {"te_pa_ca_page_rb_grants", "te_pa_pv_grid_bloc", "te_pa_ca_page_crim_grants",
                          "te_pa_pv_grid_crim"})
        self.assertIn("ScriptContainer.GetVariableValue('te_pa_r_fv_rest')", gui_type("te_pa_ca_page_currencies"))
        self.assertNotIn("te_pa_favor_rest", gui_type("te_pa_ca_page_currencies"))

    def test_the_focus_key_is_one_form(self):
        window = _no_comments(_read(str(ROOT / "gui" / "te_pa_window.gui")))
        at = window.index("datamodel = \"[Country.MakeScope.GetList('te_pa_ca_rows')]\"")
        mount = _block_from(window, window.index("item = {", at))
        for where, text in (("te_pa_ca.gui", self.ca_bare), ("the window's mount", mount)):
            for m in re.finditer(r"'te_pa_actor_focus'", text):
                with self.subTest(where=where, at=m.start()):
                    self.assertTrue(text.startswith(f"'te_pa_actor_focus', {FOCUS} )", m.start())
                                    or text.startswith(f"'te_pa_actor_focus', {FOCUS_LINE} )", m.start()),
                                    text[m.start():m.start() + 120])
        self.assertEqual(self.ca_bare.count(f"GetVariableSystem.Set( 'te_pa_actor_focus', {FOCUS} )"), 2)
        self.assertEqual(self.ca_bare.count(f"GetVariableSystem.HasValue( 'te_pa_actor_focus', {FOCUS} )"), 1)
        self.assertEqual(self.ca_bare.count(f"GetVariableSystem.HasValue( 'te_pa_actor_focus', {FOCUS_LINE} )"), 1)
        # a firm's and a movement's key are their vanilla names: no other kind's key carries the prefix, but the grant
        # picker's mounts of a bloc's popup (slice c3a) and a Criminal Network's (step 4a), which read it in the one form
        rest = _no_comments(pa_gui()).replace(self.ca_bare, "").replace(mount, "")
        popup = f"visible = \"[GetVariableSystem.HasValue( 'te_pa_actor_focus', {FOCUS} )]\""
        self.assertEqual(rest.count(popup), 2)
        self.assertNotIn("'te_pa_ca:'", rest.replace(popup, ""))

    def test_the_page_is_read_only(self):
        """Read-only but for a Regional Bloc's posture (te_pa_ca_page_rb_posture, under the header since the polish
        brief of 2026-12-12) and actions (slice c2, te_pa_ca_page_rb_actions) and its
        directive (step 3, te_pa_ca_page_rb_directive), each a scripted GUI of te_rb_sguis.txt, and a Criminal
        Network's (step 3a, te_pa_ca_page_crim_actions), each of te_crim_sguis.txt; each with the row as its one saved
        scope, under the own-country guard."""
        actions = gui_type("te_pa_ca_page_rb_posture") + gui_type("te_pa_ca_page_rb_actions")
        directive = gui_type("te_pa_ca_page_rb_directive")
        crim = gui_type("te_pa_ca_page_crim_actions")
        # a bloc's States table's rows open the state, as the Demographics States table's do: no scripted GUI
        state_row = gui_type("te_pa_ca_rb_state_row")
        self.assertEqual(re.findall(r'onclick = "\[(.*?)\]"', state_row),
                         ["InformationPanelBar.OpenStatePanel( State.AccessSelf )"])
        self.assertNotIn("GetScriptedGui", state_row)
        rest = (self.ca_bare.replace(gui_type("te_pa_ca_page_rb_posture"), "")
                .replace(gui_type("te_pa_ca_page_rb_actions"), "").replace(directive, "").replace(crim, "")
                .replace(state_row, ""))
        clicks = re.findall(r'onclick = "\[(.*?)\]"', rest)
        self.assertTrue(clicks)
        for click in clicks:
            with self.subTest(click=click):
                self.assertRegex(click, r"^GetVariableSystem\.(Set|Clear|Toggle)\(")
        for needle in ("GetScriptedGui", "Execute", "PostCommand", "OpenPanel", "InformationPanelBar"):
            self.assertNotIn(needle, rest)
        self.assertIn("using = te_own_country_only", actions)
        self.assertIn("using = te_own_country_only", directive)
        sguis = re.findall(r"GetScriptedGui\('(\w+)'\)", actions)
        # three actions, and three postures twice: the button and its stand-in while in force (te_pa_current_mark)
        self.assertEqual(len(sguis), 9)
        sguis += re.findall(r"GetScriptedGui\('(\w+)'\)", directive)
        self.assertEqual(len(sguis), 14)
        self.assertIn("using = te_own_country_only", crim)
        # seven actions, and the three stances a second time: each stance button has its stand-in (te_pa_current_mark)
        self.assertEqual(len(re.findall(r"GetScriptedGui\('te_crim_\w+_sgui'\)", crim)), 10)
        own = (ROOT / "common" / "scripted_guis" / "te_rb_sguis.txt").read_text(encoding="utf-8-sig")
        for name in sguis:
            with self.subTest(sgui=name):
                self.assertTrue(name.startswith("te_rb_"))
                self.assertIn(f"\n{name} = {{", own)
        # the arrow to the window, the player's, under the own-country guard
        row = gui_type("te_pa_ca_row")
        arrow = row[row.rindex("widget = {"):]
        self.assertIn("using = te_own_country_only", arrow)
        self.assertIn("te_pa_ca_open_button = {}", arrow)

    def test_the_name_is_its_type_s(self):
        custom = _no_comments(txt_block(CUSTOM_LOC.read_text(encoding="utf-8-sig"), "te_pa_ca_name"))
        self.assertIn("type = container", custom)
        for field in ("te_pa_r_ca_type", "te_pa_l_ca_type", "te_pa_ca_type"):
            self.assertIn(f"var:{field} ?= 1", custom)
        text_all = CUSTOM_LOC.read_text(encoding="utf-8-sig")
        keys = re.findall(r"localization_key = (\w+)", custom)
        # a Regional Bloc's name is made of its parts (te_rb_name_all), each a custom loc on the same container
        for part in ("te_rb_nm_desc", "te_rb_nm_unit", "te_rb_nm_body"):
            block = _no_comments(txt_block(text_all, part))
            self.assertIn("type = container", block)
            keys += re.findall(r"localization_key = (\w+)", block)
        for key in keys:
            with self.subTest(key=key):
                self.assertIn(key, self.loc)
                # it is picked through ScriptContainer.GetCustom on a datamodel item, which sees only that item's
                # context (gui_modding_guide.md, "Text a Custom Localization Picks Reads a Data Context Only When Called
                # Directly on It"): plain text, a Regional Bloc's anchor, faith or people or a Criminal Network's seat
                # read from the ScriptContainer alone, or one of the name's parts picked on the ScriptContainer itself
                for ref in re.findall(r"\[([^\]]*)\]", self.loc[key]):
                    self.assertRegex(ref, r"^(ScriptContainer\.MakeScope\.Var\('te_(pa_r_rb|pa_l_rb|rb)_anchor'\)"
                                          r"\.GetState\.GetName"
                                          r"|ScriptContainer\.MakeScope\.Var\('te_(pa_r_seat|pa_l_ca_key|pa_seat)'\)"
                                          r"\.GetState\.GetName"
                                          r"|ScriptContainer\.MakeScope\.Var\('te_(pa_r_rb|pa_l_rb|rb)_nm_s'\)"
                                          r"\.Get(Religion|Culture)\.GetNameNoFormatting"
                                          r"|ScriptContainer\.GetCustom\('te_(rb_nm_(desc|unit|body)|crim_kind_name)'\))$")
        for name in ("te_pa_ca_row", "te_pa_ca_switch_row", "te_pa_ca_page_header"):
            with self.subTest(type=name):
                self.assertIn("ScriptContainer.GetCustom('te_pa_ca_name')", gui_type(name))
        self.assertIn("ScriptContainer.GetCustom('te_pa_ca_name')", self.loc["te_pa_ca_ledger_row_named"])
        self.assertNotIn("te_pa_ca_name", self.loc["te_pa_ca_ledger_row_unknown"])


class RosterCapTest(unittest.TestCase):
    """The owner, 2026-12-13: every actor section on the tab shows five rows at most, the rest under Show All (N).
    The blocs' and the networks' sections draw every row with no Show All, so this holds only while a country can
    hold no more than five of either."""

    def test_a_country_holds_five_blocs_at_most(self):
        effects = (ROOT / "common/scripted_effects/te_rb_effects.txt").read_text(encoding="utf-8-sig")
        self.assertIn("te_rb_b5", effects)
        script = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "common").rglob("*.txt"))
        self.assertNotIn("te_rb_b6", script)
        self.assertIn("te_rb_b1 to te_rb_b5", (ROOT / "gui/te_pa_ca.gui").read_text(encoding="utf-8-sig"))
        for name in ("te_pa_ca_roster_panel", "te_pa_ca_crim_roster_panel"):
            self.assertNotIn("all_open", gui_type(name))


class ContainerWidthTest(_Budget, unittest.TestCase):
    """Each fixed cell fits its longest text (style guide rule 3), with the tab's budget: 8.5 units a character at 17,
    10 at 20, and a tenth's margin."""

    def test_the_row(self):
        # the polish brief of 2026-12-12: name 150, 4, standing 84, 4, figures 100, 4, aim 106, 4, arrow 24; no
        # unlabeled bars
        row = gui_type("te_pa_ca_row")
        self.assertEqual(150 + 4 + 84 + 4 + 100 + 4 + 106 + 4 + 24, 480)
        for at in ("position = { 0 0 }", "position = { 154 0 }", "position = { 242 0 }", "position = { 346 0 }",
                   "position = { 456 0 }"):
            self.assertIn(at, row)
        self.assertIn("maximumsize = { 150 44 }", row)
        self.assertNotIn("te_pa_row_bar", row)
        self.assertIn("te_pa_row_stand_cell = {", row)
        # the final polish of 2026-12-13: "Leverage: N" and a short aim ("Autonomy") above the law, so neither clips
        for key in ("te_pa_ca_rx_lev", "te_pa_ca_rx_weight", "te_pa_ca_rx_stage", "te_pa_ca_rx_heat"):
            self.assertIn(f'text = "{key}"', row)
        self.assertIn("GetCustom('te_rb_aim_short')", row)
        self.assertNotIn('text = "te_pa_ca_rb_lev"', row)
        self.assertNotIn("te_pa_row_bar", gui_type("te_pa_ca_row_expanded"))
        for key in ("te_pa_ca_name_1", "te_pa_ca_name_unknown"):
            self.fits(key, 150, "row")
        # "Leverage: 99" and "Fiscal Share" shrink toward the cells' fontsize_min of 13 before they elide
        from test_private_actors_tab import MARGIN, UNITS
        for key, width in [("te_pa_ca_rx_lev", 100)] + [(f"te_pa_ca_rb_aim_short_{n}", 106) for n in range(5)]:
            need = len(self.shown(key)) * UNITS["row"] * 13 / 17 * MARGIN
            self.assertLessEqual(need, width, self.shown(key))

    def test_the_list_and_the_heading(self):
        lst = gui_type("te_pa_ca_actor_list")
        self.assertIn("max_width = 166", lst)
        self.assertIn("max_width = 38", lst)
        self.fits("te_pa_ca_roster_header", 166, "heading")
        self.fits("te_pa_ca_roster_count", 38, "row")
        switch = gui_type("te_pa_ca_switch_row")
        self.assertIn("minimumsize = { 212 44 }", switch)
        self.assertIn("maximumsize = { 204 -1 }", switch)
        self.assertEqual(4 + 204 + 4, 212)

    def test_the_page_s_cells(self):
        # a meter's text 168 (te_pa_page_meter), Funds at the window's widest figure
        self.fits("te_pa_ca_page_funds", 168, "row", "9,999,999")
        for key in ("te_pa_ca_page_conn", "te_pa_ca_page_stand", "te_pa_ca_page_fv"):
            self.fits(key, 168, "row", "100")
        # a key-value's label 136 and its value 100 (te_pa_page_kv); a pound figure at its widest, under 1,000 whole
        # and |K above
        for key in ("te_pa_ca_l_income", "te_pa_ca_l_upkeep"):
            self.fits(key, 136, "row")
        for f in FIGS:
            self.fits(f"te_pa_ca_v_{f}", 100, "row", "999.9K")
        self.fits("te_pa_ca_page_posture", 480, "row")
        self.fits("te_pa_ca_page_griev", 480, "row", "99.9")


if __name__ == "__main__":
    unittest.main()
