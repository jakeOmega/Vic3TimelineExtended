"""Private Actors, the campaign for a law (docs/systems/mod_systems/private_actors.md § Politics at Home, "The campaign
for a law"; the third pass's laws track, docs/superpowers/specs/2026-11-30-pa-third-pass-laws-design.md).

What is pinned here:

- ripeness (L2) and the country's wait (L4) gate a petition for a law (asks 1, 4 and 5) and not a tariff (asks 2 and
  3), read live in te_pa_can_declare_law;
- every generated reading of the enactment chance names its law with ``target =``, the one key the engine reads (any
  other is accepted and reads 0), in steps of private_actors_config.CHANCE_STEP from 0 to 1, a binary search of five
  comparisons, and every movement reading compares law_enactment_stance with neutral;
- the campaign's state: it begins where the firm cannot petition now, ends with a line when its law or ask changes
  (182 when the law is in force), becomes the petition silently, is read at each turn, and is cleared with the firm;
- Labor Peace leaves out a labor law a movement of 5% support opposes (L3), and #2169: the labor pick draws among ties,
  keeps the campaign's law among them, and stores its stance on the law being enacted for the ask's strict test;
- the country's wait is stamped by every answer of a law petition and moves on by the months the rule was off.

Run: .venv/bin/python -m pytest test_private_actors_campaign.py -q
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import private_actors_config as cfg  # noqa: E402

CAMP_EFFECTS = "common/scripted_effects/te_pa_campaign_effects.txt"
CAMP_TRIGGERS = "common/scripted_triggers/te_pa_campaign_triggers.txt"
CAMP_VALUES = "common/script_values/te_pa_campaign_values.txt"
POLITICS_EFFECTS = "common/scripted_effects/te_pa_politics_effects.txt"
POLITICS_TRIGGERS = "common/scripted_triggers/te_pa_politics_triggers.txt"
WF_TRIGGERS = "common/scripted_triggers/te_pa_workforce_triggers.txt"
WF_EFFECTS = "common/scripted_effects/te_pa_workforce_effects.txt"
TRUST_EFFECTS = "common/scripted_effects/te_pa_trust_effects.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
GEN_VALUES = "common/script_values/te_pa_gen_values.txt"
GEN_TRIGGERS = "common/scripted_triggers/te_pa_gen_triggers.txt"
GEN_EFFECTS = "common/scripted_effects/te_pa_gen_effects.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def block(rel: str, name: str) -> str:
    body = text(rel)
    start = body.index(f"\n{name} = {{")
    end = body.index("\n}", start)
    return body[start:end]


class GateTest(unittest.TestCase):
    """L2 and L4 in te_pa_can_declare_law: a law ask waits until ripe and the country's wait is over; a tariff never."""

    def test_the_gate_holds_the_law_asks_only(self):
        can = block(POLITICS_TRIGGERS, "te_pa_can_declare_law")
        self.assertRegex(can, r"trigger_if = \{\s*limit = \{ te_pa_pt_would_ask_law = yes \}\s*"
                              r"owner = \{ te_pa_pt_law_gap_over = yes \}\s*te_pa_want_ripe = yes\s*"
                              r"te_pa_camp_law_allowed = \{ VAR = te_pa_want_law \}\s*\}")
        would = block(CAMP_TRIGGERS, "te_pa_pt_would_ask_law")
        # A Friendly Law (ask 1) and Labor Peace (ask 5) always ask for a law; Cheaper Inputs only for Antitrust
        # Enforcement (ask 4), where te_pa_pt_pick would not take its lower input tariff (ask 3) first
        self.assertIn("var:te_pa_goal ?= 4", would)
        self.assertIn("var:te_pa_goal ?= 6", would)
        self.assertRegex(would, r"var:te_pa_goal \?= 1\s*te_pa_pt_ask_input_tariff = no")
        self.assertNotIn("var:te_pa_goal ?= 2", would)  # A Protected Market asks for a tariff

    def test_ripeness_reads_live(self):
        ripe = block(CAMP_TRIGGERS, "te_pa_want_ripe")
        self.assertIn("te_pa_gen_want_chance >= te_pa_pt_chance_min", ripe)
        self.assertIn("NOT = { te_pa_gen_want_against = { TEST = te_pa_mv_backfires } }", ripe)
        backfires = block(CAMP_TRIGGERS, "te_pa_mv_backfires")
        self.assertIn("is_insurrectionary = yes", backfires)
        self.assertIn("political_movement_support >= te_pa_pt_mv_support", backfires)
        self.assertIn("political_movement_radicalism >= te_pa_pt_mv_radical", backfires)

    def test_the_numbers(self):
        values = text(CAMP_VALUES)
        for name, number in (("te_pa_pt_chance_min", "0.25"), ("te_pa_pt_mv_support", "0.1"),
                             ("te_pa_pt_mv_radical", "0.25"), ("te_pa_lp_mv_support", "0.05"),
                             ("te_pa_camp_mv_min", "0.02"), ("te_pa_pt_law_gap_years", "5")):
            with self.subTest(name=name):
                self.assertRegex(values, rf"(?m)^{name} = {re.escape(number)}$")
        # every fraction a movement is compared with stays inside 0 to 1 (scripting_best_practices.md: activism and
        # support run 0 to 1, and an out-of-range comparison is silent)
        for name in ("te_pa_pt_mv_support", "te_pa_pt_mv_radical", "te_pa_lp_mv_support", "te_pa_camp_mv_min",
                     "te_pa_mv_agitating", "te_pa_mv_protesting", "te_pa_mv_militant"):
            value = float(re.search(rf"(?m)^{name} = ([\d.]+)$", values).group(1))
            self.assertTrue(0 < value < 1, name)

    def test_the_country_wait(self):
        over = block(CAMP_TRIGGERS, "te_pa_pt_law_gap_over")
        self.assertIn("te_pa_pt_law_gap_left <= 0", over)
        left = block(CAMP_VALUES, "te_pa_pt_law_gap_left")
        self.assertIn("value = var:te_pa_pt_law_last", left)
        self.assertIn("add = te_pa_pt_law_gap_months", left)
        self.assertIn("min = 0", left)
        # stamped by every answer of a petition for a law, before the record closes, and only for a law
        answered = block(CAMP_EFFECTS, "te_pa_pt_law_answered")
        self.assertIn("te_pa_pt_asks_law = yes", answered)
        self.assertIn("name = te_pa_pt_law_last value = te_history_month_index", answered)
        for shape in ("grant", "stand", "refuse"):
            body = block(POLITICS_EFFECTS, f"te_pa_answer_law_{shape}")
            with self.subTest(shape=shape):
                self.assertLess(body.index("te_pa_pt_law_answered = yes"), body.index("te_pa_pt_close = yes"))
        # the rule off pauses it
        self.assertIn("te_pa_month_shift = { VAR = te_pa_pt_law_last }", block(CAMP_EFFECTS, "te_pa_camp_resume"))
        self.assertIn("te_pa_camp_resume = yes", block(CORE_EFFECTS, "te_pa_resume"))


