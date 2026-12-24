"""What the ages in data/ages/ do to each country, by the main mod's own census model (build_ages.py report).

The model's inputs are the tables' literacy, income and farm share and each country's laws and technologies. Institutions
are left out, since every country opens without levels in them, and so are the states' own terms (pollution, turmoil)."""
from __future__ import annotations

import copy
import re
from collections import defaultdict

import build_ages
import build_economy
import build_nations
import demographics_model as M
import demographics_modifiers as DM
import demographics_params as P

BASE_RATIO = 0.30       # WORKING_ADULT_RATIO_BASE in common/defines/zz_te_late_start_defines.txt

LOW_SHARE = 0.85            # the lower strata's part of the people


def given(countries: tuple[str, ...]) -> dict:
    women, men = build_ages.shape(countries)
    return {"f": women[build_ages.BORN_SINCE:], "m": men[build_ages.BORN_SINCE:], "years": 0}


def limiting_families() -> set[str]:
    """The countries that start with Family Limitation."""
    text = (build_ages.ROOT / "common" / "history" / "extra_history.txt").read_text(encoding="utf-8-sig")
    return set(re.findall(r"c:([A-Z]{3}) \?= \{ add_modifier = \{ name = te_demog_family_limitation \} \}", text))


def figures(ring: M.Ring, inp: M.Inputs) -> dict[str, float]:
    qf, qm, _ = M.group_rates(inp)
    work = M.work_figures(ring, inp, M.old_age(qf, qm))
    after = copy.deepcopy(ring)
    year = M.step(after, inp, build_ages.YEAR + 1)
    people = ring.people()
    shape = M.structure(ring)
    return {"workers": M.wf_target(work), "young": shape["young"], "old": shape["old"], "men": shape["men_per_100_women"],
            "births": 1000 * year["births"] / people, "deaths": 1000 * year["deaths"] / people,
            "conscription": M.conscription_term(ring.fam, people)}


def rows() -> list[dict]:
    """One a country, the most populous first."""
    carriers, lines = DM.load_carriers(), DM.workforce_line_carriers()
    nations = {r["tag"]: r for g in build_nations.GROUPS for r in build_nations.read_rows("nations", g)}
    limiting = limiting_families()
    sums: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for t in build_economy.territories():
        techs = frozenset(build_nations.nation_techs(nations[t.owner]))
        laws = frozenset(build_nations.nation_laws(nations[t.owner]).values())
        inp = M.Inputs(sol=t.wealth, literacy=t.literacy, urban_share=1 - t.farm, agrarian_share=t.farm, techs=techs,
                       laws=laws, low_share=LOW_SHARE, means_add=0.6 if t.owner in limiting else 0.0)
        inp.mods = {**DM.totals(carriers, techs, laws, {}),
                    **DM.totals(lines, techs, laws, {}, types=tuple(P.WORKFORCE_LINE_TYPES.values()))}
        opening = BASE_RATIO + sum(inp.mods.get(k, 0.0) for k in P.WORKFORCE_LINE_TYPES.values())
        stable = figures(M.seed(inp, build_ages.YEAR, t.population), inp)
        people: dict[tuple[str, ...], float] = defaultdict(float)
        for state, n in t.people.items():
            people[build_ages.countries_of(t.owner, state)] += n
        for countries, n in people.items():
            real = figures(M.seed(inp, build_ages.YEAR, n, given(countries)), inp)
            total = sums[t.owner]
            total["people"] += n
            total["opening"] += n * opening
            for name, got in (("stable", stable), ("real", real)):
                total[name] += n * got["workers"]
                total[f"{name}_growth"] += n * (got["births"] - got["deaths"])
                for key in ("men", "young", "old", "births", "deaths"):
                    total[f"{name}_{key}"] += n * got[key]
            total["conscription"] += n * real["conscription"]
    found = [{"tag": tag, "people": s["people"], **{k: v / s["people"] for k, v in s.items() if k != "people"}}
             for tag, s in sums.items()]
    return sorted(found, key=lambda r: -r["people"])
