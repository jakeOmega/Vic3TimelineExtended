"""Generate a Private Actors concession's pull on the investment AI: every firm building's ``ai_value`` with the pull.

A concession draws investment to its state (second pass, docs/superpowers/specs/2026-11-28-private-actors-second-pass-
design.md § 6.5, "What the host gets"). Where to build is scored by each building type's ``ai_value``, a script value
the engine evaluates in the state the building would stand in, for the government's construction and for private
and foreign investors alike (vanilla's ``common/buildings/buildings.md``; ``NAI|PRODUCTION_BUILDING_BASE_VALUE`` when a
building has none). So each building type a firm's sector runs (``Sector.plain``: the 93 that are not company
flagships, which only the state's owner builds) gets a term that reads the state's pull for its building group. The
owner, 2026-11-29: "I do prefer not to overwrite vanilla when we can avoid it ... could we read/parse the vanilla ai
value section, add our section, and write that automatically, so a patch just requires running the script again?"

The pull is one state variable a building group, ``te_pa_pull_<group>`` (unset where no concession draws), and the
term one guarded read: ``if = { limit = { has_variable = te_pa_pull_<group> } add = var:te_pa_pull_<group> }``.
Nothing heavier: the engine evaluates ``ai_value`` for every candidate state in the investment pass.

What it writes:

* ``common/buildings/zz_te_pa_ai_value_injects.txt``: ``INJECT:<building> = { ai_value = { ... } }`` for each vanilla
  building of the 93 that no file of the mod gives an ``ai_value`` or redefines (a ``REPLACE:`` applies after every
  INJECT and would wipe it). The body is vanilla's ``ai_value`` re-emitted from the parse (``Buildings`` in the
  ModState's vanilla half: the committed ``vanilla_parsed/`` snapshot, or the game files the server parsed), a bare
  value as ``value = <it>``, and ``value = <the engine's base>`` where vanilla has none, then the pull's line. A body
  with no ``value`` line of its own opens with ``value = 0``, so the mod-state server's parser replaces vanilla's field
  as the engine does (scripting_best_practices.md § "A restated field whose vanilla original has no value line opens
  with value = 0"). An iterator vanilla's body walks carries the walk audit's review tag. The file name sorts after
  every other building file of the mod, so among the INJECTs on a building it applies last.
* ``common/script_values/te_pa_gen_pull_values.txt``: ``te_pa_gen_ai_pull_<building>`` (the pull's line as a script
  value) for each of the 93 the mod defines itself or already gives an ``ai_value``: its own definition names it, as
  its last step (``add = te_pa_gen_ai_pull_<building>``), so the definition stays the one source of what the mod
  scores and only the pull is generated; ``te_pa_gen_ai_base_value``, the engine's base from the defines, for a mod
  definition that had no ``ai_value`` before; ``te_pa_cn_pull_full`` (the pull at strength 100,
  ``private_actors_config.NUMBERS["concession_pull"]``) and ``te_pa_cn_pull_value`` (the loaded slot's pull).
* ``common/scripted_effects/te_pa_gen_pull_effects.txt``: ``te_pa_gen_cn_pull_add = { T V }`` (state scope: the pull
  V added to each group the firm type numbered by the variable T draws to, one branch a type) with its helper
  ``te_pa_gen_cn_pull_to = { G V }``, and ``te_pa_gen_cn_pull_clear`` (every pull variable off the state).
  ``te_pa_cn_mult_write`` adds a loaded slot's (T its ``te_pa_c<N>_type``, V ``te_pa_cn_pull_value``) where it writes
  the concession modifier's multiplier, under the same ``te_pa_cn_draws``; Favor's Invest Here adds the second source
  (``te_pa_fv_inv_state_monthly``: T ``te_pa_st_ih_type``, V ``te_pa_fv_inv_pull_value``) in the same pulse, after the
  slots; the state pulse clears first, and the teardowns clear with the multipliers.
* ``te_pa_gen_fv_inv_pull_read`` (in the values file): the ``favor_invest_pull`` self-check's reading, the state's
  ``te_pa_pull_<group>`` of the first group the firm type numbered by the global ``te_pa_sc_fv_inv_type`` pulls.

Which group a building reads: its nearest group with a registered construction efficiency type (``Plan.chains``,
``DRAW_TYPE``), the rule ``Plan.draw_groups`` uses, worked out per building. A firm type's concession writes the pull
of each group a building reads that sits at or under one of its draw groups, so it pulls exactly the buildings its
construction efficiency modifier reaches (a group's modifier reaches its child groups': Rosatom's bg_power covers the
Nuclear Plant's bg_clean_power). Two slots that pull one group add up.

The order of a block's statements: the parse keeps the order of each key's entries and the order in which keys first
appear, but not how entries of two keys interleave. Where that loses something in a script value's steps (an
``else_if`` chain beside later ``if``s), in a trigger's ``trigger_if`` / ``trigger_else_if`` / ``trigger_else`` (each
``trigger_else`` belongs to the ``trigger_if`` before it), or in a trigger that saves a scope, the generator stops and
names the block, unless ``ORDER_FINGERPRINTS`` holds the order, read from the game file. A fingerprint is each
top-level statement of the body in order, its key and a digest of the statement as parsed (``statement_digest``), as
written from the game files when its order was read; ``ORDER_HINTS`` is its keys. The generator compares it with the
parse, key by key in each key's own order (as far as the parse keeps order), so a vanilla patch that changes or
reorders the hinted statements, even one that keeps their counts, stops it with a message to re-read the hint.
``test_pa_concession_pull.py`` checks each fingerprint against the snapshot's parse, and, where the game files are on
disk, against vanilla's file in order, and every re-emitted body against vanilla's file in order.

The switches (``private_actors_config.py``): ``NUMBERS["concession_pull"]`` at 0 writes every body with no pull line,
the named values at 0 and the state writing nothing, so two builds for timing the investment pass differ in the pull
alone; ``CONCESSION_PULL_VANILLA = False`` writes the INJECT file with no INJECT in it (the fallback if the engine sums
an INJECTed ``ai_value`` with vanilla's), leaving the mod's own buildings their pull.

A vanilla patch: rebuild the snapshot (``python3 vanilla_parsed.py build``), rerun this. Run
``python3 scripts/generators/gen_pa_concession_pull.py [--dry-run | --check]``; no game install or running server is
needed. Full server reloads call ``regenerate`` (``server/post_load.py``, after ``gen_private_actors``). It reads the
mod's building files but its own, and vanilla's half of the ModState, so its output feeds none of its inputs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gen_private_actors as pa  # noqa: E402
import private_actors_config as cfg  # noqa: E402
from building_gate_walk_audit import ITERATOR_RE, NOT_ITERATORS  # noqa: E402

INJECTS_OUT = Path("common/buildings/zz_te_pa_ai_value_injects.txt")
VALUES_OUT = Path("common/script_values/te_pa_gen_pull_values.txt")
EFFECTS_OUT = Path("common/scripted_effects/te_pa_gen_pull_effects.txt")
BUILDINGS_DIR = Path("common/buildings")
DEFINES_DIR = Path("common/defines")
SNAPSHOT_DIR = Path("vanilla_parsed")

PULL_VAR = "te_pa_pull_{}"
PULL_VALUE = "te_pa_gen_ai_pull_{}"
BASE_VALUE = "te_pa_gen_ai_base_value"
FULL_VALUE = "te_pa_cn_pull_full"
SLOT_VALUE = "te_pa_cn_pull_value"
# The engine's base for a building with no ai_value (vanilla's 00_ai.txt: "If no ai_value is scripted in the
# building"), one for production buildings and one for government ones. Both are 1000 in 1.15.2. The generator can't
# tell which the engine uses for a given building, so it stops if a patch makes them differ.
BASE_DEFINE = ("NAI", "PRODUCTION_BUILDING_BASE_VALUE")
OTHER_BASE_DEFINE = ("NAI", "GOVERNMENT_BUILDING_BASE_VALUE")

# Directives that leave a building's own definition in place (an INJECT lands on it); any other is the mod's own.
INJECT_DIRECTIVES = ("INJECT", "TRY_INJECT")

# The order of a script value's top-level steps where the parse loses it, read from the game file, as a fingerprint:
# each statement's key and its digest (statement_digest), in the file's order. Railway (game/common/buildings/
# 11_private_infrastructure.txt, 1.15.2): its first if (the Trans-Siberian Railway) carries the five else_ifs (Meiji,
# Trans-Continental, Canadian Pacific, Metternich, Portugal), and the seven ifs after them stand alone; emitted from
# the parse, the else_ifs would follow the last if. A patch that changes any of these statements fails the
# generator's check (check_fingerprint) and the test against the snapshot: re-read the order from the game file and
# write the fingerprint anew (fingerprint_of_source).
ORDER_FINGERPRINTS = {
    "building_railway": (
        ("value", "9ee860c0034b"),
        ("if", "257a92c8fc8b"),        # the Trans-Siberian Railway
        ("else_if", "d5c80bbdfdcd"),   # Meiji
        ("else_if", "1b0aa04c1953"),   # Trans-Continental
        ("else_if", "c8222c5d256c"),   # Canadian Pacific
        ("else_if", "f8ad54525364"),   # Metternich
        ("else_if", "1b8a8900442a"),   # Portugal
        ("if", "6eaca64be6d4"),        # Manchuria
        ("if", "5b9927ead9bd"),        # Japan
        ("if", "0792567207aa"),        # a five-year plan
        ("if", "c5d18050451b"),        # the Tsar's heir
        ("if", "7b8bcf5d72e6"),        # unshakable autocracy
        ("if", "d951de10a475"),        # develop the capital
        ("if", "8c93db556717"),        # the railway state's scope
    ),
}
# The hints the emitter reads: each fingerprint's keys.
ORDER_HINTS = {building: tuple(key for key, _digest in fp) for building, fp in ORDER_FINGERPRINTS.items()}
# The trigger keys whose statements pair with the one before them: an order the parse loses among them is refused.
PAIRED_TRIGGERS = ("trigger_if", "trigger_else_if", "trigger_else")

# The walk audit's review tag, on each iterator a re-emitted vanilla body walks (building_gate_walk_audit).
WALK_REVIEW = ("# REVIEWED 2026-11-29: vanilla's own walk, restated unchanged by gen_pa_concession_pull.py (the "
               "engine read it before the INJECT too)")

HEADER = (
    "# AUTO-GENERATED by scripts/generators/gen_pa_concession_pull.py - do not edit manually.\n"
    "# Private Actors, a concession's pull on the investment AI: docs/superpowers/specs/\n"
    "# 2026-11-28-private-actors-second-pass-design.md § 6.5 (\"What the host gets\"). The switches:\n"
    "# scripts/generators/private_actors_config.py (NUMBERS[\"concession_pull\"], CONCESSION_PULL_VANILLA).\n"
)


class OrderLost(ValueError):
    """A block whose statements' order the parse can't give back."""


@dataclass(frozen=True)
class Entry:
    """One of the 93: what scores it today, and what it reads."""
    building: str
    group: str | None          # the group whose pull it reads; None: no group with a construction efficiency type
    owner: str                 # "vanilla": the generated INJECT; "mod": its own definition names the pull
    shape: str                 # its present ai_value: "script", "bare" or "none"


# ---------------------------------------------------------------------------
# Reading
# ---------------------------------------------------------------------------

def _parser():
    from paradox_file_parser import ParadoxFileParser
    return ParadoxFileParser()


def parse_text(text: str):
    """A file's text as the parser's raw tree: a dict, or a list of one-key dicts in source order where a key
    repeats."""
    parser = _parser()
    return parser.parse_object(parser.tokenize("{" + text + "}"))[0]


def raw_entries(node):
    """(key, op, value) in source order from a raw parse."""
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (op, value) in part.items():
                yield key, op, value


def mod_building_blocks(root: Path = ROOT) -> dict[str, list[tuple[str, str, object]]]:
    """{building: [(file, directive, raw block)]} over the mod's building files but this generator's own, in file
    order; directive "" for a bare definition."""
    out: dict[str, list] = {}
    folder = root / BUILDINGS_DIR
    for path in sorted(folder.glob("*.txt")):
        if path.name == INJECTS_OUT.name:
            continue
        for key, _op, block in raw_entries(parse_text(path.read_text(encoding="utf-8-sig"))):
            directive, _, name = key.rpartition(":")
            out.setdefault(name, []).append((path.name, directive, block))
    return out


def raw_field(block, key):
    return next((value for k, _op, value in raw_entries(block) if k == key), None)


def engine_base(root: Path = ROOT) -> str:
    """The engine's base for a building with no ai_value: the mod's define where it sets one, else vanilla's from
    the snapshot (vanilla_parsed.vanilla_define). Stops when the production and government bases differ."""
    import game_defines
    from vanilla_parsed import vanilla_define

    mod = game_defines.parse_dir(str(root / DEFINES_DIR))

    def read(namespace: str, name: str) -> str:
        value = (mod.get(namespace) or {}).get(name)
        return value if value is not None else vanilla_define(namespace, name, str(root / SNAPSHOT_DIR))

    base, other = read(*BASE_DEFINE), read(*OTHER_BASE_DEFINE)
    if float(base) != float(other):
        raise ValueError(f"{'.'.join(BASE_DEFINE)} is {base} but {'.'.join(OTHER_BASE_DEFINE)} is {other}: decide "
                         "which base a firm building with no ai_value scores before rerunning")
    return base


def reading_group(plan, building: str) -> str | None:
    """The group whose pull a building reads: the nearest in its chain with a registered construction efficiency
    type, as Plan.draw_groups finds it."""
    return next((g for g in (plan.chains or {}).get(building, ()) if pa.DRAW_TYPE.format(g) in plan.registered),
                None)


def group_chain(plan, group: str) -> tuple[str, ...]:
    """A reading group and its ancestors, from a building's chain that holds it."""
    for chain in (plan.chains or {}).values():
        if group in chain:
            return tuple(chain[chain.index(group):])
    return (group,)


