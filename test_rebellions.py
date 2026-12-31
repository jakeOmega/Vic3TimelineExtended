"""Rebellions (docs/systems/mod_systems/rebellions.md).

Holds what a mistake would hide: one switch in front of everything, records and modifiers cleared whole, the hooks in
the systems it leans on, the figures typed in the text the script's own, and the model that set them the same as both.
"""
import re
import sys
import unittest
from pathlib import Path

from test_proxy_war import _block, _read

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

import gen_rebellion_ground as ground  # noqa: E402
import rebellion_model as model  # noqa: E402

TRIGGERS = _read("common/scripted_triggers/te_rebellion_triggers.txt")
EFFECTS = _read("common/scripted_effects/te_rebellion_effects.txt")
VALUES = _read("common/script_values/te_rebellion_values.txt")
MODIFIERS = _read("common/static_modifiers/te_rebellion_modifiers.txt")
SGUIS = _read("common/scripted_guis/te_rebellion_sguis.txt")
PULSE = _read("common/on_actions/te_rebellion_on_actions.txt")
ENTRY = _read("common/journal_entries/je_te_rebellions.txt")
EVENTS = _read("events/te_rebellion_events.txt")
WIDGET = _read("gui/journal_entry_widgets/te_rebellions_widget.gui")
DESIGN = (ROOT / "docs/superpowers/specs/2026-12-25-rebellions-design.md").read_text(encoding="utf-8")
LOC = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))
TEXT = dict(re.findall(r'^ ([\w.]*te_reb[\w.]*):0 "(.*)"', LOC, re.M))
ANSWERS = ("hold", "columns", "villages", "relief")


def _names(text):
    return set(re.findall(r"^(te_reb_\w+) = \{", text, re.M))


def _branch(value, trigger):
    """The figures of a value's branch for one answer, in the order they stand."""
    body = re.search(rf"{trigger} = yes\b.*?\}}(.*?)\n\t\}}", _block(VALUES, value), re.S)[1]
    return [float(n) for n in re.findall(r"= (-?[\d.]+)$", body, re.M)]


class SwitchTests(unittest.TestCase):
    def test_every_way_in_reads_the_switch(self):
        for name in ("te_reb_country", "te_reb_stands", "te_reb_fights_now"):
            self.assertIn("te_reb_on = yes", _block(TRIGGERS, name))
        self.assertIn("te_reb_fights_now = yes", _block(TRIGGERS, "te_reb_is_relieved"))
        self.assertIn("te_reb_on = yes", _block(PULSE, "te_reb_uprising_starts"))

    def test_off_ends_a_running_record(self):
        body = _block(PULSE, "te_reb_monthly_country")
        self.assertRegex(body, r"limit = \{ te_reb_on = no \}\s+te_reb_close = yes")
        self.assertIn("has_variable = te_reb_open", body)
        self.assertIn("te_reb_stands = no", _block(ENTRY, "je_te_rebellions"))

    def test_nothing_else_in_the_mod_calls_in(self):
        """While the switch is off, no other file may start a rebellion. Occupation's one start reads it
        (test_occupation.py)."""
        for folder in ("common", "events"):
            for path in (ROOT / folder).rglob("*.txt"):
                if "te_rebel" not in path.name and path.name != "te_occupation_effects.txt":
                    self.assertNotRegex(path.read_text(encoding="utf-8-sig"), r"\bte_reb_start = \{", str(path))


class GameRuleTests(unittest.TestCase):
    def test_one_rule_turns_both_off_and_an_older_save_has_them_on(self):
        rule = _block(_read("common/game_rules/extra_game_rules.txt"), "te_rebellions_rule")
        self.assertIn("default = te_rebellions_enabled", rule)
        for name, rel in (("te_reb_on", "te_rebellion_triggers.txt"), ("te_proxy_war_on", "te_proxy_war_triggers.txt")):
            body = _block(_read(f"common/scripted_triggers/{rel}"), name)
            self.assertIn("NOT = { has_game_rule = te_rebellions_disabled }", body)


