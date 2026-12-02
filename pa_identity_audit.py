"""Audit of the organizations' identity bar (Private Actors; the organizations design § 13.4).

The owner, 2026-12-01: "is this action targeting the organization or the kind of people? If the former, it is okay
(even if tyrannical - it is good to have 'bad guys'), but let's avoid the latter except in mild or general forms."
Organizations' verbs may select by acceptance status; nothing may select by a named culture or religion.

It reads the organizations' script: every definition whose name starts `te_pa_org_`, `te_pa_osa_`, `te_pa_orgv_`,
`te_pa_ofv_` or `te_pa_ma_`, the generated `te_pa_gen_org_*` and `te_pa_gen_ma_*`, the organizations' events
(`te_pa_org.<n>`) and scripted GUIs (any of those prefixes), and every scripted effect, trigger, value and event
they reach, the mod's and vanilla's (vanilla's through the committed snapshot `vanilla_parsed/`, #2258): a call is
followed with its arguments put in for the callee's `$X$` names, an event an effect fires is followed, and a name still
built from a parameter is followed to every definition it can name. It fails on:

(a) a named identity anywhere in them: a `cu:` or `rel:` literal, in a quoted string too; a culture or religion key
    as a value or as a block's key (a `switch` case); a `$CULTURE$` or `$RELIGION$` parameter (any parameter whose
    name holds CULTURE or RELIGION, at a definition or a call); a culture or religion stored (a variable, a list or a
    saved scope) other than from the pop being iterated; and, wherever in the mod one of them is called, a call that
    hands it a culture or religion (a literal, a key, or a value read through a culture or religion link);
(b) in a state action (the `te_pa_osa_*` scripted GUIs and effects, a scripted GUI of any prefix above,
    `te_pa_org_ai_quarter`, `te_pa_org_ai_posture`, the organizations' events, and what they reach): any culture,
    religion, homeland or acceptance reading or argument at all (every engine trigger, effect and iterator whose name holds one, and every
    value read through a culture or religion link: no selecting states by their people's share or homeland either);
    `change_pop_culture`, `change_pop_religion`, `move_pop`, `move_partial_pop`, `kill_population*` or
    `create_mass_migration`; a change of a law of a group that acts by kind of people (`copy_laws` included, and a
    law the audit cannot read); or a modifier that acts by kind of people (below);
(c) in an organization's verb (the `te_pa_orgv_*` effects and what they reach), and in any other of their effects
    but a state action's: an identity argument to `add_radicals*`, `add_loyalists*`, `kill_population*`,
    `move_partial_pop` or `create_mass_migration` that is not the iterated pop's own (`culture` / `this.culture` in
    the pop's own scope, `prev.culture` one scope below it, or `scope:<s>.culture` for a scope saved on the pop), or
    outside a pop iterator whose limit tests `pop_acceptance` (or `state_cultural_acceptance` /
    `state_religious_acceptance`) against `te_pa_org_victim_line` or `te_pa_org_accepted_line` as one of its own
    conditions (never under a NOT, OR or NOR); and in a verb, a test of culture or religion against a bare saved
    scope or variable (any people at all; its own movement's, `scope:te_pa_org_mv.culture`, and the pop's are fine), `kill_population*`, `move_partial_pop` or
    `create_mass_migration` anywhere but inside such an iterator below `te_pa_org_victim_line`; a conversion or an
    identity's removal (`change_pop_culture`, `change_pop_religion`, `convert_population`, `remove_homeland`,
    `remove_primary_culture`, `set_state_religion`); a modifier that acts by kind of people (a verb's allowed selection
    is the iterator by acceptance, never a modifier by kind); a `te_pa_org_victim_line` above 40, a
    `te_pa_org_accepted_line` below 80, or either line not a plain number (each copy of it, where it is defined twice).

(d) A read of identity in a trigger or a value (the organization's own movement's homeland, its people's acceptance)
is allowed outside a state action: only the forms above fail.

**Vanilla's definitions** (#2258): a call of a vanilla scripted effect, trigger or script value is followed into the
snapshot with the same rules, carrying the call's arguments; a vanilla definition whose file the mod replaces (same
path) is not read, and one the mod also defines is read as a further copy. Vanilla's text cannot be changed, so a flag
there names the mod's call site (the mod's definition and line whose call left the mod) and the vanilla name it called.
It **fails closed** on a vanilla name the snapshot cannot resolve: an event the mod does not define (`trigger_event`,
`execute_event_option`: the snapshot holds no events), and a call built from a parameter that resolves to a name no
definition and no engine effect, trigger, iterator or link has (the engine's names from the committed summaries of its
docs, `docs/engine/effects_summary.txt`, `triggers_summary.txt`, `event_targets_summary.txt`).

**Modifiers** (#2258): for every `add_modifier` and `add_enactment_modifier` (every scope's, timed or not) reached from
a state action or an organization's verb, the static modifier's lines (the mod's `common/static_modifiers/`, vanilla's
through the snapshot) are read against the modifier types that act by kind of people (`acts_by_kind`); a name built
from a parameter is followed to every name it can be (the arguments of each call, or every static modifier its literal
part can name), and a name that names no static modifier fails closed. `add_culture_acceptance_modifier`,
`add_culture_standard_of_living_modifier`, `add_religion_standard_of_living_modifier` and `add_fervor_target_modifier`
act on a culture or religion by construction and fail there whatever they add. A call from anywhere in the mod that
hands a state action's or a verb's definition the name of a static modifier that acts by kind fails too.

No comment suppresses a flag (the design: `where=None`). `--strict` exits 1 on any flag. A token scan of `common/`
and `events/` that reads past a stray closing brace as the engine does; culture and religion keys from
`vanilla_parsed/` and the mod's own `common/cultures` and `common/religions`; the laws' groups from `vanilla_parsed/`
and the mod's `common/laws`; the engine's identity triggers, effects and iterators by name (any outside the mod's
`te_` names holding culture, religion, homeland, acceptance, discrimination or heritage). test_pa_identity_audit.py holds a fixture of each forbidden form and each allowed one, and every evasion its review
found.
"""
from __future__ import annotations

import bisect
import json
import os
import re
from dataclasses import dataclass, field

from audit_common import AuditResult as _AuditResult
from audit_common import cli_main, write_text

REPO = os.path.dirname(os.path.abspath(__file__))
ROOT_PREFIXES = ("te_pa_org_", "te_pa_osa_", "te_pa_orgv_", "te_pa_ofv_", "te_pa_ma_", "te_pa_gen_org_",
                 "te_pa_gen_ma_")
STATE_PREFIXES = ("te_pa_osa_",)
# The AI government's two state actions outside te_pa_osa_*: its quarter's action and its posture (te_pa_ma_turn's call,
# the counterpart of the page's posture buttons, te_pa_osa_posture_*_sgui).
STATE_NAMES = ("te_pa_org_ai_quarter", "te_pa_org_ai_posture")
VERB_PREFIXES = ("te_pa_orgv_",)
EVENT_PREFIX = "te_pa_org."
DEF_DIRS = {
    "common/scripted_effects": "effect",
    "common/scripted_triggers": "trigger",
    "common/script_values": "value",
    "common/scripted_guis": "sgui",
}
# The links and argument keys that name a kind of people.
IDENTITY_LINKS = {"culture", "religion", "cultures", "primary_culture", "primary_cultures", "state_religion",
                  "religions"}
IDENTITY_ARGS = {"culture", "religion", "pop_acceptance", "state_cultural_acceptance", "state_religious_acceptance",
                 "acceptance", "has_culture", "has_religion", "is_primary_culture_of", "has_pop_culture",
                 "has_pop_religion", "culture_is_discriminated_in", "religion_is_discriminated_in",
                 "is_culture_discriminated", "is_religion_discriminated", "has_discrimination_trait",
                 "has_discrimination_trait_group"}
ACCEPTANCE_TESTS = ("pop_acceptance", "state_cultural_acceptance", "state_religious_acceptance")
STATE_FORBIDDEN = ("change_pop_culture", "change_pop_religion", "move_pop", "move_partial_pop", "kill_population",
                   "create_mass_migration")
