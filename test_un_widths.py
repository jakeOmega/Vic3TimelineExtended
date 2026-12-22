# -*- coding: utf-8 -*-
"""The UN's text fits the boxes it is drawn in, at the house type sizes.

The 2026-10-27 GUI audit's UN-18 (owner decision of the same day): the UN
panels use the house ladder through templates of their own at the head of
``un_chamber_widget.gui`` (``un_fontsize_row`` 17 for rows, values, buttons
and notes, ``un_fontsize_heading`` 20 for subheadings, ``un_fontsize_overview``
16 in the tooltip face for the overview), and every fixed box was re-budgeted
for them. An elided label is engine-silent, so these tests hold each label to
its box by the guide's rule of thumb (gui_style_guide.md rule 3, and
test_banking_layout.WidthBudgetTest, whose model this is): half a unit per
point per character in the serif face, 8.6 a character at 16 in the tooltip
face, plus 10%.

Run: python3 -m unittest test_un_widths -v
"""

import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
GUI = os.path.join(REPO, "gui", "journal_entry_widgets")
CHAMBER = os.path.join(GUI, "un_chamber_widget.gui")
OVERVIEW = os.path.join(GUI, "un_overview_widget.gui")
LAYOUT = os.path.join(GUI, "un_layout_widget.gui")
AUTHORITY = os.path.join(GUI, "un_authority_widget.gui")
LOC = os.path.join(REPO, "localization", "english")

SIZES = {"row": 17, "heading": 20, "overview": 16}
UNITS = {"row": 10.0 / 20 * SIZES["row"], "heading": 10.0 / 20 * SIZES["heading"],
         "overview": 8.6 / 16 * SIZES["overview"]}
MARGIN = 1.1
# The longest a number in a label reaches: a month count, a score or a
# percentage ("100"), a strength ("1.30") or a share with a decimal.
NUMBER = "100"


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def _loc():
    out = {}
    for name in os.listdir(LOC):
        if name.endswith(".yml"):
            with open(os.path.join(LOC, name), encoding="utf-8-sig") as f:
                for line in f:
                    m = re.match(r'^ ([\w.\-]+):\d* "(.*)"\s*$', line)
                    if m:
                        out[m.group(1)] = m.group(2)
    return out


def _block(text, start):
    j = text.index("{", start)
    depth = 0
    for k in range(j, len(text)):
        if text[k] == "{":
            depth += 1
        elif text[k] == "}":
            depth -= 1
            if depth == 0:
                return text[j + 1:k]
    raise AssertionError("unbalanced block")


def _type(text, name):
    m = re.search(rf"\ttype {re.escape(name)} = \w+ \{{", text)
    assert m, f"no type {name}"
    return _block(text, m.end() - 1)


def _instances(text, name):
    return [_block(text, m.end() - 1) for m in re.finditer(rf"\b{re.escape(name)} = \{{", text)]


def _strip_textboxes(text):
    """The text with every `textbox = { … }` cut out (a button's label is
    anchored inside its fixed button, which is safe)."""
    while True:
        m = re.search(r"\btextbox = \{", text)
        if not m:
            return text
        body = _block(text, m.start())
        end = text.index(body, m.end() - 1) + len(body) + 1
        text = text[:m.start()] + text[end:]


