"""The assimilation cultures' yearly pass: who is taken, what each pop becomes, and the shape of the walk.

Design: docs/superpowers/archive/specs/2026-11-25-assimilation-cultures-design.md, § The pass and § The rule; the plan's
Task 5 holds the names. Once a year, from each country's own pulse and under every setting of the rule, the pass
walks the country's incorporated states where a culture of another heritage group lives. In each it picks the host,
the owner's primary culture with the most people there (the capital's host where none lives there, worked out once a
pass), and walks the pops it takes: a culture that shares no heritage group with any primary culture, outside its
homeland unless the state allows that, at an acceptance status the owner's laws let assimilate. What a taken pop
becomes is the outcome table, where "local" is the state's local culture for the pop's heritage group, "targets" the
host language's hybrids, "cross" the owner's crossing share and "blocked" Ancestral Citizenship's bool:

    mode               speaks host  targets  local  becomes          fraction               not when
    1 Hybrid Cultures  no           any      > 0    te_hc_l_<group>  te_hc_pop_step         never
    1                  no           1        0      te_hc_t_<group>  te_hc_pop_step         never
    1                  no           0        0      te_hc_host       te_hc_pop_cross_step   blocked, slave, cross 0
    1                  yes          any      any    te_hc_host       te_hc_pop_cross_step   blocked, slave, cross 0
    2 Unrestricted     any          any      any    te_hc_host       te_hc_pop_step         blocked, slave
    3 None             any          any      any    te_hc_host       te_hc_pop_cross_step   blocked, slave, cross 0

and nothing converts in a state with no host. The local culture is found by trait in every state, so no culture is
named: one with people in the country, of the pop's heritage group, speaking the host's language, whose homeland is
this state or a state the owner holds that is also a primary culture's homeland. Under Unrestricted, a pop the engine
is moving within its heritage group (has_ongoing_assimilation) into a receiver in the state is left to the engine,
and as many people of the receiver join the host after the walk (RedirectTest, #2591).

The script can't run offline, so a small interpreter (`Interp`) runs it over a stub world of countries, states,
pops and cultures. It models if/else_if/else and trigger_if, limits with AND/OR/NOT/NOR/NAND, local variables,
saved scopes, a scope's variable lists, the scope links and scope iterators the pass needs, script values, and
scripted effects and triggers with $ARG$ substitution, and it records each change_pop_culture. A culture's community
in a state is its having pops there, and its acceptance delta there a number the world holds, which add_acceptance
moves and records. Anything else raises
NotModeled naming it, so a
script that does something these tests don't model fails rather than passing untested; an error the interpreter can
see (a read of an unset local or of a scope never saved, a call whose arguments don't match its callee) raises
ScriptBug. Helpers other tasks own, or that are tested on their own, are stood in for where named: te_hcg_save_targets
(generated, Task 3) always, and te_hc_pick_host and te_hc_find_locals in the outcome table.

Run: python3 -m pytest test_assimilation_cultures_pass.py
"""

import math
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import assimilation_cultures_config as cfg  # noqa: E402
import vanilla_parsed  # noqa: E402

EFFECTS = ROOT / "common/scripted_effects/te_assimilation_culture_effects.txt"
TRIGGERS = ROOT / "common/scripted_triggers/te_assimilation_culture_triggers.txt"
VALUES = ROOT / "common/script_values/te_assimilation_culture_values.txt"
ON_ACTIONS = ROOT / "common/on_actions/te_assimilation_culture_on_actions.txt"
PASS_FILES = (EFFECTS, TRIGGERS, VALUES, ON_ACTIONS)

GROUPS = tuple(group.key for group in cfg.GROUPS)
STATUSES = ("violent_hostility", "cultural_erasure", "open_prejudice", "second_rate_citizen", "full_acceptance")
# An acceptance well inside each status (vanilla's acceptance_status_2 to _5 are 20, 40, 60, 80).
ACCEPTANCE_IN = dict(zip(STATUSES, (10.0, 30.0, 50.0, 70.0, 90.0)))
SHARE = "country_cross_heritage_assimilation_add"
BLOCKED = "country_cross_heritage_assimilation_blocked_bool"
HOMELAND_BOOL = "state_allow_assimilation_in_homeland_bool"
STATE_MULT = "state_assimilation_mult"
STEP, CROSS_STEP = "te_hc_pop_step", "te_hc_pop_cross_step"
MODIFIERS = {
    "country": {SHARE, BLOCKED}
    | {f"country_allow_assimilation_{status}_bool" for status in STATUSES}
    | {f"country_assimilation_{status}_mult" for status in STATUSES},
    "state": {STATE_MULT, HOMELAND_BOOL},
}
RULE_WORDS = ("has_game_rule", "te_hc_mode_hybrid", "te_hc_mode_none", "local_var:te_hc_mode")
# Task 6's once-a-game self-checks (the house name is te_<system>_chk_*): run nowhere here. A call is recorded and
# skipped, and a global variable reads as set, so a check behind `NOT = { has_global_variable = ... }` stays shut.
SELF_CHECK = re.compile(r"^te_hc_(chk|self_?check)")


# ---------------------------------------------------------------------------------------------------------------
# Reading script
# ---------------------------------------------------------------------------------------------------------------

def read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def strip_comments(text):
    lines = []
    for line in text.splitlines():
        quoted = False
        for i, ch in enumerate(line):
            if ch == '"':
                quoted = not quoted
            elif ch == "#" and not quoted:
                line = line[:i]
                break
        lines.append(line)
    return "\n".join(lines)


def code(path):
    return strip_comments(read(path))


OPS = ("=", "?=", "!=", "<", "<=", ">", ">=", "==")
_TOKEN = re.compile(r'"(?:[^"\\\n]|\\.)*"|[{}]|\?=|!=|<=|>=|==|[=<>]|[^\s{}=<>!?"]+')


class Node:
    """One statement: `key op value`, `key op { children }`, or a bare word (op None)."""

    __slots__ = ("key", "op", "value", "children")

    def __init__(self, key, op=None, value=None, children=None):
        self.key, self.op, self.value, self.children = key, op, value, children

    def child(self, key):
        return next((c for c in self.children or () if c.key == key), None)

    def __repr__(self):
        if self.children is None:
            return " ".join(part for part in (self.key, self.op, self.value) if part)
        return f"{self.key} {self.op} {{ {' '.join(map(repr, self.children))} }}"


def parse(text):
    tokens = _TOKEN.findall(text)
    pos = 0

    def block(top):
        nonlocal pos
        nodes = []
        while pos < len(tokens):
            tok = tokens[pos]
            pos += 1
            if tok == "}":
                if top:
                    raise ValueError("an unbalanced }")
                return nodes
            if tok == "{":
                nodes.append(Node(None, None, None, block(False)))
            elif pos < len(tokens) and tokens[pos] in OPS:
                op = tokens[pos]
                pos += 1
                if pos >= len(tokens):
                    raise ValueError(f"{tok} {op} at the end of the text")
                if tokens[pos] == "{":
                    pos += 1
                    nodes.append(Node(tok, op, None, block(False)))
                else:
                    nodes.append(Node(tok, op, tokens[pos]))
                    pos += 1
            else:
                nodes.append(Node(tok))
        if not top:
            raise ValueError("an unclosed {")
        return nodes

    return block(True)


def top_level(path):
    """Each top-level `name = { ... }` or `name = value` of a script file: name -> ("block", body text) or
    ("scalar", value). A name defined twice fails: the engine keeps one and drops the other without a word."""
    text = code(path)
    toks = list(_TOKEN.finditer(text))
    defs, depth, i = {}, 0, 0
    while i < len(toks):
        tok = toks[i].group()
        if tok == "{":
            depth += 1
        elif tok == "}":
            depth -= 1
        elif depth == 0 and i + 2 < len(toks) and toks[i + 1].group() == "=":
            if tok in defs:
                raise ScriptBug(f"{Path(path).name}: {tok} is defined twice; the engine keeps only one")
            opening = toks[i + 2]
            if opening.group() == "{":
                level, j = 1, i + 3
                while level:
                    level += {"{": 1, "}": -1}.get(toks[j].group(), 0)
                    j += 1
                defs[tok] = ("block", text[opening.end():toks[j - 1].start()])
                i = j
                continue
            defs[tok] = ("scalar", opening.group())
            i += 3
            continue
        i += 1
    return defs


def words(text):
    return " ".join(text.split())


def body_text(path, name):
    form, text = top_level(path)[name]
    assert form == "block", name
    return text


def walk_nodes(nodes):
    for node in nodes:
        yield node
        if node.children:
            yield from walk_nodes(node.children)


# ---------------------------------------------------------------------------------------------------------------
# The interpreter
# ---------------------------------------------------------------------------------------------------------------

class NotModeled(Exception):
    """The script does something the interpreter does not model: extend the interpreter, or reconsider the script."""


class ScriptBug(AssertionError):
    """An error the engine would make of this script: a read of an unset local or of a scope never saved, a call
    whose arguments don't match its callee, a statement in the wrong scope."""


class Missing(Exception):
    """A saved scope or link that does not exist; `exists` reads it as false, anything else as a ScriptBug."""


_VANILLA_VALUES = None


def vanilla_values():
    """Vanilla's acceptance_status_1 to _5 (0, 20, 40, 60, 80), from the committed snapshot."""
    global _VANILLA_VALUES
    if _VANILLA_VALUES is None:
        snapshot = vanilla_parsed.load(str(ROOT / "vanilla_parsed")).data["Script Values"]
        _VANILLA_VALUES = {}
        for key, value in snapshot.items():
            if re.fullmatch(r"acceptance_status_\d", key):
                _VANILLA_VALUES[key] = float(value[1] if isinstance(value, (tuple, list)) else value)
    return _VANILLA_VALUES


def status_of(acceptance):
    thresholds = vanilla_values()
    status = STATUSES[0]
    for number, name in enumerate(STATUSES[1:], start=2):
        if acceptance >= thresholds[f"acceptance_status_{number}"]:
            status = name
    return status


class Script:
    """The pass's three script files (the on_action is read as text). Scripted bodies are parsed once per argument
    set, after $ARG$ substitution as the engine does it."""

    def __init__(self):
        self.effects = top_level(EFFECTS)
        self.triggers = top_level(TRIGGERS)
        self.values = top_level(VALUES)
        self._parsed = {}

    def body(self, kind, name, args=None):
        table = {"effect": self.effects, "trigger": self.triggers, "value": self.values}[kind]
        if name not in table:
            raise NotModeled(f"no scripted {kind} {name} in the pass's files (a stand-in may be missing)")
        form, text = table[name]
        if form != "block":
            raise NotModeled(f"the scripted {kind} {name} is not a block")
        args = args or {}
        key = (kind, name, tuple(sorted(args.items())))
        if key not in self._parsed:
            used, given = set(re.findall(r"\$(\w+)\$", text)), set(args)
            if used != given:
                raise ScriptBug(f"{name} uses ${'$, $'.join(sorted(used))}$ but the call passes {sorted(given)}")
            for arg, value in args.items():
                text = text.replace(f"${arg}$", value)
            self._parsed[key] = parse(text)
        return self._parsed[key]


class Ent:
    def __init__(self, eid, kind, **attrs):
        self.id, self.kind = eid, kind
        self.__dict__.update(attrs)

    def __repr__(self):
        return self.id


class World:
    """Countries, states, state regions, pops and cultures, by id. `mode` is the rule's setting (1 Hybrid Cultures,
    2 Unrestricted, 3 None), read only through the two mode triggers."""

    def __init__(self, mode=2):
        self.mode = mode
        self.ents = {}
        self.deltas = {}    # (state, culture) -> the culture's community acceptance delta in that state
        self.acceptance = {}    # (state, culture) -> its acceptance there; default 100 primary, 50 otherwise

    def add(self, eid, kind, **attrs):
        assert eid not in self.ents, eid
        self.ents[eid] = Ent(eid, kind, **attrs)
        return eid

    def culture(self, eid, group, language, heritage=None, homelands=(), fervor=0.0):
        return self.add(eid, "culture", group=group, language=language, heritage=heritage or f"heritage_{eid}",
                        homelands=set(homelands), fervor=fervor)

    def country(self, eid, primaries, capital=None, modifiers=None, cultures=None):
        return self.add(eid, "country", primaries=list(primaries), capital=capital, modifiers=dict(modifiers or {}),
                        cultures=cultures)

    def state(self, eid, owner, region=None, incorporated=True, modifiers=None, **facts):
        region = region or f"R_{eid}"
        if region not in self.ents:
            self.add(region, "region")
        return self.add(eid, "state", owner=owner, region=region, incorporated=incorporated,
                        modifiers=dict(modifiers or {}), pops=[], facts=facts)

    def pop(self, eid, state, culture, size=1000, acceptance=90.0, radicals=0.0, slave=False, assimilating=False):
        """`assimilating` is the engine's has_ongoing_assimilation: the define keeps a pop of another heritage group
        than the primary cultures inside its own group, so for one of those it means a step within the group."""
        self.ents[state].pops.append(eid)
        return self.add(eid, "pop", state=state, culture=culture, size=size, acceptance=acceptance,
                        radicals=radicals, slave=slave, assimilating=assimilating)

    def state_acceptance(self, sid, cid):
        if (sid, cid) in self.acceptance:
            return float(self.acceptance[(sid, cid)])
        return 100.0 if cid in self.ents[self.ents[sid].owner].primaries else 50.0

    def of_kind(self, kind):
        return [e for e in self.ents.values() if e.kind == kind]

    def link(self, eid, name):
        e = self.ents[eid]
        if name == "owner" and e.kind == "state":
            return e.owner
        if name == "owner" and e.kind == "pop":
            return self.ents[e.state].owner
        if name == "state" and e.kind == "pop":
            return e.state
        if name == "culture" and e.kind == "pop":
            return e.culture
        if name == "capital" and e.kind == "country":
            return e.capital
        if name == "state_region" and e.kind == "state":
            return e.region
        raise NotModeled(f"the link {name} from a {e.kind}")

    def state_cultures(self, sid):
        out = []
        for pid in self.ents[sid].pops:
            if self.ents[pid].culture not in out:
                out.append(self.ents[pid].culture)
        return out

    def country_cultures(self, cid):
        country = self.ents[cid]
        if country.cultures is not None:
            return list(country.cultures)
        out = []
        for state in self.of_kind("state"):
            if state.owner == cid:
                out += [c for c in self.state_cultures(state.id) if c not in out]
        return out

    def primary_homelands(self, cid):
        return set().union(*(self.ents[c].homelands for c in self.ents[cid].primaries))

    def items(self, eid, what):
        e = self.ents[eid]
        states = self.of_kind("state")
        if what == "scope_state" and e.kind == "country":
            return [s.id for s in states if s.owner == eid]
        if what == "scope_pop" and e.kind == "state":
            return list(e.pops)
        if what == "scope_pop" and e.kind == "culture":
            return [p.id for p in self.of_kind("pop") if p.culture == eid]
        if what == "scope_pop" and e.kind == "country":
            return [pid for s in states if s.owner == eid for pid in s.pops]
        if what == "scope_culture" and e.kind == "state":
            return self.state_cultures(eid)
        if what == "scope_culture" and e.kind == "country":
            return self.country_cultures(eid)
        if what == "primary_culture" and e.kind == "country":
            return list(e.primaries)
        if what == "scope_homeland_state" and e.kind == "culture":
            return [s.id for s in states if s.region in e.homelands]
        if what == "scope_homeland_state" and e.kind == "country":
            return [s.id for s in states if s.region in self.primary_homelands(eid)]
        raise NotModeled(f"the iterator over {what} from a {e.kind}")

    def modifier(self, eid, name):
        e = self.ents[eid]
        if name not in MODIFIERS.get(e.kind, ()):
            raise NotModeled(f"modifier:{name} read on a {e.kind}")
        return float(e.modifiers.get(name, 0.0))


