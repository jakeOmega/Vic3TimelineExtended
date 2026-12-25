"""A third power can back the issuer's side of a running nuclear crisis.

A country can be in only one nuclear crisis at a time, which locked a third
power out of a demand already made: the owner, facing Egypt's bomb with
Britain already in a crisis with it, could only denounce. The defending side
already had a way in (an armed guarantor lowers the target's pressure to
yield). Backing is the mirror (design: docs/superpowers/specs/
2026-12-01-nuclear-crisis-backers-design.md):

- the record lives on the backer only (nd_backing, nd_backing_id);
- the target's yield pressure gains a part for its backers (nd_yp_backers);
- the World Crises row, the AI's journal buttons and the proliferation alert
  all call the same two effects, nd_crisis_back and nd_crisis_unback;
- the issuer's weekly tick lapses a backer that no longer qualifies, and the
  close settles each backer's credibility.

Run: python3 -m unittest test_nuclear_crisis_backing -v
"""

import re
import unittest
from pathlib import Path

from test_nuclear_deterrence import block, read, strip_comments

ROOT = Path(__file__).resolve().parent
CRISIS_EFFECTS = ROOT / "common/scripted_effects/nuclear_crisis_effects.txt"
DETERRENCE_EFFECTS = ROOT / "common/scripted_effects/nuclear_deterrence_effects.txt"
TRIGGERS = ROOT / "common/scripted_triggers/nuclear_deterrence_triggers.txt"
VALUES = ROOT / "common/script_values/nuclear_deterrence_values.txt"
MESSAGES = ROOT / "common/messages/extra_messages.txt"
LOC_NOTIFICATIONS = ROOT / "localization/english/te_notifications_l_english.yml"


def loc_has(path, key):
    return re.search(r"(?m)^\s+" + re.escape(key) + r":\d*\s", read(path)) is not None


def loc_value_of(path, key):
    m = re.search(r'(?m)^\s+' + re.escape(key) + r':\d*\s+"(.*)"', read(path))
    return m.group(1) if m else ""


class TestPressurePart(unittest.TestCase):
    def setUp(self):
        self.values = strip_comments(read(VALUES))
        self.effects = strip_comments(read(CRISIS_EFFECTS))

    def test_both_totals_add_the_part(self):
        for name in ("nd_yield_pressure_value", "nd_yield_pressure_unstaked_value"):
            self.assertIn("add = nd_yp_backers_value", block(self.values, name), name)

    def test_part_is_stored_and_cleared(self):
        self.assertIn("nd_crisis_store_yp = { C = nd_yp_backers V = nd_yp_backers_value }",
                      block(self.effects, "nd_crisis_refresh_figures"))
        self.assertIn("remove_variable = nd_yp_backers", block(self.effects, "nd_crisis_clear_figures"))

    def test_constants(self):
        for pattern in (r"^nd_yp_backer_first = 15\b", r"^nd_yp_backer_more = 5\b", r"^nd_yp_backers_cap = 25\b"):
            self.assertRegex(self.values, re.compile(pattern, re.M))

    def test_formula_reads_backers_and_halves(self):
        weights = block(self.values, "nd_yp_backers_weight_total")
        self.assertIn("nd_backs_crisis_of = { ISSUER = scope:nd_issuer }", weights)
        self.assertIn("add = nd_yp_backer_weight_value", weights)
        # 15 for the first whole backer, 5 for each after, capped: 5 x W + 10 x min(W, 1).
        total = block(self.values, "nd_yp_backers_value")
        self.assertEqual(total.count("nd_yp_backers_weight_total"), 2)
        self.assertIn("max = nd_yp_backers_cap", total)
        weight = block(self.values, "nd_yp_backer_weight_value")
        self.assertIn("nd_readiness_recessed = yes", weight)
        self.assertIn("nd_backer_threat_credible", weight)


class TestEligibility(unittest.TestCase):
    def setUp(self):
        self.triggers = strip_comments(read(TRIGGERS))

    def test_eligibility_clauses(self):
        body = block(self.triggers, "nd_can_back_crisis")
        for needle in ("nd_is_armed = yes", "nd_has_crisis_dispute_with", "is_diplomatic_play_enemy_of = $TARGET$",
                       "nd_has_nonuse_pledge_with", "nd_is_guaranteed_by", "nd_backing_withdrawn_id"):
            self.assertIn(needle, body)
        self.assertRegex(body, r"NOT = \{\s*nd_is_backing = yes\s*\}")

    def test_backs_crisis_of_matches_the_id(self):
        body = block(self.triggers, "nd_backs_crisis_of")
        self.assertIn("var:nd_backing ?= $ISSUER$", body)
        self.assertIn("nd_backing_id", body)
        self.assertIn("nd_crisis_id", body)


