"""Cultural Hegemony's World Events (docs/systems/mod_systems/cultural_hegemony.md § World Events): the World's
Fair, the Olympic Games and the World Cup are called, awarded by a weighted draw among bidders, built for and held,
from one monthly tick; a bid pays what its tooltip says and a loser gets half back."""
import json
import re
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VALUES = ROOT / "common/script_values/ch_world_event_values.txt"
EFFECTS = ROOT / "common/scripted_effects/ch_world_event_effects.txt"
TRIGGERS = ROOT / "common/scripted_triggers/ch_world_event_triggers.txt"
SGUIS = ROOT / "common/scripted_guis/ch_world_event_sguis.txt"
MODIFIERS = ROOT / "common/static_modifiers/ch_world_event_modifiers.txt"
CUSTOM_LOC = ROOT / "common/customizable_localization/ch_world_event_custom_loc.txt"
EVENTS = ROOT / "events/ch_world_events.txt"
ON_ACTIONS = ROOT / "common/on_actions/cultural_hegemony_on_actions.txt"
MAIN_VALUES = ROOT / "common/script_values/cultural_hegemony_script_values.txt"
MAIN_EFFECTS = ROOT / "common/scripted_effects/cultural_hegemony_effects.txt"
SOFT_POWER_VALUES = ROOT / "common/script_values/ch_soft_power_values.txt"
WIDGET = ROOT / "gui/journal_entry_widgets/cultural_hegemony_widget.gui"
LOC_DIR = ROOT / "localization/english"

KEYS = {"fair": 1, "games": 2, "cup": 3}
SUITS = {"fair": ("industry", "science", "art"), "games": ("sport", "prosperity"), "cup": ("sport", "music")}


def read(path):
    return path.read_text(encoding="utf-8-sig")


def block(text, name):
    return re.search(rf"(?ms)^{re.escape(name)} = \{{.*?^\}}", text).group(0)


def constants(text):
    return {k: Decimal(v) for k, v in re.findall(r"(?m)^(ch_we_\w+) = (-?[\d.]+)$", text)}


def loc():
    out = {}
    for path in LOC_DIR.glob("te_*_l_english.yml"):
        out.update(re.findall(r'(?m)^ ([\w.]+):\d* "(.*)"$', read(path)))
    return out


class TickTests(unittest.TestCase):
    def test_the_world_ticks_on_the_worlds_month(self):
        """The country pulse falls on a different day per country, so a timed lock behind it lets a tick through every
        25 days or so."""
        self.assertNotIn("ch_we_monthly = yes", read(ON_ACTIONS))
        hook = read(ON_ACTIONS.with_name("te_world_event_on_actions.txt"))
        self.assertRegex(hook, r"(?s)on_monthly_pulse = \{\s*on_actions = \{ te_we_month_on_action \}")
        self.assertRegex(block(hook, "te_we_month_on_action"), r"(?s)ch_we_monthly = yes.*te_we_month = yes")

    def test_the_fair_waits_until_someone_can_bid(self):
        monthly = block(read(EFFECTS), "ch_we_monthly")
        self.assertRegex(monthly, r"(?s)NOT = \{ has_global_variable = ch_we_fair_stage \}\s*"
                                  r"any_country = \{ ch_we_knows_mass_media = yes \}")

    def test_each_event_is_ticked_with_its_own_code(self):
        monthly = block(read(EFFECTS), "ch_we_monthly")
        ticks = re.findall(r"ch_we_tick = \{ E = (\w+) CODE = (\d) GAP = \d+ \}", monthly)
        self.assertEqual({key: int(code) for key, code in ticks}, KEYS)

    def test_the_cycles_are_five_and_four_years(self):
        c = constants(read(VALUES))
        monthly = block(read(EFFECTS), "ch_we_monthly")
        gaps = {k: int(g) for k, g in re.findall(r"ch_we_tick = \{ E = (\w+) CODE = \d GAP = (\d+) \}", monthly)}
        # call, build, the gap, and the month the waiting stage takes to reach zero
        cycle = {k: c["ch_we_call_months"] + c["ch_we_build_months"] + gap + 1 for k, gap in gaps.items()}
        self.assertEqual(cycle, {"fair": 60, "games": 48, "cup": 48})
        for tier in (1, 2, 3):
            self.assertIn(f"for {c['ch_we_build_months']} months", loc()[f"te_we_bid_goods_{tier}"])

    def test_the_games_and_the_cup_wait_for_their_technology(self):
        monthly = block(read(EFFECTS), "ch_we_monthly")
        self.assertRegex(monthly, r"(?s)NOT = \{ has_global_variable = ch_we_games_stage \}\s*any_country = \{ ch_we_knows_mass_media = yes \}")
        self.assertRegex(monthly, r"(?s)NOT = \{ has_global_variable = ch_we_cup_stage \}\s*any_country = \{ has_technology_researched = television \}")

    def test_a_host_that_is_gone_frees_the_event(self):
        tick = block(read(EFFECTS), "ch_we_tick")
        tail = tick[tick.index("the host is gone"):]
        self.assertIn("remove_global_variable = ch_we_$E$_host", tail)
        self.assertIn("set_global_variable = { name = ch_we_$E$_stage value = 0 }", tail)


