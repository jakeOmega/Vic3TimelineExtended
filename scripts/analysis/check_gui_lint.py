#!/usr/bin/env python3
"""Offline lint for .gui edits, for GUI work done without the game.

The engine checks a .gui file only when it loads it, and it says little when
something is wrong: a misspelt property is ignored, a missing loc key shows as
a raw key, an unknown texture draws magenta. This lint catches what can be
checked from the repository alone, before a play-test.

    python3 scripts/analysis/check_gui_lint.py [--base origin/main] [files...]

With no files, it lints every gui/**/*.gui that differs from --base, plus
untracked ones. Run it from the checkout (or worktree) being linted.

ERROR (exit 1):
  - no UTF-8 BOM; unbalanced braces, quotes, [ ] or ( )
  - a type definition with a second '=' (type x = base = {)
  - unquoted GUI expressions inside brace-vector size/position components
  - a bare loc key (text/tooltip = "key", or a quoted key argument of Localize,
    SelectLocalization, AddLocalizationIf, AddTextIf) in neither the mod's
    English loc nor vanilla's (vanilla_parsed/localization_english.json)
  - GetScriptedGui('x') with no scripted GUI x; GetPlayerJournalEntry('x') with
    no journal entry x; Concept('x', ..) or [concept_x] with no concept x;
    Glossary('x', ..) or [glossary_x] with no 1.15 glossary entry x
  - margin / margin_<side> directly on a plain widget or icon, which the engine
    does not handle (a WARN when the same line is already on --base)
  - an hbox or vbox directly inside a flowcontainer, which crashed the game
    (stack overflow) when the law panel built one; test_check_gui_lint.py
    also checks every .gui in the repository for it, so CI gates it
  - a movement read out of a variable (Var('x') or GetGlobalVariable('x'))
    chained to one of its promotes or an Access* step, in a .gui expression or
    an added loc value: it is const, and the engine refused
    ...GetPoliticalMovement.GetCountry there at load ("requires non const
    promote"); test_check_gui_lint.py checks every .gui and English loc file
  - an added loc value a customizable_localization entry picks (directly, or
    through a $key$ splice or a quoted key) that roots an expression in a data
    context its GetCustom calls are not all made directly on (Country. in an
    entry called on ScriptContainer, or as JournalEntry.GetCountry.GetCustom
    or GetPlayer.GetCustom): the game logs "New data types does not contain a
    'Country' data context" at every draw (a WARN for one already on --base;
    test_check_gui_lint.py checks every English loc value)
  - a tooltip's key, or a key SelectLocalization picks for a text, in an item
    of a script list (datamodel = "[...GetList('x')]") that reads a data
    context the item does not set (Country., State., JournalEntry.): the same
    four log lines a draw. Every .gui is read, whatever files are named; the
    rules are in gui_item_context.py (test_check_gui_lint.py, over the mod)
WARN:
  - "unproven": a widget type, property, blockoverride name, data function,
    .Method or texture path that no .gui on --base uses and no .gui here
    defines. Not necessarily wrong, but nothing in the mod has shown it works
    in game; prefer a proven equivalent, or check it in game.
  - ScriptValue('x') with no script value x in the mod or vanilla
  - a collapse flag (GetVariableSystem.Toggle, unless only non-visible
    properties such as alpha read it) whose name does not say its default
    (_open: collapsed until opened; _closed: open until closed), or whose
    Exists() tests disagree with that default (gui_style_guide.md rule 7)
  - an added loc value that starts or ends with a literal \\n (rule 8), outside
    te_unused_l_english.yml
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(os.path.dirname(HERE)), HERE]
import gui_item_context  # noqa: E402
import gui_tree  # noqa: E402
from gui_reference_audit import defined_names  # noqa: E402

IDENT_BRACE = re.compile(r"\b([A-Za-z_]\w*)\s*=\s*\{")
IDENT_PROP = re.compile(r"\b([A-Za-z_]\w*)[ \t]*=[ \t]*(?![ \t{])")
BLOCKOVERRIDE = re.compile(r'blockoverride\s+"(\w+)"')
BLOCKDEF = re.compile(r'\bblock\s+"(\w+)"')
TYPEDEF = re.compile(r"\btype\s+(\w+)\s*=\s*\w+")
TEXTURE = re.compile(r'"((?:gfx|fonts)/[^"\]\[]+?\.(?:dds|png|tga))"', re.I)
FUNC = re.compile(r"(?<![.\w])([A-Za-z_]\w*)\s*\(")
METHOD = re.compile(r"\.([A-Za-z_]\w*)")
# A loc line: key, version, quoted value, and an optional trailing comment (the
# `# REVIEWED ... (long_tooltip)` exemption sits there), which is not the value.
LOC_LINE = re.compile(r'^\s*([\w.\-]+):\d*\s*"(.*?)"\s*(?:#[^"]*)?$')
LOC_CALL = re.compile(r"\b(Localize|SelectLocalization|AddLocalizationIf|AddTextIf)\(")
BARE_KEY = re.compile(r'\b(?:text|tooltip|raw_text|raw_tooltip)\s*=\s*"([A-Za-z][\w.\-]*)"')
ALWAYS_KNOWN = {"types", "template", "blockoverride", "block", "state", "on_start", "on_finish"}
# The global names the 1.15 data-types dump lists only as a "Global promote" (no
# "Global function" form) that take arguments. As a function's argument the
# engine looks for a function of that name, logs "Could not find data system
# function", and drops the whole callback or binding. Ending the chain with
# .AccessSelf doesn't help for the const Get* ones: "Invalid promote
# 'GetPlayerJournalEntry'(0) for '...AccessSelf', requires non const promote",
# and the callback is dropped too (the map test strip, 2026-11-05). Set the
# promote as the widget's datacontext and pass JournalEntry.AccessSelf, as
# vanilla does. Names with both forms, GetPlayer and GetBuildingType among them,
# can be passed bare.
PROMOTE_ONLY_CALLS = ("GetPlayerJournalEntry", "AccessPlayerJournalEntry", "GetStrategicObjectiveFormationInState",
                      "GetScriptedGui", "GC")
PROMOTE_ARG = re.compile(r"[(,]\s*(" + "|".join(PROMOTE_ONLY_CALLS) + r")\((?:[^()]|\([^()]*\))*\)\s*[),]")


# A const Get* promote-only call whose chain goes on to an Access* step.
CONST_PROMOTE_ACCESS = re.compile(r"\b(" + "|".join(n for n in PROMOTE_ONLY_CALLS if n.startswith("Get"))
                                  + r")\((?:[^()]|\([^()]*\))*\)(?:\.\w+(?:\((?:[^()]|\([^()]*\))*\))?)*?\.(Access\w*)")


def const_promote_access(text):
    """Const Get* promote-only calls chained to an Access* step, as (line, name, step)."""
    return [(text.count("\n", 0, m.start(1)) + 1, m.group(1), m.group(2)) for m in CONST_PROMOTE_ACCESS.finditer(text)]


# A movement read out of a script variable is const, and the engine refuses a
# non-const promote on it: "Invalid promote 'Var'(1) for 'ScriptContainer.
# MakeScope.Var('te_pa_r_firm').GetPoliticalMovement.GetCountry', requires non
# const promote", then "failed reading property", at load (error.log, every
# launch from #2243 to 2026-12-02), and the property was dropped; in loc the
# same chain is only read when drawn. Vanilla never goes past a movement held in
# a variable but for its name (ip5_05_l_english.yml: ...Var('russian_government
# _popular_opposition_var').GetPoliticalMovement.GetName), and calls
# PoliticalMovement.GetCountry only on a panel's own movement. So every
# promote the data-types dump gives PoliticalMovement, but MakeScope (a Scope
# of any object), and any Access* step, counts as refused from a variable until
# a launch shows one loading; the movement's functions (GetNameNoFormatting,
# GetTexture, IsValid) are seen working there (the S3 session, 2026-12-01).
MOVEMENT_PROMOTES = ("GetCountry", "GetCivilWar", "GetCoreIdeology", "GetSupportingPops", "GetType",
                     "GetUprisingDefinition")
CONST_MOVEMENT_PROMOTE = re.compile(r"\b(Var|GetGlobalVariable)\(\s*'[^']*'\s*\)(?:\.\w+)*?\.GetPoliticalMovement\.("
                                    + "|".join(MOVEMENT_PROMOTES) + r"|Access\w*)\b")


def const_movement_promote(text):
    """Chains that read a movement out of a variable and go on to one of its promotes, as (line, chain, step)."""
    return [(text.count("\n", 0, m.start()) + 1, m.group(0), m.group(2)) for m in CONST_MOVEMENT_PROMOTE.finditer(text)]


def const_movement_message(chain, step):
    return (f"{chain}: a movement read out of a variable is const, and .GetPoliticalMovement.{step} needs a non-const "
            f"one: the engine refused ...Var('te_pa_r_firm').GetPoliticalMovement.GetCountry at load (\"Invalid "
            f"promote 'Var'(1) ... requires non const promote\", then \"failed reading property\") and dropped the "
            f"property, and no promote of a movement has been seen working from a variable. Read what you need from "
            f"the widget's own data (the Country a row's list was drawn from), or carry it on the container as its "
            f"own variable (a country as its capital, Var('x').GetState.GetCountry; GUI guide, \"A Movement Read Out "
            f"of a Variable Is Const\")")



# Other steps seen refused at load on an object read out of a variable, with the same "requires non const promote"
# (error.log, 2026-12-11): State.GetIDString (#2513 keyed the Private Actors window's bloc pages on it; every binding
# was dropped, each page's visible fell back to shown and the window stacked every bloc) and InterestGroup.GetParty
# (the bloc page's party line). GetNameNoFormatting, GetName and GetCountry read from a variable's state are fine.
CONST_VAR_STEPS = ("GetState.GetIDString", "GetInterestGroup.GetParty")
CONST_VAR_STEP = re.compile(r"\b(?:Var|GetGlobalVariable)\(\s*'[^']*'\s*\)\.(" + "|".join(re.escape(x) for x in CONST_VAR_STEPS)
                            + r")\b")


def const_var_step(text):
    """Chains that read an object out of a variable and go on to a step seen refused there, as (line, step)."""
    return [(text.count("\n", 0, m.start()) + 1, m.group(1)) for m in CONST_VAR_STEP.finditer(text)]


def const_var_step_message(step):
    alt = {"GetState.GetIDString": "key on Var('x').GetState.GetNameNoFormatting",
           "GetInterestGroup.GetParty": "store the party itself in script and read Var('x').GetParty"}[step]
    return (f"Var(...).{step}: the engine refused this at load (\"Invalid promote 'Var'(1) ... requires non const "
            f"promote\") and dropped the property; a dropped visible shows the widget. Instead, {alt} (GUI guide, "
            f"\"A Movement Read Out of a Variable Is Const\")")

# Text a customizable_localization entry picks reads a data context only when the GetCustom call is made directly on
# that context, as Country.GetCustom('x') on a widget whose data holds a Country. Through anything else (a promote, a
# scope or a global: JournalEntry.GetCountry.GetCustom, GetPlayer.GetCustom, ROOT.GetCountry.GetCustom) it has none,
# not even the type the chain ends on; and called directly on one context it has no other of the widget's.
# - 2026-12-02 (run 20261202T123116Z, error.log, 891 times in a few minutes, until the window stopped answering):
#   #2253's te_pa_org_adj_row, "[Country.GetAdjectiveNoFormatting]", picked through ScriptContainer.GetCustom on a row
#   that sat under its Country:
#     [pdx_data_callstack.cpp:325]: New data types does not contain a 'Country' data context
#     [pdx_data_callstack.cpp:16]: No context supplied (Use SetDataContext), wanted context of type 'Country' for
#                                  'Country.GetAdjectiveNoFormatting'
#     [pdx_data_localize_helper.cpp:286]: FetchData failed for 'Country.GetAdjectiveNoFormatting'
#     [pdx_data_localize.cpp:151]: Data error in loc string 'te_pa_org_adj_row'
# - 2026-12-04 (the owner's 2029 session, 15:24:58 to 15:30:49, debug.log and error.log alike: 2,128 draws a log):
#   JournalEntry.GetCountry.GetCustom('sr_fl_3_cf_when') picked je_space_race_widget_fl_3_cf_lands_months, whose two
#   reads, [Country.MakeScope.ScriptValue('sr_disp_fl_3_months_left')] and ..._land_year, logged the same lines (#2393).
#   This lint had taken the call for one on a Country (the chain's last step), as the GUI guide then did.
# Seen working: Country.GetCustom entries whose keys read Country. (Banking, Tax Code, Nuclear Deterrence: about 150
# entries, under te_je_country's datacontext or a panel's own Country, and none in any archived log), and vanilla's
# JournalEntry.GetCustom('get_sepoy_mutiny_progress_bengal'), whose keys read JournalEntry.GetCurrentBarValue. Vanilla
# reads the called-on object itself as ROOT, through any call (SINGULAR_DEMONYM_DEFAULT's ROOT.GetCulture by
# SCOPE.sCulture('x').GetCustom; coup_je_reason_text_1's ROOT.Var by ROOT.GetCountry.GetCustom). So a key an entry
# picks (directly, through a $key$ splice or a quoted key, all the way down) may root an expression in a data context
# only when every call of the entry is made directly on that one, and in a scope (SCOPE, ROOT, THIS) or a global
# (GetPlayer, GetGlobalVariable, Concept, TimeKeeper) always. Vanilla's one key read through a promote,
# IMPOSE_LAW_NO_OPTIONS_NO_COOLDOWN's Law. by Law.GetCountry.GetCustom('impose_law_error'), has never been seen
# drawn, so the chain's first context counts as none too. An entry nothing calls is not judged.
GET_CUSTOM_CALL = re.compile(r"((?:[A-Za-z_]\w*(?:\((?:[^()]|\([^()]*\))*\))?\.)+)GetCustom\(\s*'([\w.\-]+)'")
DATA_CONTEXT = re.compile(r"[A-Z][a-z]\w*")
LOC_ROOT = re.compile(r"(?:^|[(,])\s*([A-Z][a-z]\w*)\s*\.")
GLOBAL_ROOTS = ("TimeKeeper",)


def custom_call_context(chain):
    """The data context a GetCustom call made on `chain` (the text before .GetCustom) gives the text it picks: the
    context itself for a call made directly on one (Country, ScriptContainer, JournalEntry), None for any other call
    (through a promote, a scope or a global)."""
    if DATA_CONTEXT.fullmatch(chain) and not chain.startswith(("Get", "Access")):
        return chain
    return None


def custom_loc_entries(texts):
    """{entry: [loc keys it may pick]} from customizable_localization files' text."""
    out = {}
    for text in texts:
        parts = re.split(r"(?m)^([\w.\-]+)\s*=\s*\{", strip_comments(text))
        for name, body in zip(parts[1::2], parts[2::2]):
            out.setdefault(name, []).extend(re.findall(r'\blocalization_key\s*=\s*"?([\w.\-]+)"?', body))
    return out


