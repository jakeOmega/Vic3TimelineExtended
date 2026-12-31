"""Restate vanilla's interest group pop_weights with the mod's attraction
terms: the Petty Bourgeoisie's standard-of-living terms capped at the SoL
vanilla was tuned for, the Petty Bourgeoisie and the Trade Unions drawing on how
the country fares against its expectations, and education, minority status and
clergy moving people between groups.

Writes common/interest_groups/zz_te_ig_attraction.txt: one
``INJECT:<ig> = { pop_weight = { ... } }`` for each of the eight groups. An
injected script value replaces vanilla's whole field rather than adding to it
(read in game 2026-10-10 and 2026-10-25; docs/guides/scripting_best_practices.md),
so each block restates vanilla's lines, read from the game files, with these
changes (design: docs/superpowers/specs/2026-11-28-ig-attraction-expectations-design.md):

* **Petty Bourgeoisie, the cap (§ 6.1).** Each standard-of-living read in the
  four SoL-scaled terms is capped at a reference SoL: 10 for the lower strata
  (POP_BASE_ATTRACTION's lower-strata `if`, POP_CLERKS), 20 for the middle
  (the middle-strata `else_if`), and the pop's own (lower 10, anything else 20)
  for URBAN_POP. A pop below the reference is exactly as in vanilla. Vanilla's
  level gates (`standard_of_living > 10`, `>= 10`) stay. Any other SoL read
  raises, so a vanilla patch that adds one fails here rather than ship uncapped.
* **Both groups, boom and bust (§ 6.2).** Falling behind expectations adds to
  the Petty Bourgeoisie for middle-strata pops and to the Trade Unions for
  lower-strata ones; running ahead adds a little to the Petty Bourgeoisie for
  non-agricultural pops. The gap is read as max(gap, -shift), so a country
  whose expectations sit at the base game's (shift 0) has no bust. The terms
  go ahead of vanilla's multipliers (after URBAN_POP for the Petty Bourgeoisie,
  so British India's colonial-rule multiplier cuts them too; before
  LEADER_POPULARITY for the Trade Unions), so popularity, government and
  radicals scale them as they scale vanilla's terms.
* **Both groups, the per-pop term (§ 6.3).** At the end, after every vanilla
  multiplier: middle-strata radicals multiply the Petty Bourgeoisie's weight,
  lower-strata radicals the Trade Unions', and lower-strata loyalists the Petty
  Bourgeoisie's, each by at most 1.25.
* **Intelligentsia and Petty Bourgeoisie, education.** Professionals add to the
  Intelligentsia by how educated their state is (te_ig_edu, from the state's
  Letters and Science skills; 0 at a skill of 1, so nothing in 1836); lower-strata
  workers outside those professions add to the Petty Bourgeoisie by how educated
  the country is and how much less their own state is.
* **Every group, minority status.** Once the country knows Human Rights, a pop
  below full acceptance is drawn to any group that approves of Minority Rights
  Protection, by how far below and by its literacy. The group's own stance
  decides, so no group, culture or country is named.
* **The Devout, clergy.** After vanilla's literacy term: a state with more
  clergy for its workers than the country as a whole adds, one with fewer takes
  away, both by the pop's literacy.

It also writes common/interest_groups/00_devout.txt, a copy of vanilla's file
with one more way into the Devout's `pop_potential`: under Total Separation a
follower of any faith can back it, not only of the state religion. A trigger
field takes no INJECT (the engine refuses a second block), so the file at
vanilla's own path replaces vanilla's; the INJECTs of this file and of
ig_feminism.py still land on it. A colonial administration keeps vanilla's rule.

* **Petty Bourgeoisie, a `value = 0` line.** Vanilla's field opens with an
  `if` and has no `value` line; the restated one opens with `value = 0`, which
  changes nothing in game and makes paradox_file_parser replace the field as
  the engine does (an injected field with no `value` line on either side is
  merged like a modifier block; _is_script_value_field).

Every coefficient is a script value in
common/script_values/te_ig_attraction_values.txt, so tuning needs no rerun.

Run ``python3 scripts/generators/gen_ig_attraction.py [--check]`` on a machine
with the game; ``--check`` writes nothing and exits 1 when the committed file
is stale. It also runs on every full /reload (POST_LOAD_REGENERATORS; skipped
without the game files, VANILLA_FILE_REGENERATORS). The header records the game
version the lines came from; test_ig_attraction.py fails when it differs from
the committed vanilla snapshot's (vanilla_parsed/manifest.json), so a vanilla
patch forces a rerun. The same test holds the restated lines to the snapshot's
interest groups in values, descs, lines dropped or added, and order within one
key. The snapshot keeps no order across keys, so a restated step moved past a
term of another key passes CI: only --check (or the test's game-files
comparison, which skips without the game) catches it.

The committed file was first generated without the game, from vanilla 1.15.2's
two fields rebuilt from the whole 1.14.2 copies ig_feminism.py kept before #877
(commit 4ad11d6, common/interest_groups/00_*.txt) plus 1.15's three new blocks
placed by the snapshot. Both parse identical to the 1.15.2 snapshot; the first
run with the game confirms the cross-key order.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import path_constants  # noqa: E402
import vanilla_parsed  # noqa: E402
from ig_feminism import _code, _indent, _masked, field_lines  # noqa: E402
from gen_party_join_weights import top_level_chunks  # noqa: E402

OUTPUT_RELPATH = os.path.join("common", "interest_groups", "zz_te_ig_attraction.txt")
VALUES_RELPATH = os.path.join("common", "script_values", "te_ig_attraction_values.txt")

# The vanilla files the generator restates, and each group's key.
FILES = {
    "00_armed_forces.txt": "ig_armed_forces",
    "00_devout.txt": "ig_devout",
    "00_industrialists.txt": "ig_industrialists",
    "00_intelligentsia.txt": "ig_intelligentsia",
    "00_landowners.txt": "ig_landowners",
    "00_petty_bourgeoisie.txt": "ig_petty_bourgeoisie",
    "00_rural_folk.txt": "ig_rural_folk",
    "00_trade_unions.txt": "ig_trade_unions",
}

# The whole-file copy of vanilla's Devout, for its pop_potential.
DEVOUT_FILE = "00_devout.txt"
DEVOUT_RELPATH = os.path.join("common", "interest_groups", DEVOUT_FILE)

# The script values the generated terms read (te_ig_attraction_values.txt).
REF_LOWER = "te_ig_attraction_ref_lower"
REF_MIDDLE = "te_ig_attraction_ref_middle"
BUST_PB = "te_ig_attraction_bust_pb_weight"
BUST_TU = "te_ig_attraction_bust_tu_weight"
BOOM_PB = "te_ig_attraction_boom_pb_weight"
BUST_CAP = "te_ig_attraction_bust_cap"
BOOM_CAP = "te_ig_attraction_boom_cap"
PER_POP = "te_ig_attraction_per_pop_weight"
EDUCATED = "te_ig_attraction_educated_weight"
LEFT_BEHIND = "te_ig_attraction_left_behind_weight"
MINORITY = "te_ig_attraction_minority_weight"
MINORITY_CAP = "te_ig_attraction_minority_cap"
CLERGY = "te_ig_attraction_clergy_weight"

# The desc keys of the new terms (localization: te_ig_attraction_l_english.yml).
DESC_BEHIND = "te_ig_attraction_behind_expectations"
DESC_AHEAD = "te_ig_attraction_ahead_of_expectations"
DESC_RADICAL_MIDDLE = "te_ig_attraction_radicalized_middle_class"
DESC_RADICAL_WORKERS = "te_ig_attraction_radicalized_workers"
DESC_CONTENT_WORKERS = "te_ig_attraction_content_workers"
DESC_EDUCATED = "te_ig_attraction_educated"
DESC_LEFT_BEHIND = "te_ig_attraction_left_behind"
DESC_MINORITY = "te_ig_attraction_equal_rights"
DESC_CLERGY = "te_ig_attraction_clergy"
NEW_DESCS = (
    DESC_BEHIND, DESC_AHEAD, DESC_RADICAL_MIDDLE, DESC_RADICAL_WORKERS, DESC_CONTENT_WORKERS,
    DESC_EDUCATED, DESC_LEFT_BEHIND, DESC_MINORITY, DESC_CLERGY,
)
TT_FREE_CHURCHES = "te_ig_devout_free_churches_tt"

# A state's (and the country's) education, 0 to 1, and a state's clergy for its
# workers against the country's (te_ig_attraction_effects.txt).
EDU = "te_ig_edu"
CLERGY_VAR = "te_ig_clergy"

# The professions education turns into Intelligentsia supporters.
EDUCATED_PROFESSIONS = ("academics", "bureaucrats", "clergymen", "clerks", "engineers")

# The SoL expectations variables (sol_expectations_effects.txt), on the country.
GAP = "sol_expectations_gap_cached"
SHIFT = "sol_expectations_shift"

# The vanilla term each group's added terms are placed against.
PB_AFTER_DESC = "URBAN_POP"
BEFORE_DESC = "LEADER_POPULARITY"

# The line a field with no value line of its own opens with (see the module docstring).
VALUE_LINE_NOTE = "# by the generator: vanilla's field has no value line"
VALUE_LINE = f"value = 0 {VALUE_LINE_NOTE}"

_NON_AGRICULTURAL = [
    "NOR = {",
    "pop_employment_building_group = bg_agriculture",
    "pop_employment_building_group = bg_ranching",
    "pop_employment_building_group = bg_plantations",
    "}",
]

# The note on the `{` of a step cap_chunk turned into a block, so uncap_chunk
# can tell it from a block vanilla wrote.
WRAP_NOTE = "# by the generator: vanilla reads standard_of_living bare here"

# A read of standard of living as a value (`add = standard_of_living`), as
# against a level gate (`standard_of_living > 10`).
_SOL_READ = re.compile(r"^(\w+)\s*=\s*((?:this\.)?standard_of_living)\b\s*(#.*)?$")

HEADER = """# AUTO-GENERATED by scripts/generators/gen_ig_attraction.py - Do not edit manually
# Restated from vanilla {version}.
#
# Each pop_weight restates vanilla's lines with the mod's attraction terms
# (docs/systems/mod_systems/sol_expectations.md, "Interest Group Attraction"):
# the Petty Bourgeoisie's standard-of-living reads capped at a reference SoL,
# boom and bust from the SoL expectations gap, a small per-pop term from
# radicals and loyalists, and the pull of education, of minority status and of
# the clergy. An injected pop_weight replaces vanilla's whole
# field, so leaving vanilla's lines out would drop them. The coefficients are
# script values in common/script_values/te_ig_attraction_values.txt. The zz_
# prefix sorts this file after the vanilla files it injects into.
"""


DEVOUT_HEADER = """# AUTO-GENERATED by scripts/generators/gen_ig_attraction.py - Do not edit manually
# Vanilla {version}'s file of the same name, which this one replaces, with one branch more in the Devout's pop_potential
# (marked there). A trigger field takes no INJECT, hence the whole copy. The mod's other changes to the Devout are INJECTs
# (zz_te_ig_attraction.txt, zz_te_ig_female_chance.txt).
"""


def interest_group_key(text):
    """The interest group a vanilla file defines (its first top-level key)."""
    match = re.search(r"^(ig_\w+)\s*=\s*\{", _masked(text), flags=re.MULTILINE)
    if not match:
        raise ValueError("no interest group defined")
    return match.group(1)


def _names_desc(chunk, desc):
    return re.search(rf'desc\s*=\s*"?{re.escape(desc)}"?(\s|$|\}})', "\n".join(chunk)) is not None


def _opens(chunk, keyword):
    return re.match(rf"{keyword}\s*=", _code(chunk[0]).strip()) is not None


def _cap_lines(ref):
    return [f"max = {ref}"]


def _urban_cap_lines():
    """The urban term's cap: the pop's own reference, lower or the rest."""
    return [
        "if = {",
        "limit = { strata = lower }",
        f"max = {REF_LOWER}",
        "}",
        "else = {",
        f"max = {REF_MIDDLE}",
        "}",
    ]


def _pb_cap_for(chunk):
    """The cap lines for the SoL reads in one top-level chunk of the Petty
    Bourgeoisie's pop_weight, or None for a chunk with no rule."""
    if _names_desc(chunk, "POP_BASE_ATTRACTION"):
        code = "\n".join(_code(line) for line in chunk)
        if _opens(chunk, "if") and re.search(r"\bstrata\s*=\s*lower\b", code):
            return _cap_lines(REF_LOWER)
        if _opens(chunk, "else_if") and "pop_typically_counts_as_middle_strata" in code:
            return _cap_lines(REF_MIDDLE)
        return None
    if _names_desc(chunk, "POP_CLERKS"):
        return _cap_lines(REF_LOWER)
    if _names_desc(chunk, "URBAN_POP"):
        return _urban_cap_lines()
    return None


