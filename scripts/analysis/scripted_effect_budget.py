#!/usr/bin/env python3
"""Count the mod's scripted effects against the largest total measured to load.

Vanilla 1.15.2 had a line (measured in the running game on 2026-11-30): the game
never finished loading once vanilla and every loaded mod together defined about
8,190 top-level scripted effects. The load stopped right after the game-rules
line of the log, CPU busy, memory flat, and nothing was logged. Only the number
of definitions under `common/scripted_effects/` counted: with this counter's
figures for vanilla, the mod and the QA harness, a total of 8,189 loaded and
8,190 hung (LOADED_ON_1_15_2, HUNG_ON_1_15_2).

Vanilla 1.15.3 has no such line as far as it was measured (2026-12-01, issue
#2237): five harness sessions loaded totals of 7,200, 8,195, 16,390, 40,000 and
70,000, the dummies past the old line ran their own bodies, and nothing hung.
So scripted effects are no longer scarce. The budget is now the edge of what was
measured (MEASURED_LOADS, less vanilla's, the harness's and a reserve for other
mods), and `--check` failing there is a guard against a generator that writes
one effect per entity and runs away, not a known limit of the engine. Two
things follow from the old line all the same: once vanilla, the mod and the
harness together pass it, the mod no longer loads on a game older than 1.15.3
(the report says so), and a vanilla patch could bring a line back (the patch
runbook's § 6b and `effect_ceiling_probe.py` re-measure it).

Parameterizing a family of effects that differ only in a key is still the better
script, since one body is easier to maintain than forty, and `--families` lists
the candidates; it is no longer a requirement.

    python3 scripts/analysis/scripted_effect_budget.py             # the count, the budget, the largest files
    python3 scripts/analysis/scripted_effect_budget.py --check     # exit 1 over budget (preflight, CI)
    python3 scripts/analysis/scripted_effect_budget.py --families  # families one parameterized effect could replace

The lesson: docs/guides/scripting_best_practices.md, "Vanilla 1.15.3 Loads
70,000 Scripted Effects Without a Hang; 1.15.2 Hung at 8,190".
"""
from __future__ import annotations

import argparse
import collections
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
EFFECTS_DIR = "common/scripted_effects"

# What the game showed. The totals are this counter's: vanilla's effects, the mod's and the harness overlay's.
VANILLA_VERSION = "1.15.3"
VANILLA_EFFECTS = 1383   # game/common/scripted_effects at VANILLA_VERSION (test_scripted_effect_budget.py re-counts
                         # it wherever the game is installed)
MEASURED_ON = "1.15.3"   # the game version MEASURED_LOADS and MEASURED_HANGS were measured on (2026-12-01, #2237)
MEASURED_LOADS = 70000   # the largest total seen to load: the largest the re-measure tried
MEASURED_HANGS = None    # the smallest total seen to hang, None when none did (none up to MEASURED_LOADS on 1.15.3)

# History: vanilla 1.15.2's line (2026-11-30). 1.15.3 loads far past it, so a mod whose total passes it loads only on
# 1.15.3 or later.
LOADED_ON_1_15_2 = 8189
HUNG_ON_1_15_2 = 8190

# What the mod leaves for everyone else.
HARNESS_SLOTS_AND_FIXED = 32   # game_qa's overlay: its spare setup slots, te_qa_pad and te_qa_loaded (the test holds
                               # this to game_qa.overlay)
HARNESS_SETUPS = 18            # setups named at `start`, one effect each
OTHER_MODS = 450               # other mods in a player's playset, and any miscount of the three figures above
                               # (the owner, 2026-11-30, under the 1.15.2 line: about 500 left for other mods "seems
                               # reasonable for now"; release 1.4.0 left about 870, and main had 24 that night)

_STRING = re.compile(r'"[^"\n]*"')
_COMMENT = re.compile(r"#[^\n]*")
_TOKEN = re.compile(r"[{}]|(?:^|(?<=[\s}]))((?:[A-Z_]+:)?[A-Za-z_][A-Za-z0-9_.\-]*)\s*=\s*(?=\{)")
# A merge directive that names an effect defined elsewhere adds none.
_EXTENDS = ("REPLACE:", "INJECT:", "TRY_REPLACE:", "TRY_INJECT:")


def mod_budget() -> int:
    """The most scripted effects the mod may define: the largest total measured to load, less everyone else's."""
    return MEASURED_LOADS - VANILLA_EFFECTS - HARNESS_SLOTS_AND_FIXED - HARNESS_SETUPS - OTHER_MODS


def strip(text: str) -> str:
    """`text` without its quoted strings' contents and its comments, so that a brace or a `#` inside either is not
    read as script."""
    return _COMMENT.sub("", _STRING.sub('""', text))


def definitions(text: str) -> list[tuple[str, str]]:
    """(name, body) of every top-level `name = { ... }` in a script file's text, in file order. The body is the
    stripped text between the braces."""
    text = strip(text.lstrip("﻿"))
    out, depth, name, start = [], 0, None, 0
    for match in _TOKEN.finditer(text):
        token = match.group(0)
        if token == "{":
            depth += 1
            if depth == 1 and name is not None:
                start = match.end()
        elif token == "}":
            depth -= 1
            if depth == 0 and name is not None:
                out.append((name, text[start:match.start()]))
                name = None
        elif depth == 0:
            name = match.group(1)
    return out


def effect_names(text: str) -> list[str]:
    """The top-level effects a file's text defines, leaving out a block that only replaces or extends one."""
    return [name for name, _ in definitions(text) if not name.startswith(_EXTENDS)]


