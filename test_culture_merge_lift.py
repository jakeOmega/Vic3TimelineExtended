"""The culture merges' lift of the new-community penalty (2026-12-04), run.

A culture's first people in a state found a community that starts 40 points below the culture's acceptance in the
country and climbs back a point a year (the mod's CULTURAL_COMMUNITY_ACCEPTANCE_DELTA_ON_SPAWN and _DECAY_PER_MONTH). A
merge's result is such a newcomer in every state its conversion reaches, and where it is not a primary culture the
engine sends its pops on to an older culture of the same heritage group (docs/systems/mod_systems/culture_merges.md
§ The New-Community Penalty). The yearly conversion (te_cm_convert_part) and the switch (te_cm_switch_part) mark each
state they convert pops in (te_cm_mark_lift), and the global monthly pulse lifts the result's community there to 0
(te_cm_lift_marked, te_cm_lift_community): once a culture a state, only where the community exists, only where the
delta is below 0.

The interpreter is test_assimilation_cultures_pass's, given the merges' files and what they use beyond the
assimilation pass: `cu:` literals, global and scope variables, `every_state`, `every_country` and `every_in_list`. A
community is modeled apart from the pops (World.deltas holds a delta for each community there is), so a conversion can
found one at once or leave it for a later tick, and an add can be seen by a later read in the same effect or not.

`clear_variable_list` is run both ways: as deleting the list, and as the engine's doc words it ("Empties the list"),
leaving an empty list that `has_variable_list` still finds. Each class that runs the lift has an `...Emptied` twin.

Run: python3 -m pytest test_culture_merge_lift.py
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import test_assimilation_cultures_pass as hc  # noqa: E402
from test_assimilation_cultures_pass import Interp, Node, NotModeled, ScriptBug, World, top_level  # noqa: E402
from test_culture_merge_census import block, squash, text_of  # noqa: E402

MERGE_EFFECTS = ROOT / "common/scripted_effects/te_culture_merge_effects.txt"
MERGE_VALUES = ROOT / "common/script_values/te_culture_merge_values.txt"
MERGE_ON_ACTIONS = ROOT / "common/on_actions/te_culture_merge_on_actions.txt"

SPAWN = -40.0   # the mod's CULTURAL_COMMUNITY_ACCEPTANCE_DELTA_ON_SPAWN, -0.4 of 100
SELF_CHECK = re.compile(r"^te_cm_chk_")
GLOBAL = "GLOBAL"   # the scope of the global monthly pulse, which has none


class MergeScript(hc.Script):
    def __init__(self):
        self.effects = top_level(MERGE_EFFECTS)
        self.triggers = {}
        self.values = top_level(MERGE_VALUES)
        self._parsed = {}


_SCRIPT = None


def script():
    global _SCRIPT
    if _SCRIPT is None:
        _SCRIPT = MergeScript()
    return _SCRIPT


def tearDownModule():
    global _SCRIPT
    _SCRIPT = None


class MergeWorld(World):
    """`deltas` holds a delta for each community there is. A conversion into a culture with no community in the state
    founds one at SPAWN, at once when `found_at_once` and the state is not in `late_states`, else only when the test
    calls found_late()."""

    def __init__(self, found_at_once=True, late_states=()):
        super().__init__()
        self.found_at_once = found_at_once
        self.late_states = set(late_states)
        self.unfounded = []
        self.add(GLOBAL, "none")

    def found(self, state, culture):
        if (state, culture) in self.deltas or (state, culture) in self.unfounded:
            return
        if self.found_at_once and state not in self.late_states:
            self.deltas[(state, culture)] = SPAWN
        else:
            self.unfounded.append((state, culture))

    def found_late(self):
        for key in self.unfounded:
            self.deltas[key] = SPAWN
        self.unfounded = []


class MergeInterp(Interp):
    """With `adds_seen` off, an add_acceptance lands only when the effect has run (apply_adds), as if a read in the
    same effect could not see it: the lift must then still add once. With `clear_empties` on, clear_variable_list
    leaves an empty list behind, which has_variable_list still finds; off, it deletes the list. `triggers` stands in
    for scripted triggers such as te_cm_system_enabled, which the lift must not read."""

    def __init__(self, world, adds_seen=True, globals_=None, clear_empties=False, triggers=None):
        super().__init__(script(), world, triggers=triggers)
        self.adds_seen = adds_seen
        self.clear_empties = clear_empties
        self.pending_adds = []
        self.globals = dict(globals_ or {})
        self.vars = {}          # (entity, name) -> value
        self.chk_calls = []     # (self-check effect, scope)

    # -- effects --

    def effect(self, n, stack):
        k, cur = n.key, stack[-1]
        if k == "set_global_variable":
            name, value = n.child("name"), n.child("value")
            if n.children is None or name is None or value is None or len(n.children) != 2:
                raise NotModeled(f"set_global_variable in a form other than {{ name = X value = Y }}: {n!r}")
            self.globals[name.value] = value.value
        elif k == "remove_global_variable":
            if n.value not in self.globals:
                raise ScriptBug(f"remove_global_variable = {n.value}, which is not set")
            del self.globals[n.value]
        elif k == "set_variable":
            name, value = n.child("name"), n.child("value")
            if n.children is None or name is None or value is None or len(n.children) != 2:
                raise NotModeled(f"set_variable in a form other than {{ name = X value = Y }}: {n!r}")
            self.vars[(cur, name.value)] = self.operand(value, stack)
        elif k == "change_variable":
            name, add = n.child("name"), n.child("add")
            if n.children is None or name is None or add is None or len(n.children) != 2:
                raise NotModeled(f"change_variable in a form other than {{ name = X add = Y }}: {n!r}")
            if (cur, name.value) not in self.vars:
                raise ScriptBug(f"change_variable on {name.value}, unset on {cur}")
            self.vars[(cur, name.value)] += self.operand(add, stack)
        elif k == "remove_variable":
            if (cur, n.value) not in self.vars:
                raise ScriptBug(f"remove_variable = {n.value}, unset on {cur}")
            del self.vars[(cur, n.value)]
        elif k in ("every_state", "every_country"):
            kind = k[len("every_"):]
            self.walk([e.id for e in self.world.of_kind(kind)], n, stack)
        elif k == "every_in_list":
            variable = n.child("variable")
            if n.children is None or variable is None:
                raise NotModeled(f"every_in_list with no variable: {n!r}")
            if (cur, variable.value) not in self.lists:
                raise ScriptBug(f"every_in_list over {variable.value}, a list {cur} lacks")
            self.walk(list(self.lists[(cur, variable.value)]), n, stack, skip=("variable",))
        elif k == "add_to_variable_list":
            # Appended even when already listed: whether the engine's list keeps a target once is unread, so the
            # script must not add one twice.
            name, target = n.child("name"), n.child("target")
            if n.children is None or name is None or target is None or len(n.children) != 2:
                raise NotModeled(f"add_to_variable_list in a form other than {{ name = X target = Y }}: {n!r}")
            self.lists.setdefault((cur, name.value), []).append(self.resolve(target.value, stack, reading=True))
        elif k == "clear_variable_list" and self.clear_empties:
            if (cur, n.value) not in self.lists:
                raise ScriptBug(f"clear_variable_list = {n.value} on a {self.ent(cur).kind} with no such list")
            self.lists[(cur, n.value)] = []
        elif k.startswith("te_cm_"):
            self.call_effect(k, n, stack)
        else:
            super().effect(n, stack)

    def walk(self, items, n, stack, skip=()):
        self.walks.append((n.key, stack[-1], tuple(self.callstack), tuple(stack)))
        limit = n.child("limit")
        body = [c for c in n.children if c.key != "limit" and c.key not in skip]
        for item in items:
            inner = stack + [item]
            if limit is None or self.holds(limit.children, inner):
                self.run(body, inner)

    def call_effect(self, name, n, stack):
        if SELF_CHECK.match(name):
            self.call_args(name, n, "effect")
            self.chk_calls.append((name, stack[-1]))
            return
        super().call_effect(name, n, stack)

    def change_pop_culture(self, n, stack):
        cur = stack[-1]
        pop = self.ent(cur)
        if pop.kind != "pop":
            raise ScriptBug(f"change_pop_culture in {pop.kind} scope")
        target, value = n.child("target"), n.child("value")
        if n.children is None or len(n.children) != 2 or target is None or value is None or value.children is not None:
            raise NotModeled(f"change_pop_culture in a form other than {{ target = X value = Y }}: {n!r}")
        culture = self.resolve(target.value, stack, reading=True)
        if self.ent(culture).kind != "culture":
            raise ScriptBug(f"change_pop_culture into a {self.ent(culture).kind}")
        self.conversions.append((cur, culture, value.value))
        if value.value == "1":
            pop.culture = culture
        else:
            self.world.pop(f"{cur}>{culture}#{len(self.conversions)}", pop.state, culture, size=10)
        self.world.found(pop.state, culture)

    def add_acceptance(self, n, stack):
        cur = stack[-1]
        if self.ent(cur).kind != "state":
            raise ScriptBug(f"add_acceptance in {self.ent(cur).kind} scope")
        target, value = n.child("target"), n.child("value")
        if n.children is None or len(n.children) != 2 or target is None or value is None:
            raise NotModeled(f"add_acceptance in a form other than {{ target = X value = Y }}: {n!r}")
        culture = self.resolve(target.value, stack, reading=True)
        if (cur, culture) not in self.world.deltas:
            raise ScriptBug(f"add_acceptance on {culture}, which has no community in {cur}")
        amount = self.operand(value, stack)
        self.acceptance_adds.append((cur, culture, amount))
        if self.adds_seen:
            self.world.deltas[(cur, culture)] += amount
        else:
            self.pending_adds.append((cur, culture, amount))

    def apply_adds(self):
        for state, culture, amount in self.pending_adds:
            self.world.deltas[(state, culture)] += amount
        self.pending_adds = []

    # -- triggers --

    def holds_one(self, n, stack):
        k = n.key
        if k == "has_global_variable":
            return n.value in self.globals
        if k == "has_variable":
            return (stack[-1], n.value) in self.vars
        if k in self.stand_in_triggers:
            return self.call_trigger(k, n, stack)
        if k == "culture_has_community_in_state":
            culture = hc._culture_scope(self, stack, k)
            state = hc._target(self, n, stack, "state")
            return (state.id, culture.id) in self.world.deltas
        if n.children is None and n.value and n.value.startswith("cu:") and hc.is_scope_path(k):
            if n.op != "=":
                raise NotModeled(f"{n!r}")
            return self.resolve(k, stack) == self.resolve(n.value, stack, reading=True)
        return super().holds_one(n, stack)

    def compare(self, n, stack):
        if n.op == "?=" and n.key.startswith("var:") and (stack[-1], n.key[len("var:"):]) not in self.vars:
            return False
        return super().compare(n, stack)

    # -- scopes and values --

    def resolve(self, path, stack, reading=False):
        if path.startswith("cu:"):
            culture = path[len("cu:"):]
            if culture not in self.world.ents or self.ent(culture).kind != "culture":
                raise ScriptBug(f"{path}: no such culture in the world")
            return culture
        return super().resolve(path, stack, reading)

    def is_value_read(self, token):
        return token.startswith("var:") or super().is_value_read(token)

    def read_last(self, name, stack):
        cur = stack[-1]
        if name.startswith("var:"):
            if (cur, name[len("var:"):]) not in self.vars:
                raise ScriptBug(f"a read of {name}, unset on {cur}")
            return float(self.vars[(cur, name[len("var:"):])])
        m = hc._DELTA_READ.fullmatch(name)
        if m:
            if self.ent(cur).kind != "state":
                raise ScriptBug(f"cultural_acceptance_delta read on a {self.ent(cur).kind}")
            culture = self.resolve(m.group(1), stack, reading=True)
            if (cur, culture) not in self.world.deltas:
                raise ScriptBug(f"cultural_acceptance_delta of {culture}, which has no community in {cur}")
            return float(self.world.deltas[(cur, culture)])
        return super().read_last(name, stack)


def world(found_at_once=True, parts=("north_german",), states=("S1", "S2"), result="cm_german", late_states=()):
    """A starter, GER, holding `states`, each with two pops of every part in `parts` and one of an old culture of the
    same heritage group, Polish; a state S_EMPTY of GER's holds Polish only; a foreign country, USA, holds S_USA with
    one pop of the first part. The result's community comes a tick late in `late_states` (or everywhere, without
    `found_at_once`)."""
    w = MergeWorld(found_at_once, late_states)
    w.culture(result, "european", "l_german")
    w.culture("polish", "european", "l_polish")
    for part in parts:
        w.culture(part, "european", "l_german")
    w.country("GER", [result] + list(parts), capital=states[0])
    w.country("USA", ["polish"])
    for sid in states + ("S_EMPTY",):
        w.state(sid, "GER")
        w.pop(f"OLD_{sid}", sid, "polish")
        w.deltas[(sid, "polish")] = 0.0
        if sid == "S_EMPTY":
            continue
        for part in parts:
            for n in range(2):
                w.pop(f"P_{part}_{sid}_{n}", sid, part)
            w.deltas[(sid, part)] = 0.0
    w.state("S_USA", "USA")
    w.pop("P_USA", "S_USA", parts[0])
    w.deltas[("S_USA", parts[0])] = SPAWN
    return w


def conversion_walk(effect, args):
    """The pop walk of a conversion helper, as the engine would read it with these arguments: the every_scope_pop (or
    the every_country around it) whose body converts pops."""
    def find(nodes):
        for node in nodes:
            if node.children is None:
                continue
            if node.key in ("every_scope_pop", "every_country") and "change_pop_culture" in squash(repr_nodes(node.children)):
                return node
            found = find(node.children)
            if found is not None:
                return found
        return None

    node = find(script().body("effect", effect, args))
    if node is None:
        raise AssertionError(f"{effect} has no conversion walk")
    return node


def repr_nodes(nodes):
    out = []
    for n in nodes:
        out.append(n.key or "")
        if n.children is not None:
            out.append(repr_nodes(n.children))
    return " ".join(out)


CONVERT_ARGS = {"MERGE": "german", "CULTURE": "north_german", "RESULT": "cm_german", "TIER": "1"}
SWITCH_ARGS = {"MERGE": "german", "CULTURE": "north_german", "RESULT": "cm_german"}


def run_convert(interp, culture="north_german", country="GER"):
    args = dict(CONVERT_ARGS, CULTURE=culture)
    interp.run([conversion_walk("te_cm_convert_part", args)], [country])


def run_switch(interp, culture="north_german"):
    args = dict(SWITCH_ARGS, CULTURE=culture)
    interp.run([conversion_walk("te_cm_switch_part", args)], [GLOBAL])


def run_monthly(interp):
    interp.run_effect("te_cm_lift_marked", [GLOBAL])


def due(interp, state):
    """The cultures on a state's te_cm_lift_due: [] for a list deleted or emptied alike."""
    return interp.lists.get((state, "te_cm_lift_due"), [])