class RecordTests(unittest.TestCase):
    def test_every_variable_is_cleared(self):
        code = EFFECTS + EVENTS + SGUIS
        written = set(re.findall(r"set_(?:global_)?variable = (?:\{ name = )?(te_reb_\w+)", code))
        cleared = set(re.findall(r"remove_(?:global_)?variable = (te_reb_\w+)", code))
        timed = set(re.findall(r"variable = \{ name = (te_reb_\w+)(?: value = [\w.:]+)? days = \d+ \}", code))
        # looks, quiet years and the census's wait outlive a record on purpose, and end by themselves
        self.assertEqual(written - cleared - timed, set())
        self.assertEqual(written - cleared, {"te_reb_census_wait",
                                             "te_reb_rest_1", "te_reb_rest_2", "te_reb_rest_3",
                                             # read and dropped by te_pa_org_month
                                             "te_reb_org_beaten"})

    def test_the_census_counts_the_gates_the_start_reads(self):
        """The census says which gate stops an Armed organization, so it must read the start's own."""
        gates = set(re.findall(r"(?m)^te_reb_gate_(\w+) = \{", TRIGGERS))
        census = _block(EFFECTS, "te_reb_census")
        calls = re.findall(r"te_reb_census_gate = \{ GATE = (\w+) A = (\w+) B = (\w+) C = (\w+) \}", census)
        self.assertEqual({call[0] for call in calls}, gates)
        for call in calls:
            self.assertEqual(set(call), gates)
        militant = _block(TRIGGERS, "te_reb_militant")
        self.assertIn("te_reb_gate_wing = yes", militant)
        self.assertIn("te_reb_gate_anger = yes", militant)

    def test_the_ground_s_terms_add_up_on_screen(self):
        """A figure on screen is cut off, not rounded, so each term of where it is heading is a whole number."""
        for name in ("te_reb_h_anger", "te_reb_arms_now", "te_reb_h_abroad", "te_reb_h_answer", "te_reb_h_tired"):
            self.assertRegex(_block(VALUES, name), r"round = yes\s*\}$", name)

    def test_the_switch_takes_what_events_left(self):
        placed = set(re.findall(r"add_modifier = \{ name = (te_reb_\w+)", EVENTS))
        gone = set(re.findall(r"MODIFIER = (te_reb_\w+)", _block(EFFECTS, "te_reb_drop_event_modifiers")))
        self.assertEqual(placed, gone)

    def test_a_country_with_one_state_can_have_one(self):
        """Its only state is its capital, and most countries with a movement ready to rise had just that."""
        body = " ".join(_block(TRIGGERS, "te_reb_can_reach").split())
        self.assertIn("OR = { is_capital = no owner ?= { NOT = { any_scope_state = { is_capital = no } } } }", body)
        ground = " ".join(_block(TRIGGERS, "te_reb_has_ground").split())
        for name in ("te_reb_can_reach", "te_reb_its_land"):
            self.assertIn(f"{name} = yes", ground)
            self.assertIn(f"{name} = yes", _block(EFFECTS, "te_reb_consider"))

    def test_a_seat_leaves_whole(self):
        """Everything the start and the month write on a seat goes with te_reb_leave."""
        seat = set()
        for name in ("te_reb_start", "te_reb_read_movement", "te_reb_seat_step", "te_reb_set_answer", "te_reb_ai_month"):
            body = _block(EFFECTS, name)
            body = re.sub(r"(?:owner|scope:te_reb_mv) = \{ set_variable.*", "", body)
            seat |= set(re.findall(r"set_variable = (?:\{ name = )?(te_reb_\w+)", body))
        gone = set(re.findall(r"remove_variable = (te_reb_\w+)", _block(EFFECTS, "te_reb_leave")))
        # te_reb_seat is the movement's (te_reb_let_go)
        self.assertEqual(seat - gone, {"te_reb_seat"})
        self.assertIn("remove_variable = te_reb_seat", _block(EFFECTS, "te_reb_let_go"))

    def test_an_event_s_mark_on_activism_outlives_the_month(self):
        """The month writes te_reb_act anew from the answer, so a change an event made there would be gone unseen."""
        self.assertNotRegex(EVENTS, r"name = te_reb_act add")
        self.assertIn("add = var:te_reb_act_event", _block(VALUES, "te_reb_act_sum"))
        step = _block(EFFECTS, "te_reb_seat_step")
        self.assertLess(step.index("value = te_reb_act_event_next"), step.index("te_reb_stir = yes"))

    def test_an_event_keeps_ground_held_in_range(self):
        for match in re.finditer(r"name = te_reb_held add = -?\d+ \}\n(.*)", EVENTS):
            self.assertIn("clamp_variable = { name = te_reb_held min = 0 max = 100 }", match[1])

    def test_the_first_event_leaves_an_answer_from_the_panel(self):
        """Its default, a popup left to run out, is Hold the Towns."""
        event = _block(EVENTS, "te_reb.1")
        self.assertIn("te_reb_holds = yes", event[event.index("cancellation_trigger"):event.index("option = {")])

    def test_another_country_s_seat_never_counts_as_ours(self):
        """A conquered seat goes before the month counts seats, and a lost one moves before its other states are dropped."""
        month = _block(EFFECTS, "te_reb_month")
        order = ["te_reb_drop_foreign_seats", "te_reb_seat_month", "te_reb_move_seats", "te_reb_drop_strays",
                 "te_reb_home_month", "te_reb_draw_list"]
        self.assertEqual(sorted(order, key=lambda name: month.index(f"{name} = yes")), order)
        pulse = _block(PULSE, "te_reb_monthly_country")
        self.assertLess(pulse.index("te_reb_month = yes"), pulse.index("te_reb_look_over = yes"))

    def test_a_kind_rests_when_its_movement_is_gone(self):
        clear = _block(EFFECTS, "te_reb_clear")
        self.assertNotIn("te_pa_gen_mv_n", clear)
        self.assertLess(clear.index("te_reb_rest = {"), clear.index("te_reb_leave = yes"))
        self.assertNotIn("te_pa_gen_mv_n", _block(EFFECTS, "te_reb_rest"))

    def test_a_civil_war_brings_the_five_years_too(self):
        joins = _block(EFFECTS, "te_reb_joins_uprising")
        self.assertLess(joins.index("te_reb_rest = { WHO = scope:te_reb_us }"), joins.index("te_reb_leave = yes"))
        # its movement, and its states on both sides
        self.assertEqual(joins.count("name = te_reb_quiet days = 1825"), 3)

    def test_switching_an_answer_off_and_on_keeps_its_months(self):
        """Force costs more the longer it lasts, so only an answer that lasts a month may start the count again."""
        self.assertNotIn("te_reb_since", _block(EFFECTS, "te_reb_set_answer"))
        self.assertNotIn("var:te_reb_since", _block(VALUES, "te_reb_act_goal"))
        step = _block(EFFECTS, "te_reb_seat_step")
        order = ["value = te_reb_since_now", "name = te_reb_answer_was", "name = te_reb_since add = 1", "te_reb_ai_month"]
        self.assertEqual(sorted(order, key=step.index), order)

    def test_a_revolution_s_winner_is_not_left_with_a_stopped_clock(self):
        """An inherited timed variable may never run out, so none of the country's is left as it was."""
        won = _block(_read("common/on_actions/te_civil_war_on_actions.txt"), "te_civil_war_on_won")
        self.assertLess(won.index("te_reb_repair_after_civil_war = yes"), won.index("te_civil_war_clear = yes"))
        repair = _block(EFFECTS, "te_reb_repair_after_civil_war")
        for name in ("te_reb_look", "te_reb_event_wait", "te_reb_campaign_asked"):
            self.assertIn(f"remove_variable = {name}\n", repair)
        for n in (1, 2, 3):
            self.assertIn(f"name = te_reb_rest_{n} value = var:te_reb_rest_{n} days = 1825", repair)

    def test_a_timed_modifier_is_dropped_before_it_is_added(self):
        for text in (EFFECTS, EVENTS):
            for match in re.finditer(r"add_modifier = \{ name = (\w+)", text):
                before = text[:match.start()]
                self.assertRegex(before[max(0, len(before) - 6000):],
                                 rf"MODIFIER = {match[1]} |te_reb_unmark_state = yes", match[1])

    def test_the_entry_carries_the_country_modifiers(self):
        for name in ("cost", "relief", "campaign"):
            self.assertEqual(ENTRY.count(f"modifier = te_reb_{name}_modifier"), 1)
            self.assertNotIn(f"name = te_reb_{name}_modifier", EFFECTS + EVENTS)

    def test_the_step_has_a_rung_for_every_value(self):
        """te_reb_act_step is even, from its min to its max, and each is a literal multiplier."""
        step = _block(VALUES, "te_reb_act_step")
        low, high = (int(re.search(rf"{end} = (-?\d+)", step)[1]) for end in ("min", "max"))
        stir = _block(EFFECTS, "te_reb_stir")
        up = re.findall(r"te_reb_act_m >= (\d+) \}\s+add_modifier = \{ name = te_reb_stirred_modifier months = 2 "
                        r"multiplier = (\d+) \}", stir)
        down = re.findall(r"te_reb_act_m <= -(\d+) \}\s+add_modifier = \{ name = te_reb_calmed_modifier months = 2 "
                          r"multiplier = (\d+) \}", stir)
        self.assertEqual(up, [(str(n), str(n)) for n in range(high, 0, -2)])
        self.assertEqual(down, [(str(n), str(n)) for n in range(-low, 0, -2)])


