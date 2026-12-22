"""Private Actors, the workforce (docs/systems/mod_systems/private_actors.md § The Workforce; plan Task 6).

What is pinned here:

- every Labour Associations law, vanilla's and any the mod adds, has exactly one strikebreaking rule (open, secret,
  barred), and the rules sit where § 9.2's table puts them;
- the company town's and strikebreaking's state modifiers are applied from the state pulse only, and removed by the
  teardown, which walks the index of their states, never every state;
- welfare, strikebreaking, the town's upkeep and arbitration spend only through te_pa_spend_funds;
- the harsh and mild town modifiers exist for every firm type with building types, the harsh one carrying exactly the
  type's building types' throughput, and every throughput type they name is registered;
- Labor Peace's verbs sit in its list in order, the petition's ask 5 maps to a labor law in the table, and the
  Automation Policy tie is one line in the stance;
- the Strike entry is read and moved, never run beside: no strike modifier and no journal entry is added;
- the state's three labor actions have their scripted GUIs, costs and buttons; bloodshed is the firm's alone; an AI
  government's target reads exactly the triggers its branches act on, and its quarter's flag is set only by a branch
  that acts;
- a secret strikebreaking founds and hardens no town until it is exposed (no line, modifier or row names its firm);
- the Strike entry's timer: a harden never lowers it, an ease takes exactly its months off, floored at 0;
- the ledger codes sit in Task 6's block, 60-79, with loc, and the self-checks have their play-test rows.

Run: .venv/bin/python -m pytest test_private_actors_workforce.py -q
"""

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

WF_EFFECTS = "common/scripted_effects/te_pa_workforce_effects.txt"
WF_TRIGGERS = "common/scripted_triggers/te_pa_workforce_triggers.txt"
WF_VALUES = "common/script_values/te_pa_workforce_values.txt"
GOALS_VALUES = "common/script_values/te_pa_goals_values.txt"
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"
LAWS = "vanilla_parsed/common/laws.json"
GROUP = "lawgroup_labour_associations"


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse(rel) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + text(rel) + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (_op, value) in part.items():
                yield key, value


def walk(node):
    for key, value in items(node):
        yield key, value
        if isinstance(value, (dict, list)):
            yield from walk(value)


def keys(node) -> list:
    return [k for k, _ in walk(node)]


def block(rel: str, name: str) -> str:
    body = text(rel)
    start = body.index(f"\n{name} = {{")
    end = body.index("\n}", start)
    return body[start:end]


def te_pa(folder: str) -> dict:
    out = {}
    for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
        out.update(parse(path.relative_to(ROOT)))
    return out


_PLAN = None


def plan():
    global _PLAN
    if _PLAN is None:
        _PLAN = gen.build_plan(gen.load_state())
    return _PLAN


def callers(callee: str) -> set:
    out = set()
    for folder in ("common/scripted_effects", "common/on_actions", "common/scripted_guis", "events"):
        for path in sorted((ROOT / folder).glob("*.txt")):
            body = path.read_text(encoding="utf-8-sig", errors="replace")
            if callee not in body:
                continue
            for top, (_op, value) in parse(path.relative_to(ROOT)).items():
                if callee in keys(value):
                    out.add(top)
    return out


def labour_association_laws() -> set:
    """Every law of the group: vanilla's (the parsed snapshot) and any the mod defines."""
    vanilla = json.loads((ROOT / LAWS).read_text(encoding="utf-8"))
    laws = {k for k, v in vanilla.items() if f'"group": ["=", "{GROUP}"]' in json.dumps(v)}
    for path in sorted((ROOT / "common" / "laws").glob("*.txt")):
        for name, (_op, body) in parse(path.relative_to(ROOT)).items():
            if ":" not in name and ("group", GROUP) in list(items(body)):
                laws.add(name)
    return laws


def _type_body_of(gui, name):
    """A type's body in a GUI file's text, braces included."""
    m = re.search(rf"type {name} = \w+ \{{", gui)
    assert m, f"no type {name}"
    depth = 0
    for k in range(m.end() - 1, len(gui)):
        depth += {"{": 1, "}": -1}.get(gui[k], 0)
        if depth == 0:
            return gui[m.end() - 1:k + 1]
    raise AssertionError("unbalanced")


