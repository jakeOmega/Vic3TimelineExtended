"""Where a click on one of the mod's top-bar alerts leads (gui/00_te_alert_clicks.gui, issues #2179 and #2186).

An alert type's `open_panel` reaches only the engine's panels, so the Private Actors alerts used to open the
companies panel. Vanilla draws each round alert inline in its `topfrontend` type (game/gui/topfrontend.gui): a button
whose click is PopupManager.OpenAlert, and inside it the picture, drawn through the four-line type `alert_icon`. The
mod redefines that type from a 00_ file (read before vanilla's, gotcha #30) with invisible buttons over the picture,
each shown only for the mod alerts it serves, matched by Alert.GetName against Localize of the alert's name key.

These tests hold the redefinition to vanilla's type plus one marked block (the fixture
test_fixtures/vanilla_gui/topfrontend.gui, held to the install where there is one), vanilla's item to the shape the
hook rests on (the picture inside the button that opens the panel), each button to the alerts it names (alert types
with a round icon, their name keys defined and plain text, so both sides of the comparison print the same string),
and each destination to the opener it copies: the roster's arrow for the Private Actors window, the state view's tab
links for the Timeline Extended window, and the Space Race frame's own buttons for its views. Every mod alert either has
a click here or opens a tab of the mod's own through `open_panel`. Seen in game on 2026-11-30 (QA harness run
20261130T223032Z): the comparison holds and the buttons take the click (docs/testing/private-actors-playtest.md, items
330 and 331; 332 to 334 open, and 335 to 341 for #2186's).
"""
import difflib
import json
import os
import re
import unittest
from pathlib import Path

from gui_test_helpers import _block_at, _read, _strip_comments, _type_body, pa_gui
from paradox_file_parser import ParadoxFileParser
from scripts.generators import gen_te_systems_window as window_gen

ROOT = Path(__file__).resolve().parent
OURS = ROOT / "gui" / "00_te_alert_clicks.gui"
VANILLA = ROOT / "test_fixtures" / "vanilla_gui" / "topfrontend.gui"
WINDOW = ROOT / "gui" / "te_systems_window.gui"
SR_WIDGETS = ROOT / "gui" / "journal_entry_widgets" / "space_race_widget.gui"
ALERT_TYPES = ROOT / "common" / "alert_types"
PA_ALERTS = ALERT_TYPES / "te_pa_alerts.txt"
NOTIFICATIONS = ROOT / "localization" / "english" / "te_notifications_l_english.yml"
I18N = ROOT / "i18n"

MOD_OPEN = "### MOD: Alert clicks"
MOD_CLOSE = "### END MOD ###"
OBSERVER_FIRST = "[And( Not( GetMetaPlayer.IsObserver ), "
NAME_TEST = re.compile(r"EqualTo_string\( Alert\.GetName, Localize\( 'alert_(\w+)_name' \) \)")

