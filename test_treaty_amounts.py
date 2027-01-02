# -*- coding: utf-8 -*-
"""Negotiated treaty amounts (#544, Treaties item 3).

Modernization Aid, Extensive Modernization Aid, Development Assistance and the
Swap Line take a quantity in the treaty draft; since the second batch so do
Education, Healthcare, Security and Nuclear Program Aid (an aid level), Forced
Disarmament (a battalion limit), Debt Receivership (the payment) and the
Lender of Last Resort (the cover). An article's modifier blocks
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
ARMY = strip_comments(read("common/scripted_effects/te_treaty_amount_effects.txt"))
# The refresh, with the army limit's part of it written in where it is called.
EVENT = strip_comments(read("events/te_treaty_amounts_events.txt")).replace(
    "te_ta_army_limit_refresh = yes", block(ARMY, "te_ta_army_limit_refresh = {"))
MODIFIERS = strip_comments(read("common/static_modifiers/te_treaty_amount_modifiers.txt"))
VALUES = strip_comments(read("common/script_values/te_treaty_amount_values.txt"))
MON_VALUES = strip_comments(read("common/script_values/te_monetary_arrangement_script_values.txt"))
MON_EFFECTS = strip_comments(read("common/scripted_effects/te_monetary_arrangement_effects.txt"))

AID = {
    # article: (min, max) script values
    "science_aid": ("te_ta_science_aid_min", "te_ta_science_aid_max"),
    "science_aid_2": ("te_ta_science_aid_2_min", "te_ta_science_aid_2_max"),
    "development_assistance": ("1", "te_ta_aid_level_max"),
    "education_aid": ("1", "te_ta_aid_level_max"),
    "healthcare_aid": ("1", "te_ta_aid_level_max"),
    "security_aid": ("1", "te_ta_aid_level_max"),
    "nuclear_program_aid": ("1", "te_ta_aid_level_max"),
}

# The modifier lines that moved from the articles to the pulse.
MOVED = ("country_weekly_innovation_add", "country_tech_spread_add",
         "state_lower_strata_standard_of_living_add", "state_education_access_add",
         "country_institution_cost_institution_schools_mult",
         "country_institution_cost_institution_health_system_mult",
         "country_institution_cost_institution_police_mult",
         "state_health_care_access_add", "state_medical_diffusion_add", "state_infection_treatment_add",
         "state_demog_absorbed_mortality_mult", "state_standard_of_living_add",
         "state_turmoil_effects_mult", "country_nuclear_program_progress_mult")

REFRESHED = ("te_ta_innovation_given", "te_ta_tech_spread_received",
             "te_ta_dev_aid_received", "te_ta_dev_aid_influence",
             "te_ta_education_aid_given", "te_ta_education_aid_received",
             "te_ta_healthcare_aid_given", "te_ta_healthcare_aid_received",
             "te_ta_security_aid_given", "te_ta_security_aid_received",
             "te_ta_nuclear_aid_given", "te_ta_nuclear_aid_received", "te_ta_army_over_limit",
             "te_ta_cultural_exchange", "te_ta_intelligence_sharing", "te_ta_joint_exercises",
             "te_ta_reserve_currency", "te_ta_backstop", "te_ta_concessions")

# What an article gave as fixed modifiers before it took a level, and the steps
# level 1 counts for: unit x steps must still be that (the unit modifier's
# lines, times te_ta_article_aid_level + the offset).
OLD_BENEFIT = {
    "te_ta_education_aid_received": (2, {"state_education_access_add": 0.1}),
    "te_ta_healthcare_aid_received": (2, {
        "state_health_care_access_add": 0.1, "state_medical_diffusion_add": 0.1,
        "state_infection_treatment_add": 0.1, "state_demog_absorbed_mortality_mult": -0.05,
        "state_standard_of_living_add": 1.0}),
    "te_ta_security_aid_received": (2, {"state_turmoil_effects_mult": -0.2}),
    "te_ta_nuclear_aid_received": (4, {"country_nuclear_program_progress_mult": 1.0}),
    "te_ta_education_aid_given": (1, {"country_institution_cost_institution_schools_mult": 0.1}),
    "te_ta_healthcare_aid_given": (1, {"country_institution_cost_institution_health_system_mult": 0.1}),
    "te_ta_security_aid_given": (1, {"country_institution_cost_institution_police_mult": 0.1}),
}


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
        for name in set(AID) - {"nuclear_program_aid"}:  # it never gave leverage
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
    def test_every_modifier_exists(self):
        for name in REFRESHED:
            with self.subTest(modifier=name):
                self.assertRegex(block(MODIFIERS, f"{name} = {{"), r"_(add|mult)\s*=\s*-?[\d.]+")

    def test_level_one_is_the_old_fixed_benefit(self):
        for name, (steps, old) in OLD_BENEFIT.items():
            with self.subTest(modifier=name):
                lines = dict(re.findall(r"(\w+_(?:add|mult))\s*=\s*(-?[\d.]+)", block(MODIFIERS, f"{name} = {{")))
                self.assertEqual({k: round(float(v) * steps, 6) for k, v in lines.items()}, old)
                source = re.search(rf"name = {name} multiplier = (\w+)", EVENT).group(1)
                add = re.search(r"value = te_ta_article_aid_level\s*add = (\d+)", block(VALUES, f"{source} = {{"))
                self.assertEqual(1 + (int(add.group(1)) if add else 0), steps)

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


# modifier: (article, strength, what one fixed treaty used to give)
SCALED = {
    "te_ta_cultural_exchange": ("cultural_exchange_program", "exchange", {
        "state_yearly_cultural_acceptance_add": 1, "country_prestige_mult": 0.02,
        "country_cultural_pull_add": 1, "country_covert_defense_ideological_add": -5}),
    "te_ta_intelligence_sharing": ("intelligence_sharing_pact", "intelligence", {
        "country_intelligence_capacity_add": 3,
        "country_institution_impact_institution_ministry_of_intelligence_and_security_mult": 0.05,
        "country_institution_cost_institution_ministry_of_intelligence_and_security_mult": 0.1}),
    "te_ta_joint_exercises": ("joint_military_exercises", "exercises", {
        "unit_army_experience_gain_mult": 0.25, "country_admiral_rank_impact_mult": 0.25,
        "country_military_goods_cost_mult": 0.05}),
    "te_ta_reserve_currency": ("currency_peg", "anchor", {"country_prestige_mult": 0.02}),
    "te_ta_backstop": ("lender_of_last_resort", "backstop", {"country_prestige_mult": 0.02}),
}


class PartnerScaledTests(unittest.TestCase):
    """Cultural Exchange, Intelligence Sharing, Joint Military Exercises and the peg's anchor."""

    TEXT = (ARTICLES + "\n" + read("common/treaty_articles/108_cultural_exchange.txt")
            + "\n" + read("common/treaty_articles/110_currency_peg.txt")
            + "\n" + SWAP + "\n" + read("common/treaty_articles/112_lender_of_last_resort.txt"))

    def test_the_article_keeps_no_scaled_line(self):
        for name, (art, _, old) in SCALED.items():
            body = article(art, self.TEXT)
            blocks = "".join(block(body, f"{k} = {{") for k in ("mutual_modifier", "source_modifier", "target_modifier")
                             if f"{k} = {{" in body)
            unit = dict(re.findall(r"(\w+_(?:add|mult))\s*=\s*(-?[\d.]+)", block(MODIFIERS, f"{name} = {{")))
            with self.subTest(modifier=name):
                self.assertEqual(set(unit), set(old))
                for line, was in old.items():
                    self.assertNotRegex(blocks, rf"\b{line}\s*=")
                    self.assertGreater(float(unit[line]) / was, 1)

    def test_partners_are_summed_before_the_curve(self):
        for name, (art, key, _) in SCALED.items():
            with self.subTest(modifier=name):
                self.assertIn(f"name = {name} multiplier = te_ta_{key}_strength", EVENT)
                strength = block(VALUES, f"te_ta_{key}_strength = {{")
                self.assertNotIn("every_", strength)
                self.assertEqual(strength.count(f"te_ta_{key}_partner_share"), 2)
                self.assertIn(f"has_type = {art}", block(VALUES, f"te_ta_{key}_partner_share = {{"))
        # The texts: half at 10% of the world, three quarters at 30%.
        half = float(value_of("te_ta_partner_half", VALUES))
        self.assertAlmostEqual(0.1 / (0.1 + half), 0.5)
        self.assertAlmostEqual(0.3 / (0.3 + half), 0.75)

    def test_a_pact_never_feeds_itself(self):
        # Two partners would raise each other's capacity every month.
        self.assertIn("subtract = var:te_ta_intel_pact_ic", block(VALUES, "te_ta_intelligence_own = {"))
        self.assertIn("name = te_ta_intel_pact_ic value = te_ta_intelligence_pact_capacity", EVENT)
        self.assertIn("remove_variable = te_ta_intel_pact_ic", EVENT)
        unit = re.search(r"country_intelligence_capacity_add = (\d+)",
                         block(MODIFIERS, "te_ta_intelligence_sharing = {")).group(1)
        self.assertIn(f"multiply = {unit}\n", block(VALUES, "te_ta_intelligence_pact_capacity = {"))

    def test_an_imposed_peg_brings_no_prestige(self):
        self.assertNotIn("imposed_currency_peg", block(VALUES, "te_ta_anchor_partner_share = {"))

    def test_entry_queues_the_refresh(self):
        for art, count in (("cultural_exchange_program", 2), ("intelligence_sharing_pact", 2),
                           ("joint_military_exercises", 2), ("currency_peg", 1), ("swap_line", 1),
                           ("lender_of_last_resort", 1)):
            with self.subTest(article=art):
                entry = block(article(art, self.TEXT), "on_entry_into_force = {")
                self.assertEqual(entry.count("trigger_event = { id = te_treaty_amounts.1 days = 1 }"), count)

    def test_the_ai_weighs_the_partner(self):
        for art, value in (("cultural_exchange_program", "exchange_partner"),
                           ("intelligence_sharing_pact", "intelligence_partner"),
                           ("joint_military_exercises", "exercises_partner"), ("currency_peg", "pegger")):
            with self.subTest(article=art):
                self.assertIn(f"value = scope:te_treaty_partner.te_ta_ai_{value}",
                              block(article(art, self.TEXT), "inherent_accept_score = {"))
                self.assertIn("has_global_variable", block(VALUES, f"te_ta_ai_{value} = {{"))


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