class ChanceLadderTest(unittest.TestCase):
    """The generated readings: target = in every chance read (the silent-zero trap), five comparisons a reading."""

    @classmethod
    def setUpClass(cls):
        cls.values = text(GEN_VALUES)

    def test_every_chance_read_names_target(self):
        script = "\n".join(re.sub(r"#[^\n]*", "", text(p)) for p in (GEN_VALUES, GEN_TRIGGERS, GEN_EFFECTS))
        reads = re.findall(r"enactment_chance_for_law(?:_without_enactment_modifier)? = \{([^}]*)\}", script)
        self.assertGreater(len(reads), 1000)
        for body in reads:
            self.assertRegex(body, r"^ target = law_type:law_\w+ value > [\d.]+ $", body)
        # nor does any hand-written file read it another way
        for path in sorted((ROOT / "common").rglob("te_pa_*.txt")):
            body = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))
            for m in re.finditer(r"enactment_chance_for_law\w* = \{([^}]*)\}", body):
                with self.subTest(path=path.name):
                    self.assertIn("target = law_type:", m.group(1))

    def test_the_ladder_is_a_binary_search_of_steps(self):
        for name in ("te_pa_gen_want_chance", "te_pa_gen_pt_chance"):
            body = block(GEN_VALUES, name)
            first = body[:body.index("\n\t}", body.index("if = {"))]
            lines = sorted({float(x) for x in re.findall(r"value > ([\d.]+)", first)})
            steps = round(1 / cfg.CHANCE_STEP)
            self.assertEqual(len(lines), steps, name)
            self.assertEqual(lines, [round(k * cfg.CHANCE_STEP - 0.001, 3) for k in range(1, steps + 1)])
            leaves = sorted({float(x) for x in re.findall(r"\n\t+value = ([\d.]+)", first)})
            self.assertEqual(leaves, [round(k * cfg.CHANCE_STEP, 3) for k in range(0, steps + 1)])
            # nesting: no more than five comparisons on any path (21 leaves)
            depth = max(len(m.group(1)) for m in re.finditer(r"\n(\t+)limit = \{ (?:owner = \{ )?enactment", first))
            self.assertLessEqual(depth, 2 + 5, name)

    def test_the_two_sources(self):
        self.assertIn("limit = { var:te_pa_want_law ?= ", block(GEN_VALUES, "te_pa_gen_want_chance"))
        self.assertIn("owner = { enactment_chance_for_law", block(GEN_VALUES, "te_pa_gen_want_chance"))
        self.assertIn("limit = { var:te_pa_pt_law ?= ", block(GEN_VALUES, "te_pa_gen_pt_chance"))
        self.assertNotIn("owner = {", block(GEN_VALUES, "te_pa_gen_pt_chance"))

    def test_every_movement_read_compares_with_neutral(self):
        effects, triggers = text(GEN_EFFECTS), text(GEN_TRIGGERS)
        stances = re.findall(r"law_enactment_stance = \{ law = law_type:\w+ value (\S+) (\S+) \}", effects + triggers)
        self.assertTrue(stances)
        self.assertEqual({rhs for _op, rhs in stances}, {"neutral"})
        against = block(GEN_TRIGGERS, "te_pa_gen_want_against")
        self.assertIn("value < neutral } $TEST$ = yes", against)
        for side, op in (("for", ">"), ("against", "<")):
            body = block(GEN_EFFECTS, f"te_pa_gen_want_mv_{side}")
            self.assertIn(f"value {op} neutral }} $TEST$ = yes", body)
            self.assertIn("order_by = political_movement_support", body)
            self.assertIn("clear_saved_scope = $SAVE$", body)


