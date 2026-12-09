"""Climate Dislocation: the adapted-temperature model (plan docs/superpowers/plans/2026-12-09-unified-local-climate.md,
D6; spec docs/superpowers/specs/2026-12-09-unified-local-climate-design.md).

Each country carries gw_t_adapted, the climate its farms, towns and trades are built for. Once a year it moves a share
of the way toward the felt anomaly:

    T_adapted += rate x (T_felt - T_adapted),   rate = 0.05, + 0.05 under Climate Adaptation, clamped 0-1

and gw_climate_dislocation applies at scale = min(|T_felt - T_adapted|, 2.0) per °C, 0 when the variable is unset,
the rule is off or the gap is under 0.01. A steady warming leaves a steady gap; a sudden one (an aerosol mask ending)
a large one that fades over decades. Climate Adaptation doubles the rate, so the gap halves in 6.6 years, not 13.5.

The three warming paths are the plan's § Evidence: the observer runs' 1.1 °C at 2015, then +0.03 °C a year to 3.0
(steady), +0.05 °C a year to 3.0 (rapid), or an aerosol mask holding the felt anomaly at 1.5 °C from 2040 that ends
in 2060, the felt anomaly then rising to 3.0 °C at the mask's 8% a month (shock). net_farm is a state's farm output
against 1836: the frost warming has eased, less heat stress, less the farm dislocation (Harshness from
local_climate_calibration.harshness, whose farm terms take no relief, so the era doesn't matter).

    python3 scripts/analysis/climate_dislocation_model.py
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

RATE_BASE = 0.05  # gw_dislocation_rate_base: the share of the gap a country closes each year
RATE_ADAPTATION = 0.05  # climate_adaptation_modifier's country_climate_adaptation_rate_add
GAP_MAX = 2.0  # °C: the scale's cap
MIN_GAP = 0.01  # °C: under it the modifier stays off
# gw_climate_dislocation per °C of scale, percent: building throughput, farms and plantations, construction,
# infrastructure.
EFFECTS = {"throughput": 4, "farms": 15, "construction": 5, "infrastructure": 5}
YEARS = range(1836, 2101)
EVIDENCE_YEARS = (2015, 2030, 2045, 2060, 2063, 2070, 2080, 2090, 2100)


def step(t_adapted, t_felt, rate):
    """One yearly step of the adapted temperature, the rate clamped 0-1."""
    rate = min(1.0, max(0.0, rate))
    return t_adapted + rate * (t_felt - t_adapted)


def scale(t_adapted, t_felt, rule_on=True):
    """The modifier's scale: the absolute gap, capped; 0 unset, with the rule off, or under MIN_GAP."""
    if t_adapted is None or not rule_on:
        return 0
    gap = abs(t_felt - t_adapted)
    if gap < MIN_GAP:
        return 0
    return min(gap, GAP_MAX)


def _history(year):
    """The felt anomaly to 2015: none before 1900, 0.52 °C by 1983, 1.1 °C by 2015."""
    if year < 1900:
        return 0.0
    if year <= 1983:
        return 0.52 * (year - 1900) / 83
    return 0.52 + 0.58 * (year - 1983) / 32


def _path(kind):
    out = {}
    for year in YEARS:
        if year <= 2015:
            out[year] = _history(year)
        elif kind == "steady":
            out[year] = min(3.0, 1.1 + 0.03 * (year - 2015))
        elif kind == "rapid":
            out[year] = min(3.0, 1.1 + 0.05 * (year - 2015))
        else:  # shock: the mask holds 1.5 from 2040 while the unmasked warming climbs; it ends in 2060
            unmasked = min(3.0, 1.1 + 0.03 * (year - 2015))
            felt = min(unmasked, 1.5) if year >= 2040 else unmasked
            if year >= 2060:
                felt = 3.0 - 1.5 * (1 - 0.08) ** (12 * (year - 2060))
            out[year] = felt
    return out


PATHS = {kind: _path(kind) for kind in ("steady", "rapid", "shock")}


def simulate(path, rate):
    """{year: (T_adapted, scale)}: the year's scale reads T_adapted before that year's step, as the modifier does
    through the year before the yearly pulse moves it."""
    t_adapted, out = 0.0, {}
    for year in sorted(path):
        out[year] = (t_adapted, scale(t_adapted, path[year]))
        t_adapted = step(t_adapted, path[year], rate)
    return out


_CAL = None


def _calibration():
    global _CAL
    if _CAL is None:
        spec = importlib.util.spec_from_file_location("local_climate_calibration",
                                                      os.path.join(HERE, "local_climate_calibration.py"))
        cal = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cal)
        _CAL = (cal, cal.load_constants(), cal.relief_schedule(), cal._load_rows())
    return _CAL


def net_farm(state, path, rate):
    """{year: percent}: a state's farm output against 1836's, from the frost warming eased, less heat stress, less
    the farm dislocation at that year's scale."""
    cal, c, schedule, rows = _calibration()
    row = rows[state]
    frost_1836 = cal.harshness(row, 1, c, schedule, 0.0)["farm_cold"]
    out = {}
    for year, (_, gap) in simulate(path, rate).items():
        h = cal.harshness(row, 1, c, schedule, path[year])
        out[year] = ((frost_1836 - h["farm_cold"]) - c["te_climate_stress_farm_per_point"] * h["stress"]
                     - EFFECTS["farms"] * gap)
    return out


def main():
    adapted = RATE_BASE + RATE_ADAPTATION
    print(f"Climate Dislocation's gap (°C) at the base rate ({RATE_BASE}) / with Climate Adaptation ({adapted:g}).")
    for kind, path in PATHS.items():
        base, policy = simulate(path, RATE_BASE), simulate(path, adapted)
        cells = "  ".join(f"{y}: {path[y]:.2f} {base[y][1]:.2f}/{policy[y][1]:.2f}" for y in EVIDENCE_YEARS)
        print(f"  {kind:6}  felt gap/gap  {cells}")
    print(f"\nRapid path, base rate: net farm output against 2015 (percent), the cold regions and Manitoba.")
    for state in ("STATE_YUKON_TERRITORY", "STATE_OB", "STATE_NUNAVUT", "STATE_YAKUTSK", "STATE_UPPER_YENISEYSK",
                  "STATE_MANITOBA"):
        net = net_farm(state, PATHS["rapid"], RATE_BASE)
        worst = max(net[y] - net[2015] for y in range(2016, 2036))
        print(f"  {state:24} highest 2016-35 {worst:+.2f}   2075 {net[2075] - net[2015]:+.2f}   "
              f"2090 {net[2090] - net[2015]:+.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
