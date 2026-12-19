# -*- coding: utf-8 -*-
"""Negotiated aid amounts, first batch (#544, Treaties item 3).

Modernization Aid, Extensive Modernization Aid, Development Assistance and the
Swap Line take a quantity in the treaty draft. An article's modifier blocks
are fixed, so the part of each aid that scales with the amount leaves the
article and comes from a unit modifier that te_treaty_amounts.1 re-applies,
the one refresh site, with a multiplier summed over the country's articles.
These tests hold that shape: the amount is an input with a range, the scaled
modifier lives in one place only (never both in the article and the pulse),
the refresh removes before it adds, and the swap line's limit and cost read
the size it stores. docs/systems/mod_systems/treaties.md § "Negotiated Amounts".
"""

import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))


def read(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8-sig") as f:
        return f.read()


def block(text, opener):
    """The brace block that starts at `opener` (which ends with `{`)."""
    start = text.index(opener) + len(opener)
    depth = 1
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start:i]
    raise ValueError(f"unbalanced block after {opener!r}")


def strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


ARTICLES = read("common/treaty_articles/extra_treaty_articles.txt")
SWAP = read("common/treaty_articles/111_swap_line.txt")
EVENT = strip_comments(read("events/te_treaty_amounts_events.txt"))
MODIFIERS = strip_comments(read("common/static_modifiers/te_treaty_amount_modifiers.txt"))
VALUES = strip_comments(read("common/script_values/te_treaty_amount_values.txt"))
MON_VALUES = strip_comments(read("common/script_values/te_monetary_arrangement_script_values.txt"))
MON_EFFECTS = strip_comments(read("common/scripted_effects/te_monetary_arrangement_effects.txt"))

AID = {
    # article: (min, max) script values
    "science_aid": ("te_ta_science_aid_min", "te_ta_science_aid_max"),
    "science_aid_2": ("te_ta_science_aid_2_min", "te_ta_science_aid_2_max"),
    "development_assistance": ("1", "te_ta_dev_aid_level_max"),
}

# The modifier lines that moved from the articles to the pulse.
MOVED = ("country_weekly_innovation_add", "country_tech_spread_add",
         "state_lower_strata_standard_of_living_add")

REFRESHED = ("te_ta_innovation_given", "te_ta_tech_spread_received",
             "te_ta_dev_aid_received", "te_ta_dev_aid_influence")


def article(name, text=ARTICLES):
    return strip_comments(block(text, f"\n{name} = {{"))


def value_of(name, text):
    m = re.search(rf"^{name}\s*=\s*(\S+)", text, re.M)
    return m.group(1) if m else None


class AidArticleTests(unittest.TestCase):
    def test_each_takes_a_quantity_with_its_range(self):
        for name, (lo, hi) in AID.items():
            body = article(name)
            with self.subTest(article=name):
                self.assertRegex(body, r"required_inputs\s*=\s*\{\s*quantity\s*\}")
                self.assertIn(lo, block(body, "quantity_min_value = {"))
                self.assertIn(hi, block(body, "quantity_max_value = {"))

    def test_scaled_modifiers_left_the_articles(self):
        # Kept in the article as well, the pulse would double them.
        for name in AID:
            body = article(name)
            blocks = "".join(block(body, f"{kind} = {{") for kind in ("source_modifier", "target_modifier")
                             if f"{kind} = {{" in body)
            for line in MOVED:
                with self.subTest(article=name, modifier=line):
                    self.assertNotRegex(blocks, rf"\b{line}\s*=")

    def test_leverage_stays_in_the_article(self):
        for name in AID:
            with self.subTest(article=name):
                self.assertIn("country_treaty_leverage_generation_add", block(article(name), "target_modifier = {"))

    def test_entry_queues_the_refresh_for_both_parties(self):
        for name in AID:
            entry = block(article(name), "on_entry_into_force = {")
            with self.subTest(article=name):
                self.assertEqual(entry.count("trigger_event = { id = te_treaty_amounts.1 days = 1 }"), 2)

    def test_ai_sets_an_amount(self):
        for name in AID:
            with self.subTest(article=name):
                self.assertIn("quantity_input_value = {", block(article(name), "ai = {"))

    def test_ranges_hold_the_old_fixed_amounts(self):
        # A save's article with no input counts as the old amount; that amount
        # must still be one a new draft can choose.
        self.assertEqual(value_of("te_ta_science_aid_max", VALUES), "100")
        self.assertEqual(value_of("te_ta_science_aid_2_max", VALUES), "400")
        self.assertLessEqual(int(value_of("te_ta_science_aid_min", VALUES)), 100)
        self.assertLessEqual(int(value_of("te_ta_science_aid_2_min", VALUES)), 400)


class RefreshTests(unittest.TestCase):
    def test_every_modifier_exists_with_a_unit_value(self):
        for name in REFRESHED:
            with self.subTest(modifier=name):
                body = block(MODIFIERS, f"{name} = {{")
                self.assertRegex(body, r"=\s*-?1\s*$|=\s*-?1\s*\n")

    def test_removes_each_before_any_add(self):
        immediate = block(EVENT, "immediate = {")
        first_add = immediate.index("add_modifier")
        for name in REFRESHED:
            with self.subTest(modifier=name):
                self.assertLess(immediate.index(f"remove_modifier = {name}"), first_add)
                self.assertEqual(immediate.count(f"name = {name} "), 1)

    def test_monthly_pulse_runs_it(self):
        on_actions = read("common/on_actions/te_treaty_amounts_on_actions.txt")
        self.assertIn("on_monthly_pulse_country", on_actions)
        self.assertIn("te_treaty_amounts.1", block(on_actions, "te_treaty_amounts_monthly = {"))

    def test_trigger_lets_a_leftover_modifier_be_cleared(self):
        trigger = block(EVENT, "trigger = {")
        for name in REFRESHED:
            with self.subTest(modifier=name):
                self.assertIn(f"has_modifier = {name}", trigger)


class SwapLineTests(unittest.TestCase):
    def test_takes_a_size(self):
        body = article("swap_line", SWAP)
        self.assertRegex(body, r"required_inputs\s*=\s*\{\s*quantity\s*\}")
        self.assertIn("te_mon_swap_size_bp_min", block(body, "quantity_min_value = {"))
        self.assertIn("te_mon_swap_size_bp_max", block(body, "quantity_max_value = {"))

    def test_default_is_the_old_two_percent(self):
        self.assertEqual(value_of("te_mon_swap_size_bp_default", MON_VALUES), "200")
        limit = block(MON_VALUES, "te_mon_swap_line_limit = {")
        self.assertIn("te_mon_swap_size_bp_or_default", limit)
        self.assertIn("10000", limit)

    def test_discovery_stores_the_size(self):
        self.assertIn("name = te_mon_swap_size_bp value = prev.input_quantity", MON_EFFECTS)

    def test_provider_cost_scales_with_size(self):
        self.assertIn("te_mon_swap_size_factor", block(MON_VALUES, "te_mon_arr_swap_cost_to_root = {"))


if __name__ == "__main__":
    unittest.main()
