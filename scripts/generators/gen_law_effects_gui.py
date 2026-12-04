"""Vanilla's law tooltips and change-law panel, with a taxation law's effects
text behind a hover.

For a law in lawgroup_taxation, LawType.GetEffectDesc lists the law's effects at
each of the five tax levels with the revenue each would raise, and the engine
prices the whole country's taxes for every level each time it builds that text.
Vanilla builds it three times a frame wherever a law's effects show (two
`visible` checks and the text itself): in the law tooltip
(custom_tooltip.gui's FancyTooltip_Law, and FancyTooltip_LawWithCountryContext
for another country's law) and twice in the change-law panel
(politics_panel_change_law.gui). Late in a game that held the frame rate near
4 fps while a tax law was hovered or open. The script profiler doesn't see it:
the cost is engine code inside the data function.

So at each of those four sites, vanilla's two widgets (the Effects header and
the text) go in a container hidden for a taxation law, and a taxation law shows
the header and one line instead, whose nested tooltip holds the text. The engine
builds a nested tooltip's text only while the player hovers it. Since 1.15 the
selected law in the change-law panel also has an All effects / Comparative
effects toggle, whose `visible` builds the text too, and a comparison with the
current law (GetDeltaEffectDesc), which prices the taxes at the current level:
there the toggle and the comparison go in the container as well (a vbox there, since
the toggle is an hbox and a flowcontainer can't hold one), and a taxation
law shows the toggle and the two headers with a line each
(te_law_tax_delta_effects for the comparison). Both facts were
checked in game on 2026-10-18 (scripting_best_practices.md, "Script
Performance"). Other laws keep vanilla's text. The line's loc is
te_law_tax_effects (te_law_tax_effects_country with another country's law).

The second change is Private Actors' (`### MOD: Private Actors firms`; the
owner asked: "Is it feasible/possible to inject into the law enactment tooltip
such that private actor's opinions on passing laws shows there?";
private_actors.md § Politics at Home, "The law tooltip"): in
FancyTooltip_Law, after vanilla's movements and agitators, a Firms block that
says which of the player's firms stand for and against the law, by what it does
to them (te_pa_gen_stance_<law>). Since the play-test notes of 2026-12-03 (U6;
the owner: "Law enactment tooltips could use formatting to match others") it
reads as vanilla's endorsement blocks beside it: the header is vanilla's
(a blank line, then "#title Firms:#!" with the concept link in the loc, as
DATA_LAW_MOVEMENT_AND_AGITATORS_TITLE), each side a "Label: value" line at
margin 10 behind vanilla's @approves! / @disapproves! icons (the colors of
DATA_LAW_TOOLTIP_SUPPORTED and the movement list's overlays), its entries at
margin 20, and a side longer than its names ends in "and N more", computed
live. Only for the local player's own law, with the
Private Actors rule on (the tab's gate, te_window_private_actors_tab_sgui, so it
goes the day the rule is switched off), and only while some firm has a stance
on it; hidden whole otherwise, so the tooltip is vanilla's. Two levels, each in
a container whose cheap `visible` comes first:
  1. The law being enacted, once its sides are open (te_pa_tip_sides_shown):
     the Politics section's stored figures, the counts for and against, what
     each side has put in openly and its three largest by that money (the
     section's own te_pa_pol_<side>_<n> lines, with the player as `Country`).
     Most firms never spend, so under a side with no spender yet the block
     names level 2's three instead (FIRMS_ANY_LAW; with it off, that side shows
     its count alone).
  2. Any other law (FIRMS_ANY_LAW), and the law being enacted before its sides
     open: the hovered law handed to script as scope:te_pa_tip_law
     (AddScope( 'te_pa_tip_law', Law.MakeScope ), the market panel's form for a
     script value; seen to arrive as a law in game, play-test item 273), read
     by gen_private_actors.py's te_pa_gen_tip_*: the gate (te_pa_gen_tip_shown),
     each side's count, and its names (ExecuteTooltip of
     te_pa_lawtip_<side>_sgui), the three with the most Market Power. The trade
     policy in force shows nothing: a firm's stance on a trade policy is on the
     move to it, 0 for the one in force.
The cost each frame the tooltip is open. Level 2 on a covered law with more
than three firms on each side is eleven passes over the player's companies (the
gate's any_company; for each side four every_company, its container's gate, its
count line and its "and N more" line's gate and text, and one ordered_company
for its names), each behind its own ladder of one comparison a covered law on
the law's type (51 covered laws in November 2026). An uncovered law, with the
rule on, still runs the gate's ladder, with no pass. Level 1 reads stored
variables (its "and N more" too, te_pa_tip_more_<side>), and under a side with
no spender one ordered pass and its ladder. No pass walks another country. No gate on the
law's group goes before the ladder: the GUI's `Or` is only ever written with two
arguments, in vanilla and the mod, so it would be eleven nested `Or`s over
twelve Law.GetGroup.GetKey comparisons, every frame for every law, to save one
ladder of cheap comparisons on an uncovered group, and a second list of groups to keep
in step with private_actors_config.LAW_TABLE.
Falling back to level 1 alone is FIRMS_ANY_LAW = False and a rerun (then
organize_loc.py, which files the level-2 keys as unused). The change-law
panel's selected law gets no block: its body is built every frame the panel is
open, and hovering any law in it opens this tooltip.

The third change is the Enact button's summary (`### MOD: Private Actors enact
summary`; U6, the owner: "Enact button tooltip and similar could use it added as
well"): vanilla's RegularTooltip_LawEnactment, the tooltip of every Enact button
(the change-law panel's, and law_enactment_controls' in politics_panel_types.gui,
which the interest group panel's list of laws shows; _controls2 too, unused in
1.15.3), ends
after its movements with the two side lines of level 2 ("Firms in favor: N",
"Firms opposed: N") and under each the one firm with the most Market Power
(te_pa_lawtip_lead_<side>_sgui, the same walk with MAX = 1); the names and the
money are the law's own tooltip's. The same gates: the local player's own law,
the rule, some firm with a stance. An Enact button's law is never the one being
enacted, so the summary always reads the hovered law (level 2's readers), and
with FIRMS_ANY_LAW off the type is not redefined at all. Seven passes over the
player's companies each frame the tooltip is open, as level 2 was before the
"and N more" lines. Why a redefinition: GUI types take no INJECT, and the
tooltip's only hooks at an Enact button are TooltipWidgetType's
"tooltip_content_before" (above the tooltip's own header) and "instruction_text"
(one textbox's properties: no per-line gates, no walk of its own), and the
button sits in three vanilla types, two of them in politics_panel_types.gui,
which the mod does not otherwise override.

Run after a vanilla patch, with both fixtures replaced by the new vanilla files
(test_fixtures/vanilla_gui/custom_tooltip.gui, politics_panel_change_law.gui):
    python3 scripts/generators/gen_law_effects_gui.py
It writes gui/00_te_law_effects.gui; never hand-edit it. The five types are
redefined from that file, and the mod's definition wins (gui_modding_guide.md
gotcha #30). Every change is in a `### MOD: ` block (MOD_OPENERS), and the
vanilla lines between the blocks are vanilla's, re-indented.
"""
from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "test_fixtures" / "vanilla_gui"
OUT = ROOT / "gui" / "00_te_law_effects.gui"

