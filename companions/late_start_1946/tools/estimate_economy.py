#!/usr/bin/env python3
"""Work out prices, GDP and each building's profit on the first day from the building files, without the game.

    .venv/bin/python companions/late_start_1946/tools/estimate_economy.py [TAG]... [--no-power] [--apart] [--game <debug.log>...]
    .venv/bin/python companions/late_start_1946/tools/estimate_economy.py --real [GOOD]...

It reads common/history/buildings and common/scripted_effects/te_late_start_power.txt as the game would, so it checks what
build_economy.py wrote rather than what it meant. For each market:

1. What the buildings make and use comes from their levels and production methods; what people buy, from the wealth in
   the tables (build_economy.buys); what armies use, from data/forces.
2. A good's price rises above its base price as more is bought than sold, to double at four times as much, and falls the
   same way: the main mod's defines. Trade centers carry goods from the markets where they are cheap.
3. A country without workers for all its jobs fills every building by the same share. One with workers to spare has them
   living off its free land, in subsistence farms.
4. GDP is a year of everything made less everything used to make it, at those prices.
5. A worker's wage is WAGE_SHARE of GDP divided among the workers, an engineer earning three times a laborer as in the
   game. A building that can't pay it with something left stops hiring.

With --no-power it takes the methods that need electricity out of use, as the game did on the first day of the fifth test
game. With --apart the subjects in LEAVING have left their overlord's market, with the trade centers
te_late_start_settlements gives them then. With TAGs it lists their goods and buildings. With --game it sets the prices, the GDP and the staffing beside those a test
game logged on its first day. It counts the throughput that laws give, and
leaves out other throughput bonuses, qualifications and monopolies.

With --real it sets each country's part of what the world makes beside its real part in 1946 and 1947
(data/real_output.csv), for the goods named or for all in the table, and lists the widest gaps. The game's units are not
tons, so only the parts of the world compare."""

from __future__ import annotations

import math
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_economy as model  # noqa: E402
import build_war_damage  # noqa: E402
import read_census  # noqa: E402

HISTORY = model.ROOT / "common" / "history"
WORKING = model.WORKING     # the share of people who work
WAGE_SHARE = 0.55           # the part of GDP paid as wages; taxes, owners and land take the rest
PRICE_RANGE = 0.999         # the main mod's defines: how far a price goes from its base,
AT_MOST = 4                 # and how many times as much is sold as bought, or bought as sold, when it gets there
TRADE = 150                 # what a level of a trade center carries a week, as build_economy sizes them
NOT_TRADED = {"construction", "merchant_marine", "gold"}
TO_HIRE = 0.15              # the profit over costs below which a building stops hiring (a vanilla define)
WAGES = {"academics": 4, "bureaucrats": 4, "clergymen": 3, "clerks": 1.5, "engineers": 3, "farmers": 2, "laborers": 1,
         "machinists": 1.5, "officers": 5, "peasants": 0.2, "shopkeepers": 3, "soldiers": 1.5}   # owners live off profit
PUBLIC = {"building_government_administration", "building_university", "building_construction_sector",
          "building_barrack", "building_naval_administration", "building_railway", "building_port", model.GRID}
LEAVING = frozenset({"HND"})      # the subjects a scripted event soon frees
OWNERS = {"building_financial_district", "building_manor_house"}


@dataclass
class Group:
    """The levels of one building in one country that run the same way."""
    tag: str
    building: str
    methods: tuple[str, ...]
    levels: float = 0.0
    goods: dict[str, float] = field(default_factory=dict)       # a level's, fully staffed
    jobs: float = 0.0
    pay: float = 0.0            # its jobs, each counted by what it earns next to a laborer
    bonus: float = 0.0          # the levels' worth of output that economies of scale and laws add and war damage takes


@cache
def workers(name: str) -> dict[str, float]:
    """The jobs of a production method by profession."""
    found: dict[str, float] = defaultdict(float)
    block = model.game()["PMs"][name]
    for scale, part in (model.body(block["building_modifiers"]) if "building_modifiers" in block else {}).items():
        if scale == "unscaled":     # a few hundred for the whole building, however many levels it has
            continue
        for key, value in model.body(part).items():
            if m := re.fullmatch(r"building_employment_(\w+)_add", key):
                found[m[1]] += float(model.body(value))
    return dict(found)


