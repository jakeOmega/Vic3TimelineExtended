"""Private Actors, pulled abroad (docs/systems/mod_systems/private_actors.md § Pulled Abroad; plan Task 10).

What is pinned here:

- kind protection (5) is on the frame with every piece (test_private_actors_moves.KindTest walks them all) and its
  declaring verb is first in Security of Its Assets Abroad's list, campaign money abroad after the bribe;
- the ladder's rungs follow § 7.5's Boldness thresholds (30, 55, 75), its draw weights the lower rungs more (a Python
  replay of the top-down draw gives each rung its weight's share), and only Forbid opens it: a refused petition of any
  other kind (Task 5b's law among them) never climbs, though its Grievance feeds Boldness;
- the defiance's authority modifier is a positive country_authority_cost_add, comes off when the defiant concession
  ends (te_pa_pr_on_close, from Task 9's close) and with the rule (the teardown), and its refresh is the quarter's;
- campaign money abroad spends only through te_pa_spend_funds, never through Task 5a's te_pa_campaign_spend, and its
  lines are always secret until exposed, the host's counterintelligence rolling on it;
- the money of a compensation moves once (treasury to the firm's Funds);
- a pledged concession's loss (driven out, expelled, nationalized) opens the redress before Task 9 closes it, and the
  redress presses vanilla's own play types, with its self-check;
- § 12.2: every effect on another country (relations, Involvement, infamy, plays, claims, momentum and patronage)
  sits in an effect that writes a ledger line, or inside a custom_tooltip, or is named below with its reason (rule
  1); a move abroad is marked on the host, the protector and the interested allies and rivals, and the alert reads
  the mark (rule 3); a play, an incident and an expulsion say who pressed for them (rule 5);
- the ledger's codes sit in Task 10's block, 140-159, each with its tier in the AI probe's table, and each self-check
  has its play-test row;
- review D's fixes (ReviewDTest): Enforce waits out the immunity, the redress reads acting first, presses only a play
  that can open and counts it kept once seen, targets the taker, joins a second loss; one protector request a
  candidate; the AI compensates from its treasury.

Run: .venv/bin/python -m pytest test_private_actors_protect.py -q
"""

import json
import re
import unittest
from fractions import Fraction
from pathlib import Path

from paradox_file_parser import ParadoxFileParser
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
EFFECTS = "common/scripted_effects/te_pa_protect_effects.txt"
TRIGGERS = "common/scripted_triggers/te_pa_protect_triggers.txt"
VALUES = "common/script_values/te_pa_protect_values.txt"
ABROAD = "common/scripted_effects/te_pa_abroad_effects.txt"
EVENTS = "events/te_pa_abroad_events.txt"
MODIFIERS = "common/static_modifiers/te_pa_modifiers.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"

# The effects that change another country, or a country's standing with another (§ 12.2 rules 1 and 2).
FOREIGN = {"change_relations", "create_incident", "create_diplomatic_play", "change_infamy", "add_involvement",
           "add_momentum", "add_claim", "te_pa_gen_pat_add", "set_state_owner", "annex", "create_diplomatic_pact",
           "create_bidirectional_truce", "create_unidirectional_truce",
           # the Concessions track's C5: an AI home's government signs the rights it pledged (te_pa_rights_ai_treaty)
           "create_treaty"}
# The one ledger writer (plan § Storage).
LEDGER = "te_pa_ledger_add"
# Effects with a foreign effect that write no line of their own, each with where the player sees it.
ALLOWED = {
    # Task 9: the Involvement a concession builds each quarter; its opening line (120) names the firm, the Abroad
    # row shows what it has added (te_pa_ab_inv), and a flag it passed under has its line (148)
    "te_pa_cn_involve": "quarterly Involvement, shown on the Abroad row",
    # Organizations Abroad (2026-12-13): the Fund and Undermine buttons start the covert operation, the pact the
    # diplomatic action would have made; the button's tooltip names it (covert_op_launch_summary,
    # te_pa_fb_launch_cost_tt) and it then shows in the Covert Operations tab like any other
    "te_pa_fb_launch": "the operation it starts, named on the button and shown in the Covert Operations tab",
    # the 2026-12-13 pledges design § 11: an AI home signs the Corporate Concessions treaty its pledge promises; the
    # next month's keeping writes its line (135) in both ledgers once the article is in force (te_pa_gp_kept_now)
    "te_pa_gp_ai_treaty": "the treaty, whose keeping writes line 135 in both ledgers the next month",
    # the play a protection pledge presses: a player's from te_pa.143's option or the entry's Demand the Treaty, each
    # naming it (te_pa.143.a's tooltip, te_pa_pje_demand_tt); an AI's from the month. Once the play is seen, the avenge
    # clock writes line 151 in both ledgers, and an article it wins keeps the pledge (135)
    "te_pa_gp_press": "the play, named on te_pa.143's option and Demand the Treaty's tooltip; line 151 and the notice once seen, in either clock",
}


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


def te_pa(folder: str, generated: bool = True) -> dict:
    out = {}
    for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
        if not generated and path.name.startswith("te_pa_gen_"):
            continue
        out.update(parse(path.relative_to(ROOT)))
    return out


def block(rel: str, name: str) -> str:
    source = text(rel)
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


def callers(effects: dict, name: str) -> set:
    return {top for top, (_op, body) in effects.items() if any(k == name for k, _ in walk(body))}


