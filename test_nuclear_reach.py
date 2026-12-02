"""Reach (2026-10-28 rework spec §7; plan 4a R2-R9, R16).

An armed country without ICBMs keeps a weekly list of the states its
bombers reach, from its own states, its direct subjects' and its basing
hosts', and beside it the list of their owners. One state trigger answers
every "can this state be struck" question: ICBMs reach all, the list reaches
its states, submarines reach coasts. Per state since 2026-11-30 (the owner's
ask): a country next to us, or with one state in our region, was in reach to
its farthest colony."""

import re
import unittest

from test_nuclear_deterrence import (ORDERED_LAUNCH_CRISIS_OPTIONS, ORDERED_LAUNCH_INCIDENT_OPTIONS, ROOT, block,
                                     loc_value, option_body, read, squash, strip_comments)

EFFECTS = ROOT / "common/scripted_effects/nuclear_deterrence_effects.txt"
CRISIS_EFFECTS = ROOT / "common/scripted_effects/nuclear_crisis_effects.txt"
TRIGGERS = ROOT / "common/scripted_triggers/nuclear_deterrence_triggers.txt"
VALUES = ROOT / "common/script_values/nuclear_deterrence_values.txt"
SGUIS = ROOT / "common/scripted_guis/nuclear_deterrence_sguis.txt"
CUSTOM_LOC = ROOT / "common/customizable_localization/nuclear_deterrence_custom_loc.txt"
NUKE = ROOT / "common/diplomatic_actions/nuke.txt"
ARTICLE = ROOT / "common/treaty_articles/125_nuclear_basing.txt"
WEAPON_EVENTS = ROOT / "events/nuclear_weapon_events.txt"
CRISIS_EVENTS = ROOT / "events/nuclear_crisis_events.txt"
INCIDENT_EVENTS = ROOT / "events/nuclear_incident_events.txt"
WIDGET = ROOT / "gui/journal_entry_widgets/nuclear_deterrence_widget.gui"

# What a state picker does with the state it picks when it aims a warhead.
WARHEAD_PAYLOADS = ("nuclear_first_strike = yes", "nuclear_response_strike = yes",
                    "nuclear_response_response_strike = yes", "nd_salvo_aim_here = yes",
                    "save_scope_as = target_state")


def braced(text, start):
    """The body of the block whose `{` is the first one at or after start."""
    i = text.index("{", start) + 1
    depth, j = 1, i
    while depth:
        depth += text[j] == "{"
        depth -= text[j] == "}"
        j += 1
    return text[i:j - 1]


def warhead_pickers(text):
    """Every ordered_/random_scope_state that picks the state a warhead hits."""
    for m in re.finditer(r"\b(?:ordered|random)_scope_state = \{", text):
        body = braced(text, m.start())
        if any(p in body for p in WARHEAD_PAYLOADS):
            yield text.count("\n", 0, m.start()) + 1, body


