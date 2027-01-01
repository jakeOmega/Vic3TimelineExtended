#!/usr/bin/env python3
"""The pace of decolonization: a model of the stability bar and the lockout cycle (proposal "Decolonization 1").

The play-test saves (docs/testing/system-proposals-evidence-2026-12-18.md, A4) met the design's total, a large empire
dissolving over decades, but not its shape: Britain freed fifteen countries on one day through the AI's Planned Full
Decolonization, each collapse freed 0 to 2 territories, and an entry with no colonies still fell and collapsed. The
2026-12-19 changes, and this model of them:

- Planned Full Decolonization releases one territory every decol_planned_stage_days, the least loyal first, and the AI
  weighs it below a single release when it is a great power (here: off unless --planned-at is given).
- A collapse frees up to decol_wave_size territories, those under the most pressure first, 60 days apart. A
  territory that declared, or was won back, in the last ten years is still passed over (decol_declared, Order
  Restored's promise). Its declarations offered no Fight until 2026-12-28; they do now.
- Since 2026-12-28 it then goes on, a territory every decol_wave_more_days, for as long as the bar would still
  fall. The programmes have stopped with the entry, so their part (--programmes) no longer counts.
- During the ten-year lockout a severely unaccepted territory may declare, at most once in
  decol_lockout_declaration_days.
- An entry with no territory left doesn't fall (the bar's floor is 0 then).

The bar falls at the monthly cap while the empire holds territories (a pressed empire: the saves' Britain collapsed
every 12.9 years like clockwork). Below 40, the pool may roll a declaration (decolonization_events.70) at most once in
two years. A declaration is answered as the AI's weights at .70 give: concede, negotiate or home rule free the
territory; Fight is a war that the rebels win half the time. The limit of three wars at once is left out. The figures are read from the script
(common/script_values/decol_pacing_values.txt and the others named below) where the script holds them.

With --share the bar isn't pressed all the way down but moves by its own terms (owner, 2026-12-28): the prestige term
at that share of the first country's prestige, the acceptance term averaged over the territories held (since
2027-01-01, each of the same size: a severely unaccepted one at --people, how far below 40 its people are as a share
of 40; any other at --accepted, how far from 60 to 80 they are), overextension against --metropole states that are no
colonies, and --other for the rest (programmes, laws, interest groups, condemnation), clamped to the monthly cap. Sixty
months at 100 end the entry. This is the model the prestige term was set with: an empire at 1 mostly stays, one at
0.05 mostly goes. It leaves out the AI's Planned Full Decolonization unless --planned-at is given.

Usage:  python3 scripts/analysis/decol_pacing_sim.py [--territories 15] [--pressured 9] [--runs 2000] [--before]
        python3 scripts/analysis/decol_pacing_sim.py --territories 28 --pressured 17 --share 1 --other 0.65 --programmes 0.5
"""

from __future__ import annotations

import argparse
import random
import re
import statistics
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _script_value(rel: str, name: str) -> float:
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    m = re.search(r"^" + re.escape(name) + r"\s*=\s*(-?[\d.]+)\s*$", text, re.M)
    if not m:
        raise KeyError(f"{name} in {rel}")
    return float(m[1])