def cap_chunk(chunk, cap):
    """`chunk` with each SoL read capped by `cap` (lines): `value = SoL` gains
    the cap after it, and any other step on SoL (`add = SoL`) becomes a block
    with the capped value in it."""
    out = []
    for line in chunk:
        match = _SOL_READ.match(line.strip())
        if not match:
            out.append(line)
            continue
        key, read, comment = match.group(1), match.group(2), match.group(3)
        value_line = f"value = {read}" + (f" {comment}" if comment else "")
        if key == "value":
            out += [value_line, *cap]
        else:
            out += [f"{key} = {{ {WRAP_NOTE}", value_line, *cap, "}"]
    return out


def uncap_chunk(chunk):
    """cap_chunk's inverse, for any of its caps."""
    caps = [_cap_lines(REF_LOWER), _cap_lines(REF_MIDDLE), _urban_cap_lines()]
    out = []
    i = 0
    while i < len(chunk):
        line = chunk[i]
        match = _SOL_READ.match(line.strip())
        if match and match.group(1) == "value":
            cap = next((c for c in caps if chunk[i + 1 : i + 1 + len(c)] == c), None)
            if cap is not None:
                wrapped = out and out[-1].endswith(" = { " + WRAP_NOTE)
                if wrapped:
                    if chunk[i + 1 + len(cap) : i + 2 + len(cap)] != ["}"]:
                        raise ValueError(f"a wrapped standard-of-living step is altered: {out[-1]}")
                    key = out.pop()[: -len(" = { " + WRAP_NOTE)]
                    out.append(line.replace("value = ", f"{key} = ", 1))
                    i += len(cap) + 2
                else:
                    out.append(line)
                    i += len(cap) + 1
                continue
        out.append(line)
        i += 1
    return out


