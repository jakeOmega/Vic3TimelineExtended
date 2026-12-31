"""Private Actors organizations, slice A1a (docs/superpowers/specs/2026-12-01-pa-organizations-design.md).

Pinned:

- the mapping (§ 7): every movement type the generator knows has a row in ORG_ARCHETYPE and no row names a type that
  is not; every exception differs from the rule and carries its reason, no other row does; the noted rows keep the
  rule; the state church has no organization and is never hosted; the pan-religious type (slice E) is not listed;
  the base by type is § 8.1's table, each within 10 of its flavor's one figure; the lines are § 8.3's; the voice's
  ideologies exist;
- the organization gate (§ 21.3): ORG_BUILT is the labor movement, the generated gate names it alone, and every call
  into the organizations' effects from the chassis sits behind the gate, so a hosted type outside it gets no
  organization's field;
- militancy (§ 8.1): the script's terms, evaluated from te_pa_org_values.txt, equal a Python model of the design's
  formula and § 8.1's worked readings (the Union 55.6 and 0, the anarchist 95.1, the socialist 26.9 and banned 54.9 (46.9 before the privileges spec's Burden),
  the communist 42.9, the fascist 49.4 or 54.4 with a fascist voice, the reactionary 39.4);
- the stages (§ 8.3, § 8.4): a model of the hysteresis over sequences (56, 54, 56 stays; a fall waits a year; a ban
  floors at Underground), on the constants the script reads, and the script's read in that shape;
- names (§ 12): the parts' list is append-only; the denylist rule catches its cases; every hosted type whose kind
  splices a short name has one.

Run: .venv/bin/python -m pytest test_pa_org.py -q
"""

import collections
import json
import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import gen_private_actors as gen  # noqa: E402
import private_actors_config as cfg  # noqa: E402

ORG_VALUES = "common/script_values/te_pa_org_values.txt"
ORG_EFFECTS = "common/scripted_effects/te_pa_org_effects.txt"
ORG_TRIGGERS = "common/scripted_triggers/te_pa_org_triggers.txt"
GEN_TRIGGERS = "common/scripted_triggers/te_pa_gen_triggers.txt"
DENYLIST = "scripts/generators/data/org_name_denylist.txt"
EFFECTS_OSA = "common/scripted_effects/te_pa_osa_effects.txt"
TRIGGERS_OSA = "common/scripted_triggers/te_pa_osa_triggers.txt"

_PLAN = None


def plan():
    global _PLAN
    if _PLAN is None:
        _PLAN = gen.build_plan(gen.load_state(ROOT))
    return _PLAN


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse(rel) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + text(rel) + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (op, value) in part.items():
                yield key, op, value


def block(rel: str, name: str) -> str:
    source = text(rel)
    m = re.search(rf"^{re.escape(name)} = \{{", source, re.M)
    assert m, f"no {name} in {rel}"
    depth, i = 0, m.end() - 1
    while True:
        depth += {"{": 1, "}": -1}.get(source[i], 0)
        if depth == 0:
            return "\n".join(line.split("#", 1)[0] for line in source[m.end():i].splitlines())
        i += 1


# ---------------------------------------------------------------------------
# The mapping (§ 7)
# ---------------------------------------------------------------------------

# § 8.1's base by type, archetype by archetype (the owner's change of 2026-12-01).
DESIGN_BASE = {
    "movement_labor": 10,
    "movement_nihilist": 34, "movement_anarchist": 32, "movement_communist": 30, "movement_socialist": 22,
    "movement_fascist": 30, "movement_cultural_majority": 27, "movement_pro_slavery": 25,
    "movement_reactionary": 20, "movement_anti_communist": 20,
    "movement_carlist": 25, "movement_meiji_restorationist": 23, "movement_tokugawa_loyalist": 23,
    "movement_miguelist": 22, "movement_bonapartist": 20, "movement_royalist_absolutist": 18,
    "movement_legitimist": 18, "movement_orleanist": 15,
    "movement_slave_revolt": 22, "movement_yugoslav_national": 17, "movement_cultural_minority": 15,
    "movement_dominican_national": 15, "movement_cossack": 15, "movement_hindu_nationalist": 15,
    "movement_muslim_nationalist": 15, "movement_italian_national": 14, "movement_india_pan_national": 12,
    "movement_german_national": 10, "movement_religious_minority": 10,
    "movement_land_reform": 9, "movement_anti_slavery": 8, "movement_radical": 8, "movement_corporatist": 7,
    "movement_feminist": 6, "movement_modernizer": 5, "movement_minority_rights": 5, "movement_civil_rights": 5,
    "movement_environmental": 5, "movement_liberal": 4, "movement_royalist_constitutional": 3,
    "movement_positivist": 3, "movement_transhumanist": 3, "movement_utilitarian": 3, "movement_anti_war": 0,
    "movement_technocratic": 3, "movement_corpocratic": 3,
    "movement_pan_religious": 17,
}
DESIGN_LINES = {("union", None): (30, 55, 80), ("vanguard", "vanguard"): (25, 45, 70),
                ("vanguard", "paramilitary"): (25, 50, 70), ("vanguard", "legitimist"): (30, 50, 75),
                ("national", None): (30, 55, 75), ("national", "faith"): (30, 55, 75), ("reform", None): (35, 60, 85)}


class MappingTest(unittest.TestCase):
    def test_every_type_is_mapped_both_ways(self):
        self.assertEqual(set(plan().movements), set(cfg.ORG_ARCHETYPE))
        self.assertEqual(len(cfg.ORG_ARCHETYPE), 48)

    def test_the_state_church_has_none_and_is_never_hosted(self):
        self.assertIsNone(cfg.ORG_ARCHETYPE["movement_religious_majority"])
        self.assertIn("movement_religious_majority", cfg.MA_NEVER_HOSTED)
        self.assertNotIn("movement_religious_majority", gen.ma_debug_hosted(plan()))

    def test_the_pan_religious_type_is_the_national_organizations_faith_flavor(self):
        # slice E (§ 7.5): the mod's own type, mapped by the rule through its ideology, not as an exception
        self.assertEqual(cfg.ORG_ARCHETYPE["movement_pan_religious"], ("national", "faith"))
        self.assertEqual(gen.org_archetype_by_rule(plan(), "movement_pan_religious"), ("national", "faith"))
        self.assertNotIn("movement_pan_religious", cfg.ORG_ARCHETYPE_EXCEPTIONS)
        self.assertEqual(cfg.ORG_FLAVOR_N["faith"], 4)
        # the National organization's columns: cells at Underground, an armed wing at Armed, secret
        faith = cfg.ORG_FLAVOR["faith"]
        self.assertEqual((faith.cell_from, faith.arm_from, faith.arm_open),
                         (cfg.ORG_FLAVOR_DEFAULT.cell_from, cfg.ORG_FLAVOR_DEFAULT.arm_from, False))
        # no violence against civilians (the owner, 2026-12-01: "at least for the first pass"); the rare regicide
        self.assertNotIn("movement_pan_religious", cfg.ORG_CIVILIAN_VIOLENCE)
        self.assertIn("movement_pan_religious", cfg.ORG_REGICIDE)
        # a slot type: it picks a religion for each movement, and its [Who] is the faith
        self.assertIn("movement_pan_religious", gen.ma_slot_types(plan()))
        self.assertEqual(gen.org_who_kind(plan(), "movement_pan_religious"), "religion")

    def test_the_unflavored_national_kind_leaves_the_faith_flavor_out(self):
        # the National organization's test comes before its Faith flavor's in every generated chain (ORG_BUILT's
        # order), so it must not take the Faith organization: it reads flavor 0
        self.assertEqual(gen._org_kind_test(("national", None)), "te_pa_gen_org_arch = 3 te_pa_gen_org_flavor = 0")
        self.assertEqual(gen._org_kind_test(("national", "faith")), "te_pa_gen_org_arch = 3 te_pa_gen_org_flavor = 4")
        self.assertEqual(gen._org_kind_test(("reform", None)), "te_pa_gen_org_arch = 4")
        kinds = gen.org_built_kinds()
        self.assertLess(kinds.index(("national", None)), kinds.index(("national", "faith")))

    def test_exceptions_differ_from_the_rule_and_say_why(self):
        for m, row in cfg.ORG_ARCHETYPE.items():
            with self.subTest(movement=m):
                by_rule = gen.org_archetype_by_rule(plan(), m)
                if m in cfg.ORG_ARCHETYPE_EXCEPTIONS:
                    self.assertNotEqual(row, by_rule)
                    self.assertGreater(len(cfg.ORG_ARCHETYPE_EXCEPTIONS[m]), 20, "an exception carries its reason")
                else:
                    self.assertEqual(row, by_rule, "only a listed exception may leave the rule")
        for m in cfg.ORG_ARCHETYPE_NOTED:
            self.assertEqual(cfg.ORG_ARCHETYPE[m], gen.org_archetype_by_rule(plan(), m))

    def test_the_base_is_the_designs_table_within_ten_of_its_flavor(self):
        self.assertEqual(dict(cfg.ORG_BASE), DESIGN_BASE)
        for m, base in cfg.ORG_BASE.items():
            with self.subTest(movement=m):
                self.assertLessEqual(abs(base - cfg.ORG_BASE_WAS[cfg.ORG_ARCHETYPE[m]]), 10)

    def test_the_lines_are_the_designs(self):
        self.assertEqual(dict(cfg.ORG_LINES), DESIGN_LINES)

    def test_the_voices_ideologies_exist(self):
        self.assertLessEqual(set(cfg.ORG_VOICE_IDEOLOGY), set(plan().ideologies))
        self.assertTrue(all(-5 <= v <= 5 for v in cfg.ORG_VOICE_IDEOLOGY.values()))

    def test_the_debug_host_holds_41(self):
        # slice C: the debug host's types keyed by type, and the five slot types, keyed by identity slot (§ 14); slice
        # B2: the cultural majority's joins the first, 38 to 39 (MA_HOST_WAITS empty); the Technocratic Movement,
        # 39 to 40 (2026-12-04); the Corpocratic Movement, 40 to 41 (2026-12-24); slice E: the pan-religious type, a
        # sixth slot type (it picks a religion for each movement)
        self.assertEqual(len(gen.ma_type_keys(plan())), 41)
        self.assertIn("movement_cultural_majority", gen.ma_type_keys(plan()))
        self.assertIn("movement_technocratic", gen.ma_type_keys(plan()))
        self.assertEqual(len(gen.ma_slot_types(plan())), 6)
        self.assertNotIn("movement_pan_religious", gen.ma_type_keys(plan()))
        self.assertEqual(len(gen.ma_debug_hosted(plan())), 47)


# The movement types' numbers on 2026-12-04, before MOVEMENT_NUMBER_ORDER (the types in key order). A saved ledger line
# names its movement by this number (te_pa_l_mvn), so none may move.
NUMBERED_2026_12_04 = (
    "movement_anarchist", "movement_anti_communist", "movement_anti_slavery", "movement_anti_war",
    "movement_bonapartist", "movement_carlist", "movement_civil_rights", "movement_communist", "movement_corporatist",
    "movement_cossack", "movement_cultural_majority", "movement_cultural_minority", "movement_dominican_national",
    "movement_environmental", "movement_fascist", "movement_feminist", "movement_german_national",
    "movement_hindu_nationalist", "movement_india_pan_national", "movement_italian_national", "movement_labor",
    "movement_land_reform", "movement_legitimist", "movement_liberal", "movement_meiji_restorationist",
    "movement_miguelist", "movement_minority_rights", "movement_modernizer", "movement_muslim_nationalist",
    "movement_nihilist", "movement_orleanist", "movement_positivist", "movement_pro_slavery", "movement_radical",
    "movement_reactionary", "movement_religious_majority", "movement_religious_minority",
    "movement_royalist_absolutist", "movement_royalist_constitutional", "movement_slave_revolt", "movement_socialist",
    "movement_tokugawa_loyalist", "movement_transhumanist", "movement_utilitarian", "movement_yugoslav_national",
)