LINKS = ("owner", "state", "culture", "capital", "state_region")
_DELTA_READ = re.compile(r'"cultural_acceptance_delta\((scope:\w+)\)"')
_ACCEPTANCE_READ = re.compile(r'"state_cultural_acceptance\((scope:\w+)\)"')
VALUE_READS = {"pop_radical_fraction": "pop", "total_size": "pop", "pop_acceptance": "pop",
               "culture_current_fervor": "culture"}
_ITERATOR = re.compile(r"^(every|random|ordered|any)_(scope_state|scope_pop|scope_culture|primary_culture"
                       r"|scope_homeland_state)$")
_COMPARE = {
    "=": lambda a, b: math.isclose(a, b, abs_tol=1e-9), "==": lambda a, b: math.isclose(a, b, abs_tol=1e-9),
    "?=": lambda a, b: math.isclose(a, b, abs_tol=1e-9), "!=": lambda a, b: not math.isclose(a, b, abs_tol=1e-9),
    "<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b,
}
_VALUE_OPS = {
    "value": lambda total, v: v, "add": lambda total, v: total + v, "subtract": lambda total, v: total - v,
    "multiply": lambda total, v: total * v, "min": lambda total, v: max(total, v),
    "max": lambda total, v: min(total, v),
}


def is_scope_path(token):
    return bool(token) and all(seg in LINKS or seg in ("this", "prev", "root") or seg.startswith(("scope:", "var:"))
                               for seg in token.split("."))


class Interp:
    """Runs scripted effects, triggers and values over a World. `stack` is the scope chain, the root first: `prev`
    is the scope before the current one, `root` the first. Stand-ins take (interp, stack, args)."""

    def __init__(self, script, world, effects=None, triggers=None, values=None, locals_=None, saved=None):
        self.script, self.world = script, world
        self.stand_in_effects = dict(effects or {})
        self.stand_in_triggers = {
            "te_hc_mode_hybrid": lambda i, stack, args: i.world.mode == 1,
            "te_hc_mode_none": lambda i, stack, args: i.world.mode == 3,
        }
        self.stand_in_triggers.update(triggers or {})
        self.value_overrides = dict(values or {})
        self.locals = dict(locals_ or {})
        self.saved = dict(saved or {})
        self.lists = {}         # (entity, list name) -> the entities on that entity's variable list
        self.conversions = []   # (pop, target token, the scope it named, value token)
        self.acceptance_adds = []   # (state, culture, the amount added)
        self.calls = []         # (effect name, scope) for every te_hc_ or te_hcg_ effect run or stood in for
        self.walks = []         # (iterator, scope walked, effects running, scope stack)
        self.callstack = []
        self.after = {}         # effect name -> fn(interp, stack), run when that effect returns
        self.vars = {}          # (state, name) -> the scope it names or the value it held when set

    # -- entry points --

    def run_effect(self, name, stack, args=None):
        node = Node(name, "=", "yes") if not args else Node(name, "=", None, [Node(k, "=", v) for k, v in args.items()])
        self.call_effect(name, node, stack)

    def trigger(self, name, stack, args=None):
        node = Node(name, "=", "yes") if not args else Node(name, "=", None, [Node(k, "=", v) for k, v in args.items()])
        return self.call_trigger(name, node, stack)

    def value(self, name, stack):
        return self.read_value(name, stack)

    def ent(self, eid):
        return self.world.ents[eid]

    # -- effects --

    def run(self, nodes, stack):
        chain, taken = False, False
        for n in nodes:
            k = n.key
            if k in ("if", "else_if"):
                if n.children is None:
                    raise ScriptBug(f"{k} = {n.value}: not a block")
                if k == "if":
                    chain, taken = True, False
                elif not chain:
                    raise ScriptBug("an else_if with no if before it")
                if not taken:
                    limit = n.child("limit")
                    if limit is None:
                        raise NotModeled(f"an {k} with no limit")
                    if self.holds(limit.children, stack):
                        taken = True
                        self.run([c for c in n.children if c.key != "limit"], stack)
                continue
            if k == "else":
                if not chain:
                    raise ScriptBug("an else with no if before it")
                if not taken:
                    self.run(n.children, stack)
                chain = False
                continue
            chain = False
            self.effect(n, stack)

    def effect(self, n, stack):
        k, cur = n.key, stack[-1]
        if k is None or n.op is None:
            raise NotModeled(f"the bare {n!r} in an effect")
        if k == "limit":
            raise ScriptBug("a limit outside an if or an iterator")
        if k == "set_local_variable":
            if n.children is None or n.child("name") is None or n.child("value") is None:
                raise NotModeled(f"set_local_variable in a form other than {{ name = X value = Y }}: {n!r}")
            self.locals[n.child("name").value] = self.operand(n.child("value"), stack)
        elif k == "change_local_variable":
            name = n.child("name").value if n.children and n.child("name") else None
            if name is None:
                raise NotModeled(f"change_local_variable in a form other than {{ name = X add = Y }}: {n!r}")
            if name not in self.locals:
                raise ScriptBug(f"change_local_variable on the unset local {name}")
            for c in n.children:
                if c.key == "name":
                    continue
                if c.key not in ("add", "subtract", "multiply"):
                    raise NotModeled(f"change_local_variable's {c.key}")
                self.locals[name] = _VALUE_OPS[c.key](self.locals[name], self.operand(c, stack))
        elif k == "remove_local_variable":
            self.locals.pop(n.value, None)
        elif k in ("save_temporary_scope_as", "save_scope_as"):
            self.saved[n.value] = cur
        elif k == "clear_saved_scope":
            self.saved.pop(n.value, None)
        elif k == "change_pop_culture":
            self.change_pop_culture(n, stack)
        elif k == "add_acceptance":
            self.add_acceptance(n, stack)
        elif k == "add_to_variable_list":
            name, target = (n.child("name"), n.child("target")) if n.children else (None, None)
            if name is None or target is None or len(n.children) != 2:
                raise NotModeled(f"add_to_variable_list in a form other than {{ name = X target = scope:Y }}: {n!r}")
            members = self.lists.setdefault((cur, name.value), [])
            item = self.resolve(target.value, stack, reading=True)
            if item not in members:
                members.append(item)
        elif k == "set_variable":
            self.set_variable(n, stack)
        elif k == "remove_variable":
            if (cur, n.value) not in self.vars:
                raise ScriptBug(f"remove_variable = {n.value} on a {self.ent(cur).kind} with no such variable")
            del self.vars[(cur, n.value)]
        elif k == "clear_variable_list":
            if (cur, n.value) not in self.lists:
                raise ScriptBug(f"clear_variable_list = {n.value} on a {self.ent(cur).kind} with no such list")
            del self.lists[(cur, n.value)]
        elif k in ("debug_log", "debug_log_scopes") and n.children is None:
            pass
        elif k in ("set_global_variable", "change_global_variable", "remove_global_variable"):
            pass
        elif k == "switch":
            case = self.switch_case(n, stack)
            if case is not None:
                self.run(case, stack)
        elif k == "hidden_effect":
            self.run(n.children, stack)
        elif _ITERATOR.match(k):
            self.iterate_effect(n, stack)
        elif k.startswith(("te_hc_", "te_hcg_")):
            self.call_effect(k, n, stack)
        elif n.children is not None and is_scope_path(k):
            self.run(n.children, stack + [self.resolve(k, stack, reading=True)])
        else:
            raise NotModeled(f"the effect {n!r}")

    def change_pop_culture(self, n, stack):
        cur = stack[-1]
        if self.ent(cur).kind != "pop":
            raise ScriptBug(f"change_pop_culture in {self.ent(cur).kind} scope")
        target, value = n.child("target"), n.child("value")
        if (n.children is None or len(n.children) != 2 or target is None or value is None
                or target.children is not None or value.children is not None or not target.value.startswith("scope:")):
            raise NotModeled(f"change_pop_culture in a form other than {{ target = scope:X value = <value name> }}: {n!r}")
        self.conversions.append((cur, target.value, self.saved.get(target.value[len("scope:"):]), value.value))

    def set_variable(self, n, stack):
        """Only the pass's record for the pop panel: a variable on a state (te_hc_record_host), holding a saved
        culture, a local or a number, read as it stands when set. The engine refuses variables on a pop."""
        cur = stack[-1]
        if self.ent(cur).kind != "state":
            raise ScriptBug(f"set_variable in {self.ent(cur).kind} scope (a pop takes no variables)")
        name, value = n.child("name"), n.child("value")
        if n.children is None or len(n.children) != 2 or None in (name, value) or value.children is not None:
            raise NotModeled(f"set_variable in a form other than {{ name = X value = Y }}: {n!r}")
        if value.value.startswith("scope:"):
            held = self.resolve(value.value, stack, reading=True)
        else:
            held = self.operand(value, stack)
        self.vars[(cur, name.value)] = held

    def add_acceptance(self, n, stack):
        cur = stack[-1]
        if self.ent(cur).kind != "state":
            raise ScriptBug(f"add_acceptance in {self.ent(cur).kind} scope")
        target, value = n.child("target"), n.child("value")
        if (n.children is None or len(n.children) != 2 or target is None or value is None
                or target.children is not None or not target.value.startswith("scope:")):
            raise NotModeled(f"add_acceptance in a form other than {{ target = scope:X value = Y }}: {n!r}")
        culture = self.resolve(target.value, stack, reading=True)
        if self.ent(culture).kind != "culture":
            raise ScriptBug(f"add_acceptance's target is a {self.ent(culture).kind}")
        if not any(self.ent(pid).culture == culture for pid in self.ent(cur).pops):
            raise ScriptBug(f"add_acceptance on {culture}, which has no community in {cur}")
        amount = self.operand(value, stack)
        self.world.deltas[(cur, culture)] = self.world.deltas.get((cur, culture), 0.0) + amount
        self.acceptance_adds.append((cur, culture, amount))

    def call_args(self, name, n, kind):
        if n.children is None:
            if kind == "effect" and n.value != "yes":
                raise ScriptBug(f"{name} = {n.value}: an effect is called with yes or an argument block")
            if kind == "trigger" and n.value not in ("yes", "no"):
                raise ScriptBug(f"{name} = {n.value}: a trigger is called with yes, no or an argument block")
            return {}
        args = {}
        for c in n.children:
            if c.op != "=" or c.children is not None or c.value is None:
                raise ScriptBug(f"{name}: each argument is a single token, not {c!r}")
            args[c.key] = c.value
        return args

    def call_effect(self, name, n, stack):
        args = self.call_args(name, n, "effect")
        self.calls.append((name, stack[-1]))
        if SELF_CHECK.match(name):
            return
        if name in self.stand_in_effects:
            self.stand_in_effects[name](self, stack, args)
            return
        body = self.script.body("effect", name, args)
        self.callstack.append(name)
        try:
            self.run(body, stack)
        finally:
            self.callstack.pop()
        if name in self.after:
            self.after[name](self, stack)

    def iterate_effect(self, n, stack):
        kind, what = _ITERATOR.match(n.key).groups()
        if kind == "any":
            raise ScriptBug(f"{n.key} used as an effect")
        if kind == "ordered":
            raise NotModeled(f"{n.key} (ordered iterators)")
        if n.children is None:
            raise ScriptBug(f"{n.key} = {n.value}")
        for c in n.children:
            if c.key in ("order_by", "max", "min", "weight", "position", "check_range_bounds", "percent"):
                raise NotModeled(f"{n.key}'s {c.key}")
        items = self.world.items(stack[-1], what)
        self.walks.append((n.key, stack[-1], tuple(self.callstack), tuple(stack)))
        limit = n.child("limit")
        body = [c for c in n.children if c.key != "limit"]
        for item in items:
            inner = stack + [item]
            if limit is None or self.holds(limit.children, inner):
                self.run(body, inner)
                if kind == "random":
                    break

    # -- triggers --

    def holds(self, nodes, stack):
        chain, taken = False, False
        for n in nodes:
            k = n.key
            if k in ("trigger_if", "trigger_else_if"):
                if k == "trigger_if":
                    chain, taken = True, False
                elif not chain:
                    raise ScriptBug("a trigger_else_if with no trigger_if before it")
                if not taken:
                    limit = n.child("limit")
                    if limit is None:
                        raise NotModeled(f"a {k} with no limit")
                    if self.holds(limit.children, stack):
                        taken = True
                        if not self.holds([c for c in n.children if c.key != "limit"], stack):
                            return False
                continue
            if k == "trigger_else":
                if not chain:
                    raise ScriptBug("a trigger_else with no trigger_if before it")
                if not taken and not self.holds(n.children, stack):
                    return False
                chain = False
                continue
            chain = False
            if not self.holds_one(n, stack):
                return False
        return True

    def holds_one(self, n, stack):
        k = n.key
        if k is None or n.op is None:
            raise NotModeled(f"the bare {n!r} in a trigger")
        if k == "limit":
            raise ScriptBug("a limit inside a trigger (an any_ iterator takes its triggers directly)")
        if k in ("AND", "OR", "NOT", "NOR", "NAND"):
            if n.children is None:
                raise ScriptBug(f"{k} = {n.value}")
            if k == "AND":
                return self.holds(n.children, stack)
            if k == "NAND":
                return not self.holds(n.children, stack)
            if k == "NOT":
                return not self.holds(n.children, stack)
            anyone = any(self.holds([c], stack) for c in n.children)
            return anyone if k == "OR" else not anyone
        if k == "always":
            return n.value == "yes"
        if k == "exists":
            return self.exists(n.value, stack)
        if k == "has_local_variable":
            return n.value in self.locals
        if k == "has_global_variable":
            return True
        if k == "has_variable_list":
            return (stack[-1], n.value) in self.lists
        if k == "has_variable":
            return (stack[-1], n.value) in self.vars
        if k == "is_target_in_variable_list":
            name, target = (n.child("name"), n.child("target")) if n.children else (None, None)
            if name is None or target is None or len(n.children) != 2:
                raise NotModeled(f"is_target_in_variable_list in a form other than {{ name = X target = scope:Y }}: {n!r}")
            if (stack[-1], name.value) not in self.lists:
                raise ScriptBug(f"is_target_in_variable_list reads {name.value}, a list the {self.ent(stack[-1]).kind} lacks")
            return self.resolve(target.value, stack, reading=True) in self.lists[(stack[-1], name.value)]
        if k == "switch":
            case = self.switch_case(n, stack)
            return True if case is None else self.holds(case, stack)
        if k in ("save_temporary_scope_as", "save_scope_as"):
            # Inside a trigger the engine saves the current scope as it evaluates, for the triggers after it in the
            # block to read (vanilla's guarantee_independence `possible`), and the statement holds.
            if n.children is not None or not n.value:
                raise NotModeled(f"{n!r}")
            self.saved[n.value] = stack[-1]
            return True
        if k in ("culture_percent_state", "culture_percent_country"):
            return self.culture_percent(n, stack)
        if n.children is None and self.is_value_read(k):
            return self.compare(n, stack)
        if k.startswith(("te_hc_", "te_hcg_")):
            return self.call_trigger(k, n, stack)
        m = _ITERATOR.match(k)
        if m:
            return self.iterate_trigger(n, m, stack)
        if k in _TRIGGERS:
            return _TRIGGERS[k](self, n, stack)
        if n.children is not None and is_scope_path(k):
            return self.holds(n.children, stack + [self.resolve(k, stack, reading=True)])
        if n.children is None and is_scope_path(k) and is_scope_path(n.value):
            if n.op not in ("=", "?=", "!="):
                raise NotModeled(f"{n!r}")
            try:
                left, right = self.resolve(k, stack), self.resolve(n.value, stack)
            except Missing:
                if n.op == "?=":
                    return False
                raise ScriptBug(f"{n!r} reads a scope never saved")
            return (left == right) != (n.op == "!=")
        raise NotModeled(f"the trigger {n!r}")

    def culture_percent(self, n, stack):
        """Only `culture_percent_state = { target = PREV value > 0 }` in state scope, or `culture_percent_country = {
        target = PREV value > 0 }` in country scope, entered from a culture: that culture has people in this state, or
        in a state this country holds. Any other use is not modeled."""
        kind = {"culture_percent_state": "state", "culture_percent_country": "country"}[n.key]
        target, value = n.child("target"), n.child("value")
        if (n.children is None or len(n.children) != 2 or target is None or value is None
                or target.op != "=" or target.value not in ("PREV", "prev") or value.op != ">" or value.value != "0"):
            raise NotModeled(f"{n.key} in a form other than {{ target = PREV value > 0 }}: {n!r}")
        where = self.ent(stack[-1])
        if where.kind != kind:
            raise ScriptBug(f"{n.key} in {where.kind} scope")
        culture = self.ent(self.resolve("prev", stack, reading=True))
        if culture.kind != "culture":
            raise ScriptBug(f"{n.key}'s PREV is a {culture.kind}, not a culture")
        pops = where.pops if kind == "state" else self.world.items(where.id, "scope_pop")
        return any(self.ent(pid).culture == culture.id for pid in pops)

    def switch_case(self, n, stack):
        """The body of the first case of a switch whose `trigger = case` holds, else its fallback, else None."""
        trigger = n.child("trigger")
        if n.children is None or trigger is None or trigger.value is None:
            raise NotModeled(f"a switch with no trigger: {n!r}")
        for case in n.children:
            if case.key in ("trigger", "fallback"):
                continue
            if case.children is None:
                raise NotModeled(f"a switch case that is not a block: {case!r}")
            if self.holds_one(Node(trigger.value, "=", case.key), stack):
                return case.children
        fallback = n.child("fallback")
        return fallback.children if fallback is not None else None

    def call_trigger(self, name, n, stack):
        args = self.call_args(name, n, "trigger")
        want = n.children is not None or n.value == "yes"
        if name in self.stand_in_triggers:
            got = bool(self.stand_in_triggers[name](self, stack, args))
        else:
            got = self.holds(self.script.body("trigger", name, args), stack)
        return got == want

    def iterate_trigger(self, n, m, stack):
        kind, what = m.groups()
        if kind != "any":
            raise ScriptBug(f"{n.key} used as a trigger")
        if n.children is None:
            raise ScriptBug(f"{n.key} = {n.value}")
        if n.child("percent") is not None:
            raise NotModeled(f"{n.key}'s percent")
        items = self.world.items(stack[-1], what)
        self.walks.append((n.key, stack[-1], tuple(self.callstack), tuple(stack)))
        count = n.child("count")
        conditions = [c for c in n.children if c.key != "count"]
        matched = 0
        for item in items:
            if self.holds(conditions, stack + [item]):
                matched += 1
                if count is None:
                    return True
        if count is None:
            return False
        if count.value == "all":
            return matched == len(items)
        return _COMPARE[count.op](matched, float(count.value))

    def exists(self, token, stack):
        if token.startswith("cu:"):
            raise NotModeled(f"exists = {token} (the pass names no culture)")
        if token.startswith("local_var:"):
            return token[len("local_var:"):] in self.locals
        try:
            return self.resolve(token, stack) is not None
        except Missing:
            return False

    def compare(self, n, stack):
        if n.op == "?=" and n.key.startswith("local_var:") and n.key[len("local_var:"):] not in self.locals:
            return False
        if n.op not in _COMPARE:
            raise NotModeled(f"the comparison {n!r}")
        return _COMPARE[n.op](self.read_value(n.key, stack), self.read_value(n.value, stack))

    # -- scopes and values --

    def resolve(self, path, stack, reading=False):
        idx = len(stack) - 1
        cur = stack[idx]
        linked = False
        for seg in path.split("."):
            if seg == "this":
                pass
            elif seg == "prev":
                if linked:
                    raise NotModeled(f"prev after a link in {path}")
                idx -= 1
                if idx < 0:
                    raise ScriptBug(f"{path}: no previous scope")
                cur = stack[idx]
            elif seg == "root":
                cur = stack[0]
            elif seg.startswith("scope:"):
                name = seg[len("scope:"):]
                if name not in self.saved:
                    if reading:
                        raise ScriptBug(f"{path} reads the scope {name}, never saved")
                    raise Missing(name)
                cur = self.saved[name]
            elif seg.startswith("var:"):
                # A scope stored in a variable (the state's record, te_hc_host_rec).
                if (cur, seg[len("var:"):]) not in self.vars:
                    if reading:
                        raise ScriptBug(f"{path} reads {seg}, never set")
                    raise Missing(seg)
                cur = self.vars[(cur, seg[len("var:"):])]
            elif seg in LINKS:
                cur = self.world.link(cur, seg)
                if cur is None:
                    if reading:
                        raise ScriptBug(f"{path}: no {seg}")
                    raise Missing(seg)
            else:
                raise NotModeled(f"the scope link {seg} in {path}")
            linked = linked or seg != "prev"
        return cur

    def is_value_name(self, name):
        return name in self.value_overrides or name in self.script.values or name in vanilla_values()

    def is_value_read(self, token):
        if token.startswith("local_var:"):
            return True
        *path, last = token.split(".")
        if path and not is_scope_path(".".join(path)):
            return False
        return last.startswith(("modifier:", "var:")) or last in VALUE_READS or self.is_value_name(last)

    def read_value(self, token, stack):
        if token is None:
            raise NotModeled("a value with no operand")
        try:
            return float(token)
        except ValueError:
            pass
        if token in ("yes", "no"):
            return 1.0 if token == "yes" else 0.0
        if token.startswith("local_var:"):
            name = token[len("local_var:"):]
            if name not in self.locals:
                raise ScriptBug(f"a read of the unset local {name}")
            return float(self.locals[name])
        *path, last = token.split(".")
        if path:
            scope = self.resolve(".".join(path), stack, reading=True)
            stack = stack + [scope]
        return self.read_last(last, stack)

    def read_last(self, name, stack):
        e = self.ent(stack[-1])
        if name in self.value_overrides:
            value = self.value_overrides[name]
            return float(value(self, stack) if callable(value) else value)
        if name in self.script.values:
            form, text = self.script.values[name]
            if form == "scalar":
                return self.read_value(text, stack)
            return self.eval_value(self.script.body("value", name), stack)
        if name in vanilla_values():
            return vanilla_values()[name]
        if name.startswith("modifier:"):
            return self.world.modifier(e.id, name[len("modifier:"):])
        if name.startswith("var:"):
            key = (e.id, name[len("var:"):])
            if e.kind != "state":
                raise ScriptBug(f"{name} read on a {e.kind}, which takes no variables")
            if key not in self.vars:
                raise ScriptBug(f"a read of the unset variable {name} on {e.id}")
            return float(self.vars[key])
        m = _DELTA_READ.fullmatch(name)
        if m:
            if e.kind != "state":
                raise ScriptBug(f"cultural_acceptance_delta read on a {e.kind}")
            culture = self.resolve(m.group(1), stack, reading=True)
            if self.ent(culture).kind != "culture":
                raise ScriptBug(f"cultural_acceptance_delta of a {self.ent(culture).kind}")
            if not any(self.ent(pid).culture == culture for pid in e.pops):
                raise ScriptBug(f"cultural_acceptance_delta of {culture}, which has no community in {e.id}")
            return float(self.world.deltas.get((e.id, culture), 0.0))
        m = _ACCEPTANCE_READ.fullmatch(name)
        if m:
            if e.kind != "state":
                raise ScriptBug(f"state_cultural_acceptance read on a {e.kind}")
            culture = self.resolve(m.group(1), stack, reading=True)
            if self.ent(culture).kind != "culture":
                raise ScriptBug(f"state_cultural_acceptance of a {self.ent(culture).kind}")
            return self.world.state_acceptance(e.id, culture)
        if name in VALUE_READS:
            if e.kind != VALUE_READS[name]:
                raise ScriptBug(f"{name} read on a {e.kind}")
            return float({"pop_radical_fraction": lambda: e.radicals, "total_size": lambda: e.size,
                          "pop_acceptance": lambda: e.acceptance, "culture_current_fervor": lambda: e.fervor}[name]())
        raise NotModeled(f"the value {name} read on a {e.kind}")

    def operand(self, n, stack):
        if n.children is not None:
            return self.eval_value(n.children, stack)
        return self.read_value(n.value, stack)

    def eval_value(self, nodes, stack, total=0.0):
        chain, taken = False, False
        for n in nodes:
            k = n.key
            if k in ("if", "else_if"):
                if k == "if":
                    chain, taken = True, False
                elif not chain:
                    raise ScriptBug("an else_if with no if before it")
                if not taken:
                    limit = n.child("limit")
                    if limit is None:
                        raise NotModeled(f"an {k} with no limit in a value")
                    if self.holds(limit.children, stack):
                        taken = True
                        total = self.eval_value([c for c in n.children if c.key != "limit"], stack, total)
                continue
            if k == "else":
                if not chain:
                    raise ScriptBug("an else with no if before it")
                if not taken:
                    total = self.eval_value(n.children, stack, total)
                chain = False
                continue
            chain = False
            if k == "desc":
                continue
            if k == "divide":
                divisor = self.operand(n, stack)
                if divisor == 0:
                    raise ScriptBug("a division by zero in a value")
                total /= divisor
                continue
            if k not in _VALUE_OPS:
                raise NotModeled(f"the value operation {n!r}")
            total = _VALUE_OPS[k](total, self.operand(n, stack))
        return total


