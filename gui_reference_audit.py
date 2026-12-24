"""Offline cross-reference audit for every mod GUI and journal-entry widget mount.

No .gui parser or game install is required. Missing mod-only scripted GUIs,
invalid mounts, BOM/brace errors and duplicate visible properties are errors.
Lookups that could belong to vanilla warn when that category is unavailable.
A configured VIC3_BASE_GAME (install root or game directory) supplies vanilla;
the committed script-values/localization snapshots also supply those categories.
CLI prints only; regenerate() writes docs/engine/gui_reference_report.md.
"""
from __future__ import annotations

from bisect import bisect_left
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from audit_common import AuditResult as _AuditResult
from audit_common import cli_main, write_text
from paradox_file_parser import directive_prefixes

BOM = b"\xef\xbb\xbf"
IDENT = r"[A-Za-z_][\w.\-]*"
LEX = re.compile(r'"(?:\\.|[^"\\])*"|#[^\n]*', re.S)
OPEN = re.compile(rf"({IDENT})\s*=\s*\{{")
# Of the six merge directives, only the *_OR_CREATE forms create the entry they
# name. INJECT:, REPLACE: and their TRY_ forms edit an entry that has to be
# defined elsewhere (#1180). A depth-0 key is `name =` or `DIRECTIVE: name =`
# (space after the colon allowed). The lookbehind keeps out a scripted
# constant (`@foo = 3`).
_CREATING = frozenset(p[:-1] for p in directive_prefixes if p.endswith("_OR_CREATE:"))
_DIRECTIVES = "|".join(re.escape(p[:-1]) for p in directive_prefixes)
_DEPTH0_KEY = re.compile(rf"[{{}}]|(?<![@\w:])(?:({_DIRECTIVES}):\s*)?({IDENT})\s*=")
# Vanilla's copies of the .gui files the mod replaces whole, byte for byte, kept for each patch's merge.
VANILLA_GUI_FIXTURES = "test_fixtures/vanilla_gui"
VANILLAS_DETAIL = "unresolved on a line vanilla's own copy of the file holds (test_fixtures/vanilla_gui): vanilla's reference"

CALLS = {
    "scripted_guis": "GetScriptedGui",
    "script_values": "ScriptValue",
    "custom_loc": "GetCustom",
    "static_modifiers": "GetStaticModifier",
    "loc_keys": "Localize",
}
# Inherited calls in overridden vanilla panels, absent from the mod. These
# remain UNRESOLVED warnings offline, not assumed resolved or exemptions;
# a live vanilla scripted_guis directory must actually define them.
VANILLA_SCRIPTED_GUIS = {
    "debug_kill_character_sgui",
    "debug_movement_activism_up_sgui",
    "debug_movement_activism_down_sgui",
    "je_meiji_restoration_get_faction_sgui",
}
# Inherited custom localization in vanilla types the mod redefines (the
# change-law panel's enactment phases, gui/00_te_law_effects.gui). Same
# contract: unresolved warnings offline, errors once a live vanilla
# customizable_localization directory is read and doesn't define them.
VANILLA_CUSTOM_LOC = {
    "enactment_phase_1",
    "enactment_phase_2",
}
DIRS = {
    "scripted_guis": "scripted_guis",
    "script_values": "script_values",
    "custom_loc": "customizable_localization",
    "static_modifiers": "static_modifiers",
}
# Engine primitives and compound-valued properties, not user-defined types.
# No .gui file defines these with `type`/`template`. With vanilla's gui/ read,
# Index.engine_elements finds them in vanilla's own use, so this list matters
# for a name vanilla never opens a block with, and for runs with no install.
# The last four lines are what a real install reported (#1271, #1349).
BUILTINS = set("""types widget container flowcontainer hbox vbox button icon textbox
text_single text_multi progressbar scrollarea scrollbar item blockoverride block
tooltipwidget background modify_texture state animation dynamicgridbox fixedgridbox
overlappingitembox expand margin_widget window datamodel axis_label glow scrollwidget
soundparam start_sound attachto editbox checkbutton piechart plotline divider dropdown
list drag_drop_target margin minimumsize maximumsize spriteborder framesize bezier
uv_scale translate_uv portrait_button cursorposition color size position resizeparent
layer alpha blend_mode cliprect layoutpolicy texture uv_offset font fontsize
on_start on_finish sound stop_sound datacontext
scrollbar_vertical scrollbar_horizontal marker click_modifiers datacontext_from_model
treemapchart track texticon slider right_click_menu_widget offset inc_button iconsize
drop_target draggable_behavior drag_widget dec_button camera_position camera_near_far
camera_look_at""".split())
# A type or template definition, and a use: a block a name opens (a widget
# instance or a compound property) or the base a `type` inherits from.
GUI_DEFINITION = re.compile(rf"\b(?:type|template)\s+({IDENT})")
GUI_USE = re.compile(rf"\b({IDENT})\s*=\s*\{{|\btype\s+{IDENT}\s*=\s*({IDENT})")