class MovementNumberTest(unittest.TestCase):
    """te_pa_gen_mv_n is append-only: MOVEMENT_NUMBER_ORDER keeps the first 45 types at their numbers of 2026-12-04,
    a new type goes at its end, and no listed type is dropped."""

    def test_the_first_45_keep_their_numbers(self):
        self.assertEqual(len(NUMBERED_2026_12_04), 45)
        self.assertEqual(tuple(cfg.MOVEMENT_NUMBER_ORDER[:45]), NUMBERED_2026_12_04,
                         "a type moved or was removed: append a new type at the end instead")

    def test_append_only_and_complete(self):
        order = cfg.MOVEMENT_NUMBER_ORDER
        self.assertEqual(len(order), len(set(order)), "a type listed twice")
        self.assertEqual(order[45], "movement_technocratic")
        self.assertEqual(order[46], "movement_pan_religious")
        self.assertEqual(order[47], "movement_corpocratic")
        self.assertLessEqual(set(order), set(plan().movements),
                             "a listed type is gone from the data, which renumbers the types after it")
        self.assertEqual(plan().movements[:len(order)], tuple(order))
        self.assertEqual(set(plan().movements) - set(order), set(),
                         "a type the list lacks is numbered by key after the list: append it")

    def test_the_generated_numbers_follow_the_order(self):
        values = text("common/script_values/te_pa_gen_values.txt")
        block = values[values.index("te_pa_gen_mv_n = {"):]
        block = block[:block.index("\n}")]
        numbered = dict(re.findall(r"is_political_movement_type = (\w+) \} value = (\d+)", block))
        self.assertEqual({m: int(n) for m, n in numbered.items()},
                         {m: n for n, m in enumerate(cfg.MOVEMENT_NUMBER_ORDER, 1)})


# ---------------------------------------------------------------------------
# The organization gate (§ 21.3)
# ---------------------------------------------------------------------------

# The organizations' effects called from outside their own file, and why each writes nothing on a type outside
# ORG_BUILT: behind the gate at its call site, or guarded inside.
GATED_CALLS = {"te_pa_org_quarter", "te_pa_org_found", "te_pa_org_row_copy", "te_pa_org_ledger_fields",
               # A1b's, defined in te_pa_osa_effects.txt: the AI posture and the turn (te_pa_ma_turn), the suspend
               "te_pa_org_ai_posture", "te_pa_org_turn", "te_pa_org_suspend"}
SELF_GUARDED = {
    "te_pa_org_buy": "its body is behind te_pa_gen_org_built",
    "te_pa_org_monthly": "its walk's limit holds te_pa_gen_org_built",
    "te_pa_org_took_power_mark": "writes only a mirror that holds an organization's stage (te_pa_mam_stage_<type>)",
    "te_pa_org_took_power_read": "its record's writes are behind te_pa_gen_org_built",
    "te_pa_org_took_power_note": "writes no record field (a TE_ORG line)",
    "te_pa_org_cw_start_read": "writes no record field (a TE_ORG line and a self-check), behind te_pa_gen_ma_any_hosted",
    "te_pa_org_ai_quarter": "its gate's first condition is te_pa_gen_ma_any_hosted, and its walks' limits hold "
                            "te_pa_osa_is_org (te_pa_gen_org_built)",
    # A2a's hook into the firms' Workforce chain (te_pa_orgv_effects.txt)
    "te_pa_org_hit": "its gate's first condition is te_pa_gen_ma_any_hosted, and its walk's limit holds te_pa_orgv_union "
                     "(te_pa_osa_is_org: te_pa_gen_org_built)",
    # A2a's review: a law passed resets the lockout's stamp (on_law_activated, te_pa_on_actions.txt)
    "te_pa_org_law_passed": "its gate's first condition is te_pa_gen_ma_any_hosted, and its walk's limit holds "
                            "te_pa_osa_is_org (te_pa_gen_org_built)",
    # slice C's identity slots (te_pa_org_slot_effects.txt, § 14): every slot type is in ORG_BUILT
    "te_pa_org_slots_rank": "behind te_pa_gen_ma_any_slot_hosted at its call (te_pa_quarter); it takes and challenges "
                            "only for movements of a slot type (te_pa_org_slot_candidate: te_pa_gen_ma_slot_type), each "
                            "in ORG_BUILT (ORG_NATIONAL_C, ORG_FAITH_E), and its record's writes are "
                            "te_pa_ma_attach's",
    "te_pa_org_slots_month": "writes only the country's slot keys and their mirror (te_pa_org_slot_free)",
    "te_pa_org_slot_free": "writes only the country's slot keys and their mirror (a seceded country's, "
                           "te_pa_repair_after_civil_war)",
    "te_pa_org_slot_guard": "removes te_pa_org_slot alone, on a movement of a slot type (te_pa_ma_attach's "
                            "te_pa_gen_ma_slot_type branch)",
    "te_pa_org_slots_resume": "moves only a taken slot's month (te_pa_mai<n>_since, te_pa_month_shift's has_variable); "
                              "nothing where no slot is held",
    # the owner's answer of 2026-12-05: a local gone over to the cells at the fall (te_pa_lc_fall_one)
    # rifles left with guerrillas after a war (te_ins_leave_rifles, 2026-12-29)
    "te_pa_org_guerrilla_rifles": "its only call's walk is limited to te_pa_osa_is_org (te_pa_gen_org_built), behind te_pa_on",
    "te_pa_org_cell_take_local": "its body is behind te_pa_gen_org_built",
}
# The files that define the organizations' te_pa_org_ names: A1a's, and A1b's state actions (te_pa_osa_*), which define
# a few under the te_pa_org_ prefix (the review of #2255: they were outside the gate's reach).
ORG_DEFINING = (ORG_EFFECTS, ORG_TRIGGERS, ORG_VALUES, "common/scripted_effects/te_pa_osa_effects.txt",
                "common/scripted_triggers/te_pa_osa_triggers.txt", "common/script_values/te_pa_osa_values.txt",
                # A2a's turn, verbs and hooks
                "common/scripted_effects/te_pa_orgv_effects.txt", "common/scripted_triggers/te_pa_orgv_triggers.txt",
                "common/script_values/te_pa_orgv_values.txt",
                # C's identity slots
                "common/scripted_effects/te_pa_org_slot_effects.txt",
                "common/scripted_triggers/te_pa_org_slot_triggers.txt",
                "common/script_values/te_pa_org_slot_values.txt")
READS = {"te_pa_org_may_found", "te_pa_org_dues_halved", "te_pa_org_upk_sum",
         # C: whether a movement of a slot type holds a slot (te_pa_ma_attach's founding limit)
         "te_pa_org_slot_ok",
         # holding requests step 4: a local's ceiling, price, upkeep and unpaid loss are the open body's, read by
         # te_pa_lc_values.txt on the organization while a local is loaded (values: they write nothing)
         "te_pa_org_ceiling_bare", "te_pa_org_price_value", "te_pa_org_upkeep_value", "te_pa_org_unpaid_quarter",
         # and whether the open body is open, for a local's state modifier (te_pa_lc_mult_value), and the open body's
         # reach, against a local's where a verb lands (te_pa_lc_reach_value)
         "te_pa_org_h_open", "te_pa_org_reach_org",
         # and whether it is frozen in its movement's uprising, for Open a Local Here's test (te_pa_lc_rq_can)
         "te_pa_org_frozen",
         # the nuclear hooks' outrage cap, a constant (te_pa_nk_values.txt)
         "te_pa_org_outrage_max",
         # foreign backing PR 2: which holding an undermining abroad presses, read in the organization's quarter behind
         # te_pa_gen_org_built (te_pa_fb_quarter)
         "te_pa_org_floored_org", "te_pa_org_floored_cell",
         # the privileges spec (§ 6.2): a covert grant's yearly roll, from the organization's turn, at its exposure
         # chance (te_pa_pv_ovo_roll)
         "te_pa_org_expose_value",
         # Actionable Secrecy's follow-up: its open acts' spending, read by any movement actor's row copy (te_pa_row_sync;
         # a value: it writes nothing, and is 0 where none of the three tallies is held)
         "te_pa_org_out_acts_value"}


