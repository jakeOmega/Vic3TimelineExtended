"""Private Actors' painted icons (docs/systems/private_actors_gui_icons.md): each slot of the tab, the window, the
state card and the alerts draws its own icon from gfx/interface/icons/private_actors_icons/, every path a line names is
in the repository, and no vanilla placeholder the doc listed is left (style guide rule 10, as UnIconsTest holds the
UN's)."""
import os
import re
import subprocess
import sys
import unittest
from gui_test_helpers import pa_gui

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "scripts", "image_pipeline"))
import icon_prompts as ip  # noqa: E402

PA = "gfx/interface/icons/private_actors_icons/"
STATE = os.path.join(ROOT, "gui", "te_state_panel_widgets.gui")
ALERTS = os.path.join(ROOT, "common", "alert_types", "te_pa_alerts.txt")

# The vanilla textures the tab and the window drew in their place until the icons were wired (2026-12-02).
PLACEHOLDERS = (
    "gfx/interface/main_hud/companies_btn.dds",
    "gfx/interface/icons/generic_icons/privately_owned_building_icon.dds",
    "gfx/interface/icons/generic_icons/mandate.dds",
    "gfx/interface/icons/generic_icons/goods_shortage.dds",
    "gfx/interface/icons/institution_icons/institution_ministry_of_consumer_protection.dds",
    "gfx/interface/icons/institution_icons/institution_ministry_of_propaganda.dds",
    "gfx/interface/icons/institution_icons/institution_ministry_of_urban_planning.dds",
    "gfx/interface/icons/institution_icons/institution_ministry_of_science.dds",
    "gfx/interface/icons/diplomatic_treaties_articles_icons/education_aid.dds",
    "gfx/interface/icons/diplomatic_treaties_articles_icons/foreign_investment_agreement_treaties.dds",
    "gfx/interface/icons/alert_icons/can_establish_company.dds",
    "gfx/interface/icons/alert_icons/company_losing_prosperity.dds",
)
# A holding's key in the GUI's names (te_pa_card_<h>, te_pa_chip_<h>_tt) and its icon's.
HOLDINGS = {"cartel": "hold_cartel", "reg": "hold_regulator", "press": "hold_press", "town": "hold_town",
            "lab": "hold_lab", "found": "hold_foundation", "concession": "hold_concession"}
CARDS = {"cartel": "cartel", "reg": "reg", "press": "press", "town": "town", "lab": "lab", "found": "found",
         "concession": "cn"}
GOALS = ("inputs", "market", "abroad", "law", "dominance", "labor", "tech", "survival")


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def _no_comments(text):
    return "\n".join(line.split("#", 1)[0] if not line.lstrip().startswith("#") else "" for line in text.splitlines())


def _type_body(text, name):
    start = text.index(f"type {name} = ")
    end = text.find("\n\ttype ", start + 1)
    return text[start:end if end > 0 else len(text)]


def _tracked(path):
    if os.path.isfile(os.path.join(ROOT, path)):
        return True
    done = subprocess.run(["git", "ls-files", "--error-unmatch", path], cwd=ROOT, capture_output=True)
    return done.returncode == 0


class PrivateActorsIconsTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.raw = pa_gui(ROOT)
        cls.gui = _no_comments(cls.raw)
        cls.state = _no_comments(_read(STATE))
        cls.card = _type_body(cls.state, "te_state_pa_line")
        cls.alerts = _read(ALERTS)

    def test_no_placeholder_is_left(self):
        for path in PLACEHOLDERS:
            with self.subTest(path=path):
                self.assertNotIn(f'"{path}"', self.gui)
                self.assertNotIn(f'"{path}"', self.card)
                self.assertNotIn(f'"{path}"', self.alerts)

    def test_every_path_is_in_the_repository_and_registered(self):
        drawn = set()
        for text in (self.gui, self.state, self.alerts):
            drawn |= set(re.findall(rf'texture = "({re.escape(PA)}[^"]+)"', text))
        self.assertGreaterEqual(len(drawn), 30)
        for path in sorted(drawn):
            with self.subTest(path=path):
                self.assertTrue(_tracked(path), f"{path} is not in the repository")
                key = path[len(PA):-len(".dds")]
                self.assertIn(key, ip.ICONS["pa"], f"{key} is not in icon_prompts.py's pa category")
                entry = ip.ICONS["pa"][key]
                # organizations A2b: an icon derived from others with no render of its own ("from", "marks") is
                # picked when each icon it is built from is
                sources = [entry["from"]] + [m["part"] for m in entry.get("marks", []) if "part" in m] \
                    if "from" in entry else [f"pa/{key}"]
                for source in sources:
                    cat, src = source.split("/", 1)
                    self.assertIsInstance(ip.ICONS[cat][src]["seed"], int, f"{key} has no pick ({source})")

    def test_the_overview(self):
        panel = _type_body(self.gui, "te_pa_overview_panel")
        # the Condition box's word and figure carry the direction: no trend arrow in its place
        self.assertNotIn("trend_", panel)
        # the final polish of 2026-12-13: a box an actor type, the organizations' and the blocs' painted the same day
        # (they borrowed ohold_org and pv_seat until then); the Condition and Common Goal icons are kept for reuse
        for icon in ("ov_firms", "ov_largest", "ov_orgs", "ov_blocs"):
            with self.subTest(icon=icon):
                self.assertEqual(panel.count(f'texture = "{PA}{icon}.dds"'), 1)
        for borrowed in ("ohold_org", "pv_seat"):
            with self.subTest(borrowed=borrowed):
                self.assertNotIn(f'"{PA}{borrowed}.dds"', panel)

    def test_a_blocs_line_in_what_our_actors_want_draws_the_blocs_icon(self):
        line = self.gui[self.gui.index("te_pa_ov_row_aw_bloc"):]
        line = line[:line.index('blockoverride "aw_name"')]
        self.assertIn(f'texture = "{PA}ov_blocs.dds"', line)

    def test_each_holding_draws_its_own_icon_on_its_chip_its_line_and_its_card(self):
        chips = _type_body(self.gui, "te_pa_holding_chips")
        lines = _type_body(self.gui, "te_pa_rx_chips")
        for h, icon in HOLDINGS.items():
            with self.subTest(holding=h):
                texture = f'texture = "{PA}{icon}.dds"'
                self.assertEqual(chips.count(texture), 1)
                self.assertEqual(lines.count(texture), 1)
                self.assertEqual(_type_body(self.gui, f"te_pa_card_{CARDS[h]}").count(texture), 1)

    def test_a_harsh_town_draws_its_own(self):
        harsh = "GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_town_harsh'), '(CFixedPoint)0' )"
        for where in (_type_body(self.gui, "te_pa_holding_chips"), _type_body(self.gui, "te_pa_rx_chips"),
                      _type_body(self.gui, "te_pa_card_town")):
            # the card's head sets its icon at a position of its own (the drop-down sits to its left)
            pairs = re.findall(r'visible = "\[([^"]+)\]"\s*(?:position = \{ -?\d+ -?\d+ \}\s*)?'
                               r'size = \{ \d+ \d+ \}\s*(?:parentanchor = [\w|]+\s*)?'
                               rf'texture = "{re.escape(PA)}(hold_town\w*)\.dds"', where)
            self.assertEqual(dict((icon, shown) for shown, icon in pairs),
                             {"hold_town": f"Not( {harsh} )", "hold_town_harsh": harsh})

    def test_the_marks(self):
        # the firm's compact and expanded rows and its list row in the window, and an organization's tab row and list
        # row (2026-12-11), and an organization's expanded card (2026-12-12)
        self.assertEqual(self.gui.count(f'texture = "{PA}petition.dds"'), 6)
        # Reach's largest part: vanilla's tick, the goal list's "the one that counts", not a trend arrow
        power = _type_body(self.gui, "te_pa_page_power")
        self.assertEqual(power.count('texture = "gfx/interface/icons/generic_icons/green_checkmark.dds"'), 3)
        self.assertNotIn("trend_up.dds", power)

    def test_the_page(self):
        head = _type_body(self.gui, "te_pa_page_header")
        for posture, shown in (("favored", "EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_posture'), '(CFixedPoint)1' )"),
                               ("restrained", "EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_posture'), '(CFixedPoint)-1' )")):
            with self.subTest(posture=posture):
                self.assertRegex(head, rf'visible = "\[{re.escape(shown)}\]"\s*size = \{{ 24 24 \}}\s*'
                                       rf'parentanchor = left\|vcenter\s*texture = "{re.escape(PA)}posture_{posture}\.dds"')
        self.assertIn(f'texture = "{PA}posture_tolerated.dds"', head)
        goals = _type_body(self.gui, "te_pa_page_goals")
        for g in GOALS:
            with self.subTest(goal=g):
                self.assertRegex(goals, rf'blockoverride "goal_icon" \{{\s*texture = "{re.escape(PA)}goal_{g}\.dds"\s*\}}'
                                        rf'\s*blockoverride "goal_name" \{{\s*text = "te_pa_goal_link_short_{g}"')
        for section, key in (("te_pa_page_currencies", "te_pa_aw_funds"), ("te_pa_page_currencies", "te_pa_row_conn"),
                             ("te_pa_page_currencies", "te_pa_row_stand"), ("te_pa_ma_page_currencies", "te_pa_ma_page_funds"),
                             ("te_pa_ma_page_currencies", "te_pa_ma_page_conn"),
                             ("te_pa_ma_page_currencies", "te_pa_ma_page_stand"),
                             ("te_pa_page_currencies", "te_pa_row_fv"), ("te_pa_ma_page_currencies", "te_pa_ma_page_fv")):
            icon = "cur_" + {"fv": "favor"}.get(key.rsplit("_", 1)[1], key.rsplit("_", 1)[1])
            with self.subTest(meter=key):
                self.assertRegex(_type_body(self.gui, section),
                                 rf'texture = "{re.escape(PA)}{icon}\.dds"\s*\}}\s*\}}\s*blockoverride "meter_text" '
                                 rf'\{{\s*text = "{key}"')
        for section, icon in (("te_pa_page_power", "power"), ("te_pa_page_boldness", "boldness")):
            with self.subTest(heading=section):
                self.assertIn(f'texture = "{PA}{icon}.dds"', _type_body(self.gui, section))

    def test_an_organizations_holdings(self):
        holdings = _type_body(self.gui, "te_pa_ma_page_holdings")
        for h in ("org", "cell", "arm"):
            with self.subTest(holding=h):
                self.assertRegex(holdings, rf'texture = "{re.escape(PA)}ohold_{h}\.dds"\s*\}}\s*'
                                           rf'blockoverride "holding_line" \{{\s*tooltip = "te_pa_org_h_{h}_tt"')
        line = _type_body(self.gui, "te_pa_org_holding_line")
        self.assertIn("size = { 22 22 }", line)
        self.assertIn("maximumsize = { 452 -1 }", line)
        self.assertEqual(22 + 6 + 452, 480)

    def test_an_organizations_stage(self):
        """Its stage cell: Moderate and Militant their own icons, Underground and Armed the two alerts' pictures."""
        org = _type_body(self.gui, "te_pa_ma_page_org")
        for n, icon in ((1, "stage_moderate"), (2, "stage_militant"), (3, "org_underground"), (4, "org_armed")):
            with self.subTest(stage=n):
                self.assertRegex(org, rf"GetVariableValue\('te_pa_r_stage'\), '\(CFixedPoint\){n}' \)\]\"\s*"
                                      rf'size = \{{ 22 22 \}}\s*texture = "{re.escape(PA)}{icon}\.dds"')
        self.assertIn("maximumsize = { 208 -1 }", org)
        self.assertEqual(22 + 6 + 208, 236)
        for alert in ("org_underground", "org_armed"):
            self.assertIn(f'texture = "{PA}{alert}.dds"', self.alerts)

    def test_the_state_card(self):
        for kind, icon in ((2, "hold_foundation"), (7, "hold_post"), (8, "hold_hq")):
            with self.subTest(kind=kind):
                self.assertRegex(self.card, rf"'\(CFixedPoint\){kind}' \)[^\n]*\]\"\s*texture = "
                                            rf'"{re.escape(PA)}{icon}\.dds"')
        # the concession's line: no firm, and neither a foundation nor a trading post
        self.assertIn(f'texture = "{PA}hold_concession.dds"', self.card)

    def test_the_alerts(self):
        for alert in ("move_pending", "move_due", "move_abroad"):
            with self.subTest(alert=alert):
                self.assertIn(f'texture = "{PA}{alert}.dds"', self.alerts)



