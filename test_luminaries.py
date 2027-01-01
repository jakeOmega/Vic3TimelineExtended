"""Luminaries (docs/systems/mod_systems/luminaries.md): scientist, artist, star and pioneer characters, their appeal and their moves.

Holds the parts to each other where the game would fail without a word: the figures the text states to the script's,
the terms stored on a luminary to the terms of the sum, the bonuses to the one pulse that has a ROOT to scale them, the
teardown to every country variable the system sets, and each text a chosen line or a feed message needs.
"""
import re
import unittest
from pathlib import Path

from blanked_text import blank_comments_and_strings

ROOT = Path(__file__).resolve().parent


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def script(rel: str) -> str:
    return blank_comments_and_strings(read(rel))[0]


def block(text: str, name: str) -> str:
    start = re.search(rf"(?m)^{name} = \{{", text).end()
    return text[start:text.index("\n}", start)]


VALUES = script("common/script_values/te_lum_values.txt")
EFFECTS = script("common/scripted_effects/te_lum_effects.txt")
TRIGGERS = script("common/scripted_triggers/te_lum_triggers.txt")
ON_ACTIONS = script("common/on_actions/te_lum_on_actions.txt")
GUI = read("gui/te_luminaries.gui")
LOC = dict(re.findall(r'(?m)^ ([\w.]+):\d* "(.*)"(?: *#[^"]*)?$',
                      "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))))
TERMS = ("field", "accept", "free", "pay", "tax", "lang", "peace", "ties", "prize", "stand")


def constant(name: str) -> float:
    return float(re.search(rf"(?m)^{name} = (-?[\d.]+)$", VALUES).group(1))


class AppealTest(unittest.TestCase):
    def test_the_sum_and_the_stored_terms_are_the_same_ten(self):
        self.assertEqual(sorted(re.findall(r"add = te_lum_t_(\w+)", block(VALUES, "te_lum_appeal"))), sorted(TERMS))
        stored = re.findall(r"te_lum_\$W\$_(\w+) value = scope:\$FROM\$\.te_lum_t_(\w+)", block(EFFECTS, "te_lum_read"))
        self.assertEqual(sorted(stored), sorted((t, t) for t in TERMS))

    def test_the_breakdown_prints_every_term(self):
        for term in TERMS:
            with self.subTest(term=term):
                self.assertIn(f"$te_lum_term_{term}$", LOC["te_lum_appeal_tt"])
                self.assertIn(f"$te_lum_term_{term}$", LOC["te_lum_home_tt"])
        self.assertIn("Base: #v 40#!", LOC["te_lum_appeal_tt"])
        self.assertRegex(block(VALUES, "te_lum_appeal"), r"value = 40\b")

    def test_each_reason_has_its_line_in_the_card_and_the_alert(self):
        codes = {"1"} | set(re.findall(r"te_lum_why_try = \{ TERM = \w+ CODE = (\d) \}", EFFECTS))
        self.assertEqual(codes, set("12345678"))
        for term in ("free", "accept", "field", "pay", "peace", "stand", "tax", "prize"):
            with self.subTest(term=term):
                self.assertIn(f"te_lum_why_{term}", LOC)
                self.assertIn(f"te_lum_al_why_{term}", LOC)


class OfferSlotTest(unittest.TestCase):
    def test_a_death_gives_the_bidder_its_slot_back(self):
        # A dead luminary never closes its offer, so the month counts them afresh.
        month = block(EFFECTS, "te_lum_world_month")
        count = month.index("set_variable = { name = te_lum_ofr_n value = 0 }")
        self.assertLess(count, month.index("var:te_lum_ofr_by = {"))
        self.assertLess(month.index("var:te_lum_ofr_by = {"), month.index("te_lum_one_month = yes"))


class StatedFiguresTest(unittest.TestCase):
    """Figures written as words or digits in the text."""

    def test_the_bonuses(self):
        modifiers = script("common/static_modifiers/extra_modifiers.txt")
        self.assertIn("country_tech_research_speed_mult = 0.05", block(modifiers, "te_lum_scientists"))
        self.assertIn("building_group_bg_arts_throughput_add = 0.05", block(modifiers, "te_lum_artists"))
        for key in ("te_lum_effect_sci", "te_lum_effect_art"):
            self.assertIn("+5%", LOC[key])
        for name in ("te_lum_bonus_sci", "te_lum_bonus_art"):
            self.assertIn("multiply = 5", block(VALUES, name))

    def test_each_further_scientist_counts_for_less(self):
        full, rate = constant("te_lum_full"), constant("te_lum_fall_rate")
        self.assertRegex(re.sub(r"\s+", " ", block(EFFECTS, "te_lum_falls")), re.escape(
            "value = { value = var:$VAR$ subtract = te_lum_full divide = { value = var:$VAR$ subtract = te_lum_full "
            "multiply = te_lum_fall_rate add = 1 } add = te_lum_full }"))

        def percent(heads):
            return 5 * (heads if heads <= full else full + (heads - full) / (1 + rate * (heads - full)))

        self.assertEqual(percent(2), 10)
        self.assertGreater(percent(3), 14)
        self.assertEqual(round(percent(10)), 25)
        self.assertLessEqual(percent(10), 25)
        self.assertIn("ten give about #P +25%#!", LOC["te_lum_ov_sci_tt"])
        # The count's own sums, after the loop: the kind's and each scientist field's.
        count = block(EFFECTS, "te_lum_count")
        falls = re.findall(r"te_lum_falls = \{ VAR = (\w+) \}", count)
        fields = re.findall(r"JOB = [1-6] K = (\w+)", block(EFFECTS, "te_lum_field_count"))
        self.assertEqual(falls, ["te_lum_b_sci"] + [f"te_lum_fd_{name}" for name in fields])
        self.assertLess(count.rindex("te_lum_count_one"), count.index("te_lum_falls"))

    def test_the_offer(self):
        self.assertEqual((constant("te_lum_offer_base"), constant("te_lum_offer_per_point")), (50, 2))
        self.assertIn("#v 50%#! to start, plus #v 2%#!", LOC["te_lum_offer_tt"])
        chance = block(VALUES, "te_lum_offer_chance")
        self.assertIn("min = 5", chance)
        self.assertIn("max = 95", chance)
        self.assertEqual(constant("te_lum_refuse_months"), 60)
        self.assertIn("five years", LOC["te_lum_offer_tt"])
        self.assertEqual(constant("te_lum_offer_relations"), -10)
        self.assertIn("#N 10#!", LOC["te_lum_pay_money_line"])
        self.assertEqual(constant("te_lum_chair_soft"), 100)
        self.assertIn("#v 100#!", LOC["te_lum_pay_soft_line"])
        self.assertEqual(constant("te_lum_offers_max"), 2)
        self.assertIn("two offers", LOC["te_lum_need_slot_tt"])

    def test_an_answer_comes_within_six_months(self):
        months = [int(n) for n in re.findall(r"name = te_lum_ofr_m value = (\d+)", block(EFFECTS, "te_lum_offer"))]
        self.assertEqual((min(months), max(months)), (2, 6))
        self.assertIn("within six months", LOC["te_lum_offer_tt"])

    def test_a_year_to_leave(self):
        self.assertEqual(constant("te_lum_leave_months"), 12)
        self.assertIn("for 12 months", LOC["te_lum_appeal_tt"])

    def test_the_real_people_of_1836_are_complete(self):
        """Each names a home that country holds in 1836, and names, traits and views that exist."""
        import json
        parsed = ROOT / "vanilla_parsed"
        states = json.loads((parsed / "history/states.json").read_text(encoding="utf-8"))["00_states.txt"]
        known = {kind: json.loads((parsed / f"common/{kind}.json").read_text(encoding="utf-8"))
                 for kind in ("cultures", "religions", "character_traits", "ideologies")}
        people = script("common/character_templates/te_lum_templates.txt")
        calls = [dict(re.findall(r"(\w+) = ([\w.]+)", line))
                 for line in re.findall(r"te_lum_real = \{ (.*) \}", block(EFFECTS, "te_lum_world_1836"))]
        self.assertEqual(len(calls), 25)
        self.assertEqual({c["WHO"] for c in calls}, set(re.findall(r"(?m)^(te_lum_\w+) = \{", people)))
        for c in calls:
            with self.subTest(who=c["WHO"]):
                who = block(people, c["WHO"])
                field = dict(re.findall(r"(\w+) = ([\w:.]+)", who))
                self.assertIn(c["TAG"], {part["country"] for part in states[c["STATE"]]["parts"]})
                self.assertEqual(field["home_region"], c["STATE"])
                self.assertIn(field["culture"].removeprefix("cu:"), known["cultures"])
                self.assertIn(field["religion"].removeprefix("rel:"), known["religions"])
                self.assertIn(field["ideology"], known["ideologies"])
                traits = re.search(r"traits = \{([^}]*)\}", who).group(1).split()
                self.assertLessEqual(set(traits), set(known["character_traits"]))
                self.assertLessEqual({field["first_name"], field["last_name"]}, set(LOC))
                self.assertEqual(int(c["JOB"]) < 10, field["role"] == "character_role_te_scientist")
                born = int(field["birth_date"].split(".")[0])
                self.assertTrue(born + 18 <= int(c["SINCE"]) // 12 < 1836)
        # only a new game starts with them
        self.assertRegex(block(EFFECTS, "te_lum_world_start"),
                         r"limit = \{ game_date < 1836\.3\.1 \}\s*te_lum_world_1836 = yes")

    def test_nobody_starts_to_leave_in_their_first_two_years(self):
        self.assertEqual(constant("te_lum_stay_months"), 24)
        self.assertIn("first two years", LOC["te_lum_appeal_tt"])
        weigh = block(EFFECTS, "te_lum_weigh")
        self.assertLess(weigh.index("te_lum_here > te_lum_new_since"), weigh.index("te_lum_state value = 2"))
        for name in ("te_lum_create", "te_lum_move"):
            self.assertIn("name = te_lum_here value = te_history_month_index", block(EFFECTS, name))


class StarTest(unittest.TestCase):
    def test_the_text_gives_the_figures(self):
        modifiers = block(script("common/static_modifiers/extra_modifiers.txt"), "te_lum_stars")
        self.assertIn("country_mass_migration_attraction_mult = 0.03", modifiers)
        self.assertIn("country_cultural_pull_mult = 0.03", modifiers)
        self.assertEqual(LOC["te_lum_effect_star"].count("+3%"), 2)
        self.assertIn("multiply = 3", block(VALUES, "te_lum_bonus_star"))
        self.assertEqual(constant("te_lum_athlete_months"), 120)
        for key in ("te_lum_ov_star_tt", "concept_te_luminary_desc"):
            self.assertIn("ten years", LOC[key])
        self.assertEqual(constant("te_lum_athlete_bid"), 1.1)
        self.assertIn("+10%#! weight", LOC["te_lum_ov_star_tt"])
        self.assertIn("chance = 5\n", block(PublicStandTest.EVENTS, r"te_lum_stand_events\.5").replace("\t", ""))
        self.assertIn("#v 5%#!", LOC["te_lum_stand_tour_risk_tt"])

    def test_stars_are_counted_apart_from_the_learned(self):
        for kind, reader in (("sci", "te_lum_births_sci"), ("art", "te_lum_births_art"), ("star", "te_lum_stars_born")):
            self.assertIn(f"te_lum_left_{kind}", block(VALUES, reader))
            self.assertIn(f"te_lum_over_{kind} >= 1", block(VALUES, f"te_lum_left_{kind}"))
            self.assertIn(f"value = te_lum_n_{kind}_value", block(VALUES, f"te_lum_over_{kind}"))

    def test_room_grows_by_steps_that_cost_more_each_time(self):
        steps = [int(n) for n in re.findall(r"te_lum_literate >= (\d+)", block(VALUES, "te_lum_room_now"))]
        self.assertEqual(len(steps), 5)
        gaps = [b - a for a, b in zip([0] + steps, steps)]
        self.assertEqual(gaps, sorted(set(gaps)))
        millions = [n // 1_000_000 for n in steps]
        for room, n in enumerate(millions, 1):
            self.assertIn(f"#v {room}#! at {n} million", LOC["concept_te_lum_room_desc"])
        for key in ("te_lum_ov_next_tt", "te_lum_ov_star_next_tt", "te_lum_why_field", "te_lum_why_star_field"):
            self.assertIn("[concept_te_lum_room]", LOC[key], key)
        guide = re.sub(r"\s+", " ", (ROOT / "docs/player_guide/11-influence.md").read_text(encoding="utf-8"))
        self.assertIn("one at {} million, two at {} million, three at {} million, four at {} million and five at {} million"
                      .format(*millions), guide)
        self.assertIn("te_lum_rm value = te_lum_room_now", block(EFFECTS, "te_lum_world_year"))

    def test_an_athlete_retires_after_the_list_is_made_without_them(self):
        month = block(EFFECTS, "te_lum_world_month")
        self.assertIn("NOT = { te_lum_career_over = yes }", month)
        self.assertLess(month.index("add_to_global_variable_list"), month.index("te_lum_retire = yes"))
        self.assertLess(month.index("te_lum_retire = yes"), month.index("te_lum_world_figures = yes"))
        self.assertIn("te_lum_rows_write = yes", block(EFFECTS, "te_lum_world_figures"))

    def test_the_wars_modifiers_end_with_it(self):
        country = block(EFFECTS, "te_lum_country_month")
        for name in ("te_lum_stand_tour", "te_lum_stand_excused"):
            self.assertIn(f"remove_modifier = {name}", country)


class PioneerTest(unittest.TestCase):
    def test_the_text_gives_the_figures(self):
        self.assertEqual([constant(f"te_lum_fame_{k}") for k in ("new", "old", "months")], [5, 1, 120])
        modifiers = script("common/static_modifiers/extra_modifiers.txt")
        self.assertIn("country_prestige_mult = 0.01", block(modifiers, "te_lum_pioneers"))
        self.assertIn("country_space_race_progress_mult = 0.03", block(modifiers, "te_lum_astronauts"))
        for key in ("te_lum_effect_pio", "te_lum_ov_pio_tt", "concept_te_luminary_desc"):
            for figure in ("+5%", "+1%", "ten years"):
                self.assertIn(figure, LOC[key])
        for figure in ("+10%", "+2%", "+6%"):
            self.assertIn(figure, LOC["te_lum_effect_astro_first"])

    def test_the_next_attempt_gives_the_figures_and_no_fame(self):
        for figure in ("now", "top", "floor"):
            self.assertIn(f"ScriptValue('te_lum_fame_{figure}')", LOC["te_lum_stand_fame_tt"])
        for figure in ("now", "floor"):
            self.assertIn(f"ScriptValue('te_lum_fame_{figure}')", LOC["te_lum_stand_thanks_tt"])
        for key in ("te_lum_stand_fame_tt", "te_lum_stand_thanks_tt", "te_lum_ov_pio_tt", "character_role_te_pioneer_desc"):
            self.assertNotRegex(LOC[key].lower(), r"\bfame\b(?!_)|\bheight\b", key)

    def test_a_yearly_chance_behind_a_one_percent_roll_stays_under_100(self):
        self.assertLessEqual(constant("te_lum_fly_max") / 0.12, 100)

    def test_an_expedition_is_judged_once_it_is_over(self):
        month = block(EFFECTS, "te_lum_pioneer_month")
        self.assertLess(month.index("has_variable = on_expedition"), month.index("te_lum_explorer = yes"))
        self.assertIn("te_lum_expeditions > var:te_lum_exp_n", month)

    def test_both_outcomes_of_each_crewed_milestone_make_an_astronaut(self):
        entries = script("common/journal_entries/je_space_race.txt")
        for milestone in ("orbital", "moon_landing", "mars_landing"):
            done = f"sr_complete_milestone_effect_base = {{ MILESTONE = {milestone} }}"
            made = f"te_lum_astronaut = {{ MILESTONE = {milestone} }}"
            self.assertEqual(len(re.findall(re.escape(done) + r"\s+" + re.escape(made), entries)), 2)

    def test_the_deeds_counted_are_the_deeds_listed(self):
        words = script("common/customizable_localization/te_lum_custom_loc.txt")
        listed = set(re.findall(r"^te_lum_deed_line_(\w+) = ", words, re.M)) - {"none"}
        self.assertEqual(block(VALUES, "te_lum_deeds").count("add = 1"), len(listed))
        self.assertEqual(set(re.findall(r"te_lum_deed_line_(\w+)'", LOC["te_lum_ov_pio_next_tt"])), listed | {"none"})

    def test_an_office_holder_stays(self):
        self.assertIn("te_lum_in_office = yes", block(EFFECTS, "te_lum_weigh"))
        self.assertIn("te_lum_in_office = yes", block(EFFECTS, "te_lum_offer_answer"))


class FieldTraitTest(unittest.TestCase):
    TRAITS = (ROOT / "common/character_traits/te_luminary_traits.txt").read_text(encoding="utf-8-sig")
    WORDS = block(script("common/customizable_localization/te_lum_custom_loc.txt"), "te_lum_job_word")
    JOBS = {name: job for job, name in re.findall(r"te_lum_job \?= (\d+) \} localization_key = te_lum_job_(\w+)",
                                                  re.sub(r"\s+", " ", WORDS))}

    def test_every_field_has_a_trait_with_its_icon_and_text(self):
        self.assertEqual(len(self.JOBS), 19)
        self.assertEqual(set(re.findall(r"(?m)^te_lum_trait_(\w+) = \{", self.TRAITS)), set(self.JOBS))
        given = dict(re.findall(r"JOB = (\d+) K = (\w+)", block(EFFECTS, "te_lum_trait_give")))
        self.assertEqual({name: job for job, name in given.items()}, self.JOBS)
        cleared = set(re.findall(r"remove_trait = te_lum_trait_(\w+)", block(EFFECTS, "te_lum_trait_clear")))
        self.assertEqual(cleared, set(self.JOBS))
        for name in self.JOBS:
            icon = f"gfx/interface/icons/character_trait_icons/te_lum_trait_{name}.dds"
            self.assertIn(icon, self.TRAITS)
            if (ROOT / "gfx/interface").is_dir():  # CI's test jobs check out no pictures
                self.assertTrue((ROOT / icon).exists(), icon)
            self.assertEqual(LOC[f"te_lum_trait_{name}"], "Luminary: " + LOC[f"te_lum_job_{name}"])

    def test_each_field_gives_what_its_text_says(self):
        """The astronaut's is te_lum_astronauts, which every reader of the Space Race already has."""
        modifiers = script("common/static_modifiers/extra_modifiers.txt")
        fields = set(self.JOBS) - {"astronaut"}
        for reader, pattern in (("te_lum_field_count", r"K = (\w+)"), ("te_lum_field_bonuses", r"K = (\w+)"),
                                ("te_lum_field_forget", r"te_lum_fd_(\w+)")):
            self.assertEqual(set(re.findall(pattern, block(EFFECTS, reader))), fields)
        sizes = dict(re.findall(r"te_lum_job \?= (\d+) \} value = (-?\d+)",
                                re.sub(r"\s+", " ", block(VALUES, "te_lum_field_size"))))
        for name in fields:
            kind, value = re.search(r"(\w+_(?:mult|add)) = (-?[\d.]+)", block(modifiers, f"te_lum_field_{name}")).groups()
            whole = name == "athlete"
            size = int(value) if whole else round(float(value) * 100)
            self.assertEqual(int(sizes[self.JOBS[name]]), size, name)
            figure = f"{size:+d}{'' if whole else '%'}#! ${kind}$"
            self.assertIn(figure, LOC[f"te_lum_trait_{name}_desc"])
            self.assertIn(f"${kind}$", LOC[f"te_lum_field_gives_{name}"])


class OursListTest(unittest.TestCase):
    def test_the_list_folds_and_its_header_still_says_who_is_leaving(self):
        gui = (ROOT / "gui/te_luminaries.gui").read_text(encoding="utf-8-sig")
        header = gui.index('text = "te_lum_ours_header"')
        fold = gui.index("Not( GetVariableSystem.Exists('te_lum_ours_closed') )", header)
        listed = gui.index("datamodel = \"[Country.MakeScope.GetList('te_lum_mine')]\"")
        window = gui.index("GetVariableSystem.Set('te_popup', 'luminaries')")
        self.assertLess(fold, listed)
        self.assertLess(window, header)  # above the list, however long it is (owner, 2026-12-27)
        between = gui[gui.rindex("flowcontainer = {", 0, fold):gui.index("### Who left us", listed)]
        self.assertEqual(between.count("{"), between.count("}"))
        self.assertIn("te_lum_ours_leaving_line", LOC["te_lum_ours_header"])


class PublicStandTest(unittest.TestCase):
    EVENTS = script("events/te_lum_stand_events.txt")

    def test_every_event_is_fired_and_every_cause_leads_to_one(self):
        stand = block(EFFECTS, "te_lum_stand")
        self.assertEqual(set(re.findall(r"te_lum_stand_events\.(\d)", stand)), set("12345678"))
        causes = set(re.findall(r"te_lum_stand_\w+(?= = yes)", block(TRIGGERS, "te_lum_would_stand")))
        self.assertEqual(causes, {"te_lum_stand_peace", "te_lum_stand_hawk", "te_lum_stand_ugly", "te_lum_stand_book",
                                  "te_lum_stand_front", "te_lum_stand_draft", "te_lum_stand_field",
                                  "te_lum_stand_horizon"})

    def test_a_modifier_ends_before_the_next_stand(self):
        self.assertEqual(set(re.findall(r"name = te_lum_stand_\w+ years = (\d+)", self.EVENTS)), {"5"})
        self.assertIn("name = te_lum_st_wait value = yes years = 6", block(EFFECTS, "te_lum_stand"))

    def test_acceptance_is_added_in_state_scope(self):
        """add_acceptance is a state's effect: on the country it did nothing."""
        event = block(self.EVENTS, r"te_lum_stand_events\.7")
        self.assertEqual(self.EVENTS.count("add_acceptance = {"), 1)
        states = event[event.index("every_scope_state = {"):]
        self.assertIn("add_acceptance = {", states[:states.index("\n\t\t\t\t}")])
        self.assertIn("+5#!", LOC["te_lum_stand_accept_tt"])

    def test_the_text_gives_the_figures(self):
        self.assertIn(f"+{constant('te_lum_stand_glad'):.0f}#!", LOC["te_lum_stand_glad_tt"])
        self.assertIn(f"{constant('te_lum_stand_hurt'):.0f}#!", LOC["te_lum_stand_hurt_tt"])
        self.assertIn(f"{constant('te_lum_stand_exile_soft'):.0f}#!", LOC["te_lum_stand_soft_tt"])
        for key in ("te_lum_stand_glad_tt", "te_lum_stand_hurt_tt"):
            self.assertIn("ten years", LOC[key])
        self.assertIn("years = 10", block(EFFECTS, "te_lum_stand_answer"))


class PulseTest(unittest.TestCase):
    def test_a_new_luminary_is_finished_inside_the_branch_that_makes_them(self):
        """After a random_list the scope saved in it is gone: stars and aviators had no job (2026-12-23)."""
        for name in ("te_lum_birth", "te_lum_star_birth", "te_lum_pioneer_birth"):
            self.assertNotIn("te_lum_new", block(EFFECTS, name), name)
        for name in ("te_lum_birth_kind", "te_lum_star_make", "te_lum_pioneer_make"):
            body = block(EFFECTS, name)
            self.assertLess(body.index("te_lum_create"), body.index("te_lum_appears = yes"), name)
            self.assertNotRegex(body[:body.index("te_lum_create")], "random_list", name)

    def test_one_made_without_a_job_is_given_one(self):
        month = block(EFFECTS, "te_lum_one_month")
        self.assertLess(month.index("te_lum_job_check = yes"), month.index("te_lum_read"))
        check = block(EFFECTS, "te_lum_job_check")
        self.assertIn("te_lum_star_job = yes", check)
        self.assertIn("name = te_lum_fame value = var:te_lum_since", check)

    def test_the_exile_options_trigger_has_its_home_country(self):
        """te_lum_takes reads scope:te_lum_home_c, and the option's trigger runs before its effects."""
        body = block(EFFECTS, "te_lum_stand")
        event = body.index("te_lum_stand_events.4 ")
        self.assertIn("save_scope_as = te_lum_home_c", body[body.index("te_lum_stand_book = yes"):event])

    def test_only_the_countrys_own_month_lays_a_modifier(self):
        """A multiplier is read against ROOT, and the global pulses have none."""
        names = re.findall(r"(?m)^(\w+) = \{", EFFECTS)
        adds = [n for n in names if "add_modifier = {" in block(EFFECTS, n)]
        self.assertEqual(adds, ["te_lum_bonus", "te_lum_field_bonus"])
        self.assertEqual([n for n in names if re.search(r"te_lum_bonus = \{ K", block(EFFECTS, n))],
                         ["te_lum_country_figures"])
        # The teardown calls it with nothing counted, so it only takes the old ones off.
        self.assertEqual([n for n in names if "te_lum_field_bonuses = yes" in block(EFFECTS, n)],
                         ["te_lum_country_figures", "te_lum_country_teardown"])
        teardown = block(EFFECTS, "te_lum_country_teardown")
        self.assertLess(teardown.index("te_lum_field_forget = yes"), teardown.index("te_lum_field_bonuses = yes"))
        self.assertIn("te_lum_country_figures = yes", block(EFFECTS, "te_lum_country_month"))
        self.assertEqual(ON_ACTIONS.count("te_lum_country_month = yes"), 1)
        self.assertIn("te_lum_country_month = yes", block(ON_ACTIONS, "te_lum_country_month_on_action"))

    def test_the_players_list_is_written_after_the_worlds_month(self):
        """The countries' pulse can run before the world's, and found no list in a game's first month."""
        self.assertNotIn("te_lum_rows_write", block(EFFECTS, "te_lum_country_month"))
        month = block(EFFECTS, "te_lum_world_month")
        self.assertLess(month.index("te_lum_one_month = yes"), month.index("te_lum_world_figures = yes"))

    def test_the_ranking_counts_each_country_once(self):
        """The rank compares every pair of countries, so each total is stored before the comparison and gone after it."""
        rank = block(EFFECTS, "te_lum_world_figures").split("te_lum_ranking value = te_lum_all_kinds", 1)[1]
        self.assertNotIn("te_lum_all_kinds", rank)
        self.assertIn("var:te_lum_ranking > scope:te_lum_ranked.var:te_lum_ranking", rank)
        self.assertLess(rank.index("te_lum_rank add = 1"), rank.index("remove_variable = te_lum_ranking"))

    def test_the_home_state_is_set_after_the_creation(self):
        create = block(EFFECTS, "te_lum_create")
        self.assertGreater(create.index("set_home_state"), create.index("te_lum_all target = this"))

    def test_a_country_teardown_removes_what_the_system_sets(self):
        teardown = block(EFFECTS, "te_lum_country_teardown")
        for name in ("te_lum_n_sci", "te_lum_n_art", "te_lum_b_sci", "te_lum_b_art", "te_lum_alert", "te_lum_ofr_n",
                     "te_lum_rank", "te_lum_p", "te_lum_sci", "te_lum_n_star", "te_lum_b_star", "te_lum_athlete", "te_lum_ps",
                     "te_lum_f_film", "te_lum_f_song", "te_lum_f_sport", "te_lum_n_pio", "te_lum_b_pio", "te_lum_b_astro",
                     "te_lum_pa", "te_lum_rm", "te_lum_exp_c", "te_lum_exp_n"):
            with self.subTest(variable=name):
                self.assertRegex(teardown, rf"remove_variable = {name}\b")
        for name in ("te_lum_mine", "te_lum_gone", "te_lum_rows"):
            with self.subTest(list=name):
                self.assertIn(f"clear_variable_list = {name}", teardown)

    def test_the_money_and_the_soft_power_are_paid_on_acceptance_only(self):
        self.assertNotRegex(block(EFFECTS, "te_lum_offer"), r"add_treasury|ch_soft_power subtract")
        answer = block(EFFECTS, "te_lum_offer_answer")
        accepted = answer[answer.index("limit = { has_variable = te_lum_yes }"):answer.index("name = te_lum_no target")]
        self.assertIn("add_treasury", accepted)
        self.assertIn("name = ch_soft_power subtract = te_lum_chair_soft", accepted)
        self.assertEqual(answer.count("add_treasury"), 1)


class TextTest(unittest.TestCase):
    def test_every_job_has_a_word_and_a_kind(self):
        jobs = {int(n) for n in re.findall(r"name = te_lum_job value = (\d+)", EFFECTS)}
        self.assertEqual(jobs, set(range(1, 7)) | set(range(11, 18)) | {21, 22, 23, 31, 32})
        pioneers = {int(n) for n in re.findall(r"te_lum_pioneer_birth = \{ JOB = (\d+)", EFFECTS)}
        self.assertEqual(pioneers, {32, 33})
        self.assertIn("name = te_lum_job value = 31", block(EFFECTS, "te_lum_explorer"))
        jobs |= pioneers
        custom = script("common/customizable_localization/te_lum_custom_loc.txt")
        for name in ("te_lum_job_word", "te_lum_job_low"):
            self.assertEqual({int(n) for n in re.findall(r"te_lum_job \?= (\d+)", block(custom, name))}, jobs)

    def test_every_chosen_line_exists(self):
        custom = read("common/customizable_localization/te_lum_custom_loc.txt")
        for key in re.findall(r"localization_key = (te_\w+)", custom):
            with self.subTest(key=key):
                self.assertIn(key, LOC)

    def test_every_message_has_its_texts(self):
        messages = re.findall(r"(?m)^(te_lum_\w+) = \{", script("common/messages/te_lum_messages.txt"))
        self.assertEqual(set(messages), set(re.findall(r"post_notification = (\w+)", EFFECTS)))
        for name in messages:
            for part in ("name", "desc", "tooltip"):
                self.assertIn(f"notification_{name}_{part}", LOC)


class PanelTest(unittest.TestCase):
    def test_every_op_is_one_the_view_effect_knows(self):
        ops = {int(n) for n in re.findall(r"AddScope\( 'op', MakeScopeValue\( '\(CFixedPoint\)(\d+)'", GUI)}
        self.assertEqual(ops, {1, 2, 3, 4, 10, 11, 12, 13, 14, 21, 22, 31, 32, 33})

    def test_the_popup_is_mounted_once_and_opened(self):
        self.assertEqual(read("gui/te_popups.gui").count("te_lum_world_popup = {}"), 1)
        self.assertIn("Set('te_popup', 'luminaries')", GUI)
        self.assertIn("HasValue('te_popup', 'luminaries')", GUI)


if __name__ == "__main__":
    unittest.main()