VERB_REMOVALS = ("kill_population", "move_partial_pop", "create_mass_migration")
VERB_ARG_EFFECTS = ("add_radicals", "add_loyalists")
# The engine's effects that change a law (effects.log): each names one law, `law_type:<law>`.
LAW_CHANGES = ("activate_law", "start_enactment", "enact_law", "deactivate_law")
# `copy_laws` copies another country's whole constitution, its citizenship and church-and-state laws among them.
LAW_COPIES = ("copy_laws",)
# The law groups whose laws act by kind of people, by hand: citizenship (each law's `acceptance_modifier` and its
# acceptance by heritage, language and homeland), church and state (acceptance by religion, who may convert) and
# slavery (its laws' `on_activate` enslaves discriminated pops, vanilla's `enslave_discriminated_farm_workers`, and the
# slave trade's premise is whom the law lets be enslaved). Every other group whose laws' `modifier` blocks hold a
# modifier type that acts by kind is added from the data (`law_tables`): on 1.15.3 and the mod, caste hegemony, the
# Edo social system, colonization and the mod's minority rights and language policy.
IDENTITY_LAW_GROUPS = ("lawgroup_citizenship", "lawgroup_church_and_state", "lawgroup_slavery")
STORE_EFFECTS = {"set_variable", "set_local_variable", "set_global_variable", "add_to_variable_list",
                 "add_to_local_variable_list", "add_to_global_variable_list", "add_to_temporary_list"}
SAVE_SCOPE = {"save_scope_as", "save_temporary_scope_as"}
POP_ITER = re.compile(r"^(every|random|ordered|any)_(scope_)?pops?(_in_state|_in_country)?$")
ITER = re.compile(r"^(every|random|ordered|any)_")
PARAM_IDENTITY = re.compile(r"(CULTURE|RELIGION)")
VICTIM_LINE_MAX = 40
ACCEPTED_LINE_MIN = 80
# (a) a culture or religion literal anywhere in a word, a quoted string or a dotted chain included
LITERAL = re.compile(r"(?<![A-Za-z0-9_])(cu|rel):[A-Za-z0-9_]")
# (b) an engine name that reads or acts on a kind of people (the summaries' triggers, effects and iterators)
IDENTITY_NAME = re.compile(r"(?<!agri)(?<!aqua)(?<!horti)(?<!silvi)cultur|religio|homeland|acceptance|discriminat|"
                           r"heritage")
IDENTITY_LINKS_ALL = IDENTITY_LINKS | {"mass_migration_culture"}
# (c) what an organization's verb may never do: change who people are
VERB_IDENTITY_CHANGES = ("change_pop_culture", "change_pop_religion", "convert_population", "remove_homeland",
                         "remove_primary_culture", "set_state_religion")
# (c) the tests that take a culture or religion: in a verb, one may compare only with its own movement's people or
# the iterated pop's (a link through culture or religion), never with a bare saved scope or variable, which may hold
# any people at all
CULTURE_ARG_TESTS = {"culture", "religion", "has_culture", "has_religion", "has_pop_culture", "has_pop_religion",
                     "is_homeland", "culture_percent_state", "culture_percent_country", "religion_percent_state",
                     "religion_percent_country", "state_cultural_acceptance", "state_religious_acceptance",
                     "is_state_religion", "has_homeland"}
# Blocks that do not change the scope (a pop iterator's own scope runs through them)
CONTROL_KEYS = {"if", "else_if", "else", "limit", "AND", "OR", "NOT", "NOR", "NAND", "while", "random_list",
                "random", "hidden_effect", "custom_tooltip", "custom_description", "trigger_if", "trigger_else_if",
                "trigger_else", "switch", "effect_tooltip", "show_as_tooltip"}
NEGATING = {"NOT", "OR", "NOR", "NAND"}
PARAM = re.compile(r"\$([A-Za-z0-9_]+)\$")
# Script words that are also a culture's key (the Min Chinese culture is `min`): never a switch's case
SCRIPT_WORDS = {"min", "max", "value", "add", "subtract", "multiply", "divide", "limit", "modifier", "trigger"}
# A name still built from a parameter is followed to every definition it can name when its literal part is this long
# (a bare `$DO$` names everything and is followed only where an argument resolves it).
PATTERN_MIN_LITERAL = 8
REACH_CONTEXTS_MAX = 400000

# --- vanilla's definitions through the snapshot (#2258) ---
# (lookup type in vanilla_parsed's manifest, the audit's kind, the directory its `file` is under)
VANILLA_LOOKUPS = (("Scripted Effects", "effect", "common/scripted_effects"),
                   ("Scripted Triggers", "trigger", "common/scripted_triggers"))
VANILLA_VALUES = ("common/script_values.json", "common/script_values")
# The engine's effects that run an event's script: the id's key in the block, or the bare value.
EVENT_CALLS = {"trigger_event": "id", "execute_event_option": "event"}
ENGINE_SUMMARIES = ("docs/engine/effects_summary.txt", "docs/engine/triggers_summary.txt",
                    "docs/engine/event_targets_summary.txt")

# --- modifiers (#2258) ---
# The effects that add a static modifier by `name` (every scope's add_modifier: country, state, building, interest
# group, character, institution, journal entry, movement, power bloc; timed by days/months/years or not).
MODIFIER_EFFECTS = ("add_modifier", "add_enactment_modifier")
# Taking one away is the same act the other way (a state action that removes a modifier raising a people's acceptance
# lowers it); a name no static modifier has removes nothing, so a removal never fails closed (old saves' cleanups
# remove retired modifiers).
REMOVE_MODIFIER_EFFECTS = ("remove_modifier", "remove_enactment_modifier")
# The effects that apply a modifier to one culture or religion: by kind whatever the modifier (effects.log: "Other
# than the required culture argument, this effect has the same syntax as add_modifier").
KIND_MODIFIER_EFFECTS = ("add_culture_acceptance_modifier", "add_culture_standard_of_living_modifier",
                         "add_religion_standard_of_living_modifier", "add_fervor_target_modifier")
# A modifier type acts by kind of people when its name holds one of these words (split at `_`):
KIND_TOKENS = frozenset({
    # by culture or religion: the `*_culture_*` and `*_religion_*` families (a culture's or a religion's acceptance,
    # standard of living, movement support; same-religion diplomacy and trade; a bloc forcing a culture or religion)
    "culture", "cultures", "cultural", "religion", "religions", "religious",
    # a people's standing: acceptance by heritage, language, homeland, primary culture, state religion, by status
    "acceptance", "discrimination", "discriminated",
    # changing who people are
    "assimilation", "conversion",
    # a people's land and heritage (non-homeland mortality, homeland creation and removal)
    "homeland", "homelands", "heritage",
    # the minorities' movements and violence against them; imposing a bloc's citizenship law
    "minority", "minorities", "citizenship",
    # hereditary castes (lawgroup_caste_hegemony's strata, by birth)
    "caste", "brahmins", "kshatriyas", "vaishyas", "shudras", "dalit",
})
# ... or one of the acceptance statuses (wages, votes, birth rate, radicalism, jobs by status; `full_acceptance` and
# `cultural_erasure` are caught by their words above) ...
KIND_STATUSES = ("violent_hostility", "open_prejudice", "second_rate_citizen")
# ... or begins with the Edo hereditary strata's or a culture's fervor (the national awakening of one culture) ...
KIND_PREFIXES = ("country_strata_", "country_fervor_target_")
# ... or is one culture's or religion's standard of living (`state_<culture or religion>_standard_of_living_add`),
# or support for one people's nationalist movement.
KIND_SOL = re.compile(r"^state_(.+)_standard_of_living_add$")
KIND_NATIONALIST = re.compile(r"pop_support_movement_.+_nationalist_")
# A law's enactment chance or speed acts by kind exactly when the law does (its group, `law_tables`), whatever words
# its name holds (`law_ministry_of_culture`'s does not; `law_multicultural`'s does).
KIND_ENACTMENT = re.compile(r"^country_enactment_(?:success_chance|speed)_(law_.+)_(?:add|mult)$")
# General although their names hold one of the words: none acts on a people.
GENERAL_PREFIXES = (
    "power_bloc_invite_acceptance_",  # a country's acceptance of an invitation to a power bloc: diplomacy
    "country_institution_",           # an institution's cost and investment ceiling (its own effects are its own)
)
GENERAL_TYPES = frozenset({
    # the mod's Cultural Hegemony: a country's soft power abroad, no people singled out
    "country_cultural_hegemony_art_mult", "country_cultural_program_max_funding_add", "country_cultural_pull_add",
    "country_cultural_pull_mult", "country_gm_monument_cultural_pull_mult",
    "country_rlit_cultural_prestige_add",  # prestige from a country's literature
    # the mod's subjugation channels: a country's leverage over a subject country, by channel
    "country_subjugation_cultural_strength_add", "country_subjugation_religious_strength_add",
    "country_te_budget_expense_culture_add",  # a budget line
    "state_war_support_monthly_add_religion",  # war support from the Devout's clout, paid by every state
    # the mod's culture merge: related cultures joining one national identity, no people singled out or ranked (the
    # owner, 2026-11-07, scoping culture merges: merging into a shared identity is not targeting)
    "country_culture_merge_speed_mult",
})
# Not a line of the modifier: its icon and the engine's display keys.
MODIFIER_NON_LINES = {"icon", "name", "desc", "hidden", "decaying"}