@dataclass
class Params:
    cap: float = 1.5  # colonial_stability_drift_cap
    bar_start: float = 50.0  # the entry's start value
    lockout_days: int = 3650  # colonial_empire_collapsed_recently
    wave_size: int = 3  # decol_wave_size
    wave_spacing_days: int = 60  # .77's step
    wave_more_days: int = 90  # decol_wave_more_days
    pool_spacing_days: int = 730  # decol_iw_next_declaration outside a wave
    lockout_spacing_days: int = 1460  # decol_lockout_declaration_days
    planned_stage_days: int = 90  # decol_planned_stage_days
    # The pool's monthly chance of a declaration below 40 (weight 20, 40 below 20, over the pool's ~1,185 total).
    pool_chance: float = 20 / 1185
    pool_chance_crumbling: float = 40 / 1205
    # The AI's chance to fight a declaration (.70's weights for a great power with strong Armed Forces
    # and no voting law: fight 1+4+3+2 = 10 against concede 4+3 (condemned once), negotiate 3, home rule 2+2;
    # about 0.4), and the rebels' chance to win such a war.
    fight_chance: float = 0.4
    rebels_win: float = 0.5
    # The old rules, for comparison (--before): the lockout held no declarations,
    # Planned Full Decolonization freed everything on one day.
    before: bool = False
    # The bar's own terms, with `share` given (None: pressed, the bar falls at the cap).
    share: float | None = None  # colonial_prestige_share
    other: float = 0.0  # every term but prestige, acceptance and overextension
    programmes: float = 0.0  # the part of `other` the programmes give, gone once the entry has ended
    people: float = 0.45  # how unaccepted a severely unaccepted territory's people are: 1 at 0, nothing at 40
    accepted: float = 0.0  # how accepted every other territory's people are: nothing at 60, 1 at 80
    metropole: int | None = None  # metropole_state_count; None leaves overextension out
    prestige_gain: float = 2.0  # colonial_prestige_gain
    prestige_loss: float = -2.0  # colonial_prestige_loss
    low_acceptance: float = -2.0  # colonial_low_acceptance_full
    high_acceptance: float = 1.0  # colonial_high_acceptance_full
    overreach: float = -0.4  # colonial_overreach_per_ratio
    overreach_free: float = 1.5  # colonial_overreach_free_ratio
    secured_months: int = 60  # months at 100 that end the entry

    def uncapped(self, held: int, held_pressured: int) -> float:
        if self.share is None:
            return -self.cap
        total = self.prestige_loss + (self.prestige_gain - self.prestige_loss) * self.share + self.other
        if held:
            total += self.low_acceptance * self.people * held_pressured / held
            total += self.high_acceptance * self.accepted * (held - held_pressured) / held
        if self.metropole is not None:
            total += self.overreach * max(0.0, held / max(self.metropole, 1) - self.overreach_free)
        return total

    def drift(self, held: int, held_pressured: int) -> float:
        """The bar's change in a month while the empire holds a territory."""
        return max(-self.cap, min(self.cap, self.uncapped(held, held_pressured)))

    def wave_goes_on(self, held: int, held_pressured: int) -> bool:
        """decol_wave_drift_now < 0: the bar would fall without the programmes."""
        return self.uncapped(held, held_pressured) - self.programmes < 0

    @classmethod
    def from_script(cls, **kw) -> "Params":
        p = cls(**kw)
        bar = "common/script_values/colonial_empire_values.txt"
        p.cap = _script_value(bar, "colonial_stability_drift_cap")
        p.prestige_gain = _script_value(bar, "colonial_prestige_gain")
        p.prestige_loss = _script_value(bar, "colonial_prestige_loss")
        p.low_acceptance = _script_value(bar, "colonial_low_acceptance_full")
        p.high_acceptance = _script_value(bar, "colonial_high_acceptance_full")
        p.overreach = _script_value(bar, "colonial_overreach_per_ratio")
        p.overreach_free = _script_value(bar, "colonial_overreach_free_ratio")
        pace = "common/script_values/decol_pacing_values.txt"
        p.wave_size = int(_script_value(pace, "decol_wave_size"))
        p.wave_more_days = int(_script_value(pace, "decol_wave_more_days"))
        p.lockout_spacing_days = int(_script_value(pace, "decol_lockout_declaration_days"))
        p.planned_stage_days = int(_script_value(pace, "decol_planned_stage_days"))
        return p


@dataclass
class Result:
    years_to_free_all: float | None  # None: some territory still held at the horizon
    freed_by_year: list[float]
    max_freed_one_day: int
    collapses: int


def run(p: Params, territories: int, pressured: int, rng: random.Random, horizon_years: int = 120,
        planned_at_year: float | None = None) -> Result:
    """One empire, day by day in steps of a month (30 days). Territories are ordered worst first: the first
    `pressured` are severely unaccepted (may declare), the rest only leave by a collapse or a release."""
    held = list(range(territories))  # territory ids, worst first
    pressured_ids = set(range(pressured))
    declared_recently: dict[int, int] = {}  # id -> day it declared (the old wave's ten-year skip)
    freed_days: list[int] = []
    day = 0
    bar = p.bar_start
    entry = True
    lockout_until = -1
    next_declaration = 0
    wave_days: list[int] = []  # days the wave's first declarations fall due
    more_next: int | None = None  # the day the wave's next step past those falls due
    planned_next: int | None = None
    collapses = 0
    months_at_100 = 0

    def free(tid: int) -> None:
        held.remove(tid)
        freed_days.append(day)

    def answer_declaration(tid: int) -> None:
        if rng.random() < p.fight_chance:
            declared_recently[tid] = day
            if rng.random() < p.rebels_win:
                free(tid)
        else:
            free(tid)

    while held and day < horizon_years * 365:
        # Planned Full Decolonization, chosen once at a given year.
        if planned_at_year is not None and planned_next is None and day >= planned_at_year * 365:
            if p.before:
                for tid in list(held):
                    free(tid)
                break
            planned_next = day
        if planned_next is not None and day >= planned_next and held:
            free(held[0])  # the least loyal first
            planned_next = day + p.planned_stage_days
        # The collapse's wave.
        while wave_days and day >= wave_days[0]:
            wave_days.pop(0)
            candidates = [t for t in held if day - declared_recently.get(t, -10**9) >= 3650]
            if candidates:
                answer_declaration(candidates[0])
            if not wave_days and not p.before:
                more_next = day + p.wave_more_days
        if more_next is not None and day >= more_next:
            candidates = [t for t in held if day - declared_recently.get(t, -10**9) >= 3650]
            if candidates and not entry and p.wave_goes_on(len(held), sum(t in pressured_ids for t in held)):
                answer_declaration(candidates[0])
                more_next = day + p.wave_more_days
            else:
                more_next = None
                next_declaration = day + p.pool_spacing_days
        if entry:
            if held:
                bar = min(100.0, bar + p.drift(len(held), sum(t in pressured_ids for t in held)))
            months_at_100 = months_at_100 + 1 if bar >= 100 else 0
            if months_at_100 >= p.secured_months:
                break  # the empire is secured
            if bar <= 0:
                collapses += 1
                entry = False
                lockout_until = day + p.lockout_days
                wave_days = [day + i * p.wave_spacing_days for i in range(p.wave_size)]
            elif bar < 40 and day >= next_declaration:
                chance = p.pool_chance_crumbling if bar < 20 else p.pool_chance
                can = [t for t in held if t in pressured_ids
                       and day - declared_recently.get(t, -10**9) >= 3650]
                if can and rng.random() < chance:
                    next_declaration = day + p.pool_spacing_days
                    answer_declaration(can[0])
        else:
            if day >= lockout_until:
                entry = True
                bar = p.bar_start
            elif not p.before and not wave_days and more_next is None and day >= next_declaration:
                can = [t for t in held if t in pressured_ids
                       and day - declared_recently.get(t, -10**9) >= 3650]
                if can:
                    next_declaration = day + p.lockout_spacing_days
                    answer_declaration(can[0])
        day += 30

    per_day: dict[int, int] = {}
    for d in freed_days:
        per_day[d] = per_day.get(d, 0) + 1
    return Result(
        years_to_free_all=(max(freed_days) / 365) if not held and freed_days else None,
        freed_by_year=[d / 365 for d in freed_days],
        max_freed_one_day=max(per_day.values(), default=0),
        collapses=collapses,
    )