class KindTest(unittest.TestCase):
    def test_protection_is_kind_5_on_the_frame(self):
        self.assertRegex(text("common/script_values/te_pa_moves_values.txt"), r"(?m)^te_pa_move_code_protection = 5$")
        end = block("common/scripted_effects/te_pa_moves_effects.txt", "te_pa_move_end")
        self.assertRegex(end, r"var:te_pa_move_kind \?= 5 \}\s*te_pa_move_close = \{ KIND = protection "
                              r"EVENT = te_pa\.140 \}")
        first = next(items(parse(TRIGGERS)["te_pa_can_declare_protection"][1]))
        self.assertEqual(first, ("te_pa_move_open", "yes"))

    def test_first_in_the_abroad_list_and_money_after_the_bribe(self):
        lst = block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act")
        order = [lst.index(k) for k in ("te_pa_can_declare_protection", "te_pa_can_hire_force", "te_pa_can_bribe",
                                         "te_pa_can_cm_abroad")]
        self.assertEqual(order, sorted(order))

    def test_it_asks_at_trouble_60_or_a_declared_expulsion(self):
        values = parse(VALUES)
        self.assertEqual(values["te_pa_pr_trouble_line"][1], "60")
        asks = block(TRIGGERS, "te_pa_pr_slot_asks")
        self.assertIn("var:te_pa_c$N$_expel ?= 1", asks)
        self.assertIn("var:te_pa_c$N$_trouble >= te_pa_pr_trouble_line", asks)

    def test_its_group_and_favored_weigh_and_relief_goes_first(self):
        rank = block(VALUES, "te_pa_pr_rank_value")
        self.assertIn("var:te_pa_ig_gov ?= 1", rank)
        self.assertIn("var:te_pa_posture ?= 1", rank)
        self.assertIn("max = te_pa_pr_rank_cap", rank)
        cap = int(parse(VALUES)["te_pa_pr_rank_cap"][1])
        self.assertLess(cap, int(parse("common/script_values/te_pa_relief_values.txt")["te_pa_relief_rank_base"][1]))
        self.assertIn("te_pa_move_nom_rank value = te_pa_pr_rank_value", block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act"))

    def test_the_end_event(self):
        event = block(EVENTS, "te_pa.140")
        self.assertIn("te_pa_on = yes", event)
        self.assertIn("save_scope_as = te_pa_home", event)
        # a Favored firm's left to its countdown on the frontier: the default's tooltip says what follows
        self.assertIn("te_pa_pr_default_colony_tt", event)

    def test_the_ai_answer_weighs_the_specs_terms(self):
        lean = block(VALUES, "te_pa_ai_lean_protection")
        for term in ("te_pa_ai_pr_strength_term", "te_pa_ai_pr_infamy_term", "te_pa_ai_pr_pact_term",
                     "te_pa_ai_pr_ruler_term", "te_pa_ai_pr_ig_term"):
            self.assertIn(term, lean)
        why = block(VALUES, "te_pa_ai_why_protection")
        self.assertEqual(set(re.findall(r"value = (\d+)", why)), {"11", "12", "13", "14", "15"})
        reasons = text("common/customizable_localization/te_pa_custom_loc.txt")
        for code in range(11, 16):
            self.assertIn(f"localization_key = te_pa_why_{code}", reasons)


class MilitaryTiesTest(unittest.TestCase):
    """The system reads an alliance or a defensive pact in force through a trigger of its own. The mod's shared one,
    te_treaty_parties_have_military_ties, is written for a treaty article's can_ratify and reads scope:treaty, the
    draft being ratified: called from a pulse it logged "Undefined event target 'treaty'" for every treaty binding
    the two countries and read no ties (seen in game on 2026-11-29: 60 errors in 95 days, from the notices a petition
    for investment rights sends to the countries concerned)."""

    def test_no_private_actors_file_calls_the_ratifying_trigger(self):
        for path in sorted((ROOT / "common").rglob("te_pa_*.txt")):
            code = "\n".join(line.split("#", 1)[0] for line in path.read_text(encoding="utf-8-sig").splitlines())
            self.assertNotIn("te_treaty_parties_have_military_ties", code, path.name)

    def test_the_systems_own_reads_treaties_in_force_only(self):
        ties = parse(TRIGGERS)["te_pa_military_ties"][1]
        self.assertNotIn("scope:treaty", str(ties))
        treaty = dict(items(ties))["any_scope_treaty"]
        self.assertEqual(dict(items(treaty))["binds"], "$OTHER$")
        kinds = {v for k, v in items(dict(items(dict(items(treaty))["any_scope_article"]))["OR"]) if k == "has_type"}
        self.assertEqual(kinds, {"alliance", "defensive_pact"})

    def test_its_callers_pass_the_other_country(self):
        used = 0
        for rel in (TRIGGERS, VALUES):
            used += len(re.findall(r"te_pa_military_ties = \{ OTHER = [^ }]+ \}", text(rel)))
        self.assertEqual(used, 4)


class AnswersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = te_pa("common/scripted_effects")

    def test_back_commits_involvement_and_the_guarantee_or_colonization_rights(self):
        back = block(EFFECTS, "te_pa_pr_back")
        self.assertIn("te_pa_pr_back_involve = yes", back)
        self.assertIn("add_claim = scope:te_pa_home", back)
        self.assertIn("scope:te_pa_home = { te_pa_pr_col_rights = yes }", back)
        # in a country the pledge is the firm's (te_pa_gp_open, the 2026-12-13 pledges design), which marks the slot
        self.assertIn("scope:te_pa_cn_firm = { te_pa_gp_open = yes }", back)
        self.assertIn("value = te_pa_pr_guard_relations", back)
        self.assertIn("value = te_pa_pr_back_inv", block(EFFECTS, "te_pa_pr_back_involve"))
        values = parse(VALUES)
        self.assertEqual(values["te_pa_pr_guard_cut"][1], "30")
        self.assertEqual(values["te_pa_pr_guard_relations"][1], "-20")
        self.assertEqual(values["te_pa_pr_pledge_years"][1], "10")
        # the guarantee holds Trouble down while the pledge holds, as a term of Task 9's Trouble
        trouble = block("common/script_values/te_pa_abroad_values.txt", "te_pa_cn_trouble_value")
        self.assertIn("VAR = te_pa_cn_w_pledge } } subtract = te_pa_pr_guard_cut", trouble)

    def test_back_on_the_frontier_takes_vanillas_colonization_rights(self):
        # the pact a won native uprising leaves (the second country grants it to the first, so the home creates it)
        # and the truce its requirement_to_maintain reads, both ways, for the pledge's ten years
        rights = block(EFFECTS, "te_pa_pr_col_rights")
        self.assertIn("create_diplomatic_pact = { country = scope:te_pa_pr_cr_host type = colonization_rights }", rights)
        truce = re.search(r"create_bidirectional_truce = \{ country = scope:te_pa_pr_cr_host months = (\d+) \}", rights)
        self.assertTrue(truce)
        self.assertEqual(int(truce.group(1)), int(parse(VALUES)["te_pa_pr_pledge_years"][1]) * 12)
        self.assertLess(rights.index("create_bidirectional_truce"), rights.index("create_diplomatic_pact"))
        for guard in ("is_country_type = decentralized", "NOT = { has_war_with = scope:te_pa_pr_cr_host }",
                      "NOT = { has_diplomatic_pact = { who = scope:te_pa_pr_cr_host type = colonization_rights } }"):
            self.assertIn(guard, rights)
        vanilla = json.loads((ROOT / "vanilla_parsed/common/diplomatic_actions.json").read_text(encoding="utf-8"))
        self.assertIn('"is_colonization_rights": ["=", "yes"]', json.dumps(vanilla["colonization_rights"]))
        self.assertIn("has_truce_with", json.dumps(vanilla["colonization_rights"]))
        # the trading post's doubled growth is the fallback: only while the home holds no rights over the host
        post = block("common/script_values/te_pa_abroad_values.txt", "te_pa_cn_post_mult")
        self.assertIn("multiply = te_pa_pr_back_post_mult", post)
        write = block(ABROAD, "te_pa_cn_post_write")
        self.assertIn("te_pa_st_post_back", write)
        self.assertRegex(write, r"VAR = te_pa_c\$N\$_back \} \}\s*trigger_if = \{\s*limit = \{ exists = "
                                r"scope:te_pa_cn_post_host \}\s*NOT = \{ scope:te_pa_home = \{ has_diplomatic_pact = "
                                r"\{ who = scope:te_pa_cn_post_host type = colonization_rights \} \} \}")

    def test_forbid_costs_the_firm_and_opens_the_ladder(self):
        refuse = block(EFFECTS, "te_pa_answer_protection_refuse")
        self.assertIn("te_pa_conn_set = { TO = te_pa_conn_after_forbid WHY = ev }", refuse)
        self.assertEqual(parse(VALUES)["te_pa_pr_forbid_conn"][1], "30")
        forbid = block(EFFECTS, "te_pa_pr_forbid_do")
        self.assertIn("name = te_pa_sa_backers", forbid)
        self.assertIn("value = te_pa_pr_forbid_relations", forbid)
        # Grievance +1 is the frame's, the one ruling against the firm
        self.assertNotIn("te_pa_griev", refuse)

    def test_only_forbid_climbs(self):
        self.assertEqual(callers(self.effects, "te_pa_ld_climb"), {"te_pa_pr_forbid"})
        # te_pa_pr_forbid runs through te_pa_pr_on_slot = { DO = forbid }, which only Forbid's effect passes
        dispatched = {top for top, (_op, body) in self.effects.items()
                      for k, v in walk(body) if k == "te_pa_pr_on_slot" and dict(items(v)).get("DO") == "forbid"}
        self.assertEqual(dispatched, {"te_pa_pr_forbid_do"})
        self.assertEqual(callers(self.effects, "te_pa_pr_forbid_do"), {"te_pa_answer_protection_refuse"})
        # the refusal of a law petition gives Grievance and nothing more
        self.assertNotIn("te_pa_ld_", block("common/scripted_effects/te_pa_politics_effects.txt",
                                            "te_pa_answer_law_refuse"))

    def test_the_involvement_built_is_taken_back(self):
        back = block(EFFECTS, "te_pa_pr_take_back")
        self.assertIn("multiply = -1", back)
        self.assertIn("te_pa_pr_take_back", back)
        for rung in ("te_pa_ld_comply", "te_pa_ld_quiet"):
            self.assertIn("te_pa_pr_take_back = { N = $N$ }", block(EFFECTS, rung))


class LadderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parse(VALUES)

    def test_the_thresholds_are_the_specs(self):
        self.assertEqual([self.values[k][1] for k in ("te_pa_ld_quiet_line", "te_pa_ld_defy_line",
                                                      "te_pa_ld_protector_line")], ["30", "55", "75"])

    def test_each_rung_needs_its_boldness(self):
        climb = block(EFFECTS, "te_pa_ld_climb")
        self.assertRegex(climb, r"var:te_pa_ld_bold >= te_pa_ld_protector_line\s*exists = scope:te_pa_pp_cand")
        self.assertRegex(climb, r"var:te_pa_ld_rung \?= 1\s*var:te_pa_ld_bold >= te_pa_ld_defy_line")
        self.assertRegex(climb, r"var:te_pa_ld_rung \?= 1\s*var:te_pa_ld_bold >= te_pa_ld_quiet_line")
        # the draw runs top down, each rung once the higher has not been drawn
        order = [climb.index(f"chance = te_pa_ld_p_{r}") for r in ("protector", "defy", "quiet")]
        self.assertEqual(order, sorted(order))
        self.assertRegex(climb, r"else = \{\s*te_pa_ld_comply")

    def test_the_draw_weights_the_lower_rungs(self):
        w = {r: Fraction(self.values[f"te_pa_ld_w_{r}"][1]) for r in ("comply", "quiet", "defy", "protector")}
        self.assertGreater(w["comply"], w["quiet"])
        self.assertGreater(w["quiet"], w["defy"])
        self.assertGreater(w["defy"], w["protector"])
        # the top-down draw's chances, as te_pa_ld_p_* compute them
        p_prot = w["protector"] / (w["comply"] + w["quiet"] + w["defy"] + w["protector"])
        p_defy = w["defy"] / (w["comply"] + w["quiet"] + w["defy"])
        p_quiet = w["quiet"] / (w["comply"] + w["quiet"])
        # a firm allowed every rung lands on each at its weight's share
        total = sum(w.values())
        reached = 1 - p_prot
        got = {"protector": p_prot, "defy": reached * p_defy}
        reached *= 1 - p_defy
        got["quiet"] = reached * p_quiet
        got["comply"] = reached * (1 - p_quiet)
        for rung in w:
            self.assertEqual(got[rung], w[rung] / total, rung)
        for name, rungs in (("te_pa_ld_p_protector", ("comply", "quiet", "defy", "protector")),
                            ("te_pa_ld_p_defy", ("comply", "quiet", "defy")), ("te_pa_ld_p_quiet", ("comply", "quiet"))):
            body = block(VALUES, name)
            for r in rungs:
                self.assertIn(f"te_pa_ld_w_{r}", body)
            self.assertIn("multiply = 100", body)

    def test_one_boldness_with_the_specs_terms(self):
        # Second pass § 6.7: nine signed terms (test_private_actors_scales.py pins them and their scales).
        bold = block(VALUES, "te_pa_ladder_bold_value")
        for term in ("te_pa_bd_base_value", "te_pa_bd_temper_value", "te_pa_bd_swing_value",
                     "te_pa_bd_griev_value", "te_pa_bd_power_value", "te_pa_bd_funds_value",
                     "te_pa_bd_attach_value", "te_pa_bd_cn_value", "te_pa_bd_reach_value", "min = 0", "max = 100"):
            self.assertIn(term, bold)
        self.assertIn("navy_size", block(VALUES, "te_pa_bd_reach_value"))
        # 2026-11-29: the most troubled concession's state had gone (a null state, 10 lines); it is asked to exist
        self.assertRegex(block(VALUES, "te_pa_bd_reach_value"),
                         r"has_variable = te_pa_cn_worst\s+exists = var:te_pa_cn_worst")
        self.assertIn("gold_reserves", block(VALUES, "te_pa_bd_funds_value"))
        self.assertIn("te_pa_v_attach", block(VALUES, "te_pa_bd_attach_value"))
        # Task 8's Boldness reads the same figure, and the swing is in it
        self.assertIn("value = te_pa_ladder_bold_value",
                      block("common/script_values/te_pa_relief_values.txt", "te_pa_boldness_value"))
        self.assertIn("te_pa_v_bold_swing", block(VALUES, "te_pa_bd_swing_value"))
        # the firm's detail shows it
        self.assertIn("te_pa_r_ladder_bold", pa_gui(ROOT) + text(
            "localization/english/te_miscellaneous_l_english.yml"))

    def test_a_declined_protector_falls_back_down(self):
        declined = block(EFFECTS, "te_pa_pp_declined")
        self.assertIn("te_pa_ld_defy = { N = $N$ }", declined)
        self.assertIn("te_pa_ld_quiet = { N = $N$ }", declined)
        seek = block(EFFECTS, "te_pa_ld_seek")
        self.assertIn("trigger_event = { id = te_pa.141 popup = yes }", seek)
        self.assertIn("save_scope_as = te_pa_pp_cand", seek)


class DefianceTest(unittest.TestCase):
    def test_the_modifier_is_a_positive_authority_cost(self):
        body = dict(items(parse(MODIFIERS)["te_pa_pr_defiance"][1]))
        self.assertGreater(float(body["country_authority_cost_add"]), 0)
        self.assertNotIn("country_authority_add", body)

    def test_it_lasts_while_the_defiant_concession_stands(self):
        refresh = block(EFFECTS, "te_pa_pr_country_refresh")
        self.assertLess(refresh.index("remove_modifier = te_pa_pr_defiance"),
                        refresh.index("add_modifier = { name = te_pa_pr_defiance }"))
        self.assertIn("te_pa_pr_country_defied = yes", refresh)
        self.assertIn("te_pa_pr_quarter = yes", block("common/scripted_effects/te_pa_core_effects.txt",
                                                       "te_pa_quarter"))
        # it ends with the concession: Task 9's close calls the hook, which takes it off once none defies
        self.assertIn("te_pa_pr_on_close = { N = $N$ }", block(ABROAD, "te_pa_cn_close"))
        self.assertIn("te_pa_pr_defiance_check = yes", block(EFFECTS, "te_pa_pr_on_close"))
        self.assertIn("remove_modifier = te_pa_pr_defiance", block(EFFECTS, "te_pa_pr_defiance_check"))
        # a defiance counts only while its concession stands
        self.assertIn("te_pa_pr_slot_on", block(TRIGGERS, "te_pa_pr_defying"))

    def test_the_teardown_takes_the_four(self):
        teardown = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown")
        for name in ("te_pa_pr_defiance", "te_pa_pr_broken_word", "te_pa_pr_reversal", "te_pa_pr_redress_infamy"):
            self.assertIn(f"remove_modifier = {name}", teardown)
        self.assertIn("remove_modifier = te_pa_pr_defiance", block("common/scripted_effects/te_pa_core_effects.txt",
                                                             "te_pa_teardown"))

    def test_enforcing_is_a_suit_on_the_case_clock(self):
        begin = block(EFFECTS, "te_pa_pr_enforce_begin")
        self.assertIn("te_pa_case_end value = te_pa_case_end_value", begin)
        self.assertIn("te_pa_case_defy value = 1", begin)
        monthly = block("common/scripted_effects/te_pa_actions_effects.txt", "te_pa_case_monthly")
        self.assertRegex(monthly, r"var:te_pa_case_defy \?= 1\s*\}\s*te_pa_pr_defy_verdict = yes")
        verdict = block(EFFECTS, "te_pa_pr_defy_verdict")
        self.assertLess(verdict.index("remove_variable = te_pa_case_end"), verdict.index("random"))
        self.assertIn("te_pa_holdings_scale = { KEEP = te_pa_pr_enforce_keep }", verdict)
        sguis = text("common/scripted_guis/te_pa_sguis.txt")
        self.assertIn("te_pa_sa_enforce_sgui = {", sguis)


class CampaignAbroadTest(unittest.TestCase):
    def test_it_spends_only_through_the_one_spender(self):
        body = block(EFFECTS, "te_pa_do_cm_abroad")
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_pr_cm_cost_value USE = secret }", body)
        keys = {k for _n, (_op, b) in parse(EFFECTS).items() for k, _ in walk(b)}
        self.assertNotIn("te_pa_campaign_spend", keys)
        # no write of te_pa_funds in this file: Compensate credits it through te_pa_income (SpendTest's allowed list)
        writes = re.findall(r"name = te_pa_funds value = (\w+)", text(EFFECTS))
        self.assertEqual(writes, [])

    def test_it_is_always_secret(self):
        spent = block(EFFECTS, "te_pa_pr_cm_spent")
        self.assertIn("te_pa_pr_cm_log = { N = $N$ VERB = 153 KNOWN = 0 }", spent)
        self.assertIn("VERB = 158 KNOWN = 0", spent)
        self.assertEqual(re.findall(r"VERB = 153 KNOWN = (\d)", text(EFFECTS)), ["0"])
        roll = block(EFFECTS, "te_pa_pr_cm_roll")
        self.assertIn("chance = te_pa_pr_expose_value", roll)
        self.assertIn("te_pa_spy_expose_value", block(VALUES, "te_pa_pr_expose_value"))
        exposed = block(EFFECTS, "te_pa_pr_cm_exposed")
        for part in ("te_pa_exposure_costs = yes", "value = te_pa_pr_cm_relations", "te_pa_pr_reveal = { VERB = 153 }",
                     "te_pa_c$N$_cm_x value = te_pa_pr_cm_until"):
            self.assertIn(part, exposed)

    def test_it_needs_boldness_30_and_a_state_that_stood_aside_or_was_not_asked(self):
        self.assertEqual(parse(VALUES)["te_pa_pr_cm_bold"][1], "30")
        self.assertIn("te_pa_ladder_bold_value >= te_pa_pr_cm_bold", block(TRIGGERS, "te_pa_can_cm_abroad_but_money"))
        ok = block(TRIGGERS, "te_pa_pr_cm_slot_ok")
        self.assertIn("NOT = { var:te_pa_c$N$_answer ?= 1 }", ok)
        self.assertIn("NOT = { var:te_pa_c$N$_answer ?= -1 }", ok)
        self.assertIn("te_pa_private_ownership_ended = yes", ok)

    def test_an_exposure_raises_trouble_and_halves_an_expulsions_cost(self):
        trouble = block("common/script_values/te_pa_abroad_values.txt", "te_pa_cn_trouble_value")
        self.assertIn("VAR = te_pa_cn_w_cm_x } } add = te_pa_pr_cm_trouble", trouble)
        self.assertEqual(parse(VALUES)["te_pa_pr_cm_trouble"][1], "20")
        # staged at the expulsion's end, which the expulsion and te_pa.120's tooltip both read
        self.assertIn("te_pa_ex_ev_rel value = te_pa_pr_ex_relations_value", block(ABROAD, "te_pa_ex_end"))
        self.assertIn("value = te_pa_ex_ev_rel_value", block(ABROAD, "te_pa_ex_expel"))


