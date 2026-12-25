"""Work out how many people live in each country's part of each state on January 1, 2026, and which peoples and faiths
they belong to. The method is in docs/population_method.md.

    build_population.py             write the population columns of data/economy/*.csv
    build_population.py --check     list what is wrong in data/people/, and any economy row that is out of date
    build_population.py report [COUNTRY OR STATE ...]
                                    the peoples and faiths of each country, or of the ones named, by state

data/people/totals.csv     the people of each place the UN counts, and the parts of it that are set by hand
data/people/regions.csv    each place's provinces, their last count, and the game states they lie in
data/people/cultures.csv   the peoples and faiths of a place, or of some of its regions
data/people/kept.csv       peoples and faiths too small for a pop that get one all the same, in the states named
"""
from __future__ import annotations

import csv
import io
import math
import re
import sys
from collections import defaultdict
from collections.abc import Set as AbstractSet
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
DATA = ROOT / "data"
sys.path[:0] = [str(REPO), str(Path(__file__).resolve().parent)]

import build_map  # noqa: E402
import build_people  # noqa: E402

GROUPS = build_map.GROUPS
WHOLE = "whole country"
# Every pop costs the game memory, so a people or faith gets one only where it is this share of the place or this many
SMALL_SHARE, SMALL_PEOPLE = 0.02, 400_000
ABROAD = 0.1                                # a people under this share of a row keeps the faiths it has elsewhere
NOTE = "Population from the UN total for 2026, spread by the latest regional counts (data/people)."
OLD_NOTES = re.compile(r"^Population (from the UN total for 2026|is a rough estimate)[^.]*\.\s*")

Piece = tuple[str, str]                     # (state, owner)
Mix = dict[tuple[str, str], float]          # {(culture, religion): share}


def table(name: str) -> list[dict[str, str]]:
    return build_map.read_table(DATA / "people" / f"{name}.csv")


def shares(text: str) -> dict[str, float]:
    """`a=2;b` as {a: 2, b: 1}."""
    return {k.strip(): float(v or 1) for k, _, v in (part.partition("=") for part in build_map.tags(text))}


def own_faiths(text: str) -> dict[str, dict[str, float]]:
    """`turkish: sunni=88 atheist=12; polish: catholic=95` as {turkish: {sunni: 88, atheist: 12}, polish: ...}."""
    return {culture.strip(): shares(rest.replace(" ", ";"))
            for culture, _, rest in (part.partition(":") for part in build_map.tags(text))}


def piece(text: str) -> Piece:
    state, _, owner = text.partition(":")
    return state, owner


# ---- How many people -------------------------------------------------------------------------------------------------

@cache
def region_people() -> dict[tuple[str, str], dict[Piece, float]]:
    """{(unit, region): {piece: people on January 1, 2026}}. A unit's total, less the parts set by hand, is spread over its
    regions as they were last counted."""
    weights: dict[str, dict[tuple[str, Piece], float]] = defaultdict(dict)
    for row in table("regions"):
        for where, share in shares(row["states"]).items():
            weights[row["unit"]][row["region"], piece(where)] = float(row["population"]) * share
    total, by_hand = {}, defaultdict(dict)
    for row in table("totals"):
        if row["holder"]:
            by_hand[row["unit"]][row["holder"]] = float(row["people"]) * 1000
        else:
            total[row["unit"]] = float(row["people"]) * 1000
    found: dict[tuple[str, str], dict[Piece, float]] = defaultdict(dict)
    for unit, everyone in total.items():
        left = dict(weights[unit])
        for holder, people in by_hand[unit].items():
            if ":" in holder:                   # one place that no region covers
                found[unit, f"@{piece(holder)[0]}"][piece(holder)] = people
                left = {k: w for k, w in left.items() if k[1] != piece(holder)}
            else:                               # all that one country holds here
                held = {k: w for k, w in left.items() if k[1][1] == holder}
                left = {k: w for k, w in left.items() if k not in held}
                for (region, where), w in held.items():
                    found[unit, region][where] = people * w / sum(held.values())
        rest = everyone - sum(by_hand[unit].values())
        for (region, where), w in left.items():
            found[unit, region][where] = rest * w / sum(left.values())
    return dict(found)