def custom_loc_callers(texts):
    """{entry: {what each GetCustom call is made on, its arguments shown as (..)}} over .gui and loc text:
    "Country" for Country.GetCustom, "JournalEntry.GetCountry" for JournalEntry.GetCountry.GetCustom."""
    out = {}
    for text in texts:
        if "GetCustom" not in text:     # the pattern is slow on a long text it can't match
            continue
        for m in GET_CUSTOM_CALL.finditer(text):
            chain = re.sub(r"\((?:[^()]|\([^()]*\))*\)", "(..)", m.group(1)[:-1])
            out.setdefault(m.group(2), set()).add(chain)
    return out


def loc_roots(value):
    """The data contexts loc text roots an expression in (Country., ScriptContainer., ...): not scopes, globals or
    functions."""
    roots = []
    for e in bracket_exprs(value):
        roots += [r for r in LOC_ROOT.findall(re.sub(r"'[^']*'", "''", e))
                  if not r.startswith(("Get", "Access")) and r not in GLOBAL_ROOTS]
    return roots


def custom_loc_context_findings(entries, callers, loc):
    """(key, entry, root, the calls) for each key an entry picks that roots an expression in a data context not every
    call of the entry gives it (custom_call_context)."""
    found = []
    for entry, keys in sorted(entries.items()):
        calls = callers.get(entry)
        if not calls:
            continue
        given = {custom_call_context(c) for c in calls}
        allowed = given if len(given) == 1 and None not in given else set()
        seen, stack = set(), list(keys)
        while stack:
            key = stack.pop()
            if key in seen or key not in loc:
                continue
            seen.add(key)
            value = loc[key]
            stack += re.findall(r"\$([\w.\-]+)(?:\|[^$]*)?\$", value)
            for e in bracket_exprs(value):
                stack += loc_args(e)
        for key in sorted(seen):
            for root in dict.fromkeys(loc_roots(loc[key])):
                if root not in allowed:
                    found.append((key, entry, root, tuple(sorted(calls))))
    return found


