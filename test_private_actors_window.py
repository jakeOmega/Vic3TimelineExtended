"""Private Actors, the second pass's window track (plan docs/superpowers/plans/2026-11-28-private-actors-second-pass.md,
Task W1; spec docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.6): the reasons as keywords,
the petition box, and the roster's row on one line.

What is pinned here:

- every reason code in te_pa_goals_effects.txt's header has its keyword: a game concept with a name of one or two
  words and a _desc, reached through te_pa_reason_keyword (the row's custom loc), the sixteen of § 6.6, each on the
  codes § 6.6 gives it;
- the petition box reads the country's move live (te_pa_move_firm and the frame's other variables, the firm's posture
  through the company), never a row's copy, shows only while a move is under way, and its three buttons are the
  scripted GUIs that answer now, under the own-country guard, each with its reasons and its effect on hover;
- the roster's row is one line: no detail mounted under it, no Show Details, the petition mark read live, and the
  arrow that sets the window's client-side keys (te_pa_actor_focus, te_popup);
- the tab draws the box straight under the overview, narrow and full screen.

The frame's half (the early answer clears the move before it answers, and a cleared move can't be answered again) is
test_private_actors_moves.py's EarlyAnswerTest.

Run: .venv/bin/python -m pytest test_private_actors_window.py -q
"""
import os
import re
import unittest

from test_banking_layout import _all_loc, _block_from, _read, _type_body

REPO = os.path.dirname(os.path.abspath(__file__))
GUI = os.path.join(REPO, "gui", "te_pa_widgets.gui")
SGUIS = os.path.join(REPO, "common", "scripted_guis", "te_pa_sguis.txt")
CONCEPTS = os.path.join(REPO, "common", "game_concepts", "extra_concepts.txt")
CUSTOM_LOC = os.path.join(REPO, "common", "customizable_localization", "te_pa_custom_loc.txt")
GOALS_EFFECTS = os.path.join(REPO, "common", "scripted_effects", "te_pa_goals_effects.txt")

# § 6.6's keywords: the concept's key (concept_te_pa_reason_<key>), its name, and the reason codes it stands for.
KEYWORDS = {
    "input_prices": ("Input Prices", (11,)),
    "cheap_imports": ("Cheap Imports", (21,)),
    "trouble_abroad": ("Trouble Abroad", (31,)),
    "hostile_law": ("Hostile Law", (41, 42, 45, 46)),
    "friendly_law": ("Friendly Law", (43, 44)),
    "no_tariff": ("No Tariff", (47,)),
    "market_power": ("Market Power", (51,)),
    "rival_abroad": ("Rival Abroad", (52,)),
    "unrest": ("Unrest", (61,)),
    "labor_law": ("Labor Law", (62,)),
    "strike": ("Strike", (63,)),
    "harsh_town": ("Harsh Town", (64,)),
    "tech_gap": ("Technology Gap", (71,)),
    "failing": ("Failing", (81, 82, 85)),
    "slump": ("Slump", (83,)),
    "ownership_law": ("Ownership Law", (84,)),
}
SHAPES = ("grant", "stand", "refuse")


def _no_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def _txt_block(text, name):
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert m, f"no {name}"
    return _block_from(text, m.end() - 1)


def reason_codes():
    """The reason codes te_pa_goals_effects.txt's header lists, from "Reason codes" to the first line that is not a
    comment."""
    head = _read(GOALS_EFFECTS)
    head = head[head.index("# Reason codes"):]
    lines = []
    for line in head.splitlines()[1:]:
        if not line.startswith("#"):
            break
        lines.append(line)
    codes = set()
    for line in lines:
        codes |= {int(c) for c in re.findall(r"(?:^#\s+|\s{2,})(\d{2}) [a-z]", line)}
    return codes


def custom_options(name):
    """(trigger text, localization key) for each text of a customizable localization."""
    block = _txt_block(_read(CUSTOM_LOC), name)
    out = []
    for m in re.finditer(r"text = \{", block):
        inner = _block_from(block, m.end() - 1)
        trig = re.search(r"trigger = \{", inner)
        key = re.search(r"localization_key = (\w+)", inner).group(1)
        body = _block_from(inner, trig.end() - 1).strip()[1:-1] if trig else ""
        out.append((re.sub(r"\s+", " ", body).strip(), key))
    return out