def sol_reads(lines):
    """The lines in `lines` that read standard of living as a value."""
    return [line for line in lines if _SOL_READ.match(line.strip())]


def _has_both_vars():
    return [
        "owner = {",
        f"has_variable = {GAP}",
        f"has_variable = {SHIFT}",
        f"var:{GAP} < 0",
        f"var:{SHIFT} > 0",
        "}",
    ]


def bust_term_lines(strata, weight):
    """The bust term: `weight` x min(-gap, shift, cap) for pops of `strata`,
    while the gap is negative and the shift above 0 (g = max(gap, -shift))."""
    return [
        "# Timeline Extended: falling behind expectations (SoL expectations gap,",
        "# read as max(gap, -shift): no bust while expectations sit at the base game's).",
        "if = {",
        "limit = {",
        f"strata = {strata}",
        *_has_both_vars(),
        "}",
        "add = {",
        f'desc = "{DESC_BEHIND}"',
        f"value = owner.var:{GAP}",
        "multiply = -1",
        f"max = owner.var:{SHIFT}",
        f"max = {BUST_CAP}",
        f"multiply = {weight}",
        "}",
        "}",
    ]


def boom_term_lines():
    """The boom term: C x min(gap, cap) for non-agricultural pops while the gap is positive."""
    return [
        "# Timeline Extended: ahead of expectations (SoL expectations gap).",
        "if = {",
        "limit = {",
        *_NON_AGRICULTURAL,
        "owner = {",
        f"has_variable = {GAP}",
        f"var:{GAP} > 0",
        "}",
        "}",
        "add = {",
        f'desc = "{DESC_AHEAD}"',
        f"value = owner.var:{GAP}",
        f"max = {BOOM_CAP}",
        f"multiply = {BOOM_PB}",
        "}",
        "}",
    ]