GUIDE_SECTION = "Text a Custom Localization Picks Reads a Data Context Only When Called Directly on It"


def custom_loc_context_message(key, entry, root, calls):
    calls_text = ", ".join(f"{c}.GetCustom" for c in calls)
    given = {custom_call_context(c) for c in calls}
    if None in given or len(given) > 1:
        why = ("text a custom loc picks reads a data context only when every call is made directly on that context, "
               "never through a promote, a scope or a global (je_space_race_widget_fl_3_cf_lands_months, by "
               "JournalEntry.GetCountry.GetCustom, drawn 2,128 times in six minutes, 2026-12-04)")
    else:
        why = ("text a custom loc picks reads only the data context its GetCustom is called on, no other of the "
               "widget's (te_pa_org_adj_row, 891 times in a few minutes, 2026-12-02)")
    return (f"{key}: reads {root}. as custom loc text ({entry}, called as {calls_text}): {why}, so the game logs \"New "
            f"data types does not contain a '{root}' data context\" and \"Data error in loc string\" at every draw. "
            f"Call it on the widget's own {root} ({root}.GetCustom) if the widget has one, read the object it is "
            f"called on as ROOT (ROOT.GetCountry, ROOT.Var('x')) where no widget draws it, or put the read in the "
            f"widget's own key around the call (GUI guide, \"{GUIDE_SECTION}\")")