def _culture_scope(interp, stack, what):
    e = interp.ent(stack[-1])
    if e.kind != "culture":
        raise ScriptBug(f"{what} in {e.kind} scope")
    return e


def _target(interp, n, stack, kind):
    if n.children is not None:
        raise NotModeled(f"{n.key} with a block")
    e = interp.ent(interp.resolve(n.value, stack, reading=True))
    if e.kind != kind:
        raise ScriptBug(f"{n!r}: the target is a {e.kind}, not a {kind}")
    return e


def _heritage_group(interp, n, stack):
    culture = _culture_scope(interp, stack, n.key)
    if not n.value.startswith("heritage_group_"):
        raise NotModeled(f"{n!r} (only heritage groups are modeled)")
    return culture.group == n.value[len("heritage_group_"):]


def _trait(interp, n, stack):
    culture = _culture_scope(interp, stack, n.key)
    return n.value in (culture.heritage, f"language_{culture.language}")


def _primaries(interp, n, stack):
    return [interp.ent(c) for c in _target(interp, n, stack, "country").primaries]


def _homeland(interp, n, stack):
    culture = _culture_scope(interp, stack, n.key)
    target = interp.ent(interp.resolve(n.value, stack, reading=True))
    region = target.region if target.kind == "state" else target.id if target.kind == "region" else None
    if region is None:
        raise ScriptBug(f"{n!r}: the target is a {target.kind}")
    return region in culture.homelands


def _is_homeland(interp, n, stack):
    region = interp.ent(stack[-1])
    if region.kind != "region":
        raise ScriptBug(f"is_homeland in {region.kind} scope")
    return region.id in _target(interp, n, stack, "culture").homelands


def _homeland_of_country_cultures(interp, n, stack):
    state = interp.ent(stack[-1])
    if state.kind != "state":
        raise ScriptBug(f"is_homeland_of_country_cultures in {state.kind} scope")
    return state.region in interp.world.primary_homelands(_target(interp, n, stack, "country").id)


def _community_in(interp, n, stack):
    culture = _culture_scope(interp, stack, n.key)
    state = _target(interp, n, stack, "state")
    return any(interp.ent(pid).culture == culture.id for pid in state.pops)


def _incorporated(interp, n, stack):
    state = interp.ent(stack[-1])
    if state.kind != "state" or n.value not in ("yes", "no"):
        raise ScriptBug(f"{n!r} in {state.kind} scope")
    return state.incorporated == (n.value == "yes")


def _ongoing_assimilation(interp, n, stack):
    pop = interp.ent(stack[-1])
    if pop.kind != "pop" or n.value not in ("yes", "no"):
        raise ScriptBug(f"{n!r} in {pop.kind} scope")
    return pop.assimilating == (n.value == "yes")


def _pop_type(interp, n, stack):
    pop = interp.ent(stack[-1])
    if pop.kind != "pop":
        raise ScriptBug(f"is_pop_type in {pop.kind} scope")
    if n.value != "slaves":
        raise NotModeled(f"{n!r} (only slaves is modeled)")
    return pop.slave


_TRIGGERS = {
    "has_discrimination_trait_group": _heritage_group,
    "has_discrimination_trait": _trait,
    "shares_heritage_trait_group_with_any_primary_culture":
        lambda i, n, s: any(p.group == _culture_scope(i, s, n.key).group for p in _primaries(i, n, s)),
    "shares_heritage_trait_with_any_primary_culture":
        lambda i, n, s: any(p.heritage == _culture_scope(i, s, n.key).heritage for p in _primaries(i, n, s)),
    "shares_heritage_trait_group_with_culture":
        lambda i, n, s: _target(i, n, s, "culture").group == _culture_scope(i, s, n.key).group,
    "shares_heritage_trait_with_culture":
        lambda i, n, s: _target(i, n, s, "culture").heritage == _culture_scope(i, s, n.key).heritage,
    "shares_language_trait_with_culture":
        lambda i, n, s: _target(i, n, s, "culture").language == _culture_scope(i, s, n.key).language,
    "is_primary_culture_of":
        lambda i, n, s: _culture_scope(i, s, n.key).id in _target(i, n, s, "country").primaries,
    "has_homeland": _homeland,
    "is_homeland": _is_homeland,
    "is_homeland_of_country_cultures": _homeland_of_country_cultures,
    "is_incorporated": _incorporated,
    "culture_has_community_in_state": _community_in,
    "is_pop_type": _pop_type,
    "has_ongoing_assimilation": _ongoing_assimilation,
}


# ---------------------------------------------------------------------------------------------------------------
# Worlds
# ---------------------------------------------------------------------------------------------------------------

_SCRIPT = None


def script():
    global _SCRIPT
    if _SCRIPT is None:
        _SCRIPT = Script()
    return _SCRIPT


def country_modifiers(blocked=0, cross=0.0, allowed=STATUSES, mults=None):
    mods = {BLOCKED: float(blocked), SHARE: float(cross)}
    for status in STATUSES:
        mods[f"country_allow_assimilation_{status}_bool"] = 1.0 if status in allowed else 0.0
        mods[f"country_assimilation_{status}_mult"] = (mults or {}).get(status, 0.0)
    return mods


def pass_locals(mode=1, blocked=0, cross=0.0):
    """The country locals the brief has te_hc_yearly_country set, for a helper run on its own."""
    can = 0 if (blocked and mode in (2, 3)) or (mode == 3 and cross == 0) else 1
    return {"te_hc_mode": mode, "te_hc_cross": cross, "te_hc_blocked": blocked, "te_hc_can": can,
            "te_hc_has_bridged": 0}


def expected(mode, speaks, targets, local, blocked, slave, cross, group, host=True):
    """The outcome table: (target token, value name), or None where nothing converts."""
    if not host:
        return None
    if mode == 1 and not speaks and local > 0:
        return f"scope:te_hc_l_{group}", STEP
    if mode == 1 and not speaks and targets:
        return f"scope:te_hc_t_{group}", STEP
    if mode == 2:
        return None if blocked or slave else ("scope:te_hc_host", STEP)
    return None if blocked or slave or cross == 0 else ("scope:te_hc_host", CROSS_STEP)


def other_group(group):
    return GROUPS[(GROUPS.index(group) + 1) % len(GROUPS)]


def _pick_host_stand_in(interp, stack, args):
    state = interp.ent(stack[-1])
    if state.facts["host"]:
        interp.saved["te_hc_host"] = state.facts["host_culture"]
        interp.locals["te_hc_has_host"] = 1


def _save_targets_stand_in(interp, stack, args):
    # As the generated ladder: every hybrid of the host's language, none for the language's own heritage group.
    state = interp.ent(stack[-1])
    if state.facts["targets"]:
        for group in GROUPS:
            if group != state.facts.get("no_hybrid"):
                interp.saved[f"te_hc_t_{group}"] = f"HYB_{group}_{state.id}"
        interp.locals["te_hc_has_targets"] = 1


