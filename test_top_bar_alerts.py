"""The systems' top-bar alerts (the owner, 2026-11-30): common/alert_types/te_system_alerts.txt (colonial
stability, a nuclear crisis, a peacetime nuclear exchange, forces held at High Alert, covert detection, a banking crash
and an unanswered panic, unused seabed claims) and the space race's in te_space_race_alerts.txt (a rival may lead, a
colony's demand, a colony's break, a hostile fleet bound for Earth, hulls or marines waiting for personnel).

An alert's `valid` is read on drawn frames, about 200 times a game day (scripting_best_practices.md § "Top-Bar Alerts
Are Script in `common/alert_types`"), so it must walk no list. This follows every scripted trigger and script value each
`valid` reaches, with its arguments, and fails on an iterator: the one allowed is the covert alert's walk of our own
operations. It also holds each alert's rule test, colour and click; the nuclear pair to each other's complement; the
caches two alerts read (the rivals' bands, the colonies' projection) to their writers; the projection's decay to the
settle rate; and the icons to tracked files.
"""
import re
import subprocess
import unittest
from functools import lru_cache
from pathlib import Path

from blanked_text import blank_comments_and_strings
from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
SYSTEM_ALERTS = "common/alert_types/te_system_alerts.txt"
SPACE_ALERTS = "common/alert_types/te_space_race_alerts.txt"
NOTIFICATIONS = "localization/english/te_notifications_l_english.yml"
MILESTONES = ("suborbital", "orbital", "moon_landing", "probe", "mars_landing", "interstellar_probe")

# name: (file, rule test read first, colour, click)
ALERTS = {
    "colonial_empire_falling": (SYSTEM_ALERTS, "has_game_rule", "red", "journal"),
    "nd_crisis_alert": (SYSTEM_ALERTS, "has_game_rule", "yellow", "military|te_nuclear"),
    "nd_crisis_alert_acute": (SYSTEM_ALERTS, "has_game_rule", "red", "military|te_nuclear"),
    "iw_detection_high": (SYSTEM_ALERTS, "te_covert_warfare_on", "yellow", "military|te_covert"),
    "banking_crash_risk": (SYSTEM_ALERTS, "te_banking_cycle_running", "yellow", "budget|te_banking"),
    "te_seabed_claims_unused": (SYSTEM_ALERTS, "te_global_commons_enabled", "green", "construction|default"),
    "te_lum_leaving": (SYSTEM_ALERTS, "te_lum_on", "yellow", "politics|default"),
    "ch_slot_empty": (SYSTEM_ALERTS, "has_journal_entry", "green", "journal"),
    "ch_soft_power_full": (SYSTEM_ALERTS, "has_journal_entry", "yellow", "journal"),
    "ch_soft_power_falling": (SYSTEM_ALERTS, "has_journal_entry", "yellow", "journal"),
    "ch_soft_power_in_debt": (SYSTEM_ALERTS, "has_journal_entry", "red", "journal"),
    "te_we_bids_open": (SYSTEM_ALERTS, "has_journal_entry", "yellow", "politics|default"),
    "te_io_vote_open": (SYSTEM_ALERTS, "te_io_on", "yellow", "politics|default"),
    "te_io_invitation": (SYSTEM_ALERTS, "te_io_on", "yellow", "politics|default"),
    "te_bc_claims_unspent": (SYSTEM_ALERTS, "te_bc_on", "yellow", "politics|default"),
    "sr_rival_may_lead": (SPACE_ALERTS, "sr_space_race_on", "yellow", "journal"),
    "sr_colony_demand_ahead": (SPACE_ALERTS, "sr_colonies_contested_enabled", "yellow", "journal"),
    "sr_colony_break_ahead": (SPACE_ALERTS, "sr_colonies_contested_enabled", "red", "journal"),
    # The second four (the owner, 2026-11-30, from the first PR's recommendations).
    "sr_earth_fleet_inbound": (SPACE_ALERTS, "sr_colonies_full_enabled", "red", "journal"),
    "banking_panic_unanswered": (SYSTEM_ALERTS, "te_banking_cycle_running", "red", "budget|te_banking"),
    "nd_exchange_alert": (SYSTEM_ALERTS, "has_game_rule", "red", "military|te_nuclear"),
    "nd_high_alert_held": (SYSTEM_ALERTS, "has_game_rule", "yellow", "military|te_nuclear"),
    # A crisis's ten-year program freeze has run out, on each side (the owner, 2026-12-26).
    "nd_freeze_over_ours": (SYSTEM_ALERTS, "has_game_rule", "green", "military|te_nuclear"),
    "nd_freeze_over_theirs": (SYSTEM_ALERTS, "has_game_rule", "yellow", "military|te_nuclear"),
    # Personnel leave hulls or marines unfilled (play-test notes of 2026-12-03, S1).
    "sr_pers_unfilled": (SPACE_ALERTS, "sr_colonies_full_enabled", "yellow", "journal"),
}
ITERATOR = re.compile(r"^(?:any|every|ordered|random)_")
HEAD = re.compile(r"^([A-Za-z_][\w.]*) = \{", re.M)


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse_text(body: str) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + body + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (op, value) in part.items():
                yield key, op, value