class KeywordTest(unittest.TestCase):
    """§ 6.6: a keyword of one or two words for each reason, each a game concept."""

    @classmethod
    def setUpClass(cls):
        cls.loc = _all_loc()
        cls.concepts = set(re.findall(r"(?m)^(concept_\w+) = \{", _read(CONCEPTS)))

    def test_every_reason_code_has_a_keyword_concept(self):
        codes = reason_codes()
        self.assertEqual(len(codes), 22, sorted(codes))
        self.assertEqual(codes, {c for _, cs in KEYWORDS.values() for c in cs})
        options = custom_options("te_pa_reason_keyword")
        by_code = {}
        for trig, key in options:
            m = re.fullmatch(r"var:te_pa_r_reason \?= (\d+)", trig)
            if m:
                by_code[int(m.group(1))] = key
        self.assertEqual(set(by_code), codes)
        # the last text is the fallback, with no trigger
        self.assertEqual(options[-1][0], "")
        for key, (name, cs) in KEYWORDS.items():
            concept = f"concept_te_pa_reason_{key}"
            with self.subTest(keyword=key):
                self.assertIn(concept, self.concepts)
                self.assertEqual(self.loc.get(concept), name)
                self.assertLessEqual(len(name.split()), 2)
                desc = self.loc.get(f"{concept}_desc", "")
                self.assertGreaterEqual(len(desc.split()), 30, f"{concept}_desc: the rule, enough to plan around")
                self.assertNotIn("—", desc)
                for code in cs:
                    self.assertEqual(self.loc.get(by_code[code]), f"[{concept}]", by_code[code])

    def test_the_concepts_are_the_sixteen(self):
        ours = {c for c in self.concepts if c.startswith("concept_te_pa_reason_")}
        self.assertEqual(ours, {f"concept_te_pa_reason_{k}" for k in KEYWORDS})

    def test_the_row_shows_the_keyword_and_the_reading_on_hover(self):
        row = _type_body(_read(GUI), "te_pa_firm_row")
        self.assertIn("ScriptContainer.GetCustom('te_pa_reason_keyword')", row)
        # the figure behind the keyword is on the cell's hover: the reason's sentence, which reads the row's figure,
        # while the firm holds a goal (te_pa_row_goal_why), a plain line while it holds none
        held = self.loc["te_pa_row_goal_held_tt"]
        self.assertIn("ScriptContainer.GetCustom('te_pa_reason_text')", held)
        self.assertIn("ScriptContainer.GetCustom('te_pa_reason_keyword')", held)
        self.assertIn("ScriptContainer.GetCustom('te_pa_row_goal_why')", self.loc["te_pa_row_goal_kw_tt"])
        why = custom_options("te_pa_row_goal_why")
        self.assertEqual(why[0], ("var:te_pa_r_goal ?= 0", "te_pa_row_goal_none_tt"))
        self.assertIn(("has_variable = te_pa_r_goal", "te_pa_row_goal_held_tt"), why)
        self.assertNotIn("[", self.loc["te_pa_row_goal_none_tt"])
        self.assertIn('tooltip = "te_pa_row_goal_kw_tt"', row)
        # the keyword's line is hidden while the firm holds no goal
        self.assertRegex(row, r"visible = \"\[GreaterThan_CFixedPoint\( ScriptContainer\.GetVariableValue\('te_pa_r_goal'\), "
                              r"'\(CFixedPoint\)0' \)\]\"\s*(?:\w+ = [^\n]+\s*)*text = \"\[ScriptContainer\.GetCustom"
                              r"\('te_pa_reason_keyword'\)\]\"")