class GateTest(unittest.TestCase):
    def test_org_built_is_labor_and_the_vanguard_and_the_gate_names_them_alone(self):
        # slice B1: the Union and the Vanguard or paramilitary's sixteen types; slice B2: the seventeenth, the cultural
        # majority's; slice C: and the National organization's eleven; slice D: and the Reform league's seventeen, the
        # design's fifteen, the Technocratic Movement and the Corpocratic one (§ 7.1); slice E: the pan-religious type (§ 7.5)
        self.assertEqual(cfg.ORG_BUILT, ("movement_labor", *cfg.ORG_VANGUARD_B1, *cfg.ORG_VANGUARD_B2,
                                         *cfg.ORG_NATIONAL_C, *cfg.ORG_REFORM_D, *cfg.ORG_FAITH_E))
        self.assertEqual(cfg.ORG_FAITH_E, ("movement_pan_religious",))
        self.assertEqual(len(cfg.ORG_VANGUARD_B1), 16)
        self.assertEqual(cfg.ORG_VANGUARD_B2, ("movement_cultural_majority",))
        self.assertEqual(cfg.ORG_ARCHETYPE["movement_cultural_majority"], ("vanguard", "paramilitary"))
        self.assertEqual(len(cfg.ORG_NATIONAL_C), 11)
        self.assertTrue(all(cfg.ORG_ARCHETYPE[m][0] == "national" for m in cfg.ORG_NATIONAL_C))
        self.assertTrue(all(cfg.ORG_ARCHETYPE[m][0] == "vanguard" for m in cfg.ORG_VANGUARD_B1))
        self.assertEqual(len(cfg.ORG_REFORM_D), 17)
        self.assertTrue(all(cfg.ORG_ARCHETYPE[m][0] == "reform" for m in cfg.ORG_REFORM_D))
        # every type with an organization is built (the state church's has none, § 7.3)
        self.assertEqual(sorted(cfg.ORG_BUILT), sorted(m for m, row in cfg.ORG_ARCHETYPE.items() if row is not None))
        gate = re.sub(r"\s+", " ", block(GEN_TRIGGERS, "te_pa_gen_org_built")).strip()
        self.assertEqual(sorted(re.findall(r"is_political_movement_type = (\w+)", gate)), sorted(cfg.ORG_BUILT))

    def test_every_call_from_outside_is_gated_or_guarded(self):
        defined = set()
        for rel in ORG_DEFINING:
            defined |= set(re.findall(r"^(te_pa_org_\w+) = ", text(rel), re.M))
        found = {}
        for path in sorted((ROOT / "common").rglob("*.txt")) + sorted((ROOT / "events").rglob("*.txt")):
            # (organizations A1b's own files, te_pa_osa_*: the state's actions and the requests, reached only through
            # the organizations' quarter and month, the page's buttons on an organization's row and the stage events)
            if path.name.startswith(("te_pa_org_", "te_pa_osa_", "te_pa_orgv_")) or "customizable_localization" in path.parts:
                continue
            lines = path.read_text(encoding="utf-8-sig").splitlines()
            for n, line in enumerate(lines):
                code = line.split("#", 1)[0]
                for m in re.finditer(r"\b(te_pa_org_[a-z_]+)\b", code):
                    name = m.group(1)
                    if name not in defined:
                        continue
                    found.setdefault(name, []).append((path.name, n, "\n".join(lines[max(0, n - 8):n + 1])))
        self.assertLessEqual(set(found), GATED_CALLS | set(SELF_GUARDED) | READS, "a new entry point: gate it")
        for name in GATED_CALLS & set(found):
            for where, n, context in found[name]:
                with self.subTest(call=name, at=f"{where}:{n + 1}"):
                    self.assertRegex(context, r"te_pa_gen_org_built|has_variable = te_pa_org_name")

    def test_main_walks_no_movement_and_no_type_for_them(self):
        """Requirement 1 (nothing new runs on main): the monthly walk and the winner's type walk sit behind
        te_pa_gen_ma_any_hosted, a constant's compare that is false where nothing is hosted (the review of #2249)."""
        core = text("common/scripted_effects/te_pa_core_effects.txt")
        for call in ("te_pa_org_monthly = yes", "te_pa_gen_ma_each_type = { DO = te_pa_org_took_power_mark }"):
            with self.subTest(call=call):
                at = core.index(call)
                head = core[core.rindex("if = {", 0, core.rindex("limit = {", 0, at)):at]
                self.assertIn("te_pa_gen_ma_any_hosted = yes", head)
        # A1b's AI quarter, called from te_pa_quarter for every AI country (the review of #2255): its gate's first
        # condition, before te_pa_osa_any_org's walk of the movements
        quarter = re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_org_ai_quarter"))
        self.assertTrue(quarter.strip().startswith("if = { limit = { te_pa_gen_ma_any_hosted = yes is_ai = yes"))
        # A2a's hook (the brief: it does nothing where there is no Union): its first condition, before its walk
        hit = re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_orgv_effects.txt", "te_pa_org_hit"))
        self.assertTrue(hit.strip().startswith("if = { limit = { te_pa_gen_ma_any_hosted = yes } hidden_effect = {"))
        self.assertIn("random_political_movement = { limit = { te_pa_orgv_union = yes te_pa_org_frozen = no } "
                      "te_pa_org_hit_$WHAT$ = yes }", hit)

    def test_the_self_guarded_guard_inside(self):
        self.assertIn("te_pa_gen_org_built = yes", block(ORG_EFFECTS, "te_pa_org_buy"))
        self.assertRegex(block(ORG_EFFECTS, "te_pa_org_cell_take_local"),
                         r"^\s*if = \{\s*limit = \{ te_pa_gen_org_built = yes \}")
        monthly = block(ORG_EFFECTS, "te_pa_org_monthly")
        self.assertRegex(monthly, r"every_political_movement = \{\s*limit = \{[^}]*te_pa_gen_org_built = yes")
        self.assertIn("has_variable = te_pa_mam_stage_$MV$", block(ORG_EFFECTS, "te_pa_org_took_power_mark"))
        self.assertIn("te_pa_gen_org_built = yes", block(ORG_EFFECTS, "te_pa_org_took_power_read"))
        self.assertRegex(block(TRIGGERS_OSA, "te_pa_osa_is_org"), r"te_pa_gen_org_built = yes")
        # The old pairing's release (#2717) and the three steps walk live organizations only (the review of #2255: never one frozen in its
        # movement's uprising), and the live test holds the built gate through te_pa_osa_is_org.
        quarter = re.sub(r"\s+", " ", block(EFFECTS_OSA, "te_pa_org_ai_quarter"))
        self.assertEqual(quarter.count("limit = { te_pa_osa_live = yes"), 4)
        self.assertIn("every_political_movement = { limit = { te_pa_osa_live = yes }", quarter)
        self.assertNotIn("te_pa_osa_is_org = yes", quarter)
        self.assertIn("te_pa_osa_is_org = yes", block(TRIGGERS_OSA, "te_pa_osa_live"))

    def test_the_founding_floor_lets_any_other_type_attach(self):
        body = re.sub(r"\s+", " ", block(ORG_TRIGGERS, "te_pa_org_may_found"))
        self.assertIn("te_pa_gen_org_built = no", body)
        self.assertIn("te_pa_ma_support_value >= te_pa_org_found_support", body)
        self.assertEqual(parse(ORG_VALUES)["te_pa_org_found_support"], ("=", "0.03"))

    def test_no_org_field_is_written_outside_the_organizations_files(self):
        fields = re.compile(r"name = (te_pa_stage|te_pa_stage_[a-z_]+|te_pa_mil|te_pa_ml_[a-z_]+|te_pa_org|te_pa_cell|"
                            r"te_pa_arm|te_pa_org_[a-z_]+)\b")
        for path in sorted((ROOT / "common").rglob("*.txt")):
            # (organizations A1b's files, te_pa_osa_*, are the organizations' too: the state's actions write its marks)
            # (te_pa_pledge_je_effects.txt extends an organization's pledge in place, inlined from te_pa_org_pl_extend)
            if path.name.startswith(("te_pa_org_", "te_pa_gen_", "te_pa_osa_", "te_pa_orgv_")) or \
                    path.name == "te_pa_pledge_je_effects.txt":
                continue
            code = "\n".join(ln.split("#", 1)[0] for ln in path.read_text(encoding="utf-8-sig").splitlines())
            with self.subTest(file=path.name):
                self.assertEqual(fields.findall(code), [])


# ---------------------------------------------------------------------------
# Militancy (§ 8.1): the script's terms against a model of the design's formula
# ---------------------------------------------------------------------------

class Eval:
    """te_pa_org_values.txt's value forms, with readings from `env`: `var:x` (a number, absent when unset), a trigger
    or a reading by name (a bool or a number), `owner.<trigger>` for a trigger read in its country."""

    def __init__(self, values: dict, env: dict):
        self.values, self.env = values, env

    def num(self, word) -> float:
        if isinstance(word, (dict, list)):
            return self.block(word)
        if re.fullmatch(r"-?\d+(\.\d+)?", word):
            return float(word)
        if word in self.env:
            return float(self.env[word])
        if word.startswith("var:"):
            assert word in self.env, f"unset {word} read as a value"
        assert word in self.values, f"unmodeled reading {word}"
        _op, body = self.values[word]
        return self.num(body)

    def holds(self, limit) -> bool:
        for key, op, v in items(limit):
            if key == "NOT":
                ok = not self.holds(v)
            elif key == "OR":
                ok = any(self.holds({k: (o, x)}) for k, o, x in items(v))
            elif key == "AND":
                ok = self.holds(v)
            elif key == "has_variable":
                ok = f"var:{v}" in self.env
            elif key == "owner":
                ok = all(bool(self.env[f"owner.{k}" if x == "yes" else f"owner.{k}:{x}"]) for k, _o, x in items(v))
            elif key == "exists":
                ok = bool(self.env[f"exists:{v}"])
            elif key == "law_enactment_stance":
                ok = bool(self.env["law_enactment_stance"])
            elif op == "?=":
                ok = key in self.env and float(self.env[key]) == float(v)
            elif v in ("yes", "no"):
                ok = bool(self.env[key]) == (v == "yes")
            else:
                a, b = self.num(key), self.num(v)
                ok = {">": a > b, ">=": a >= b, "<": a < b, "<=": a <= b, "=": a == b}[op]
            if not ok:
                return False
        return True

    def block(self, body, out: float = 0.0) -> float:
        taken = False
        for key, _op, v in items(body):
            if key == "limit":
                continue
            if key == "value":
                out = self.num(v)
            elif key == "add":
                out += self.num(v)
            elif key == "subtract":
                out -= self.num(v)
            elif key == "multiply":
                out *= self.num(v)
            elif key == "divide":
                out /= self.num(v)
            elif key == "min":
                out = max(out, self.num(v))
            elif key == "max":
                out = min(out, self.num(v))
            elif key == "owner":
                # a value read in its country (te_pa_org_loyal_net_value): the env's owner.<name> readings
                owner = {k.removeprefix("owner."): x for k, x in self.env.items() if k.startswith("owner.")}
                out = Eval(self.values, owner).block(v, out)
            elif key == "if":
                taken = self.holds(next(x for k, _o, x in items(v) if k == "limit"))
                if taken:
                    out = self.block(v, out)
            elif key == "else_if":
                if not taken and self.holds(next(x for k, _o, x in items(v) if k == "limit")):
                    taken = True
                    out = self.block(v, out)
            elif key == "else":
                if not taken:
                    out = self.block(v, out)
            else:
                raise AssertionError(f"unmodeled key {key}")
        return out


def model(r: dict) -> float:
    """§ 8.1's formula, written from the design's table: the sum of the terms before the clamp."""
    out = r["base"] + r["bold"] * 10 + r["force"] * 15 + r["voice"] + 6 * r["griev"]
    if not r["gov"]:
        # the owner's addition (2026-12-02, slice A2a): the size discount fades with the years shut out, none of it for
        # ten years, then evenly to the whole of it at twenty-five
        fade = min(1.0, max(0.0, (r["shut_years"] - 10) / 15))
        lock = 25 * r["activism"] * max(0.0, 1 - r["support"] / 0.2 * (1 - fade)) + 5
        out += lock * (1.5 if r["marginal"] or not r["has_ig"] else 1)
    else:
        out -= 20
    out += max(0.0, 20 * (r["activism"] - 0.25))
    # F7.2 of the Byzantium play-test feedback (the owner, 2026-12-07): the country's loyalists hold it back and its
    # radicals drive it on
    out -= 35 * (r["loyal"] - r["radical"])
    # F7's package 3 (the owner, 2026-12-07): the country's cultural friction, felt as a mood, drives the two kinds that
    # speak against newcomers, 7 a point of it, at most 21
    if r["fric_kind"] and r["xe"] is not None:
        out += min(21.0, 7 * r["xe"])
    # the posture moves no militancy (the owner, 2026-12-19): repression is the acts, not the attitude
    out += min(35, (20 if r["banned"] else 0) + (8 if r["suppressed"] else 0))
    # hardship: its sources and A2a's easings (a firm's welfare or arbitration in the last year, Keep the Peace asked of
    # a firm, 2 each, the Union's alone) added first, the sum then held to 0 to 10 (A2a's review, the coordinator's
    # reading of the design: an easing takes 2 off what the sources give, not off a figure already held to 10)
    hardship = 0
    if r["arch"] == 1 or (r["arch"] == 2 and r["flavor"] == 1):
        hardship += 5 if r["slump"] else 0
        if r["arch"] == 1:
            hardship += 2 * r["towns"]
            hardship -= 2 if r["mild"] else 0
            hardship -= 2 if r["peace"] else 0
    out += max(0, min(10, hardship))
    out -= 15 if not r["demand"] else 0
    out -= 15 if r["recog"] else 0
    # the privileges spec (2026-12-07, § 5.3): Burden, the weights of its coerced liabilities (a ban weighs 2), on a
    # ladder of 3, 8, 18 and 30 at 1, 2, 3 and 4
    burden = 2 if r["banned"] else 0
    out += 30 if burden >= 4 else 18 if burden >= 3 else 8 if burden >= 2 else 3 if burden >= 1 else 0
    return out


def reading(**kw) -> dict:
    r = {"base": 10, "arch": 1, "flavor": 0, "bold": 0.0, "force": 0.0, "voice": 0, "griev": 0, "gov": False,
         "marginal": False, "has_ig": True, "activism": 0.0, "support": 0.0, "banned": False, "posture": 0,
         "suppressed": False, "slump": False, "towns": 0, "demand": True, "recog": False, "shut_years": None,
         "mild": False, "peace": False, "loyal": 0.0, "radical": 0.0, "fric_kind": False, "xe": None}
    r.update(kw)
    if r["shut_years"] is None:
        r["shut_years"] = 0.0
        r["_no_stamp"] = True
    return r


