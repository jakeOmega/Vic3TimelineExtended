"""Private Actors, the campaign for a law (docs/systems/mod_systems/private_actors.md § Politics at Home, "The campaign
for a law"; the third pass's laws track, docs/superpowers/specs/2026-11-30-pa-third-pass-laws-design.md).

What is pinned here:

- ripeness (L2) and the country's wait (L4) gate a petition for a law (asks 1, 4 and 5) and not a tariff (asks 2 and
  3), read live in te_pa_can_declare_law;
- every reading of the chances to advance and to stall uses a form read in game (the block form's ``target =``, any
  other key accepted and read as 0, or the quoted call that stores the number), one branch a law from each source, and
  ripeness reads both and the margin; every movement reading compares law_enactment_stance with neutral;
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
from gui_test_helpers import pa_gui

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


def _goal_list(n: int) -> str:
    """te_pa_act's branch for goal n: the goal's list of verbs."""
    act = block(TRUST_EFFECTS, "te_pa_act")
    start = act.index(f"\n\telse_if = {{\n\t\tlimit = {{ var:te_pa_goal ?= {n} }}")
    return act[start:act.index("\n\t}", start + 1)]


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
        self.assertIn("NOT = { te_pa_gen_want_against = { TEST = te_pa_mv_stops_want } }", ripe)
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


CHANCE_TRIGGERS = ("enactment_chance_for_law", "stall_chance_for_law")
# the forms read in game on 2026-11-30: the block form names target; the quoted call stores the number
BLOCK_FORM = re.compile(r"^ target = law_type:law_\w+ value [<>]=? [\d.]+ $")
QUOTED_FORM = re.compile(r'^"(?:root\.)?(?:enactment|stall)_chance_for_law\((?:law_type:law_\w+|scope:\w+)\)"$')


class ChanceReadTest(unittest.TestCase):
    """The generated readings of both chances: only the forms read in game (the silent-zero trap), one branch a law."""

    def test_every_chance_read_uses_a_proven_form(self):
        n = 0
        for path in sorted((ROOT / "common").rglob("*.txt")) + sorted((ROOT / "events").rglob("*.txt")):
            body = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))
            for trigger in CHANCE_TRIGGERS:
                for m in re.finditer(rf"{trigger}(?:_without_enactment_modifier)?\b", body):
                    n += 1
                    rest = body[m.end():m.end() + 200]
                    start = body[max(0, m.start() - 6):m.start()]
                    with self.subTest(path=path.name, at=m.start()):
                        if rest.startswith(" = {"):
                            self.assertRegex(rest[4:rest.index("}")], BLOCK_FORM)
                        else:
                            # a quoted call: from its opening quote to its closing one
                            q0 = body.rindex('"', 0, m.start())
                            q1 = body.index('"', m.end())
                            self.assertRegex(body[q0:q1 + 1], QUOTED_FORM)
                            self.assertNotIn("\n", start)
        self.assertGreater(n, 200)

    def test_both_chances_one_branch_a_law_from_each_source(self):
        signed = len(re.findall(r"if = \{ limit = \{ var:te_pa_want_law \?= \d+ \}",
                                block(GEN_VALUES, "te_pa_gen_want_chance")))
        self.assertGreater(signed, 40)
        for part, var, owner in (("want", "te_pa_want_law", True), ("camp", "te_pa_camp_law", True),
                                 ("pt", "te_pa_pt_law", False)):
            for name, trigger in (("chance", "enactment_chance_for_law"), ("stall", "stall_chance_for_law")):
                body = block(GEN_VALUES, f"te_pa_gen_{part}_{name}")
                with self.subTest(part=part, name=name):
                    branches = re.findall(rf"limit = \{{ var:{var} \?= (\d+) \}} (owner = \{{ )?add = \"{trigger}"
                                          r"\(law_type:(law_\w+)\)\"", body)
                    self.assertEqual(len(branches), signed)
                    self.assertEqual(len({n for n, _o, _l in branches}), signed)
                    self.assertTrue(all(bool(o) == owner for _n, o, _l in branches))
                    self.assertIn("\tvalue = 0\n", body)
        self.assertFalse(hasattr(cfg, "CHANCE_STEP"), "the ladder is gone")

    def test_ripe_reads_both_and_the_margin(self):
        ripe = block(CAMP_TRIGGERS, "te_pa_want_ripe")
        self.assertIn("te_pa_gen_want_chance >= te_pa_pt_chance_min", ripe)
        self.assertIn("te_pa_want_margin_value >= te_pa_pt_margin_min", ripe)
        margin = block(CAMP_VALUES, "te_pa_want_margin_value")
        self.assertIn("value = te_pa_gen_want_chance", margin)
        self.assertIn("subtract = te_pa_gen_want_stall", margin)
        self.assertIn("subtract = te_pa_gen_pt_stall", block(CAMP_VALUES, "te_pa_pt_margin_value"))
        values = text(CAMP_VALUES)
        self.assertRegex(values, r"(?m)^te_pa_pt_chance_min = 0\.25$")
        self.assertRegex(values, r"(?m)^te_pa_pt_margin_min = 0\.1$")
        # cached on the firm at its turn, exact, from its campaign's own law
        read = block(CAMP_EFFECTS, "te_pa_camp_read")
        self.assertIn("set_variable = { name = te_pa_camp_chance value = te_pa_gen_camp_chance }", read)
        self.assertIn("set_variable = { name = te_pa_camp_stall value = te_pa_gen_camp_stall }", read)
        self.assertIn("te_pa_drop = { VAR = te_pa_camp_stall }", block(CAMP_EFFECTS, "te_pa_camp_drop"))
        self.assertIn("FROM = te_pa_camp_stall TO = te_pa_r_camp_stall", block(CORE_EFFECTS, "te_pa_row_sync"))

    def test_every_movement_read_compares_with_neutral(self):
        effects, triggers = text(GEN_EFFECTS), text(GEN_TRIGGERS)
        stances = re.findall(r"law_enactment_stance = \{ law = law_type:\w+ value (\S+) (\S+) \}", effects + triggers)
        self.assertTrue(stances)
        self.assertEqual({rhs for _op, rhs in stances}, {"neutral"})
        against = block(GEN_TRIGGERS, "te_pa_gen_want_against")
        self.assertIn("value < neutral } $TEST$ = yes", against)
        for side, op in (("for", ">"), ("against", "<")):
            body = block(GEN_EFFECTS, f"te_pa_gen_camp_mv_{side}")
            self.assertIn(f"value {op} neutral }} $TEST$ = yes", body)
            self.assertIn("order_by = political_movement_support", body)
            self.assertIn("clear_saved_scope = $SAVE$", body)
        # only the picks some caller reads are generated
        picks = set(re.findall(r"(?m)^(te_pa_gen_\w+_mv_(?:for|against)) = \{", effects))
        self.assertEqual(picks, {"te_pa_gen_camp_mv_for", "te_pa_gen_camp_mv_against", "te_pa_gen_pt_mv_against"})
        # ordered_political_movement is a country's effect: a company's pick goes through its owner, and the petition
        # box's, a country's own, runs as it is. In company scope each pick logged "Wrong scope for effect: company,
        # expected country" and found no movement, so no campaign paid a movement or showed the one against it
        # (609 lines in an evening's play, 2026-12-01).
        for side in ("for", "against"):
            body = block(GEN_EFFECTS, f"te_pa_gen_camp_mv_{side}")
            self.assertGreater(body.count("ordered_political_movement"), 10)
            self.assertEqual(body.count("ordered_political_movement"),
                             body.count("owner = { ordered_political_movement"))
        petition = block(GEN_EFFECTS, "te_pa_gen_pt_mv_against")
        self.assertGreater(petition.count("ordered_political_movement"), 10)
        self.assertNotIn("owner = { ordered_political_movement", petition)


class CampaignStateTest(unittest.TestCase):
    def test_the_turn_reads_it_before_the_goals_verbs(self):
        act = block(TRUST_EFFECTS, "te_pa_act")
        self.assertLess(act.index("has_variable = te_pa_sb_town_owed"), act.index("te_pa_drop = { VAR = te_pa_want_law }"))
        self.assertLess(act.index("te_pa_drop = { VAR = te_pa_want_law }"),
                        act.index("te_pa_note_short = { VERB = press_cartel }"))

    def test_it_begins_only_where_the_firm_cannot_petition_now(self):
        turn = block(TRUST_EFFECTS, "te_pa_act")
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
        pick = block(TRUST_EFFECTS, "te_pa_act")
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
        end = block(TRUST_EFFECTS, "te_pa_act")
        self.assertRegex(end, r"te_pa_camp_law_won = yes \} \}\s*te_pa_camp_line = \{ VERB = 182 \}")
        self.assertIn("te_pa_camp_line = { VERB = 181 }", end)
        self.assertIn("te_pa_camp_line = { VERB = 180 }", block(TRUST_EFFECTS, "te_pa_act"))
        custom = text(CUSTOM_LOC)
        for verb in (180, 181, 182):
            self.assertIn(f"localization_key = te_pa_ledger_verb_{verb}", custom)

    def test_the_petition_ends_it_silently_and_the_clear_drops_it(self):
        opened = block(POLITICS_EFFECTS, "te_pa_pt_open")
        self.assertIn("scope:te_pa_pt_new = { te_pa_camp_to_petition = yes }", opened)
        self.assertNotIn("te_pa_camp_line", block(CAMP_EFFECTS, "te_pa_camp_to_petition"))
        self.assertIn("te_pa_camp_drop = yes", block(POLITICS_EFFECTS, "te_pa_politics_clear"))
        drop = block(CAMP_EFFECTS, "te_pa_camp_drop")
        sets = set(re.findall(r"set_variable = \{ name = (te_pa_camp_\w+)", text(CAMP_EFFECTS)))
        for var in sets:
            with self.subTest(var=var):
                self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", drop)

    def test_the_campaigns_money_comes_before_the_goals_own(self):
        # the law and labor goals' lists sit in te_pa_act's dispatch, each its goal's branch
        for name, body in (("te_pa_act_law", _goal_list(4)), ("te_pa_act_labor", _goal_list(6)),
                           ("te_pa_act", block(TRUST_EFFECTS, "te_pa_act"))):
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
        self.assertEqual(pick.count("law_enactment_stance = { law = law_type:$LAW$ value < neutral }"), 1)
        self.assertEqual(pick.count("te_pa_mv_lp_blocks = yes"), 1)
        self.assertIn("political_movement_support >= te_pa_lp_mv_support", block(CAMP_TRIGGERS, "te_pa_mv_lp_blocks"))
        # the movement test is a cheap test's peer: before the chance is read
        self.assertLess(pick.index("te_pa_mv_lp_blocks = yes"), pick.index("te_pa_gen_try_chance"))

    def test_ties_are_drawn_and_the_campaigns_law_kept(self):
        pick = block(GEN_EFFECTS, "te_pa_gen_labor_pick_open")
        self.assertIn("chance = te_pa_gen_labor_tie_chance", pick)
        tie = pick[pick.index("limit = { var:te_pa_g_law_try_drawn >= var:te_pa_g_law_pick_drawn }"):]
        self.assertLess(tie.index("change_variable = { name = te_pa_g_labor_best_ties add = 1 }"),
                        tie.index("chance = te_pa_gen_labor_tie_chance"))
        self.assertIn("set_variable = { name = te_pa_g_labor_best_law value = $N$ }", tie[tie.index("random = {"):])
        chance = block(GEN_VALUES, "te_pa_gen_labor_tie_chance")
        self.assertIn("divide = var:te_pa_g_labor_best_ties", chance)
        # the law a campaign, a petition or a pledge names is kept among tied laws, and against a law a little ahead
        # (pa5): both picks read the kept law in the walk and name it after it unless the best scores a quarter more
        for helper in ("te_pa_gen_law_pick_open", "te_pa_gen_labor_pick_open"):
            self.assertRegex(block(GEN_EFFECTS, helper),
                             r"limit = \{ var:te_pa_g_law_keep \?= \$N\$ \}\s*"
                             r"set_variable = \{ name = te_pa_g_law_kept_score value = var:te_pa_g_law_try_score \}")
        for whole_name, prefix in (("te_pa_gen_law_pick", "te_pa_g_law_best"), ("te_pa_gen_labor_law_pick", "te_pa_g_labor_best")):
            whole = block(GEN_EFFECTS, whole_name)
            with self.subTest(pick=whole_name):
                self.assertIn("set_variable = { name = te_pa_g_law_keep value = te_pa_law_keep_value }", whole)
                self.assertRegex(whole, r"has_variable = te_pa_g_law_kept_score\s*"
                                        r"var:te_pa_g_law_pick_top < te_pa_law_pick_keep_line\s*\}\s*"
                                        rf"set_variable = \{{ name = {prefix} value = var:te_pa_g_law_kept_side \}}\s*"
                                        rf"set_variable = \{{ name = {prefix}_law value = var:te_pa_g_law_keep \}}")
                self.assertIn(f"remove_variable = {prefix}_ties", whole)
                self.assertNotIn("_best_kept", whole)
        keep = block(CAMP_VALUES, "te_pa_law_keep_value")
        for var in ("te_pa_camp_law", "te_pa_move_law", "te_pa_pl_law"):
            self.assertIn(f"value = var:{var}", keep)
        whole = block(GEN_EFFECTS, "te_pa_gen_labor_law_pick")
        self.assertIn("name = te_pa_g_labor_enacting value = te_pa_v_law_enacting", whole)

    def test_the_labor_pick_weighs_the_chance_too(self):
        pick = block(GEN_EFFECTS, "te_pa_gen_labor_pick_open")
        self.assertEqual(pick.count("te_pa_gen_try_chance"), 1)
        self.assertIn("limit = { var:te_pa_g_law_try_chance > te_pa_law_pick_floor }", pick)
        self.assertRegex(pick, r"set_variable = \{ name = te_pa_g_law_try_side value = te_pa_gen_stance_\$LAW\$ \}\s*if")
        self.assertIn("change_variable = { name = te_pa_g_law_try_score multiply = var:te_pa_g_law_try_chance }", pick)
        # pa5's close laws drawn: the walk compares the scores times te_pa_law_pick_factor, the labor pick's as the
        # general pick's; the stored score is without it
        self.assertIn("limit = { var:te_pa_g_law_try_drawn > var:te_pa_g_law_pick_drawn }", pick)
        self.assertIn("set_variable = { name = te_pa_g_labor_best_score value = var:te_pa_g_law_try_score }", pick)
        self.assertNotIn("var:te_pa_g_labor_best_score", pick)
        self.assertIn("limit = { var:te_pa_g_law_try_score > var:te_pa_g_law_pick_top }", pick)
        self.assertEqual(pick.count("te_pa_law_pick_factor"), 1)
        # its stance is the named law's: 0 with none, so the ask (te_pa_pt_ask_labor, te_pa_v_labor_best > 0) holds off
        whole = block(GEN_EFFECTS, "te_pa_gen_labor_law_pick")
        for name in ("best", "best_law", "best_ties", "best_score", "best_chance"):
            self.assertIn(f"set_variable = {{ name = te_pa_g_labor_{name} value = 0 }}", whole)
        self.assertIn("te_pa_v_labor_best > 0", block(WF_TRIGGERS, "te_pa_pt_ask_labor"))
        # dropped with the rest when the goal is not Labor Peace
        turn = block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act")
        for name in ("te_pa_g_labor_best_score", "te_pa_g_labor_best_chance"):
            self.assertIn(f"te_pa_drop = {{ VAR = {name} }}", turn)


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
        for pick, count in (("te_pa_gen_law_pick_open", 1), ("te_pa_gen_labor_pick_open", 1),
                            ("te_pa_gen_law_pick_in_force", 1)):
            body = block(GEN_EFFECTS, pick)
            with self.subTest(pick=pick):
                self.assertLess(body.index("set_variable = { name = te_pa_g_law_try value = $N$ }"), body.index("if = {"))
                self.assertEqual(body.count("te_pa_camp_law_allowed = { VAR = te_pa_g_law_try }"), count)
        # the in-force pick runs before the drop, so its try number is gone after the pick too
        whole = block(GEN_EFFECTS, "te_pa_gen_law_pick")
        self.assertLess(whole.rindex("te_pa_gen_law_pick_in_force = {"), whole.index("te_pa_drop = { VAR = te_pa_g_law_try }"))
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
                      block(CORE_EFFECTS, "te_pa_row_sync"))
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
        gui = pa_gui(ROOT)
        header = gui[gui.index("type te_pa_page_header"):gui.index("type te_pa_page_petition")]
        start = header.index("te_pa_r_camp_law")
        line = header[start:header.index("te_pa_law_goto = {}", start)]
        self.assertIn('text = "te_pa_aw_camp"', line)
        self.assertIn('tooltip = "te_pa_aw_camp_tt"', line)
        # under its goal, before the Watch line
        self.assertLess(header.index("te_pa_row_goal_kw_tt"), start)
        self.assertLess(start, header.index("te_pa_page_watch_n"))

    def test_the_petition_box_reads_live(self):
        gui = pa_gui(ROOT)
        box = gui[gui.index("type te_pa_petition_box"):gui.index("type te_pa_petition_panel")]
        self.assertIn("Country.MakeScope.ScriptValue('te_pa_pt_box_law_value')", box)
        loc = text("localization/english/te_miscellaneous_l_english.yml")
        odds = re.search(r"(?m)^ te_pa_box_odds:0 \"(.*)\"$", loc).group(1)
        self.assertIn("Country.MakeScope.ScriptValue('te_pa_gen_pt_chance')", odds)
        self.assertIn("te_pa_pt_risk_text", odds)
        value = block(CAMP_VALUES, "te_pa_pt_box_law_value")
        self.assertIn("te_pa_pt_running = yes", value)
        self.assertIn("te_pa_pt_asks_law = yes", value)
        self.assertIn("te_pa_pt_read = yes", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly"))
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


GEN_MODIFIERS = "common/static_modifiers/te_pa_gen_modifiers.txt"


class MovementMoneyTest(unittest.TestCase):
    """L1's movement money: one signed generated modifier a movement type, built like the patronage family."""

    @classmethod
    def setUpClass(cls):
        cls.fields = {m: f for m, f in re.findall(r"(?m)^te_pa_mvmoney_(movement_\w+) = \{\n\ticon = \S+\n\t(\w+) = ",
                                                  text(GEN_MODIFIERS))}

    def test_every_modifier_moves_its_own_movement_by_a_registered_type(self):
        import json

        self.assertGreater(len(self.fields), 30)
        registered = set(json.loads((ROOT / "vanilla_parsed/common/modifier_types.json").read_text(encoding="utf-8")))
        for path in sorted((ROOT / "common/modifier_type_definitions").glob("*.txt")):
            registered |= set(re.findall(r"(?m)^(\w+) = \{", path.read_text(encoding="utf-8-sig")))
        # the modifier's value is the size for it (the size against is reached through the multiplier)
        cap = cfg.NUMBERS["camp_mv_cap_for"]
        for movement, field in self.fields.items():
            with self.subTest(movement=movement):
                self.assertEqual(field, f"state_pop_support_{movement}_mult")
                self.assertIn(field, registered)
        for body in re.findall(r"(?m)^te_pa_mvmoney_movement_\w+ = \{([^}]*)\}", text(GEN_MODIFIERS)):
            self.assertEqual(float(re.search(r"_mult = ([-\d.]+)", body).group(1)), cap)
        # the movement the money can move is exactly one with a modifier, and the dispatch names each
        fundable = set(re.findall(r"is_political_movement_type = (movement_\w+)", block(GEN_TRIGGERS, "te_pa_gen_mv_fundable")))
        self.assertEqual(fundable, set(self.fields))
        for name in ("te_pa_gen_mvm_add", "te_pa_gen_cmv_add"):
            self.assertEqual(set(re.findall(r"is_political_movement_type = (movement_\w+)", block(GEN_EFFECTS, name))),
                             fundable)
        for name in ("te_pa_gen_mvm_quarter", "te_pa_gen_mvm_remove_all"):
            self.assertEqual(set(re.findall(r"remove_modifier = te_pa_mvmoney_(movement_\w+)", block(GEN_EFFECTS, name))),
                             fundable)
        loc = text("localization/english/te_pa_generated_l_english.yml")
        for movement in fundable:
            self.assertIn(f" te_pa_mvmoney_{movement}:0 \"$te_pa_mvmoney_word$: $", loc)
        self.assertNotIn("'", re.search(r'(?m)^ te_pa_mvmoney_word:0 "(.*)"$',
                                        text("localization/english/te_miscellaneous_l_english.yml")).group(1))
        # vanilla's royalists were named by script ("[COUNTRY.GetCustom(...)] Movement"), which neither a modifier's
        # tooltip nor a row's container resolves. The mod's replace file makes their type names plain
        # (test_vanilla_royalist_movement_names.py), so they are named by their own keys and no fallback is written
        custom = text("common/customizable_localization/te_pa_gen_custom_loc.txt")
        for movement in ("movement_royalist_absolutist", "movement_royalist_constitutional"):
            with self.subTest(movement=movement):
                self.assertIn(f"localization_key = {movement}\n", custom)
        self.assertNotIn("te_pa_mvname_", custom + loc)

    def test_a_movement_named_by_script_takes_a_generated_name(self):
        """The fallback for a type whose own name reads script: its short name and "Movement", or the unknown name."""
        from types import SimpleNamespace

        sys.path.insert(0, str(ROOT / "scripts" / "generators"))
        import gen_private_actors as gen

        names = {"movement_a": "[COUNTRY.GetName] Movement", "movement_a_short": "A",
                 "movement_b": "B Movement", "movement_c": "[COUNTRY.GetName] Movement"}
        plan = SimpleNamespace(movements=["movement_a", "movement_b", "movement_c"], loc=names.get)
        self.assertEqual(gen.movement_name_key(plan, "movement_a"), "te_pa_mvname_movement_a")
        self.assertEqual(gen.movement_name_key(plan, "movement_b"), "movement_b")
        self.assertEqual(gen.movement_name_entries(plan), {
            "te_pa_mvname_movement_a": '0 "$movement_a_short$ $te_pa_mv_word$"',
            "te_pa_mvname_movement_c": '0 "$te_pa_mv_unknown$"',
        })

    def test_one_signed_total_and_one_refresh_site(self):
        # every script file: scripted effects, on-actions, events, journal entries and the rest
        script = sorted((ROOT / "common").rglob("*.txt")) + sorted((ROOT / "events").rglob("*.txt"))
        self.assertTrue(any("journal_entries" in str(p) for p in script))
        effects = "\n".join(p.read_text(encoding="utf-8-sig") for p in script)
        self.assertEqual(len(re.findall(r"add_modifier = \{ name = te_pa_mvmoney_", effects)), len(self.fields))
        quarter = block(GEN_EFFECTS, "te_pa_gen_mvm_quarter")
        self.assertEqual(quarter.count("add_modifier = { name = te_pa_mvmoney_"), len(self.fields))
        # its one caller, the country's quarter, beside patronage's
        callers = [p.name for p in script if re.search(
            r"(?m)^\s*te_pa_gen_mvm_quarter = yes", p.read_text(encoding="utf-8-sig"))]
        self.assertEqual(callers, ["te_pa_core_effects.txt"])
        politics_quarter = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter")
        self.assertLess(politics_quarter.index("te_pa_gen_patronage_quarter"), politics_quarter.index("te_pa_gen_mvm_quarter"))
        # the total changes only in its three helpers, signed: decay toward 0, gone within the floor either way,
        # the multiplier the total over its full figure, -1 to 1
        writes = re.findall(r"change_variable = \{ name = te_pa_mvt_\$MV\$ (\w+) = (\S+) \}", text(CAMP_EFFECTS))
        self.assertEqual(sorted(writes), sorted([("add", "te_pa_v_cm_stage"), ("subtract", "te_pa_v_cm_stage"),
                                                 ("multiply", "te_pa_camp_mv_keep")]))
        q = block(CAMP_EFFECTS, "te_pa_mvm_quarter_one")
        self.assertIn("var:te_pa_mvt_$MV$ < te_pa_camp_mv_floor", q)
        self.assertIn("var:te_pa_mvt_$MV$ > te_pa_camp_mv_floor_neg", q)
        self.assertIn("change_variable = { name = te_pa_mvx_$MV$ divide = te_pa_camp_mv_full_units }", q)
        self.assertIn("clamp_variable = { name = te_pa_mvx_$MV$ max = 1 min = -1 }", q)
        # against is weaker than for (the owner, 2026-12-01): after the clamp, a multiplier below 0 is scaled by
        # against / for, so the full total against moves the pull by the size against
        clamp = q.index("clamp_variable = { name = te_pa_mvx_$MV$ max = 1 min = -1 }")
        below = q.index("limit = { var:te_pa_mvx_$MV$ < 0 }")
        scaled = q.index("change_variable = { name = te_pa_mvx_$MV$ multiply = te_pa_camp_mv_against_scale }")
        self.assertLess(clamp, below)
        self.assertLess(below, scaled)
        scale = re.sub(r"\s+", " ", block(CAMP_VALUES, "te_pa_camp_mv_against_scale")).strip()
        self.assertEqual(scale, "te_pa_camp_mv_against_scale = { value = te_pa_gen_camp_mv_cap_against "
                                "divide = te_pa_gen_camp_mv_cap_for")
        # the owner, 2026-12-01: +25% for (the size both had before) and -10% against
        self.assertEqual((cfg.NUMBERS["camp_mv_cap_for"], cfg.NUMBERS["camp_mv_cap_against"]), (0.25, 0.10))
        self.assertNotIn("camp_mv_cap", cfg.NUMBERS)
        # the readers of the modifier's size read the size for, the modifier's value: the Politics row and the
        # self-check (the multiplier they read is already scaled)
        for name in ("te_pa_pv_mv_support", "te_pa_sc_cmm_gap_signed"):
            with self.subTest(reader=name):
                self.assertIn("te_pa_gen_camp_mv_cap_for", block(CAMP_VALUES, name))
                self.assertNotRegex(block(CAMP_VALUES, name), r"te_pa_gen_camp_mv_cap\b(?!_)")
        values = text(CAMP_VALUES)
        for name, number in (("te_pa_camp_mv_full_units", "10"), ("te_pa_camp_mv_keep", "0.8"),
                             ("te_pa_camp_mv_floor", "0.05")):
            self.assertRegex(values, rf"(?m)^{name} = {re.escape(number)}$")
        # signed by the side: the stage is the units times the sign
        spend = block(POLITICS_EFFECTS, "te_pa_campaign_spend")
        self.assertIn("change_variable = { name = te_pa_cm_stage multiply = scope:te_pa_stake_firm.var:te_pa_cm_mv_sign }",
                      spend)

    def test_the_order_of_spends(self):
        pick = block(POLITICS_EFFECTS, "te_pa_cm_pick")
        self.assertIn("clear_saved_scope = te_pa_cm_mv", pick[:pick.index("if = {")])
        momentum = pick.index("te_pa_cm_momentum_form = yes")
        movement = pick.index("te_pa_camp_mv_pick = yes")
        patronage = pick.index("ordered_interest_group")
        self.assertLess(momentum, movement)
        self.assertLess(movement, patronage)
        self.assertRegex(pick, r"var:te_pa_cm_camp \?= 1\s*NOT = \{ exists = scope:te_pa_cm_party \}\s*"
                               r"NOT = \{ exists = scope:te_pa_cm_ig \}\s*\}\s*te_pa_camp_mv_pick = yes")
        self.assertIn("NOT = { exists = scope:te_pa_cm_mv }", pick[movement:patronage])
        # only a campaign for a law's spend is staged so
        self.assertEqual(re.findall(r"name = te_pa_cm_camp value", "\n".join(
            p.read_text(encoding="utf-8-sig") for p in sorted((ROOT / "common").rglob("*.txt")))), ["name = te_pa_cm_camp value"])
        law = block(CAMP_EFFECTS, "te_pa_do_law_campaign")
        self.assertLess(law.index("name = te_pa_cm_camp value = 1"), law.index("te_pa_campaign_spend"))
        self.assertLess(law.index("te_pa_campaign_spend"), law.index("remove_variable = te_pa_cm_camp"))
        # the movement for the law first, then the one against it; a press alternates where both are found
        mv = block(CAMP_EFFECTS, "te_pa_camp_mv_pick")
        self.assertIn("te_pa_gen_camp_mv_for = { TEST = te_pa_mv_money_for SAVE = te_pa_cm_mv_for }", mv)
        self.assertIn("te_pa_gen_camp_mv_against = { TEST = te_pa_mv_money_counts SAVE = te_pa_cm_mv_against }", mv)
        self.assertIn("te_pa_v_press > 0", mv)
        self.assertLess(mv.index("else_if = {\n\t\tlimit = { exists = scope:te_pa_cm_mv_for }"),
                        mv.index("else_if = {\n\t\tlimit = { exists = scope:te_pa_cm_mv_against }"))
        counts = block(CAMP_TRIGGERS, "te_pa_mv_money_counts")
        self.assertIn("te_pa_mv_counts = yes", counts)
        self.assertIn("te_pa_gen_mv_fundable = yes", counts)
        # the spend site: momentum, then a movement, then patronage, each only once the money is spent
        site = block(POLITICS_EFFECTS, "te_pa_campaign_spend")
        self.assertLess(site.index("var:te_pa_spent ?= 1"), site.index("set_variable = { name = te_pa_cm_stage value = scope:te_pa_stake_firm.var:te_pa_cm_units }"))
        self.assertLess(site.index("exists = scope:te_pa_cm_party"), site.index("exists = scope:te_pa_cm_mv"))
        self.assertLess(site.index("exists = scope:te_pa_cm_mv"), site.index("exists = scope:te_pa_cm_ig"))

    def test_secrecy(self):
        spend = block(POLITICS_EFFECTS, "te_pa_campaign_spend")
        self.assertRegex(spend, r"limit = \{ var:te_pa_cm_hidden > 0 \}\s*te_pa_gen_cmv_add = yes")
        self.assertIn("te_pa_cm_mv_secret_units", block(CAMP_EFFECTS, "te_pa_cmv_add_one"))
        self.assertIn("multiply = te_pa_v_cm_mv_sign", block(CAMP_VALUES, "te_pa_cm_mv_secret_units"))
        lines = block(CAMP_EFFECTS, "te_pa_camp_mv_lines")
        self.assertIn("KNOWN = 0 SIZE = te_pa_cm_hidden", lines)
        self.assertIn("KNOWN = 1 SIZE = te_pa_cm_open", lines)
        expose = block(POLITICS_EFFECTS, "te_pa_expose_cm")
        self.assertLess(expose.index("te_pa_gen_cms_take = yes"), expose.index("te_pa_gen_cmv_take = yes"))
        take = block(CAMP_EFFECTS, "te_pa_cmv_take_one")
        # the movement's total loses what this firm staged in it
        self.assertIn("change_variable = { name = te_pa_mvt_$MV$ subtract = te_pa_v_cm_stage }", take)
        self.assertIn("remove_variable = te_pa_cmv_$MV$", take)
        firm_quarter = block(POLITICS_EFFECTS, "te_pa_politics_firm_quarter")
        self.assertIn("te_pa_gen_cmv_quarter = yes", firm_quarter)
        self.assertIn("te_pa_gen_cmv_clear = yes", firm_quarter)
        self.assertIn("te_pa_gen_cmv_clear = yes", block(POLITICS_EFFECTS, "te_pa_politics_clear"))

    def test_the_ledger_lines(self):
        import gen_ai_probe

        spend = block(POLITICS_EFFECTS, "te_pa_campaign_spend")
        self.assertRegex(spend, r"var:te_pa_cm_mv_sign \?= 1 \}\s*te_pa_camp_mv_lines = \{ VERB = 183 \}")
        self.assertIn("te_pa_camp_mv_lines = { VERB = 184 }", spend)
        finder = block(CAMP_EFFECTS, "te_pa_camp_ledger_replacing")
        for line in ("var:te_pa_l_verb ?= $VERB$", "var:te_pa_l_known ?= $KNOWN$", "var:te_pa_l_actor ?= scope:te_pa_l_actor",
                     "var:te_pa_l_mv >= scope:te_pa_cm_mvn", "var:te_pa_l_mv <= scope:te_pa_cm_mvn"):
            self.assertIn(line, finder)
        self.assertIn("te_pa_ledger_add = { VERB = $VERB$ KNOWN = $KNOWN$ }", finder)
        custom = text(CUSTOM_LOC)
        for verb in (183, 184):
            self.assertIn(f"localization_key = te_pa_ledger_verb_{verb}", custom)
            self.assertIn(verb, gen_ai_probe.PA_LEDGER)
        loc = text("localization/english/te_miscellaneous_l_english.yml")
        for verb in (183, 184):
            self.assertIn("te_pa_ledger_mv", re.search(rf'(?m)^ te_pa_ledger_verb_{verb}:0 "(.*)"$', loc).group(1))

    def test_the_rule_off_and_the_rows(self):
        teardown = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown")
        down = teardown
        self.assertIn("te_pa_gen_mvm_remove_all = yes", down)
        self.assertIn("te_pa_mv_view_clear = yes", down)
        # the totals stay, so the next quarter after the rule comes back re-applies them, as patronage's
        self.assertNotIn("te_pa_mvt_", down)
        refresh = block(POLITICS_EFFECTS, "te_pa_pol_refresh")
        self.assertLess(refresh.index("te_pa_gen_pol_view_rebuild = yes"), refresh.index("te_pa_mv_view_clear = yes"))
        gui = pa_gui(ROOT)
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_pa_mv_view')]\"", gui)
        self.assertIn("IsDataModelEmpty( Country.MakeScope.GetList('te_pa_mv_view') )", gui)
        # the Nation tab's entry: All Modifiers alone, as the laboratories' (32 types, at a section's MAX_GROUP)
        sys.path.insert(0, str(ROOT / "scripts" / "generators"))
        import gen_nation_tab

        self.assertIn("te_pa_mvmoney_*", gen_nation_tab.KEEP_IN_LIST)



