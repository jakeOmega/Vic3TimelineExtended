#!/usr/bin/env python3
"""How often China's truce of January 1946 breaks, without the game (docs/china_method.md).

Plays the truce many times with the AI's weights and the effects read from the event, button and script value files, so a
change there changes the figures here. Three things are not in the files and are assumed:
  press     how often the AI uses an entry's buttons: the chance a month that a side looks at them. The engine does not say,
            so the table shows a wide range. The sixteenth test game fits about 0.15 to 0.3
  strong    whose army is the stronger, all through
  relations between the two on day one. Only the events move them here
The months events are sent in, and the order inside a month, are written below and follow te_china_1946_truce_month.

Usage: estimate_china.py [--games 4000] [--seed 1] [--trace N]   --trace prints N games month by month
"""
import argparse
import operator
import random
import re
from collections import Counter
from pathlib import Path

MOD = Path(__file__).resolve().parents[1]
NAME = "te_late_start_china"
PRE = "te_china_1946_"
OPS = {">=": operator.ge, "<=": operator.le, ">": operator.gt, "<": operator.lt, "=": operator.eq, "?=": operator.eq}
# The month (2 is February 1946) each event of the first spring is sent, in the order the days come: event, country
SPRING = {2: [(1, "CHI")], 3: [(2, "PCN")], 4: [(3, "RUS")], 5: [(5, "PCN"), (4, "CHI")], 6: [(6, "USA")]}
LAST = 61  # January 1951
ENDS = ("war", "one government", "two countries", "truce lasts")