class Both:
    """Builds the interpreter with clear_variable_list as a delete; the `...Emptied` twin of each class as an empty
    list that is still there."""
    CLEAR_EMPTIES = False

    def interp(self, w, **kw):
        return MergeInterp(w, clear_empties=self.CLEAR_EMPTIES, **kw)


class MarkTest(Both, unittest.TestCase):
    """The conversion walks mark each state they convert pops in, once for the result, and raise the pending flag."""

    def test_the_yearly_conversion_marks_each_state_it_converts_in(self):
        w = world()
        interp = self.interp(w)
        run_convert(interp)
        self.assertEqual(len(interp.conversions), 4)
        self.assertEqual(due(interp, "S1"), ["cm_german"])
        self.assertEqual(due(interp, "S2"), ["cm_german"])
        self.assertEqual(due(interp, "S_EMPTY"), [])
        self.assertEqual(due(interp, "S_USA"), [])   # not GER's: its pops are not converted
        self.assertIn("te_cm_lift_pending", interp.globals)

    def test_two_parts_of_one_merge_mark_a_state_once(self):
        w = world(parts=("north_german", "south_german"))
        interp = self.interp(w)
        run_convert(interp, "north_german")
        run_convert(interp, "south_german")
        self.assertEqual(due(interp, "S1"), ["cm_german"])

    def test_the_switch_marks_every_country_s_states(self):
        w = world()
        interp = self.interp(w)
        run_switch(interp)
        self.assertEqual({p for p, _, _ in interp.conversions}, {"P_north_german_S1_0", "P_north_german_S1_1",
                                                                "P_north_german_S2_0", "P_north_german_S2_1", "P_USA"})
        self.assertEqual({v for _, _, v in interp.conversions}, {"1"})
        for sid in ("S1", "S2", "S_USA"):
            self.assertEqual(due(interp, sid), ["cm_german"], sid)
        self.assertEqual(due(interp, "S_EMPTY"), [])

    def test_the_mark_comes_after_the_conversion_in_the_same_pop_walk(self):
        for effect, args in (("te_cm_convert_part", CONVERT_ARGS), ("te_cm_switch_part", SWITCH_ARGS)):
            walk = conversion_walk(effect, args)
            pops = walk if walk.key == "every_scope_pop" else walk.child("every_scope_pop")
            keys = [c.key for c in pops.children]
            self.assertEqual(keys, ["limit", "change_pop_culture", "state"], effect)
            state = pops.child("state")
            self.assertEqual(len(state.children), 1, effect)
            call = state.children[0]
            self.assertEqual((call.key, [(a.key, a.value) for a in call.children]),
                             ("te_cm_mark_lift", [("RESULT", "cm_german")]), effect)
            self.assertEqual(pops.child("change_pop_culture").child("target").value, "cu:cm_german", effect)

    def test_the_monthly_walk_of_a_switched_part_marks_nothing(self):
        # Its pops are mostly emigrants, who keep the penalty as in the base game unless a conversion walk converts into
        # the same culture in the same state (culture_merges.md § The New-Community Penalty).
        body = squash(block(text_of(MERGE_EFFECTS), "te_cm_monthly_switched_culture"))
        self.assertIn("change_pop_culture", body)
        self.assertNotIn("te_cm_mark_lift", body)
        self.assertNotIn("add_acceptance", body)