def body(rel: str, name: str) -> dict:
    return dict((k, v) for k, _op, v in items(parse_text(text(rel))[name][1]))


@lru_cache(maxsize=None)
def definitions() -> dict:
    """Every mod scripted trigger and script value written as a block, by name: its text inside the braces, with
    comments and strings blanked."""
    out = {}
    for folder in ("common/scripted_triggers", "common/script_values"):
        for path in sorted((ROOT / folder).glob("*.txt")):
            clean, _ = blank_comments_and_strings(path.read_text(encoding="utf-8-sig"))
            for m in HEAD.finditer(clean):
                depth, i = 0, m.end() - 1
                while True:
                    depth += {"{": 1, "}": -1}.get(clean[i], 0)
                    if depth == 0:
                        break
                    i += 1
                out[m.group(1)] = clean[m.end():i]
    return out


def reached(valid: dict, allow=lambda key, value: False) -> list[str]:
    """The iterators a `valid` reaches, through every scripted trigger and script value it names (as a key or as a
    compared value), with a parameterized one's arguments put in. `allow(key, value)` lets one through."""
    defs, seen, found = definitions(), set(), []

    def visit(node, path):
        for key, _op, value in items(node):
            if ITERATOR.match(key) and not allow(key, value):
                found.append(" > ".join(path + [key]))
            args = {}
            if isinstance(value, dict) and key in defs:
                args = {k: v for k, _o, v in items(value) if isinstance(v, str)}
            for name in (key, value if isinstance(value, str) else None):
                if name in defs and (name, tuple(sorted(args.items()))) not in seen:
                    seen.add((name, tuple(sorted(args.items()))))
                    src = defs[name]
                    for k, v in args.items():
                        src = src.replace(f"${k}$", v)
                    self_check = re.search(r"\$\w+\$", src)
                    if self_check:
                        found.append(f"{' > '.join(path + [name])}: unfilled {self_check.group(0)}")
                        continue
                    visit(parse_text(src), path + [name])
            if isinstance(value, (dict, list)):
                visit(value, path + [key])

    visit(valid, [])
    return found