def count_tree(root: Path) -> dict[str, list[str]]:
    """File name -> the effects it defines, for every file under `root`'s scripted-effects folder."""
    return {path.name: effect_names(path.read_text(encoding="utf-8-sig", errors="replace"))
            for path in sorted((root / EFFECTS_DIR).glob("*.txt"))}


def total(by_file: dict[str, list[str]]) -> int:
    """Distinct names: the engine drops a second definition of a name."""
    return len({name for names in by_file.values() for name in names})


def families(text: str, at_least: int = 4) -> list[tuple[str, int, int]]:
    """(prefix, members, tokens in a body) for each family of effects in a file's text whose bodies are identical
    once the part of the name after a shared prefix is swapped for a placeholder: each family could be one
    parameterized effect. Longest prefix first, so a name is claimed once."""
    defs = {name: " ".join(body.split()) for name, body in definitions(text)}
    prefixes = collections.Counter()
    for name in defs:
        parts = name.split("_")
        for cut in range(1, len(parts)):
            prefixes["_".join(parts[:cut]) + "_"] += 1
    used: set[str] = set()
    found = []
    for prefix, count in sorted(prefixes.items(), key=lambda item: (-len(item[0]), -item[1])):
        if count < at_least:
            continue
        groups = collections.defaultdict(list)
        for name, body in defs.items():
            if name in used or not name.startswith(prefix):
                continue
            key = name[len(prefix):]
            if len(key) < 2:
                continue
            swapped = body.replace("_" + key, "_@").replace(key + "_", "@_")
            swapped = re.sub(r"(?<![A-Za-z0-9])" + re.escape(key) + r"(?![A-Za-z0-9])", "@", swapped)
            groups[swapped].append(name)
        for swapped, members in groups.items():
            if len(members) >= at_least:
                found.append((prefix, len(members), len(swapped.split())))
                used.update(members)
    return sorted(found, key=lambda family: -family[1])


def with_harness(count: int) -> int:
    """The total a QA harness run of a mod of `count` effects loads: vanilla's, the mod's, and the harness's own with
    the setups the budget allows for."""
    return count + VANILLA_EFFECTS + HARNESS_SLOTS_AND_FIXED + HARNESS_SETUPS


def report(by_file: dict[str, list[str]], top: int = 10) -> str:
    count, budget = total(by_file), mod_budget()
    if MEASURED_HANGS is None:
        measured = (f"The budget is the edge of what was measured, not a known limit: on vanilla {MEASURED_ON} a "
                    f"total of {MEASURED_LOADS:,} loaded and none was seen to hang.")
    else:
        measured = (f"On vanilla {MEASURED_ON} a total of {MEASURED_LOADS:,} loaded and {MEASURED_HANGS:,} hung while "
                    f"loading.")
    lines = [
        f"Scripted effects in the mod: {count:,} of a budget of {budget:,} "
        f"({budget - count:,} to spare)." if count <= budget else
        f"Scripted effects in the mod: {count:,}, which is {count - budget:,} over the budget of {budget:,}.",
        f"{measured} Vanilla {VANILLA_VERSION} has {VANILLA_EFFECTS:,}, the QA harness adds "
        f"{HARNESS_SLOTS_AND_FIXED} and a setup each, and {OTHER_MODS} are left for a player's other mods.",
    ]
    together = with_harness(count)
    if together > LOADED_ON_1_15_2:
        lines.append(
            f"Vanilla, the mod and the QA harness together define {together:,}, past the {HUNG_ON_1_15_2:,} at which "
            f"vanilla 1.15.2 hung while loading: the mod no longer loads on a game older than 1.15.3.")
    lines.append("Largest files:")
    for name, names in sorted(by_file.items(), key=lambda item: -len(item[1]))[:top]:
        lines.append(f"  {len(names):6,}  {name}")
    return "\n".join(lines)


FIX = (
    "The mod defines more scripted effects than any total measured to load. No limit is known past it, but at this\n"
    "size the likelier cause is a generator writing one effect per entity than a mod meant to be this large:\n"
    "  - a generated file writes a parameterized effect, never one effect per entity;\n"
    "  - a family of effects that differ only in a key (one per site, culture, good) becomes one effect that takes\n"
    "    the key as a parameter; `--families` lists the families whose bodies are already identical.\n"
    "If the size is meant, measure it first (scripts/analysis/effect_ceiling_probe.py, a game session the owner\n"
    "agrees to) and raise MEASURED_LOADS to what loaded.\n"
    "docs/guides/scripting_best_practices.md, \"Vanilla 1.15.3 Loads 70,000 Scripted Effects Without a Hang; 1.15.2\n"
    "Hung at 8,190\"."
)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="the mod checkout to count (default: this one)")
    parser.add_argument("--check", action="store_true", help="exit 1 when the mod is over its budget")
    parser.add_argument("--families", action="store_true",
                        help="list families of effects that one parameterized effect could replace")
    args = parser.parse_args(argv)
    by_file = count_tree(args.root)
    if not by_file:
        print(f"No files under {args.root / EFFECTS_DIR}: nothing was counted.")
        return 1
    print(report(by_file))
    if args.families:
        saved = 0
        print("\nFamilies with identical bodies apart from the key in the name (prefix, members, tokens a body):")
        for path in sorted((args.root / EFFECTS_DIR).glob("*.txt")):
            found = families(path.read_text(encoding="utf-8-sig", errors="replace"))
            for prefix, members, tokens in found:
                print(f"  {path.name}: {prefix}<key>  x{members}  ({tokens} tokens)")
                saved += members - 1
        print(f"One parameterized effect per family would free {saved:,}.")
    if args.check and total(by_file) > mod_budget():
        print("\n" + FIX)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
