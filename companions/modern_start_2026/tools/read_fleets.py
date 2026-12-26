#!/usr/bin/env python3
"""List each country's warships and ship designs in a save, to see what became of the fleets of data/forces/.

    python3 companions/modern_start_2026/tools/read_fleets.py <save.v3> [TAG ...]

Give a save written as text, as the test games' are. For each country: its ships by type, how many of them carry a name
from data/ship_names.csv, and each design with the modules that aren't medium. `#1` is the design a country starts with;
later numbers are designs it made itself."""

from __future__ import annotations

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


def section(save: str, name: str) -> str:
    """One top-level block: up to the lone brace with the next block's name after it, as records in it end so too."""
    start = save.find(f"\n{name}={{")
    if start < 0:
        return ""
    end = re.compile(r"^\}\n(?=[a-z]\w*=)", re.M).search(save, start)
    return save[start:end.start() if end else len(save)]


def records(text: str) -> dict[str, str]:
    """{number: its block} of a database."""
    parts = re.split(r"^(\d+)=\{\n", text, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))


def read_fleets(save: str) -> tuple[dict[str, Counter], dict[str, Counter], dict[str, dict[str, list[str]]]]:
    """({country: ships by design}, {country: ships by name}, {country: {design: its modules}})"""
    tags = {n: found[1] for n, block in records(section(save, "country_manager")).items()
            if (found := re.search(r'^\tdefinition="(\w+)"', block, re.M))}
    templates, _, versions = section(save, "ship_templates_manager").partition("versions={\n\t\tdatabase")
    modules = {n: re.findall(r"ship_mod_\w+|utility_mod_\w+", block) for n, block in records(versions).items()}
    design_of: dict[str, tuple[str, str]] = {}
    designs: dict[str, dict[str, list[str]]] = defaultdict(dict)
    for block in records(templates).values():
        country, kind = re.search(r"\bcountry=(\d+)", block), re.search(r"\btype=ship_type_(\w+)", block)
        numbers, order = re.search(r"\bversions=\{([^}]*)\}", block), re.search(r"\bordinal_number=(\d+)", block)
        if country and kind and numbers:
            tag, label = tags.get(country[1], country[1]), f"{kind[1]} #{order[1] if order else '?'}"
            for n in numbers[1].split():
                design_of[n] = tag, label
                designs[tag][label] = modules.get(n, [])
    ships: dict[str, Counter] = defaultdict(Counter)
    names: dict[str, Counter] = defaultdict(Counter)
    for block in records(section(save, "ship_manager")).values():
        if found := re.search(r"^\tversion=(\d+)", block, re.M):
            tag, label = design_of.get(found[1], ("?", "?"))
            ships[tag][label] += 1
            if name := re.search(r"\bte_late_start_\w+", block):
                names[tag][name[0]] += 1
    return ships, names, designs


def main(argv: list[str]) -> int:
    if not argv or not Path(argv[0]).is_file():
        print(__doc__)
        return 2
    save = Path(argv[0]).read_bytes().decode("utf-8", "replace")
    ships, names, designs = read_fleets(save)
    if not ships:
        print("no ships found: is this save written as text?")
        return 1
    date = re.search(r"\bgame_date=([\d.]+)", save)
    print(f"{date[1] if date else 'unknown date'}: {sum(c.total() for c in ships.values())} ships")
    for tag, count in sorted(ships.items(), key=lambda entry: -entry[1].total()):
        if argv[1:] and tag not in argv[1:]:
            continue
        print(f"{tag} {count.total()} ships, {names[tag].total()} with a name from the table")
        for label, n in count.most_common():
            special = [m for m in designs[tag].get(label, []) if not m.endswith("_medium")]
            print(f"  {n:4} {label}: {' '.join(special) or 'all medium'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
