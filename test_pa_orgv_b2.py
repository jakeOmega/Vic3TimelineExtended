"""Private Actors organizations, slice B2: violence against civilians, its six-month window and its costs (D1 to D6),
Protect, the AI's answer and the cultural majority's organization (docs/superpowers/specs/2026-12-01-pa-organizations-
design.md § 13.3, § 10.5, § 15 step 3, § 16, § 21.18, § 21.19).

pa_identity_audit holds the deed to the owner's identity bar (the victims chosen by standing alone, each act passing
the iterated pop's own culture and religion; the state's actions reading no people at all). This file pins the rest:

- the design's figures, one named value each (§ 13.3's table, the deed, Protect), and the literals the engine needs
  where it takes no script value (the kill's percent, the flight's ratio, the tolerated unrest's 1642 days);
- the gate (Armed, the wing at 10, once in two years, no pledge, not frozen, affordable, one window a country, a state
  whose victims are 5% of it) and the kit (the generated te_pa_gen_org_civilian, ORG_CIVILIAN_VIOLENCE's three types,
  each hosted);
- the window: what opening it writes, closing it drops; tolerated is Favored at the deed or nothing done (a Python
  model); D1's cap of two tolerated deeds; the verdict's two columns;
- the wiring: the verb lists, the monthly verdict, the state pulse, the rule's teardown and resume, the AI quarter's
  step 3, the actions that count as acting, Protect's one refresh site, Invest Here and the concession's Trouble;
- the event, the alert and the ledger's codes 450 to 453;
- the two self-checks, each able to fail and each once a game.

Run: .venv/bin/python -m pytest test_pa_orgv_b2.py -q
"""

import itertools
import re
import sys
import unittest
from pathlib import Path

from test_pa_org import block, items, parse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import private_actors_config as cfg  # noqa: E402

B2_VALUES = "common/script_values/te_pa_orgv_b2_values.txt"
B2_TRIGGERS = "common/scripted_triggers/te_pa_orgv_b2_triggers.txt"
B2_EFFECTS = "common/scripted_effects/te_pa_orgv_b2_effects.txt"
OSA_EFFECTS = "common/scripted_effects/te_pa_osa_effects.txt"
ORGV_EFFECTS = "common/scripted_effects/te_pa_orgv_effects.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
TRUST_EFFECTS = "common/scripted_effects/te_pa_trust_effects.txt"
EVENTS = "events/te_pa_org_events.txt"
MODIFIERS = "common/static_modifiers/te_pa_modifiers.txt"


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def flat(rel: str, name: str) -> str:
    return re.sub(r"\s+", " ", block(rel, name))


def value(name: str):
    """A plain named value of the B2 values file."""
    got = dict((k, v) for k, _op, v in items(parse(B2_VALUES)))[name]
    return float(got)


# ---------------------------------------------------------------------------
# The figures (§ 13.3, § 10.5, § 21.19)
# ---------------------------------------------------------------------------

# The design's first guesses, each a named value so a play-test can move it.
FIGURES = {
    "te_pa_org_victim_line": 40, "te_pa_org_accepted_line": 80,
    "te_pa_orgv_d_arm_min": 10, "te_pa_orgv_d_years_months": 24, "te_pa_orgv_d_roll": 20,
    "te_pa_orgv_d_share_min": 0.05, "te_pa_orgv_d_kill_share": 0.005, "te_pa_orgv_d_flee_share": 0.03,
    "te_pa_org_deed_window_months": 6,
    "te_pa_org_d1_rel_now": -5, "te_pa_org_d1_rel_more": -15, "te_pa_org_d1_infamy": 5,
    "te_pa_cn_t_org_unrest": 20, "te_pa_org_d3_now": 0.2, "te_pa_org_d3_more": 0.1, "te_pa_org_d4_accepted": 0.05,
    "te_pa_org_d6_griev": 2, "te_pa_org_d6_outrage": 15, "te_pa_org_d6_favor": 5,
    "te_pa_osa_protect_months": 24, "te_pa_osa_protect_authority": 50,
}