_TOKEN_RE = re.compile(r'"[^"\n]*"|[{}]|\?=|[<>!=]=?|[^\s{}<>!=?"]+')
_OPS = {"=", "?=", "<", ">", "<=", ">=", "!="}


@dataclass
class Node:
    key: str | None
    op: str | None
    value: object  # str or list[Node]
    line: int


@dataclass
class Flag:
    file: str
    line: int
    rule: str  # a, b or c and its form; v_ for a vanilla name, m_ for a modifier, that cannot be read
    definition: str
    message: str
    exemption: dict | None = None


@dataclass(frozen=True)
class Site:
    """Where a chain of calls leaves the mod for vanilla: the mod's definition, its file and line, and the vanilla name
    it calls. A flag in vanilla's text is put here, since vanilla's text cannot be changed."""
    definition: str
    file: str
    line: int
    callee: str


@dataclass
class AuditResult(_AuditResult):
    flags: list[Flag] = field(default_factory=list)
    definitions_read: int = 0
    roots: int = 0
    vanilla_read: int = 0
    modifiers_read: int = 0
    law_groups: dict = field(default_factory=dict)

    @property
    def unreviewed(self) -> list[Flag]:
        """Every flag: the audit takes no suppression comment."""
        return list(self.flags)

    @property
    def exemptions(self) -> list[Flag]:
        return []


def _tokens(text: str) -> list[tuple[str, int]]:
    out = []
    for n, raw in enumerate(text.splitlines(), 1):
        content = re.sub(r'"[^"\n]*"', lambda m: m.group(0).replace("#", "\0"), raw)
        idx = content.find("#")
        if idx >= 0:
            content = content[:idx]
        content = content.replace("\0", "#")
        out.extend((tok, n) for tok in _TOKEN_RE.findall(content))
    return out


def parse(text: str) -> list[Node]:
    """The file's top-level nodes. A stray closing brace at the top level is passed over, as the engine reads past it,
    so no definition after one is hidden from the audit."""
    toks = _tokens(text.lstrip("﻿"))
    pos = 0

    def block() -> list[Node]:
        nonlocal pos
        nodes: list[Node] = []
        while pos < len(toks):
            tok, line = toks[pos]
            if tok == "}":
                pos += 1
                return nodes
            if tok == "{":
                pos += 1
                nodes.append(Node(None, None, block(), line))
                continue
            if pos + 1 < len(toks) and toks[pos + 1][0] in _OPS:
                op = toks[pos + 1][0]
                pos += 2
                if pos < len(toks) and toks[pos][0] == "{":
                    pos += 1
                    nodes.append(Node(tok, op, block(), line))
                elif pos < len(toks):
                    nodes.append(Node(tok, op, toks[pos][0], line))
                    pos += 1
                continue
            nodes.append(Node(None, None, tok, line))
            pos += 1
        return nodes

    top: list[Node] = []
    while pos < len(toks):
        top.extend(block())
    return top


def walk(nodes, ancestors=()):
    """Every node under `nodes`, with the chain of blocks above it."""
    for n in nodes:
        yield n, ancestors
        if isinstance(n.value, list):
            yield from walk(n.value, ancestors + (n,))


def _words(nodes) -> set[str]:
    out = set()
    for n, _ in walk(nodes):
        if n.key:
            out.add(n.key)
        if isinstance(n.value, str):
            out.add(n.value)
    return out


def _keys_from_json(path: str) -> set[str]:
    try:
        with open(path, encoding="utf-8") as fh:
            return set(json.load(fh))
    except (OSError, ValueError):
        return set()


def _top_keys(mod_path: str, sub: str) -> dict[str, list[Node]]:
    out = {}
    root = os.path.join(mod_path, sub)
    if not os.path.isdir(root):
        return out
    for base, _dirs, files in os.walk(root):
        for fname in sorted(files):
            if fname.endswith(".txt"):
                with open(os.path.join(base, fname), encoding="utf-8-sig", errors="replace") as fh:
                    for n in parse(fh.read()):
                        if n.key and isinstance(n.value, list):
                            out[n.key] = n.value
    return out


def _top_nodes(mod_path: str, sub: str) -> list[Node]:
    """Every top-level block of every file under `sub`, its name with any `INJECT:`/`REPLACE:` prefix removed, each
    copy kept."""
    out: list[Node] = []
    root = os.path.join(mod_path, sub)
    if not os.path.isdir(root):
        return out
    for base, dirs, files in os.walk(root):
        dirs.sort()
        for fname in sorted(files):
            if fname.endswith(".txt"):
                with open(os.path.join(base, fname), encoding="utf-8-sig", errors="replace") as fh:
                    for n in parse(fh.read()):
                        if n.key and isinstance(n.value, list):
                            out.append(Node(MERGE_PREFIX.sub("", n.key), n.op, n.value, n.line))
    return out


def identity_keys(mod_path: str, vanilla_dir: str) -> set[str]:
    keys = _keys_from_json(os.path.join(vanilla_dir, "common", "cultures.json"))
    keys |= _keys_from_json(os.path.join(vanilla_dir, "common", "religions.json"))
    keys |= set(_top_keys(mod_path, "common/cultures")) | set(_top_keys(mod_path, "common/religions"))
    return keys


def acts_by_kind(name: str, keys: set[str], laws: set[str] = frozenset()) -> str | None:
    """Why a modifier type acts by kind of people (a word, a status, a family), or None when it is general. `keys` are
    the culture and religion keys, `laws` the laws of the groups that act by kind (`law_tables`)."""
    m = KIND_ENACTMENT.match(name)
    if m:
        return f"the enactment of {m.group(1)}" if m.group(1) in laws else None
    if name in GENERAL_TYPES or name.startswith(GENERAL_PREFIXES):
        return None
    hit = sorted(set(name.split("_")) & KIND_TOKENS)
    if hit:
        return hit[0]
    for status in KIND_STATUSES:
        if status in name:
            return status
    for prefix in KIND_PREFIXES:
        if name.startswith(prefix):
            return prefix.rstrip("_")
    m = KIND_SOL.match(name)
    if m and m.group(1) in keys:
        return f"the standard of living of {m.group(1)}"
    if KIND_NATIONALIST.search(name):
        return "a people's nationalist movement"
    return None


def _modifier_lines(nodes) -> list[str]:
    return [n.key for n in nodes if n.key and n.key not in MODIFIER_NON_LINES]


def law_tables(mod_path: str, vanilla_dir: str, keys: set[str]) -> tuple[set[str], dict[str, str]]:
    """(the laws of every group that acts by kind, {group: why}): the hand list's groups, and every group one of whose
    laws' `modifier` block holds a modifier type that acts by kind (vanilla's laws and the mod's, an `INJECT:` into a
    vanilla law included)."""
    group_of: dict[str, str] = {}
    lines_of: dict[str, list[str]] = {}
    try:
        with open(os.path.join(vanilla_dir, "common", "laws.json"), encoding="utf-8") as fh:
            for name, (_op, body) in json.load(fh).items():
                if not isinstance(body, dict):
                    continue
                group = body.get("group")
                if group:
                    group_of[name] = group[1]
                mod = body.get("modifier")
                if mod and isinstance(mod[1], dict):
                    lines_of.setdefault(name, []).extend(k for k in mod[1] if k not in MODIFIER_NON_LINES)
    except (OSError, ValueError):
        pass
    for node in _top_nodes(mod_path, "common/laws"):
        for c in node.value:
            if c.key == "group" and isinstance(c.value, str):
                group_of[node.key] = c.value
            if c.key == "modifier" and isinstance(c.value, list):
                lines_of.setdefault(node.key, []).extend(_modifier_lines(c.value))
    groups = {g: "by hand" for g in IDENTITY_LAW_GROUPS}
    for law, lines in sorted(lines_of.items()):
        group = group_of.get(law)
        if not group or group in groups:
            continue
        kinds = [ln for ln in lines if acts_by_kind(ln, keys)]
        if kinds:
            groups[group] = f"{law}: {kinds[0]}"
    laws = {law for law, g in group_of.items() if g in groups}
    return laws, groups


