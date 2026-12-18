"""Private Actors organizations: an organization's Demand within its cause (the follow-up of 2026-12-04;
private_actors.md § Organizations, "Its petitions").

The owner: a cause's issues "should be the primary aim of some groups (e.g. low militancy cultural minority groups
should want better minority rights and/or wider citizenship and/or recognition of their language, cultural supremacists
should want the opposite)", and of a Demand for a law that does not touch its people, "It'd feel odd for them to demand
that instead of something for their constituents?". Where its movement's most desired law does not count (outside its
cause, closed, or against its type's way on a breadth ladder), an organization's Demand is the law of its cause that its
ideology rates highest above the law in force (te_pa_gen_od_best). Pinned here:

- the generated choice, evaluated, against a model written from the rule (the law in force's stance, the ladder's way,
  the open gate, the group order in the table, then the law's number), over every hosted type and ideology it may hold;
- each choice is one te_pa_gen_od_barred lets through and the open gate lets through: the fallback never asks what the
  movement's own first choice would be dropped for;
- the worked cases: a religious minority whose movement most desires Primogeniture asks for self-rule or a church law,
  a cultural minority under Racialized Citizenship asks for a broader law, a fascist for a narrower one, the Union whose
  movement most desires Universal Suffrage for a labor law, and an organization content with its cause asks nothing;
- the turn writes the fallback only where the first choice left no Demand, and the page says when there is none;
- Recognize's and Terms' cost, and the AI's count of it, read the Demand, not the movement's raw most desired law;
- the self-check on has_core_ideology in a movement, and the play-test items.

Run: .venv/bin/python -m pytest test_pa_od_best.py -q
"""

import random
import re
import unittest
from pathlib import Path

from test_pa_org import block, cfg, items, text
from test_pa_org_pt import (_STANCE, ORGV_EFFECTS, OSA_EFFECTS, PT_VALUES, barred, ideology_stances, law_groups,
                            law_parent, movement_ideologies, one_line)
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
GEN_VALUES = "common/script_values/te_pa_gen_values.txt"
GEN_TRIGGERS = "common/scripted_triggers/te_pa_gen_triggers.txt"
STEP = 1000

_CACHE: dict = {}


# ---------------------------------------------------------------------------
# The model: the rule as the follow-up states it
# ---------------------------------------------------------------------------


def options(movement: str) -> list:
    """The ideologies a type's organization may hold, in the order the choice tests them: each core ideology its
    definition may set at creation, then its own."""
    own, *cores = movement_ideologies(movement)
    return [*cores, own]


def stance(ideology: str, law: str) -> int:
    """The ideology's stance on the law, -2 to 2: its own, else its parent's (a variant's), else neutral."""
    stances = ideology_stances(ideology)
    if law in stances:
        return _STANCE[stances[law]]
    parent = law_parent(law)
    return _STANCE[stances[parent]] if parent in stances else 0


def group_laws(group: str) -> list:
    return sorted(law for law, g in law_groups().items() if g == group)


def rung(group: str, law: str):
    for r, laws in enumerate(cfg.ORG_DEMAND_LADDERS.get(group, ())):
        if law in laws:
            return r
    return None


def way(movement: str, group: str):
    if group not in cfg.ORG_DEMAND_LADDERS:
        return None
    return "widen" if movement in cfg.ORG_DEMAND_WIDENS else "narrow" if movement in cfg.ORG_DEMAND_NARROWS else None


def held_ideology(movement: str, held: set) -> str:
    *cores, own = options(movement)
    return next((i for i in cores if i in held), own)