class AlertShapeTest(unittest.TestCase):
    def test_each_alert_reads_its_rule_first_and_has_its_colour_and_click(self):
        for name, (rel, rule, colour, click) in ALERTS.items():
            with self.subTest(alert=name):
                alert = body(rel, name)
                self.assertEqual(alert["script_context"], "player_country")
                self.assertEqual(alert["type"], "alert")
                self.assertEqual(alert["color"], colour)
                self.assertEqual(alert["open_panel"], click)
                self.assertEqual(next(items(alert["valid"]))[0], rule)

    def test_the_system_file_holds_these_alerts_and_no_others(self):
        self.assertEqual(set(parse_text(text(SYSTEM_ALERTS))),
                         {n for n, (rel, *_rest) in ALERTS.items() if rel == SYSTEM_ALERTS})

    def test_each_has_its_five_text_keys(self):
        loc = text(NOTIFICATIONS)
        for name in ALERTS:
            for key in (f"alert_{name}_name", f"alert_{name}_desc", f"alert_{name}_hint", f"alert_{name}_action",
                        f"{name}_setting_name"):
                with self.subTest(key=key):
                    self.assertRegex(loc, rf"(?m)^ {key}:0 \"[^\"]")

    def test_the_icons_are_tracked_files(self):
        for name, (rel, *_rest) in ALERTS.items():
            texture = body(rel, name)["texture"].strip('"')
            with self.subTest(alert=name):
                tracked = subprocess.run(["git", "ls-files", "--error-unmatch", texture], cwd=ROOT,
                                         capture_output=True).returncode == 0
                self.assertTrue(tracked or (ROOT / texture).exists(), texture)


class GoneRecordTest(unittest.TestCase):
    """#2251: the top bar can keep an alert after its `valid` turns false and reads its text then, so a text that reads
    a scope out of a variable goes through a custom loc whose first line is for the variable gone."""

    SCOPE_READ = re.compile(r"\.Var\('(\w+)'\)\.Get(?!Value\b)")

    def test_no_desc_reads_a_scope_out_of_a_variable_itself(self):
        for key, value in re.findall(r"(?m)^ (alert_\w+_desc):0 \"(.*)\"$", text(NOTIFICATIONS)):
            with self.subTest(key=key):
                self.assertIsNone(self.SCOPE_READ.search(value), "send it through a custom loc, as #2251's do")

    def test_each_custom_loc_asks_first_whether_the_record_is_gone(self):
        loc = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").rglob("*.yml"))
        custom = {}
        for name in ("te_pa_custom_loc.txt", "nuclear_deterrence_custom_loc.txt", "te_lum_custom_loc.txt"):
            custom.update(parse_text(text(f"common/customizable_localization/{name}")))
        cases = {"te_pa_alert_move_pending": "te_pa_move_firm", "te_pa_alert_move_due": "te_pa_move_firm",
                 "te_pa_alert_org_pt_pending": "te_pa_move_org", "te_pa_alert_org_pt_due": "te_pa_move_org",
                 "te_pa_alert_org_deed": "te_pa_c_deed_state",
                 "nd_alert_crisis": "nd_crisis_opponent", "nd_alert_crisis_acute": "nd_crisis_opponent",
                 "nd_alert_exchange": "nd_exchange_opponent", "nd_alert_freeze_over": "nd_freeze_over_of",
                 "te_lum_alert_leaving": "te_lum_alert"}
        for name, variable in cases.items():
            with self.subTest(name=name):
                self.assertRegex(loc, rf"(?m)^ alert_\w+_desc:0 \"\[GetPlayer\.GetCustom\('{name}_text'\)\]\"$")
                gone, live = [dict((k, v) for k, _o, v in items(v)) for k, _o, v in items(custom[f"{name}_text"][1])
                              if k == "text"]
                self.assertEqual(gone["trigger"], {"NOT": ("=", {"has_variable": ("=", variable)})})
                self.assertEqual(live, {"localization_key": f"{name}_live"})
                over = re.search(rf"(?m)^ {gone['localization_key']}:0 \"(.*)\"$", loc)
                self.assertNotIn("[", over.group(1))
                self.assertRegex(loc, rf"(?m)^ {name}_live:0 \"")


