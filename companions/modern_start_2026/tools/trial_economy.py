#!/usr/bin/env python3
"""Phase 0 trial: can the 1946 economy model balance the US, China and Germany of 2026?

    trial_economy.py [--cache FILE]     FILE keeps the merged game data, so that later runs start at once

One linear program over the three countries. Each picks how many of each building to run, and how, from the methods of
technology eras 1 to 9; goods that travel are pooled between the three. People, incomes and work are ROUND FIGURES FOR
THE TRIAL, not sourced data. A good none of the three can make enough of may be bought from the rest of the world at
OUTSIDE times its price. It then works out prices with the main mod's rule, GDP, wages and each building's profit.

What it leaves out: armies, government offices beyond a share of jobs, economies of scale, companies, taxes, and where
in a country things stand."""

from __future__ import annotations

import argparse
import math
import pickle
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_economy as model  # noqa: E402

# people, income a head (1990 dollars, the unit of the 1946 tables), and the part of workers in farms and industry
COUNTRIES = {"USA": (345e6, 36000, 0.02, 0.19), "CHI": (1410e6, 11500, 0.22, 0.31), "GER": (84e6, 27000, 0.013, 0.27)}
LAST_ERA = 9
OUTSIDE = 1.5
WORKING, IDLE, OFFICIALS = 0.25, 0.08, 0.12
WAGE_SHARE = 0.55
ABROAD = 0.35
FEW = {"building_airport": 0.01, "building_highway": 0.02, "building_tourism_industry": 0.05}  # most of the jobs in each
FUTURE = {"antimatter", "advanced_materials", "works_investment", "grid_power", "clippers", "launch_capacity"}
LOCAL = ("services", "transportation", "electricity", "digital_access")
NOT_TRADED = {*LOCAL, "construction", "merchant_marine", "gold"}
ADDED = {"farm": (), "industry": (
    "electronic_components_and_semiconductor_industry", "electrics_industry_appliances", "robotics_industry",
    "renewable_energy_plant", "nuclear_plant", "hydro_plant", "synthetics_plant_oil", "synthetics_plant_sugar",
    "synthetics_plant_opium", "synthetics_plant_wood", "synthetics_plant_drinks", "bauxite_mine", "manganese_mine",
    "nickel_cobalt_mine", "lithium_mine", "rare_earth_metals_mine", "platinum_group_metals_mine",
    "phosphate_mine", "potash_mine", "specialty_alloy_metal_mine", "graphite_mine"),
    "service": ("software_industry", "network_infrastructure", "airport", "highway", "tourism_industry")}
FACTORIES = model.FACTORIES | {f"building_{b}" for b in ADDED["industry"] if not b.endswith(("_mine", "_plant"))} \
    | {"building_software_industry"}
MINING = model.MINES | {f"building_{b}" for b in ADDED["industry"] if b.endswith("_mine")}
# The state regions of each, whole, which is near enough for land and mines
US_STATES = """ALABAMA ARIZONA ARKANSAS CALIFORNIA COLORADO CONNECTICUT DELAWARE DISTRICT_OF_COLUMBIA FLORIDA GEORGIA IDAHO
ILLINOIS INDIANA IOWA KANSAS KENTUCKY LOUISIANA MAINE MARYLAND MASSACHUSETTS MICHIGAN MINNESOTA MISSISSIPPI
MISSOURI MONTANA NEBRASKA NEVADA NEW_HAMPSHIRE NEW_JERSEY NEW_MEXICO NEW_YORK NORTH_CAROLINA NORTH_DAKOTA OHIO
OKLAHOMA OREGON PENNSYLVANIA RHODE_ISLAND SOUTH_CAROLINA SOUTH_DAKOTA TENNESSEE TEXAS UTAH VERMONT VIRGINIA
WASHINGTON WEST_VIRGINIA WISCONSIN WYOMING ALASKA HAWAIIAN_ISLANDS PUERTO_RICO""".split()
CHINA = """LHASA NGARI SICHUAN YUNNAN GUIZHOU SHAOZHOU GUANGXI CHONGQING GUANGDONG FUJIAN HENAN JIANGXI SOUTHERN_ANHUI
NORTHERN_ANHUI WESTERN_HUBEI EASTERN_HUBEI HUNAN ZHEJIANG NANJING SUZHOU BEIJING SHANXI JIANGSU ZHILI SHANDONG
ALXA HINGGAN NINGXIA GANSU XIAN QINGHAI SHENGJING SOUTHERN_MANCHURIA NORTHERN_MANCHURIA DZUNGARIA TIANSHAN""".split()
GERMANY = """BRANDENBURG SAXONY BAVARIA NORTH_RHINE RHINELAND RUHR HANNOVER WURTTEMBERG BADEN HESSE
SCHLESWIG_HOLSTEIN MECKLENBURG WESTPHALIA ANHALT FRANCONIA ELBE""".split()


