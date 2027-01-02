"""Share out the first jobs in the pop files, so that no group opens without work, or with the worst of it, only because it is small. Why, and
how the game hires on the first day: docs/first_jobs.md.

    first_jobs.py                  write the pop files again from their own groups and data/jobs.csv
    first_jobs.py --check          say which pop file is out of date
    first_jobs.py --measure SAVE   write data/jobs.csv from a plain-text save of January 2 or February 1

build_economy.py writes its pop files through share_out() too.
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JOBS = ROOT / "data" / "jobs.csv"
POPS = ROOT / "common" / "history" / "pops"
PROFESSIONS = ("laborers", "farmers", "machinists", "shopkeepers", "clerks", "engineers", "clergymen", "bureaucrats", "academics", "soldiers",
               "officers", "capitalists", "aristocrats")
# How much likelier those outside a state's largest culture are to be without work, as odds. One figure for the world: docs/first_jobs.md
ODDS = 1.5
MOST = 6                # groups: a building takes no more of them for one profession on the first day
TOWN = ("laborers", "clerks")       # the professions most of whose jobs are in one building, the town center
FULL = 0.9              # of a group's workers: more in one profession calls for a second group of its culture
ROUNDS = 200
RARE = 0.01             # of a state's jobs: a rarer profession goes to the largest group alone
SMALLEST = 100          # people: a smaller part isn't written by itself

Group = tuple[str, str, int]        # culture, religion ("" for none), people
Jobs = dict[str, float]             # {profession: the part of a state's people who live off it}
LINE = re.compile(r"\t\t\tcreate_pop = \{ (?:pop_type = \w+ )?culture = (\w+)(?: religion = (\w+))? size = (\d+) \}$")


def odds(part: float) -> float:
    return ODDS * part / (1 - part + ODDS * part) if part < 1 else 1.0


def cultures(groups: list[Group]) -> list[tuple[str, list[int]]]:
    """[(culture, its groups' places in the list, largest first)], largest culture first."""
    members: dict[str, list[int]] = defaultdict(list)
    for i in sorted(range(len(groups)), key=lambda i: -groups[i][2]):
        members[groups[i][0]].append(i)
    return sorted(members.items(), key=lambda item: -sum(groups[i][2] for i in item[1]))


def targets(groups: list[Group], jobless: float) -> list[float]:
    """How many of each group should have work, if this part of the state has none."""
    largest, members = cultures(groups)[0]
    total, most = sum(size for *_, size in groups), sum(groups[i][2] for i in members)
    low, high = 0.0, 1.0            # the largest culture's part without work
    for _ in range(40):
        middle = (low + high) / 2
        low, high = (middle, high) if middle * most + odds(middle) * (total - most) < jobless * total else (low, middle)
    return [size * (1 - (low if culture == largest else odds(low))) for culture, _, size in groups]


def takers(order: list[tuple[str, list[int]]], want: list[float], part: float) -> dict[int, float]:
    """The MOST groups that take a profession most of whose jobs are in one building, and how much of it each is meant to have: the largest
    group of each of the largest cultures, for its whole culture, and a second where one would have to do little else."""
    out: dict[int, float] = {}
    for _, members in order:
        share, chosen = sum(want[i] for i in members) * part, 1
        while chosen < len(members) and share > FULL * sum(want[i] for i in members[:chosen]):
            chosen += 1
        if len(out) + chosen > MOST:
            break
        out |= {i: share * want[i] / sum(want[j] for j in members[:chosen]) for i in members[:chosen]}
    for i in sorted((i for _, members in order for i in members if i not in out), key=lambda i: -want[i])[:MOST - len(out)]:
        out[i] = want[i] * part
    return out


def professions(groups: list[Group], jobs: Jobs) -> list[Jobs]:
    """{profession: people} for each group: the same mix for all, or as near to it as MOST allows."""
    want = targets(groups, 1 - sum(jobs.values()))
    total, scale = sum(want), sum(want) / sum(jobs.values())
    amount = {p: n * scale for p, n in jobs.items() if n > 0}
    order = cultures(groups)
    out: list[Jobs] = []
    for i in range(len(groups)):
        out.append({p: n * want[i] / total for p, n in amount.items() if n >= RARE * total or i == order[0][1][0]})
    for p in TOWN:
        if p in amount and len(groups) > MOST:
            chosen = takers(order, want, amount[p] / total)
            for i, mix in enumerate(out):
                mix.pop(p, None)
                if i in chosen:
                    mix[p] = chosen[i]
    for _ in range(ROUNDS):             # until every group has its jobs and every job its people
        for i, mix in enumerate(out):
            if have := sum(mix.values()):
                out[i] = {p: n * want[i] / have for p, n in mix.items()}
        have_all: Counter[str] = Counter()
        for mix in out:
            have_all.update(mix)
        if all(abs(have_all[p] - n) < 0.002 * total for p, n in amount.items()):
            break
        out = [{p: n * amount[p] / have_all[p] for p, n in mix.items()} for mix in out]
    return [{p: n * min(1.0, want[i] / (sum(mix.values()) or 1)) for p, n in mix.items()} for i, mix in enumerate(out)]


def share_out(groups: list[Group], jobs: Jobs | None) -> list[str]:
    """The create_pop lines of a state's part. Where there is one culture, or the jobs aren't known, the game shares them out."""
    who = [f"culture = {culture}" + (f" religion = {religion}" if religion else "") for culture, religion, _ in groups]
    if not jobs or len({culture for culture, *_ in groups}) < 2:
        return [f"\t\t\tcreate_pop = {{ {name} size = {size} }}" for name, (*_, size) in zip(who, groups)]
    lines = []
    for name, (*_, size), mix in zip(who, groups, professions(groups, jobs)):
        parts = {p: round(n) for p, n in mix.items() if n >= SMALLEST}
        if parts:
            first = max(parts, key=lambda p: parts[p])
            parts[first] = min(parts[first] + round(sum(mix.values())) - sum(parts.values()), size - sum(parts.values()) + parts[first])
        parts["peasants"] = size - sum(parts.values())
        lines += [f"\t\t\tcreate_pop = {{ pop_type = {p} {name} size = {n} }}" for p, n in parts.items() if n]
    return lines


def jobs_by_state() -> dict[tuple[str, str], Jobs]:
    with JOBS.open(encoding="utf-8", newline="") as file:
        return {(row["state"], row["country"]): {p: float(row[p]) for p in PROFESSIONS if row[p]} for row in csv.DictReader(file)}


def rewritten(text: str, jobs: dict[tuple[str, str], Jobs]) -> str:
    """A pop file with its groups put together again and shared out."""
    state = country = ""
    out: list[str] = []
    groups: dict[tuple[str, str], int] = {}

    def close() -> None:
        out.extend(share_out([(*who, size) for who, size in groups.items()], jobs.get((state, country))))
        groups.clear()

    for line in text.splitlines():
        if match := LINE.match(line):
            who = match[1], match[2] or ""
            groups[who] = groups.get(who, 0) + int(match[3])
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
    """The part of each state's people who live off each profession in a save, by country."""
    import read_first_jobs
    with open(path, encoding="utf-8", errors="replace") as file:
        save = read_first_jobs.read(file)
    people: dict[tuple[str, str], Counter[str]] = {}
    for pop in save["pops"].values():
        place = save["states"].get(int(pop.get("location", -1)), {})
        owner = save["country_manager"].get(int(place.get("country", -1)), {})
        if "region" in place and "definition" in owner:
            works = "workplace" in pop and pop.get("type") in PROFESSIONS
            n = int(pop.get("workforce", 0)) + int(pop.get("dependents", 0))
            people.setdefault((place["region"][6:], owner["definition"]), Counter())[pop["type"] if works else ""] += n
    rows = [",".join([state, tag, *(f"{n[p] / n.total():.4f}".replace("0.0000", "") for p in PROFESSIONS)])
            for (state, tag), n in sorted(people.items()) if n.total() and n.total() > n[""]]
    return "\n".join([",".join(["state", "country", *PROFESSIONS]), *rows]) + "\n"


def with_lost(new: str, old: str) -> str:
    """The new table with the old rows of the states that aren't in it: one may have changed hands by February."""
    (head, *rows), olds = new.splitlines(), old.splitlines()[1:]
    have = {tuple(row.split(",")[:2]) for row in rows}
    return "\n".join([head, *sorted(rows + [row for row in olds if tuple(row.split(",")[:2]) not in have], key=lambda row: row.split(",")[:2])]) + "\n"


def main(argv: list[str]) -> int:
    if argv[:1] == ["--measure"]:
        JOBS.write_text(with_lost(measure(argv[1]), JOBS.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        return 0
    old, jobs = [], jobs_by_state()
    for path in sorted(POPS.glob("*.txt")):
        now = path.read_text(encoding="utf-8-sig")
        if (text := rewritten(now, jobs)) != now:
            old.append(path.name)
            if "--check" not in argv:
                path.write_text(text, encoding="utf-8-sig", newline="\n")
    print("\n".join(f"{name}: {'out of date' if '--check' in argv else 'written'}" for name in old) or "up to date")
    return bool(old) and "--check" in argv


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