def per_pop_term_lines(strata, fraction, desc):
    """The per-pop term: x (1 + 0.25 x `fraction`) for pops of `strata`."""
    return [
        f"# Timeline Extended: {strata}-strata {fraction.split('_')[1]}s, at most x1.25.",
        "if = {",
        "limit = {",
        f"strata = {strata}",
        f"{fraction} > 0",
        "}",
        "multiply = {",
        f'desc = "{desc}"',
        f"value = {fraction}",
        f"multiply = {PER_POP}",
        "add = 1",
        "}",
        "}",
    ]


def educated_term_lines():
    """The Intelligentsia's education term: a professional's state's education."""
    return [
        "# Timeline Extended: professionals of an educated state (its Letters and Science).",
        "if = {",
        "limit = {",
        "OR = {",
        *[f"is_pop_type = {profession}" for profession in EDUCATED_PROFESSIONS],
        "}",
        f"state = {{ has_variable = {EDU} }}",
        "}",
        "add = {",
        f'desc = "{DESC_EDUCATED}"',
        f"value = state.var:{EDU}",
        f"multiply = {EDUCATED}",
        "}",
        "}",
    ]


def left_behind_term_lines():
    """The Petty Bourgeoisie's education term: the country's education x what
    the worker's own state lacks (a state with no figure has none)."""
    return [
        "# Timeline Extended: workers without the schooling an educated country runs on.",
        "if = {",
        "limit = {",
        "strata = lower",
        "NOR = {",
        *[f"is_pop_type = {profession}" for profession in EDUCATED_PROFESSIONS],
        "}",
        f"owner = {{ has_variable = {EDU} }}",
        "}",
        "add = {",
        f'desc = "{DESC_LEFT_BEHIND}"',
        "value = 1",
        "if = {",
        f"limit = {{ state = {{ has_variable = {EDU} }} }}",
        f"subtract = state.var:{EDU}",
        "}",
        f"multiply = owner.var:{EDU}",
        f"multiply = {LEFT_BEHIND}",
        "}",
        "}",
    ]