class MarkTestEmptied(MarkTest):
    CLEAR_EMPTIES = True


class LiftTest(Both, unittest.TestCase):
    """The monthly pass lifts what the walks marked, once a culture a state."""

    def converted(self, found_at_once=True, adds_seen=True, **kw):
        w = world(found_at_once, **kw)
        interp = self.interp(w, adds_seen=adds_seen)
        run_convert(interp)
        return w, interp

    def test_a_new_community_is_lifted_to_zero(self):
        w, interp = self.converted()
        self.assertEqual(w.deltas[("S1", "cm_german")], SPAWN)
        run_monthly(interp)
        self.assertEqual(sorted(interp.acceptance_adds), [("S1", "cm_german", 40.0), ("S2", "cm_german", 40.0)])
        self.assertEqual(w.deltas[("S1", "cm_german")], 0.0)
        self.assertEqual(due(interp, "S1"), [])
        self.assertNotIn("te_cm_lift_pending", interp.globals)

    def test_a_partly_faded_penalty_is_lifted_by_what_is_left(self):
        w, interp = self.converted()
        w.deltas[("S1", "cm_german")] = -12.5
        run_monthly(interp)
        self.assertIn(("S1", "cm_german", 12.5), interp.acceptance_adds)

    def test_a_community_at_zero_is_left_alone(self):
        # The yearly pass marks the same states every year: once lifted, they read 0 and nothing more is added.
        w, interp = self.converted()
        run_monthly(interp)
        run_convert(interp)
        run_monthly(interp)
        self.assertEqual(len(interp.acceptance_adds), 2)

    def test_a_penalty_back_by_next_year_is_lifted_again(self):
        # Whatever lowers the community again between two yearly passes (a law phased in, a script's add) is cleared at
        # the next pass's lift: the second year's marks must reach the monthly pass, list emptied or deleted.
        w, interp = self.converted()
        run_monthly(interp)
        w.deltas[("S1", "cm_german")] = -10.0
        run_convert(interp)
        self.assertIn("te_cm_lift_pending", interp.globals)
        run_monthly(interp)
        self.assertEqual(interp.acceptance_adds[2:], [("S1", "cm_german", 10.0)])

    def test_a_new_result_in_a_state_lifted_before_is_lifted(self):
        # A state whose list a lift has cleared, then marked for another result: under an emptied list the mark goes
        # through te_cm_mark_lift's first branch (a list there, the culture not on it), which must raise the pending flag
        # as the second does.
        w, interp = self.converted()
        run_monthly(interp)
        w.culture("cm_slavic", "european", "l_polish")
        interp.run([Node("state", "=", None, [Node("te_cm_mark_lift", "=", None, [Node("RESULT", "=", "cm_slavic")])])],
                   ["OLD_S1"])
        w.deltas[("S1", "cm_slavic")] = SPAWN
        self.assertIn("te_cm_lift_pending", interp.globals)
        run_monthly(interp)
        self.assertIn(("S1", "cm_slavic", 40.0), interp.acceptance_adds)
        self.assertEqual(w.deltas[("S1", "cm_slavic")], 0.0)

    def test_other_cultures_keep_their_penalty(self):
        # A culture no walk converted into, here a Polish community that arrived by migration, keeps it.
        w, interp = self.converted()
        w.deltas[("S1", "polish")] = SPAWN
        run_monthly(interp)
        self.assertEqual(w.deltas[("S1", "polish")], SPAWN)
        self.assertEqual({c for _, c, _ in interp.acceptance_adds}, {"cm_german"})

    def test_two_parts_into_one_result_lift_it_once_even_unseen(self):
        # Whether a read sees an add made earlier in the same effect is unread, so the add is made once a state.
        w = world(parts=("north_german", "south_german"))
        interp = self.interp(w, adds_seen=False)
        run_convert(interp, "north_german")
        run_convert(interp, "south_german")
        run_monthly(interp)
        interp.apply_adds()
        self.assertEqual(sorted(interp.acceptance_adds), [("S1", "cm_german", 40.0), ("S2", "cm_german", 40.0)])
        self.assertEqual(w.deltas[("S1", "cm_german")], 0.0)

    def test_two_results_in_one_state_are_each_lifted_once(self):
        w, interp = self.converted()
        w.culture("cm_slavic", "european", "l_polish")
        w.country("POL", ["cm_slavic"])
        interp.run([Node("state", "=", None, [Node("te_cm_mark_lift", "=", None, [Node("RESULT", "=", "cm_slavic")])])],
                   ["OLD_S1"])
        w.deltas[("S1", "cm_slavic")] = SPAWN
        run_monthly(interp)
        self.assertEqual(sorted(a for a in interp.acceptance_adds if a[0] == "S1"),
                         [("S1", "cm_german", 40.0), ("S1", "cm_slavic", 40.0)])

    def test_the_switch_lifts_the_diaspora_too(self):
        w = world()
        interp = self.interp(w)
        run_switch(interp)
        run_monthly(interp)
        self.assertIn(("S_USA", "cm_german", 40.0), interp.acceptance_adds)
        self.assertEqual(w.deltas[("S_USA", "cm_german")], 0.0)
        self.assertEqual(w.deltas[("S_USA", "north_german")], SPAWN)   # the part's own community is not touched

    def test_nothing_walks_without_a_mark(self):
        interp = self.interp(world())
        run_monthly(interp)
        self.assertEqual(interp.walks, [])
        self.assertEqual(interp.acceptance_adds, [])

    def test_the_self_check_hooks_sit_around_each_add(self):
        w, interp = self.converted()
        run_monthly(interp)
        self.assertEqual([name for name, _ in interp.chk_calls],
                         ["te_cm_chk_lift_before", "te_cm_chk_lift_after"] * 2)

    def test_the_lift_runs_with_the_rule_off(self):
        # The monthly lift finishes conversions already made, so it has no rule gate (te_cm_lift_marked's comment): a rule
        # switched off between a conversion and the next pulse still sees the marked communities lifted.
        w = world()
        interp = self.interp(w, triggers={"te_cm_system_enabled": lambda i, stack, args: False})
        run_convert(interp)
        run_monthly(interp)
        self.assertEqual(sorted(interp.acceptance_adds), [("S1", "cm_german", 40.0), ("S2", "cm_german", 40.0)])
        self.assertEqual(due(interp, "S1"), [])