class MoneyAndRedressTest(unittest.TestCase):
    def test_a_compensation_moves_money_once(self):
        # second pass § 6.1: treasury to firm, no leg through the pool
        credit = block(EFFECTS, "te_pa_pp_compensated")
        self.assertIn("add_treasury = te_pa_pp_comp_treasury", credit)
        self.assertNotIn("add_investment_pool", credit)
        self.assertEqual(credit.count("te_pa_income = { AMOUNT = var:te_pa_pp_comp_paid SRC = other }"), 1)
        self.assertIn("subtract = var:te_pa_pp_comp_amt", block(VALUES, "te_pa_pp_comp_treasury"))

    def test_a_pledged_concession_lost_opens_the_avenge_clock_before_it_closes(self):
        abroad = text(ABROAD)
        for verb in ("124", "131", "133"):
            for m in re.finditer(r"te_pa_cn_close = \{ N = (\S+) VERB = %s \}" % verb, abroad):
                before = abroad[max(0, m.start() - 200):m.start()]
                self.assertIn("te_pa_pr_lost = { N = ", before, verb)

    def test_the_avenge_clock_asks_and_breaks(self):
        # the press itself is test_private_actors_pledge_abroad's (Task 4 of the 2026-12-13 pledges plan)
        self.assertIn("country_infamy_generation_mult", block(MODIFIERS, "te_pa_pr_redress_infamy"))
        monthly = block(EFFECTS, "te_pa_gp_avenge_month")
        self.assertLess(monthly.index("remove_variable = te_pa_gp_new"), monthly.index("trigger_event"))
        self.assertIn("te_pa_gp_break = yes", monthly)