def minority_term_lines():
    """Every group's minority term: x (1 + weight x literacy x what the pop's
    acceptance lacks of 100), while the group approves of Minority Rights
    Protection and the country knows Human Rights, which unlocks that law."""
    return [
        "# Timeline Extended: the less accepted look to a group that would protect them.",
        "if = {",
        "limit = {",
        "pop_acceptance < 100",
        "owner = { has_technology_researched = human_rights }",
        "scope:interest_group ?= {",
        "law_stance = {",
        "law = law_type:law_minority_rights_protection",
        "value > neutral",
        "}",
        "}",
        "}",
        "multiply = {",
        f'desc = "{DESC_MINORITY}"',
        "value = 100",
        "subtract = pop_acceptance",
        "divide = 100",
        "multiply = literacy_rate",
        f"multiply = {MINORITY}",
        f"max = {MINORITY_CAP}",
        "add = 1",
        "}",
        "}",
    ]


def clergy_term_lines():
    """The Devout's clergy term, by the pop's literacy like vanilla's own."""
    return [
        "# Timeline Extended: a state's clergy for its workers, against the country's.",
        "if = {",
        f"limit = {{ state = {{ has_variable = {CLERGY_VAR} }} }}",
        "add = {",
        f'desc = "{DESC_CLERGY}"',
        f"value = state.var:{CLERGY_VAR}",
        "multiply = literacy_rate",
        f"multiply = {CLERGY}",
        "}",
        "}",
    ]