def plain_buildings(plan) -> list[str]:
    return sorted({b for s in plan.sectors for b in s.plain})


def entries(plan, vanilla: dict, mod_blocks: dict) -> list[Entry]:
    out = []
    for building in plain_buildings(plan):
        blocks = mod_blocks.get(building, [])
        defined = any(d not in INJECT_DIRECTIVES for _f, d, _b in blocks)
        valued = any(raw_field(b, "ai_value") is not None for _f, _d, b in blocks)
        owner = "vanilla" if building in vanilla and not defined and not valued else "mod"
        if owner == "vanilla":
            field = pa._body(vanilla, building).get("ai_value")
            if isinstance(field, list):
                raise ValueError(f"{building}: vanilla gives it {len(field)} ai_value fields; decide which the "
                                 "engine reads before restating it")
        else:
            field = next((raw_field(b, "ai_value") for _f, d, b in reversed(blocks)
                          if raw_field(b, "ai_value") is not None), None)
        value = field[1] if isinstance(field, tuple) else field
        shape = "none" if field is None else "script" if isinstance(value, (dict, list)) else "bare"
        out.append(Entry(building, reading_group(plan, building), owner, shape))
    return out


def type_pulls(plan, reading: set[str]) -> dict[str, tuple[str, ...]]:
    """{firm type: the reading groups its concession writes}: each at or under one of its draw groups."""
    chains = {g: set(group_chain(plan, g)) for g in reading}
    return {s.company: tuple(sorted(g for g in reading if chains[g] & set(plan.draw_groups(s))))
            for s in plan.sectors}


