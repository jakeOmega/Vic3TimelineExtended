#!/usr/bin/env python3
"""Count the mod's scripted effects against the line a player's game hangs at.

A player's game never finishes loading once vanilla and every loaded mod together define more than about 8,189
top-level scripted effects: only the definitions under `common/scripted_effects/` count, the load stops a few
seconds after the log's game-rules line, and nothing is logged. Vanilla 1.15.2 had the line (2026-11-30, a probe of
dummy effects: 8,189 loaded, 8,190 hung), and vanilla 1.15.3 has it too (2026-12-11: the owner's own launches hung
from the merge of #2535, which took the total from 8,184 to 8,200, and loaded again with 99 effects taken out; the
launcher, the launcher with -debug_mode, and the bare executable without Steam all hung).

QA-harness launches past the line are inconsistent on 1.15.3: they loaded 70,000 with dummy effects on 2026-12-01
(#2237) and the mod at 8,290 on 2026-12-11, and hung at 8,199 on 2026-12-12 (#2554). So a harness load past the line
proves nothing. The 2026-12-01 re-measure is why this budget stood at 68,117 for ten days while the mod grew from 5,724
to 6,875 effects.

The budget is the line less vanilla's effects and a reserve for a player's other mods. `--check` fails past it, in
preflight and CI, so a merge cannot hang the game again. The 2026-12-11 cut took the mod from 6,879 effects to 6,089
to restore that reserve.

Fold a family of effects that differ only in a key into one parameterized effect: a parameterized effect counts once,
however many argument sets call it. `--families` lists the families whose bodies are already identical.

    python3 scripts/analysis/scripted_effect_budget.py             # the count, the budget, the largest files
    python3 scripts/analysis/scripted_effect_budget.py --check     # exit 1 over budget (preflight, CI); a WARNING
                                                                    # line, still exit 0, past WARN_LINE
    python3 scripts/analysis/scripted_effect_budget.py --families  # families one parameterized effect could replace

The lesson: docs/guides/scripting_best_practices.md, "The Game Hangs on Load Once Vanilla and Its Mods Define About
8,190 Scripted Effects (1.15.2 and 1.15.3)".
"""
from __future__ import annotations

import argparse
import collections
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
EFFECTS_DIR = "common/scripted_effects"

# What the game showed. The totals are this counter's: vanilla's effects and the mods'.
VANILLA_VERSION = "1.15.3"
VANILLA_EFFECTS = 1383   # game/common/scripted_effects at VANILLA_VERSION (test_scripted_effect_budget.py re-counts
                         # it wherever the game is installed)

# The line a player's launch hangs at, on 1.15.2 and on 1.15.3 alike.
PLAYER_LOADS = 8189      # the largest total seen to load (1.15.2, 2026-11-30; 1.15.3 loaded 8,184 on 2026-12-11)
PLAYER_HANGS = 8190      # the smallest total seen to hang (1.15.2, 2026-11-30; 1.15.3 hung at 8,200 on 2026-12-11)
PLAYER_ON = "1.15.3"     # the newest game version the line was seen on

# The QA harness's own launches past the line, which sometimes load and sometimes hang on 1.15.3 (#2554). game_qa's
# `effect_ceiling` refuses a run past MEASURED_LOADS, the largest total a harness launch was seen to load (#2237).
MEASURED_ON = "1.15.3"
MEASURED_LOADS = 70000
MEASURED_HANGS = None    # kept None: the harness hung at 8,199 (2026-12-12) below totals that loaded, so no figure
                         # past which it always hangs is known (game_qa reads this; #2554)

# A lower line, never a failure (owner, 2026-12-14): past it `--check` still passes but prints a WARNING line, which
# preflight shows as a note. The 2026-12-13 cut took the mod from 6,166 effects to about 5,130; this keeps growth back
# to it visible long before the budget fails a merge.
WARN_LINE = 5250

# History: the 1.15.2 probe's figures, which effect_ceiling_probe.py reads.
LOADED_ON_1_15_2 = 8189
HUNG_ON_1_15_2 = 8190

# The harness's overlay, which the budget does not count: a harness run of a mod at its budget still loads well under
# the line (the mod's budget, vanilla's, these and 30 setups come to about 7,800).
HARNESS_SLOTS_AND_FIXED = 32   # game_qa's overlay: its spare setup slots, te_qa_pad and te_qa_loaded (the test holds
                               # this to game_qa.overlay)
HARNESS_SETUPS = 18            # setups named at `start`, one effect each
OTHER_MODS = 450               # other mods in a player's playset, and any miscount of the figures above (the owner,
                               # 2026-11-30: about 500 left for other mods "seems reasonable for now"; 2026-12-11,
                               # after the line was found again: "Let's try for the full cut")