def summarize(p: Params, territories: int, pressured: int, runs: int, seed: int = 1,
              planned_at_year: float | None = None) -> dict:
    rng = random.Random(seed)
    results = [run(p, territories, pressured, rng, planned_at_year=planned_at_year) for _ in range(runs)]
    done = [r.years_to_free_all for r in results if r.years_to_free_all is not None]
    return {
        "runs": runs,
        "all_freed": len(done),
        "median_years": statistics.median(done) if done else None,
        "p10_years": statistics.quantiles(done, n=10)[0] if len(done) >= 10 else None,
        "p90_years": statistics.quantiles(done, n=10)[-1] if len(done) >= 10 else None,
        "max_freed_one_day": max(r.max_freed_one_day for r in results),
        "median_collapses": statistics.median(r.collapses for r in results),
        "kept": {y: statistics.mean(territories - sum(d <= y for d in r.freed_by_year) for r in results)
                 for y in (10, 20, 30, 40)},
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--territories", type=int, default=15)
    ap.add_argument("--pressured", type=int, default=9, help="how many are severely unaccepted (may declare)")
    ap.add_argument("--runs", type=int, default=2000)
    ap.add_argument("--planned-at", type=float, default=None, help="the AI takes Planned Full Decolonization in year N")
    ap.add_argument("--before", action="store_true", help="the rules before 2026-12-19")
    ap.add_argument("--share", type=float, default=None, help="prestige over the first country's: the bar moves by "
                                                              "its own terms")
    ap.add_argument("--other", type=float, default=0.0, help="with --share: every other term's sum a month")
    ap.add_argument("--programmes", type=float, default=0.0, help="with --share: how much of --other the programmes "
                                                                   "give, gone once a collapse ends the entry")
    ap.add_argument("--people", type=float, default=0.45, help="with --share: how unaccepted the people of each severely "
                                                               "unaccepted territory are, at most 1")
    ap.add_argument("--accepted", type=float, default=0.0, help="with --share: how accepted every other territory's "
                                                                "people are, from 0 at 60 to 1 at 80")
    ap.add_argument("--metropole", type=int, default=None, help="with --share: the states that are no colonies, for "
                                                                "overextension (left out without it)")
    a = ap.parse_args()
    p = Params.from_script(before=a.before, share=a.share, other=a.other, people=a.people,
                           programmes=a.programmes, accepted=a.accepted, metropole=a.metropole)
    s = summarize(p, a.territories, a.pressured, a.runs, planned_at_year=a.planned_at)
    print(f"{'before' if a.before else 'after'}: {a.territories} territories, {a.pressured} severely unaccepted, "
          f"{s['runs']} runs")
    print(f"  all freed in {s['all_freed']} runs; years: median {s['median_years']}, "
          f"10th {s['p10_years']}, 90th {s['p90_years']}")
    print("  kept on average after " + ", ".join(f"{y} years: {n:.0f}" for y, n in s["kept"].items()))
    print(f"  most freed on one day: {s['max_freed_one_day']}; median collapses: {s['median_collapses']}")


if __name__ == "__main__":
    main()