class PerFrameCostTest(unittest.TestCase):
    """No `valid` walks a list, through anything it calls; the covert alert walks our own operations only."""

    def test_no_valid_reaches_an_iterator(self):
        def covert_ops(key, value):
            return key == "any_in_list" and dict((k, v) for k, _o, v in items(value)).get("variable") == "iw_ops"

        for name, (rel, *_rest) in ALERTS.items():
            with self.subTest(alert=name):
                allow = covert_ops if name == "iw_detection_high" else (lambda key, value: False)
                self.assertEqual(reached(body(rel, name)["valid"], allow), [])

    def test_the_walk_follows_calls(self):
        # The checker itself: the seabed claims' state walk, te_seabed_room, is reached through a value.
        self.assertTrue(reached({"x": ("<", "te_seabed_room")}))
        self.assertTrue(reached({"sr_has_intel_tier": ("=", {"TARGET": ("=", "scope:x"), "TIER": ("=", "1")})}))


class NuclearPairTest(unittest.TestCase):
    def test_yellow_and_red_are_each_others_complement(self):
        yellow = body(SYSTEM_ALERTS, "nd_crisis_alert")["valid"]
        red = body(SYSTEM_ALERTS, "nd_crisis_alert_acute")["valid"]
        stage = {"nd_crisis_stage_at_least": ("=", {"STAGE": ("=", "3")})}
        self.assertEqual(yellow["NOT"][1], stage)
        self.assertEqual(yellow["nd_display_crisis_weeks_left"], (">=", "3"))
        self.assertEqual(red["OR"][1], {**stage, "nd_display_crisis_weeks_left": ("<", "3")})
        for valid in (yellow, red):
            self.assertEqual(valid["nd_in_crisis"], ("=", "yes"))

    def test_red_follows_the_overviews_deadline_colour(self):
        # je_nuclear_ov_crisis_figure turns the deadline red under 3 weeks.
        loc = text("localization/english/te_journal_entries_l_english.yml")
        self.assertIn("'nd_display_crisis_weeks_left'), '(CFixedPoint)3' ), 'je_nuclear_ov_crisis_deadline_soon'", loc)


class ThresholdTest(unittest.TestCase):
    def test_colonial_30_is_the_texts(self):
        valid = text(SYSTEM_ALERTS).split("colonial_empire_falling = {")[1].split("open_panel")[0]
        self.assertIn('"scripted_bar_progress(colonial_stability_bar)" < 30', valid)
        self.assertIn("colonial_empire_disp_trend < 0", valid)
        self.assertIn("under #v 30#!", text(NOTIFICATIONS))

    def test_covert_reads_the_named_threshold(self):
        self.assertRegex(text("common/script_values/covert_warfare_script_values.txt"),
                         r"(?m)^covert_alert_detect_high = 20$")
        self.assertIn("var:iw_detect >= covert_alert_detect_high", text(SYSTEM_ALERTS))

    def test_banking_waits_on_the_four_leaning_tools(self):
        valid = body(SYSTEM_ALERTS, "banking_crash_risk")["valid"]
        tools = {k for k, _op, v in items(valid) if k.startswith("banking_tool_") and v == "no"}
        self.assertEqual(tools, {"banking_tool_moral_suasion_active", "banking_tool_reserve_requirements_active",
                                 "banking_tool_buffer_active", "banking_tool_margin_req_active"})
        guide = text("docs/player_guide/04-banking.md")
        for tool in ("Moral Suasion", "Raise Reserve Requirements", "Enable Counter-cyclical Buffer",
                     "Raise Margin Requirements"):
            self.assertIn(f"| {tool} |", guide)