class OverviewGridTest(unittest.TestCase):
    """The overview's grid of cells has rows of one height in every state
    (from #2016): each row holds cells of 238 x 70 and nothing else, and the
    membership controls (Found or Convene, Join, Leave and its Confirm and
    Think Again) are a fixed 480 x 30 row of their own under the grid, centred
    where one shows, the confirm in the same row. A control under the
    Membership cell made the first row a button taller than the rest, and two
    while Leave was armed."""

    @classmethod
    def setUpClass(cls):
        from gui_test_helpers import _children, _strip_comments, _type_body
        cls._children = staticmethod(_children)
        text = _strip_comments(_read(OVERVIEW))
        panel = _children(_type_body(text, "te_un_overview_panel"))
        chamber = [inner for kind, name, inner in panel if name == "un_chamber_panel"]
        assert len(chamber) == 1
        cls.items = [item for item in _children(chamber[0]) if item[0] != "property"]

    def test_every_row_of_the_grid_is_cells(self):
        kind, name, grid = self.items[0]
        self.assertEqual((kind, name), ("widget", "flowcontainer"))
        rows = [inner for kind, name, inner in self._children(grid) if kind == "widget"]
        self.assertGreaterEqual(len(rows), 4)
        for i, row in enumerate(rows, 1):
            with self.subTest(row=i):
                cells = [(name, inner) for kind, name, inner in self._children(row) if kind == "widget"]
                self.assertTrue(cells)
                for name, inner in cells:
                    self.assertEqual(name, "te_banking_ov_cell")
                    self.assertIn("size = { 238 70 }", [line.strip() for line in inner.splitlines()])
        for sgui in ("un_act_found_sgui", "un_act_join_sgui", "un_act_leave_sgui", "un_leave_armed"):
            with self.subTest(control=sgui):
                self.assertNotIn(sgui, grid)

    def test_the_membership_controls_are_a_fixed_row(self):
        kind, name, row = self.items[1]
        self.assertEqual((kind, name), ("widget", "widget"))
        props = {key: value for kind, key, value in self._children(row) if kind == "property"}
        self.assertEqual(props.get("size"), "{ 480 30 }")
        named = set(re.findall(r"GetScriptedGui\('(\w+)'\)\.IsShown", props.get("visible", "")))
        self.assertEqual(named, {"un_act_found_sgui", "un_act_join_sgui", "un_act_leave_sgui"})
        # nothing in the row is anchored: each control has its place
        self.assertNotIn("parentanchor", _strip_textboxes(row))
        widgets = [(name, inner) for kind, name, inner in self._children(row) if kind == "widget"]
        self.assertEqual([name for name, _ in widgets], ["un_act_slot", "widget"])
        # Found and Join take turns mid-row, 236 wide (the slot's default size)
        slot = widgets[0][1]
        self.assertNotIn('blockoverride "slot_size"', slot)
        self.assertRegex(slot, r'blockoverride "slot_anchor" \{\s*position = \{ 122 0 \}\s*\}')
        self.assertIn("GetScriptedGui('un_act_found_sgui')", slot)
        self.assertIn("GetScriptedGui('un_act_join_sgui')", slot)

    def test_leave_is_armed_in_the_same_row(self):
        """Leave mid-row; armed, Confirm on the left half and Think Again on
        the right, each 236 x 30, inside the 480; the buttons, their hovers
        (the reasons and the effect) and the arming are all kept."""
        row = self.items[1][2]
        leave = [inner for kind, name, inner in self._children(row) if name == "widget"][0]
        props = {key: value for kind, key, value in self._children(leave) if kind == "property"}
        self.assertEqual(props.get("size"), "{ 480 30 }")
        self.assertEqual(props.get("datacontext"), "\"[GetScriptedGui('un_act_leave_sgui')]\"")
        buttons = [inner for kind, name, inner in self._children(leave) if name == "button"]
        self.assertEqual(len(buttons), 3)
        placed = {}
        for button in buttons:
            p = {key: value for kind, key, value in self._children(button) if kind == "property"}
            label = re.search(r'text = "(\w+)"', button).group(1)
            self.assertEqual(p.get("size"), "{ 236 30 }", label)
            placed[label] = (int(re.match(r"\{ (\d+) 0 \}", p["position"]).group(1)), button)
        self.assertEqual({k: v[0] for k, v in placed.items()},
                         {"je_un_act_leave_label": 122, "je_un_act_leave_confirm_label": 2,
                          "je_un_act_leave_cancel_label": 242})
        armed, cancel = placed["je_un_act_leave_confirm_label"][0], placed["je_un_act_leave_cancel_label"][0]
        self.assertLessEqual(armed + 236 + 4, cancel)
        self.assertLessEqual(cancel + 236, 480)
        leave_btn = placed["je_un_act_leave_label"][1]
        confirm = placed["je_un_act_leave_confirm_label"][1]
        cancel_btn = placed["je_un_act_leave_cancel_label"][1]
        self.assertIn("Not( GetVariableSystem.Exists('un_leave_armed') )", leave_btn)
        self.assertIn("onclick = \"[GetVariableSystem.Toggle('un_leave_armed')]\"", leave_btn)
        self.assertNotIn("ScriptedGui.Execute(", leave_btn)
        self.assertIn("ScriptedGui.Execute(", confirm)
        self.assertIn("GetVariableSystem.Exists('un_leave_armed') )", confirm)
        self.assertIn("tooltip = \"je_un_act_leave_cancel_tt\"", cancel_btn)
        for button in (leave_btn, confirm):
            self.assertIn("ScriptedGui.IsValidTooltip(", button)
            self.assertIn("ScriptedGui.ExecuteTooltip(", button)
            self.assertIn("enabled = \"[ScriptedGui.IsValid(", button)


class WidthTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loc = _loc()
        cls.chamber = _read(CHAMBER)
        cls.overview = _read(OVERVIEW)
        cls.all = "\n".join(_read(p) for p in (CHAMBER, OVERVIEW, LAYOUT, AUTHORITY))

    def shown(self, key, depth=0):
        """The widest text the key can show: splices and concepts resolved,
        a SelectLocalization at its longest choice, formatting stripped and
        any other data read as NUMBER."""
        self.assertLess(depth, 8, key)
        v = self.loc.get(key)
        self.assertIsNotNone(v, key)
        v = re.sub(r"\$(\w+)\$", lambda m: self.shown(m.group(1), depth + 1), v)
        v = re.sub(r"\[Concept\('\w+',\s*'([^']*)'\)\]", r"\1", v)
        v = re.sub(r"\[(concept_\w+)\]", lambda m: self.shown(m.group(1), depth + 1), v)

        # A choice at its longest; the organization's name (un_org_name_*)
        # at its longest reading, the League's.
        def choice(m):
            keys = re.findall(r"'((?:je|un_org_name)_\w+)'", m.group(0))
            return max((self.shown(k, depth + 1) for k in keys), key=len)
        v = re.sub(r"\[SelectLocalization\(.*?\)\]", choice, v)
        v = re.sub(r"\[[^\[\]]*\]", NUMBER, v)
        v = re.sub(r"#[A-Za-z_]+(?:;\S*)? ", "", v).replace("#!", "")
        # An inline icon (@money!) is about two characters wide.
        v = re.sub(r"@\w+!", "..", v)
        return v.replace("\\n", "")

    def fits(self, key, width, font):
        text = self.shown(key)
        need = len(text) * UNITS[font] * MARGIN
        self.assertLessEqual(need, width, f"{key} shows {text!r}: {need:.0f} units in a {width} {font} box")

    def test_the_templates_are_the_house_sizes(self):
        for name, size in SIZES.items():
            body = _block(self.chamber, self.chamber.index(f"template un_fontsize_{name} {{"))
            with self.subTest(template=name):
                self.assertIn(f"fontsize = {size}", body)
        self.assertIn("using = tooltip_font", _block(self.chamber, self.chamber.index("template un_fontsize_overview {")))
        # No UN panel uses the vanilla ladder's sizes any more.
        self.assertNotRegex(self.all, r"using = fontsize_(small|medium|large|big|xl)\b")

    def test_the_overview_cells(self):
        # te_banking_ov_cell's caption and word column: 154 at 16 (Banking's
        # own type, used as it is).
        keys = set()
        for m in re.finditer(r'blockoverride "caption" \{', self.overview):
            keys.update(re.findall(r'text = "(je_\w+)"', _block(self.overview, m.end() - 1)))
        for body in _instances(self.overview, "te_banking_ov_word"):
            keys.update(re.findall(r'text = "(je_\w+)"', body))
        self.assertGreaterEqual(len(keys), 30)
        for key in sorted(keys):
            with self.subTest(key=key):
                self.fits(key, 154, "overview")

    def test_the_controls(self):
        # un_act_control: 226 unless the instance narrows it.
        default = int(re.search(r'block "act_label_width" \{\s*max_width = (\d+)', _type(self.chamber, "un_act_control")).group(1))
        self.assertEqual(default, 226)
        seen = 0
        for body in _instances(self.all, "un_act_control"):
            width = re.search(r'blockoverride "act_label_width" \{\s*max_width = (\d+)', body)
            size = re.search(r'blockoverride "act_size" \{\s*size = \{ (\d+) \d+ \}', body)
            if width and size:
                self.assertLessEqual(int(width.group(1)), int(size.group(1)) - 6)
            for key in re.findall(r'blockoverride "act_label" \{\s*text = "(je_\w+)"', body):
                seen += 1
                with self.subTest(key=key):
                    self.fits(key, int(width.group(1)) if width else default, "row")
            for keys in re.findall(r'blockoverride "act_label" \{\s*text = "\[SelectLocalization\((.*?)\)\]"', body):
                for key in re.findall(r"'(je_\w+)'", keys):
                    seen += 1
                    with self.subTest(key=key):
                        self.fits(key, int(width.group(1)) if width else default, "row")
        self.assertGreaterEqual(seen, 22)

    def test_the_fixed_buttons(self):
        for typ, block, width in (("un_chamber_action_button", "action_label", 226),
                                  ("un_chamber_deleg_button", "action_label", 74),
                                  ("un_chamber_deleg_stop_button", "action_label", 158),
                                  ("un_chamber_deleg_bulk_button", "action_label", 104)):
            body = _type(self.chamber, typ)
            self.assertIn(f"max_width = {width}", body, typ)
            self.assertIn("using = un_fontsize_row", body, typ)
            keys = set()
            for inst in _instances(self.all, typ):
                keys.update(re.findall(rf'blockoverride "{block}" \{{\s*text = "(je_\w+)"', inst))
            self.assertTrue(keys, typ)
            for key in sorted(keys):
                with self.subTest(button=typ, key=key):
                    self.fits(key, width, "row")
        for typ, keys, width in (("un_chamber_propose_row", ["je_un_chamber_propose_button_label"], 120),
                                 ("un_chamber_mission_row", ["je_un_chamber_mission_join_label",
                                                             "je_un_chamber_mission_withdraw_label"], 226)):
            body = _type(self.chamber, typ)
            self.assertIn(f"max_width = {width}", body, typ)
            for key in keys:
                with self.subTest(row=typ, key=key):
                    self.assertIn(f'text = "{key}"', body)
                    self.fits(key, width, "row")

    def test_the_value_rows(self):
        # un_chamber_value_row: a 360 label and a 100 value, single lines;
        # un_chamber_value_row_wide, for a word rather than a figure, 300 and
        # 160, the same 460, so its value ends where the figures' do. A value
        # chosen by SelectLocalization fits at each choice.
        body = _type(self.chamber, "un_chamber_value_row")
        self.assertIn("maximumsize = { 360 -1 }", body)
        self.assertIn("maximumsize = { 100 -1 }", body)
        wide = _type(self.chamber, "un_chamber_value_row_wide")
        self.assertRegex(self.chamber, r"\ttype un_chamber_value_row_wide = un_chamber_value_row \{")
        self.assertRegex(wide, r'blockoverride "label_width" \{\s*minimumsize = \{ 300 -1 \}\s*maximumsize = \{ 300 -1 \}')
        self.assertRegex(wide, r'blockoverride "value_width" \{\s*minimumsize = \{ 160 -1 \}\s*maximumsize = \{ 160 -1 \}')
        self.assertEqual(300 + 160, 360 + 100)
        seen = 0
        for name, label_width, value_width in (("un_chamber_value_row", 360, 100),
                                               ("un_chamber_value_row_wide", 300, 160)):
            for inst in _instances(self.all, name):
                for block, width in (("row_label", label_width), ("row_value", value_width)):
                    keys = re.findall(rf'blockoverride "{block}" \{{\s*text = "(je_\w+)"', inst)
                    for choice in re.findall(rf'blockoverride "{block}" \{{\s*text = "\[SelectLocalization\((.*?)\)\]"', inst):
                        keys += re.findall(r"'(je_\w+)'", choice)
                    for key in keys:
                        seen += 1
                        with self.subTest(row=name, block=block, key=key):
                            self.fits(key, width, "row")
        self.assertGreaterEqual(seen, 10)

    def test_single_line_boxes(self):
        # Every fixed-width single-line box with a literal label: the pillar
        # table's labels, the programme rows' columns and the like.
        seen = 0
        for m in re.finditer(r"\btextbox = \{", self.all):
            box = _block(self.all, m.end() - 1)
            if "multiline = yes" in box or "using = un_fontsize_" not in box:
                continue
            width = re.search(r"maximumsize = \{ (\d+) -1 \}", box) or re.search(r"max_width = (\d+)", box)
            text = re.search(r'\btext = "(je_\w+)"', box)
            if not (width and text):
                continue
            font = re.search(r"using = un_fontsize_(\w+)", box).group(1)
            seen += 1
            with self.subTest(key=text.group(1)):
                self.fits(text.group(1), int(width.group(1)), font)
        self.assertGreaterEqual(seen, 15)

    def test_controls_keep_their_size_whichever_shows(self):
        """A control is a fixed-size widget, so a hidden one keeps its place
        and a row of them never changes width. A wrapper sized by its content
        was 0 wide while its button was hidden; a centred one was centred at
        that width, and Champion / Undermine, the programmes' Join and the
        rest drifted out of the panel when their buttons appeared (play-test,
        2026-10-28)."""
        control = _type(self.chamber, "un_act_control")
        self.assertRegex(self.chamber, r"\ttype un_act_control = widget \{")
        self.assertNotIn("parentanchor", control.split("button = {")[0])
        self.assertRegex(control, r'block "act_size" \{\s*size = \{ 236 30 \}')
        self.assertIn("size = { 100% 100% }", control)
        self.assertRegex(self.chamber, r"\ttype un_act_slot = widget \{")

        def size(body, block, default=(236, 30)):
            m = re.search(rf'blockoverride "{block}" \{{\s*size = \{{ (\d+) (\d+) \}}', body)
            return (int(m.group(1)), int(m.group(2))) if m else default

        def children(body):
            """The top-level `name = {` entries of a block body."""
            out, depth = [], 0
            for m in re.finditer(r"(\w+) = \{|\{|\}", body):
                if m.group(0) == "}":
                    depth -= 1
                    continue
                if depth == 0 and m.group(1):
                    out.append((m.group(1), _block(body, m.end() - 1)))
                depth += 1
            return out

        # Controls that take turns in a slot are the slot's size.
        slots = _instances(self.all, "un_act_slot")
        self.assertGreaterEqual(len(slots), 9)
        for slot in slots:
            kids = children(slot)
            self.assertTrue(all(k in ("blockoverride", "un_act_control") for k, _ in kids), [k for k, _ in kids])
            for kind, body in kids:
                if kind == "un_act_control":
                    self.assertEqual(size(body, "act_size"), size(slot, "slot_size"))

        # A row is fixed-size slots and controls, at most the 480 column, and
        # hides itself, naming only its own controls, when none shows.
        # A row may sit in a wrapper that takes its visible: one with a fixed
        # width and no anchor, so the row flows (gotcha #52, #2040).
        wrapped = re.compile(r'flowcontainer = \{\s*(visible = "[^"]*")\s*direction = vertical\s*ignoreinvisible = yes\s*'
                             r'minimumsize = \{ 480 -1 \}\s*un_act_row = \{')
        rows = _instances(wrapped.sub(r"un_act_row = { \1", self.all), "un_act_row")
        self.assertGreaterEqual(len(rows), 5)
        for row in rows:
            kids = children(_block(row, row.index('blockoverride "act_row" {') + len('blockoverride "act_row" ')))
            with self.subTest(row=re.findall(r"GetScriptedGui\('(\w+)'\)\]", row)):
                self.assertTrue(kids)
                self.assertTrue(all(k in ("un_act_slot", "un_act_control") for k, _ in kids), [k for k, _ in kids])
                widths = [size(b, "slot_size" if k == "un_act_slot" else "act_size")[0] for k, b in kids]
                self.assertLessEqual(sum(widths) + 4 * (len(widths) - 1), 480)
                visible = re.match(r'\s*visible = "([^"]*)"', row)
                self.assertTrue(visible, "an un_act_row hides itself when none of its controls shows")
                named = set(re.findall(r"GetScriptedGui\('(\w+)'\)\.IsShown", visible.group(1)))
                own = set(re.findall(r"datacontext = \"\[GetScriptedGui\('(\w+)'\)\]\"", row))
                self.assertTrue(named and named <= own, (named, own))

        # Nothing that holds a control is centred at a width it can outgrow:
        # the overview's membership controls are placed in a fixed row
        # (OverviewGridTest.test_the_membership_controls_are_a_fixed_row).

    def test_the_ballot_is_a_fixed_width(self):
        """The ballot's controls are hidden whenever no vote is open, so the
        block holding them is a fixed 476 in a fixed 480, and the veto row's
        two slots sit under For and Against (gotcha #43)."""
        layout = _read(LAYOUT)
        head = layout[:layout.index("datacontext = \"[GetScriptedGui('un_chamber_vote_sgui')]\"")]
        vote = head.rindex("flowcontainer = {")
        self.assertIn("minimumsize = { 476 -1 }", head[vote:])
        gate = head.rindex("visible = \"[GetScriptedGui('un_session_open_sgui')")
        self.assertIn("minimumsize = { 480 -1 }", head[head.rindex("flowcontainer = {", 0, gate):gate])
        block = _block(layout, vote)
        self.assertEqual(re.findall(r"\bwidget = \{\s*size = \{ (\d+) 30 \}", block), ["236", "236"])
        self.assertIn("je_un_chamber_vote_veto_cancel_label", block)

    def test_the_mission_flag_row(self):
        """A mission row's contributors (the 2026-10-27 audit, UN-15): the
        word, eight 28-wide flags and the "+N", 4 apart, in the 472 row."""
        body = _type(self.chamber, "un_chamber_mission_row")
        self.assertIn('text = "je_un_chamber_mission_contributors_word"', body)
        word = len(self.shown("je_un_chamber_mission_contributors_word")) * UNITS["row"] * MARGIN
        more = len(self.shown("je_un_chamber_mission_slot_0_more")) * UNITS["row"] * MARGIN
        self.assertLessEqual(word + 4 + 8 * (28 + 4) + more, 472)
        for inst in _instances(self.chamber, "un_chamber_mission_row"):
            flags = _block(inst, inst.index('blockoverride "contributors" {') + len('blockoverride "contributors" '))
            self.assertEqual(re.findall(r"widget = \{\s*size = \{ (\d+) 24 \}", flags), ["28"] * 8)

    def test_the_delegation_words(self):
        for key, width in (("je_un_chamber_deleg_lobby_word", 56), ("je_un_chamber_deleg_pledge_word", 64)):
            with self.subTest(key=key):
                self.assertRegex(self.chamber, rf"max_width = {width}\s*text = \"{key}\"")
                self.fits(key, width, "row")


if __name__ == "__main__":
    unittest.main()
