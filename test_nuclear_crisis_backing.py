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
        revalidate = tick.index("nd_crisis_backers_revalidate = yes")
        self.assertLess(branch, revalidate)
        self.assertLess(revalidate, tick.index("nd_crisis_refresh_figures = yes", branch))

    def test_close_settles_before_clearing(self):
        close = block(self.effects, "nd_crisis_close")
        settle = close.index("nd_crisis_backers_settle = yes")
        self.assertLess(close.index("name = nd_crisis_outcome_now"), settle)
        self.assertLess(settle, close.index("nd_crisis_clear_vars = yes"))
        # It runs for an invalid close (9) too, so no backer is left behind:
        # before the first branch that leaves 9 out.
        self.assertLess(settle, close.index("NOT = { var:nd_crisis_outcome_now = 9 }"))

    def test_settle_table(self):
        body = block(self.effects, "nd_crisis_backers_settle")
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
        revalidate = block(self.effects, "nd_crisis_backers_revalidate")
        self.assertIn("nd_backing_still_valid = { ISSUER = scope:nd_issuer TARGET = scope:nd_target }", revalidate)
        self.assertIn("nd_backing_lapsed", revalidate)

    def test_monthly_cleanup_drops_stale(self):
        body = block(strip_comments(read(DETERRENCE_EFFECTS)), "nd_country_monthly_cleanup")
        self.assertIn("nd_is_backing = yes", body)
        self.assertIn("nd_backing_clear = yes", body)


if __name__ == "__main__":
    unittest.main()