class TestReachList(unittest.TestCase):

    def setUp(self):
        self.effects = strip_comments(read(EFFECTS))
        self.refresh = squash(block(self.effects, "nd_reach_refresh"))
        # The builders take the list's name ($LIST$, 2026-11-26), so the Map Room's Nuclear Reach map builds the same
        # bomber reach into a list of its own (te_jmap_store_reach); the deterrent's is nd_reach.
        self.reset = squash(block(self.effects, "nd_reach_reset"))
        self.build = squash(block(self.effects, "nd_reach_build"))
        self.add_from = squash(block(self.effects, "nd_reach_add_from"))

    def test_rebuilt_weekly_before_the_planner(self):
        weekly = block(self.effects, "nd_weekly_update")
        self.assertLess(weekly.index("nd_reach_refresh = yes"), weekly.index("nd_plan_refresh = yes"))

    def test_rebuilt_from_scratch_and_cleared_with_icbms(self):
        self.assertIn("if = { limit = { has_variable_list = $LIST$ } clear_variable_list = $LIST$ }", self.reset)
        self.assertIn("if = { limit = { has_variable_list = $LIST$_states } clear_variable_list = $LIST$_states }",
                      self.reset)
        self.assertIn("set_variable = { name = $LIST$_count value = 0 }", self.reset)
        for kind in ("adjacency", "region"):
            self.assertIn(f"set_variable = {{ name = $LIST$_{kind}_added value = 0 }}", self.reset)
        # the deterrent's own list, so the panel's nd_reach_count is still its count
        self.assertIn("nd_reach_reset = { LIST = nd_reach }", self.refresh)
        self.assertIn("nd_is_armed = yes NOT = { nd_fields_icbms = yes }", self.refresh)
        self.assertLess(self.refresh.index("nd_reach_reset = { LIST = nd_reach }"),
                        self.refresh.index("nd_reach_build = { LIST = nd_reach }"))
        self.assertLess(self.refresh.index("nd_fields_icbms"), self.refresh.index("nd_reach_build"))

    def test_from_us_our_subjects_and_our_hosts(self):
        self.assertIn("save_scope_as = nd_reach_self", self.refresh)
        self.assertTrue(self.build.startswith("save_scope_as = nd_reach_self nd_reach_add_from = { LIST = $LIST$ }"),
                        self.build)
        self.assertIn("every_direct_subject = { nd_reach_add_from = { LIST = $LIST$ } }", self.build)
        self.assertIn("has_type = nuclear_basing source_country = scope:nd_reach_self } target_country = {"
                      " nd_reach_add_from = { LIST = $LIST$ } }", self.build)
        # the once-a-game measure of the state form of adjacency, after every base has added its states
        self.assertTrue(self.build.endswith("nd_reach_state_adjacency_self_check = yes"), self.build)

    def test_both_halves_never_ourselves(self):
        for needle in ("nd_base_adjacent_to_country = { TARGET = scope:nd_reach_cand }", "NOT = { THIS = scope:nd_reach_self }",
                       "every_country_strategic_region = { every_scope_state = {",
                       "NOT = { owner = scope:nd_reach_self }", "nd_reach_add = { LIST = $LIST$ KIND = adjacency }",
                       "nd_reach_add = { LIST = $LIST$ KIND = region }"):
            self.assertIn(needle, self.add_from)

    def test_adjacency_is_per_state(self):
        # the owner's ask (2026-11-30): a neighbor's states next to the base, not the neighbor to its farthest
        # colony; the country test stays as the filter, so the walk is of a few neighbors' states
        country = self.add_from.index("scope:nd_reach_base = { nd_base_adjacent_to_country = { TARGET = scope:nd_reach_cand } }")
        state = self.add_from.index("every_scope_state = { limit = { save_temporary_scope_as = nd_reach_cand_state "
                                    "scope:nd_reach_base = { nd_base_adjacent_to_state = { STATE = "
                                    "scope:nd_reach_cand_state } } } save_scope_as = nd_reach_new_state")
        self.assertLess(country, state)
        # the regions' states themselves, not their owners
        self.assertIn("NOT = { owner = scope:nd_reach_self } } save_scope_as = nd_reach_new_state scope:nd_reach_self"
                      " = { nd_reach_add = { LIST = $LIST$ KIND = region } }", self.add_from)
        self.assertNotIn("owner = { save_scope_as = nd_reach_new }", self.add_from)

    def test_added_once_and_counted(self):
        add = squash(block(self.effects, "nd_reach_add"))
        # the state once, counted by the half that added it; its owner once, counted as a country
        self.assertIn("is_target_in_variable_list = { name = $LIST$_states target = scope:nd_reach_new_state }", add)
        self.assertLess(add.index("is_target_in_variable_list"), add.index("add_to_variable_list"))
        self.assertIn("add_to_variable_list = { name = $LIST$_states target = scope:nd_reach_new_state } "
                      "change_variable = { name = $LIST$_$KIND$_added add = 1 }", add)
        self.assertIn("scope:nd_reach_new_state = { owner = { save_scope_as = nd_reach_new } }", add)
        self.assertIn("is_target_in_variable_list = { name = $LIST$ target = scope:nd_reach_new }", add)
        self.assertIn("add_to_variable_list = { name = $LIST$ target = scope:nd_reach_new } "
                      "change_variable = { name = $LIST$_count add = 1 }", add)
        self.assertLess(add.index("name = $LIST$_states target"), add.index("name = $LIST$ target"))
        # No edit of the list while iterating it.
        self.assertNotIn("variable = $LIST$ ", self.refresh + self.build + self.add_from)

    def test_only_the_deterrent_and_the_map_build_a_list(self):
        # the deterrent builds nd_reach, which every strike reads; the Map Room builds te_jmap_rch, which no strike
        # reads, so the map can't change what a strike can hit
        effects = squash(strip_comments("\n".join(read(f) for f in sorted((ROOT / "common/scripted_effects").glob("*.txt")))))
        calls = re.findall(r"nd_reach_(?:reset|build) = \{ LIST = (\w+) \}", effects)
        self.assertEqual(sorted(set(calls)), ["nd_reach", "te_jmap_rch"])
        for folder in ("common/scripted_triggers", "common/scripted_effects", "common/script_values", "events"):
            for f in sorted((ROOT / folder).glob("nuclear*.txt")):
                self.assertNotIn("te_jmap_rch", strip_comments(read(f)), f.name)

    def test_article_hooks_rebuild_the_guest(self):
        article = strip_comments(read(ARTICLE))
        for hook in ("on_entry_into_force", "on_break", "on_withdrawal"):
            body = squash(block(article, hook))
            self.assertRegex(body, r"scope:article_options \??= \{ source_country = \{ trigger_event = \{ id = "
                                   r"nuclear_weapon_events.32 days = 1 \} \} \}", hook)
        # Final review: whether article_options is bound when a treaty ends is
        # unknown, so the end hooks guard it and also name both parties, as
        # the monetary articles do (the rebuild is harmless on a non-guest).
        for hook in ("on_break", "on_withdrawal"):
            body = squash(block(article, hook))
            self.assertIn("scope:article_options ?= {", body, hook)
            for party in ("withdrawing_country", "non_withdrawing_country"):
                self.assertIn(f"scope:{party} ?= {{ trigger_event = {{ id = nuclear_weapon_events.32 days = 1 }} }}",
                              body, hook)
        event = squash(block(strip_comments(read(WEAPON_EVENTS)), "nuclear_weapon_events.32"))
        self.assertIn("hidden = yes", event)
        self.assertIn("nd_reach_refresh = yes", event)


