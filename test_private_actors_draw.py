"""Private Actors, concessions: the draw of investment (spec
docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.5, "What the host gets", § 7 fact 7 and
§ 11 call 17; plan docs/superpowers/plans/2026-11-29-private-actors-concessions.md Task C4, calls P16, P17 and P26).

What is pinned here:

- a concession no longer raises the throughput of buildings it does not own; its state modifier
  (te_pa_concession_<type>) carries instead one construction efficiency line for each building group its firm type
  works in, at NUMBERS["concession_draw"] at strength 100 (P16: the family changes once);
- the groups: for each of the type's building types that is not a company flagship (Sector.plain, P17), the nearest
  group in its chain whose building_group_<bg>_construction_efficiency_add a definition registers, each once, in the
  buildings' order; a type with none (the arts firms) is listed and its modifier carries no line;
- no draw without a basis (P8): the state pulse writes the multiplier 0 for a slot with no legal basis, as for one
  kept quietly, and the state card's figure is the draw the pulse applies, 0 for either;
- the self-check concession_draw (fact 7, fact 8) and its play-test row.

Run: .venv/bin/python -m pytest test_private_actors_draw.py -q
"""

import re
import sys
import unittest

from test_private_actors_basis import EFFECTS, ROOT, TRIGGERS, VALUES, block, items, parse, text
from test_private_actors_privilege import Model

sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_private_actors as gen  # noqa: E402

CARD_VALUES = "common/script_values/te_pa_card_values.txt"
CARD_EFFECTS = "common/scripted_effects/te_pa_card_effects.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"
DRAW = "building_group_{}_construction_efficiency_add"

# The building groups with a registered construction efficiency type: vanilla's ten (vanilla_parsed's
# modifier_types.json) and the four the mod registers (mod_entity_modifier_types.txt). Every draw group is one.
CE_GROUPS = {
    "bg_agriculture", "bg_extraction", "bg_government", "bg_heavy_industry", "bg_infrastructure",
    "bg_light_industry", "bg_military", "bg_military_industry", "bg_plantations", "bg_ranching",
    "bg_power", "bg_clean_power", "bg_high_tech", "bg_ship_construction",
}
# The firm types that draw nothing: every building type they have that is not a flagship is an arts building
# (bg_arts, under bg_urban_facilities), a chain with no construction efficiency type.
DRAWLESS = ["company_basic_entertainment", "company_disney", "company_ricordi", "company_universal"]

_PLAN = _DATA = None


def plan_and_data():
    global _PLAN, _DATA
    if _PLAN is None:
        state = gen.load_state()
        _PLAN, _DATA = gen.build_plan(state), gen.Data.from_state(state)
    return _PLAN, _DATA


def concession_fields(modifiers, company) -> dict:
    return {k: v for k, _o, v in items(modifiers[gen.CONCESSION_PREFIX + company][1]) if k != "icon"}


def values() -> dict:
    out = {}
    for rel in ("common/script_values/te_pa_strength_values.txt", "common/script_values/te_pa_core_values.txt",
                VALUES, CARD_VALUES, gen.VALUES_OUT):
        out.update(parse(rel))
    return out


class DrawModifierTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan, cls.data = plan_and_data()
        cls.modifiers = parse(gen.STATIC_MODIFIERS_OUT)
        cls.draw = gen.cfg.NUMBERS["concession_draw"]

    def test_the_draw_replaces_throughput(self):
        self.assertEqual(self.draw, 0.2)
        self.assertNotIn("concession_throughput", gen.cfg.NUMBERS)
        gen_values = parse(gen.VALUES_OUT)
        self.assertEqual(float(gen_values["te_pa_gen_concession_draw"][1]), self.draw)
        for folder in ("common", "gui"):
            for path in sorted((ROOT / folder).rglob("*.*")):
                with self.subTest(file=path.name):
                    self.assertNotIn("te_pa_gen_concession_throughput", path.read_text(encoding="utf-8-sig",
                                                                                       errors="replace"))
        for s in self.plan.sectors:
            with self.subTest(company=s.company):
                fields = concession_fields(self.modifiers, s.company)
                self.assertFalse([k for k in fields if k.endswith("_throughput_add")])
                self.assertEqual(set(fields), {DRAW.format(g) for g in self.plan.draw_groups(s)})
                self.assertTrue(all(float(v) == self.draw for v in fields.values()))

    def test_every_draw_group_is_registered(self):
        registered = gen.registered_types()
        used = set()
        for s in self.plan.sectors:
            for field in concession_fields(self.modifiers, s.company):
                with self.subTest(company=s.company, field=field):
                    self.assertIn(field, registered)
                used.add(field.removeprefix("building_group_").removesuffix("_construction_efficiency_add"))
        self.assertLessEqual(used, CE_GROUPS)
        # all fourteen are registered, and the draw reaches most of them
        self.assertEqual({g for g in CE_GROUPS if DRAW.format(g) in registered}, CE_GROUPS)
        self.assertGreaterEqual(len(used), 10)

    def ancestors(self, group, sector) -> set:
        """The groups above `group` in the chain of a building of the sector that sits under it."""
        for b in sector.plain:
            chain = self.data.group_chain(b)
            if group in chain:
                return set(chain[chain.index(group) + 1:])
        return set()

    def test_the_draw_groups_are_the_types_groups(self):
        registered = gen.registered_types()

        def nearest(building):
            return next((g for g in self.data.group_chain(building) if DRAW.format(g) in registered), None)

        by = {s.company: s for s in self.plan.sectors}
        # A.P. Moller: its shipyard's nearest group is bg_ship_construction, not bg_light_industry above it; its
        # flagship wharf (bg_company_buildings, under bg_private_infrastructure and bg_infrastructure) is left out.
        # Rosatom: the nuclear plant's bg_clean_power, the power plant's bg_power, the fabricator's bg_high_tech (not
        # bg_heavy_industry); bg_clean_power sits under bg_power, whose line already reaches the nuclear plant, so it
        # goes; its flagship is left out.
        expected = {
            "company_ap_moller": ("bg_ship_construction",),
            "company_rosatom": ("bg_power", "bg_high_tech"),
        }
        for company, groups in expected.items():
            s = by[company]
            with self.subTest(company=company):
                worked = []
                for b in s.plain:
                    g = nearest(b)
                    if g and g not in worked:
                        worked.append(g)
                worked = [g for g in worked if not self.ancestors(g, s) & set(worked)]
                self.assertEqual(tuple(worked), groups)
                self.assertEqual(self.plan.draw_groups(s), groups)
                flagships = set(s.buildings) - set(s.plain)
                self.assertTrue(flagships)
                self.assertTrue(all("bg_infrastructure" in self.data.group_chain(b) for b in flagships))
                self.assertNotIn("bg_infrastructure", self.plan.draw_groups(s))
        # the shipyard's parent group is registered too, and still not taken: the nearest group is
        shipyard = by["company_ap_moller"].plain[0]
        self.assertEqual(self.data.group_chain(shipyard)[:2], ["bg_ship_construction", "bg_light_industry"])
        self.assertIn(DRAW.format("bg_light_industry"), registered)
        # Rosatom's nuclear plant is reached once, through bg_power, its parent
        self.assertEqual(self.data.group_chain("building_nuclear_plant"), ["bg_clean_power", "bg_power"])

    def test_no_draw_group_sits_under_another(self):
        # A building group's modifier reaches its child groups' buildings (as vanilla's
        # building_group_bg_agriculture_throughput_add reaches every farm), so a type drawing a group and one of its
        # ancestors would speed the child's buildings twice: each building is covered once, by the broadest group.
        under = 0
        for s in self.plan.sectors:
            groups = self.plan.draw_groups(s)
            with self.subTest(company=s.company):
                self.assertFalse({g for g in groups if self.ancestors(g, s) & set(groups)})
                # and every plain building is still reached by one of the type's groups, unless the type draws none
                if groups:
                    for b in s.plain:
                        reached = [g for g in self.data.group_chain(b) if g in groups]
                        if any(DRAW.format(g) in self.plan.registered for g in self.data.group_chain(b)):
                            self.assertEqual(len(reached), 1, b)
            # a type that had a group and its ancestor before this rule
            nearest = []
            for b in s.plain:
                g = next((g for g in self.data.group_chain(b) if DRAW.format(g) in self.plan.registered), None)
                if g and g not in nearest:
                    nearest.append(g)
            under += len(nearest) > len(groups)
        self.assertEqual(under, 30)

    def test_types_with_no_draw_are_listed(self):
        self.assertEqual(self.plan.drawless_types(), DRAWLESS)
        by = {s.company: s for s in self.plan.sectors}
        for company in DRAWLESS:
            with self.subTest(company=company):
                self.assertEqual(self.plan.draw_groups(by[company]), ())
                self.assertTrue(all("bg_arts" in self.data.group_chain(b) for b in by[company].plain))
                self.assertEqual(concession_fields(self.modifiers, company), {})


class NoDrawWithoutABasisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = values()
        cls.effects = text(EFFECTS)
        cls.triggers = text(TRIGGERS)

    def at(self, name, env):
        return Model(self.values, env).value(name)

    def test_no_draw_without_a_basis(self):
        # P8: the multiplier the state pulse writes is 0 unless the slot stands under a legal basis and is not kept
        # quietly; the pulse runs outside the slot's quarter, so the saved basis (te_pa_cn_has_basis) is the one
        draws = block(self.triggers, "te_pa_cn_draws")
        self.assertIn("has_variable = te_pa_c$N$_str", draws)
        self.assertIn("te_pa_cn_has_basis = { N = $N$ }", draws)
        self.assertIn("NOT = { te_pa_cn_is_quiet = { N = $N$ } }", draws)
        write = block(self.effects, "te_pa_cn_mult_write")
        self.assertLess(write.index("set_variable = { name = te_pa_st_cn_mult$N$ value = 0 }"),
                        write.index("te_pa_cn_draws = { N = $N$ }"))
        limit = write[write.index("limit = {"):write.index("te_pa_cn_load")]
        self.assertIn("te_pa_cn_draws = { N = $N$ }", limit)
        self.assertIn("set_variable = { name = te_pa_st_cn_mult$N$ value = te_pa_cn_mult_value }", write)
        monthly = block(self.effects, "te_pa_cn_state_monthly")
        self.assertIn("te_pa_cn_mult_write = { N = 1 }", monthly)
        self.assertNotIn("te_pa_cn_mult_write", block(self.effects, "te_pa_cn_slot_quarter"))
        # the multiplier itself: strength over 100 in a country, none on the frontier
        for kind, want in ((1, 0.5), (2, 0)):
            with self.subTest(kind=kind):
                self.assertEqual(self.at("te_pa_cn_mult_value", {"te_pa_cn_w_str": 50, "te_pa_cn_w_kind": kind}),
                                 want)

    def test_the_card_reads_the_draw(self):
        draw = gen.cfg.NUMBERS["concession_draw"]
        body = block(text(CARD_VALUES), "te_pa_k_cn_v1")
        self.assertIn("te_pa_cn_mult_value", body)
        self.assertIn("te_pa_gen_concession_draw", body)
        slot = {"te_pa_cn_w_str": 50, "te_pa_cn_w_kind": 1}
        self.assertAlmostEqual(self.at("te_pa_k_cn_v1", {**slot, "te_pa_cn_w_draws": 1}), 0.5 * draw)
        # no basis or kept quietly: the pulse applies nothing, and the card says nothing
        self.assertEqual(self.at("te_pa_k_cn_v1", slot), 0)
        self.assertEqual(self.at("te_pa_k_cn_v1", {**slot, "te_pa_cn_w_draws": 1, "te_pa_cn_w_kind": 2}), 0)
        # the card stages the pulse's own test with the slot loaded, and the unload drops it
        line = block(text(CARD_EFFECTS), "te_pa_k_cn_line")
        load, add = line.index("te_pa_cn_load = { N = $N$ }"), line.index("KIND = 6")
        staged = line.index("te_pa_cn_draws = { N = $N$ }")
        self.assertLess(load, staged)
        self.assertLess(staged, add)
        self.assertIn("set_variable = { name = te_pa_cn_w_draws value = 1 }", line[staged:add])
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_w_draws }", block(self.effects, "te_pa_cn_unload"))


class DrawSelfCheckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan, _data = plan_and_data()
        cls.effects = text(EFFECTS)
        cls.values = values()
        cls.gen_values = text(gen.VALUES_OUT)
        cls.gen_triggers = text(gen.TRIGGERS_OUT)

    def test_the_generated_reads_name_each_types_first_group(self):
        read = block(self.gen_values, "te_pa_gen_cn_draw_read")
        levels = block(self.gen_values, "te_pa_gen_cn_draw_levels")
        for n, s in enumerate(self.plan.sectors, 1):
            groups = self.plan.draw_groups(s)
            with self.subTest(company=s.company):
                limit = f"limit = {{ global_var:te_pa_sc_cnd_type ?= {n} }}"
                if groups:
                    self.assertIn(f"{limit} value = modifier:{DRAW.format(groups[0])} }}", read)
                    self.assertIn(f"{limit} every_scope_building = {{ limit = {{ is_building_group = {groups[0]} }}"
                                  " add = level } }", levels)
                else:
                    self.assertNotIn(limit, read)
                    self.assertNotIn(limit, levels)
        drawless = block(self.gen_triggers, "te_pa_gen_cn_drawless")
        numbers = sorted(int(n) for n in re.findall(r"global_var:te_pa_sc_cnd_type \?= (\d+)", drawless))
        self.assertEqual(numbers, [self.plan.type_index(c) for c in DRAWLESS])

    def test_the_self_check_arms_before_the_draw_is_first_applied(self):
        monthly = block(self.effects, "te_pa_cn_state_monthly")
        # read first, before this month's writes move the sums; armed after the stale decay, before the writes
        read = monthly.index("te_pa_cn_draw_debug_read = yes")
        self.assertLess(read, monthly.index("te_pa_cn_stale = { N = 1 }"))
        for n, m in ((1, 2), (2, 1)):
            arm = monthly.index(f"te_pa_cn_draw_debug_arm = {{ N = {n} M = {m} }}")
            self.assertLess(monthly.index("te_pa_cn_stale = { N = 2 }"), arm)
            self.assertLess(arm, monthly.index("te_pa_cn_mult_write = { N = 1 }"))
        arm = block(self.effects, "te_pa_cn_draw_debug_arm")
        limit = arm[arm.index("limit = {"):arm.index("set_global_variable")]
        for need in ("NOT = { has_global_variable = te_pa_sc_cnd_done }",
                     "NOT = { has_global_variable = te_pa_sc_cnd_armed }",
                     "te_pa_cn_draws = { N = $N$ }",
                     # the other slot empty: no second concession's draw in the sums, and no fold
                     "NOT = { has_variable = te_pa_c$M$_str }",
                     # its modifier not applied last month, so the sum read before holds none of its draw
                     "trigger_if = { limit = { has_variable = te_pa_st_cn_mult$N$ } NOT = { var:te_pa_st_cn_mult$N$ > 0 } }",
                     "te_pa_gen_concession_draw > 0"):
            with self.subTest(need=need):
                self.assertIn(need, limit)
        for need in ("te_pa_gen_cn_drawless = yes", "te_pa_cn_mult_value >= te_pa_sc_cnd_min_mult",
                     "name = te_pa_sc_cnd_before value = te_pa_gen_cn_draw_read",
                     "name = te_pa_sc_cnd_lv0 value = te_pa_gen_cn_draw_levels",
                     "name = te_pa_sc_cnd_want value = te_pa_sc_cnd_want_value"):
            with self.subTest(need=need):
                self.assertIn(need, arm)
        self.assertEqual(float(self.values["te_pa_sc_cnd_min_mult"][1]), 0.1)

    def test_the_self_check_reads_the_multiplier_last_applied(self):
        read = block(self.effects, "te_pa_cn_draw_debug_read")
        self.assertIn("global_var:te_pa_sc_cnd_state ?= this", read)
        for n in (1, 2):
            self.assertIn(f"name = te_pa_sc_cnd_m1 value = var:te_pa_st_cn_mult{n}", read)
        self.assertIn("name = te_pa_sc_cnd_after value = te_pa_gen_cn_draw_read", read)
        self.assertIn("global_var:te_pa_sc_cnd_after >= te_pa_sc_cnd_line", read)
        self.assertIn('debug_log = "TE_SELF_CHECK OK concession_draw ', read)
        self.assertIn('debug_log = "TE_SELF_CHECK BROKEN concession_draw ', read)
        self.assertIn('debug_log = "TE_PA_INFO concession_draw_levels ', read)
        self.assertIn("te_pa_sc_cnd_age >= te_pa_sc_cnd_info_months", read)
        self.assertEqual(int(self.values["te_pa_sc_cnd_info_months"][1]), 12)
        env = {"te_pa_gen_concession_draw": 0.2, "te_pa_cn_w_str": 50, "te_pa_cn_w_kind": 1}
        self.assertAlmostEqual(Model(self.values, env).value("te_pa_sc_cnd_want_value"), 0.1)
        env = {"global_var:te_pa_sc_cnd_before": 0.25, "global_var:te_pa_sc_cnd_want1": 0.1}
        self.assertAlmostEqual(Model(self.values, env).value("te_pa_sc_cnd_line"), 0.25 + 0.099)

    def test_the_self_check_has_its_row(self):
        rows = [line for line in text(PLAYTEST).splitlines() if line.startswith("| `concession_draw`")]
        self.assertEqual(len(rows), 1)
        self.assertIn("Fallback", text(PLAYTEST))
        self.assertIn("concession_draw", rows[0])
        self.assertIn("TE_PA_INFO concession_draw_levels", rows[0])


