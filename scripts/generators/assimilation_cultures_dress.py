"""The hybrid cultures' dress: vanilla's clothes triggers restated so a hybrid dresses like its host's culture.

Owner, 2026-12-04: "It seems odd that hybrid cultures dress like their ethnic heritage rather than the culture
they assimilated into (e.g. Greek South Asian dress like Indians)". A portrait's clothes, headgear and accessories
are picked by vanilla's portrait modifiers (``gfx/portraits/portrait_modifiers/01_*.txt``), mostly through the
scripted triggers of ``common/scripted_triggers/00_clothes_triggers.txt`` (``indian_clothes_pop_trigger``:
``culture = { has_discrimination_trait_group = heritage_group_south_asian }``). A hybrid keeps its heritage group,
so it passed its heritage's tests.

The rule: **in every clothes trigger, a hybrid answers each test of a culture as its language's reference culture
would** (``assimilation_cultures_config.Language.names_from``: Greek for ``hc_greek_south_asian``, the culture its
names and graphics already come from). Every other culture answers as in vanilla.

``gen_assimilation_cultures`` writes ``common/scripted_triggers/00_a_te_hybrid_dress_triggers.txt`` through
``render``:

* ``te_hcg_is_hybrid`` (culture scope): the culture is one of the hybrids. Nine of the ten heritage traits are the
  hybrids' own (``heritage_hc_<group>``); the African hybrids share vanilla's ``heritage_african_diaspora`` with
  Afro-American and four more, so behind that trait they are named (``cu:hc_<language>_african ?= this``).
* A bare copy of each vanilla clothes trigger whose answer changes for some hybrid, rebuilt from the committed
  snapshot (``vanilla_parsed/lookup/scripted_triggers.json``) with each such test rewritten (``rewrite_site``):

  - ``culture = { <tests> }``, a block of static culture tests (traits, trait groups, culture identity):
    ``culture = { OR = { AND = { <tests> te_hcg_is_hybrid = no } AND = { te_hcg_is_hybrid = yes
    OR = { has_discrimination_trait = language_<l> ... } } } }``, the languages being those whose reference
    culture passes the tests. Only a block whose answer differs for some hybrid is rewritten.
    ``te_hcg_is_hybrid = no`` is left out where no hybrid passes the tests as itself (a vanilla heritage trait,
    which no hybrid has), and the hybrid branch is left out where no reference culture passes them.
  - ``culture = cu:X``, ``has_culture = cu:X``, ``has_pop_culture = X`` where X is some language's reference
    culture: ``OR = { <the test> culture = { te_hcg_is_hybrid = yes has_discrimination_trait = language_<l> } }``.
    A hybrid is never X, so the first branch is vanilla's test unchanged.

  Language tests need no rewrite: a hybrid speaks its reference culture's language. Religion tests are left as
  they are: a pop keeps its religion when it changes culture.

The file sorts before vanilla's ``00_clothes_triggers.txt``, and the first bare definition of a scripted trigger
wins (scripting_best_practices.md § Load Order, fact 3): the engine keeps this copy and logs one ``Duplicated key
<trigger> will not be created from file: common/scripted_triggers/00_clothes_triggers.txt`` line per trigger at
load (``docs/audits/mod_known_noise.md``). ``VANILLA_PIN`` records each restated trigger's vanilla body, and
``test_assimilation_cultures_dress.py`` fails when the snapshot moves away from it, so a patch that edits a clothes
trigger is read before the copy follows it.

What stays heritage-dressed: the tests the portrait modifier files make inline, outside any trigger (a child's
outfit, some character outfits and headgear; docs/systems/mod_systems/assimilation_cultures.md § Dress). Those
files are 30,000 lines that the mod would have to restate whole.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import assimilation_cultures_config as cfg
import culture_merges_config as cm_cfg

DRESS_OUT = Path("common/scripted_triggers/00_a_te_hybrid_dress_triggers.txt")
VANILLA_FILE = "00_clothes_triggers.txt"
SNAPSHOT_DIR = Path("vanilla_parsed")
IS_HYBRID = "te_hcg_is_hybrid"
AFRICAN_DIASPORA = "heritage_african_diaspora"

# The culture-scope blocks the rewrite reads, and the pop- or character-scope tests of one culture.
BLOCK_SITE_KEYS = frozenset({"culture"})
IDENTITY_SITE_KEYS = frozenset({"culture", "has_culture", "has_pop_culture"})
LOGIC_KEYS = frozenset({"OR", "AND", "NOT", "NOR", "NAND"})
SCOPE_OPS = frozenset({"=", "?="})

# Vanilla's body of each trigger the copy restates, as a hash of its snapshot form (``body_hash``), at the game
# version the copy was last read against. test_assimilation_cultures_dress.py fails when the snapshot moves away
# from it. After a patch: read what vanilla changed in each trigger it names, check the rewrite still says what it
# should (the generated file, regenerated), then set this to what the test prints.
VANILLA_PIN: dict = {
    "game_version": "1.15.3",
    "triggers": {
        "native_american_clothes_trigger": "5bdbdfcb56dfd7f4",
        "native_north_american_clothes_trigger": "d47a578ae570a089",
        "chinese_imperial_clothes_trigger": "bdc114633b6a4874",
        "chinese_manchu_queue_hairstyle_character_trigger": "1f8be8f7d3d65a55",
        "chinese_manchu_queue_hairstyle_pops_trigger": "f47beda820ea3db4",
        "chinese_court_clothes_trigger": "b7db214a7eea5fff",
        "chinese_court_clothes_pop_trigger": "c4f1a6ebf32ba219",
        "african_clothes_trigger": "ee98eb48cf94af09",
        "arabic_military_fez_pop_trigger": "7d46fcf9a32fb2ce",
        "arabic_clothes_trigger": "d25276f43ba5c180",
        "ethiopian_clothes_trigger": "c7bad556b262aa21",
        "european_clothes_trigger": "aa7771adb7d04442",
        "indian_clothes_trigger": "7290ac87bb1316a4",
        "siamese_clothes_trigger": "8df808815038101b",
        "east_asian_clothes_pop_trigger": "4e3065b61bbdbadc",
        "central_asian_clothes_pop_trigger": "010ca621e0524416",
        "european_clothes_pop_trigger": "d11f3158773d1102",
        "arabic_clothes_pop_trigger": "9bb3f44723b5fb7a",
        "indigenous_oceanic_clothes_trigger": "10cc51e6d3f168b4",
        "circumpolar_clothes_pop_trigger": "7b902b8d1e68b2de",
        "african_clothes_pop_trigger": "38104a8c677a4843",
        "native_american_clothes_pop_trigger": "89d82e46e5156749",
        "south_east_asia_clothes_pop_trigger": "7770daded46bebd7",
        "south_american_clothes_character_trigger": "ac17c1c916099bba",
        "south_american_clothes_pop_trigger": "72d0ef2fd583067f",
        "integrated_south_american_natives_pop_trigger": "1b4f0c1760ce288c",
        "japanese_clothes_pop_trigger": "4d9ca61aa25b6df6",
        "japanese_clothes_trigger": "0fd18d2e38896227",
        "indian_clothes_pop_trigger": "2db40b3328eb16fa",
        "nordic_clothes_pop_trigger": "7dc1f4715ac5de01",
        "korean_clothes_pop_trigger": "46cbaee6db1bb326",
        "korean_clothes_trigger": "3fcf140ba35f47e8",
        "common_child_outfit_trigger": "cc66d9135f6d8079",
    },
}


class UnknownCultureTest(ValueError):
    """A culture block holds a test the static reader does not know, so the rewrite can't say how a hybrid
    answers it. Teach ``culture_test`` the test (if it reads only the culture's definition) or leave the trigger
    out."""


# ---------------------------------------------------------------------------
# Script as nodes, in the snapshot's order
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Node:
    key: str
    op: str
    value: object  # a str, or a tuple of Nodes for a block, or a tuple of bare strs ("{ a b }")


def _pairs(value) -> list[tuple[str, object]]:
    """A snapshot value as (op, value) pairs: a key written once is one ``(op, value)`` tuple, a repeated key a
    list of them."""
    if isinstance(value, tuple) and len(value) == 2 and isinstance(value[0], str):
        return [value]
    if isinstance(value, list) and value and all(isinstance(v, tuple) and len(v) == 2 for v in value):
        return list(value)
    raise ValueError(f"not a snapshot value: {value!r}")


def nodes_of(block: dict) -> tuple[Node, ...]:
    """A snapshot block (key -> value) as nodes. A repeated key's values sit together, at its first place."""
    out = []
    for key, value in block.items():
        for op, inner in _pairs(value):
            out.append(Node(key, op, _value_of(inner)))
    return tuple(out)


def _value_of(inner):
    if isinstance(inner, dict):
        return nodes_of(inner)
    if isinstance(inner, list):
        if all(isinstance(v, str) for v in inner):
            return tuple(inner)
        raise ValueError(f"a list the renderer does not know: {inner!r}")
    if isinstance(inner, str):
        return inner
    raise ValueError(f"a value the renderer does not know: {inner!r}")


def render_nodes(nodes, depth: int = 1) -> list[str]:
    """Paradox script, a line a test, tab-indented."""
    pad = "\t" * depth
    lines = []
    for node in nodes:
        if isinstance(node.value, str):
            lines.append(f"{pad}{node.key} {node.op} {node.value}")
        elif not node.value:
            lines.append(f"{pad}{node.key} {node.op} {{ }}")
        elif all(isinstance(v, str) for v in node.value):
            lines.append(f"{pad}{node.key} {node.op} {{ {' '.join(node.value)} }}")
        else:
            lines.append(f"{pad}{node.key} {node.op} {{")
            lines += render_nodes(node.value, depth + 1)
            lines.append(f"{pad}}}")
    return lines


def to_snapshot(nodes) -> dict:
    """Nodes back to the snapshot's form (what the mod's parser makes of the rendered text)."""
    out: dict = {}
    for node in nodes:
        value = node.value
        if isinstance(value, tuple) and value and all(isinstance(v, Node) for v in value):
            value = to_snapshot(value)
        elif isinstance(value, tuple):
            value = list(value) if value else {}
        pair = (node.op, value)
        if node.key not in out:
            out[node.key] = pair
        elif isinstance(out[node.key], list):
            out[node.key].append(pair)
        else:
            out[node.key] = [out[node.key], pair]
    return out


def body_hash(body) -> str:
    """A snapshot body's fingerprint, for ``VANILLA_PIN``."""
    import vanilla_parsed

    text = json.dumps(vanilla_parsed.encode(body), separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def load_vanilla_triggers(root: Path) -> dict:
    """{name: {"file", "body"}} for every trigger of vanilla's clothes file, in its order, from the snapshot."""
    import vanilla_parsed

    table = vanilla_parsed.load_lookup("Scripted Triggers", str(root / SNAPSHOT_DIR))
    if table is None:
        raise FileNotFoundError(f"no scripted trigger table in the snapshot at {root / SNAPSHOT_DIR}")
    found = {name: entry for name, entry in table.items() if entry["file"] == VANILLA_FILE}
    if not found:
        raise ValueError(f"the snapshot has no trigger from {VANILLA_FILE}: did vanilla move its clothes triggers?")
    return found


# ---------------------------------------------------------------------------
# What a culture's definition answers
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Facts:
    culture: str
    traits: frozenset
    groups: frozenset
    hybrid: bool = False


def facts_of_culture(culture: str, bodies: dict, trait_groups: dict) -> Facts:
    """A vanilla or merge culture's traits (heritage, language, traditions) and their groups."""
    body = bodies[culture]
    traits = set()
    for field in ("heritage", "language"):
        value = cm_cfg.unwrap(body.get(field))
        if isinstance(value, str):
            traits.add(value)
    traditions = cm_cfg.unwrap(body.get("traditions"))
    if isinstance(traditions, (list, tuple)):
        traits.update(t for t in traditions if isinstance(t, str))
    groups = {trait_groups[t] for t in traits if t in trait_groups}
    return Facts(culture, frozenset(traits), frozenset(groups))


def facts_of_hybrid(pair: cfg.Pair, trait_groups: dict) -> Facts:
    language = cfg.LANGUAGE_PREFIX + pair.language.key
    traits = frozenset({pair.group.heritage, language})
    groups = frozenset({cfg.GROUP_PREFIX + pair.group.key, trait_groups[language]})
    return Facts(pair.culture, traits, groups, hybrid=True)


def _culture_of(ref: str) -> str | None:
    return ref[3:] if ref.startswith("cu:") else None


def culture_test(nodes, facts: Facts) -> bool:
    """What a culture-scope block answers for a culture, read from its definition alone (an AND of the nodes).
    ``te_hcg_is_hybrid`` reads ``facts.hybrid``.

    Raises UnknownCultureTest for anything but trait, trait-group and identity tests and the logic around them.
    """
    return all(_one(node, facts) for node in nodes)


def _logic(node: Node, results: list[bool]) -> bool:
    if node.key == "NOT" and len(results) != 1:
        raise UnknownCultureTest(f"a NOT of {len(results)} tests (scripting_best_practices.md: write NOR or NAND)")
    return {"OR": any(results), "AND": all(results), "NOT": not all(results),
            "NOR": not any(results), "NAND": not all(results)}[node.key]


def _one(node: Node, facts: Facts) -> bool:
    key, op, value = node.key, node.op, node.value
    if key in LOGIC_KEYS and isinstance(value, tuple):
        return _logic(node, [_one(child, facts) for child in value])
    if op == "=" and isinstance(value, str):
        if key == "has_discrimination_trait":
            return value in facts.traits
        if key == "has_discrimination_trait_group":
            return value in facts.groups
        if key == IS_HYBRID and value in ("yes", "no"):
            return facts.hybrid == (value == "yes")
    if op in SCOPE_OPS and isinstance(value, str):
        if key == "this" and _culture_of(value):
            return facts.culture == _culture_of(value)
        if value == "this" and _culture_of(key):
            return facts.culture == _culture_of(key)
    raise UnknownCultureTest(f"{key} {op} {value}")


def subject_test(node: Node, facts: Facts) -> bool:
    """What a site answers for a pop or character whose culture ``facts`` describes: a ``culture`` block or
    identity test, or the logic around them (what ``rewrite_site`` writes for an identity site)."""
    if node.key in LOGIC_KEYS and isinstance(node.value, tuple):
        return _logic(node, [subject_test(child, facts) for child in node.value])
    if node.key in BLOCK_SITE_KEYS and isinstance(node.value, tuple):
        return culture_test(node.value, facts)
    if node.key in IDENTITY_SITE_KEYS and isinstance(node.value, str):
        culture = node.value if node.key == "has_pop_culture" else _culture_of(node.value)
        return facts.culture == culture
    raise UnknownCultureTest(f"{node.key} {node.op} {node.value}")


# ---------------------------------------------------------------------------
# The rewrite
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Roster:
    """The hybrids, and each roster language's reference culture, with what their definitions hold."""
    hybrids: tuple  # (Pair, Facts of the hybrid, Facts of its language's reference culture)
    references: tuple  # (language trait, Facts of its reference culture), in roster order

    def languages_passing(self, nodes) -> list[str]:
        return [language for language, facts in self.references if culture_test(nodes, facts)]

    def languages_of(self, culture: str) -> list[str]:
        return [language for language, facts in self.references if facts.culture == culture]

    def differs(self, nodes) -> bool:
        return any(culture_test(nodes, own) != culture_test(nodes, reference) for _, own, reference in self.hybrids)

    def passes_without_reference(self, nodes) -> bool:
        """Some hybrid passes the block as itself while its reference culture fails it."""
        return any(culture_test(nodes, own) and not culture_test(nodes, reference)
                   for _, own, reference in self.hybrids)

    @property
    def is_hybrid_cost(self) -> int:
        """How many trait tests ``te_hcg_is_hybrid`` makes of a culture that isn't a hybrid."""
        return len(cfg.minted_heritages()) + 1


def build_roster(cultures: dict, plan) -> Roster:
    bodies = cfg.culture_bodies(cultures, plan)
    trait_groups = cfg.culture_trait_groups(cultures, plan)
    for _, group in cfg.minted_heritages():
        trait_groups[cfg.MINTED_HERITAGE_PREFIX + group] = cfg.GROUP_PREFIX + group
    references = tuple(
        (cfg.LANGUAGE_PREFIX + language.key, facts_of_culture(language.names_from, bodies, trait_groups))
        for language in cfg.languages(plan)
    )
    by_language = dict(references)
    hybrids = tuple(
        (pair, facts_of_hybrid(pair, trait_groups), by_language[cfg.LANGUAGE_PREFIX + pair.language.key])
        for pair in cfg.pairs(cultures, plan)
    )
    return Roster(hybrids, references)


def _language_test(languages: list[str]) -> Node:
    tests = tuple(Node("has_discrimination_trait", "=", language) for language in languages)
    return tests[0] if len(tests) == 1 else Node("OR", "=", tests)


def _hybrid_speaking(languages: list[str], roster: Roster) -> tuple[Node, ...]:
    """``te_hcg_is_hybrid = yes`` and the language test, the one with fewer trait tests first: most cultures fail
    either, and an AND stops at the first that fails."""
    is_hybrid, speaks = Node(IS_HYBRID, "=", "yes"), _language_test(languages)
    return (speaks, is_hybrid) if len(languages) < roster.is_hybrid_cost else (is_hybrid, speaks)


def rewrite_site(node: Node, roster: Roster) -> Node | None:
    """The node rewritten so a hybrid answers as its reference culture, or None where no hybrid's answer changes.

    A culture block becomes ``OR = { <vanilla's tests> AND = { <a hybrid> <of a language whose reference culture
    passes> } }``. Vanilla's branch adds ``te_hcg_is_hybrid = no`` only where some hybrid passes vanilla's tests as
    itself and must not (a Greek South Asian in a South Asian test); a hybrid passes none of vanilla's heritage
    traits, so a test of one needs no exclusion. An identity test becomes ``OR = { <the test> culture = { <a hybrid>
    <of the language> } }``.
    """
    if node.key in BLOCK_SITE_KEYS and isinstance(node.value, tuple) and node.op in SCOPE_OPS:
        if not roster.differs(node.value):
            return None
        tests = node.value
        if roster.passes_without_reference(tests):
            tests = tests + (Node(IS_HYBRID, "=", "no"),)
        vanilla = tests[0] if len(tests) == 1 else Node("AND", "=", tests)
        languages = roster.languages_passing(node.value)
        if not languages:
            return Node(node.key, node.op, tests)
        hybrid = Node("AND", "=", _hybrid_speaking(languages, roster))
        return Node(node.key, node.op, (Node("OR", "=", (vanilla, hybrid)),))
    if node.key in IDENTITY_SITE_KEYS and isinstance(node.value, str) and node.op in SCOPE_OPS:
        culture = node.value if node.key == "has_pop_culture" else _culture_of(node.value)
        languages = roster.languages_of(culture) if culture else []
        if not languages:
            return None
        hybrid = Node("culture", node.op, _hybrid_speaking(languages, roster))
        return Node("OR", "=", (node, hybrid))
    return None


def _is_block(value) -> bool:
    return isinstance(value, tuple) and bool(value) and isinstance(value[0], Node)


def rewrite(nodes, roster: Roster) -> tuple[tuple[Node, ...], list[tuple[Node, Node]]]:
    """(the nodes with every site rewritten, each changed site as (vanilla's node, its rewrite)). A culture block
    is a site whole: nothing inside it is visited again."""
    out, sites = [], []
    for node in nodes:
        new = rewrite_site(node, roster)
        if new is not None:
            out.append(new)
            sites.append((node, new))
        elif _is_block(node.value) and node.key not in BLOCK_SITE_KEYS:
            inner, found = rewrite(node.value, roster)
            out.append(Node(node.key, node.op, inner))
            sites += found
        else:
            out.append(node)  # a test, or a culture block no hybrid answers differently
    return tuple(out), sites


@dataclass(frozen=True)
class Override:
    name: str
    vanilla: dict  # the snapshot body
    nodes: tuple   # the rewritten body
    sites: tuple   # (vanilla's node, its rewrite) for each changed site


def overrides(triggers: dict, roster: Roster) -> list[Override]:
    """Every vanilla clothes trigger with at least one site a hybrid answers differently, in vanilla's order."""
    out = []
    for name, entry in triggers.items():
        body = entry["body"]
        body = body[1] if isinstance(body, tuple) else body
        if not isinstance(body, dict):
            raise ValueError(f"{name}: not a block")
        nodes, sites = rewrite(nodes_of(body), roster)
        if sites:
            out.append(Override(name, body, nodes, tuple(sites)))
    return out


def _check_order_independent(name: str, nodes) -> None:
    """The snapshot keeps a repeated key's values together, so a body whose meaning hangs on the order of its
    keys (a ``trigger_if`` chain) can't be restated from it."""
    for node in nodes:
        if node.key.startswith("trigger_"):
            raise ValueError(f"{name}: {node.key} depends on the order the snapshot does not keep")
        if _is_block(node.value):
            _check_order_independent(name, node.value)


# ---------------------------------------------------------------------------
# The file
# ---------------------------------------------------------------------------


def render_is_hybrid(roster: Roster) -> list[str]:
    minted = [key for key, _ in cfg.minted_heritages()]
    african = [pair.culture for pair, _, _ in roster.hybrids if pair.group.heritage == AFRICAN_DIASPORA]
    out = [
        f"# {IS_HYBRID} (culture scope): the culture is one of the {len(roster.hybrids)} hybrids. The {len(minted)}",
        f"# minted heritages are the hybrids' own. The {len(african)} African hybrids share vanilla's",
        f"# {AFRICAN_DIASPORA} with Afro-American and its kin, so behind that trait they are named.",
        f"# A culture that is no hybrid costs {roster.is_hybrid_cost} trait tests, and a vanilla diaspora culture",
        f"# {len(african)} comparisons more.",
        f"{IS_HYBRID} = {{",
        "\tOR = {",
    ]
    out += [f"\t\thas_discrimination_trait = {key}" for key in minted]
    if african:
        out += ["\t\tAND = {", f"\t\t\thas_discrimination_trait = {AFRICAN_DIASPORA}", "\t\t\tOR = {"]
        out += [f"\t\t\t\tcu:{culture} ?= this" for culture in african]
        out += ["\t\t\t}", "\t\t}"]
    out += ["\t}", "}"]
    return out


def render(header: str, triggers: dict, roster: Roster) -> str:
    """The generated file: the hybrid test, then each restated vanilla trigger."""
    if not DRESS_OUT.name < VANILLA_FILE:
        raise ValueError(f"{DRESS_OUT.name} must sort before {VANILLA_FILE} for the engine to keep its copies")
    found = overrides(triggers, roster)
    out = [
        header,
        "#",
        "# VANILLA OVERRIDE. The hybrid cultures dress like their host's culture (owner, 2026-12-04). Each trigger",
        f"# below is vanilla's own from {VANILLA_FILE}, restated from the committed snapshot with every test of a",
        "# culture that a hybrid answers differently rewritten: a hybrid answers it as its language's reference",
        "# culture (the one its names come from), every other culture as in vanilla. This file sorts before",
        "# vanilla's, and the first bare definition of a scripted trigger wins (scripting_best_practices.md,",
        "# Load Order, fact 3); the engine logs one `Duplicated key` line per trigger at load, naming vanilla's copy.",
        "# Generator: scripts/generators/assimilation_cultures_dress.py (through gen_assimilation_cultures.py);",
        "# docs/systems/mod_systems/assimilation_cultures.md § Dress.",
        "",
    ]
    out += render_is_hybrid(roster)
    for override in found:
        _check_order_independent(override.name, nodes_of(override.vanilla))
        count = len(override.sites)
        out += ["", f"# vanilla: common/scripted_triggers/{VANILLA_FILE}; {count} test{'s' * (count > 1)} rewritten"]
        out.append(f"{override.name} = {{")
        out += render_nodes(override.nodes)
        out.append("}")
    return "\n".join(out) + "\n"


def pin_of(triggers: dict, roster: Roster) -> dict:
    """What ``VANILLA_PIN['triggers']`` should hold for this snapshot."""
    return {override.name: body_hash(override.vanilla) for override in overrides(triggers, roster)}