class FiguresTest(unittest.TestCase):
    def test_each_figure_is_the_designs(self):
        for name, want in FIGURES.items():
            with self.subTest(name=name):
                self.assertEqual(value(name), want)

    def test_the_engines_literals_match_their_values(self):
        strike = flat(B2_EFFECTS, "te_pa_orgv_d_strike")
        # kill_population_percent_in_state and move_partial_pop take literals: each matches its named value
        self.assertIn(f"percent = {value('te_pa_orgv_d_kill_share'):g}", strike)
        self.assertIn(f"population_ratio = {value('te_pa_orgv_d_flee_share'):g}", strike)
        # D3 at the deed and at the verdict, D4, by their values
        self.assertIn("add_radicals_in_state = { value = te_pa_org_d3_now", strike)
        tolerated = flat(B2_EFFECTS, "te_pa_org_d_tolerated")
        self.assertIn("add_radicals_in_state = { value = te_pa_org_d3_more", tolerated)
        self.assertIn("add_radicals_in_state = { value = te_pa_org_d4_accepted", tolerated)
        self.assertIn(f"change_infamy = {value('te_pa_org_d1_infamy'):g}", tolerated)
        self.assertIn(f"value = {value('te_pa_org_d1_rel_more'):g} }}", tolerated)
        self.assertIn(f"value = {value('te_pa_org_d1_rel_now'):g} }}", strike)

    def test_d2_lasts_two_and_a_half_years_or_five_from_the_deed(self):
        # at the deed short_modifier_time (913 days); at a tolerated verdict re-added for five years from the deed,
        # less the window's 183 days already gone
        self.assertIn("add_modifier = { name = te_pa_org_unrest days = short_modifier_time }",
                      flat(B2_EFFECTS, "te_pa_orgv_d_strike"))
        self.assertIn("add_modifier = { name = te_pa_org_unrest days = 1642 }",
                      flat(B2_EFFECTS, "te_pa_org_d_tolerated"))
        self.assertEqual(1642, 1825 - 183)
        # each re-add removes the old copy first (a same-name add_modifier stacks)
        for name in ("te_pa_orgv_d_strike", "te_pa_org_d_tolerated"):
            body = flat(B2_EFFECTS, name)
            self.assertLess(body.index("remove_modifier_if_exists_effect = { MODIFIER = te_pa_org_unrest }"),
                            body.index("add_modifier = { name = te_pa_org_unrest"))

    def test_the_modifiers(self):
        mods = parse(MODIFIERS)
        want = {
            "te_pa_org_unrest": {"state_construction_mult": -0.25, "state_migration_pull_mult": -0.5,
                                 "building_throughput_add": -0.05},
            "te_pa_org_deed_ig_cost": {"interest_group_approval_add": -2},
            "te_pa_org_patron_blame": {"country_legitimacy_base_add": -10},
            # a capacity held, at a multiplier of the authority the states under Protect hold (50 each)
            "te_pa_osa_protect_auth": {"country_authority_cost_add": 1},
        }
        for name, fields in want.items():
            got = {k: float(v) for k, _op, v in items(mods[name][1]) if k != "icon"}
            with self.subTest(name=name):
                self.assertEqual(got, fields)


# ---------------------------------------------------------------------------
# The gate and the kit (§ 13.3 condition 5)
# ---------------------------------------------------------------------------