# ---------------------------------------------------------------------------
# Re-emitting a parsed block
# ---------------------------------------------------------------------------

def _items(entry):
    """A parsed field's entries: one (op, value), or a repeated key's list of them."""
    if isinstance(entry, list) and entry and all(isinstance(e, tuple) for e in entry):
        return list(entry)
    return [entry]


def _plain(value):
    """A parsed value with tuples as lists, for a digest that reads a parse from the game file and one from the
    snapshot alike."""
    if isinstance(value, (tuple, list)):
        return [_plain(v) for v in value]
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    return value


def statement_digest(op: str, value) -> str:
    """A short digest of one statement as parsed (its operator and its normalized value)."""
    return hashlib.sha1(json.dumps(_plain([op, value]), separators=(",", ":")).encode()).hexdigest()[:12]


def fingerprint_of_source(raw_block) -> tuple[tuple[str, str], ...]:
    """A block's fingerprint from the game file's raw parse, whose statements come in source order: each
    statement's key and digest (its value normalized as the snapshot's parse holds it)."""
    parser = _parser()
    out = []
    for key, op, value in raw_entries(raw_block):
        norm = parser._normalize_data(value) if isinstance(value, (dict, list)) else value
        out.append((key, statement_digest(op, norm)))
    return tuple(out)


