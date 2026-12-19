"""A World Court ruling against a third party's subject asks its overlord (#2357).

Before, `un_court_comply` moved a non-capital state away from a country that was another
country's subject with no word to the overlord: the referral's gate only kept a claimant from
naming its own overlord or subject. Now, as an irredentist demand does (#2354,
test_irredentism_overlord_say.py), the subject still answers the ruling itself (un_court.2),
and a cession it agrees to goes to its direct overlord (un_court.4): allow it, or forbid it and
pay for the defiance itself, the mandate still opening against the holder, whose state it is.

These tests pin the routing, each guard, who pays, the record's place, the answers each party
hears and the AI weights' directions. System notes: docs/systems/journal_entry_systems.md
(Justice) and docs/systems/mod_systems/irredentism.md (the table of paths).
"""
import unittest

from test_irredentism_overlord_say import (
    KEYS, ai_modifiers, block, inner, option, read, squeeze, strip_comments, weight,
)

EVENTS = strip_comments(read("events/un_court_events.txt"))
TRIGGERS = strip_comments(read("common/scripted_triggers/un_justice_triggers.txt"))
EFFECTS = strip_comments(read("common/scripted_effects/un_justice_effects.txt"))


def trig(name):
    return squeeze(block(TRIGGERS, name))


def eff(name):
    return squeeze(block(EFFECTS, name))


class TheSubjectAnswersAndItsOverlordConsents(unittest.TestCase):
    def setUp(self):
        self.e2 = block(EVENTS, "un_court.2")

    def test_the_gate_is_another_countrys_subject(self):
        gate = trig("un_court_cession_goes_to_overlord")
        self.assertIn("is_subject = yes", gate)
        self.assertIn("NOT = { is_subject_of = scope:un_crt_claimant }", gate)
        # The claimant is read, so it must exist first.
        self.assertLess(gate.index("exists = scope:un_crt_claimant"), gate.index("is_subject_of"))

    def test_the_ruling_still_goes_to_the_holder(self):
        rule = eff("un_court_rule")
        self.assertIn("scope:un_crt_holder = { trigger_event = { id = un_court.2 } }", rule)
        self.assertNotIn("un_court.4", rule)

    def test_the_direct_overlord_is_saved_only_for_a_third_partys_subject(self):
        imm = squeeze(inner(self.e2, "immediate = {"))
        self.assertEqual(
            imm,
            "if = { limit = { un_court_cession_goes_to_overlord = yes } "
            "overlord = { save_scope_as = un_crt_overlord } }",
        )

    def test_obeying_goes_to_the_overlord_and_cedes_nothing_yet(self):
        opt = squeeze(option(self.e2, "un_court.2.a"))
        routed = inner(opt[opt.index("if = { limit = { un_court_cession_can_proceed"):], "if = {")
        limit = squeeze(inner(routed, "limit = {"))
        for line in (
            "un_court_cession_can_proceed = yes",
            "un_court_cession_goes_to_overlord = yes",
            "exists = scope:un_crt_overlord",
            "is_direct_subject_of = scope:un_crt_overlord",
        ):
            self.assertIn(line, limit)
        self.assertIn("custom_tooltip = un_court.2.a.overlord_tt", routed)
        self.assertIn("scope:un_crt_overlord = { trigger_event = { id = un_court.4 popup = yes } }", routed)
        self.assertNotIn("un_court_comply", routed)
        # Everyone else cedes as before.
        self.assertTrue(opt.endswith("else = { un_court_comply = yes }"))

    def test_a_subject_that_defies_answers_alone(self):
        opt = squeeze(option(self.e2, "un_court.2.b"))
        self.assertIn("un_court_defy = yes", opt)
        self.assertNotIn("un_court.4", opt)
        self.assertNotIn("overlord", opt)