class TestBackAndUnback(unittest.TestCase):
    def setUp(self):
        self.effects = strip_comments(read(CRISIS_EFFECTS))

    def test_back_and_unback_fenced(self):
        back = block(self.effects, "nd_crisis_back")
        self.assertLess(back.index("set_variable = nd_backing_click"), back.index("set_variable = { name = nd_backing "))
        hidden = back.index("hidden_effect")
        self.assertEqual(back[:hidden].count("change_relations"), 2)
        self.assertIn("nd_taboo_ledger_add_weighted = { POINTS = nd_taboo_ledger_warning }", back[hidden:])
        unback = block(self.effects, "nd_crisis_unback")
        self.assertLess(unback.index("set_variable = nd_unback_click"), unback.index("nd_backing_clear = yes"))

    def test_both_refresh_the_issuers_figures(self):
        for name in ("nd_crisis_back", "nd_crisis_unback"):
            self.assertIn("nd_crisis_refresh_figures = yes", block(self.effects, name), name)

    def test_notices_defined(self):
        messages = read(MESSAGES)
        for key in ("nd_backing_joined_issuer", "nd_backing_joined_target", "nd_backing_withdrawn_issuer"):
            self.assertRegex(messages, re.compile(r"^" + key + r" = \{", re.M))
            self.assertTrue(loc_has(LOC_NOTIFICATIONS, f"notification_{key}_name"), key)
            self.assertTrue(loc_has(LOC_NOTIFICATIONS, f"notification_{key}_desc"), key)


class TestLifecycle(unittest.TestCase):
    """A backer lapses at the issuer's tick, is settled at the close, and a
    record whose crisis is gone is dropped by the monthly cleanup."""

    def setUp(self):
        self.effects = strip_comments(read(CRISIS_EFFECTS))
        self.triggers = strip_comments(read(TRIGGERS))

    def test_tick_revalidates_before_figures(self):
        tick = block(self.effects, "nd_crisis_weekly_tick")
        branch = tick.index("limit = { nd_is_crisis_owner = yes }")
        revalidate = tick.index("nd_backs_crisis_of = { ISSUER = scope:nd_issuer }")
        self.assertLess(revalidate, tick.index("nd_crisis_refresh_figures = yes", branch))

    def test_close_settles_before_clearing(self):
        close = block(self.effects, "nd_crisis_close")
        settle = close.index("save_scope_as = nd_backer")
        self.assertLess(close.index("name = nd_crisis_outcome_now"), settle)
        self.assertLess(settle, close.index("nd_crisis_clear_vars = yes"))
        # It runs for an invalid close (9) too, so no backer is left behind:
        # before the first branch that leaves 9 out.
        self.assertLess(settle, close.index("NOT = { var:nd_crisis_outcome_now = 9 }"))

    def test_settle_table(self):
        body = block(self.effects, "nd_crisis_close")
        for needle in ("nd_backing_cred_won", "nd_backing_cred_lost", "nd_backing_cred_expired",
                       "nd_backing_won", "nd_backing_lost", "nd_backing_expired", "nd_backing_ended",
                       "nd_backing_clear = yes", "nd_backs_crisis_of = { ISSUER = scope:nd_issuer }"):
            self.assertIn(needle, body)
        for key in ("nd_backing_won", "nd_backing_lost", "nd_backing_expired", "nd_backing_ended", "nd_backing_lapsed"):
            self.assertRegex(read(MESSAGES), re.compile(r"^" + key + r" = \{", re.M))
            self.assertTrue(loc_has(LOC_NOTIFICATIONS, f"notification_{key}_desc"), key)

    def test_lapse_clauses(self):
        body = block(self.triggers, "nd_backing_still_valid")
        for needle in ("nd_is_armed = yes", "has_war_with = $ISSUER$", "is_diplomatic_play_enemy_of = $ISSUER$",
                       "nd_is_guaranteed_by", "nd_has_nonuse_pledge_with"):
            self.assertIn(needle, body)
        revalidate = block(self.effects, "nd_crisis_weekly_tick")
        self.assertIn("nd_backing_still_valid = { ISSUER = scope:nd_issuer TARGET = scope:nd_target }", revalidate)
        self.assertIn("nd_backing_lapsed", revalidate)

    def test_monthly_cleanup_drops_stale(self):
        body = block(strip_comments(read(DETERRENCE_EFFECTS)), "nd_country_monthly_cleanup")
        self.assertIn("nd_is_backing = yes", body)
        self.assertIn("nd_backing_clear = yes", body)