class LegibilityTest(unittest.TestCase):
    """§ 12.2 rule 1: no hidden switch. Every effect on another country sits in an effect that writes a ledger line, or
    inside a custom_tooltip, or every effect that calls it does; the rest are named in ALLOWED with their reason."""

    @classmethod
    def setUpClass(cls):
        cls.effects = {k: v for k, v in te_pa("common/scripted_effects", generated=False).items()
                       if not k.startswith("te_pa_debug_")}
        cls.generated = parse("common/scripted_effects/te_pa_gen_effects.txt")
        cls.all = {**cls.generated, **cls.effects}
        cls._reach = {}

    def calls(self, body, args=None):
        """The te_pa effects a body calls, a $X$ name filled from the call's own arguments."""
        out = set()
        for key, value in walk(body):
            name = key
            if "$" in key and args:
                for a, v in args.items():
                    name = name.replace(f"${a}$", str(v))
            if name in self.all:
                call_args = dict(items(value)) if isinstance(value, (dict, list)) else {}
                out.add((name, tuple(sorted((k, v) for k, v in call_args.items() if isinstance(v, str)))))
        return out

    def reaches_ledger(self, name, args=(), seen=None):
        seen = set() if seen is None else seen
        if (name, args) in seen:
            return False
        seen.add((name, args))
        body = self.all[name][1]
        if any(k == LEDGER for k, _ in walk(body)):
            return True
        return any(self.reaches_ledger(n, a, seen) for n, a in self.calls(body, dict(args)))

    def foreign_outside_tooltips(self, body) -> list:
        found = []

        def visit(node, in_tt):
            for key, value in items(node):
                if key in FOREIGN and not in_tt:
                    found.append(key)
                if isinstance(value, (dict, list)):
                    visit(value, in_tt or key == "custom_tooltip")

        visit(body, False)
        return found

    def legible(self, name, seen=None) -> bool:
        seen = set() if seen is None else seen
        if name in seen:
            return False
        seen.add(name)
        if self.reaches_ledger(name) or name in ALLOWED:
            return True
        up = {top for top, (_op, body) in self.effects.items()
              if any(n == name for n, _a in self.calls(body, None))}
        up |= {top for top, (_op, body) in self.effects.items()
               for k, v in walk(body) if "$" in k and k.startswith("te_pa_")
               and any(name == k.replace(f"${a}$", str(val)) for a, val in
                       (dict(items(v)).items() if isinstance(v, (dict, list)) else []))}
        return bool(up) and all(self.legible(u, seen) for u in up)

    def test_every_effect_on_another_country_is_logged_or_tooltipped(self):
        bad = []
        for name, (_op, body) in sorted(self.effects.items()):
            if self.foreign_outside_tooltips(body) and not self.legible(name):
                bad.append((name, self.foreign_outside_tooltips(body)))
        self.assertEqual(bad, [], "an effect on another country no ledger line or tooltip names (§ 12.2 rule 1)")

    def test_the_test_sees_each_kind(self):
        # it reads relations, Involvement, incidents, plays, claims, pacts, truces, momentum and patronage where the
        # system has them
        seen = {k for _n, (_op, body) in self.effects.items() for k, _ in walk(body) if k in FOREIGN}
        self.assertLessEqual({"change_relations", "add_involvement", "create_incident", "create_diplomatic_play",
                              "add_claim", "create_diplomatic_pact", "create_bidirectional_truce", "add_momentum",
                              "te_pa_gen_pat_add"}, seen)

    def test_allowed_names_still_hold_a_foreign_effect(self):
        for name in ALLOWED:
            self.assertTrue(self.foreign_outside_tooltips(self.effects[name][1]), name)

    def test_event_options_and_scripted_guis(self):
        for rel in [*(ROOT / "events").glob("te_pa_*.txt"), ROOT / "common/scripted_guis/te_pa_sguis.txt"]:
            for name, (_op, body) in parse(rel.relative_to(ROOT)).items():
                for key, value in walk(body):
                    if key in ("option", "effect") and isinstance(value, (dict, list)):
                        foreign = self.foreign_outside_tooltips(value)
                        if foreign:
                            reached = any(self.reaches_ledger(n, a) for n, a in self.calls(value))
                            self.assertTrue(reached, (rel.name, name, foreign))