def load(cache: str | None) -> None:
    path = Path(cache) if cache else None
    if path and path.exists():
        game, eras, regions = pickle.loads(path.read_bytes())
    else:
        game, eras, regions = model.game(), model.eras(), model.regions()
        if path:
            path.write_bytes(pickle.dumps((game, eras, regions)))
    model.game, model.eras, model.regions = lambda: game, lambda: eras, lambda: regions


def wealth(income: float) -> float:
    """The 1946 curve, carried on past the America of 1946."""
    return min(55.0, max(5.0, 5 + 17 * math.log(max(income, 400) / 400) / math.log(9200 / 400)))


def wanted(people: float, income: float, supply: dict[str, float]) -> dict[str, float]:
    """The goods a country's people buy in a week at full living standards (build_economy.buys, with modern goods)."""
    family = (1 + 0.5 * (1 - WORKING) / WORKING) / 10000
    found: dict[str, float] = defaultdict(float)
    for need, value in model.needs(wealth(income)).items():
        entries = model.game()["Pop Needs"][need]["entry"]
        weights = {}
        for entry in entries if isinstance(entries, list) else [entries]:
            entry = model.body(entry)
            good = str(model.body(entry["goods"]))
            if good not in FUTURE | {"magnetic_drive_ships"}:
                top = float(model.body(entry["max_supply_share"])) if "max_supply_share" in entry else 1.0
                each = float(model.body(entry["weight"])) if "weight" in entry else 1.0
                weights[good] = each * top * supply.get(good, 1.0)
        total = sum(weights.values())
        for good, w in weights.items():
            if total:
                found[good] += people * WORKING * family * value * w / total / model.price(good)
    found["construction"] += people / 1e6 * 1.2 * income / 1000
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cache")
    parser.add_argument("--era", type=int, default=LAST_ERA, help="the last technology era whose methods are in use")
    parser.add_argument("--living", type=float, default=2.5, help="the most people may buy, against what their income suggests")
    parser.add_argument("--towns", type=int, default=1, help="how many of the newest kinds of town center may run")
    parser.add_argument("--behind", type=int, default=0, help="how many steps behind its newest method a works may run")
    parser.add_argument("--idle", type=float, default=0.01, help="what a missing job costs the plan")
    args = parser.parse_args()
    load(args.cache)
    model.LATER = FUTURE
    model.NEWEST = f"era_{args.era + 1}"
    model.NOT_YET = set()
    sectors = dict(model.SECTORS)
    for sector, names in ADDED.items():
        sectors.update({f"building_{b}": sector for b in names})
    sectors.pop("building_gold_mine", None)
    known = frozenset(t for t in model.eras() if model.era(t) <= args.era)
    laws = frozenset({"law_homesteading", "law_interventionism", "law_free_trade", "law_multicultural",
                      "law_presidential_republic", "law_total_separation", "law_fiat_currency", "law_national_bank"})
    held = {"USA": set(US_STATES), "CHI": set(CHINA), "GER": set(GERMANY)}
    regions = model.regions()
    held = {tag: {s for s in states if s in regions} for tag, states in held.items()}
    print("states:", {tag: len(s) for tag, s in held.items()})

    tags = list(COUNTRIES)
    columns, recipes = [], []
    for tag, (people, income, *_ ) in COUNTRIES.items():
        for building in sorted(sectors):
            if building not in model.game()["Buildings"]:
                raise SystemExit(f"no such building: {building}")
            steps = range(args.behind + 1) if building != "building_urban_center" else (0,)
            ways = list({r.methods: r for b in steps for r in model.ways(building, known, laws, income, b)}.values())
            if building == "building_urban_center":     # the newest: older ones would hide idle workers
                newest = list(dict.fromkeys(r.methods[0] for r in ways))[-args.towns:]
                ways = [r for r in ways if r.methods[0] in newest]
            for r in ways[-24 * (args.behind + 1):]:
                if any(v > 0 for v in r.goods.values()):
                    columns.append(tag)
                    recipes.append(r)
    n = len(recipes)
    goods = sorted({g for r in recipes for g in r.goods} | {g for t in tags for g in wanted(*COUNTRIES[t][:2], {})})
    goods = [g for g in goods if g != "gold"]
    made_somewhere = {g for r in recipes for g, v in r.goods.items() if v > 0}
    row = {(t, g): i for i, (t, g) in enumerate((t, g) for t in tags for g in goods)}
    m, k = len(row), len(tags)
    price = np.array([model.price(g) for _ in tags for g in goods])
    # Unknowns: levels, living standards, bought abroad (from the others or outside), sold to the others, short, glut,
    # bought outside, jobs missing by sector
    at = dict(zip(("level", "living", "buy", "sell", "short", "glut", "outside", "idle"),
                  np.cumsum([0, n, k, m, m, m, m, m])))
    size = at["idle"] + 3 * k
    supply = {t: {} for t in tags}
    for _ in range(3):
        eq, eq_to = lil_matrix((m + len(goods), size)), np.zeros(m + len(goods))
        for i, (t, r) in enumerate(zip(columns, recipes)):
            for g, v in r.goods.items():
                if (t, g) in row:
                    eq[row[t, g], i] = v
        wants = {t: wanted(*COUNTRIES[t][:2], supply[t]) for t in tags}
        for (t, g), i in row.items():
            eq[i, at["living"] + tags.index(t)] = -wants[t].get(g, 0)
            for name, sign in (("buy", 1), ("sell", -1), ("short", 1), ("glut", -1), ("outside", 1)):
                eq[i, at[name] + i] = sign
            eq[m + goods.index(g), at["buy"] + i] = 1
            eq[m + goods.index(g), at["sell"] + i] = -1
        ub, ub_to = [], []

        def limit(entries: dict[int, float], most: float) -> None:
            ub.append(entries)
            ub_to.append(most)
        for j, t in enumerate(tags):
            people, income, farm, industry = COUNTRIES[t]
            workers = people * WORKING * (1 - IDLE - OFFICIALS)
            shares = {"farm": farm, "industry": industry, "service": 1 - farm - industry}
            mine = [i for i in range(n) if columns[i] == t]
            limit({i: recipes[i].jobs for i in mine}, workers)
            for s, (sector, part) in enumerate(shares.items()):
                own = {i: recipes[i].jobs for i in mine if sectors[recipes[i].building] == sector}
                limit(own, 1.1 * part * workers)
                limit({**{i: -v for i, v in own.items()}, at["idle"] + 3 * j + s: -1}, -part * workers)
            for building, part in FEW.items():
                limit({i: recipes[i].jobs for i in mine if recipes[i].building == building}, part * workers)
            limit({i: recipes[i].jobs for i in mine if recipes[i].building in MINING}, 0.015 * workers)
            limit({i: 1 for i in mine if recipes[i].building == "building_art_academy"}, people / 1e7)
            # Trade pays for itself, and no country buys more than ABROAD of what it uses of a good its factories make
            books = {at["buy"] + row[t, g]: price[row[t, g]] for g in goods}
            books.update({at["sell"] + row[t, g]: -price[row[t, g]] for g in goods})
            slack = 0.05 * sum(v * model.price(g) for g, v in wants[t].items())
            limit(books, slack)
            limit({c: -v for c, v in books.items()}, slack)
            for g in goods:
                makers = {i: -ABROAD * recipes[i].goods[g] for i in mine
                          if recipes[i].goods.get(g, 0) > 0 and recipes[i].building in FACTORIES}
                if makers:
                    limit({**makers, at["buy"] + row[t, g]: 1 - ABROAD}, 0)
            land = sum(regions[s]["arable"] for s in held[t]) * 2      # with what technology adds
            limit({i: 1 for i in mine if recipes[i].building in model.FARMS}, land)
            for building in {recipes[i].building for i in mine} & (model.WILD | model.MINES | {
                    f"building_{b}" for b in ADDED["industry"] if b.endswith("_mine")}):
                cap = sum(regions[s]["caps"].get(building, 0) for s in held[t]) * 2
                limit({i: 1 for i in mine if recipes[i].building == building}, cap)
            for building in model.FARMS:
                if not any(building in regions[s]["grows"] for s in held[t]):
                    limit({i: 1 for i in mine if recipes[i].building == building}, 0)
            limit({i: (model.URBANIZATION if recipes[i].building == "building_urban_center"
                       else -model.urbanization(recipes[i].building)) for i in mine}, model.URBANIZATION)
        a = lil_matrix((len(ub), size))
        for i, entries in enumerate(ub):
            for c, v in entries.items():
                a[i, c] = v
        cost = np.zeros(size)
        for t in tags:
            cost[at["living"] + tags.index(t)] = -1.5 * sum(v * model.price(g) for g, v in wants[t].items())
        cost[at["buy"]:at["buy"] + m] = 0.02 * price
        cost[at["short"]:at["short"] + m] = 4 * price
        cost[at["glut"]:at["glut"] + m] = 0.3 * price
        cost[at["outside"]:at["outside"] + m] = OUTSIDE * price
        cost[at["idle"]:] = args.idle
        bounds = [(0, None)] * n + [(0.3, args.living)] * k + [(0, None)] * (size - n - k)
        for (t, g), i in row.items():
            if g in NOT_TRADED:
                for name in ("buy", "sell", "outside"):
                    bounds[at[name] + i] = (0, 0)
        answer = linprog(cost, a.tocsr(), ub_to, eq.tocsr(), eq_to, bounds, method="highs")
        if not answer.success:
            print("no solution:", answer.message)
            return 1
        x = answer.x
        for (t, g), i in row.items():
            got = sum(x[c] * recipes[c].goods[g] for c in range(n) if columns[c] == t and recipes[c].goods.get(g, 0) > 0) \
                + x[at["buy"] + i] + x[at["outside"] + i]
            used = got + x[at["short"] + i]
            supply[t][g] = min(1.0, max(0.02, supply[t].get(g, 1.0) * got / used)) if used else 0.02
    report(tags, columns, recipes, goods, row, x, at, sectors, wants, made_somewhere)
    return 0