def group(tag: str, building: str, methods: tuple[str, ...]) -> Group:
    goods: dict[str, float] = defaultdict(float)
    jobs: dict[str, float] = defaultdict(float)
    for name in methods:
        for good, amount in model.method(name).goods.items():
            goods[good] += amount
        for kind, n in workers(name).items():
            jobs[kind] += n
    jobs = {kind: max(0.0, n) for kind, n in jobs.items()}
    return Group(tag, building, methods, 0.0, dict(goods), sum(jobs.values()), sum(n * WAGES.get(k, 0) for k, n in jobs.items()))


def owner_method(building: str) -> tuple[str, ...]:
    """The first way of running each of an owner building's method groups that employs anyone."""
    block = model.game()["Buildings"][building]
    first = model.plain(block, "production_method_groups")[0]
    return (model.plain(model.game()["PM Groups"][first], "production_methods")[0],)


def without_power(building: str, methods: tuple[str, ...]) -> tuple[str, ...]:
    """The methods a building falls back to where its state has no electricity: the game refuses one that asks for a good
    (required_input_goods) the state hasn't got, and runs the first of its group instead."""
    block = model.game()["Buildings"][building]
    found = []
    for name in methods:
        options = next(o for g in model.plain(block, "production_method_groups")
                       if name in (o := model.plain(model.game()["PM Groups"][g], "production_methods")))
        found.append(options[0] if "required_input_goods" in model.game()["PMs"][name] else name)
    return tuple(found)


@cache
def laws(tag: str) -> frozenset[str]:
    return frozenset(model.build_nations.nation_laws(model.build_services.nations()[tag]).values())


def read_buildings(power: bool) -> dict[str, list[Group]]:
    """{country: its buildings}, with the town centers and owners' offices the game adds."""
    found: dict[tuple, Group] = {}

    def add(tag: str, building: str, methods: tuple[str, ...], levels: float, lost: float) -> None:
        key = (tag, building, methods)
        if key not in found:
            found[key] = group(*key)
        found[key].levels += levels
        found[key].bonus += levels * (model.scale(tag, building, levels) - lost + model.by_law(building, laws(tag)))

    urban: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    losses: dict[str, float] = {}
    damage = build_war_damage.devastation()
    for path in sorted((HISTORY / "buildings").glob("*.txt")):
        tag, state, lost = "", "", 0.0
        for part in re.split(r"(?=s:STATE_\w+ = \{|region_state:\w+ = \{|create_building = \{)", path.read_text(encoding="utf-8-sig")):
            if m := re.match(r"s:STATE_(\w+)", part):
                state = m[1]
                lost = losses[state] = build_war_damage.THROUGHPUT * damage.get(state, 0.0)
            elif m := re.match(r"region_state:(\w+)", part):
                tag = m[1]
            elif m := re.match(r'create_building = \{\s*building = "?(\w+)', part):
                building = m[1]
                levels = sum(int(n) for n in re.findall(r"levels = (\d+)", part))
                chosen = re.search(r"activate_production_methods = \{([^}]*)\}", part)
                methods = tuple(re.findall(r'"(\w[\w-]*)"', chosen[1] if chosen else ""))
                add(tag, building, methods if power else without_power(building, methods), levels, lost)
                for owner, n in re.findall(r'type = "?(\w+)"? country = "c:\w+" levels = (\d+)', part):
                    if owner in OWNERS:
                        add(tag, owner, owner_method(owner), int(n), 0.0)
                    elif owner.startswith("company_"):      # its headquarters employs half as many as a financial district
                        add(tag, "building_financial_district", owner_method("building_financial_district"), int(n) / 2, 0.0)
                urban[tag][state] += levels * model.urbanization(building)
    text = (HISTORY.parent / "scripted_effects" / "te_late_start_power.txt").read_text(encoding="utf-8-sig")
    first, _, later = text.partition("te_late_start_power_on = {")
    town = re.compile(r"BUILDING = building_urban_center PM = ([\w-]+)")
    electric = {m[1]: town.findall(m[2]) for m in re.finditer(r"\n\tc:(\w+) \?= \{(.*?)\n\t\}", later, re.S)}
    for m in re.finditer(r"\n\tc:(\w+) \?= \{(.*?)\n\t\}", first, re.S):
        methods = (*town.findall(m[2]), *(electric.get(m[1], ()) if power else ()))
        for state, amount in urban[m[1]].items() if methods else ():
            add(m[1], "building_urban_center", methods, amount / model.town_size(m[1]), losses[state])
    countries: dict[str, list[Group]] = defaultdict(list)
    for g in found.values():
        g.goods = {good: n * (1 + g.bonus / g.levels) for good, n in g.goods.items()} if g.levels else g.goods
        countries[g.tag].append(g)
    return countries


