"""Private Actors: what ties each definition to a company, and what a movement actor's roots reach.

The chassis design's reach test (docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md § 7.7). A movement
actor (a political movement holding a Private Actors record) runs the firms' shared definitions with the movement as
THIS, and a read the engine supports for a company and not for a political movement returns 0 there with no log line
(the scope probe of 2026-12-01, § 5). So what proves a movement's path is this, not a clean log:

* **The classifier** (the inventory's, rewritten on ``paradox_file_parser`` and the committed engine summaries
  ``docs/engine/{effects,triggers,event_targets,iterator_targets}_summary.txt``, so it runs with no game). Every
  Private Actors definition is classed by the first of: *direct* (in a company's own scope, or one unknown, it uses
  an engine token the summaries support for a company and not for a political movement; or it names a company type, a
  building type or a per-type generated name, or reads the company-type index), *walker* (it walks or picks among
  companies, or a list of them), *transitive* (it calls a bound definition), *loc/GUI* (its text or a GUI read of it
  names a firm), *neutral*.
* **The reach** from the movement roots (``test_pa_actor_reach.py``'s ``MA_ROOTS``, one table each slice extends):
  each definition is walked in the scope its caller gives it, with its arguments put in for its ``$X$`` names, and
  enters only the movement's side of a kind gate (``te_pa_is_ma``). It reports, each with the chain from its root:
  ``direct`` (a company-only token, a type literal, a per-type name or the type index read where the actor, or a
  company reference that may hold it, is the scope), ``databound`` (a variable read on the actor that only
  definitions a movement actor cannot run write, those whose own movement reach finds a direct read or a walk, and
  nothing in the reach writes), ``walker`` (a walk over companies, or a list of them),
  ``timed`` (a ``set_variable``/``change_variable`` with ``days``, ``months`` or ``years`` on the actor: such a mark
  never expires on a movement, § 6).
* **The walk table** (``test_pa_actor_reach.py``'s ``WALKS``): every walk over companies in the system, keyed by its
  definition, its iterator and its place among that iterator's sites there, with the slice that gives it a movement
  sibling or the reason it has none (§ 7.3). A site not in the table, or a table row no site has, is a finding.
* **The firm side** (§ 7.7, 1): no definition calls a movement actor's own (``te_pa_ma_*``, ``te_pa_gen_ma_*``)
  outside the movement side of a kind gate, a political movement's scope, or a movement on-action.
* **The text** (§ 7.6, the chassis S3): what a player reads of a movement actor (``text_set``: the loc fields the
  movement reach walks, the ledger lines of the verbs it writes, and what the GUI types that draw a movement actor,
  ``test_pa_actor_reach.py``'s ``MA_GUI_ROOTS``, name, all the way down through splices, named keys, GetCustom and
  concept links) says no "firm" or "company" and reads no company (``text``); and no such GUI type reads a company
  (``gui_company``).
* **The container side** (Private Actors Phase 1, the container host: docs/superpowers/plans/2026-12-09-pa-container-
  host.md, Task 3). A container actor is a script container holding a record (``te_pa_kind`` 3, ``te_pa_is_ca``), and it
  runs the same shared definitions as THIS. A container has no ``owner`` link, only ``parent``, and a read the engine
  does not support for a container returns 0 there with no log line too. The reach from the container roots
  (``test_pa_actor_reach.py``'s ``CA_ROOTS``) enters the ``te_pa_is_ma = no`` side and the ``te_pa_is_ca = yes`` side of
  a kind gate and skips ``te_pa_is_ca = no`` (a container actor is not a movement actor, so a firm-only block it may
  reach needs ``te_pa_is_ca = no`` or a container branch before it). It reports ``direct`` (an engine token or link the
  summaries do not support for a container, read where the actor, a reference that may hold it, or another container
  is the scope; or the firms' type literals and index as above), ``walker``, ``timed`` (a timed mark never expires on a
  container either: scripting_best_practices.md § "Per-Entity State: Script Containers", rule 15), ``databound``
  (as above, with the container's own definitions, ``te_pa_ca_*``, in the movement's place), ``enters_ma`` (a movement
  actor's own definition entered, but those ``CA_SHARED_MA`` names) and ``firm_gate`` (a gate that names only the
  movement, ``te_pa_is_ma = no``, a NOT of yes or the else of yes, on the actor with no ``te_pa_is_ca`` beside or before
  it: the container passes it as a firm, whatever the block holds). Beside it: no firm's or movement's path calls a
  container actor's own definition outside a container's scope, the container side of a kind gate or a country-scope
  entry (``enters_ca``); every walk over a list of container actors is a container root; and the kind table, the text
  check and the comparison checks read the third kind.

    .venv/bin/python scripts/analysis/pa_actor_reach.py            # the reach test's findings, with chains
    .venv/bin/python scripts/analysis/pa_actor_reach.py --classes  # every definition's class, as CSV on stdout
    .venv/bin/python scripts/analysis/pa_actor_reach.py --classes --mod PATH   # another checkout's (read only)

Writes nothing.
"""
from __future__ import annotations

import argparse
import collections
import csv
import functools
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from paradox_file_parser import ParadoxFileParser  # noqa: E402

ACTOR = "company"
MOVEMENT = "political_movement"
CONTAINER = "container"
MA_PREFIXES = ("te_pa_ma_", "te_pa_gen_ma_")
CA_PREFIXES = ("te_pa_ca_",)
GATE = "te_pa_is_ma"
CA_GATE = "te_pa_is_ca"
# Each kind gate (a trigger on THIS) and the actor kind it is true for: 'f' a firm, 'm' a movement actor, 'c' a container
# actor. A side's reach evaluates each against its own kind (_gate_truth).
KIND_GATES = {GATE: "m", CA_GATE: "c"}
SIDE_KIND = {"firm": "f", "movement": "m", "container": "c"}

CONTROL = {
    "if", "else_if", "else", "limit", "AND", "OR", "NOT", "NOR", "NAND", "trigger_if", "trigger_else_if",
    "trigger_else", "while", "hidden_effect", "random", "random_list", "switch", "calc_true_if", "add", "subtract",
    "multiply", "divide", "min", "max", "value", "round", "floor", "ceiling", "modulo", "effect_tooltip",
    "show_as_tooltip", "custom_tooltip", "custom_description", "custom_label", "first_valid", "triggered_desc",
    "desc", "fixed_range", "integer_range", "trigger", "effect", "immediate", "option", "after", "is_shown",
    "is_valid", "possible", "text", "potential", "weight", "ai_chance", "modifier", "abs", "save_temporary_value_as",
    "random_valid", "always", "count", "percent", "order_by", "position", "is_shown_trigger",
}
# Keys that look like iterators and are not (the inventory walked these at an unknown scope; they keep theirs).
NOT_ITERATORS = {"random_list", "random_log_scopes", "any_false", "random_valid"}
LOC_FIELDS = {"text", "desc", "title", "tooltip", "custom_tooltip", "localization_key", "custom_label",
              "custom_description", "flavor"}
CREATES = {"create_container": "container", "create_character": "character",
           "create_political_movement": "political_movement", "create_building": "building",
           "create_country": "country", "create_diplomatic_play": "diplomatic_play"}
VAR_KEYS = {
    "set_variable", "change_variable", "remove_variable", "has_variable", "clamp_variable", "set_local_variable",
    "has_local_variable", "add_to_variable_list", "remove_list_variable", "clear_variable_list", "has_variable_list",
    "is_target_in_variable_list", "add_to_local_variable_list", "set_global_variable", "add_to_global_variable_list",
    "remove_global_variable", "has_global_variable", "change_global_variable", "is_target_in_global_variable_list",
    "remove_list_global_variable",
}
WRITES = ("set", "change", "add", "clamp")           # a write that gives the variable a value
TIMED = ("days", "months", "years")
COMPANY_ITERS = {"every_company", "any_company", "random_company", "ordered_company"}
TYPE_INDEX_VAR = re.compile(r"^te_pa_(g_type|c(\$N\$|\d+)_type|st_[a-z]+_type|sc_fv_inv_type)$")
FIRM_WORD = re.compile(r"\b(firm|firms|firm's|company|companies|company's|companies')\b", re.I)
COMPANY_DATA = re.compile(r"\b(Company|GetCompany|GetCompanyType|CompanyType)\b")
PER_TYPE_NAME = re.compile(r"^te_pa_[a-z_]+?_company_[a-z0-9_]+$")
NUM = re.compile(r"^-?\d+(\.\d+)?$")
ON_ACTION_SCOPES = {
    "te_pa_monthly_on_action": "country", "te_pa_state_monthly_on_action": "state", "te_pa_yearly_on_action": "none",
    "te_pa_election_end_on_action": "country", "te_pa_company_disbanded": "none",
    # the chassis S4: on_political_movement_disbanded's, ROOT the movement
    "te_pa_movement_disbanded": "political_movement",
}
# Called from outside the system, with the scope their caller gives.
EXTERNAL_ENTRIES = {"te_pa_clear_before_removal": "company", "te_pa_repair_after_civil_war": "country",
                    "te_pa_cn_nationalize": "state", "te_pa_on": "country"}
# A movement actor's own definitions a country calls (the chassis S4, § 7.4): the generated loop over the movement types,
# whose DO runs in the country's scope (the mirror's clear, a revolution's restore) and holds no actor, so no company
# can be THIS there; and the trigger whether the host can hold anything (te_pa_gen_ma_any_hosted, S4's review: the
# debug switch's compare, or always), which reads no actor, before ma_revolution's BROKEN line in the civil war's
# repair. The firm-side check (firm_side_findings) passes a call to one of these from a country's scope. Organizations
# C's identity slots (the organizations design § 14, te_pa_org_slot_effects.txt) add the country's own: the loop over
# the slots (te_pa_gen_ma_each_slot, whose DO runs in the country's scope or in a movement's walked from it), the
# trigger whether the host holds a slot type (te_pa_gen_ma_any_slot_hosted, a constant or the debug switch), the
# mirror's whole removal for a key (te_pa_gen_ma_mirror_drop, the country's variables), and the debug switch itself; and,
# by COUNTRY_MA_PATTERN, the per-key triggers that read only the country's variables: whether a key's type is still
# listed (te_pa_gen_ma_listed_<key>: a slot's te_pa_mai<n>_type) and whether it won the revolution
# (te_pa_gen_ma_won_<key>: var:te_cw_type, and a slot's type).
COUNTRY_MA_ENTRIES = {"te_pa_gen_ma_each_type", "te_pa_gen_ma_any_hosted", "te_pa_gen_ma_each_slot",
                      "te_pa_gen_ma_any_slot_hosted", "te_pa_gen_ma_mirror_drop", "te_pa_ma_debug_on"}
COUNTRY_MA_PATTERN = re.compile(r"^te_pa_gen_ma_(?:listed|won)_\w+$")
# A movement actor's own definitions a container actor runs with itself as THIS, each with why it may. The firm-side
# check (firm_side_findings) passes a call to one of these from a container's scope, and the container side's reach
# enters it without an enters_ma finding. Each must read and write nothing but THIS's own variables and its country's
# (scope:te_pa_home): test_pa_actor_reach.py holds each to that (reads_beyond_this_and_home), so a generator change that
# gives one a movement's link, a company read or a call fails there rather than passing here unseen.
CA_SHARED_MA = {
    "te_pa_gen_ma_stamps_shift":
        "the rule's resume (te_pa_ca_resume, the plan's rule parity): it moves each month stamp of "
        "private_actors_config.MA_MONTH_STAMPS that THIS holds by scope:te_pa_home.var:te_pa_ma_gap, the months the rule "
        "was off, so a container actor's stamps move by the same months as a movement actor's, through the one "
        "generated list of stamps rather than a copy of it; each line is has_variable on THIS and on the country and a "
        "change_variable on THIS, which a script container supports as a movement does.",
}
# A container actor's own definitions the country's steps call in the country's scope (te_pa_core_effects.txt's
# te_pa_monthly, te_pa_quarter, te_pa_rows_check, te_pa_rows_sweep, te_pa_teardown, te_pa_resume and
# te_pa_repair_after_civil_war), and the debug switch (a constant, as te_pa_ma_debug_on among COUNTRY_MA_ENTRIES): each
# holds no actor, and reaches its actors only through a walk over a list of them (CA_LISTS), whose bodies are container
# roots. The check that no firm's or movement's path enters a container actor's own definitions (enters_ca_findings)
# passes a call to one of these from a country's scope.
COUNTRY_CA_ENTRIES = {"te_pa_ca_monthly", "te_pa_ca_quarter", "te_pa_ca_rows_check", "te_pa_ca_rows_sweep",
                      "te_pa_ca_teardown", "te_pa_ca_resume", "te_pa_ca_cw_take", "te_pa_ca_debug_on"}
# The lists that hold container actors (te_pa_ca_effects.txt): the country's own (te_pa_cas), the prune's copy of it
# (te_pa_cas_keep), and the temporary lists a walk fills from it before it ends the actors on them (te_pa_ca_unhosted,
# te_pa_ca_war_own), so no list is edited while it is walked. A walk over one runs its body with a container actor as
# THIS: test_pa_actor_reach.py fails unless each such walk is a container root (container_list_walks). A row list
# (te_pa_ca_rows, te_pa_ca_rows_gone, te_pa_ca_rows_dead) holds rows, not actors.
CA_LISTS = ("te_pa_cas", "te_pa_cas_keep", "te_pa_ca_unhosted", "te_pa_ca_war_own")
# The helpers a definition removes a variable through: a removal there counts as the caller's (the staged rule).
DROP_HELPERS = {"te_pa_drop"}

# ---------------------------------------------------------------------------------------------------------------
# The engine: the committed summaries
# ---------------------------------------------------------------------------------------------------------------

def _scopes(text: str) -> set[str]:
    return {s.strip() for s in text.split(",") if s.strip()}


@dataclass
class Engine:
    effects: dict      # name -> supported scopes
    triggers: dict
    links: dict        # name -> (input scopes, output scopes)
    targets: dict      # iterator -> the scope its block runs in (iterator_targets_summary.txt)

    def command(self, name: str):
        if name in self.effects:
            return self.effects[name]
        return self.triggers.get(name)

    def iterator_target(self, name: str) -> str:
        return self.targets.get(name, "?")


def load_engine(root: Path = ROOT) -> Engine:
    def commands(path: Path) -> dict:
        out: dict[str, set] = {}
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if not line or line.startswith("#"):
                continue
            parts = line.split("|", 2)
            if len(parts) >= 2:
                out.setdefault(parts[1], set()).update(_scopes(parts[0]))
        return out

    effects = commands(root / "docs/engine/effects_summary.txt")
    triggers = commands(root / "docs/engine/triggers_summary.txt")
    links: dict[str, tuple] = {}
    for line in (root / "docs/engine/event_targets_summary.txt").read_text(encoding="utf-8-sig").splitlines():
        if not line or line.startswith("#"):
            continue
        parts = line.split("|", 3)
        if len(parts) >= 3:
            ins, outs = links.get(parts[1], (set(), set()))
            links[parts[1]] = (ins | _scopes(parts[0]), outs | _scopes(parts[2]))
    targets = {}
    for line in (root / "docs/engine/iterator_targets_summary.txt").read_text(encoding="utf-8-sig").splitlines():
        if not line or line.startswith("#"):
            continue
        name, _, outs = line.partition("|")
        targets[name] = "|".join(sorted(_scopes(outs))) or "?"
    return Engine(effects, triggers, links, targets)