def check_fingerprint(block: dict, where: str, fingerprint) -> None:
    """The parse's statements against a fingerprint, key by key in each key's own order (all the parse keeps):
    OrderLost on any difference, a changed statement or a reordering among one key's entries included."""
    want: dict[str, list[str]] = {}
    for key, digest in fingerprint:
        want.setdefault(key, []).append(digest)
    have = {key: [statement_digest(op, value) for op, value in _items(entry)] for key, entry in block.items()}
    if have != want:
        changed = sorted(k for k in set(have) | set(want) if have.get(k) != want.get(k))
        raise OrderLost(f"{where}: its statements ({', '.join(changed)}) differ from the fingerprint taken when its "
                        "order was read from the game file; re-read the block's order there and write its "
                        "fingerprint anew in ORDER_FINGERPRINTS (fingerprint_of_source)")


def ordered(block: dict, where: str, steps: bool, hint=None, fingerprint=None) -> list[tuple[str, tuple]]:
    """The block's (key, (op, value)) in source order. Exact when at most one key repeats and it is the block's
    last; otherwise the hint gives the order (and the fingerprint, where there is one, must match the parse), or, in a
    script value's steps, a trigger that saves a scope or a trigger with paired trigger_if / trigger_else statements,
    the block is refused (OrderLost)."""
    pairs = [(key, _items(entry)) for key, entry in block.items()]
    if hint is not None:
        have = Counter({key: len(items) for key, items in pairs})
        if Counter(hint) != have:
            raise OrderLost(f"{where}: the order hint {list(hint)} no longer fits the parse's statements "
                            f"{dict(have)}; read the block's order from the game file and update ORDER_FINGERPRINTS")
        if fingerprint is not None:
            check_fingerprint(block, where, fingerprint)
        queues = {key: list(items) for key, items in pairs}
        return [(key, queues[key].pop(0)) for key in hint]
    repeated = [key for key, items in pairs if len(items) > 1]
    lost = repeated and (len(repeated) > 1 or repeated[0] != pairs[-1][0])
    if lost and (steps or any(key.startswith("save_") or key in PAIRED_TRIGGERS for key, _ in pairs)):
        raise OrderLost(f"{where}: the parse can't give back the order of {[k for k, _ in pairs]} (repeated: "
                        f"{repeated}); read it from the game file and add it to ORDER_FINGERPRINTS")
    return [(key, item) for key, items in pairs for item in items]