class RivalCacheTest(unittest.TestCase):
    """sr_rival_hi_<m>: the highest top of a rival's band, in progress points, kept by the monthly refresh."""

    def refresh(self) -> str:
        src = text("common/scripted_effects/space_race_effects.txt")
        start = src.index("\nsr_rivals_estimate_refresh_base = {")
        return src[start:src.index("\n}", start)]

    def test_the_refresh_zeroes_it_then_keeps_the_highest_in_its_rivals_loop(self):
        body_ = self.refresh()
        zero = body_.index("set_variable = { name = sr_rival_hi_$MILESTONE$ value = 0 }")
        loop = body_.index("every_country = {")
        self.assertLess(zero, loop)
        step1 = body_[loop:body_.index("# 2.")]
        self.assertIn("limit = { sr_is_rival = { MILESTONE = $MILESTONE$ } }", step1)
        self.assertIn("save_scope_as = sr_rival", step1)
        self.assertIn("var:sr_rival_hi_$MILESTONE$ < sr_rival_hi_points_$MILESTONE$", step1)
        self.assertIn("set_variable = { name = sr_rival_hi_$MILESTONE$ value = sr_rival_hi_points_$MILESTONE$ }", step1)

    def test_the_clear_removes_it(self):
        src = text("common/scripted_effects/space_race_effects.txt")
        start = src.index("\nsr_clear_rival_slots = {")
        self.assertIn("remove_variable = sr_rival_hi_$MILESTONE$", src[start:src.index("\n}", start)])

    def test_points_scale_the_rows_band_by_the_goal(self):
        defs = definitions()
        for m in MILESTONES + ("solar_colonization",):
            with self.subTest(milestone=m):
                self.assertEqual(" ".join(defs[f"sr_rival_hi_points_{m}"].split()),
                                 f"value = sr_disp_rival_hi_{m} multiply = sr_{m}_goal")

    def test_the_trigger_is_funded_unfinished_and_behind_the_band(self):
        t = " ".join(definitions()["sr_race_rival_may_lead"].split())
        for part in ("has_variable = sr_active_$MILESTONE$", "var:sr_funding_$MILESTONE$ > 0",
                     "NOT = { has_global_variable = sr_global_first_$MILESTONE$ }",
                     "has_variable = sr_rival_hi_$MILESTONE$",
                     "var:sr_rival_hi_$MILESTONE$ > sr_progress_$MILESTONE$_value"):
            self.assertIn(part, t)
        valid = body(SPACE_ALERTS, "sr_rival_may_lead")["valid"]
        self.assertEqual([v["MILESTONE"][1] for k, _op, v in items(valid["OR"][1])], list(MILESTONES))


