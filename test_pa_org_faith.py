"""Private Actors organizations, slice E: the pan-religious movement and the National organization's Faith flavor
(docs/superpowers/specs/2026-12-01-pa-organizations-design.md § 7.5, § 18 E).

Pinned:

- the movement type (common/political_movements/te_pan_religious_movement.txt) parses, is of the religious category,
  and names no faith but atheism, which it leaves out, no culture and no country: one type for every faith;
- its faith: at least 10% of the country and of two other countries, Pan-Nationalism researched; it disbands below 5%
  or once fewer than two other countries hold the faith at 8%;
- its support: the faith's own pops, vanilla's religious factors and its own x1.5 while a country of the faith is at war
  with the owner or its subject, a factor with its loc;
- its ideology's stances, the design's, the same for every faith;
- the Faith flavor's states, the three incorporated states with most turmoil where the faith is 10% of the pops, read
  before the plain faith's branch, and its reach: an Attack on a state with a concession also strikes the concession,
  through the Sabotage's own strike;
- the self-check org_pan_religious_forms, once a game at the movement's creation, with its row in the play-test list,
  kept out of the organizations' script (pa_identity_audit's bar): it reads the movement's faith.

The mapping, the base, the lines, the hosting and the names are test_pa_org.py's; the slot is test_pa_org_slot.py's.

Run: .venv/bin/python -m pytest test_pa_org_faith.py -q
"""

import re
import unittest

from test_pa_org import block, cfg, gen, items, parse, plan, text

MOVEMENT = "common/political_movements/te_pan_religious_movement.txt"
IDEOLOGIES = "common/ideologies/extra_ideologies.txt"
SUPPORT = "common/political_movement_pop_support/extra_political_movement_pop_support.txt"
C_EFFECTS = "common/scripted_effects/te_pa_orgv_c_effects.txt"
C_TRIGGERS = "common/scripted_triggers/te_pa_orgv_c_triggers.txt"
B_EFFECTS = "common/scripted_effects/te_pa_orgv_b_effects.txt"
MOVEMENT_EFFECTS = "common/scripted_effects/te_pan_religious_movement_effects.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"
FAITH_LIMIT = "religion_percent_state = { target = scope:te_pa_orgv_mv.religion value >= 0.1 }"


def flat(source: str) -> str:
    return re.sub(r"\s+", " ", source).strip()


def code(rel: str) -> str:
    return "\n".join(line.split("#", 1)[0] for line in text(rel).splitlines())