def emit(block: dict, depth: int, where: str, steps: bool = True, hint=None, fingerprint=None) -> list[str]:
    """A parsed block's lines at `depth` tabs. `steps`: a script value's steps (outside any `limit`)."""
    lines = []
    tabs = "\t" * depth
    for key, (op, value) in ordered(block, where, steps, hint, fingerprint):
        inner_steps = steps and key != "limit"
        walk = ITERATOR_RE.match(key) and key not in NOT_ITERATORS
        if isinstance(value, str):
            lines.append(f"{tabs}{key} {op} {value}")
        elif isinstance(value, list) and all(isinstance(v, str) for v in value):
            lines.append(f"{tabs}{key} {op} {{ {' '.join(value)} }}" if value else f"{tabs}{key} {op} {{ }}")
        elif isinstance(value, dict):
            if not value:
                lines.append(f"{tabs}{key} {op} {{ }}")
                continue
            lines.append(f"{tabs}{key} {op} {{" + (f"  {WALK_REVIEW}" if walk else ""))
            lines += emit(value, depth + 1, f"{where}/{key}", inner_steps)
            lines.append(f"{tabs}}}")
        else:
            raise ValueError(f"{where}/{key}: cannot re-emit {value!r}")
    return lines


def pull_line(group: str) -> str:
    var = PULL_VAR.format(group)
    return f"if = {{ limit = {{ has_variable = {var} }} add = var:{var} }}"