class SecondFourTest(unittest.TestCase):
    """The Earth fleet's cache, the banking panic's tools, the exchange and the held High Alert."""

    def test_the_earth_record_is_written_each_tick_after_the_earth_alert(self):
        effects = text("common/scripted_effects/sr_fleet_effects.txt")
        start = effects.index("\nsr_fl_tick_alerts = {")
        tick = effects[start:effects.index("\n}", start)]
        self.assertLess(tick.index("sr_earth_alert_step = yes"), tick.index("sr_earth_inbound_note = yes"))
        start = effects.index("\nsr_earth_inbound_note = {")
        note = " ".join(effects[start:effects.index("\n}", start)].split())
        self.assertIn("limit = { sr_loc_hostile_inbound_count_earth > 0 } set_variable = { name = sr_earth_inbound_first "
                      "value = sr_loc_hostile_inbound_first_earth }", note)
        self.assertIn("remove_variable = sr_earth_inbound_first", note)
        valid = body(SPACE_ALERTS, "sr_earth_fleet_inbound")["valid"]
        self.assertEqual(valid["var:sr_earth_inbound_first"], (">=", "sr_fl_tick_now"))

    def test_the_panic_waits_on_both_crisis_tools_and_one_being_open(self):
        valid = body(SYSTEM_ALERTS, "banking_panic_unanswered")["valid"]
        self.assertEqual(valid["banking_cycle_is_panic"], ("=", "yes"))
        self.assertEqual(valid["banking_tool_bank_holiday_active"], ("=", "no"))
        self.assertEqual(valid["banking_tool_eliq_active"], ("=", "no"))
        self.assertEqual(valid["OR"][1], {"NOT": ("=", {"has_variable": ("=", "banking_bank_holiday_cooldown")}),
                                          "modifier:country_can_use_emergency_liquidity_bool": ("=", "yes")})
        # The two gates the alert's OR stands for are the buttons' own.
        possible = text("common/scripted_triggers/banking_policy_triggers.txt")
        self.assertIn("NOT = { has_variable = banking_bank_holiday_cooldown }", possible)
        self.assertIn("modifier:country_can_use_emergency_liquidity_bool = yes", possible)

    def test_the_empty_slot_is_one_the_picker_can_fill(self):
        valid = body(SYSTEM_ALERTS, "ch_slot_empty")["valid"]
        self.assertEqual(valid["ch_slots_free"], (">=", "1"))
        self.assertEqual(valid["NOT"], ("=", {"has_variable": ("=", "ch_signature")}))
        # Its two tests are the picker's own (ch_sp_possible_slot).
        possible = text("common/scripted_triggers/ch_specialty_triggers.txt").split("ch_sp_replacing_slotted = {")[0]
        self.assertIn("ch_slots_free >= 1", possible)
        self.assertIn("NOT = { has_variable = ch_signature }", possible)

    def test_soft_power_is_full_when_a_months_income_no_longer_fits(self):
        valid = body(SYSTEM_ALERTS, "ch_soft_power_full")["valid"]
        self.assertEqual(valid["ch_soft_power_overflow"], (">", "0"))
        self.assertEqual(definitions()["ch_soft_power_overflow"].split(),
                         "value = ch_soft_power_value add = ch_soft_power_income_stored subtract = ch_soft_power_cap".split())
        # Falling, in debt and full: never two at once.
        self.assertEqual(valid["ch_soft_power_income_stored"], (">=", "0"))
        falling = body(SYSTEM_ALERTS, "ch_soft_power_falling")["valid"]
        self.assertEqual(falling["ch_soft_power_income_stored"], ("<", "0"))
        self.assertEqual(falling["ch_soft_power_value"], (">=", "0"))
        self.assertEqual(body(SYSTEM_ALERTS, "ch_soft_power_in_debt")["valid"]["ch_soft_power_value"], ("<", "0"))
        # The three figures the monthly update itself fills and caps the stock by.
        monthly = text("common/scripted_effects/ch_soft_power_effects.txt")
        self.assertIn("change_variable = { name = ch_soft_power add = ch_soft_power_income }", monthly)
        self.assertIn("set_variable = { name = ch_soft_power value = ch_soft_power_cap }", monthly)

    def test_the_exchange_reads_the_record_both_sides_hold(self):
        valid = body(SYSTEM_ALERTS, "nd_exchange_alert")["valid"]
        self.assertEqual(valid["has_variable"], ("=", "nd_exchange_id"))
        opened = text("common/scripted_effects/nuclear_exchange_effects.txt")
        self.assertEqual(opened.count("set_variable = { name = nd_exchange_id value = global_var:nd_exchange_counter }"), 2)

    def test_high_alert_holds_at_the_reminders_six_months(self):
        valid = body(SYSTEM_ALERTS, "nd_high_alert_held")["valid"]
        self.assertEqual(valid["nd_high_alert_quiet"], ("=", "yes"))
        self.assertEqual(valid["var:nd_high_alert_quiet_months"], (">=", "6"))
        reminder = text("common/scripted_effects/nuclear_deterrence_effects.txt")
        self.assertIn("var:nd_high_alert_quiet_months >= 6", reminder)


class FreezeOverTest(unittest.TestCase):
    """A program freeze conceded in a crisis tells both sides when its countdown ends."""

    def test_the_concession_remembers_the_issuer(self):
        crisis = text("common/scripted_effects/nuclear_crisis_effects.txt")
        self.assertIn("set_variable = { name = nd_crisis_freeze_by value = scope:nd_issuer }", crisis)

    def test_the_end_of_the_countdown_marks_both_sides_for_the_same_time(self):
        effects = text("common/scripted_effects/nuclear_deterrence_effects.txt")
        end = effects[effects.index("remove_variable = nd_crisis_freeze_months"):]
        end = end[:end.index("remove_variable = nd_crisis_freeze_by")]
        self.assertRegex(end, r"var:nd_crisis_freeze_by \?= \{\s*set_variable = "
                              r"\{ name = nd_freeze_over_of value = scope:nd_freeze_over_self days = 180 \}")
        self.assertIn("set_variable = { name = nd_freeze_over value = 1 days = 180 }", end)

    def test_ours_goes_once_the_program_is_funded(self):
        valid = body(SYSTEM_ALERTS, "nd_freeze_over_ours")["valid"]
        self.assertEqual(valid["has_variable"], ("=", "nd_freeze_over"))
        self.assertEqual(valid["var:nuclear_program_last_status"], ("?=", "0"))