class MovementTest(unittest.TestCase):
    def setUp(self):
        self.body = flat(block(MOVEMENT, "movement_pan_religious"))

    def test_it_parses_as_one_religious_type(self):
        parsed = parse(MOVEMENT)
        self.assertEqual(list(parsed), ["movement_pan_religious"])
        fields = {k: v for k, _op, v in items(parsed["movement_pan_religious"][1])}
        self.assertEqual(fields["category"], "movement_category_religious")
        self.assertEqual(fields["ideology"], "ideology_pan_religious_movement")
        self.assertIn("religion_selection_trigger", fields)
        self.assertEqual(plan().movement_rows["movement_pan_religious"][:2],
                         ("movement_category_religious", "ideology_pan_religious_movement"))

    def test_it_names_no_faith_but_atheism_no_culture_and_no_country(self):
        source = code(MOVEMENT)
        self.assertEqual(sorted(set(re.findall(r"\brel:\w+", source))), ["rel:atheist"])
        # atheism once, and only to leave it out
        self.assertEqual(flat(source).count("rel:atheist"), 1)
        self.assertIn("NOT = { rel:atheist = this }", flat(source))
        self.assertFalse(re.findall(r"\bcu:\w+|\bc:[A-Z]{3}\b", source))

    def test_its_faith_is_spread_and_large_at_home(self):
        select = flat(block(MOVEMENT, "movement_pan_religious").split("religion_selection_trigger = {", 1)[1])
        self.assertIn("scope:country = { has_technology_researched = pan-nationalism religion_percent_country = { "
                      "target = root value >= 0.1 } }", select)
        self.assertIn("any_country = { count >= 2 NOT = { this = scope:country } religion_percent_country = { "
                      "target = root value >= 0.1 } }", select)
        self.assertIn("creation_trigger = { has_technology_researched = pan-nationalism } creation_weight = { "
                      "value = 50 }", self.body)

    def test_it_disbands_below_five_percent_or_when_no_longer_spread(self):
        disband = self.body.split("disband_trigger = {", 1)[1].split("on_disbanded", 1)[0]
        self.assertIn("religion_percent_country = { target = scope:political_movement.religion value < 0.05 }",
                      disband)
        self.assertIn("NOT = { any_country = { count >= 2 NOT = { this = root } religion_percent_country = { "
                      "target = scope:political_movement.religion value >= 0.08 } } }", disband)

    def test_its_support_is_the_faiths_own_on_the_religious_factors_and_its_own(self):
        self.assertIn("pop_support_trigger = { religion = scope:religion }", self.body)
        for desc in ("POP_POVERTY", "POP_CLERGYMEN", "POP_RELIGIOUS_DISCRIMINATION", "POP_TE_COUNTRY_OF_THE_FAITH"):
            self.assertIn(f'desc = "{desc}"', self.body)
        self.assertIn("owner ?= { OR = { any_enemy_in_war = { country_has_state_religion = root.religion } "
                      "any_subject_or_below = { country_has_state_religion = root.religion } } } } multiply = { "
                      'value = 1.5 desc = "POP_TE_COUNTRY_OF_THE_FAITH" }', self.body)
        factors = self.body.split("pop_support_factors = {", 1)[1].split("}", 1)[0].split()
        self.assertIn("movement_support_te_country_of_the_faith", factors)
        self.assertRegex(text(SUPPORT), r"movement_support_te_country_of_the_faith = \{\s*name = "
                                        r"POP_TE_COUNTRY_OF_THE_FAITH\s*\}")
        self.assertRegex(text("localization/english/te_miscellaneous_l_english.yml"),
                         r'(?m)^ POP_TE_COUNTRY_OF_THE_FAITH:0 "')

    def test_the_state_religion_rises_and_another_faith_secedes(self):
        revolution = self.body.split("revolution = {", 1)[1].split("secession = {", 1)[0]
        secession = self.body.split("secession = {", 1)[1].split("additional_radicalism_factors", 1)[0]
        self.assertIn("religion ?= { is_state_religion = root.owner }", revolution)
        self.assertIn("religion ?= { NOT = { is_state_religion = root.owner } }", secession)

    def test_its_creation_runs_the_self_check(self):
        on_created = self.body.split("on_created = {", 1)[1].split("}", 1)[0]
        self.assertIn("te_prm_selfcheck_forms = yes", on_created)

    def test_it_has_its_names(self):
        loc = text("localization/english/te_political_movements_l_english.yml")
        self.assertIn(' movement_pan_religious_name:0 "Pan-[RELIGION.GetNameNoFormatting] Movement"', loc)
        self.assertIn(' movement_pan_religious_short:0 "', loc)


class IdeologyTest(unittest.TestCase):
    def test_the_designs_stances(self):
        body = flat(block(IDEOLOGIES, "ideology_pan_religious_movement"))
        stances = dict(re.findall(r"(law_\w+) = (\w+)", body))
        want = {"law_theocracy": "approve", "law_total_separation": "strongly_disapprove",
                "law_state_atheism": "strongly_disapprove", "law_state_religion": "approve",
                "law_religious_schools": "strongly_approve"}
        for law, stance in want.items():
            self.assertEqual(stances.get(law), stance, law)
        # the rest of its three groups neutral (each group names every law: ideology_lawgroup_audit)
        self.assertEqual({law for law, s in stances.items() if s != "neutral"}, set(want))
        self.assertEqual(re.findall(r"(lawgroup_\w+) = \{", body),
                         ["lawgroup_governance_principles", "lawgroup_church_and_state", "lawgroup_education_system"])

    def test_its_demand_reads_its_three_groups_and_its_laws_are_listed(self):
        groups, _cause = cfg.ORG_DEMAND_GROUPS["movement_pan_religious"]
        self.assertEqual(groups, ("lawgroup_church_and_state", "lawgroup_education_system",
                                  "lawgroup_governance_principles"))
        for law in ("law_state_religion", "law_theocracy", "law_religious_schools"):
            self.assertIn(law, cfg.ORG_DEMAND_LAWS)


