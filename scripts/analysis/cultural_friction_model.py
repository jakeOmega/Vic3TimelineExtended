"""A Python model of Cultural Friction (the design: docs/superpowers/specs/2026-12-07-pa-extremism-draws-design.md
§§ 4-5; the system: docs/systems/mod_systems/cultural_friction.md).

The script follows this model step for step: te_fric_values.txt holds its constants, and te_fric_effects.txt its
arithmetic (the walk's distance, a state's flow, the country's yearly step, the four state modifiers).
test_cultural_friction.py runs the script in an interpreter, in floats and in the engine's fixed point, and holds it
to these functions; it holds the constants here to the script's too.

THE FIGURES (as the script keeps them)
- A state: te_fr_w (W, its weighted newcomers at its last reading: size x distance over its pops of no primary
  culture), te_fr_a (the same x acceptance), te_fr_p (its people then), te_fr_m (the month), te_fr_fl (its flow,
  until its owner's step takes it).
- A country: te_fr_f (f), te_fr_b (B), te_fr_s (S) and te_fr_sp (s), te_fr_acc, te_fr_g (G) and te_fr_gp (the gap),
  te_fr_x (X), te_fr_sm (m), te_fr_xe (X_eff, the figure the organizations read).

USAGE
  python3 scripts/analysis/cultural_friction_model.py table [--primary yankee,dixie] [--religion protestant]
      [--era 1.0] [--cultures british,irish,...]
      The distance of § 4.1 for each newcomer culture, from the vanilla snapshot (vanilla_parsed/), so a patch that
      moves a trait shows up. Default: the United States in 1836 and the design's table. The mod's own hybrid and
      merged cultures aren't in the snapshot.
  python3 scripts/analysis/cultural_friction_model.py log [PATH]
      The TE_FRICTION lines of a game's debug.log (default: the newest under game_logs_path), one table per country,
      to calibrate the sizes from observer runs (package 1).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "vanilla_parsed" / "common"

# ---------------------------------------------------------------------------
# Constants: te_fric_values.txt's, the same names without te_fric_ (test_cultural_friction.py holds them equal)
# ---------------------------------------------------------------------------
HERITAGE_WEIGHT = 0.4
LANGUAGE_WEIGHT = 0.3
RELIGION_WEIGHT = 0.3
GROUP_SHARE = 0.5
TRADITION_STEP = 0.1
ERA_STEP = 0.25
MIN_MONTHS = 11
GUARD_SHARE = 0.25
LN2 = 0.69315
USUAL_HALF_LIFE = 10
GENERATION_HALF_LIFE = 10
STOCK_HALF_LIFE_MAX = 25
STOCK_HALF_LIFE_PER_ACCEPTANCE = 0.1
RATE_WEIGHT, RATE_SCALE = 0.4, 5
SURPRISE_WEIGHT, SURPRISE_SCALE = 0.3, 5
STOCK_WEIGHT, STOCK_SCALE = 0.3, 100
MAX = 3
SOL_SLOPE = 0.1
SOL_FACTOR_MIN, SOL_FACTOR_MAX = 0.5, 1.5
SHOW_MIN = 0.05
MOOD_MIN, MOOD_MAX = 0.01, 0.5
HARD_MIN, HARD_MAX = 0.1, 5
CM_FRICTION_UNIT, CM_MOOD_UNIT, CM_HARD_UNIT = 0.3, 0.5, 0.03
# the organizations' term (te_pa_org_values.txt): 7 a point of X_eff, at most 21
ORG_TERM_PTS, ORG_TERM_MAX = 7, 21
# the nativist event's second path (social_tensions_events.12): X_eff 1 or more
EVENT_MIN = 1
# te_demog_step_months, the census's step (te_demog_values.txt): its births and deaths are per step
DEMOG_STEP_MONTHS = 12

# The technologies that fade the heritage part (§ 4.2)
ERA_TECHS = ("civil_rights_movement", "social_justice_movements")
# Cultural Plurality's line at every tier (the owner, 2026-12-07, on decision 4): country_friction_heritage_weight_add
PLURALITY_ADD = -0.25


# ---------------------------------------------------------------------------
# Distance (§ 4.1, te_fric_walk_init and te_fric_walk_pop)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Culture:
    name: str
    heritage: str
    heritage_group: str | None
    language: str
    language_group: str | None
    traditions: frozenset[str] = field(default_factory=frozenset)
    religion: str | None = None


def heritage_factor(techs=(), plurality: float = 0.0) -> float:
    """te_fric_heritage_factor: 1, a step off for each of ERA_TECHS researched, plus the country's
    country_friction_heritage_weight_add (Cultural Plurality's -0.25), never below 0."""
    return max(0.0, 1 - ERA_STEP * sum(1 for t in ERA_TECHS if t in techs) + plurality)


def distance(newcomer: Culture, primaries, religion: str | None, state_religion: str, religion_heritage: dict,
             era: float = 1.0) -> float:
    """A pop's d (te_fric_walk_pop): 0 for a primary culture; otherwise heritage (a shared trait with any primary
    culture 0, a shared group half, neither the full weight, at the era factor), language the same way at its own
    weight, religion (the state religion 0, one sharing its heritage trait half, neither the full weight), and a
    tradition shared with any primary culture a step closer, never below 0."""
    if any(newcomer.name == p.name for p in primaries):
        return 0.0
    d = 0.0
    full_heritage = HERITAGE_WEIGHT * era
    if not any(newcomer.heritage == p.heritage for p in primaries):
        group = newcomer.heritage_group is not None and any(newcomer.heritage_group == p.heritage_group
                                                            for p in primaries)
        d += full_heritage * GROUP_SHARE if group else full_heritage
    if not any(newcomer.language == p.language for p in primaries):
        group = newcomer.language_group is not None and any(newcomer.language_group == p.language_group
                                                            for p in primaries)
        d += LANGUAGE_WEIGHT * GROUP_SHARE if group else LANGUAGE_WEIGHT
    if religion != state_religion:
        mine, theirs = religion_heritage.get(religion), religion_heritage.get(state_religion)
        d += RELIGION_WEIGHT * GROUP_SHARE if mine is not None and mine == theirs else RELIGION_WEIGHT
    if any(newcomer.traditions & p.traditions for p in primaries):
        d = max(0.0, d - TRADITION_STEP)
    return d


def _body(entry):
    return entry[1] if isinstance(entry, list) and len(entry) == 2 and entry[0] in ("=", "?=") else entry


def _scalar(body, key):
    v = body.get(key)
    return _body(v) if v is not None else None


def load_vanilla(snapshot: Path = SNAPSHOT) -> tuple[dict[str, Culture], dict[str, str]]:
    """The vanilla snapshot's cultures (with their traits' groups) and each religion's heritage trait."""
    cultures_raw = json.loads((snapshot / "cultures.json").read_text(encoding="utf-8"))
    traits_raw = json.loads((snapshot / "discrimination_traits.json").read_text(encoding="utf-8"))
    religions_raw = json.loads((snapshot / "religions.json").read_text(encoding="utf-8"))
    group = {k: _scalar(_body(v), "trait_group") for k, v in traits_raw.items() if isinstance(_body(v), dict)}
    cultures = {}
    for name, entry in cultures_raw.items():
        body = _body(entry)
        if not isinstance(body, dict) or "heritage" not in body:
            continue
        heritage, language = _scalar(body, "heritage"), _scalar(body, "language")
        traditions = _scalar(body, "traditions")
        traditions = frozenset(traditions) if isinstance(traditions, list) else frozenset()
        cultures[name] = Culture(name, heritage, group.get(heritage), language, group.get(language), traditions,
                                 _scalar(body, "religion"))
    religions = {}
    for name, entry in religions_raw.items():
        body = _body(entry)
        if isinstance(body, dict) and body.get("heritage") is not None:
            religions[name] = _scalar(body, "heritage")
    return cultures, religions


# ---------------------------------------------------------------------------
# A state's flow (§ 4.3, te_fric_walk_store and te_fric_state_flow)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Reading:
    w: float   # te_fr_w
    a: float   # te_fr_a
    p: float   # te_fr_p, te_dg_walk_pop at the reading
    m: int     # te_fr_m, the month index


def state_flow(prev: Reading, w_now: float, people_now: float, births: float, deaths: float, months: int,
               step_months: int = DEMOG_STEP_MONTHS) -> tuple[float | None, bool]:
    """(F_s, guarded): the weighted people now less the last reading's grown at the walk's natural rate (births less
    deaths over the people now, per step, for the months between), scaled to a year. None while the reading is
    younger than MIN_MONTHS (it is kept); guarded (and counted as none) beyond GUARD_SHARE of the people (U3)."""
    if months < MIN_MONTHS:
        return None, False
    nat = (births - deaths) * 100000 / max(people_now, 1) * months / step_months
    fs = (w_now - (prev.w + prev.w * nat / 100000)) * 12 / months
    if abs(fs) > people_now * GUARD_SHARE:
        return None, True
    return fs, False


def walk_store(prev: Reading | None, w_now: float, a_now: float, people_now: float, month: int, births: float,
               deaths: float, step_months: int = DEMOG_STEP_MONTHS) -> tuple[Reading, float | None, bool]:
    """(the state's reading after its walk, its flow or None, guarded): a state with no reading takes its first; one
    MIN_MONTHS old or more makes a flow and is replaced; a younger one is kept."""
    if prev is None:
        return Reading(w_now, a_now, people_now, month), None, False
    months = month - prev.m
    fs, guarded = state_flow(prev, w_now, people_now, births, deaths, months, step_months)
    if months >= MIN_MONTHS:
        return Reading(w_now, a_now, people_now, month), fs, guarded
    return prev, None, False


# ---------------------------------------------------------------------------
# The country's yearly step (§§ 4.3-4.6, te_fric_country_step)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Country:
    f: float = 0.0
    b: float | None = None
    s: float = 0.0
    sp: float = 0.0
    acc: float = 0.0
    g: float | None = None
    gp: float = 0.0
    x: float = 0.0
    sm: float = 1.0
    xe: float = 0.0


def usual_rate() -> float:
    return LN2 / USUAL_HALF_LIFE


def generation_rate() -> float:
    return LN2 / GENERATION_HALF_LIFE


def stock_rate(acc: float) -> float:
    """ln 2 / h, h = 25 - 0.1 x the newcomers' acceptance (0 to 100): 25 years at none, 15 at full."""
    return LN2 / (STOCK_HALF_LIFE_MAX - STOCK_HALF_LIFE_PER_ACCEPTANCE * acc)


def x_value(f: float, b: float | None, sp: float) -> float:
    """X = 0.4 x f / 5 + 0.3 x max(0, f - B) / 5 + 0.3 x s / 100, at most 3 (no surprise before B starts)."""
    x = f * RATE_WEIGHT / RATE_SCALE
    if b is not None:
        x += max(0.0, f - b) * SURPRISE_WEIGHT / SURPRISE_SCALE
    x += sp * STOCK_WEIGHT / STOCK_SCALE
    return min(x, MAX)


def sol_factor(gap: float) -> float:
    """m = 1 - 0.1 x (P - G), held to 0.5 to 1.5."""
    return min(SOL_FACTOR_MAX, max(SOL_FACTOR_MIN, 1 - SOL_SLOPE * gap))


def country_step(prev: Country | None, flow: float, n_flows: int, n_readings: int, sum_w: float, sum_a: float,
                 people: float, sol: float) -> Country:
    """The country's figures after a year: flow is F (its incorporated states' flows, signed), n_flows the states that
    gave one, n_readings the states with a reading, sum_w and sum_a their W and A, people its incorporated people, sol
    its primary cultures' standard of living. B starts at the first full year of flows (every state with a reading
    gave one) and moves only in a year with a flow; S starts at 0, G at the first P."""
    prev = prev or Country()
    f = max(flow, 0.0) * 1000 / people
    b = prev.b
    if b is not None:
        if n_flows > 0:
            b = b + (f - b) * usual_rate()
    elif n_flows > 0 and n_flows >= n_readings:
        b = f
    acc = min(100.0, max(0.0, sum_a / sum_w)) if sum_w > 0 else 0.0
    s = max(0.0, min(sum_w, (1 - stock_rate(acc)) * prev.s + flow))
    sp = s * 1000 / people
    x = x_value(f, b, sp)
    g = sol if prev.g is None else prev.g + (sol - prev.g) * generation_rate()
    gp = sol - g
    sm = sol_factor(gp)
    return Country(f=f, b=b, s=s, sp=sp, acc=acc, g=g, gp=gp, x=x, sm=sm, xe=min(MAX, x * sm))


# ---------------------------------------------------------------------------
# What it moves (§ 5, te_fric_state_refresh, the organizations' term, the event)
# ---------------------------------------------------------------------------

def support(xe: float | None, radical: float, loyal: float, gap: float | None) -> tuple[dict[str, float], float]:
    """({modifier: multiplier}, the cultural-majority support they give) for an incorporated state, from its owner's
    X_eff and gap (None before the owner's first step) and the owner's radical and loyalist shares (0 to 1)."""
    mods, cm = {}, 0.0
    if xe is not None and xe >= SHOW_MIN:
        mods["te_fric_friction"] = xe
        cm += xe * CM_FRICTION_UNIT
    mood = radical - loyal
    if mood >= MOOD_MIN:
        mods["te_fric_radical_mood"] = min(mood, MOOD_MAX)
        cm += mods["te_fric_radical_mood"] * CM_MOOD_UNIT
    elif min(-mood, MOOD_MAX) >= MOOD_MIN:
        mods["te_fric_loyal_mood"] = min(-mood, MOOD_MAX)
        cm -= mods["te_fric_loyal_mood"] * CM_MOOD_UNIT
    if gap is not None and min(-gap, HARD_MAX) >= HARD_MIN:
        mods["te_fric_hard_times"] = min(-gap, HARD_MAX)
        cm += mods["te_fric_hard_times"] * CM_HARD_UNIT
    return mods, cm


def org_term(xe: float | None, friction_kind: bool) -> float:
    """te_pa_ml_friction_value: 7 x X_eff on a cultural majority or fascist organization, at most 21."""
    if not friction_kind or xe is None:
        return 0.0
    return max(0.0, min(ORG_TERM_MAX, ORG_TERM_PTS * xe))


# ---------------------------------------------------------------------------
# A run of years, for the CLI and the tests: one state, every year a reading and a flow
# ---------------------------------------------------------------------------

def run_years(years: list[dict], start: Country | None = None) -> list[Country]:
    """Each year a dict of the country's sums (flow, n_flows, n_readings, sum_w, sum_a, people, sol); the figures after
    each step."""
    out, c = [], start
    for y in years:
        c = country_step(c, **y)
        out.append(c)
    return out


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

DESIGN_TABLE = (("british", 0.20), ("scottish", 0.20), ("north_german", 0.35), ("south_german", 0.50),
                ("irish", 0.65), ("north_italian", 0.65), ("polish", 0.65), ("french", 0.65), ("mexican", 0.65),
                ("han", 1.00), ("japanese", 1.00), ("yoruba", 1.00))


def distance_rows(primary_names, state_religion, era, names, snapshot: Path = SNAPSHOT):
    """[(culture, heritage, language, religion, d)] for the named newcomers, each of its own culture's religion."""
    cultures, religions = load_vanilla(snapshot)
    primaries = [cultures[n] for n in primary_names]
    rows = []
    for name in names:
        c = cultures[name]
        rows.append((name, c.heritage, c.language, c.religion,
                     distance(c, primaries, c.religion, state_religion, religions, era)))
    return rows


TE_FRICTION = re.compile(r"TE_FRICTION tag=(\w+) f=(\S+) B=(\S+) s=(\S+) acc=(\S+) X=(\S+) gap=(\S+) m=(\S+) "
                         r"Xe=(\S+) date=(\S+)")


def read_log(text: str) -> dict[str, list[dict]]:
    """{tag: [{date, f, B, s, acc, X, gap, m, Xe}]} from a debug.log's TE_FRICTION lines."""
    out: dict[str, list[dict]] = {}
    for m in TE_FRICTION.finditer(text):
        tag, *nums, date = m.groups()
        row = dict(zip(("f", "B", "s", "acc", "X", "gap", "m", "Xe"), (float(n) for n in nums)))
        row["date"] = date
        out.setdefault(tag, []).append(row)
    return out


def _newest_debug_log() -> Path | None:
    try:
        sys.path.insert(0, str(ROOT))
        from path_constants import game_logs_path  # noqa: PLC0415
    except Exception:  # noqa: BLE001 - no paths on this machine
        return None
    path = Path(game_logs_path) / "debug.log"
    return path if path.exists() else None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("table", help="the distance table of § 4.1 from the vanilla snapshot")
    t.add_argument("--primary", default="yankee,dixie")
    t.add_argument("--religion", default="protestant")
    t.add_argument("--era", type=float, default=1.0)
    t.add_argument("--cultures", default=",".join(n for n, _ in DESIGN_TABLE))
    lg = sub.add_parser("log", help="the TE_FRICTION lines of a debug.log")
    lg.add_argument("path", nargs="?")
    args = ap.parse_args(argv)
    if args.cmd == "table":
        rows = distance_rows(args.primary.split(","), args.religion, args.era, args.cultures.split(","))
        print(f"Primary cultures {args.primary}, state religion {args.religion}, era factor {args.era}")
        print(f"{'culture':<16}{'heritage':<34}{'language':<26}{'religion':<14}{'d':>6}")
        for name, heritage, language, religion, d in rows:
            print(f"{name:<16}{heritage:<34}{language:<26}{religion or '':<14}{d:>6.2f}")
        return 0
    path = Path(args.path) if args.path else _newest_debug_log()
    if path is None or not path.exists():
        print("no debug.log: give its path", file=sys.stderr)
        return 1
    for tag, rows in sorted(read_log(path.read_text(encoding="utf-8", errors="replace")).items()):
        print(f"\n{tag}")
        print(f"{'date':<12}{'f':>7}{'B':>7}{'s':>8}{'acc':>7}{'X':>7}{'gap':>7}{'m':>7}{'Xe':>7}")
        for r in rows:
            print(f"{r['date']:<12}{r['f']:>7.2f}{r['B']:>7.2f}{r['s']:>8.1f}{r['acc']:>7.1f}{r['X']:>7.3f}"
                  f"{r['gap']:>7.2f}{r['m']:>7.3f}{r['Xe']:>7.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

