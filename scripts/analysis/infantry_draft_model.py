#!/usr/bin/env python3
"""What an AI battalion costs and how hard it fights, by era: drafted from every arm, or as infantry only.

    python3 scripts/analysis/infantry_draft_model.py      # the table in docs/systems/mod_systems/war.md, "Infantry Draft"

Each unit group fields its newest unit of the era, and a drafted battalion the newest type marked
conscript_peasant_levies. Cost is a battalion's peacetime equipment at base prices a week; strength is
(offense + defense) / 2 x men / 1000, with the combined arms traits a general gets for every group that holds 5% of the
army. Morale, kill rate and market prices are left out. The AI's weights are those of an army law with no multiplier of
its own (Mass Conscription). No game install is needed.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GROUPS = ("infantry", "artillery", "cavalry", "tanks", "aircraft", "marines")
ERAS = range(7, 14)
# The AI's unit group weights from Mobile Armor on (common/ai_strategies/edited_default_strategy.txt), and the leaner ones
# weighed on 2027-01-01 and not built.
WEIGHTS = (100, 25, 30, 20, 10, 10)
LEAN = (100, 40, 3, 5, 2, 2)


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def _numbers(body: str, block: str) -> dict[str, float]:
    found = re.search(block + r" = \{(.*?)\n\t\}", body, re.S)
    return {k: float(v) for k, v in re.findall(r"^\s*(\w+) = (-?[\d.]+)", found[1], re.M)} if found else {}


def _vanilla(name: str) -> dict:
    return json.loads((ROOT / f"vanilla_parsed/common/{name}.json").read_text(encoding="utf-8"))


def _mod_fields(folder: str, pattern: str) -> dict[str, str]:
    out = {}
    for path in sorted((ROOT / "common" / folder).glob("*.txt")):
        for name, body in re.findall(r"^(?:\w+:)?(\w+) = \{(.*?)^\}", _text(path), re.S | re.M):
            if found := re.search(pattern, body, re.M):
                out[name] = found[1]
    return out


def load_units() -> list[dict]:
    """Every land unit: name, group, era, cost, supply, offense, defense (these two weighted by men), drafted."""
    price = {k: float(v[1]["cost"][1]) for k, v in _vanilla("goods").items() if "cost" in v[1]}
    price.update({k: float(v) for k, v in _mod_fields("goods", r"^\s*cost = ([\d.]+)").items()})
    era = {k: int(v[1]["era"][1][4:]) for k, v in _vanilla("technologies").items() if "era" in v[1]}
    era.update({k: int(v) for k, v in _mod_fields("technology/technologies", r"\bera = era_(\d+)").items()})
    text = _text(ROOT / "common/combat_unit_types/extra_combat_units.txt")
    changes = dict(re.findall(r"^INJECT:(\w+) = \{(.*?)^\}", text, re.S | re.M))
    raw = []
    for name, entry in _vanilla("combat_unit_types").items():
        body = entry[1]
        upkeep = {k: float(v[1]) for k, v in body["upkeep_modifier"][1].items()} if body["upkeep_modifier"][1] else {}
        for k, v in _numbers(changes.get(name, ""), "upkeep_modifier").items():
            upkeep[k] = upkeep.get(k, 0) + v
        battle = {k: float(v[1]) for k, v in body["battle_modifier"][1].items()}
        techs = body.get("unlocking_technologies", ["=", []])[1]
        raw.append((name, body["group"][1], float(body["max_manpower"][1]), techs, upkeep, battle,
                    "conscript_peasant_levies" in body or "conscript_peasant_levies = yes" in changes.get(name, "")))
    for name, body in re.findall(r"^(combat_unit_type_\w+) = \{(.*?)^\}", text, re.S | re.M):
        techs = re.search(r"unlocking_technologies = \{([^}]*)\}", body)
        raw.append((name, re.search(r"group = (\w+)", body)[1], float(re.search(r"max_manpower = (\d+)", body)[1]),
                    techs[1].split() if techs else [], _numbers(body, "upkeep_modifier"),
                    _numbers(body, "battle_modifier"), "conscript_peasant_levies = yes" in body))
    units = []
    for name, group, men, techs, upkeep, battle, drafted in raw:
        goods = {k[len("goods_input_"):-len("_add")]: v for k, v in upkeep.items() if k.startswith("goods_input_")}
        units.append({
            "name": name.removeprefix("combat_unit_type_"), "group": group.removeprefix("combat_unit_group_"),
            "era": max((era[t] for t in techs), default=0), "cost": sum(price[g] * n for g, n in goods.items()),
            "supply": sum(goods.values()), "offense": battle["unit_offense_add"] * men / 1000,
            "defense": battle["unit_defense_add"] * men / 1000, "drafted": drafted})
    return units


def average(units: list[dict], era: int, weights: tuple[float, ...]) -> dict[str, float]:
    """Cost, supply and strength of the average battalion of an army at these weights."""
    army = []
    for group, weight in zip(GROUPS, weights):
        known = [u for u in units if u["group"] == group and u["era"] <= era]
        if known and weight:
            # The newest; the later in the file where two share an era, as the engine picks its default.
            army.append((max(enumerate(known), key=lambda x: (x[1]["era"], x[0]))[1], weight))
    total = sum(w for _, w in army)
    mean = {k: sum(u[k] * w for u, w in army) / total for k in ("cost", "supply", "offense", "defense")}
    share = {u["group"]: w / total for u, w in army}
    share["infantry"] += share.pop("marines", 0)
    held = {g for g, s in share.items() if s >= 0.05}
    full = 0.05 if len(held) == 5 else 0
    offense = 1 + 0.05 * len(held & {"artillery", "tanks", "aircraft"}) + full
    defense = 1 + 0.05 * ("infantry" in held) + 0.03 * ("tanks" in held) + full
    mean["strength"] = (mean["offense"] * offense + mean["defense"] * defense) / 2
    return mean


def draft(units: list[dict], era: int) -> dict:
    """The infantry a country of this era drafts under the rule: the newest marked type."""
    known = [u for u in units if u["group"] == "infantry" and u["drafted"] and u["era"] <= era]
    unit = max(enumerate(known), key=lambda x: (x[1]["era"], x[0]))[1]
    return {**unit, "strength": (unit["offense"] + unit["defense"]) / 2 * 1.05}


def table() -> str:
    """Drafted battalions before and after the rule, then an army of one drafted battalion for each regular one."""
    units = load_units()
    rows = ["| Era | Drafted battalion, every arm: cost, strength | As infantry: cost, strength "
            "| Army, one drafted to one regular, before | With the rule | With the rule and leaner AI weights |",
            "|---|---|---|---|---|---|"]
    for era in ERAS:
        mixed, foot, lean = average(units, era, WEIGHTS), draft(units, era), average(units, era, LEAN)
        before = {k: 2 * mixed[k] for k in ("cost", "strength")}

        def army(regular, before=before, foot=foot):
            both = {k: regular[k] + foot[k] for k in before}
            return ", ".join(f"{both[k]:,.0f} ({both[k] / before[k] - 1:+.0%})" for k in before)
        rows.append(f"| {era} | {mixed['cost']:,.0f}, {mixed['strength']:,.0f} | {foot['cost']:,.0f}, {foot['strength']:,.0f} "
                    f"| {before['cost']:,.0f}, {before['strength']:,.0f} | {army(mixed)} | {army(lean)} |")
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    print(table(), end="")
