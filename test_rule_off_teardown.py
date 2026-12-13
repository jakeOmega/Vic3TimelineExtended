"""What the systems leave behind when their game rule is switched off mid-game (2026-11-08).

A rule can be changed from the screen that changes country, and `disable_evaluation` touches only inactive records, so
every rule-pruned journal entry ends on its rule (test_journal_entry_shape.py, RuleEndTreeTest). Ending the entry takes
the modifiers on it; these tests pin the teardowns of what the systems put elsewhere, where a later edit could quietly
undo them:

- the Tax Code's way out restates, without the rule, the tests that map an enacted code to its vanilla law;
- the UN's rule-off end is a dissolution's quiet half, with no record, cooldown, event or vacuum;
- the Space Race's rule-off stop clears a milestone's running variables without marking a programme lost;
- World War's rule-off helper clears every variable the completion outcome clears, and the latches;
- Grand Monuments' rule-off pass keeps the upkeep exemption on the building;
- the monetary layer, when the banking rule goes from Full to Simplified (the entry stays), strips its managed modifiers,
  forgets the skipped steps' state so step 0 seeds it neutral again, and switches off the full-system tools (#1507);
  its treaty articles end on the rule (owner, 2026-11-12), and the teardown clears the backstop roles they leave;
- Private Actors' rule-off pass runs its teardown once (the quarter counter is its latch), which takes the rows and the
  notices' flags and leaves the firms' records, so the rule switched back on resumes from them (the modifiers it will
  apply are held to the teardown in test_private_actors.py).
"""
from __future__ import annotations

import unittest
from pathlib import Path

from je_multiplier_scope_audit import Node, parse_text

ROOT = Path(__file__).resolve().parent


def top(rel: str) -> dict[str, Node]:
    path = ROOT / rel
    return {n.key: n for n in parse_text(path.read_text(encoding="utf-8-sig"), rel)[0] if n.children}


def walk(nodes: list[Node]):
    for node in nodes:
        yield node
        yield from walk(node.children)


def keys(node: Node) -> set[str]:
    return {n.key for n in walk(node.children)}


def pairs(nodes: list[Node]) -> list[tuple[str, str | None]]:
    return [(n.key, n.value) for n in nodes]


class TaxCodeWayOutTest(unittest.TestCase):
    """te_tax_leave_code_for_rule picks the vanilla law te_tax_code_equivalent_* name, in the same order."""

    @classmethod
    def setUpClass(cls):
        cls.triggers = top("common/scripted_triggers/te_tax_triggers.txt")
        effect = top("common/scripted_effects/te_tax_migration_effects.txt")["te_tax_leave_code_for_rule"]
        carrier = next(c for c in effect.children if c.key == "if")
        cls.branches = [c for c in carrier.children if c.key in ("if", "else_if", "else")]

    def restated(self, trigger: str) -> list[tuple[str, str | None]]:
        """The trigger's tests without the rule and the carrier, which the way out has already established."""
        dropped = {("te_tax_code_full", "yes"), ("has_law", "law_type:law_te_tax_code")}
        return [t for t in pairs(self.triggers[trigger].children) if t not in dropped]

    def branch(self, index: int) -> tuple[list[tuple[str, str | None]], str]:
        node = self.branches[index]
        limit = next((c for c in node.children if c.key == "limit"), None)
        law = next(c.value for c in node.children if c.key == "activate_law")
        return (pairs(limit.children) if limit else []), law

    def test_the_branches_follow_the_equivalence(self):
        expected = [
            ("te_tax_code_counts_as_graduated", "law_type:law_graduated_taxation"),
            ("te_tax_code_counts_as_proportional", "law_type:law_proportional_taxation"),
            ("te_tax_code_counts_as_per_capita", "law_type:law_per_capita_based_taxation"),
        ]
        self.assertEqual([b.key for b in self.branches], ["if", "else_if", "else_if", "else_if", "else"])
        for index, (trigger, law) in enumerate(expected):
            with self.subTest(trigger=trigger):
                self.assertEqual(self.branch(index), (self.restated(trigger), law))
        land = [t for t in self.restated("te_tax_code_equivalent_land_based") if not t[0].startswith("NOT")]
        self.assertEqual(self.branch(3), (land, "law_type:law_land_based_taxation"))
        self.assertEqual(self.branch(4), ([], "law_type:law_consumption_based_taxation"))

    def test_the_net_runs_only_where_a_code_was(self):
        net = top("common/on_actions/te_tax_on_actions.txt")["te_tax_rule_off_net"]
        limit = next(n for n in walk(net.children) if n.key == "limit")
        self.assertIn(("NOT", None), pairs(limit.children))
        marker = next(c for c in limit.children if c.key == "OR")
        self.assertIn("has_law", keys(marker))
        # An on_actions list is bare names, which the parser skips: read the hook's text.
        text = (ROOT / "common/on_actions/te_tax_on_actions.txt").read_text(encoding="utf-8-sig")
        hook = text[text.index("on_monthly_pulse_country = {"):]
        self.assertIn("te_tax_rule_off_net", hook[:hook.index("}")])


class UnitedNationsQuietEndTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = top("common/scripted_effects/un_ladder_effects.txt")

    def test_a_dissolution_runs_the_quiet_half(self):
        dissolve = self.effects["un_dissolve"]
        self.assertEqual(dissolve.children[-1].key, "un_dissolve_quiet")
        quiet = keys(self.effects["un_dissolve_quiet"])
        self.assertIn("un_dissolve_strip_country", quiet)
        self.assertIn("un_hq_enforce_single_building", quiet)

    def test_the_rule_off_end_records_no_dissolution(self):
        """No record, cooldown, world-moment event or vacuum: the UN ends as if it had never been founded."""
        for name in ("un_dissolve_quiet", "un_stop_for_rule"):
            body = self.effects[name]
            with self.subTest(effect=name):
                self.assertNotIn("trigger_event", keys(body))
                self.assertNotIn("add_modifier", keys(body))
                written = {n.value for n in walk(body.children) if n.key == "name"}
                self.assertFalse(written & {"un_dissolution_count", "un_refounding_cooldown",
                                            "un_dissolved_year", "un_refounding_open_year"})

    def test_the_global_pulse_stops_with_the_rule(self):
        pulse = top("common/on_actions/un_on_actions.txt")["un_global_authority_on_action"]
        effect = next(c for c in pulse.children if c.key == "effect")
        first = effect.children[0]
        self.assertEqual(first.key, "if")
        self.assertIn("un_stop_for_rule", keys(first))
        for block in effect.children[1:]:
            limit = next(c for c in block.children if c.key == "limit")
            with self.subTest(line=block.line):
                if "un_igo_age" in {c.value for c in block.children if c.key == "set_global_variable"}:
                    # The age of Intergovernmental Organizations is marked whatever the rule, so a later switch to
                    # the early unlock finds it. All it does besides is the League's notice, which un_league_stage
                    # (the early flag) gates (test_rule_unlock_settings.py, UnitedNationsLeagueNameTest).
                    self.assertEqual([c.key for c in block.children], ["limit", "if", "set_global_variable"])
                    notice = next(c for c in block.children if c.key == "if")
                    notice_limit = next(c for c in notice.children if c.key == "limit")
                    self.assertIn(("un_league_stage", "yes"), pairs(notice_limit.children))
                    continue
                self.assertIn(("te_united_nations_on", "yes"), pairs(limit.children))


class SpaceRaceStopTest(unittest.TestCase):
    def test_a_rule_off_stop_is_not_a_programme_loss(self):
        effects = top("common/scripted_effects/space_race_effects.txt")
        stop = effects["sr_stop_for_rule_base"]
        written = {n.value for n in walk(stop.children) if n.key in ("set_variable", "remove_variable")}
        self.assertFalse(any(v and v.startswith("sr_closed_by_loss") for v in written))
        self.assertNotIn("sr_report_program_loss", keys(stop))
        self.assertNotIn("set_variable", keys(stop))
        removed = {n.value for n in walk(stop.children) if n.key == "remove_variable"}
        cleanup = {n.value for n in walk(effects["sr_cleanup_milestone_variables_effect"].children)
                   if n.key == "remove_variable"}
        self.assertLessEqual(cleanup, removed, "the stop clears what a loss's cleanup clears")


class WorldWarStopTest(unittest.TestCase):
    def test_the_stop_clears_what_completion_clears(self):
        effects = top("common/scripted_effects/te_event_agency_ww_effects.txt")
        stop = {n.value for n in walk(effects["ww_stop_for_rule"].children) if n.key == "remove_variable"}
        self.assertIn("ww_clear_outcome_latches", keys(effects["ww_stop_for_rule"]))
        entry = top("common/journal_entries/world_war_je.txt")["je_world_war"]
        completion = next(o for o in entry.children if o.key == "outcome")
        effect = next(c for c in completion.children if c.key == "effect")
        cleared = {c.value for c in effect.children if c.key == "remove_variable"}
        self.assertEqual(cleared - stop, set())


class GrandMonumentsRuleOffTest(unittest.TestCase):
    def test_the_rule_off_pass_keeps_the_upkeep_exemption(self):
        effects = top("common/scripted_effects/gm_effects.txt")
        local = {n.value for n in effects["gm_remove_local_effect_modifiers"].children if n.key == "remove_modifier"}
        self.assertIn("gm_local_tourism", local)
        self.assertNotIn("gm_upkeep", local)
        self.assertNotIn("gm_upkeep", {n.value for n in walk(effects["gm_remove_local_effect_modifiers"].children)})
        full = effects["gm_remove_local_modifiers"]
        self.assertIn(("gm_remove_local_effect_modifiers", "yes"), pairs(full.children))
        self.assertIn("gm_upkeep", {n.value for n in walk(full.children)})
        pass_ = top("common/on_actions/monument_events_on_actions.txt")["gm_state_rule_off_on_action"]
        self.assertIn(("gm_system_enabled", "no"), pairs(next(c for c in pass_.children if c.key == "trigger").children))