def report(tags, columns, recipes, goods, row, x, at, sectors, wants, made_somewhere) -> None:
    outcome = {}
    for j, t in enumerate(tags):
        people, income, farm, industry = COUNTRIES[t]
        mine = [(recipes[i], x[i]) for i in range(len(recipes)) if columns[i] == t and x[i] > 0.5]
        cost = {}
        for g in goods:
            i = row[t, g]
            sold = sum(n * r.goods[g] for r, n in mine if r.goods.get(g, 0) > 0) + x[at["buy"] + i] + x[at["outside"] + i]
            bought = sold + x[at["short"] + i] - x[at["glut"] + i]
            ratio = (bought - sold) / max(min(bought, sold), 1e-9) if max(bought, sold) > 1 else 0
            cost[g] = model.price(g) * (1 + 0.999 * max(-1, min(1, ratio / 3)))
        cost["gold"] = model.price("gold")
        value = sum(n * v * cost[g] for r, n in mine for g, v in r.goods.items())
        jobs = sum(n * r.jobs for r, n in mine)
        wage = WAGE_SHARE * value / max(jobs, 1)
        outcome[t] = 52 * value / people
        by = {s: sum(n * r.jobs for r, n in mine if sectors[r.building] == s) for s in ("farm", "industry", "service")}
        print(f"\n== {t}: living {x[at['living'] + j]:.2f} of a wealth of {wealth(income):.0f}, jobs filled "
              f"{jobs / (people * WORKING * (1 - IDLE - OFFICIALS)):.0%} of workers; farm/industry/service "
              + "/".join(f"{v / jobs:.0%}" for v in by.values()) + f" against {farm:.0%}/{industry:.0%}/{1 - farm - industry:.0%}"
              + f"; made {52 * value / people:.1f} a head a year")
        total = sum(v * model.price(g) for g, v in wants[t].items()) * x[at["living"] + j]
        for name in ("short", "glut", "buy", "sell", "outside"):
            worth = {g: x[at[name] + row[t, g]] * model.price(g) for g in goods}
            top = sorted(worth.items(), key=lambda e: -e[1])[:9]
            print(f"  {name:8} {sum(worth.values()) / total:6.1%} of what people buy:", ", ".join(f"{g} {v / total:.1%}" for g, v in top if v / total > 0.001))
        off = {g: c / model.price(g) - 1 for g, c in cost.items() if abs(c / model.price(g) - 1) > 0.1}
        print("  prices over 10% from base:", ", ".join(f"{g} {v:+.0%}" for g, v in sorted(off.items(), key=lambda e: -abs(e[1]))) or "none")
        groups: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0])
        for r, n in mine:
            earned = sum(v * cost[g] for g, v in r.goods.items())
            for i, v in enumerate((n, n * r.jobs, n * (earned - wage * r.jobs))):
                groups[r.building.removeprefix("building_")][i] += v
        print("  jobs:", ", ".join(f"{b} {v[1] / jobs:.1%}" for b, v in sorted(groups.items(), key=lambda e: -e[1][1])[:16]))
        losing = {b: v for b, v in groups.items() if v[2] < 0}
        print(f"  losing money at the average wage ({sum(v[1] for v in losing.values()) / jobs:.0%} of jobs):",
              ", ".join(f"{b} {v[1] / jobs:.1%}" for b, v in sorted(losing.items(), key=lambda e: -e[1][1])[:14]))
    print("\nincome beside America's, model / real:", ", ".join(
        f"{t} {outcome[t] / outcome['USA']:.2f} / {COUNTRIES[t][1] / COUNTRIES['USA'][1]:.2f}" for t in tags))
    print("goods nobody can make here:", sorted(set(goods) - made_somewhere))


if __name__ == "__main__":
    raise SystemExit(main())