class StrikebreakingRuleTest(unittest.TestCase):
    """§ 9.2's second table: what each Labour Associations law means for strikebreaking."""

    RULES = ("te_pa_sb_open_law", "te_pa_sb_secret_law", "te_pa_sb_barred_law")

    @classmethod
    def setUpClass(cls):
        cls.triggers = parse(WF_TRIGGERS)

    def laws_of(self, trigger: str) -> set:
        return {v.removeprefix("law_type:") for k, v in walk(self.triggers[trigger][1]) if k == "has_law"}

    def test_every_law_of_the_group_has_exactly_one_rule(self):
        laws = labour_association_laws()
        self.assertEqual(len(laws), 7, laws)
        for law in sorted(laws):
            with self.subTest(law=law):
                rules = [r for r in self.RULES if law in self.laws_of(r)]
                self.assertEqual(len(rules), 1, f"{law}: {rules}")

    def test_the_rules_are_the_spec_table(self):
        self.assertEqual(self.laws_of("te_pa_sb_open_law"),
                         {"law_guild_system", "law_combination_acts", "law_anti_strike_laws"})
        self.assertEqual(self.laws_of("te_pa_sb_secret_law"),
                         {"law_right_to_associate", "law_sectoral_bargaining"})
        self.assertEqual(self.laws_of("te_pa_sb_barred_law"), {"law_corporatized_unions", "law_factory_councils"})
        self.assertEqual(self.laws_of("te_pa_labor_half_law"), {"law_corporatized_unions"})
        self.assertEqual(self.laws_of("te_pa_labor_sectoral_law"), {"law_sectoral_bargaining"})
        self.assertEqual(self.laws_of("te_pa_no_harsh_town_law"), {"law_factory_councils"})
        self.assertEqual(self.laws_of("te_pa_town_capped_law"),
                         {"law_worker_protections", "law_right_to_associate", "law_sectoral_bargaining"})

    def test_open_strikebreaking_is_at_half_cost(self):
        values = parse(WF_VALUES)
        self.assertEqual(float(values["te_pa_sb_open_factor"][1]), 0.5)
        self.assertIn("te_pa_sb_open_law = yes", block(WF_VALUES, "te_pa_sb_cost_value"))
        self.assertLess(float(values["te_pa_sb_years"][1]), float(values["te_pa_welfare_years"][1]),
                        "strikebreaking costs fewer funds than welfare (§ 9.2)")

    def test_strikebreaking_is_closed_by_the_barred_laws(self):
        can = block(WF_TRIGGERS, "te_pa_can_strikebreak_but_money")
        self.assertIn("te_pa_sb_barred_law = no", can)
        self.assertIn("te_pa_sb_secret_law = yes", block(WF_EFFECTS, "te_pa_do_strikebreak"))


class RefreshSiteTest(unittest.TestCase):
    """The town's and strikebreaking's state modifiers: the state pulse is their one refresh site (ROOT the state)."""

    def test_the_town_is_applied_from_the_state_pulse(self):
        self.assertEqual(callers("te_pa_gen_town_apply"), {"te_pa_wf_state_monthly"})
        self.assertEqual(callers("te_pa_wf_state_monthly"), {"te_pa_state_monthly"})
        self.assertEqual(callers("te_pa_state_monthly"), {"te_pa_state_monthly_on_action"})

    def test_strikebreaking_is_added_from_the_state_pulse_only(self):
        sites = set()
        for path in sorted((ROOT / "common").rglob("*.txt")):
            body = path.read_text(encoding="utf-8-sig", errors="replace")
            if "te_pa_strikebreak" not in body:
                continue
            for top, (_op, value) in parse(path.relative_to(ROOT)).items():
                for k, v in walk(value):
                    if k == "add_modifier" and "te_pa_strikebreak" in json.dumps(v):
                        sites.add(top)
        self.assertEqual(sites, {"te_pa_wf_state_monthly"})

    def test_the_state_pulse_waits_for_the_rule(self):
        body = parse(WF_EFFECTS)["te_pa_wf_state_monthly"][1]
        first = dict(items(body))["if"]
        self.assertIn(("te_pa_on", "yes"), list(items(dict(items(first))["limit"])))

    def test_strikebreaking_steps_aside_for_vanillas_suppression(self):
        self.assertIn("has_modifier = strike_suppression", block(WF_EFFECTS, "te_pa_wf_state_monthly"))


class TeardownTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = {**te_pa("common/scripted_effects"), **parse(gen.EFFECTS_OUT)}

    def reached(self, start: str) -> tuple[set, set]:
        removed, seen = set(), set()

        def visit(name):
            if name in seen or name not in self.effects:
                return
            seen.add(name)
            for key, value in walk(self.effects[name][1]):
                if key == "remove_modifier":
                    removed.add(value)
                elif key == "remove_modifier_if_exists_effect":
                    # the removal behind its test (extra_effects.txt): a timed modifier's, which logs where a bare
                    # one finds nothing to remove
                    removed.add(dict(items(value))["MODIFIER"])
                elif key in self.effects:
                    visit(key)

        visit(start)
        return removed, seen

    def test_the_teardown_takes_the_towns_and_strikebreaking(self):
        removed, seen = self.reached("te_pa_teardown")
        self.assertIn("te_pa_gen_town_remove_all", seen)
        mods = set(parse(gen.STATIC_MODIFIERS_OUT)) | set(parse("common/static_modifiers/te_pa_modifiers.txt"))
        towns = {m for m in mods if m.startswith((gen.TOWN_MILD_PREFIX, gen.TOWN_HARSH_PREFIX))}
        self.assertGreater(len(towns), 600)
        ours = towns | {"te_pa_strikebreak", "te_pa_troops_unions", "te_pa_troops_industrialists",
                        "te_pa_bloodshed_blame"}
        self.assertEqual(ours - removed, set())

    def test_the_teardown_walks_the_index_not_every_state(self):
        # te_pa_workforce_teardown's body, written into te_pa_teardown
        body = self.effects["te_pa_teardown"][1]
        lists = [dict(items(v)).get("variable") for k, v in walk(body) if k == "every_in_global_list"]
        self.assertIn("te_pa_wf_states", lists)
        self.assertFalse(any(k in ("every_state", "every_scope_state") for k in keys(body)))
        # the world latch is cleared when the rule is back on, as the foundations' is
        self.assertIn("remove_global_variable = te_pa_wf_torn", block("common/scripted_effects/te_pa_core_effects.txt",
                                                                     "te_pa_monthly"))

    def test_the_records_stay(self):
        removed_vars = {v for k, v in walk(self.effects["te_pa_teardown"][1]) if k == "remove_variable"}
        self.assertFalse(removed_vars & {"te_pa_town", "te_pa_town_harsh", "te_pa_st_town_str", "te_pa_st_sb_until"})

    def test_the_clear_takes_the_town(self):
        _removed, seen = self.reached("te_pa_clear_firm")
        self.assertIn("te_pa_town_drop", seen)


