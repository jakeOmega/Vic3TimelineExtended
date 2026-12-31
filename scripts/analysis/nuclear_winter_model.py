#!/usr/bin/env python3
"""What a nuclear war's smoke does to farms: the mod's figures beside the published crop losses (owner, 2026-12-31).

Reads the script's own constants. The dust stock steps monthly as gw_nuclear_dust_next writes it; no country adapts to
it, so its depth is the cooling gap Climate Dislocation charges (climate_dislocation_values.txt), and a farm loses
gw_climate_dislocation's farm line plus its every-building line, both throughput points a degree. Throughput adds up
with a farm's own bonuses (technology, soils, economy of scale), so the output lost is points / (1 + bonus). BONUS is
an estimate: about +35% in 1946, +60-70% late.

The studies' figures are Xia et al., Nature Food 2022: world crop calories down 7% in years 1-5 after 100 15-kiloton
weapons, up to 50% after 500 of 100 kilotons, about 90% three to four years after 4,400 of 100 kilotons. One game
warhead is taken as 30 small weapons or 10 of 100 kilotons.

    python3 scripts/analysis/nuclear_winter_model.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BONUS = 0.5
# Before 2026-12-31: per city, the decay, the stock's cap, the cap on the gap.
OLD = {"city": 0.05, "rate": 0.08, "stock": 4.0, "gap": 2.0}
STUDIES = {3.3: 7, 50: 50, 440: 90}   # game warheads: percent of world crop calories lost


def _number(path, name):
    text = (ROOT / path).read_text(encoding="utf-8-sig")
    return float(re.search(rf"(?m)^\s*{name} = (-?[\d.]+)", text).group(1))


def new():
    aerosol = "common/script_values/global_warming_aerosol_values.txt"
    gap = _number("common/script_values/climate_dislocation_values.txt", "gw_dislocation_gap_max")
    stock = _number(aerosol, "gw_nuclear_dust_max")
    return {"city": _number(aerosol, "gw_nuclear_dust_city"), "rate": _number(aerosol, "gw_nuclear_dust_rate"),
            "stock": stock, "gap": gap + stock}


def points_per_degree():
    text = (ROOT / "common/static_modifiers/extra_modifiers.txt").read_text(encoding="utf-8-sig")
    body = text[text.index("\ngw_climate_dislocation = {"):]
    body = body[:body.index("\n}")]
    return -100 * sum(float(re.search(rf"\b{f} = (-?[\d.]+)", body).group(1))
                      for f in ("building_throughput_add", "building_group_bg_agriculture_throughput_add"))


def dust_path(warheads, p, months=240):
    """The dust each month after `warheads` city strikes land within one month."""
    dust, out = min(p["stock"], round(warheads * p["city"], 2)), []
    for _ in range(months):
        out.append(dust)
        dust = max(0.0, round(dust - max(0.01, dust * p["rate"]), 2)) if dust > 0 else 0.0
    return out


def lost(dust, p, bonus=BONUS):
    """Percent of a farm's output lost under this much dust."""
    return min(100.0, points_per_degree() * min(dust, p["gap"]) / (1 + bonus))


def summary(warheads, p):
    path = [lost(d, p) for d in dust_path(warheads, p)]
    first = sum(path[:60]) / 60
    return {"peak": path[0], "years_1_5": first, "years_over_10": sum(x >= 10 for x in path) / 12,
            "years_over_half_peak": sum(x >= path[0] / 2 for x in path) / 12}


def main():
    p = new()
    print(f"{p}  farm points a degree {points_per_degree():.0f}")
    for each in (1, 5, 25, 150, 300):
        for name, q in (("before", OLD), ("now", p)):
            s = summary(2 * each, q)
            print(f"{each:4} a side {name:7} peak -{s['peak']:.0f}%  years 1-5 -{s['years_1_5']:.0f}%  "
                  f"over 10% lost for {s['years_over_10']:.1f} years, over half the peak {s['years_over_half_peak']:.1f}")
    for w in (2, 10, 50, 100, 600):
        path = dust_path(w, p)
        print(w, "cities: points", *(f"y{y} {points_per_degree() * path[12 * y]:.0f}" for y in (0, 1, 3, 5, 8, 10)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