MERGE_PREFIX = re.compile(r"^(?:TRY_)?(?:INJECT|REPLACE)(?:_OR_CREATE)?:")


def load_definitions(mod_path: str) -> dict[str, tuple[str, str, Node]]:
    """name -> (kind, file, node) for the mod's scripted effects, triggers, values, scripted GUIs and events. A name
    defined more than once (a second copy, or an `INJECT:`/`REPLACE:` of it) keeps each further copy as `name#2`,
    `name#3`, ..., which the reach visits with the name and the checks read, so no copy goes unread whichever one the
    engine keeps."""
    defs: dict[str, tuple[str, str, Node]] = {}
    for sub, kind in list(DEF_DIRS.items()) + [("events", "event")]:
        root = os.path.join(mod_path, sub)
        if not os.path.isdir(root):
            continue
        for base, dirs, files in os.walk(root):
            dirs.sort()
            for fname in sorted(files):
                if not fname.endswith(".txt"):
                    continue
                path = os.path.join(base, fname)
                rel = os.path.relpath(path, mod_path)
                with open(path, encoding="utf-8-sig", errors="replace") as fh:
                    for n in parse(fh.read()):
                        if n.key and (isinstance(n.value, list) or kind == "value") and n.key != "namespace":
                            name = MERGE_PREFIX.sub("", n.key)
                            key, k = name, 1
                            while key in defs:
                                k += 1
                                key = f"{name}#{k}"
                            defs[key] = (kind, rel, n)
    return defs


# --- vanilla through the snapshot -------------------------------------------------------------------------------------

def _vnodes(value) -> list[Node] | str:
    """A snapshot value (vanilla_parsed's decoded parse: `(op, value)` tuples, a repeated key's list of them, a list of
    bare items or blocks) as the audit's nodes. The snapshot keeps no line numbers: every node's line is 0."""
    if isinstance(value, dict):
        out: list[Node] = []
        for k, v in value.items():
            if isinstance(v, tuple):
                out.append(Node(k, v[0], _vnodes(v[1]), 0))
            elif isinstance(v, list) and v and all(isinstance(x, tuple) for x in v):
                out.extend(Node(k, x[0], _vnodes(x[1]), 0) for x in v)
            else:
                out.append(Node(k, "=", _vnodes(v), 0))
        return out
    if isinstance(value, list):
        out = []
        for x in value:
            if isinstance(x, dict) and len(x) == 1:
                out.extend(_vnodes(x))  # a keyed entry of a mixed list, as written
            elif isinstance(x, (dict, list)):
                out.append(Node(None, None, _vnodes(x), 0))
            else:
                out.append(Node(None, None, str(x), 0))
        return out
    return str(value)


def _stamp(paths) -> tuple:
    out = []
    for p in paths:
        try:
            st = os.stat(p)
            out.append((p, st.st_mtime_ns, st.st_size))
        except OSError:
            out.append((p, None, None))
    return tuple(out)


_VANILLA_CACHE: dict = {}


def load_vanilla_definitions(vanilla_dir: str) -> list[tuple[str, str, str, Node]]:
    """[(name, kind, file, node)] for vanilla's scripted effects, scripted triggers and script values, from the
    snapshot; `file` is the definition's path under the game's root (`common/scripted_effects/<file>`), or the
    directory for a script value (the snapshot keeps no file for one). Cached by the snapshot files' stamps."""
    import vanilla_parsed

    manifest = vanilla_parsed.read_manifest(vanilla_dir) or {}
    files = [os.path.join(vanilla_dir, info["file"]) for info in (manifest.get("lookup_types") or {}).values()]
    files.append(os.path.join(vanilla_dir, VANILLA_VALUES[0]))
    key = (os.path.abspath(vanilla_dir), _stamp(files))
    if key in _VANILLA_CACHE:
        return _VANILLA_CACHE[key]
    out: list[tuple[str, str, str, Node]] = []
    for etype, kind, sub in VANILLA_LOOKUPS:
        for name, entry in (vanilla_parsed.load_lookup(etype, vanilla_dir, manifest=manifest) or {}).items():
            body = entry["body"]
            op, val = body if isinstance(body, tuple) else ("=", body)
            out.append((name, kind, f"{sub}/{entry['file']}", Node(name, op, _vnodes(val), 0)))
    try:
        with open(os.path.join(vanilla_dir, VANILLA_VALUES[0]), encoding="utf-8") as fh:
            values = vanilla_parsed.decode(json.load(fh))
    except (OSError, ValueError):
        values = {}
    for name, body in values.items():
        op, val = body if isinstance(body, tuple) else ("=", body)
        node = Node(name, op, _vnodes(val), 0)
        out.append((name, "value", VANILLA_VALUES[1], node))
    _VANILLA_CACHE.clear()
    _VANILLA_CACHE[key] = out
    return out


def merge_vanilla(defs: dict, mod_path: str, vanilla_dir: str) -> set[str]:
    """Add vanilla's definitions to `defs` (a name the mod also defines as a further copy, `name#k`), leaving out those
    of a file the mod replaces (the same path under the mod). Returns the keys added."""
    added: set[str] = set()
    for name, kind, rel, node in load_vanilla_definitions(vanilla_dir):
        if rel.endswith(".txt") and os.path.exists(os.path.join(mod_path, rel)):
            continue
        key, k = name, 1
        while key in defs:
            k += 1
            key = f"{name}#{k}"
        defs[key] = (kind, "vanilla:" + rel, node)
        added.add(key)
    return added


_ENGINE_CACHE: dict = {}


def engine_names(repo: str = REPO) -> set[str]:
    """The engine's effects, triggers, iterators and links, from the committed summaries of its docs."""
    paths = [os.path.join(repo, p) for p in ENGINE_SUMMARIES]
    key = _stamp(paths)
    if key not in _ENGINE_CACHE:
        names: set[str] = set()
        for p in paths:
            try:
                with open(p, encoding="utf-8") as fh:
                    for line in fh:
                        parts = line.split("|")
                        if len(parts) > 2 and not line.startswith("#"):
                            names.add(parts[1].strip())
            except OSError:
                pass
        _ENGINE_CACHE.clear()
        _ENGINE_CACHE[key] = names
    return _ENGINE_CACHE[key]


# --- static modifiers ---------------------------------------------------------------------------------------------------

_STATIC_CACHE: dict = {}


def load_static_modifiers(mod_path: str, vanilla_dir: str) -> dict[str, list[tuple[str, list[str]]]]:
    """name -> [(source, the modifier's lines)] for every copy of a static modifier: the mod's
    `common/static_modifiers/` (an `INJECT:`/`REPLACE:` a copy of its own) and vanilla's through the snapshot."""
    out: dict[str, list[tuple[str, list[str]]]] = {}
    for node in _top_nodes(mod_path, "common/static_modifiers"):
        out.setdefault(node.key, []).append(("common/static_modifiers", _modifier_lines(node.value)))
    path = os.path.join(vanilla_dir, "common", "modifiers.json")
    key = _stamp([path])
    if key not in _STATIC_CACHE:
        try:
            with open(path, encoding="utf-8") as fh:
                raw = json.load(fh)
        except (OSError, ValueError):
            raw = {}
        table = {}
        for name, body in raw.items():
            val = body[1] if isinstance(body, list) and len(body) == 2 else body
            if isinstance(val, dict):
                table[name] = [k for k in val if k not in MODIFIER_NON_LINES]
        _STATIC_CACHE.clear()
        _STATIC_CACHE[key] = table
    for name, lines in _STATIC_CACHE[key].items():
        out.setdefault(name, []).append(("vanilla:common/static_modifiers", lines))
    return out