MOD_OPEN = "### MOD: Tax law effects"
FIRMS_OPEN = "### MOD: Private Actors firms"
ENACT_OPEN = "### MOD: Private Actors enact summary"
MOD_OPENERS = (MOD_OPEN, FIRMS_OPEN, ENACT_OPEN)
MOD_CLOSE = "### END MOD ###"

# The Private Actors firms block (the docstring's second change). FIRMS_ANY_LAW False drops every read that hands
# the hovered law to script: level 2, level 1's names under a side with no spender yet (that side then shows its
# count alone), and the Enact button's summary (the third change), whose law is never the one being enacted. Level 1
# stays, the law being enacted from the Politics section's stored figures.
FIRMS_ANY_LAW = True
FIRMS_TYPES = ("FancyTooltip_Law",)
FIRMS_ANCHOR = "agitators_movements_endorsement_list = {"
FIRMS_AFTER = "tooltip_divider = {}"
FIRMS_RULE = "GetScriptedGui('te_window_private_actors_tab_sgui').IsShown( GuiScope.SetRoot( GetPlayer.MakeScope ).End )"
FIRMS_LAW = "GuiScope.SetRoot( GetPlayer.MakeScope ).AddScope( 'te_pa_tip_law', Law.MakeScope )"
FIRMS_SIDES_OPEN = ("And( Law.IsBeingEnacted, GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue('te_pa_tip_sides_shown'),"
                    " '(CFixedPoint)0' ) )")