_STRING = re.compile(r'"[^"\n]*"')
_COMMENT = re.compile(r"#[^\n]*")
_TOKEN = re.compile(r"[{}]|(?:^|(?<=[\s}]))((?:[A-Z_]+:)?[A-Za-z_][A-Za-z0-9_.\-]*)\s*=\s*(?=\{)")
# A merge directive that names an effect defined elsewhere adds none.
_EXTENDS = ("REPLACE:", "INJECT:", "TRY_REPLACE:", "TRY_INJECT:")


def mod_budget() -> int:
    """The most scripted effects the mod may define: the most a player's game loads, less vanilla's and the reserve
    for other mods."""
    return PLAYER_LOADS - VANILLA_EFFECTS - OTHER_MODS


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


def deployed_tree(root: Path) -> dict[str, list[str]]:
    """File name -> the effects it defines once the deploy step has written each one-caller effect into its caller
    (`scripts/flatten_scripted_effects.py`): what a player's game loads."""
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    from flatten_scripted_effects import Flattener
    flat = Flattener(root)
    flat.run()
    return {Path(rel).name: effect_names(text) for rel, text in sorted(flat.files.items())
            if Path(rel).parent == Path(EFFECTS_DIR)}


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


def report(by_file: dict[str, list[str]], top: int = 10, source: int | None = None) -> str:
    """`by_file` is what a player's game loads; `source`, when given, the repo's own count before the deploy step
    flattens one-caller effects."""
    count, budget = total(by_file), mod_budget()
    what = "Scripted effects in the mod" if source is None else "Scripted effects the deployed mod defines"
    lines = [
        f"{what}: {count:,} of a budget of {budget:,} "
        f"({budget - count:,} to spare)." if count <= budget else
        f"{what}: {count:,}, which is {count - budget:,} over the budget of {budget:,}.",
        f"A player's game hangs while loading once vanilla and its mods define more than {PLAYER_LOADS:,} scripted "
        f"effects (seen on {PLAYER_ON}; a QA-harness launch past it may load or hang, so a harness load proves nothing). Vanilla "
        f"{VANILLA_VERSION} has {VANILLA_EFFECTS:,}, and {OTHER_MODS} are kept for a player's other mods.",
    ]
    together = count + VANILLA_EFFECTS
    if together > PLAYER_LOADS:
        lines.append(f"Vanilla and the mod alone define {together:,}, past the {PLAYER_LOADS:,} that load: a "
                     f"player's game will not finish loading this build.")
    if source is not None:
        lines.append(f"The repo defines {source:,}; deploy.sh writes the {source - count:,} called from one place into "
                     f"their callers (scripts/flatten_scripted_effects.py).")
    lines.append("Largest files (deployed):" if source is not None else "Largest files:")
    for name, names in sorted(by_file.items(), key=lambda item: -len(item[1]))[:top]:
        lines.append(f"  {len(names):6,}  {name}")
    return "\n".join(lines)


FIX = (
    "Past the budget, vanilla, the mod and a player's other mods come too near the line at which a player's game\n"
    "never finishes loading (about 8,190 scripted effects, on 1.15.2 and 1.15.3 alike; nothing is logged, and CI and\n"
    "the QA harness cannot see it). Free room rather than raise the budget:\n"
    "  - a family of effects that differ only in a key (one per site, culture, good) becomes one effect that takes\n"
    "    the key as a parameter: a parameterized effect counts once; `--families` lists the families whose bodies\n"
    "    are already identical;\n"
    "  - a generated file writes a parameterized effect, never one effect per entity;\n"
    "  - a wrapper whose whole body is one call goes, and its callers make the call;\n"
    "  - the deploy step already writes an effect called from one place into its caller, so what is left is\n"
    "    called from two or more: `scripted_effect_inventory.py` lists the ones with few callers.\n"
    "docs/guides/scripting_best_practices.md, \"The Game Hangs on Load Once Vanilla and Its Mods Define About 8,190\n"
    "Scripted Effects (1.15.2 and 1.15.3)\"."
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
    source = total(by_file)
    by_file = deployed_tree(args.root)
    print(report(by_file, source=source))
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
    if total(by_file) > WARN_LINE:
        print(f"\nWARNING: {total(by_file):,} deployed scripted effects is past the warning line of {WARN_LINE:,} (not a "
              "failure). Inline a one-caller helper or fold a family before adding more: "
              "python3 scripts/analysis/scripted_effect_inventory.py lists the candidates.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