GUI = ROOT / "gui/journal_entry_widgets/nuclear_deterrence_widget.gui"
SGUIS = ROOT / "common/scripted_guis/nuclear_deterrence_sguis.txt"
LOC_MISC = ROOT / "localization/english/te_miscellaneous_l_english.yml"


def gui_type(text, name):
    """The body of `type <name> = <kind> {`."""
    m = re.search(r"type " + re.escape(name) + r" = \w+ \{", text)
    if not m:
        raise AssertionError(f"type {name} not found")
    depth, i = 1, m.end()
    while depth:
        depth += text[i] == "{"
        depth -= text[i] == "}"
        i += 1
    return text[m.end():i - 1]


class TestPanel(unittest.TestCase):
    """Back and Withdraw on each World Crises row, for the local player only."""

    def setUp(self):
        self.gui = strip_comments(read(GUI))
        self.sguis = strip_comments(read(SGUIS))
        self.row = gui_type(self.gui, "nd_world_crisis_row")

    def test_row_button_private(self):
        slot = self.row.index("using = te_own_country_only")
        rest = self.row[slot:]
        # The template is the guard: the slot shows only on the local player's panel.
        templates = read(ROOT / "gui/te_system_tab_widgets.gui")
        self.assertRegex(templates, r"template te_own_country_only \{\s*visible = \"\[Country\.IsLocalPlayer\]\"\s*\}")
        self.assertNotIn("visible", rest[:rest.index("button = {")])
        self.assertIn("nd_world_crisis_back_sgui", rest)
        self.assertIn("AddScope( 'nd_wc_row_issuer', State.GetOwner.MakeScope )", rest)
        self.assertRegex(rest, r"Concatenate\( ScriptedGui\.IsValidTooltip\(.*\), Concatenate\( Localize\( 'te_tt_break' \), "
                               r"ScriptedGui\.ExecuteTooltip\(")

    def test_back_sgui_calls_shared_effects(self):
        body = block(self.sguis, "nd_world_crisis_back_sgui")
        self.assertIn("nd_crisis_back = {", body)
        self.assertIn("nd_crisis_unback = yes", body)
        self.assertIn("ai_is_valid = { always = no }", body)
        self.assertIn("nd_can_back_crisis = { TARGET = scope:nd_wc_row_issuer.var:nd_crisis_opponent BACKER = ROOT }", body)
        self.assertIn("nd_backs_crisis_of = { ISSUER = scope:nd_wc_row_issuer }", block(self.sguis, "nd_world_crisis_backing_sgui"))

    def test_breakdown_line(self):
        pressure = block(self.sguis, "nd_crisis_pressure_breakdown_sgui")
        self.assertIn("nd_crisis_breakdown_line = { C = nd_yp_protector KEY = nd_yp_protector_line }\n"
                      "\t\tnd_crisis_breakdown_line = { C = nd_yp_backers KEY = nd_yp_backers_line }", pressure)
        self.assertTrue(loc_has(LOC_MISC, "nd_yp_backers_line"))

    def test_hover_lists_backers(self):
        body = block(self.sguis, "nd_world_crisis_item_detail_sgui")
        self.assertIn("nd_backs_crisis_of = { ISSUER = ROOT }", body)
        self.assertIn("nd_wc_detail_backer", body)
        self.assertTrue(loc_has(LOC_MISC, "nd_wc_detail_backer"))

    def test_row_width(self):
        # Two lines (owner, 2026-12-15).
        # First: 6 + 40 + 4 + 20 + 4 + 40 + 4 + 122 + 4 + 230 + 6 = 480.
        # Second: 6 + 350 + 4 + 114 + 6 = 480.
        widths = [int(w) for w in re.findall(r"size = \{ (\d+) 28 \}", self.row)]
        self.assertEqual(widths, [40, 20, 40, 122, 230, 350, 114])
        self.assertIn("size = { 480 60 }", self.row)
        head = gui_type(self.gui, "nd_world_crisis_head")
        self.assertEqual([int(w) for w in re.findall(r"size = \{ (\d+) 24 \}", head)], [108, 122, 230])

    def test_row_says_what_it_is_over(self):
        # The second line names the dispute, and the protected country in a
        # guarantee crisis (owner, 2026-12-15).
        self.assertIn("GetScriptedGui('nd_world_crisis_over_sgui').ExecuteTooltip( GuiScope.SetRoot( State.GetOwner.MakeScope ).End )", self.row)
        over = block(self.sguis, "nd_world_crisis_over_sgui")
        self.assertIn("nd_wc_over_line = yes", over)
        self.assertIn("is_valid = { always = no }", over)
        self.assertIn("nd_wc_over_line = yes", block(self.sguis, "nd_world_crisis_item_detail_sgui"))
        effects = strip_comments(read(ROOT / "common/scripted_effects/nuclear_crisis_effects.txt"))
        line = block(effects, "nd_wc_over_line")
        for code in range(1, 11):
            key = f"nd_wc_over_{code}"
            self.assertIn(key, line)
            self.assertTrue(loc_has(LOC_MISC, key), key)
        for key in ("nd_wc_over_3_umbrella", "nd_wc_over_6_ben", "nd_wc_detail_guarantee"):
            self.assertTrue(loc_has(LOC_MISC, key), key)
        self.assertIn("nd_wc_over_ben", loc_value_of(LOC_MISC, "nd_wc_over_3"))

    def test_back_says_whose_demand(self):
        # "Back" alone read as backing down (owner, 2026-12-15).
        body = block(self.sguis, "nd_world_crisis_back_sgui")
        self.assertIn("custom_tooltip_no_bullet = nd_wc_back_intro", body)
        self.assertIn("custom_tooltip_no_bullet = nd_wc_withdraw_intro", body)
        self.assertIn("threat", loc_value_of(LOC_MISC, "nd_wc_btn_back"))

    def test_opening_notices_point_at_backing(self):
        for key in ("notification_nd_crisis_ultimatum_issued_desc", "notification_nd_crisis_warning_reported_desc"):
            line = next(l for l in read(LOC_NOTIFICATIONS).splitlines() if l.strip().startswith(key + ":"))
            self.assertIn("World Crises", line, key)