class GateTest(unittest.TestCase):
    def test_the_kit_is_the_hierarchy_of_peoples_at_armed(self):
        self.assertEqual(cfg.ORG_CIVILIAN_VIOLENCE,
                         ("movement_fascist", "movement_pro_slavery", "movement_cultural_majority"))
        kit = flat(B2_TRIGGERS, "te_pa_orgv_kit_deed")
        self.assertIn("te_pa_gen_org_civilian = yes", kit)
        self.assertIn("te_pa_v_stage = 4", kit)
        gen = flat("common/scripted_triggers/te_pa_gen_triggers.txt", "te_pa_gen_org_civilian")
        for mv in cfg.ORG_CIVILIAN_VIOLENCE:
            with self.subTest(type=mv):
                self.assertIn(f"is_political_movement_type = {mv}", gen)
                # every type that carries it is hosted (B2 hosts the cultural majority's organization)
                self.assertIn(mv, cfg.MA_HOSTED)

    def test_the_gate(self):
        can = flat(B2_TRIGGERS, "te_pa_orgv_can_deed")
        for test in ("te_pa_orgv_kit_deed = yes", "te_pa_v_arm >= te_pa_orgv_d_arm_min",
                     "te_pa_osa_pledge_running = no", "te_pa_org_frozen = no",
                     "te_pa_orgv_v_deed <= te_pa_orgv_deed_since", "te_pa_orgv_affordable = yes",
                     "NOT = { has_variable = te_pa_c_deed_until }", "any_scope_state = { te_pa_orgv_d_state_ok = yes }"):
            with self.subTest(test=test):
                self.assertIn(test, can)
        state = flat(B2_TRIGGERS, "te_pa_orgv_d_state_ok")
        for test in ("is_incorporated = yes", "te_pa_osa_v_st_protect <= te_history_month_index",
                     "te_pa_orgv_d_victims >= te_pa_orgv_d_floor"):
            self.assertIn(test, state)
        # its own roll, so a turn whose roll fails spends nothing and passes on
        # the deed (te_pa_orgv_deed's body) inside its roll
        self.assertIn("random = { chance = te_pa_orgv_d_roll clear_saved_scope = te_pa_orgv_d_st",
                      flat(B2_EFFECTS, "te_pa_orgv_do_deed"))
        # condition 1: nothing but the turn's dispatcher reaches the deed
        callers = [p for p in (ROOT / "common").rglob("*.txt") if "clear_saved_scope = te_pa_orgv_d_st" in p.read_text("utf-8-sig")]
        self.assertEqual([p.name for p in callers], ["te_pa_orgv_b2_effects.txt"])
        self.assertNotIn("te_pa_orgv_do_deed", text(EVENTS))
        self.assertNotIn("te_pa_orgv_do_deed", text("common/scripted_guis/te_pa_osa_sguis.txt"))

    def test_the_state_is_chosen_by_its_victims_and_the_victims_by_standing(self):
        deed = flat(B2_EFFECTS, "te_pa_orgv_do_deed")
        self.assertIn("order_by = te_pa_orgv_d_victims", deed)
        self.assertIn("limit = { te_pa_orgv_d_state_ok = yes }", deed)
        victims = flat(B2_VALUES, "te_pa_orgv_d_victims")
        self.assertIn("limit = { pop_acceptance < te_pa_org_victim_line }", victims)
        strike = flat(B2_EFFECTS, "te_pa_orgv_d_strike")
        self.assertEqual(strike.count("limit = { pop_acceptance < te_pa_org_victim_line }"), 2)
        # slaves never flee (move_partial_pop would free them)
        self.assertIn("NOT = { is_pop_type = slaves }", strike)
        # the census is told of the deaths before the kills
        self.assertLess(strike.index("te_demog_note_kills"), strike.index("kill_population_percent_in_state"))


# ---------------------------------------------------------------------------
# The window (§ 21.19)
# ---------------------------------------------------------------------------

def tolerated(favored: bool, acted: bool) -> bool:
    """§ 13.3: tolerated where the organization was Favored when it acted, or nothing was done within six months."""
    return favored or not acted