class BidTests(unittest.TestCase):
    def test_a_bid_pays_what_its_tooltip_says_and_a_loser_gets_half(self):
        c = constants(read(VALUES))
        text = loc()
        for tier in (1, 2, 3):
            with self.subTest(tier=tier):
                cost = c[f"ch_we_bid_cost_{tier}"]
                self.assertEqual(c[f"ch_we_refund_{tier}"] * 2, cost)
                self.assertIn(f"#v {cost}#!", text[f"ch_we_bid_{tier}_tt"])
                # weight in proportion to cost
                self.assertEqual(c[f"ch_we_bid_weight_{tier}"] * c["ch_we_bid_cost_1"], cost * c["ch_we_bid_weight_1"])
        bid = block(read(EFFECTS), "ch_we_place_bid")
        self.assertIn("change_variable = { name = ch_soft_power subtract = ch_we_bid_cost_$TIER$ }", bid)
        tick = block(read(EFFECTS), "ch_we_tick")
        for tier in (1, 2, 3):
            self.assertRegex(tick, rf"limit = \{{ var:ch_we_\$E\$_bid = {tier} \}}\s*change_variable = \{{ name = ch_soft_power add = ch_we_refund_{tier} \}}")
            self.assertIn(f"ch_we_cost_{tier} <= ch_we_ai_bill_max", block(read(EFFECTS), "ch_we_tick"))

    def test_the_bid_reads_no_variable_it_sets(self):
        # an option's tooltip walks the effect and writes nothing (tooltip_walk_variable_audit)
        bid = block(read(EFFECTS), "ch_we_place_bid")
        self.assertNotIn("var:ch_we_$E$_w", bid)
        self.assertEqual(bid.count("value = ch_we_$E$_quality\n"), 2)

    def test_the_draw_is_weighted_by_the_stored_weight(self):
        """A random_country weight rejects var: (Jake's log after #2810), so each bidder rolls its share of the weight
        not yet passed over: w1/W, w2/(W - w1), ... gives every bidder w/W."""
        tick = block(read(EFFECTS), "ch_we_tick")
        self.assertNotIn("weight = {", tick)
        self.assertIn("change_global_variable = { name = ch_we_draw_left add = var:ch_we_$E$_w }", tick)
        self.assertRegex(tick, r"(?s)name = ch_we_draw_pct\s*value = \{\s*value = var:ch_we_\$E\$_w\s*"
                               r"divide = global_var:ch_we_draw_left\s*multiply = 100\s*\}")
        self.assertRegex(tick, r"(?s)random = \{\s*chance = ch_we_draw_chance\s*"
                               r"set_global_variable = \{ name = ch_we_draw_pick value = this \}\s*\}")
        self.assertIn("change_global_variable = { name = ch_we_draw_left subtract = var:ch_we_$E$_w }", tick)
        self.assertIn("global_var:ch_we_draw_pick = { save_scope_as = ch_we_winner }", tick)
        chance = block(read(VALUES), "ch_we_draw_chance")
        self.assertIn("value = var:ch_we_draw_pct", chance)

    def test_quality_counts_the_suited_specialties_and_recent_hosting(self):
        values = read(VALUES)
        for key, suits in SUITS.items():
            with self.subTest(event=key):
                quality = block(values, f"ch_we_{key}_quality")
                self.assertEqual(tuple(re.findall(r"add = ch_sp_(\w+)_fit_value", quality)), suits)
                self.assertIn("multiply = ch_we_reputation_factor", quality)
                self.assertRegex(quality, rf"limit = \{{ has_variable = ch_we_{key}_hosted \}}\s*multiply = ch_we_repeat_factor")
                for tier in (1, 2, 3):
                    chance = block(values, f"ch_we_{key}_chance_{tier}")
                    self.assertEqual(chance.count(f"multiply = ch_we_bid_weight_{tier}"), 2)
                    self.assertIn(f"add = ch_we_{key}_wsum", chance)

    def test_a_players_standing_instruction_may_answer(self):
        """2 bids at the call; with none set the alert asks and the World Events window takes the bid (test_world_events)."""
        tick = block(read(EFFECTS), "ch_we_tick")
        self.assertRegex(tick, r"(?s)var:ch_we_\$E\$_standing \?= 2\s*\}\s*ch_we_place_bid = \{ E = \$E\$ TIER = 1 \}")
        self.assertNotIn("$CALL$", tick)
        # the AI bids before any player does, so the chance shown counts its bids
        self.assertLess(tick.index("is_ai = yes"), tick.index("is_ai = no"))