def env_of(r: dict) -> dict:
    env = {"te_pa_gen_org_base": r["base"], "te_pa_gen_org_arch": r["arch"], "te_pa_gen_org_flavor": r["flavor"],
           "te_pa_gen_org_voice_ideo": r["voice"], "te_pa_org_activism_value": r["activism"],
           "te_pa_ma_support_value": r["support"], "is_being_suppressed": r["suppressed"],
           "te_pa_org_harsh_towns": r["towns"], "exists:most_desired_law": r["demand"],
           # the follow-up of 2026-12-04: the demand term and the shut-out test read whether it asks for anything
           # (te_pa_org_content: no Demand after its turn, else no most desired law), the reading's "demand"
           "te_pa_org_content": not r["demand"],
           "owner.enacting_any_law": False, "law_enactment_stance": False,
           "owner.loyalist_fraction": r["loyal"], "owner.radical_fraction": r["radical"],
           # F7's package 3: a cultural majority or fascist movement's organization, and its country's felt friction
           "te_pa_org_friction_kind": r["fric_kind"], "owner.has_variable:te_fr_xe": r["xe"] is not None,
           # global warming hook 2: the Environmental organization, and the world's felt warming (none in the readings)
           "te_pa_org_warming_kind": r.get("warm_kind", False), "temperature_anomaly_display": r.get("temp", 0.0),
           # foreign backing: a current backer abroad and its operation's multiplier (none in the readings)
           "te_pa_fb_current": r.get("fb", False), "var:te_pa_fb_mult": r.get("fb_mult", 0.0),
           "var:te_pa_bold_t": r["bold"], "var:te_pa_force": r["force"], "var:te_pa_griev": r["griev"],
           "var:te_pa_ig_gov": 1 if r["gov"] else 0, "var:te_pa_ig_marginal": 1 if r["marginal"] else 0,
           # a share of power (te_pa_org_has_voice): its group governs, or it holds Guaranteed Representation (2026-12-09)
           "te_pa_org_has_voice": r["gov"] or r.get("rsv", False),
           "var:te_pa_posture": r["posture"], "var:te_pa_cycle": -1 if r["slump"] else 0,
           "te_history_month_index": 1000,
           # the privileges spec's Burden (te_pa_gen_values.txt): a ban is the organization's one liability, weight 2
           "te_pa_gen_pv_burden_value": 2 if r["banned"] else 0}
    # A2a's hardship easings (te_pa_orgv_values.txt), none running; the shut-out stamp where the reading has one (a
    # reading with none reads 0 years, as a record's before its first quarter writes it)
    env.update({"te_pa_orgv_v_mild": 1005 if r["mild"] else -1000, "te_pa_orgv_v_peace": 1005 if r["peace"] else -1000,
                "te_pa_ml_hardship_ease": 2})
    if not r.get("_no_stamp"):
        env["var:te_pa_org_shut_since"] = 1000 - r["shut_years"] * 12
    if r["xe"] is not None:
        env["owner.var:te_fr_xe"] = r["xe"]
    if r["has_ig"]:
        env["var:te_pa_ma_ig"] = 1
    if r["banned"]:
        env["var:te_pa_org_banned"] = 990
    if r["recog"]:
        env["var:te_pa_org_recog"] = 990
    return env


def script_sum(r: dict) -> tuple[float, float]:
    values = parse(ORG_VALUES)
    ev = Eval(values, env_of(r))
    terms = {t: ev.num(f"te_pa_ml_{t}_value") for t in cfg.ORG_MIL_TERMS}
    raw = sum(terms.values())
    return raw, max(0.0, min(100.0, raw))


# § 8.1's worked readings: (the reading, the raw sum the design gives).
WORKED = {
    "union_combination_acts": (reading(bold=0.5, griev=2, marginal=True, activism=0.5, support=0.05, towns=1), 55.6),
    "union_in_government": (reading(bold=0.5, griev=2, gov=True, recog=True, activism=0.5, support=0.05, towns=1), -1),
    "anarchist": (reading(base=32, arch=2, flavor=1, force=0.8, voice=5, griev=1, marginal=True, activism=0.7,
                          support=0.02), 95.1),
    "socialist": (reading(base=22, arch=2, flavor=1, voice=-3, activism=0.3, support=0.15), 26.9),
    "socialist_banned": (reading(base=22, arch=2, flavor=1, voice=-3, activism=0.3, support=0.15, banned=True), 54.9),
    "communist": (reading(base=30, arch=2, flavor=1, voice=5, activism=0.3, support=0.15), 42.9),
    "fascist": (reading(base=30, arch=2, flavor=2, activism=0.5, support=0.05), 49.4),
    "fascist_fascist_voice": (reading(base=30, arch=2, flavor=2, voice=5, activism=0.5, support=0.05), 54.4),
    "reactionary": (reading(base=20, arch=2, flavor=2, activism=0.5, support=0.05), 39.4),
}


