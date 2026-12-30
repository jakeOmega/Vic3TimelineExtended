"""gen_private_actors: every company type's sector, the law table against the laws, the committed outputs, a
synthetic type end to end, and the script audits over the generated files.

Run: .venv/bin/python test_gen_private_actors.py
"""

import collections
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import gen_private_actors as gen  # noqa: E402
import private_actors_config as cfg  # noqa: E402

# The groups the plan's Task 1 names, by key: the table must cover each, and no other.
COVERED = (
    "lawgroup_economic_system", "lawgroup_labor_rights", "lawgroup_childrens_rights",
    "lawgroup_labour_associations", "lawgroup_ministry_of_labor", "lawgroup_antitrust",
    "lawgroup_resource_transition", "lawgroup_automation_policy", "lawgroup_intellectual_property",
    "lawgroup_financial_regulation", "lawgroup_electoral_finance", "lawgroup_colonization",
)
SCRIPT_OUTPUTS = (gen.EFFECTS_OUT, gen.TRIGGERS_OUT, gen.VALUES_OUT, gen.CUSTOM_LOC_OUT, gen.STATIC_MODIFIERS_OUT,
                  gen.MODIFIER_TYPES_OUT)
OUTPUTS = (*SCRIPT_OUTPUTS, gen.LOC_OUT, gen.PICKER_GUI_OUT)

_STATE = None


def state():
    global _STATE
    if _STATE is None:
        _STATE = gen.load_state(ROOT)
    return _STATE


def read(rel: Path) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def plain(value):
    """A parsed value with tuples as lists, as the vanilla snapshot's JSON holds them."""
    return json.loads(json.dumps(value))


def parsed_trigger(text: str):
    """A trigger written as script, parsed and normalized as the merged data's blocks are."""
    from paradox_file_parser import ParadoxFileParser

    parser = ParadoxFileParser()
    parsed = parser._normalize_fully(parser.parse_object(parser.tokenize("{ x = { " + text + " } }"))[0])
    return plain(gen._unwrap(parsed["x"]))


class mock_compatible:
    """private_actors_config.COMPATIBLE_VERSIONS replaced for a block."""

    def __init__(self, entries):
        self.entries = entries

    def __enter__(self):
        self.saved = cfg.COMPATIBLE_VERSIONS
        cfg.COMPATIBLE_VERSIONS = self.entries

    def __exit__(self, *exc):
        cfg.COMPATIBLE_VERSIONS = self.saved


def block(text: str, name: str) -> str:
    """The body of the top-level `name = { … }` block."""
    m = re.search(rf"^{re.escape(name)} = \{{", text, re.M)
    if not m:
        raise AssertionError(f"no {name} block")
    depth, i = 0, m.end() - 1
    while True:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[m.end():i]
        i += 1


_ASSESS: dict = {}


def branch(effects: str, company: str) -> str:
    """te_pa_gen_assess's branch for one company type."""
    if effects not in _ASSESS:
        _ASSESS[effects] = block(effects, "te_pa_gen_assess")
    body = _ASSESS[effects]
    m = re.search(rf"\n\t(?:if|else_if) = \{{\n\t\tlimit = \{{ is_company_type = company_type:{company} \}}\n", body)
    if not m:
        raise AssertionError(f"no branch for {company}")
    end = body.find("\n\t}", m.end())
    return body[m.end():end]


class CoverageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = gen.Data.from_state(state())
        cls.plan = gen.build_plan(state())
        cls.by_company = {s.company: s for s in cls.plan.sectors}
        cls.effects = read(gen.EFFECTS_OUT)

    def test_every_company_type_has_a_branch_or_a_reason(self):
        types = set(self.data.company_types)
        self.assertGreater(len(types), 300)  # vanilla's and the mod's, merged
        assess = block(self.effects, "te_pa_gen_assess")
        for company in sorted(types):
            with self.subTest(company=company):
                if company in cfg.EXCLUDED_COMPANY_TYPES:
                    self.assertTrue(cfg.EXCLUDED_COMPANY_TYPES[company].strip())
                    self.assertNotIn(f"company_type:{company} }}", assess)
                else:
                    self.assertIn(company, self.by_company)
                    branch(self.effects, company)

    def test_flavored_generic_and_mod_types_are_covered(self):
        for company in ("company_basic_steel", "company_krupp", "company_softbank", "company_east_india_company"):
            self.assertIn(company, self.by_company)

    def test_every_sector_is_non_empty(self):
        for s in self.plan.sectors:
            with self.subTest(company=s.company):
                self.assertTrue(s.buildings)
                self.assertIsNotNone(s.output)
                self.assertGreater(s.jobs, 0)
                self.assertTrue(s.techs)

    def test_excluded_types_exist(self):
        for company in cfg.EXCLUDED_COMPANY_TYPES:
            self.assertIn(company, self.data.company_types)
        self.assertIn("company_gm_name_carrier", block(read(gen.TRIGGERS_OUT), "te_pa_gen_excluded_type"))

    def test_known_sectors(self):
        steel = self.by_company["company_basic_steel"]
        self.assertEqual(steel.inputs, ("iron", "coal"))
        self.assertEqual(steel.output, "steel")
        self.assertIn("manufacturing", steel.features)
        self.assertIn("rm_industry_banned", steel.features)
        coal = self.by_company["company_bengal_coal_company"]
        self.assertEqual(coal.output, "coal")
        self.assertIn("fossil", coal.features)
        self.assertIn("extraction", coal.features)
        rail = self.by_company["company_gwr"]
        self.assertTrue(rail.output_local)
        self.assertIn("infrastructure", rail.features)

    def test_inputs_leave_out_local_own_and_listed_goods(self):
        # Issue #2490: a firm's inputs are its main type's, so a good the main type makes is left out, though another
        # type on the company's list may make it (US Steel's steel mill takes iron and coal its mines make).
        for building, reading in self.plan.mains.items():
            made = set(gen.read_building(self.data, building).outputs)
            for good in reading.inputs:
                with self.subTest(building=building, good=good):
                    self.assertFalse(self.data.is_local(good))
                    self.assertNotIn(good, made)
                    self.assertNotIn(good, cfg.INPUTS_LEFT_OUT)
        for s in self.plan.sectors:
            with self.subTest(company=s.company):
                if s.main in self.plan.mains:
                    self.assertEqual(s.inputs, self.plan.mains[s.main].inputs)

    def test_main_type_is_a_plain_building_the_type_lists(self):
        # Issue #2490: a firm's main type is one of its company's primary building types, never a flagship; the
        # candidates are those that make a good, the static main first
        for s in self.plan.sectors:
            with self.subTest(company=s.company):
                self.assertIn(s.main, s.buildings)
                for b in s.candidates:
                    self.assertIn(b, s.buildings)
                    self.assertFalse(self.data.is_flagship(b))
                    self.assertTrue(self.plan.mains[b].good)
                if s.candidates:
                    self.assertEqual(s.candidates[0], s.main)
                    self.assertEqual(s.output, self.plan.mains[s.main].good)
                    self.assertEqual(s.output_local, self.plan.mains[s.main].local)

    def test_main_input_overrides_name_goods_the_type_takes(self):
        # Each override names goods some method of its building type takes, and the type is some firm's candidate
        # main type, so an override is never dead or invented
        candidates = {b for s in self.plan.sectors for b in s.candidates}
        for building, goods in cfg.MAIN_INPUT_OVERRIDES.items():
            with self.subTest(building=building):
                self.assertIn(building, candidates)
                self.assertEqual(self.plan.mains[building].inputs, tuple(goods))
                bodies = [gen._body(self.data.pms, pm) for g in self.data.method_groups(building)
                          for pm in self.data.methods(g)]
                for good in goods:
                    self.assertTrue(any(gen._has_key_deep(b.get("building_modifiers"), f"goods_input_{good}_add")
                                        for b in bodies), f"no method of {building} takes {good}")

    def test_main_report_lists_every_type(self):
        report = gen.main_report(self.plan)
        for s in self.plan.sectors:
            self.assertIn(s.company, report)

    def test_every_feature_marks_some_type(self):
        for name in cfg.FEATURES:
            with self.subTest(feature=name):
                self.assertTrue(any(name in s.features for s in self.plan.sectors))

    def test_law_derived_feature_sets_read_something(self):
        sets = gen.law_sets(self.data)
        self.assertIn("building_steel_mill", sets["removes"]["law_industry_banned"])
        self.assertIn("building_power_plant", sets["removes"]["law_industry_banned"])
        self.assertNotIn("building_power_plant", sets["removes"]["law_extraction_economy"])
        self.assertEqual(sets["subsidizes"]["law_interventionism"], {"building_airport", "building_highway"})
        self.assertIn("bg_manufacturing", sets["collectivizes"]["law_factory_councils"])

    def test_financial_companies_exist(self):
        for company in cfg.FEATURES["financial"].companies:
            self.assertIn(company, self.data.company_types)

    def test_base_method_is_the_default_or_the_first(self):
        # The trade center's trade-quantity group lists its default second.
        self.assertEqual(self.data.base_method("pmg_trade_quantity_trade_center"), "pm_trade_center_trade_quantity_normal")
        self.assertEqual(self.data.base_method("pmg_mining_equipment_building_coal_mine"),
                         "pm_picks_and_shovels_building_coal_mine")


class LawTableTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = gen.Data.from_state(state())

    def test_covered_groups(self):
        self.assertEqual(tuple(cfg.LAW_TABLE), COVERED)
        self.assertFalse(set(cfg.EXCLUDED_LAW_GROUPS) & set(COVERED))
        for group, why in cfg.EXCLUDED_LAW_GROUPS.items():
            self.assertTrue(self.data.laws_of(group), group)
            self.assertTrue(why.strip())

    def test_every_law_of_a_covered_group_has_a_row(self):
        """A law added to a covered group fails here until private_actors_config signs it."""
        for group in COVERED:
            with self.subTest(group=group):
                laws = self.data.laws_of(group)
                self.assertTrue(laws)
                self.assertEqual(sorted(cfg.LAW_TABLE[group]), sorted(laws))

    def test_every_row_has_its_reason_and_known_terms(self):
        for group, rows in cfg.LAW_TABLE.items():
            for law, row in rows.items():
                with self.subTest(law=law):
                    self.assertTrue(row.why.strip())
                    for term in row.terms:
                        self.assertIn(term.kind, ("feature", "all", "when", "labor", "campaign"))
                        self.assertNotEqual(term.weight, 0)
                        self.assertLessEqual(abs(term.weight), 2)
                        if term.kind == "feature":
                            self.assertIn(term.arg, cfg.FEATURES)
                        if term.kind == "when":
                            for condition in term.arg:
                                self.assertIn(condition, cfg.CONDITIONS)

    def test_can_enact_is_mirrored(self):
        gated = {law for rows in cfg.LAW_TABLE.values() for law in rows if self.data.law_has_can_enact(law)}
        self.assertEqual(gated, set(cfg.CAN_ENACT_MIRROR))

    def test_a_groups_gate_is_read_from_the_data_into_each_open_reading(self):
        """A reviewer's finding, 2026-11-29: lawgroup_trade_policy has change_allowed_trigger = { NOT = {
        has_modifier = forced_market_opening } }, five years after a lost Open Market war, the first covered group
        with a gate of its own; the open-law readings mirrored each law's can_enact but not its group's gate. The
        generator now writes any group's gate from the merged data (Data.group_gate, written back by _script) into
        each of its laws' te_pa_gen_law_open_<law>; it round-trips to the data's block, and the trade candidates carry
        the forced market opening's."""
        triggers = read(gen.TRIGGERS_OUT)
        gated = set()
        for law in gen.law_catalog(self.data):
            gate = self.data.group_gate(law.group)
            body = block(triggers, f"te_pa_gen_law_open_{law.key}")
            with self.subTest(law=law.key):
                if gate is None:
                    self.assertEqual(law.gate, "")
                    continue
                gated.add(law.group)
                self.assertEqual(parsed_trigger(law.gate), plain(gate))
                self.assertIn(f"\n\t{law.gate}\n", body)
        self.assertIn(cfg.TRADE_POLICY_GROUP, gated)
        for key in (k for k, p in cfg.TRADE_POLICIES.items() if p.candidate):
            self.assertIn("\n\tNOT = { has_modifier = forced_market_opening }\n",
                          block(triggers, f"te_pa_gen_law_open_{key}"))
        # the writer keeps every shape the catalog's triggers use (repeated keys, nested blocks, comparisons)
        for key in cfg.AI_WILL_DO_MIRROR:
            body = gen._unwrap(gen._body(self.data.laws, key)["ai_will_do"])
            self.assertEqual(parsed_trigger(gen._script(body)), plain(body), key)

    def test_ai_will_do_is_mirrored_as_written(self):
        """An AI country enacts no law whose ai_will_do is false, so an AI government's answer reads each catalog
        law's (a reviewer's finding for Mercantilism, the coordinator's call for every law, 2026-11-29). Each mirror
        parses to the law's ai_will_do in the merged data, so a vanilla patch that changes, adds or drops one fails
        here until private_actors_config.AI_WILL_DO_MIRROR is brought level."""
        catalog = [law.key for law in gen.law_catalog(self.data)]
        willing = {key for key in catalog if "ai_will_do" in gen._body(self.data.laws, key)}
        self.assertEqual(willing, set(cfg.AI_WILL_DO_MIRROR))
        self.assertIn("law_mercantilism", willing)
        for key in sorted(willing):
            with self.subTest(law=key):
                self.assertEqual(parsed_trigger(cfg.AI_WILL_DO_MIRROR[key]),
                                 plain(gen._unwrap(gen._body(self.data.laws, key)["ai_will_do"])))
        # each is a gate (a trigger), not a weight: a weight would be a script value's steps
        for key in willing:
            body = gen._unwrap(gen._body(self.data.laws, key)["ai_will_do"])
            self.assertFalse({"value", "factor", "add", "multiply"} & set(body), key)
        # the generated triggers, and the dispatch an AI government's answer reads, name every one by its number
        triggers = read(gen.TRIGGERS_OUT)
        rules_out = block(triggers, "te_pa_gen_law_n_ai_rules_out")
        by_key = {law.key: law.index for law in gen.law_catalog(self.data)}
        for key, mirror in cfg.AI_WILL_DO_MIRROR.items():
            with self.subTest(generated=key):
                self.assertEqual(block(triggers, f"te_pa_gen_law_ai_will_{key}").strip(), mirror)
                self.assertIn(f"AND = {{ var:$VAR$ ?= {by_key[key]} te_pa_gen_law_ai_will_{key} = no }}", rules_out)
        self.assertEqual(len(re.findall(r"var:\$VAR\$ \?= \d+", rules_out)), len(cfg.AI_WILL_DO_MIRROR))

    def test_collectivization_groups_match_the_laws(self):
        sets = gen.law_sets(self.data)
        groups = set().union(*sets["collectivizes"].values())
        self.assertEqual(groups, {"bg_manufacturing", "bg_extraction", "bg_power", "bg_private_infrastructure", "bg_arts"})

    def test_every_covered_law_has_a_stance_value(self):
        values = read(gen.VALUES_OUT)
        for rows in cfg.LAW_TABLE.values():
            for law, row in rows.items():
                with self.subTest(law=law):
                    body = block(values, f"te_pa_gen_stance_{law}")
                    if row.terms:
                        self.assertIn("min = -2", body)
                        self.assertIn("max = 2", body)
                    else:
                        self.assertEqual(body.strip(), "value = 0")

    def test_chains_name_every_signed_law(self):
        values = read(gen.VALUES_OUT)
        triggers = read(gen.TRIGGERS_OUT)
        enacting = block(values, "te_pa_gen_stance_enacting")
        worst = block(values, "te_pa_gen_stance_in_force_worst")
        best = block(values, "te_pa_gen_stance_best_available")
        for rows in cfg.LAW_TABLE.values():
            for law, row in rows.items():
                block(triggers, f"te_pa_gen_law_open_{law}")
                if not row.terms:
                    continue
                with self.subTest(law=law):
                    self.assertIn(f"is_enacting_law = law_type:{law} }} }} value = te_pa_gen_stance_{law}", enacting)
                    self.assertIn(f"max = te_pa_gen_stance_{law}", worst)
                    self.assertIn(f"te_pa_gen_law_open_{law} = yes }} }} min = te_pa_gen_stance_{law}", best)

    def test_stance_terms_render(self):
        values = read(gen.VALUES_OUT)
        self.assertIn("if = { limit = { var:te_pa_g_f_fossil ?= 1 } add = -2 }",
                      block(values, "te_pa_gen_stance_law_managed_fossil_phaseout"))
        self.assertIn("add = { value = te_pa_gen_labor_band multiply = -1 }",
                      block(values, "te_pa_gen_stance_law_worker_protections"))
        self.assertIn("add = { value = te_pa_gen_campaign_share multiply = 2 }",
                      block(values, "te_pa_gen_stance_law_unregulated_donations"))
        self.assertIn("add = -2", block(values, "te_pa_gen_stance_law_command_economy"))
        self.assertIn(cfg.CONDITIONS["big"], block(values, "te_pa_gen_stance_law_trust_busting"))


