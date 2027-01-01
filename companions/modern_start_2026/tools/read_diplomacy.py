#!/usr/bin/env python3
"""List the wars, civil wars, hostile pacts and AI plans in a plain-text save: who would conquer or oppose whom, and why.

    python3 companions/modern_start_2026/tools/read_diplomacy.py save.v3 [another.v3 ...]

Give saves of one game in order to compare them by eye. How the lines were read: docs/first_year_diplomacy.md
"""
import re
import sys
from pathlib import Path

SECTIONS = ("country_manager", "pacts", "relations", "diplomatic_plays", "war_manager", "civil_war", "treaty_article_manager", "ai")
HOSTILE_PLANS = ("conquer", "dominate", "antagonize")
HOSTILE_PACTS = ("embargo", "rivalry")
DEFENSE = ("alliance", "defensive_pact")
POOR = -20
NO_TREATY = "4294967295"


def sections(path):
    """The top-level blocks named in SECTIONS, as text."""
    found, name, last = {}, None, True
    with open(path, encoding="utf-8", errors="replace") as save:
        for line in save:
            opens = re.match(r"([a-z_]+)=\{", line)
            # Blocks inside a section start at the margin too, but only a section follows a closing brace at the margin
            if opens and last:
                name = opens.group(1) if opens.group(1) in SECTIONS else None
                if name:
                    found[name] = []
            last = line == "}\n"
            if name:
                found[name].append(line)
    return {key: "".join(lines) for key, lines in found.items()}


def entries(text):
    """(id, block) of each numbered entry of a section."""
    return re.findall(r"^(\d+)=\{\n(.*?)^\}", text, re.M | re.S)


def field(block, name, depth=1):
    match = re.search(rf"^{chr(9) * depth}{name}=(.*)$", block, re.M)
    return match.group(1).strip('"') if match else None


def tags(text):
    starts = r"^(\d+)=\{\n(?:\t(?!definition)[a-z_]+=[^\n{]*\n)*\tdefinition=\"([A-Z0-9]{3})\""
    return dict(re.findall(starts, text, re.M))


def plans(text, names):
    """{(planner, target): (plan, attitude, reasons)} for the hostile plans."""
    found = {}
    for block in re.findall(r"^\t\t\d+=\{\n(.*?)^\t\t\}", text, re.M | re.S):
        plan = field(block, "secret_goal", 3)
        if plan in HOSTILE_PLANS:
            pair = tuple(names.get(field(block, side, 3), "?") for side in ("country", "target"))
            reasons = [reason.removeprefix("AI_REASON_").lower() for reason in re.findall(r'reason="(\w+)"', block)]
            found[pair] = (plan, field(block, "attitude", 3), reasons)
    return found


def read(path):
    data = sections(path)
    names = tags(data["country_manager"])

    def name(number):
        return names.get(number, number)

    relations = {}
    for _, block in entries(data.get("relations", "")):
        pair = frozenset(name(number) for number in re.findall(r"country=(\d+)", block))
        relations[pair] = float(field(block, "relations") or 0)
    pacts = [(field(block, "action"), name(field(block, "first", 2)), name(field(block, "second", 2)), field(block, "start_date"))
             for _, block in entries(data.get("pacts", ""))]
    # The two managers' entries share one section in the save, and a mutual article names its treaty only
    treaties = entries(data.get("treaty_article_manager", ""))
    defense = {field(block, "treaty") for _, block in treaties if field(block, "article") in DEFENSE}
    return {
        "relations": relations,
        "pacts": sorted(pact for pact in pacts if pact[0] in HOSTILE_PACTS),
        "allies": {frozenset((name(field(block, "first_country")), name(field(block, "second_country"))))
                   for number, block in treaties if number in defense and field(block, "first_country")},
        "plays": [(field(block, "type"), [name(number) for number in re.findall(r"\d+", field(block, "involved") or "")], field(block, "start_date"))
                  for _, block in entries(data.get("diplomatic_plays", ""))],
        "civil wars": [(field(block, "type"), name(field(block, "origin_country")), field(block, "progress"), field(block, "capital"))
                       for _, block in entries(data.get("civil_war", "")) if field(block, "origin_country") not in (None, NO_TREATY)],
        "plans": plans(data.get("ai", ""), names),
    }


def report(path):
    state = read(path)

    def standing(one, other):
        pair = frozenset((one, other))
        return f"{state['relations'].get(pair, 0):.0f}{' ALLIES' if pair in state['allies'] else ''}"

    print(f"== {Path(path).name}")
    for kind, who, since in state["plays"]:
        print(f"play or war: {kind} {' '.join(who)} since {since}")
    for kind, country, progress, capital in state["civil wars"]:
        print(f"civil war: {kind} in {country}, progress {progress}, from {capital}")
    for action, one, other, since in state["pacts"]:
        print(f"{action}: {one} on {other} since {since} (relations {standing(one, other)})")
    unfounded = {pair: plan for pair, plan in state["plans"].items() if state["relations"].get(frozenset(pair), 0) > POOR}
    conquests = sum(plan[0] != "antagonize" for plan in unfounded.values())
    print(f"hostile plans: {len(state['plans'])}, on better than poor terms {len(unfounded)}, of these to conquer or dominate {conquests}")
    for (one, other), (plan, attitude, reasons) in sorted(state["plans"].items()):
        if plan != "antagonize" or frozenset((one, other)) in state["allies"]:
            print(f"plan: {one} to {plan} {other}, {attitude} (relations {standing(one, other)}): {', '.join(reasons)}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for save_path in sys.argv[1:]:
        report(save_path)
