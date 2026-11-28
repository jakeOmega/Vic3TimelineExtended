"""Restate vanilla's Petty Bourgeoisie and Trade Unions pop_weight with the
mod's attraction terms: the Petty Bourgeoisie's standard-of-living terms capped
at the SoL vanilla was tuned for, and both groups drawing on how the country
fares against its expectations.

Writes common/interest_groups/zz_te_ig_attraction.txt: one
``INJECT:<ig> = { pop_weight = { ... } }`` for each of the two groups. An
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
    "00_petty_bourgeoisie.txt": "ig_petty_bourgeoisie",
    "00_trade_unions.txt": "ig_trade_unions",
}

# The script values the generated terms read (te_ig_attraction_values.txt).
REF_LOWER = "te_ig_attraction_ref_lower"
REF_MIDDLE = "te_ig_attraction_ref_middle"
BUST_PB = "te_ig_attraction_bust_pb_weight"
BUST_TU = "te_ig_attraction_bust_tu_weight"
BOOM_PB = "te_ig_attraction_boom_pb_weight"
BUST_CAP = "te_ig_attraction_bust_cap"
BOOM_CAP = "te_ig_attraction_boom_cap"
PER_POP = "te_ig_attraction_per_pop_weight"

# The desc keys of the new terms (localization: te_ig_attraction_l_english.yml).
DESC_BEHIND = "te_ig_attraction_behind_expectations"
DESC_AHEAD = "te_ig_attraction_ahead_of_expectations"
DESC_RADICAL_MIDDLE = "te_ig_attraction_radicalized_middle_class"
DESC_RADICAL_WORKERS = "te_ig_attraction_radicalized_workers"
DESC_CONTENT_WORKERS = "te_ig_attraction_content_workers"
NEW_DESCS = (DESC_BEHIND, DESC_AHEAD, DESC_RADICAL_MIDDLE, DESC_RADICAL_WORKERS, DESC_CONTENT_WORKERS)

# The SoL expectations variables (sol_expectations_effects.txt), on the country.
GAP = "sol_expectations_gap_cached"
SHIFT = "sol_expectations_shift"

# The vanilla term each group's boom and bust terms are placed against.
PB_AFTER_DESC = "URBAN_POP"
TU_BEFORE_DESC = "LEADER_POPULARITY"

# The line the Petty Bourgeoisie's field opens with (see the module docstring).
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
# (docs/superpowers/specs/2026-11-28-ig-attraction-expectations-design.md):
# the Petty Bourgeoisie's standard-of-living reads capped at a reference SoL,
# boom and bust from the SoL expectations gap, and a small per-pop term from
# radicals and loyalists. An injected pop_weight replaces vanilla's whole
# field, so leaving vanilla's lines out would drop them. The coefficients are
# script values in common/script_values/te_ig_attraction_values.txt. The zz_
# prefix sorts this file after the vanilla files it injects into.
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


def pb_terms():
    """The Petty Bourgeoisie's new terms: (after URBAN_POP, at the end)."""
    middle = [*bust_term_lines("middle", BUST_PB), *boom_term_lines()]
    end = [
        *per_pop_term_lines("middle", "pop_radical_fraction", DESC_RADICAL_MIDDLE),
        *per_pop_term_lines("lower", "pop_loyalist_fraction", DESC_CONTENT_WORKERS),
    ]
    return middle, end


def tu_terms():
    """The Trade Unions' new terms: (before LEADER_POPULARITY, at the end)."""
    return (
        bust_term_lines("lower", BUST_TU),
        per_pop_term_lines("lower", "pop_radical_fraction", DESC_RADICAL_WORKERS),
    )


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
        if not any(re.match(r"value\s*=", _code(chunk[0]).strip()) for chunk in chunks):
            chunks.insert(0, [VALUE_LINE])
    elif key == "ig_trade_unions":
        middle, end = tu_terms()
        chunks.insert(_one_index(chunks, TU_BEFORE_DESC), middle)
        chunks.append(end)
    else:
        raise ValueError(f"no attraction terms for {key}")
    return [line for chunk in chunks for line in chunk]


def unrestate(lines, key):
    """restate's inverse: `lines` (a restated pop_weight, stripped) without the
    mod's terms and caps. The tests rebuild vanilla's lines from the committed
    file with it. Raises when a term is missing or altered."""
    out = list(lines)
    if key == "ig_petty_bourgeoisie":
        terms = pb_terms()
    elif key == "ig_trade_unions":
        terms = tu_terms()
    else:
        raise ValueError(f"no attraction terms for {key}")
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


def vanilla_interest_groups_dir():
    return os.path.join(path_constants.base_game_path, "game", "common", "interest_groups")


def _write(text):
    # `utf-8-sig` writes the one leading BOM the engine expects.
    with open(ROOT / OUTPUT_RELPATH, "w", encoding="utf-8-sig", newline="\n") as file:
        file.write(text)


def regenerate(mod_state=None):
    """Auto-run entrypoint invoked by mod_state_server post-load. The chain
    calls it only with the game files on disk (VANILLA_FILE_REGENERATORS)."""
    version = vanilla_parsed.live_game_version(path_constants.base_game_path)
    if version is None:
        raise RuntimeError("no game version found (launcher/launcher-settings.json)")
    text = build_file(vanilla_interest_groups_dir(), version)
    output = ROOT / OUTPUT_RELPATH
    current = output.read_text(encoding="utf-8-sig") if output.exists() else None
    if current != text:
        _write(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--check", action="store_true", help="exit 1 if the committed file is stale")
    args = parser.parse_args(argv)
    version = vanilla_parsed.live_game_version(path_constants.base_game_path)
    if version is None:
        print("No game version found (launcher/launcher-settings.json); is the game installed?")
        return 1
    text = build_file(vanilla_interest_groups_dir(), version)
    output = ROOT / OUTPUT_RELPATH
    if args.check:
        current = output.read_text(encoding="utf-8-sig") if output.exists() else None
        if current != text:
            print(f"{OUTPUT_RELPATH} is stale: run scripts/generators/gen_ig_attraction.py")
            return 1
        print(f"{OUTPUT_RELPATH} is current.")
        return 0
    _write(text)
    print(f"Wrote {OUTPUT_RELPATH}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