def _find_locals_stand_in(interp, stack, args):
    state = interp.ent(stack[-1])
    for group in GROUPS:
        interp.locals[f"te_hc_has_local_{group}"] = 0
    for group, level in state.facts["locals"].items():
        if level:
            interp.locals[f"te_hc_has_local_{group}"] = level
            interp.saved[f"te_hc_l_{group}"] = f"LOC_{group}_{state.id}"


def table_world(row, host=True, stale=True, no_hybrid=None, state_mult=0.0):
    """One country whose pass reaches state S1 with the row's facts. S1 holds P1 first, of the next heritage group,
    which takes the language step under Hybrid Cultures (so a per-pop flag left at 1 shows), then P, the row's pop.
    With `stale`, S0 is walked first with a host of another language, its hybrids, and every group's local culture,
    and no pops: the scopes it saved are still there when S1 is passed. SC is the capital, with no culture of another
    group. `no_hybrid` is a group S1's host language has no hybrid for (the language's own group); `state_mult` is
    S1's assimilation sum."""
    group, y = row["group"], other_group(row["group"])
    w = World(mode=row["mode"])
    w.culture("C_HOST", "european", "l_host")
    w.culture("C_HOST0", "european", "l_stale")
    w.culture("C_P", group, "l_host" if row["speaks"] else "l_pop")
    w.culture("C_P1", y, "l_pop1")
    w.country("OWNER", ["C_HOST"], capital="SC", modifiers=country_modifiers(row["blocked"], row["cross"]))
    states = []
    if stale:
        states.append(w.state("S0", "OWNER", other=True, host=True, host_culture="C_HOST0", targets=True,
                              locals={g: 2 for g in GROUPS}))
    states.append(w.state("S1", "OWNER", other=True, host=host, host_culture="C_HOST", targets=row["targets"],
                          locals={group: row["local"], y: 1}, no_hybrid=no_hybrid,
                          modifiers={STATE_MULT: state_mult}))
    w.state("SC", "OWNER", other=False, host=True, host_culture="C_HOST", targets=False, locals={})
    for sid in states:
        language = w.ents[w.ents[sid].facts["host_culture"]].language
        for g in GROUPS:
            w.culture(f"HYB_{g}_{sid}", g, language)
            w.culture(f"LOC_{g}_{sid}", g, language)
    w.pop("P1", "S1", "C_P1")
    w.pop("P", "S1", "C_P", slave=row["slave"])
    w.pop("P_CAP", "SC", "C_HOST")
    return w


def _in_scope(interp, stack, kind, what):
    e = interp.ent(stack[-1])
    if e.kind != kind:
        raise ScriptBug(f"{what} in {e.kind} scope")
    return e


def run_table_world(world, cross, real_values=False):
    """The pass over a table world. The fractions are stood in for (rate 0.024) unless `real_values`, when the
    values file is read as written."""
    interp = Interp(
        script(), world,
        effects={"te_hc_pick_host": _pick_host_stand_in, "te_hcg_save_targets": _save_targets_stand_in,
                 "te_hc_find_locals": _find_locals_stand_in},
        triggers={"te_hc_state_has_other_group":
                  lambda i, s, a: _in_scope(i, s, "state", "te_hc_state_has_other_group").facts["other"],
                  "te_hc_pop_taken": lambda i, s, a: bool(_in_scope(i, s, "pop", "te_hc_pop_taken")),
                  "te_hc_speaks_host":
                  lambda i, s, a: i.ent(_in_scope(i, s, "pop", "te_hc_speaks_host").culture).language == "l_host"},
        values=None if real_values else {"te_hc_pop_rate": 0.024, STEP: 0.024, CROSS_STEP: 0.024 * cross},
    )
    interp.run_effect("te_hc_yearly_country", ["OWNER"])
    return interp


def conversions_of(interp, pop):
    return [(target, value) for who, target, _, value in interp.conversions if who == pop]


def wrong_scopes(interp):
    """Conversions into a scope saved for another state than S1: a stale host, hybrid or local culture."""
    out = []
    for pop, target, saved, value in interp.conversions:
        name = target[len("scope:"):]
        want = {"te_hc_host": "C_HOST"}.get(name)
        if name.startswith("te_hc_t_"):
            want = f"HYB_{name[len('te_hc_t_'):]}_S1"
        elif name.startswith("te_hc_l_"):
            want = f"LOC_{name[len('te_hc_l_'):]}_S1"
        if saved != want:
            out.append(f"{pop} into {target}, which holds {saved}, not {want}")
    return out


def table_rows(mode):
    for speaks in (False, True):
        for targets in (0, 1):
            for local in (0, 1, 2):
                for blocked in (0, 1):
                    for slave in (False, True):
                        for cross in (0.0, 0.5, 1.0):
                            groups = GROUPS if mode == 1 and not speaks else GROUPS[::3]
                            for group in groups:
                                yield dict(mode=mode, speaks=speaks, targets=targets, local=local, blocked=blocked,
                                           slave=slave, cross=cross, group=group)


def check_rows(rows, host=True):
    """Every row through the pass, with and without a stale state before it: mismatch lines, or []."""
    bad = []
    for row in rows:
        for stale in (True, False):
            interp = run_table_world(table_world(row, host=host, stale=stale), row["cross"])
            pop1 = dict(row, speaks=False, slave=False, local=1, group=other_group(row["group"]))
            for pop, facts in (("P", row), ("P1", pop1)):
                want = expected(**facts, host=host)
                got = conversions_of(interp, pop)
                if got != ([want] if want else []):
                    bad.append(f"{pop} {facts} stale={stale}: expected {want}, got {got}")
            bad += [f"{row} stale={stale}: {line}" for line in wrong_scopes(interp)]
    return bad


def report(bad, limit=25):
    lines = bad[:limit] + ([f"... and {len(bad) - limit} more"] if len(bad) > limit else [])
    return f"{len(bad)} mismatches:\n" + "\n".join(lines)


def pop_world(acceptance=90.0, homeland=False, allowed=STATUSES, state_bool=0, group="african", trait=None,
              primaries=(("C_HOST", "european", "heritage_host"),)):
    """One pop P of culture C_P in S1, for the pop triggers; the owner's primary cultures as given."""
    w = World(mode=1)
    for cid, g, heritage in primaries:
        w.culture(cid, g, "l_host", heritage=heritage)
    w.culture("C_P", group, "l_pop", heritage=trait, homelands={"R_S1"} if homeland else {"R_ELSEWHERE"})
    w.country("OWNER", [p[0] for p in primaries], capital="S1", modifiers=country_modifiers(allowed=allowed))
    w.state("S1", "OWNER", modifiers={HOMELAND_BOOL: float(state_bool)})
    w.pop("P_HOST", "S1", primaries[0][0])
    w.pop("P", "S1", "C_P", acceptance=acceptance)
    return w


def pop_interp(world, **kwargs):
    host = world.ents["OWNER"].primaries[0]
    return Interp(script(), world, locals_=pass_locals(), saved={"te_hc_owner": "OWNER", "te_hc_state": "S1",
                                                                  "te_hc_host": host}, **kwargs)


POP_STACK = ["OWNER", "S1", "P"]


def rate_world(state_mult=0.0, status="full_acceptance", status_mult=0.0, other_mult=7.0, radicals=0.0, fervor=0.0,
               homeland=False, size=1000, cross=1.0):
    """One pop for the script values. The other statuses' multipliers are set wide of the pop's, so a read of the
    wrong one shows."""
    w = World(mode=1)
    w.culture("C_HOST", "european", "l_host")
    w.culture("C_P", "african", "l_pop", homelands={"R_S1"} if homeland else {"R_ELSEWHERE"}, fervor=fervor)
    mults = {s: (status_mult if s == status else other_mult) for s in STATUSES}
    w.country("OWNER", ["C_HOST"], capital="S1", modifiers=country_modifiers(cross=cross, mults=mults))
    w.state("S1", "OWNER", modifiers={STATE_MULT: state_mult})
    w.pop("P", "S1", "C_P", size=size, acceptance=ACCEPTANCE_IN[status], radicals=radicals)
    return w


def value_in(world, name, stack=POP_STACK, values=None):
    cross = world.ents["OWNER"].modifiers[SHARE]
    interp = Interp(script(), world, values=values, locals_=pass_locals(cross=cross),
                    saved={"te_hc_owner": "OWNER", "te_hc_state": "S1", "te_hc_host": "C_HOST"})
    return interp.value(name, stack)


def callees(text, table):
    """Every scripted name in `table` that `text` calls, transitively, `text`'s own included."""
    seen, todo = [], [text]
    while todo:
        for name in re.findall(r"\b(te_hc\w*)\s*=", todo.pop()):
            if name in table and name not in seen:
                seen.append(name)
                todo.append(table[name][1])
    return seen


def yearly_walk(world, **stand_ins):
    """te_hc_yearly_country with te_hc_state_pass stood in for: the states it passes, in order."""
    walked = []
    effects = {"te_hc_state_pass": lambda i, stack, args: walked.append(stack[-1])}
    interp = Interp(script(), world, effects=effects, **stand_ins)
    interp.run_effect("te_hc_yearly_country", ["OWNER"])
    return walked, interp


def mode_world(mode, blocked=0, cross=1.0):
    w = World(mode=mode)
    w.culture("C_HOST", "european", "l_host")
    w.culture("C_X", "african", "l_x")
    w.country("OWNER", ["C_HOST"], capital="S1", modifiers=country_modifiers(blocked, cross))
    w.state("S1", "OWNER")
    w.pop("P_HOST", "S1", "C_HOST")
    w.pop("P_X", "S1", "C_X")
    return w


# ---------------------------------------------------------------------------------------------------------------
# The outcome table
# ---------------------------------------------------------------------------------------------------------------

class OutcomeTableTest(unittest.TestCase):
    """Each row of the outcome table, crossed with blocked, slave and the crossing share, and with every heritage
    group for the rows that name one: the pass from te_hc_yearly_country down, te_hc_pick_host, te_hc_find_locals
    and te_hcg_save_targets stood in for with the row's host, local culture and targets. Each asserts the scope the
    pop converts into, saved in this state, and which fraction it is given, or that it does not convert."""

    def test_hybrid_cultures_rows(self):
        bad = check_rows(table_rows(1))
        self.assertFalse(bad, report(bad))

    def test_unrestricted_rows(self):
        bad = check_rows(table_rows(2))
        self.assertFalse(bad, report(bad))

    def test_none_rows(self):
        bad = check_rows(table_rows(3))
        self.assertFalse(bad, report(bad))

    def test_a_zero_rate_calls_nothing(self):
        # Changes note 2: a taken pop whose rate is 0 gets no change_pop_culture at all, under every setting. The rate
        # is 0 through the state's sum (-100%) or the status's (-100%), the values file read as written.
        bad, converted = [], []
        for mode in (1, 2, 3):
            for row in table_rows(mode):
                if row["group"] != "african":
                    continue
                for zero in ("state", "status"):
                    world = table_world(row, state_mult=-1.0 if zero == "state" else 0.0)
                    if zero == "status":
                        world.ents["OWNER"].modifiers["country_assimilation_full_acceptance_mult"] = -1.0
                    interp = run_table_world(world, row["cross"], real_values=True)
                    if interp.conversions:
                        bad.append(f"{row} rate 0 by the {zero} sum: {interp.conversions}")
            # The same worlds at the base rate do convert, so the check above is not vacuous.
            row = dict(mode=mode, speaks=True, targets=0, local=0, blocked=0, slave=False, cross=1.0, group="african")
            converted.append(bool(run_table_world(table_world(row), 1.0, real_values=True).conversions))
        self.assertFalse(bad, report(bad))
        self.assertEqual(converted, [True, True, True])

    def test_a_hybrid_of_another_language_is_not_a_target(self):
        # Changes note 3: the ladder saves no hybrid for the host language's own heritage group, so te_hc_t_<group>
        # can still hold an earlier state's hybrid of another language. With te_hc_has_targets = 1, a pop of that
        # group takes no language step there and is handled by the joining branch, as if there were no targets.
        bad = []
        for group in GROUPS:
            for blocked in (0, 1):
                for slave in (False, True):
                    for cross in (0.0, 0.5, 1.0):
                        row = dict(mode=1, speaks=False, targets=1, local=0, blocked=blocked, slave=slave,
                                   cross=cross, group=group)
                        for stale in (True, False):
                            interp = run_table_world(table_world(row, stale=stale, no_hybrid=group), cross)
                            want = expected(**dict(row, targets=0))
                            got = conversions_of(interp, "P")
                            if got != ([want] if want else []):
                                bad.append(f"{row} stale={stale}: expected {want}, got {got}")
                            bad += [f"{row} stale={stale}: {line}" for line in wrong_scopes(interp)]
        self.assertFalse(bad, report(bad))

    def test_speaking_the_hosts_language_is_a_shared_language_trait(self):
        # te_hc_speaks_host, stood in for above: shares_language_trait_with_culture = scope:te_hc_host.
        for language, speaks in (("l_host", True), ("l_pop", False)):
            world = pop_world()
            world.ents["C_P"].language = language
            self.assertEqual(pop_interp(world).trigger("te_hc_speaks_host", POP_STACK), speaks, language)


# ---------------------------------------------------------------------------------------------------------------
# The shape of the pass
# ---------------------------------------------------------------------------------------------------------------

class PulseTest(unittest.TestCase):
    def test_the_pulse_is_the_yearly_country_one(self):
        nodes = parse(code(ON_ACTIONS))
        hooks = [n for n in nodes if n.key == "on_yearly_pulse_country"]
        listed = [c.key for n in hooks for lst in n.children if lst.key == "on_actions" for c in lst.children]
        self.assertIn("te_hc_yearly_on_action", listed)
        action = [n for n in nodes if n.key == "te_hc_yearly_on_action"]
        self.assertEqual(len(action), 1)
        effect = action[0].child("effect")
        self.assertIsNotNone(effect, "te_hc_yearly_on_action has no effect")
        self.assertIn("te_hc_yearly_country = yes", [repr(n) for n in effect.children],
                      "the on_action's effect does not run te_hc_yearly_country = yes unconditionally")
        # Once a year: the on_action hangs off no other pulse, and nothing else runs the pass.
        for path in sorted((ROOT / "common").rglob("*.txt")) + sorted((ROOT / "events").rglob("*.txt")):
            text = strip_comments(read(path))
            if path != ON_ACTIONS:
                self.assertNotIn("te_hc_yearly_on_action", text, path.name)
                self.assertNotRegex(text, r"\bte_hc_yearly_country\s*=\s*yes\b", path.name)
        for hook in (n for n in nodes if n.key != "on_yearly_pulse_country" and n.children):
            lists = [c.key for lst in hook.children if lst.key == "on_actions" for c in lst.children or ()]
            self.assertNotIn("te_hc_yearly_on_action", lists, hook.key)
        self.assertEqual(len(re.findall(r"\bte_hc_yearly_country\s*=\s*yes\b", code(ON_ACTIONS))), 1)

    def test_the_pass_runs_under_every_setting(self):
        # Every setting walks the states; only te_hc_can (nothing can convert this year) may stop it.
        for mode in (1, 2, 3):
            with self.subTest(mode=mode):
                walked, _ = yearly_walk(mode_world(mode))
                self.assertEqual(walked, ["S1"])
        # No rule test around the walk: not in the on_action, not in the limits that lead to it.
        action = next(n for n in parse(code(ON_ACTIONS)) if n.key == "te_hc_yearly_on_action")
        for word in RULE_WORDS:
            self.assertNotIn(word, words(" ".join(map(repr, action.children))))
        yearly = script().body("effect", "te_hc_yearly_country")
        guards = guards_of(yearly, lambda n: re.match(r"(every|random|ordered)_scope_state$", n.key or ""))
        self.assertTrue(guards, "te_hc_yearly_country walks no states")
        triggers = script().triggers
        for limits in guards:
            text = " ".join(repr(n) for n in limits)
            text += " " + " ".join(triggers[name][1] for name in callees(text, triggers))
            for word in RULE_WORDS:
                self.assertNotIn(word, text)

    def test_only_incorporated_states_are_walked(self):
        # Review Focus 5. SA is incorporated with a culture of another group; SB the same but unincorporated; SC
        # incorporated with only the owner's group. Only SA is passed, and only te_hc_yearly_country passes a state.
        w = World(mode=2)
        w.culture("C_HOST", "european", "l_host")
        w.culture("C_X", "african", "l_x")
        w.country("OWNER", ["C_HOST"], capital="SC", modifiers=country_modifiers(cross=1.0))
        w.state("SA", "OWNER")
        w.state("SB", "OWNER", incorporated=False)
        w.state("SC", "OWNER")
        for sid in ("SA", "SB"):
            w.pop(f"P_X_{sid}", sid, "C_X")
        for sid in ("SA", "SB", "SC"):
            w.pop(f"P_H_{sid}", sid, "C_HOST")
        walked, _ = yearly_walk(w)
        self.assertEqual(walked, ["SA"])
        calls = [(path.name, len(re.findall(r"\bte_hc_state_pass\s*=\s*yes\b", code(path)))) for path in PASS_FILES]
        self.assertEqual([c for c in calls if c[1]], [(EFFECTS.name, 1)])
        self.assertTrue(re.search(r"\bte_hc_state_pass\s*=\s*yes\b", body_text(EFFECTS, "te_hc_yearly_country")))

    def test_no_world_iterator(self):
        # Within the pass; a once-a-game self-check (te_hc_chk_*) may look wider.
        world = re.compile(r"\b(every|any|random|ordered)_(state|country|pop|culture|state_region|province)\b")
        for path in PASS_FILES:
            for name, (form, text) in top_level(path).items():
                if not SELF_CHECK.match(name):
                    self.assertFalse(world.findall(text), f"{path.name}: {name}")