class MilitancyTest(unittest.TestCase):
    def test_the_terms_are_the_configs_in_the_hovers_order(self):
        written = re.findall(r"name = te_pa_ml_(\w+) value = te_pa_ml_\1_value", block(ORG_EFFECTS, "te_pa_org_mil_write"))
        self.assertEqual(tuple(written), cfg.ORG_MIL_TERMS)
        raw = block(ORG_VALUES, "te_pa_org_mil_raw")
        self.assertEqual(tuple(re.findall(r"add = var:te_pa_ml_(\w+)", raw)), cfg.ORG_MIL_TERMS)

    def test_the_worked_readings(self):
        for name, (r, want) in WORKED.items():
            with self.subTest(reading=name):
                raw, mil = script_sum(r)
                self.assertAlmostEqual(raw, model(r), places=6, msg="the script's terms equal the model's")
                self.assertAlmostEqual(raw, want, delta=0.051)
                self.assertEqual(mil, max(0.0, min(100.0, raw)))
        self.assertEqual(script_sum(WORKED["union_in_government"][0])[1], 0)

    def test_the_model_and_script_agree_across_readings(self):
        import itertools
        for arch, flavor, gov, marginal, banned, posture, slump, demand in itertools.product(
                (1, 2), (0, 1, 2), (False, True), (False, True), (False, True), (-1, 0, 1), (False, True),
                (False, True)):
            r = reading(base=20, arch=arch, flavor=flavor, bold=0.3, force=-0.2, voice=2, griev=1, gov=gov,
                        marginal=marginal, activism=0.6, support=0.08, banned=banned, posture=posture,
                        suppressed=banned, slump=slump, towns=3, demand=demand, loyal=0.4, radical=0.1)
            with self.subTest(r=r):
                self.assertAlmostEqual(script_sum(r)[0], model(r), places=6)

    def test_warming_radicalizes_the_environmental_organization(self):
        """Global warming hook 2 (the systems integration, 2026-12-11): the Environmental Movement's organization takes 6
        a degree of felt warming from 0.5 C, at most 24; no other kind takes any, and none below 0.5 C."""
        cases = ((True, 0.0, 0), (True, 0.4, 0), (True, 0.5, 3), (True, 2.0, 12), (True, 4.0, 24), (True, 5.5, 24),
                 (False, 3.0, 0))
        values = parse(ORG_VALUES)
        for kind, temp, want in cases:
            r = reading()
            r["warm_kind"], r["temp"] = kind, temp
            with self.subTest(kind=kind, temp=temp):
                self.assertAlmostEqual(Eval(values, env_of(r)).num("te_pa_ml_warming_value"), want, places=6)
        kinds = re.sub(r"\s+", " ", block(ORG_TRIGGERS, "te_pa_org_warming_kind"))
        self.assertIn("is_political_movement_type = movement_environmental", kinds)

    def test_money_from_abroad_radicalizes_a_backed_organization(self):
        """Foreign backing (PR 1): 3 x the backing operation's effect multiplier while current, at most 12; none
        unbacked."""
        cases = ((True, 1.0, 3), (True, 1.65, 4.95), (True, 3.3, 9.9), (True, 4.0, 12), (False, 4.0, 0))
        values = parse(ORG_VALUES)
        for fb, mult, want in cases:
            r = reading()
            r["fb"], r["fb_mult"] = fb, mult
            with self.subTest(fb=fb, mult=mult):
                self.assertAlmostEqual(Eval(values, env_of(r)).num("te_pa_ml_foreign_value"), want, places=6)

    def test_hardship_adds_its_easings_before_it_is_held_to_ten(self):
        """A2a's review: the hardship term adds its sources and its easings, then is held to 0 to 10, so an easing on
        a Union whose sources give more than 10 takes its 2 off what they give (13 with one easing reads 10, not 8)."""
        cases = ((dict(slump=True, towns=4), 10), (dict(slump=True, towns=4, mild=True), 10),
                 (dict(slump=True, towns=4, mild=True, peace=True), 9), (dict(towns=1, mild=True), 0),
                 (dict(slump=True, mild=True, peace=True), 1), (dict(arch=2, flavor=1, slump=True, mild=True), 5))
        for kw, want in cases:
            r = reading(**kw)
            with self.subTest(**kw):
                values = parse(ORG_VALUES)
                self.assertEqual(Eval(values, env_of(r)).num("te_pa_ml_hardship_value"), want)
                self.assertAlmostEqual(script_sum(r)[0], model(r), places=6)

    def test_a_mass_union_shut_out_long_enough_reads_a_fringes_lockout(self):
        """The owner, 2026-12-02 (slice A2a): "large Unions that are excluded from government and fail to get laws
        passed they want for prolonged periods should probably also count as being shut out of power too, eventually."
        A mass Union (support 15%, activism 0.3) out of government: its lockout at 5, 10, 17.5 and 25 years shut out,
        the size discount fading from ten years to none at twenty-five, where it reads what a fringe of the same
        activism reads."""
        values = parse(ORG_VALUES)

        def lockout(**kw):
            return Eval(values, env_of(reading(**{"activism": 0.3, "support": 0.15, **kw}))).num(
                "te_pa_ml_lockout_value")

        # 25 x 0.3 x (1 - 0.75 x (1 - fade)) + 5: 6.875 with no fade, 9.6875 at half, 12.5 at the whole
        for years, want in ((0, 6.875), (5, 6.875), (10, 6.875), (17.5, 9.6875), (25, 12.5), (40, 12.5)):
            with self.subTest(years=years):
                got = lockout(shut_years=years)
                self.assertAlmostEqual(got, want, places=6)
                self.assertAlmostEqual(got, model(reading(activism=0.3, support=0.15, shut_years=years))
                                       - model(reading(activism=0.3, support=0.15, shut_years=years, gov=True))
                                       - 20, places=6)
        self.assertAlmostEqual(lockout(shut_years=25), lockout(support=0.0, shut_years=0), places=6)
        # no stamp reads as 0 years; the fade's bounds are the named first guesses
        self.assertAlmostEqual(lockout(), 6.875, places=6)
        self.assertEqual(values["te_pa_ml_lockout_fade_from"], ("=", "10"))
        self.assertEqual(values["te_pa_ml_lockout_fade_full"], ("=", "25"))

    def test_the_shut_out_stamp_is_reset_whenever_it_is_not_shut_out(self):
        """At each quarter, before militancy is written: set to the present while its group governs or its movement
        wants no law (its demand in force), and at once when a law it stands for passes; moved on by the quarter while
        frozen in an uprising; set at founding and on a record that has none. Lasting, a month stamp (moved at an attach
        and a resume: a movement that did not exist for decades comes back with the years it had, not those decades)."""
        quarter = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_quarter"))
        self.assertLess(quarter.index("te_pa_org_frozen = yes"), quarter.index("te_pa_org_mil_write = yes"))
        shut = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_quarter"))
        self.assertIn("limit = { te_pa_org_frozen = yes has_variable = te_pa_org_shut_since } change_variable = { "
                      "name = te_pa_org_shut_since add = te_pa_org_shut_quarter_months }", shut)
        self.assertIn("OR = { NOT = { has_variable = te_pa_org_shut_since } te_pa_org_not_shut = yes } } "
                      "set_variable = { name = te_pa_org_shut_since value = te_history_month_index }", shut)
        not_shut = re.sub(r"\s+", " ", block(ORG_TRIGGERS, "te_pa_org_not_shut"))
        for reads in ("te_pa_org_has_voice = yes", "te_pa_org_content = yes"):
            self.assertIn(reads, not_shut)
        # a share of power: its group governs, or Guaranteed Representation's seats (2026-12-09)
        voice = re.sub(r"\s+", " ", block(ORG_TRIGGERS, "te_pa_org_has_voice"))
        for reads in ("var:te_pa_ig_gov ?= 1", "has_variable = te_pa_pv_rsv"):
            self.assertIn(reads, voice)
        # The owner's "fail to get laws passed they want": a law in enactment, which may yet fail, resets nothing (the
        # review of A2a); a law its movement stands for resets the stamp when it passes (on_law_activated, ROOT the
        # law), behind the host's switch and the rule.
        self.assertNotIn("law_enactment_stance", not_shut)
        self.assertNotIn("enacting_any_law", not_shut)
        passed = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_law_passed"))
        self.assertTrue(passed.strip().startswith("if = { limit = { te_pa_gen_ma_any_hosted = yes te_pa_on = yes }"))
        self.assertIn("every_political_movement = { limit = { te_pa_osa_is_org = yes has_variable = te_pa_org_shut_since "
                      "law_stance = { law = root.type value > neutral } } set_variable = { name = te_pa_org_shut_since "
                      "value = te_history_month_index } }", passed)
        on_actions = re.sub(r"\s+", " ", text("common/on_actions/te_pa_on_actions.txt"))
        self.assertIn("on_law_activated = { on_actions = { te_pa_org_law_activated } }", on_actions)
        self.assertIn("te_pa_org_law_activated = { effect = { te_pa_org_law_passed = yes } }", on_actions)
        self.assertIn("name = te_pa_org_shut_since value = te_history_month_index", block(ORG_EFFECTS, "te_pa_org_found"))
        self.assertIn("te_pa_org_shut_since", cfg.MA_MIRROR_FIELDS)
        self.assertIn("te_pa_org_shut_since", cfg.MA_MONTH_STAMPS)
        # the hover names the years once the fade has begun, and only then
        self.assertIn("value = te_pa_org_shut_years", block(ORG_VALUES, "te_pa_org_shut_shown"))
        self.assertIn("te_pa_ml_lockout_fade > 0", block(ORG_VALUES, "te_pa_org_shut_shown"))

    def test_a_loyal_country_holds_an_organization_back(self):
        """F7.2 of the Byzantium play-test feedback (the owner, 2026-12-07): -35 x (loyalists - radicals) on every
        organization's militancy, the country's shares of its people standing in for its movement's supporters'. A
        country 95% loyal takes 33.25 off; one all radical adds 35."""
        values = parse(ORG_VALUES)

        def term(**kw):
            return Eval(values, env_of(reading(**kw))).num("te_pa_ml_loyalty_value")

        for (loyal, radical), want in (((0.0, 0.0), 0.0), ((0.95, 0.0), -33.25), ((0.2, 0.2), 0.0), ((1.0, 0.0), -35.0),
                                       ((0.0, 1.0), 35.0), ((0.3, 0.1), -7.0)):
            with self.subTest(loyal=loyal, radical=radical):
                self.assertAlmostEqual(term(loyal=loyal, radical=radical), want, places=6)
        self.assertEqual(values["te_pa_ml_loyalty_weight"], ("=", "35"))
        net = re.sub(r"\s+", " ", block(ORG_VALUES, "te_pa_org_loyal_net_value"))
        self.assertIn("owner = { add = loyalist_fraction subtract = radical_fraction }", net)
        # every kind of organization, whatever its archetype, flavor or stage: the term reads nothing else
        for kw in (dict(), dict(arch=2, flavor=1), dict(arch=2, flavor=2, banned=True), dict(gov=True)):
            with self.subTest(**kw):
                r, loyal = reading(**kw), reading(**kw, loyal=0.95)
                self.assertAlmostEqual(script_sum(loyal)[0] - script_sum(r)[0], -33.25, places=6)
                self.assertAlmostEqual(script_sum(loyal)[0], model(loyal), places=6)

    def test_cultural_friction_drives_the_two_kinds_that_speak_against_newcomers(self):
        """F7's package 3 (the spec's § 8, the owner's answers of 2026-12-07): 7 x the country's felt friction
        (te_fr_xe, 0 to 3) on a cultural majority or fascist movement's organization, at most 21, none on any other
        kind and none before the country's first reading. The term reads its country's stored figure alone, so the
        identity audit's bar holds: an organization learns of friction only through owner.var:te_fr_xe."""
        values = parse(ORG_VALUES)

        def term(**kw):
            return Eval(values, env_of(reading(**kw))).num("te_pa_ml_friction_value")

        for xe, want in ((None, 0.0), (0.0, 0.0), (0.5, 3.5), (1.0, 7.0), (2.0, 14.0), (3.0, 21.0), (3.5, 21.0)):
            with self.subTest(xe=xe):
                self.assertAlmostEqual(term(fric_kind=True, xe=xe), want, places=6)
                self.assertEqual(term(fric_kind=False, xe=xe), 0.0)
        self.assertEqual(values["te_pa_ml_friction_pts"], ("=", "7"))
        self.assertEqual(values["te_pa_ml_friction_max"], ("=", "21"))
        kinds = re.sub(r"\s+", " ", block(ORG_TRIGGERS, "te_pa_org_friction_kind"))
        self.assertEqual(set(re.findall(r"is_political_movement_type = (\w+)", kinds)),
                         {"movement_cultural_majority", "movement_fascist"})
        src = re.sub(r"\s+", " ", block(ORG_VALUES, "te_pa_ml_friction_value"))
        self.assertEqual(set(re.findall(r"te_fr_\w+", src)), {"te_fr_xe"})
        self.assertIn("value = owner.var:te_fr_xe", src)
        # the sum, every archetype: the term adds to the rest and nothing else moves
        for kw in (dict(), dict(arch=2, flavor=1), dict(arch=2, flavor=2, banned=True), dict(gov=True)):
            with self.subTest(**kw):
                r, felt = reading(**kw, fric_kind=True), reading(**kw, fric_kind=True, xe=1.5)
                self.assertAlmostEqual(script_sum(felt)[0] - script_sum(r)[0], 10.5, places=6)
                self.assertAlmostEqual(script_sum(felt)[0], model(felt), places=6)

    def test_the_page_names_the_two_terms_that_raise_it_most(self):
        """F7.2's explanation: the row copy, its terms copied, walks every term but its kind in ORG_MIL_TERMS' order
        and keeps the two largest above 0 by their places from 1 (te_pa_r_ml_top1, te_pa_r_ml_top2), a tie to the
        earlier; the generated te_pa_org_ml_top<N>_c names each place; the page's sentence reads them, from Militant
        up, "despite a loyal country" where the loyalty term is below -10."""
        walk = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_row_top_terms"))
        calls = re.findall(r"te_pa_org_row_top_one = \{ V = te_pa_r_ml_(\w+) CODE = (\d+) \}", walk)
        want = [(t, str(n)) for n, t in enumerate(cfg.ORG_MIL_TERMS, 1) if t != "base"]
        self.assertEqual(calls, want)
        for slot in (1, 2):
            self.assertIn(f"set_variable = {{ name = te_pa_r_ml_top{slot} value = 0 }}", walk)
            self.assertIn(f"set_variable = {{ name = te_pa_r_ml_top{slot}_v value = 0 }}", walk)
            self.assertTrue(walk.rstrip().endswith("remove_variable = te_pa_r_ml_top1_v remove_variable = "
                                                   "te_pa_r_ml_top2_v"))
        one = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_row_top_one")).strip()
        self.assertEqual(one, (
            "if = { limit = { var:$V$ > var:te_pa_r_ml_top1_v } "
            "set_variable = { name = te_pa_r_ml_top2 value = var:te_pa_r_ml_top1 } "
            "set_variable = { name = te_pa_r_ml_top2_v value = var:te_pa_r_ml_top1_v } "
            "set_variable = { name = te_pa_r_ml_top1 value = $CODE$ } "
            "set_variable = { name = te_pa_r_ml_top1_v value = var:$V$ } } "
            "else_if = { limit = { var:$V$ > var:te_pa_r_ml_top2_v } "
            "set_variable = { name = te_pa_r_ml_top2 value = $CODE$ } "
            "set_variable = { name = te_pa_r_ml_top2_v value = var:$V$ } }"))
        copy = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_row_copy"))
        last = max(copy.index(f"TO = te_pa_r_ml_{t} }}") for t in cfg.ORG_MIL_TERMS)
        self.assertGreater(copy.index("te_pa_org_row_top_terms = yes"), last)
        # the generated names, one a place, and each name's key
        custom = re.sub(r"\s+", " ", text("common/customizable_localization/te_pa_gen_custom_loc.txt"))
        loc = english_loc()
        for slot in (1, 2):
            m = re.search(rf"te_pa_org_ml_top{slot}_c = \{{ type = container random_valid = no (.*?) \}} \}}", custom)
            self.assertIsNotNone(m, slot)
            got = re.findall(rf"trigger = \{{ var:te_pa_r_ml_top{slot} \?= (\d+) \}} localization_key = "
                             r"te_pa_org_ml_name_(\w+)", m.group(1))
            self.assertEqual([(t, n) for n, t in got], want)
        for term in cfg.ORG_MIL_TERMS[1:]:
            with self.subTest(term=term):
                self.assertIn(f"te_pa_org_ml_name_{term}", loc)
        # the Byzantine organization of the feedback (its hover of 2026-12-07): its two largest past its kind are its
        # voice's temperament and repression, 15 each, the temperament first
        hover = {"temper": 15, "voice_ideo": 3, "griev": 10.8, "lockout": 11.6, "repress": 15, "convict": -12.5}
        top = sorted((t for t in cfg.ORG_MIL_TERMS[1:] if hover.get(t, 0) > 0),
                     key=lambda t: (-hover[t], cfg.ORG_MIL_TERMS.index(t)))[:2]
        self.assertEqual(top, ["temper", "repress"])
        why = loc["te_pa_org_page_why"]
        self.assertIn("LessThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_ml_loyalty'), "
                      "'(CFixedPoint)-10' ), 'te_pa_org_why_despite'", why)
        self.assertIn("GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_ml_top2'), "
                      "'(CFixedPoint)0' ), 'te_pa_org_why_two', 'te_pa_org_why_one'", why)
        gui = re.sub(r"\s+", " ", pa_gui(ROOT))
        self.assertIn("visible = \"[And( GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_stage'), "
                      "'(CFixedPoint)1' ), GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_ml_top1'), "
                      "'(CFixedPoint)0' ) )]\" tooltip = \"te_pa_org_mil_tt\" text = \"te_pa_org_page_why\"", gui)

    def test_the_later_slices_terms_read_their_fields_as_0_until_set(self):
        r = reading()
        values = parse(ORG_VALUES)
        ev = Eval(values, env_of(r))
        for term in ("outrage", "deal", "favor", "defeat", "convict", "recog"):
            with self.subTest(term=term):
                self.assertEqual(ev.num(f"te_pa_ml_{term}_value"), 0)
        src = text(ORG_VALUES)
        for field, slice_ in (("te_pa_org_outrage", "A2 and B"), ("te_pa_org_deal_until", "A1b"),
                              ("te_pa_org_convict_month", "A1b"), ("te_pa_org_repress_pts", "A1b"),
                              ("te_pa_org_recog", "A1b")):
            with self.subTest(field=field):
                self.assertIn(field, src)
        self.assertIn("Slices A2 and B write the harms", src)
        self.assertRegex(src, r"\(te_pa_org_recog: A1b's Recognize\)")


