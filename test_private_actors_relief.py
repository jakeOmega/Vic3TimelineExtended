"""Private Actors, relief: the failing firm (docs/systems/mod_systems/private_actors.md § Relief; plan Task 8; spec
§§ 11, 12.1, 13).

What is pinned here:

- retrenchment's fixed order (§ 11.1): press, foundation, laboratory, then Task 9's concession hook, one stage each,
  and each holding's upkeep value reads its own stage last, so an unpaid holding decays on its own unpaid path;
- the petition (kind relief, 4): its code and its end event, the two turns at Survival 80 and the size test, the ask
  (a tariff through Task 5b's own reads and setter, else a line), the rank that puts the largest failing firm first
  (§ 11.3), the standing nomination that keeps that order across months (renominated before each month's settlement
  while the slot is open, gone once declared or no longer wanted), and the answers closing Task 5b's record;
- the relief line: its cost a share of GDP held to 0.5% a year, weekly, refreshed from the quarter only; the money
  reaching the firm and the pool once, with the treasury's side, and raising the Funds cap for the accrual it lands
  for, so the cap doesn't clip it; the Budget breakdown's sources; the lift at the seat
  applied only from the state pulse; the failing count held at nothing while a line runs;
- the answers: Rescue clears one Grievance and swings every firm's Boldness +5 for ten years, Let it fail -5 (half
  when the state ends a line early), the term a player may name in te_pa.101 (a bold firm turns it down: Stand
  aside), and every firm's Boldness reads the swing;
- the teardown and the clear take every relief and lift modifier; the ledger codes sit in Task 8's block, 100-119;
  the generator writes a pair a firm type; the self-check has its play-test row.

Run: .venv/bin/python -m pytest test_private_actors_relief.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_private_actors as gen  # noqa: E402
from scripts.generators import gen_budget_breakdown as budget  # noqa: E402

RELIEF_EFFECTS = "common/scripted_effects/te_pa_relief_effects.txt"
RELIEF_TRIGGERS = "common/scripted_triggers/te_pa_relief_triggers.txt"
RELIEF_VALUES = "common/script_values/te_pa_relief_values.txt"
RELIEF_EVENTS = "events/te_pa_relief_events.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
MOVES_EFFECTS = "common/scripted_effects/te_pa_moves_effects.txt"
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


def block(rel: str, name: str) -> str:
    body = text(rel)
    start = body.index(f"\n{name} = {{")
    end = body.index("\n}", start)
    return body[start:end]


def callers(name: str) -> set:
    found = set()
    for folder in ("common/scripted_effects", "common/scripted_guis", "common/on_actions"):
        for path in sorted((ROOT / folder).glob("*.txt")):
            for top, (_op, body) in parse(path.relative_to(ROOT)).items():
                if any(k == name for k, _ in walk(body)):
                    found.add(top)
    for path in sorted((ROOT / "events").glob("te_pa_*.txt")):
        for top, (_op, body) in parse(path.relative_to(ROOT)).items():
            if any(k == name for k, _ in walk(body)):
                found.add(top)
    return found


class RetrenchmentTest(unittest.TestCase):
    def test_the_order_is_press_foundation_laboratory_concession(self):
        values = parse(RELIEF_VALUES)
        stages = {h: int(values[f"te_pa_retrench_{h}"][1]) for h in ("press", "found", "lab", "concession")}
        self.assertEqual(stages, {"press": 1, "found": 2, "lab": 3, "concession": 4})
        step = block(RELIEF_EFFECTS, "te_pa_retrench_step")
        # step 3 of the holding requests: the foundation's and the laboratory's stages cut their records one a step
        # (te_pa_retrench_cut_rec, which falls back on te_pa_retrench_cut with one record)
        cuts = re.findall(r"te_pa_retrench_cut(?:_rec)? = \{ (?:H = \w+ )?STAGE = te_pa_retrench_(\w+) VERB = (\d+) \}",
                          step)
        # the late-era holdings' cuts come first, at fractional stages below the press's (te_pa_late_values.txt)
        self.assertEqual(cuts, [("lch", "282"), ("sec", "285"), ("lob", "288"), ("dat", "291"), ("press", "100"), ("found", "101"), ("lab", "102"),
                                ("concession", "103")])
        # Task 9's hook comes last and is the one named effect it fills
        self.assertGreater(step.index("set_variable = { name = te_pa_retrench_month value = te_history_month_index }"), step.index("STAGE = te_pa_retrench_lab"))
        self.assertIn("te_pa_retrench_has_concession = yes", step)

    def test_each_holdings_upkeep_reads_its_stage_last(self):
        for rel, name, stage in (
            ("common/script_values/te_pa_politics_values.txt", "te_pa_press_upkeep_value", "press"),
            ("common/script_values/te_pa_trust_values.txt", "te_pa_found_upkeep_value", "found"),
            ("common/script_values/te_pa_tech_values.txt", "te_pa_lab_upkeep_value", "lab"),
        ):
            with self.subTest(upkeep=name):
                body = block(rel, name).rstrip()
                last = body.splitlines()[-1].strip()
                self.assertEqual(last, "if = { limit = { te_pa_retrench_cuts = { STAGE = te_pa_retrench_%s } } "
                                       "value = 0 }" % stage)
        # an unpaid upkeep is 0, which te_pa_spend_funds spends nothing for, so the holding's own unpaid path decays it
        self.assertIn("var:te_pa_spend_amt > 0", block("common/scripted_effects/te_pa_trust_effects.txt",
                                                       "te_pa_spend_funds"))

    def test_retrenchment_begins_and_ends_with_the_goal(self):
        turn = block(RELIEF_EFFECTS, "te_pa_relief_turn")
        self.assertIn("limit = { var:te_pa_goal ?= 8 }", turn)
        self.assertLess(turn.index("te_pa_rec_walk = { H = found DO = uncut_found ORDER = made }"), turn.index("te_pa_retrench_end = yes"))
        core = block(CORE_EFFECTS, "te_pa_turn")
        self.assertLess(core.index("te_pa_choose_goal = yes"), core.index("te_pa_relief_turn = yes"))
        self.assertLess(core.index("te_pa_relief_turn = yes"), core.index("te_pa_act = yes"))
        # the quarter cuts the next, before the holdings' upkeep in the same walk
        quarter = block(CORE_EFFECTS, "te_pa_quarter")
        self.assertLess(quarter.index("te_pa_drop = { VAR = te_pa_rl_cap_raise }"), quarter.index("te_pa_cartel_quarter = yes"))
        self.assertIn("te_pa_retrench_due = yes", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter"))
        # a relief line stops it at once
        self.assertIn("te_pa_retrench_end = yes", block(RELIEF_EFFECTS, "te_pa_relief_line_grant"))

    def test_a_retrenching_firm_founds_no_holding_it_would_not_pay_for(self):
        triggers = te_pa("common/scripted_triggers")
        for name in ("te_pa_can_endow", "te_pa_can_found_press"):
            # second pass § 6.3: the conditions but money sit in the trigger's twin
            self.assertIn(("te_pa_retrenching", "no"), list(items(triggers[f"{name}_but_money"][1])), name)

    def test_the_flag_goes_with_the_teardown_and_the_clear(self):
        # te_pa_relief_teardown's and te_pa_relief_clear's bodies, written into the chassis's teardown and clear
        for name in ("te_pa_teardown", "te_pa_clear_firm"):
            self.assertIn("te_pa_retrench", block(CORE_EFFECTS, name))
        self.assertIn("save_scope_as = te_pa_home", block(CORE_EFFECTS, "te_pa_teardown"))
        self.assertIn("te_pa_relief_settle = yes", block(CORE_EFFECTS, "te_pa_clear_firm"))


class PetitionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.triggers = te_pa("common/scripted_triggers")
        cls.values = te_pa("common/script_values")

    def test_kind_four_ends_in_te_pa_100(self):
        self.assertEqual(parse("common/script_values/te_pa_moves_values.txt")["te_pa_move_code_relief"][1], "4")
        self.assertRegex(block(MOVES_EFFECTS, "te_pa_move_end"),
                         r"var:te_pa_move_kind \?= 4 \}\s*te_pa_move_close = \{ KIND = relief EVENT = te_pa\.100 \}")
        self.assertIn("te_pa_do_declare_relief", block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act"))
        act = block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act")
        # Survival's list (te_pa_act_survival's body, written into its goal's branch): the petition its one verb
        survival = act[act.index("var:te_pa_goal ?= 8 }"):]
        survival = survival[:survival.index("\n\t}")]
        self.assertRegex(survival, r"limit = \{ te_pa_can_declare_relief = yes \}\s*te_pa_do_declare_relief = yes\s*\}$")

    def test_who_declares(self):
        can = dict(items(self.triggers["te_pa_can_declare_relief"][1]))
        self.assertEqual(can, {"te_pa_move_open": "yes", "te_pa_relief_wants": "yes"})
        self.assertEqual(next(items(self.triggers["te_pa_can_declare_relief"][1])), ("te_pa_move_open", "yes"))
        self.assertEqual(self.values["te_pa_relief_score"][1], "80")
        self.assertEqual(self.values["te_pa_relief_turns"][1], "2")
        self.assertEqual(self.values["te_pa_relief_large_share"][1], "0.05")
        body = block(RELIEF_TRIGGERS, "te_pa_relief_wants")
        can = dict(items(self.triggers["te_pa_relief_wants"][1]))
        self.assertIn("var:te_pa_goal ?= 8", body)
        self.assertIn("var:te_pa_surv_turns >= te_pa_relief_turns", body)
        self.assertIn("te_pa_funds_level_share >= te_pa_relief_large_share", body)
        self.assertIn("var:te_pa_posture ?= 1", body)
        self.assertEqual(can["te_pa_relief_line_on"], "no")
        turn = block(RELIEF_EFFECTS, "te_pa_relief_turn")
        self.assertIn("var:te_pa_s_survival >= te_pa_relief_score", turn)

    def test_the_ask_reuses_task_5bs_tariff(self):
        declare = block(RELIEF_EFFECTS, "te_pa_do_declare_relief")
        self.assertIn("te_pa_relief_asks_tariff = yes", declare)
        self.assertIn("te_pa_pt_ask_output_tariff = yes", block(RELIEF_TRIGGERS, "te_pa_relief_asks_tariff"))
        # its code is 5b's for the same ask, so the record and the pledge read it as theirs
        self.assertEqual(self.values["te_pa_relief_ask_tariff"][1], "2")
        self.assertIn("te_pa_pt_open = yes", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly"))
        grant = block(RELIEF_EFFECTS, "te_pa_answer_relief_grant")
        self.assertIn("te_pa_relief_tariff_takeable = yes", grant)
        self.assertIn("te_pa_pt_take_tariff = yes", grant)
        self.assertIn("te_pa_pt_tariff_takeable = yes", block(RELIEF_TRIGGERS, "te_pa_relief_tariff_takeable"))
        # no tariff set of its own: 5b's setter keeps the Tax Code tie
        for rel in (RELIEF_EFFECTS, RELIEF_EVENTS):
            self.assertNotIn("set_import_tariff_level", text(rel))
            self.assertNotIn("te_pa_gen_tariff_set", text(rel))

    def test_the_largest_failing_firm_goes_first(self):
        declare = block(RELIEF_EFFECTS, "te_pa_do_declare_relief")
        self.assertLess(declare.index("name = te_pa_move_nom_rank value = te_pa_relief_rank_value"),
                        declare.index("te_pa_move_nominate = { KIND = relief }"))
        nominate = block(MOVES_EFFECTS, "te_pa_move_nominate")
        self.assertIn("set_variable = { name = te_pa_move_nom_score value = var:te_pa_move_nom_rank }", nominate)
        self.assertIn("remove_variable = te_pa_move_nom_rank", nominate)
        # above any goal score: 100 x the highest weight, plus the bonus for the goal held
        top = 100 * 1.5 + 15
        self.assertGreater(float(self.values["te_pa_relief_rank_base"][1]), top)
        rank = dict(items(self.values["te_pa_relief_rank_value"][1]))
        self.assertEqual(rank["value"], "te_pa_funds_level_share")

    def test_a_standing_nomination_keeps_the_order_across_months(self):
        # Review C 4: a nominee that loses its month's ballot, or finds the slot closed, stands nominated with its
        # rank until declared or no longer wanted, and joins every ballot while the slot is open, so the largest
        # failing firm still asking declares first whatever its turn's month.
        turn = block(RELIEF_EFFECTS, "te_pa_relief_turn")
        self.assertRegex(turn, r"limit = \{ te_pa_relief_wants = yes \}\s*"
                               r"set_variable = \{ name = te_pa_rl_stand value = te_pa_relief_rank_value \}")
        self.assertIn("te_pa_drop = { VAR = te_pa_rl_stand }", turn)
        standing = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly")
        self.assertIn("limit = { te_pa_move_slot_open = yes }", standing)
        self.assertRegex(standing, r"limit = \{ te_pa_can_declare_relief = yes \}\s*te_pa_do_declare_relief = yes")
        self.assertIn("remove_variable = te_pa_rl_stand", standing)
        # on the month's own ballot: after the countdown, before the settlement, which is the frame's, unchanged
        monthly = block(CORE_EFFECTS, "te_pa_monthly")
        self.assertLess(monthly.index("te_pa_move_monthly = yes"), monthly.index("te_pa_do_declare_relief = yes"))
        self.assertLess(monthly.index("te_pa_do_declare_relief = yes"), monthly.index("te_pa_move_settle = yes"))
        # declared, it has done its work; the teardown and the clear drop it
        self.assertRegex(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly"),
                         r"var:te_pa_move_kind \?= 4 \}\s*var:te_pa_move_firm \?= \{ te_pa_drop = \{ VAR = te_pa_rl_stand \} \}")
        self.assertIn("remove_variable = te_pa_rl_stand", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown"))
        self.assertIn("te_pa_drop = { VAR = te_pa_rl_stand }", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_clear_firm"))

    def test_every_answer_closes_the_record(self):
        for shape in ("grant", "stand", "refuse"):
            with self.subTest(shape=shape):
                self.assertIn("hidden_effect = { scope:te_pa_home = { te_pa_pt_close = yes } }",
                              block(RELIEF_EFFECTS, f"te_pa_answer_relief_{shape}"))

    def test_the_ai_weighs_what_section_12_1_names(self):
        lean = [v for k, v in items(self.values["te_pa_ai_lean_relief"][1])]
        self.assertEqual(lean, ["te_pa_ai_relief_size", "te_pa_ai_relief_treasury", "te_pa_ai_relief_hostility"])
        self.assertIn("scaled_debt", block(RELIEF_VALUES, "te_pa_ai_relief_debt"))
        why = block(RELIEF_VALUES, "te_pa_ai_why_relief")
        self.assertEqual(sorted(set(re.findall(r"value = (\d+)", why))), ["7", "8", "9"])


class LineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parse(RELIEF_VALUES)

    def test_the_cost_never_passes_half_a_percent_of_gdp_a_year(self):
        self.assertEqual(self.values["te_pa_relief_gdp_cap"][1], "0.005")
        self.assertEqual(self.values["te_pa_relief_gdp_per_share"][1], "0.2")
        cap = block(RELIEF_VALUES, "te_pa_rl_cap_value")
        self.assertIn("multiply = te_pa_relief_gdp_cap", cap)
        # GDP over the country's levels first, then the firm's levels and a fifth, then the cap: the engine stores
        # units of 1e-5, so a small firm's share times a fifth (0.00004 x 0.2) was 0 and its line cost nothing
        year = " ".join(block(RELIEF_VALUES, "te_pa_rl_year_value").split())
        self.assertIn("value = 0 owner ?= { add = gdp } divide = te_pa_home_levels_floor multiply = te_pa_v_levels "
                      "multiply = te_pa_relief_gdp_per_share min = 0 max = te_pa_rl_cap_value", year)
        weekly = dict(items(self.values["te_pa_rl_weekly_value"][1]))
        self.assertEqual((weekly["value"], weekly["divide"]), ("te_pa_rl_year_value", "te_pa_weeks_a_year"))
        # the multiplier is set from that value or 0, nowhere else
        writes = set()
        # the quarter's (te_pa_relief_firm_quarter's body) is written into the chassis's te_pa_quarter
        for top, (_op, body) in {**parse(RELIEF_EFFECTS), **parse(CORE_EFFECTS)}.items():
            for key, value in walk(body):
                if key == "set_variable" and dict(items(value)).get("name") == "te_pa_rl_weekly":
                    writes.add(dict(items(value))["value"])
        self.assertEqual(writes, {"0", "te_pa_rl_weekly_value"})
        apply = block("common/scripted_effects/te_pa_gen_effects.txt", "te_pa_gen_relief_apply")
        self.assertIn("scope:te_pa_gen_relief_firm.var:te_pa_rl_weekly", apply)

    def test_the_cost_is_refreshed_from_the_quarter_only(self):
        self.assertEqual(callers("te_pa_gen_relief_apply"), {"te_pa_quarter"})   # te_pa_relief_firm_quarter's body
        apply = block("common/scripted_effects/te_pa_gen_effects.txt", "te_pa_gen_relief_apply")
        self.assertLess(apply.index("remove_modifier"), apply.index("add_modifier"))

    def test_the_cost_is_in_the_budget_breakdowns_sources(self):
        names = {n for n in parse(gen.STATIC_MODIFIERS_OUT) if n.startswith(gen.RELIEF_PREFIX)
                 and not n.startswith(gen.RELIEF_LIFT_PREFIX)}
        self.assertGreater(len(names), 300)
        sources = set(budget.SOURCES["expense"]["energy_industry"][1])
        self.assertLessEqual(names, sources)
        self.assertEqual(gen.RELIEF_BUDGET_MIRROR, budget.source_type("expense", "energy_industry"))
        modifiers = parse(gen.STATIC_MODIFIERS_OUT)
        for name in sorted(names)[:5]:
            fields = dict(items(modifiers[name][1]))
            self.assertEqual(fields["country_expenses_add"], "1")
            self.assertEqual(fields[gen.RELIEF_BUDGET_MIRROR], "1")

    def test_the_money_moves_once(self):
        # second pass § 6.1: treasury to firm, credited as relief, with no leg through the pool
        credit = block(RELIEF_EFFECTS, "te_pa_relief_credit")
        self.assertIn("te_pa_income = { AMOUNT = var:te_pa_rl_credit SRC = relief }", credit)
        self.assertNotIn("add_investment_pool", credit)
        # the weekly payments are credited from the weekly cost the quarter applied, over the weeks since
        since = block(RELIEF_VALUES, "te_pa_rl_paid_since_value")
        self.assertIn("multiply = var:te_pa_rl_weekly", since)
        self.assertIn("subtract = var:te_pa_rl_paid_month", since)
        # a panic's two years leave the treasury once, the sum the firm and the pool receive
        prepay = block(RELIEF_EFFECTS, "te_pa_relief_line_grant")
        self.assertIn("add_treasury = te_pa_rl_treasury_hit", prepay)
        self.assertLess(prepay.index("add_treasury"), prepay.index("te_pa_relief_credit = yes"))
        self.assertEqual(self.values["te_pa_relief_panic_years"][1], "2")
        for rel in (RELIEF_EFFECTS,):
            self.assertEqual(text(rel).count("add_investment_pool ="), 0)
            self.assertEqual(text(rel).count("add_treasury ="), 1)
        # and the panic is read, never written
        self.assertIn("banking_cycle_is_panic = yes", block(RELIEF_TRIGGERS, "te_pa_banking_panic"))
        for rel in (RELIEF_EFFECTS, RELIEF_EVENTS):
            self.assertNotIn("finance_cycle_value", text(rel))

    def test_the_cap_does_not_clip_a_payment(self):
        # Review C 5: the Funds cap is raised, for the accrual a payment lands for, by every payment since the last
        # quarter's walk (the walk's own and a panic's two years), so a payment takes no room from the retained
        # earnings of that quarter (second pass § 6.1: the cap limits only what is kept back, te_pa_funds_room).
        cap = block("common/script_values/te_pa_core_values.txt", "te_pa_funds_cap")
        self.assertIn("add = te_pa_rl_cap_raise_value", cap)
        self.assertIn("value = te_pa_funds_cap", block("common/script_values/te_pa_core_values.txt",
                                                       "te_pa_funds_room"))
        self.assertIn("max = te_pa_funds_room", block("common/script_values/te_pa_core_values.txt",
                                                      "te_pa_retain_value"))
        credit = block(RELIEF_EFFECTS, "te_pa_relief_credit")
        self.assertIn("change_variable = { name = te_pa_rl_cap_due add = var:te_pa_rl_credit }", credit)
        quarter = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter")
        self.assertLess(quarter.index("te_pa_drop = { VAR = te_pa_rl_cap_raise }"), quarter.index("te_pa_relief_settle"))
        self.assertLess(quarter.index("te_pa_relief_settle"),
                        quarter.index("set_variable = { name = te_pa_rl_cap_raise value = var:te_pa_rl_cap_due }"))
        # the panic's payment goes through the same credit, so its quarter's accrual holds it too
        self.assertIn("te_pa_relief_credit = yes", block(RELIEF_EFFECTS, "te_pa_relief_line_grant"))
        # Second pass § 6.3: the accrual runs first in the walk (income before the holdings' buying), so the raise a
        # quarter's credit sets is read at the next quarter's accrual, before that quarter's relief drops it.
        walk_ = block(CORE_EFFECTS, "te_pa_quarter")
        self.assertLess(walk_.index("te_pa_accrue = yes"), walk_.index("te_pa_drop = { VAR = te_pa_rl_cap_raise }"))
        self.assertEqual(walk_.count("te_pa_accrue = yes"), 1)
        # and what was credited since the last relief quarter (a panic's payment) is held above the cap as well
        self.assertIn("add = var:te_pa_rl_cap_due", block("common/script_values/te_pa_relief_values.txt",
                                                           "te_pa_rl_cap_raise_value"))
        clear = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_clear_firm")
        for var in ("te_pa_rl_cap_due", "te_pa_rl_cap_raise"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", clear)

    def test_the_lift_is_applied_only_from_the_state_pulse(self):
        # te_pa_relief_state_monthly's body, written into the state pulse behind its gate
        self.assertEqual(callers("te_pa_gen_lift_apply"), {"te_pa_state_monthly"})
        state = block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_state_monthly")
        self.assertRegex(state, r"has_variable = te_pa_st_lift_type\s*te_pa_on = yes\s*\}\s*(#[^\n]*\s*)*if = \{")
        gate = state.index("has_variable = te_pa_st_lift_type")
        self.assertLess(gate, state.index("te_pa_gen_lift_apply = yes", gate))
        on_actions = text("common/on_actions/te_pa_on_actions.txt")
        self.assertIn("te_pa_state_monthly = yes", on_actions)

    def test_the_lift_is_one_modifier_a_type_at_relief_lift(self):
        modifiers = parse(gen.STATIC_MODIFIERS_OUT)
        lift = gen.cfg.NUMBERS["relief_lift"]
        self.assertEqual(lift, 0.1)
        for s in gen.build_plan(gen.load_state()).sectors:
            name = gen.RELIEF_LIFT_PREFIX + s.company
            with self.subTest(modifier=name):
                fields = {k: v for k, v in items(modifiers[name][1]) if k != "icon"}
                self.assertEqual(fields, {f"{b}_throughput_add": gen._fmt(lift) for b in s.buildings})
                self.assertIn(gen.RELIEF_PREFIX + s.company, modifiers)

    def test_the_failing_count_holds_while_a_line_runs(self):
        effect = block("common/scripted_effects/te_company_effects.txt", "te_company_failing_monthly_effect")
        self.assertRegex(effect, r"limit = \{\s*te_company_fails_this_month = yes\s*te_pa_relief_shields = no\s*\}")
        shields = dict(items(parse(RELIEF_TRIGGERS)["te_pa_relief_shields"][1]))
        self.assertEqual(shields, {"te_pa_on": "yes", "te_pa_relief_line_on": "yes"})
        self.assertIn("te_pa_drop = { VAR = te_company_months_failing }", block(RELIEF_EFFECTS, "te_pa_relief_line_grant"))
        # the line's guard reads its end behind its own guard, so its negation never reads an unset line
        line_on = block(RELIEF_TRIGGERS, "te_pa_relief_line_on")
        self.assertIn("trigger_if", line_on)

    def test_the_line_stops_when_survival_does(self):
        turn = block(RELIEF_EFFECTS, "te_pa_relief_turn")
        self.assertIn("te_pa_relief_end = { VERB = 105 }", turn)
        end = block(RELIEF_EFFECTS, "te_pa_relief_end")
        self.assertLess(end.index("te_pa_relief_settle = yes"), end.index("te_pa_gen_relief_remove = yes"))
        self.assertIn("te_pa_relief_lift_off = yes", end)


class AnswersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parse(RELIEF_VALUES)
        cls.events = parse(RELIEF_EVENTS)

    def test_rescue(self):
        rescue = block(RELIEF_EFFECTS, "te_pa_answer_relief_grant")
        self.assertIn("te_pa_conn_set = { TO = te_pa_conn_after_rescue WHY = ev }", rescue)
        self.assertEqual(self.values["te_pa_relief_conn"][1], "10")
        self.assertIn("change_variable = { name = te_pa_griev add = -1 }", rescue)
        self.assertIn("limit = { te_pa_v_griev > 0 }", rescue)
        self.assertIn("te_pa_bold_swing_add = { AMOUNT = te_pa_relief_swing_rescue }", rescue)
        self.assertIn("change_variable = { name = te_pa_rescues add = 1 }", rescue)

    def test_the_swing(self):
        self.assertEqual(self.values["te_pa_relief_swing_rescue"][1], "5")
        self.assertEqual(self.values["te_pa_relief_swing_fail_full"][1], "-5")
        self.assertEqual(self.values["te_pa_relief_swing_fail_half"][1], "-2.5")
        self.assertEqual(self.values["te_pa_bold_swing_years"][1], "10")
        add = block(RELIEF_EFFECTS, "te_pa_bold_swing_add")
        self.assertIn("name = te_pa_bold_swing_until value = te_pa_bold_swing_until_value", add)
        bold = block("common/script_values/te_pa_goals_values.txt", "te_pa_v_bold")
        self.assertIn("add = te_pa_bold_swing_term", bold)
        self.assertIn("te_pa_bold_swing_on = yes", block(RELIEF_VALUES, "te_pa_bold_swing_term"))

    def test_let_it_fail(self):
        fail = block(RELIEF_EFFECTS, "te_pa_relief_let_fail")
        self.assertIn("te_pa_holdings_scale = { KEEP = te_pa_relief_keep_$SIZE$ }", fail)
        self.assertIn("add_radicals_in_state", fail)
        self.assertIn("te_pa_bold_swing_add = { AMOUNT = te_pa_relief_swing_fail_$SIZE$ }", fail)
        self.assertEqual(self.values["te_pa_relief_keep_full"][1], "0.5")
        self.assertEqual(self.values["te_pa_relief_fail_years_full"][1], "10")
        self.assertIn("te_pa_relief_let_fail = { SIZE = full }", block(RELIEF_EFFECTS, "te_pa_answer_relief_refuse"))
        scale = block(RELIEF_EFFECTS, "te_pa_holdings_scale")
        for holding in ("cartel", "reg", "press", "town", "lab", "found"):
            self.assertIn(f"H = {holding} ", scale)
        # the state ending a line early is Let it fail at half strength, with its price at half
        sa = block("common/scripted_guis/te_pa_sguis.txt", "te_pa_sa_end_relief_sgui")
        self.assertIn("te_pa_relief_end = { VERB = 106 }", sa)
        self.assertIn("te_pa_relief_let_fail = { SIZE = half }", sa)
        sgui = block("common/scripted_guis/te_pa_sguis.txt", "te_pa_sa_end_relief_sgui")
        self.assertIn("te_pa_sa_cost = { SIZE = half }", sgui)

    def test_the_terms(self):
        terms = block(RELIEF_EFFECTS, "te_pa_relief_terms")
        self.assertIn("te_pa_relief_refuses_terms = yes", terms)
        self.assertRegex(terms, r"te_pa_move_why value = 10 \} \}\s*te_pa_move_stand = \{ KIND = relief \}")
        self.assertIn("te_pa_move_grant = { KIND = relief }", terms)
        self.assertEqual(self.values["te_pa_relief_terms_bold"][1], "55")
        self.assertIn("te_pa_boldness_value >= te_pa_relief_terms_bold", block(RELIEF_TRIGGERS,
                                                                               "te_pa_relief_refuses_terms"))
        # te_pa.100's Rescue opens the term's event, with four options; the term's has at most four, its default
        # untriggered
        rescue = next(v for k, v in items(self.events["te_pa.100"][1]) if k == "option")
        self.assertIn("trigger_event", [k for k, _ in walk(rescue)])
        self.assertIn("trigger_event = { id = te_pa.101 popup = yes }", block(RELIEF_EVENTS, "te_pa.100"))
        options = [v for k, v in items(self.events["te_pa.101"][1]) if k == "option"]
        self.assertLessEqual(len(options), 4)
        default = [o for o in options if dict(items(o)).get("default_option") == "yes"]
        self.assertEqual(len(default), 1)
        self.assertNotIn("trigger", dict(items(default[0])))
        self.assertEqual(dict(items(dict(items(self.events["te_pa.101"][1]))["trigger"])).get("te_pa_on"), "yes")

    def test_an_ai_names_no_term(self):
        self.assertNotIn("te_pa_relief_terms", block(RELIEF_EFFECTS, "te_pa_answer_relief_grant"))


class LedgerAndTeardownTest(unittest.TestCase):
    def test_task_8s_codes_sit_in_its_block(self):
        verbs = {int(v) for v in re.findall(r"\bVERB = (\d+)", text(RELIEF_EFFECTS))}
        self.assertTrue(verbs)
        # the late-era holdings' retrenchment cuts are theirs, 280-294 (te_pa_late_values.txt)
        self.assertLessEqual(verbs, set(range(100, 120)) | set(range(280, 295)))
        custom = text("common/customizable_localization/te_pa_custom_loc.txt")
        for verb in verbs:
            self.assertIn(f"localization_key = te_pa_ledger_verb_{verb}\n", custom)

    def test_the_teardown_takes_every_relief_and_lift_modifier(self):
        effects = {**te_pa("common/scripted_effects")}
        teardown = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown")
        self.assertIn("te_pa_gen_relief_remove_all = yes", teardown)
        # te_pa_relief_teardown's body, written into te_pa_teardown
        lists = [dict(items(v)).get("variable") for k, v in walk(effects["te_pa_teardown"][1])
                 if k == "every_in_global_list"]
        self.assertIn("te_pa_lift_states", lists)
        modifiers = set(parse(gen.STATIC_MODIFIERS_OUT))
        relief = {n for n in modifiers if n.startswith(gen.RELIEF_PREFIX)}
        removed = set()
        for name in ("te_pa_gen_relief_remove_all", "te_pa_gen_lift_remove_all"):
            removed |= {v for k, v in walk(effects[name][1]) if k == "remove_modifier"}
        self.assertEqual(relief, removed)
        # the months the rule is off credit nothing
        self.assertLess(teardown.index("te_pa_relief_settle = yes"),
                        teardown.index("set_variable = { name = te_pa_rl_weekly value = 0 }"))

    def test_the_teardown_drops_the_events_figures(self):
        # Review C 8: the events' staged figures go; the swing and the types' multipliers stay, said in § The Rule.
        teardown = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown")
        for var in ("te_pa_rl_ev_cost", "te_pa_rl_ev_bold", "te_pa_rl_terms_firm"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", teardown)
        rule = text("docs/systems/mod_systems/private_actors.md").split("## The Rule", 1)[1]
        for var in ("te_pa_bold_swing", "te_pa_rm_<type>"):
            self.assertIn(var, rule)

    def test_the_clear_settles_and_takes_its_own(self):
        clear = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_clear_firm")
        for call in ("te_pa_relief_settle = yes", "te_pa_gen_relief_remove = yes", "te_pa_relief_lift_off = yes"):
            self.assertIn(call, clear)

    def test_the_self_check_has_its_row(self):
        self.assertIn("| `relief_line_cost`", text(PLAYTEST))
        # the read (te_pa_relief_debug_read's body) is written into the chassis's te_pa_monthly
        self.assertIn("TE_SELF_CHECK OK relief_line_cost", text(CORE_EFFECTS))
        self.assertIn("TE_SELF_CHECK BROKEN relief_line_cost", text(CORE_EFFECTS))

    def test_too_large_to_break_takes_a_second_rescue(self):
        events = text("events/amendment_petition_events.txt")
        self.assertIn("te_pa_holds_twice_rescued = yes", events)
        self.assertEqual(parse(RELIEF_VALUES)["te_pa_relief_rescues_cause"][1], "2")

    def test_a_fossil_firm_under_the_phaseout_scores_survival(self):
        existential = block("common/scripted_triggers/te_pa_core_triggers.txt", "te_pa_existential_law")
        self.assertIn("has_law = law_type:law_managed_fossil_phaseout", existential)
        self.assertIn("var:te_pa_g_f_fossil ?= 1", existential)


if __name__ == "__main__":
    unittest.main()
