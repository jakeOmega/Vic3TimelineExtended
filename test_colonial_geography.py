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


def _fill(owned, capital, homelands, iterator_crosses_straits, near_rules=True, reverse=False, bloc=frozenset()):
    """The script's fill (ce_refresh_separation), in Python. Returns the separated states.

    near_rules=False is the fill before 2026-12-04 (the land rings alone); reverse
    walks the states in the other order, since the engine's order is unknown.
    bloc is the states our bloc owns (ce_fill_every_bloc_member: our direct
    subjects, and our overlord and its other direct subjects): the rings walk
    them with ours, and a joined one counts as joined land (ce_fill_joined);
    only our own states are separated, and only ours take the two near tests."""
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
        # 2b. ce_fill_near_island: the capital's region, no land neighbour, one Sea Node
        # from a joined state that is not itself an island this test joined.
        for x in walk(set(owned)):
            if (REGION_OF.get(x) == REGION_OF.get(capital)
                    and all(crossing(n, x) for n in neighbours(x))
                    and any(joined(s) and s not in sea_linked for s in SEA.get(x, ()))):
                linked.add(x)
                sea_linked.add(x)
                grew = True
        # 2b. ce_fill_one_state_between: a land border with a state not ours that
        # borders a joined state by land.
        for x in walk(set(owned)):
            if any(g not in owned and not crossing(g, x)
                   and any(joined(l) and not crossing(l, g) for l in neighbours(g))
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
BRITAIN_FAR = {"STATE_MALTA", "STATE_CYPRUS", "STATE_LOWER_EGYPT", "STATE_SINAI", "STATE_CAPE_COLONY", "STATE_CEYLON",
               "STATE_MADRAS", "STATE_JAMAICA", "STATE_GUAYANA"}


class FillModelTests(unittest.TestCase):
    """The rule's verdicts, and that they hold whichever way the iterator works."""

    # name: (owned, capital, homelands, separated now, separated before 2026-12-04)
    CASES = {
        # Spain with the Rif: Gibraltar does not carry the fill into Morocco, by
        # the strait or as one state in the way, and the Rif is in another region.
        "spain": ({"STATE_NEW_CASTILE", "STATE_UPPER_ANDALUSIA", "STATE_LOWER_ANDALUSIA", "STATE_MURCIA",
                   "STATE_AL_RIF", "STATE_FEZ"},
                  "STATE_NEW_CASTILE",
                  {"STATE_NEW_CASTILE", "STATE_UPPER_ANDALUSIA", "STATE_LOWER_ANDALUSIA", "STATE_MURCIA"},
                  {"STATE_AL_RIF", "STATE_FEZ"},
                  {"STATE_AL_RIF", "STATE_FEZ"}),
        # Japan with Korea, Ryukyu and Sakhalin: Kyushu, Shikoku and Hokkaido are
        # reached across their straits. Ryukyu and Sakhalin are near islands of the
        # capital's region (north-east Asia) since 2026-12-04; Korea has land
        # neighbours, so it stays apart.
        "japan": ({"STATE_KANTO", "STATE_TOHOKU", "STATE_HOKUSHINETSU", "STATE_TOKAI", "STATE_KANSAI", "STATE_KYOTO",
                   "STATE_CHUGOKU", "STATE_SHIKOKU", "STATE_KYUSHU", "STATE_HOKKAIDO", "STATE_RYUKYU_ISLANDS",
                   "STATE_SAKHALIN", "STATE_SEOUL", "STATE_BUSAN"},
                  "STATE_KANTO",
                  {"STATE_KANTO", "STATE_TOHOKU", "STATE_HOKUSHINETSU", "STATE_TOKAI", "STATE_KANSAI", "STATE_KYOTO",
                   "STATE_CHUGOKU", "STATE_SHIKOKU", "STATE_KYUSHU", "STATE_HOKKAIDO"},
                  {"STATE_SEOUL", "STATE_BUSAN"},
                  {"STATE_RYUKYU_ISLANDS", "STATE_SAKHALIN", "STATE_SEOUL", "STATE_BUSAN"}),
        # Denmark from Zealand: Jutland and Scania across their straits; Iceland
        # apart (its Sea Nodes touch Greenland and northern Norway only).
        "denmark": ({"STATE_ZEALAND", "STATE_JUTLAND", "STATE_SCHLESWIG_HOLSTEIN", "STATE_ICELAND"},
                    "STATE_ZEALAND",
                    {"STATE_ZEALAND", "STATE_JUTLAND", "STATE_SCHLESWIG_HOLSTEIN"},
                    {"STATE_ICELAND"},
                    {"STATE_ICELAND"}),
        # Britain with Ireland: the North Channel joins Ulster only if it were a
        # homeland; Ireland's states have land neighbours, so none is a near island.
        "britain": (BRITAIN_HOME | {"STATE_ULSTER", "STATE_LEINSTER", "STATE_MUNSTER", "STATE_CONNAUGHT", "STATE_MALTA"},
                    "STATE_HOME_COUNTIES",
                    BRITAIN_HOME,
                    {"STATE_ULSTER", "STATE_LEINSTER", "STATE_MUNSTER", "STATE_CONNAUGHT", "STATE_MALTA"},
                    {"STATE_ULSTER", "STATE_LEINSTER", "STATE_MUNSTER", "STATE_CONNAUGHT", "STATE_MALTA"}),
        # Britain's far colonies stay colonies: none is in the capital's region
        # (western Europe), and none has one state between it and Britain.
        "britain_far": (BRITAIN_HOME | BRITAIN_FAR, "STATE_HOME_COUNTIES", BRITAIN_HOME, BRITAIN_FAR, BRITAIN_FAR),
        # The Ottomans across the Bosporus: Anatolia and the Levant stay
        # contiguous. Crete is a near island of the capital's region (the
        # Balkans); Cyprus is in the Near East's, so it stays apart.
        "ottomans": ({"STATE_EASTERN_THRACE", "STATE_HUDAVENDIGAR", "STATE_CRETE", "STATE_CYPRUS"},
                     "STATE_EASTERN_THRACE",
                     {"STATE_EASTERN_THRACE", "STATE_HUDAVENDIGAR"},
                     {"STATE_CYPRUS"},
                     {"STATE_CRETE", "STATE_CYPRUS"}),
        # The owner's note: Italy keeps Corsica, the Balearics and Malta, all in
        # southern Europe with Lazio and each on a Sea Node with the mainland.
        "italy": (ITALY_HOME | {"STATE_CORSICA", "STATE_BALEARIC_ISLANDS", "STATE_MALTA"},
                  "STATE_LAZIO",
                  ITALY_HOME,
                  set(),
                  {"STATE_SARDINIA", "STATE_CORSICA", "STATE_BALEARIC_ISLANDS", "STATE_MALTA"}),
        # The owner's note: Arabia keeps Morocco and Algeria with Constantine in
        # other hands (one state in the way)...
        "arabia": (ARABIA_2020, "STATE_NEJD", ARABIA_HOME, set(), ARABIA_2020_CUT_OFF),
        # ...but not with Tunisia gone too: two states in the way.
        "arabia_two_in_the_way": (ARABIA_2020 - {"STATE_TUNISIA"}, "STATE_NEJD", ARABIA_HOME,
                                  ARABIA_2020_CUT_OFF, ARABIA_2020_CUT_OFF),
        # France's Corsica: in southern Europe, Paris in western Europe, so the
        # island test does not reach it (the region is the capital's, not the
        # coast's: decolonization.md, "Near islands and one state in the way").
        "france_corsica": ({"STATE_ILE_DE_FRANCE", "STATE_ORLEANS", "STATE_BURGUNDY", "STATE_RHONE", "STATE_PROVENCE",
                            "STATE_CHAMPAGNE", "STATE_AUVERGNE_LIMOUSIN", "STATE_LANGUEDOC", "STATE_CORSICA"},
                           "STATE_ILE_DE_FRANCE",
                           {"STATE_ILE_DE_FRANCE"},
                           {"STATE_CORSICA"},
                           {"STATE_CORSICA"}),
    }

    def test_the_cases(self):
        for name, (owned, capital, homelands, separated, before) in self.CASES.items():
            for crosses in (False, True):
                for reverse in (False, True):
                    with self.subTest(case=name, iterator_crosses_straits=crosses, reverse=reverse):
                        self.assertEqual(_fill(owned, capital, homelands, crosses, reverse=reverse), separated)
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

    def test_the_model_reads_the_map(self):
        # The facts the owner's cases rest on, so a map change that moves one shows here.
        for island in ("STATE_CORSICA", "STATE_BALEARIC_ISLANDS", "STATE_MALTA", "STATE_SARDINIA"):
            self.assertEqual(REGION_OF[island], REGION_OF["STATE_LAZIO"])
            self.assertFalse(LAND.get(island))
        self.assertTrue(SEA["STATE_CORSICA"] & {"STATE_LAZIO", "STATE_TUSCANY"})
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
                            if REGION_OF.get(b) == REGION_OF.get(land) and not LAND.get(b) and land in SEA.get(b, ()):
                                continue  # a near island, which joins by its Sea Node
                            self.assertEqual(separated, {b})


class ScriptShapeTests(unittest.TestCase):
    def test_the_fill_reads_the_two_link_tests(self):
        fill = _block(GEO_EFFECTS, "ce_refresh_separation")
        ring = _block(GEO_EFFECTS, "ce_fill_ring_states")
        start = _block(GEO_EFFECTS, "ce_fill_bloc_start")
        self.assertIn("ce_fill_land_link = yes", ring)
        self.assertIn("ce_fill_homeland_strait = yes", ring)
        self.assertIn("ce_is_strait_endpoint = yes", start)
        self.assertIn("set_variable = { name = ce_separated value = scope:ce_fill_country }", fill)
        self.assertIn("set_variable = { name = ce_subject_separated value = scope:ce_fill_country }", fill)
        self.assertIn("set_variable = ce_separation_cached", fill)
        # A neighbour that changed hands keeps the mark its last pass left; the
        # owner test refuses it unless its owner is of our bloc this pass.
        self.assertRegex(ring, r"any_neighbouring_state = \{\s*ce_fill_joined = yes\s*ce_fill_land_link = yes")
        self.assertEqual(" ".join(_block(GEO_TRIGGERS, "ce_fill_joined").split()),
                         "var:ce_linked ?= scope:ce_fill_country owner = { var:ce_fill_bloc ?= scope:ce_fill_country }")

    def test_the_bloc(self):
        # Us, our direct subjects, and our overlord and its other direct subjects.
        members = " ".join(_block(GEO_EFFECTS, "ce_fill_every_bloc_member",
                                   GEO_EFFECTS.index("\nce_fill_every_bloc_member = {")).split())
        self.assertEqual(members, "$EFFECT$ = yes every_direct_subject = { $EFFECT$ = yes } if = { limit = { "
                                  "is_subject = yes } overlord = { $EFFECT$ = yes every_direct_subject = { limit = { "
                                  "NOT = { this = scope:ce_fill_country } } $EFFECT$ = yes } } }")
        norm = " ".join(_block(GEO_EFFECTS, "ce_refresh_separation").split())
        # Marked first, unmarked last; the rings walk every member's states.
        self.assertTrue(norm.startswith("save_scope_as = ce_fill_country ce_fill_every_bloc_member = { "
                                        "EFFECT = ce_fill_bloc_start }"))
        self.assertTrue(norm.endswith("ce_fill_every_bloc_member = { EFFECT = ce_fill_bloc_end } "
                                      "set_variable = ce_separation_cached"))
        self.assertIn("remove_variable = ce_fill_ring ce_fill_every_bloc_member = { EFFECT = ce_fill_ring_states } }",
                      norm)
        start = " ".join(_block(GEO_EFFECTS, "ce_fill_bloc_start").split())
        self.assertIn("set_variable = { name = ce_fill_bloc value = scope:ce_fill_country }", start)
        # Each member's states lose the marks this country left last month, and
        # only those: another country's marks are its own to clear.
        self.assertIn("every_scope_state = { limit = { var:ce_linked ?= scope:ce_fill_country } "
                      "remove_variable = ce_linked }", start)
        self.assertEqual(" ".join(_block(GEO_EFFECTS, "ce_fill_bloc_end").split()), "remove_variable = ce_fill_bloc")

    def test_the_fill_makes_the_two_near_tests_after_the_rings(self):
        fill = _block(GEO_EFFECTS, "ce_refresh_separation")
        norm = " ".join(fill.split())
        self.assertIn("capital = { set_variable = { name = ce_linked value = scope:ce_fill_country } "
                      "save_scope_as = ce_fill_capital }", norm)
        rings = norm.index("EFFECT = ce_fill_ring_states")
        island = norm.index("ce_fill_near_island = yes")
        gap = norm.index("ce_fill_one_state_between = yes")
        self.assertLess(rings, island)
        self.assertLess(island, gap)
        # The island pass marks what it joins, and step 3 clears the mark.
        self.assertIn("ce_fill_near_island = yes } set_variable = { name = ce_linked value = scope:ce_fill_country } "
                      "set_variable = ce_sea_linked", norm)
        self.assertIn("every_scope_state = { remove_variable = ce_sea_linked", norm)
        # Each near pass starts the rings again; the rings run to a standstill first.
        self.assertEqual(norm.count("scope:ce_fill_country = { set_variable = ce_fill_grew }"), 2)
        self.assertIn("scope:ce_fill_country = { set_variable = ce_fill_ring }",
                      " ".join(_block(GEO_EFFECTS, "ce_fill_ring_states").split()))

    def test_the_near_island_test(self):
        body = " ".join(_block(GEO_TRIGGERS, "ce_fill_near_island").split())
        # The region comparison first: it is the cheap one.
        self.assertTrue(body.startswith("region = scope:ce_fill_capital.region "))
        self.assertIn("NOT = { any_neighbouring_state = { OR = { scope:ce_strait_other = { NOT = { has_variable = "
                      "ce_strait_end } } NOT = { ce_strait_pair_with_other = yes } } } }", body)
        sea = _block(GEO_TRIGGERS, "any_sea_node_adjacent_state", GEO_TRIGGERS.index("ce_fill_near_island"))
        self.assertEqual(" ".join(sea.split()), "ce_fill_joined = yes NOT = { has_variable = ce_sea_linked }")
        # One Sea Node: never nested (scripting_best_practices.md).
        self.assertEqual(GEO_TRIGGERS.count("any_sea_node_adjacent_state"), 1)

    def test_the_state_in_the_way_test(self):
        body = " ".join(_block(GEO_TRIGGERS, "ce_fill_one_state_between").split())
        self.assertTrue(body.startswith("any_neighbouring_state = { NOT = { owner = scope:ce_fill_country } "))
        self.assertIn("save_temporary_scope_as = ce_gap_state any_neighbouring_state = { ce_fill_joined = yes "
                      "OR = { NOT = { has_variable = ce_strait_end } "
                      "NOT = { ce_strait_pair_with = { OTHER = ce_gap_state } } } }", body)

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
        self.assertIn("var:ce_subject_separated ?= scope:ce_overlord_ref",
                      _block(TRIGGERS, "is_qualifying_colonial_subject"))
        self.assertIn("shares_heritage_trait_with_any_primary_culture",
                      _block(TRIGGERS, "is_qualifying_colonial_subject"))
        self.assertNotIn("shares_heritage_trait_group", _block(TRIGGERS, "is_qualifying_colonial_subject"))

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