# ---------------------------------------------------------------------------------------------------------------
# Definitions, parsed by paradox_file_parser
# ---------------------------------------------------------------------------------------------------------------

@dataclass(eq=False)
class Node:
    key: str | None          # None for a bare item
    op: str | None
    val: object              # str, or list[Node]

    @property
    def block(self):
        return self.val if isinstance(self.val, list) else None


def _nodes(raw) -> list:
    """The parser's raw block (a dict of key: (op, value), a list of such one-key dicts, or a list of bare items) as
    ordered nodes."""
    out = []
    if isinstance(raw, dict):
        for k, v in raw.items():
            op, val = v if isinstance(v, tuple) and len(v) == 2 else ("=", v)
            out.append(Node(k, op, _nodes(val) if isinstance(val, (dict, list)) else val))
    elif isinstance(raw, list):
        for x in raw:
            if isinstance(x, dict):
                out += _nodes(x)
            else:
                out.append(Node(None, None, _nodes(x) if isinstance(x, (dict, list)) else x))
    return out


_KEY_LINE = re.compile(r'^([^\s#={}"]+)\s*(?:[<>!?=]=?|=)')


def top_comments(text: str) -> list:
    """(key, comment) for each top-level item in order: the comment lines right above it, none across a blank line."""
    out, depth, pending = [], 0, []
    for raw in text.splitlines():
        line = ParadoxFileParser._strip_comment(raw)
        stripped = raw.strip()
        if depth == 0:
            if not stripped:
                pending = []
            elif stripped.startswith("#"):
                pending.append(stripped.lstrip("#").strip())
            else:
                m = _KEY_LINE.match(stripped)
                if m:
                    out.append((m.group(1), " ".join(pending)))
                pending = []
        line = re.sub(r'"[^"]*"', "", line)
        depth += line.count("{") - line.count("}")
    return out


_PARSER = ParadoxFileParser()


def parse_file(path: Path) -> list:
    """The file's top-level nodes, each with its comment (``node.comment``)."""
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    nodes = _nodes(_PARSER.parse_object(_PARSER.tokenize("{" + text + "}"))[0])
    comments = collections.defaultdict(collections.deque)
    for key, comment in top_comments(text):
        comments[key].append(comment)
    for n in nodes:
        n.comment = comments[n.key].popleft() if n.key in comments and comments[n.key] else ""
    return nodes


class Def:
    __slots__ = ("name", "kind", "path", "node", "generated", "pa", "declared", "scopes", "scope_src", "calls",
                 "cmds", "links", "iters", "type_literals", "type_index_reads", "var_writes", "var_reads",
                 "loc_keys", "events", "ledger_verbs", "company_refs_stored", "saves", "list_walks", "iter_sites",
                 "cls", "flags", "direct", "via", "loc_reasons", "rel")

    def __init__(self, name, kind, path, node, generated, pa, root):
        self.name, self.kind, self.path, self.node, self.generated, self.pa = name, kind, path, node, generated, pa
        self.rel = str(path.relative_to(root))
        self.declared: set = set()
        self.scopes: set = set()
        self.scope_src = ""
        self.cls = ""
        self.flags: set = set()
        self.direct: set = set()
        self.via = ""
        self.loc_reasons: set = set()
        self.reset()

    def reset(self):
        self.calls = collections.Counter()           # (callee, scope at the call) -> n
        self.cmds = collections.Counter()            # (engine token, scope) -> n
        self.links = collections.Counter()
        self.iters = collections.Counter()           # (iterator, inner type) -> n
        self.type_literals: set = set()
        self.type_index_reads: set = set()
        self.var_writes = collections.Counter()      # (variable, scope) -> n
        self.var_reads = collections.Counter()
        self.loc_keys: set = set()
        self.events: set = set()
        self.ledger_verbs: set = set()
        self.company_refs_stored: set = set()
        self.saves: set = set()
        self.list_walks: set = set()
        self.iter_sites: list = []                   # (iterator, list name or "")


def scope_from_comment(text: str) -> set:
    found = set()
    pats = [
        (r"\b(Company scope|company scope|firm's scope|Scope: a company|Scope: the firm|in the firm's scope)", "company"),
        (r"\b(Country scope|country scope|Scope: a country|Scope: the country|Scope: its country)", "country"),
        (r"\b(State scope|state scope|Scope: a state|Scope: the state)", "state"),
        (r"\b(Container scope|container scope|Scope: a container|Scope: a row|Scope: a ledger entry"
         r"|Container actor scope|container actor scope)", "container"),
        (r"\b(Interest group scope|Scope: an interest group)", "interest_group"),
        (r"\b(Party scope|Scope: a party)", "party"),
        (r"\b(Building scope|Scope: a building)", "building"),
        (r"\b(Character scope|Scope: a character)", "character"),
        (r"\b(Political movement scope|Scope: a political movement)", "political_movement"),
        (r"\b(Any scope|Scope: any|No scope)", "none"),
    ]
    first = text[:400]
    for rx, sc in pats:
        if re.search(rx, first):
            found.add(sc)
    return found


def _flat(node: Node) -> str:
    out = []

    def rec(n):
        if n.key:
            out.append(n.key)
        if isinstance(n.val, list):
            for c in n.val:
                rec(c)
        elif n.val is not None:
            out.append(str(n.val))
    rec(node)
    return " ".join(out)


def collect_defs(root: Path) -> dict:
    defs: dict[str, Def] = {}
    for folder, kind in (("scripted_effects", "effect"), ("scripted_triggers", "trigger"), ("script_values", "value")):
        for p in sorted((root / "common" / folder).glob("*.txt")):
            for node in parse_file(p):
                if node.key is None or node.key.startswith(("INJECT:", "REPLACE:")):
                    continue
                name = node.key
                is_pa = p.name.startswith("te_pa_")
                if p.name.startswith("te_ai_probe"):
                    is_pa = "te_pa_" in _flat(node) or "_pa_" in name
                d = Def(name, kind, p, node, "_gen_" in p.name, is_pa, root)
                if name in defs:
                    if defs[name].kind == kind:
                        continue   # the engine keeps the first; a duplicate adds nothing
                    defs[name + "#" + kind] = d
                else:
                    defs[name] = d
    for p in sorted((root / "common" / "customizable_localization").glob("te_pa_*.txt")):
        for node in parse_file(p):
            if node.key:
                defs[node.key] = Def(node.key, "custom_loc", p, node, "_gen_" in p.name, True, root)
    for p in sorted((root / "common" / "scripted_guis").glob("te_pa_*.txt")):
        for node in parse_file(p):
            if node.key:
                defs["sgui:" + node.key] = Def(node.key, "sgui", p, node, False, True, root)
    for p in sorted((root / "events").glob("te_pa_*.txt")):
        for node in parse_file(p):
            if node.key and node.key != "namespace":
                defs["event:" + node.key] = Def(node.key, "event", p, node, False, True, root)
    for p in sorted((root / "common" / "on_actions").glob("te_pa_*.txt")):
        for node in parse_file(p):
            if node.key:
                defs["on_action:" + node.key] = Def(node.key, "on_action", p, node, False, True, root)
    return defs


# ---------------------------------------------------------------------------------------------------------------
# The classifier's walk (the inventory's, scopes from comments and callers)
# ---------------------------------------------------------------------------------------------------------------

class World:
    def __init__(self, defs: dict, engine: Engine, loc: dict | None):
        self.defs, self.engine, self.loc = defs, engine, loc or {}
        self.by_name: dict[str, list] = collections.defaultdict(list)
        for d in defs.values():
            if d.kind in ("effect", "trigger", "value"):
                self.by_name[d.name].append(d)
        self.saved: dict[str, set] = collections.defaultdict(set)
        self.var_types: dict[str, set] = collections.defaultdict(set)
        self.list_types: dict[str, set] = collections.defaultdict(set)
        self._pattern_cache: dict[str, list] = {}
        self._planted_on: World | None = None    # the world this one is a copy of, with definitions planted (planted)
        self._creating = None
        self.call_args: dict[str, list] = collections.defaultdict(list)
        self.arg_callers: dict[str, set] = collections.defaultdict(set)
        self._seen_args: set = set()

    # names ---------------------------------------------------------------
    def _arg_values(self, defname: str, param: str, depth: int = 0) -> set:
        vals = set()
        for args in self.call_args.get(defname, []):
            v = args.get(param)
            if v is None:
                continue
            m = re.fullmatch(r"\$([A-Za-z_]+)\$", v)
            if m and depth < 3:
                for caller in self.arg_callers.get(defname, set()):
                    vals |= self._arg_values(caller, m.group(1), depth + 1)
            elif "$" not in v:
                vals.add(v)
        return vals

    def callees(self, word: str, d=None) -> list:
        if word in self.by_name:
            return [word]
        if "$" in word:
            if d is not None:
                options = [word]
                for prm in re.findall(r"\$([A-Za-z_]+)\$", word):
                    vals = self._arg_values(d.name, prm)
                    if not vals:
                        options = []
                        break
                    options = [o.replace("$" + prm + "$", v) for o in options for v in vals]
                hits = [o for o in options if o in self.by_name]
                if hits:
                    return hits
            return self.pattern(word)
        return []

    def pattern(self, word: str) -> list:
        if word not in self._pattern_cache:
            rx = re.compile("^" + re.sub(r"\\\$[A-Za-z_]+\\\$", "[A-Za-z0-9_]+", re.escape(word)) + "$")
            prefix = word.split("$", 1)[0]
            ok = word.count("$") >= 2 and len(prefix) >= 6
            base = self._planted_on
            names, known = (self.by_name, []) if base is None else (
                [n for n in self.by_name if n not in base.by_name], base.pattern(word))
            self._pattern_cache[word] = [*known, *(n for n in names if n.startswith(prefix) and rx.match(n))] if ok else []
        return self._pattern_cache[word]

    @staticmethod
    def single(outs) -> str:
        outs = {o for o in outs if o}
        return next(iter(outs)) if len(outs) == 1 else "?"

    def saved_type(self, name: str) -> str:
        s = self.saved.get(name, set()) - {"?"}
        if not s:
            return "?"
        return next(iter(s)) if len(s) == 1 else "|".join(sorted(s))

    def var_type(self, name: str) -> str:
        s = self.var_types.get(name, set()) - {"?", "value", "none"}
        if not s:
            return "?"
        return next(iter(s)) if len(s) == 1 else "|".join(sorted(s))

    def list_type(self, name: str) -> str:
        s = self.list_types.get(name, set()) - {"?", "value", "none"}
        if not s:
            return "?"
        return next(iter(s)) if len(s) == 1 else "|".join(sorted(s))

    def link_out(self, name: str) -> str:
        return self.single(self.engine.links[name][1])

    # chain resolution ------------------------------------------------------
    def resolve(self, chain: str, scope: str, stack: list, d: Def, as_value: bool) -> str:
        cur = scope
        segs = chain.split(".")
        for i, seg in enumerate(segs):
            low = seg.lower()
            if seg.startswith("scope:"):
                cur = self.saved_type(seg[6:])
            elif seg.startswith(("var:", "local_var:", "global_var:")):
                vname = seg.split(":", 1)[1]
                if not seg.startswith("global_var:"):
                    d.var_reads[(vname, cur)] += 1
                if TYPE_INDEX_VAR.match(vname):
                    d.type_index_reads.add(vname)
                cur = self.var_type(vname)
            elif low == "root":
                cur = "?root"
            elif low == "this":
                pass
            elif low == "prev":
                cur = stack[-2] if len(stack) >= 2 else "?"
            elif ":" in seg:
                pre = seg.split(":", 1)[0]
                if pre in ("company_type", "bt", "building_type", "b"):
                    d.type_literals.add(seg)
                cur = self.link_out(pre) if pre in self.engine.links else "?"
                if pre == "c":
                    cur = "country"
            elif seg in self.engine.links:
                if seg == "type":
                    cur = {"company": "company_type", "political_movement": "political_movement_type"}.get(cur, "?")
                    d.links[(seg, scope if i == 0 else cur)] += 1
                    continue
                d.links[(seg, cur)] += 1
                cur = self.link_out(seg)
            elif self.callees(seg, d):
                for c in self.callees(seg, d):
                    d.calls[(c, cur)] += 1
                cur = "value"
            elif seg in self.engine.triggers:
                d.cmds[(seg, cur)] += 1
                cur = "value"
            else:
                if seg.startswith("building_") and (as_value or i == len(segs) - 1):
                    d.type_literals.add(seg)
                cur = "?"
        return cur

    def expr(self, word, scope: str, stack, d: Def):
        if not isinstance(word, str) or not word or word.startswith('"') or NUM.match(word) or word in ("yes", "no"):
            return None
        if word.startswith("$") and word.endswith("$") and word.count("$") == 2:
            return None
        if word.startswith("te_pa.") or re.match(r"^[a-z_]+\.\d+$", word):
            d.events.add(word)
            return None
        if "." in word or ":" in word or word in self.engine.links or word.lower() in ("this", "root", "prev"):
            return self.resolve(word, scope, stack, d, as_value=True)
        cs = self.callees(word, d)
        if cs:
            for c in cs:
                d.calls[(c, scope)] += 1
            return "value"
        if word in self.engine.triggers:
            d.cmds[(word, scope)] += 1
            return "value"
        if word.startswith("building_"):
            d.type_literals.add(word)
        if PER_TYPE_NAME.match(word):
            d.type_literals.add("per-type name")
            return None
        if word in self.loc:
            d.loc_keys.add(word)
        return None

    def walk(self, nodes, scope: str, stack: list, d: Def):
        for n in nodes:
            k, v = n.key, n.val
            if k is None:
                if isinstance(v, list):
                    self.walk(v, scope, stack, d)
                else:
                    self.expr(v, scope, stack, d)
                continue
            if k.startswith('"'):
                continue
            if k in LOC_FIELDS and isinstance(v, str):
                key = v.strip('"')
                if key in self.loc:
                    d.loc_keys.add(key)
            if k in ("save_scope_as", "save_temporary_scope_as") and isinstance(v, str):
                sc = self._creating or scope
                d.saves.add((v, sc))
                self.saved[v].update(sc.split("|"))
                continue
            if k in CREATES and isinstance(v, list):
                d.cmds[(k, scope)] += 1
                prev_c, self._creating = self._creating, CREATES[k]
                self.walk(v, scope, stack, d)
                self._creating = prev_c
                continue
            if k in ("save_scope_value_as", "save_temporary_scope_value_as"):
                if isinstance(v, list):
                    for c in v:
                        if c.key == "name" and isinstance(c.val, str):
                            self.saved[c.val].add("value")
                        elif c.key == "value" and isinstance(c.val, str):
                            self.expr(c.val, scope, stack, d)
                continue
            if k in ("trigger_event", "id") and isinstance(v, str):
                d.events.add(v)
                continue
            if k in VAR_KEYS:
                self._var(k, v, scope, stack, d)
                continue
            m = re.match(r"^(every|any|random|ordered)_(.+)$", k)
            if m and k not in NOT_ITERATORS and self.engine.command(k) is not None:
                d.cmds[(k, scope)] += 1
                inner, lname = self.engine.iterator_target(k), ""
                if m.group(2) in ("in_list", "in_global_list", "in_local_list"):
                    lname = next((c.val for c in (v if isinstance(v, list) else [])
                                  if c.key in ("variable", "list") and isinstance(c.val, str)), None)
                    inner = self.list_type(lname) if lname else "?"
                    if lname and ACTOR in inner.split("|"):
                        d.list_walks.add(lname)
                d.iters[(k, inner)] += 1
                if k in COMPANY_ITERS or (m.group(2).startswith("in_") and ACTOR in inner.split("|")):
                    d.iter_sites.append((k, lname or ""))
                if isinstance(v, list):
                    self.walk(v, inner, stack + [inner], d)
                continue
            if k in CONTROL or NUM.match(k) or k.startswith("$"):
                if isinstance(v, list):
                    self.walk(v, scope, stack, d)
                else:
                    self.expr(v, scope, stack, d)
                continue
            cs = self.callees(k, d)
            if cs:
                for c in cs:
                    d.calls[(c, scope)] += 1
                    if c in ("te_pa_ledger_add", "te_pa_ledger_add_replacing") and isinstance(v, list):
                        for a in v:
                            if a.key == "VERB" and isinstance(a.val, str):
                                d.ledger_verbs.add(a.val)
                if isinstance(v, list):
                    args = {a.key: a.val for a in v if a.key and isinstance(a.val, str)}
                    for c in cs:
                        sig = (c, d.name, tuple(sorted(args.items())))
                        if sig not in self._seen_args:
                            self._seen_args.add(sig)
                            self.call_args[c].append(args)
                            self.arg_callers[c].add(d.name)
                    for a in v:   # a definition passed by name runs wherever the callee applies it
                        if isinstance(a.val, str):
                            self.expr(a.val, "?arg", stack, d)
                elif isinstance(v, str) and n.op != "=":
                    self.expr(v, scope, stack, d)
                continue
            if (("." in k or ":" in k or k in self.engine.links or k.lower() in ("root", "this", "prev"))
                    and self.engine.command(k) is None):
                out = self.resolve(k, scope, stack, d, as_value=not isinstance(v, list))
                if isinstance(v, list):
                    self.walk(v, out, stack + [out], d)
                else:
                    self.expr(v, scope, stack, d)
                continue
            if self.engine.command(k) is not None:
                d.cmds[(k, scope)] += 1
                if k == "is_company_type" and isinstance(v, str):
                    d.type_literals.add(v)
                if isinstance(v, list):
                    self.walk(v, scope, stack, d)
                else:
                    self.expr(v, scope, stack, d)
                continue
            if isinstance(v, list):
                self.walk(v, scope, stack, d)
            else:
                self.expr(v, scope, stack, d)

    def _var(self, k, v, scope, stack, d):
        d.cmds[(k, scope)] += 1
        glob = "global" in k
        target = d.var_writes if k.startswith(WRITES + ("remove", "clear")) else d.var_reads
        if isinstance(v, str):
            if not glob:
                target[(v, scope)] += 1
            if TYPE_INDEX_VAR.match(v):
                d.type_index_reads.add(v)
            return
        name = next((c.val for c in v if c.key == "name" and isinstance(c.val, str)), None)
        for c in v:
            if c.key in ("value", "target") and isinstance(c.val, str):
                t = self.expr(c.val, scope, stack, d)
                if name and t and t not in ("value", "?", "none") and not t.startswith("?"):
                    (self.list_types if "list" in k else self.var_types)[name].update(t.split("|"))
                    if ACTOR in t.split("|"):
                        d.company_refs_stored.add(("list:" if "list" in k else "var:") + name)
            elif c.key in ("add", "subtract", "multiply", "divide", "min", "max", "days", "months", "years"):
                if isinstance(c.val, str):
                    self.expr(c.val, scope, stack, d)
                else:
                    self.walk(c.val, scope, stack, d)
            elif isinstance(c.val, list):
                self.walk(c.val, scope, stack, d)
        if name and not glob:
            target[(name, scope)] += 1
            if TYPE_INDEX_VAR.match(name):
                d.type_index_reads.add(name)

    def walk_def(self, d: Def):
        d.reset()
        if d.kind == "value" and isinstance(d.node.val, str):
            self.expr(d.node.val, "none", ["none"], d)
            return
        body = d.node.val if isinstance(d.node.val, list) else []
        sites = None
        for s in sorted(d.scopes or {"?"}):
            self.walk(body, s, [s], d)
            if sites is None:
                sites = list(d.iter_sites)      # a body walked in two scopes has its walks once
        d.iter_sites = sites or []