class WindowTest(unittest.TestCase):
    def test_tolerated_model(self):
        body = flat(B2_TRIGGERS, "te_pa_org_deed_tolerated")
        self.assertEqual(body.strip(),
                         "OR = { var:te_pa_c_deed_favored ?= 1 NOT = { var:te_pa_c_deed_acted ?= 1 } }")
        for favored, acted in itertools.product((False, True), repeat=2):
            want = tolerated(favored, acted)
            script = favored or not acted
            with self.subTest(favored=favored, acted=acted):
                self.assertEqual(script, want)
        self.assertFalse(tolerated(False, True))

    def test_open_writes_what_close_drops(self):
        opened = block(B2_EFFECTS, "te_pa_orgv_d_open")
        # the window's variables: the open's, and the largest group's destination the strike stores for the text
        set_vars = set(re.findall(r"set_variable = \{ name = (te_pa_c_deed_\w+)",
                                  opened + block(B2_EFFECTS, "te_pa_orgv_d_strike")))
        closed = block(B2_EFFECTS, "te_pa_org_deed_verdict")
        dropped = set(re.findall(r"te_pa_drop = \{ VAR = (te_pa_c_deed_\w+) \}", closed))
        self.assertTrue(set_vars)
        self.assertEqual(set_vars - {"te_pa_c_deed_favored"}, dropped - {"te_pa_c_deed_favored"})
        self.assertIn("te_pa_c_deed_favored", dropped)
        self.assertIn("clear_variable_list = te_pa_c_deed_kin", closed)
        # the window is on the country (scope:te_pa_home), six months long
        self.assertIn("name = te_pa_c_deed_until value = te_pa_org_deed_window_end", opened)
        self.assertIn("te_pa_org_deed_window_months", block(B2_VALUES, "te_pa_org_deed_window_end"))

    def test_the_verdict_reads_its_end_and_closes(self):
        monthly = flat(B2_EFFECTS, "te_pa_org_deed_monthly")
        self.assertIn("var:te_pa_c_deed_until <= te_history_month_index", monthly)
        verdict = flat(B2_EFFECTS, "te_pa_org_deed_verdict")
        self.assertIn("limit = { te_pa_org_deed_tolerated = yes } te_pa_org_d_tolerated = yes te_pa_org_d6 = yes "
                      "te_pa_org_d_verdict_line = { VERB = 452 }", verdict)
        self.assertIn("else = { te_pa_org_d6 = yes te_pa_org_d_verdict_line = { VERB = 453 } }", verdict)
        # it closes last (te_pa_org_deed_close's body): the record's fields dropped, then its scopes cleared
        self.assertTrue(verdict.rstrip().endswith(
            "te_pa_drop = { VAR = te_pa_c_deed_dest } clear_saved_scope = te_pa_org_d_st "
            "clear_saved_scope = te_pa_org_d_author"))
        self.assertLess(verdict.index("VERB = 453"), verdict.index("clear_variable_list = te_pa_c_deed_kin"))
        # D6 by the verdict: Grievance and outrage where tolerated, Favor where acted
        one = flat(B2_EFFECTS, "te_pa_org_d6")
        self.assertIn("te_pa_org_deed_tolerated = yes", one)
        self.assertIn("change_variable = { name = te_pa_griev add = te_pa_org_d6_griev }", one)
        self.assertIn("te_pa_orgv_outrage = { TO = te_pa_org_d6_outrage_after }", one)
        self.assertIn("te_pa_favor_set = { BY = te_pa_org_d6_favor WHY = earned }", one)
        self.assertIn("te_pa_gen_org_arch = 3", flat(B2_EFFECTS, "te_pa_org_d6"))

    def test_d1_counts_two_tolerated_deeds_at_most(self):
        # a kin or receiving country keeps the countries it has counted a tolerated deed against once (rel_1) and
        # twice (rel_2); once twice, neither the deed's -5 nor the verdict's -15 is applied again: -40 at most
        rel = flat(B2_EFFECTS, "te_pa_org_d_tolerated")
        self.assertIn("NOT = { is_target_in_variable_list = { name = te_pa_deed_rel_2 target = scope:te_pa_home } }", rel)
        self.assertIn("add_to_variable_list = { name = te_pa_deed_rel_2 target = scope:te_pa_home }", rel)
        self.assertIn("add_to_variable_list = { name = te_pa_deed_rel_1 target = scope:te_pa_home }", rel)
        for name in ("te_pa_orgv_d_strike", "te_pa_orgv_d_receiver"):
            self.assertIn("is_target_in_variable_list = { name = te_pa_deed_rel_2 target = scope:te_pa_home }",
                          flat(B2_EFFECTS, name))
        # the model: two tolerated deeds reach -40, a third adds nothing
        total, counted = 0, 0
        for _ in range(3):
            if counted < 2:
                total += FIGURES["te_pa_org_d1_rel_now"] + FIGURES["te_pa_org_d1_rel_more"]
                counted += 1
        self.assertEqual(total, -40)


# ---------------------------------------------------------------------------
# The wiring
# ---------------------------------------------------------------------------