class PetitionBoxTest(unittest.TestCase):
    """§ 6.6: the petition can be answered where it is shown."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.loc = _all_loc()
        cls.box = _type_body(cls.gui, "te_pa_petition_box")

    def _closure(self, key, depth=0):
        v = self.loc.get(key, "")
        out = [v]
        for k in re.findall(r"\$(\w+)\$", v) + re.findall(r"'(te_pa_\w+)'", v):
            if depth < 6:
                out.append(self._closure(k, depth + 1))
        return "\n".join(out)

    def test_the_petition_box_reads_live(self):
        """No binding in the box, and no loc it shows, reads a row's copy (te_pa_r_*) or a row at all."""
        keys = set(re.findall(r'\b(?:text|tooltip) = "(te_\w+)"', self.box))
        keys |= set(re.findall(r"'(te_pa_\w+)'", self.box))
        text = "\n".join([self.box] + [self._closure(k) for k in sorted(keys)])
        self.assertNotIn("te_pa_r_", text)
        self.assertNotIn("ScriptContainer", text)
        self.assertIn("te_pa_move_firm", text)
        self.assertIn("te_pa_v_move_months", text)
        self.assertIn("te_pa_move_default_now", text)
        self.assertGreater(len(keys), 8)

    def test_it_shows_while_a_move_is_under_way(self):
        self.assertIn('visible = "[Country.MakeScope.Var(\'te_pa_move_firm\').IsSet]"', self.box[:400])

    def test_the_three_buttons_answer_now(self):
        slot = self.box[self.box.index("using = te_own_country_only") - 60:]
        self.assertIn('visible = "[Not( GetMetaPlayer.IsObserver )]"', slot)
        sguis = _read(SGUIS)
        for shape in SHAPES:
            name = f"te_pa_move_{shape}_sgui"
            with self.subTest(shape=shape):
                self.assertIn(f"datacontext = \"[GetScriptedGui('{name}')]\"", slot)
                block = _no_comments(_txt_block(sguis, name))
                self.assertIn("scope = country", block)
                self.assertIn("is_shown = { te_pa_on = yes }", block)
                self.assertIn("ai_is_valid = { always = no }", block)
                self.assertIn("is_valid = { te_pa_move_answerable = yes }", block)
                self.assertIn(f"te_pa_move_answer_now = {{ SHAPE = {shape} }}", block)
                tip = self.loc[f"te_pa_move_{shape}_btn_tt"]
                self.assertIn("ScriptedGui.IsValidTooltip( GuiScope.SetRoot( GetPlayer.MakeScope ).End )", tip)
                self.assertIn("ScriptedGui.ExecuteTooltip( GuiScope.SetRoot( GetPlayer.MakeScope ).End )", tip)
                # what the posture's default will be, read live, in the button's own tooltip
                self.assertIn("te_pa_move_default_now", self._closure(f"te_pa_move_{shape}_btn_tt"))
        self.assertEqual(slot.count("ScriptedGui.Execute( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"), 3)
        self.assertEqual(slot.count("ScriptedGui.IsValid( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"), 3)

    def test_it_says_who_asks_for_what_and_the_default(self):
        for key in ("te_pa_box_default", "te_pa_box_months"):
            self.assertIn(f'"{key}"', self.box)
        # the player's own wording, and another country's that doesn't speak as the player
        self.assertIn("SelectLocalization( Country.IsLocalPlayer, 'te_pa_box_asks', 'te_pa_box_asks_public' )", self.box)
        for key, custom in (("te_pa_box_asks", "te_pa_box_ask_text"), ("te_pa_box_asks_public", "te_pa_box_ask_public")):
            self.assertIn("Country.MakeScope.Var('te_pa_move_firm').GetCompany.GetName", self.loc[key])
            self.assertIn(f"Country.GetCustom('{custom}')", self.loc[key])
        public = custom_options("te_pa_box_ask_public")
        self.assertEqual(public[0][1], "te_pa_box_ask_record")
        self.assertEqual([k for _, k in public[1:]], [f"te_pa_move_kind_{n}" for n in range(1, 6)] +
                         ["te_pa_move_kind_unknown"])
        # a law, a tariff or relief in the record's wording (it names the law, the good and the level), while the
        # record is this move's; the frame's wording for the rest
        ask = custom_options("te_pa_box_ask_text")
        self.assertEqual([k for _, k in ask], ["te_pa_box_ask_record", "te_pa_box_ask_kind"])
        for token in ("var:te_pa_move_kind ?= 3", "var:te_pa_move_kind ?= 4", "has_variable = te_pa_pt_ask",
                      "var:te_pa_pt_firm = var:te_pa_move_firm"):
            self.assertIn(token, ask[0][0])
        self.assertEqual(ask[1][0], "")
        self.assertEqual(self.loc["te_pa_box_ask_kind"], "[Country.GetCustom('te_pa_move_kind_now')]")
        self.assertEqual(self.loc["te_pa_box_ask_record"], "[Country.GetCustom('te_pa_pol_pt_ask_text')]")
        self.assertIn("Country.GetCustom('te_pa_move_default_now')", self.loc["te_pa_box_default"])
        self.assertIn("Country.MakeScope.ScriptValue('te_pa_v_move_months')", self.loc["te_pa_box_months"])

    def test_the_tab_draws_it_under_the_overview(self):
        body = _type_body(self.gui, "te_pa_tab_body")
        layout = _no_comments(body[body.index('block "te_pa_tab_layout"'):])
        sections = re.findall(r"^\t+(te_pa_\w+_panel) = \{\}", layout, re.M)
        self.assertEqual(sections[:2], ["te_pa_overview_panel", "te_pa_petition_panel"])
        wide = _type_body(self.gui, "te_pa_wide_sections")
        column = wide[wide.index('blockoverride "column_1"'):wide.index('blockoverride "column_2"')]
        self.assertEqual(re.findall(r"(te_pa_\w+_panel) = \{\}", column), ["te_pa_overview_panel",
                                                                           "te_pa_petition_panel"])
        panel = _type_body(self.gui, "te_pa_petition_panel")
        self.assertIn("te_pa_petition_box = {}", panel)