class AbroadHeaderTest(unittest.TestCase):
    def test_the_old_throughput_yield_is_gone_from_the_comments(self):
        header = text(EFFECTS)[:text(EFFECTS).index("te_pa_do_open_concession = {")]
        self.assertNotIn("raises its building types' output", header)
        self.assertIn("draws investment", header)
        doc = gen.CONCESSION_MODIFIERS_PREAMBLE + gen.CONCESSION_PREFIX_DOC
        self.assertNotIn("throughput", doc)
        self.assertIn("construction efficiency", doc)
        # the modifier's description says what it does now
        loc = text("localization/english/te_miscellaneous_l_english.yml")
        desc = re.search(r' te_pa_concession_desc:0 "([^"]*)"', loc).group(1)
        self.assertNotIn("output", desc)
        self.assertIn("build", desc)


class DrawNamesTest(unittest.TestCase):
    """The Concessions track's C7: the surfaces name the building groups a concession draws for (the draw's hover), and
    show no draw for a firm type that draws for none. Both are generated from Plan.draw_groups: the groups' own names
    spliced, one loc key a set of groups (sorted by key, so a set is one key whatever the buildings' order), chosen by
    the row's firm type (te_pa_ab_type, the type's number); and a trigger on any variable holding a type's number."""

    @classmethod
    def setUpClass(cls):
        cls.plan, _data = plan_and_data()
        cls.custom = text(gen.CUSTOM_LOC_OUT)
        cls.gen_triggers = text(gen.TRIGGERS_OUT)
        cls.loc = {}
        for path in sorted((ROOT / "localization" / "english").glob("*.yml")):
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                m = re.match(r"\s+([\w.]+):\d*\s+\"(.*)\"", line)
                if m:
                    cls.loc[m.group(1)] = m.group(2)

    def test_the_drawless_trigger_names_the_drawless_types(self):
        body = block(self.gen_triggers, "te_pa_gen_cn_type_drawless")
        numbers = sorted(int(n) for n in re.findall(r"var:\$VAR\$ \?= (\d+)", body))
        self.assertEqual(numbers, sorted(self.plan.type_index(c) for c in DRAWLESS))
        self.assertIn("OR = {", body)

    def test_every_drawing_type_has_its_groups_named(self):
        body = block(self.custom, gen.DRAW_GROUPS_CUSTOM)
        self.assertIn("type = container", body)
        self.assertRegex(body, r"text = \{\s*localization_key = te_pa_cn_draw_groups_none\s*\}\s*\}\s*$")
        self.assertIn("te_pa_cn_draw_groups_none", self.loc)
        branches = re.findall(r"text = \{\s*trigger = \{(.*?)\}\s*localization_key = (\w+)\s*\}", body, re.S)
        seen = {}
        for trigger, key in branches:
            self.assertTrue(key.startswith(gen.DRAW_GROUPS_PREFIX), key)
            for n in re.findall(r"var:te_pa_ab_type \?= (\d+)", trigger):
                self.assertNotIn(int(n), seen, n)
                seen[int(n)] = key
        for n, s in enumerate(self.plan.sectors, 1):
            groups = self.plan.draw_groups(s)
            with self.subTest(company=s.company):
                if not groups:
                    self.assertNotIn(n, seen)
                    continue
                key = seen[n]
                spliced = re.findall(r"\$(\w+)\$", self.loc[key])
                self.assertEqual(spliced, sorted(groups))
        # each group's own name, which the game defines
        vanilla = (ROOT / "vanilla_parsed" / "localization_english.json").read_text(encoding="utf-8")
        for group in sorted({g for s in self.plan.sectors for g in self.plan.draw_groups(s)}):
            self.assertTrue(group in self.loc or f'"{group}"' in vanilla, group)

    def test_the_names_file_as_generated(self):
        import organize_loc
        entries = gen.loc_entries(self.plan)
        keys = [k for k in entries if k.startswith(gen.DRAW_GROUPS_PREFIX)]
        self.assertGreater(len(keys), 20)
        for key in keys:
            self.assertEqual(organize_loc.categorize_key(key, set()), "PA_GENERATED", key)
        self.assertNotEqual(organize_loc.categorize_key("te_pa_cn_draw_groups_none", set()), "PA_GENERATED")


if __name__ == "__main__":
    unittest.main()