class TemperamentTest(unittest.TestCase):
    """§ 5.3's tables against the real lists: every personality trait and character ideology has weights or a
    reason to have none, so one added later can't slip past (the law table's rule, for temperament)."""

    @classmethod
    def setUpClass(cls):
        cls.data = gen.Data.from_state(state())
        cls.plan = gen.build_plan(state())
        cls.values = read(gen.VALUES_OUT)

    def test_every_personality_trait_has_a_row(self):
        traits = self.data.personality_traits()
        self.assertGreater(len(traits), 40)
        for trait in traits:
            with self.subTest(trait=trait):
                neutral = trait in cfg.NEUTRAL_TRAITS or trait.startswith(cfg.NEUTRAL_TRAIT_PREFIXES)
                self.assertNotEqual(trait in cfg.TRAIT_TEMPERAMENT, neutral, "weights or a reason, not both")
        for trait, reason in cfg.NEUTRAL_TRAITS.items():
            self.assertIn(trait, traits)
            self.assertTrue(reason.strip())
        for trait in cfg.TRAIT_TEMPERAMENT:
            self.assertIn(trait, traits)

    def test_every_character_ideology_has_a_row(self):
        ideologies = self.data.character_ideologies()
        self.assertGreater(len(ideologies), 50)  # vanilla's 48 and the mod's 6
        for ideology in ideologies:
            with self.subTest(ideology=ideology):
                self.assertNotEqual(ideology in cfg.IDEOLOGY_TEMPERAMENT, ideology in cfg.NEUTRAL_IDEOLOGIES)
        for ideology in (*cfg.IDEOLOGY_TEMPERAMENT, *cfg.NEUTRAL_IDEOLOGIES):
            self.assertIn(ideology, ideologies)

    def test_weights_name_known_axes(self):
        for table in (cfg.TRAIT_TEMPERAMENT, cfg.IDEOLOGY_TEMPERAMENT):
            for key, weights in table.items():
                with self.subTest(key=key):
                    self.assertTrue(weights)
                    self.assertLessEqual(set(weights), set(cfg.TEMPERAMENT_AXES))
                    for weight in weights.values():
                        self.assertTrue(-1 <= weight <= 1 and weight != 0)

    def test_each_axis_renders_clamped_through_the_executive(self):
        for axis, lines in gen.temperament_weights(self.plan).items():
            with self.subTest(axis=axis):
                body = block(self.values, f"te_pa_gen_temper_{axis}")
                self.assertIn("executive ?= {", body)
                self.assertTrue(body.rstrip().endswith("min = -1\n\tmax = 1"))
                for kind, key, weight in lines:
                    self.assertIn(f"{gen._temper_test(kind, key)} }} add = {gen._fmt(weight)} }}", body)
        held = block(self.values, "te_pa_gen_exec_traits_held")
        for trait in self.plan.traits:
            self.assertIn(f"has_trait = {trait} }}", held)
        ideologies = block(self.values, "te_pa_gen_exec_ideologies_held")
        for ideology in self.plan.ideologies:
            self.assertIn(f"has_ideology = ideology:{ideology} }}", ideologies)


class mock_hosted:
    """private_actors_config.MA_HOSTED replaced for a block."""

    def __init__(self, entries):
        self.entries = entries

    def __enter__(self):
        self.saved = cfg.MA_HOSTED
        cfg.MA_HOSTED = self.entries

    def __exit__(self, *exc):
        cfg.MA_HOSTED = self.saved