class TestReachTriggers(unittest.TestCase):

    def setUp(self):
        self.triggers = strip_comments(read(TRIGGERS))

    def test_state_in_reach(self):
        body = squash(block(self.triggers, "nd_state_in_reach_of"))
        icbm = body.index("$COUNTRY$ = { nd_fields_icbms = yes }")
        listed = body.index("is_target_in_variable_list = { name = nd_reach_states target = scope:nd_reach_state }")
        coast = body.index("is_coastal = yes")
        self.assertLess(icbm, listed)
        self.assertLess(listed, coast)
        self.assertIn("is_coastal = yes $COUNTRY$ = { nd_fields_missile_submarines = yes }", body)
        self.assertIn("has_variable_list = nd_reach_states", body)
        # the state itself, never its owner, and never our own state by bomber
        self.assertIn("exists = owner NOT = { owner = $COUNTRY$ } save_temporary_scope_as = nd_reach_state", body)
        self.assertNotIn("nd_reach_owner", body)

    def test_reaches_country(self):
        # Equivalent to "any of its states is in reach", without walking them
        # all: the list holds countries, and only the coast is per state.
        body = squash(block(self.triggers, "nd_reaches_country"))
        for needle in ("nd_fields_icbms = yes",
                       "is_target_in_variable_list = { name = nd_reach target = $TARGET$ }",
                       "nd_fields_missile_submarines = yes",
                       "$TARGET$ = { any_scope_state = { is_coastal = yes } }"):
            self.assertIn(needle, body)

    def test_live_adjacency_covers_a_new_war(self):
        # Final review: the list is weekly, so a war begun mid-week would
        # leave its war-goal adjacency out of reach for days, and the struck
        # side unable to answer. Our own adjacency is read live.
        # Per state since 2026-11-30: the state's own adjacency, and a country is reached live only where one of its
        # states is, so nd_reaches_country never passes a country no state picker can aim at.
        self.assertIn("nd_base_adjacent_to_state = { STATE = scope:nd_reach_state }",
                      squash(block(self.triggers, "nd_state_in_reach_of")))
        country = squash(block(self.triggers, "nd_reaches_country"))
        self.assertIn("nd_base_adjacent_to_country = { TARGET = $TARGET$ } OR = { NOT = { nd_state_adjacency_reads = yes }"
                      " AND = { save_temporary_scope_as = nd_rc_self $TARGET$ = { any_scope_state = {"
                      " save_temporary_scope_as = nd_rc_state scope:nd_rc_self = { nd_base_adjacent_to_state = {"
                      " STATE = scope:nd_rc_state } } } } } }", country)
        # the list before the walk: the walk runs only for a country the week's list left out
        self.assertLess(country.index("name = nd_reach target = $TARGET$"), country.index("any_scope_state = {"))

    def test_state_adjacency_and_its_fallback(self):
        # per state, a border or a coast across the sea; unprobed per state, so a switch takes reach back to the
        # owner (the whole country, as before 2026-11-30) if the self-check reads BROKEN
        body = squash(block(self.triggers, "nd_base_adjacent_to_state"))
        self.assertTrue(body.startswith("$STATE$ = { exists = owner owner = { save_temporary_scope_as = nd_bas_owner"
                                        " } }"), body[:120])
        self.assertIn("AND = { nd_state_adjacency_reads = yes OR = { is_adjacent_to_state = $STATE$ AND = {", body)
        self.assertIn("AND = { NOT = { nd_state_adjacency_reads = yes } nd_base_adjacent_to_country = {"
                      " TARGET = scope:nd_bas_owner } }", body)
        self.assertEqual(squash(block(self.triggers, "nd_state_adjacency_reads")), "always = yes")

    def test_military_access_never_extends_reach_in_peace(self):
        # Owner, 2026-12-01: military access made Nuclear Basing worth little. has_strategic_adjacency counts a
        # country bordering a third that grants it access as adjacent to the third's neighbors, so it is read only
        # against a country the base is at war or in a play with (the war goal's reach, which the guide promises);
        # in peace a border or a coast across the sea, is_adjacent_to_*
        def enemy(target, adjacent):
            return (f"OR = {{ has_war_with = {target} is_diplomatic_play_enemy_of = {target} }}"
                    f" has_strategic_adjacency = {adjacent}")
        state = squash(block(self.triggers, "nd_base_adjacent_to_state"))
        self.assertIn("is_adjacent_to_state = $STATE$ AND = { " + enemy("scope:nd_bas_owner", "$STATE$") + " }", state)
        country = squash(block(self.triggers, "nd_base_adjacent_to_country"))
        self.assertEqual("OR = { is_adjacent_to_country = $TARGET$ AND = { " + enemy("$TARGET$", "$TARGET$") + " } }",
                         country)
        for name in ("nd_base_adjacent_to_state", "nd_base_adjacent_to_country"):
            self.assertEqual(squash(block(self.triggers, name)).count("has_strategic_adjacency"), 1, name)
        # every reach read goes through the two: none tests strategic adjacency itself
        effects = strip_comments(read(EFFECTS))
        for name in ("nd_reach_add_from", "nd_reach_build"):
            self.assertNotIn("has_strategic_adjacency", block(effects, name), name)
        for name in ("nd_reaches_country", "nd_state_in_reach_of"):
            self.assertNotIn("has_strategic_adjacency", block(self.triggers, name), name)

    def test_state_adjacency_self_check(self):
        effects = strip_comments(read(EFFECTS))
        body = squash(block(effects, "nd_reach_state_adjacency_self_check"))
        # the click-only marker first: a tooltip walk that reaches a build writes nothing and stops there
        self.assertTrue(body.startswith("set_variable = nd_rsa_running if = { limit = { has_variable = nd_rsa_running }"
                                        " remove_variable = nd_rsa_running if = {"), body[:160])
        self.assertIn("NOT = { has_global_variable = nd_reach_state_adj_check_done } nd_state_adjacency_reads = yes "
                      "any_country = { nd_reach_state_adj_check_pair = yes }", body)
        for verdict in ("TE_SELF_CHECK OK nd_reach_state_adjacency", "TE_SELF_CHECK BROKEN nd_reach_state_adjacency"):
            self.assertIn(verdict, body)
        self.assertEqual(body.count("TE_SELF_CHECK BROKEN nd_reach_state_adjacency"), 2, "none adjacent, or all")
        # the verdict reads is_adjacent_to_state (adjacent=), the peacetime read; strategic= is reported beside it
        self.assertIn("limit = { is_adjacent_to_state = scope:nd_rsa_state } change_variable = { name = nd_rsa_adjacent"
                      " add = 1 }", body)
        self.assertIn("limit = { has_strategic_adjacency = scope:nd_rsa_state } change_variable = { name ="
                      " nd_rsa_strategic add = 1 }", body)
        self.assertIn("is_land_adjacent_to_state = scope:nd_rsa_state", body)
        for var in ("nd_rsa_adjacent", "nd_rsa_strategic", "nd_rsa_border", "nd_rsa_states"):
            self.assertIn(f"remove_variable = {var}", body)
        # a pair that can't pass falsely: a land neighbor at peace, no subject tie, eight states, one on the border
        # and one off it
        pair = squash(block(self.triggers, "nd_reach_state_adj_check_pair"))
        for needle in ("has_strategic_land_adjacency = scope:nd_rsa_cand", "NOT = { has_war_with = scope:nd_rsa_cand }",
                       "NOT = { has_subject_relation_with = scope:nd_rsa_cand }", "any_scope_state = { count >= 8 }",
                       "scope:nd_reach_self = { is_land_adjacent_to_state = scope:nd_rsa_cand_state }",
                       "scope:nd_reach_self = { NOT = { is_land_adjacent_to_state = scope:nd_rsa_cand_state } }"):
            self.assertIn(needle, pair)

    def test_reach_limited(self):
        body = squash(block(self.triggers, "nd_reach_limited"))
        self.assertIn("nd_is_armed = yes", body)
        self.assertIn("NOT = { nd_fields_icbms = yes }", body)


