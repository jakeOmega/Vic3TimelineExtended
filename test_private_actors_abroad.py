"""Private Actors, concessions abroad (docs/systems/mod_systems/private_actors.md § Abroad; plan Task 9).

What is pinned here:

- the opening cost follows every soft cap of § 7.1 (doubled three ways, halved two) and is spent through
  te_pa_spend_funds, as is every pound the chain spends; nothing here writes te_pa_funds;
- at most two concessions a state: two slots, a site needs a free one, the open fills the first free;
- the concession's and the trading post's modifiers are applied only from the state pulse (the generated applies,
  called only from te_pa_cn_state_monthly, called only from te_pa_state_monthly with the rule on), every type has both,
  and the teardown removes both families;
- te_pa_concession_states is rebuilt from the states when it is missing, and cleared by the teardown;
- the goals read real values: Security of Its Assets Abroad its concessions' Trouble, Dominance a rival abroad;
- Task 7's te_pa_rival_firm counts a concession rival, Task 8's retrenchment hook is filled, Let it fail scales the
  concessions;
- the expulsion is a countdown of its own whose variables clear before its end event fires, and its event checks the rule;
- the ledger's codes sit in Task 9's block, every self-check has its play-test row;
- the Map Room's Concessions map is registered as the Map Room expects (selector, gate, group, paint, hover, colors);
- the Abroad section's layout: its lists, its rows, the Expel button for the own country only.

Run: .venv/bin/python -m pytest test_private_actors_abroad.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_private_actors as gen  # noqa: E402

EFFECTS = "common/scripted_effects/te_pa_abroad_effects.txt"
TRIGGERS = "common/scripted_triggers/te_pa_abroad_triggers.txt"
VALUES = "common/script_values/te_pa_abroad_values.txt"
EVENTS = "events/te_pa_abroad_events.txt"
GUI = "gui/te_pa_widgets.gui"
PLAYTEST = "docs/testing/private-actors-playtest.md"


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


def te_pa(folder: str) -> dict:
    out = {}
    for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
        out.update(parse(path.relative_to(ROOT)))
    return out


def block(source: str, name: str) -> str:
    """The text of a top-level block, from its name to its closing brace."""
    m = re.search(r"^" + re.escape(name) + r"\s*=\s*\{", source, re.M)
    assert m, name
    depth, i = 0, m.end() - 1
    while True:
        if source[i] == "{":
            depth += 1
        elif source[i] == "}":
            depth -= 1
            if depth == 0:
                return source[m.start():i + 1]
        i += 1


def gui_type(source: str, name: str) -> str:
    """A .gui type's body (\ttype <name> = <base> {), from its line to its closing brace."""
    m = re.search(r"^\ttype " + re.escape(name) + r" = [\w]+ \{", source, re.M)
    assert m, name
    depth, i = 0, m.end() - 1
    while True:
        if source[i] == "{":
            depth += 1
        elif source[i] == "}":
            depth -= 1
            if depth == 0:
                return source[m.start():i + 1]
        i += 1


def callers(effects: dict, name: str) -> set:
    return {top for top, (_op, body) in effects.items() if any(k == name for k, _ in walk(body))}


class OpeningTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parse(VALUES)
        cls.effects = te_pa("common/scripted_effects")

    def test_the_cost_follows_every_soft_cap(self):
        body = block(text(VALUES), "te_pa_cn_site_factor")
        doubled = re.findall(r"multiply = te_pa_cn_cap_double", body)
        halved = re.findall(r"multiply = te_pa_cn_cap_half", body)
        self.assertEqual((len(doubled), len(halved)), (3, 2))
        # doubled: no interest tier in the region, a host of equal or higher rank, a host on poor terms
        self.assertIn("has_strategic_region_interest_tier", body)
        self.assertIn("strategic_region = prev.region", body)
        self.assertIn("country_rank >= scope:te_pa_home.country_rank", body)
        self.assertIn("scope:te_pa_home.relations:this <= relations_threshold:poor", body)
        # halved: an unrecognized host, a subject or power-bloc partner of the home
        self.assertIn("is_country_type = unrecognized", body)
        self.assertIn("is_subject_of = scope:te_pa_home", body)
        self.assertIn("is_in_same_power_bloc = scope:te_pa_home", body)
        self.assertEqual(self.values["te_pa_cn_cap_double"][1], "2")
        self.assertEqual(self.values["te_pa_cn_cap_half"][1], "0.5")
        cost = block(text(VALUES), "te_pa_cn_open_cost_value")
        self.assertIn("value = te_pa_cn_open_base", cost)
        self.assertIn("scope:te_pa_cn_pick = { multiply = te_pa_cn_site_factor }", cost)
        # the search takes the cheapest site it reaches
        self.assertIn("divide = te_pa_cn_site_factor", block(text(VALUES), "te_pa_cn_site_order"))

    def test_the_cost_is_spent_through_the_one_spender(self):
        body = block(text(EFFECTS), "te_pa_do_open_concession")
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_cn_open_cost_value }", body)
        self.assertLess(body.index("te_pa_spend_funds"), body.index("te_pa_cn_open = yes"))
        self.assertIn("var:te_pa_spent ?= 1", body)
        # with funds to spare
        self.assertIn("te_pa_v_funds >= te_pa_cn_open_need_value", body)

    def test_every_pound_goes_through_te_pa_spend_funds(self):
        source = text(EFFECTS)
        spends = re.findall(r"te_pa_spend_funds = \{ AMOUNT = (\S+) \}", source)
        self.assertEqual(sorted(set(spends)), ["te_pa_cn_bribe_cost_value", "te_pa_cn_force_cost_value",
                                               "te_pa_cn_open_cost_value", "te_pa_cn_upkeep_value"])
        for _top, (_op, body) in parse(EFFECTS).items():
            for key, value in walk(body):
                if key in ("set_variable", "change_variable") and isinstance(value, (dict, list)):
                    self.assertNotEqual(dict(items(value)).get("name"), "te_pa_funds")
        self.assertNotIn("add_investment_pool", source)
        self.assertNotIn("add_treasury", source)

    def test_the_verb_is_opportunistic_for_the_two_goals(self):
        act = block(text("common/scripted_effects/te_pa_trust_effects.txt"), "te_pa_act")
        self.assertRegex(act, r"limit = \{ te_pa_can_open_concession = yes \}\s*te_pa_do_open_concession = yes")
        trigger = block(text(TRIGGERS), "te_pa_can_open_concession")
        for needed in ("var:te_pa_goal ?= 1", "var:te_pa_goal ?= 5", "te_pa_v_cn_n < te_pa_cn_max_firm",
                       "te_pa_retrenching = no", "te_pa_v_funds >= te_pa_cn_spare_value"):
            self.assertIn(needed, trigger)

    def test_the_search_is_bounded(self):
        # the regions where the home holds an interest, and the states bordering it: never every state or country
        body = block(text(EFFECTS), "te_pa_cn_search_sites")
        self.assertIn("every_scope_held_interest_marker", body)
        self.assertIn("every_neighbouring_state", body)
        self.assertNotRegex(body, r"\bevery_(state|country)\b")
        generated = block(text(gen.EFFECTS_OUT), "te_pa_gen_cn_search")
        self.assertGreater(generated.count("te_pa_cn_search_sites = { MAIN = building_"), 300)
        self.assertEqual(callers(self.effects | parse(gen.EFFECTS_OUT), "te_pa_gen_cn_search"),
                         {"te_pa_do_open_concession"})