# Each button and the alerts it serves (issue #2179): the petitions open the firm's page in the Private Actors
# window; a move abroad, whose firm may be another country's, the Private Actors tab. Issue #2186: the Space Race's,
# the Colonial Empire's and the seabed's, each a tab of the Timeline Extended window, the Space Race's on a view.
CLICKS = {
    "te_alert_click_pa_firm": {"te_pa_move_pending", "te_pa_move_due"},
    # organizations A2b: an organization's petition, pending and due, to its page in the window (2026-12-11; the tab
    # before)
    "te_alert_click_pa_org": {"te_pa_org_pt_pending", "te_pa_org_pt_due"},
    # organizations B2: an attack on civilians' window (the author's page in the tab)
    "te_alert_click_pa_tab": {"te_pa_move_abroad", "te_pa_org_armed", "te_pa_org_underground", "te_pa_org_deed"},
    "te_alert_click_sr_modules": {"sr_module_queue_empty", "sr_module_stock_full"},
    "te_alert_click_sr_autonomy": {"sr_colony_demand_ahead", "sr_colony_break_ahead"},
    "te_alert_click_sr_fleets": {"sr_earth_fleet_inbound"},
    # S1 of the play-test notes of 2026-12-03: hulls or marines waiting for personnel (the Space Command section)
    "te_alert_click_sr_command": {"sr_pers_unfilled"},
    "te_alert_click_sr_tab": {"sr_rival_may_lead"},
    "te_alert_click_ce_tab": {"colonial_empire_falling"},
    "te_alert_click_seabed_tab": {"te_seabed_claims_unused"},
    "te_alert_click_nation_tab": {"te_lum_leaving"},
    "te_alert_click_world_events": {"te_we_bids_open"},
    "te_alert_click_ch_picker": {"ch_slot_empty"},
    "te_alert_click_ch_softpower": {"ch_soft_power_full", "ch_soft_power_falling", "ch_soft_power_in_debt"},
    "te_alert_click_organizations": {"te_io_vote_open"},
    "te_alert_click_invitation": {"te_io_invitation"},
    "te_alert_click_berlin_conference": {"te_bc_claims_unspent"},
}
FIRM = "GetPlayer.MakeScope.Var('te_pa_move_firm').GetCompany"
ORG = "GetPlayer.MakeScope.Var('te_pa_move_org').GetPoliticalMovement"

# The Timeline Extended window's tab each tab click opens, and the keys it sets first: the Space Race frame's views,
# each as that frame's own button sets it (space_race_widget.gui), and the section it opens if folded.
TAB_CLICKS = {
    "te_alert_click_pa_tab": ("private_actors", []),
    "te_alert_click_sr_modules": ("space_race", ["Set('sr_tab','colonies')", "Set('sr_colony_view','modules')",
                                                 "Clear('sr_panel_colonies_closed')", "Set('sr_full_colonies_open','yes')"]),
    "te_alert_click_sr_autonomy": ("space_race", ["Set('sr_tab','colonies')", "Set('sr_colony_view','autonomy')",
                                                  "Clear('sr_panel_colonies_closed')", "Set('sr_full_colonies_open','yes')"]),
    "te_alert_click_sr_fleets": ("space_race", ["Set('sr_tab','fleets')", "Clear('sr_panel_space_fleets_closed')"]),
    "te_alert_click_sr_command": ("space_race", ["Set('sr_tab','fleets')", "Clear('sr_panel_space_command_closed')"]),
    "te_alert_click_sr_tab": ("space_race", []),
    "te_alert_click_ce_tab": ("colonial_empire", []),
    "te_alert_click_seabed_tab": ("seabed", []),
    "te_alert_click_nation_tab": ("nation", []),
    "te_alert_click_ch_softpower": ("cultural_hegemony", ["Clear('ch_softpower_closed')"]),
}
# The mod's alerts that have no click here: each opens a tab of the mod's own on a vanilla panel through open_panel.
OWN_TAB_PANELS = {"military|te_nuclear", "military|te_covert", "budget|te_banking"}
# Alerts about something the mod added to the panel they open: the army panel shows the infantry minimum.
MOD_ADDITIONS = {"te_infantry_short_alert": "military_formation"}


def squeeze(value: str) -> str:
    return re.sub(r"\s", "", value)


def text(path) -> str:
    return _strip_comments(_read(path))


def parse_text(body: str) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + body + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (_op, value) in part.items():
                yield key, value


def alert_types() -> dict:
    """Every mod alert type: its key to its body's top-level fields."""
    out = {}
    for path in sorted(ALERT_TYPES.glob("*.txt")):
        for name, (_op, body) in parse_text(path.read_text(encoding="utf-8-sig")).items():
            out[name] = dict(items(body))
    return out


def loc() -> dict:
    out = {}
    for line in NOTIFICATIONS.read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r'\s*([\w.]+):\d*\s*"(.*)"\s*$', line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def own_lines(body: str, prop: str) -> list[str]:
    """A type's own `prop = "..."` values, outside its nested blocks."""
    out, depth = [], 0
    for line in body.splitlines():
        if depth == 0:
            m = re.match(rf'\s*{prop} = "(.*)"\s*$', line)
            if m:
                out.append(m.group(1))
        depth += line.count("{") - line.count("}")
    return out