DISARM = article("forced_disarmament", read("common/treaty_articles/107_dmz_and_disarmament.txt"))
RECEIVERSHIP = article("debt_receivership", read("common/treaty_articles/114_debt_receivership.txt"))
LOLR = article("lender_of_last_resort", read("common/treaty_articles/112_lender_of_last_resort.txt"))


class ArmyLimitTests(unittest.TestCase):
    def test_takes_a_limit_the_source_army_bounds(self):
        self.assertRegex(DISARM, r"required_inputs\s*=\s*\{\s*quantity\s*\}")
        self.assertIn("te_ta_army_limit_min", block(DISARM, "quantity_min_value = {"))
        self.assertIn("te_ta_army_limit_max", block(DISARM, "quantity_max_value = {"))
        self.assertIn("te_ta_army_limit_ai", block(DISARM, "quantity_input_value = {"))
        self.assertIn("te_treaty_amounts.1", block(DISARM, "on_entry_into_force = {"))

    def test_an_article_with_no_limit_binds_nobody(self):
        refresh = block(ARMY, "te_ta_army_limit_refresh = {")
        self.assertIn("exists = input_quantity", refresh)
        self.assertLess(refresh.index("remove_variable = te_ta_army_limit"),
                        refresh.index("name = te_ta_army_limit value = prev.input_quantity"))
        self.assertIn("has_variable = te_ta_army_limit", block(VALUES, "te_ta_army_excess = {"))

    def test_the_breach_costs_infamy_in_peace_after_a_grace(self):
        refresh = block(ARMY, "te_ta_army_limit_refresh = {")
        for line in ("is_at_war = no", "is_diplomatic_play_committed_participant = no",
                     "NOT = { has_variable = te_ta_army_limit_grace }",
                     "infamy < te_ta_army_infamy_ceiling", "change_infamy = te_ta_army_over_infamy"):
            with self.subTest(line=line):
                self.assertIn(line, refresh)
        self.assertIn("name = te_ta_army_limit_grace days = 365", DISARM)
        # The figures the texts give: 1 a month at twice the limit, 1.5 at most.
        per_pct = float(value_of("te_ta_army_infamy_per_pct", VALUES))
        self.assertAlmostEqual(50 * per_pct, 1.0)
        self.assertAlmostEqual(float(value_of("te_ta_army_over_pct_cap", VALUES)) * per_pct, 1.5)
        self.assertEqual(value_of("te_ta_army_infamy_ceiling", VALUES), "50")

    def test_only_an_ai_has_its_barracks_cut(self):
        refresh = block(ARMY, "te_ta_army_limit_refresh = {")
        self.assertRegex(refresh, r"limit = \{ is_ai = yes \}\s*te_ta_army_ai_cut = \{ EXCESS = te_ta_army_excess \}")
        self.assertEqual(ARMY.count("te_ta_army_ai_cut = { EXCESS"), 1)

    def test_the_ai_wants_no_army_over_its_limit(self):
        inject = strip_comments(read("common/script_values/zz_te_ai_army_size.txt"))
        body = block(inject, "wanted_army_size_script_value = {")
        self.assertIn("max = var:te_ta_army_limit", body)