def masks(text: str) -> tuple[str, str]:
    """Comment-free text and syntax-only text; preserve offsets/newlines.

    Quoted hashes/braces (including escaped quotes and multiline strings) are
    never comments or structure. Both masks retain source line numbers.
    """
    def blank(value):
        return re.sub(r"[^\n]", " ", value)
    code = LEX.sub(lambda m: blank(m[0]) if m[0].startswith("#") else m[0], text)
    syntax = LEX.sub(lambda m: blank(m[0]), text)
    return code, syntax


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def depth0_names(text: str) -> tuple[set[str], set[str]]:
    """(defined, merge targets) among a database file's depth-0 keys.

    Defined: a scalar `foo = 1` (a script value can be one), a block, or a
    name behind `INJECT_OR_CREATE:` or `REPLACE_OR_CREATE:`. Merge targets:
    a name behind `INJECT:`, `REPLACE:`, `TRY_INJECT:` or `TRY_REPLACE:`,
    which edits an entry that must exist elsewhere, in the mod or vanilla, so
    only that entry resolves a read. A scripted constant (`@foo = 3`) is
    neither.
    """
    defined: set[str] = set()
    targets: set[str] = set()
    depth = 0
    for token in _DEPTH0_KEY.finditer(masks(text)[1]):
        if token[0] == "{":
            depth += 1
        elif token[0] == "}":
            depth -= 1
        elif depth == 0:
            directive, name = token[1], token[2]
            (defined if directive is None or directive in _CREATING else targets).add(name)
    return defined, targets


def defined_names(text: str) -> set[str]:
    """Names a database file (`common/script_values/` and the like) defines:
    the first half of `depth0_names`. `loc_script_value_audit` and
    `scripts/analysis/check_gui_lint.py` use this too, so they can't disagree
    on what a definition is.

    Whether a merge target's own definition can be found depends on what was
    read: the mod always, vanilla's script values and static modifiers from
    the committed `vanilla_parsed/` snapshot, and vanilla's scripted GUIs and
    custom localization only from game files. `gui_reference_audit` warns
    rather than errs on a merge target it can't confirm for that reason.
    """
    return depth0_names(text)[0]


_BRACE = re.compile(r"[{}]")


def _body_end(syntax: str, start: int) -> int:
    """The offset just past the brace that closes the block whose body starts at `start`; the text's end when none
    does."""
    depth = 1
    for m in _BRACE.finditer(syntax, start):
        depth += 1 if m[0] == "{" else -1
        if not depth:
            return m.end()
    return len(syntax)


def blocks(syntax: str):
    """Yield direct assignment blocks (name, opening offset, body start/end).

    Skipping each balanced body avoids treating a nested key as a definition.
    The caller can recurse into a body explicitly (is_shown, saved_scopes).
    """
    pos = 0
    while m := OPEN.search(syntax, pos):
        end = _body_end(syntax, m.end())
        yield m[1].removeprefix("INJECT:").removeprefix("REPLACE:"), m.start(), m.end(), end - 1
        pos = end


def gui_names(text: str) -> set[str]:
    code, syntax = masks(text)
    names = set(GUI_DEFINITION.findall(syntax))
    # Only root widget names, not arbitrary name properties inside controls.
    for _, _, start, end in blocks(syntax):
        body = code[start:end]
        inner = masks(body)[1]
        for _, opening, _, stop in blocks(inner):
            body = body[:opening] + re.sub(r"[^\n]", " ", body[opening:stop + 1]) + body[stop + 1:]
        names.update(re.findall(r'\bname\s*=\s*"([^"\n]+)"', body))
    return names


@dataclass
class Flag:
    file: str
    line: int
    kind: str
    name: str
    severity: str
    detail: str