def _copies(defs, name: str):
    k = 2
    while f"{name}#{k}" in defs:
        yield f"{name}#{k}"
        k += 1


def _is_root(name: str, kind: str) -> bool:
    name = name.split("#")[0]
    if kind == "event":
        return name.startswith(EVENT_PREFIX)
    return name.startswith(ROOT_PREFIXES)


def _is_state_root(name: str, kind: str) -> bool:
    name = name.split("#")[0]
    if kind == "event":
        return name.startswith(EVENT_PREFIX)
    # A scripted GUI is a player's button: every one among the organizations' is a state action, whatever its prefix.
    if kind == "sgui" and name.startswith(ROOT_PREFIXES):
        return True
    return name.startswith(STATE_PREFIXES) or name in STATE_NAMES


def _subst(word: str, args: dict) -> str:
    return PARAM.sub(lambda m: args.get(m.group(1), m.group(0)), word) if "$" in word else word


def _pattern(word: str):
    """A regex for the names a word still built from a parameter can name, or None when its literal part is too short
    to say (a bare `$DO$`)."""
    literal = PARAM.sub("", word)
    if len(literal) < PATTERN_MIN_LITERAL or word.startswith("$"):
        return None
    parts = PARAM.split(word)
    rx = "".join(re.escape(p) if i % 2 == 0 else "[A-Za-z0-9_]+" for i, p in enumerate(parts))
    return re.compile(rf"^{rx}$")


def _matching(word: str, sorted_names: list[str], rx) -> list[str]:
    """The names `rx` matches, searched only among those that start with the word's literal head."""
    head = word.split("$", 1)[0]
    lo = bisect.bisect_left(sorted_names, head)
    out = []
    for name in sorted_names[lo:]:
        if not name.startswith(head):
            break
        if rx.match(name):
            out.append(name)
    return out


@dataclass
class Reach:
    """What a set of roots reaches: `names` every definition (the mod's and vanilla's keys), `contexts` each
    (definition, its arguments, the site where its chain left the mod or None), `unresolved` the vanilla names the
    walk could not follow, as (where, message) with `where` (definition, file, line)."""
    names: set = field(default_factory=set)
    contexts: set = field(default_factory=set)
    unresolved: list = field(default_factory=list)


def _event_ids(n: Node) -> list[str]:
    arg = EVENT_CALLS.get(n.key or "")
    if arg is None:
        return []
    if isinstance(n.value, str):
        return [n.value]
    return [c.value for c in n.value if c.key == arg and isinstance(c.value, str)]


def reach(defs, roots, *, vanilla: set[str] = frozenset(), patterns: dict | None = None,
          engine: set[str] | None = None, seeds=(), into: Reach | None = None) -> Reach:
    """Every definition the roots reach. A call is followed with its arguments put in for the callee's `$X$` names
    (so a dispatch through a parameter, `$DO$ = { ... }`, reaches what it names); an event an effect fires is followed;
    a name still built from a parameter no argument resolves is followed to every definition it can name. A call into
    vanilla (a key in `vanilla`) carries the site where it left the mod down its chain. An event the mod does not
    define, and a call built from a parameter that resolves to no definition and no engine name (`engine`), cannot be
    followed: each is returned in `unresolved`. `seeds` are further (definition, arguments) to start from (a call
    from outside the reach, with its arguments), walked on into `into` where given."""
    callable_names = {n for n, (k, _f, _d) in defs.items() if k in ("effect", "trigger", "value", "event")}
    sorted_callable = sorted(callable_names)
    events = {n.split("#")[0] for n, (k, _f, _d) in defs.items() if k == "event"}
    patterns = {} if patterns is None else patterns
    out = into if into is not None else Reach()
    todo = [(r, (), None) for r in roots] + [(c, args, None) for name, args in seeds
                                            for c in [name, *_copies(defs, name)]]
    seen_unresolved: set = set(out.unresolved)

    def follow(target: str, call_args, cur: str, rel: str, line: int, site):
        for c in [target, *_copies(defs, target)]:
            # a mod's definition is read at its own lines, whoever calls it; a vanilla one carries the site where
            # its chain left the mod
            s = None if c not in vanilla else (site or Site(cur.split("#")[0], rel, line, target))
            if (c, call_args, s) not in out.contexts:
                todo.append((c, call_args, s))

    def unresolved(cur: str, rel: str, line: int, site, msg: str):
        where = (site.definition, site.file, site.line) if site else (cur, rel, line)
        if site:
            msg = f"through vanilla `{site.callee}`" + (f" (in `{cur.split('#')[0]}`)" if cur.split("#")[0] !=
                                                        site.callee else "") + f": {msg}"
        if (where, msg) not in seen_unresolved:
            seen_unresolved.add((where, msg))
            out.unresolved.append((where, msg))

    while todo and len(out.contexts) < REACH_CONTEXTS_MAX:
        name, args, site = todo.pop()
        if (name, args, site) in out.contexts or name not in defs:
            continue
        out.contexts.add((name, args, site))
        out.names.add(name)
        argd = dict(args)
        _kind, rel, node = defs[name]
        body = node.value
        nodes = body if isinstance(body, list) else [Node("value", "=", body, node.line)]
        for n, _anc in walk(nodes):
            for ev in _event_ids(n):
                ev2 = _subst(ev, argd)
                if "$" not in ev2 and ev2 not in events:
                    unresolved(name, rel, n.line, site,
                               f"fires `{ev2}`, an event the mod does not define: the snapshot holds no events, so "
                               "what it does cannot be read")
            for w, is_key in ((n.key, True), (n.value if isinstance(n.value, str) else None, False)):
                if not w:
                    continue
                w2 = _subst(w, argd)
                if "$" not in w2:
                    if w2 in callable_names:
                        call_args = ()
                        if is_key and isinstance(n.value, list):
                            call_args = tuple(sorted((c.key, _subst(c.value, argd)) for c in n.value
                                                     if c.key and isinstance(c.value, str)))
                        follow(w2, call_args, name, rel, n.line, site)
                    elif (engine is not None and "$" in w and is_key and w2 not in engine
                          and w2 not in CONTROL_KEYS and not w2.isupper() and not re.search(r"[:.@]", w2)
                          and not w2.lstrip("-").replace(".", "").isdigit()
                          and (isinstance(n.value, list) or n.value in ("yes", "no"))):
                        unresolved(name, rel, n.line, site,
                                   f"calls `{w2}` (`{w}` with its arguments), which no definition of the mod or "
                                   "vanilla and no engine effect, trigger, iterator or link has")
                    continue
                if w2 not in patterns:
                    rx = _pattern(w2)
                    patterns[w2] = _matching(w2, sorted_callable, rx) if rx else []
                for c in patterns[w2]:
                    follow(c, (), name, rel, n.line, site)
    return out


def _value_text(n: Node) -> list[str]:
    if isinstance(n.value, str):
        return [n.value]
    return [c.value for c in n.value if isinstance(c.value, str) and c.key in ("value", "target", None)]


def _has_identity_link(word: str) -> bool:
    return any(seg.split(":")[-1] in IDENTITY_LINKS_ALL for seg in word.split("."))


def _limit_of(n: Node) -> list[Node]:
    if isinstance(n.value, list):
        for c in n.value:
            if c.key == "limit" and isinstance(c.value, list):
                return c.value
    return []


def _conjuncts(nodes):
    """A limit's own conditions: its direct children and what an AND holds, never under a NOT, OR, NOR or NAND (an
    acceptance test there does not select by acceptance)."""
    for c in nodes:
        if c.key == "AND" and isinstance(c.value, list):
            yield from _conjuncts(c.value)
        elif c.key not in NEGATING:
            yield c


def _acceptance_iter(ancestors, below_victim_only: bool):
    """The nearest ancestor pop iterator whose limit tests acceptance against the organizations' named lines as one of
    its own conditions; None when there is none."""
    for a in reversed(ancestors):
        if not (a.key and POP_ITER.match(a.key)):
            continue
        for c in _conjuncts(_limit_of(a)):
            if c.key in ACCEPTANCE_TESTS and isinstance(c.value, str):
                if below_victim_only:
                    if c.value == "te_pa_org_victim_line" and c.op in ("<", "<="):
                        return a
                elif c.value in ("te_pa_org_victim_line", "te_pa_org_accepted_line"):
                    return a
        return None
    return None


