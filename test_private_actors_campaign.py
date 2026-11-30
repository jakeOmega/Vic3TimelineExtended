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
                              r"owner = \{ te_pa_pt_law_gap_over = yes \}\s*te_pa_want_ripe = yes\s*\}")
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


if __name__ == "__main__":
    unittest.main()