class TheOverlordsAnswer(unittest.TestCase):
    def setUp(self):
        self.e4 = block(EVENTS, "un_court.4")
        self.allow = squeeze(option(self.e4, "un_court.4.a"))
        self.forbid = squeeze(option(self.e4, "un_court.4.b"))

    def test_it_is_a_popup_that_never_cancels_on_the_state_of_the_world(self):
        self.assertIn("is_popup = yes", self.e4)
        trigger = squeeze(inner(self.e4, "\ttrigger = {"))
        self.assertEqual(
            trigger,
            "exists = scope:un_crt_claimant exists = scope:un_crt_holder exists = scope:un_crt_state "
            "exists = scope:un_crt_region exists = scope:un_resolution",
        )
        self.assertEqual(squeeze(inner(self.e4, "immediate = {")), "save_scope_as = un_crt_overlord")

    def test_allow_is_the_default_and_the_holder_cedes_and_hears(self):
        self.assertIn("default_option = yes", self.allow)
        self.assertNotIn("trigger = { un_court_overlord_may_forbid", self.allow)
        done = self.allow[self.allow.index("if = { limit = { un_court_cession_can_proceed = yes }"):]
        self.assertIn("scope:un_crt_holder = { un_court_comply = yes }", done)
        self.assertIn("hidden_effect = { scope:un_crt_holder = { trigger_event = { id = un_court.3 } } }", done)
        moot = done[done.index("else = { custom_tooltip = un_court.4.moot_tt"):]
        self.assertIn("set_variable = { name = un_res_court_verdict value = 3 }", moot)
        self.assertIn("scope:un_crt_claimant ?= { trigger_event = { id = un_court.3 } }", moot)
        self.assertNotIn("un_court_comply", moot)

    def test_complying_reads_the_holder_not_root(self):
        comply = eff("un_court_comply")
        self.assertNotIn("ROOT", comply)
        self.assertIn("limit = { un_court_cession_can_proceed = yes }", comply)
        self.assertIn("GIVER = scope:un_crt_holder TAKER = scope:un_crt_claimant", comply)
        can = trig("un_court_cession_can_proceed")
        self.assertIn("exists = scope:un_crt_claimant", can)
        self.assertIn("scope:un_crt_state ?= { owner = scope:un_crt_holder is_capital = no }", can)

    def test_forbid_needs_the_holder_still_ours_and_the_ruling_still_live(self):
        self.assertIn("trigger = { un_court_overlord_may_forbid = yes }", self.forbid)
        may = trig("un_court_overlord_may_forbid")
        self.assertIn("un_court_cession_can_proceed = yes", may)
        self.assertIn("scope:un_crt_holder = { is_direct_subject_of = ROOT }", may)

    def test_the_overlord_pays_and_the_holder_carries_the_mandate_record(self):
        forbid = self.forbid[self.forbid.index("un_court_defiance_price = yes"):]
        record = squeeze(inner(forbid, "custom_tooltip = {"))
        self.assertTrue(record.startswith("text = un_court_forbidden_mandate_tt scope:un_crt_holder = {"))
        self.assertIn("name = un_court_defied_claimant value = scope:un_crt_claimant", record)
        self.assertIn("name = un_court_defied_region value = scope:un_crt_region", record)
        self.assertIn("days = un_court_defiance_days", record)
        self.assertIn("set_variable = { name = un_res_court_response value = 3 }", forbid)
        self.assertIn("un_court_notify_parties = yes", forbid)
        self.assertNotIn("te_cede_state_by_treaty", forbid)
        self.assertNotIn("set_state_owner", forbid)
        self.assertNotIn("un_court_comply", forbid)

    def test_the_price_and_the_record_are_what_a_defiant_holder_gets(self):
        price = eff("un_court_defiance_price")
        for line in (
            "name = un_court_defiance_modifier",
            "POINTS = -2.5 REASON = 28",
            "un_dossier_record = { RECORD = defiance POINTS = un_dos_points_court }",
            "un_standing_loss = { AMOUNT = un_standing_defiance_loss REASON = 26 }",
            "change_relations = { country = scope:un_crt_claimant value = un_court_relations_defied }",
        ):
            self.assertIn(line, price)
        self.assertNotIn("set_variable", price)
        defy = eff("un_court_defy")
        self.assertIn("un_court_defiance_price = yes", defy)
        record = squeeze(inner(defy, "custom_tooltip = {"))
        self.assertTrue(record.startswith("text = un_court_defied_mandate_tt set_variable"))
        self.assertIn("name = un_court_defied_claimant value = scope:un_crt_claimant", record)
        self.assertIn("name = un_court_defied_region value = scope:un_crt_region", record)
        self.assertIn("set_variable = { name = un_res_court_response value = 2 }", defy)
        # The mandate reads the record on the state's owner: the holder.
        opens = trig("un_court_defiance_opens_mandate")
        self.assertIn("owner ?= { has_variable = un_court_defied_claimant", opens)

    def test_the_ai_weights_point_the_right_way(self):
        base, mods = ai_modifiers(self.allow)
        self.assertEqual(base, 4)
        self.assertGreater(weight(mods, "liberty_desire >= 50"), 0)
        self.assertGreater(weight(mods, "un_tier_at_least_strong = yes"), 0)
        base, mods = ai_modifiers(self.forbid)
        self.assertEqual(base, 2)
        self.assertGreater(weight(mods, "type = rivalry"), 0)
        self.assertGreater(weight(mods, "law_total_war"), 0)

    def test_no_rule_tells_a_player(self):
        for text in (self.e4, block(EVENTS, "un_court.2")):
            self.assertNotIn("is_ai", text)
            self.assertNotIn("is_player", text)