class HostingTests(unittest.TestCase):
    def test_the_year_adds_the_spike_to_raw_pull_and_it_fades(self):
        tick = block(read(EFFECTS), "ch_we_tick")
        self.assertIn("change_variable = { name = ch_we_pull add = var:ch_we_$E$_spike }", tick)
        raw = block(read(MAIN_VALUES), "cultural_pull_raw")
        self.assertLess(raw.index("multiply = "), raw.index("add = ch_we_pull_value"))
        census = read(MAIN_EFFECTS)
        self.assertRegex(census, r"(?s)limit = \{ has_variable = ch_we_pull \}\s*"
                                 r"change_variable = \{ name = ch_we_pull subtract = ch_we_pull_decay \}")
        c = constants(read(VALUES))
        # about eight years
        # a recount comes about every six months
        self.assertEqual((c["ch_we_spike_base"] / c["ch_we_pull_decay"] / 2).to_integral_value(rounding="ROUND_CEILING"), 8)
        self.assertIn("eight years", loc()["concept_ch_world_event_desc"])
        self.assertIn("15", loc()["concept_ch_world_event_desc"])

    def test_the_hosts_year_pays_soft_power(self):
        income = block(read(SOFT_POWER_VALUES), "ch_soft_power_income_full")
        self.assertRegex(income, r"limit = \{ has_modifier = ch_we_hosting \}\s*add = ch_we_hosting_income")
        c = constants(read(VALUES))
        self.assertIn(f"#G +{c['ch_we_hosting_income']}#! [concept_ch_soft_power] a month", loc()["ch_we_hosting_tt"])
        hosting = block(read(MODIFIERS), "ch_we_hosting")
        self.assertIn("country_prestige_mult = 0.05", hosting)
        self.assertIn("goods_output_tourism_mult = 0.25", hosting)

    def test_each_event_says_whether_it_is_the_run_up_or_the_event_itself(self):
        events, text, tick = read(EVENTS), loc(), block(read(EFFECTS), "ch_we_tick")
        for num in range(10, 15):
            with self.subTest(event=num):
                body = block(events, f"ch_world_events.{num}")
                self.assertTrue(text[f"ch_world_events.{num}.d"].startswith("$ch_we_runup_line$"))
                self.assertEqual(body.count("custom_tooltip = ch_we_runup_tt"), body.count("option = {"))
        months = re.search(r"global_var:ch_we_\$E\$_timer = (\d+)\s*scope:ch_we_host = \{ has_variable = ch_we_\$E\$_tier \}\s*\}\s*scope:ch_we_host = \{\s*set_variable = \{ name = ch_we_event_code", tick)
        self.assertIn(f"about {months.group(1)} months", text["ch_we_runup_line"])
        for outcome in ("triumph", "scandal", "protest", "empty"):
            self.assertTrue(text[f"ch_world_events.20.d_{outcome}"].startswith("$ch_we_held_line$"))

    def test_the_held_event_lists_what_the_host_gained(self):
        options = block(read(EVENTS), "ch_world_events.20").split("\toption = {")[1:]
        values, text = read(VALUES), loc()
        for option in options:
            change = re.search(r"text = ch_we_pull_by_(\w+)_tt", option)
            key = change.group(1) if change else "even"
            with self.subTest(option=re.search(r"name = (\S+)", option).group(1)):
                self.assertIn("custom_tooltip = ch_we_held_tt", option)
                self.assertIn(f"custom_tooltip = ch_we_held_total_{key}_tt", option)
                self.assertIn("ch_we_show_hosting = yes", option)
                self.assertIn(f"ScriptValue('ch_we_held_total_{key}')", text[f"ch_we_held_total_{key}_tt"])
                self.assertIn(f"ScriptValue('ch_we_held_part_{key}')", text[f"ch_we_held_total_{key}_tt"])
                total = block(values, f"ch_we_held_total_{key}")
                delta = re.search(r"(add|subtract) = (\d)", total)
                self.assertEqual(("p" if delta.group(1) == "add" else "m") + delta.group(2) if delta else "even", key)
        # the preview repeats what the tick adds, and the gain is stored before the spike goes
        effects = read(EFFECTS)
        tick, shown = block(effects, "ch_we_tick"), block(effects, "ch_we_show_hosting")
        self.assertIn("add_modifier = { name = ch_we_hosting months = 12 }", tick)
        self.assertIn("add_modifier = { name = ch_we_hosting months = 12 }", shown)
        team = r"name = ch_we_took_part\s*years = 4\s*multiplier = ch_we_part_score"
        self.assertIn("trigger_event = { id = ch_world_events.31 }", tick)
        self.assertRegex(block(effects, "ch_we_team_home"), team)
        self.assertRegex(shown, team)
        self.assertEqual(shown.count("show_as_tooltip = {"), shown.count("add_modifier = {"))
        self.assertLess(tick.index("name = ch_we_gain value = var:ch_we_$E$_spike"), tick.index("remove_variable = ch_we_$E$_spike"))
        self.assertIn(f"falls by {constants(values)['ch_we_pull_decay']} at each recount", text["ch_we_held_total_even_tt"])

    def test_a_multiplier_is_only_read_with_the_country_as_root(self):
        """The month's pulse has no ROOT, where a multiplier reads as 1: a host's bill was one pound a week."""
        effects, events = read(EFFECTS), read(EVENTS)
        live = re.sub(r"#[^\n]*", "", effects)
        readers = {
            name
            for name in re.findall(r"(?m)^(\w+) = \{", live)
            if re.search(r"\bmultiplier = [^\d\s-]", block(live, name))
        }
        self.assertEqual(readers, {"ch_we_team_home", "ch_we_show_hosting"})
        for name in ("ch_we_team_home",):
            self.assertEqual(len(re.findall(rf"\b{name} = ", live)), 1, f"{name} is for its hidden event alone")
        for number, call in (("31", "ch_we_team_home = yes"),):
            event = block(events, f"ch_world_events.{number}")
            self.assertIn("hidden = yes", event)
            self.assertIn(call, event)
            self.assertIn(f"trigger_event = {{ id = ch_world_events.{number} }}", block(live, "ch_we_tick"))

    def test_a_build_events_bill_prints_a_short_sum(self):
        """The engine's own line printed "loses £-8671242882.21" for a late game's bill (seen in game, 2026-12-22)."""
        events, wrapped = read(EVENTS), r"text = ch_we_incident_cost_tt\s*add_treasury = \{ value = ch_we_incident_cost multiply = -1 \}"
        self.assertEqual(len(re.findall(wrapped, events)), events.count("add_treasury = {"))
        self.assertIn("ScriptValue('ch_we_incident_cost')|K]", loc()["ch_we_incident_cost_tt"])

    def test_the_text_agrees_with_a_plural_event_name(self):
        # "Olympic Games" is plural, so no present-tense verb may follow the event's name
        for key, value in loc().items():
            if key.startswith(("ch_we_", "ch_world_events.")):
                with self.subTest(key=key):
                    self.assertNotRegex(value, r"GetCustom\('ch_we_event_name'\)\] (has|is|was|opens|adds)\b")

    def test_other_players_are_told_an_event_was_held(self):
        self.assertIn("post_notification = ch_we_held_$E$", block(read(EFFECTS), "ch_we_tick"))
        messages, text = read(ROOT / "common/messages/ch_world_event_messages.txt"), loc()
        for key in KEYS:
            self.assertIn(f"\nch_we_held_{key} = {{", messages)
            for part in ("name", "desc", "tooltip"):
                self.assertIn(f"notification_ch_we_held_{key}_{part}", text)

    def test_the_host_notice_names_its_event(self):
        """Read through ROOT, the name was blank: the monthly pulse behind the notice has no country (seen in game, 2026-12-24)."""
        self.assertIn("post_notification = te_we_host_chosen_$E$", block(read(EFFECTS), "ch_we_tick"))
        messages, text = read(ROOT / "common/messages/te_world_event_messages.txt"), loc()
        for key in KEYS:
            self.assertIn(f"\nte_we_host_chosen_{key} = {{", messages)
            for part in ("name", "desc", "tooltip"):
                self.assertIn(f"notification_te_we_host_chosen_{key}_{part}", text)
            name = "[GetPlayer.GetCustom('ch_we_fair_this_name')]" if key == "fair" else f"$ch_we_{key}_name$"
            self.assertIn(name, text[f"notification_te_we_host_chosen_{key}_desc"])
        for key, value in text.items():
            if key.startswith(("notification_ch_we_", "notification_te_we_")):
                self.assertNotIn("ROOT.", value, key)

    def test_a_fair_named_for_its_occasion(self):
        effect = block(read(EFFECTS), "ch_we_name_the_fair")
        self.assertLess(effect.index("remove_global_variable = ch_we_fair_kind"), effect.index("set_global_variable"))
        self.assertIn("scope:ch_we_winner = { ch_we_name_the_fair = yes }", block(read(EFFECTS), "ch_we_tick"))
        names = read(ROOT / "common/customizable_localization/ch_world_event_custom_loc.txt")
        for kind, key in ((1, "centennial"), (2, "coronation"), (3, "capital")):
            self.assertIn(f"name = ch_we_fair_kind value = {kind}", effect)
            self.assertIn(f"ch_we_fair_name_{key}", loc())
            for name in ("ch_we_event_name", "ch_we_fair_this_name"):
                self.assertRegex(block(names, name),
                                 rf"global_var:ch_we_fair_kind \?= {kind} \}}\s*localization_key = ch_we_fair_name_{key}\b")

    def test_only_the_games_and_the_cup_have_teams(self):
        tick = block(read(EFFECTS), "ch_we_tick")
        self.assertRegex(tick, r"(?s)limit = \{ global_var:ch_we_code_now > 1 \}\s*every_country = \{\s*limit = \{\s*"
                               r"OR = \{\s*has_journal_entry = je_cultural_hegemony\s*AND = \{\s*NOT = \{ has_global_variable = ch_we_bids_on \}\s*"
                               r"NOT = \{ is_country_type = decentralized \}\s*\}\s*\}\s*NOT = \{ has_variable = ch_we_\$E\$_boycott \}")
        self.assertEqual(KEYS["fair"], 1)

    def test_a_build_incident_never_repeats_for_a_host(self):
        tick = block(read(EFFECTS), "ch_we_tick")
        events = read(EVENTS)
        for kind, num in enumerate(range(10, 15), start=1):
            with self.subTest(event=num):
                self.assertRegex(tick, rf"(?s)trigger = \{{ NOT = \{{ var:ch_we_last_build \?= {kind} \}} \}}.*?trigger_event = \{{ id = ch_world_events\.{num} \}}")
                self.assertIn(f"set_variable = {{ name = ch_we_last_build value = {kind} }}", block(events, f"ch_world_events.{num}"))

    def test_spike_tooltips_state_the_change(self):
        text = loc()
        for by, key in re.findall(r"ch_we_spike_change = \{ BY = (-?\d+) KEY = (\w+) \}", read(EVENTS)):
            with self.subTest(key=key):
                self.assertEqual(key, ("m" if int(by) < 0 else "p") + str(abs(int(by))))
                self.assertIn(f"{abs(int(by))}#!", text[f"ch_we_spike_{key}_tt"])
                self.assertIn("less" if int(by) < 0 else "more", text[f"ch_we_spike_{key}_tt"])
        for op, n, key in re.findall(r"text = ch_we_pull_by_(?:\w+)_tt\s*change_variable = \{ name = ch_we_pull (add|subtract) = (\d+) \}", read(EVENTS)) and \
                re.findall(r"text = ch_we_pull_by_\w+_tt\s*change_variable = \{ name = ch_we_pull (add|subtract) = (\d+) \}()", read(EVENTS)):
            self.assertIn(op, ("add", "subtract"))
        for key, op, n in re.findall(r"text = ch_we_pull_by_(\w+)_tt\s*change_variable = \{ name = ch_we_pull (add|subtract) = (\d+) \}", read(EVENTS)):
            with self.subTest(pull=key):
                self.assertEqual(key, ("p" if op == "add" else "m") + n)
                self.assertIn(("+" if op == "add" else "-") + n, text[f"ch_we_pull_by_{key}_tt"])

    def test_every_visible_event_has_its_text(self):
        events = read(EVENTS)
        text = loc()
        for key in set(re.findall(r"\b(ch_world_events\.[\w.]+)\b", re.sub(r"(?m)#.*$", "", events))):
            if re.fullmatch(r"ch_world_events\.\d+", key):
                continue
            with self.subTest(key=key):
                self.assertIn(key, text)