# ---------------------------------------------------------------------------
# The stages (§ 8.3, § 8.4)
# ---------------------------------------------------------------------------

def hysteresis(readings, lines, stage=1, held=0, banned=(), up_need=2, down_need=2, margin=10, hold=12):
    """§ 8.4 over quarterly readings: returns the stage after each. `banned` holds the quarters' indexes under a ban."""
    up_n = down_n = 0
    out = []
    for q, mil in enumerate(readings):
        held += 3
        if q in banned and stage < 3:
            stage, held, up_n, down_n = 3, 0, 0, 0
        else:
            up_line = lines[stage - 1] if stage < 4 else 1000
            own = lines[stage - 2] if stage > 1 else -1000
            up_n = up_n + 1 if stage < 4 and mil >= up_line else 0
            down_n = down_n + 1 if stage > 1 and mil < own - margin else 0
            if up_n >= up_need:
                stage, held, up_n, down_n = stage + 1, 0, 0, 0
            elif down_n >= down_need and held >= hold and not (q in banned and stage <= 3):
                stage, held, up_n, down_n = stage - 1, 0, 0, 0
        out.append(stage)
    return out


UNION = (30, 55, 80)


class HysteresisTest(unittest.TestCase):
    def test_the_constants_are_the_models(self):
        v = parse(ORG_VALUES)
        self.assertEqual(v["te_pa_org_up_readings"], ("=", "2"))
        self.assertEqual(v["te_pa_org_down_readings"], ("=", "2"))
        self.assertEqual(v["te_pa_org_down_margin"], ("=", "10"))
        self.assertEqual(v["te_pa_org_hold_months"], ("=", "12"))

    def test_a_wobble_at_the_line_stays(self):
        self.assertEqual(hysteresis([56, 54, 56], UNION, stage=2, held=24), [2, 2, 2])

    def test_two_readings_running_move_it_up_one_at_a_time(self):
        self.assertEqual(hysteresis([90, 90, 90, 90], UNION, stage=2, held=24), [2, 3, 3, 4])

    def test_a_fall_waits_a_year(self):
        # Underground from quarter 0; below 45 from the start: two readings at once, but the stage falls only when
        # held a year
        self.assertEqual(hysteresis([40, 40, 40, 40, 40], UNION, stage=3, held=0), [3, 3, 3, 2, 2])

    def test_the_socialists_ban_and_its_lifting(self):
        lines = (25, 45, 70)
        stages = hysteresis([26.9, 54.9, 54.9, 54.9, 26.9, 26.9, 26.9, 26.9, 26.9], lines, stage=2, held=24,
                            banned={1, 2, 3})
        self.assertEqual(stages[1], 3, "a ban floors it at Underground at once")
        self.assertEqual(stages[-1], 2, "the ban lifted, it falls back to Militant after a year (below 35)")
        self.assertEqual(stages.index(2, 1), 5)

    def test_the_union_reaches_underground_once_it_holds_two_quarters(self):
        self.assertEqual(hysteresis([55.6, 55.6], UNION, stage=2, held=24), [2, 3])

    def test_the_script_reads_in_the_models_shape(self):
        body = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_stage_read"))
        self.assertIn("has_variable = te_pa_org_banned te_pa_v_stage < 3 } te_pa_org_stage_set = { TO = 3 WHY = 2 }",
                      body)
        self.assertIn("te_pa_v_mil >= te_pa_org_line_up_value", body)
        self.assertIn("te_pa_v_mil < te_pa_org_line_down_value", body)
        self.assertIn("te_pa_v_stage_up_n >= te_pa_org_up_readings } te_pa_org_stage_set = { TO = te_pa_org_stage_next "
                      "WHY = 1 }", body)
        self.assertIn("te_pa_org_stage_months >= te_pa_org_hold_months", body)
        down = re.sub(r"\s+", " ", block(ORG_VALUES, "te_pa_org_line_down_value"))
        self.assertEqual(down.strip(), "value = te_pa_org_line_own_value subtract = te_pa_org_down_margin")

    def test_every_change_resets_the_readings_and_stamps_the_month(self):
        body = block(ORG_EFFECTS, "te_pa_org_stage_set")
        self.assertIn("te_pa_org.1", text(ORG_EFFECTS), "A1b's popup's call site is marked")
        self.assertIn("set_variable = { name = te_pa_stage_month value = te_history_month_index }", body)
        self.assertIn("te_pa_drop = { VAR = te_pa_stage_up_n }", body)
        self.assertIn("te_pa_drop = { VAR = te_pa_stage_down_n }", body)
        for code in range(360, 366):
            self.assertIn(f"VERB = {code}", body)


