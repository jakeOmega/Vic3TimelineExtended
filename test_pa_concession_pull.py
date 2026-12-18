"""Private Actors, concessions: the pull on the investment AI (spec
docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.5, "What the host gets"; the owner,
2026-11-29: "could we read/parse the vanilla ai value section, add our section, and write that automatically, so a
patch just requires running the script again? ... I would lean towards doing all though, for consistency").

scripts/generators/gen_pa_concession_pull.py gives each of the 94 building types a firm's sector runs (Sector.plain:
the company flagships left out) an ai_value term that reads its building group's te_pa_pull_<group>, which the state
pulse writes where a concession draws. What is pinned here:

- every one of the 94 has one ai_value after the mod's files load, holding the pull of its group, or is listed as
  having no group (NO_GROUP); the 44 vanilla buildings the mod neither redefines nor scores get theirs from the
  generated INJECT file, the rest name te_pa_gen_ai_pull_<building> as their definition's last step; no flagship gets
  one;
- each restated vanilla body equals vanilla's parse (parses compared, not text), and where the game files are on disk,
  vanilla's file in statement order; the order hints fit the parse;
- the engine's base comes from the defines;
- the group a building reads and the groups a firm type's concession writes, so a concession pulls exactly the
  buildings its construction efficiency modifier reaches;
- the pull's line: one has_variable and one add;
- the state's side: written with the multiplier under te_pa_cn_draws, cleared before the pulse writes and wherever the
  concession modifiers come off (test_rule_off_teardown.py holds the teardown's);
- the two switches; the generator's --check; its registration.

Run: .venv/bin/python -m pytest test_pa_concession_pull.py -q
"""

import re
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from paradox_file_parser import ParadoxFileParser
from test_private_actors_basis import EFFECTS, ROOT, block, items, parse, text
from test_private_actors_draw import values as draw_values
from test_private_actors_privilege import Model

sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_pa_concession_pull as gen  # noqa: E402
import gen_private_actors as pa  # noqa: E402

# The firm buildings that read no pull: no group in their chain has a construction efficiency type. The Art Academy
# and the Tourism Industry sit under bg_arts and bg_urban_facilities (the arts firms'), the Antimatter Engine under
# bg_megastructure_capped_private alone.
NO_GROUP = {"building_antimatter_engine", "building_art_academy", "building_tourism_industry"}
# The vanilla buildings among the 94 that the mod already redefines (REPLACE:) or scores (an INJECTed ai_value): their
# own definition names the pull, since a REPLACE applies after every INJECT and would wipe the generated one.
MOD_SCORED_VANILLA = {"building_automotive_industry", "building_construction_sector", "building_electrics_industry",
                      "building_power_plant", "building_synthetics_plant"}

_BUILD = _STATE = None


def build():
    global _BUILD, _STATE
    if _BUILD is None:
        _STATE = pa.load_state()
        _BUILD = gen.build(_STATE)
    return _BUILD, _STATE


def normalized(source: str) -> dict:
    p = ParadoxFileParser()
    return p._normalize_data(p.parse_object(p.tokenize("{" + source + "}"))[0])


def entries_of(field):
    """A normalized field's entries: one (op, value), or a repeated key's list of them."""
    return list(field) if isinstance(field, list) else [field]


def pull_parse(group: str) -> dict:
    var = gen.PULL_VAR.format(group)
    return {"limit": ("=", {"has_variable": ("=", var)}), "add": ("=", f"var:{var}")}


def is_pull(value) -> bool:
    return (isinstance(value, dict) and set(value) == {"limit", "add"}
            and str(value["add"][1]).startswith("var:te_pa_pull_"))


def strip_pull(body: dict, group: str) -> dict:
    """A restated body with its one pull line taken off (the last `if`)."""
    out = dict(body)
    ifs = entries_of(out["if"])
    assert ifs[-1] == ("=", pull_parse(group)), ifs[-1]
    rest = ifs[:-1]
    if not rest:
        del out["if"]
    else:
        out["if"] = rest if len(rest) > 1 else rest[0]
    return out


class Inventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b, cls.state = build()
        cls.items = {e.building: e for e in cls.b.items}

    def test_the_94(self):
        # 94 since antimatter phase 2 (2026-12-17): Yoyodyne Propulsion lists the Antimatter Containment Facility
        self.assertEqual(len(self.items), 94)
        self.assertEqual(Counter(e.building in self.b.vanilla for e in self.b.items), Counter({True: 50, False: 44}))
        self.assertEqual({b for b, e in self.items.items() if e.group is None}, NO_GROUP)
        self.assertEqual({b for b, e in self.items.items() if e.owner == "mod" and b in self.b.vanilla},
                         MOD_SCORED_VANILLA)
        injected = {b for b, e in self.items.items() if e.owner == "vanilla" and e.group}
        self.assertEqual(len(injected), 44)

    def test_every_firm_building_has_one_ai_value_with_its_pull(self):
        merged = self.state.get_data("Buildings")
        blocks = gen.mod_building_blocks()
        generated = {name.split(":", 1)[1]: body for name, (_op, body)
                     in normalized(text(gen.INJECTS_OUT)).items()}
        for building, e in self.items.items():
            with self.subTest(building=building):
                field = pa._body(merged, building).get("ai_value")
                scored = [f for f, _d, blk in blocks.get(building, []) if gen.raw_field(blk, "ai_value") is not None]
                scored += [gen.INJECTS_OUT.name] if building in generated else []
                if e.group is None:
                    self.assertIn(building, NO_GROUP)
                    self.assertNotIn("te_pa_pull_", repr(field))
                    self.assertNotIn(building, generated)
                    continue
                self.assertEqual(len(scored), 1, f"{building}: ai_value in {scored}; it must have one")
                self.assertIsInstance(field, tuple, "one ai_value after the mod's files load")
                body = field[1]
                if e.owner == "vanilla":
                    self.assertEqual(scored, [gen.INJECTS_OUT.name])
                    pulls = [v for _op, v in entries_of(body.get("if")) if is_pull(v)]
                    self.assertEqual(pulls, [pull_parse(e.group)])
                else:
                    self.assertNotIn(building, generated)
                    adds = [v for _op, v in entries_of(body.get("add"))]
                    self.assertEqual(adds.count(gen.PULL_VALUE.format(building)), 1,
                                     f"{building}'s own definition ({scored[0]}) must end its ai_value with "
                                     f"add = {gen.PULL_VALUE.format(building)}")
                    last_key, last = list(body.items())[-1]
                    self.assertEqual((last_key, entries_of(last)[-1]), ("add", ("=", gen.PULL_VALUE.format(building))),
                                     "the pull is the definition's last step")

    def test_a_mod_definition_with_no_ai_value_of_its_own_opens_with_the_engines_base(self):
        merged = self.state.get_data("Buildings")
        for building, e in self.items.items():
            if e.owner != "mod" or e.group is None or e.shape != "none":
                continue
            with self.subTest(building=building):
                body = pa._body(merged, building)["ai_value"][1]
                self.assertEqual(body, {"value": ("=", gen.BASE_VALUE), "add": ("=", gen.PULL_VALUE.format(building))})

    def test_no_flagship_gets_one(self):
        data = pa.Data.from_state(self.state)
        injected = {name.split(":", 1)[1] for name in normalized(text(gen.INJECTS_OUT))}
        values = {name.removeprefix("te_pa_gen_ai_pull_") for name in parse(gen.VALUES_OUT)
                  if name.startswith("te_pa_gen_ai_pull_")}
        self.assertEqual(injected, {b for b, e in self.items.items() if e.owner == "vanilla" and e.group})
        self.assertEqual(values, {b for b, e in self.items.items() if e.owner == "mod" and e.group})
        flagships = [b for b in injected | values if data.is_flagship(b)]
        self.assertEqual(flagships, [])
        every_flagship = {b for s in self.b.plan.sectors for b in s.buildings if b not in s.plain}
        self.assertTrue(every_flagship)
        self.assertFalse(every_flagship & (injected | values))

    def test_the_injects_load_after_every_other_building_file(self):
        names = [p.name for p in (ROOT / "common/buildings").glob("*.txt")]
        self.assertEqual(max(names), gen.INJECTS_OUT.name, "INJECTs apply in ASCII file order: this one goes last")