class GreeceTests(unittest.TestCase):
    """The owner, 2026-12-22: the base game's decision founds the Games, first held in Greece; a host is drawn until
    bids open; a late decision gives Greece the next Games; without it they start as before."""

    def test_the_decision_still_sets_what_the_trigger_reads(self):
        decision = json.loads((ROOT / "vanilla_parsed/common/decisions.json").read_text())["revive_olympic_games_decision"]
        self.assertIn('"when_taken"', json.dumps(decision))
        self.assertIn("revive_olympics_decision_taken", json.dumps(decision[1]["when_taken"]))
        self.assertIn("has_variable = revive_olympics_decision_taken", block(read(TRIGGERS), "ch_we_greece_revived"))

    def test_greece_founds_the_games_or_gets_the_next_once(self):
        greece = block(read(EFFECTS), "ch_we_games_greece")
        self.assertRegex(greece, r"NOT = \{ has_global_variable = ch_we_greek_games \}\s*ch_we_greece_revived = yes")
        self.assertRegex(greece, r"NOT = \{ has_global_variable = ch_we_games_stage \} \}\s*ch_we_games_to_greece = \{ MONTHS = ch_we_first_games_months")
        self.assertRegex(greece, r"ch_we_games_stage = 0\s*global_var:ch_we_games_timer <= 1\s*\}\s*ch_we_games_to_greece = \{ MONTHS = ch_we_no_call_months")
        give = block(read(EFFECTS), "ch_we_games_to_greece")
        self.assertIn("set_global_variable = { name = ch_we_greek_games value = yes }", give)
        self.assertNotIn("add_treasury", give)
        # before the Mass Media founding, and before the tick
        monthly = block(read(EFFECTS), "ch_we_monthly")
        self.assertLess(monthly.index("ch_we_games_greece = yes"), monthly.index("name = ch_we_games_stage value = 0"))
        # the tick takes a month off at once
        c = constants(read(VALUES))
        self.assertEqual(c["ch_we_first_games_months"], 2 * 12 + 1)
        self.assertEqual(c["ch_we_no_call_months"], c["ch_we_call_months"] + c["ch_we_build_months"] + 1)
        self.assertIn("in two years", loc()["notification_ch_we_games_revived_desc"])
        self.assertIn("two years later", read(LOC_DIR / "replace/timeline_extended_override_l_english.yml"))

    def test_a_host_without_a_bid_pays_nothing(self):
        tick = block(read(EFFECTS), "ch_we_tick")
        self.assertRegex(tick, r"limit = \{ var:ch_we_\$E\$_bid >= 1 \}\s*set_variable = \{ name = ch_we_\$E\$_tier value = var:ch_we_\$E\$_bid \}")
        self.assertIn("remove_variable = ch_we_$E$_tier", tick)
        for key in ("fair", "games", "cup"):
            sets = block(read(VALUES), f"ch_we_{key}_sets")
            for line in (f"has_variable = ch_we_{key}_tier", f"global_var:ch_we_{key}_host = this", f"global_var:ch_we_{key}_stage = 2"):
                self.assertIn(line, sets)
        self.assertRegex(tick, r"global_var:ch_we_code_now = 2\s*NOT = \{ has_global_variable = ch_we_bids_on \}\s*\}\s*ch_we_games_enter_all = yes")
        enter = block(read(EFFECTS), "ch_we_games_enter_all")
        self.assertIn("set_variable = { name = ch_we_games_bid value = 0 }", enter)
        self.assertIn("ScriptValue('te_we_games_cost')", loc()["te_we_games_building"])

    def test_the_host_buys_nothing_while_the_rule_is_off(self):
        now = " ".join(block(read(VALUES), "ch_we_sets_now").split())
        self.assertRegex(now, r"value = 0 if = \{ limit = \{ te_cultural_hegemony_on = yes \} add = ch_we_fair_sets")
        self.assertEqual(now.count("add = ch_we_"), 3)

    def test_the_seat_of_government_buys_the_set_the_price_reads(self):
        """1,000 at base: what the method's lines times the purchases come to (owner, 2026-12-31: goods, not GDP)."""
        method = read(ROOT / "common/production_methods/te_seat_of_government_pms.txt")
        modifiers = read(ROOT / "common/static_modifiers/extra_modifiers.txt")
        bought = block(modifiers, "te_seat_event_purchase") + block(modifiers, "te_seat_event_art_purchase")
        price, values = block(read(VALUES), "ch_we_set_price"), read(VALUES)
        total = 0
        for good, units, base in (("steel", 6, 50), ("glass", 5, 40), ("services", 10, 30), ("fine_art", 1, 200)):
            line = float(re.search(rf"goods_input_{good}_add = (\d+)", method).group(1))
            scale = float(re.search(rf"goods_input_{good}_mult = ([\d.]+)", bought).group(1))
            self.assertAlmostEqual(line * scale, units, msg=good)
            self.assertIn(f"multiply = {units * base} }}", price)
            self.assertIn(f"ch_we_{good}_1 = {{ value = ch_we_sets_1 multiply = {units} }}", values)
            total += units * base
        self.assertEqual(total, 1000)
        for name in ("ch_we_sets_1", "ch_we_cost_3", "ch_we_set_price"):
            self.assertNotRegex(block(values, name), r"\bgdp\b")

    def test_small_countries_are_rare_hosts_of_a_drawn_games(self):
        weight = block(read(VALUES), "ch_we_no_bid_weight")
        ranks = re.findall(r"rank_value:(\w+) \}\s*multiply = ([\d.]+)", weight)
        self.assertEqual([r for r, _ in ranks], ["great_power", "major_power", "minor_power"])
        rest = float(re.search(r"else = \{\s*multiply = ([\d.]+)", weight).group(1))
        steps = [float(w) for _, w in ranks] + [rest]
        self.assertEqual(steps, sorted(steps, reverse=True))
        # a hundred of them together weigh less than one great power
        self.assertLess(100 * rest, 1)
        self.assertGreater(rest, 0)

    def test_the_window_offers_no_bids_while_a_host_is_drawn(self):
        mode = block(read(ROOT / "common/script_values/te_world_event_values.txt"), "te_we_games_mode")
        self.assertRegex(mode, r"ch_we_games_stage = 1\s*has_global_variable = ch_we_bids_on\s*\}\s*value = 2")
        self.assertRegex(mode, r"NOT = \{ has_global_variable = ch_we_bids_on \} \}\s*value = 6")
        gui = read(ROOT / "gui/te_world_events.gui")
        self.assertEqual(gui.count("ScriptValue('te_we_games_mode'), '(CFixedPoint)6'"), 1)
        # the rule is the hover of the card's one line, "Host: Drawn by Lot", since the window review
        self.assertRegex(gui, r'tooltip = "te_we_games_draw"[^}]*(?:\}[^}]*){2}text = "te_we_games_drawn"')
        month = block(read(ROOT / "common/scripted_effects/te_world_event_effects.txt"), "te_we_month")
        self.assertRegex(month, r"(?s)NOT = \{ has_global_variable = ch_we_bids_on \} \}.*?name = te_wy_b2 value = 0")
        # "Label: N", since "in N months" read "in 1 months"
        self.assertIn("Months to the draw: ", loc()["te_we_games_l6"])


