#!/usr/bin/env python3
"""Count the mod's scripted effects against the engine's ceiling.

Measured in the running game on 2026-11-30 (vanilla 1.15.2): the game never
finishes loading once vanilla and every loaded mod together define about 8,190
top-level scripted effects. The load stops right after the game-rules line of
the log ("Duplicated key free_construction ... 00_game_rules.txt"), CPU busy,
memory flat, and nothing is logged. Only the number of definitions under
`common/scripted_effects/` counts: with this counter's figures for vanilla, the
mod and the QA harness, a total of 8,189 loaded (58 empty dummy effects) and
8,190 hung (59), whichever file the dummies were in; an effects file with every
body blanked hung like the original; 900 extra scripted triggers loaded.

So every scripted effect the mod defines is taken from a fixed budget, shared
with vanilla, with the harness's own effects and with any other mod a player
runs. `--check` fails once the mod holds more than `mod_budget()`.

    python3 scripts/analysis/scripted_effect_budget.py             # the count, the budget, the largest files
    python3 scripts/analysis/scripted_effect_budget.py --check     # exit 1 over budget (preflight, CI)
    python3 scripts/analysis/scripted_effect_budget.py --families  # families one parameterized effect could replace

The lesson: docs/guides/scripting_best_practices.md, "The Game Hangs on Load
Once Vanilla and Its Mods Define About 8,190 Scripted Effects".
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
VANILLA_VERSION = "1.15.2"
VANILLA_EFFECTS = 1382   # game/common/scripted_effects at VANILLA_VERSION (test_scripted_effect_budget.py re-counts
                         # it wherever the game is installed)
MEASURED_LOADS = 8189    # the largest total seen to load
MEASURED_HANGS = 8190    # the smallest seen to hang

# What the mod leaves for everyone else.
HARNESS_SLOTS_AND_FIXED = 32   # game_qa's overlay: its spare setup slots, te_qa_pad and te_qa_loaded (the test holds
                               # this to game_qa.overlay)
HARNESS_SETUPS = 18            # setups named at `start`, one effect each
OTHER_MODS = 450               # other mods in a player's playset, and any miscount of the three figures above
                               # (the owner, 2026-11-30: about 500 left for other mods "seems reasonable for now";
                               # release 1.4.0 left about 870, and main had 24 the night this was measured)

_STRING = re.compile(r'"[^"\n]*"')
_COMMENT = re.compile(r"#[^\n]*")
_TOKEN = re.compile(r"[{}]|(?:^|(?<=[\s}]))((?:[A-Z_]+:)?[A-Za-z_][A-Za-z0-9_.\-]*)\s*=\s*(?=\{)")
# A merge directive that names an effect defined elsewhere adds none.
_EXTENDS = ("REPLACE:", "INJECT:", "TRY_REPLACE:", "TRY_INJECT:")


def mod_budget() -> int:
    """The most scripted effects the mod may define."""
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


def report(by_file: dict[str, list[str]], top: int = 10) -> str:
    count, budget = total(by_file), mod_budget()
    lines = [
        f"Scripted effects in the mod: {count:,} of a budget of {budget:,} "
        f"({budget - count:,} to spare)." if count <= budget else
        f"Scripted effects in the mod: {count:,}, which is {count - budget:,} over the budget of {budget:,}.",
        f"The game stops loading at a total of {MEASURED_HANGS:,}: vanilla {VANILLA_VERSION} has "
        f"{VANILLA_EFFECTS:,}, the QA harness adds {HARNESS_SLOTS_AND_FIXED} and a setup each, and "
        f"{OTHER_MODS} are left for a player's other mods.",
        "Largest files:",
    ]
    for name, names in sorted(by_file.items(), key=lambda item: -len(item[1]))[:top]:
        lines.append(f"  {len(names):6,}  {name}")
    return "\n".join(lines)


FIX = (
    "Past the ceiling the game hangs while loading and logs nothing, so free room before adding effects:\n"
    "  - a family of effects that differ only in a key (one per site, culture, good) becomes one effect that takes\n"
    "    the key as a parameter; `--families` lists the families whose bodies are already identical;\n"
    "  - an effect called from one place can be written out there;\n"
    "  - a generated file writes a parameterized effect, never one effect per entity.\n"
    "docs/guides/scripting_best_practices.md, \"The Game Hangs on Load Once Vanilla and Its Mods Define About\n"
    "8,190 Scripted Effects\"."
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