def promote_as_argument(text):
    """The promote-only calls passed bare as a function's argument, as (line, name)."""
    return [(text.count("\n", 0, m.start(1)) + 1, m.group(1)) for m in PROMOTE_ARG.finditer(text)]


def strip_comments(text):
    out = []
    for line in text.split("\n"):
        if "#" not in line:
            out.append(line)
            continue
        in_q = False
        cut = len(line)
        for i, ch in enumerate(line):
            if ch == '"':
                in_q = not in_q
            elif ch == "#" and not in_q:
                cut = i
                break
        out.append(line[:cut])
    return "\n".join(out)


def bracket_exprs(text):
    """The [..] data expressions in text, allowing one level of nesting."""
    return re.findall(r"\[([^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*)\]", text)


def loc_args(expr):
    """Loc keys passed as quoted arguments: Localize('k'), and the comma-led
    quoted arguments of SelectLocalization / AddLocalizationIf / AddTextIf
    (a quoted argument opening a call, such as ScriptValue('x'), is not one)."""
    keys = []
    for m in LOC_CALL.finditer(expr):
        depth, end = 1, len(expr)
        for j in range(m.end(), len(expr)):
            if expr[j] == "(":
                depth += 1
            elif expr[j] == ")":
                depth -= 1
                if depth == 0:
                    end = j
                    break
        span = expr[m.end():end]
        lead = r"^\s*" if m.group(1) == "Localize" else r",\s*"
        keys += [k for k in re.findall(lead + r"'([^'(][^']*)'", span) if re.fullmatch(r"[\w.\-]+", k)]
    return keys


MARGIN_PROPS = {"margin", "margin_left", "margin_right", "margin_top", "margin_bottom"}
GUI_TOKEN = re.compile(r"\b([A-Za-z_]\w*)\s*=\s*(?:([A-Za-z_]\w*)\s*)?(\{)?|(\{)|(\})")


# 1.15's Glossary('glossary_x', 'text') global function (not .GetGlossary).
GLOSSARY_FN = r"(?<![\w.])Glossary\(\s*'(\w+)'"


def collapse_strings(text):
    """`text` with every quoted string emptied to `""`, for the scans that
    must not read inside strings. A string's newlines stay, so a line of the
    result is the same line of `text`. An offset into the result is not an
    offset into `text` (each emptied string moves every later one), so a match
    in it counts newlines in the result, never in `text`."""
    return re.sub(r'"[^"]*"', lambda m: '""' + "\n" * m.group().count("\n"), text)


def margin_on_plain_widget(text):
    """(line, opener, property, source line) for each margin property whose
    innermost block is a plain `widget = {` or `icon = {` (or a type declared
    `= widget {`). Takes comment-stripped text. A margin inside a block or
    blockoverride body is not judged: its widget is not known here."""
    nostr = collapse_strings(text)
    lines = text.split("\n")
    stack, hits = [], []
    for m in GUI_TOKEN.finditer(nostr):
        name, base, brace, bare_open, close = m.groups()
        if close:
            if stack:
                stack.pop()
        elif bare_open:
            stack.append("")
        elif name:
            if name in MARGIN_PROPS and stack and stack[-1] in ("widget", "icon"):
                ln = nostr.count("\n", 0, m.start()) + 1
                hits.append((ln, stack[-1], name, lines[ln - 1].strip()))
            if brace:
                stack.append(base or name)
    return hits


def gui_type_bases(text):
    """{type name: the widget or type it is declared on}, for every
    `type X = Y {` in comment-stripped text."""
    return dict(re.findall(r"\btype\s+(\w+)\s*=\s*(\w+)\s*\{", collapse_strings(text)))


def box_in_flowcontainer(text, type_bases=None):
    """(line, child, kind) for each hbox or vbox whose parent block is a
    flowcontainer. Takes comment-stripped text. The engine logs "A
    (flow)container can't have an hbox/vbox as a direct child" when it builds
    one, and building one in the law panel overflowed the stack and crashed
    the game on its first launch (#1402's tax-law wrapper, 2026-11-05).

    A type declared in `type_bases` (gui_type_bases of the mod's .gui files)
    is followed to its widget, so a mod type on a flowcontainer or hbox
    counts. A vanilla type isn't: its declaration isn't in the repository. A
    child inside a block or blockoverride body is not judged, since its
    parent isn't known here."""
    type_bases = type_bases or {}

    def kind(name):
        seen = set()
        while name in type_bases and name not in seen:
            seen.add(name)
            name = type_bases[name]
        return name

    nostr = collapse_strings(text)
    stack, hits = [], []
    for m in GUI_TOKEN.finditer(nostr):
        name, base, brace, bare_open, close = m.groups()
        if close:
            if stack:
                stack.pop()
        elif bare_open:
            stack.append("")
        elif name and brace:
            k = kind(base or name)
            if k in ("hbox", "vbox") and stack and stack[-1] == "flowcontainer":
                hits.append((nostr.count("\n", 0, m.start()) + 1, base or name, k))
            stack.append(k)
    return hits


def self_resizing_types(text):
    """The types whose own body sets resizeparent = yes. Takes comment-stripped text."""
    nostr = collapse_strings(text)
    stack, found = [], set()
    for m in GUI_TOKEN.finditer(nostr):
        name, base, brace, bare_open, close = m.groups()
        if close:
            if stack:
                stack.pop()
        elif bare_open:
            stack.append("")
        elif name and brace:
            stack.append(name if re.search(r"\btype\s+$", nostr[max(0, m.start() - 40):m.start()]) else "")
        elif name == "resizeparent" and base == "yes" and stack and stack[-1]:
            found.add(stack[-1])
    return found