def is_zero(token):
    return bool(token) and re.fullmatch(r"(0+(\.0*)?|no)", token) is not None


def guards_of(nodes, target, above=()):
    """For each node `target` picks, the limits that decide whether it runs: of each if/else_if/else above it (with
    the chain's earlier branches) and its own."""
    found = []
    chain = []
    for n in nodes:
        if n.key == "if":
            chain = []
        if n.key in ("if", "else_if", "else") and n.children is not None:
            limits = [c for b in chain + [n] for c in (b.child("limit").children if b.child("limit") else [])]
            found += guards_of(n.children, target, above + tuple(limits))
            chain.append(n)
            continue
        chain = []
        if n.children is None:
            continue
        if target(n):
            own = n.child("limit")
            found.append(list(above) + (own.children if own else []))
        else:
            found += guards_of(n.children, target, above)
    return found


class HostTest(unittest.TestCase):
    def test_host_and_target_flags_are_reset_before_anything_reads_them(self):
        # Review Focus 2: a host or a set of targets saved in an earlier state is never acted on.
        state_pass = script().body("effect", "te_hc_state_pass")
        head = []
        for n in state_pass:
            if n.key not in ("set_local_variable", "save_temporary_scope_as", "save_scope_as"):
                break
            head.append(n)
        reset = {n.child("name").value: n.child("value").value for n in head if n.key == "set_local_variable"}
        self.assertTrue(is_zero(reset.get("te_hc_has_host")), "te_hc_state_pass does not open by clearing te_hc_has_host")
        self.assertTrue(is_zero(reset.get("te_hc_has_targets")), "nor te_hc_has_targets")
        # The hand-written pass only ever clears te_hc_has_targets; te_hcg_save_targets alone sets it, behind a guard.
        for path in (EFFECTS, TRIGGERS, VALUES):
            for node in walk_nodes(parse(code(path))):
                if node.key == "set_local_variable" and node.child("name") and \
                        node.child("name").value == "te_hc_has_targets":
                    self.assertTrue(is_zero(node.child("value").value), f"{path.name}: {node!r}")
        # Run: S0 leaves a host and targets saved; S1 has neither, so nothing in S1 converts into them.
        for mode in (1, 2, 3):
            row = dict(mode=mode, speaks=False, targets=0, local=0, blocked=0, slave=False, cross=1.0, group="african")
            interp = run_table_world(table_world(row, host=False, stale=True), 1.0)
            self.assertEqual(interp.conversions, [], f"mode {mode}")
        row = dict(mode=1, speaks=False, targets=0, local=0, blocked=0, slave=False, cross=1.0, group="african")
        interp = run_table_world(table_world(row, host=True, stale=True), 1.0)
        self.assertEqual(conversions_of(interp, "P"), [("scope:te_hc_host", CROSS_STEP)])
        self.assertEqual(wrong_scopes(interp), [])

    def test_nothing_converts_without_a_host(self):
        bad = []
        for mode in (1, 2, 3):
            bad += check_rows((r for r in table_rows(mode) if r["group"] == "african"), host=False)
        self.assertFalse(bad, report(bad))
        # The same world with a host does convert, so the check above is not vacuous.
        row = dict(mode=2, speaks=False, targets=0, local=0, blocked=0, slave=False, cross=1.0, group="african")
        self.assertEqual(conversions_of(run_table_world(table_world(row), 1.0), "P"), [("scope:te_hc_host", STEP)])

    def test_a_state_without_a_primary_culture_takes_the_capitals_host(self):
        # Review Focus 5. Primaries A and B; the capital SC is mostly A. S1 and S2 have no primary culture and take
        # the capital's host, worked out once; S3 has more B than A; S4 has A alone, picked with no pop walk.
        hosts, interp = self.hosts([("S1", [("C_X", 300)]), ("S2", [("C_Y", 200)]),
                                    ("S3", [("C_B", 400), ("C_A", 100), ("C_X", 50)]),
                                    ("S4", [("C_A", 50), ("C_X", 500)]),
                                    ("SC", [("C_A", 500), ("C_B", 100), ("C_X", 50)])])
        self.assertEqual(hosts, {"S1": ("C_A", 1), "S2": ("C_A", 1), "S3": ("C_B", 1), "S4": ("C_A", 1),
                                 "SC": ("C_A", 1)})
        # A count is an every_scope_pop walk (total_size into a local); an any_scope_pop test of presence is not one.
        counting = [w for w in interp.walks if w[0] == "every_scope_pop" and "te_hc_pick_host" in w[2]]
        self.assertEqual([w for w in counting if w[1] == "S4"], [], "one primary culture present: no pop walk")
        self.assertTrue([w for w in counting if w[1] == "S3"], "two primary cultures present: counted by pop walks")
        # The capital's pops are counted at most once a pass beyond SC's own state pass: once per primary culture.
        capital = [w for w in interp.walks if w[0] == "every_scope_pop" and w[1] == "SC"
                   and (len(w[3]) < 2 or w[3][1] != "SC")]
        self.assertLessEqual(len(capital), 2, capital)
        # The capital has no primary culture either: any primary culture with people in the country (changes note 4).
        # A lives only in S5; B nowhere in the country.
        hosts, _ = self.hosts([("S1", [("C_X", 300)]), ("S5", [("C_A", 80), ("C_X", 20)]), ("SC", [("C_X", 100)])])
        self.assertEqual(hosts["S1"], ("C_A", 1))
        # No primary culture has anyone in the country: no host, and nothing converts in that state.
        hosts, interp = self.hosts([("S1", [("C_X", 300)]), ("SC", [("C_X", 100)])], taken=True)
        self.assertEqual(hosts["S1"][1], 0, hosts)
        self.assertEqual([c for c in interp.conversions if c[0].startswith("P_S1_")], [])
        # The same pops with a primary culture living in the country do convert in S1, so that is not vacuous.
        hosts, interp = self.hosts([("S1", [("C_X", 300)]), ("S5", [("C_A", 80)]), ("SC", [("C_X", 100)])],
                                   taken=True)
        self.assertEqual([c[:2] for c in interp.conversions if c[0].startswith("P_S1_")],
                         [("P_S1_0", "scope:te_hc_host")])

    def hosts(self, layout, taken=False):
        """The pass under Unrestricted over the layout's states; each state's host and te_hc_has_host after its pass.
        With `taken`, every pop that is not of a primary culture is taken, so conversions show."""
        w = World(mode=2)
        w.culture("C_A", "european", "l_a")
        w.culture("C_B", "european", "l_b")
        w.culture("C_X", "african", "l_x")
        w.culture("C_Y", "south_asian", "l_y")
        w.country("OWNER", ["C_A", "C_B"], capital="SC", modifiers=country_modifiers(cross=1.0))
        for sid, pops in layout:
            w.state(sid, "OWNER")
            for n, (culture, size) in enumerate(pops):
                w.pop(f"P_{sid}_{n}", sid, culture, size=size)
        hosts = {}
        interp = Interp(script(), w,
                        effects={"te_hcg_save_targets": lambda i, s, a: None,
                                 "te_hc_find_locals": _find_locals_stand_in_empty},
                        triggers={"te_hc_pop_taken":
                                  lambda i, s, a: taken and i.ent(s[-1]).culture not in ("C_A", "C_B")})
        interp.after["te_hc_state_pass"] = lambda i, stack: hosts.__setitem__(
            stack[-1], (i.saved.get("te_hc_host"), i.locals.get("te_hc_has_host")))
        interp.run_effect("te_hc_yearly_country", ["OWNER"])
        return hosts, interp


def _find_locals_stand_in_empty(interp, stack, args):
    for group in GROUPS:
        interp.locals[f"te_hc_has_local_{group}"] = 0


class TakenTest(unittest.TestCase):
    def test_the_taken_test_is_by_heritage_group_against_every_primary_culture(self):
        # Review Focus 4, Paraguay: primary cultures of two heritage groups, the state's host the Indigenous
        # American one. A European pop shares a group with the other primary culture, not the host: not taken. A
        # culture sharing a group but not a heritage trait (a Pole in Germany) is not taken either.
        primaries = (("C_HOST", "indigenous_american", "heritage_guarani"), ("C_OTHER", "european", "heritage_latin"))
        for group, trait, taken in (("european", "heritage_italian", False), ("european", "heritage_latin", False),
                                    ("indigenous_american", "heritage_aymara", False),
                                    ("african", "heritage_yoruba", True), ("south_asian", "heritage_bengali", True)):
            with self.subTest(group=group, trait=trait):
                world = pop_world(group=group, trait=trait, primaries=primaries)
                self.assertEqual(pop_interp(world).trigger("te_hc_pop_taken", POP_STACK), taken)
        # The state test is the same, by group against every primary culture: a state of only European and
        # Indigenous American people has no culture of another group.
        for group, other in (("european", False), ("african", True)):
            with self.subTest(state_with=group):
                world = pop_world(group=group, primaries=primaries)
                self.assertEqual(pop_interp(world).trigger("te_hc_state_has_other_group", ["OWNER", "S1"]), other)
        state_test = words(body_text(TRIGGERS, "te_hc_state_has_other_group"))
        self.assertIn("any_scope_culture", state_test)
        self.assertIn("shares_heritage_trait_group_with_any_primary_culture", state_test)

    def test_a_pop_in_its_homeland_is_taken_only_with_the_state_bool(self):
        for homeland in (False, True):
            for state_bool in (0, 1):
                with self.subTest(homeland=homeland, state_bool=state_bool):
                    world = pop_world(homeland=homeland, state_bool=state_bool)
                    self.assertEqual(pop_interp(world).trigger("te_hc_pop_taken", POP_STACK),
                                     not homeland or bool(state_bool))

    def test_the_status_ladder_covers_five_statuses_at_vanillas_thresholds(self):
        for acceptance in (0, 10, 19.5, 20, 30, 39.5, 40, 50, 59.5, 60, 70, 79.5, 80, 90, 100):
            status = status_of(acceptance)
            for allowed in [(s,) for s in STATUSES] + [STATUSES, ()]:
                with self.subTest(acceptance=acceptance, allowed=allowed):
                    world = pop_world(acceptance=acceptance, allowed=allowed)
                    interp = pop_interp(world)
                    self.assertEqual(interp.trigger("te_hc_pop_status_allowed", POP_STACK), status in allowed)
                    self.assertEqual(interp.trigger("te_hc_pop_taken", POP_STACK), status in allowed)
        triggers = script().triggers
        text = " ".join(triggers[name][1] for name in callees("te_hc_pop_status_allowed =", triggers))
        for number in (2, 3, 4, 5):
            self.assertRegex(text, rf"\bacceptance_status_{number}\b")
        for status in STATUSES:
            self.assertIn(f"country_allow_assimilation_{status}_bool", text)


class OnePersonFloorTest(unittest.TestCase):
    def test_a_fraction_above_zero_converts_at_least_one_person_and_zero_converts_nobody(self):
        # Changes note 1: the small-pop rule (a pop under 50 converting whole) is gone. Where the fraction is above 0
        # at least one person converts (the engine's MIN_ASSIMILATION = 1, once a year): the fraction is floored at
        # 1 / the pop's size, never above 1. A fraction of 0 (a rate of 0, or a crossing share of 0) stays 0.
        self.assertNotRegex(code(VALUES), r"\bte_hc_small_pop\b", "te_hc_small_pop is back in the values file")
        for path in PASS_FILES:
            self.assertNotIn("te_hc_small_pop", code(path), path.name)
        cases = [
            # (size, state_mult, share, te_hc_pop_step, te_hc_pop_cross_step): the note's worked figures first.
            (1000, 0.0, 1.0, 0.024, 0.024),
            (24, 0.0, 1.0, 1 / 24, 1 / 24),          # 0.0417, not the whole pop
            (1, 0.0, 1.0, 1.0, 1.0),
            (1000, 0.0, 0.5, 0.024, 0.012),
            (24, 0.0, 0.5, 1 / 24, 1 / 24),
            (1000, 0.0, 0.0, 0.024, 0.0),            # share 0: nobody crosses, at any size
            (24, 0.0, 0.0, 1 / 24, 0.0),
            (1, 0.0, 0.0, 1.0, 0.0),
            (1000, -1.0, 1.0, 0.0, 0.0),             # rate 0: nobody, at any size
            (24, -1.0, 0.5, 0.0, 0.0),
            (1, -1.0, 1.0, 0.0, 0.0),
            (10, -3.0, 0.5, 0.0, 0.0),
            # Either side of the floor: 1/41 = 0.0244 is above the rate, 1/42 = 0.0238 below it.
            (41, 0.0, 1.0, 1 / 41, 1 / 41),
            (42, 0.0, 1.0, 0.024, 0.024),
            (49, 0.0, 0.5, 0.024, 1 / 49),           # was whole under the small-pop rule; 1/49 = 0.0204
            (2, 0.0, 1.0, 0.5, 0.5),
            (0, 0.0, 1.0, 1.0, 1.0),                 # no lower than one person: never above 1
            (1000, 1.0, 0.5, 0.048, 0.024),
            (1000, 40.0, 1.0, 0.5, 0.5),             # the rate's own cap
            (1000, -0.99, 1.0, 0.001, 0.001),        # a tiny rate: one person in a thousand, not the whole pop
        ]
        for size, state_mult, share, step, cross_step in cases:
            with self.subTest(size=size, state_mult=state_mult, share=share):
                world = rate_world(state_mult=state_mult, size=size, cross=share)
                got_step, got_cross = value_in(world, STEP), value_in(world, CROSS_STEP)
                self.assertAlmostEqual(got_step, step)
                self.assertAlmostEqual(got_cross, cross_step)
                self.assertLessEqual(max(got_step, got_cross), 1.0)
        # The cap at 1 as written: the real inputs cannot reach it (the rate is capped at one half, the floor is at
        # most one person in one), so a rate above 1 is stood in for.
        for rate, share, cross_step in ((1.5, 1.0, 1.0), (1.5, 0.5, 0.75), (4.0, 0.5, 1.0)):
            with self.subTest(stood_in_rate=rate, share=share):
                world = rate_world(size=1000, cross=share)
                self.assertAlmostEqual(value_in(world, STEP, values={"te_hc_pop_rate": rate}), 1.0)
                self.assertAlmostEqual(value_in(world, CROSS_STEP, values={"te_hc_pop_rate": rate}), cross_step)