@dataclass
class AuditResult(_AuditResult):
    flags: list[Flag] = field(default_factory=list)
    references: dict[str, dict[str, list[dict]]] = field(default_factory=dict)
    files_audited: int = 0

    @property
    def unreviewed(self) -> list[Flag]:
        """The errors: what `--strict` fails on and a reload warns on. The
        audit takes no suppression comment, and a warning is listed, never
        failed."""
        return [f for f in self.flags if f.severity == "error"]

    @property
    def exemptions(self) -> list[Flag]:
        return []

    @property
    def errors(self):
        return sum(f.severity == "error" for f in self.flags)


class Index:
    def __init__(self, root: Path, vanilla: Path | None = None):
        self.root = root
        self.vanilla = vanilla
        if vanilla and (vanilla / "game").is_dir():
            self.vanilla = vanilla / "game"
        self.keys = {kind: set() for kind in (*DIRS, "loc_keys", "gui_types")}
        self.complete = {kind: False for kind in self.keys}
        self.complete["custom_loc"] = True  # mod-only custom localization contract
        self.vanilla_read = set()
        # Kinds whose vanilla definitions were read, from game files or the
        # snapshot, and names the mod only merges into (INJECT:, REPLACE:...).
        self.vanilla_covered = set()
        self.merge_targets = {kind: set() for kind in DIRS}
        self.saved = {}
        self.shown = []
        self.gui_files = {}
        vanilla_gui_uses: set[str] = set()
        for base in (self.vanilla, root):  # mod definitions override vanilla
            if base is None:
                continue
            for kind, directory in DIRS.items():
                folder = base / "common" / directory
                if base == self.vanilla and folder.is_dir():
                    self.complete[kind] = True
                    self.vanilla_read.add(kind)
                    self.vanilla_covered.add(kind)
                for path in sorted(folder.rglob("*.txt")):
                    text = read(path)
                    defined, targets = depth0_names(text)
                    self.keys[kind] |= defined
                    if base == root:
                        self.merge_targets[kind] |= targets
                    if kind == "scripted_guis":
                        code, syntax = masks(text)
                        for name, opening, start, end in blocks(syntax):
                            saved, shown = set(), ""
                            for child, _, a, b in blocks(syntax[start:end]):
                                if child == "saved_scopes":
                                    saved.update(re.findall(IDENT, code[start + a:start + b]))
                                elif child == "is_shown":
                                    shown = syntax[start + a:start + b]
                            self.saved[name] = saved
                            reads = [s for s in sorted(saved) if re.search(r"\bscope:" + re.escape(s) + r"\b", shown)]
                            if reads and base == root:
                                self.shown.append((str(path.relative_to(root)), syntax.count("\n", 0, opening) + 1, name, reads))
            loc_dir = base / "localization" / "english"
            if base == self.vanilla and loc_dir.is_dir():
                self.complete["loc_keys"] = True
            for path in sorted(loc_dir.rglob("*.yml")):
                self.keys["loc_keys"].update(re.findall(r'^\s*([\w.\-]+):\d*\s*"', read(path), re.M))
            gui_dir = base / "gui"
            if base == self.vanilla and gui_dir.is_dir():
                self.complete["gui_types"] = True
            for path in sorted(gui_dir.rglob("*.gui")):
                text = read(path)
                syntax = masks(text)[1]
                self.keys["gui_types"].update(GUI_DEFINITION.findall(syntax))
                if base == self.vanilla:
                    vanilla_gui_uses.update(m[1] or m[2] for m in GUI_USE.finditer(syntax))
                self.gui_files[str(path.relative_to(base))] = gui_names(text)
        # What vanilla's own .gui files use and no file defines: the engine's
        # elements and block properties (`scrollbar_horizontal`, `click_modifiers`).
        # Read from the install, they need no BUILTINS entry and follow each patch
        # (#1271). The mod's own uses don't count: a typo would vouch for itself.
        self.engine_elements = vanilla_gui_uses - self.keys["gui_types"]
        for kind, rel in (("script_values", "common/script_values.json"),
                          ("static_modifiers", "common/modifiers.json"),
                          ("loc_keys", "localization_english.json")):
            path = root / "vanilla_parsed" / rel
            if path.is_file():
                data = json.loads(path.read_text(encoding="utf-8"))
                self.keys[kind].update(data)
                self.complete[kind] = True
                self.vanilla_covered.add(kind)