def price_of(good: str, sold: float, bought: float) -> float:
    if good == "gold" or max(sold, bought) < 1e-9:              # the mints take gold at a fixed price
        return model.price(good)
    gap = (bought - sold) / max(min(sold, bought), 1e-9) / (AT_MOST - 1)
    return model.price(good) * (1 + PRICE_RANGE * min(1.0, max(-1.0, gap)))


@dataclass
class Country:
    tag: str
    market: str
    people: float
    groups: list[Group]
    staffed: float = 1.0
    gdp: float = 0.0            # a year
    peasants: Group | None = None
    peasant_share: float = 0.0  # how full its subsistence farms are

    @property
    def jobs(self) -> float:
        return sum(g.jobs * g.levels for g in self.groups if g is not self.peasants)

    @property
    def farmers(self) -> float:
        return self.peasants.jobs * self.peasants.levels * self.peasant_share

    def filled(self, g: Group) -> float:
        return self.peasant_share if g is self.peasants else self.staffed


@dataclass
class Market:
    sold: dict[str, float]
    bought: dict[str, float]
    prices: dict[str, float]


def carry(books: dict[str, tuple[dict, dict]], capacity: dict[str, float]) -> dict[str, dict[str, float]]:
    """{market: {good: what its traders bring in, or take out if below nothing}}, each good from where it is cheap to
    where it is dear until the prices meet or the trade centers are full."""
    flows: dict[str, dict[str, float]] = {tag: defaultdict(float) for tag in books}
    left = dict(capacity)
    goods = {g for sold, bought in books.values() for g in sold.keys() | bought.keys()} - set(model.LOCAL) - NOT_TRADED

    def level(tag: str, good: str) -> float:
        sold, bought = books[tag]
        flow = flows[tag][good]
        return price_of(good, sold[good] + max(flow, 0), bought[good] - min(flow, 0)) / model.price(good)
    for _ in range(150):
        gaps = []
        for good in goods:
            live = [(level(tag, good), tag) for tag in books if left[tag] > 1 and max(books[tag][0][good], books[tag][1][good]) > 1]
            if len(live) > 1:
                (low, seller), (high, buyer) = min(live), max(live)
                if high - low > 0.15:       # what a trip costs
                    gaps.append(((high - low) * model.price(good), good, seller, buyer))
        for _, good, seller, buyer in sorted(gaps, reverse=True):
            # No more at a time than a tenth of the smaller market, or America's makers bury a small country in cars
            size = min(max(books[tag][0][good], books[tag][1][good]) for tag in (seller, buyer))
            amount = max(0.0, min(0.1 * size, left[seller], left[buyer]))
            flows[seller][good] -= amount
            flows[buyer][good] += amount
            left[seller] -= amount
            left[buyer] -= amount
    return flows