class SlotsTest(unittest.TestCase):
    def test_at_most_two_a_state(self):
        script = "".join(text(p) for p in (EFFECTS, TRIGGERS, VALUES))
        self.assertEqual(set(re.findall(r"te_pa_c(\d)_", script)) - {"$"}, {"1", "2"})
        self.assertNotRegex(script, r"te_pa_c[3-9]_")
        self.assertIn("te_pa_cn_free_slot = yes", block(text(TRIGGERS), "te_pa_cn_site_ok"))
        free = block(text(TRIGGERS), "te_pa_cn_free_slot")
        self.assertIn("NOT = { has_variable = te_pa_c1_str }", free)
        self.assertIn("NOT = { has_variable = te_pa_c2_str }", free)
        opened = block(text(EFFECTS), "te_pa_cn_open")
        self.assertRegex(opened, r"NOT = \{ has_variable = te_pa_c1_str \} \}\s*te_pa_cn_write_new = \{ N = 1 \}")
        self.assertRegex(opened, r"else = \{\s*te_pa_cn_write_new = \{ N = 2 \}")

    def test_the_plans_storage(self):
        new = block(text(EFFECTS), "te_pa_cn_write_new")
        for field in ("firm", "home", "protector", "str", "trouble"):
            self.assertIn(f"name = te_pa_c$N$_{field} ", new)
        # probe 3's fallback identity is stored beside the scope
        self.assertIn("name = te_pa_c$N$_type ", new)
        slot_of = block(text(TRIGGERS), "te_pa_cn_slot_of")
        self.assertIn("var:te_pa_c$N$_firm ?= scope:te_pa_cn_firm", slot_of)
        self.assertIn("var:te_pa_c$N$_home ?= scope:te_pa_home", slot_of)

    def test_the_index_is_rebuilt_when_missing_and_cleared_by_the_teardown(self):
        check = block(text(EFFECTS), "te_pa_cn_index_check")
        self.assertIn("NOT = { has_global_variable_list = te_pa_concession_states }", check)
        self.assertIn("every_state", check)
        self.assertIn("add_to_global_variable_list = { name = te_pa_concession_states target = this }", check)
        self.assertIn("te_pa_cn_index_check = yes", block(text(EFFECTS), "te_pa_abroad_firm_quarter"))
        teardown = block(text(EFFECTS), "te_pa_abroad_teardown")
        self.assertIn("clear_global_variable_list = te_pa_concession_states", teardown)
        self.assertIn("te_pa_abroad_teardown = yes",
                      block(text("common/scripted_effects/te_pa_core_effects.txt"), "te_pa_teardown"))
        # the open adds to it, the state pulse takes an empty state out
        self.assertIn("add_to_global_variable_list = { name = te_pa_concession_states target = this }",
                      block(text(EFFECTS), "te_pa_cn_open"))
        self.assertIn("remove_list_global_variable = { name = te_pa_concession_states target = this }",
                      block(text(EFFECTS), "te_pa_cn_state_monthly"))


class ModifierTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modifiers = parse(gen.STATIC_MODIFIERS_OUT)
        cls.generated = parse(gen.EFFECTS_OUT)
        cls.effects = te_pa("common/scripted_effects")
        cls.sectors = gen.build_plan(gen.load_state()).sectors

    def test_every_type_has_its_pair(self):
        tp = gen.cfg.NUMBERS["concession_throughput"]
        for s in self.sectors:
            with self.subTest(company=s.company):
                fields = {k: v for k, v in items(self.modifiers[gen.CONCESSION_PREFIX + s.company][1]) if k != "icon"}
                self.assertEqual(set(fields), {f"{b}_throughput_add" for b in s.buildings})
                self.assertTrue(all(float(v) == tp for v in fields.values()))
                post = {k: v for k, v in items(self.modifiers[gen.POST_PREFIX + s.company][1]) if k != "icon"}
                self.assertEqual(post, {"state_colony_growth_speed_mult": str(gen.cfg.NUMBERS["post_colony_growth"])})

    def test_applied_only_from_the_state_pulse(self):
        adds = {}
        for top, (_op, body) in {**self.effects, **self.generated}.items():
            for key, value in walk(body):
                if key == "add_modifier" and isinstance(value, (dict, list)):
                    name = dict(items(value)).get("name", "")
                    if name.startswith((gen.CONCESSION_PREFIX, gen.POST_PREFIX)):
                        adds.setdefault(top, set()).add(name)
        self.assertEqual(set(adds), {"te_pa_gen_cn_apply", "te_pa_gen_post_apply"})
        everything = {**self.effects, **self.generated}
        self.assertEqual(callers(everything, "te_pa_gen_cn_apply"), {"te_pa_cn_state_monthly"})
        self.assertEqual(callers(everything, "te_pa_gen_post_apply"), {"te_pa_cn_state_monthly"})
        self.assertEqual(callers(everything, "te_pa_cn_state_monthly"), {"te_pa_state_monthly"})
        pulse = block(text("common/scripted_effects/te_pa_trust_effects.txt"), "te_pa_state_monthly")
        self.assertRegex(pulse, r"limit = \{ te_pa_on = yes \}\s*te_pa_cn_state_monthly = yes")
        # slot 2 before slot 1, so one type's two slots share one modifier at the sum
        monthly = block(text(EFFECTS), "te_pa_cn_state_monthly")
        self.assertLess(monthly.index("te_pa_gen_cn_apply = { N = 2 }"), monthly.index("te_pa_gen_cn_apply = { N = 1 }"))
        self.assertIn("set_variable = { name = te_pa_st_cn_mult2 value = 0 }", monthly)

    def test_removed_by_the_teardown(self):
        removed = set()
        for name in ("te_pa_gen_cn_remove_all", "te_pa_gen_post_remove_all"):
            removed |= {v for k, v in walk(self.generated[name][1]) if k == "remove_modifier"}
        family = {n for n in self.modifiers if n.startswith((gen.CONCESSION_PREFIX, gen.POST_PREFIX))}
        self.assertEqual(removed, family)
        teardown = block(text(EFFECTS), "te_pa_abroad_teardown")
        self.assertIn("te_pa_gen_cn_remove_all = yes", teardown)
        self.assertIn("te_pa_gen_post_remove_all = yes", teardown)

    def test_their_names_name_the_firm(self):
        loc = text(gen.LOC_OUT)
        for s in self.sectors[:40]:
            self.assertIn(f' {gen.CONCESSION_PREFIX}{s.company}:0 "${s.company}$ $te_pa_holding_concession$"', loc)
            self.assertIn(f' {gen.POST_PREFIX}{s.company}:0 "${s.company}$ $te_pa_post_word$"', loc)


class GoalsTest(unittest.TestCase):
    def test_security_abroad_reads_the_concessions_trouble(self):
        goals = text("common/script_values/te_pa_goals_values.txt")
        body = block(goals, "te_pa_p_abroad_value")
        self.assertIn("value = te_pa_v_cn_press", body)
        press = block(text(VALUES), "te_pa_cn_press_value")
        self.assertIn("multiply = te_pa_v_cn_w_trouble", press)
        self.assertIn("te_pa_cn_tally_press", block(text(EFFECTS), "te_pa_cn_tally"))

    def test_dominance_reads_a_rival_abroad(self):
        goals = text("common/script_values/te_pa_goals_values.txt")
        self.assertIn("add = te_pa_p_dom_rival", block(goals, "te_pa_p_dominance_value"))
        self.assertIn("te_pa_v_cn_rivals > 0", block(goals, "te_pa_p_dom_rival"))
        reasons = text("common/scripted_effects/te_pa_goals_effects.txt")
        self.assertIn("name = te_pa_reason value = 52", reasons)

    def test_the_answers_are_goal_3s_list(self):
        act = block(text("common/scripted_effects/te_pa_trust_effects.txt"), "te_pa_act")
        self.assertRegex(act, r"var:te_pa_goal \?= 3 \}\s*te_pa_act_abroad = yes")
        lst = block(text(EFFECTS), "te_pa_act_abroad")
        self.assertLess(lst.index("te_pa_can_hire_force"), lst.index("te_pa_can_bribe"))
        # a forceful executive hires force first; a pacifist never does
        force = block(text(TRIGGERS), "te_pa_can_hire_force")
        self.assertIn("te_pa_v_force >= te_pa_cn_force_never", force)
        self.assertIn("te_pa_v_force >= te_pa_cn_force_first", force)

    def test_a_bribe_is_secret_and_the_hosts_counterintelligence_exposes_it(self):
        body = block(text(EFFECTS), "te_pa_do_bribe")
        self.assertIn("chance = te_pa_spy_expose_value", body)
        self.assertIn("te_pa_cn_worst_log = { VERB = 126 KNOWN = 0 }", body)
        exposed = block(text(EFFECTS), "te_pa_cn_bribe_exposed")
        self.assertIn("te_pa_exposure_costs = yes", exposed)
        self.assertIn("te_pa_cn_bribe_stand_host", exposed)
        self.assertIn("te_pa_cn_reveal_in = yes", exposed)

    def test_hired_force_can_make_an_incident(self):
        body = block(text(EFFECTS), "te_pa_cn_incident")
        self.assertIn("create_incident", body)
        self.assertIn("country = scope:te_pa_cn_host", body)
        self.assertIn("chance = te_pa_cn_incident_chance", block(text(EFFECTS), "te_pa_do_hire_force"))