def pull_on() -> bool:
    return bool(cfg.NUMBERS["concession_pull"])


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

INJECTS_PREAMBLE = """\
#
# One INJECT a vanilla building that a firm's sector runs (Sector.plain: not a company flagship) and that reads a
# pull: its ai_value as vanilla writes it, re-emitted from the parse (vanilla_parsed/, or the game files a server
# parsed), then the pull of its building group, te_pa_pull_<group>, which the state pulse writes where a concession
# draws (te_pa_cn_mult_write). The engine evaluates ai_value in the state the building would stand in, for every
# candidate state, so the pull is one has_variable and one read. A bare vanilla value opens the block as value = <it>;
# a building with no ai_value opens with value = <the engine's base> (NAI PRODUCTION_BUILDING_BASE_VALUE); one whose
# ai_value has no value line opens with value = 0, as the script value starts there anyway.
#
# Unread in game (docs/testing/private-actors-playtest.md, the concession pull): that an INJECTed ai_value replaces
# vanilla's field, as an INJECTed script-value field does on an interest group and a party (summed, vanilla's terms
# would count twice); and that private and foreign investors read it. A building the mod redefines (REPLACE:) or
# already gives an ai_value is not here: its own definition names te_pa_gen_ai_pull_<building>.
#
# A vanilla patch: rebuild the snapshot (python3 vanilla_parsed.py build) and rerun the generator.
"""

INJECTS_OFF = """\
#
# CONCESSION_PULL_VANILLA is off (the fallback if the engine sums an INJECTed ai_value with vanilla's): no vanilla
# building is restated, so vanilla's buildings read no pull. The mod's own buildings keep theirs.
"""


def render_injects(plan, items: list[Entry], vanilla: dict, base: str) -> str:
    parts = [HEADER + INJECTS_PREAMBLE]
    if not cfg.CONCESSION_PULL_VANILLA:
        parts.append(INJECTS_OFF)
        return "\n".join(parts)
    for e in items:
        if e.owner != "vanilla" or e.group is None:
            continue
        field = pa._body(vanilla, e.building).get("ai_value")
        lines = [f"INJECT:{e.building} = {{", "\tai_value = {"]
        if e.shape == "none":
            lines.append(f"\t\tvalue = {base}  # no ai_value in vanilla: the engine's base")
        elif e.shape == "bare":
            lines.append(f"\t\tvalue = {field[1]}  # vanilla's bare ai_value")
        else:
            body = field[1]
            if "value" not in body:
                lines.append("\t\tvalue = 0  # vanilla's field opens with no value line")
            lines += emit(body, 2, f"{e.building}/ai_value", True, ORDER_HINTS.get(e.building),
                          ORDER_FINGERPRINTS.get(e.building))
        if pull_on():
            lines.append(f"\t\t{pull_line(e.group)}")
        lines += ["\t}", "}"]
        parts.append(pa._block(lines))
    return "\n".join(parts)


VALUES_PREAMBLE = """\
#
# The concession's pull (second pass § 6.5, "What the host gets"): a concession drawing investment to its state writes
# te_pa_pull_<group> there for each building group its firm type works in (te_pa_cn_mult_write, under te_pa_cn_draws:
# a legal basis, not kept quietly), the slot's modifier multiplier (its strength over 100) times te_pa_cn_pull_full,
# two slots on one group added. Each firm building type's ai_value adds its group's: a vanilla one through
# zz_te_pa_ai_value_injects.txt, one the mod defines or already scores through te_pa_gen_ai_pull_<building>, which its
# own definition names as its last step.
"""