class MonetaryRuleSwitchTest(unittest.TestCase):
    """te_monetary_settle_rule_switch: Full to Simplified mid-game (te_monetary_rule_switch_effects.txt)."""

    @classmethod
    def setUpClass(cls):
        cls.effects = top("common/scripted_effects/te_monetary_effects.txt")
        cls.effects.update(top("common/scripted_effects/te_monetary_fx_effects.txt"))
        cls.effects.update(top("common/scripted_effects/te_monetary_arrangement_effects.txt"))
        cls.effects.update(top("common/scripted_effects/te_monetary_union_effects.txt"))
        cls.switch = top("common/scripted_effects/te_monetary_rule_switch_effects.txt")
        cls.leave = cls.switch["te_monetary_leave_full_system"]

    def test_the_switch_runs_before_step_0_and_0b(self):
        order = [n.key for n in self.effects["te_monetary_monthly_update"].children]
        self.assertEqual(order[0], "te_monetary_settle_rule_switch")
        self.assertLess(order.index("te_monetary_settle_rule_switch"), order.index("te_monetary_init_variables"))
        self.assertLess(order.index("te_monetary_settle_rule_switch"), order.index("te_monetary_settle_modifier_home"))

    def test_only_a_country_that_ran_full_leaves_it(self):
        settle = self.switch["te_monetary_settle_rule_switch"]
        full = next(c for c in settle.children if c.key == "if")
        self.assertIn(("te_mon_full_system", "yes"), pairs(next(c for c in full.children if c.key == "limit").children))
        self.assertIn(("set_variable", "te_mon_ran_full"), [(n.key, n.value) for n in walk(full.children)])
        left = next(c for c in settle.children if c.key == "else_if")
        self.assertIn(("has_variable", "te_mon_ran_full"),
                      pairs(next(c for c in left.children if c.key == "limit").children))
        self.assertIn(("remove_variable", "te_mon_ran_full"), pairs(left.children))
        self.assertIn(("te_monetary_leave_full_system", "yes"), pairs(left.children))

    def seeded(self) -> set[str]:
        """Every variable step 0 sets only when it is missing, through the init effects it calls."""
        found: set[str] = set()
        seen: set[str] = set()

        def visit(name: str) -> None:
            if name in seen or name not in self.effects:
                return
            seen.add(name)
            for node in walk(self.effects[name].children):
                if node.key == "if":
                    limit = next((c for c in node.children if c.key == "limit"), None)
                    if limit is None:
                        continue
                    for nott in (c for c in limit.children if c.key == "NOT"):
                        found.update(c.value for c in nott.children if c.key == "has_variable")
                if node.value == "yes":
                    visit(node.key)

        visit("te_monetary_init_variables")
        return found

    def test_step_0_seeds_every_variable_the_switch_forgets(self):
        forgotten = [next(c.value for c in n.children if c.key == "VAR")
                     for n in walk(self.leave.children) if n.key == "te_mon_forget_variable"]
        self.assertGreaterEqual(len(forgotten), 20)
        for name in ("te_inflation", "te_inflation_expected", "te_fx_index", "te_monetisation_level",
                     "te_mon_stance_band", "te_mon_anchor_kind", "te_peg_suspended_months"):
            self.assertIn(name, forgotten)
        missing = set(forgotten) - self.seeded()
        self.assertEqual(missing, set(), "step 0 would not seed these again, so they would stay unset")

    def test_the_managed_modifiers_go_through_a_change_of_home(self):
        home = next(n for n in self.leave.children if n.key == "if")
        self.assertIn("te_mon_mod_home", {c.value for c in walk(home.children) if c.key == "name"})
        self.assertIn("-1", {c.value for c in walk(home.children) if c.key == "value"})
        # Step 9 re-adds the rate paid on the same pulse, because it is missing.
        step9 = self.effects["te_monetary_apply_interest_modifiers"]
        self.assertIn("te_mon_mod_has", keys(step9))

    def test_every_full_system_tool_is_switched_off(self):
        buttons = top("common/scripted_buttons/timeline_extended_scripted_buttons.txt")
        tools = set()
        for name, node in buttons.items():
            visible = next((c for c in node.children if c.key == "visible"), None)
            if visible is not None and ("banking_external_available", "yes") in pairs(visible.children):
                tools.add(name.removeprefix("cb_"))
        self.assertEqual(len(tools), 5)
        called = {n.key for n in walk(self.leave.children)}
        # or the shared switch-off, for a tool whose switching off is the modifier alone (2026-11-30)
        shared = {c.value for n in walk(self.leave.children) if n.key == "banking_effect_tool_off"
                  for c in n.children if c.key == "TOOL"}
        for tool in sorted(tools):
            with self.subTest(tool=tool):
                self.assertTrue(f"banking_effect_cb_disable_{tool}" in called or f"cb_{tool}" in shared, tool)

    def requirement_triggers(self, rel: str, article: str) -> list[Node]:
        node = top(rel)[article]
        return [t for r in node.children if r.key == "requirement_to_maintain"
                for t in r.children if t.key == "trigger"]

    def test_the_backstop_articles_end_on_the_rule(self):
        # Owner, 2026-11-12: a signed swap line, guarantee or receivership ends when the rule leaves Full,
        # through a failed requirement (no breaker), not by a withdrawal the teardown would charge to a party.
        for rel, article in (("common/treaty_articles/111_swap_line.txt", "swap_line"),
                             ("common/treaty_articles/112_lender_of_last_resort.txt", "lender_of_last_resort"),
                             ("common/treaty_articles/114_debt_receivership.txt", "debt_receivership")):
            with self.subTest(article=article):
                found = [t for t in self.requirement_triggers(rel, article)
                         if ("te_mon_full_system", "yes") in pairs(walk(t.children))]
                self.assertEqual(len(found), 1, "one requirement on te_mon_full_system")

    def test_the_pegs_end_on_the_rule_through_the_anchors_dial(self):
        triggers = top("common/scripted_triggers/te_monetary_triggers.txt")
        triggers.update(top("common/scripted_triggers/te_monetary_arrangement_triggers.txt"))
        self.assertIn(("te_mon_has_dial", "yes"), pairs(triggers["te_mon_can_be_anchor"].children))
        self.assertIn(("te_mon_full_system", "yes"), pairs(triggers["te_mon_has_dial"].children))
        for rel, article in (("common/treaty_articles/110_currency_peg.txt", "currency_peg"),
                             ("common/treaty_articles/113_imposed_currency_peg.txt", "imposed_currency_peg")):
            with self.subTest(article=article):
                reads = [n for t in self.requirement_triggers(rel, article) for n in walk(t.children)]
                self.assertIn(("te_mon_can_be_anchor", "yes"), pairs(reads))

    def test_the_teardown_settles_the_line_then_clears_the_roles(self):
        self.assertIn(("te_mon_leave_backstop_treaties", "yes"), pairs(self.leave.children))
        step4 = self.switch["te_mon_leave_backstop_treaties"]
        order = [n for n in step4.children if n.key == "if"]
        settle = next(i for i, n in enumerate(order) if "te_mon_effect_swap_settle" in keys(n))
        cleared = {}
        for i, n in enumerate(order):
            for sv in (c for c in walk(n.children) if c.key == "set_variable" and c.children):
                fields = dict(pairs(sv.children))
                if fields.get("value") == "0":
                    cleared[fields["name"]] = i
        for role in ("te_mon_swap_recipient", "te_mon_lolr_ward", "te_mon_receivership",
                     "te_mon_receivership_clear_months"):
            with self.subTest(role=role):
                self.assertIn(role, cleared)
                self.assertGreater(cleared[role], settle, "settle while the role still names the lender")
        self.assertIn(("te_mon_clear_backstop_rows", "yes"), pairs(step4.children))

    def test_a_save_switched_before_step_4_still_runs_it(self):
        # No te_mon_ran_full mark (switched between #1667 and the requirement), but a role still held off Full.
        settle = self.switch["te_monetary_settle_rule_switch"]
        last = [c for c in settle.children if c.key == "else_if"][-1]
        limit = next(c for c in last.children if c.key == "limit")
        roles = {n.key for n in walk(limit.children)}
        for role in ("te_mon_is_swap_recipient", "te_mon_is_lolr_ward", "te_mon_is_under_receivership"):
            with self.subTest(role=role):
                self.assertIn(role, roles)
        self.assertEqual(pairs(c for c in last.children if c.key != "limit"),
                         [("te_mon_leave_backstop_treaties", "yes")])
        # Idempotent: step 4 clears every role that opens the branch.
        step4 = self.switch["te_mon_leave_backstop_treaties"]
        cleared = {dict(pairs(sv.children)).get("name") for sv in walk(step4.children)
                   if sv.key == "set_variable" and sv.children}
        self.assertLessEqual({"te_mon_swap_recipient", "te_mon_lolr_ward", "te_mon_receivership"}, cleared)

    def test_the_self_check_reads_a_month_later_once_a_game(self):
        settle = self.switch["te_monetary_settle_rule_switch"]
        branches = [c for c in settle.children if c.key == "else_if"]
        self.assertEqual(len(branches), 3)
        later = branches[1]
        self.assertIn(("has_variable", "te_mon_switch_treaty_check"),
                      pairs(next(c for c in later.children if c.key == "limit").children))
        self.assertIn(("te_mon_selfcheck_switch_treaties", "yes"), pairs(later.children))
        self.assertIn("te_mon_switch_treaty_check",
                      {n.value for n in walk(self.switch["te_mon_leave_backstop_treaties"].children)})
        check = self.switch["te_mon_selfcheck_switch_treaties"]
        self.assertEqual(sum(1 for n in walk(check.children) if n.key == "debug_log"), 2)
        self.assertIn("te_mon_switch_treaties_selfcheck_logged", {n.value for n in walk(check.children)})
        # This parser keeps no quoted string whole, so the two lines are read from the text.
        text = (ROOT / "common/scripted_effects/te_monetary_rule_switch_effects.txt").read_text(encoding="utf-8-sig")
        for verdict in ("OK", "BROKEN"):
            self.assertIn(f'debug_log = "TE_SELF_CHECK {verdict} mon_rule_switch_treaties', text)