def type_head(src: str, name: str) -> str:
    m = re.search(rf"\btype {name} = (\w+) \{{", src)
    assert m, f"no type {name}"
    return m.group(1)


def type_lines(src: str, name: str) -> list[str]:
    """A type's lines, its head and closing brace included, as written."""
    start = src.index(f"\ttype {name} = ")
    return _block_at(src, start).splitlines()


class FixtureTest(unittest.TestCase):
    """Vanilla's item, as the hook needs it: the picture drawn through alert_icon inside the button that opens the
    alert's panel."""

    @classmethod
    def setUpClass(cls):
        raw = _read(VANILLA)
        cls.vanilla = _strip_comments(raw)
        box = _block_at(raw, raw.index("overlappingitembox = {", raw.index("### ALERTS")))
        cls.button = _strip_comments(_block_at(box, box.index("button = {", box.index("### ALERT BUTTON"))))

    def test_the_fixture_is_the_installed_file(self):
        base = os.environ.get("VIC3_BASE_GAME")
        if base is None:
            try:
                import path_constants
                base = path_constants.base_game_path
            except Exception:
                base = None
        game = Path(base) / "game" / "gui" / "topfrontend.gui" if base else None
        if game is None or not game.is_file():
            self.skipTest("no Victoria 3 install")
        self.assertEqual(VANILLA.read_bytes(), game.read_bytes(),
                         "vanilla changed topfrontend.gui: check the alert item still draws its picture through "
                         "alert_icon inside the button, update gui/00_te_alert_clicks.gui's copy of alert_icon, and "
                         "replace the fixture")

    def test_the_alert_button_opens_the_alert_and_hides_it_on_a_right_click(self):
        own = _strip_comments(self.button[:self.button.index("icon = {")])
        self.assertIn('onclick = "[PopupManager.OpenAlert(Alert.AccessSelf)]"', own)
        self.assertIn('onrightclick = "[Alert.MarkAsHidden]"', own)
        self.assertIn("using = current_situation_button_sound", own)

    def test_the_picture_is_alert_icon_inside_that_button(self):
        self.assertEqual(len(re.findall(r"\balert_icon = \{", self.vanilla)), 3)
        self.assertEqual(len(re.findall(r"\balert_icon = \{", self.button)), 3)
        picture = _block_at(self.button, self.button.rindex("icon = {", 0, self.button.index("name = icon")))
        self.assertIn('tooltip = "[Alert.GetToolTip]"', picture)
        self.assertIn("using = tooltip_below", picture)
        self.assertEqual(len(re.findall(r"\balert_icon = \{", picture)), 3)
        # The buttons are sized on the instance that shows the whole picture: one is always shown at 100%.
        first, second, third = (_block_at(picture, m.start()) for m in re.finditer(r"\balert_icon = \{", picture))
        self.assertIn('visible = "[Not(Alert.HasScopeTexture)]"', first)
        self.assertNotIn("size", first)
        self.assertIn("size = { 100% 100% }", second)

    def test_alert_icon_is_an_icon_of_the_alerts_texture(self):
        self.assertEqual(type_head(self.vanilla, "alert_icon"), "icon")
        self.assertIn('texture = "[Alert.GetTexture]"', _type_body(self.vanilla, "alert_icon"))