class CampaignStateTest(unittest.TestCase):
    def test_the_turn_reads_it_before_the_goals_verbs(self):
        act = block(TRUST_EFFECTS, "te_pa_act")
        self.assertLess(act.index("te_pa_workforce_turn = yes"), act.index("te_pa_camp_turn = yes"))
        self.assertLess(act.index("te_pa_camp_turn = yes"), act.index("te_pa_act_inputs = yes"))

    def test_it_begins_only_where_the_firm_cannot_petition_now(self):
        turn = block(CAMP_EFFECTS, "te_pa_camp_turn")
        self.assertRegex(turn, r"NOT = \{ has_variable = te_pa_camp_law \}\s*te_pa_camp_may_begin = yes\s*"
                               r"te_pa_can_declare_law = no")
        may = block(CAMP_TRIGGERS, "te_pa_camp_may_begin")
        # everything te_pa_can_declare_law needs but ripeness, the country's wait, the Connections and the free slot
        for line in ("te_pa_goal_score_value >= te_pa_pt_score", "NOT = { has_variable = te_pa_pl_kind }",
                     "te_pa_wait_over = { VAR = te_pa_law_again }", "te_pa_is_move_firm = no"):
            self.assertIn(line, may)
        for absent in ("te_pa_v_conn", "te_pa_move_open", "te_pa_want_ripe", "te_pa_pt_law_gap_over"):
            self.assertNotIn(absent, may)

    def test_the_want_is_the_petitions_law(self):
        pick = block(CAMP_EFFECTS, "te_pa_want_pick")
        for goal, ask, law in (("4", "1", "var:te_pa_g_law_best_law"),
                               ("1", "4", "te_pa_gen_law_index_law_trust_busting"),
                               ("6", "5", "var:te_pa_g_labor_best_law")):
            with self.subTest(ask=ask):
                self.assertRegex(pick, rf"var:te_pa_goal \?= {goal}\s[^}}]*\}}\s*"
                                       rf"set_variable = \{{ name = te_pa_want_ask value = {ask} \}}\s*"
                                       rf"set_variable = \{{ name = te_pa_want_law value = {re.escape(law)} \}}")
        petition = block(POLITICS_EFFECTS, "te_pa_pt_pick")
        for law in ("var:te_pa_g_law_best_law", "te_pa_gen_law_index_law_trust_busting", "var:te_pa_g_labor_best_law"):
            self.assertIn(f"name = te_pa_move_law value = {law}", petition)

    def test_its_lines(self):
        end = block(CAMP_EFFECTS, "te_pa_camp_end")
        self.assertRegex(end, r"te_pa_camp_law_won = yes \} \}\s*te_pa_camp_line = \{ VERB = 182 \}")
        self.assertIn("te_pa_camp_line = { VERB = 181 }", end)
        self.assertIn("te_pa_camp_line = { VERB = 180 }", block(CAMP_EFFECTS, "te_pa_camp_begin"))
        custom = text(CUSTOM_LOC)
        for verb in (180, 181, 182):
            self.assertIn(f"localization_key = te_pa_ledger_verb_{verb}", custom)

    def test_the_petition_ends_it_silently_and_the_clear_drops_it(self):
        opened = block(POLITICS_EFFECTS, "te_pa_pt_open")
        self.assertIn("scope:te_pa_pt_new = { te_pa_camp_to_petition = yes }", opened)
        self.assertNotIn("te_pa_camp_line", block(CAMP_EFFECTS, "te_pa_camp_to_petition"))
        self.assertIn("te_pa_camp_clear = yes", block(POLITICS_EFFECTS, "te_pa_politics_clear"))
        drop = block(CAMP_EFFECTS, "te_pa_camp_drop")
        sets = set(re.findall(r"set_variable = \{ name = (te_pa_camp_\w+)", text(CAMP_EFFECTS)))
        for var in sets:
            with self.subTest(var=var):
                self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", drop)

    def test_the_campaigns_money_comes_before_the_goals_own(self):
        for rel, name in ((POLITICS_EFFECTS, "te_pa_act_law"), (WF_EFFECTS, "te_pa_act_labor"),
                          (TRUST_EFFECTS, "te_pa_act_inputs")):
            body = block(rel, name)
            with self.subTest(list=name):
                self.assertIn("te_pa_note_short = { VERB = law_campaign }", body)
                self.assertLess(body.index("te_pa_do_declare_law"), body.index("te_pa_do_law_campaign"))
                self.assertLess(body.index("te_pa_do_law_campaign"), body.index("te_pa_do_campaign = yes"))
        spend = block(CAMP_EFFECTS, "te_pa_do_law_campaign")
        self.assertIn("name = te_pa_stake_law value = var:te_pa_camp_law", spend)
        self.assertIn("te_pa_campaign_spend = { SIZE = full }", spend)


