#!/usr/bin/env python3
"""Refresh the rows of data/industry.csv that come from Our World in Data's tables. The method is in docs/industry_method.md.

    read_industry.py download DIR    fetch the tables into DIR (about 15 MB, not committed)
    read_industry.py DIR             rewrite their rows in data/industry.csv; rows of other products stay as they are

Each country gets the latest year its source has. A territory's output goes to the country that owns it on the map, and a
divided country's is shared out by the people each side holds (data/economy)."""
from __future__ import annotations

import csv
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
TABLE = DATA / "industry.csv"
FIELDS = ("tag", "product", "amount", "unit", "year", "sources", "note")
ENERGY = "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv"
GRAPHER = "https://ourworldindata.org/grapher/{}.csv"
OLDEST = 2022       # an older figure is left out

# {product: columns of the energy table added together}
ELECTRICITY = {f"electricity_{name}": tuple(f"{c}_electricity" for c in columns) for name, columns in {
    "coal": ("coal",), "gas": ("gas",), "oil": ("oil",), "nuclear": ("nuclear",), "hydro": ("hydro",), "wind": ("wind",),
    "solar": ("solar",), "biomass_other": ("biofuel", "other_renewable_exc_biofuel")}.items()}

# (table, column, product, unit, what one unit of the source is worth, smallest amount kept, source)
GRAPHS = (
    ("cereal-production", "Cereals - Production (tonnes)", "grain", "million tonnes", 1e-6, 0.01, "owid_fao"),
    ("meat-production-tonnes", "All meat - Production (tonnes)", "meat", "million tonnes", 1e-6, 0.005, "owid_fao"),
    ("fertilizer-production-by-nutrient-type-npk", "Nitrogen", "fertilizer_nitrogen", "million tonnes of N", 1e-6, 0.005,
     "owid_fao_fertilizer"),
    ("fertilizer-production-by-nutrient-type-npk", "Phosphate", "fertilizer_phosphate", "million tonnes of P2O5", 1e-6, 0.005,
     "owid_fao_fertilizer"),
    ("fertilizer-production-by-nutrient-type-npk", "Potassium", "fertilizer_potash", "million tonnes of K2O", 1e-6, 0.005,
     "owid_fao_fertilizer"),
    ("air-passengers-carried", "Air transport, passengers carried", "air_passengers", "million", 1e-6, 0.05, "owid_icao"),
)
PRODUCTS = (*ELECTRICITY, *(g[2] for g in GRAPHS))

# Codes the map's table lacks, or gives to a side that doesn't hold the counted land
CODES = {"OWID_KOS": "KOS", "KNA": "KNA", "ATG": "ATG", "DMA": "DMA", "LCA": "LCA", "VCT": "VCT", "GRD": "GRD", "TUV": "TVL",
         "SSD": "SDS", "PSE": "PAL", "ESH": "MOR"}
DIVIDED = {"LBY": ("LBY", "LBE"), "YEM": ("YEM", "HOU", "SYE"), "SDN": ("SUD", "RSF"), "SOM": ("SOM", "SOL"),
           "SYR": ("SYR", "SDF"), "COD": ("KON", "AFC"), "MMR": ("BUR", "ARK", "UWS")}
# The source stops in 2022 for Ukraine, so its rows are set by hand
SKIP = {("UKR", product) for product in ELECTRICITY}