JE = ROOT / "common/journal_entries/je_nuclear_program.txt"
BUTTONS = ROOT / "common/scripted_buttons/nuclear_crisis_backing_buttons.txt"
WEAPON_EVENTS = ROOT / "events/nuclear_weapon_events.txt"


def event_option(text, event, name):
    """The `option = { … }` of `event` whose name is `name`."""
    body = block(text, event)
    for m in re.finditer(r"(?m)^\toption = \{", body):
        opt = block(body[m.start():], "option")
        if re.search(r"name = " + re.escape(name) + r"\s", opt):
            return opt
    raise AssertionError(f"{event}: no option {name}")


class TestAI(unittest.TestCase):
    """The AI backs and withdraws through hidden journal buttons, which call the
    panel's effects; the proliferation alert offers to back a crisis over the bomb."""

    def setUp(self):
        self.triggers = strip_comments(read(TRIGGERS))

    def test_je_lists_ai_buttons(self):
        je = strip_comments(read(JE))
        self.assertIn("scripted_button = nd_ai_back_crisis_button", je)
        self.assertIn("scripted_button = nd_ai_withdraw_backing_button", je)

    def test_ai_buttons_hidden_and_shared(self):
        buttons = strip_comments(read(BUTTONS))
        back = block(buttons, "nd_ai_back_crisis_button")
        withdraw = block(buttons, "nd_ai_withdraw_backing_button")
        for body in (back, withdraw):
            self.assertIn("is_ai = yes", block(body, "visible"))
        self.assertIn("nd_crisis_back = {", block(back, "effect"))
        self.assertIn("ordered_country", block(back, "effect"))
        self.assertIn("nd_ai_would_back", block(back, "possible"))
        self.assertIn("nd_crisis_unback = yes", block(withdraw, "effect"))
        self.assertIn("nd_ai_would_withdraw_backing = yes", block(withdraw, "possible"))
        self.assertIn("nd_taboo_ai_use_factor", block(back, "ai_chance"))

    def test_ai_gate(self):
        body = block(self.triggers, "nd_ai_would_back")
        self.assertIn("nd_can_back_crisis = { TARGET = $TARGET$ BACKER = scope:nd_ab_backer }", body)
        self.assertRegex(body, r"var:nd_ft_reason >= 5")
        # Alliances and defensive pacts are treaty articles since 1.15
        # (test_diplomatic_pact_types): has_diplomatic_pact never matches them.
        self.assertIn("NOT = { has_treaty_alliance_with = { TARGET = $TARGET$ } }", body)
        self.assertIn("has_treaty_alliance_with = { TARGET = scope:nd_ab_issuer }", body)
        self.assertIn("ruler_is_cautious", body)
        self.assertIn("ruler_is_cautious", block(self.triggers, "nd_ai_would_withdraw_backing"))

    def test_alert_option(self):
        opt = event_option(strip_comments(read(WEAPON_EVENTS)), "nuclear_weapon_events.18",
                           "nuclear_weapon_events.18.opt_a_back")
        trig = block(opt, "trigger")
        self.assertRegex(trig, r"var:nd_crisis_dispute \??= 4")
        self.assertIn("nd_can_back_crisis = { TARGET = scope:proliferating_country BACKER = ROOT }", trig)
        self.assertIn("nd_crisis_back = { TARGET = scope:proliferating_country }", opt)
        self.assertIn("nd_ai_would_back = { TARGET = scope:proliferating_country }", block(opt, "ai_chance"))