class RowTest(unittest.TestCase):
    """§ 6.6: a roster row on one line, with an arrow that opens the window on the firm."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _read(GUI)
        cls.loc = _all_loc()
        cls.row = _no_comments(_type_body(cls.gui, "te_pa_firm_row"))

    def test_the_roster_row_has_no_detail(self):
        self.assertNotIn("te_pa_firm_detail", self.row)
        self.assertNotIn("te_pa_firm_open_'", self.row)
        self.assertNotIn("te_pa_row_details", self.row)
        # one line: a fixed 480 by 44
        self.assertRegex(_type_body(self.gui, "te_pa_firm_row")[:200], r"size = \{ 480 44 \}")

    def test_the_arrow_opens_the_window_on_the_firm(self):
        self.assertIn("te_pa_firm_open_button = {", self.row)
        button = _type_body(self.gui, "te_pa_firm_open_button")
        self.assertIn("GetVariableSystem.Set( 'te_pa_actor_focus', Company.GetNameNoFormatting )", button)
        self.assertIn("GetVariableSystem.Set( 'te_popup', 'pa_actor' )", button)
        m = re.search(r"te_pa_firm_open_button = \{\s*datacontext = \"([^\"]+)\"", self.row)
        self.assertEqual(m.group(1), "[ScriptContainer.MakeScope.Var('te_pa_r_firm').GetCompany]")
        self.assertIn("te_pa_firm_open_tt", self.loc)

    def test_the_petition_mark_reads_live(self):
        """The mark shows on the row of the firm whose petition is under way: the country's te_pa_move_firm, read
        live, against the row's firm, never the row's copy of the move."""
        self.assertNotIn("te_pa_r_move_kind", self.row)
        self.assertNotIn("te_pa_r_move_months", self.row)
        self.assertIn('visible = "[Country.MakeScope.Var(\'te_pa_move_firm\').IsSet]"', self.row)
        self.assertIn("ObjectsEqual( Country.MakeScope.Var('te_pa_move_firm').GetCompany.Self, "
                      "ScriptContainer.MakeScope.Var('te_pa_r_firm').GetCompany.Self )", self.row)
        self.assertIn('tooltip = "te_pa_row_petition_tt"', self.row)
        self.assertNotIn("[", self.loc["te_pa_row_petition_tt"])   # a row's hover can't reach Country: no figures

    def test_it_keeps_the_chips_and_the_three_bars(self):
        self.assertIn("te_pa_holding_chips = {", self.row)
        for field in ("te_pa_r_funds_fill", "te_pa_r_conn", "te_pa_r_stand"):
            self.assertIn(f"ScriptContainer.GetVariableValue('{field}')", self.row)
        for key in ("te_pa_row_bar_funds_tt", "te_pa_row_bar_conn_tt", "te_pa_row_bar_stand_tt"):
            self.assertIn(f'"{key}"', self.row)
            self.assertIn(key, self.loc)


if __name__ == "__main__":
    unittest.main()