class RedefinitionTest(unittest.TestCase):
    """gui/00_te_alert_clicks.gui redefines alert_icon and nothing else of vanilla's."""

    @classmethod
    def setUpClass(cls):
        cls.raw = _read(OURS)
        cls.ours = _strip_comments(cls.raw)

    def test_the_file_carries_the_bom(self):
        self.assertEqual(OURS.read_bytes()[:3], b"\xef\xbb\xbf")

    def test_the_file_is_read_before_vanillas(self):
        self.assertTrue(OURS.name.startswith("00_"))
        self.assertLess(OURS.name, VANILLA.name)

    def test_alert_icon_is_vanillas_plus_one_marked_block(self):
        vanilla = type_lines(_read(VANILLA), "alert_icon")
        ours = type_lines(self.raw, "alert_icon")
        ops = difflib.SequenceMatcher(None, vanilla, ours, autojunk=False).get_opcodes()
        hunks = [(tag, ours[j1:j2]) for tag, _i1, _i2, j1, j2 in ops if tag != "equal"]
        self.assertTrue(hunks, "the type changes nothing")
        for tag, new in hunks:
            with self.subTest(hunk=new[:2]):
                self.assertEqual(tag, "insert", "a vanilla line was changed or removed")
                code = [line.strip() for line in new if line.strip()]
                self.assertTrue(code[0].startswith(MOD_OPEN), code)
                self.assertEqual(code[-1], MOD_CLOSE)
        self.assertEqual(sum(1 for tag, _ in hunks if tag == "insert"), 1)

    def test_the_block_instances_each_click_once(self):
        body = _type_body(self.ours, "alert_icon")
        self.assertEqual(sorted(re.findall(r"\b(te_alert_click_\w+) = \{\}", body)), sorted(CLICKS))

    def test_no_other_vanilla_type_or_template_is_redefined(self):
        names = re.findall(r"\btype (\w+) = ", self.ours)
        self.assertEqual([n for n in names if not n.startswith("te_")], ["alert_icon"])
        self.assertNotRegex(self.ours, r"\btemplate \w+")
        self.assertEqual(sorted(n for n in names if n.startswith("te_alert_click_")), sorted(CLICKS))

    def test_no_other_mod_file_defines_alert_icon(self):
        for path in sorted((ROOT / "gui").rglob("*.gui")):
            if path != OURS:
                with self.subTest(path=path.name):
                    self.assertNotRegex(_strip_comments(_read(path)), r"\btype alert_icon\b")