class UprisingTest(unittest.TestCase):
    """§ 9.2: an organization joins its movement's civil war once it has begun. Vanilla keeps a civil war object while
    a revolution only brews (civil_war_progress 0 to 1: its can_abdicate_alert reads one at 0.5 to 1, and
    on_revolution_start picks the started one by progress 1), so a read of the link alone froze an organization in a
    brewing revolution and, when it fizzled, defeated it (Underground, the wing gone, Grievance +2). The review of
    PR #2249."""

    def test_the_join_reads_a_war_begun_by_either_link(self):
        body = re.sub(r"\s+", " ", block(ORG_TRIGGERS, "te_pa_org_in_uprising"))
        self.assertIn("civil_war ?= { civil_war_progress >= 1 }", body)
        self.assertIn("any_civil_war = { civil_war_progress >= 1 political_movement ?= { this = scope:te_pa_org_mv } }",
                      body)
        self.assertNotIn("exists = civil_war", body)
        # Full progress with no rebels in the field is no war to join (Moluccas, test game of 2026-12-31).
        self.assertIn("OR = { var:te_pa_org_cw ?= 1 owner ?= { nd_in_civil_war = yes } }", body)

    def test_the_countrys_stamp_and_the_self_checks_link_read_a_war_begun(self):
        monthly = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_monthly"))
        self.assertIn("any_civil_war = { civil_war_progress >= 1 } nd_in_civil_war = yes }", monthly)
        self.assertNotIn("always = yes", monthly)
        joins = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_selfcheck_joins"))
        self.assertIn("civil_war ?= { civil_war_progress >= 1 }", joins)

    def test_a_joined_organization_is_defeated_only_through_the_month_and_says_why(self):
        body = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_month"))
        # colonial step 3b: an organization in its people's war of independence (te_pa_orgv_c_iw_month) is left out
        self.assertIn("limit = { NOT = { has_variable = te_pa_ce_iw_rebels } te_pa_org_in_uprising = yes }", body)
        self.assertIn("else = { te_pa_org_selfcheck_war = { OK = yes } }", body)
        self.assertIn("limit = { te_pa_org_cw_linked = yes } te_pa_org_selfcheck_war = { OK = no } } "
                      "te_pa_org_uprising_lost = yes", body)
        linked = re.sub(r"\s+", " ", block(ORG_TRIGGERS, "te_pa_org_cw_linked"))
        self.assertIn("exists = civil_war", linked)

    def test_the_type_that_won_is_the_civil_war_layers_copy(self):
        # The soak of 2026-12-02: vanilla removes civil_war_type_var in on_civil_war_won's own effect, before the
        # repairs, so every win read type=none. The mark reads the layer's te_cw_type, kept from the start; the win's
        # note and the start's reading are lines and a self-check of their own, so org_took_power's once-a-game
        # verdict is spent only at the restore of a type in ORG_BUILT.
        mark = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_took_power_mark"))
        # slice C: through the generated key's trigger, var:te_cw_type for a type's key, the slot's type for a slot's
        self.assertIn("te_pa_gen_ma_won_$MV$ = yes", mark)
        self.assertNotIn("civil_war_type_var", mark)
        won = re.sub(r"\s+", " ", block(GEN_TRIGGERS, "te_pa_gen_ma_won_movement_labor"))
        self.assertEqual(won.strip(), "var:te_cw_type ?= movement_type:movement_labor")
        note = block(ORG_EFFECTS, "te_pa_org_took_power_note")
        self.assertIn("TE_ORG cw_won", note)
        self.assertNotIn("te_pa_sc_org_took_done", note)
        start = block(ORG_EFFECTS, "te_pa_org_cw_start_read")
        self.assertIn("te_pa_gen_ma_any_hosted = yes", start)
        self.assertIn("TE_SELF_CHECK OK org_cw_type", start)
        self.assertIn("TE_SELF_CHECK BROKEN org_cw_type", start)
        self.assertIn("te_pa_gen_org_built_cw_type = yes", start)
        cw_type = re.sub(r"\s+", " ", block(GEN_TRIGGERS, "te_pa_gen_org_built_cw_type")).strip()
        self.assertEqual(sorted(re.findall(r"var:te_cw_type \?= movement_type:(\w+)", cw_type)), sorted(cfg.ORG_BUILT))
        core = text("common/scripted_effects/te_pa_core_effects.txt")
        self.assertIn("te_pa_org_took_power_note = yes", core)
        self.assertNotIn("te_pa_org_selfcheck_took_none", core + text(ORG_EFFECTS))
        hooks = text("common/on_actions/te_civil_war_on_actions.txt")
        self.assertRegex(hooks, r"te_civil_war_record_type = yes\s*te_pa_org_cw_start_read = yes")

    def test_the_took_power_stamp_is_in_the_mirrors_time_and_marks_are_counted(self):
        mark = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_took_power_mark"))
        self.assertIn("set_variable = { name = te_pa_mam_stage_month_$MV$ value = var:te_pa_mam_month_$MV$ }", mark)
        self.assertIn("change_variable = { name = te_pa_org_took_any add = 1 }", mark)
        read = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_took_power_read"))
        self.assertIn("change_variable = { name = te_pa_org_took_any add = -1 }", read)

    def test_an_ai_government_keeps_its_amnesty_pledge(self):
        # The review of A1b (PR #2255): te_pa_osa_can_prosecute, _sweep and _ban leave the pledge out (the player's
        # buttons may break it, at the breach's price), so the AI's branches ask it themselves, or an AI that offered
        # terms prosecuted the organization the next quarter and paid the breach.
        osa = "common/scripted_effects/te_pa_osa_effects.txt"
        for name, action in (("te_pa_org_ai_armed", "te_pa_osa_sweep"), ("te_pa_org_ai_armed", "te_pa_osa_prosecute"),
                             ("te_pa_org_ai_underground", "te_pa_osa_prosecute"), ("te_pa_org_ai_open", "te_pa_osa_ban")):
            with self.subTest(effect=name, action=action):
                body = re.sub(r"\s+", " ", block(osa, name))
                m = re.search(r"limit = \{((?:(?!limit = \{).)*?)\} " + action + " = yes", body)
                self.assertIsNotNone(m, f"{action} has no branch of its own in {name}")
                self.assertIn("te_pa_osa_pledge_running = no", m.group(1))

    def test_every_click_syncs_the_organizations_row(self):
        # Play-test item 471 (2026-12-02): a stage change made outside a turn, a quarter or a click left the page reading
        # Militant after the record went Underground. Every effect a button of the page or a stage event's option runs
        # ends in the row's sync (on the organization, or for Emergency Measures on the organization it was set from),
        # so the page never lags a click.
        defined = set(re.findall(r"^(te_pa_\w+) = \{", text(EFFECTS_OSA), re.M))
        called = set()
        for rel in ("common/scripted_guis/te_pa_osa_sguis.txt", "events/te_pa_org_events.txt"):
            called |= {n for n in re.findall(r"\b(te_pa_\w+) = (?:yes|\{)", text(rel)) if n in defined}
        self.assertGreaterEqual(called, {"te_pa_osa_inquiry", "te_pa_osa_recognize", "te_pa_osa_revoke",
                                         "te_pa_osa_ban", "te_pa_osa_lift", "te_pa_osa_prosecute", "te_pa_osa_sweep",
                                         "te_pa_osa_terms", "te_pa_osa_em_on", "te_pa_ofv_hold",
                                         "te_pa_ofv_open", "te_pa_ofv_arms", "te_pa_osa_posture_cmd"})
        for name in sorted(called):
            with self.subTest(effect=name):
                body = re.sub(r"\s+", " ", block(EFFECTS_OSA, name))
                self.assertIn("te_pa_row_sync = yes", body)
                # after the last write it makes: nothing but closing braces follows the sync
                self.assertRegex(body, r"te_pa_row_sync = yes (?:\} ?)*$")
        # Emergency Measures lifted by hand: te_pa_osa_em_off's body, written into its button's effect
        off = re.sub(r"\s+", " ", block("common/scripted_guis/te_pa_osa_sguis.txt", "te_pa_osa_em_off_sgui"))
        self.assertIn("remove_variable = te_pa_c_emergency", off)
        self.assertRegex(off, r"te_pa_row_sync = yes (?:\} ?)*$")

    def test_the_militancy_terms_are_colored_as_costs(self):
        # Play-test item 469 (2026-12-02): `|+1` drew the terms that raise militancy green. Militancy is a figure the
        # government whose tab this is would rather see fall, so each term is signed and colored as a cost (`|=-1`:
        # a rise red, a fall green), and so is the yearly change of the network and the armed wing on the page.
        loc = text("localization/english/te_miscellaneous_l_english.yml")
        hover = re.search(r"^ te_pa_org_mil_tt:0 \"(.*)\"(?: # REVIEWED [^\"]*)?$", loc, re.M).group(1)
        terms = re.findall(r"te_pa_r_ml_(\w+)'\)\|([^\]]*)\]", hover)
        self.assertEqual([t for t, _f in terms], list(cfg.ORG_MIL_TERMS))
        self.assertEqual({f for _t, f in terms}, {"=-1"})
        for holding in ("cell", "arm"):
            with self.subTest(holding=holding):
                line = re.search(rf"^ te_pa_org_page_h_{holding}:0 \"(.*)\"$", loc, re.M).group(1)
                self.assertIn(f"te_pa_r_{holding}_dy')|=-0]", line)

    def test_the_pairings_suppression_ends_with_the_rule_and_with_its_movement(self):
        # The review of A1b (PR #2255): vanilla's suppression costs authority each week, so the rule off lets go of the
        # one the AI pairing placed; a disbanding drops the pairing's mark before the mirror's last write, or a re-formed
        # movement, not suppressed, carried it. The pairing is retired (#2717): only an old save holds the mark.
        osa = "common/scripted_effects/te_pa_osa_effects.txt"
        teardown = re.sub(r"\s+", " ", block(osa, "te_pa_osa_teardown"))
        self.assertIn("if = { limit = { has_variable = te_pa_org_ai_supp } set_suppression = no "
                      "remove_variable = te_pa_org_ai_supp }", teardown)
        self.assertIn("has_variable = te_pa_org_ai_supp", teardown[:teardown.index("set_suppression")])
        suspend = re.sub(r"\s+", " ", block(osa, "te_pa_org_suspend"))
        self.assertIn("if = { limit = { has_variable = te_pa_org_ai_supp } set_suppression = no "
                      "remove_variable = te_pa_org_ai_supp }", suspend)

    def test_a_mark_the_mirror_restores_is_dropped_at_the_attach(self):
        # #2319: a disbanding with the rule off, or a revolution's copy of the loser's mirror, left the pairing's mark
        # in a mirror, and the read put it on a re-formed movement the pairing never suppressed. The attach drops it
        # after the read, before a record is made or restored, and leaves the movement's suppression alone.
        attach = re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_attach"))
        drop = "if = { limit = { has_variable = te_pa_org_ai_supp } remove_variable = te_pa_org_ai_supp }"
        self.assertIn(drop, attach)
        self.assertLess(attach.index("te_pa_gen_ma_type_do = { DO = te_pa_ma_mirror_read_held }"), attach.index(drop))
        self.assertLess(attach.index(drop), attach.index("te_pa_org_may_found"))
        self.assertNotIn("set_suppression", attach)

    def test_the_took_power_mark_clears_the_fallen_governments_actions(self):
        # The review of A1b (PR #2255): a record that waited in the winner's mirror kept a case, a Sweep and the ban's
        # backlash, so the re-formed movement's month decided a case against the party in power and its quarter gave
        # back the "Organization Banned" modifier. Every A1b mark but the once-in-N stamps and its own Rally goes.
        mark = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_took_power_mark"))
        kept = {"te_pa_org_recog_fv_month", "te_pa_org_lift_fv_month", "te_pa_org_terms_month",
                "te_pa_org_rally_until"}
        self.assertLessEqual(kept, set(cfg.ORG_RECORD_STATE))
        for field in [f for f in cfg.ORG_RECORD_STATE if f not in kept] + ["te_pa_org_repress_pts"]:
            with self.subTest(field=field):
                mirror = "te_pa_mam_" + field.removeprefix("te_pa_") + "_$MV$"
                self.assertIn(f"te_pa_drop = {{ VAR = {mirror} }}", mark)
        # and the conviction of its leaders (the owner, 2026-12-25)
        self.assertIn("te_pa_drop = { VAR = te_pa_mam_org_convict_month_$MV$ }", mark)
        for field in kept:
            with self.subTest(kept=field):
                self.assertNotIn("te_pa_mam_" + field.removeprefix("te_pa_") + "_$MV$", mark)


class HoldingsTest(unittest.TestCase):
    """§ 8.5's moves: at a fall to Underground the cells hold the most of their seed, their strength and half of org;
    the inline moves take the larger of two (a script value's `min =` floors, `max =` caps)."""

    def at_fall(self, org, cell):
        ev = Eval(parse(ORG_VALUES), {"te_pa_v_org": org, "te_pa_v_cell": cell})
        return ev.num("te_pa_org_cell_at_fall")

    def test_the_cells_at_a_fall(self):
        self.assertEqual(self.at_fall(0, 0), 5)
        self.assertEqual(self.at_fall(40, 0), 20)
        self.assertEqual(self.at_fall(40, 30), 30)
        self.assertEqual(self.at_fall(4, 2), 5)

    def test_the_inline_moves_floor(self):
        body = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_holdings_move"))
        for move in re.findall(r"value = \{ value = te_pa_v_\w+ ((?:(?:min|max) = \w+ ?)+)\}", body):
            with self.subTest(move=move):
                self.assertNotIn("max =", move)
        self.assertIn("name = te_pa_org value = { value = te_pa_v_org min = te_pa_org_half_cell min = te_pa_org_seed_org }",
                      body)


# The floor (the review of PR #2249): the holding that keeps an organization alive, org while open, else cell, never
# ends and never stands below half org's seed; the module alone moves it above. A model of te_pa_org_h_quarter.
SEED_ORG, SEED_CELL, FLOOR, WEAR_Q, UNPAID_Q = 10, 5, 5, 5 / 4, 5 / 4


def h_quarter(v, floored, paid, ceiling):
    """One quarter of a holding (None: it holds none): the floor, the module's step (unpaid upkeep and the wear above
    the ceiling), the floor again."""
    if floored and (v or 0) < FLOOR:
        v = FLOOR
    if v is None or v <= 0:
        return None
    if not paid:
        v = max(0.0, v - UNPAID_Q)
    if v > ceiling:
        v = max(ceiling, 0.0, v - WEAR_Q)
    if floored:
        return max(v, FLOOR)
    return v if v > 0 else None


def round_trip(org, cell):
    """A fall to Underground and the return: the cells take the most of their seed, their strength and half the body,
    the body closes; back in the open, the body reopens at the larger of half the cells and its seed, the cells halve."""
    cell = max(SEED_CELL, cell, org / 2)
    org = 0.0
    org = max(org, cell / 2, SEED_ORG)
    return org, cell / 2


class FloorTest(unittest.TestCase):
    def test_the_floor_is_half_the_seed(self):
        ev = Eval(parse(ORG_VALUES), {})
        self.assertEqual(ev.num("te_pa_org_seed_org"), SEED_ORG)
        self.assertEqual(ev.num("te_pa_org_h_floor"), FLOOR)

    def test_an_open_body_unpaid_for_years_stays_at_the_floor(self):
        v = 12.0
        for _ in range(40):
            v = h_quarter(v, floored=True, paid=False, ceiling=0)
            self.assertGreaterEqual(v, FLOOR)
        self.assertEqual(v, FLOOR)

    def test_the_floor_gives_nothing_above_itself(self):
        for v in (5.0, 7.5, 20.0, 60.0):
            for paid in (True, False):
                for ceiling in (0, 10, 40):
                    with self.subTest(v=v, paid=paid, ceiling=ceiling):
                        floored = h_quarter(v, True, paid, ceiling)
                        free = h_quarter(v, False, paid, ceiling) or 0.0
                        self.assertLessEqual(floored, max(free, FLOOR))

    def test_a_holding_not_floored_still_ends(self):
        v = 3.0
        for _ in range(4):
            v = h_quarter(v, floored=False, paid=False, ceiling=0) if v else None
        self.assertIsNone(v)

    def test_round_trips_pay_out_nothing_but_the_seed(self):
        """Falls and returns repeated (a ban and Come Into the Open, or the readings): the body never comes back above
        the most of what it had, its cells and its seed, and after the first trip the total only falls, to the seeds'
        fixed point (10 and 2.5), even before a closed holding's wear is counted."""
        for org in range(0, 101, 5):
            for cell in range(0, 101, 5):
                with self.subTest(org=org, cell=cell):
                    o, c = round_trip(org, cell)
                    totals = [o + c]
                    for _ in range(12):
                        self.assertLessEqual(o, max(org, cell, SEED_ORG))
                        o, c = round_trip(o, c)
                        totals.append(o + c)
                    self.assertEqual(totals, sorted(totals, reverse=True))
                    self.assertGreaterEqual(o, SEED_ORG)

    def test_the_script_is_the_models(self):
        body = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_h_quarter"))
        self.assertIn("limit = { te_pa_org_h_floored = { H = $H$ } } if = { limit = { te_pa_v_$H$ < te_pa_org_h_floor } "
                      "set_variable = { name = te_pa_$H$ value = te_pa_org_h_floor } } te_pa_strength_step = { H = $H$ } "
                      "if = { limit = { te_pa_v_$H$ < te_pa_org_h_floor } set_variable = { name = te_pa_$H$ value = "
                      "te_pa_org_h_floor } } }", body)
        self.assertIn("else_if = { limit = { te_pa_v_$H$ > 0 } te_pa_strength_step = { H = $H$ } if = { limit = { "
                      "te_pa_v_$H$ <= 0 } te_pa_org_h_zero = { H = $H$ } } }", body)
        trig = text(ORG_TRIGGERS)
        self.assertRegex(trig, r"te_pa_org_floored_org = \{\s*te_pa_org_open_org = yes\s*\}")
        self.assertRegex(trig, r"te_pa_org_floored_cell = \{\s*te_pa_org_open_org = no\s*te_pa_org_open_cell = yes\s*\}")
        self.assertIn("te_pa_org_floored_arm = { always = no }", trig)
        cell_from = {cfg.ORG_FLAVOR_DEFAULT.cell_from} | {c.cell_from for c in cfg.ORG_FLAVOR.values()}
        self.assertLessEqual(cell_from, {2, 3}, "the cells are open wherever the body is closed (Underground on)")