class RestatedBodies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b, cls.state = build()
        cls.items = {e.building: e for e in cls.b.items}
        cls.generated = {name.split(":", 1)[1]: body for name, (_op, body)
                         in normalized(text(gen.INJECTS_OUT)).items()}

    def test_each_body_is_vanillas_parse(self):
        for building, body in self.generated.items():
            e = self.items[building]
            with self.subTest(building=building):
                ai = strip_pull(body["ai_value"][1], e.group)
                field = pa._body(self.b.vanilla, building).get("ai_value")
                stale = (f"{building}: {gen.INJECTS_OUT} restates an ai_value that differs from vanilla_parsed/'s; "
                         "rerun scripts/generators/gen_pa_concession_pull.py")
                if field is None:
                    self.assertEqual(ai, {"value": ("=", self.b.base)}, stale)
                elif isinstance(field[1], str):
                    self.assertEqual(ai, {"value": ("=", field[1])}, stale)
                else:
                    if "value" not in field[1]:
                        self.assertEqual(list(ai)[0], "value")
                        self.assertEqual(ai.pop("value"), ("=", "0"), "a field with no value line opens with 0")
                    self.assertEqual(ai, field[1], stale)

    def test_the_shapes(self):
        shapes = Counter(e.shape for e in self.items.values() if e.owner == "vanilla" and e.group)
        self.assertEqual(shapes, Counter({"script": 30, "none": 13, "bare": 1}))

    def test_vanillas_walks_carry_the_audits_review(self):
        for line in text(gen.INJECTS_OUT).splitlines():
            key = line.strip().split(" ", 1)[0]
            if gen.ITERATOR_RE.match(key) and key not in gen.NOT_ITERATORS:
                with self.subTest(line=line.strip()[:40]):
                    self.assertIn(gen.WALK_REVIEW, line)