class RuleThreeAndFiveTest(unittest.TestCase):
    def test_a_move_abroad_is_marked_on_those_it_concerns(self):
        mark = block(EFFECTS, "te_pa_fm_mark_all")
        self.assertIn("scope:te_pa_fm_host ?= {", mark)
        self.assertIn("scope:te_pa_fm_prot ?= { te_pa_fm_mark_one", mark)
        self.assertIn("every_country = {", mark)
        self.assertIn("has_strategic_region_interest_tier", mark)
        for other in ("scope:te_pa_fm_home", "scope:te_pa_fm_host", "scope:te_pa_fm_third"):
            self.assertIn(f"te_pa_fm_tied = {{ OTHER = {other} }}", mark)
        tied = block(TRIGGERS, "te_pa_fm_tied")
        self.assertIn("te_pa_military_ties", tied)
        self.assertIn("type = rivalry", tied)
        self.assertIn("te_pa_fm_mark_all = { KIND = 5 }", block(EFFECTS, "te_pa_pr_mark_declared"))
        self.assertIn("te_pa_fm_mark_all = { KIND = 6 }", block(EFFECTS, "te_pa_pp_accept"))
        alerts = parse("common/alert_types/te_pa_alerts.txt")
        valid = dict(items(dict(items(alerts["te_pa_move_abroad"][1]))["valid"]))
        self.assertEqual(valid["te_pa_on"], "yes")
        self.assertEqual(valid["has_variable"], "te_pa_fm_months")
        # the top bar only for the countries the move is between (the home, the protector, the host); a bystander,
        # the ally or rival of one with an interest in the region, has the feed notice alone (the owner, 2026-11-30)
        party = dict(items(valid["OR"]))
        self.assertEqual(party["var:te_pa_fm_home"], "this")
        self.assertEqual(party["var:te_pa_fm_prot"], "this")
        self.assertEqual(dict(items(party["var:te_pa_fm_state"])), {"owner": "prev"})
        self.assertIn("post_notification = te_pa_foreign_move", block(EFFECTS, "te_pa_fm_mark_one"))
        self.assertIn("change_variable = { name = te_pa_fm_months add = -1 }", block(EFFECTS, "te_pa_pr_monthly"))
        self.assertIn("te_pa_fm_clear = yes", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown"))

    def test_the_alert_says_the_move_is_over_once_its_mark_is_gone(self):
        # The top bar can keep the alert after its `valid` turns false, and its text is read live: Byzantium's save of
        # 5 March 1998 held no te_pa_fm_* while "A Move Abroad" showed blank names, NULL_STATE and 0 months
        # (2026-12-01). So the text's first line is for a mark that is gone, and reads none of it.
        custom = parse("common/customizable_localization/te_pa_custom_loc.txt")
        texts = [dict(items(v)) for k, v in items(custom["te_pa_fm_kind_now"][1]) if k == "text"]
        first = texts[0]
        self.assertEqual(dict(items(dict(items(first["trigger"]))["NOT"])), {"has_variable": "te_pa_fm_months"})
        key = first["localization_key"]
        misc = text("localization/english/te_miscellaneous_l_english.yml")
        line = re.search(rf"^ {key}:0 \"(.*)\"$", misc, re.M)
        self.assertIsNotNone(line, key)
        self.assertNotIn("te_pa_fm_", line.group(1))
        # the alert and the feed notice both read it
        notes = text("localization/english/te_notifications_l_english.yml")
        for desc in ("alert_te_pa_move_abroad_desc", "notification_te_pa_foreign_move_desc"):
            self.assertRegex(notes, rf"(?m)^ {desc}:0 \"\[GetPlayer\.GetCustom\('te_pa_fm_kind_now'\)\]\"$")

    def test_a_play_an_incident_and_an_expulsion_say_who_pressed(self):
        self.assertIn("post_notification = te_pa_play_pressed", block(EFFECTS, "te_pa_gp_note"))
        # once the play is seen (te_pa_gp_acted): a press that opened none says nothing
        month = block(EFFECTS, "te_pa_gp_avenge_month")
        self.assertLess(month.index("te_pa_gp_acted = yes"), month.index("te_pa_gp_note = yes"))
        self.assertNotIn("te_pa_gp_note", block(EFFECTS, "te_pa_gp_press_failed"))
        self.assertIn("post_notification = te_pa_incident", block(ABROAD, "te_pa_cn_incident"))
        notes = text("localization/english/te_notifications_l_english.yml")
        expel = re.search(r"^ notification_te_pa_expel_declared_desc:0 \"(.*)\"$", notes, re.M).group(1)
        self.assertIn("GetCustom('te_pa_ex_why_now')", expel)
        self.assertIn("te_pa_note_firm", re.search(r"^ notification_te_pa_play_pressed_desc:0 \"(.*)\"$", notes,
                                                   re.M).group(1))

    def test_a_host_can_act_on_a_firm_whose_petition_it_sees(self):
        # rule 6: the Abroad row says a petition is coming, and Expel (Task 9) and Inquire sit on the row
        self.assertIn("te_pa_ab_pet", block(EFFECTS, "te_pa_pr_row_copy"))
        # the row's fields are te_pa_ab_row_fill's (the second pass's W3: the state card's concession lines take them too)
        self.assertIn("te_pa_ab_row_fill = { N = $N$ }", block(ABROAD, "te_pa_ab_row_make"))
        self.assertIn("te_pa_pr_row_copy = { N = $N$ }", block(ABROAD, "te_pa_ab_row_fill"))
        gui = pa_gui(ROOT)
        self.assertIn("te_pa_ab_inquire_button = {", gui)
        self.assertIn("te_pa_ab_expel_button = {", gui)


class TiesAndLedgerTest(unittest.TestCase):
    def test_decolonizations_nationalization_makes_the_firm_petition(self):
        for how in ("te_pa_cn_nationalize_close", "te_pa_cn_nationalize_trouble"):
            self.assertIn("te_pa_pr_nat_petition = { N = $N$ }", block(ABROAD, how))
        self.assertIn("te_pa_move_nominate = { KIND = protection }", block(EFFECTS, "te_pa_pr_nat_petition"))

    def test_the_codes_sit_in_task_10s_block_with_their_lines_and_tiers(self):
        # 140-159 Task 10's; 135-137 the protection pledge's (the 2026-12-13 pledges design)
        codes = {int(c) for c in re.findall(r"VERB = (\d+)", text(EFFECTS))}
        self.assertEqual(codes, set(range(140, 160)) | {135, 136, 137})
        loc = text("common/customizable_localization/te_pa_custom_loc.txt")
        probe = (ROOT / "scripts/generators/gen_ai_probe.py").read_text(encoding="utf-8")
        for code in sorted(codes):
            self.assertIn(f"localization_key = te_pa_ledger_verb_{code}", loc)
            self.assertRegex(probe, r"\n    %d: \(\"" % code)

    def test_every_self_check_has_its_row(self):
        names = set(re.findall(r"TE_SELF_CHECK (?:OK|BROKEN) (\w+)", text(EFFECTS)))
        self.assertEqual(names, {"colonization_rights_pact", "cc_demand_play", "involvement_taken_back", "fix_inv_add",
                                 "fix_inv_take"})
        rows = text(PLAYTEST)
        for name in names:
            self.assertRegex(rows, r"\| `" + name + r"`")

    def test_the_firm_cleared_and_the_teardown(self):
        self.assertIn("save_scope_as = te_pa_pr_gone_firm", block("common/scripted_effects/te_pa_core_effects.txt",
                                                          "te_pa_clear_firm"))
        slot = block(ABROAD, "te_pa_cn_slot_drop")
        for var in ("answer", "pledge", "back", "quiet", "defy", "seek", "flag", "cm", "cm_s", "cm_x", "cm_ig",
                    "inq"):
            self.assertIn(f"VAR = te_pa_c$N$_{var} }}", slot)


class ReviewDTest(unittest.TestCase):
    """The fixes of review D to Task 10's chain, each pinned where it lives."""

    @classmethod
    def setUpClass(cls):
        cls.fx = text(EFFECTS)
        cls.tr = text(TRIGGERS)
        cls.misc = text("localization/english/te_miscellaneous_l_english.yml")

    # Ruling 2: Enforce the Order reads the ten years a lost case gives the firm.
    def test_enforce_waits_out_the_immunity(self):
        row = block(TRIGGERS, "te_pa_sa_can_enforce_row")
        self.assertIn("te_pa_wait_over = { VAR = te_pa_suit_immune_until }", row)
        self.assertIn("text = te_pa_sa_not_immune_tt", row)
        self.assertIn("te_pa_suit_immune_until value = te_pa_case_bar_value", block(EFFECTS, "te_pa_pr_defy_verdict"))

    # Ruling 4: an AI home at war with the taker keeps its word.
    def test_acting_is_read_before_a_new_avenge_clock_decides(self):
        monthly = block(EFFECTS, "te_pa_gp_avenge_month")
        self.assertLess(monthly.index("te_pa_gp_acted = yes"), monthly.index("has_variable = te_pa_gp_new"))
        self.assertLess(monthly.index("te_pa_gp_acted = yes"), monthly.index("te_pa_gp_ai_presses = no"))

    # Ruling 5: a press that opens no play is no pledge kept.
    def test_a_press_needs_a_play_that_can_open_and_is_seen(self):
        can = block(TRIGGERS, "te_pa_gp_can_press")
        self.assertEqual(can.count("is_diplomatic_play_committed_participant = no"), 2)
        self.assertIn("NOT = { has_war_with = scope:te_pa_gp_other_now }", can)
        for part in ("text = te_pa_gp_free_tt", "text = te_pa_gp_other_free_tt"):
            self.assertIn(part, can)
        # a press still waiting to be seen blocks another
        self.assertIn("NOT = { scope:te_pa_gp_firm_now ?= { has_variable = te_pa_gp_pressed } }", can)
        monthly = block(EFFECTS, "te_pa_gp_avenge_month")
        self.assertRegex(monthly, r"var:te_pa_gp_pressed < te_history_month_index\s*\}\s*te_pa_gp_press_failed = yes")
        failed = block(EFFECTS, "te_pa_gp_press_failed")
        self.assertIn("te_pa_drop = { VAR = te_pa_pr_play_until }", failed)
        # an AI home that would press does so when it can
        self.assertRegex(monthly, r"te_pa_gp_ai_presses = yes\s*te_pa_gp_ai_free_to_press = yes\s*\}\s*\}\s*"
                                  r"save_scope_as = te_pa_gp_firm_now\s*"
                                  r"if = \{\s*limit = \{ scope:te_pa_home = \{ te_pa_gp_can_press = yes \} \}\s*"
                                  r"te_pa_gp_press = yes")
        # the player's option is greyed with its reasons while either side is committed
        option = block(EVENTS, "te_pa.143").split("option = {")[1]
        for part in ("trigger = { te_pa_gp_can_press = yes }", "show_as_unavailable = { always = yes }",
                     "highlighted_option = yes"):
            self.assertIn(part, option)

    # Ruling 7: the avenge clock goes against the country that took the concession, saved at the loss.
    def test_the_avenge_clock_targets_the_taker(self):
        lost = block(EFFECTS, "te_pa_pr_lost")
        self.assertIn("$CAUSE$ = { save_scope_as = te_pa_gp_taker_new }", lost)
        self.assertNotIn("owner = { save_scope_as = te_pa_gp_taker_new }", lost)
        abroad = text(ABROAD)
        calls = re.findall(r"te_pa_pr_lost = \{ N = \S+ CAUSE = (\S+) HOW = \d \}", abroad)
        self.assertEqual(len(calls), len(re.findall(r"te_pa_pr_lost = \{", abroad)))
        self.assertEqual(set(calls), {"scope:te_pa_home", "scope:te_pa_ex_host_now", "scope:te_pa_cn_nat_host"})

    # Ruling 8: one protector request at a time per candidate, and no mark stranded.
    def test_one_request_a_candidate_and_its_mark_cleared(self):
        self.assertIn("NOT = { has_variable = te_pa_pq_firm }", block(TRIGGERS, "te_pa_pp_can_protect"))
        drop = block(EFFECTS, "te_pa_pq_drop_seek")
        for n in (1, 2):
            self.assertIn(f"te_pa_drop = {{ VAR = te_pa_c{n}_seek }}", drop)
        teardown = block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown")
        self.assertLess(teardown.index("te_pa_pq_drop_seek = yes"), teardown.index("te_pa_pq_clear = yes"))
        decline = block(EFFECTS, "te_pa_pp_decline")
        self.assertLess(decline.index("te_pa_pq_drop_seek = yes"), decline.index("te_pa_pq_clear = yes"))

    # Ruling 9, as the 2026-12-13 pledges design has it: a pledge is one firm's over one concession, so a loss opens
    # only that firm's pledge in its treaty clock, and the lines count no other losses.
    def test_a_loss_opens_only_its_firms_pledge(self):
        lost = block(EFFECTS, "te_pa_pr_lost")
        self.assertRegex(lost, r"var:te_pa_gp_state \?= scope:te_pa_gp_lost_state\s+var:te_pa_gp_phase \?= 1")
        for code in (151, 152):
            line = re.search(r"^ te_pa_ledger_verb_%d:0 \"(.*)\"$" % code, self.misc, re.M).group(1)
            self.assertNotIn("te_pa_l_size", line)

    # Ruling 12: the AI's Compensate pays only what it holds; Reverse on the frontier names colonization rights.
    def test_the_ai_compensates_from_its_treasury(self):
        answer = block(EFFECTS, "te_pa_pp_ai_answer")
        self.assertRegex(answer, r"scaled_debt < te_pa_pp_ai_debt_line\s*gold_reserves >= "
                                 r"scope:te_pa_pp_ev_firm.var:te_pa_pp_ai_quote")
        self.assertIn("te_pa_pp_ai_quote value = te_pa_pp_comp_value", answer)
        reverse = block(EVENTS, "te_pa.142")
        self.assertIn("text = te_pa.142.a.tt_frontier", reverse)
        frontier = re.search(r'^ te_pa\.142\.a\.tt_frontier:0 "(.*)"$',
                             text("localization/english/te_events_l_english.yml"), re.M).group(1)
        self.assertNotIn("guarantee", frontier)
        self.assertIn("colonization rights", frontier)


if __name__ == "__main__":
    unittest.main()