def _own_identity(ancestors, it: Node, value: str) -> bool:
    """Whether an identity argument is the iterated pop's own: `culture` / `this.culture` in the pop's own scope,
    `prev.culture` one scope below it, or `scope:<s>.culture` for a scope saved on the pop itself."""
    if not isinstance(value, str) or it not in ancestors:
        return False
    below = ancestors[ancestors.index(it) + 1:]
    depth = sum(1 for a in below if a.key not in CONTROL_KEYS and not (a.key or "").isdigit())
    link = value.split(".")[-1]
    if link not in ("culture", "religion"):
        return False
    head = value[: -len(link)].rstrip(".")
    if head in ("", "this") and depth == 0:
        return True
    if head == "prev" and depth == 1:
        return True
    if head.startswith("scope:") and "." not in head:
        saved = head.removeprefix("scope:")
        return any(c.key in SAVE_SCOPE and c.value == saved for c in it.value if isinstance(c, Node)) or any(
            c.key in CONTROL_KEYS and isinstance(c.value, list)
            and any(x.key in SAVE_SCOPE and x.value == saved for x, _ in walk(c.value)) for c in it.value)
    return False


def _law_of(value) -> str | None:
    """The law an effect names (`law_type:<law>`), or None when it names one only through a scope or a variable."""
    if not isinstance(value, str):
        return None
    if value.startswith("law_type:"):
        return value.removeprefix("law_type:")
    if re.fullmatch(r"law_[A-Za-z0-9_]+", value):
        return value
    return None


def check_definition(name: str, kind: str, rel: str, node: Node, keys: set[str], laws: set[str], *,
                     state: bool, verb: bool) -> list[Flag]:
    flags: list[Flag] = []

    def flag(n: Node, rule: str, msg: str):
        flags.append(Flag(rel, n.line, rule, name, msg))

    for n, anc in walk(node.value):
        words = [w for w in (n.key, n.value if isinstance(n.value, str) else None) if w]
        # (a) named identities
        for w in words:
            if LITERAL.search(w):
                flag(n, "a_literal", f"a named culture or religion, `{w}`")
            if "$" in w and PARAM_IDENTITY.search(w):
                flag(n, "a_param", f"a culture or religion parameter, `{w}`")
        if n.key and n.key.isupper() and PARAM_IDENTITY.search(n.key):
            flag(n, "a_param", f"a culture or religion passed as a parameter, `{n.key}`")
        if isinstance(n.value, str) and n.value in keys:
            flag(n, "a_key", f"a culture or religion key as a value, `{n.key} = {n.value}`")
        if n.key in keys and isinstance(n.value, list) and n.key not in SCRIPT_WORDS:
            flag(n, "a_key", f"a culture or religion key as a block's key (a switch's case), `{n.key}`")
        in_pop = any(a.key and POP_ITER.match(a.key) for a in anc)
        if n.key in STORE_EFFECTS and not in_pop:
            if any(_has_identity_link(w) for w in _value_text(n)):
                flag(n, "a_stored", f"a culture or religion stored with `{n.key}`")
        if n.key in SAVE_SCOPE and not in_pop and anc:
            holder = anc[-1].key or ""
            if holder in IDENTITY_LINKS or _has_identity_link(holder) or "culture" in holder or "religion" in holder \
                    or LITERAL.search(holder):
                flag(n, "a_stored", f"a culture or religion saved as a scope inside `{holder}`")
        # (b) a state action: no reading of or argument by a kind of people at all
        if state:
            if n.key in IDENTITY_ARGS or (n.key and IDENTITY_NAME.search(n.key) and not n.key.startswith("te_")):
                flag(n, "b_arg", f"a culture, religion, homeland or acceptance reading in a state action, `{n.key}`")
            elif isinstance(n.value, str) and _has_identity_link(n.value):
                flag(n, "b_arg", f"a value read through a culture or religion link in a state action, "
                                 f"`{n.key} = {n.value}`")
            if n.key and n.key.startswith(STATE_FORBIDDEN):
                flag(n, "b_effect", f"`{n.key}` in a state action: it acts on a kind of people, not the organization")
            if n.key in LAW_CHANGES:
                law = _law_of(n.value)
                if law is None:
                    flag(n, "b_law", f"`{n.key}` in a state action names a law the audit cannot read "
                                     f"(`{n.value if isinstance(n.value, str) else '{ ... }'}`)")
                elif law in laws:
                    flag(n, "b_law", f"a state action changes `{law}`, a law of a group that acts by kind of people")
            if n.key in LAW_COPIES:
                flag(n, "b_law", f"`{n.key}` in a state action: it copies another country's laws, its citizenship "
                                 "and church-and-state laws among them")
        # (c) an identity argument to an effect on pops: in a verb, and in any other effect the organizations' script
        # reaches (§ 13.4 (d) allows a read of identity in a trigger or a value; an effect stores only the slot key);
        # a state action's is (b)'s
        if not state and n.key and n.key.startswith(VERB_ARG_EFFECTS + VERB_REMOVALS) and isinstance(n.value, list):
            it = _acceptance_iter(anc, below_victim_only=False)
            for c in [c for c in n.value if c.key in ("culture", "religion")]:
                if not (it is not None and _own_identity(anc, it, c.value)):
                    flag(c, "c_arg", f"`{n.key}` with an identity argument outside an iterator over pops by "
                                     "acceptance against te_pa_org_victim_line or te_pa_org_accepted_line, or "
                                     "not the iterated pop's own")
        # (c) an organization's verb
        if verb:
            if n.key and n.key.startswith(VERB_REMOVALS) and _acceptance_iter(anc, below_victim_only=True) is None:
                flag(n, "c_removal", f"`{n.key}` in a verb outside an iterator over pops below te_pa_org_victim_line")
            if n.key in CULTURE_ARG_TESTS:
                for v in _value_text(n):
                    if v.startswith(("scope:", "var:", "global_var:", "local_var:")) and "." not in v:
                        flag(n, "c_select", f"`{n.key} = {v}` in a verb: it selects by a people held in a saved "
                                            "scope or a variable, not its own movement's or the iterated pop's")
            if n.key in VERB_IDENTITY_CHANGES:
                flag(n, "c_change", f"`{n.key}` in a verb: an organization does not change who people are")
    return flags


def _modifier_calls(node: Node) -> list[tuple[Node, str | None]]:
    """Each modifier the definition adds or removes: (the effect's node, the modifier's name as written, or None where
    the effect names none)."""
    out = []
    body = node.value if isinstance(node.value, list) else []
    for n, _anc in walk(body):
        if n.key in MODIFIER_EFFECTS or n.key in KIND_MODIFIER_EFFECTS or n.key in REMOVE_MODIFIER_EFFECTS:
            if isinstance(n.value, str):
                out.append((n, n.value))
            else:
                names = [c.value for c in n.value if c.key == "name" and isinstance(c.value, str)]
                if names:
                    out.extend((n, v) for v in names)
                else:
                    out.append((n, None))
    return out