def model(movement: str, held: set, in_force: set, available: set, entries: frozenset = frozenset()) -> int:
    """The Demand's number (0 none). A candidate is a law of the type's groups the country could move to (available,
    not in force), neutral or better: on a ladder the type has a way on, any broader law for a widening type (a
    narrowing type's, narrower); elsewhere one rated above the law in force in its group and above the group's lowest.
    The type's group order is its cause's priority (the coordinator's ruling of 2026-12-04): pass A takes the first
    group, in that order, with a ladder candidate or one rated approve or better; pass B, only where pass A finds none,
    the first with a neutral one. Within the group, the higher stance, then the nearer rung, then the law's number.
    A law its type's journal entry takes up while the entry runs is no candidate (ORG_DEMAND_ENTRY_EXCLUDES, slice D:
    the Civil Rights entry's laws are the entry's to pass, not a league's Demand)."""
    ideology = held_ideology(movement, held)
    entry, entry_laws = cfg.ORG_DEMAND_ENTRY_EXCLUDES.get(movement, (None, ()))
    excluded = set(entry_laws) if entry in entries else set()
    found: dict = {}
    groups = cfg.ORG_DEMAND_GROUPS.get(movement, ((), ""))[0]
    for group in groups:
        laws = group_laws(group)
        if not laws:
            continue
        floor = min(stance(ideology, law) for law in laws)
        now = [law for law in laws if law in in_force]
        now_stance = stance(ideology, now[0]) if now else None
        now_rung = rung(group, now[0]) if now else None
        direction = way(movement, group)
        for law in laws:
            s = stance(ideology, law)
            if law not in cfg.ORG_DEMAND_LAWS or s < 0 or law in excluded:
                continue
            if law in in_force or law not in available:
                continue
            r = rung(group, law)
            near = 0
            if direction and r is not None:
                # a widening (narrowing) type asks for any broader (narrower) law it does not oppose: pass A
                if now_rung is not None and (r <= now_rung if direction == "widen" else r >= now_rung):
                    continue
                near = r if direction == "widen" else -r
                pass_ = "A"
            elif s <= floor or (now_stance is not None and s <= now_stance):
                continue
            else:
                pass_ = "A" if s >= 1 else "B"
            key = (-s, near, cfg.ORG_DEMAND_LAWS.index(law))
            if (pass_, group) not in found or key < found[(pass_, group)]:
                found[(pass_, group)] = key
    for pass_ in ("A", "B"):
        for group in groups:
            if (pass_, group) in found:
                return found[(pass_, group)][2] + 1
    return 0


# ---------------------------------------------------------------------------
# The generated choice, evaluated
# ---------------------------------------------------------------------------


def _parsed(rel: str, name: str):
    from paradox_file_parser import ParadoxFileParser
    key = (rel, name)
    if key not in _CACHE:
        p = ParadoxFileParser()
        _CACHE[key] = p.parse_object(p.tokenize("{" + block(rel, name) + "}"))[0]
    return _CACHE[key]


class Best:
    """te_pa_gen_od_best and the te_pa_gen_odb_* values it reads, evaluated for an organization of the type holding
    the ideologies, in a country with the laws in force and the laws available (law_is_available). Its forms: value,
    if / else_if / else, modulo, is_political_movement_type, has_core_ideology, a value compared with >=, owner, has_law,
    has_journal_entry (the entries running), NOT of one trigger, OR, any_law with type and law_is_available, and
    te_pa_gen_law_open_<law> (the firms' open test: not in force and available; its tech and mirror gates are
    te_pa_gen_od_open's own tests')."""

    def __init__(self, movement: str, held: set, in_force: set, available: set, entries: frozenset = frozenset()):
        self.movement, self.held, self.in_force, self.available = movement, held, in_force, available
        self.entries = entries
        self.read: set = set()

    def value(self, name: str) -> float:
        self.read.add(name)
        return self.run(_parsed(GEN_VALUES, name), 0.0)

    def number(self, v) -> float:
        try:
            return float(v)
        except ValueError:
            assert v.startswith("te_pa_gen_odb_") or v == "te_pa_gen_od_best", f"unmodeled value {v}"
            return self.value(v)

    def run(self, node, acc: float) -> float:
        taken = True
        for key, op, v in items(node):
            if key == "value":
                acc = self.number(v)
            elif key == "modulo":
                acc = acc % float(v)
            elif key in ("if", "else_if", "else"):
                if key == "if":
                    taken = False
                if taken:
                    continue
                limit = next((x for k, o, x in items(v) if k == "limit"), {})
                if key == "else" or self.holds(limit):
                    taken = True
                    acc = self.run([{k: (o, x)} for k, o, x in items(v) if k != "limit"], acc)
            elif key == "limit":
                continue
            else:
                raise AssertionError(f"unmodeled value key {key} {op} {v}")
        return acc

    def holds(self, node) -> bool:
        for key, op, v in items(node):
            if key == "is_political_movement_type":
                ok = v == self.movement
            elif key == "has_core_ideology":
                ok = v.removeprefix("ideology:") in self.held
            elif key.startswith("te_pa_gen_odb_") and op == ">=":
                ok = self.value(key) >= float(v)
            elif key == "owner" or key == "AND":
                ok = self.holds(v)
            elif key == "has_law":
                ok = v.removeprefix("law_type:") in self.in_force
            elif key == "has_journal_entry":
                ok = v in self.entries
            elif key == "NOT":
                assert len(list(items(v))) == 1, "a NOT of one trigger"
                ok = not self.holds(v)
            elif key == "OR":
                ok = any(self.holds({k: (o, x)}) for k, o, x in items(v))
            elif key == "any_law":
                body = dict((k, x) for k, o, x in items(v))
                assert body.get("law_is_available") == "yes", body
                ok = body["type"].removeprefix("law_type:") in self.available
            elif key == "te_pa_said_no":
                # Not Now and No (2026-12-17): no law the government said No to in these worked cases
                ok = False
            elif key.startswith("te_pa_gen_law_open_") and v == "yes":
                law = key.removeprefix("te_pa_gen_law_open_")
                ok = law not in self.in_force and law in self.available
            else:
                raise AssertionError(f"unmodeled trigger {key} {op} {v}")
            if not ok:
                return False
        return True