def resizeparent_in_grid(text, type_bases=None, resizing=()):
    """(line, widget) for each item of a dynamicgridbox that resizes its parent, which is the grid. Takes
    comment-stripped text. Two items of different heights each set the grid to their own size, and each change
    starts the other again: the stack overflowed and the game crashed on opening Private Actors' Markets page
    (2026-12-19). `resizing` names the types that set resizeparent themselves (self_resizing_types)."""
    type_bases = type_bases or {}

    def resizes(name):
        seen = set()
        while name not in seen:
            if name in resizing:
                return True
            seen.add(name)
            name = type_bases.get(name, name)
        return False

    nostr = collapse_strings(text)
    stack, hits = [], []
    for m in GUI_TOKEN.finditer(nostr):
        name, base, brace, bare_open, close = m.groups()
        if close:
            if stack:
                stack.pop()
        elif bare_open:
            stack.append("")
        elif name and brace:
            stack.append(base or name)
            if stack[-3:-1] == ["dynamicgridbox", "item"] and resizes(stack[-1]):
                hits.append((nostr.count("\n", 0, m.start()) + 1, stack[-1]))
        elif name == "resizeparent" and base == "yes" and stack[-3:-1] == ["dynamicgridbox", "item"]:
            hits.append((nostr.count("\n", 0, m.start()) + 1, stack[-1]))
    return hits


def bare_vector_expressions(text):
    """Reject bare bindings the engine tokenizes as extra vector components.

    Whole-vector quoted bindings (size = "[...]") remain supported. Mask
    strings while preserving line offsets, so expressions in text, tooltips
    and other properties cannot be mistaken for vector components.
    """
    bare = re.sub(r'"[^"\n]*"', lambda m: " " * len(m.group()), text)
    hits = []
    for m in re.finditer(r"\b(size|position|minimumsize|maximumsize|framesize)\s*=\s*\{[^{}]*\[[^{}]*\}", bare):
        hits.append((bare.count("\n", 0, m.start()) + 1, m.group(1)))
    return hits


CONSTANT_DEF = re.compile(r"^[ \t]*(@\w+)[ \t]*=", re.M)
CONSTANT_USE = re.compile(r"@\w+")


def doubled_type_equals(text):
    """(line, type) of each 'type X = base = {', whose second '=' makes the definition nonsense."""
    return [(text.count("\n", 0, m.start()) + 1, m[1])
            for m in re.finditer(r"\btype\s+(\w+)\s*=\s*\w+\s*=\s*\{", text)]


def undefined_constants(text):
    """(line, name) for each `@name` a file uses and doesn't define.

    A `@name = value` at a file's top is known only in that file, so a type
    copied from vanilla needs the definitions copied with it: the engine logs
    `Malformed token: @panel_width` at load and drops the property that named
    it (the Build in Every State panel, the 2026-12-18 log). Takes
    comment-stripped text; a text icon (`@money!`) sits in a string and is
    not read."""
    nostr = collapse_strings(text)
    defined = set(CONSTANT_DEF.findall(nostr))
    return [(nostr.count("\n", 0, m.start()) + 1, m.group())
            for m in CONSTANT_USE.finditer(nostr) if m.group() not in defined]


FONT_SIZE = re.compile(r"\b(fontsize|fontsize_min)[ \t]*=[ \t]*(\d+)\b")


def font_minimum_not_below_size(text):
    """(line, size, minimum) for each block that sets a literal `fontsize`
    and a literal `fontsize_min` no smaller than it.

    The engine wants the minimum below the size: `fontsize = 10` with
    `fontsize_min = 10` logs "Illegal Property Value: 'fontsize_min' should be
    greater than 0 and less than 10" each time the widget is built (the
    Demographics tab's name, the 2026-12-18 log). Takes comment-stripped text.
    Only a pair written in one block is judged: a size set over a template's
    minimum (vanilla's tab_text_properties has 12) is not seen from here."""
    nostr = collapse_strings(text)
    stack, hits = [{}], []
    for m in re.finditer(r"[{}]|\b(?:fontsize|fontsize_min)[ \t]*=[ \t]*\d+\b", nostr):
        tok = m.group()
        if tok == "{":
            stack.append({})
        elif tok == "}":
            if len(stack) > 1:
                stack.pop()
        else:
            name, value = FONT_SIZE.match(tok).groups()
            block = stack[-1]
            block[name] = (int(value), nostr.count("\n", 0, m.start()) + 1)
            if "fontsize" in block and "fontsize_min" in block and block["fontsize_min"][0] >= block["fontsize"][0]:
                hits.append((block[name][1], block["fontsize"][0], block["fontsize_min"][0]))
    return hits


def _read(path):
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return f.read()


