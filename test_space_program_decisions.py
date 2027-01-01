"""The decisions that found and advance the Space Program, and establish the
Strategic Reserve (common/decisions/extra_decisions.txt).

Each "Begin the X" mission decision switches the Space Program to one
production method. Its technology, the programme bools it reads and the
milestones it waits for are copies of facts held in extra_pms.txt and
je_space_race.txt, and the AI's bill estimate copies each method's Launch
Capacity input. A change on either side would leave a decision offering the
wrong mission, or weighing the wrong bill, with no error from the engine.
These tests hold the copies to their sources.
"""

import re
import unittest
from pathlib import Path

from test_nuclear_deterrence import block, loc_keys, loc_value, read, strip_comments

ROOT = Path(__file__).resolve().parent
DECISIONS = ROOT / "common/decisions/extra_decisions.txt"
PMS = ROOT / "common/production_methods/extra_pms.txt"
PMGS = ROOT / "common/production_method_groups/extra_pm_groups.txt"
JES = ROOT / "common/journal_entries/je_space_race.txt"
VALUES = ROOT / "common/script_values/space_race_values.txt"
HUB = ROOT / "common/buildings/07_zz_te_strategic_reserve.txt"
BUILDINGS = ROOT / "common/buildings/extra_buildings.txt"
TRIGGERS = ROOT / "common/scripted_triggers/space_race_triggers.txt"
ON_ACTIONS = ROOT / "common/on_actions/extra_on_actions.txt"

# decision -> (production method it activates, the method it builds on).
# The base is the mission the programme must run for the decision to show
# (its bool held, the target's not): the one below on the Earth Orbit ->
# Moon -> Mars ladder; the Moon for Solar Colonization, which follows the
# Moon or the Mars Mission since colonization opens on the Moon Landing
# (lunar colonization design § 4); and Mars for Deep Space Exploration and
# the Interstellar Mission, which may follow any mission from Mars up (see
# the header comment in extra_decisions.txt).
MISSIONS = {
    "te_decision_space_mission_moon": ("pm_moon_mission", "pm_earth_orbit"),
    "te_decision_space_mission_mars": ("pm_mars_mission", "pm_moon_mission"),
    "te_decision_space_mission_solar": ("pm_solar_colonization", "pm_moon_mission"),
    "te_decision_space_mission_deep_space": ("pm_deep_space_exploration", "pm_mars_mission"),
    "te_decision_space_mission_interstellar": ("pm_interstellar_mission", "pm_mars_mission"),
}
LADDER = ["pm_earth_orbit", "pm_moon_mission", "pm_mars_mission",
          "pm_solar_colonization", "pm_deep_space_exploration", "pm_interstellar_mission"]
UNITS_VALUE = {
    "pm_earth_orbit": "sr_mission_units_earth_orbit",
    "pm_moon_mission": "sr_mission_units_moon",
    "pm_mars_mission": "sr_mission_units_mars",
    "pm_solar_colonization": "sr_mission_units_solar",
    "pm_deep_space_exploration": "sr_mission_units_deep_space",
    "pm_interstellar_mission": "sr_mission_units_interstellar",
}
# The milestones on the owner's rule "the milestones the current mission
# serves are complete", for the decisions that follow it. Solar Colonization
# left it with the Moon Base (2026-10-29): it waits for the Moon Landing
# alone, not for the Deep-Space Probe the Moon Mission also serves, nor for
# the Mars Landing, which gates each world beyond the Moon instead
# (lunar colonization design § 4).
OWNER_RULE = ("te_decision_space_mission_moon", "te_decision_space_mission_mars")


def bool_of(pm):
    return f"country_sr_{pm[len('pm_'):]}_program_bool"


def positive_completions(text):
    """`has_variable = sr_completed_X` outside a NOT."""
    text = re.sub(r"NOT\s*=\s*\{\s*has_variable\s*=\s*sr_completed_\w+\s*\}", "", text)
    return set(re.findall(r"has_variable\s*=\s*sr_completed_(\w+)", text))


class SpaceMissionDecisionsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.decisions = strip_comments(read(DECISIONS))
        cls.pms = strip_comments(read(PMS))
        cls.jes = strip_comments(read(JES))
        cls.values = strip_comments(read(VALUES))
        # milestone -> (completions its `possible` requires, bools it reads)
        cls.milestones = {}
        for name in re.findall(r"^je_space_race_(\w+)\s*=\s*\{", cls.jes, re.M):
            possible = block(block(cls.jes, f"je_space_race_{name}"), "possible")
            bools = set(re.findall(r"modifier:(country_sr_\w+_program_bool)\s*=\s*yes", possible))
            if bools:
                cls.milestones[name] = (positive_completions(possible), bools)

    def closure(self, completions):
        """A completion implies every completion its milestone required."""
        done, todo = set(), list(completions)
        while todo:
            m = todo.pop()
            if m in done:
                continue
            done.add(m)
            todo.extend(self.milestones.get(m, (set(), set()))[0])
        return done

    def served(self, pm):
        """Milestones whose `possible` reads this method's own bool."""
        return {m for m, (_, bools) in self.milestones.items() if bool_of(pm) in bools}

    def test_the_journal_entries_read_every_mission(self):
        for pm in LADDER:
            with self.subTest(pm=pm):
                self.assertTrue(self.served(pm), f"no milestone reads {bool_of(pm)}")

    def test_each_method_carries_every_lower_bool(self):
        # Switching up must never stop a running milestone.
        for i, pm in enumerate(LADDER):
            unscaled = block(block(block(self.pms, pm), "country_modifiers"), "unscaled")
            for lower in LADDER[:i + 1]:
                with self.subTest(pm=pm, lower=lower):
                    self.assertIn(f"{bool_of(lower)} = yes", unscaled)

    def test_decision_activates_its_method(self):
        for name, (pm, _) in MISSIONS.items():
            with self.subTest(decision=name):
                when = block(block(self.decisions, name), "when_taken")
                self.assertRegex(when, r"te_activate_production_method\s*=\s*\{\s*BUILDING\s*=\s*building_space_program")
                self.assertRegex(when, r"\bPM\s*=\s*" + pm + r"\b")

    def test_decision_shows_at_the_methods_technology(self):
        for name, (pm, _) in MISSIONS.items():
            with self.subTest(decision=name):
                techs = re.findall(r"\w+", block(block(self.pms, pm), "unlocking_technologies"))
                self.assertEqual(len(techs), 1)
                shown = block(block(self.decisions, name), "is_shown")
                self.assertIn(f"has_technology_researched = {techs[0]}", shown)

    def test_decision_shows_on_its_base_mission_only(self):
        for name, (pm, base) in MISSIONS.items():
            with self.subTest(decision=name):
                shown = block(block(self.decisions, name), "is_shown")
                self.assertIn("sr_has_space_program = yes", shown)
                self.assertIn(f"modifier:{bool_of(base)} = yes", shown)
                self.assertRegex(shown, r"NOT\s*=\s*\{\s*modifier:" + bool_of(pm) + r"\s*=\s*yes\s*\}")

    def test_mission_needs_the_rank_every_milestone_needs(self):
        for name in MISSIONS:
            with self.subTest(decision=name):
                possible = block(block(self.decisions, name), "possible")
                self.assertRegex(possible, r"text\s*=\s*sr_unlock_rank_tt\s*sr_may_race\s*=\s*yes")

    def test_decision_waits_for_its_milestones_prerequisites(self):
        # Everything the target's milestones need beyond what the target
        # itself serves must be complete, or the switch buys nothing.
        for name, (pm, _) in MISSIONS.items():
            with self.subTest(decision=name):
                served = self.served(pm)
                needed = set().union(*(self.milestones[m][0] for m in served)) - served
                have = positive_completions(block(block(self.decisions, name), "possible"))
                self.assertTrue(needed <= self.closure(have), f"{needed - self.closure(have)} missing")

    def test_owner_rule_current_missions_milestones_complete(self):
        for name in OWNER_RULE:
            pm, base = MISSIONS[name]
            with self.subTest(decision=name):
                have = positive_completions(block(block(self.decisions, name), "possible"))
                self.assertTrue(self.served(base) <= self.closure(have))

    def test_solar_colonization_opens_on_the_moon_landing(self):
        """Lunar colonization design § 4: shown on the Moon or the Mars Mission,
        possible on the Moon Landing, offered while a world is left it reaches."""
        body = block(self.decisions, "te_decision_space_mission_solar")
        shown = block(body, "is_shown")
        self.assertRegex(shown, r"OR\s*=\s*\{\s*modifier:country_sr_moon_mission_program_bool\s*=\s*yes\s*"
                                r"modifier:country_sr_mars_mission_program_bool\s*=\s*yes\s*\}")
        self.assertEqual(positive_completions(block(body, "possible")), {"moon_landing"})
        self.assertIn("text = te_decision_tt_completed_moon_landing", block(body, "possible"))
        # A lunar world, or beyond the Moon after the Mars Landing: stages 1 and 2,
        # or any once a colony beyond the Moon is held. A lunar colony alone (or a
        # treaty's world without our own Mars Landing) reaches no further.
        self.assertRegex(shown, r"OR\s*=\s*\{\s*sr_sites_lunar_open\s*=\s*yes\s*AND\s*=\s*\{\s*"
                                r"sr_colonization_beyond_moon\s*=\s*yes\s*OR\s*=\s*\{\s*"
                                r"sr_has_colony_beyond_moon\s*=\s*yes\s*sr_colonization_inner_open\s*=\s*yes\s*\}\s*\}\s*\}")
        self.assertNotIn("sr_has_space_colony", shown)

    def test_deep_space_counts_colonies_beyond_the_moon(self):
        body = block(self.decisions, "te_decision_space_mission_deep_space")
        shown = block(body, "is_shown")
        self.assertIn("sr_has_colony_beyond_moon = no", shown)
        self.assertNotIn("sr_has_space_colony", shown)
        self.assertEqual(positive_completions(block(body, "possible")), {"mars_landing"})

    def test_no_decision_waits_for_the_retired_moon_base(self):
        self.assertNotIn("sr_completed_moon_base", self.decisions)

    def test_interstellar_waits_for_the_probes_own_prerequisites_only(self):
        have = positive_completions(block(block(self.decisions, "te_decision_space_mission_interstellar"), "possible"))
        self.assertEqual(have, self.milestones["interstellar_probe"][0])

    def test_units_match_the_methods_launch_capacity(self):
        for pm, value in UNITS_VALUE.items():
            with self.subTest(pm=pm):
                pm_units = re.search(r"goods_input_launch_capacity_add\s*=\s*(\d+)", block(self.pms, pm)).group(1)
                sv_units = re.search(r"^" + value + r"\s*=\s*(\d+)", self.values, re.M).group(1)
                self.assertEqual(pm_units, sv_units)

    def test_ai_follows_its_budget_and_races_only_when_it_counts(self):
        # The AI's monthly budget pass sets each AI program's Mission Limit ceiling and climbs it
        # itself (test_ai_space_mission_budget.py); a mission decision only follows the ceiling.
        for name in [*MISSIONS, "te_decision_found_space_program"]:
            with self.subTest(decision=name):
                ai = block(block(self.decisions, name), "ai_chance")
                self.assertIn("sr_ai_should_participate = yes", ai)
        for name in MISSIONS:
            with self.subTest(decision=name):
                self.assertIn("sr_ai_space_budget_in_trouble = no", block(block(self.decisions, name), "ai_chance"))
        # Founding asks the means test the budget pass reverses to pull a program down (trouble
        # included; test_ai_space_mission_budget.py runs it).
        found = block(block(self.decisions, "te_decision_found_space_program"), "ai_chance")
        self.assertRegex(found, r"net_fixed_income > sr_mission_bill_earth_orbit")
        self.assertIn("sr_ai_may_found_space_program = yes", found)
        for name in MISSIONS:
            with self.subTest(decision=name):
                ai = block(block(self.decisions, name), "ai_chance")
                self.assertIn(f"sr_ai_mission_ceiling_allows_{name.rsplit('space_mission_', 1)[1]} = yes", ai)

    def test_pm_group_is_most_productive(self):
        pmg = block(strip_comments(read(PMGS)), "REPLACE_OR_CREATE:pmg_base_building_space_program")
        self.assertIn("ai_selection = most_productive", pmg)

    def test_found_builds_in_our_capital(self):
        # Owner, 2026-11-03: the capital, for every country; it was the market
        # capital of a market we led, which a customs-union member never had.
        body = block(self.decisions, "te_decision_found_space_program")
        possible = block(body, "possible")
        self.assertIn("has_technology_researched = guided_missiles", possible)
        self.assertNotIn("market_capital", possible)
        when = block(body, "when_taken")
        self.assertNotIn("market_capital", when)
        self.assertRegex(when, r"capital\s*=\s*\{\s*te_mark_script_pm_switch\s*=\s*yes\s*create_building")
        self.assertEqual(when.count("building = building_space_program"), 1)
        self.assertRegex(when, r"activate_production_methods\s*=\s*\{\s*pm_earth_orbit\s*\}")
        building = block(strip_comments(read(BUILDINGS)), "REPLACE_OR_CREATE:building_space_program")
        self.assertIn("sr_space_program_site = yes", block(building, "possible"))
        self.assertIn("guided_missiles", block(building, "unlocking_technologies"))

    def test_founding_clears_the_marks_of_the_program_it_replaces(self):
        when = block(block(self.decisions, "te_decision_found_space_program"), "when_taken")
        for mark in ("sr_ai_mission_built_seen", "sr_ai_mission_none_seen"):
            self.assertIn(f"remove_variable = {mark}", when)

    def test_only_a_player_closes_it_and_nobody_demolishes_it(self):
        # The engine's AI demolished its programs and the decision founded new ones (2026-12-20).
        building = block(strip_comments(read(BUILDINGS)), "REPLACE_OR_CREATE:building_space_program")
        self.assertRegex(building, r"downsizeable\s*=\s*no")
        body = block(self.decisions, "te_decision_close_space_program")
        self.assertIn("is_ai = no", block(body, "is_shown"))
        self.assertIn("remove_building = building_space_program", block(body, "when_taken"))
        self.assertEqual(block(body, "ai_chance").split(), ["value", "=", "0"])

    def test_the_site_is_the_capital(self):
        site = block(strip_comments(read(TRIGGERS)), "sr_space_program_site")
        self.assertEqual(site.split(), ["owner.capital", "?=", "THIS"])

    def test_both_removal_sweeps_spare_the_capital(self):
        on_actions = strip_comments(read(ON_ACTIONS))
        for name in ("te_on_state_owner_change", "remove_invalid_buildings"):
            with self.subTest(on_action=name):
                body = block(on_actions, name)
                self.assertRegex(
                    body,
                    r"exists = owner\.capital\s*NOT = \{ sr_space_program_site = yes \}[\s\S]*?"
                    r"remove_building = building_space_program",
                )
                self.assertNotIn("owner.market_capital = THIS", body)


