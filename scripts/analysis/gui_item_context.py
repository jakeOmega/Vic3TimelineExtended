"""Text drawn in an item of a list reads only that item's data (#2462).

A widget drawn as an item of a `datamodel = "[...GetList('x')]"` reads the
panel's `Country` in its own properties, and so does a loc key its `text` names
directly. A `tooltip`'s key, and a key `SelectLocalization` picks, get a fresh
set of data contexts instead: the item's `Scope`, what the item's own widgets
set with `datacontext`, and no more. A key that reads another there draws a
blank and logs four lines a draw ("New data types does not contain a 'Country'
data context"): three Private Actors keys did on 2026-12-08, one of them 1,014
times in a session. GUI guide, gotchas #24 and #53.

`findings` walks every `.gui` tree, through `using`, the mod's types and
`blockoverride`s, and judges only the lists whose item is a `Scope` (a script
list): the type of another datamodel's item is not known offline, so nothing
under one is judged. Imported by `check_gui_lint.py`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from gui_tree import Node, Prop

SCRIPT_LIST = re.compile(r"\.GetList\(\s*'[^']*'\s*\)")
WIDGET_KEY = re.compile(r"[\w.\-]+")
SPLICE = re.compile(r"\$([\w.\-]+)(?:\|[^$]*)?\$")
# Not data contexts though they look like one: helpers and constants that need none.
CONTEXT_FREE = frozenset({"Concept", "GuiScope", "Glossary", "TimeKeeper", "PdxGuiWidget", "Localize",
                          "SelectLocalization", "AddLocalizationIf", "AddTextIf", "Concatenate"})
# The type the last step of a `datacontext` chain gives, where the step's own name does not say it.
STEP_TYPE = {"Player": "Country", "Owner": "Country", "TopOverlord": "Country", "Overlord": "Country",
             "ActiveLaw": "Law", "PlayerJournalEntry": "JournalEntry"}


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    key: str
    root: str
    how: str
    named: str = ""


@dataclass
class _Env:
    """What a node inherits: the types being expanded, the overrides that fill
    its blocks, the item's data contexts (None outside a judged item), and the
    file the markup is in."""
    path: str
    given: frozenset | None = None
    overrides: dict = field(default_factory=dict)
    stack: tuple = ()

    def having(self, **kw) -> _Env:
        return _Env(**{**self.__dict__, **kw})


def context_type(expr: str) -> str:
    """The type a `datacontext = "[...]"` puts in the data: `ScriptContainer`
    for `Scope.GetScriptContainer`, `Country` for `...GetState.GetOwner`."""
    body = re.sub(r"\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)", "", expr.strip().strip("[]").strip())
    step = body.split(".")[-1].strip()
    if step in ("Self", "AccessSelf"):
        step = body.split(".")[-2].strip() if "." in body else step
    name = re.sub(r"^(?:Get|Access)", "", step)
    return STEP_TYPE.get(name, name)


class ItemContexts:
    def __init__(self, trees, loc, loc_roots, loc_args, bracket_exprs):
        """`trees` is {path: gui_tree.Node}, `loc` {key: value}; the three
        functions are check_gui_lint's readers of a loc value."""
        self.trees, self.loc = trees, loc
        self.loc_roots, self.loc_args, self.bracket_exprs = loc_roots, loc_args, bracket_exprs
        self.types: dict[str, tuple[str, Node]] = {}
        self.templates: dict[str, tuple[str, Node]] = {}
        for path in sorted(trees):
            for node in trees[path].walk():
                if node.kind == "type" and node.name:
                    self.types[node.name] = (path, node)
                elif node.kind == "template" and node.name:
                    self.templates[node.name] = (path, node)
        self._roots: dict[str, dict[str, str]] = {}
        self._lists: dict[str, bool] = {}
        self.found: set[Finding] = set()
        # guard the guard: how many tooltips and picks in an item were read
        self.judged = 0

    def run(self) -> list[Finding]:
        for path, tree in self.trees.items():
            self._body(tree, _Env(path))
        return sorted(self.found, key=lambda f: (f.path, f.line, f.key, f.root))

    # -- loc ----------------------------------------------------------------
    def key_roots(self, key: str) -> dict[str, str]:
        """{data context: the key that reads it} for all the text `key` draws,
        through its `$key$` splices and the keys its expressions quote."""
        if key not in self._roots:
            out: dict[str, str] = {}
            seen, stack = set(), [key]
            while stack:
                k = stack.pop()
                if k in seen or k not in self.loc:
                    continue
                seen.add(k)
                value = self.loc[k]
                for root in self.loc_roots(value):
                    if root not in CONTEXT_FREE:
                        out.setdefault(root, k)
                stack += SPLICE.findall(value)
                for expr in self.bracket_exprs(value):
                    stack += self.loc_args(expr)
            self._roots[key] = out
        return self._roots[key]

    # -- markup -------------------------------------------------------------
    def _has_list(self, name: str) -> bool:
        """Whether a type or template, or anything it is built from, draws a
        list (its `datamodel` may come from the use's `blockoverride`, so an
        `item` counts too): outside an item, only those need expanding per use."""
        if name not in self._lists:
            self._lists[name] = False
            _, node = self.types.get(name) or self.templates[name]
            self._lists[name] = any(n.kind == "item" for n in node.walk()) or any(
                (p.key == "datamodel" and SCRIPT_LIST.search(p.value))
                or (p.key == "using" and p.value in self.templates and self._has_list(p.value))
                for n in node.walk() for p in n.props) or any(
                ref in self.types and self._has_list(ref)
                for n in node.walk() for ref in (n.kind, n.base) if ref != name)
        return self._lists[name]

    def _parts(self, node: Node, env: _Env):
        """(props, child widgets) of `node` as (thing, env) pairs, with its
        `using`s, its type's body and base, and its blocks filled in."""
        props: list[tuple[Prop, _Env]] = []
        children: list[tuple[Node, _Env]] = []
        overrides = dict(env.overrides)
        for c in node.children:
            if c.kind == "blockoverride":
                # the outermost use wins, as in the engine
                overrides.setdefault(c.name, (c, env))
        ref = node.base if node.kind == "type" else node.kind
        if ref in self.types and ref not in env.stack and (env.given is not None or self._has_list(ref)):
            path, body = self.types[ref]
            p, ch = self._parts(body, env.having(path=path, overrides=overrides, stack=(*env.stack, ref)))
            props += p
            children += ch
        self._own(node, env, props, children)
        return props, children

    def _own(self, node, env, props, children):
        for p in node.props:
            if p.key == "using" and p.value in self.templates and p.value not in env.stack:
                path, body = self.templates[p.value]
                self._own(body, env.having(path=path, stack=(*env.stack, p.value)), props, children)
            else:
                props.append((p, env))
        for c in node.children:
            if c.kind == "blockoverride":
                continue
            if c.kind == "block":
                body, at = env.overrides.get(c.name, (c, env))
                if ("block", id(body)) in env.stack:
                    continue
                self._own(body, at.having(given=env.given, stack=(*at.stack, ("block", id(body)))), props, children)
            else:
                children.append((c, env))

    def _body(self, node: Node, env: _Env):
        props, children = self._parts(node, env)
        given = env.given
        model = None
        for p, _ in props:
            if p.key == "datamodel":
                model = p.value
            elif p.key == "datacontext" and given is not None:
                given = given | {context_type(p.value)}
        if given is not None:
            for p, at in props:
                self._judge(p, at, given)
        item = given
        if model is not None:
            item = frozenset({"Scope"}) if SCRIPT_LIST.search(model) else None
        for child, at in children:
            # a grid's `item = { }` holds what the datamodel repeats; its other children stay the panel's
            self._body(child, at.having(given=item if child.kind == "item" or model is None else given))

    def _judge(self, prop: Prop, env: _Env, given: frozenset):
        if prop.key == "tooltip":
            how = "tooltip"
        elif prop.key == "text":
            how = "SelectLocalization pick"
        else:
            return
        if WIDGET_KEY.fullmatch(prop.value):
            keys = [prop.value] if how == "tooltip" else []
        else:
            keys = [k for e in self.bracket_exprs(prop.value) for k in self.loc_args(e)]
        for key in keys:
            self.judged += 1
            for root, named in self.key_roots(key).items():
                if root not in given:
                    self.found.add(Finding(env.path, prop.line, key, root, how, "" if named == key else named))


def message(f: Finding) -> str:
    through = f" (through '{f.named}')" if f.named else ""
    return (f"'{f.key}' reads {f.root}{through}, which a {f.how} in a datamodel item does not have: it draws blank and "
            f"logs \"New data types does not contain a '{f.root}' data context\" at every draw. Set the datacontext "
            f"on a widget inside the item, read a global (GetPlayer), or give each choice its own widget whose text "
            f"names the key (gotchas #24 and #53)")
