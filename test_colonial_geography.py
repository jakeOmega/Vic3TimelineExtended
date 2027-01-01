# -*- coding: utf-8 -*-
"""The colony test's geography: the separation cache and its sea crossings.

A colony is separated from its ruler (UN Resolution 1541, Principle IV): not
joined to our capital over land through states we own, a strait joining two
states only when both are homelands of our primary cultures
(docs/superpowers/archive/specs/2026-10-24-colonial-criteria-and-independence-wars-design.md
§ 1.4). The engine's answer is cached monthly by a ring fill
(common/scripted_effects/colonial_geography_effects.txt), whose tests and
strait list live in common/scripted_triggers/colonial_geography_triggers.txt.

Pinned here: the strait list matches the map's sea crossings, the fill gives
the same answer whether or not the engine's neighbour iterator crosses a
strait (unverified in game), the cache is refreshed monthly and at game
start, and only the Continental Union HQ still reads the old macro-region
test.

Since 2026-12-04 (the owner's play-test note: "Italy loses Corsica, Balearic
Islands ... Arabia loses Morocco when one state blocks full land
connection") the fill also joins a near island (no land neighbour, in the
capital's strategic region, on a Sea Node with our joined land, one hop) and a
state with one other country's state in the way. The model below makes both,
from the map's strategic regions and the Sea Nodes the power grids' table
reads (scripts/generators/grid_sea_borders.json), and the cases include the
owner's three and the states the owner's 2020 save marked separated.
"""

import json
import os
import re
import sys
import unittest

from je_test_helpers import entry_text, old_block

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REPO, "scripts", "generators"))
import gen_grid_sea_reach  # noqa: E402