FIRMS_NAMED = 3  # te_pa_pol_<side>_1..3, the Politics section's three largest a side
# Level 2's names a side: te_pa_lawtip_<side>_sgui's MAX, private_actors_config.LAW_TIP_NAMED (a test holds the
# three equal). Its "and N more" line subtracts it from the side's count.
TIP_NAMED = 3
# The side lines' and the entries' indents, as vanilla's endorsement list (margin_left 10) under its header.
SIDE_MARGIN = 10
ENTRY_MARGIN = 20

# The Enact button's summary (the docstring's third change): vanilla's RegularTooltip_LawEnactment, the tooltip of
# every Enact button (the change-law panel's, and law_enactment_controls' in politics_panel_types.gui, the interest
# group panel's list of laws), with a block at the end of its content, after the movements.
ENACT_TYPES = ("RegularTooltip_LawEnactment",)
ENACT_FIXTURE = "custom_tooltip.gui"
ENACT_BLOCK = 'blockoverride "tooltip_content_after" {'


def _above_zero(value):
    return f"GreaterThan_CFixedPoint( {value}, '(CFixedPoint)0' )"


def _country_value(name):
    return f"Country.MakeScope.ScriptValue('{name}')"


def _law_value(name):
    return f"{FIRMS_LAW}.ScriptValue('{name}')"


def _firms_heading():
    """Vanilla's endorsement header: a blank line, then a textbox whose loc carries #title and the concept link
    (DATA_LAW_MOVEMENT_AND_AGITATORS_TITLE's form)."""
    return [
        "custom_tooltip_newline = {}",
        "",
        "custom_tooltip_textbox = {",
        '\ttext = "te_pa_lawtip_header"',
        "}",
    ]


def _container(visible, body, comment=None):
    lines = [f"### {line}" for line in comment or []]
    lines += ["flowcontainer = {", "\tdirection = vertical", "\tignoreinvisible = yes", f'\tvisible = "[{visible}]"']
    lines += [f"\t{line}" if line else "" for line in body]
    return lines + ["}"]


def _textbox(text, margin, visible=None):
    lines = ["custom_tooltip_textbox = {"]
    if margin:
        lines.append(f"\tmargin_left = {margin}")
    if visible:
        lines.append(f'\tvisible = "[{visible}]"')
    return lines + [f'\ttext = "{text}"', "}"]


def _names(side, sgui="te_pa_lawtip_{side}_sgui"):
    """The textbox text that prints a scripted GUI's walk for a side, the hovered law handed to script: level 2's
    names (te_pa_lawtip_<side>_sgui), or the Enact button's leading firm (te_pa_lawtip_lead_<side>_sgui)."""
    return f"[GetScriptedGui('{sgui.format(side=side)}').ExecuteTooltip( {FIRMS_LAW}.End )]"