class TiesTest(unittest.TestCase):
    def test_the_rival_trigger_counts_a_concession_rival(self):
        body = block(text("common/scripted_triggers/te_pa_tech_triggers.txt"), "te_pa_rival_firm")
        self.assertIn("is_target_in_variable_list = { name = te_pa_cn_rival_firms target = scope:te_pa_firm }", body)
        self.assertIn("add_to_variable_list = { name = te_pa_cn_rival_firms", block(text(EFFECTS), "te_pa_cn_rivalry"))

    def test_retrenchment_cuts_the_weakest_concession(self):
        trigger = block(text("common/scripted_triggers/te_pa_relief_triggers.txt"), "te_pa_retrench_has_concession")
        self.assertNotIn("always = no", trigger)
        self.assertIn("te_pa_v_cn_paid_n > 0", trigger)
        effect = block(text("common/scripted_effects/te_pa_relief_effects.txt"), "te_pa_retrench_concession")
        self.assertIn("te_pa_cn_cut_weakest = yes", effect)
        upkeep = block(text(VALUES), "te_pa_cn_upkeep_value")
        self.assertIn("te_pa_retrench_cuts = { STAGE = te_pa_retrench_concession }", upkeep)
        self.assertIn("te_pa_cn_scale = { KEEP = $KEEP$ }",
                      block(text("common/scripted_effects/te_pa_relief_effects.txt"), "te_pa_holdings_scale"))

    def test_decolonization_closes_or_troubles_them(self):
        events = text("events/decolonization_events.txt")
        self.assertIn("te_pa_cn_nationalize = { HOW = close }", events)
        self.assertIn("te_pa_cn_nationalize = { HOW = trouble }", events)
        for how in ("close", "trouble"):
            self.assertIn(f"te_pa_cn_nationalize_{how} = {{", text(EFFECTS))

    def test_investment_rights_speed_it(self):
        self.assertIn("te_pa_cn_rights = yes", block(text(VALUES), "te_pa_cn_growth_value"))
        self.assertIn("has_type = foreign_investment_rights", block(text(TRIGGERS), "te_pa_cn_rights"))

    def test_the_funds_join_the_accrual(self):
        core = text("common/script_values/te_pa_core_values.txt")
        self.assertIn("multiply = te_pa_cn_funds_factor", block(core, "te_pa_funds_year"))

    def test_involvement_each_quarter(self):
        body = block(text(EFFECTS), "te_pa_cn_involve")
        self.assertIn("add_involvement = {", body)
        self.assertIn("strategic_region = scope:te_pa_cn_region", body)
        # the home's add, between probe 1's arm and its read (Task 10's protector branch comes first, unread)
        arm = body.index("te_pa_debug_inv_arm")
        home_add = body.index("add_involvement", arm)
        self.assertLess(home_add, body.index("te_pa_debug_inv_read"))
        self.assertLess(body.index("scope:te_pa_home = {", arm), home_add)
        # Task 10: under a protector's flag the protector takes it (§ 7.5)
        self.assertLess(body.index("var:te_pa_cn_w_prot = {"), arm)


