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
- the Abroad section's layout: its lists, its rows, the Expel button for the own country only;
- review D's fixes (ReviewDTest): a concession kept quietly is out of everything its home reads, an answer and an
  Abroad row's buttons read the slot again, the index is rebuilt before an opening writes it, an expulsion ends with
  the host's hold on the state, its figure is staged for the tooltip, and it is a move abroad others see.

Run: .venv/bin/python -m pytest test_private_actors_abroad.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_private_actors as gen  # noqa: E402

EFFECTS = "common/scripted_effects/te_pa_abroad_effects.txt"
TRIGGERS = "common/scripted_triggers/te_pa_abroad_triggers.txt"
VALUES = "common/script_values/te_pa_abroad_values.txt"
EVENTS = "events/te_pa_abroad_events.txt"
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


def tops(source: str) -> dict:
    """{name: its text} for every top-level `name = …` of a file, in one pass (a number's text is empty). Braces in
    comments and strings are not counted: they are masked, the text kept."""
    masked = re.sub(r'"[^"\n]*"|#[^\n]*', lambda m: " " * len(m.group(0)), source)
    out, depth, start, name = {}, 0, 0, None
    for m in re.finditer(r"^(\w+) = |[{}]", masked, re.M):
        if m.group(1) and depth == 0:
            name, start = m.group(1), m.start()
            if masked[m.end()] != "{":
                out[name] = ""
        elif m.group(0) == "{":
            depth += 1
        elif m.group(0) == "}":
            depth -= 1
            if depth == 0 and name:
                out[name] = source[start:m.end()]
    return out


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
        # the search takes the cheapest site it reaches within a tier (second pass § 6.5's preference ranks the tiers
        # first: test_private_actors_site.py)
        self.assertIn("divide = te_pa_cn_site_factor", block(text(VALUES), "te_pa_cn_site_order"))

    def test_the_cost_is_spent_through_the_one_spender(self):
        body = block(text(EFFECTS), "te_pa_do_open_concession")
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_cn_open_cost_value USE = abroad }", body)
        self.assertLess(body.index("te_pa_spend_funds"), body.index("te_pa_cn_open = yes"))
        self.assertIn("var:te_pa_spent ?= 1", body)
        # with funds to spare
        self.assertIn("te_pa_v_funds >= te_pa_cn_open_need_value", body)

    def test_every_pound_goes_through_te_pa_spend_funds(self):
        source = text(EFFECTS)
        spends = re.findall(r"te_pa_spend_funds = \{ AMOUNT = (\S+) USE = \w+ \}", source)
        self.assertEqual(sorted(set(spends)), ["te_pa_cn_bribe_cost_value", "te_pa_cn_force_cost_value",
                                               "te_pa_cn_open_cost_value"])
        # second pass § 6.3: the concession's upkeep and points are spent by its strength step, on its firm
        step = block(text("common/scripted_effects/te_pa_strength_effects.txt"), "te_pa_cn_strength_step")
        self.assertIn("set_variable = { name = te_pa_c$N$_upk value = te_pa_cn_upkeep_value }", step)
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_v_st_amt USE = upkeep }", step)
        for _top, (_op, body) in parse(EFFECTS).items():
            for key, value in walk(body):
                if key in ("set_variable", "change_variable") and isinstance(value, (dict, list)):
                    self.assertNotEqual(dict(items(value)).get("name"), "te_pa_funds")
        self.assertNotIn("add_investment_pool", source)
        self.assertNotIn("add_treasury", source)

    def test_the_verb_is_opportunistic_for_the_two_goals(self):
        act = block(text("common/scripted_effects/te_pa_trust_effects.txt"), "te_pa_act")
        self.assertRegex(act, r"limit = \{ te_pa_can_open_concession = yes \}\s*te_pa_do_open_concession = yes")
        # second pass § 6.3: its conditions but money in its twin (te_pa_note_short), the money in the trigger
        trigger = (block(text(TRIGGERS), "te_pa_can_open_concession_but_money") + block(text(TRIGGERS), "te_pa_can_open_concession")
                   + block(text(TRIGGERS), "te_pa_cn_may_look"))
        self.assertIn("te_pa_cn_may_look = yes", block(text(TRIGGERS), "te_pa_can_open_concession_but_money"))
        for needed in ("var:te_pa_goal ?= 1", "var:te_pa_goal ?= 5", "te_pa_v_cn_based_n < te_pa_cn_max_firm",
                       "te_pa_retrenching = no", "te_pa_v_funds >= te_pa_cn_spare_value"):
            self.assertIn(needed, trigger)

    def test_the_search_is_bounded(self):
        # the regions where the home holds an interest, and the states bordering it: never every state or country
        body = block(text(EFFECTS), "te_pa_cn_search_sites")
        self.assertIn("every_scope_held_interest_marker", body)
        self.assertIn("every_neighbouring_state", body)
        self.assertNotRegex(body, r"\bevery_(state|country)\b")
        # second pass § 6.5: every candidate a walk reaches is weighed by its legal basis before it is priced: the home's
        # two walks, and the firm's own regional headquarters (a few states; their marks rank the site, Task C2)
        self.assertEqual(body.count("te_pa_cn_site_weigh = yes"), 3)
        self.assertEqual(len(re.findall(r"scope:te_pa_cn_firm = \{\s*every_scope_regional_hqs = \{", body)), 2)
        self.assertNotIn("te_pa_cn_site_order", body)
        self.assertIn("set_variable = { name = te_pa_cn_try value = te_pa_cn_site_order }", block(text(EFFECTS), "te_pa_cn_site_weigh"))
        generated = block(text(gen.EFFECTS_OUT), "te_pa_gen_cn_search")
        self.assertGreater(generated.count("te_pa_cn_search_sites = { MAIN = building_"), 300)
        self.assertEqual(callers(self.effects | parse(gen.EFFECTS_OUT), "te_pa_gen_cn_search"),
                         {"te_pa_do_open_concession"})