def check_modifiers(defs, runs: dict, vanilla: set[str], statics: dict, keys: set[str], laws: set[str]) -> \
        tuple[list[Flag], set[str]]:
    """(b) and (c): every modifier a state action or a verb adds or removes, read line by line. `runs` maps "b" (the
    state actions' reach) and "c" (the verbs') to their `Reach`. Returns the flags and the static modifiers read."""
    flags: list[Flag] = []
    read: set[str] = set()
    sorted_statics = sorted(statics)
    calls_cache: dict = {}
    for rule, run in runs.items():
        who = "a state action" if rule == "b" else "a verb"
        # the parameters some context of a definition gives a name without a parameter in it
        bound: dict[str, set[str]] = {}
        for name, args, _site in run.contexts:
            bound.setdefault(name, set()).update(k for k, v in args if "$" not in v)
        for name, args, site in sorted(run.contexts, key=lambda c: (c[0], c[1], str(c[2]))):
            if name not in calls_cache:
                calls_cache[name] = _modifier_calls(defs[name][2])
            if not calls_cache[name]:
                continue
            _kind, rel, _node = defs[name]
            argd = dict(args)
            base = name.split("#")[0]

            def put(n: Node, msg: str, form: str):
                # b_modifier / c_modifier: a line by kind; m_unresolved: a name the audit cannot read
                code = f"{rule}_modifier" if form == "modifier" else "m_unresolved"
                if site:
                    within = f" (in `{base}`)" if base != site.callee else ""
                    flags.append(Flag(site.file, site.line, code, site.definition,
                                      f"through vanilla `{site.callee}`{within}: {msg}"))
                else:
                    flags.append(Flag(rel, n.line, code, base, msg))

            for n, written in calls_cache[name]:
                if n.key in KIND_MODIFIER_EFFECTS:
                    put(n, f"`{n.key}` in {who}: it applies a modifier to one culture or religion", "modifier")
                if written is None:
                    continue
                # a removal is read the same way, but a name it cannot read removes nothing: it never fails closed
                removal = n.key in REMOVE_MODIFIER_EFFECTS
                word = _subst(written, argd)
                if "$" not in word:
                    candidates = [word] if word in statics else []
                    if not candidates:
                        if not removal:
                            put(n, f"`{n.key}` of `{word}` in {who}: no static modifier of the mod or vanilla has "
                                   "that name, so what it does cannot be read", "unresolved")
                        continue
                else:
                    if set(PARAM.findall(word)) & bound.get(name, set()):
                        # this context leaves the name open, and another context of the same definition gives it:
                        # that context reads it
                        continue
                    literal = PARAM.sub("", word)
                    if not literal:
                        if not removal:
                            put(n, f"`{n.key}` of `{word}` in {who}: a name built from a parameter alone, which no "
                                   "caller the audit reads gives, could be any modifier", "unresolved")
                        continue
                    parts = PARAM.split(word)
                    rx = re.compile("^" + "".join(re.escape(p) if i % 2 == 0 else "[A-Za-z0-9_]+"
                                                  for i, p in enumerate(parts)) + "$")
                    candidates = _matching(word, sorted_statics, rx)
                    if not candidates:
                        if not removal:
                            put(n, f"`{n.key}` of `{word}` in {who}: the name can be no static modifier of the mod "
                                   "or vanilla, so what it does cannot be read", "unresolved")
                        continue
                for mod_name in candidates:
                    read.add(mod_name)
                    for source, lines in statics[mod_name]:
                        for line in lines:
                            why = acts_by_kind(line, keys, laws)
                            if why:
                                shown = mod_name if mod_name == word else f"{mod_name}` (`{word}`"
                                put(n, f"`{n.key}` of `{shown}` in {who} ({source}): its line `{line}` acts by kind "
                                       f"of people ({why})", "modifier")
    return flags, read


def other_files(mod_path: str) -> list[tuple[str, list[Node]]]:
    """[(file, its top-level nodes)] for every file under `common/` and `events/` outside the definitions' directories
    that names one of the organizations' definitions (`te_pa_`): the on-actions, journal entries, buttons and the
    rest, where a call of one of them can sit."""
    out = []
    read_dirs = tuple(os.path.join(mod_path, d) for d in list(DEF_DIRS) + ["events"])
    for sub in ("common", "events"):
        for base, dirs, names in os.walk(os.path.join(mod_path, sub)):
            dirs.sort()
            if base.startswith(read_dirs):
                continue
            for fname in sorted(names):
                if not fname.endswith(".txt"):
                    continue
                path = os.path.join(base, fname)
                with open(path, encoding="utf-8-sig", errors="replace") as fh:
                    text = fh.read()
                if "te_pa_" in text:
                    out.append((os.path.relpath(path, mod_path), parse(text)))
    return out


def call_index(defs, vanilla: set[str], others) -> list[tuple[str, tuple, str | None]]:
    """[(callee, its arguments, the calling definition or None for a file outside the definitions)] for every call
    with arguments of one of the mod's definitions, anywhere in the mod (`others`: `other_files`)."""
    callable_names = {n for n, (k, _f, _d) in defs.items() if k in ("effect", "trigger", "value") and n not in vanilla}
    out = []

    def scan(tops, caller):
        for top in tops:
            for n, _anc in walk(top.value if isinstance(top.value, list) else []):
                if n.key in callable_names and isinstance(n.value, list):
                    args = tuple(sorted((c.key, c.value) for c in n.value if c.key and isinstance(c.value, str)))
                    if args:
                        out.append((n.key, args, caller))

    for key, (_kind, _rel, node) in defs.items():
        if key not in vanilla:
            scan([node], key)
    for _rel, tops in others:
        scan(tops, None)
    return out


def outside_calls(index, roots: set[str], names: set[str]) -> set:
    """{(definition, its arguments)} for every call with arguments of one of a reach's `roots` from a mod definition
    outside what it reached (`names`) or from a file outside the definitions: what the reach walks on from, so a name
    handed in from outside (an on-action's to a state action, `te_pa_osa_*`, or a general effect's to one) is followed
    as one handed in from inside is. Only a root's calls: a helper the roots reach is called from elsewhere on that
    caller's own business (a general effect's call of a dispatcher a state action also uses is not a state action, and
    the firms' calls of a shared helper are not the organizations')."""
    return {(callee, args) for callee, args, caller in index if callee in roots and caller not in names}


def check_calls(defs, reached: set[str], keys: set[str], mod_path: str, *, vanilla: set[str] = frozenset(),
                others=None) -> list[Flag]:
    """(a) at every call of one of the organizations' definitions, wherever it is in the mod (an event, a journal
    entry, an on-action, a button the audit does not otherwise read): an argument that is a culture or religion
    literal, key or link."""
    flags: list[Flag] = []

    def scan(rel: str, tops) -> None:
        for top in tops:
            # the definition's own body, not the definition: a call sits inside one
            for n, _anc in walk(top.value if isinstance(top.value, list) else []):
                if n.key in reached and isinstance(n.value, list):
                    for c in n.value:
                        v = c.value if isinstance(c.value, str) else None
                        if v and (LITERAL.search(v) or v in keys or _has_identity_link(v)):
                            flags.append(Flag(rel, c.line, "a_call", top.key or "",
                                              f"a call of `{n.key}` hands it a culture or religion, `{c.key} = {v}`"))

    for key, (_kind, rel, node) in defs.items():
        if key not in vanilla:
            scan(rel, [node])
    for rel, tops in other_files(mod_path) if others is None else others:
        scan(rel, tops)
    return flags


def _number(node: Node) -> float | None:
    """A line's figure when it is a plain number (`N`, or a block holding `value = N` and nothing else); None when it
    is computed, since its bound cannot then be read."""
    kids = node.value if isinstance(node.value, list) else []
    if len(kids) == 1 and kids[0].key == "value" and isinstance(kids[0].value, str):
        try:
            return float(kids[0].value)
        except ValueError:
            return None
    return None


def _through(site: Site, name: str, vrel: str, flag: Flag) -> Flag:
    """A flag found in vanilla's text, put at the mod's call site."""
    base = name.split("#")[0]
    within = f", in `{base}`" if base != site.callee else ""
    return Flag(site.file, site.line, flag.rule, site.definition,
                f"through vanilla `{site.callee}` ({vrel.removeprefix('vanilla:')}{within}): {flag.message}")


