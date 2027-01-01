"""How likely it is, a year, that any AI country uses a nuclear weapon.

The aim (owner, 2026-12-31): about 1% a year that anyone does, averaged over
decades, below it in calm years and well above it in years with a crisis or a
war between nuclear powers. A test game is far too short to show that, so this
adds it up from the script:

- the AI's deliberate first strikes, from common/script_values/nuclear_first_use_values.txt
  and the nuclear taboo's use factor;
- launches nobody ordered and governments' orders on a false warning, from
  nuclear_incident_rates.py's model of the shipped incident values.

Both halves are per war, crisis or pair of rivals. How many of those a world
has is not in the script: WORLDS holds three guesses, and they are the larger
part of the uncertainty. The one measured figure behind them is that a great
power is at war about a fifth of the time (the 1836 to 1886 observer game of
2026-12-29: 15% to 32% by decade).

Launches nobody meant depend on the age. With missiles about, a warning leaves
minutes. In the bomber age (no missiles or satellites on either side) few
weapons would survive a strike, which presses a government to answer, but an AI
then delegates to nobody and believes a fifth as many warnings. Forces are taken
as AIs hold them in a game, worn and bold (RiskModel.as_played). Wars are counted
with both sides under Central Authorization; the last lines of the output give
a missile-age war in which one side or both have delegated.

Usage: python3 scripts/analysis/nuclear_first_use_odds.py
"""

import re
from dataclasses import dataclass, replace
from pathlib import Path

from nuclear_incident_rates import Posture, RiskModel
from nuclear_taboo_sim import load_constants

ROOT = Path(__file__).resolve().parents[2]
FIRST_USE = ROOT / "common/script_values/nuclear_first_use_values.txt"
UNIT = 100_000


def load_first_use(path=FIRST_USE):
    text = path.read_text(encoding="utf-8-sig")
    return {k: float(v) for k, v in re.findall(r"(?m)^(nd_ai_fu_\w+) = ([\d.]+)", text)}


@dataclass(frozen=True)
class Case:
    """One war of an armed AI country with an enemy it may strike first."""
    stake: str                 # last_resort | survival | core | losing | defied | ordinary
    taboo: float = 45
    guarantor: bool = False
    friend: bool = False
    npt_ours: bool = False
    npt_theirs: bool = False
    rival_warheads: float = 0
    answerable: bool = False   # it could answer, and we can't disarm it
    insurgency: bool = False
    restraint: bool = False
    ruler: str = "neutral"
    acute: bool = False


class FirstUseModel:
    """nd_ai_fu_month and nd_ai_fu_deadline (test_nuclear_first_use.py holds it to the script)."""

    def __init__(self):
        self.c = load_first_use()
        self.taboo = load_constants()

    def taboo_factor(self, taboo):
        c = self.taboo
        pivot = c["nd_taboo_ai_use_pivot"]
        if taboo < pivot:
            return 1 + (pivot - taboo) / pivot * c["nd_taboo_ai_use_boost"]
        return 1 - (taboo - pivot) / c["nd_taboo_ai_use_span_high"] * c["nd_taboo_ai_use_cut"]

    def unclamped(self, case):
        c = {k.removeprefix("nd_ai_fu_"): v for k, v in self.c.items()}
        chance = c[case.stake] * self.taboo_factor(case.taboo) ** 2
        if case.guarantor:
            chance *= c["guarantor_factor"]
        elif case.friend:
            chance *= c["friend_factor"]
        if case.npt_ours:
            chance *= c["npt_ours_factor"]
        if case.npt_theirs:
            chance *= c["npt_theirs_factor"]
        chance *= max(c["rivals_floor"], c["rivals_half"] / (c["rivals_half"] + case.rival_warheads))
        if case.answerable and case.taboo >= self.taboo["nd_taboo_ai_answerable_line"]:
            chance *= self.taboo["nd_taboo_ai_last_resort_factor"]
        if case.insurgency:
            chance *= c["insurgency_factor"]
        if case.restraint:
            chance *= c["restraint_factor"]
        chance *= {"neutral": 1, "aggressive": c["aggressive_factor"], "cautious": c["cautious_factor"]}[case.ruler]
        return chance

    def month(self, case):
        chance = self.unclamped(case) * (self.c["nd_ai_fu_acute_factor"] if case.acute else 1)
        return round(min(chance, self.c["nd_ai_fu_month_max"])) / UNIT

    def year(self, case):
        return 1 - (1 - self.month(case)) ** 12

    def deadline(self, case):
        chance = self.unclamped(case) * self.c["nd_ai_fu_deadline_factor"]
        return round(min(chance, self.c["nd_ai_fu_deadline_max"])) / UNIT


@dataclass(frozen=True)
class World:
    """Guesses, a year, for the whole world."""
    powers: int                # armed AI countries
    at_war: float              # share of the time each is at war
    warfighting: float         # share holding the Warfighting doctrine
    flexible: float            # share at Flexible First Use or bolder
    losing: float              # share of its wars it is losing
    core: float                # share in which it is also losing over its core land
    survival: float            # share in which the enemy means to end it
    unanswerable: float        # share of enemies with no bomb and no armed protector
    armed_wars: float          # wars between two armed countries, in war-years a year
    acute: float               # Acute crises between armed countries a year
    deadlines: float           # threats over a war that reach their deadline unanswered, a year
    pairs: float               # rival pairs at Heightened readiness with launch powers delegated