class SlotsTest(unittest.TestCase):
    def test_at_most_two_a_state(self):
        script = "".join(text(p) for p in (EFFECTS, TRIGGERS, VALUES))
        self.assertEqual(set(re.findall(r"te_pa_c(\d)_", script)) - {"$"}, {"1", "2"})
        self.assertNotRegex(script, r"te_pa_c[3-9]_")
        site_ok = block(text(TRIGGERS), "te_pa_cn_site_ok")
        self.assertIn("te_pa_cn_free_slot = yes", site_ok)
        # the legal basis is the search's own test (te_pa_cn_site_weigh), read once a candidate passes this
        self.assertNotIn("basis", site_ok.split("\n", 1)[1])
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
        cls.plan = gen.build_plan(gen.load_state())
        cls.sectors = cls.plan.sectors

    def test_every_type_has_its_pair(self):
        # the Concessions track's C4: the draw of investment, one construction efficiency line a draw group
        # (test_private_actors_draw.py), in place of the throughput of the type's building types
        draw = gen.cfg.NUMBERS["concession_draw"]
        for s in self.sectors:
            with self.subTest(company=s.company):
                fields = {k: v for k, v in items(self.modifiers[gen.CONCESSION_PREFIX + s.company][1]) if k != "icon"}
                self.assertEqual(set(fields), {gen.DRAW_TYPE.format(g) for g in self.plan.draw_groups(s)})
                self.assertTrue(all(float(v) == draw for v in fields.values()))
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
        self.assertRegex(act, r"var:te_pa_goal \?= 3 \}\s*save_scope_as = te_pa_cn_firm\s*(?:#[^\n]*\s*)*te_pa_note_short = \{ VERB = hire_force \}")
        lst = block(text("common/scripted_effects/te_pa_trust_effects.txt"), "te_pa_act")
        self.assertLess(lst.index("te_pa_can_hire_force"), lst.index("te_pa_can_bribe"))
        # a forceful executive hires force first; a pacifist never does
        force = block(text(TRIGGERS), "te_pa_can_hire_force_but_money") + block(text(TRIGGERS), "te_pa_can_hire_force")
        self.assertIn("te_pa_v_force >= te_pa_cn_force_never", force)
        self.assertIn("te_pa_v_force >= te_pa_cn_force_first", force)

    def test_a_bribe_is_secret_and_the_hosts_counterintelligence_exposes_it(self):
        body = block(text(EFFECTS), "te_pa_do_bribe")
        self.assertIn("chance = te_pa_spy_expose_value", body)
        self.assertIn("te_pa_cn_worst_log = { VERB = 126 KNOWN = 0 }", body)
        exposed = block(text(EFFECTS), "te_pa_do_bribe")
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
        effect = block(text("common/scripted_effects/te_pa_relief_effects.txt"), "te_pa_retrench_step")
        self.assertIn("save_scope_as = te_pa_cn_firm", effect)
        upkeep = block(text(VALUES), "te_pa_cn_upkeep_value")
        self.assertIn("te_pa_retrench_cuts = { STAGE = te_pa_retrench_concession }", upkeep)
        # issue #2383: the walk's body is te_pa_cn_scale_here, called from the firm's own index or the world's
        self.assertEqual(block(text("common/scripted_effects/te_pa_relief_effects.txt"), "te_pa_holdings_scale")
                         .count("te_pa_cn_scale_here = { KEEP = $KEEP$ }"), 2)
        scale = block(text(EFFECTS), "te_pa_cn_scale_here")
        for n in (1, 2):
            self.assertIn(f"set_variable = {{ name = te_pa_c{n}_str value = {{ value = var:te_pa_c{n}_str multiply = $KEEP$ }} }}",
                          scale)

    def test_decolonization_closes_or_troubles_them(self):
        events = text("events/decolonization_events.txt")
        self.assertIn("te_pa_cn_nationalize = { HOW = close }", events)
        self.assertIn("te_pa_cn_nationalize = { HOW = trouble }", events)
        for how in ("close", "trouble"):
            self.assertIn(f"te_pa_cn_nationalize_{how} = {{", text(EFFECTS))

    def test_investment_rights_speed_it(self):
        # second pass § 6.3: a point is bought, cheaper under investment rights (it grew half again as fast)
        self.assertIn("te_pa_cn_rights = yes", block(text(VALUES), "te_pa_cn_price_value"))
        # read as basis 2 reads it, the host's own grant or its top overlord's (the rights track's third pass, R1)
        self.assertIn("te_pa_cn_rights_held = { HOST = scope:te_pa_cn_host HOME = scope:te_pa_home }",
                      block(text(TRIGGERS), "te_pa_cn_rights"))
        self.assertIn("has_type = foreign_investment_rights", block(text(TRIGGERS), "te_pa_cn_rights_own"))

    def test_the_funds_are_the_hosts_privilege(self):
        # The Concessions track's C3: no longer a larger share kept back from the home's pool, but privilege the host
        # pays at the concession's quarter, from its strength step where its upkeep is paid
        # (test_private_actors_privilege.py).
        core = text("common/script_values/te_pa_core_values.txt")
        # a firm's Funds rate, moved under te_pa_funds_year's dispatch by kind (the chassis design § 7.2, pa6 S1)
        self.assertNotIn("te_pa_cn_funds_factor", block(core, "te_pa_funds_year_firm"))
        self.assertIn("te_pa_cn_strength_step = { N = $N$ }", block(text(EFFECTS), "te_pa_cn_slot_quarter"))
        self.assertIn("te_pa_income = { AMOUNT = te_pa_cn_priv_paid_value SRC = conc }",
                      block(text("common/scripted_effects/te_pa_strength_effects.txt"), "te_pa_cn_strength_step"))

    def test_involvement_each_quarter(self):
        body = block(text(EFFECTS), "te_pa_cn_involve")
        self.assertIn("add_involvement = {", body)
        self.assertIn("strategic_region = scope:te_pa_cn_region", body)
        # the home's add, between probe 1's arm and its read (Task 10's protector branch comes first, unread)
        arm = body.index("set_global_variable = { name = te_pa_sc_inv_armed value = 1 }")
        home_add = body.index("add_involvement", arm)
        self.assertLess(home_add, body.index("change_global_variable = { name = te_pa_sc_inv_sum add = var:te_pa_cn_w_add }"))
        self.assertLess(body.index("scope:te_pa_home = {", arm), home_add)
        # Task 10: under a protector's flag the protector takes it (§ 7.5)
        self.assertLess(body.index("var:te_pa_cn_w_prot = {"), arm)