def audit(mod_state=None, mod_path: str | None = None, vanilla_dir: str | None = None) -> AuditResult:
    if mod_path is None:
        from path_constants import mod_path as _default
        mod_path = _default
    if vanilla_dir is None:
        vanilla_dir = os.path.join(REPO, "vanilla_parsed")
    defs = load_definitions(mod_path)
    vanilla = merge_vanilla(defs, mod_path, vanilla_dir)
    keys = identity_keys(mod_path, vanilla_dir)
    laws, law_groups = law_tables(mod_path, vanilla_dir, keys)
    statics = load_static_modifiers(mod_path, vanilla_dir)
    engine = engine_names()
    roots = [n for n, (k, _f, _d) in defs.items() if n not in vanilla and _is_root(n, k)]
    state_roots = [n for n, (k, _f, _d) in defs.items() if n not in vanilla and _is_state_root(n, k)]
    verb_roots = [n for n, (k, _f, _d) in defs.items()
                  if n not in vanilla and k != "event" and n.startswith(VERB_PREFIXES)]
    patterns: dict = {}
    runs = {}
    others = other_files(mod_path)
    index = call_index(defs, vanilla, others)
    for label, rs in (("all", roots), ("b", state_roots), ("c", verb_roots)):
        run = runs[label] = reach(defs, rs, vanilla=vanilla, patterns=patterns, engine=engine)
        # a root event or scripted GUI is read even when nothing calls it
        for r in rs:
            if defs[r][0] in ("event", "sgui"):
                run.names.add(r)
                run.contexts.add((r, (), None))
        # walk on from every call of one of its roots made from outside it, with that call's arguments
        done: set = set()
        root_set = {r.split("#")[0] for r in rs}
        for _round in range(4):
            seeds = outside_calls(index, root_set, run.names) - done
            if not seeds:
                break
            done |= seeds
            reach(defs, (), vanilla=vanilla, patterns=patterns, engine=engine, seeds=seeds, into=run)
    reached = {n for n in runs["all"].names if n not in vanilla}
    state_reached = {n for n in runs["b"].names if n not in vanilla}
    verb_reached = {n for n in runs["c"].names if n not in vanilla}
    result = AuditResult(roots=len(roots), law_groups=law_groups)
    for name in sorted(reached | state_reached | verb_reached):
        kind, rel, node = defs[name]
        result.definitions_read += 1
        if not isinstance(node.value, list):
            node = Node(node.key, node.op, [Node("value", "=", node.value, node.line)], node.line)
        result.flags.extend(check_definition(name, kind, rel, node, keys, laws, state=name in state_reached,
                                             verb=name in verb_reached))
    # vanilla's definitions: the same rules, each flag at the mod's call site
    pairs: dict = {}
    for label, run in runs.items():
        for name, _args, site in run.contexts:
            if name in vanilla and site is not None:
                pairs.setdefault((name, site), set()).add(label)
    result.vanilla_read = len({name for name, _site in pairs})
    checked: dict = {}
    for (name, site), labels in sorted(pairs.items(), key=lambda p: (p[0][0], str(p[0][1]))):
        state, verb = "b" in labels, "c" in labels
        if (name, state, verb) not in checked:
            kind, vrel, node = defs[name]
            if not isinstance(node.value, list):
                node = Node(node.key, node.op, [Node("value", "=", node.value, node.line)], node.line)
            checked[(name, state, verb)] = check_definition(name, kind, vrel, node, keys, laws, state=state,
                                                            verb=verb)
        for f in checked[(name, state, verb)]:
            result.flags.append(_through(site, name, defs[name][1], f))
    # what cannot be followed into vanilla fails closed
    for run in runs.values():
        for (definition, rel, line), msg in run.unresolved:
            result.flags.append(Flag(rel, line, "v_unresolved", definition.split("#")[0], msg))
    # (b) and (c): what every modifier a state action or a verb adds does
    mod_flags, read = check_modifiers(defs, {"b": runs["b"], "c": runs["c"]}, vanilla, statics, keys, laws)
    result.flags.extend(mod_flags)
    result.modifiers_read = len(read)
    # (c) the lines' sizes, wherever they are defined
    for line_name, bound, worse in (("te_pa_org_victim_line", VICTIM_LINE_MAX, "above"),
                                    ("te_pa_org_accepted_line", ACCEPTED_LINE_MIN, "below")):
        copies = [n for n in [line_name, *_copies(defs, line_name)] if n not in vanilla] if line_name in defs else []
        for name in copies:
            kind, rel, node = defs[name]
            v = node.value if isinstance(node.value, str) else None
            figure = _number(node) if v is None else None
            try:
                figure = float(v) if v is not None else figure
            except ValueError:
                figure = None
            if figure is None:
                result.flags.append(Flag(rel, node.line, "c_line", name,
                                         f"`{line_name}` is not a plain number, so its bound cannot be read"))
            elif (worse == "above" and figure > bound) or (worse == "below" and figure < bound):
                result.flags.append(Flag(rel, node.line, "c_line", name,
                                         f"`{line_name}` is {figure:g}, {worse} {bound}"))
    # (a) every call of one of the organizations' own definitions, wherever it is
    result.flags.extend(check_calls(defs, {r for r in roots if defs[r][0] != "event"}, keys, mod_path,
                                    vanilla=vanilla, others=others))
    unique = {(f.file, f.line, f.rule, f.definition, f.message): f for f in result.flags}
    result.flags = sorted(unique.values(), key=lambda f: (f.file, f.line, f.rule, f.message))
    return result


def kind_modifier_types(mod_path: str, vanilla_dir: str, repo: str = REPO) -> dict[str, str]:
    """{modifier type: why} for every modifier type the engine, vanilla or the mod defines that acts by kind of people
    (the engine's from the committed summary of its docs' `modifiers.log`, vanilla's `common/modifier_type_definitions`
    through the snapshot, the mod's own)."""
    names: set[str] = set()
    try:
        with open(os.path.join(repo, "docs", "engine", "modifiers_summary.txt"), encoding="utf-8") as fh:
            names |= {line.split("|")[1] for line in fh if line.count("|") >= 2 and not line.startswith("#")}
    except OSError:
        pass
    names |= _keys_from_json(os.path.join(vanilla_dir, "common", "modifier_types.json"))
    names |= {n.key for n in _top_nodes(mod_path, "common/modifier_type_definitions")}
    keys = identity_keys(mod_path, vanilla_dir)
    laws, _groups = law_tables(mod_path, vanilla_dir, keys)
    out = {}
    for name in sorted(names):
        why = acts_by_kind(name, keys, laws)
        if why:
            out[name] = why
    return out


def render(result: AuditResult) -> str:
    head = ("pa_identity_audit: Organizations' verbs may select by acceptance status; nothing may select by a named "
            "culture or religion.")
    coverage = (f"{result.definitions_read} definitions read from {result.roots} roots, {result.vanilla_read} of "
                f"vanilla's, {result.modifiers_read} static modifiers")
    if not result.flags:
        return f"{head} No flag ({coverage})."
    lines = [f"{head} {len(result.flags)} flag(s) ({coverage}); no comment suppresses one (the organizations design "
             "§ 13.4):"]
    for f in result.flags:
        lines.append(f"  {f.file}:{f.line}: [{f.rule}] {f.definition}: {f.message}")
    return "\n".join(lines)


def render_report(result: AuditResult) -> str:
    out = ["# The organizations' identity bar (pa_identity_audit)", "",
           "Generated by `pa_identity_audit.py` on every reload; do not edit by hand. Organizations' verbs may select "
           "by acceptance status; nothing may select by a named culture or religion (the organizations design "
           "§ 13.4). No comment suppresses a flag.", "", "## Flags", ""]
    if not result.flags:
        out += ["_None._", ""]
    for f in result.flags:
        out.append(f"- `{f.file}` — `{f.definition}` — [{f.rule}] {f.message}")
    out += ["", "## Coverage", "", f"- roots: {result.roots}", f"- definitions read: {result.definitions_read}",
            f"- vanilla definitions reached: {result.vanilla_read}",
            f"- static modifiers read (added by a state action or a verb): {result.modifiers_read}",
            f"- flags: {len(result.flags)}", "", "## Law groups that act by kind of people", ""]
    for group, why in sorted(result.law_groups.items()):
        out.append(f"- `{group}`: {why}")
    out.append("")
    return "\n".join(out)


def regenerate(mod_state=None) -> dict:
    """POST_LOAD_AUDITS hook: run the audit and write the report."""
    from path_constants import mod_path
    result = audit(mod_state, mod_path=mod_path)
    write_text(os.path.join(mod_path, "docs", "engine", "pa_identity_report.md"), render_report(result))
    return {"roots": result.roots, "definitions_read": result.definitions_read, "vanilla_read": result.vanilla_read,
            "modifiers_read": result.modifiers_read, "total_flags": len(result.flags),
            "unreviewed": len(result.flags), "exempted": 0}


def main(argv: list[str] | None = None) -> int:
    """Print the flags; `--strict` exits 1 on any."""
    from path_constants import mod_path
    return cli_main(lambda args: audit(mod_path=mod_path), lambda result, args: render(result),
                    argv=argv, description=__doc__.splitlines()[0],
                    strict_help="CI mode: exit 1 on any flag (none can be suppressed).")


if __name__ == "__main__":
    raise SystemExit(main())