def read_table(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def owners() -> dict[str, str]:
    """{country code: the tag that owns it on the map}"""
    return {r["natural_earth"]: r["owner"].rstrip("*") for r in read_table(DATA / "modern_tags.csv")} | CODES


def people() -> dict[str, float]:
    held: dict[str, float] = defaultdict(float)
    for path in sorted((DATA / "economy").glob("*.csv")):
        for row in read_table(path):
            held[row["owner"]] += float(row["population"])
    return held


def share_out(product: str, unit: str, source: str, smallest: float, figures: dict[str, tuple[int, float]]) -> list[dict[str, str]]:
    """Rows from {country code: (year, amount)}."""
    tag_of, held = owners(), people()       # Palau and Kiribati aren't on the map, so nobody lives there
    amounts: dict[str, float] = defaultdict(float)
    biggest: dict[str, tuple[float, int, str]] = {}
    parts: dict[str, set[str]] = defaultdict(set)
    notes: dict[str, str] = {}
    for code, (year, amount) in figures.items():
        if tag_of.get(code) not in held or (tag_of[code], product) in SKIP or not amount:
            continue
        sides = DIVIDED.get(code, (tag_of[code],))
        for tag in sides:
            part = amount * held[tag] / sum(held[t] for t in sides) if len(sides) > 1 else amount
            amounts[tag] += part
            parts[tag].add(code)
            biggest[tag] = max(biggest.get(tag, (0, 0, "")), (part, year, code))
            if len(sides) > 1:
                notes[tag] = f"Estimate: its share, by people, of the {amount:.4g} counted for the whole country"
    rows = []
    for tag, amount in sorted(amounts.items(), key=lambda item: -item[1]):
        if amount < smallest:
            continue
        others = sorted(parts[tag] - {biggest[tag][2]})
        if others:
            notes[tag] = f"With {', '.join(others)}"
        rows.append({"tag": tag, "product": product, "amount": f"{amount:.4g}" if amount < 1000 else f"{amount:.0f}",
                     "unit": unit, "year": str(biggest[tag][1]), "sources": source, "note": notes.get(tag, "")})
    return rows


def latest(rows: list[dict[str, str]], code: str, year: str, amount) -> dict[str, tuple[int, float]]:
    found: dict[str, tuple[int, float]] = {}
    for row in rows:
        value = amount(row)
        if value is not None and OLDEST <= int(row[year]) <= 2025 and int(row[year]) >= found.get(row[code], (0, 0))[0]:
            found[row[code]] = (int(row[year]), value)
    return found


def build(folder: Path) -> list[dict[str, str]]:
    rows = []
    energy = read_table(folder / "owid-energy-data.csv")
    for row in energy:
        row["iso_code"] = "OWID_KOS" if row["country"] == "Kosovo" else row["iso_code"]
    # A year with neither coal nor hydro given, if only as 0, has no mix by source yet. A total of 0 is a gap
    energy = [r for r in energy if r["iso_code"] and (r["coal_electricity"] or r["hydro_electricity"]) and float(r["electricity_generation"] or 0)]
    for product, columns in ELECTRICITY.items():
        figures = latest(energy, "iso_code", "year", lambda r: sum(float(r[c] or 0) for c in columns))
        rows += share_out(product, "TWh", "owid_energy", 0.005, figures)
    for name, column, product, unit, worth, smallest, source in GRAPHS:
        figures = latest(read_table(folder / f"{name}.csv"), "Code", "Year",
                         lambda r: float(r[column]) * worth if r[column] else None)
        rows += share_out(product, unit, source, smallest, figures)
    return rows


def download(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, url in ({"owid-energy-data": ENERGY} | {g[0]: GRAPHER.format(g[0]) for g in GRAPHS}).items():
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=60) as answer:
            (folder / f"{name}.csv").write_bytes(answer.read())


def main() -> None:
    if sys.argv[1:2] == ["download"] and len(sys.argv) == 3:
        return download(Path(sys.argv[2]))
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    kept = [r for r in read_table(TABLE) if r["product"] not in PRODUCTS or (r["tag"], r["product"]) in SKIP] if TABLE.exists() else []
    rows = kept + build(Path(sys.argv[1]))
    order = {product: i for i, product in enumerate(dict.fromkeys([*ELECTRICITY, *(r["product"] for r in kept), *PRODUCTS]))}
    rows.sort(key=lambda r: (order[r["product"]], -float(r["amount"]), r["tag"]))
    with TABLE.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