class ReceivershipPaymentTests(unittest.TestCase):
    def test_default_is_the_old_tenth_of_a_percent(self):
        self.assertEqual(value_of("te_mon_receivership_bp_default", MON_VALUES), "10")
        share = block(MON_VALUES, "te_mon_receivership_take_share = {")
        self.assertIn("te_mon_receivership_bp_or_default", share)
        self.assertIn("divide = 10000", share)
        self.assertRegex(RECEIVERSHIP, r"required_inputs\s*=\s*\{\s*quantity\s*\}")

    def test_discovery_stores_it_and_a_treaty_less_one_has_none(self):
        self.assertIn("name = te_mon_receivership_bp value = prev.input_quantity", MON_EFFECTS)
        self.assertEqual(MON_EFFECTS.count("remove_variable = te_mon_receivership_bp"), 2)

    def test_the_consortium_treaty_names_the_default_payment(self):
        # Without its required input, create_treaty would refuse the article.
        cred = strip_comments(read("common/scripted_effects/te_creditors_consortium_effects.txt"))
        make = block(cred, "te_cred_make_receivership = {")
        self.assertEqual(make.count("article = debt_receivership"), 2)
        self.assertEqual(make.count("{ quantity = 10 }"), 2)


class GuaranteeCoverTests(unittest.TestCase):
    def test_takes_a_cover_up_to_the_full_guarantee(self):
        self.assertRegex(LOLR, r"required_inputs\s*=\s*\{\s*quantity\s*\}")
        self.assertIn("te_mon_lolr_cover_pct_min", block(LOLR, "quantity_min_value = {"))
        self.assertIn("value = 100", block(LOLR, "quantity_max_value = {"))
        self.assertIn("name = te_mon_lolr_cover_pct value = prev.input_quantity", MON_EFFECTS)

    def test_relief_risk_and_payout_all_scale(self):
        for name in ("te_mon_lolr_treaty_relief", "te_mon_lolr_called_cost", "te_mon_backstop_panic_factor"):
            with self.subTest(value=name):
                self.assertIn("te_mon_lolr_cover_share", block(MON_VALUES, f"{name} = {{"))
        self.assertIn("te_mon_lolr_treaty_relief", block(MON_VALUES, "te_mon_arr_lolr_cost_to_root = {"))
        event = strip_comments(read("events/te_monetary_arrangement_events.txt"))
        self.assertEqual(event.count("te_mon_lolr_called_cost"), 3)
        self.assertNotIn("te_mon_lolr_honour_cost", event)

    def test_other_backstops_pay_in_full(self):
        # The cover is the treaty's: a receivership and a union read the plain relief.
        self.assertNotIn("cover", block(MON_VALUES, "te_mon_arr_receivership_cost_to_root = {"))
        self.assertNotIn("cover", block(MON_VALUES, "te_mon_union_recipient_value = {"))