def render_values(plan, items: list[Entry], base: str) -> str:
    full = cfg.NUMBERS["concession_pull"]
    lines = [
        HEADER + VALUES_PREAMBLE,
        "# The pull at strength 100, private_actors_config.NUMBERS[\"concession_pull\"]: a first guess, two of the",
        "# engine's base values (1000, NAI PRODUCTION_BUILDING_BASE_VALUE), between vanilla's +2500 for a building a",
        "# five-year plan wants and +4000 for a state's first power plant. At 0 nothing is written and nothing read.",
        f"{FULL_VALUE} = {pa._fmt(full)}",
        "",
        "# State scope, slot N loaded (te_pa_cn_load): its pull, its modifier multiplier times the unit.",
        f"{SLOT_VALUE} = {{",
        "\tvalue = te_pa_cn_mult_value",
        f"\tmultiply = {FULL_VALUE}",
        "}",
        "",
        "# The engine's base for a building with no ai_value (NAI PRODUCTION_BUILDING_BASE_VALUE, read from the",
        "# defines), for a mod definition that had none before its pull.",
        f"{BASE_VALUE} = {base}",
        "",
        "# State scope: a mod-defined (or mod-scored) firm building's pull, its building group's te_pa_pull_<group>.",
        "# Its definition's ai_value ends add = te_pa_gen_ai_pull_<building>.",
    ]
    for e in items:
        if e.owner != "mod" or e.group is None:
            continue
        body = [f"{PULL_VALUE.format(e.building)} = {{", "\tvalue = 0"]
        if pull_on():
            body.append(f"\t{pull_line(e.group)}")
        lines += body + ["}"]
    return "\n".join(lines) + "\n"


def render_inv_read(plan, pulls: dict[str, tuple[str, ...]]) -> str:
    """te_pa_gen_fv_inv_pull_read, Favor's favor_invest_pull self-check: the state's pull on the first group the firm
    type numbered by the global te_pa_sc_fv_inv_type draws to (a type with none has no branch, and reads 0)."""
    lines = [
        "",
        "# State scope, Favor's favor_invest_pull self-check (te_pa_favor_effects.txt): the state's pull on the first",
        "# group the firm type numbered by the global te_pa_sc_fv_inv_type draws to (te_pa_gen_cn_pull_add's first",
        "# branch line for the type), 0 where none is written or the type draws to none.",
        "te_pa_gen_fv_inv_pull_read = {",
        "\tvalue = 0",
    ]
    first = True
    for s in plan.sectors:
        groups = pulls.get(s.company, ())
        if not groups:
            continue
        keyword = "if" if first else "else_if"
        first = False
        var = PULL_VAR.format(groups[0])
        lines.append(f"\t{keyword} = {{ limit = {{ global_var:te_pa_sc_fv_inv_type ?= {plan.type_index(s.company)} "
                     f"has_variable = {var} }} value = var:{var} }}  # {s.company}")
    lines.append("}")
    return "\n".join(lines) + "\n"


EFFECTS_PREAMBLE = """\
#
# The concession's pull, the state's side (second pass § 6.5, "What the host gets"). State scope, ROOT the state:
#   te_pa_gen_cn_pull_add = { T V } the firm type numbered by the variable T (a concession slot's te_pa_c<N>_type, in
#                                   te_pa_cn_mult_write; Favor's Invest Here, te_pa_st_ih_type, in
#                                   te_pa_fv_inv_state_monthly): the pull V (te_pa_cn_pull_value for a loaded slot,
#                                   te_pa_fv_inv_pull_value) added to te_pa_pull_<group> for each group a firm building
#                                   reads that sits at or under one of its type's draw groups (Plan.draw_groups), so it
#                                   pulls exactly the buildings its construction efficiency modifier reaches. A type with
#                                   none has no branch.
#   te_pa_gen_cn_pull_clear         every te_pa_pull_<group> off the state: the state pulse before it writes, and
#                                   wherever the concession modifiers come off (no slot left, a slot's type changed,
#                                   the rule switched off).
"""