class TestReviewFixes(unittest.TestCase):
    """The final review's findings (2026-12-01), each pinned."""

    def setUp(self):
        self.triggers = strip_comments(read(TRIGGERS))
        self.effects = strip_comments(read(CRISIS_EFFECTS))
        self.values = strip_comments(read(VALUES))

    def test_back_gate_is_the_withdraw_tests_complement(self):
        # Withdraw fires at target relations >= Cordial or issuer <= Poor; backing
        # moves them -15 and +10. So backing needs the target below Cordial in
        # every branch and the issuer above Poor, or the AI backs and withdraws
        # at its next roll.
        body = block(self.triggers, "nd_ai_would_back")
        self.assertRegex(body, r"(?m)^\t\"relations\(\$TARGET\$\)\" < relations_threshold:cordial$")
        self.assertRegex(body, r"(?m)^\t\"relations\(scope:nd_ab_issuer\)\" > relations_threshold:poor$")
        # The cheap reasons come before the dispute classifier.
        self.assertLess(body.index("type = rivalry"), body.index("nd_can_back_crisis"))

    def test_a_dropped_record_clears_its_backers(self):
        tick = block(self.effects, "nd_crisis_weekly_tick")
        drop = tick.index("nd_crisis_clear_own_record = yes")
        clear = tick.rfind("nd_backing_clear = yes", 0, drop)
        self.assertGreater(clear, tick.index("nd_crisis_pair_intact = no"))

    def test_withdraw_only_from_a_live_backing(self):
        self.assertIn("nd_backs_crisis_of = { ISSUER = var:nd_backing }", block(self.triggers, "nd_ai_would_withdraw_backing"))
        unback = block(self.effects, "nd_crisis_unback")
        preview = unback[:unback.index("hidden_effect")]
        self.assertIn("nd_backs_crisis_of = { ISSUER = var:nd_backing }", preview)

    def test_lapse_covers_subject_and_overlord(self):
        body = block(self.triggers, "nd_backing_still_valid")
        self.assertIn("NOT = { is_direct_subject_of = $TARGET$ }", body)
        self.assertIn("NOT = { $TARGET$ = { is_direct_subject_of = scope:nd_bv_backer } }", body)

    def test_backers_part_skips_a_country_with_no_crisis(self):
        self.assertIn("scope:nd_issuer = { nd_is_crisis_owner = yes }", block(self.values, "nd_yp_backers_weight_total"))

    def test_taboo_cost_in_the_tooltip(self):
        back = block(self.effects, "nd_crisis_back")
        self.assertIn("custom_tooltip = nd_tt_back_taboo", back[:back.index("hidden_effect")])
        self.assertTrue(loc_has(LOC_MISC, "nd_tt_back_taboo"))

    def test_button_tooltip_roots_on_the_player(self):
        # A tooltip in a datamodel item has none of the context above it
        # (gui_modding_guide.md gotcha #24): no Country, so GetPlayer.
        row = gui_type(strip_comments(read(GUI)), "nd_world_crisis_row")
        tooltip = re.search(r'tooltip = "(\[Concatenate\( ScriptedGui\.IsValidTooltip.*)"', row).group(1)
        self.assertNotIn("Country.MakeScope", tooltip)
        self.assertIn("GuiScope.SetRoot( GetPlayer.MakeScope )", tooltip)

    def test_alert_option_text_reads_no_country_variable(self):
        # Var('…').GetCountry.GetName printed blank in this mod's testing
        # (scripting_best_practices.md, "Displaying a Country Name from a Variable").
        line = next(l for l in read(ROOT / "localization/english/te_events_l_english.yml").splitlines()
                    if l.strip().startswith("nuclear_weapon_events.18.opt_a_back:"))
        self.assertNotIn(".GetCountry", line)


if __name__ == "__main__":
    unittest.main()
