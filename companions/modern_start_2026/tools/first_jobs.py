"""Share out the first jobs in the pop files, so that no group opens without work only because it is small. Why, and what is known of the
game's first hiring: docs/first_jobs.md.

    first_jobs.py                  write the pop files again from their own groups and data/jobless.csv
    first_jobs.py --check          say which pop file is out of date
    first_jobs.py --measure SAVE   write data/jobless.csv from a plain-text save of a game's first weeks

build_economy.py writes its pop files through share_out() too.
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JOBLESS = ROOT / "data" / "jobless.csv"
POPS = ROOT / "common" / "history" / "pops"
# How much likelier those outside a state's largest culture are to be without work, as odds. One figure for the world: docs/first_jobs.md
ODDS = 1.5
# The game hires marked people, those who open as peasants, for up to half of a state's jobs, and the rest in order of size. A little under
# half, because the jobs aren't known to the last one
MARKED = 0.45
HALF = 0.5
SMALLEST = 100          # people: a smaller part isn't written by itself

Group = tuple[str, str, int]        # culture, religion ("" for none), people
LINE = re.compile(r"\t\t\tcreate_pop = \{ (pop_type = peasants )?culture = (\w+)(?: religion = (\w+))? size = (\d+) \}$")


def targets(groups: list[Group], jobless: float) -> list[float]:
    """How many of each group should have work, if this part of the state has none."""
    people: Counter[str] = Counter()
    for culture, _, size in groups:
        people[culture] += size
    largest, total = people.most_common(1)[0][0], people.total()
    low, high = 0.0, 1.0            # the largest culture's part without work
    for _ in range(40):
        middle = (low + high) / 2
        others = odds(middle)
        without = middle * people[largest] + others * (total - people[largest])
        low, high = (middle, high) if without < jobless * total else (low, middle)
    return [size * (1 - (low if culture == largest else odds(low))) for culture, _, size in groups]


def odds(part: float) -> float:
    return ODDS * part / (1 - part + ODDS * part) if part < 1 else 1.0


def hired(sizes: list[int], marks: list[int], jobs: float) -> list[float]:
    """Who the game hires first: the marked for up to half of the jobs, or more if nobody else is left, then the others, each largest first."""
    rest = [size - mark for size, mark in zip(sizes, marks)]
    first = min(sum(marks), max(HALF * jobs, jobs - sum(rest)))
    out = [0.0] * len(sizes)
    for people, left in ((marks, first), (rest, jobs - first)):
        for i in sorted(range(len(people)), key=lambda i: -people[i]):
            taken = min(people[i], left)
            out[i] += taken
            left -= taken
    return out


def marks(groups: list[Group], jobless: float) -> list[int]:
    """How many of each group to open as peasants: of the few ways to choose whom to leave to the order of size, the one nearest the targets."""
    sizes, want = [size for *_, size in groups], targets(groups, jobless)
    jobs = sum(want)
    order = sorted(range(len(groups)), key=lambda i: -sizes[i])
    best, least = [0] * len(groups), missed(groups, want, hired(sizes, [0] * len(groups), jobs))
    people: Counter[str] = Counter()
    for culture, _, size in groups:
        people[culture] += size
    largest = people.most_common(1)[0][0]
    own = [i for i in order if groups[i][0] == largest]
    for left in [own[:n] for n in range(1, len(own) + 1)] + [order[:n] for n in range(1, len(order))]:
        wanted = sum(want[i] for i in range(len(groups)) if i not in left)
        part = min(1.0, MARKED * jobs / wanted) if wanted else 0.0
        tried = [0 if i in left else round(want[i] * part) for i in range(len(groups))]
        tried = [mark if min(mark, size - mark) >= SMALLEST or mark == 0 else 0 for mark, size in zip(tried, sizes)]
        if (far := missed(groups, want, hired(sizes, tried, jobs))) < least - 1:
            best, least = tried, far
    return best


def missed(groups: list[Group], want: list[float], got: list[float]) -> float:
    """People with work in the wrong culture, and half as much for the wrong faith of the right one."""
    gap: Counter[str] = Counter()
    for (culture, *_), a, b in zip(groups, want, got):
        gap[culture] += b - a
    return sum(map(abs, gap.values())) + sum(abs(b - a) for a, b in zip(want, got)) / 2


def share_out(groups: list[Group], jobless: float) -> list[str]:
    """The create_pop lines of a state's part."""
    lines = []
    for (culture, religion, size), mark in zip(groups, marks(groups, jobless) if len(groups) > 1 else [0] * len(groups)):
        who = f"culture = {culture}" + (f" religion = {religion}" if religion else "")
        if mark:
            lines.append(f"\t\t\tcreate_pop = {{ pop_type = peasants {who} size = {mark} }}")
        lines.append(f"\t\t\tcreate_pop = {{ {who} size = {size - mark} }}")
    return lines


def jobless_parts() -> dict[tuple[str, str], float]:
    with JOBLESS.open(encoding="utf-8", newline="") as file:
        return {(row["state"], row["country"]): float(row["jobless"]) for row in csv.DictReader(file)}


def rewritten(text: str, jobless: dict[tuple[str, str], float]) -> str:
    """A pop file with its groups put together again and shared out."""
    state = country = ""
    out: list[str] = []
    groups: dict[tuple[str, str], int] = {}

    def close() -> None:
        out.extend(share_out([(*who, size) for who, size in groups.items()], jobless.get((state, country), 0.0)))
        groups.clear()

    for line in text.splitlines():
        if match := LINE.match(line):
            who = match[2], match[3] or ""
            groups[who] = groups.get(who, 0) + int(match[4])
            continue
        if "create_pop" in line:
            raise ValueError(f"a line this tool doesn't know: {line.strip()}")
        close()
        if match := re.match(r"\ts:STATE_(\w+) = \{", line):
            state = match[1]
        elif match := re.match(r"\t\tregion_state:(\w+) = \{", line):
            country = match[1]
        out.append(line)
    close()
    return "\n".join(out) + "\n"


def measure(path: str) -> str:
    """The part of each state's people with no work in a save, by country."""
    import read_first_jobs
    with open(path, encoding="utf-8", errors="replace") as file:
        save = read_first_jobs.read(file)
    people: dict[tuple[str, str], Counter[bool]] = {}
    for pop in save["pops"].values():
        place = save["states"].get(int(pop.get("location", -1)), {})
        owner = save["country_manager"].get(int(place.get("country", -1)), {})
        if "region" in place and "definition" in owner:
            works = "workplace" in pop and pop.get("type") != "peasants"
            people.setdefault((place["region"][6:], owner["definition"]), Counter())[works] += int(pop.get("workforce", 0)) + int(pop.get("dependents", 0))
    rows = [f"{state},{tag},{n[False] / n.total():.3f}" for (state, tag), n in sorted(people.items()) if n.total()]
    return "\n".join(["state,country,jobless", *rows]) + "\n"


def main(argv: list[str]) -> int:
    if argv[:1] == ["--measure"]:
        JOBLESS.write_text(measure(argv[1]), encoding="utf-8", newline="\n")
        return 0
    old, jobless = [], jobless_parts()
    for path in sorted(POPS.glob("*.txt")):
        now = path.read_text(encoding="utf-8-sig")
        if (text := rewritten(now, jobless)) != now:
            old.append(path.name)
            if "--check" not in argv:
                path.write_text(text, encoding="utf-8-sig", newline="\n")
    print("\n".join(f"{name}: {'out of date' if '--check' in argv else 'written'}" for name in old) or "up to date")
    return bool(old) and "--check" in argv


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