DEBUG_EFFECTS = "common/scripted_effects/te_pa_debug_effects.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"


class SelfCheckTest(unittest.TestCase):
    """L6's two self-checks: each logs OK and BROKEN once a game, is listed with its fallback, and is hooked where the
    reading it tests happens."""

    def test_both_log_ok_and_broken_and_are_listed_with_a_fallback(self):
        debug = text(DEBUG_EFFECTS)
        # (law_camp_mv_modifier's read sits in the month, te_pa_monthly)
        checks = debug + text("common/scripted_effects/te_pa_core_effects.txt")
        table = text(PLAYTEST)
        for name in ("law_camp_chance", "law_camp_chance_enacting", "law_camp_mv_modifier", "law_pick_chance",
                     "law_pick_factor"):
            with self.subTest(name=name):
                self.assertIn(f"TE_SELF_CHECK OK {name} ", checks)
                self.assertIn(f"TE_SELF_CHECK BROKEN {name} ", checks)
                self.assertRegex(debug, rf"(?m)^#   {name}\b")  # the header's list
                row = re.search(rf"(?m)^\| `{name}`.*\|$", table)
                self.assertIsNotNone(row, f"{name} has no row in the play-test list's Self-checks table")
                self.assertEqual(row.group(0).count(" | "), 4, "Line, When, OK, BROKEN and Fallback")

    def test_the_chance_check_reads_each_campaigns_first_reading_once(self):
        begin = block(TRUST_EFFECTS, "te_pa_act")
        self.assertRegex(begin, r"limit = \{ NOT = \{ has_global_variable = te_pa_sc_cc_done \} \}\s*"
                                r"set_variable = \{ name = te_pa_sc_cc_first value = 1 \}")
        self.assertIn("te_pa_drop = { VAR = te_pa_sc_cc_first }", block(CAMP_EFFECTS, "te_pa_camp_drop"))
        read = block(CAMP_EFFECTS, "te_pa_camp_read")
        self.assertTrue(read.rstrip().endswith("te_pa_debug_camp_chance = yes"), "after the chance is stored")
        check = block(DEBUG_EFFECTS, "te_pa_debug_camp_chance")
        self.assertRegex(check, r"limit = \{ has_variable = te_pa_sc_cc_first \}\s*remove_variable = te_pa_sc_cc_first")
        self.assertIn("global_var:te_pa_sc_cc_n >= 10", check)
        # "above" is read against the pick's floor (pa5), so the check and the pick move together
        self.assertEqual(check.count("var:te_pa_camp_chance > te_pa_law_pick_floor"), 2)
        self.assertNotIn("> 0.05", check)
        self.assertIn("global_var:te_pa_sc_cc_max > global_var:te_pa_sc_cc_min", check)
        # both numbers: none outside 0 to 1
        for line in ("var:te_pa_camp_chance > 1", "var:te_pa_camp_chance < 0", "var:te_pa_camp_stall > 1",
                     "var:te_pa_camp_stall < 0", "global_var:te_pa_sc_cc_wild < 1",
                     "global_var:te_pa_sc_cc_smax > global_var:te_pa_sc_cc_smin"):
            self.assertIn(line, check)
        for var in ("n", "above", "wild", "min", "max", "smin", "smax", "law"):
            self.assertIn(f"remove_global_variable = te_pa_sc_cc_{var}", check)
        # item L's arm: readings while the country enacts another law, five, once a game
        arm = check[check.index("law_camp_chance_enacting: any reading"):]
        self.assertIn("owner = { enacting_any_law = yes }", arm)
        self.assertIn("te_pa_camp_law_enacting = no", arm)
        self.assertIn("NOT = { has_global_variable = te_pa_sc_cce_done }", arm)
        self.assertIn("global_var:te_pa_sc_cce_n >= 5", arm)

    def test_an_all_floor_sample_is_degenerate_only_with_the_floor_off(self):
        """pa5: the 2026-12-01 run's ten campaigns all read 0.05 or less (laws nobody in government backed, which read 0 to
        0.05 by their country's spare authority: legislative_efficiency), which is no sign the chance is unread. With the pick's floor off, such a sample logs nothing and the tallies go, so the
        check samples the next ten; with the floor on, no campaign begins at the floor, so it means the campaign's
        reader disagrees with the pick's."""
        check = block(DEBUG_EFFECTS, "te_pa_debug_camp_chance")
        verdict = check[check.index("global_var:te_pa_sc_cc_n >= 10"):check.index("law_camp_chance_enacting: any reading")]
        gate = verdict[verdict.index("if = {"):verdict.index("set_global_variable = { name = te_pa_sc_cc_done value = 1 }")]
        for line in ("global_var:te_pa_sc_cc_above >= 1", "global_var:te_pa_sc_cc_wild >= 1",
                     "te_pa_gen_law_pick_by_chance >= 1"):
            self.assertIn(line, gate)
        self.assertNotIn("0.05", gate)
        # every verdict line sits behind the gate; the tallies go whether or not a verdict was logged
        self.assertEqual(verdict.count("set_global_variable = { name = te_pa_sc_cc_done value = 1 }"), 1)
        self.assertLess(verdict.index("te_pa_sc_cc_done value = 1"), verdict.index("TE_SELF_CHECK"))
        self.assertGreater(verdict.index("remove_global_variable = te_pa_sc_cc_n"), verdict.rindex("TE_SELF_CHECK"))
        self.assertEqual(verdict.count("TE_SELF_CHECK BROKEN law_camp_chance"), 2)
        self.assertIn("te_pa_gen_camp_chance disagrees with te_pa_gen_try_chance", verdict)
        # the campaign begins only for a law its pick read above the floor (a want law, the same turn)
        self.assertIn("te_pa_drop = { VAR = te_pa_want_law }", block(TRUST_EFFECTS, "te_pa_act").split("te_pa_camp_keeps = no")[0])

    def test_the_pick_check_samples_firms_with_a_law_past_the_cheap_tests(self):
        turn = block(DEBUG_EFFECTS, "te_pa_debug_turn")
        gate = turn[turn.index("NOT = { has_global_variable = te_pa_sc_lpc_done }"):]
        for line in ("te_pa_gen_law_pick_by_chance > 0", "has_variable = te_pa_g_law_cands", "var:te_pa_g_law_cands >= 1"):
            self.assertIn(line, gate[:300])
        self.assertIn("global_var:te_pa_sc_lpc_n >= te_pa_sc_sample", turn)
        self.assertIn("var:te_pa_g_law_best_chance > 1", turn)
        self.assertIn("global_var:te_pa_sc_lpc_max > global_var:te_pa_sc_lpc_min", turn)
        for var in ("n", "named", "laws", "floor", "wild", "min", "max"):
            self.assertIn(f"remove_global_variable = te_pa_sc_lpc_{var}", turn)
        # inline, no effect of its own (the scripted-effect ceiling)
        self.assertNotRegex(text(DEBUG_EFFECTS), r"(?m)^te_pa_debug_law_pick\w* = \{")
        # the pick writes what it reads after the turn's act: the counts and the named law's chance stay on the firm
        pick = block(GEN_EFFECTS, "te_pa_gen_law_pick")
        for var in ("cands", "floor_n", "best_chance", "best_score"):
            self.assertIn(f"set_variable = {{ name = te_pa_g_law_{var} value = 0 }}", pick)
        core = block(CORE_EFFECTS, "te_pa_turn")
        self.assertLess(core.index("te_pa_gen_law_pick = yes"), core.index("te_pa_debug_turn = yes"))

    def test_the_factor_check_reads_the_factor_twice_a_firm_as_the_walk_does(self):
        """pa5's close laws drawn: te_pa_law_pick_factor is the mod's first fixed_range in an effect. The check reads it
        twice in a row at each of te_pa_sc_sample firms' turns, multiplying a value by it as the walk does, and keeps
        the draw (the factor less 1): OK only with no draw outside the spread either way, some below 0 and some above,
        and some pair that differs. Unarmed where the factor is 1 by design (the spread at 0, the switch off)."""
        turn = block(DEBUG_EFFECTS, "te_pa_debug_turn")
        check = turn[turn.index("NOT = { has_global_variable = te_pa_sc_lpf_done }"):]
        for line in ("te_pa_law_pick_spread > 0", "te_pa_gen_law_pick_by_chance > 0"):
            self.assertIn(line, check[:200])
        for read in ("a", "b"):
            self.assertRegex(check, rf"set_variable = \{{ name = te_pa_sc_lpf_{read} value = 1 \}}\s*"
                                    rf"change_variable = \{{ name = te_pa_sc_lpf_{read} multiply = te_pa_law_pick_factor \}}\s*"
                                    rf"change_variable = \{{ name = te_pa_sc_lpf_{read} subtract = 1 \}}")
            self.assertIn(f"remove_variable = te_pa_sc_lpf_{read}", check)
        self.assertEqual(check.count("multiply = te_pa_law_pick_factor"), 2)
        # the walk reads it the same way: a value multiplied by it
        self.assertIn("change_variable = { name = te_pa_g_law_try_drawn multiply = te_pa_law_pick_factor }",
                      block(GEN_EFFECTS, "te_pa_gen_law_pick_open"))
        self.assertRegex(check, r"NOT = \{ var:te_pa_sc_lpf_a > var:te_pa_sc_lpf_b \}\s*"
                                r"NOT = \{ var:te_pa_sc_lpf_a < var:te_pa_sc_lpf_b \}\s*\}\s*"
                                r"change_global_variable = \{ name = te_pa_sc_lpf_same add = 1 \}")
        self.assertIn("global_var:te_pa_sc_lpf_n >= te_pa_sc_sample", check)
        verdict = check[check.index("global_var:te_pa_sc_lpf_n >= te_pa_sc_sample"):]
        gate = verdict[verdict.index("limit = {", verdict.index("set_global_variable = { name = te_pa_sc_lpf_done")):
                       verdict.index("TE_SELF_CHECK OK law_pick_factor")]
        for line in ("global_var:te_pa_sc_lpf_min >= te_pa_law_pick_spread_neg",
                     "global_var:te_pa_sc_lpf_max <= te_pa_law_pick_spread", "global_var:te_pa_sc_lpf_min < 0",
                     "global_var:te_pa_sc_lpf_max > 0", "global_var:te_pa_sc_lpf_same < global_var:te_pa_sc_lpf_n"):
            self.assertIn(line, gate)
        self.assertIn("TE_SELF_CHECK BROKEN law_pick_factor", verdict)
        for var in ("n", "same", "min", "max"):
            self.assertIn(f"remove_global_variable = te_pa_sc_lpf_{var}", verdict)
        # inline, no effect of its own (the scripted-effect ceiling)
        self.assertNotRegex(text(DEBUG_EFFECTS), r"(?m)^te_pa_debug_law_pick\w* = \{")

    def test_the_movement_check_is_armed_between_the_remove_and_the_add_of_a_fresh_total(self):
        quarter = block(GEN_EFFECTS, "te_pa_gen_mvm_quarter")
        arms = re.findall(r"remove_modifier = te_pa_mvmoney_(movement_\w+)\n\t"
                          r"te_pa_debug_camp_mv_arm = \{ MV = (movement_\w+) N = (\d+) \}\n\t"
                          r"if = \{\n\t\tlimit = \{ has_variable = te_pa_mvx_(movement_\w+) \}\n\t\t"
                          r"add_modifier = \{ name = te_pa_mvmoney_(movement_\w+) ", quarter)
        self.assertGreater(len(arms), 30)
        self.assertEqual(len(arms), quarter.count("remove_modifier = "))
        support = block(GEN_VALUES, "te_pa_gen_mv_state_support")
        for removed, armed, n, held, added in arms:
            with self.subTest(movement=removed):
                self.assertEqual({removed, armed, held, added}, {removed})
                self.assertIn(f"global_var:te_pa_sc_cmm_n ?= {n} }} value = modifier:state_pop_support_{removed}_mult",
                              support)
        # a fresh total marks the type, and the arm always drops the mark
        self.assertIn("te_pa_mvn_$MV$", block(CAMP_EFFECTS, "te_pa_mvm_add_one"))
        arm = block(DEBUG_EFFECTS, "te_pa_debug_camp_mv_arm")
        self.assertTrue(arm.rstrip().endswith("te_pa_drop = { VAR = te_pa_mvn_$MV$ }"))
        self.assertIn("NOT = { has_global_variable = te_pa_sc_cmm_done }", arm)
        # armed where the modifier moves the reading by te_pa_sc_cmm_min_move or more either way, the multiplier as
        # applied (money against already scaled), so a modifier that did nothing cannot read OK
        self.assertIn("var:te_pa_mvx_$MV$ >= te_pa_sc_cmm_min_mult", arm)
        self.assertIn("var:te_pa_mvx_$MV$ <= te_pa_sc_cmm_min_mult_neg", arm)
        values = text(CAMP_VALUES)
        self.assertRegex(values, r"(?m)^te_pa_sc_cmm_min_move = 0\.025$")
        self.assertRegex(values, r"(?m)^te_pa_sc_cmm_tolerance = 0\.01$")
        self.assertIn("value = te_pa_sc_cmm_min_move divide = te_pa_gen_camp_mv_cap_for",
                      re.sub(r"\s+", " ", block(CAMP_VALUES, "te_pa_sc_cmm_min_mult")))
        # money against can arm it too: its full total moves the reading by the size against, at least the move
        self.assertGreaterEqual(cfg.NUMBERS["camp_mv_cap_against"], 0.025)
        self.assertIn("has_variable = te_pa_sc_cmm_month", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly"))
        read = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly")
        self.assertIn("te_history_month_index > var:te_pa_sc_cmm_month", read)
        self.assertIn("te_pa_sc_cmm_gap < te_pa_sc_cmm_tolerance", read)


class ReviewFixesTest(unittest.TestCase):
    """The break-it review of 2026-11-30 (items B to I and K)."""

    def test_b_one_spend_a_turn_while_a_law_with_a_stance_is_enacted(self):
        money = block(CAMP_TRIGGERS, "te_pa_can_law_campaign_but_money")
        self.assertIn("te_pa_stake_is_enacting = no", money)
        self.assertIn("te_pa_stake_is_enacting = no", block(POLITICS_TRIGGERS, "te_pa_can_campaign_but_money"))
        # paused while an enactment holds the campaign
        self.assertIn("te_pa_camp_law_enacting = no", money)
        self.assertIn("te_pa_camp_held_by_enactment = no", money)
        self.assertIn("te_pa_can_law_campaign_but_money = yes", block(CAMP_TRIGGERS, "te_pa_can_law_campaign"))

    def test_d_an_exposure_names_the_author_of_its_movement_lines(self):
        verbs = set(re.findall(r"var:te_pa_l_verb \?= (\d+)", block(POLITICS_TRIGGERS, "te_pa_ledger_verb_of_cm")))
        self.assertEqual(verbs, {"43", "44", "183", "184"})
        self.assertIn("te_pa_ledger_reveal = { WHICH = cm }", text(POLITICS_EFFECTS))

    def test_e_and_f_the_page_promises_no_petition_that_cannot_come(self):
        status = block(CAMP_VALUES, "te_pa_camp_status_value")
        order = [int(c) for c in re.findall(r"\} value = (\d+) \}", status)]
        self.assertEqual(order, [8, 9, 1, 2, 10, 3, 4, 6, 7])
        self.assertIn("value = 5", status.split("\n")[2])
        self.assertIn("te_pa_goal_score_value < te_pa_pt_score } value = 6", status)
        self.assertIn("has_variable = te_pa_pl_kind } value = 7", status)
        self.assertIn("te_pa_camp_margin_value < te_pa_pt_margin_min } value = 10", status)
        # every code has its text, and the declaration's own tests on the firm are all covered before 5
        container = block(CUSTOM_LOC, "te_pa_camp_status_text")
        loc = text("localization/english/te_miscellaneous_l_english.yml")
        for code in (1, 2, 3, 4, 6, 7, 8, 9, 10):
            with self.subTest(code=code):
                self.assertRegex(container, rf"var:te_pa_r_camp_status \?= {code} \}}\s*localization_key = "
                                            rf"te_pa_camp_status_{code}\b")
                self.assertRegex(loc, rf"(?m)^ te_pa_camp_status_{code}:0 ")
        can = block(POLITICS_TRIGGERS, "te_pa_can_declare_law")
        for test in ("te_pa_goal_score_value >= te_pa_pt_score", "te_pa_v_conn >= te_pa_pt_conn",
                     "NOT = { has_variable = te_pa_pl_kind }"):
            self.assertIn(test, can)

    def test_f_an_enactment_holds_a_campaign_rather_than_ending_it(self):
        keeps = block(CAMP_TRIGGERS, "te_pa_camp_keeps")
        self.assertRegex(keeps, r"te_pa_camp_goal_asks = yes\s*OR = \{\s*te_pa_camp_law_enacting = yes\s*"
                                r"te_pa_camp_held_by_enactment = yes")
        enacting = block(CAMP_TRIGGERS, "te_pa_camp_law_enacting")
        self.assertIn("te_pa_enacting_law_firm >= te_pa_v_camp_law", enacting)
        self.assertIn("te_pa_enacting_law_firm <= te_pa_v_camp_law", enacting)
        held = block(CAMP_TRIGGERS, "te_pa_camp_held_by_enactment")
        self.assertIn("owner = { enacting_any_law = yes }", held)
        self.assertIn("te_pa_camp_law_enacting = no", held)
        for pick, best in (("law", "te_pa_v_law_best"), ("labor", "te_pa_v_labor_best")):
            self.assertIn(f"{best} > 0", held)
            self.assertIn(f"var:te_pa_g_{pick}_best_law >= te_pa_v_camp_law", held)
            self.assertIn(f"var:te_pa_g_{pick}_best_law <= te_pa_v_camp_law", held)
        # the goal and the ask still match: a change of goal ends it whatever is enacted
        asks = set(re.findall(r"var:te_pa_camp_ask \?= (\d)\s*var:te_pa_goal \?= (\d)",
                              block(CAMP_TRIGGERS, "te_pa_camp_goal_asks")))
        self.assertEqual(asks, {("1", "4"), ("4", "1"), ("5", "6")})
        # the readings for the page are its campaign's law's, not the want's
        read = block(CAMP_EFFECTS, "te_pa_camp_read")
        self.assertNotIn("te_pa_gen_want_", read)
        # its law in force after the enactment: 182
        self.assertIn("te_pa_camp_line = { VERB = 182 }", block(TRUST_EFFECTS, "te_pa_act"))

    def test_g_one_wording_under_publicly_funded_elections(self):
        money = block(CAMP_VALUES, "te_pa_camp_money_value")
        self.assertRegex(money, r"else_if = \{ limit = \{ owner = \{ te_pa_ef_public = yes \} \} value = 2 \}")
        self.assertLess(money.index("te_pa_ef_public"), money.index("te_pa_cm_allowed = no"))
        for name in ("te_pa_camp_money_line", "te_pa_camp_money_tt"):
            self.assertRegex(block(CUSTOM_LOC, name), r"var:te_pa_r_camp_money \?= 2 \}\s*localization_key = "
                                                      r"te_pa_camp_money_law")
        law = re.search(r'(?m)^ te_pa_camp_money_law:0 "(.*)"$',
                        text("localization/english/te_miscellaneous_l_english.yml")).group(1)
        self.assertIn("not known", law)

    def test_h_a_total_gone_at_the_floor_takes_the_secret_records_with_it(self):
        q = block(CAMP_EFFECTS, "te_pa_mvm_quarter_one")
        gone = q[q.index("remove_variable = te_pa_mvt_$MV$"):q.index("else = {")]
        self.assertRegex(gone, r"every_company = \{\s*limit = \{ has_variable = te_pa_cmv_\$MV\$ \}\s*"
                               r"remove_variable = te_pa_cmv_\$MV\$")

    def test_i_who_may_be_funded(self):
        self.assertIn("is_insurrectionary = no", block(CAMP_TRIGGERS, "te_pa_mv_money_for"))
        self.assertIn("te_pa_gen_camp_mv_for = { TEST = te_pa_mv_money_for ", block(CAMP_EFFECTS, "te_pa_camp_mv_pick"))
        excluded = set(cfg.MOVEMENT_MONEY_EXCLUDED)
        self.assertEqual(excluded, {"movement_cultural_majority", "movement_cultural_minority",
                                    "movement_minority_rights", "movement_religious_majority", "movement_religious_minority"})
        fundable = set(re.findall(r"is_political_movement_type = (movement_\w+)",
                                  block(GEN_TRIGGERS, "te_pa_gen_mv_fundable")))
        modifiers = set(re.findall(r"(?m)^te_pa_mvmoney_(movement_\w+) = \{", text(GEN_MODIFIERS)))
        self.assertFalse(excluded & fundable)
        self.assertFalse(excluded & modifiers)
        self.assertEqual(fundable, modifiers)
        # they still count against a law: the page, the box, the backfire and Labor Peace's test read every movement
        self.assertIn("te_pa_mv_counts", block(CAMP_EFFECTS, "te_pa_camp_read"))
        doc = text("docs/systems/mod_systems/private_actors.md")
        self.assertIn("MOVEMENT_MONEY_EXCLUDED", doc)

    def test_k_a_lapse_starts_no_wait(self):
        doc = text("docs/systems/mod_systems/private_actors.md")
        self.assertIn("A petition that lapses", doc)
        lapse = text("common/scripted_effects/te_pa_moves_effects.txt")
        start = lapse.index("\nte_pa_move_lapse = {")
        self.assertNotIn("te_pa_pt_law_answered", lapse[start:lapse.index("\n}", start)])


if __name__ == "__main__":
    unittest.main()