class OrderOfStatements(unittest.TestCase):
    def test_an_interleaving_the_parse_loses_is_refused(self):
        body = normalized("value = 1 if = { a = 1 } else_if = { b = 1 } if = { c = 1 }")
        with self.assertRaises(gen.OrderLost):
            gen.emit(body, 0, "probe")
        # one repeated key, last: exact
        self.assertEqual(gen.emit(normalized("value = 1 if = { a = 1 } if = { c = 1 }"), 0, "probe"),
                         ["value = 1", "if = {", "\ta = 1", "}", "if = {", "\tc = 1", "}"])
        # in a trigger the order of plain tests doesn't matter, but a saved scope does
        gen.emit(normalized("limit = { has_x = yes OR = { a = 1 } OR = { b = 1 } c = 2 }"), 0, "probe")
        with self.assertRaises(gen.OrderLost):
            gen.emit(normalized("limit = { save_temporary_scope_as = s OR = { a = 1 } OR = { b = 1 } c = 2 }"), 0,
                     "probe")
        # nor the pairs of a trigger_if and the trigger_else after it: the parse would set both trigger_ifs first
        with self.assertRaises(gen.OrderLost):
            gen.emit(normalized("limit = { trigger_if = { limit = { a = 1 } b = 1 } trigger_else = { c = 1 } "
                                "trigger_if = { limit = { d = 1 } e = 1 } }"), 0, "probe")
        with self.assertRaises(gen.OrderLost):
            gen.emit(normalized("limit = { trigger_if = { limit = { a = 1 } b = 1 } trigger_else_if = { limit = { c = 1 } "
                                "d = 1 } x = 1 trigger_if = { limit = { e = 1 } f = 1 } trigger_else = { g = 1 } }"),
                     0, "probe")
        # one trigger_if repeated last, with nothing between to pair: exact, and emitted
        gen.emit(normalized("limit = { a = 1 trigger_if = { limit = { b = 1 } c = 1 } trigger_if = { limit = { d = 1 } "
                            "e = 1 } }"), 0, "probe")

    def test_a_hint_must_fit_the_parse(self):
        body = normalized("value = 1 if = { a = 1 } else_if = { b = 1 } if = { c = 1 }")
        self.assertEqual(gen.emit(body, 0, "probe", True, ("value", "if", "else_if", "if")),
                         ["value = 1", "if = {", "\ta = 1", "}", "else_if = {", "\tb = 1", "}", "if = {", "\tc = 1", "}"])
        with self.assertRaises(gen.OrderLost):
            gen.emit(body, 0, "probe", True, ("value", "if", "else_if"))

    def test_every_hint_fits_vanillas_parse(self):
        b, _state = build()
        self.assertEqual(set(gen.ORDER_HINTS), set(gen.ORDER_FINGERPRINTS))
        for building, hint in gen.ORDER_HINTS.items():
            with self.subTest(building=building):
                body = pa._body(b.vanilla, building)["ai_value"][1]
                self.assertEqual(Counter(hint), Counter({k: len(entries_of(v)) for k, v in body.items()}),
                                 f"{building}'s ai_value changed shape: read its order from the game file and update "
                                 "ORDER_FINGERPRINTS")
                # each hint is its fingerprint's keys, and the fingerprint matches the snapshot's parse statement for
                # statement, as far as the parse keeps order (each key's own entries)
                self.assertEqual(hint, tuple(k for k, _d in gen.ORDER_FINGERPRINTS[building]))
                gen.check_fingerprint(body, building, gen.ORDER_FINGERPRINTS[building])

    def test_a_changed_hinted_body_fails_even_with_its_counts(self):
        """A vanilla patch that reorders the hinted statements, or changes one, but keeps their counts passed the
        count check; the fingerprint stops it with a message to re-read the hint."""
        b, _state = build()
        body = pa._body(b.vanilla, "building_railway")["ai_value"][1]
        fp = gen.ORDER_FINGERPRINTS["building_railway"]
        ifs = list(entries_of(body["if"]))
        swapped = dict(body)
        swapped["if"] = [ifs[1], ifs[0]] + ifs[2:]
        for changed in (swapped, {**body, "value": ("=", "1999")}):
            with self.subTest(changed=sorted(k for k in body if changed[k] != body[k])):
                with self.assertRaisesRegex(gen.OrderLost, "re-read the block's order"):
                    gen.check_fingerprint(changed, "building_railway", fp)
                with self.assertRaises(gen.OrderLost):
                    gen.emit(changed, 2, "building_railway/ai_value", True, gen.ORDER_HINTS["building_railway"], fp)
        # the counts alone would have let the swap through
        gen.emit(swapped, 2, "probe", True, gen.ORDER_HINTS["building_railway"])

    def test_against_the_game_files_in_order(self):
        """Where the game is on disk: each restated body, statement for statement, is vanilla's file's."""
        try:
            from path_constants import base_game_path
        except Exception:  # pragma: no cover - no paths configured
            base_game_path = None
        folder = Path(str(base_game_path or "")) / "game" / "common" / "buildings"
        if not base_game_path or not folder.is_dir():
            self.skipTest("no game files on disk")
        theirs = {}
        for path in sorted(folder.glob("*.txt")):
            for key, _op, value in items(parse(path)):
                theirs[key] = value
        ours = {name.split(":", 1)[1]: body for name, (_op, body) in parse(gen.INJECTS_OUT).items()}

        def ordered(node):
            return [(k, ordered(v) if isinstance(v, (dict, list)) and not _flat(v) else v)
                    for k, _o, v in items(node)]

        def _flat(v):
            return isinstance(v, list) and all(isinstance(x, str) for x in v)

        # each fingerprint is the game file's, statement for statement in its order
        raw = {}
        for path in sorted(folder.glob("*.txt")):
            for key, _op, value in gen.raw_entries(gen.parse_text(path.read_text(encoding="utf-8-sig"))):
                raw[key] = value
        for building, fp in gen.ORDER_FINGERPRINTS.items():
            with self.subTest(fingerprint=building):
                ai = next(v for k, _o, v in gen.raw_entries(raw[building]) if k == "ai_value")
                self.assertEqual(gen.fingerprint_of_source(ai), fp, f"{building}: re-read its order from the game file")

        b, _state = build()
        for building, body in ours.items():
            e = next(x for x in b.items if x.building == building)
            if e.shape != "script":
                continue
            with self.subTest(building=building):
                mine = ordered(next(v for k, _o, v in items(body) if k == "ai_value"))
                self.assertEqual(mine[-1][0], "if")
                mine = mine[:-1]
                vanilla = ordered(next(v for k, _o, v in items(theirs[building]) if k == "ai_value"))
                if vanilla[0][0] != "value":
                    self.assertEqual(mine[0], ("value", "0"))
                    mine = mine[1:]
                self.assertEqual(mine, vanilla)


