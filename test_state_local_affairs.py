"""The state view's Local Affairs tab and the Overview's links (owner's brief, 2026-12-13).

- A sixth tab, Local Affairs, after Information (te_tab_buttons_six in states_panel.gui), holding the tall full-width
  cards the Overview used to end with: Private Actors, Grand Monuments (the monument, its construction site and Also
  Standing Here), Trophies on Display and Tourism, in that order.
- Each is a section under one kind of header, vanilla's collapsible section_header_button (te_la_header), with a
  one-line summary at its right, folded until opened: its flag is named for its default (te_la_*_open).
- The Private Actors card puts its actions first: Ask a Firm, then the organizations' locals folded under a header of
  their own, then the holdings. A laboratory's country-wide note is on its figures' hover, not a line under each lab.
- The Overview's tiles link out: Regional Bloc names its bloc and opens its page, Power Grid opens its tab, and the
  tiles with a Map Room map carry Local Climate's map button. Local Climate drops its None rows to its hover.
"""

from __future__ import annotations

import functools
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATES = ROOT / "gui" / "states_panel.gui"
WIDGETS = ROOT / "gui" / "te_state_panel_widgets.gui"
CUSTOM_LOC = ROOT / "common" / "customizable_localization" / "te_pa_custom_loc.txt"
JMAP_PICKS = ROOT / "common" / "scripted_guis" / "te_journal_map_picks_generated.txt"
LOC_DIR = ROOT / "localization" / "english"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def no_comments(text):
    return re.sub(r"(?m)#.*$", "", text)


def squash(text):
    return " ".join(text.split())


