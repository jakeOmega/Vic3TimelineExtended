#!/usr/bin/env python3
"""How many services industry would buy with Business Services, on the owner's own saves.

    .venv/bin/python scripts/analysis/business_services_model.py

Reads scripts/analysis/econ_series_c480d386.json (one game, 1867 to 2045) and the mod's methods. For each date it
gives the services the town centers made, what they sold for, and what the twelve industries of
te_business_services_pms.txt would buy on the best contract the country's technology opens, in proportion to what each
industry sold. Two ends of what follows: the price if the towns make no more than before, or the jobs if they hire
until the price is back where it was. The game lands in between.

Arithmetic, not a forecast. It works on national averages, though services are priced state by state, so where the
average is over the break-even price some states still buy, and the other way round. Town output leaves out throughput
bonuses, so the prices read a little high. Vanilla has no column that moves: no industry of its buys services.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from scripts.analysis import econ_sim_data as D  # noqa: E402

GROUP = "pmg_business_services_building_"
TIERS = ("contracted_services", "outsourced_services", "integrated_services")
BASE = 30.0         # the base price of services
STOP = 45.0         # about where a contract stops paying
RANGE, FACTOR = 0.999, 4    # PRICE_RANGE and BUY_SELL_DIFF_AT_MAX_FACTOR, common/defines/extra_defines.txt


class Methods:
    def __init__(self):
        ms = D.load_mod_state()
        self.pms, self.groups = ms.get_data("PMs"), ms.get_data("PM Groups")
        self.buildings, self.techs = ms.get_data("Buildings"), ms.get_data("Technologies")
        self.price = {g: float(D.val(D.val(b)["cost"])) for g, b in ms.get_data("Goods").items() if "cost" in D.val(b)}

    def goods(self, name: str) -> dict[str, float]:
        """A level's goods at full staff: made positive, used negative."""
        found: dict[str, float] = {}
        for block in D._blocks(D.val(self.pms[name]).get("building_modifiers", [])):
            for scale in block.values():
                for part in D._blocks(scale):
                    for key, n in part.items():
                        if m := re.match(r"goods_(input|output)_(.+)_add$", key):
                            found[m[2]] = found.get(m[2], 0) + D._number(n, key) * (1 if m[1] == "output" else -1)
        return found

    def made(self, name: str) -> float:
        return sum(self.price[g] * n for g, n in self.goods(name).items() if n > 0) if name in self.pms else 0.0

    def earned(self, name: str) -> float:
        return sum(self.price[g] * n for g, n in self.goods(name).items())

    def tech(self, name: str) -> str | None:
        found = D.val(D.val(self.pms[name]).get("unlocking_technologies"))
        return D._names(found)[0] if isinstance(found, list) and found else None

    def era(self, name: str) -> int:
        tech = self.tech(name)
        return int(D.val(D.val(self.techs[tech])["era"]).split("_")[1]) if tech else 0

    def in_group(self, group: str) -> list[str]:
        return D._names(D.val(self.groups[group])["production_methods"])

    def groups_of(self, building: str) -> list[str]:
        return D._names(D.val(self.buildings[building])["production_method_groups"])

    def industries(self) -> list[str]:
        return [g[len(GROUP) - len("building_"):] for g in self.groups if g.startswith(GROUP)]


def price(sold: float, bought: float) -> float:
    gap = (bought - sold) / max(min(sold, bought), 1e-9) / (FACTOR - 1)
    return BASE * (1 + RANGE * max(-1.0, min(1.0, gap)))


def bought_at(p: float) -> float:
    """What is bought for each unit made when the price is p: `price` the other way round."""
    gap = (p / BASE - 1) / RANGE * (FACTOR - 1)
    return 1 + gap if gap >= 0 else 1 / (1 - gap)


def rows(m: Methods):
    data = json.loads((REPO / "scripts/analysis/econ_series_c480d386.json").read_text(encoding="utf-8"))
    for who, series in data["series"].items():
        if who == "union":
            continue
        for point in series["points"]:
            here = point["slice"]["buildings_by_type"]
            towns = here["building_urban_center"]
            staff = towns["staffing"] / towns["levels"]
            made = staff * sum(n * m.goods(k).get("services", 0) for k, n in towns["pms"].items() if k in m.pms)
            now = min(BASE * (1 + RANGE), towns["goods_sales"] / made)
            known = set(point["owner"]["acquired_techs"])
            wanted = 0.0
            for b in m.industries():
                tiers = [n for t in TIERS if m.tech(n := f"pm_{t}_{b}") in known]
                output = sum(m.made(k) * n for k, n in here[b]["pms"].items()) if b in here else 0
                if tiers and output:
                    wanted += here[b]["goods_sales"] * -m.goods(tiers[-1])["services"] * here[b]["levels"] / output
            share = wanted / made
            after = now
            if now < STOP and share:
                after = min(STOP, price(1, bought_at(now) + share))
            yield {"who": who, "year": int(point["date"].split(".")[0]), "staff": staff, "price": now, "share": share,
                   "after": after, "jobs": towns["employees"] * share if now < STOP else 0.0,
                   "idle": point["slice"]["unemployed"]}


def main() -> int:
    print("country year  town staff  price now  could buy  price if no more made  or town jobs added  out of work now")
    for r in rows(Methods()):
        print(f"{r['who']:7} {r['year']}  {r['staff']:9.0%}  {r['price']:9.1f}  {r['share']:9.0%}  {r['after']:21.1f}"
              f"  {r['jobs'] / 1e6:17.1f}m  {r['idle'] / 1e6:14.1f}m")
    return 0


if __name__ == "__main__":
    sys.exit(main())