class TheBase(unittest.TestCase):
    def test_it_comes_from_the_defines(self):
        from vanilla_parsed import vanilla_define

        b, _state = build()
        self.assertEqual(b.base, vanilla_define(*gen.BASE_DEFINE))
        self.assertEqual(parse(gen.VALUES_OUT)[gen.BASE_VALUE][1], b.base)
        for path in sorted((ROOT / "common/defines").glob("*.txt")):
            self.assertNotIn("PRODUCTION_BUILDING_BASE_VALUE", text(path.relative_to(ROOT)))

    def test_a_patched_define_moves_it(self):
        with mock.patch("vanilla_parsed.vanilla_define", lambda ns, name, *_a: "1234"):
            self.assertEqual(gen.engine_base(), "1234")
        with mock.patch("vanilla_parsed.vanilla_define", lambda ns, name, *_a: "1234" if "PRODUCTION" in name else "9"):
            with self.assertRaises(ValueError):
                gen.engine_base()
        b, _state = build()
        none = [e for e in b.items if e.owner == "vanilla" and e.group and e.shape == "none"]
        self.assertTrue(none)
        out = gen.render_injects(b.plan, b.items, b.vanilla, "1234")
        for e in none:
            self.assertIn(f"INJECT:{e.building} = {{\n\tai_value = {{\n\t\tvalue = 1234", out)