def firms_block(any_law=None):
    """The Private Actors firms block's lines, indented from 0 (its MOD markers included)."""
    any_law = FIRMS_ANY_LAW if any_law is None else any_law
    level1 = _firms_heading()
    for side in ("for", "against"):
        named = _textbox(f"te_pa_lawtip_given_{side}", ENTRY_MARGIN, _above_zero(_country_value(f"te_pa_pol_{side}")))
        for n in range(1, FIRMS_NAMED + 1):
            named += _textbox(f"te_pa_pol_{side}_{n}", ENTRY_MARGIN,
                              _above_zero(_country_value(f"te_pa_pol_amt_{side}_{n}")))
        spent = _above_zero(_country_value(f"te_pa_pol_amt_{side}_1"))
        if any_law:
            # no spender on the side yet: level 2's names, the law being enacted handed to script
            named += _textbox(_names(side), ENTRY_MARGIN,
                              f"And( {_above_zero(_country_value(f'te_pa_pol_n_{side}'))}, Not( {spent} ) )")
        more = _above_zero(_country_value(f"te_pa_tip_more_{side}"))
        # with FIRMS_ANY_LAW off, a side with no spender names no one, so its count says it all
        named += _textbox(f"te_pa_lawtip_enact_more_{side}", ENTRY_MARGIN, more if any_law else f"And( {spent}, {more} )")
        level1 += [""] + _container(
            f"Or( {_above_zero(_country_value(f'te_pa_pol_n_{side}'))}, {_above_zero(_country_value(f'te_pa_pol_{side}'))} )",
            _textbox(f"te_pa_lawtip_enact_{side}", SIDE_MARGIN) + named)
    level1_note = [
        "Level 1: the law being enacted, its sides open: the Politics section's stored figures (the counts, the",
        "money put in openly, its three largest by it, and how many more: te_pa_tip_more_<side>)."]
    level1_note += ([
        "Under a side with no spender yet, level 2's names (one ordered pass over the player's companies and its",
        "ladder)."] if any_law else ["A side with no spender yet shows its count alone; nothing is computed here."])
    body = [""] + _container(FIRMS_SIDES_OPEN, level1, level1_note)
    if any_law:
        level2 = _firms_heading()
        for side in ("for", "against"):
            count = _law_value(f"te_pa_gen_tip_n_{side}")
            level2 += [""] + _container(_above_zero(count), (
                _textbox(f"te_pa_lawtip_{side}", SIDE_MARGIN) + _textbox(_names(side), ENTRY_MARGIN)
                + _textbox(f"te_pa_lawtip_more_{side}", ENTRY_MARGIN,
                           f"GreaterThan_CFixedPoint( {count}, '(CFixedPoint){TIP_NAMED}' )")))
        body += [""] + _container(f"Not( {FIRMS_SIDES_OPEN} )", _container(
            _above_zero(_law_value("te_pa_gen_tip_shown")), level2), [
            "Level 2 (FIRMS_ANY_LAW): any other law, and the law being enacted before its sides open: the hovered",
            "law handed to script (seen in game: play-test item 273). Each frame: the gate's one pass over the",
            "player's companies, then for a side its gate, its count line, its names (one ordered pass) and its",
            "\"and N more\" line's gate and text, eleven at most, each behind a ladder of one comparison a covered law",
            "on its type (an uncovered law: one ladder)."])
    inner = _container(FIRMS_RULE, ['datacontext = "[GetPlayer]"'] + body, [
        "The Private Actors rule on (the tab's gate), with the player as Country for the Politics section's lines."])
    outer = _container("Law.GetCountry.IsLocalPlayer", inner)
    return [
        f"{FIRMS_OPEN}: which of the player's firms stand for and against the law, by what it does to them",
        "### (te_pa_gen_stance_<law>), in vanilla's endorsement style; only for the local player's own law, and hidden",
        "### whole unless some firm has a stance on it. Why and how: scripts/generators/gen_law_effects_gui.py.",
    ] + outer + [MOD_CLOSE]


def enact_block():
    """The Enact button's summary (the docstring's third change), indented from 0 (its MOD markers included): for
    each side its count and the one firm on it with the most Market Power. Empty with FIRMS_ANY_LAW off."""
    if not FIRMS_ANY_LAW:
        return []
    body = ["custom_tooltip_newline = {}"]
    for side in ("for", "against"):
        body += [""] + _container(_above_zero(_law_value(f"te_pa_gen_tip_n_{side}")), (
            _textbox(f"te_pa_lawtip_{side}", None)
            + _textbox(_names(side, "te_pa_lawtip_lead_{side}_sgui"), SIDE_MARGIN)))
    gated = _container(_above_zero(_law_value("te_pa_gen_tip_shown")), body, [
        "Some firm has a stance on the law (the hovered law handed to script, as the law tooltip's level 2). Each",
        "frame: the gate's one pass over the player's companies, then for a side its gate, its count line and its",
        "leading firm (one ordered pass), seven at most."])
    inner = _container(FIRMS_RULE, gated, ["The Private Actors rule on (the tab's gate)."])
    return [
        f"{ENACT_OPEN}: how many of the player's firms stand for and against the law, and the one with",
        "### the most Market Power on each side; the detail is the law's own tooltip (its Private Actors firms block).",
        "### Only for the local player's own law, and hidden whole unless some firm has a stance on it. Why and how:",
        "### scripts/generators/gen_law_effects_gui.py.",
    ] + _container("Law.GetCountry.IsLocalPlayer", inner) + [MOD_CLOSE]