def scripted_call_scopes(expr: str):
    """Bind scopes to the literal receiver of each method call in an expression.

    Keep separate receivers separate even inside Concatenate/Select strings.
    Quotes in fixed-point literals do not affect parenthesis matching.
    """
    pattern = re.compile(r"GetScriptedGui\(\s*'([^']+)'\s*\)\s*\.\w+\s*\(")
    for call in pattern.finditer(expr):
        depth, end = 1, call.end()
        quoted = False
        while end < len(expr) and depth:
            char = expr[end]
            if char == "'":
                quoted = not quoted
            elif not quoted:
                depth += {"(": 1, ")": -1}.get(char, 0)
            end += 1
        for scope in re.finditer(r"\bAddScope\(\s*'([^']+)'", expr[call.end():end]):
            yield call[1], scope[1], call.end() + scope.start()


def configured_vanilla() -> Path | None:
    import path_constants
    try:
        path = Path(path_constants.base_game_path)
    except RuntimeError:
        return None
    return path if path.is_dir() else None


def audit(mod_path: str | Path | None = None, vanilla_path: str | Path | None = None) -> AuditResult:
    root = Path(mod_path) if mod_path is not None else Path(__file__).resolve().parent
    index = Index(root, Path(vanilla_path) if vanilla_path is not None else configured_vanilla())
    result = AuditResult()

    def flag(file, line, kind, name, severity, detail):
        result.flags.append(Flag(file, line, kind, name, severity, detail))

    def reference(file, line, kind, name, vanillas=False):
        resolved = name in index.keys[kind]
        result.references[file].setdefault(kind, []).append({"name": name, "line": line, "resolved": resolved})
        if not resolved:
            complete = index.complete[kind] or (kind == "scripted_guis" and name not in VANILLA_SCRIPTED_GUIS)
            if kind == "custom_loc" and name in VANILLA_CUSTOM_LOC and kind not in index.vanilla_read:
                complete = False
            # The mod only INJECTs/REPLACEs it, and vanilla's definitions of
            # this kind weren't read: presumably vanilla's, unconfirmable here.
            presumed = name in index.merge_targets.get(kind, ()) and kind not in index.vanilla_covered
            severity = "error" if complete and not presumed and not vanillas else "warn"
            detail = ("unresolved" if severity == "error"
                      else VANILLAS_DETAIL if vanillas
                      else "only an INJECT/REPLACE names it; presumed vanilla, can't confirm offline" if presumed
                      else "unresolved; vanilla category unavailable")
            flag(file, line, kind, name, severity, detail)

    for path in sorted((root / "gui").rglob("*.gui")):
        file = str(path.relative_to(root))
        result.files_audited += 1
        result.references[file] = {kind: [] for kind in CALLS}
        raw = path.read_bytes()
        if not raw.startswith(BOM):
            flag(file, 1, "bom", "UTF-8 BOM", "error", "missing")
        text = raw.decode("utf-8-sig")
        code, syntax = masks(text)
        newlines = [m.start() for m in re.finditer("\n", text)]
        def line(offset):
            return bisect_left(newlines, offset) + 1
        # Track properties per actual brace block, including inline blocks.
        stack = [False]
        for m in re.finditer(r"[{}]|\bvisible\s*=", syntax):
            if m[0] == "{":
                stack.append(False)
            elif m[0] == "}":
                if len(stack) == 1:
                    flag(file, line(m.start()), "braces", "}", "error", "closing brace without opener")
                else:
                    stack.pop()
            else:
                if stack[-1]:
                    flag(file, line(m.start()), "duplicate_visible", "visible", "error", "second property in the same block")
                stack[-1] = True
        if len(stack) > 1:
            flag(file, line(len(text)), "braces", "{", "error", f"{len(stack) - 1} unclosed blocks")
        for kind, call in CALLS.items():
            for m in re.finditer(rf"\b{call}\(\s*'([^']+)'\s*\)", code):
                reference(file, line(m.start()), kind, m[1])
        # A full-file override whose vanilla base is committed (test_fixtures/vanilla_gui/<same name>) keeps
        # vanilla's lines as they are: a key one of them names is vanilla's reference, whatever it resolves to.
        fixture = root / VANILLA_GUI_FIXTURES / path.name
        vanilla_lines = ({ln.strip() for ln in fixture.read_text(encoding="utf-8-sig").splitlines()}
                         if path.parent == root / "gui" and fixture.is_file() else set())
        source_lines = text.splitlines()
        for m in re.finditer(r'\b(?:text|tooltip|default_format|header|desc)\s*=\s*"([A-Za-z_][\w.\-]*)"', code):
            ln = line(m.start())
            reference(file, ln, "loc_keys", m[1], vanillas=source_lines[ln - 1].strip() in vanilla_lines)
        # Only actual widget instances and inheritance bases, outside strings.
        for m in GUI_USE.finditer(syntax):
            name = m[1] or m[2]
            if name not in BUILTINS and name not in index.engine_elements:
                reference(file, line(m.start()), "gui_types", name)
        # Literal GetScriptedGui calls bind scopes exactly. ScriptedGui via a
        # type's overridable datacontext cannot be statically bound: warn only.
        for string in re.finditer(r'"(?:\\.|[^"\\])*"', code, re.S):
            expr = string[0]
            scopes = list(re.finditer(r"\bAddScope\(\s*'([^']+)'", expr))
            if not scopes:
                continue
            bound = set()
            for name, scope, offset in scripted_call_scopes(expr):
                bound.add(offset)
                if name in index.saved and scope not in index.saved[name]:
                    flag(file, line(string.start() + offset), "saved_scopes", scope, "error", f"not declared by {name}")
            if "ScriptedGui." in expr:
                for scope in scopes:
                    if scope.start() not in bound:
                        flag(file, line(string.start() + scope.start()), "saved_scopes", scope[1], "warn", "dynamic ScriptedGui datacontext; binding needs review")
    # Mounts refer to names in this exact file, not the global type registry.
    for path in sorted((root / "common/journal_entries").rglob("*.txt")):
        text = read(path)
        code, syntax = masks(text)
        for m in re.finditer(r"\bwidget\s*=\s*\{", syntax):
            end = _body_end(syntax, m.end())
            body = code[m.end():end - 1]
            fields = dict(re.findall(r'\b(gui|name)\s*=\s*"([^"\n]+)"', body))
            file, ln = str(path.relative_to(root)), text.count("\n", 0, m.start()) + 1
            gui, name = fields.get("gui"), fields.get("name")
            if not gui or not name:
                flag(file, ln, "mount", gui or name or "widget", "error", "mount needs quoted gui and name")
            elif gui not in index.gui_files:
                flag(file, ln, "mount", gui, "error", "GUI file does not exist")
            elif name not in index.gui_files[gui]:
                flag(file, ln, "mount", name, "error", f"no named root widget/type in {gui}")
    for file, ln, name, scopes in index.shown:
        flag(file, ln, "is_shown_scope", name, "warn", f"is_shown reads saved scopes {', '.join(scopes)}; verify visibility context (gotcha #22)")
    return result


