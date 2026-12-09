"""gui/00_te_law_effects.gui (scripts/generators/gen_law_effects_gui.py):
vanilla's law tooltips and change-law panel, with a taxation law's effects
text, which prices its revenue at every tax level, behind a hover, the
Private Actors firms block in the player's own law tooltip (FirmsBlockTest),
and the firms' summary in the Enact button's tooltip (EnactSummaryTest)."""
from __future__ import annotations

from pathlib import Path
import re
import sys
import unittest
from unittest import mock
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import gen_law_effects_gui as gen  # noqa: E402


def _read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def _loc():
    keys = {}
    for path in (ROOT / "localization" / "english").glob("*_l_english.yml"):
        for line in _read(path).splitlines():
            m = re.match(r'\s+([\w.]+):\d*\s+"(.*)"\s*$', line)
            if m:
                keys[m.group(1)] = m.group(2)
    return keys


def _type(lines, name):
    start, end = gen.type_span(lines, name)
    return lines[start:end + 1]


def _costly(line):
    return "GetEffectDesc(" in line or "GetDeltaEffectDesc(" in line


def _unmod(lines):
    """The lines with every MOD block taken out, stripped of indentation."""
    out, inside = [], False
    for line in lines:
        if line.strip().startswith(gen.MOD_OPENERS):
            inside = True
        elif line.strip() == gen.MOD_CLOSE:
            inside = False
        elif not inside:
            out.append(line.strip())
    return out