def add_enact(body, name):
    """One vanilla type with the Enact button's summary at the end of its tooltip_content_after, after the
    movements. Raises, naming what moved, if vanilla's type no longer has that block."""
    opens = [i for i, line in enumerate(body) if line.strip() == ENACT_BLOCK]
    if len(opens) != 1:
        raise ValueError(f"vanilla's {name} no longer has one {ENACT_BLOCK}: update gen_law_effects_gui.py")
    depth = 0
    for end in range(opens[0], len(body)):
        depth += body[end].count("{") - body[end].count("}")
        if depth == 0:
            break
    else:
        raise ValueError(f"vanilla's {name}: its {ENACT_BLOCK} never closes")
    if body[end].strip() != "}":
        raise ValueError(f"vanilla's {name}: its {ENACT_BLOCK} no longer closes on a line of its own")
    indent = body[opens[0]][:len(body[opens[0]]) - len(body[opens[0]].lstrip())] + "\t"
    # no blank line of its own before the block, so the vanilla lines around it stay vanilla's
    return body[:end] + [indent + line if line.strip() else "" for line in enact_block()] + body[end:]


def add_firms(body, name):
    """One vanilla type with the firms block after its movements and agitators list, before the divider over the
    law's description. Raises, naming what moved, if vanilla's list isn't where it was."""
    starts = [i for i, line in enumerate(body) if line.strip() == FIRMS_ANCHOR]
    if len(starts) != 1:
        raise ValueError(f"vanilla's {name} moved its movements and agitators list: update gen_law_effects_gui.py")
    start, end = _widget_span(body, starts[0] + 1)
    following = next((line.strip() for line in body[end + 1:] if line.strip()), "")
    if following != FIRMS_AFTER:
        raise ValueError(f"vanilla's {name} no longer has its divider after the movements and agitators list: "
                         "update gen_law_effects_gui.py")
    indent = body[start][:len(body[start]) - len(body[start].lstrip())]
    block = [indent + line if line.strip() else "" for line in firms_block()]
    # vanilla's blank line between the list and the divider goes before the block, so the vanilla lines around it
    # stay vanilla's
    rest = body[end + 1:]
    if rest and not rest[0].strip():
        rest = rest[1:]
    return body[:end + 1] + [""] + block + rest
HEADER = "AUTO-GENERATED by scripts/generators/gen_law_effects_gui.py; do not edit manually."

IS_TAX = "EqualTo_string(Law.GetGroup.GetKey, 'lawgroup_taxation')"

# (fixture, the types redefined from it, as (type, the country vanilla gives
# GetEffectDesc, the key of the line that replaces the text, the key of the line
# that replaces the comparison's text or None for a type without one))
SOURCES = (
    ("custom_tooltip.gui", "te_law_effects_tooltips", (
        ("FancyTooltip_Law", "GetPlayer.Self", "te_law_tax_effects", None),
        ("FancyTooltip_LawWithCountryContext", "Country.Self", "te_law_tax_effects_country", None),
    )),
    ("politics_panel_change_law.gui", "te_law_effects_change_law", (
        ("politics_panel_change_law", "GetPlayer.Self", "te_law_tax_effects", None),
        ("selected_or_enacting_law_content", "GetPlayer.Self", "te_law_tax_effects", "te_law_tax_delta_effects"),
    )),
)


def _effect_desc(country):
    return f"Law.GetLawType.GetEffectDesc({country})"


def _delta_desc(country):
    return f"Law.GetLawType.GetDeltaEffectDesc({country})"


# A `visible` test that builds a costly text: it becomes the taxation test.
COSTLY = re.compile(r"Not\(StringIsEmpty\(Law\.GetLawType\.Get(?:Delta)?EffectDesc\([\w.]+\)\)\)")


def _through(span):
    """A (first, last) line span as slice bounds."""
    return span[0], span[1] + 1


def type_span(lines, name):
    """The first and last line of `type <name> = ...` in a vanilla file."""
    start = next((i for i, line in enumerate(lines) if line.strip().startswith(f"type {name} = ")), None)
    if start is None:
        raise ValueError(f"vanilla has no `type {name} = `: update gen_law_effects_gui.py")
    depth = 0
    for i in range(start, len(lines)):
        depth += lines[i].count("{") - lines[i].count("}")
        if depth == 0:
            return start, i
    raise ValueError(f"vanilla's {name} never closes")