class BothPartiesHear(unittest.TestCase):
    def setUp(self):
        self.e3 = squeeze(block(EVENTS, "un_court.3"))

    def test_each_reader_gets_its_own_account_before_the_older_ones(self):
        allowed = self.e3.index("desc = un_court.3.d_allowed_holder")
        f_claimant = self.e3.index("desc = un_court.3.d_forbidden_claimant")
        f_holder = self.e3.index("desc = un_court.3.d_forbidden_holder")
        obeyed = self.e3.index("desc = un_court.3.d_obeyed")
        self.assertLess(allowed, obeyed)
        self.assertLess(f_claimant, f_holder)
        self.assertLess(f_holder, obeyed)
        seg = self.e3[allowed:f_claimant]
        for line in ("RESPONSE = 1", "scope:un_crt_holder ?= this", "exists = scope:un_crt_overlord"):
            self.assertIn(line, seg)
        seg = self.e3[f_claimant:f_holder]
        self.assertIn("RESPONSE = 3", seg)
        self.assertIn("scope:un_crt_claimant ?= this", seg)
        self.assertIn("RESPONSE = 3", self.e3[f_holder:obeyed])

    def test_the_mandate_line_follows_a_forbidden_cession(self):
        opt = self.e3[self.e3.index("name = un_court.3.a"):]
        seg = opt[opt.index("RESPONSE = 3"):]
        self.assertIn(
            "if = { limit = { scope:un_crt_claimant ?= this } custom_tooltip = un_court_mandate_open_tt } "
            "else = { custom_tooltip = un_court_defied_mandate_tt }",
            seg,
        )

    def test_text_exists_and_names_the_overlord(self):
        for key in (
            "un_court.2.a.overlord_tt", "un_court.3.d_allowed_holder", "un_court.3.d_forbidden_claimant",
            "un_court.3.d_forbidden_holder", "un_court.4.t", "un_court.4.d", "un_court.4.f", "un_court.4.a",
            "un_court.4.b", "un_court.4.moot_tt", "un_court_forbidden_mandate_tt",
        ):
            self.assertIn(key, KEYS)
        for key in ("un_court.2.a.overlord_tt", "un_court.3.d_allowed_holder",
                    "un_court.3.d_forbidden_claimant", "un_court.3.d_forbidden_holder"):
            self.assertIn("sCountry('un_crt_overlord')", KEYS[key])
        # The overlord's own event speaks as "we" and never prints its own name.
        for key in ("un_court.4.t", "un_court.4.d", "un_court.4.f", "un_court.4.moot_tt"):
            self.assertNotIn("un_crt_overlord", KEYS[key])
        self.assertIn("overlord", KEYS["je_un_terms_court_referral"])


if __name__ == "__main__":
    unittest.main()