def _event_scope(d: Def) -> set:
    for c in d.node.block or []:
        if c.key == "type" and isinstance(c.val, str):
            return {{"country_event": "country", "state_event": "state", "character_event": "character"}.get(c.val, "?")}
    return {"country"}


def _key_scope(d: Def, key: str) -> set:
    for c in d.node.block or []:
        if c.key == key and isinstance(c.val, str):
            return {c.val}
    return {"?"}


def on_action_scope(name: str) -> str:
    if name.startswith("on_political_movement"):
        return MOVEMENT
    return ON_ACTION_SCOPES.get(name, "?")


def build_world(defs: dict, engine: Engine, loc: dict | None) -> World:
    w = World(defs, engine, loc)
    for d in defs.values():
        if d.kind in ("effect", "trigger", "value"):
            d.declared = scope_from_comment(d.node.comment)
            if d.declared:
                d.scopes, d.scope_src = set(d.declared), "comment"
        elif d.kind == "event":
            d.scopes, d.scope_src = _event_scope(d), "event type"
        elif d.kind == "sgui":
            d.scopes, d.scope_src = _key_scope(d, "scope"), "sgui scope"
        elif d.kind == "custom_loc":
            d.scopes, d.scope_src = _key_scope(d, "type"), "custom loc type"
        elif d.kind == "on_action":
            d.scopes, d.scope_src = {on_action_scope(d.name)}, "on_action"
    for n, s in EXTERNAL_ENTRIES.items():
        for d in w.by_name.get(n, []):
            if not d.scopes:
                d.scopes, d.scope_src = {s}, "outside caller"
    reach = {id(d): d for d in defs.values() if d.pa}
    for it in range(5):
        changed = False
        for d in list(reach.values()):
            w.walk_def(d)
        for d in list(reach.values()):
            for (callee, sc), _ in d.calls.items():
                for cd in w.by_name.get(callee, []):
                    if id(cd) not in reach:
                        reach[id(cd)] = cd
                        changed = True
                    if cd.declared:
                        continue
                    if sc and sc not in cd.scopes and not sc.startswith("?") and sc != "value" and "|" not in sc:
                        if len(cd.scopes) < 4:
                            cd.scopes.add(sc)
                            cd.scope_src = cd.scope_src or "callers"
                            changed = True
        if not changed and it > 1:
            break
    # a scope a caller propagated that the body's own engine tokens refuse is dropped, if another scope fits
    for d in list(reach.values()):
        if d.declared or len(d.scopes) < 2 or d.kind not in ("effect", "trigger", "value"):
            continue
        fit = {}
        for sc in d.scopes:
            probe = Def(d.name, d.kind, d.path, d.node, d.generated, d.pa, Path(d.path).parents[len(Path(d.rel).parts) - 1])
            probe.scopes = {sc}
            w.walk_def(probe)
            bad = 0
            for (t, s2), _ in probe.cmds.items():
                info = engine.command(t)
                if s2 == sc and info and "none" not in info and sc not in info:
                    bad += 1
            fit[sc] = bad
        good = {sc for sc, b in fit.items() if b == 0}
        if good and good != d.scopes:
            d.scopes = good
            d.scope_src += " (pruned by usage)"
            w.walk_def(d)
    # usage inference for anything still unscoped
    for d in defs.values():
        if d.pa and d.kind in ("effect", "trigger", "value") and (not d.scopes or d.scopes == {"?"}):
            inter = None
            for (t, s2), _ in d.cmds.items():
                info = engine.command(t)
                if s2 != "?" or not info or "none" in info:
                    continue
                inter = set(info) if inter is None else inter & info
            if inter and len(inter) == 1:
                d.scopes, d.scope_src = set(inter), "usage (engine tokens)"
                w.walk_def(d)
    w.reach = reach
    return w


# ---------------------------------------------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------------------------------------------

def company_only(engine: Engine, tok: str) -> bool:
    info = engine.command(tok)
    return bool(info) and ACTOR in info and MOVEMENT not in info and "none" not in info


def link_company_only(engine: Engine, tok: str) -> bool:
    lk = engine.links.get(tok)
    return bool(lk) and ACTOR in lk[0] and MOVEMENT not in lk[0]


def container_unsupported(engine: Engine, tok: str) -> bool:
    """An engine trigger or effect the summaries give scopes for, none of them a script container's and none "none" (any
    scope): owner's prosperity, a movement's support, a country's GDP. On a container it reads 0 with no log line."""
    info = engine.command(tok)
    return bool(info) and "none" not in info and CONTAINER not in info


def link_container_unsupported(engine: Engine, tok: str) -> bool:
    """A link the summaries give input scopes for, none a script container's (owner, executive, capital): a global link
    (no input scope, container:<name>) passes."""
    lk = engine.links.get(tok)
    return bool(lk) and bool(lk[0]) and "none" not in lk[0] and CONTAINER not in lk[0]


def _plain(txt: str) -> str:
    """Loc text without its [..] data expressions and $..$ references (what a player reads as words)."""
    return re.sub(r"\$[^$]*\$", " ", re.sub(r"\[[^\]]*\]", " ", txt))


def gui_company_refs(root: Path, names: set) -> set:
    hits = set()
    rx = re.compile(r"'(te_pa_[A-Za-z0-9_]+)'")
    # the Private Actors GUI library, every hand-written gui/te_pa_*.gui (te_pa_widgets.gui lists them), the state
    # card's types and the popups
    library = sorted(p.relative_to(root).as_posix() for p in root.glob("gui/te_pa_*.gui")
                     if not p.name.endswith("_generated.gui"))
    for rel in (*library, "gui/te_state_panel_widgets.gui", "gui/te_popups.gui"):
        p = root / rel
        if not p.exists():
            continue
        for line in p.open(encoding="utf-8-sig", errors="replace"):
            if "Company" not in line:
                continue
            for m in rx.finditer(line):
                pre = line[:m.start()][-60:]
                if (re.search(r"Company[A-Za-z.()]*MakeScope\.(ScriptValue|Var|GetCustom|ScriptTrigger)?\(?\s*$", pre)
                        or re.search(r"Company\.MakeScope\.[A-Za-z]+\(\s*$", pre)) and m.group(1) in names:
                    hits.add(m.group(1))
    return hits


def classify(w: World, root: Path, with_loc: bool = True):
    engine, defs = w.engine, w.defs
    for d in w.reach.values():
        direct = set()
        for (t, s), _ in d.cmds.items():
            if (s == ACTOR or s == "?") and company_only(engine, t):
                direct.add(f"engine:{t}")
        for (t, s), _ in d.links.items():
            if (s == ACTOR or s == "?") and link_company_only(engine, t):
                direct.add(f"link:{t}")
        if d.type_literals:
            direct.add("type literal")
        if d.type_index_reads:
            direct.add("type index (" + ",".join(sorted(d.type_index_reads)) + ")")
        d.direct = direct
        if any(it in COMPANY_ITERS for (it, _) in d.iters) or d.list_walks:
            d.flags.add("walker")
        if direct:
            d.flags.add("direct")
    bound = {d.name for d in defs.values() if d.flags & {"direct", "walker"} and d.kind in ("effect", "trigger", "value")}
    via = {n: n for n in bound}
    graph: dict[str, set] = {}
    for d in defs.values():
        if d.kind in ("effect", "trigger", "value"):
            graph.setdefault(d.name, set()).update(c for (c, _) in d.calls)
    changed = True
    while changed:
        changed = False
        for name, cs in graph.items():
            if name in via:
                continue
            for c in sorted(cs):
                if c in via and c != name:
                    via[name] = c
                    changed = True
                    break
    for d in defs.values():
        if not d.pa:
            continue
        hit = [c for c in sorted({c for (c, _) in d.calls}) if c in via and c != d.name]
        if hit and not ({"direct", "walker"} & d.flags):
            d.flags.add("transitive")
            chain, seen = [hit[0]], {d.name}
            while chain[-1] in via and via[chain[-1]] != chain[-1] and chain[-1] not in seen and len(chain) < 8:
                seen.add(chain[-1])
                chain.append(via[chain[-1]])
            d.via = " > ".join(chain)
        elif hit:
            d.via = "also calls " + hit[0]
    if with_loc:
        loc = w.loc
        gui_refs = gui_company_refs(root, {d.name for d in defs.values() if d.pa})
        for d in defs.values():
            if not d.pa:
                continue
            reasons = set()
            keys = set(d.loc_keys)
            if d.kind == "custom_loc":
                keys |= {c.val for c in _walk_nodes(d.node) if c.key == "localization_key" and isinstance(c.val, str)}
            for key in keys:
                txt = loc.get(key, "")
                if COMPANY_DATA.search(txt):
                    reasons.add(f"loc {key}: Company data")
                elif FIRM_WORD.search(_plain(txt)):
                    reasons.add(f"loc {key}: says firm/company")
            for v in d.ledger_verbs:
                reasons.add(f"ledger verb {v} (actor shown as a Company)")
            if d.name in gui_refs:
                reasons.add("GUI reads it in a Company context")
            d.loc_reasons = reasons
            if reasons:
                d.flags.add("loc")
    for d in defs.values():
        if not d.pa:
            continue
        d.cls = ("direct" if "direct" in d.flags else "walker" if "walker" in d.flags
                 else "transitive" if "transitive" in d.flags else "loc" if "loc" in d.flags else "neutral")


def _walk_nodes(node: Node):
    yield node
    if isinstance(node.val, list):
        for c in node.val:
            yield from _walk_nodes(c)


def load_loc(root: Path) -> dict:
    loc: dict[str, str] = {}
    rx = re.compile(r'^\s*([A-Za-z0-9_.\-]+):\d*\s*"(.*)"\s*(#.*)?$')
    for p in sorted((root / "localization" / "english").rglob("*.yml")):
        for line in p.open(encoding="utf-8-sig", errors="replace"):
            m = rx.match(line)
            if m:
                loc[m.group(1)] = m.group(2)
    return loc


@dataclass
class Model:
    root: Path
    engine: Engine
    defs: dict
    world: World
    # the reaches run over it (walked), which go when it does; a copy with planted definitions starts with none
    reaches: dict = field(default_factory=dict, init=False, repr=False, compare=False)

    @property
    def pa_defs(self):
        return [d for d in self.defs.values() if d.pa]

    def get(self, name: str):
        got = self.world.by_name.get(name)
        return got[0] if got else None


def build(root: Path = ROOT, with_loc: bool = False) -> Model:
    engine = load_engine(ROOT)
    defs = collect_defs(root)
    w = build_world(defs, engine, load_loc(root) if with_loc else None)
    classify(w, root, with_loc=with_loc)
    return Model(root, engine, defs, w)


@functools.lru_cache(maxsize=2)
def model(root: str = str(ROOT), with_loc: bool = False) -> Model:
    """The built model, once a process (the test's cache)."""
    return build(Path(root), with_loc)