class ArticleFromAnOlderSaveTests(unittest.TestCase):
    """An article signed in 1.8.0, before it took an amount, has none or may read 0. Neither may set a limit, a size,
    a cover or a payment of 0: an army limit of 0 would have an AI close every barracks."""

    GUARD = r"exists = input_quantity\s+input_quantity > 0"

    def test_no_army_limit_of_zero(self):
        refresh = block(ARMY, "te_ta_army_limit_refresh = {")
        self.assertRegex(refresh, self.GUARD)

    def test_the_monetary_articles_fall_back_to_their_defaults(self):
        for name in ("te_mon_swap_size_bp", "te_mon_lolr_cover_pct", "te_mon_receivership_bp"):
            with self.subTest(variable=name):
                self.assertRegex(MON_EFFECTS, self.GUARD + r"\s*\}\s*root = \{ set_variable = \{ name = " + name
                                 + r" value = prev\.input_quantity \} \}\s*\}\s*else = \{\s*root = \{ remove_variable = "
                                 + name + r" \}")


TRANSFER = article("population_transfer", read("common/treaty_articles/extra_treaty_articles.txt"))


class PopulationTransferShareTests(unittest.TestCase):
    EXTRA = strip_comments(read("common/script_values/extra_script_values.txt"))

    def test_takes_a_percentage(self):
        self.assertRegex(TRANSFER, r"required_inputs\s*=\s*\{\s*quantity\s*\}")
        self.assertIn("te_ta_pop_transfer_pct_min", block(TRANSFER, "quantity_min_value = {"))
        self.assertIn("value = 100", block(TRANSFER, "quantity_max_value = {"))
        self.assertIn("value = 100", block(TRANSFER, "quantity_input_value = {"))
        self.assertNotIn("show_in_lens", TRANSFER, "the engine drops an article with a required input from the lens")

    def test_the_signed_article_and_the_draft_both_give_it(self):
        pct = block(VALUES, "te_ta_pop_transfer_pct = {")
        self.assertIn("scope:article_options.input_quantity", pct)
        self.assertIn("scope:article.input_quantity", pct)
        self.assertRegex(pct.strip(), r"^value = 100", "an article without one moves everyone")

    def test_the_limit_stays_on_top(self):
        number = block(self.EXTRA, "population_transfer_number = {")
        self.assertLess(number.index("multiply = te_ta_pop_transfer_pct"), number.index("max = scope:target_country"))

    def test_the_source_weighs_what_it_loses(self):
        # It priced a million people like a thousand (2027-01-01).
        loss = " ".join(block(self.EXTRA, "population_transfer_source_loss_score = {").split())
        self.assertEqual(loss, "value = population_transfer_number divide = { value = "
                         "scope:source_country.te_demog_total_population min = 1 } "
                         "multiply = 100 subtract = 1 multiply = -10 max = 0")
        score = block(TRANSFER, "inherent_accept_score = {")
        target = score[:score.index("value = -50")]
        self.assertNotIn("population_transfer_source_loss_score", target, "the receiver loses nobody")
        self.assertRegex(score, r"limit = \{ NOT = \{ exists = scope:is_treaty_active \} \}\s*add = \{\s*"
                         r'desc = "te_ta_ai_pop_transfer_loss"\s*value = population_transfer_source_loss_score')
        # At 20% it outweighs every other term of the source's, all at once.
        source = score[score.index("value = -50"):]
        gains = {k: max(int(v) for d, v in re.findall(r'desc = "(\w+)"\s*value = (\d+)', source) if d == k)
                 for k in ("AI_CULTURAL_UNREST", "AI_DISCRIMINATORY_LAWS", "AI_GOOD_RELATIONS",
                           "AI_COOPERATIVE_ATTITUDE", "AI_SAME_POWER_BLOC")}
        self.assertLess(-50 + sum(gains.values()) - 10 * (20 - 1), -75)