# Private Actors' pledges to firms and the firms' backing at the next election, kept across a rule-off on purpose (the
# owner, 2026-11-29); te_pa_resume gives their month stamps back the months the rule was off. The pledges of
# investment rights too, with the ask they rest on (the owner, 2026-11-29: "let's keep for now").
KEPT_ACROSS_RULE_OFF = {"te_pa_pl_kind", "te_pa_pl_law", "te_pa_pl_good", "te_pa_pl_level", "te_pa_pl_dir",
                        "te_pa_pl_until", "te_pa_pl_begun", "te_pa_pl_speed_month", "te_pa_pl_reminded",
                        "te_pa_pl_set_month", "te_pa_pl_back", "te_pa_pl_back_until",
                        "te_pa_rp_state", "te_pa_rp_host", "te_pa_rp_until", "te_pa_rp_reminded",
                        "te_pa_cn_ask", "te_pa_cn_ask_host",
                        # Issue #2168: every section's waits, which the rule back on resumes (te_pa_resume and
                        # te_pa_resume_world; test_private_actors_resume.py's SECTIONS): a firm's and a country's,
                        "te_pa_stall_month", "te_pa_stall_law_month", "te_pa_arb_until", "te_pa_sb_barred_until",
                        "te_pa_sb_secret_until", "te_pa_lab_again", "te_pa_bold_swing_until", "te_pa_rl_until",
                        "te_pa_rl_pay_from", "te_pa_rl_paid_month", "te_pa_relief_again", "te_pa_ex_again",
                        "te_pa_cn_again", "te_pa_pr_pb_until", "te_pa_pr_rv_until", "te_pa_pr_play_until",
                        "te_pa_pr_again", "te_pa_speed_law_month", "te_pa_speed_month", "te_pa_press_again",
                        "te_pa_rights_again",
                        # issue #2202: a grandfathered charter's ten years, grandfathering's legitimacy cost, and the
                        # month grandfathering last earned a firm's Favor (te_pa_actions_resume)
                        "te_pa_ch_until", "te_pa_ch_legit_until", "te_pa_ch_fv_month",
                        # the privileges spec (§ 16): a firm's grants, each its month, and the AI's wait before it
                        # names a firm again (te_pa_pv_resume)
                        "te_pa_charter", "te_pa_levy", "te_pa_pv_champ", "te_pa_pv_ai_again",
                        # (not te_pa_bet_until: a patronage wager's is kept and moved, an election wager's goes with
                        # its campaign, te_pa_politics_teardown's te_pa_bet_form 1 walk)
                        # a state's,
                        "te_pa_st_found_q", "te_pa_st_sb_until", "te_pa_st_town_q", "te_pa_st_lift_q",
                        "te_pa_st_post_q", "te_pa_st_post_back",
                        # and a concession slot's (te_pa_c<N>_<field>, dropped as te_pa_c$N$_<field>)
                        *{f"te_pa_c{n}_{field}" for n in ("1", "2", "$N$")
                          for field in ("q", "bribe", "force", "nat", "back", "pledge", "cm", "cm_x", "inq")}}


