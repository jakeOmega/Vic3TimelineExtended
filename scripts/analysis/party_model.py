"""Which party each interest group would join, scored offline from the script.

Evaluates `available_for_interest_group` and `join_weight` of every party (the
mod's files, with vanilla's rules from vanilla_parsed/) for a country described
in Python: its laws, its groups, their leaders' ideologies. Use it before
changing a party's weights, to see who moves.

    party_model.py leaders [GROUP ...]  each group's party in a modern democracy by its leader's ideology, before and after
                                        the parties' positions, and with each of three issues of the day
    party_model.py modern [--without]   the 2026 start's countries against the parties its table names
    party_model.py splits               the 2026 groups whose members would lend another party momentum in a campaign
    party_model.py ties                 how far the 2026 start's own weight holds each group in its party, least first
    party_model.py explain TAG GROUP    every line of one group's scores in a 2026 country

It is a model. Scopes it has no data for (journal entries, modifiers, culture
regions) read false, stances are the sum of a group's ideologies clamped to the
five steps, and groups choose in order of clout, over and over until nobody
moves. The engine's own order is unknown, so read it as "who is pulled where",
not as a forecast of one game.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import vanilla_parsed  # noqa: E402
from mod_state import ModState  # noqa: E402

STEPS = {"strongly_disapprove": -2, "disapprove": -1, "neutral": 0, "approve": 1, "strongly_approve": 2}
MIN_TO_JOIN = 1
GROUPS = ("armed_forces", "devout", "industrialists", "intelligentsia", "landowners", "petty_bourgeoisie", "rural_folk", "trade_unions")
VIEW_DESCS = ("te_party_views", "te_party_issue_")
TOKEN = re.compile(r'"[^"]*"|\?=|<=|>=|!=|[={}<>]|[^\s={}<>?"]+')


def parse(text):
    """Script as an ordered list of (key, operator, value); a bare word is (word, None, None)."""
    tokens = TOKEN.findall("\n".join(line.split("#", 1)[0] for line in text.lstrip("\ufeff").splitlines()))
    at = 0

    def block():
        nonlocal at
        out = []
        while at < len(tokens) and tokens[at] != "}":
            key = tokens[at]
            at += 1
            if at < len(tokens) and tokens[at] in ("=", "?=", "<", ">", "<=", ">=", "!="):
                op = tokens[at]
                at += 1
                if tokens[at] == "{":
                    at += 1
                    value = block()
                    at += 1
                else:
                    value = tokens[at].strip('"')
                    at += 1
                out.append((key, op, value))
            else:
                out.append((key, None, None))
        return out

    return block()


def _plain(value):
    return value[1] if isinstance(value, (tuple, list)) and len(value) == 2 and value[0] in ("=", "?=") else value


def _from_snapshot(value):
    """A snapshot block (keys merged, order across keys lost) as the ordered list `parse` gives."""
    if not isinstance(value, dict):
        return value
    out = []
    order = {"trigger_if": 0, "trigger_else_if": 1, "trigger_else": 2}
    for key in sorted(value, key=lambda k: order.get(k, -1)):
        entries = value[key]
        for op, body in entries if entries and isinstance(entries[0], (list, tuple)) else [entries]:
            out.append((key, op, _from_snapshot(body)))
    return out


@cache
def state():
    types = {"Ideologies": "ideologies", "Laws": "laws", "Interest Groups": "interest_groups", "Parties": "parties"}
    return ModState({t: "" for t in types}, {t: str(ROOT / "common" / d) for t, d in types.items()},
                    vanilla_data=vanilla_parsed.load_tables(types, str(ROOT / "vanilla_parsed")))


@cache
def law_parent(law):
    body = _plain(state().get_data("Laws").get(law, {}))
    return _plain(body["parent"]) if "parent" in body else None


@cache
def views(ideology):
    """{law: -2..2} for one ideology."""
    body = _plain(state().get_data("Ideologies").get(f"ideology_{ideology}"))
    if body is None:
        raise KeyError(f"no ideology_{ideology}")
    out = {}
    for key, value in body.items():
        if key.startswith("lawgroup_"):
            for one in value if isinstance(value, list) else [value]:
                out.update({law: STEPS[_plain(step)] for law, step in _plain(one).items() if _plain(step) in STEPS})
    return out


def stance(ideologies, law):
    total = 0
    for ideology in ideologies:
        known = views(ideology)
        name = law
        while name and name not in known:
            name = law_parent(name)
        total += known.get(name, 0)
    return max(-2, min(2, total))


@cache
def scripted(folder):
    """Every scripted trigger or script value, vanilla's snapshot first and the mod's files over it."""
    out = {}
    if folder == "scripted_triggers":
        out = {key: value for key, _, value in parse(VANILLA_TRIGGERS)}
    for path in sorted((ROOT / "common" / folder).glob("*.txt")):
        out.update({key: value for key, op, value in parse(path.read_text(encoding="utf-8-sig")) if op == "="})
    return out


# Vanilla's scripted triggers the party files call; the snapshot leaves scripted triggers out.
VANILLA_TRIGGERS = """
has_socialist_ideology = { OR = { has_ideology = ideology:ideology_communist_leader has_ideology = ideology:ideology_vanguardist has_ideology = ideology:ideology_anarchist has_ideology = ideology:ideology_nihilist has_ideology = ideology:ideology_utopian } }
has_progressive_ideology = { OR = { has_ideology = ideology:ideology_radical has_ideology = ideology:ideology_feminist has_ideology = ideology:ideology_state_socialist has_ideology = ideology:ideology_humanitarian has_ideology = ideology:ideology_humanitarian_royalist } }
has_liberal_ideology = { OR = { has_ideology = ideology:ideology_republican_leader has_ideology = ideology:ideology_radical has_ideology = ideology:ideology_reformer has_ideology = ideology:ideology_abolitionist has_ideology = ideology:ideology_market_liberal has_ideology = ideology:ideology_liberal_leader } }
character_has_carlist_ideology = { OR = { has_ideology = ideology:ideology_carlist has_ideology = ideology:ideology_carlist_2 } }
character_has_miguelist_ideology = { OR = { has_ideology = ideology:ideology_miguelist has_ideology = ideology:ideology_miguelist_2 } }
has_paternalist_ideology = { OR = { has_ideology = ideology:ideology_paternalistic has_ideology = ideology:ideology_magnatial has_ideology = ideology:ideology_moderantist ig_has_carlist_ideology = yes has_ideology = ideology:ideology_scholar_paternalistic has_ideology = ideology:ideology_junker_paternalistic has_ideology = ideology:ideology_papal_paternalistic has_ideology = ideology:ideology_japan_paternalistic } }
has_hierarchic_ideology = { OR = { has_ideology = ideology:ideology_hierarchic has_ideology = ideology:ideology_japan_hierarchic has_ideology = ideology:ideology_japan_hierarchic_2 } }
has_patriarchal_ideology = { OR = { has_ideology = ideology:ideology_patriarchal has_ideology = ideology:ideology_russian_patriarchal } }
interest_group_has_socialist_ideology = { leader = { has_socialist_ideology = yes } }
interest_group_has_progressive_ideology = { leader = { has_progressive_ideology = yes } }
interest_group_has_liberal_ideology = { leader = { has_liberal_ideology = yes } }
country_has_monarchy_law = { OR = { has_law = law_type:law_monarchy has_law = law_type:law_social_monarchy } }
ig_has_carlist_ideology = { OR = { has_ideology = ideology:ideology_carlist_ig has_ideology = ideology:ideology_carlist_ig_2 } }
"""


@cache
def parties():
    """{party: (available, join_weight, technologies)} as the game reads them: the mod's file over vanilla's."""
    out = {}
    for key, body in state().get_data("Parties").items():
        body = _plain(body)
        name = key.removesuffix("_party")
        if name != "revolutionary":
            techs = _plain(body.get("unlocking_technologies", ("=", [])))
            out[name] = [_from_snapshot(_plain(body["available_for_interest_group"])), None, techs]
    for path in sorted((ROOT / "common" / "parties").glob("*.txt")):
        for key, _, body in parse(path.read_text(encoding="utf-8-sig")):
            name = re.sub(r"^\w+:", "", key).removesuffix("_party")
            for field, _, value in body:
                if field == "join_weight":
                    out[name][1] = value
                elif field == "available_for_interest_group":
                    out[name][0] = value
    return out


class Group:
    def __init__(self, country, kind, ideologies, leader, clout):
        self.country, self.kind, self.leader, self.clout = country, kind, leader, clout
        self.ideologies = [*ideologies, *([leader] if leader else [])]
        self.party = None
        self.variables = {}

    @property
    def powerful(self):
        return self.clout >= 0.2

    @property
    def marginal(self):
        return self.clout < 0.05


class Country:
    def __init__(self, tag, laws, groups, *, franchise=True, year=1836, techs=(), cultures=(), traits=(), regions=(), flags=()):
        """`groups` is {kind: (ideologies, leader's ideology or None, clout)}; `flags` are country variables and
        scripted triggers taken as true, and `techs` None stands for every technology."""
        self.tag, self.franchise, self.year = tag, franchise, year
        self.techs = None if techs is None else set(techs)
        self.cultures, self.traits, self.regions, self.flags = set(cultures), set(traits), set(regions), set(flags)
        self.laws = set(laws)
        self.groups = {kind: Group(self, kind, *rest) for kind, rest in groups.items()}

    def members(self, party):
        return [g for g in self.groups.values() if g.party == party]


class Reader:
    """Evaluates one group's look at one party."""

    unknown: Counter = Counter()

    def __init__(self, group, party, number):
        self.group, self.number = group, number
        self.founding = not [g for g in group.country.members(party) if g is not group]

    def all(self, block, scope):
        """Every trigger in `block` holds, trigger_if chains included."""
        taken = False
        for key, op, value in block:
            if key == "trigger_if" or key == "trigger_else_if" or key == "trigger_else":
                taken = taken and key != "trigger_if"
                if not taken and (key == "trigger_else" or self.limit(value, scope)):
                    taken = True
                    if not self.all([v for v in value if v[0] != "limit"], scope):
                        return False
            elif not self.one(key, op, value, scope):
                return False
        return True

    def limit(self, block, scope):
        return all(self.all(value, scope) for key, _, value in block if key == "limit")

    def one(self, key, op, value, scope):
        country = self.group.country
        if key == "OR":
            return any(self.one(*entry, scope) for entry in value)
        if key in ("NOT", "NOR"):
            return not any(self.one(*entry, scope) for entry in value)
        if key == "NAND":
            return not self.all(value, scope)
        if key in ("AND", "hidden_trigger", "custom_tooltip"):
            return self.all([v for v in value if v[0] != "text"], scope)
        if key == "always":
            return value == "yes"
        if key == "exists":
            return value.startswith("owner.py:") and bool(country.members(value[9:].removesuffix("_party")))
        # Scope changes
        if key == "owner":
            return self.all(value, country)
        if key in ("leader", "ruler"):
            if key == "ruler" or not isinstance(scope, Group) or not scope.leader:
                return False
            return self.all(value, ("leader", scope))
        if key.startswith("ig:"):
            found = country.groups.get(key[3:].removeprefix("ig_"))
            return bool(found) and self.all(value, found)
        if key.startswith("py:") or key.startswith("owner.py:"):
            name = key.split("py:")[1].removesuffix("_party")
            return bool(country.members(name)) and self.all(value, ("party", name))
        if key == "party":
            return bool(scope.party) and self.all(value, ("party", scope.party))
        if key == "any_interest_group":
            return any(self.all(value, g) for g in country.groups.values())
        if key == "any_member":
            return any(self.all(value, g) for g in country.members(scope[1]))
        if key == "any_primary_culture":
            wanted = [v for k, _, v in value if k == "has_discrimination_trait"]
            return bool(country.traits & set(wanted))
        if key.startswith("c:"):
            return country.tag == key[2:]
        if key == "scope:founding_party":
            return (value == "yes") == self.founding
        if key == "scope:number":
            return self.compare(self.number, op, value)
        # Country
        if key in ("has_law", "has_law_or_variant"):
            law = value.removeprefix("law_type:")
            return any(law == held or (key == "has_law_or_variant" and law == law_parent(held)) for held in country.laws)
        if key == "country_has_voting_franchise":
            return country.franchise == (value == "yes")
        if key == "has_technology_researched":
            return country.techs is None or value in country.techs
        if key == "country_has_primary_culture":
            return value.removeprefix("cu:") in country.cultures
        if key == "is_in_geographic_region":
            return value.removeprefix("geographic_region_") in country.regions
        if key == "year":
            return self.compare(country.year, op, value)
        if key == "has_variable" and isinstance(scope, Group):
            return value in scope.variables
        if key in ("has_variable", "has_modifier", "has_journal_entry"):
            return value in country.flags
        # Group, party or leader
        if key == "has_ideology" and value:
            ideology = value.removeprefix("ideology:ideology_")
            return ideology == scope[1].leader if isinstance(scope, tuple) else ideology in scope.ideologies
        if key in ("law_stance", "law_enactment_stance"):
            return self.stance(value, scope)
        if key == "is_interest_group_type":
            return scope.kind == value.removeprefix("ig_")
        if key == "is_powerful":
            return scope.powerful == (value == "yes")
        if key == "ig_counts_as_marginal":
            return scope.marginal == (value == "yes")
        if key == "ig_clout":
            return self.compare(scope.clout, op, value)
        if key == "party_has_members":
            return bool(country.members(scope[1])) == (value == "yes")
        if key == "is_party_type":
            return scope[1] == value.removesuffix("_party")
        if key == "is_member_of_party":
            return scope.party == value.split("py:")[1].removesuffix("_party")
        if key in ("ig_is_member_of_dominant_party", "is_subject"):
            return False
        if key in country.flags:
            return value == "yes"
        found = scripted("scripted_triggers").get(key)
        if found is not None:
            return self.all(found, scope) == (value == "yes")
        number = self.number_of(key, scope)
        if number is not None:
            return self.compare(number, op, value)
        Reader.unknown[key] += 1
        return False

    def stance(self, block, scope):
        fields = {k: (op, v) for k, op, v in block}
        law = fields["law"][1].removeprefix("law_type:")
        holder = [scope[1].leader] if isinstance(scope, tuple) else scope.ideologies
        op, step = fields["value"]
        return self.compare(stance(holder, law), op, STEPS[step])

    def compare(self, left, op, right):
        right = float(right)
        return {"=": left == right, "?=": left == right, "<": left < right, ">": left > right, "<=": left <= right,
                ">=": left >= right, "!=": left != right}[op]

    def number_of(self, word, scope):
        """A number, a script value or None."""
        if isinstance(word, list):
            return self.value(word, scope, 0.0)
        if re.fullmatch(r"-?[\d.]+", word):
            return float(word)
        if word == "scope:number":
            return float(self.number)
        if word == "ig_clout" and isinstance(scope, Group):
            return scope.clout
        if word.startswith(("var:", "local_var:")):
            return float(self.group.variables.get(word.split(":")[1], 0))
        if word.startswith("scope:te_party_views_country."):
            return self.number_of(word.split(".")[1], self.group.country)
        found = scripted("script_values").get(word)
        return None if found is None else self.number_of(found, scope)

    def value(self, block, scope, total, lines=None):
        """A script value block. `lines` collects (desc, change) for the top level."""
        taken = False
        for key, _, body in block:
            before = total
            if key in ("desc", "limit"):
                continue
            if key in ("if", "else_if", "else"):
                taken = taken and key != "if"
                if not taken and (key == "else" or self.limit(body, scope)):
                    taken = True
                    total = self.value(body, scope, total, lines)
                continue
            number = self.number_of(body, scope)
            if number is None:
                Reader.unknown[str(body)] += 1
                number = 0.0
            if key == "value":
                total = number
            elif key == "add":
                total += number
            elif key == "subtract":
                total -= number
            elif key == "multiply":
                total *= number
            elif key == "divide":
                total /= number
            elif key == "min":
                total = max(total, number)
            elif key == "max":
                total = min(total, number)
            else:
                Reader.unknown[key] += 1
            if lines is not None:
                desc = next((v for k, _, v in body if k == "desc"), key) if isinstance(body, list) else key
                lines.append((desc, total - before))
        return total


def read_views(country, issue=None):
    """What te_party_views_group leaves on each group, with `issue` as the issue of the day."""
    from scripts.generators.gen_party_views import ISSUES, PLATFORMS

    if issue:
        country.flags.add(f"te_party_issue_{issue}")
    for group in country.groups.values():
        reader = Reader(group, "", 0)

        def number(name, scope, reader=reader):
            return reader.number_of(name, scope)

        group.variables = {}
        for name in ISSUES:
            total = number(f"te_party_on_{name}", group) * number("te_party_views_group_weight", group)
            if group.leader:
                total += number(f"te_party_on_{name}", ("leader", group)) * number("te_party_views_leader_weight", group)
            group.variables[f"te_pv_{name}"] = total
        fits = {f"te_party_fit_{party}": number(f"te_party_fit_{party}_value", group) for party in PLATFORMS}
        if issue:
            fits["te_party_day"] = (number(f"te_party_on_{issue}", group) * number("te_party_issue_weight", group)
                                    * number("te_party_views_reach", country))
        group.variables = {name: value for name, value in fits.items() if value}


def without_views(weight):
    """A join_weight without the lines this system adds."""
    def ours(entry):
        return any(desc in repr(entry) for desc in VIEW_DESCS)
    return [entry for entry in weight if not ours(entry)]


def score(group, party, number, *, plain=False, lines=None):
    """The group's affiliation with the party, or None when the party is closed to it."""
    available, weight, techs = parties()[party]
    if group.country.techs is not None and set(techs) - group.country.techs:
        return None
    reader = Reader(group, party, number)
    if not reader.all(available, group):
        return None
    return reader.value(without_views(weight) if plain else weight, group, 0.0, lines)


def settle(country, *, plain=False, issue=None):
    """Puts every group in the party it likes best, by clout, until nobody moves. Returns {kind: party or None}."""
    read_views(country, issue)
    order = sorted(country.groups.values(), key=lambda g: -g.clout)
    for g in order:
        g.party = None
    for _ in range(8):
        moved = False
        for g in order:
            if g.marginal:
                continue
            best, where = MIN_TO_JOIN, None
            for party in parties():
                ahead = sum(1 for o in country.members(party) if o is not g and (o.clout > g.clout or not g.party))
                got = score(g, party, ahead, plain=plain)
                if got is not None and (got > best or (got == best and where is None)):
                    best, where = got, party
            if where != g.party:
                g.party, moved = where, True
        if not moved:
            break
    return {kind: g.party for kind, g in country.groups.items()}


def split(group):
    """What te_party_split_group makes of a settled group: (the party its members help, momentum), or None."""
    from scripts.generators.gen_party_views import ISSUES, PLATFORMS

    if not group.party or not group.leader:
        return None
    reader, kept = Reader(group, "", 0), group.variables
    number = reader.number_of
    if group.clout < number("te_party_split_least_clout", group):
        return None

    def fits(views_held):
        group.variables = {f"te_pv_{issue}": view for issue, view in views_held.items()}
        return {party: number(f"te_party_fit_{party}_value", group) for party in PLATFORMS}

    group_on = {issue: number(f"te_party_on_{issue}", group) for issue in ISSUES}
    leader_on = {issue: number(f"te_party_on_{issue}", ("leader", group)) for issue in ISSUES}
    full = fits({i: group_on[i] * number("te_party_views_group_weight", group)
                 + leader_on[i] * number("te_party_views_leader_weight", group) for i in ISSUES})
    members = fits({i: (group_on[i] - leader_on[i] or group_on[i]) * number("te_party_split_members_weight", group) for i in ISSUES})
    gains = {party: members[party] - members[group.party] for party in PLATFORMS
             if group.country.members(party) and full[party] <= full[group.party]}
    best = max(gains, key=gains.get)
    group.variables = {"te_ps_gain": gains[best]}
    push = number("te_party_split_momentum", group)
    group.variables = kept
    return (best, push) if gains[best] > 0 and push >= number("te_party_split_least_momentum", group) else None


# The groups' own ideologies as vanilla starts them, and as they stand once the modern technologies have changed them.
OLD = {
    "armed_forces": ("jingoist", "loyalist", "militarist"),
    "devout": ("pious", "moralist", "patriarchal"),
    "industrialists": ("plutocratic", "laissez_faire", "individualist"),
    "intelligentsia": ("liberal", "anti_clerical", "constitutionalist", "anti_slavery"),
    "landowners": ("paternalistic", "hierarchic", "patriarchal"),
    "petty_bourgeoisie": ("reactionary", "meritocratic", "patriotic"),
    "rural_folk": ("agrarian", "particularist", "isolationist"),
    "trade_unions": ("egalitarian", "populist", "proletarian", "anti_slavery"),
}
NEW = {**OLD,
       "devout": ("corporatist", "moralist", "patriarchal"),
       "intelligentsia": ("liberal_modern", "anti_clerical", "constitutionalist", "anti_slavery", "multicultural"),
       "trade_unions": ("egalitarian_modern", "populist", "proletarian", "anti_slavery")}

# Clout by group in the modern countries, for want of a figure for each.
MODERN_CLOUT = {"armed_forces": .06, "devout": .07, "industrialists": .15, "intelligentsia": .2, "landowners": .06,
                "petty_bourgeoisie": .18, "rural_folk": .08, "trade_unions": .2}
# The four that start with First Past the Post, and their two largest parties.
TWO_PARTY = {"USA": ("conservative", "liberal"), "GBR": ("conservative", "socialist"), "CAN": ("liberal", "conservative"), "BHT": ("conservative", "liberal")}
MODERN = ROOT / "companions" / "modern_start_2026"


@cache
def _modern_tools():
    sys.path.insert(0, str(MODERN / "tools"))
    import build_nations
    import build_parties
    return build_nations, build_parties


@cache
def modern_countries():
    """{tag: (Country, {group: the party the 2026 table gives it})} for the democracies in the table."""
    nations, tool = _modern_tools()
    leaders = {}
    for path in sorted((MODERN / "data" / "leaders").glob("*.csv")):
        with open(path, encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                if row["interest_group"] and ({"ruler", "ig_leader", "general", "admiral"} & set(row["roles"].split(";"))):
                    key = row["tag"], row["interest_group"]
                    if "ig_leader" in row["roles"] or key not in leaders:
                        leaders[key] = row["ideology"]
    out = {}
    for tag in dict.fromkeys(row["tag"] for row in tool.table()):
        laws = {f"law_{law.removeprefix('law_')}" for law in nations.nation_laws(tool.nations()[tag]).values()}
        if not laws & {"law_universal_suffrage", "law_census_voting", "law_wealth_voting"}:
            continue
        homes = {g: row["party"] for row in tool.table() if row["tag"] == tag for g in row["groups"].split(";") if g}
        groups = {g: (NEW[g], leaders.get((tag, g), "moderate"), MODERN_CLOUT[g]) for g in GROUPS}
        flags = ("te_fptp_in_force", "te_fptp_two_majors", *(f"te_fptp_major_{p}_party" for p in TWO_PARTY[tag])) if tag in TWO_PARTY else ()
        country = Country(tag, laws, groups, techs=nations.nation_techs(tool.nations()[tag]), year=2026, flags=flags)
        out[tag] = country, homes, {g for t, g in leaders if t == tag}
    return out


def report_modern(plain):
    total = right = led = led_right = alone = 0
    for tag, (country, homes, known) in modern_countries().items():
        found = settle(country, plain=plain)
        wrong = []
        for group, home in homes.items():
            total += 1
            right += found[group] == home
            alone += found[group] is None
            if group in known:
                led += 1
                led_right += found[group] == home
            if found[group] != home:
                wrong.append(f"{group}{'*' if group in known else ''} ({country.groups[group].leader}) {found[group]} not {home}")
        print(f"{tag}: {len(homes) - len(wrong)}/{len(homes)}  " + "; ".join(wrong))
    print(f"\n{right} of {total} groups in their party of 2026, {alone} in none; of the {led} with a leader in the table (*), {led_right}")


# A modern democracy's laws, for `leaders`.
MODERN_LAWS = tuple(f"law_{law}" for law in (
    "universal_suffrage parliamentary_republic interventionism freedom_of_conscience cultural_exclusion womens_suffrage protected_speech "
    "public_schools public_health_insurance old_age_pension graduated_taxation free_trade worker_protections slavery_banned "
    "dedicated_police guaranteed_liberties no_colonial_affairs commercialized_agriculture ministry_of_the_environment").split())
LEADERS = ("moderate", "reformer", "liberal_leader", "market_liberal", "radical", "ethno_nationalist", "traditionalist", "environmentalists",
           "multicultural", "humanitarian", "protectionist", "state_socialist", "optimist_transhumanist", "feminist", "theocrat",
           "jingoist_leader", "authoritarian")


def modern_party(kind, ideology, *, plain=False, issue=None):
    """The party of one group of a modern democracy under a leader of `ideology`, every other leader a moderate."""
    groups = {g: (NEW[g], ideology if g == kind else "moderate", MODERN_CLOUT[g]) for g in GROUPS}
    return settle(Country("XXX", MODERN_LAWS, groups, techs=None, year=2026), plain=plain, issue=issue)[kind]


def report_leaders(kinds):
    runs = ({"plain": True}, {}, {"issue": "migration"}, {"issue": "environment"}, {"issue": "minorities"})
    print(f"{'group':18}{'leader':24}" + "".join(h.ljust(14) for h in ("before", "after", "migration", "environment", "minorities")))
    for kind in kinds or GROUPS:
        for ideology in LEADERS:
            print(f"{kind:18}{ideology:24}" + "".join(str(modern_party(kind, ideology, **run)).ljust(14) for run in runs))


def report_splits():
    for tag, (country, _, _) in modern_countries().items():
        settle(country)
        found = {group: split(group) for group in country.groups.values()}
        print(f"{tag}: " + ("; ".join(f"{g.kind} ({g.leader}, {g.party}) lends {s[0]} {s[1]:.2f}" for g, s in found.items() if s) or "none"))


def ties():
    """[(points to spare, tag, group, the party that pulls hardest)], least first, with every group of 2026 in its party. Below zero
    the group would leave. Without the groups whose party the base game closes to them, which the start's own files open."""
    tie, found = _modern_tools()[1].TIE, []
    for tag, (country, homes, _) in modern_countries().items():
        settle(country)
        for kind, group in country.groups.items():
            group.party = homes.get(kind)
        for kind, home in homes.items():
            group, scores = country.groups[kind], {}
            for party in parties():
                ahead = sum(1 for other in country.members(party) if other is not group and other.clout > group.clout)
                scores[party] = score(group, party, ahead)
            own = scores.pop(home)
            if own is not None:
                pull, rival = max((value, party) for party, value in scores.items() if value is not None)
                found.append((own + tie - pull, tag, kind, rival))
    return sorted(found)


def report_ties():
    for spare, tag, kind, rival in ties():
        print(f"{tag} {kind}: {spare:g} to spare against {rival}")


def report_lines(tag, kind):
    country = modern_countries()[tag][0]
    settle(country)
    group = country.groups[kind]
    for party in parties():
        lines = []
        ahead = sum(1 for other in country.members(party) if other is not group and other.clout > group.clout)
        total = score(group, party, ahead, lines=lines)
        print(f"{party}: " + ("closed" if total is None else f"{total:g}  " + ", ".join(f"{d} {c:+g}" for d, c in lines if c)))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("report", choices=("leaders", "modern", "splits", "ties", "explain"))
    parser.add_argument("what", nargs="*")
    parser.add_argument("--without", action="store_true", help="modern: leave the parties' positions out")
    args = parser.parse_args(argv)
    if args.report == "leaders":
        report_leaders(args.what)
    elif args.report == "modern":
        report_modern(args.without)
    elif args.report == "splits":
        report_splits()
    elif args.report == "ties":
        report_ties()
    else:
        report_lines(*args.what)
    if Reader.unknown:
        print("\nRead as false or 0:", ", ".join(sorted(Reader.unknown)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