class BoycottTests(unittest.TestCase):
    def test_a_boycott_needs_a_quarrel_with_another_host(self):
        triggers = read(TRIGGERS)
        can = block(triggers, "ch_we_can_boycott")
        for cause in ("has_war_with = global_var:ch_we_$E$_host", "has_truce_with = global_var:ch_we_$E$_host", "type = rivalry"):
            self.assertIn(cause, can)
        shown = block(triggers, "ch_we_has_other_host")
        self.assertIn("NOT = { this = global_var:ch_we_$E$_host }", shown)
        self.assertIn("exists = global_var:ch_we_$E$_host", shown)
        sgui = block(read(SGUIS), "ch_we_boycott_sgui")
        for key, code in KEYS.items():
            self.assertRegex(sgui, rf"scope:op = {code} \}}\s*ch_we_has_other_host = \{{ E = {key} \}}")
            self.assertRegex(sgui, rf"scope:op = {code} \}}\s*ch_we_can_boycott = \{{ E = {key} \}}")
            self.assertRegex(sgui, rf"scope:op = {code} \}}\s*ch_we_boycott = \{{ E = {key} \}}")

    def test_each_boycotter_takes_one_off_the_spike_down_to_the_floor(self):
        boycott = block(read(EFFECTS), "ch_we_boycott")
        # one for the caller and one for each follower, off what build events left
        self.assertNotIn("ch_we_spike_base", boycott)
        self.assertEqual(boycott.count("change_variable = { name = ch_we_$E$_spike subtract = 1 }"), 2)
        self.assertEqual(boycott.count("change_global_variable = { name = ch_we_$E$_boycotts add = 1 }"), 2)
        self.assertIn("clamp_variable = { name = ch_we_$E$_spike min = ch_we_spike_floor max = 30 }", boycott)
        c = constants(read(VALUES))
        text = loc()["ch_we_boycott_effect_tt"]
        self.assertIn(f"#v {c['ch_we_boycott_cost']}#!", text)
        self.assertIn(f"down to {c['ch_we_spike_floor']}", text)
        self.assertIn("change_relations = { country = scope:ch_we_boycotted value = -20 }", boycott)
        self.assertIn("#R 20#! relations", text)

    def test_boycotts_are_cleared_when_the_event_is_held(self):
        tick = block(read(EFFECTS), "ch_we_tick")
        self.assertGreaterEqual(tick.count("remove_variable = ch_we_$E$_boycott"), 2)