# The grants whose icon awaits a paint run (the image pipeline runs on the owner's machine): each draws a byte copy of a
# Private Actors icon of its theme at its own path, and its prompt has no seed yet. A grant leaves the set when its
# painted pick is committed.
# A grant added before a paint run draws a byte copy of a themed icon at its own pv_<id> path, its registry seed None,
# and is named here until its pick is committed. Empty since the paint run of 2026-12-13.
AWAITING_PAINT: set[str] = set()


class GrantPickerIconsTest(unittest.TestCase):
    """The grant picker (2026-12-08): each grant's tile and popup head draw its painted icon, pv_<id>, set in
    private_actors_config.PV_PICKER; none of the vanilla placeholders the doc listed is left."""

    def test_each_grant_draws_its_own_painted_icon(self):
        sys.path.insert(0, os.path.join(ROOT, "scripts", "generators"))
        import private_actors_config as cfg
        generated = _read(os.path.join(ROOT, "gui", "te_pa_grants_generated.gui"))
        for pick in cfg.PV_PICKER:
            with self.subTest(grant=pick.id):
                path = f"{PA}pv_{pick.id}.dds"
                self.assertEqual(pick.icon, path)
                self.assertTrue(_tracked(path), f"{path} is not in the repository")
                if pick.id in AWAITING_PAINT:
                    self.assertIsNone(ip.ICONS["pa"][f"pv_{pick.id}"]["seed"], f"pv_{pick.id} is painted: drop it from AWAITING_PAINT")
                else:
                    self.assertIsInstance(ip.ICONS["pa"][f"pv_{pick.id}"]["seed"], int, f"pv_{pick.id} has no pick")
                self.assertIn(f'"{path}"', generated)
                placeholder = ip.ICONS["pa"][f"pv_{pick.id}"]["now"]
                self.assertNotIn(f'"{placeholder}"', generated)


if __name__ == "__main__":
    unittest.main()