class TestReachReaders(unittest.TestCase):
    """Reach's readers (plan 4a R5-R7): a reach one path ignores isn't one."""

    def setUp(self):
        self.effects = strip_comments(read(EFFECTS))
        self.triggers = strip_comments(read(TRIGGERS))
        self.weapon = strip_comments(read(WEAPON_EVENTS))
        self.crisis = strip_comments(read(CRISIS_EVENTS))
        self.incident = strip_comments(read(INCIDENT_EVENTS))

    def test_every_warhead_picker_reads_reach(self):
        # The dispatchers, the salvo, the .1/.11/.24 answers, Launch on
        # Warning's fire-first and the guarantor's answer: every state a
        # warhead is aimed at is one the attacker reaches.
        found = 0
        for name, text in (("effects", self.effects), ("weapon events", self.weapon), ("crisis events", self.crisis)):
            for line, body in warhead_pickers(text):
                found += 1
                self.assertIn("nd_state_in_reach_of", block(body, "limit"), f"{name}:{line}")
        self.assertGreaterEqual(found, 25)

    def test_strike_actions_read_reach(self):
        nuke = strip_comments(read(NUKE))
        for action in ("nuke_diplo_action", "tactical_nuke_diplo_action"):
            body = block(nuke, action)
            self.assertIn("text = nd_tt_in_reach nd_reaches_country = { TARGET = scope:target_country }",
                          squash(block(body, "possible")), action)
            self.assertIn("nd_state_in_reach_of = { COUNTRY = scope:country }", block(body, "second_state_trigger"),
                          action)

    def test_every_ordered_launch_option_reads_reach(self):
        for text, options in ((self.crisis, ORDERED_LAUNCH_CRISIS_OPTIONS),
                              (self.incident, ORDERED_LAUNCH_INCIDENT_OPTIONS)):
            for option in options:
                trigger = squash(block(option_body(text, option), "trigger"))
                self.assertRegex(trigger, r"text = nd_tt_in_reach nd_reaches_country = \{ TARGET = scope:\w+ \}",
                                 option)
        guarantor = squash(block(self.crisis, "nuclear_crisis.22"))
        self.assertIn("nd_reaches_country = { TARGET = scope:attacking_country }", guarantor)

    def test_counter_threat_reads_reach(self):
        # Final review: "our weapons can reach their cities too".
        trigger = squash(block(option_body(self.crisis, "nuclear_crisis.1.c"), "trigger"))
        self.assertIn("text = nd_tt_in_reach nd_reaches_country = { TARGET = scope:nd_issuer }", trigger)

    def test_gates_read_reach(self):
        self.assertIn("nd_reaches_country = { TARGET = $ENEMY$ }", block(self.triggers, "nd_planner_candidate"))
        self.assertIn("text = nd_tt_in_reach nd_reaches_country = { TARGET = $ENEMY$ }",
                      squash(block(self.triggers, "nd_retaliation_permitted")))
        self.assertIn("nd_reaches_country = { TARGET = $ENEMY$ }", block(self.triggers, "nd_ai_nuclear_use_justified"))
        for name in ("nd_dispatch_strategic_strike", "nd_dispatch_tactical_strike"):
            body = block(self.effects, name)
            gate = squash(block(body[body.index("remove_variable = nd_dispatch_click"):], "limit"))
            self.assertIn("nd_state_in_reach_of = { COUNTRY = scope:nd_dispatching }", gate, name)

    def test_leadership_needs_the_capital_in_reach(self):
        lir = squash(block(self.triggers, "nd_leadership_in_reach"))
        self.assertIn("exists = capital capital = { nd_state_in_reach_of = { COUNTRY = scope:nd_lir_self } }", lir)
        # The mission row greys with a reason, the order refuses it, and the
        # AI never picks it.
        sgui = squash(strip_comments(read(SGUIS)))
        self.assertIn("scope:op = 76 } nd_plan_can_set_mission = { M = 3 } nd_plan_can_set_leadership = yes }", sgui)
        self.assertIn("text = nd_tt_capital_in_reach nd_leadership_in_reach = { ENEMY = scope:nd_plan_victim }",
                      squash(block(self.triggers, "nd_plan_can_set_leadership")))
        order = squash(block(self.triggers, "nd_can_order_salvo"))
        self.assertIn("text = nd_tt_capital_in_reach OR = { NOT = { var:nd_salvo_mission ?= 3 }"
                      " nd_leadership_in_reach = { ENEMY = $ENEMY$ } }", order)
        mission = squash(block(strip_comments(read(VALUES)), "nd_ai_salvo_mission_value"))
        third = mission[mission.rindex("if = {"):]
        self.assertIn("nd_leadership_in_reach = { ENEMY = scope:nd_sv_enemy }", third)
        self.assertTrue(third.endswith("value = 3 }"))
        for key in ("nd_tt_in_reach", "nd_tt_capital_in_reach"):
            self.assertTrue(loc_value(key), key)

    def test_forces_chain_ends_in_reach(self):
        pick = squash(block(self.effects, "nd_salvo_pick_target"))
        # Leadership and the Forces chain's capital step: the capital only
        # when it is in reach.
        self.assertEqual(pick.count("exists = capital capital = { nd_state_in_reach_of ="
                                    " { COUNTRY = scope:nd_salvo_attacker } }"), 2)
        # The one else is Leadership's turn at the capital, inside the branch
        # that found the capital in reach; its other turn,
        # nd_salvo_pick_command_site, is called from there alone and ends on
        # that capital too.
        lead = pick[:pick.index("var:nd_salvo_mission = 2")]
        self.assertEqual(pick.count(" else = {"), 1)
        self.assertIn(" else = { scope:nd_salvo_attacker = { set_variable = nd_salvo_lead_alt }"
                      " capital = { nd_salvo_aim_here = yes } }", lead)
        self.assertEqual(self.effects.count("nd_salvo_pick_command_site = yes"), 1)
        self.assertIn("nd_salvo_pick_command_site = yes", lead)
        site = squash(block(self.effects, "nd_salvo_pick_command_site"))
        self.assertTrue(site.rstrip().endswith("else = { capital = { nd_salvo_aim_here = yes } }"))
        self.assertTrue(pick.rstrip().endswith("position = 0 nd_salvo_aim_here = yes } }"))
        # The warhead rolls only once aimed: the stockpile, the count and the
        # dice sit behind the flag.
        warhead = squash(block(self.effects, "nd_salvo_warhead"))
        aimed = warhead.index("limit = { has_variable = nd_salvo_aimed } remove_variable = nd_salvo_aimed")
        for needle in ("name = nuclear_weapon_stockpile subtract = 1", "name = nd_salvo_fired add = 1",
                       "nd_salvo_hit = yes"):
            self.assertGreater(warhead.index(needle), aimed, needle)
        self.assertIn("scope:nd_salvo_attacker = { set_variable = nd_salvo_aimed }",
                      squash(block(self.effects, "nd_salvo_aim_here")))
        self.assertIn("limit = { has_variable = nd_salvo_aimed } remove_variable = nd_salvo_aimed",
                      squash(block(self.effects, "nd_salvo_clear")))

    def test_out_of_reach_launch_flies_nothing(self):
        body = squash(block(self.effects, "nd_launch_or_intercept"))
        reach = body.index("NOT = { nd_reaches_country = { TARGET = scope:nd_strike_victim } }")
        for later in ("nd_exchange_open", "name = nd_last_launch_kind value = 1", "nuclear_incident.4"):
            self.assertLess(reach, body.index(later), later)
        branch = body[reach:body.index("else_if", reach)]
        for needle in ("name = nd_last_launch_kind value = 2", "action=out_of_reach",
                       "nd_intercepted_launch = { VICTIM = $VICTIM$ }"):
            self.assertIn(needle, branch)