def pa_effects() -> dict[str, Node]:
    out: dict[str, Node] = {}
    for path in sorted((ROOT / "common/scripted_effects").glob("te_pa_*.txt")):
        out.update(top(str(path.relative_to(ROOT))))
    return out


def reached(effects: dict[str, Node], start: str) -> set[str]:
    """The scripted effects start calls, itself included, through every te_pa_ effect it names."""
    seen, todo = set(), [start]
    while todo:
        name = todo.pop()
        if name in seen or name not in effects:
            continue
        seen.add(name)
        todo += [n.key for n in walk(effects[name].children) if n.key in effects]
    return seen


class PrivateActorsTeardownTest(unittest.TestCase):
    """te_pa_monthly with the rule off: te_pa_teardown once, nothing else (te_pa_core_effects.txt)."""

    @classmethod
    def setUpClass(cls):
        cls.effects = top("common/scripted_effects/te_pa_core_effects.txt")

    def test_the_rule_off_branch_runs_the_teardown_once(self):
        monthly = self.effects["te_pa_monthly"]
        first = monthly.children[0]
        self.assertEqual(first.key, "if")
        self.assertEqual(pairs(next(c for c in first.children if c.key == "limit").children), [("te_pa_on", "no")])
        latch = next(c for c in first.children if c.key == "if")
        self.assertEqual(pairs(next(c for c in latch.children if c.key == "limit").children),
                         [("has_variable", "te_pa_q_in")])
        self.assertEqual(pairs(c for c in latch.children if c.key != "limit"), [("te_pa_teardown", "yes")])
        self.assertEqual([c.key for c in first.children], ["limit", "if"])
        text = (ROOT / "common/on_actions/te_pa_on_actions.txt").read_text(encoding="utf-8-sig")
        hook = text[text.index("on_monthly_pulse_country = {"):]
        self.assertIn("te_pa_monthly_on_action", hook[:hook.index("}")])

    def test_the_teardown_takes_the_rows_and_flags_and_leaves_the_records(self):
        teardown = self.effects["te_pa_teardown"]
        removed = {n.value for n in walk(teardown.children) if n.key == "remove_variable"}
        self.assertIn("te_pa_q_in", removed)  # the latch
        self.assertLessEqual({"te_pa_row", "te_pa_n_failing", "te_pa_n_big"}, removed)
        self.assertFalse(removed & {"te_pa_init", "te_pa_goal", "te_pa_funds", "te_pa_conn", "te_pa_stand",
                                    "te_pa_posture", "te_pa_turn_in", "te_pa_seat"})
        self.assertIn(("clear_variable_list", "te_pa_rows"), pairs(walk(teardown.children)))
        self.assertIn("destroy_container", keys(teardown))
        # the rows come back when the list is missing
        check = self.effects["te_pa_rows_check"]
        self.assertIn(("has_variable_list", "te_pa_rows"), pairs(walk(check.children)))

    def test_the_teardown_takes_patronage_and_the_politics_rows(self):
        # Task 5a: every interest group's patronage modifier (generated, one a group), the Politics section's rows and
        # the presses' list; the totals, the sides and the firms' records stay
        self.assertIn("te_pa_politics_teardown", keys(self.effects["te_pa_teardown"]))
        politics = top("common/scripted_effects/te_pa_politics_effects.txt")
        teardown = politics["te_pa_politics_teardown"]
        self.assertLessEqual({"te_pa_gen_patronage_remove_all", "te_pa_pol_view_clear"}, keys(teardown))
        self.assertIn(("clear_variable_list", "te_pa_presses"), pairs(walk(teardown.children)))
        self.assertNotIn("te_pa_sides_clear", keys(teardown))
        generated = top("common/scripted_effects/te_pa_gen_effects.txt")["te_pa_gen_patronage_remove_all"]
        removed = {n.value for n in walk(generated.children) if n.key == "remove_modifier"}
        self.assertEqual(len(removed), 8)
        self.assertTrue(all(name.startswith("te_pa_patronage_ig_") for name in removed))
        view = politics["te_pa_pol_view_clear"]
        self.assertIn("destroy_container", keys(view))

    def test_the_teardown_takes_the_petition_and_keeps_the_pledges(self):
        # Task 5b: the petition's record and every firm's ask go (the move itself is the actions' teardown's). The
        # government's pledges and the firms' backing at the next election are deliberately kept (the owner,
        # 2026-11-29: off pauses, on resumes), and te_pa_resume gives back the months the rule was off.
        politics = top("common/scripted_effects/te_pa_politics_effects.txt")
        teardown = politics["te_pa_politics_teardown"]
        self.assertLessEqual({"te_pa_pt_close", "te_pa_move_ask_clear", "te_pa_tf_clear"}, keys(teardown))
        self.assertNotIn("te_pa_pledge_drop", keys(teardown))
        removed = {n.value for n in walk(teardown.children) if n.key in ("VAR", "remove_variable")}
        self.assertFalse(removed & KEPT_ACROSS_RULE_OFF, "a pledge is kept while the rule is off")
        # A firm disbanded still drops its pledge, and the drop names the kind.
        dropped = {n.value for n in walk(politics["te_pa_pledge_drop"].children) if n.key == "VAR"}
        self.assertLessEqual({"te_pa_pl_kind", "te_pa_pl_until"}, dropped)
        self.assertIn("te_pa_pledge_drop", keys(politics["te_pa_politics_clear"]))
        closed = {n.value for n in walk(politics["te_pa_pt_close"].children) if n.key == "VAR"}
        self.assertLessEqual({"te_pa_pt_firm", "te_pa_pt_for", "te_pa_pt_against"}, closed)
        # The month the rule went off is recorded once, and the resume walks the politics section's kept state.
        core = top("common/scripted_effects/te_pa_core_effects.txt")
        self.assertIn(("name", "te_pa_off_month"), pairs(walk(core["te_pa_teardown"].children)))
        self.assertIn("te_pa_politics_resume", keys(core["te_pa_resume"]))
        shifted = {n.value for n in walk(politics["te_pa_politics_resume"].children) if n.key == "VAR"}
        self.assertEqual(shifted, {"te_pa_pl_until", "te_pa_pl_set_month", "te_pa_pl_speed_month",
                                   "te_pa_pl_back_until"})

    def test_the_teardown_keeps_the_rights_pledges(self):
        # The Concessions track's C5: a pledge of investment rights and the ask it rests on are kept as a law pledge
        # is (the owner, 2026-11-29); the petition's mark goes with the declared move, and te_pa_resume shifts the
        # pledge's deadline (te_pa_rights_resume).
        self.assertIn("te_pa_rights_teardown", keys(self.effects["te_pa_teardown"]))
        rights = top("common/scripted_effects/te_pa_rights_effects.txt")
        teardown = rights["te_pa_rights_teardown"]
        removed = {n.value for n in walk(teardown.children) if n.key in ("VAR", "remove_variable")}
        self.assertEqual(removed, {"te_pa_rights_marked"})
        self.assertFalse(removed & KEPT_ACROSS_RULE_OFF, "a rights pledge is kept while the rule is off")
        self.assertNotIn("te_pa_rp_drop", keys(teardown))
        core = top("common/scripted_effects/te_pa_core_effects.txt")
        self.assertIn("te_pa_rights_resume", keys(core["te_pa_resume"]))
        shifted = {n.value for n in walk(rights["te_pa_rights_resume"].children) if n.key == "VAR"}
        # and, issue #2168, the wait before its next ask
        self.assertEqual(shifted, {"te_pa_rp_until", "te_pa_rights_again"})

    def test_no_teardown_drops_a_kept_wait(self):
        # Issue #2168: nothing the teardown reaches drops what the rule back on resumes, so off pauses and on resumes
        effects = pa_effects()
        teardown = reached(effects, "te_pa_teardown")
        self.assertIn("te_pa_politics_teardown", teardown)
        for name in sorted(teardown):
            with self.subTest(effect=name):
                dropped = {n.value for n in walk(effects[name].children) if n.key in ("VAR", "remove_variable")}
                self.assertFalse(dropped & KEPT_ACROSS_RULE_OFF)

    def test_the_teardown_takes_the_suits_pressure(self):
        # A cartel suit's pressure on the court (the owner, 2026-11-29): its authority cost comes off the country,
        # and the Grant hover's pointer at a suit petition's target; each case's level and tally stay with its
        # record (off pauses, on resumes), and the month's refresh puts the cost back once the rule is on again.
        self.assertIn("te_pa_actions_teardown", keys(self.effects["te_pa_teardown"]))
        actions = top("common/scripted_effects/te_pa_actions_effects.txt")
        teardown = actions["te_pa_actions_teardown"]
        # removed only where held, since a removal of a modifier the country lacks logs a line a call
        self.assertIn(("MODIFIER", "te_pa_suit_pressure"), pairs(walk(teardown.children)))
        self.assertNotIn(("remove_modifier", "te_pa_suit_pressure"), pairs(walk(teardown.children)))
        self.assertIn(("VAR", "te_pa_suit_view"), pairs(walk(teardown.children)))
        dropped = {n.value for n in walk(teardown.children) if n.key in ("VAR", "remove_variable")}
        self.assertFalse(dropped & {"te_pa_case_press", "te_pa_case_press_sum", "te_pa_case_press_n",
                                    "te_pa_case_press_floor", "te_pa_case_end"})
        # and the rule back on gives a running case its months back (te_pa_actions_resume)
        self.assertIn("te_pa_actions_resume", keys(self.effects["te_pa_resume"]))
        refresh = actions["te_pa_press_refresh"]
        self.assertIn(("te_pa_on", "yes"), pairs(walk(refresh.children)))
        self.assertIn("te_pa_press_refresh", keys(actions["te_pa_press_month"]))
        monthly = self.effects["te_pa_monthly"]
        self.assertIn("te_pa_press_month", {n.key for n in walk(monthly.children)})

    def test_the_teardown_takes_the_laboratories(self):
        # Task 7: every firm type's laboratory modifier (generated, one a type) comes off the country; the strengths
        # stay on the records (te_pa_lab), so the quarter re-applies them when the rule is back
        self.assertIn("te_pa_tech_teardown", keys(self.effects["te_pa_teardown"]))
        tech = top("common/scripted_effects/te_pa_tech_effects.txt")
        self.assertEqual(keys(tech["te_pa_tech_teardown"]), {"te_pa_gen_lab_remove_all"})
        generated = top("common/scripted_effects/te_pa_gen_effects.txt")["te_pa_gen_lab_remove_all"]
        removed = {n.value for n in walk(generated.children) if n.key == "remove_modifier"}
        modifiers = top("common/static_modifiers/te_pa_gen_modifiers.txt")
        labs = {name for name in modifiers if name.startswith("te_pa_lab_")}
        self.assertTrue(labs)
        self.assertEqual(removed, labs)
        removed_vars = {n.value for n in walk(self.effects["te_pa_teardown"].children) if n.key == "remove_variable"}
        self.assertNotIn("te_pa_lab", removed_vars)

    def test_the_teardown_takes_the_relief_lines_and_their_lifts(self):
        # Task 8: every firm type's relief line cost off the country (generated, one a type), every lift off its
        # state once for the world (over the index te_pa_lift_states), each line settled and its weekly cost zeroed
        # so the months off credit nothing, and the retrenchment flags; the lines' records stay
        self.assertIn("te_pa_relief_teardown", keys(self.effects["te_pa_teardown"]))
        relief = top("common/scripted_effects/te_pa_relief_effects.txt")
        teardown = relief["te_pa_relief_teardown"]
        self.assertLessEqual({"te_pa_gen_relief_remove_all", "te_pa_relief_settle"}, keys(teardown))
        self.assertIn(("variable", "te_pa_lift_states"), pairs(walk(teardown.children)))
        self.assertIn("te_pa_gen_lift_remove_all", keys(teardown))
        self.assertIn(("remove_variable", "te_pa_retrench"), pairs(walk(teardown.children)))
        removed_vars = {n.value for n in walk(teardown.children) if n.key == "remove_variable"}
        self.assertFalse(removed_vars & {"te_pa_rl_until", "te_pa_rl_paid", "te_pa_rescues"})
        generated = top("common/scripted_effects/te_pa_gen_effects.txt")
        modifiers = top("common/static_modifiers/te_pa_gen_modifiers.txt")
        removed = {n.value for name in ("te_pa_gen_relief_remove_all", "te_pa_gen_lift_remove_all")
                   for n in walk(generated[name].children) if n.key == "remove_modifier"}
        family = {name for name in modifiers if name.startswith("te_pa_relief_")}
        self.assertTrue(family)
        self.assertEqual(removed, family)

    def test_the_teardown_takes_the_concessions(self):
        # Task 9: every concession and trading post modifier off its state, once for the world (te_pa_cn_torn) over the
        # two indexes, which are then cleared (te_pa_cn_index_check rebuilds the concessions' when a firm next counts
        # one); this country's expulsion and its Abroad rows go; the slots' records stay on the states
        self.assertIn("te_pa_abroad_teardown", keys(self.effects["te_pa_teardown"]))
        abroad = top("common/scripted_effects/te_pa_abroad_effects.txt")
        teardown = abroad["te_pa_abroad_teardown"]
        found = pairs(walk(teardown.children))
        for name in ("te_pa_concession_states", "te_pa_post_states"):
            self.assertIn(("variable", name), found)
            self.assertIn(("clear_global_variable_list", name), found)
        self.assertLessEqual({"te_pa_gen_cn_remove_all", "te_pa_gen_post_remove_all", "te_pa_ex_clear",
                              "te_pa_ab_clear"}, keys(teardown))
        # the concession's pull on the investment AI (te_pa_pull_<group>, gen_pa_concession_pull.py) goes with the
        # modifiers, in the same walk of the states; the rule back on, the state pulse writes it again
        walked = next(n for n in walk(teardown.children)
                      if n.key == "every_in_global_list" and ("variable", "te_pa_concession_states") in pairs(n.children))
        self.assertLessEqual({"te_pa_gen_cn_remove_all", "te_pa_gen_cn_pull_clear"}, keys(walked))
        pull = top("common/scripted_effects/te_pa_gen_pull_effects.txt")["te_pa_gen_cn_pull_clear"]
        dropped = {n.value for n in walk(pull.children) if n.key == "VAR"}
        self.assertTrue(dropped)
        self.assertTrue(all(name.startswith("te_pa_pull_bg_") for name in dropped))
        written = {f"te_pa_pull_{n.value}" for n in walk(top("common/scripted_effects/te_pa_gen_pull_effects.txt")
                                                         ["te_pa_gen_cn_pull_add"].children) if n.key == "G"}
        self.assertLessEqual(written, dropped)
        self.assertIn(("set_global_variable", None), found)
        removed_vars = {n.value for n in walk(teardown.children) if n.key == "VAR"}
        self.assertFalse({v for v in removed_vars if v.startswith("te_pa_c1_") or v.startswith("te_pa_c2_")})
        # the latch goes when the rule is on again
        monthly = top("common/scripted_effects/te_pa_core_effects.txt")["te_pa_monthly"]
        self.assertIn(("remove_global_variable", "te_pa_cn_torn"), pairs(walk(monthly.children)))
        generated = top("common/scripted_effects/te_pa_gen_effects.txt")
        modifiers = top("common/static_modifiers/te_pa_gen_modifiers.txt")
        removed = {n.value for name in ("te_pa_gen_cn_remove_all", "te_pa_gen_post_remove_all")
                   for n in walk(generated[name].children) if n.key == "remove_modifier"}
        family = {name for name in modifiers if name.startswith(("te_pa_concession_", "te_pa_post_"))}
        self.assertTrue(family)
        self.assertEqual(removed, family)

    def test_teardown_destroys_the_cards(self):
        # The second pass's W3: the state view's Private Actors card. Every state's lines (script containers on its
        # list te_pa_st_cards) are destroyed and the index te_pa_card_states cleared, once for the world: the first
        # country's teardown takes them all, and the next finds the index gone. Nothing rebuilds them with the rule off
        # (te_pa_quarter, the clicks); the rule back on, each country's next quarter makes them again.
        self.assertIn("te_pa_cards_teardown", keys(self.effects["te_pa_teardown"]))
        cards = top("common/scripted_effects/te_pa_card_effects.txt")
        teardown = cards["te_pa_cards_teardown"]
        found = pairs(walk(teardown.children))
        self.assertIn(("has_global_variable_list", "te_pa_card_states"), found)
        self.assertIn(("variable", "te_pa_card_states"), found)
        self.assertIn(("clear_global_variable_list", "te_pa_card_states"), found)
        self.assertIn(("te_pa_k_state_clear", "yes"), found)
        self.assertIn(("destroy_container", "yes"), found)
        state = pairs(walk(cards["te_pa_k_state_clear"].children))
        self.assertIn(("clear_variable_list", "te_pa_st_cards"), state)
        self.assertIn(("variable", "te_pa_st_cards"), state)
        # the holdings themselves stay: no state's foundation, town or slot record is touched
        touched = {n.value for n in walk(teardown.children) if n.key in ("VAR", "remove_variable")}
        touched |= {n.value for n in walk(cards["te_pa_k_state_clear"].children) if n.key in ("VAR", "remove_variable")}
        self.assertFalse({v for v in touched if v.startswith(("te_pa_st_found", "te_pa_st_town", "te_pa_c1_",
                                                              "te_pa_c2_", "te_pa_st_post"))})
        self.assertNotIn("te_pa_cards_refresh", keys(teardown))

    def test_the_teardown_takes_the_locals_modifiers_and_keeps_the_locals(self):
        # Holding requests step 4 (the review's L10): each local's state modifier comes off the states of the country's
        # index, the organization page's rows go with the cards, and the mark for the next monthly refresh goes; the
        # locals themselves (each state's te_pa_st_lc_ record and the index) stay, so the rule back on gives each state
        # its modifier at its next pulse
        self.assertIn("te_pa_osa_teardown", keys(self.effects["te_pa_teardown"]))
        osa = top("common/scripted_effects/te_pa_osa_effects.txt")
        self.assertIn("te_pa_lc_teardown", keys(osa["te_pa_osa_teardown"]))
        lc = top("common/scripted_effects/te_pa_lc_effects.txt")
        teardown = lc["te_pa_lc_teardown"]
        found = pairs(walk(teardown.children))
        self.assertIn(("variable", "te_pa_lc_states"), found)
        self.assertIn(("te_pa_gen_lc_remove_all", "yes"), found)
        self.assertIn(("clear_variable_list", "te_pa_lc_rows"), found)
        self.assertIn(("VAR", "te_pa_lc_cards_due"), found)
        touched = {n.value for n in walk(teardown.children) if n.key in ("VAR", "remove_variable")}
        self.assertFalse({v for v in touched if v.startswith("te_pa_st_lc_")})
        self.assertNotIn(("clear_variable_list", "te_pa_lc_states"), found)

    def test_the_teardown_takes_pulled_abroad(self):
        # Task 10: the four country costs off the country (defiance, a broken pledge, a reversal, a play's reduced
        # infamy), the redress, the protector countdown, a candidate's request and the marks of moves abroad (the
        # third alert's condition); the slots' marks stay on the states, so the quarter's refresh puts a standing
        # defiance's cost back when the rule is on again
        self.assertIn("te_pa_protect_teardown", keys(self.effects["te_pa_teardown"]))
        protect = top("common/scripted_effects/te_pa_protect_effects.txt")
        teardown = protect["te_pa_protect_teardown"]
        removed = {n.value for n in walk(teardown.children) if n.key == "remove_modifier"}
        self.assertEqual(removed, {"te_pa_pr_defiance", "te_pa_pr_broken_word", "te_pa_pr_reversal",
                                   "te_pa_pr_redress_infamy"})
        self.assertLessEqual({"te_pa_pp_clear", "te_pa_pq_clear", "te_pa_fm_clear"}, keys(teardown))
        # the protection pledges stay on their firms, to resume with the rule (te_pa_protect_resume)
        self.assertNotIn("te_pa_gp_drop", keys(teardown))
        dropped = {n.value for n in walk(protect["te_pa_fm_clear"].children) if n.key == "VAR"}
        self.assertIn("te_pa_fm_months", dropped)
        vars_ = {n.value for n in walk(teardown.children) if n.key == "VAR"}
        self.assertFalse({v for v in vars_ if v.startswith(("te_pa_c1_", "te_pa_c2_"))})
        refresh = protect["te_pa_pr_country_refresh"]
        self.assertIn("te_pa_pr_country_refresh", keys(protect["te_pa_pr_quarter"]))
        self.assertEqual({n.value for n in walk(refresh.children) if n.key == "remove_modifier"}, removed)


if __name__ == "__main__":
    unittest.main()