def render_effects(plan, pulls: dict[str, tuple[str, ...]], reading: set[str]) -> str:
    add = ["te_pa_gen_cn_pull_add = {"]
    first = True
    for s in plan.sectors:
        groups = pulls.get(s.company, ())
        if not groups:
            continue
        keyword = "if" if first else "else_if"
        first = False
        index = plan.type_index(s.company)
        add += [f"\t{keyword} = {{  # {s.company}", f"\t\tlimit = {{ var:$T$ ?= {index} }}",
                *(f"\t\tte_pa_gen_cn_pull_to = {{ G = {g} V = $V$ }}" for g in groups), "\t}"]
    add.append("}")
    to = [
        "te_pa_gen_cn_pull_to = {",
        "\tif = {",
        "\t\tlimit = { NOT = { has_variable = te_pa_pull_$G$ } }",
        "\t\tset_variable = { name = te_pa_pull_$G$ value = 0 }",
        "\t}",
        "\tchange_variable = { name = te_pa_pull_$G$ add = $V$ }",
        "}",
    ]
    clear = ["te_pa_gen_cn_pull_clear = {"]
    clear += [f"\tte_pa_drop = {{ VAR = {PULL_VAR.format(g)} }}" for g in sorted(reading)]
    clear.append("}")
    return "\n".join([HEADER + EFFECTS_PREAMBLE, pa._block(add), pa._block(to), pa._block(clear)])


@dataclass(frozen=True)
class Build:
    plan: object
    items: list
    vanilla: dict
    base: str
    reading: frozenset
    pulls: dict


def build(mod_state, root: Path = ROOT) -> Build:
    plan = pa.build_plan(mod_state, root)
    vanilla = mod_state.base_parsers["Buildings"].data
    items = entries(plan, vanilla, mod_building_blocks(root))
    data = pa.Data.from_state(mod_state)
    for e in items:
        if data.is_flagship(e.building):
            raise ValueError(f"{e.building} is a company flagship: Sector.plain should have left it out")
    reading = frozenset(e.group for e in items if e.group)
    return Build(plan, items, vanilla, engine_base(root), reading, type_pulls(plan, set(reading)))


def plan_outputs(mod_state, root: Path = ROOT) -> dict[Path, str]:
    b = build(mod_state, root)
    return {
        INJECTS_OUT: render_injects(b.plan, b.items, b.vanilla, b.base),
        VALUES_OUT: render_values(b.plan, b.items, b.base) + render_inv_read(b.plan, b.pulls),
        EFFECTS_OUT: render_effects(b.plan, b.pulls, b.reading),
    }


def regenerate(mod_state=None, *, root: Path = ROOT, dry_run: bool = False) -> dict:
    """Post-load entry point (server/post_load.py's POST_LOAD_REGENERATORS) and CLI body.

    Writes a file only when its content changed, with one UTF-8 BOM.
    """
    if mod_state is None:
        mod_state = pa.load_state(root)
    changed = []
    for relative, text in plan_outputs(mod_state, root).items():
        target = root / relative
        expected = text.encode("utf-8-sig")
        if not target.exists() or target.read_bytes() != expected:
            changed.append(str(relative))
            if not dry_run:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(expected)
    return {"changed": bool(changed), "changed_files": changed}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="report what would change; write nothing")
    mode.add_argument("--check", action="store_true", help="exit 1 if any output is stale")
    args = parser.parse_args(argv)
    result = regenerate(dry_run=args.dry_run or args.check)
    verb = "stale" if args.check else "would write" if args.dry_run else "wrote"
    for path in result["changed_files"]:
        print(f"{verb}: {path}")
    if not result["changed"]:
        print("concession pull: current")
    return int(args.check and result["changed"])


if __name__ == "__main__":
    raise SystemExit(main())