class SpendTest(unittest.TestCase):
    def test_every_pound_goes_through_the_spend(self):
        effects = parse(WF_EFFECTS)
        for name in ("te_pa_do_welfare", "te_pa_do_strikebreak"):
            with self.subTest(effect=name):
                self.assertIn("te_pa_spend_funds", keys(effects[name][1]))
        # the quarter's arbitration bill (te_pa_arb_pay's body, written into the chassis's te_pa_quarter)
        quarter = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter")
        arb = quarter[quarter.index("limit = { has_variable = te_pa_arb_due }"):]
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_arb_cost_value USE = labor }", arb[:arb.index("\n\t\t}")])
        # second pass § 6.3: the town's upkeep is spent by its strength step
        self.assertIn("te_pa_strength_step", keys(effects["te_pa_town_quarter"][1]))
        body = text(WF_EFFECTS)
        self.assertNotIn("name = te_pa_funds ", body)
        self.assertNotIn("add_investment_pool", body)
        self.assertNotIn("add_treasury", body)
        for m in re.finditer(r"te_pa_spend_funds = \{ AMOUNT = (\S+) USE = \w+ \}", body):
            self.assertRegex(m.group(1), r"^te_pa_\w+_value$")

    def test_a_scripted_gui_spends_nothing(self):
        # arbitration's year of welfare is paid at the firm's next quarter, not in the click (a tooltip walk would read
        # te_pa_spend_amt unset)
        self.assertNotIn("te_pa_spend_funds", block(WF_EFFECTS, "te_pa_sa_arbitrate"))
        self.assertIn("te_pa_arb_due", block(WF_EFFECTS, "te_pa_sa_arbitrate"))
        self.assertIn("remove_variable = te_pa_arb_due", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter"))


class GeneratedTownTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modifiers = parse(gen.STATIC_MODIFIERS_OUT)

    def fields(self, name) -> dict:
        return {k: v for k, v in items(self.modifiers[name][1]) if k != "icon"}

    def test_every_type_with_building_types_has_both_kinds(self):
        sectors = [s for s in plan().sectors if s.buildings]
        self.assertGreater(len(sectors), 300)
        tp = gen._modifier_value(cfg.NUMBERS["town_throughput"])
        for s in sectors:
            with self.subTest(company=s.company):
                harsh = self.fields(gen.TOWN_HARSH_PREFIX + s.company)
                self.assertEqual(harsh, {f"{b}_throughput_add": tp for b in s.buildings})
                mild = self.fields(gen.TOWN_MILD_PREFIX + s.company)
                self.assertEqual(set(mild), {"state_radicals_and_loyalists_from_sol_change_mult",
                                             "state_migration_pull_mult"})
                self.assertLess(float(mild["state_radicals_and_loyalists_from_sol_change_mult"]), 0)
                self.assertGreater(float(mild["state_migration_pull_mult"]), 0)

    def test_no_town_modifier_carries_mortality(self):
        # the census's cause tags (test_demographics_cause_tags.py): a town carries no mortality line to tag
        for name, (_op, body) in self.modifiers.items():
            if name.startswith((gen.TOWN_MILD_PREFIX, gen.TOWN_HARSH_PREFIX)):
                self.assertFalse(any("mortality" in k for k, _ in items(body)), name)

    def test_every_throughput_type_is_registered(self):
        names = set(json.loads((ROOT / gen.VANILLA_MODIFIER_TYPES).read_text(encoding="utf-8")))
        for path in (ROOT / gen.MODIFIER_TYPES_DIR).glob("*.txt"):
            names.update(re.findall(r"^(?:[A-Z_]+:)?(\w+)\s*=\s*\{", path.read_text(encoding="utf-8-sig"), re.M))
        for name, (_op, body) in self.modifiers.items():
            if name.startswith(gen.TOWN_HARSH_PREFIX):
                for field, _v in items(body):
                    if field != "icon":
                        self.assertIn(field, names, name)

    def test_the_apply_takes_both_kinds_off_first(self):
        apply = parse(gen.EFFECTS_OUT)["te_pa_gen_town_apply"][1]
        branch = dict(items(apply))["if"]
        removed = [v for k, v in items(branch) if k == "remove_modifier"]
        self.assertEqual(len(removed), 2)

    def test_names_name_the_firm(self):
        loc = text(gen.LOC_OUT)
        s = plan().sectors[0]
        self.assertIn(f' {gen.TOWN_MILD_PREFIX}{s.company}:0 "', loc)
        line = next(x for x in loc.splitlines() if x.strip().startswith(f"{gen.TOWN_HARSH_PREFIX}{s.company}:"))
        self.assertIn("$te_pa_town_harsh_name$", line)


class VerbTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = te_pa("common/scripted_effects")

    def test_labor_peace_dispatches_to_its_list(self):
        act = block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act")
        # Labor Peace's list (te_pa_act_labor's body), written into its goal's branch
        self.assertRegex(act, r"else_if = \{\n\t\tlimit = \{ var:te_pa_goal \?= 6 \}\n(\t\t#[^\n]*\n)*"
                              r"\t\tte_pa_note_short = \{ VERB = welfare \}")
        # the count and the labor law are read before the dispatch
        self.assertLess(act.index("has_variable = te_pa_sb_town_owed"), act.index("te_pa_note_short = { VERB = press_cartel }"))

    def test_the_list_order(self):
        # Labor Peace's list (te_pa_act_labor's body), written into te_pa_act's goal 6 branch
        act = block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act")
        body = act[act.index("else_if = {\n\t\tlimit = { var:te_pa_goal ?= 6 }"):]
        body = body[:body.index("\n\t}")]
        order = re.findall(r"\b(te_pa_do_\w+) = yes", body)
        # the third pass's laws track: a labor law it campaigns for gets its money before its law at stake
        self.assertEqual(order, ["te_pa_do_declare_law", "te_pa_do_stall", "te_pa_do_welfare", "te_pa_do_strikebreak",
                                 "te_pa_do_law_campaign", "te_pa_do_campaign"])

    def test_paternalism_chooses_welfare_or_strikebreaking(self):
        can = block(WF_TRIGGERS, "te_pa_can_welfare_but_money")
        self.assertIn("te_pa_v_patern >= 0", can)
        self.assertIn("te_pa_can_strikebreak = no", can)

    def test_bloodshed_is_the_firms_alone(self):
        self.assertIn("chance = te_pa_bloodshed_chance", block(WF_EFFECTS, "te_pa_do_strikebreak"))
        self.assertEqual(float(parse(WF_VALUES)["te_pa_bloodshed_chance"][1]), 10)
        self.assertEqual(callers("te_pa_bloodshed"), {"te_pa_do_strikebreak"})
        troops = block(WF_EFFECTS, "te_pa_sa_troops")
        self.assertNotIn("te_pa_stand", troops)
        self.assertIn("te_pa_taint_found = yes", block(WF_EFFECTS, "te_pa_bloodshed"))
        # the foundation's taint is the one exposures use (te_pa_exposure_costs)
        self.assertIn("te_pa_taint_found = yes", block("common/scripted_effects/te_pa_trust_effects.txt",
                                                      "te_pa_exposure_costs"))

    def test_secret_strikebreaking_is_rolled_and_exposed(self):
        rolls = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_turn")
        self.assertIn("te_pa_expose_sb = yes", rolls)
        expose = block(WF_EFFECTS, "te_pa_expose_sb")
        for line in ("te_pa_ledger_reveal = { WHICH = sb }", "te_pa_exposure_costs = yes",
                     "te_pa_stand_after_sb_exposed", "set_variable = { name = te_pa_case_end value = te_pa_case_end_value }"):
            self.assertIn(line, expose)
        self.assertIn("te_pa_ledger_verb_of_sb", parse(WF_TRIGGERS))

    def test_a_secret_strikebreaking_builds_no_town_until_exposed(self):
        # Review C 1: the town's lines (65, 66), its modifier and the row's chip all name the firm, so a secret
        # strikebreaking only owes its town, and the exposure (or the next one in the open) pays it.
        do = block(WF_EFFECTS, "te_pa_do_strikebreak")
        secret = do[do.index("te_pa_sb_secret_law = yes"):do.index("else = {")]
        opened = do[do.index("else = {"):do.index("te_pa_strike_harden = yes")]
        self.assertIn("VERB = 61 KNOWN = 0", secret)
        self.assertIn("set_variable = { name = te_pa_sb_town_owed value = 1 }", secret)
        self.assertNotIn("te_pa_town_from_strikebreak", secret)
        self.assertIn("VERB = 61 KNOWN = 1", opened)
        self.assertIn("te_pa_town_from_strikebreak = yes", opened)
        self.assertEqual(do.count("te_pa_town_from_strikebreak = yes"), 1)
        # the exposure builds the owed town, after the line that names the firm
        expose = block(WF_EFFECTS, "te_pa_expose_sb")
        self.assertRegex(expose, r"limit = \{ has_variable = te_pa_sb_town_owed \}\s*te_pa_town_from_strikebreak = yes")
        self.assertLess(expose.index("VERB = 63"), expose.index("te_pa_town_from_strikebreak = yes"))
        self.assertEqual(callers("te_pa_town_from_strikebreak"), {"te_pa_do_strikebreak", "te_pa_expose_sb"})
        # whichever comes first pays the debt, and the town's lines are always in the open
        town = block(WF_EFFECTS, "te_pa_town_from_strikebreak")
        self.assertLess(town.index("te_pa_drop = { VAR = te_pa_sb_town_owed }"), town.index("if = {"))
        self.assertNotIn("KNOWN = 0", block(WF_EFFECTS, "te_pa_town_found"))
        # bloodshed exposes before it halves a harsh town, so the town a secret one owed is halved as an open one's
        blood = block(WF_EFFECTS, "te_pa_bloodshed")
        # (step 3 of the holding requests: each harsh town, through the records' walk)
        self.assertLess(blood.index("te_pa_expose_sb = yes"), blood.index("te_pa_rec_walk = { H = town DO = bloodshed"))
        self.assertIn("te_pa_town_after_bloodshed", block(WF_EFFECTS, "te_pa_rec_do_bloodshed"))
        # a forgotten secret owes nothing, and the clear drops the debt
        self.assertIn("te_pa_sb_secret_open = no", block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act"))
        self.assertIn("te_pa_drop = { VAR = te_pa_sb_town_owed }", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_clear_firm"))

    def test_a_labor_case_has_its_own_verdict(self):
        monthly = block("common/scripted_effects/te_pa_actions_effects.txt", "te_pa_case_monthly")
        self.assertLess(monthly.index("te_pa_labor_case_verdict = yes"), monthly.index("te_pa_case_verdict = yes"))


class PressureTest(unittest.TestCase):
    def test_labor_peace_reads_the_town_and_the_laws(self):
        labor = block(GOALS_VALUES, "te_pa_p_labor_value")
        self.assertIn("add = te_pa_p_labor_harsh", labor)
        self.assertIn("multiply = te_pa_p_labor_factor", labor)
        self.assertLess(labor.index("multiply = te_pa_p_labor_factor"), labor.index("min = 0"))
        factor = block(WF_VALUES, "te_pa_p_labor_factor")
        self.assertIn("te_pa_labor_half_law = yes", factor)
        self.assertLess(factor.index("te_pa_labor_half_law"), factor.index("te_pa_arbitrated"),
                        "arbitration's 0 comes last, so it wins over the half")
        values = parse(WF_VALUES)
        self.assertEqual(float(values["te_pa_p_labor_corporatized"][1]), 0.5)
        self.assertEqual(float(values["te_pa_arb_months"][1]), 24)

    def test_the_harsh_town_rises_with_its_years_and_is_capped(self):
        harsh = block(WF_VALUES, "te_pa_p_labor_harsh")
        # step 3 of the holding requests: the longest-standing harsh town's quarters, the loaded one's with one town
        self.assertIn("te_pa_rec_harsh_q_value", harsh)
        self.assertIn("te_pa_v_town_harsh_q", block("common/script_values/te_pa_rec_values.txt", "te_pa_rec_harsh_q_value"))
        self.assertIn("max = te_pa_p_labor_harsh_max", harsh)


class PetitionTest(unittest.TestCase):
    def test_ask_5_is_a_labor_law_from_the_table(self):
        pick = block("common/scripted_effects/te_pa_politics_effects.txt", "te_pa_pt_pick")
        self.assertIn("set_variable = { name = te_pa_move_ask value = 5 }", pick)
        self.assertIn("set_variable = { name = te_pa_move_law value = var:te_pa_g_labor_best_law }", pick)
        gen_pick = parse(gen.EFFECTS_OUT)["te_pa_gen_labor_law_pick"][1]
        calls = [dict(items(v)) for k, v in walk(gen_pick) if k == "te_pa_gen_labor_pick_open"]
        laws = {law.key: law for law in plan().laws}
        self.assertTrue(calls)
        for call in calls:
            law = laws[call["LAW"]]
            self.assertIn(law.group, cfg.LABOR_LAW_GROUPS)
            self.assertEqual(int(call["N"]), law.index)
        signed = {law.key for law in plan().laws if law.group in cfg.LABOR_LAW_GROUPS and law.row.terms}
        self.assertEqual({c["LAW"] for c in calls}, signed)
        self.assertIn("lawgroup_labour_associations", cfg.LABOR_LAW_GROUPS)
        self.assertLessEqual(set(cfg.LABOR_LAW_GROUPS), set(cfg.LAW_TABLE))

    def test_ask_5_reads_as_a_law_everywhere(self):
        for rel, name in (("common/scripted_triggers/te_pa_politics_triggers.txt", "te_pa_pt_asks_law"),
                          ("common/scripted_triggers/te_pa_politics_triggers.txt", "te_pa_ledger_ask_is_law"),
                          ("common/script_values/te_pa_politics_values.txt", "te_pa_pt_stance_value"),
                          ("common/script_values/te_pa_politics_values.txt", "te_pa_ig_pt_stance")):
            with self.subTest(name=name):
                self.assertRegex(block(rel, name), r"var:te_pa_(pt|l)_ask \?= 5")
        events = text("events/te_pa_politics_events.txt")
        self.assertIn("te_pa.4.d_labor_sides", events)
        self.assertIn("te_pa.4.d_labor", events)

    def test_the_automation_tie_is_one_line_in_the_stance(self):
        row = cfg.LAW_TABLE["lawgroup_automation_policy"]["law_unrestricted_automation"]
        whens = [t for t in row.terms if t.kind == "when"]
        self.assertEqual([t.arg for t in whens], [("automatable_firm", "labor_held")])
        self.assertIn("te_pa_labor_years", cfg.CONDITIONS["labor_held"])
        self.assertEqual(cfg.NUMBERS["labor_held_years"], 5)
        turn = block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act")
        self.assertIn("name = te_pa_labor_years value = te_pa_labor_years_next", turn)
        self.assertIn("te_pa_drop = { VAR = te_pa_labor_years }", turn)


class StrikeEntryTest(unittest.TestCase):
    """Vanilla's Strike entry is read and moved where it runs, never duplicated (§ 9.4, probe 15)."""

    def test_the_feed_reads_the_entry_first(self):
        for name in ("te_pa_strike_harden", "te_pa_strike_ease"):
            body = block(WF_EFFECTS, name)
            self.assertIn("has_journal_entry = je_strike", body)
            self.assertIn("has_variable = strike_timer_var", body)
        self.assertIn("te_pa_strike_harden = yes", block(WF_EFFECTS, "te_pa_do_strikebreak"))
        self.assertIn("te_pa_strike_ease = yes", block(WF_EFFECTS, "te_pa_welfare_paid"))
        values = parse(WF_VALUES)
        self.assertEqual(float(values["te_pa_strike_goal"][1]), 60)

    def test_a_harden_never_lowers_the_timer(self):
        # Review C 3: the entry adds 1 a month and completes on its own trigger, so a general strike under way carries
        # a timer past 60; a harden holds it to 60 only below 60, and an ease has no cap above.
        harder = block(WF_VALUES, "te_pa_strike_timer_harder")
        self.assertRegex(harder, r"if = \{\s*limit = \{ te_pa_strike_timer_now < te_pa_strike_goal \}\s*"
                                 r"max = te_pa_strike_goal\s*\}")
        self.assertEqual(harder.count("max ="), 1)
        self.assertIn("add = te_pa_strike_months", harder)
        easier = block(WF_VALUES, "te_pa_strike_timer_easier")
        self.assertNotIn("max", easier)
        self.assertIn("subtract = te_pa_strike_months", easier)
        self.assertIn("min = 0", easier)
        playtest = (ROOT / PLAYTEST).read_text(encoding="utf-8")
        self.assertIn("timer past 60", playtest)

    def test_no_second_strike(self):
        vanilla_strike = ("industrial_strike_modifier", "mining_strike_modifier", "railway_strike_modifier",
                          "strike_suppression")
        for path in sorted((ROOT / "common").rglob("te_pa_*.txt")):
            # the law pledges' journal entries are the one entry the system adds (te_pa_pledge_je_effects.txt)
            body = "\n".join(line.split("#", 1)[0] for line in path.read_text(encoding="utf-8-sig").splitlines())
            body = body.replace("add_journal_entry = { type = je_te_pa_pledge_$N$ }", "")
            with self.subTest(file=path.name):
                self.assertNotIn("add_journal_entry", body)
                for name in vanilla_strike:
                    self.assertNotRegex(body, rf"add_modifier = \{{ name = {name}\b|add_modifier = {name}\b")


class ActionsTest(unittest.TestCase):
    ACTIONS = {"troops": "te_pa_troops_cost", "arbitrate": "te_pa_arb_cost", "break_town": "te_pa_sa_cost"}

    @classmethod
    def setUpClass(cls):
        cls.sguis = parse(SGUIS)
        cls.gui = pa_gui(ROOT)

    def test_each_action_has_its_gui_test_and_cost(self):
        for action, cost in self.ACTIONS.items():
            name = f"te_pa_sa_{action}_sgui"
            with self.subTest(action=action):
                body = dict(items(self.sguis[name][1]))
                self.assertEqual(dict(items(body["is_valid"])), {f"te_pa_sa_can_{action}_row": "yes"})
                self.assertEqual(dict(items(body["ai_is_valid"])), {"always": "no"})
                self.assertEqual([k for k in keys(body["effect"]) if k in self.ACTIONS.values()], [cost])
                self.assertIn(f"GetScriptedGui('{name}')", self.gui)

    def test_the_buttons_act_on_the_firm(self):
        # the second pass (Task W2): Send Troops and Arbitrate act on the firm's workers at its seat, so they sit in
        # the firm's own group on its page; Break the Town on the company town's card
        firm = _type_body_of(self.gui, "te_pa_page_firm")
        for action in ("troops", "arbitrate"):
            self.assertIn(f"GetScriptedGui('te_pa_sa_{action}_sgui')", firm)
        self.assertIn("GetScriptedGui('te_pa_sa_break_town_sgui')", _type_body_of(self.gui, "te_pa_card_town"))

    def test_an_ai_government_acts_by_who_governs(self):
        ai = block(WF_EFFECTS, "te_pa_wf_ai_quarter")
        self.assertIn("is_ai = yes", ai)
        for call in ("te_pa_sa_break_town = yes", "te_pa_sa_troops = yes", "te_pa_sa_arbitrate = yes"):
            self.assertIn(call, ai)
        self.assertIn("te_pa_wf_ai_quarter = yes", block("common/scripted_effects/te_pa_core_effects.txt",
                                                         "te_pa_quarter"))

    def test_the_ai_target_is_its_branches(self):
        # Review C 6: a firm the target picks must be one a branch acts on, and only an acting branch spends the
        # quarter, so a firm no branch takes can't stall the rest.
        branches = ["te_pa_wf_ai_breaks", "te_pa_wf_ai_troops", "te_pa_wf_ai_arbitrates"]
        triggers = parse(WF_TRIGGERS)
        target = dict(items(triggers["te_pa_wf_ai_target"][1]))
        self.assertEqual([k for k, _ in items(target["OR"])], branches)
        body = block(WF_EFFECTS, "te_pa_wf_ai_quarter")
        chain = body[body.index("scope:te_pa_home = {"):]
        found = re.findall(r"scope:te_pa_act_firm = \{ (te_pa_wf_ai_\w+) = yes \} \}\s*"
                           r"set_variable = \{ name = te_pa_wf_ai_done value = 1 \}", chain)
        self.assertEqual(found, branches)
        self.assertEqual(body.count("name = te_pa_wf_ai_done value = 1"), 3)
        self.assertIn("te_pa_holds_harsh_town = yes", block(WF_TRIGGERS, "te_pa_wf_ai_breaks"))
        self.assertIn("te_pa_sa_can_troops = yes", block(WF_TRIGGERS, "te_pa_wf_ai_troops"))
        self.assertIn("te_pa_sa_can_arbitrate = yes", block(WF_TRIGGERS, "te_pa_wf_ai_arbitrates"))


class LedgerAndChecksTest(unittest.TestCase):
    def test_the_codes_sit_in_task_6s_block(self):
        verbs = {int(v) for v in re.findall(r"\bVERB = (\d+)", text(WF_EFFECTS))}
        # the privileges' company-town line (te_pa_pv_lcd_soften's body, 582) is written into the town's quarter
        verbs -= set(range(480, 600))
        self.assertTrue(verbs)
        self.assertLessEqual(verbs, set(range(60, 80)))
        custom = text(CUSTOM_LOC)
        for verb in sorted(verbs):
            with self.subTest(verb=verb):
                self.assertIn(f"localization_key = te_pa_ledger_verb_{verb}", custom)

    def test_the_self_checks_have_their_rows(self):
        playtest = (ROOT / PLAYTEST).read_text(encoding="utf-8")
        # (probe 12's read sits in the state month, te_pa_wf_state_monthly)
        debug = text("common/scripted_effects/te_pa_debug_effects.txt") + text(WF_EFFECTS)
        for name, row in (("state_throughput_reach", "| `state_throughput_reach` (probe 12)"),
                          ("strike_read", "| `strike_read` (probe 15)")):
            with self.subTest(check=name):
                self.assertIn(row, playtest)
                self.assertIn(f"TE_SELF_CHECK OK {name}", debug)
                self.assertIn(f"TE_SELF_CHECK BROKEN {name}", debug)


if __name__ == "__main__":
    unittest.main()