class MovementActorTest(unittest.TestCase):
    """The chassis design's movement actor (docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md §§ 7.1,
    7.2): its voice's temperament from the firms' tables, and the hosted types. A cultural or religious type is hosted
    only through an identity slot (the organizations design § 14, slice C), under the identity bar (§ 13,
    pa_identity_audit.py); the state church's is never hosted and the cultural majority's waits (§ 7.3)."""

    @classmethod
    def setUpClass(cls):
        cls.plan = gen.build_plan(state())
        cls.values = read(gen.VALUES_OUT)
        cls.triggers = read(gen.TRIGGERS_OUT)

    def test_the_hosting_guard(self):
        self.assertFalse(set(cfg.MA_HOSTED) & set(cfg.MA_NEVER_HOSTED))
        self.assertFalse(set(cfg.MA_HOSTED) & set(cfg.MA_HOST_WAITS))
        for movement in cfg.MA_HOSTED:
            self.assertIn(movement, self.plan.movements)
        # a type of a culture's or a religion's own that is hosted is a slot type, never keyed by type; the
        # exceptions are slice B2's cultural majority and slice D's Minority Rights, one a country each (their
        # definitions pick no culture for each movement)
        one_a_country = {*cfg.ORG_VANGUARD_B2, "movement_minority_rights"}
        self.assertLessEqual(set(cfg.MA_HOSTED) & set(cfg.MOVEMENT_MONEY_EXCLUDED) - one_a_country,
                             set(gen.ma_slot_types(self.plan)))
        for movement in cfg.ORG_VANGUARD_B2:
            self.assertNotIn(movement, self.plan.ma_keyed)
        hosted = block(self.triggers, "te_pa_gen_ma_hosted")
        named = re.findall(r"is_political_movement_type = (\w+)", hosted)
        self.assertTrue(named)
        for movement in (*cfg.MA_NEVER_HOSTED, *cfg.MA_HOST_WAITS):
            self.assertIn(movement, self.plan.movements, "a guarded type the generator does not know")
            self.assertNotIn(movement, named)
        self.assertEqual(sorted(set(named)), sorted(set(self.plan.movements) - set(cfg.MA_NEVER_HOSTED)
                                                    - set(cfg.MA_HOST_WAITS)))

    def test_a_type_a_country_can_hold_twice_is_hosted_through_its_slots_alone(self):
        """The chassis S4's review: a type whose definition picks a culture or a religion for each movement can have
        more than one movement in a country, so a mirror keyed by type would give a second movement of the type the
        first's live record. Such a type is keyed by identity slot (i1 to ORG_SLOT_N), never by its own name. Read off
        the parsed types, never a hand list."""
        keyed = {m for m in self.plan.movements
                 if {"culture_selection_trigger", "religion_selection_trigger"}
                 & set(gen._body(state().get_data("Political Movements") or {}, m))}
        self.assertEqual(set(self.plan.ma_keyed), keyed)
        for movement in ("movement_muslim_nationalist", "movement_slave_revolt", "movement_hindu_nationalist"):
            self.assertIn(movement, self.plan.ma_keyed)
        effects = read(gen.EFFECTS_OUT)
        type_do = block(effects, "te_pa_gen_ma_type_do")
        each = block(effects, "te_pa_gen_ma_each_type")
        for movement in self.plan.ma_keyed:
            with self.subTest(movement=movement):
                self.assertNotRegex(type_do, rf"is_political_movement_type = {movement}\b")
                self.assertNotRegex(each, rf"\b{movement}\b")
                self.assertNotRegex(self.triggers, rf"te_pa_gen_ma_listed_{movement}\b")
                self.assertNotRegex(self.triggers, rf"te_pa_gen_ma_won_{movement}\b")
        self.assertEqual(set(gen.ma_slot_types(self.plan)), set(self.plan.ma_keyed) - set(cfg.MA_NEVER_HOSTED)
                         - set(cfg.MA_HOST_WAITS))
        # te_pa_gen_ma_type_do keys the debug host's types by type, but the slot types, which it sends to the slot the
        # record holds; each_type walks the same keys, then the slots
        self.assertEqual(re.findall(r"is_political_movement_type = (\w+)", type_do), gen.ma_type_keys(self.plan))
        self.assertEqual(sorted(gen.ma_type_keys(self.plan) + gen.ma_slot_types(self.plan)),
                         sorted(gen.ma_debug_hosted(self.plan)))
        self.assertIn("limit = { te_pa_gen_ma_slot_type = yes }", type_do)
        self.assertEqual(re.findall(r"\$DO\$ = \{ MV = (\w+) \}", each), gen.ma_keys(self.plan))

    def test_the_generator_refuses_a_guarded_or_unknown_hosted_type(self):
        for movement in (*cfg.MA_NEVER_HOSTED, *cfg.MA_HOST_WAITS):
            with self.subTest(movement=movement), mock_hosted((movement,)):
                with self.assertRaises(ValueError):
                    gen.render_ma_triggers(self.plan)
        with mock_hosted(("movement_no_such_type",)), self.assertRaises(ValueError):
            gen.render_ma_triggers(self.plan)
        # a slot type is hosted through its slots (slice C)
        for movement in gen.ma_slot_types(self.plan):
            with self.subTest(movement=movement), mock_hosted((movement,)):
                body = block(gen.render_ma_triggers(self.plan), "te_pa_gen_ma_listed_i1")
                self.assertIn(f"var:te_pa_mai1_type ?= {self.plan.movement_index(movement)}", body)

    def test_hosted_reads_the_list_and_the_debug_switch_and_writes_no_empty_or(self):
        hosted = block(self.triggers, "te_pa_gen_ma_hosted")
        # organizations A2b: the labor movement is hosted on main (the owner, 2026-12-02: "Let's do it!"), the debug
        # switch's other types beside it
        # slice B1: and the Vanguard or paramilitary's sixteen types; slice B2: and the cultural majority's; slice C:
        # and the National organization's eleven; slice D: and the Reform league's sixteen, which leaves no type the
        # debug host takes unhosted; slice E: and the pan-religious type the mod adds
        self.assertEqual(cfg.MA_HOSTED, ("movement_labor", *cfg.ORG_VANGUARD_B1, *cfg.ORG_VANGUARD_B2,
                                         *cfg.ORG_NATIONAL_C, *cfg.ORG_REFORM_D,
                                         *cfg.ORG_FAITH_E))
        self.assertEqual(sorted(cfg.MA_HOSTED), sorted(gen.ma_debug_hosted(self.plan)))
        # slice B2 hosts the last type that waited
        self.assertEqual(cfg.MA_HOST_WAITS, {})
        listed = "".join(f"\t\tis_political_movement_type = {m}\n" for m in cfg.MA_HOSTED)
        self.assertTrue(hosted.startswith("\n\tOR = {\n" + listed + "\t\tAND = {\n\t\t\tte_pa_ma_debug_on > 0\n\t\t\tOR = {\n"))
        self.assertNotRegex(hosted, r"OR = \{\s*\}")
        # with nothing listed, the switch alone
        with mock_hosted(()):
            text = gen.render_ma_triggers(self.plan)
        body = block(text, "te_pa_gen_ma_hosted")
        self.assertIn("te_pa_ma_debug_on > 0", body)
        self.assertNotIn("\tOR = {\n\t\tis_political_movement_type = movement_labor\n\t\tAND", body)
        self.assertNotRegex(body, r"OR = \{\s*\}")
        # the switch is a hand-written value, 0 on main
        switch = (ROOT / "common/script_values/te_pa_ma_values.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(switch, r"(?m)^te_pa_ma_debug_on = 0$")

    def test_any_hosted_is_the_switch_on_main_and_always_with_a_listed_type(self):
        """The chassis S4's review: ma_revolution's BROKEN line for a loser that does not resolve is gated on the host
        being able to hold anything, by a trigger that costs nothing: the switch's compare while MA_HOSTED is empty,
        always once it names a type."""
        # organizations A2b: always on main, which hosts the labor movement; the switch's compare with nothing listed
        self.assertEqual(block(self.triggers, "te_pa_gen_ma_any_hosted").split(), ["always", "=", "yes"])
        with mock_hosted(()):
            text = gen.render_ma_triggers(self.plan)
        self.assertEqual(block(text, "te_pa_gen_ma_any_hosted").split(), ["te_pa_ma_debug_on", ">", "0"])
        repair = block(read("common/scripted_effects/te_pa_core_effects.txt"), "te_pa_repair_after_civil_war")
        broken = re.search(r"if = \{\s*limit = \{\s*var:te_cw_rebels_won \?= 1\s*NOT = \{ exists = scope:te_cw_loser \}\s*"
                           r"te_pa_gen_ma_any_hosted = yes\s*NOT = \{ has_global_variable = te_pa_sc_ma_rev_done \}\s*\}\s*"
                           r"set_global_variable = \{ name = te_pa_sc_ma_rev_done value = 1 \}\s*"
                           r'debug_log = "TE_SELF_CHECK BROKEN ma_revolution loser=none [^"]*"\s*'
                           r"debug_log_scopes = yes\s*\}", repair)
        self.assertIsNotNone(broken)
        # the done mark is the attach's verdict's, so no OK can follow the BROKEN line
        attach = block(read("common/scripted_effects/te_pa_ma_effects.txt"), "te_pa_ma_attach")
        self.assertIn("NOT = { has_global_variable = te_pa_sc_ma_rev_done }", attach)
        self.assertNotIn("TE_SELF_CHECK OK ma_revolution", repair)

    def test_each_axis_renders_clamped_through_the_voice_from_the_firms_tables(self):
        for axis, lines in gen.temperament_weights(self.plan).items():
            with self.subTest(axis=axis):
                firm = block(self.values, f"te_pa_gen_temper_{axis}")
                body = block(self.values, f"te_pa_gen_ma_temper_{axis}")
                self.assertIn("scope:te_pa_exec_now ?= {", body)
                self.assertNotIn("executive", body)
                self.assertTrue(body.rstrip().endswith("min = -1\n\tmax = 1"))
                for kind, key, weight in lines:
                    self.assertIn(f"{gen._temper_test(kind, key)} }} add = {gen._fmt(weight)} }}", body)
                # the same lines as the firm's, in the same order, read off the voice instead of the executive
                self.assertEqual(body.replace("scope:te_pa_exec_now ?= {", "executive ?= {"), firm)


class SeatAndGroupsTest(unittest.TestCase):
    """The seat (§ 4.5) is picked by each type's own building types; the enacting triggers name each group's laws."""

    @classmethod
    def setUpClass(cls):
        cls.plan = gen.build_plan(state())
        cls.effects = read(gen.EFFECTS_OUT)
        cls.values = read(gen.VALUES_OUT)
        cls.triggers = read(gen.TRIGGERS_OUT)
        cls.pick = block(cls.effects, "te_pa_gen_seat_pick")

    def test_every_sector_picks_its_seat_by_its_buildings(self):
        for s in self.plan.sectors:
            with self.subTest(company=s.company):
                m = re.search(rf"limit = \{{ is_company_type = company_type:{s.company} \}}\n(.*?)\n\t\}}\n",
                              self.pick, re.S)
                self.assertIsNotNone(m)
                body = m.group(1)
                self.assertIn("is_incorporated = yes", body)
                self.assertIn(f"order_by = te_pa_gen_seat_levels_{s.company}", body)
                self.assertIn("save_scope_as = te_pa_seat_pick", body)
                levels = block(self.values, f"te_pa_gen_seat_levels_{s.company}")
                for b in s.buildings:
                    self.assertIn(f"has_building = {b}", body)
                    self.assertIn(f"if = {{ limit = {{ has_building = {b} }} add = b:{b}.level }}", levels)

    def test_enacting_triggers_name_every_law_of_the_group(self):
        for group in COVERED:
            with self.subTest(group=group):
                body = block(self.triggers, f"te_pa_gen_enacting_{group}")
                named = set(re.findall(r"is_enacting_law = law_type:(\w+)", body))
                self.assertEqual(named, {law.key for law in self.plan.laws if law.group == group})


class OutputsTest(unittest.TestCase):
    def test_committed_outputs_are_current(self):
        result = gen.regenerate(state(), dry_run=True)
        self.assertFalse(result["changed"], f"stale: {result['changed_files']}; run gen_private_actors.py")

    def test_check_flag(self):
        self.assertEqual(gen.main(["--check"]), 0)

    def test_one_bom_and_header(self):
        for rel in OUTPUTS:
            with self.subTest(file=str(rel)):
                raw = (ROOT / rel).read_bytes()
                self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
                self.assertFalse(raw[3:].startswith(b"\xef\xbb\xbf"))
                self.assertIn("AUTO-GENERATED by scripts/generators/gen_private_actors.py", read(rel))

    def test_tabs_not_spaces(self):
        for rel in SCRIPT_OUTPUTS:
            for n, line in enumerate(read(rel).splitlines(), 1):
                self.assertFalse(line.startswith(" "), f"{rel}:{n}")

    def test_registered_before_organize_loc(self):
        text = (ROOT / "server" / "post_load.py").read_text(encoding="utf-8")
        mine = text.index('"scripts.generators.gen_private_actors"')
        self.assertLess(mine, text.index('("organize_loc",'))

    def test_name_locs_and_fallbacks(self):
        custom = read(gen.CUSTOM_LOC_OUT)
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization" / "english").glob("*.yml"))
        for key in (gen.GOOD_UNKNOWN_KEY, gen.LAW_UNKNOWN_KEY, gen.IG_UNKNOWN_KEY, gen.TECH_UNKNOWN_KEY):
            self.assertRegex(loc, rf"(?m)^ {key}:0 ")
        for entry in cfg.NAME_LOCS:
            with self.subTest(key=entry.key):
                self.assertTrue(entry.key.startswith("te_pa_"))
                body = block(custom, entry.key)
                self.assertIn(f"type = {entry.scope}", body)
                self.assertIn(f"var:{entry.variable} ?= 1 }}", body)
        good = block(custom, "te_pa_row_reason_good")
        plan = gen.build_plan(state())
        self.assertIn(f"var:te_pa_r_reason_good ?= {plan.good_index('coal')} }}\n\t\tlocalization_key = coal\n", good)


class StandingReadingsTest(unittest.TestCase):
    """Standing's resting level (second pass § 6.7; the owner's four sources, 2026-11-29): the political climate's
    table against the real ideologies and groups (the temperament tables' rule), and the generated readings."""

    @classmethod
    def setUpClass(cls):
        cls.data = gen.Data.from_state(state())
        cls.plan = gen.build_plan(state())
        cls.values = read(gen.VALUES_OUT)
        cls.effects = read(gen.EFFECTS_OUT)
        cls.triggers = read(gen.TRIGGERS_OUT)

    def test_every_character_ideology_is_signed_for_business(self):
        ideologies = self.data.character_ideologies()
        self.assertEqual(set(cfg.IDEOLOGY_BUSINESS), set(ideologies), "every character ideology, and no other")
        for ideology, (sign, reason) in cfg.IDEOLOGY_BUSINESS.items():
            with self.subTest(ideology=ideology):
                self.assertIn(sign, (-1, 0, 1))
                self.assertTrue(reason.strip())
        signs = {i: s for i, (s, _r) in cfg.IDEOLOGY_BUSINESS.items()}
        self.assertEqual(signs["ideology_market_liberal"], 1)
        self.assertEqual(signs["ideology_communist_leader"], -1)
        self.assertEqual(signs["ideology_moderate"], 0)
        for ig, (sign, reason) in cfg.IG_BUSINESS.items():
            with self.subTest(ig=ig):
                self.assertIn(ig, self.plan.igs)
                self.assertIn(sign, (-1, 1))
                self.assertTrue(reason.strip())
        self.assertEqual({ig: s for ig, (s, _r) in cfg.IG_BUSINESS.items()},
                         {"ig_industrialists": 1, "ig_petty_bourgeoisie": 1, "ig_trade_unions": -1})

    def test_the_climate_triggers_follow_the_tables(self):
        for sign, name in ((1, "friendly"), (-1, "hostile")):
            body = block(self.triggers, f"te_pa_gen_ig_business_{name}")
            with self.subTest(side=name):
                for ig, (s, _r) in cfg.IG_BUSINESS.items():
                    if s == sign:
                        self.assertIn(f"\t\tis_interest_group_type = {ig}\n", body)
                    else:
                        self.assertIn(f"NOT = {{ is_interest_group_type = {ig} }}", body)
                held = set(re.findall(r"has_ideology = ideology:(\w+)", body))
                self.assertEqual(held, {i for i, (s, _r) in cfg.IDEOLOGY_BUSINESS.items() if s == sign})
                self.assertIn("leader ?= {", body)

    def test_the_wage_walk_names_each_staffed_building_with_its_jobs(self):
        walk = block(self.effects, "te_pa_gen_wage_walk")
        for s in self.plan.sectors:
            for b in s.buildings:
                jobs = self.plan.jobs[b]
                line = (f"if = {{ limit = {{ has_building = {b} }} b:{b} = {{ te_pa_wage_building = {{ JOBS = {jobs} }} "
                        f"}} }}")
                with self.subTest(company=s.company, building=b):
                    if jobs > 0:
                        self.assertIn(line, walk)
                    else:
                        self.assertNotIn(f"has_building = {b} }} b:{b}", walk)
        self.assertIn("var:te_pa_seat ?= {", walk)
        self.assertNotIn("save_scope_value_as", walk)
        kouppas = walk[walk.index("company_type:company_kouppas"):]
        kouppas = kouppas[:kouppas.index("else_if")]
        self.assertIn("building_tooling_workshop }", kouppas)
        self.assertIn("building_motor_industry }", kouppas)

    def test_the_seat_and_price_readings(self):
        own = block(self.values, "te_pa_gen_seat_own_levels")
        for s in self.plan.sectors:
            with self.subTest(company=s.company):
                self.assertIn(f"is_company_type = company_type:{s.company} }} var:te_pa_seat ?= "
                              f"{{ add = te_pa_gen_seat_levels_{s.company} }}", own)
        price = block(self.values, "te_pa_gen_out_price_now")
        # Issue #2490: the price read is the run-time main output's, so every good a candidate main type makes has one
        outputs = {m.good: m.local for m in self.plan.mains.values() if m.good}
        self.assertTrue({s.output for s in self.plan.sectors if s.output} <= set(outputs))
        for good, local in outputs.items():
            n = self.plan.good_index(good)
            with self.subTest(good=good):
                if local:
                    branch = price[price.index(f"var:te_pa_g_main_good ?= {n} }}"):]
                    branch = branch[:branch.index("\n\t}\n")]
                    self.assertIn(f"sg:{good} ?= {{", branch)
                    self.assertIn("var:te_pa_seat ?= {", branch)
                    self.assertIn("state_goods_pricier", branch)
                else:
                    self.assertIn(f"var:te_pa_g_main_good ?= {n} }} add = te_pa_gen_firm_price_{good} }}", price)
                    self.assertIn(f"\nte_pa_gen_firm_price_{good} = ", self.values)
        self.assertTrue(any(outputs.values()), "a local output (electricity) is read at its seat")


class MarketGuardTest(unittest.TestCase):
    """A country that has lost every state while a war it is in runs on stays in the game with no market and no
    capital (docs/vanilla/vanilla_known_bugs.md). te_pa_gen_mkt_levels walked every country and compared each one's
    market, which logged 190 lines in the 2026-11-29 run. Every generated read of a market or a capital is null-safe
    (`market ?=`), or compares a market only after `exists = market` in the same limit, or reads a saved scope's
    market only inside a block that asked `<scope> = { exists = market }` first."""

    LINK = re.compile(r"(?<![\w:.])(market|capital|market_capital)\s*(\?=|=)")
    CHAIN = re.compile(r"((?:scope|var):\w+)\.(market|capital|market_capital)\b")

    def test_every_generated_read_is_guarded(self):
        reads = 0
        for rel in (gen.EFFECTS_OUT, gen.TRIGGERS_OUT, gen.VALUES_OUT):
            text = read(rel)
            entity, guards = None, set()
            for n, line in enumerate(text.splitlines(), 1):
                code = line.split("#", 1)[0]
                top = re.match(r"^([A-Za-z_][\w$]*) = \{", code)
                if top:
                    entity, guards = top.group(1), set()
                guards |= {m.group(1) for m in re.finditer(r"((?:scope|var):\w+) = \{ exists = market \}", code)}
                where = f"{rel}:{n} ({entity})"
                for m in self.LINK.finditer(code):
                    reads += 1
                    if m.group(2) == "?=":
                        continue
                    self.assertNotIn("{", code[m.end():m.end() + 3], f"{where}: a scope change on {m.group(1)}, not ?=")
                    self.assertIn(f"exists = {m.group(1)}", code[:m.start()],
                                  f"{where}: {m.group(1)} compared with no exists = {m.group(1)} before it")
                for m in self.CHAIN.finditer(code):
                    reads += 1
                    self.assertIn(m.group(1), guards, f"{where}: {m.group(0)} read with no {m.group(1)} = "
                                                      "{ exists = market } before it in the block")
        self.assertGreater(reads, 400)  # the walk's 326 comparisons and their chains, the prices, the readers

    def test_the_walk_asks_each_country_for_a_market(self):
        mkt = block(read(gen.VALUES_OUT), "te_pa_gen_mkt_levels")
        walks = re.findall(r"every_country = \{\s*limit = \{ ([^}]*) \}", mkt)
        self.assertTrue(walks)
        self.assertEqual(set(walks), {"exists = market market = scope:te_pa_home.market"})
        self.assertIn("limit = { exists = scope:te_pa_home scope:te_pa_home = { exists = market } }", mkt)


class VersionTest(unittest.TestCase):
    """Review A's 4: the version of the numbered lists, which saves compare to re-derive or lapse an old number."""

    def test_the_version_is_written_and_is_the_plans(self):
        plan = gen.build_plan(state())
        version = plan.version()
        self.assertTrue(10000 <= version < 100000, "five digits: an exact integer in a script value")
        self.assertRegex(read(gen.VALUES_OUT), rf"(?m)^te_pa_gen_version = {version}$")
        self.assertIn("set_variable = { name = te_pa_g_ver value = te_pa_gen_version }",
                      block(read(gen.EFFECTS_OUT), "te_pa_gen_assess"))

    def test_the_version_moves_with_any_numbered_list(self):
        import dataclasses

        plan = gen.build_plan(state())
        base = plan.version()
        self.assertEqual(base, plan.version(), "stable")
        changes = {
            "sectors": plan.sectors[1:],
            "goods": ["aaa_new_good", *plan.goods],
            "techs": ["aaa_new_tech", *plan.techs],
            "laws": plan.laws[1:],
            "buildings": ("building_aaa_new", *plan.buildings),
            "igs": ("ig_aaa_new", *plan.igs),
        }
        for field, value in changes.items():
            with self.subTest(changed=field):
                self.assertNotEqual(dataclasses.replace(plan, **{field: value}).version(), base)

    def test_each_compatible_version_is_a_strict_prefix_of_the_numbering(self):
        """An update that only appends laws must not lapse a save's petitions and pledges (a reviewer's finding,
        2026-11-29: 77877 to 44548 when laws 54 to 56 were appended dropped them all, against the owner's word that a
        pledge is kept even while the rule is off). A listed version, with the count of laws it numbered, is one the
        present lists hash to with the laws cut to that count: every other list the version covers (company types,
        goods, sector and researchable technologies, building types, interest groups) unchanged, the laws appended."""
        import dataclasses

        plan = gen.build_plan(state())
        self.assertEqual(cfg.COMPATIBLE_VERSIONS, {77877: 53, 44548: 56, 74687: 62, 90111: 62, 35226: 62,
                                                    39595: 62, 15311: 63})
        # the technologies added later are numbered last (cfg.RESEARCH_APPENDED), so no earlier number moves
        appended = [t.key for t in plan.research if t.key in cfg.RESEARCH_APPENDED]
        self.assertEqual(appended, list(cfg.RESEARCH_APPENDED))
        self.assertEqual([t.key for t in plan.research[len(plan.research) - len(appended):]], appended)
        self.assertEqual([law.key for law in plan.laws[53:56]], ["law_free_trade", "law_protectionism", "law_mercantilism"])
        # colonial step 2b: the Colonization group after the trade candidates (cfg.LAW_GROUPS_AFTER_TRADE)
        self.assertEqual({law.group for law in plan.laws[56:62]}, {"lawgroup_colonization"})
        # then the laws added later to a group already numbered (cfg.LAWS_APPENDED)
        self.assertEqual([law.key for law in plan.laws[62:]], list(cfg.LAWS_APPENDED))
        for version, count in cfg.COMPATIBLE_VERSIONS.items():
            with self.subTest(version=version):
                self.assertTrue(0 < count <= len(plan.laws))
                self.assertNotEqual(version, plan.version())
                later = len(appended) - cfg.COMPATIBLE_RESEARCH_APPENDED.get(version, 0)
                research = plan.research[:len(plan.research) - later]
                # the goods and sector technologies added later are numbered last too (2026-12-16)
                goods_later = len(cfg.GOODS_APPENDED) - cfg.COMPATIBLE_GOODS_APPENDED.get(version, 0)
                goods = plan.goods[:len(plan.goods) - goods_later]
                techs_later = len(cfg.SECTOR_TECHS_APPENDED) - cfg.COMPATIBLE_SECTOR_TECHS_APPENDED.get(version, 0)
                techs = plan.techs[:len(plan.techs) - techs_later]
                # and the building types (2026-12-17)
                bt_later = len(cfg.BUILDINGS_APPENDED) - cfg.COMPATIBLE_BUILDINGS_APPENDED.get(version, 0)
                buildings = plan.buildings[:len(plan.buildings) - bt_later]
                self.assertEqual(dataclasses.replace(plan, laws=plan.laws[:count], research=research, goods=goods,
                                                     techs=techs, buildings=buildings).version(), version)
        self.assertEqual(list(plan.goods[len(plan.goods) - len(cfg.GOODS_APPENDED):]), list(cfg.GOODS_APPENDED))
        self.assertEqual(list(plan.techs[len(plan.techs) - len(cfg.SECTOR_TECHS_APPENDED):]),
                         list(cfg.SECTOR_TECHS_APPENDED))
        self.assertEqual(list(plan.buildings[len(plan.buildings) - len(cfg.BUILDINGS_APPENDED):]),
                         list(cfg.BUILDINGS_APPENDED))
        self.assertEqual(plan.compatible_versions(), [15311, 35226, 39595, 44548, 74687, 77877, 90111])
        # the generator writes no entry that is not (a wrong count, an unknown version, the present one, or another
        # list changed under it), so a save stamped with one gets the full treatment
        bad = {
            "a wrong count": {77877: 52},
            "an unknown version": {12345: 53},
            "the present version": {plan.version(): len(plan.laws)},
        }
        for why, entries in bad.items():
            with self.subTest(left_out=why), mock_compatible(entries):
                self.assertEqual(plan.compatible_versions(), [])
                self.assertIn("var:$VAR$ ?= 0", gen.render_version_trigger(plan))
        moved = dataclasses.replace(plan, goods=["aaa_new_good", *plan.goods])
        self.assertEqual(moved.compatible_versions(), [])

    def test_the_generated_check_names_exactly_the_compatible_versions(self):
        trigger = block(read(gen.TRIGGERS_OUT), "te_pa_gen_ver_compatible")
        listed = [int(v) for v in re.findall(r"var:\$VAR\$ \?= (\d+)", trigger)]
        self.assertEqual(listed, sorted(cfg.COMPATIBLE_VERSIONS))
        self.assertNotIn(gen.build_plan(state()).version(), listed)
        self.assertNotRegex(trigger, r"[<>]", "an exact match: any other stored version is not compatible")


class TariffTest(unittest.TestCase):
    """Task 5b: every good a sector reads has its import tariff reading, the slot readings carry it, and the
    petition's dispatch names every good a market can set a tariff on and every law."""

    @classmethod
    def setUpClass(cls):
        cls.plan = gen.build_plan(state())
        cls.values = read(gen.VALUES_OUT)
        cls.effects = read(gen.EFFECTS_OUT)
        cls.triggers = read(gen.TRIGGERS_OUT)

    def test_every_read_good_has_its_tariff_reading(self):
        goods = self.plan.read_goods()
        self.assertGreater(len(goods), 30)
        for good in goods:
            with self.subTest(good=good):
                self.assertIn(f"\nte_pa_gen_firm_tariff_{good} = {{ value = 0 owner = {{ add = te_pa_gen_tariff_{good} }} }}",
                              self.values)
                body = block(self.values, f"te_pa_gen_tariff_{good}") if good not in self.plan.untradeable else ""
                if good in self.plan.untradeable:
                    self.assertIn(f"\nte_pa_gen_tariff_{good} = {{ value = 0 }}", self.values)
                    continue
                for level, key in gen.TARIFF_LEVELS.items():
                    if level:
                        self.assertIn(f"capital ?= {{ sg:{good} ?= {{ import_tariff_level = {key} }} }} }} value = {level} }}",
                                      body)

    def test_the_slots_carry_the_tariff(self):
        self.assertIn("set_variable = { name = te_pa_g_$SLOT$_tariff value = 0 }", block(self.effects, "te_pa_gen_clear_good"))
        self.assertIn("set_variable = { name = te_pa_g_$SLOT$_tariff value = te_pa_gen_firm_tariff_$GOOD$ }",
                      block(self.effects, "te_pa_gen_read_good"))

    def test_gold_is_read_but_never_set(self):
        self.assertIn("gold", self.plan.untradeable)
        self.assertNotIn("gold", self.plan.tariff_goods())

    def test_the_dispatch_names_every_tariff_good_and_every_law(self):
        tariff_set = block(self.effects, "te_pa_gen_tariff_set")
        by_index = block(self.values, "te_pa_gen_tariff_n")
        barred = block(self.triggers, "te_pa_gen_tariff_barred_n")
        for good in self.plan.tariff_goods():
            n = self.plan.good_index(good)
            with self.subTest(good=good):
                self.assertIn(f"var:$VAR$ ?= {n} }} te_pa_tariff_set_good = {{ GOOD = {good} LEVEL = $LEVEL$ }}", tariff_set)
                self.assertIn(f"var:te_pa_tf_good ?= {n} }} value = te_pa_gen_tariff_{good} }}", by_index)
                self.assertIn(f"var:$VAR$ ?= {n} te_bulk_tariff_barred = {{ GOOD = {good} ARTICLE = no_tariffs }}", barred)
        # No law is started from script any more (2026-11-29, the ai_keeps_enactment fallback).
        self.assertNotIn("te_pa_gen_law_start", self.effects)
        self.assertNotIn("start_enactment", self.effects)
        opened = block(self.triggers, "te_pa_gen_law_n_open")
        for law in self.plan.laws:
            with self.subTest(law=law.key):
                self.assertIn(f"var:$VAR$ ?= {law.index} te_pa_gen_law_open_{law.key} = yes }}", opened)
                self.assertIn(f"\nte_pa_gen_law_index_{law.key} = {law.index}\n", self.values)
        self.assertIn("te_pa_gen_law_index_law_trust_busting", self.values)


class TradePolicyTest(unittest.TestCase):
    """The owner, 2026-11-29: "trade laws (free trade for exporters, protectionism for industry serving domestic
    markets)". Every trade policy is placed on the firm's protection axis (private_actors_config.TRADE_POLICIES); the
    open ones are laws a firm may move to, numbered after the table, whose stance is its protection stance signed by
    the move; a closed one is never asked for."""

    # Numbers saves hold (te_pa_g_law_best_law, te_pa_reason_law, te_pa_pl_law, a petition's ask): pinned.
    PINNED = {"law_traditionalism": 1, "law_state_owned_banking": 48, "law_publicly_funded_elections": 53,
              "law_free_trade": 54, "law_protectionism": 55, "law_mercantilism": 56}

    @classmethod
    def setUpClass(cls):
        cls.data = gen.Data.from_state(state())
        cls.plan = gen.build_plan(state())
        cls.values = read(gen.VALUES_OUT)
        cls.effects = read(gen.EFFECTS_OUT)
        cls.triggers = read(gen.TRIGGERS_OUT)
        cls.custom = read(gen.CUSTOM_LOC_OUT)
        cls.candidates = [k for k, p in cfg.TRADE_POLICIES.items() if p.candidate]

    def test_every_trade_policy_is_placed_with_a_reason(self):
        self.assertEqual(sorted(cfg.TRADE_POLICIES), sorted(self.data.laws_of(cfg.TRADE_POLICY_GROUP)))
        self.assertIn(cfg.TRADE_POLICY_GROUP, cfg.EXCLUDED_LAW_GROUPS)
        for key, policy in cfg.TRADE_POLICIES.items():
            with self.subTest(law=key):
                self.assertTrue(policy.why.strip())
                self.assertIn(policy.protection, (0, 1, 2, 3))
                closed = any(re.fullmatch(r"country_disallow_trade\w*_bool", m) for m in self.data.law_modifier_keys(key))
                self.assertEqual(policy.candidate, not closed, "a firm never asks for a policy that ends its own trade")
                if closed:
                    self.assertEqual(policy.protection, max(p.protection for p in cfg.TRADE_POLICIES.values()))
        places = {k: p.protection for k, p in cfg.TRADE_POLICIES.items() if p.candidate}
        self.assertEqual(places, {"law_free_trade": 0, "law_mercantilism": 1, "law_protectionism": 2})

    def test_the_new_numbers_follow_the_old_and_none_moved(self):
        laws = self.plan.laws
        table = [key for group, rows in cfg.LAW_TABLE.items() if group not in cfg.LAW_GROUPS_AFTER_TRADE
                 for key in rows if key in self.data.laws and key not in cfg.LAWS_APPENDED]
        late = [key for group in cfg.LAW_GROUPS_AFTER_TRADE for key in cfg.LAW_TABLE[group] if key in self.data.laws]
        late += cfg.LAWS_APPENDED
        self.assertEqual([law.key for law in laws[:len(table)]], table)
        self.assertEqual([law.index for law in laws], list(range(1, len(laws) + 1)))
        trade = laws[len(table):len(table) + len(self.candidates)]
        self.assertEqual([law.key for law in trade], self.candidates)
        self.assertTrue(all(law.group == cfg.TRADE_POLICY_GROUP for law in trade))
        # the groups added later follow the trade candidates, so no number a save holds moved
        self.assertEqual([law.key for law in laws[len(table) + len(self.candidates):]], late)
        by_key = {law.key: law.index for law in laws}
        for key, n in self.PINNED.items():
            self.assertEqual(by_key[key], n, key)
        for key, policy in cfg.TRADE_POLICIES.items():
            if not policy.candidate:
                self.assertNotIn(key, by_key)

    def stance(self, law, place, protection):
        """The generated stance of `law` for a firm of protection stance `protection` under the policy at `place`."""
        body = block(self.values, f"te_pa_gen_stance_{law}")
        value = 0.0
        for op, at, how in re.findall(r"te_pa_gen_trade_pos ([<>]) (\d) \} \} (add|subtract) = te_pa_trade_stance_value", body):
            if (op == "<" and place < int(at)) or (op == ">" and place > int(at)):
                value = protection if how == "add" else -protection
                break
        self.assertIn("min = -2", body)
        self.assertIn("max = 2", body)
        return value

    def opens_under(self, law, in_force):
        """Whether the generated open-law trigger lets `law` open with the policy `in_force` (its OR of policies in
        force, where it has one; the law itself in force never opens)."""
        body = block(self.triggers, f"te_pa_gen_law_open_{law}")
        if law == in_force:
            return False
        held = re.search(r"\n\tOR = \{((?: has_law = law_type:\w+)+) \}\n", body)
        return held is None or in_force in re.findall(r"law_type:(\w+)", held.group(1))

    def best(self, place, protection, in_force=None):
        """The candidates the pick draws among: those open (te_pa_gen_law_open_<law>) at the highest stance above 0
        (te_pa_gen_law_pick_open). `in_force` the policy at `place`, by default the first listed there."""
        in_force = in_force or next(k for k, p in cfg.TRADE_POLICIES.items() if p.protection == place)
        stances = {law.key: self.stance(law.key, place, protection) for law in self.plan.laws
                   if law.group == cfg.TRADE_POLICY_GROUP and self.opens_under(law.key, in_force)}
        top = max([0, *stances.values()])
        return ({k for k, s in stances.items() if s == top} if top > 0 else set()), top

    def test_an_exporter_asks_for_a_freer_policy_and_an_import_competing_firm_a_more_protective_one(self):
        place = {k: p.protection for k, p in cfg.TRADE_POLICIES.items()}
        # the policy in force reads 0 for every firm: no move
        for key in self.candidates:
            for protection in (-2, -1, 1, 2):
                self.assertEqual(self.stance(key, place[key], protection), 0)
        exporter, domestic = -1, 1  # an exported output; an output the market imports
        # an exporter: a freer policy; a firm whose output the market imports: a more protective one. Mercantilism is
        # open only from a closed policy (vanilla's AI enacts it from neither open one), so from an open policy each
        # firm has one trade policy to ask for, and from a closed one an exporter draws among the three.
        self.assertEqual(self.best(place["law_protectionism"], exporter), ({"law_free_trade"}, 1))
        self.assertEqual(self.best(place["law_mercantilism"], exporter), ({"law_free_trade"}, 1))
        for closed in ("law_isolationism", "law_canton_system", "law_sakoku"):
            self.assertEqual(self.best(place[closed], exporter, closed), (set(self.candidates), 1), closed)
            self.assertEqual(self.best(place[closed], domestic, closed), (set(), 0), closed)
        self.assertEqual(self.best(place["law_free_trade"], domestic), ({"law_protectionism"}, 1))
        self.assertEqual(self.best(place["law_mercantilism"], domestic), ({"law_protectionism"}, 1))
        self.assertEqual(self.best(place["law_free_trade"], exporter), (set(), 0))
        self.assertEqual(self.best(place["law_protectionism"], domestic), (set(), 0))
        self.assertEqual(self.stance("law_mercantilism", place["law_protectionism"], exporter), 1)
        self.assertEqual(self.stance("law_mercantilism", place["law_free_trade"], exporter), -1)
        # the policy in force, read by its place
        trade_pos = block(self.values, "te_pa_gen_trade_pos")
        for key, policy in cfg.TRADE_POLICIES.items():
            self.assertIn(f"has_law = law_type:{key} }} value = {policy.protection} }}", trade_pos)
        # the stance reads this turn's readings, not last turn's te_pa_trade
        self.assertIn("te_pa_trade_stance_value = {", read(Path("common/script_values/te_pa_goals_values.txt")))

    def test_mercantilism_opens_only_from_a_closed_policy(self):
        """A reviewer's finding and the coordinator's call, 2026-11-29: vanilla's law_mercantilism has
        ai_will_do = { NOR = { has_law_or_variant = law_type:law_protectionism  has_law_or_variant =
        law_type:law_free_trade } }, so an AI government that took up a petition for it from an open policy broke the
        pledge every time; for every country it is a candidate only from a closed policy."""
        closed = [k for k, p in cfg.TRADE_POLICIES.items() if not p.candidate]
        self.assertEqual(sorted(closed), ["law_canton_system", "law_isolationism", "law_sakoku"])
        self.assertTrue(cfg.TRADE_POLICIES["law_mercantilism"].only_from_closed)
        self.assertEqual([k for k, p in cfg.TRADE_POLICIES.items() if p.only_from_closed], ["law_mercantilism"])
        opened = block(self.triggers, "te_pa_gen_law_open_law_mercantilism")
        self.assertIn("\tOR = {" + "".join(f" has_law = law_type:{k}" for k in closed) + " }\n", opened)
        for key in ("law_free_trade", "law_protectionism"):
            self.assertNotIn("has_law = law_type:law_isolationism", block(self.triggers, f"te_pa_gen_law_open_{key}"))
        for in_force in cfg.TRADE_POLICIES:
            self.assertEqual(self.opens_under("law_mercantilism", in_force), in_force in closed, in_force)
        # vanilla's AI rule it follows, read from the merged data
        self.assertEqual(plain(gen._unwrap(gen._body(self.data.laws, "law_mercantilism")["ai_will_do"])),
                         parsed_trigger("NOR = { has_law_or_variant = law_type:law_protectionism "
                                        "has_law_or_variant = law_type:law_free_trade }"))

    def test_they_join_the_picks_but_the_in_force_one(self):
        pick = block(self.effects, "te_pa_gen_law_pick")
        for key in self.candidates:
            n = self.plan.laws[[law.key for law in self.plan.laws].index(key)].index
            with self.subTest(law=key):
                self.assertNotIn(f"te_pa_gen_law_pick_in_force = {{ LAW = {key} ", pick)
                side = f"SIDE = te_pa_gen_stance_{key}"
                self.assertIn(f"te_pa_gen_law_pick_open = {{ LAW = {key} N = {n} {side} }}", pick)
                self.assertIn(f"te_pa_gen_law_pick_enacting = {{ LAW = {key} N = {n} {side} }}", pick)
                self.assertIn(f"te_pa_gen_law_open_{key} = yes }} }} min = te_pa_gen_stance_{key}",
                              block(self.values, "te_pa_gen_stance_best_available"))
                self.assertNotIn(key, block(self.values, "te_pa_gen_stance_in_force_worst"))

    def test_a_pledge_the_sides_and_the_names_cover_the_new_numbers(self):
        for key in self.candidates:
            n = [law.key for law in self.plan.laws].index(key) + 1
            with self.subTest(law=key):
                # a pledge for it is kept by it in force, or begun by its enactment
                self.assertIn(f"AND = {{ var:$VAR$ ?= {n} has_law = law_type:{key} }}",
                              block(self.triggers, "te_pa_gen_law_n_in_force"))
                self.assertIn(f"is_enacting_law = law_type:{key} }} value = {n} }}",
                              block(self.values, "te_pa_gen_enacting_law_index"))
                self.assertIn(f"AND = {{ var:$VAR$ ?= {n} te_pa_gen_law_open_{key} = yes }}",
                              block(self.triggers, "te_pa_gen_law_n_open"))
                # the sides: each firm by its own stance, its protection stance signed by the move
                self.assertIn(f"var:te_pa_pt_law ?= {n} }} }} value = te_pa_gen_stance_{key} }}",
                              block(self.values, "te_pa_gen_stance_petition"))
                self.assertIn("te_pa_trade_stance_value", block(self.values, f"te_pa_gen_stance_{key}"))
                # an AI government's groups, and the groups a firm's side money goes to, by law_stance on it
                for name in ("te_pa_gen_ig_petition_stance", "te_pa_gen_ig_stake_stance"):
                    self.assertIn(f"law_stance = {{ law = law_type:{key} value > approve }}", block(self.values, name))
                # its name in every list a number becomes a name in
                for entry in cfg.NAME_LOCS:
                    if entry.kind == "law":
                        self.assertRegex(block(self.custom, entry.key),
                                         rf"var:{entry.variable} \?= {n} \}}\s*localization_key = {key}\n")

    def test_a_friendly_laws_pressure_reads_each_trade_policy_once(self):
        goals = read(Path("common/script_values/te_pa_goals_values.txt"))
        ops = [line.strip() for line in block(goals, "te_pa_p_law_value").strip().splitlines()
               if not line.strip().startswith("#")]
        # The privileges spec § 7.2: a council seat scales what it presses for (te_pa_pv_law_press_mult).
        self.assertEqual(ops, ["value = te_pa_p_law_in_force", "min = te_pa_p_law_trade",
                               "min = te_pa_p_law_enacting_against", "min = te_pa_p_law_enacting_for",
                               "min = te_pa_p_law_open", "add = te_pa_p_law_tariff_want",
                               "multiply = te_pa_pv_law_press_mult", "min = 0", "max = te_pa_pressure_max"])
        enacting = block(goals, "te_pa_trade_enacting_burden_value")
        self.assertIn("te_pa_gen_trade_enacting_closed = yes", enacting)
        for key in self.candidates:
            self.assertNotIn(key, enacting, "a candidate being enacted is the law pick's, read once")
        closed = block(self.triggers, "te_pa_gen_trade_enacting_closed")
        self.assertEqual(sorted(re.findall(r"law_type:(\w+)", closed)),
                         sorted(k for k, p in cfg.TRADE_POLICIES.items() if not p.candidate))
        self.assertNotIn("te_pa_trade_enacting_protective", read(Path("common/scripted_triggers/te_pa_core_triggers.txt")))


class LawDrawTest(unittest.TestCase):
    """Among the laws a firm could move to that share its best score, the one it names is a fair draw (the owner's
    "sufficiently dynamic" law goal and "a bit of randomness", 2026-11-29): a reservoir draw as te_pa_gen_law_pick
    walks the laws, the n-th tied law taking the pick with a chance of 1 in n, once a turn. pa5 (the owner,
    2026-12-01: "the firm should aim for what is plausible"): the score is the firm's side times the law's chance to
    advance if enacted now, a law at or below te_pa_law_pick_floor is no candidate, and the law a campaign, a petition
    or a pledge already names stays the pick unless another scores te_pa_law_pick_keep times as much or more (the
    third pass kept the campaign's law among tied laws; a tie keeps it still)."""

    FLOOR, KEEP = 0.05, 1.25

    @classmethod
    def setUpClass(cls):
        cls.effects = read(gen.EFFECTS_OUT)
        cls.values = read(gen.VALUES_OUT)
        cls.helper = block(cls.effects, "te_pa_gen_law_pick_open")
        cls.pick = block(cls.effects, "te_pa_gen_law_pick")
        cls.plan = gen.build_plan(state())
        cls.camp_values = read(Path("common/script_values/te_pa_campaign_values.txt"))

    def test_the_helper_reads_the_chance_after_the_cheap_tests_and_scores_side_by_chance(self):
        h = self.helper
        # the side once, then the cheap tests (side above 0, open, allowed), then the one chance read
        self.assertIn("set_variable = { name = te_pa_g_law_try_side value = $SIDE$ }", h)
        self.assertEqual(h.count("$SIDE$"), 1, "the side is evaluated once a law")
        self.assertEqual(h.count("te_pa_gen_try_chance"), 1)
        read_at = h.index("set_variable = { name = te_pa_g_law_try_chance value = te_pa_gen_try_chance }")
        for cheap in ("var:te_pa_g_law_try_side > 0", "owner = { te_pa_gen_law_open_$LAW$ = yes }",
                      "te_pa_camp_law_allowed = { VAR = te_pa_g_law_try }"):
            self.assertLess(h.index(cheap), read_at, cheap)
        # the floor, then the score: the side times the chance
        floor_at = h.index("limit = { var:te_pa_g_law_try_chance > te_pa_law_pick_floor }")
        self.assertLess(read_at, floor_at)
        self.assertRegex(h, r"set_variable = \{ name = te_pa_g_law_try_score value = var:te_pa_g_law_try_side \}\s*"
                            r"change_variable = \{ name = te_pa_g_law_try_score multiply = var:te_pa_g_law_try_chance \}")
        self.assertIn("change_variable = { name = te_pa_g_law_floor_n add = 1 }", h[floor_at:])
        self.assertLess(h.index("change_variable = { name = te_pa_g_law_cands add = 1 }"), read_at)

    def test_the_helper_keeps_a_higher_score_and_draws_among_equal_ones(self):
        # pa5's close laws drawn: the walk compares the scores times the factor (te_pa_g_law_try_drawn) against the
        # highest of those so far (te_pa_g_law_pick_drawn), and stores the named law's score without it
        higher_at = self.helper.index("limit = { var:te_pa_g_law_try_drawn > var:te_pa_g_law_pick_drawn }")
        tie_at = self.helper.index("limit = { var:te_pa_g_law_try_drawn >= var:te_pa_g_law_pick_drawn }")
        higher, tie = self.helper[higher_at:tie_at], self.helper[tie_at:]
        for name, value in (("te_pa_g_law_best", "var:te_pa_g_law_try_side"), ("te_pa_g_law_best_law", "$N$"),
                            ("te_pa_g_law_best_score", "var:te_pa_g_law_try_score"),
                            ("te_pa_g_law_best_chance", "var:te_pa_g_law_try_chance"), ("te_pa_g_law_best_ties", "1"),
                            ("te_pa_g_law_pick_drawn", "var:te_pa_g_law_try_drawn")):
            self.assertIn(f"set_variable = {{ name = {name} value = {value} }}", higher)
        self.assertNotIn("random", higher)
        self.assertLess(tie.index("change_variable = { name = te_pa_g_law_best_ties add = 1 }"),
                        tie.index("chance = te_pa_gen_law_tie_chance"))
        draw = tie[tie.index("random = {"):]
        # the law drawn carries its own side (the goal's pressure reads it), score and chance; the drawn score it tied
        # is the same, so te_pa_g_law_pick_drawn stays
        for name, value in (("te_pa_g_law_best_law", "$N$"), ("te_pa_g_law_best", "var:te_pa_g_law_try_side"),
                            ("te_pa_g_law_best_score", "var:te_pa_g_law_try_score"),
                            ("te_pa_g_law_best_chance", "var:te_pa_g_law_try_chance")):
            self.assertIn(f"set_variable = {{ name = {name} value = {value} }}", draw)
        self.assertNotIn("name = te_pa_g_law_pick_drawn value", tie)
        # no comparison reads the stored score any more: the walk's are on the drawn scores, the keep's on the top
        self.assertNotIn("var:te_pa_g_law_best_score", self.helper)
        chance = [line.strip() for line in block(self.values, "te_pa_gen_law_tie_chance").strip().splitlines()]
        self.assertEqual(chance, ["value = 100", "if = {",
                                  "limit = { has_variable = te_pa_g_law_best_ties var:te_pa_g_law_best_ties > 1 }",
                                  "divide = var:te_pa_g_law_best_ties", "}"])

    def test_the_kept_law_is_read_in_the_walk_and_named_after_it(self):
        self.assertRegex(self.helper, r"limit = \{ var:te_pa_g_law_keep \?= \$N\$ \}\s*"
                                      r"set_variable = \{ name = te_pa_g_law_kept_score value = var:te_pa_g_law_try_score \}")
        # the kept law is recorded only inside the floor's branch, after its score is made: a kept law at the floor
        # records nothing, so it is let go (the walk model's `continue`)
        h = self.helper
        floor_at = h.index("limit = { var:te_pa_g_law_try_chance > te_pa_law_pick_floor }")
        score_at = h.index("change_variable = { name = te_pa_g_law_try_score multiply = var:te_pa_g_law_try_chance }")
        kept_at = h.index("limit = { var:te_pa_g_law_keep ?= $N$ }")
        at_floor = h.index("change_variable = { name = te_pa_g_law_floor_n add = 1 }")
        self.assertLess(floor_at, score_at)
        self.assertLess(score_at, kept_at)
        self.assertLess(kept_at, at_floor)
        self.assertEqual(h.count("te_pa_g_law_kept_score"), 1)
        lines = [line.strip() for line in self.pick.strip().splitlines()]
        self.assertIn("set_variable = { name = te_pa_g_law_keep value = te_pa_law_keep_value }", lines)
        opens = [i for i, line in enumerate(lines) if line.startswith("te_pa_gen_law_pick_open = ")]
        after = lines[opens[-1] + 1:]
        # the keep reads the walk's highest score without the draw's factor (pa5's close laws drawn), so the draw
        # decides which of the close laws is named and never whether the kept law stays
        self.assertEqual(after[:4], ["if = {", "limit = {", "has_variable = te_pa_g_law_kept_score",
                                     "var:te_pa_g_law_pick_top < te_pa_law_pick_keep_line"])
        for name, value in (("te_pa_g_law_best", "var:te_pa_g_law_kept_side"), ("te_pa_g_law_best_law", "var:te_pa_g_law_keep"),
                            ("te_pa_g_law_best_score", "var:te_pa_g_law_kept_score"),
                            ("te_pa_g_law_best_chance", "var:te_pa_g_law_kept_chance")):
            self.assertIn(f"set_variable = {{ name = {name} value = {value} }}", after[:12])
        # every temporary of the walk goes after the pick; the persistent readings stay
        for var in ("te_pa_g_law_keep", "te_pa_g_law_kept_score", "te_pa_g_law_kept_side", "te_pa_g_law_kept_chance",
                    "te_pa_g_law_try", "te_pa_g_law_try_side", "te_pa_g_law_try_chance", "te_pa_g_law_try_score",
                    "te_pa_g_law_try_drawn", "te_pa_g_law_pick_drawn", "te_pa_g_law_pick_top"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", lines)
        # the two the walk compares against start at 0 before it
        for var in ("te_pa_g_law_pick_drawn", "te_pa_g_law_pick_top"):
            self.assertLess(lines.index(f"set_variable = {{ name = {var} value = 0 }}"), opens[0])
        for var in ("best_score", "best_chance", "cands", "floor_n"):
            self.assertIn(f"set_variable = {{ name = te_pa_g_law_{var} value = 0 }}", lines[:16])
            self.assertNotIn(f"te_pa_drop = {{ VAR = te_pa_g_law_{var} }}", lines)
        # the kept law: the campaign's, else the petition's, else a law pledge's (the last if that holds wins)
        keep = block(self.camp_values, "te_pa_law_keep_value")
        self.assertLess(keep.index("var:te_pa_pl_kind ?= 1"), keep.index("value = var:te_pa_move_law"))
        self.assertLess(keep.index("value = var:te_pa_move_law"), keep.index("value = var:te_pa_camp_law"))
        line = block(self.camp_values, "te_pa_law_pick_keep_line")
        self.assertIn("value = var:te_pa_g_law_kept_score", line)
        self.assertIn("multiply = te_pa_law_pick_keep", line)

    def test_the_numbers(self):
        self.assertRegex(self.camp_values, r"(?m)^te_pa_law_pick_floor = 0\.05$")
        self.assertRegex(self.camp_values, r"(?m)^te_pa_law_pick_keep = 1\.25$")
        self.assertRegex(self.camp_values, r"(?m)^te_pa_law_pick_spread = 0\.05$")
        self.assertEqual(self.SPREAD, float(self.number("te_pa_law_pick_spread")))
        self.assertEqual(self.KEEP, float(self.number("te_pa_law_pick_keep")))

    def number(self, name):
        return re.search(rf"(?m)^{name} = ([-\d.]+)\s*$", self.camp_values).group(1)

    def test_the_keep_margin_is_wider_than_the_draws_widest_swing(self):
        """The coordinator's design (pa5, close laws drawn): te_pa_law_pick_keep stays above (1 + spread) / (1 - spread),
        the most the factor can move one law's score against another's (1.05 / 0.95, about 1.105). Then a firm that
        lets its kept law go names a law scoring more than it, never one the draw lifted past it; and a law within the
        draw's reach of the kept one could not take its place even with the keep read on drawn scores. Read from the
        file, so a later change to either number fails here."""
        keep, spread = float(self.number("te_pa_law_pick_keep")), float(self.number("te_pa_law_pick_spread"))
        self.assertGreaterEqual(spread, 0)
        self.assertLess(spread, 1)
        self.assertGreater(keep, (1 + spread) / (1 - spread))

    def test_the_factor_is_one_plus_a_signed_draw_and_one_with_the_spread_at_0_or_the_switch_off(self):
        factor = [line.strip() for line in block(self.camp_values, "te_pa_law_pick_factor").strip().splitlines()]
        self.assertEqual(factor, ["value = 1", "if = {", "limit = {", "te_pa_law_pick_spread > 0",
                                  "te_pa_gen_law_pick_by_chance > 0", "}", "add = {", "fixed_range = {",
                                  "min = te_pa_law_pick_spread_neg", "max = te_pa_law_pick_spread", "}", "}", "}"])
        self.assertRegex(self.camp_values,
                         r"(?m)^te_pa_law_pick_spread_neg = \{ value = te_pa_law_pick_spread multiply = -1 \}$")
        # beside the floor and the keep
        at = self.camp_values.index
        self.assertLess(at("te_pa_law_pick_floor = "), at("te_pa_law_pick_spread = "))
        self.assertLess(at("te_pa_law_pick_keep = "), at("te_pa_law_pick_spread = "))

    def test_each_helper_reads_the_factor_once_a_law_after_the_floor_and_before_its_comparisons(self):
        for name in ("te_pa_gen_law_pick_open", "te_pa_gen_labor_pick_open"):
            h = block(self.effects, name)
            with self.subTest(helper=name):
                self.assertEqual(h.count("te_pa_law_pick_factor"), 1, "one roll a law")
                self.assertRegex(h, r"change_variable = \{ name = te_pa_g_law_try_score multiply = var:te_pa_g_law_try_chance \}\s*"
                                    r"set_variable = \{ name = te_pa_g_law_try_drawn value = var:te_pa_g_law_try_score \}\s*"
                                    r"change_variable = \{ name = te_pa_g_law_try_drawn multiply = te_pa_law_pick_factor \}")
                floor_at = h.index("limit = { var:te_pa_g_law_try_chance > te_pa_law_pick_floor }")
                factor_at = h.index("te_pa_law_pick_factor")
                self.assertLess(floor_at, factor_at, "the floor is read on the chance before the factor")
                for test in ("limit = { var:te_pa_g_law_try_drawn > var:te_pa_g_law_pick_drawn }",
                             "limit = { var:te_pa_g_law_try_drawn >= var:te_pa_g_law_pick_drawn }"):
                    self.assertLess(factor_at, h.index(test))
                # the top and the kept score are scores without the factor
                self.assertRegex(h, r"limit = \{ var:te_pa_g_law_try_score > var:te_pa_g_law_pick_top \}\s*"
                                    r"set_variable = \{ name = te_pa_g_law_pick_top value = var:te_pa_g_law_try_score \}")
                self.assertIn("set_variable = { name = te_pa_g_law_kept_score value = var:te_pa_g_law_try_score }", h)
                self.assertNotIn("_score value = var:te_pa_g_law_try_drawn", h)

    def test_the_floor_is_the_spare_authority_bonus(self):
        """The 0.05 a law nobody in government backs reads is no engine floor but the mod's spare-authority bonus
        (REPLACE:legislative_efficiency's country_law_enactment_success_add, scaled by spare authority; the owner,
        2026-12-01), so the floor moves with it: a law at or below it has nothing behind it but spare authority."""
        mods = read(Path("common/static_modifiers/extra_modifiers.txt"))
        body = re.search(r"(?ms)^REPLACE:legislative_efficiency = \{\n(.*?)^\}", mods)
        self.assertIsNotNone(body, "REPLACE:legislative_efficiency in extra_modifiers.txt")
        bonus = re.findall(r"(?m)^\s*country_law_enactment_success_add = ([-\d.]+)\s*$", body.group(1))
        self.assertEqual(len(bonus), 1, "one success line in legislative_efficiency")
        floor = re.search(r"(?m)^te_pa_law_pick_floor = ([-\d.]+)\s*$", self.camp_values).group(1)
        self.assertEqual(float(floor), float(bonus[0]),
                         "te_pa_law_pick_floor is legislative_efficiency's country_law_enactment_success_add: change both")
        # each comment names the other
        self.assertIn("te_pa_law_pick_floor", mods[:mods.index("REPLACE:legislative_efficiency")][-600:])
        self.assertIn("legislative_efficiency", self.camp_values[:self.camp_values.index("te_pa_law_pick_floor = ")][-1500:])

    @classmethod
    def walk(cls, laws, rng, keep=0, factors=None):
        """The generated pick over laws (a law's index, the firm's side on it, its chance; every law open and
        allowed), rolled with rng: (the side named, the law named). `factors` is each law's te_pa_law_pick_factor at
        this pick, by its index (pa5's close laws drawn; a law not in it reads 1, as every law does with the spread at
        0), given rather than rolled so a case stays deterministic: the walk compares the scores times their factors,
        and the keep reads the highest score and the kept law's without them."""
        factors = factors or {}
        best, best_law, best_drawn, top, ties, kept = 0, 0, 0, 0, 0, None
        for n, side, chance in laws:
            if side <= 0 or chance <= cls.FLOOR:
                continue
            score = side * chance
            drawn = score * factors.get(n, 1)
            top = max(top, score)
            if n == keep:
                kept = (side, score)
            if drawn > best_drawn:
                best, best_law, best_drawn, ties = side, n, drawn, 1
            elif drawn >= best_drawn:
                ties += 1
                if rng.random() * 100 < 100 / ties:
                    best, best_law = side, n
        if kept and top < kept[1] * cls.KEEP:
            best, best_law = kept[0], keep
        return best, best_law

    @classmethod
    def walk_2214(cls, laws, rng, keep=0):
        """#2214's pick, as its LawDrawTest modelled it before the draw among close laws: the reference a spread of 0
        must reproduce."""
        best, best_law, best_score, ties, kept = 0, 0, 0, 0, None
        for n, side, chance in laws:
            if side <= 0 or chance <= cls.FLOOR:
                continue
            score = side * chance
            if n == keep:
                kept = (side, score)
            if score > best_score:
                best, best_law, best_score, ties = side, n, score, 1
            elif score >= best_score:
                ties += 1
                if rng.random() * 100 < 100 / ties:
                    best, best_law = side, n
        if kept and best_score < kept[1] * cls.KEEP:
            best, best_law = kept[0], keep
        return best, best_law

    SPREAD = 0.05

    @classmethod
    def roll(cls, laws, rng, spread=None):
        """Each law's factor at one pick: 1 plus a draw between minus and plus the spread (te_pa_law_pick_factor)."""
        spread = cls.SPREAD if spread is None else spread
        return {n: 1 + rng.uniform(-spread, spread) for n, _, _ in laws}

    @staticmethod
    def cases(rng, count):
        """Random walks: up to eight laws, sides in half steps (some not favored), chances from a short list so scores
        tie often, some at or below the floor; the kept law one of them or none."""
        for _ in range(count):
            laws = [(n, rng.choice((-1, 0, 0.5, 1, 1.5, 2)), rng.choice((0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.5)))
                    for n in rng.sample(range(1, 57), rng.randint(1, 8))]
            yield laws, rng.choice([0] + [n for n, _, _ in laws])

    def test_a_spread_of_zero_is_2214s_pick_exactly(self):
        import random
        cases = random.Random(5)
        for i, (laws, keep) in enumerate(self.cases(cases, 3000)):
            for factors in (None, {n: 1 for n, _, _ in laws}, self.roll(laws, cases, spread=0)):
                self.assertEqual(self.walk(laws, random.Random(i), keep, factors), self.walk_2214(laws, random.Random(i), keep),
                                 (laws, keep))

    def test_close_laws_change_places_the_closer_the_more_often_and_far_ones_never(self):
        import random
        rng = random.Random(13)
        # Sweden in the 1900 save: No Workers' Rights (9) read 0.1744 and Child Labor Allowed (12) 0.17355, both at
        # side 2 for its labor-heavy firms; 0.5% apart, #2214's pick always names 9, the draw names 12 about 45% of the time
        sweden = [(9, 2, 0.1744), (12, 2, 0.17355)]
        self.assertEqual(self.walk(sweden, rng), (2, 9))
        named = collections.Counter(self.walk(sweden, rng, factors=self.roll(sweden, rng))[1] for _ in range(6000))
        self.assertAlmostEqual(named[12] / 6000, 0.45, delta=0.03)
        # 5% apart: the lower about 1 time in 8; 10% apart: almost never; 10.6% apart (past 1.05 / 0.95): never
        for ratio, share, delta in ((1.05, 0.131, 0.02), (1.10, 0.001, 0.003), (1.106, 0.0, 0.0)):
            laws = [(16, 1, 0.3 * ratio), (17, 1, 0.3)]
            named = collections.Counter(self.walk(laws, rng, factors=self.roll(laws, rng))[1] for _ in range(6000))
            with self.subTest(ratio=ratio):
                self.assertAlmostEqual(named[17] / 6000, share, delta=delta)
        laws = [(16, 1, 0.3 * 1.106), (17, 1, 0.3)]
        for _ in range(2000):
            self.assertEqual(self.walk(laws, rng, factors=self.roll(laws, rng)), (1, 16))
        # at the extremes the factor allows: 1.105 apart ties at most, never passes
        extreme = {16: 1 - self.SPREAD, 17: 1 + self.SPREAD}
        self.assertEqual(self.walk([(16, 1, 0.3 * 1.1053), (17, 1, 0.3)], rng, factors=extreme), (1, 16))
        self.assertEqual(self.walk([(16, 1, 0.3 * 1.10), (17, 1, 0.3)], rng, factors=extreme), (1, 17))
        # the floor is read on the chance before the factor: a law at the floor is never named, however it rolls
        self.assertEqual(self.walk([(16, 2, 0.05), (17, 1, 0.06)], rng, factors={16: 1.05, 17: 0.95}), (1, 17))

    def test_the_draw_never_decides_whether_a_kept_law_stays(self):
        """Whether the kept law stays is the same with the factors as without (both read scores without them), and a
        firm that lets it go names a law scoring more than it (the keep's margin over the widest swing)."""
        import random
        cases = random.Random(17)
        seen = collections.Counter()
        for i, (laws, keep) in enumerate(self.cases(cases, 6000)):
            score = {n: side * chance for n, side, chance in laws if side > 0 and chance > self.FLOOR}
            if keep not in score:
                continue
            plain = self.walk(laws, random.Random(i), keep)
            factors = self.roll(laws, cases)
            drawn = self.walk(laws, random.Random(i), keep, factors)
            self.assertEqual(plain[1] == keep, drawn[1] == keep, (laws, keep, factors))
            if drawn[1] != keep:
                self.assertGreater(score[drawn[1]], score[keep], (laws, keep, factors))
            seen["kept" if drawn[1] == keep else "let go"] += 1
        self.assertGreater(min(seen.values()), 100, seen)
        # a law 1.2 times the kept one, which the draw could lift past 1.25 times it, never takes its place
        for _ in range(500):
            self.assertEqual(self.walk([(16, 1, 0.30), (17, 1, 0.36)], cases, keep=16, factors={16: 0.95, 17: 1.05}),
                             (1, 16))

    def test_a_plausible_law_beats_a_favored_one_with_no_backing(self):
        import random
        rng = random.Random(7)
        # the brief's cases: 2 at 28% beats 1 at 30%; 1 at 25% beats 2 at the floor
        self.assertEqual(self.walk([(16, 2, 0.28), (17, 1, 0.30)], rng), (2, 16))
        self.assertEqual(self.walk([(16, 2, 0.05), (17, 1, 0.25)], rng), (1, 17))
        # a law at or below the floor is no candidate; with none the firm names no law, and its side reads 0
        self.assertEqual(self.walk([(16, 2, 0.05), (9, 1, 0.0), (17, 1, 0.012)], rng), (0, 0))
        self.assertEqual(self.walk([(16, 2, 0.0501)], rng), (2, 16))
        # a law it does not favor is never named, whatever its chance
        self.assertEqual(self.walk([(18, 0, 0.9), (19, -1, 0.9)], rng), (0, 0))

    def test_each_tied_law_can_be_named_and_a_higher_one_always_is(self):
        import random
        rng = random.Random(11)
        # 1 x 0.5 and 2 x 0.25 tie; 1 x 0.25 is lower
        laws = [(3, 1, 0.5), (20, 1, 0.25), (54, 2, 0.25)]
        named = collections.Counter(self.walk(laws, rng)[1] for _ in range(4000))
        self.assertEqual(set(named), {3, 54}, "both laws at the best score are named, the lower one never")
        self.assertAlmostEqual(named[3] / 4000, 0.5, delta=0.04)
        # the law drawn carries its own side
        sides = {law: side for law, side in (self.walk(laws, rng)[::-1] for _ in range(200))}
        self.assertEqual(sides, {3: 1, 54: 2})
        for _ in range(200):
            self.assertEqual(self.walk([(3, 1, 0.25), (20, 2, 0.3), (54, 1, 0.5)], rng), (2, 20))

    def test_the_named_law_is_kept_unless_another_scores_a_quarter_more(self):
        import random
        rng = random.Random(3)
        # kept among tied laws (the third pass's rule), never drawn away
        for _ in range(200):
            self.assertEqual(self.walk([(3, 1, 0.5), (54, 2, 0.25)], rng, keep=54), (2, 54))
            self.assertEqual(self.walk([(54, 2, 0.25), (3, 1, 0.5)], rng, keep=54), (2, 54))
        # and against a law a little ahead: 0.3 x 1.24 is not enough, 0.3 x 1.25 is
        self.assertEqual(self.walk([(16, 1, 0.30), (17, 1, 0.372)], rng, keep=16), (1, 16))
        self.assertEqual(self.walk([(16, 1, 0.30), (17, 1, 0.375)], rng, keep=16), (1, 17))
        self.assertEqual(self.walk([(17, 1, 0.375), (16, 1, 0.30)], rng, keep=16), (1, 17))
        # only while it is still a candidate: at the floor, or no longer favored, it is let go
        self.assertEqual(self.walk([(16, 2, 0.05), (17, 1, 0.10)], rng, keep=16), (1, 17))
        self.assertEqual(self.walk([(16, 0, 0.5), (17, 1, 0.10)], rng, keep=16), (1, 17))

    def test_the_reservoirs_chances_are_one_in_the_count(self):
        from fractions import Fraction
        most = len([law for law in self.plan.laws if law.row.terms])
        for n in range(1, most + 1):
            with self.subTest(ties=n):
                chance = [Fraction(100, k) / 100 for k in range(1, n + 1)]  # te_pa_gen_law_tie_chance at each count
                for k in range(1, n + 1):
                    kept = chance[k - 1]
                    for j in range(k + 1, n + 1):
                        kept *= 1 - chance[j - 1]
                    self.assertEqual(kept, Fraction(1, n))

    def test_the_draw_is_in_one_place_once_a_turn(self):
        self.assertEqual(self.helper.count("random = {"), 1)
        self.assertNotIn("random", self.pick)
        lines = [line.strip() for line in self.pick.strip().splitlines()]
        self.assertIn("set_variable = { name = te_pa_g_law_best_ties value = 0 }", lines[:8])
        opens = [i for i, line in enumerate(lines) if line.startswith("te_pa_gen_law_pick_open = ")]
        self.assertIn("remove_variable = te_pa_g_law_best_ties", lines[opens[-1] + 1:opens[-1] + 14])
        # te_pa_gen_law_pick runs at the turn, and again only when the generator's version changes (te_pa_gen_ver_firm)
        callers = []
        for path in sorted((ROOT / "common").rglob("te_pa_*.txt")):
            if "_gen_" in path.name:
                continue
            text = path.read_text(encoding="utf-8-sig")
            for m in re.finditer(r"^(\w+) = \{", text, re.M):
                body = block(text, m.group(1))
                if re.search(r"\bte_pa_gen_law_pick = yes", body):
                    callers.append(m.group(1))
        self.assertEqual(sorted(callers), ["te_pa_gen_ver_firm", "te_pa_turn"])


class LawPickChanceTest(unittest.TestCase):
    """pa5: the chances the law asks weigh, one branch a law in the campaign's proven quoted form, ask 4's floor, and the
    fallback switch (private_actors_config.LAW_PICK_BY_CHANCE), under which every chance reads 1."""

    @classmethod
    def setUpClass(cls):
        cls.values = read(gen.VALUES_OUT)
        cls.plan = gen.build_plan(state())

    def test_one_branch_a_signed_law_through_the_owner(self):
        body = block(self.values, "te_pa_gen_try_chance")
        branches = re.findall(r"limit = \{ var:te_pa_g_law_try \?= (\d+) \} owner = \{ add = "
                              r"\"enactment_chance_for_law\(law_type:(law_\w+)\)\" \}", body)
        signed = {str(law.index): law.key for law in self.plan.laws if law.row.terms}
        self.assertEqual(dict(branches), signed)
        self.assertEqual(len(branches), len(signed))
        self.assertIn("\tvalue = 0\n", body)
        # the same laws, numbers and form as the campaign's own reading
        camp = re.findall(r"var:te_pa_camp_law \?= (\d+) \} owner = \{ add = \"enactment_chance_for_law\(law_type:(law_\w+)\)",
                          block(self.values, "te_pa_gen_camp_chance"))
        self.assertEqual(dict(camp), signed)

    def test_ask_four_reads_its_law_last_against_the_floor(self):
        anti = block(self.values, "te_pa_gen_antitrust_chance")
        self.assertIn('add = "enactment_chance_for_law(law_type:law_trust_busting)"', anti)
        ask = block(read(Path("common/scripted_triggers/te_pa_politics_triggers.txt")), "te_pa_pt_ask_antitrust")
        lines = [line.strip() for line in ask.strip().splitlines()]
        self.assertEqual(lines[-2], "te_pa_gen_antitrust_chance > te_pa_law_pick_floor")
        self.assertLess(ask.index("any_in_list"), ask.index("te_pa_gen_antitrust_chance"))

    def test_the_switch_off_reads_every_chance_as_one(self):
        self.assertTrue(cfg.LAW_PICK_BY_CHANCE)
        self.assertRegex(self.values, r"(?m)^te_pa_gen_law_pick_by_chance = 1$")
        try:
            cfg.LAW_PICK_BY_CHANCE = False
            off = gen.render_pick_chance_values(self.plan)
        finally:
            cfg.LAW_PICK_BY_CHANCE = True
        self.assertEqual(block(off, "te_pa_gen_try_chance").strip().splitlines()[-1].strip(), "value = 1")
        self.assertNotIn("enactment_chance_for_law", block(off, "te_pa_gen_try_chance"))
        self.assertEqual(block(off, "te_pa_gen_antitrust_chance").strip(), "value = 1")
        self.assertRegex(off, r"(?m)^te_pa_gen_law_pick_by_chance = 0$")

    def test_the_switch_off_leaves_the_draw_out_and_picks_by_side_alone(self):
        """With LAW_PICK_BY_CHANCE off the pick is by side alone, the pick before pa5 and the fallback for the chance
        reading; pa5's draw among close laws stays out of it: te_pa_law_pick_factor reads 1 while the switch's
        generated constant is 0 (sides come mostly in half steps, which the factor would never reorder, so it would
        only break exact ties, which the reservoir already draws). The walk then names the highest side, equal sides
        drawn evenly, exactly as #2214's model with every chance 1."""
        import random
        camp = read(Path("common/script_values/te_pa_campaign_values.txt"))
        factor = block(camp, "te_pa_law_pick_factor")
        gate = factor[factor.index("limit = {"):factor.index("fixed_range")]
        self.assertIn("te_pa_gen_law_pick_by_chance > 0", gate)
        self.assertIn("te_pa_law_pick_spread > 0", gate)
        self.assertNotIn("fixed_range", factor[:factor.index("if = {")])
        # the model: every chance 1 (the switch's te_pa_gen_try_chance) and every factor 1 (the gate)
        rng = random.Random(23)
        laws = [(3, 1, 1), (20, 1.5, 1), (54, 1.5, 1), (16, 0.5, 1)]
        named = collections.Counter(LawDrawTest.walk(laws, rng, factors={n: 1 for n, _, _ in laws})[1]
                                    for _ in range(4000))
        self.assertEqual(set(named), {20, 54})
        self.assertAlmostEqual(named[20] / 4000, 0.5, delta=0.04)
        cases = random.Random(29)
        for i, (laws, keep) in enumerate(LawDrawTest.cases(cases, 1000)):
            ones = [(n, side, 1) for n, side, _ in laws]
            self.assertEqual(LawDrawTest.walk(ones, random.Random(i), keep, {n: 1 for n, _, _ in ones}),
                             LawDrawTest.walk_2214(ones, random.Random(i), keep))


SYNTHETIC = {
    "common/company_types/zz_te_pa_test.txt": """
company_te_pa_test = {
	icon = "gfx/interface/icons/company_icons/company_basic_textiles.dds"
	background = "gfx/interface/icons/company_icons/company_backgrounds/comp_illu_textile.dds"
	flavored_company = yes
	building_types = { building_te_pa_test_mill building_te_pa_test_farm }
	extension_building_types = { building_coal_mine }
	possible = { always = yes }
}
""",
    "common/buildings/zz_te_pa_test.txt": """
building_te_pa_test_mill = {
	building_group = bg_light_industry
	production_method_groups = { pmg_te_pa_test_mill pmg_te_pa_test_staff }
}
building_te_pa_test_farm = {
	building_group = bg_staple_crops
	production_method_groups = { pmg_te_pa_test_farm }
}
""",
    "common/production_method_groups/zz_te_pa_test.txt": """
pmg_te_pa_test_mill = { production_methods = { pm_te_pa_test_mill_base pm_te_pa_test_mill_robots } }
pmg_te_pa_test_staff = { production_methods = { pm_te_pa_test_staff_a pm_te_pa_test_staff_b } }
pmg_te_pa_test_farm = { production_methods = { pm_te_pa_test_farm_base } }
""",
    "common/production_methods/zz_te_pa_test.txt": """
pm_te_pa_test_mill_base = {
	building_modifiers = {
		workforce_scaled = {
			goods_input_grain_add = 50
			goods_input_dye_add = 10
			goods_input_fabric_add = 10
			goods_input_tools_add = 1
			goods_input_electricity_add = 100
			goods_output_clothes_add = 30
		}
		level_scaled = {
			building_employment_laborers_add = 4000
			building_employment_machinists_add = 1000
			goods_input_construction_add = 1
		}
	}
}
pm_te_pa_test_mill_robots = {
	unlocking_technologies = { mechanical_tools }
	building_modifiers = {
		workforce_scaled = { goods_input_fabric_add = 10 goods_output_clothes_add = 60 }
		level_scaled = { building_employment_laborers_add = 1000 }
		unscaled = { building_robotic_or_ai_managed_bool = yes }
	}
}
pm_te_pa_test_staff_a = {
	building_modifiers = { level_scaled = { building_employment_clerks_add = 9000 } }
}
pm_te_pa_test_staff_b = {
	is_default = yes
	building_modifiers = { level_scaled = { building_employment_clerks_add = 500 } }
}
pm_te_pa_test_farm_base = {
	building_modifiers = {
		workforce_scaled = { goods_output_grain_add = 20 }
		level_scaled = { building_employment_farmers_add = 2000 }
	}
}
""",
}


MOD_MOVEMENTS = "common/political_movements/new_ideological_movements.txt"
# Slice E: the pan-religious type, the National organization's Faith flavor, in a file of its own
MOD_PAN_RELIGIOUS = "common/political_movements/te_pan_religious_movement.txt"
MOD_MOVEMENT_MODIFIERS = "common/modifier_type_definitions/movement_modifier_types.txt"


class SyntheticTypeTest(unittest.TestCase):
    """A company type of two building types in a temp tree, regenerated end to end."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        (root / "vanilla_parsed").symlink_to(ROOT / "vanilla_parsed", target_is_directory=True)
        for rel, text in SYNTHETIC.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        # Task 7: the research and theft amounts are shares of each era's technology cost
        (root / gen.ERAS_FILE).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / gen.ERAS_FILE, root / gen.ERAS_FILE)
        # Organizations slice D: ORG_BUILT names the mod's own movement types (the Reform league's environmental, civil
        # rights, anti-war, transhumanist and technocratic types), so the tree holds their definitions, and the attraction
        # modifiers their locals raise (LC_ARCHETYPES holds the league: the generator refuses an unregistered one); slice
        # E: and the pan-religious type
        for rel in (MOD_MOVEMENTS, MOD_PAN_RELIGIOUS, MOD_MOVEMENT_MODIFIERS):
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, root / rel)
        # and their short names, which the league's name parts splice ($movement_<type>_short$, § 21.13)
        loc = gen.entity_loc(ROOT)
        mod_types = [m for rel in (MOD_MOVEMENTS, MOD_PAN_RELIGIOUS)
                     for m in re.findall(r"(?m)^\ufeff?(movement_\w+) = \{", (ROOT / rel).read_text(encoding="utf-8"))]
        shorts = "".join(f' {m}_short:0 "{loc(f"{m}_short")}"\n' for m in mod_types if loc(f"{m}_short"))
        (root / "localization/english").mkdir(parents=True, exist_ok=True)
        (root / "localization/english/te_synthetic_l_english.yml").write_text(
            "\ufeffl_english:\n" + shorts, encoding="utf-8")
        cls.result = gen.regenerate(root=root)
        cls.effects = (root / gen.EFFECTS_OUT).read_text(encoding="utf-8-sig")
        cls.triggers = (root / gen.TRIGGERS_OUT).read_text(encoding="utf-8-sig")
        cls.plan = gen.build_plan(gen.load_state(root))
        cls.sector = next(s for s in cls.plan.sectors if s.company == "company_te_pa_test")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_writes_every_output(self):
        self.assertEqual(sorted(self.result["changed_files"]), sorted(str(p) for p in OUTPUTS))

    def test_inputs_ranked_by_value(self):
        # Issue #2490: the inputs are the main type's (the mill's): grain 50 x 20 = 1,000, then dye 10 x 40 = 400,
        # beat fabric 10 x 20 = 200 and tools 1 x 40. Grain counts though the farm makes it, since the mill does not;
        # electricity is local and construction is the upkeep (INPUTS_LEFT_OUT), so neither counts.
        self.assertEqual(self.sector.inputs, ("grain", "dye"))
        self.assertEqual(self.sector.output, "clothes")  # 1.0 of the mill and 1.0 of the farm: clothes' 900 beats 400
        self.assertEqual(self.sector.main, "building_te_pa_test_mill")
        self.assertEqual(self.sector.candidates, ("building_te_pa_test_mill", "building_te_pa_test_farm"))
        self.assertEqual(self.plan.mains["building_te_pa_test_farm"].good, "grain")
        self.assertEqual(self.plan.mains["building_te_pa_test_farm"].inputs, ())

    def test_jobs_take_the_default_method_and_average(self):
        # mill: 4,000 + 1,000 by its base method and 500 by the default (not the first) staff method; farm 2,000
        self.assertEqual(self.sector.jobs, round((5500 + 2000) / 2))

    def test_features(self):
        self.assertEqual(set(self.sector.features),
                         {"automatable", "manufacturing", "agriculture", "consumer_good", "collectivizable"})

    def test_extension_types_are_left_out(self):
        self.assertNotIn("building_coal_mine", self.sector.buildings)
        self.assertNotIn("fossil", self.sector.features)

    def test_branch(self):
        text = branch(self.effects, "company_te_pa_test")
        self.assertIn('add = "country_has_building_type_levels(bt:building_te_pa_test_mill)"', text)
        self.assertIn('add = "country_has_building_type_levels(bt:building_te_pa_test_farm)"', text)
        self.assertIn("set_variable = { name = te_pa_g_jobs value = 3750 }", text)
        grain, dye, clothes = (self.plan.good_index(g) for g in ("grain", "dye", "clothes"))
        mill, farm = (self.plan.building_index(b) for b in ("building_te_pa_test_mill", "building_te_pa_test_farm"))
        # Issue #2490: each slot is read by a ladder on the main type, the static one (the mill) its else
        main = text[text.index(f"limit = {{ var:te_pa_main ?= {farm} }}"):text.index("te_pa_gen_main_slots = yes")]
        self.assertIn(f"set_variable = {{ name = te_pa_g_main value = {farm} }}", main)
        self.assertIn(f"te_pa_gen_read_good = {{ SLOT = main GOOD = grain IDX = {grain} }}", main)
        mill_main = main[main.index("else = {"):]
        self.assertIn(f"set_variable = {{ name = te_pa_g_main value = {mill} }}", mill_main)
        self.assertIn(f"te_pa_gen_read_good = {{ SLOT = main GOOD = clothes IDX = {clothes} }}", mill_main)
        inputs = text[text.index(f"limit = {{ var:te_pa_g_in_main ?= {farm} }}"):]
        inputs = inputs[:inputs.index("limit = { var:te_pa_g_out_main")]
        self.assertIn("building_te_pa_test_farm: no inputs read", inputs)
        self.assertIn(f"te_pa_gen_read_good = {{ SLOT = in1 GOOD = grain IDX = {grain} }}", inputs)
        self.assertIn(f"te_pa_gen_read_good = {{ SLOT = in2 GOOD = dye IDX = {dye} }}", inputs)
        out = text[text.index(f"limit = {{ var:te_pa_g_out_main ?= {farm} }}"):]
        self.assertIn(f"te_pa_gen_read_good = {{ SLOT = out GOOD = grain IDX = {grain} }}", out)
        self.assertIn(f"te_pa_gen_read_good = {{ SLOT = out GOOD = clothes IDX = {clothes} }}", out)
        for feature in self.sector.features:
            self.assertIn(f"set_variable = {{ name = te_pa_g_f_{feature} value = 1 }}", text)
        self.assertNotIn("te_pa_g_f_fossil value = 1", text)
        self.assertIn(f"te_pa_gen_tech_check = {{ TECH = mechanical_tools N = {self.plan.tech_index('mechanical_tools')}"
                      f" R = {self.plan.research_index('mechanical_tools')} }}", text)
        self.assertIn(f"set_variable = {{ name = te_pa_g_tech_count value = {len(self.sector.techs)} }}", text)

    def test_main_pick_counts_each_candidate(self):
        # Issue #2490: the headquarters' levels of each candidate, worldwide; the static main (the mill) is the one in
        # force while te_pa_main is unset
        pick = block(self.effects, "te_pa_gen_main_pick")
        pick = pick[pick.index("is_company_type = company_type:company_te_pa_test"):]
        mill, farm = (self.plan.building_index(b) for b in ("building_te_pa_test_mill", "building_te_pa_test_farm"))
        self.assertLess(pick.index('"num_building_assets_of_type(building_te_pa_test_mill)"'),
                        pick.index('"num_building_assets_of_type(building_te_pa_test_farm)"'))
        self.assertIn(f"set_variable = {{ name = te_pa_mp_pick value = {mill} }}", pick)
        self.assertIn(f"set_variable = {{ name = te_pa_mp_pick value = {farm} }}", pick)
        self.assertIn(f"OR = {{ var:te_pa_main ?= {mill} NOT = {{ has_variable = te_pa_main }} }}", pick)
        self.assertIn(f"limit = {{ var:te_pa_main ?= {farm} }} set_variable = {{ name = te_pa_mp_cur", pick)

    def test_the_charter_keeps_the_type_it_was_granted_on(self):
        # Issue #2490: the grant, the test and the removal read te_pa_ch_bt, the main type the charter was granted on
        mill, farm = (self.plan.building_index(b) for b in ("building_te_pa_test_mill", "building_te_pa_test_farm"))
        for name in ("te_pa_gen_charter_grant", "te_pa_gen_charter_remove"):
            with self.subTest(block=name):
                text = block(self.effects, name)
                text = text[text.index("is_company_type = company_type:company_te_pa_test"):]
                text = text[:text.index("else_if") if "else_if" in text else len(text)]
                farm_at = text.index(f"limit = {{ var:te_pa_ch_bt ?= {farm} }}")
                self.assertLess(farm_at, text.index("bt:building_te_pa_test_farm"))
                self.assertLess(text.index("else = {"), text.index("bt:building_te_pa_test_mill"))
        held = block(self.triggers, "te_pa_gen_charter_held")
        self.assertIn(f"is_company_type = company_type:company_te_pa_test NOT = {{ var:te_pa_ch_bt ?= {farm} }}\n"
                      "\t\t\tcompany_has_building_type_monopoly = bt:building_te_pa_test_mill", held)
        self.assertIn(f"is_company_type = company_type:company_te_pa_test var:te_pa_ch_bt ?= {farm}\n"
                      "\t\t\tcompany_has_building_type_monopoly = bt:building_te_pa_test_farm", held)
        find = block(self.effects, "te_pa_gen_charter_find")
        self.assertIn("limit = { company_has_building_type_monopoly = bt:building_te_pa_test_farm }"
                      f" set_variable = {{ name = te_pa_ch_bt value = {farm} }}", find)
        self.assertIn("limit = { company_has_building_type_monopoly = bt:building_te_pa_test_mill }"
                      f" set_variable = {{ name = te_pa_ch_bt value = {mill} }}", find)

    def test_the_cache_names_its_technologies(self):
        cache = block(self.effects, "te_pa_gen_tech_cache")
        self.assertIn(f"TECH = mechanical_tools N = {self.plan.tech_index('mechanical_tools')} }}", cache)


class AuditsTest(unittest.TestCase):
    """The script audits that apply, over a tree holding the generated files and the hand-written files they call:
    three trigger files, Task 5a's politics effects, whose per-interest-group helpers (te_pa_<x>_one) the
    generated dispatch calls, and Task 7's technology and self-check effects, which the research ladders and the
    theft's lookup call (the audits' catalogs and vanilla's names come from the repo's docs/ and
    vanilla_parsed/)."""

    CALLED = ("common/scripted_triggers/te_creditors_consortium_triggers.txt",
              # Not Now and No (2026-12-17): the law pieces the generated dispatches call (te_pa_gen_law_n_no and the
              # rest) and the triggers they read
              "common/scripted_effects/te_pa_moves_effects.txt",
              "common/scripted_triggers/te_pa_moves_triggers.txt",
              "common/scripted_triggers/resource_transition_triggers.txt",
              "common/scripted_effects/te_pa_politics_effects.txt",
              # Task 5b: the treaty test the tariff petition's generated trigger calls
              "common/scripted_triggers/te_bulk_tariff_triggers.txt",
              # Task 7: the theft's search and the firm_research self-check the generated ladders call
              "common/scripted_effects/te_pa_tech_effects.txt",
              "common/scripted_effects/te_pa_debug_effects.txt",
              # Task 9: the concession's site search the generated per-type search calls
              "common/scripted_effects/te_pa_abroad_effects.txt",
              # and the site's test the generated per-type te_pa_gen_cn_site_has calls (a kept pledge's opening)
              "common/scripted_triggers/te_pa_abroad_triggers.txt",
              # Standing's wage term (2026-11-29): the building step the generated wage walk calls
              "common/scripted_effects/te_pa_core_effects.txt",
              # The trade policies' stance (2026-11-29): the firm's protection stance the generated stances read
              "common/script_values/te_pa_goals_values.txt",
              # The third pass's Favor: the law groups' spans the generated te_pa_gen_fv_lg_* stamp, read and drop
              "common/script_values/te_pa_favor_values.txt", "common/script_values/te_history_values.txt",
              # The third pass's laws track: the drop helper the law picks call (and Favor's spans), and the movement
              # test the labor pick reads (te_pa_mv_lp_blocks)
              "common/scripted_effects/te_pa_trust_effects.txt",
              "common/scripted_triggers/te_pa_campaign_triggers.txt",
              # and the movement money's per-type helpers the generated dispatch calls (te_pa_<x>_one = { MV })
              "common/scripted_effects/te_pa_campaign_effects.txt",
              # Issue #2188: the cartel's lawful and utility tests the generated te_pa_gen_outlaws_cartel_<law> read
              "common/scripted_triggers/te_pa_trust_triggers.txt",
              # pa5: the law picks' floor, keep rule and kept law (te_pa_law_pick_floor, te_pa_law_keep_value)
              "common/script_values/te_pa_campaign_values.txt",
              # The actor chassis S4: the kind test and the suspend a revolution's restore calls (te_pa_gen_ma_cw_restore)
              "common/scripted_triggers/te_pa_core_triggers.txt",
              "common/scripted_effects/te_pa_ma_effects.txt",
              # Step 3 of the holding requests: the next town's or laboratory's state test (te_pa_gen_next_pick)
              "common/scripted_triggers/te_pa_rec_triggers.txt",
              # Step 4: a local's test the generated refresh reads (te_pa_gen_lc_refresh's te_pa_lc_on)
              "common/scripted_triggers/te_pa_lc_triggers.txt",
              # The privileges frame: the resentment ladder the generated refresh calls, and the tenure and law-price
              # values the generated te_pa_gen_pv_* read
              "common/scripted_effects/te_pa_pv_effects.txt",
              "common/scripted_triggers/te_pa_pv_triggers.txt",
              "common/script_values/te_pa_pv_values.txt",
              # The grant picker: the curves' ends its "with it" copies read (te_pa_ml_burden_most) and Recognize's
              # Favor rule (te_pa_osa_recog_fv, te_pa_osa_v_recog_fv)
              "common/script_values/te_pa_org_values.txt",
              "common/script_values/te_pa_osa_values.txt",
              # and the approval an imposition costs, in whole points (te_pa_sa_backers_pts, 2026-12-08)
              "common/script_values/te_pa_actions_values.txt",
              # Phase 2's Regional Blocs (slice c2): where a bloc's own month stamps are set, which the generated
              # te_pa_gen_ca_stamps_shift moves (private_actors_config.CA_MONTH_STAMPS)
              "common/scripted_effects/te_rb_effects.txt",
              # (slice c3a) a bloc's grant kind's gate (te_rb_is_bloc) and the buttons that set its grants' months
              "common/scripted_triggers/te_rb_triggers.txt",
              "common/scripted_guis/te_rb_sguis.txt",
              # Phase 3's Criminal Network (step 4a): its grant kind's gate (te_crim_is_net) and the buttons and effects
              # that set its grants' months
              "common/scripted_triggers/te_crim_triggers.txt",
              "common/scripted_guis/te_crim_sguis.txt",
              "common/scripted_effects/te_crim_effects.txt",
              # The policy-stance table: each POLICY_STANCES row's in-force trigger (te_pa_gen_ps_on_<id>), the climate
              # policies' first, and the Favor values its yearly step reads beside (te_pa_favor_values.txt)
              "common/scripted_triggers/global_warming_triggers.txt",
              "common/script_values/te_pa_favor_values.txt",
              # and the colonial programmes' rows (colonial step 2): their in-force triggers and the level scale
              "common/scripted_triggers/te_pa_ce_triggers.txt",
              "common/script_values/colonial_empire_values.txt",
              # and the nuclear rows (the nukes step): their in-force triggers and the nuclear tests they read
              "common/scripted_triggers/te_pa_nk_triggers.txt",
              "common/scripted_triggers/nuclear_deterrence_triggers.txt",
              "common/scripted_triggers/nuclear_taboo_triggers.txt",
              # and what the generated files compare: the mergers' debug switch, and an organization's power
              "common/script_values/te_pa_ma_values.txt",
              "common/script_values/te_pa_core_values.txt",
              # and the months a pledge's due line compares (te_pa_pje_due_line_<N>)
              "common/script_values/te_pa_pledge_due_values.txt")

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        for name in ("docs", "vanilla_parsed"):
            (cls.root / name).symlink_to(ROOT / name, target_is_directory=True)
        for rel in (*map(str, OUTPUTS), *cls.CALLED):
            (cls.root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, cls.root / rel)
        (cls.root / "events").mkdir()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def ours(self, flags):
        return [f for f in flags if "te_pa_gen" in str(getattr(f, "file", "")) and not getattr(f, "exemption", None)]

    def test_effect_trigger_validity(self):
        import effect_trigger_validity_audit as audit
        result = audit.audit(str(self.root))
        self.assertEqual(self.ours(result.flags), [])

    def test_script_value_references(self):
        import script_value_reference_audit as audit
        result = audit.audit(self.root)
        self.assertGreaterEqual(result.files_scanned, 4)
        self.assertEqual(self.ours(result.flags), [])

    def test_script_arguments(self):
        import script_argument_audit as audit
        result = audit.audit(mod_path=str(self.root), vanilla_game=None)
        for helper in ("te_pa_gen_read_good", "te_pa_gen_tech_check", "te_pa_gen_law_pick_open"):
            self.assertIn(helper, result.call_sites)
        self.assertEqual(self.ours(result.flags), [])

    def test_variable_guards(self):
        import variable_guard_audit as audit
        self.assertEqual(self.ours(audit.audit(mod_path=str(self.root)).flags), [])

    def test_change_variable_init(self):
        import change_variable_init_audit as audit
        self.assertEqual(self.ours(audit.audit(mod_path=str(self.root)).flags), [])


if __name__ == "__main__":
    unittest.main()