class HookTests(unittest.TestCase):
    def test_private_actors(self):
        self.assertIn("subtract = te_reb_act_now",
                      _block(_read("common/script_values/te_pa_org_link_values.txt"), "te_pa_org_mob_base_value"))
        self.assertIn("te_reb_fights_now = yes",
                      _block(_read("common/scripted_triggers/te_pa_osa_triggers.txt"), "te_pa_osa_located"))
        self.assertIn("te_reb_fights_now = no",
                      _block(_read("common/scripted_triggers/te_pa_orgv_c_triggers.txt"), "te_pa_orgv_can_parallel"))
        self.assertIn("te_pa_org_rebel_month",
                      _block(_read("common/scripted_triggers/te_pa_org_triggers.txt"), "te_pa_org_open_arm"))
        osa = _read("common/scripted_effects/te_pa_osa_effects.txt")
        self.assertIn("te_reb_is_relieved = no", _block(osa, "te_pa_org_ai_armed"))
        self.assertIn("te_pa_orgv_c_parallel_break = yes", _block(osa, "te_pa_osa_sweep"))
        self.assertIn("te_pa_orgv_c_parallel_break = yes", _block(EFFECTS, "te_reb_start"))

    def test_the_beaten_organization(self):
        """The mark the end leaves is read, and dropped, in Private Actors' own month."""
        self.assertIn("name = te_reb_org_beaten", _block(EFFECTS, "te_reb_beaten"))
        org = _read("common/scripted_effects/te_pa_org_effects.txt")
        month = _block(org, "te_pa_org_month")
        self.assertRegex(month, r"remove_variable = te_reb_org_beaten\s+te_pa_org_rebellion_lost = yes")
        lost = _block(org, "te_pa_org_rebellion_lost")
        self.assertIn("te_pa_org_h_zero = { H = arm }", lost)
        self.assertNotIn("te_pa_griev", lost)

    def test_the_others(self):
        self.assertIn("add = te_reb_resent", _block(_read("common/script_values/te_ct_values.txt"), "te_ct_resent_gain"))
        colony = _block(_read("common/script_values/colonial_empire_values.txt"), "colonial_stability_term_independence_orgs")
        self.assertIn("max = te_reb_colony_drain", colony)

    def test_the_war_takes_the_record(self):
        for hook in ("on_revolution_start", "on_secession_start"):
            self.assertIn("te_reb_uprising_starts", _block(PULSE, hook))
        for hook in ("on_civil_war_won", "on_secession_end"):
            self.assertIn("te_reb_civil_war_over", _block(PULSE, hook))
        self.assertIn("te_reb_veterans_modifier", _block(PULSE, "te_reb_civil_war_over"))
        # a secession's war may be found only from its country's side
        in_war = _block(TRIGGERS, "te_reb_in_civil_war")
        self.assertIn("civil_war ?= {", in_war)
        self.assertIn("political_movement ?= { this = scope:te_reb_t_mv }", in_war)
        # a revolution at full progress that never broke out leaves the seat its record (Moluccas, 2026-12-31)
        month = _block(EFFECTS, "te_reb_seat_month")
        limit = month[:month.index("BROKEN reb_civil_war_handover")].rsplit("limit = {", 1)[1]
        self.assertIn("te_reb_in_civil_war = yes", limit)
        self.assertIn("owner = { nd_in_civil_war = yes }", limit)
        # a colony's war of independence ends in its own record
        self.assertIn("remove_modifier = te_reb_veterans_modifier",
                      _block(_read("common/scripted_effects/decolonization_war_effects.txt"), "decol_iw_clear_slot"))