def estimate(power: bool = True, apart: bool = False) -> tuple[dict[str, Country], dict[str, Market]]:
    places = model.zones()
    built, armies = read_buildings(power), model.arms()
    countries: dict[str, Country] = {}
    sold_in, used_in, capacity = {}, {}, {}
    members_of = model.markets(places, LEAVING if apart else frozenset())
    settled = (model.ROOT / "common" / "scripted_effects" / "te_late_start_settlements.txt").read_text(encoding="utf-8-sig")
    for market, members in members_of.items():
        sold: dict[str, float] = defaultdict(float)
        used: dict[str, float] = defaultdict(float)
        given = re.findall(rf"te_late_start_trading_houses = {{ STATE = \w+ TAG = {market} LEVELS = (\d+) }}", settled)
        capacity[market] = TRADE * sum(map(float, given)) if apart else 0.0
        for tag in sorted({t.owner for t in members}):
            own = [t for t in members if t.owner == tag]
            c = countries[tag] = Country(tag, market, sum(t.population for t in own), built.get(tag, []))
            farms = sum(g.levels for g in c.groups if g.building in model.FARMS)
            if model.owner_kind("building_rye_farm", own[0].laws) == "building_manor_house":
                # Landowners hold the subsistence farms too, a level of manor house for each
                c.groups.append(manors := group(tag, "building_manor_house", owner_method("building_manor_house")))
                manors.levels = free_farms(c, own, farms).levels
            c.staffed = min(1.0, c.people * WORKING / max(c.jobs, 1.0))
            c.peasants = free_farms(c, own, farms)
            c.groups.append(c.peasants)
            owners = sum(g.levels * workers(g.methods[0]).get(kind, 0) for g in c.groups if g.building in OWNERS
                         for kind in ("aristocrats", "capitalists"))
            for t in own:
                t.rich = c.staffed * owners * t.population / c.people
            for g in c.groups:
                for good, amount in g.goods.items():
                    (sold if amount > 0 else used)[good] += abs(amount) * g.levels * c.filled(g)
                if g.building == "building_trade_center":
                    capacity[market] += TRADE * g.levels * c.staffed
            for good, amount in armies.get(tag, {}).items():
                used[good] += amount
        sold_in[market], used_in[market] = sold, used
    supply: dict[str, dict[str, float]] = {market: {} for market in members_of}
    flows: dict[str, dict[str, float]] = {market: defaultdict(float) for market in members_of}
    for _ in range(4):      # people turn from what is short to what is not, and trade with them
        bought_in = {}
        for market, members in members_of.items():
            bought = bought_in[market] = defaultdict(float, used_in[market])
            for t in members:
                for good, amount in model.buys(t, supply[market]).items():
                    bought[good] += amount
                bought["construction"] += t.population / 1e6 * 1.2 * t.gdp / 1000
        flows = carry({market: (sold_in[market], bought_in[market]) for market in members_of}, capacity)
        for market, bought in bought_in.items():
            for good in set(sold_in[market]) | set(bought):
                has = sold_in[market][good] + max(0.0, flows[market][good])
                supply[market][good] = min(1.0, max(0.02, supply[market].get(good, 1.0) * has / max(bought[good], 1e-9)))
    found = {}
    for market in members_of:
        sold, bought = sold_in[market], bought_in[market]
        for good, flow in flows[market].items():
            (sold if flow > 0 else bought)[good] += abs(flow)
        found[market] = Market(sold, bought, {g: price_of(g, sold[g], bought[g]) for g in set(sold) | set(bought)})
    for c in countries.values():
        prices = found[c.market].prices
        # What offices and schools use is no cost to anyone in the game's GDP: against the seventh test game's, counting it
        # read the Soviet Union 30% and Communist China 46% too low
        c.gdp = 52 * sum(c.filled(g) * g.levels * sum(n * prices[good] for good, n in g.goods.items())
                         for g in c.groups if any(n > 0 for n in g.goods.values()))
    return countries, found


@cache
def more_land() -> dict[str, int]:
    """{state: the arable land the mod adds as the campaign opens}."""
    text = (HISTORY.parent / "scripted_effects" / "te_late_start_farmland.txt").read_text(encoding="utf-8-sig")
    return {s: int(n) for s, n in re.findall(r"s:STATE_(\w+) = \{ add_arable_land = (\d+) \}", text)}


def free_farms(c: Country, own: list, farms: float) -> Group:
    """Subsistence farms on the land that no other farm uses, as full as people without a job can fill them. Land
    technology and what te_late_start_farmland adds count too."""
    extra = more_land()
    land = {"": 0.0, "rice_": 0.0}
    for t in own:
        more = 1 + sum(v for tech, v in model.growth("state_arable_land_mult").items() if tech in t.techs)
        for s in t.people:
            state = model.regions()[s]
            kind = "rice_" if "building_rice_farm" in state["grows"] else ""
            land[kind] += t.share[s] * (state["arable"] + extra.get(s, 0)) * more
    kind = max(land, key=land.__getitem__)
    building = f"building_subsistence_{kind}farm"
    first = [model.plain(model.game()["PM Groups"][g], "production_methods")
             for g in model.plain(model.game()["Buildings"][building], "production_method_groups")]
    farm = group(c.tag, building, (first[0][0], first[1][-1]))
    farm.levels = max(0.0, sum(land.values()) - farms)
    idle = max(0.0, c.people * WORKING - c.jobs)
    c.peasant_share = min(1.0, idle / max(1.0, farm.levels * farm.jobs))
    return farm