class WiringTest(unittest.TestCase):
    def test_the_verb_lists(self):
        act = block(ORGV_EFFECTS, "te_pa_orgv_act")
        power = re.search(r"var:te_pa_goal \?= 305 \}(.*?)else_if", act, re.S).group(1)
        defend = re.search(r"var:te_pa_goal \?= 308 \}(.*)", act, re.S).group(1)
        self.assertLess(power.index("V = assn_leader"), power.index("V = deed"))
        self.assertLess(power.index("V = deed"), power.index("V = attack"))
        self.assertLess(defend.index("V = street_fight"), defend.index("V = deed"))

    def test_the_month_the_state_pulse_and_the_rule(self):
        core = flat(CORE_EFFECTS, "te_pa_monthly")
        self.assertLess(core.index("te_pa_osa_month_end = yes"), core.index("te_pa_org_deed_monthly = yes"))
        self.assertIn("te_pa_osa_protect_state_monthly = yes", text(TRUST_EFFECTS))
        self.assertIn("has_variable = te_pa_st_protect_until", flat(CORE_EFFECTS, "te_pa_resume_world"))
        self.assertIn("te_pa_osa_protect_state_resume = yes", flat(ORGV_EFFECTS, "te_pa_orgv_state_resume"))
        teardown = flat(OSA_EFFECTS, "te_pa_osa_teardown")
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_pa_org_patron_blame }", teardown)
        self.assertIn("remove_modifier = te_pa_osa_protect_auth", teardown)
        self.assertIn("te_pa_drop = { VAR = te_pa_c_protect_auth }", teardown)
        self.assertIn("te_pa_month_shift = { VAR = te_pa_c_deed_until }", flat(OSA_EFFECTS, "te_pa_osa_resume"))
        for mod in ("te_pa_org_patron_blame", "te_pa_org_deed_ig_cost", "te_pa_org_unrest"):
            self.assertIn(mod, teardown)                 # te_pa_org_deed_teardown's body, written into it

    def test_protect_has_one_refresh_site(self):
        refresh = flat(OSA_EFFECTS, "te_pa_osa_refresh")
        self.assertIn("remove_modifier = te_pa_osa_protect_auth", refresh)
        self.assertIn("add_modifier = { name = te_pa_osa_protect_auth multiplier = var:te_pa_c_protect_auth }", refresh)
        sites = [p for p in (ROOT / "common").rglob("*.txt")
                 if "name = te_pa_osa_protect_auth" in p.read_text("utf-8-sig")]
        self.assertEqual([p.name for p in sites], ["te_pa_osa_effects.txt"])
        self.assertIn("has_variable = te_pa_c_protect_auth", flat(OSA_EFFECTS, "te_pa_osa_month_end"))
        total = flat(B2_VALUES, "te_pa_osa_protect_auth_total")
        self.assertIn("add = te_pa_osa_protect_authority", total)
        self.assertIn("te_pa_osa_protect", flat("common/scripted_guis/te_pa_osa_sguis.txt", "te_pa_osa_protect_sgui"))

    def test_the_actions_that_count_as_acting(self):
        for action in ("te_pa_osa_ban", "te_pa_osa_prosecute", "te_pa_osa_sweep"):
            with self.subTest(action=action):
                self.assertIn("te_pa_osa_deed_acted_if = yes", flat(OSA_EFFECTS, action))
        self.assertIn("set_variable = { name = te_pa_c_deed_acted value = 1 }", flat(B2_EFFECTS, "te_pa_osa_protect"))
        # Emergency Measures, Offer Terms and an Inquiry do not count (§ 13.3: Prosecute, Ban, Sweep or Protect)
        for action in ("te_pa_osa_em_on", "te_pa_osa_terms", "te_pa_osa_inquiry"):
            with self.subTest(action=action):
                self.assertNotIn("te_pa_osa_deed_acted_if", flat(OSA_EFFECTS, action))

    def test_the_ai_step_three(self):
        quarter = flat(OSA_EFFECTS, "te_pa_org_ai_quarter")
        self.assertLess(quarter.index("te_pa_org_ai_unpair = yes"), quarter.index("te_pa_org_ai_deed = yes"))
        self.assertLess(quarter.index("te_pa_org_ai_deed = yes"), quarter.index("te_pa_org_ai_armed = yes"))
        self.assertIn("has_variable = te_pa_c_deed_until", quarter)
        ai = flat(B2_EFFECTS, "te_pa_org_ai_deed")
        order = [ai.index(x) for x in ("var:te_pa_ig_gov ?= 1", "te_pa_osa_prosecute = yes", "te_pa_osa_ban = yes",
                                       "te_pa_osa_protect = yes")]
        self.assertEqual(order, sorted(order))
        self.assertIn("NOT = { var:te_pa_c_deed_favored ?= 1 }", ai)

    def test_invest_here_and_trouble(self):
        fv = text("common/scripted_triggers/te_pa_favor_triggers.txt")
        self.assertIn("scope:te_pa_fv_inv_st ?= { NOT = { has_modifier = te_pa_org_unrest } }",
                      re.sub(r"\s+", " ", block("common/scripted_triggers/te_pa_favor_triggers.txt",
                                                "te_pa_fv_inv_open")))
        self.assertIn("te_pa_fv_inv_no_unrest_tt", fv)
        self.assertIn("if = { limit = { has_modifier = te_pa_org_unrest } add = te_pa_cn_t_org_unrest }",
                      flat("common/script_values/te_pa_abroad_values.txt", "te_pa_cn_trouble_value"))