class LiftTestEmptied(LiftTest):
    CLEAR_EMPTIES = True


class LateCommunityTest(Both, unittest.TestCase):
    """Whether change_pop_culture founds the community at once or a tick later is unread: a culture with people in the
    state and no community yet keeps the state's list for two more passes."""

    def test_a_community_founded_a_tick_later_is_lifted_at_the_next_pass(self):
        w = world(found_at_once=False)
        interp = self.interp(w)
        run_convert(interp)
        run_monthly(interp)
        self.assertEqual(interp.acceptance_adds, [])
        self.assertEqual(due(interp, "S1"), ["cm_german"])
        self.assertEqual(interp.vars[("S1", "te_cm_lift_tries")], 1)
        self.assertIn("te_cm_lift_pending", interp.globals)
        w.found_late()
        run_monthly(interp)
        self.assertEqual(sorted(interp.acceptance_adds), [("S1", "cm_german", 40.0), ("S2", "cm_german", 40.0)])
        self.assertEqual(due(interp, "S1"), [])
        self.assertNotIn(("S1", "te_cm_lift_tries"), interp.vars)
        self.assertNotIn("te_cm_lift_pending", interp.globals)

    def test_a_community_that_never_comes_is_given_up_after_three_passes(self):
        w = world(found_at_once=False)
        interp = self.interp(w)
        run_convert(interp)
        for expected_tries in (1, 2):
            run_monthly(interp)
            self.assertEqual(interp.vars[("S1", "te_cm_lift_tries")], expected_tries)
        run_monthly(interp)
        self.assertEqual(due(interp, "S1"), [])
        self.assertNotIn(("S1", "te_cm_lift_tries"), interp.vars)
        self.assertNotIn("te_cm_lift_pending", interp.globals)
        self.assertEqual(interp.acceptance_adds, [])

    def test_a_culture_with_neither_people_nor_community_leaves_at_once(self):
        w = world()
        interp = self.interp(w)
        run_convert(interp)
        for pop in w.of_kind("pop"):
            if pop.culture == "cm_german" and pop.state == "S1":
                w.ents["S1"].pops.remove(pop.id)
        del w.deltas[("S1", "cm_german")]
        run_monthly(interp)
        self.assertEqual(due(interp, "S1"), [])
        self.assertNotIn(("S1", "te_cm_lift_tries"), interp.vars)
        self.assertEqual(interp.acceptance_adds, [("S2", "cm_german", 40.0)])

    def test_one_state_waiting_does_not_hold_back_the_next(self):
        # Whether a state's list is kept is decided per state (te_cm_lf_keep, reset for each): a state whose community
        # comes late keeps its list, and the state walked after it, lifted at once, is cleared all the same. Both orders,
        # since a keep carried over from one state would only show in the state walked after it.
        for late, prompt in (("S1", "S2"), ("S2", "S1")):
            with self.subTest(late=late):
                w = world(late_states=(late,))
                interp = self.interp(w)
                run_convert(interp)
                run_monthly(interp)
                self.assertEqual(interp.acceptance_adds, [(prompt, "cm_german", 40.0)])
                self.assertEqual(due(interp, prompt), [])
                self.assertNotIn((prompt, "te_cm_lift_tries"), interp.vars)
                self.assertEqual(due(interp, late), ["cm_german"])
                self.assertEqual(interp.vars[(late, "te_cm_lift_tries")], 1)
                w.found_late()
                run_monthly(interp)
                self.assertEqual(interp.acceptance_adds[1:], [(late, "cm_german", 40.0)])
                self.assertEqual(due(interp, late), [])
                self.assertNotIn((late, "te_cm_lift_tries"), interp.vars)