class PanelTests(unittest.TestCase):
    def test_the_section_is_a_line_for_each_event_and_the_windows_button(self):
        widget = read(WIDGET)
        section = widget[widget.index("type te_ch_sec_worldevents = flowcontainer {"):widget.index("type te_ch_sec_breakdown = flowcontainer {")]
        custom = read(CUSTOM_LOC)
        text = loc()
        for key in KEYS:
            with self.subTest(event=key):
                self.assertIn(f'text = "je_ch_we_{key}_row"', section)
                self.assertIn(f"Country.GetCustom('ch_we_{key}_status')", text[f"je_ch_we_{key}_row"])
                for name in (f"ch_we_{key}_status", f"ch_we_{key}_last_host_text"):
                    for loc_key in re.findall(r"localization_key = (\w+)", block(custom, name)):
                        self.assertIn(loc_key, text)
        self.assertIn('text = "je_te_wp_row"', section)
        # the window is the player's own, so only our tab opens it
        self.assertLess(section.index("using = te_own_country_only"), section.index("'te_popup', 'world_events'"))
        self.assertNotIn(".Execute(", section)

    def test_the_panel_text_takes_no_side(self):
        # the section shows on other countries' tabs too
        text = loc()
        for key, value in text.items():
            if key.startswith(("je_ch_we_", "ch_we_")) and not key.startswith("ch_we_award"):
                with self.subTest(key=key):
                    self.assertIsNone(re.search(r"\b(we|our|us)\b", value, re.I))


if __name__ == "__main__":
    unittest.main()