def render_report(result: AuditResult) -> str:
    lines = ["# GUI reference audit report", "", "Generated by `gui_reference_audit.py`; do not hand-edit.", "",
             "Missing vanilla categories and dynamic saved-scope bindings are warnings.",
             "`--strict` fails only on errors. The CLI does not write this report.", ""]
    for severity, heading in (("error", "Errors"), ("warn", "Warnings")):
        lines += [f"## {heading}", ""]
        entries = [f for f in result.flags if f.severity == severity]
        if not entries:
            lines += ["_None._", ""]
        else:
            # Group repeats without losing source locations or names.
            groups = {}
            for f in entries:
                groups.setdefault((f.file, f.kind, f.name, f.detail), []).append(f.line)
            for (file, kind, name, detail), locations in groups.items():
                nums = ", ".join(map(str, sorted(set(locations))))
                lines.append(f"- `{file}` lines {nums}: **{kind}** `{name}` — {detail}")
            lines.append("")
    lines += [f"Errors: {result.errors}; warnings: {len(result.flags) - result.errors}.", ""]
    return "\n".join(lines)


def regenerate(mod_state) -> dict:
    # Use the same raw-source scanner as CI; no dependency on parsed .gui data.
    import path_constants
    result = audit(path_constants.mod_path)
    write_text(str(Path(path_constants.mod_path) / "docs/engine/gui_reference_report.md"),
               render_report(result))
    return {"files_audited": result.files_audited, "unreviewed": result.errors,
            "warnings": len(result.flags) - result.errors, "total_flags": len(result.flags)}


def main(argv=None) -> int:
    """Print the report; `--strict` exits 1 on an error."""
    def add_arguments(parser) -> None:
        parser.add_argument("--mod-path", type=Path)
        parser.add_argument("--vanilla-path", type=Path)

    return cli_main(lambda args: audit(args.mod_path, args.vanilla_path),
                    lambda result, args: render_report(result),
                    argv=argv, description=__doc__, add_arguments=add_arguments,
                    strict_help="Exit 1 on an error; warnings never fail.")


if __name__ == "__main__":
    raise SystemExit(main())