def wage(c: Country) -> float:
    """What a laborer's job costs a week, if WAGE_SHARE of GDP were shared among all the country's jobs."""
    return WAGE_SHARE * c.gdp / 52 / max(1.0, sum(c.filled(g) * g.pay * g.levels for g in c.groups))


def margin(g: Group, prices: dict[str, float], pay: float) -> float:
    """The profit of a fully staffed level over its costs."""
    income = sum(n * prices[good] for good, n in g.goods.items() if n > 0)
    costs = sum(-n * prices[good] for good, n in g.goods.items() if n < 0) + g.pay * pay
    return income / max(costs, 1e-9) - 1


def private(c: Country) -> list[Group]:
    return [g for g in c.groups if g.building not in PUBLIC | OWNERS and g.jobs and g.goods and g is not c.peasants]


def losing(c: Country, prices: dict[str, float]) -> float:
    """The share of its private jobs in buildings that would not hire."""
    rows = private(c)
    pay = wage(c)
    bad = sum(g.jobs * g.levels for g in rows if margin(g, prices, pay) < TO_HIRE)
    return bad / max(1.0, sum(g.jobs * g.levels for g in rows))


def logged(paths: list[str]) -> tuple[dict[str, dict[str, float]], dict[str, dict[str, float]]]:
    """({country: its census of the first day}, {country: its prices then, against base}) from a test game's logs."""
    if not paths:
        return {}, {}
    first = "January 1, 1946"
    markets = read_census.read_markets(paths).get(first, {})
    return read_census.read(paths).get(first, {}), {tag: dict(m["prices"]) for tag, m in markets.items()}


def report(tags: list[str], logs: list[str], power: bool, apart: bool) -> None:
    countries, found = estimate(power, apart)
    census, game_prices = logged(logs)
    real = {tag: income for tag, (_, income) in read_census.real_income().items()}
    first = countries["USA"].gdp / countries["USA"].people / real["USA"]
    print(f"{'':5}{'people':>8}{'gdp':>8}{'a head':>8}{'off':>6}{'jobs':>7}{'staffed':>9}{'peasants':>9}{'idle':>6}{'losing':>8}{'wage':>7}" + ("    game gdp" if logs else ""))
    for c in sorted(countries.values(), key=lambda c: -c.gdp)[:40]:
        if tags and c.tag not in tags:
            continue
        row = (f"{c.tag:5}{c.people / 1e6:7.1f}m{c.gdp / 1e6:7.1f}m{c.gdp / c.people:8.2f}{c.gdp / c.people / real[c.tag] / first:6.2f}"
               f"{c.jobs / c.people / WORKING:7.0%}{c.staffed:9.0%}{c.farmers / c.people / WORKING:9.0%}{max(0, 1 - (c.farmers + c.jobs) / c.people / WORKING):6.0%}{losing(c, found[c.market].prices):8.0%}{10000 * wage(c):7.0f}")
        print(row + (f"{census[c.tag]['gdp'] / 1e6:11.1f}m" if c.tag in census else ""))
    for tag in tags:
        c, m = countries[tag], found[countries[tag].market]
        print(f"\n{tag}, in the market of {c.market}: price against base" + (", beside the game's" if tag in game_prices else ""))
        for good in sorted(m.prices, key=lambda g: -m.prices[g] / model.price(g)):
            if max(m.sold[good], m.bought[good]) >= 1:
                said = game_prices[tag].get(good) if tag in game_prices else None
                print(f"  {good:20}{m.prices[good] / model.price(good) - 1:+6.0%}" + (f"{said:+8.0%}" if said is not None else " " * 8)
                      + f"   made {m.sold[good]:8.0f}  used {m.bought[good]:8.0f}")
        print(f"{tag}'s buildings: levels, and profit over costs at that wage")
        for g in sorted(private(c), key=lambda g: margin(g, m.prices, wage(c))):
            print(f"  {g.building[9:]:24}{g.levels:7.0f}{margin(g, m.prices, wage(c)):+8.0%}  {' '.join(g.methods)}")
    if game_prices:
        pairs = [(countries[t].market, good, said) for t, row in game_prices.items() for good, said in row.items()
                 if t in countries and max(found[countries[t].market].sold[good], found[countries[t].market].bought[good]) >= 1]
        misses = [found[mk].prices[g] / model.price(g) - 1 - said for mk, g, said in pairs]
        print(f"\n{len(misses)} prices beside the game's: typical miss {math.sqrt(sum(x * x for x in misses) / len(misses)):.0%},"
              f" half within {sorted(map(abs, misses))[len(misses) // 2]:.0%}")


