"""Who has a job in a plain-text save, by culture and faith. What it shows is explained in docs/first_jobs.md.

    read_first_jobs.py SAVE USA              the country's cultures
    read_first_jobs.py SAVE USA GEORGIA      one state's groups, largest first
    read_first_jobs.py SAVE USA --professions   the same, with the professions of those with a job
"""
from __future__ import annotations

import re
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable

NUMBERS = {"workforce", "dependents", "location", "culture", "workplace"}
KEPT = {"pops": NUMBERS | {"type", "religion"}, "states": {"country", "region"}, "country_manager": {"definition"}, "cultures": {"type"}}


def read(lines: Iterable[str]) -> dict[str, dict[int, dict[str, str]]]:
    """The few fields of each pop, state, country and culture. An entry's own fields have one tab, or none."""
    found: dict[str, dict[int, dict[str, str]]] = {name: {} for name in KEPT}
    section, entry = "", None
    for line in lines:
        if match := re.match(r"([a-z_]+)=\{", line):
            if match[1] in KEPT or line[0] not in "\t0123456789 }":
                section, entry = match[1], None
        elif section not in KEPT:
            continue
        elif match := re.match(r"(\d+)=\{", line):
            entry = found[section].setdefault(int(match[1]), {})
        elif entry is not None and (match := re.match(r"\t(\w+)=\"?([^\"{\s]+)\"?\s*$", line)) and match[1] in KEPT[section]:
            entry.setdefault(match[1], match[2])
    return found


def groups(save: dict[str, dict[int, dict[str, str]]], tag: str, state: str = "", professions: bool = False) -> dict[tuple[str, ...], Counter[str]]:
    """People by culture, and in one state by faith too: with a job (or by the job's profession), as peasants, and with neither."""
    out: dict[tuple[str, ...], Counter[str]] = defaultdict(Counter)
    for pop in save["pops"].values():
        place = save["states"].get(int(pop.get("location", -1)), {})
        owner = save["country_manager"].get(int(place.get("country", -1)), {})
        if owner.get("definition") != tag or (state and place.get("region") != f"STATE_{state}"):
            continue
        culture = save["cultures"].get(int(pop.get("culture", -1)), {}).get("type", "?")
        key = (culture, pop.get("religion", "?")) if state else (culture,)
        kind = "peasants" if pop.get("type") == "peasants" else (pop.get("type", "?") if professions else "job") if "workplace" in pop else "neither"
        out[key][kind] += int(pop.get("workforce", 0)) + int(pop.get("dependents", 0))
    return out


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--professions"]
    professions = len(args) < len(sys.argv) - 1
    if len(args) not in (2, 3):
        print(__doc__)
        return 2
    with open(args[0], encoding="utf-8", errors="replace") as file:
        table = groups(read(file), *args[1:], professions=professions)
    for key, people in sorted(table.items(), key=lambda item: -item[1].total())[:20]:
        total = people.total()
        if total:
            kinds = [kind for kind, n in people.most_common() if n >= total / 200] if professions else ("job", "peasants", "neither")
            shares = "  ".join(f"{kind} {100 * people[kind] / total:3.0f}%" for kind in kinds)
            print(f"{' '.join(key):34}{total / 1e3:10,.0f}k  {shares}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