@cache
def people() -> dict[Piece, float]:
    """{(state, owner): people}"""
    found: dict[Piece, float] = defaultdict(float)
    for held in region_people().values():
        for where, n in held.items():
            found[where] += n
    return dict(found)


# ---- Which peoples and faiths ----------------------------------------------------------------------------------------

def fit(cultures: dict[str, float], faiths: dict[str, float], own: dict[str, dict[str, float]]) -> Mix:
    """Each people's faiths, given the faiths of the place as a whole: those with faiths of their own take those, and the
    others share what is left of each faith alike."""
    everyone, believers = sum(cultures.values()), sum(faiths.values())
    left = {f: n / believers for f, n in faiths.items()}
    found: Mix = defaultdict(float)
    for culture, n in cultures.items():
        for faith, part in own.get(culture, {}).items():
            size = n / everyone * part / sum(own[culture].values())
            found[culture, faith] += size
            left[faith] = left.get(faith, 0) - size
    left = {f: n for f, n in left.items() if n > 0} or {max(faiths, key=faiths.__getitem__): 1.0}
    for culture, n in cultures.items():
        if culture not in own:
            for faith, part in left.items():
                found[culture, faith] += n / everyone * part / sum(left.values())
    return dict(found)


@cache
def usual_faiths() -> dict[str, dict[str, float]]:
    """The faiths of peoples who keep theirs where they are few: the row of cultures.csv for the unit `*`."""
    return {culture: faiths for row in table("cultures") if row["unit"] == "*"
            for culture, faiths in own_faiths(row["own_faiths"]).items()}


@cache
def rows_by_place() -> dict[tuple[str, str], dict[str, str]]:
    """{(unit, region, @STATE or nothing): its row of cultures.csv}"""
    return {(row["unit"], place): row for row in table("cultures") for place in build_map.tags(row["places"]) or [""]}


def row_for(unit: str, region: str, state: str) -> dict[str, str] | None:
    """The row of the region itself, or else of the state, or else of the whole unit."""
    known = rows_by_place()
    return known.get((unit, region)) or known.get((unit, f"@{state}")) or known.get((unit, ""))


@cache
def row_mix(unit: str, place: str) -> Mix:
    row = rows_by_place()[unit, place]
    cultures = shares(row["cultures"])
    abroad = {c: f for c, f in usual_faiths().items() if cultures.get(c, 1000) < ABROAD * sum(cultures.values())}
    own = {**abroad, **own_faiths(row["own_faiths"])}
    merged = build_map.merged_cultures()        # only now, since Min and Han keep different faiths in one place
    found: Mix = defaultdict(float)
    for (culture, faith), n in fit(cultures, shares(row["faiths"]), own).items():
        found[merged.get(culture, culture), faith] += n
    return dict(found)


@cache
def full_mixes() -> dict[Piece, Mix]:
    """{(state, owner): every people and faith}, of the regions that lie there by their people."""
    found: dict[Piece, Mix] = defaultdict(lambda: defaultdict(float))
    for (unit, region), held in region_people().items():
        for where, n in held.items():
            row = row_for(unit, region, where[0])
            if row is None:
                raise ValueError(f"cultures.csv has no row for {unit}, {region}")
            for key, share in row_mix(unit, (build_map.tags(row["places"]) or [""])[0]).items():
                found[where][key] += share * n / people()[where]
    return {where: dict(mix) for where, mix in found.items()}


@cache
def kept_small() -> dict[Piece, set[tuple[str, str]]]:
    """{(state, owner): {(culture, religion, or nothing for its largest)}} that get a pop however few they are."""
    found: dict[Piece, set[tuple[str, str]]] = defaultdict(set)
    for row in table("kept"):
        for state in build_map.tags(row["state"]):
            found[state, row["owner"]].add((row["culture"], row["religion"]))
    return dict(found)