class ThePull(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b, cls.state = build()

    def test_a_concession_pulls_what_its_modifier_reaches(self):
        plan = self.b.plan
        for s in plan.sectors:
            draws = set(plan.draw_groups(s))
            for e in self.b.items:
                if e.group is None:
                    continue
                with self.subTest(type=s.company, building=e.building):
                    reaches = bool(set(plan.chains[e.building]) & draws)
                    self.assertEqual(e.group in self.b.pulls[s.company], reaches)

    def test_the_group_a_building_reads_is_its_nearest_registered(self):
        plan = self.b.plan
        for e in self.b.items:
            with self.subTest(building=e.building):
                registered = [g for g in plan.chains[e.building] if pa.DRAW_TYPE.format(g) in plan.registered]
                self.assertEqual(e.group, registered[0] if registered else None)

    def test_the_generated_dispatch(self):
        plan = self.b.plan
        body = block(text(gen.EFFECTS_OUT), "te_pa_gen_cn_pull_add")
        # the type variable (T) and the pull (V) are the caller's: a concession slot's, or Favor's Invest Here's
        branches = re.findall(r"(?m)^\t(?:if|else_if) = \{  # (\S+)\n\t\tlimit = \{ var:\$T\$ \?= (\d+) \}\n"
                              r"((?:\t\tte_pa_gen_cn_pull_to = \{ G = \w+ V = \$V\$ \}\n)+)\t\}", body)
        self.assertEqual(len(branches), sum(1 for s in plan.sectors if self.b.pulls[s.company]))
        self.assertEqual(len(branches), len(plan.sectors) - 4)
        for company, index, calls in branches:
            with self.subTest(type=company):
                self.assertEqual(int(index), plan.type_index(company))
                self.assertEqual(tuple(re.findall(r"G = (\w+)", calls)), self.b.pulls[company])
        self.assertEqual({c for c, _i, _calls in branches} & set(plan.drawless_types()), set())

    def test_the_clear_drops_every_variable_anything_reads_or_writes(self):
        clear = block(text(gen.EFFECTS_OUT), "te_pa_gen_cn_pull_clear")
        dropped = set(re.findall(r"te_pa_drop = \{ VAR = (te_pa_pull_\w+) \}", clear))
        read = set(re.findall(r"has_variable = (te_pa_pull_\w+)", text(gen.INJECTS_OUT) + text(gen.VALUES_OUT)))
        written = {gen.PULL_VAR.format(g) for groups in self.b.pulls.values() for g in groups}
        self.assertEqual(dropped, {gen.PULL_VAR.format(g) for g in self.b.reading})
        self.assertLessEqual(read | written, dropped)
        self.assertEqual(read, written, "a group read and never written, or written and never read")

    def test_the_pull_is_one_has_variable_and_one_add(self):
        # Favor's favor_invest_pull self-check reads the pull too (te_pa_gen_fv_inv_pull_read): not a term of any
        # ai_value, so left out here
        lines = [line for line in (text(gen.INJECTS_OUT) + text(gen.VALUES_OUT)).splitlines()
                 if "te_pa_pull_" in line and not line.lstrip().startswith("#")
                 and "te_pa_sc_fv_inv_type" not in line]
        self.assertEqual(len(lines), 44 + 47)  # 47 since antimatter phase 2 (the Facility)
        for line in lines:
            with self.subTest(line=line.strip()):
                self.assertRegex(line, r"^\t+if = \{ limit = \{ has_variable = (te_pa_pull_\w+) \} add = var:\1 \}$")
        for name, (_op, body) in normalized(text(gen.VALUES_OUT)).items():
            if name.startswith("te_pa_gen_ai_pull_"):
                with self.subTest(value=name):
                    self.assertEqual(list(body), ["value", "if"])
                    self.assertEqual(body["value"], ("=", "0"))
                    self.assertTrue(is_pull(body["if"][1]))

    def test_the_values(self):
        values = draw_values()
        values.update(parse(gen.VALUES_OUT))
        full = pa.cfg.NUMBERS["concession_pull"]
        self.assertEqual(full, 2000)
        self.assertEqual(float(values[gen.FULL_VALUE][1]), full)
        slot = {"te_pa_cn_w_str": 50, "te_pa_cn_w_kind": 1}
        self.assertAlmostEqual(Model(values, slot).value(gen.SLOT_VALUE), 0.5 * full)
        self.assertEqual(Model(values, {**slot, "te_pa_cn_w_kind": 2}).value(gen.SLOT_VALUE), 0)
        e = next(x for x in self.b.items if x.owner == "mod" and x.group)
        name = gen.PULL_VALUE.format(e.building)
        self.assertEqual(Model(values, {}).value(name), 0)
        self.assertEqual(Model(values, {gen.PULL_VAR.format(e.group): 1500}).value(name), 1500)


class TheStatesSide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = text(EFFECTS)
        cls.generated = text(gen.EFFECTS_OUT)

    def test_written_with_the_multiplier_under_the_same_test(self):
        write = block(self.effects, "te_pa_cn_mult_write")
        limit = write[write.index("limit = {"):write.index("te_pa_cn_load")]
        self.assertIn("te_pa_cn_draws = { N = $N$ }", limit)
        mult = write.index("set_variable = { name = te_pa_st_cn_mult$N$ value = te_pa_cn_mult_value }")
        add = write.index("te_pa_gen_cn_pull_add = { T = te_pa_c$N$_type V = te_pa_cn_pull_value }")
        self.assertLess(mult, add)
        self.assertLess(add, write.index("te_pa_cn_unload = yes"))
        self.assertIn("limit = { te_pa_cn_pull_value > 0 }", write[mult:add])
        self.assertEqual(re.sub(r"#[^\n]*", "", self.effects).count("te_pa_gen_cn_pull_add"), 1)

    def test_cleared_before_the_pulse_writes_and_with_the_modifiers(self):
        monthly = block(self.effects, "te_pa_cn_state_monthly")
        self.assertLess(monthly.index("te_pa_gen_cn_pull_clear = yes"), monthly.index("te_pa_cn_mult_write = { N = 1 }"))
        gone = monthly[monthly.index("NOT = { has_variable = te_pa_c2_str }"):]
        self.assertIn("te_pa_gen_cn_pull_clear = yes", gone[:gone.index("remove_list_global_variable")])
        # wherever the concession modifiers come off a state (a slot's type changed, the version check, the rule
        # off), the pull goes with them
        sites = 0
        for path in sorted((ROOT / "common/scripted_effects").glob("te_pa_*.txt")):
            if path.name in (pa.EFFECTS_OUT.name, gen.EFFECTS_OUT.name):
                continue
            masked = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))
            for m in re.finditer(r"te_pa_gen_cn_remove_all = yes\n", masked):
                sites += 1
                with self.subTest(at=f"{path.name}:{masked[:m.start()].count(chr(10)) + 1}"):
                    self.assertIn("te_pa_gen_cn_pull_clear = yes", masked[m.end():m.end() + 200])
        self.assertEqual(sites, 3)

    def test_a_group_is_set_before_it_is_changed(self):
        to = block(self.generated, "te_pa_gen_cn_pull_to")
        init = to.index("set_variable = { name = te_pa_pull_$G$ value = 0 }")
        self.assertIn("limit = { NOT = { has_variable = te_pa_pull_$G$ } }", to[:init])
        self.assertLess(init, to.index("change_variable = { name = te_pa_pull_$G$ add = $V$ }"))