class LaborPeaceTest(unittest.TestCase):
    """L3 and issue #2169."""

    @classmethod
    def setUpClass(cls):
        cls.effects = text(GEN_EFFECTS)

    def test_a_law_a_movement_opposes_is_left_out(self):
        pick = block(GEN_EFFECTS, "te_pa_gen_labor_pick_open")
        self.assertEqual(pick.count("law_enactment_stance = { law = law_type:$LAW$ value < neutral }"), 2)
        self.assertEqual(pick.count("te_pa_mv_lp_blocks = yes"), 2)
        self.assertIn("political_movement_support >= te_pa_lp_mv_support", block(CAMP_TRIGGERS, "te_pa_mv_lp_blocks"))

    def test_ties_are_drawn_and_the_campaigns_law_kept(self):
        pick = block(GEN_EFFECTS, "te_pa_gen_labor_pick_open")
        self.assertIn("chance = te_pa_gen_labor_tie_chance", pick)
        self.assertIn("change_variable = { name = te_pa_g_labor_best_ties add = 1 }", pick)
        self.assertRegex(pick, r"limit = \{ var:te_pa_camp_law \?= \$N\$ \}\s*"
                               r"set_variable = \{ name = te_pa_g_labor_best_law value = \$N\$ \}")
        self.assertIn("limit = { NOT = { has_variable = te_pa_g_labor_best_kept } }", pick)
        chance = block(GEN_VALUES, "te_pa_gen_labor_tie_chance")
        self.assertIn("divide = var:te_pa_g_labor_best_ties", chance)
        law = block(GEN_EFFECTS, "te_pa_gen_law_pick_open")
        self.assertIn("limit = { NOT = { has_variable = te_pa_g_law_best_kept } }", law)
        whole = block(GEN_EFFECTS, "te_pa_gen_labor_law_pick")
        self.assertIn("name = te_pa_g_labor_enacting value = te_pa_v_law_enacting", whole)
        self.assertIn("remove_variable = te_pa_g_labor_best_ties", whole)