def without_small(mix: Mix, everyone: float, always: AbstractSet[tuple[str, str]] = frozenset()) -> Mix:
    """The mix with only the peoples and faiths big enough for a pop, or named in `always`. A people's small faiths go to its
    largest, and a small people's place is taken by the others."""
    least = min(SMALL_SHARE, SMALL_PEOPLE / everyone)
    cultures: dict[str, dict[str, float]] = defaultdict(dict)
    for (culture, faith), n in mix.items():
        cultures[culture][faith] = n
    biggest = max(cultures, key=lambda c: sum(cultures[c].values()))
    kept: Mix = {}
    for culture, faiths in cultures.items():
        size = sum(faiths.values())
        if size < least and culture != biggest and not any(c == culture for c, _ in always):
            continue
        big = {f: n for f, n in faiths.items() if n >= least or (culture, f) in always} or {max(faiths, key=faiths.__getitem__): size}
        main = max(big, key=big.__getitem__)
        big[main] += size - sum(big.values())
        kept |= {(culture, faith): n for faith, n in big.items()}
    whole = sum(kept.values())
    return dict(sorted(((k, n / whole) for k, n in kept.items()), key=lambda e: (-e[1], e[0])))


@cache
def mixes() -> dict[Piece, Mix]:
    """{(state, owner): {(culture, religion): share}}, as the game gets them."""
    return {where: without_small(mix, people()[where], kept_small().get(where, frozenset())) for where, mix in full_mixes().items()}


# ---- The economy tables ----------------------------------------------------------------------------------------------

def filled(row: dict[str, str]) -> dict[str, str]:
    """An economy row with its people from data/people."""
    owner = row["owner"].rstrip("*")
    held = {s: people().get((s, owner), 0) / 1000 for s in build_map.tags(row["states"])}
    figures = {s: f"{n:.1f}" if n >= 0.05 else f"{n:.3f}" for s, n in held.items()}
    total = math.fsum(map(float, figures.values()))  # sum() rounds differently before Python 3.12
    return {**row, "population": f"{total:.0f}" if total >= 1000 else f"{total:.1f}",
            "state_pops": ";".join(f"{s}={n}" for s, n in figures.items()), "cultures": "",
            "note": f"{NOTE} {OLD_NOTES.sub('', row['note']).removeprefix(NOTE).strip()}".strip()}


