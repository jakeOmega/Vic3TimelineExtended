"""Bodily Autonomy and the Morphological Freedom Debate (era 13 spec § 7.1, § 7.2).

Static checks on the script: the technology's place in the tree, the law
group's default first and seeded at game start, Natural Form neutral for every
ideology (every country holds it for two centuries before anything can replace
it), every stance list naming every law, the debate on the augmentation
debate's pattern (the game rule, the resolved-variable guard for revolutions,
the twenty-year timer and the outcome branches), the events' pool and art, and
the 2026-11-24 rebalance: four destinations with a cost each, Licensed
Modification as an ending of its own.

Run: python3 test_bodily_autonomy.py
"""
import glob
import os
import re
import unittest

import gen_law_consistency
import ideology_modifications as im
from je_test_helpers import entry_text, old_block, outcome_part

REPO = os.path.dirname(os.path.abspath(__file__))
ERA_12 = os.path.join(REPO, "common", "technology", "technologies", "era_12.txt")
LAWS = os.path.join(REPO, "common", "laws", "te_bodily_autonomy_laws.txt")
LAW_GROUPS = os.path.join(REPO, "common", "law_groups", "extra_law_groups.txt")
HISTORY = os.path.join(REPO, "common", "history", "extra_history.txt")
IDEOLOGIES = os.path.join(REPO, "common", "ideologies", "extra_ideologies.txt")
MODIFIED = os.path.join(REPO, "common", "ideologies", "modified.txt")
JE = os.path.join(REPO, "common", "journal_entries", "je_morphological_freedom.txt")
EVENTS = os.path.join(REPO, "events", "morphological_freedom_events.txt")
LAW_CONSISTENCY = os.path.join(REPO, "gen_law_consistency.py")
STATIC_MODIFIERS = os.path.join(REPO, "common", "static_modifiers", "extra_modifiers.txt")
OTHER_LAWS = os.path.join(REPO, "common", "laws", "extra_laws.txt")
LOC_DIR = os.path.join(REPO, "localization", "english")

# Clade Citizenship (Self-Directed Evolution, era 13 spec § 7.3) is last: test_self_directed_evolution.py.
LAW_ORDER = ["law_natural_form", "law_licensed_modification", "law_morphological_freedom", "law_clade_citizenship",
             "law_prescribed_form"]
POOLED = [f"morphological_freedom_events.{n}" for n in range(1, 7)]
OUTCOMES = ["morphological_freedom_events.100", "morphological_freedom_events.200",
            "morphological_freedom_events.300"]


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def _code(text):
    return "\n".join(line.split("#", 1)[0] for line in text.splitlines())