def any_shared(world, country):
    """te_hc_any_shared as the coordinator's fix round 3 defines it (replacing changes note 5): 1 under Hybrid Cultures
    exactly when some culture (a) has people in the country, (b) shares no heritage group with any primary culture of
    the country, and (c) has a homeland in a state the country holds that is also a primary culture's homeland. It
    need not live in that state, and the host's language is not asked. 0 otherwise, and under the other settings.
    The flag test's oracle only: the prune test reads the script's own flag (script_any_shared)."""
    if world.mode != 1:
        return 0
    groups = {world.ents[c].group for c in world.ents[country].primaries}
    shared = world.primary_homelands(country) & {world.ents[s].region for s in world.items(country, "scope_state")}
    living = {world.ents[pid].culture for pid in world.items(country, "scope_pop")}
    for cid in world.items(country, "scope_culture"):
        culture = world.ents[cid]
        if cid in living and culture.group not in groups and culture.homelands & shared:
            return 1
    return 0


def script_any_shared(world):
    """te_hc_any_shared as the script's own te_hc_yearly_country computes it over the world (its state passes stood
    in for)."""
    _, interp = yearly_walk(world)
    return interp.locals["te_hc_any_shared"]


class LocalCultureTest(unittest.TestCase):
    """te_hc_find_locals run on its own in S1 (state scope), the host P, under Hybrid Cultures, with te_hc_any_shared
    as the script's te_hc_yearly_country computes it for the same world."""

    # (the owner's cultures in order, the levels found, the cultures kept)
    CASES = [
        (["C5", "C6", "C3", "C4"], {}, {}),
        (["C5", "C6", "C3", "C4", "C2"], {"african": 1}, {"african": "C2"}),
        (["C5", "C6", "C3", "C4", "C2", "C1", "C8"], {"african": 2, "south_asian": 1},
         {"african": "C1", "south_asian": "C8"}),
        (["C1", "C2"], {"african": 2}, {"african": "C1"}),        # a homeland here is kept over a later one
        (["C2", "C1"], {"african": 2}, {"african": "C1"}),        # and replaces an earlier shared-homeland one
        (["C2", "C2b"], {"african": 1}, {"african": "C2"}),       # otherwise the first found is kept
        (["C7"], {}, {}),                                         # listed, but nobody in the country (note 4)
        (["C7", "C2"], {"african": 1}, {"african": "C2"}),
    ]
    # Cases where a culture's people live elsewhere than the default: (order, homes, levels, kept).
    MOVED = [
        # C2 lives in the country (S4) and shares the held S2 with P as a homeland; nobody of another group lives in
        # S2. Spec line 108: it is S1's local culture all the same (round 2's finding).
        (["C2"], {"C2": "S4"}, {"african": 1}, {"african": "C2"}),
        (["C2"], {"C2": "S3"}, {}, {}),                           # its only people are in OTHER's S3
        (["C3"], {"C3": "S4"}, {}, {}),                           # its homeland shared with P is OTHER's S3
        (["C4", "C2"], {"C2": "S4", "C4": "S2"}, {"african": 1}, {"african": "C2"}),
    ]

    def world(self, order, homes=None, mode=1):
        # Regions: R1 is S1's; the owner holds S2 (a homeland of the primary culture P) and S4 (of none); OTHER
        # holds S3, a homeland of P. C7 would qualify in S1 but its only people are in OTHER's S3: the country lists
        # it (as the engine's every_scope_culture might) with nobody there. `homes` moves a culture's people.
        homes = dict(homes or {})
        w = World(mode=mode)
        w.culture("P", "european", "l_host", homelands={"R2", "R3"})
        cultures = {
            "C1": ("african", "l_host", {"R1"}),        # its homeland is this state: level 2
            "C1b": ("african", "l_host", {"R1"}),
            "C2": ("african", "l_host", {"R2"}),        # shares an owned homeland with P: level 1
            "C2b": ("african", "l_host", {"R2"}),
            "C3": ("african", "l_host", {"R3"}),        # shares a homeland with P, but the owner does not hold it
            "C4": ("african", "l_host", {"R4"}),        # an owned homeland, but not a primary culture's
            "C5": ("african", "l_other", {"R1", "R2"}),  # does not speak the host's language
            "C6": ("european", "l_host", {"R1", "R2"}),  # shares the primary culture's heritage group
            "C7": ("african", "l_host", {"R1"}),
            "C8": ("south_asian", "l_host", {"R2"}),
        }
        for cid, (group, language, homelands) in cultures.items():
            w.culture(cid, group, language, homelands=homelands)
        w.country("OWNER", ["P"], capital="S2", modifiers=country_modifiers(cross=1.0), cultures=["P"] + order)
        w.country("OTHER", [])
        w.state("S1", "OWNER", region="R1")
        w.state("S2", "OWNER", region="R2")
        w.state("S3", "OTHER", region="R3")
        w.state("S4", "OWNER", region="R4")
        # Only C1 and C1b live in S1 itself: the rest of the owner's cultures live elsewhere in the country.
        for cid in order:
            if cid != "C7":
                w.pop(f"P_{cid}", homes.get(cid, "S1" if cid in ("C1", "C1b") else "S2"), cid)
        w.pop("P_C7", "S3", "C7")
        w.pop("P_P", "S1", "P")
        return w

    def find(self, order, stale=0, homes=None, shared=None):
        """te_hc_find_locals in S1. The flag is `shared` where given, else the script's own: te_hc_yearly_country run
        over a copy of the same world."""
        w = self.world(order, homes)
        shared = script_any_shared(self.world(order, homes)) if shared is None else shared
        locals_ = dict(pass_locals(), te_hc_has_host=1, te_hc_has_targets=0, te_hc_any_shared=shared)
        saved = {"te_hc_owner": "OWNER", "te_hc_state": "S1", "te_hc_host": "P"}
        if stale:
            for group in GROUPS:
                locals_[f"te_hc_has_local_{group}"] = stale
                saved[f"te_hc_l_{group}"] = "C7"
        interp = Interp(script(), w, locals_=locals_, saved=saved)
        interp.run_effect("te_hc_find_locals", ["OWNER", "S1"])
        levels = {g: interp.locals.get(f"te_hc_has_local_{g}") for g in GROUPS}
        kept = {g: interp.saved.get(f"te_hc_l_{g}") for g in GROUPS if levels[g]}
        return levels, kept, interp

    def test_a_local_culture_needs_people_language_group_and_a_shared_homeland(self):
        nothing = {g: 0 for g in GROUPS}
        for order, levels, kept in self.CASES:
            with self.subTest(order=order):
                got_levels, got_kept, _ = self.find(order)
                self.assertEqual(got_levels, dict(nothing, **levels))
                self.assertEqual(got_kept, kept)
        # Two whose homeland this state is: one of them, at level 2.
        got_levels, got_kept, _ = self.find(["C1", "C1b"])
        self.assertEqual(got_levels["african"], 2)
        self.assertIn(got_kept["african"], ("C1", "C1b"))
        # The cheap trait tests come before any walk of the owner's (or a culture's homeland) states.
        _, _, interp = self.find(["C5", "C6", "C2"])
        state_walks = [w for w in interp.walks if "state" in w[0] and set(w[3]) & {"C5", "C6"}]
        self.assertEqual(state_walks, [])

    def test_the_shared_homeland_flag_only_prunes_work(self):
        # Changes note 5: te_hc_any_shared lets te_hc_find_locals skip the shared-homeland walk where it cannot
        # succeed; "the meaning of a local culture is unchanged". So each case finds the same with the flag as the
        # country pass sets it and with the flag forced to 1 (no pruning), and that is the case's expected result.
        # The flag is the script's own (te_hc_yearly_country over the same world), not a restatement of it.
        nothing = {g: 0 for g in GROUPS}
        cases = [(order, None, levels, kept) for order, levels, kept in self.CASES] + self.MOVED
        flags = set()
        for order, homes, levels, kept in cases:
            with self.subTest(order=order, homes=homes):
                flags.add(script_any_shared(self.world(order, homes)))
                pruned = self.find(order, homes=homes)[:2]
                unpruned = self.find(order, homes=homes, shared=1)[:2]
                self.assertEqual(unpruned, (dict(nothing, **levels), kept))
                self.assertEqual(pruned, unpruned)
        # Both values occur, so the cases do test the pruning (with the flag at 0 the branch is skipped).
        self.assertEqual(flags, {0, 1})

    def test_the_shared_homeland_flag_is_set_where_a_shared_homeland_holds_another_group(self):
        # te_hc_any_shared, as te_hc_yearly_country sets it (fix round 3's definition): 1 exactly when, under Hybrid
        # Cultures, some culture with people in the country, of no primary culture's heritage group, has a homeland in
        # a state the country holds that is also a homeland of a primary culture (P: R2, R3; the owner holds R1, R2,
        # R4). It need not live in that state; its language is not asked.
        cases = [
            (["C2"], None, 1, 1),               # C2 lives in S2, its homeland and P's
            (["C8"], None, 1, 1),
            (["C5"], None, 1, 1),               # the flag asks no language
            (["C2"], {"C2": "S4"}, 1, 1),       # C2 lives elsewhere in the country; nobody of another group in S2
            (["C2"], {"C2": "S1"}, 1, 1),
            (["C4", "C2"], {"C2": "S4", "C4": "S2"}, 1, 1),
            (["C2"], {"C2": "S3"}, 1, 0),       # listed, but its only people are in OTHER's S3
            (["C3"], {"C3": "S3"}, 1, 0),       # the shared homeland R3 is OTHER's
            (["C3"], None, 1, 0),               # living in the held S2 does not make S2 its homeland
            (["C6"], None, 1, 0),               # C6 shares P's heritage group
            (["C4"], {"C4": "S4"}, 1, 0),       # S4 is C4's homeland but no primary culture's
            (["C4"], {"C4": "S2"}, 1, 0),       # living in P's homeland S2 is not having a homeland there
            (["C1"], None, 1, 0),               # S1 is C1's homeland but no primary culture's
            (["C7"], None, 1, 0),
            (["C2"], None, 2, 0),               # not under Unrestricted
            (["C2"], None, 3, 0),               # nor None
            (["C2"], {"C2": "S4"}, 2, 0),
        ]
        for order, homes, mode, flag in cases:
            with self.subTest(order=order, homes=homes, mode=mode):
                world = self.world(order, homes, mode=mode)
                self.assertEqual(any_shared(world, "OWNER"), flag)
                _, interp = yearly_walk(world)
                self.assertEqual(interp.locals.get("te_hc_any_shared"), flag)

    def test_local_flags_are_reset_in_every_state(self):
        # Review Focus 2: every group's local is cleared in each state before any culture is kept, so a local
        # culture found in an earlier state is never read in this one.
        levels, kept, _ = self.find(["C5", "C3"], stale=2)
        self.assertEqual(levels, {g: 0 for g in GROUPS})
        levels, kept, _ = self.find(["C2"], stale=2)
        self.assertEqual(levels, dict({g: 0 for g in GROUPS}, african=1))
        self.assertEqual(kept, {"african": "C2"})
        # Under Hybrid Cultures each state's pass calls te_hc_find_locals and te_hcg_save_targets, after the host.
        row = dict(mode=1, speaks=False, targets=1, local=0, blocked=0, slave=False, cross=1.0, group="african")
        interp = run_table_world(table_world(row, stale=True), 1.0)
        for sid in ("S0", "S1"):
            names = [name for name, scope in interp.calls if scope == sid]
            for name in ("te_hc_find_locals", "te_hcg_save_targets"):
                self.assertEqual(names.count(name), 1, (sid, name, names))
                self.assertLess(names.index("te_hc_pick_host"), names.index(name), (sid, names))

    def test_the_local_search_names_no_culture(self):
        effects, triggers = script().effects, script().triggers
        text = body_text(EFFECTS, "te_hc_find_locals")
        for name in callees(text, effects) + callees(text, triggers):
            text += " " + (effects.get(name) or triggers.get(name))[1]
        self.assertNotIn("cu:", text)
        self.assertEqual(named_cultures(text), set())