class PanelTests(unittest.TestCase):
    def test_the_four_answers(self):
        for number, name in enumerate(ANSWERS):
            self.assertIn(f"te_reb_set_answer = {{ N = {number} }}", _block(SGUIS, f"te_reb_answer_{name}_sgui"))
            self.assertIn(f"GetScriptedGui('te_reb_answer_{name}_sgui')", WIDGET)
        # the garrisons' standing order is the one more
        self.assertEqual(SGUIS.count("ai_is_valid = { always = no }"), len(_names(SGUIS)) + 1)


class TextTests(unittest.TestCase):
    def test_every_key_of_the_panel_has_text(self):
        for key in set(re.findall(r'(?:text|tooltip) = "(te_reb_\w+)"', WIDGET)):
            self.assertIn(key, TEXT)

    def test_reads_no_people(self):
        """The text names a place and a movement, never whose people the rebels are."""
        for key, text in TEXT.items():
            self.assertNotRegex(text, r"GetCulture|GetReligion|GetAdjective\b", key)

    def test_the_answers(self):
        act = {"columns": "te_reb_columns", "villages": "te_reb_villages", "relief": "te_reb_relieves"}
        for name, (at_once, after) in model.ACT.items():
            text = TEXT[f"te_reb_answer_{name}_tt"]
            if name != "columns":
                self.assertIn(f"#G {model.OFF_BASE}#!", text)
            if name in act:
                for figure in (at_once, after):
                    self.assertIn(f"{abs(round(figure * 100))}%#!", text)
        for name, size in (("columns", model.OFF_COLUMNS), ("villages", model.OFF_VILLAGES)):
            for reach in (model.REACH_MIN, 1):
                self.assertIn(f"#G {round(model.OFF_BASE + size * reach + 0.01)}#!", TEXT[f"te_reb_answer_{name}_tt"])

    def test_the_events(self):
        """An event's own figures: "X rises by N" is the change_variable beside it."""
        words = {"te_reb_held": r"\[concept_te_reb_ground\]", "te_reb_act_event": "The movement's .*?"}
        seen = 0
        for key, body in re.findall(r"text = (te_reb\.[\w.]+_tt)\n(.*?)\n\t\t\}", EVENTS, re.S):
            for var, change in re.findall(r"change_variable = \{ name = (te_reb_held|te_reb_act_event) add = (-?\d+) \}", body):
                verb = "falls" if change.startswith("-") else "rises"
                self.assertRegex(TEXT[key], rf"{words[var]} {verb} by #[GR] {change.lstrip('-')}%?#!", f"{key}: {var}")
                seen += 1
        self.assertGreater(seen, 15)