_PLANT_KINDS = {"scripted_effects": "effect", "scripted_triggers": "trigger", "script_values": "value"}


def planted(m: Model, texts: dict) -> Model:
    """A copy of the model with the definitions of texts ({path relative to the root: text}, each under
    common/scripted_effects, scripted_triggers or script_values) beside its own, or in place of one of the same name,
    for a test to plant a definition and run a reach over it. Each planted definition's scope is its comment's
    (scope_from_comment), unclassified otherwise; the shared model, its world and its reaches are untouched."""
    import copy
    import dataclasses
    world = copy.copy(m.world)
    world.by_name = collections.defaultdict(list, m.world.by_name)
    world._pattern_cache, world._planted_on = {}, m.world
    defs = dict(m.defs)
    for rel, text in texts.items():
        kind = next(k for folder, k in _PLANT_KINDS.items() if f"/{folder}/" in f"/{rel}")
        path = m.root / rel
        comments = collections.defaultdict(collections.deque)
        for key, comment in top_comments(text):
            comments[key].append(comment)
        for node in _nodes(_PARSER.parse_object(_PARSER.tokenize("{" + text + "}"))[0]):
            if not node.key:
                continue
            node.comment = comments[node.key].popleft() if comments[node.key] else ""
            d = Def(node.key, kind, path, node, "_gen_" in path.name, True, m.root)
            d.declared = scope_from_comment(node.comment)
            d.scopes, d.scope_src = set(d.declared), "comment" if d.declared else ""
            defs[node.key] = d
            world.by_name[node.key] = [d]
    return dataclasses.replace(m, defs=defs, world=world)


# ---------------------------------------------------------------------------------------------------------------
# The walk table: every walk over companies, keyed by definition, iterator and its place among that iterator's sites
# ---------------------------------------------------------------------------------------------------------------

def walk_sites(m: Model) -> dict:
    """{definition: {iterator: count}} for every Private Actors definition with a walk over companies; a walk over a
    list of companies is keyed ``every_in_list:<list>``."""
    out: dict[str, collections.Counter] = {}
    for d in m.pa_defs:
        for it, lname in d.iter_sites:
            out.setdefault(d.name, collections.Counter())[f"{it}:{lname}" if lname else it] += 1
    return out


def check_walk_table(m: Model, table: dict) -> list:
    """Findings for a walk the table does not class, and a table row no walk has. A row is {iterator: [class, ...]}
    (one class a site, in order), or {iterator: (class, "*")} for a generated definition whose count follows its
    lists."""
    found = []
    sites = walk_sites(m)
    for name, iters in sites.items():
        row = table.get(name, {})
        for it, n in iters.items():
            want = row.get(it)
            if want is None:
                found.append(Finding("walk_table", it, name, (name,), f"{n} walk(s) not in the walk table"))
            elif isinstance(want, tuple) and want[1] == "*":
                continue
            elif len(want) != n:
                found.append(Finding("walk_table", it, name, (name,),
                                     f"{n} walk(s) here, the table classes {len(want)}"))
    for name, row in table.items():
        for it in row:
            if it not in sites.get(name, {}):
                found.append(Finding("walk_table", it, name, (name,), "the table classes a walk no definition has"))
    return found


# ---------------------------------------------------------------------------------------------------------------
# The reach from a movement actor's roots, and the firm side's calls into movement code
# ---------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Finding:
    kind: str                 # direct | databound | walker | timed | walk_table | firm_enters_ma
    what: str                 # the token, variable, iterator or call
    where: str                # the definition it is in
    chain: tuple = ()         # the root, ..., where
    note: str = ""

    @property
    def key(self):
        return (self.kind, self.where, self.what)

    def __str__(self):
        return f"{self.kind}: {self.what} in {self.where} ({' > '.join(self.chain)}){': ' + self.note if self.note else ''}"


# A scope in the reach: "MA" is the movement actor itself (THIS at the root); "company" a company reference that may
# hold it on a movement's path (a saved scope or variable the firm code fills with a firm); "walk" a company inside a
# walk over companies (the walker finding covers it); "?" unknown; otherwise the engine's type.
ACTOR_LIKE = ("MA", "company", "?")
# The container side's: "CA" the container actor itself (THIS at the root); "CAref" a reference the shared code fills
# with an actor of any kind (a firm, a movement or a container), which may hold it; "container" a reference only
# containers are stored in (a container actor, a row or a ledger entry). An engine read a container does not support is
# a finding on any of them and on "?" (on a row it is as silent as on the actor); a timed mark on any but "?"; a
# variable read counts as the actor's (the data-bound rule) on "CA", "CAref" and "?", not on a row's or a ledger
# entry's fields.
CA_LIKE = ("CA", "CAref", "?", CONTAINER)
CA_READ_LIKE = ("CA", "CAref", "?")
CA_MARKED = ("CA", "CAref", CONTAINER)
# Saved scopes a movement actor's path fills only from a walk over its country's companies, never with an actor: the
# firm an organization's verb presses (organizations A2a, te_pa_orgv_pick's ordered_company). In the reach they are a
# company inside that walk ("walk"), which the walker finding on the pick covers, not a reference that may hold the
# actor.
WALK_SAVED = {"te_pa_orgv_target"}


def _gate_truth(node: Node, side: str):
    """True or False when the node is a kind gate on THIS (`te_pa_is_ma` or `te_pa_is_ca` = yes|no, or a NOT of one)
    read for the side's actor: a firm is neither kind, a movement actor te_pa_is_ma's, a container actor te_pa_is_ca's.
    None for anything else."""
    if node.key in KIND_GATES and node.val in ("yes", "no"):
        is_kind = KIND_GATES[node.key] == SIDE_KIND[side]
        return is_kind if node.val == "yes" else not is_kind
    if node.key == "NOT" and isinstance(node.val, list) and len(node.val) == 1:
        t = _gate_truth(node.val[0], side)
        return None if t is None else not t
    return None


def _names_gate(node: Node, gate: str) -> bool:
    """The node is `gate = yes|no`, or a NOT of one."""
    if node.key == gate and node.val in ("yes", "no"):
        return True
    return (node.key == "NOT" and isinstance(node.val, list) and len(node.val) == 1
            and _names_gate(node.val[0], gate))


def _limit_nodes(block) -> list:
    """An if's limit's conditions ([] where it has none)."""
    limit = next((c for c in block if c.key == "limit"), None) if isinstance(block, list) else None
    return limit.val if limit is not None and isinstance(limit.val, list) else []


def _limit_gate(block, side: str = "movement") -> tuple:
    """(the limit is false for the side's actor: one of its conditions is a kind gate false for it; the limit is true for
    it: every condition is a kind gate true for it) of an if's limit. A movement actor skips an if limited to
    te_pa_is_ma = no and takes one limited to te_pa_is_ma = yes, so its else branches are not walked; a container actor
    skips te_pa_is_ma = yes and te_pa_is_ca = no and takes te_pa_is_ma = no (the hazard the container side is for: a
    kind-3 actor takes the firm's side of every gate that names only the movement) and te_pa_is_ca = yes."""
    limit = next((c for c in block if c.key == "limit"), None) if isinstance(block, list) else None
    if limit is None or not isinstance(limit.val, list):
        return False, False
    truths = [_gate_truth(c, side) for c in limit.val]
    return False in truths, bool(truths) and all(t is True for t in truths)