class LiftTest(unittest.TestCase):
    """The new-community penalty (Workshop, 2026-12-04): a culture's first people in a state found a community that
    starts 40 points down and climbs back a point a year (the mod's defines), so a new hybrid sat below the older
    cultures of its heritage group and the engine sent its pops to them. Under Hybrid Cultures, after a state's pop
    walk, the pass sets the community delta of each culture the language step converted pops into back to 0: once a
    culture a state, only where its community exists, only where the delta is below 0, and never for a culture no pop
    joined this pass, so one that arrives by migration keeps the penalty."""

    def world(self, mode=1, groups=("middle_eastern",), taken=None, delta=-40.0, community=True, local=0, pops=1,
              states=("S1",)):
        """Each state of `states` holds, for each group of `groups`, `pops` pops of culture C_P_<group> (not
        speaking the host's language) that the pass takes when the group is in `taken` (default all), and, with
        `community`, one pop each of the state's hybrid and local culture for the group, whose deltas are `delta`."""
        taken = groups if taken is None else taken
        w = World(mode=mode)
        w.culture("C_HOST", "european", "l_host")
        for g in groups:
            w.culture(f"C_P_{g}", g, "l_pop")
        w.country("OWNER", ["C_HOST"], capital="SC", modifiers=country_modifiers(cross=1.0))
        for sid in states:
            w.state(sid, "OWNER", other=True, host=True, host_culture="C_HOST", targets=1,
                    locals={g: local for g in groups})
            for g in GROUPS:
                w.culture(f"HYB_{g}_{sid}", g, "l_host")
                w.culture(f"LOC_{g}_{sid}", g, "l_host")
            for g in groups:
                for n in range(pops if g in taken else 0):
                    w.pop(f"P_{g}_{sid}_{n}", sid, f"C_P_{g}")
                if community:
                    for culture in (f"HYB_{g}_{sid}", f"LOC_{g}_{sid}"):
                        w.pop(f"OLD_{culture}", sid, culture)
                        w.deltas[(sid, culture)] = delta
        w.state("SC", "OWNER", other=False, host=True, host_culture="C_HOST", targets=False, locals={})
        w.pop("P_CAP", "SC", "C_HOST")
        return w

    def run_pass(self, world):
        interp = Interp(
            script(), world,
            effects={"te_hc_pick_host": _pick_host_stand_in, "te_hcg_save_targets": _save_targets_stand_in,
                     "te_hc_find_locals": _find_locals_stand_in},
            triggers={"te_hc_state_has_other_group":
                      lambda i, s, a: _in_scope(i, s, "state", "te_hc_state_has_other_group").facts["other"],
                      "te_hc_pop_taken":
                      lambda i, s, a: _in_scope(i, s, "pop", "te_hc_pop_taken").culture.startswith("C_P_"),
                      "te_hc_speaks_host":
                      lambda i, s, a: i.ent(_in_scope(i, s, "pop", "te_hc_speaks_host").culture).language == "l_host"},
            values={"te_hc_pop_rate": 0.024, STEP: 0.024, CROSS_STEP: 0.024},
        )
        interp.run_effect("te_hc_yearly_country", ["OWNER"])
        return interp

    def test_a_new_hybrid_community_is_lifted_to_zero(self):
        world = self.world()
        interp = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "P_middle_eastern_S1_0"), [("scope:te_hc_t_middle_eastern", STEP)])
        self.assertEqual(interp.acceptance_adds, [("S1", "HYB_middle_eastern_S1", 40.0)])
        self.assertEqual(world.deltas[("S1", "HYB_middle_eastern_S1")], 0.0)
        self.assertEqual(world.deltas[("S1", "LOC_middle_eastern_S1")], -40.0)

    def test_a_local_culture_is_lifted_in_place_of_the_hybrid(self):
        world = self.world(local=1)
        interp = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "P_middle_eastern_S1_0"), [("scope:te_hc_l_middle_eastern", STEP)])
        self.assertEqual(interp.acceptance_adds, [("S1", "LOC_middle_eastern_S1", 40.0)])
        self.assertEqual(world.deltas[("S1", "HYB_middle_eastern_S1")], -40.0)

    def test_a_partly_faded_penalty_is_lifted_by_what_is_left(self):
        interp = self.run_pass(self.world(delta=-12.5))
        self.assertEqual(interp.acceptance_adds, [("S1", "HYB_middle_eastern_S1", 12.5)])

    def test_many_pops_into_one_culture_lift_it_once(self):
        # Whether a read sees an add made earlier in the same effect is unread, so the add is made once a state.
        interp = self.run_pass(self.world(pops=3))
        self.assertEqual(len(conversions_of(interp, "P_middle_eastern_S1_2")), 1)
        self.assertEqual(interp.acceptance_adds, [("S1", "HYB_middle_eastern_S1", 40.0)])

    def test_each_group_lifts_its_own_target(self):
        world = self.world(groups=("middle_eastern", "african"))
        interp = self.run_pass(world)
        self.assertEqual(sorted(interp.acceptance_adds),
                         [("S1", "HYB_african_S1", 40.0), ("S1", "HYB_middle_eastern_S1", 40.0)])

    def test_a_culture_no_pop_joined_keeps_its_penalty(self):
        # The African hybrid has a community 40 points down (its people came by migration), but no African pop was
        # taken this pass: it keeps the penalty, as in the base game.
        world = self.world(groups=("middle_eastern", "african"), taken=("middle_eastern",))
        interp = self.run_pass(world)
        self.assertEqual(interp.acceptance_adds, [("S1", "HYB_middle_eastern_S1", 40.0)])
        self.assertEqual(world.deltas[("S1", "HYB_african_S1")], -40.0)

    def test_nothing_is_read_where_the_community_does_not_exist(self):
        # The first year's hybrid may have no community yet (whether change_pop_culture founds one at once is
        # unread): the delta is not read there, and the lift waits for the next pass.
        interp = self.run_pass(self.world(community=False))
        self.assertEqual(len(conversions_of(interp, "P_middle_eastern_S1_0")), 1)
        self.assertEqual(interp.acceptance_adds, [])

    def test_a_delta_at_or_above_zero_is_left(self):
        for delta in (0.0, 5.0):
            with self.subTest(delta=delta):
                self.assertEqual(self.run_pass(self.world(delta=delta)).acceptance_adds, [])

    def test_only_under_hybrid_cultures(self):
        for mode in (2, 3):
            with self.subTest(mode=mode):
                interp = self.run_pass(self.world(mode=mode))
                self.assertEqual(conversions_of(interp, "P_middle_eastern_S1_0")[0][0], "scope:te_hc_host")
                self.assertEqual(interp.acceptance_adds, [])
                names = {name for name, _ in interp.calls}
                self.assertNotIn("te_hc_lift_communities", names)
                self.assertNotIn("te_hc_reset_into", names)

    def test_a_conversion_in_one_state_lifts_nothing_in_the_next(self):
        # The te_hc_into_<group> flags are locals that outlive a state's pass: each state resets them first.
        world = self.world(states=("S0", "S1"))
        world.ents["S1"].pops = [pid for pid in world.ents["S1"].pops if not pid.startswith("P_")]
        interp = self.run_pass(world)
        self.assertEqual(interp.acceptance_adds, [("S0", "HYB_middle_eastern_S0", 40.0)])
        self.assertEqual(world.deltas[("S1", "HYB_middle_eastern_S1")], -40.0)

    def test_the_lift_comes_after_the_walk_and_the_reset_before_it(self):
        interp = self.run_pass(self.world(pops=2))
        calls = interp.calls
        reset = calls.index(("te_hc_reset_into", "S1"))
        lift = calls.index(("te_hc_lift_communities", "S1"))
        converts = [i for i, (name, scope) in enumerate(calls) if name == "te_hc_convert_pop"]
        self.assertEqual(len(converts), 2)
        self.assertLess(reset, min(converts))
        self.assertGreater(lift, max(converts))



REDIRECT_STEP, FLOW = "te_hc_redirect_step", "te_hc_pop_flow"


class RedirectTest(unittest.TestCase):
    """The engine's step within the group, under Unrestricted (#2591). The define still lets the engine move a pop of
    another heritage group than the primary cultures into the most accepted culture of its own group in the state: a
    Fulbe pop in a French-held Bambara homeland became Bambara and stayed so, where the base game would have made it
    French. The receivers of a group in a state are its cultures living there that are not themselves assimilating
    and read the highest acceptance among those. Where a taken pop is assimilating and its culture reads strictly below
    its group's receivers, the pass leaves the pop to the engine, counts the people the engine takes from it in a year
    (te_hc_pop_flow), and after the pop walk moves that many of the receivers' people into the host, shared by size.
    The receivers' own pops still join the host as any taken pop does: outside their homeland, or where the state
    carries state_allow_assimilation_in_homeland_bool (Promote National Values, Linguistic Purity)."""

    def world(self, mode=2, receivers=(("C_BAM", True, 5000),), sources=(("C_FUL", 1000, True, False),),
              state_bool=0, states=("S1",), acceptance=None, source_acceptance=30.0):
        """An owner with the primary culture C_FR (European). Each state of `states` holds a French pop and, for each
        receiver (culture, at home in the state, people), one African pop of it that is not assimilating, and for
        each source (culture, people, assimilating, slave) one African pop of it. Acceptance in each state: C_FR 100,
        receivers 50, sources `source_acceptance` (a newer community: the engine moves a pop only into a more
        accepted culture), and `acceptance` over those."""
        w = World(mode=mode)
        w.culture("C_FR", "european", "l_fr")
        regions = {f"R_{sid}" for sid in states}
        cultures = {c for c, *_ in receivers} | {c for c, *_ in sources}
        for cid in sorted(cultures):
            at_home = any(c == cid and home for c, home, _ in receivers)
            w.culture(cid, "african", f"l_{cid}", homelands=regions if at_home else {"R_ELSEWHERE"})
        w.country("OWNER", ["C_FR"], capital="SC", modifiers=country_modifiers(cross=0.0))
        for sid in states:
            w.state(sid, "OWNER", modifiers={HOMELAND_BOOL: float(state_bool)})
            w.pop(f"FR_{sid}", sid, "C_FR")
            for cid, _, size in receivers:
                w.pop(f"{cid}_{sid}", sid, cid, size=size)
            for n, (cid, size, assimilating, slave) in enumerate(sources):
                w.pop(f"{cid}_{sid}_{n}", sid, cid, size=size, assimilating=assimilating, slave=slave)
        w.state("SC", "OWNER")
        w.pop("FR_SC", "SC", "C_FR")
        receiving = {c for c, *_ in receivers}
        for sid in states:
            for cid in cultures - receiving:
                w.acceptance[(sid, cid)] = source_acceptance
        for (sid, cid), value in (acceptance or {}).items():
            w.acceptance[(sid, cid)] = value
        return w

    def run_pass(self, world):
        interp = Interp(script(), world)
        values = {}
        # Each redirect's fraction, as te_hc_redirect_step reads it at the conversion.
        original = interp.change_pop_culture

        def record(n, stack):
            original(n, stack)
            if n.child("value").value == REDIRECT_STEP:
                values[stack[-1]] = interp.value(REDIRECT_STEP, stack)
        interp.change_pop_culture = record
        interp.run_effect("te_hc_yearly_country", ["OWNER"])
        return interp, values

    def test_the_sahel_case_moves_the_receivers_people_not_the_source(self):
        # A Fulbe pop the engine moves into Bambara, at home in the state: the pass leaves the Fulbe pop to the engine
        # and moves 2.4% of its 1,000 people, 24, out of the Bambara pop of 5,000 into French.
        world = self.world()
        interp, values = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "C_FUL_S1_0"), [])
        self.assertEqual(conversions_of(interp, "C_BAM_S1"), [("scope:te_hc_host", REDIRECT_STEP)])
        self.assertAlmostEqual(values["C_BAM_S1"], 24 / 5000)
        self.assertEqual([saved for pop, _, saved, _ in interp.conversions], ["C_FR"])

    def test_the_homeland_bool_lets_the_receiver_join_the_host_too(self):
        # With the state bool (Promote National Values, Linguistic Purity) the Bambara pop in its homeland is taken as
        # any pop is: it joins the host at its own rate, 0.75 of it in a homeland, and gives up the redirect besides.
        world = self.world(state_bool=1)
        interp, values = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "C_FUL_S1_0"), [])
        self.assertEqual(conversions_of(interp, "C_BAM_S1"),
                         [("scope:te_hc_host", STEP), ("scope:te_hc_host", REDIRECT_STEP)])
        self.assertAlmostEqual(value_in(world, STEP, stack=["OWNER", "S1", "C_BAM_S1"]), 0.024 * 0.75)
        self.assertAlmostEqual(values["C_BAM_S1"], 24 / 5000)
        # And a Fulbe pop in its own homeland is taken only with the bool: without it there is no flow (Bambara, not at
        # home here, joins the host at its own rate only); with it the engine's share is the homeland rate.
        world = self.world(receivers=(("C_BAM", False, 5000),), sources=(("C_FUL", 1000, True, False),))
        world.ents["C_FUL"].homelands = {"R_S1"}
        interp, _ = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "C_FUL_S1_0"), [])
        self.assertEqual(conversions_of(interp, "C_BAM_S1"), [("scope:te_hc_host", STEP)])
        world = self.world(receivers=(("C_BAM", False, 5000),), state_bool=1)
        world.ents["C_FUL"].homelands = {"R_S1"}
        interp, values = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "C_FUL_S1_0"), [])
        self.assertAlmostEqual(values["C_BAM_S1"], 0.024 * 0.75 * 1000 / 5000)

    def test_a_receiver_outside_its_homeland_drains_at_its_own_rate_and_the_redirect(self):
        # The Maghreb: the engine moves Maghrebi into Sephardic, which is not at home in Algeria. Sephardic is taken
        # and joins the host at its rate, and gives up what the engine moved into it: one step's time, not two.
        world = self.world(receivers=(("C_SEP", False, 2000),), sources=(("C_MAG", 1000, True, False),))
        interp, values = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "C_MAG_S1_0"), [])
        self.assertEqual(conversions_of(interp, "C_SEP_S1"),
                         [("scope:te_hc_host", STEP), ("scope:te_hc_host", REDIRECT_STEP)])
        self.assertAlmostEqual(values["C_SEP_S1"], 24 / 2000)

    def test_a_pop_the_engine_is_not_moving_joins_the_host_as_before(self):
        world = self.world(sources=(("C_FUL", 1000, False, False),))
        interp, _ = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "C_FUL_S1_0"), [("scope:te_hc_host", STEP)])
        self.assertEqual(conversions_of(interp, "C_BAM_S1"), [])

    def test_with_no_receiver_the_pop_joins_the_host_as_before(self):
        # Every culture of the group in the state is assimilating: none is the one the engine moves people into.
        world = self.world(receivers=(), sources=(("C_FUL", 1000, True, False), ("C_MAN", 800, True, False)))
        interp, _ = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "C_FUL_S1_0"), [("scope:te_hc_host", STEP)])
        self.assertEqual(conversions_of(interp, "C_MAN_S1_1"), [("scope:te_hc_host", STEP)])
        # A receiver of another heritage group is no receiver for an African pop.
        world = self.world(receivers=(("C_BAM", True, 5000),))
        world.ents["C_BAM"].group = "middle_eastern"
        interp, _ = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "C_FUL_S1_0"), [("scope:te_hc_host", STEP)])
        self.assertEqual(conversions_of(interp, "C_BAM_S1"), [])

    def test_a_culture_with_one_pop_assimilating_is_no_receiver(self):
        # Fulbe pops both assimilating and not: Fulbe is a source, so it is no receiver even where it reads highest.
        # Bambara is the receiver, and the Fulbe pop the engine leaves joins the host as before.
        world = self.world(sources=(("C_FUL", 1000, True, False), ("C_FUL", 600, False, False)),
                           acceptance={("S1", "C_FUL"): 70.0, ("S1", "C_BAM"): 80.0})
        interp, values = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "C_FUL_S1_0"), [])
        self.assertEqual(conversions_of(interp, "C_FUL_S1_1"), [("scope:te_hc_host", STEP)])
        self.assertEqual(conversions_of(interp, "C_BAM_S1"), [("scope:te_hc_host", REDIRECT_STEP)])

    def test_the_receivers_are_the_most_accepted_and_ties_share_by_size(self):
        # Two candidates: the more accepted takes the whole redirect; tied, both give it up by size (the engine's
        # pick among cultures tied at the top is unknown, review 2026-12-12), so neither keeps the whole inflow nor
        # gives up natives for the whole of it.
        receivers = (("C_BAM", True, 5000), ("C_MAN", False, 3000))
        for acceptance, chosen in (({("S1", "C_BAM"): 40.0, ("S1", "C_MAN"): 60.0}, {"C_MAN_S1": 24 / 3000}),
                                   ({("S1", "C_BAM"): 60.0, ("S1", "C_MAN"): 40.0}, {"C_BAM_S1": 24 / 5000}),
                                   ({}, {"C_BAM_S1": 24 / 8000, "C_MAN_S1": 24 / 8000})):
            with self.subTest(acceptance=acceptance):
                interp, values = self.run_pass(self.world(receivers=receivers, acceptance=acceptance))
                self.assertEqual(sorted(values), sorted(chosen))
                for pop, fraction in chosen.items():
                    self.assertAlmostEqual(values[pop], fraction)
                self.assertEqual(interp.locals["te_hc_rd_n"], len(chosen))

    def test_a_source_not_below_its_receivers_joins_the_host_as_before(self):
        # The engine moves a pop only into a more accepted culture, so a source that reads as high as the receivers
        # is not theirs to answer: it joins the host as before, and nothing is redirected. So does every source where
        # the read gives one figure for every culture, or nothing.
        for source in (50.0, 60.0):
            with self.subTest(source=source):
                interp, values = self.run_pass(self.world(source_acceptance=source))
                self.assertEqual(conversions_of(interp, "C_FUL_S1_0"), [("scope:te_hc_host", STEP)])
                self.assertEqual(values, {})
                self.assertEqual((interp.locals["te_hc_placed"], interp.locals["te_hc_unplaced"]), (0, 1))
        world = self.world()
        for key in list(world.acceptance) + [("S1", "C_FR"), ("S1", "C_BAM")]:
            world.acceptance[key] = 0.0
        interp, values = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "C_FUL_S1_0"), [("scope:te_hc_host", STEP)])
        self.assertEqual(values, {})

    def test_flows_add_up_and_each_group_redirects_its_own(self):
        # Two African sources into Bambara: 24 + 12 people. A South Asian source into a South Asian receiver: 24.
        world = self.world(sources=(("C_FUL", 1000, True, False), ("C_MAN", 500, True, False)))
        world.culture("C_BEN", "south_asian", "l_ben")
        world.culture("C_TAM", "south_asian", "l_tam")
        world.pop("C_BEN_S1", "S1", "C_BEN", size=1000, assimilating=True)
        world.pop("C_TAM_S1", "S1", "C_TAM", size=3000)
        world.acceptance[("S1", "C_BEN")] = 30.0
        interp, values = self.run_pass(world)
        self.assertAlmostEqual(values["C_BAM_S1"], 36 / 5000)
        self.assertAlmostEqual(values["C_TAM_S1"], 24 / 3000)
        self.assertEqual(conversions_of(interp, "C_BEN_S1"), [])

    def test_the_flow_is_shared_over_the_receivers_pops_by_size(self):
        world = self.world()
        world.pop("C_BAM_S1_b", "S1", "C_BAM", size=3000)
        interp, values = self.run_pass(world)
        self.assertAlmostEqual(values["C_BAM_S1"], 24 / 8000)
        self.assertAlmostEqual(values["C_BAM_S1_b"], 24 / 8000)
        # No cap below the whole (review, 2026-12-12): a small receiver whose pool is mostly this year's inflow gives
        # it all up. 1,000 Bambara natives and 1,000,000 Fulbe: the pool holds the year's 24,000 too.
        interp, values = self.run_pass(self.world(receivers=(("C_BAM", True, 25000),),
                                                  sources=(("C_FUL", 1000000, True, False),)))
        self.assertAlmostEqual(values["C_BAM_S1"], 24000 / 25000)
        # A flow past the pool (an overestimate, as in the year a source starts) takes the whole receiver, no more.
        interp, values = self.run_pass(self.world(receivers=(("C_BAM", True, 20),)))
        self.assertAlmostEqual(values["C_BAM_S1"], 1.0)
        # One person at least, as every conversion of the pass.
        interp, values = self.run_pass(self.world(receivers=(("C_BAM", True, 100000),),
                                                  sources=(("C_FUL", 10, True, False),)))
        self.assertAlmostEqual(values["C_BAM_S1"], 1 / 100000)

    def test_slaves_are_neither_counted_nor_redirected(self):
        # The base game keeps a slave inside its heritage group too: no flow from a slave, no slave pop of the
        # receiver joins the host, and a receiver of slaves only takes no redirect.
        world = self.world(sources=(("C_FUL", 1000, True, True),))
        interp, _ = self.run_pass(world)
        self.assertEqual(interp.conversions, [])
        world = self.world()
        world.pop("C_BAM_S1_slaves", "S1", "C_BAM", size=5000, slave=True)
        interp, values = self.run_pass(world)
        self.assertEqual(conversions_of(interp, "C_BAM_S1_slaves"), [])
        self.assertAlmostEqual(values["C_BAM_S1"], 24 / 5000)
        world = self.world()
        world.ents["C_BAM_S1"].slave = True
        interp, _ = self.run_pass(world)
        self.assertEqual(interp.conversions, [])

    def test_a_zero_rate_gives_no_flow(self):
        world = self.world()
        world.ents["S1"].modifiers[STATE_MULT] = -1.0
        interp, _ = self.run_pass(world)
        self.assertEqual(interp.conversions, [])

    def test_only_under_unrestricted(self):
        # Under Hybrid Cultures and None the assimilating pop takes the table's step, and nothing is redirected.
        for mode in (1, 3):
            with self.subTest(mode=mode):
                world = self.world(mode=mode)
                world.ents["OWNER"].modifiers[SHARE] = 1.0
                interp = Interp(script(), world, effects={"te_hcg_save_targets": lambda i, s, a: None})
                interp.run_effect("te_hc_yearly_country", ["OWNER"])
                self.assertEqual(conversions_of(interp, "C_FUL_S1_0"), [("scope:te_hc_host", CROSS_STEP)])
                self.assertEqual(conversions_of(interp, "C_BAM_S1"), [])
                names = {name for name, _ in interp.calls}
                for name in ("te_hc_find_receivers", "te_hc_siphon", "te_hc_redirect_flows"):
                    self.assertNotIn(name, names)

    def test_a_flow_in_one_state_is_not_redirected_in_the_next(self):
        # The flows and receivers are locals that outlive a state's pass: each state resets them first. S1 has no
        # Fulbe pop, so nothing of Bambara moves there.
        world = self.world(states=("S0", "S1"))
        world.ents["S1"].pops = [pid for pid in world.ents["S1"].pops if not pid.startswith("C_FUL")]
        interp, values = self.run_pass(world)
        self.assertEqual(sorted(values), ["C_BAM_S0"])
        self.assertEqual(conversions_of(interp, "C_BAM_S1"), [])
        # S1 has a Fulbe pop the engine moves, but no Bambara: the receiver found in S0 is not S1's, and the Fulbe
        # pop there joins the host as before.
        world = self.world(states=("S0", "S1"))
        world.ents["S1"].pops = [pid for pid in world.ents["S1"].pops if not pid.startswith("C_BAM")]
        interp, values = self.run_pass(world)
        self.assertEqual(sorted(values), ["C_BAM_S0"])
        self.assertEqual(conversions_of(interp, "C_FUL_S1_0"), [("scope:te_hc_host", STEP)])
        # The list of candidates lasts one state's pass.
        self.assertEqual([key for key in interp.lists if key[1] == "te_hc_rcands"], [])

    def test_a_state_with_no_pop_assimilating_walks_no_cultures(self):
        world = self.world(sources=(("C_FUL", 1000, False, False),))
        interp, _ = self.run_pass(world)
        walks = [w for w in interp.walks if w[0] == "every_scope_culture" and "te_hc_find_receivers" in w[2]]
        self.assertEqual(walks, [])
        interp, _ = self.run_pass(self.world())
        walks = [w for w in interp.walks if w[0] == "every_scope_culture" and "te_hc_find_receivers" in w[2]]
        self.assertEqual(len(walks), 1)

    def test_the_redirect_fraction_keeps_its_digits_in_the_engines_units(self):
        # Values are stored in units of 1e-5. A flow of 50 over a pool of 1.5 million is 0.0000333, kept as 0.00003:
        # 45 people for 50. The flow and the pool are whole people, so the fraction is cut once, at the division.
        world = self.world(receivers=(("C_BAM", True, 1500000),))
        interp = Interp(script(), world, locals_={"te_hc_flow": 50.0, "te_hc_pool": 1500000.0},
                        saved={"te_hc_owner": "OWNER", "te_hc_state": "S1"})
        fraction = interp.value(REDIRECT_STEP, ["OWNER", "S1", "C_BAM_S1"])
        self.assertAlmostEqual(fraction, 50 / 1500000)
        self.assertGreaterEqual(math.floor(fraction * 100000) / 100000 * 1500000, 45)

    def test_the_receivers_come_before_the_walk_and_the_redirect_after(self):
        interp, _ = self.run_pass(self.world())
        calls = interp.calls
        find = calls.index(("te_hc_find_receivers", "S1"))
        redirect = calls.index(("te_hc_redirect_flows", "S1"))
        converts = [i for i, (name, scope) in enumerate(calls) if name == "te_hc_convert_pop"]
        self.assertTrue(converts)
        self.assertLess(find, min(converts))
        self.assertGreater(redirect, max(converts))

    def test_the_flow_is_the_passs_own_fraction_of_the_pop(self):
        for size, state_mult in ((1000, 0.0), (1000, 1.0), (10, 0.0), (1000, 40.0)):
            with self.subTest(size=size, state_mult=state_mult):
                world = rate_world(size=size, state_mult=state_mult)
                self.assertAlmostEqual(value_in(world, FLOW), value_in(world, STEP) * size)