@dataclass
class Compared:
    """One country's part of the world's output of a good, or several countries' together."""
    good: str
    country: str
    tags: list[str]
    real: dict[str, float | None]       # {year: its part}, nothing where the year isn't known
    year: str                           # the one to judge by: 1946, the start's own, if the table has it for all, or 1947
    ours: float
    estimate: bool

    @property
    def expected(self) -> float:
        return self.real[self.year] or 0.0

    @property
    def gap(self) -> float:
        return self.ours - self.expected


YEARS = ("1946", "1947")
WORLD = "World"
REST = "Everyone else"


def output(countries: dict[str, Country], good: str) -> dict[str, float]:
    """{country: what its buildings and peasants make of a good}."""
    return {tag: sum(max(0.0, g.goods.get(good, 0.0)) * g.levels * c.filled(g) for g in c.groups) for tag, c in countries.items()}


def compare(countries: dict[str, Country], rows: list[dict[str, str]]) -> list[Compared]:
    """Each row of real_output.csv beside the building files, with what the rest of the world makes after each good."""
    found = []
    for good in dict.fromkeys(r["good"] for r in rows):
        mine = [r for r in rows if r["good"] == good]
        world = next(r for r in mine if r["country"] == WORLD)
        made = output(countries, good)
        whole = sum(made.values())
        year = next(y for y in YEARS if all(r[y] for r in mine))
        named = []
        for r in mine:
            if r is world:
                continue
            tags = model.build_map.tags(r["tags"])
            named.append(Compared(good, r["country"], tags, {y: float(r[y]) / float(world[y]) if r[y] and world[y] else None for y in YEARS},
                                  year, sum(made[t] for t in tags) / whole, r["estimate"] == "yes"))
        left = {y: 1 - sum(c.real[y] for c in named) if all(c.real[y] is not None for c in named) else None for y in YEARS}
        others = sorted(set(made) - {t for c in named for t in c.tags})
        found += sorted(named, key=lambda c: -c.expected)
        found.append(Compared(good, REST, others, left, year, sum(made[t] for t in others) / whole, False))
    return found


def real_report(goods: list[str]) -> int:
    rows = model.build_map.read_table(model.DATA / "real_output.csv")
    known = list(dict.fromkeys(r["good"] for r in rows))
    if unknown := set(goods) - set(known):
        print(f"No real figures for {', '.join(sorted(unknown))}. There are some for {', '.join(known)}.")
        return 2
    countries, _ = estimate()
    found = compare(countries, [r for r in rows if not goods or r["good"] in goods])

    def part(x: float | None) -> str:
        return f"{x:8.1%}" if x is not None else f"{'-':>8}"
    for good in dict.fromkeys(c.good for c in found):
        made = output(countries, good)
        print(f"\n{good}: part of the world's output, made in {sum(n > 0.001 * sum(made.values()) for n in made.values())} countries"
              f"\n  {'':24}{'1946':>8}{'1947':>8}{'ours':>8}{'gap':>8}   against {next(c.year for c in found if c.good == good)}")
        for c in found:
            if c.good == good:
                print(f"  {c.country:24}{part(c.real['1946'])}{part(c.real['1947'])}{part(c.ours)}{100 * c.gap:+8.1f}" + ("  estimate" if c.estimate else ""))
    print("\nThe widest gaps, in points of the world's output")
    for c in sorted((c for c in found if c.country != REST), key=lambda c: -abs(c.gap))[:20]:
        print(f"  {c.good:12}{c.country:24}{100 * c.gap:+6.1f}   ours is {c.ours / c.expected if c.expected else math.inf:.2f} times the real part")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["--real"]:
        return real_report(argv[1:])
    power = "--no-power" not in argv
    apart = "--apart" in argv
    argv = [a for a in argv if a not in ("--no-power", "--apart")]
    at = argv.index("--game") if "--game" in argv else len(argv)
    if any(a.startswith("-") for a in argv[:at]):
        print(__doc__)
        return 2
    report(argv[:at], argv[at + 1:], power, apart)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