class StrategicReserveDecisionTest(unittest.TestCase):
    def test_hub_is_placed_under_the_relocation_guard(self):
        body = block(strip_comments(read(DECISIONS)), "te_decision_establish_strategic_reserve")
        shown = block(body, "is_shown")
        self.assertIn("has_technology_researched = logistics", shown)
        # Rebels mid-war found no reserve: their zero stock would beat the
        # loser's in the variable merge if they won.
        self.assertIn("is_revolutionary = no", shown)
        self.assertRegex(shown, r"NOT\s*=\s*\{\s*any_scope_building\s*=\s*\{\s*is_building_type\s*=\s*building_strategic_reserve_hub")
        self.assertIn("exists = capital", block(body, "possible"))
        when = block(body, "when_taken")
        raise_at = when.index("set_variable = { name = st_res_hub_relocating value = 1 }")
        create_at = when.index("building = building_strategic_reserve_hub")
        remove_at = when.index("remove_variable = st_res_hub_relocating")
        self.assertLess(raise_at, create_at)
        self.assertLess(create_at, remove_at)
        self.assertRegex(when, r"capital\s*=\s*\{\s*create_building")
        # The hub's one-per-country guard accepts the guard variable.
        hub_possible = block(block(strip_comments(read(HUB)), "building_strategic_reserve_hub"), "possible")
        self.assertIn("owner = { has_variable = st_res_hub_relocating }", hub_possible)

    def test_ai_mirrors_the_hubs_ai_value(self):
        """Rank first, then the founding tier, in both the decision and the hub (strategic_reserve_system.md §7)."""
        def flat(text):
            return " ".join(text.split())
        ai = flat(block(block(strip_comments(read(DECISIONS)), "te_decision_establish_strategic_reserve"),
                        "ai_chance"))
        self.assertEqual(ai, "value = 0 "
                             "if = { limit = { is_great_or_major_power = yes } add = 50 "
                             "if = { limit = { is_at_war = no } add = 50 } } "
                             "if = { limit = { st_res_ai_hub_gdp_tier = yes } add = 100 }")
        hub = flat(block(block(strip_comments(read(HUB)), "building_strategic_reserve_hub"), "ai_value"))
        self.assertEqual(hub, "value = 0 "
                              "if = { limit = { owner = { is_great_or_major_power = yes } } add = 1000 "
                              "if = { limit = { owner = { is_at_war = no } } add = 1000 } } "
                              "if = { limit = { owner = { st_res_ai_hub_gdp_tier = yes } } add = 10000 }")

    def test_a_minor_in_another_market_needs_the_higher_bar(self):
        """The tier is the old GDP test and more, so no country scores higher than before (2026-11-12, for speed)."""
        triggers = strip_comments(read(ROOT / "common/scripted_triggers/st_res_triggers.txt"))
        tier = " ".join(block(triggers, "st_res_ai_hub_gdp_tier").split())
        self.assertEqual(tier, "gdp > st_res_ai_hub_min_gdp "
                               "OR = { is_great_or_major_power = yes gw_is_market_leader = yes "
                               "gdp > st_res_ai_minor_hub_min_gdp }")
        values = strip_comments(read(ROOT / "common/script_values/st_res_script_values.txt"))
        bars = {name: int(n) for name, n in re.findall(r"^(st_res_ai_(?:minor_)?hub_min_gdp) = (\d+)$", values, re.M)}
        self.assertEqual(bars, {"st_res_ai_hub_min_gdp": 10_000_000, "st_res_ai_minor_hub_min_gdp": 100_000_000})
        # The market-leader test the tier leans on (global_warming_triggers.txt).
        leader = " ".join(block(strip_comments(read(ROOT / "common/scripted_triggers/global_warming_triggers.txt")),
                                "gw_is_market_leader").split())
        self.assertEqual(leader, "exists = market_capital.owner market_capital.owner = THIS")
        # Players are untouched: only the AI's weights read the tier.
        body = strip_comments(read(DECISIONS))
        decision = block(body, "te_decision_establish_strategic_reserve")
        for gate in ("is_shown", "possible"):
            with self.subTest(gate=gate):
                self.assertNotIn("st_res_ai_hub_gdp_tier", block(decision, gate))
                self.assertNotIn("is_ai", block(decision, gate))
        # Each founding logs the class it held, which the play-test counts. The order and limits matter:
        # zero_weight must be exactly an AI whose ai_chance reads 0 (not a major, not in the tier).
        log = " ".join(block(block(decision, "when_taken"), "hidden_effect").split())
        line = 'debug_log = "TE_ST_RES: founded class={} country=[THIS.GetCountry.GetTagName] ' \
               'date=[TimeKeeper.GetCurrentDate.GetString]"'
        self.assertEqual(log, " ".join([
            "if = { limit = { is_great_or_major_power = yes }", line.format("major"), "}",
            "else_if = { limit = { st_res_ai_hub_gdp_tier = yes gw_is_market_leader = yes }",
            line.format("leader"), "}",
            "else_if = { limit = { st_res_ai_hub_gdp_tier = yes }", line.format("minor"), "}",
            "else_if = { limit = { is_ai = no }", line.format("player"), "}",
            "else = {", line.format("zero_weight"), "}",
        ]))