class ExpelTest(unittest.TestCase):
    def test_its_variables_clear_before_its_event(self):
        body = block(text(EFFECTS), "te_pa_ex_end")
        self.assertLess(body.index("te_pa_ex_clear = yes"), body.index("trigger_event = { id = te_pa.120"))
        self.assertIn("te_pa_ex_ai_answer = yes", body)

    def test_the_event_checks_the_rule_and_has_a_default(self):
        event = block(text(EVENTS), "te_pa.120")
        self.assertIn("te_pa_on = yes", event)
        self.assertEqual(event.count("default_option = yes"), 1)
        self.assertIn("te_pa_ex_expel = yes", event)
        self.assertIn("te_pa_ex_relent = yes", event)
        self.assertIn("event_image", event)

    def test_expelling_costs_relations_and_one_at_a_time(self):
        self.assertIn("change_relations = { country = scope:te_pa_ex_ev_home value = te_pa_pr_ex_relations_value }",
                      block(text(EFFECTS), "te_pa_ex_expel"))
        # Task 10: te_pa_ex_relations, halved within a year of an exposure of the firm's campaign money (§ 8.6)
        rel = block(text("common/script_values/te_pa_protect_values.txt"), "te_pa_pr_ex_relations_value")
        self.assertIn("value = te_pa_ex_relations", rel)
        self.assertIn("multiply = te_pa_pr_cm_expel_share", rel)
        slot = block(text(TRIGGERS), "te_pa_ex_slot_open")
        self.assertIn("NOT = { has_variable = te_pa_ex_months }", slot)
        self.assertIn("te_pa_wait_over = { VAR = te_pa_ex_again }", slot)
        self.assertIn("is_ai = yes", block(text(EFFECTS), "te_pa_ex_ai_quarter"))


class LedgerAndChecksTest(unittest.TestCase):
    def test_the_codes_sit_in_task_9s_block(self):
        codes = {int(c) for c in re.findall(r"VERB = (\d+)", text(EFFECTS))}
        self.assertTrue(codes)
        self.assertTrue(all(120 <= c <= 139 for c in codes), sorted(codes))

    def test_every_self_check_has_its_row(self):
        names = set(re.findall(r"TE_SELF_CHECK (?:OK|BROKEN) (\w+)", text(EFFECTS)))
        self.assertEqual(names, {"state_holds_company", "state_holds_company_gone", "involvement_added"})
        rows = text(PLAYTEST)
        for name in ("state_holds_company", "involvement_added"):
            self.assertRegex(rows, r"\| `" + name + r"`")


class MapTest(unittest.TestCase):
    SEL = 92

    def test_the_pick(self):
        sys.path.insert(0, str(ROOT / "scripts" / "generators"))
        import gen_journal_map_picks as picks
        row = next(m for m in picks.MAPS if m["key"] == "concessions")
        self.assertEqual((row["sel"], row["gate"]), (self.SEL, "te_pa_on = yes"))
        self.assertTrue(any("concessions" in r for g in picks.GROUPS for r in g["rows"]))
        sguis = text("common/scripted_guis/te_journal_map_picks_generated.txt")
        self.assertIn("te_jmap_pick_concessions_sgui", sguis)

    def test_the_paint_and_the_hover(self):
        room = text("common/journal_entries/te_journal_maps.txt")
        color = block(room, "je_te_map_room")
        colors = re.findall(r"te_jmap_selector = 92\s*(?:te_jmap_pa_(\w+) = yes)?\s*\}\s*value = \"(\w+)\"", color)
        self.assertEqual(colors, [("ours", "te_jmap_pa_ours"), ("foreign", "te_jmap_pa_foreign"),
                                  ("other", "te_jmap_pa_other"), ("home", "te_jmap_pa_home"), ("", "te_jmap_none")])
        hovers = re.findall(r"custom_tooltip_no_bullet = (te_jmap_tt_pa_\w+)", color)
        self.assertEqual(hovers[-1], "te_jmap_tt_pa_none")
        self.assertEqual(len(hovers), 8)
        named = text("common/named_colors/te_journal_map_colors.txt")
        loc = "".join(text(p.relative_to(ROOT)) for p in (ROOT / "localization" / "english").glob("*.yml"))
        for c in ("ours", "foreign", "other", "home"):
            self.assertRegex(named, rf"te_jmap_pa_{c} = hsv360")
        for key in set(hovers) | {"te_jmap_pick_concessions", "te_jmap_pick_concessions_desc"}:
            self.assertIn(f" {key}:", loc)
        triggers = text("common/scripted_triggers/te_journal_map_triggers.txt")
        for name in ("te_jmap_pa_ours", "te_jmap_pa_foreign", "te_jmap_pa_other", "te_jmap_pa_home"):
            self.assertIn(f"{name} = {{", triggers)

    def test_the_home_marks_lapse_by_themselves(self):
        body = block(text(EFFECTS), "te_pa_cn_map_marks")
        self.assertEqual(body.count("days = te_pa_cn_mark_days"), 2)
        self.assertIn("te_pa_cn_map_marks = yes", block(text(EFFECTS), "te_pa_abroad_firm_quarter"))


class AbroadSectionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gui = text(GUI)

    def test_its_lists_and_rows(self):
        panel = gui_type(self.gui, "te_pa_abroad_panel")
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_pa_ab_here')]\"", panel)
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_pa_ab_out')]\"", panel)
        self.assertLess(panel.index("te_pa_ab_here_sub"), panel.index("te_pa_ab_out_sub"))
        self.assertIn('text = "te_pa_ab_here_row"', panel)
        self.assertIn('text = "te_pa_ab_out_row"', panel)
        self.assertIn('text = "te_pa_ab_bribes"', panel)
        # the Expel button for the own country only, not an observer, rooted on the player
        # Task 10's Inquire beside it (§ 8.6), under the same guard
        self.assertRegex(panel, r"using = te_own_country_only\s*size = \{ 480 26 \}\s*te_pa_ab_inquire_button = \{"
                                r"[^}]*\}\s*te_pa_ab_expel_button")
        button = gui_type(self.gui, "te_pa_ab_expel_button")
        self.assertIn("GetScriptedGui('te_pa_ab_expel_sgui')", button)
        self.assertIn("AddScope( 'te_pa_ab_row', ScriptContainer.MakeScope )", button)
        self.assertIn("GetPlayer.MakeScope", button)

    def test_a_bribes_author_shows_nowhere(self):
        row = block(text(EFFECTS), "te_pa_ab_row_make")
        self.assertNotIn("bribe", row)
        loc = text("localization/english/te_miscellaneous_l_english.yml")
        self.assertIn("author unknown", re.search(r' te_pa_ab_bribes:0 "(.*)"', loc).group(1))

    def test_the_rows_are_rebuilt_each_quarter(self):
        quarter = block(text("common/scripted_effects/te_pa_core_effects.txt"), "te_pa_quarter")
        self.assertIn("te_pa_ab_refresh = yes", quarter)
        self.assertIn("te_pa_ab_clear = yes", block(text(EFFECTS), "te_pa_ab_refresh"))

    def test_the_holdings_chip_and_line(self):
        self.assertIn("te_pa_chip_concession_tt", gui_type(self.gui, "te_pa_holding_chips"))
        self.assertIn("te_pa_det_concession", self.gui)
        sync = block(text("common/scripted_effects/te_pa_core_effects.txt"), "te_pa_row_sync")
        for field in ("te_pa_r_cn_n", "te_pa_r_cn_top", "te_pa_r_cn_trouble", "te_pa_r_cn_worst"):
            self.assertIn(f"TO = {field} }}", sync)
        count = block(text("common/script_values/te_pa_core_values.txt"), "te_pa_row_holdings_count")
        self.assertIn("te_pa_r_cn_n", count)

    def test_the_help_page(self):
        body = gui_type(self.gui, "te_private_actors_help_body")
        self.assertLess(body.index("te_pa_how_abroad"), body.index("te_pa_how_rule"))


if __name__ == "__main__":
    unittest.main()