class BackstopPrestigeTests(unittest.TestCase):
    """A dozen microstates backed were worth +3% prestige each (2027-01-01)."""

    def test_no_flat_prestige_is_left(self):
        for text in (article("swap_line", SWAP), LOLR):
            self.assertNotIn("country_prestige", text)

    def test_a_sizable_ward_is_worth_the_old_figure_and_a_tiny_one_nothing(self):
        cap = float(re.search(r"country_prestige_mult = ([\d.]+)", block(MODIFIERS, "te_ta_backstop = {")).group(1))
        half = float(value_of("te_ta_partner_half", VALUES))
        self.assertEqual(cap, 0.15)
        worth = lambda share: cap * share / (share + half)
        self.assertAlmostEqual(worth(0.015), 0.02, delta=0.001)
        self.assertLess(worth(0.001), 0.002)
        self.assertLess(worth(20 * 0.001), 0.03)  # twenty of them: +60% before

    def test_a_line_counts_half_a_guarantee(self):
        share = " ".join(block(VALUES, "te_ta_backstop_partner_share = {").split())
        self.assertIn("has_type = lender_of_last_resort source_country ?= root } "
                      "target_country = { add = te_ta_gdp_share }", share)
        self.assertIn("has_type = swap_line source_country ?= root } "
                      "target_country = { add = { value = te_ta_gdp_share multiply = 0.5 } }", share)