class TestReasonEight(unittest.TestCase):
    """Follow-through reason 8: they can't reach us, a bluff (R9)."""

    def test_classified_after_seven_and_six(self):
        body = block(strip_comments(read(CRISIS_EFFECTS)), "nd_crisis_classify_follow_through")
        order = re.findall(r"name = nd_ft_reason value = (\d)", body)
        self.assertEqual(order[:4], ["7", "6", "8", "1"])
        eight = squash(body[:body.index("name = nd_ft_reason value = 8")])
        self.assertTrue(eight.endswith("limit = { NOT = { nd_reaches_country = { TARGET = $TARGET$ } } } set_variable = {"))

    def test_text_and_preview(self):
        self.assertIn("localization_key = nd_ft_reason_8", block(strip_comments(read(CUSTOM_LOC)), "nd_crisis_ft_reason"))
        self.assertIn("-25", loc_value("nd_ft_reason_8"))
        preview = squash(block(strip_comments(read(CRISIS_EFFECTS)), "nd_crisis_preview"))
        law = preview.index("custom_tooltip = nd_tt_open_bluff_law")
        reach = preview.index("limit = { NOT = { nd_reaches_country = { TARGET = $TARGET$ } } }"
                              " custom_tooltip = nd_tt_open_bluff_reach")
        self.assertLess(law, reach)
        self.assertLess(reach, preview.index("custom_tooltip = nd_tt_open_backed"))

    def test_ai_never_goes_public_with_a_bluff(self):
        # Final review: a private warning the target rejected must not turn
        # into a public bluff (reasons 5-8).
        public = squash(block(option_body(strip_comments(read(CRISIS_EVENTS)), "nuclear_crisis.2.a"), "ai_chance"))
        self.assertIn("modifier = { trigger = { has_variable = nd_ft_reason var:nd_ft_reason >= 5 } factor = 0 }", public)

    def test_ai_never_bluffs_over_reach(self):
        triggers = strip_comments(read(TRIGGERS))
        for name in ("nd_threat_backed", "nd_threat_uncertain"):
            self.assertIn("nd_reaches_country = { TARGET = $TARGET$ }", block(triggers, name), name)


