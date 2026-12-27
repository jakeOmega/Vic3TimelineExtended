#!/usr/bin/env python3
"""Compare the 1946 start's money and living standards in a game with the history the tables hold.

    python3 companions/late_start_1946/tools/read_census.py <debug.log>...

Give every debug.log of the game, the rolled ones too. The mod prints a "TE_LATE_START census" line for each country at
the start, after a month, each half year until 1948 and each January from then to 1955. `real` is the income a person in
data/economy/, in 1990 dollars. The game's money has no fixed rate against those dollars, so both are shown as a share of the United States' figure:
`off` is the game's share over the real one, and 1.0 is right.

After the tables come the markets of eight big economies and seven small ones: each good's price above or below its base
(75% is a shortage, -75% a glut), dearest first, and how full each kind of building is.
Then the ports that stand idle, and the states with idle workers."""

from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "economy"
LINE = re.compile(r"TE_LATE_START census ([^|]+?) \| ([A-Z0-9]{3}) (.*)")
IDLE = re.compile(r"TE_LATE_START idle ([^|]+?) \| ([A-Z0-9]{3}) (.*?) in (.+)")
PORTS = re.compile(r"TE_LATE_START ports ([^|]+?) \| ([A-Z0-9]{3}) (.*)")
MARKET = re.compile(r"TE_LATE_START (prices|levels|staffed) ([^|]+?) \| ([A-Z0-9]{3}) (.*)")
FIELD = re.compile(r"(\w+)=(-?[\d.]+)")


def real_income() -> dict[str, tuple[float, float]]:
    """{country: (people, income a person)} from the tables."""
    people: dict[str, float] = defaultdict(float)
    income: dict[str, float] = defaultdict(float)
    for path in sorted(DATA.glob("*.csv")):
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                n = float(row["population"]) * 1000
                people[row["owner"]] += n
                income[row["owner"]] += n * float(row["gdp"])
    return {tag: (n, income[tag] / n) for tag, n in people.items() if n}


def read(paths: list[str]) -> dict[str, dict[str, dict[str, float]]]:
    """{date: {country: {field: figure}}}, dates in order."""
    found: dict[str, dict[str, dict[str, float]]] = defaultdict(dict)
    for path in paths:
        for match in LINE.finditer(Path(path).read_text(encoding="utf-8", errors="replace")):
            found[match[1]][match[2]] = {k: float(v) for k, v in FIELD.findall(match[3])}
    return dict(sorted(found.items(), key=lambda entry: datetime.strptime(entry[0], "%B %d, %Y")))


def read_markets(paths: list[str]) -> dict[str, dict[str, dict[str, dict[str, float]]]]:
    """{date: {country: {"prices", "levels" or "staffed": {name: figure}}}}, dates in order."""
    found: dict[str, dict] = defaultdict(lambda: defaultdict(lambda: defaultdict(dict)))
    for path in paths:
        for match in MARKET.finditer(Path(path).read_text(encoding="utf-8", errors="replace")):
            found[match[2]][match[3]][match[1]].update({k: float(v) for k, v in FIELD.findall(match[4])})
    return dict(sorted(found.items(), key=lambda entry: datetime.strptime(entry[0], "%B %d, %Y")))


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    real = real_income()
    for date, countries in read(sys.argv[1:]).items():
        print(f"\n{date}\n{'':4}{'people':>8}{'gdp':>9}{'a head':>8}{'real':>7}{'off':>6}{'wealth':>8}{'sol':>6}"
              f"{'poor':>6}{'middle':>7}{'rich':>6}{'idle':>6}{'peasants':>9}{'prestige':>9}")
        us, us_real = countries.get("USA"), real["USA"][1]
        for tag, c in sorted(countries.items(), key=lambda entry: -entry[1].get("gdp", 0)):
            if not c.get("pop"):
                continue
            head = c.get("gdp", 0) / c["pop"]
            off = (head / (us["gdp"] / us["pop"])) / (real[tag][1] / us_real) if us and us.get("gdp") and tag in real else 0
            print(f"{tag:4}{c['pop'] / 1e6:7.1f}m{c.get('gdp', 0) / 1e6:8.1f}m{head:8.2f}{real.get(tag, (0, 0))[1]:7.0f}{off:6.2f}"
                  + "".join(f"{c.get(k, 0):{w}.1f}" for k, w in (("wealth", 8), ("sol", 6), ("poor", 6), ("middle", 7), ("rich", 6)))
                  + f"{c.get('idle', 0):6.0%}{c.get('peasants', 0):9.0%}{c.get('prestige', 0):9.0f}")
    for date, countries in read_markets(sys.argv[1:]).items():
        print(f"\nMarkets, {date}")
        for tag, c in countries.items():
            prices = sorted(c["prices"].items(), key=lambda entry: -entry[1])
            print(f"{tag} prices: " + ", ".join(f"{good} {price:+.0%}" for good, price in prices))
            print(f"{tag} staff: " + ", ".join(f"{kind} {c['staffed'].get(kind, 0) / n:.0%} of {n:.0f}"
                                              for kind, n in c["levels"].items() if n))
    print("\nPorts with less than a quarter of their levels staffed, or short of an input: levels, and prices as shares above base")
    for path in sys.argv[1:]:
        for m in PORTS.finditer(Path(path).read_text(encoding="utf-8", errors="replace")):
            c = {k: float(v) for k, v in FIELD.findall(m[3])}
            if len(c) < 5:  # the log can break off within a line
                continue
            if c["short"] or c["staffed"] < c["levels"] / 4:
                print(f"{m[1]:18} {m[2]} {c['staffed']:.1f} of {c['levels']:.0f} staffed, {c['short']:.0f} short, "
                      f"steamers {c['steamers']:+.0%}, merchant marine {c['merchant_marine']:+.0%}")
    print("\nStates with idle workers: the date, the share without work, people, farmland and what is free of it")
    for path in sys.argv[1:]:
        for m in IDLE.finditer(Path(path).read_text(encoding="utf-8", errors="replace")):
            print(f"{m[1]:18} {m[2]} {m[4].strip():24} {m[3]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