def parse(path):
    """The file as nested lists of (key, operator, value)."""
    tokens = re.findall(r'"[^"]*"|[{}]|[<>?!]?=|[<>]|[^\s{}=<>?!"]+', re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig")))
    at = 0

    def body():
        nonlocal at
        rows = []
        while at < len(tokens) and tokens[at] != "}":
            key, op = tokens[at], tokens[at + 1]
            at += 2
            if tokens[at] == "{":
                at += 1
                value = body()
                at += 1
            else:
                value = tokens[at]
                at += 1
            rows.append((key, op, value))
        return rows

    return body()


def get(rows, key, default=None):
    return next((v for k, _, v in rows if k == key), default)


class Files:
    def __init__(self, mod=MOD):
        def read(folder, tail=""):
            return {k: v for k, _, v in parse(mod / folder / f"{NAME}{tail}.txt") if k != "namespace"}

        self.events = {int(k.split(".")[1]): v for k, v in read("events", "_events").items()}
        self.buttons = read("common/scripted_buttons")
        self.values = read("common/script_values")
        self.triggers = read("common/scripted_triggers")
        self.effects = read("common/scripted_effects")


class Game:
    def __init__(self, files, rng, press=0.15, strong="CHI", relations=-80):
        self.f, self.rng, self.press, self.strong, self.relations = files, rng, press, strong, relations
        start = get(files.effects[PRE + "start"], "if")
        self.vars = {get(v, "name"): float(get(v, "value")) for k, _, v in start if k == "set_global_variable"}
        self.month, self.end, self.queue, self.wait, self.asked, self.incident = 1, None, [], {}, 0, 0

    # --- conditions ---

    def number(self, name, me):
        if name.startswith(PRE) and name in self.f.values:
            return self.value(self.f.values[name], me)
        return float(name)

    def power(self, tag):
        return 2 if tag == self.strong else 1

    def true(self, rows, me):
        return all(self.one(k, op, v, me) for k, op, v in rows)

    def one(self, key, op, value, me):
        other = "PCN" if me == "CHI" else "CHI"
        if key == "limit" or key == "AND":
            return self.true(value, me)
        if key == "NOT":
            return not self.true(value, me)
        if key == "OR":
            return any(self.one(*row, me) for row in value)
        if key == "always":
            return value == "yes"
        if key == "has_global_variable":
            return value in self.vars
        if key == "game_date":
            year, month, day = (int(n) for n in value.split("."))
            return OPS[op]((1946 + (self.month - 1) // 12, (self.month - 1) % 12 + 1, 1), (year, month, day))
        if key == "relations:prev":
            return OPS[op](self.relations, float(value))
        if key == "army_power_projection":
            tag = value[2:5] if value.startswith("c:") else other
            return OPS[op](self.power(me), self.power(tag))
        if key.startswith("c:"):
            return me == key[2:] if value == "this" else self.true(value, key[2:])
        if key in (PRE + "truce_open", PRE + "both_stand"):
            return value == "yes"
        if key in self.f.values:
            return OPS[op](self.number(key, me), float(value))
        if key in self.f.triggers:
            return self.true(self.f.triggers[key], me) == (value == "yes")
        raise ValueError(f"no reading for the condition {key} {op} {value}")

    def value(self, rows, me):
        """A script value."""
        total = 0.0
        for key, _, v in rows:
            if key == "if":
                if self.true(get(v, "limit"), me):
                    total += self.value([r for r in v if r[0] != "limit"], me)
            elif key.startswith("$") or v in ("yes", "no"):
                raise ValueError(f"no reading for {key} in a value")
            else:
                n = self.vars.get(v.split(":")[1], 0) if v.startswith("global_var:") else self.number(v, me)
                total += {"value": n, "add": n, "subtract": -n}[key]
        return total

    def weight(self, option, me):
        """An event option's, which is written base and modifier."""
        chance = get(option, "ai_chance", [])
        return float(get(chance, "base", 0)) + sum(
            float(get(v, "add")) for k, _, v in chance if k == "modifier" and self.true(get(v, "trigger"), me))

    def pick(self, choices):
        choices = [(max(0, w), c) for w, c in choices]
        return self.rng.choices([c for _, c in choices], [w for w, _ in choices])[0] if any(w for w, _ in choices) else None

    # --- what choices do ---

    def strain(self, amount):
        self.vars[PRE + "strain"] = min(100, max(0, self.vars[PRE + "strain"] + amount))

    def do(self, rows, me):
        for key, _, v in rows:
            if key in ("hidden_effect", "if"):
                self.do(v, me)
            elif key == PRE + "strain":
                self.strain(float(get(v, "N")) * (1 if get(v, "WAY") == "add" else -1))
            elif key == "set_global_variable" and isinstance(v, str):
                self.vars[v] = 1
            elif key == PRE + "relations" and {get(v, "TAG"), get(v, "OTHER")} == {"CHI", "PCN"}:
                self.relations += float(get(v, "VALUE"))
            elif key == "change_relations":
                self.relations += float(get(v, "value"))
            elif key == PRE + "renew":
                self.vars[PRE + "truce_months"] = float(get(v, "MONTHS"))
                self.vars[PRE + "renewals"] = self.vars.get(PRE + "renewals", 0) + 1
                self.asked = 0
            elif key == PRE + "ask_other":
                self.event(int(get(v, "ID")), "PCN" if me == "CHI" else "CHI")
            elif key in (PRE + "attack", PRE + "one_government", PRE + "two_countries"):
                self.end = {"attack": ENDS[0], "one_government": ENDS[1], "two_countries": ENDS[2]}[key[len(PRE):]]

    def event(self, number, me):
        options = [v for k, _, v in self.f.events[number] if k == "option"]
        options = [o for o in options if self.true(get(o, "trigger", []), me)]
        self.do(self.pick([(self.weight(o, me), o) for o in options]), me)

    def look_at_buttons(self, me, names):
        """One look a month at most, and the pick by weight; each side's two share a clock."""
        if self.wait.get(me, 0) > self.month or self.rng.random() >= self.press:
            return
        name = self.pick([(self.value(get(self.f.buttons[PRE + n], "ai_chance"), me), n) for n in names])
        if name:
            self.do(get(self.f.buttons[PRE + name], "effect"), me)
            self.wait[me] = self.month + (6 if me != "USA" else 12)

    # --- the months ---

    def play(self, trace=None):
        v = self.vars
        while not self.end:
            self.month += 1
            self.asked -= 1
            self.strain(self.value(self.f.values[PRE + "strain_monthly"], "CHI"))
            v[PRE + "truce_months"] = max(0, v[PRE + "truce_months"] - 1)
            if trace is not None:
                trace.append(int(v[PRE + "strain"]))
            if self.month >= LAST:
                self.end = ENDS[3]
                break
            due = False
            if v[PRE + "strain"] >= 100 and self.asked <= 0:
                self.asked = 2
                self.event(11, self.pick([(10 * self.power("CHI"), "CHI"), (10 * self.power("PCN"), "PCN")]))
            elif v[PRE + "truce_months"] <= 1 and self.month >= 6 and self.asked <= 0:
                self.asked, due = 2, True  # sent 24 days on, after the month's other events
            for number, tag in SPRING.get(self.month, []):
                if not self.end:
                    self.event(number, tag)
            if self.month >= 8 and self.incident <= self.month and self.rng.random() < 0.2:
                self.incident = self.month + 5
                if not self.end:
                    self.event(12, self.rng.choice(("CHI", "PCN")))
            for tag in ("CHI", "PCN"):
                if not self.end:
                    self.look_at_buttons(tag, ("pull_back_button", "move_forward_button"))
            if not self.end and PRE + "mediator_gone" not in v:
                self.look_at_buttons("USA", ("truce_teams_button",))
            if due and not self.end:
                self.event(7, "CHI")
        return self.end, self.month


def date(month):
    return f"{1946 + (month - 1) // 12}-{(month - 1) % 12 + 1:02}"


def sample(files, games, seed=1, **setting):
    """The share of each ending, and the sorted months in which war began."""
    rng = random.Random(seed)
    ended = [Game(files, rng, **setting).play() for _ in range(games)]
    counts = Counter(end for end, _ in ended)
    return {end: counts[end] / games for end in ENDS}, sorted(m for end, m in ended if end == ENDS[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--games", type=int, default=4000)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--trace", type=int, default=0)
    args = parser.parse_args()
    files = Files()
    rng = random.Random(args.seed)
    for _ in range(args.trace):
        trace = []
        end, month = Game(files, rng).play(trace)
        print(f"{end} {date(month)}: {' '.join(map(str, trace))}")
    print("press strong relations | " + " | ".join(ENDS) + " | war began: 10%, 50%, 90% of wars | by the end of 1948")
    for relations in (-80, -30):
        for press in (0.05, 0.15, 0.3, 0.6):
            for strong in ("CHI", "PCN"):
                share, war = sample(files, args.games, args.seed, press=press, strong=strong, relations=relations)
                when = ", ".join(date(war[int(len(war) * q)]) for q in (0.1, 0.5, 0.9))
                early = sum(m <= 36 for m in war) / args.games
                print(f"{press:5} {strong:6} {relations:9} | " + " | ".join(f"{share[e]:.0%}" for e in ENDS) + f" | {when} | {early:.0%}")


if __name__ == "__main__":
    main()