def block_at(text, brace):
    depth = 0
    for i in range(brace, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[brace + 1:i]
    raise AssertionError("unbalanced")


def gui_type(text, name):
    m = re.search(rf"(?m)^\ttype {re.escape(name)} = \w+ \{{", text)
    assert m, f"no type {name}"
    return block_at(text, m.end() - 1)


def instances(text, name):
    return [block_at(text, m.end() - 1) for m in re.finditer(rf"\b{re.escape(name)} = \{{", text)]


@functools.lru_cache(maxsize=None)
def loc():
    out = {}
    for path in LOC_DIR.glob("*.yml"):
        for m in re.finditer(r'^ ([\w.]+):\d* "(.*)"\s*$', read(path), re.M):
            out[m.group(1)] = m.group(2)
    return out


STATES_TEXT = no_comments(read(STATES))
WIDGETS_TEXT = no_comments(read(WIDGETS))
AFFAIRS = gui_type(WIDGETS_TEXT, "te_state_local_affairs_content")
SECTIONS = instances(AFFAIRS, "te_la_section")
# section -> (its fold's flag, its header's name key, its summary key, the cards it holds)
DESIGN = [
    ("te_la_pa_open", "te_state_pa_card_title", "te_la_pa_summary", ["te_state_pa_card"]),
    ("te_la_gm_open", "te_la_gm_header", "te_la_gm_summary", ["te_state_gm_card", "te_state_gm_site_card"]),
    ("te_la_tr_open", "gm_state_tr_header", "te_la_tr_summary", ["te_state_gm_trophy_card"]),
    ("te_la_tour_open", "te_la_tour_header", "te_la_tour_summary", ["te_state_tourism_card"]),
]


class TabTest(unittest.TestCase):
    def test_a_sixth_tab_after_information(self):
        top = squash(STATES_TEXT[STATES_TEXT.index('blockoverride "fixed_top"'):])
        self.assertTrue(top.startswith('blockoverride "fixed_top" { te_tab_buttons_six = {'), top[:80])
        self.assertLess(top.index('blockoverride "fifth_button" { text = "INFORMATION" }'),
                        top.index('blockoverride "sixth_button" { text = "te_state_tab_local_affairs" }'))
        self.assertIn("onclick = \"[InformationPanel.SelectTab('te_local_affairs')]\"", top)
        self.assertIn("visible = \"[InformationPanel.IsTabSelected('te_local_affairs')]\"", top)
        self.assertIn("visible = \"[Not( InformationPanel.IsTabSelected('te_local_affairs') )]\"", top)
        self.assertEqual(loc()["te_state_tab_local_affairs"], "Local Affairs")
        self.assertIn("te_state_tab_local_affairs_tt", loc())

    def test_its_content_is_mounted_on_its_tab(self):
        panel = squash(STATES_TEXT)
        self.assertIn("te_state_local_affairs_content = { visible = \"[InformationPanel.IsTabSelected("
                      "'te_local_affairs')]\" using = default_content_fade }", panel)
        self.assertEqual(panel.count("te_state_local_affairs_content = {"), 1)


class SectionsTest(unittest.TestCase):
    def test_four_sections_in_order_each_folded_until_opened(self):
        self.assertEqual(len(SECTIONS), len(DESIGN))
        for section, (flag, name, summary, cards) in zip(SECTIONS, DESIGN):
            flat = squash(section)
            with self.subTest(section=name):
                header = squash(instances(section, "te_la_header")[0])
                self.assertIn(f'blockoverride "left_text" {{ text = "{name}" }}', header)
                self.assertIn(f'section_header_right_text = {{ text = "{summary}" }}', header)
                self.assertIn(f"onclick = \"[GetVariableSystem.Toggle('{flag}')]\"", header)
                self.assertIn(f"blockoverride \"onclick_showmore\" {{ visible = \"[Not( GetVariableSystem.Exists("
                              f"'{flag}') )]\" }}", header)
                self.assertIn(f"blockoverride \"onclick_showless\" {{ visible = \"[GetVariableSystem.Exists("
                              f"'{flag}')]\" }}", header)
                # the body shows only once opened: unset is folded
                self.assertIn(f"blockoverride \"section_open\" {{ visible = \"[GetVariableSystem.Exists('{flag}')]\" }}",
                              flat)
                body = squash(block_at(section, section.index('blockoverride "section_body" {') +
                                       len('blockoverride "section_body" ')))
                self.assertEqual(body, " ".join(f"{card} = {{}}" for card in cards))
                for key in (name, summary):
                    self.assertIn(key, loc(), key)
        self.assertTrue(all(f.endswith("_open") for f, *_ in DESIGN), "gui_style_guide.md rule 7")

    def test_the_header_is_one_kind_at_the_cards_width(self):
        header = squash(gui_type(WIDGETS_TEXT, "te_la_header"))
        self.assertTrue(header.startswith('blockoverride "layout" { parentanchor = hcenter size = { 530 38 } }'))
        self.assertIn("type te_la_header = section_header_button {", WIDGETS_TEXT)
        self.assertEqual(AFFAIRS.count("te_la_header = {"), len(DESIGN))

    def test_each_section_shows_while_its_cards_would(self):
        pa_section = re.search(r'visible = "([^"]+)"', SECTIONS[0]).group(1)
        pa_card = re.search(r'visible = "([^"]+)"', gui_type(WIDGETS_TEXT, "te_state_pa_card")).group(1)
        self.assertEqual(pa_section, pa_card)
        gm = re.search(r'visible = "([^"]+)"', SECTIONS[1]).group(1)
        self.assertIn("ScriptValue('gm_status_code')", gm)
        self.assertIn("ScriptValue('gm_state_disp_site')", gm)
        self.assertIn("ScriptValue('gm_state_tr_disp_here')", re.search(r'visible = "([^"]+)"', SECTIONS[2]).group(1))
        tourism_own = SECTIONS[3][:SECTIONS[3].index("blockoverride")]
        self.assertNotIn("visible", tourism_own, "tourism shows in every state")

    def test_the_overview_holds_none_of_the_cards(self):
        overview = gui_type(STATES_TEXT, "state_panel_overview_content")
        for card in ("te_state_pa_card", "te_state_gm_card", "te_state_gm_site_card", "te_state_gm_trophy_card",
                     "te_state_tourism_card"):
            self.assertNotIn(card, overview, card)

    def test_the_summaries_read_their_figures(self):
        self.assertIn("'te_la_pa_sum_firms'", loc()["te_la_pa_summary"])
        self.assertIn("'te_la_pa_sum_locals'", loc()["te_la_pa_summary"])
        self.assertIn("'te_la_pa_sum_none'", loc()["te_la_pa_summary"])
        self.assertIn("ScriptValue('te_la_gm_count')", loc()["te_la_gm_sum_mon"])
        self.assertIn("ScriptValue('gm_state_grandeur')", loc()["te_la_gm_sum_mon"])
        self.assertIn("ScriptValue('gm_state_tr_disp_here_grandeur')", loc()["te_la_tr_summary"])
        self.assertIn("ScriptValue('total_tourism_output_bonus_percent')", loc()["te_la_tour_summary"])
        self.assertIn("ScriptValue('total_tourism_throughput_bonus_percent')", loc()["te_la_tour_summary"])
        for key in ("te_la_pa_summary", "te_la_gm_summary"):
            for picked in re.findall(r"'(te_la_(?:pa|gm)_sum_\w+|te_la_sum_sep|te_pa_empty)'", loc()[key]):
                self.assertIn(picked, loc(), (key, picked))


class PrivateActorsCardTest(unittest.TestCase):
    CARD = squash(gui_type(WIDGETS_TEXT, "te_state_pa_card"))

    def test_actions_first(self):
        order = [self.CARD.index(n) for n in ("te_state_pa_inv = {}", "te_state_pa_lc_section = {}",
                                               "te_state_pa_line = {")]
        self.assertEqual(order, sorted(order))
        self.assertNotIn('text = "te_state_pa_card_title"', self.CARD, "the section's header names the card")

    def test_the_locals_are_folded_with_their_count(self):
        section = squash(gui_type(WIDGETS_TEXT, "te_state_pa_lc_section"))
        self.assertIn("onclick = \"[GetVariableSystem.Toggle('te_la_pa_lc_open')]\"", section)
        self.assertIn("flowcontainer = { visible = \"[GetVariableSystem.Exists('te_la_pa_lc_open')]\" direction = "
                      "vertical ignoreinvisible = yes te_state_pa_lc = {} }", section)
        lc = re.search(r'visible = "([^"]+)"', gui_type(WIDGETS_TEXT, "te_state_pa_lc")).group(1)
        self.assertEqual(re.search(r'visible = "([^"]+)"', section).group(1), lc)
        self.assertIn("ScriptValue('te_la_lc_rq_n')", loc()["te_state_pa_lc_count"])
        self.assertEqual(loc()["te_state_pa_lc_head"], "Ask an Organization to Open a Local")

    def test_the_lab_note_is_on_hover(self):
        line = gui_type(WIDGETS_TEXT, "te_state_pa_line")
        self.assertNotIn('"te_pa_k_lab_note"', line)
        self.assertNotIn("te_pa_k_lab_note", loc())
        self.assertEqual(line.count("'te_pa_k_v1_lab_tt', 'te_pa_k_v1_tt'"), 1)
        self.assertEqual(line.count("'te_pa_k_v2_lab_tt', 'te_pa_k_v2_tt'"), 1)


class TileLinksTest(unittest.TestCase):
    TILES = gui_type(WIDGETS_TEXT, "te_state_tiles")

    def tile(self, tooltip):
        found = [t for t in instances(self.TILES, "te_state_tile") if f'tooltip = "{tooltip}"' in t]
        self.assertEqual(len(found), 1, tooltip)
        return squash(found[0])

    def test_map_buttons(self):
        picks = read(JMAP_PICKS)
        for tooltip, pick in (("TE_STATE_CROWDING_TT", "crowding"), ("TE_STATE_RB_TT", "regional_blocs"),
                              ("TE_STATE_GRID_TT", "power_grids"), ("TE_STATE_WEALTH_TT", "dynastic_wealth")):
            with self.subTest(tile=tooltip):
                tile = self.tile(tooltip)
                self.assertIn("te_state_tile_map_button = {", tile)
                self.assertIn(f"GetScriptedGui('te_jmap_pick_{pick}_sgui').Execute", tile)
                self.assertIn(f"te_jmap_pick_{pick}_sgui = {{", picks)
        self.assertIn("te_jmap_climate_map_button = {}", self.tile("TE_STATE_CLIMATE_TT"))
        button = squash(gui_type(WIDGETS_TEXT, "te_state_tile_map_button"))
        self.assertIn("parentanchor = top|right position = { -8 8 }", button)
        self.assertIn('visible = "[Not( GetMetaPlayer.IsObserver )]"', button)

    def test_the_power_grid_opens_its_tab(self):
        tile = self.tile("TE_STATE_GRID_TT")
        self.assertIn("onclick = \"[GetVariableSystem.Set('te_systems_window_tab', 'power_grids')]\" "
                      "onclick = \"[GetVariableSystem.Set('com_open_window', 'te_systems_window')]\"", tile)
        self.assertIn("ObjectsEqual( State.GetOwner, GetPlayer.Self )", tile)

    def test_the_regional_bloc_names_its_bloc_and_opens_its_page(self):
        tile = self.tile("TE_STATE_RB_TT")
        self.assertIn("Concatenate( 'te_pa_ca:', State.MakeScope.Var('te_rb_anchor_st').GetState.GetNameNoFormatting )",
                      tile)
        self.assertIn("onclick = \"[GetVariableSystem.Set( 'te_popup', 'pa_actor' )]\"", tile)
        body = gui_type(WIDGETS_TEXT, "te_state_rb_tile")
        self.assertIn('text = "TE_STATE_RB_NAME"', body)
        self.assertNotIn("TE_STATE_RB_IN_BLOC", body)
        self.assertEqual(loc()["TE_STATE_RB_NAME"], "#v [State.GetCustom('te_state_rb_name')]#!")
        custom = read(CUSTOM_LOC)
        m = re.search(r"(?m)^te_state_rb_name = \{", custom)
        self.assertTrue(m)
        keys = re.findall(r"localization_key = (\w+)", block_at(custom, m.end() - 1))
        self.assertEqual(keys, ["te_state_rb_nm_faith", "te_state_rb_nm_people", "te_state_rb_nm_trait",
                                "te_state_rb_nm_seat"])
        for key in keys:
            self.assertTrue(loc()[key].startswith("The "), key)
            self.assertNotIn("THIS", loc()[key], key)

    def test_the_header_buttons_clear_the_caption(self):
        goto = squash(gui_type(WIDGETS_TEXT, "te_state_tile_goto"))
        self.assertIn("parentanchor = top|right position = { -41 10 }", goto)


class LocalClimateTest(unittest.TestCase):
    def test_no_none_rows_and_the_hover_says_none(self):
        tile = gui_type(WIDGETS_TEXT, "te_state_climate_tile")
        self.assertNotIn("te_state_climate_comfort_none", tile)
        tt = loc()["TE_STATE_CLIMATE_TT"]
        for key in ("TE_STATE_CLIMATE_TT_COMFORT_NONE", "TE_STATE_CLIMATE_TT_WORKS_NONE",
                    "TE_STATE_CLIMATE_TT_FARM_NONE"):
            self.assertIn(f"'{key}', 'te_pa_empty'", tt)
            self.assertIn("$te_state_climate_comfort_none$", loc()[key])


if __name__ == "__main__":
    unittest.main()
