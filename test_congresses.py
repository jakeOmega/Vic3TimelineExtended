"""Congresses and the Berlin Conference (docs/systems/mod_systems/congresses.md).

Static checks: the switch ships off and every way in reads it, the meeting knows
nothing of Africa, whatever the conference sets it also clears, each button goes
by the rule the AI goes by, and the window's rows and answers reach the script.

Run: python3 test_congresses.py
"""
import json
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))


def _read(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as handle:
        return re.sub(r"#[^\n\"]*(?=\n|$)", "", handle.read())


def _blocks(text):
    return {
        match.group(1): text[match.end():text.index("\n}", match.end())]
        for match in re.finditer(r"^([\w.]+) = \{", text, re.M)
    }


TRIGGERS = _blocks(_read("common", "scripted_triggers", "te_congress_triggers.txt"))
EFFECTS = _blocks(_read("common", "scripted_effects", "te_congress_effects.txt"))
ON_ACTIONS = _blocks(_read("common", "on_actions", "te_congress_on_actions.txt"))
SGUIS = _blocks(_read("common", "scripted_guis", "te_congress_sguis.txt"))
EVENTS = _blocks(_read("events", "berlin_conference_events.txt"))
MODIFIERS = _blocks(_read("common", "static_modifiers", "te_congress_modifiers.txt"))
MESSAGES = _blocks(_read("common", "messages", "te_congress_messages.txt"))
VALUES_TEXT = _read("common", "script_values", "te_congress_values.txt")
WINDOW = _read("gui", "te_berlin_conference.gui")
ALL_EFFECTS = "\n".join(EFFECTS.values())

# What outlives the conference: that it has met, the pause after a year too thin to
# meet about, the once-a-game read of the map, and what the week-on check compares.
STAYS = {"te_bc_held", "te_bc_rest", "te_bc_read_once", "te_bc_chk_young_r", "te_bc_chk_young_c",
         "te_bc_chk_old_r", "te_bc_chk_old_c"}
# On a matter, a script container te_bc_clear destroys; on a state or a new country only while the land
# is handed over, removed in the effect that sets it.
WITH_THE_MATTER = re.compile(r"te_bc_m_\w*|te_bc_from|te_cong_(|a|b|ca|cb|win|objector|case_open|neutral|lean|ruling|"
                             r"said|out|to_neutral|bids|keep|press|refused)")
IN_HAND = {"te_bc_map_running", "te_bc_go", "te_bc_cede", "te_bc_price", "te_bc_founded", "te_bc_pr_said"}


class TestSwitch(unittest.TestCase):
    def test_ships_off(self):
        self.assertEqual(TRIGGERS["te_bc_on"].split(), ["always", "=", "no"])

    def test_the_month_reads_the_switch_first(self):
        self.assertRegex(ON_ACTIONS["te_bc_month_on_action"], r"trigger = \{\s*te_bc_on = yes")

    def test_every_way_in_reads_it(self):
        for name, body in SGUIS.items():
            self.assertRegex(body, r"is_shown = \{\s*te_bc_on = yes", name)
        self.assertIn("te_bc_on = yes", EVENTS["berlin_conference.90"])
        self.assertIn("te_bc_on = yes", _blocks(_read("common", "alert_types", "te_system_alerts.txt"))
                      ["te_bc_claims_unspent"])
        self.assertIn("te_bc_on = yes", _blocks(VALUES_TEXT)["te_bc_v_phase"])

    def test_it_is_taken_down_when_switched_off(self):
        self.assertTrue(any("te_bc_on = no" in body and "te_bc_clear = yes" in body for body in ON_ACTIONS.values()))

    def test_it_meets_once(self):
        self.assertIn("NOT = { has_global_variable = te_bc_held }", TRIGGERS["te_bc_ripe"])
        self.assertIn("set_global_variable = te_bc_held", EFFECTS["te_bc_convene"])


class TestSavedScopes(unittest.TestCase):
    """A temporary scope named as a lasting one is refused: the limit reads the old one and logs
    a line a frame in the window (the owner's game, 2027-01-02)."""

    def test_a_trigger_saves_under_a_name_of_its_own(self):
        lasting = set(re.findall(r"[^_]save_scope_as = (\w+)", ALL_EFFECTS))
        passed = set(re.findall(r"AddScope\( '(\w+)'", WINDOW))
        for name, body in TRIGGERS.items():
            for saved in re.findall(r"save_temporary_scope_as = (\w+)", body):
                self.assertNotIn(saved, lasting | passed, name)

    def test_a_limit_s_matter_follows_a_clear(self):
        saves = re.compile(r"(save_temporary_scope_as|(?<!_temporary)(?<!temporary_)save_scope_as|clear_saved_scope)"
                           r" = te_bc_m\b")
        seen = 0
        for name, body in EFFECTS.items():
            last = None
            for match in saves.finditer(body):
                if match.group(1) == "save_temporary_scope_as":
                    seen += 1
                    self.assertEqual(last, "clear_saved_scope", name)
                else:
                    last = match.group(1)
        self.assertEqual(seen, 5)


class TestMeeting(unittest.TestCase):
    def test_it_knows_nothing_of_africa(self):
        for source in (EFFECTS, TRIGGERS):
            for name, body in source.items():
                if name.startswith("te_cong_"):
                    code = re.sub(r'"[^"]*"', "", body)
                    self.assertNotRegex(code, r"te_bc_|saharan", name)


class TestClearing(unittest.TestCase):
    def test_all_it_sets_is_cleared(self):
        cleared = EFFECTS["te_bc_clear"] + EFFECTS["te_bc_forget"] + EFFECTS["te_bc_pr_forget"] + EFFECTS["te_bc_map_forget"]
        self.assertIn("destroy_container = yes", cleared)
        for kind in ("variable", "global_variable"):
            names = set(re.findall(r"\bset_%s = (?:\{ name = )?(\w+)" % kind, ALL_EFFECTS)) - STAYS
            self.assertTrue(names)
            for name in names:
                if name.startswith("te_bc_chk_") or WITH_THE_MATTER.fullmatch(name):
                    continue
                where = ALL_EFFECTS if name in IN_HAND else cleared
                self.assertRegex(where, r"\bremove_%s = %s\b" % (kind, name))
            for name in re.findall(r"\badd_to_%s_list = \{ name = (\w+)" % kind, ALL_EFFECTS):
                if not WITH_THE_MATTER.fullmatch(name):
                    self.assertRegex(cleared, r"\bclear_%s_list = %s\b" % (kind, name))

    def test_picks_take_one(self):
        for body in EFFECTS.values():
            for match in re.finditer(r"ordered_\w+ = \{", body):
                head = body[match.end():body.index("max =", match.end()) + 8]
                self.assertEqual(head.count("ordered_"), 0)


class TestFigures(unittest.TestCase):
    def test_every_figure_named_exists(self):
        defined = set(re.findall(r"^(te_\w+) = ", VALUES_TEXT, re.M)) | set(TRIGGERS) | set(EFFECTS) | set(ON_ACTIONS)
        logged = re.findall(r"ScriptValue\('(te_\w+)'\)", ALL_EFFECTS + WINDOW)
        self.assertTrue(logged)
        self.assertEqual([name for name in logged if name not in defined], [])

    def test_texts_give_the_figures_the_script_uses(self):
        loc = {}
        folder = os.path.join(REPO, "localization", "english")
        for name in os.listdir(folder):
            if name.endswith(".yml"):
                with open(os.path.join(folder, name), encoding="utf-8-sig") as handle:
                    loc.update(re.findall(r'^ ((?:te_bc_|berlin_)[\w.]+):0 "(.*)"', handle.read(), re.M))

        def figure(name):
            return re.search(r"^%s = (-?[\d.]+)" % name, VALUES_TEXT, re.M).group(1).lstrip("-")

        for key, names in {
            "te_bc_walk_tt": ("te_cong_walk_relations",),
            "te_bc_object_tt": ("te_cong_object_relations",),
            "te_bc_press_tt": ("te_cong_press_points",),
            "te_bc_rule_1_row": ("te_cong_rule_for", "te_cong_rule_against"),
            "te_bc_rule_3_row": ("te_cong_rule_neutral", "te_cong_rule_both"),
            "te_bc_led_share_tt": ("te_bc_sign_min",),
            "te_bc_sum_lines": ("te_bc_worth_gain", "te_bc_worth_cede", "te_bc_worth_corner", "te_bc_worth_region",
                                "te_bc_worth_lost", "te_cong_sum_stay"),
            "berlin_conference.3.b.tt": ("te_cong_walk_relations",),
        }.items():
            for name in names:
                self.assertRegex(loc[key], r"[+\-v ]%s%%?#!" % re.escape(figure(name)), (key, name))
        for key in ("te_bc_cell_host_tt", "berlin_conference.1.a.tt"):
            for modifier in ("te_bc_host_modifier", "te_bc_failed_modifier"):
                amount = re.search(r"country_prestige_add = -?(\d+)", MODIFIERS[modifier]).group(1)
                self.assertIn("#v %s#!" % amount, loc[key])


class TestFreeState(unittest.TestCase):
    def test_no_scripted_effect_names_a_country_type_while_creating(self):
        """Scripted effects load before the country types: "Failed to read key reference: colonial" (2027-01-01)."""
        folder = os.path.join(REPO, "common", "scripted_effects")
        for name in os.listdir(folder):
            self.assertNotRegex(_read(folder, name), r"(?m)^\s*country_type\s*=", name)
        self.assertRegex(EFFECTS["te_bc_free_state"], r"on_created = \{\s*set_country_type = colonial")


class TestReach(unittest.TestCase):
    def test_no_script_value_walks_a_geographic_region(self):
        """There the iterator gives nothing, without a word: every seat read "regions 0" (test game, 2027-01-02)."""
        folder = os.path.join(REPO, "common", "script_values")
        for name in os.listdir(folder):
            self.assertNotRegex(_read(folder, name), r"(?:every|ordered|random)_state_region_in_\w+\s*=", name)

    def test_the_stake_and_the_land_are_counted_by_an_effect(self):
        self.assertRegex(EFFECTS["te_bc_call"], r"te_bc_in_regions = \{ COUNT = 1 \} \}\s*te_bc_read_reach = yes")
        for name in ("te_cong_stake", "te_bc_all"):
            self.assertRegex(EFFECTS["te_bc_read_reach"], r"change_variable = \{ name = %s add" % name)


class TestAfterTheAct(unittest.TestCase):
    """The owner's rules of 2027-01-02, after the first test game."""

    def test_it_waits_for_era_4(self):
        with open(os.path.join(REPO, "vanilla_parsed", "common", "technologies.json"), encoding="utf-8") as handle:
            technologies = json.load(handle)
        technologies = technologies.get("data", technologies)
        era_4 = {name for name, entry in technologies.items() if entry[1].get("era") == ["=", "era_4"]}
        self.assertIn("malaria_prevention", era_4)
        self.assertEqual(set(re.findall(r"has_technology_researched = (\w+)", TRIGGERS["te_bc_era_4"])), era_4)
        self.assertRegex(TRIGGERS["te_bc_ripe"],
                         r"te_bc_era_4 = yes\s+te_cong_sovereign = yes\s+te_bc_colonizes = yes")

    def test_only_the_two_colonial_laws_give_claims(self):
        self.assertEqual(re.findall(r"law_type:(\w+)", TRIGGERS["te_bc_colonizes"]),
                         ["law_colonial_resettlement", "law_colonial_exploitation"])
        self.assertIn("te_bc_colonizes = yes", TRIGGERS["te_bc_can_object"])

    def test_an_unsettled_region_lapses_early(self):
        self.assertIn("te_bc_unsettled = yes", EFFECTS["te_bc_after_month"])
        months = {name: int(re.search(r"^%s = (\d+)" % name, VALUES_TEXT, re.M).group(1))
                  for name in ("te_bc_settle_months", "te_bc_reserve_months")}
        self.assertEqual(months, {"te_bc_settle_months": 36, "te_bc_reserve_months": 120})

    def test_a_region_once_settled_does_not_lapse_early(self):
        self.assertIn("NOT = { has_variable = te_bc_m_settled }", TRIGGERS["te_bc_unsettled"])
        self.assertRegex(EFFECTS["te_bc_read_land"], r"te_bc_no_land = no\s+\}\s+set_variable = te_bc_m_settled")

    def test_a_colony_that_changes_hands_loses_the_speed(self):
        for modifier in ("te_bc_reserved_modifier", "te_bc_malaria_modifier"):
            self.assertRegex(EFFECTS["te_bc_speed"],
                             r"has_modifier = %s\s+NOT = \{ te_bc_of = \{ POWER = scope:te_bc_out \} \}\s+\}\s+remove_modifier = %s"
                             % (modifier, modifier))

    def test_the_text_gives_the_speed(self):
        speed = float(re.search(r"state_colony_growth_speed_mult = ([\d.]+)", MODIFIERS["te_bc_reserved_modifier"]).group(1))
        self.assertIn("#P %d%%#!" % (speed * 100), _read("localization", "english", "te_miscellaneous_l_english.yml"))

    def test_the_ten_years_outlast_lapsed_regions(self):
        self.assertRegex(EFFECTS["te_bc_after_month"], r"NOT = \{ has_global_variable = te_bc_left \}")


class TestProtection(unittest.TestCase):
    """Offers of protection to the African states (owner, 2027-01-02)."""

    def test_a_region_of_independent_states_is_open_too(self):
        self.assertIn("te_bc_free_land >= {", EFFECTS["te_bc_read_region"])

    def test_the_player_and_the_ai_go_by_one_rule(self):
        for button, rule in {"te_bc_offer_sgui": "te_bc_pr_can_offer", "te_bc_force_sgui": "te_bc_pr_can_press"}.items():
            self.assertIn("%s = yes" % rule, SGUIS[button])
            self.assertIn("%s = yes" % rule, EFFECTS["te_bc_pr_ai"])

    def test_a_players_state_answers_for_itself(self):
        self.assertRegex(EFFECTS["te_bc_pr_offer"], r"is_player = yes \} \}\s+scope:te_bc_ps = \{\s+set_variable = "
                                                    r"\{ name = te_bc_pr_asked[^}]*\}\s+trigger_event = \{ id = "
                                                    r"berlin_conference\.8 ")

    def test_signatories_stay_out(self):
        rule = _blocks(_read("common", "scripted_rules", "00_scripted_rules.txt"))["can_join_side_in_diplomatic_play"]
        self.assertIn("te_bc_pr_stays_out = no", rule)

    def test_the_texts_give_the_figures(self):
        figure = lambda name: re.search(r"^%s = (-?\d+)" % name, VALUES_TEXT, re.M).group(1).lstrip("-")
        misc = _read("localization", "english", "te_miscellaneous_l_english.yml")
        offer = re.search(r"^ te_bc_pr_offer_tt:0 .*$", misc, re.M).group(0)
        for name in ("te_bc_pr_yes_relations", "te_bc_pr_no_relations", "te_bc_pr_wait_months"):
            self.assertIn("#v %s#!" % figure(name), offer, name)
        self.assertIn("#v %s#!" % figure("te_bc_pr_influence"),
                      re.search(r"^ te_bc_pr_influence_tt:0 .*$", misc, re.M).group(0))


class TestMap(unittest.TestCase):
    """The Map Room's map (122; owner, 2027-01-02)."""

    def test_every_mark_goes_with_the_conference(self):
        marks = set(re.findall(r"set_variable = \{ name = (te_bc_map_\w+)", ALL_EFFECTS))
        gone = EFFECTS["te_bc_map_forget"] + EFFECTS["te_bc_clear"]
        for mark in marks:
            self.assertRegex(gone, r"remove_variable = %s\b" % mark)
        self.assertIn("te_bc_map_forget = yes", EFFECTS["te_bc_clear"])
        self.assertIn("remove_global_variable = te_bc_map_last", EFFECTS["te_bc_clear"])

    def test_it_follows_every_change(self):
        for name in ("te_bc_settle", "te_bc_enact", "te_bc_after_month"):
            self.assertIn("te_bc_map_if_picked = yes", EFFECTS[name], name)
        # before the end of it all, which takes the marks off
        month = EFFECTS["te_bc_after_month"]
        self.assertLess(month.index("te_bc_map_if_picked"), month.index("te_bc_clear = yes"))

    def test_the_paint_knows_every_kind_and_color(self):
        room = _read("common", "journal_entries", "te_journal_maps.txt")
        kinds = {int(k) for k in re.findall(r"name = te_bc_map_k value = (\d)", ALL_EFFECTS)}
        self.assertEqual(kinds, {int(k) for k in re.findall(r"custom|te_jmap_bc_kind = \{ K = (\d) \}", room) if k})
        for call, times in (("color", 2), ("rival", 1)):
            for n in range(1, 13):
                self.assertEqual(room.count("te_jmap_bc_%s = { N = %d }" % (call, n)), times)
            self.assertEqual(room.count("te_jmap_bc_%s = { N = 13 }" % call), 1)

    def test_the_windows_button_opens_it_and_closes_the_window_last(self):
        widgets = _read("gui", "te_map_widgets.gui")
        body = widgets[widgets.index("type te_jmap_bc_map_button"):]
        clicks = re.findall(r'onclick = "\[(.*?)\]"\n', body)[:5]
        self.assertIn("te_jmap_pick_berlin_conference_sgui", clicks[2])
        self.assertIn("OpenJournalEntryPanel", clicks[3])
        self.assertEqual(clicks[4], "GetVariableSystem.Clear('te_popup')")
        self.assertIn("te_jmap_bc_map_button = {}", WINDOW)


class TestWiring(unittest.TestCase):
    def test_every_event_is_fired_and_every_notice_posted(self):
        for name in EVENTS:
            if name != "berlin_conference.90":
                self.assertIn("id = %s" % name, ALL_EFFECTS)
        for name in MESSAGES:
            self.assertIn("post_notification = %s" % name, ALL_EFFECTS)

    def test_every_modifier_ends(self):
        for name in MODIFIERS:
            self.assertTrue(re.search(r"name = %s days = \d+" % name, ALL_EFFECTS)
                            or "remove_modifier = %s" % name in EFFECTS["te_bc_clear"] + EFFECTS["te_bc_speed_off"], name)
        self.assertIn("te_bc_speed_off = yes", EFFECTS["te_bc_clear"])

    def test_the_window_uses_every_button(self):
        used = set(re.findall(r"GetScriptedGui\('(\w+)'\)", WINDOW))
        self.assertEqual(used, set(SGUIS))

    def test_a_players_change_is_worked_out_at_once(self):
        for name, body in SGUIS.items():
            if name not in ("te_bc_select_sgui", "te_bc_answer_sgui", "te_bc_offer_sgui", "te_bc_force_sgui"):
                self.assertIn("te_bc_settle = yes", body, name)

    def test_the_windows_lists_are_ones_the_script_fills(self):
        for name in set(re.findall(r"GetPlayer\.MakeScope\.GetList\('(\w+)'\)", WINDOW)):
            self.assertIn("add_to_variable_list = { name = %s " % name, ALL_EFFECTS)


if __name__ == "__main__":
    unittest.main()