class Reach:
    """Walks definitions from roots in a given scope, entering only one side of the kind gate."""

    def __init__(self, m: Model, side: str = "movement"):
        self.m, self.w, self.engine, self.side = m, m.world, m.engine, side
        self.findings: dict = {}
        self.visited: set = set()
        self.reached: set = set()            # definitions entered
        self.reads: dict = {}                # variable read on the actor -> first chain
        self.writes: set = set()             # variables written in the reach
        self.loc_keys: dict = {}             # a loc field's key (LOC_FIELDS) in the reach -> first chain
        self.verbs: dict = {}                # a ledger verb the reach writes (te_pa_l_verb_new = N) -> first chain
        # THIS at a root (a root's scope is the side's engine type), and the scopes that may be the actor: for an engine
        # read the side's actor lacks, for a variable read (the data-bound rule) and for a timed mark
        self.root_type = CONTAINER if side == "container" else MOVEMENT
        self.actor = "CA" if side == "container" else "MA"
        if side == "container":
            self.like, self.read_like, self.marked = CA_LIKE, CA_READ_LIKE, CA_MARKED
        else:
            self.like, self.read_like, self.marked = ACTOR_LIKE, ACTOR_LIKE, ("MA", "company")

    def add(self, kind, what, chain, note=""):
        f = Finding(kind, what, chain[-1], tuple(chain), note)
        self.findings.setdefault(f.key, f)

    def bound_token(self, tok: str) -> bool:
        """An engine trigger or effect the side's actor lacks: on the movement side one a company has and a movement
        does not (company_only); on the container side one a script container does not support."""
        if self.side == "container":
            return container_unsupported(self.engine, tok)
        return company_only(self.engine, tok)

    def bound_link(self, tok: str) -> bool:
        if self.side == "container":
            return link_container_unsupported(self.engine, tok)
        return link_company_only(self.engine, tok)

    # -- definitions --------------------------------------------------------
    def run(self, roots: dict) -> list:
        for name, scope in roots.items():
            sc = self.actor if scope == self.root_type else scope
            site = walk_root(self.m, name)
            if site is not None:
                # a walk's body (the chassis's sibling walks, § 7.3), or a block that changes scope to the actor (the
                # container host's new record, te_pa_ca_make's scope:te_pa_ca_new): entered with its element as THIS.
                # Only the body runs on the actor, so the definition that holds it is not counted as reached, and only
                # what the body writes counts as written (reach_findings' data-bound rule reads r.writes alone)
                self.walk(site[1].block or [], sc, [sc], {}, [name])
            else:
                self.call(name, sc, {}, [])
        return list(self.findings.values())

    def _ma_allowed(self, name: str, scope: str) -> bool:
        """A movement actor's own definition the container side may enter: one of CA_SHARED_MA with a container as
        THIS, or a country's own (COUNTRY_MA_ENTRIES, COUNTRY_MA_PATTERN) in a country's scope."""
        if name in CA_SHARED_MA and scope in ("CA", "CAref", CONTAINER):
            return True
        return scope == "country" and (name in COUNTRY_MA_ENTRIES or bool(COUNTRY_MA_PATTERN.match(name)))

    def call(self, name: str, scope: str, args: dict, chain: list):
        d = self.m.get(name)
        if d is None:
            return
        if self.side == "container" and name.startswith(MA_PREFIXES) and not self._ma_allowed(name, scope):
            # not followed: what lies beyond is the movement's own, and this call is the finding
            f = Finding("enters_ma", name, chain[-1] if chain else name, tuple(chain) + (name,),
                        f"a movement actor's own definition entered in the {scope} scope on a container actor's path: "
                        "gate it on te_pa_is_ma = yes, or name it in CA_SHARED_MA with the reason a container may run it")
            self.findings.setdefault(f.key, f)
            return
        key = (name, scope, tuple(sorted(args.items())))
        if key in self.visited:
            return
        self.visited.add(key)
        self.reached.add(name)
        chain = chain + [name]
        if d.kind == "value" and isinstance(d.node.val, str):
            self.expr(d.node.val, scope, [scope], args, chain)
            return
        body = d.node.block or []
        if d.kind == "trigger" and self._and_block_closed(body):
            return
        self.walk(body, scope, [scope], args, chain, trig=d.kind == "trigger")

    def _and_block_closed(self, block) -> bool:
        return any(_gate_truth(c, self.side) is False for c in block)

    # -- names --------------------------------------------------------------
    @staticmethod
    def subst(word: str, args: dict) -> str:
        if "$" not in word or not args:
            return word
        return re.sub(r"\$([A-Za-z_]+)\$", lambda mm: args.get(mm.group(1), mm.group(0)), word)

    def callees(self, word: str, args: dict) -> list:
        word = self.subst(word, args)
        if word in self.w.by_name:
            return [word]
        if "$" in word:
            return self.w.pattern(word)
        return []

    # -- scope moves --------------------------------------------------------
    def ref_scope(self, t: str) -> str:
        """The reach's scope for a reference typed t by what the firm code stores in it. On the container side a
        reference the shared code fills with an actor (a company among its types, or a container beside another type)
        may hold the container actor ("CAref"); one only containers are stored in is "container"."""
        if t == "?":
            return "?"
        types = t.split("|")
        if self.side == "container":
            if ACTOR in types or (CONTAINER in types and len(types) > 1):
                return "CAref"
            return t
        if ACTOR in types:
            return "company"
        return t

    def resolve(self, chain_word: str, scope: str, stack: list, args: dict, chain: list, as_value: bool) -> str:
        cur = scope
        segs = chain_word.split(".")
        for i, seg in enumerate(segs):
            low = seg.lower()
            if seg.startswith("scope:"):
                cur = "walk" if seg[6:] in WALK_SAVED else self.ref_scope(self.w.saved_type(seg[6:]))
            elif seg.startswith(("var:", "local_var:", "global_var:")):
                vname = seg.split(":", 1)[1]
                if seg.startswith("var:"):
                    self.read(vname, cur, chain)
                cur = self.ref_scope(self.w.var_type(vname))
            elif low == "root":
                cur = "?"
            elif low == "this":
                pass
            elif low == "prev":
                cur = stack[-2] if len(stack) >= 2 else "?"
            elif ":" in seg:
                pre = seg.split(":", 1)[0]
                if pre in ("company_type", "bt", "building_type", "b"):
                    self.direct(seg, cur, chain, "a type literal")
                cur = "country" if pre == "c" else self.w.link_out(pre) if pre in self.engine.links else "?"
            elif seg in self.engine.links:
                if seg == "type":
                    cur = "?"
                    continue
                if self.bound_link(seg):
                    self.direct(f"link:{seg}", cur, chain)
                # a container actor's parent is its country (te_pa_ca_make, te_pa_ca_cw_take's set_parent); the
                # summaries give parent no output type
                cur = "country" if seg == "parent" and cur == "CA" else self.w.link_out(seg)
            elif self.callees(seg, args):
                for c in self.callees(seg, args):
                    self.call(c, cur, {}, chain)
                cur = "value"
            elif seg in self.engine.triggers:
                if self.bound_token(seg):
                    self.direct(f"engine:{seg}", cur, chain)
                cur = "value"
            else:
                if seg.startswith("building_") and (as_value or i == len(segs) - 1):
                    self.direct(seg, cur, chain, "a building type")
                cur = "?"
        return cur

    # -- findings -----------------------------------------------------------
    def direct(self, what: str, scope: str, chain: list, note: str = ""):
        if scope in self.like or note:
            if scope == "walk":
                return
            self.add("direct", what, chain, note or f"read in the {'actor' if scope == self.actor else scope} scope")

    def read(self, var: str, scope: str, chain: list):
        if TYPE_INDEX_VAR.match(var) and scope != "walk":
            self.add("direct", f"var:{var}", chain, "the company-type index")
        if scope in self.read_like:
            self.reads.setdefault(var, chain)

    # -- the walk -----------------------------------------------------------
    def expr(self, word, scope, stack, args, chain):
        if not isinstance(word, str) or not word or word.startswith('"') or NUM.match(word) or word in ("yes", "no"):
            return None
        word = self.subst(word, args)
        if "$" in word and word.startswith("$") and word.endswith("$") and word.count("$") == 2:
            return None
        if "." in word or ":" in word or word in self.engine.links or word.lower() in ("this", "root", "prev"):
            if re.match(r"^[a-z_]+\.\d+$", word):
                return None
            return self.resolve(word, scope, stack, args, chain, as_value=True)
        cs = self.callees(word, args)
        if cs:
            for c in cs:
                self.call(c, scope, {}, chain)
            return "value"
        if word in self.engine.triggers:
            if self.bound_token(word):
                self.direct(f"engine:{word}", scope, chain)
            return "value"
        if word.startswith("building_"):
            self.direct(word, scope, chain, "a building type")
        if PER_TYPE_NAME.match(word):
            self.direct(word, scope, chain, "a per-type generated name")
        return None

    FIRM_GATE_NOTE = ("a container actor takes the firm's side of a kind gate that names only the movement: add "
                      "te_pa_is_ca = no beside te_pa_is_ma = no, or a container branch (te_pa_is_ca = yes) before it, "
                      "or list it in CA_ALLOW with the reason the firm's side is right for a container")

    def _firm_gates(self, nodes, scope, chain):
        """The container side: a te_pa_is_ma gate true for a container actor (te_pa_is_ma = no, or a NOT of yes) read
        on the actor, or a reference that may hold it, with no te_pa_is_ca gate beside it. The container passes it as a
        firm does, whatever the block holds (a firm-only block of nothing but variables writes a firm's figures on it
        silently), so the gate itself is the finding."""
        if self.side != "container" or scope not in ("CA", "CAref") or any(_names_gate(c, CA_GATE) for c in nodes):
            return
        for c in nodes:
            if _names_gate(c, GATE) and _gate_truth(c, self.side) is True:
                self.add("firm_gate", "te_pa_is_ma = no", chain, self.FIRM_GATE_NOTE)

    def walk(self, nodes, scope, stack, args, chain, trig=False):
        taken = False      # an if of this chain is taken for this side: its else branches are not
        ma_yes = False     # the container side: an if of this chain is limited to te_pa_is_ma = yes ...
        ca_seen = False    # ... and none to a te_pa_is_ca gate, so its else is the firm's side
        self._firm_gates(nodes, scope, chain)
        for n in nodes:
            k, v = n.key, n.val
            if k is None:
                if isinstance(v, list):
                    self.walk(v, scope, stack, args, chain, trig)
                else:
                    self.expr(v, scope, stack, args, chain)
                continue
            k = self.subst(k, args)
            if k.startswith('"'):
                continue
            if k in LOC_FIELDS and isinstance(v, str):
                key = self.subst(v, args).strip('"')
                if key and "$" not in key:
                    self.loc_keys.setdefault(key, chain)
            # the kind gate
            if k in ("if", "trigger_if") and isinstance(v, list):
                other, exact = _limit_gate(v, self.side)
                taken = exact
                lim = _limit_nodes(v)
                ma_yes = any(_names_gate(c, GATE) and _gate_truth(c, "movement") is True for c in lim)
                ca_seen = any(_names_gate(c, CA_GATE) for c in lim)
                if other:
                    continue
                self.walk(v, scope, stack, args, chain, trig)
                continue
            if k in ("else_if", "else", "trigger_else_if", "trigger_else") and isinstance(v, list):
                if taken:
                    continue
                lim = _limit_nodes(v) if k in ("else_if", "trigger_else_if") else []
                if k in ("else_if", "trigger_else_if"):
                    other, exact = _limit_gate(v, self.side)
                    taken = exact
                    if other:
                        ma_yes |= any(_names_gate(c, GATE) and _gate_truth(c, "movement") is True for c in lim)
                        ca_seen |= any(_names_gate(c, CA_GATE) for c in lim)
                        continue
                if (self.side == "container" and ma_yes and not ca_seen and scope in ("CA", "CAref")
                        and not any(_names_gate(c, GATE) or _names_gate(c, CA_GATE) for c in lim)):
                    self.add("firm_gate", f"{k} of te_pa_is_ma = yes", chain, self.FIRM_GATE_NOTE)
                ca_seen |= any(_names_gate(c, CA_GATE) for c in lim)
                self.walk(v, scope, stack, args, chain, trig)
                continue
            if k in ("limit", "AND") and isinstance(v, list) and self._and_block_closed(v):
                continue
            if k in ("save_scope_as", "save_temporary_scope_as", "save_scope_value_as",
                     "save_temporary_scope_value_as", "trigger_event", "id"):
                continue
            if k in VAR_KEYS:
                self.var(k, v, scope, stack, args, chain)
                continue
            mm = re.match(r"^(every|any|random|ordered)_(.+)$", k)
            if mm and k not in NOT_ITERATORS and self.engine.command(k) is not None:
                inner = self.engine.iterator_target(k)
                if mm.group(2) in ("in_list", "in_global_list", "in_local_list"):
                    lname = next((self.subst(c.val, args) for c in (v if isinstance(v, list) else [])
                                  if c.key in ("variable", "list") and isinstance(c.val, str)), None)
                    inner = self.w.list_type(lname) if lname else "?"
                    if lname and ACTOR in inner.split("|"):
                        self.add("walker", f"{k}:{lname}", chain, "a walk over a list of companies")
                        inner = "walk"
                elif k in COMPANY_ITERS:
                    self.add("walker", k, chain, "a walk over the country's companies")
                    inner = "walk"
                if isinstance(v, list):
                    self.walk(v, inner, stack + [inner], args, chain)
                continue
            if k in CONTROL or NUM.match(k) or k.startswith("$"):
                if isinstance(v, list):
                    self.walk(v, scope, stack, args, chain, trig)
                else:
                    self.expr(v, scope, stack, args, chain)
                continue
            if k in KIND_GATES and v in ("yes", "no"):
                # a kind gate is read as one (above): its body, var:te_pa_kind ?= n, is the test of the kind, which a
                # firm, holding no te_pa_kind, answers too, so it is not followed as a read of a field
                continue
            cs = self.callees(k, args)
            if cs:
                if isinstance(v, list):
                    call_args = {a.key: self.subst(a.val, args) for a in v if a.key and isinstance(a.val, str)}
                    for c in cs:
                        self.call(c, scope, call_args, chain)
                else:
                    for c in cs:
                        self.call(c, scope, {}, chain)
                    if isinstance(v, str) and n.op != "=":
                        self.expr(v, scope, stack, args, chain)
                continue
            if (("." in k or ":" in k or k in self.engine.links or k.lower() in ("root", "this", "prev"))
                    and self.engine.command(k) is None):
                out = self.resolve(k, scope, stack, args, chain, as_value=not isinstance(v, list))
                if isinstance(v, list):
                    self.walk(v, out, stack + [out], args, chain)
                else:
                    self.expr(v, scope, stack, args, chain)
                continue
            if self.engine.command(k) is not None:
                if self.bound_token(k):
                    self.direct(f"engine:{k}", scope, chain)
                if k == "is_company_type":
                    self.direct(k, scope, chain, "a company type")
                if isinstance(v, list):
                    self.walk(v, scope, stack, args, chain)
                else:
                    self.expr(v, scope, stack, args, chain)
                continue
            if isinstance(v, list):
                self.walk(v, scope, stack, args, chain)
            else:
                self.expr(v, scope, stack, args, chain)

    def var(self, k, v, scope, stack, args, chain):
        glob = "global" in k or "local" in k
        write = k.startswith(WRITES)
        if isinstance(v, str):
            name = self.subst(v, args)
            if not glob and not write and not k.startswith(("remove", "clear")):
                self.read(name, scope, chain)
            return
        name = next((self.subst(c.val, args) for c in v if c.key == "name" and isinstance(c.val, str)), None)
        timed = [c.key for c in v if c.key in TIMED]
        if name == "te_pa_l_verb_new" and write:
            # te_pa_ledger_add hands its literal to the plain writer (te_pa_ledger_write) in this local
            verb = next((self.subst(c.val, args) for c in v if c.key == "value" and isinstance(c.val, str)), "")
            if NUM.match(verb):
                self.verbs.setdefault(int(verb), chain)
        if name and not glob:
            if write:
                self.writes.add(name)
                if timed and scope in self.marked:
                    self.add("timed", f"{name} ({timed[0]})", chain,
                             "a timed mark on a container: days/months/years never expire on one (scripting_best_"
                             "practices.md § Per-Entity State: Script Containers, rule 15)" if self.side == "container"
                             else "a timed mark on the actor: days/months/years never expire on a movement")
            elif not k.startswith(("remove", "clear")):
                self.read(name, scope, chain)
        for c in v:
            if c.key == "name":
                continue
            if isinstance(c.val, str):
                self.expr(c.val, scope, stack, args, chain)
            elif isinstance(c.val, list):
                self.walk(c.val, scope, stack, args, chain)


def walked(m: Model, roots: dict, side: str = "movement", kind=Reach) -> Reach:
    """The reach (`kind`: Reach or a subclass taking a model and a side) from the roots on a side, run once for a model:
    several checks read the same one, and a run takes seconds. Read it; don't run it on."""
    key = (kind, side, tuple(roots.items()))
    if key not in m.reaches:
        r = m.reaches[key] = kind(m, side)
        r.run(roots)
    return m.reaches[key]


def writers_index(m: Model, scopes=(ACTOR, MOVEMENT, "?")) -> dict:
    """{variable: definitions that give it a value on an actor-like scope (a company, a political movement or one
    unknown; the container side adds a container)}."""
    out: dict[str, set] = collections.defaultdict(set)
    for d in m.defs.values():
        for (var, sc), _ in d.var_writes.items():
            if sc in scopes:
                out[var].add(d.name)
    return out


def movement_bound(m: Model, name: str) -> bool:
    """Whether a definition cannot run on a movement actor: its own movement reach (from it, with a movement actor as
    THIS, entering only the movement's side of each kind gate) finds a direct read or a walk over companies. One that
    does not run on the actor (a country's or a state's) is bound when the classifier binds it. Cached on the model (a
    planted copy has its own)."""
    _cache = m.__dict__.setdefault("_movement_bound", {})
    key = name
    if key not in _cache:
        d = m.get(name)
        if d is None:
            _cache[key] = False
        elif d.scopes and not (d.scopes & {ACTOR, MOVEMENT, "?"}):
            _cache[key] = d.cls in ("direct", "walker", "transitive")
        else:
            found = Reach(m, "movement").run({name: MOVEMENT})
            _cache[key] = any(f.kind in ("direct", "walker") for f in found)
    return _cache[key]


def container_bound(m: Model, name: str) -> bool:
    """movement_bound's rule for a container actor: a definition it cannot run. A movement actor's own (MA_PREFIXES),
    but those CA_SHARED_MA names, which the container side never enters (its enters_ma finding); one that does not run
    on an actor (a country's or a state's) when the classifier binds it; otherwise one whose own container reach (from
    it, with a container actor as THIS) finds a direct read, a walk over companies or a movement's own definition.
    Cached on the model."""
    cache = m.__dict__.setdefault("_container_bound", {})
    if name not in cache:
        d = m.get(name)
        if d is None:
            cache[name] = False
        elif name.startswith(MA_PREFIXES) and name not in CA_SHARED_MA:
            cache[name] = True
        elif d.scopes and not (d.scopes & {ACTOR, MOVEMENT, CONTAINER, "?"}):
            cache[name] = d.cls in ("direct", "walker", "transitive")
        else:
            cache[name] = False          # a definition that reaches itself is not bound by the loop
            found = Reach(m, "container").run({name: CONTAINER})
            cache[name] = any(f.kind in ("direct", "walker", "enters_ma") for f in found)
    return cache[name]


# A root that names a block inside a definition rather than the definition: <definition>@<key>#<n>, the n-th block keyed
# <key> (an iterator's walk, or a saved scope the block changes to). Plain definition names hold no "@".
WALK_ROOT = re.compile(r"^([^@\s]+)@([^#\s]+)#(\d+)$")


def walk_root(m: Model, name: str):
    """(definition, node) for a root that names a walk's body, ``<definition>@<iterator>#<n>``: the n-th (from 1) block
    of that iterator in the definition, in the order the text holds them; None for a plain definition's name or a site
    the definition does not hold. A chassis slice's sibling walk (``te_pa_monthly@every_political_movement#1``) is
    rooted this way, so its body is walked with a movement actor as THIS. The key may be any block's that changes scope
    to the actor: the container host's new record is ``te_pa_ca_make@scope:te_pa_ca_new#1``."""
    mm = WALK_ROOT.match(name)
    if not mm:
        return None
    d = m.get(mm.group(1))
    if d is None:
        return None
    want, n = mm.group(2), int(mm.group(3))
    found = []

    def rec(nodes):
        for c in nodes or []:
            if c.key == want and isinstance(c.val, list):
                found.append(c)
            if isinstance(c.val, list):
                rec(c.val)
    rec(d.node.block)
    return (d, found[n - 1]) if 0 < n <= len(found) else None


def root_defined(m: Model, name: str) -> bool:
    """A root names a definition, or a walk's body a definition holds (``walk_root``)."""
    if WALK_ROOT.match(name):
        return walk_root(m, name) is not None
    return m.get(name) is not None


def movement_walks(m: Model) -> dict:
    """{definition: {iterator: count}} of the walks over a country's political movements in the Private Actors
    definitions: the chassis's sibling walks and the firms' own reads of movements (movement money)."""
    out: dict[str, collections.Counter] = {}
    for d in m.pa_defs:
        def rec(nodes):
            for c in nodes or []:
                if c.key in ("every_political_movement", "any_political_movement", "random_political_movement",
                             "ordered_political_movement"):
                    out.setdefault(d.name, collections.Counter())[c.key] += 1
                if isinstance(c.val, list):
                    rec(c.val)
        rec(d.node.block)
    return out


def reach_findings(m: Model, roots: dict, side: str = "movement") -> list:
    """The reach's findings (direct, databound, walker, timed; on the container side enters_ma too), each with its chain
    from the root. A variable read on the actor is data-bound when every definition that writes it on an actor is bound
    for the side (movement_bound, container_bound) and nothing in the reach writes it; the side's own definitions
    (te_pa_ma_*, te_pa_ca_*) are not counted among its writers. "Writes it" is what the reach itself walked (r.writes,
    which follows the kind gate's side), never that a writer was entered at all: te_pa_row_sync is entered through its
    movement branch, and a field only its firm branch writes is not written on the movement's path (the chassis S3;
    S2's review)."""
    r = walked(m, roots, side)
    found = list(r.findings.values())
    if side == "container":
        own, bound, who = CA_PREFIXES, container_bound, "a container actor"
        writers = writers_index(m, (ACTOR, MOVEMENT, CONTAINER, "?"))
    else:
        own, bound, who = MA_PREFIXES, movement_bound, "a movement actor"
        writers = writers_index(m)
    for var, chain in sorted(r.reads.items()):
        ws = {w for w in writers.get(var, set()) if not w.startswith(own)}
        if not ws or var in r.writes:
            continue
        if all(bound(m, w) for w in ws):
            found.append(Finding("databound", f"var:{var}", chain[-1], tuple(chain),
                                 f"only definitions {who} cannot run write it: " + ", ".join(sorted(ws)[:4])
                                 + (" …" if len(ws) > 4 else "")))
    return found