class ConcessionPrestigeTests(unittest.TestCase):
    """Missions, free ports and protected minorities gave flat prestige a state, without limit (2027-01-01)."""

    OLD = {"free_port_concession": ("103_free_port_concession", 1, 0.03),
           "religious_mission_rights": ("106_religious_mission_rights", 1, 0.03),
           "minority_protection": ("102_minority_protection", 2, 0.05)}

    def test_the_articles_keep_no_prestige_and_queue_the_refresh(self):
        for name, (stem, _, _) in self.OLD.items():
            body = article(name, read(f"common/treaty_articles/{stem}.txt"))
            with self.subTest(article=name):
                self.assertNotIn("country_prestige", body)
                entry = block(body, "on_entry_into_force = {")
                self.assertIn("custom_tooltip_no_bullet = te_ta_concessions_tt", entry)
                self.assertRegex(entry, r"target_country = \{ trigger_event = \{ id = te_treaty_amounts\.1 days = 1 \}")
                self.assertIn(f"has_type = {name}", block(EVENT, "trigger = {"))

    def test_one_or_two_are_worth_the_old_figure_and_ten_are_capped(self):
        cap = float(re.search(r"country_prestige_mult = ([\d.]+)", block(MODIFIERS, "te_ta_concessions = {")).group(1))
        half = float(value_of("te_ta_concessions_half", VALUES))
        held = " ".join(block(VALUES, "te_ta_concessions_held = {").split())
        self.assertIn("target_country ?= root } add = 1 if = { limit = { has_type = minority_protection } add = 1 }", held)
        for name, (_, points, old) in self.OLD.items():
            with self.subTest(article=name):
                worth = lambda n: cap * n * points / (n * points + half)
                self.assertAlmostEqual(worth(1), old, delta=0.003)
                self.assertGreater(worth(2), 1.4 * worth(1))
                self.assertLess(worth(10), 0.105)

    def test_missions_need_another_faith(self):
        possible = block(article("religious_mission_rights",
                                 read("common/treaty_articles/106_religious_mission_rights.txt")), "possible = {")
        self.assertRegex(possible, r"text = religious_mission_rights_other_faith_tt\s*"
                                   r"NOT = \{ religion = scope:other_country\.religion \}")


class AidDonorCapTests(unittest.TestCase):
    def test_the_donors_score_stops_at_twenty(self):
        for name in ("education_aid", "healthcare_aid", "development_assistance", "science_aid", "science_aid_2"):
            with self.subTest(article=name):
                score = " ".join(block(article(name), "inherent_accept_score = {").split())
                # Last, so that it caps the sum; the donor's alone, so that the recipient still asks.
                self.assertTrue(score.endswith("if = { limit = { scope:source_country ?= this } max = { "
                                               'desc = "te_ta_ai_aid_donor_cap" value = 20 } }'), score[-160:])
                self.assertEqual(score.count("te_ta_ai_aid_donor_cap"), 1)
                self.assertNotIn("combined_acceptance_cap", article(name))


if __name__ == "__main__":
    unittest.main()