def _widget_span(lines, i):
    """The widget (`name = {` ... `}`) that holds line i."""
    indent = len(lines[i]) - len(lines[i].lstrip("\t"))
    start = next(j for j in range(i, -1, -1)
                 if lines[j].rstrip().endswith("{") and len(lines[j]) - len(lines[j].lstrip("\t")) == indent - 1)
    depth = 0
    for end in range(start, len(lines)):
        depth += lines[end].count("{") - lines[end].count("}")
        if depth == 0:
            return start, end
    raise ValueError(f"the widget at line {start + 1} never closes")


def _tax_copy(lines, country, link, delta_link, what):
    """A copy of vanilla's widget for a taxation law: each `visible` with its
    costly test replaced by the taxation test, the effects text by its link
    line. Raises if a costly call is left."""
    out = []
    for line in lines:
        stripped = line.strip()
        indent = line[:len(line) - len(line.lstrip())]
        if stripped == f'text = "[{_effect_desc(country)}]"':
            line = f'{indent}text = "{link}"'
        elif stripped == f'text = "[{_delta_desc(country)}]"':
            line = f'{indent}text = "{delta_link}"'
        elif stripped.startswith("visible = ") and "EffectDesc(" in line:
            line = COSTLY.sub(IS_TAX, line).replace(f"Or({IS_TAX}, {IS_TAX})", IS_TAX)
        if "EffectDesc(" in line:
            raise ValueError(f"{what}: `{stripped}` still builds the effects text for a taxation law")
        out.append(line)
    return out


def redefine(body, name, country, link, delta_link=None):
    """One vanilla type with its effects widgets hidden for a taxation law,
    which shows the same widgets with the link line instead of the text.

    Two shapes: the effects header and text (the tooltips; the change-law
    panel's law list), or, since 1.15, the selected law's view toggle (All
    effects / Comparative effects) above the header and text and the
    comparison's header and text below. The comparison prices the country's
    taxes too (at the current level), so it is behind a hover as well. Raises,
    naming what moved, if vanilla's widgets aren't where they were."""
    def moved(what):
        return ValueError(f"vanilla's {name} moved {what}: update gen_law_effects_gui.py")

    calls = [i for i, line in enumerate(body) if "GetEffectDesc(" in line]
    deltas = [i for i, line in enumerate(body) if "GetDeltaEffectDesc(" in line]
    if any(_effect_desc(country) not in body[i] for i in calls) or any(_delta_desc(country) not in body[i]
                                                                        for i in deltas):
        raise moved(f"its effects text (a call no longer reads {country})")
    if len(calls) == 3 and not deltas:
        widgets = [_widget_span(body, calls[0]), _widget_span(body, calls[1])]
        if _widget_span(body, calls[2]) != widgets[1]:
            raise moved("its effects text (the header and the text are no longer two widgets)")
        headers = {0: "DATA_LAW_EFFECTS_HEADER"}
    elif len(calls) == 4 and len(deltas) == 4 and deltas[0] == calls[0]:
        widgets = [_widget_span(body, calls[0]), _widget_span(body, calls[1]), _widget_span(body, calls[2]),
                   _widget_span(body, deltas[1]), _widget_span(body, deltas[2])]
        if _widget_span(body, calls[3]) != widgets[2] or _widget_span(body, deltas[3]) != widgets[4]:
            raise moved("its effects text (a header and its text are no longer two widgets)")
        headers = {1: "DATA_LAW_EFFECTS_HEADER", 3: "DATA_LAW_DELTA_EFFECTS_HEADER"}
        if delta_link is None:
            raise moved("its effects text (it has a comparison view, and no line was given for it)")
    else:
        raise moved(f"its effects text (expected three {_effect_desc(country)} calls, or four with the "
                    f"comparison's, found {len(calls)} and {len(deltas)})")
    if len(set(widgets)) != len(widgets) or any(a[1] >= b[0] for a, b in zip(widgets, widgets[1:])):
        raise moved("its effects text (the widgets are no longer separate and in order)")
    for a, b in zip(widgets, widgets[1:]):
        if any(body[k].strip() and not body[k].strip().startswith("#") for k in range(a[1] + 1, b[0])):
            raise moved("its effects text (something now sits between its widgets)")
    for k, key in headers.items():
        if f'text = "{key}"' not in [line.strip() for line in body[widgets[k][0]:widgets[k][1] + 1]]:
            raise moved(f"its effects header (no {key})")
    copies = []
    for start, end in widgets:
        copies += _tax_copy(body[start:end + 1], country, link, delta_link, f"{name}'s effects") + [""]
    first, last = widgets[0][0], widgets[-1][1]
    indent = body[first][:len(body[first]) - len(body[first].lstrip())]
    if len(widgets) == 2:
        what = "header and text"
        shown = ["a taxation law shows the header and one line, whose hover holds the",
                 f"text ({link}), built only while the player hovers it"]
        wrapper = [
            f"{indent}### frame, so vanilla's {what} go in a container hidden for one",
            f"{indent}flowcontainer = {{",
            f"{indent}\tdirection = vertical",
        ]
    else:
        what = "view toggle, headers and texts"
        shown = ["a taxation law shows the toggle and the headers, and a line for each text whose",
                 f"hover holds it ({link}, {delta_link}), built only while the player hovers it"]
        # The toggle is an hbox, and a flowcontainer can't have an hbox/vbox as a direct child:
        # building it overflowed the stack and crashed the game (gui_modding_guide.md gotcha #48).
        wrapper = [
            f"{indent}### frame, so vanilla's {what} go in a vbox hidden for one. Not a",
            f"{indent}### flowcontainer: it can't hold the toggle's hbox, and building that overflowed the stack (2026-11-05)",
            f"{indent}vbox = {{",
        ]

    out = body[:first]
    out += [f"{indent}{MOD_OPEN}: a taxation law's effects text prices its revenue at every tax level each"]
    out += wrapper
    out += [
        f'{indent}\tvisible = "[Not({IS_TAX})]"',
        f"{indent}{MOD_CLOSE}",
    ]
    out += ["\t" + line if line.strip() else line for line in body[first:last + 1]]
    out += [
        f"{indent}{MOD_OPEN}: {shown[0]}",
        f"{indent}### {shown[1]}",
        f"{indent}}}",
        "",
    ] + copies[:-1] + [f"{indent}{MOD_CLOSE}"]
    return out + body[last + 1:]