def container_list_walks(m: Model) -> set:
    """The roots (``<definition>@<iterator>#<n>``, walk_root's numbering) of every walk over a list of container actors
    (CA_LISTS) in the Private Actors definitions: each runs its body with a container actor as THIS, so each is a
    container root (test_pa_actor_reach.py's CA_ROOTS)."""
    out = set()
    for d in m.pa_defs:
        counts: collections.Counter = collections.Counter()

        def rec(nodes):
            for c in nodes or []:
                if c.key and _PAIR_LIST_WALK.match(c.key) and isinstance(c.val, list):
                    counts[c.key] += 1
                    lname = next((x.val for x in c.val if x.key in ("variable", "list") and isinstance(x.val, str)),
                                 None)
                    if lname in CA_LISTS:
                        out.add(f"{d.name}@{c.key}#{counts[c.key]}")
                if isinstance(c.val, list):
                    rec(c.val)
        rec(d.node.block)
    return out


def reads_beyond_this_and_home(node: Node) -> list:
    """What a definition reads or calls beyond THIS's own variables and its country's (scope:te_pa_home), as text: [] for
    a body made only of control blocks, variable commands (has_variable, change_variable, set_variable, remove_variable,
    and the rest of VAR_KEYS) naming a variable and taking a number, a variable of THIS (var:x) or of the country
    (scope:te_pa_home.var:x), and blocks in scope:te_pa_home of the same. CA_SHARED_MA's rule: such a definition runs on a
    container as it does on a movement."""
    out = []
    home = "scope:te_pa_home"

    def value_ok(v) -> bool:
        if not isinstance(v, str):
            return False
        return (bool(NUM.match(v)) or v in ("yes", "no") or re.fullmatch(r"(?:scope:te_pa_home\.)?var:\w+", v) is not None)

    def rec(nodes, var_block=False):
        for c in nodes or []:
            k, v = c.key, c.val
            if k is None:
                if isinstance(v, list):
                    rec(v)
                elif not value_ok(v):
                    out.append(str(v))
                continue
            if var_block and k == "name" and isinstance(v, str) and re.fullmatch(r"\w+", v):
                continue
            if k in VAR_KEYS and isinstance(v, str) and re.fullmatch(r"\w+", v):
                continue
            if k in VAR_KEYS and isinstance(v, list):
                rec(v, var_block=True)
                continue
            if k in CONTROL or k == home or (var_block and k in ("value", "add", "subtract", "multiply", "divide",
                                                                  "min", "max")):
                if isinstance(v, list):
                    rec(v)
                elif not value_ok(v):
                    out.append(f"{k} = {v}")
                continue
            out.append(f"{k} = {v if isinstance(v, str) else '{ … }'}")
    rec(node.block or [])
    return out


class _FieldReach(Reach):
    """The movement reach, recording each variable written on the actor (THIS, or a reference that may hold it) and each
    removal there, by the definition that does it (a removal through te_pa_drop counts as its caller's)."""

    def __init__(self, m: Model, side: str = "movement"):
        super().__init__(m, side)
        self.field_writes: dict = {}         # name -> {definition: chain}
        self.field_removes: set = set()      # (name, definition)

    def var(self, k, v, scope, stack, args, chain):
        if scope in ("MA", "company") and chain and "global" not in k and "local" not in k:
            where = chain[-2] if chain[-1] in DROP_HELPERS and len(chain) > 1 else chain[-1]
            if isinstance(v, str):
                if k.startswith("remove"):
                    self.field_removes.add((self.subst(v, args), where))
            else:
                name = next((self.subst(c.val, args) for c in v if c.key == "name" and isinstance(c.val, str)), None)
                if name and k.startswith(WRITES):
                    self.field_writes.setdefault(name, {}).setdefault(where, tuple(chain))
        return super().var(k, v, scope, stack, args, chain)


def record_field_findings(m: Model, roots: dict, mirror, derived, staged) -> list:
    """The chassis S4 (§ 7.4): every record field a movement actor's path writes on it is classed, in the mirror's
    lasting set (private_actors_config.MA_MIRROR_FIELDS), the fields a turn or quarter writes afresh (MA_DERIVED_FIELDS)
    or the temporaries (MA_STAGED_FIELDS), each of which every definition that writes it also removes. A field in none,
    or one in two, is a Finding of kind "record_field"; a staged field a definition writes and does not remove, of kind
    "staged". An entry ending in "*" classes every field its prefix begins (a record kept one an interest group,
    te_pa_pu_ig_*, whose groups are the game's, not the config's)."""
    r = walked(m, roots, kind=_FieldReach)
    lists = {"mirror": set(mirror), "derived": set(derived), "staged": set(staged)}
    found = []
    for name, wheres in sorted(r.field_writes.items()):
        if not name.startswith("te_pa_"):
            continue
        where, chain = sorted(wheres.items())[0]
        homes = [k for k, v in lists.items()
                 if name in v or any(f.endswith("*") and name.startswith(f[:-1]) for f in v)]
        if not homes:
            found.append(Finding("record_field", name, where, chain,
                                 "a record field written on a movement actor in no list: add it to "
                                 "private_actors_config.MA_MIRROR_FIELDS (lasting), MA_DERIVED_FIELDS (written afresh "
                                 "before it is read) or MA_STAGED_FIELDS (removed by the definition that writes it)"))
        elif len(homes) > 1:
            found.append(Finding("record_field", name, where, chain, "in more than one list: " + ", ".join(homes)))
        elif homes == ["staged"]:
            for w, ch in sorted(wheres.items()):
                if (name, w) not in r.field_removes:
                    found.append(Finding("staged", name, w, ch, "a staged field this definition writes and does not "
                                                                "remove before it ends"))
    return found


def firm_side_findings(m: Model) -> list:
    """A call into a movement actor's own definitions from a firm's side: outside the movement side of a kind gate,
    a political movement's scope (an iterator over movements) or a movement on-action. A CA_SHARED_MA definition
    called in a container's scope (te_pa_ca_resume's walk over its container actors) passes: the container side holds
    those calls (its enters_ma finding, and the rule test_pa_actor_reach.py holds each such definition to)."""
    found = []
    for d in m.pa_defs:
        if d.name.startswith(MA_PREFIXES):
            continue
        scopes = sorted(d.scopes) or ["?"]
        r = _CallSpy(m)
        for s in scopes:
            r.spy_root = d.name
            r.walk(d.node.block or [], MOVEMENT if s == MOVEMENT else s, [s], {}, [d.name])
        found += r.calls_into_ma
    return found


class _CallSpy(Reach):
    """The firm's side, one definition at a time: records each call into movement code from a scope other than a
    political movement's, without following calls."""

    def __init__(self, m: Model):
        super().__init__(m, "firm")
        self.calls_into_ma: list = []

    def call(self, name, scope, args, chain):
        if (name in COUNTRY_MA_ENTRIES or COUNTRY_MA_PATTERN.match(name)) and scope == "country":
            return
        if name in CA_SHARED_MA and scope == CONTAINER:
            return
        if name.startswith(MA_PREFIXES) and scope not in (MOVEMENT,):
            self.calls_into_ma.append(Finding("firm_enters_ma", name, chain[-1], tuple(chain) + (name,),
                                              f"called in the {scope} scope, outside the movement side of a kind gate"))

    def direct(self, *a, **k):
        pass

    def read(self, *a, **k):
        pass

    def add(self, *a, **k):
        pass


def enters_ca_findings(m: Model, names=None) -> list:
    """A call into a container actor's own definitions (te_pa_ca_*) from a firm's side or a movement's (each Private
    Actors definition not the container's own, walked once on each side, so each skips the te_pa_is_ca = yes side of a
    kind gate): outside a container's scope (a walk over a list of them, a saved container actor), or, for the
    country's steps (COUNTRY_CA_ENTRIES), a country's scope. A Finding of kind "enters_ca". names: read only the
    definitions of these names (a test's planted one: each is walked alone, so the others' findings don't change)."""
    found = []
    for d in m.pa_defs:
        if d.name.startswith(CA_PREFIXES) or (names is not None and d.name not in names):
            continue
        for side in ("firm", "movement"):
            r = _CaCallSpy(m, side)
            for s in sorted(d.scopes) or ["?"]:
                r.walk(d.node.block or [], s, [s], {}, [d.name])
            found += r.calls_into_ca
    return list({f.key: f for f in found}.values())


class _CaCallSpy(Reach):
    """One side (the firm's or the movement's), one definition at a time: records each call into a container actor's
    own definitions from a scope other than a container's (or a country's, for COUNTRY_CA_ENTRIES), without following
    calls."""

    def __init__(self, m: Model, side: str):
        super().__init__(m, side)
        self.calls_into_ca: list = []

    def call(self, name, scope, args, chain):
        if not name.startswith(CA_PREFIXES) or scope == CONTAINER:
            return
        if name in COUNTRY_CA_ENTRIES and scope == "country":
            return
        self.calls_into_ca.append(Finding(
            "enters_ca", name, chain[-1], tuple(chain) + (name,),
            f"called on the {self.side}'s side in the {scope} scope: a container actor's own definition runs in a "
            "container's scope, behind te_pa_is_ca = yes, or (a country's step, COUNTRY_CA_ENTRIES) in a country's"))

    def direct(self, *a, **k):
        pass

    def read(self, *a, **k):
        pass

    def add(self, *a, **k):
        pass


# ---------------------------------------------------------------------------------------------------------------
# The text check (§ 7.6, the chassis S3): what a player reads of a movement actor
# ---------------------------------------------------------------------------------------------------------------

LEDGER_LINE = "te_pa_ledger_line"
# A concept link in either form, [concept_x] or [Concept('concept_x','Other words')]: its name and its description.
CONCEPT_LINK = re.compile(r"\[concept_(\w+)|\bConcept\(\s*\\?'concept_(\w+)\\?'")
# An inline hover, in loc or markup: #tooltippable;tooltip:<key> Word#!, or tooltip:[GetPlayer.GetTooltipTag],<key>.
INLINE_TOOLTIP = re.compile(r"\btooltip:(?:\[[^\]]*\],)?([\w.\-]+)")
# A read of a company in a data expression or a GUI body: any identifier with Company or Companies in it, so the
# loc's SCOPE.sCompany('…'), FancyTooltip_Company and OpenCompanyPanel as well as GetCompany, GetCompanyType and
# Company.… (COMPANY_DATA, the classifier's, misses the first two; S3's review).
COMPANY_READ = re.compile(r"\w*Compan(?:y|ies)(?![a-z])\w*")
_DATA_EXPR = re.compile(r"\[[^\]]*\]")
_USING = re.compile(r"\busing\s*=\s*(\w+)")
_VERB_KEY = re.compile(r"te_pa_ledger_verb_(\d+)(?:_\w+)?")


def _concepts(txt: str) -> set:
    """The concept keys a text links (CONCEPT_LINK), each with its description."""
    return {f"concept_{a or b}{s}" for a, b in CONCEPT_LINK.findall(txt) for s in ("", "_desc")}


def ma_gui_bodies(root: str, gui_roots, types: dict | None = None) -> dict:
    """{label: body, comments cut} of the markup that draws a movement actor: each GUI type gui_roots name and every
    type they draw ("gui:<type>"), and each of the mod's templates any of those, or a template they use, uses
    ("template:<name>"). types: the mod's types by name (gui_test_helpers.mod_types), the repository's when None."""
    import gui_test_helpers as g
    types = g.mod_types(root) if types is None else types
    templates = g.mod_templates(root)
    out = {f"gui:{t}": types[t].body for t in sorted(g.type_closure(set(gui_roots), types))}
    todo = [n for body in out.values() for n in _USING.findall(body)]
    while todo:
        name = todo.pop()
        if name in templates and f"template:{name}" not in out:
            out[f"template:{name}"] = templates[name].body
            todo += _USING.findall(templates[name].body)
    return out


def text_set(m: Model, roots: dict, gui_roots, loc: dict | None = None, types: dict | None = None,
             side: str = "movement") -> dict:
    """{loc key: chain} of the text a movement actor's path reaches, each key with the first chain to it: (1) the loc
    fields (LOC_FIELDS) of what the movement reach walks; (2) the ledger lines of the verbs it writes (te_pa_l_verb =
    N, its arguments put in), which are what te_pa_ledger_line renders for its entries, and the fallback; (3) the keys
    the markup that draws a movement actor (ma_gui_bodies: gui_roots, every type they draw and the templates they
    use) names, renders through GetCustom, asks a scripted GUI's tooltip for, hovers inline or links as a concept;
    then every key those splice ($key$), name ('key'), render through GetCustom, ask a scripted GUI's tooltip for
    (with the scripted GUIs that markup sets as a datacontext), hover inline (#tooltippable;tooltip:<key>) or link as
    a concept in either form (its name and its description), all the way down. te_pa_ledger_line renders only the
    reached verbs' lines here: the firms' verbs are never a movement actor's. types: as ma_gui_bodies. side: the reach
    the roots are walked on ("container" for a container actor's: CA_ROOTS and the GUI types that draw one)."""
    import gui_test_helpers as g
    root = str(m.root)
    loc = g.load_loc(str(m.root / "localization" / "english")) if loc is None else loc
    r = walked(m, roots, side)
    custom = g.custom_loc(root)
    custom[LEDGER_LINE] = sorted(k for k in custom.get(LEDGER_LINE, ())
                                 if k == "te_pa_ledger_verb_unknown"
                                 or (_VERB_KEY.fullmatch(k) and int(_VERB_KEY.fullmatch(k).group(1)) in r.verbs))
    start: dict = {}
    for key, chain in sorted(r.loc_keys.items()):
        if key in loc:
            start.setdefault(key, tuple(chain))
    for verb, chain in sorted(r.verbs.items()):
        for key in custom[LEDGER_LINE]:
            mm = _VERB_KEY.fullmatch(key)
            if mm and int(mm.group(1)) == verb:
                start.setdefault(key, tuple(chain) + (f"verb {verb}",))
    types = g.mod_types(root) if types is None else types
    bodies = ma_gui_bodies(root, gui_roots, types)
    scripted = g.scripted_guis(root)
    contexts = tuple(sorted({n for body in bodies.values() for n in g._SGUI_CONTEXT.findall(body)}))
    for label, body in sorted(bodies.items()):
        keys = set(g.gui_keys(body, loc, custom=custom)) | set(INLINE_TOOLTIP.findall(body)) | _concepts(body)
        if "Tooltip" in body:
            keys |= g.scripted_keys(body, loc, scripted, contexts, markup=True, types=types)
        for key in sorted(keys):
            start.setdefault(key, (label,))
    out, todo = {}, sorted(start.items())
    while todo:
        key, chain = todo.pop(0)
        if key in out or key not in loc:
            continue
        out[key] = chain
        nxt = set(g.value_keys(loc[key], loc, custom=custom, scripted=scripted, contexts=contexts))
        nxt |= set(INLINE_TOOLTIP.findall(loc[key])) | _concepts(loc[key])
        todo += [(k, chain + (key,)) for k in sorted(nxt) if k in loc and k not in out]
    return out


