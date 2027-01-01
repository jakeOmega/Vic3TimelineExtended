#!/usr/bin/env python3
"""Who emits what in a plain-text save: emissions by sector and country, beside the real world's.

Usage:
    emissions_report.py save.v3 [--companion modern_start_2026] [--top 12] [--json]

Every building's methods are priced at their generated emission lines
(state_greenhouse_gas_emissions_add and state_process_emissions_add, capture
included), times staffed levels and throughput, and summed by sector. The
yearly snapshot each state stores (gw_state_emis) gives the game's own total;
what it holds beyond the buildings is homes, cars and peasants, less the cuts
of national policies.

A start of its own (companions/) redefines methods: name it with --companion,
or the figures miss its changes.

The real figures are greenhouse gases in 2023, land use left out, from Climate
Watch by way of Our World in Data
(https://ourworldindata.org/grapher/ghg-emissions-by-sector).

Reads plain-text saves only (debug mode writes them), in about 20 seconds.
Method and findings: docs/systems/mod_systems/global_warming.md.
"""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import save_world_report as swr  # noqa: E402
from paradox_file_parser import INJECT_DIRECTIVES, ParadoxFileParser  # noqa: E402
from pm_emissions import _DEFINITION, PROCESS_MODIFIER, STATE_MODIFIER, _end, _mask  # noqa: E402

LINE = re.compile(rf"\b({STATE_MODIFIER}|{PROCESS_MODIFIER})\s*=\s*(-?[\d.]+)")
# Percent of the world's greenhouse gases in 2023: China 27.3, and so on.
REAL_SHARES = {"CHI": 27.3, "USA": 11.4, "BHT": 8.0, "EU": 6.3, "RUS": 4.7, "BRZ": 2.4, "IDN": 2.2, "JAP": 2.1,
               "PER": 2.0, "ARA": 1.6, "SKO": 1.4, "MEX": 1.4, "PAK": 1.1, "TUR": 1.0}
# The European Union's 27 members by their tags in the 2026 start.
EU = frozenset("AUS BEL BUL CRO CYP CZE DEN EST FIN FRA GER GRE HUN IRE ITA LAT LIT LUX MAL NET POL POR ROM SLK SLO "
               "SPA SWE".split())


def sector(building):
    """The sector a building type is counted under. Anything unnamed is other industry."""
    name = building.removeprefix("building_")
    if "power" in name:
        return "electricity"
    if "steel" in name:
        return "steel"
    if name == "construction_sector":
        return "cement"
    if name in ("railway", "highway", "port", "airport", "trade_center"):
        return "transport"
    if name in ("coal_mine", "oil_rig"):
        return "coal and oil fields"
    if name.endswith("_mine"):
        return "other mines"
    if name in ("livestock_ranch", "vineyard") or "farm" in name or "plantation" in name:
        return "farms"
    return "other industry"


def method_emissions(folders):
    """{method: displayed units a level} over production_methods folders in load order.

    A later full definition replaces an earlier one with its injects; an INJECT
    adds to what is there.
    """
    amounts, split = Counter(), ParadoxFileParser()._split_directive
    for folder in folders:
        for path in sorted(Path(folder).glob("*.txt")):
            text = _mask(path.read_text(encoding="utf-8-sig"))
            for match in _DEFINITION.finditer(text):
                directive, name = split(match[1])
                figure = sum(float(m[2]) for m in LINE.finditer(text[match.end():_end(text, match.end() - 1)]))
                amounts[name] = figure + (amounts[name] if directive in INJECT_DIRECTIVES else 0)
    return {name: amount for name, amount in amounts.items() if amount}


def variable(items, name):
    """A stored script variable's value (the save keeps five decimals as an integer), or 0."""
    stack = [items]
    while stack:
        entry = stack.pop()
        if swr.field(entry, "flag") == name:
            return int(swr.field(swr.field(entry, "data", []), "identity", 0)) / 100000
        stack.extend(value for _, value in entry if isinstance(value, list))
    return 0.0


def report(path, amounts):
    """{date, snapshot: {tag: units}, sectors: {sector: {tag: units}}}, in the units the entry shows as thousands."""
    if not swr.is_text_save(path):
        raise ValueError(f"{path} is a binary save; this report reads plain-text ones")
    world = swr.World(path)
    try:
        mapped = world.source.mapped
        owner, snapshot, sectors = {}, Counter(), defaultdict(Counter)
        for state, items in swr.text_entries(mapped, b"states", {b"country", b"variables"}):
            country = swr.as_country(swr.field(items, "country"))
            if country is not None:
                owner[state] = world.label(country)
                snapshot[owner[state]] += variable(swr.field(items, "variables", []), "gw_state_emis")
        keep = {b"building", b"state", b"staffing", b"throughput", b"production_methods"}
        for _, items in swr.text_entries(mapped, b"building_manager", keep):
            tag = owner.get(swr.as_int(swr.field(items, "state")))
            methods = swr.field(items, "production_methods")
            if tag is None or not isinstance(methods, list):
                continue
            level = sum(amounts.get(method, 0) for _, method in methods)
            if level:
                run = float(swr.field(items, "staffing", 0)) * float(swr.field(items, "throughput", 1))
                sectors[sector(swr.field(items, "building"))][tag] += level * run / 1000
        return {"date": world.date, "snapshot": dict(snapshot), "sectors": {k: dict(v) for k, v in sectors.items()}}
    finally:
        world.close()


def share(figures, tag):
    total = sum(figures.values())
    part = sum(figures.get(t, 0) for t in EU) if tag == "EU" else figures.get(tag, 0)
    return 100 * part / total if total else 0.0


def render(result, top):
    buildings = Counter()
    for figures in result["sectors"].values():
        buildings.update(figures)
    world = sum(result["snapshot"].values())
    biggest = sorted(result["snapshot"], key=result["snapshot"].get, reverse=True)
    tags = ["EU", *(t for t in biggest if t not in EU)][:top]
    tags.sort(key=lambda t: -share(result["snapshot"], t))
    width = max(len(t) for t in tags) + 1
    def line(name, total, cells):
        return f"{name:<22}{total:>8} " + "".join(f"{cell:>{max(width, 5)}}" for cell in cells)
    def shares(figures):
        return [f"{share(figures, t):.0f}" for t in tags]
    out = [f"{result['date']}: {world:.0f} a year in the game's own snapshots, {sum(buildings.values()):.0f} "
           "from buildings at this moment", "", line("sector, % by country", "total", tags)]
    for name, figures in sorted(result["sectors"].items(), key=lambda row: -sum(row[1].values())):
        out.append(line(name, f"{sum(figures.values()):.1f}", shares(figures)))
    out.append(line("all buildings", f"{sum(buildings.values()):.1f}", shares(buildings)))
    out.append(line("game's snapshot", f"{world:.1f}", [f"{share(result['snapshot'], t):.1f}" for t in tags]))
    out.append(line("real, 2023", "", [REAL_SHARES.get(t, "-") for t in tags]))
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("save")
    parser.add_argument("--companion", help="a folder of companions/ whose methods the game ran on")
    parser.add_argument("--top", type=int, default=12, help="countries to print")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    roots = [ROOT] + ([ROOT / "companions" / args.companion] if args.companion else [])
    folders = [root / "common/production_methods" for root in roots]
    if missing := [str(folder) for folder in folders if not folder.is_dir()]:
        parser.error(f"no such folder: {missing[0]}")
    result = report(args.save, method_emissions(folders))
    print(json.dumps(result, indent=1) if args.json else render(result, args.top))


if __name__ == "__main__":
    main()