def outputs() -> dict[Path, str]:
    found = {}
    for group in GROUPS:
        path = DATA / "economy" / f"{group}.csv"
        rows = build_map.read_table(path)
        text = io.StringIO()
        out = csv.DictWriter(text, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(filled(row) for row in rows)
        found[path] = text.getvalue()
    return found


# ---- Checks ----------------------------------------------------------------------------------------------------------

def problems() -> list[str]:
    cultures = {name for name in build_people.entries("Cultures", "cultures")} | set(build_map.merged_cultures().values())
    religions = set(build_people.entries("Religions", "religions"))
    sources = {r["key"] for r in build_map.read_table(DATA / "sources" / "people.csv")}
    found, regions = [], defaultdict(set)
    for name in ("totals", "regions", "cultures"):
        for row in table(name):
            where = f"{name}.csv, {row['unit']} {row.get('region') or row.get('places') or row.get('holder') or ''}".rstrip()
            found += [f"{where}: unknown source {s}" for s in build_map.tags(row["source"]) if s not in sources]
    units = {row["unit"] for row in table("totals") if not row["holder"]}
    states = defaultdict(set)
    for row in table("regions"):
        if row["region"] in regions[row["unit"]]:
            found.append(f"regions.csv, {row['unit']}: {row['region']} is there twice")
        regions[row["unit"]].add(row["region"])
    if units != set(regions):
        found.append(f"totals.csv and regions.csv differ in {sorted(units ^ set(regions))}")
        return found
    for (unit, _), held in region_people().items():
        states[unit] |= {state for state, _ in held}
    seen = set()
    for row in table("cultures"):
        where = f"cultures.csv, {row['unit']} {row['places']}".rstrip()
        own = own_faiths(row["own_faiths"])
        found += [f"{where}: no culture {c}" for c in {*shares(row["cultures"]), *own} if c not in cultures]
        found += [f"{where}: no religion {f}" for f in {*shares(row["faiths"]), *(f for x in own.values() for f in x)}
                  if f not in religions]
        if row["unit"] == "*":
            continue
        if row["unit"] not in units:
            found.append(f"{where}: no such unit")
            continue
        found += [f"{where}: {c} has faiths but no people" for c in own if c not in shares(row["cultures"])]
        for place in build_map.tags(row["places"]) or [""]:
            if place and not (place[1:] in states[row["unit"]] if place[0] == "@" else place in regions[row["unit"]]):
                found.append(f"{where}: no place {place}")
            if (row["unit"], place) in seen:
                found.append(f"{where}: {place or 'the whole unit'} has two rows")
            seen.add((row["unit"], place))
    for (unit, region), held in region_people().items():
        found += [f"cultures.csv: no row for {unit}, {region}" for state, _ in held if row_for(unit, region, state) is None]
    for where, always in kept_small().items():
        found += [f"kept.csv: no {culture} {faith}".rstrip() + f" in {where[1]}'s part of {where[0]}" for culture, faith in sorted(always)
                  if not any(culture == c and faith in ("", f) for c, f in full_mixes().get(where, {}))]
    owned = {(state, tag.rstrip("*")) for state, owners in build_map.ownership().items() for tag in owners}
    found += [f"nobody lives in {tag}'s part of {state}" for state, tag in sorted(owned - {k for k, n in people().items() if n > 0})]
    found += [f"regions.csv: {tag} holds nothing in {state}" for state, tag in sorted(set(people()) - owned)]
    return found


def report(wanted: list[str]) -> None:
    """The peoples and faiths of the countries or states named, or in a line each of every country."""
    def line(name: str, mix: Mix, n: float) -> str:
        cultures: dict[str, float] = defaultdict(float)
        faiths: dict[str, float] = defaultdict(float)
        for (culture, faith), share in mix.items():
            cultures[culture] += share
            faiths[faith] += share
        first = [", ".join(f"{k} {100 * v:.3g}" for k, v in sorted(d.items(), key=lambda e: -e[1])[:6]) for d in (cultures, faiths)]
        return f"{name:32}{n / 1000:12,.1f}  {first[0]} | {first[1]}"

    if wanted:
        for (state, tag), mix in sorted(mixes().items(), key=lambda e: (e[0][1], e[0][0])):
            if {state, tag} & set(wanted):
                print(line(f"{tag} {state}", mix, people()[state, tag]))
        return
    countries: dict[str, Mix] = defaultdict(lambda: defaultdict(float))
    size: dict[str, float] = defaultdict(float)
    for (state, tag), mix in mixes().items():
        size[tag] += people()[state, tag]
        for key, share in mix.items():
            countries[tag][key] += share * people()[state, tag]
    for tag, mix in sorted(countries.items(), key=lambda e: -size[e[0]]):
        print(line(tag, {k: n / size[tag] for k, n in mix.items()}, size[tag]))
    print(f"{sum(map(len, mixes().values()))} pops in {len(mixes())} places, {sum(size.values()) / 1e6:,.1f} million people")


def main(argv: list[str]) -> int:
    if argv[:1] == ["report"]:
        report(argv[1:])
    elif argv in ([], ["--check"]):
        found = problems()
        if not found:
            for path, text in outputs().items():
                if argv and path.read_text(encoding="utf-8") != text:
                    found.append(f"out of date: {path.relative_to(REPO)} (run build_population.py)")
                elif not argv:
                    path.write_text(text, encoding="utf-8", newline="\n")
        print("\n".join(found) or "ok")
        return int(bool(found))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