class StageSetTest(unittest.TestCase):
    """What A1b may rely on (the review of PR #2249): a ban (WHY 2) is a floor, and a frozen organization moves only by
    its uprising's own ends (3 a defeat, 4 power)."""

    @staticmethod
    def stage_set(stage, to, why, frozen=False):
        if frozen and why not in (3, 4):
            return stage, False
        if why == 2 and not to > stage:
            return stage, False
        return to, to != stage

    def test_a_ban_raises_and_never_lowers(self):
        self.assertEqual(self.stage_set(1, 3, 2), (3, True))
        self.assertEqual(self.stage_set(2, 3, 2), (3, True))
        self.assertEqual(self.stage_set(3, 3, 2), (3, False))
        self.assertEqual(self.stage_set(4, 3, 2), (4, False), "a ban on an Armed organization changes nothing")

    def test_a_frozen_organization_moves_only_by_its_uprisings_ends(self):
        for why in (1, 2, 5):
            self.assertEqual(self.stage_set(4, 3, why, frozen=True), (4, False))
        self.assertEqual(self.stage_set(4, 3, 3, frozen=True), (3, True))
        self.assertEqual(self.stage_set(2, 1, 4, frozen=True), (1, True))

    def test_the_script_is_the_models(self):
        body = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_stage_set"))
        self.assertIn("if = { limit = { OR = { te_pa_org_frozen = no var:te_pa_org_why = 3 var:te_pa_org_why = 4 } "
                      "OR = { NOT = { var:te_pa_org_why = 2 } var:te_pa_org_to > var:te_pa_org_from } } if = { limit = "
                      "{ NOT = { var:te_pa_org_to = var:te_pa_org_from } }", body)
        # the readings' reset, the line and the notice are inside the guard: a refused call writes nothing
        guard = body.index("OR = { te_pa_org_frozen = no")
        # (A1b: the notice, or a stage event in its place, through te_pa_org_stage_notice, their one call site)
        for inside in ("te_pa_drop = { VAR = te_pa_stage_up_n }", "te_pa_ledger_add", "te_pa_org_stage_notice = yes"):
            with self.subTest(inside=inside):
                self.assertGreater(body.index(inside), guard)
        self.assertTrue(body.rstrip().rstrip("}").rstrip().endswith("remove_variable = te_pa_org_why"))
        # the feed notice itself, a player's, where no stage event takes its place (A1b, te_pa_osa_effects.txt)
        notice = re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_org_stage_notice"))
        for kind in ("te_pa_org_stage_up", "te_pa_org_stage_down"):
            self.assertIn(f"post_notification = {kind}", notice)
        # the uprising's defeat leaves its frozen state before it moves the stage
        lost = re.sub(r"\s+", " ", block(ORG_EFFECTS, "te_pa_org_uprising_lost"))
        self.assertLess(lost.index("remove_variable = te_pa_org_cw"), lost.index("te_pa_org_stage_set = { TO = 3 WHY = 3 }"))


# ---------------------------------------------------------------------------
# Names (§ 12)
# ---------------------------------------------------------------------------

# The parts as numbered on 2026-12-01: append only (§ 21.13), so a stored part names the same words for good. (Parts 1
# and 4, "Labor Federation" and the design's "Confederation of Labor", failed the deny list read in any order and were
# changed in place before any save stored a number: the review of PR #2249. Parts 31 and 32, the design's "Association"
# and "Rights League", likewise in slice C, read with every people's name: "German Association", "Catholic Rights
# League"; and part 33, "National Assembly", a real parliament's name with many peoples' ("French National Assembly").)
FROZEN_PARTS = [
    "Labor Assembly", "Workers' Alliance", "Trades Council", "Trades Confederation", "Union of Trades",
    "Workers' Defense Corps", "Workers' Guards", "Workers' Self-Defense",
    "League", "Circle", "Revolutionary Committee", "Workers' Vanguard", "People's Brigades", "Fighting Detachments",
    "Combat Organization",
    "Patriotic League", "Veterans' Association", "Defense Union", "Order", "Volunteer Corps", "Volunteer Legions",
    "Patriotic Militia",
    "Circles", "Committee", "Society", "League", "Volunteer Bands", "Partisans",
    "National Union", "People's Council", "Cultural Association", "Rights Committee", "Autonomy Congress",
    "Volunteer Army",
    "Liberation Army", "Freedom Fighters",
    "League", "Society", "Association", "Union", "Defense Corps",
]


def norm(name: str) -> list[str]:
    s = name.lower().replace("labour", "labor").replace("defence", "defense").replace("organisation", "organization")
    s = re.sub(r"[^a-z0-9 ]+", " ", s.replace("'", ""))
    words = s.split()
    return words[1:] if words[:1] == ["the"] else words


STOP_WORDS = {"of", "the", "and", "for", "a", "in"}


def bag(words: list[str]) -> collections.Counter:
    """A name's content words, in any order (the review of PR #2249: "American Labor Federation" is the American
    Federation of Labor's words in another order)."""
    return collections.Counter(w for w in words if w not in STOP_WORDS)


def near(a: list[str], b: list[str]) -> bool:
    """The same content words in any order, or one word more or fewer."""
    ca, cb = bag(a), bag(b)
    if ca == cb:
        return True
    small, big = (ca, cb) if sum(ca.values()) < sum(cb.values()) else (cb, ca)
    return sum(big.values()) - sum(small.values()) == 1 and not (small - big)


# Generic words: an organization's nouns and the names of the movement families the generator splices. A deny entry of
# two of them (the Communist League) names no country, people or cause of its own, so it is matched only exactly, or
# "<Adjective> Communist League" would fail for every adjective. Kept narrow on purpose: "Labour Party", "Workers'
# Party", "Patriotic Front", "Revolutionary Alliance" and "White League" are not generic pairs, since an adjective in
# front of them is a real organization (the Australian Labor Party, the Rwandan Patriotic Front).
GENERIC_WORDS = {"league", "party", "union", "federation", "council", "committee", "society", "association", "assembly",
                 "alliance", "confederation", "circles", "order", "corps", "organization", "communist", "socialist",
                 "anarchist", "nihilist", "fascist"}


def generic_words() -> set[str]:
    return set(GENERIC_WORDS)


def denied(name: list[str], entry: list[str], generic: set[str]) -> bool:
    """Whether a rendered name lands on a deny entry: near() it, but an entry of two generic words only exactly."""
    content = bag(entry)
    if sum(content.values()) == 2 and set(content) <= generic:
        return bag(name) == content
    return near(name, entry)


_LOC = None


def english_loc() -> dict:
    """Vanilla's English loc with the mod's over it (a key the mod defines reads as the mod's)."""
    global _LOC
    if _LOC is None:
        _LOC = json.loads((ROOT / "vanilla_parsed" / "localization_english.json").read_text(encoding="utf-8"))
        for path in sorted((ROOT / "localization" / "english").rglob("*.yml")):
            for m in re.finditer(r'^\s*([A-Za-z0-9_.\-]+):\d*\s*"(.*)"\s*$', path.read_text(encoding="utf-8-sig"),
                                 re.M):
                _LOC[m.group(1)] = m.group(2)
    return _LOC


def rendered(value: str, depth: int = 0) -> str:
    """A loc value with its $key$ splices put in (the hybrid cultures' "$language_anglophone$ $heritage_group_african$")."""
    if depth > 6:
        return value
    return re.sub(r"\$([A-Za-z0-9_.\-]+)\$",
                  lambda m: rendered(english_loc().get(m.group(1), m.group(0)), depth + 1), value)


def people_names(kind: str) -> set[str]:
    """Every culture's or religion's name (kind "culture" or "religion"), vanilla's and the mod's, as the National
    organization's [Who] renders it (slice C). A name that reads script is left out (the custom religion's, which the
    player names)."""
    folder, snapshot = {"culture": ("cultures", "cultures.json"), "religion": ("religions", "religions.json")}[kind]
    keys = set(json.loads((ROOT / "vanilla_parsed" / "common" / snapshot).read_text(encoding="utf-8")))
    for path in (ROOT / "common" / folder).glob("*.txt"):
        keys |= set(re.findall(r"^([a-z_0-9]+) = \{", path.read_text(encoding="utf-8-sig"), re.M))
    out = {rendered(english_loc().get(k, "")) for k in keys}
    return {n for n in out if n and "$" not in n and "[" not in n}


class NamesTest(unittest.TestCase):
    def test_the_parts_list_is_append_only(self):
        self.assertEqual([p.text for p in cfg.ORG_NAME_PARTS][:len(FROZEN_PARTS)], FROZEN_PARTS)

    def test_the_rule_catches_its_cases(self):
        generic = generic_words()
        self.assertTrue(near(norm("Italian Confederation of Labor"), norm("Italian General Confederation of Labour")))
        self.assertTrue(near(norm("The Estonian Defence League"), norm("Estonian Defense League")))
        self.assertTrue(near(norm("American Labor Federation"), norm("American Federation of Labor")),
                        "the same words in another order")
        self.assertFalse(near(norm("British Labor Federation"), norm("American Federation of Labor")))
        self.assertFalse(near(norm("British Trades Council"), norm("London Trades Council")), "a word changed")
        self.assertTrue(denied(norm("The Communist League"), norm("Communist League"), generic))
        self.assertFalse(denied(norm("Polish Communist League"), norm("Communist League"), generic),
                         "two generic words: matched only exactly")
        self.assertTrue(denied(norm("Italian Communist Party"), norm("Italian Communist Party"), generic))
        self.assertTrue(denied(norm("Muslim Rights League"), norm("Muslim League"), generic), "Muslim is no part's word")

    def test_every_hosted_type_whose_kind_splices_a_short_name_has_one(self):
        for m, row in cfg.ORG_ARCHETYPE.items():
            if row is None or m not in plan().movements:
                continue
            kind = gen.org_kind(m)
            if any(p.template in ("adj_short", "short") for _n, p in gen.org_parts(kind, False) + gen.org_parts(kind, True)):
                with self.subTest(movement=m):
                    own = plan().loc(f"{m}_short") if plan().loc else None
                    self.assertTrue(own or m in cfg.ORG_SHORT_NAMES)

    def test_each_built_part_has_its_key(self):
        loc = text("localization/english/te_pa_generated_l_english.yml")
        for kind in gen.org_built_kinds():
            for wing in (False, True):
                for n, _part in gen.org_parts(kind, wing):
                    self.assertIn(f" te_pa_oname_{n}:0 ", loc)


if __name__ == "__main__":
    unittest.main()