def gui_company_reads(m: Model, gui_roots, types: dict | None = None) -> list:
    """A read of a company (COMPANY_READ) in the markup that draws a movement actor (ma_gui_bodies: gui_roots, every
    type they draw and the templates they use), as a Finding: such a read returns nothing for a movement, with no log
    line (the S2 review's point 4). types: as ma_gui_bodies."""
    found = []
    for label, body in sorted(ma_gui_bodies(str(m.root), gui_roots, types).items()):
        for mm in COMPANY_READ.finditer(body):
            found.append(Finding("gui_company", mm.group(0), label, (label,),
                                 "a GUI type that draws a movement actor reads a company"))
    return list({f.key: f for f in found}.values())


def text_findings(m: Model, roots: dict, gui_roots, loc: dict | None = None, tset: dict | None = None,
                  side: str = "movement") -> list:
    """A key of the text set (text_set, or tset when given) whose text names a firm or a company (FIRM_WORD in its
    words) or reads a company (COMPANY_READ in its [..] expressions), as a Finding of kind "text" keyed ("text",
    "text set", key), with the chain that reaches it. side: as text_set."""
    import gui_test_helpers as g
    loc = g.load_loc(str(m.root / "localization" / "english")) if loc is None else loc
    tset = text_set(m, roots, gui_roots, loc, side=side) if tset is None else tset
    found = []
    for key, chain in sorted(tset.items()):
        txt = loc.get(key, "")
        why = ("reads a company" if COMPANY_READ.search(" ".join(_DATA_EXPR.findall(txt))) else
               "says firm or company" if FIRM_WORD.search(_plain(txt)) else "")
        if why:
            found.append(Finding("text", key, "text set", tuple(chain) + (key,), why))
    return found


# ---------------------------------------------------------------------------------------------------------------
# A ledger line compared across kinds (S3's review)
# ---------------------------------------------------------------------------------------------------------------

LEDGER_LISTS = ("te_pa_ledger", "te_pa_ledger_view")
_LIST_WALK = re.compile(r"\b(every|ordered|any|random)_in_list\s*=\s*\{")
_LIST_NAME = re.compile(r"\bvariable\s*=\s*(\w+)")
_LIMIT = re.compile(r"\blimit\s*=\s*\{")
_LINE_CMP = re.compile(r"var:te_pa_l_(actor|target)\s*\??=\s*(?!\s*\{)")
_KIND_TEST = re.compile(r"\b(?:te_pa_l_akind|te_pa_l_is_ma_value)\b")
_VERB_TEST = re.compile(r"var:te_pa_l_verb\s*\??=\s*(\$\w+\$|-?\d+)")
# Scripted triggers that test a line's verb (te_pa_rivals_triggers.txt).
VERB_TRIGGERS = ("te_pa_rv_line_names_target",)
# The verbs a movement actor writes that a firm writes too (the posture, te_pa_set_posture); 300 and up are its own.
SHARED_VERBS = {14, 15, 16}
_TOP_DEF = re.compile(r"(?m)^(\w+)\s*=\s*\{")


def _block(text: str, brace: int) -> str:
    """The text between the brace at `brace` and its match."""
    depth, i = 0, brace
    while i < len(text):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[brace + 1:i]
        i += 1
    return text[brace + 1:]


def _top_level(block: str) -> str:
    """A block's own lines: its nested blocks' contents blanked."""
    out, depth = [], 0
    for c in block:
        depth -= c == "}"
        out.append(c if depth == 0 or c in "{}" else " ")
        depth += c == "{"
    return "".join(out)


def ledger_compare_findings(root, texts: dict | None = None) -> list:
    """The engine logs "Left side and right side during comparison were of different types" at each comparison of a
    political movement with a company (read in game on 2026-12-01: 192 lines in a few seconds from one script value a
    firm's page reads every frame). A country's ledger holds both kinds' lines once a movement actor writes one, so in
    each walk over te_pa_ledger or te_pa_ledger_view (the `limit` of an every_, ordered_, any_ or random_in_list, or an
    any_in_list's own conditions) a comparison of a line's actor must come after a test of the line's kind
    (te_pa_l_akind, te_pa_l_is_ma_value) or of a verb only a firm writes (a literal code under 300 other than the
    shared 14-16), and a comparison of its target (a state, a company, a country or a character, by verb) after a test
    of its verb. Each other is a Finding of kind "kind_compare". texts: {path relative to root: text} to read instead
    of the files (a test plants one)."""
    import gui_test_helpers as g
    root = Path(root)
    if texts is None:
        texts = {}
        for folder in ("scripted_effects", "scripted_triggers", "script_values", "customizable_localization"):
            for p in sorted((root / "common" / folder).glob("*.txt")):
                texts[str(p.relative_to(root))] = p.read_text(encoding="utf-8-sig", errors="replace")
    found = []
    for rel, raw in sorted(texts.items()):
        if "te_pa_l_" not in raw:
            continue
        code = g._strip_comments(raw)
        tops = [(mm.start(), mm.group(1)) for mm in _TOP_DEF.finditer(code)]
        for walk in _LIST_WALK.finditer(code):
            body = _block(code, walk.end() - 1)
            own = _top_level(body)
            name = _LIST_NAME.search(own)
            if not name or name.group(1) not in LEDGER_LISTS:
                continue
            limit = _LIMIT.search(own)
            if limit:
                conds = _block(body, limit.end() - 1)
            elif walk.group(1) == "any":
                conds = body
            else:
                continue
            where = next((n for s, n in reversed(tops) if s <= walk.start()), rel)
            for cmp_ in _LINE_CMP.finditer(conds):
                before = conds[:cmp_.start()]
                if cmp_.group(1) == "actor":
                    firm_verb = any(v.isdigit() and int(v) < 300 and int(v) not in SHARED_VERBS
                                    for v in _VERB_TEST.findall(before))
                    ok = _KIND_TEST.search(before) or firm_verb
                    why = "a line's actor compared before its kind (te_pa_l_akind) or a firm-only verb is tested"
                else:
                    ok = _VERB_TEST.search(before)
                    why = "a line's target compared before its verb is tested"
                if not ok and not any(t in before for t in VERB_TRIGGERS):
                    found.append(Finding("kind_compare", f"te_pa_l_{cmp_.group(1)}", where, (rel, where), why))
    return list({f.key: f for f in found}.values())


# A ledger line's actor against the other side's kind (#2321). ledger_compare_findings asks that a line's kind be tested
# before its actor is compared; that is not enough where the other side may hold either kind: te_pa_cm_line_prev kept
# movement actors' lines out and then compared every firm's line with the spender, a political movement since an
# organization's Campaign, and the engine logged a type error at each. Here each condition that must hold before the
# comparison (the walk's limit up to it, and the limits of the if, else_if and else blocks around the walk) narrows the
# pairs (the line's kind, the other side's kind), 'f' a firm, 'm' a movement actor and 'c' a container actor (Phase 1's
# container host), that can reach it, and no mixed pair may. A condition is read as two sets, the pairs for which it can
# be true and those for which it can be false, so a NOT or an else is read soundly.
_PAIR_KINDS = "fmc"
_PAIR_ALL = frozenset((line, other) for line in _PAIR_KINDS for other in _PAIR_KINDS)
_PAIR_MIXED = frozenset(p for p in _PAIR_ALL if p[0] != p[1])
_PAIR_NONE = (_PAIR_ALL, _PAIR_ALL)                  # a condition that tests neither kind
_PAIR_NAMES = {"f": "firm", "m": "movement actor", "c": "container actor"}
_PAIR_CONTROL = {"if", "else_if", "else", "AND", "OR", "NOT", "NOR", "NAND", "while", "trigger", "effect"}
_PAIR_WALK_KEYS = {"variable", "limit", "count", "percent", "order_by", "position", "min", "max", "check_range_bounds"}
_PAIR_LIST_WALK = re.compile(r"^(every|ordered|any|random)_in_list$")
# What te_pa_l_is_ma_value reads on a line of each kind (te_pa_ledger_values.txt: 1 a movement actor's, -1 a container
# actor's, 0 a firm's), and the comparisons a reader makes of it.
_IS_MA_VALUE = {"f": 0, "m": 1, "c": -1}
_PAIR_CMP = {"=": lambda a, b: a == b, "?=": lambda a, b: a == b, "==": lambda a, b: a == b,
             "!=": lambda a, b: a != b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b,
             "<": lambda a, b: a < b, "<=": lambda a, b: a <= b}


def _pair_side(side: str, kinds: str) -> tuple:
    """An exact test that the line ("line") or the other side ("other") is of one of kinds ('f', 'm', 'c', or several,
    as "fc"): (can be true, can be false)."""
    yes = frozenset(p for p in _PAIR_ALL if p[0 if side == "line" else 1] in kinds)
    return yes, _PAIR_ALL - yes


def verb_kind(n: int):
    """The kind whose lines alone carry ledger verb n (te_pa_ledger_effects.txt's header): 'f' a firm's below 300 but
    the shared posture's 14-16, 'm' a movement actor's 300-699, 'c' a container actor's 700-999 (700-719 the container
    host's, 720-999 kept for Phase 2's and Phase 3's types); None for a shared verb or a code no range holds."""
    if n < 300:
        return None if n in SHARED_VERBS else "f"
    if n < 700:
        return "m"
    if n < 1000:
        return "c"
    return None


def _pair_ref(word: str, root_is_this: bool) -> str:
    """A reference as a path from the definition's own scope ("" itself): root.var:x is var:x where root is the
    definition's own scope (a script value's); a saved scope stands alone."""
    word = word.strip()
    if root_is_this and word.startswith("root."):
        return word[5:]
    if root_is_this and word == "root":
        return ""
    return word


def _pair_cond(node: Node, other: str, path, rit: bool) -> tuple:
    """(can be true, can be false) of a condition, for the other side at path `other`, the condition at scope `path`
    (None where unknown)."""
    k, v, op = node.key, node.val, node.op
    # te_pa_l_akind: 2 a movement actor's line, 3 a container actor's, unset a firm's
    if k == "var:te_pa_l_akind" and op in ("=", "?=") and v in ("2", "3"):
        return _pair_side("line", "m" if v == "2" else "c")
    if k == "has_variable" and v == "te_pa_l_akind":
        return _pair_side("line", "mc")
    if k == "te_pa_l_is_ma_value" and isinstance(v, str) and NUM.match(v) and op in _PAIR_CMP:
        return _pair_side("line", "".join(x for x in _PAIR_KINDS if _PAIR_CMP[op](_IS_MA_VALUE[x], float(v))))
    if k == "var:te_pa_l_verb" and op in ("=", "?=") and isinstance(v, str) and NUM.match(v):
        kind = verb_kind(int(float(v)))
        # true only on a line of the kind that writes the verb; false on any
        if kind:
            return _pair_side("line", kind)[0], _PAIR_ALL
    if k in KIND_GATES and v in ("yes", "no") and path is not None and path == other:
        kind = KIND_GATES[k]
        return _pair_side("other", kind if v == "yes" else _PAIR_KINDS.replace(kind, ""))
    if isinstance(v, list):
        if k in ("AND", "limit"):
            return _pair_conj(v, other, path, rit)
        if k == "OR":
            t, f = frozenset(), _PAIR_ALL
            for c in v:
                ct, cf = _pair_cond(c, other, path, rit)
                t, f = t | ct, f & cf
            return t, f
        if k == "NOR":
            t, f = _pair_cond(Node("OR", "=", v), other, path, rit)
            return f, t
        if k in ("NOT", "NAND"):
            t, f = _pair_conj(v, other, path, rit)
            return f, t
        if k and op in ("=", "?=") and _REF.match(k) and _pair_into(k, path, rit) == other:
            # `scope:x = { te_pa_is_ma = yes }`: a test of the other side's own kind
            return _pair_conj(v, other, other, rit)
    return _PAIR_NONE


def _pair_conj(nodes, other: str, path, rit: bool) -> tuple:
    t, f = _PAIR_ALL, frozenset()
    for c in nodes or []:
        ct, cf = _pair_cond(c, other, path, rit)
        t, f = t & ct, f | cf
    return t, f


def _pair_cmp_other(node: Node):
    """The other side of a comparison of a line's actor (`var:te_pa_l_actor ?= X` or `X = var:te_pa_l_actor`)."""
    if node.op not in ("=", "?=") or not isinstance(node.val, str):
        return None
    if node.key == "var:te_pa_l_actor" and _REF.match(node.val):
        return node.val
    if node.val == "var:te_pa_l_actor" and node.key and _REF.match(node.key):
        return node.key
    return None


def _pair_into(key: str, path, rit: bool):
    """The scope path inside a block keyed `key` that changes scope (None where it cannot be followed)."""
    ref = _pair_ref(key, rit)
    if ref.startswith("scope:") or ref == "":
        return ref
    if path is None or ref.startswith(("root", "prev", "this")):
        return None
    return f"{path}.{ref}" if path else ref


class _PairWalk:
    """One definition's walks over the ledger, each comparison of a line's actor checked against what must hold
    before it. outer: the (limit nodes, their path, True for an else's reading of them as false) around this point."""

    def __init__(self, ref_kinds: dict, where: str, rel: str, rit: bool, found: list):
        self.ref_kinds, self.where, self.rel, self.rit, self.found = ref_kinds, where, rel, rit, found

    def walk(self, nodes, path, outer: list):
        chain: list = []                          # the limits of the if/else_if chain this block is in
        for n in nodes or []:
            if not isinstance(n.val, list):
                chain = []
                continue
            limit = next((c for c in n.val if c.key == "limit" and isinstance(c.val, list)), None)
            rest = [c for c in n.val if c is not limit]
            if n.key in ("if", "else_if"):
                if n.key == "if":
                    chain = []
                lim = (limit.val if limit else [], path)
                self.walk(rest, path, outer + [(*c, True) for c in chain] + [(*lim, False)])
                chain.append(lim)
                continue
            if n.key == "else":
                self.walk(n.val, path, outer + [(*c, True) for c in chain])
                chain = []
                continue
            chain = []
            lname = next((c.val for c in n.val if c.key == "variable" and isinstance(c.val, str)), None)
            if n.key and _PAIR_LIST_WALK.match(n.key) and lname in LEDGER_LISTS:
                conds = limit.val if limit else ([c for c in n.val if c.key not in _PAIR_WALK_KEYS]
                                                 if n.key == "any_in_list" else [])
                self.check(conds, outer)
                self.walk(rest, None, outer)
            elif n.key in _PAIR_CONTROL or n.key == "limit":
                self.walk(n.val, path, outer)
            elif n.key and (_REF.match(n.key) or n.key in ("owner", "root")):
                self.walk(n.val, _pair_into(n.key, path, self.rit), outer)
            else:
                self.walk(n.val, None, outer)

    def check(self, conds, outer):
        for i, c in enumerate(conds):
            other = _pair_cmp_other(c)
            if other is None:
                continue
            o = _pair_ref(other, self.rit)
            kind = _ref_kind(other, "", self.ref_kinds, {})
            allowed = {"company": _pair_side("other", "f")[0], "movement": _pair_side("other", "m")[0],
                       "container": _pair_side("other", "c")[0]}.get(kind, _PAIR_ALL)
            for lim, lpath, as_false in outer:
                t, f = _pair_conj(lim, o, lpath, self.rit)
                allowed &= f if as_false else t
            allowed &= _pair_conj(conds[:i], o, None, self.rit)[0]
            if allowed & _PAIR_MIXED:
                mixed = " and ".join(f"a {_PAIR_NAMES[a]}'s line with a {_PAIR_NAMES[b]}"
                                     for a, b in sorted(allowed & _PAIR_MIXED))
                self.found.append(Finding(
                    "kind_pair", f"var:te_pa_l_actor = {other}", self.where, (self.rel, self.where),
                    f"{other} ({kind or 'not in the kind table'}) can be compared as {mixed}: test the line's kind and "
                    "the other side's together before the comparison (te_pa_ledger_add_replacing's OR: a line of each "
                    "kind with the other side of that kind, a firm's te_pa_is_ma = no and te_pa_is_ca = no)"))