def best(movement: str, held: set, in_force: set, available=None, entries: frozenset = frozenset()) -> int:
    available = set(law_groups()) if available is None else available
    return int(Best(movement, held, in_force, available, entries).value("te_pa_gen_od_best"))


def content(movement: str, ideology: str) -> set:
    """A country where each of the type's groups has the law the ideology rates highest in force (the first by name of
    those tied), and each ladder the type moves along its last rung (the broadest law for a widening type, the
    narrowest for a narrowing one): an organization of the type holding the ideology has nothing to ask for."""
    out = set()
    for group in cfg.ORG_DEMAND_GROUPS[movement][0]:
        laws = group_laws(group)
        direction = way(movement, group)
        if direction:
            out |= set(cfg.ORG_DEMAND_LADDERS[group][-1 if direction == "widen" else 0][:1])
        else:
            out.add(max(laws, key=lambda law: (stance(ideology, law), -laws.index(law))))
    return out


def with_law(in_force: set, law: str) -> set:
    """The laws in force with the law in its group in place of the one there."""
    group = law_groups()[law]
    return {x for x in in_force if law_groups()[x] != group} | {law}


def law_of(n: int):
    return cfg.ORG_DEMAND_LAWS[n - 1] if n else None


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class ModelTest(unittest.TestCase):
    def test_the_generated_choice_is_the_rule(self):
        # every hosted type, each ideology it may hold, random countries (one law in force a group, a fifth of the laws
        # closed): the generated choice is the model's, and a law it names is in the type's cause, open, and passes the
        # Demand's own bar (te_pa_gen_od_barred)
        rng = random.Random(20261204)
        groups_all = sorted({g for groups, _why in cfg.ORG_DEMAND_GROUPS.values() for g in groups})
        laws_by_group = {g: group_laws(g) for g in groups_all}
        every = set(law_groups())
        checked = asked = 0
        for movement in cfg.MA_HOSTED:
            *cores, own = options(movement)
            for ideology in options(movement):
                held = {own, ideology}
                for _ in range(12):
                    in_force = {rng.choice(laws) for laws in laws_by_group.values() if laws}
                    available = {law for law in every if rng.random() > 0.2}
                    # half the countries run the type's journal entry, where it has one (slice D's exclusion)
                    entry = cfg.ORG_DEMAND_ENTRY_EXCLUDES.get(movement, (None,))[0]
                    entries = frozenset({entry}) if entry and rng.random() < 0.5 else frozenset()
                    with self.subTest(movement=movement, ideology=ideology, in_force=sorted(in_force),
                                      entries=sorted(entries)):
                        got = best(movement, held, in_force, available, entries)
                        self.assertEqual(got, model(movement, held, in_force, available, entries),
                                         law_of(got))
                        checked += 1
                        if got:
                            asked += 1
                            law = law_of(got)
                            self.assertIn(law_groups()[law], cfg.ORG_DEMAND_GROUPS[movement][0])
                            self.assertNotIn(law, in_force)
                            self.assertIn(law, available)
                            self.assertFalse(barred(movement, law, in_force))
        self.assertGreater(asked, checked // 2)  # most random countries leave a type something to ask for

    def test_each_value_names_its_pair_and_a_number_below_the_step(self):
        # each te_pa_gen_odb_<ideology>_<group> is level x 1000 + a number in ORG_DEMAND_LAWS, the law in its group
        source = text(GEN_VALUES)
        names = re.findall(r"^(te_pa_gen_odb_\w+) = \{", source, re.M)
        self.assertGreater(len(names), 50)
        self.assertLess(len(cfg.ORG_DEMAND_LAWS), STEP)
        for name in names:
            body = block(GEN_VALUES, name)
            bare = re.sub(r"_(?:widen|narrow)$", "", name)
            group = next(g for g in law_groups().values() if g and bare.endswith("_" + g.removeprefix("lawgroup_")))
            for value in map(int, re.findall(r"\bvalue = (\d+) \}", body)):
                with self.subTest(name=name, value=value):
                    self.assertIn(value // STEP, (3, 4, 5))
                    self.assertEqual(law_groups()[law_of(value % STEP)], group)

    def test_the_choice_reads_no_people(self):
        # a Demand names a law, never a people (pa_identity_audit reads these definitions too)
        for name in ["te_pa_gen_od_best", *re.findall(r"^(te_pa_gen_odb_\w+) = \{", text(GEN_VALUES), re.M)]:
            reads = re.sub(r"te_pa_said_no = \{ LAW = law_[\w-]+ \}|law_type:law_[\w-]+|ideology:ideology_\w+|te_pa_gen_odb_\w+|te_pa_gen_law_open_\w+", "",
                           block(GEN_VALUES, name))
            with self.subTest(name=name):
                self.assertIsNone(re.search(r"\b(?:cu|rel):|culture|religion|acceptance|homeland", reads))


class WorkedCaseTest(unittest.TestCase):
    def test_the_religious_minority_asks_for_its_faith_then_its_standing(self):
        # its movement most desires Primogeniture (an inheritance law): barred to its type, so the fallback asks, in
        # its cause's order: the faith's place, then its people's treatment and acceptance, then schools and self-rule
        movement, ideology = "movement_religious_minority", "ideology_traditionalist_minoritarian_movement"
        country = content(movement, ideology)
        self.assertTrue(barred(movement, "law_primogeniture", country))
        self.assertEqual(best(movement, {ideology}, country), 0)
        # a church law first, before Devolved Administration, which its ideology rates higher
        unitary = with_law(with_law(country, "law_unitary_state"), "law_state_religion")
        self.assertEqual(stance(ideology, "law_devolution"), 2)
        self.assertEqual(law_of(best(movement, {ideology}, unitary)), "law_total_separation")
        self.assertEqual(law_of(best(movement, {ideology}, with_law(country, "law_no_ministry_of_religion"))),
                         "law_ministry_of_religion")
        # its faith's place settled: a broader minority-rights law, which its ideology does not rate at all
        harsh = with_law(with_law(country, "law_minority_rights_discrimination"), "law_unitary_state")
        law = law_of(best(movement, {ideology}, harsh))
        self.assertEqual(law_groups()[law], "lawgroup_minority_rights")
        self.assertGreater(rung("lawgroup_minority_rights", law),
                           rung("lawgroup_minority_rights", "law_minority_rights_discrimination"))
        # then self-rule
        self.assertEqual(law_of(best(movement, {ideology}, with_law(country, "law_unitary_state"))), "law_devolution")
        closed = set(law_groups()) - {"law_devolution"}
        self.assertEqual(law_of(best(movement, {ideology}, with_law(country, "law_unitary_state"), closed)),
                         "law_feudal_contracts")
        # never the other way: the state religion or a law its ideology rates below neutral
        for law in ("law_state_religion", "law_state_atheism", "law_unitary_state", "law_religious_schools"):
            for start in (country, unitary, harsh):
                with self.subTest(law=law):
                    self.assertNotEqual(law_of(best(movement, {ideology}, start)), law)

    def test_a_neutral_law_counts_only_where_no_group_has_a_better_one(self):
        # pass B: Public Schools (neutral, above Religious Schools) only once every group earlier and later has nothing
        # it approves; Devolved Administration, later in the cause, comes first
        movement, ideology = "movement_religious_minority", "ideology_traditionalist_minoritarian_movement"
        country = with_law(content(movement, ideology), "law_religious_schools")
        self.assertEqual(law_of(best(movement, {ideology}, country)), "law_public_schools")
        self.assertEqual(law_of(best(movement, {ideology}, with_law(country, "law_unitary_state"))), "law_devolution")

    def test_a_cultural_minority_under_racialized_citizenship_asks_broader(self):
        # its treatment first: a broader minority-rights law, for each pluralist ideology it may hold
        movement = "movement_cultural_minority"
        for ideology in options(movement):
            country = with_law(with_law(content(movement, ideology), "law_racial_segregation"),
                               "law_minority_rights_ghettoization")
            with self.subTest(ideology=ideology):
                law = law_of(best(movement, {options(movement)[-1], ideology}, country))
                self.assertEqual(law_groups()[law], "lawgroup_minority_rights")
                self.assertGreater(rung("lawgroup_minority_rights", law),
                                   rung("lawgroup_minority_rights", "law_minority_rights_ghettoization"))
        # the base ideology under Racialized Citizenship, its minority rights already at Affirmative Action: the next
        # broader citizenship law, Cultural Exclusion, which it rates only neutral, never the narrower National
        # Supremacy it approves
        base = options(movement)[-1]
        country = with_law(with_law(content(movement, base), "law_racial_segregation"),
                           "law_minority_rights_affirmative_action")
        self.assertEqual(stance(base, "law_cultural_exclusion"), 0)
        self.assertEqual(stance(base, "law_national_supremacy"), 1)
        self.assertEqual(law_of(best(movement, {base}, country)), "law_cultural_exclusion")
        # at the top of both ladders it asks nothing: vanilla's pluralist ideologies rate no language, school or
        # state-power law, and those groups have no breadth ladder, so nothing gives it a direction there
        for ideology in options(movement):
            for group in ("lawgroup_language_policy", "lawgroup_education_system", "lawgroup_state_power"):
                self.assertEqual({stance(ideology, law) for law in group_laws(group)}, {0}, (ideology, group))
        self.assertEqual(best(movement, {base}, content(movement, base)), 0)

    def test_a_fascist_asks_narrower(self):
        movement, ideology = "movement_fascist", "ideology_fascist_movement"
        for start in ("law_multicultural", "law_cultural_exclusion", "law_racial_segregation", "law_subjecthood"):
            country = with_law(content(movement, ideology), start)
            with self.subTest(start=start):
                law = law_of(best(movement, {ideology}, country))
                self.assertEqual(law_groups()[law], "lawgroup_citizenship")
                self.assertLess(rung("lawgroup_citizenship", law), rung("lawgroup_citizenship", start))
        # at Ethnostate already, its minority-rights ask is narrower too
        country = with_law(content(movement, ideology), "law_minority_rights_protection")
        law = law_of(best(movement, {ideology}, country))
        self.assertLess(rung("lawgroup_minority_rights", law), rung("lawgroup_minority_rights",
                                                                   "law_minority_rights_protection"))
        # its ranking of peoples comes before one-party rule, which it rates as highly
        country = with_law(with_law(content(movement, ideology), "law_multicultural"), "law_universal_suffrage")
        self.assertEqual(law_of(best(movement, {ideology}, country)), "law_ethnostate")

    def test_the_union_asks_for_a_labor_law_when_its_movement_wants_suffrage(self):
        movement, ideology = "movement_labor", "ideology_labor_movement"
        country = with_law(with_law(content(movement, ideology), "law_combination_acts"), "law_census_voting")
        self.assertTrue(barred(movement, "law_universal_suffrage", country))
        law = law_of(best(movement, {ideology}, country))
        self.assertEqual(law, "law_factory_councils")
        self.assertIn(law_groups()[law], cfg.LABOR_LAW_GROUPS)
        # its labor groups before welfare: Workers' Protections (approved) before Post-Scarcity (strongly approved)
        country = with_law(with_law(content(movement, ideology), "law_regulatory_bodies"), "law_poor_laws")
        self.assertEqual(stance(ideology, "law_post-scarcity"), 2)
        self.assertEqual(law_of(best(movement, {ideology}, country)), "law_worker_protections")

    def test_a_content_organization_has_none(self):
        # each hosted type with each ideology it may hold, in a country at the laws it rates highest
        for movement in cfg.MA_HOSTED:
            for ideology in options(movement):
                with self.subTest(movement=movement, ideology=ideology):
                    self.assertEqual(best(movement, {options(movement)[-1], ideology},
                                          content(movement, ideology)), 0)

    def test_an_unknown_ideology_reads_the_types_own(self):
        # a cultural minority holding none of the cores reads its own ideology (the self-check's fallback)
        movement = "movement_cultural_minority"
        base = options(movement)[-1]
        country = with_law(content(movement, base), "law_ethnostate")
        self.assertEqual(best(movement, set(), country), best(movement, {base}, country))


class WiringTest(unittest.TestCase):
    def test_the_turn_falls_back_only_where_no_demand_counts(self):
        turn = one_line(ORGV_EFFECTS, "te_pa_orgv_turn")
        # slice D: a law its type's running journal entry settles drops out with the barred ones
        # Not Now and No (2026-12-17): a law the government said No to drops out too
        gate = turn.index("te_pa_gen_od_barred = { VAR = te_pa_org_demand } te_pa_gen_od_entry_barred = { VAR = "
                          "te_pa_org_demand } te_pa_gen_od_said_no = { VAR = te_pa_org_demand } } } "
                          "te_pa_drop = { VAR = te_pa_org_demand }")
        fallback = turn.index("if = { limit = { NOT = { has_variable = te_pa_org_demand } } set_variable = { name = "
                              "te_pa_org_demand value = te_pa_gen_od_best } if = { limit = { var:te_pa_org_demand < 1 "
                              "} te_pa_drop = { VAR = te_pa_org_demand } } }")
        self.assertLess(gate, fallback)
        self.assertLess(fallback, turn.index("NOT = { has_global_variable = te_pa_sc_od_ideology }"))
        self.assertLess(fallback, turn.index("te_pa_orgv_choose_goal = yes"))

    def test_the_cost_reads_the_demand(self):
        # Recognize's and Terms' cost: the governing groups against the Demand, not the movement's raw most desired law
        hostile = one_line(OSA_EFFECTS, "te_pa_osa_hostile_govt")
        self.assertNotIn("most_desired_law", hostile)
        self.assertIn("limit = { has_variable = te_pa_org_demand }", hostile)
        self.assertIn("te_pa_gen_od_ig_hostile = { MV = te_pa_osa_dmv }", hostile)
        self.assertLess(hostile.index("save_scope_as = te_pa_osa_dmv"), hostile.index("every_interest_group"))
        count = one_line(PT_VALUES, "te_pa_org_pt_demand_hostile_n")
        self.assertNotIn("most_desired_law", count)
        self.assertIn("value = te_pa_gen_od_hostile_n", count)
        trig = re.findall(r"AND = \{ scope:\$MV\$ = \{ var:te_pa_org_demand \?= (\d+) \} law_stance = \{ law = "
                          r"law_type:(law_[\w-]+) value < neutral \} \}", block(GEN_TRIGGERS, "te_pa_gen_od_ig_hostile"))
        value = re.findall(r"var:te_pa_org_demand \?= (\d+) \} owner = \{ every_interest_group = \{ limit = \{ "
                           r"is_in_government = yes law_stance = \{ law = law_type:(law_[\w-]+) value < neutral \} \} "
                           r"add = 1 \} \} \}", block(GEN_VALUES, "te_pa_gen_od_hostile_n"))
        expected = [(str(n), law) for n, law in enumerate(cfg.ORG_DEMAND_LAWS, 1)]
        self.assertEqual(trig, expected)
        self.assertEqual(value, expected)

    def test_what_it_asks_for_is_its_demand(self):
        # the follow-up's three readers of "what it asks for": the demand term of militancy and the shut-out test read
        # te_pa_org_content (no Demand after its turn, or its Demand passed; its movement's most desired law before it
        # or for a type that takes no turn), Labor's Share whether its Demand is a labor law
        content = one_line("common/scripted_triggers/te_pa_org_triggers.txt", "te_pa_org_content")
        self.assertIn("AND = { has_variable = te_pa_goal OR = { NOT = { has_variable = te_pa_org_demand } "
                      "te_pa_gen_od_in_force = { VAR = te_pa_org_demand } } }", content)
        self.assertIn("AND = { NOT = { has_variable = te_pa_goal } NOT = { exists = most_desired_law } }", content)
        self.assertIn("te_pa_org_content = yes", one_line("common/script_values/te_pa_org_values.txt",
                                                          "te_pa_ml_demand_value"))
        self.assertIn("te_pa_org_content = yes", one_line("common/scripted_triggers/te_pa_org_triggers.txt",
                                                          "te_pa_org_not_shut"))
        share = one_line("common/script_values/te_pa_orgv_values.txt", "te_pa_p_o_share_value")
        self.assertIn("te_pa_gen_od_labor = { VAR = te_pa_org_demand }", share)
        self.assertNotIn("most_desired_law", share)
        labor = [int(n) for n in re.findall(r"var:\$VAR\$ \?= (\d+)", block(GEN_TRIGGERS, "te_pa_gen_od_labor"))]
        self.assertEqual(labor, [n for n, law in enumerate(cfg.ORG_DEMAND_LAWS, 1)
                                 if law_groups()[law] in cfg.LABOR_LAW_GROUPS])
        self.assertGreater(len(labor), 4)
        # te_pa_goal is written at every turn, so "after its first turn" reads it
        self.assertIn("set_variable = { name = te_pa_goal value = local_var:te_pa_best_g }",
                      text(ORGV_EFFECTS))

    def test_the_page_says_when_there_is_none(self):
        gui = pa_gui(ROOT)
        m = re.search(r"te_pa_line = \{\s*visible = \"([^\"]*)\"\s*text = \"te_pa_org_page_no_demand\"", gui)
        self.assertIsNotNone(m)
        self.assertIn("GetVariableValue('te_pa_r_ogoal'), '(CFixedPoint)0'", m.group(1))
        self.assertIn("Not( GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_odemand')", m.group(1))
        loc = text("localization/english/te_miscellaneous_l_english.yml")
        line = re.search(r'^ te_pa_org_page_no_demand:0 "(.*)"$', loc, re.M)
        self.assertIsNotNone(line)
        self.assertTrue(line.group(1).startswith("The organization has no Demand."))
        self.assertNotIn(";", line.group(1))

    def test_the_concept_names_the_fallback(self):
        loc = text("localization/english/te_concepts_l_english.yml")
        line = re.search(r'^ concept_te_pa_org_goal_demand_desc:0 "(.*)"$', loc, re.M).group(1)
        self.assertIn("If not, it is a law of its cause, chosen by the cause's priorities.", line)
        self.assertIn("When at Moderate or Militant, the organization petitions", line)


class SelfCheckTest(unittest.TestCase):
    def test_the_self_check_can_fail(self):
        body = one_line(ORGV_EFFECTS, "te_pa_orgv_turn")
        self.assertIn("NOT = { has_global_variable = te_pa_sc_od_ideology } te_pa_gen_od_ideology_several = yes", body)
        self.assertIn("te_pa_gen_od_ideology_read = yes NOT = { has_core_ideology = ideology:ideology_labor_movement }", body)
        self.assertIn("TE_SELF_CHECK OK od_movement_ideology", body)
        self.assertIn("TE_SELF_CHECK BROKEN od_movement_ideology", body)
        # the labor ideology, its false read, is held by no type the check reads
        several = [m for m in cfg.MA_HOSTED if len(options(m)) > 1]
        self.assertIn("movement_cultural_minority", several)
        self.assertTrue(all("ideology_labor_movement" not in options(m) for m in several))
        read = one_line(GEN_TRIGGERS, "te_pa_gen_od_ideology_read")
        pop = one_line(GEN_TRIGGERS, "te_pa_gen_od_ideology_several")
        for movement in several:
            with self.subTest(movement=movement):
                tests = " ".join(f"has_core_ideology = ideology:{i}" for i in options(movement))
                self.assertIn(f"AND = {{ is_political_movement_type = {movement} OR = {{ {tests} }} }}", read)
                self.assertIn(f"is_political_movement_type = {movement}", pop)

    def test_the_play_test_items(self):
        source = text("docs/testing/private-actors-playtest.md")
        self.assertIn("(items 626 to 630; 2026-12-04)", source)
        for item, words in ((626, "te_pa_gen_od_best"), (627, "Devolved Administration"), (628, "Assimilatory or Universal"),
                            (629, "has no Demand"), (630, "Recognize")):
            with self.subTest(item=item):
                entry = re.search(rf"(?ms)^{item}\. (.*?)(?=^\d+\. |^#|\Z)", source)
                self.assertIsNotNone(entry)
                self.assertIn(words, entry.group(1))
        self.assertIn("od_movement_ideology", source)


if __name__ == "__main__":
    unittest.main()