class ModelTests(unittest.TestCase):
    """scripts/analysis/rebellion_model.py runs on the script's own figures."""

    def test_its_figures_are_the_script_s(self):
        self.assertIn("te_reb_start = { HELD = te_reb_start_held }", _block(EFFECTS, "te_reb_consider"))
        self.assertIn(f"value = {model.START}\n", _block(VALUES, "te_reb_start_held"))
        self.assertIn(f"multiply = {model.ANGER}\n", _block(VALUES, "te_reb_h_anger"))
        self.assertIn(f"multiply = {model.ARMS}\n", _block(VALUES, "te_reb_arms_now"))
        pace = _block(VALUES, "te_reb_next")
        self.assertRegex(pace, rf"min = \{{\s+value = -{model.DOWN}\s+add = te_reb_push\s")
        self.assertIn(f"max = {model.UP}\n", pace)
        for name, rate in (("te_reb_push", model.PUSH), ("te_reb_fc_push", model.PUSH),
                           ("te_reb_fc_push_half", model.PUSH / 2)):
            self.assertRegex(_block(VALUES, name), rf"multiply = {rate:g}\s+max = {model.PUSH_MOST}\s")
        for name, size in (("columns", model.OFF_COLUMNS), ("villages", model.OFF_VILLAGES)):
            self.assertRegex(_block(VALUES, f"te_reb_off_{name}"), rf"multiply = {size}\s+add = {model.OFF_BASE}\s")
        self.assertRegex(_block(VALUES, "te_reb_villages_anger"),
                         rf"value = te_reb_fc_push\s+multiply = {model.AI_PUSH}\s")
        tired = _block(VALUES, "te_reb_h_tired")
        self.assertIn(f"subtract = {model.TIRED_FROM}\n", tired)
        self.assertIn(f"multiply = -{model.TIRED}\n", tired)
        self.assertIn(f"multiply = {model.HELD_ACT * 100:g}\n", _block(VALUES, "te_reb_act_sum"))
        self.assertIn(f"max = {model.FADE * 100:g}\n", _block(VALUES, "te_reb_act_next"))
        for name, trigger in (("columns", "te_reb_columns"), ("villages", "te_reb_villages"), ("relief", "te_reb_relieves")):
            slope, first = _branch("te_reb_act_goal", trigger) if name != "relief" else (
                -0.833, -float(re.search(r"subtract = (\d+)", _block(VALUES, "te_reb_act_goal"))[1]))
            at_once, after = model.ACT[name]
            self.assertAlmostEqual(first, at_once * 100, places=6)
            self.assertAlmostEqual(first + slope * model.FULL_AFTER, after * 100, delta=0.02)
        self.assertIn("multiply = -0.833\n", _block(VALUES, "te_reb_act_goal"))
        month = _block(EFFECTS, "te_reb_seat_step")
        for line in (f"var:te_reb_held <= {model.BEATEN_AT} ", f"var:te_reb_low >= {model.BEATEN_FOR}\n",
                     f"var:te_reb_months >= {model.BEATEN_AGE}\n", f"var:te_reb_anger < {model.CALM_AT} ",
                     f"var:te_reb_calm >= {model.CALM_FOR}\n", f"var:te_reb_held >= {model.SPREAD_AT}\n",
                     f"var:te_reb_held < {model.DRAW_BACK_AT}\n", f"min = 0 max = {model.BUILD_MONTHS} "):
            self.assertIn(line, month)
        ai = _block(EFFECTS, "te_reb_ai_month")
        for line in (f"var:te_reb_months >= {model.AI_FROM}\n", f"te_reb_if_columns <= {model.AI_ONE_CAMPAIGN} ",
                     f"te_reb_base_anger <= {model.AI_RELIEF}\n", f"te_reb_villages_anger < {model.AI_VILLAGES}\n",
                     f"days = {model.AI_KEEPS // 12 * 365} "):
            self.assertIn(line, ai)

    def test_the_ai_affords_relief(self):
        cost = re.search(r"country_authority_cost_add = (\d+)", _block(MODIFIERS, "te_reb_relief_modifier")).group(1)
        self.assertIn(f"owner = {{ authority >= {cost} }}", _block(TRIGGERS, "te_reb_ai_can_relieve"))
        ai = _block(EFFECTS, "te_reb_ai_month")
        self.assertEqual(ai.count("te_reb_ai_can_relieve = yes"), ai.count("te_reb_set_answer = { N = 3 }"))

    def test_the_design_s_table(self):
        rows = [[cell.strip() for cell in line.strip("| ").split("|")] for line in DESIGN.splitlines()
                if re.match(r"\| 0\.\d+, ", line)]
        written = [(row[0], [cell.replace("within 1", "in 0") for cell in row[1:]]) for row in rows]
        order = list(model.ACT)
        self.assertEqual(order, ["hold", "relief", "columns", "villages"])
        self.assertEqual(written, [(f"{c[0]:.2f}, {c[1]}, {c[2]}, {c[3]}", cells) for c, cells in model.table()])

    def test_no_answer_is_best_everywhere(self):
        def score(cell):
            return 100 if "war" in cell else 50 if "held" in cell else float(cell.split()[-1])

        best = {min(range(4), key=lambda i, cells=cells: score(cells[i])) for _, cells in model.table()}
        self.assertGreater(len(best), 1)

    def test_the_ai_starts_no_civil_war(self):
        for case in model.CASES:
            for reach in (0.3, 0.6, 1):
                self.assertNotEqual(model.run(case, reach, "ai")[0], "war", (case, reach))