def ledger_pair_findings(root, ref_kinds: dict, texts: dict | None = None) -> list:
    """Each comparison of a ledger line's actor (var:te_pa_l_actor) in a walk over te_pa_ledger or te_pa_ledger_view
    that can run with the line and the other side of different kinds is a Finding of kind "kind_pair" (#2321). The
    other side's kind is ref_kinds' (test_pa_actor_reach.py's kind table: "company", "movement", "container", or
    "either", any of the three, which anything the table lacks is taken to be), narrowed by the walk's limit before the
    comparison and the limits of the if, else_if and else blocks around the walk: te_pa_is_ma and te_pa_is_ca on the
    other side (inside its own scope block, or bare where the block's scope is that side), and te_pa_l_akind,
    te_pa_l_is_ma_value or a verb only one kind writes on the line. texts: {path relative to root: text} to read instead
    of the files (a test plants one)."""
    root = Path(root)
    if texts is None:
        texts = {}
        for folder in ("scripted_effects", "scripted_triggers", "script_values", "customizable_localization"):
            for p in sorted((root / "common" / folder).glob("*.txt")):
                texts[str(p.relative_to(root))] = p.read_text(encoding="utf-8-sig", errors="replace")
    found: list = []
    for rel, raw in sorted(texts.items()):
        if "te_pa_l_actor" not in raw:
            continue
        rit = "script_values" in rel                # a script value's root is its own scope
        for d in _nodes(_PARSER.parse_object(_PARSER.tokenize("{" + raw + "}"))[0]):
            if d.key and isinstance(d.val, list):
                _PairWalk(ref_kinds, d.key, rel, rit, found).walk(d.val, "", [])
    return list({f.key: f for f in found}.values())

# ---------------------------------------------------------------------------------------------------------------
# The kind table (S3's review; the chassis S4): a comparison of a reference that may hold a movement actor with one
# that holds a firm logs a script error at each evaluation where the two differ in type
# ---------------------------------------------------------------------------------------------------------------

KINDS = ("company", "movement", "container", "either")
_REF = re.compile(r"^(?:(?:scope|var|root|prev|this|owner)[\w:.]*|scope:\w+(?:\.[\w:]+)*)$")
# te_pa_rv_by_firm and te_pa_rv_by_org (organizations A2a): a holding's author's own kind (its te_pa_kind, read
# through ?= as a test of that scope), which a reader of te_pa_rv_<h>_by tests before comparing it with a firm or a
# movement.
_KIND_TOKENS = ("te_pa_is_ma", "te_pa_is_ca", "te_pa_l_akind", "te_pa_l_is_ma_value", "te_pa_rv_by_firm",
                "te_pa_rv_by_org")
_ROW_LISTS = {"te_pa_rows": "company", "te_pa_ma_rows": "movement", "te_pa_ca_rows": "container"}
# The kinds of the kind table a side's actor may be stored under.
_SIDE_KINDS = {"movement": ("movement", "either"), "container": ("container", "either")}


class _StoreReach(Reach):
    """A side's reach (the movement's, or the container's), recording each saved scope set while the actor is THIS and
    each variable given the actor as its value (THIS while the actor is THIS, or a saved scope that holds it): where an
    actor of the side's kind is stored."""

    def __init__(self, m: Model, side: str = "movement"):
        super().__init__(m, side)
        self.saved_actor: dict = {}          # saved scope -> first chain
        self.var_actor: dict = {}            # variable -> first chain
        self.firm_only: list = []            # refs a limit above has held to another kind (`X ?= { te_pa_is_ma = no }`)
        self.created = _created_scopes(m)

    def walk(self, nodes, scope, stack, args, chain, trig=False):
        if scope == self.actor:
            for n in nodes or []:
                if n.key in ("save_scope_as", "save_temporary_scope_as") and isinstance(n.val, str):
                    name = self.subst(n.val, args)
                    if name not in self.created:
                        self.saved_actor.setdefault(name, tuple(chain))
        limit = next((n for n in nodes or [] if n.key == "limit" and isinstance(n.val, list)), None)
        held = [c.key for c in (limit.val if limit else []) if c.key and isinstance(c.val, list) and c.op in ("=", "?=")
                and any(_gate_truth(g, self.side) is False for g in c.val)]
        self.firm_only += held
        try:
            return super().walk(nodes, scope, stack, args, chain, trig)
        finally:
            del self.firm_only[len(self.firm_only) - len(held):]

    def var(self, k, v, scope, stack, args, chain):
        if k == "set_variable" and isinstance(v, list):
            name = next((self.subst(c.val, args) for c in v if c.key == "name" and isinstance(c.val, str)), None)
            val = next((self.subst(c.val, args) for c in v if c.key == "value" and isinstance(c.val, str)), "")
            holds = (val.lower() == "this" and scope == self.actor) or (
                val.startswith("scope:") and "." not in val and val[6:] in self.saved_actor)
            if name and holds and val not in self.firm_only:
                self.var_actor.setdefault(name, tuple(chain))
        return super().var(k, v, scope, stack, args, chain)


def _created_scopes(m: Model) -> set:
    """Saved scopes a definition saves inside a create_* block: the thing created, never the actor."""
    out = set()

    def rec(nodes, inside):
        for n in nodes or []:
            if inside and n.key in ("save_scope_as", "save_temporary_scope_as") and isinstance(n.val, str):
                out.add(n.val)
            if isinstance(n.val, list):
                rec(n.val, inside or n.key in CREATES)
    for d in m.pa_defs:
        rec(d.node.block, False)
    return out


def actor_store_findings(m: Model, roots: dict, ref_kinds: dict, side: str = "movement") -> list:
    """Every saved scope and variable the side's path (the movement's from its roots, or the container's) stores its
    actor in is in the kind table as that kind ("movement", "container") or "either" (a Finding of kind "kind_table"
    where it is missing or says another), so a reference a slice opens to an actor is classed when it is opened; and
    every row of the table names a kind of KINDS."""
    r = walked(m, roots, side, _StoreReach)
    found = []
    for (kind, name), chain in sorted([(("scope", n), c) for n, c in r.saved_actor.items()]
                                      + [(("var", n), c) for n, c in r.var_actor.items()]):
        got = ref_kinds.get((kind, name))
        if got not in _SIDE_KINDS[side]:
            found.append(Finding("kind_table", f"{kind}:{name}", chain[-1] if chain else "?", chain,
                                 f"a {side} actor is stored here, and the kind table says {got or 'nothing'}"))
    for key, kind in ref_kinds.items():
        if kind not in KINDS:
            found.append(Finding("kind_table", f"{key[0]}:{key[1]}", "the table", (), f"no such kind: {kind}"))
    return found


def _ref_kind(word: str, this: str, ref_kinds: dict, ctx: dict) -> str:
    """The kind of a reference in a comparison: its last segment's row of the table (a list walk's context first),
    THIS's kind for this; "" for anything else (a state, a country, an unknown)."""
    if not isinstance(word, str) or not _REF.match(word):
        return ""
    last = word.split(".")[-1]
    if last.lower() == "this":
        return this
    if ":" not in last:
        return ""
    pre, name = last.split(":", 1)
    if pre not in ("scope", "var"):
        return ""
    return ctx.get((pre, name)) or ref_kinds.get((pre, name), "")


def _has_kind_test(node: Node) -> bool:
    def rec(n):
        if n.key and (n.key in _KIND_TOKENS or any(t in n.key for t in _KIND_TOKENS)):
            return True
        if isinstance(n.val, str):
            if any(t in n.val for t in _KIND_TOKENS):
                return True
            if n.key == "var:te_pa_l_verb" and n.val.isdigit() and verb_kind(int(n.val)) is not None:
                return True             # a verb only one kind writes (verb_kind: a firm's, a movement's, a container's)
        return isinstance(n.val, list) and any(rec(c) for c in n.val)
    return rec(node)


_SCOPE_KEEPERS = CONTROL | {"if", "else_if", "else", "limit", "AND", "OR", "NOT", "NOR", "NAND"}


def _compare_walk(nodes, this, tested, ctx, ref_kinds, d, found, chain):
    for n in nodes or []:
        if n.key and isinstance(n.val, str) and n.op in ("=", "?=") and _REF.match(n.key) and _REF.match(n.val):
            a, b = _ref_kind(n.key, this, ref_kinds, ctx), _ref_kind(n.val, this, ref_kinds, ctx)
            if a and b and a != b and not tested:
                found.append(Finding("kind_compare", f"{n.key} {n.op} {n.val}", d.name, chain,
                                     f"a reference that may hold a {a} compared with one that holds a {b}, with no "
                                     "test of the kind before it (te_pa_is_ma, te_pa_is_ca, te_pa_l_akind, "
                                     "te_pa_l_is_ma_value, or a verb only one kind writes)"))
        if isinstance(n.val, list):
            inner_ctx = ctx
            lname = next((c.val for c in n.val if c.key in ("variable", "list") and isinstance(c.val, str)), None)
            if n.key and n.key.endswith("_in_list") and lname in _ROW_LISTS:
                inner_ctx = {**ctx, ("var", "te_pa_r_firm"): _ROW_LISTS[lname]}
            keeps = n.key is None or n.key in _SCOPE_KEEPERS
            _compare_walk(n.val, this if keeps else "", tested, inner_ctx, ref_kinds, d, found, chain)
        if _has_kind_test(n):
            tested = True


def kind_compare_table_findings(m: Model, roots: dict, ref_kinds: dict, texts: dict | None = None,
                                side: str = "movement") -> list:
    """The kind table's comparison rule (S3's review; the chassis S4). Over the definitions the side's roots reach (the
    movement's, or the container's), and every Private Actors definition (and custom loc) that names a reference the
    table calls "either", "movement" or "container", a comparison (= or ?=) of two references of different kinds (an
    "either" with a "company", a "movement" or a "container", or two of those three) with no test of the kind before it
    in its block or an enclosing one is a Finding of kind "kind_compare". THIS is "either" in a shared definition the
    roots reach, "movement" in a movement actor's own, "container" in a container actor's own run in its scope,
    "company" in a firm's own; inside a block that changes scope it is unknown. A walk over te_pa_rows, te_pa_ma_rows or
    te_pa_ca_rows gives its rows' te_pa_r_firm that list's kind. texts: {path relative to the root: text} whose
    definitions are read instead of the mod's (a test plants one)."""
    r = walked(m, roots, side)
    either = {f"{k}:{n}" for (k, n), kind in ref_kinds.items() if kind in ("either", "movement", "container")}
    names_either = re.compile(rf"(?<![\w:])(?:{'|'.join(map(re.escape, sorted(either))) or '(?!)'})\b")
    found: list = []
    defs = m.pa_defs
    if texts is not None:
        defs = []
        for rel, text in texts.items():
            nodes = _nodes(_PARSER.parse_object(_PARSER.tokenize("{" + text + "}"))[0])
            for node in nodes:
                if node.key:
                    node.comment = ""
                    defs.append(Def(node.key, "effect", m.root / rel, node, False, True, m.root))
    for d in defs:
        if d.kind not in ("effect", "trigger", "value", "custom_loc", "sgui", "on_action"):
            continue
        reached = d.name in r.reached
        if not reached and not names_either.search(_flat(d.node)):
            continue
        if d.name.startswith(MA_PREFIXES):
            this = "movement"
        elif d.name.startswith(CA_PREFIXES):
            this = "container" if d.scopes == {CONTAINER} else ""
        elif reached:
            this = "either"
        elif d.scopes == {ACTOR}:
            this = "company"
        else:
            this = ""
        _compare_walk(d.node.block or [], this, False, {}, ref_kinds, d, found, (d.rel, d.name))
    return list({f.key: f for f in found}.values())


def allowed(findings: list, allowlist: dict) -> tuple:
    """(findings left, allowlist rows no finding used)."""
    left = [f for f in findings if f.key not in allowlist]
    used = {f.key for f in findings}
    return left, [k for k in allowlist if k not in used]


# ---------------------------------------------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------------------------------------------

def _classes_csv(m: Model, out):
    wr = csv.writer(out)
    wr.writerow(["name", "kind", "generated", "file", "scope", "scope_source", "class", "flags", "direct_reasons",
                 "via", "loc_reasons"])
    for d in sorted(m.pa_defs, key=lambda d: (d.rel, d.name)):
        wr.writerow([d.name, d.kind, "y" if d.generated else "n", d.rel, "|".join(sorted(d.scopes)) or "?",
                     d.scope_src or "none", d.cls, " ".join(sorted(d.flags)), "; ".join(sorted(d.direct)), d.via,
                     "; ".join(sorted(d.loc_reasons))[:300]])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--classes", action="store_true", help="write every definition's class as CSV to stdout")
    ap.add_argument("--mod", default=str(ROOT), help="the checkout to read (default: this one)")
    args = ap.parse_args(argv)
    if args.classes:
        _classes_csv(build(Path(args.mod), with_loc=True), sys.stdout)
        return 0
    import test_pa_actor_reach as t   # the tables are the test's: the roots, the walk table, the allowlist
    m = model(args.mod)
    findings = (reach_findings(m, t.MA_ROOTS) + check_walk_table(m, t.WALKS) + firm_side_findings(m)
                + text_findings(m, t.MA_ROOTS, t.MA_GUI_ROOTS) + gui_company_reads(m, t.MA_GUI_ROOTS)
                + ledger_compare_findings(m.root)
                + ledger_pair_findings(m.root, t.REF_KINDS)
                + record_field_findings(m, t.MA_ROOTS, *t.ma_field_lists())
                + actor_store_findings(m, t.MA_ROOTS, t.REF_KINDS)
                + kind_compare_table_findings(m, t.MA_ROOTS, t.REF_KINDS)
                # the container side (Phase 1's container host)
                + reach_findings(m, t.CA_ROOTS, "container") + enters_ca_findings(m)
                + text_findings(m, t.CA_ROOTS, t.CA_GUI_ROOTS, side="container")
                + gui_company_reads(m, t.CA_GUI_ROOTS)
                + actor_store_findings(m, t.CA_ROOTS, t.REF_KINDS, "container")
                + kind_compare_table_findings(m, t.CA_ROOTS, t.REF_KINDS, side="container"))
    allow = {**t.ALLOW, **t.TEXT_ALLOW, **t.KIND_ALLOW, **t.CA_ALLOW, **t.CA_TEXT_ALLOW}
    left, unused = allowed(findings, allow)
    for f in findings:
        print(("allowed  " if f.key in allow else "FINDING  ") + str(f))
    for k in unused:
        print("UNUSED allowlist row:", k)
    print(f"{len(left)} finding(s), {len(findings) - len(left)} allowed, {len(unused)} unused allowlist row(s)")
    return 1 if left or unused else 0


if __name__ == "__main__":
    raise SystemExit(main())