class TestReachRow(unittest.TestCase):
    """The Forces section's Reach row (plan 4a R15): display only, after
    Survivors, while armed (2026-11-20 delivery plan D18: with ICBMs it reads
    every country instead of vanishing)."""

    def setUp(self):
        self.widget = read(WIDGET)
        self.sguis = strip_comments(read(SGUIS))

    def test_row_after_survivors(self):
        survivors = self.widget.index('text = "nd_w_survivors_label"')
        reach = self.widget.index('text = "nd_w_reach_label"')
        self.assertLess(survivors, reach)
        self.assertLess(reach, self.widget.index('text = "nd_w_reliability_label"'))
        row = self.widget[self.widget.rindex("nd_row = {", 0, reach):self.widget.index('text = "nd_w_reliability_label"')]
        self.assertIn("GetScriptedGui('nd_armed_sgui').IsShown(", row)
        self.assertIn('text = "nd_w_reach_value"', row)
        self.assertIn("GetScriptedGui('nd_reach_list_sgui').ExecuteTooltip(", row)
        self.assertNotIn("onclick", row)

    def test_sguis(self):
        self.assertNotIn("nd_reach_limited_sgui", self.sguis)
        # With ICBMs one line; else one heading, then one list, each host
        # marked on its own line (gotcha #18: a scope's own lines print before
        # its nested blocks', so one heading over one list is all it holds).
        listed = squash(block(self.sguis, "nd_reach_list_sgui"))
        self.assertIn("if = { limit = { nd_fields_icbms = yes } custom_tooltip = nd_w_reach_every } else_if = { limit = "
                      "{ has_variable_list = nd_reach } custom_tooltip = nd_w_reach_list_head every_in_list = {", listed)
        self.assertIn("every_in_list = { variable = nd_reach if = { limit = { nd_hosts_weapons_of = { GUEST = root } }"
                      " custom_tooltip = nd_w_reach_entry_host } else = { custom_tooltip = nd_w_reach_entry } }", listed)

    def test_loc(self):
        for key in ("nd_w_reach_label", "nd_w_reach_value", "nd_w_reach_tt", "nd_w_reach_entry", "nd_w_reach_entry_host",
                    "nd_w_reach_value_bombers", "nd_w_reach_value_subs", "nd_w_reach_value_every",
                    "nd_w_reach_every", "nd_w_reach_list_head"):
            self.assertTrue(loc_value(key), key)
        self.assertIn("AddLocalizationIf(THIS.GetCountry.Exists", loc_value("nd_w_reach_entry"))

class TestReachSelfCheck(unittest.TestCase):

    def test_reach_self_check(self):
        refresh = block(strip_comments(read(EFFECTS)), "nd_reach_refresh")
        for needle in ("TE_SELF_CHECK OK nd_reach", "TE_SELF_CHECK BROKEN nd_reach",
                       "has_global_variable = nd_reach_self_check_done",
                       "Var('nd_reach_adjacency_added')", "Var('nd_reach_region_added')"):
            self.assertIn(needle, refresh)


if __name__ == "__main__":
    unittest.main()