# ---------------------------------------------------------------------------
# The event, the alert, the ledger
# ---------------------------------------------------------------------------

class ShowTest(unittest.TestCase):
    def test_the_attacks_event(self):
        events = parse(EVENTS)
        three = events["te_pa_org.3"][1]
        options = [v for k, _op, v in items(three) if k == "option"]
        self.assertEqual(len(options), 5)
        defaults = [o for o in options if dict((k, v) for k, _op, v in items(o)).get("default_option") == "yes"]
        self.assertEqual(len(defaults), 1)
        src = re.sub(r"\s+", " ", block(EVENTS, "te_pa_org.3"))
        for test in ("te_pa_osa_can_prosecute", "te_pa_osa_can_ban", "te_pa_osa_can_protect"):
            with self.subTest(test=test):
                # behind its own test when shown and when taken
                self.assertEqual(src.count(f"{test} = yes"), 2)
        # the Sweep (P5 of the play-test notes of 2026-12-03): shown as its technology's line and the rest of its test,
        # te_pa_osa_sweep_ready, so a greyed option names what is missing; taken behind te_pa_osa_can_sweep, both
        self.assertEqual(src.count("te_pa_osa_can_sweep = yes"), 1)
        self.assertEqual(src.count("text = te_pa_osa_sweep_tech_tt te_pa_osa_sweep_tech = yes"), 1)
        self.assertEqual(src.count("te_pa_osa_sweep_ready = yes"), 1)
        self.assertEqual(src.count("te_pa_org_ev_deed_column = yes"), 4)
        self.assertNotIn("event_image = { video = \"europenorthamerica_political_extremism\" }", src)
        four = events["te_pa_org.4"][1]
        self.assertEqual(len([v for k, _op, v in items(four) if k == "option"]), 1)
        # fired by the deed for a player, and by the verdict where tolerated
        self.assertIn("trigger_event = { id = te_pa_org.3 popup = yes }", flat(B2_EFFECTS, "te_pa_orgv_do_deed"))
        self.assertIn("trigger_event = { id = te_pa_org.4 popup = yes }", flat(B2_EFFECTS, "te_pa_org_deed_verdict"))

    def test_the_flights_destination_is_for_the_text_alone(self):
        # the owner, 2026-12-03: naming where the victims fled acts on no one (pa_identity_audit's CHOSEN_TEXT_VARS)
        strike = flat(B2_EFFECTS, "te_pa_orgv_d_strike")
        self.assertIn("scope:te_pa_home = { set_variable = { name = te_pa_c_deed_dest value = scope:te_pa_orgv_d_dest } }",
                      strike)
        self.assertIn("te_pa_c_deed_dest", block(EVENTS, "te_pa_org.3"))
        readers = [p.name for d in ("common", "events") for p in (ROOT / d).rglob("*.txt")
                   if "var:te_pa_c_deed_dest" in p.read_text("utf-8-sig")]
        self.assertEqual(readers, [], "only the localization reads it")
        loc = (ROOT / "localization/english/te_events_l_english.yml").read_text("utf-8-sig")
        self.assertIn("Var('te_pa_c_deed_dest').GetCountry.GetName", loc)

    def test_no_number_on_a_button(self):
        loc = text("localization/english/te_events_l_english.yml")
        for key in ("a", "b", "c", "e", "g"):
            line = re.search(rf"^ te_pa_org\.3\.{key}:0 \"(.*)\"$", loc, re.M).group(1)
            with self.subTest(option=key):
                self.assertIsNone(re.search(r"\d", line))

    def test_the_alert(self):
        alerts = parse("common/alert_types/te_pa_alerts.txt")
        body = dict((k, v) for k, _op, v in items(alerts["te_pa_org_deed"][1]))
        self.assertEqual(body["color"], "red")
        valid = dict((k, v) for k, _op, v in items(body["valid"]))
        self.assertEqual(valid["var:te_pa_c_deed_acted"], "0")

    def test_the_ledgers_codes(self):
        custom = text("common/customizable_localization/te_pa_custom_loc.txt")
        loc = text("localization/english/te_miscellaneous_l_english.yml")
        for code in (450, 451, 452, 453):
            with self.subTest(code=code):
                self.assertIn(f"var:te_pa_l_verb ?= {code} }}", custom)
                self.assertIn(f" te_pa_ledger_verb_{code}:0 ", loc)
        effects = text(B2_EFFECTS)
        self.assertIn("te_pa_ledger_add = { VERB = 450 KNOWN = 1 }", effects)
        for code in (451, 452, 453):
            self.assertIn(f"VERB = {code}", effects)