class ForecastTests(unittest.TestCase):
    """The word under each answer (te_reb_fc_*)."""

    def test_its_figures_are_the_model_s(self):
        for name, (at_once, after) in model.ACT.items():
            held, anger = _block(VALUES, f"te_reb_fc_held_{name}"), _block(VALUES, f"te_reb_fc_anger_{name}")
            building = model.BUILD_MONTHS if name == "villages" else 0
            self.assertIn(f"subtract = {model.DOWN * (model.FULL_AFTER - building):g}\n", held)
            self.assertIn(f"add = {model.UP * model.FULL_AFTER:g}\n", held)
            self.assertIn(f"multiply = {model.HELD_ACT}\n", anger)
            if after:
                self.assertIn(f"add = {after * model.ANGER:g}\n", held)
                self.assertIn(f"add = {at_once:g}\n", anger)
                self.assertIn(f"multiply = {(after - at_once) / model.FULL_AFTER:.5f}\n", anger)
            words = _block(VALUES, f"te_reb_fc_v_{name}")
            self.assertIn(f"te_reb_fc_anger_{name} >= {model.WAR_LOOMS}", words)
            self.assertIn(f"te_reb_fc_held_{name} <= {model.BEATEN_AT}", words)
            self.assertIn(f"te_reb_fc_anger_{name} < {model.CALM_AT}", words)

    def test_it_agrees_with_the_months(self):
        """It never calls a war beaten or calm, and never misses one that comes within two years."""
        for case in model.CASES:
            base, wing, ground, abroad = case
            for reach in (0.3, 0.6, 1):
                for answer in model.ACT:
                    with self.subTest(case=case, reach=reach, answer=answer):
                        end, years, _ = model.run(case, reach, answer)
                        word, _, _ = model.forecast(answer, base + model.HELD_ACT * model.START, 0, model.START,
                                                    model.ANGER * base + model.ARMS * wing + ground, abroad, reach, 0)
                        if end == "war" and years <= 2:
                            self.assertEqual(word, "war")
                        if word in ("beaten", "calm"):
                            self.assertEqual(end, word)
                            # two years, or a slower one that the Ground Held is falling to all the while
                            self.assertLessEqual(years, 6)

    def test_every_answer_has_its_word(self):
        for name in ANSWERS:
            self.assertIn(f'text = "te_reb_fc_word_{name}"', WIDGET)
            for word in range(4):
                self.assertIn(f"ScriptValue('te_reb_fc_v_{name}'), '(CFixedPoint){word}'", TEXT[f"te_reb_fc_word_{name}"])


class GroundTests(unittest.TestCase):
    def test_table(self):
        text = (ROOT / "common/scripted_triggers/te_reb_ground_generated.txt").read_text(encoding="utf-8-sig")
        listed = re.findall(r"state_region = s:(STATE_\w+)", text)
        self.assertEqual(len(listed), len(set(listed)))
        self.assertTrue(set(listed) <= set(ground.land_regions()))
        tiers = {n: re.findall(r"s:(STATE_\w+)", _block(text, f"te_reb_ground_{n}")) for n, _, _ in ground.TIERS}
        self.assertEqual(ground.render(tiers), text)
        self.assertGreater(len(tiers["hard"]), 40)

    def test_score(self):
        terrains = {1: "mountain", 2: "plains", 3: "ocean"}
        self.assertEqual(ground.score([1, 2, 3], terrains), 0.5)
        self.assertEqual(ground.tiers({"STATE_A": [1], "STATE_B": [2]}, terrains),
                         {"hard": ["STATE_A"], "rough": [], "broken": []})


if __name__ == "__main__":
    unittest.main()