def generated_gui(fixture_texts=None):
    """gui/00_te_law_effects.gui, as text without a BOM. fixture_texts maps a
    fixture's name to its text, for the tests' drift checks."""
    head, blocks = [], []
    for fixture, block, types in SOURCES:
        if fixture_texts and fixture in fixture_texts:
            text = fixture_texts[fixture]
        else:
            text = (FIXTURES / fixture).read_text(encoding="utf-8-sig")
        lines = text.split("\n")
        constants = {m.group(1): line for line in lines if (m := re.match(r"(@\w+)\s*=", line))}
        out = []
        redefined = [(name, redefine(lines[slice(*_through(type_span(lines, name)))], name, country, link, delta_link))
                     for name, country, link, delta_link in types]
        if fixture == ENACT_FIXTURE and FIRMS_ANY_LAW:
            # with FIRMS_ANY_LAW off the summary has nothing to show, and vanilla's type is left alone
            redefined += [(name, add_enact(lines[slice(*_through(type_span(lines, name)))], name))
                          for name in ENACT_TYPES]
        for name, body in redefined:
            if name in FIRMS_TYPES:
                body = add_firms(body, name)
            for used in sorted(set(re.findall(r"@\w+", "\n".join(body)))):
                if used not in constants:
                    raise ValueError(f"vanilla's {name} uses {used}, which {fixture} doesn't define")
                if constants[used] not in head:
                    head.append(constants[used])
            out += body + [""]
        blocks += [f"types {block}", "{"] + out[:-1] + ["}", ""]
    parts = [
        f"### {HEADER}",
        "### Vanilla's law tooltips and Enact button tooltip (gui/custom_tooltip.gui) and change-law panel",
        "### (gui/politics_panel_change_law.gui), redefined from this file (gui_modding_guide.md",
        "### gotcha #30). Copied from test_fixtures/vanilla_gui/; only the `### MOD: Tax law effects`,",
        "### `### MOD: Private Actors firms` and `### MOD: Private Actors enact summary` blocks differ.",
        "### Why: scripts/generators/gen_law_effects_gui.py.",
        "",
    ] + head + [""] + blocks
    return "\n".join(parts)


def main():
    OUT.write_text("﻿" + generated_gui(), encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