class LedgerProbeTest(unittest.TestCase):
    def test_the_codes_are_in_the_probe_table(self):
        import gen_ai_probe

        for verb in (180, 181, 182):
            self.assertIn(verb, gen_ai_probe.PA_LEDGER)


class OwnershipEndedTest(unittest.TestCase):
    """L7, once private ownership has ended (Command Economy, Cooperative Ownership): one named trigger decides whether
    a firm may campaign or petition for a law, and every reader reads it; the money stays off and the page says so."""

    def test_the_one_trigger_and_its_branches(self):
        allowed = block(CAMP_TRIGGERS, "te_pa_camp_law_allowed")
        self.assertIn("The owner's rule of 2026-11-30, for now", text(CAMP_TRIGGERS))
        # under Command Economy and Cooperative Ownership alike: neither family
        self.assertRegex(allowed, r"trigger_if = \{\s*limit = \{ owner = \{ te_pa_private_ownership_ended = yes \} \}\s*"
                                  r"NOT = \{ te_pa_gen_law_n_econ_system = \{ VAR = \$VAR\$ \} \}\s*"
                                  r"NOT = \{ te_pa_gen_law_n_labor = \{ VAR = \$VAR\$ \} \}\s*\}")
        self.assertEqual(allowed.count("trigger_if"), 1)
        ended = block("common/scripted_triggers/te_pa_core_triggers.txt", "te_pa_private_ownership_ended")
        for law in ("law_command_economy", "law_cooperative_ownership"):
            self.assertIn(f"has_law = law_type:{law}", ended)

    def test_the_families_are_the_groups_laws(self):
        triggers = text(GEN_TRIGGERS)
        in_force = dict(re.findall(r"AND = \{ var:\$VAR\$ \?= (\d+) has_law = law_type:(\w+) \}",
                                   block(GEN_TRIGGERS, "te_pa_gen_law_n_in_force")))
        self.assertGreater(len(in_force), 50)
        for family, groups in (("econ_system", (cfg.ECONOMIC_SYSTEM_GROUP,)), ("labor", cfg.LABOR_LAW_GROUPS)):
            with self.subTest(family=family):
                members = set(re.findall(r"var:\$VAR\$ \?= (\d+)", block(GEN_TRIGGERS, f"te_pa_gen_law_n_{family}")))
                laws = {law for group in groups for law in cfg.LAW_TABLE[group]}
                self.assertEqual({in_force[n] for n in members}, laws)
        self.assertIn("law_command_economy", cfg.LAW_TABLE[cfg.ECONOMIC_SYSTEM_GROUP])
        self.assertIn("te_pa_gen_law_n_econ_system = {", triggers)

    def test_every_reader_reads_it(self):
        self.assertIn("te_pa_camp_law_allowed = { VAR = te_pa_want_law }", block(CAMP_TRIGGERS, "te_pa_camp_may_begin"))
        self.assertIn("te_pa_camp_law_allowed = { VAR = te_pa_camp_law }", block(CAMP_TRIGGERS, "te_pa_camp_keeps"))
        can = block(POLITICS_TRIGGERS, "te_pa_can_declare_law")
        law_asks = can[can.index("limit = { te_pa_pt_would_ask_law = yes }"):]
        self.assertIn("te_pa_camp_law_allowed = { VAR = te_pa_want_law }", law_asks)
        self.assertEqual(can.count("te_pa_camp_law_allowed"), 1)  # the tariff asks are not held by it
        for pick in ("te_pa_gen_law_pick_open", "te_pa_gen_labor_pick_open"):
            body = block(GEN_EFFECTS, pick)
            with self.subTest(pick=pick):
                self.assertLess(body.index("set_variable = { name = te_pa_g_law_try value = $N$ }"), body.index("if = {"))
                self.assertEqual(body.count("te_pa_camp_law_allowed = { VAR = te_pa_g_law_try }"), 2)
        for pick in ("te_pa_gen_law_pick", "te_pa_gen_labor_law_pick"):
            self.assertIn("te_pa_drop = { VAR = te_pa_g_law_try }", block(GEN_EFFECTS, pick))
        # no other test of the question anywhere: the one trigger is the rule
        readers = set()
        for path in sorted((ROOT / "common").rglob("*.txt")):
            body = path.read_text(encoding="utf-8-sig")
            for m in re.finditer(r"te_pa_camp_law_allowed = \{ VAR = (\w+) \}", body):
                readers.add((path.name, m.group(1)))
        self.assertEqual(readers, {("te_pa_campaign_triggers.txt", "te_pa_want_law"),
                                   ("te_pa_campaign_triggers.txt", "te_pa_camp_law"),
                                   ("te_pa_politics_triggers.txt", "te_pa_want_law"),
                                   ("te_pa_gen_effects.txt", "te_pa_g_law_try")})

    def test_no_money_and_the_page_says_so(self):
        # the money path refuses there, so the campaign's spend never runs and writes no line
        self.assertIn("owner = { te_pa_private_ownership_ended = no }", block(POLITICS_TRIGGERS, "te_pa_cm_allowed"))
        self.assertIn("te_pa_cm_allowed = yes", block(CAMP_TRIGGERS, "te_pa_can_law_campaign_but_money"))
        spend = block(POLITICS_EFFECTS, "te_pa_campaign_spend")
        self.assertLess(spend.index("var:te_pa_spent ?= 1"), spend.index("te_pa_cm_lines"))
        money = block(CAMP_VALUES, "te_pa_camp_money_value")
        self.assertIn("if = { limit = { owner = { te_pa_private_ownership_ended = yes } } value = 1 }", money)
        self.assertIn("set_variable = { name = te_pa_camp_money_shown value = te_pa_camp_money_value }",
                      block(CAMP_EFFECTS, "te_pa_camp_row_sync"))
        loc = text("localization/english/te_miscellaneous_l_english.yml")
        line = re.search(r"(?m)^ te_pa_aw_camp:0 \"(.*)\"$", loc).group(1)
        self.assertIn("te_pa_camp_money_line", line)
        owned = re.search(r"(?m)^ te_pa_camp_money_owned:0 \"(.*)\"$", loc).group(1)
        self.assertIn("spends nothing", owned)
        self.assertIn("alone", owned)
        custom = text(CUSTOM_LOC)
        self.assertRegex(custom, r"var:te_pa_r_camp_money \?= 1 \}\s*localization_key = te_pa_camp_money_owned")