class ClickTest(unittest.TestCase):
    """Each button: hidden for an observer and for every alert but its own, its alerts named by their loc keys, and
    its click the opener it copies."""

    @classmethod
    def setUpClass(cls):
        cls.ours = text(OURS)
        cls.types = alert_types()
        cls.loc = loc()
        cls.bodies = {name: _type_body(cls.ours, name) for name in CLICKS}
        cls.visible = {}
        for name, body in cls.bodies.items():
            vis = own_lines(body, "visible")
            assert len(vis) == 1, (name, vis)
            cls.visible[name] = vis[0]

    def names(self, click: str) -> list[str]:
        return NAME_TEST.findall(self.visible[click])

    def test_each_is_hidden_for_an_observer_first(self):
        for click, vis in self.visible.items():
            with self.subTest(click=click):
                self.assertTrue(vis.startswith(OBSERVER_FIRST), vis)

    def test_each_tests_names_and_nothing_else(self):
        for click, vis in self.visible.items():
            with self.subTest(click=click):
                rest = NAME_TEST.sub("N", vis[len(OBSERVER_FIRST):-len(" )]")])
                self.assertRegex(rest.replace(" ", ""), r"^(N|Or\((N|Or\(.*\)),(N|Or\(.*\))\))$", rest)

    def test_each_serves_the_alerts_it_should(self):
        for click, alerts in CLICKS.items():
            with self.subTest(click=click):
                self.assertEqual(sorted(self.names(click)), sorted(alerts))

    def test_every_private_actors_alert_has_a_click_and_none_has_two(self):
        named = [n for click in CLICKS for n in self.names(click)]
        self.assertEqual(len(named), len(set(named)))
        pa = set(parse_text(PA_ALERTS.read_text(encoding="utf-8-sig")))
        self.assertFalse(pa - set(named),
                         "a Private Actors alert with no click: name it in a button's visible in "
                         "gui/00_te_alert_clicks.gui (and in CLICKS here), and write its _action as where it leads")

    def test_every_mod_alert_has_a_click_or_opens_a_tab_of_the_mods_own(self):
        """Issue #2186: an alert that opened a vanilla panel where the mod has a window or tab for what it is about
        opens that instead. What is left opens a mod tab of a vanilla panel through open_panel."""
        named = {n for click in CLICKS for n in self.names(click)}
        for name, fields in self.types.items():
            with self.subTest(alert=name):
                if name in MOD_ADDITIONS:
                    self.assertEqual(fields.get("open_panel"), MOD_ADDITIONS[name])
                elif name not in named:
                    self.assertIn(fields.get("open_panel"), OWN_TAB_PANELS,
                                  "an alert whose click opens a vanilla panel: lead it to the mod's own window in "
                                  "gui/00_te_alert_clicks.gui (and CLICKS here), or to a mod tab of the panel")

    def test_each_named_alert_is_a_round_alert_with_a_fallback_panel(self):
        for click in CLICKS:
            for name in self.names(click):
                with self.subTest(alert=name):
                    self.assertIn(name, self.types, "no such alert type: the click would never show")
                    self.assertEqual(self.types[name]["type"], "alert", "only round alerts draw alert_icon")
                    self.assertIn("open_panel", self.types[name], "the fallback a failed name test leaves")

    def test_each_name_is_defined_in_plain_text(self):
        """Alert.GetName and Localize print the same key in the same language; a binding, a splice or a format code
        could print one way in the alert and another in Localize, so the names are plain words."""
        for click in CLICKS:
            for name in self.names(click):
                with self.subTest(alert=name):
                    value = self.loc.get(f"alert_{name}_name")
                    self.assertIsNotNone(value, f"alert_{name}_name is not in {NOTIFICATIONS.name}")
                    self.assertTrue(value.strip())
                    self.assertNotRegex(value, r"[\[\]$#\\@]")

    def test_each_name_is_plain_in_every_translation_that_ships(self):
        """The same holds in another language: a translation kept for the current English (i18n/<language>/tm/) is
        plain words too. One made for older English is stale and ships the English, so it is left to the next pass."""
        names = {f"alert_{n}_name" for click in CLICKS for n in self.names(click)}
        memories = sorted(I18N.glob("*/tm/te_notifications.json"))
        self.assertTrue(memories, "no translation memory for te_notifications")
        for path in memories:
            records = json.loads(path.read_text(encoding="utf-8"))
            for key in sorted(names & set(records)):
                record = records[key]
                if record.get("en") != self.loc[key]:
                    continue
                for code, value in record.items():
                    if code != "en":
                        with self.subTest(language=path.parent.parent.name, key=key):
                            self.assertNotRegex(value, r"[\[\]$#\\@]")

    def test_no_other_alert_has_one_of_these_names(self):
        """A name shared with another alert, the mod's or vanilla's, would take that alert's click too."""
        ours = {f"alert_{n}_name" for click in CLICKS for n in self.names(click)}
        names = [self.loc[k] for k in ours]
        self.assertEqual(len(names), len(set(names)))
        everyone = dict(json.loads((ROOT / "vanilla_parsed" / "localization_english.json").read_text(encoding="utf-8")))
        everyone.update(self.loc)
        others = {v for k, v in everyone.items() if re.fullmatch(r"alert_\w+_name", k) and k not in ours}
        self.assertFalse(set(names) & others)

    def test_each_keeps_vanillas_hover_sound_and_right_click(self):
        base = _type_body(self.ours, "te_alert_click")
        self.assertEqual(type_head(self.ours, "te_alert_click"), "button")
        for line in ("size = { 100% 100% }", 'tooltip = "[Alert.GetToolTip]"', "using = tooltip_below",
                     "using = current_situation_button_sound", 'onrightclick = "[Alert.MarkAsHidden]"'):
            self.assertIn(line, base)
        self.assertNotRegex(base, r"\b(texture|gfxtype|onclick|visible)\b")
        for click, body in self.bodies.items():
            with self.subTest(click=click):
                self.assertEqual(type_head(self.ours, click), "te_alert_click")
                self.assertNotRegex(body, r"\b(texture|gfxtype|tooltip|size|onrightclick)\b")

    def test_the_firm_click_opens_the_window_as_the_roster_arrow_does(self):
        arrow = own_lines(_type_body(_strip_comments(pa_gui(ROOT)), "te_pa_firm_open_button"), "onclick")
        expected = [line.replace("Company.", FIRM + ".") for line in arrow]
        got = own_lines(self.bodies["te_alert_click_pa_firm"], "onclick")
        self.assertEqual([re.sub(r"\s", "", x) for x in got], [re.sub(r"\s", "", x) for x in expected])
        self.assertIn("GetVariableSystem.Set('te_popup','pa_actor')", re.sub(r"\s", "", "".join(got)))
        for name in CLICKS["te_alert_click_pa_firm"]:
            with self.subTest(alert=name):
                valid = parse_text(PA_ALERTS.read_text(encoding="utf-8-sig"))[name][1]
                self.assertEqual(dict(items(dict(items(valid))["valid"]))["has_variable"], "te_pa_move_firm")

    def test_the_organization_click_opens_the_window_as_its_rows_arrow_does(self):
        arrow = own_lines(_type_body(_strip_comments(pa_gui(ROOT)), "te_pa_ma_open_button"), "onclick")
        expected = [line.replace("PoliticalMovement.", ORG + ".") for line in arrow]
        got = own_lines(self.bodies["te_alert_click_pa_org"], "onclick")
        self.assertEqual([re.sub(r"\s", "", x) for x in got], [re.sub(r"\s", "", x) for x in expected])
        self.assertIn("GetVariableSystem.Set('te_popup','pa_actor')", re.sub(r"\s", "", "".join(got)))
        for name in CLICKS["te_alert_click_pa_org"]:
            with self.subTest(alert=name):
                valid = parse_text(PA_ALERTS.read_text(encoding="utf-8-sig"))[name][1]
                self.assertEqual(dict(items(dict(items(valid))["valid"]))["has_variable"], "te_pa_move_org")

    def test_the_tab_click_opens_the_private_actors_tab(self):
        got = [re.sub(r"\s", "", x) for x in own_lines(self.bodies["te_alert_click_pa_tab"], "onclick")]
        # No Clear('te_popup'): an open popup's click-outside backdrop takes the click first (seen 2026-11-30).
        self.assertEqual(got, ["[GetVariableSystem.Set('te_systems_window_tab','private_actors')]",
                               "[GetVariableSystem.Set('com_open_window','te_systems_window')]"])
        self.assertIn("private_actors", {tab.key for tab in window_gen.TABS})
        self.assertIn("GetVariableSystem.HasValue('com_open_window', 'te_systems_window')", _read(WINDOW))

    def test_each_tab_click_sets_its_views_then_the_tab_then_the_window(self):
        """As the state view's links open a tab (the tab, then the window), after the keys of the part it lands on."""
        self.assertEqual(set(TAB_CLICKS) | {"te_alert_click_pa_firm", "te_alert_click_pa_org",
                                            "te_alert_click_world_events", "te_alert_click_organizations",
                                            "te_alert_click_ch_picker", "te_alert_click_berlin_conference",
                                            "te_alert_click_invitation"},
                         set(CLICKS))
        tabs = {tab.key for tab in window_gen.TABS}
        for click, (tab, views) in TAB_CLICKS.items():
            with self.subTest(click=click):
                self.assertIn(tab, tabs)
                got = [squeeze(x) for x in own_lines(self.bodies[click], "onclick")]
                self.assertEqual(got, [f"[GetVariableSystem.{v}]" for v in views]
                                 + [f"[GetVariableSystem.Set('te_systems_window_tab','{tab}')]",
                                    "[GetVariableSystem.Set('com_open_window','te_systems_window')]"])

    def test_the_world_events_click_opens_the_windows_calendar(self):
        got = [squeeze(x) for x in own_lines(self.bodies["te_alert_click_world_events"], "onclick")]
        self.assertEqual(got, ["[GetVariableSystem.Clear('te_we_page')]",
                               "[GetVariableSystem.Set('te_popup','world_events')]"])

    def test_the_empty_slot_click_opens_the_picker_as_the_empty_tile_does(self):
        widget = text(ROOT / "gui" / "journal_entry_widgets" / "cultural_hegemony_widget.gui")
        tile = re.findall(r'onclick = "(.*)"', _type_body(widget, "ch_sp_tile_empty"))
        expected = [squeeze(x).replace("[ScriptedGui.", "[GetScriptedGui('ch_specialty_sgui').")
                    .replace("Country.MakeScope", "GetPlayer.MakeScope") for x in tile]
        got = [squeeze(x) for x in own_lines(self.bodies["te_alert_click_ch_picker"], "onclick")]
        self.assertEqual(len(got), 2)
        self.assertEqual(got, expected)

    def test_the_soft_power_click_opens_the_section_its_action_names(self):
        widget = _read(ROOT / "gui" / "journal_entry_widgets" / "cultural_hegemony_widget.gui")
        section = _type_body(_strip_comments(widget), "te_ch_sec_softpower")
        self.assertIn("GetVariableSystem.Toggle('ch_softpower_closed')", section)
        self.assertIn('text = "je_ch_widget_softpower_header"', section)
        self.assertIn("$je_ch_widget_softpower_header$", self.loc["alert_ch_soft_power_full_action"])

    def test_the_organizations_click_opens_a_page_and_not_the_founding_one(self):
        got = [squeeze(x) for x in own_lines(self.bodies["te_alert_click_organizations"], "onclick")]
        # te_io_open_vote_sgui picks the organization whose vote waits and fills the window at once: without it, it is empty until the next month.
        self.assertEqual(got, ["[GetVariableSystem.Clear('te_io_page')]",
                               "[GetScriptedGui('te_io_open_vote_sgui').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]",
                               "[GetVariableSystem.Set('te_popup','organizations')]"])

    def test_the_invitation_click_opens_the_page_with_its_rules(self):
        got = [squeeze(x) for x in own_lines(self.bodies["te_alert_click_invitation"], "onclick")]
        self.assertEqual(got, ["[GetVariableSystem.Clear('te_io_page')]",
                               "[GetVariableSystem.Set('te_io_rules_open','yes')]",
                               "[GetScriptedGui('te_io_open_invite_sgui').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]",
                               "[GetVariableSystem.Set('te_popup','organizations')]"])
        # The page's own Show Rules button reads the same key.
        page = _read(ROOT / "gui" / "te_organizations.gui")
        self.assertIn("GetVariableSystem.Exists('te_io_rules_open')", page)

    def test_the_berlin_conference_click_opens_its_window(self):
        got = [squeeze(x) for x in own_lines(self.bodies["te_alert_click_berlin_conference"], "onclick")]
        self.assertEqual(got, ["[GetVariableSystem.Set('te_popup','berlin_conference')]"])

    def test_the_space_race_views_are_set_as_the_frames_own_buttons_set_them(self):
        """sr_tab and sr_colony_view as the tab buttons and the Colonies view switch set them, and a folded section
        opened by clearing the key its header toggles: the header of the section the alert's hint names."""
        src = _read(SR_WIDGETS)
        flat = squeeze(_strip_comments(src))
        headers = {"sr_panel_colonies_closed": "je_space_race_widget_colonies_header",
                   "sr_panel_space_fleets_closed": "je_space_race_widget_space_fleets_header",
                   "sr_panel_space_command_closed": "je_space_race_widget_sc_header"}
        for click, (tab, views) in TAB_CLICKS.items():
            if tab != "space_race":
                continue
            for view in views:
                with self.subTest(click=click, view=view):
                    if view == "Set('sr_full_colonies_open','yes')":
                        # full screen's own key for Colonies, which its header toggles (#2080)
                        self.assertIn(window_gen.SR_FULL_COLONIES, view)
                        self.assertIn("onclick=\"[GetVariableSystem.Toggle('sr_full_colonies_open')]\"",
                                      squeeze(_strip_comments(_read(window_gen.GUI_OUT))))
                        continue
                    if view.startswith("Set("):
                        self.assertIn(f'onclick="[GetVariableSystem.{view}]"', flat)
                        continue
                    key = re.fullmatch(r"Clear\('(\w+)'\)", view).group(1)
                    at = src.index(f"GetVariableSystem.Toggle('{key}')")
                    header = _block_at(src, src.rindex("te_sr_section_header = {", 0, at))
                    self.assertIn(f'text = "{headers[key]}"', header)
                    for name in self.names(click):
                        hint = self.loc[f"alert_{name}_hint"]
                        alias = re.fullmatch(r"\$(\w+)\$", hint)
                        hint = self.loc[alias.group(1)] if alias else hint
                        self.assertIn(f"${headers[key]}$", hint, name)

    def test_the_action_texts_say_where_the_click_leads(self):
        """The tooltip prints `_action` after "Click to open the" (vanilla's ALERT_TOOLTIP_FORMAT)."""
        self.assertEqual(self.loc["alert_te_pa_move_pending_action"], "$te_pa_system_name$ window on the firm's page")
        self.assertEqual(self.loc["alert_te_pa_move_due_action"], "$alert_te_pa_move_pending_action$")
        self.assertEqual(self.loc["alert_te_pa_move_abroad_action"],
                         "$te_pa_system_name$ tab of the Timeline Extended window")
        for name in ("te_pa_move_pending", "te_pa_move_due"):
            with self.subTest(alert=name):
                self.assertIn("firm's page", self.loc[f"alert_{name}_hint"])
                self.assertNotIn("Companies", self.loc[f"alert_{name}_hint"])
        window = "tab of the $te_systems_window_title$ window"
        colonies = "view of $je_space_race_widget_colonies_header$ on the $te_window_tab_space_race$ " + window
        expected = {
            "sr_module_queue_empty": "$je_space_race_widget_cv_modules$ " + colonies,
            "sr_module_stock_full": "$alert_sr_module_queue_empty_action$",
            "sr_colony_demand_ahead": "$je_space_race_widget_cv_autonomy$ " + colonies,
            "sr_colony_break_ahead": "$alert_sr_colony_demand_ahead_action$",
            "sr_earth_fleet_inbound": "$je_space_race_widget_tab_fleets$ on the $te_window_tab_space_race$ " + window,
            "sr_pers_unfilled": "$je_space_race_widget_sc_header$ in $je_space_race_widget_tab_fleets$ on the "
                                "$te_window_tab_space_race$ " + window,
            "sr_rival_may_lead": "$te_window_tab_space_race$ " + window,
            "colonial_empire_falling": "$te_window_tab_colonial_empire$ " + window,
            "te_seabed_claims_unused": "$te_window_tab_seabed$ " + window,
            "te_lum_leaving": "$te_window_tab_nation$ " + window,
            "te_we_bids_open": "$te_we_title$ window",
            "ch_slot_empty": "$ch_sp_picker_title$ window",
            "ch_soft_power_full": "$je_ch_widget_softpower_header$ section on the $te_window_tab_cultural_hegemony$ "
                                  + window,
            "ch_soft_power_falling": "$alert_ch_soft_power_full_action$",
            "ch_soft_power_in_debt": "$alert_ch_soft_power_full_action$",
        }
        for name, action in expected.items():
            with self.subTest(alert=name):
                self.assertEqual(self.loc[f"alert_{name}_action"], action)
                self.assertNotRegex(self.loc[f"alert_{name}_hint"], r"\b(Journal|Construction) Panel\b")


if __name__ == "__main__":
    unittest.main()