def pb_terms():
    """The Petty Bourgeoisie's new terms: (after URBAN_POP, at the end)."""
    middle = [*bust_term_lines("middle", BUST_PB), *boom_term_lines(), *left_behind_term_lines()]
    end = [
        *per_pop_term_lines("middle", "pop_radical_fraction", DESC_RADICAL_MIDDLE),
        *per_pop_term_lines("lower", "pop_loyalist_fraction", DESC_CONTENT_WORKERS),
        *minority_term_lines(),
    ]
    return middle, end


def tu_terms():
    """The Trade Unions' new terms: (before LEADER_POPULARITY, at the end)."""
    return (
        bust_term_lines("lower", BUST_TU),
        [*per_pop_term_lines("lower", "pop_radical_fraction", DESC_RADICAL_WORKERS), *minority_term_lines()],
    )


def group_terms(key):
    """Group `key`'s terms, in the order they stand in its field."""
    if key == "ig_petty_bourgeoisie":
        return pb_terms()
    if key == "ig_trade_unions":
        return tu_terms()
    if key == "ig_intelligentsia":
        return educated_term_lines(), minority_term_lines()
    if key == "ig_devout":
        return clergy_term_lines(), minority_term_lines()
    if key in FILES.values():
        return (minority_term_lines(),)
    raise ValueError(f"no attraction terms for {key}")


def _one_index(chunks, desc):
    found = [i for i, chunk in enumerate(chunks) if _names_desc(chunk, desc)]
    if len(found) != 1:
        raise ValueError(f"expected one {desc} term, found {len(found)}")
    return found[0]


def _skip_branches(chunks, i):
    """The index past the if/else_if/else chain that chunk `i` is part of."""
    i += 1
    while i < len(chunks) and re.match(r"(else_if|else)\s*=", _code(chunks[i][0]).strip()):
        i += 1
    return i


def restate(lines, key):
    """Vanilla's pop_weight lines for group `key` with the mod's terms."""
    chunks = top_level_chunks(lines)
    if key == "ig_petty_bourgeoisie":
        capped = []
        for chunk in chunks:
            if sol_reads(chunk):
                cap = _pb_cap_for(chunk)
                if cap is None:
                    raise ValueError(f"a standard-of-living read with no cap rule: {chunk[0]} {sol_reads(chunk)}")
                chunk = cap_chunk(chunk, cap)
            capped.append(chunk)
        chunks = capped
        middle, end = pb_terms()
        at = _skip_branches(chunks, _one_index(chunks, PB_AFTER_DESC))
        chunks.insert(at, middle)
        chunks.append(end)
    else:
        *before, end = group_terms(key)
        for term in before:
            chunks.insert(_one_index(chunks, BEFORE_DESC), term)
        chunks.append(end)
    if not any(re.match(r"value\s*=", _code(chunk[0]).strip()) for chunk in chunks):
        chunks.insert(0, [VALUE_LINE])
    return [line for chunk in chunks for line in chunk]


def unrestate(lines, key):
    """restate's inverse: `lines` (a restated pop_weight, stripped) without the
    mod's terms and caps. The tests rebuild vanilla's lines from the committed
    file with it. Raises when a term is missing or altered."""
    out = list(lines)
    terms = group_terms(key)
    for term in terms:
        at = next((i for i in range(len(out)) if out[i : i + len(term)] == term), None)
        if at is None:
            raise ValueError(f"{key}: a term is missing or altered: {term[:3]}")
        del out[at : at + len(term)]
    if out and out[0] == VALUE_LINE:
        out = out[1:]
    return [line for chunk in top_level_chunks(out) for line in uncap_chunk(chunk)]