class LocalizationTest(unittest.TestCase):
    def test_every_decision_and_tooltip_has_loc(self):
        text = strip_comments(read(DECISIONS))
        keys = loc_keys()
        names = re.findall(r"^(te_decision_\w+)\s*=\s*\{", text, re.M)
        # Establish a Strategic Reserve, the six space decisions, Resume Solar
        # Colonization (lunar colonization 2b), Restructure the Public Debt (#800) and Close the Space Program.
        self.assertEqual(len(names), 10)
        for name in names:
            for key in (name, f"{name}_desc"):
                with self.subTest(key=key):
                    self.assertIn(key, keys)
        for key in set(re.findall(r"text\s*=\s*(te_decision_tt_\w+)", text)):
            with self.subTest(key=key):
                self.assertIn(key, keys)

    def test_tooltip_bills_match_the_units(self):
        # The "When taken" lines print each mission's weekly Launch Capacity;
        # they are copies of sr_mission_units_*, which the methods pin.
        values = strip_comments(read(VALUES))
        tooltips = {
            "te_decision_tt_create_space_program": "sr_mission_units_earth_orbit",
            "te_decision_tt_begin_moon_mission": "sr_mission_units_moon",
            "te_decision_tt_begin_mars_mission": "sr_mission_units_mars",
            "te_decision_tt_begin_solar_mission": "sr_mission_units_solar",
            "te_decision_tt_begin_deep_space_mission": "sr_mission_units_deep_space",
            "te_decision_tt_begin_interstellar_mission": "sr_mission_units_interstellar",
        }
        units = {}
        for key, value in tooltips.items():
            with self.subTest(key=key):
                shown = re.search(r"buys ([\d,]+) \$launch_capacity\$ a week", loc_value(key))
                self.assertIsNotNone(shown, key)
                units[value] = int(re.search(r"^" + value + r"\s*=\s*(\d+)", values, re.M).group(1))
                self.assertEqual(int(shown.group(1).replace(",", "")), units[value])
        # "three times the Launch Capacity" in the Moon Mission's description.
        self.assertIn("three times the $launch_capacity$", loc_value("te_decision_space_mission_moon_desc"))
        self.assertEqual(units["sr_mission_units_moon"], 3 * units["sr_mission_units_earth_orbit"])