class Linter:
    def __init__(self, repo, base):
        self.repo = repo
        self.base = base
        self.findings = []
        self.added_loc_keys = set()
        self._load()

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True,
                              errors="replace").stdout

    def _path(self, rel):
        return os.path.join(self.repo, rel)

    def _glob(self, pattern):
        return [os.path.relpath(p, self.repo) for p in glob.glob(self._path(pattern), recursive=True)]

    def _top_level_keys(self, pattern):
        # gui_reference_audit's rule (#1180): depth-0 keys, but not a name
        # behind INJECT:/REPLACE:, which resolves through its own definition.
        keys = set()
        for p in self._glob(pattern):
            keys |= defined_names(_read(self._path(p)))
        return keys

    def _vanilla(self, rel):
        try:
            with open(self._path(rel), encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return {}

    def _load(self):
        base_gui = [p for p in self.git("ls-tree", "-r", "--name-only", self.base, "gui/").split("\n")
                    if p.endswith(".gui")]
        base_gui_text = "\n".join(strip_comments(self.git("show", f"{self.base}:{p}")) for p in base_gui)
        self.base_gui_text = base_gui_text
        self.cur_gui_text = "\n".join(strip_comments(_read(self._path(p))) for p in self._glob("gui/**/*.gui"))
        base_other = "\n".join(
            self.git("show", f"{self.base}:{p}")
            for p in self.git("ls-tree", "-r", "--name-only", self.base, "common/", "localization/english/").split("\n")
            if p.endswith((".txt", ".yml")))
        self.tracked = set(self.git("ls-files").split("\n")) | set(
            self.git("ls-tree", "-r", "--name-only", self.base).split("\n"))

        self.type_bases = gui_type_bases(self.cur_gui_text)
        self.resizing_types = self_resizing_types(strip_comments(self.cur_gui_text))
        self.known_brace = (set(IDENT_BRACE.findall(base_gui_text)) | set(TYPEDEF.findall(self.cur_gui_text))
                            | ALWAYS_KNOWN)
        self.known_prop = set(IDENT_PROP.findall(base_gui_text))
        self.known_blocks = set(BLOCKDEF.findall(self.cur_gui_text)) | set(BLOCKOVERRIDE.findall(base_gui_text))
        self.known_texture_text = base_gui_text + base_other
        exprs = " ".join(bracket_exprs(base_gui_text) + bracket_exprs(base_other))
        self.known_funcs = set(FUNC.findall(exprs))
        self.known_methods = set(METHOD.findall(re.sub(r"'[^']*'", "''", exprs)))

        self.mod_loc = {}
        for p in self._glob("localization/english/**/*.yml"):
            for line in _read(self._path(p)).split("\n"):
                m = LOC_LINE.match(line)
                if m:
                    self.mod_loc[m.group(1)] = m.group(2)
        self.vanilla_loc = self._vanilla("vanilla_parsed/localization_english.json")
        self.sguis = self._top_level_keys("common/scripted_guis/**/*.txt")
        self.svals = (self._top_level_keys("common/script_values/**/*.txt")
                      | set(self._vanilla("vanilla_parsed/common/script_values.json")))
        self.jes = (self._top_level_keys("common/journal_entries/**/*.txt")
                    | set(self._vanilla("vanilla_parsed/common/journal_entries.json")))
        self.concepts = (self._top_level_keys("common/game_concepts/**/*.txt")
                         | set(self._vanilla("vanilla_parsed/common/game_concepts.json")))
        # 1.15 glossary entries, linked [glossary_x] or Glossary('glossary_x', 'text').
        self.glossary = (self._top_level_keys("common/glossary/**/*.txt")
                         | set(self._vanilla("vanilla_parsed/common/glossary.json")))

    def report(self, sev, path, line, msg):
        self.findings.append((sev, path, line, msg))

    def loc_exists(self, key):
        return key in self.mod_loc or key in self.vanilla_loc

    def changed_gui(self):
        diff = self.git("diff", "--name-only", self.base, "--", "gui/").split("\n")
        new = self.git("ls-files", "--others", "--exclude-standard", "gui/").split("\n")
        out = []
        for p in diff + new:
            if p.endswith(".gui") and os.path.exists(self._path(p)) and p not in out:
                out.append(p)
        return out

    def lint_expr(self, path, ln, expr):
        for f in FUNC.findall(expr):
            if f not in self.known_funcs:
                self.report("WARN", path, ln, f"unproven data function {f}(...)")
        for m in METHOD.findall(re.sub(r"'[^']*'", "''", expr)):
            if m not in self.known_methods:
                self.report("WARN", path, ln, f"unproven data method .{m}")
        for k in re.findall(r"GetScriptedGui\(\s*'(\w+)'", expr):
            if k not in self.sguis and f"'{k}'" not in self.base_gui_text:
                self.report("ERROR", path, ln, f"scripted GUI {k} is not defined in common/scripted_guis")
        for k in re.findall(r"ScriptValue\(\s*'(\w+)'", expr):
            if k not in self.svals:
                self.report("WARN", path, ln, f"script value {k} not found (mod or vanilla)")
        for k in re.findall(r"GetPlayerJournalEntry\(\s*'(\w+)'", expr):
            if k not in self.jes:
                self.report("ERROR", path, ln, f"journal entry {k} not found")
        if re.search(r"\.GetJournalEntry\(", expr):
            self.report("ERROR", path, ln, "another country's journal entry (.GetJournalEntry) failed in game: after a "
                        "const Get* promote it fails at load and crashed the panel, and through Access* promotes it "
                        "loads but silently keeps the parent's entry. Read that country's data through a Country datacontext instead, e.g. "
                        "datacontext = \"[MarketPanel.GetMarket.GetOwner]\"; GetPlayerJournalEntry is fine (gotcha #35)")
        for _, name in promote_as_argument(expr):
            self.report("ERROR", path, ln, f"{name}(...) is a promote only, so as an argument it fails at load and the "
                        f"engine drops the callback: set it as the widget's datacontext and pass the type's .AccessSelf "
                        f"(e.g. JournalEntry.AccessSelf; gotcha #29)")
        for _, name, step in const_promote_access(expr):
            self.report("ERROR", path, ln, f"{name}(...) is a const promote, so {name}(...).{step} fails at load "
                        f"(\"requires non const promote\") and the engine drops the callback: set it as the widget's "
                        f"datacontext and pass the type's .AccessSelf (gotcha #29)")
        for _, chain, step in const_movement_promote(expr):
            self.report("ERROR", path, ln, const_movement_message(chain, step))
        for _, step in const_var_step(expr):
            self.report("ERROR", path, ln, const_var_step_message(step))
        for k in re.findall(r"Concept\(\s*'(\w+)'", expr):
            if k not in self.concepts:
                self.report("ERROR", path, ln, f"concept {k} is not defined")
        for k in re.findall(GLOSSARY_FN, expr):
            if k not in self.glossary:
                self.report("ERROR", path, ln, f"glossary entry {k} is not defined")
        for k in loc_args(expr):
            if not self.loc_exists(k) and f"'{k}'" not in self.base_gui_text:
                self.report("ERROR", path, ln, f"loc key '{k}' is in neither mod nor vanilla loc")

    def lint_file(self, path):
        with open(self._path(path), "rb") as f:
            raw = f.read()
        if not raw.startswith(b"\xef\xbb\xbf"):
            self.report("ERROR", path, 1, "no UTF-8 BOM")
        text = strip_comments(raw.decode("utf-8-sig", errors="replace"))

        def lineno(i):
            return text.count("\n", 0, i) + 1

        depth = 0
        for i, line in enumerate(text.split("\n"), 1):
            if line.count('"') % 2:
                self.report("WARN", path, i, "odd number of quotes on the line (a string spanning lines?)")
            for s in re.findall(r'"([^"]*)"', line):
                if s.count("[") != s.count("]"):
                    self.report("ERROR", path, i, f"unbalanced [ ] in {s[:80]!r}")
                for e in bracket_exprs(s):
                    if e.count("(") != e.count(")"):
                        self.report("ERROR", path, i, f"unbalanced ( ) in [{e[:80]}]")
            bare = re.sub(r'"[^"]*"', "", line)
            depth += bare.count("{") - bare.count("}")
            if depth < 0:
                self.report("ERROR", path, i, "closing brace with no opener")
                depth = 0
        if text.count('"') % 2:
            self.report("ERROR", path, 1, "odd number of quotes in the file")
        if depth:
            self.report("ERROR", path, lineno(len(text)), f"{depth} unclosed brace(s) at the end of the file")

        # Offsets into `nostr` are not offsets into `text` (a widget at :520
        # was reported at :356), so its matches count lines in `nostr`.
        nostr = collapse_strings(text)

        def nostr_lineno(i):
            return nostr.count("\n", 0, i) + 1

        for i, name in doubled_type_equals(nostr):
            self.report("ERROR", path, i, f"type {name} has a second '=' after its base; write 'type {name} = <base> {{'")

        for m in IDENT_BRACE.finditer(nostr):
            if m.group(1) not in self.known_brace:
                self.report("WARN", path, nostr_lineno(m.start()),
                            f"unproven widget or type '{m.group(1)}': no .gui on {self.base} uses it "
                            "and no type here defines it")
        for m in IDENT_PROP.finditer(nostr):
            if m.group(1) not in self.known_prop and m.group(1) not in self.known_brace:
                self.report("WARN", path, nostr_lineno(m.start()), f"unproven property '{m.group(1)}'")
        base_margins = {(o, p, s) for _, o, p, s in margin_on_plain_widget(strip_comments(
            self.git("show", f"{self.base}:{path}")))}
        for ln, opener, prop, src in margin_on_plain_widget(text):
            # Vanilla's right_click_menu.gui does this too; a hit already on the
            # base is inherited, not new.
            sev = "WARN" if (opener, prop, src) in base_margins else "ERROR"
            self.report(sev, path, ln, f"'{prop}' directly inside {opener} = {{ }}: a plain {opener} has no "
                                       f"margins. gui.log says \"Property '{prop}' not handled\" then \"Error "
                                       "setting properties\" for the widget (#633's history chart shipped one). Inset "
                                       "with position (parentanchor = right + position = { -8 0 }), or put the "
                                       "margin on a flowcontainer, hbox or vbox")
        for ln, child, kind in box_in_flowcontainer(text, self.type_bases):
            self.report("ERROR", path, ln, f"'{child}' ({kind}) directly inside a flowcontainer: the engine logs "
                                           "\"A (flow)container can't have an hbox/vbox as a direct child\", and "
                                           "building one in the law panel overflowed the stack and crashed the game "
                                           "(2026-11-05). Make the parent a vbox or hbox, or the child a flowcontainer")
        for ln, name in resizeparent_in_grid(text, self.type_bases, self.resizing_types):
            self.report("ERROR", path, ln, f"'{name}' is a dynamicgridbox's item and sets resizeparent = yes, so it "
                                           "resizes the grid: two items of different heights did it to each other "
                                           "until the stack overflowed, and the game crashed on opening the page "
                                           "(2026-12-19). Drop resizeparent: the grid measures its items itself")
        for ln, name in undefined_constants(text):
            self.report("ERROR", path, ln, f"'{name}' is not defined in this file: a @constant is known only in "
                                           "the file that defines it, and the engine logs \"Malformed token\" and "
                                           "drops the property. Copy its definition to the top of this file")
        for ln, size, minimum in font_minimum_not_below_size(text):
            self.report("ERROR", path, ln, f"fontsize_min = {minimum} with fontsize = {size}: the engine wants the "
                                           "minimum below the size and logs \"Illegal Property Value: "
                                           f"'fontsize_min' should be greater than 0 and less than {size}\" each "
                                           "time the widget is built")
        for ln, prop in bare_vector_expressions(text):
            self.report("ERROR", path, ln, f"unquoted data expression inside '{prop}' brace vector; "
                        "the engine reads its tokens as extra numeric components. Use literal "
                        "components, a quoted whole-vector binding, or flow layout")
        for m in BLOCKOVERRIDE.finditer(text):
            if m.group(1) not in self.known_blocks:
                self.report("WARN", path, lineno(m.start()),
                            f'blockoverride "{m.group(1)}" matches no block in any .gui here and no '
                            f"blockoverride on {self.base}")
        for m in TEXTURE.finditer(text):
            if m.group(1) not in self.tracked and m.group(1) not in self.known_texture_text:
                self.report("WARN", path, lineno(m.start()),
                            f"unproven texture {m.group(1)}: not in the mod, and no mod file on "
                            f"{self.base} names it")
        for m in re.finditer(r'"([^"]*)"', text):
            for e in bracket_exprs(m.group(1)):
                self.lint_expr(path, lineno(m.start()), e)
        for m in BARE_KEY.finditer(text):
            if "_" in m.group(1) and not self.loc_exists(m.group(1)) and f'"{m.group(1)}"' not in self.base_gui_text:
                self.report("ERROR", path, lineno(m.start()),
                            f"loc key '{m.group(1)}' is in neither mod nor vanilla loc")

        for flag in sorted(set(re.findall(r"GetVariableSystem\.Toggle\('(\w+)'\)", text))):
            # A flag read only by other properties (the see-through journal page's alpha) collapses nothing.
            reads = self.variable_readers().get(flag)
            if reads and "visible" not in reads:
                continue
            if not re.search(r"_(open|closed)$", flag):
                self.report("WARN", path, 1, f"collapse flag {flag} should end _open (collapsed until "
                                             "opened) or _closed (open until closed): style rule 7")
                continue
            neg = len(re.findall(rf"Not\(\s*GetVariableSystem\.Exists\('{flag}'\)\s*\)", self.cur_gui_text))
            bare = len(re.findall(rf"GetVariableSystem\.Exists\('{flag}'\)", self.cur_gui_text)) - neg
            if flag.endswith("_closed") and bare != 1:
                self.report("WARN", path, 1, f"{flag} says open by default, but {bare} bare Exists() tests "
                                             "it (expected one: the show-more arrow)")
            if flag.endswith("_open") and neg != 1:
                self.report("WARN", path, 1, f"{flag} says collapsed by default, but {neg} Not(Exists()) "
                                             "test it (expected one: the show-more arrow)")

    def variable_readers(self):
        """{GetVariableSystem flag: the properties whose bindings test it with Exists()}, over every mod .gui, built
        once: one pass over the text rather than one per flag (11.5 MB each)."""
        if getattr(self, "_variable_readers", None) is None:
            readers = {}
            for m in re.finditer(r'(\w+)\s*=\s*"([^"]*GetVariableSystem\.Exists[^"]*)"', self.cur_gui_text):
                for flag in re.findall(r"GetVariableSystem\.Exists\('(\w+)'\)", m.group(2)):
                    readers.setdefault(flag, set()).add(m.group(1))
            self._variable_readers = readers
        return self._variable_readers

    def lint_custom_loc(self):
        """Keys a custom loc entry picks that read a data context the entry is not called on: an ERROR for a key
        this checkout adds or changes (run lint_added_loc first), a WARN for one already on the base."""
        entries = custom_loc_entries(_read(self._path(p)) for p in self._glob("common/customizable_localization/*.txt"))
        callers = custom_loc_callers([self.cur_gui_text, *self.mod_loc.values()])
        for key, entry, root, types in custom_loc_context_findings(entries, callers, self.mod_loc):
            sev = "ERROR" if key in self.added_loc_keys else "WARN"
            self.report(sev, "loc", 0, custom_loc_context_message(key, entry, root, types))

    def lint_item_context(self):
        """Tooltips and picked text in a script list's item that read data the item does not have, over the whole
        checkout: a loc edit breaks one as easily as a .gui edit does."""
        trees = {p.replace(os.sep, "/"): gui_tree.parse_file(Path(self._path(p)))
                 for p in self._glob("gui/**/*.gui")}
        checker = gui_item_context.ItemContexts(trees, self.mod_loc, loc_roots, loc_args, bracket_exprs)
        for f in checker.run():
            self.report("ERROR", f.path, f.line, gui_item_context.message(f))
        return checker

    def lint_added_loc(self):
        # te_unused holds keys nothing renders; organize_loc moving a key there
        # is not an added value.
        diff = self.git("diff", "-U0", self.base, "--", "localization/english/",
                        ":!localization/english/te_unused_l_english.yml")
        for line in diff.split("\n"):
            if not line.startswith("+") or line.startswith("+++"):
                continue
            m = LOC_LINE.match(line[1:])
            if not m:
                continue
            key, value = m.groups()
            self.added_loc_keys.add(key)
            if value.startswith("\\n") or value.endswith("\\n"):
                self.report("WARN", "loc", 0, f"{key}: value starts or ends with \\n (style rule 8)")
            if value.count("[") != value.count("]"):
                self.report("ERROR", "loc", 0, f"{key}: unbalanced [ ]")
            for _, chain, step in const_movement_promote(value):
                self.report("ERROR", "loc", 0, f"{key}: {const_movement_message(chain, step)}")
            for _, step in const_var_step(value):
                self.report("ERROR", "loc", 0, f"{key}: {const_var_step_message(step)}")
            for c in re.findall(r"\[(concept_\w+)\]", value):
                if c not in self.concepts:
                    self.report("ERROR", "loc", 0, f"{key}: concept {c} is not defined")
            for c in re.findall(r"\[(glossary_\w+)\]", value):
                if c not in self.glossary:
                    self.report("ERROR", "loc", 0, f"{key}: glossary entry {c} is not defined")
            for e in bracket_exprs(value):
                if e.count("(") != e.count(")"):
                    self.report("ERROR", "loc", 0, f"{key}: unbalanced ( ) in [{e[:80]}]")
                for k in re.findall(r"GetScriptedGui\(\s*'(\w+)'", e):
                    if k not in self.sguis:
                        self.report("ERROR", "loc", 0, f"{key}: scripted GUI {k} is not defined")
                for k in re.findall(r"Concept\(\s*'(\w+)'", e):
                    if k not in self.concepts:
                        self.report("ERROR", "loc", 0, f"{key}: concept {k} is not defined")
                for k in re.findall(GLOSSARY_FN, e):
                    if k not in self.glossary:
                        self.report("ERROR", "loc", 0, f"{key}: glossary entry {k} is not defined")
                for k in re.findall(r"ScriptValue\(\s*'(\w+)'", e):
                    if k not in self.svals:
                        self.report("WARN", "loc", 0, f"{key}: script value {k} not found (mod or vanilla)")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--base", default="origin/main", help="the git ref whose .gui files count as proven")
    ap.add_argument("files", nargs="*", help=".gui files, relative to the repository root")
    args = ap.parse_args(argv)
    repo = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    if not repo:
        print("not inside a git checkout", file=sys.stderr)
        return 2
    linter = Linter(repo, args.base)
    files = args.files or linter.changed_gui()
    for f in files:
        linter.lint_file(f)
    linter.lint_added_loc()
    linter.lint_custom_loc()
    linter.lint_item_context()
    for sev, path, line, msg in linter.findings:
        print(f"{sev} {path}:{line}: {msg}")
    errors = sum(1 for f in linter.findings if f[0] == "ERROR")
    print(f"\n{len(files)} .gui file(s) checked: {errors} error(s), {len(linter.findings) - errors} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