def _raw(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as f:
        return f.read()


def _read(*parts):
    return re.sub(r"#[^\n]*", "", _raw(*parts))


def _close(text, open_brace):
    depth = 0
    for i in range(open_brace, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    raise AssertionError("unclosed block")


def _block(text, name, start=0):
    m = re.compile(r"(?<![\w.:$])" + re.escape(name) + r"\s*=\s*\{").search(text, start)
    if m is None:
        raise AssertionError(f"{name} not found")
    return text[m.end():_close(text, m.end() - 1)]


ADJACENCY = json.loads(_raw("scripts", "analysis", "demographics_state_adjacency.json"))
LAND = ADJACENCY["land"]
STRAIT_PAIRS = {frozenset((a, b)) for a, bs in ADJACENCY["strait"].items() for b in bs}
GEO_TRIGGERS = _read("common", "scripted_triggers", "colonial_geography_triggers.txt")
GEO_EFFECTS = _read("common", "scripted_effects", "colonial_geography_effects.txt")
GEO_ON_ACTIONS = _read("common", "on_actions", "colonial_geography_on_actions.txt")
TRIGGERS = _read("common", "scripted_triggers", "colonial_empire_triggers.txt")


def _strategic_regions():
    """State region -> strategic region: vanilla's, with the mod's REPLACEs."""
    with open(os.path.join(REPO, "vanilla_parsed", "common", "strategic_regions.json"), encoding="utf-8") as f:
        vanilla = json.load(f)
    region_of = {}
    for name, value in vanilla.items():
        if isinstance(value, list) and isinstance(value[1], dict) and "states" in value[1]:
            for state in value[1]["states"][1]:
                region_of[state] = name
    mod = _raw("common", "strategic_regions", "zzz_modified_strategic_regions.txt")
    for m in re.finditer(r"REPLACE:(region_\w+)\s*=\s*\{.*?states\s*=\s*\{([^}]*)\}", mod, re.S):
        for state in m.group(2).split():
            region_of[state] = m.group(1)
    return region_of


def _sea_neighbours():
    """State region -> the coastal regions sharing a Sea Node with it (every_sea_node_adjacent_state)."""
    region_seas, _ = gen_grid_sea_reach.sea_map(gen_grid_sea_reach.ROOT)
    on_sea = {}
    for region, seas in region_seas.items():
        for sea in seas:
            on_sea.setdefault(sea, set()).add(region)
    return {r: {x for s in seas for x in on_sea[s] if x != r} for r, seas in region_seas.items()}


REGION_OF = _strategic_regions()
SEA = _sea_neighbours()

# Closeness (CLOSENESS in colonial_geography_triggers.txt), from the vanilla
# snapshot: each culture's heritage and language and their groups. The model
# reads a state's homeland cultures for its people over a tenth (the script
# reads the people), close enough on the 1836 map.
_CULTURES = json.loads(_raw("vanilla_parsed", "common", "cultures.json"))
_TRAITS = json.loads(_raw("vanilla_parsed", "common", "discrimination_traits.json"))
HOMELANDS = {s: set(v.get("homelands", ())) for s, v in
             json.loads(_raw("vanilla_parsed", "history", "states.json"))["00_states.txt"].items()}


def _culture_traits(culture):
    body = _CULTURES[culture][1]
    return body["heritage"][1], body["language"][1]


def _trait_group(trait):
    return _TRAITS[trait][1].get("trait_group", [None, None])[1]


def _closeness(culture, primaries):
    """2 close (a heritage or a language shared with a primary culture), 1 related
    (a heritage group or a language group), 0 distant."""
    heritage, language = _culture_traits(culture)
    ours = [_culture_traits(p) for p in primaries]
    if heritage in {h for h, _ in ours} or language in {lang for _, lang in ours}:
        return 2
    heritage_groups = {_trait_group(h) for h, _ in ours} - {None}
    language_groups = {_trait_group(lang) for _, lang in ours} - {None}
    if _trait_group(heritage) in heritage_groups or _trait_group(language) in language_groups:
        return 1
    return 0


def _tiers(states, primaries):
    """ce_fill_set_tier: each state's least close culture."""
    return {s: min((_closeness(c, primaries) for c in HOMELANDS.get(s, ()) if c in _CULTURES), default=0)
            for s in states}


def _fill(owned, capital, homelands, iterator_crosses_straits, near_rules=True, reverse=False, bloc=frozenset(),
          tiers=1):
    """The script's fill (ce_refresh_separation), in Python. Returns the separated states.

    near_rules=False is the fill before 2026-12-04 (the land rings alone); reverse
    walks the states in the other order, since the engine's order is unknown.
    bloc is the states our bloc owns (ce_fill_every_bloc_member: our direct
    subjects, and our overlord and its other direct subjects): the rings walk
    them with ours, and a joined one counts as joined land (ce_fill_joined);
    only our own states are separated, and only ours take the near tests.
    tiers is each state's closeness (ce_fill_tier: a dict, or one number for
    every state): 0 distant, an island only in the capital's region and no
    state in the way; 1 related, an island in any region and one state; 2
    close, an island past another and two states. The rings themselves are
    a front in the script (ce_fill_rings) and in-order sweeps here: both join
    the same states."""
    def tier(state):
        return tiers.get(state, 0) if isinstance(tiers, dict) else tiers

    def neighbours(state):
        found = set(LAND.get(state, ()))
        if iterator_crosses_straits:
            found |= strait_partners(state)
        return found

    def strait_partners(state):
        return {s for pair in STRAIT_PAIRS if state in pair for s in pair if s != state}

    def crossing(a, b):
        return frozenset((a, b)) in STRAIT_PAIRS

    walked = set(owned) | set(bloc)

    def walk(states):
        return sorted(states - linked, reverse=reverse)

    def joined(state):
        return state in walked and state in linked

    linked = {capital}
    sea_linked = set()  # ce_sea_linked
    grew = True
    while grew:
        grew = False
        # 2a. The land rings, through our bloc's states (ce_fill_ring_states).
        ring = True
        while ring:
            ring = False
            for x in walk(walked):
                link = False
                for n in neighbours(x):
                    if not joined(n):
                        continue
                    # ce_fill_land_link: a crossing the iterator returns joins only two homelands.
                    if crossing(n, x) and not (n in homelands and x in homelands):
                        continue
                    link = True
                # ce_fill_homeland_strait: the fill's own crossing between two homelands of ours.
                if not link and x in homelands:
                    link = any(p in owned and p in linked and p in homelands for p in strait_partners(x))
                if link:
                    linked.add(x)
                    ring = True
        if not near_rules:
            break
        # 2c. ce_fill_near_island: no land neighbour, one Sea Node from a joined
        # state that is not itself an island this test joined (a close people's may
        # be), and for a distant people the capital's region.
        for x in walk(set(owned)):
            if ((tier(x) >= 1 or REGION_OF.get(x) == REGION_OF.get(capital))
                    and all(crossing(n, x) for n in neighbours(x))
                    and any(joined(s) and (s not in sea_linked or tier(x) >= 2) for s in SEA.get(x, ()))):
                linked.add(x)
                sea_linked.add(x)
                grew = True
        # 2c. ce_fill_states_in_the_way: a land border with a state not ours that
        # borders a joined state by land (related or close), or past a second
        # state not ours (close).
        def reaches(state, hops):
            return any(joined(n) and not crossing(n, state) for n in neighbours(state)) or (
                hops > 1 and any(g not in owned and not crossing(g, state) and reaches(g, hops - 1)
                                 for g in neighbours(state)))
        for x in walk(set(owned)):
            if tier(x) >= 1 and any(g not in owned and not crossing(g, x) and reaches(g, tier(x))
                                    for g in neighbours(x)):
                linked.add(x)
                grew = True
    return set(owned) - linked


class StraitListTests(unittest.TestCase):
    def test_endpoints_match_the_map(self):
        listed = set(re.findall(r"state_region = s:(STATE_\w+)", _block(GEO_TRIGGERS, "ce_is_strait_endpoint")))
        self.assertEqual(listed, {s for pair in STRAIT_PAIRS for s in pair})

    def test_pairs_match_the_map_in_both_directions(self):
        # ce_strait_pair_with_other is the list against scope:ce_strait_other;
        # the gap test reads it against scope:ce_gap_state.
        self.assertEqual(" ".join(_block(GEO_TRIGGERS, "ce_strait_pair_with_other").split()),
                         "ce_strait_pair_with = { OTHER = ce_strait_other }")
        body = _block(GEO_TRIGGERS, "ce_strait_pair_with", GEO_TRIGGERS.index("\nce_strait_pair_with = {"))
        found = re.findall(r"AND = \{ state_region = s:(STATE_\w+) scope:\$OTHER\$ = \{ state_region = s:(STATE_\w+) \} \}",
                           body)
        directed = set(found)
        self.assertEqual(len(found), len(directed), "a crossing is listed twice")
        self.assertEqual({frozenset(p) for p in directed}, STRAIT_PAIRS)
        for a, b in directed:
            with self.subTest(pair=(a, b)):
                self.assertIn((b, a), directed)

    def test_no_crossing_is_also_a_land_border(self):
        # ce_fill_land_link refuses a crossing between two non-homelands; a pair that
        # is also a land border would lose its land link too.
        for pair in STRAIT_PAIRS:
            a, b = sorted(pair)
            with self.subTest(pair=(a, b)):
                self.assertNotIn(b, LAND.get(a, ()))
                self.assertNotIn(a, LAND.get(b, ()))


ITALY_HOME = {"STATE_PIEDMONT", "STATE_LOMBARDY", "STATE_VENETIA", "STATE_EMILIA", "STATE_ROMAGNA", "STATE_TUSCANY",
              "STATE_UMBRIA", "STATE_LAZIO", "STATE_ABRUZZO", "STATE_CAMPANIA", "STATE_APULIA", "STATE_CALABRIA",
              "STATE_SICILY", "STATE_SARDINIA"}
ARABIA_HOME = {"STATE_NEJD", "STATE_HAIL", "STATE_HEDJAZ"}
# Arabia in the owner's 2020 save, before it released Algeria and Morocco
# (logothesion of the romans_2020_03_16.v3: the five carried ce_separated
# naming Arabia; Constantine, between Algiers and Tunisia, was another
# country's).
ARABIA_2020 = ARABIA_HOME | {"STATE_TRANSJORDAN", "STATE_PALESTINE", "STATE_SINAI", "STATE_LOWER_EGYPT", "STATE_MATRUH",
                             "STATE_LIBYA", "STATE_TRIPOLI", "STATE_TUNISIA", "STATE_ALGIERS", "STATE_ORAN",
                             "STATE_INNER_MOROCCO", "STATE_FEZ", "STATE_MARRAKECH"}
ARABIA_2020_CUT_OFF = {"STATE_ALGIERS", "STATE_ORAN", "STATE_INNER_MOROCCO", "STATE_FEZ", "STATE_MARRAKECH"}
BRITAIN_HOME = {"STATE_HOME_COUNTIES", "STATE_EAST_ANGLIA", "STATE_MIDLANDS", "STATE_WEST_COUNTRY", "STATE_LANCASHIRE",
                "STATE_YORKSHIRE", "STATE_LOWLANDS", "STATE_HIGHLANDS", "STATE_WALES"}
ARABIA_CULTURES = {"bedouin", "mashriqi", "misri", "yemenite"}  # Arabia's in 1836
FRANCE_SOUTH = {"STATE_ILE_DE_FRANCE", "STATE_ORLEANS", "STATE_BURGUNDY", "STATE_RHONE", "STATE_PROVENCE",
                "STATE_CHAMPAGNE", "STATE_AUVERGNE_LIMOUSIN", "STATE_LANGUEDOC"}
BRITAIN_FAR = {"STATE_MALTA", "STATE_CYPRUS", "STATE_LOWER_EGYPT", "STATE_SINAI", "STATE_CAPE_COLONY", "STATE_CEYLON",
               "STATE_MADRAS", "STATE_JAMAICA", "STATE_GUAYANA"}


class FillModelTests(unittest.TestCase):
    """The rule's verdicts, and that they hold whichever way the iterator works."""

    # name: (owned, capital, homelands, separated now, separated before 2026-12-04,
    # our primary cultures, for each state's closeness)
    CASES = {
        # Spain with the Rif: Gibraltar does not carry the fill into Morocco, by
        # the strait or as one state in the way, and the Rif is in another region.
        "spain": ({"STATE_NEW_CASTILE", "STATE_UPPER_ANDALUSIA", "STATE_LOWER_ANDALUSIA", "STATE_MURCIA",
                   "STATE_AL_RIF", "STATE_FEZ"},
                  "STATE_NEW_CASTILE",
                  {"STATE_NEW_CASTILE", "STATE_UPPER_ANDALUSIA", "STATE_LOWER_ANDALUSIA", "STATE_MURCIA"},
                  {"STATE_AL_RIF", "STATE_FEZ"},
                  {"STATE_AL_RIF", "STATE_FEZ"},
                  {"spanish"}),
        # Japan with Korea, Ryukyu and Sakhalin: Kyushu, Shikoku and Hokkaido are
        # reached across their straits. Ryukyu and Sakhalin are near islands of the
        # capital's region (north-east Asia) since 2026-12-04; Korea has land
        # neighbours and no Japanese land a state or two away, so it stays apart.
        "japan": ({"STATE_KANTO", "STATE_TOHOKU", "STATE_HOKUSHINETSU", "STATE_TOKAI", "STATE_KANSAI", "STATE_KYOTO",
                   "STATE_CHUGOKU", "STATE_SHIKOKU", "STATE_KYUSHU", "STATE_HOKKAIDO", "STATE_RYUKYU_ISLANDS",
                   "STATE_SAKHALIN", "STATE_SEOUL", "STATE_BUSAN"},
                  "STATE_KANTO",
                  {"STATE_KANTO", "STATE_TOHOKU", "STATE_HOKUSHINETSU", "STATE_TOKAI", "STATE_KANSAI", "STATE_KYOTO",
                   "STATE_CHUGOKU", "STATE_SHIKOKU", "STATE_KYUSHU", "STATE_HOKKAIDO"},
                  {"STATE_SEOUL", "STATE_BUSAN"},
                  {"STATE_RYUKYU_ISLANDS", "STATE_SAKHALIN", "STATE_SEOUL", "STATE_BUSAN"},
                  {"japanese"}),
        # Denmark from Zealand: Jutland and Scania across their straits; Iceland
        # apart (its Sea Nodes touch Greenland and northern Norway only, so even
        # a close people's island rule does not reach it).
        "denmark": ({"STATE_ZEALAND", "STATE_JUTLAND", "STATE_SCHLESWIG_HOLSTEIN", "STATE_ICELAND"},
                    "STATE_ZEALAND",
                    {"STATE_ZEALAND", "STATE_JUTLAND", "STATE_SCHLESWIG_HOLSTEIN"},
                    {"STATE_ICELAND"},
                    {"STATE_ICELAND"},
                    {"danish"}),
        # Britain with Ireland: the North Channel joins Ulster only if it were a
        # homeland; Ireland's states have land neighbours, so none is a near island.
        "britain": (BRITAIN_HOME | {"STATE_ULSTER", "STATE_LEINSTER", "STATE_MUNSTER", "STATE_CONNAUGHT", "STATE_MALTA"},
                    "STATE_HOME_COUNTIES",
                    BRITAIN_HOME,
                    {"STATE_ULSTER", "STATE_LEINSTER", "STATE_MUNSTER", "STATE_CONNAUGHT", "STATE_MALTA"},
                    {"STATE_ULSTER", "STATE_LEINSTER", "STATE_MUNSTER", "STATE_CONNAUGHT", "STATE_MALTA"},
                    {"british", "scottish"}),
        # Britain's far colonies stay colonies: none shares a Sea Node with British
        # land, and none has a state or two between it and Britain.
        "britain_far": (BRITAIN_HOME | BRITAIN_FAR, "STATE_HOME_COUNTIES", BRITAIN_HOME, BRITAIN_FAR, BRITAIN_FAR,
                        {"british", "scottish"}),
        # The Ottomans across the Bosporus: Anatolia and the Levant stay
        # contiguous. Crete is a near island of the capital's region (the
        # Balkans); Cyprus is in the Near East's, and its Greeks are distant from
        # Turks, so it stays apart.
        "ottomans": ({"STATE_EASTERN_THRACE", "STATE_HUDAVENDIGAR", "STATE_CRETE", "STATE_CYPRUS"},
                     "STATE_EASTERN_THRACE",
                     {"STATE_EASTERN_THRACE", "STATE_HUDAVENDIGAR"},
                     {"STATE_CYPRUS"},
                     {"STATE_CRETE", "STATE_CYPRUS"},
                     {"turkish"}),
        # The owner's note: Italy keeps Corsica, the Balearics and Malta, all in
        # southern Europe with Lazio and each on a Sea Node with the mainland.
        "italy": (ITALY_HOME | {"STATE_CORSICA", "STATE_BALEARIC_ISLANDS", "STATE_MALTA"},
                  "STATE_LAZIO",
                  ITALY_HOME,
                  set(),
                  {"STATE_SARDINIA", "STATE_CORSICA", "STATE_BALEARIC_ISLANDS", "STATE_MALTA"},
                  {"north_italian", "south_italian"}),
        # The owner's note: Arabia keeps Morocco and Algeria with Constantine in
        # other hands (one state in the way: Berber is related to Arab)...
        "arabia": (ARABIA_2020, "STATE_NEJD", ARABIA_HOME, set(), ARABIA_2020_CUT_OFF, ARABIA_CULTURES),
        # ...but not with Tunisia gone too: two states in the way are for a close
        # people, and Morocco's and Algeria's Berbers are related, not close.
        "arabia_two_in_the_way": (ARABIA_2020 - {"STATE_TUNISIA"}, "STATE_NEJD", ARABIA_HOME,
                                  ARABIA_2020_CUT_OFF, ARABIA_2020_CUT_OFF, ARABIA_CULTURES),
        # The same land under a French government: Maghrebi and Berber are
        # distant from French, so the one state in the way no longer joins.
        "arabia_land_under_france": (ARABIA_2020, "STATE_NEJD", ARABIA_HOME, ARABIA_2020_CUT_OFF,
                                     ARABIA_2020_CUT_OFF, {"french"}),
        # France's Corsica (the owner, 2026-12-04: "this feels off"): Corsican is
        # related to French (European heritage, a Romance language), so the island
        # joins from any region, on its Sea Node with Provence.
        "france_corsica": (FRANCE_SOUTH | {"STATE_CORSICA"}, "STATE_ILE_DE_FRANCE", {"STATE_ILE_DE_FRANCE"},
                           set(), {"STATE_CORSICA"}, {"french"}),
        # France's Algeria stays a colony: distant, across the sea.
        "france_algeria": (FRANCE_SOUTH | {"STATE_ALGIERS", "STATE_ORAN", "STATE_CONSTANTINE"}, "STATE_ILE_DE_FRANCE",
                           {"STATE_ILE_DE_FRANCE"}, {"STATE_ALGIERS", "STATE_ORAN", "STATE_CONSTANTINE"},
                           {"STATE_ALGIERS", "STATE_ORAN", "STATE_CONSTANTINE"}, {"french"}),
    }

    def test_the_cases(self):
        for name, (owned, capital, homelands, separated, before, primaries) in self.CASES.items():
            tiers = _tiers(owned, primaries)
            for crosses in (False, True):
                for reverse in (False, True):
                    with self.subTest(case=name, iterator_crosses_straits=crosses, reverse=reverse):
                        self.assertEqual(_fill(owned, capital, homelands, crosses, reverse=reverse, tiers=tiers),
                                         separated)
                with self.subTest(case=name, iterator_crosses_straits=crosses, rule="before 2026-12-04"):
                    self.assertEqual(_fill(owned, capital, homelands, crosses, near_rules=False), before)

    # The bloc (2026-12-04, the owner's play-test note: "Subjects losing land to
    # decolonization"). name: (owned, capital, homelands, bloc's states,
    # separated with the bloc, separated without it).
    BLOC_CASES = {
        # A subject (Bavaria, as in 1836) holding the Rhineland, with its
        # overlord's Wurttemberg and Baden between: two states in the way, so
        # the near tests alone leave the Rhineland apart; through the overlord's
        # land it is joined. The same holds for an overlord whose subject's
        # land lies between, or a sibling subject's.
        "subject_through_overlord": ({"STATE_BAVARIA", "STATE_RHINELAND"}, "STATE_BAVARIA", {"STATE_BAVARIA"},
                                     {"STATE_WURTTEMBERG", "STATE_BADEN"},
                                     set(), {"STATE_RHINELAND"}),
        # The bloc's land joins only by land: Spain's Rif stays apart with the
        # bloc holding Gibraltar's side of the strait.
        "bloc_takes_no_crossing": ({"STATE_NEW_CASTILE", "STATE_AL_RIF"}, "STATE_NEW_CASTILE", {"STATE_NEW_CASTILE"},
                                   {"STATE_UPPER_ANDALUSIA", "STATE_LOWER_ANDALUSIA", "STATE_MURCIA"},
                                   {"STATE_AL_RIF"}, {"STATE_AL_RIF"}),
        # Britain's far colonies with its dominions' land in the bloc stay apart.
        "britain_far_with_dominions": (BRITAIN_HOME | BRITAIN_FAR, "STATE_HOME_COUNTIES", BRITAIN_HOME,
                                       {"STATE_ONTARIO", "STATE_QUEBEC", "STATE_NEW_SOUTH_WALES", "STATE_VICTORIA"},
                                       BRITAIN_FAR, BRITAIN_FAR),
    }

    def test_the_bloc_cases(self):
        for name, (owned, capital, homelands, bloc, separated, alone) in self.BLOC_CASES.items():
            for crosses in (False, True):
                for reverse in (False, True):
                    with self.subTest(case=name, iterator_crosses_straits=crosses, reverse=reverse):
                        self.assertEqual(_fill(owned, capital, homelands, crosses, reverse=reverse, bloc=bloc),
                                         separated)
                        self.assertEqual(_fill(owned, capital, homelands, crosses, reverse=reverse), alone)

    def test_a_bloc_state_is_never_separated(self):
        # Only our own states take ce_separated (step 3 walks every_scope_state).
        owned, capital, homelands, bloc, _, _ = self.BLOC_CASES["subject_through_overlord"]
        self.assertFalse(_fill(owned, capital, homelands, False, bloc=bloc | {"STATE_ALSACE_LORRAINE"}) & bloc)

    # The owner, 2026-12-04: "the physical distance allowed should be inversely
    # proportional to the cultural distance".
    def test_the_closeness_of_the_owners_cases(self):
        for culture, primaries, closeness in (
                ("corsican", {"french"}, 1),       # European heritage, a Romance language
                ("berber", ARABIA_CULTURES, 1),    # Middle Eastern heritage
                ("maghrebi", ARABIA_CULTURES, 2),  # an Arab heritage
                ("yankee", {"british"}, 2),        # an English language
                ("maghrebi", {"french"}, 0),
                ("berber", {"french"}, 0),
                ("bengali", {"british"}, 0),
                ("vietnamese", {"french"}, 0),
                ("korean", {"japanese"}, 1)):    # East Asian heritage: Korea stays apart by the sea alone
            with self.subTest(culture=culture, primaries=sorted(primaries)):
                self.assertEqual(_closeness(culture, primaries), closeness)
        # A state takes its least close people: Algeria's Berbers, not its Maghrebis.
        self.assertEqual(_tiers({"STATE_ALGIERS"}, ARABIA_CULTURES), {"STATE_ALGIERS": 1})

    def test_each_tier_reaches_as_far_as_it_should(self):
        owned, capital, homelands, cut_off, _, _ = self.CASES["arabia_two_in_the_way"]
        # Two states in the way (Tunisia and Constantine): only a close people.
        for tier, separated in ((0, cut_off), (1, cut_off), (2, set())):
            with self.subTest(states_in_the_way=2, tier=tier):
                self.assertEqual(_fill(owned, capital, homelands, False, tiers=tier), separated)
        owned, capital, homelands, _, _, _ = self.CASES["arabia"]
        # One state in the way (Constantine): a related or close people.
        for tier, separated in ((0, cut_off), (1, set()), (2, set())):
            with self.subTest(states_in_the_way=1, tier=tier):
                self.assertEqual(_fill(owned, capital, homelands, False, tiers=tier), separated)
        # An island outside the capital's region: related or close; inside it, any.
        owned, capital, homelands = FRANCE_SOUTH | {"STATE_CORSICA"}, "STATE_ILE_DE_FRANCE", {"STATE_ILE_DE_FRANCE"}
        for tier, separated in ((0, {"STATE_CORSICA"}), (1, set()), (2, set())):
            with self.subTest(island="Corsica from Paris", tier=tier):
                self.assertEqual(_fill(owned, capital, homelands, False, tiers=tier), separated)
        owned, capital, homelands = ITALY_HOME | {"STATE_CORSICA"}, "STATE_LAZIO", ITALY_HOME
        self.assertEqual(_fill(owned, capital, homelands, False, tiers=0), set())

    def test_only_a_close_people_island_joins_past_another(self):
        # Any capital on the coast, an island on its Sea Node, and a second
        # island on the first's Sea Node but not the capital's, all in one region.
        found = None
        for b in sorted(SEA):
            if LAND.get(b):
                continue
            for a in sorted(SEA[b]):
                if LAND.get(a) or a == b:
                    continue
                for c in sorted(SEA[a]):
                    if (LAND.get(c) and c not in SEA[b] and c != b
                            and REGION_OF.get(c) == REGION_OF.get(a) == REGION_OF.get(b)):
                        found = (c, a, b)
                        break
                if found:
                    break
            if found:
                break
        self.assertIsNotNone(found)
        capital, first, second = found
        owned = {capital, first, second}
        self.assertEqual(_fill(owned, capital, {capital}, False, tiers=2), set())
        self.assertEqual(_fill(owned, capital, {capital}, False, tiers=1), {second})
        self.assertEqual(_fill(owned, capital, {capital}, False, tiers=0), {second})

    def test_the_model_reads_the_map(self):
        # The facts the owner's cases rest on, so a map change that moves one shows here.
        for island in ("STATE_CORSICA", "STATE_BALEARIC_ISLANDS", "STATE_MALTA", "STATE_SARDINIA"):
            self.assertEqual(REGION_OF[island], REGION_OF["STATE_LAZIO"])
            self.assertFalse(LAND.get(island))
        self.assertTrue(SEA["STATE_CORSICA"] & {"STATE_LAZIO", "STATE_TUSCANY"})
        self.assertIn("STATE_PROVENCE", SEA["STATE_CORSICA"])
        self.assertNotEqual(REGION_OF["STATE_CORSICA"], REGION_OF["STATE_ILE_DE_FRANCE"])
        self.assertTrue(SEA["STATE_BALEARIC_ISLANDS"] & {"STATE_TUSCANY", "STATE_PIEDMONT", "STATE_EMILIA"})
        self.assertNotEqual(REGION_OF["STATE_MALTA"], REGION_OF["STATE_HOME_COUNTIES"])
        self.assertEqual(set(LAND["STATE_CONSTANTINE"]) & {"STATE_ALGIERS", "STATE_TUNISIA"},
                         {"STATE_ALGIERS", "STATE_TUNISIA"})

    def test_a_non_homeland_strait_never_links(self):
        # Every crossing with a non-homeland end, under both readings of the
        # iterator. The land rings alone: since 2026-12-04 a near island may join
        # across its Sea Node, which is not the strait.
        for pair in STRAIT_PAIRS:
            a, b = sorted(pair)
            for crosses in (False, True):
                with self.subTest(pair=(a, b), iterator_crosses_straits=crosses):
                    self.assertEqual(_fill({a, b}, a, {a}, crosses, near_rules=False), {b})
                    self.assertEqual(_fill({a, b}, a, {a, b}, crosses, near_rules=False), set())

    def test_no_crossing_is_a_state_in_the_way(self):
        # A state of ours across a crossing from a foreign state that borders our
        # land is not joined through it: the gap test refuses a crossing on
        # either side. For each crossing (a, b), give us b and a land neighbour
        # of a, and not a.
        for pair in STRAIT_PAIRS:
            for a, b in (tuple(pair), tuple(pair)[::-1]):
                for land in LAND.get(a, ()):
                    # Skip a b joined to that state by land, directly or past
                    # another state: that join is the rule working.
                    if land == b or any(land == g or land in LAND.get(g, ()) for g in LAND.get(b, ())):
                        continue
                    for crosses in (False, True):
                        with self.subTest(gap=a, ours=b, capital=land, iterator_crosses_straits=crosses):
                            separated = _fill({land, b}, land, set(), crosses)
                            if not LAND.get(b) and land in SEA.get(b, ()):
                                continue  # a near island, which joins by its Sea Node
                            self.assertEqual(separated, {b})


class ScriptShapeTests(unittest.TestCase):
    @staticmethod
    def _norm(name, text=GEO_EFFECTS):
        return " ".join(_block(text, name, text.index("\n%s = {" % name)).split())

    def test_the_fill_reads_the_two_link_tests(self):
        fill = _block(GEO_EFFECTS, "ce_refresh_separation")
        expand = self._norm("ce_fill_rings")
        start = _block(GEO_EFFECTS, "ce_fill_bloc_start")
        # A front state links into each neighbour of our bloc not yet joined.
        self.assertIn("every_neighbouring_state = { limit = { NOT = { var:ce_linked ?= scope:ce_fill_country } "
                      "owner = { var:ce_fill_bloc ?= scope:ce_fill_country } save_temporary_scope_as = ce_strait_other "
                      "scope:ce_fill_from = { ce_fill_land_link = yes } } ce_fill_mark = yes }", expand)
        # The fill's own crossing, from a homeland of ours that is a strait end.
        self.assertIn("ce_fill_every_bloc_member = { EFFECT = ce_fill_strait_partners }", expand)
        self.assertEqual(self._norm("ce_fill_strait_partners"),
                         "every_scope_state = { limit = { ce_fill_homeland_strait = yes } ce_fill_mark = yes }")
        self.assertIn("ce_strait_pair_with = { OTHER = ce_fill_from }",
                      " ".join(_block(GEO_TRIGGERS, "ce_fill_homeland_strait").split()))
        self.assertIn("ce_is_strait_endpoint = yes", start)
        self.assertIn("set_variable = { name = ce_separated value = scope:ce_fill_country }", fill)
        self.assertIn("set_variable = { name = ce_subject_separated value = scope:ce_fill_country }", fill)
        self.assertIn("set_variable = ce_separation_cached", fill)
        self.assertEqual(" ".join(_block(GEO_TRIGGERS, "ce_fill_joined").split()),
                         "var:ce_linked ?= scope:ce_fill_country owner = { var:ce_fill_bloc ?= scope:ce_fill_country }")

    def test_the_rings_grow_from_a_front(self):
        # The review of 2026-12-04: the rings walked every unjoined state of the
        # bloc each ring. Now each joined state walks its neighbours once.
        self.assertEqual(self._norm("ce_fill_mark"),
                         "set_variable = { name = ce_linked value = scope:ce_fill_country } "
                         "save_temporary_scope_as = ce_fill_marked scope:ce_fill_country = { add_to_variable_list = { "
                         "name = ce_fill_next target = scope:ce_fill_marked } set_variable = ce_fill_ring }")
        rings = self._norm("ce_fill_rings")
        self.assertIn("while = { limit = { has_variable = ce_fill_ring } remove_variable = ce_fill_ring "
                      "every_in_list = { variable = ce_fill_next save_temporary_scope_as = ce_fill_moved "
                      "scope:ce_fill_country = { add_to_variable_list = { name = ce_fill_front target = "
                      "scope:ce_fill_moved } } } clear_variable_list = ce_fill_next every_in_list = { variable = "
                      "ce_fill_front save_temporary_scope_as = ce_fill_from", rings)
        self.assertTrue(rings.endswith("} clear_variable_list = ce_fill_front }"))
        self.assertIn("TE_SELF_CHECK OK ce_fill_front", GEO_EFFECTS)

    def test_the_bloc(self):
        # Us, our direct subjects, and our overlord and its other direct subjects.
        self.assertEqual(self._norm("ce_fill_every_bloc_member"),
                         "$EFFECT$ = yes every_direct_subject = { $EFFECT$ = yes } if = { limit = { "
                         "is_subject = yes } overlord = { $EFFECT$ = yes every_direct_subject = { limit = { "
                         "NOT = { this = scope:ce_fill_country } } $EFFECT$ = yes } } }")
        norm = " ".join(_block(GEO_EFFECTS, "ce_refresh_separation").split())
        # Marked first, unmarked last.
        self.assertTrue(norm.startswith("save_scope_as = ce_fill_country ce_fill_every_bloc_member = { "
                                        "EFFECT = ce_fill_bloc_start }"))
        self.assertTrue(norm.endswith("ce_fill_every_bloc_member = { EFFECT = ce_fill_bloc_end } "
                                      "set_variable = ce_separation_cached"))
        start = self._norm("ce_fill_bloc_start")
        self.assertIn("set_variable = { name = ce_fill_bloc value = scope:ce_fill_country }", start)
        # Each member's states lose the marks this country left last month, and
        # only those: another country's marks are its own to clear.
        self.assertIn("every_scope_state = { limit = { var:ce_linked ?= scope:ce_fill_country } "
                      "remove_variable = ce_linked }", start)
        # The strait list is read once a state.
        self.assertIn("every_scope_state = { limit = { NOT = { has_variable = ce_strait_read } } set_variable = "
                      "ce_strait_read if = { limit = { ce_is_strait_endpoint = yes } set_variable = ce_strait_end } }",
                      start)
        self.assertEqual(self._norm("ce_fill_bloc_end"), "remove_variable = ce_fill_bloc")
        # The self-check needs the overlord's bloc mark, not only a joined state.
        self.assertIn("scope:ce_sc_overlord = { var:ce_fill_bloc ?= scope:ce_fill_country }",
                      self._norm("ce_refresh_separation"))

    def test_the_fill_makes_the_near_tests_after_the_rings(self):
        norm = " ".join(_block(GEO_EFFECTS, "ce_refresh_separation").split())
        # The front's self-check reads right after the first land rings, where nothing else
        # can have joined a state beside the capital (at the pass's end a close homeland
        # there would join through the states-in-the-way allowance and read OK).
        self.assertIn("capital = { save_scope_as = ce_fill_capital ce_fill_mark = yes } ce_fill_rings = yes "
                      "if = { limit = { NOT = { has_global_variable = te_sc_ce_fill_front }", norm)
        self.assertEqual(norm.count("NOT = { has_global_variable = te_sc_ce_fill_front }"), 1)
        rings = norm.index("ce_fill_rings = yes")
        tier = norm.index("NOT = { ce_culture_related_to_fill_country = yes }")
        loop = norm.index("while = { limit = { has_variable = ce_fill_grew }")
        island = norm.index("ce_fill_near_island = yes")
        gap = norm.index("ce_fill_states_in_the_way = yes")
        self.assertLess(rings, tier)
        self.assertLess(tier, loop)  # once a pass, not once a ring
        self.assertLess(loop, island)
        self.assertLess(island, gap)
        self.assertEqual(norm.count("NOT = { ce_culture_related_to_fill_country = yes }"), 1)
        self.assertIn("every_scope_state = { limit = { NOT = { var:ce_linked ?= scope:ce_fill_country } } "
                      "if = { limit = { any_scope_culture = { ce_culture_counts_for_closeness = yes", norm)
        # The island pass marks what it joins, and step 3 clears the marks.
        self.assertIn("ce_fill_near_island = yes } ce_fill_mark = yes set_variable = ce_sea_linked", norm)
        self.assertIn("every_scope_state = { remove_variable = ce_sea_linked remove_variable = ce_fill_tier remove_variable = ce_fill_natives", norm)
        # Each near pass starts the rings again, at the loop's end.
        self.assertEqual(norm.count("scope:ce_fill_country = { set_variable = ce_fill_grew }"), 2)
        self.assertIn("ce_fill_states_in_the_way = yes } ce_fill_mark = yes scope:ce_fill_country = { "
                      "set_variable = ce_fill_grew } } ce_fill_rings = yes }", norm)

    def test_the_closeness(self):
        tier = self._norm("ce_refresh_separation")
        share = "ce_culture_counts_for_closeness = yes"
        self.assertIn("if = { limit = { any_scope_culture = { NOT = { ce_culture_related_to_fill_country = "
                               "yes } %s } } set_variable = { name = ce_fill_tier value = 0 } } else_if = { limit = { "
                               "any_scope_culture = { NOT = { ce_culture_close_to_fill_country = yes } %s } } "
                               "set_variable = { name = ce_fill_tier value = 1 } } else_if = { limit = { "
                               "any_scope_culture = { %s } } set_variable = { name = ce_fill_tier value = 2 } } "
                               # No culture over the share (empty or very mixed): distant, as the model's default.
                               "else = { set_variable = { name = ce_fill_tier value = 0 } }" % (share, share, share), tier)
        self.assertEqual(" ".join(_block(GEO_TRIGGERS, "ce_culture_close_to_fill_country").split()),
                         "OR = { shares_heritage_trait_with_any_primary_culture = scope:ce_fill_country "
                         "shares_language_trait_with_any_primary_culture = scope:ce_fill_country }")
        self.assertEqual(" ".join(_block(GEO_TRIGGERS, "ce_culture_related_to_fill_country").split()),
                         "OR = { shares_heritage_trait_group_with_any_primary_culture = scope:ce_fill_country "
                         "shares_language_trait_group_with_any_primary_culture = scope:ce_fill_country }")
        # The share the colony test's distinct people reads.
        self.assertIn("colonial_state_indigenous_min_share", _block(TRIGGERS, "colonial_state_distinct_people"))

    def test_newcomers_do_not_cut_an_island_off(self):
        """The 1946 start's test game to 1961: West Africans passed a tenth of Corsica by 1950, and it left France as a
        colony. Where a people at home in the state is over the share, only such peoples decide its closeness."""
        self.assertEqual(" ".join(_block(GEO_TRIGGERS, "ce_culture_counts_for_closeness").split()),
                         "save_temporary_scope_as = ce_tier_culture prev = { "
                         "culture_percent_state = { target = scope:ce_tier_culture value > colonial_state_indigenous_min_share } "
                         "OR = { NOT = { has_variable = ce_fill_natives } "
                         "state_region = { is_homeland = scope:ce_tier_culture } } }")
        norm = self._norm("ce_refresh_separation")
        mark = norm.index("if = { limit = { any_scope_culture = { ce_culture_counts_for_closeness = yes "
                          "save_temporary_scope_as = ce_tier_native prev = { state_region = { is_homeland = scope:ce_tier_native } "
                          "} } } set_variable = ce_fill_natives }")
        self.assertLess(mark, norm.index("set_variable = { name = ce_fill_tier value = 0 }"))

    def test_the_near_island_test(self):
        body = " ".join(_block(GEO_TRIGGERS, "ce_fill_near_island").split())
        # A distant people's island: the capital's region. The cheap tests first.
        self.assertTrue(body.startswith("OR = { ce_fill_tier_at_least = { TIER = 1 } "
                                        "region = scope:ce_fill_capital.region } "))
        self.assertIn("NOT = { any_neighbouring_state = { OR = { scope:ce_strait_other = { NOT = { has_variable = "
                      "ce_strait_end } } NOT = { ce_strait_pair_with_other = yes } } } }", body)
        sea = _block(GEO_TRIGGERS, "any_sea_node_adjacent_state", GEO_TRIGGERS.index("\nce_fill_near_island"))
        self.assertEqual(" ".join(sea.split()), "ce_fill_joined = yes OR = { NOT = { has_variable = ce_sea_linked } "
                                                "scope:ce_strait_other = { ce_fill_tier_at_least = { TIER = 2 } } }")
        # One Sea Node: never nested (scripting_best_practices.md).
        self.assertEqual(GEO_TRIGGERS.count("any_sea_node_adjacent_state = {"), 1)
        self.assertEqual(" ".join(_block(GEO_TRIGGERS, "ce_fill_tier_at_least").split()),
                         "has_variable = ce_fill_tier var:ce_fill_tier >= $TIER$")

    def test_the_state_in_the_way_test(self):
        body = " ".join(_block(GEO_TRIGGERS, "ce_fill_one_state_between").split())
        self.assertTrue(body.startswith("any_neighbouring_state = { NOT = { owner = scope:ce_fill_country } "))
        self.assertIn("save_temporary_scope_as = ce_gap_state any_neighbouring_state = { ce_fill_joined = yes "
                      "OR = { NOT = { has_variable = ce_strait_end } "
                      "NOT = { ce_strait_pair_with = { OTHER = ce_gap_state } } } }", body)
        two = " ".join(_block(GEO_TRIGGERS, "ce_fill_two_states_between").split())
        # The strait list is read once per first state in the way, not once per second: only
        # past a first state that ends a crossing does each second state take the pair test.
        self.assertIn("save_temporary_scope_as = ce_gap_state trigger_if = { limit = { ce_is_strait_endpoint = yes } "
                      "any_neighbouring_state = { NOT = { owner = scope:ce_fill_country } NOT = { ce_strait_pair_with "
                      "= { OTHER = ce_gap_state } } ce_fill_second_state_between = yes } } trigger_else = { "
                      "any_neighbouring_state = { NOT = { owner = scope:ce_fill_country } "
                      "ce_fill_second_state_between = yes } } }", two)
        self.assertEqual(two.count("ce_is_strait_endpoint"), 1)
        self.assertEqual(" ".join(_block(GEO_TRIGGERS, "ce_fill_second_state_between").split()),
                         "save_temporary_scope_as = ce_gap_state_2 any_neighbouring_state = { ce_fill_joined = yes "
                         "OR = { NOT = { has_variable = ce_strait_end } NOT = { ce_strait_pair_with "
                         "= { OTHER = ce_gap_state_2 } } } }")
        self.assertEqual(" ".join(_block(GEO_TRIGGERS, "ce_fill_states_in_the_way").split()),
                         "OR = { AND = { ce_fill_tier_at_least = { TIER = 1 } ce_fill_one_state_between = yes } "
                         "AND = { ce_fill_tier_at_least = { TIER = 2 } ce_fill_two_states_between = yes } }")

    def test_monthly_and_at_game_start(self):
        self.assertIn("colonial_geography_on_action", _block(GEO_ON_ACTIONS, "on_monthly_pulse_country"))
        self.assertIn("colonial_geography_game_start_on_action", _block(GEO_ON_ACTIONS, "on_game_started"))
        self.assertIn("ce_separation_step = yes", _block(GEO_ON_ACTIONS, "colonial_geography_on_action"))
        start = _block(GEO_ON_ACTIONS, "colonial_geography_game_start_on_action")
        self.assertRegex(start, r"every_country = \{\s*ce_separation_step = yes\s*\}")
        step = _block(GEO_EFFECTS, "ce_separation_step")
        self.assertIn("ce_needs_separation = yes", step)
        self.assertIn("set_variable = ce_separation_cached", step)

    def test_the_tests_read_the_cache(self):
        self.assertIn("var:ce_separated ?= scope:ce_sep_owner", _block(TRIGGERS, "is_separated_from_capital"))
        self.assertRegex(_block(TRIGGERS, "is_qualifying_colonial_subject"),
                         r"subject_type_protectorate\s+colonial_subject_is_apart = yes")
        apart = _block(TRIGGERS, "colonial_subject_is_apart")
        self.assertIn("var:ce_subject_separated ?= scope:ce_overlord_ref", apart)
        self.assertIn("shares_heritage_trait_with_any_primary_culture", apart)
        self.assertNotIn("shares_heritage_trait_group", apart)

    def test_the_pass_marks_every_subject_the_tests_read(self):
        """A kind of subject with no mark would never be apart, and weigh nothing on overreach."""
        skipped = set(re.findall(r"subject_type_(\w+)", _block(GEO_TRIGGERS, "ce_subject_needs_mark")))
        for name in ("colonial_subject_is_governed", "colonial_subject_is_overseen"):
            marked = _block(TRIGGERS, name).split("AND = {")[1]
            self.assertFalse(skipped & set(re.findall(r"subject_type_(\w+)", marked)))
        self.assertIn("ce_subject_needs_mark = yes", _block(GEO_EFFECTS, "ce_refresh_separation"))
        self.assertIn("ce_subject_needs_mark = yes", _block(GEO_TRIGGERS, "ce_needs_separation"))

    def test_the_voluntary_end_waits_for_the_cache(self):
        je = _read("common", "journal_entries", "je_colonial_empire.txt")
        fail = old_block(entry_text(je, "je_colonial_empire"), "fail")
        self.assertRegex(fail, r"je_colonial_empire_voluntary_fail_tt\s*has_variable = ce_separation_cached")

    def test_only_the_wonder_reads_the_macro_regions(self):
        callers = []
        for root in ("common", "events"):
            for dirpath, _, files in os.walk(os.path.join(REPO, root)):
                for name in files:
                    if not name.endswith(".txt"):
                        continue
                    path = os.path.join(dirpath, name)
                    text = re.sub(r"#[^\n]*", "", open(path, encoding="utf-8-sig").read())
                    if re.search(r"\bis_overseas_from_capital\s*=\s*(yes|no)\b", text):
                        callers.append(os.path.relpath(path, REPO).replace(os.sep, "/"))
        self.assertEqual(callers, ["common/buildings/08_zz_te_wonders.txt"])
        self.assertNotIn("is_overseas_from_overlord_capital", TRIGGERS)


if __name__ == "__main__":
    unittest.main()
