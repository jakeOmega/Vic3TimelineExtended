"""Where a click on one of the mod's top-bar alerts leads (gui/00_te_alert_clicks.gui, issue #2179).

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
links for the Timeline Extended window. Seen in game on 2026-11-30 (QA harness run 20261130T223032Z): the comparison
holds and the buttons take the click (docs/testing/private-actors-playtest.md, items 330 and 331; 332 to 334 open).
"""
import difflib
import json
import os
import re
import unittest
from pathlib import Path

from gui_test_helpers import _block_at, _read, _strip_comments, _type_body
from paradox_file_parser import ParadoxFileParser
from scripts.generators import gen_te_systems_window as window_gen

ROOT = Path(__file__).resolve().parent
OURS = ROOT / "gui" / "00_te_alert_clicks.gui"
VANILLA = ROOT / "test_fixtures" / "vanilla_gui" / "topfrontend.gui"
PA_WIDGETS = ROOT / "gui" / "te_pa_widgets.gui"
WINDOW = ROOT / "gui" / "te_systems_window.gui"
ALERT_TYPES = ROOT / "common" / "alert_types"
PA_ALERTS = ALERT_TYPES / "te_pa_alerts.txt"
NOTIFICATIONS = ROOT / "localization" / "english" / "te_notifications_l_english.yml"

MOD_OPEN = "### MOD: Alert clicks"
MOD_CLOSE = "### END MOD ###"
OBSERVER_FIRST = "[And( Not( GetMetaPlayer.IsObserver ), "
NAME_TEST = re.compile(r"EqualTo_string\( Alert\.GetName, Localize\( 'alert_(\w+)_name' \) \)")

# Each button and the alerts it serves (issue #2179): the petitions open the firm's page in the Private Actors
# window; a move abroad, whose firm may be another country's, the Private Actors tab.
CLICKS = {
    "te_alert_click_pa_firm": {"te_pa_move_pending", "te_pa_move_due"},
    "te_alert_click_pa_tab": {"te_pa_move_abroad"},
}
FIRM = "GetPlayer.MakeScope.Var('te_pa_move_firm').GetCompany"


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
        arrow = own_lines(_type_body(text(PA_WIDGETS), "te_pa_firm_open_button"), "onclick")
        expected = [line.replace("Company.", FIRM + ".") for line in arrow]
        got = own_lines(self.bodies["te_alert_click_pa_firm"], "onclick")
        self.assertEqual([re.sub(r"\s", "", x) for x in got], [re.sub(r"\s", "", x) for x in expected])
        self.assertIn("GetVariableSystem.Set('te_popup','pa_actor')", re.sub(r"\s", "", "".join(got)))
        for name in CLICKS["te_alert_click_pa_firm"]:
            with self.subTest(alert=name):
                valid = parse_text(PA_ALERTS.read_text(encoding="utf-8-sig"))[name][1]
                self.assertEqual(dict(items(dict(items(valid))["valid"]))["has_variable"], "te_pa_move_firm")

    def test_the_tab_click_opens_the_private_actors_tab(self):
        got = [re.sub(r"\s", "", x) for x in own_lines(self.bodies["te_alert_click_pa_tab"], "onclick")]
        # No Clear('te_popup'): an open popup's click-outside backdrop takes the click first (seen 2026-11-30).
        self.assertEqual(got, ["[GetVariableSystem.Set('te_systems_window_tab','private_actors')]",
                               "[GetVariableSystem.Set('com_open_window','te_systems_window')]"])
        self.assertIn("private_actors", {tab.key for tab in window_gen.TABS})
        self.assertIn("GetVariableSystem.HasValue('com_open_window', 'te_systems_window')", _read(WINDOW))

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


if __name__ == "__main__":
    unittest.main()