class ExpelTest(unittest.TestCase):
    def test_its_variables_clear_before_its_event(self):
        body = block(text(EFFECTS), "te_pa_ex_end")
        self.assertLess(body.index("te_pa_ex_clear = yes"), body.index("trigger_event = { id = te_pa.120"))
        self.assertIn("scope:te_pa_ex_ev_state = { te_pa_ex_lean_now_write = { N = 1 } }", body)

    def test_the_event_checks_the_rule_and_has_a_default(self):
        event = block(text(EVENTS), "te_pa.120")
        self.assertIn("te_pa_on = yes", event)
        self.assertEqual(event.count("default_option = yes"), 1)
        self.assertIn("te_pa_ex_expel = yes", event)
        self.assertIn("te_pa_ex_relent = yes", event)
        self.assertIn("event_image", event)

    def test_expelling_costs_relations_and_one_at_a_time(self):
        # the figure staged at the end, which te_pa.120's tooltip reads too (review D, finding 10)
        self.assertIn("change_relations = { country = scope:te_pa_ex_ev_home value = te_pa_ex_ev_rel_value }",
                      block(text(EFFECTS), "te_pa_ex_expel"))
        self.assertIn("te_pa_ex_ev_rel value = te_pa_pr_ex_relations_value", block(text(EFFECTS), "te_pa_ex_end"))
        # Task 10: te_pa_ex_relations, halved within a year of an exposure of the firm's campaign money (§ 8.6)
        rel = block(text("common/script_values/te_pa_protect_values.txt"), "te_pa_pr_ex_relations_value")
        self.assertIn("value = te_pa_ex_relations", rel)
        self.assertIn("multiply = te_pa_pr_cm_expel_share", rel)
        slot = block(text(TRIGGERS), "te_pa_ex_slot_open")
        self.assertIn("NOT = { has_variable = te_pa_ex_months }", slot)
        self.assertIn("te_pa_wait_over = { VAR = te_pa_ex_again }", slot)
        self.assertIn("is_ai = yes", block(text("common/scripted_effects/te_pa_core_effects.txt"), "te_pa_quarter"))

    def test_every_reader_of_the_lean_saves_every_scope_it_reads(self):
        # The 2026-11-29 run: an AI host weighed two concessions whose home was gone for four quarters, and the lean
        # read scope:te_pa_ex_chome unset (40 lines at te_pa_abroad_values.txt). Every scope the lean's value tree
        # reads (through the script values and scripted triggers it names) is saved by every effect that reads the
        # lean or a part of it, in its own body or the loader it calls before the read.
        named = {}
        for folder in ("common/script_values", "common/scripted_triggers"):
            for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
                named.update(tops(text(path.relative_to(ROOT))))
        lean, todo = set(), ["te_pa_ex_lean_value"]
        while todo:
            name = todo.pop()
            if name not in lean:
                lean.add(name)
                todo += [t for t in re.findall(r"\b(te_pa_\w+)\b", named[name]) if t in named and t not in lean]
        scopes = {s for name in lean for s in re.findall(r"scope:(\w+)", named[name])}
        self.assertEqual(scopes, {"te_pa_cn_host", "te_pa_ex_chome", "te_pa_cn_firm"})
        parts = {n for n in lean if n.startswith("te_pa_ex_")}
        effects = {}
        for path in sorted((ROOT / "common/scripted_effects").glob("te_pa_*.txt")):
            effects.update(tops(text(path.relative_to(ROOT))))
        read = re.compile(r"\b(" + "|".join(sorted(parts)) + r")\b")
        effects = {name: re.sub(r"#[^\n]*", "", body) for name, body in effects.items()}
        readers = {name for name, body in effects.items() if read.search(body)}
        self.assertEqual(readers, {"te_pa_ex_lean_now_write", "te_pa_ex_weigh", "te_pa_ex_declare_ai"})
        loader = effects.get("te_pa_ex_lean_load", "")
        for reader in readers:
            body = effects[reader]
            before = body[:read.search(body).start()]
            saved = set(re.findall(r"save_scope_as = (\w+)", before))
            if "te_pa_ex_lean_load = { N = $N$ }" in before:
                saved |= set(re.findall(r"save_scope_as = (\w+)", loader))
            self.assertLessEqual(scopes, saved, reader)
        # The loader never leaves a home or a firm from another slot; a term that reads the home asks it exists;
        # the weighing passes over a slot whose home is gone.
        for scope in ("te_pa_ex_chome", "te_pa_cn_firm"):
            self.assertIn(f"clear_saved_scope = {scope}", loader, "te_pa_ex_lean_load clears the slot's home and firm")
            self.assertLess(loader.index(f"clear_saved_scope = {scope}"), loader.index(f"save_scope_as = {scope}"))
        for name in lean:
            for line in named[name].splitlines():
                if "scope:te_pa_ex_chome" in line:
                    self.assertTrue(line.split("scope:te_pa_ex_chome")[0].rstrip().endswith("exists ="), (name, line))
        self.assertIn("exists = var:te_pa_c$N$_home", effects["te_pa_ex_weigh"])