class FaithStatesTest(unittest.TestCase):
    def test_its_states_are_where_its_faith_is_a_tenth(self):
        has = flat(block(C_TRIGGERS, "te_pa_orgv_c_has_tgt"))
        self.assertIn("trigger_else_if = { limit = { te_pa_gen_org_flavor = 4 } owner = { any_scope_state = { "
                      f"is_incorporated = yes {FAITH_LIMIT} te_pa_orgv_c_tgt_$V$ = yes }} }} }}", has)
        pick = flat(block(C_EFFECTS, "te_pa_orgv_c_pick"))
        self.assertIn("else_if = { limit = { te_pa_gen_org_flavor = 4 } owner = { ordered_scope_state = { limit = { "
                      f"is_incorporated = yes {FAITH_LIMIT} }} order_by = te_pa_orgv_st_turmoil min = 0 max = 3", pick)

    def test_its_autonomy_reads_the_same_states_before_the_plain_faiths(self):
        read = flat(block(C_EFFECTS, "te_pa_orgv_c_auton_read"))
        faith = read.index("limit = { te_pa_gen_org_flavor = 4 }")
        self.assertLess(faith, read.index("limit = { te_pa_gen_org_people = 2 }"))
        self.assertIn(f"limit = {{ is_incorporated = yes {FAITH_LIMIT} }}", read[faith:])

    def test_an_attack_on_a_state_with_a_concession_strikes_it(self):
        hit = flat(block(B_EFFECTS, "te_pa_orgv_hit_state"))
        reach = ("if = { limit = { te_pa_gen_org_flavor = 4 scope:te_pa_orgv_st_tgt = { te_pa_orgv_c_cn_any = yes } } "
                 "te_pa_orgv_c_cn_strike = yes }")
        self.assertIn(reach, hit)
        # after the spend and the attack's own line and notice, inside the paid branch
        self.assertLess(hit.index("te_pa_orgv_b_notice"), hit.index(reach))
        self.assertLess(hit.index("var:te_pa_spent ?= 1"), hit.index(reach))
        # the Sabotage's own strike: the stronger slot cut, its year of Trouble, its line 441 or 442
        strike = flat(block(C_EFFECTS, "te_pa_orgv_c_cn_strike"))
        self.assertIn("set_variable = { name = te_pa_st_csab_until value = te_pa_orgv_c_cn_end }", strike)
        self.assertIn("te_pa_orgv_c_line = { OPEN = 441 SECRET = 442 HIDDEN = arm }", strike)
        self.assertEqual(cfg.ORG_FLAVOR["faith"].strikes, "the state's presence, foreign concessions")


class SelfCheckTest(unittest.TestCase):
    def test_it_logs_ok_and_broken_once_a_game_and_is_listed(self):
        check = block(MOVEMENT_EFFECTS, "te_prm_selfcheck_forms")
        self.assertIn("TE_SELF_CHECK OK org_pan_religious_forms ", check)
        self.assertIn("TE_SELF_CHECK BROKEN org_pan_religious_forms ", check)
        self.assertRegex(flat(check), r"^if = \{ limit = \{ NOT = \{ has_global_variable = te_prm_sc_done \} \} "
                                      r"set_global_variable = \{ name = te_prm_sc_done value = 1 \}")
        self.assertIn("global_var:te_prm_sc_home >= 1 global_var:te_prm_sc_abroad >= 2", flat(check))
        # its figures dropped after the lines
        self.assertGreater(check.index("remove_global_variable = te_prm_sc_abroad"),
                           check.rindex("TE_SELF_CHECK"))
        # the movement's script, not the organizations': pa_identity_audit reads every te_pa_org_ definition
        self.assertNotIn("te_prm_selfcheck_forms", text("common/scripted_effects/te_pa_org_slot_effects.txt"))
        row = re.search(r"(?m)^\| `org_pan_religious_forms`.*\|$", text(PLAYTEST))
        self.assertIsNotNone(row, "no row in the play-test list's Self-checks table")
        self.assertEqual(row.group(0).count(" | "), 4, "Line, When, OK, BROKEN and Fallback")


class NamesTest(unittest.TestCase):
    def test_the_faith_parts(self):
        parts = [(p.text, p.wing, p.from_year) for _n, p in gen.org_parts(("national", "faith"), False)
                 + gen.org_parts(("national", "faith"), True)]
        self.assertEqual(parts, [("Unity Congress", False, 0), ("Solidarity Union", False, 0),
                                 ("Assembly of the Faithful", False, 0), ("Volunteers", True, 0),
                                 ("Fighters", True, 1945)])
        # the design's "Unity League" landed within a word of the Catholic and Muslim Leagues
        self.assertNotIn("Unity League", [p.text for p in cfg.ORG_NAME_PARTS])
        self.assertTrue(all(p.template == "who" for p in cfg.ORG_NAME_PARTS if p.flavor == "faith"))


if __name__ == "__main__":
    unittest.main()
