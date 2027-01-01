# -*- coding: utf-8 -*-
"""Strategic Reserve: the journal entry outlives its hub (#753).

A journal entry that goes `invalid` is never activated again, even when its
`possible` holds once more. je_strategic_reserve used to end when its hub was
lost, so a country whose hub state fell to the rebels of a civil war kept a
dead entry, and the hub it got back ran with no weekly pulse (13 of 53 hub
holders in the 2026-10-05 observer run). The entry now waits without a hub.
Nothing in the engine checks any of this; these tests pin the pieces.
"""

import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))

HUB = r"any_scope_building\s*=\s*\{\s*is_building_type\s*=\s*building_strategic_reserve_hub\s*\}"


def _read(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as f:
        return re.sub(r"#[^\n]*", "", f.read())


def _close(text, open_brace):
    depth = 0
    for i in range(open_brace, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    raise AssertionError("unbalanced braces")


def _block(text, name, top_level=True):
    """The body of the first ``name = { ... }`` block (top-level by default)."""
    anchor = r"^" if top_level else r"(?<![\w.:])"
    m = re.search(anchor + re.escape(name) + r"\s*=\s*\{", text, re.M)
    if m is None:
        raise AssertionError(f"{name} not found")
    return text[m.end():_close(text, m.end() - 1)]


def _has_block(text, name):
    return re.search(r"(?<![\w.:])" + re.escape(name) + r"\s*=\s*\{", text) is not None


JE = _block(_read("common", "journal_entries", "je_strategic_reserve.txt"), "je_strategic_reserve")
EFFECTS = _read("common", "scripted_effects", "st_res_effects.txt")
ON_ACTIONS = _read("common", "on_actions", "st_res_on_actions.txt")
SGUIS = _read("common", "scripted_guis", "st_res_scripted_gui.txt")
HISTORY = _read("common", "scripted_effects", "te_history_strategic_reserve_effects.txt")


class EntryLifecycleTests(unittest.TestCase):
    def test_entry_has_no_invalid(self):
        self.assertFalse(_has_block(JE, "invalid"))
        self.assertFalse(_has_block(JE, "on_invalid"))
        # 1.15: an outcome is how an entry ends; this one never does
        self.assertFalse(_has_block(JE, "outcome"))

    def test_rebels_of_a_revolution_start_no_entry(self):
        self.assertRegex(_block(JE, "is_shown_when_inactive", top_level=False), r"is_revolutionary\s*=\s*no")

    def test_activation_still_needs_a_hub(self):
        self.assertRegex(_block(JE, "possible", top_level=False), HUB)


class StockKeptWithoutHubTests(unittest.TestCase):
    def test_clamp_runs_only_with_a_hub(self):
        clamp = _block(EFFECTS, "st_res_clamp_stockpiles_effect")
        self.assertNotIn("clamp_variable", clamp)
        guard = _block(clamp, "if", top_level=False)
        self.assertRegex(_block(guard, "limit", top_level=False), HUB)
        self.assertIn("st_res_clamp_stockpiles_with_hub_effect = yes", guard)

    def test_every_stock_clamp_sits_behind_the_guard(self):
        """A stored amount is clamped only in the guarded helper or the weekly tick's with-hub branch."""
        allowed = {"st_res_clamp_stockpiles_with_hub_effect", "st_res_apply_weekly_good_effect"}
        for m in re.finditer(r"^(\w+)\s*=\s*\{", EFFECTS, re.M):
            body = EFFECTS[m.end():_close(EFFECTS, m.end() - 1)]
            if re.search(r"clamp_variable\s*=\s*\{\s*name\s*=\s*st_res_\$?\w*stored", body):
                with self.subTest(effect=m.group(1)):
                    self.assertIn(m.group(1), allowed)

    def test_weekly_tick_applies_stock_only_with_a_hub(self):
        weekly = _block(EFFECTS, "st_res_weekly_update_effect")
        branch = _block(weekly[weekly.index("st_res_ai_review_policies_effect = yes"):], "if", top_level=False)
        self.assertRegex(_block(branch, "limit", top_level=False), HUB)
        self.assertIn("st_res_apply_weekly_good_effect", branch)
        self.assertNotIn("st_res_apply_weekly_good_effect", _block(weekly, "else", top_level=False))

    def test_invalid_effect_is_gone(self):
        self.assertNotIn("st_res_je_invalid_effect", EFFECTS)


class SalesFollowTheStockTests(unittest.TestCase):
    """The refresh books income and market orders from the rates, so the clamp to the stock comes first (R1, 2027-01-01:
    one stored unit and a 1,000 step was paid for 1,000)."""

    def test_every_refresh_follows_a_clamp(self):
        refreshed = 0
        for name, text in (("st_res_effects", EFFECTS), ("un_economy_events", _read("events", "un_economy_events.txt"))):
            lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
            for i, line in enumerate(lines):
                if line == "st_res_refresh_hub_flow_effect = yes":
                    refreshed += 1
                    with self.subTest(file=name, after=lines[max(0, i - 3):i]):
                        self.assertEqual(lines[i - 1], "st_res_clamp_stockpiles_effect = yes")
        self.assertEqual(refreshed, 11)

    def test_the_clamp_reads_nothing_the_refresh_writes(self):
        values = _read("common", "script_values", "st_res_script_values.txt")
        bounds = set(re.findall(r"(?:min|max) = (st_res_\w+)", _block(EFFECTS, "st_res_clamp_stockpiles_with_hub_effect")))
        self.assertIn("st_res_artillery_max_withdrawable", bounds)
        for bound in bounds:
            with self.subTest(bound=bound):
                self.assertNotIn("_cached", _block(values, bound))

    def test_a_stockpile_that_ran_dry_still_says_so(self):
        # The clamp has zeroed its release by the time the status is read.
        status = _block(EFFECTS, "st_res_set_good_status_effect")
        self.assertRegex(status, r"rate <= 0\s*OR = \{\s*var:st_res_\$GOOD\$_rate < 0\s*var:st_res_\$GOOD\$_last_delta < 0\s*\}")


class NothingTradesWithoutHubTests(unittest.TestCase):
    """Every flow gate tests the staffing cache, so with no hub it must read 0."""

    def test_cache_reads_no_staff_without_a_hub(self):
        cache = _block(EFFECTS, "st_res_refresh_hub_cache_effect")
        head = cache[:cache.index("if = {")]
        self.assertRegex(head, r"name\s*=\s*st_res_hub_workforce_cached\s+value\s*=\s*0\b")
        for name in ("st_res_init_effect", "st_res_reset_vars_effect"):
            with self.subTest(effect=name):
                self.assertNotRegex(_block(EFFECTS, name),
                                    r"name\s*=\s*st_res_hub_workforce_cached\s+value\s*=\s*1\b")

    def test_no_hub_week_clears_the_sales_income(self):
        weekly = _block(EFFECTS, "st_res_weekly_update_effect")
        self.assertIn("st_res_apply_sell_profit_effect = yes", _block(weekly, "else", top_level=False))

    def test_sales_income_is_declared_on_the_entry(self):
        """1.15's scaling modifier (#1404): the entry declares the income from the booked week, guarded, and
        nothing adds or removes it by hand (the week's sum still writes the variable)."""
        entry = _block(_read("common", "journal_entries", "je_strategic_reserve.txt"), "je_strategic_reserve")
        scaling = _block(entry, "scaling_modifiers_while_active", top_level=False)
        self.assertRegex(scaling, r"modifier\s*=\s*st_res_sell_profit_modifier\b")
        self.assertRegex(_block(scaling, "if", top_level=False),
                         r"limit\s*=\s*\{\s*has_variable\s*=\s*st_res_sell_profit\s*\}\s*add\s*=\s*var:st_res_sell_profit")
        apply = _block(EFFECTS, "st_res_apply_sell_profit_effect")
        self.assertNotIn("st_res_sell_profit_modifier", apply)
        self.assertIn("set_variable = { name = st_res_sell_profit value = 0 }", apply)

    def test_every_control_greys_without_a_hub(self):
        names = re.findall(r"(?m)^(st_res_\w+_sgui)\s*=\s*\{", SGUIS)
        # Read-only tooltip builders act on nothing (SR-9's Blocked list).
        read_only = [n for n in names if re.search(r"is_valid = \{ always = no \}", _block(SGUIS, n))]
        self.assertEqual(read_only, ["st_res_ov_held_sgui"])
        names = [n for n in names if n not in read_only]
        self.assertEqual(len(names), 25)
        for name in names:
            with self.subTest(sgui=name):
                valid = _block(_block(SGUIS, name), "is_valid", top_level=False)
                self.assertRegex(valid, r"text\s*=\s*\"st_res_hub_built_possible\"\s*" + HUB)

    def test_history_records_only_with_a_hub(self):
        body = _block(HISTORY, "te_history_record_strategic_reserve_samples")
        self.assertRegex(_block(body, "limit", top_level=False), HUB)


class CaptureTests(unittest.TestCase):
    def test_capture_resets_the_holder_without_another_hub(self):
        effect = _block(_block(ON_ACTIONS, "st_res_on_state_owner_change"), "effect", top_level=False)
        capture = _block(effect, "if", top_level=False)
        self.assertIn("remove_building = building_strategic_reserve_hub", capture)
        m = re.search(r"scope:st_res_capture_holder\s*\?=\s*\{", capture)
        self.assertIsNotNone(m, "the capture branch must reach the hub's holder")
        holder = capture[m.end():_close(capture, m.end() - 1)]
        self.assertRegex(holder, r"NOT\s*=\s*\{\s*" + HUB)
        self.assertRegex(holder, r"has_journal_entry\s*=\s*je_strategic_reserve")
        self.assertIn("st_res_reset_vars_effect = yes", holder)

    def test_hand_over_within_the_nation_keeps_the_stock(self):
        effect = _block(_block(ON_ACTIONS, "st_res_on_state_owner_change"), "effect", top_level=False)
        self.assertNotIn("st_res_reset_vars_effect", _block(effect, "else", top_level=False))

    def test_a_kept_hub_with_no_running_entry_stops_trading(self):
        effect = _block(_block(ON_ACTIONS, "st_res_on_state_owner_change"), "effect", top_level=False)
        kept = _block(effect, "else", top_level=False)
        self.assertRegex(kept, r"NOT\s*=\s*\{\s*has_journal_entry\s*=\s*je_strategic_reserve\s*\}")
        self.assertIn("st_res_idle_hub_flow_modifiers_effect = yes", kept)
        idle = _block(EFFECTS, "st_res_idle_good_flow_modifiers_effect")
        self.assertEqual(len(re.findall(r"multiplier\s*=\s*-1\b", idle)), 2)


class NewHubStartsIdleTests(unittest.TestCase):
    """A hub with no flow modifiers makes 1 of every reserve good: an AI Greece led the world in antimatter in 1845."""

    def test_idling_a_hub_covers_every_good_its_method_makes(self):
        method = _block(_read("common", "production_methods", "strategic_reserve_pms.txt"), "pm_st_res_hub_reserve")
        made = set(re.findall(r"goods_output_(\w+)_add", method))
        self.assertIn("antimatter", made)
        idle = _block(EFFECTS, "st_res_idle_hub_flow_modifiers_effect")
        self.assertEqual(set(re.findall(r"GOOD\s*=\s*(\w+)", idle)), made)

    def test_a_new_hub_is_idled_unless_the_pulse_sets_its_flow(self):
        self.assertIn("st_res_on_building_built", _block(ON_ACTIONS, "on_building_built"))
        effect = _block(_block(ON_ACTIONS, "st_res_on_building_built"), "effect", top_level=False)
        self.assertIn("st_res_idle_hub_flow_modifiers_effect = yes", effect)
        self.assertRegex(effect, r"NOT\s*=\s*\{\s*owner\s*\?=\s*\{\s*has_variable\s*=\s*st_res_hub_flow_by_pulse")

    def test_the_relocating_pulse_marks_only_its_own_build(self):
        weekly = _block(EFFECTS, "st_res_weekly_update_effect")
        raised = weekly.index("name = st_res_hub_flow_by_pulse")
        built = weekly.index("create_building")
        lowered = weekly.index("remove_variable = st_res_hub_flow_by_pulse")
        self.assertTrue(raised < built < lowered)


if __name__ == "__main__":
    unittest.main()