WORLDS = {
    "low": World(7, 0.12, 0.03, 0.2, 0.15, 0.01, 0.005, 0.5, 0.005, 0.01, 0.01, 0.5),
    "central": World(9, 0.20, 0.06, 0.3, 0.20, 0.03, 0.01, 0.6, 0.02, 0.03, 0.03, 2),
    "high": World(12, 0.30, 0.12, 0.4, 0.30, 0.05, 0.02, 0.7, 0.05, 0.08, 0.08, 6),
}

# The world a typical strike is weighed in, some decades after the first bomb.
TYPICAL = Case("ordinary", taboo=45, npt_theirs=True, friend=True, rival_warheads=20)


def deliberate(model, w, base):
    wars = w.powers * w.at_war
    plain = replace(base, friend=False)
    def year(stake, **kw):
        # Half of the enemies have an armed friend, half have none.
        return (model.year(replace(base, stake=stake, **kw)) + model.year(replace(plain, stake=stake, **kw))) / 2
    return (wars * w.warfighting * w.unanswerable * year("ordinary")
            + wars * w.losing * w.flexible * w.unanswerable * year("losing")
            + wars * w.core * year("core")
            + wars * w.survival * (year("survival") + year("last_resort", answerable=True)) / 2
            + w.deadlines * model.deadline(replace(base, stake="core")))


def war_year(risk, authorities=(1, 1), bombers=False):
    """Either side launches at a false alarm in a year of war: the mean of the two war bands."""
    sides = [risk.as_played(Posture(readiness=3, authority=a, safeguards=1, war=True)) for a in authorities]
    if bombers:
        sides = [risk.bomber_age(side) for side in sides]
    return (risk.war_year(*sides, 2) + risk.war_year(*sides, 3)) / 2


def unordered(risk, w, bombers=False):
    war = war_year(risk, bombers=bombers)
    central, delegated = (risk.as_played(risk.acute_posture(a, 1)) for a in (1, 2))
    if bombers:
        central = risk.bomber_age(central)
        # Nobody delegates, so a peaceful pair has no launch to fear.
        return w.armed_wars * war + w.acute * risk.acute_crisis(central, central)
    acute = (risk.acute_crisis(central, central) + risk.acute_crisis(delegated, delegated)) / 2
    peace = risk.as_played(Posture(readiness=2, authority=2, safeguards=2))
    return w.armed_wars * war + w.acute * acute + w.pairs * risk.peace_pair_year(peace, peace)


def yearly(name="central", base=TYPICAL, warfighting=None, model=None, risk=None, bombers=False):
    model, risk, w = model or FirstUseModel(), risk or RiskModel(), WORLDS[name]
    if warfighting is not None:
        w = replace(w, warfighting=warfighting)
    return deliberate(model, w, base), unordered(risk, w, bombers)


def main():
    model, risk = FirstUseModel(), RiskModel()
    print("Chance a year that an AI decides on a first strike, one war, no friend, treaty or rival in the way:")
    print("| Taboo | " + " | ".join(("last resort", "survival", "core", "losing", "ordinary")) + " |")
    for taboo in (10, 20, 35, 50, 65, 80):
        row = [model.year(Case(s, taboo=taboo)) for s in ("last_resort", "survival", "core", "losing", "ordinary")]
        print(f"| {taboo} | " + " | ".join(f"{x:.2%}" for x in row) + " |")
    print("\nThe whole world, a year: deliberate + launches nobody meant = any use")
    for name in WORLDS:
        d, u = yearly(name, model=model, risk=risk)
        print(f"{name:8}: {d:.2%} + {u:.2%} = {d + u:.2%}")
    early = Case("ordinary", taboo=20, npt_theirs=False, friend=True, rival_warheads=5)
    d, u = yearly("central", early, 0.15, model, risk, bombers=True)
    print(f"the bomb's first decade (taboo 20, bolder doctrines, no treaty): {d:.2%} + {u:.2%} = {d + u:.2%}")
    w = WORLDS["central"]
    tense = replace(w, armed_wars=0.07, acute=0.1)
    print(f"launches nobody meant in a tense bomber age (a war between nuclear powers every 14 years, "
          f"an Acute crisis every 10): {unordered(risk, tense, bombers=True):.2%}")
    calm = replace(w, armed_wars=0, acute=0, deadlines=0)
    print(f"a calm year: {deliberate(model, calm, TYPICAL) + unordered(risk, calm):.2%}")
    for age, bombers in (("missile", False), ("bomber", True)):
        usual = deliberate(model, w, TYPICAL)
        print(f"{age} age, a year with an Acute crisis: {usual + unordered(risk, replace(w, acute=1), bombers):.2%}; "
              f"of war between two nuclear powers: {usual + unordered(risk, replace(w, armed_wars=1), bombers):.2%}")
    print(f"a missile-age war-year's false alarms: {war_year(risk):.0%} if neither side has delegated, "
          f"{war_year(risk, (2, 1)):.0%} if one has, {war_year(risk, (2, 2)):.0%} if both have")


if __name__ == "__main__":
    main()