# ---------------------------------------------------------------------------
# The self-checks
# ---------------------------------------------------------------------------

class SelfCheckTest(unittest.TestCase):
    def test_each_can_fail_and_reads_once(self):
        body = text(B2_EFFECTS)
        for name, latch in (("org_victims_by_standing", "te_pa_sc_org_victims_read"),
                            ("org_flight_abroad", "te_pa_sc_org_flight_read")):
            with self.subTest(name=name):
                self.assertIn(f"TE_SELF_CHECK OK {name}", body)
                self.assertIn(f"TE_SELF_CHECK BROKEN {name}", body)
                self.assertIn(f"NOT = {{ has_global_variable = {latch} }}", body)
                self.assertIn(f"set_global_variable = {{ name = {latch} value = 1 }}", body)
        # degenerate inputs read no verdict: too few victims, no spared pop, no flight
        check = flat(B2_EFFECTS, "te_pa_orgv_selfcheck_deed")
        self.assertIn("local_var:te_pa_orgv_d_v0 >= te_pa_orgv_sc_victims_min", check)
        self.assertIn("local_var:te_pa_orgv_d_s0 > 0", check)
        self.assertIn("local_var:te_pa_orgv_d_mv >= te_pa_orgv_sc_victims_min", check)
        # its lines sit inside the deed's own effect, after the flight
        strike = flat(B2_EFFECTS, "te_pa_orgv_d_strike")
        self.assertLess(strike.index("move_partial_pop"), strike.index("te_pa_orgv_selfcheck_deed = yes"))

    def test_the_lines_leave_room_for_rounding(self):
        # the spared may lose nothing; the victims must fall by most of the deed's 0.5%; the flight by most of its 3%
        self.assertGreater(value("te_pa_orgv_sc_spared_keep"), 1 - value("te_pa_orgv_d_kill_share") / 2)
        self.assertLess(value("te_pa_orgv_sc_victims_fall"), 1 - value("te_pa_orgv_d_kill_share") / 2)
        self.assertGreater(value("te_pa_orgv_sc_victims_fall"), 1 - value("te_pa_orgv_d_kill_share"))
        self.assertLess(value("te_pa_orgv_sc_flight_share"), value("te_pa_orgv_d_flee_share"))


if __name__ == "__main__":
    unittest.main()