class TheSwitches(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b, cls.state = build()

    def render(self):
        return (gen.render_injects(self.b.plan, self.b.items, self.b.vanilla, self.b.base),
                gen.render_values(self.b.plan, self.b.items, self.b.base))

    def test_no_pull_differs_in_the_pull_alone(self):
        on_injects, on_values = self.render()
        with mock.patch.dict(pa.cfg.NUMBERS, {"concession_pull": 0}):
            off_injects, off_values = self.render()
        script = [line for line in (off_injects + off_values).splitlines() if not line.lstrip().startswith("#")]
        self.assertFalse([line for line in script if "te_pa_pull_" in line])
        without = [line for line in on_injects.splitlines()
                   if "te_pa_pull_" not in line or line.lstrip().startswith("#")]
        self.assertEqual(off_injects.splitlines(), without)
        self.assertIn(f"{gen.FULL_VALUE} = 0", off_values)

    def test_vanilla_off_writes_no_inject(self):
        with mock.patch.object(pa.cfg, "CONCESSION_PULL_VANILLA", False):
            injects, values = self.render()
        self.assertNotIn("INJECT:", injects)
        self.assertEqual(values, self.render()[1])


class Current(unittest.TestCase):
    def test_the_committed_files_are_current(self):
        b, state = build()
        result = gen.regenerate(state, dry_run=True)
        self.assertFalse(result["changed"], f"stale: {result['changed_files']}; rerun "
                                            "scripts/generators/gen_pa_concession_pull.py")

    def test_it_runs_on_every_reload_after_the_sectors(self):
        roster = text("server/post_load.py")
        sectors = roster.index('("gen_private_actors",')
        pull = roster.index('("gen_pa_concession_pull",            "scripts.generators.gen_pa_concession_pull")')
        self.assertLess(sectors, pull)
        self.assertLess(pull, roster.index('("organize_loc",'))
        registry = text("docs/auto_generated_files.md")
        nightly = text("scripts/nightly_audit_select.py")
        for out in (gen.INJECTS_OUT, gen.VALUES_OUT, gen.EFFECTS_OUT):
            with self.subTest(out=str(out)):
                self.assertIn(f"`{out.as_posix()}`", registry)
                self.assertIn(f'"{out.as_posix()}"', nightly)
        self.assertIn("gen_pa_concession_pull.py", text("docs/guides/vanilla_patch_runbook.md"))


if __name__ == "__main__":
    unittest.main()