def _tree(text):
    """`key op value` triples, nested for blocks, from a comment-free body."""
    tokens = iter(re.findall(r"\{|\}|[<>=!]=|[<>=]|[^\s{}<>=!]+", text))

    def body():
        out = []
        for key in tokens:
            if key == "}":
                return out
            op = next(tokens)
            value = next(tokens)
            out.append((key, op, body() if value == "{" else value))
        return out

    return body()


class DecisionOpensTheEntryTest(unittest.TestCase):
    """Whenever a decision that starts colonizing is offered and taken, Solar
    System Colonization's `possible` holds and its programme may run
    (sr_colonization_by_choice, the running gate's new term): review I1, Begin
    Solar Colonization offered under Races Only past stage 2 with a lunar world
    free, where the entry couldn't open.

    Every leaf test is a free atom, evaluated over every assignment the facts
    below allow; the scripted triggers the gate and the running test add are
    expanded. The decision's own `when_taken` sets what follows it, and with
    the entry already open its programme must run at once (review R1)."""

    SOLAR = "modifier:country_sr_solar_colonization_program_bool = yes"
    DEEP = "modifier:country_sr_deep_space_exploration_program_bool = yes"
    MARKER = "has_variable = sr_colonization_resumed"
    OPEN = "has_journal_entry = je_space_race_solar_colonization"
    ACTIVE = "has_variable = sr_active_solar_colonization"
    DONE = "has_variable = sr_completed_solar_colonization"
    OVER = "has_global_variable = sr_all_colonies_complete"
    LUNAR = "sr_sites_lunar_open = yes"
    LATE = "sr_sites_expansion_open = yes"
    ANY = "sr_any_site_unclaimed = yes"
    # (if this holds, then that does)
    FACTS = (
        (DEEP, SOLAR),  # the deep-space method carries the colonization bool
        (LUNAR, ANY),  # a free lunar world is an unclaimed one
        (LATE, ANY),  # so is one of the solar expansion's
        ("has_variable = sr_completed_mars_landing", "has_variable = sr_completed_moon_landing"),
        ("sr_has_colony_beyond_moon = yes", "sr_has_space_colony = yes"),
        (DONE, OVER),  # a programme finishes only once every world was claimed
    )

    @classmethod
    def setUpClass(cls):
        decisions = strip_comments(read(DECISIONS))
        cls.decisions = {name: block(decisions, name) for name in (
            "te_decision_space_mission_solar", "te_decision_space_mission_deep_space",
            "te_decision_resume_solar_colonization")}
        entry = block(strip_comments(read(JES)), "je_space_race_solar_colonization")
        possible = _tree(block(entry, "possible"))
        branches = possible[0][2]
        assert possible[0][0] == "OR"
        cls.colonizing = [v for k, _, v in branches if k == "AND"][0]
        cls.possible = possible
        triggers = strip_comments(read(ROOT / "common/scripted_triggers/space_race_triggers.txt"))
        cls.expand = {name: _tree(block(triggers, name)) for name in (
            "sr_colonization_by_choice", "sr_race_over_moon_free", "sr_solar_colonization_running",
            "sr_solar_colonization_qualified")}
        sites = strip_comments(read(ROOT / "common/scripted_triggers/sr_site_triggers.txt"))
        for name in ("sr_sites_late_open", "sr_sites_late_reach"):
            cls.expand[name] = _tree(block(sites, name))
        cls.resume = strip_comments(read(ROOT / "common/scripted_effects/sr_site_effects.txt"))
        cls.resume = block(cls.resume, "sr_resume_solar_colonization")

    def holds(self, body, state):
        for key, op, value in body:
            if key in ("AND", "custom_tooltip"):
                ok = self.holds([x for x in value if x[0] != "text"], state)
            elif key == "trigger_if":
                limit = [v for k, _, v in value if k == "limit"][0]
                ok = not self.holds(limit, state) or self.holds([x for x in value if x[0] != "limit"], state)
            elif key == "OR":
                ok = any(self.holds([x], state) for x in value if x[0] != "text")
            elif key == "NOT":
                ok = not self.holds(value, state)
            elif key in self.expand and value in ("yes", "no"):
                ok = self.holds(self.expand[key], state) == (value == "yes")
            else:
                atom = f"{key} {op} {value}"
                ok = state.get(atom, False)
            if not ok:
                return False
        return True

    def atoms(self, body, out):
        for key, op, value in body:
            if isinstance(value, list):
                if key in ("AND", "OR", "NOT", "custom_tooltip", "trigger_if", "limit"):
                    self.atoms(value, out)
                continue
            if key == "text":
                continue
            if key in self.expand and value in ("yes", "no"):
                self.atoms(self.expand[key], out)
            else:
                out.add(f"{key} {op} {value}")
        return out

    def check(self, name, takes):
        import itertools
        decision = self.decisions[name]
        shown = _tree(block(decision, "is_shown"))
        possible = _tree(block(decision, "possible"))
        gate = [("sr_colonization_by_choice", "=", "yes")]
        running = [("sr_solar_colonization_running", "=", "yes")]
        atoms = sorted(self.atoms(shown + possible + self.possible + gate + running, set())
                       | {b for _, b in self.FACTS} | {self.OPEN, self.DONE})
        self.assertLessEqual(len(atoms), 22, atoms)
        offered = 0
        for bits in itertools.product((False, True), repeat=len(atoms)):
            state = dict(zip(atoms, bits))
            if any(state.get(a) and not state.get(b) for a, b in self.FACTS):
                continue
            if state.get(self.OPEN) and not state.get(self.DONE) and not state.get(self.ACTIVE):
                continue  # an open entry's immediate set it, unless it had finished
            if not (self.holds(shown, state) and self.holds(possible, state)):
                continue
            offered += 1
            after = dict(state, **takes(state))
            self.assertTrue(self.holds(self.possible + gate, after),
                            f"{name} is offered but the entry can't colonize: "
                            f"{sorted(a for a, v in after.items() if v)}")
            if state.get(self.OPEN):
                # review R1: with the entry already open, the programme runs at once
                self.assertTrue(self.holds(running, after),
                                f"{name} is taken with the entry open but nothing runs: "
                                f"{sorted(a for a, v in after.items() if v)}")
        self.assertGreater(offered, 0, name)

    def resumed(self, s):
        """sr_resume_solar_colonization, as its body reads: the marker, and with
        the entry open the active flag."""
        self.assertTrue(self.resume.split()[:7] == "set_variable = { name = sr_colonization_resumed value".split())
        opened = self.resume[self.resume.index(self.OPEN):]
        self.assertIn("set_variable = { name = sr_active_solar_colonization value = yes }", opened)
        return {self.MARKER: True, self.ACTIVE: s.get(self.ACTIVE) or s.get(self.OPEN)}

    def test_begin_solar_colonization(self):
        when = block(self.decisions["te_decision_space_mission_solar"], "when_taken")
        self.assertRegex(when, r"if = \{\s*limit = \{ sr_race_over_moon_free = yes \}\s*"
                               r"sr_resume_solar_colonization = yes")
        self.check("te_decision_space_mission_solar", lambda s: dict(
            {self.SOLAR: True}, **(self.resumed(s) if s.get(self.OVER) and (s.get(self.LUNAR) or s.get(self.LATE)) else {})))

    def test_begin_deep_space_exploration(self):
        when = block(self.decisions["te_decision_space_mission_deep_space"], "when_taken")
        self.assertRegex(when, r"if = \{\s*limit = \{ sr_race_over_moon_free = yes \}\s*"
                               r"sr_resume_solar_colonization = yes")
        self.check("te_decision_space_mission_deep_space", lambda s: dict(
            {self.DEEP: True, self.SOLAR: True},
            **(self.resumed(s) if s.get(self.OVER) and (s.get(self.LUNAR) or s.get(self.LATE)) else {})))

    def test_resume_solar_colonization(self):
        self.assertIn("sr_resume_solar_colonization = yes",
                      block(self.decisions["te_decision_resume_solar_colonization"], "when_taken"))
        self.check("te_decision_resume_solar_colonization", self.resumed)


if __name__ == "__main__":
    unittest.main()