class ColonyProjectionTest(unittest.TestCase):
    """sr_aut_alert_<kind>_site / _n: the colonies whose autonomy reaches a level within the months, monthly."""

    def test_the_decay_is_the_settle_rate_over_the_months(self):
        defs = definitions()

        def number(name):
            return float(re.search(r"value = ([\d.]+)", defs[name]).group(1))

        months, rate = number("sr_aut_alert_months"), number("sr_aut_settle_rate")
        self.assertEqual(months, 18)
        self.assertAlmostEqual(number("sr_aut_alert_decay"), (1 - rate) ** months, places=4)

    def test_the_projection_is_the_steps_closed_form(self):
        t = " ".join(definitions()["sr_site_aut_ahead_valles_marineris"].split())
        self.assertEqual(t, "value = sr_site_autonomy_value_valles_marineris "
                            "subtract = { value = sr_site_aut_pressure_valles_marineris divide = sr_aut_settle_rate } "
                            "multiply = sr_aut_alert_decay "
                            "add = { value = sr_site_aut_pressure_valles_marineris divide = sr_aut_settle_rate }")

    def test_the_step_it_projects_is_still_this_one(self):
        # a(n+1) = a(n) + pressure - settle x a(n): what the closed form takes 18 months at once.
        t = " ".join(definitions()["sr_site_aut_drift_valles_marineris"].split())
        self.assertEqual(t, "value = sr_site_aut_pressure_valles_marineris "
                            "subtract = { value = sr_site_autonomy_value_valles_marineris multiply = sr_aut_settle_rate }")

    def test_the_refresh_runs_monthly_for_players_and_after_a_demand(self):
        effects = text("common/scripted_effects/sr_site_effects.txt")
        start = effects.index("\nsr_sites_refresh_players = {")
        self.assertIn("sr_aut_alert_refresh = yes", effects[start:effects.index("\n}", start)])
        events = text("events/space_race_events.txt")
        start = events.index("\nspace_race_events.94 = {")
        after = events[events.index("after = {", start):events.index("\n}", start)]
        self.assertIn("sr_aut_alert_refresh = yes", after)
        generated = text("common/scripted_effects/sr_sites_generated.txt")
        self.assertIn("\nsr_aut_alert_refresh = {", generated)

    def test_the_refresh_clears_before_it_marks_and_skips_what_the_step_skips(self):
        generated = text("common/scripted_effects/sr_sites_generated.txt")
        start = generated.index("\nsr_aut_alert_refresh = {")
        refresh = generated[start:generated.index("\n}", start)]
        for kind in ("ask", "break"):
            self.assertLess(refresh.index(f"remove_variable = sr_aut_alert_{kind}_site"),
                            refresh.index(f"set_variable = {{ name = sr_aut_alert_{kind}_site"))
        self.assertIn("NOT = { has_global_variable = sr_site_aut_asked_valles_marineris } "
                      "sr_site_aut_ahead_valles_marineris >= sr_aut_ask_level", refresh)
        self.assertIn("NOT = { has_global_variable = sr_site_resisting_valles_marineris } "
                      "sr_site_aut_ahead_valles_marineris >= sr_aut_break_level", refresh)
        self.assertIn("global_var:sr_site_holder_valles_marineris ?= this sr_site_peopled_valles_marineris = yes",
                      refresh)


if __name__ == "__main__":
    unittest.main()