class SurfacesTest(unittest.TestCase):
    """L5's surfaces: the page line, the petition box and te_pa.4."""

    def test_the_page_line(self):
        gui = text("gui/te_pa_widgets.gui")
        header = gui[gui.index("type te_pa_page_header"):gui.index("type te_pa_page_petition")]
        start = header.index("te_pa_r_camp_law")
        line = header[start:header.index("te_pa_law_goto = {}", start)]
        self.assertIn('text = "te_pa_aw_camp"', line)
        self.assertIn('tooltip = "te_pa_aw_camp_tt"', line)
        # under its goal, before the Watch line
        self.assertLess(header.index("te_pa_row_goal_kw_tt"), start)
        self.assertLess(start, header.index("te_pa_page_watch_n"))

    def test_the_petition_box_reads_live(self):
        gui = text("gui/te_pa_widgets.gui")
        box = gui[gui.index("type te_pa_petition_box"):gui.index("type te_pa_petition_panel")]
        self.assertIn("Country.MakeScope.ScriptValue('te_pa_pt_box_law_value')", box)
        loc = text("localization/english/te_miscellaneous_l_english.yml")
        odds = re.search(r"(?m)^ te_pa_box_odds:0 \"(.*)\"$", loc).group(1)
        self.assertIn("Country.MakeScope.ScriptValue('te_pa_gen_pt_chance')", odds)
        self.assertIn("te_pa_pt_risk_text", odds)
        value = block(CAMP_VALUES, "te_pa_pt_box_law_value")
        self.assertIn("te_pa_pt_running = yes", value)
        self.assertIn("te_pa_pt_asks_law = yes", value)
        self.assertIn("te_pa_pt_read = yes", block(POLITICS_EFFECTS, "te_pa_pt_monthly"))
        self.assertIn("te_pa_pt_read = yes", block(POLITICS_EFFECTS, "te_pa_pt_open"))
        close = block(POLITICS_EFFECTS, "te_pa_pt_close")
        for var in ("te_pa_pt_opp_mv", "te_pa_pt_opp_mood"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", close)

    def test_the_event_names_the_odds_for_a_law_only(self):
        events = text("events/te_pa_politics_events.txt")
        event = events[events.index("te_pa.4 = {"):]
        immediate = event[event.index("immediate = {"):event.index("option = {")]
        self.assertIn("te_pa_pt_read = yes", immediate)
        loc = text("localization/english/te_events_l_english.yml")
        for key in ("d_antitrust", "d_antitrust_sides", "d_labor", "d_labor_sides", "d_law", "d_law_sides"):
            with self.subTest(key=key):
                self.assertRegex(loc, rf'(?m)^ te_pa\.4\.{key}:0 ".*\\n\\n\$te_pa_ev_odds\$"$')
        for key in ("d_raise", "d_raise_sides", "d_lower", "d_lower_sides"):
            with self.subTest(key=key):
                self.assertNotRegex(loc, rf'(?m)^ te_pa\.4\.{key}:0 ".*te_pa_ev_odds')


if __name__ == "__main__":
    unittest.main()