class LedgerAndChecksTest(unittest.TestCase):
    def test_the_codes_sit_in_task_9s_block(self):
        # Task 9's block, and the second pass's Concessions track's (160-179: a legal basis lost and regained)
        codes = {int(c) for c in re.findall(r"VERB = (\d+)", text(EFFECTS))}
        self.assertTrue(codes)
        self.assertTrue(all(120 <= c <= 139 or 160 <= c <= 179 for c in codes), sorted(codes))

    def test_every_self_check_has_its_row(self):
        names = set(re.findall(r"TE_SELF_CHECK (?:OK|BROKEN) (\w+)", text(EFFECTS)))
        self.assertEqual(names, {"state_holds_company", "state_holds_company_gone", "involvement_added",
                                 "cn_privilege_cost", "concession_draw"})
        rows = text(PLAYTEST)
        for name in ("state_holds_company", "involvement_added", "cn_privilege_cost", "concession_draw"):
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
        self.assertEqual(colors, [("home", "te_jmap_pa_home"), ("", "te_jmap_none")])
        # F5 of the 2026-12-07 play-test feedback: the three concession classes fade by strength (FadeTest below)
        faded = re.findall(r"te_jmap_selector = 92\s*te_jmap_pa_(\w+) = yes\s*\}\s*lerp = \{\s*min_color = "
                           r"\"(\w+)\"\s*max_color = \"(\w+)\"\s*factor = (\w+)\s*\}", color)
        self.assertEqual(faded, [("ours", "te_jmap_pa_ours_pale", "te_jmap_pa_ours", "te_jmap_pa_ours_factor"),
                                 ("foreign", "te_jmap_pa_foreign_pale", "te_jmap_pa_foreign",
                                  "te_jmap_pa_foreign_factor"),
                                 ("other", "te_jmap_pa_other_pale", "te_jmap_pa_other", "te_jmap_pa_foreign_factor")])
        self.assertLess(color.index("te_jmap_pa_ours = yes"), color.index("te_jmap_pa_foreign = yes"))
        self.assertLess(color.index("te_jmap_pa_foreign = yes"), color.index("te_jmap_pa_other = yes"))
        self.assertLess(color.index("te_jmap_pa_other = yes"), color.index("te_jmap_pa_home = yes"))
        hovers = re.findall(r"custom_tooltip_no_bullet = (te_jmap_tt_pa_\w+)", color)
        self.assertEqual(hovers[-1], "te_jmap_tt_pa_none")
        # (ten: holding requests step 5 split the home's hover into a local's, a firm's holdings' and both)
        self.assertEqual(len(hovers), 10)
        named = text("common/named_colors/te_journal_map_colors.txt")
        loc = "".join(text(p.relative_to(ROOT)) for p in (ROOT / "localization" / "english").glob("*.yml"))
        for c in ("ours", "foreign", "other", "home"):
            self.assertRegex(named, rf"te_jmap_pa_{c} = hsv360")
        for key in set(hovers) | {"te_jmap_pick_concessions", "te_jmap_pick_concessions_desc"}:
            self.assertIn(f" {key}:", loc)
        triggers = text("common/scripted_triggers/te_journal_map_triggers.txt")
        for name in ("te_jmap_pa_ours", "te_jmap_pa_foreign", "te_jmap_pa_other", "te_jmap_pa_home"):
            self.assertIn(f"{name} = {{", triggers)

    def test_the_concessions_fade_by_strength(self):
        """F5 of the 2026-12-07 play-test feedback ("if it is easy, might as well do it now"; "strongest sounds
        good"): each class's color from a pale end of its hue at strength 5 to full at 100, by the strongest concession
        of the class in the state, on a fixed scale as Ownership's."""
        named = text("common/named_colors/te_journal_map_colors.txt")
        for c in ("ours", "foreign", "other"):
            with self.subTest(color=c):
                full = re.search(rf"\bte_jmap_pa_{c} = hsv360 \{{ (\d+) (\d+) (\d+) \}}", named)
                pale = re.search(rf"\bte_jmap_pa_{c}_pale = hsv360 \{{ (\d+) (\d+) (\d+) \}}", named)
                self.assertEqual(pale.group(1), full.group(1), "the pale end keeps the hue")
                self.assertLess(int(pale.group(2)), int(full.group(2)), "the pale end is paler")
                self.assertGreaterEqual(int(pale.group(3)), int(full.group(3)), "and no darker")
        values = text("common/script_values/te_journal_map_values.txt")
        for cls in ("ours", "foreign"):
            with self.subTest(cls=cls):
                body = block(values, f"te_jmap_pa_{cls}_str")
                for n in (1, 2):
                    self.assertIn(f"limit = {{ te_jmap_pa_{cls}_slot = {{ N = {n} }} }}\n\t\tmin = var:te_pa_c{n}_str",
                                  body)
        sys.path.insert(0, str(ROOT / "scripts" / "generators"))
        import gen_journal_map_scales as scales
        rows = {r["name"]: r for r in scales.TABLE}
        for cls in ("ours", "foreign"):
            with self.subTest(row=cls):
                row = rows[f"pa_{cls}"]
                self.assertEqual(row["input"], f"te_jmap_pa_{cls}_str")
                self.assertEqual(row["knots"], scales.linear(5, 100))
                # a fixed row: no selector, so the Color option's ramps leave it out
                self.assertNotIn("sel", row)
                self.assertNotIn("world", row)
        generated = text("common/script_values/te_journal_map_scales_generated.txt")
        for cls in ("ours", "foreign"):
            self.assertIn(f"te_jmap_pa_{cls}_factor = {{\n\tvalue = te_jmap_pa_{cls}_str subtract = 5 divide = 95",
                          generated)

    def test_the_home_marks_lapse_by_themselves(self):
        body = block(text(EFFECTS), "te_pa_abroad_firm_quarter")
        # the seat, and the laboratories: each record's state with several (step 3), else the one's
        self.assertEqual(body.count("days = te_pa_cn_mark_days"), 3)
        self.assertIn("every_in_list = { variable = te_pa_rec_list limit = { has_tag = te_pa_rec_lab } "
                      "var:te_pa_rec_state ?= {", " ".join(body.split()))
        self.assertIn("var:te_pa_seat ?= { set_variable = { name = te_pa_st_seat value = 1 days = te_pa_cn_mark_days } }", block(text(EFFECTS), "te_pa_abroad_firm_quarter"))


class AbroadSectionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gui = pa_gui(ROOT)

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
        # the row's maker and its fields (te_pa_ab_row_fill, the state card's concession lines' too)
        row = block(text(EFFECTS), "te_pa_ab_row_make") + block(text(EFFECTS), "te_pa_ab_row_fill")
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


class ReviewDTest(unittest.TestCase):
    """The fixes of review D (docs/superpowers/plans/2026-11-28-private-actors.md, Tasks 9 and 10), each pinned where
    it lives."""

    @classmethod
    def setUpClass(cls):
        cls.fx = text(EFFECTS)
        cls.tr = text(TRIGGERS)
        cls.protect = text("common/scripted_effects/te_pa_protect_effects.txt")
        cls.misc = text("localization/english/te_miscellaneous_l_english.yml")
        cls.events_loc = text("localization/english/te_events_l_english.yml")

    def loc(self, source, key):
        m = re.search(r"^ " + re.escape(key) + r':0 "(.*)"$', source, re.M)
        self.assertTrue(m, key)
        return m.group(1)

    # Ruling 1 (and review E, finding 3): Stay quietly is secret from the home government too.
    def test_one_trigger_reads_the_quiet_mark(self):
        self.assertIn("var:te_pa_c$N$_quiet ?= 1", block(self.tr, "te_pa_cn_is_quiet"))
        reads = []
        for folder in ("common/scripted_effects", "common/scripted_triggers", "common/script_values",
                       "common/customizable_localization", "events"):
            for path in (ROOT / folder).glob("*.txt"):
                for line in path.read_text(encoding="utf-8-sig").splitlines():
                    if re.search(r"var:te_pa_c(\$N\$|\$M\$|1|2)_quiet\b", line):
                        reads.append((path.name, line.strip()))
        self.assertEqual(reads, [("te_pa_abroad_triggers.txt", "var:te_pa_c$N$_quiet ?= 1")])

    def test_the_home_sees_nothing_of_it(self):
        tally = block(self.fx, "te_pa_cn_tally")
        hidden = tally.index("NOT = { scope:te_pa_cn_tally_state = { te_pa_cn_is_quiet = { N = $N$ } } }")
        # the firm's own reckoning counts it; what its row shows and what its turn answers do not
        self.assertLess(tally.index("te_pa_cn_n add = 1"), hidden)
        for shown in ("te_pa_cn_shown_n add = 1", "name = te_pa_cn_top", "name = te_pa_cn_press",
                      "name = te_pa_cn_worst value"):
            self.assertGreater(tally.index(shown), hidden, shown)
        sync = block(text("common/scripted_effects/te_pa_core_effects.txt"), "te_pa_row_sync")
        self.assertIn("FROM = te_pa_cn_shown_n TO = te_pa_r_cn_n", sync)
        self.assertIn("te_pa_cn_shown_n add = 1", block(self.fx, "te_pa_cn_open"))
        self.assertIn("NOT = { te_pa_cn_is_quiet = { N = $N$ } }",
                      block(text("common/scripted_triggers/te_journal_map_triggers.txt"), "te_jmap_pa_ours_slot"))
        self.assertIn("NOT = { te_pa_cn_is_quiet = { N = $N$ } }", block(self.fx, "te_pa_cn_involve"))
        # the state modifier names the company: a quiet slot's multiplier is 0, so the apply removes it (the
        # Concessions track's C4: the test is te_pa_cn_draws, which a basis needs too)
        self.assertIn("te_pa_cn_draws = { N = $N$ }", block(self.fx, "te_pa_cn_mult_write"))
        self.assertIn("NOT = { te_pa_cn_is_quiet = { N = $N$ } }", block(self.tr, "te_pa_cn_draws"))
        self.assertIn("te_pa_cn_involve = { N = $N$ }", block(self.fx, "te_pa_cn_slot_quarter"))
        self.assertIn("NOT = { te_pa_cn_is_quiet = { N = $N$ } }", block(self.tr, "te_pa_ab_out_of"))

    def test_its_lines_name_no_firm_at_home(self):
        home = block(self.fx, "te_pa_cn_log_home")
        self.assertIn("NOT = { te_pa_cn_is_quiet = { N = $N$ } }", home)
        both = block(self.fx, "te_pa_cn_log_both")
        self.assertRegex(both, r"te_pa_cn_is_quiet = \{ N = \$N\$ \} \} \}\s*te_pa_ledger_add = \{ VERB = \$VERB\$ "
                               r"KNOWN = 0 \}")
        # Stay quietly writes no line; its exposure clears the mark first, then writes 143 at home and closes (144)
        self.assertNotIn("VERB", block(self.protect, "te_pa_ld_quiet"))
        out = block(self.protect, "te_pa_pr_quiet_out")
        order = [out.index(k) for k in ("te_pa_drop = { VAR = te_pa_c$N$_quiet }", "VERB = 143 KNOWN = 1",
                                         "te_pa_l_month value", "VERB = 144")]
        self.assertEqual(order, sorted(order))

    def test_it_takes_no_routine_answer_and_no_rival(self):
        live = block(self.tr, "te_pa_cn_slot_live")
        self.assertIn("NOT = { te_pa_cn_is_quiet = { N = $N$ } }", live)
        self.assertIn("NOT = { te_pa_cn_is_quiet = { N = $M$ } }", block(self.tr, "te_pa_cn_is_rival_slot"))
        rivalry = block(self.fx, "te_pa_cn_rivalry")
        self.assertEqual(rivalry.count("NOT = { te_pa_cn_is_quiet = { N = $N$ } }"), 2)
        # an expulsion of one names it to no one: no notice, no mark, no relations
        declare = block(self.fx, "te_pa_ex_declare")
        guard = declare.index("NOT = { te_pa_cn_is_quiet = { N = $N$ } }")
        self.assertLess(guard, declare.index("post_notification = te_pa_expel_declared"))
        self.assertLess(guard, declare.index("te_pa_fm_mark_all = { KIND = 7 }"))
        rel = block(text("common/script_values/te_pa_protect_values.txt"), "te_pa_pr_ex_relations_value")
        self.assertIn("te_pa_cn_is_quiet = { N = 1 }", rel)
        self.assertIn("te_pa.120.d_quiet", block(text(EVENTS), "te_pa.120"))

    def test_the_hosts_rows_name_neither_firm_nor_home(self):
        self.assertIn("te_pa_ab_row_fill = { N = $N$ }", block(self.fx, "te_pa_ab_row_make"))
        row = block(self.fx, "te_pa_ab_row_fill")
        self.assertIn("te_pa_cn_is_quiet = { N = $N$ }", row)
        self.assertIn("name = te_pa_ab_quiet value = 1", row)
        for key in ("te_pa_ab_here_row", "te_pa_ab_row_tt"):
            self.assertIn("GetVariableValue('te_pa_ab_quiet')", self.loc(self.misc, key))
        for key in ("te_pa_ab_here_row_quiet", "te_pa_ab_row_quiet_tt", "te_pa_ab_expel_quiet_line"):
            body = self.loc(self.misc, key)
            for field in ("te_pa_ab_firm", "te_pa_ab_home", "te_pa_ab_prot"):
                self.assertNotIn(field, body, key)

    # Ruling 3: the index after the rule comes back.
    def test_an_opening_rebuilds_a_missing_index_first(self):
        body = block(self.fx, "te_pa_cn_open")
        self.assertLess(body.index("te_pa_cn_index_check = yes"), body.index("add_to_global_variable_list"))

    # Ruling 6 (and review E, finding 5): a stale worst concession, a stale row.
    def test_an_answer_reads_the_slot_again(self):
        self.assertIn("te_pa_cn_worst_stands = yes", block(self.tr, "te_pa_cn_answerable"))
        stands = block(self.tr, "te_pa_cn_worst_stands")
        self.assertIn("this = scope:te_pa_cn_firm", stands)
        self.assertIn("te_pa_cn_slot_live = { N = 1 }", stands)
        self.assertIn("te_pa_cn_slot_of = { N = $N$ }", block(self.tr, "te_pa_cn_slot_live"))
        act = block(text("common/scripted_effects/te_pa_trust_effects.txt"), "te_pa_act")
        self.assertRegex(act, r"var:te_pa_goal \?= 3 \}\s*save_scope_as = te_pa_cn_firm\s*(?:#[^\n]*\s*)*te_pa_note_short = \{ VERB = hire_force \}")
        # a new record starts clean: no hired men or bribe of an earlier concession there carries over
        new = block(self.fx, "te_pa_cn_write_new")
        self.assertLess(new.index("te_pa_cn_slot_drop = { N = $N$ }"), new.index("set_variable"))

    def test_expel_and_inquire_act_on_the_row_they_show(self):
        self.assertIn("te_pa_ab_row_stands = yes", block(self.tr, "te_pa_ab_can_expel_row"))
        self.assertIn("te_pa_ab_row_stands = yes",
                      block(text("common/scripted_triggers/te_pa_protect_triggers.txt"), "te_pa_ab_can_inquire_row"))
        sguis = text("common/scripted_guis/te_pa_sguis.txt")
        self.assertIn("te_pa_ab_row_stands = yes", block(sguis, "te_pa_ab_expel_sgui"))
        self.assertIn("te_pa_ab_row_stands = yes", block(sguis, "te_pa_ab_inquire_sgui"))
        is_row = block(self.tr, "te_pa_ab_slot_is_row")
        for part in ("var:te_pa_c$N$_str > 0", "var:te_pa_c$N$_home ?= scope:te_pa_ab_row_home_t",
                     "var:te_pa_c$N$_type >= scope:te_pa_ab_row.var:te_pa_ab_type"):
            self.assertIn(part, is_row)
        self.assertIn("FROM = type TO = te_pa_ab_type", block(self.fx, "te_pa_ab_row_fill"))

    # Ruling 7: an expulsion when the state changes hands.
    def test_an_expulsion_ends_with_the_hosts_hold_on_the_state(self):
        for name in ("te_pa_ex_target_stands", "te_pa_ex_ev_stands"):
            body = block(self.tr, name)
            self.assertIn("save_temporary_scope_as = te_pa_ex_host_t", body)
            self.assertIn("owner ?= scope:te_pa_ex_host_t", body)
        monthly = block(text("common/scripted_effects/te_pa_core_effects.txt"), "te_pa_monthly")
        self.assertRegex(monthly, r"te_pa_ex_target_stands = no \}\s*te_pa_ex_clear = yes\s*"
                                  r"te_pa_drop = \{ VAR = te_pa_ex_again \}")

    # Ruling 10: te_pa.120's figure.
    def test_the_expulsions_tooltip_shows_the_staged_size(self):
        tt = self.loc(self.events_loc, "te_pa.120.a.tt")
        self.assertIn("ScriptValue('te_pa_ex_ev_rel_size')", tt)
        self.assertNotIn("'te_pa_ex_relations'", self.misc + self.events_loc)
        self.assertIn("multiply = -1", block(text("common/script_values/te_pa_protect_values.txt"),
                                            "te_pa_ex_ev_rel_size"))
        self.assertIn("te_pa.120.a.tt_free", block(text(EVENTS), "te_pa.120"))

    # Ruling 11: § 12.2 rule 3 for Expel.
    def test_an_expulsion_is_a_move_abroad_others_see(self):
        declare = block(self.fx, "te_pa_ex_declare")
        self.assertIn("te_pa_fm_mark_all = { KIND = 7 }", declare)
        self.assertIn("te_pa_fm_mark_one = { KIND = 7 }", declare)
        custom = text("common/customizable_localization/te_pa_custom_loc.txt")
        kinds = block(custom, "te_pa_fm_kind_now")
        for key in ("te_pa_fm_text_7_home", "te_pa_fm_text_7_host", "te_pa_fm_text_7"):
            self.assertIn(f"localization_key = {key}", kinds)
            self.loc(self.misc, key)
        # the host and the home have their own notice: the mark gives them the alert only
        self.assertIn("NOT = { te_pa_fm_untold = yes }", block(self.protect, "te_pa_fm_mark_one"))


if __name__ == "__main__":
    unittest.main()