def _block_from(text, start):
    depth = 0
    for j in range(start - 1, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[start:j]
    raise AssertionError("unbalanced braces")


def _top_level(text, name):
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert m, f"no {name}"
    return _block_from(text, m.end())


def _sub(block, key):
    m = re.search(rf"(?m)^\s*{re.escape(key)} = \{{", block)
    assert m, f"no {key}"
    return _block_from(block, m.end())


def _own(block, key):
    """A block one tab in: the entity's own key, not one nested in a desc or an option."""
    m = re.search(rf"(?m)^\t{re.escape(key)} = \{{", block)
    assert m, f"no {key}"
    return _block_from(block, m.end())


def _loc_keys():
    keys = set()
    for path in glob.glob(os.path.join(LOC_DIR, "*.yml")):
        keys |= set(re.findall(r'(?m)^ ([\w.\-]+):\d* "', _read(path)))
    return keys


class TechnologyTest(unittest.TestCase):
    def test_era_category_and_prerequisites(self):
        tech = _code(_top_level(_read(ERA_12), "morphological_freedom"))
        self.assertRegex(tech, r"era = era_12\b")
        self.assertRegex(tech, r"category = society\b")
        prereqs = set(_sub(tech, "unlocking_technologies").split())
        self.assertEqual(prereqs, {"biohacking_and_human_augmentation", "LGBTQ_rights_movement"})

    def test_no_calibrated_budget_lines(self):
        tech = _code(_top_level(_read(ERA_12), "morphological_freedom"))
        for budget in ("country_weekly_innovation_max_add", "_max_investment_add", "mortality"):
            self.assertNotIn(budget, tech)


class LawGroupTest(unittest.TestCase):
    def test_group_is_human_rights(self):
        group = _top_level(_read(LAW_GROUPS), "lawgroup_bodily_autonomy")
        self.assertRegex(group, r"law_group_category = human_rights\b")

    def test_laws_in_order_with_the_default_first(self):
        text = _code(_read(LAWS))
        found = re.findall(r"(?m)^(law_\w+) = \{", text)
        self.assertEqual(found, LAW_ORDER)
        for law in found:
            self.assertRegex(_top_level(text, law), r"group = lawgroup_bodily_autonomy\b")

    def test_natural_form_carries_nothing_and_needs_nothing(self):
        law = _code(_top_level(_read(LAWS), "law_natural_form"))
        for key in ("modifier", "unlocking_technologies", "unlocking_laws", "disallowing_laws"):
            self.assertNotRegex(law, rf"\b{key} = ")

    def test_freer_laws_need_the_technology_and_add_acceptance(self):
        text = _code(_read(LAWS))
        for law, bonus in (("law_licensed_modification", 5), ("law_morphological_freedom", 10)):
            block = _top_level(text, law)
            self.assertEqual(_sub(block, "unlocking_technologies").split(), ["morphological_freedom"])
            self.assertRegex(_sub(block, "modifier"),
                             rf"country_acceptance_no_shared_heritage_trait_add = {bonus}\b")

    def test_seeded_for_every_country_at_game_start(self):
        every = _sub(_top_level(_read(HISTORY), "GLOBAL"), "every_country")
        self.assertIn("activate_law = law_type:law_natural_form", every)

    def test_law_consistency_lists_the_group(self):
        self.assertIn('"lawgroup_bodily_autonomy"', _read(LAW_CONSISTENCY))


class StanceTest(unittest.TestCase):
    def test_every_list_names_every_law_in_order(self):
        for name, stances in im.BODILY_AUTONOMY_LISTS.items():
            with self.subTest(list=name):
                self.assertEqual([law for law, _ in stances], LAW_ORDER)

    def test_natural_form_is_neutral_everywhere(self):
        for name, stances in im.BODILY_AUTONOMY_LISTS.items():
            with self.subTest(list=name):
                self.assertEqual(dict(stances)["law_natural_form"], "neutral")
        # The hand-written blocks and the generated file, too.
        for path in (IDEOLOGIES, MODIFIED):
            for block in re.finditer(r"lawgroup_bodily_autonomy = \{([^}]*)\}", _read(path)):
                with self.subTest(path=os.path.basename(path)):
                    self.assertRegex(block.group(1), r"law_natural_form = neutral\b")

    def test_interest_groups_split_as_designed(self):
        def stance(ideology, law):
            return dict(im.modifications[ideology]["lawgroup_bodily_autonomy"])[law]

        # The Devout and the Rural Folk oppose the freer laws; the Intelligentsia back them.
        for ideology in ("ideology_moralist", "ideology_pious", "ideology_agrarian"):
            self.assertIn(stance(ideology, "law_morphological_freedom"), ("disapprove", "strongly_disapprove"))
        for ideology in ("ideology_liberal", "ideology_liberal_modern", "ideology_anti_clerical"):
            self.assertIn(stance(ideology, "law_morphological_freedom"), ("approve", "strongly_approve"))

    def test_generated_file_carries_the_stances(self):
        modified = _read(MODIFIED)
        for ideology in im.BODILY_AUTONOMY_STANCES:
            with self.subTest(ideology=ideology):
                m = re.search(rf"(?m)^(?:REPLACE|INJECT):{ideology} = \{{", modified)
                self.assertIsNotNone(m, "run scripts/generators/regen_ideologies_offline.py")
                self.assertIn("lawgroup_bodily_autonomy = {", _block_from(modified, m.end()))


class DebateTest(unittest.TestCase):
    def setUp(self):
        self.je = _code(_top_level(_read(JE), "je_morphological_freedom"))

    def test_rule_and_revolution_guards(self):
        shown = _sub(self.je, "is_shown_when_inactive")
        self.assertIn("has_game_rule = social_movements_enabled", shown)
        self.assertIn("has_technology_researched = morphological_freedom", shown)
        self.assertIn("is_revolutionary = no", shown)
        self.assertIn("NOT = { has_variable = morphological_freedom_resolved }", shown)
        possible = _sub(self.je, "possible")
        self.assertIn("NOT = { has_variable = morphological_freedom_resolved }", possible)
        self.assertNotIn("is_revolutionary", possible)

    def test_every_ending_sets_the_resolved_variable(self):
        for block in ("on_complete", "on_fail", "on_timeout"):
            self.assertIn("set_variable = morphological_freedom_resolved", old_block(self.je, block))

    def test_twenty_years_succeeds_on_the_law_fails_on_natural_form(self):
        self.assertRegex(self.je, r"timeout = 7300\b")
        complete = _sub(old_block(self.je, "complete"), "OR")
        self.assertIn("has_law = law_type:law_morphological_freedom", complete)
        self.assertIn("has_law = law_type:law_clade_citizenship", complete)
        self.assertIn("morphological_freedom_events.200", old_block(self.je, "on_complete"))
        timeout = old_block(self.je, "on_timeout")
        failed = _sub(timeout, "if")
        self.assertIn("has_law = law_type:law_natural_form", failed)
        self.assertIn("morphological_freedom_events.100", failed)
        # Licensed Modification at the timeout settles the debate too (owner, 2026-11-24): no penalty.
        settled = _sub(timeout, "else_if")
        self.assertIn("has_law = law_type:law_licensed_modification", settled)
        self.assertIn("morphological_freedom_events.300", settled)
        self.assertNotIn("unsettled", self.je)

    def test_licensed_modification_settles_it_after_ten_years_in_force(self):
        """Owner, 2026-11-24: ten years of the debate under the law, or the timeout. The months are counted by the
        entry's pulse and kept when the law lapses, so switching away and back loses nothing."""
        pulse = _sub(_sub(self.je, "on_monthly_pulse"), "effect")
        self.assertIn("has_law = law_type:law_licensed_modification", pulse)
        self.assertIn("change_variable = { name = te_mf_licensed_months add = 1 }", pulse)
        self.assertIn("set_variable = { name = te_mf_licensed_months value = 1 }", pulse)
        self.assertNotIn("remove_variable", self.je)
        entry = entry_text(_read(JE), "je_morphological_freedom")
        trigger = outcome_part(entry, "complete", "trigger", index=1)
        self.assertIn("has_law = law_type:law_licensed_modification", trigger)
        # the guard before the read, in one AND
        self.assertRegex(trigger, r"has_variable = te_mf_licensed_months\s+var:te_mf_licensed_months >= 120\b")
        effect = outcome_part(entry, "complete", "effect", index=1)
        self.assertIn("set_variable = morphological_freedom_resolved", effect)
        self.assertIn("morphological_freedom_events.300", effect)
        event = _top_level(_code(_read(EVENTS)), "morphological_freedom_events.300")
        self.assertIn("name = morphological_freedom_settled_modifier", event)
        settled = _top_level(_code(_read(STATIC_MODIFIERS)), "morphological_freedom_settled_modifier")
        self.assertRegex(settled, r"state_turmoil_effects_mult = -0\.1\b")

    def test_pool_names_the_six_events(self):
        pool = _sub(_sub(self.je, "on_monthly_pulse"), "random_events")
        self.assertEqual(re.findall(r"morphological_freedom_events\.\d+", pool), POOLED)

    def test_a_status_line_for_each_law(self):
        status = _sub(self.je, "status_desc")
        for law in LAW_ORDER:
            self.assertIn(f"has_law = law_type:{law}", status)


class EventTest(unittest.TestCase):
    def setUp(self):
        self.text = _code(_read(EVENTS))

    def test_pooled_events_share_the_lockout(self):
        for event in POOLED:
            with self.subTest(event=event):
                block = _top_level(self.text, event)
                self.assertIn("NOT = { has_variable = te_mf_event_recent }", _own(block, "trigger"))
                self.assertIn("set_variable = { name = te_mf_event_recent days = 730 }", _own(block, "immediate"))

    def test_every_event_has_a_picture(self):
        for event in POOLED + OUTCOMES:
            with self.subTest(event=event):
                self.assertRegex(_top_level(self.text, event), r'event_image = \{ texture = "gfx/event_pictures/\w+\.dds" \}')

    def test_loc_for_every_key_the_events_name(self):
        keys = _loc_keys()
        for key in set(re.findall(r"\b(morphological_freedom_events\.\d+\.\w+)", self.text)):
            with self.subTest(key=key):
                self.assertIn(key, keys)

    def test_legal_clinic_events_skip_natural_form(self):
        # .5 too (#1616): its congregations picket legal clinics, and its
        # options keep their doors open or give their staff a conscience clause.
        for event in ("morphological_freedom_events.4", "morphological_freedom_events.5",
                      "morphological_freedom_events.6"):
            with self.subTest(event=event):
                trigger = _own(_top_level(self.text, event), "trigger")
                self.assertIn("NOT = { has_law = law_type:law_natural_form }", trigger)


class LocalizationTest(unittest.TestCase):
    def test_names_and_descriptions(self):
        keys = _loc_keys()
        wanted = ["morphological_freedom", "lawgroup_bodily_autonomy", "je_morphological_freedom",
                  "je_morphological_freedom_reason", "je_morphological_freedom_status_natural",
                  "je_morphological_freedom_status_licensed", "je_morphological_freedom_status_free",
                  "je_morphological_freedom_status_clade", "je_morphological_freedom_status_prescribed",
                  "je_morphological_freedom_settled_conclusion_desc",
                  "je_morphological_freedom_licensed_ten_years_tt", "morphological_freedom_settled_modifier"]
        wanted += LAW_ORDER
        for key in wanted:
            with self.subTest(key=key):
                self.assertIn(key, keys)
                # A journal entry's text is its _reason; nothing reads a _desc (#1212).
                if key.endswith("_modifier") or not key.startswith("je_morphological_freedom"):
                    self.assertIn(f"{key}_desc", keys)



def _lines(law):
    """{modifier: value} of a Bodily Autonomy law's own modifier block."""
    block = _sub(_top_level(_code(_read(LAWS)), law), "modifier")
    return {k: float(v) for k, v in re.findall(r"(?m)^\s*(\w+) = (-?[\d.]+)\s*$", block)}


class FourDestinationsTest(unittest.TestCase):
    """Owner, 2026-11-24: the group was a ladder (each law the one below it and more, at no cost), so nobody had a reason
    to hold Licensed Modification, and Clade Citizenship was Morphological Freedom with +5% migration pull. Now each of
    the three leads on something the others lack and pays for it."""

    LICENSED, FREEDOM, CLADE = "law_licensed_modification", "law_morphological_freedom", "law_clade_citizenship"
    # A higher value of these is worse for the country that holds the law.
    HIGHER_IS_WORSE = {"interest_group_ig_devout_pop_attraction_mult",
                       "country_bureaucracy_investment_cost_factor_mult",
                       "state_bureaucracy_population_base_cost_factor_mult",
                       "state_radicals_from_political_movements_mult"}

    def _better_on(self, a, b):
        """The modifiers on which law a is strictly better for its holder than law b."""
        la, lb = _lines(a), _lines(b)
        out = set()
        for key in set(la) | set(lb):
            sign = -1 if key in self.HIGHER_IS_WORSE else 1
            if sign * la.get(key, 0.0) > sign * lb.get(key, 0.0):
                out.add(key)
        return out

    def test_no_law_is_another_and_more(self):
        for a, b in ((self.LICENSED, self.FREEDOM), (self.FREEDOM, self.LICENSED), (self.FREEDOM, self.CLADE),
                     (self.CLADE, self.FREEDOM), (self.LICENSED, self.CLADE), (self.CLADE, self.LICENSED)):
            with self.subTest(law=a, against=b):
                self.assertTrue(self._better_on(a, b), f"{a} is better than {b} on nothing")

    def test_what_each_leads_on(self):
        licensed, freedom, clade = _lines(self.LICENSED), _lines(self.FREEDOM), _lines(self.CLADE)
        # order: authority and a cooled argument, which neither freer law has
        self.assertGreaterEqual(licensed["country_authority_add"], 100)
        self.assertLess(licensed["state_radicals_from_political_movements_mult"], 0)
        for other in (freedom, clade):
            self.assertNotIn("country_authority_add", other)
            self.assertNotIn("state_radicals_from_political_movements_mult", other)
        # the person: the most migration pull, the trade and the art
        self.assertGreater(freedom["state_migration_pull_mult"], clade["state_migration_pull_mult"])
        self.assertGreater(clade["state_migration_pull_mult"], licensed["state_migration_pull_mult"])
        self.assertGreater(freedom["goods_output_services_mult"], 0)
        self.assertGreater(freedom["country_cultural_hegemony_art_mult"], 0)
        self.assertNotIn("country_cultural_hegemony_art_mult", clade)
        # a people: the census's safety and the space colonies, the technology's lines until 2026-11-24
        for key in ("state_work_safety_add", "state_external_safety_add", "country_sr_colony_growth_add"):
            self.assertGreater(clade[key], 0, key)
            self.assertNotIn(key, freedom)
            self.assertNotIn(key, licensed)

    def test_each_freer_law_pays(self):
        licensed, freedom, clade = _lines(self.LICENSED), _lines(self.FREEDOM), _lines(self.CLADE)
        self.assertGreater(licensed["country_bureaucracy_investment_cost_factor_mult"], 0)
        # cohesion: less assimilation under freedom, far less where a people of its own is recognized
        self.assertLess(freedom["state_assimilation_mult"], 0)
        self.assertLess(clade["state_assimilation_mult"], freedom["state_assimilation_mult"])
        self.assertNotIn("state_assimilation_mult", licensed)
        # the backlash grows the group that strongly opposes the law
        self.assertGreater(freedom["interest_group_ig_devout_pop_attraction_mult"], 0)
        self.assertEqual(dict(im.modifications["ideology_moralist"]["lawgroup_bodily_autonomy"])[self.FREEDOM],
                         "strongly_disapprove")
        # accommodation: Prescribed Form's line, for the opposite reason
        self.assertEqual(clade["state_bureaucracy_population_base_cost_factor_mult"],
                         _lines("law_prescribed_form")["state_bureaucracy_population_base_cost_factor_mult"])

    def test_sized_for_the_late_game(self):
        """A late-game percentage adds to a sum of hundreds of percent (the owner's 2039 game: assimilation +690%,
        migration pull about +194%), so these lines are far larger than an early law's."""
        freedom, clade = _lines(self.FREEDOM), _lines(self.CLADE)
        self.assertGreaterEqual(freedom["state_migration_pull_mult"], 0.5)
        self.assertLessEqual(freedom["state_assimilation_mult"], -0.5)
        self.assertLessEqual(clade["state_assimilation_mult"], -2)
        self.assertGreaterEqual(_lines("law_prescribed_form")["state_assimilation_mult"], 1)

    def test_clade_citizenship_and_the_genetic_ban_bar_each_other(self):
        clade = _top_level(_code(_read(LAWS)), self.CLADE)
        self.assertEqual(_sub(clade, "disallowing_laws").split(), ["law_ban_on_genetic_modification"])
        ban = _top_level(_code(_read(OTHER_LAWS)), "law_ban_on_genetic_modification")
        self.assertEqual(_sub(ban, "disallowing_laws").split(), [self.CLADE])
        sweep = _read(os.path.join(REPO, "common", "scripted_effects", "extra_law_consistency_generated.txt"))
        step = gen_law_consistency.group_section(sweep, "lawgroup_bodily_autonomy")
        self.assertIsNotNone(step, "run gen_law_consistency.py")
        self.assertIn(f"has_law = law_type:{self.CLADE}", step)

    def test_the_developmental_ideologies_back_clade_citizenship(self):
        lists = {name: dict(stances) for name, stances in im.BODILY_AUTONOMY_LISTS.items()}
        self.assertEqual(lists["developmental"][self.CLADE], "approve")
        self.assertEqual(lists["regulated"][self.CLADE], "disapprove")
        for law in LAW_ORDER:
            if law != self.CLADE:
                self.assertEqual(lists["developmental"][law], lists["regulated"][law], law)
        for ideology in ("ideology_technocratic", "ideology_positivist", "ideology_meritocratic",
                         "ideology_modernizer"):
            self.assertEqual(im.BODILY_AUTONOMY_STANCES[ideology], "developmental")


PARITY_EFFECTS = os.path.join(REPO, "common", "scripted_effects", "te_bodily_autonomy_effects.txt")
ICON_PROMPTS = os.path.join(REPO, "scripts", "image_pipeline", "icon_prompts.py")


class PrescribedFormTest(unittest.TestCase):
    """The state's standard body (owner, 2026-11-04): the parity by erasure."""

    def setUp(self):
        self.law = _code(_top_level(_read(LAWS), "law_prescribed_form"))

    def test_last_most_regressive_and_from_morphological_freedom(self):
        self.assertEqual(re.findall(r"(?m)^(law_\w+) = \{", _code(_read(LAWS)))[-1], "law_prescribed_form")
        self.assertRegex(self.law, r"progressiveness = 10\b")
        self.assertEqual(_sub(self.law, "unlocking_technologies").split(), ["morphological_freedom"])
        for key in ("unlocking_laws", "disallowing_laws"):
            self.assertNotRegex(self.law, rf"\b{key} = ")

    def test_the_state_chooses_and_its_bureaucracy_enforces(self):
        block = _sub(self.law, "modifier")
        # Resized with the group on 2026-11-24 (the sizes in the laws file's header).
        for line in ("country_authority_add = 400", "state_bureaucracy_population_base_cost_factor_mult = 1",
                     "state_assimilation_mult = 2", "country_cultural_hegemony_art_mult = -0.25",
                     "state_migration_pull_mult = -0.5"):
            self.assertRegex(block, re.escape(line) + r"\b")
        # No static heritage acceptance line: the parity alone, lifting to the highest and no further.
        # (country_cross_heritage_assimilation_add is the assimilation cultures' line, not an acceptance one.)
        self.assertNotRegex(block, r"country_acceptance_\w*heritage")
        self.assertNotIn("country_authority_cost_add", block)
        self.assertIn("custom_tooltip = te_prescribed_form_parity_tt", _sub(self.law, "on_enact"))

    def test_it_takes_the_heritage_parity(self):
        refresh = _code(_top_level(_read(PARITY_EFFECTS), "te_clade_parity_refresh"))
        gate = refresh[:refresh.index("te_clade_parity_selfcheck = yes")]
        self.assertIn("has_law = law_type:law_prescribed_form", gate)
        self.assertIn("has_law = law_type:law_clade_citizenship", gate)

    def test_the_debate_fails_on_it(self):
        je = _code(_read(JE))
        entry = entry_text(_read(JE), "je_morphological_freedom")
        self.assertIn("has_law = law_type:law_prescribed_form", old_block(entry, "fail"))
        self.assertIn("set_variable = morphological_freedom_resolved", old_block(entry, "on_fail"))
        self.assertIn("je_morphological_freedom_status_prescribed", je)

    def test_the_fascists_carry_it_and_self_expression_opposes_it(self):
        lists = {name: dict(stances) for name, stances in im.BODILY_AUTONOMY_LISTS.items()}
        self.assertEqual(lists["uniform"]["law_prescribed_form"], "strongly_approve")
        self.assertEqual(lists["statist"]["law_prescribed_form"], "approve")
        for name in ("liberal", "libertarian"):
            self.assertEqual(lists[name]["law_prescribed_form"], "strongly_disapprove", name)
        self.assertEqual(lists["traditional"]["law_prescribed_form"], "disapprove")
        for ideology in ("ideology_fascist", "ideology_ethno_nationalist"):
            self.assertEqual(im.BODILY_AUTONOMY_STANCES[ideology], "uniform")
        # Moving to "uniform" and "statist" changed no stance on the four older laws.
        for older in LAW_ORDER[:4]:
            self.assertEqual(lists["uniform"][older], lists["traditional"][older], older)
            self.assertEqual(lists["statist"][older], lists["cautious"][older], older)

    def test_hand_written_and_generated_blocks_name_it(self):
        for path in (IDEOLOGIES, MODIFIED):
            for block in re.finditer(r"lawgroup_bodily_autonomy = \{([^}]*)\}", _read(path)):
                with self.subTest(path=os.path.basename(path)):
                    self.assertRegex(block.group(1), r"law_prescribed_form = \w+")

    def test_its_icon_is_its_own(self):
        # Icon batch 10 (2026-11-06) painted it; it borrowed Mandatory Augmentation's until then.
        raw = _top_level(_read(LAWS), "law_prescribed_form")
        icon = re.search(r'icon = "([^"]+)"', raw).group(1)
        self.assertEqual(icon, "gfx/interface/icons/law_icons/law_prescribed_form.dds")
        self.assertRegex(_read(ICON_PROMPTS), r'"law_prescribed_form": \{"subject": "[^"]+", "seed": \d+\}')


if __name__ == "__main__":
    unittest.main()