class LateCommunityTestEmptied(LateCommunityTest):
    CLEAR_EMPTIES = True


class WiringTest(unittest.TestCase):
    def test_the_global_pulse_reads_the_check_then_lifts(self):
        body = squash(block(text_of(MERGE_ON_ACTIONS), "te_cm_fervor_on_action"))
        self.assertEqual(body.count("te_cm_lift_marked = yes"), 1)
        self.assertLess(body.index("te_cm_chk_lift = yes"), body.index("te_cm_lift_marked = yes"))
        self.assertNotIn("te_cm_system_enabled", body)   # the pops it serves were converted already

    def test_no_rule_gate_inside_the_lift(self):
        # The walks that mark stand behind the rule (the census and the yearly pass); the lift finishes what they marked,
        # so nothing in the mark, the monthly pass or the add reads the rule.
        for name in ("te_cm_mark_lift", "te_cm_lift_marked", "te_cm_lift_community"):
            body = squash(block(text_of(MERGE_EFFECTS), name))
            for word in ("te_cm_system_enabled", "has_game_rule", "te_cm_rule"):
                self.assertNotIn(word, body, name)

    def test_the_lift_is_the_assimilation_cultures_lift(self):
        # The same add as te_hc_lift_community: the negative of the community delta, read through the quoted value.
        self.assertEqual(squash(top_level(MERGE_VALUES)["te_cm_lift_delta"][1]),
                         'value = "cultural_acceptance_delta(scope:te_cm_lift)"')
        body = squash(block(text_of(MERGE_EFFECTS), "te_cm_lift_community"))
        self.assertIn("add_acceptance = { target = scope:te_cm_lift value = { value = 0 subtract = te_cm_lift_delta } }",
                      body)
        self.assertIn("scope:te_cm_lift = { culture_has_community_in_state = scope:te_cm_lift_state } "
                      "te_cm_lift_delta < 0", body)


if __name__ == "__main__":
    unittest.main()