def build_inject(vanilla_text):
    """One INJECT block restating the group's pop_weight with the terms."""
    key = interest_group_key(vanilla_text)
    body = restate(field_lines(vanilla_text, "pop_weight"), key)
    lines = [f"INJECT:{key} = {{"]
    lines += _indent(["pop_weight = {", *body, "}"], 1)
    lines.append("}")
    return "\n".join(lines)


def build_file(input_dir, version):
    """The whole generated file, from the vanilla interest-group files in
    `input_dir` of game version `version`."""
    blocks = []
    for filename in FILES:
        with open(os.path.join(input_dir, filename), encoding="utf-8-sig") as file:
            blocks.append(build_inject(file.read()))
    return HEADER.format(version=version) + "\n" + "\n\n".join(blocks) + "\n"


def _free_churches_lines(indent):
    """The branch the Devout's pop_potential gains."""
    lines = [
        "# Timeline Extended: with church and state fully apart, the Devout is every faith's",
        "AND = {",
        "custom_tooltip = {",
        f"text = {TT_FREE_CHURCHES}",
        "owner = {",
        "has_law_or_variant = law_type:law_total_separation",
        "NOT = { has_law_or_variant = law_type:law_colonial_administration }",
        "}",
        "}",
        "}",
    ]
    return _indent(lines, indent)


def build_devout(vanilla_text, version):
    """Vanilla's 00_devout.txt with the branch added to pop_potential's OR."""
    anchor = re.compile(r"^(\tpop_potential = \{\n\t\tOR = \{\n)(\t\t\thas_state_religion = yes\n)", re.MULTILINE)
    text = vanilla_text.replace("\r\n", "\n")
    text, count = anchor.subn(lambda m: m[1] + m[2] + "\n".join(_free_churches_lines(3)) + "\n", text)
    if count != 1:
        raise ValueError("the Devout's pop_potential no longer opens as expected: read vanilla's 00_devout.txt")
    return DEVOUT_HEADER.format(version=version) + text.rstrip("\n") + "\n"


def vanilla_interest_groups_dir():
    return os.path.join(path_constants.base_game_path, "game", "common", "interest_groups")


def outputs(input_dir, version):
    """{path relative to the mod: text} of everything this writes."""
    with open(os.path.join(input_dir, DEVOUT_FILE), encoding="utf-8-sig") as file:
        devout = build_devout(file.read(), version)
    return {OUTPUT_RELPATH: build_file(input_dir, version), DEVOUT_RELPATH: devout}


def _current(relpath):
    path = ROOT / relpath
    return path.read_text(encoding="utf-8-sig") if path.exists() else None


def _write(relpath, text):
    # `utf-8-sig` writes the one leading BOM the engine expects.
    with open(ROOT / relpath, "w", encoding="utf-8-sig", newline="\n") as file:
        file.write(text)


def regenerate(mod_state=None):
    """Auto-run entrypoint invoked by mod_state_server post-load. The chain
    calls it only with the game files on disk (VANILLA_FILE_REGENERATORS)."""
    version = vanilla_parsed.live_game_version(path_constants.base_game_path)
    if version is None:
        raise RuntimeError("no game version found (launcher/launcher-settings.json)")
    for relpath, text in outputs(vanilla_interest_groups_dir(), version).items():
        if _current(relpath) != text:
            _write(relpath, text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--check", action="store_true", help="exit 1 if a committed file is stale")
    args = parser.parse_args(argv)
    version = vanilla_parsed.live_game_version(path_constants.base_game_path)
    if version is None:
        print("No game version found (launcher/launcher-settings.json); is the game installed?")
        return 1
    stale = 0
    for relpath, text in outputs(vanilla_interest_groups_dir(), version).items():
        if not args.check:
            _write(relpath, text)
            print(f"Wrote {relpath}.")
        elif _current(relpath) != text:
            print(f"{relpath} is stale: run scripts/generators/gen_ig_attraction.py")
            stale = 1
        else:
            print(f"{relpath} is current.")
    return stale


if __name__ == "__main__":
    sys.exit(main())