def culture_keys():
    keys = set(vanilla_parsed.load(str(ROOT / "vanilla_parsed")).data["Cultures"])
    for path in sorted((ROOT / "common/cultures").glob("*.txt")):
        keys |= set(re.findall(r"(?m)^(\w+)\s*=\s*\{", code(path)))
    return keys


def named_cultures(text):
    """Culture keys written as a value (right of an operator, or in a list). Keys are left out: `min = 0` is an
    operation, though `min` is also vanilla's Min culture."""
    values = {n.value for n in walk_nodes(parse(text)) if n.value} | \
             {n.key for n in walk_nodes(parse(text)) if n.op is None and n.key}
    return values & culture_keys()


class NamesNoCultureTest(unittest.TestCase):
    def test_the_pass_names_no_culture(self):
        for path in PASS_FILES:
            with self.subTest(path=path.name):
                text = code(path)
                if path == TRIGGERS:
                    # The one literal: the sentinel, in te_hc_mode_hybrid.
                    self.assertEqual(re.findall(r"cu:\w+", text), [f"cu:{cfg.SENTINEL}"])
                    self.assertIn(f"cu:{cfg.SENTINEL}", body_text(TRIGGERS, "te_hc_mode_hybrid"))
                    text = text.replace(f"cu:{cfg.SENTINEL}", "the_sentinel")
                self.assertNotIn("cu:", text)
                self.assertEqual(named_cultures(text), set())


class StateRecordTest(unittest.TestCase):
    """The pass's record for the pop panel (gui/00_te_pop_details.gui). The define keeps the engine from naming a
    target across heritage groups, so the panel's assimilation icon never showed the yearly step: a Workshop player
    (2026-12-20) read Vietnamese and Gujarati pops in the United States as never becoming American. A pop takes no
    variables (in game, 2026-12-20: "This scope doesn't support variables. Scope: Pop"), so each state the pass walks
    keeps the host (te_hc_host_rec), the share of the rate for joining it (te_hc_rec_share) and two lists of the
    cultures it moved this year, into the host (te_hc_shown) or by the language step (te_hc_shown_lang). Every state
    of the country loses last year's record first."""

    def usa(self, acceptance=50.0, size=30000, homeland=False, allowed=STATUSES, state_mult=-0.5, mode=2):
        w = World(mode=mode)
        w.culture("C_AM", "european", "l_english")
        w.culture("C_VN", "southeast_asian", "l_vietnamese", homelands={"R_S1"} if homeland else {"R_VN"})
        w.country("OWNER", ["C_AM"], capital="S1", modifiers=country_modifiers(allowed=allowed))
        w.state("S1", "OWNER", modifiers={STATE_MULT: state_mult})
        w.pop("AM", "S1", "C_AM", size=100000)
        w.pop("VN", "S1", "C_VN", size=size, acceptance=acceptance)
        return w

    def run_pass(self, world, before=None):
        interp = Interp(script(), world)
        interp.lists.update(before or {})
        interp.run_effect("te_hc_yearly_country", ["OWNER"])
        return interp

    def test_every_conversion_marks_the_pops_culture_first(self):
        lines = code(EFFECTS).splitlines()
        calls = [i for i, line in enumerate(lines) if "change_pop_culture" in line]
        self.assertTrue(calls)
        for i in calls:
            target = re.search(r"target = scope:(\S+) ", lines[i]).group(1)
            mark = re.search(r"^\s*te_hc_mark_pop = \{ LIST = (\S+) \}$", lines[i - 1])
            with self.subTest(line=lines[i].strip()):
                self.assertIsNotNone(mark, "the line before a conversion is its te_hc_mark_pop")
                want = "te_hc_shown" if target == "te_hc_host" else "te_hc_shown_lang"
                self.assertEqual(mark.group(1), want)

    def test_no_variable_is_set_on_a_pop(self):
        self.assertNotRegex(code(EFFECTS), r"te_hc_into\b(?!_)|te_hc_frac")
        interp = self.run_pass(self.usa())
        self.assertTrue(all(interp.ent(e).kind == "state" for e, _ in interp.vars))

    def test_a_vietnamese_pop_in_an_american_state_is_recorded_under_the_host(self):
        interp = self.run_pass(self.usa())
        self.assertEqual([(who, saved) for who, _, saved, _ in interp.conversions], [("VN", "C_AM")])
        self.assertEqual(interp.lists[("S1", "te_hc_shown")], ["C_VN"])
        self.assertNotIn(("S1", "te_hc_shown_lang"), interp.lists)
        self.assertEqual(interp.vars[("S1", "te_hc_host_rec")], "C_AM")
        self.assertEqual(interp.vars[("S1", "te_hc_rec_share")], 1)

    def test_the_panels_figure_is_the_rate_times_the_people(self):
        world = self.usa()
        interp = self.run_pass(world)
        stack = ["VN"]
        interp.saved.update({"te_hc_state": "S1", "te_hc_owner": "OWNER"})
        self.assertAlmostEqual(interp.value("te_hc_gui_people", stack), 0.012 * 30000)
        self.assertEqual(interp.value("te_hc_gui_lang", stack), 0)
        self.assertEqual(interp.value("te_hc_gui_people", ["AM"]), 0)

    def test_a_pop_the_pass_does_not_take_leaves_no_list(self):
        for kwargs in (dict(homeland=True), dict(acceptance=10.0, allowed=STATUSES[1:])):
            with self.subTest(**kwargs):
                interp = self.run_pass(self.usa(**kwargs))
                self.assertEqual(interp.conversions, [])
                self.assertNotIn(("S1", "te_hc_shown"), interp.lists)

    def test_last_years_record_goes_from_a_state_the_pass_no_longer_walks(self):
        world = self.usa()
        world.state("S2", "OWNER")
        world.pop("AM2", "S2", "C_AM")
        interp = self.run_pass(world, before={("S2", "te_hc_shown"): ["C_VN"]})
        self.assertNotIn(("S2", "te_hc_shown"), interp.lists)


class BlockerReadoutTest(unittest.TestCase):
    """The pop panel's greyed icon names why the yearly pass moves none of a pop of another heritage group
    (te_hc_gui_blocker; Workshop, 2026-12-21: Asian pops under Unrestricted read as a dead end, with nothing on the
    panel to say why). Each reason in the pass's own order, and 0 wherever the panel shows the step or the engine's."""

    def world(self, acceptance=50.0, homeland=False, allowed=STATUSES, incorporated=True, slave=False, blocked=0,
              cross=0.0, mode=2, state_mods=None, speaks_host=False, assimilating=False, radicals=0.0):
        w = World(mode=mode)
        w.culture("C_FR", "european", "l_french")
        w.culture("C_KH", "southeast_asian", "l_french" if speaks_host else "l_khmer",
                  homelands={"R_S1"} if homeland else {"R_KH"})
        w.country("OWNER", ["C_FR"], capital="S1",
                  modifiers=country_modifiers(allowed=allowed, blocked=blocked, cross=cross))
        w.state("S1", "OWNER", incorporated=incorporated, modifiers=state_mods or {})
        w.pop("FR", "S1", "C_FR", size=100000)
        w.pop("KH", "S1", "C_KH", size=30000, acceptance=acceptance, slave=slave, assimilating=assimilating,
              radicals=radicals)
        return w

    def blocker(self, world, pop="KH", run=True):
        interp = Interp(script(), world)
        if run:
            interp.run_effect("te_hc_yearly_country", ["OWNER"])
        else:
            interp.vars[("S1", "te_hc_host_rec")] = "C_FR"
        interp.saved.update({"te_hc_state": "S1", "te_hc_owner": "OWNER"})
        return interp.value("te_hc_gui_blocker", [pop])

    def test_a_pop_the_pass_converts_reads_0(self):
        self.assertEqual(self.blocker(self.world()), 0)

    def test_a_pop_of_a_primary_cultures_group_reads_0(self):
        self.assertEqual(self.blocker(self.world(homeland=True), pop="FR"), 0)

    def test_a_pop_the_engine_is_moving_reads_0(self):
        self.assertEqual(self.blocker(self.world(homeland=True, assimilating=True)), 0)

    def test_each_reason(self):
        cases = {
            1: dict(incorporated=False),
            2: dict(homeland=True),
            3: dict(acceptance=10.0, allowed=STATUSES[1:]),
            4: dict(slave=True),
            5: dict(blocked=1),
            6: dict(mode=3),
            7: dict(radicals=1.0),
        }
        for want, kwargs in cases.items():
            with self.subTest(want=want, **kwargs):
                self.assertEqual(self.blocker(self.world(**kwargs)), want)

    def test_a_homeland_the_state_opens_is_no_reason(self):
        self.assertEqual(self.blocker(self.world(homeland=True, state_mods={HOMELAND_BOOL: 1.0})), 0)

    def test_the_first_reason_wins(self):
        self.assertEqual(self.blocker(self.world(homeland=True, acceptance=10.0, allowed=STATUSES[1:])), 2)

    def test_under_none_a_crossing_share_lifts_reason_6(self):
        self.assertEqual(self.blocker(self.world(mode=3, cross=1.0)), 0)

    def test_under_hybrid_reason_6_only_for_a_pop_that_speaks_the_hosts_language(self):
        # The pass itself runs under Hybrid Cultures in LocalCultureTest; here the state keeps last year's host.
        self.assertEqual(self.blocker(self.world(mode=1, speaks_host=True), run=False), 6)
        self.assertEqual(self.blocker(self.world(mode=1), run=False), 0)


if __name__ == "__main__":
    unittest.main()