class GeneratedFileTest(unittest.TestCase):

    def test_the_committed_file_is_the_generators_output(self):
        raw = gen.OUT.read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf\xef\xbb\xbf"))
        self.assertEqual(raw[3:].decode("utf-8"), gen.generated_gui(),
                         "run python3 scripts/generators/gen_law_effects_gui.py")

    def test_only_marked_blocks_differ_from_vanilla(self):
        """The committed file, and the generator's output with the firms block's switch each way."""
        outputs = {"committed": _read(gen.OUT).split("\n")}
        outputs.update({f"FIRMS_ANY_LAW={flag}": _generated(flag) for flag in (True, False)})
        for label, mod in outputs.items():
            for fixture, _, types in gen.SOURCES:
                vanilla = _read(gen.FIXTURES / fixture).split("\n")
                for name, *_ in types:
                    with self.subTest(output=label, type=name):
                        self.assertEqual(_unmod(_type(mod, name)), [line.strip() for line in _type(vanilla, name)])
            # the Enact button's tooltip: redefined only while it has a summary to show
            vanilla = _read(gen.FIXTURES / gen.ENACT_FIXTURE).split("\n")
            for name in gen.ENACT_TYPES:
                with self.subTest(output=label, type=name):
                    if label.endswith("False"):
                        with self.assertRaises(ValueError):
                            gen.type_span(mod, name)
                    else:
                        self.assertEqual(_unmod(_type(mod, name)), [line.strip() for line in _type(vanilla, name)])

    def test_every_effects_text_is_hidden_for_a_taxation_law(self):
        """Each GetEffectDesc and GetDeltaEffectDesc call sits in a container
        whose own `visible` hides it for a taxation law, and every call
        vanilla's types make is still there."""
        lines = _read(gen.OUT).split("\n")
        hidden_line = f'visible = "[Not({gen.IS_TAX})]"'
        stack, calls = [], 0
        for line in lines:
            if line.strip() == hidden_line and stack:
                stack[-1] = True
            if _costly(line):
                calls += 1
                self.assertIn(True, stack, line.strip())
            for _ in range(line.count("{") - line.count("}")):
                stack.append(False)
            for _ in range(line.count("}") - line.count("{")):
                stack.pop()
        vanilla = 0
        for fixture, _, types in gen.SOURCES:
            fixture_lines = _read(gen.FIXTURES / fixture).split("\n")
            vanilla += sum(1 for name, *_ in types for line in _type(fixture_lines, name) if _costly(line))
        self.assertEqual(calls, vanilla)

    def test_a_taxation_law_shows_the_header_and_the_line(self):
        """Each effects text has its line for a taxation law, under the same
        header vanilla's text has (one copy hidden for it, one shown), and
        the comparison view's too where vanilla has one."""
        lines = _read(gen.OUT).split("\n")

        def widget(i):
            """The lines of the widget whose property is line i."""
            indent = len(lines[i]) - len(lines[i].lstrip("\t"))
            start = next(j for j in range(i, -1, -1) if lines[j].rstrip().endswith("{")
                         and len(lines[j]) - len(lines[j].lstrip("\t")) == indent - 1)
            return [line.strip() for line in lines[start:i + 1]]

        def for_tax(i):
            """The widget's own `visible` shows it for a taxation law only."""
            return any(line.startswith('visible = "') and gen.IS_TAX in line and f"Not({gen.IS_TAX})" not in line
                       for line in widget(i))

        expected, headers = {}, {"DATA_LAW_EFFECTS_HEADER": 0, "DATA_LAW_DELTA_EFFECTS_HEADER": 0}
        for _, _, types in gen.SOURCES:
            for _, _, link, delta_link in types:
                expected[link] = expected.get(link, 0) + 1
                headers["DATA_LAW_EFFECTS_HEADER"] += 2
                if delta_link:
                    expected[delta_link] = expected.get(delta_link, 0) + 1
                    headers["DATA_LAW_DELTA_EFFECTS_HEADER"] += 2
        self.assertTrue(headers["DATA_LAW_DELTA_EFFECTS_HEADER"], "vanilla's comparison view went: update the test")
        for text, count in list(expected.items()) + list(headers.items()):
            with self.subTest(text=text):
                sites = [i for i, line in enumerate(lines) if line.strip() == f'text = "{text}"']
                self.assertEqual(len(sites), count)
                shown_for_tax = [i for i in sites if for_tax(i)]
                self.assertEqual(len(shown_for_tax), count if text in expected else count // 2)

    def test_a_taxation_law_keeps_the_view_toggle(self):
        """The selected law's All effects / Comparative effects toggle shows
        for a taxation law too: a copy shown only for one, its `visible`
        building no text."""
        lines = _read(gen.OUT).split("\n")
        start, end = gen.type_span(lines, "selected_or_enacting_law_content")
        body = [line.strip() for line in lines[start:end + 1]]
        self.assertEqual(body.count('text = "DATA_LAW_DELTA_EFFECTS_BUTTON"'), 2)
        self.assertIn(f'visible = "[{gen.IS_TAX}]"', body)

    def test_it_defines_the_constants_it_uses(self):
        gui = _read(gen.OUT)
        defined = set(re.findall(r"^(@\w+)\s*=", gui, re.M))
        self.assertLessEqual(set(re.findall(r"@\w+", gui)) - {"@"}, defined)

    def test_the_file_name_loads_first(self):
        # CMF's naming for type redefinitions (gotcha #30)
        self.assertTrue(gen.OUT.name.startswith("00_"))


class LocalizationTest(unittest.TestCase):
    """Each link's hover builds the effects text for the law's country, the
    player's own or (another country's law) the law's."""

    def test_each_link_opens_its_text(self):
        loc = _loc()
        for link, function, country in (("te_law_tax_effects", "GetEffectDesc", "GetPlayer.Self"),
                                        ("te_law_tax_effects_country", "GetEffectDesc", "Law.GetCountry.Self"),
                                        ("te_law_tax_delta_effects", "GetDeltaEffectDesc", "GetPlayer.Self")):
            with self.subTest(link=link):
                label = "te_law_tax_delta_effects_label" if "delta" in link else "te_law_tax_effects_label"
                self.assertIn(f"#tooltip:[Law.GetTooltipTag],{link}_tt ", loc[link])
                self.assertIn(f"${label}$", loc[link])
                self.assertEqual(loc[f"{link}_tt"], f"[Law.GetLawType.{function}({country})]")
                self.assertTrue(loc[label])


def _generated(any_law):
    """The generator's output with FIRMS_ANY_LAW set to any_law, whatever the switch now says, as lines."""
    with mock.patch.object(gen, "FIRMS_ANY_LAW", any_law):
        return gen.generated_gui().split("\n")


def _children(block, i):
    """The direct children's lines of the widget opened at block[i] (its own `{` line excluded)."""
    depth, out = 0, []
    for line in block[i:]:
        if depth == 1:
            out.append(line)
        depth += line.count("{") - line.count("}")
        if depth <= 0:
            break
    return out


def _blocks(lines):
    """Each `### MOD: Private Actors firms` block's lines, stripped, markers included."""
    out, current = [], None
    for line in lines:
        if line.strip().startswith(gen.FIRMS_OPEN):
            current = []
        if current is not None:
            current.append(line.strip())
            if line.strip() == gen.MOD_CLOSE:
                out.append(current)
                current = None
    return out


def _containers(block):
    """For each line of a block, the `visible` tests of the containers it sits in, outermost first (the line's own
    widget's included when the line is that widget's `visible`)."""
    stack, out = [], []
    for line in block:
        if line.startswith('visible = "') and stack:
            stack[-1] = line
        out.append([v for v in stack if v])
        for _ in range(line.count("{") - line.count("}")):
            stack.append(None)
        for _ in range(line.count("}") - line.count("{")):
            stack.pop()
    return out


def _sgui_blocks():
    text = _read(ROOT / "common" / "scripted_guis" / "te_pa_sguis.txt")
    return {m.group(1): m.group(2) for m in re.finditer(r"(?ms)^(te_pa_lawtip_\w+_sgui) = \{(.*?)^\}", text)}


class FirmsBlockTest(unittest.TestCase):
    """The Private Actors firms block (the generator's docstring, its second change): in the player's own law
    tooltip only, after the movements and before the divider; its cheap gates outermost; level 1 from the Politics
    section's stored figures, with level 2's names under a side with no spender yet; level 2 behind FIRMS_ANY_LAW,
    every read of the hovered law behind its own gate. Each test reads the generator's output with the switch each
    way (FLAGS), so none depends on what the switch now says; GeneratedFileTest holds the committed file to it."""

    FLAGS = (True, False)

    @classmethod
    def setUpClass(cls):
        cls.lines = {flag: _generated(flag) for flag in cls.FLAGS}
        cls.blocks = {flag: _blocks(cls.lines[flag]) for flag in cls.FLAGS}

    def each(self):
        """(switch, output lines, firms blocks) for each value of the switch; each loop's body runs in a subTest."""
        return [(flag, self.lines[flag], self.blocks[flag]) for flag in self.FLAGS]

    def test_only_the_players_own_law_tooltip_has_it(self):
        self.assertEqual(gen.FIRMS_TYPES, ("FancyTooltip_Law",))
        for flag, lines, blocks in self.each():
            with self.subTest(FIRMS_ANY_LAW=flag):
                self.assertEqual(len(blocks), 1)
                start, end = gen.type_span(lines, "FancyTooltip_Law")
                at = next(i for i, line in enumerate(lines) if line.strip().startswith(gen.FIRMS_OPEN))
                self.assertTrue(start < at < end)

    def test_it_sits_after_the_movements_and_before_the_divider(self):
        for flag, lines, _blocks_ in self.each():
            with self.subTest(FIRMS_ANY_LAW=flag):
                start, end = gen.type_span(lines, "FancyTooltip_Law")
                body = [line.strip() for line in lines[start:end + 1]]
                opened = next(i for i, line in enumerate(body) if line.startswith(gen.FIRMS_OPEN))
                closed = next(i for i in range(opened, len(body)) if body[i] == gen.MOD_CLOSE)
                before = [line for line in body[:opened] if line]
                self.assertEqual(before[-3:], [gen.FIRMS_ANCHOR, "margin_left = 10", "}"])
                self.assertEqual(next(line for line in body[closed + 1:] if line), gen.FIRMS_AFTER)

    def test_the_cheap_gates_come_first(self):
        """The local player's own law, then the rule (the tab's gate), then each level's: every read of the player
        sits inside the first two, and every read of the hovered law (AddScope) inside level 2's own gate, which
        reads only whether some firm has a stance, or inside level 1's names gate, a side with no spender yet."""
        own = 'visible = "[Law.GetCountry.IsLocalPlayer]"'
        rule = f'visible = "[{gen.FIRMS_RULE}]"'
        shown = (f'visible = "[GreaterThan_CFixedPoint( {gen.FIRMS_LAW}.ScriptValue(\'te_pa_gen_tip_shown\'), '
                 "'(CFixedPoint)0' )]\"")
        level1 = f'visible = "[{gen.FIRMS_SIDES_OPEN}]"'
        level2 = f'visible = "[Not( {gen.FIRMS_SIDES_OPEN} )]"'
        unspent = {side: (f'visible = "[And( GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue(\'te_pa_pol_n_{side}\'), '
                          "'(CFixedPoint)0' ), Not( GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue("
                          f"'te_pa_pol_amt_{side}_1'), '(CFixedPoint)0' ) ) )]\"")
                   for side in ("for", "against")}
        for flag, _lines, blocks in self.each():
            with self.subTest(FIRMS_ANY_LAW=flag):
                block = blocks[0]
                self.assertEqual([line for line in block if line.startswith('visible = "')][:2], [own, rule])
                self.assertIn('datacontext = "[GetPlayer]"', block)
                hands = 0
                for line, around in zip(block, _containers(block)):
                    if "GetPlayer" in line or "Country." in line or "ScriptValue(" in line:
                        with self.subTest(line=line):
                            self.assertGreaterEqual(len(around), 1)
                            self.assertEqual(around[0], own)
                            if line not in (own, rule):
                                self.assertEqual(around[1], rule)
                    if "AddScope(" in line and line != shown:
                        hands += 1
                        with self.subTest(line=line):
                            if level2 in around:
                                self.assertIn(shown, around)
                            else:
                                self.assertIn(level1, around)
                                side = re.search(r"te_pa_lawtip_(for|against)_sgui", line).group(1)
                                self.assertIn(unspent[side], around)
                # level 2's two side gates, two names and two "and N more" gates, and level 1's two names: none
                # with the switch off
                self.assertEqual(hands, 8 if flag else 0)

    def test_every_line_sits_inside_a_levels_gate(self):
        """Whatever the block prints sits inside level 1's gate or level 2's, so neither level's lines show while
        the other's do, and nothing shows when neither is open."""
        gates = (f'visible = "[{gen.FIRMS_SIDES_OPEN}]"', f'visible = "[Not( {gen.FIRMS_SIDES_OPEN} )]"')
        for flag, _lines, blocks in self.each():
            with self.subTest(FIRMS_ANY_LAW=flag):
                block = blocks[0]
                printed = 0
                for line, around in zip(block, _containers(block)):
                    if line.startswith(("custom_tooltip_", "text = ")):
                        printed += 1
                        with self.subTest(line=line):
                            self.assertEqual(sum(gate in around for gate in gates), 1)
                self.assertGreater(printed, 10)

    def test_every_container_collapses(self):
        """Every flowcontainer of the block has ignoreinvisible = yes (a hidden child takes no room, so a hidden
        block leaves no blank line), and the block holds no widget of any other kind that could keep room."""
        for flag, _lines, blocks in self.each():
            with self.subTest(FIRMS_ANY_LAW=flag):
                block = blocks[0]
                kinds = {line.split(" = {")[0] for line in block if line.endswith("= {")}
                self.assertEqual(kinds, {"flowcontainer", "custom_tooltip_textbox"})
                containers = [i for i, line in enumerate(block) if line == "flowcontainer = {"]
                self.assertGreaterEqual(len(containers), 5)
                for i in containers:
                    with self.subTest(at=i):
                        children = _children(block, i)
                        self.assertIn("ignoreinvisible = yes", children)
                        self.assertTrue(any(line.startswith('visible = "') for line in children))

    def test_level_1_reads_the_politics_sections_figures(self):
        """The law being enacted, its sides open: the counts and money te_pa_pol_* store and the section's own lines
        for its three largest; under a side with no spender yet, level 2's names with the switch on (the law being
        enacted handed to script), the count alone with it off. Its "and N more" reads a stored figure
        (te_pa_tip_more_<side>), shown with the switch off only under named spenders."""
        widgets = pa_gui(ROOT)
        panel = widgets[widgets.index("type te_pa_politics_panel = "):]
        for flag in self.FLAGS:
            block = gen.firms_block(any_law=flag)
            level1 = block[:next((i for i, line in enumerate(block) if f"Not( {gen.FIRMS_SIDES_OPEN} )" in line),
                                 len(block))]
            joined = "\n".join(level1)
            self.assertIn(gen.FIRMS_SIDES_OPEN, joined)
            self.assertNotIn("te_pa_gen_tip", joined)
            for side in ("for", "against"):
                with self.subTest(FIRMS_ANY_LAW=flag, side=side):
                    for n in range(1, gen.FIRMS_NAMED + 1):
                        self.assertIn(f'text = "te_pa_pol_{side}_{n}"', joined)
                        self.assertIn(f"ScriptValue('te_pa_pol_amt_{side}_{n}')", joined)
                        # the very lines the Politics section shows
                        self.assertIn(f'text = "te_pa_pol_{side}_{n}"', panel)
                    self.assertIn(f'text = "te_pa_lawtip_enact_{side}"', joined)
                    # the money given openly, under the count, while there is some
                    given = [line.strip() for line in level1].index(f'text = "te_pa_lawtip_given_{side}"')
                    self.assertIn(f"ScriptValue('te_pa_pol_{side}')", level1[given - 1])
                    more = [line.strip() for line in level1].index(f'text = "te_pa_lawtip_enact_more_{side}"')
                    self.assertIn(f"ScriptValue('te_pa_tip_more_{side}')", level1[more - 1])
                    if not flag:
                        self.assertIn(f"ScriptValue('te_pa_pol_amt_{side}_1')", level1[more - 1])
                    names = f'text = "{gen._names(side)}"'
                    if flag:
                        at = [line.strip() for line in level1].index(names)
                        self.assertIn(f"Not( GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue('te_pa_pol_amt_{side}_1')",
                                      level1[at - 1])
                        self.assertIn(f"ScriptValue('te_pa_pol_n_{side}')", level1[at - 1])
                    else:
                        self.assertNotIn(names, joined)
            if not flag:
                self.assertNotIn("AddScope", joined)

    def test_the_fallback_switch(self):
        """FIRMS_ANY_LAW False is level 1 alone: no hovered law handed to script, no scripted GUI, level 1 kept;
        the block's default follows the switch, and the generator's output with it."""
        on, off = "\n".join(self.lines[True]), "\n".join(self.lines[False])
        for needle in ("Law.MakeScope", "te_pa_tip_law", "te_pa_gen_tip_", "te_pa_lawtip_for_sgui",
                       "te_pa_lawtip_against_sgui", 'text = "te_pa_lawtip_for"', f"Not( {gen.FIRMS_SIDES_OPEN} )"):
            with self.subTest(needle=needle):
                self.assertIn(needle, on)
                self.assertNotIn(needle, off)
        def widgets(any_law):
            return {line for line in gen.firms_block(any_law=any_law) if not line.strip().startswith("###")}
        # level 1's "and N more" alone differs: with the switch off it shows only under named spenders
        self.assertEqual({line.strip() for line in widgets(False) - widgets(True)}, {
            f"visible = \"[And( GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue('te_pa_pol_amt_{side}_1'), "
            f"'(CFixedPoint)0' ), GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue('te_pa_tip_more_{side}'), "
            "'(CFixedPoint)0' ) )]\"" for side in ("for", "against")})
        for flag in self.FLAGS:
            with self.subTest(FIRMS_ANY_LAW=flag), mock.patch.object(gen, "FIRMS_ANY_LAW", flag):
                self.assertEqual(gen.firms_block(), gen.firms_block(any_law=flag))
        # outside the block, the two outputs are the same file, but for the Enact button's tooltip, which the switch
        # off leaves vanilla's (EnactSummaryTest)
        on_lines = self.lines[True]
        for name in gen.ENACT_TYPES:
            start, end = gen.type_span(on_lines, name)
            # the type and the blank line before it
            on_lines = on_lines[:start - 1] + on_lines[end + 1:]
        self.assertEqual(_unmod(on_lines), _unmod(self.lines[False]))

    def test_its_keys_values_and_scripted_guis_exist(self):
        loc = _loc()
        values = {}
        for path in (ROOT / "common" / "script_values").glob("te_pa_*.txt"):
            values.update(dict.fromkeys(re.findall(r"(?m)^(\w+) = ", _read(path))))
        sguis = _sgui_blocks()
        for flag, _lines, blocks in self.each():
            with self.subTest(FIRMS_ANY_LAW=flag):
                block = "\n".join(blocks[0])
                for key in re.findall(r'text = "(\w+)"', block):
                    with self.subTest(key=key):
                        self.assertTrue(loc.get(key), key)
                for key in loc:
                    if key.startswith("te_pa_lawtip"):
                        block += "\n" + loc[key]
                for name in set(re.findall(r"ScriptValue\('(\w+)'\)", block)):
                    with self.subTest(value=name):
                        self.assertIn(name, values)
                for name in set(re.findall(r"GetScriptedGui\('(te_pa_lawtip_\w+_sgui)'\)", block)):
                    with self.subTest(sgui=name):
                        self.assertIn("saved_scopes = { te_pa_tip_law }", sguis[name])

    def test_the_side_lines(self):
        """Vanilla's endorsement style (play-test notes U6): the header vanilla's DATA_LAW_MOVEMENT_AND_AGITATORS_TITLE
        form (#title and a concept link in the loc, no default_format in the GUI), each side a "Label: value" line
        behind vanilla's @approves! / @disapproves! icon, both levels alike. Level 2's lines read the hovered law's
        counts and the names' line its firm's name and Market Power (the names' order), the label spliced; level 1's
        the stored counts, and the money its own line. American, #b-free, no [b]."""
        loc = _loc()
        for side, icon, label in (("for", "@approves!", "Firms in favor:"), ("against", "@disapproves!", "Firms opposed:")):
            with self.subTest(side=side):
                self.assertIn(f"{gen.FIRMS_LAW}.ScriptValue('te_pa_gen_tip_n_{side}')", loc[f"te_pa_lawtip_{side}"])
                self.assertIn(f"ScriptValue('te_pa_pol_n_{side}')", loc[f"te_pa_lawtip_enact_{side}"])
                self.assertIn(f"ScriptValue('te_pa_pol_{side}')", loc[f"te_pa_lawtip_given_{side}"])
                for key in (f"te_pa_lawtip_{side}", f"te_pa_lawtip_enact_{side}"):
                    self.assertTrue(loc[key].startswith(f"{icon} {label} #v ["), loc[key])
                    self.assertNotIn(",", loc[key].split("#v")[0])
                self.assertTrue(loc[f"te_pa_lawtip_given_{side}"].startswith("Money given openly: @money!#v ["))
        for key in ("te_pa_lawtip_name", "te_pa_lawtip_lead"):
            with self.subTest(key=key):
                self.assertIn("[THIS.GetCompany.GetNameNoFormatting]", loc[key])
                self.assertIn("$te_pa_aw_power$", loc[key])
                self.assertIn("THIS.ScriptValue('te_pa_tip_power_points')", loc[key])
        self.assertTrue(loc["te_pa_lawtip_lead"].startswith("Leading firm: "))
        self.assertEqual(loc["te_pa_lawtip_header"], "#title [Concept('concept_company','Firms')]:#!")
        self.assertNotIn('default_format = "#title"', gen._firms_heading())
        for key, value in loc.items():
            if key.startswith("te_pa_lawtip"):
                self.assertNotIn("[b]", value)
                self.assertNotIn("...", value)

    def test_and_n_more_is_computed_live(self):
        """A side longer than its names ends in "and N more": level 2 its live count less the names the walk prints
        (TIP_NAMED, the sgui's MAX and private_actors_config.LAW_TIP_NAMED), shown only above it; level 1 a stored
        figure, the count less the spenders named, or less the three level 2 names while none has spent."""
        sys.path.insert(0, str(ROOT / "scripts" / "generators"))
        import private_actors_config as cfg  # noqa: E402
        loc = _loc()
        self.assertEqual(gen.TIP_NAMED, cfg.LAW_TIP_NAMED)
        self.assertEqual(gen.FIRMS_NAMED, cfg.LAW_TIP_NAMED)
        sguis = _sgui_blocks()
        politics = _read(ROOT / "common" / "script_values" / "te_pa_politics_values.txt")
        for side in ("for", "against"):
            with self.subTest(side=side):
                self.assertIn(f"MAX = {gen.TIP_NAMED} ", sguis[f"te_pa_lawtip_{side}_sgui"])
                self.assertEqual(
                    loc[f"te_pa_lawtip_more_{side}"],
                    f"and #v [Subtract_CFixedPoint( {gen.FIRMS_LAW}.ScriptValue('te_pa_gen_tip_n_{side}'), "
                    f"'(CFixedPoint){gen.TIP_NAMED}' )|0]#! more")
                self.assertEqual(loc[f"te_pa_lawtip_enact_more_{side}"],
                                 f"and #v [Country.MakeScope.ScriptValue('te_pa_tip_more_{side}')|0]#! more")
                body = politics[politics.index(f"\nte_pa_tip_more_{side} = {{"):]
                body = body[:body.index("\n}") + 2]
                self.assertIn(f"value = te_pa_pol_n_{side}", body)
                self.assertIn(f"else = {{ subtract = {gen.TIP_NAMED} }}", body)
                self.assertIn("min = 0", body)
                # stored figures only: no pass over the companies
                self.assertNotRegex(body, r"(every|any|ordered)_company")
                block = self.blocks[True][0]
                at = block.index(f'text = "te_pa_lawtip_more_{side}"')
                self.assertEqual(block[at - 1], f"visible = \"[GreaterThan_CFixedPoint( {gen.FIRMS_LAW}.ScriptValue("
                                                f"'te_pa_gen_tip_n_{side}'), '(CFixedPoint){gen.TIP_NAMED}' )]\"")

    def test_it_does_not_repeat_the_laws_effects(self):
        """Since #2342 several laws carry modifier lines on firms' secrets and cartels (country_firm_secret_exposure_add,
        country_captured_regulator_exposure_add, country_cartel_ceiling_add), which the law's own effects text prints.
        The firms' lines say who stands where and what they have given, never what the law does to secrets or
        cartels, so the two never say the same thing twice."""
        loc = _loc()
        for key, value in loc.items():
            if key.startswith("te_pa_lawtip"):
                with self.subTest(key=key):
                    for word in ("secret", "exposure", "expos", "ceiling", "cartel", "regulator"):
                        self.assertNotIn(word, value.lower())

    def test_the_politics_sections_counts_agree_with_their_noun(self):
        """The Politics section's side lines say "1 firm", not "1 firms": the noun picked by the count, from two
        word keys, the line's figures written once."""
        loc = _loc()
        self.assertEqual((loc["te_pa_word_firm"], loc["te_pa_word_firms"]), ("firm", "firms"))
        for key, count in (("te_pa_pol_for", "te_pa_pol_n_for"), ("te_pa_pol_against", "te_pa_pol_n_against"),
                           ("te_pa_pol_pt_for", "te_pa_pol_pt_n_for"),
                           ("te_pa_pol_pt_against", "te_pa_pol_pt_n_against")):
            with self.subTest(key=key):
                self.assertIn(f"[SelectLocalization( EqualTo_CFixedPoint( Country.MakeScope.ScriptValue('{count}'), "
                              "'(CFixedPoint)1' ), 'te_pa_word_firm', 'te_pa_word_firms' )]", loc[key])
                self.assertNotRegex(loc[key], r"#! firms\b")


def _enact_blocks(lines):
    """Each `### MOD: Private Actors enact summary` block's lines, stripped, markers included."""
    out, current = [], None
    for line in lines:
        if line.strip().startswith(gen.ENACT_OPEN):
            current = []
        if current is not None:
            current.append(line.strip())
            if line.strip() == gen.MOD_CLOSE:
                out.append(current)
                current = None
    return out


class EnactSummaryTest(unittest.TestCase):
    """The Enact button's summary (play-test notes U6; the generator's docstring, its third change): vanilla's
    RegularTooltip_LawEnactment ends, after its movements, with how many of the player's firms stand for and against
    the law and the one with the most Market Power on each side; the detail is the law's own tooltip. The same cheap
    gates as the law tooltip's block, outermost; with FIRMS_ANY_LAW off nothing is redefined."""

    @classmethod
    def setUpClass(cls):
        cls.lines = _read(gen.OUT).split("\n")
        cls.blocks = _enact_blocks(cls.lines)

    def test_it_ends_the_enact_buttons_tooltip(self):
        self.assertEqual(gen.ENACT_TYPES, ("RegularTooltip_LawEnactment",))
        self.assertEqual(len(self.blocks), 1)
        start, end = gen.type_span(self.lines, "RegularTooltip_LawEnactment")
        body = [line.strip() for line in self.lines[start:end + 1]]
        opened = body.index(next(line for line in body if line.startswith(gen.ENACT_OPEN)))
        closed = next(i for i in range(opened, len(body)) if body[i] == gen.MOD_CLOSE)
        # after vanilla's movements, then the blockoverride's and the type's closing braces
        self.assertIn("Law.GetAffectedMovementsFromStartEnact", "\n".join(body[:opened]))
        self.assertEqual(body[closed + 1:], ["}", "}"])
        # the firms block of the law tooltip is not here, nor this summary there
        self.assertNotIn(gen.FIRMS_OPEN, "\n".join(body))
        start, end = gen.type_span(self.lines, "FancyTooltip_Law")
        self.assertNotIn(gen.ENACT_OPEN, "\n".join(self.lines[start:end + 1]))

    def test_the_cheap_gates_come_first(self):
        block = self.blocks[0]
        gates = [line for line in block if line.startswith('visible = "')]
        self.assertEqual(gates[:3], [
            'visible = "[Law.GetCountry.IsLocalPlayer]"',
            f'visible = "[{gen.FIRMS_RULE}]"',
            f"visible = \"[GreaterThan_CFixedPoint( {gen.FIRMS_LAW}.ScriptValue('te_pa_gen_tip_shown'), '(CFixedPoint)0' )]\""])
        self.assertEqual(gates[3:], [
            f"visible = \"[GreaterThan_CFixedPoint( {gen.FIRMS_LAW}.ScriptValue('te_pa_gen_tip_n_{side}'), '(CFixedPoint)0' )]\""
            for side in ("for", "against")])
        # everything printed, the blank line included, sits inside all three gates
        for line, around in zip(block, _containers(block)):
            if line.startswith(("custom_tooltip_", "text = ")):
                with self.subTest(line=line):
                    self.assertEqual(around[:3], gates[:3])

    def test_two_lines_a_side(self):
        """A side's count (the law tooltip's own level-2 line) and its leading firm (te_pa_lawtip_lead_<side>_sgui,
        the same walk with MAX = 1), nothing else: no money, no stored figure, no Country."""
        block = self.blocks[0]
        texts = [line for line in block if line.startswith("text = ")]
        self.assertEqual(texts, [t for side in ("for", "against") for t in (
            f'text = "te_pa_lawtip_{side}"', f'text = "{gen._names(side, "te_pa_lawtip_lead_{side}_sgui")}"')])
        self.assertEqual(block.count("custom_tooltip_newline = {}"), 1)
        joined = "\n".join(block)
        self.assertNotIn("Country.MakeScope", joined)
        self.assertNotIn("te_pa_pol_", joined)
        self.assertNotIn("datacontext", joined)
        kinds = {line.split(" = {")[0] for line in block if line.endswith("= {")}
        self.assertEqual(kinds, {"flowcontainer", "custom_tooltip_textbox"})
        for i, line in enumerate(block):
            if line == "flowcontainer = {":
                with self.subTest(at=i):
                    self.assertIn("ignoreinvisible = yes", _children(block, i))

    def test_its_keys_and_scripted_guis_exist(self):
        loc = _loc()
        sguis = _sgui_blocks()
        joined = "\n".join(self.blocks[0])
        for key in re.findall(r'text = "(\w+)"', joined):
            with self.subTest(key=key):
                self.assertTrue(loc.get(key), key)
        for name in set(re.findall(r"GetScriptedGui\('(te_pa_lawtip_\w+_sgui)'\)", joined)):
            with self.subTest(sgui=name):
                self.assertIn("saved_scopes = { te_pa_tip_law }", sguis[name])
                self.assertIn("MAX = 1 LINE = te_pa_lawtip_lead", sguis[name])

    def test_the_switch_off_leaves_vanilla_alone(self):
        off = _generated(False)
        self.assertEqual(_enact_blocks(off), [])
        with self.assertRaises(ValueError):
            gen.type_span(off, "RegularTooltip_LawEnactment")
        with mock.patch.object(gen, "FIRMS_ANY_LAW", False):
            self.assertEqual(gen.enact_block(), [])


class DriftTest(unittest.TestCase):
    """generated_gui() raises, naming what moved, when a vanilla patch moves
    the effects widgets, rather than writing a wrong file."""

    @classmethod
    def setUpClass(cls):
        cls.tooltips = _read(gen.FIXTURES / "custom_tooltip.gui")

    def _raises(self, old, new):
        self.assertEqual(self.tooltips.count(old), 1, old)
        with self.assertRaises(ValueError) as ctx:
            gen.generated_gui({"custom_tooltip.gui": self.tooltips.replace(old, new)})
        return str(ctx.exception)

    def test_a_widget_between_header_and_text_raises(self):
        old = ('\t\t\t\ttext = "DATA_LAW_EFFECTS_HEADER"\n\t\t\t}\n\n\t\t\tcustom_tooltip_textbox_with_empty_line = {\n'
               '\t\t\t\tvisible = "[Not(StringIsEmpty(Law.GetLawType.GetEffectDesc(GetPlayer.Self)))]"')
        new = old.replace("\t\t\t}\n\n", "\t\t\t}\n\n\t\t\twidget = { size = { 1 1 } }\n\n", 1)
        self.assertIn("FancyTooltip_Law", self._raises(old, new))

    def test_a_changed_country_raises(self):
        old = '\t\t\t\ttext = "[Law.GetLawType.GetEffectDesc(Country.Self)]"'
        self.assertIn("FancyTooltip_LawWithCountryContext",
                      self._raises(old, old.replace("Country.Self", "GetPlayer.Self")))

    def test_a_moved_movements_list_raises(self):
        old = "\t\t\tagitators_movements_endorsement_list = {\n\t\t\t\tmargin_left = 10\n\t\t\t}\n"
        self.assertIn("movements and agitators list", self._raises(old, ""))

    def test_a_moved_divider_raises(self):
        old = "\t\t\t\tmargin_left = 10\n\t\t\t}\n\n\t\t\ttooltip_divider = {}\n"
        self.assertIn("divider", self._raises(old, old.replace("tooltip_divider = {}", "widget = { size = { 1 1 } }")))

    def test_a_missing_type_raises(self):
        self.assertIn("FancyTooltip_LawWithCountryContext",
                      self._raises("\ttype FancyTooltip_LawWithCountryContext = ", "\ttype Renamed = "))

    def test_a_moved_enact_tooltip_raises(self):
        start = self.tooltips.index("\ttype RegularTooltip_LawEnactment = ")
        old = self.tooltips[start:self.tooltips.index('blockoverride "tooltip_content_after" {', start) + 41]
        self.assertIn("RegularTooltip_LawEnactment",
                      self._raises(old, old.replace('blockoverride "tooltip_content_after" {', 'blockoverride "x" {')))
        self.assertIn("RegularTooltip_LawEnactment",
                      self._raises("\ttype RegularTooltip_LawEnactment = ", "\ttype Renamed = "))


if __name__ == "__main__":
    unittest.main()
